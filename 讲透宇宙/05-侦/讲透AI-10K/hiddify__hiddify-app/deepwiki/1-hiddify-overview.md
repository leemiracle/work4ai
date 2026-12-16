<!-- source: DeepWiki mcp.deepwiki.com · repo hiddify/hiddify-app · page 1 Hiddify Overview · fetched 2026-11-19 -->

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

