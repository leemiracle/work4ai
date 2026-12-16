<!-- source: DeepWiki mcp.deepwiki.com · repo hiddify/hiddify-app · page 4 Core Features · fetched 2026-11-19 -->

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

