<!-- source: DeepWiki mcp.deepwiki.com · repo hiddify/hiddify-app · page 2 Architecture · fetched 2026-11-19 -->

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

