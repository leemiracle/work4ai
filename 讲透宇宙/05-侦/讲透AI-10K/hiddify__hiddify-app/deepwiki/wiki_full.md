# Page: Hiddify Overview

# Hiddify Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitchangelog.rc](.gitchangelog.rc)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [README_br.md](README_br.md)
- [README_cn.md](README_cn.md)
- [README_fa.md](README_fa.md)
- [README_ja.md](README_ja.md)
- [README_ru.md](README_ru.md)

</details>



Hiddify is a cross-platform proxy client built on the [Sing-box](https://github.com/SagerNet/sing-box) universal proxy toolchain. The application provides a Flutter-based user interface that integrates with a native Go-based proxy engine (libbox) to enable secure internet access across Android, iOS, Windows, macOS, and Linux platforms.

## Purpose and Scope

Hiddify serves as a unified proxy client that:
- Abstracts the complexity of Sing-box configuration through an intuitive UI
- Manages multiple proxy profiles with subscription-based updates
- Provides automatic node selection based on latency testing
- Supports VPN (TUN mode), system proxy, and proxy-only service modes
- Enables traffic routing and filtering based on configurable rules

The application is designed for users in regions with internet restrictions, offering optimized configurations for Iran, China, Russia, and other countries.

Sources: [README.md:25-27](), [README_fa.md:18-20](), [README_cn.md:20-22]()
</thinking>

## Core Technology Stack

**Application Framework**: Flutter (Dart)  
**Proxy Engine**: Sing-box (Go) via libbox mobile bindings  
**State Management**: Riverpod  
**Database**: Drift (SQLite)  
**Settings Storage**: SharedPreferences  
**Native Integration**: Platform Channels (mobile), FFI (desktop)

Sources: [README.md:25-27](), [CHANGELOG.md:1-297]()
</old_str>
<new_str>
# Hiddify Overview

Hiddify is a multi-platform proxy client built on the [Sing-box](https://github.com/SagerNet/sing-box) universal proxy toolchain. The application provides a Flutter-based user interface that integrates with a native Go-based proxy engine (Libbox/Mobile) to enable secure internet access across Android, iOS, Windows, macOS, and Linux platforms.

## Purpose and Scope

Hiddify serves as a unified proxy client that:
- Abstracts Sing-box configuration complexity through an intuitive interface
- Manages multiple proxy profiles with subscription-based automatic updates
- Provides automatic node selection based on delay-based testing
- Supports multiple service modes: VPN (TUN), System Proxy, and Proxy-only
- Enables traffic routing and filtering with region-specific rule configurations

The application targets users in regions with internet restrictions, providing optimized configurations for Iran, China, Russia, and other countries with censorship.

Sources: [README.md:25-27](), [README_fa.md:18-20](), [README_cn.md:20-22]()

## Core Technology Stack

| Component | Technology | Purpose |
|-----------|-----------|---------|
| UI Framework | Flutter (Dart) | Cross-platform application interface |
| Proxy Engine | Sing-box (Go) | Protocol implementation and traffic handling |
| Native Bridge | libbox (gomobile) | Mobile platform integration |
| State Management | Riverpod | Reactive state and dependency injection |
| Database | Drift (SQLite ORM) | Profile and log persistence |
| Settings | SharedPreferences | Application preferences storage |
| Native Communication | Platform Channels (mobile), FFI (desktop) | Dart-to-native interop |

Sources: [README.md:25-27](), [CHANGELOG.md:1-297]()

## Key Features

| Feature | Description |
|---------|-------------|
| Multi-Platform Support | Android, iOS, Windows, macOS, Linux with ~90% shared codebase |
| Protocol Support | Vless, Vmess, Reality, TUIC, Hysteria, Hysteria2, Wireguard, Shadowsocks, Trojan, SSH |
| Configuration Formats | Sing-box, V2ray, Clash, Clash Meta subscription links |
| Service Modes | VPN (TUN), System Proxy, Proxy-only modes |
| Automatic Node Selection | URL testing with delay-based proxy selection |
| Subscription Management | Auto-update, profile information (traffic, expiry), manual/QR/clipboard import |
| Routing Rules | Region-based bypass rules, custom routing, DNS configuration |
| Advanced Features | TLS Tricks (fragmentation, mixed SNI), Cloudflare WARP, Per-app Proxy (Android) |
| UI/UX | Dark/light themes, responsive design, system tray (desktop), dynamic notifications (Android) |
| Internationalization | Support for 10+ languages using inlang |

Sources: [README.md:34-60](), [README_fa.md:32-58](), [CHANGELOG.md:6-58]()

## Supported Platforms

Hiddify supports multiple platforms with platform-specific implementations:

```mermaid
flowchart TD
    HiddifyCore["Hiddify Core"]
    
    HiddifyCore --> Android["Android Implementation"]
    HiddifyCore --> iOS["iOS Implementation"]
    HiddifyCore --> Windows["Windows Implementation"]
    HiddifyCore --> macOS["macOS Implementation"]
    HiddifyCore --> Linux["Linux Implementation"]
    
    Android --> A1["VPN Service"]
    Android --> A2["Proxy Service"]
    Android --> A3["System Notifications"]
    
    iOS --> I1["Network Extension"]
    iOS --> I2["Packet Tunnel"]
    
    Windows --> W1["System Tray"]
    Windows --> W2["Desktop Application"]
    
    macOS --> M1["Menu Bar"]
    macOS --> M2["Desktop Application"]
    
    Linux --> L1["System Tray"]
    Linux --> L2["Desktop Application"]
```

The application is built with Flutter and uses platform-specific implementations to integrate with each operating system's unique features:

| Platform | Packages | Key Features |
|----------|----------|-------------|
| Android | APK (Universal, ARMv8, ARMv7, x86_64) | VPN Service, Background Service |
| iOS | IPA | Network Extension, Packet Tunnel |
| Windows | EXE, MSIX, Portable ZIP | System Tray Integration |
| macOS | DMG, PKG | Menu Bar Integration |
| Linux | AppImage, DEB, RPM | System Tray Integration |

Sources: [README.md:36-115](), [README_fa.md:34-121](), [README_cn.md:31-113](), [README_ru.md:26-108](), [README_ja.md:37-121]()

## Protocol Support

Hiddify supports a comprehensive set of proxy protocols:

| Protocol Category | Supported Protocols |
|-------------------|---------------------|
| VLESS | VLESS+TCP, VLESS+TLS, VLESS+Vision, VLESS+XTLS |
| VMess | VMess+TCP, VMess+TLS, VMess+WebSocket |
| Reality | VLESS+Reality, Trojan+Reality |
| TUIC | TUIC v4, TUIC v5 |
| Hysteria | Hysteria, Hysteria2 |
| Other | Shadowsocks, ShadowsocksR, Trojan, Wireguard, SSH |

The application also supports multiple configuration formats:
- Sing-box JSON configuration
- V2ray configuration
- Clash and Clash Meta configurations

Sources: [README.md:42-45](), [README_fa.md:40-44](), [README_cn.md:37-39](), [README_ru.md:33-35](), [README_ja.md:43-46]()

## High-Level Architecture

Hiddify follows a layered architecture with clear separation between the Flutter UI, business logic, core services, and native platform implementations.

### Architecture Layers

```mermaid
graph TB
    subgraph "Flutter_UI_Layer"
        HomeScreen["HomeScreen"]
        ProfilesPage["ProfilesPage"]
        SettingsPage["SettingsPage"]
        ProxiesPage["ProxiesPage"]
    end
    
    subgraph "State_Management_Riverpod"
        ConnectionNotifier["ConnectionNotifier"]
        ProfilesNotifier["ProfilesNotifier"]
        ConfigNotifier["ConfigNotifier"]
        ProxiesNotifier["ProxiesNotifier"]
    end
    
    subgraph "Repositories"
        ProfileRepository["ProfileRepository"]
        ConfigOptionRepository["ConfigOptionRepository"]
        ConnectionRepository["ConnectionRepository"]
        ProxyRepository["ProxyRepository"]
    end
    
    subgraph "Core_Service"
        HiddifyCoreService["HiddifyCoreService"]
        CoreInterface["CoreInterface"]
    end
    
    subgraph "Platform_Implementations"
        AndroidVPNService["Android VPNService"]
        iOSPacketTunnel["iOS PacketTunnelProvider"]
        DesktopFFI["Desktop FFI"]
    end
    
    subgraph "Native_Core"
        LibboxMobile["Mobile/Libbox (Go)"]
        SingBox["sing-box engine"]
        gRPCServer["gRPC Control Server"]
    end
    
    subgraph "Data_Layer"
        DriftDatabase["Drift Database"]
        SharedPrefs["SharedPreferences"]
        FileSystem["Config Files"]
    end
    
    HomeScreen --> ConnectionNotifier
    ProfilesPage --> ProfilesNotifier
    SettingsPage --> ConfigNotifier
    ProxiesPage --> ProxiesNotifier
    
    ConnectionNotifier --> ConnectionRepository
    ProfilesNotifier --> ProfileRepository
    ConfigNotifier --> ConfigOptionRepository
    ProxiesNotifier --> ProxyRepository
    
    ConnectionRepository --> HiddifyCoreService
    ProfileRepository --> DriftDatabase
    ConfigOptionRepository --> SharedPrefs
    ProxyRepository --> HiddifyCoreService
    
    HiddifyCoreService --> CoreInterface
    CoreInterface --> AndroidVPNService
    CoreInterface --> iOSPacketTunnel
    CoreInterface --> DesktopFFI
    
    AndroidVPNService --> LibboxMobile
    iOSPacketTunnel --> LibboxMobile
    DesktopFFI --> LibboxMobile
    
    LibboxMobile --> SingBox
    LibboxMobile --> gRPCServer
    gRPCServer -.->|status/logs| ProxyRepository
```

**Flutter UI Layer**: Widget-based screens consume state through Riverpod providers  
**State Management**: Riverpod notifiers orchestrate business logic and expose reactive state  
**Repositories**: Abstract data access and business operations from state management  
**Core Service**: `HiddifyCoreService` coordinates with native core through `CoreInterface` abstraction  
**Platform Layer**: Platform-specific implementations handle VPN services, method channels, FFI bindings  
**Native Core**: Go-based `Mobile/Libbox` runs sing-box engine and exposes gRPC control interface  
**Data Layer**: Drift for profiles/logs, SharedPreferences for settings, file system for configuration

Sources: High-level diagrams (Diagram 1, Diagram 4, Diagram 5)

## Connection Establishment Flow

### Connection Sequence

```mermaid
sequenceDiagram
    participant User
    participant HomeWidget["HomeScreen Widget"]
    participant ConnNotifier["ConnectionNotifier"]
    participant ConnRepo["ConnectionRepository"]
    participant ProfileRepo["ProfileRepository"]
    participant CoreService["HiddifyCoreService"]
    participant CoreInterface["CoreInterface"]
    participant Platform["VPNService/PacketTunnel/FFI"]
    participant Libbox["Mobile/Libbox"]
    
    User->>HomeWidget: Tap Connect Button
    HomeWidget->>ConnNotifier: connect()
    ConnNotifier->>ConnRepo: start()
    ConnRepo->>ProfileRepo: getActiveProfile()
    ProfileRepo-->>ConnRepo: Profile with config
    ConnRepo->>CoreService: start(config)
    CoreService->>CoreService: applyConfigOptions()
    CoreService->>CoreService: generateSingboxConfig()
    CoreService->>CoreInterface: setup(config)
    CoreInterface->>Platform: startService(config)
    Platform->>Libbox: start(configPath)
    Libbox->>Libbox: Initialize sing-box
    Libbox->>Libbox: Setup TUN/Proxy
    Libbox-->>Platform: Started
    Platform-->>CoreInterface: ServiceStarted
    CoreInterface-->>CoreService: onStatusChange(Connected)
    CoreService->>CoreService: startgRPCClient()
    CoreService-->>ConnRepo: ConnectionStatus.connected
    ConnRepo-->>ConnNotifier: State update
    ConnNotifier-->>HomeWidget: Rebuild with Connected state
    HomeWidget-->>User: Show Connected UI
```

**Key Classes**:
- `ConnectionNotifier`: Riverpod notifier managing connection state
- `ConnectionRepository`: Orchestrates connection lifecycle
- `HiddifyCoreService`: Main service coordinating with native core
- `CoreInterface`: Platform abstraction interface
- Platform-specific implementations: `VPNService` (Android), `PacketTunnelProvider` (iOS), FFI bindings (Desktop)

Sources: High-level diagrams (Diagram 4), [CHANGELOG.md:6-58]()

## Profile Management System

### Profile Addition and Processing

```mermaid
graph TD
    subgraph "Input_Methods"
        ManualURL["Manual URL Entry"]
        QRScan["QR Code Scanner"]
        ClipboardImport["Clipboard Import"]
        FreeProfiles["Free Profiles List"]
    end
    
    subgraph "Processing_Layer"
        ProfileParser["ProfileParser"]
        ConfigValidator["HiddifyCoreService.validate()"]
        HeaderExtractor["Subscription Header Parser"]
    end
    
    subgraph "Storage_Layer"
        ProfileRepo["ProfileRepository"]
        DriftDB["Drift Database (profiles table)"]
        ConfigFiles["File System (JSON configs)"]
    end
    
    subgraph "Configuration_System"
        UserOverride["Profile.override settings"]
        ConfigOptions["ConfigOption (global settings)"]
        SingboxGenerator["SingboxConfigOption.generate()"]
    end
    
    ManualURL --> ProfileParser
    QRScan --> ProfileParser
    ClipboardImport --> ProfileParser
    FreeProfiles --> ProfileParser
    
    ProfileParser --> HeaderExtractor
    ProfileParser --> ConfigValidator
    
    HeaderExtractor -->|"Extract traffic/expiry"| ProfileRepo
    ConfigValidator -->|"Validate config"| ProfileRepo
    
    ProfileRepo --> DriftDB
    ProfileRepo --> ConfigFiles
    
    DriftDB --> UserOverride
    ConfigOptions --> SingboxGenerator
    UserOverride --> SingboxGenerator
    SingboxGenerator --> ConfigFiles
```

**Profile Input Methods**:
- Subscription URL: HTTP(S) URLs returning configuration
- QR Code: Encoded subscription links or direct configs
- Clipboard: Automatic detection of subscription links
- Free Profiles: Curated list of public proxy services

**Processing Components**:
- `ProfileParser`: Detects format (base64, JSON, YAML) and parses content
- `HiddifyCoreService.validate()`: Validates configuration against sing-box requirements
- Header extraction: Parses subscription-info headers for traffic/expiry data

**Storage**:
- `ProfileRepository`: Manages CRUD operations for profiles
- Drift database: Stores profile metadata, user overrides, active selection
- File system: Stores generated sing-box configuration JSON files

**Configuration Generation**:
- `ConfigOption`: Global settings (DNS, routing, service mode)
- `Profile.override`: Per-profile settings (name, update interval)
- `SingboxConfigOption.generate()`: Merges global and profile settings into final sing-box config

Sources: High-level diagrams (Diagram 3), [CHANGELOG.md:6-58]()

## Distribution and Availability

### Supported Platforms and Packages

| Platform | Package Formats | Distribution Channels |
|----------|----------------|---------------------|
| Android | APK (Universal, ARMv8, ARMv7, x86_64), AAB | Google Play Store, Direct Download |
| iOS | IPA | Apple App Store, Direct Download |
| Windows | MSIX, EXE installer, Portable ZIP | Microsoft Store, WinGet, Direct Download |
| macOS | DMG, PKG | Apple App Store, Direct Download |
| Linux | AppImage, DEB, RPM | Direct Download |

**Build and Release**:
- GitHub Actions CI/CD with matrix builds for all platforms
- Automated releases triggered by semantic version tags (v*.*.*)
- Platform-specific preparation via Makefile downloads hiddify-core binaries
- Distribution to app stores and package managers (Google Play, App Store, Microsoft Store, WinGet)

Sources: [README.md:61-120](), High-level diagrams (Diagram 2)

## Internationalization

**Translation System**: inlang-based localization  
**Storage**: JSON files in `/assets/translations`  
**Supported Languages**: English, Chinese (Simplified, Traditional), Farsi, Russian, Japanese, Spanish, Turkish, Portuguese (Brazil)  
**Editor**: Online editing via [inlang editor](https://inlang.com/editor/github.com/hiddify/hiddify-next)

Translation files are processed at build time to generate type-safe Dart code for accessing localized strings throughout the application.

Sources: [README.md:132-140](), [README_fa.md:134-140](), [CHANGELOG.md:19-21]()

## Conclusion

Hiddify provides a comprehensive, cross-platform solution for proxy connection management. By integrating with the powerful Sing-box core and providing a user-friendly interface, it makes advanced proxy capabilities accessible to a wide range of users. The application's modular architecture allows for platform-specific implementations while maintaining a consistent user experience across devices.

For more detailed information about specific aspects of the application, refer to the following wiki pages:
- [Architecture](#2) - For detailed architecture information
- [Core Components](#2.2) - For information about key system components
- [Platform Integration](#5) - For platform-specific implementations

Sources: [README.md:25-27](), [README.md:34-60]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [android/app/src/main/kotlin/com/hiddify/hiddify/MainActivity.kt](android/app/src/main/kotlin/com/hiddify/hiddify/MainActivity.kt)
- [ios/Podfile.lock](ios/Podfile.lock)
- [lib/core/preferences/preferences_migration.dart](lib/core/preferences/preferences_migration.dart)
- [lib/core/router/bottom_sheets/widgets/quick_settings_modal.dart](lib/core/router/bottom_sheets/widgets/quick_settings_modal.dart)
- [lib/core/utils/laststeam.dart](lib/core/utils/laststeam.dart)
- [lib/features/app/widget/app.dart](lib/features/app/widget/app.dart)
- [lib/features/connection/data/connection_repository.dart](lib/features/connection/data/connection_repository.dart)
- [lib/features/connection/notifier/connection_notifier.dart](lib/features/connection/notifier/connection_notifier.dart)
- [lib/features/settings/data/config_option_repository.dart](lib/features/settings/data/config_option_repository.dart)
- [lib/features/settings/overview/sections/dns_options_page.dart](lib/features/settings/overview/sections/dns_options_page.dart)
- [lib/features/settings/overview/sections/general_page.dart](lib/features/settings/overview/sections/general_page.dart)
- [lib/features/settings/overview/sections/inbound_options_page.dart](lib/features/settings/overview/sections/inbound_options_page.dart)
- [lib/features/settings/overview/sections/route_options_page.dart](lib/features/settings/overview/sections/route_options_page.dart)
- [lib/features/settings/overview/sections/tls_tricks_page.dart](lib/features/settings/overview/sections/tls_tricks_page.dart)
- [lib/features/settings/overview/sections/warp_options_page.dart](lib/features/settings/overview/sections/warp_options_page.dart)
- [lib/features/settings/overview/settings_page.dart](lib/features/settings/overview/settings_page.dart)
- [lib/features/settings/widget/preference_tile.dart](lib/features/settings/widget/preference_tile.dart)
- [lib/hiddifycore/core_interface/core_interface.dart](lib/hiddifycore/core_interface/core_interface.dart)
- [lib/hiddifycore/core_interface/core_interface_desktop.dart](lib/hiddifycore/core_interface/core_interface_desktop.dart)
- [lib/hiddifycore/core_interface/core_interface_mobile.dart](lib/hiddifycore/core_interface/core_interface_mobile.dart)
- [lib/hiddifycore/hiddify_core_service.dart](lib/hiddifycore/hiddify_core_service.dart)
- [lib/hiddifycore/hiddify_core_service_provider.dart](lib/hiddifycore/hiddify_core_service_provider.dart)
- [lib/singbox/model/core_status.dart](lib/singbox/model/core_status.dart)
- [linux/flutter/generated_plugin_registrant.cc](linux/flutter/generated_plugin_registrant.cc)
- [linux/flutter/generated_plugins.cmake](linux/flutter/generated_plugins.cmake)
- [macos/Flutter/GeneratedPluginRegistrant.swift](macos/Flutter/GeneratedPluginRegistrant.swift)
- [macos/Podfile.lock](macos/Podfile.lock)
- [pubspec.lock](pubspec.lock)
- [windows/flutter/generated_plugin_registrant.cc](windows/flutter/generated_plugin_registrant.cc)
- [windows/flutter/generated_plugins.cmake](windows/flutter/generated_plugins.cmake)

</details>



## Purpose and Scope

This document describes the high-level architecture of Hiddify, a multi-platform proxy client application. It covers the layered system design, component relationships, platform abstraction strategy, and communication mechanisms between the Flutter application and native proxy core.

For detailed information about specific subsystems, see:
- Cross-platform implementation details: [Cross-Platform Strategy](#2.1)
- Core service internals: [Core Service Layer](#2.2)
- State management patterns: [State Management](#2.3)
- Data storage mechanisms: [Data Persistence](#2.4)

---

## Overall Architecture

Hiddify employs a layered architecture that separates concerns and enables multi-platform support while maintaining a shared codebase for business logic.

```mermaid
graph TB
    subgraph "Flutter Application Layer"
        App["App<br/>(app.dart)"]
        RouterProvider["goRouterNotiferProvider<br/>(go_router_notifier.dart)"]
        ConnectionWrapper["ConnectionWrapper"]
        WindowWrapper["WindowWrapper"]
    end
    
    subgraph "State Management - Riverpod"
        ConnectionNotifier["ConnectionNotifier<br/>(connection_notifier.dart)"]
        ActiveProfileNotifier["activeProfileProvider"]
        ConfigOptionNotifier["configOptionNotifierProvider"]
    end
    
    subgraph "Business Logic Layer"
        ConnectionRepository["ConnectionRepository<br/>(connection_repository.dart)"]
        ProfileRepository["ProfileRepository"]
        ConfigOptionRepository["ConfigOptionRepository<br/>(config_option_repository.dart)"]
    end
    
    subgraph "Core Services Layer"
        HiddifyCoreService["HiddifyCoreService<br/>(hiddify_core_service.dart)"]
        CoreInterface["CoreInterface<br/>(core_interface.dart)"]
    end
    
    subgraph "Platform Implementations"
        CoreInterfaceMobile["CoreInterfaceMobile<br/>(core_interface_mobile.dart)"]
        CoreInterfaceDesktop["CoreInterfaceDesktop<br/>(core_interface_desktop.dart)"]
    end
    
    subgraph "Native Layer"
        AndroidVPN["VPNService<br/>(MainActivity.kt)"]
        iOSExtension["PacketTunnelProvider"]
        DesktopFFI["HiddifyCoreNativeLibrary<br/>(FFI)"]
    end
    
    subgraph "Libbox Core"
        CoreClient["CoreClient<br/>(gRPC)"]
        FgClient["fgClient"]
        BgClient["bgClient"]
    end
    
    subgraph "Data Layer"
        DriftDB["Drift Database<br/>(Profiles, Logs)"]
        SharedPrefs["SharedPreferences<br/>(Settings)"]
        FileSystem["File System<br/>(Config JSON)"]
    end
    
    App --> ConnectionWrapper
    App --> WindowWrapper
    ConnectionWrapper --> ConnectionNotifier
    ConnectionNotifier --> ConnectionRepository
    
    ActiveProfileNotifier --> ConnectionRepository
    ConfigOptionNotifier --> ConfigOptionRepository
    
    ConnectionRepository --> HiddifyCoreService
    ConnectionRepository --> ConfigOptionRepository
    
    HiddifyCoreService --> CoreInterface
    CoreInterface --> CoreInterfaceMobile
    CoreInterface --> CoreInterfaceDesktop
    
    CoreInterfaceMobile --> AndroidVPN
    CoreInterfaceMobile --> iOSExtension
    CoreInterfaceDesktop --> DesktopFFI
    
    AndroidVPN --> CoreClient
    iOSExtension --> CoreClient
    DesktopFFI --> CoreClient
    
    CoreClient --> FgClient
    CoreClient --> BgClient
    
    ConnectionRepository --> DriftDB
    ConfigOptionRepository --> SharedPrefs
    HiddifyCoreService --> FileSystem
```

**Sources:** [lib/features/app/widget/app.dart:1-203](), [lib/hiddifycore/hiddify_core_service.dart:1-569](), [lib/features/connection/data/connection_repository.dart:1-122]()

---

## Flutter Application Layer

The topmost layer consists of Flutter UI components and application lifecycle management.

### Root Application Widget

The `App` widget in [lib/features/app/widget/app.dart:34-203]() serves as the application entry point. It configures:
- Material app with dynamic color theming
- Localization delegates for internationalization
- Router configuration via `goRouterNotiferProvider`
- Wrapper widgets for platform-specific features

### Wrapper Components

| Wrapper | Purpose | Platform |
|---------|---------|----------|
| `WindowWrapper` | Window size, position, and visibility management | Desktop |
| `ConnectionWrapper` | VPN/proxy connection lifecycle monitoring | All |
| `ShortcutWrapper` | Keyboard shortcut handling | Desktop |
| `ToastificationWrapper` | In-app notifications and toasts | All |

### Lifecycle Management

The `App` widget implements app lifecycle observers [lib/features/app/widget/app.dart:186-201]():
- `onPause()`: Calls `closeFront()` on mobile to release foreground core resources
- `onResume()`: Reinitializes `HiddifyCoreService` after app returns to foreground
- `onInactive()`: Delegates to `onPause()` for resource management

**Sources:** [lib/features/app/widget/app.dart:34-122](), [lib/features/app/widget/app.dart:186-201]()

---

## Business Logic Layer

This layer contains repositories that orchestrate data operations and communicate with the core services.

### ConnectionRepository

The `ConnectionRepository` interface [lib/features/connection/data/connection_repository.dart:18-26]() defines connection lifecycle operations:

```dart
abstract interface class ConnectionRepository {
  TaskEither<ConnectionFailure, Unit> setup();
  Stream<ConnectionStatus> watchConnectionStatus();
  TaskEither<ConnectionFailure, Unit> connect(ProfileEntity activeProfile, bool disableMemoryLimit);
  TaskEither<ConnectionFailure, Unit> disconnect();
  TaskEither<ConnectionFailure, Unit> reconnect(ProfileEntity activeProfile, bool disableMemoryLimit);
}
```

The implementation [lib/features/connection/data/connection_repository.dart:28-121]() delegates to:
- `HiddifyCoreService` for core control operations
- `ConfigOptionRepository` for applying configuration before connection
- `ProfilePathResolver` for resolving profile file paths

### ConfigOptionRepository

Manages all application configuration settings through `PreferencesNotifier` instances defined in [lib/features/settings/data/config_option_repository.dart:18-349](). Key configuration categories:

| Category | Examples | Storage |
|----------|----------|---------|
| Service Mode | VPN, System Proxy | `serviceMode` |
| DNS Settings | Remote/Direct DNS addresses, domain strategies | `remoteDnsAddress`, `directDnsAddress` |
| Network | IPv6 mode, ports, TUN implementation | `ipv6Mode`, `mixedPort` |
| TLS Tricks | Fragment, padding, mixed SNI case | `enableTlsFragment`, `tlsFragmentSize` |
| WARP | License key, detour mode, noise parameters | `enableWarp`, `warpDetourMode` |

The `fullOptionsOverrided()` method [lib/features/settings/data/config_option_repository.dart:408-478]() merges base configuration with profile-specific overrides to produce a `SingboxConfigOption`.

**Sources:** [lib/features/connection/data/connection_repository.dart:18-121](), [lib/features/settings/data/config_option_repository.dart:18-478]()

---

## Core Services Layer

### HiddifyCoreService

The `HiddifyCoreService` class [lib/hiddifycore/hiddify_core_service.dart:32-568]() is the primary orchestrator for interacting with the native proxy core. It provides:

**Core Management Methods:**

| Method | Purpose | Returns |
|--------|---------|---------|
| `setup()` | Initialize gRPC channels and start log/status listeners | `TaskEither<String, Unit>` |
| `start(path, name, disableMemoryLimit)` | Start VPN/proxy with config file | `TaskEither<ConnectionFailure, Unit>` |
| `stop()` | Stop the running proxy service | `TaskEither<String, Unit>` |
| `restart(path, name, disableMemoryLimit)` | Restart with new configuration | `TaskEither<String, Unit>` |

**Configuration Methods:**

| Method | Purpose |
|--------|---------|
| `validateConfigByPath(path, tempPath, debug)` | Parse and validate singbox configuration |
| `changeOptions(options)` | Apply `SingboxConfigOption` without restart |
| `generateWarpConfig(licenseKey, accountId, token)` | Generate WARP configuration |

**Monitoring Methods:**

| Method | Purpose |
|--------|---------|
| `watchStatus()` | Stream of `CoreStatus` (stopped, starting, started, stopping) |
| `watchLogs(path)` | Stream of log messages from foreground and background cores |
| `watchGroup()` | Stream of active outbound proxy group |
| `watchActiveGroups()` | Stream of all active outbound groups |
| `watchStats()` | Stream of system info (CPU, memory, traffic stats) |

### CoreInterface Abstraction

The `CoreInterface` class [lib/hiddifycore/core_interface/core_interface.dart:5-54]() provides a platform-agnostic API:

```dart
class CoreInterface {
  late CoreClient fgClient;  // Foreground gRPC client
  late CoreClient bgClient;  // Background gRPC client
  
  Future<String> setup(Directories directories, bool debug, int mode);
  Future<CoreStatus> setupBackground(String path, String name);
  Future<bool> stop();
  bool isSingleChannel();  // true if fgClient == bgClient
}
```

Two concrete implementations exist:
- `CoreInterfaceMobile` [lib/hiddifycore/core_interface/core_interface_mobile.dart:22-210]() for Android/iOS
- `CoreInterfaceDesktop` [lib/hiddifycore/core_interface/core_interface_desktop.dart:25-133]() for Windows/macOS/Linux

**Sources:** [lib/hiddifycore/hiddify_core_service.dart:32-568](), [lib/hiddifycore/core_interface/core_interface.dart:5-54]()

---

## Communication Architecture

Hiddify uses different inter-process communication mechanisms depending on the platform.

```mermaid
graph TB
    subgraph "Flutter (Dart)"
        HiddifyCoreService["HiddifyCoreService"]
        CoreInterface["CoreInterface"]
        CoreInterfaceMobile["CoreInterfaceMobile"]
        CoreInterfaceDesktop["CoreInterfaceDesktop"]
    end
    
    subgraph "Mobile IPC"
        MethodChannel["MethodChannel<br/>com.hiddify.app/method"]
        EventChannel["EventChannel<br/>service.status, service.alerts"]
    end
    
    subgraph "Desktop IPC"
        FFI["FFI<br/>HiddifyCoreNativeLibrary"]
        DynamicLibrary["DynamicLibrary.open<br/>(hiddify-core.dll/.so/.dylib)"]
    end
    
    subgraph "gRPC Communication"
        FgClient["fgClient<br/>(port 17078 mobile, 17078 desktop)"]
        BgClient["bgClient<br/>(port 17079 mobile)"]
        HelloClient["HelloClient<br/>(connection verification)"]
    end
    
    subgraph "Native Platform"
        AndroidService["MainActivity / BoxService<br/>(Kotlin)"]
        iOSExtension["PacketTunnelProvider<br/>(Swift)"]
        DesktopLib["hiddify-core native library<br/>(Go/cgo)"]
    end
    
    subgraph "Libbox Core"
        CoreClientFg["CoreClient<br/>(foreground port)"]
        CoreClientBg["CoreClient<br/>(background port)"]
        HelloService["HelloService"]
        CoreService["CoreService"]
    end
    
    HiddifyCoreService --> CoreInterface
    CoreInterface --> CoreInterfaceMobile
    CoreInterface --> CoreInterfaceDesktop
    
    CoreInterfaceMobile --> MethodChannel
    CoreInterfaceMobile --> EventChannel
    CoreInterfaceMobile --> FgClient
    CoreInterfaceMobile --> BgClient
    
    CoreInterfaceDesktop --> FFI
    CoreInterfaceDesktop --> FgClient
    
    FFI --> DynamicLibrary
    
    MethodChannel --> AndroidService
    MethodChannel --> iOSExtension
    EventChannel --> AndroidService
    EventChannel --> iOSExtension
    
    DynamicLibrary --> DesktopLib
    
    FgClient --> HelloClient
    FgClient --> CoreClientFg
    BgClient --> CoreClientBg
    
    HelloClient --> HelloService
    CoreClientFg --> CoreService
    CoreClientBg --> CoreService
    
    AndroidService --> CoreService
    iOSExtension --> CoreService
    DesktopLib --> CoreService
```

### Mobile Communication

**Method Channel** [lib/hiddifycore/core_interface/core_interface_mobile.dart:22-27]():
- Channel name: `"com.hiddify.app/method"`
- Methods: `setup`, `start`, `stop`, `reset` (iOS only)
- Used for control plane operations

**Event Channels** [lib/hiddifycore/core_interface/core_interface_mobile.dart:25-26]():
- `"com.hiddify.app/service.status"`: Stream of connection status events
- `"com.hiddify.app/service.alerts"`: Stream of error/alert events
- Both use `JSONMethodCodec` for serialization

**gRPC Ports:**
- Foreground: `17078` [lib/hiddifycore/core_interface/core_interface_mobile.dart:32]()
- Background: `17079` [lib/hiddifycore/core_interface/core_interface_mobile.dart:31]()

The mobile implementation spawns a background service (Android `VPNService`, iOS `PacketTunnelProvider`) that hosts the libbox core. The `setupBackground()` method [lib/hiddifycore/core_interface/core_interface_mobile.dart:104-141]() starts this service via method channel, then polls the background gRPC port until available.

### Desktop Communication

**FFI Direct Binding** [lib/hiddifycore/core_interface/core_interface_desktop.dart:25-48]():
- Loads native library: `hiddify-core.dll` (Windows), `hiddify-core.dylib` (macOS), `hiddify-core.so` (Linux)
- Directly calls exported C functions via FFI
- Single gRPC port: `17078` [lib/hiddifycore/core_interface/core_interface_desktop.dart:59]()

The desktop implementation uses a simpler model where foreground and background clients point to the same channel (`isSingleChannel()` returns `true`). The native library runs in the same process as the Flutter application.

**gRPC Security:**
- Mobile: Optional mTLS with client/server certificate exchange
- Desktop: Insecure channel with optional secret-based authentication [lib/hiddifycore/core_interface/core_interface_desktop.dart:66-74]()

**Sources:** [lib/hiddifycore/core_interface/core_interface_mobile.dart:22-210](), [lib/hiddifycore/core_interface/core_interface_desktop.dart:25-133](), [android/app/src/main/kotlin/com/hiddify/hiddify/MainActivity.kt:28-174]()

---

## State Management

Hiddify uses Riverpod for state management with a clear separation between UI state, business logic, and data sources.

### Provider Hierarchy

```mermaid
graph TB
    subgraph "UI Providers"
        ConnectionNotifier["ConnectionNotifier<br/>(connection_notifier.dart:24)"]
        ActiveProfile["activeProfileProvider"]
        ServiceRunning["serviceRunningProvider"]
    end
    
    subgraph "Repository Providers"
        ConnectionRepo["connectionRepositoryProvider"]
        ProfileRepo["profileRepositoryProvider"]
        ConfigOptionRepo["configOptionRepositoryProvider"]
    end
    
    subgraph "Service Providers"
        HiddifyCoreServiceProv["hiddifyCoreServiceProvider<br/>(hiddify_core_service_provider.dart:11)"]
        AppDirectories["appDirectoriesProvider"]
    end
    
    subgraph "Preference Providers"
        ServiceMode["ConfigOptions.serviceMode"]
        EnableWarp["ConfigOptions.enableWarp"]
        MixedPort["ConfigOptions.mixedPort"]
        LogLevel["ConfigOptions.logLevel"]
    end
    
    ConnectionNotifier --> ConnectionRepo
    ConnectionNotifier --> ActiveProfile
    
    ConnectionRepo --> HiddifyCoreServiceProv
    ConnectionRepo --> ConfigOptionRepo
    
    ConfigOptionRepo --> ServiceMode
    ConfigOptionRepo --> EnableWarp
    ConfigOptionRepo --> MixedPort
    ConfigOptionRepo --> LogLevel
    
    HiddifyCoreServiceProv --> AppDirectories
    
    ServiceRunning --> ConnectionNotifier
```

### ConnectionNotifier

The `ConnectionNotifier` [lib/features/connection/notifier/connection_notifier.dart:24-170]() is the primary state holder for connection status. It:

1. **Streams Status**: Yields `ConnectionStatus` from `ConnectionRepository.watchConnectionStatus()` [lib/features/connection/notifier/connection_notifier.dart:58-63]()
2. **Handles Active Profile Changes**: Listens to `activeProfileProvider` and reconnects when profile changes [lib/features/connection/notifier/connection_notifier.dart:49-55]()
3. **Manages Connection Actions**: 
   - `toggleConnection()`: Switches between connected/disconnected states [lib/features/connection/notifier/connection_notifier.dart:74-94]()
   - `reconnect(profile)`: Restarts with new profile if already connected [lib/features/connection/notifier/connection_notifier.dart:96-112]()

### Configuration State

Configuration preferences are managed through `PreferencesNotifier` instances [lib/features/settings/data/config_option_repository.dart:292-349](). Each preference:
- Reads from `SharedPreferences`
- Provides validation logic
- Supports default values and reset functionality
- Emits state changes through Riverpod

Example preference definition [lib/features/settings/data/config_option_repository.dart:19-24]():
```dart
static final serviceMode = PreferencesNotifier.create<ServiceMode, String>(
  "service-mode",
  ServiceMode.defaultMode,
  mapFrom: (value) => ServiceMode.choices.firstWhere((e) => e.key == value),
  mapTo: (value) => value.key,
);
```

**Sources:** [lib/features/connection/notifier/connection_notifier.dart:24-170](), [lib/features/settings/data/config_option_repository.dart:18-349](), [lib/hiddifycore/hiddify_core_service_provider.dart:10-13]()

---

## Platform Abstraction Strategy

Hiddify achieves platform independence through conditional imports and abstract interfaces.

### Conditional Import Pattern

The `CoreInterface` is imported differently based on the platform [lib/hiddifycore/hiddify_core_service.dart:23-24]():
```dart
import 'package:hiddify/hiddifycore/core_interface/core_interface_wrapper_stub.dart'
    if (dart.library.io) 'package:hiddify/hiddifycore/core_interface/core_interface_wrapper.dart';
```

The wrapper file determines which concrete implementation to use:
- Mobile (Android/iOS): Returns `CoreInterfaceMobile` instance
- Desktop (Windows/macOS/Linux): Returns `CoreInterfaceDesktop` instance

### Setup Modes

Core setup supports different communication modes [lib/hiddifycore/core_interface/core_interface_mobile.dart:40-42]():

| Mode | Value | Description | Platform |
|------|-------|-------------|----------|
| `GRPC_NORMAL_INSECURE` | 0 | Plain gRPC without TLS | Desktop |
| `GRPC_NORMAL` | 1 | gRPC with server TLS | - |
| `GRPC_MTLS` | 2 | gRPC with mutual TLS | Mobile |

### Native Service Lifecycle

**Android** [android/app/src/main/kotlin/com/hiddify/hiddify/MainActivity.kt:56-86]():
1. Check notification permissions (Android 13+)
2. Request VPN permission via `VpnService.prepare()`
3. Start foreground service with `ContextCompat.startForegroundService()`
4. Service binds to `BoxService` which manages libbox lifecycle

**iOS:**
1. Extension bundle registers `PacketTunnelProvider`
2. System calls provider's `startTunnel()` method
3. Provider initializes libbox and establishes gRPC connection
4. `resetTunnel()` method available for reconnection without full stop [lib/hiddifycore/hiddify_core_service.dart:245-259]()

**Desktop:**
1. FFI loads native library into process memory
2. Calls `setup()` exported function with directory paths
3. Library starts gRPC server on localhost
4. No separate service process required

**Sources:** [lib/hiddifycore/core_interface/core_interface_mobile.dart:22-210](), [lib/hiddifycore/core_interface/core_interface_desktop.dart:25-133](), [android/app/src/main/kotlin/com/hiddify/hiddify/MainActivity.kt:28-174]()

---

## Data Flow

The following diagram illustrates a typical connection flow:

```mermaid
sequenceDiagram
    participant UI as "UI Widget"
    participant CN as "ConnectionNotifier"
    participant CR as "ConnectionRepository"
    participant COR as "ConfigOptionRepository"
    participant HCS as "HiddifyCoreService"
    participant CI as "CoreInterface"
    participant NC as "Native Core"

    UI->>CN: toggleConnection()
    CN->>CR: connect(activeProfile, memoryLimit)
    CR->>CR: setup() (if needed)
    CR->>COR: fullOptionsOverrided(profileOverride)
    COR-->>CR: SingboxConfigOption
    CR->>HCS: changeOptions(options)
    HCS->>CI: bgClient.changeHiddifySettings()
    CI->>NC: gRPC ChangeHiddifySettingsRequest
    NC-->>CI: Response
    CR->>HCS: start(path, name, memoryLimit)
    HCS->>CI: setupBackground(path, name)
    CI->>NC: Method Channel "start" / FFI setup()
    NC-->>CI: CoreStatus.started
    HCS->>CI: bgClient.start(configPath)
    CI->>NC: gRPC StartRequest
    NC-->>CI: Success
    HCS-->>CR: Unit
    CR-->>CN: Unit
    
    loop Status Monitoring
        NC->>CI: gRPC CoreInfoResponse stream
        CI->>HCS: statusController.add()
        HCS->>CR: watchConnectionStatus()
        CR->>CN: Stream<ConnectionStatus>
        CN->>UI: AsyncData(Connected)
    end
```

**Key Steps:**

1. **Setup Phase** [lib/features/connection/data/connection_repository.dart:52-66](): Initialize gRPC channels and listeners
2. **Config Apply** [lib/features/connection/data/connection_repository.dart:100-120](): Merge base config with profile overrides
3. **Background Start** [lib/hiddifycore/core_interface/core_interface_mobile.dart:104-141](): Launch native service
4. **Core Start** [lib/hiddifycore/hiddify_core_service.dart:139-192](): Send start command with config path
5. **Status Stream** [lib/hiddifycore/hiddify_core_service.dart:425-463](): Monitor connection state changes

**Sources:** [lib/features/connection/notifier/connection_notifier.dart:127-159](), [lib/features/connection/data/connection_repository.dart:81-121](), [lib/hiddifycore/hiddify_core_service.dart:139-243]()

---

## Configuration System

Configuration management follows a layered override pattern:

```mermaid
graph LR
    subgraph "Base Configuration"
        DefaultValues["Default Values<br/>(ConfigOptions)"]
        SharedPreferences["SharedPreferences<br/>(User Settings)"]
    end
    
    subgraph "Profile Overrides"
        ProfileEntity["ProfileEntity<br/>(profile_entity.dart)"]
        ProfileOverride["profileOverride<br/>(Map<String, dynamic>)"]
    end
    
    subgraph "Merged Configuration"
        SingboxConfig["SingboxConfigOption<br/>(singbox_config_option.dart)"]
    end
    
    subgraph "Core Application"
        HiddifySettings["HiddifySettings<br/>(protobuf)"]
        ConfigJSON["Config JSON File<br/>(validated singbox config)"]
    end
    
    DefaultValues --> SharedPreferences
    SharedPreferences --> SingboxConfig
    
    ProfileEntity --> ProfileOverride
    ProfileOverride --> SingboxConfig
    
    SingboxConfig --> HiddifySettings
    SingboxConfig --> ConfigJSON
    
    HiddifySettings --> CoreClient["CoreClient.changeHiddifySettings()"]
    ConfigJSON --> CoreClient2["CoreClient.start(configPath)"]
```

### Configuration Layers

1. **Defaults**: Hardcoded in `ConfigOptions` static fields [lib/features/settings/data/config_option_repository.dart:18-266]()
2. **User Settings**: Persisted in `SharedPreferences`, override defaults
3. **Profile Overrides**: Per-profile settings stored in `ProfileEntity.profileOverride`
4. **Merged Config**: Combined into `SingboxConfigOption` [lib/features/settings/data/config_option_repository.dart:351-477]()

### Validation Pipeline

Configuration validation occurs at multiple stages:

1. **Input Validation** [lib/features/settings/data/config_option_repository.dart:102-119](): Preferences check validity before persistence
2. **Config Generation**: `fullOptionsOverrided()` merges and validates options
3. **Core Validation** [lib/hiddifycore/hiddify_core_service.dart:67-79](): `parse()` RPC validates singbox JSON format
4. **Application**: Core applies validated config and reports errors via status stream

**Sources:** [lib/features/settings/data/config_option_repository.dart:18-477](), [lib/singbox/model/singbox_config_option.dart](), [lib/hiddifycore/hiddify_core_service.dart:67-86]()

---

# Page: Cross-Platform Strategy

# Cross-Platform Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/change_version.sh](.github/change_version.sh)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.gitmodules](.gitmodules)
- [HISTORY.md](HISTORY.md)
- [Makefile](Makefile)
- [dependencies.properties](dependencies.properties)
- [ios/Podfile.lock](ios/Podfile.lock)
- [ios/Runner.xcodeproj/project.pbxproj](ios/Runner.xcodeproj/project.pbxproj)
- [lib/hiddifycore/hiddify_core_service_provider.dart](lib/hiddifycore/hiddify_core_service_provider.dart)
- [linux/flutter/generated_plugin_registrant.cc](linux/flutter/generated_plugin_registrant.cc)
- [linux/flutter/generated_plugins.cmake](linux/flutter/generated_plugins.cmake)
- [macos/Flutter/GeneratedPluginRegistrant.swift](macos/Flutter/GeneratedPluginRegistrant.swift)
- [macos/Podfile.lock](macos/Podfile.lock)
- [pubspec.lock](pubspec.lock)
- [pubspec.yaml](pubspec.yaml)
- [scripts/package_windows.ps1](scripts/package_windows.ps1)
- [windows/flutter/generated_plugin_registrant.cc](windows/flutter/generated_plugin_registrant.cc)
- [windows/flutter/generated_plugins.cmake](windows/flutter/generated_plugins.cmake)
- [windows/packaging/msix/make_config.yaml](windows/packaging/msix/make_config.yaml)

</details>



This document explains how Hiddify achieves cross-platform compatibility across multiple operating systems (Android, iOS, Windows, macOS, and Linux). It details the architecture, platform-specific implementations, and integration patterns that enable a consistent experience while leveraging each platform's unique capabilities.

For detailed information about building for specific platforms, see [Build System](#3), and for platform-specific implementation details, see [Platform Integration](#5).

## Architecture Overview

Hiddify achieves multi-platform support by maintaining approximately **90% shared codebase** across all platforms, with platform-specific code isolated behind abstraction layers. This approach maximizes code reuse while allowing native integration where required.

### Shared vs Platform-Specific Code Distribution

```mermaid
flowchart TB
    subgraph "Shared_Codebase_90_percent"
        DartCode["Flutter/Dart Code<br/>~90% Shared"]
        BusinessLogic["Business Logic<br/>Platform-Agnostic"]
        UIComponents["UI Components<br/>Material/Cupertino"]
        StateManagement["State Management<br/>Riverpod"]
    end

    subgraph "Platform_Abstraction_10_percent"
        PlatformInterface["Platform Interfaces<br/>Abstract Classes"]
        ConditionalImports["Conditional Imports<br/>_mobile.dart / _desktop.dart"]
    end

    subgraph "Platform_Native_Code"
        AndroidKotlin["Android<br/>Kotlin/Java"]
        iOSSwift["iOS<br/>Swift"]
        WindowsCpp["Windows<br/>C++"]
        MacOSSwift["macOS<br/>Swift/Objective-C"]
        LinuxCpp["Linux<br/>C++/GTK"]
    end

    subgraph "Libbox_Core_Go"
        LibboxGo["Libbox Core<br/>Go Language"]
        Bindings["Platform Bindings<br/>gomobile/FFI"]
    end

    DartCode --> BusinessLogic
    BusinessLogic --> PlatformInterface
    PlatformInterface --> ConditionalImports
    
    ConditionalImports -->|"Android"| AndroidKotlin
    ConditionalImports -->|"iOS"| iOSSwift
    ConditionalImports -->|"Windows"| WindowsCpp
    ConditionalImports -->|"macOS"| MacOSSwift
    ConditionalImports -->|"Linux"| LinuxCpp
    
    AndroidKotlin --> Bindings
    iOSSwift --> Bindings
    WindowsCpp --> Bindings
    MacOSSwift --> Bindings
    LinuxCpp --> Bindings
    Bindings --> LibboxGo
```

Sources: [pubspec.yaml:1-212](), [lib/hiddifycore/hiddify_core_service_provider.dart:1-14]()

The architecture consists of the following components:

1. **Shared Flutter/Dart Codebase (~90%)**: All UI components, business logic, state management, and data models
2. **Platform Abstraction Layer**: Abstract interfaces and conditional imports that define platform contracts
3. **Platform-Specific Native Code (~10%)**: Kotlin for Android, Swift for iOS, C++ for desktop platforms
4. **Libbox Core**: Go-based proxy engine with platform-specific bindings (gomobile for mobile, FFI for desktop)

## Platform Abstraction Strategy

Hiddify employs two primary patterns for platform abstraction:

### 1. Conditional Imports

Platform-specific implementations are selected at compile time using Dart's conditional import feature:

```
lib/hiddifycore/
  ├── hiddify_core_service.dart          # Abstract interface
  ├── hiddify_core_service_mobile.dart   # Mobile implementation
  └── hiddify_core_service_desktop.dart  # Desktop implementation
```

The main file conditionally imports the appropriate implementation:

```dart
export 'hiddify_core_service_mobile.dart'
    if (dart.library.io) 'hiddify_core_service_desktop.dart';
```

### 2. Runtime Platform Detection

For runtime adaptation, Flutter's `Platform` class and custom utilities detect the current platform:

```mermaid
flowchart TD
    PlatformCheck["Platform Detection<br/>dart:io Platform"]
    --> isDesktop{"isDesktop?"}
    
    isDesktop -->|"Windows/macOS/Linux"| DesktopPath["Desktop Code Path"]
    isDesktop -->|"Android/iOS"| MobilePath["Mobile Code Path"]
    
    DesktopPath --> FFIDirect["FFI Direct Binding<br/>HiddifyCoreNativeLibrary"]
    DesktopPath --> WindowManagement["window_manager<br/>tray_manager"]
    DesktopPath --> DesktopLibs["Desktop Native Libs<br/>.so/.dll/.dylib"]
    
    MobilePath --> MethodChannels["Method Channels<br/>Platform-specific"]
    MobilePath --> VPNServices["VPN Services<br/>VPNService/PacketTunnel"]
    MobilePath --> MobileLibs["Mobile Native Libs<br/>.aar/xcframework"]
    
    FFIDirect --> LibboxCore["Libbox Core"]
    DesktopLibs --> LibboxCore
    MethodChannels --> NativeWrapper["Native Wrapper"]
    MobileLibs --> NativeWrapper
    NativeWrapper --> LibboxCore
```

Sources: [pubspec.yaml:1-212](), [Makefile:42-51]()

## Platform-Specific Features and Implementation Details

### Mobile Platforms (Android & iOS)

Mobile platforms use Platform Channels to communicate between Flutter and native code. They also integrate with platform-specific services like VPN for network traffic interception.

#### Android Implementation

| Feature | Implementation | Files |
|---------|---------------|-------|
| VPN Service | Android's VPNService API | android/app/build.gradle |
| Proxy Service | Background service for Sing-box | android/app/src/main/... |
| Notifications | System notification service | android/app/src/main/... |
| Permissions | AndroidManifest permissions | android/app/src/main/AndroidManifest.xml |

Sources: [android/app/build.gradle:1-126](), [android/build.gradle:1-20]()

#### iOS Implementation

| Feature | Implementation | Files |
|---------|---------------|-------|
| VPN | NetworkExtension framework | ios/Runner/VPN/VPNManager.swift |
| Packet Tunnel | PacketTunnelProvider extension | ios/HiddifyPacketTunnel/PacketTunnelProvider.swift |
| App Groups | Shared data between app and extension | ios/Runner/Runner.entitlements |
| QR Scanner | Camera permissions | lib/features/common/qr_code_scanner_screen.dart |

Sources: [ios/Runner.xcodeproj/project.pbxproj:1-1179](), [ios/Runner/Runner.entitlements:1-23](), [lib/features/common/qr_code_scanner_screen.dart:1-415]()

### Desktop Platforms (Windows, macOS, Linux)

Desktop platforms use FFI (Foreign Function Interface) to interact with the Sing-box core library directly. They implement platform-specific features like system tray integration and window management.

```mermaid
flowchart TD
    WindowNotifier["WindowNotifier"]
    --> WindowManager["windowManager"]
    
    WindowNotifier --> TrayManager["trayManager"]
    
    WindowManager -->|"Windows"| Win32Window["Win32Window"]
    WindowManager -->|"macOS"| NSWindow["NSWindow"]
    WindowManager -->|"Linux"| GTKWindow["GTKWindow"]
    
    TrayManager -->|"Windows"| WindowsTray["WindowsTray"]
    TrayManager -->|"macOS"| MacMenuBar["MacMenuBar"]
    TrayManager -->|"Linux"| AppIndicator["AppIndicator"]
    
    ConnectionPlatformSource["ConnectionPlatformSource"]
    --> checkPrivilege{"checkPrivilege()"}
    
    checkPrivilege -->|"Windows"| OpenProcessToken["OpenProcessToken()"]
    checkPrivilege -->|"Linux/macOS"| geteuid["geteuid()"]
```

Sources: [windows/runner/main.cpp:1-64](), [linux/my_application.cc:1-145](), [macos/Runner/Configs/AppInfo.xcconfig:1-15]()

## Libbox Core Integration

Hiddify integrates with the Libbox core (written in Go) through platform-specific bindings. The core version is managed centrally and downloaded during the build process.

### Core Version Management

The Libbox core version is defined in `dependencies.properties` and used by the Makefile to download platform-specific binaries:

```makefile
# Core version from dependencies.properties
core.version=4.0.4

# Download URL construction
CORE_URL=https://github.com/hiddify/hiddify-next-core/releases/download/v$(core.version)
```

Sources: [dependencies.properties:1-1](), [Makefile:48-56]()

### Platform-Specific Bindings

#### Libbox Core Integration by Platform

```mermaid
flowchart TD
    subgraph "Build_System"
        Makefile["Makefile"]
        DepProps["dependencies.properties<br/>core.version=4.0.4"]
    end

    subgraph "Platform_Bindings"
        AndroidAAR["Android<br/>hiddify-core-android.tar.gz<br/>→ android/app/libs/"]
        iOSFramework["iOS<br/>hiddify-core-ios.tar.gz<br/>→ ios/Frameworks/HiddifyCore.xcframework"]
        WindowsDLL["Windows<br/>hiddify-core-windows-amd64.tar.gz<br/>→ hiddify-core/bin/"]
        MacOSDylib["macOS<br/>hiddify-core-macos.tar.gz<br/>→ hiddify-core/bin/"]
        LinuxSO["Linux<br/>hiddify-core-linux-amd64.tar.gz<br/>→ hiddify-core/bin/"]
    end

    subgraph "Integration_Methods"
        GomobileBind["gomobile bind<br/>Android/iOS"]
        FFIBindings["FFI Bindings<br/>Desktop Platforms"]
    end

    Makefile --> DepProps
    DepProps --> AndroidAAR
    DepProps --> iOSFramework
    DepProps --> WindowsDLL
    DepProps --> MacOSDylib
    DepProps --> LinuxSO

    AndroidAAR --> GomobileBind
    iOSFramework --> GomobileBind
    WindowsDLL --> FFIBindings
    MacOSDylib --> FFIBindings
    LinuxSO --> FFIBindings

    GomobileBind --> LibboxCore["Libbox Core<br/>Go Implementation"]
    FFIBindings --> LibboxCore
```

Sources: [Makefile:468-506](), [dependencies.properties:1-1]()

### Platform Integration Details

| Platform | Library Format | Integration Method | Download Target | Library Output Path |
|----------|---------------|-------------------|-----------------|---------------------|
| Android | AAR | gomobile + JNI | `android-libs` | `android/app/libs/` |
| iOS | xcframework | gomobile + Swift | `ios-libs` | `ios/Frameworks/HiddifyCore.xcframework` |
| Windows | DLL | FFI | `windows-libs` | `hiddify-core/bin/` |
| macOS | Dylib | FFI | `macos-libs` | `hiddify-core/bin/` |
| Linux (x64) | SO | FFI | `linux-amd64-libs` | `hiddify-core/bin/` |
| Linux (arm64) | SO | FFI | `linux-arm64-libs` | `hiddify-core/bin/` |

Sources: [Makefile:468-506](), [pubspec.yaml:198-204]()

#### Desktop FFI Bindings

Desktop platforms use FFI to directly call Libbox core functions. The bindings are generated using `ffigen`:

```yaml
# pubspec.yaml ffigen configuration
ffigen:
  name: "HiddifyCoreNativeLibrary"
  description: "Bindings to Hiddify Core Library"
  output: "lib/gen/hiddify_core_generated_bindings.dart"
  headers:
    entry-points:
      - "hiddify-core/bin/desktop.h"
```

Sources: [pubspec.yaml:198-204]()

#### Mobile Platform Channels

Mobile platforms use Method Channels to communicate between Flutter and native code, which then interfaces with the Libbox core through gomobile-generated bindings.

Sources: [android/app/build.gradle:1-126](), [ios/Runner.xcodeproj/project.pbxproj:1-1328]()

## Plugin and Dependency Management

Hiddify leverages Flutter plugins to access platform-specific functionality. Plugins are registered through auto-generated platform-specific registration code.

### Plugin Registration by Platform

#### Desktop Plugin Architecture

```mermaid
flowchart TD
    subgraph "Windows_Plugins"
        WinApp["Windows App<br/>main.cpp"]
        --> WinRegistrar["generated_plugin_registrant.cc"]
        
        WinRegistrar --> app_links_win["app_links"]
        WinRegistrar --> dynamic_color_win["dynamic_color"]
        WinRegistrar --> flutter_timezone_win["flutter_timezone"]
        WinRegistrar --> screen_retriever_win["screen_retriever_windows"]
        WinRegistrar --> sentry_flutter_win["sentry_flutter"]
        WinRegistrar --> share_plus_win["share_plus"]
        WinRegistrar --> sqlite3_win["sqlite3_flutter_libs"]
        WinRegistrar --> tray_manager_win["tray_manager"]
        WinRegistrar --> url_launcher_win["url_launcher_windows"]
        WinRegistrar --> vclibs_win["vclibs"]
        WinRegistrar --> window_manager_win["window_manager"]
    end
    
    subgraph "Linux_Plugins"
        LinuxApp["Linux App<br/>my_application.cc"]
        --> LinuxRegistrar["generated_plugin_registrant.cc"]
        
        LinuxRegistrar --> dynamic_color_linux["dynamic_color"]
        LinuxRegistrar --> flutter_timezone_linux["flutter_timezone"]
        LinuxRegistrar --> gtk_linux["gtk"]
        LinuxRegistrar --> screen_retriever_linux["screen_retriever_linux"]
        LinuxRegistrar --> sentry_flutter_linux["sentry_flutter"]
        LinuxRegistrar --> sqlite3_linux["sqlite3_flutter_libs"]
        LinuxRegistrar --> tray_manager_linux["tray_manager"]
        LinuxRegistrar --> url_launcher_linux["url_launcher_linux"]
        LinuxRegistrar --> window_manager_linux["window_manager"]
    end
    
    subgraph "macOS_Plugins"
        MacApp["macOS App<br/>AppDelegate.swift"]
        --> MacRegistrar["GeneratedPluginRegistrant.swift"]
        
        MacRegistrar --> app_links_mac["app_links"]
        MacRegistrar --> device_info_mac["device_info_plus"]
        MacRegistrar --> dynamic_color_mac["dynamic_color"]
        MacRegistrar --> file_picker_mac["file_picker"]
        MacRegistrar --> flutter_timezone_mac["flutter_timezone"]
        MacRegistrar --> in_app_review_mac["in_app_review"]
        MacRegistrar --> mobile_scanner_mac["mobile_scanner"]
        MacRegistrar --> network_info_mac["network_info_plus"]
        MacRegistrar --> package_info_mac["package_info_plus"]
        MacRegistrar --> path_provider_mac["path_provider_foundation"]
        MacRegistrar --> screen_retriever_mac["screen_retriever_macos"]
        MacRegistrar --> sentry_flutter_mac["sentry_flutter"]
        MacRegistrar --> share_plus_mac["share_plus"]
        MacRegistrar --> shared_prefs_mac["shared_preferences_foundation"]
        MacRegistrar --> sqlite3_mac["sqlite3_flutter_libs"]
        MacRegistrar --> tray_manager_mac["tray_manager"]
        MacRegistrar --> url_launcher_mac["url_launcher_macos"]
        MacRegistrar --> window_manager_mac["window_manager"]
    end
```

Sources: [windows/flutter/generated_plugins.cmake:1-35](), [windows/flutter/generated_plugin_registrant.cc:1-45](), [linux/flutter/generated_plugins.cmake:1-33](), [linux/flutter/generated_plugin_registrant.cc:1-48](), [macos/Flutter/GeneratedPluginRegistrant.swift:1-47]()

### Platform-Specific Dependencies

#### Native Dependencies by Platform

| Platform | Dependency Manager | Key Dependencies | Configuration File |
|----------|-------------------|------------------|-------------------|
| iOS | CocoaPods | HiddifyCore.xcframework, Sentry, GoogleMLKit | `ios/Podfile.lock` |
| macOS | CocoaPods | Flutter plugins, Sentry, sqlite3 | `macos/Podfile.lock` |
| Android | Gradle | Android SDK, NDK, gRPC, Wire | `android/app/build.gradle` |
| Windows | CMake | vclibs, native C++ plugins | `windows/CMakeLists.txt` |
| Linux | CMake + apt | GTK3, libayatana-appindicator | `linux/CMakeLists.txt` |

Sources: [ios/Podfile.lock:1-278](), [macos/Podfile.lock:1-167](), [android/app/build.gradle:1-126]()

### Shared Flutter Dependencies

Common dependencies across all platforms are defined in `pubspec.yaml`:

```yaml
dependencies:
  flutter:
    sdk: flutter
  
  # State Management
  hooks_riverpod: ^2.4.10
  flutter_hooks: ^0.20.5
  riverpod_annotation: ^2.3.4
  
  # Data Persistence
  drift: ^2.21.0
  drift_flutter: ^0.2.1
  shared_preferences: ^2.5.2
  
  # Networking
  dio: ^5.4.1
  grpc: ^4.0.1
  
  # Platform Integration
  ffi: ^2.1.2
  path_provider: ^2.1.1
  window_manager: ^0.5.0  # Desktop only
  tray_manager: ^0.5.0    # Desktop only
```

Sources: [pubspec.yaml:14-46](), [pubspec.lock:1-1470]()

## Build System and Multi-Platform Compilation

Hiddify uses a comprehensive build system with a **build matrix strategy** that compiles for 6 platforms simultaneously through GitHub Actions.

### Build Matrix Architecture

#### Build Matrix Configuration

```mermaid
flowchart TD
    GitHubActions["GitHub Actions<br/>build.yml"]
    --> BuildMatrix["Build Matrix Strategy<br/>fail-fast: false"]
    
    BuildMatrix --> AndroidAPK["Platform: android-apk<br/>OS: ubuntu-latest<br/>Targets: apk"]
    BuildMatrix --> AndroidAAB["Platform: android-aab<br/>OS: ubuntu-latest<br/>Targets: aab"]
    BuildMatrix --> Windows["Platform: windows<br/>OS: windows-latest<br/>Targets: exe,msix,zip"]
    BuildMatrix --> LinuxAMD64["Platform: linux-amd64<br/>OS: ubuntu-22.04<br/>Targets: deb,gz"]
    BuildMatrix --> MacOS["Platform: macos<br/>OS: macos-15<br/>Targets: dmg,pkg"]
    BuildMatrix --> iOS["Platform: ios<br/>OS: macos-15<br/>Targets: ipa"]
    
    AndroidAPK --> Fastforge1["fastforge package<br/>--platform android<br/>--targets apk"]
    AndroidAAB --> Fastforge2["fastforge package<br/>--platform android<br/>--targets aab"]
    Windows --> Fastforge3["fastforge package<br/>--platform windows<br/>--targets exe,msix,zip"]
    LinuxAMD64 --> Fastforge4["fastforge package<br/>--platform linux<br/>--targets deb,gz"]
    MacOS --> Fastforge5["fastforge package<br/>--platform macos<br/>--targets dmg,pkg"]
    iOS --> Fastforge6["fastforge package<br/>--platform ios<br/>--targets ipa"]
    
    Fastforge1 --> Artifacts["Build Artifacts"]
    Fastforge2 --> Artifacts
    Fastforge3 --> Artifacts
    Fastforge4 --> Artifacts
    Fastforge5 --> Artifacts
    Fastforge6 --> Artifacts
```

Sources: [.github/workflows/build.yml:58-110](), [Makefile:266-466]()

### Platform Build Pipeline

Each platform follows this build pipeline:

```mermaid
flowchart LR
    Checkout["Checkout Code"]
    --> SetupFlutter["Setup Flutter<br/>v3.38.5"]
    --> InstallDeps["Install Dependencies<br/>make platform-install-deps"]
    --> Prepare["Prepare Build<br/>make platform-prepare"]
    --> DownloadCore["Download Libbox Core<br/>make platform-libs"]
    --> CodeGen["Code Generation<br/>flutter pub get<br/>build_runner"]
    --> BuildRelease["Build Release<br/>make platform-release"]
    --> PackageArtifacts["Package Artifacts<br/>Copy to out/"]
    --> UploadArtifacts["Upload Artifacts"]
```

Sources: [.github/workflows/build.yml:111-352](), [Makefile:80-111]()

### Makefile Build Targets

The Makefile defines a hierarchical structure of build targets:

| Command | Purpose | Key Actions |
|---------|---------|-------------|
| `make get` | Install Dart dependencies | `flutter pub get` |
| `make gen` | Generate code | `dart run build_runner build` |
| `make translate` | Generate translations | `dart run slang` |
| `make *-prepare` | Platform-specific preparation | Download libs, install deps, code gen |
| `make *-libs` | Download Libbox core | Fetch from GitHub releases |
| `make *-release` | Build platform release | Execute fastforge package |

### Platform-Specific Assets

Platform-specific assets are downloaded during the prepare phase:

```makefile
# Android
android-libs:
	$(MKDIR) $(ANDROID_OUT)
	curl -L $(CORE_URL)/$(CORE_NAME)-android.tar.gz | tar xz -C $(ANDROID_OUT)/

# iOS
ios-libs:
	mkdir -p $(IOS_OUT)
	rm -rf $(IOS_OUT)/HiddifyCore.xcframework
	curl -L $(CORE_URL)/$(CORE_NAME)-ios.tar.gz | tar xz -C "$(IOS_OUT)"

# Windows
windows-libs:
	$(MKDIR) $(DESKTOP_OUT)
	curl -L $(CORE_URL)/$(CORE_NAME)-windows-amd64.tar.gz | tar xz -C $(DESKTOP_OUT)/

# macOS
macos-libs:
	mkdir -p $(DESKTOP_OUT)
	curl -L $(CORE_URL)/$(CORE_NAME)-macos.tar.gz | tar xz -C $(DESKTOP_OUT)

# Linux
linux-amd64-libs:
	mkdir -p $(DESKTOP_OUT)
	curl -L $(CORE_URL)/$(CORE_NAME)-linux-amd64.tar.gz | tar xz -C $(DESKTOP_OUT)/
```

Sources: [Makefile:468-506]()

## Distribution and Release Management

### Multi-Platform Release Pipeline

```mermaid
flowchart TD
    Developer["Developer"] -->|"push tag vX.Y.Z"| GitTag["Git Tag Created"]
    
    GitTag --> TriggerWorkflow["Trigger Release Workflow<br/>build.yml"]
    
    TriggerWorkflow --> TestJob["Test Job<br/>ubuntu-latest<br/>flutter test"]
    
    TestJob --> BuildMatrix["Build Matrix<br/>6 platforms simultaneously"]
    
    BuildMatrix --> AndroidBuilds["Android Builds<br/>APK (arm64, arm7, x86_64)<br/>AAB (Google Play)"]
    BuildMatrix --> iOSBuild["iOS Build<br/>IPA (universal)"]
    BuildMatrix --> WindowsBuilds["Windows Builds<br/>EXE (setup)<br/>MSIX (store)<br/>ZIP (portable)"]
    BuildMatrix --> MacOSBuilds["macOS Builds<br/>DMG (installer)<br/>PKG (installer)"]
    BuildMatrix --> LinuxBuilds["Linux Builds<br/>AppImage (portable)<br/>DEB (Debian/Ubuntu)"]
    
    AndroidBuilds --> Signing1["Code Signing<br/>Android Keystore"]
    iOSBuild --> Signing2["Code Signing<br/>Apple Certificates"]
    WindowsBuilds --> Signing3["Code Signing<br/>Windows PFX"]
    MacOSBuilds --> Signing4["Code Signing<br/>Apple Certificates"]
    LinuxBuilds --> NoSigning["No Signing Required"]
    
    Signing1 --> GitHubRelease["GitHub Release<br/>Draft/Production"]
    Signing2 --> GitHubRelease
    Signing3 --> GitHubRelease
    Signing4 --> GitHubRelease
    NoSigning --> GitHubRelease
    
    Signing1 --> GooglePlay["Google Play<br/>Beta Track"]
    Signing2 --> TestFlight["TestFlight<br/>Apple App Store"]
    Signing3 --> MSStore["Microsoft Store"]
    Signing3 --> WinGet["WinGet Repository"]
```

Sources: [.github/workflows/build.yml:1-523](), [.github/change_version.sh:1-40]()

### Version Management and Tagging

Version management is handled through a shell script that updates version numbers across all platform-specific configuration files:

| File | Version Field | Example |
|------|--------------|---------|
| `pubspec.yaml` | `version: X.Y.Z+BUILD` | `version: 4.0.4+40004` |
| `windows/packaging/msix/make_config.yaml` | `msix_version: X.Y.Z.0` | `msix_version: 4.0.4.0` |
| `ios/Runner.xcodeproj/project.pbxproj` | `MARKETING_VERSION` / `CURRENT_PROJECT_VERSION` | `MARKETING_VERSION = 4.0.4` / `CURRENT_PROJECT_VERSION = 40004` |
| `dependencies.properties` | `core.version` | `core.version=4.0.4` |

Sources: [.github/change_version.sh:1-40](), [pubspec.yaml:4-4](), [windows/packaging/msix/make_config.yaml:4-4](), [dependencies.properties:1-1]()

### Platform-Specific Distribution Channels

- **Android**: Google Play Store (beta track) via `r0adkll/upload-google-play` action
- **iOS**: TestFlight via `Apple-Actions/upload-testflight-build` action
- **Windows**: Microsoft Store (MSIX), WinGet repository, Direct download (EXE/ZIP)
- **macOS**: Direct download (DMG/PKG), Homebrew cask (future)
- **Linux**: Direct download (AppImage/DEB), Package repositories (future)

Sources: [.github/workflows/build.yml:464-522]()

## Conclusion

Hiddify's cross-platform strategy allows efficient development across multiple platforms while maintaining a consistent user experience. By using Flutter for the UI layer and platform-specific implementations for native functionality, Hiddify can leverage the best of both worlds: cross-platform efficiency and native platform capabilities.

The architecture's layered approach with clean separation of concerns enables the team to maintain a single codebase while adapting to the unique requirements of each platform. The comprehensive build system ensures that users on all platforms receive high-quality, platform-appropriate packages.

Sources: [pubspec.yaml:1-176](), [Makefile:1-233](), [dependencies.properties:1-1]()

---

# Page: Core Service Layer

# Core Service Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [android/app/src/main/kotlin/com/hiddify/hiddify/MainActivity.kt](android/app/src/main/kotlin/com/hiddify/hiddify/MainActivity.kt)
- [lib/bootstrap.dart](lib/bootstrap.dart)
- [lib/core/utils/laststeam.dart](lib/core/utils/laststeam.dart)
- [lib/features/connection/data/connection_repository.dart](lib/features/connection/data/connection_repository.dart)
- [lib/features/connection/notifier/connection_notifier.dart](lib/features/connection/notifier/connection_notifier.dart)
- [lib/features/deep_link/notifier/deep_link_notifier.dart](lib/features/deep_link/notifier/deep_link_notifier.dart)
- [lib/features/system_tray/notifier/system_tray_notifier.dart](lib/features/system_tray/notifier/system_tray_notifier.dart)
- [lib/features/system_tray/widget/system_tray_wrapper.dart](lib/features/system_tray/widget/system_tray_wrapper.dart)
- [lib/features/window/notifier/window_notifier.dart](lib/features/window/notifier/window_notifier.dart)
- [lib/features/window/widget/window_wrapper.dart](lib/features/window/widget/window_wrapper.dart)
- [lib/hiddifycore/core_interface/core_interface.dart](lib/hiddifycore/core_interface/core_interface.dart)
- [lib/hiddifycore/core_interface/core_interface_desktop.dart](lib/hiddifycore/core_interface/core_interface_desktop.dart)
- [lib/hiddifycore/core_interface/core_interface_mobile.dart](lib/hiddifycore/core_interface/core_interface_mobile.dart)
- [lib/hiddifycore/hiddify_core_service.dart](lib/hiddifycore/hiddify_core_service.dart)
- [lib/singbox/model/core_status.dart](lib/singbox/model/core_status.dart)

</details>



## Purpose and Scope

The Core Service Layer provides the critical bridge between the Flutter application and the native Go-based proxy engine (`libbox`/`hiddify-core`). This layer abstracts platform-specific implementations and provides a unified API for connection management, configuration validation, status monitoring, and log streaming. It consists of three main components: `HiddifyCoreService` (the main orchestrator), `CoreInterface` (the platform abstraction layer), and platform-specific implementations for mobile and desktop.

For information about how this layer is used by higher-level business logic, see [Connection Management](#4.3). For details on Android and iOS native implementations, see [Android Implementation](#5.1) and [iOS Implementation](#5.2).

---

## Architecture Overview

```mermaid
graph TB
    subgraph "Flutter Layer"
        ConnectionRepository["ConnectionRepository"]
        ConfigRepo["ConfigOptionRepository"]
        ProfileRepo["ProfileRepository"]
    end
    
    subgraph "Core Service Layer"
        HiddifyCoreService["HiddifyCoreService<br/>Main orchestrator"]
        CoreInterface["CoreInterface<br/>Abstract base class"]
        
        subgraph "Platform Implementations"
            MobileImpl["CoreInterfaceMobile<br/>Method channels + gRPC"]
            DesktopImpl["CoreInterfaceDesktop<br/>FFI + gRPC"]
        end
    end
    
    subgraph "Native Layer"
        subgraph "gRPC Channels"
            FgClient["fgClient<br/>Foreground service"]
            BgClient["bgClient<br/>Background service"]
        end
        
        subgraph "Go Core"
            CoreService["Core gRPC Service<br/>CoreClient"]
            LibBox["libbox/sing-box<br/>Proxy engine"]
        end
    end
    
    ConnectionRepository --> HiddifyCoreService
    ConfigRepo --> HiddifyCoreService
    ProfileRepo --> HiddifyCoreService
    
    HiddifyCoreService --> CoreInterface
    CoreInterface --> MobileImpl
    CoreInterface --> DesktopImpl
    
    MobileImpl --> FgClient
    MobileImpl --> BgClient
    DesktopImpl --> FgClient
    
    FgClient --> CoreService
    BgClient --> CoreService
    CoreService --> LibBox
    
    HiddifyCoreService -.Status & Logs.-> CoreInterface
```

**Sources:** [lib/hiddifycore/hiddify_core_service.dart](), [lib/hiddifycore/core_interface/core_interface.dart](), [lib/features/connection/data/connection_repository.dart]()

---

## HiddifyCoreService

`HiddifyCoreService` is the main orchestrator class that provides a high-level API for managing the proxy core. It handles setup, lifecycle management, configuration validation, and real-time monitoring.

### Key Responsibilities

| Responsibility | Methods | Description |
|----------------|---------|-------------|
| Initialization | `init()`, `setup()` | Initialize core and establish gRPC connections |
| Lifecycle | `start()`, `stop()`, `restart()` | Control service execution |
| Configuration | `validateConfigByPath()`, `changeOptions()` | Validate and apply configuration |
| Monitoring | `watchStatus()`, `watchLogs()`, `watchStats()` | Stream real-time data |
| Proxy Management | `selectOutbound()`, `urlTest()`, `watchGroup()` | Manage proxy selection |
| WARP | `generateWarpConfig()` | Generate Cloudflare WARP configuration |

### Class Structure

```mermaid
classDiagram
    class HiddifyCoreService {
        +Ref ref
        +CoreInterface core
        +CoreStatus currentState
        +BehaviorSubject~CoreStatus~ statusController
        +BehaviorSubject~List~LogMessage~~ logController
        +init() TaskEither~String,Unit~
        +setup() TaskEither~String,Unit~
        +start(path, name, disableMemoryLimit) TaskEither~ConnectionFailure,Unit~
        +stop() TaskEither~String,Unit~
        +restart(path, name, disableMemoryLimit) TaskEither~String,Unit~
        +validateConfigByPath(path, tempPath, debug) TaskEither~String,Unit~
        +changeOptions(options) TaskEither~String,Unit~
        +watchStatus() Stream~CoreStatus~
        +watchLogs(path) Stream~List~LogMessage~~
        +watchGroup() Stream~OutboundGroup~
        +selectOutbound(groupTag, outboundTag) TaskEither~String,Unit~
        +urlTest(tag) TaskEither~String,Unit~
    }
    
    class CoreInterface {
        <<abstract>>
        +CoreClient fgClient
        +CoreClient bgClient
        +setup(directories, debug, mode) Future~String~
        +setupBackground(path, name) Future~CoreStatus~
        +stop() Future~bool~
        +isSingleChannel() bool
    }
    
    class CoreInterfaceMobile {
        +MethodChannel methodChannel
        +EventChannel statusChannel
        +EventChannel alertsChannel
        +setup(directories, debug, mode) Future~String~
        +setupBackground(path, name) Future~CoreStatus~
        +stop() Future~bool~
    }
    
    class CoreInterfaceDesktop {
        +HiddifyCoreNativeLibrary _box
        +setup(directories, debug, mode) Future~String~
        +stop() Future~bool~
    }
    
    HiddifyCoreService --> CoreInterface
    CoreInterface <|-- CoreInterfaceMobile
    CoreInterface <|-- CoreInterfaceDesktop
```

**Sources:** [lib/hiddifycore/hiddify_core_service.dart:32-568]()

### Initialization Flow

The initialization process establishes gRPC connections and starts listening for status and logs:

```mermaid
sequenceDiagram
    participant Bootstrap
    participant HiddifyCoreService
    participant CoreInterface
    participant Native
    
    Bootstrap->>HiddifyCoreService: init()
    HiddifyCoreService->>HiddifyCoreService: setup()
    HiddifyCoreService->>CoreInterface: setup(directories, debug, mode)
    CoreInterface->>Native: Initialize gRPC server
    Native-->>CoreInterface: Port ready
    CoreInterface->>CoreInterface: Create fgClient & bgClient
    CoreInterface-->>HiddifyCoreService: Success
    HiddifyCoreService->>CoreInterface: startListeningLogs("fg", fgClient)
    HiddifyCoreService->>CoreInterface: startListeningStatus("bg", bgClient)
    HiddifyCoreService->>HiddifyCoreService: statusController.add(currentState)
```

**Sources:** [lib/hiddifycore/hiddify_core_service.dart:46-113](), [lib/bootstrap.dart:90]()

---

## CoreInterface Abstraction

`CoreInterface` provides a platform-agnostic API for communicating with the native core. It maintains two gRPC client instances:

- **`fgClient`**: Foreground client for parsing and configuration operations
- **`bgClient`**: Background client for runtime service operations (start/stop/status)

### Platform Detection

The actual implementation is selected at compile-time using conditional imports:

[lib/hiddifycore/hiddify_core_service.dart:23-24]()

```dart
import 'package:hiddify/hiddifycore/core_interface/core_interface_wrapper_stub.dart'
    if (dart.library.io) 'package:hiddify/hiddifycore/core_interface/core_interface_wrapper.dart';
```

The `getCoreInterface()` function returns the appropriate implementation based on the platform.

**Sources:** [lib/hiddifycore/core_interface/core_interface.dart:1-54]()

---

## Platform Implementations

### Mobile Implementation (CoreInterfaceMobile)

On mobile platforms (Android/iOS), the core runs as a separate system service (VPNService on Android, Network Extension on iOS). Communication occurs through:

1. **Method Channels**: For lifecycle control (`setup`, `start`, `stop`)
2. **Event Channels**: For status and alerts streaming
3. **gRPC**: For data exchange and control commands

#### Communication Channels

| Channel | Type | Purpose | Port |
|---------|------|---------|------|
| `com.hiddify.app/method` | MethodChannel | Lifecycle commands | N/A |
| `com.hiddify.app/service.status` | EventChannel | Status updates | N/A |
| `com.hiddify.app/service.alerts` | EventChannel | Alert notifications | N/A |
| Foreground gRPC | gRPC | Parsing & config | 17078 |
| Background gRPC | gRPC | Runtime service | 17079 |

#### Setup Process

```mermaid
sequenceDiagram
    participant Flutter
    participant MethodChannel
    participant Native as Native Service
    participant gRPC as gRPC Server
    
    Flutter->>MethodChannel: setup(baseDir, workingDir, tempDir, grpcPort, mode, debug)
    MethodChannel->>Native: Initialize core
    Native->>gRPC: Start gRPC server on port 17078
    gRPC-->>Native: Server ready
    Native-->>MethodChannel: Success
    MethodChannel-->>Flutter: Complete
    Flutter->>gRPC: Create CoreClient connections
    Flutter->>gRPC: sayHello() test
    gRPC-->>Flutter: Hello response
```

**Sources:** [lib/hiddifycore/core_interface/core_interface_mobile.dart:39-101]()

#### Background Service Startup

Starting the background service on mobile involves coordination between Flutter and the native system service:

[lib/hiddifycore/core_interface/core_interface_mobile.dart:104-141]()

The process includes:
1. Stopping any existing service
2. Invoking native `start` command via MethodChannel
3. Waiting for status updates via EventChannel
4. Checking gRPC port availability
5. Returning status or error

**Sources:** [lib/hiddifycore/core_interface/core_interface_mobile.dart:22-178]()

### Desktop Implementation (CoreInterfaceDesktop)

On desktop platforms, the core is embedded directly in the application using FFI (Foreign Function Interface). There is no separate service process.

#### FFI Binding

The desktop implementation loads the native library dynamically:

[lib/hiddifycore/core_interface/core_interface_desktop.dart:26-48]()

Library paths by platform:
- **Windows**: `hiddify-core.dll`
- **macOS**: `hiddify-core.dylib`
- **Linux**: `hiddify-core.so`

#### Simplified Architecture

On desktop, `fgClient` and `bgClient` point to the same gRPC endpoint since there's no separate service process:

```mermaid
graph LR
    Flutter["Flutter App"] -->|FFI| NativeLib["hiddify-core library"]
    Flutter -->|gRPC| gRPCServer["gRPC Server<br/>localhost:17078"]
    NativeLib --> gRPCServer
    gRPCServer --> SingBox["sing-box engine"]
```

**Sources:** [lib/hiddifycore/core_interface/core_interface_desktop.dart:25-133]()

---

## gRPC Communication

The core service uses gRPC for bidirectional communication between Flutter and the Go-based native core. Two main service interfaces are used:

### CoreClient Service

The primary interface for core operations, defined in protobuf:

| RPC Method | Request | Response | Purpose |
|------------|---------|----------|---------|
| `parse` | `ParseRequest` | `ParseResponse` | Validate and parse configuration |
| `start` | `StartRequest` | `CoreServiceResponse` | Start proxy service |
| `stop` | `Empty` | `CoreServiceResponse` | Stop proxy service |
| `restart` | `StartRequest` | `CoreServiceResponse` | Restart proxy service |
| `coreInfoListener` | `Empty` | `Stream<CoreInfoResponse>` | Status updates stream |
| `logListener` | `LogRequest` | `Stream<LogMessage>` | Logs stream |
| `outboundsInfo` | `Empty` | `Stream<OutboundsInfo>` | Proxy groups stream |
| `selectOutbound` | `SelectOutboundRequest` | `SelectOutboundResponse` | Select proxy |
| `urlTest` | `UrlTestRequest` | `UrlTestResponse` | Test proxy latency |
| `changeHiddifySettings` | `ChangeHiddifySettingsRequest` | `CoreServiceResponse` | Update settings |
| `generateWarpConfig` | `GenerateWarpConfigRequest` | `GenerateWarpConfigResponse` | Generate WARP config |

### Stream Management

`HiddifyCoreService` manages multiple concurrent streams using RxDart:

[lib/hiddifycore/hiddify_core_service.dart:40-43]()

```dart
final statusController = BehaviorSubject<CoreStatus>();
final logController = BehaviorSubject<List<LogMessage>>();
final Map<String, StreamSubscription?> subscriptions = {};
```

The `listenSingle()` method ensures only one subscription exists per key:

[lib/hiddifycore/hiddify_core_service.dart:504-527]()

**Sources:** [lib/hiddifycore/generated/v2/hcore/hcore_service.pbgrpc.dart](), [lib/hiddifycore/hiddify_core_service.dart:431-486]()

---

## Service Lifecycle

### Start Sequence

```mermaid
sequenceDiagram
    participant Notifier as ConnectionNotifier
    participant Repo as ConnectionRepository
    participant Service as HiddifyCoreService
    participant Core as CoreInterface
    participant Native as Native Core
    
    Notifier->>Repo: connect(profile, disableMemoryLimit)
    Repo->>Repo: applyConfigOption(profile)
    Repo->>Service: changeOptions(config)
    Service->>Core: fgClient.changeHiddifySettings()
    Service->>Core: bgClient.changeHiddifySettings()
    Repo->>Service: start(path, name, disableMemoryLimit)
    Service->>Service: statusController.add(STARTING)
    Service->>Core: setupBackground(path, name)
    Core->>Native: Start VPN/TUN service
    Native-->>Core: Service started
    Core->>Core: startListeningLogs("bg", bgClient)
    Core->>Core: startListeningStatus("bg", bgClient)
    Core-->>Service: CoreStatus.started()
    Service->>Native: bgClient.start(StartRequest)
    Native-->>Service: Success
    Service->>Service: statusController.add(STARTED)
```

**Sources:** [lib/hiddifycore/hiddify_core_service.dart:139-192](), [lib/features/connection/data/connection_repository.dart:80-86]()

### Stop Sequence

```mermaid
sequenceDiagram
    participant Notifier as ConnectionNotifier
    participant Repo as ConnectionRepository
    participant Service as HiddifyCoreService
    participant Core as CoreInterface
    participant Native as Native Core
    
    Notifier->>Repo: disconnect()
    Repo->>Service: stop()
    Service->>Service: statusController.add(STOPPING)
    Service->>Native: bgClient.stop()
    Native-->>Service: Stopped
    Service->>Core: stop()
    Core->>Native: Stop native service
    Native-->>Core: Service stopped
    Service->>Service: statusController.add(STOPPED)
```

**Sources:** [lib/hiddifycore/hiddify_core_service.dart:194-215]()

### Restart Optimization

The restart operation is optimized to avoid full stop/start cycles:

[lib/hiddifycore/hiddify_core_service.dart:217-243]()

This sends a `restart` command with `delayStart: true` to the background service, allowing configuration changes without dropping connections unnecessarily.

**Sources:** [lib/hiddifycore/hiddify_core_service.dart:139-243]()

---

## Status and Log Management

### Status Streaming

Status updates flow from the native core through gRPC to Flutter:

```mermaid
graph LR
    Native["Native Core"] -->|gRPC Stream| BgClient["bgClient.coreInfoListener()"]
    BgClient -->|CoreInfoResponse| Service["HiddifyCoreService"]
    Service -->|CoreStatus| Controller["statusController<br/>BehaviorSubject"]
    Controller -->|Stream| Repository["ConnectionRepository"]
    Repository -->|ConnectionStatus| Notifier["ConnectionNotifier"]
    Notifier -->|AsyncValue| UI["UI Widgets"]
```

The `startListeningStatus()` method sets up the stream with error handling:

[lib/hiddifycore/hiddify_core_service.dart:431-464]()

Status is mapped from protobuf `CoreInfoResponse` to the Dart `CoreStatus` sealed class:

[lib/singbox/model/core_status.dart:36-69]()

### Log Streaming

Logs are buffered and streamed to the UI:

[lib/hiddifycore/hiddify_core_service.dart:466-486]()

Key features:
- Configurable log level filtering
- Buffer limit of 300 messages
- Dual stream support (foreground + background)
- Log level mapping between core and app

**Sources:** [lib/hiddifycore/hiddify_core_service.dart:425-551](), [lib/singbox/model/core_status.dart]()

---

## Configuration Management

### Validation Pipeline

Before starting the service, configurations are validated:

```mermaid
flowchart TD
    Start["Start Request"] --> Check["Check active profile"]
    Check --> BuildConfig["Build SingboxConfigOption"]
    BuildConfig --> WriteTempFile["Write to temp file"]
    WriteTempFile --> Validate["validateConfigByPath()"]
    Validate --> gRPCParse["fgClient.parse()"]
    gRPCParse --> ParseOK{Response OK?}
    ParseOK -->|Yes| SaveConfig["Save to config path"]
    ParseOK -->|No| Error["Return error"]
    SaveConfig --> ApplyOptions["changeOptions()"]
    ApplyOptions --> StartCore["start()"]
```

The validation process ensures configuration correctness before attempting to start:

[lib/hiddifycore/hiddify_core_service.dart:67-79]()

### Configuration Changes

Runtime configuration changes use `changeOptions()`:

[lib/hiddifycore/hiddify_core_service.dart:115-137]()

This method:
1. Serializes `SingboxConfigOption` to JSON
2. Sends to both foreground and background clients
3. Handles `GrpcError.unavailable` gracefully (background may not be running)

**Sources:** [lib/hiddifycore/hiddify_core_service.dart:67-137](), [lib/features/connection/data/connection_repository.dart:99-121]()

---

## Integration Points

### Bootstrap Integration

The core service is initialized during app bootstrap:

[lib/bootstrap.dart:90]()

```dart
await _init("hiddify-core", () => container.read(hiddifyCoreServiceProvider).init());
```

### ConnectionRepository Integration

`ConnectionRepository` serves as the primary consumer of `HiddifyCoreService`:

[lib/features/connection/data/connection_repository.dart:28-121]()

It handles:
- Service setup
- Connection lifecycle
- Configuration application
- Status monitoring

### Provider Dependency Graph

```mermaid
graph TD
    Bootstrap["bootstrap()"] --> HCS["hiddifyCoreServiceProvider"]
    HCS --> ConnRepo["connectionRepositoryProvider"]
    ConnRepo --> ConnNotifier["connectionNotifierProvider"]
    ConnNotifier --> UI["UI Components"]
    
    HCS --> ProxyRepo["proxyRepositoryProvider"]
    ProxyRepo --> ActiveProxy["activeProxyNotifierProvider"]
    
    HCS --> SystemTray["systemTrayNotifierProvider"]
```

**Sources:** [lib/bootstrap.dart:90](), [lib/features/connection/data/connection_repository.dart](), [lib/features/connection/notifier/connection_notifier.dart]()

---

## Error Handling and Resilience

### gRPC Error Handling

The service handles various gRPC errors gracefully:

| Error Code | Scenario | Handling |
|------------|----------|----------|
| `StatusCode.unavailable` | Background not started | Log warning, continue |
| `StatusCode.unknown` | HTTP/2 errors | Ignore if HTTP/2 related |
| Connection timeout | Network issues | Retry with exponential backoff |

Example from start operation:

[lib/hiddifycore/hiddify_core_service.dart:175-186]()

### Stream Resilience

Status and log streams implement automatic recovery:

[lib/hiddifycore/hiddify_core_service.dart:433-463]()

Features:
- `doOnCancel`, `doOnDone`, `doOnError` handlers
- `endWith()` to emit final state
- Subscription management to prevent leaks

### iOS Tunnel Reset

iOS requires special handling for tunnel resets:

[lib/hiddifycore/hiddify_core_service.dart:245-259]()

**Sources:** [lib/hiddifycore/hiddify_core_service.dart:139-551]()

---

## Summary

The Core Service Layer provides a robust, platform-agnostic interface to the native proxy engine. Key architectural decisions include:

- **Dual gRPC channels** (foreground/background) for separation of concerns
- **Platform abstraction** via `CoreInterface` with mobile/desktop implementations
- **Stream-based monitoring** using RxDart for reactive status and logs
- **Comprehensive error handling** with graceful degradation
- **Lifecycle management** with optimized restart operations

This layer is essential for the application's cross-platform functionality, abstracting away the complexities of native integration while providing a clean, functional API to higher-level components.

---

# Page: State Management

# State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [ios/Podfile.lock](ios/Podfile.lock)
- [lib/bootstrap.dart](lib/bootstrap.dart)
- [lib/core/preferences/preferences_migration.dart](lib/core/preferences/preferences_migration.dart)
- [lib/core/router/bottom_sheets/widgets/quick_settings_modal.dart](lib/core/router/bottom_sheets/widgets/quick_settings_modal.dart)
- [lib/features/app/widget/app.dart](lib/features/app/widget/app.dart)
- [lib/features/deep_link/notifier/deep_link_notifier.dart](lib/features/deep_link/notifier/deep_link_notifier.dart)
- [lib/features/settings/data/config_option_repository.dart](lib/features/settings/data/config_option_repository.dart)
- [lib/features/settings/overview/sections/dns_options_page.dart](lib/features/settings/overview/sections/dns_options_page.dart)
- [lib/features/settings/overview/sections/general_page.dart](lib/features/settings/overview/sections/general_page.dart)
- [lib/features/settings/overview/sections/inbound_options_page.dart](lib/features/settings/overview/sections/inbound_options_page.dart)
- [lib/features/settings/overview/sections/route_options_page.dart](lib/features/settings/overview/sections/route_options_page.dart)
- [lib/features/settings/overview/sections/tls_tricks_page.dart](lib/features/settings/overview/sections/tls_tricks_page.dart)
- [lib/features/settings/overview/sections/warp_options_page.dart](lib/features/settings/overview/sections/warp_options_page.dart)
- [lib/features/settings/overview/settings_page.dart](lib/features/settings/overview/settings_page.dart)
- [lib/features/settings/widget/preference_tile.dart](lib/features/settings/widget/preference_tile.dart)
- [lib/features/system_tray/notifier/system_tray_notifier.dart](lib/features/system_tray/notifier/system_tray_notifier.dart)
- [lib/features/system_tray/widget/system_tray_wrapper.dart](lib/features/system_tray/widget/system_tray_wrapper.dart)
- [lib/features/window/notifier/window_notifier.dart](lib/features/window/notifier/window_notifier.dart)
- [lib/features/window/widget/window_wrapper.dart](lib/features/window/widget/window_wrapper.dart)
- [lib/hiddifycore/hiddify_core_service_provider.dart](lib/hiddifycore/hiddify_core_service_provider.dart)
- [linux/flutter/generated_plugin_registrant.cc](linux/flutter/generated_plugin_registrant.cc)
- [linux/flutter/generated_plugins.cmake](linux/flutter/generated_plugins.cmake)
- [macos/Flutter/GeneratedPluginRegistrant.swift](macos/Flutter/GeneratedPluginRegistrant.swift)
- [macos/Podfile.lock](macos/Podfile.lock)
- [pubspec.lock](pubspec.lock)
- [windows/flutter/generated_plugin_registrant.cc](windows/flutter/generated_plugin_registrant.cc)
- [windows/flutter/generated_plugins.cmake](windows/flutter/generated_plugins.cmake)

</details>



## Purpose and Scope

This document explains the state management architecture in Hiddify, which is built on **Riverpod 2.x** with code generation. It covers provider types, notifier patterns, dependency injection, state consumption in UI widgets, and lifecycle management. 

For application lifecycle and initialization, see [Application Lifecycle](#6.1). For data persistence mechanisms, see [Data Persistence](#2.4).

---

## Riverpod Architecture Overview

Hiddify uses **Riverpod** as its comprehensive state management solution, leveraging compile-time code generation through `riverpod_generator` and `riverpod_annotation` packages. The architecture separates concerns into distinct layers:

```mermaid
graph TB
    subgraph "UI Layer"
        CW["ConsumerWidget"]
        HCW["HookConsumerWidget"]
        Widgets["Flutter Widgets"]
    end
    
    subgraph "Provider Layer"
        AN["AsyncNotifier<br/>@riverpod"]
        SN["StateNotifier<br/>PreferencesNotifier"]
        P["Provider<br/>Computed State"]
        FP["FutureProvider<br/>Async Init"]
        SP["StreamProvider<br/>Real-time Data"]
    end
    
    subgraph "Business Logic"
        Repos["Repositories<br/>ProfileRepository<br/>ConfigOptionRepository"]
        Services["Services<br/>HiddifyCoreService<br/>AnalyticsController"]
        Notifiers["Notifiers<br/>ConnectionNotifier<br/>WindowNotifier"]
    end
    
    subgraph "Data Layer"
        DB["Drift Database"]
        SP_Data["SharedPreferences"]
        FS["File System"]
        gRPC["gRPC Client"]
    end
    
    CW -->|"ref.watch<br/>ref.read"| AN
    HCW -->|"ref.watch<br/>ref.listen"| SN
    Widgets -->|wrapped by| CW
    
    AN --> Repos
    SN --> SP_Data
    P --> AN
    FP --> Repos
    SP --> gRPC
    
    Repos --> DB
    Repos --> FS
    Services --> gRPC
    Notifiers --> Services
    
    style AN fill:#f9f9f9
    style SN fill:#f9f9f9
    style P fill:#f9f9f9
```

**Sources:** [lib/bootstrap.dart:42-43](), [lib/features/app/widget/app.dart:58-122]()

---

## Provider Types and Usage Patterns

### AsyncNotifier Pattern

The `AsyncNotifier` pattern is used for stateful providers that manage asynchronous state. Generated using `@riverpod` annotation:

```mermaid
graph LR
    Annotation["@Riverpod(keepAlive: true)"]
    Class["class SystemTrayNotifier extends _$SystemTrayNotifier"]
    Build["Future<void> build()"]
    Methods["updateTray()<br/>refresh()"]
    
    Annotation --> Class
    Class --> Build
    Class --> Methods
    
    Build -->|"Async Init"| State["AsyncValue<void>"]
    Methods -->|"state = ..."| State
```

**Example:** `SystemTrayNotifier` manages desktop system tray state:

```dart
@Riverpod(keepAlive: true)
class SystemTrayNotifier extends _$SystemTrayNotifier {
  @override
  Future<void> build() async {
    await _initializeTray();
  }
}
```

**Sources:** [lib/features/system_tray/notifier/system_tray_notifier.dart:21-32]()

### StateNotifier with PreferencesNotifier

For managing user preferences backed by SharedPreferences:

| Pattern | Use Case | Example |
|---------|----------|---------|
| `PreferencesNotifier.create<T, S>` | Type-safe preference management | `serviceMode`, `enableWarp` |
| `mapFrom` / `mapTo` | Type conversion for persistence | Enum ↔ String conversion |
| `validator` | Input validation | Port number validation |
| `possibleValues` | Constrained choices | DNS server list |

**Sources:** [lib/features/settings/data/config_option_repository.dart:19-24]()

### Provider for Computed State

Regular `Provider` is used for derived/computed state that depends on other providers:

```dart
static final hasExperimentalFeatures = Provider.autoDispose<bool>((ref) {
  return false;  // Computed based on other config
});

static final singboxConfigOptions = Provider<SingboxConfigOption>((ref) {
  return SingboxConfigOption(
    region: ref.watch(region).name,
    blockAds: ref.watch(blockAds),
    // ... merges many config options
  );
});
```

**Sources:** [lib/features/settings/data/config_option_repository.dart:268-278](), [lib/features/settings/data/config_option_repository.dart:351-479]()

---

## Code Generation Patterns

### Generated Provider Structure

```mermaid
graph TD
    Source["system_tray_notifier.dart<br/>@Riverpod annotation"]
    Gen["system_tray_notifier.g.dart<br/>Generated code"]
    Base["_$SystemTrayNotifier<br/>Base class"]
    Provider["systemTrayNotifierProvider<br/>Global provider"]
    
    Source -->|"build_runner"| Gen
    Gen --> Base
    Gen --> Provider
    
    Impl["SystemTrayNotifier<br/>Implementation"] -.extends.-> Base
    UI["UI Widgets"] -->|ref.watch| Provider
    Provider -->|provides| Impl
```

**Build Command:**
```bash
flutter pub run build_runner build --delete-conflicting-outputs
```

**Part Directive:**
```dart
part 'system_tray_notifier.g.dart';
```

**Sources:** [lib/features/system_tray/notifier/system_tray_notifier.dart:19]()

### Provider Annotations

| Annotation | Purpose | Example |
|------------|---------|---------|
| `@Riverpod(keepAlive: true)` | Never dispose provider | `windowNotifierProvider` |
| `@Riverpod(dependencies: [...])` | Explicit dependencies | `hiddifyCoreServiceProvider` |
| `Provider.autoDispose` | Auto-cleanup when unused | `hasExperimentalFeatures` |

**Sources:** [lib/hiddifycore/hiddify_core_service_provider.dart:10](), [lib/features/window/notifier/window_notifier.dart:18]()

---

## State Consumption in UI

### ConsumerWidget vs HookConsumerWidget

```mermaid
graph TB
    subgraph "ConsumerWidget"
        CW_Build["build(BuildContext, WidgetRef)"]
        CW_Watch["ref.watch(provider)"]
        CW_Read["ref.read(provider)"]
    end
    
    subgraph "HookConsumerWidget"
        HCW_Build["build(BuildContext, WidgetRef)"]
        HCW_Hooks["useState<br/>useEffect<br/>useMemoized"]
        HCW_Watch["ref.watch(provider)"]
        HCW_Listen["ref.listen(provider)"]
    end
    
    CW_Build --> CW_Watch
    CW_Build --> CW_Read
    
    HCW_Build --> HCW_Hooks
    HCW_Build --> HCW_Watch
    HCW_Build --> HCW_Listen
    
    style HCW_Build fill:#f9f9f9
```

**App Widget Example:**
```dart
class App extends HookConsumerWidget {
  @override
  Widget build(BuildContext context, WidgetRef ref) {
    setupStateListener(ref);
    final router = ref.watch(goRouterNotiferProvider);
    final locale = ref.watch(localePreferencesProvider);
    final themeMode = ref.watch(themePreferencesProvider);
    
    ref.listen(foregroundProfilesUpdateNotifierProvider, (_, _) {});
    // ...
  }
}
```

**Sources:** [lib/features/app/widget/app.dart:34-122]()

### Watching vs Reading vs Listening

| Method | When Widget Rebuilds | Use Case |
|--------|---------------------|----------|
| `ref.watch(provider)` | Every time provider state changes | Display current state |
| `ref.read(provider)` | Never | One-time access, event handlers |
| `ref.listen(provider, callback)` | Never (callback only) | Side effects without rebuild |

**Listen Example for Side Effects:**
```dart
ref.listen(foregroundProfilesUpdateNotifierProvider, (_, _) {});
if (PlatformUtils.isAndroid) ref.listen(perAppProxyServiceProvider, (_, _) {});
if (PlatformUtils.isDesktop) ref.listen(systemTrayNotifierProvider, (_, _) {});
```

**Sources:** [lib/features/app/widget/app.dart:67-69]()

---

## State Modification Patterns

### Notifier Methods for State Updates

```mermaid
graph LR
    subgraph "WindowNotifier"
        Show["show()"]
        Hide["hide()"]
        ShowOrHide["showOrHide()"]
        Exit["exit()"]
        SaveState["saveWindowState()"]
    end
    
    subgraph "State Changes"
        WM["windowManager API"]
        TM["trayManager API"]
        Prefs["Preferences.windowSize<br/>Preferences.windowPosition"]
    end
    
    Show --> WM
    Hide --> WM
    Exit --> WM
    Exit --> TM
    SaveState --> Prefs
    
    UI["UI Button<br/>ref.read(provider.notifier).show()"] --> Show
```

**Example:** Window management state mutations:

**Sources:** [lib/features/window/notifier/window_notifier.dart:98-132]()

### Configuration State Updates

Settings pages use `.notifier` to access update methods:

```dart
SwitchListTile.adaptive(
  value: ref.watch(ConfigOptions.enableWarp),
  onChanged: (value) async {
    await ref.read(ConfigOptions.enableWarp.notifier).update(value);
  },
)
```

**Sources:** [lib/features/settings/overview/sections/warp_options_page.dart:23-30]()

---

## Provider Dependencies and Lifecycle

### Dependency Declaration

```mermaid
graph TD
    HCS["hiddifyCoreServiceProvider<br/>@Riverpod(keepAlive: true,<br/>dependencies: [...]"]
    
    AD["AppDirectories"] --> HCS
    DMN["DebugModeNotifier"] --> HCS
    IAN["inAppNotificationController"] --> HCS
    
    HCS --> Service["HiddifyCoreService(ref)"]
    Service -.reads.-> AD
    Service -.reads.-> DMN
    Service -.reads.-> IAN
```

**Declaration:**
```dart
@Riverpod(
  keepAlive: true, 
  dependencies: [
    AppDirectories, 
    DebugModeNotifier, 
    inAppNotificationController
  ]
)
HiddifyCoreService hiddifyCoreService(Ref ref) {
  return HiddifyCoreService(ref);
}
```

**Sources:** [lib/hiddifycore/hiddify_core_service_provider.dart:10-13]()

### Bootstrap Provider Initialization

During app startup, providers are initialized in dependency order:

```mermaid
sequenceDiagram
    participant Bootstrap
    participant Container as ProviderContainer
    participant Providers
    participant Services
    
    Bootstrap->>Container: create with overrides
    Bootstrap->>Providers: read(appDirectoriesProvider.future)
    Bootstrap->>Providers: read(appInfoProvider.future)
    Bootstrap->>Providers: read(sharedPreferencesProvider.future)
    Bootstrap->>Services: read(profileRepositoryProvider.future)
    Bootstrap->>Services: read(hiddifyCoreServiceProvider).init()
    Bootstrap->>Container: wrap with ProviderScope
```

**Sources:** [lib/bootstrap.dart:42-90](), [lib/bootstrap.dart:113-119]()

### KeepAlive vs AutoDispose

| Mode | When Disposed | Example |
|------|---------------|---------|
| `keepAlive: true` | Never (until app exit) | `hiddifyCoreServiceProvider`, `windowNotifierProvider` |
| `autoDispose` | When no longer watched | `hasExperimentalFeatures` |
| Default | When no longer watched | Most UI state providers |

---

## Configuration State Management

### Preferences Registry Pattern

All configuration options are centralized in `ConfigOptions` class:

```mermaid
graph TB
    subgraph "ConfigOptions Static Members"
        SM["serviceMode<br/>PreferencesNotifier"]
        EW["enableWarp<br/>PreferencesNotifier"]
        LL["logLevel<br/>PreferencesNotifier"]
        MP["mixedPort<br/>PreferencesNotifier"]
    end
    
    subgraph "Preferences Map"
        Map["preferences: Map<String, Provider>"]
    end
    
    subgraph "Computed Config"
        Merged["singboxConfigOptions<br/>Provider<SingboxConfigOption>"]
    end
    
    SM --> Map
    EW --> Map
    LL --> Map
    MP --> Map
    
    Map --> Export["Export/Import JSON"]
    
    SM -.watches.-> Merged
    EW -.watches.-> Merged
    LL -.watches.-> Merged
    MP -.watches.-> Merged
```

**Preference Creation Pattern:**
```dart
static final serviceMode = PreferencesNotifier.create<ServiceMode, String>(
  "service-mode",
  ServiceMode.defaultMode,
  mapFrom: (value) => ServiceMode.choices.firstWhere((e) => e.key == value),
  mapTo: (value) => value.key,
);
```

**Sources:** [lib/features/settings/data/config_option_repository.dart:18-350]()

### Merged Configuration Provider

The `singboxConfigOptions` provider demonstrates reactive composition:

**Sources:** [lib/features/settings/data/config_option_repository.dart:351-479]()

---

## Side Effects and Listeners

### System Tray Updates

System tray rebuilds reactively based on multiple provider changes:

```mermaid
graph TD
    subgraph "Watched Providers"
        AP["activeProxyNotifierProvider"]
        CN["connectionNotifierProvider"]
        SM["ConfigOptions.serviceMode"]
        Trans["translationsProvider"]
    end
    
    subgraph "SystemTrayNotifier"
        Build["build()"]
        Init["_initializeTray()"]
        Icon["_trayIconPath()"]
        Menu["_trayMenu()"]
        Tooltip["_trayTooltip()"]
    end
    
    AP --> Init
    CN --> Init
    SM --> Init
    Trans --> Init
    
    Init --> Icon
    Init --> Menu
    Init --> Tooltip
    
    Icon --> TM["trayManager.setIcon()"]
    Menu --> TM2["trayManager.setContextMenu()"]
    Tooltip --> TM3["trayManager.setToolTip()"]
```

**Sources:** [lib/features/system_tray/notifier/system_tray_notifier.dart:34-55]()

### App Lifecycle State Listener

Using hooks to react to app lifecycle changes:

```dart
void setupStateListener(WidgetRef ref) {
  final appLifecycleState = useAppLifecycleState();
  
  useEffect(() {
    if (appLifecycleState == AppLifecycleState.paused) {
      onPause(ref);
    } else if (appLifecycleState == AppLifecycleState.resumed) {
      onResume(ref);
    }
    return null;
  }, [appLifecycleState]);
}
```

**Sources:** [lib/features/app/widget/app.dart:186-201]()

---

## Settings UI State Flow

### Preference Tile Pattern

```mermaid
graph LR
    subgraph "ValuePreferenceWidget"
        VPW_Watch["ref.watch(ConfigOptions.warpPort)"]
        VPW_Notifier["ref.watch(ConfigOptions.warpPort.notifier)"]
    end
    
    subgraph "Dialog Flow"
        Dialog["showSettingInput()"]
        Validate["validator: isPort"]
        Convert["inputToValue: int.tryParse"]
    end
    
    subgraph "Update"
        Update["preferences.update(value)"]
        SP["SharedPreferences"]
        Rebuild["Widget rebuilds"]
    end
    
    VPW_Watch -->|"Display"| ListTile["ListTile"]
    ListTile -->|"onTap"| Dialog
    Dialog --> Validate
    Validate --> Convert
    Convert --> Update
    Update --> SP
    Update --> Rebuild
    VPW_Notifier -.provides.-> Update
```

**Sources:** [lib/features/settings/widget/preference_tile.dart:8-64]()

### Choice Picker Flow

For enum/choice selections:

**Sources:** [lib/features/settings/widget/preference_tile.dart:66-113](), [lib/features/settings/overview/sections/inbound_options_page.dart:21-28]()

---

## Provider Observer and Debugging

### RiverpodObserver

Global observer for tracking all provider state changes:

```dart
runApp(
  ProviderScope(
    parent: container,
    observers: [RiverpodObserver()],
    child: SentryUserInteractionWidget(child: const App()),
  ),
);
```

**Sources:** [lib/bootstrap.dart:114-118](), [lib/riverpod_observer.dart]()

---

## State Migration Patterns

### Preferences Migration

Version-based migration system for SharedPreferences:

```mermaid
graph TD
    Check["sharedPreferences.getInt('preferences_version')"]
    Current["currentVersion"]
    Steps["migrationSteps[i]"]
    
    Check --> Current
    Current -->|"< latest"| Loop["for i in currentVersion..steps.length"]
    Loop --> Steps
    Steps --> Migrate["steps[i].migrate()"]
    Migrate --> Update["setInt('preferences_version', i+1)"]
    Update --> Loop
    Loop -->|complete| Done["Migration complete"]
    Current -->|"== latest"| Done
```

**Migration Example:**
```dart
class PreferencesVersion1Migration {
  Future<void> migrate() async {
    if (sharedPreferences.getString("service-mode") case final String serviceMode) {
      final newMode = switch (serviceMode) {
        "tun" => "vpn",
        "systemProxy" => "system-proxy",
        _ => serviceMode,
      };
      await sharedPreferences.setString("service-mode", newMode);
    }
  }
}
```

**Sources:** [lib/core/preferences/preferences_migration.dart:11-109]()

---

## Best Practices Summary

| Practice | Rationale | Example |
|----------|-----------|---------|
| Use `@riverpod` code generation | Type safety, less boilerplate | All notifier classes |
| Separate UI from business logic | Testability, reusability | Repository pattern |
| `ref.watch` for display | Automatic rebuilds | All UI widgets |
| `ref.read` for events | No unnecessary rebuilds | Button callbacks |
| `ref.listen` for side effects | Separation of concerns | Profile updates listener |
| `keepAlive: true` for singletons | Resource management | Core services |
| `autoDispose` for temporary state | Memory efficiency | Computed providers |
| PreferencesNotifier for settings | Type-safe persistence | ConfigOptions |

**Sources:** [lib/features/app/widget/app.dart:58-122](), [lib/features/settings/data/config_option_repository.dart:18-350]()

---

# Page: Data Persistence

# Data Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [ios/Podfile.lock](ios/Podfile.lock)
- [lib/features/per_app_proxy/data/app_proxy_data_source.dart](lib/features/per_app_proxy/data/app_proxy_data_source.dart)
- [lib/features/per_app_proxy/data/selected_data_provider.dart](lib/features/per_app_proxy/data/selected_data_provider.dart)
- [lib/features/profile/data/profile_data_mapper.dart](lib/features/profile/data/profile_data_mapper.dart)
- [lib/features/profile/data/profile_data_providers.dart](lib/features/profile/data/profile_data_providers.dart)
- [lib/features/profile/data/profile_data_source.dart](lib/features/profile/data/profile_data_source.dart)
- [lib/features/profile/data/profile_parser.dart](lib/features/profile/data/profile_parser.dart)
- [lib/features/profile/data/profile_repository.dart](lib/features/profile/data/profile_repository.dart)
- [lib/features/profile/model/profile_entity.dart](lib/features/profile/model/profile_entity.dart)
- [lib/hiddifycore/hiddify_core_service_provider.dart](lib/hiddifycore/hiddify_core_service_provider.dart)
- [lib/singbox/model/singbox_config_enum.dart](lib/singbox/model/singbox_config_enum.dart)
- [lib/singbox/model/singbox_config_option.dart](lib/singbox/model/singbox_config_option.dart)
- [linux/flutter/generated_plugin_registrant.cc](linux/flutter/generated_plugin_registrant.cc)
- [linux/flutter/generated_plugins.cmake](linux/flutter/generated_plugins.cmake)
- [macos/Flutter/GeneratedPluginRegistrant.swift](macos/Flutter/GeneratedPluginRegistrant.swift)
- [macos/Podfile.lock](macos/Podfile.lock)
- [pubspec.lock](pubspec.lock)
- [windows/flutter/generated_plugin_registrant.cc](windows/flutter/generated_plugin_registrant.cc)
- [windows/flutter/generated_plugins.cmake](windows/flutter/generated_plugins.cmake)

</details>



## Purpose and Scope

This document describes the data persistence architecture in Hiddify, covering the three primary storage mechanisms used throughout the application: Drift database for structured data (profiles, logs, per-app proxy settings), SharedPreferences for configuration options, and the file system for profile configuration files. This page details the database schema, data access patterns, transaction handling, and how the various storage layers integrate with the application architecture.

For information about how configuration options are managed and merged, see [Configuration System](#4.1). For profile management business logic, see [Profile Management](#4.2). For state management patterns that consume this data, see [State Management](#2.3).

---

## Data Persistence Architecture

The application employs a three-tier persistence strategy to handle different types of data with appropriate storage mechanisms.

```mermaid
graph TB
    subgraph "Application Layer"
        Repositories["Repositories<br/>ProfileRepository<br/>ConfigOptionRepository<br/>AppProxyRepository"]
    end
    
    subgraph "Data Access Layer"
        DataSources["Data Sources<br/>ProfileDao<br/>AppProxyDao"]
        PathResolver["ProfilePathResolver"]
        ConfigStorage["Configuration Storage"]
    end
    
    subgraph "Storage Layer"
        DriftDB[("Drift Database<br/>SQLite")]
        SharedPrefs[("SharedPreferences<br/>Key-Value Store")]
        FileSystem[("File System<br/>Profile Configs")]
    end
    
    subgraph "Persistence Technologies"
        Drift["drift: ^2.26.0<br/>drift_flutter: ^0.2.4"]
        SqliteLibs["sqlite3_flutter_libs"]
        SharedPrefsFoundation["shared_preferences_foundation"]
    end
    
    Repositories --> DataSources
    Repositories --> PathResolver
    Repositories --> ConfigStorage
    
    DataSources --> DriftDB
    ConfigStorage --> SharedPrefs
    PathResolver --> FileSystem
    
    DriftDB --> Drift
    DriftDB --> SqliteLibs
    SharedPrefs --> SharedPrefsFoundation
    
    style DriftDB fill:#e1f5ff
    style SharedPrefs fill:#fff9e1
    style FileSystem fill:#f0f0f0
```

**Sources:** [lib/features/profile/data/profile_repository.dart:1-264](), [pubspec.lock:461-484](), [ios/Podfile.lock:126-144](), [macos/Podfile.lock:38-59]()

---

## Drift Database Layer

### Database Architecture

Hiddify uses Drift (formerly Moor) as the primary ORM for structured data persistence. Drift provides type-safe database operations, reactive queries, and automatic migration support.

```mermaid
graph LR
    subgraph "Drift ORM Stack"
        DriftAPI["Drift API<br/>@DriftAccessor<br/>DatabaseAccessor"]
        DriftCore["Drift Core<br/>Query Builder<br/>Type System"]
        SqliteBackend["SQLite Backend<br/>sqlite3_flutter_libs"]
    end
    
    subgraph "Data Access Objects"
        ProfileDao["ProfileDao<br/>@DriftAccessor(tables: [ProfileEntries])"]
        AppProxyDao["AppProxyDao<br/>@DriftAccessor(tables: [AppProxyEntries])"]
    end
    
    subgraph "Database Instance"
        DbClass["Db<br/>@DriftDatabase<br/>Singleton Instance"]
    end
    
    ProfileDao --> DriftAPI
    AppProxyDao --> DriftAPI
    DriftAPI --> DriftCore
    DriftCore --> SqliteBackend
    
    DbClass --> ProfileDao
    DbClass --> AppProxyDao
    
    style DbClass fill:#e1f5ff
```

**Sources:** [lib/features/profile/data/profile_data_source.dart:24-25](), [lib/features/per_app_proxy/data/app_proxy_data_source.dart:23-24]()

### Profile Storage Schema

The `ProfileEntries` table stores both remote subscription profiles and local configuration profiles with comprehensive metadata.

```mermaid
erDiagram
    ProfileEntries {
        string id PK "UUID primary key"
        enum type "remote | local"
        bool active "Currently active profile"
        string name "Display name"
        string url "Subscription URL (remote only)"
        datetime lastUpdate "Last update timestamp"
        duration updateInterval "Auto-update interval"
        string populatedHeaders "JSON-encoded headers"
        string profileOverride "JSON-encoded overrides"
        string userOverride "JSON-encoded user settings"
        int upload "Subscription upload bytes"
        int download "Subscription download bytes"
        int total "Total bandwidth limit"
        datetime expire "Subscription expiration"
        string webPageUrl "Profile web page"
        string supportUrl "Support URL"
    }
```

| Field | Type | Purpose | Nullable |
|-------|------|---------|----------|
| `id` | String | UUID primary key | No |
| `type` | ProfileType enum | Distinguishes remote vs local profiles | No |
| `active` | Boolean | Indicates currently active profile | No |
| `name` | String | User-visible profile name | No |
| `url` | String | Subscription URL for remote profiles | Yes (local only) |
| `lastUpdate` | DateTime | Timestamp of last profile update | No |
| `updateInterval` | Duration | Auto-update frequency in hours | Yes |
| `populatedHeaders` | String (JSON) | HTTP headers and metadata | Yes |
| `profileOverride` | String (JSON) | Profile-specific config overrides | Yes |
| `userOverride` | String (JSON) | User-defined overrides | Yes |
| `upload` | int | Subscription upload usage in bytes | Yes |
| `download` | int | Subscription download usage in bytes | Yes |
| `total` | int | Total bandwidth limit in bytes | Yes |
| `expire` | DateTime | Subscription expiration date | Yes |
| `webPageUrl` | String | Profile webpage for subscriptions | Yes |
| `supportUrl` | String | Support contact URL | Yes |

**Sources:** [lib/features/profile/data/profile_data_source.dart:1-131](), [lib/features/profile/data/profile_data_mapper.dart:8-61]()

### App Proxy Storage Schema

The `AppProxyEntries` table manages per-app proxy configurations for split tunneling on Android.

```mermaid
erDiagram
    AppProxyEntries {
        enum mode "include | exclude"
        string pkgName PK "Package name"
        int flags "Bitfield for selection state"
    }
```

| Field | Type | Purpose |
|-------|------|---------|
| `mode` | AppProxyMode enum | Include or exclude mode |
| `pkgName` | String | Android package identifier |
| `flags` | int | Bitfield: autoSelection, userSelection, forceDeselection |

**Flag Values:**
- `PkgFlag.autoSelection` - Automatically selected by system rules
- `PkgFlag.userSelection` - Explicitly selected by user
- `PkgFlag.forceDeselection` - Explicitly deselected (overrides auto-selection)

**Sources:** [lib/features/per_app_proxy/data/app_proxy_data_source.dart:1-241]()

### Database Operations and Patterns

#### Data Source Interface Pattern

Each entity follows a consistent DAO pattern with a standardized interface:

```mermaid
graph TB
    Interface["abstract interface class<br/>ProfileDataSource"]
    Implementation["@DriftAccessor<br/>ProfileDao extends DatabaseAccessor"]
    Provider["Riverpod Provider<br/>profileDataSourceProvider"]
    
    Interface -.implements.-> Implementation
    Provider --> Implementation
    
    subgraph "Standard Operations"
        GetById["getById(String id)<br/>Future<ProfileEntry?>"]
        WatchActive["watchActiveProfile()<br/>Stream<ProfileEntry?>"]
        WatchAll["watchAll()<br/>Stream<List<ProfileEntry>>"]
        Insert["insert(ProfileEntriesCompanion)"]
        Edit["edit(String id, Companion)"]
        Delete["deleteById(String id, bool)"]
    end
    
    Implementation --> GetById
    Implementation --> WatchActive
    Implementation --> WatchAll
    Implementation --> Insert
    Implementation --> Edit
    Implementation --> Delete
```

**Sources:** [lib/features/profile/data/profile_data_source.dart:10-20](), [lib/features/per_app_proxy/data/app_proxy_data_source.dart:10-21]()

#### Query Construction

Drift uses a fluent, type-safe query builder:

**Simple Query:**
```dart
// lib/features/profile/data/profile_data_source.dart:29-31
Future<ProfileEntry?> getById(String id) async {
  return await (profileEntries.select()
    ..where((tbl) => tbl.id.equals(id)))
    .getSingleOrNull();
}
```

**Streaming Query with Ordering:**
```dart
// lib/features/profile/data/profile_data_source.dart:65-84
Stream<List<ProfileEntry>> watchAll({
  required ProfilesSort sort, 
  required SortMode sortMode
}) {
  return (profileEntries.select()..orderBy([
    (tbl) => OrderingTerm(
      expression: tbl.active, 
      mode: OrderingMode.desc
    ),
    (tbl) => OrderingTerm(
      expression: tbl.name, 
      mode: orderMap[sortMode]!
    ),
  ])).watch();
}
```

**Complex Filtering Query:**
```dart
// lib/features/per_app_proxy/data/app_proxy_data_source.dart:71-80
Stream<List<AppProxyEntry>> watchFilterForDisplay({
  required Set<String> phonePkgs, 
  required AppProxyMode mode
}) {
  return (select(appProxyEntries)..where((tbl) {
    final modeFilter = tbl.mode.equalsValue(mode);
    final packageFilter = tbl.pkgName.isIn(phonePkgs);
    return modeFilter & packageFilter;
  })).watch();
}
```

**Sources:** [lib/features/profile/data/profile_data_source.dart:28-84](), [lib/features/per_app_proxy/data/app_proxy_data_source.dart:64-101]()

#### Transaction Management

Drift transactions ensure atomicity for complex multi-step operations:

```mermaid
sequenceDiagram
    participant Caller
    participant DAO
    participant Transaction
    participant Database
    
    Caller->>DAO: insert(entry)
    DAO->>Transaction: transaction(() async { ... })
    
    alt entry.active == true
        Transaction->>Database: UPDATE profiles SET active=false
    end
    
    Transaction->>Database: SELECT * WHERE name = ?
    
    loop while name exists
        Transaction->>Transaction: append random digit
        Transaction->>Database: SELECT * WHERE name = ?
    end
    
    Transaction->>Database: INSERT profile
    Transaction-->>DAO: commit
    DAO-->>Caller: success
```

**Example Transaction:**
```dart
// lib/features/profile/data/profile_data_source.dart:87-98
Future<void> insert(ProfileEntriesCompanion entry) async {
  await transaction(() async {
    // Deactivate all other profiles if this is active
    if (entry.active.present && entry.active.value) {
      await update(profileEntries)
        .write(const ProfileEntriesCompanion(active: Value(false)));
    }
    // Ensure unique name by appending random digits
    final name = StringBuffer(entry.name.value);
    while (await getByName(name.toString()) != null) {
      name.write('${randomInt(0, 9).run()}');
    }
    await into(profileEntries)
      .insert(entry.copyWith(name: Value(name.toString())));
  });
}
```

**Sources:** [lib/features/profile/data/profile_data_source.dart:86-98](), [lib/features/per_app_proxy/data/app_proxy_data_source.dart:28-62]()

#### Reactive Queries with Streams

Drift provides reactive queries that automatically emit new values when underlying data changes:

```mermaid
graph LR
    DBChange["Database Change<br/>INSERT/UPDATE/DELETE"]
    DriftWatch["Drift Watch Query<br/>.watch()"]
    Stream["Stream<T>"]
    Riverpod["Riverpod StreamProvider"]
    UI["UI Widget<br/>ConsumerWidget"]
    
    DBChange --> DriftWatch
    DriftWatch --> Stream
    Stream --> Riverpod
    Riverpod --> UI
    
    style Stream fill:#e1f5ff
```

**Watch Query Pattern:**
```dart
// lib/features/profile/data/profile_data_source.dart:50-56
Stream<ProfileEntry?> watchActiveProfile() {
  return (profileEntries.select()
    ..where((tbl) => tbl.active.equals(true))
    ..limit(1))
    .watchSingleOrNull()
    .distinct();
}
```

**Sources:** [lib/features/profile/data/profile_data_source.dart:50-84](), [lib/features/per_app_proxy/data/app_proxy_data_source.dart:65-101]()

---

## SharedPreferences Storage

SharedPreferences stores application configuration options and user preferences as key-value pairs. This is managed through platform-specific implementations.

```mermaid
graph TB
    subgraph "Dart Layer"
        ConfigRepo["ConfigOptionRepository"]
        Prefs["SharedPreferences Instance"]
    end
    
    subgraph "Platform Layer"
        iOS["shared_preferences_foundation<br/>iOS/macOS"]
        Android["shared_preferences_android<br/>Android"]
        Windows["shared_preferences_windows<br/>Windows"]
        Linux["shared_preferences_linux<br/>Linux"]
    end
    
    subgraph "Native Storage"
        UserDefaults["NSUserDefaults<br/>(iOS/macOS)"]
        PrefsXML["SharedPreferences XML<br/>(Android)"]
        Registry["Registry/Files<br/>(Windows/Linux)"]
    end
    
    ConfigRepo --> Prefs
    
    Prefs --> iOS
    Prefs --> Android
    Prefs --> Windows
    Prefs --> Linux
    
    iOS --> UserDefaults
    Android --> PrefsXML
    Windows --> Registry
    Linux --> Registry
    
    style Prefs fill:#fff9e1
```

### Configuration Storage Pattern

Configuration options are stored as JSON strings in SharedPreferences, allowing complex structured data to be persisted:

| Key Pattern | Value Type | Purpose |
|------------|------------|---------|
| `singbox_config_option` | JSON String | `SingboxConfigOption` serialized state |
| `service_mode` | String | Current service mode (proxy/tun/system-proxy) |
| `debug_mode` | Boolean | Debug logging enabled |
| Various feature flags | Boolean/String | Individual feature configurations |

**Sources:** [lib/singbox/model/singbox_config_option.dart:1-114](), [pubspec.lock:123-125](), [ios/Podfile.lock:123-125](), [macos/Podfile.lock:38-40]()

---

## File System Storage

### Profile File Management

Profile configuration files are stored on the file system with a structured directory layout managed by `ProfilePathResolver`.

```mermaid
graph TB
    subgraph "Directory Structure"
        WorkingDir["Working Directory<br/>AppDirectories.workingDir"]
        ProfilesDir["profiles/<br/>Directory"]
        ProfileFile["profiles/{uuid}<br/>Config File"]
        TempFile["profiles/{uuid}.tmp<br/>Temporary File"]
    end
    
    subgraph "Path Resolution"
        PathResolver["ProfilePathResolver"]
        FileMethod["file(id): File"]
        TempFileMethod["tempFile(id): File"]
    end
    
    WorkingDir --> ProfilesDir
    ProfilesDir --> ProfileFile
    ProfilesDir --> TempFile
    
    PathResolver --> FileMethod
    PathResolver --> TempFileMethod
    FileMethod --> ProfileFile
    TempFileMethod --> TempFile
    
    style ProfileFile fill:#f0f0f0
    style TempFile fill:#ffe0e0
```

**File Path Structure:**
- Base: `{AppDirectories.workingDir}/profiles/`
- Profile Config: `{base}/{profileId}`
- Temporary File: `{base}/{profileId}.tmp`

**Sources:** [lib/features/profile/data/profile_repository.dart:40-50](), [lib/features/profile/data/profile_data_providers.dart:33-36]()

### Profile Persistence Flow

The profile add/update operations follow a validation-before-commit pattern using temporary files:

```mermaid
sequenceDiagram
    participant Repo as ProfileRepository
    participant Parser as ProfileParser
    participant FS as File System
    participant Core as HiddifyCoreService
    participant DB as Drift Database
    
    Repo->>Parser: addRemote(url, tempFilePath)
    Parser->>FS: Download to tempFile
    Parser->>FS: expandRemoteLinesInParallel()
    Parser->>Parser: populateHeaders()
    Parser->>Parser: parse()
    Parser-->>Repo: ProfileEntriesCompanion
    
    Repo->>Core: validateConfigByPath(tempPath)
    alt Validation Success
        Core-->>Repo: valid
        Repo->>FS: Rename temp → final
        Repo->>DB: insert(entry)
        Repo->>FS: Delete tempFile
    else Validation Failed
        Core-->>Repo: error
        Repo->>FS: Delete tempFile
        Repo-->>Repo: Throw ProfileFailure
    end
```

**Implementation:**
```dart
// lib/features/profile/data/profile_repository.dart:127-176
TaskEither<ProfileFailure, Unit> upsertRemote(
  String url, 
  {UserOverride? userOverride, CancelToken? cancelToken}
) => TaskEither.tryCatch(...).flatMap((profEntity) {
  final id = profEntity?.id ?? const Uuid().v4();
  final file = _profilePathResolver.file(id);
  final tempFile = _profilePathResolver.tempFile(id);
  try {
    return _profileParser
      .addRemote(id: id, url: url, tempFilePath: tempFile.path, ...)
      .flatMap((profEntity) =>
        validateConfig(file.path, tempFile.path, ...)
        .flatMap((_) => TaskEither.tryCatch(() async {
          await _profileDataSource.insert(profEntity);
          return unit;
        }, ...))
      );
  } finally {
    if (tempFile.existsSync()) tempFile.deleteSync();
  }
});
```

**Sources:** [lib/features/profile/data/profile_repository.dart:127-176](), [lib/features/profile/data/profile_parser.dart:88-114]()

### Temporary File Usage Pattern

Temporary files serve multiple purposes in the persistence flow:

1. **Download Target**: Remote profiles are downloaded to temp files first
2. **Validation Input**: Core service validates temp files before committing
3. **Atomic Updates**: Original file remains unchanged until validation succeeds
4. **Cleanup**: Always deleted in finally block to prevent orphaned files

```dart
// lib/features/profile/data/profile_parser.dart:144-178
TaskEither<ProfileFailure, Map<String, dynamic>> _downloadProfile(
  String url,
  String tempFilePath,
  CancelToken? cancelToken,
) => TaskEither.tryCatch(() async {
  final rs = await _httpClient.download(
    url.trim(),
    tempFilePath,
    cancelToken: cancelToken,
    ...
  );
  // Expand any nested URLs in the content
  await expandRemoteLinesInParallel(
    tempFilePath: tempFilePath,
    httpClient: _httpClient,
    cancelToken: cancelToken ?? CancelToken(),
    ref: _ref,
  );
  return rs.headers.map...;
}, ...);
```

**Sources:** [lib/features/profile/data/profile_parser.dart:144-237]()

---

## Data Provider Architecture

Riverpod providers create the dependency injection graph for data access layers:

```mermaid
graph TB
    subgraph "Repository Layer Providers"
        ProfileRepoProvider["@Riverpod<br/>profileRepository"]
        ConfigRepoProvider["@Riverpod<br/>configOptionRepository"]
    end
    
    subgraph "Data Source Providers"
        ProfileDaoProvider["@Riverpod<br/>profileDataSource<br/>→ ProfileDao"]
        AppProxyDaoProvider["@Riverpod<br/>appProxyDataSource<br/>→ AppProxyDao"]
    end
    
    subgraph "Infrastructure Providers"
        DbProvider["@Riverpod<br/>dbProvider<br/>→ Db instance"]
        PathProvider["@Riverpod<br/>profilePathResolver"]
        ParserProvider["@Riverpod<br/>profileParser"]
        HttpProvider["@Riverpod<br/>httpClientProvider"]
    end
    
    ProfileRepoProvider --> ProfileDaoProvider
    ProfileRepoProvider --> PathProvider
    ProfileRepoProvider --> ParserProvider
    ProfileRepoProvider --> ConfigRepoProvider
    
    ProfileDaoProvider --> DbProvider
    AppProxyDaoProvider --> DbProvider
    
    ParserProvider --> HttpProvider
    PathProvider --> DbProvider
    
    style DbProvider fill:#e1f5ff
```

**Provider Definitions:**

```dart
// lib/features/profile/data/profile_data_providers.dart:15-26
@Riverpod(keepAlive: true)
Future<ProfileRepository> profileRepository(Ref ref) async {
  final repo = ProfileRepositoryImpl(
    profileDataSource: ref.watch(profileDataSourceProvider),
    profilePathResolver: ref.watch(profilePathResolverProvider),
    singbox: ref.watch(hiddifyCoreServiceProvider),
    configOptionRepository: ref.watch(configOptionRepositoryProvider),
    profileParser: ref.watch(profileParserProvider),
  );
  await repo.init().getOrElse((l) => throw l).run();
  return repo;
}

// lib/features/profile/data/profile_data_providers.dart:28-31
@Riverpod(keepAlive: true)
ProfileDataSource profileDataSource(Ref ref) {
  return ProfileDao(ref.watch(dbProvider));
}
```

**Sources:** [lib/features/profile/data/profile_data_providers.dart:1-42](), [lib/features/per_app_proxy/data/selected_data_provider.dart:1-10]()

---

## Platform-Specific Persistence

### iOS/macOS

iOS and macOS use CocoaPods dependencies for SQLite and SharedPreferences:

| Dependency | Version | Purpose |
|------------|---------|---------|
| `sqlite3_flutter_libs` | 0.0.1 | SQLite 3.49.2 with extensions (FTS5, R*Tree) |
| `shared_preferences_foundation` | 0.0.1 | NSUserDefaults wrapper |

**Sources:** [ios/Podfile.lock:126-144](), [macos/Podfile.lock:38-59]()

### Android

Android uses native platform integration through Gradle dependencies referenced in the Drift and SharedPreferences plugins.

**Sources:** [lib/features/profile/data/profile_data_source.dart:1-131]()

### Windows

Windows uses CMake plugins with platform-specific implementations:

| Plugin | Purpose |
|--------|---------|
| `sqlite3_flutter_libs` | SQLite library bundled with app |
| `shared_preferences_windows` | Registry/file-based storage |

**Sources:** [windows/flutter/generated_plugins.cmake:1-35](), [windows/flutter/generated_plugin_registrant.cc:1-45]()

### Linux

Linux follows a similar pattern to Windows with plugin-based integration:

| Plugin | Purpose |
|--------|---------|
| `sqlite3_flutter_libs` | System SQLite or bundled library |
| `shared_preferences_linux` | File-based key-value storage |

**Sources:** [linux/flutter/generated_plugins.cmake:1-33](), [linux/flutter/generated_plugin_registrant.cc:1-48]()

---

## Data Migration and Initialization

### Repository Initialization

Repositories perform initialization tasks to ensure storage integrity:

```dart
// lib/features/profile/data/profile_repository.dart:58-69
TaskEither<ProfileFailure, Unit> init() {
  return exceptionHandler(() async {
    if (!kIsWeb) {
      // Ensure profiles directory exists
      if (!await _profilePathResolver.directory.exists()) {
        await _profilePathResolver.directory.create(recursive: true);
      }
    }
    return right(unit);
  }, ProfileUnexpectedFailure.new);
}
```

### Schema Migrations

Drift handles schema migrations automatically through its versioning system. User override data includes version fields for data migrations:

```dart
// lib/features/profile/model/profile_entity.dart:96-106
static Map<String, dynamic> _migrate(Map<String, Object?> json) {
  final version = json['version'] as int? ?? 1;
  
  if (version < 2) {
    // Migration 1 to 2
  }
  json['version'] = latestUserOverrideVersion;
  return json;
}
```

**Sources:** [lib/features/profile/data/profile_repository.dart:58-69](), [lib/features/profile/model/profile_entity.dart:69-106]()

---

## Error Handling and Resilience

### Transaction Rollback

Drift automatically rolls back transactions if an exception is thrown:

```dart
// lib/features/profile/data/profile_data_source.dart:101-113
Future<void> edit(String id, ProfileEntriesCompanion entry) async {
  await transaction(() async {
    final profile = await (profileEntries.select()
      ..where((tbl) => tbl.id.equals(id)))
      .getSingleOrNull();
    
    if (profile == null) {
      loggy.log(LogLevel.info, 'profile with id : [$id] deleted');
      return; // Transaction commits normally
    }
    
    // All operations are atomic
    if (entry.active.present && entry.active.value) {
      await update(profileEntries)
        .write(const ProfileEntriesCompanion(active: Value(false)));
    }
    await (update(profileEntries)..where((tbl) => tbl.id.equals(id)))
      .write(entry);
  });
}
```

### Temporary File Cleanup

The finally block pattern ensures temporary files are always cleaned up:

```dart
// lib/features/profile/data/profile_repository.dart:173-176
try {
  return _profileParser.addRemote(...)
    .flatMap((profEntity) => validateConfig(...)
    .flatMap((_) => TaskEither.tryCatch(...)));
} finally {
  if (tempFile.existsSync()) tempFile.deleteSync();
}
```

**Sources:** [lib/features/profile/data/profile_repository.dart:127-202](), [lib/features/profile/data/profile_data_source.dart:100-113]()

---

## Performance Considerations

### Query Optimization

- **Indexed Primary Keys**: `id` and `pkgName` fields are indexed
- **Compound Filters**: Multiple WHERE conditions combined efficiently
- **Limiting Results**: Use `.limit()` for single-result queries
- **Distinct Streams**: `.distinct()` prevents unnecessary updates

### Streaming Query Efficiency

Drift's watch queries only emit when relevant data changes:

```dart
// lib/features/profile/data/profile_data_source.dart:50-56
Stream<ProfileEntry?> watchActiveProfile() {
  return (profileEntries.select()
    ..where((tbl) => tbl.active.equals(true))
    ..limit(1))
    .watchSingleOrNull()
    .distinct(); // Only emits on actual changes
}
```

### File I/O Optimization

- Parallel download processing for remote URL expansion ([lib/features/profile/data/profile_parser.dart:179-237]())
- Temporary file validation before committing to permanent storage
- Atomic file operations to prevent corruption

**Sources:** [lib/features/profile/data/profile_data_source.dart:50-84](), [lib/features/profile/data/profile_parser.dart:179-237]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/change_version.sh](.github/change_version.sh)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/winget.yml](.github/workflows/winget.yml)
- [.vscode/extensions.json](.vscode/extensions.json)
- [HISTORY.md](HISTORY.md)
- [Makefile](Makefile)
- [dependencies.properties](dependencies.properties)
- [ios/Runner.xcodeproj/project.pbxproj](ios/Runner.xcodeproj/project.pbxproj)
- [pubspec.yaml](pubspec.yaml)
- [scripts/package_windows.ps1](scripts/package_windows.ps1)
- [windows/packaging/msix/make_config.yaml](windows/packaging/msix/make_config.yaml)

</details>



The build system encompasses the infrastructure, tools, and processes for compiling, packaging, and distributing the Hiddify application across six platforms (Android APK/AAB, iOS, Windows, macOS, Linux). This includes dependency management, native library integration, code generation, multi-platform build orchestration, and automated CI/CD pipelines.

For information about the application architecture and how components are organized, see [Architecture](#2). For details on platform-specific implementations, see [Platform Integration](#5).

---

## Overview

The build system is centered around three core components:

1. **Makefile** - Platform-specific build orchestration and native library management
2. **GitHub Actions** - Automated CI/CD pipelines for testing, building, and releasing
3. **fastforge** - Flutter packaging tool for generating platform-specific distribution formats

The system supports both local development builds and automated release builds, with separate workflows for draft builds (CI) and tagged releases (production).

Sources: [Makefile:1-543](), [.github/workflows/build.yml:1-523](), [pubspec.yaml:1-212]()

---

## Dependency Management

### Flutter and SDK Versions

The Flutter SDK version is strictly controlled and parsed by both the Makefile and GitHub Actions workflows:

```yaml
environment:
  sdk: ^3.10.4
  flutter: ^3.38.5
```

**Critical Note**: This SDK version must not be removed as it is parsed/grepped by the build system to configure the environment ([pubspec.yaml:6-12]()).

The version is extracted in the Makefile for Linux builds:

```makefile
REQUIRED_VER = $(shell sed -n '/environment:/,/flutter:/ s/.*flutter:[[:space:]]*//p' pubspec.yaml | tr -d " '^\"")
```

Sources: [pubspec.yaml:6-12](), [Makefile:180](), [.github/workflows/build.yml:18]()

### Runtime Dependencies

The application uses 100+ Flutter packages managed through `pubspec.yaml`, organized into categories:

| Category | Key Packages | Purpose |
|----------|-------------|---------|
| State Management | `hooks_riverpod`, `riverpod_annotation`, `flutter_hooks` | App state and reactive programming |
| Data Persistence | `drift`, `drift_flutter`, `shared_preferences` | Database and settings storage |
| Networking | `dio`, `grpc`, `cupertino_http` | HTTP/gRPC communication |
| Platform Integration | `window_manager`, `tray_manager`, `mobile_scanner` | Desktop/mobile features |
| Native Interop | `ffi`, `protobuf` | FFI bindings and protocol buffers |
| Analytics | `sentry_flutter`, `sentry_dart_plugin` | Error tracking |

Sources: [pubspec.yaml:14-137]()

### Development Dependencies

Code generation and build tooling dependencies:

```yaml
dev_dependencies:
  build_runner: ^2.4.13
  freezed: ^2.4.7
  riverpod_generator: ^2.4.3
  drift_dev: ^2.21.0
  ffigen: ^19.1.0
  slang_build_runner: ^4.4.0
```

Sources: [pubspec.yaml:138-153]()

### Native Core Versioning

The native hiddify-core version is tracked separately:

```properties
core.version=4.0.4
```

This version determines which native libraries are downloaded during the prepare phase ([dependencies.properties:1]()).

Sources: [dependencies.properties:1](), [Makefile:53]()

---

## Build Tooling and Makefile Architecture

### Build Tool Selection

The build system uses **fastforge** (a Flutter packaging tool) for all platform releases except local development:

```bash
dart pub global activate fastforge
```

The Makefile abstracts platform-specific complexity through a hierarchical target system.

Sources: [Makefile:148](), [Makefile:259]()

### Makefile Target Hierarchy

```mermaid
graph TB
    subgraph "Preparation Targets"
        common[common-prepare]
        android[android-prepare]
        ios[ios-prepare]
        windows[windows-prepare]
        macos[macos-prepare]
        linux[linux-amd64-prepare]
    end
    
    subgraph "Library Download Targets"
        androidLibs[android-libs]
        iosLibs[ios-libs]
        windowsLibs[windows-libs]
        macosLibs[macos-libs]
        linuxLibs[linux-amd64-libs]
    end
    
    subgraph "Release Targets"
        androidRelease[android-release]
        iosRelease[ios-release]
        windowsRelease[windows-release]
        macosRelease[macos-release]
        linuxRelease[linux-release]
    end
    
    common --> get[get]
    common --> gen[gen]
    common --> translate[translate]
    
    android --> common
    android --> androidLibs
    ios --> common
    ios --> iosLibs
    windows --> common
    windows --> windowsLibs
    macos --> common
    macos --> macosLibs
    linux --> common
    linux --> linuxLibs
    
    androidRelease --> androidApk[android-apk-release]
    androidRelease --> androidAab[android-aab-release]
    windowsRelease --> windowsZip[windows-zip-release]
    windowsRelease --> windowsExe[windows-exe-release]
    windowsRelease --> windowsMsix[windows-msix-release]
    linuxRelease --> linuxDeb[linux-deb-release]
    linuxRelease --> linuxAppImage[linux-appimage-release]
```

**Diagram: Makefile Target Dependency Tree**

Sources: [Makefile:80-110](), [Makefile:266-408]()

### Core Library Download Strategy

The Makefile downloads pre-built hiddify-core binaries from GitHub releases based on the `CHANNEL` variable:

```makefile
ifeq ($(CHANNEL),prod)
	CORE_URL=https://github.com/hiddify/hiddify-next-core/releases/download/v$(core.version)
else
	CORE_URL=https://github.com/hiddify/hiddify-next-core/releases/download/draft
endif
```

Platform-specific library targets:

```makefile
android-libs:
	$(MKDIR) $(ANDROID_OUT) || echo Folder already exists. Skipping...
	curl -L $(CORE_URL)/$(CORE_NAME)-android.tar.gz | tar xz -C $(ANDROID_OUT)/

windows-libs:
	$(MKDIR) $(DESKTOP_OUT) || echo Folder already exists. Skipping...
	curl -L $(CORE_URL)/$(CORE_NAME)-windows-amd64.tar.gz | tar xz -C $(DESKTOP_OUT)/
```

**Library Output Directories:**
- Android: `android/app/libs/`
- iOS: `ios/Frameworks/`
- Desktop (Windows/macOS/Linux): `hiddify-core/bin/`

Sources: [Makefile:52-56](), [Makefile:468-506]()

### Cross-Platform Compatibility

The Makefile handles OS-specific differences:

```makefile
ifeq ($(OS),Windows_NT)
    ifeq ($(IS_GITHUB_ACTIONS),)
        RM := rmdir /s /q
    endif
endif

# Define sed command based on the OS
ifeq ($(OS),Windows_NT)
    SED := sed -i
else
    ifeq ($(shell uname),Darwin) # macOS
        SED :=sed -i ''
    else # Linux
        SED :=sed -i
    endif
endif
```

Sources: [Makefile:20-39]()

---

## Code Generation

### Generation Pipeline

The build system uses multiple code generators that must be run in sequence:

```mermaid
graph LR
    get["flutter pub get"] --> gen["build_runner build"]
    gen --> translate["dart run slang"]
    translate --> platformPrepare["Platform-specific prepare"]
```

**Diagram: Code Generation Pipeline**

Sources: [Makefile:69-77]()

### Build Runner Targets

The `gen` target invokes `build_runner` to generate code for:

1. **Riverpod providers** - `riverpod_generator` generates `*.g.dart` files for annotated providers
2. **Freezed models** - `freezed` generates immutable data classes with `*.freezed.dart` files
3. **JSON serialization** - `json_serializable` generates `*.g.dart` files for model serialization
4. **Drift database** - `drift_dev` generates database access code
5. **FFI bindings** - `ffigen` generates native library bindings

```makefile
gen:
	dart run build_runner build --delete-conflicting-outputs
```

Configuration in `pubspec.yaml`:

```yaml
ffigen:
  name: "HiddifyCoreNativeLibrary"
  description: "Bindings to Hiddify Core Library"
  output: "lib/gen/hiddify_core_generated_bindings.dart"
  headers:
    entry-points:
      - "hiddify-core/bin/desktop.h"
```

Sources: [Makefile:72-73](), [pubspec.yaml:198-204]()

### Protocol Buffer Generation

The system supports generating protobuf code for Dart, Kotlin, and Go:

```makefile
protos: generate_go_protoc generate_kotlin_protos generate_dart_protoc

generate_dart_protoc:
	mkdir -p lib/hiddifycore/generated
	protoc --dart_out=grpc:lib/hiddifycore/generated --proto_path=hiddify-core/  $(shell find hiddify-core/v2 hiddify-core/extension -name "*.proto") google/protobuf/timestamp.proto
```

Sources: [Makefile:132-140]()

### Localization Generation

Translation files are generated using `slang`:

```makefile
translate:
	dart run slang
```

This processes `*.i18n.json` files and generates type-safe translation classes.

Sources: [Makefile:75-76](), [pubspec.yaml:25-26]()

---

## Platform-Specific Build Processes

### Android Build Process

Android builds support two output formats through fastforge:

**APK (Direct Install)**
```makefile
android-apk-release:
	fastforge package \
	  --platform android \
	  --targets apk \
	  --skip-clean \
	  --build-target=$(TARGET) \
	  --build-target-platform=android-arm,android-arm64,android-x64 \
	  --build-dart-define=sentry_dsn=$(SENTRY_DSN)
```

**AAB (Google Play)**
```makefile
android-aab-release:
	fastforge package \
	  --platform android \
	  --targets aab \
	  --skip-clean \
	  --build-target=$(TARGET) \
	  --build-dart-define=sentry_dsn=$(SENTRY_DSN) \
	  --build-dart-define=release=google-play
```

**Output Files:**
- `build/app/outputs/flutter-apk/*arm64-v8a*.apk`
- `build/app/outputs/flutter-apk/*armeabi-v7a*.apk`
- `build/app/outputs/flutter-apk/*x86_64*.apk`
- `build/app/outputs/flutter-apk/app-release.apk` (universal)
- `build/app/outputs/bundle/release/app-release.aab`

Sources: [Makefile:268-286](), [.github/workflows/build.yml:297-312]()

### iOS Build Process

iOS builds require:
1. Apple codesigning certificates
2. Mobile provisioning profiles
3. Export options plist

```makefile
ios-release:
	fastforge package --platform ios --targets ipa --build-export-options-plist ios/exportOptions.plist $(DISTRIBUTOR_ARGS)
```

**iOS-specific preparation:**
```makefile
ios-prepare: common-prepare ios-libs 
	cd ios; pod repo update; pod install;echo "done ios prepare"
```

Sources: [Makefile:465-466](), [Makefile:91-92](), [.github/workflows/build.yml:115-133]()

### Windows Build Process

Windows produces three distribution formats:

```makefile
windows-release: windows-zip-release windows-exe-release windows-msix-release
```

**1. Portable ZIP**
```makefile
windows-zip-release:
	fastforge package \
	  --platform windows \
	  --targets zip \
	  --skip-clean \
	  --build-target=$(TARGET) \
	  --build-dart-define=sentry_dsn=$(SENTRY_DSN) \
	  --build-dart-define=portable=true
```

Post-processing extracts and repacks the ZIP with a proper directory structure ([Makefile:289-309]()).

**2. Inno Setup EXE**
```makefile
windows-exe-release:
	fastforge package \
	  --platform windows \
	  --targets exe \
	  --skip-clean \
	  --build-target=$(TARGET) \
	  --build-dart-define=sentry_dsn=$(SENTRY_DSN)
```

**3. MSIX Package**
```makefile
windows-msix-release:
	fastforge package \
	  --platform windows \
	  --targets msix \
	  --skip-clean \
	  --build-target=$(TARGET) \
	  --build-dart-define=sentry_dsn=$(SENTRY_DSN)
```

MSIX configuration is defined in `windows/packaging/msix/make_config.yaml`:

```yaml
display_name: Hiddify
identity_name: Hiddify.HiddifyNext
msix_version: 4.0.4.0
capabilities: internetClient, internetClientServer, privateNetworkClientServer
protocol_activation: hiddify, v2ray, v2rayn, v2rayng, clash, clashmeta, sing-box
```

Sources: [Makefile:287-326](), [windows/packaging/msix/make_config.yaml:1-17]()

### macOS Build Process

macOS builds produce DMG and PKG installers:

```makefile
macos-release:
	fastforge package --platform macos --targets dmg,pkg $(DISTRIBUTOR_ARGS)
```

**Preparation requirements:**
```makefile
macos-install-deps:
	brew install create-dmg tree 
	npm install -g appdmg
	dart pub global activate fastforge
```

Sources: [Makefile:462-463](), [Makefile:145-148]()

### Linux Build Process

Linux builds support multiple architectures and formats:

```mermaid
graph TB
    subgraph "Architectures"
        amd64[linux-amd64]
        arm64[linux-arm64]
        amd64musl[linux-amd64-musl]
        arm64musl[linux-arm64-musl]
    end
    
    subgraph "Formats"
        deb[DEB Package]
        appimage[AppImage]
    end
    
    amd64 --> deb
    amd64 --> appimage
    arm64 --> deb
    arm64 --> appimage
    amd64musl --> deb
    amd64musl --> appimage
    arm64musl --> deb
    arm64musl --> appimage
```

**Diagram: Linux Build Matrix**

**DEB Package:**
```makefile
linux-deb-release:
	fastforge package \
	--platform linux \
	--targets deb \
	--skip-clean \
	--build-target=$(TARGET) \
	--build-dart-define=sentry_dsn=$(SENTRY_DSN)
```

**AppImage with Portable Data:**
```makefile
linux-appimage-release:
	fastforge package \
	--platform linux \
	--targets appimage \
	--skip-clean \
	--build-target=$(TARGET) \
	--build-dart-define=sentry_dsn=$(SENTRY_DSN)
```

The AppImage undergoes extensive post-processing ([Makefile:380-407]()) to:
1. Extract the AppImage
2. Replace `AppRun` script with custom version
3. Add `StartupWMClass` to desktop entry
4. Rebuild AppImage
5. Create portable package with `.home` directory
6. Compress to `.tar.gz`

Sources: [Makefile:335-407](), [.github/workflows/build.yml:80-98]()

### Linux Dependency Installation

The Makefile automates Linux development environment setup:

```makefile
linux-install-deps:
	@$(BLUE)Installing Debian/Ubuntu dependencies...$(DONE)
	sudo apt-get update -y
	sudo apt-get install -y $(LINUX_DEPS)
	# Install appimagetool
	# Clone Flutter SDK
	# Sync Flutter version
	# Install fastforge
```

Dependencies are tracked in `linux_deps.list` and include libraries for:
- GTK development (`libgtk-3-dev`)
- MPRIS media controls (`libmpv-dev`)
- Native compilation (`clang`, `cmake`, `ninja-build`)
- AppImage packaging (`libfuse2`)

Sources: [Makefile:187-235]()

### Dockerized Linux Builds

For building without a local Linux environment:

```makefile
linux-docker-release:
	docker build -t $(DOCKER_IMAGE_NAME) -f Dockerfile .
	docker run --rm \
		-v "$(CURDIR)://host" \
		-v $(DOCKER_FLUTTER_VOL)://root/develop/flutter \
		-v $(DOCKER_PUB_VOL)://root/.pub-cache \
		$(DOCKER_IMAGE_NAME)
```

Docker volumes cache Flutter SDK and pub cache for faster subsequent builds.

Sources: [Makefile:440-460]()

---

## CI/CD Pipeline Architecture

### Workflow Structure

```mermaid
graph TB
    subgraph "Triggers"
        pr[Pull Request]
        pushMain[Push to main/dev]
        tagPush[Tag Push v*]
    end
    
    subgraph "Workflows"
        ci[CI Workflow]
        build[Build Workflow]
        release[Release Workflow]
        winget[WinGet Workflow]
    end
    
    subgraph "Jobs"
        test[Test Job]
        buildMatrix[Build Job Matrix]
        updateDraft[Update Draft]
        uploadRelease[Upload Release]
        testflight[TestFlight Upload]
        googlePlay[Google Play Upload]
    end
    
    pr --> ci
    pushMain --> ci
    ci --> build
    
    tagPush --> release
    release --> build
    
    build --> test
    test --> buildMatrix
    buildMatrix --> updateDraft
    buildMatrix --> uploadRelease
    uploadRelease --> testflight
    uploadRelease --> googlePlay
    uploadRelease --> winget
```

**Diagram: CI/CD Workflow Architecture**

Sources: [.github/workflows/ci.yml:1-34](), [.github/workflows/build.yml:1-35](), [.github/workflows/release.yml:1-21]()

### Build Job Matrix

The build workflow uses a matrix strategy to build 6 platforms in parallel:

```yaml
strategy:
  fail-fast: false
  matrix:
    include:
      - platform: android-apk
        os: ubuntu-latest
        targets: apk
      - platform: android-aab
        os: ubuntu-latest
        targets: aab
      - platform: windows
        os: windows-latest
        aarch: amd64
        targets: exe,msix,zip
      - platform: linux-amd64
        os: ubuntu-22.04
        aarch: amd64
        targets: deb,gz
      - platform: macos
        os: macos-15
        aarch: universal
        targets: dmg,pkg
      - platform: ios
        os: macos-15
        aarch: universal
        targets: ipa
```

Sources: [.github/workflows/build.yml:63-109]()

### Build Step Sequence

For each platform in the matrix:

```mermaid
sequenceDiagram
    participant GH as GitHub Actions
    participant Setup as Setup Steps
    participant Make as Makefile
    participant Sign as Code Signing
    participant Upload as Artifact Upload
    
    GH->>Setup: Checkout code
    Setup->>Setup: Setup Flutter SDK
    Setup->>Setup: Setup platform tools (Java/NDK/etc)
    Setup->>Setup: Cache dependencies
    Setup->>Make: make platform-install-deps
    Make->>Make: Install platform dependencies
    Setup->>Sign: Setup signing certificates/keys
    GH->>Make: make platform-prepare
    Make->>Make: Download native libraries
    Make->>Make: Run code generation
    GH->>Make: make platform-release
    Make->>Make: Build platform artifacts
    Make->>Sign: Code sign artifacts
    Sign->>Upload: Upload to GitHub
```

**Diagram: Build Step Execution Sequence**

Sources: [.github/workflows/build.yml:111-352]()

### Environment Variables

Key environment variables controlling the build:

| Variable | Purpose | Example |
|----------|---------|---------|
| `CHANNEL` | Build channel (dev/prod) | `dev` |
| `FLUTTER_VERSION` | Flutter SDK version | `3.38.5` |
| `UPLOAD_ARTIFACT` | Whether to upload artifacts | `true` |
| `TAG_NAME` | Release tag name | `v4.0.4` |
| `SENTRY_DSN` | Sentry error tracking URL | (secret) |
| `IS_GITHUB_ACTIONS` | Running in CI flag | `1` |

Sources: [.github/workflows/build.yml:15-33](), [Makefile:16]()

### Code Signing Configuration

**Android:** Signing key and properties are injected from secrets:

```yaml
- name: Setup Android Signing Properties
  run: |
    echo "${{ secrets.ANDROID_SIGNING_KEY }}" | base64 --decode > android/key.jks
    echo "storeFile=$(pwd)/android/key.jks" > android/key.properties
    echo "storePassword=${{ secrets.ANDROID_SIGNING_STORE_PASSWORD }}" >> android/key.properties
```

**Windows:** PFX certificate for code signing:

```yaml
- name: Setup Windows Signing Properties
  run: |
    [IO.File]::WriteAllBytes("windows\sign.pfx", [Convert]::FromBase64String("${{ secrets.WINDOWS_SIGNING_KEY }}"))
```

**Apple (iOS/macOS):** P12 certificates and provisioning profiles:

```yaml
- name: Import Apple Codesign Certificates
  uses: apple-actions/import-codesign-certs@v3
  with: 
    p12-file-base64: "${{ secrets.APPLE_CERTIFICATE_P12 }}"
    p12-password: "${{ secrets.APPLE_CERTIFICATE_P12_PASSWORD }}"
```

Sources: [.github/workflows/build.yml:213-227](), [.github/workflows/build.yml:115-133]()

### Artifact Distribution

**Draft Builds (CI):**
- Uploaded to GitHub draft release
- Updated on every push to main/dev branches
- Artifacts retained for 1 day

```yaml
- name: Create or Update Draft Release
  uses: softprops/action-gh-release@v1
  with:
    files: ./out/*
    name: 'draft'
    tag_name: 'draft'
    prerelease: true
```

**Tagged Releases:**
- Uploaded to versioned GitHub release
- Deployed to app stores (Google Play, Apple App Store)
- Published to package managers (WinGet)

Sources: [.github/workflows/build.yml:359-424](), [.github/workflows/build.yml:425-475]()

### Sentry Integration

Debug symbols are uploaded to Sentry for crash reporting:

```yaml
- name: Upload Debug Symbols
  env:
    SENTRY_AUTH_TOKEN: ${{ secrets.SENTRY_AUTH_TOKEN }}
    SENTRY_DIST: ${{ matrix.platform == 'android-aab' && 'google-play' || 'general' }}
  run: |
    dart pub global activate sentry_dart_plugin
    dart run sentry_dart_plugin
```

Configuration in `pubspec.yaml`:

```yaml
sentry:
  upload_debug_symbols: true
  upload_source_maps: true
  upload_sources: true
  log_level: info
  ignore_missing: true
```

Sources: [.github/workflows/build.yml:283-293](), [pubspec.yaml:206-211]()

---

## Version Management and Release Process

### Versioning Strategy

Hiddify uses semantic versioning with a build number encoding:

```
version: X.Y.Z+BBBBB
```

Where `BBBBB = X * 10000 + Y * 100 + Z`

Example: `4.0.4+40004`

Sources: [pubspec.yaml:4](), [.github/change_version.sh:21]()

### Automated Version Bumping

The `change_version.sh` script automates version updates:

```bash
#!/bin/bash
read -p "new Version? (provide the next x.y.z semver) : " TAG 
IFS="." read -r -a VERSION_ARRAY <<< "$TAG" 
VERSION_STR="${VERSION_ARRAY[0]}.${VERSION_ARRAY[1]}.${VERSION_ARRAY[2]}" 
BUILD_NUMBER=$(( ${VERSION_ARRAY[0]} * 10000 + ${VERSION_ARRAY[1]} * 100 + ${VERSION_ARRAY[2]} )) 
```

The script updates:
1. `pubspec.yaml` - Flutter version string
2. `windows/packaging/msix/make_config.yaml` - MSIX version
3. `ios/Runner.xcodeproj/project.pbxproj` - iOS build number and marketing version
4. `HISTORY.md` - Generated changelog using `gitchangelog`

Sources: [.github/change_version.sh:1-40](), [Makefile:533-534]()

### Release Trigger Flow

```mermaid
graph LR
    local["Local: bash change_version.sh"] --> commit["Git commit with version changes"]
    commit --> tag["Git tag v4.0.4"]
    tag --> push["Git push with tags"]
    push --> ghActions["GitHub Actions detects tag"]
    ghActions --> releaseWorkflow["release.yml workflow"]
    releaseWorkflow --> build["build.yml with tag-name param"]
    build --> artifacts["Build all platforms"]
    artifacts --> ghRelease["Create GitHub Release"]
    artifacts --> stores["Deploy to app stores"]
```

**Diagram: Release Creation Flow**

Sources: [.github/change_version.sh:35-39](), [.github/workflows/release.yml:1-21]()

### Distribution Channels

| Platform | Distribution Method | Automation |
|----------|---------------------|------------|
| Android | Google Play (beta track) | Automated via `r0adkll/upload-google-play@v1` |
| iOS | TestFlight | Automated via `Apple-Actions/upload-testflight-build@v1` |
| Windows | GitHub Releases, WinGet | Automated via `vedantmgoyal9/winget-releaser@2` |
| macOS | GitHub Releases | Manual App Store submission |
| Linux | GitHub Releases | Manual |

Sources: [.github/workflows/build.yml:467-475](), [.github/workflows/build.yml:477-522](), [.github/workflows/winget.yml:1-18]()

### Build Artifact Naming

Artifacts follow a consistent naming scheme defined in environment variables:

```yaml
TARGET_NAME_apk: "Hiddify-Android"
TARGET_NAME_aab: "Hiddify-Android"
TARGET_NAME_exe: "Hiddify-Windows-Setup-x64"
TARGET_NAME_msix: "Hiddify-Windows-x64"
TARGET_NAME_zip: "Hiddify-Windows-Portable-x64"
TARGET_NAME_dmg: "Hiddify-MacOS"
TARGET_NAME_pkg: "Hiddify-MacOS-Installer"
TARGET_NAME_ipa: "Hiddify-iOS"
TARGET_NAME_deb: "Hiddify-Debian-x64"
TARGET_NAME_gz: "Hiddify-Linux-x64-AppImage.tar"
```

Sources: [.github/workflows/build.yml:22-32]()

---

## Build Configuration Files

### Key Configuration Files

| File | Purpose | Platform |
|------|---------|----------|
| `pubspec.yaml` | Flutter dependencies and app metadata | All |
| `dependencies.properties` | Native core version tracking | All |
| `Makefile` | Build automation and orchestration | All |
| `android/key.properties` | Android signing configuration | Android |
| `ios/exportOptions.plist` | iOS export configuration | iOS |
| `windows/packaging/msix/make_config.yaml` | MSIX package configuration | Windows |
| `linux/packaging/appimage/AppRun` | AppImage launcher script | Linux |
| `build.yaml` | Drift/build_runner configuration | All |

Sources: [pubspec.yaml:1-212](), [dependencies.properties:1](), [windows/packaging/msix/make_config.yaml:1-21]()

### Platform-Specific Asset Embedding

**Flutter Assets:**
```yaml
flutter:
  assets:
    - assets/images/logo.svg
    - assets/images/tray_icon.ico
    - assets/images/tray_icon.png
    # ... platform-specific tray icons
```

**Platform-Specific:**
- **Android**: Native libraries in `android/app/libs/*.aar`
- **iOS**: Frameworks in `ios/Frameworks/HiddifyCore.xcframework`
- **Windows/macOS/Linux**: Shared libraries in `hiddify-core/bin/`

Sources: [pubspec.yaml:155-172](), [Makefile:42-46]()

---

## Local Development Workflow

### Initial Setup

For developers setting up a local build environment:

```bash
# 1. Clone repository
git clone https://github.com/hiddify/hiddify-app.git
cd hiddify-app

# 2. Install platform dependencies
make android-install-deps  # or windows-install-deps, linux-install-deps, etc.

# 3. Prepare for target platform
make android-prepare       # Downloads libs, runs codegen, etc.

# 4. Build release
make android-release       # Creates APK/AAB in dist/ folder
```

**For desktop development:**
```bash
# Quick dev build (no distribution packaging)
flutter run -d windows  # or macos, linux
```

Sources: [Makefile:80-86](), [Makefile:208-235]()

### Development Build vs Release Build

| Aspect | Development (`flutter run`) | Release (`make platform-release`) |
|--------|----------------------------|-----------------------------------|
| Entry Point | `lib/main.dart` | `lib/main.dart` or `lib/main_prod.dart` |
| Optimization | Debug mode, hot reload | AOT compilation, minification |
| Native Libs | Manually placed | Downloaded via Makefile |
| Signing | Debug keystore | Production certificates |
| Output | Runs directly | Distribution packages in `dist/` |

The `TARGET` variable in the Makefile determines the entry point:

```makefile
ifeq ($(CHANNEL),prod)
	TARGET=lib/main_prod.dart
else
	TARGET=lib/main.dart
endif
```

Sources: [Makefile:58-62](), [Makefile:64-65]()

---

## Build Performance Optimization

### Caching Strategy

**GitHub Actions:**
- Gradle cache for Android builds ([.github/workflows/build.yml:196-206]())
- Flutter SDK cache ([.github/workflows/build.yml:42-46]())
- Docker volumes for Linux builds ([Makefile:447-456]())

**Local Development:**
- Pub cache: `~/.pub-cache/`
- Flutter SDK: `~/develop/flutter/` (Linux)
- Build outputs: `build/` (ignored by git)

### Parallel Builds

The CI/CD pipeline builds all 6 platforms in parallel using GitHub Actions matrix strategy with `fail-fast: false`, allowing partial success if one platform fails.

### Disk Space Management

For resource-constrained CI runners:

```yaml
- name: Clean up disk space
  if: startsWith(matrix.platform,'android')
  run: |
    sudo rm -rf /usr/share/dotnet
    sudo rm -rf /opt/ghc
    sudo rm -rf /opt/hostedtoolcache/CodeQL
    rm -rf ~/.gradle/caches
```

Sources: [.github/workflows/build.yml:151-167]()

---

## Troubleshooting Common Build Issues

### Native Library Mismatch

**Symptom**: Build succeeds but app crashes on startup

**Solution**: Ensure `dependencies.properties` version matches the downloaded libraries:

```bash
# Verify downloaded version
cat dependencies.properties
# core.version=4.0.4

# Re-download libraries
make android-libs
```

### Code Generation Conflicts

**Symptom**: Build errors mentioning "conflicting outputs"

**Solution**: Use `--delete-conflicting-outputs` flag:

```bash
dart run build_runner build --delete-conflicting-outputs
```

This is already included in the `make gen` target ([Makefile:73]()).

### Flutter Version Mismatch

**Symptom**: "Your Flutter SDK version is X.Y.Z but requires ^A.B.C"

**Solution**: Use the exact version specified in `pubspec.yaml`:

```bash
# Linux/macOS
flutter channel stable
flutter upgrade --force 3.38.5

# Or use Makefile automation
make linux-flutter-sync
```

Sources: [Makefile:237-256]()

### Platform-Specific Dependency Issues

**Symptom**: Missing native dependencies during build

**Solution**: Run platform-specific installation script:

```bash
# Linux (installs system packages from linux_deps.list)
make linux-install-deps

# macOS (installs brew packages)
make macos-install-deps

# Windows (installs via chocolatey)
make windows-install-deps
```

Sources: [Makefile:145-260]()

---

# Page: Dependencies and Tooling

# Dependencies and Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/change_version.sh](.github/change_version.sh)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.gitmodules](.gitmodules)
- [HISTORY.md](HISTORY.md)
- [Makefile](Makefile)
- [android/app/build.gradle](android/app/build.gradle)
- [android/build.gradle](android/build.gradle)
- [android/gradle.properties](android/gradle.properties)
- [android/gradle/wrapper/gradle-wrapper.properties](android/gradle/wrapper/gradle-wrapper.properties)
- [android/settings.gradle](android/settings.gradle)
- [dependencies.properties](dependencies.properties)
- [ios/Podfile.lock](ios/Podfile.lock)
- [ios/Runner.xcodeproj/project.pbxproj](ios/Runner.xcodeproj/project.pbxproj)
- [lib/core/localization/translations.dart](lib/core/localization/translations.dart)
- [lib/features/common/qr_code_scanner_screen.dart](lib/features/common/qr_code_scanner_screen.dart)
- [lib/features/route_rules/widget/setting_detail_chips.dart](lib/features/route_rules/widget/setting_detail_chips.dart)
- [lib/hiddifycore/hiddify_core_service_provider.dart](lib/hiddifycore/hiddify_core_service_provider.dart)
- [linux/flutter/generated_plugin_registrant.cc](linux/flutter/generated_plugin_registrant.cc)
- [linux/flutter/generated_plugins.cmake](linux/flutter/generated_plugins.cmake)
- [macos/Flutter/GeneratedPluginRegistrant.swift](macos/Flutter/GeneratedPluginRegistrant.swift)
- [macos/Podfile.lock](macos/Podfile.lock)
- [pubspec.lock](pubspec.lock)
- [pubspec.yaml](pubspec.yaml)
- [scripts/package_windows.ps1](scripts/package_windows.ps1)
- [windows/flutter/generated_plugin_registrant.cc](windows/flutter/generated_plugin_registrant.cc)
- [windows/flutter/generated_plugins.cmake](windows/flutter/generated_plugins.cmake)
- [windows/packaging/msix/make_config.yaml](windows/packaging/msix/make_config.yaml)

</details>



This page documents the dependency management system, code generation tooling, and platform-specific build dependencies used in Hiddify. It covers Flutter/Dart dependency specification, native library integration, and the toolchain required to build the application across six platforms.

For information about the CI/CD automation that uses these dependencies, see [CI/CD Pipeline](#3.2). For platform-specific build processes, see [Platform-Specific Builds](#3.3).

---

## Flutter and Dart SDK Requirements

The project requires specific SDK versions that are strictly enforced across the build system:

| Component | Version | Configuration |
|-----------|---------|---------------|
| Flutter SDK | `3.38.5` | [pubspec.yaml:12]() |
| Dart SDK | `^3.10.4` | [pubspec.yaml:7]() |
| Android NDK | `r28c` | [.github/workflows/build.yml:19]() |

**Critical Note**: The Flutter SDK version in [pubspec.yaml:12]() is parsed by both Makefile and Dockerfile to configure the build environment. This value must not be removed or modified without updating the corresponding extraction logic in [Makefile:180]() and the Dockerfile.

The Makefile provides a `linux-flutter-sync` target that automatically checks out the correct Flutter version from the cloned SDK:

```makefile
# Extracts required version from pubspec.yaml
REQUIRED_VER = $(shell sed -n '/environment:/,/flutter:/ s/.*flutter:[[:space:]]*//p' pubspec.yaml | tr -d " '^\"")
```

**Sources**: [pubspec.yaml:6-12](), [Makefile:180-256](), [.github/workflows/build.yml:18-19]()

---

## Dependency Management System

### Dependency Specification Architecture

```mermaid
graph TB
    subgraph "Dependency Sources"
        PubDev["pub.dev<br/>(Public Registry)"]
        GitHub["GitHub Repositories<br/>(Git Dependencies)"]
        SDK["Flutter SDK<br/>(Built-in Packages)"]
    end
    
    subgraph "Specification Files"
        PubspecYAML["pubspec.yaml<br/>Version Constraints"]
        PubspecLock["pubspec.lock<br/>Resolved Versions"]
        DepProps["dependencies.properties<br/>core.version=4.0.4"]
    end
    
    subgraph "Platform Dependencies"
        AndroidGradle["android/app/build.gradle<br/>Gradle Dependencies"]
        IOSPodfile["ios/Podfile.lock<br/>CocoaPods"]
        MacOSPodfile["macos/Podfile.lock<br/>CocoaPods"]
        WindowsCMake["windows/flutter/generated_plugins.cmake"]
        LinuxCMake["linux/flutter/generated_plugins.cmake"]
    end
    
    subgraph "Native Core"
        HiddifyCore["hiddify-core Binaries<br/>Go-based Proxy Engine"]
    end
    
    PubDev --> PubspecYAML
    GitHub --> PubspecYAML
    SDK --> PubspecYAML
    PubspecYAML --> PubspecLock
    DepProps --> HiddifyCore
    
    PubspecLock --> AndroidGradle
    PubspecLock --> IOSPodfile
    PubspecLock --> MacOSPodfile
    PubspecLock --> WindowsCMake
    PubspecLock --> LinuxCMake
```

**Sources**: [pubspec.yaml:1-212](), [pubspec.lock:1-50](), [dependencies.properties:1]()

### Core Dependencies

The application relies on 60+ direct dependencies, organized by functional area:

#### State Management and Architecture
| Package | Version | Purpose |
|---------|---------|---------|
| `hooks_riverpod` | `^2.4.10` | State management provider |
| `riverpod_annotation` | `^2.3.4` | Code generation annotations |
| `flutter_hooks` | `^0.20.5` | Widget lifecycle hooks |
| `fpdart` | `^1.1.0` | Functional programming utilities |

#### Data Persistence
| Package | Version | Purpose |
|---------|---------|---------|
| `drift` | `^2.21.0` | Type-safe SQL database |
| `drift_flutter` | `^0.2.1` | Flutter integration for Drift |
| `shared_preferences` | `^2.5.2` | Key-value storage |
| `sqlite3_flutter_libs` | `^0.5.28` | SQLite native binaries |

#### Networking and HTTP
| Package | Version | Purpose |
|---------|---------|---------|
| `dio` | `^5.4.1` | HTTP client |
| `dio_smart_retry` | `^7.0.1` | Automatic request retry |
| `cupertino_http` | `^2.0.1` | Native HTTP on iOS/macOS |
| `grpc` | `^4.0.1` | gRPC client for core communication |

#### Native Integration
| Package | Version | Purpose |
|---------|---------|---------|
| `ffi` | `^2.1.2` | Foreign Function Interface for desktop |
| `window_manager` | `^0.5.0` | Desktop window control |
| `tray_manager` | `^0.5.0` | System tray integration |
| `mobile_scanner` | `^6.0.1` | QR code scanning |

#### Code Generation Support
| Package | Version | Purpose |
|---------|---------|---------|
| `freezed_annotation` | `^2.4.1` | Immutable model annotations |
| `json_annotation` | `^4.9.0` | JSON serialization annotations |
| `dart_mappable` | `^4.2.1` | Advanced model mapping |

**Sources**: [pubspec.yaml:14-137]()

### Git Dependencies

Two packages are sourced directly from GitHub repositories:

```yaml
circle_flags:
  git: https://github.com/hiddify-com/flutter_circle_flags.git

installed_apps:
  git: https://github.com/VB10/installed_apps
```

The `circle_flags` package is a forked version maintained by the Hiddify team. The `installed_apps` package is used for Android per-app proxy functionality.

**Sources**: [pubspec.yaml:96-119]()

### Development Dependencies

Build-time tooling includes 11 dev dependencies:

| Package | Version | Purpose |
|---------|---------|---------|
| `build_runner` | `^2.4.13` | Code generation orchestrator |
| `freezed` | `^2.4.7` | Immutable class generator |
| `riverpod_generator` | `^2.4.3` | Provider code generator |
| `drift_dev` | `^2.21.0` | Database schema generator |
| `json_serializable` | `^6.7.1` | JSON serialization generator |
| `ffigen` | `^19.1.0` | FFI binding generator |
| `slang_build_runner` | `^4.4.0` | i18n translation generator |
| `flutter_gen_runner` | `^5.4.0` | Asset code generator |
| `dart_mappable_builder` | `^4.2.1` | Mapping code generator |

**Sources**: [pubspec.yaml:138-153]()

---

## Code Generation Pipeline

### Generation Tools and Targets

```mermaid
graph LR
    subgraph "Source Files"
        DartSource["*.dart with annotations"]
        ProtoFiles["*.proto files"]
        i18nFiles["i18n/*.i18n.yaml"]
        AssetFiles["assets/**"]
        DriftSchemas["*.drift schemas"]
        NativeHeaders["hiddify-core/bin/desktop.h"]
    end
    
    subgraph "Code Generators"
        BuildRunner["build_runner"]
        FreezedGen["freezed"]
        RiverpodGen["riverpod_generator"]
        DriftGen["drift_dev"]
        JsonGen["json_serializable"]
        FFIGen["ffigen"]
        SlangGen["slang_build_runner"]
        FlutterGen["flutter_gen_runner"]
        ProtocGen["protoc_plugin"]
    end
    
    subgraph "Generated Outputs"
        FreezedOut["*.freezed.dart<br/>Immutable Models"]
        RiverpodOut["*.g.dart<br/>Providers"]
        DriftOut["database.g.dart<br/>Type-safe SQL"]
        JsonOut["*.g.dart<br/>JSON Converters"]
        FFIOut["hiddify_core_generated_bindings.dart"]
        SlangOut["translations.g.dart"]
        FlutterGenOut["gen/assets.gen.dart"]
        ProtoOut["lib/hiddifycore/generated/*.pb.dart"]
    end
    
    DartSource --> BuildRunner
    BuildRunner --> FreezedGen
    BuildRunner --> RiverpodGen
    BuildRunner --> DriftGen
    BuildRunner --> JsonGen
    
    ProtoFiles --> ProtocGen
    i18nFiles --> SlangGen
    AssetFiles --> FlutterGen
    NativeHeaders --> FFIGen
    DriftSchemas --> DriftGen
    
    FreezedGen --> FreezedOut
    RiverpodGen --> RiverpodOut
    DriftGen --> DriftOut
    JsonGen --> JsonOut
    FFIGen --> FFIOut
    SlangGen --> SlangOut
    FlutterGen --> FlutterGenOut
    ProtocGen --> ProtoOut
```

**Sources**: [pubspec.yaml:138-153](), [Makefile:72-77](), [Makefile:132-140]()

### Build Runner Configuration

The primary code generation command orchestrates multiple generators:

```bash
make gen
# Executes: dart run build_runner build --delete-conflicting-outputs
```

This single command triggers:
- **Freezed**: Generates immutable data classes with `copyWith`, `==`, `toString`, and `hashCode`
- **Riverpod Generator**: Creates type-safe providers from annotated functions
- **Drift Dev**: Generates type-safe SQL queries and DAOs from table definitions
- **JSON Serializable**: Creates `toJson`/`fromJson` methods for models
- **Dart Mappable Builder**: Advanced mapping and conversion logic

**Sources**: [Makefile:72-73]()

### FFI Bindings Generation

Desktop platforms (Windows, macOS, Linux) use direct FFI to communicate with the native core. Bindings are generated using `ffigen`:

```yaml
# pubspec.yaml:198-204
ffigen:
  name: "HiddifyCoreNativeLibrary"
  description: "Bindings to Hiddify Core Library"
  output: "lib/gen/hiddify_core_generated_bindings.dart"
  headers:
    entry-points:
      - "hiddify-core/bin/desktop.h"
```

This generates the `HiddifyCoreNativeLibrary` class with type-safe Dart wrappers for all native functions exposed in the C header.

**Sources**: [pubspec.yaml:198-204]()

### Protocol Buffers Generation

The application uses Protocol Buffers for gRPC communication with the native core. Three separate generation targets exist:

```bash
# Generate Go protobuf code in hiddify-core
make generate_go_protoc

# Generate Kotlin protobuf code for Android
make generate_kotlin_protos

# Generate Dart protobuf code for Flutter
make generate_dart_protoc
```

The Dart protobuf generation target:

```bash
protoc --dart_out=grpc:lib/hiddifycore/generated \
       --proto_path=hiddify-core/ \
       $(find hiddify-core/v2 hiddify-core/extension -name "*.proto")
```

This creates `.pb.dart` and `.pbgrpc.dart` files for all service definitions.

**Sources**: [Makefile:132-140](), [android/app/build.gradle:6-21]()

### Translation Generation

Internationalization uses the `slang` package with YAML translation files:

```bash
make translate
# Executes: dart run slang
```

This reads files from `i18n/*.i18n.yaml` and generates `lib/gen/translations.g.dart` with type-safe translation accessors for all supported locales (AR, EN, ES, FA, FR, ID, PT, RU, TR, ZH-CN, ZH-TW).

**Sources**: [Makefile:75-76](), [pubspec.yaml:25-26]()

---

## Native Core Integration

### Hiddify Core Versioning

The native proxy engine (hiddify-core) is a separate Go-based project. Its version is tracked in a dedicated properties file:

```properties
# dependencies.properties
core.version=4.0.4
```

This version determines which pre-built binaries are downloaded during the build process.

**Sources**: [dependencies.properties:1]()

### Binary Download Mechanism

```mermaid
graph TB
    subgraph "Build Process"
        MakePrepare["make <platform>-prepare"]
        MakeLibs["make <platform>-libs"]
    end
    
    subgraph "Version Resolution"
        DepProps["dependencies.properties<br/>core.version=4.0.4"]
        ChannelCheck{"CHANNEL=prod?"}
        ProdURL["https://github.com/hiddify/<br/>hiddify-next-core/releases/<br/>download/v4.0.4/"]
        DraftURL["https://github.com/hiddify/<br/>hiddify-next-core/releases/<br/>download/draft/"]
    end
    
    subgraph "Platform Binaries"
        AndroidAAR["hiddify-core-android.tar.gz<br/>→ android/app/libs/*.aar"]
        WindowsDLL["hiddify-core-windows-amd64.tar.gz<br/>→ hiddify-core/bin/*.dll"]
        LinuxSO["hiddify-core-linux-amd64.tar.gz<br/>→ hiddify-core/bin/*.so"]
        MacOSDylib["hiddify-core-macos.tar.gz<br/>→ hiddify-core/bin/*.dylib"]
        IOSFramework["hiddify-core-ios.tar.gz<br/>→ ios/Frameworks/*.xcframework"]
    end
    
    MakePrepare --> MakeLibs
    MakeLibs --> DepProps
    DepProps --> ChannelCheck
    ChannelCheck -->|Yes| ProdURL
    ChannelCheck -->|No| DraftURL
    
    ProdURL --> AndroidAAR
    ProdURL --> WindowsDLL
    ProdURL --> LinuxSO
    ProdURL --> MacOSDylib
    ProdURL --> IOSFramework
    
    DraftURL --> AndroidAAR
    DraftURL --> WindowsDLL
    DraftURL --> LinuxSO
    DraftURL --> MacOSDylib
    DraftURL --> IOSFramework
```

**Sources**: [Makefile:52-56](), [Makefile:468-505]()

### Platform-Specific Binary Targets

Each platform has a dedicated Makefile target that downloads the appropriate binary:

| Platform | Target | Binary Format | Destination |
|----------|--------|---------------|-------------|
| Android | `android-libs` | AAR archive | `android/app/libs/` |
| iOS | `ios-libs` | XCFramework | `ios/Frameworks/HiddifyCore.xcframework` |
| macOS | `macos-libs` | Dylib + Headers | `hiddify-core/bin/` |
| Windows | `windows-libs` | DLL + Headers | `hiddify-core/bin/` |
| Linux (amd64) | `linux-amd64-libs` | Shared Object | `hiddify-core/bin/` |
| Linux (arm64) | `linux-arm64-libs` | Shared Object | `hiddify-core/bin/` |

The download logic:

```bash
# Example: Windows
windows-libs:
	$(MKDIR) $(DESKTOP_OUT)
	curl -L $(CORE_URL)/$(CORE_NAME)-windows-amd64.tar.gz | tar xz -C $(DESKTOP_OUT)/
```

Where `CORE_URL` is dynamically constructed based on the channel (prod vs. draft) and version from `dependencies.properties`.

**Sources**: [Makefile:468-505]()

---

## Platform-Specific Dependencies

### Android Dependencies

#### Gradle Configuration

The Android build uses Gradle with the following key configuration:

| Setting | Value | Purpose |
|---------|-------|---------|
| Compile SDK | `36` | Target Android API level |
| NDK Version | `28.2.13676358` | Native development kit |
| Min SDK | (from flutter) | Minimum supported Android version |
| Target SDK | `36` | Target Android API level |
| Java Version | `17` | Source/target compatibility |
| Kotlin JVM Target | `17` | Kotlin compilation target |

**Sources**: [android/app/build.gradle:54-67]()

#### Gradle Dependencies

Core Android dependencies include:

```gradle
dependencies {
    implementation 'com.google.code.gson:gson:2.11.0'
    implementation 'androidx.core:core-ktx:1.16.0'
    implementation 'androidx.appcompat:appcompat:1.7.0'
    implementation 'androidx.lifecycle:lifecycle-livedata-ktx:2.8.7'
    implementation 'androidx.compose.ui:ui:1.7.8'
    implementation 'com.squareup.wire:wire-grpc-client:5.3.1'
    implementation 'io.grpc:grpc-okhttp:1.64.0'
    implementation 'io.grpc:grpc-protobuf-lite:1.64.0'
    implementation 'io.grpc:grpc-stub:1.64.0'
}
```

The Android app also uses the Wire and Protobuf Gradle plugins for gRPC code generation:

```gradle
plugins {
    id "com.google.protobuf" version "0.9.4"
    id "com.squareup.wire" version "5.3.1"
}
```

**Sources**: [android/app/build.gradle:1-155](), [android/build.gradle:1-20](), [android/settings.gradle:20-24]()

#### NDK and ABI Configuration

The build produces binaries for three Android ABIs:

```gradle
splits {
    abi {
        enable true
        reset()
        include "x86_64", "armeabi-v7a", "arm64-v8a"
        universalApk true
    }
}
```

This generates separate APKs for each architecture plus a universal APK containing all ABIs.

**Sources**: [android/app/build.gradle:82-91]()

### iOS Dependencies

#### CocoaPods Integration

iOS dependencies are managed through CocoaPods. The resolved dependency tree includes:

| Pod | Version | Purpose |
|-----|---------|---------|
| `GoogleMLKit/BarcodeScanning` | `7.0.0` | QR code scanning |
| `Sentry/HybridSDK` | `8.46.0` | Crash reporting |
| `sqlite3` | `3.49.2` | SQLite database |
| `mobile_scanner` | `6.0.2` | Camera-based scanning |

Additional Flutter plugin pods are automatically linked from `.symlinks/plugins/*/ios`.

**Sources**: [ios/Podfile.lock:1-278]()

#### HiddifyCore.xcframework

The native core for iOS is distributed as an XCFramework that supports both device and simulator architectures. It's placed at:

```
ios/Frameworks/HiddifyCore.xcframework
```

And linked in the Xcode project at [ios/Runner.xcodeproj/project.pbxproj:141]().

**Sources**: [ios/Runner.xcodeproj/project.pbxproj:37-47](), [Makefile:502-505]()

### macOS Dependencies

macOS uses a similar CocoaPods setup to iOS but includes additional desktop-specific plugins:

| Pod | Version | Purpose |
|-----|---------|---------|
| `window_manager` | `0.5.0` | Window positioning and state |
| `tray_manager` | `0.0.1` | System tray menu |
| `screen_retriever_macos` | `0.0.1` | Multi-monitor info |

**Sources**: [macos/Podfile.lock:1-167]()

### Windows Dependencies

Windows dependencies are managed through CMake plugin registration. The generated plugin list includes:

```cmake
list(APPEND FLUTTER_PLUGIN_LIST
  app_links
  dynamic_color
  flutter_timezone
  screen_retriever_windows
  sentry_flutter
  share_plus
  sqlite3_flutter_libs
  tray_manager
  url_launcher_windows
  vclibs
  window_manager
)
```

Each plugin is added as a subdirectory and linked to the binary target.

**Sources**: [windows/flutter/generated_plugins.cmake:5-17](), [windows/flutter/generated_plugin_registrant.cc:1-45]()

#### MSIX Packaging Configuration

Windows Store distribution uses MSIX packaging with the following configuration:

```yaml
# windows/packaging/msix/make_config.yaml
display_name: Hiddify
publisher_display_name: Hiddify
identity_name: Hiddify.HiddifyNext
msix_version: 4.0.4.0
capabilities: internetClient, internetClientServer, privateNetworkClientServer
protocol_activation: hiddify, v2ray, v2rayn, v2rayng, clash, clashmeta, sing-box
```

**Sources**: [windows/packaging/msix/make_config.yaml:1-21]()

### Linux Dependencies

#### System Dependencies

Linux builds require numerous system packages documented in `linux_deps.list`:

```makefile
LINUX_DEPS = $(shell grep -vE '^\s*#|^\s*$$' linux_deps.list)
```

This file includes packages for GTK, gRPC, protobuf, FUSE (for AppImage), and various build tools. The Makefile automatically installs them:

```bash
sudo apt-get install -y $(LINUX_DEPS)
```

**Sources**: [Makefile:178-234]()

#### Plugin Registration

Linux plugins are registered via CMake similar to Windows:

```cmake
list(APPEND FLUTTER_PLUGIN_LIST
  dynamic_color
  flutter_timezone
  gtk
  screen_retriever_linux
  sentry_flutter
  sqlite3_flutter_libs
  tray_manager
  url_launcher_linux
  window_manager
)
```

**Sources**: [linux/flutter/generated_plugins.cmake:5-15](), [linux/flutter/generated_plugin_registrant.cc:1-48]()

---

## Build Tooling

### Makefile Structure

The Makefile serves as the primary build orchestration tool, providing over 80 targets organized into logical groups:

```mermaid
graph TB
    subgraph "Common Targets"
        Get["get<br/>flutter pub get"]
        Gen["gen<br/>Code generation"]
        Translate["translate<br/>i18n generation"]
    end
    
    subgraph "Prepare Targets"
        CommonPrepare["common-prepare<br/>get + gen + translate"]
        AndroidPrepare["android-prepare<br/>common + android-libs"]
        IOSPrepare["ios-prepare<br/>common + ios-libs + pod install"]
        WindowsPrepare["windows-prepare<br/>common + windows-libs"]
        MacOSPrepare["macos-prepare<br/>common + macos-libs"]
        LinuxPrepare["linux-prepare<br/>common + linux-libs"]
    end
    
    subgraph "Release Targets"
        AndroidRelease["android-release<br/>fastforge APK + AAB"]
        IOSRelease["ios-release<br/>fastforge IPA"]
        WindowsRelease["windows-release<br/>fastforge EXE + MSIX + ZIP"]
        MacOSRelease["macos-release<br/>fastforge DMG + PKG"]
        LinuxRelease["linux-release<br/>fastforge DEB + AppImage"]
    end
    
    subgraph "Install Deps Targets"
        AndroidInstall["android-install-deps<br/>fastforge activation"]
        IOSInstall["ios-install-deps<br/>brew + npm + gems"]
        WindowsInstall["windows-install-deps<br/>fastforge activation"]
        MacOSInstall["macos-install-deps<br/>brew + npm"]
        LinuxInstall["linux-install-deps<br/>apt + Flutter SDK clone"]
    end
    
    Get --> CommonPrepare
    Gen --> CommonPrepare
    Translate --> CommonPrepare
    
    CommonPrepare --> AndroidPrepare
    CommonPrepare --> IOSPrepare
    CommonPrepare --> WindowsPrepare
    CommonPrepare --> MacOSPrepare
    CommonPrepare --> LinuxPrepare
    
    AndroidPrepare --> AndroidRelease
    IOSPrepare --> IOSRelease
    WindowsPrepare --> WindowsRelease
    MacOSPrepare --> MacOSRelease
    LinuxPrepare --> LinuxRelease
```

**Sources**: [Makefile:1-543]()

### Fastforge Package Manager

The project migrated from `flutter_distributor` to `fastforge` for release builds. Fastforge provides a unified packaging interface:

```bash
# Install fastforge
dart pub global activate fastforge

# Example: Android APK build
fastforge package \
  --platform android \
  --targets apk \
  --skip-clean \
  --build-target=lib/main.dart \
  --build-target-platform=android-arm,android-arm64,android-x64 \
  --build-dart-define=sentry_dsn=$SENTRY_DSN
```

Key features:
- **Multi-target builds**: Single command can produce APK, AAB, EXE, MSIX, etc.
- **Dart define injection**: Pass build-time configuration like `sentry_dsn`
- **Platform-specific configs**: Each platform has dedicated config YAML files

**Sources**: [Makefile:268-285](), [Makefile:287-325]()

### Platform Install Dependencies

Each platform provides an `*-install-deps` target that sets up the required toolchain:

#### Linux Installation

The Linux installation target is the most comprehensive, as it must set up the entire Flutter SDK:

```bash
make linux-install-deps
```

This target:
1. Installs system packages from `linux_deps.list`
2. Loads the FUSE kernel module (required for AppImage)
3. Downloads `appimagetool` for AppImage packaging
4. Clones the Flutter SDK from GitHub (stable branch)
5. Checks out the specific version from `pubspec.yaml` using `linux-flutter-sync`
6. Activates `fastforge` and `protoc_plugin` globally
7. Adds Flutter and Pub cache to PATH in `.bashrc`

**Sources**: [Makefile:187-234]()

#### macOS/iOS Installation

```bash
make macos-install-deps
make ios-install-deps
```

These targets install:
- Homebrew packages: `create-dmg`, `tree`
- Node packages: `appdmg` (for DMG creation)
- Ruby gems: `cocoapods` (via RVM with OpenSSL 1.1)
- Global Dart packages: `fastforge`

**Sources**: [Makefile:145-171]()

#### Android Installation

```bash
make android-install-deps
```

Minimal setup:
- Activates `fastforge` globally

Android SDK and NDK are expected to be pre-installed (handled by CI or developer environment).

**Sources**: [Makefile:173-176]()

### Docker-Based Linux Builds

For developers without a Linux environment, a Docker-based build system is provided:

```bash
make linux-docker-release
```

This target:
1. Creates Docker volumes for Flutter SDK and Pub cache persistence
2. Builds a Docker image with all dependencies
3. Mounts the project directory into the container
4. Runs the full build pipeline inside the container
5. Copies artifacts to `dist_docker/` on the host
6. Fixes ownership of output files

The Docker build ensures reproducible builds and eliminates "works on my machine" issues.

**Sources**: [Makefile:440-460](), [Dockerfile (not shown but referenced)]()

---

## Summary Tables

### Dependency Categories

| Category | Key Packages | Count |
|----------|--------------|-------|
| State Management | `hooks_riverpod`, `riverpod_annotation`, `flutter_hooks` | 3 |
| Data Persistence | `drift`, `shared_preferences`, `sqlite3_flutter_libs` | 3 |
| Networking | `dio`, `grpc`, `cupertino_http` | 5+ |
| UI Components | `flutter_animate`, `gap`, `flutter_svg` | 10+ |
| Native Integration | `ffi`, `window_manager`, `tray_manager` | 5+ |
| Platform Utilities | `package_info_plus`, `path_provider`, `url_launcher` | 10+ |
| Code Generation | `freezed`, `json_annotation`, `dart_mappable` | 3+ |
| **Total Direct** | | **60+** |

### Code Generators

| Tool | Input | Output | Command |
|------|-------|--------|---------|
| `freezed` | `@freezed` annotations | `*.freezed.dart` | `build_runner` |
| `riverpod_generator` | `@riverpod` annotations | `*.g.dart` providers | `build_runner` |
| `drift_dev` | `*.drift` schemas | `*.g.dart` DAOs | `build_runner` |
| `json_serializable` | `@JsonSerializable()` | `*.g.dart` serializers | `build_runner` |
| `ffigen` | `desktop.h` | `hiddify_core_generated_bindings.dart` | Direct invocation |
| `slang` | `i18n/*.i18n.yaml` | `translations.g.dart` | `dart run slang` |
| `flutter_gen` | `assets/**` | `gen/assets.gen.dart` | Automatic |
| `protoc` | `*.proto` | `*.pb.dart`, `*.pbgrpc.dart` | `make generate_dart_protoc` |

### Platform-Specific Tools

| Platform | Package Manager | Binary Format | Key Tools |
|----------|----------------|---------------|-----------|
| Android | Gradle | AAR, APK, AAB | `gradle`, `protoc`, `wire` |
| iOS | CocoaPods | XCFramework, IPA | `pod`, `xcodebuild`, `fastforge` |
| macOS | CocoaPods | Dylib, DMG, PKG | `pod`, `create-dmg`, `fastforge` |
| Windows | CMake/Flutter | DLL, EXE, MSIX, ZIP | `fastforge`, `signtool` |
| Linux | System Packages | SO, DEB, AppImage | `apt`, `appimagetool`, `fastforge` |

---

This page covered the complete dependency and tooling infrastructure for Hiddify, from SDK requirements through code generation to platform-specific build tools. For information on how these tools are orchestrated in CI/CD, see [CI/CD Pipeline](#3.2).

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/change_version.sh](.github/change_version.sh)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/winget.yml](.github/workflows/winget.yml)
- [.vscode/extensions.json](.vscode/extensions.json)
- [HISTORY.md](HISTORY.md)
- [Makefile](Makefile)
- [dependencies.properties](dependencies.properties)
- [ios/Runner.xcodeproj/project.pbxproj](ios/Runner.xcodeproj/project.pbxproj)
- [pubspec.yaml](pubspec.yaml)
- [scripts/package_windows.ps1](scripts/package_windows.ps1)
- [windows/packaging/msix/make_config.yaml](windows/packaging/msix/make_config.yaml)

</details>



This document provides a technical overview of the Continuous Integration and Continuous Deployment (CI/CD) pipeline used by the Hiddify app. It covers the automated workflows that build, test, and release the application across multiple platforms.

## Purpose and Scope

The CI/CD pipeline automates the build and release processes for Hiddify across Android, Windows, macOS, and Linux platforms. The pipeline handles both development and production releases, ensuring consistent builds and reducing manual steps.

For information about platform-specific build configurations, see [Platform-Specific Builds](#3.2).

## Pipeline Overview

The Hiddify CI/CD pipeline is implemented using GitHub Actions workflows that handle different aspects of the build and release process.

```mermaid
flowchart TD
    A["Code Repository"] --> B{"Event Type"}
    B -->|"Pull Request"| C["CI Workflow"]
    B -->|"Push to main/dev"| C
    B -->|"Tag Push (v*.*.* format)"| D["Release Workflow"]
    
    C --> E["Build & Test"]
    C -->|"Only on push to branches"| F["Upload Artifacts"]
    
    D --> G["Build All Platforms"]
    D --> H["Create GitHub Release"]
    D --> I["Upload Release Artifacts"]
    
    H --> J["Release Created"]
    J --> K["WinGet Publication"]
    J --> L["Microsoft Store Integration"]
    
    subgraph "Platforms"
        I --> M["Android (APK/AAB)"]
        I --> N["Windows (EXE/MSIX)"]
        I --> O["macOS (DMG/PKG)"]
        I --> P["Linux (AppImage/DEB/RPM)"]
    end
```

Sources: [.github/workflows/ci.yml](), [.github/workflows/release.yml](), [.github/workflows/winget.yml](), [.github/workflows/add_signed_microsft.yml]()

## CI Workflow

The Continuous Integration workflow is triggered on pull requests and pushes to specific branches (excluding documentation-only changes).

### Trigger Conditions

```mermaid
flowchart TD
    A["GitHub Event"] --> B{"Event Type"}
    B -->|"Pull Request"| C{"Path Check"}
    B -->|"Push to main/dev/android-fix-action-bug"| D{"Path Check"}
    
    C -->|"Not *.md/docs"| E["Run CI Workflow"]
    C -->|"Only *.md/docs"| F["Skip CI Workflow"]
    
    D -->|"Not *.md/docs"| E
    D -->|"Only *.md/docs"| F
    
    E --> G["Call build.yml Workflow"]
    G --> H{"Is Push Event?"}
    H -->|"Yes"| I["Upload Artifacts"]
    H -->|"No"| J["Skip Artifact Upload"]
```

The CI workflow utilizes concurrency groups to ensure only one workflow runs at a time for a specific PR or branch, automatically canceling redundant in-progress runs.

Sources: [.github/workflows/ci.yml:3-18](), [.github/workflows/ci.yml:20-22]()

### CI Run Configuration

The CI workflow calls a reusable workflow (`build.yml`) with specific parameters:

```
- Uses: ./.github/workflows/build.yml
- Permissions: write-all
- upload-artifact: true only if event is push
```

Sources: [.github/workflows/ci.yml:24-32]()

## Release Workflow

The release workflow manages the build and publication of new Hiddify versions.

### Tag-Based Triggers

```mermaid
flowchart TD
    A["Git Tag Push"] --> B{"Tag Format"}
    B -->|"v[0-9]+.[0-9]+.[0-9]+"| C["Release Workflow"]
    B -->|"v[0-9]+.[0-9]+.[0-9]+.*"| C
    
    C --> D["Determine Channel"]
    D -->|"Ends with .dev"| E["Development Channel"]
    D -->|"Standard version"| F["Production Channel"]
    
    C --> G["Call build.yml Workflow"]
    G --> H["Create GitHub Release"]
    H --> I["Upload All Platform Artifacts"]
```

Sources: [.github/workflows/release.yml:2-6](), [.github/workflows/release.yml:13-20]()

### Channel Determination Logic

The release workflow uses conditional expressions to determine whether a release should target the development or production channel:

```
channel: "${{ github.ref_type == 'tag' && endsWith(github.ref_name, 'dev') && 'dev' || github.ref_type != 'tag' && 'dev' || 'prod' }}"
```

This logic directs releases to:
- `dev` channel if the tag ends with 'dev'
- `prod` channel for standard version tags

Sources: [.github/workflows/release.yml:20]()

## Release Artifacts

Release artifacts are automatically built for multiple platforms and uploaded to GitHub Releases.

### Platform-Specific Artifacts

```mermaid
flowchart LR
    A["GitHub Release"] --- B["Artifact Repository"]
    
    B --- C["Android Packages"]
    C --- C1["Universal APK"]
    C --- C2["ARMv8 APK"]
    C --- C3["ARMv7 APK"]
    C --- C4["x86_64 APK"]
    
    B --- D["Windows Packages"]
    D --- D1["MSIX Setup"]
    D --- D2["EXE Setup"]
    D --- D3["Portable ZIP"]
    
    B --- E["macOS Packages"]
    E --- E1["DMG Package"]
    E --- E2["PKG Installer"]
    
    B --- F["Linux Packages"]
    F --- F1["AppImage"]
    F --- F2["DEB Package"]
    F --- F3["RPM Package"]
```

When a release is created, a standardized release message template is used that displays all available download links with platform-appropriate badges.

Sources: [.github/release_message.md:7-54]()

## Additional Release Workflows

After a GitHub release is published, additional workflows automate distribution to platform-specific package managers.

### WinGet Publication

The WinGet workflow automatically publishes releases to the Windows Package Manager:

```mermaid
sequenceDiagram
    participant GH as "GitHub Release"
    participant WG as "WinGet Workflow"
    participant MS as "WinGet Repository"
    
    GH->>WG: "Release Published" Event
    WG->>WG: Determine identifier based on tag
    Note over WG: Dev tags use "Hiddify.Next.Beta"
    Note over WG: Prod tags use "Hiddify.Next"
    WG->>MS: Submit package manifest update
    MS->>GH: WinGet PR created
```

Sources: [.github/workflows/winget.yml:1-18]()

### Microsoft Store Integration

A specialized workflow uploads signed MSIX packages from the Microsoft Store to GitHub releases:

```mermaid
sequenceDiagram
    participant GH as "GitHub Release"
    participant MS as "Microsoft Store"
    participant WF as "Upload MSIX Workflow"
    
    Note over WF: Runs on release or every 6 hours
    GH->>WF: "Release Published" Event
    WF->>MS: Fetch signed MSIX package
    WF->>GH: Upload package to release
```

Sources: [.github/workflows/add_signed_microsft.yml:1-25]()

## Version Management

Hiddify follows a semantic versioning scheme with additional identifiers for development releases.

### Versioning Strategy

```mermaid
flowchart TD
    A["Version Format"] --> B["v{major}.{minor}.{patch}[.dev]"]
    
    B --> C{"Release Type"}
    C -->|"Stable Release"| D["v0.13.6"]
    C -->|"Development Release"| E["v0.16.0.dev"]
    
    F["CHANGELOG.md"] --> G["Release History"]
    G --> H["New Features"]
    G --> I["Bug Fixes"]
    G --> J["Release Links"]
```

The CHANGELOG.md file maintains detailed documentation of changes in each release, organized by version and categorized by feature additions and bug fixes.

Sources: [CHANGELOG.md:1-297]()

## Conclusion

The Hiddify CI/CD pipeline provides a comprehensive automation system for building, testing, and releasing the application across multiple platforms. Through GitHub Actions workflows, it ensures consistent build quality and streamlines the release process, supporting both development and production releases with appropriate channels and artifacts.

The pipeline's modular design allows for:
- Automated testing of pull requests
- Consistent build environments across platforms
- Streamlined release processes with minimal manual intervention
- Integration with platform-specific distribution channels

This automation is critical for maintaining the cross-platform nature of the Hiddify application while ensuring high-quality releases.

---

# Page: Platform-Specific Builds

# Platform-Specific Builds

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/change_version.sh](.github/change_version.sh)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [HISTORY.md](HISTORY.md)
- [Makefile](Makefile)
- [android/app/build.gradle](android/app/build.gradle)
- [android/build.gradle](android/build.gradle)
- [android/gradle.properties](android/gradle.properties)
- [android/gradle/wrapper/gradle-wrapper.properties](android/gradle/wrapper/gradle-wrapper.properties)
- [android/settings.gradle](android/settings.gradle)
- [dependencies.properties](dependencies.properties)
- [ios/Runner.xcodeproj/project.pbxproj](ios/Runner.xcodeproj/project.pbxproj)
- [lib/core/localization/translations.dart](lib/core/localization/translations.dart)
- [lib/features/common/qr_code_scanner_screen.dart](lib/features/common/qr_code_scanner_screen.dart)
- [lib/features/route_rules/widget/setting_detail_chips.dart](lib/features/route_rules/widget/setting_detail_chips.dart)
- [pubspec.yaml](pubspec.yaml)
- [scripts/package_windows.ps1](scripts/package_windows.ps1)
- [windows/packaging/msix/make_config.yaml](windows/packaging/msix/make_config.yaml)

</details>



This page documents the build configurations and processes for each platform supported by Hiddify. It covers how the application is built for Android, iOS, Windows, macOS, and Linux, including the specific packaging formats, dependencies, and configuration requirements for each platform.

For information about the CI/CD pipeline that automates these builds, see [CI/CD Pipeline](#3.1).

## Build System Architecture

Hiddify uses a multi-stage build system that generates native packages for six platforms from a single Flutter codebase. The build process is orchestrated through:

1. **Makefile targets** - Platform-specific preparation and build commands
2. **fastforge** - Flutter distribution packaging tool for release builds
3. **GitHub Actions** - CI/CD automation with build matrix strategy
4. **Platform-specific tools** - Native packaging tools (Inno Setup, create-dmg, appimagetool, etc.)

### Build Process Flow

```mermaid
flowchart TD
    A["make <platform>-prepare"] --> B["common-prepare"]
    B --> C["get"]
    B --> D["gen"]
    B --> E["translate"]
    A --> F["<platform>-libs"]
    
    C --> G["flutter pub get"]
    D --> H["dart run build_runner build"]
    E --> I["dart run slang"]
    F --> J["curl hiddify-core binaries"]
    
    G & H & I & J --> K["make <platform>-release"]
    
    K --> L["fastforge package"]
    L --> M["Platform-specific packaging"]
    
    M --> N1["android: APK/AAB"]
    M --> N2["ios: IPA"]
    M --> N3["windows: EXE/MSIX/ZIP"]
    M --> N4["macos: DMG/PKG"]
    M --> N5["linux: DEB/AppImage"]
    
    N1 & N2 & N3 & N4 & N5 --> O["dist/ output directory"]
```

Sources: [Makefile:69-108](), [Makefile:268-407](), [.github/workflows/build.yml:35-110]()

## Core Libraries Integration

Hiddify depends on the `hiddify-core` native library (Go-based sing-box engine) which is downloaded during the build preparation phase. The core version is specified in `dependencies.properties` and determines which release assets are fetched.

### Core Library Download Process

```mermaid
flowchart TD
    A["dependencies.properties"] --> B["core.version=4.0.4"]
    B --> C["Makefile CORE_URL"]
    
    C --> D{CHANNEL}
    D -->|prod| E["github.com/hiddify/hiddify-next-core/releases/download/v4.0.4"]
    D -->|dev| F["github.com/hiddify/hiddify-next-core/releases/download/draft"]
    
    E & F --> G1["android-libs target"]
    E & F --> G2["ios-libs target"]
    E & F --> G3["windows-libs target"]
    E & F --> G4["macos-libs target"]
    E & F --> G5["linux-amd64-libs target"]
    
    G1 --> H1["android/app/libs/\nhiddify-lib-android.tar.gz"]
    G2 --> H2["ios/Frameworks/\nHiddifyCore.xcframework"]
    G3 --> H3["hiddify-core/bin/\nhiddify-lib-windows-amd64.tar.gz"]
    G4 --> H4["hiddify-core/bin/\nhiddify-lib-macos.tar.gz"]
    G5 --> H5["hiddify-core/bin/\nhiddify-lib-linux-amd64.tar.gz"]
```

Sources: [dependencies.properties:1](), [Makefile:42-56](), [Makefile:468-506]()

## Common Build Preparation

All platform builds execute the `common-prepare` target which runs three sequential steps:

### common-prepare Target Breakdown

| Step | Command | Purpose | Output |
|------|---------|---------|--------|
| **get** | `flutter pub get` | Downloads dependencies from pubspec.yaml | `.dart_tool/package_config.json` |
| **gen** | `dart run build_runner build --delete-conflicting-outputs` | Generates code from annotations (@riverpod, @freezed, drift tables) | Generated `.g.dart` files |
| **translate** | `dart run slang` | Compiles i18n JSON files to Dart classes | `lib/gen/translations.g.dart` |

After `common-prepare`, each platform executes its specific `-libs` target to download the appropriate `hiddify-core` binaries for that architecture.

Sources: [Makefile:69-77](), [Makefile:88-108]()

## Platform-Specific Builds

### Android Build Process

Android produces two artifact types: APK for sideloading and AAB for Google Play distribution.

#### Android Build Configuration

| Configuration | Value | Location |
|---------------|-------|----------|
| Application ID | `app.hiddify.com` | [android/app/build.gradle:74]() |
| Namespace | `com.hiddify.hiddify` | [android/app/build.gradle:55]() |
| compileSdkVersion | 36 | [android/app/build.gradle:57]() |
| targetSdkVersion | 36 | [android/app/build.gradle:76]() |
| NDK Version | r28c (28.2.13676358) | [android/app/build.gradle:58](), [.github/workflows/build.yml:19]() |
| Supported ABIs | `x86_64`, `armeabi-v7a`, `arm64-v8a` | [android/app/build.gradle:87]() |
| Java Version | 17 | [android/app/build.gradle:61-62]() |
| Kotlin Target | JVM 17 | [android/app/build.gradle:65-67]() |

#### Android Build Targets and Implementation

```mermaid
flowchart TD
    A["make android-apk-prepare"] --> B["android-prepare"]
    B --> C["common-prepare"]
    B --> D["android-libs"]
    
    D --> E["curl hiddify-lib-android.tar.gz"]
    E --> F["android/app/libs/"]
    
    C --> G["make android-apk-release"]
    F --> G
    
    G --> H["fastforge package"]
    H --> I["--platform android"]
    H --> J["--targets apk"]
    H --> K["--build-target-platform android-arm,android-arm64,android-x64"]
    
    I & J & K --> L["flutter build apk"]
    
    L --> M1["build/app/outputs/flutter-apk/app-arm64-v8a-release.apk"]
    L --> M2["build/app/outputs/flutter-apk/app-armeabi-v7a-release.apk"]
    L --> M3["build/app/outputs/flutter-apk/app-x86_64-release.apk"]
    L --> M4["build/app/outputs/flutter-apk/app-release.apk"]
    
    M1 --> N["Copy to out/Hiddify-Android-arm64.apk"]
    M2 --> O["Copy to out/Hiddify-Android-arm7.apk"]
    M3 --> P["Copy to out/Hiddify-Android-x86_64.apk"]
    M4 --> Q["Copy to out/Hiddify-Android-universal.apk"]
```

#### Android Signing Configuration

Signing is configured via `android/key.properties` (created from GitHub Secrets in CI):

```
storeFile=android/key.jks
storePassword=<ANDROID_SIGNING_STORE_PASSWORD>
keyPassword=<ANDROID_SIGNING_KEY_PASSWORD>
keyAlias=<ANDROID_SIGNING_KEY_ALIAS>
```

The signing configuration is applied in [android/app/build.gradle:93-102]().

Sources: [android/app/build.gradle:54-124](), [Makefile:108-110](), [Makefile:266-276](), [.github/workflows/build.yml:67-73](), [.github/workflows/build.yml:213-220]()

### iOS Build Process

iOS builds produce IPA files signed with Apple Developer certificates for TestFlight and App Store distribution. The build requires CocoaPods for dependency management and integrates the `HiddifyCore.xcframework`.

#### iOS Build Configuration

| Configuration | Value | Location |
|---------------|-------|----------|
| Bundle ID (Main App) | `app.hiddify.com` | [ios/Runner.xcodeproj/project.pbxproj:74]() |
| Bundle ID (Extension) | `app.hiddify.com.SingBoxPacketTunnel` | [ios/Runner.xcodeproj/project.pbxproj:55]() |
| Deployment Target | iOS 15.0 | Xcode project settings |
| App Groups | `group.app.hiddify.com` | Entitlements |
| Network Extension | PacketTunnelProvider | [ios/HiddifyPacketTunnel/PacketTunnelProvider.swift]() |

#### iOS Build Targets and Dependencies

```mermaid
flowchart TD
    A["make ios-prepare"] --> B["common-prepare"]
    A --> C["ios-libs"]
    
    C --> D["curl hiddify-lib-ios.tar.gz"]
    D --> E["ios/Frameworks/HiddifyCore.xcframework"]
    
    B --> F["cd ios; pod install"]
    E --> F
    
    F --> G["make ios-release"]
    
    G --> H["fastforge package"]
    H --> I["--platform ios"]
    H --> J["--targets ipa"]
    H --> K["--build-export-options-plist ios/exportOptions.plist"]
    
    I & J & K --> L["xcodebuild archive"]
    
    L --> M["Runner.app"]
    L --> N["HiddifyPacketTunnel.appex"]
    
    M & N --> O["xcodebuild -exportArchive"]
    O --> P["dist/Hiddify-iOS.ipa"]
    
    P --> Q["Upload to TestFlight"]
```

#### iOS Code Signing

iOS code signing requires multiple provisioning profiles and certificates:

1. **Development/Distribution Certificates**: Imported from `APPLE_CERTIFICATE_P12` secret
2. **Provisioning Profiles**: Extracted from `APPLE_MOBILE_PROVISIONING_PROFILES_TARGZ_BASE64`
3. **App Store Connect API**: Used for TestFlight upload (`APPSTORE_API_KEY_ID`, `APPSTORE_API_PRIVATE_KEY`)

The signing process is handled by [.github/workflows/build.yml:115-133]() for CI builds.

Sources: [ios/Runner.xcodeproj/project.pbxproj:1-166](), [Makefile:91-92](), [Makefile:502-505](), [Makefile:465-466](), [.github/workflows/build.yml:105-109](), [.github/workflows/build.yml:477-522]()

### Windows Build Process

Windows builds produce three artifact types: EXE installer, MSIX package, and portable ZIP archive.

#### Windows Build Configuration

| Configuration | Value | Location |
|---------------|-------|----------|
| Display Name | Hiddify | [windows/packaging/msix/make_config.yaml:1]() |
| Publisher Display Name | Hiddify | [windows/packaging/msix/make_config.yaml:2]() |
| Identity Name | Hiddify.HiddifyNext | [windows/packaging/msix/make_config.yaml:3]() |
| MSIX Version | 4.0.4.0 | [windows/packaging/msix/make_config.yaml:4]() |
| Capabilities | `internetClient`, `internetClientServer`, `privateNetworkClientServer` | [windows/packaging/msix/make_config.yaml:6]() |
| Protocol Activation | `hiddify`, `v2ray`, `v2rayn`, `clash`, `sing-box` | [windows/packaging/msix/make_config.yaml:8]() |
| Execution Alias | `hiddify` | [windows/packaging/msix/make_config.yaml:9]() |
| Certificate Path | `windows\sign.pfx` | [windows/packaging/msix/make_config.yaml:10]() |

#### Windows Build Targets and Implementation

```mermaid
flowchart TD
    A["make windows-prepare"] --> B["common-prepare"]
    A --> C["windows-libs"]
    
    C --> D["curl hiddify-lib-windows-amd64.tar.gz"]
    D --> E["hiddify-core/bin/"]
    
    B --> F["make windows-release"]
    E --> F
    
    F --> G1["windows-zip-release"]
    F --> G2["windows-exe-release"]
    F --> G3["windows-msix-release"]
    
    G1 --> H1["fastforge package --targets zip"]
    G2 --> H2["fastforge package --targets exe"]
    G3 --> H3["fastforge package --targets msix"]
    
    H1 --> I1["Portable ZIP\nbuild-dart-define portable=true"]
    H2 --> I2["Inno Setup Installer"]
    H3 --> I3["MSIX Package"]
    
    I1 & I2 & I3 --> J["Code Signing with signtool"]
    
    J --> K1["dist/Hiddify-Windows-Portable-x64.zip"]
    J --> K2["dist/Hiddify-Windows-Setup-x64.exe"]
    J --> K3["dist/Hiddify-Windows-x64.msix"]
```

#### Windows Code Signing

Windows artifacts are signed using `signtool` after build completion. The signing process uses:

- **Certificate**: Base64-encoded PFX file (`WINDOWS_SIGNING_KEY` secret)
- **Password**: Certificate password (`WINDOWS_SIGNING_PASSWORD` secret)
- **SHA1 Thumbprint**: Certificate SHA1 (`WINDOWS_SIGNING_SHA1` secret)
- **Timestamp Server**: `http://timestamp.digicert.com`

The signing action is defined in [.github/workflows/build.yml:250-260]() and uses the `hiddify/signtool-code-sign-sha256` GitHub Action.

#### Windows Portable Mode

The portable ZIP build includes a special `portable=true` build define ([Makefile:296]()) which modifies the application to store data in a `hiddify_portable_data` directory alongside the executable rather than in user AppData.

Sources: [windows/packaging/msix/make_config.yaml:1-21](), [Makefile:89](), [Makefile:287-325](), [.github/workflows/build.yml:75-78](), [.github/workflows/build.yml:222-226](), [.github/workflows/build.yml:250-260](), [.github/workflows/build.yml:262-281]()

### macOS Build Process

macOS builds produce DMG disk images and PKG installers. The build creates universal binaries supporting both Intel (x86_64) and Apple Silicon (arm64) architectures.

#### macOS Build Configuration

| Configuration | Value | Notes |
|---------------|-------|-------|
| Architecture | universal | Combines x86_64 and arm64 |
| Deployment Target | macOS 10.15+ | Minimum supported version |
| Code Signing | Apple Developer Certificate | Required for distribution |
| Notarization | Required | For Gatekeeper approval |

#### macOS Build Targets and Implementation

```mermaid
flowchart TD
    A["make macos-prepare"] --> B["common-prepare"]
    A --> C["macos-libs"]
    
    C --> D["curl hiddify-lib-macos.tar.gz"]
    D --> E["hiddify-core/bin/"]
    
    B --> F["make macos-release"]
    E --> F
    
    F --> G["fastforge package"]
    G --> H["--platform macos"]
    G --> I["--targets dmg,pkg"]
    G --> J["--skip-clean"]
    
    H & I & J --> K["flutter build macos"]
    K --> L["Build/Products/Release/hiddify.app"]
    
    L --> M1["create-dmg"]
    L --> M2["productbuild"]
    
    M1 --> N1["dist/Hiddify-MacOS.dmg"]
    M2 --> N2["dist/Hiddify-MacOS-Installer.pkg"]
    
    N1 & N2 --> O["Code Sign and Notarize"]
```

#### macOS Code Signing and Notarization

macOS requires both code signing and notarization for distribution outside the App Store:

1. **Developer ID Application Certificate**: Signs the app bundle
2. **Developer ID Installer Certificate**: Signs the PKG installer
3. **Notarization**: Submits to Apple for malware scanning

The certificates are imported in [.github/workflows/build.yml:115-120]() from `APPLE_CERTIFICATE_P12` secret.

Sources: [Makefile:94](), [Makefile:498-500](), [Makefile:462-463](), [.github/workflows/build.yml:100-103]()

### Linux Build Process

Linux builds produce DEB packages for Debian/Ubuntu and AppImage portable executables. The build currently targets x86_64 (amd64) architecture.

#### Linux Build Configuration

| Configuration | Value | Location |
|---------------|-------|----------|
| Architecture | amd64 | x86_64 Linux systems |
| Build OS | ubuntu-22.04 | GitHub Actions runner |
| GTK Version | 3.0 | UI toolkit |
| System Tray | Supported | Via `tray_manager` plugin |

#### Linux Build Targets and Implementation

```mermaid
flowchart TD
    A["make linux-amd64-prepare"] --> B["common-prepare"]
    A --> C["linux-amd64-libs"]
    
    C --> D["curl hiddify-lib-linux-amd64.tar.gz"]
    D --> E["hiddify-core/bin/"]
    
    B --> F["make linux-amd64-release"]
    E --> F
    
    F --> G1["linux-deb-release"]
    F --> G2["linux-appimage-release"]
    
    G1 --> H1["fastforge package --targets deb"]
    H1 --> I1["flutter build linux"]
    I1 --> J1["dpkg-deb"]
    J1 --> K1["dist/Hiddify-Debian-x64.deb"]
    
    G2 --> H2["fastforge package --targets appimage"]
    H2 --> I2["flutter build linux"]
    I2 --> J2["AppImage --appimage-extract"]
    J2 --> K2["Custom AppRun injection"]
    K2 --> L2["appimagetool rebuild"]
    L2 --> M2["tar -czf AppImage + .home dir"]
    M2 --> N2["dist/Hiddify-Linux-x64-AppImage.tar"]
```

#### Linux AppImage Portable Package

The AppImage build includes special post-processing steps ([Makefile:373-407]()) to create a portable package:

1. **Extract AppImage**: Unpack the generated AppImage using `--appimage-extract`
2. **Replace AppRun**: Inject custom `AppRun` script from [linux/packaging/appimage/AppRun]()
3. **Add Desktop Entry Metadata**: Insert `StartupWMClass=app.hiddify.com` for proper window grouping
4. **Rebuild AppImage**: Repackage using `appimagetool --no-appstream`
5. **Create Portable Structure**: Bundle AppImage with `Hiddify.AppImage.home` directory for portable data storage
6. **Compress**: Create `.tar.gz` archive of the portable package

#### Linux Dependencies Installation

The `linux-install-deps` target ([Makefile:187-234]()) automates the setup of a Linux build environment:

- Installs system packages from `linux_deps.list`
- Loads the `fuse` kernel module for AppImage support
- Downloads and installs `appimagetool`
- Clones Flutter SDK from GitHub (stable channel)
- Syncs Flutter version with `pubspec.yaml` specification
- Activates `fastforge` and `protoc_plugin` via `dart pub global`

Sources: [Makefile:98-106](), [Makefile:327-342](), [Makefile:373-407](), [Makefile:187-234](), [.github/workflows/build.yml:80-83]()

## Version Management

Version management is centralized in `pubspec.yaml` and propagated to platform-specific configuration files via the `.github/change_version.sh` script.

### Version Schema and Calculation

The version follows the format: `MAJOR.MINOR.PATCH+BUILD_NUMBER`

| Component | Example | Calculation | Used By |
|-----------|---------|-------------|---------|
| Semantic Version | 4.0.4 | Manual semver | All platforms |
| Build Number | 40004 | `MAJOR*10000 + MINOR*100 + PATCH` | Android versionCode, iOS CFBundleVersion |
| MSIX Version | 4.0.4.0 | `MAJOR.MINOR.PATCH.0` | Windows MSIX package |

### Version Update Process

```mermaid
flowchart TD
    A["bash change_version.sh"] --> B["Read current version from pubspec.yaml"]
    B --> C["Prompt for new version"]
    C --> D["Validate semver format"]
    
    D --> E["Calculate BUILD_NUMBER"]
    E --> F1["Update pubspec.yaml\nversion: 4.0.4+40004"]
    E --> F2["Update windows/packaging/msix/make_config.yaml\nmsix_version: 4.0.4.0"]
    E --> F3["Update ios/Runner.xcodeproj/project.pbxproj\nMARKETING_VERSION and CURRENT_PROJECT_VERSION"]
    
    F1 & F2 & F3 --> G["git add files"]
    G --> H["git commit -m 'release: version vX.Y.Z'"]
    H --> I["git push"]
    I --> J["git tag vX.Y.Z"]
    J --> K["git push --tags"]
    
    K --> L["GitHub Actions detects tag"]
    L --> M["Trigger release build workflow"]
```

### Version Locations

| File | Field | Format | Example |
|------|-------|--------|---------|
| `pubspec.yaml` | `version` | `X.Y.Z+NNNNN` | `4.0.4+40004` |
| `windows/packaging/msix/make_config.yaml` | `msix_version` | `X.Y.Z.0` | `4.0.4.0` |
| `ios/Runner.xcodeproj/project.pbxproj` | `MARKETING_VERSION` | `X.Y.Z` | `4.0.4` |
| `ios/Runner.xcodeproj/project.pbxproj` | `CURRENT_PROJECT_VERSION` | Build number | `40004` |
| `android/app/build.gradle` | `versionCode` | Auto from local.properties | `40004` |
| `android/app/build.gradle` | `versionName` | Auto from local.properties | `4.0.4` |

Sources: [pubspec.yaml:4](), [.github/change_version.sh:1-39](), [windows/packaging/msix/make_config.yaml:4](), [android/app/build.gradle:50-52]()

## CI/CD Build Matrix

The GitHub Actions workflow uses a matrix strategy to build all platforms in parallel. The workflow is triggered by the `workflow_call` event with configurable inputs.

### Build Matrix Configuration

```mermaid
flowchart TD
    A["workflow_call trigger"] --> B["Test job\nubuntu-latest"]
    B --> C["Build job matrix"]
    
    C --> D1["android-apk\nubuntu-latest"]
    C --> D2["android-aab\nubuntu-latest"]
    C --> D3["windows\nwindows-latest"]
    C --> D4["linux-amd64\nubuntu-22.04"]
    C --> D5["macos\nmacos-15"]
    C --> D6["ios\nmacos-15"]
    
    D1 --> E1["targets: apk"]
    D2 --> E2["targets: aab"]
    D3 --> E3["targets: exe,msix,zip"]
    D4 --> E4["targets: deb,gz"]
    D5 --> E5["targets: dmg,pkg"]
    D6 --> E6["targets: ipa"]
    
    E1 & E2 & E3 & E4 & E5 & E6 --> F["Artifact upload"]
    
    F --> G{"upload-artifact input"}
    G -->|true| H["update-draft job"]
    G -->|true & tag != 'draft'| I["upload-release job"]
    
    H --> J["Download all artifacts"]
    I --> J
    J --> K["Create/update GitHub release"]
    
    I --> L["Deploy to Google Play"]
    I --> M["upload-to-testflight job"]
    M --> N["Deploy to TestFlight"]
```

### Matrix Strategy Definition

The build matrix is defined in [.github/workflows/build.yml:63-109]():

| Platform | OS Runner | Architecture | Targets |
|----------|-----------|--------------|---------|
| `android-apk` | `ubuntu-latest` | Multi-arch | `apk` |
| `android-aab` | `ubuntu-latest` | Multi-arch | `aab` |
| `windows` | `windows-latest` | `amd64` | `exe,msix,zip` |
| `linux-amd64` | `ubuntu-22.04` | `amd64` | `deb,gz` |
| `macos` | `macos-15` | `universal` | `dmg,pkg` |
| `ios` | `macos-15` | `universal` | `ipa` |

### Environment Variables

| Variable | Value | Purpose |
|----------|-------|---------|
| `FLUTTER_VERSION` | `3.38.5` | Flutter SDK version |
| `NDK_VERSION` | `r28c` | Android NDK version |
| `CHANNEL` | `dev` or `prod` | Build channel |
| `SENTRY_DSN` | Secret | Error tracking endpoint |

Sources: [.github/workflows/build.yml:2-110](), [.github/workflows/build.yml:15-33]()

## Platform Build Commands Reference

### Makefile Target Hierarchy

```mermaid
flowchart LR
    A["common-prepare"] --> B["get"]
    A --> C["gen"]
    A --> D["translate"]
    
    E1["android-prepare"] --> A
    E1 --> F1["android-libs"]
    
    E2["ios-prepare"] --> A
    E2 --> F2["ios-libs"]
    E2 --> G2["pod install"]
    
    E3["windows-prepare"] --> A
    E3 --> F3["windows-libs"]
    
    E4["macos-prepare"] --> A
    E4 --> F4["macos-libs"]
    
    E5["linux-amd64-prepare"] --> A
    E5 --> F5["linux-amd64-libs"]
```

### Build Command Summary

| Platform | Preparation | Build | Output Location | Formats |
|----------|-------------|-------|-----------------|---------|
| **Android APK** | `make android-apk-prepare` | `make android-apk-release` | `out/` | `Hiddify-Android-{arm64,arm7,x86_64,universal}.apk` |
| **Android AAB** | `make android-aab-prepare` | `make android-aab-release` | `out/` | `hiddify-android-market.aab` |
| **Windows** | `make windows-prepare` | `make windows-release` | `dist/` | `Hiddify-Windows-{Setup-x64.exe,x64.msix,Portable-x64.zip}` |
| **macOS** | `make macos-prepare` | `make macos-release` | `dist/` | `Hiddify-MacOS.{dmg,pkg}` |
| **Linux** | `make linux-amd64-prepare` | `make linux-amd64-release` | `dist/` | `Hiddify-Debian-x64.deb`, `Hiddify-Linux-x64-AppImage.tar` |
| **iOS** | `make ios-prepare` | `make ios-release` | `dist/` | `Hiddify-iOS.ipa` |

### Individual Target Commands

**Windows individual targets:**
```bash
make windows-zip-release   # Portable ZIP only
make windows-exe-release   # Installer EXE only
make windows-msix-release  # MSIX package only
```

**Linux individual targets:**
```bash
make linux-deb-release         # DEB package only
make linux-appimage-release    # AppImage portable only
```

Sources: [Makefile:88-108](), [Makefile:266-407]()

## Platform Build Dependencies

Each platform requires specific system dependencies and tools for successful builds.

### Android Build Dependencies

Installed by `make android-install-deps` ([Makefile:173-175]()):

| Dependency | Version | Purpose |
|------------|---------|---------|
| Java | 17 | Android build toolchain |
| Android NDK | r28c (28.2.13676358) | Native code compilation |
| Gradle | 8.7 | Build automation |
| Android SDK | Latest | Android platform tools |
| fastforge | Latest | Flutter distribution tool |

**Gradle Configuration**: [android/gradle/wrapper/gradle-wrapper.properties:3]()

### iOS Build Dependencies

Installed by `make ios-install-deps` ([Makefile:150-170]()):

| Dependency | Version | Purpose |
|------------|---------|---------|
| Xcode | Latest | iOS build toolchain |
| Command Line Tools | Latest | Build utilities |
| CocoaPods | Latest | Dependency management |
| Ruby | 2.7.5 (via RVM) | CocoaPods requirement |
| create-dmg | Latest | DMG creation |
| fastforge | Latest | Flutter distribution tool |

**CocoaPods Installation**: Executed in `ios-prepare` via `cd ios; pod install`

### Windows Build Dependencies

Installed by `make windows-install-deps` ([Makefile:258-259]()):

| Dependency | Purpose |
|------------|---------|
| Visual Studio 2022+ | C++ build tools and Windows SDK |
| Windows 10 SDK | Windows platform APIs |
| fastforge | Flutter distribution tool via `dart pub global activate` |
| Inno Setup | EXE installer creation (handled by fastforge) |

### macOS Build Dependencies

Installed by `make macos-install-deps` ([Makefile:145-148]()):

| Dependency | Purpose |
|------------|---------|
| Xcode | macOS build toolchain |
| Homebrew | Package manager |
| create-dmg | DMG disk image creation |
| appdmg | Alternative DMG tool |
| fastforge | Flutter distribution tool |

### Linux Build Dependencies

Installed by `make linux-install-deps` ([Makefile:187-234]()):

The Linux dependencies are listed in `linux_deps.list` and installed via apt:

**System packages include:**
- `clang` - C/C++ compiler
- `cmake` - Build system generator  
- `ninja-build` - Fast build system
- `pkg-config` - Library configuration
- `libgtk-3-dev` - GTK3 development files
- `liblzma-dev` - LZMA compression
- `libstdc++-12-dev` - C++ standard library
- `file` - File type detection
- `libfuse2` - FUSE filesystem support (for AppImage)

**Additional tools:**
- `appimagetool` - AppImage packaging (downloaded in install script)
- `fastforge` - Flutter distribution tool
- `protoc_plugin` - Protocol Buffers compiler plugin

**Flutter SDK**: Cloned from GitHub and version-synced with `pubspec.yaml`

Sources: [Makefile:145-259](), [android/gradle/wrapper/gradle-wrapper.properties:3](), [android/settings.gradle:22-23](), [.github/workflows/build.yml:169-212]()

## Conclusion

Hiddify's platform-specific build system enables the creation of native packages for all major platforms from a single Flutter codebase. The build processes are automated through CI/CD workflows and use platform-specific tools and configurations to create optimized packages for each target platform.

By maintaining platform-specific configuration files and using appropriate packaging tools, Hiddify ensures a consistent user experience across all supported platforms while taking advantage of platform-specific features and distribution channels.

---

# Page: Release Process

# Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/change_version.sh](.github/change_version.sh)
- [.github/help/linux/Tutorial_For_HiddifyNext_Linux.desktop](.github/help/linux/Tutorial_For_HiddifyNext_Linux.desktop)
- [.github/help/mac-windows/Tutorial_For_HiddifyNext.url](.github/help/mac-windows/Tutorial_For_HiddifyNext.url)
- [.github/release_message.md](.github/release_message.md)
- [.github/workflows/add_signed_microsft.yml](.github/workflows/add_signed_microsft.yml)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [HISTORY.md](HISTORY.md)
- [Makefile](Makefile)
- [dependencies.properties](dependencies.properties)
- [ios/Runner.xcodeproj/project.pbxproj](ios/Runner.xcodeproj/project.pbxproj)
- [pubspec.yaml](pubspec.yaml)
- [scripts/package_windows.ps1](scripts/package_windows.ps1)
- [windows/packaging/msix/make_config.yaml](windows/packaging/msix/make_config.yaml)

</details>



This document describes the end-to-end release process for Hiddify, including versioning strategy, release creation, build pipeline execution, artifact generation, code signing, and distribution to various app stores and package managers. This covers the automated CI/CD workflows that transform a version tag into published releases across six platforms.

For information about the build infrastructure and platform-specific compilation, see [Platform-Specific Builds](#3.3). For details on the CI/CD pipeline configuration, see [CI/CD Pipeline](#3.2).

---

## Versioning Strategy

Hiddify uses **semantic versioning** (MAJOR.MINOR.PATCH) with a numeric build number. Version information is managed across multiple files to ensure consistency across platforms.

### Version Storage Locations

| Location | Format | Purpose |
|----------|--------|---------|
| [pubspec.yaml:4]() | `4.0.4+40004` | Primary version source (Flutter) |
| [dependencies.properties:1]() | `core.version=4.0.4` | Hiddify-core dependency version |
| [windows/packaging/msix/make_config.yaml:4]() | `msix_version: 4.0.4.0` | Windows MSIX version |
| [ios/Runner.xcodeproj/project.pbxproj]() | `MARKETING_VERSION`, `CURRENT_PROJECT_VERSION` | iOS version and build number |

### Build Number Calculation

The build number is calculated as: `MAJOR * 10000 + MINOR * 100 + PATCH`

For example, version `4.0.4` produces build number `40004`:
- 4 * 10000 = 40000
- 0 * 100 = 0
- 4 * 1 = 4
- Total: 40004

This ensures build numbers are monotonically increasing and sortable.

**Sources:** [pubspec.yaml:4](), [.github/change_version.sh:21]()

---

## Version Tagging Workflow

```mermaid
flowchart TD
    Start["Developer runs change_version.sh"] --> ValidateCore["Validate hiddify-core version exists<br/>(HTTP check)"]
    ValidateCore -->|404| Fail["Exit: Core not found"]
    ValidateCore -->|200| ParseCurrent["Parse current version from pubspec.yaml"]
    ParseCurrent --> PromptVersion["Prompt for new version<br/>(x.y.z format)"]
    PromptVersion --> ValidateFormat["Validate semver format<br/>Regex: ^[0-9]{1,2}\.[0-9]{1,2}\.[0-9]{1,2}$"]
    ValidateFormat -->|Invalid| Fail2["Exit: Incorrect tag format"]
    ValidateFormat -->|Valid| CalcBuild["Calculate BUILD_NUMBER<br/>=MAJOR*10000+MINOR*100+PATCH"]
    CalcBuild --> UpdateFiles["Update version in:<br/>• pubspec.yaml<br/>• msix make_config.yaml<br/>• iOS project.pbxproj"]
    UpdateFiles --> GenChangelog["Generate HISTORY.md<br/>using gitchangelog"]
    GenChangelog --> Commit["Git commit version changes"]
    Commit --> Push["Git push to remote"]
    Push --> CreateTag["Create git tag vX.Y.Z"]
    CreateTag --> PushTag["Push tag to trigger CI/CD"]
    PushTag --> End["GitHub Actions detects tag<br/>and starts release build"]
```

### Version Update Script

The [.github/change_version.sh]() script automates the version update process:

1. **Validates hiddify-core availability** at the specified version
2. **Prompts for new version** and validates format
3. **Updates version strings** across all platform-specific files using `sed`
4. **Generates changelog** from git history using `gitchangelog`
5. **Commits and pushes** changes with a release commit message
6. **Creates and pushes version tag** (e.g., `v4.0.4`)

Key operations:
```bash
# Update pubspec.yaml
sed "s/^version: .*/version: ${VERSION_STR}\+${BUILD_NUMBER}/g" pubspec.yaml

# Update Windows MSIX version
sed "s/^msix_version: .*/msix_version: ${VERSION_ARRAY[0]}.${VERSION_ARRAY[1]}.${VERSION_ARRAY[2]}.0/g" \
    windows/packaging/msix/make_config.yaml

# Update iOS version and build number
sed "s/MARKETING_VERSION = ${cstr_version}/MARKETING_VERSION = ${VERSION_STR}/g" \
    ios/Runner.xcodeproj/project.pbxproj
sed "s|CURRENT_PROJECT_VERSION = ${cbuild_number}|CURRENT_PROJECT_VERSION = ${BUILD_NUMBER}|g" \
    ios/Runner.xcodeproj/project.pbxproj
```

**Sources:** [.github/change_version.sh:1-40]()

---

## Build Pipeline Trigger and Execution

The release build is triggered when GitHub Actions detects a tag matching the pattern `v*.*.*` (e.g., `v4.0.4`).

```mermaid
flowchart TB
    Tag["Git tag pushed<br/>(e.g., v4.0.4)"] --> Detect["GitHub Actions detects tag"]
    Detect --> CallWorkflow["Call build.yml workflow"]
    CallWorkflow --> SetInputs["Set workflow inputs:<br/>• upload-artifact: true<br/>• tag-name: v4.0.4<br/>• channel: prod"]
    SetInputs --> TestJob["test job<br/>(ubuntu-latest)"]
    
    TestJob --> BuildMatrix["build job<br/>(matrix strategy)"]
    
    BuildMatrix --> Android1["android-apk<br/>(ubuntu-latest)"]
    BuildMatrix --> Android2["android-aab<br/>(ubuntu-latest)"]
    BuildMatrix --> Windows["windows<br/>(windows-latest)"]
    BuildMatrix --> Linux["linux-amd64<br/>(ubuntu-22.04)"]
    BuildMatrix --> MacOS["macos<br/>(macos-15)"]
    BuildMatrix --> iOS["ios<br/>(macos-15)"]
    
    Android1 --> Artifacts1["APK artifacts:<br/>• arm64<br/>• arm7<br/>• x86_64<br/>• universal"]
    Android2 --> Artifacts2["AAB artifact:<br/>• market bundle"]
    Windows --> Artifacts3["Windows artifacts:<br/>• MSIX<br/>• EXE<br/>• ZIP portable"]
    Linux --> Artifacts4["Linux artifacts:<br/>• DEB<br/>• AppImage.tar.gz"]
    MacOS --> Artifacts5["macOS artifacts:<br/>• DMG<br/>• PKG"]
    iOS --> Artifacts6["iOS artifact:<br/>• IPA"]
    
    Artifacts1 --> Upload["update-draft or upload-release"]
    Artifacts2 --> Upload
    Artifacts3 --> Upload
    Artifacts4 --> Upload
    Artifacts5 --> Upload
    Artifacts6 --> Upload
    
    Upload --> Distribute["Distribution:<br/>• GitHub Releases<br/>• Google Play<br/>• TestFlight<br/>• Microsoft Store"]
```

### Build Workflow Configuration

The [.github/workflows/build.yml]() workflow accepts three inputs:

| Input | Type | Default | Description |
|-------|------|---------|-------------|
| `upload-artifact` | boolean | `true` | Whether to upload build artifacts |
| `tag-name` | string | `"draft"` | Git tag name (e.g., `v4.0.4`) |
| `channel` | string | `"dev"` | Release channel (`dev` or `prod`) |

When `tag-name != "draft"`, the workflow:
- Uploads debug symbols to Sentry
- Creates a GitHub Release with the tag
- Deploys to app stores (Google Play, TestFlight)

**Sources:** [.github/workflows/build.yml:1-14](), [.github/workflows/build.yml:427-475]()

---

## Build Matrix Strategy

The build job uses a GitHub Actions matrix to build six platform configurations in parallel:

```mermaid
graph TB
    Matrix["Build Matrix<br/>(fail-fast: false)"]
    
    Matrix --> Config1["android-apk<br/>os: ubuntu-latest<br/>targets: apk"]
    Matrix --> Config2["android-aab<br/>os: ubuntu-latest<br/>targets: aab"]
    Matrix --> Config3["windows<br/>os: windows-latest<br/>targets: exe,msix,zip"]
    Matrix --> Config4["linux-amd64<br/>os: ubuntu-22.04<br/>targets: deb,gz"]
    Matrix --> Config5["macos<br/>os: macos-15<br/>targets: dmg,pkg"]
    Matrix --> Config6["ios<br/>os: macos-15<br/>targets: ipa"]
    
    Config1 --> Steps1["Setup Steps:<br/>1. Checkout code<br/>2. Setup Java 17<br/>3. Setup Android SDK<br/>4. Cache Gradle<br/>5. Setup dependencies<br/>6. Setup signing<br/>7. Prepare platform<br/>8. Build release<br/>9. Upload debug symbols<br/>10. Copy artifacts<br/>11. Upload to GH"]
    
    Config3 --> Steps2["Setup Steps:<br/>1. Checkout code<br/>2. Setup Flutter<br/>3. Setup dependencies<br/>4. Setup signing (PFX)<br/>5. Prepare platform<br/>6. Build release<br/>7. Code sign artifacts<br/>8. Copy artifacts<br/>9. Upload to GH"]
    
    Config5 --> Steps3["Setup Steps:<br/>1. Checkout code<br/>2. Import certificates<br/>3. Import provisioning<br/>4. Setup Flutter<br/>5. Setup dependencies<br/>6. Prepare platform<br/>7. Build release<br/>8. Upload debug symbols<br/>9. Copy artifacts<br/>10. Upload to GH"]
```

### Build Step Execution

Each platform follows a common pattern:

1. **Setup environment** (Flutter, NDK/Java for Android, certificates for iOS/macOS)
2. **Setup dependencies**: `make $platform-install-deps`
3. **Prepare platform**: `make $platform-prepare`
   - Downloads hiddify-core binaries
   - Runs `flutter pub get`
   - Runs code generation
4. **Build release**: `make $platform-release`
   - Uses `fastforge package` for cross-platform builds
5. **Sign artifacts** (platform-specific)
6. **Copy to `out/`** directory with standardized naming
7. **Upload artifacts** to GitHub Actions

**Sources:** [.github/workflows/build.yml:36-358]()

---

## Artifact Generation and Naming

### Target Name Mapping

Build artifacts are renamed according to environment variables defined in the workflow:

```bash
# Android
TARGET_NAME_apk="Hiddify-Android"
TARGET_NAME_aab="Hiddify-Android"

# Windows
TARGET_NAME_exe="Hiddify-Windows-Setup-x64"
TARGET_NAME_msix="Hiddify-Windows-x64"
TARGET_NAME_zip="Hiddify-Windows-Portable-x64"

# Linux
TARGET_NAME_deb="Hiddify-Debian-x64"
TARGET_NAME_gz="Hiddify-Linux-x64-AppImage.tar"

# macOS
TARGET_NAME_dmg="Hiddify-MacOS"
TARGET_NAME_pkg="Hiddify-MacOS-Installer"

# iOS
TARGET_NAME_ipa="Hiddify-iOS"
```

### Android APK Variants

Android APK builds produce multiple architecture-specific variants:

```bash
# From build.yml, lines 297-305
cp ./build/app/outputs/flutter-apk/*arm64-v8a*.apk out/${TARGET_NAME_apk}-arm64.apk
cp ./build/app/outputs/flutter-apk/*armeabi-v7a*.apk out/${TARGET_NAME_apk}-arm7.apk
cp ./build/app/outputs/flutter-apk/*x86_64*.apk out/${TARGET_NAME_apk}-x86_64.apk
cp ./build/app/outputs/flutter-apk/app-release.apk out/${TARGET_NAME_apk}-universal.apk
```

Final artifacts:
- `Hiddify-Android-arm64.apk` (64-bit ARM)
- `Hiddify-Android-arm7.apk` (32-bit ARM)
- `Hiddify-Android-x86_64.apk` (Intel/AMD 64-bit)
- `Hiddify-Android-universal.apk` (All architectures)

### Windows Portable Post-Processing

The Windows portable ZIP undergoes special processing:

```bash
# From Makefile, lines 289-309
# Extract ZIP contents
unzip -q "$ZIP_FILE" -d Hiddify/

# Repack as a structured directory
tar -a -cf "$FILE_NAME.zip" Hiddify

# Final structure:
# Hiddify-Windows-Portable-x64.zip
#   └── Hiddify/
#       ├── hiddify.exe
#       ├── *.dll
#       └── data/
```

**Sources:** [.github/workflows/build.yml:22-32](), [.github/workflows/build.yml:297-344](), [Makefile:289-309]()

---

## Code Signing

Code signing is performed differently for each platform to ensure artifacts are trusted by the operating system.

```mermaid
flowchart LR
    subgraph Android["Android Signing"]
        AndroidKey["JKS Keystore<br/>(key.jks)"]
        AndroidProps["key.properties<br/>• storePassword<br/>• keyPassword<br/>• keyAlias"]
        AndroidKey --> AndroidBuild["Gradle build<br/>applies signing"]
    end
    
    subgraph Windows["Windows Signing"]
        WinCert["PFX Certificate<br/>(sign.pfx)"]
        WinPass["Certificate password"]
        WinSHA1["SHA1 thumbprint"]
        WinCert --> SignTool["signtool-code-sign-sha256<br/>action"]
        WinPass --> SignTool
        WinSHA1 --> SignTool
        SignTool --> SignedArtifacts["Signed EXE/MSIX/ZIP"]
    end
    
    subgraph Apple["iOS/macOS Signing"]
        AppleCert["P12 Certificate<br/>(codesign)"]
        AppleProfiles["Provisioning Profiles<br/>(.mobileprovision)"]
        AppleKeys["App Store Connect API<br/>• issuer-id<br/>• api-key-id<br/>• api-private-key"]
        AppleCert --> ImportCerts["Import certificates<br/>to keychain"]
        AppleProfiles --> ImportProfiles["Import provisioning<br/>profiles"]
        ImportCerts --> XcodeBuild["Xcode build<br/>codesigns automatically"]
        ImportProfiles --> XcodeBuild
    end
```

### Android Signing Setup

Android signing is configured via a `key.properties` file created during the build:

```bash
# From build.yml, lines 213-220
echo "${{ secrets.ANDROID_SIGNING_KEY }}" | base64 --decode > android/key.jks
echo "storeFile=$(pwd)/android/key.jks" > android/key.properties
echo "storePassword=${{ secrets.ANDROID_SIGNING_STORE_PASSWORD }}" >> android/key.properties
echo "keyPassword=${{ secrets.ANDROID_SIGNING_KEY_PASSWORD }}" >> android/key.properties
echo "keyAlias=${{ secrets.ANDROID_SIGNING_KEY_ALIAS }}" >> android/key.properties
```

This file is read by the Android Gradle build system to sign APKs and AABs automatically.

### Windows Code Signing

Windows artifacts are signed using a PFX certificate and the `signtool` utility via the `hiddify/signtool-code-sign-sha256` GitHub Action:

```yaml
# From build.yml, lines 250-260
- name: Code Sign
  uses: hiddify/signtool-code-sign-sha256@main
  with:
    certificate: '${{ secrets.WINDOWS_SIGNING_KEY }}'
    cert-password: '${{ secrets.WINDOWS_SIGNING_PASSWORD }}'
    cert-sha1: '${{ secrets.WINDOWS_SIGNING_SHA1 }}'
    folder: 'dist'
    timestamp-server: 'http://timestamp.digicert.com'
    recursive: true
    description: 'Hiddify'
```

The MSIX signing configuration is also stored in [windows/packaging/msix/make_config.yaml:10-12]():
```yaml
certificate_path: windows\sign.pfx
certificate_password:
publisher: CN=8CB43675-F44B-4AA5-9372-E8727781BDC4
```

### iOS/macOS Signing

Apple platform signing requires:
1. **Codesigning certificates** (P12 format) imported to a temporary keychain
2. **Provisioning profiles** for both the main app and PacketTunnel extension
3. **App Store Connect API credentials** for TestFlight upload

```yaml
# From build.yml, lines 115-133
- name: Import Apple Codesign Certificates
  uses: apple-actions/import-codesign-certs@v3
  with: 
    p12-file-base64: "${{ secrets.APPLE_CERTIFICATE_P12 }}"
    p12-password: "${{ secrets.APPLE_CERTIFICATE_P12_PASSWORD }}"

- name: Import Apple Mobile Provisioning Profile
  run: |
    mkdir -p ~/Library/MobileDevice/Provisioning\ Profiles
    echo "${{secrets.APPLE_MOBILE_PROVISIONING_PROFILES_TARGZ_BASE64}}"|base64 --decode | \
      tar xz -C ~/Library/MobileDevice/Provisioning\ Profiles
    security unlock-keychain -p "" signing_temp.keychain
```

After the build, the keychain and provisioning profiles are cleaned up:

```yaml
# From build.yml, lines 354-358
- name: Clean up keychain and provisioning profile
  if: ${{ always() && startsWith(matrix.os,'macos')}}
  run: |
    security delete-keychain $RUNNER_TEMP/app-signing.keychain-db ||echo ok
    rm ~/Library/MobileDevice/Provisioning\ Profiles/*.mobileprovision ||echo ok
```

**Sources:** [.github/workflows/build.yml:213-220](), [.github/workflows/build.yml:250-260](), [.github/workflows/build.yml:115-133](), [windows/packaging/msix/make_config.yaml:10-12]()

---

## Distribution Channels

After artifacts are built and signed, they are distributed through multiple channels depending on the platform and release type.

```mermaid
flowchart TB
    Artifacts["Build Artifacts<br/>(signed & renamed)"]
    
    Artifacts --> DraftCheck{"tag-name == 'draft'?"}
    
    DraftCheck -->|Yes| UpdateDraft["update-draft job"]
    DraftCheck -->|No| UploadRelease["upload-release job"]
    
    UpdateDraft --> MergeDraft["Download all artifacts<br/>(merge-multiple)"]
    MergeDraft --> DeleteOld["Delete existing draft assets"]
    DeleteOld --> GenRelNote1["Generate release notes<br/>(gitchangelog)"]
    GenRelNote1 --> CreateDraft["Create/update draft release<br/>(tag: draft)"]
    
    UploadRelease --> MergeRelease["Download all artifacts<br/>(merge-multiple)"]
    MergeRelease --> SeparateAAB["Separate AAB for<br/>Google Play"]
    SeparateAAB --> GenRelNote2["Generate release notes<br/>from template"]
    GenRelNote2 --> CreateRelease["Create GitHub Release<br/>(tag: vX.Y.Z, prerelease: true)"]
    
    CreateRelease --> GooglePlay["Deploy to Google Play<br/>(beta track)"]
    CreateRelease --> TestFlight["Upload to TestFlight"]
    CreateRelease --> MSStore["Microsoft Store<br/>(via separate workflow)"]
    
    GooglePlay --> PlayAction["r0adkll/upload-google-play@v1"]
    TestFlight --> TFAction["Apple-Actions/upload-testflight-build@v1"]
```

### GitHub Releases (Primary Distribution)

All platforms use GitHub Releases as the primary distribution method. The workflow creates or updates releases using the `softprops/action-gh-release` action:

```yaml
# From build.yml, lines 400-409
- name: Create or Update Draft Release
  uses: softprops/action-gh-release@v1
  env:
    GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
  with:
    files: ./out/*
    name: 'draft'
    tag_name: 'draft'
    body_path: './release.md'
    prerelease: true
```

For versioned releases:

```yaml
# From build.yml, lines 452-462
- name: Upload Release
  uses: softprops/action-gh-release@v1
  env:
    GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
  with:
    prerelease: true
    tag_name: ${{ env.TAG_NAME }}
    body_path: './release.md'
    files: ./out/*
```

### Release Notes Generation

Release notes are generated from a template ([.github/release_message.md]()) combined with changelog history:

```bash
# From build.yml, lines 390-399
sed 's|RELEASE_TAG|${{ env.TAG_NAME }}|g' ./.github/release_message.md > release.md

# Get previous release tag
prelease=$(curl --silent "https://api.github.com/repos/hiddify/hiddify-app/releases/latest" | \
           grep -Po '"tag_name": "\K([^"]*)')

# Generate detailed changelog
echo -e "\n\n<details markdown=1><summary>All changes from $current to the latest commit:</summary>\n\n">>release.md
gitchangelog "${prelease}.." >> release.md
echo -e "\n\n</details>">>release.md
```

The template includes download badges and links for each platform organized by OS. The final release notes include:
- Download links with platform-specific badges
- Full changelog between releases
- Persian (RTL) translations

**Sources:** [.github/workflows/build.yml:359-423](), [.github/release_message.md:1-63]()

### Google Play Store Deployment

Android AAB files are automatically deployed to Google Play's **beta track** for internal testers:

```yaml
# From build.yml, lines 464-474
- name: Create service_account.json
  run: echo '${{ secrets.GOOGLE_PLAY_SERVICE_ACCOUNT_JSON }}' > service_account.json

- name: Deploy to Google Play Internal Testers
  uses: r0adkll/upload-google-play@v1
  with:
    serviceAccountJson: service_account.json
    packageName: app.hiddify.com
    releaseName: ${{ env.TAG_NAME }}
    releaseFiles: ./hiddify-android-market.aab
    track: 'beta'
```

The AAB is separated from other artifacts before upload:

```bash
# From build.yml, line 446
mv out/hiddify-android-market.aab hiddify-android-market.aab
```

### Apple TestFlight Deployment

iOS IPA files are uploaded to TestFlight in a separate job (`upload-to-testflight`) that requires additional provisioning:

```yaml
# From build.yml, lines 477-522
upload-to-testflight:
  needs: [build]
  runs-on: macOS-latest
  steps:
    - name: Download Artifact
      uses: actions/download-artifact@v4
      with:
        pattern: "*ios*"
        path: ./out/
    
    - uses: Apple-Actions/import-codesign-certs@v2
      with:
        p12-file-base64: ${{ secrets.APPLE_UPLOAD_CERTIFICATE_P12 }}
        p12-password: ${{ secrets.APPLE_CERTIFICATE_P12_PASSWORD }}
    
    - uses: Apple-Actions/download-provisioning-profiles@v1
      with:
        bundle-id: app.hiddify.com
        issuer-id: ${{ secrets.APPSTORE_ISSUER_ID }}
        api-key-id: ${{ secrets.APPSTORE_API_KEY_ID }}
        api-private-key: ${{ secrets.APPSTORE_API_PRIVATE_KEY }}
    
    - uses: Apple-Actions/upload-testflight-build@v1
      with:
        app-path: 'out/Hiddify-iOS.ipa'
        issuer-id: ${{ secrets.APPSTORE_ISSUER_ID }}
        api-key-id: ${{ secrets.APPSTORE_API_KEY_ID }}
        api-private-key: ${{ secrets.APPSTORE_API_PRIVATE_KEY }}
```

Note: TestFlight requires **distribution provisioning profiles** (separate from development profiles used during build) and **upload certificates**.

### Microsoft Store Deployment

Windows MSIX packages are uploaded to the Microsoft Store via a separate workflow ([.github/workflows/add_signed_microsft.yml]()):

```yaml
# From add_signed_microsft.yml, lines 1-25
name: Upload store MSIX to release

on:
  release:
    types: [released]
  workflow_dispatch:

jobs:
  upload-store-msix-to-release:
    runs-on: ubuntu-latest
    steps:
    - name: Upload store MSIX to release
      uses: hiddify/Upload-Microsoft-Store-MSIX-Package-to-GitHub-Release@develop
      with:
        store-id: 9pdfnl3qv2s5
        token: ${{ secrets.GITHUB_TOKEN }}
        asset-name-pattern: Hiddify-Windows-Setup-x64
```

This workflow:
1. Triggers when a GitHub release is published
2. Downloads the signed MSIX from the Microsoft Store (using store-id)
3. Uploads it as an additional asset to the GitHub Release

The MSIX uploaded here is the **store-signed version** that has been processed by Microsoft's signing service, ensuring it can be installed from the Microsoft Store.

**Sources:** [.github/workflows/build.yml:464-522](), [.github/workflows/add_signed_microsft.yml:1-25]()

---

## Release Type Matrix

Different release types follow different workflows:

| Release Type | Tag Pattern | Upload Artifacts | Distribution | Sentry Symbols |
|--------------|-------------|------------------|--------------|----------------|
| **Draft** | `draft` | Yes | GitHub draft release only | No |
| **Dev Release** | `vX.Y.Z` | Yes | GitHub release (prerelease) | Yes |
| **Prod Release** | `vX.Y.Z` (prod channel) | Yes | GitHub + Play Store + TestFlight | Yes |

The release type is determined by the workflow inputs:

```yaml
# From build.yml, lines 10-13
inputs:
  tag-name:
    type: string
    default: "draft"
  channel:
    type: string
    default: "dev"
```

### Debug Symbol Upload

Debug symbols are uploaded to Sentry only for non-draft releases:

```yaml
# From build.yml, lines 283-292
- name: Upload Debug Symbols
  if: ${{ inputs.upload-artifact && inputs.tag-name != 'draft' }}
  env:
    SENTRY_AUTH_TOKEN: ${{ secrets.SENTRY_AUTH_TOKEN }}
    SENTRY_ORG: ${{ secrets.SENTRY_ORG }}
    SENTRY_PROJECT: ${{ secrets.SENTRY_PROJECT }}
    SENTRY_DIST: ${{ matrix.platform == 'android-aab' && 'google-play' || 'general' }}
  run: |
    dart pub global activate sentry_dart_plugin
    dart run sentry_dart_plugin
```

Sentry configuration is stored in [pubspec.yaml:206-211]():
```yaml
sentry:
  upload_debug_symbols: true
  upload_source_maps: true
  upload_sources: true
  log_level: info
  ignore_missing: true
```

**Sources:** [.github/workflows/build.yml:283-292](), [.github/workflows/build.yml:427-475](), [pubspec.yaml:206-211]()

---

## Summary

The Hiddify release process is fully automated through GitHub Actions and follows this sequence:

1. **Developer runs** `.github/change_version.sh` to update version and create a git tag
2. **GitHub Actions detects** the tag and triggers the build workflow
3. **Build matrix executes** 6 platform builds in parallel
4. **Artifacts are signed** using platform-specific certificates and keys
5. **Artifacts are uploaded** to GitHub Releases
6. **Distribution occurs** to Google Play (beta), TestFlight, and (later) Microsoft Store
7. **Debug symbols** are uploaded to Sentry for crash tracking

The entire process from tag creation to published artifacts takes approximately 2-3 hours, depending on build queue times and app store processing.

---

# Page: Core Features

# Core Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [android/app/src/main/kotlin/com/hiddify/hiddify/MainActivity.kt](android/app/src/main/kotlin/com/hiddify/hiddify/MainActivity.kt)
- [lib/core/utils/laststeam.dart](lib/core/utils/laststeam.dart)
- [lib/features/connection/data/connection_repository.dart](lib/features/connection/data/connection_repository.dart)
- [lib/features/connection/notifier/connection_notifier.dart](lib/features/connection/notifier/connection_notifier.dart)
- [lib/features/per_app_proxy/data/app_proxy_data_source.dart](lib/features/per_app_proxy/data/app_proxy_data_source.dart)
- [lib/features/per_app_proxy/data/selected_data_provider.dart](lib/features/per_app_proxy/data/selected_data_provider.dart)
- [lib/features/profile/data/profile_data_mapper.dart](lib/features/profile/data/profile_data_mapper.dart)
- [lib/features/profile/data/profile_data_providers.dart](lib/features/profile/data/profile_data_providers.dart)
- [lib/features/profile/data/profile_data_source.dart](lib/features/profile/data/profile_data_source.dart)
- [lib/features/profile/data/profile_parser.dart](lib/features/profile/data/profile_parser.dart)
- [lib/features/profile/data/profile_repository.dart](lib/features/profile/data/profile_repository.dart)
- [lib/features/profile/model/profile_entity.dart](lib/features/profile/model/profile_entity.dart)
- [lib/hiddifycore/core_interface/core_interface.dart](lib/hiddifycore/core_interface/core_interface.dart)
- [lib/hiddifycore/core_interface/core_interface_desktop.dart](lib/hiddifycore/core_interface/core_interface_desktop.dart)
- [lib/hiddifycore/core_interface/core_interface_mobile.dart](lib/hiddifycore/core_interface/core_interface_mobile.dart)
- [lib/hiddifycore/hiddify_core_service.dart](lib/hiddifycore/hiddify_core_service.dart)
- [lib/singbox/model/core_status.dart](lib/singbox/model/core_status.dart)

</details>



This document provides an overview of the main functional components of the Hiddify application. The core features represent the primary user-facing capabilities that enable proxy/VPN functionality: managing configuration profiles, establishing connections, configuring advanced options, and selecting/testing proxy servers.

For information about how these features integrate with platform-specific implementations, see [Platform Integration](#5). For details on the underlying architecture, see [Architecture](#2).

## Feature Architecture Overview

The core features are organized into four primary subsystems that work together to provide complete proxy functionality:

```mermaid
graph TB
    subgraph "User Input"
        UI["User Interface Layer"]
    end
    
    subgraph "Feature Layer"
        PM["Profile Management<br/>ProfileRepository<br/>ProfileParser"]
        CS["Configuration System<br/>ConfigOptionRepository<br/>SingboxConfigOption"]
        CM["Connection Management<br/>ConnectionRepository<br/>ConnectionNotifier"]
        PS["Proxy System<br/>OutboundGroup<br/>URL Testing"]
    end
    
    subgraph "Core Services"
        HCS["HiddifyCoreService<br/>Core orchestrator"]
        CoreIface["CoreInterface<br/>fgClient/bgClient"]
    end
    
    subgraph "Data Layer"
        ProfileDB[("ProfileEntries<br/>Drift DB")]
        ConfigPrefs[("SharedPreferences<br/>ConfigOptions")]
        FileSystem["File System<br/>Profile configs"]
    end
    
    subgraph "Native Layer"
        CoreGRPC["Libbox Core<br/>gRPC Server"]
    end
    
    UI --> PM
    UI --> CM
    UI --> CS
    UI --> PS
    
    PM --> HCS
    PM --> ProfileDB
    PM --> FileSystem
    
    CS --> ConfigPrefs
    CS --> HCS
    
    CM --> HCS
    CM --> CS
    CM --> PM
    
    PS --> HCS
    
    HCS --> CoreIface
    CoreIface --> CoreGRPC
    
    style PM fill:#f9f9f9
    style CS fill:#f9f9f9
    style CM fill:#f9f9f9
    style PS fill:#f9f9f9
```

**Sources:** [lib/features/profile/data/profile_repository.dart](), [lib/features/connection/data/connection_repository.dart](), [lib/hiddifycore/hiddify_core_service.dart](), [lib/features/settings/data/config_option_repository.dart]()

## Core Feature Components

| Feature | Primary Classes | Data Storage | Purpose |
|---------|----------------|--------------|---------|
| **Profile Management** | `ProfileRepository`, `ProfileParser`, `ProfileDataSource` | `ProfileEntries` (Drift), File system | Add, update, validate, and manage configuration profiles |
| **Configuration System** | `ConfigOptionRepository`, `SingboxConfigOption` | `SharedPreferences` | Manage advanced settings (DNS, routing, service mode, WARP) |
| **Connection Management** | `ConnectionRepository`, `ConnectionNotifier` | In-memory state | Control VPN/proxy lifecycle and monitor status |
| **Proxy System** | `HiddifyCoreService` (outbound methods) | gRPC streaming | Select proxies, test URLs, monitor active connections |

**Sources:** [lib/features/profile/data/profile_repository.dart:20-37](), [lib/features/connection/data/connection_repository.dart:18-26](), [lib/hiddifycore/hiddify_core_service.dart:32-568]()

## Profile Management Feature

Profile management handles all aspects of loading, parsing, validating, and storing proxy configurations. Profiles can be remote (subscription URLs) or local (manual configuration).

### Profile Data Flow

```mermaid
graph LR
    subgraph "Input Sources"
        URL["Remote URL"]
        QR["QR Code"]
        Clipboard["Clipboard"]
        Manual["Manual Entry"]
    end
    
    subgraph "ProfileParser"
        Download["_downloadProfile()"]
        Parse["parse()"]
        Headers["populateHeaders()"]
        Expand["expandRemoteLinesInParallel()"]
    end
    
    subgraph "ProfileRepository"
        Validate["validateConfig()"]
        Insert["insert/edit"]
        Storage["ProfileDataSource"]
    end
    
    subgraph "Storage"
        DB[("ProfileEntries<br/>Drift")]
        Files["Config Files<br/>/profiles/"]
    end
    
    URL --> Download
    QR --> Parse
    Clipboard --> Parse
    Manual --> Parse
    
    Download --> Expand
    Expand --> Headers
    Headers --> Parse
    
    Parse --> Validate
    Validate --> Insert
    Insert --> Storage
    
    Storage --> DB
    Storage --> Files
```

**Sources:** [lib/features/profile/data/profile_parser.dart:30-450](), [lib/features/profile/data/profile_repository.dart:39-264]()

### Key Profile Repository Methods

The `ProfileRepository` interface defines the core operations for profile management:

```
interface ProfileRepository
├── init() -> TaskEither<ProfileFailure, Unit>
├── getById(id) -> TaskEither<ProfileFailure, ProfileEntity?>
├── setAsActive(id) -> TaskEither<ProfileFailure, Unit>
├── deleteById(id, isActive) -> TaskEither<ProfileFailure, Unit>
├── watchActiveProfile() -> Stream<ProfileEntity?>
├── upsertRemote(url, userOverride, cancelToken) -> TaskEither<ProfileFailure, Unit>
├── addLocal(content, userOverride) -> TaskEither<ProfileFailure, Unit>
├── offlineUpdate(profile, content) -> TaskEither<ProfileFailure, Unit>
├── validateConfig(path, tempPath, profileOverride, debug) -> TaskEither<ProfileFailure, Unit>
├── generateConfig(id) -> TaskEither<ProfileFailure, String>
└── getRawConfig(id) -> TaskEither<ProfileFailure, String>
```

**Sources:** [lib/features/profile/data/profile_repository.dart:20-37]()

### Profile Parsing Process

The `ProfileParser` handles parsing and validation of profile configurations with support for multiple formats and subscription metadata:

**Key parsing operations:**

1. **Remote Profile Addition** ([lib/features/profile/data/profile_parser.dart:88-114]())
   - Downloads profile content to temp file
   - Expands nested remote URLs in parallel (up to 4 workers)
   - Extracts and validates subscription headers
   - Parses profile name from headers, URL, or content

2. **Header Population** ([lib/features/profile/data/profile_parser.dart:239-263]())
   - Merges content headers with remote headers
   - Validates against `allowedProfileHeaders` whitelist
   - Supports headers: `profile-title`, `content-disposition`, `subscription-userinfo`, `profile-update-interval`, `support-url`, `profile-web-page-url`

3. **Profile Name Hierarchy** ([lib/features/profile/data/profile_parser.dart:300-339]())
   - Priority: UserOverride.name → profile-title header → content-disposition header → URL fragment → URL filename → fallback to protocol type

4. **Subscription Info Parsing** ([lib/features/profile/data/profile_parser.dart:283-297]())
   - Parses `subscription-userinfo` header format: `upload=X; download=Y; total=Z; expire=T`
   - Handles infinite traffic (threshold: 92233720368 bytes)
   - Converts expire timestamp to DateTime

**Sources:** [lib/features/profile/data/profile_parser.dart:56-143](), [lib/features/profile/data/profile_parser.dart:179-237](), [lib/features/profile/data/profile_parser.dart:283-297]()

### Profile Validation

Profile validation ensures configuration correctness before storage:

```mermaid
graph TD
    Profile["Profile Entity"]
    Temp["Temp Config File"]
    Override["Profile Override JSON"]
    
    Profile --> GetOptions["ConfigOptionRepository<br/>fullOptionsOverrided()"]
    Override --> GetOptions
    
    GetOptions --> ApplyOptions["HiddifyCoreService<br/>changeOptions()"]
    
    ApplyOptions --> Validate["HiddifyCoreService<br/>validateConfigByPath()"]
    Temp --> Validate
    
    Validate --> FG["fgClient.parse()<br/>ParseRequest"]
    
    FG --> Success["Success: Save to DB<br/>and final path"]
    FG --> Failure["Failure: ProfileFailure<br/>invalidConfig"]
    
    Success --> FinalFile["Final Config File<br/>/profiles/{id}"]
    Success --> ProfileDB[("ProfileEntries")]
```

**Sources:** [lib/features/profile/data/profile_repository.dart:240-251](), [lib/hiddifycore/hiddify_core_service.dart:67-79]()

### Profile Entity Types

Profiles exist in two forms with distinct characteristics:

| Aspect | RemoteProfileEntity | LocalProfileEntity |
|--------|-------------------|-------------------|
| Source | Subscription URL | Manual input/import |
| URL field | Required (`url` property) | Not applicable |
| Auto-update | Supported via `ProfileOptions.updateInterval` | Not supported |
| Subscription info | Parsed from headers (`SubscriptionInfo`) | None |
| Update method | `upsertRemote()` with HTTP download | `addLocal()` or `offlineUpdate()` |
| Storage | Database + file system | Database + file system |

**Sources:** [lib/features/profile/model/profile_entity.dart:12-38](), [lib/features/profile/data/profile_repository.dart:127-176](), [lib/features/profile/data/profile_repository.dart:179-201]()

## Configuration System Feature

The configuration system manages all advanced proxy settings that control how the core operates. Configuration is layered: base options can be overridden per-profile, and user preferences are merged at runtime.

### Configuration Architecture

```mermaid
graph TB
    subgraph "Configuration Sources"
        BaseConfig["ConfigOptions<br/>SharedPreferences"]
        ProfileOverride["Profile Override<br/>JSON string"]
        UserOverride["User Override<br/>Per-profile settings"]
    end
    
    subgraph "Configuration Repository"
        Repo["ConfigOptionRepository"]
        Merge["fullOptionsOverrided()<br/>Merge logic"]
    end
    
    subgraph "Configuration Output"
        SingboxConfig["SingboxConfigOption<br/>Final merged config"]
    end
    
    subgraph "Application"
        HCS["HiddifyCoreService<br/>changeOptions()"]
        CoreGRPC["Core gRPC<br/>changeHiddifySettings()"]
    end
    
    BaseConfig --> Merge
    ProfileOverride --> Merge
    UserOverride --> Merge
    
    Merge --> Repo
    Repo --> SingboxConfig
    
    SingboxConfig --> HCS
    HCS --> CoreGRPC
```

**Sources:** [lib/features/settings/data/config_option_repository.dart]() (referenced), [lib/hiddifycore/hiddify_core_service.dart:115-137]()

### Configuration Layers

Configuration is applied in hierarchical layers where later layers override earlier ones:

1. **Base Configuration** - Default application-wide settings stored in SharedPreferences
   - Service mode (VPN/proxy/TUN)
   - DNS settings (direct/remote addresses)
   - Routing rules
   - Log level
   - WARP configuration

2. **Profile Override** - Profile-specific overrides embedded in subscription ([lib/features/profile/data/profile_parser.dart:33-50]())
   - Allowed keys: `connection-test-url`, `direct-dns-address`, `remote-dns-address`, `warp`, `warp2`, `tls-tricks`
   - Parsed from profile headers or embedded in config
   - Stored as JSON string in `ProfileEntity.profileOverride`

3. **User Override** - User-configured per-profile settings ([lib/features/profile/model/profile_entity.dart:71-106]())
   - Custom name
   - Auto-update enable/disable
   - Update interval (hours)
   - Enable WARP flag
   - Enable fragment flag

**Merge Logic:** Base → Profile Override (via `applyProfileOverride()`) → Final `SingboxConfigOption`

**Sources:** [lib/features/profile/data/profile_parser.dart:426-449](), [lib/features/profile/model/profile_entity.dart:71-106]()

### Key Configuration Options

The `SingboxConfigOption` class contains all settings that control core behavior:

```
SingboxConfigOption
├── Service Mode (VPN/Proxy/TUN)
├── DNS Configuration
│   ├── directDnsAddress
│   └── remoteDnsAddress
├── Routing Rules
│   ├── bypassLAN
│   ├── resolveDestination
│   └── customRules
├── WARP Settings
│   ├── enable
│   ├── mode (warp/warp_over_proxy/proxy_over_warp)
│   ├── endpoint
│   └── licenseKey
├── WARP2 Settings (secondary WARP)
├── TLS Tricks
│   ├── enableFragment
│   ├── fragmentSize
│   └── fragmentDelay
├── Mux Settings
│   ├── enable
│   └── protocol (smux/yamux/h2mux)
└── Connection Test URL
```

**Sources:** [lib/singbox/model/singbox_config_option.dart]() (referenced in imports), [lib/features/profile/data/profile_parser.dart:33-40]()

### Configuration Application Flow

When a profile is activated or settings change, the configuration is applied through this sequence:

```mermaid
sequenceDiagram
    participant User
    participant ConnRepo as ConnectionRepository
    participant ConfigRepo as ConfigOptionRepository
    participant HCS as HiddifyCoreService
    participant FG as fgClient (gRPC)
    participant BG as bgClient (gRPC)
    
    User->>ConnRepo: connect(profile)
    ConnRepo->>ConnRepo: applyConfigOption(profile)
    ConnRepo->>ConfigRepo: fullOptionsOverrided(profileOverride)
    ConfigRepo-->>ConnRepo: SingboxConfigOption
    
    ConnRepo->>HCS: changeOptions(options)
    HCS->>FG: changeHiddifySettings(JSON)
    FG-->>HCS: Response
    HCS->>BG: changeHiddifySettings(JSON)
    BG-->>HCS: Response
    HCS-->>ConnRepo: Success
    
    ConnRepo->>HCS: start(path, name)
    HCS->>BG: start(StartRequest)
    BG-->>HCS: Started
    HCS-->>ConnRepo: Connected
```

**Sources:** [lib/features/connection/data/connection_repository.dart:100-120](), [lib/hiddifycore/hiddify_core_service.dart:115-137]()

## Connection Management Feature

Connection management controls the lifecycle of VPN/proxy connections, handling platform-specific service initialization and status monitoring.

### Connection State Machine

```mermaid
stateDiagram-v2
    [*] --> Disconnected
    
    Disconnected --> Connecting: connect()
    Connecting --> Connected: Core started
    Connecting --> Disconnected: Failure
    
    Connected --> Disconnecting: disconnect()
    Connected --> Connecting: reconnect()
    
    Disconnecting --> Disconnected: Core stopped
    
    note right of Disconnected
        CoreStatus.stopped()
        ConnectionStatus.Disconnected
    end note
    
    note right of Connecting
        CoreStatus.starting()
        ConnectionStatus.Connecting
    end note
    
    note right of Connected
        CoreStatus.started()
        ConnectionStatus.Connected
    end note
    
    note right of Disconnecting
        CoreStatus.stopping()
        ConnectionStatus.Disconnecting
    end note
```

**Sources:** [lib/features/connection/model/connection_status.dart]() (referenced), [lib/singbox/model/core_status.dart:8-92]()

### Connection Repository Interface

The `ConnectionRepository` provides connection lifecycle management:

```
interface ConnectionRepository
├── setup() -> TaskEither<ConnectionFailure, Unit>
│   └── Initializes HiddifyCoreService
├── watchConnectionStatus() -> Stream<ConnectionStatus>
│   └── Maps CoreStatus to ConnectionStatus
├── connect(profile, disableMemoryLimit) -> TaskEither<ConnectionFailure, Unit>
│   ├── Calls setup()
│   ├── Applies configuration via applyConfigOption()
│   └── Starts core via HiddifyCoreService.start()
├── disconnect() -> TaskEither<ConnectionFailure, Unit>
│   └── Stops core via HiddifyCoreService.stop()
└── reconnect(profile, disableMemoryLimit) -> TaskEither<ConnectionFailure, Unit>
    ├── Applies new configuration
    └── Restarts core via HiddifyCoreService.restart()
```

**Sources:** [lib/features/connection/data/connection_repository.dart:18-26](), [lib/features/connection/data/connection_repository.dart:52-97]()

### Connection Process

The connection establishment process involves multiple steps with validation and error handling:

**1. Setup Phase** ([lib/features/connection/data/connection_repository.dart:52-66]())
```
setup():
  if already initialized: return
  call HiddifyCoreService.setup()
    → initializes gRPC clients (fgClient/bgClient)
    → starts log/status listeners
  set initialized flag
```

**2. Configuration Application** ([lib/features/connection/data/connection_repository.dart:100-120]())
```
applyConfigOption(profile):
  get base config via ConfigOptionRepository.fullOptionsOverrided()
  check WARP license if WARP enabled
    → show license dialog if not agreed
  call HiddifyCoreService.changeOptions()
    → sends config to fgClient and bgClient
  store config snapshot
```

**3. Core Start** ([lib/hiddifycore/hiddify_core_service.dart:139-191]())
```
HiddifyCoreService.start(path, name, disableMemoryLimit):
  set status to starting
  call CoreInterface.setupBackground()
    → platform-specific VPN/service setup
    → waits for background gRPC port availability
  start log and status listeners for bgClient
  call bgClient.start(StartRequest)
  return success or failure with ConnectionFailure
```

**Sources:** [lib/features/connection/data/connection_repository.dart:81-86](), [lib/hiddifycore/hiddify_core_service.dart:139-191]()

### Connection Status Monitoring

Connection status is monitored through reactive streams that map core events to UI state:

```mermaid
graph LR
    subgraph "Native Core"
        CoreEvents["Core State Events<br/>CoreInfoResponse"]
    end
    
    subgraph "HiddifyCoreService"
        StatusListener["startListeningStatus()<br/>coreInfoListener()"]
        StatusController["BehaviorSubject<br/>statusController"]
    end
    
    subgraph "ConnectionRepository"
        WatchStatus["watchConnectionStatus()"]
        MapStatus["Map CoreStatus to<br/>ConnectionStatus"]
    end
    
    subgraph "UI Layer"
        Notifier["ConnectionNotifier"]
        Widget["UI Widgets<br/>Status Display"]
    end
    
    CoreEvents --> StatusListener
    StatusListener --> StatusController
    StatusController --> WatchStatus
    WatchStatus --> MapStatus
    MapStatus --> Notifier
    Notifier --> Widget
```

**Mapping:** `CoreStopped` → `Disconnected`, `CoreStarting` → `Connecting`, `CoreStarted` → `Connected`, `CoreStopping` → `Disconnecting`

**Sources:** [lib/features/connection/data/connection_repository.dart:69-77](), [lib/hiddifycore/hiddify_core_service.dart:425-463](), [lib/features/connection/notifier/connection_notifier.dart:26-64]()

### Platform-Specific Connection

Connection handling differs by platform through the `CoreInterface` abstraction:

| Platform | Implementation | Service Type | Method Channel |
|----------|---------------|--------------|----------------|
| **Android** | `CoreInterfaceMobile` | VPNService | `com.hiddify.app/method` |
| **iOS** | `CoreInterfaceMobile` | PacketTunnelProvider | `com.hiddify.app/method` |
| **Desktop** | `CoreInterfaceDesktop` | Direct FFI | None (direct library calls) |

**Android/iOS Mobile Flow:**
1. Call `methodChannel.invokeMethod("start", {...})` ([lib/hiddifycore/core_interface/core_interface_mobile.dart:108-114]())
2. Native code starts VPN service or network extension
3. Service starts background gRPC server on port 17079
4. Wait for gRPC port availability via `waitUntilPort()`
5. Return `CoreStarted` or error status

**Desktop Flow:**
1. FFI call to `setup()` with gRPC configuration ([lib/hiddifycore/core_interface/core_interface_desktop.dart:89-106]())
2. Core runs in-process with gRPC server on port 17078
3. Single channel used for both foreground and background clients
4. No separate service management needed

**Sources:** [lib/hiddifycore/core_interface/core_interface_mobile.dart:104-141](), [lib/hiddifycore/core_interface/core_interface_desktop.dart:69-122](), [lib/hiddifycore/core_interface/core_interface.dart:5-54]()

## Proxy System Feature

The proxy system manages outbound proxy selection, health monitoring, and URL testing. It provides real-time information about available proxies and their performance.

### Proxy Architecture

```mermaid
graph TB
    subgraph "HiddifyCoreService"
        WatchGroup["watchGroup()<br/>Single outbound group"]
        WatchActive["watchActiveGroups()<br/>Main outbound groups"]
        SelectOut["selectOutbound()<br/>Change active proxy"]
        URLTest["urlTest()<br/>Test proxy delay"]
    end
    
    subgraph "gRPC Streaming"
        OutboundStream["bgClient.outboundsInfo()<br/>ResponseStream"]
        MainStream["bgClient.mainOutboundsInfo()<br/>ResponseStream"]
        SelectRPC["bgClient.selectOutbound()<br/>SelectOutboundRequest"]
        TestRPC["bgClient.urlTest()<br/>UrlTestRequest"]
    end
    
    subgraph "Data Models"
        OutboundGroup["OutboundGroup<br/>tag, selected, items"]
        OutboundItem["Outbound<br/>tag, type, delay"]
    end
    
    subgraph "UI Consumers"
        ProxyWidget["Proxy Selection UI"]
        DelayDisplay["Delay Indicator"]
        ActiveProxy["Active Proxy Display"]
    end
    
    WatchGroup --> OutboundStream
    WatchActive --> MainStream
    
    OutboundStream --> OutboundGroup
    MainStream --> OutboundGroup
    OutboundGroup --> OutboundItem
    
    SelectOut --> SelectRPC
    URLTest --> TestRPC
    
    OutboundGroup --> ProxyWidget
    OutboundItem --> DelayDisplay
    OutboundGroup --> ActiveProxy
```

**Sources:** [lib/hiddifycore/hiddify_core_service.dart:267-306](), [lib/hiddifycore/hiddify_core_service.dart:321-352]()

### Outbound Groups and Selection

The proxy system organizes proxies into groups with selection strategies:

**OutboundGroup Structure:**
- `tag`: Group identifier (e.g., "proxy", "auto", "manual")
- `selected`: Currently active outbound tag in this group
- `items`: List of `Outbound` items available in this group
- `type`: Selection type (select, urltest, etc.)

**Proxy Selection Methods:**

1. **Watch Groups** ([lib/hiddifycore/hiddify_core_service.dart:267-285]())
   - `watchGroup()`: Returns stream of single first group
   - Used for simple proxy selection UI

2. **Watch Active Groups** ([lib/hiddifycore/hiddify_core_service.dart:287-306]())
   - `watchActiveGroups()`: Returns stream of main outbound groups
   - Caches latest groups in `latest` variable
   - Used for comprehensive proxy management

3. **Select Outbound** ([lib/hiddifycore/hiddify_core_service.dart:321-337]())
   - `selectOutbound(groupTag, outboundTag)`: Switch active proxy in a group
   - Sends `SelectOutboundRequest` to bgClient with 1-second timeout
   - Returns success or error response

**Sources:** [lib/hiddifycore/hiddify_core_service.dart:44](), [lib/hiddifycore/hiddify_core_service.dart:267-337]()

### URL Testing and Delay Measurement

URL testing measures proxy latency to determine connection quality:

**URL Test Process:**
```
urlTest(tag):
  1. Send UrlTestRequest with outbound tag to bgClient
  2. Core performs HTTP(S) request through specified outbound
  3. Measures round-trip time
  4. Updates outbound delay value
  5. Broadcasts updated OutboundGroup via outboundsInfo stream
```

**Implementation:** [lib/hiddifycore/hiddify_core_service.dart:339-352]()
```dart
TaskEither<String, Unit> urlTest(String tag) {
  return TaskEither(() async {
    final res = await core.bgClient.urlTest(UrlTestRequest(tag: tag));
    if (res.code != ResponseCode.OK) return left("${res.code} ${res.message}");
    return right(unit);
  });
}
```

**Test URL Configuration:**
- Default test URL configured in `ConfigOptions`
- Can be overridden per-profile via `connection-test-url` header
- Typical values: `https://www.gstatic.com/generate_204`, `https://cp.cloudflare.com`

**Sources:** [lib/hiddifycore/hiddify_core_service.dart:339-352](), [lib/features/profile/data/profile_parser.dart:34]()

### Proxy Information Flow

```mermaid
sequenceDiagram
    participant UI
    participant Provider as ProxyProvider
    participant HCS as HiddifyCoreService
    participant gRPC as bgClient
    participant Core as Libbox Core
    
    UI->>Provider: Watch proxy groups
    Provider->>HCS: watchActiveGroups()
    HCS->>gRPC: mainOutboundsInfo()
    
    loop Continuous Stream
        Core->>gRPC: OutboundGroup updates
        gRPC->>HCS: items list
        HCS->>Provider: Stream emission
        Provider->>UI: Update proxy list
    end
    
    UI->>Provider: Select proxy
    Provider->>HCS: selectOutbound(group, tag)
    HCS->>gRPC: SelectOutboundRequest
    gRPC->>Core: Switch active outbound
    Core-->>gRPC: Success
    gRPC-->>HCS: Response OK
    HCS-->>Provider: Success
    
    UI->>Provider: Test proxy
    Provider->>HCS: urlTest(tag)
    HCS->>gRPC: UrlTestRequest
    gRPC->>Core: Perform test
    Core->>Core: Measure delay
    Core->>gRPC: Updated OutboundGroup
    gRPC->>HCS: New delay value
    HCS->>Provider: Updated stream
    Provider->>UI: Display new delay
```

**Sources:** [lib/hiddifycore/hiddify_core_service.dart:287-352]()

## Core Feature Integration

All core features integrate through the `HiddifyCoreService` which orchestrates communication with the native Libbox core:

### Service Communication Architecture

```mermaid
graph TB
    subgraph "Feature Layer"
        PF["Profile Feature<br/>validateConfig()"]
        CF["Config Feature<br/>changeOptions()"]
        CNF["Connection Feature<br/>start/stop/restart()"]
        PRF["Proxy Feature<br/>selectOutbound/urlTest()"]
    end
    
    subgraph "HiddifyCoreService"
        Setup["setup()<br/>Initialize gRPC"]
        ChangeOpt["changeOptions()<br/>Apply settings"]
        Start["start()<br/>Begin service"]
        Stop["stop()<br/>End service"]
        Validate["validateConfigByPath()"]
        Select["selectOutbound()"]
        Test["urlTest()"]
        WatchS["watchStatus()"]
        WatchG["watchActiveGroups()"]
    end
    
    subgraph "CoreInterface"
        FG["fgClient<br/>Foreground gRPC"]
        BG["bgClient<br/>Background gRPC"]
    end
    
    subgraph "Native Core"
        FGCore["Foreground Core<br/>Port 17078"]
        BGCore["Background Core<br/>Port 17079/VPN"]
    end
    
    PF --> Validate
    CF --> ChangeOpt
    CNF --> Start
    CNF --> Stop
    PRF --> Select
    PRF --> Test
    
    Validate --> FG
    ChangeOpt --> FG
    ChangeOpt --> BG
    Start --> BG
    Stop --> BG
    Select --> BG
    Test --> BG
    WatchS --> BG
    WatchG --> BG
    
    FG --> FGCore
    BG --> BGCore
```

**Key Integration Points:**

1. **Profile Validation** uses foreground client for parsing without starting VPN
2. **Configuration Changes** apply to both clients to maintain consistency
3. **Connection Control** uses background client which controls VPN/service
4. **Proxy Operations** use background client as it manages active connections
5. **Status Monitoring** streams from background client for real-time updates

**Sources:** [lib/hiddifycore/hiddify_core_service.dart:32-568](), [lib/hiddifycore/core_interface/core_interface.dart:5-54]()

### Dual Client Architecture

The service maintains two gRPC clients for different purposes:

| Client | Purpose | Port (Mobile) | Port (Desktop) | Usage |
|--------|---------|---------------|----------------|-------|
| **fgClient** | Foreground operations | 17078 | 17078 | Config validation, parsing, WARP generation |
| **bgClient** | Background operations | 17079 | 17078 (same) | VPN service, connection control, status streaming |

**Platform Differences:**
- **Mobile** (Android/iOS): Separate processes, different ports, `fgClient != bgClient`
- **Desktop**: Single process, same port, `fgClient == bgClient` ([lib/hiddifycore/core_interface/core_interface.dart:29-32]())

**Sources:** [lib/hiddifycore/core_interface/core_interface_mobile.dart:31-32](), [lib/hiddifycore/core_interface/core_interface_desktop.dart:59](), [lib/hiddifycore/core_interface/core_interface.dart:5-54]()

### Error Handling Across Features

All core features use functional error handling with `TaskEither` from fpdart:

**Common Failure Types:**
- `ProfileFailure` - Profile operations (parsing, validation, storage)
- `ConnectionFailure` - Connection lifecycle errors
- `ConfigOptionFailure` - Configuration errors (referenced but not shown)

**Error Propagation Example:**
```
connect() flow:
  ProfileRepository.getById()
    ↓ Either<ProfileFailure, Profile>
  ConnectionRepository.applyConfigOption()
    ↓ TaskEither<ConnectionFailure, Unit>
  HiddifyCoreService.start()
    ↓ TaskEither<ConnectionFailure, Unit>
  UI notification
```

**Sources:** [lib/features/profile/data/profile_repository.dart:20-37](), [lib/features/connection/data/connection_repository.dart:18-26](), [lib/features/connection/notifier/connection_notifier.dart:127-159]()

---

This completes the core features overview. For detailed implementation of each subsystem, see:
- Configuration System details: [Configuration System](#4.1)
- Profile Management details: [Profile Management](#4.2)
- Connection Management details: [Connection Management](#4.3)
- Proxy System details: [Proxy System](#4.4)

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/core/preferences/preferences_migration.dart](lib/core/preferences/preferences_migration.dart)
- [lib/core/router/bottom_sheets/widgets/quick_settings_modal.dart](lib/core/router/bottom_sheets/widgets/quick_settings_modal.dart)
- [lib/features/app/widget/app.dart](lib/features/app/widget/app.dart)
- [lib/features/settings/data/config_option_repository.dart](lib/features/settings/data/config_option_repository.dart)
- [lib/features/settings/overview/sections/dns_options_page.dart](lib/features/settings/overview/sections/dns_options_page.dart)
- [lib/features/settings/overview/sections/general_page.dart](lib/features/settings/overview/sections/general_page.dart)
- [lib/features/settings/overview/sections/inbound_options_page.dart](lib/features/settings/overview/sections/inbound_options_page.dart)
- [lib/features/settings/overview/sections/route_options_page.dart](lib/features/settings/overview/sections/route_options_page.dart)
- [lib/features/settings/overview/sections/tls_tricks_page.dart](lib/features/settings/overview/sections/tls_tricks_page.dart)
- [lib/features/settings/overview/sections/warp_options_page.dart](lib/features/settings/overview/sections/warp_options_page.dart)
- [lib/features/settings/overview/settings_page.dart](lib/features/settings/overview/settings_page.dart)
- [lib/features/settings/widget/preference_tile.dart](lib/features/settings/widget/preference_tile.dart)
- [lib/singbox/model/singbox_config_enum.dart](lib/singbox/model/singbox_config_enum.dart)
- [lib/singbox/model/singbox_config_option.dart](lib/singbox/model/singbox_config_option.dart)

</details>



The Configuration System manages all user-configurable settings that control the behavior of the Hiddify proxy core. This includes service modes, DNS configuration, routing rules, network parameters, and advanced features like TLS fragmentation and WARP integration. The system uses a preference-based architecture with strong typing and validation, persisting settings to SharedPreferences and exposing them through Riverpod providers.

For information about how profiles are managed and imported, see [Profile Management](#4.2). For details on how the core service consumes these configurations, see [Core Service Layer](#2.2).

## System Architecture

The configuration system consists of three main layers: individual preference notifiers that manage single settings, a repository that aggregates these into a complete configuration object, and UI components that provide user interaction.

### Configuration Flow

```mermaid
graph TB
    subgraph "UI Layer"
        SettingsPage["SettingsPage"]
        InboundOptionsPage["InboundOptionsPage"]
        DnsOptionsPage["DnsOptionsPage"]
        RouteOptionsPage["RouteOptionsPage"]
        TlsTricksPage["TlsTricksPage"]
        WarpOptionsPage["WarpOptionsPage"]
    end
    
    subgraph "Preferences Layer"
        ConfigOptions["ConfigOptions<br/>Static preference definitions"]
        serviceMode["serviceMode<br/>PreferencesNotifier"]
        remoteDnsAddress["remoteDnsAddress<br/>PreferencesNotifier"]
        enableWarp["enableWarp<br/>PreferencesNotifier"]
        morePrefs["...60+ more<br/>PreferencesNotifiers"]
    end
    
    subgraph "Repository Layer"
        ConfigOptionRepository["ConfigOptionRepository"]
        singboxConfigOptions["singboxConfigOptions<br/>Provider"]
    end
    
    subgraph "Core Integration"
        SingboxConfigOption["SingboxConfigOption<br/>Immutable config model"]
        HiddifyCoreService["HiddifyCoreService"]
    end
    
    subgraph "Persistence"
        SharedPreferences["SharedPreferences"]
    end
    
    SettingsPage --> InboundOptionsPage
    SettingsPage --> DnsOptionsPage
    SettingsPage --> RouteOptionsPage
    SettingsPage --> TlsTricksPage
    SettingsPage --> WarpOptionsPage
    
    InboundOptionsPage --> serviceMode
    DnsOptionsPage --> remoteDnsAddress
    WarpOptionsPage --> enableWarp
    
    serviceMode --> ConfigOptions
    remoteDnsAddress --> ConfigOptions
    enableWarp --> ConfigOptions
    morePrefs --> ConfigOptions
    
    ConfigOptions --> SharedPreferences
    ConfigOptions --> singboxConfigOptions
    
    singboxConfigOptions --> SingboxConfigOption
    ConfigOptionRepository --> SingboxConfigOption
    
    SingboxConfigOption --> HiddifyCoreService
```

**Sources:** [lib/features/settings/data/config_option_repository.dart:18-479](), [lib/features/settings/overview/settings_page.dart:25-200](), [lib/singbox/model/singbox_config_option.dart:13-64]()

## PreferencesNotifier Pattern

All configuration options use the `PreferencesNotifier` pattern, which provides type-safe preference management with validation, default values, and automatic persistence.

### PreferencesNotifier Structure

Each configuration option is defined as a static field in the `ConfigOptions` class using `PreferencesNotifier.create()`:

```mermaid
graph LR
    subgraph "PreferencesNotifier Definition"
        Key["Key: String<br/>'service-mode'"]
        DefaultValue["Default Value<br/>ServiceMode.defaultMode"]
        Mappers["Type Mappers<br/>mapFrom/mapTo"]
        Validator["Validator Function<br/>Optional"]
        PossibleValues["Possible Values<br/>Optional"]
    end
    
    subgraph "Runtime"
        SharedPrefs["SharedPreferences<br/>Persisted value"]
        Provider["Riverpod Provider<br/>Reactive state"]
    end
    
    Key --> SharedPrefs
    DefaultValue --> Provider
    Mappers --> SharedPrefs
    Mappers --> Provider
    Validator --> Provider
    PossibleValues --> Provider
```

**Sources:** [lib/features/settings/data/config_option_repository.dart:19-24]()

### Configuration Categories

The configuration system organizes settings into logical groups:

| Category | Purpose | Key Options |
|----------|---------|-------------|
| Service Mode | Controls how traffic is proxied | `serviceMode`, `enableTun`, `setSystemProxy` |
| DNS | DNS resolution strategies | `remoteDnsAddress`, `directDnsAddress`, domain strategies |
| Routing | Traffic routing rules | `region`, `blockAds`, `ipv6Mode`, `resolveDestination` |
| Inbound | Local proxy ports and settings | `mixedPort`, `tunImplementation`, `strictRoute`, `mtu` |
| TLS Tricks | TLS fragmentation and obfuscation | `enableTlsFragment`, `tlsFragmentSize`, `mixedSniCase` |
| Mux | Connection multiplexing | `enableMux`, `muxProtocol`, `muxMaxStreams` |
| WARP | Cloudflare WARP integration | `enableWarp`, `warpDetourMode`, `warpLicenseKey` |

**Sources:** [lib/features/settings/data/config_option_repository.dart:18-350]()

## SingboxConfigOption Model

The `SingboxConfigOption` class is an immutable data model that represents the complete configuration passed to the sing-box core. It is generated by aggregating all individual preferences.

### Configuration Model Structure

```mermaid
graph TB
    subgraph "SingboxConfigOption"
        CoreSettings["Core Settings<br/>region, logLevel, executeConfigAsIs"]
        NetworkSettings["Network Settings<br/>ipv6Mode, resolveDestination"]
        DnsConfig["DNS Configuration<br/>remoteDnsAddress, directDnsAddress<br/>domain strategies, enableFakeDns"]
        InboundConfig["Inbound Configuration<br/>mixedPort, tproxyPort, directPort<br/>tunImplementation, mtu, strictRoute"]
        ProxySettings["Proxy Settings<br/>enableTun, enableTunService<br/>setSystemProxy"]
        RoutingConfig["Routing Configuration<br/>blockAds, bypassLan, rules[]"]
        AdvancedFeatures["Advanced Features<br/>mux: SingboxMuxOption<br/>tlsTricks: SingboxTlsTricks<br/>warp: SingboxWarpOption<br/>warp2: SingboxWarpOption"]
        TestingConfig["Testing Configuration<br/>connectionTestUrl, urlTestInterval<br/>enableClashApi, clashApiPort"]
    end
    
    SingboxConfigOption --> CoreSettings
    SingboxConfigOption --> NetworkSettings
    SingboxConfigOption --> DnsConfig
    SingboxConfigOption --> InboundConfig
    SingboxConfigOption --> ProxySettings
    SingboxConfigOption --> RoutingConfig
    SingboxConfigOption --> AdvancedFeatures
    SingboxConfigOption --> TestingConfig
```

**Sources:** [lib/singbox/model/singbox_config_option.dart:14-64]()

### Nested Configuration Objects

The model includes three complex nested objects for advanced features:

| Object | Fields | Purpose |
|--------|--------|---------|
| `SingboxMuxOption` | `enable`, `padding`, `maxStreams`, `protocol` | Configure connection multiplexing |
| `SingboxTlsTricks` | `enableFragment`, `fragmentSize`, `fragmentSleep`, `mixedSniCase`, `enablePadding`, `paddingSize` | TLS obfuscation techniques |
| `SingboxWarpOption` | `enable`, `mode`, `wireguardConfig`, `licenseKey`, `cleanIp`, `cleanPort`, noise parameters | WARP/WireGuard integration |

**Sources:** [lib/singbox/model/singbox_config_option.dart:66-113]()

## Service Modes

Service modes determine how traffic is intercepted and proxied. The available modes depend on the platform.

### Service Mode Architecture

```mermaid
graph TB
    subgraph "ServiceMode Enum"
        Proxy["proxy<br/>Manual proxy settings"]
        SystemProxy["systemProxy<br/>System-wide proxy"]
        Tun["tun<br/>VPN/TUN device"]
        TunService["tunService<br/>VPN service (Linux/Windows)"]
    end
    
    subgraph "Platform Support"
        Windows["Windows<br/>All 4 modes"]
        Linux["Linux<br/>All 4 modes"]
        macOS["macOS<br/>proxy, systemProxy, tun"]
        Mobile["Android/iOS<br/>proxy, tun"]
    end
    
    subgraph "Implementation"
        ProxyImpl["Local proxy server<br/>SOCKS/HTTP on mixedPort"]
        SystemProxyImpl["System proxy API<br/>OS integration"]
        TunImpl["TUN device<br/>Kernel-level routing"]
        VpnServiceImpl["VPNService/PacketTunnel<br/>Platform service"]
    end
    
    Proxy --> ProxyImpl
    SystemProxy --> SystemProxyImpl
    Tun --> TunImpl
    TunService --> VpnServiceImpl
    
    Windows --> Proxy
    Windows --> SystemProxy
    Windows --> Tun
    Windows --> TunService
    
    Linux --> Proxy
    Linux --> SystemProxy
    Linux --> Tun
    Linux --> TunService
    
    macOS --> Proxy
    macOS --> SystemProxy
    macOS --> Tun
    
    Mobile --> Proxy
    Mobile --> Tun
```

**Sources:** [lib/singbox/model/singbox_config_enum.dart:8-50]()

### Default Service Mode Selection

The default service mode is determined by the platform:
- Desktop platforms: `systemProxy` mode
- Mobile platforms: `tun` mode

**Sources:** [lib/singbox/model/singbox_config_enum.dart:18]()

## DNS Configuration

DNS settings control how domain names are resolved, with separate configurations for tunneled traffic (remote DNS) and direct traffic (direct DNS).

### DNS Configuration Model

```mermaid
graph TB
    subgraph "Remote DNS Configuration"
        RemoteDns["remoteDnsAddress<br/>Default: tcp://8.8.8.8"]
        RemoteStrategy["remoteDnsDomainStrategy<br/>IPv4/IPv6 preference"]
    end
    
    subgraph "Direct DNS Configuration"
        DirectDns["directDnsAddress<br/>Default: udp://1.1.1.1"]
        DirectStrategy["directDnsDomainStrategy<br/>IPv4/IPv6 preference"]
    end
    
    subgraph "DNS Features"
        FakeDns["enableFakeDns<br/>Fake DNS for routing"]
        IndependentCache["independentDnsCache<br/>Separate DNS cache"]
    end
    
    subgraph "Domain Strategy Options"
        Auto["auto: ''<br/>Automatic selection"]
        PreferIPv6["preferIpv6: 'prefer_ipv6'"]
        PreferIPv4["preferIpv4: 'prefer_ipv4'"]
        IPv4Only["ipv4Only: 'ipv4_only'"]
        IPv6Only["ipv6Only: 'ipv6_only'"]
    end
    
    RemoteDns --> RemoteStrategy
    DirectDns --> DirectStrategy
    
    RemoteStrategy --> Auto
    RemoteStrategy --> PreferIPv6
    RemoteStrategy --> PreferIPv4
    RemoteStrategy --> IPv4Only
    RemoteStrategy --> IPv6Only
```

**Sources:** [lib/features/settings/data/config_option_repository.dart:50-97](), [lib/singbox/model/singbox_config_enum.dart:72-90]()

### Supported DNS Protocols

The system supports multiple DNS protocols:
- UDP: `udp://1.1.1.1`
- TCP: `tcp://8.8.8.8`
- HTTPS (DoH): `https://dns.cloudflare.com/dns-query`
- Local: `local` (system resolver)

**Sources:** [lib/features/settings/data/config_option_repository.dart:53-63](), [lib/features/settings/data/config_option_repository.dart:77-87]()

## Routing and IPv6 Configuration

Routing settings determine how traffic is classified and routed, including region-specific rules and IPv6 handling.

### IPv6 Mode Configuration

```mermaid
graph LR
    subgraph "IPv6Mode Enum"
        Disable["disable: ipv4_only<br/>IPv4 only, disable IPv6"]
        Enable["enable: prefer_ipv4<br/>Both, prefer IPv4"]
        Prefer["prefer: prefer_ipv6<br/>Both, prefer IPv6"]
        Only["only: ipv6_only<br/>IPv6 only"]
    end
    
    subgraph "Routing Behavior"
        IPv4Traffic["IPv4 Traffic"]
        IPv6Traffic["IPv6 Traffic"]
        DualStack["Dual Stack Connections"]
    end
    
    Disable --> IPv4Traffic
    Enable --> IPv4Traffic
    Enable --> DualStack
    Prefer --> IPv6Traffic
    Prefer --> DualStack
    Only --> IPv6Traffic
```

**Sources:** [lib/singbox/model/singbox_config_enum.dart:52-69]()

### Routing Options

| Option | Type | Default | Purpose |
|--------|------|---------|---------|
| `region` | `Region` enum | `Region.other` | Geographic region for routing rules |
| `blockAds` | `bool` | `false` | Block advertising domains |
| `bypassLan` | `bool` | `false` | Bypass LAN addresses |
| `resolveDestination` | `bool` | `false` | Resolve destination before connecting |
| `ipv6Mode` | `IPv6Mode` enum | `IPv6Mode.disable` | IPv6 handling strategy |

**Sources:** [lib/features/settings/data/config_option_repository.dart:26-48]()

## Inbound Configuration

Inbound settings control how the local proxy listens for connections and handles traffic interception.

### Port Configuration

```mermaid
graph TB
    subgraph "Inbound Ports"
        MixedPort["mixedPort: 12334<br/>SOCKS/HTTP combined"]
        TproxyPort["tproxyPort: 12335<br/>Transparent proxy (Linux)"]
        RedirectPort["redirectPort: 12336<br/>Redirect proxy (Linux/macOS)"]
        DirectPort["directPort: 12337<br/>Direct DNS resolver"]
    end
    
    subgraph "TUN Configuration"
        TunImpl["tunImplementation<br/>gvisor/system/mixed"]
        MTU["mtu: 9000<br/>Maximum transmission unit"]
        StrictRoute["strictRoute: true<br/>Strict routing rules"]
    end
    
    subgraph "Network Options"
        AllowLan["allowConnectionFromLan<br/>Allow LAN connections"]
        ClashApi["enableClashApi: true<br/>clashApiPort: 16756"]
    end
    
    MixedPort --> AllowLan
    TunImpl --> MTU
    TunImpl --> StrictRoute
```

**Sources:** [lib/features/settings/data/config_option_repository.dart:99-162]()

### TUN Implementation Modes

| Mode | Description | Use Case |
|------|-------------|----------|
| `gvisor` | Go-based userspace network stack | Default, most compatible |
| `system` | System TUN driver | Better performance, may require privileges |
| `mixed` | Hybrid approach | Platform-dependent optimization |

**Sources:** [lib/singbox/model/singbox_config_enum.dart:92-102]()

## Advanced Features

### TLS Tricks Configuration

TLS tricks provide traffic obfuscation techniques to bypass deep packet inspection.

```mermaid
graph TB
    subgraph "TLS Fragmentation"
        EnableFragment["enableTlsFragment<br/>Enable fragmentation"]
        FragmentSize["tlsFragmentSize<br/>OptionalRange(10-30)"]
        FragmentSleep["tlsFragmentSleep<br/>OptionalRange(2-8) ms"]
    end
    
    subgraph "TLS Obfuscation"
        MixedSniCase["enableTlsMixedSniCase<br/>Randomize SNI case"]
        EnablePadding["enableTlsPadding<br/>Enable padding"]
        PaddingSize["tlsPaddingSize<br/>OptionalRange(1-1500)"]
    end
    
    EnableFragment --> FragmentSize
    EnableFragment --> FragmentSleep
    EnablePadding --> PaddingSize
```

**Sources:** [lib/features/settings/data/config_option_repository.dart:174-199](), [lib/singbox/model/singbox_config_option.dart:100-113]()

### Mux Configuration

Multiplexing combines multiple connections into a single encrypted stream.

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `enable` | `bool` | `false` | Enable multiplexing |
| `padding` | `bool` | `false` | Add padding to streams |
| `maxStreams` | `int` | `8` | Maximum concurrent streams |
| `protocol` | `MuxProtocol` | `h2mux` | Mux protocol (h2mux, smux, yamux) |

**Sources:** [lib/features/settings/data/config_option_repository.dart:201-216](), [lib/singbox/model/singbox_config_option.dart:87-98]()

### WARP Integration

WARP integration allows routing traffic through Cloudflare's WARP service using WireGuard.

```mermaid
graph TB
    subgraph "WARP Configuration"
        Enable["enableWarp<br/>Enable WARP"]
        DetourMode["warpDetourMode"]
        LicenseKey["warpLicenseKey<br/>WARP+ license"]
        WireguardConfig["warpWireguardConfig<br/>Generated config"]
    end
    
    subgraph "Detour Modes"
        ProxyOverWarp["proxyOverWarp<br/>Proxy -> WARP -> Internet"]
        WarpOverProxy["warpOverProxy<br/>WARP -> Proxy -> Internet"]
    end
    
    subgraph "Network Settings"
        CleanIp["warpCleanIp: 'auto'<br/>Endpoint IP"]
        Port["warpPort: 0<br/>Endpoint port"]
    end
    
    subgraph "Noise Parameters"
        NoiseCount["warpNoise<br/>OptionalRange(1-3)"]
        NoiseMode["warpNoiseMode: 'm4'"]
        NoiseDelay["warpNoiseDelay<br/>OptionalRange(10-30)"]
        NoiseSize["warpNoiseSize<br/>OptionalRange(10-30)"]
    end
    
    Enable --> DetourMode
    DetourMode --> ProxyOverWarp
    DetourMode --> WarpOverProxy
    Enable --> LicenseKey
    Enable --> WireguardConfig
    Enable --> CleanIp
    Enable --> Port
    Enable --> NoiseCount
    NoiseCount --> NoiseMode
    NoiseCount --> NoiseDelay
    NoiseCount --> NoiseSize
```

**Sources:** [lib/features/settings/data/config_option_repository.dart:218-267](), [lib/singbox/model/singbox_config_option.dart:66-85](), [lib/singbox/model/singbox_config_enum.dart:106-124]()

### WARP Dual Configuration

The system supports two independent WARP configurations (`warp` and `warp2`) for advanced routing scenarios:

**Sources:** [lib/features/settings/data/config_option_repository.dart:228-266](), [lib/singbox/model/singbox_config_option.dart:54-55]()

## Configuration Repository

The `ConfigOptionRepository` class provides high-level operations for working with the complete configuration.

### Repository Operations

```mermaid
graph LR
    subgraph "ConfigOptionRepository Methods"
        FullOptions["fullOptions()<br/>Get complete config"]
        FullOptionsOverrided["fullOptionsOverrided(override)<br/>Apply profile override"]
    end
    
    subgraph "Data Sources"
        GetConfigOptions["_getConfigOptions()<br/>Function pointer"]
        ProfileParser["ProfileParser.applyProfileOverride()<br/>Merge override JSON"]
    end
    
    subgraph "Return Types"
        Either["Either<br/>ConfigOptionFailure | SingboxConfigOption"]
    end
    
    FullOptions --> GetConfigOptions
    FullOptionsOverrided --> GetConfigOptions
    FullOptionsOverrided --> ProfileParser
    
    GetConfigOptions --> Either
    ProfileParser --> Either
```

**Sources:** [lib/features/settings/data/config_option_repository.dart:482-499]()

### Configuration Generation

The `singboxConfigOptions` provider aggregates all individual preferences into a complete `SingboxConfigOption`:

1. Watches all 60+ individual preference providers
2. Resolves derived values (e.g., `enableTun` from `serviceMode`)
3. Constructs nested objects (`SingboxMuxOption`, `SingboxTlsTricks`, `SingboxWarpOption`)
4. Returns immutable configuration object

**Sources:** [lib/features/settings/data/config_option_repository.dart:351-479]()

## Configuration Persistence

### Persistence Strategy

```mermaid
graph TB
    subgraph "Preference Storage"
        PreferencesNotifier["PreferencesNotifier<T, P>"]
        TypeMappers["mapFrom: P -> T<br/>mapTo: T -> P"]
    end
    
    subgraph "SharedPreferences Layer"
        StringPref["String preference"]
        IntPref["Int preference"]
        BoolPref["Bool preference"]
    end
    
    subgraph "Application Types"
        EnumType["Enum (ServiceMode, IPv6Mode)"]
        ComplexType["Complex (OptionalRange, Duration)"]
        PrimitiveType["Primitive (String, int, bool)"]
    end
    
    PreferencesNotifier --> TypeMappers
    TypeMappers --> StringPref
    TypeMappers --> IntPref
    TypeMappers --> BoolPref
    
    StringPref --> EnumType
    StringPref --> ComplexType
    IntPref --> ComplexType
    BoolPref --> PrimitiveType
    
    EnumType --> PreferencesNotifier
    ComplexType --> PreferencesNotifier
    PrimitiveType --> PreferencesNotifier
```

**Sources:** [lib/features/settings/data/config_option_repository.dart:19-24](), [lib/features/settings/data/config_option_repository.dart:149-154]()

### Preference Migration

The system includes a migration mechanism for handling preference format changes across versions:

```mermaid
graph LR
    subgraph "Migration Process"
        CheckVersion["Check preferences_version"]
        MigrationSteps["Run migration steps"]
        UpdateVersion["Update version"]
    end
    
    subgraph "Version 1 Migrations"
        ServiceModeRename["service-mode:<br/>tun -> vpn"]
        IPv6Rename["ipv6-mode:<br/>disable -> ipv4_only"]
        DnsStrategyRename["domain-dns-strategy -><br/>dns-domain-strategy"]
        RemoveObsolete["Remove obsolete keys"]
    end
    
    CheckVersion --> MigrationSteps
    MigrationSteps --> ServiceModeRename
    MigrationSteps --> IPv6Rename
    MigrationSteps --> DnsStrategyRename
    MigrationSteps --> RemoveObsolete
    MigrationSteps --> UpdateVersion
```

**Sources:** [lib/core/preferences/preferences_migration.dart:11-109]()

## Import and Export

The configuration system supports importing and exporting settings for backup and sharing.

### Import/Export Operations

| Operation | Source/Destination | Privacy |
|-----------|-------------------|---------|
| Import from Clipboard | System clipboard | Full |
| Import from File | JSON file picker | Full |
| Export to Clipboard (Anonymous) | System clipboard | Excludes private keys |
| Export to File (Anonymous) | JSON file save | Excludes private keys |
| Export to Clipboard (All) | System clipboard | Includes private keys |
| Export to File (All) | JSON file save | Includes private keys |

**Sources:** [lib/features/settings/overview/settings_page.dart:62-126]()

### Private Preferences

Certain sensitive preferences are excluded from anonymous exports:

```
warp.license-key
warp.access-token
warp.account-id
warp.wireguard-config
warp2.license-key
warp2.access-token
warp2.account-id
warp2.wireguard-config
```

**Sources:** [lib/features/settings/data/config_option_repository.dart:281-290]()

## Configuration Validation

Each preference can define validation rules that are checked before accepting new values.

### Validation Examples

```mermaid
graph TB
    subgraph "Port Validation"
        PortValue["Port: int"]
        PortValidator["isPort(value.toString())"]
        PortRange["Valid: 1-65535"]
    end
    
    subgraph "URL Validation"
        UrlValue["Connection Test URL: String"]
        UrlValidator["value.isNotBlank && isUrl(value)"]
        UrlFormat["Valid HTTP/HTTPS URL"]
    end
    
    subgraph "DNS Address Validation"
        DnsValue["DNS Address: String"]
        DnsValidator["value.isNotBlank"]
        DnsFormat["Non-empty string"]
    end
    
    subgraph "Streams Validation"
        StreamsValue["Max Streams: int"]
        StreamsValidator["value > 0"]
        StreamsRange["Must be positive"]
    end
    
    PortValue --> PortValidator
    PortValidator --> PortRange
    
    UrlValue --> UrlValidator
    UrlValidator --> UrlFormat
    
    DnsValue --> DnsValidator
    DnsValidator --> DnsFormat
    
    StreamsValue --> StreamsValidator
    StreamsValidator --> StreamsRange
```

**Sources:** [lib/features/settings/data/config_option_repository.dart:102-147](), [lib/features/settings/data/config_option_repository.dart:208]()

## UI Integration

Configuration settings are exposed through multiple UI pages organized by category.

### Settings Page Hierarchy

```mermaid
graph TB
    SettingsPage["SettingsPage<br/>Main settings hub"]
    
    GeneralPage["GeneralPage<br/>App behavior, logging"]
    RouteOptionsPage["RouteOptionsPage<br/>Region, IPv6, ads"]
    DnsOptionsPage["DnsOptionsPage<br/>DNS servers, strategies"]
    InboundOptionsPage["InboundOptionsPage<br/>Service mode, ports"]
    TlsTricksPage["TlsTricksPage<br/>TLS obfuscation"]
    WarpOptionsPage["WarpOptionsPage<br/>WARP configuration"]
    
    QuickSettingsModal["QuickSettingsModal<br/>Quick service mode toggle"]
    
    SettingsPage --> GeneralPage
    SettingsPage --> RouteOptionsPage
    SettingsPage --> DnsOptionsPage
    SettingsPage --> InboundOptionsPage
    SettingsPage --> TlsTricksPage
    SettingsPage --> WarpOptionsPage
    
    QuickSettingsModal -.Quick access.-> InboundOptionsPage
    QuickSettingsModal -.Quick access.-> WarpOptionsPage
```

**Sources:** [lib/features/settings/overview/settings_page.dart:25-200](), [lib/core/router/bottom_sheets/widgets/quick_settings_modal.dart:10-80]()

### Preference Widgets

The UI uses two generic preference widgets for consistent interaction:

| Widget | Purpose | Features |
|--------|---------|----------|
| `ValuePreferenceWidget<T>` | Edit text/numeric values | Input validation, formatting, reset to default |
| `ChoicePreferenceWidget<T>` | Select from predefined options | Picker dialog, custom presentation, reset to default |

**Sources:** [lib/features/settings/widget/preference_tile.dart:8-113]()

---

# Page: Profile Management

# Profile Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/core/router/dialog/widgets/custom_alert_dialog.dart](lib/core/router/dialog/widgets/custom_alert_dialog.dart)
- [lib/features/common/custom_text_scroll.dart](lib/features/common/custom_text_scroll.dart)
- [lib/features/connection/model/connection_failure.dart](lib/features/connection/model/connection_failure.dart)
- [lib/features/per_app_proxy/data/app_proxy_data_source.dart](lib/features/per_app_proxy/data/app_proxy_data_source.dart)
- [lib/features/per_app_proxy/data/selected_data_provider.dart](lib/features/per_app_proxy/data/selected_data_provider.dart)
- [lib/features/profile/add/add_profile_modal.dart](lib/features/profile/add/add_profile_modal.dart)
- [lib/features/profile/add/model/free_profiles_model.dart](lib/features/profile/add/model/free_profiles_model.dart)
- [lib/features/profile/add/widgets/fix_btns.dart](lib/features/profile/add/widgets/fix_btns.dart)
- [lib/features/profile/add/widgets/free_btn.dart](lib/features/profile/add/widgets/free_btn.dart)
- [lib/features/profile/add/widgets/free_btns.dart](lib/features/profile/add/widgets/free_btns.dart)
- [lib/features/profile/add/widgets/loading.dart](lib/features/profile/add/widgets/loading.dart)
- [lib/features/profile/add/widgets/nav_bar.dart](lib/features/profile/add/widgets/nav_bar.dart)
- [lib/features/profile/data/profile_data_mapper.dart](lib/features/profile/data/profile_data_mapper.dart)
- [lib/features/profile/data/profile_data_providers.dart](lib/features/profile/data/profile_data_providers.dart)
- [lib/features/profile/data/profile_data_source.dart](lib/features/profile/data/profile_data_source.dart)
- [lib/features/profile/data/profile_parser.dart](lib/features/profile/data/profile_parser.dart)
- [lib/features/profile/data/profile_repository.dart](lib/features/profile/data/profile_repository.dart)
- [lib/features/profile/details/json_editor.dart](lib/features/profile/details/json_editor.dart)
- [lib/features/profile/details/profile_details_notifier.dart](lib/features/profile/details/profile_details_notifier.dart)
- [lib/features/profile/details/profile_details_page.dart](lib/features/profile/details/profile_details_page.dart)
- [lib/features/profile/details/profile_details_state.dart](lib/features/profile/details/profile_details_state.dart)
- [lib/features/profile/model/profile_entity.dart](lib/features/profile/model/profile_entity.dart)
- [lib/features/profile/notifier/active_profile_notifier.dart](lib/features/profile/notifier/active_profile_notifier.dart)
- [lib/features/profile/notifier/profile_notifier.dart](lib/features/profile/notifier/profile_notifier.dart)
- [lib/features/profile/widget/profile_tile_main.dart](lib/features/profile/widget/profile_tile_main.dart)

</details>



## Overview

The Profile Management system handles the lifecycle of proxy configuration profiles in Hiddify. This includes adding profiles from various sources (URLs, QR codes, clipboard, manual input), storing profile metadata and configuration files, validating configurations, updating remote subscriptions, and managing the active profile selection.

For information about how profiles are used during connection establishment, see [Connection Management](#4.3). For details on configuration options that can be applied to profiles, see [Configuration System](#4.1).

## Profile Types and Data Model

Hiddify supports two distinct profile types, modeled as a sealed union in the `ProfileEntity` class:

```mermaid
classDiagram
    class ProfileEntity {
        <<sealed>>
        +String id
        +bool active
        +String name
        +DateTime lastUpdate
        +Map populatedHeaders
        +String profileOverride
        +UserOverride userOverride
    }
    
    class RemoteProfileEntity {
        +String url
        +ProfileOptions options
        +SubscriptionInfo subInfo
    }
    
    class LocalProfileEntity {
    }
    
    class UserOverride {
        +String name
        +bool isAutoUpdateDisable
        +int updateInterval
        +bool enableWarp
        +bool enableFragment
    }
    
    class SubscriptionInfo {
        +int upload
        +int download
        +int total
        +DateTime expire
        +String webPageUrl
        +String supportUrl
    }
    
    class ProfileOptions {
        +Duration updateInterval
    }
    
    ProfileEntity <|-- RemoteProfileEntity
    ProfileEntity <|-- LocalProfileEntity
    RemoteProfileEntity --> ProfileOptions
    RemoteProfileEntity --> SubscriptionInfo
    ProfileEntity --> UserOverride
```

**Sources:** [lib/features/profile/model/profile_entity.dart:12-38]()

### UserOverride

The `UserOverride` class allows users to customize profile behavior without modifying the original configuration. Fields include:
- `name`: Custom profile name
- `isAutoUpdateDisable`: Disable automatic subscription updates
- `updateInterval`: Custom update interval in hours
- `enableWarp`: Force enable WARP over proxies
- `enableFragment`: Force enable TLS fragmentation

**Sources:** [lib/features/profile/model/profile_entity.dart:69-106]()

### SubscriptionInfo

For remote profiles, `SubscriptionInfo` tracks bandwidth and expiration data extracted from subscription headers:
- Traffic metrics: `upload`, `download`, `total`
- `expire`: Subscription expiration date
- Support links: `webPageUrl`, `supportUrl`

**Sources:** [lib/features/profile/model/profile_entity.dart:45-67]()

## Profile Addition Flow

```mermaid
flowchart TD
    User[User Initiates Add Profile]
    
    User --> Modal[AddProfileModal]
    
    Modal --> Options{Add Method}
    
    Options -->|QR Code| QRScanner[QR Scanner Dialog]
    Options -->|Clipboard| ClipboardRead[Read Clipboard]
    Options -->|Manual| ManualForm[AddProfileManual Form]
    Options -->|Free Profile| FreeList[FreeProfilesNotifier]
    
    QRScanner --> Parse[LinkParser.parse]
    ClipboardRead --> Parse
    ManualForm --> Parse
    FreeList --> Parse
    
    Parse --> Notifier[AddProfileNotifier]
    
    Notifier --> Detect{URL or Content?}
    
    Detect -->|URL| Remote[ProfileRepository.upsertRemote]
    Detect -->|Content| Local[ProfileRepository.addLocal]
    
    Remote --> ParserRemote[ProfileParser.addRemote]
    Local --> ParserLocal[ProfileParser.addLocal]
    
    ParserRemote --> Download[Download via HTTP]
    Download --> Expand[expandRemoteLinesInParallel]
    ParserLocal --> TempFile[Write to temp file]
    Expand --> Headers[populateHeaders]
    TempFile --> Headers
    
    Headers --> Parse2[ProfileParser.parse]
    Parse2 --> Validate[validateConfig]
    
    Validate --> Insert[ProfileDataSource.insert]
    Insert --> MoveTempFile[Move temp file to permanent location]
    MoveTempFile --> Success[Success Notification]
```

**Sources:** [lib/features/profile/add/add_profile_modal.dart:15-48](), [lib/features/profile/notifier/profile_notifier.dart:63-114](), [lib/features/profile/data/profile_repository.dart:127-201]()

### Add Profile Modal

The `AddProfileModal` widget provides the entry point for adding profiles. It manages loading states and delegates to either `AddProfileOptions` or `AddProfileManual` based on user selection:

| Component | Purpose | Key Provider |
|-----------|---------|--------------|
| `AddProfileModal` | Root modal widget | `addProfileNotifierProvider` |
| `AddProfileOptions` | Shows quick add buttons + free profiles | `freeSwitchNotifierProvider` |
| `AddProfileManual` | Manual form with URL and options | `addProfilePageNotifierProvider` |
| `FixBtns` | QR/Clipboard/Manual buttons | N/A |
| `FreeBtns` | Grid of curated free profiles | `freeProfilesNotifierProvider` |

**Sources:** [lib/features/profile/add/add_profile_modal.dart](), [lib/features/profile/add/widgets/fix_btns.dart](), [lib/features/profile/add/widgets/free_btns.dart]()

### Profile Parsing

The `ProfileParser` class handles the complex task of parsing and extracting metadata from profile content and HTTP headers:

**Header Extraction Hierarchy** (for profile name):
1. `UserOverride.name` (user-provided)
2. `profile-title` HTTP header (supports base64 encoding)
3. `content-disposition` header (filename extraction)
4. URL fragment (`#user` → name="user")
5. URL filename (`config.json` → name="config")
6. Fallback: "Remote Profile" or protocol type

**Allowed Profile Headers** (extracted from content or HTTP):
- `profile-title`, `content-disposition`
- `subscription-userinfo` (bandwidth/expiry data)
- `profile-update-interval`
- `support-url`, `profile-web-page-url`
- `enable-warp`, `enable-fragment`

**Sources:** [lib/features/profile/data/profile_parser.dart:18-28](), [lib/features/profile/data/profile_parser.dart:299-393]()

### Remote Line Expansion

When adding a profile, if the content contains URLs (lines starting with `http://` or `https://`), the `expandRemoteLinesInParallel` method fetches those URLs in parallel and replaces the lines with their content. This supports nested profile subscriptions.

**Sources:** [lib/features/profile/data/profile_parser.dart:179-237]()

## Profile Storage Architecture

```mermaid
graph TB
    subgraph "Application Layer"
        Notifier[ProfileNotifier]
        UI[Profile UI Components]
    end
    
    subgraph "Repository Layer"
        Repo[ProfileRepositoryImpl]
        PathResolver[ProfilePathResolver]
    end
    
    subgraph "Data Source Layer"
        DataSource[ProfileDataSource]
        Dao[ProfileDao]
    end
    
    subgraph "Storage Layer"
        DB[(Drift Database<br/>ProfileEntries table)]
        FS[File System<br/>workingDir/profiles/]
    end
    
    UI --> Notifier
    Notifier --> Repo
    Repo --> PathResolver
    Repo --> DataSource
    DataSource --> Dao
    Dao --> DB
    PathResolver --> FS
    
    Repo -.Profile Config Files.-> FS
    Dao -.Profile Metadata.-> DB
```

**Sources:** [lib/features/profile/data/profile_repository.dart:39-50](), [lib/features/profile/data/profile_data_source.dart:24-26]()

### Profile Files

Each profile's configuration content is stored as a separate file in the `profiles` directory:
- File path: `{workingDir}/profiles/{profileId}`
- Temp files: `{workingDir}/profiles/{profileId}.temp` (used during add/update, deleted after)

The `ProfilePathResolver` class manages these file paths:

**Sources:** [lib/features/profile/data/profile_path_resolver.dart]()

### Database Schema

Profile metadata is stored in the `ProfileEntries` Drift table with the following key columns:

| Column | Type | Purpose |
|--------|------|---------|
| `id` | String (PK) | UUID identifier |
| `type` | ProfileType | Enum: remote or local |
| `active` | bool | Whether this is the active profile |
| `name` | String | Display name |
| `url` | String? | Subscription URL (remote only) |
| `lastUpdate` | DateTime | Last update/add timestamp |
| `updateInterval` | Duration? | Auto-update interval |
| `populatedHeaders` | String? | JSON-encoded headers |
| `profileOverride` | String? | JSON config overrides |
| `userOverride` | String? | JSON-encoded UserOverride |
| `upload` / `download` / `total` | int? | Traffic statistics |
| `expire` | DateTime? | Subscription expiration |

**Sources:** [lib/core/db/db.dart]()

### Data Mappers

The `ProfileEntityMapper` and `ProfileEntryMapper` extensions convert between domain entities and database entries:

```dart
// Entity → Insert Companion
ProfileEntity.toInsertEntry() → ProfileEntriesCompanion

// Entity → Update Companion  
ProfileEntity.toUpdateEntry() → ProfileEntriesCompanion

// Database Entry → Entity
ProfileEntry.toEntity() → ProfileEntity
```

**Sources:** [lib/features/profile/data/profile_data_mapper.dart:7-113]()

## Profile Repository Pattern

The `ProfileRepository` interface defines the contract for profile operations. The `ProfileRepositoryImpl` implementation orchestrates multiple dependencies:

```mermaid
graph LR
    Repo[ProfileRepositoryImpl]
    
    Repo --> DataSource[ProfileDataSource<br/>CRUD operations]
    Repo --> Parser[ProfileParser<br/>Parse content]
    Repo --> PathResolver[ProfilePathResolver<br/>File paths]
    Repo --> CoreService[HiddifyCoreService<br/>Config validation]
    Repo --> ConfigRepo[ConfigOptionRepository<br/>Merge options]
    
    DataSource --> DB[(Drift DB)]
    PathResolver --> FS[File System]
    CoreService --> Native[Native Core]
```

**Sources:** [lib/features/profile/data/profile_repository.dart:39-56]()

### Key Repository Operations

| Operation | Method | Description |
|-----------|--------|-------------|
| Add Remote | `upsertRemote(url, userOverride, cancelToken)` | Add or update remote profile by URL |
| Add Local | `addLocal(content, userOverride)` | Add local profile from content string |
| Offline Update | `offlineUpdate(profile, newContent)` | Update profile config without re-downloading |
| Set Active | `setAsActive(id)` | Mark profile as active |
| Delete | `deleteById(id, isActive)` | Remove profile and its files |
| Get by ID | `getById(id)` | Retrieve single profile |
| Watch Active | `watchActiveProfile()` | Stream of active profile changes |
| Watch All | `watchAll(sort, sortMode)` | Stream of all profiles |
| Validate Config | `validateConfig(path, tempPath, profileOverride, debug)` | Validate config with core service |
| Generate Config | `generateConfig(id)` | Generate full singbox config for profile |

**Sources:** [lib/features/profile/data/profile_repository.dart:20-37]()

### Add/Update Logic

The `upsertRemote` method handles both adding new profiles and updating existing ones:

```mermaid
sequenceDiagram
    participant Repo as ProfileRepository
    participant DataSource
    participant Parser as ProfileParser
    participant HTTP as HTTP Client
    participant FS as File System
    participant Core as HiddifyCoreService
    
    Repo->>DataSource: getByUrl(url)
    
    alt Profile Exists
        DataSource-->>Repo: Existing ProfileEntity
        Repo->>Parser: updateRemote(profile, tempFile)
    else New Profile
        DataSource-->>Repo: null
        Repo->>Parser: addRemote(id, url, tempFile, userOverride)
    end
    
    Parser->>HTTP: download(url, tempFile)
    HTTP-->>Parser: Response + Headers
    
    Parser->>Parser: expandRemoteLinesInParallel()
    Parser->>Parser: populateHeaders()
    Parser->>Parser: parse()
    
    Parser-->>Repo: ProfileEntriesCompanion
    
    Repo->>Core: validateConfig(filePath, tempPath, override)
    Core-->>Repo: Valid or Error
    
    alt Valid
        alt Existing Profile
            Repo->>DataSource: edit(id, companion)
        else New Profile
            Repo->>DataSource: insert(companion)
        end
        Repo->>FS: Move temp file to permanent location
    end
```

**Sources:** [lib/features/profile/data/profile_repository.dart:127-176]()

## Profile Validation

Before a profile is saved, its configuration is validated by the `HiddifyCoreService` via the native libbox core. The validation process:

1. Merges `ConfigOptions` with profile-specific overrides
2. Applies the merged options to the core service
3. Validates the config file path using core service
4. Returns success or detailed error

```mermaid
flowchart TD
    Start[validateConfig] --> GetOptions[ConfigOptionRepository.fullOptionsOverrided]
    GetOptions --> ChangeOptions[HiddifyCoreService.changeOptions]
    ChangeOptions --> ValidatePath[HiddifyCoreService.validateConfigByPath]
    
    ValidatePath --> Result{Valid?}
    Result -->|Yes| Success[Return Unit]
    Result -->|No| Failure[Return ProfileFailure.invalidConfig]
```

**Sources:** [lib/features/profile/data/profile_repository.dart:240-251]()

### Profile Override Merging

The `ProfileParser.applyProfileOverride` method deep-merges profile-specific overrides into the base configuration. Allowed override keys are restricted to:
- `connection-test-url`
- `direct-dns-address`
- `remote-dns-address`
- `warp`, `warp2`
- `tls-tricks`

**Sources:** [lib/features/profile/data/profile_parser.dart:33-40](), [lib/features/profile/data/profile_parser.dart:426-449]()

## Profile Updates

### Manual Update

Users can manually update a remote profile through the `UpdateProfileNotifier`:

```mermaid
sequenceDiagram
    participant UI as Profile UI
    participant Notifier as UpdateProfileNotifier
    participant Repo as ProfileRepository
    participant Active as ActiveProfileNotifier
    participant Conn as ConnectionNotifier
    
    UI->>Notifier: updateProfile(profile)
    Notifier->>Repo: upsertRemote(profile.url)
    Repo-->>Notifier: Success/Failure
    
    alt Success
        Notifier->>Active: Check if active
        alt Is Active Profile
            Active-->>Notifier: profile.id == active.id
            Notifier->>Conn: reconnect(profile)
        end
    end
```

**Sources:** [lib/features/profile/notifier/profile_notifier.dart:139-164]()

### Auto-Update

Automatic profile updates are handled by the background service based on the profile's `updateInterval` setting. The interval can be set via:
1. User-specified: `UserOverride.updateInterval` (hours)
2. Server-provided: `profile-update-interval` header (hours)
3. Default: No auto-update if disabled

**Sources:** [lib/features/profile/data/profile_parser.dart:351-361]()

## Profile Details Editor

The `ProfileDetailsPage` provides a comprehensive editor for profile metadata and configuration content:

```mermaid
graph TD
    Page[ProfileDetailsPage] --> Notifier[ProfileDetailsNotifier]
    
    Notifier --> State[ProfileDetailsState]
    
    State --> MetaForm[Form: Name, Auto-update, Interval]
    State --> SubInfo[SubscriptionInfo Display]
    State --> Editor{Config Editor}
    
    Editor -->|JSON| JsonEditor[JsonEditor Widget]
    Editor -->|Other| TextForm[TextFormField]
    
    MetaForm --> SaveBtn[Save Button]
    JsonEditor --> SaveBtn
    TextForm --> SaveBtn
    
    SaveBtn --> OfflineUpdate[ProfileRepository.offlineUpdate]
```

**Sources:** [lib/features/profile/details/profile_details_page.dart](), [lib/features/profile/details/profile_details_notifier.dart]()

### Profile Details State

The `ProfileDetailsNotifier` maintains an `AsyncValue<ProfileDetailsState>` that tracks:
- `loadingState`: Async state for save operations
- `profile`: Current profile entity with user modifications
- `configContent`: Editable configuration JSON/text
- `isDetailsChanged`: Whether unsaved changes exist

**Sources:** [lib/features/profile/details/profile_details_state.dart:7-19]()

### Configuration Editor

For JSON configurations, the `JsonEditor` widget provides a tree-based editor with features:
- Expand/collapse nested objects
- Search functionality
- Add/edit/delete fields
- Protocol templates (VLESS, VMess, Trojan, etc.)
- TLS/transport configuration snippets

For non-JSON configs (e.g., WireGuard INI), a plain text editor is used.

**Sources:** [lib/features/profile/details/profile_details_page.dart:252-280](), [lib/features/profile/details/json_editor.dart:358-463]()

## Active Profile Management

The active profile is the configuration currently in use for connections:

```mermaid
graph LR
    ActiveProvider[activeProfileProvider] --> DataSource[ProfileDataSource.watchActiveProfile]
    DataSource --> DB[(Drift DB<br/>active=true)]
    
    SetActive[ProfileRepository.setAsActive] --> Update[Update: Set active=true for ID]
    Update --> ClearOthers[Update: Set active=false for others]
```

**Sources:** [lib/features/profile/notifier/active_profile_notifier.dart:10-17]()

### Active Profile Constraints

Only one profile can be active at a time. When setting a new active profile:
1. All existing profiles have `active` set to `false`
2. The selected profile has `active` set to `true`

This is enforced at the database level within a transaction.

**Sources:** [lib/features/profile/data/profile_data_source.dart:100-113]()

## Profile Sorting and Filtering

The `ProfileDataSource.watchAll` method returns profiles sorted by multiple criteria:

**Sort Order:**
1. Active profile first (`active=true`)
2. Non-expired profiles with remaining bandwidth
3. User-selected sort field:
   - `ProfilesSort.name`: Alphabetical by name
   - `ProfilesSort.lastUpdate`: Most recent first/last

The expiration check uses the formula:
```
(upload + download) / total < 1 AND expire > now
```

**Sources:** [lib/features/profile/data/profile_data_source.dart:64-84](), [lib/features/profile/model/profile_sort_enum.dart]()

## Free Profiles Integration

Hiddify provides a curated list of free proxy profiles fetched from GitHub:

```mermaid
flowchart LR
    Notifier[FreeProfilesNotifier] --> HTTP[HTTP GET]
    HTTP --> GitHub["GitHub: test.configs/free_configs"]
    GitHub --> Parse[Parse FreeProfilesModel]
    Parse --> Filter[Filter by Region]
    
    Filter --> UI[FreeBtns Grid]
    UI --> Consent[Show Consent Dialog]
    Consent --> Add[AddProfileNotifier.addManual]
```

**Sources:** [lib/features/profile/notifier/profile_notifier.dart:189-208](), [lib/features/profile/add/widgets/free_btns.dart:17-86]()

### Free Profile Model

Each `FreeProfile` includes:
- `region`: List of supported regions
- `title`: Localized name (en/fa)
- `sublink`: Subscription URL
- `tags`: Localized descriptive tags
- `consent`: Localized consent message
- `neededFeatures`: Required features (e.g., `warp_over_proxies`, `fragment`)

The `freeProfilesFilteredByRegionProvider` filters profiles based on the user's selected region preference.

**Sources:** [lib/features/profile/add/model/free_profiles_model.dart:8-41]()

## Profile Display Components

### Profile Tile

The `ProfileTileMain` widget displays profile information including:
- Profile name with update button
- Bandwidth usage progress bar
- Time remaining progress bar
- Support/webpage links with icon detection

**Sources:** [lib/features/profile/widget/profile_tile_main.dart]()

### Subscription Info Display

For remote profiles with `SubscriptionInfo`, the UI shows:
- Upload/download/total traffic with progress indicator
- Days remaining until expiration
- Profile website and support links (Telegram, Instagram, etc.)
- Color-coded progress bars (green/orange/red based on usage)

**Sources:** [lib/features/profile/widget/profile_tile_main.dart:220-312]()

## Provider Architecture

The profile system uses Riverpod providers organized hierarchically:

| Provider | Type | Purpose |
|----------|------|---------|
| `profileRepositoryProvider` | AsyncNotifier (keepAlive) | Profile repository instance |
| `profileDataSourceProvider` | Provider (keepAlive) | ProfileDao instance |
| `profilePathResolverProvider` | Provider (keepAlive) | File path resolver |
| `profileParserProvider` | Provider (keepAlive) | Profile parser instance |
| `activeProfileProvider` | StreamProvider (keepAlive) | Active profile stream |
| `hasAnyProfileProvider` | StreamProvider (keepAlive) | Whether any profiles exist |
| `addProfileNotifierProvider` | AsyncNotifier | Add profile state/operations |
| `updateProfileNotifierProvider(id)` | AsyncNotifier | Update profile state/operations |
| `freeProfilesNotifierProvider` | AsyncNotifier | Free profiles from GitHub |
| `ProfileDetailsNotifier(id)` | AsyncNotifier | Profile editing state |

**Sources:** [lib/features/profile/data/profile_data_providers.dart](), [lib/features/profile/notifier/profile_notifier.dart:27-209](), [lib/features/profile/notifier/active_profile_notifier.dart]()

## Error Handling

Profile operations can fail with `ProfileFailure` variants:
- `ProfileFailure.unexpected`: Generic errors
- `ProfileFailure.invalidUrl`: Malformed URL
- `ProfileFailure.invalidConfig`: Config validation failed
- `ProfileFailure.notFound`: Profile doesn't exist
- `ProfileFailure.cancelByUser`: User cancelled download

All failures implement the `Failure` interface with localized `present()` methods for user-facing error messages.

**Sources:** [lib/features/profile/model/profile_failure.dart]()

---

# Page: Connection Management

# Connection Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [android/app/src/main/kotlin/com/hiddify/hiddify/MainActivity.kt](android/app/src/main/kotlin/com/hiddify/hiddify/MainActivity.kt)
- [lib/bootstrap.dart](lib/bootstrap.dart)
- [lib/core/utils/laststeam.dart](lib/core/utils/laststeam.dart)
- [lib/features/connection/data/connection_repository.dart](lib/features/connection/data/connection_repository.dart)
- [lib/features/connection/notifier/connection_notifier.dart](lib/features/connection/notifier/connection_notifier.dart)
- [lib/features/deep_link/notifier/deep_link_notifier.dart](lib/features/deep_link/notifier/deep_link_notifier.dart)
- [lib/features/system_tray/notifier/system_tray_notifier.dart](lib/features/system_tray/notifier/system_tray_notifier.dart)
- [lib/features/system_tray/widget/system_tray_wrapper.dart](lib/features/system_tray/widget/system_tray_wrapper.dart)
- [lib/features/window/notifier/window_notifier.dart](lib/features/window/notifier/window_notifier.dart)
- [lib/features/window/widget/window_wrapper.dart](lib/features/window/widget/window_wrapper.dart)
- [lib/hiddifycore/core_interface/core_interface.dart](lib/hiddifycore/core_interface/core_interface.dart)
- [lib/hiddifycore/core_interface/core_interface_desktop.dart](lib/hiddifycore/core_interface/core_interface_desktop.dart)
- [lib/hiddifycore/core_interface/core_interface_mobile.dart](lib/hiddifycore/core_interface/core_interface_mobile.dart)
- [lib/hiddifycore/hiddify_core_service.dart](lib/hiddifycore/hiddify_core_service.dart)
- [lib/singbox/model/core_status.dart](lib/singbox/model/core_status.dart)

</details>



Connection Management handles the lifecycle of VPN/proxy connections in Hiddify, including establishing connections, monitoring status, handling disconnections, and managing state transitions. This system coordinates between the Flutter application layer and the native proxy core through a repository pattern.

For information about profile selection and configuration, see [Profile Management](#4.2). For details about the underlying native proxy implementation, see [Core Service Layer](#2.2).

**Scope**: This document covers connection state management, connection operations (connect/disconnect/reconnect), status monitoring, lifecycle handling, and integration with the active profile system.

---

## Architecture Overview

Connection management is organized into three primary layers: the UI state layer (`ConnectionNotifier`), the business logic layer (`ConnectionRepository`), and the native core interface layer (`HiddifyCoreService`).

### Component Architecture

```mermaid
graph TB
    subgraph "UI Layer"
        ConnectionNotifier["ConnectionNotifier<br/>(Riverpod AsyncNotifier)"]
        SystemTray["SystemTrayNotifier"]
        HomeScreen["Home Screen UI"]
    end
    
    subgraph "Business Logic"
        ConnectionRepository["ConnectionRepository<br/>(Interface)"]
        ConnectionRepositoryImpl["ConnectionRepositoryImpl"]
    end
    
    subgraph "Core Service"
        HiddifyCoreService["HiddifyCoreService"]
        CoreInterface["CoreInterface<br/>(Platform Abstraction)"]
    end
    
    subgraph "Data Models"
        ConnectionStatus["ConnectionStatus<br/>(Disconnected/Connecting/Connected/Disconnecting)"]
        CoreStatus["CoreStatus<br/>(stopped/starting/started/stopping)"]
        ConnectionFailure["ConnectionFailure"]
    end
    
    subgraph "External Dependencies"
        ActiveProfile["ActiveProfileNotifier"]
        ConfigOptions["ConfigOptionRepository"]
        WindowNotifier["WindowNotifier"]
    end
    
    HomeScreen --> ConnectionNotifier
    SystemTray --> ConnectionNotifier
    ConnectionNotifier --> ConnectionRepository
    ConnectionNotifier --> ActiveProfile
    
    ConnectionRepository -.implements.-> ConnectionRepositoryImpl
    ConnectionRepositoryImpl --> HiddifyCoreService
    ConnectionRepositoryImpl --> ConfigOptions
    ConnectionRepositoryImpl --> ActiveProfile
    
    HiddifyCoreService --> CoreInterface
    HiddifyCoreService -.streams.-> CoreStatus
    
    ConnectionRepository -.returns.-> ConnectionStatus
    ConnectionRepository -.returns.-> ConnectionFailure
    CoreStatus -.maps to.-> ConnectionStatus
    
    WindowNotifier --> ConnectionNotifier
```

**Sources**: [lib/features/connection/notifier/connection_notifier.dart:1-194](), [lib/features/connection/data/connection_repository.dart:1-122](), [lib/hiddifycore/hiddify_core_service.dart:1-569]()

---

## Connection Status Model

The application maintains two parallel status models that are mapped between layers:

| Layer | Status Type | States | Purpose |
|-------|-------------|--------|---------|
| Core | `CoreStatus` | `stopped`, `starting`, `started`, `stopping` | Native core state |
| Application | `ConnectionStatus` | `Disconnected`, `Connecting`, `Connected`, `Disconnecting` | UI-facing state |

### Status State Machine

```mermaid
stateDiagram-v2
    [*] --> Disconnected
    
    Disconnected --> Connecting: toggleConnection()<br/>connect()
    Connecting --> Connected: Core reports started
    Connecting --> Disconnected: Error / Failure
    
    Connected --> Disconnecting: toggleConnection()<br/>disconnect()
    Connected --> Connecting: reconnect()<br/>profile changed
    
    Disconnecting --> Disconnected: Core reports stopped
    Disconnecting --> Disconnected: Error / Timeout
    
    Disconnected --> [*]
```

The mapping between `CoreStatus` and `ConnectionStatus` occurs in `ConnectionRepository.watchConnectionStatus()`:

```
CoreStopped → Disconnected
CoreStarting → Connecting  
CoreStarted → Connected
CoreStopping → Disconnecting
```

**Sources**: [lib/singbox/model/core_status.dart:1-104](), [lib/features/connection/data/connection_repository.dart:68-78](), [lib/features/connection/model/connection_status.dart]()

---

## ConnectionNotifier

`ConnectionNotifier` is a Riverpod `AsyncNotifier` that provides the main state management for connections at the UI layer. It exposes connection status as a `Stream<ConnectionStatus>` and handles user interaction events.

### Key Responsibilities

1. **Status Streaming**: Subscribes to `ConnectionRepository.watchConnectionStatus()` and exposes it to UI consumers
2. **User Actions**: Handles `toggleConnection()`, `reconnect()`, and `abortConnection()` methods
3. **Profile Changes**: Listens to `ActiveProfileNotifier` and triggers reconnections when profile changes
4. **Haptic Feedback**: Integrates with `HapticService` for tactile feedback on connection changes
5. **Error Handling**: Shows user-facing error dialogs via `DialogNotifier`

### Connection Flow

```mermaid
sequenceDiagram
    participant UI as "UI Component"
    participant CN as "ConnectionNotifier"
    participant Pref as "Preferences"
    participant AR as "ActiveProfileNotifier"
    participant CR as "ConnectionRepository"
    participant Core as "HiddifyCoreService"
    
    UI->>CN: toggleConnection()
    CN->>CN: Check current state
    
    alt State is Disconnected
        CN->>Pref: Set startedByUser = true
        CN->>CN: _connect()
        CN->>AR: Read activeProfile
        AR-->>CN: ProfileEntity
        CN->>CR: connect(profile, disableMemoryLimit)
        CR->>CR: setup() if needed
        CR->>CR: applyConfigOption(profile)
        CR->>Core: start(path, name, disableMemoryLimit)
        Core-->>CR: TaskEither<ConnectionFailure, Unit>
        CR-->>CN: Result
        
        alt Success
            Core->>Core: statusController emits Starting
            Core->>Core: statusController emits Started
            CN->>CN: state updates via stream
        else Failure
            CN->>CN: Show error dialog
            CN->>Pref: Set startedByUser = false
        end
    else State is Connected
        CN->>Pref: Set startedByUser = false
        CN->>CN: _disconnect()
        CN->>CR: disconnect()
        CR->>Core: stop()
        Core->>Core: statusController emits Stopping
        Core->>Core: statusController emits Stopped
    end
```

**Sources**: [lib/features/connection/notifier/connection_notifier.dart:23-170](), [lib/features/connection/data/connection_repository.dart:80-98]()

### Profile Change Handling

The notifier automatically reconnects when the active profile changes:

```dart
ref.listen(activeProfileProvider.select((value) => value.asData?.value), 
  (previous, next) async {
    if (previous == null) return;
    final shouldReconnect = next == null || previous.id != next.id;
    if (shouldReconnect) {
      await reconnect(next);
    }
});
```

If the active profile becomes `null`, the connection is automatically disconnected. If a different profile is selected, `ConnectionRepository.reconnect()` is called.

**Sources**: [lib/features/connection/notifier/connection_notifier.dart:49-55](), [lib/features/connection/notifier/connection_notifier.dart:96-112]()

---

## ConnectionRepository

`ConnectionRepository` defines the interface for connection operations, while `ConnectionRepositoryImpl` provides the concrete implementation.

### Interface Definition

```dart
abstract interface class ConnectionRepository {
  SingboxConfigOption? get configOptionsSnapshot;
  
  TaskEither<ConnectionFailure, Unit> setup();
  Stream<ConnectionStatus> watchConnectionStatus();
  TaskEither<ConnectionFailure, Unit> connect(ProfileEntity, bool);
  TaskEither<ConnectionFailure, Unit> disconnect();
  TaskEither<ConnectionFailure, Unit> reconnect(ProfileEntity, bool);
}
```

All operations return `TaskEither<ConnectionFailure, Unit>` from the `fpdart` library, providing functional error handling without exceptions.

**Sources**: [lib/features/connection/data/connection_repository.dart:18-26]()

### Connection Operations

#### Setup

```dart
TaskEither<ConnectionFailure, Unit> setup()
```

Initializes the `HiddifyCoreService` by calling `singbox.setup()`. This is idempotent and cached after the first successful call. On iOS, this is called during bootstrap ([lib/bootstrap.dart:90]()). On other platforms, it's called lazily during the first connection attempt.

**Sources**: [lib/features/connection/data/connection_repository.dart:52-66](), [lib/features/connection/notifier/connection_notifier.dart:27-31]()

#### Connect

```dart
TaskEither<ConnectionFailure, Unit> connect(
  ProfileEntity activeProfile, 
  bool disableMemoryLimit
)
```

Connection sequence:
1. Call `setup()` to ensure core is initialized
2. Call `applyConfigOption(activeProfile)` to merge configuration and apply WARP settings
3. Call `singbox.start()` with the profile's file path

The `disableMemoryLimit` parameter is read from preferences and passed to the native core to control memory usage limits.

**Sources**: [lib/features/connection/data/connection_repository.dart:80-86]()

#### Disconnect

```dart
TaskEither<ConnectionFailure, Unit> disconnect()
```

Simply calls `singbox.stop()` to terminate the running proxy connection.

**Sources**: [lib/features/connection/data/connection_repository.dart:89]()

#### Reconnect

```dart
TaskEither<ConnectionFailure, Unit> reconnect(
  ProfileEntity activeProfile,
  bool disableMemoryLimit  
)
```

Hot-reloads the connection without fully stopping:
1. Apply new configuration options
2. Call `singbox.restart()` which sends a restart command to the running core

This is more efficient than stop + start and minimizes connection interruption.

**Sources**: [lib/features/connection/data/connection_repository.dart:92-97]()

### Configuration Application

The `applyConfigOption()` method handles configuration merging and WARP license agreement:

```mermaid
graph TD
    Start["applyConfigOption(profile)"]
    GetOptions["configOptionRepository.fullOptionsOverrided(profile.profileOverride)"]
    CheckWarp{"WARP enabled &&<br/>license not agreed?"}
    ShowDialog["Show WARP license dialog"]
    UserAgrees{"User agrees?"}
    UpdateLicense["Update warpLicenseNotifier"]
    ApplyOptions["singbox.changeOptions(overridedOptions)"]
    Success["Return success"]
    Fail["Return MissingWarpLicense"]
    
    Start --> GetOptions
    GetOptions --> CheckWarp
    CheckWarp -->|Yes| ShowDialog
    CheckWarp -->|No| ApplyOptions
    ShowDialog --> UserAgrees
    UserAgrees -->|Yes| UpdateLicense
    UserAgrees -->|No| Fail
    UpdateLicense --> ApplyOptions
    ApplyOptions --> Success
```

The method merges base `ConfigOptions` with profile-specific overrides to produce `SingboxConfigOption`, which is then sent to the core via gRPC.

**Sources**: [lib/features/connection/data/connection_repository.dart:99-121]()

---

## Status Monitoring

Connection status is monitored through a reactive streaming architecture where the native core emits status changes that propagate up through the layers.

### Status Streaming Architecture

```mermaid
graph LR
    subgraph "Native Core Layer"
        CoreState["Core State<br/>(Go code)"]
        StatusChannel["Platform Status Channel<br/>(Android: EventChannel)<br/>(iOS: EventChannel)<br/>(Desktop: gRPC Stream)"]
    end
    
    subgraph "HiddifyCoreService"
        StatusListener["startListeningStatus()"]
        StatusController["statusController<br/>(BehaviorSubject)"]
        WatchStatus["watchStatus()<br/>Stream"]
    end
    
    subgraph "ConnectionRepository"
        MapStatus["watchConnectionStatus()<br/>Maps CoreStatus → ConnectionStatus"]
    end
    
    subgraph "ConnectionNotifier"
        BuildStream["build() yields Stream"]
        State["AsyncValue<ConnectionStatus>"]
    end
    
    subgraph "UI Consumers"
        HomeScreen["Home Screen"]
        TrayIcon["System Tray Icon"]
        ConnectionButton["Connection Button"]
    end
    
    CoreState -->|Emits events| StatusChannel
    StatusChannel -->|Native → Dart| StatusListener
    StatusListener -->|Adds to| StatusController
    StatusController -->|Exposes| WatchStatus
    WatchStatus -->|Maps| MapStatus
    MapStatus -->|Yields| BuildStream
    BuildStream -->|Riverpod| State
    State -->|watch/listen| HomeScreen
    State -->|watch/listen| TrayIcon
    State -->|watch/listen| ConnectionButton
```

**Sources**: [lib/hiddifycore/hiddify_core_service.dart:425-464](), [lib/features/connection/data/connection_repository.dart:68-78](), [lib/features/connection/notifier/connection_notifier.dart:26-64]()

### Platform-Specific Status Streaming

#### Android/iOS (Mobile)

On mobile platforms, status is streamed through platform event channels:

- **Status Channel**: `com.hiddify.app/service.status` (JSONMethodCodec)
- **Alerts Channel**: `com.hiddify.app/service.alerts` (JSONMethodCodec)

Both channels emit status events that are merged and converted to `CoreStatus` objects:

```dart
final status = statusChannel.receiveBroadcastStream().map(CoreStatus.fromEvent);
final alerts = alertsChannel.receiveBroadcastStream().map(CoreStatus.fromEvent);
_status = LastStream(ValueConnectableStream(Rx.merge([status, alerts])).autoConnect());
```

**Sources**: [lib/hiddifycore/core_interface/core_interface_mobile.dart:25-54]()

#### Desktop

On desktop platforms, status is streamed via gRPC:

```dart
cc.coreInfoListener(Empty(), options: grpcOptions)
  .map((event) {
    currentState = CoreStatus.fromCoreInfo(event);
    statusController.add(currentState);
    return currentState;
  })
```

The `coreInfoListener` is a gRPC server-streaming RPC that continuously emits `CoreInfoResponse` messages containing the current `CoreStates` enum value.

**Sources**: [lib/hiddifycore/hiddify_core_service.dart:431-463]()

---

## Lifecycle Integration

Connection management integrates with several application lifecycle components:

### Bootstrap Integration

During application bootstrap, the connection system is initialized:

1. **Profile Repository**: Loaded first to enable profile access ([lib/bootstrap.dart:85]())
2. **Hiddify Core**: Initialized via `hiddifyCoreServiceProvider.init()` ([lib/bootstrap.dart:90]())
3. **Active Profile**: Loaded with timeout to avoid blocking startup ([lib/bootstrap.dart:89]())

On iOS, connection repository setup is called immediately during bootstrap to establish VPN permissions early ([lib/features/connection/notifier/connection_notifier.dart:27-31]()).

**Sources**: [lib/bootstrap.dart:32-125](), [lib/features/connection/notifier/connection_notifier.dart:26-64]()

### Window Management Integration

On desktop platforms, window close operations check the connection status:

```dart
Future<void> exit() async {
  await ref
    .read(connectionNotifierProvider.notifier)
    .abortConnection()
    .timeout(const Duration(seconds: 2))
    .catchError((e) {
      loggy.warning("error aborting connection on quit", e);
    });
  await trayManager.destroy();
  await windowManager.destroy();
}
```

The `abortConnection()` method disconnects if currently connected or connecting, ensuring clean shutdown.

**Sources**: [lib/features/window/notifier/window_notifier.dart:121-132](), [lib/features/connection/notifier/connection_notifier.dart:114-123]()

### System Tray Integration

The system tray displays connection status and provides quick access to connection controls:

```dart
MenuItem(
  key: 'connection',
  label: switch (connection) {
    Disconnected() => t.connection.connect,
    Connecting() => t.connection.connecting,
    Connected() => t.connection.disconnect,
    Disconnecting() => t.connection.disconnecting,
  },
  disabled: connection.isSwitching,
)
```

The tray icon also changes based on connection status, with different icons for connected, disconnected, and transitioning states.

**Sources**: [lib/features/system_tray/notifier/system_tray_notifier.dart:22-158]()

### Auto-Start Integration

On desktop platforms, connections can be automatically established on system startup if configured:

1. `Preferences.startedByUser` tracks whether the user initiated the connection
2. `Preferences.silentStart` controls whether the application starts minimized to tray
3. If `startedByUser` is true from a previous session, the connection is restored

**Sources**: [lib/bootstrap.dart:68-78](), [lib/features/connection/notifier/connection_notifier.dart:59-61]()

---

## Error Handling

Connection operations can fail for various reasons. The system uses the `ConnectionFailure` sealed class to represent different failure types:

### Failure Types

| Failure Type | Trigger Condition | User Action |
|--------------|-------------------|-------------|
| `missingVpnPermission` | VPN permission not granted (mobile) | Request permission dialog |
| `missingNotificationPermission` | Notification permission denied (Android 13+) | Request permission dialog |
| `missingWarpLicense` | WARP enabled but license not agreed | Show license agreement dialog |
| `invalidConfigOption` | Configuration validation failed | Show error message |
| `invalidConfig` | Profile configuration invalid | Show error message |
| `unexpected` | Unknown/generic error | Show error with technical details |

**Sources**: [lib/features/connection/model/connection_failure.dart](), [lib/singbox/model/core_status.dart:71-91]()

### Error Flow

```mermaid
sequenceDiagram
    participant User
    participant CN as "ConnectionNotifier"
    participant CR as "ConnectionRepository"
    participant Core as "HiddifyCoreService"
    participant Dialog as "DialogNotifier"
    
    User->>CN: toggleConnection()
    CN->>CR: connect(profile)
    CR->>Core: start(path, name)
    Core-->>CR: left(ConnectionFailure)
    CR-->>CN: left(ConnectionFailure)
    
    CN->>CN: state = AsyncError(err)
    CN->>Dialog: showCustomAlertFromErr(err.present())
    Dialog-->>User: Display error dialog
    CN->>CN: Set startedByUser = false
    
    alt missingVpnPermission
        Dialog->>User: "VPN Permission Required"
        User->>Dialog: Grant Permission
        Dialog->>CN: Permission granted
        CN->>CR: Retry connect()
    else missingWarpLicense
        Dialog->>User: Show WARP License
        User->>Dialog: Accept/Decline
    else Other Errors
        Dialog->>User: Show technical error message
    end
```

**Sources**: [lib/features/connection/notifier/connection_notifier.dart:144-158](), [lib/features/connection/data/connection_repository.dart:99-121]()

### Permission Handling (Android)

On Android, VPN and notification permissions are requested through activity result launchers:

```kotlin
private val prepareLauncher =
    registerForActivityResult(
        ActivityResultContracts.StartActivityForResult(),
    ) { result ->
        if (result.resultCode == RESULT_OK) {
            startService0()
        } else {
            onServiceAlert(Alert.RequestVPNPermission, null)
        }
    }
```

The `MainActivity` manages permission requests and communicates results back to Flutter via method channels.

**Sources**: [android/app/src/main/kotlin/com/hiddify/hiddify/MainActivity.kt:113-122](), [android/app/src/main/kotlin/com/hiddify/hiddify/MainActivity.kt:61-86]()

---

## Threading and Concurrency

Connection operations use careful concurrency management to prevent race conditions:

### Single-Call Guard

The `ConnectionNotifier` uses a `SingleCall` helper to prevent concurrent connection operations:

```dart
class SingleCall {
  bool _running = false;
  
  Future<T> run<T>(Future<T> Function() task, {required T onIgnored}) async {
    if (_running) return onIgnored;
    
    _running = true;
    try {
      return await task();
    } finally {
      _running = false;
    }
  }
}
```

This ensures that if `toggleConnection()` is called while a previous connection attempt is still in progress, the second call is ignored rather than creating conflicting operations.

**Sources**: [lib/features/connection/notifier/connection_notifier.dart:180-193](), [lib/features/connection/notifier/connection_notifier.dart:125-136]()

### Stream Subscription Management

`HiddifyCoreService` maintains a map of active stream subscriptions to ensure proper cleanup:

```dart
final Map<String, StreamSubscription?> subscriptions = {};

Future<void> listenSingle<T>(String key, Stream<T> Function() stream) async {
  if (subscriptions.containsKey(key)) {
    await stopListenSingle(key);
  }
  subscriptions[key] = stream().listen(...);
}
```

Subscriptions are keyed by string identifiers like `"bgStatusListener"` and `"fgLogListener"`, allowing selective cancellation and restart.

**Sources**: [lib/hiddifycore/hiddify_core_service.dart:488-527]()

---

## Platform Differences

Connection management adapts to platform-specific requirements:

| Aspect | Mobile (Android/iOS) | Desktop (Windows/macOS/Linux) |
|--------|----------------------|-------------------------------|
| **Core Communication** | Method channels + Event channels | gRPC with FFI bindings |
| **Permissions** | VPN permission required | No special permissions (except Linux capabilities) |
| **Background Service** | Foreground service (Android), Network Extension (iOS) | Single process, no service |
| **Status Updates** | Platform event channels | gRPC streaming |
| **Restart Behavior** | Full stop + start cycle | Hot reload via gRPC |

### Mobile-Specific Considerations

- **VPN Permission**: Must be requested before establishing connection
- **Notification Permission**: Required on Android 13+ for foreground service
- **Background Service**: Connection runs in separate service process that communicates via gRPC
- **Service Binding**: `ServiceConnection` manages binding to background service

**Sources**: [lib/hiddifycore/core_interface/core_interface_mobile.dart:22-210](), [android/app/src/main/kotlin/com/hiddify/hiddify/MainActivity.kt:28-174]()

### Desktop-Specific Considerations

- **Single Process**: Core runs in same process via FFI
- **No Permission Dialogs**: Direct system access (may require administrator rights on Windows)
- **System Tray**: Primary interaction point when window is hidden
- **Auto-Start**: Can configure to start on system boot

**Sources**: [lib/hiddifycore/core_interface/core_interface_desktop.dart:25-134]()

---

## Key Classes and Methods Reference

### ConnectionNotifier

- **Location**: [lib/features/connection/notifier/connection_notifier.dart:23-170]()
- **Type**: `AsyncNotifier<ConnectionStatus>`
- **Methods**:
  - `toggleConnection()`: Toggle between connected and disconnected states
  - `reconnect(ProfileEntity?)`: Reconnect with new profile or disconnect if null
  - `abortConnection()`: Force disconnect if connected/connecting
  - `mayConnect()`: Connect only if currently disconnected

### ConnectionRepository

- **Interface**: [lib/features/connection/data/connection_repository.dart:18-26]()
- **Implementation**: [lib/features/connection/data/connection_repository.dart:28-121]()
- **Methods**:
  - `setup()`: Initialize core service
  - `connect(ProfileEntity, bool)`: Establish connection
  - `disconnect()`: Terminate connection
  - `reconnect(ProfileEntity, bool)`: Hot-reload connection
  - `watchConnectionStatus()`: Stream of connection status

### HiddifyCoreService

- **Location**: [lib/hiddifycore/hiddify_core_service.dart:32-569]()
- **Methods**:
  - `init()`: Initialize core and start status/log listeners
  - `setup()`: Setup gRPC clients and directories
  - `start(String, String, bool)`: Start proxy with config file
  - `stop()`: Stop proxy
  - `restart(String, String, bool)`: Hot-reload proxy
  - `watchStatus()`: Stream of CoreStatus
  - `changeOptions(SingboxConfigOption)`: Update configuration without restart

**Sources**: [lib/features/connection/notifier/connection_notifier.dart:23-194](), [lib/features/connection/data/connection_repository.dart:18-121](), [lib/hiddifycore/hiddify_core_service.dart:32-569]()

---

# Page: Proxy System

# Proxy Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [android/app/src/main/protos/v2/hcore/hcore.proto](android/app/src/main/protos/v2/hcore/hcore.proto)
- [android/app/src/main/protos/v2/hcore/hcore_service.proto](android/app/src/main/protos/v2/hcore/hcore_service.proto)
- [assets/fonts/Emoji.ttf](assets/fonts/Emoji.ttf)
- [assets/fonts/emoji_source.txt](assets/fonts/emoji_source.txt)
- [lib/core/haptic/haptic_service.dart](lib/core/haptic/haptic_service.dart)
- [lib/core/router/dialog/widgets/proxy_info_dialog.dart](lib/core/router/dialog/widgets/proxy_info_dialog.dart)
- [lib/features/home/widget/home_page.dart](lib/features/home/widget/home_page.dart)
- [lib/features/proxy/active/active_proxy_card.dart](lib/features/proxy/active/active_proxy_card.dart)
- [lib/features/proxy/active/active_proxy_delay_indicator.dart](lib/features/proxy/active/active_proxy_delay_indicator.dart)
- [lib/features/proxy/active/active_proxy_notifier.dart](lib/features/proxy/active/active_proxy_notifier.dart)
- [lib/features/proxy/active/ip_widget.dart](lib/features/proxy/active/ip_widget.dart)
- [lib/features/proxy/model/proxy_failure.dart](lib/features/proxy/model/proxy_failure.dart)
- [lib/features/proxy/overview/proxies_overview_notifier.dart](lib/features/proxy/overview/proxies_overview_notifier.dart)
- [lib/features/proxy/overview/proxies_overview_page.dart](lib/features/proxy/overview/proxies_overview_page.dart)
- [lib/features/proxy/widget/proxy_tile.dart](lib/features/proxy/widget/proxy_tile.dart)
- [lib/hiddifycore/generated/v2/hcore/hcore.pb.dart](lib/hiddifycore/generated/v2/hcore/hcore.pb.dart)
- [lib/hiddifycore/generated/v2/hcore/hcore.pbenum.dart](lib/hiddifycore/generated/v2/hcore/hcore.pbenum.dart)
- [lib/hiddifycore/generated/v2/hcore/hcore.pbjson.dart](lib/hiddifycore/generated/v2/hcore/hcore.pbjson.dart)
- [lib/hiddifycore/generated/v2/hcore/hcore_service.pbgrpc.dart](lib/hiddifycore/generated/v2/hcore/hcore_service.pbgrpc.dart)
- [lib/utils/text_utils.dart](lib/utils/text_utils.dart)

</details>



The Proxy Management system in Hiddify is responsible for establishing, monitoring, and controlling proxy connections. This document describes how the application manages proxies, displays connection metrics, and provides user interface elements for proxy interaction.

For information about adding and configuring proxy profiles, see [Profile Management](#4.2). For specific configuration settings, see [Configuration Options](#4.1).

## 1. Overview

The Proxy Management system acts as a bridge between the user interface and the underlying Sing-box proxy engine. It allows users to:

- Establish connections to proxies
- Monitor connection status and performance
- Select specific proxies from available options
- Test proxy performance
- View connection details including IP information

## 2. Architecture

### Proxy Management Architecture

```mermaid
flowchart TD
    subgraph "User Interface Layer"
        ConnectionButton["ConnectionButton"]
        DelayIndicator["ActiveProxyDelayIndicator"]
        ProxyFooter["ActiveProxyFooter"]
    end

    subgraph "State Management Layer"
        ActiveProxyNotifier["ActiveProxyNotifier"]
        IpInfoNotifier["IpInfoNotifier"]
        ConnectionNotifier["ConnectionNotifier"]
    end

    subgraph "Data Layer"
        ProxyRepository["ProxyRepository"]
        HttpClient["DioHttpClient"]
    end

    subgraph "Core Layer"
        SingboxService["SingboxService"]
        VpnService["PlatformVPNService"]
    end

    ConnectionButton --> ConnectionNotifier
    ConnectionButton --> ActiveProxyNotifier
    DelayIndicator --> ActiveProxyNotifier
    ProxyFooter --> IpInfoNotifier
    
    ConnectionNotifier --> SingboxService
    ActiveProxyNotifier --> ProxyRepository
    IpInfoNotifier --> ProxyRepository
    
    ProxyRepository --> SingboxService
    ProxyRepository --> HttpClient
    
    SingboxService --> VpnService
```

Sources: [lib/features/proxy/active/active_proxy_notifier.dart](), [lib/features/proxy/data/proxy_repository.dart](), [lib/features/home/widget/connection_button.dart]()

## 3. Core Components

### 3.1 ProxyRepository

The `ProxyRepository` is the primary interface for interacting with proxies. It's defined in [lib/features/proxy/data/proxy_repository.dart]() and provides several key methods:

```dart
abstract interface class ProxyRepository {
  Stream<Either<ProxyFailure, List<ProxyGroupEntity>>> watchProxies();
  Stream<Either<ProxyFailure, List<ProxyGroupEntity>>> watchActiveProxies();
  TaskEither<ProxyFailure, IpInfo> getCurrentIpInfo(CancelToken cancelToken);
  TaskEither<ProxyFailure, Unit> selectProxy(String groupTag, String outboundTag);
  TaskEither<ProxyFailure, Unit> urlTest(String groupTag);
}
```

The repository handles:
- Streaming proxy groups and their status
- Selecting specific proxies
- Testing proxy performance
- Retrieving IP information from multiple sources for redundancy

Sources: [lib/features/proxy/data/proxy_repository.dart:11-159]()

### 3.2 ActiveProxyNotifier

The `ActiveProxyNotifier` is a Riverpod provider that streams information about the currently active proxy and provides methods for interaction:

```dart
@Riverpod(keepAlive: true)
class ActiveProxyNotifier extends _$ActiveProxyNotifier with AppLogger {
  @override
  Stream<ProxyItemEntity> build() async* {
    final serviceRunning = await ref.watch(serviceRunningProvider.future);
    if (!serviceRunning) {
      throw const ServiceNotRunning();
    }
    
    yield* ref.watch(proxyRepositoryProvider).watchActiveProxies()
             .map((event) => event.getOrElse((l) => throw l))
             .map((event) => event.firstOrNull!.items.first);
  }

  final _urlTestThrottler = Throttler(const Duration(seconds: 2));

  Future<void> urlTest(String groupTag) async {
    // Implementation with throttling
  }
}
```

Key features:
- Provides real-time updates on the active proxy
- Implements URL testing with throttling to prevent excessive requests
- Handles error states gracefully

Sources: [lib/features/proxy/active/active_proxy_notifier.dart:81-111]()

### 3.3 IpInfoNotifier

The `IpInfoNotifier` manages IP information retrieval and display:

```dart
@riverpod
class IpInfoNotifier extends _$IpInfoNotifier with AppLogger {
  @override
  Future<IpInfo> build() async {
    // Implements IP information retrieval with caching and idle state management
  }

  Future<void> refresh() async {
    // Force refresh IP information
  }
}
```

The notifier implements:
- Efficient IP information retrieval
- Caching to reduce unnecessary network requests
- Multiple fallback services for reliability

Sources: [lib/features/proxy/active/active_proxy_notifier.dart:19-79]()

### 3.4 Data Models

The system uses several key data models:

#### ProxyGroupEntity and ProxyItemEntity

```dart
class ProxyGroupEntity {
  final String tag;
  final ProxyType type;
  final String selected;
  final List<ProxyItemEntity> items;
}

class ProxyItemEntity {
  final String tag;
  final ProxyType type;
  final int urlTestDelay;
  final String? selectedTag;
}
```

#### IpInfo

```dart
class IpInfo {
  final String ip;
  final String countryCode;
  final String? region;
  final String? city;
  final String? timezone;
  final String? asn;
  final String? org;
}
```

Sources: [lib/features/proxy/model/proxy_entity.dart](), [lib/features/proxy/model/ip_info_entity.dart]()

## 4. Connection Workflow

### Connection Lifecycle

```mermaid
sequenceDiagram
    participant User
    participant UI as "UI Components"
    participant ActiveProxy as "ActiveProxyNotifier"
    participant Repository as "ProxyRepository"
    participant Singbox as "SingboxService"
    participant Platform as "Platform Service"

    User->>UI: Tap connect button
    UI->>Repository: Toggle connection
    Repository->>Singbox: Start service with config
    Singbox->>Platform: Initialize VPN/tunnel
    Platform-->>Singbox: Tunnel established
    Singbox-->>Repository: Service started
    Repository-->>UI: Update status to Connected
    
    Note over UI,Repository: Connection Monitoring
    
    Repository->>Singbox: URL test
    Singbox-->>Repository: Return latency metrics
    Repository-->>ActiveProxy: Update proxy info
    ActiveProxy-->>UI: Display metrics

    Repository->>Repository: Retrieve IP info
    Repository-->>UI: Display connection details
    
    User->>UI: Tap disconnect
    UI->>Repository: Stop connection
    Repository->>Singbox: Stop service
    Singbox->>Platform: Close VPN/tunnel
    Platform-->>Singbox: Tunnel closed
    Singbox-->>Repository: Service stopped
    Repository-->>UI: Update status to Disconnected
```

Sources: [lib/features/home/widget/connection_button.dart:57-70](), [lib/features/proxy/active/active_proxy_notifier.dart]()

## 5. Platform-Specific Implementation

### Android VPN Service

On Android, Hiddify implements proxy management through a VPN service:

```mermaid
flowchart TD
    subgraph "Android Implementation"
        VPNService["VPNService"]
        BoxService["BoxService"]
        PlatformInterface["PlatformInterfaceWrapper"]
    end

    subgraph "VPN Configuration"
        TunOptions["TunOptions"]
        VPNBuilder["VPN.Builder"]
        AddressConfig["IP Address Configuration"]
        RouteConfig["Routing Configuration"]
        PerAppProxy["Per-App Proxy Mode"]
        SystemProxy["System Proxy Integration"]
    end

    VPNService --> BoxService
    VPNService --> PlatformInterface
    VPNService --> openTun["openTun(options)"]
    
    openTun --> VPNBuilder
    VPNBuilder --> AddressConfig
    VPNBuilder --> RouteConfig
    VPNBuilder --> PerAppProxy
    VPNBuilder --> SystemProxy
    
    VPNBuilder --> establish["establish()"]
    establish --> FileDescriptor["FileDescriptor"]
```

Key features:
- Creates a VPN tunnel using Android's VpnService API
- Configures IP addresses and routing rules
- Supports per-app proxy inclusion or exclusion
- Integrates with system proxy on supported Android versions
- Handles notification and status display

Sources: [android/app/src/main/kotlin/com/hiddify/hiddify/bg/VPNService.kt:18-199]()

## 6. User Interface Components

### 6.1 ConnectionButton

The `ConnectionButton` is the primary UI component for proxy interaction:

```dart
class ConnectionButton extends HookConsumerWidget {
  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final connectionStatus = ref.watch(connectionNotifierProvider);
    final activeProxy = ref.watch(activeProxyNotifierProvider);
    final delay = activeProxy.valueOrNull?.urlTestDelay ?? 0;
    
    // Implements color changes, status text, and interaction handling
  }
}
```

Features:
- Changes color based on connection status (connected, disconnected)
- Shows connection status text
- Displays a reconnect button when configuration changes require it
- Handles experimental feature notices

Sources: [lib/features/home/widget/connection_button.dart:20-180]()

### 6.2 ActiveProxyDelayIndicator

The `ActiveProxyDelayIndicator` displays connection performance:

```dart
class ActiveProxyDelayIndicator extends HookConsumerWidget {
  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final activeProxy = ref.watch(activeProxyNotifierProvider);
    
    // Displays delay in milliseconds or timeout indication
    // Provides tap to test functionality
  }
}
```

This component:
- Shows the connection latency in milliseconds
- Indicates timeouts with a red warning
- Provides a tap target for manual URL testing
- Uses loading indicators during testing

Sources: [lib/features/proxy/active/active_proxy_delay_indicator.dart:15-85]()

## 7. Error Handling

The proxy system handles various error conditions:

| Error Type | Description | Handling |
|------------|-------------|----------|
| `ServiceNotRunning` | Proxy service is not active | Show connection button |
| `UnknownIp` | IP information unavailable | Display refresh option |
| `UnableToRetrieveIp` | Failed IP info retrieval | Show error with retry option |
| `ProxyUnexpectedFailure` | Generic proxy errors | Display error notification |

Error handling is implemented through a sealed class hierarchy:

```dart
@freezed
sealed class ProxyFailure with _$ProxyFailure, Failure {
  const ProxyFailure._();

  @With<UnexpectedFailure>()
  const factory ProxyFailure.unexpected([
    Object? error,
    StackTrace? stackTrace,
  ]) = ProxyUnexpectedFailure;

  @With<ExpectedFailure>()
  const factory ProxyFailure.serviceNotRunning() = ServiceNotRunning;

  @With<ExpectedFailure>()
  const factory ProxyFailure.unknownIp() = UnknownIp;

  @With<ExpectedMeasuredFailure>()
  const factory ProxyFailure.unableToRetrieveIp([
    Object? error,
    StackTrace? stackTrace,
  ]) = UnableToRetrieveIp;
}
```

Sources: [lib/features/proxy/model/proxy_failure.dart:8-47]()

## 8. Integration with Home Screen

The proxy management UI components are integrated into the home screen:

```dart
SliverFillRemaining(
  hasScrollBody: false,
  child: Column(
    mainAxisAlignment: MainAxisAlignment.spaceBetween,
    children: [
      const Expanded(
        child: Column(
          mainAxisSize: MainAxisSize.min,
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            ConnectionButton(),
            ActiveProxyDelayIndicator(),
          ],
        ),
      ),
      if (MediaQuery.sizeOf(context).width < 840) 
        const ActiveProxyFooter(),
    ],
  ),
)
```

This layout provides a clean, user-friendly interface with:
- Central connection button for easy access
- Delay indicator for performance monitoring
- IP information display at the bottom of the screen
- Profile details at the top of the screen

Sources: [lib/features/home/widget/home_page.dart:63-83]()

## 9. Connection Testing

The proxy system implements URL testing to measure connection performance:

```dart
TaskEither<ProxyFailure, Unit> urlTest(String groupTag_) {
  var groupTag = groupTag_;
  loggy.debug("testing group: [$groupTag]");
  if (!["auto"].contains(groupTag)) {
    loggy.warning("only auto proxy group can do url test");
  }
  groupTag = "auto";

  return exceptionHandler(
    () => singbox.urlTest(groupTag).mapLeft(ProxyUnexpectedFailure.new).run(),
    ProxyUnexpectedFailure.new,
  );
}
```

Features:
- Tests proxy performance by measuring response time
- Results displayed as milliseconds or timeout
- Throttled to prevent excessive testing
- Tap-to-test functionality through UI

Sources: [lib/features/proxy/data/proxy_repository.dart:109-122](), [lib/features/proxy/active/active_proxy_notifier.dart:95-111]()

## 10. IP Information Retrieval

The system uses multiple IP information services for redundancy:

```dart
static final Map<String, IpInfo Function(Map<String, dynamic> response)> _ipInfoSources = {
  "https://ipwho.is/": IpInfo.fromIpwhoIsJson,
  "https://api.ip.sb/geoip/": IpInfo.fromIpSbJson,
  "https://ipapi.co/json/": IpInfo.fromIpApiCoJson,
  "https://ipinfo.io/json/": IpInfo.fromIpInfoIoJson,
};
```

The `getCurrentIpInfo` method tries each service in turn until successful:

```dart
TaskEither<ProxyFailure, IpInfo> getCurrentIpInfo(CancelToken cancelToken) {
  return TaskEither.tryCatch(
    () async {
      for (final source in _ipInfoSources.entries) {
        try {
          final response = await client.get<Map<String, dynamic>>(
            source.key,
            cancelToken: cancelToken,
            proxyOnly: true,
          );
          if (response.statusCode == 200 && response.data != null) {
            return source.value(response.data!);
          }
        } catch (e) {
          continue;
        }
      }
      throw UnableToRetrieveIp();
    },
    ProxyUnexpectedFailure.new,
  );
}
```

Sources: [lib/features/proxy/data/proxy_repository.dart:124-158](), [lib/features/proxy/model/ip_info_entity.dart:5-136]()

## Conclusion

The Proxy Management system in Hiddify provides a robust framework for establishing, monitoring, and controlling proxy connections. Through a layered architecture with well-defined interfaces, it offers a responsive and intuitive user experience while handling the complexities of proxy networking across different platforms.

The system's key strengths include:
- Real-time connection status monitoring
- Performance measurement through URL testing
- Redundant IP information retrieval
- Adaptive UI components that respond to connection state
- Platform-specific implementations that integrate with native capabilities

---

# Page: Platform Integration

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

# Page: Android Implementation

# Android Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [android/app/build.gradle](android/app/build.gradle)
- [android/app/src/main/kotlin/com/hiddify/hiddify/MethodHandler.kt](android/app/src/main/kotlin/com/hiddify/hiddify/MethodHandler.kt)
- [android/app/src/main/kotlin/com/hiddify/hiddify/bg/BoxService.kt](android/app/src/main/kotlin/com/hiddify/hiddify/bg/BoxService.kt)
- [android/app/src/main/kotlin/com/hiddify/hiddify/bg/ServiceNotification.kt](android/app/src/main/kotlin/com/hiddify/hiddify/bg/ServiceNotification.kt)
- [android/app/src/main/kotlin/com/hiddify/hiddify/bg/VPNService.kt](android/app/src/main/kotlin/com/hiddify/hiddify/bg/VPNService.kt)
- [android/build.gradle](android/build.gradle)
- [android/gradle.properties](android/gradle.properties)
- [android/gradle/wrapper/gradle-wrapper.properties](android/gradle/wrapper/gradle-wrapper.properties)
- [android/settings.gradle](android/settings.gradle)
- [lib/core/localization/translations.dart](lib/core/localization/translations.dart)
- [lib/features/common/qr_code_scanner_screen.dart](lib/features/common/qr_code_scanner_screen.dart)
- [lib/features/route_rules/widget/setting_detail_chips.dart](lib/features/route_rules/widget/setting_detail_chips.dart)

</details>



This document details the Android-specific implementation in the Hiddify app, covering VPN service integration, gRPC-based communication with the native core, service lifecycle management, and platform-specific features.

## Overview

The Android implementation provides a VPN-based proxy client using Android's `VpnService` API. The architecture consists of:

- **VPN Service Layer**: `VPNService` class that manages the TUN interface and traffic routing
- **Service Orchestration**: `BoxService` class that handles lifecycle and state management
- **Native Core Integration**: Communication with the Go-based `Mobile/Libbox` core via gRPC
- **Flutter Bridge**: Method channels for setup/control and gRPC for real-time data streaming
- **Foreground Service**: Persistent notification with traffic statistics

**Android Implementation Architecture**

```mermaid
graph TB
    subgraph "Flutter Layer"
        FlutterUI["Flutter UI Widgets"]
        HiddifyCoreService["HiddifyCoreService"]
    end

    subgraph "Platform Channel"
        MethodChannel["MethodChannel\ncom.hiddify.app/method"]
    end

    subgraph "Native Android (Kotlin)"
        MainActivity["MainActivity"]
        MethodHandler["MethodHandler"]
        VPNService["VPNService"]
        BoxService["BoxService"]
        ServiceNotification["ServiceNotification"]
        Settings["Settings"]
    end

    subgraph "gRPC Communication"
        GrpcClientProvider["GrpcClientProvider"]
        CoreClient["CoreClient"]
        HelloClient["HelloClient"]
        ConfigClient["ConfigClient"]
    end

    subgraph "Native Core (Go)"
        Mobile["Mobile.setup()"]
        Libbox["Libbox"]
        GrpcServer["gRPC Server\n127.0.0.1:port"]
        SingBox["sing-box engine"]
    end

    subgraph "Android System"
        VpnServiceAPI["Android VpnService API"]
        TunInterface["TUN Interface"]
    end

    FlutterUI --> HiddifyCoreService
    HiddifyCoreService --> MethodChannel
    HiddifyCoreService --> GrpcClientProvider
    
    MethodChannel --> MethodHandler
    MethodHandler --> MainActivity
    MethodHandler --> Settings
    MainActivity --> BoxService
    
    BoxService --> VPNService
    BoxService --> ServiceNotification
    BoxService --> Mobile
    
    VPNService --> VpnServiceAPI
    VPNService --> Mobile
    VpnServiceAPI --> TunInterface
    
    ServiceNotification --> GrpcClientProvider
    GrpcClientProvider --> CoreClient
    CoreClient --> GrpcServer
    
    Mobile --> Libbox
    Mobile --> GrpcServer
    Libbox --> SingBox
    GrpcServer --> SingBox
    
    SingBox --> TunInterface
```

Sources:
- [android/app/src/main/kotlin/com/hiddify/hiddify/bg/VPNService.kt]()
- [android/app/src/main/kotlin/com/hiddify/hiddify/bg/BoxService.kt]()
- [android/app/src/main/kotlin/com/hiddify/hiddify/MethodHandler.kt]()
- [android/app/src/main/kotlin/com/hiddify/hiddify/bg/ServiceNotification.kt]()

## Build Configuration

The Android build uses Gradle with several specialized plugins and dependencies.

### Gradle Plugins

**Gradle Build Plugins**

| Plugin | Version | Purpose |
|--------|---------|---------|
| `com.android.application` | 8.6.0 | Android application build |
| `org.jetbrains.kotlin.android` | 2.1.0 | Kotlin language support |
| `dev.flutter.flutter-gradle-plugin` | - | Flutter integration |
| `com.google.protobuf` | 0.9.4 | Protocol Buffers code generation |
| `com.squareup.wire` | 5.3.1 | Protobuf/gRPC client generation |

Sources:
- [android/app/build.gradle:2-8]()
- [android/settings.gradle:20-24]()

### Wire Configuration

The build uses Wire for generating Kotlin code from protobuf definitions:

```
wire {
    kotlin { android = true }
    protoPath { srcDir 'src/main/protos' }
    sourcePath { srcDir 'src/main/protos/' }
}
```

Sources:
- [android/app/build.gradle:10-21]()

### Key Dependencies

**Core Dependencies**

| Dependency | Version | Purpose |
|------------|---------|---------|
| `androidx.core:core-ktx` | 1.16.0 | Android KTX extensions |
| `androidx.lifecycle:lifecycle-livedata-ktx` | 2.8.7 | Lifecycle-aware components |
| `com.squareup.wire:wire-grpc-client` | 5.3.1 | gRPC client implementation |
| `io.grpc:grpc-okhttp` | 1.64.0 | gRPC OkHttp transport |
| `io.grpc:grpc-protobuf-lite` | 1.64.0 | Protobuf lite for gRPC |
| `io.grpc:grpc-stub` | 1.64.0 | gRPC stub generation |
| `com.google.code.gson:gson` | 2.11.0 | JSON serialization |

Sources:
- [android/app/build.gradle:136-155]()

### Build Targets

The app supports three ABIs with ABI splits enabled:

- `arm64-v8a` - 64-bit ARM
- `armeabi-v7a` - 32-bit ARM
- `x86_64` - 64-bit Intel/AMD

A universal APK is also generated that includes all ABIs.

Sources:
- [android/app/build.gradle:82-91]()
- [android/app/build.gradle:111-115]()

### Compilation Settings

- **Compile SDK**: 36
- **Target SDK**: 36
- **Min SDK**: From Flutter configuration
- **NDK Version**: 28.2.13676358
- **Java Compatibility**: Java 17
- **Kotlin JVM Target**: 17

Sources:
- [android/app/build.gradle:54-67]()

## Native Service Implementation

### VPNService Class

The `VPNService` class extends Android's `VpnService` and implements `PlatformInterfaceWrapper` to integrate with the native core.

**VPNService Class Structure**

```mermaid
classDiagram
    class VPNService {
        -BoxService service
        +boolean systemProxyAvailable
        +boolean systemProxyEnabled
        +onStartCommand() int
        +onBind() IBinder
        +onDestroy() void
        +onRevoke() void
        +openTun(TunOptions) int
        +autoDetectInterfaceControl(int) void
        +addIncludePackage(Builder, String) void
        +addExcludePackage(Builder, String) void
    }
    
    class PlatformInterfaceWrapper {
        <<interface>>
        +autoDetectInterfaceControl(int) void
        +openTun(TunOptions) int
        +sendNotification(Notification) void
    }
    
    class AndroidVpnService {
        <<Android API>>
        +prepare(Context) Intent
        +protect(int) boolean
        +Builder() VpnService.Builder
        +establish() ParcelFileDescriptor
    }
    
    class BoxService {
        -Service service
        -PlatformInterface platformInterface
        +onStartCommand() int
        +onBind(Intent) IBinder
        +onDestroy() void
        +onRevoke() void
    }
    
    VPNService --|> AndroidVpnService
    VPNService ..|> PlatformInterfaceWrapper
    VPNService *-- BoxService
```

Sources:
- [android/app/src/main/kotlin/com/hiddify/hiddify/bg/VPNService.kt:20-220]()

The `VPNService` delegates lifecycle management to the `BoxService` instance while implementing the platform-specific TUN interface setup.

Sources:
- [android/app/src/main/kotlin/com/hiddify/hiddify/bg/VPNService.kt:26-49]()

### TUN Interface Configuration

The `openTun` method configures the VPN interface when called by the native core:

**TUN Configuration Steps**

1. **Permission Verification**: Checks VPN permission with retry logic (up to 20 attempts)
2. **Builder Creation**: Creates `VpnService.Builder` with session name "hiddify"
3. **MTU Setup**: Sets MTU from `TunOptions.mtu`
4. **Address Configuration**: Adds IPv4 and IPv6 addresses from options
5. **DNS Setup**: Configures DNS server if auto-route is enabled
6. **Route Configuration**: Sets up routing tables (includes/excludes based on Android version)
7. **Per-App Proxy**: Applies include/exclude package lists if enabled
8. **System Proxy**: Configures HTTP proxy for Android Q+ if enabled
9. **Interface Establishment**: Calls `builder.establish()` to create TUN interface
10. **File Descriptor Return**: Returns the file descriptor to the native core

Sources:
- [android/app/src/main/kotlin/com/hiddify/hiddify/bg/VPNService.kt:77-213]()

### BoxService Lifecycle Manager

The `BoxService` class orchestrates the service lifecycle and manages the native core.

**BoxService State Management**

```mermaid
stateDiagram-v2
    [*] --> Stopped
    Stopped --> Starting: onStartCommand()
    Starting --> Started: Mobile.setup() + Mobile.start()
    Started --> Starting: serviceReload()
    Started --> Stopping: stopService()
    Starting --> Stopped: Error
    Stopping --> Stopped: Mobile.close()
    Stopped --> [*]
    
    note right of Starting
        - Initialize directories
        - Setup Mobile core
        - Create TUN interface
        - Start notification
    end note
    
    note right of Started
        - Core is running
        - gRPC server active
        - Traffic flowing
        - Dynamic notification
    end note
```

Sources:
- [android/app/src/main/kotlin/com/hiddify/hiddify/bg/BoxService.kt:114-116]()

### Service Initialization

The initialization process in `BoxService` involves:

**Initialization Sequence**

1. **One-time Setup** (static, first run only):
   - Set Go runtime flags (`GODEBUG`, `GOGC`)
   - Create directory structure (base, working, temp)
   - Redirect stderr to log file

2. **Per-start Setup**:
   - Register broadcast receivers (service close, idle mode)
   - Post Starting status
   - Validate configuration path
   - Setup network monitor
   - Configure memory limits

3. **Core Setup**:
   - Call `Mobile.setup()` with `SetupOptions`
   - Configure base/working/temp directories
   - Set gRPC listen address
   - Enable debug mode if configured

4. **Service Start**:
   - Conditionally call `Mobile.start()` based on settings
   - Update notification
   - Post Started status

Sources:
- [android/app/src/main/kotlin/com/hiddify/hiddify/bg/BoxService.kt:56-90]()
- [android/app/src/main/kotlin/com/hiddify/hiddify/bg/BoxService.kt:139-206]()

### Service Start Sequence

**Service Startup Flow**

```mermaid
sequenceDiagram
    participant Flutter
    participant MethodHandler
    participant MainActivity
    participant BoxService
    participant VPNService
    participant Mobile
    participant Libbox

    Flutter->>MethodHandler: start(path, name, debug, grpcPort)
    MethodHandler->>MainActivity: startService()
    MainActivity->>BoxService: start()
    
    Note over BoxService: Status.Starting
    
    BoxService->>BoxService: initialize()
    Note over BoxService: Setup directories<br/>Register receivers
    
    BoxService->>BoxService: startService()
    BoxService->>Mobile: setup(SetupOptions)
    Note over Mobile: basePath, workingDir<br/>mode=4, listen=127.0.0.1:port<br/>fixAndroidStack, debug
    
    Mobile->>Libbox: Initialize core
    Mobile->>Mobile: Start gRPC server
    
    BoxService->>VPNService: (openTun callback)
    VPNService->>VPNService: prepare() & verify permission
    VPNService->>VPNService: Build VPN interface
    Note over VPNService: MTU, addresses, routes<br/>per-app proxy, system proxy
    VPNService->>VPNService: establish()
    VPNService-->>Mobile: Return file descriptor
    
    Mobile->>Libbox: Configure with TUN fd
    
    alt startCoreAfterStartingService = true
        BoxService->>Mobile: start("", "")
        Mobile->>Libbox: Start sing-box engine
    end
    
    Note over BoxService: Status.Started
    
    BoxService->>ServiceNotification: start()
    ServiceNotification->>ServiceNotification: startListenSystemInfo()
    
    BoxService-->>MethodHandler: success
    MethodHandler-->>Flutter: success(true)
```

Sources:
- [android/app/src/main/kotlin/com/hiddify/hiddify/MethodHandler.kt:113-134]()
- [android/app/src/main/kotlin/com/hiddify/hiddify/bg/BoxService.kt:139-206]()
- [android/app/src/main/kotlin/com/hiddify/hiddify/bg/VPNService.kt:77-213]()

## Flutter-Native Communication

The Android implementation uses two communication mechanisms: Method Channels for control operations and gRPC for real-time data streaming.

### Method Channel Integration

The `MethodHandler` class implements a Flutter plugin that handles method calls on the channel `com.hiddify.app/method`.

**Method Channel Operations**

```mermaid
graph LR
    subgraph "Flutter (Dart)"
        HiddifyCoreService_Android["HiddifyCoreService\n(Android)"]
    end
    
    subgraph "Method Channel"
        Channel["com.hiddify.app/method"]
    end
    
    subgraph "Native (Kotlin)"
        MethodHandler["MethodHandler"]
    end
    
    subgraph "Operations"
        Setup["setup(baseDir, workingDir, tempDir, debug, mode, grpcPort)"]
        Start["start(path, name, debug, grpcPort)"]
        Stop["stop()"]
        AddKey["add_grpc_client_public_key(clientPublicKey)"]
        GetKey["get_grpc_server_public_key()"]
    end
    
    HiddifyCoreService_Android --> Channel
    Channel --> MethodHandler
    
    MethodHandler --> Setup
    MethodHandler --> Start
    MethodHandler --> Stop
    MethodHandler --> AddKey
    MethodHandler --> GetKey
```

Sources:
- [android/app/src/main/kotlin/com/hiddify/hiddify/MethodHandler.kt:22-39]()
- [android/app/src/main/kotlin/com/hiddify/hiddify/MethodHandler.kt:53-179]()

### Setup Method

The `setup` method initializes the native core without starting the VPN:

**Setup Parameters**
- `baseDir`: Base directory for core files
- `workingDir`: Working directory for runtime files
- `tempDir`: Temporary files directory
- `debug`: Enable debug logging
- `mode`: Service mode (4 for Android)
- `grpcPort`: Port for gRPC server (e.g., 6565)

The setup calls `Mobile.setup()` with `SetupOptions` but passes `null` for `PlatformInterface` since no VPN is needed yet.

Sources:
- [android/app/src/main/kotlin/com/hiddify/hiddify/MethodHandler.kt:76-110]()

### Start Method

The `start` method initiates the VPN service:

**Start Parameters**
- `path`: Configuration file path
- `name`: Profile name for notification
- `debug`: Enable debug mode
- `grpcPort`: gRPC server port

The method stores these in `Settings`, then calls `MainActivity.startService()` which triggers the Android service lifecycle.

Sources:
- [android/app/src/main/kotlin/com/hiddify/hiddify/MethodHandler.kt:113-134]()

### Stop Method

The `stop` method terminates the VPN service by calling `BoxService.stop()`, which broadcasts a close intent.

Sources:
- [android/app/src/main/kotlin/com/hiddify/hiddify/MethodHandler.kt:136-149]()

### gRPC Key Exchange

Two methods handle secure gRPC communication:

1. **add_grpc_client_public_key**: Receives Flutter's public key and stores it in `Settings.grpcFlutterPublicKey`
2. **get_grpc_server_public_key**: Returns the native core's public key via `Mobile.getServerPublicKey()`

These enable encrypted gRPC communication between Flutter and the native core.

Sources:
- [android/app/src/main/kotlin/com/hiddify/hiddify/MethodHandler.kt:55-74]()

## gRPC Communication

The native core exposes a gRPC server for real-time communication. Flutter connects to this server for status updates, statistics, and control operations.

### gRPC Architecture

**gRPC Client Usage in Android**

```mermaid
graph TB
    subgraph "Flutter Layer"
        HiddifyCoreService["HiddifyCoreService"]
        GrpcClient_Flutter["GrpcClient\n(Wire/OkHttp)"]
    end
    
    subgraph "Native Android"
        ServiceNotification["ServiceNotification"]
        GrpcClientProvider["GrpcClientProvider"]
    end
    
    subgraph "gRPC Services"
        CoreClient["CoreClient\n(status, info, control)"]
        HelloClient["HelloClient\n(health check)"]
        ConfigClient["ConfigClient\n(validation)"]
    end
    
    subgraph "Native Core"
        GrpcServer["gRPC Server\n127.0.0.1:grpcPort"]
        CoreService["Core Service\n(Go implementation)"]
    end
    
    HiddifyCoreService --> GrpcClient_Flutter
    GrpcClient_Flutter --> GrpcServer
    
    ServiceNotification --> GrpcClientProvider
    GrpcClientProvider --> CoreClient
    CoreClient --> GrpcServer
    
    GrpcServer --> CoreService
```

Sources:
- [android/app/src/main/kotlin/com/hiddify/hiddify/bg/ServiceNotification.kt:33]()
- [android/app/src/main/kotlin/com/hiddify/hiddify/bg/ServiceNotification.kt:184]()

### Service Notification with gRPC

The `ServiceNotification` class uses gRPC to poll system information for dynamic notifications.

**Dynamic Notification Flow**

```mermaid
sequenceDiagram
    participant SN as ServiceNotification
    participant GCP as GrpcClientProvider
    participant CC as CoreClient
    participant Core as Native Core
    participant NM as NotificationManager

    SN->>SN: start()
    SN->>SN: startListenSystemInfo()
    
    loop Every 1 second
        SN->>GCP: grpcClient.create(CoreClient)
        GCP-->>SN: CoreClient instance
        SN->>CC: GetSystemInfo()
        CC->>Core: gRPC call
        Core-->>CC: SystemInfo(uplink_total, downlink_total, current_outbound, current_profile)
        CC-->>SN: SystemInfo
        
        SN->>SN: Calculate deltas
        Note over SN: uplink = current - previous<br/>downlink = current - previous
        
        SN->>SN: Format traffic
        Note over SN: Libbox.formatBytes(uplink)/s ↑<br/>Libbox.formatBytes(downlink)/s ↓
        
        SN->>NM: Update notification
        Note over NM: Title: current_profile<br/>Content: traffic + current_outbound
    end
```

Sources:
- [android/app/src/main/kotlin/com/hiddify/hiddify/bg/ServiceNotification.kt:124-132]()
- [android/app/src/main/kotlin/com/hiddify/hiddify/bg/ServiceNotification.kt:176-204]()

### SystemInfo Structure

The `SystemInfo` message from gRPC includes:
- `uplink_total`: Total bytes uploaded
- `downlink_total`: Total bytes downloaded  
- `current_outbound`: Active outbound server name
- `current_profile`: Active profile name

The notification calculates per-second rates by comparing consecutive readings.

Sources:
- [android/app/src/main/kotlin/com/hiddify/hiddify/bg/ServiceNotification.kt:142-151]()

## Per-App Proxy Management

The Android implementation supports selective routing of traffic based on application package names using Android's VPN API.

### Proxy Modes

**Per-App Proxy Configuration Flow**

```mermaid
graph TB
    ConfigureTun["openTun(TunOptions)"]
    CheckSettings{"Settings.perAppProxyEnabled?"}
    
    CheckMode{"Settings.perAppProxyMode"}
    
    IncludeMode["INCLUDE Mode"]
    ExcludeMode["EXCLUDE Mode"]
    
    AddAllowed["For each app in perAppProxyList:<br/>builder.addAllowedApplication(packageName)"]
    AddDisallowed["For each app in perAppProxyList:<br/>builder.addDisallowedApplication(packageName)<br/>+ Always exclude own package"]
    
    CheckTunOptions{"TunOptions has<br/>package filters?"}
    
    UseIncludePackage["For each in includePackage:<br/>builder.addAllowedApplication()"]
    UseExcludePackage["For each in excludePackage:<br/>builder.addDisallowedApplication()<br/>+ Always exclude own package"]
    
    EstablishTun["builder.establish()"]
    
    ConfigureTun --> CheckSettings
    CheckSettings -->|Yes| CheckMode
    CheckSettings -->|No| CheckTunOptions
    
    CheckMode -->|INCLUDE| IncludeMode
    CheckMode -->|EXCLUDE| ExcludeMode
    
    IncludeMode --> AddAllowed
    ExcludeMode --> AddDisallowed
    
    AddAllowed --> EstablishTun
    AddDisallowed --> EstablishTun
    
    CheckTunOptions -->|includePackage.hasNext()| UseIncludePackage
    CheckTunOptions -->|excludePackage.hasNext()| UseExcludePackage
    CheckTunOptions -->|None| UseExcludePackage
    
    UseIncludePackage --> EstablishTun
    UseExcludePackage --> EstablishTun
```

Sources:
- [android/app/src/main/kotlin/com/hiddify/hiddify/bg/VPNService.kt:163-194]()

### Include/Exclude Implementation

The `VPNService` provides helper methods for managing package lists:

**addIncludePackage()**
- Adds a package to the VPN whitelist using `builder.addAllowedApplication()`
- Skips the app's own package to prevent VPN loop
- Catches `NameNotFoundException` for invalid packages

**addExcludePackage()**
- Adds a package to the VPN blacklist using `builder.addDisallowedApplication()`
- Used for both exclude mode and as fallback

Sources:
- [android/app/src/main/kotlin/com/hiddify/hiddify/bg/VPNService.kt:57-75]()

### Settings Integration

Per-app proxy settings are stored in the `Settings` singleton:

- `Settings.perAppProxyEnabled`: Boolean flag to enable the feature
- `Settings.perAppProxyMode`: Enum value (`PerAppProxyMode.INCLUDE` or `PerAppProxyMode.EXCLUDE`)
- `Settings.perAppProxyList`: List of package names to include/exclude

When these settings are not used, the implementation falls back to `TunOptions.includePackage` and `TunOptions.excludePackage` from the native core configuration.

Sources:
- [android/app/src/main/kotlin/com/hiddify/hiddify/bg/VPNService.kt:163-176]()

## Service Notification

The Android service runs as a foreground service with a persistent notification displaying connection status and traffic statistics.

### Notification Configuration

The `ServiceNotification` class manages the notification lifecycle:

**Notification Components**

| Component | Configuration |
|-----------|---------------|
| **Channel ID** | `"service"` |
| **Channel Name** | `"hiddify service"` |
| **Importance** | `IMPORTANCE_LOW` (no sound/vibration) |
| **Icon** | `R.drawable.ic_stat_logo` |
| **Category** | `CATEGORY_SERVICE` |
| **Priority** | `PRIORITY_LOW` |
| **Ongoing** | `true` (cannot be dismissed) |

Sources:
- [android/app/src/main/kotlin/com/hiddify/hiddify/bg/ServiceNotification.kt:49-106]()

### Dynamic Notification Updates

When `Settings.dynamicNotification` is enabled, the notification displays live traffic statistics.

**Notification Content**

- **Title**: Active profile name (from `SystemInfo.current_profile`)
- **Content**: 
  - Upload speed: `Libbox.formatBytes(uplink)/s ↑`
  - Download speed: `Libbox.formatBytes(downlink)/s ↓`
  - Current outbound: `SystemInfo.current_outbound`

**Update Mechanism**:
1. Polls `CoreClient.GetSystemInfo()` every 1 second
2. Calculates delta from previous reading for per-second rate
3. Formats bytes using `Libbox.formatBytes()`
4. Updates notification via `NotificationManager`

Sources:
- [android/app/src/main/kotlin/com/hiddify/hiddify/bg/ServiceNotification.kt:142-151]()
- [android/app/src/main/kotlin/com/hiddify/hiddify/bg/ServiceNotification.kt:176-204]()

### Screen State Management

The notification responds to screen state changes to conserve battery:

- **Screen ON**: Starts polling system info via `startListenSystemInfo()`
- **Screen OFF**: Stops polling via `stopListenSystemInfo()`

This is implemented using a `BroadcastReceiver` registered for `ACTION_SCREEN_ON` and `ACTION_SCREEN_OFF`.

Sources:
- [android/app/src/main/kotlin/com/hiddify/hiddify/bg/ServiceNotification.kt:134-140]()
- [android/app/src/main/kotlin/com/hiddify/hiddify/bg/ServiceNotification.kt:153-163]()

### Stop Action

The notification includes an action button to quickly stop the service:

- **Label**: `R.string.stop` (localized "Stop")
- **Action**: Broadcasts `Action.SERVICE_CLOSE` intent
- **Handler**: `BoxService` receives broadcast and calls `stopService()`

Sources:
- [android/app/src/main/kotlin/com/hiddify/hiddify/bg/ServiceNotification.kt:93-105]()

## System Proxy Integration

On Android 10 (API level 29) and above, the VPN can configure a system-wide HTTP proxy using the `VpnService.Builder.setHttpProxy()` API.

### System Proxy Configuration

**System Proxy Setup Logic**

```mermaid
graph TB
    CheckHTTP{"TunOptions.isHTTPProxyEnabled?"}
    CheckVersion{"Build.VERSION.SDK_INT >= Q?"}
    
    SetAvailable["systemProxyAvailable = true"]
    CheckEnabled{"Settings.systemProxyEnabled?"}
    
    SetProxy["builder.setHttpProxy(<br/>ProxyInfo.buildDirectProxy(<br/>  httpProxyServer,<br/>  httpProxyServerPort))"]
    
    NoProxy["systemProxyAvailable = false<br/>systemProxyEnabled = false"]
    
    Establish["builder.establish()"]
    
    CheckHTTP -->|Yes| CheckVersion
    CheckHTTP -->|No| NoProxy
    CheckVersion -->|Yes| SetAvailable
    CheckVersion -->|No| NoProxy
    
    SetAvailable --> CheckEnabled
    CheckEnabled -->|Yes| SetProxy
    CheckEnabled -->|No| Establish
    
    SetProxy --> Establish
    NoProxy --> Establish
```

Sources:
- [android/app/src/main/kotlin/com/hiddify/hiddify/bg/VPNService.kt:197-208]()

### System Proxy Parameters

When enabled, the system proxy is configured with:

- **Server**: `TunOptions.httpProxyServer` (typically "127.0.0.1")
- **Port**: `TunOptions.httpProxyServerPort` (e.g., 2080)
- **Type**: Direct proxy (no authentication)

The system proxy allows non-VPN-aware apps to use the HTTP proxy provided by the sing-box core.

### Availability Status

The `VPNService` maintains two flags:

- `systemProxyAvailable`: Set to `true` if device supports system proxy (Android Q+) and core provides HTTP proxy
- `systemProxyEnabled`: Set to `true` if user has enabled the feature via `Settings.systemProxyEnabled`

These flags can be queried via `BoxService.getSystemProxyStatus()`.

Sources:
- [android/app/src/main/kotlin/com/hiddify/hiddify/bg/VPNService.kt:55-56]()
- [android/app/src/main/kotlin/com/hiddify/hiddify/bg/BoxService.kt:239-246]()

## Build Configuration

The app uses Gradle for building and supports multiple ABIs (Application Binary Interfaces):

- arm64-v8a (64-bit ARM)
- armeabi-v7a (32-bit ARM)
- x86_64 (64-bit x86)

The build configuration also includes setup for:
- Signing configurations for release builds
- NDK configuration for native code
- Multi-dex support for large app sizes
- View binding and AIDL features

Sources:
- [android/app/build.gradle]()
- [android/build.gradle]()
- [android/settings.gradle]()
- [android/gradle/wrapper/gradle-wrapper.properties]()

## Platform Feature Integration

### Quick Toggle Shortcut

The app provides a home screen shortcut for quickly toggling the VPN connection:

```mermaid
flowchart TB
    ShortcutActivity["ShortcutActivity"]
    CheckAction{"Intent Action?"}
    CreateShortcut["Create Shortcut"]
    ToggleService["Toggle Service"]
    CheckStatus{"Service Status?"}
    StartService["Start Service"]
    StopService["Stop Service"]
    
    ShortcutActivity --> CheckAction
    CheckAction -->|"CREATE_SHORTCUT"| CreateShortcut
    CheckAction -->|"MAIN"| ToggleService
    ToggleService --> CheckStatus
    CheckStatus -->|"Started"| StopService
    CheckStatus -->|"Stopped"| StartService
```

Sources:
- [android/app/src/main/kotlin/com/hiddify/hiddify/ShortcutActivity.kt]()
- [android/app/src/main/res/xml/shortcuts.xml]()

### Camera Integration for QR Scanning

The app uses the device camera for scanning QR codes to import profile configurations:

1. Requests camera permissions using `FlutterEasyPermission`
2. Utilizes `MobileScanner` for QR code detection
3. Provides user-friendly permission handling

Sources:
- [lib/features/common/qr_code_scanner_screen.dart]()

## Integration with Singbox Service

The Android implementation integrates with the cross-platform `SingboxService` interface through the `PlatformSingboxService` class, which delegates platform-specific operations to the native Android implementation.

```mermaid
classDiagram
    class SingboxService {
        +init()
        +setup(Directories, bool)
        +validateConfigByPath(String, String, bool)
        +changeOptions(SingboxConfigOption)
        +generateFullConfigByPath(String)
        +start(String, String, bool)
        +stop()
        +restart(String, String, bool)
        +watchStatus()
        +watchStats()
        +watchGroups()
        +watchActiveGroups()
        +selectOutbound(String, String)
        +urlTest(String)
        +watchLogs(String)
        +clearLogs()
    }
    
    class PlatformSingboxService {
        -ValueStream<SingboxStatus> _status
        +init()
        +setup(Directories, bool)
        +validateConfigByPath(String, String, bool)
        +changeOptions(SingboxConfigOption)
        +generateFullConfigByPath(String)
        +start(String, String, bool)
        +stop()
        +restart(String, String, bool)
        +watchStatus()
        +watchStats()
        +watchGroups()
        +watchActiveGroups()
        +selectOutbound(String, String)
        +urlTest(String)
        +watchLogs(String)
        +clearLogs()
    }
    
    class FFISingboxService {
        -ValueStream<SingboxStatus> _status
        +init()
        +setup(Directories, bool)
        +validateConfigByPath(String, String, bool)
        +changeOptions(SingboxConfigOption)
        +generateFullConfigByPath(String)
        +start(String, String, bool)
        +stop()
        +restart(String, String, bool)
        +watchStatus()
        +watchStats()
        +watchGroups()
        +watchActiveGroups()
        +selectOutbound(String, String)
        +urlTest(String)
        +watchLogs(String)
        +clearLogs()
    }
    
    SingboxService <|.. PlatformSingboxService: implements
    SingboxService <|.. FFISingboxService: implements
```

The factory method in `SingboxService` returns `PlatformSingboxService` for Android and iOS platforms, and `FFISingboxService` for desktop platforms.

Sources:
- [lib/singbox/service/singbox_service.dart]()
- [lib/singbox/service/platform_singbox_service.dart]()
- [lib/singbox/service/ffi_singbox_service.dart]()

---

# Page: iOS Implementation

# iOS Implementation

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



This page documents the iOS-specific implementation of Hiddify, including the Network Extension architecture, VPN management, native Swift code, and build configuration. For Android-specific implementation details, see [Android Implementation](#5.1). For desktop platform implementations, see [Desktop Implementation](#5.3).

**Scope**: This document covers the iOS Network Extension provider, Swift native code layer, Flutter-to-native communication mechanisms, HiddifyCore framework integration, and iOS-specific build processes.

---

## Architecture Overview

The iOS implementation follows Apple's Network Extension framework requirements, utilizing a two-process architecture:

1. **Main App Process** (`Runner`): Flutter application with VPN management UI
2. **Network Extension Process** (`HiddifyPacketTunnel`): System VPN provider running the proxy core

```mermaid
graph TB
    subgraph "Main App (Runner)"
        FlutterUI["Flutter UI Layer"]
        AppDelegate["AppDelegate.swift"]
        VPNManager["VPNManager.swift"]
        MethodHandler["MethodHandler.swift"]
        EventHandlers["Event Handlers<br/>(Status, Alerts, Logs)"]
    end
    
    subgraph "Network Extension (HiddifyPacketTunnel)"
        PacketTunnelProvider["PacketTunnelProvider.swift"]
        ExtensionProvider["ExtensionProvider.swift"]
        SingBox["SingBox.swift"]
        TrafficReader["TrafficReader.swift"]
        CommandClient["CommandClient.swift"]
    end
    
    subgraph "Shared Components"
        FilePath["FilePath.swift"]
        Logger["Logger.swift"]
        VPNConfig["VPNConfig.swift"]
        Stored["Stored.swift"]
    end
    
    subgraph "Native Core"
        HiddifyCoreFramework["HiddifyCore.xcframework<br/>(Go-based libbox)"]
        gRPCServer["gRPC Server<br/>Port 17078/17079"]
    end
    
    FlutterUI --> AppDelegate
    AppDelegate --> VPNManager
    AppDelegate --> MethodHandler
    MethodHandler --> EventHandlers
    
    VPNManager -->|"NEVPNManager API"| PacketTunnelProvider
    
    PacketTunnelProvider --> ExtensionProvider
    ExtensionProvider --> SingBox
    SingBox --> HiddifyCoreFramework
    PacketTunnelProvider --> TrafficReader
    
    MethodHandler -->|"gRPC"| gRPCServer
    CommandClient -->|"gRPC"| gRPCServer
    
    SingBox --> gRPCServer
    gRPCServer --> HiddifyCoreFramework
    
    VPNManager -.->|"Shared"| FilePath
    PacketTunnelProvider -.->|"Shared"| FilePath
    VPNManager -.->|"Shared"| Logger
    PacketTunnelProvider -.->|"Shared"| Logger
    VPNManager -.->|"Shared"| VPNConfig
    VPNManager -.->|"Shared"| Stored
```

**Sources**: 
- [ios/Runner.xcodeproj/project.pbxproj:1-600]()
- [lib/hiddifycore/core_interface/core_interface_mobile.dart:1-210]()

---

## Network Extension Implementation

### PacketTunnelProvider

The `PacketTunnelProvider` class is the entry point for iOS VPN functionality, conforming to Apple's `NEPacketTunnelProvider` protocol. It manages the VPN tunnel lifecycle and coordinates with the proxy core.

**Key Responsibilities**:
- Initialize VPN tunnel when system activates the extension
- Start/stop the HiddifyCore proxy engine
- Handle configuration updates from the main app
- Monitor traffic and report statistics
- Clean up resources on tunnel teardown

**File Structure**:
```
ios/HiddifyPacketTunnel/
├── PacketTunnelProvider.swift      # Main VPN provider
├── TrafficReader.swift              # Traffic statistics
├── Logger.swift                     # Logging utilities
├── Info.plist                       # Extension configuration
├── HiddifyPacketTunnel.entitlements # Required capabilities
└── SingBox/
    ├── ExtensionProvider.swift      # Core lifecycle manager
    ├── ExtensionPlatformInterface.swift
    ├── Extension+RunBlocking.swift
    └── SingBox.swift                # Core wrapper
```

**Process Lifecycle**:

```mermaid
sequenceDiagram
    participant System as "iOS System"
    participant Tunnel as "PacketTunnelProvider"
    participant Extension as "ExtensionProvider"
    participant Core as "HiddifyCore"
    participant gRPC as "gRPC Server"
    
    System->>Tunnel: startTunnel(options)
    activate Tunnel
    
    Tunnel->>Extension: setup(configPath, name)
    Extension->>Core: Initialize libbox
    Core->>gRPC: Start server (port 17079)
    gRPC-->>Extension: Server ready
    
    Extension->>Core: start(config)
    Core-->>Extension: Started
    Extension-->>Tunnel: Success
    
    Tunnel->>System: Configure tunnel settings
    Tunnel->>System: setTunnelNetworkSettings()
    System-->>Tunnel: Tunnel active
    
    loop Traffic Flow
        System->>Tunnel: Network packets
        Tunnel->>Core: Process through libbox
        Core->>Tunnel: Proxied packets
        Tunnel->>System: Return to network
    end
    
    System->>Tunnel: stopTunnel()
    Tunnel->>Extension: shutdown()
    Extension->>Core: stop()
    Core->>gRPC: Close server
    deactivate Tunnel
```

**Sources**:
- [ios/Runner.xcodeproj/project.pbxproj:80-105]()
- [lib/hiddifycore/core_interface/core_interface_mobile.dart:103-141]()

---

## VPN Management Layer

### VPNManager.swift

The `VPNManager` class in the main app process orchestrates VPN operations using Apple's `NEVPNManager` API. It provides a Swift-native interface between Flutter's Dart code and iOS VPN services.

**Core Functions**:
- **Connection Management**: Start, stop, and monitor VPN status
- **Configuration**: Apply proxy settings and create NEVPNProtocol configuration
- **State Observation**: Monitor VPN status changes and report to Flutter
- **Permission Handling**: Request and validate VPN permissions

**Communication Flow**:

```mermaid
graph LR
    subgraph "Flutter Layer"
        ConnectionRepository["ConnectionRepository"]
        CoreInterface["CoreInterfaceMobile"]
    end
    
    subgraph "Method Channel Bridge"
        MethodChannel["MethodChannel<br/>com.hiddify.app/method"]
        EventChannel["EventChannel<br/>service.status"]
        AlertsChannel["EventChannel<br/>service.alerts"]
    end
    
    subgraph "Swift Native Layer"
        MethodHandler["MethodHandler.swift"]
        StatusHandler["StatusEventHandler.swift"]
        AlertsHandler["AlertsEventHandler.swift"]
        VPNManager["VPNManager.swift"]
    end
    
    subgraph "iOS System"
        NEVPNManager["NEVPNManager"]
        PacketTunnel["PacketTunnelProvider<br/>(Extension Process)"]
    end
    
    ConnectionRepository -->|"Dart"| CoreInterface
    CoreInterface -->|"MethodChannel.invokeMethod"| MethodChannel
    MethodChannel --> MethodHandler
    MethodHandler --> VPNManager
    
    VPNManager -->|"NEVPNManager.shared()"| NEVPNManager
    NEVPNManager -->|"startVPNTunnel()"| PacketTunnel
    
    NEVPNManager -.->|"Status notifications"| VPNManager
    VPNManager -.-> StatusHandler
    StatusHandler -.-> EventChannel
    EventChannel -.->|"Stream events"| CoreInterface
    
    VPNManager -.-> AlertsHandler
    AlertsHandler -.-> AlertsChannel
    AlertsChannel -.->|"Stream events"| CoreInterface
```

**Method Channel Operations** (defined in `CoreInterfaceMobile`):
- `setup`: Initialize core with directories and configuration
- `start`: Activate VPN tunnel with config path
- `stop`: Deactivate VPN tunnel
- `reset`: Force reset tunnel (iOS-specific)

**Sources**:
- [lib/hiddifycore/core_interface/core_interface_mobile.dart:22-178]()
- [ios/Runner.xcodeproj/project.pbxproj:197-222]()

---

## Communication Infrastructure

### Method Channels

The iOS implementation uses Flutter's platform channels for bidirectional communication between Dart and Swift code.

**Channel Definitions**:

| Channel Name | Type | Purpose |
|--------------|------|---------|
| `com.hiddify.app/method` | `MethodChannel` | Invoke VPN operations (start, stop, setup) |
| `com.hiddify.app/service.status` | `EventChannel` | Stream VPN status changes |
| `com.hiddify.app/service.alerts` | `EventChannel` | Stream error/alert events |

**Event Stream Structure**:

```dart
// Status Event (lib/singbox/model/core_status.dart)
{
  "status": "Started" | "Stopped" | "Starting" | "Stopping",
  "alert": "requestVPNPermission" | "createService" | ...,
  "message": "Optional error message"
}
```

**Sources**:
- [lib/hiddifycore/core_interface/core_interface_mobile.dart:23-26]()
- [lib/singbox/model/core_status.dart:17-35]()

### gRPC Communication

Both the main app and Network Extension communicate with HiddifyCore through gRPC for control operations and data streaming.

**Port Configuration**:
- **Port 17078** (`portFront`): Main app gRPC client
- **Port 17079** (`portBack`): Network Extension gRPC client

**gRPC Clients**:

```mermaid
graph TB
    subgraph "Main App Process"
        FgClient["fgClient: CoreClient<br/>Port 17078"]
        FgHello["HelloClient<br/>Health checks"]
    end
    
    subgraph "Extension Process"
        BgClient["bgClient: CoreClient<br/>Port 17079"]
        CommandClient["CommandClient.swift<br/>Control operations"]
    end
    
    subgraph "HiddifyCore"
        FgServer["gRPC Server<br/>127.0.0.1:17078"]
        BgServer["gRPC Server<br/>127.0.0.1:17079"]
        CoreEngine["sing-box Engine"]
    end
    
    FgClient -->|"Parse, ChangeSettings"| FgServer
    FgHello -->|"SayHello()"| FgServer
    BgClient -->|"Start, Stop, Restart"| BgServer
    CommandClient -->|"SelectOutbound, UrlTest"| BgServer
    
    FgServer --> CoreEngine
    BgServer --> CoreEngine
```

**gRPC Service Methods Used**:
- `Parse`: Validate and parse configuration files
- `ChangeHiddifySettings`: Update runtime settings
- `Start`: Begin proxy service
- `Stop`: Shutdown proxy service
- `Restart`: Restart with new config
- `SelectOutbound`: Change active proxy node
- `UrlTest`: Test proxy latency
- `OutboundsInfo`: Stream proxy group information
- `GetSystemInfoStream`: Stream traffic statistics
- `LogListener`: Stream log messages

**Security**: iOS implementation uses mutual TLS (mTLS) for secure gRPC communication in production builds, with EC key pairs generated at runtime.

**Sources**:
- [lib/hiddifycore/core_interface/core_interface_mobile.dart:28-101]()
- [lib/hiddifycore/hiddify_core_service.dart:1-568]()
- [ios/Runner.xcodeproj/project.pbxproj:162-164]()

---

## Core Integration

### HiddifyCore.xcframework

The native proxy engine is distributed as an XCFramework containing the compiled Go code (libbox) for multiple iOS architectures.

**Framework Structure**:
```
ios/Frameworks/HiddifyCore.xcframework/
├── Info.plist
├── ios-arm64/                      # Physical devices (iPhone, iPad)
│   └── HiddifyCore.framework
└── ios-arm64_x86_64-simulator/    # iOS Simulator
    └── HiddifyCore.framework
```

**Build Process**:

```mermaid
graph LR
    subgraph "hiddify-core Repository"
        GoSource["Go Source Code<br/>(sing-box fork)"]
        Makefile["Makefile"]
    end
    
    subgraph "Build Pipeline"
        GomobileBuild["gomobile bind<br/>-target=ios"]
        XCFramework["xcframework<br/>generation"]
    end
    
    subgraph "Release Artifacts"
        Archive["hiddify-core-ios.tar.gz"]
    end
    
    subgraph "Hiddify App"
        Download["make ios-libs"]
        LocalFramework["ios/Frameworks/<br/>HiddifyCore.xcframework"]
    end
    
    GoSource --> Makefile
    Makefile --> GomobileBuild
    GomobileBuild --> XCFramework
    XCFramework --> Archive
    
    Archive -->|"Download from<br/>GitHub Release"| Download
    Download --> LocalFramework
```

**Version Management**:
- Core version specified in [dependencies.properties:1]()
- Downloaded during `make ios-prepare` target
- URL pattern: `https://github.com/hiddify/hiddify-next-core/releases/download/v{version}/hiddify-core-ios.tar.gz`

**Linking Configuration** (in `project.pbxproj`):
- Framework search paths include `ios/Frameworks`
- Linked with `HiddifyCore.xcframework`
- Embedded in both Runner and HiddifyPacketTunnel targets

**Sources**:
- [Makefile:502-506]()
- [dependencies.properties:1]()
- [ios/Runner.xcodeproj/project.pbxproj:141]()

---

## Build Configuration

### CocoaPods Integration

iOS dependencies are managed through CocoaPods, configured in `ios/Podfile`.

**Key Dependencies**:
- Flutter framework and plugins (auto-generated)
- Sentry for crash reporting
- Google utilities for analytics
- Platform-specific Flutter plugins (mobile_scanner, cupertino_http, etc.)

**Preparation Steps**:
```bash
# From Makefile
ios-prepare: common-prepare ios-libs 
	cd ios; pod repo update; pod install
```

**Sources**:
- [Makefile:91-92]()
- [pubspec.yaml:14-137]()

### Xcode Project Structure

The iOS project contains two targets:

1. **Runner** (Main App):
   - Bundle ID: `app.hiddify.com`
   - Swift files in `ios/Runner/`
   - Links to Flutter framework
   - Entitlements: App Groups, Keychain Sharing

2. **HiddifyPacketTunnel** (Network Extension):
   - Bundle ID: `app.hiddify.com.SingBoxPacketTunnel`
   - Swift files in `ios/HiddifyPacketTunnel/`
   - Extension type: `com.apple.networkextension.packet-tunnel`
   - Entitlements: App Groups, Network Extension

**Shared App Group**: `group.app.hiddify.com`
- Enables data sharing between main app and extension
- Used for configuration files, logs, and state storage
- Accessed through `FilePath.swift` helper

**Code Signing Requirements**:

```mermaid
graph TD
    subgraph "Development"
        DevCert["Apple Development Certificate"]
        DevProfile["Development Provisioning Profile"]
    end
    
    subgraph "Distribution"
        DistCert["Apple Distribution Certificate"]
        AppStoreProfile["App Store Provisioning Profile<br/>app.hiddify.com"]
        ExtensionProfile["App Store Provisioning Profile<br/>app.hiddify.com.SingBoxPacketTunnel"]
    end
    
    subgraph "Build Outputs"
        RunnerApp["Runner.app<br/>(Main application)"]
        Extension["HiddifyPacketTunnel.appex<br/>(Embedded extension)"]
        IPA["Hiddify-iOS.ipa"]
    end
    
    DevCert --> DevProfile
    DistCert --> AppStoreProfile
    DistCert --> ExtensionProfile
    
    AppStoreProfile -->|"Signs"| RunnerApp
    ExtensionProfile -->|"Signs"| Extension
    
    Extension -->|"Embedded in"| RunnerApp
    RunnerApp --> IPA
```

**Sources**:
- [ios/Runner.xcodeproj/project.pbxproj:94-166]()
- [.github/workflows/build.yml:115-127]()

### CI/CD Pipeline

**GitHub Actions Workflow** for iOS builds:

| Stage | Action | Details |
|-------|--------|---------|
| **Environment Setup** | Runner: `macos-15` | Apple Silicon support |
| | Flutter version: `3.38.5` | From [pubspec.yaml:12]() |
| | Xcode version | Latest available on macOS 15 |
| **Code Signing** | Import certificates | P12 file from secrets |
| | Provisioning profiles | Both app and extension profiles |
| **Dependencies** | `make ios-prepare` | CocoaPods + framework download |
| **Build** | `fastforge package` | Builds IPA with export options |
| | Export options plist | `ios/exportOptions.plist` |
| **Artifacts** | Upload to GitHub | `Hiddify-iOS.ipa` |
| | TestFlight upload | Via Apple Actions |

**Build Command**:
```bash
fastforge package \
  --platform ios \
  --targets ipa \
  --build-export-options-plist ios/exportOptions.plist \
  --skip-clean \
  --build-target lib/main.dart \
  --build-dart-define sentry_dsn=$SENTRY_DSN
```

**TestFlight Deployment**:
- Automated via `Apple-Actions/upload-testflight-build@v1`
- Requires App Store Connect API credentials
- Uploads signed IPA for beta testing
- Separate provisioning profiles for distribution

**Sources**:
- [.github/workflows/build.yml:105-109]()
- [.github/workflows/build.yml:477-522]()
- [Makefile:465-466]()

---

## Data Flow and Storage

### App Group Shared Storage

The `FilePath.swift` utility class manages file paths for shared data between the main app and Network Extension:

**Shared Directories**:
- **Base Directory**: `group.app.hiddify.com/`
- **Working Directory**: Active configuration files
- **Temp Directory**: Temporary parse/validation files
- **Logs Directory**: Application logs

**Configuration Flow**:

```mermaid
sequenceDiagram
    participant Flutter as "Flutter UI"
    participant ProfileRepo as "ProfileRepository"
    participant FileSystem as "App Group Storage"
    participant VPNManager as "VPNManager.swift"
    participant Extension as "PacketTunnelProvider"
    participant Core as "HiddifyCore"
    
    Flutter->>ProfileRepo: Save profile
    ProfileRepo->>FileSystem: Write config JSON<br/>to working directory
    FileSystem-->>ProfileRepo: Path returned
    
    Flutter->>VPNManager: start(path, name)
    VPNManager->>Extension: startVPNTunnel(options)
    Extension->>FileSystem: Read config from path
    FileSystem-->>Extension: Configuration data
    
    Extension->>Core: Parse and validate
    Core-->>Extension: Parsed config
    Extension->>Core: Start with config
    Core-->>Extension: Started
    Extension-->>VPNManager: Tunnel active
    VPNManager-->>Flutter: Connected status
```

**File Paths** (from `FilePath.swift`):
- Config files: `{workingDir}/{profileId}.json`
- Temp files: `{tempDir}/{profileId}.tmp.json`
- Logs: `{baseDir}/logs/core.log`

**Sources**:
- [ios/Runner.xcodeproj/project.pbxproj:102]()
- [lib/features/connection/data/connection_repository.dart:83]()

---

## Platform-Specific Considerations

### iOS Limitations

**Memory Constraints**:
- Network Extensions have stricter memory limits than main apps
- The `disableMemoryLimit` flag is passed to core but may not fully bypass iOS restrictions
- Extensions can be terminated by the system if memory usage exceeds limits

**Background Execution**:
- Network Extensions run independently of the main app
- Can remain active even when the app is terminated
- System may suspend the extension during low power mode

**Tunnel Reset**:
- iOS-specific `resetTunnel()` method available for debugging
- Forces reconnection by stopping and starting the extension
- Used when VPN state becomes inconsistent

**Permission Requirements**:
- `com.apple.developer.networking.networkextension` entitlement required
- User must explicitly grant VPN configuration permission
- Notification permission needed for connection status alerts

### iOS-Specific Code Paths

**Platform Detection** (in Dart):
```dart
// lib/hiddifycore/hiddify_core_service.dart
if (PlatformUtils.isIOS) {
  // iOS-specific initialization
  await setup().run();
}
```

**Reset Tunnel** (iOS-only):
```dart
// lib/hiddifycore/hiddify_core_service.dart:245-259
TaskEither<String, Unit> resetTunnel() {
  return TaskEither(() async {
    if (!PlatformUtils.isIOS) {
      throw UnimplementedError("reset tunnel function unavailable on platform");
    }
    final res = await core.resetTunnel();
    if (res) {
      return right(unit);
    }
    return left("failed to reset tunnel");
  });
}
```

**Sources**:
- [lib/hiddifycore/hiddify_core_service.dart:245-259]()
- [lib/hiddifycore/core_interface/core_interface_mobile.dart:164-167]()
- [lib/features/connection/notifier/connection_notifier.dart:27-30]()

---

## Debugging and Logging

### Logger Implementation

Both the main app and Network Extension use a shared `Logger.swift` utility for consistent logging across processes.

**Log Levels**:
- Debug: Verbose information during development
- Info: General operational messages
- Warning: Non-critical issues
- Error: Critical failures

**Log Streaming**:
- Logs from core are streamed via gRPC `LogListener` method
- Flutter layer receives logs through the log handler
- Console logs visible in Xcode's device console when debugging

**Log File Storage**:
- Persisted to App Group shared directory
- Accessible from both processes
- Useful for post-mortem debugging

**Sources**:
- [ios/Runner.xcodeproj/project.pbxproj:91]()
- [lib/hiddifycore/hiddify_core_service.dart:466-486]()

---

## Summary

The iOS implementation leverages Apple's Network Extension framework to provide system-level VPN functionality. Key architectural components include:

1. **Dual Process Architecture**: Main app (Runner) and Network Extension (HiddifyPacketTunnel) communicate via gRPC
2. **VPNManager**: Swift-native layer bridging Flutter and iOS VPN APIs
3. **HiddifyCore.xcframework**: Go-based proxy engine compiled for iOS architectures
4. **Method Channels**: Bidirectional communication between Flutter and native code
5. **App Group Storage**: Shared file system for configuration and state
6. **CocoaPods**: Dependency management for iOS libraries
7. **CI/CD**: Automated builds with code signing and TestFlight deployment

The implementation follows iOS security and sandboxing requirements while maintaining feature parity with other platforms through the shared HiddifyCore engine.

---

# Page: Desktop Implementation

# Desktop Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/change_version.sh](.github/change_version.sh)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.gitmodules](.gitmodules)
- [HISTORY.md](HISTORY.md)
- [Makefile](Makefile)
- [dependencies.properties](dependencies.properties)
- [ios/Podfile.lock](ios/Podfile.lock)
- [ios/Runner.xcodeproj/project.pbxproj](ios/Runner.xcodeproj/project.pbxproj)
- [lib/bootstrap.dart](lib/bootstrap.dart)
- [lib/features/deep_link/notifier/deep_link_notifier.dart](lib/features/deep_link/notifier/deep_link_notifier.dart)
- [lib/features/system_tray/notifier/system_tray_notifier.dart](lib/features/system_tray/notifier/system_tray_notifier.dart)
- [lib/features/system_tray/widget/system_tray_wrapper.dart](lib/features/system_tray/widget/system_tray_wrapper.dart)
- [lib/features/window/notifier/window_notifier.dart](lib/features/window/notifier/window_notifier.dart)
- [lib/features/window/widget/window_wrapper.dart](lib/features/window/widget/window_wrapper.dart)
- [lib/hiddifycore/hiddify_core_service_provider.dart](lib/hiddifycore/hiddify_core_service_provider.dart)
- [linux/flutter/generated_plugin_registrant.cc](linux/flutter/generated_plugin_registrant.cc)
- [linux/flutter/generated_plugins.cmake](linux/flutter/generated_plugins.cmake)
- [macos/Flutter/GeneratedPluginRegistrant.swift](macos/Flutter/GeneratedPluginRegistrant.swift)
- [macos/Podfile.lock](macos/Podfile.lock)
- [pubspec.lock](pubspec.lock)
- [pubspec.yaml](pubspec.yaml)
- [scripts/package_windows.ps1](scripts/package_windows.ps1)
- [windows/flutter/generated_plugin_registrant.cc](windows/flutter/generated_plugin_registrant.cc)
- [windows/flutter/generated_plugins.cmake](windows/flutter/generated_plugins.cmake)
- [windows/packaging/msix/make_config.yaml](windows/packaging/msix/make_config.yaml)

</details>



This document describes how Hiddify implements desktop-specific features across Windows, macOS, and Linux platforms. Desktop platforms differ from mobile in their use of FFI (Foreign Function Interface) for direct native library integration, window management systems, system tray interfaces, and support for both TUN device and system proxy modes.

## Desktop Architecture Overview

**Desktop Core Integration via FFI**

```mermaid
graph TB
    subgraph "Flutter Desktop Application"
        DartCode["Dart Code"]
        FFIBindings["FFI Bindings\n(HiddifyCoreNativeLibrary)"]
    end
    
    subgraph "Native Libraries"
        WindowsLib["libcore.dll\n(Windows)"]
        LinuxLib["libcore.so\n(Linux)"]
        MacOSLib["libcore.dylib\n(macOS)"]
    end
    
    subgraph "hiddify-core (Go)"
        CoreLogic["Core Proxy Logic"]
        gRPCServer["gRPC Server"]
        TUNDevice["TUN Device Handler"]
        SystemProxy["System Proxy Handler"]
    end
    
    DartCode -->|dart:ffi| FFIBindings
    FFIBindings -->|Load & Call| WindowsLib
    FFIBindings -->|Load & Call| LinuxLib
    FFIBindings -->|Load & Call| MacOSLib
    
    WindowsLib --> CoreLogic
    LinuxLib --> CoreLogic
    MacOSLib --> CoreLogic
    
    CoreLogic --> gRPCServer
    CoreLogic --> TUNDevice
    CoreLogic --> SystemProxy
    
    gRPCServer -.Control Commands.-> DartCode
```

Unlike mobile platforms which use platform channels (Method Channels on Android, Swift/Objective-C bridges on iOS), desktop platforms use FFI to directly call native functions in shared libraries (`.dll`, `.so`, `.dylib`).

Sources:
- [pubspec.yaml:39]() - FFI dependency
- [pubspec.yaml:198-204]() - ffigen configuration
- [Makefile:475-495]() - Desktop library download targets

## FFI Bindings

**FFI Binding Generation**

Hiddify uses the `ffigen` package to automatically generate Dart FFI bindings from C headers:

```yaml
ffigen:
  name: "HiddifyCoreNativeLibrary"
  description: "Bindings to Hiddify Core Library"
  output: "lib/gen/hiddify_core_generated_bindings.dart"
  headers:
    entry-points:
      - "hiddify-core/bin/desktop.h"
```

This generates a `HiddifyCoreNativeLibrary` class that wraps the native C functions exposed by hiddify-core.

**Library Loading**

Desktop platforms load the native library at runtime:

| Platform | Library File | Location |
|----------|-------------|----------|
| Windows | `libcore.dll` | `hiddify-core/bin/` |
| Linux | `libcore.so` | `hiddify-core/bin/` |
| macOS | `libcore.dylib` | `hiddify-core/bin/` |

The library is downloaded during the build process via Makefile targets (`windows-libs`, `linux-amd64-libs`, `macos-libs`).

**Direct Function Calls**

Unlike mobile's async platform channels, FFI enables synchronous native function calls:

```dart
// Pseudo-code example of FFI usage
final library = HiddifyCoreNativeLibrary(DynamicLibrary.open('libcore.so'));
library.startCore(configJson);
```

Sources:
- [pubspec.yaml:198-204]() - ffigen configuration
- [Makefile:475-500]() - Library download targets
- [dependencies.properties:1]() - Core version

## Window Management

**WindowNotifier Class**

The `WindowNotifier` class manages all window lifecycle operations:

```mermaid
graph TD
    Bootstrap["lazyBootstrap()"] --> InitWindow["WindowNotifier.build()"]
    InitWindow --> EnsureInit["windowManager.ensureInitialized()"]
    EnsureInit --> InitState["initWindowState()"]
    
    InitState --> ReadPrefs["Read Preferences:\n- windowSize\n- windowPosition\n- windowMaximized\n- silentStart"]
    ReadPrefs --> CheckVisible["checkWindowVisivility()"]
    
    CheckVisible -->|Visible| RestorePos["Restore Position"]
    CheckVisible -->|Off-screen| Center["Center Window"]
    
    RestorePos --> CheckMax{Maximized?}
    Center --> CheckMax
    
    CheckMax -->|Yes| Maximize["windowManager.maximize()"]
    CheckMax -->|No| NormalSize["Use Saved Size"]
    
    Maximize --> CheckSilent{Silent Start?}
    NormalSize --> CheckSilent
    
    CheckSilent -->|No| Show["show(focus: false)"]
    CheckSilent -->|Yes| Hidden["Remain Hidden"]
```

**Window State Persistence**

The application persists window state across sessions:

```dart
// Preferences keys for window state
Preferences.windowSize         // Size
Preferences.windowPosition     // Offset
Preferences.windowMaximized    // bool
```

The `saveWindowState()` method is called on window resize, move, maximize, and unmaximize events to persist the current state.

**Window Visibility Check**

`checkWindowVisivility()` ensures the restored window position is actually visible on one of the connected displays using `screen_retriever`:

```dart
final displays = await screenRetriever.getAllDisplays();
// Check if windowRect intersects with any display's visibleRect
```

This prevents the window from appearing off-screen in multi-monitor setups where a monitor has been disconnected.

**Key Constants**

| Constant | Value | Purpose |
|----------|-------|---------|
| `minimumWindowSize` | Size(368, 568) | Minimum allowed window dimensions |
| `defaultWindowSize` | Size(868, 668) | Initial window size for new users |

Sources:
- [lib/features/window/notifier/window_notifier.dart:15-132]()
- [lib/features/window/widget/window_wrapper.dart:1-99]()
- [lib/bootstrap.dart:68-78]() - Window initialization in bootstrap

## System Tray Integration

**SystemTrayNotifier Class**

The `SystemTrayNotifier` implements the system tray functionality with platform-appropriate behavior:

```mermaid
graph TB
    TrayNotifier["SystemTrayNotifier"] --> TrayListener["TrayListener mixin"]
    TrayNotifier --> TrayManager["tray_manager plugin"]
    
    TrayManager --> WinTray["Windows System Tray"]
    TrayManager --> MacMenuBar["macOS Menu Bar"]
    TrayManager --> LinuxTray["Linux Tray (freedesktop)"]
    
    TrayNotifier --> IconPath["_trayIconPath()"]
    TrayNotifier --> Tooltip["_trayTooltip()"]
    TrayNotifier --> Menu["_trayMenu()"]
    
    IconPath --> ConnectionStatus["Based on ConnectionStatus:\n- Disconnected\n- Connecting\n- Connected\n- Disconnecting"]
    
    Menu --> MenuConnect["Connection Toggle"]
    Menu --> MenuMode["ServiceMode Submenu"]
    Menu --> MenuQuit["Quit"]
    
    MenuConnect --> ConnectionNotifier["connectionNotifierProvider"]
    MenuMode --> ConfigOptions["ConfigOptions.serviceMode"]
    MenuQuit --> WindowExit["windowNotifierProvider.exit()"]
```

**Dynamic Icon Selection**

The tray icon changes based on connection status and system theme:

| Connection State | Windows Icon | macOS/Linux Icon |
|------------------|--------------|------------------|
| Connected | `tray_icon_connected.ico` | `tray_icon_connected.png` |
| Connecting/Disconnecting | `tray_icon_disconnected.ico` | `tray_icon_disconnected.png` |
| Disconnected (dark theme) | `tray_icon_dark.ico` | `tray_icon_dark.png` |
| Disconnected (light theme) | `tray_icon.ico` | `tray_icon.png` |

**Tray Menu Structure**

The context menu provides quick actions:

```dart
Menu(
  items: [
    // Linux-specific: Dashboard menu item (replaces left-click)
    if (PlatformUtils.isLinux) MenuItem(key: 'dashboard', ...),
    
    // Connection toggle
    MenuItem(key: 'connection', label: "Connect/Disconnect", ...),
    
    // Service mode submenu
    MenuItem.submenu(
      label: "Service Mode",
      submenu: Menu(items: [
        MenuItem.checkbox(checked: mode == TUN, key: 'tun', ...),
        MenuItem.checkbox(checked: mode == SystemProxy, key: 'proxy', ...),
        ...
      ]),
    ),
    
    MenuItem(key: 'quit', label: "Quit"),
  ],
)
```

**Platform-Specific Click Behavior**

| Platform | Left Click | Right Click |
|----------|-----------|-------------|
| Windows | `showOrHide()` | Show menu |
| macOS | Show menu | Show menu |
| Linux | Show menu | Show menu |

Note: On Linux, left-click shows the menu instead of toggling window visibility, so a "Dashboard" menu item is added.

Sources:
- [lib/features/system_tray/notifier/system_tray_notifier.dart:1-159]()
- [pubspec.yaml:46]() - tray_manager dependency
- [windows/flutter/generated_plugins.cmake:13]()
- [macos/Flutter/GeneratedPluginRegistrant.swift:43-44]()
- [linux/flutter/generated_plugins.cmake:12]()

## Desktop Startup and Lifecycle

**Bootstrap Process**

The desktop initialization sequence in `lazyBootstrap()`:

```mermaid
sequenceDiagram
    participant Bootstrap as "lazyBootstrap()"
    participant Window as "WindowNotifier"
    participant Tray as "SystemTrayNotifier"
    participant AutoStart as "AutoStartNotifier"
    participant Core as "HiddifyCoreService"
    
    Bootstrap->>Window: Initialize window
    Window->>Window: windowManager.ensureInitialized()
    Window->>Window: initWindowState()
    
    alt Silent Start Disabled
        Window->>Window: show(focus: false)
    else Silent Start Enabled
        Note over Window: Window remains hidden
    end
    
    Bootstrap->>AutoStart: Initialize auto-start service
    Bootstrap->>Core: core.init()
    Bootstrap->>Tray: Initialize system tray
    Tray->>Tray: setIcon(), setTooltip(), setContextMenu()
```

**Silent Start**

The `Preferences.silentStart` option controls whether the app window is shown on startup:

```dart
final silentStart = container.read(Preferences.silentStart);
if (!silentStart) {
  await container.read(windowNotifierProvider.notifier).show(focus: false);
} else {
  Logger.bootstrap.debug("silent start, remain hidden accessible via tray");
}
```

**Auto-Start Configuration**

The `launch_at_startup` package manages auto-start across platforms:

| Platform | Mechanism |
|----------|-----------|
| Windows | Registry entry or Task Scheduler |
| macOS | Login Items API |
| Linux | XDG autostart `.desktop` file |

Sources:
- [lib/bootstrap.dart:68-100]() - Desktop initialization
- [pubspec.yaml:54]() - launch_at_startup dependency

## Window Lifecycle and Close Behavior

**WindowWrapper and Close Handling**

The `WindowWrapper` widget implements the `WindowListener` interface to intercept window events:

```mermaid
graph TD
    UserClose[User Clicks Close] --> OnWindowClose["WindowWrapper.onWindowClose()"]
    OnWindowClose --> CheckPref{"Preferences.actionAtClose"}
    
    CheckPref -->|Ask| ShowDialog["Show Closing Dialog"]
    CheckPref -->|Hide| HideWindow["windowNotifier.hide()"]
    CheckPref -->|Exit| ExitApp["windowNotifier.exit()"]
    
    ShowDialog --> UserChoice{User Choice}
    UserChoice -->|Hide| HideWindow
    UserChoice -->|Exit| ExitApp
    
    HideWindow --> TrayAccess["App accessible via tray"]
    ExitApp --> AbortConn["Abort VPN connection"]
    AbortConn --> Cleanup["trayManager.destroy()"]
    Cleanup --> DestroyWindow["windowManager.destroy()"]
```

**Window Event Handlers**

The `WindowWrapper` listens to multiple window events:

- `onWindowClose()` - Intercepts close button, checks `ActionsAtClosing` preference
- `onWindowResized()` - Calls `saveWindowState()`
- `onWindowMoved()` - Calls `saveWindowState()`
- `onWindowMaximize()` - Calls `saveWindowState()`
- `onWindowUnmaximize()` - Calls `saveWindowState()`
- `onWindowFocus()` - Triggers UI rebuild

Sources:
- [lib/features/window/widget/window_wrapper.dart:14-98]()
- [lib/features/window/notifier/window_notifier.dart:97-132]()

## TUN Device vs System Proxy Modes

Desktop platforms support two service modes for routing traffic:

**Service Mode Architecture**

```mermaid
graph TB
    ServiceMode["ConfigOptions.serviceMode"] --> TUN["ServiceMode.TUN"]
    ServiceMode --> SystemProxy["ServiceMode.SystemProxy"]
    
    TUN --> TUNDevice["TUN Virtual Interface"]
    SystemProxy --> HTTPProxy["HTTP Proxy"]
    SystemProxy --> SOCKSProxy["SOCKS Proxy"]
    
    TUNDevice --> RouteAll["Routes ALL traffic\n(OS level)"]
    HTTPProxy --> RouteHttp["Routes HTTP/HTTPS\n(app level)"]
    SOCKSProxy --> RouteApps["Routes SOCKS-aware apps\n(app level)"]
    
    TUNDevice --> PrivilegeReq["Requires Privileges"]
    HTTPProxy --> NoPrivilege["No Special Privileges"]
    SOCKSProxy --> NoPrivilege
```

**TUN Mode**

In TUN mode, the core creates a virtual network interface that captures all system traffic:

- **Advantages**: System-wide VPN, captures all applications automatically
- **Requirements**: Elevated privileges (administrator/root)
- **Implementation**: hiddify-core configures the TUN device and routing tables

**System Proxy Mode**

In system proxy mode, the core starts HTTP and SOCKS proxy servers:

- **Advantages**: No elevated privileges required, selective application routing
- **Implementation**: Applications must be configured to use the proxy
- **Ports**: Configurable inbound ports (HTTP, SOCKS5, Mixed)

**Inbound Configuration**

The system proxy mode uses `InboundOptions` to configure proxy ports:

```dart
class InboundOptions {
  int httpPort;         // HTTP proxy port
  int socksPort;        // SOCKS5 proxy port  
  int mixedPort;        // Mixed mode port
  bool enableTun;       // Enable TUN device
  // ... other options
}
```

**Service Mode Selection**

Users can switch between modes via:
1. Settings page → Inbound section → Service Mode
2. System tray menu → Service Mode submenu

The mode persists in `Preferences` and is read by `HiddifyCoreService` when generating the singbox configuration.

Sources:
- [lib/features/system_tray/notifier/system_tray_notifier.dart:69-83]() - Service mode in tray menu
- [pubspec.yaml:46]() - TUN configuration dependencies

## Desktop Plugin Architecture

**Plugin Registration**

Desktop platforms use platform-specific plugin registration mechanisms:

| Platform | Registration File | Notable Plugins |
|----------|-------------------|-----------------|
| Windows | `generated_plugin_registrant.cc` | `window_manager`, `tray_manager`, `url_launcher_windows`, `share_plus` |
| macOS | `GeneratedPluginRegistrant.swift` | `window_manager`, `tray_manager`, `url_launcher_macos`, `share_plus` |
| Linux | `generated_plugin_registrant.cc` | `window_manager`, `tray_manager`, `url_launcher_linux`, `gtk` |

**Desktop-Specific Dependencies**

Key desktop plugins in `pubspec.yaml`:

```yaml
dependencies:
  ffi: ^2.1.2                    # FFI for native library integration
  window_manager: ^0.5.0         # Window management
  tray_manager: ^0.5.0           # System tray/menu bar
  screen_retriever: ^0.2.0       # Display information
  launch_at_startup: ^0.5.1      # Auto-start configuration
  app_links: ^6.4.0              # Deep linking
  share_plus: ^10.1.0            # System share dialogs
  url_launcher: ^6.2.5           # Open URLs in browser
```

**Plugin Build Integration**

Desktop plugins are built via CMake (Windows/Linux) or CocoaPods (macOS):

```cmake
# Windows/Linux: CMakeLists.txt includes plugins
list(APPEND FLUTTER_PLUGIN_LIST
  window_manager
  tray_manager
  screen_retriever_windows
  # ...
)
```

```ruby
# macOS: Podfile.lock manages dependencies
PODS:
  - window_manager (0.5.0)
  - tray_manager (0.0.1)
  - screen_retriever_macos (0.0.1)
  # ...
```

Sources:
- [windows/flutter/generated_plugin_registrant.cc:1-45]()
- [macos/Flutter/GeneratedPluginRegistrant.swift:1-47]()
- [linux/flutter/generated_plugin_registrant.cc:1-48]()
- [pubspec.yaml:45-54]() - Desktop dependencies

## Platform-Specific Details

### Windows

**FFI Library Loading**

```
hiddify-core/bin/libcore.dll
```

**Window Integration**
- Native Win32 window via `window_manager` plugin
- Dark mode detection via Windows Registry and DWM API
- Aero effects and theme awareness

**System Tray**
- Uses `ITaskbarList3` interface
- Icon state updates via `Shell_NotifyIcon`
- Context menu via standard Windows menu APIs

**MSIX Packaging**

Configuration in `windows/packaging/msix/make_config.yaml`:

```yaml
display_name: Hiddify
identity_name: Hiddify.HiddifyNext
capabilities: internetClient, internetClientServer, privateNetworkClientServer
protocol_activation: hiddify, v2ray, v2rayn, v2rayng, clash, clashmeta, sing-box
execution_alias: hiddify
enable_at_startup: "true"
```

Sources:
- [windows/flutter/generated_plugin_registrant.cc]()
- [windows/packaging/msix/make_config.yaml]()
- [Makefile:475-478]() - Windows library download

### macOS

**FFI Library Loading**

```
hiddify-core/bin/libcore.dylib
```

**Window Integration**
- Cocoa window via `NSWindow`
- Native title bar and traffic lights
- Menu bar integration instead of system tray

**Menu Bar**
- `NSStatusItem` for menu bar icon
- Native macOS menu appearance
- Badge label for connection delay display

**DMG Packaging**

DMG creation uses `create-dmg` and `appdmg`:

```bash
# Makefile
macos-release:
  fastforge package --platform macos --targets dmg,pkg
```

Sources:
- [macos/Flutter/GeneratedPluginRegistrant.swift]()
- [Makefile:498-500]() - macOS library download
- [Makefile:462-463]() - macOS release build

### Linux

**FFI Library Loading**

```
hiddify-core/bin/libcore.so
```

Multiple architecture variants:
- `libcore-linux-amd64.tar.gz`
- `libcore-linux-arm64.tar.gz`
- `libcore-linux-amd64-musl.tar.gz`
- `libcore-linux-arm64-musl.tar.gz`

**Window Integration**
- GTK+ window via `GtkApplicationWindow`
- Header bar detection for GNOME
- Native window decorations

**System Tray**
- StatusNotifierItem protocol (modern)
- Fallback to XEmbed for older systems

**AppImage Packaging**

The AppImage includes:
- Custom `AppRun` script for command-line handling
- Desktop integration with `.desktop` file
- Portable data directory (`Hiddify.AppImage.home`)

```bash
# AppRun script excerpt
#!/bin/bash
case "$1" in
  --start) # Start VPN
  --stop)  # Stop VPN
  *)       # Launch GUI
esac
```

**Linux Build Targets**

```makefile
linux-amd64-libs:
  curl -L $(CORE_URL)/$(CORE_NAME)-linux-amd64.tar.gz | tar xz -C $(DESKTOP_OUT)/

linux-arm64-libs:
  curl -L $(CORE_URL)/$(CORE_NAME)-linux-arm64.tar.gz | tar xz -C $(DESKTOP_OUT)/
```

Sources:
- [linux/flutter/generated_plugin_registrant.cc]()
- [Makefile:481-495]() - Linux library download
- [Makefile:327-407]() - Linux build and packaging

## Build Process

**Makefile Targets for Desktop**

The Makefile provides platform-specific build targets:

```makefile
# Preparation (downloads native libraries)
windows-prepare: common-prepare windows-libs
macos-prepare: common-prepare macos-libs
linux-amd64-prepare: common-prepare linux-amd64-libs

# Release builds (uses fastforge)
windows-release: windows-zip-release windows-exe-release windows-msix-release
macos-release:
  fastforge package --platform macos --targets dmg,pkg $(DISTRIBUTOR_ARGS)
linux-release: linux-deb-release linux-appimage-release
```

**Library Download**

Native libraries are downloaded from GitHub releases:

```makefile
CORE_URL=https://github.com/hiddify/hiddify-next-core/releases/download/v$(core.version)

windows-libs:
  curl -L $(CORE_URL)/$(CORE_NAME)-windows-amd64.tar.gz | tar xz -C $(DESKTOP_OUT)/

macos-libs:
  curl -L $(CORE_URL)/$(CORE_NAME)-macos.tar.gz | tar xz -C $(DESKTOP_OUT)

linux-amd64-libs:
  curl -L $(CORE_URL)/$(CORE_NAME)-linux-amd64.tar.gz | tar xz -C $(DESKTOP_OUT)/
```

**Build Workflow**

Desktop builds in GitHub Actions:

```yaml
matrix:
  include:
    - platform: windows
      os: windows-latest
      targets: exe,msix,zip
    
    - platform: linux-amd64
      os: ubuntu-22.04
      targets: deb,gz
    
    - platform: macos
      os: macos-15
      targets: dmg,pkg
```

Each platform:
1. Checks out code
2. Sets up Flutter SDK
3. Runs `make <platform>-prepare` to download native libraries
4. Runs `make <platform>-release` to build packages
5. Uploads artifacts

Sources:
- [Makefile:88-106]() - Prepare targets
- [Makefile:287-463]() - Release targets
- [.github/workflows/build.yml:66-109]() - Build matrix
- [dependencies.properties:1]() - Core version

## Build and Packaging

Each desktop platform has specific build and packaging configurations:

### Windows Packaging

Windows builds use Inno Setup to create an installer:
- Application ID and publisher information
- Desktop shortcut creation
- Startup configuration options
- Multi-language support
- Process termination before installation to avoid conflicts

Sources:
- [windows/packaging/exe/make_config.yaml]()
- [windows/packaging/exe/inno_setup.sas]()
- [distribute_options.yaml]()

### macOS Packaging

macOS builds are packaged as DMG files:
- Visual layout configuration for the DMG window
- Applications folder link for easy installation
- Bundle identifier and metadata configuration
- Icon and branding integration

Sources:
- [macos/packaging/dmg/make_config.yaml]()
- [macos/Runner/Configs/AppInfo.xcconfig]()

### Linux Packaging

Linux builds primarily use AppImage:
- Desktop integration with application categories
- Command-line actions for start/stop
- Desktop entry configuration
- AppRun script to handle command-line parameters
- Icon and metadata for desktop environments

Sources:
- [linux/packaging/appimage/make_config.yaml]()
- [linux/packaging/appimage/AppRun]()
- [linux/CMakeLists.txt]()

## Conclusion

Hiddify's desktop integration leverages platform-specific capabilities while maintaining a consistent cross-platform experience. The architecture balances platform-native behavior with code reuse through Flutter plugins and careful abstraction.

Key components like window management, system tray/menu bar integration, and startup configuration are implemented with platform-specific details while presenting a unified interface to the rest of the application.

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/bootstrap.dart](lib/bootstrap.dart)
- [lib/core/preferences/preferences_migration.dart](lib/core/preferences/preferences_migration.dart)
- [lib/core/router/bottom_sheets/widgets/quick_settings_modal.dart](lib/core/router/bottom_sheets/widgets/quick_settings_modal.dart)
- [lib/features/app/widget/app.dart](lib/features/app/widget/app.dart)
- [lib/features/deep_link/notifier/deep_link_notifier.dart](lib/features/deep_link/notifier/deep_link_notifier.dart)
- [lib/features/settings/data/config_option_repository.dart](lib/features/settings/data/config_option_repository.dart)
- [lib/features/settings/overview/sections/dns_options_page.dart](lib/features/settings/overview/sections/dns_options_page.dart)
- [lib/features/settings/overview/sections/general_page.dart](lib/features/settings/overview/sections/general_page.dart)
- [lib/features/settings/overview/sections/inbound_options_page.dart](lib/features/settings/overview/sections/inbound_options_page.dart)
- [lib/features/settings/overview/sections/route_options_page.dart](lib/features/settings/overview/sections/route_options_page.dart)
- [lib/features/settings/overview/sections/tls_tricks_page.dart](lib/features/settings/overview/sections/tls_tricks_page.dart)
- [lib/features/settings/overview/sections/warp_options_page.dart](lib/features/settings/overview/sections/warp_options_page.dart)
- [lib/features/settings/overview/settings_page.dart](lib/features/settings/overview/settings_page.dart)
- [lib/features/settings/widget/preference_tile.dart](lib/features/settings/widget/preference_tile.dart)
- [lib/features/system_tray/notifier/system_tray_notifier.dart](lib/features/system_tray/notifier/system_tray_notifier.dart)
- [lib/features/system_tray/widget/system_tray_wrapper.dart](lib/features/system_tray/widget/system_tray_wrapper.dart)
- [lib/features/window/notifier/window_notifier.dart](lib/features/window/notifier/window_notifier.dart)
- [lib/features/window/widget/window_wrapper.dart](lib/features/window/widget/window_wrapper.dart)

</details>



This page provides an overview of the Hiddify application's user interface architecture, including the root widget structure, navigation system, theming, desktop-specific features, and the settings interface. For details on specific UI subsections, see:
- Application initialization and window setup: [Application Lifecycle](#6.1)
- Initial user setup flow: [Onboarding Experience](#6.2)
- Profile management screens: [Profile Interface](#6.3)
- Configuration screens: [Settings and Configuration UI](#6.4)
- Main dashboard display: [Proxy Status Display](#6.5)

## Application Root Architecture

The Hiddify UI is built using Flutter with Material Design and follows a layered wrapper pattern for cross-cutting concerns.

### Root Widget Structure

The `App` widget at [lib/features/app/widget/app.dart]() serves as the application root. It wraps the `MaterialApp.router` in several nested wrapper widgets:

```mermaid
graph TB
    App["App (HookConsumerWidget)"]
    WindowWrapper["WindowWrapper"]
    ShortcutWrapper["ShortcutWrapper"]
    ToastificationWrapper["ToastificationWrapper"]
    ConnectionWrapper["ConnectionWrapper"]
    DynamicColorBuilder["DynamicColorBuilder"]
    MaterialAppRouter["MaterialApp.router"]
    
    App --> WindowWrapper
    WindowWrapper --> ShortcutWrapper
    ShortcutWrapper --> ToastificationWrapper
    ToastificationWrapper --> ConnectionWrapper
    ConnectionWrapper --> DynamicColorBuilder
    DynamicColorBuilder --> MaterialAppRouter
    
    MaterialAppRouter --> Router["GoRouter Navigation"]
```

**Sources:** [lib/features/app/widget/app.dart:78-121]()

Each wrapper provides specific functionality:

| Wrapper | Purpose | Platform |
|---------|---------|----------|
| `WindowWrapper` | Manages desktop window lifecycle, handles close events | Desktop only |
| `ShortcutWrapper` | Registers keyboard shortcuts | All platforms |
| `ToastificationWrapper` | Provides toast notification infrastructure | All platforms |
| `ConnectionWrapper` | Monitors VPN connection state | All platforms |
| `DynamicColorBuilder` | Applies Material You dynamic colors | All platforms |

### Application Lifecycle Management

The `App` widget implements lifecycle observers through `useAppLifecycleState()` to manage core service states:

```mermaid
stateDiagram-v2
    [*] --> Active
    Active --> Inactive: onInactive()
    Active --> Paused: onPause()
    Inactive --> Active: onResume()
    Paused --> Active: onResume()
    
    Inactive: Calls closeFront() on mobile
    Paused: Calls closeFront() on mobile
    Active: Calls init() on core service
```

On mobile platforms, the app closes the front-end core interface when paused/inactive and reinitializes when resumed. Desktop platforms skip this optimization.

**Sources:** [lib/features/app/widget/app.dart:34-55](), [lib/features/app/widget/app.dart:186-201]()

## Navigation System

Navigation is handled by GoRouter through `goRouterNotiferProvider`. The router configuration is watched as a Riverpod provider and includes:

- Named routes for all major screens
- Platform-aware breakpoint management via `activeBreakpointNotifierProvider`
- Dialog overlays through `SentryUserInteractionWidget`
- Upgrade alerts via `UpgradeAlert` widget

The active breakpoint notifier tracks screen size categories (mobile, tablet, desktop) and updates routing behavior accordingly.

**Sources:** [lib/features/app/widget/app.dart:60-74]()

## Theme and Localization

### Theme Management

The application uses `AppTheme` class which generates both light and dark themes:

```mermaid
graph LR
    ThemePreferences["themePreferencesProvider"]
    LocalePreferences["localePreferencesProvider"]
    AppTheme["AppTheme(themeMode, fontFamily)"]
    DynamicColors["DynamicColorBuilder"]
    MaterialTheme["Material Theme"]
    
    ThemePreferences --> AppTheme
    LocalePreferences --> AppTheme
    AppTheme --> MaterialTheme
    DynamicColors --> MaterialTheme
    
    MaterialTheme --> LightTheme["lightTheme()"]
    MaterialTheme --> DarkTheme["darkTheme()"]
```

The theme mode and preferred font family are stored in preferences and watched via Riverpod providers. Dynamic colors from `DynamicColorBuilder` are integrated into both theme variants.

**Sources:** [lib/features/app/widget/app.dart:62-63](), [lib/features/app/widget/app.dart:82-116]()

### Localization

Localization uses the `translationsProvider` with `AppLocaleUtils.supportedLocales`. The selected locale is persisted via `localePreferencesProvider` and applied to `MaterialApp.router`:

- Supported locales list from generated translations
- `GlobalMaterialLocalizations.delegates` for Material widgets
- Locale-specific font family preferences

**Sources:** [lib/features/app/widget/app.dart:86-88]()

### System UI Customization

The app customizes system UI chrome through `AnnotatedRegion<SystemUiOverlayStyle>`:

```dart
SystemUiOverlayStyle(
  statusBarColor: theme.scaffoldBackgroundColor,
  systemNavigationBarColor: theme.scaffoldBackgroundColor,
  systemNavigationBarIconBrightness: theme.brightness == Brightness.dark 
    ? Brightness.light 
    : Brightness.dark,
)
```

**Sources:** [lib/features/app/widget/app.dart:104-113]()

## Desktop-Specific UI

### Window Management

Desktop platforms use `WindowWrapper` to handle window lifecycle events through the `WindowListener` interface:

```mermaid
stateDiagram-v2
    [*] --> Initialized
    Initialized --> Visible: show()
    Visible --> Hidden: hide()
    Hidden --> Visible: show()
    Visible --> Closing: onWindowClose()
    Closing --> Hidden: ActionsAtClosing.hide
    Closing --> Exited: ActionsAtClosing.exit
    Closing --> AskDialog: ActionsAtClosing.ask
    AskDialog --> Hidden
    AskDialog --> Exited
    
    note right of Closing
        Consults Preferences.actionAtClose
    end note
```

The window wrapper listens for:
- `onWindowClose()` - Handles close button according to user preference
- `onWindowResized()`, `onWindowMoved()` - Persists window state
- `onWindowMaximize()`, `onWindowUnmaximize()` - Tracks maximize state
- `onWindowFocus()` - Triggers UI refresh

Window state persistence includes:
- `Preferences.windowSize` - Last known size
- `Preferences.windowPosition` - Last known position  
- `Preferences.windowMaximized` - Maximize state

**Sources:** [lib/features/window/widget/window_wrapper.dart](), [lib/features/window/notifier/window_notifier.dart:33-76]()

### System Tray

Desktop platforms display a system tray icon that reflects connection status:

```mermaid
graph TB
    SystemTrayNotifier["SystemTrayNotifier (TrayListener)"]
    ConnectionStatus["connectionNotifierProvider"]
    ActiveProxy["activeProxyNotifierProvider"]
    
    SystemTrayNotifier --> SetIcon["setIcon(status)"]
    SystemTrayNotifier --> SetTooltip["setToolTip(status, delay)"]
    SystemTrayNotifier --> SetMenu["setContextMenu()"]
    
    ConnectionStatus --> SystemTrayNotifier
    ActiveProxy --> SystemTrayNotifier
    
    SetMenu --> MenuConnect["Connect/Disconnect"]
    SetMenu --> MenuServiceMode["Service Mode Submenu"]
    SetMenu --> MenuQuit["Quit"]
    
    Click["User Click Events"]
    Click --> LeftClick["onTrayIconMouseDown()"]
    Click --> RightClick["onTrayIconRightMouseDown()"]
    
    LeftClick --> ShowHide["showOrHide() window"]
    RightClick --> ShowMenu["popUpContextMenu()"]
```

The system tray icon changes based on connection status:
- **Connected**: `tray-icon-connected` (green)
- **Connecting/Disconnecting**: `tray-icon-disconnected` (yellow)
- **Disconnected**: `tray-icon` (dark mode aware)

The context menu provides quick access to:
- Toggle connection state
- Switch service mode (VPN/System Proxy/Proxy)
- Exit application

**Sources:** [lib/features/system_tray/notifier/system_tray_notifier.dart:22-158]()

## Settings Interface Structure

The settings system uses a hierarchical navigation structure with a main settings page linking to specialized configuration pages.

### Settings Page Hierarchy

```mermaid
graph TD
    SettingsPage["SettingsPage"]
    
    SettingsPage --> General["GeneralPage"]
    SettingsPage --> Route["RouteOptionsPage"]
    SettingsPage --> DNS["DnsOptionsPage"]
    SettingsPage --> Inbound["InboundOptionsPage"]
    SettingsPage --> TLS["TlsTricksPage"]
    SettingsPage --> WARP["WarpOptionsPage"]
    
    General --> Locale["Locale Selection"]
    General --> Theme["Theme Mode"]
    General --> AutoStart["Auto Start (Desktop)"]
    General --> LogLevel["Log Level"]
    
    Route --> Region["Region Selection"]
    Route --> BlockAds["Block Ads"]
    Route --> PerAppProxy["Per-App Proxy (Android)"]
    
    DNS --> RemoteDNS["Remote DNS"]
    DNS --> DirectDNS["Direct DNS"]
    DNS --> FakeDNS["Fake DNS"]
    
    Inbound --> ServiceMode["Service Mode"]
    Inbound --> Ports["Port Configuration"]
    Inbound --> LAN["LAN Connections"]
    
    TLS --> Fragment["TLS Fragment"]
    TLS --> Padding["TLS Padding"]
    TLS --> MixedSNI["Mixed SNI Case"]
    
    WARP --> Generate["Generate Config"]
    WARP --> License["License Key"]
    WARP --> DetourMode["Detour Mode"]
```

**Sources:** [lib/features/settings/overview/settings_page.dart:141-196]()

Each settings section is implemented as a separate page that can be navigated to via named routes. The main settings page displays a list of `SettingsSection` widgets that link to these pages.

### Settings Import/Export

The settings page includes a menu for configuration management:

| Action | Description |
|--------|-------------|
| Import from Clipboard | Load settings JSON from clipboard with confirmation |
| Import from File | Load settings JSON from file picker with confirmation |
| Export (Anonymous) to Clipboard | Copy settings JSON excluding private keys |
| Export (Anonymous) to File | Save settings JSON excluding private keys |
| Export (All) to Clipboard | Copy all settings including private keys |
| Export (All) to File | Save all settings including private keys |
| Reset | Restore all settings to defaults |

Private preference keys (WARP licenses, access tokens, account IDs, WireGuard configs) are excluded from anonymous exports per `ConfigOptions.privatePreferencesKeys`.

**Sources:** [lib/features/settings/overview/settings_page.dart:60-126](), [lib/features/settings/data/config_option_repository.dart:281-290]()

## Reusable UI Components

### Preference Widgets

The settings system uses standardized preference widgets defined in `preference_tile.dart`:

#### ValuePreferenceWidget

Generic widget for editing preference values:

```dart
ValuePreferenceWidget<T>(
  value: currentValue,
  preferences: preferencesNotifier,
  title: "Setting Name",
  icon: Icons.icon_name,
  presentValue: (value) => value.toString(),
  formatInputValue: (value) => value.format(),
  validateInput: (input) => isValid(input),
  inputToValue: (input) => parse(input),
)
```

Displays current value as subtitle and opens a dialog for editing. Supports validation, formatting, and type conversion.

**Sources:** [lib/features/settings/widget/preference_tile.dart:8-64]()

#### ChoicePreferenceWidget

Widget for selecting from a list of choices:

```dart
ChoicePreferenceWidget<T>(
  selected: currentChoice,
  preferences: preferencesNotifier,
  choices: [option1, option2, option3],
  title: "Setting Name",
  icon: Icons.icon_name,
  presentChoice: (choice) => choice.displayName,
)
```

Opens a picker dialog showing all available choices with the current selection highlighted.

**Sources:** [lib/features/settings/widget/preference_tile.dart:66-113]()

### Quick Settings Modal

A bottom sheet for rapid configuration changes accessed from the home screen:

```mermaid
graph TB
    QuickSettings["QuickSettingsModal"]
    
    QuickSettings --> ServiceModeSegment["SegmentedButton<ServiceMode>"]
    QuickSettings --> WARPToggle["WARP Enable Toggle"]
    
    ServiceModeSegment --> VPN["VPN"]
    ServiceModeSegment --> SystemProxy["System Proxy"]
    ServiceModeSegment --> Proxy["Proxy"]
    
    WARPToggle --> LongPress["Long Press: Navigate to WARP Options"]
    WARPToggle --> Tap["Tap: Toggle WARP"]
```

The quick settings modal provides:
- Service mode selection via segmented button
- WARP enable/disable toggle with long-press navigation to full settings

**Sources:** [lib/core/router/bottom_sheets/widgets/quick_settings_modal.dart]()

## State Management Integration

All UI components integrate with Riverpod for state management:

### Provider Watching Pattern

```mermaid
graph LR
    Widget["HookConsumerWidget"]
    Provider["Riverpod Provider"]
    Notifier["StateNotifier"]
    Repository["Repository/Service"]
    
    Widget -->|"ref.watch()"| Provider
    Provider -->|state| Widget
    Widget -->|"ref.read().update()"| Notifier
    Notifier --> Repository
    Repository --> Notifier
```

Common patterns:
- `ref.watch(provider)` - Subscribe to state changes for UI updates
- `ref.read(provider.notifier).update(value)` - Modify state
- `ref.listen(provider, callback)` - Side effects without rebuilding
- `ref.invalidate(provider)` - Force refresh

### Preference Notifiers

Configuration options use `PreferencesNotifier` which provides:
- Automatic persistence to `SharedPreferences`
- Type-safe value mapping (storage type ↔ runtime type)
- Validation before updates
- Reset to default values
- Optional value lists for pickers

All `ConfigOptions` static fields are `PreferencesNotifier` instances that automatically sync with persistent storage.

**Sources:** [lib/features/settings/data/config_option_repository.dart:18-350]()

### Async State Handling

UI widgets handle async provider states using `.when()`:

```dart
asyncProvider.when(
  data: (value) => DataWidget(value),
  loading: () => LoadingIndicator(),
  error: (error, stack) => ErrorWidget(error),
)
```

This pattern is used throughout the UI for features like:
- Loading profile lists
- Fetching active proxy information
- Checking battery optimization status
- Generating WARP configurations

**Sources:** [lib/features/settings/overview/sections/warp_options_page.dart:36-44]()

## Platform-Specific Adaptations

The UI adapts to platform capabilities:

| Feature | Android | iOS | Desktop |
|---------|---------|-----|---------|
| System Tray | ❌ | ❌ | ✅ |
| Window Management | ❌ | ❌ | ✅ |
| Auto Start | ❌ | ❌ | ✅ |
| Silent Start | ❌ | ❌ | ✅ |
| Per-App Proxy | ✅ | ❌ | ❌ |
| Dynamic Notification | ✅ | ❌ | ❌ |
| Haptic Feedback | ✅ | Limited | ❌ |
| Battery Optimization | ✅ | ❌ | ❌ |
| High Refresh Rate | ✅ | Auto | Auto |

Platform checks use `PlatformUtils.isDesktop`, `PlatformUtils.isAndroid`, `PlatformUtils.isIOS` throughout the UI code to conditionally render features.

**Sources:** [lib/features/app/widget/app.dart:42-55](), [lib/features/settings/overview/sections/general_page.dart:29-66]()

---

# Page: Application Lifecycle

# Application Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/bootstrap.dart](lib/bootstrap.dart)
- [lib/core/preferences/preferences_migration.dart](lib/core/preferences/preferences_migration.dart)
- [lib/core/router/bottom_sheets/widgets/quick_settings_modal.dart](lib/core/router/bottom_sheets/widgets/quick_settings_modal.dart)
- [lib/features/app/widget/app.dart](lib/features/app/widget/app.dart)
- [lib/features/deep_link/notifier/deep_link_notifier.dart](lib/features/deep_link/notifier/deep_link_notifier.dart)
- [lib/features/settings/data/config_option_repository.dart](lib/features/settings/data/config_option_repository.dart)
- [lib/features/settings/overview/sections/dns_options_page.dart](lib/features/settings/overview/sections/dns_options_page.dart)
- [lib/features/settings/overview/sections/general_page.dart](lib/features/settings/overview/sections/general_page.dart)
- [lib/features/settings/overview/sections/inbound_options_page.dart](lib/features/settings/overview/sections/inbound_options_page.dart)
- [lib/features/settings/overview/sections/route_options_page.dart](lib/features/settings/overview/sections/route_options_page.dart)
- [lib/features/settings/overview/sections/tls_tricks_page.dart](lib/features/settings/overview/sections/tls_tricks_page.dart)
- [lib/features/settings/overview/sections/warp_options_page.dart](lib/features/settings/overview/sections/warp_options_page.dart)
- [lib/features/settings/overview/settings_page.dart](lib/features/settings/overview/settings_page.dart)
- [lib/features/settings/widget/preference_tile.dart](lib/features/settings/widget/preference_tile.dart)
- [lib/features/system_tray/notifier/system_tray_notifier.dart](lib/features/system_tray/notifier/system_tray_notifier.dart)
- [lib/features/system_tray/widget/system_tray_wrapper.dart](lib/features/system_tray/widget/system_tray_wrapper.dart)
- [lib/features/window/notifier/window_notifier.dart](lib/features/window/notifier/window_notifier.dart)
- [lib/features/window/widget/window_wrapper.dart](lib/features/window/widget/window_wrapper.dart)

</details>



This document explains the application initialization, bootstrap process, and lifecycle management in Hiddify. It covers how the application starts up, how it manages window and tray interactions on desktop platforms, and how it responds to platform lifecycle events.

For information about the user interface structure and navigation, see [User Interface](#6). For details about specific UI screens, see [Onboarding Experience](#6.2), [Profile Interface](#6.3), and [Settings and Configuration UI](#6.4).

## Overview

The application lifecycle encompasses three main phases:

1. **Bootstrap**: Sequential initialization of core services, repositories, and platform-specific components
2. **Runtime Lifecycle**: Monitoring and responding to platform lifecycle events (pause, resume, background)
3. **Window Management**: Desktop-specific window state management, system tray integration, and closing behavior

The bootstrap process is orchestrated by the `lazyBootstrap()` function, while runtime lifecycle management is handled by the root `App` widget. Desktop platforms have additional window and system tray lifecycle management.

## Bootstrap Process

### Initialization Sequence

The `lazyBootstrap()` function in [lib/bootstrap.dart]() coordinates the sequential initialization of all application components. This function is called from the platform-specific main entry points before the Flutter widget tree is built.

```mermaid
graph TD
    Start["Application Start"] --> PreInit["Pre-initialization"]
    PreInit --> Container["Create ProviderContainer"]
    Container --> Directories["Initialize Directories"]
    Directories --> Logger["Initialize Logger"]
    Logger --> AppInfo["Load App Info"]
    AppInfo --> Prefs["Load Preferences"]
    Prefs --> Analytics["Setup Analytics"]
    Analytics --> Migration["Migrate Preferences"]
    Migration --> PlatformCheck{"Platform?"}
    
    PlatformCheck -->|Desktop| WindowInit["Initialize Window Controller"]
    PlatformCheck -->|Mobile| SkipWindow["Skip Window Setup"]
    
    WindowInit --> SilentCheck{"Silent Start?"}
    SilentCheck -->|Yes| KeepHidden["Keep Window Hidden"]
    SilentCheck -->|No| ShowWindow["Show Window"]
    
    KeepHidden --> AutoStart["Setup Auto-Start"]
    ShowWindow --> AutoStart
    SkipWindow --> LogRepo["Initialize Log Repository"]
    AutoStart --> LogRepo
    
    LogRepo --> PostLogger["Post-Init Logger"]
    PostLogger --> ProfileRepo["Initialize Profile Repository"]
    ProfileRepo --> Translations["Load Translations"]
    Translations --> ActiveProfile["Load Active Profile"]
    ActiveProfile --> CoreService["Initialize HiddifyCoreService"]
    CoreService --> PlatformFeatures{"Platform-specific Features"}
    
    PlatformFeatures -->|Desktop| SystemTray["Setup System Tray"]
    PlatformFeatures -->|Android| DisplayMode["Set High Refresh Rate"]
    PlatformFeatures -->|iOS| Skip["Skip Platform Features"]
    
    SystemTray --> RunApp["runApp()"]
    DisplayMode --> RunApp
    Skip --> RunApp
    
    RunApp --> RemoveSplash["Remove Native Splash"]
    RemoveSplash --> End["App Running"]
```

**Initialization Sequence Diagram**

Sources: [lib/bootstrap.dart:32-125]()

### Key Bootstrap Steps

The bootstrap process initializes components in a specific order to handle dependencies:

| Step | Component | Purpose | Timeout |
|------|-----------|---------|---------|
| 1 | `appDirectoriesProvider` | Establish file system paths | None |
| 2 | `LoggerController` | Initialize logging system | None |
| 3 | `appInfoProvider` | Load application metadata | None |
| 4 | `sharedPreferencesProvider` | Load user preferences | None |
| 5 | `analyticsControllerProvider` | Setup error tracking (if enabled) | None |
| 6 | `PreferencesMigration` | Migrate settings from older versions | None |
| 7 | `windowNotifierProvider` (desktop) | Initialize window management | None |
| 8 | `autoStartNotifierProvider` (desktop) | Setup auto-start capability | None |
| 9 | `logRepositoryProvider` | Initialize log database | None |
| 10 | `profileRepositoryProvider` | Initialize profile database | None |
| 11 | `translationsProvider` | Load localization strings | None |
| 12 | `activeProfileProvider` | Load currently active profile | 1000ms |
| 13 | `hiddifyCoreServiceProvider` | Initialize proxy core | None |
| 14 | `systemTrayNotifierProvider` (desktop) | Setup system tray | 1000ms |

Sources: [lib/bootstrap.dart:44-108]()

### Error Handling During Bootstrap

Bootstrap uses two initialization helper functions:

- `_init<T>()`: Logs initialization progress and rethrows errors [lib/bootstrap.dart:127-141]()
- `_safeInit<T>()`: Wraps `_init()` but catches and logs errors without halting bootstrap [lib/bootstrap.dart:143-149]()

Critical components use `_init()`, while optional features (like system tray, deep linking) use `_safeInit()` with timeouts to prevent bootstrap failures from non-essential features.

### Desktop-Specific Bootstrap

On desktop platforms, additional initialization occurs:

1. **Window Controller**: Initializes window management system [lib/bootstrap.dart:69]()
2. **Silent Start**: Checks `Preferences.silentStart` to determine if window should be shown [lib/bootstrap.dart:71-77]()
3. **Auto-Start**: Configures system auto-start service [lib/bootstrap.dart:78]()
4. **System Tray**: Creates system tray icon with connection status [lib/bootstrap.dart:100]()

Sources: [lib/bootstrap.dart:68-101]()

### Provider Container Hierarchy

The bootstrap creates a root `ProviderContainer` that is passed as the parent to the `ProviderScope` widget:

```mermaid
graph TB
    BootstrapContainer["Bootstrap ProviderContainer<br/>(overrides environmentProvider)"]
    ProviderScope["ProviderScope<br/>(parent: BootstrapContainer)"]
    RiverpodObserver["RiverpodObserver<br/>(debugging & logging)"]
    App["App Widget<br/>(root of widget tree)"]
    
    BootstrapContainer --> ProviderScope
    RiverpodObserver -.observes.-> ProviderScope
    ProviderScope --> App
```

**Provider Container Hierarchy**

This hierarchy allows the bootstrap container to provide environment-specific configuration while the app-level container observes all provider state changes through `RiverpodObserver`.

Sources: [lib/bootstrap.dart:42, 114-118]()

## App Widget Lifecycle

### Lifecycle State Monitoring

The `App` widget monitors platform lifecycle events using the `useAppLifecycleState()` hook and responds to state transitions:

```mermaid
stateDiagram-v2
    [*] --> Resumed: App Launch
    
    Resumed --> Inactive: User switches away
    Resumed --> Paused: App backgrounds
    
    Inactive --> Resumed: Return to app
    Inactive --> Paused: Complete background
    
    Paused --> Resumed: Restore app
    Paused --> [*]: App terminated
    
    note right of Resumed
        onResume()
        - Re-init HiddifyCoreService
        - Invalidate per-app proxy (Android)
    end note
    
    note right of Inactive
        onInactive()
        - Calls onPause() (mobile only)
    end note
    
    note right of Paused
        onPause()
        - Close HiddifyCore frontend (mobile only)
        - Set isOnPauseCalled flag
    end note
```

**Application Lifecycle State Machine**

Sources: [lib/features/app/widget/app.dart:186-201]()

### Lifecycle Handlers

The `App` class implements three lifecycle handlers:

**`onPause(WidgetRef ref)`** [lib/features/app/widget/app.dart:41-45]()
- Skipped on desktop platforms
- Calls `hiddifyCoreServiceProvider.closeFront()` to close the core frontend
- Sets `isOnPauseCalled` flag to track background state

**`onInactive(WidgetRef ref)`** [lib/features/app/widget/app.dart:37-39]()
- Delegates to `onPause()` for consistent behavior

**`onResume(WidgetRef ref)`** [lib/features/app/widget/app.dart:47-55]()
- Calls `hiddifyCoreServiceProvider.init()` to reinitialize core service
- On Android, invalidates `perAppProxyServiceProvider` if app was paused
- Resets `isOnPauseCalled` flag

### Widget Hierarchy

The `App` widget establishes the core widget hierarchy:

```mermaid
graph TD
    App["App (HookConsumerWidget)"]
    WindowWrapper["WindowWrapper<br/>(desktop window lifecycle)"]
    ShortcutWrapper["ShortcutWrapper<br/>(keyboard shortcuts)"]
    ToastificationWrapper["ToastificationWrapper<br/>(toast notifications)"]
    ConnectionWrapper["ConnectionWrapper<br/>(VPN connection monitoring)"]
    DynamicColor["DynamicColorBuilder<br/>(system color scheme)"]
    MaterialApp["MaterialApp.router<br/>(routing & theme)"]
    
    App --> WindowWrapper
    WindowWrapper --> ShortcutWrapper
    ShortcutWrapper --> ToastificationWrapper
    ToastificationWrapper --> ConnectionWrapper
    ConnectionWrapper --> DynamicColor
    DynamicColor --> MaterialApp
```

**App Widget Hierarchy**

Each wrapper handles a specific cross-cutting concern:
- **WindowWrapper**: Desktop window event handling
- **ShortcutWrapper**: Global keyboard shortcuts
- **ToastificationWrapper**: In-app notification system
- **ConnectionWrapper**: VPN connection lifecycle
- **DynamicColorBuilder**: Material You dynamic colors

Sources: [lib/features/app/widget/app.dart:78-121]()

### Background Listeners

The `App` widget registers listeners for background updates:

- `foregroundProfilesUpdateNotifierProvider`: Monitors profile updates [lib/features/app/widget/app.dart:67]()
- `perAppProxyServiceProvider`: Android per-app proxy service [lib/features/app/widget/app.dart:68]()
- `systemTrayNotifierProvider`: Desktop system tray updates [lib/features/app/widget/app.dart:69]()

These listeners ensure providers remain active even when not directly watched by the UI.

Sources: [lib/features/app/widget/app.dart:67-69]()

## Desktop Window Management

### Window Initialization

The `WindowNotifier` manages desktop window initialization and state persistence. During bootstrap, it:

1. **Ensures Window Manager**: Calls `windowManager.ensureInitialized()` [lib/features/window/notifier/window_notifier.dart:29]()
2. **Restores Window State**: Loads saved window position, size, and maximized state [lib/features/window/notifier/window_notifier.dart:30]()

The window state includes:

| State | Preference Key | Default Value |
|-------|---------------|---------------|
| Maximized | `Preferences.windowMaximized` | `false` |
| Size | `Preferences.windowSize` | `Size(868, 668)` |
| Position | `Preferences.windowPosition` | Centered |
| Minimum Size | (constant) | `Size(368, 568)` |

Sources: [lib/features/window/notifier/window_notifier.dart:15-76]()

### Window State Restoration

The `initWindowState()` method restores the window configuration:

```mermaid
graph TD
    Start["Window Initialization"] --> LoadState["Load Saved State"]
    LoadState --> CheckVisible{"Position<br/>Visible?"}
    
    CheckVisible -->|Yes| RestorePos["Restore Position"]
    CheckVisible -->|No| CenterWindow["Center Window"]
    
    RestorePos --> CheckMax{"Maximized?"}
    CenterWindow --> CheckMax
    
    CheckMax -->|Yes| Maximize["Maximize Window"]
    CheckMax -->|No| NormalSize["Set Normal Size"]
    
    Maximize --> SilentStart{"Silent Start?"}
    NormalSize --> SilentStart
    
    SilentStart -->|Yes| KeepHidden["Keep Hidden<br/>(accessible via tray)"]
    SilentStart -->|No| ShowWindow["Show Window"]
    
    KeepHidden --> End["Window Ready"]
    ShowWindow --> End
```

**Window State Restoration Flow**

Sources: [lib/features/window/notifier/window_notifier.dart:46-76]()

### Window Event Handling

The `WindowWrapper` widget implements `WindowListener` to handle window events:

```mermaid
graph LR
    WindowEvent["Window Event"] --> EventType{Event Type}
    
    EventType -->|onWindowClose| CloseHandler["Check ActionsAtClosing preference"]
    EventType -->|onWindowResized| SaveState["Save Window State"]
    EventType -->|onWindowMoved| SaveState
    EventType -->|onWindowMaximize| SaveState
    EventType -->|onWindowUnmaximize| SaveState
    EventType -->|onWindowFocus| Rebuild["setState (rebuild)"]
    
    CloseHandler --> ActionCheck{Action?}
    ActionCheck -->|Ask| ShowDialog["Show Confirmation Dialog"]
    ActionCheck -->|Hide| HideWindow["Hide to System Tray"]
    ActionCheck -->|Exit| ExitApp["Exit Application"]
    
    SaveState --> UpdatePrefs["Update Preferences"]
```

**Window Event Handling Flow**

Sources: [lib/features/window/widget/window_wrapper.dart:23-98]()

### Window Close Behavior

When the user attempts to close the window, the behavior depends on the `Preferences.actionAtClose` setting:

**ActionsAtClosing.ask** [lib/features/window/widget/window_wrapper.dart:61-64]()
- Shows a confirmation dialog via `dialogNotifierProvider.showWindowClosing()`
- Prevents multiple dialogs with `isWindowClosingDialogOpened` flag

**ActionsAtClosing.hide** [lib/features/window/widget/window_wrapper.dart:66-67]()
- Hides the window to system tray
- Application continues running in background

**ActionsAtClosing.exit** [lib/features/window/widget/window_wrapper.dart:69-70]()
- Calls `windowNotifierProvider.notifier.exit()`
- Aborts active VPN connection with 2-second timeout
- Destroys system tray and window

Sources: [lib/features/window/widget/window_wrapper.dart:53-72](), [lib/features/window/notifier/window_notifier.dart:121-131]()

### Window State Persistence

Window state is saved automatically on any size, position, or maximization change:

```dart
Future<void> saveWindowState() async {
  if (await windowManager.isMaximized()) {
    await ref.read(Preferences.windowMaximized.notifier).update(true);
  } else {
    final size = await windowManager.getSize();
    final position = await windowManager.getPosition();
    
    await ref.read(Preferences.windowMaximized.notifier).update(false);
    await ref.read(Preferences.windowSize.notifier).update(size);
    await ref.read(Preferences.windowPosition.notifier).update(position);
  }
}
```

Sources: [lib/features/window/notifier/window_notifier.dart:33-44]()

## System Tray Integration

### Tray Initialization

The `SystemTrayNotifier` manages the system tray icon on desktop platforms. It implements `TrayListener` to handle tray interactions:

```mermaid
graph TD
    Init["SystemTrayNotifier Initialization"] --> AddListener["Add TrayListener"]
    AddListener --> InitTray["_initializeTray()"]
    
    InitTray --> LoadData["Load Current State"]
    LoadData --> ConnStatus["Get Connection Status"]
    LoadData --> ProxyDelay["Get Proxy URL Test Delay"]
    LoadData --> ServiceMode["Get Service Mode"]
    
    ConnStatus --> ModifyStatus["Modify Status Based on Delay"]
    ProxyDelay --> ModifyStatus
    
    ModifyStatus --> SetIcon["Set Tray Icon"]
    SetIcon --> SetTooltip["Set Tooltip (non-Linux)"]
    SetTooltip --> SetMenu["Set Context Menu"]
    
    SetMenu --> Ready["Tray Ready"]
```

**System Tray Initialization Flow**

Sources: [lib/features/system_tray/notifier/system_tray_notifier.dart:24-55]()

### Tray Icon Selection

The tray icon changes based on connection status and system theme:

| Connection Status | Windows (Dark) | Windows (Light) | macOS/Linux |
|-------------------|----------------|-----------------|-------------|
| Connected | `tray_icon_connected.ico` | `tray_icon_connected.ico` | `tray_icon_connected.png` |
| Connecting | `tray_icon_disconnected.ico` | `tray_icon_disconnected.ico` | `tray_icon_disconnected.png` |
| Disconnecting | `tray_icon_disconnected.ico` | `tray_icon_disconnected.ico` | `tray_icon_disconnected.png` |
| Disconnected | `tray_icon.ico` | `tray_icon_dark.ico` | `tray_icon_dark.png` / `tray_icon.png` |

The connection status is modified based on URL test delay: if the delay is valid (>0 and <65000ms), a "Connected" status remains "Connected"; otherwise, it's downgraded to "Connecting".

Sources: [lib/features/system_tray/notifier/system_tray_notifier.dart:86-124]()

### Tray Context Menu

The tray menu provides quick access to common operations:

```mermaid
graph TD
    TrayMenu["System Tray Menu"]
    
    TrayMenu --> Dashboard["Dashboard (Linux only)"]
    TrayMenu --> Connection["Connection Toggle"]
    TrayMenu --> ServiceModeSubmenu["Service Mode Submenu"]
    TrayMenu --> Quit["Quit Application"]
    
    ServiceModeSubmenu --> Proxy["Proxy Mode"]
    ServiceModeSubmenu --> SystemProxy["System Proxy Mode"]
    ServiceModeSubmenu --> TUN["TUN/VPN Mode"]
    
    Dashboard -.onClick.-> ShowWindow["windowNotifierProvider.notifier.show()"]
    Connection -.onClick.-> ToggleConn["connectionNotifierProvider.notifier.toggleConnection()"]
    Proxy -.onClick.-> SetMode["ConfigOptions.serviceMode.notifier.update()"]
    SystemProxy -.onClick.-> SetMode
    TUN -.onClick.-> SetMode
    Quit -.onClick.-> Exit["windowNotifierProvider.notifier.exit()"]
```

**System Tray Context Menu Structure**

Sources: [lib/features/system_tray/notifier/system_tray_notifier.dart:57-84, 127-142]()

### Tray Interaction Handlers

The `SystemTrayNotifier` implements tray event handlers:

**`onTrayIconMouseDown()`** [lib/features/system_tray/notifier/system_tray_notifier.dart:145-152]()
- Called on left-click
- Toggles window visibility: `windowNotifierProvider.notifier.showOrHide()`

**`onTrayIconRightMouseDown()`** [lib/features/system_tray/notifier/system_tray_notifier.dart:155-157]()
- Called on right-click
- Shows context menu: `trayManager.popUpContextMenu()`

**`onTrayMenuItemClick(MenuItem menuItem)`** [lib/features/system_tray/notifier/system_tray_notifier.dart:127-142]()
- Handles menu item selection by checking `menuItem.key`
- Dispatches to appropriate provider action

### macOS Badge Label

On macOS, the dock icon badge displays the URL test delay:

```dart
if (Platform.isMacOS) windowManager.setBadgeLabel("${urlTestDelay}ms");
```

This provides quick visual feedback of connection quality without opening the application.

Sources: [lib/features/system_tray/notifier/system_tray_notifier.dart:110, 113]()

## Lifecycle Event Integration

### Component Interaction During Lifecycle Events

The following diagram shows how different components interact during key lifecycle events:

```mermaid
sequenceDiagram
    participant User
    participant WindowManager
    participant WindowWrapper
    participant App
    participant HiddifyCore
    participant SystemTray
    
    Note over User,SystemTray: Application Startup
    User->>WindowManager: Launch Application
    WindowManager->>WindowWrapper: initState()
    WindowManager->>WindowManager: setPreventClose(true)
    WindowManager->>App: build()
    App->>HiddifyCore: init() (via bootstrap)
    App->>SystemTray: Initialize (desktop)
    
    Note over User,SystemTray: App Backgrounding (Mobile)
    User->>App: Switch to another app
    App->>App: useAppLifecycleState() = paused
    App->>HiddifyCore: closeFront()
    
    Note over User,SystemTray: App Foregrounding (Mobile)
    User->>App: Return to app
    App->>App: useAppLifecycleState() = resumed
    App->>HiddifyCore: init()
    
    Note over User,SystemTray: Window Close (Desktop)
    User->>WindowWrapper: Close window
    WindowWrapper->>WindowWrapper: Check actionAtClose preference
    alt Ask
        WindowWrapper->>User: Show confirmation dialog
        User->>WindowWrapper: User choice
    end
    WindowWrapper->>WindowManager: hide() or exit()
    
    Note over User,SystemTray: Tray Interaction (Desktop)
    User->>SystemTray: Click tray icon
    SystemTray->>WindowManager: showOrHide()
    
    User->>SystemTray: Right-click tray
    SystemTray->>SystemTray: Show context menu
    User->>SystemTray: Select menu item
    SystemTray->>HiddifyCore: Toggle connection (if selected)
```

**Component Interaction During Lifecycle Events**

Sources: [lib/bootstrap.dart:32-125](), [lib/features/app/widget/app.dart:37-55, 186-201](), [lib/features/window/widget/window_wrapper.dart:53-72](), [lib/features/system_tray/notifier/system_tray_notifier.dart:127-157]()

### Desktop vs Mobile Lifecycle Differences

| Lifecycle Aspect | Desktop | Mobile |
|------------------|---------|--------|
| **Window Management** | Full window control (minimize, maximize, position) | System-controlled |
| **Background Behavior** | Can run hidden in system tray | Core frontend closed on pause |
| **Startup Options** | Silent start, auto-start | Always starts visible |
| **Close Behavior** | Configurable (ask/hide/exit) | Exit on close |
| **System Integration** | System tray with menu | Android notification |
| **Resume Behavior** | Re-init core if needed | Always re-init core and per-app proxy |

Sources: [lib/bootstrap.dart:68-108](), [lib/features/app/widget/app.dart:41-55]()

## Configuration and Preferences

### Lifecycle-Related Preferences

Several preferences control lifecycle behavior:

**Desktop Window Preferences**:
- `Preferences.windowMaximized`: Window maximization state
- `Preferences.windowSize`: Window dimensions
- `Preferences.windowPosition`: Window screen position
- `Preferences.actionAtClose`: Close button behavior (ask/hide/exit)
- `Preferences.silentStart`: Start hidden in system tray

**Mobile Preferences**:
- `Preferences.dynamicNotification`: Show real-time stats in notification
- `Preferences.autoCheckIp`: Automatically check IP address on connection

**General Preferences**:
- `Preferences.debugMode`: Enable debug logging
- `ConfigOptions.logLevel`: Core service log level

Sources: [lib/core/preferences/general_preferences.dart](), [lib/features/settings/data/config_option_repository.dart:34-39]()

### Silent Start Implementation

Silent start allows the application to launch without showing the window:

```mermaid
graph LR
    Bootstrap["Bootstrap Process"] --> CheckDesktop{Desktop<br/>Platform?}
    CheckDesktop -->|No| ShowApp["Show App Window"]
    CheckDesktop -->|Yes| CheckSilent{Silent Start<br/>Enabled?}
    
    CheckSilent -->|No| ShowWindow["windowNotifier.show(focus: false)"]
    CheckSilent -->|Yes| HideWindow["Keep Window Hidden"]
    
    ShowWindow --> TrayReady["System Tray Accessible"]
    HideWindow --> TrayReady
    
    TrayReady --> UserAccess["User can access via tray"]
```

**Silent Start Flow**

When `Preferences.silentStart` is enabled, the bootstrap process skips showing the window, but the system tray remains accessible for user interaction.

Sources: [lib/bootstrap.dart:71-77](), [lib/features/window/notifier/window_notifier.dart:54-75]()

---

## Summary

The Hiddify application lifecycle is managed through a multi-layered approach:

1. **Bootstrap** (`lazyBootstrap()`) initializes all services in dependency order
2. **App Widget** monitors platform lifecycle events and manages core service state
3. **Window Management** (desktop) handles window state, close behavior, and persistence
4. **System Tray** (desktop) provides background access and quick controls

Key code entities:
- `lazyBootstrap()` in [lib/bootstrap.dart]()
- `App` widget in [lib/features/app/widget/app.dart]()
- `WindowNotifier` in [lib/features/window/notifier/window_notifier.dart]()
- `WindowWrapper` in [lib/features/window/widget/window_wrapper.dart]()
- `SystemTrayNotifier` in [lib/features/system_tray/notifier/system_tray_notifier.dart]()

The lifecycle system ensures robust initialization, graceful state transitions, and platform-appropriate behavior across mobile and desktop environments.

---

# Page: Onboarding Experience

# Onboarding Experience

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/core/analytics/analytics_controller.dart](lib/core/analytics/analytics_controller.dart)
- [lib/core/analytics/analytics_filter.dart](lib/core/analytics/analytics_filter.dart)
- [lib/core/model/constants.dart](lib/core/model/constants.dart)
- [lib/core/preferences/general_preferences.dart](lib/core/preferences/general_preferences.dart)
- [lib/features/common/general_pref_tiles.dart](lib/features/common/general_pref_tiles.dart)
- [lib/features/intro/widget/intro_page.dart](lib/features/intro/widget/intro_page.dart)

</details>



## Purpose and Scope

This document describes the initial onboarding experience presented to users when they first launch the Hiddify application. The onboarding flow handles locale selection, region configuration, analytics consent, and initial app setup. For information about the overall application initialization and bootstrap process, see [Application Lifecycle](#6.1). For details about preference management beyond onboarding, see [Settings and Configuration UI](#6.4).

## Overview

The onboarding experience is implemented through the `IntroPage` widget and is displayed when the user first launches the application. The flow is controlled by the `introCompleted` preference flag, which defaults to `false` and is set to `true` when the user completes the onboarding process.

The onboarding screen presents three key configuration options:
- **Locale Selection**: Allows the user to choose their preferred language
- **Region Selection**: Determines the user's geographic region for optimized routing and DNS settings
- **Analytics Consent**: Enables or disables crash reporting and analytics via Sentry

The system includes automatic region detection using timezone and IP-based geolocation to provide sensible defaults.

**Sources:** [lib/features/intro/widget/intro_page.dart:22-237](), [lib/core/preferences/general_preferences.dart:20-24]()

## Onboarding Flow Diagram

```mermaid
flowchart TD
    Start["App Launch"] --> CheckIntro{"introCompleted?"}
    
    CheckIntro -->|false| ShowIntro["Display IntroPage"]
    CheckIntro -->|true| MainApp["Navigate to Main App"]
    
    ShowIntro --> AutoRegion["autoSelectRegion()"]
    AutoRegion --> TryTimezone["Try Timezone Detection"]
    TryTimezone -->|Success| SetRegion["Set Region & Locale"]
    TryTimezone -->|Fail| TryIP["Try IP Geolocation"]
    TryIP -->|Success| SetRegion
    TryIP -->|Fail| DefaultRegion["Use Default Region.other"]
    DefaultRegion --> SetRegion
    
    SetRegion --> DisplayUI["Display UI Components"]
    DisplayUI --> LocaleTile["LocalePrefTile"]
    DisplayUI --> RegionTile["RegionPrefTile"]
    DisplayUI --> AnalyticsTile["EnableAnalyticsPrefTile"]
    
    LocaleTile --> UserInteract["User Interaction"]
    RegionTile --> UserInteract
    AnalyticsTile --> UserInteract
    
    UserInteract --> StartButton["Click Start Button"]
    StartButton --> CheckAnalytics{"Analytics Enabled?"}
    CheckAnalytics -->|false| DisableAnalytics["disableAnalytics()"]
    CheckAnalytics -->|true| SkipDisable["Skip"]
    
    DisableAnalytics --> SetIntroComplete["Set introCompleted = true"]
    SkipDisable --> SetIntroComplete
    
    SetIntroComplete --> MainApp
```

**Sources:** [lib/features/intro/widget/intro_page.dart:36-181](), [lib/core/preferences/general_preferences.dart:20-24]()

## IntroPage Widget Architecture

The `IntroPage` is implemented as a `HookConsumerWidget` that combines UI presentation with state management using Riverpod hooks.

### Component Structure

```mermaid
graph TB
    IntroPage["IntroPage<br/>(HookConsumerWidget)"]
    
    IntroPage --> Scaffold["Scaffold"]
    Scaffold --> Body["ScrollableView<br/>Center & ConstrainedBox"]
    Scaffold --> FAB["FloatingActionButton<br/>Start Button"]
    
    Body --> Logo["Logo<br/>Assets.images.logo.svg"]
    Body --> Banner["Banner Text<br/>t.intro.banner"]
    Body --> LocaleTile["LocalePrefTile<br/>Language Selection"]
    Body --> RegionTile["RegionPrefTile<br/>Region Selection"]
    Body --> AnalyticsTile["EnableAnalyticsPrefTile<br/>Analytics Consent"]
    Body --> Terms["Terms & Conditions Link"]
    Body --> Info["GitHub & License Links"]
    
    LocaleTile --> LocaleDialog["dialogNotifierProvider<br/>showSettingPicker"]
    RegionTile --> RegionDialog["dialogNotifierProvider<br/>showRegion"]
    AnalyticsTile --> AnalyticsToggle["analyticsControllerProvider<br/>enable/disableAnalytics"]
    
    FAB --> OnPressed["onPressed Handler"]
    OnPressed --> DisableAnalyticsCheck["Check analyticsControllerProvider"]
    OnPressed --> SetComplete["Preferences.introCompleted.update(true)"]
```

**Sources:** [lib/features/intro/widget/intro_page.dart:66-180]()

### Key UI Components

| Component | Type | Purpose | File Reference |
|-----------|------|---------|----------------|
| `IntroPage` | `HookConsumerWidget` | Root widget for onboarding | [lib/features/intro/widget/intro_page.dart:22]() |
| `LocalePrefTile` | `ConsumerWidget` | Language selection tile | [lib/features/common/general_pref_tiles.dart:13-41]() |
| `RegionPrefTile` | `ConsumerWidget` | Region selection tile | [lib/features/common/general_pref_tiles.dart:43-76]() |
| `EnableAnalyticsPrefTile` | `ConsumerWidget` | Analytics consent toggle | [lib/features/common/general_pref_tiles.dart:78-106]() |

**Sources:** [lib/features/intro/widget/intro_page.dart:22-180](), [lib/features/common/general_pref_tiles.dart:1-166]()

## Auto-Region Selection System

The application attempts to automatically detect the user's region and set appropriate defaults for locale and DNS configuration. This occurs asynchronously when the `IntroPage` is first displayed.

### Detection Strategy

```mermaid
flowchart TD
    Start["autoSelectRegion()"] --> Method1["Method 1: Timezone-Based"]
    
    Method1 --> GetTimezone["TimeZoneToCountry.getLocalCountryCode()"]
    GetTimezone -->|Success| MapCountry1["_getRegionLocale(countryCode)"]
    MapCountry1 --> UpdatePrefs1["Update Region & Locale<br/>Reset DirectDnsAddress"]
    UpdatePrefs1 --> Done["Return"]
    
    GetTimezone -->|Exception| Method2["Method 2: IP-Based"]
    Method2 --> HTTPCall["DioHttpClient.get<br/>https://api.ip.sb/geoip/"]
    HTTPCall -->|200 OK| ParseJSON["Parse JSON Response"]
    ParseJSON --> MapCountry2["_getRegionLocale(country_code)"]
    MapCountry2 --> UpdatePrefs2["Update Region & Locale"]
    UpdatePrefs2 --> Done
    
    HTTPCall -->|Error| DefaultFallback["Use Default<br/>Region.other, AppLocale.en"]
    DefaultFallback --> Done
```

**Sources:** [lib/features/intro/widget/intro_page.dart:183-217]()

### Region-Locale Mapping

The `_getRegionLocale()` method maps country codes to specific regions and locales:

```mermaid
graph LR
    CountryCode["Country Code"] --> Mapping{_getRegionLocale}
    
    Mapping -->|IR| Iran["Region.ir<br/>AppLocale.fa"]
    Mapping -->|CN| China["Region.cn<br/>AppLocale.zhCn"]
    Mapping -->|RU| Russia["Region.ru<br/>AppLocale.ru"]
    Mapping -->|AF| Afghanistan["Region.af<br/>AppLocale.fa"]
    Mapping -->|BR| Brazil["Region.other<br/>AppLocale.ptBr"]
    Mapping -->|TR| Turkey["Region.other<br/>AppLocale.tr"]
    Mapping -->|Other| Default["Region.other<br/>AppLocale.en"]
```

| Country Code | Region | Locale | Notes |
|--------------|--------|--------|-------|
| IR | `Region.ir` | `AppLocale.fa` | Iran - Farsi |
| CN | `Region.cn` | `AppLocale.zhCn` | China - Simplified Chinese |
| RU | `Region.ru` | `AppLocale.ru` | Russia - Russian |
| AF | `Region.af` | `AppLocale.fa` | Afghanistan - Farsi |
| BR | `Region.other` | `AppLocale.ptBr` | Brazil - Portuguese |
| TR | `Region.other` | `AppLocale.tr` | Turkey - Turkish |
| Default | `Region.other` | `AppLocale.en` | All others - English |

**Sources:** [lib/features/intro/widget/intro_page.dart:219-236]()

### Detection Implementation Details

The detection process uses two fallback mechanisms:

1. **Timezone-based detection** ([lib/features/intro/widget/intro_page.dart:185-194]()):
   - Uses `TimeZoneToCountry.getLocalCountryCode()` package
   - Infers country from system timezone
   - More reliable as it doesn't require network access

2. **IP-based geolocation** ([lib/features/intro/widget/intro_page.dart:196-216]()):
   - Falls back if timezone detection fails
   - Makes HTTP request to `https://api.ip.sb/geoip/`
   - Parses JSON response for `country_code` field
   - Uses 2-second timeout for responsiveness
   - User-Agent mimics Firefox browser

The `locationInfoLoaded` static flag ([lib/features/intro/widget/intro_page.dart:25]()) ensures the auto-detection only runs once per session.

**Sources:** [lib/features/intro/widget/intro_page.dart:183-217]()

## User Preference Configuration

### Locale Selection

The `LocalePrefTile` widget allows users to select their preferred application language.

**Implementation**: [lib/features/common/general_pref_tiles.dart:13-41]()

**Key behaviors:**
- Displays current locale using `locale.localeName`
- Opens a picker dialog via `dialogNotifierProvider.showSettingPicker<AppLocale>()`
- Updates locale via `localePreferencesProvider.notifier.changeLocale()`
- Provides all available locales from `AppLocale.values`
- Includes a reset button to revert to English (`AppLocale.en`)

**State management:**
- Current locale: `ref.watch(localePreferencesProvider)`
- Update action: `ref.read(localePreferencesProvider.notifier).changeLocale(selectedLocale)`

### Region Selection

The `RegionPrefTile` widget configures the user's geographic region, which affects DNS and routing behavior.

**Implementation**: [lib/features/common/general_pref_tiles.dart:43-76]()

**Key behaviors:**
- Displays current region using `region.present(t)`
- Opens region picker via `dialogNotifierProvider.notifier.showRegion()`
- Updates region via `ConfigOptions.region.notifier.update()`
- Automatically resets `directDnsAddress` when region changes

**State management:**
- Current region: `ref.watch(ConfigOptions.region)`
- Update sequence:
  1. `ConfigOptions.region.notifier.update(selectedRegion)`
  2. `ConfigOptions.directDnsAddress.notifier.reset()`

**Side effects:**
When the region changes, the direct DNS address is reset to ensure compatibility with the new region's network characteristics.

### Analytics Consent

The `EnableAnalyticsPrefTile` widget manages user consent for crash reporting and analytics.

**Implementation**: [lib/features/common/general_pref_tiles.dart:78-106]()

**Key behaviors:**
- Displays as adaptive switch (Material/Cupertino based on platform)
- Shows explanatory subtitle from translations
- Toggles Sentry integration on/off

**State management:**
- Current state: `ref.watch(analyticsControllerProvider).requireValue`
- Enable: `ref.read(analyticsControllerProvider.notifier).enableAnalytics()`
- Disable: `ref.read(analyticsControllerProvider.notifier).disableAnalytics()`

**Sources:** [lib/features/common/general_pref_tiles.dart:13-106]()

## Onboarding Completion Flow

### Start Button Handler

The floating action button at the bottom of the intro screen triggers the completion sequence:

```mermaid
sequenceDiagram
    participant User
    participant IntroPage
    participant AnalyticsController
    participant Preferences
    participant App
    
    User->>IntroPage: Click Start Button
    IntroPage->>IntroPage: Set isStarting = true
    IntroPage->>AnalyticsController: Check analyticsControllerProvider
    
    alt Analytics Disabled
        IntroPage->>AnalyticsController: disableAnalytics()
        AnalyticsController->>AnalyticsController: Close Sentry
        AnalyticsController->>AnalyticsController: Remove printer
    end
    
    IntroPage->>Preferences: introCompleted.notifier.update(true)
    Preferences->>Preferences: Write to SharedPreferences
    Preferences->>App: Trigger navigation
    App->>User: Show Main Application
```

**Sources:** [lib/features/intro/widget/intro_page.dart:161-179]()

### Implementation Details

The start button handler ([lib/features/intro/widget/intro_page.dart:166-178]()):

1. **Loading state management**: Uses `isStarting` hook to prevent multiple clicks
2. **Analytics check**: Reads `analyticsControllerProvider.requireValue`
3. **Conditional disable**: If analytics is disabled, calls `disableAnalytics()` ([lib/core/analytics/analytics_controller.dart:63-72]())
4. **Preference update**: Sets `Preferences.introCompleted` to `true` ([lib/core/preferences/general_preferences.dart:20-24]())

The `introCompleted` preference controls whether the intro page is shown on subsequent launches. The debug mode can override this with `_debugIntroPage` flag ([lib/core/preferences/general_preferences.dart:17-24]()).

**Sources:** [lib/features/intro/widget/intro_page.dart:166-179](), [lib/core/preferences/general_preferences.dart:20-24]()

## Analytics Integration

### Analytics Controller

The `AnalyticsController` manages the Sentry integration for crash reporting and analytics.

**Implementation**: [lib/core/analytics/analytics_controller.dart:19-73]()

**Key components:**
- **State**: `AsyncValue<bool>` indicating whether analytics is enabled
- **Storage**: `SharedPreferences` key `"enable_analytics"` ([lib/core/analytics/analytics_controller.dart:15]())
- **Default**: Analytics enabled by default (`true`)

### Enable Analytics Flow

```mermaid
flowchart TD
    Enable["enableAnalytics()"] --> Loading["Set AsyncLoading"]
    Loading --> WritePref["Write true to SharedPreferences"]
    WritePref --> InitSentry["SentryFlutter.init()"]
    
    InitSentry --> SetDSN["Set DSN<br/>(only if !kDebugMode)"]
    InitSentry --> ConfigSentry["Configure Sentry Options"]
    InitSentry --> AddIntegration["Add SentryLoggyIntegration"]
    InitSentry --> SetFilter["Set beforeSend filter"]
    
    ConfigSentry --> AddPrinter["LoggerController.addPrinter<br/>'analytics'"]
    AddPrinter --> SetEnabled["Set state to AsyncData(true)"]
```

**Configuration details** ([lib/core/analytics/analytics_controller.dart:42-57]()):
- **DSN**: Only set in release mode (production)
- **Native crash handling**: Enabled for Android/iOS
- **NDK scope sync**: Enabled for Android native crashes
- **Traces sample rate**: 20% of transactions
- **User interaction tracing**: Enabled
- **Server name**: Anonymized (empty string)
- **Before send filter**: Applied via `sentryBeforeSend`

### Disable Analytics Flow

```mermaid
flowchart TD
    Disable["disableAnalytics()"] --> Loading["Set AsyncLoading"]
    Loading --> WritePref["Write false to SharedPreferences"]
    WritePref --> CloseSentry["Sentry.close()"]
    CloseSentry --> RemovePrinter["LoggerController.removePrinter<br/>'analytics'"]
    RemovePrinter --> SetDisabled["Set state to AsyncData(false)"]
```

**Implementation**: [lib/core/analytics/analytics_controller.dart:63-72]()

### Privacy Filtering

The analytics system includes privacy-preserving filters ([lib/core/analytics/analytics_filter.dart:8-12]()):

1. **Before send hook**: Anonymizes user data
   - Email: Empty string
   - Username: Empty string
   - IP address: `"0.0.0.0"`

2. **Event filtering**: Prevents sending certain exception types
   - `DioException`: Network errors
   - `SocketException`: Socket errors
   - `HttpException`: HTTP errors
   - `HandshakeException`: SSL/TLS errors
   - `ExpectedFailure`: Expected application failures
   - `ExpectedMeasuredFailure`: Expected failures with metrics

This ensures that only unexpected crashes and critical errors are reported while preserving user privacy.

**Sources:** [lib/core/analytics/analytics_controller.dart:28-72](), [lib/core/analytics/analytics_filter.dart:1-32]()

## Focus Management and Accessibility

The `IntroPage` implements keyboard focus management for TV/remote control interfaces:

**Implementation details** ([lib/features/intro/widget/intro_page.dart:28-64]()):

1. **Focus nodes**: Created for each clickable link using `useFocusNode()` hook
   - Terms and Conditions link
   - GitHub repository link
   - License link

2. **Focus states**: Tracked using `ValueNotifier<bool>` hooks to update UI on focus changes

3. **Key event handling**: `_handleKeyEvent()` method handles keyboard selection
   - Responds to `select`, `enter`, and `tab` keys
   - Opens URLs when focused items are activated

4. **Visual feedback**: Link colors change when focused (green for focused, blue for unfocused)

This enables navigation and interaction on platforms with keyboard/remote control input.

**Sources:** [lib/features/intro/widget/intro_page.dart:28-64](), [lib/features/intro/widget/intro_page.dart:100-154]()

## Constants and Configuration

### IntroConst

The `IntroConst` class ([lib/core/model/constants.dart:54-60]()) defines constants for the intro page:

| Constant | Value | Purpose |
|----------|-------|---------|
| `maxwidth` | `620` | Maximum width for intro content |
| `termsAndConditionsKey` | `'terms-and-conditions'` | Key for terms link focus |
| `githubKey` | `'github'` | Key for GitHub link focus |
| `licenseKey` | `'license'` | Key for license link focus |
| `url` | Map of keys to URLs | URL mapping for links |

### Constants

The `Constants` class ([lib/core/model/constants.dart:4-16]()) provides URLs used in the intro page:

- `termsAndConditionsUrl`: `"https://hiddify.com/terms/"`
- `githubUrl`: `"https://github.com/hiddify/hiddify-next"`
- `licenseUrl`: `"https://github.com/hiddify/hiddify-next?tab=License-1-ov-file#readme"`

**Sources:** [lib/core/model/constants.dart:4-60]()

---

# Page: Profile Interface

# Profile Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/core/preferences/preferences_provider.dart](lib/core/preferences/preferences_provider.dart)
- [lib/core/router/bottom_sheets/bottom_sheets_notifier.dart](lib/core/router/bottom_sheets/bottom_sheets_notifier.dart)
- [lib/core/router/bottom_sheets/widgets/auto_apps_selection_modal.dart](lib/core/router/bottom_sheets/widgets/auto_apps_selection_modal.dart)
- [lib/core/router/dialog/dialog_notifier.dart](lib/core/router/dialog/dialog_notifier.dart)
- [lib/core/router/dialog/widgets/custom_alert_dialog.dart](lib/core/router/dialog/widgets/custom_alert_dialog.dart)
- [lib/features/common/custom_text_scroll.dart](lib/features/common/custom_text_scroll.dart)
- [lib/features/connection/model/connection_failure.dart](lib/features/connection/model/connection_failure.dart)
- [lib/features/profile/add/add_profile_modal.dart](lib/features/profile/add/add_profile_modal.dart)
- [lib/features/profile/add/model/free_profiles_model.dart](lib/features/profile/add/model/free_profiles_model.dart)
- [lib/features/profile/add/widgets/fix_btns.dart](lib/features/profile/add/widgets/fix_btns.dart)
- [lib/features/profile/add/widgets/free_btn.dart](lib/features/profile/add/widgets/free_btn.dart)
- [lib/features/profile/add/widgets/free_btns.dart](lib/features/profile/add/widgets/free_btns.dart)
- [lib/features/profile/add/widgets/loading.dart](lib/features/profile/add/widgets/loading.dart)
- [lib/features/profile/add/widgets/nav_bar.dart](lib/features/profile/add/widgets/nav_bar.dart)
- [lib/features/profile/details/json_editor.dart](lib/features/profile/details/json_editor.dart)
- [lib/features/profile/details/profile_details_notifier.dart](lib/features/profile/details/profile_details_notifier.dart)
- [lib/features/profile/details/profile_details_page.dart](lib/features/profile/details/profile_details_page.dart)
- [lib/features/profile/details/profile_details_state.dart](lib/features/profile/details/profile_details_state.dart)
- [lib/features/profile/model/profile_failure.dart](lib/features/profile/model/profile_failure.dart)
- [lib/features/profile/notifier/active_profile_notifier.dart](lib/features/profile/notifier/active_profile_notifier.dart)
- [lib/features/profile/notifier/profile_notifier.dart](lib/features/profile/notifier/profile_notifier.dart)
- [lib/features/profile/widget/profile_tile.dart](lib/features/profile/widget/profile_tile.dart)
- [lib/features/profile/widget/profile_tile_main.dart](lib/features/profile/widget/profile_tile_main.dart)

</details>



## Purpose and Scope

The Profile Interface encompasses all user-facing components for managing VPN/proxy profiles in the Hiddify application. This includes adding new profiles through various methods, displaying profile information with subscription details, editing profile configurations, and performing profile-related actions.

This page documents the UI components and their interactions for profile management. For the underlying data handling and business logic, see [Profile Management](#4.2). For the data models themselves, see the profile entity definitions referenced in [Data Persistence](#2.4).

## Overview

The profile interface is composed of three main UI subsystems:
- **Add Profile Modal**: Multi-method profile input interface
- **Profile Tiles**: Card-based profile display with subscription metrics
- **Profile Details Editor**: Comprehensive profile editing with JSON config support

Sources: [lib/features/profile/add/add_profile_modal.dart:1-250](), [lib/features/profile/widget/profile_tile.dart:1-597](), [lib/features/profile/details/profile_details_page.dart:1-324]()

## Profile Addition Interface

### Modal Architecture

The `AddProfileModal` widget provides a bottom sheet interface for adding profiles through multiple input methods. The modal dynamically switches between two pages: options view and manual entry.

```mermaid
graph TB
    AddProfileModal["AddProfileModal<br/>(Main Container)"]
    AddProfilePageNotifier["AddProfilePageNotifier<br/>(Page State)"]
    AddProfileOptions["AddProfileOptions<br/>(Options Page)"]
    AddProfileManual["AddProfileManual<br/>(Manual Entry Page)"]
    
    AddProfileModal -->|"state: AddProfilePages"| AddProfilePageNotifier
    AddProfilePageNotifier -->|"options"| AddProfileOptions
    AddProfilePageNotifier -->|"manual"| AddProfileManual
    
    FixBtns["FixBtns<br/>(QR, Clipboard, Manual)"]
    FreeBtns["FreeBtns<br/>(Free Profiles List)"]
    NavBar["NavBar<br/>(Free Toggle, Help)"]
    
    AddProfileOptions --> FixBtns
    AddProfileOptions --> FreeBtns
    AddProfileOptions --> NavBar
    
    AddProfileNotifier["AddProfileNotifier<br/>(Profile Processing)"]
    
    FixBtns -->|"addClipboard()"| AddProfileNotifier
    AddProfileManual -->|"addManual()"| AddProfileNotifier
    FreeBtns -->|"addManual()"| AddProfileNotifier
```

**Component Hierarchy**

Sources: [lib/features/profile/add/add_profile_modal.dart:15-89]()

### Add Profile Options Page

The `AddProfileOptions` widget presents fixed buttons for common input methods and an optional scrollable list of free profiles.

| Component | Description | Key Actions |
|-----------|-------------|-------------|
| `FixBtns` | Fixed row of input method buttons | QR scan, clipboard paste, manual entry |
| `FreeBtns` | Grid of free profile cards | Select and add curated profiles |
| `NavBar` | Bottom navigation with free toggle | Enable/disable free profiles, show help |

The layout uses `DraggableScrollableSheet` to provide adaptive sizing based on content, with different behavior on desktop vs mobile platforms.

```mermaid
graph LR
    subgraph "Input Methods"
        QR["QR Code Scanner<br/>dialogNotifier.showQrScanner()"]
        Clipboard["Clipboard<br/>Clipboard.getData()"]
        Manual["Manual Entry<br/>goManual()"]
    end
    
    subgraph "Processing"
        AddProfileNotifier["AddProfileNotifier"]
        LinkParser["LinkParser.parse()"]
        ProfileRepo["ProfileRepository"]
    end
    
    QR -->|"url string"| AddProfileNotifier
    Clipboard -->|"url string"| AddProfileNotifier
    Manual -->|"navigate to"| AddProfileManual
    
    AddProfileNotifier -->|"parse"| LinkParser
    LinkParser -->|"upsertRemote() or addLocal()"| ProfileRepo
```

**Fixed Buttons Implementation**

The `FixBtns` widget renders horizontally arranged buttons with calculated heights based on available width:

Sources: [lib/features/profile/add/widgets/fix_btns.dart:12-62](), [lib/features/profile/add/add_profile_modal.dart:51-88]()

### Manual Entry Form

`AddProfileManual` provides a form-based interface for entering profile details with validation:

| Field | Type | Validation |
|-------|------|------------|
| Name | Text input | Required, non-empty |
| URL | Text input | Must be valid URL format |
| Auto Update | Switch | Boolean toggle |
| Update Interval | Slider | 0-96 hours (0 = auto) |

The form uses `GlobalKey<FormState>` for validation and `TextEditingController` for input management. The slider displays formatted intervals: hours for values < 24, days + hours for values ≥ 24.

Sources: [lib/features/profile/add/add_profile_modal.dart:90-249]()

### Free Profiles System

The free profiles feature displays a curated list of profiles filtered by user region.

```mermaid
graph TD
    FreeProfilesNotifier["FreeProfilesNotifier<br/>HTTP fetch from GitHub"]
    FreeProfilesModel["FreeProfilesModel<br/>(JSON deserialization)"]
    FilteredProvider["freeProfilesFilteredByRegion<br/>(Region filter)"]
    FreeBtns["FreeBtns<br/>(Grid display)"]
    FreeBtn["FreeBtn<br/>(Individual card)"]
    ConsentDialog["FreeProfileConsentDialog<br/>(Terms acceptance)"]
    
    FreeProfilesNotifier -->|"List<FreeProfile>"| FreeProfilesModel
    FreeProfilesModel -->|"filter by region"| FilteredProvider
    FilteredProvider -->|"display grid"| FreeBtns
    FreeBtns -->|"render each"| FreeBtn
    FreeBtn -->|"on tap"| ConsentDialog
    ConsentDialog -->|"if accepted"| AddProfileNotifier["AddProfileNotifier.addManual()"]
```

**Data Structure**

Free profiles are defined by:
- `region`: List of applicable regions
- `title`: Localized strings (en, fa)
- `sublink`: Subscription URL
- `tags`: Localized tag lists
- `consent`: Localized consent text
- `neededFeatures`: Optional feature requirements (e.g., "warp_over_proxies", "fragment")

Sources: [lib/features/profile/add/widgets/free_btns.dart:12-87](), [lib/features/profile/add/model/free_profiles_model.dart:1-42](), [lib/features/profile/notifier/profile_notifier.dart:189-208]()

## Profile Display Components

### ProfileTile Widget

`ProfileTile` is the primary component for displaying profile information in lists and cards. It adapts its presentation based on context (main/active profile vs. list item).

```mermaid
graph TB
    ProfileTile["ProfileTile"]
    
    subgraph "Conditional Rendering"
        ShowAction{"showActionButton<br/>(RemoteProfile || !isMain)"}
        IsMain{"isMain"}
    end
    
    subgraph "Action Button"
        UpdateButton["Update Button<br/>(RemoteProfile && !showAll)"]
        MenuButton["Menu Button<br/>(showAll)"]
        ProfileActionsMenu["ProfileActionsMenu"]
    end
    
    subgraph "Content Display"
        ProfileName["Profile Name<br/>(titleMedium)"]
        SubInfo["SubscriptionInfo<br/>(if RemoteProfile)"]
        TrafficIndicator["RemainingTrafficIndicator<br/>(progress bar)"]
    end
    
    ProfileTile --> ShowAction
    ShowAction -->|"true"| ActionButton["ProfileActionButton"]
    ActionButton --> UpdateButton
    ActionButton --> MenuButton
    MenuButton --> ProfileActionsMenu
    
    ProfileTile --> IsMain
    IsMain -->|"true"| MainDisplay["Dropdown indicator"]
    IsMain -->|"false"| ListDisplay["Standard display"]
    
    ProfileTile --> ProfileName
    ProfileTile --> SubInfo
    SubInfo --> TrafficIndicator
```

**Visual States**

| State | Visual Indicator | Border |
|-------|------------------|--------|
| Active | Outline border | `theme.colorScheme.outline` |
| Inactive | Standard elevation | No outline |
| Loading | Disabled button | N/A |

The tile uses `IntrinsicHeight` and row-based layout with a fixed 48px width action button (when shown) and expanded content area.

Sources: [lib/features/profile/widget/profile_tile.dart:25-180]()

### Subscription Information Display

`ProfileSubscriptionInfo` renders traffic usage and expiration data from `SubscriptionInfo`:

**Data Fields**
- `upload`: Uploaded bytes
- `download`: Downloaded bytes
- `total`: Total allocated bytes
- `consumption`: upload + download
- `expire`: Expiration date
- `ratio`: consumption / total

**Display Components**
1. **RemainingTrafficIndicator**: Linear progress bar showing `ratio` (0.0-1.0)
2. **Traffic Text**: Shows "X GiB / Y GiB" or "∞ GiB" for unlimited plans (>10TB)
3. **Duration Text**: Shows remaining days or "∞" for long-term subscriptions (>365 days)

```mermaid
graph LR
    SubInfo["SubscriptionInfo"]
    
    subgraph "Rendering"
        Ratio["ratio >= 1<br/>(No traffic)"]
        Expired["isExpired<br/>(Past expire date)"]
        Remaining["remaining.inDays<br/>(Time left)"]
        Total["total > 10TB<br/>(Infinite)"]
    end
    
    SubInfo --> Ratio
    SubInfo --> Expired
    SubInfo --> Remaining
    SubInfo --> Total
    
    Ratio -->|"true"| ErrorColor["theme.colorScheme.error"]
    Expired -->|"true"| ErrorColor
    Remaining -->|"> 365"| Infinity["Display ∞"]
    Total -->|"true"| Infinity
```

Sources: [lib/features/profile/widget/profile_tile.dart:317-371](), [lib/features/profile/widget/profile_tile.dart:558-596]()

### Profile Actions Menu

The `ProfileActionsMenu` provides context-based actions using `AdaptiveMenu`:

| Action | Condition | Function |
|--------|-----------|----------|
| Update | `RemoteProfileEntity` | `updateProfileNotifier.updateProfile()` |
| Share → URL to Clipboard | `RemoteProfileEntity` | `LinkParser.generateSubShareLink()` |
| Share → QR Code | `RemoteProfileEntity` | `dialogNotifier.showQrCode()` |
| Share → JSON | All profiles | `exportConfigToClipboard()` |
| Edit | All profiles | Navigate to `profileDetails` route |
| Delete | All profiles | Confirmation dialog + `deleteProfile()` |

The menu uses `AdaptiveMenuItem` to render platform-appropriate UI (popup menu on mobile, context menu on desktop).

Sources: [lib/features/profile/widget/profile_tile.dart:229-314]()

## Profile Details Editor

### Page Structure

`ProfileDetailsPage` combines form-based metadata editing with a JSON configuration editor:

```mermaid
graph TB
    ProfileDetailsPage["ProfileDetailsPage"]
    ProfileDetailsNotifier["ProfileDetailsNotifier<br/>(State Management)"]
    
    subgraph "Form Section"
        NameField["CustomTextFormField<br/>(Profile Name)"]
        URLDisplay["SelectableText<br/>(URL - read-only)"]
        AutoUpdate["SwitchListTile<br/>(Disable Auto Update)"]
        IntervalSlider["Slider<br/>(Update Interval 0-96h)"]
        LastUpdate["ListTile<br/>(Last Update Timestamp)"]
        SubInfoDisplay["Subscription Info Display"]
    end
    
    subgraph "Config Editor"
        JsonEditor["JsonEditor<br/>(Tree + Text modes)"]
        TextEditor["TextFormField<br/>(Non-JSON content)"]
    end
    
    ProfileDetailsPage --> ProfileDetailsNotifier
    ProfileDetailsNotifier --> FormSection
    ProfileDetailsNotifier --> ConfigEditor
    
    FormSection --> NameField
    FormSection --> URLDisplay
    FormSection --> AutoUpdate
    FormSection --> IntervalSlider
    FormSection --> LastUpdate
    FormSection --> SubInfoDisplay
    
    ConfigEditor -->|"isJson()"| JsonEditor
    ConfigEditor -->|"!isJson()"| TextEditor
```

**State Management**

`ProfileDetailsNotifier` manages:
- `loadingState`: Async operations status
- `profile`: Current profile entity with user overrides
- `configContent`: Filtered JSON config (outbounds + endpoints only)
- `isDetailsChanged`: Dirty flag for save button

Sources: [lib/features/profile/details/profile_details_page.dart:19-324](), [lib/features/profile/details/profile_details_notifier.dart:18-124]()

### JSON Configuration Editor

The JSON editor (from `json_editor.dart`) provides dual editing modes:

**Tree Editor Features**
- Expandable/collapsible object hierarchy
- Inline value editing
- Add/delete nodes via context menu
- Search functionality with navigation
- Protocol templates (`protocolSchemaValues`)
- Example schemas (`exampleSchemaValues`)

**Predefined Values**

The editor includes dropdown options for common fields:
- `type`: vless, vmess, trojan, shadowsocks, wireguard, etc.
- `flow`: "", "xtls-rprx-vision"
- `method`: Various encryption methods
- `transport.type`: http, ws, grpc, quic, httpupgrade
- `tls.utls.fingerprint`: chrome, firefox, safari, etc.

**Data Processing**

When loading, the notifier:
1. Generates full config via `profileRepository.generateConfig()`
2. Filters to `outbounds` and `endpoints` arrays only
3. Removes system outbounds (selector, urltest, dns, block)
4. Excludes special tags (direct, bypass, direct-fragment)

Sources: [lib/features/profile/details/json_editor.dart:1-997](), [lib/features/profile/details/profile_details_notifier.dart:32-71]()

### Save Workflow

```mermaid
sequenceDiagram
    participant User
    participant Page as ProfileDetailsPage
    participant Notifier as ProfileDetailsNotifier
    participant Repo as ProfileRepository
    participant Toast as InAppNotification
    
    User->>Page: Click Save Button
    Page->>Page: formKey.validate()
    Page->>Notifier: save()
    Notifier->>Notifier: doAsync() - set loading
    Notifier->>Repo: offlineUpdate(profile, configContent)
    
    alt Success
        Repo-->>Notifier: Right(unit)
        Notifier->>Toast: showSuccessToast()
        Notifier-->>Page: return true
        Page->>Page: context.pop()
    else Failure
        Repo-->>Notifier: Left(ProfileFailure)
        Notifier->>Dialog: showCustomAlertFromErr()
        Notifier-->>Page: return false
    end
```

The save operation uses `offlineUpdate()` which validates and persists both user overrides and modified configuration content without fetching from the remote URL.

Sources: [lib/features/profile/details/profile_details_notifier.dart:97-123]()

## User Interaction Flows

### Adding a Profile via Clipboard

```mermaid
sequenceDiagram
    participant User
    participant FixBtn as FixBtns
    participant Notifier as AddProfileNotifier
    participant Parser as LinkParser
    participant Repo as ProfileRepository
    participant Modal as AddProfileModal
    
    User->>FixBtn: Tap Clipboard Button
    FixBtn->>System: Clipboard.getData()
    System-->>FixBtn: text content
    FixBtn->>Notifier: addClipboard(text)
    Notifier->>Parser: LinkParser.parse(text)
    
    alt Valid URL
        Parser-->>Notifier: ProfileLink(url, name)
        Notifier->>Repo: upsertRemote(url, userOverride)
        Repo-->>Notifier: TaskEither<Failure, Unit>
        Notifier->>Modal: Listen: AsyncData
        Modal->>Modal: context.pop()
        Notifier->>Toast: showSuccessToast()
    else Invalid/Local Content
        Parser-->>Notifier: null
        Notifier->>Notifier: safeDecodeBase64()
        Notifier->>Repo: addLocal(content)
    else Error
        Repo-->>Notifier: Left(ProfileFailure)
        Notifier->>Dialog: showCustomAlertFromErr()
    end
```

Sources: [lib/features/profile/notifier/profile_notifier.dart:63-94](), [lib/features/profile/add/widgets/fix_btns.dart:38-47]()

### Selecting Active Profile

When a user taps a profile tile in the profiles overview:

1. `ProfileTile.onTap` invokes `selectActiveMutation.setFuture()`
2. `ProfilesNotifierProvider.selectActiveProfile()` is called
3. Profile is marked active in database
4. Navigation returns to home screen or pops modal
5. Active profile stream updates via `ActiveProfileNotifier`
6. Home screen reflects new active profile

Sources: [lib/features/profile/widget/profile_tile.dart:104-114]()

## Integration Points

The profile interface integrates with:

| System | Purpose | Key Provider |
|--------|---------|--------------|
| Profile Repository | CRUD operations | `profileRepositoryProvider` |
| Dialog System | Confirmations, QR scanner | `dialogNotifierProvider` |
| Bottom Sheets | Modal presentation | `bottomSheetsNotifierProvider` |
| Router | Navigation to details | `context.goNamed('profileDetails')` |
| Translations | I18n strings | `translationsProvider` |
| Haptics | Touch feedback | `hapticServiceProvider` |

Sources: [lib/features/profile/notifier/profile_notifier.dart:1-209](), [lib/core/router/dialog/dialog_notifier.dart:1-244](), [lib/core/router/bottom_sheets/bottom_sheets_notifier.dart:1-53]()

## Constants and Configuration

Profile UI constants are defined across the codebase:

| Constant | Value | Location | Usage |
|----------|-------|----------|-------|
| `ProfileTileConst.cardBorderRadius` | N/A | Constants | Card corner radius |
| `AddProfileModalConst.fixBtnsGap` | N/A | Constants | Spacing between buttons |
| `AddProfileModalConst.navBarHeight` | N/A | Constants | Bottom nav height |
| `BottomSheetConst.maxWidth` | N/A | Constants | Modal max width |
| `_newKey` | "new_key_added" | json_editor.dart | Default key for new JSON properties |

Sources: [lib/core/model/constants.dart]() (referenced throughout), [lib/features/profile/details/json_editor.dart:21]()

---

# Page: Settings and Configuration UI

# Settings and Configuration UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/core/preferences/preferences_migration.dart](lib/core/preferences/preferences_migration.dart)
- [lib/core/router/bottom_sheets/widgets/quick_settings_modal.dart](lib/core/router/bottom_sheets/widgets/quick_settings_modal.dart)
- [lib/features/app/widget/app.dart](lib/features/app/widget/app.dart)
- [lib/features/settings/data/config_option_repository.dart](lib/features/settings/data/config_option_repository.dart)
- [lib/features/settings/overview/sections/dns_options_page.dart](lib/features/settings/overview/sections/dns_options_page.dart)
- [lib/features/settings/overview/sections/general_page.dart](lib/features/settings/overview/sections/general_page.dart)
- [lib/features/settings/overview/sections/inbound_options_page.dart](lib/features/settings/overview/sections/inbound_options_page.dart)
- [lib/features/settings/overview/sections/route_options_page.dart](lib/features/settings/overview/sections/route_options_page.dart)
- [lib/features/settings/overview/sections/tls_tricks_page.dart](lib/features/settings/overview/sections/tls_tricks_page.dart)
- [lib/features/settings/overview/sections/warp_options_page.dart](lib/features/settings/overview/sections/warp_options_page.dart)
- [lib/features/settings/overview/settings_page.dart](lib/features/settings/overview/settings_page.dart)
- [lib/features/settings/widget/preference_tile.dart](lib/features/settings/widget/preference_tile.dart)
- [lib/singbox/model/singbox_config_enum.dart](lib/singbox/model/singbox_config_enum.dart)
- [lib/singbox/model/singbox_config_option.dart](lib/singbox/model/singbox_config_option.dart)

</details>



## Purpose and Scope

This document describes the Settings and Configuration UI system in Hiddify, which provides users with an interface to customize application behavior, network settings, and proxy configurations. The settings UI allows users to configure service modes, DNS resolution, routing rules, TLS tricks, WARP integration, and general application preferences. For information about how these settings are used by the connection system, see [Connection Management](#4.3). For details on how configuration is persisted to storage, see [Data Persistence](#2.4).

---

## Architecture Overview

The settings system follows a layered architecture where UI components interact with `PreferencesNotifier` instances that manage individual configuration values. These preferences are stored in `SharedPreferences` and aggregated into a `SingboxConfigOption` object that is consumed by the core service.

### Settings System Architecture

```mermaid
graph TB
    subgraph "UI Layer"
        SettingsPage["SettingsPage"]
        GeneralPage["GeneralPage"]
        InboundPage["InboundOptionsPage"]
        DnsPage["DnsOptionsPage"]
        RoutePage["RouteOptionsPage"]
        TlsTricksPage["TlsTricksPage"]
        WarpPage["WarpOptionsPage"]
        QuickSettings["QuickSettingsModal"]
    end
    
    subgraph "Widget Components"
        ValuePref["ValuePreferenceWidget<T>"]
        ChoicePref["ChoicePreferenceWidget<T>"]
        DialogNotifier["DialogNotifier"]
    end
    
    subgraph "State Management"
        ConfigOptions["ConfigOptions<br/>(static preferences)"]
        PrefNotifier["PreferencesNotifier<T, P>"]
        ConfigRepo["ConfigOptionRepository"]
        ConfigNotifier["ConfigOptionNotifier"]
    end
    
    subgraph "Data Models"
        SingboxOption["SingboxConfigOption"]
        ServiceMode["ServiceMode"]
        IPv6Mode["IPv6Mode"]
        WarpOption["SingboxWarpOption"]
        TlsTricks["SingboxTlsTricks"]
    end
    
    subgraph "Storage"
        SharedPrefs["SharedPreferences"]
    end
    
    SettingsPage --> GeneralPage
    SettingsPage --> InboundPage
    SettingsPage --> DnsPage
    SettingsPage --> RoutePage
    SettingsPage --> TlsTricksPage
    SettingsPage --> WarpPage
    
    GeneralPage --> ValuePref
    InboundPage --> ChoicePref
    DnsPage --> ValuePref
    QuickSettings --> ConfigOptions
    
    ValuePref --> DialogNotifier
    ChoicePref --> DialogNotifier
    ValuePref --> PrefNotifier
    ChoicePref --> PrefNotifier
    
    PrefNotifier --> ConfigOptions
    ConfigOptions --> ConfigRepo
    ConfigNotifier --> ConfigRepo
    
    ConfigRepo --> SingboxOption
    SingboxOption --> ServiceMode
    SingboxOption --> IPv6Mode
    SingboxOption --> WarpOption
    SingboxOption --> TlsTricks
    
    PrefNotifier --> SharedPrefs
    ConfigRepo --> SharedPrefs
```

**Sources:** [lib/features/settings/overview/settings_page.dart](), [lib/features/settings/data/config_option_repository.dart](), [lib/features/settings/widget/preference_tile.dart]()

---

## Configuration Storage and Management

### PreferencesNotifier System

Configuration values are managed through `PreferencesNotifier` instances defined in `ConfigOptions`. Each notifier handles a single configuration value with type conversion, validation, and default value management.

```mermaid
graph TB
    subgraph "PreferencesNotifier Lifecycle"
        Create["PreferencesNotifier.create<T, P>()"]
        Load["Load from SharedPreferences"]
        Validate["Validate value"]
        MapFrom["mapFrom: P → T"]
        Expose["Expose StateNotifierProvider"]
        Update["update(T value)"]
        MapTo["mapTo: T → P"]
        Persist["Persist to SharedPreferences"]
        Reset["reset()"]
        DefaultFn["defaultValueFunction"]
    end
    
    Create --> Load
    Load --> MapFrom
    MapFrom --> Validate
    Validate --> Expose
    Expose --> Update
    Update --> Validate
    Validate --> MapTo
    MapTo --> Persist
    Reset --> DefaultFn
    DefaultFn --> Persist
```

Key `PreferencesNotifier` parameters:
- **key**: SharedPreferences storage key
- **defaultValue**: Static default or computed via `defaultValueFunction`
- **mapFrom**: Converts persisted type `P` to app type `T`
- **mapTo**: Converts app type `T` to persisted type `P`
- **validator**: Validates input before accepting changes
- **possibleValues**: Optional list of valid choices

**Sources:** [lib/features/settings/data/config_option_repository.dart:18-349](), [lib/core/utils/preferences_utils.dart]()

### ConfigOptions Registry

The `ConfigOptions` class defines all available configuration options as static `PreferencesNotifier` instances. This centralized registry ensures consistent access patterns across the application.

| Configuration Category | Notable Preferences | Storage Keys |
|----------------------|-------------------|--------------|
| **Service Mode** | `serviceMode` | `"service-mode"` |
| **Region** | `region`, `blockAds` | `"region"`, `"block-ads"` |
| **DNS** | `remoteDnsAddress`, `directDnsAddress`, `remoteDnsDomainStrategy`, `directDnsDomainStrategy` | `"remote-dns-address"`, `"direct-dns-address"`, etc. |
| **Ports** | `mixedPort`, `tproxyPort`, `redirectPort`, `directPort` | `"mixed-port"`, `"tproxy-port"`, etc. |
| **TLS Tricks** | `enableTlsFragment`, `tlsFragmentSize`, `tlsFragmentSleep`, `enableTlsPadding` | `"enable-tls-fragment"`, etc. |
| **Mux** | `enableMux`, `muxProtocol`, `muxMaxStreams` | `"enable-mux"`, `"mux-protocol"`, etc. |
| **WARP** | `enableWarp`, `warpDetourMode`, `warpLicenseKey`, `warpCleanIp` | `"enable-warp"`, `"warp-detour-mode"`, etc. |

**Sources:** [lib/features/settings/data/config_option_repository.dart:18-349]()

### SingboxConfigOption Aggregation

The `singboxConfigOptions` provider aggregates all preferences into a `SingboxConfigOption` object that is consumed by the core service.

```mermaid
graph LR
    subgraph "Individual Preferences"
        ServiceModeP["ConfigOptions.serviceMode"]
        RegionP["ConfigOptions.region"]
        DnsP["ConfigOptions.remoteDnsAddress"]
        PortP["ConfigOptions.mixedPort"]
        TlsP["ConfigOptions.enableTlsFragment"]
        WarpP["ConfigOptions.enableWarp"]
    end
    
    subgraph "Aggregation Provider"
        SingboxProv["singboxConfigOptions<br/>Provider"]
    end
    
    subgraph "Nested Options"
        MuxOpt["SingboxMuxOption"]
        TlsOpt["SingboxTlsTricks"]
        WarpOpt["SingboxWarpOption"]
        Warp2Opt["SingboxWarpOption (warp2)"]
    end
    
    subgraph "Final Model"
        SingboxCfg["SingboxConfigOption"]
    end
    
    ServiceModeP --> SingboxProv
    RegionP --> SingboxProv
    DnsP --> SingboxProv
    PortP --> SingboxProv
    TlsP --> SingboxProv
    WarpP --> SingboxProv
    
    SingboxProv --> MuxOpt
    SingboxProv --> TlsOpt
    SingboxProv --> WarpOpt
    SingboxProv --> Warp2Opt
    
    MuxOpt --> SingboxCfg
    TlsOpt --> SingboxCfg
    WarpOpt --> SingboxCfg
    Warp2Opt --> SingboxCfg
```

**Sources:** [lib/features/settings/data/config_option_repository.dart:351-479](), [lib/singbox/model/singbox_config_option.dart:14-64]()

---

## Settings Page Structure

### Main Settings Navigation

The `SettingsPage` provides navigation to subsections and includes import/export functionality via a menu.

```mermaid
graph TB
    SettingsPage["SettingsPage<br/>/settings"]
    
    General["General<br/>/general"]
    Routing["Routing<br/>/routeOptions"]
    DNS["DNS<br/>/dnsOptions"]
    Inbound["Inbound<br/>/inboundOptions"]
    TlsTricks["TLS Tricks<br/>/tlsTricks"]
    Warp["WARP<br/>/warpOptions"]
    
    Menu["Menu Actions"]
    Import["Import from Clipboard/File"]
    Export["Export to Clipboard/File"]
    Reset["Reset to Defaults"]
    
    SettingsPage --> General
    SettingsPage --> Routing
    SettingsPage --> DNS
    SettingsPage --> Inbound
    SettingsPage --> TlsTricks
    SettingsPage --> Warp
    
    SettingsPage --> Menu
    Menu --> Import
    Menu --> Export
    Menu --> Reset
```

Each section is rendered as a `SettingsSection` widget which navigates to the corresponding subsection page.

**Sources:** [lib/features/settings/overview/settings_page.dart:25-219]()

### Menu Actions

The settings page includes a `MenuAnchor` with import/export options:

- **Import from Clipboard**: Reads JSON from clipboard via `ConfigOptionNotifier.importFromClipboard()`
- **Import from File**: Picks JSON file via `ConfigOptionNotifier.importFromJsonFile()`
- **Export to Clipboard (Anonymous)**: Exports excluding private keys
- **Export to File (Anonymous)**: Same as above but to file
- **Export All to Clipboard**: Includes all preferences including WARP credentials
- **Reset**: Restores all settings to defaults

**Sources:** [lib/features/settings/overview/settings_page.dart:61-137]()

---

## Configuration Sections

### General Settings

The `GeneralPage` provides application-level settings:

| Setting | Type | Default | Description |
|---------|------|---------|-------------|
| **Locale** | Choice | System | Language selection |
| **Theme Mode** | Choice | System | Light/Dark/System theme |
| **Enable Analytics** | Switch | User choice | Sentry error reporting |
| **Auto IP Check** | Switch | false | Automatic IP geolocation check |
| **Dynamic Notification** | Switch | false | Show speed in notification (Android) |
| **Haptic Feedback** | Switch | true | Vibration on actions (Android) |
| **Auto Start** | Switch | false | Start on system boot (Desktop) |
| **Silent Start** | Switch | false | Start minimized (Desktop) |
| **Memory Limit** | Switch | true | Enable memory usage limits |
| **Debug Mode** | Switch | false | Enable verbose logging |
| **Log Level** | Choice | warn | Logging verbosity |
| **Connection Test URL** | Value | `http://captive.apple.com/...` | URL for connectivity checks |
| **URL Test Interval** | Slider | 10 min | Proxy delay test frequency |
| **Clash API Port** | Value | 16756 | Internal API port |
| **Use Xray Core** | Switch | false | Prefer Xray over sing-box when possible |

**Sources:** [lib/features/settings/overview/sections/general_page.dart:16-140]()

### Inbound Settings

The `InboundOptionsPage` configures how traffic enters the proxy service:

```mermaid
graph TB
    subgraph "Service Mode Options"
        Proxy["proxy<br/>(SOCKS/HTTP only)"]
        SystemProxy["system-proxy<br/>(Set as system proxy)"]
        Tun["vpn<br/>(TUN device)"]
        TunService["vpn-service<br/>(TUN + Android VPNService)"]
    end
    
    subgraph "TUN Implementation"
        Mixed["mixed"]
        System["system"]
        Gvisor["gvisor"]
    end
    
    subgraph "Port Configuration"
        MixedPort["mixedPort: 12334"]
        TproxyPort["tproxyPort: 12335<br/>(Linux only)"]
        RedirectPort["redirectPort: 12336<br/>(Linux/macOS)"]
        DirectPort["directPort: 12337"]
    end
    
    ServiceMode["serviceMode"] --> Proxy
    ServiceMode --> SystemProxy
    ServiceMode --> Tun
    ServiceMode --> TunService
    
    TunImpl["tunImplementation"] --> Mixed
    TunImpl --> System
    TunImpl --> Gvisor
```

**Key Settings:**
- **Service Mode**: Determines how traffic is intercepted (proxy, system proxy, VPN)
- **Strict Route**: Forces all traffic through tunnel when enabled
- **TUN Implementation**: Backend for TUN device (mixed, system, gvisor)
- **Port Configuration**: Listening ports for different protocols
- **Allow Connection from LAN**: Enables LAN sharing with QR code generation

**Sources:** [lib/features/settings/overview/sections/inbound_options_page.dart:11-102](), [lib/singbox/model/singbox_config_enum.dart:7-50]()

### DNS Settings

The `DnsOptionsPage` configures DNS resolution strategies:

```mermaid
graph TB
    subgraph "Remote DNS (Proxied)"
        RemoteAddr["remoteDnsAddress<br/>tcp://8.8.8.8"]
        RemoteStrat["remoteDnsDomainStrategy<br/>auto"]
    end
    
    subgraph "Direct DNS (Bypass)"
        DirectAddr["directDnsAddress<br/>udp://1.1.1.1"]
        DirectStrat["directDnsDomainStrategy<br/>auto"]
    end
    
    subgraph "Domain Strategies"
        Auto["auto (empty string)"]
        PreferV6["prefer_ipv6"]
        PreferV4["prefer_ipv4"]
        V4Only["ipv4_only"]
        V6Only["ipv6_only"]
    end
    
    subgraph "Additional Features"
        FakeDns["enableFakeDns"]
        IndepCache["independentDnsCache"]
    end
```

**Remote DNS**: Used for queries that should go through the proxy. Common choices include TCP/HTTPS DNS servers like Cloudflare or Google.

**Direct DNS**: Used for queries that bypass the proxy (e.g., local domains). Defaults to region-specific servers (223.5.5.5 for China, 1.1.1.1 elsewhere).

**Domain Strategy**: Controls IPv4/IPv6 resolution preference.

**Sources:** [lib/features/settings/overview/sections/dns_options_page.dart:8-61](), [lib/features/settings/data/config_option_repository.dart:50-97]()

### Routing Settings

The `RouteOptionsPage` configures traffic routing behavior:

| Setting | Default | Description |
|---------|---------|-------------|
| **Per-App Proxy** | Off | Enable split tunneling (Android only) |
| **Region** | Other | Geographic region for optimized routing |
| **Block Ads** | false | Enable ad-blocking rules |
| **Bypass LAN** | false | Exclude local network traffic |
| **Resolve Destination** | false | Resolve destination IPs before routing |
| **IPv6 Mode** | Disable | IPv6 routing strategy (disable/enable/prefer/only) |

**Per-App Proxy Integration**: When enabled, navigates to the per-app proxy configuration screen where users can select which apps should use the proxy.

**Region Selection**: Affects default DNS servers and can trigger automatic app selection in per-app proxy mode.

**Sources:** [lib/features/settings/overview/sections/route_options_page.dart:15-100]()

### TLS Tricks

The `TlsTricksPage` provides advanced TLS manipulation options to bypass DPI (Deep Packet Inspection):

```mermaid
graph TB
    subgraph "TLS Fragment"
        FragEnable["enableTlsFragment"]
        FragSize["tlsFragmentSize<br/>OptionalRange(10-30)"]
        FragSleep["tlsFragmentSleep<br/>OptionalRange(2-8)"]
    end
    
    subgraph "TLS Padding"
        PadEnable["enableTlsPadding"]
        PadSize["tlsPaddingSize<br/>OptionalRange(1-1500)"]
    end
    
    subgraph "Other Tricks"
        MixedSni["enableTlsMixedSniCase"]
    end
    
    FragEnable --> FragSize
    FragEnable --> FragSleep
    PadEnable --> PadSize
```

**TLS Fragmentation**: Splits TLS ClientHello packets into smaller fragments to evade SNI-based blocking. The size and sleep values are randomized within the specified range.

**TLS Padding**: Adds random padding to TLS packets to alter their size patterns.

**Mixed SNI Case**: Randomizes the case of letters in the SNI field.

**Sources:** [lib/features/settings/overview/sections/tls_tricks_page.dart:8-70](), [lib/features/settings/data/config_option_repository.dart:174-199]()

### WARP Configuration

The `WarpOptionsPage` configures Cloudflare WARP integration:

```mermaid
graph TB
    subgraph "WARP Settings"
        Enable["enableWarp"]
        GenConfig["Generate Config Button"]
        DetourMode["warpDetourMode"]
        License["warpLicenseKey"]
        CleanIp["warpCleanIp"]
        Port["warpPort"]
    end
    
    subgraph "Detour Modes"
        ProxyOver["proxyOverWarp<br/>(Proxy → WARP)"]
        WarpOver["warpOverProxy<br/>(WARP → Proxy)"]
    end
    
    subgraph "Noise Configuration"
        NoiseCount["warpNoise<br/>OptionalRange(1-3)"]
        NoiseMode["warpNoiseMode<br/>m4"]
        NoiseSize["warpNoiseSize<br/>OptionalRange(10-30)"]
        NoiseDelay["warpNoiseDelay<br/>OptionalRange(10-30)"]
    end
    
    Enable --> GenConfig
    DetourMode --> ProxyOver
    DetourMode --> WarpOver
```

**WARP Generation**: The `WarpOptionNotifier.genWarps()` method generates WARP and WARP2 configurations by registering with Cloudflare's API.

**Detour Mode**:
- **Proxy Over WARP**: Traffic flows through proxy servers first, then through WARP
- **WARP Over Proxy**: Traffic goes through WARP first, then proxy servers

**Noise Parameters**: Add randomization to WARP traffic patterns to bypass detection.

**Sources:** [lib/features/settings/overview/sections/warp_options_page.dart:11-128](), [lib/features/settings/data/config_option_repository.dart:218-266]()

---

## Preference Widgets

### ValuePreferenceWidget

Generic widget for editing text/numeric configuration values:

```mermaid
graph TB
    ValueWidget["ValuePreferenceWidget<T>"]
    
    Props["Properties"]
    Value["value: T"]
    Prefs["preferences: PreferencesNotifier<T, P>"]
    PresentValue["presentValue?: T → String"]
    FormatInput["formatInputValue?: T → String"]
    ValidateInput["validateInput?: String → bool"]
    InputToValue["inputToValue?: String → T?"]
    
    Behavior["Behavior"]
    Tap["onTap()"]
    ShowDialog["DialogNotifier.showSettingInput()"]
    Validate["Validate input"]
    Update["preferences.update(T)"]
    
    ValueWidget --> Props
    Props --> Value
    Props --> Prefs
    Props --> PresentValue
    Props --> FormatInput
    Props --> ValidateInput
    Props --> InputToValue
    
    ValueWidget --> Behavior
    Behavior --> Tap
    Tap --> ShowDialog
    ShowDialog --> Validate
    Validate --> Update
```

**Example Usage:**
```dart
ValuePreferenceWidget(
  value: ref.watch(ConfigOptions.mixedPort),
  preferences: ref.watch(ConfigOptions.mixedPort.notifier),
  title: t.pages.settings.inbound.mixedPort,
  icon: Icons.device_hub_rounded,
  inputToValue: int.tryParse,
  digitsOnly: true,
  validateInput: isPort,
)
```

**Sources:** [lib/features/settings/widget/preference_tile.dart:8-64]()

### ChoicePreferenceWidget

Widget for selecting from a predefined list of choices:

```mermaid
graph TB
    ChoiceWidget["ChoicePreferenceWidget<T>"]
    
    Props["Properties"]
    Selected["selected: T"]
    Prefs["preferences: PreferencesNotifier<T, P>"]
    Choices["choices: List<T>"]
    PresentChoice["presentChoice: T → String"]
    OnChanged["onChanged?: ValueChanged<T>"]
    
    Behavior["Behavior"]
    Tap["onTap()"]
    ShowPicker["DialogNotifier.showSettingPicker()"]
    UpdatePref["preferences.update(T)"]
    CallOnChanged["onChanged?.call(T)"]
    
    ChoiceWidget --> Props
    Props --> Selected
    Props --> Prefs
    Props --> Choices
    Props --> PresentChoice
    Props --> OnChanged
    
    ChoiceWidget --> Behavior
    Behavior --> Tap
    Tap --> ShowPicker
    ShowPicker --> UpdatePref
    UpdatePref --> CallOnChanged
```

**Example Usage:**
```dart
ChoicePreferenceWidget(
  selected: ref.watch(ConfigOptions.serviceMode),
  preferences: ref.watch(ConfigOptions.serviceMode.notifier),
  choices: ServiceMode.choices,
  title: t.pages.settings.inbound.serviceMode,
  icon: Icons.tune_rounded,
  presentChoice: (value) => value.present(t),
)
```

**Sources:** [lib/features/settings/widget/preference_tile.dart:66-113]()

---

## Import/Export System

### Configuration Export

The `ConfigOptionNotifier` provides export functionality:

```mermaid
graph TB
    ExportTrigger["User Action"]
    
    ExportClipAnon["exportJsonClipboard()<br/>excludePrivate: true"]
    ExportFileAnon["exportJsonFile()<br/>excludePrivate: true"]
    ExportClipAll["exportJsonClipboard()<br/>excludePrivate: false"]
    ExportFileAll["exportJsonFile()<br/>excludePrivate: false"]
    
    GatherPrefs["Gather all preferences from<br/>ConfigOptions.preferences"]
    FilterPrivate["Filter out keys in<br/>ConfigOptions.privatePreferencesKeys"]
    ToJson["Convert to JSON Map"]
    Output["Output to Clipboard/File"]
    
    ExportTrigger --> ExportClipAnon
    ExportTrigger --> ExportFileAnon
    ExportTrigger --> ExportClipAll
    ExportTrigger --> ExportFileAll
    
    ExportClipAnon --> GatherPrefs
    ExportFileAnon --> GatherPrefs
    ExportClipAll --> GatherPrefs
    ExportFileAll --> GatherPrefs
    
    GatherPrefs --> FilterPrivate
    FilterPrivate --> ToJson
    ToJson --> Output
```

**Private Keys Excluded** (when `excludePrivate: true`):
- `warp.license-key`
- `warp.access-token`
- `warp.account-id`
- `warp.wireguard-config`
- `warp2.license-key`, `warp2.access-token`, `warp2.account-id`, `warp2.wireguard-config`

**Sources:** [lib/features/settings/data/config_option_repository.dart:280-290](), [lib/features/settings/notifier/config_option/config_option_notifier.dart]()

### Configuration Import

Import process:

1. Read JSON from clipboard or file
2. Parse JSON map
3. Iterate through keys in `ConfigOptions.preferences`
4. For each matching key, call `preferences.update()` with the value from JSON
5. Show confirmation dialog before applying

**Sources:** [lib/features/settings/overview/settings_page.dart:66-92]()

---

## Quick Settings

The `QuickSettingsModal` provides rapid access to frequently changed settings from a bottom sheet:

```mermaid
graph TB
    HomeScreen["Home Screen"]
    BottomSheet["QuickSettingsModal<br/>Bottom Sheet"]
    
    ServiceSeg["SegmentedButton<br/>ServiceMode.choices"]
    WarpToggle["WARP Toggle<br/>with long-press → WarpOptionsPage"]
    
    HomeScreen --> BottomSheet
    BottomSheet --> ServiceSeg
    BottomSheet --> WarpToggle
    
    ServiceSeg --> Proxy["proxy"]
    ServiceSeg --> SysProxy["system-proxy"]
    ServiceSeg --> Tun["vpn"]
    ServiceSeg --> TunSvc["vpn-service"]
```

**Features:**
- **Service Mode Selector**: `SegmentedButton` with short names via `ServiceMode.presentShort()`
- **WARP Toggle**: Switch with long-press navigation to full WARP settings
- **Inline Detour Mode**: Shows `warpDetourMode.presentExplain()` as title

**Sources:** [lib/core/router/bottom_sheets/widgets/quick_settings_modal.dart:10-80]()

---

## Configuration Flow to Core Service

### End-to-End Configuration Path

```mermaid
graph TB
    subgraph "1. User Interaction"
        UI["Settings UI"]
        PrefWidget["ValuePreferenceWidget<br/>or ChoicePreferenceWidget"]
    end
    
    subgraph "2. State Update"
        PrefNotifier["PreferencesNotifier.update()"]
        SharedPrefs["SharedPreferences.setString/setInt()"]
    end
    
    subgraph "3. Aggregation"
        SingboxProv["singboxConfigOptions Provider"]
        SingboxCfg["SingboxConfigOption"]
    end
    
    subgraph "4. Repository Layer"
        ConfigRepo["ConfigOptionRepository"]
        ProfileOverride["applyProfileOverride()"]
        FinalCfg["Final SingboxConfigOption"]
    end
    
    subgraph "5. Core Service"
        HiddifyCore["HiddifyCoreService"]
        CoreInterface["CoreInterface"]
        BoxService["Native Core<br/>(sing-box/xray)"]
    end
    
    UI --> PrefWidget
    PrefWidget --> PrefNotifier
    PrefNotifier --> SharedPrefs
    
    SharedPrefs -.Reactive Watch.-> SingboxProv
    SingboxProv --> SingboxCfg
    
    SingboxCfg --> ConfigRepo
    ConfigRepo --> ProfileOverride
    ProfileOverride --> FinalCfg
    
    FinalCfg --> HiddifyCore
    HiddifyCore --> CoreInterface
    CoreInterface --> BoxService
```

**Key Points:**

1. **Reactive Updates**: When a `PreferencesNotifier` updates, all watching providers (including `singboxConfigOptions`) rebuild automatically
2. **Profile Override**: The `ProfileOverride` system allows per-profile configuration overrides to be merged with global settings
3. **Service Restart**: Configuration changes typically require stopping and restarting the core service to take effect

**Sources:** [lib/features/settings/data/config_option_repository.dart:351-498](), [lib/singbox/model/singbox_config_option.dart:1-114](), [lib/features/profile/data/profile_parser.dart]()

---

## Preferences Migration

The `PreferencesMigration` system handles upgrading preferences between app versions:

```mermaid
graph TB
    Bootstrap["App Bootstrap"]
    CheckVersion["Read preferences_version key"]
    CurrentVersion["Current: 0 or N"]
    TargetVersion["Target: migrationSteps.length"]
    
    NeedsMigration{"Needs Migration?"}
    MigrationLoop["For each step i in [current..target)"]
    Step["Execute migrationSteps[i].migrate()"]
    UpdateVersion["Set preferences_version = i+1"]
    Complete["Migration Complete"]
    
    Bootstrap --> CheckVersion
    CheckVersion --> CurrentVersion
    CurrentVersion --> NeedsMigration
    
    NeedsMigration -->|Yes| MigrationLoop
    NeedsMigration -->|No| Complete
    
    MigrationLoop --> Step
    Step --> UpdateVersion
    UpdateVersion --> MigrationLoop
    MigrationLoop --> Complete
```

**Version 1 Migration** (`PreferencesVersion1Migration`):
- Normalizes `service-mode` values (`"tun"` → `"vpn"`, `"systemProxy"` → `"system-proxy"`)
- Converts `ipv6-mode` enum keys
- Renames `remote-domain-dns-strategy` → `remote-dns-domain-strategy`
- Renames `direct-domain-dns-strategy` → `direct-dns-domain-strategy`
- Renames `localDns-port` → `direct-port`
- Removes deprecated keys (`execute-config-as-is`, `enable-tun`, `set-system-proxy`, `cron_profiles_update`)

**Sources:** [lib/core/preferences/preferences_migration.dart:4-109]()

---

## Code Entity Summary

### Key Classes and Providers

| Entity | Type | Purpose | Location |
|--------|------|---------|----------|
| `ConfigOptions` | Static class | Registry of all preference notifiers | [config_option_repository.dart:18-480]() |
| `PreferencesNotifier<T, P>` | StateNotifier | Manages individual config value | [preferences_utils.dart]() |
| `SingboxConfigOption` | Data class | Aggregated configuration model | [singbox_config_option.dart:14-64]() |
| `ConfigOptionRepository` | Repository | Provides config with profile overrides | [config_option_repository.dart:482-499]() |
| `ConfigOptionNotifier` | AsyncNotifier | Handles import/export/reset | [config_option_notifier.dart]() |
| `SettingsPage` | Widget | Main settings navigation | [settings_page.dart:25-219]() |
| `ValuePreferenceWidget<T>` | Widget | Generic value editor | [preference_tile.dart:8-64]() |
| `ChoicePreferenceWidget<T>` | Widget | Choice selector | [preference_tile.dart:66-113]() |
| `QuickSettingsModal` | Widget | Quick settings bottom sheet | [quick_settings_modal.dart:10-80]() |

### Configuration Section Pages

| Page | Route Name | Widget Class | Purpose |
|------|-----------|--------------|---------|
| General | `/general` | `GeneralPage` | App-level settings |
| Inbound | `/inboundOptions` | `InboundOptionsPage` | Service mode, ports |
| DNS | `/dnsOptions` | `DnsOptionsPage` | DNS resolution |
| Routing | `/routeOptions` | `RouteOptionsPage` | Traffic routing rules |
| TLS Tricks | `/tlsTricks` | `TlsTricksPage` | DPI bypass techniques |
| WARP | `/warpOptions` | `WarpOptionsPage` | Cloudflare WARP config |

**Sources:** Multiple files in [lib/features/settings/overview/sections/]()

---

# Page: Proxy Status Display

# Proxy Status Display

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [android/app/src/main/protos/v2/hcore/hcore.proto](android/app/src/main/protos/v2/hcore/hcore.proto)
- [android/app/src/main/protos/v2/hcore/hcore_service.proto](android/app/src/main/protos/v2/hcore/hcore_service.proto)
- [assets/fonts/Emoji.ttf](assets/fonts/Emoji.ttf)
- [assets/fonts/emoji_source.txt](assets/fonts/emoji_source.txt)
- [lib/core/haptic/haptic_service.dart](lib/core/haptic/haptic_service.dart)
- [lib/core/router/dialog/widgets/proxy_info_dialog.dart](lib/core/router/dialog/widgets/proxy_info_dialog.dart)
- [lib/features/home/widget/home_page.dart](lib/features/home/widget/home_page.dart)
- [lib/features/proxy/active/active_proxy_card.dart](lib/features/proxy/active/active_proxy_card.dart)
- [lib/features/proxy/active/active_proxy_delay_indicator.dart](lib/features/proxy/active/active_proxy_delay_indicator.dart)
- [lib/features/proxy/active/active_proxy_notifier.dart](lib/features/proxy/active/active_proxy_notifier.dart)
- [lib/features/proxy/active/ip_widget.dart](lib/features/proxy/active/ip_widget.dart)
- [lib/features/proxy/model/proxy_failure.dart](lib/features/proxy/model/proxy_failure.dart)
- [lib/features/proxy/overview/proxies_overview_notifier.dart](lib/features/proxy/overview/proxies_overview_notifier.dart)
- [lib/features/proxy/overview/proxies_overview_page.dart](lib/features/proxy/overview/proxies_overview_page.dart)
- [lib/features/proxy/widget/proxy_tile.dart](lib/features/proxy/widget/proxy_tile.dart)
- [lib/hiddifycore/generated/v2/hcore/hcore.pb.dart](lib/hiddifycore/generated/v2/hcore/hcore.pb.dart)
- [lib/hiddifycore/generated/v2/hcore/hcore.pbenum.dart](lib/hiddifycore/generated/v2/hcore/hcore.pbenum.dart)
- [lib/hiddifycore/generated/v2/hcore/hcore.pbjson.dart](lib/hiddifycore/generated/v2/hcore/hcore.pbjson.dart)
- [lib/hiddifycore/generated/v2/hcore/hcore_service.pbgrpc.dart](lib/hiddifycore/generated/v2/hcore/hcore_service.pbgrpc.dart)
- [lib/utils/text_utils.dart](lib/utils/text_utils.dart)

</details>



This document describes the UI components and state management systems that display active proxy information and connection status on the application's home screen. The proxy status display shows the currently active proxy server, its IP information, connection latency, and geographic location.

For information about the proxy selection and management interface, see [Proxy System](#4.4). For connection state management, see [Connection Management](#4.3).

## Overview

The proxy status display consists of several key components:
- **Active proxy information card** showing the selected proxy server and its details
- **IP information widget** displaying the current IP address and geolocation
- **Delay indicator** showing connection latency measurements
- **Country flag display** with organization badges for known providers

These components are displayed on the home screen when a connection is active and provide real-time feedback about the proxy connection status.

Sources: [lib/features/home/widget/home_page.dart:1-183](), [lib/features/proxy/active/active_proxy_card.dart:1-189]()

## State Management Architecture

```mermaid
graph TB
    subgraph "Riverpod Providers"
        ActiveProxyNotifier["ActiveProxyNotifier<br/>(Stream&lt;OutboundInfo&gt;)"]
        IpInfoNotifier["IpInfoNotifier<br/>(Future&lt;IpInfo&gt;)"]
        ConnectionNotifier["ConnectionNotifier<br/>(ConnectionStatus)"]
    end
    
    subgraph "Data Sources"
        ProxyRepository["ProxyRepository"]
        CoreService["HiddifyCoreService<br/>(gRPC)"]
    end
    
    subgraph "UI Components"
        ActiveProxyFooter["ActiveProxyFooter"]
        ActiveProxyDelayIndicator["ActiveProxyDelayIndicator"]
        IPText["IPText"]
        IPCountryFlag["IPCountryFlag"]
    end
    
    ActiveProxyNotifier -->|watchActiveProxies| ProxyRepository
    IpInfoNotifier -->|getCurrentIpInfo| ProxyRepository
    ProxyRepository -->|gRPC stream| CoreService
    
    ActiveProxyFooter -->|watch| ActiveProxyNotifier
    ActiveProxyFooter -->|watch| ConnectionNotifier
    ActiveProxyDelayIndicator -->|watch| ActiveProxyNotifier
    IPText -->|displays| IpInfoNotifier
    IPCountryFlag -->|displays| ActiveProxyNotifier
    
    style ActiveProxyNotifier fill:#f9f9f9
    style IpInfoNotifier fill:#f9f9f9
    style ProxyRepository fill:#e8e8e8
```

**State Management Flow Diagram**

The proxy status display uses two primary Riverpod notifiers to manage state:

**ActiveProxyNotifier** ([lib/features/proxy/active/active_proxy_notifier.dart:74-105]()) streams active proxy information from the core service through the `ProxyRepository`. It provides a real-time stream of `OutboundInfo` objects containing proxy details including tag, type, IP information, and connection statistics.

**IpInfoNotifier** ([lib/features/proxy/active/active_proxy_notifier.dart:19-72]()) manages IP address information retrieval with intelligent caching and auto-refresh logic. It includes an idle mode mechanism that prevents unnecessary IP lookups after 10 seconds of inactivity.

Sources: [lib/features/proxy/active/active_proxy_notifier.dart:1-106](), [lib/features/proxy/data/proxy_data_providers.dart]()

## Data Models

### OutboundInfo Structure

The `OutboundInfo` protobuf message ([lib/hiddifycore/generated/v2/hcore/hcore.pb.dart:165-194](), [android/app/src/main/protos/v2/hcore/hcore.proto:90-107]()) contains the following key fields:

| Field | Type | Description |
|-------|------|-------------|
| `tag` | string | Internal proxy identifier |
| `tagDisplay` | string | User-facing display name |
| `type` | string | Proxy protocol type (e.g., "vmess", "trojan") |
| `urlTestDelay` | int32 | Connection latency in milliseconds |
| `ipinfo` | IpInfo | Geographic and network information |
| `isSelected` | bool | Whether this proxy is currently active |
| `isGroup` | bool | Whether this represents a proxy group |
| `upload` | int64 | Total bytes uploaded |
| `download` | int64 | Total bytes downloaded |

### IpInfo Structure

The `IpInfo` message ([android/app/src/main/protos/v2/hcore/hcore.proto:109-119]()) provides geographic information:

| Field | Type | Description |
|-------|------|-------------|
| `ip` | string | IP address |
| `country_code` | string | ISO 3166-1 alpha-2 country code |
| `region` | string | Geographic region |
| `city` | string | City name |
| `asn` | int32 | Autonomous System Number |
| `org` | string | Organization name (ISP/provider) |
| `latitude` | double | Geographic latitude |
| `longitude` | double | Geographic longitude |

Sources: [lib/hiddifycore/generated/v2/hcore/hcore.pb.dart](), [android/app/src/main/protos/v2/hcore/hcore.proto:90-119]()

## UI Components

### ActiveProxyFooter

```mermaid
graph LR
    subgraph ActiveProxyFooter["ActiveProxyFooter Widget"]
        ConnectionCheck{{"connection == Connected?"}}
        Card["Container with shadow"]
        LeftSection["InkWell + IPCountryFlag"]
        CenterSection["Column with tag + IP"]
        RightSection["Arrow icon"]
    end
    
    ConnectionCheck -->|No| EmptyWidget["SizedBox.shrink()"]
    ConnectionCheck -->|Yes| Card
    Card --> LeftSection
    Card --> CenterSection
    Card --> RightSection
    
    LeftSection -->|onTap| ProxyInfoDialog["showProxyInfo()"]
    Card -->|onTap| ProxiesPage["Navigate to 'proxies'"]
```

**ActiveProxyFooter Component Structure**

The `ActiveProxyFooter` widget ([lib/features/proxy/active/active_proxy_card.dart:13-117]()) is the primary UI component for displaying active proxy status. It renders only when:
- Connection state is `Connected` ([lib/features/proxy/active/active_proxy_card.dart:26-28]())
- Active proxy information is available ([lib/features/proxy/active/active_proxy_card.dart:22]())

Key visual elements:
- **Country flag badge** ([lib/features/proxy/active/active_proxy_card.dart:66-71]()) - 48px circular flag with optional organization overlay
- **Proxy name** ([lib/features/proxy/active/active_proxy_card.dart:80-86]()) - Displayed as `tagDisplay` field
- **IP address or status** ([lib/features/proxy/active/active_proxy_card.dart:91-94]()) - Shows IP if available, otherwise "Unknown IP"
- **Proxy type** ([lib/features/proxy/active/active_proxy_card.dart:96-102]()) - Protocol identifier (e.g., "vmess", "trojan")

Sources: [lib/features/proxy/active/active_proxy_card.dart:13-117]()

### IP Display Components

#### IPText Widget

The `IPText` widget ([lib/features/proxy/active/ip_widget.dart:22-67]()) provides privacy-conscious IP address display with the following features:

**Toggle Visibility**: Uses a local `_showIp` state provider ([lib/features/proxy/active/ip_widget.dart:12-20]()) to control IP visibility
- **Tap**: Toggles between showing actual IP and obscured version
- **Long press**: Triggers URL test refresh ([lib/features/proxy/active/ip_widget.dart:44]())
- **Obscuration**: Uses `obscureIp()` function ([lib/core/utils/ip_utils.dart]()) to mask middle octets

```mermaid
stateDiagram-v2
    [*] --> Hidden: Initial
    Hidden --> Visible: User taps
    Visible --> Hidden: User taps again
    
    Hidden: Display "xxx.xxx.xxx.xxx"
    Visible: Display actual IP
    
    note right of Hidden
        Auto-dispose after 20s
        Haptic feedback on show
    end note
```

**IPText State Machine**

Sources: [lib/features/proxy/active/ip_widget.dart:22-67](), [lib/features/proxy/active/ip_widget.dart:12-20]()

#### IPCountryFlag Widget

The `IPCountryFlag` widget ([lib/features/proxy/active/ip_widget.dart:96-149]()) displays country flags with organization badges:

**Flag Display**:
- Uses `CircleFlag` from the `circle_flags` package ([lib/features/proxy/active/ip_widget.dart:128-134]())
- Special handling for Iran: displays "ir-shir" variant instead of "ir" ([lib/features/proxy/active/ip_widget.dart:130]())
- Falls back to question mark icon when country code is unavailable ([lib/features/proxy/active/ip_widget.dart:120]())

**Organization Badge**:
The `OrganisationFlag` component ([lib/features/proxy/active/ip_widget.dart:173-218]()) overlays provider icons for recognized organizations:

| Organization | Icon | Color |
|--------------|------|-------|
| Cloudflare | SimpleIcons.cloudflare | Orange |
| Hetzner | SimpleIcons.hetzner | Red |
| OVH | SimpleIcons.ovh | Blue |
| Azure | SimpleIcons.microsoftazure | Blue |
| Amazon | SimpleIcons.amazonaws | Orange |
| Oracle | SimpleIcons.oracle | Red |
| Digital Ocean | SimpleIcons.digitalocean | Blue |
| Google Cloud | SimpleIcons.googlecloud | Blue |
| Alibaba Cloud | SimpleIcons.alibabacloud | Orange |

The badge is positioned at the bottom-right corner of the flag ([lib/features/proxy/active/ip_widget.dart:137-142]()) at 2.5x smaller than the flag size.

Sources: [lib/features/proxy/active/ip_widget.dart:96-218](), [lib/features/proxy/active/ip_widget.dart:159-171]()

### ActiveProxyDelayIndicator

```mermaid
graph TB
    ActiveProxyDelayIndicator["ActiveProxyDelayIndicator"]
    ProxyData{{"proxy.urlTestDelay"}}
    
    ActiveProxyDelayIndicator --> ProxyData
    
    ProxyData -->|"delay == 0"| LoadingShimmer["ShimmerSkeleton<br/>(testing state)"]
    ProxyData -->|"delay > 65000"| TimeoutDisplay["'Timeout' text<br/>(red error color)"]
    ProxyData -->|"0 < delay < 65000"| DelayDisplay["'XXX ms' text<br/>(normal color)"]
    
    ActiveProxyDelayIndicator -->|onTap| UrlTest["urlTest('')<br/>refresh delay"]
```

**Delay Indicator Logic Flow**

The `ActiveProxyDelayIndicator` widget ([lib/features/proxy/active/active_proxy_delay_indicator.dart:10-76]()) displays connection latency with three states:

1. **Testing** (delay == 0): Shows animated shimmer skeleton ([lib/features/proxy/active/active_proxy_delay_indicator.dart:69]())
2. **Timeout** (delay > 65000): Displays "Timeout" in error color ([lib/features/proxy/active/active_proxy_delay_indicator.dart:50-57]())
3. **Success** (0 < delay < 65000): Shows delay value in milliseconds ([lib/features/proxy/active/active_proxy_delay_indicator.dart:59-64]())

Users can tap the indicator to trigger a new URL test ([lib/features/proxy/active/active_proxy_delay_indicator.dart:29-36]()).

Sources: [lib/features/proxy/active/active_proxy_delay_indicator.dart:10-76]()

## Home Page Integration

```mermaid
graph TB
    HomePage["HomePage"]
    AppBar["AppBar with logo + actions"]
    ScrollView["CustomScrollView"]
    ProfileTile["ProfileTile<br/>(active profile)"]
    ConnectionButton["ConnectionButton<br/>(start/stop)"]
    DelayIndicator["ActiveProxyDelayIndicator"]
    ProxyFooter["ActiveProxyFooter"]
    
    HomePage --> AppBar
    HomePage --> ScrollView
    
    ScrollView --> ProfileTile
    ScrollView --> ConnectionButton
    ScrollView --> DelayIndicator
    ScrollView --> ProxyFooter
    
    AppBar -->|Quick Settings| BottomSheet1["showQuickSettings()"]
    AppBar -->|Add Profile| BottomSheet2["showAddProfile()"]
    ProxyFooter -->|Navigate| ProxiesPage["ProxiesOverviewPage"]
```

**Home Page Component Hierarchy**

The home page ([lib/features/home/widget/home_page.dart:16-155]()) displays proxy status in a vertically stacked layout:

1. **App Bar** ([lib/features/home/widget/home_page.dart:27-81]()) - Contains logo, version label, and action buttons
2. **Profile Tile** ([lib/features/home/widget/home_page.dart:112-120]()) - Shows active profile information
3. **Connection Button** ([lib/features/home/widget/home_page.dart:130]()) - Central start/stop control
4. **Delay Indicator** ([lib/features/home/widget/home_page.dart:130]()) - Located below connection button
5. **Proxy Footer** ([lib/features/home/widget/home_page.dart:133]()) - Sticky footer with active proxy details

The layout uses `SliverFillRemaining` ([lib/features/home/widget/home_page.dart:121-136]()) to maintain proper spacing with the proxy footer at the bottom.

Sources: [lib/features/home/widget/home_page.dart:16-155]()

## User Interactions

### Proxy Information Dialog

When users long-press a proxy tile or tap the country flag in the active proxy footer, the `ProxyInfoDialog` is displayed ([lib/core/router/dialog/widgets/proxy_info_dialog.dart:10-24]()).

The dialog presents comprehensive proxy details:

**Basic Information**:
- Full tag (internal identifier)
- Protocol type
- Test timestamp (formatted as 'yyyy-MM-dd HH:mm:ss')
- Test delay in milliseconds

**IP Information**:
- IP address (selectable text)
- Country code
- Region and city
- ASN and organization
- Geographic coordinates (clickable to open maps)

**Statistics**:
- Upload/download bytes (formatted with appropriate units)
- Selection status (✅/❌)
- Group status (✅/❌)
- Security status (✅/❌)
- Port and host

The `formatBytes` function ([lib/core/router/dialog/widgets/proxy_info_dialog.dart:62-81]()) converts byte counts to human-readable format (B, KB, MB, GB, TB) with adaptive decimal precision.

Sources: [lib/core/router/dialog/widgets/proxy_info_dialog.dart:10-140]()

### URL Testing

URL testing measures proxy connection latency and updates the `urlTestDelay` field. The system provides throttled testing to prevent excessive requests:

**Throttling Mechanism**: Uses a `Throttler` ([lib/features/proxy/active/active_proxy_notifier.dart:91]()) with 1-second minimum interval between tests.

**Test Invocation Points**:
1. Manual trigger via delay indicator tap ([lib/features/proxy/active/active_proxy_delay_indicator.dart:31]())
2. Long press on IP address ([lib/features/proxy/active/ip_widget.dart:44]())
3. Proxy footer flag tap ([lib/features/proxy/active/active_proxy_card.dart:60-62]())
4. Proxy overview page floating action button ([lib/features/proxy/overview/proxies_overview_page.dart:43-46]())

**Haptic Feedback**: All test actions trigger light haptic impact ([lib/features/proxy/active/active_proxy_notifier.dart:97]()) when haptic feedback is enabled.

Sources: [lib/features/proxy/active/active_proxy_notifier.dart:91-104](), [lib/core/haptic/haptic_service.dart:23-27]()

### IP Auto-Check and Caching

The `IpInfoNotifier` implements intelligent IP checking logic ([lib/features/proxy/active/active_proxy_notifier.dart:21-72]()):

**Idle Mode**: After 10 seconds without interaction, the notifier enters idle mode ([lib/features/proxy/active/active_proxy_notifier.dart:52-56]()) to conserve resources. In idle mode, IP checks are skipped unless explicitly forced.

**Auto-Check Preference**: The `autoCheckIp` preference ([lib/features/proxy/active/active_proxy_notifier.dart:34]()) controls whether IP information is automatically refreshed when the connection state changes.

**Force Refresh**: The `refresh()` method ([lib/features/proxy/active/active_proxy_notifier.dart:64-71]()) bypasses idle mode and auto-check preferences to immediately fetch fresh IP information.

**Disposal Delay**: The provider auto-disposes after 20 seconds of inactivity ([lib/features/proxy/active/active_proxy_notifier.dart:23]()) to release resources.

Sources: [lib/features/proxy/active/active_proxy_notifier.dart:19-72]()

## ProxyTile Component

The `ProxyTile` widget ([lib/features/proxy/widget/proxy_tile.dart:10-82]()) displays individual proxy items in list views with the following layout:

```mermaid
graph LR
    ProxyTile["ProxyTile (ListTile)"]
    Leading["IPCountryFlag<br/>(40px with org badge)"]
    Title["tagDisplay<br/>(proxy name)"]
    Subtitle["type + selected tag"]
    Trailing["Column:<br/>- delay<br/>- download indicator"]
    
    ProxyTile --> Leading
    ProxyTile --> Title
    ProxyTile --> Subtitle
    ProxyTile --> Trailing
    
    ProxyTile -->|onTap| SelectProxy["Select proxy"]
    ProxyTile -->|onLongPress| InfoDialog["Show proxy info"]
```

**ProxyTile Layout Structure**

**Delay Color Coding** ([lib/features/proxy/widget/proxy_tile.dart:68-81]()):

| Delay Range | Light Theme | Dark Theme |
|-------------|-------------|------------|
| < 800 ms | Green | Light Green |
| 800-1500 ms | Deep Orange | Orange |
| > 1500 ms | Red | Red Accent |
| Timeout (> 65000) | × symbol | × symbol |

**Download Indicator**: Shows a "⬩" symbol when download traffic is detected ([lib/features/proxy/widget/proxy_tile.dart:56]()).

**Platform-Specific Font**: On Windows, uses emoji font family to ensure proper emoji rendering ([lib/features/proxy/widget/proxy_tile.dart:26]()).

Sources: [lib/features/proxy/widget/proxy_tile.dart:10-82]()

## Integration with Connection System

The proxy status display tightly integrates with the connection management system through several touchpoints:

**Connection State Dependency**: The `ActiveProxyFooter` watches the `connectionNotifierProvider` ([lib/features/proxy/active/active_proxy_card.dart:18-20]()) and only renders when the state is `Connected` ([lib/features/proxy/active/active_proxy_card.dart:26]()).

**Service Running Check**: Both `ActiveProxyNotifier` and `IpInfoNotifier` check `serviceRunningProvider` ([lib/features/proxy/active/active_proxy_notifier.dart:80](), [lib/features/proxy/active/active_proxy_notifier.dart:35]()) before attempting to fetch proxy information, throwing `ServiceNotRunning` failure when the core service is not active.

**Core Restart Synchronization**: The `ActiveProxyNotifier` watches `coreRestartSignalProvider` ([lib/features/proxy/active/active_proxy_notifier.dart:79]()) to reset its stream when the core service restarts.

Sources: [lib/features/proxy/active/active_proxy_notifier.dart:74-105](), [lib/features/proxy/active/active_proxy_card.dart:13-117]()

---

# Page: Internationalization

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/core/analytics/analytics_controller.dart](lib/core/analytics/analytics_controller.dart)
- [lib/core/analytics/analytics_filter.dart](lib/core/analytics/analytics_filter.dart)
- [lib/core/localization/locale_extensions.dart](lib/core/localization/locale_extensions.dart)
- [lib/core/localization/locale_preferences.dart](lib/core/localization/locale_preferences.dart)
- [lib/core/model/constants.dart](lib/core/model/constants.dart)
- [lib/core/preferences/general_preferences.dart](lib/core/preferences/general_preferences.dart)
- [lib/features/common/general_pref_tiles.dart](lib/features/common/general_pref_tiles.dart)
- [lib/features/intro/widget/intro_page.dart](lib/features/intro/widget/intro_page.dart)
- [project.inlang/settings.json](project.inlang/settings.json)

</details>



This document describes the internationalization (i18n) system in Hiddify, which enables the application to support multiple languages and locales. The system uses the inlang/slang framework to manage translations and provides automatic locale detection, manual locale selection, and locale-specific customizations such as fonts.

For information about region-specific configuration (routing, DNS), see Configuration System ([#4.1](#4.1)).

---

## Translation System Architecture

Hiddify uses the **inlang** framework with the **i18next** plugin to manage translations. The system is built around a code generation approach where translation files in JSON format are processed to generate type-safe Dart code.

### Configuration

The inlang configuration is defined in [project.inlang/settings.json:1-33](). Key settings include:

| Setting | Value | Description |
|---------|-------|-------------|
| `sourceLanguageTag` | `"en"` | English is the source language |
| `pathPattern` | `./assets/translations/strings_{languageTag}.i18n.json` | Translation file naming pattern |
| `variableReferencePattern` | `["@:"]` | Pattern for referencing other translation keys |

The system includes several lint rules to maintain translation quality:
- Empty pattern detection
- Identical pattern detection
- Missing source detection
- Missing translation detection

**Sources:** [project.inlang/settings.json:1-33]()

### Translation Workflow

```mermaid
graph LR
    SourceFile["Source Translations<br/>(strings_en.i18n.json)"]
    OtherFiles["Localized Files<br/>(strings_{locale}.i18n.json)"]
    InlangPlugin["inlang i18next Plugin"]
    CodeGen["Code Generator<br/>(slang)"]
    DartCode["Generated Dart Code<br/>(translations.g.dart)"]
    App["Flutter Application"]
    
    SourceFile --> InlangPlugin
    OtherFiles --> InlangPlugin
    InlangPlugin --> CodeGen
    CodeGen --> DartCode
    DartCode --> App
    
    style InlangPlugin fill:#f9f9f9
    style CodeGen fill:#f9f9f9
```

**Translation File Structure:**
- Translation files are stored in `assets/translations/`
- Each language has a file named `strings_{languageTag}.i18n.json`
- Files contain nested JSON structures with translation keys and values
- The `@:` pattern allows referencing other translation keys for reusability

**Sources:** [project.inlang/settings.json:1-33]()

---

## Supported Languages

Hiddify supports 13 languages with the following language tags:

| Language Tag | Language Name | Display Name |
|--------------|---------------|--------------|
| `en` | English | English |
| `ar` | Arabic | العربية |
| `ckb-KUR` | Central Kurdish | - |
| `es` | Spanish | Spanish |
| `fa` | Persian | فارسی |
| `fr` | French | Français |
| `id` | Indonesian | Indonesian |
| `pt-BR` | Portuguese (Brazil) | Portuguese (Brazil) |
| `ru` | Russian | Русский |
| `tr` | Turkish | Türkçe |
| `zh-CN` | Chinese (Simplified) | 中文 (中国) |
| `zh-TW` | Chinese (Traditional) | 中文 (台湾) |
| `hi` | Hindi | - |

The display names are provided by the `localeName` extension in [lib/core/localization/locale_extensions.dart:11-24]().

**Sources:** [project.inlang/settings.json:4-18](), [lib/core/localization/locale_extensions.dart:11-24]()

---

## Locale Management

### LocalePreferences Provider

The `LocalePreferences` provider manages the application's current locale. It is implemented as a Riverpod provider with persistence to `SharedPreferences`.

```mermaid
graph TB
    AppStart["Application Start"]
    LocalePref["LocalePreferences Provider"]
    SharedPrefs["SharedPreferences<br/>(key: 'locale')"]
    DeviceLocale["AppLocaleUtils.findDeviceLocale()"]
    AppLocale["AppLocale Enum"]
    
    AppStart --> LocalePref
    LocalePref -->|read| SharedPrefs
    SharedPrefs -->|no value| DeviceLocale
    SharedPrefs -->|has value| AppLocale
    DeviceLocale --> AppLocale
    
    style LocalePref fill:#f9f9f9
    style SharedPrefs fill:#f9f9f9
```

**Key Implementation Details:**

1. **Initialization** [lib/core/localization/locale_preferences.dart:11-24]():
   - Checks `SharedPreferences` for persisted locale
   - Falls back to device locale if no preference is stored
   - Provides backward compatibility for Chinese locale migration (`zh` → `zh-CN`)

2. **Locale Persistence** [lib/core/localization/locale_preferences.dart:26-29]():
   - The `changeLocale` method updates both the provider state and `SharedPreferences`
   - Persists the locale name (e.g., "en", "fa", "zhCn")

**Sources:** [lib/core/localization/locale_preferences.dart:1-30]()

### Automatic Locale Detection

During the onboarding process, Hiddify attempts to automatically detect the user's locale and region. The detection algorithm uses two methods:

```mermaid
graph TD
    AutoDetect["autoSelectRegion()"]
    Method1["Method 1: Timezone"]
    Method2["Method 2: GeoIP API"]
    TZ["TimeZoneToCountry.getLocalCountryCode()"]
    GeoAPI["api.ip.sb/geoip/"]
    CountryCode["Country Code"]
    RegionLocale["RegionLocale Mapping"]
    UpdatePrefs["Update Preferences"]
    
    AutoDetect --> Method1
    Method1 --> TZ
    TZ -->|success| CountryCode
    TZ -->|failure| Method2
    Method2 --> GeoAPI
    GeoAPI --> CountryCode
    CountryCode --> RegionLocale
    RegionLocale --> UpdatePrefs
    
    style AutoDetect fill:#f9f9f9
    style RegionLocale fill:#f9f9f9
```

**Detection Process** [lib/features/intro/widget/intro_page.dart:183-217]():

1. **Timezone-based detection**: Uses the device's timezone to determine country code
2. **GeoIP fallback**: If timezone detection fails, queries `api.ip.sb/geoip/` for country information
3. **Country-to-Locale mapping**: Maps country codes to appropriate locale and region combinations

**Country-to-Locale Mapping** [lib/features/intro/widget/intro_page.dart:219-236]():

| Country Code | Region | Locale |
|--------------|--------|--------|
| IR | `Region.ir` | `AppLocale.fa` |
| CN | `Region.cn` | `AppLocale.zhCn` |
| RU | `Region.ru` | `AppLocale.ru` |
| AF | `Region.af` | `AppLocale.fa` |
| BR | `Region.other` | `AppLocale.ptBr` |
| TR | `Region.other` | `AppLocale.tr` |
| (default) | `Region.other` | `AppLocale.en` |

**Sources:** [lib/features/intro/widget/intro_page.dart:183-236]()

---

## Accessing Translations in Code

### TranslationsProvider

The `translationsProvider` is the primary mechanism for accessing translations throughout the application. It provides a reactive way to access localized strings that automatically updates when the locale changes.

**Usage Pattern:**

```dart
// In a ConsumerWidget or HookConsumerWidget
final t = ref.watch(translationsProvider).requireValue;

// Access translations
Text(t.intro.banner)
Text(t.pages.settings.general.locale)
```

**Common Access Patterns** [lib/features/intro/widget/intro_page.dart:38](), [lib/features/common/general_pref_tiles.dart:18]():

1. **Simple strings**: `t.intro.banner`, `t.common.start`
2. **Nested paths**: `t.pages.settings.general.locale`
3. **Parameterized strings**: `t.intro.info(tap_source: (text) => ...)`
4. **Rich text with spans**: Translations can return `InlineSpan` objects for formatted text

**Example with Rich Text** [lib/features/intro/widget/intro_page.dart:104-114]():

```dart
Text.rich(
  t.intro.termsAndPolicyCaution(
    tap: (text) => TextSpan(
      text: text,
      style: TextStyle(color: Colors.blue),
      recognizer: TapGestureRecognizer()
        ..onTap = () async {
          await UriUtils.tryLaunch(Uri.parse(Constants.termsAndConditionsUrl));
        },
    ),
  ),
)
```

**Sources:** [lib/features/intro/widget/intro_page.dart:38](), [lib/features/common/general_pref_tiles.dart:18]()

### Translation Integration Points

```mermaid
graph TB
    TransProvider["translationsProvider"]
    LocalePref["LocalePreferences"]
    IntroPage["IntroPage"]
    SettingsPage["Settings Pages"]
    ProfileUI["Profile Interface"]
    Dialogs["Dialogs & Notifications"]
    CommonWidgets["Common Widgets"]
    
    LocalePref -->|watches| TransProvider
    TransProvider --> IntroPage
    TransProvider --> SettingsPage
    TransProvider --> ProfileUI
    TransProvider --> Dialogs
    TransProvider --> CommonWidgets
    
    style TransProvider fill:#f9f9f9
```

**Sources:** [lib/features/intro/widget/intro_page.dart:38](), [lib/features/common/general_pref_tiles.dart:18]()

---

## Locale-Specific Customizations

### Font Selection

Hiddify provides locale-specific font customization to ensure proper display of text in different scripts. The `preferredFontFamily` extension determines the appropriate font based on the active locale.

**Font Selection Logic** [lib/core/localization/locale_extensions.dart:8-9]():

```mermaid
graph LR
    Locale["AppLocale"]
    Check1{{"Is Persian (fa)?"}}
    Check2{{"Is Web or<br/>Not Windows?"}}
    Shabnam["Shabnam Font"]
    Emoji["Emoji Font"]
    Default["Default System Font"]
    
    Locale --> Check1
    Check1 -->|Yes| Shabnam
    Check1 -->|No| Check2
    Check2 -->|Yes| Default
    Check2 -->|No| Emoji
    
    style Locale fill:#f9f9f9
```

| Locale | Platform | Font Family |
|--------|----------|-------------|
| Persian (`fa`) | All | `FontFamily.shabnam` |
| Any | Web or non-Windows | System default (empty string) |
| Any | Windows Desktop | `FontFamily.emoji` |

The Shabnam font is specifically used for Persian to ensure proper rendering of Persian script, while the Emoji font is used on Windows desktop to ensure emoji characters display correctly.

**Sources:** [lib/core/localization/locale_extensions.dart:8-9]()

---

## Locale Selection UI

### LocalePrefTile Component

The `LocalePrefTile` widget provides a user interface for selecting the application locale. It displays the current locale and allows users to change it through a picker dialog.

```mermaid
graph TB
    LocaleTile["LocalePrefTile Widget"]
    Display["Display Current Locale"]
    UserTap["User Taps Tile"]
    Dialog["showSettingPicker Dialog"]
    OptionsList["List of AppLocale values"]
    UserSelect["User Selects Locale"]
    UpdatePref["LocalePreferences.changeLocale()"]
    SharedPrefs["SharedPreferences<br/>Update"]
    UIRefresh["UI Refresh<br/>(Riverpod rebuild)"]
    
    LocaleTile --> Display
    LocaleTile --> UserTap
    UserTap --> Dialog
    Dialog --> OptionsList
    OptionsList --> UserSelect
    UserSelect --> UpdatePref
    UpdatePref --> SharedPrefs
    UpdatePref --> UIRefresh
    
    style Dialog fill:#f9f9f9
    style UpdatePref fill:#f9f9f9
```

**Implementation Details** [lib/features/common/general_pref_tiles.dart:13-41]():

1. **Display**: Shows the locale's display name using `locale.localeName`
2. **Selection Dialog**: Uses `dialogNotifierProvider.notifier.showSettingPicker<AppLocale>()`
3. **Options**: Presents all values from `AppLocale.values`
4. **Update**: Calls `localePreferencesProvider.notifier.changeLocale()` with the selected locale
5. **Reset**: Provides a reset option to revert to English (`AppLocale.en`)

**Integration Points:**
- Used in the intro/onboarding page [lib/features/intro/widget/intro_page.dart:96]()
- Available in settings for locale changes after onboarding
- Uses the translations provider to display labels: `t.pages.settings.general.locale`

**Sources:** [lib/features/common/general_pref_tiles.dart:13-41](), [lib/features/intro/widget/intro_page.dart:96]()

### User Flow for Locale Change

```mermaid
sequenceDiagram
    participant User
    participant LocaleTile as LocalePrefTile
    participant Dialog as DialogNotifier
    participant Provider as LocalePreferences
    participant Storage as SharedPreferences
    participant UI as UI Components
    
    User->>LocaleTile: Tap locale tile
    LocaleTile->>Dialog: showSettingPicker()
    Dialog->>User: Display locale options
    User->>Dialog: Select new locale
    Dialog->>Provider: changeLocale(newLocale)
    Provider->>Storage: setString("locale", newLocale.name)
    Provider->>Provider: Update state
    Provider->>UI: Trigger rebuild
    UI->>User: Display in new language
```

**Sources:** [lib/features/common/general_pref_tiles.dart:25-37](), [lib/core/localization/locale_preferences.dart:26-29]()

---

## Backward Compatibility

The locale system includes backward compatibility handling for legacy locale codes. Specifically, the Chinese locale was changed from `zh` to `zh-CN` to properly distinguish between Simplified and Traditional Chinese.

**Compatibility Handling** [lib/core/localization/locale_preferences.dart:14-16]():

```dart
if (persisted == "zh") {
  return AppLocale.zhCn;
}
```

This ensures that users who had previously selected the Chinese locale (`zh`) are automatically migrated to the new Simplified Chinese locale (`zh-CN`) without losing their preference.

**Sources:** [lib/core/localization/locale_preferences.dart:14-16]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitchangelog.rc](.gitchangelog.rc)
- [.github/help/linux/Tutorial_For_HiddifyNext_Linux.desktop](.github/help/linux/Tutorial_For_HiddifyNext_Linux.desktop)
- [.github/help/mac-windows/Tutorial_For_HiddifyNext.url](.github/help/mac-windows/Tutorial_For_HiddifyNext.url)
- [.github/release_message.md](.github/release_message.md)
- [.github/workflows/add_signed_microsft.yml](.github/workflows/add_signed_microsft.yml)
- [CHANGELOG.md](CHANGELOG.md)

</details>



This document provides resources and guidance for developers contributing to the Hiddify project. It covers development environment setup, project structure, key workflows, and testing practices. 

For detailed release history and version changes, see [Version History](#8.1). For contribution guidelines and coding standards, see [Contributing](#8.2). For information about the build system and CI/CD pipeline, see [Build System](#3). For platform-specific implementation details, see [Platform Integration](#5).

---

## Development Prerequisites

### Required Tools

The Hiddify project requires the following development tools:

| Tool | Version | Purpose |
|------|---------|---------|
| Flutter SDK | Latest stable | Cross-platform UI framework |
| Dart SDK | Included with Flutter | Primary programming language |
| Git | Latest | Version control |
| Make | Any | Build automation |

### Platform-Specific Requirements

**Android Development:**
- Android SDK 21+ (compile SDK 34)
- Android NDK
- Gradle 8.0+
- Kotlin 1.9+

**iOS Development:**
- Xcode 14+
- CocoaPods
- iOS 12.0+ deployment target
- macOS host machine required

**Desktop Development:**
- CMake 3.15+
- Ninja build system
- Platform-specific compilers:
  - Windows: Visual Studio 2019+ or MSVC
  - Linux: GCC or Clang with libc++
  - macOS: Xcode Command Line Tools

**Sources:** [CHANGELOG.md:180](), Platform build configurations

---

## Project Structure Overview

The codebase follows a modular architecture with clear separation of concerns:

```mermaid
graph TB
    Root["Repository Root"]
    Lib["lib/<br/>(Dart/Flutter Code)"]
    Android["android/<br/>(Android Native)"]
    iOS["ios/<br/>(iOS Native)"]
    Windows["windows/<br/>(Windows Native)"]
    MacOS["macos/<br/>(macOS Native)"]
    Linux["linux/<br/>(Linux Native)"]
    Assets["assets/<br/>(Resources)"]
    Workflows[".github/workflows/<br/>(CI/CD)"]
    
    Root --> Lib
    Root --> Android
    Root --> iOS
    Root --> Windows
    Root --> MacOS
    Root --> Linux
    Root --> Assets
    Root --> Workflows
    
    Lib --> Features["features/<br/>(Feature Modules)"]
    Lib --> Core["core/<br/>(Core Services)"]
    Lib --> Gen["gen/<br/>(Generated Code)"]
    
    Features --> Profile["profile/<br/>(Profile Management)"]
    Features --> Connection["connection/<br/>(Connection Control)"]
    Features --> Config["config_option/<br/>(Settings)"]
    Features --> Proxy["proxy/<br/>(Proxy Selection)"]
    
    Core --> HiddifyCore["hiddifycore/<br/>(Native Bridge)"]
    Core --> Common["common/<br/>(Shared Utilities)"]
    Core --> Prefs["preferences/<br/>(Storage)"]
    
    Android --> MainActivity["MainActivity.kt<br/>(Entry Point)"]
    Android --> VPNService["VPNService.kt<br/>(VPN Implementation)"]
    
    style Root fill:#e1f5ff
    style Lib fill:#fff3e0
    style Features fill:#f3e5f5
    style Core fill:#e8f5e9
```

### Key Directories

| Directory | Purpose | Key Files |
|-----------|---------|-----------|
| `lib/` | Flutter/Dart application code | `main.dart`, feature modules |
| `lib/features/` | Feature-specific implementations | `profile/`, `connection/`, `config_option/` |
| `lib/core/` | Core services and utilities | `hiddifycore/`, `preferences/`, `router/` |
| `lib/gen/` | Generated code | Localization, assets, Drift tables |
| `android/app/src/` | Android platform code | `MainActivity.kt`, `VPNService.kt` |
| `ios/Runner/` | iOS platform code | Swift implementation files |
| `.github/workflows/` | CI/CD pipelines | Build and release workflows |

**Sources:** Repository structure, [Diagram 7: Feature Module Organization]()

---

## Development Workflow

### Setting Up Local Environment

```mermaid
flowchart LR
    Clone["Clone Repository"]
    FlutterPub["flutter pub get"]
    CoreBinaries["Download Core Binaries<br/>(make libs)"]
    CodeGen["Run Code Generation<br/>(dart run build_runner)"]
    PlatformSetup["Platform-Specific Setup"]
    Run["flutter run"]
    
    Clone --> FlutterPub
    FlutterPub --> CoreBinaries
    CoreBinaries --> CodeGen
    CodeGen --> PlatformSetup
    PlatformSetup --> Run
    
    PlatformSetup -.Android.-> AndroidSetup["Setup Android SDK<br/>Sync Gradle"]
    PlatformSetup -.iOS.-> iOSSetup["Pod Install<br/>Open Xcode"]
    PlatformSetup -.Desktop.-> DesktopSetup["Install Platform<br/>Dependencies"]
```

**Initial Setup Steps:**

1. **Clone and Install Dependencies:**
   ```bash
   git clone https://github.com/hiddify/hiddify-app
   cd hiddify-app
   flutter pub get
   ```

2. **Download Native Core Binaries:**
   The project uses pre-built `hiddify-core` binaries. Use the Makefile to download them:
   ```bash
   make libs-android  # For Android
   make libs-ios      # For iOS
   make libs-windows  # For Windows
   make libs-macos    # For macOS
   make libs-linux    # For Linux
   ```

3. **Run Code Generation:**
   The project uses code generation for localization, Drift database, and Riverpod providers:
   ```bash
   dart run build_runner build --delete-conflicting-outputs
   ```

4. **Platform-Specific Setup:**
   - **Android:** Open `android/` in Android Studio, sync Gradle
   - **iOS:** Run `pod install` in `ios/` directory
   - **Desktop:** Ensure platform toolchain is installed

5. **Run the Application:**
   ```bash
   flutter run -d <device>
   ```

**Sources:** [Build System](#3), [Dependencies and Tooling](#3.1)

---

## Code Generation

The project uses several code generation tools that must be run when modifying certain files:

| Tool | Trigger Files | Generated Output | Command |
|------|---------------|------------------|---------|
| `build_runner` | `*.drift`, `@riverpod`, `*.freezed.dart` | DAO classes, providers, data classes | `dart run build_runner build` |
| `inlang` | `lib/core/localization/translations/` | `strings.g.dart` | Automatic on file save |
| `flutter_gen` | `pubspec.yaml` assets | `lib/gen/assets.gen.dart` | `flutter pub get` |

### When to Run Code Generation

Run code generation in these scenarios:
- After modifying Drift database schema files (`*.drift`)
- After adding or modifying Riverpod providers with `@riverpod` annotation
- After adding or modifying `freezed` data classes
- After adding new translation strings
- After adding new assets to `pubspec.yaml`

**Watch Mode for Development:**
```bash
dart run build_runner watch --delete-conflicting-outputs
```

**Sources:** [State Management](#2.3), [Data Persistence](#2.4), [Internationalization](#7)

---

## Testing and Debugging

### Debugging Core Connection Issues

The native `hiddify-core` service communicates with Flutter through platform channels and gRPC:

```mermaid
graph LR
    FlutterApp["Flutter App<br/>(ConnectionNotifier)"]
    CoreService["HiddifyCoreService"]
    PlatformChannel["Platform Channel/<br/>FFI Bridge"]
    NativeService["Native Service<br/>(VPNService/PacketTunnel)"]
    LibboxCore["Libbox Core<br/>(sing-box)"]
    gRPC["gRPC Server<br/>(Status & Logs)"]
    
    FlutterApp -->|"start/stop"| CoreService
    CoreService -->|"Method Channel"| PlatformChannel
    PlatformChannel --> NativeService
    NativeService --> LibboxCore
    LibboxCore -.->|"Status Stream"| gRPC
    gRPC -.->|"StatusNotifier"| CoreService
    CoreService -.->|"Update State"| FlutterApp
    
    LogFiles["Log Files<br/>(box.log, app.log)"]
    LibboxCore -.->|"Write Logs"| LogFiles
    FlutterApp -.->|"Read Logs"| LogFiles
```

**Key Debug Points:**

1. **Flutter Layer:** `ConnectionNotifier` in `lib/features/connection/notifier/connection_notifier.dart`
2. **Service Layer:** `HiddifyCoreService` in `lib/core/hiddifycore/hiddify_core_service.dart`
3. **Platform Bridge:** Platform-specific implementations:
   - Android: `android/app/src/main/kotlin/com/hiddify/hiddify/`
   - iOS: `ios/Runner/`
4. **Native Logs:** 
   - Core logs: `box.log` in app documents directory
   - App logs: `app.log` in app documents directory

### Accessing Logs

**In-App Logs Viewer:**
The application includes a logs page that streams real-time logs from the core service. Access it through Settings → Logs.

**Log File Locations:**
- **Android:** `/data/data/com.hiddify.hiddify/files/`
- **iOS:** App Documents directory
- **Desktop:** Application data directory in user home

**Sources:** [Connection Management](#4.3), [Diagram 4: VPN/Proxy Core Architecture]()

---

## Build Process

### Local Development Builds

For development, use standard Flutter commands:

```bash
# Android
flutter build apk --debug
flutter build apk --release

# iOS
flutter build ios --debug
flutter build ios --release

# Desktop
flutter build windows --release
flutter build macos --release
flutter build linux --release
```

### Production Builds

Production builds are handled by CI/CD workflows but can be triggered locally:

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Git as Git Repository
    participant CI as GitHub Actions
    participant Build as Build Matrix
    participant Release as GitHub Release
    
    Dev->>Git: Push tag (vX.Y.Z)
    Git->>CI: Trigger release workflow
    CI->>Build: Start build matrix (6 platforms)
    
    par Android Build
        Build->>Build: Build APK/AAB variants
    and iOS Build
        Build->>Build: Build IPA
    and Windows Build
        Build->>Build: Build MSIX/EXE/ZIP
    and macOS Build
        Build->>Build: Build DMG/PKG
    and Linux Build
        Build->>Build: Build AppImage/DEB/RPM
    end
    
    Build->>Release: Upload all artifacts
    Release->>Dev: Release published
```

**Build Workflow File:** [.github/workflows/release.yml]()

### Build Artifacts

Each platform produces specific artifacts:

| Platform | Artifacts | Distribution |
|----------|-----------|--------------|
| Android | Universal APK, ARM64 APK, ARMv7 APK, x86_64 APK, AAB | GitHub Releases, Google Play |
| iOS | IPA | GitHub Releases, TestFlight, App Store |
| Windows | MSIX, Setup EXE, Portable ZIP | GitHub Releases, Microsoft Store, WinGet |
| macOS | DMG, PKG | GitHub Releases |
| Linux | AppImage, DEB, RPM | GitHub Releases |

**Sources:** [.github/release_message.md:1-63](), [CI/CD Pipeline](#3.2), [Release Process](#3.4)

---

## Version Control and Releases

### Versioning Strategy

Hiddify follows semantic versioning (`vMAJOR.MINOR.PATCH`):

- **MAJOR:** Breaking changes to configuration or API
- **MINOR:** New features, platform additions
- **PATCH:** Bug fixes and minor improvements

Development versions are suffixed with `.dev` (e.g., `v0.16.0.dev`).

### Release Tagging

Releases are triggered by pushing version tags:

```bash
git tag v0.16.0
git push origin v0.16.0
```

This triggers the release workflow which:
1. Builds all platform variants in parallel
2. Creates a GitHub release
3. Uploads all artifacts
4. Generates release notes from changelog

### Changelog Management

The project uses a structured changelog format in `CHANGELOG.md`. Each release section includes:

- **New Features and Improvements:** User-facing additions
- **Bug Fixes:** Resolved issues
- **Contributor Acknowledgments:** Pull request credits

**Changelog Configuration:** [.gitchangelog.rc:1-17]()

**Example Changelog Entry Structure:**
```markdown
## [0.16.0.dev] - 2024-2-18

### New Features and Improvements
- Changed App name to **Hiddify**
- Added Mux (**Experimental**)
- Added Cloudflare WARP (**Experimental**)

### Bug Fixes
- Fixed TLS Tricks bugs
- Fixed logs on iOS. [PR#414]() by [Contributor]()
```

**Sources:** [CHANGELOG.md:1-298](), [Version History](#8.1)

---

## CI/CD Pipeline Overview

The project uses GitHub Actions for continuous integration and deployment:

```mermaid
graph TB
    subgraph "Trigger Events"
        Push["Push to main"]
        PR["Pull Request"]
        Tag["Version Tag"]
        Manual["Manual Dispatch"]
    end
    
    subgraph "Workflows"
        CI["CI Workflow<br/>(Test & Validate)"]
        Release["Release Workflow<br/>(Build & Deploy)"]
        StoreUpload["Microsoft Store<br/>Upload Workflow"]
    end
    
    subgraph "Build Jobs"
        Android["Android Build<br/>(4 APK variants + AAB)"]
        iOS["iOS Build<br/>(IPA)"]
        Windows["Windows Build<br/>(MSIX, EXE, ZIP)"]
        MacOS["macOS Build<br/>(DMG, PKG)"]
        Linux["Linux Build<br/>(AppImage, DEB, RPM)"]
    end
    
    subgraph "Outputs"
        Artifacts["Build Artifacts"]
        GitHubRelease["GitHub Release"]
        Stores["App Stores<br/>(Play, App Store, MS Store)"]
    end
    
    Push --> CI
    PR --> CI
    Tag --> Release
    Manual --> Release
    
    Release --> Android
    Release --> iOS
    Release --> Windows
    Release --> MacOS
    Release --> Linux
    
    Android --> Artifacts
    iOS --> Artifacts
    Windows --> Artifacts
    MacOS --> Artifacts
    Linux --> Artifacts
    
    Artifacts --> GitHubRelease
    GitHubRelease --> StoreUpload
    StoreUpload --> Stores
```

### Key Workflows

| Workflow | File | Trigger | Purpose |
|----------|------|---------|---------|
| CI | `.github/workflows/ci.yml` | Push, PR | Run tests, validate builds |
| Release | `.github/workflows/release.yml` | Version tag | Build all platforms, create release |
| Microsoft Store Upload | `.github/workflows/add_signed_microsft.yml` | Release published | Upload signed MSIX to release |

**Microsoft Store Workflow Configuration:** [.github/workflows/add_signed_microsft.yml:1-25]()

### Build Matrix Strategy

The release workflow uses a matrix strategy to build all platforms in parallel, significantly reducing total build time. Each job runs on appropriate runners (Ubuntu for Android/Linux, macOS for iOS/macOS, Windows for Windows builds).

**Sources:** [Diagram 2: Build and Deployment Pipeline](), [CI/CD Pipeline](#3.2)

---

## Development Resources

### Documentation Links

The project wiki provides comprehensive documentation:

- **Installation Tutorials:** Links embedded in release packages point to installation guides
- **Desktop Tutorial:** [Tutorial_For_HiddifyNext.url](.github/help/mac-windows/Tutorial_For_HiddifyNext.url:1-3)
- **Linux Tutorial:** [Tutorial_For_HiddifyNext_Linux.desktop](.github/help/linux/Tutorial_For_HiddifyNext_Linux.desktop:1-8)
- **GitHub Wiki:** `https://github.com/hiddify/hiddify-app/wiki`

### Release Downloads Structure

The release message template provides structured download links for all platforms:

```mermaid
graph LR
    Release["GitHub Release<br/>(vX.Y.Z)"]
    
    Android["Android Downloads"]
    Windows["Windows Downloads"]
    MacOS["macOS Downloads"]
    Linux["Linux Downloads"]
    
    Release --> Android
    Release --> Windows
    Release --> MacOS
    Release --> Linux
    
    Android --> UniversalAPK["Universal APK"]
    Android --> ARM64APK["ARM64 APK"]
    Android --> ARM7APK["ARMv7 APK"]
    Android --> x64APK["x86_64 APK"]
    
    Windows --> MSIX["MSIX (Microsoft Store)"]
    Windows --> SetupEXE["Setup EXE"]
    Windows --> PortableZIP["Portable ZIP"]
    
    MacOS --> DMG["DMG"]
    MacOS --> PKG["PKG Installer"]
    
    Linux --> AppImage["AppImage"]
    Linux --> DEB["DEB Package"]
    Linux --> RPM["RPM Package"]
```

**Template File:** [.github/release_message.md:1-63]()

### Community and Support

- **GitHub Issues:** Bug reports and feature requests
- **Pull Requests:** Code contributions following [Contributing](#8.2) guidelines
- **Discussions:** Community support and questions

**Sources:** [.github/release_message.md:1-63](), [.github/help/linux/Tutorial_For_HiddifyNext_Linux.desktop:1-8](), [.github/help/mac-windows/Tutorial_For_HiddifyNext.url:1-3]()

---

## Development Best Practices

### Code Organization

- Follow the feature-based module structure in `lib/features/`
- Place shared utilities in `lib/core/common/`
- Keep platform-specific code in appropriate directories (android/, ios/, etc.)
- Use Riverpod providers for state management
- Implement repositories for data access abstraction

### State Management Patterns

- Use `AsyncNotifier` for asynchronous state
- Use `StateNotifier` for synchronous mutable state
- Use `FutureProvider` and `StreamProvider` for reactive data
- Keep business logic in notifiers, not in widgets
- Access state in widgets using `ConsumerWidget` or `HookConsumerWidget`

### Testing Strategy

- Write unit tests for business logic (notifiers, repositories)
- Write widget tests for UI components
- Use integration tests for critical user flows
- Mock external dependencies (core service, network)
- Run tests in CI pipeline before merging

### Platform Abstraction

- Define abstract interfaces for platform-specific features
- Use conditional imports for platform implementations
- Keep platform-specific code minimal and isolated
- Test on all target platforms before release

**Sources:** [Architecture](#2), [State Management](#2.3), [Cross-Platform Strategy](#2.1)

---

## Next Steps

- For detailed version history and release notes, see [Version History](#8.1)
- For contribution guidelines, coding standards, and pull request workflow, see [Contributing](#8.2)
- For detailed build system information, see [Build System](#3)
- For understanding the core architecture, start with [Architecture](#2)

**Sources:** All sections, table of contents

---

# Page: Version History

# Version History

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitchangelog.rc](.gitchangelog.rc)
- [CHANGELOG.md](CHANGELOG.md)

</details>



This page documents the evolution of the Hiddify application through its release history, tracking feature additions, improvements, and bug fixes across versions. The changelog captures the development timeline from initial public releases through current versions, including both stable releases and development previews.

For information about the contribution workflow and how version changes are managed, see [Contributing](#8.2). For details on the automated release process and CI/CD pipeline, see [Release Process](#3.4).

## Versioning Scheme

Hiddify follows semantic versioning with a development/stable release pattern:

| Component | Format | Example | Description |
|-----------|--------|---------|-------------|
| **Stable Release** | `major.minor.patch` | `0.12.0` | Production-ready versions published to app stores |
| **Development Release** | `major.minor.patch.dev` | `0.13.0.dev` | Preview versions with experimental features |
| **Version Tag** | `v{version}` | `v0.12.0` | Git tag format used in repository |

Development releases (`.dev` suffix) serve as preview versions where new features are tested before being promoted to stable releases. The version numbering is defined in [pubspec.yaml:4]() and updated during the release process.

**Sources:** [CHANGELOG.md:1-298](), [.gitchangelog.rc:1-17]()

## Release Timeline

The following diagram illustrates the progression of major releases and the introduction of key features:

```mermaid
timeline
    title Hiddify Release Timeline
    section 2023 Q4
        Oct 2023 : v0.10.0
                 : Region-based routing
                 : iOS implementation
        Nov 2023 : v0.11.0
                 : Responsive UI
                 : Service modes
                 : System tray redesign
        Dec 2023 : v0.12.0
                 : TLS Tricks
                 : Dynamic notifications
                 : Android TV support
        Dec 2023 : v0.13.0.dev
                 : Desktop shortcuts
                 : Experimental features flag
    section 2024 Q1
        Jan 2024 : v0.13.6
                 : Stable 0.13.x release
        Jan 2024 : v0.14.0.dev
                 : iOS TestFlight beta
                 : Spanish language
        Jan 2024 : v0.14.1.dev
                 : Profile options redesign
        Feb 2024 : v0.16.0.dev
                 : Cloudflare WARP
                 : Mux support
                 : VPN Service
                 : App rebranding to Hiddify
```

**Sources:** [CHANGELOG.md:3-297]()

## Feature Evolution by Category

The following table categorizes major features by the version in which they were introduced:

| Category | Feature | Version | Status |
|----------|---------|---------|--------|
| **Platform Support** | Android | 0.10.0 | Stable |
| | iOS TestFlight Beta | 0.14.0.dev | Development |
| | Windows Desktop | 0.11.0 | Stable |
| | macOS Desktop | 0.11.0 | Stable |
| | Linux Desktop | 0.11.0 | Stable |
| | Android TV (D-pad) | 0.12.0 | Stable |
| **Core Features** | sing-box 1.7.0 | 0.11.0 | Stable |
| | sing-box 1.7.6 | 0.12.2 | Stable |
| | sing-box 1.7.8 | 0.13.5.dev | Development |
| | TLS Tricks | 0.12.0 | Experimental |
| | TLS Fragmentation | 0.13.5.dev | Experimental |
| | Cloudflare WARP | 0.16.0.dev | Experimental |
| | Mux | 0.16.0.dev | Experimental |
| **Service Modes** | VPN (TUN) | 0.11.0 | Stable |
| | System Proxy | 0.11.0 | Desktop Only |
| | Proxy Only | 0.11.0 | Stable |
| | VPN Service (Windows/Linux) | 0.16.0.dev | Experimental |
| **Routing** | Region-based Rules | 0.10.0 | Stable |
| | Iran Region | 0.10.0 | Stable |
| | China Region | 0.10.0 | Stable |
| | Russia Region | 0.10.0 | Stable |
| | Afghanistan Region | 0.12.3 | Stable |
| | Bypass LAN | 0.13.3.dev | Experimental |
| | Connection from LAN | 0.13.3.dev | Experimental |
| | DNS Routing | 0.13.3.dev | Development |
| **User Interface** | Responsive UI | 0.11.0 | Stable |
| | System Tray Redesign | 0.11.0 | Desktop |
| | Dynamic Notification | 0.12.0 | Android |
| | Haptic Feedback | 0.16.0.dev | Mobile |
| | Connection Info Display | 0.16.0.dev | Stable |
| | Fluent UI Icons | 0.16.0.dev | Stable |
| **Profile Management** | Share as JSON | 0.11.0 | Stable |
| | Share as QR Code | 0.11.0 | Stable |
| | Update All Subscriptions | 0.13.4.dev | Development |
| | Basic Authorization | 0.13.4.dev | Development |
| | Export on iOS | 0.14.1.dev | Development |
| | URL Scheme (iOS) | 0.14.1.dev | Development |
| **Assets & Updates** | Geo Asset Settings | 0.11.0 | Stable |
| | AppCast Update Checker | 0.11.0 | Stable |
| | WinGet Release | 0.11.0 | Windows |
| **Advanced Options** | Memory Limit | 0.10.0 | Stable |
| | Auto Connect on Start | 0.11.0 | Desktop |
| | Desktop Shortcuts | 0.13.0.dev | Desktop |
| | Experimental Features Flag | 0.13.1.dev | Development |

**Sources:** [CHANGELOG.md:3-297]()

## Component Evolution Diagram

The following diagram shows how major system components evolved across versions:

```mermaid
graph LR
    subgraph "v0.10.0 - Foundation"
        RegionRouting["Region-based Routing"]
        LogsRedesign["Logs Page Redesign"]
        iOSInitial["iOS Implementation<br/>(Initial)"]
    end
    
    subgraph "v0.11.0 - Multi-Platform"
        ResponsiveUI["Responsive UI<br/>(All Platforms)"]
        ServiceModes["Service Modes<br/>(VPN/Proxy/System)"]
        SystemTray["System Tray Redesign"]
        GeoAssets["Geo Asset Settings"]
        AutoConnect["Auto Connect"]
        WinGet["WinGet Support"]
    end
    
    subgraph "v0.12.0 - Advanced Features"
        TLSTricks["TLS Tricks<br/>(Experimental)"]
        DynamicNotif["Dynamic Notifications<br/>(Android)"]
        AndroidTV["Android TV Support"]
        ResetOptions["Reset Config Options"]
    end
    
    subgraph "v0.13.x - Refinement"
        DesktopShortcuts["Desktop Shortcuts"]
        ExperimentalFlag["Experimental Features<br/>Flag"]
        UpdateAll["Update All<br/>Subscriptions"]
        BypassLAN["Bypass LAN"]
        DNSRouting["DNS Routing"]
    end
    
    subgraph "v0.14.x - iOS Beta"
        iOSBeta["iOS TestFlight Beta"]
        iOSExport["Export Config (iOS)"]
        iOSURLScheme["URL Scheme (iOS)"]
        ProfileRedesign["Profile Options<br/>Redesign"]
    end
    
    subgraph "v0.16.0.dev - Modern Features"
        Rebranding["App Rebranding<br/>to Hiddify"]
        WARP["Cloudflare WARP"]
        Mux["Mux Support"]
        VPNService["VPN Service<br/>(Windows/Linux)"]
        ConnectionInfo["Connection Info<br/>Display"]
        FluentIcons["Fluent UI Icons"]
    end
    
    RegionRouting --> ResponsiveUI
    LogsRedesign --> DynamicNotif
    iOSInitial --> iOSBeta
    
    ResponsiveUI --> TLSTricks
    ServiceModes --> VPNService
    SystemTray --> DesktopShortcuts
    
    TLSTricks --> WARP
    AndroidTV --> FluentIcons
    
    ExperimentalFlag --> WARP
    ExperimentalFlag --> Mux
    ProfileRedesign --> ConnectionInfo
```

**Sources:** [CHANGELOG.md:3-297]()

## Major Release Summaries

### Version 0.16.0.dev (February 2024) - Rebranding & Advanced Features

The most recent development release introduced significant branding changes and experimental features:

**Key Changes:**
- **Rebranding**: Application renamed from "Hiddify Next" to "Hiddify" with new icon
- **Cloudflare WARP**: Experimental integration ([CHANGELOG.md:10]())
- **Mux Support**: Experimental multiplexing feature ([CHANGELOG.md:9]())
- **VPN Service**: Windows and Linux VPN service circumventing administrator permission requirements ([CHANGELOG.md:14-15]())
- **Connection Info**: Active node name, speed, and IP address displayed on home page ([CHANGELOG.md:11-13]())
- **UI Improvements**: Fluent UI System Icons adoption, navigation flow redesign ([CHANGELOG.md:16-17]())
- **Haptic Feedback**: Added tactile response to user interactions ([CHANGELOG.md:18]())
- **Internationalization**: Chinese Taiwan and Japanese support added

**Bug Fixes:**
- TLS Tricks stability improvements ([CHANGELOG.md:25]())
- iOS logging fixes ([CHANGELOG.md:26]())
- Android service mode corrections ([CHANGELOG.md:27]())

**Sources:** [CHANGELOG.md:3-30]()

### Version 0.14.x (January 2024) - iOS Beta Launch

**0.14.0.dev - Initial iOS Beta**
- First TestFlight beta release for iOS ([CHANGELOG.md:53]())
- Contributions from GFWFighter and Amir Mohammadi ([CHANGELOG.md:54]())
- Spanish language support ([CHANGELOG.md:56]())
- Deep link fixes for Windows ([CHANGELOG.md:62]())

**0.14.1.dev - iOS Refinements**
- Redesigned profile options on mobile ([CHANGELOG.md:35]())
- Improved configuration parser ([CHANGELOG.md:36]())
- iOS-specific features: Export config JSON, URL scheme support, VPN profile reset ([CHANGELOG.md:37-39]())
- TLS Tricks crash fixes ([CHANGELOG.md:43]())

**Sources:** [CHANGELOG.md:31-66]()

### Version 0.13.x (December 2023 - January 2024) - Stability & Experimental Features

The 0.13.x series focused on stability improvements and introduced experimental feature management:

**0.13.6 - First Stable Release**
- Consolidated stable release of 0.13.x series ([CHANGELOG.md:68]())

**0.13.5.dev - Core Updates**
- sing-box updated to version 1.7.8 ([CHANGELOG.md:74]())
- Improved TLS Fragmentation ([CHANGELOG.md:75]())
- Enhanced v2ray config parser ([CHANGELOG.md:76]())

**0.13.4.dev - Subscription Management**
- "Update All Subscriptions" feature ([CHANGELOG.md:89-90]())
- Basic authorization support ([CHANGELOG.md:91]())
- Improved HTTP client for profile fetching ([CHANGELOG.md:92]())

**0.13.3.dev - Network Options**
- Bypass LAN option (Experimental) ([CHANGELOG.md:103]())
- Connection from LAN option (Experimental) ([CHANGELOG.md:104]())
- DNS Routing option ([CHANGELOG.md:105]())
- TLS Tricks section reorganization ([CHANGELOG.md:106]())

**0.13.1.dev - Experimental Management**
- Experimental feature flag in settings ([CHANGELOG.md:123]())
- Warning dialog for experimental features ([CHANGELOG.md:124]())

**0.13.0.dev - Desktop Enhancements**
- Desktop keyboard shortcuts ([CHANGELOG.md:136-140]())
  - `CTRL+V` / `CMD+V`: Add profile from clipboard
  - `CTRL+W` / `CMD+W`: Close window
  - `CTRL+Q` / `CMD+Q`: Quit application
  - `CMD+,`: Open settings (macOS)
- Android high refresh rate support ([CHANGELOG.md:141]())

**Sources:** [CHANGELOG.md:66-131]()

### Version 0.12.x (December 2023) - TLS Tricks & Android TV

**0.12.0 - TLS Features**
- **TLS Tricks**: Experimental feature including TLS fragments and Mixed SNI case ([CHANGELOG.md:186-187]())
- **Dynamic Notifications**: Active profile name and transfer speed shown in Android notification ([CHANGELOG.md:188-189]())
- **Android TV**: Basic D-pad support ([CHANGELOG.md:190]())
- **Geo Assets**: soffchen added to recommended assets ([CHANGELOG.md:191]())
- **Reset Options**: Ability to reset Config Options ([CHANGELOG.md:192]())
- **sing-box**: Updated to version 1.7.0 ([CHANGELOG.md:204]())

**0.12.1 - Bug Fixes**
- Android service mode fixes ([CHANGELOG.md:177]())
- Windows/Linux preferences initialization error fix ([CHANGELOG.md:178]())
- Android SDK version bump to 34 ([CHANGELOG.md:180]())

**0.12.2 - Core Update**
- sing-box updated to version 1.7.6 ([CHANGELOG.md:165]())
- App log improvements ([CHANGELOG.md:169]())

**0.12.3 - Minor Improvements**
- Version number in desktop window title ([CHANGELOG.md:153]())
- Afghanistan region with bypass rules ([CHANGELOG.md:154]())

**Sources:** [CHANGELOG.md:149-207]()

### Version 0.11.x (November 2023) - Multi-Platform Maturity

**0.11.0 - Major UI/UX Overhaul**
- **Responsive UI**: Complete responsiveness across all platforms ([CHANGELOG.md:218-219]())
- **Service Modes**: Simplified selection between VPN (TUN), System Proxy, and Proxy Only ([CHANGELOG.md:220-221]())
- **Share Functionality**: Export as JSON or share as QR code ([CHANGELOG.md:222-223]())
- **System Tray Redesign**: Simplified desktop system tray with mode selector ([CHANGELOG.md:224-225]())
- **Privilege Checks**: VPN (TUN) privilege validation on desktop ([CHANGELOG.md:226]())
- **Auto Connect**: Automatic connection on desktop startup ([CHANGELOG.md:227-228]())
- **AppCast Update Checker**: Reliable version checking mechanism ([CHANGELOG.md:229-230]())
- **Geo Asset Settings**: Update and select recommended providers ([CHANGELOG.md:231-232]())
- **WinGet Support**: Windows package manager integration ([CHANGELOG.md:233-234]())
- **sing-box**: Updated to version 1.7.0 ([CHANGELOG.md:237]())

**Bug Fixes:**
- Removed "execute config as is" option that caused crashes ([CHANGELOG.md:243]())

**Sources:** [CHANGELOG.md:208-255]()

### Version 0.10.0 (October 2023) - Foundation

The first documented stable release established core functionality:

- **Region-based Routing**: Iran, China, Russia region support with local IP/domain bypass ([CHANGELOG.md:260-261]())
- **Logs Redesign**: Pause stream, clear logs, improved delivery ([CHANGELOG.md:262-263]())
- **Proxy Display**: Selector outbound tags shown in proxies page ([CHANGELOG.md:264-265]())
- **Memory Limit**: Core memory usage control ([CHANGELOG.md:267-268]())
- **Initial iOS**: First iOS implementation by GFWFighter ([CHANGELOG.md:270]())
- **Terms & Privacy**: Legal documentation in about page ([CHANGELOG.md:272]())

**Sources:** [CHANGELOG.md:256-279]()

## Changelog Configuration

The project uses `gitchangelog` to automate changelog generation. The configuration filters commits based on patterns:

**Ignored Patterns** ([.gitchangelog.rc:7-17]()):
- `@minor`, `!minor`: Minor changes
- `@cosmetic`, `!cosmetic`: Cosmetic changes
- `@refactor`, `!refactor`: Refactoring commits
- `@wip`, `!wip`: Work-in-progress commits
- Package and development-specific changes
- Empty commit messages
- Release commits

**Tag Filter**: Only version tags matching semantic versioning pattern (`^v?[0-9]+\.[0-9]+(\.[0-9]+)?$`) are processed ([.gitchangelog.rc:5]())

**Output**: Changelog is generated using Mustache templates ([.gitchangelog.rc:2]())

**Sources:** [.gitchangelog.rc:1-17]()

## Release Links and Tags

All releases are tagged in the Git repository and published to GitHub Releases:

| Version | Tag | Release Date | Type |
|---------|-----|--------------|------|
| 0.16.0.dev | `v0.16.0.dev` | 2024-02-18 | Development |
| 0.14.1.dev | `v0.14.1.dev` | 2024-01-19 | Development |
| 0.14.0.dev | `v0.14.0.dev` | 2024-01-14 | Development |
| 0.13.6 | `v0.13.6` | 2024-01-07 | Stable |
| 0.13.5.dev | `v0.13.5.dev` | 2024-01-06 | Development |
| 0.13.4.dev | `v0.13.4.dev` | 2024-01-04 | Development |
| 0.13.3.dev | `v0.13.3.dev` | 2024-01-02 | Development |
| 0.13.2.dev | `v0.13.2.dev` | 2023-12-31 | Development |
| 0.13.1.dev | `v0.13.1.dev` | 2023-12-31 | Development |
| 0.13.0.dev | `v0.13.0.dev` | 2023-12-29 | Development |
| 0.12.3 | `v0.12.3` | 2023-12-28 | Stable |
| 0.12.2 | `v0.12.2` | 2023-12-23 | Stable |
| 0.12.1 | `v0.12.1` | 2023-12-21 | Stable |
| 0.12.0 | `v0.12.0` | 2023-12-20 | Stable |
| 0.11.1 | `v0.11.1` | 2023-11-19 | Stable |
| 0.11.0 | `v0.11.0` | 2023-11-19 | Stable |
| 0.10.0 | `v0.10.0` | 2023-10-27 | Stable |

Release tag links are maintained at the bottom of the CHANGELOG.md file ([CHANGELOG.md:281-297]()).

**Sources:** [CHANGELOG.md:281-297]()

## Contributor Recognition

The project has received significant contributions from the community. Major contributors across versions include:

| Contributor | Contributions | PRs |
|-------------|---------------|-----|
| [GFWFighter](https://github.com/GFWFighter) | iOS implementation | Multiple |
| [Amir Mohammadi](https://github.com/amirsaam) | iOS logs, URL scheme | #414, #343 |
| [solokot](https://github.com/solokot) | Russian localization | #155, #162, #169, #95 |
| [wldjdjsks (huajizhige)](https://github.com/huajizhige) | Chinese localization | #288, #137, #138, #165 |
| [betaxab](https://github.com/betaxab) | Chinese typography | #179 |
| [Nyar233](https://github.com/Nyar233) | Chinese localization | #113, #123 |
| [jomertix](https://github.com/jomertix) | Russian localization | #189, #164, #168 |
| [Hasan Karlı](https://github.com/hasankarli) | Turkish translations | #173 |
| [AvatarStark](https://github.com/AvatarStark) | Spanish language | #314 |
| [junlin03](https://github.com/junlin03) | Chinese Taiwan language | #410 |
| [kouhe3](https://github.com/kouhe3) | Chinese Taiwan language | #491 |
| [Kyōchikutō](https://github.com/kyochikuto) | TLS Fragmentation | hiddify-sing-box#12 |

Additional contributors include documentation improvements, build fixes, and minor localization corrections.

**Sources:** [CHANGELOG.md:20-254]()

## Development Status by Feature

Current feature maturity levels as of version 0.16.0.dev:

```mermaid
graph TB
    subgraph "Stable Features"
        AndroidStable["Android<br/>(Stable)"]
        DesktopStable["Windows/macOS/Linux<br/>(Stable)"]
        ProfileStable["Profile Management<br/>(Stable)"]
        RoutingStable["Region Routing<br/>(Stable)"]
        UIStable["Responsive UI<br/>(Stable)"]
    end
    
    subgraph "Beta Features"
        iOSBeta["iOS<br/>(TestFlight Beta)"]
        AndroidTVBeta["Android TV<br/>(Beta)"]
    end
    
    subgraph "Experimental Features"
        TLSTricksExp["TLS Tricks<br/>(Experimental)"]
        WARPExp["Cloudflare WARP<br/>(Experimental)"]
        MuxExp["Mux<br/>(Experimental)"]
        VPNServiceExp["VPN Service<br/>Windows/Linux<br/>(Experimental)"]
        BypassLANExp["Bypass LAN<br/>(Experimental)"]
    end
    
    subgraph "Development"
        DNSRoutingDev["DNS Routing<br/>(Development)"]
        ConnectionLANDev["Connection from LAN<br/>(Development)"]
    end
```

**Legend:**
- **Stable**: Production-ready, available in stable releases
- **Beta**: Publicly available for testing, minor issues expected
- **Experimental**: Available with experimental features flag, may have significant issues
- **Development**: Available only in development releases, under active development

**Sources:** [CHANGELOG.md:3-297]()

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/help/linux/Tutorial_For_HiddifyNext_Linux.desktop](.github/help/linux/Tutorial_For_HiddifyNext_Linux.desktop)
- [.github/help/mac-windows/Tutorial_For_HiddifyNext.url](.github/help/mac-windows/Tutorial_For_HiddifyNext.url)
- [.github/release_message.md](.github/release_message.md)
- [.github/workflows/add_signed_microsft.yml](.github/workflows/add_signed_microsft.yml)
- [README.md](README.md)
- [README_br.md](README_br.md)
- [README_cn.md](README_cn.md)
- [README_fa.md](README_fa.md)
- [README_ja.md](README_ja.md)
- [README_ru.md](README_ru.md)

</details>



This guide provides comprehensive information on how to contribute to the Hiddify app project. Whether you're interested in adding features, fixing bugs, improving documentation, or translating the app, this document will help you understand the contribution process and the project structure.

For information about using Hiddify as an end user, please refer to [Hiddify Overview](#1).

## Types of Contributions

Hiddify is a community-driven project that welcomes various types of contributions:

- **Code contributions**: Implementing new features, fixing bugs, improving performance
- **Bug reports**: Identifying and reporting issues
- **Feature requests**: Suggesting new functionalities or improvements
- **Documentation**: Improving or expanding project documentation
- **Translations**: Making Hiddify available in more languages
- **Testing**: Testing the application on different platforms and configurations

We especially appreciate help in these areas:
- Flutter development
- Go development
- iOS development (Swift)
- Android development (Kotlin)

## Getting Started

### Setting Up the Development Environment

#### Prerequisites

1. Install [Flutter](https://flutter.dev/docs/get-started/install) (version 3.13+ recommended)
2. Install an IDE like [Visual Studio Code](https://code.visualstudio.com/) with Flutter and Dart extensions
3. Clone the repository:
   ```shell
   git clone https://github.com/hiddify/hiddify-app.git
   cd hiddify-app
   ```

#### Platform-Specific Setup

The setup process varies depending on which platform(s) you're targeting:

| Platform | Requirements | Setup Steps |
|----------|--------------|------------|
| Android | Android Studio, Android SDK | Configure emulator or connect physical device |
| iOS | Mac with Xcode | Set up iOS simulator or device |
| Windows | Visual Studio with C++ workload | None |
| macOS | Xcode | None |
| Linux | Clang, GTK | Install required dependencies |

### Initial Build Setup

To prepare the development environment, run the appropriate make command for your target platform:

```shell
# For platform-specific preparation
make windows-prepare
make linux-prepare
make macos-prepare
make ios-prepare
make android-prepare

# Optional: Build libcore from source
make build-windows-libs
make build-linux-libs
make build-macos-libs
make build-ios-libs
make build-android-libs
```

Sources: [CONTRIBUTING.md:52-69]()

## Contribution Workflow

### Basic Contribution Flow

```mermaid
flowchart LR
    A["Find Issue"] --> B["Setup Environment"]
    B --> C["Create Branch"]
    C --> D["Make Changes"]
    D --> E["Test Changes"]
    E --> F["Create PR"]
    F --> G["Address Feedback"]
    G --> H["Merged!"]
```

Sources: [CONTRIBUTING.md:16-15](), [.github/ISSUE_TEMPLATE/bug_report.yaml:107-114]()

### Finding Issues to Work On

1. Search existing [issues and pull requests](https://github.com/hiddify/hiddify-app/issues) to avoid duplicate work
2. Look for issues labeled "good first issue" or "help wanted" if you're new to the project
3. For new features, open a feature request first to discuss with maintainers

### Creating Pull Requests

1. Create a feature or fix branch from the main branch
2. Make your changes following the project's code style
3. Test your changes thoroughly
4. Submit a pull request with a clear description of the changes

Sources: [CONTRIBUTING.md:24-29]()

## Project Architecture

Understanding the project's architecture will help you contribute effectively. Hiddify follows a layered architecture to separate concerns and provide a clean, maintainable codebase.

### High-Level Architecture

```mermaid
graph TD
    User["User"] --> UI["Flutter UI Layer"]
    UI --> Core["Core Management Layer"]
    Core --> Native["Native Platform Layer"]
    Native --> Libcore["sing-box libcore"]
    
    subgraph "Flutter UI Layer"
        HomeView["HomeView"] --- ProfilesView["ProfilesView"]
        HomeView --- SettingsView["SettingsView"]
        HomeView --- ProxiesView["ProxiesView"]
        ProfilesView --- ProfileForm["ProfileFormView"]
    end
    
    subgraph "Core Management Layer"
        ConnectionManager["ConnectionManager"] --- ProfilesRepository["ProfilesRepository"]
        ConnectionManager --- ConfigRepository["ConfigOptionsRepository"]
        ConnectionManager --- SingboxService["SingboxService"]
        SingboxService --- ProxyManager["ProxyManager"]
    end
    
    subgraph "Native Platform Layer"
        FFIService["FFIService (Desktop)"] --- PlatformService["PlatformService (Mobile)"]
        FFIService --- TunService["TunService"]
        PlatformService --- VPNService["VPNService"]
    end
```

Sources: [README.md:25-67]() 

### Flutter and Native Code Integration

The Hiddify app uses Flutter for the UI and business logic, with native code for platform-specific functionality. The integration between Flutter and native code is handled through FFI (Foreign Function Interface) on desktop platforms and platform channels on mobile platforms.

```mermaid
graph TD
    FlutterCode["Flutter UI & Logic"] --> SingboxManager["SingboxManager"]
    SingboxManager --> ServiceFactory["ServiceFactory"]
    
    subgraph "Platform Integration"
        FFIService["FFIService (Desktop)"]
        PlatformService["PlatformService (Mobile)"]
    end
    
    ServiceFactory --> FFIService
    ServiceFactory --> PlatformService
    
    FFIService --> SingboxFFI["Sing-box FFI Bindings"]
    PlatformService --> SingboxPlatformChannels["Sing-box Platform Channels"]
    
    SingboxFFI --> LibcoreDesktop["libcore (Desktop)"]
    SingboxPlatformChannels --> LibcoreMobile["libcore (Mobile)"]
```

Sources: [README.md:70-83](), [CONTRIBUTING.md:32-35]()

## Working with the Codebase

### Running the App

To run the app in development mode:

```shell
flutter run
```

To specify a device:

```shell
flutter run --device-id=DEVICE_ID
```

Find available devices with:

```shell
flutter devices
```

Sources: [CONTRIBUTING.md:74-92]()

### Building Release Versions

For release builds, use the appropriate make command:

```shell
make windows-release
make linux-release
make macos-release
make android-release
make ios-release
```

Sources: [CONTRIBUTING.md:98-103]()

### Continuous Integration and Deployment

The Hiddify app uses GitHub Actions for continuous integration and deployment. When you push changes to a branch or create a pull request, the CI workflow will automatically build and test your changes.

```mermaid
flowchart TD
    A["Code Changes"] --> B["Push to GitHub"]
    B --> C{"Event Type?"}
    C -->|"Pull Request"| D["CI Workflow"]
    C -->|"Tag Push"| E["Release Workflow"]
    
    D --> F["Build"]
    D --> G["Test"]
    
    E --> H["Build All Platforms"]
    H --> I["Create GitHub Release"]
    I --> J["Upload Artifacts"]
    
    J --> K["Android APK/AAB"]
    J --> L["Windows EXE/MSIX"]
    J --> M["macOS DMG/PKG"]
    J --> N["Linux AppImage/DEB/RPM"]
    J --> O["iOS IPA"]
```

Sources: [CHANGELOG.md:1-297](), [README.md:62-118]()

## Internationalization

Hiddify supports multiple languages. You can contribute to translations by editing the JSON files in `/assets/translations/` or using the [Inlang online editor](https://inlang.com/editor/github.com/hiddify/hiddify-next).

### Translation Process

1. Locate the translation files in the `/assets/translations/` directory
2. Edit existing translations or add new ones
3. Test your translations by running the app with the relevant locale
4. Submit a pull request with your changes

Sources: [README.md:132-140](), [README_fa.md:139-140](), [README_cn.md:136](), [README_ru.md:127](), [README_ja.md:143]()

## Submitting Bug Reports

When submitting bug reports, please provide as much detail as possible:

- Hiddify version
- Operating system and version
- Steps to reproduce the issue
- Expected behavior
- Actual behavior
- Screenshots or logs if applicable

Use the bug report template when creating a new issue.

Sources: [.github/ISSUE_TEMPLATE/bug_report.yaml:1-114]()

## Feature Requests

For feature requests, provide a clear description of the feature and explain what problem it solves. Use the feature request template when creating a new issue.

Sources: [.github/ISSUE_TEMPLATE/feature_request.yaml:1-15]()

## Communication and Support

For questions or discussions about development:

- Join the [Telegram Support Group](https://telegram.dog/hiddify_board)
- Email at [contribute@hiddify.com](mailto:contribute@hiddify.com)

For general updates, follow:
- [Telegram Channel](https://telegram.dog/hiddify)
- [YouTube](https://www.youtube.com/@hiddify)
- [Twitter](https://twitter.com/hiddify_com)

Sources: [README.md:167-181](), [CONTRIBUTING.md:106-122]()

## Code of Conduct

Please note that Hiddify has a Code of Conduct that all contributors are expected to follow. Make sure to read it before participating in the project.

Sources: [CONTRIBUTING.md:5]()

## Conclusion

Contributing to Hiddify is a great way to improve your skills and help create a better tool for internet freedom. Whether you're fixing a small bug or implementing a major feature, your contributions are valued and appreciated.

We look forward to your contributions!

Sources: [README.md:183-194](), [README_fa.md:183-194](), [README_cn.md:179-191](), [README_ru.md:171-182](), [README_ja.md:186-197]()