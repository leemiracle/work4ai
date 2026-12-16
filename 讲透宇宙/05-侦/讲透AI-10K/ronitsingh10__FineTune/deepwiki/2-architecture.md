<!-- source: DeepWiki mcp.deepwiki.com · repo ronitsingh10/FineTune · page 2 Architecture · fetched 2026-11-19 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FineTune/Audio/AudioEngine.swift](FineTune/Audio/AudioEngine.swift)
- [FineTune/Audio/ProcessTapController.swift](FineTune/Audio/ProcessTapController.swift)
- [FineTune/Views/MenuBarPopupView.swift](FineTune/Views/MenuBarPopupView.swift)

</details>



## Purpose and Scope

This document provides a high-level architectural overview of FineTune's design patterns, component relationships, and system organization. It describes how the major subsystems fit together and the key architectural decisions that enable per-application audio control on macOS.

For detailed information about specific components, see:
- System component interactions: [System Overview](#2.1)
- Real-time audio processing flow: [Audio Processing Pipeline](#2.2)
- Runtime and persistent state handling: [State Management](#2.3)
- Device discovery and monitoring: [Device Management](#2.4)
- Individual component implementations: [Core Components](#3)
- User interface architecture: [User Interface](#5)

---

## Layered Architecture

FineTune follows a layered architecture with clear separation of concerns across four primary layers:

```mermaid
graph TB
    subgraph "Presentation Layer"
        UI["MenuBarPopupView<br/>SwiftUI views with @Bindable"]
        AppRow["AppRowWithLevelPolling<br/>Per-app controls"]
        EQPanel["EQPanelView<br/>Equalizer interface"]
    end
    
    subgraph "Application Layer"
        Engine["AudioEngine<br/>@Observable @MainActor<br/>Central orchestrator"]
        VS["VolumeState<br/>@Observable @MainActor<br/>Runtime state"]
        SM["SettingsManager<br/>@Observable @MainActor<br/>Persistence"]
    end
    
    subgraph "Domain Layer"
        PTC["ProcessTapController<br/>Per-app audio processing"]
        EQProc["EQProcessor<br/>10-band equalizer"]
        APM["AudioProcessMonitor<br/>App lifecycle tracking"]
        ADM["AudioDeviceMonitor<br/>Device discovery"]
        DVM["DeviceVolumeMonitor<br/>Volume/mute monitoring"]
    end
    
    subgraph "Platform Layer"
        CA["Core Audio HAL<br/>Process taps, aggregate devices"]
        VDSP["Accelerate.framework<br/>vDSP biquad filters"]
        WS["NSWorkspace<br/>App metadata"]
    end
    
    UI --> Engine
    AppRow --> Engine
    EQPanel --> Engine
    
    Engine --> VS
    Engine --> SM
    Engine --> PTC
    Engine --> APM
    Engine --> ADM
    Engine --> DVM
    
    PTC --> EQProc
    EQProc --> VDSP
    
    APM --> WS
    ADM --> CA
    DVM --> CA
    PTC --> CA
```

**Sources:** [FineTune/Audio/AudioEngine.swift:1-365](), [FineTune/Views/MenuBarPopupView.swift:1-304](), [FineTune/Audio/ProcessTapController.swift:1-1031]()

### Layer Responsibilities

| Layer | Responsibility | Key Components | Thread Safety |
|-------|---------------|----------------|---------------|
| **Presentation** | User interface, data binding, event handling | `MenuBarPopupView`, `AppRow`, `EQPanelView` | `@MainActor` |
| **Application** | Business logic orchestration, state coordination | `AudioEngine`, `VolumeState`, `SettingsManager` | `@MainActor` with `@Observable` |
| **Domain** | Audio processing, system monitoring, tap management | `ProcessTapController`, monitoring services, EQ system | Mixed: main thread + RT callbacks |
| **Platform** | macOS system APIs, hardware abstraction | Core Audio HAL, Accelerate, NSWorkspace | Platform-dependent |

**Sources:** [FineTune/Audio/AudioEngine.swift:7-9](), [FineTune/Views/MenuBarPopupView.swift:4-6]()

---

## Core Architectural Patterns

### Observable State Pattern

FineTune uses Swift's `@Observable` macro for reactive state management throughout the application layer:

```mermaid
graph LR
    UI["MenuBarPopupView<br/>@Bindable bindings"]
    Engine["AudioEngine<br/>@Observable @MainActor"]
    DVM["DeviceVolumeMonitor<br/>@Observable @MainActor"]
    VS["VolumeState<br/>@Observable @MainActor"]
    SM["SettingsManager<br/>@Observable @MainActor"]
    
    UI -->|binds to| Engine
    UI -->|binds to| DVM
    Engine -->|owns| VS
    Engine -->|owns| SM
    
    Engine -.->|@Observable triggers<br/>SwiftUI updates| UI
    DVM -.->|@Observable triggers<br/>SwiftUI updates| UI
```

All state mutations occur on the main actor, ensuring thread-safe UI updates. The `@Observable` macro provides automatic change tracking without manual `@Published` annotations.

**Sources:** [FineTune/Audio/AudioEngine.swift:7-9](), [FineTune/Views/MenuBarPopupView.swift:5-6](), [FineTune/Audio/SettingsManager.swift]()

### Dictionary-Based Tap Management

`AudioEngine` maintains a dictionary mapping process IDs to `ProcessTapController` instances:

```mermaid
graph TB
    Engine["AudioEngine.taps<br/>Dictionary<pid_t, ProcessTapController>"]
    
    subgraph "Active Applications"
        Music["Music.app<br/>pid: 1234"]
        Spotify["Spotify.app<br/>pid: 5678"]
        Chrome["Chrome.app<br/>pid: 9012"]
    end
    
    subgraph "ProcessTapController Instances"
        PTC1["ProcessTapController<br/>Music.app"]
        PTC2["ProcessTapController<br/>Spotify.app"]
        PTC3["ProcessTapController<br/>Chrome.app"]
    end
    
    Music -->|"taps[1234]"| PTC1
    Spotify -->|"taps[5678]"| PTC2
    Chrome -->|"taps[9012]"| PTC3
    
    Engine --> PTC1
    Engine --> PTC2
    Engine --> PTC3
```

This architecture enables O(1) lookup for audio processing operations and independent lifecycle management per application.

**Sources:** [FineTune/Audio/AudioEngine.swift:16]()

### Dual-Keyed State Architecture

FineTune uses a dual-keyed approach for state management:
- **Runtime keys:** Process IDs (`pid_t`) for active tap management
- **Persistence keys:** Bundle identifiers (`String`) for long-term storage

```mermaid
graph LR
    subgraph "Runtime State - VolumeState"
        RV["volumes: [pid_t: Float]"]
        RM["mutes: [pid_t: Bool]"]
        Map["pidToIdentifier: [pid_t: String]"]
    end
    
    subgraph "Persistent State - SettingsManager"
        PV["appVolumes: [String: Float]"]
        PM["appMutes: [String: Bool]"]
        PR["appDeviceRouting: [String: String]"]
        PEQ["appEQSettings: [String: EQSettings]"]
    end
    
    Map -->|bridges| PV
    Map -->|bridges| PM
    Map -->|bridges| PR
    Map -->|bridges| PEQ
    
    RV -.->|persist via| PV
    RM -.->|persist via| PM
```

This design allows tracking individual process instances at runtime while persisting settings at the application level across launches.

**Sources:** [FineTune/State/VolumeState.swift](), [FineTune/Audio/SettingsManager.swift]()

---

## Component Communication Patterns

### Callback-Based Monitoring

The monitoring services use closure-based callbacks to notify `AudioEngine` of system changes:

```mermaid
sequenceDiagram
    participant APM as AudioProcessMonitor
    participant ADM as AudioDeviceMonitor
    participant DVM as DeviceVolumeMonitor
    participant Engine as AudioEngine
    
    Note over Engine: init() sets up callbacks
    Engine->>APM: onAppsChanged = closure
    Engine->>ADM: onDeviceDisconnected = closure
    Engine->>DVM: onVolumeChanged = closure
    Engine->>DVM: onMuteChanged = closure
    
    Note over APM: Detects new audio app
    APM->>Engine: onAppsChanged([apps])
    activate Engine
    Engine->>Engine: cleanupStaleTaps()
    Engine->>Engine: applyPersistedSettings()
    deactivate Engine
    
    Note over ADM: Device unplugged
    ADM->>Engine: onDeviceDisconnected(uid, name)
    activate Engine
    Engine->>Engine: handleDeviceDisconnected()
    Engine->>Engine: switchDevice(fallback)
    deactivate Engine
```

**Sources:** [FineTune/Audio/AudioEngine.swift:62-69](), [FineTune/Audio/AudioEngine.swift:41-60]()

### Direct Method Invocation

UI components invoke methods on `AudioEngine` for user-initiated actions:

```mermaid
sequenceDiagram
    participant UI as MenuBarPopupView
    participant Engine as AudioEngine
    participant PTC as ProcessTapController
    participant VS as VolumeState
    participant SM as SettingsManager
    
    UI->>Engine: setVolume(app, 0.75)
    activate Engine
    Engine->>VS: setVolume(pid, 0.75, bundleID)
    activate VS
    VS->>SM: scheduleSave()
    deactivate VS
    Engine->>PTC: tap.volume = 0.75
    deactivate Engine
    
    UI->>Engine: setDevice(app, deviceUID)
    activate Engine
    Engine->>SM: setDeviceRouting(bundleID, deviceUID)
    Engine->>PTC: switchDevice(deviceUID)
    deactivate Engine
```

**Sources:** [FineTune/Audio/AudioEngine.swift:112-118](), [FineTune/Audio/AudioEngine.swift:145-170](), [FineTune/Views/MenuBarPopupView.swift:171-178]()

---

## Threading Model

FineTune employs a mixed threading model with strict isolation between UI/logic threads and real-time audio callbacks:

```mermaid
graph TB
    subgraph "Main Actor - Main Thread"
        UI["UI Components<br/>@MainActor"]
        Engine["AudioEngine<br/>@MainActor @Observable"]
        VS["VolumeState<br/>@MainActor"]
        SM["SettingsManager<br/>@MainActor"]
        Monitors["Monitoring Services<br/>@MainActor"]
    end
    
    subgraph "Background Queue - DispatchQueue.global"
        Teardown["Tap Teardown<br/>AudioDeviceDestroyIOProcID"]
        IO["File I/O<br/>settings.json writes"]
    end
    
    subgraph "Core Audio HAL Thread - RT Priority"
        Primary["processAudio()<br/>Primary tap callback"]
        Secondary["processAudioSecondary()<br/>Secondary tap callback"]
    end
    
    subgraph "Atomic Memory - Lock-Free"
        Volume["_volume: Float"]
        Mute["_isMuted: Bool"]
        Crossfade["_crossfadeProgress: Float"]
        Peak["_peakLevel: Float"]
    end
    
    Engine -->|schedules| Teardown
    SM -->|schedules| IO
    
    Engine -.->|atomic write| Volume
    Engine -.->|atomic write| Mute
    Primary -.->|atomic read| Volume
    Primary -.->|atomic read| Mute
    Primary -.->|atomic write| Peak
    Secondary -.->|atomic write| Crossfade
    Primary -.->|atomic read| Crossfade
```

### Thread Safety Guarantees

| Component | Thread Model | Synchronization |
|-----------|--------------|-----------------|
| `AudioEngine`, `VolumeState`, `SettingsManager` | `@MainActor` | Swift concurrency |
| `ProcessTapController.volume`, `isMuted` | Atomic float/bool | `nonisolated(unsafe)` with atomic guarantees |
| `processAudio()`, `processAudioSecondary()` | Core Audio HAL I/O thread | Lock-free, no allocations |
| `invalidate()` teardown | `DispatchQueue.global(qos: .utility)` | Async to avoid blocking main thread |

**Sources:** [FineTune/Audio/ProcessTapController.swift:29-67](), [FineTune/Audio/ProcessTapController.swift:708-825](), [FineTune/Audio/ProcessTapController.swift:998-1022]()

### Real-Time Safety Constraints

The audio callbacks in `ProcessTapController` adhere to strict real-time safety rules:

**Prohibited Operations (RT-unsafe):**
- Memory allocation (`malloc`, `Array.append`, `String` operations)
- Mutex/lock acquisition
- Objective-C messaging
- Logging functions (`print`, `Logger.log`)
- File/network I/O

**Permitted Operations (RT-safe):**
- Atomic float/bool reads (aligned memory)
- Simple arithmetic and math functions
- `memset` for buffer zeroing
- `vDSP_biquad` processing (pre-allocated)

**Sources:** [FineTune/Audio/ProcessTapController.swift:708-718]()

---

## Data Flow Architecture

### Volume Control Flow

```mermaid
flowchart TB
    User["User adjusts slider<br/>in MenuBarPopupView"]
    
    User -->|"setVolume(app, 0.75)"| Engine["AudioEngine"]
    
    Engine -->|"setVolume(pid, 0.75, bundleID)"| VS["VolumeState"]
    VS -->|"volumes[pid] = 0.75"| Runtime["Runtime State<br/>Dictionary"]
    VS -->|"scheduleSave()"| SM["SettingsManager"]
    
    Engine -->|"ensureTapExists()"| Check{Tap exists?}
    Check -->|No| Create["ProcessTapController.init()<br/>activate()"]
    Check -->|Yes| Existing["Existing tap"]
    
    Create --> Apply
    Existing --> Apply["Engine: tap.volume = 0.75"]
    
    Apply -->|"Atomic write to _volume"| PTC["ProcessTapController"]
    
    SM -.->|"Debounced 500ms"| Disk["settings.json"]
    
    PTC -->|"Read _volume in RT callback"| Audio["processAudio()<br/>HAL I/O Thread"]
    Audio -->|"Apply gain: sample * volume"| Output["Audio output"]
```

**Sources:** [FineTune/Audio/AudioEngine.swift:112-118](), [FineTune/State/VolumeState.swift](), [FineTune/Audio/ProcessTapController.swift:719-825]()

### Device Switching Flow

```mermaid
flowchart TB
    User["User selects new device<br/>from picker"]
    
    User -->|"setDevice(app, newUID)"| Engine["AudioEngine"]
    
    Engine -->|"appDeviceRouting[pid] = newUID"| Route["Routing State<br/>Dictionary"]
    Engine -->|"setDeviceRouting(bundleID, newUID)"| SM["SettingsManager"]
    
    Engine -->|"tap.switchDevice(newUID)"| PTC["ProcessTapController"]
    
    PTC -->|"Try crossfade path"| Crossfade{Can crossfade?}
    
    Crossfade -->|Yes| XF["performCrossfadeSwitch()"]
    Crossfade -->|No| Fallback["performDestructiveDeviceSwitch()"]
    
    XF -->|"1. createSecondaryTap()"| SecTap["Secondary Tap<br/>+ Aggregate Device"]
    SecTap -->|"2. Wait warmup<br/>(50-300ms)"| Warmup["Secondary HAL I/O<br/>thread starts"]
    Warmup -->|"3. Both taps process audio"| Fade["Equal-power crossfade<br/>50ms duration"]
    Fade -->|"4. destroyPrimaryTap()"| Destroy["Cleanup old resources"]
    Destroy -->|"5. promoteSecondaryToPrimary()"| Complete["Switch complete"]
    
    Fallback -->|"1. forceSilence = true"| Silence["Output zeros"]
    Silence -->|"2. destroy + recreate"| NewTap["New tap on new device"]
    NewTap -->|"3. Gradual fade-in"| Complete
    
    SM -.->|"Persist routing"| Disk["settings.json"]
```

**Sources:** [FineTune/Audio/AudioEngine.swift:145-170](), [FineTune/Audio/ProcessTapController.swift:242-274](), [FineTune/Audio/ProcessTapController.swift:276-390]()

### EQ Settings Flow

```mermaid
flowchart TB
    User["User adjusts EQ slider<br/>or selects preset"]
    
    User -->|"onEQChange(settings)"| AppRow["AppRowWithLevelPolling"]
    AppRow -->|"callback"| Menu["MenuBarPopupView"]
    Menu -->|"setEQSettings(settings, app)"| Engine["AudioEngine"]
    
    Engine -->|"tap.updateEQSettings(settings)"| PTC["ProcessTapController"]
    Engine -->|"setEQSettings(settings, bundleID)"| SM["SettingsManager"]
    
    PTC -->|"eqProcessor.updateSettings()"| EQProc["EQProcessor"]
    
    EQProc -->|"1. Calculate coefficients"| BM["BiquadMath<br/>calcBiquadCoeffs()"]
    BM -->|"2. 50 coefficients<br/>(5 per band × 10)"| Coeffs["Coefficient Array<br/>Float array"]
    
    Coeffs -->|"3. vDSP_biquad_CreateSetup()"| Setup["vDSP_biquad_Setup<br/>Accelerate framework"]
    Setup -->|"4. Atomic pointer swap<br/>on background queue"| Swap["New setup active<br/>Old setup delayed destroy"]
    
    Swap -.->|"RT-safe read in audio callback"| Audio["processAudio()<br/>eqProcessor.process()"]
    Audio -->|"Apply 10-band EQ"| Output["Filtered audio output"]
    
    SM -.->|"Debounced persist"| Disk["settings.json"]
```

**Sources:** [FineTune/Audio/AudioEngine.swift:134-143](), [FineTune/Audio/ProcessTapController.swift:103-106](), [FineTune/Audio/EQProcessor.swift]()

---

## Initialization Sequence

The application startup follows a carefully ordered dependency chain to prevent race conditions:

```mermaid
sequenceDiagram
    participant App as FineTuneApp<br/>@main
    participant SM as SettingsManager
    participant Engine as AudioEngine
    participant APM as AudioProcessMonitor
    participant ADM as AudioDeviceMonitor
    participant DVM as DeviceVolumeMonitor
    participant VS as VolumeState
    
    Note over App: Application launch
    App->>SM: init()
    Note over SM: Load settings.json
    
    App->>Engine: init(settingsManager)
    activate Engine
    Engine->>VS: init(settingsManager)
    Engine->>APM: init()
    Engine->>ADM: init()
    Engine->>DVM: init(deviceMonitor)
    
    Engine->>Engine: Task @MainActor
    Note over Engine: Async initialization
    
    Engine->>APM: start()
    Note over APM: Begin monitoring processes
    
    Engine->>ADM: start()
    Note over ADM: Populate device list
    
    Engine->>DVM: start()
    Note over DVM: AFTER devices loaded
    
    Engine->>Engine: Setup callbacks
    Note over Engine: onVolumeChanged,<br/>onMuteChanged,<br/>onAppsChanged,<br/>onDeviceDisconnected
    
    Engine->>Engine: applyPersistedSettings()
    Note over Engine: For each active app:<br/>1. Load device routing<br/>2. Create tap<br/>3. Apply volume/mute/EQ
    deactivate Engine
    
    App->>App: requestAuthorization(UNUserNotificationCenter)
    App->>App: Register termination observer
```

**Key Ordering Constraints:**

1. `SettingsManager` must initialize before `AudioEngine` (dependency injection)
2. `AudioDeviceMonitor.start()` must complete before `DeviceVolumeMonitor.start()` to avoid reading volumes for non-existent devices
3. `applyPersistedSettings()` must run after all monitors started to ensure device availability

**Sources:** [FineTune/FineTuneApp.swift](), [FineTune/Audio/AudioEngine.swift:26-73]()

---

## Error Handling Strategy

FineTune uses a layered error handling approach:

| Layer | Strategy | Recovery |
|-------|----------|----------|
| **Core Audio Operations** | Throw `NSError` with `OSStatus` codes | Logged, user notified via notification |
| **Device Switching** | Try crossfade, fallback to destructive | Automatic fallback, state preserved |
| **Tap Creation** | Throw on failure, log error | Retry on next `applyPersistedSettings()` call |
| **Settings Persistence** | Graceful degradation | Write to memory, retry on next save |

### Device Disconnection Handling

When an output device is unplugged, the system automatically reroutes affected applications:

1. `AudioDeviceMonitor` detects disconnection via `AudioObjectPropertyListener`
2. `onDeviceDisconnected` callback fires with device UID
3. `AudioEngine.handleDeviceDisconnected()` switches all affected taps to fallback device (macOS default or first available)
4. User notification displays which apps were switched

**Sources:** [FineTune/Audio/AudioEngine.swift:251-301]()

---

## Key Design Decisions

### Always-On Tap Strategy

FineTune creates taps immediately when audio apps are detected, rather than lazily on first user interaction. This ensures:
- No audio dropout when user first adjusts volume
- Persistent EQ application without manual activation
- Consistent VU meter availability

**Trade-off:** Slightly higher resource usage, but eliminates user-visible latency.

**Sources:** [FineTune/Audio/AudioEngine.swift:204-205]()

### Dual-Tap Crossfade

Device switching uses two simultaneous process taps during transitions:
- **Primary tap:** Fades out using `cos(π/2 * progress)`
- **Secondary tap:** Fades in using `sin(π/2 * progress)`
- **Duration:** 50ms (configurable via `FineTuneCrossfadeDuration`)

This prevents audio from leaking to the system default output during switches, which would occur with a destroy-then-create approach.

**Sources:** [FineTune/Audio/ProcessTapController.swift:276-390](), [FineTune/Audio/ProcessTapController.swift:708-825]()

### Sample-Accurate Timing

The secondary tap callback owns crossfade timing via sample counting rather than wall-clock time:

```
progress = samplesProcessed / totalSamples
```

This ensures frame-accurate transitions regardless of buffer size variations or system load.

**Sources:** [FineTune/Audio/ProcessTapController.swift:127-131](), [FineTune/Audio/ProcessTapController.swift:862-887]()

### Lock-Free Audio Path

All audio callback operations use atomic memory access (aligned Float32/Bool reads) instead of locks, satisfying Core Audio's strict real-time requirements. Slightly stale values (e.g., volume changes lagging by one buffer) are acceptable for user-facing audio controls.

**Sources:** [FineTune/Audio/ProcessTapController.swift:29-46]()

---

This architectural foundation enables FineTune to provide seamless per-application audio control with sub-millisecond latency, glitch-free device switching, and real-time EQ processing on macOS.

---

