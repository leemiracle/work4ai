# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/icon.png](assets/icon.png)

</details>



## Purpose and Scope

FineTune is a macOS menu bar application that provides per-application audio control, allowing users to independently manage volume, output device routing, and equalization for each running application. This document introduces the application's purpose, key capabilities, system requirements, and high-level technical approach.

For detailed architectural patterns and component interactions, see [Architecture](#2). For specific implementation details of core components, see [Core Components](#3).

**Sources:** [README.md:1-56]()

## Problem Statement

macOS does not provide native per-application audio control. Users cannot:
- Set different volume levels for individual applications
- Route specific applications to different output devices (e.g., music to speakers, video calls to headphones)
- Apply audio processing (EQ, volume boost) to individual applications

FineTune addresses these limitations by intercepting audio streams at the application level before they reach the system mixer.

**Sources:** [README.md:32-34]()

## Key Features

FineTune provides the following capabilities:

| Feature | Description |
|---------|-------------|
| **Per-Application Volume** | Independent volume control (0-200%) with soft limiting for each application |
| **Per-Application Mute** | Instant mute toggle without affecting other applications |
| **Device Routing** | Route individual applications to specific output devices |
| **10-Band Equalizer** | Graphic EQ with 20 presets across 5 categories (Acoustic, Bass Boost, Classical, Electronic, Speech) |
| **Real-Time VU Meters** | Visual feedback of audio levels with peak hold and decay |
| **Volume Boost** | Amplify audio up to 200% with soft limiting to prevent clipping |
| **Seamless Device Switching** | Crossfade-based switching prevents audio dropout during device changes |
| **Application Focus** | Click application icons to bring them to the foreground |
| **Persistent Settings** | All configurations automatically saved and restored across restarts |

**Sources:** [README.md:15-25]()

## System Requirements

- **Operating System:** macOS 14.0 (Sonoma) or later
- **Permissions:** Audio capture permission (requested on first launch)
- **Hardware:** Any Mac supporting macOS 14.0+

The application uses Core Audio process taps, which require explicit permission to access application audio streams.

**Sources:** [README.md:37-39]()

## High-Level Architecture

```mermaid
graph TB
    subgraph "Application Entry"
        App["FineTuneApp<br/>@main entry point"]
        UI["MenuBarPopupView<br/>SwiftUI menu bar UI"]
    end
    
    subgraph "Core Audio Engine"
        Engine["AudioEngine<br/>Central orchestrator<br/>@Observable @MainActor"]
        PTC["ProcessTapController<br/>Per-app audio processing"]
    end
    
    subgraph "Monitoring Services"
        APM["AudioProcessMonitor<br/>Tracks running applications"]
        ADM["AudioDeviceMonitor<br/>Discovers output devices"]
        DVM["DeviceVolumeMonitor<br/>System volume/mute states"]
    end
    
    subgraph "Audio Processing"
        EQ["EQProcessor<br/>10-band biquad filters"]
        Tap["Core Audio Process Tap<br/>Stream interception"]
        Agg["Aggregate Device<br/>Output routing"]
    end
    
    subgraph "Persistence"
        Settings["SettingsManager<br/>JSON-based storage"]
        VS["VolumeState<br/>Runtime state"]
    end
    
    App --> UI
    App --> Engine
    UI --> Engine
    UI --> DVM
    
    Engine --> PTC
    Engine --> APM
    Engine --> ADM
    Engine --> DVM
    Engine --> Settings
    Engine --> VS
    
    PTC --> EQ
    PTC --> Tap
    PTC --> Agg
    
    VS --> Settings
```

**Component Roles:**

- **`FineTuneApp`**: Application entry point, manages lifecycle and termination handling
- **`MenuBarPopupView`**: Primary user interface displayed from the menu bar
- **`AudioEngine`**: Central coordinator that manages `ProcessTapController` instances and system state
- **`ProcessTapController`**: Per-application audio processor, one instance per controlled application
- **`AudioProcessMonitor`**: Observes running applications with audio output
- **`AudioDeviceMonitor`**: Discovers and tracks available audio output devices
- **`DeviceVolumeMonitor`**: Monitors system-level device volumes and mute states
- **`EQProcessor`**: Real-time 10-band graphic equalizer using biquad filters
- **`SettingsManager`**: Persists settings to JSON with debounced writes
- **`VolumeState`**: Runtime state mapping process IDs to volume/mute settings

**Sources:** [README.md:27-29]()

## Technical Approach

FineTune uses **Core Audio process taps** to intercept audio streams before they reach the system mixer:

```mermaid
sequenceDiagram
    participant App as "Application<br/>(Music.app, Spotify, etc.)"
    participant Tap as "Process Tap<br/>(Core Audio)"
    participant PTC as "ProcessTapController"
    participant Device as "Output Device<br/>(Speakers, Headphones)"
    
    App->>Tap: "Audio stream"
    Note over Tap: "HAL I/O thread"
    Tap->>PTC: "Audio callback<br/>(real-time safe)"
    
    PTC->>PTC: "Volume adjustment<br/>Mute check<br/>EQ processing<br/>Soft limiting"
    
    PTC->>Device: "Processed audio<br/>(via aggregate device)"
```

**Process Flow:**

1. **Stream Interception**: Core Audio process taps capture audio output from individual applications before system mixing
2. **Real-Time Processing**: Audio callbacks execute on the HAL I/O thread with strict real-time safety requirements
3. **Signal Chain**: Audio passes through volume adjustment → crossfade → EQ → soft limiting
4. **Device Routing**: Aggregate devices route processed audio to user-selected output devices

This approach enables per-application control without requiring applications to implement special support or APIs.

**Sources:** [README.md:27-29]()

## Feature-to-Component Mapping

The following table maps user-facing features to their primary implementing components:

| Feature | Primary Component | Supporting Components |
|---------|-------------------|----------------------|
| Per-app volume control | `ProcessTapController` | `AudioEngine`, `VolumeState` |
| Per-device volume control | `DeviceVolumeMonitor` | `AudioDeviceMonitor` |
| Device routing | `ProcessTapController` (aggregate devices) | `AudioEngine`, `AudioDeviceMonitor` |
| 10-band EQ | `EQProcessor` | `BiquadMath`, `ProcessTapController` |
| VU meters | `ProcessTapController` (peak tracking) | `VUMeterView`, `AppRowWithLevelPolling` |
| Volume boost | `ProcessTapController` (soft limiter) | - |
| Seamless device switching | `ProcessTapController` (dual-tap crossfade) | `AudioEngine` |
| Settings persistence | `SettingsManager` | `VolumeState` |

**Sources:** [README.md:15-25]()

## Application Lifecycle Overview

```mermaid
graph LR
    Launch["App Launch"] --> Init["Initialize<br/>SettingsManager<br/>AudioEngine"]
    Init --> Monitors["Start Monitors<br/>APM, ADM, DVM"]
    Monitors --> Apply["Apply Persisted<br/>Settings"]
    Apply --> Active["Active State<br/>Monitor changes<br/>Process audio"]
    Active --> Quit["App Quit"]
    Quit --> Flush["Flush Settings<br/>Stop Engine"]
```

1. **Launch**: `FineTuneApp` initializes with `SettingsManager` and `AudioEngine`
2. **Monitoring**: Monitoring services start tracking applications and devices
3. **Settings Application**: Persisted settings applied to active applications
4. **Active State**: Continuous monitoring and audio processing
5. **Termination**: Settings flushed synchronously before exit

For detailed lifecycle documentation, see [Application Lifecycle](#6).

**Sources:** [README.md:1-56]()

## Next Steps

- **Architecture Details**: See [Architecture](#2) for component relationships and design patterns
- **Core Components**: See [Core Components](#3) for implementation details of `AudioEngine`, `ProcessTapController`, and other key classes
- **User Interface**: See [User Interface](#5) for SwiftUI components and interaction patterns
- **Build and Deploy**: See [Build & Release](#6.2) for build instructions and release workflow

---

# Page: Architecture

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

# Page: System Overview

# System Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [FineTune/Audio/AudioEngine.swift](FineTune/Audio/AudioEngine.swift)
- [FineTune/Audio/ProcessTapController.swift](FineTune/Audio/ProcessTapController.swift)
- [FineTune/FineTuneApp.swift](FineTune/FineTuneApp.swift)

</details>



## Purpose and Scope

This document describes the high-level architecture of FineTune's major components and how they interact to provide per-application audio control on macOS. It covers the layered structure, initialization sequence, and primary data flows between components.

For detailed information about specific subsystems, see:
- Audio processing pipeline details: [Audio Processing Pipeline](#2.2)
- State persistence and dual-keyed architecture: [State Management](#2.3)
- Device discovery and monitoring: [Device Management](#2.4)
- Individual component implementation: [Core Components](#3)

**Sources:** [Diagrams provided in context]()

---

## Architectural Layers

FineTune follows a layered architecture with clear separation of concerns:

```mermaid
graph TB
    subgraph Layer1["Application Layer"]
        FineTuneApp["FineTuneApp<br/>Entry Point"]
        MenuBarPopupView["MenuBarPopupView<br/>Primary UI"]
    end
    
    subgraph Layer2["Orchestration Layer"]
        AudioEngine["AudioEngine<br/>@Observable @MainActor<br/>Central Coordinator"]
    end
    
    subgraph Layer3["Audio Processing Layer"]
        ProcessTapController["ProcessTapController<br/>Per-App Audio Interception"]
        EQProcessor["EQProcessor<br/>10-Band Equalizer"]
    end
    
    subgraph Layer4["Monitoring Layer"]
        AudioProcessMonitor["AudioProcessMonitor<br/>Active App Discovery"]
        AudioDeviceMonitor["AudioDeviceMonitor<br/>Device Discovery"]
        DeviceVolumeMonitor["DeviceVolumeMonitor<br/>Volume/Mute Tracking"]
    end
    
    subgraph Layer5["State Layer"]
        VolumeState["VolumeState<br/>@Observable @MainActor<br/>Runtime State"]
        SettingsManager["SettingsManager<br/>@Observable @MainActor<br/>Persistent Storage"]
    end
    
    subgraph Layer6["macOS Integration"]
        CoreAudio["Core Audio HAL<br/>Process Taps<br/>Aggregate Devices"]
    end
    
    FineTuneApp --> MenuBarPopupView
    FineTuneApp --> AudioEngine
    MenuBarPopupView --> AudioEngine
    
    AudioEngine --> ProcessTapController
    AudioEngine --> AudioProcessMonitor
    AudioEngine --> AudioDeviceMonitor
    AudioEngine --> DeviceVolumeMonitor
    AudioEngine --> VolumeState
    AudioEngine --> SettingsManager
    
    ProcessTapController --> EQProcessor
    ProcessTapController --> CoreAudio
    
    AudioDeviceMonitor --> CoreAudio
    DeviceVolumeMonitor --> AudioDeviceMonitor
    DeviceVolumeMonitor --> CoreAudio
    
    VolumeState --> SettingsManager
    SettingsManager --> Disk["settings.json"]
```

**Sources:** [FineTune/FineTuneApp.swift:1-50](), [FineTune/Audio/AudioEngine.swift:1-364](), [FineTune/Audio/ProcessTapController.swift:1-1030]()

---

## Core Component Responsibilities

| Component | File | Responsibility |
|-----------|------|----------------|
| `FineTuneApp` | [FineTune/FineTuneApp.swift]() | Application entry point, dependency injection, termination handling |
| `AudioEngine` | [FineTune/Audio/AudioEngine.swift]() | Central orchestrator managing `taps` dictionary (`pid_t → ProcessTapController`), device routing, settings application |
| `ProcessTapController` | [FineTune/Audio/ProcessTapController.swift]() | Per-app audio interception using Core Audio process taps, real-time processing, crossfade device switching |
| `MenuBarPopupView` | [FineTune/UI/MenuBarPopupView.swift]() | SwiftUI menu bar interface bound to `AudioEngine` via `@Observable` |
| `AudioProcessMonitor` | [FineTune/Monitoring/AudioProcessMonitor.swift]() | Discovers audio-producing applications, provides `activeApps: [AudioApp]` |
| `AudioDeviceMonitor` | [FineTune/Monitoring/AudioDeviceMonitor.swift]() | Discovers output devices, O(1) lookup via `device(for: String)`, tracks connections/disconnections |
| `DeviceVolumeMonitor` | [FineTune/Monitoring/DeviceVolumeMonitor.swift]() | Monitors device volumes and mute states, handles default device changes |
| `VolumeState` | [FineTune/State/VolumeState.swift]() | Runtime volume/mute state mapping PIDs to identifiers for persistence |
| `SettingsManager` | [FineTune/State/SettingsManager.swift]() | JSON-based persistence with 500ms debounced writes, synchronous flush on quit |
| `EQProcessor` | [FineTune/Audio/EQProcessor.swift]() | RT-safe 10-band graphic equalizer using vDSP biquad filters |

**Sources:** [FineTune/FineTuneApp.swift:1-50](), [FineTune/Audio/AudioEngine.swift:1-364](), [FineTune/Audio/ProcessTapController.swift:1-1030]()

---

## Component Relationships and Data Flow

### Orchestration: AudioEngine and its Managed Components

```mermaid
graph TB
    AudioEngine["AudioEngine"]
    
    subgraph ManagedState["Owned State"]
        taps["taps: [pid_t: ProcessTapController]"]
        appDeviceRouting["appDeviceRouting: [pid_t: String]"]
        appliedPIDs["appliedPIDs: Set&lt;pid_t&gt;"]
        pendingCleanup["pendingCleanup: [pid_t: Task]"]
    end
    
    subgraph OwnedServices["Owned Services"]
        processMonitor["processMonitor: AudioProcessMonitor"]
        deviceMonitor["deviceMonitor: AudioDeviceMonitor"]
        deviceVolumeMonitor["deviceVolumeMonitor: DeviceVolumeMonitor"]
        volumeState["volumeState: VolumeState"]
        settingsManager["settingsManager: SettingsManager"]
    end
    
    AudioEngine --> ManagedState
    AudioEngine --> OwnedServices
    
    processMonitor -->|"onAppsChanged"| AudioEngine
    deviceMonitor -->|"onDeviceDisconnected"| AudioEngine
    deviceVolumeMonitor -->|"onVolumeChanged<br/>onMuteChanged"| AudioEngine
    
    AudioEngine -->|"creates/destroys"| taps
    taps -->|"contains"| ProcessTapController["ProcessTapController instances"]
    
    AudioEngine -->|"reads"| processMonitor
    AudioEngine -->|"queries"| deviceMonitor
    AudioEngine -->|"persists via"| settingsManager
    AudioEngine -->|"runtime state via"| volumeState
```

**Sources:** [FineTune/Audio/AudioEngine.swift:9-30](), [FineTune/Audio/AudioEngine.swift:16-19]()

The `AudioEngine` class ([FineTune/Audio/AudioEngine.swift:9-364]()) serves as the central orchestrator. It maintains a dictionary `taps: [pid_t: ProcessTapController]` ([FineTune/Audio/AudioEngine.swift:16]()) that maps process IDs to audio processing controllers. Each `ProcessTapController` instance handles audio interception for a single application.

### Primary Interaction: UI to AudioEngine

```mermaid
sequenceDiagram
    participant UI as "MenuBarPopupView"
    participant Engine as "AudioEngine"
    participant Tap as "ProcessTapController"
    participant Settings as "SettingsManager"
    
    Note over UI,Engine: UI binds to AudioEngine via @Observable
    
    UI->>Engine: "setVolume(app, volume)"
    Engine->>Engine: "volumeState.setVolume(...)"
    Engine->>Tap: "tap.volume = volume"
    Engine->>Settings: "persist (via VolumeState)"
    
    UI->>Engine: "setDevice(app, deviceUID)"
    Engine->>Engine: "appDeviceRouting[pid] = deviceUID"
    Engine->>Settings: "setDeviceRouting(...)"
    Engine->>Tap: "tap.switchDevice(to: deviceUID)"
    Note over Tap: Crossfade to new device
    
    UI->>Engine: "setEQSettings(settings, app)"
    Engine->>Tap: "tap.updateEQSettings(settings)"
    Engine->>Settings: "setEQSettings(...)"
```

**Sources:** [FineTune/Audio/AudioEngine.swift:112-143](), [FineTune/Audio/AudioEngine.swift:145-170]()

`MenuBarPopupView` ([FineTune/UI/MenuBarPopupView.swift]()) binds to `AudioEngine` using SwiftUI's `@Observable` pattern ([FineTune/Audio/AudioEngine.swift:7-8]()). User interactions trigger `AudioEngine` methods like `setVolume(for:to:)` ([FineTune/Audio/AudioEngine.swift:112-118]()), `setDevice(for:deviceUID:)` ([FineTune/Audio/AudioEngine.swift:145-170]()), and `setEQSettings(_:for:)` ([FineTune/Audio/AudioEngine.swift:134-138]()), which coordinate between the tap controllers, state management, and persistence.

---

## Initialization Sequence

### Application Startup Flow

```mermaid
graph TB
    Start["App Launch<br/>@main FineTuneApp"]
    
    Start --> Step1["1. Create SettingsManager"]
    Step1 --> Step2["2. Create AudioEngine<br/>(passes SettingsManager)"]
    Step2 --> Step3["3. Request UNUserNotificationCenter<br/>authorization"]
    Step3 --> Step4["4. Register NSApplication<br/>.willTerminateNotification"]
    
    Step2 --> EngineInit["AudioEngine.init()"]
    
    EngineInit --> Create1["Create VolumeState(settingsManager)"]
    Create1 --> Create2["Create AudioProcessMonitor()"]
    Create2 --> Create3["Create AudioDeviceMonitor()"]
    Create3 --> Create4["Create DeviceVolumeMonitor(deviceMonitor)"]
    
    Create4 --> AsyncTask["Task @MainActor"]
    
    AsyncTask --> Start1["processMonitor.start()"]
    Start1 --> Start2["deviceMonitor.start()"]
    Start2 --> Start3["deviceVolumeMonitor.start()"]
    
    Start3 --> Callbacks["Setup Callbacks:<br/>onAppsChanged<br/>onDeviceDisconnected<br/>onVolumeChanged<br/>onMuteChanged"]
    
    Callbacks --> Apply["applyPersistedSettings()"]
    
    Apply --> ForEach["For each active app:"]
    ForEach --> LoadDevice["Load saved device routing<br/>or assign to default"]
    LoadDevice --> EnsureTap["ensureTapExists(app, deviceUID)"]
    EnsureTap --> CreateTap["Create ProcessTapController"]
    CreateTap --> Activate["tap.activate()"]
    Activate --> LoadEQ["Load and apply EQ settings"]
    LoadEQ --> MarkApplied["Add to appliedPIDs set"]
```

**Sources:** [FineTune/FineTuneApp.swift:25-49](), [FineTune/Audio/AudioEngine.swift:26-73](), [FineTune/Audio/AudioEngine.swift:176-223]()

The initialization sequence ([FineTune/FineTuneApp.swift:25-49]()) is carefully ordered to prevent race conditions:

1. **Dependency Creation**: `SettingsManager` is created first ([FineTune/FineTuneApp.swift:26]()), then passed to `AudioEngine` ([FineTune/FineTuneApp.swift:27]())
2. **Monitor Initialization**: Inside `AudioEngine.init()` ([FineTune/Audio/AudioEngine.swift:26-73]()), monitors are created in order: `AudioProcessMonitor`, `AudioDeviceMonitor`, then `DeviceVolumeMonitor`
3. **Asynchronous Start**: An async task starts monitors sequentially ([FineTune/Audio/AudioEngine.swift:32-38]()), ensuring `deviceMonitor.start()` completes before `deviceVolumeMonitor.start()` to populate the device list
4. **Settings Application**: `applyPersistedSettings()` ([FineTune/Audio/AudioEngine.swift:176-223]()) iterates through active apps, loads their saved configurations, and creates `ProcessTapController` instances

### ProcessTapController Activation

When `AudioEngine.ensureTapExists(for:deviceUID:)` ([FineTune/Audio/AudioEngine.swift:225-249]()) creates a tap, the following occurs:

```mermaid
graph LR
    Create["Create ProcessTapController<br/>(app, targetDeviceUID)"]
    
    Create --> Activate["tap.activate()"]
    
    Activate --> CreateTap["AudioHardwareCreateProcessTap<br/>(CATapDescription)"]
    CreateTap --> CreateAggregate["AudioHardwareCreateAggregateDevice<br/>(targetDevice + tap)"]
    CreateAggregate --> CreateIOProc["AudioDeviceCreateIOProcIDWithBlock<br/>(processAudio callback)"]
    CreateIOProc --> StartDevice["AudioDeviceStart<br/>(aggregate, procID)"]
    StartDevice --> InitEQ["Initialize EQProcessor<br/>(sampleRate)"]
```

**Sources:** [FineTune/Audio/ProcessTapController.swift:145-240]()

The `ProcessTapController.activate()` method ([FineTune/Audio/ProcessTapController.swift:145-240]()) performs the Core Audio setup:
1. Creates a process tap via `AudioHardwareCreateProcessTap` ([FineTune/Audio/ProcessTapController.swift:159]())
2. Creates an aggregate device combining the tap and target output device ([FineTune/Audio/ProcessTapController.swift:192]())
3. Creates an I/O proc with the `processAudio` callback ([FineTune/Audio/ProcessTapController.swift:217]())
4. Starts the audio device ([FineTune/Audio/ProcessTapController.swift:227]())
5. Initializes the `EQProcessor` with the device's sample rate ([FineTune/Audio/ProcessTapController.swift:214]())

---

## State Management Architecture

### Runtime State vs Persistent State

```mermaid
graph TB
    subgraph Runtime["Runtime (Process IDs)"]
        Engine["AudioEngine"]
        Taps["taps: [pid_t: ProcessTapController]"]
        Routing["appDeviceRouting: [pid_t: String]"]
        VS["VolumeState"]
        VSVol["volumes: [pid_t: Float]"]
        VSMute["mutes: [pid_t: Bool]"]
        VSMap["pidToIdentifier: [pid_t: String]"]
    end
    
    subgraph Persistent["Persistent (Bundle IDs)"]
        SM["SettingsManager"]
        SMVol["appVolumes: [String: Float]"]
        SMRoute["appDeviceRouting: [String: String]"]
        SMMute["appMutes: [String: Bool]"]
        SMEQ["appEQSettings: [String: EQSettings]"]
        Disk["settings.json<br/>Debounced 500ms"]
    end
    
    Engine --> Taps
    Engine --> Routing
    Engine --> VS
    Engine --> SM
    
    VS --> VSVol
    VS --> VSMute
    VS --> VSMap
    
    VS -->|"persist via"| SM
    
    SM --> SMVol
    SM --> SMRoute
    SM --> SMMute
    SM --> SMEQ
    SM -->|"scheduleSave()"| Disk
    SM -->|"flushSync() on quit"| Disk
```

**Sources:** [FineTune/Audio/AudioEngine.swift:16-19](), [FineTune/State/VolumeState.swift](), [FineTune/State/SettingsManager.swift]()

FineTune uses a dual-keyed architecture:
- **Runtime State**: Keyed by `pid_t` (process ID) for active applications
  - `AudioEngine.taps` maps PIDs to controllers ([FineTune/Audio/AudioEngine.swift:16]())
  - `VolumeState` maintains runtime volume/mute state ([FineTune/State/VolumeState.swift]())
- **Persistent State**: Keyed by `persistenceIdentifier` (bundle ID) for cross-session persistence
  - `SettingsManager` stores app volumes, device routing, mute states, and EQ settings ([FineTune/State/SettingsManager.swift]())
  - Writes are debounced with 500ms delay to minimize disk I/O
  - `flushSync()` is called on termination ([FineTune/FineTuneApp.swift:47]()) to prevent data loss

The `VolumeState.pidToIdentifier` mapping ([FineTune/State/VolumeState.swift]()) bridges runtime PIDs to persistent bundle IDs.

---

## Monitor Callbacks and Reactivity

```mermaid
graph TB
    subgraph Monitors["Monitoring Services"]
        APM["AudioProcessMonitor"]
        ADM["AudioDeviceMonitor"]
        DVM["DeviceVolumeMonitor"]
    end
    
    subgraph Callbacks["Callback Handlers in AudioEngine"]
        OnApps["onAppsChanged<br/>handler"]
        OnDisconnect["onDeviceDisconnected<br/>handler"]
        OnVolume["onVolumeChanged<br/>handler"]
        OnMute["onMuteChanged<br/>handler"]
    end
    
    subgraph Actions["Actions Triggered"]
        Cleanup["cleanupStaleTaps()"]
        Apply["applyPersistedSettings()"]
        Switch["Switch taps to fallback device"]
        UpdateTap["Update tap.currentDeviceVolume<br/>tap.isDeviceMuted"]
    end
    
    APM -->|"activeApps changed"| OnApps
    OnApps --> Cleanup
    OnApps --> Apply
    
    ADM -->|"device disconnected"| OnDisconnect
    OnDisconnect --> Switch
    
    DVM -->|"volume changed"| OnVolume
    OnVolume --> UpdateTap
    
    DVM -->|"mute changed"| OnMute
    OnMute --> UpdateTap
```

**Sources:** [FineTune/Audio/AudioEngine.swift:41-69](), [FineTune/Audio/AudioEngine.swift:251-320](), [FineTune/Audio/AudioEngine.swift:322-363]()

`AudioEngine` registers callbacks during initialization ([FineTune/Audio/AudioEngine.swift:41-69]()):

1. **`onAppsChanged`** ([FineTune/Audio/AudioEngine.swift:62-65]()): Triggers `cleanupStaleTaps()` and `applyPersistedSettings()` when the active app list changes
2. **`onDeviceDisconnected`** ([FineTune/Audio/AudioEngine.swift:67-69]()): Switches affected taps to a fallback device and shows a notification
3. **`onVolumeChanged`** ([FineTune/Audio/AudioEngine.swift:41-49]()): Updates `tap.currentDeviceVolume` for VU meter accuracy
4. **`onMuteChanged`** ([FineTune/Audio/AudioEngine.swift:52-60]()): Updates `tap.isDeviceMuted` for VU meter display

---

## Tap Lifecycle Management

### Stale Tap Cleanup with Grace Period

```mermaid
graph TB
    Start["cleanupStaleTaps() called"]
    
    Start --> CheckActive["Compare active PIDs<br/>vs existing taps"]
    
    CheckActive --> Reappeared["For PIDs that reappeared:<br/>Cancel pending cleanup"]
    CheckActive --> Stale["For newly stale PIDs:<br/>Schedule cleanup"]
    
    Stale --> Schedule["Create Task with 500ms delay"]
    
    Schedule --> Wait["Wait 500ms"]
    Wait --> DoubleCheck["Double-check still stale"]
    
    DoubleCheck -->|"Still stale"| Cleanup["tap.invalidate()<br/>Remove from taps dict<br/>Remove from appDeviceRouting"]
    DoubleCheck -->|"Reappeared"| Cancel["Cancel cleanup"]
    
    Cleanup --> UpdateState["Update appliedPIDs<br/>volumeState.cleanup()"]
```

**Sources:** [FineTune/Audio/AudioEngine.swift:322-363]()

The `cleanupStaleTaps()` method ([FineTune/Audio/AudioEngine.swift:322-363]()) implements a grace period strategy:
- Compares active PIDs from `processMonitor.activeApps` against `taps` keys ([FineTune/Audio/AudioEngine.swift:323-324]())
- For stale PIDs, schedules a cleanup task with 500ms delay ([FineTune/Audio/AudioEngine.swift:338-356]())
- If the app reappears within the grace period, the cleanup is cancelled ([FineTune/Audio/AudioEngine.swift:327-332]())
- This prevents unnecessary tap recreation when apps briefly restart or suspend

### ProcessTapController Invalidation

When `tap.invalidate()` is called ([FineTune/Audio/ProcessTapController.swift:970-1025]()):
1. Sets `activated = false` and `_isCrossfading = false` immediately
2. Captures all Core Audio resource IDs
3. Dispatches cleanup to background queue to avoid blocking main thread ([FineTune/Audio/ProcessTapController.swift:998-1022]())
4. Stops devices, destroys I/O procs, destroys aggregate devices, destroys process taps

---

## Build and Release Pipeline

The GitHub Actions workflow ([.github/workflows/release.yml:1-142]()) automates the release process:

```mermaid
graph TB
    Trigger["Git tag push<br/>(v*)"]
    
    Trigger --> Setup["Setup Environment:<br/>macOS-26, Xcode, Node.js<br/>Install create-dmg dependencies"]
    
    Setup --> Cert["Import Signing Certificate:<br/>Decode base64 certificate<br/>Create temporary keychain<br/>Import to keychain"]
    
    Cert --> Build["Build Archive:<br/>xcodebuild archive<br/>with DEVELOPMENT_TEAM"]
    
    Build --> Export["Export Archive:<br/>xcodebuild -exportArchive<br/>Verify codesign"]
    
    Export --> DMG["Create DMG:<br/>npx create-dmg<br/>Rename to FineTune-VERSION.dmg"]
    
    DMG --> SignDMG["Sign DMG:<br/>codesign with Developer ID<br/>Verify signature"]
    
    SignDMG --> Notarize["Notarize DMG:<br/>xcrun notarytool submit<br/>xcrun stapler staple<br/>Verify stapling"]
    
    Notarize --> Release["Create GitHub Release:<br/>Upload DMG<br/>Generate release notes"]
```

**Sources:** [.github/workflows/release.yml:1-142]()

The workflow ([.github/workflows/release.yml]()) triggers on version tags (e.g., `v1.0.0`) and performs:
1. Certificate import and keychain setup ([.github/workflows/release.yml:31-62]())
2. Xcode archive and export ([.github/workflows/release.yml:70-90]())
3. DMG creation using `create-dmg` ([.github/workflows/release.yml:91-105]())
4. Code signing with Developer ID ([.github/workflows/release.yml:106-115]())
5. Notarization via Apple's notary service ([.github/workflows/release.yml:116-134]())
6. GitHub release creation with generated notes ([.github/workflows/release.yml:135-141]())

---

## Key Design Patterns

### Observable State with MainActor Isolation

Classes marked with `@Observable` and `@MainActor` ([FineTune/Audio/AudioEngine.swift:7-8](), [FineTune/State/VolumeState.swift](), [FineTune/State/SettingsManager.swift]()) provide SwiftUI reactivity while ensuring thread safety:
- All state mutations occur on the main actor
- UI automatically updates when observed properties change
- Prevents race conditions in state management

### Real-Time Safe Audio Callbacks

Audio processing callbacks ([FineTune/Audio/ProcessTapController.swift:719-825](), [FineTune/Audio/ProcessTapController.swift:831-927]()) follow strict RT-safety rules:
- No memory allocation (malloc, Array operations)
- No locks or mutexes
- No Objective-C messaging
- Only atomic Float reads and simple math
- Comments explicitly document constraints ([FineTune/Audio/ProcessTapController.swift:710-718]())

### Dual-Tap Crossfade for Seamless Device Switching

`ProcessTapController.switchDevice(to:)` ([FineTune/Audio/ProcessTapController.swift:244-274]()) creates a secondary tap before destroying the primary:
- Prevents audio leakage to system default output
- Uses equal-power curves (cosine fade-out, sine fade-in) ([FineTune/Audio/ProcessTapController.swift:776](), [FineTune/Audio/ProcessTapController.swift:886]())
- Secondary callback owns timing via sample-accurate counting ([FineTune/Audio/ProcessTapController.swift:862-863](), [FineTune/Audio/ProcessTapController.swift:883-884]())
- See [Audio Processing Pipeline](#2.2) for detailed crossfade mechanics

**Sources:** [FineTune/Audio/ProcessTapController.swift:244-390](), [FineTune/Audio/AudioEngine.swift:7-8]()

---

# Page: Audio Processing Pipeline

# Audio Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FineTune/Audio/BiquadMath.swift](FineTune/Audio/BiquadMath.swift)
- [FineTune/Audio/EQProcessor.swift](FineTune/Audio/EQProcessor.swift)
- [FineTune/Audio/ProcessTapController.swift](FineTune/Audio/ProcessTapController.swift)
- [FineTune/Models/EQPreset.swift](FineTune/Models/EQPreset.swift)

</details>



This document describes the real-time audio processing pipeline that intercepts, processes, and routes per-application audio in FineTune. The pipeline operates on Core Audio's HAL I/O thread and must adhere to strict real-time safety constraints.

For information about how `ProcessTapController` instances are managed and orchestrated at the application level, see [AudioEngine](#3.1). For details on the EQ user interface and preset management, see [EQ Interface](#5.4).

## Pipeline Overview

The audio processing pipeline is implemented primarily in `ProcessTapController` and consists of the following stages:

```mermaid
flowchart TB
    subgraph "Audio Source"
        AppProcess["Application Process<br/>(e.g., Music.app pid)"]
    end
    
    subgraph "Interception Layer"
        ProcessTap["Core Audio Process Tap<br/>AudioHardwareCreateProcessTap()"]
        TapDesc["CATapDescription<br/>muteBehavior: .mutedWhenTapped"]
    end
    
    subgraph "RT-Safe Processing Chain"
        ForceSilence{"_forceSilence<br/>check"}
        VUMeter["VU Meter Tracking<br/>_peakLevel calculation"]
        MuteCheck{"_isMuted<br/>check"}
        VolRamp["Volume Ramping<br/>rampCoefficient smoothing"]
        Crossfade["Crossfade Multiplier<br/>cos/sin curves"]
        GainApply["Gain Application<br/>volume × crossfade × compensation"]
        SoftLimit["Soft Limiter<br/>softLimit() threshold=0.8"]
        EQProc["EQ Processing<br/>EQProcessor.process()"]
    end
    
    subgraph "Output Layer"
        AggDev["Aggregate Device<br/>AudioHardwareCreateAggregateDevice()"]
        IOProc["IO Proc Callback<br/>processAudio()"]
        OutputDev["Output Device<br/>(e.g., AirPods)"]
    end
    
    AppProcess --> ProcessTap
    ProcessTap --> TapDesc
    TapDesc --> IOProc
    
    IOProc --> ForceSilence
    ForceSilence -->|"true"| Silence1["memset(0)"]
    ForceSilence -->|"false"| VUMeter
    VUMeter --> MuteCheck
    MuteCheck -->|"true"| Silence2["memset(0)"]
    MuteCheck -->|"false"| VolRamp
    VolRamp --> Crossfade
    Crossfade --> GainApply
    GainApply --> SoftLimit
    SoftLimit --> EQProc
    EQProc --> AggDev
    Silence1 --> AggDev
    Silence2 --> AggDev
    
    AggDev --> OutputDev
```

**Sources:** [FineTune/Audio/ProcessTapController.swift:5-1031]()

## Audio Capture Stage

### Process Tap Creation

FineTune uses Core Audio process taps to intercept audio from individual applications. Process taps provide raw audio data before it reaches the system output.

| Component | API Call | Configuration |
|-----------|----------|---------------|
| Tap Description | `CATapDescription` | `stereoMixdownOfProcesses: [app.objectID]` |
| Mute Behavior | `muteBehavior` | `.mutedWhenTapped` (mutes original output) |
| Tap Creation | `AudioHardwareCreateProcessTap()` | Returns `AudioObjectID` |

The tap is created during `activate()`:

```mermaid
sequenceDiagram
    participant PTC as "ProcessTapController"
    participant CA as "Core Audio HAL"
    
    PTC->>PTC: "Create CATapDescription"
    Note over PTC: "stereoMixdownOfProcesses: [pid]<br/>muteBehavior: .mutedWhenTapped"
    
    PTC->>CA: "AudioHardwareCreateProcessTap(tapDesc)"
    CA-->>PTC: "processTapID: AudioObjectID"
    
    Note over PTC: "processTapID stored for lifetime"
```

**Key properties:**
- `processTapID`: Primary tap identifier ([line 113]())
- `secondaryTapID`: Used during crossfade ([line 120]())
- `tapDescription`: Configuration retained for recreation ([line 116]())

**Sources:** [FineTune/Audio/ProcessTapController.swift:145-163]()

### Aggregate Device Creation

Each tap is paired with an aggregate device that routes processed audio to the target output device:

```mermaid
graph LR
    Tap["Process Tap<br/>tapDesc.uuid"]
    Agg["Aggregate Device<br/>kAudioAggregateDeviceTapListKey"]
    Output["Output Device<br/>targetDeviceUID"]
    
    Tap -->|"kAudioSubTapUIDKey"| Agg
    Agg -->|"kAudioAggregateDeviceMainSubDeviceKey"| Output
```

**Aggregate device configuration:**

| Key | Value | Purpose |
|-----|-------|---------|
| `kAudioAggregateDeviceNameKey` | `"FineTune-{app.id}"` | Device identification |
| `kAudioAggregateDeviceUIDKey` | `UUID().uuidString` | Unique identifier |
| `kAudioAggregateDeviceMainSubDeviceKey` | `targetDeviceUID` | Output routing target |
| `kAudioAggregateDeviceIsPrivateKey` | `true` | Hidden from system UI |
| `kAudioAggregateDeviceTapAutoStartKey` | `true` | Auto-start tap |
| `kAudioAggregateDeviceSubDeviceListKey` | `[[kAudioSubDeviceUIDKey: outputUID]]` | Sub-devices |
| `kAudioAggregateDeviceTapListKey` | `[[kAudioSubTapUIDKey: tapDesc.uuid]]` | Process taps |

**Sources:** [FineTune/Audio/ProcessTapController.swift:172-196]()

## Real-Time Processing Chain

The processing chain executes in the `processAudio()` callback, which runs on Core Audio's HAL I/O thread. All operations must be real-time safe (no allocations, locks, or blocking operations).

### Force Silence Stage

Used during device switching to prevent clicks/pops:

```mermaid
flowchart LR
    Read["Read _forceSilence<br/>(atomic Bool)"]
    Check{"_forceSilence<br/>== true?"}
    Zero["memset(outputData, 0)"]
    Continue["Continue pipeline"]
    
    Read --> Check
    Check -->|"yes"| Zero
    Check -->|"no"| Continue
    Zero --> Return["return early"]
```

**Sources:** [FineTune/Audio/ProcessTapController.swift:722-731]()

### VU Meter Stage

Tracks peak audio level for visualization, always measuring input signal:

```mermaid
flowchart TB
    Input["Input Buffer<br/>Float32 stereo interleaved"]
    Max["Track maxPeak<br/>stride by 2 (L channel only)"]
    Smooth["Exponential smoothing<br/>_peakLevel += factor × (new - old)"]
    Store["Store _peakLevel<br/>(atomic Float)"]
    
    Input --> Max
    Max --> Smooth
    Smooth --> Store
```

**Key parameters:**
- `levelSmoothingFactor = 0.3`: Controls meter responsiveness ([line 60]())
- Samples only even indices (left channel) for efficiency ([line 744]())
- Clamps to `[0, 1]` range ([line 753]())

**Sources:** [FineTune/Audio/ProcessTapController.swift:736-754]()

### Mute Check Stage

User-initiated mute that zeros output while preserving VU meter activity:

```mermaid
flowchart LR
    Check{"_isMuted<br/>== true?"}
    Zero["memset(outputData, 0)<br/>VU still active"]
    Process["Continue processing"]
    
    Check -->|"yes"| Zero
    Check -->|"no"| Process
```

**Sources:** [FineTune/Audio/ProcessTapController.swift:756-764]()

### Volume Ramping Stage

Prevents zipper noise by smoothing volume changes using one-pole lowpass filter:

```mermaid
flowchart TB
    Target["Read _volume<br/>(target volume)"]
    Current["Read _primaryCurrentVolume<br/>(current smoothed)"]
    Ramp["Per-sample ramp<br/>current += (target - current) × rampCoefficient"]
    Store["Store updated<br/>_primaryCurrentVolume"]
    
    Target --> Ramp
    Current --> Ramp
    Ramp --> Store
```

**Ramp coefficient calculation:**
```
rampTimeSeconds = 0.030  // 30ms smoothing
rampCoefficient = 1 - exp(-1 / (sampleRate × rampTimeSeconds))
```

**Sources:** [FineTune/Audio/ProcessTapController.swift:86-88, 209-211, 793-795]()

### Crossfade Stage

During device switching, applies equal-power crossfade curves:

| State | Primary Tap | Secondary Tap |
|-------|-------------|---------------|
| Normal operation | `multiplier = 1.0` | N/A |
| Crossfade in progress | `cos(progress × π/2)` (1.0 → 0.0) | `sin(progress × π/2)` (0.0 → 1.0) |
| Crossfade complete (race guard) | `multiplier = 0.0` | Promoted to primary |

**Primary tap crossfade logic:**

```mermaid
flowchart TB
    Check1{"_isCrossfading<br/>== true?"}
    Check2{"_crossfadeProgress<br/>>= 1.0?"}
    Cos["cos(progress × π/2)"]
    Zero["multiplier = 0.0"]
    One["multiplier = 1.0"]
    
    Check1 -->|"yes"| Cos
    Check1 -->|"no"| Check2
    Check2 -->|"yes"| Zero
    Check2 -->|"no"| One
```

**Sources:** [FineTune/Audio/ProcessTapController.swift:770-782]()

### Gain Application Stage

Combines multiple gain factors:

```
sample = inputSample × currentVolume × crossfadeMultiplier × deviceVolumeCompensation
```

**Gain factors:**

| Factor | Source | Purpose |
|--------|--------|---------|
| `currentVolume` | `_primaryCurrentVolume` (ramped) | User's volume slider |
| `crossfadeMultiplier` | Crossfade curve | Device switch transition |
| `deviceVolumeCompensation` | `_deviceVolumeCompensation` | Device volume balancing (disabled in current code) |

**Compensation behavior:**
- During crossfade: Primary uses `1.0`, secondary uses calculated compensation ([line 800]())
- Normal operation: Uses stored compensation value ([line 800]())
- Currently disabled to prevent cumulative attenuation ([line 335-337]())

**Sources:** [FineTune/Audio/ProcessTapController.swift:793-801]()

### Soft Limiting Stage

Prevents clipping when volume exceeds 100%:

```mermaid
flowchart TB
    Check{"targetVol > 1.0?"}
    Limit["softLimit(sample)"]
    Pass["Pass through"]
    
    Check -->|"yes"| Limit
    Check -->|"no"| Pass
```

**Limiter characteristics:**
- Threshold: `0.8` ([line 936]())
- Ceiling: `1.0` ([line 937]())
- Transfer function: `threshold + headroom × (overshoot / (overshoot + headroom))`
- Asymptotic approach to ceiling, transparent for normal material

**Sources:** [FineTune/Audio/ProcessTapController.swift:804-806, 929-951]()

### EQ Processing Stage

10-band graphic equalizer using cascaded biquad filters:

```mermaid
flowchart TB
    Check1{"_isCrossfading<br/>== true?"}
    Check2{"eqProcessor<br/>!= nil?"}
    Skip["Skip EQ processing"]
    Process["EQProcessor.process()<br/>in-place filtering"]
    
    Check1 -->|"yes"| Skip
    Check1 -->|"no"| Check2
    Check2 -->|"no"| Skip
    Check2 -->|"yes"| Process
```

**EQ is skipped during crossfade** to avoid state glitches when mixing two different EQ states ([line 813]()).

**Sources:** [FineTune/Audio/ProcessTapController.swift:811-820]()

## EQ Processing System

### Architecture

The EQ system uses Apple's Accelerate framework for efficient biquad filtering:

```mermaid
graph TB
    subgraph "Main Thread"
        Settings["EQSettings<br/>bandGains: [Float]"]
        BM["BiquadMath<br/>peakingEQCoefficients()"]
        Setup["vDSP_biquad_CreateSetup()"]
    end
    
    subgraph "Atomic State"
        EQSetup["_eqSetup<br/>vDSP_biquad_Setup?"]
        Enabled["_isEnabled: Bool"]
    end
    
    subgraph "RT Thread"
        Process["EQProcessor.process()"]
        VDSPL["vDSP_biquad(L channel)"]
        VDSPR["vDSP_biquad(R channel)"]
        Delay["delayBufferL/R<br/>filter state"]
    end
    
    Settings --> BM
    BM --> Setup
    Setup --> EQSetup
    EQSetup --> Process
    Enabled --> Process
    Process --> VDSPL
    Process --> VDSPR
    VDSPL --> Delay
    VDSPR --> Delay
```

**Sources:** [FineTune/Audio/EQProcessor.swift:1-174](), [FineTune/Audio/BiquadMath.swift:1-65]()

### Band Configuration

FineTune implements a 10-band graphic equalizer with standard frequencies:

| Band | Frequency | Q Factor | Gain Range |
|------|-----------|----------|------------|
| 0 | 31 Hz | 1.4 | -12 to +12 dB |
| 1 | 62 Hz | 1.4 | -12 to +12 dB |
| 2 | 125 Hz | 1.4 | -12 to +12 dB |
| 3 | 250 Hz | 1.4 | -12 to +12 dB |
| 4 | 500 Hz | 1.4 | -12 to +12 dB |
| 5 | 1 kHz | 1.4 | -12 to +12 dB |
| 6 | 2 kHz | 1.4 | -12 to +12 dB |
| 7 | 4 kHz | 1.4 | -12 to +12 dB |
| 8 | 8 kHz | 1.4 | -12 to +12 dB |
| 9 | 16 kHz | 1.4 | -12 to +12 dB |

**Q factor of 1.4** provides overlapping bands suitable for graphic EQ ([line 7]()).

**Sources:** [FineTune/Audio/BiquadMath.swift:7](), [FineTune/Models/EQPreset.swift:88]()

### Biquad Coefficient Calculation

Each band uses a peaking EQ filter. Coefficients are calculated using the Audio EQ Cookbook formulas:

```mermaid
flowchart TB
    Input["Input:<br/>frequency, gainDB, Q, sampleRate"]
    A["A = 10^(gainDB/40)"]
    Omega["ω = 2π × frequency / sampleRate"]
    Alpha["α = sin(ω) / (2 × Q)"]
    Coeffs["Calculate b0, b1, b2, a0, a1, a2"]
    Normalize["Normalize by a0:<br/>[b0/a0, b1/a0, b2/a0, a1/a0, a2/a0]"]
    
    Input --> A
    Input --> Omega
    Omega --> Alpha
    A --> Coeffs
    Alpha --> Coeffs
    Coeffs --> Normalize
```

**Coefficient format for vDSP:**
- Returns 5 coefficients per band: `[b0, b1, b2, a1, a2]`
- All 10 bands concatenated: 50 total coefficients
- Fed to `vDSP_biquad_CreateSetup()` for hardware-accelerated filtering

**Sources:** [FineTune/Audio/BiquadMath.swift:9-64]()

### RT-Safe State Updates

EQ settings updates use atomic pointer swaps to ensure RT-safety:

```mermaid
sequenceDiagram
    participant Main as "Main Thread"
    participant Setup as "_eqSetup (atomic)"
    participant RT as "RT Thread"
    participant BG as "Background Queue"
    
    Main->>Main: "Calculate new coefficients"
    Main->>Main: "vDSP_biquad_CreateSetup()"
    Main->>Setup: "Atomic swap: old ← new"
    
    Note over RT: "May still be using old setup"
    
    Main->>BG: "Schedule destroy after 200ms"
    
    Note over RT: "Eventually picks up new setup"
    
    BG->>BG: "Wait 200ms (safety margin)"
    BG->>BG: "vDSP_biquad_DestroySetup(old)"
```

**Key design decisions:**
- **Delay buffers are NOT reset** during settings changes to enable smooth transitions ([line 81-83]())
- Delay buffers ARE reset during sample rate changes to avoid filter artifacts ([line 129-130]())
- 200ms safety margin ensures RT thread has moved to new setup before destroying old ([line 76]())

**Sources:** [FineTune/Audio/EQProcessor.swift:56-84, 91-131]()

### Processing Flow

EQ processing operates on stereo interleaved audio:

```mermaid
flowchart TB
    Check1{"_isEnabled<br/>== true?"}
    Check2{"_eqSetup<br/>!= nil?"}
    Bypass["memcpy(input → output)<br/>bypass"]
    Copy["memcpy(input → output)<br/>prepare for in-place"]
    ProcL["vDSP_biquad(L channel)<br/>stride=2, offset=0"]
    ProcR["vDSP_biquad(R channel)<br/>stride=2, offset=1"]
    
    Check1 -->|"no"| Bypass
    Check1 -->|"yes"| Check2
    Check2 -->|"no"| Bypass
    Check2 -->|"yes"| Copy
    Copy --> ProcL
    Copy --> ProcR
```

**Stereo processing details:**
- Left channel: `stride=2, offset=0` processes samples at indices 0, 2, 4, ... ([line 153-161]())
- Right channel: `stride=2, offset=1` processes samples at indices 1, 3, 5, ... ([line 164-172]())
- Each channel has independent delay buffer (filter state) ([line 26-27]())

**Sources:** [FineTune/Audio/EQProcessor.swift:133-173]()

## Device Crossfade System

The crossfade system enables seamless device switching without audio dropout by running two taps simultaneously.

### Dual-Tap Architecture

```mermaid
graph TB
    subgraph "Before Switch"
        App1["Application Audio"]
        Primary1["Primary Tap<br/>Old Device"]
        Out1["Old Output Device"]
        
        App1 --> Primary1
        Primary1 --> Out1
    end
    
    subgraph "During Crossfade"
        App2["Application Audio"]
        Primary2["Primary Tap<br/>cos(progress × π/2)<br/>1.0 → 0.0"]
        Secondary2["Secondary Tap<br/>sin(progress × π/2)<br/>0.0 → 1.0"]
        Out2A["Old Output Device"]
        Out2B["New Output Device"]
        
        App2 --> Primary2
        App2 --> Secondary2
        Primary2 --> Out2A
        Secondary2 --> Out2B
    end
    
    subgraph "After Switch"
        App3["Application Audio"]
        Primary3["Primary Tap<br/>(promoted)<br/>New Device"]
        Out3["New Output Device"]
        
        App3 --> Primary3
        Primary3 --> Out3
    end
```

**Sources:** [FineTune/Audio/ProcessTapController.swift:242-390]()

### Crossfade Timing

The secondary tap owns crossfade timing using sample-accurate counting:

```mermaid
flowchart TB
    Init["Secondary tap created<br/>_secondarySampleCount = 0<br/>_crossfadeTotalSamples = duration × sampleRate"]
    Callback["processAudioSecondary() called"]
    Count["_secondarySampleCount += samplesThisBuffer"]
    Progress["_crossfadeProgress = min(1.0, count / total)"]
    Curve["crossfadeMultiplier = sin(progress × π/2)"]
    
    Init --> Callback
    Callback --> Count
    Count --> Progress
    Progress --> Curve
```

**Configuration:**
- Default duration: `50ms` ([line 8]())
- Customizable via `FineTuneCrossfadeDuration` UserDefaults ([line 11-12]())
- Total samples calculated at secondary device's sample rate ([line 447]())

**Sources:** [FineTune/Audio/ProcessTapController.swift:6-18, 439-447, 859-887]()

### Warmup Period

The secondary tap requires warmup before the primary tap can be destroyed:

```mermaid
sequenceDiagram
    participant PTC as "ProcessTapController"
    participant Sec as "Secondary Tap"
    participant Prim as "Primary Tap"
    
    PTC->>Sec: "Create secondary tap"
    PTC->>PTC: "Wait warmup (50-300ms)"
    Note over Sec: "_secondarySamplesProcessed accumulating"
    
    loop Crossfade
        Sec->>Sec: "Fade IN: sin(progress)"
        Prim->>Prim: "Fade OUT: cos(progress)"
    end
    
    PTC->>PTC: "Poll: progress >= 1.0 AND<br/>samplesProcessed >= 2048?"
    
    PTC->>Prim: "destroyPrimaryTap()"
    PTC->>PTC: "promoteSecondaryToPrimary()"
```

**Warmup requirements:**
- Minimum samples: `2048` (~43ms at 48kHz) ([line 136]())
- Standard warmup: `50ms` ([line 357]())
- Bluetooth warmup: `300ms` (extended for connection latency) ([line 351-357]())
- Prevents clicks from destroying primary before secondary is fully connected

**Sources:** [FineTune/Audio/ProcessTapController.swift:136, 351-373]()

### Promotion Sequence

When crossfade completes, secondary becomes primary:

```mermaid
flowchart TB
    Complete["Crossfade complete<br/>progress >= 1.0"]
    Destroy["destroyPrimaryTap()<br/>Stop, destroy IOProc, aggregate, tap"]
    Promote["promoteSecondaryToPrimary()<br/>Assign IDs, update ramp coefficient"]
    UpdateEQ["eqProcessor.updateSampleRate()"]
    TransferVol["_primaryCurrentVolume = _secondaryCurrentVolume"]
    ResetState["Reset crossfade state:<br/>_crossfadeProgress = 0<br/>_isCrossfading = false"]
    
    Complete --> Destroy
    Destroy --> Promote
    Promote --> UpdateEQ
    Promote --> TransferVol
    Promote --> ResetState
```

**Critical details:**
- `_crossfadeProgress` reset to 0 prevents new primary from staying silent ([line 530]())
- Volume state transferred to prevent volume jump ([line 526]())
- EQ sample rate updated for new device ([line 521-523]())
- `_isCrossfading` set false AFTER promotion to avoid race condition ([line 387]())

**Sources:** [FineTune/Audio/ProcessTapController.swift:379-389, 507-539]()

### Fallback Path

If crossfade fails (e.g., sample rate mismatch), a destructive fallback is used:

```mermaid
sequenceDiagram
    participant PTC as "ProcessTapController"
    participant Audio as "Audio Output"
    
    PTC->>PTC: "Set _forceSilence = true"
    PTC->>Audio: "Output zeros (100ms)"
    
    PTC->>PTC: "Create new tap BEFORE destroying old"
    Note over PTC: "Prevents audio leak to system default"
    
    PTC->>PTC: "Destroy old tap"
    PTC->>PTC: "Set _volume = 0"
    PTC->>Audio: "Continue silence (150ms)"
    
    PTC->>PTC: "Set _forceSilence = false"
    
    loop Fade-in (10 steps × 20ms)
        PTC->>PTC: "Gradually increase volume"
    end
```

**Key safeguard:** New tap is created BEFORE old tap is destroyed ([line 616-680]()), preventing audio from leaking to system default output during the gap.

**Sources:** [FineTune/Audio/ProcessTapController.swift:541-608, 610-706]()

## RT-Safety Constraints

All processing in `processAudio()` and `processAudioSecondary()` must be real-time safe.

### Prohibited Operations

The following operations are **prohibited** on the HAL I/O thread:

| Category | Examples | Consequence |
|----------|----------|-------------|
| Memory allocation | `malloc`, `Array.append`, `String` operations | Unbounded latency |
| Locking | `pthread_mutex_lock`, `os_unfair_lock` | Priority inversion |
| Objective-C messaging | `[object message]` | Lock acquisition |
| I/O operations | `print()`, `logger.debug()`, file/network I/O | Blocking system calls |
| Virtual dispatch | Swift protocol witnesses (sometimes) | Memory allocation |

**Sources:** [FineTune/Audio/ProcessTapController.swift:708-718]()

### Allowed Operations

The pipeline uses only RT-safe operations:

| Operation | Mechanism | Safety Guarantee |
|-----------|-----------|------------------|
| Read volume | `_volume` (aligned Float32) | Atomic on Apple platforms ([line 30-33]()) |
| Read mute state | `_isMuted` (Bool) | Atomic primitive |
| Read crossfade progress | `_crossfadeProgress` (Float) | Atomic read/write |
| Volume ramping | Simple arithmetic | No allocations |
| Soft limiting | `@inline(__always)` function | No call overhead ([line 934]()) |
| EQ processing | `vDSP_biquad()` | Hardware-accelerated, RT-safe |
| VU meter | Max tracking + exponential smoothing | Simple arithmetic |
| Buffer operations | `memset()`, `memcpy()` | System primitives |

**Sources:** [FineTune/Audio/ProcessTapController.swift:29-84, 719-927, 929-951]()

### State Synchronization Pattern

Lock-free synchronization between main thread and RT thread:

```mermaid
sequenceDiagram
    participant UI as "UI Thread"
    participant Main as "Main Thread"
    participant State as "Atomic State"
    participant RT as "RT Thread (HAL I/O)"
    
    UI->>Main: "User adjusts volume"
    Main->>State: "_volume = newValue<br/>(atomic write)"
    
    Note over RT: "Next audio callback"
    RT->>State: "Read _volume<br/>(may be slightly stale)"
    RT->>RT: "Ramp toward target"
    
    Note over RT: "Eventual consistency<br/>acceptable for audio"
```

**Design philosophy:** Slight staleness in volume readings is acceptable for audio control where exact sample-accurate synchronization isn't critical ([line 30-33]()).

**Sources:** [FineTune/Audio/ProcessTapController.swift:29-84]()

---

# Page: State Management

# State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FineTune/Audio/AudioEngine.swift](FineTune/Audio/AudioEngine.swift)
- [FineTune/Models/VolumeState.swift](FineTune/Models/VolumeState.swift)
- [FineTune/Settings/SettingsManager.swift](FineTune/Settings/SettingsManager.swift)

</details>



## Purpose and Scope

This document describes the state management architecture in FineTune, including the dual-keyed architecture (process IDs vs bundle identifiers), the three-layer state hierarchy (UI, runtime, persistent), state flow patterns, and the lifecycle of state from initialization through persistence. 

For information about how the audio processing pipeline uses this state, see [Audio Processing Pipeline](#2.2). For details on device-specific state handling, see [Device Management](#2.4). For persistence implementation details, see [Settings & Persistence](#3.4).

**Sources:** [FineTune/Audio/AudioEngine.swift:1-364](), [FineTune/Settings/SettingsManager.swift:1-112](), [FineTune/Models/VolumeState.swift:1-79]()

---

## State Architecture Overview

FineTune employs a three-layer state architecture that separates concerns between UI reactivity, runtime state management, and persistent storage:

```mermaid
graph TB
    subgraph "Layer 1: UI Observation"
        UI["MenuBarPopupView<br/>SwiftUI @Observable bindings"]
    end
    
    subgraph "Layer 2: Runtime State (PID-keyed)"
        Engine["AudioEngine<br/>@Observable @MainActor"]
        VS["VolumeState<br/>@Observable @MainActor"]
        
        subgraph "AudioEngine State"
            Taps["taps: [pid_t: ProcessTapController]"]
            Routing["appDeviceRouting: [pid_t: String]"]
            Applied["appliedPIDs: Set&lt;pid_t&gt;"]
        end
        
        subgraph "VolumeState State"
            VSVol["volumes: [pid_t: Float]"]
            VSMute["mutes: [pid_t: Bool]"]
            VSMap["pidToIdentifier: [pid_t: String]"]
        end
    end
    
    subgraph "Layer 3: Persistent State (Bundle ID-keyed)"
        SM["SettingsManager<br/>@Observable @MainActor"]
        
        subgraph "SettingsManager.Settings"
            SMVol["appVolumes: [String: Float]"]
            SMRoute["appDeviceRouting: [String: String]"]
            SMMute["appMutes: [String: Bool]"]
            SMEQ["appEQSettings: [String: EQSettings]"]
        end
        
        Disk["settings.json<br/>Debounced writes (500ms)"]
    end
    
    UI -->|"Binds to"| Engine
    UI -->|"Reads/updates"| VS
    
    Engine -->|"Owns"| VS
    Engine -->|"Owns"| SM
    
    VS -->|"Persists via"| SM
    
    SM -->|"scheduleSave()"| Disk
    SM -->|"flushSync() on quit"| Disk
```

**Architecture Characteristics:**

| Layer | Key Type | Lifetime | Purpose | Thread Safety |
|-------|----------|----------|---------|---------------|
| UI | N/A | View lifecycle | Reactive display | `@MainActor` |
| Runtime | `pid_t` | Process lifetime | Active process tracking | `@MainActor` |
| Persistent | `String` (bundle ID) | Application lifetime | Cross-launch persistence | `@MainActor` |

**Sources:** [FineTune/Audio/AudioEngine.swift:7-30](), [FineTune/Models/VolumeState.swift:4-14](), [FineTune/Settings/SettingsManager.swift:5-26]()

---

## State Storage Locations

The following table maps each type of state to its storage location and key type:

| State Type | Runtime Storage | Runtime Key | Persistent Storage | Persistent Key | Mutability |
|------------|----------------|-------------|-------------------|----------------|------------|
| Volume | `VolumeState.volumes` | `pid_t` | `SettingsManager.appVolumes` | Bundle ID | Mutable |
| Mute | `VolumeState.mutes` | `pid_t` | `SettingsManager.appMutes` | Bundle ID | Mutable |
| Device Routing | `AudioEngine.appDeviceRouting` | `pid_t` | `SettingsManager.appDeviceRouting` | Bundle ID | Mutable |
| EQ Settings | `ProcessTapController.eqProcessor` | Implicit (via tap) | `SettingsManager.appEQSettings` | Bundle ID | Mutable |
| Process Taps | `AudioEngine.taps` | `pid_t` | N/A | N/A | Ephemeral |
| Applied PIDs | `AudioEngine.appliedPIDs` | N/A | N/A | N/A | Ephemeral |
| PID-to-Bundle Mapping | `VolumeState.pidToIdentifier` | `pid_t` | N/A | N/A | Ephemeral |

**Notes:**
- **Volume and Mute**: Stored in both `VolumeState` (runtime) and `SettingsManager` (persistent)
- **Device Routing**: Stored in `AudioEngine` at runtime, `SettingsManager` for persistence
- **EQ Settings**: Stored directly in `ProcessTapController.eqProcessor` at runtime, loaded from and saved to `SettingsManager`
- **Process Taps**: Ephemeral objects managing audio stream interception
- **Applied PIDs**: Tracks which PIDs have had persisted settings applied to avoid duplicate application

**Sources:** [FineTune/Audio/AudioEngine.swift:16-18](), [FineTune/Models/VolumeState.swift:7-9](), [FineTune/Settings/SettingsManager.swift:13-19]()

---

## Dual-Keyed Architecture

FineTune uses a dual-keyed architecture to handle the mismatch between runtime identity (process IDs that change on each launch) and persistent identity (bundle identifiers that remain stable):

```mermaid
graph LR
    subgraph "Runtime (Ephemeral Keys)"
        PID1["pid_t: 12345<br/>Music.app instance"]
        PID2["pid_t: 67890<br/>Spotify.app instance"]
    end
    
    subgraph "Bridge Layer"
        VSMap["VolumeState.pidToIdentifier<br/>[pid_t: String]"]
    end
    
    subgraph "Persistence (Stable Keys)"
        BID1["com.apple.Music<br/>Bundle Identifier"]
        BID2["com.spotify.client<br/>Bundle Identifier"]
    end
    
    PID1 -->|"Mapped via"| VSMap
    PID2 -->|"Mapped via"| VSMap
    
    VSMap -->|"Resolves to"| BID1
    VSMap -->|"Resolves to"| BID2
    
    BID1 -->|"Persisted in"| JSON["settings.json"]
    BID2 -->|"Persisted in"| JSON
```

### Key Characteristics

**Process ID (PID) Keying:**
- Used for: `AudioEngine.taps`, `AudioEngine.appDeviceRouting`, `VolumeState.volumes`, `VolumeState.mutes`
- Lifetime: Process lifetime (changes on each app launch)
- Purpose: Track individual process instances for runtime control
- Example: `taps[12345]` refers to the specific Music.app process with PID 12345

**Bundle Identifier Keying:**
- Used for: `SettingsManager.appVolumes`, `SettingsManager.appDeviceRouting`, `SettingsManager.appMutes`, `SettingsManager.appEQSettings`
- Lifetime: Persistent across launches
- Purpose: Store settings that survive app restarts
- Example: `appVolumes["com.apple.Music"]` stores the volume for Music.app across all launches

**Bridge Mechanism:**
The `VolumeState.pidToIdentifier` dictionary maps PIDs to bundle identifiers, enabling bidirectional lookup:
- **PID → Bundle ID**: Used during state updates ([FineTune/Models/VolumeState.swift:20-30]())
- **Bundle ID → PID**: Used during settings application ([FineTune/Audio/AudioEngine.swift:176-223]())

**Sources:** [FineTune/Models/VolumeState.swift:7-14](), [FineTune/Audio/AudioEngine.swift:16-18](), [FineTune/Settings/SettingsManager.swift:13-19]()

---

## State Flow Patterns

### Volume Update Flow

```mermaid
sequenceDiagram
    participant UI as "MenuBarPopupView"
    participant Engine as "AudioEngine"
    participant VS as "VolumeState"
    participant SM as "SettingsManager"
    participant Tap as "ProcessTapController"
    participant Disk as "settings.json"
    
    UI->>Engine: "setVolume(app, volume)"
    Note over Engine: "app.id = PID<br/>app.persistenceIdentifier = Bundle ID"
    
    Engine->>VS: "setVolume(pid, volume, identifier)"
    
    VS->>VS: "volumes[pid] = volume"
    VS->>VS: "pidToIdentifier[pid] = identifier"
    VS->>SM: "setVolume(identifier, volume)"
    
    SM->>SM: "appVolumes[bundleID] = volume"
    SM->>SM: "scheduleSave()"
    Note over SM: "Debounce: 500ms"
    
    Engine->>Engine: "ensureTapExists(app, deviceUID)"
    Engine->>Tap: "tap.volume = volume"
    
    SM-->>Disk: "writeToDisk() after delay"
    
    Note over UI: "SwiftUI @Observable<br/>triggers UI update"
```

**Flow Steps:**
1. UI calls `AudioEngine.setVolume()` with `AudioApp` containing PID and bundle ID
2. `AudioEngine` delegates to `VolumeState.setVolume()` passing both PID and identifier
3. `VolumeState` updates runtime state (`volumes[pid]`) and mapping (`pidToIdentifier[pid]`)
4. `VolumeState` persists to `SettingsManager` using bundle ID
5. `SettingsManager` updates in-memory settings and schedules debounced write
6. `AudioEngine` ensures tap exists and applies volume to `ProcessTapController`
7. After 500ms, `SettingsManager` writes to disk (if no further changes)

**Sources:** [FineTune/Audio/AudioEngine.swift:112-118](), [FineTune/Models/VolumeState.swift:16-30](), [FineTune/Settings/SettingsManager.swift:32-35](), [FineTune/Settings/SettingsManager.swift:82-89]()

---

### Device Routing Update Flow

```mermaid
sequenceDiagram
    participant UI as "MenuBarPopupView"
    participant Engine as "AudioEngine"
    participant SM as "SettingsManager"
    participant Tap as "ProcessTapController"
    participant Disk as "settings.json"
    
    UI->>Engine: "setDevice(app, deviceUID)"
    
    Engine->>Engine: "Guard: appDeviceRouting[pid] != deviceUID"
    
    Engine->>Engine: "appDeviceRouting[pid] = deviceUID"
    Engine->>SM: "setDeviceRouting(identifier, deviceUID)"
    
    SM->>SM: "appDeviceRouting[bundleID] = deviceUID"
    SM->>SM: "scheduleSave()"
    
    alt "Tap exists"
        Engine->>Tap: "switchDevice(to: deviceUID)"
        Note over Tap: "Crossfade to new device<br/>(see Device Switching)"
        
        Tap-->>Engine: "Switch complete"
        
        Engine->>Engine: "Restore volume/mute from VolumeState"
        Engine->>Engine: "Update device volume/mute for VU meter"
    else "No tap exists"
        Engine->>Engine: "ensureTapExists(app, deviceUID)"
    end
    
    SM-->>Disk: "writeToDisk() after 500ms"
```

**Flow Steps:**
1. UI calls `AudioEngine.setDevice()` with new device UID
2. `AudioEngine` checks if device is already set (early return if unchanged)
3. `AudioEngine` updates runtime routing state (`appDeviceRouting[pid]`)
4. `SettingsManager` persists routing using bundle ID and schedules write
5. If tap exists: `ProcessTapController.switchDevice()` performs crossfade
6. After switch: Volume/mute state restored from `VolumeState`
7. Device volume/mute updated for accurate VU meter display

**Sources:** [FineTune/Audio/AudioEngine.swift:145-170](), [FineTune/Settings/SettingsManager.swift:41-44]()

---

### EQ Settings Update Flow

```mermaid
sequenceDiagram
    participant UI as "EQPanelView"
    participant Engine as "AudioEngine"
    participant Tap as "ProcessTapController"
    participant EQProc as "EQProcessor"
    participant SM as "SettingsManager"
    participant Disk as "settings.json"
    
    UI->>Engine: "setEQSettings(settings, app)"
    
    Engine->>Tap: "Guard: tap exists for app.id"
    Engine->>Tap: "updateEQSettings(settings)"
    
    Tap->>EQProc: "updateSettings(settings)"
    Note over EQProc: "Calculates coefficients<br/>Atomic pointer swap<br/>(RT-safe)"
    
    Engine->>SM: "setEQSettings(settings, identifier)"
    
    SM->>SM: "appEQSettings[bundleID] = settings"
    SM->>SM: "scheduleSave()"
    
    SM-->>Disk: "writeToDisk() after 500ms"
```

**Flow Steps:**
1. UI calls `AudioEngine.setEQSettings()` with `EQSettings` struct
2. `AudioEngine` finds `ProcessTapController` for the app's PID
3. `ProcessTapController` delegates to `EQProcessor.updateSettings()`
4. `EQProcessor` performs RT-safe coefficient calculation and atomic pointer swap
5. `SettingsManager` persists EQ settings using bundle ID
6. Debounced write to disk after 500ms

**Sources:** [FineTune/Audio/AudioEngine.swift:133-143](), [FineTune/Settings/SettingsManager.swift:59-62]()

---

## State Lifecycle

### Initialization and Settings Application

```mermaid
graph TB
    Start["App Launch"]
    
    Start --> CreateSM["Create SettingsManager"]
    CreateSM --> LoadDisk["loadFromDisk()<br/>Load settings.json"]
    
    LoadDisk --> CreateEngine["Create AudioEngine"]
    CreateEngine --> CreateVS["Create VolumeState<br/>(with SettingsManager ref)"]
    
    CreateVS --> StartMon["Start Monitors<br/>(Process, Device, Volume)"]
    
    StartMon --> ApplyLoop["applyPersistedSettings()<br/>Loop through active apps"]
    
    ApplyLoop --> CheckApplied{"PID in<br/>appliedPIDs?"}
    CheckApplied -->|Yes| Skip["Skip (already applied)"]
    CheckApplied -->|No| LoadDevice["Load saved device routing<br/>or assign to default"]
    
    LoadDevice --> LoadVol["volumeState.loadSavedVolume()<br/>volumeState.loadSavedMute()"]
    
    LoadVol --> CreateTap["ensureTapExists()<br/>Create ProcessTapController"]
    
    CreateTap --> TapSuccess{"Tap created?"}
    TapSuccess -->|Yes| MarkApplied["appliedPIDs.insert(pid)"]
    TapSuccess -->|No| RetryLater["Will retry on next<br/>applyPersistedSettings()"]
    
    MarkApplied --> ApplyState["Apply volume/mute/EQ<br/>to ProcessTapController"]
    
    ApplyState --> Next{"More apps?"}
    Next -->|Yes| ApplyLoop
    Next -->|No| Active["Application Active"]
```

**Initialization Sequence:**

1. **SettingsManager Creation** ([FineTune/Settings/SettingsManager.swift:21-26]()):
   - Determines settings file path: `~/Library/Application Support/FineTune/settings.json`
   - Calls `loadFromDisk()` to populate in-memory state
   - If file doesn't exist or is corrupted, initializes with empty `Settings` struct

2. **AudioEngine Creation** ([FineTune/Audio/AudioEngine.swift:26-73]()):
   - Receives `SettingsManager` reference via dependency injection
   - Creates `VolumeState` with `SettingsManager` reference
   - Creates monitoring services (`AudioProcessMonitor`, `AudioDeviceMonitor`, `DeviceVolumeMonitor`)
   - Starts monitors in correct order (device monitor before volume monitor to avoid race conditions)
   - Sets up callbacks for volume/mute/app/device changes

3. **Settings Application** ([FineTune/Audio/AudioEngine.swift:176-223]()):
   - `applyPersistedSettings()` called on initialization and when apps change
   - For each active app not in `appliedPIDs`:
     - Load saved device routing or assign to macOS default
     - Load saved volume/mute via `VolumeState.loadSavedVolume()` and `VolumeState.loadSavedMute()`
     - Call `ensureTapExists()` to create `ProcessTapController`
     - Apply volume/mute/EQ settings to tap
     - Mark PID as applied in `appliedPIDs` set (prevents duplicate application)

**Sources:** [FineTune/Audio/AudioEngine.swift:26-73](), [FineTune/Audio/AudioEngine.swift:176-223](), [FineTune/Settings/SettingsManager.swift:21-26](), [FineTune/Settings/SettingsManager.swift:64-80]()

---

### Runtime State Updates and Observability

All state management classes use SwiftUI's `@Observable` macro for reactive updates:

```mermaid
graph TB
    subgraph "Observable Classes"
        Engine["@Observable @MainActor<br/>AudioEngine"]
        VS["@Observable @MainActor<br/>VolumeState"]
        SM["@Observable @MainActor<br/>SettingsManager"]
    end
    
    subgraph "UI Layer"
        MBPV["MenuBarPopupView"]
        AppRow["AppRowWithLevelPolling"]
        EQPanel["EQPanelView"]
    end
    
    subgraph "Change Propagation"
        StateChange["State Change<br/>(volume, mute, device, EQ)"]
    end
    
    MBPV -->|"Binds to"| Engine
    AppRow -->|"Binds to"| Engine
    EQPanel -->|"Binds to"| Engine
    
    StateChange --> Engine
    StateChange --> VS
    StateChange --> SM
    
    Engine -->|"@Observable triggers"| MBPV
    Engine -->|"@Observable triggers"| AppRow
    VS -->|"@Observable triggers"| MBPV
    SM -->|"@Observable triggers"| MBPV
```

**Observability Characteristics:**

| Class | Annotation | Thread | Observable Properties | Triggers UI Update On |
|-------|-----------|--------|----------------------|----------------------|
| `AudioEngine` | `@Observable @MainActor` | Main | All public properties | App list changes, tap creation, device changes |
| `VolumeState` | `@Observable @MainActor` | Main | All dictionaries | Volume/mute changes |
| `SettingsManager` | `@Observable @MainActor` | Main | `settings` struct | Settings loads/saves |

**Thread Safety:**
- All state management classes are marked `@MainActor`, ensuring all mutations occur on the main thread
- This eliminates race conditions and simplifies SwiftUI binding
- Audio processing (`ProcessTapController`) operates on HAL I/O thread but only reads state via atomic operations

**Sources:** [FineTune/Audio/AudioEngine.swift:7-9](), [FineTune/Models/VolumeState.swift:4-6](), [FineTune/Settings/SettingsManager.swift:5-7]()

---

### Persistence and Debouncing

The persistence layer employs debounced writes to reduce disk I/O:

```mermaid
sequenceDiagram
    participant Code as "State Update"
    participant SM as "SettingsManager"
    participant Task as "saveTask"
    participant Disk as "settings.json"
    
    Code->>SM: "setVolume/setDevice/setMute/setEQSettings"
    SM->>SM: "Update in-memory settings"
    SM->>SM: "scheduleSave()"
    
    SM->>Task: "Cancel existing saveTask"
    SM->>Task: "Create new Task with 500ms delay"
    
    Note over Task: "Wait 500ms..."
    
    alt "No further changes"
        Task->>SM: "writeToDisk()"
        SM->>Disk: "JSONEncoder.encode(settings)"
        SM->>Disk: "write(options: .atomic)"
        Note over Disk: "Atomic write prevents<br/>partial file corruption"
    else "New change arrives"
        Code->>SM: "Another state update"
        SM->>Task: "Cancel current task"
        SM->>Task: "Restart 500ms delay"
        Note over Task: "Debounce resets"
    end
```

**Debouncing Implementation:**

1. **scheduleSave()** ([FineTune/Settings/SettingsManager.swift:82-89]()):
   - Cancels any existing `saveTask`
   - Creates new `Task` with 500ms delay
   - If not cancelled, calls `writeToDisk()`

2. **writeToDisk()** ([FineTune/Settings/SettingsManager.swift:99-111]()):
   - Creates directory if needed
   - Encodes `Settings` struct to JSON
   - Writes with `.atomic` option (writes to temp file, then renames atomically)

3. **flushSync()** ([FineTune/Settings/SettingsManager.swift:93-97]()):
   - Called on application termination
   - Cancels debounce task
   - Immediately writes pending changes
   - Prevents data loss on quit

**Atomic Write Protection:**
The `.atomic` write option ensures crash safety:
- Data is written to a temporary file first
- On success, temporary file is renamed to target path
- On failure, original file remains intact
- Prevents corrupted partial writes

**Sources:** [FineTune/Settings/SettingsManager.swift:82-111]()

---

### State Cleanup

State cleanup handles process termination and stale tap removal:

```mermaid
sequenceDiagram
    participant Monitor as "AudioProcessMonitor"
    participant Engine as "AudioEngine"
    participant Cleanup as "pendingCleanup"
    participant VS as "VolumeState"
    
    Monitor->>Engine: "onAppsChanged callback"
    Engine->>Engine: "cleanupStaleTaps()"
    
    Engine->>Engine: "activePIDs = Set(apps.map { $0.id })"
    Engine->>Engine: "stalePIDs = taps.keys - activePIDs"
    
    loop "For each stale PID"
        Engine->>Cleanup: "Check if already pending"
        
        alt "Not pending"
            Engine->>Cleanup: "pendingCleanup[pid] = Task"
            Note over Cleanup: "Wait 500ms grace period"
            
            Cleanup->>Engine: "Double-check still stale"
            
            alt "Still stale"
                Engine->>Engine: "taps[pid]?.invalidate()"
                Engine->>Engine: "taps.removeValue(forKey: pid)"
                Engine->>Engine: "appDeviceRouting.removeValue(forKey: pid)"
                Engine->>Cleanup: "pendingCleanup.removeValue(forKey: pid)"
            else "App reappeared"
                Engine->>Cleanup: "Cancel task"
                Note over Engine: "App restarted within<br/>500ms grace period"
            end
        end
    end
    
    loop "For each active PID"
        Engine->>Cleanup: "Cancel cleanup if pending"
        Note over Engine: "App reappeared,<br/>preserve state"
    end
    
    Engine->>Engine: "appliedPIDs = appliedPIDs ∩ (activePIDs ∪ pendingPIDs)"
    Engine->>VS: "volumeState.cleanup(keeping: activePIDs ∪ pendingPIDs)"
```

**Cleanup Mechanism:**

1. **Grace Period** ([FineTune/Audio/AudioEngine.swift:322-363]()):
   - 500ms delay before destroying tap for terminated process
   - Allows apps to restart quickly without full tap re-initialization
   - Preserves volume/mute state during restart

2. **Stale Detection** ([FineTune/Audio/AudioEngine.swift:323-324]()):
   - Compares `taps.keys` against active PIDs from `AudioProcessMonitor`
   - PIDs in `taps` but not in active apps are considered stale

3. **Cancellation on Reappearance** ([FineTune/Audio/AudioEngine.swift:327-332]()):
   - If app restarts before 500ms grace period expires, cleanup task is cancelled
   - Tap remains active, avoiding unnecessary destruction/recreation

4. **State Cleanup** ([FineTune/Audio/AudioEngine.swift:360-362]()):
   - `appliedPIDs` filtered to active + pending PIDs
   - `VolumeState.cleanup()` removes volume/mute/mapping entries for terminated processes
   - Only removes state after grace period expires

5. **VolumeState.cleanup()** ([FineTune/Models/VolumeState.swift:74-78]()):
   - Filters `volumes`, `mutes`, and `pidToIdentifier` dictionaries
   - Keeps only entries for PIDs in the provided set
   - Prevents unbounded memory growth from terminated processes

**Sources:** [FineTune/Audio/AudioEngine.swift:322-363](), [FineTune/Models/VolumeState.swift:74-78]()

---

## Component Details

### AudioEngine

`AudioEngine` serves as the central state coordinator, managing the relationship between runtime state, persistent state, and audio processing:

**State Management Responsibilities:**

| Responsibility | Implementation | Key Methods |
|---------------|----------------|-------------|
| Tap Management | `taps: [pid_t: ProcessTapController]` | `ensureTapExists()`, `cleanupStaleTaps()` |
| Device Routing | `appDeviceRouting: [pid_t: String]` | `setDevice()`, `getDeviceUID()` |
| Settings Application | `appliedPIDs: Set<pid_t>` | `applyPersistedSettings()` |
| Volume/Mute Delegation | Via `VolumeState` | `setVolume()`, `setMute()`, `getVolume()`, `getMute()` |
| EQ Settings Delegation | Via `SettingsManager` | `setEQSettings()`, `getEQSettings()` |
| Audio Levels | Aggregates from taps | `audioLevels`, `getAudioLevel()` |

**Key State Fields:**

```swift
// AudioEngine state fields (simplified)
private var taps: [pid_t: ProcessTapController] = [:]
private var appliedPIDs: Set<pid_t> = []
private var appDeviceRouting: [pid_t: String] = [:]
private var pendingCleanup: [pid_t: Task<Void, Never>] = [:]

let volumeState: VolumeState
let settingsManager: SettingsManager
```

**Initialization Dependencies** ([FineTune/Audio/AudioEngine.swift:26-31]()):
- Receives `SettingsManager` via dependency injection (or creates default)
- Creates `VolumeState` with `SettingsManager` reference
- Creates `DeviceVolumeMonitor` with `AudioDeviceMonitor` reference
- Establishes ownership hierarchy: `AudioEngine` → `VolumeState` → `SettingsManager`

**Sources:** [FineTune/Audio/AudioEngine.swift:7-364]()

---

### VolumeState

`VolumeState` bridges runtime PID-keyed state to persistent bundle ID-keyed state:

**Architecture Pattern:**

```mermaid
graph LR
    subgraph "VolumeState Internal State"
        Volumes["volumes: [pid_t: Float]"]
        Mutes["mutes: [pid_t: Bool]"]
        Mapping["pidToIdentifier: [pid_t: String]"]
    end
    
    subgraph "Operations"
        Get["getVolume(pid)<br/>getMute(pid)"]
        Set["setVolume(pid, value, identifier)<br/>setMute(pid, value, identifier)"]
        Load["loadSavedVolume(pid, identifier)<br/>loadSavedMute(pid, identifier)"]
    end
    
    subgraph "Persistence"
        SM["SettingsManager<br/>(Bundle ID keyed)"]
    end
    
    Get --> Volumes
    Get --> Mutes
    
    Set --> Volumes
    Set --> Mutes
    Set --> Mapping
    Set --> SM
    
    Load --> SM
    Load --> Volumes
    Load --> Mutes
    Load --> Mapping
```

**State Methods:**

| Method | Purpose | PID → Bundle ID Resolution | Persistence |
|--------|---------|---------------------------|-------------|
| `getVolume(pid)` | Read runtime volume | Not needed | No |
| `setVolume(pid, volume, identifier)` | Update runtime and persist | Stores mapping if provided | Yes |
| `loadSavedVolume(pid, identifier)` | Load from persistent storage | Stores mapping | No (reads only) |
| `getMute(pid)` | Read runtime mute | Not needed | No |
| `setMute(pid, muted, identifier)` | Update runtime and persist | Stores mapping if provided | Yes |
| `loadSavedMute(pid, identifier)` | Load from persistent storage | Stores mapping | No (reads only) |
| `cleanup(keeping)` | Remove stale PIDs | N/A | No |

**Identifier Resolution Logic** ([FineTune/Models/VolumeState.swift:20-30]()):
1. If `identifier` parameter provided: Store in `pidToIdentifier[pid]`
2. Otherwise: Look up existing mapping via `pidToIdentifier[pid]`
3. If bundle ID available (either way): Persist to `SettingsManager`

**Cleanup Strategy** ([FineTune/Models/VolumeState.swift:74-78]()):
- Filters all three dictionaries to keep only specified PIDs
- Called by `AudioEngine.cleanupStaleTaps()` after grace period
- Prevents memory leaks from terminated processes

**Sources:** [FineTune/Models/VolumeState.swift:1-79]()

---

### SettingsManager

`SettingsManager` provides JSON-based persistence with debounced writes and crash safety:

**Settings Structure:**

```swift
struct Settings: Codable {
    var version: Int = 4
    var appVolumes: [String: Float] = [:]           // bundleID → volume
    var appDeviceRouting: [String: String] = [:]    // bundleID → deviceUID
    var appMutes: [String: Bool] = [:]              // bundleID → isMuted
    var appEQSettings: [String: EQSettings] = [:]   // bundleID → EQ settings
}
```

**File Operations:**

| Operation | Method | Timing | Atomicity |
|-----------|--------|--------|-----------|
| Load | `loadFromDisk()` | Initialization | N/A |
| Save (debounced) | `scheduleSave()` → `writeToDisk()` | 500ms after last change | `.atomic` write |
| Save (immediate) | `flushSync()` | On app termination | `.atomic` write |
| Backup | `loadFromDisk()` error path | On load failure | Copy to `.backup.json` |

**Debouncing Implementation** ([FineTune/Settings/SettingsManager.swift:82-89]()):
```swift
private func scheduleSave() {
    saveTask?.cancel()
    saveTask = Task {
        try? await Task.sleep(for: .milliseconds(500))
        guard !Task.isCancelled else { return }
        writeToDisk()
    }
}
```

**Crash Safety Mechanisms:**
1. **Atomic Writes** ([FineTune/Settings/SettingsManager.swift:105]()): Write to temp file, then rename
2. **Corrupted File Backup** ([FineTune/Settings/SettingsManager.swift:73-77]()): Copy to `.backup.json` before resetting
3. **Synchronous Flush** ([FineTune/Settings/SettingsManager.swift:93-97]()): `flushSync()` called on termination

**File Path:**
- Default: `~/Library/Application Support/FineTune/settings.json`
- Override: Via `init(directory:)` for testing

**Sources:** [FineTune/Settings/SettingsManager.swift:1-112]()

---

## State Consistency Guarantees

FineTune maintains state consistency through several architectural patterns:

### Initialization Order

```mermaid
graph TD
    SM["1. SettingsManager<br/>Load from disk"]
    Engine["2. AudioEngine<br/>Create with SettingsManager ref"]
    VS["3. VolumeState<br/>Create with SettingsManager ref"]
    DM["4. AudioDeviceMonitor<br/>Start first"]
    DVM["5. DeviceVolumeMonitor<br/>Start after devices populated"]
    Apply["6. applyPersistedSettings()<br/>Apply to ProcessTapControllers"]
    
    SM --> Engine
    Engine --> VS
    VS --> DM
    DM --> DVM
    DVM --> Apply
```

**Order Significance:**
- `AudioDeviceMonitor` must start before `DeviceVolumeMonitor` to avoid race condition where volume monitor tries to read volumes before device list exists
- `applyPersistedSettings()` must run after all monitors are started to ensure device routing can be validated

**Sources:** [FineTune/Audio/AudioEngine.swift:32-72]()

### Idempotency

All state update methods are idempotent and can be called multiple times safely:

| Operation | Idempotency Mechanism |
|-----------|----------------------|
| `applyPersistedSettings()` | `appliedPIDs` set prevents duplicate application |
| `ensureTapExists()` | Early return if tap already exists |
| `setDevice()` | Early return if device already set |
| `setVolume()` | Overwrites existing value (idempotent by nature) |

**Sources:** [FineTune/Audio/AudioEngine.swift:176-223](), [FineTune/Audio/AudioEngine.swift:225-249](), [FineTune/Audio/AudioEngine.swift:145-147]()

### Thread Safety

All state mutations occur on the main thread via `@MainActor` annotation, with two exceptions:

1. **Audio HAL Callbacks**: `ProcessTapController` audio processing runs on HAL I/O thread but only reads state
2. **Atomic Operations**: Volume/mute/device volume reads in audio callback use atomic loads

**Sources:** [FineTune/Audio/AudioEngine.swift:8](), [FineTune/Models/VolumeState.swift:5](), [FineTune/Settings/SettingsManager.swift:6]()

---

# Page: Device Management

# Device Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FineTune/Audio/AudioDeviceMonitor.swift](FineTune/Audio/AudioDeviceMonitor.swift)
- [FineTune/Audio/DeviceVolumeMonitor.swift](FineTune/Audio/DeviceVolumeMonitor.swift)

</details>



## Purpose and Scope

This document describes how FineTune discovers, monitors, and controls macOS audio output devices. Device management is handled by two specialized monitor classes: `AudioDeviceMonitor` for device enumeration and `DeviceVolumeMonitor` for tracking device states (volume, mute, default device).

For information about how devices are used in audio routing and per-application output selection, see [Audio Processing Pipeline](#2.2). For details on the UI components that display device information, see [Volume Controls](#5.2).

---

## Architecture Overview

Device management in FineTune is split into two complementary services that work together to provide complete device awareness and control:

```mermaid
graph TB
    subgraph "AudioEngine Orchestration"
        Engine["AudioEngine<br/>@MainActor"]
    end
    
    subgraph "Device Discovery"
        ADM["AudioDeviceMonitor<br/>@Observable @MainActor"]
        DeviceList["outputDevices: [AudioDevice]"]
        ByUID["devicesByUID: [String: AudioDevice]"]
        ByID["devicesByID: [AudioDeviceID: AudioDevice]"]
        IconCache["DeviceIconCache<br/>LRU Cache"]
    end
    
    subgraph "State Monitoring"
        DVM["DeviceVolumeMonitor<br/>@Observable @MainActor"]
        Volumes["volumes: [AudioDeviceID: Float]"]
        Mutes["muteStates: [AudioDeviceID: Bool]"]
        DefaultDev["defaultDeviceID: AudioDeviceID"]
        DefaultUID["defaultDeviceUID: String?"]
    end
    
    subgraph "Core Audio HAL"
        HAL["AudioObjectID.system"]
        DeviceProps["kAudioHardwarePropertyDevices"]
        VolumeProps["kAudioHardwareServiceDeviceProperty_VirtualMainVolume"]
        MuteProps["kAudioDevicePropertyMute"]
        DefaultProps["kAudioHardwarePropertyDefaultOutputDevice"]
    end
    
    Engine -->|"owns"| ADM
    Engine -->|"owns"| DVM
    DVM -->|"depends on"| ADM
    
    ADM -->|"maintains"| DeviceList
    ADM -->|"maintains"| ByUID
    ADM -->|"maintains"| ByID
    ADM -->|"uses"| IconCache
    
    DVM -->|"tracks"| Volumes
    DVM -->|"tracks"| Mutes
    DVM -->|"tracks"| DefaultDev
    DVM -->|"tracks"| DefaultUID
    
    ADM -->|"listens to"| DeviceProps
    DVM -->|"listens to"| VolumeProps
    DVM -->|"listens to"| MuteProps
    DVM -->|"listens to"| DefaultProps
    
    DeviceProps -.->|"from"| HAL
    VolumeProps -.->|"from"| HAL
    MuteProps -.->|"from"| HAL
    DefaultProps -.->|"from"| HAL
```

**Sources:** [FineTune/Audio/AudioDeviceMonitor.swift:1-143](), [FineTune/Audio/DeviceVolumeMonitor.swift:1-363]()

---

## Device Discovery and Enumeration

### AudioDeviceMonitor Overview

`AudioDeviceMonitor` is responsible for discovering all available audio output devices and maintaining synchronized lookup structures. It provides O(1) device lookup by both UID and AudioDeviceID, which is critical for performance when routing audio streams.

| Property | Type | Purpose |
|----------|------|---------|
| `outputDevices` | `[AudioDevice]` | Primary list of all available output devices, sorted alphabetically |
| `devicesByUID` | `[String: AudioDevice]` | O(1) lookup by device UID (persistent identifier) |
| `devicesByID` | `[AudioDeviceID: AudioDevice]` | O(1) lookup by AudioDeviceID (runtime identifier) |
| `onDeviceDisconnected` | Closure | Callback invoked when a device is removed (passes UID and name) |

**Sources:** [FineTune/Audio/AudioDeviceMonitor.swift:8-15]()

### Device Enumeration Process

The device enumeration process filters and categorizes devices based on Core Audio properties:

```mermaid
flowchart TD
    Start["AudioDeviceMonitor.refresh()"]
    ReadList["AudioObjectID.readDeviceList()"]
    
    Start --> ReadList
    
    ReadList --> Loop["For each deviceID"]
    
    Loop --> CheckOutput{"hasOutputStreams()?"}
    CheckOutput -->|"No"| Skip1["Skip device"]
    CheckOutput -->|"Yes"| CheckAggregate{"isAggregateDevice()?"}
    
    CheckAggregate -->|"Yes"| Skip2["Skip device"]
    CheckAggregate -->|"No"| CheckVirtual{"isVirtualDevice()?"}
    
    CheckVirtual -->|"Yes"| Skip3["Skip device<br/>(Teams, BlackHole, etc)"]
    CheckVirtual -->|"No"| ReadProps["Read deviceID.readDeviceUID()<br/>Read deviceID.readDeviceName()"]
    
    ReadProps --> GetIcon["DeviceIconCache.shared.icon(for: uid)<br/>or suggestedIconSymbol()"]
    
    GetIcon --> CreateDevice["Create AudioDevice<br/>(id, uid, name, icon)"]
    
    CreateDevice --> AddToList["Add to devices array"]
    
    AddToList --> MoreDevices{"More devices?"}
    MoreDevices -->|"Yes"| Loop
    MoreDevices -->|"No"| Sort["Sort by name (case-insensitive)"]
    
    Sort --> BuildLookups["Build devicesByUID dictionary<br/>Build devicesByID dictionary"]
    
    BuildLookups --> UpdateKnown["Update knownDeviceUIDs set"]
    
    Skip1 --> MoreDevices
    Skip2 --> MoreDevices
    Skip3 --> MoreDevices
```

**Device Filtering Rules:**

1. **Output Streams Required:** Device must have at least one output stream
2. **No Aggregate Devices:** Aggregate devices created by FineTune itself are excluded
3. **No Virtual Devices:** Virtual audio devices (Microsoft Teams Audio, BlackHole) are filtered out by default

**Sources:** [FineTune/Audio/AudioDeviceMonitor.swift:75-116]()

### Device Disconnection Detection

`AudioDeviceMonitor` detects device disconnections by comparing device UID sets before and after a refresh:

```mermaid
sequenceDiagram
    participant HAL as "Core Audio HAL"
    participant Listener as "deviceListListenerBlock"
    participant Monitor as "AudioDeviceMonitor"
    participant Callback as "onDeviceDisconnected"
    
    HAL->>Listener: "Device list changed"
    Listener->>Monitor: "handleDeviceListChanged()"
    
    Monitor->>Monitor: "previousUIDs = knownDeviceUIDs"
    Monitor->>Monitor: "Capture device names map"
    Monitor->>Monitor: "refresh() - enumerate devices"
    Monitor->>Monitor: "currentUIDs = knownDeviceUIDs"
    
    Monitor->>Monitor: "disconnectedUIDs = previousUIDs - currentUIDs"
    
    loop "For each disconnected UID"
        Monitor->>Callback: "onDeviceDisconnected(uid, name)"
    end
```

This mechanism enables `AudioEngine` to react to device disconnections and reroute affected applications to alternative devices.

**Sources:** [FineTune/Audio/AudioDeviceMonitor.swift:118-137]()

---

## Volume and Mute State Monitoring

### DeviceVolumeMonitor Overview

`DeviceVolumeMonitor` tracks volume and mute states for all output devices, as well as the system default output device. It uses Core Audio property listeners to receive immediate notifications when device states change.

| Property | Type | Purpose |
|----------|------|---------|
| `volumes` | `[AudioDeviceID: Float]` | Current volume (0.0-1.0) for each device |
| `muteStates` | `[AudioDeviceID: Bool]` | Current mute state for each device |
| `defaultDeviceID` | `AudioDeviceID` | Current system default output device ID |
| `defaultDeviceUID` | `String?` | Cached UID of default device (avoids redundant Core Audio calls) |
| `onVolumeChanged` | Closure | Callback when any device volume changes |
| `onMuteChanged` | Closure | Callback when any device mute state changes |

**Sources:** [FineTune/Audio/DeviceVolumeMonitor.swift:8-25]()

### Property Listener Architecture

`DeviceVolumeMonitor` maintains separate listener dictionaries for volume and mute properties on each device:

```mermaid
graph TB
    subgraph "DeviceVolumeMonitor State"
        VolumeListeners["volumeListeners:<br/>[AudioDeviceID: AudioObjectPropertyListenerBlock]"]
        MuteListeners["muteListeners:<br/>[AudioDeviceID: AudioObjectPropertyListenerBlock]"]
        DefaultListener["defaultDeviceListenerBlock:<br/>AudioObjectPropertyListenerBlock"]
    end
    
    subgraph "Core Audio Properties"
        VolumeAddr["volumeAddress<br/>kAudioHardwareServiceDeviceProperty_VirtualMainVolume<br/>kAudioDevicePropertyScopeOutput"]
        MuteAddr["muteAddress<br/>kAudioDevicePropertyMute<br/>kAudioDevicePropertyScopeOutput"]
        DefaultAddr["defaultDeviceAddress<br/>kAudioHardwarePropertyDefaultOutputDevice<br/>kAudioObjectPropertyScopeGlobal"]
    end
    
    subgraph "Callbacks"
        VolChanged["handleVolumeChanged(for: AudioDeviceID)"]
        MuteChanged["handleMuteChanged(for: AudioDeviceID)"]
        DefaultChanged["handleDefaultDeviceChanged()"]
    end
    
    VolumeListeners -->|"registered on"| VolumeAddr
    MuteListeners -->|"registered on"| MuteAddr
    DefaultListener -->|"registered on"| DefaultAddr
    
    VolumeAddr -.->|"triggers"| VolChanged
    MuteAddr -.->|"triggers"| MuteChanged
    DefaultAddr -.->|"triggers"| DefaultChanged
    
    VolChanged -->|"updates volumes dictionary<br/>calls onVolumeChanged"| VolumeListeners
    MuteChanged -->|"updates muteStates dictionary<br/>calls onMuteChanged"| MuteListeners
    DefaultChanged -->|"updates defaultDeviceID/UID"| DefaultListener
```

**Key Implementation Details:**

- Each listener block is stored in the monitor to prevent premature deallocation
- Listeners are added/removed dynamically as devices connect/disconnect
- All listener callbacks dispatch to `@MainActor` to ensure thread-safe state updates

**Sources:** [FineTune/Audio/DeviceVolumeMonitor.swift:30-55](), [FineTune/Audio/DeviceVolumeMonitor.swift:224-306]()

### Device List Synchronization

`DeviceVolumeMonitor` uses Swift's `withObservationTracking` to automatically synchronize its listener set with the current device list:

```mermaid
flowchart TD
    Start["startObservingDeviceList()"]
    Setup["isObservingDeviceList = true"]
    
    Start --> Setup
    Setup --> ObserveCall["withObservationTracking { }"]
    
    ObserveCall --> Access["Access deviceMonitor.outputDevices"]
    Access --> OnChange["onChange: { }"]
    
    OnChange --> Check{"isObservingDeviceList?"}
    Check -->|"No"| End["Stop observation"]
    Check -->|"Yes"| Refresh["refreshDeviceListeners()"]
    
    Refresh --> Compare["currentDeviceIDs vs trackedIDs"]
    Compare --> AddNew["Add listeners for new devices"]
    Compare --> RemoveStale["Remove listeners for stale devices"]
    
    AddNew --> ReadStates["readAllStates()"]
    RemoveStale --> ReadStates
    
    ReadStates --> Recurse["Call observe() again"]
    Recurse --> ObserveCall
```

This recursive observation pattern ensures that listener registration/removal happens automatically whenever the device list changes, eliminating the need for manual synchronization.

**Sources:** [FineTune/Audio/DeviceVolumeMonitor.swift:338-357](), [FineTune/Audio/DeviceVolumeMonitor.swift:194-222]()

---

## Device Control Operations

`DeviceVolumeMonitor` provides three control operations that modify device state through the Core Audio HAL:

### Volume Control

```swift
// Method signature
func setVolume(for deviceID: AudioDeviceID, to volume: Float)

// Implementation flow:
// 1. Validate deviceID.isValid
// 2. Call deviceID.setOutputVolumeScalar(volume)
// 3. Update local volumes dictionary on success
```

**Sources:** [FineTune/Audio/DeviceVolumeMonitor.swift:121-133]()

### Mute Control

```swift
// Method signature
func setMute(for deviceID: AudioDeviceID, to muted: Bool)

// Implementation flow:
// 1. Validate deviceID.isValid
// 2. Call deviceID.setMuteState(muted)
// 3. Update local muteStates dictionary on success
```

**Sources:** [FineTune/Audio/DeviceVolumeMonitor.swift:151-163]()

### Default Device Selection

```swift
// Method signature
func setDefaultDevice(_ deviceID: AudioDeviceID)

// Implementation flow:
// 1. Validate deviceID.isValid
// 2. Call AudioDeviceID.setDefaultOutputDevice(deviceID)
// 3. Device change triggers defaultDeviceListenerBlock
// 4. handleDefaultDeviceChanged() updates defaultDeviceID/UID
```

**Sources:** [FineTune/Audio/DeviceVolumeMonitor.swift:136-148](), [FineTune/Audio/DeviceVolumeMonitor.swift:189-192]()

---

## Special Handling: Bluetooth Devices

Bluetooth audio devices require special handling due to firmware handshake delays after connection. The Core Audio HAL may report default values (volume = 1.0) for 50-200ms while the Bluetooth firmware exchange completes.

### Bluetooth Device Detection and Re-reading

```mermaid
sequenceDiagram
    participant DM as "DeviceMonitor"
    participant DVM as "DeviceVolumeMonitor"
    participant HAL as "Core Audio HAL"
    
    Note over DM: "New Bluetooth device connected"
    DM->>DVM: "outputDevices changed"
    DVM->>DVM: "refreshDeviceListeners()"
    DVM->>DVM: "readAllStates()"
    
    DVM->>HAL: "deviceID.readOutputVolumeScalar()"
    HAL-->>DVM: "1.0 (default, not actual)"
    
    DVM->>HAL: "deviceID.readTransportType()"
    HAL-->>DVM: ".bluetooth or .bluetoothLE"
    
    DVM->>DVM: "Schedule Task.sleep(200ms)"
    
    Note over DVM: "Wait for BT firmware handshake"
    
    DVM->>HAL: "deviceID.readOutputVolumeScalar()"
    HAL-->>DVM: "0.65 (actual volume)"
    
    DVM->>DVM: "volumes[deviceID] = 0.65"
    DVM->>DVM: "logger.debug(confirmed volume)"
```

**Implementation:**

The `readAllStates()` method checks each device's transport type using `readTransportType()`. For Bluetooth devices (`.bluetooth` or `.bluetoothLE`), it schedules a delayed re-read after 200ms to capture the actual volume once the firmware handshake completes.

**Sources:** [FineTune/Audio/DeviceVolumeMonitor.swift:311-336]()

---

## Lifecycle and Integration

### Initialization Sequence

Both device monitors are initialized and started by `AudioEngine` during application startup:

```mermaid
sequenceDiagram
    participant App as "FineTuneApp"
    participant Engine as "AudioEngine"
    participant ADM as "AudioDeviceMonitor"
    participant DVM as "DeviceVolumeMonitor"
    
    App->>Engine: "init(settingsManager)"
    Engine->>ADM: "AudioDeviceMonitor()"
    Engine->>DVM: "DeviceVolumeMonitor(deviceMonitor: ADM)"
    
    Note over Engine: "Task @MainActor startup"
    
    Engine->>ADM: "start()"
    ADM->>ADM: "refresh() - enumerate devices"
    ADM->>ADM: "Add kAudioHardwarePropertyDevices listener"
    
    Engine->>DVM: "start()"
    DVM->>DVM: "refreshDefaultDevice()"
    DVM->>DVM: "refreshDeviceListeners()"
    DVM->>DVM: "Add default device listener"
    DVM->>DVM: "startObservingDeviceList()"
```

**Critical Ordering:** `AudioDeviceMonitor` must start before `DeviceVolumeMonitor` to ensure the device list is populated before volume listeners are registered.

**Sources:** [FineTune/Audio/AudioDeviceMonitor.swift:31-53](), [FineTune/Audio/DeviceVolumeMonitor.swift:61-92]()

### Shutdown Sequence

On application termination, both monitors clean up their Core Audio listeners:

| Monitor | Cleanup Actions |
|---------|----------------|
| `AudioDeviceMonitor` | Remove `kAudioHardwarePropertyDevices` listener, clear `outputDevices` |
| `DeviceVolumeMonitor` | Set `isObservingDeviceList = false`, remove default device listener, remove all volume/mute listeners, clear state dictionaries |

**Sources:** [FineTune/Audio/AudioDeviceMonitor.swift:56-63](), [FineTune/Audio/DeviceVolumeMonitor.swift:94-118]()

---

## Integration with AudioEngine

`AudioEngine` uses device information and state changes to manage per-application audio routing:

**Key Integration Points:**

1. **Device Selection:** UI allows users to select output device per app; `AudioEngine` looks up device UID using `AudioDeviceMonitor.device(for:)` and calls `ProcessTapController.switchDevice(to:)`

2. **Device Disconnection:** `AudioDeviceMonitor.onDeviceDisconnected` callback triggers `AudioEngine.handleDeviceDisconnected(uid:)`, which reroutes affected apps to the system default device

3. **Volume Compensation:** Device volumes from `DeviceVolumeMonitor` are used in gain calculations within `ProcessTapController` to compensate for device-level volume settings

4. **Default Device Tracking:** `DeviceVolumeMonitor.defaultDeviceUID` provides the fallback routing target when no specific device is configured for an application

For detailed information on how device routing is applied in the audio processing pipeline, see [Audio Processing Pipeline](#2.2) and [ProcessTapController](#3.2).

**Sources:** [FineTune/Audio/AudioDeviceMonitor.swift:66-73](), [FineTune/Audio/DeviceVolumeMonitor.swift:17-25]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FineTune/Audio/AudioEngine.swift](FineTune/Audio/AudioEngine.swift)
- [FineTune/Audio/BiquadMath.swift](FineTune/Audio/BiquadMath.swift)
- [FineTune/Audio/EQProcessor.swift](FineTune/Audio/EQProcessor.swift)
- [FineTune/Audio/ProcessTapController.swift](FineTune/Audio/ProcessTapController.swift)
- [FineTune/Models/EQPreset.swift](FineTune/Models/EQPreset.swift)
- [FineTune/Models/VolumeState.swift](FineTune/Models/VolumeState.swift)
- [FineTune/Settings/SettingsManager.swift](FineTune/Settings/SettingsManager.swift)

</details>



## Purpose and Scope

This document provides in-depth coverage of FineTune's core audio processing and management components. These components form the foundation of the application's audio manipulation capabilities, implementing real-time audio processing, state management, and persistence.

For information about how these components are initialized and coordinated at application startup, see [Application Entry Point](#6.1). For UI components that interact with these core systems, see [User Interface](#5). For monitoring services that provide system state to these components, see [Monitoring Services](#4).

**Sources:** [FineTune/Audio/AudioEngine.swift:1-364](), [FineTune/Audio/ProcessTapController.swift:1-100]()

## Overview

FineTune's core architecture consists of four primary component systems:

| Component | Primary File | Key Responsibility |
|-----------|--------------|-------------------|
| `AudioEngine` | [FineTune/Audio/AudioEngine.swift]() | Central orchestrator managing all audio processing instances and coordinating monitoring services |
| `ProcessTapController` | [FineTune/Audio/ProcessTapController.swift]() | Per-application audio interception, real-time processing pipeline, and seamless device switching |
| `EQProcessor` | [FineTune/Audio/EQProcessor.swift]() | RT-safe 10-band graphic equalizer with biquad filter processing |
| `SettingsManager` | [FineTune/Settings/SettingsManager.swift]() | JSON-based persistence with debounced writes and crash-safe storage |

Supporting components include:

- `VolumeState` [FineTune/Models/VolumeState.swift]() - Runtime volume/mute state with dual-keyed architecture (PIDs ↔ bundle IDs)
- `BiquadMath` [FineTune/Audio/BiquadMath.swift]() - Mathematical calculations for EQ filter coefficients
- `EQSettings` and `EQPreset` [FineTune/Models/EQPreset.swift]() - Data models for EQ configuration

**Sources:** [FineTune/Audio/AudioEngine.swift:9-73](), [FineTune/Audio/ProcessTapController.swift:5-143](), [FineTune/Audio/EQProcessor.swift:7-54](), [FineTune/Settings/SettingsManager.swift:7-26]()

## Component Relationships

### Core Component Architecture

```mermaid
graph TB
    subgraph "Central Orchestrator"
        AE["AudioEngine<br/>@Observable @MainActor"]
    end
    
    subgraph "Per-App Processing"
        PTC1["ProcessTapController<br/>pid_t → instance"]
        PTC2["ProcessTapController<br/>pid_t → instance"]
        PTCn["ProcessTapController<br/>pid_t → instance"]
    end
    
    subgraph "Audio Processing Pipeline"
        EQP["EQProcessor<br/>10-band biquad filters"]
        BQM["BiquadMath<br/>coefficient calculation"]
    end
    
    subgraph "State Management"
        VS["VolumeState<br/>runtime pid_t → Float/Bool"]
        SM["SettingsManager<br/>persistent String → values"]
        Disk["settings.json<br/>atomic writes"]
    end
    
    subgraph "Monitoring Services"
        APM["AudioProcessMonitor"]
        ADM["AudioDeviceMonitor"]
        DVM["DeviceVolumeMonitor"]
    end
    
    AE -->|"owns taps[pid_t]"| PTC1
    AE -->|"owns taps[pid_t]"| PTC2
    AE -->|"owns taps[pid_t]"| PTCn
    
    AE -->|"owns"| VS
    AE -->|"owns"| SM
    AE -->|"owns"| APM
    AE -->|"owns"| ADM
    AE -->|"owns"| DVM
    
    PTC1 -->|"contains"| EQP
    PTC2 -->|"contains"| EQP
    PTCn -->|"contains"| EQP
    
    EQP -->|"uses"| BQM
    
    VS -->|"persists via"| SM
    SM -->|"debounced 500ms"| Disk
    
    APM -->|"onAppsChanged"| AE
    ADM -->|"onDeviceDisconnected"| AE
    DVM -->|"onVolumeChanged"| AE
    DVM -->|"onMuteChanged"| AE
```

The `AudioEngine` maintains a dictionary `taps: [pid_t: ProcessTapController]` where each process ID maps to its own audio processing instance. When an application is detected by `AudioProcessMonitor`, `AudioEngine` creates a `ProcessTapController` for that process, which in turn creates its own `EQProcessor` instance.

**Sources:** [FineTune/Audio/AudioEngine.swift:9-31](), [FineTune/Audio/ProcessTapController.swift:20-143](), [FineTune/Audio/EQProcessor.swift:34-45]()

### AudioEngine State Management

```mermaid
graph LR
    subgraph "AudioEngine Properties"
        taps["taps: [pid_t: ProcessTapController]"]
        routing["appDeviceRouting: [pid_t: String]"]
        applied["appliedPIDs: Set<pid_t>"]
        pending["pendingCleanup: [pid_t: Task]"]
    end
    
    subgraph "Owned State Objects"
        VS["volumeState: VolumeState"]
        SM["settingsManager: SettingsManager"]
    end
    
    subgraph "Owned Monitors"
        PM["processMonitor: AudioProcessMonitor"]
        DM["deviceMonitor: AudioDeviceMonitor"]
        VM["deviceVolumeMonitor: DeviceVolumeMonitor"]
    end
    
    taps -->|"runtime instances"| VS
    routing -->|"pid → deviceUID"| SM
    applied -->|"persistence tracking"| VS
    
    VS -->|"volumes/mutes"| SM
    
    PM -->|"activeApps"| taps
    DM -->|"outputDevices"| routing
    VM -->|"device volumes"| taps
```

`AudioEngine` maintains several key data structures:
- `taps` dictionary maps process IDs to active `ProcessTapController` instances [FineTune/Audio/AudioEngine.swift:16]()
- `appDeviceRouting` tracks which device each app is assigned to [FineTune/Audio/AudioEngine.swift:18]()
- `appliedPIDs` prevents duplicate settings application [FineTune/Audio/AudioEngine.swift:17]()
- `pendingCleanup` provides 500ms grace period before destroying stale taps [FineTune/Audio/AudioEngine.swift:19]()

**Sources:** [FineTune/Audio/AudioEngine.swift:9-31](), [FineTune/Audio/AudioEngine.swift:322-363]()

## AudioEngine: Central Orchestrator

The `AudioEngine` class serves as the main coordinator between monitoring services, audio processing instances, and persistence. Detailed coverage is in [AudioEngine](#3.1).

### Key Responsibilities

1. **Tap Lifecycle Management**: Creates `ProcessTapController` instances when audio applications are detected [FineTune/Audio/AudioEngine.swift:225-249]()
2. **Settings Application**: Loads persisted settings and applies them to active taps [FineTune/Audio/AudioEngine.swift:176-223]()
3. **Device Switching**: Coordinates device changes across all affected applications [FineTune/Audio/AudioEngine.swift:145-170]()
4. **Stale Tap Cleanup**: Implements grace period logic to prevent unnecessary teardown/recreation [FineTune/Audio/AudioEngine.swift:322-363]()

### Public API Surface

```swift
// Volume control
func setVolume(for app: AudioApp, to volume: Float)
func getVolume(for app: AudioApp) -> Float

// Mute control
func setMute(for app: AudioApp, to muted: Bool)
func getMute(for app: AudioApp) -> Bool

// EQ control
func setEQSettings(_ settings: EQSettings, for app: AudioApp)
func getEQSettings(for app: AudioApp) -> EQSettings

// Device routing
func setDevice(for app: AudioApp, deviceUID: String)
func getDeviceUID(for app: AudioApp) -> String?

// Audio levels for VU meters
func getAudioLevel(for app: AudioApp) -> Float
var audioLevels: [pid_t: Float] { get }
```

All methods are `@MainActor` isolated, ensuring thread-safe access from SwiftUI views.

**Sources:** [FineTune/Audio/AudioEngine.swift:112-143]()

## ProcessTapController: Per-Application Audio Processing

The `ProcessTapController` is the most complex component (importance score: 38.58), implementing Core Audio process taps, real-time audio manipulation, and seamless device switching. Detailed coverage is in [ProcessTapController](#3.2).

### Core Audio Integration

```mermaid
graph TB
    subgraph "ProcessTapController State"
        app["app: AudioApp"]
        targetUID["targetDeviceUID: String"]
        currentUID["currentDeviceUID: String?"]
    end
    
    subgraph "Primary Tap Resources"
        tapID["processTapID: AudioObjectID"]
        aggID["aggregateDeviceID: AudioObjectID"]
        procID["deviceProcID: AudioDeviceIOProcID?"]
        tapDesc["tapDescription: CATapDescription?"]
    end
    
    subgraph "Secondary Tap (Crossfade Only)"
        secTapID["secondaryTapID: AudioObjectID"]
        secAggID["secondaryAggregateID: AudioObjectID"]
        secProcID["secondaryDeviceProcID: AudioDeviceIOProcID?"]
    end
    
    subgraph "RT-Safe State"
        volume["_volume: Float"]
        muted["_isMuted: Bool"]
        forceSilence["_forceSilence: Bool"]
        peakLevel["_peakLevel: Float"]
        crossfade["_crossfadeProgress: Float"]
    end
    
    subgraph "Processing Components"
        eqProc["eqProcessor: EQProcessor?"]
    end
    
    app --> tapID
    targetUID --> aggID
    
    tapID -->|"CATapDescription"| tapDesc
    aggID -->|"AudioDeviceIOProcID"| procID
    
    procID -->|"audio callback"| volume
    procID -->|"audio callback"| muted
    procID -->|"audio callback"| peakLevel
    
    eqProc -->|"RT-safe processing"| procID
    
    secTapID -.->|"during crossfade"| crossfade
    secAggID -.->|"during crossfade"| crossfade
```

**Sources:** [FineTune/Audio/ProcessTapController.swift:20-117]()

### Real-Time Safety Model

The `ProcessTapController` implements strict RT-safety constraints in its audio callbacks [FineTune/Audio/ProcessTapController.swift:708-825]():

**Prohibited Operations in Audio Callbacks:**
- Memory allocation (malloc, Array.append, String operations)
- Lock acquisition (mutexes, semaphores)
- Objective-C messaging
- Logging or print statements
- File/network I/O

**RT-Safe Patterns Used:**
- Atomic `Float` reads via `nonisolated(unsafe)` variables [FineTune/Audio/ProcessTapController.swift:33-67]()
- Pre-allocated delay buffers for EQ processing [FineTune/Audio/EQProcessor.swift:26-42]()
- Atomic pointer swaps for coefficient updates [FineTune/Audio/EQProcessor.swift:69-79]()

### Audio Processing Pipeline

```mermaid
flowchart LR
    Input["App Audio Input<br/>Float32 Stereo"]
    
    ForceSilence{"`_forceSilence?`"}
    Muted{"`_isMuted?`"}
    VUMeter["VU Meter Tracking<br/>_peakLevel update"]
    
    Crossfade["Crossfade Multiplier<br/>cos(progress * π/2)"]
    VolumeRamp["Volume Ramping<br/>one-pole lowpass"]
    Compensation["Device Volume Comp<br/>_deviceVolumeCompensation"]
    SoftLimit["Soft Limiter<br/>if volume > 1.0"]
    
    EQ["EQ Processing<br/>vDSP_biquad (L+R)"]
    
    Output["Device Output<br/>via Aggregate Device"]
    
    Input --> ForceSilence
    ForceSilence -->|"false"| VUMeter
    ForceSilence -->|"true"| Silence1["memset(0)"]
    
    VUMeter --> Muted
    Muted -->|"false"| Crossfade
    Muted -->|"true"| Silence2["memset(0)"]
    
    Crossfade --> VolumeRamp
    VolumeRamp --> Compensation
    Compensation --> SoftLimit
    SoftLimit --> EQ
    
    EQ --> Output
    Silence1 --> Output
    Silence2 --> Output
```

The pipeline is implemented in `processAudio()` [FineTune/Audio/ProcessTapController.swift:719-825]() and `processAudioSecondary()` [FineTune/Audio/ProcessTapController.swift:827-904]() for the crossfade secondary tap.

**Sources:** [FineTune/Audio/ProcessTapController.swift:719-825](), [FineTune/Audio/ProcessTapController.swift:827-904]()

### Dual-Tap Crossfade Architecture

When switching output devices, `ProcessTapController` creates a secondary tap on the new device before destroying the primary tap. This prevents audio from leaking to the system default output.

**Crossfade Timing:**
- Duration: 50ms default, configurable via `FineTuneCrossfadeDuration` UserDefault [FineTune/Audio/ProcessTapController.swift:7-13]()
- Primary fade: `cos(progress * π/2)` from 1.0 → 0.0
- Secondary fade: `sin(progress * π/2)` from 0.0 → 1.0
- Sample-accurate: Secondary callback drives `_crossfadeProgress` [FineTune/Audio/ProcessTapController.swift:129-131]()

**Warmup Period:**
- Standard devices: 50ms
- Bluetooth devices: 300ms (extended for connection latency)
- Minimum samples processed: 2048 (~43ms at 48kHz) [FineTune/Audio/ProcessTapController.swift:135-136]()

**Sources:** [FineTune/Audio/ProcessTapController.swift:242-390](), [FineTune/Audio/ProcessTapController.swift:392-486]()

## EQ System: Real-Time Audio Filtering

The EQ system provides 10-band graphic equalization using Apple's Accelerate framework. Detailed coverage is in [EQ System](#3.3).

### Component Structure

```mermaid
graph TB
    subgraph "Data Models"
        EQSettings["EQSettings<br/>bandGains: [Float]<br/>isEnabled: Bool"]
        EQPreset["EQPreset enum<br/>20 presets, 5 categories"]
    end
    
    subgraph "Processing"
        EQProc["EQProcessor<br/>RT-safe processing"]
        BQMath["BiquadMath<br/>coefficient calculation"]
    end
    
    subgraph "Accelerate Framework"
        vDSPSetup["vDSP_biquad_Setup<br/>50 coefficients"]
        vDSPBiquad["vDSP_biquad()<br/>SIMD processing"]
    end
    
    subgraph "RT-Safe State"
        eqSetup["_eqSetup: vDSP_biquad_Setup?<br/>nonisolated(unsafe)"]
        enabled["_isEnabled: Bool<br/>nonisolated(unsafe)"]
        delayL["delayBufferL: UnsafeMutablePointer<Float>"]
        delayR["delayBufferR: UnsafeMutablePointer<Float>"]
    end
    
    EQPreset -->|"generates"| EQSettings
    
    EQSettings -->|"updateSettings()"| EQProc
    EQProc -->|"calculates"| BQMath
    BQMath -->|"50 doubles (10 bands)"| vDSPSetup
    
    vDSPSetup -->|"atomic swap"| eqSetup
    eqSetup -->|"read RT-safe"| vDSPBiquad
    enabled -->|"bypass check"| vDSPBiquad
    
    vDSPBiquad -.->|"L channel stride=2"| delayL
    vDSPBiquad -.->|"R channel stride=2"| delayR
```

**Sources:** [FineTune/Audio/EQProcessor.swift:1-174](), [FineTune/Audio/BiquadMath.swift:1-64](), [FineTune/Models/EQPreset.swift:1-162]()

### RT-Safety Strategy

The EQ system uses atomic pointer swaps to enable RT-safe coefficient updates:

1. Main thread calculates new coefficients via `BiquadMath` [FineTune/Audio/BiquadMath.swift:41-63]()
2. Creates new `vDSP_biquad_Setup` [FineTune/Audio/EQProcessor.swift:66-68]()
3. Atomically swaps `_eqSetup` pointer [FineTune/Audio/EQProcessor.swift:71-72]()
4. Old setup destroyed after 200ms safety margin [FineTune/Audio/EQProcessor.swift:75-79]()

The audio callback reads the current setup pointer atomically - even if it reads the old setup during the swap window, that setup remains valid and will be destroyed later.

**Sources:** [FineTune/Audio/EQProcessor.swift:56-84]()

### Filter Mathematics

Each band uses a peaking EQ biquad filter with Q=1.4 for overlapping frequency response [FineTune/Audio/BiquadMath.swift:7]().

**10-Band Center Frequencies:**
31Hz, 62Hz, 125Hz, 250Hz, 500Hz, 1kHz, 2kHz, 4kHz, 8kHz, 16kHz

Each biquad generates 5 coefficients (b0, b1, b2, a1, a2), totaling 50 doubles for all bands [FineTune/Audio/BiquadMath.swift:42-63]().

**Peaking EQ Transfer Function:**
```
H(z) = (b0 + b1*z^-1 + b2*z^-2) / (1 + a1*z^-1 + a2*z^-2)
```

Implemented via Audio EQ Cookbook formulas [FineTune/Audio/BiquadMath.swift:11-38]().

**Sources:** [FineTune/Audio/BiquadMath.swift:9-39](), [FineTune/Audio/EQProcessor.swift:133-173]()

## Settings & Persistence

The persistence layer uses a two-tier architecture: runtime state via `VolumeState` and persistent storage via `SettingsManager`. Detailed coverage is in [Settings & Persistence](#3.4).

### Dual-Keyed Architecture

```mermaid
graph LR
    subgraph "Runtime (pid_t keys)"
        VS["VolumeState"]
        VSVol["volumes: [pid_t: Float]"]
        VSMute["mutes: [pid_t: Bool]"]
        VSMap["pidToIdentifier: [pid_t: String]"]
    end
    
    subgraph "Persistence (String keys)"
        SM["SettingsManager"]
        SMVol["appVolumes: [String: Float]"]
        SMMute["appMutes: [String: Bool]"]
        SMRoute["appDeviceRouting: [String: String]"]
        SMEQ["appEQSettings: [String: EQSettings]"]
    end
    
    subgraph "Disk"
        JSON["settings.json<br/>atomic writes"]
    end
    
    VSVol -->|"via pidToIdentifier"| SMVol
    VSMute -->|"via pidToIdentifier"| SMMute
    
    VSMap -->|"pid_t → bundle ID"| SMVol
    VSMap -->|"pid_t → bundle ID"| SMMute
    
    SM -->|"debounced 500ms"| JSON
    SM -->|"flushSync() on quit"| JSON
```

This architecture separates concerns:
- **Runtime**: Process IDs (pid_t) identify running instances
- **Persistence**: Bundle identifiers (String) survive process restarts

The mapping is maintained in `VolumeState.pidToIdentifier` [FineTune/Models/VolumeState.swift:9]().

**Sources:** [FineTune/Models/VolumeState.swift:1-79](), [FineTune/Settings/SettingsManager.swift:13-19]()

### Debounced Persistence

`SettingsManager` implements a debouncing strategy to reduce disk writes:

1. Settings changes call `scheduleSave()` [FineTune/Settings/SettingsManager.swift:82-89]()
2. Previous save task is cancelled
3. New task waits 500ms
4. If not cancelled, `writeToDisk()` executes [FineTune/Settings/SettingsManager.swift:99-111]()

On application termination, `flushSync()` immediately writes any pending changes [FineTune/Settings/SettingsManager.swift:93-97]().

**Crash Safety:**
- Uses `.atomic` write option for file replacement [FineTune/Settings/SettingsManager.swift:105]()
- Backs up corrupted files on load failure [FineTune/Settings/SettingsManager.swift:74-77]()

**Sources:** [FineTune/Settings/SettingsManager.swift:82-111]()

## Thread Safety and Concurrency

### Actor Isolation Model

```mermaid
graph TB
    subgraph "@MainActor Components"
        AE["AudioEngine"]
        VS["VolumeState"]
        SM["SettingsManager"]
        UI["SwiftUI Views"]
    end
    
    subgraph "Unstructured Concurrency"
        PTC["ProcessTapController"]
        EQP["EQProcessor"]
        BQM["BiquadMath"]
    end
    
    subgraph "Real-Time Thread"
        HAL["Core Audio HAL I/O Thread"]
        Callback["processAudio() callback"]
    end
    
    UI -->|"@MainActor calls"| AE
    AE -->|"@MainActor methods"| VS
    AE -->|"@MainActor methods"| SM
    
    AE -->|"@MainActor creates/owns"| PTC
    PTC -->|"contains"| EQP
    
    HAL -->|"runs on"| Callback
    Callback -->|"reads nonisolated(unsafe)"| PTC
    Callback -->|"reads nonisolated(unsafe)"| EQP
```

**MainActor Isolation:**
- `AudioEngine` is `@Observable @MainActor` [FineTune/Audio/AudioEngine.swift:7-9]()
- `VolumeState` is `@Observable @MainActor` [FineTune/Models/VolumeState.swift:4-6]()
- `SettingsManager` is `@Observable @MainActor` [FineTune/Settings/SettingsManager.swift:5-7]()

**Unstructured Concurrency:**
- `ProcessTapController` is a `final class` without actor isolation
- Audio callbacks run on CoreAudio's real-time thread
- State shared with callbacks uses `nonisolated(unsafe)` for atomic access

**Sources:** [FineTune/Audio/AudioEngine.swift:7-9](), [FineTune/Audio/ProcessTapController.swift:33-67](), [FineTune/Audio/EQProcessor.swift:22-23]()

### Atomic Access Patterns

For RT-safe communication between main thread and audio callback:

**Float Values:**
```swift
private nonisolated(unsafe) var _volume: Float = 1.0

var volume: Float {
    get { _volume }
    set { _volume = newValue }  // Atomic on Apple Silicon
}
```

Aligned Float32 reads/writes are atomic on Apple platforms [FineTune/Audio/ProcessTapController.swift:29-32]().

**Boolean Flags:**
```swift
private nonisolated(unsafe) var _isMuted: Bool = false
```

Bool values are also atomic for single-byte types [FineTune/Audio/ProcessTapController.swift:45-46]().

**Pointer Swaps:**
```swift
let oldSetup = _eqSetup
_eqSetup = newSetup

// Destroy old after safety margin
DispatchQueue.global(qos: .utility).asyncAfter(deadline: .now() + 0.2) {
    vDSP_biquad_DestroySetup(oldSetup)
}
```

The audio callback may read the old pointer during the swap window, which remains valid [FineTune/Audio/EQProcessor.swift:71-79]().

**Sources:** [FineTune/Audio/ProcessTapController.swift:29-67](), [FineTune/Audio/EQProcessor.swift:56-84]()

---

# Page: AudioEngine

# AudioEngine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FineTune/Audio/AudioEngine.swift](FineTune/Audio/AudioEngine.swift)

</details>



## Purpose and Scope

`AudioEngine` is the central orchestrator class that coordinates all audio processing in FineTune. It manages the lifecycle of `ProcessTapController` instances (one per active audio application), coordinates monitoring services that track system state changes, applies persisted user settings to running applications, and handles device switching and disconnection scenarios.

For details on the individual `ProcessTapController` instances that `AudioEngine` manages, see [ProcessTapController](#3.2). For information on how settings are persisted, see [Settings & Persistence](#3.4). For monitoring service details, see [Monitoring Services](#4).

**Sources:** [FineTune/Audio/AudioEngine.swift:1-364]()

---

## Class Declaration and Architecture Role

`AudioEngine` is declared as an `@Observable @MainActor` class, making all of its state changes observable by SwiftUI views and ensuring thread-safe access from the main thread only. It serves as the single point of coordination between:

- **Monitoring services** that detect system state changes
- **ProcessTapController instances** that intercept and process per-application audio
- **Persistence layer** that saves/restores user preferences
- **UI layer** that displays controls and responds to user actions

```mermaid
graph TB
    subgraph "AudioEngine Core"
        Engine["AudioEngine<br/>@Observable @MainActor"]
        
        subgraph "Owned Services"
            APM["processMonitor<br/>AudioProcessMonitor"]
            ADM["deviceMonitor<br/>AudioDeviceMonitor"]
            DVM["deviceVolumeMonitor<br/>DeviceVolumeMonitor"]
            VS["volumeState<br/>VolumeState"]
            SM["settingsManager<br/>SettingsManager"]
        end
        
        subgraph "Managed State"
            Taps["taps: [pid_t: ProcessTapController]"]
            Routing["appDeviceRouting: [pid_t: String]"]
            Applied["appliedPIDs: Set&lt;pid_t&gt;"]
            Cleanup["pendingCleanup: [pid_t: Task]"]
        end
    end
    
    Engine --> APM
    Engine --> ADM
    Engine --> DVM
    Engine --> VS
    Engine --> SM
    Engine --> Taps
    Engine --> Routing
    Engine --> Applied
    Engine --> Cleanup
    
    APM -->|"onAppsChanged callback"| Engine
    ADM -->|"onDeviceDisconnected callback"| Engine
    DVM -->|"onVolumeChanged callback"| Engine
    DVM -->|"onMuteChanged callback"| Engine
```

**Sources:** [FineTune/Audio/AudioEngine.swift:7-20]()

---

## Core State Management

`AudioEngine` maintains four primary dictionaries and sets that track runtime state:

| Property | Type | Purpose |
|----------|------|---------|
| `taps` | `[pid_t: ProcessTapController]` | Maps process IDs to active tap instances that intercept audio |
| `appDeviceRouting` | `[pid_t: String]` | Maps process IDs to target device UIDs (always explicit routing) |
| `appliedPIDs` | `Set<pid_t>` | Tracks which PIDs have had persisted settings applied (prevents duplicate application) |
| `pendingCleanup` | `[pid_t: Task<Void, Never>]` | Holds grace period cleanup tasks for PIDs that appear stale |

```mermaid
graph LR
    subgraph "Runtime State"
        PID["PID: 12345<br/>(Music.app)"]
    end
    
    subgraph "taps Dictionary"
        PTC["ProcessTapController"]
        PTC_Props["volume: Float<br/>isMuted: Bool<br/>eqProcessor: EQProcessor"]
    end
    
    subgraph "appDeviceRouting Dictionary"
        DeviceUID["'AppleHDAEngineOutput:1B,0,1,0:0'"]
    end
    
    subgraph "appliedPIDs Set"
        Applied["Contains 12345"]
    end
    
    PID -->|"taps[12345]"| PTC
    PTC --> PTC_Props
    PID -->|"appDeviceRouting[12345]"| DeviceUID
    PID -->|"appliedPIDs.contains"| Applied
```

**Sources:** [FineTune/Audio/AudioEngine.swift:16-19]()

---

## Initialization and Startup Sequence

The initialization of `AudioEngine` follows a carefully ordered sequence to prevent race conditions, particularly ensuring that `AudioDeviceMonitor` populates its device list before `DeviceVolumeMonitor` attempts to read device volumes.

```mermaid
sequenceDiagram
    participant App as FineTuneApp
    participant Engine as AudioEngine.init
    participant SM as SettingsManager
    participant VS as VolumeState
    participant DVM as DeviceVolumeMonitor
    participant Task as Task @MainActor
    
    App->>Engine: init(settingsManager:)
    Engine->>SM: Use provided or create new
    Engine->>VS: VolumeState(settingsManager:)
    Engine->>DVM: DeviceVolumeMonitor(deviceMonitor:)
    
    Engine->>Task: Async initialization
    
    Task->>APM: processMonitor.start()
    Task->>ADM: deviceMonitor.start()
    Note over ADM: Populates outputDevices
    
    Task->>DVM: deviceVolumeMonitor.start()
    Note over DVM: Now safe to read device volumes
    
    Task->>Engine: Setup onVolumeChanged callback
    Task->>Engine: Setup onMuteChanged callback
    Task->>Engine: Setup onAppsChanged callback
    Task->>Engine: Setup onDeviceDisconnected callback
    
    Task->>Engine: applyPersistedSettings()
    Note over Engine: Creates taps for active apps
```

The `onAppsChanged` callback triggers `cleanupStaleTaps()` and `applyPersistedSettings()`, ensuring new applications are detected and configured while stale taps are removed. The `onDeviceDisconnected` callback triggers `handleDeviceDisconnected()` to reroute affected applications to fallback devices.

**Sources:** [FineTune/Audio/AudioEngine.swift:26-73]()

---

## Volume and Mute Control

`AudioEngine` delegates volume and mute state management to `VolumeState`, which handles the dual-keyed architecture (PIDs at runtime, bundle identifiers for persistence). When volume or mute changes occur, `AudioEngine` updates both the state layer and the corresponding `ProcessTapController`.

### setVolume Flow

```mermaid
graph TD
    UI["UI calls<br/>audioEngine.setVolume(app, 0.75)"]
    Engine["AudioEngine.setVolume"]
    VS["volumeState.setVolume(pid, 0.75, identifier)"]
    Ensure["ensureTapExists(app, deviceUID)"]
    Tap["taps[pid]?.volume = 0.75"]
    PTC["ProcessTapController"]
    
    UI --> Engine
    Engine --> VS
    Engine --> Ensure
    Engine --> Tap
    Tap --> PTC
    
    VS -->|"Persists via SettingsManager"| SM["settingsManager.setVolume"]
```

### getMute Flow

```mermaid
graph TD
    UI["UI calls<br/>audioEngine.getMute(app)"]
    Engine["AudioEngine.getMute"]
    VS["volumeState.getMute(pid)"]
    Return["Returns Bool"]
    
    UI --> Engine
    Engine --> VS
    VS --> Return
    Return --> UI
```

**Key Methods:**
- `setVolume(for:to:)` - Sets volume for an app, persists it, ensures tap exists, updates tap [FineTune/Audio/AudioEngine.swift:112-118]()
- `getVolume(for:)` - Retrieves volume from `VolumeState` [FineTune/Audio/AudioEngine.swift:120-122]()
- `setMute(for:to:)` - Sets mute state, persists it, updates tap [FineTune/Audio/AudioEngine.swift:124-127]()
- `getMute(for:)` - Retrieves mute state from `VolumeState` [FineTune/Audio/AudioEngine.swift:129-131]()

**Sources:** [FineTune/Audio/AudioEngine.swift:112-131]()

---

## EQ Settings Management

EQ settings flow from the UI through `AudioEngine` to the appropriate `ProcessTapController`, which owns the `EQProcessor` instance performing the actual audio manipulation. Settings are persisted by bundle identifier through `SettingsManager`.

```mermaid
graph LR
    UI["EQPanelView"]
    SetEQ["audioEngine.setEQSettings(settings, app)"]
    Find["taps[app.id]"]
    Update["tap.updateEQSettings(settings)"]
    Persist["settingsManager.setEQSettings(settings, identifier)"]
    PTC["ProcessTapController"]
    EQProc["EQProcessor"]
    
    UI -->|"User adjusts sliders"| SetEQ
    SetEQ --> Find
    Find --> Update
    SetEQ --> Persist
    Update --> PTC
    PTC --> EQProc
```

**Methods:**
- `setEQSettings(_:for:)` - Updates EQ settings for a tap and persists them [FineTune/Audio/AudioEngine.swift:134-138]()
- `getEQSettings(for:)` - Retrieves persisted EQ settings by bundle identifier [FineTune/Audio/AudioEngine.swift:141-143]()

**Sources:** [FineTune/Audio/AudioEngine.swift:134-143]()

---

## Device Routing and Switching

Each application is always explicitly routed to a specific output device (tracked in `appDeviceRouting`). When the user selects a new device, `AudioEngine` updates the routing state, persists it, and delegates the actual audio stream switching to `ProcessTapController.switchDevice(to:)`.

### Device Selection Flow

```mermaid
sequenceDiagram
    participant UI as DevicePickerButton
    participant Engine as AudioEngine.setDevice
    participant Routing as appDeviceRouting[pid]
    participant SM as SettingsManager
    participant PTC as ProcessTapController
    participant DVM as DeviceVolumeMonitor
    
    UI->>Engine: setDevice(app, "newDeviceUID")
    
    alt Device already set
        Engine->>Engine: Early return (no-op)
    else Device changing
        Engine->>Routing: Update to newDeviceUID
        Engine->>SM: setDeviceRouting(identifier, newDeviceUID)
        
        alt Tap exists
            Engine->>PTC: await switchDevice(to: newDeviceUID)
            Note over PTC: Performs crossfade<br/>or fallback switch
            
            PTC-->>Engine: Switch complete
            Engine->>PTC: Restore volume/mute state
            Engine->>DVM: Query device volume/mute
            Engine->>PTC: Update currentDeviceVolume/isDeviceMuted
        else No tap exists
            Engine->>Engine: ensureTapExists(app, newDeviceUID)
        end
    end
```

**Sources:** [FineTune/Audio/AudioEngine.swift:145-170]()

---

## Persisted Settings Application

`applyPersistedSettings()` is called during initialization and whenever the active application list changes. It restores saved configurations (device routing, volume, mute, EQ) for applications that haven't been processed yet (tracked via `appliedPIDs`).

```mermaid
graph TD
    Start["applyPersistedSettings()"]
    Loop["For each app in apps"]
    Check["!appliedPIDs.contains(app.id)?"]
    
    LoadDevice["Load saved device routing<br/>or assign to macOS default"]
    UpdateRouting["appDeviceRouting[pid] = deviceUID"]
    
    LoadVolume["volumeState.loadSavedVolume"]
    LoadMute["volumeState.loadSavedMute"]
    
    CreateTap["ensureTapExists(app, deviceUID)"]
    CheckTap["taps[app.id] != nil?"]
    MarkApplied["appliedPIDs.insert(app.id)"]
    
    ApplyVolume["taps[app.id]?.volume = savedVolume"]
    ApplyMute["taps[app.id]?.isMuted = savedMute"]
    
    Start --> Loop
    Loop --> Check
    Check -->|"Yes"| LoadDevice
    Check -->|"No (already applied)"| Loop
    
    LoadDevice --> UpdateRouting
    UpdateRouting --> LoadVolume
    LoadVolume --> LoadMute
    LoadMute --> CreateTap
    CreateTap --> CheckTap
    
    CheckTap -->|"Yes"| MarkApplied
    CheckTap -->|"No (tap failed)"| Loop
    
    MarkApplied --> ApplyVolume
    ApplyVolume --> ApplyMute
    ApplyMute --> Loop
```

**Key Logic:**
1. Skip PIDs already in `appliedPIDs` to prevent duplicate processing
2. Load saved device routing; if missing or device unavailable, assign to current macOS default output
3. Load saved volume and mute state from `VolumeState`
4. Create tap via `ensureTapExists()` (always-on strategy)
5. Only mark as applied if tap creation succeeded (allows retry on failure)
6. Apply volume/mute settings to the tap

**Sources:** [FineTune/Audio/AudioEngine.swift:176-223]()

---

## Tap Lifecycle Management

### ensureTapExists

The `ensureTapExists(for:deviceUID:)` private method creates a `ProcessTapController` if one doesn't already exist for the given PID. It initializes the tap with current volume, device volume/mute state, and persisted EQ settings.

```mermaid
graph TD
    Call["ensureTapExists(app, deviceUID)"]
    Check["taps[app.id] == nil?"]
    Create["Create ProcessTapController"]
    SetVolume["tap.volume = volumeState.getVolume"]
    SetDevice["Set currentDeviceVolume/isDeviceMuted"]
    Activate["tap.activate()"]
    Store["taps[app.id] = tap"]
    LoadEQ["Load EQSettings from settingsManager"]
    ApplyEQ["tap.updateEQSettings(eqSettings)"]
    
    Call --> Check
    Check -->|"Yes"| Create
    Check -->|"No"| Return["Return (already exists)"]
    
    Create --> SetVolume
    SetVolume --> SetDevice
    SetDevice --> Activate
    Activate -->|"Success"| Store
    Activate -->|"Failure"| Log["Log error, don't store"]
    Store --> LoadEQ
    LoadEQ --> ApplyEQ
```

**Sources:** [FineTune/Audio/AudioEngine.swift:225-249]()

### Tap Cleanup with Grace Period

When an application quits, its PID disappears from `AudioProcessMonitor.activeApps`. `cleanupStaleTaps()` implements a 500ms grace period before destroying the tap, allowing applications that restart quickly (e.g., during crash recovery) to reuse the existing tap without audio dropout.

```mermaid
sequenceDiagram
    participant APM as AudioProcessMonitor
    participant Engine as cleanupStaleTaps()
    participant Pending as pendingCleanup[pid]
    participant Task as Grace Period Task
    participant Tap as ProcessTapController
    
    APM->>Engine: onAppsChanged callback
    Engine->>Engine: Calculate stalePIDs
    
    loop For each stale PID
        Engine->>Pending: Check if cleanup already pending
        
        alt Not pending
            Engine->>Task: Create Task with 500ms sleep
            Engine->>Pending: Store task
            
            Task->>Task: Sleep 500ms
            
            alt App reappeared
                APM->>Engine: PID in activeApps again
                Engine->>Task: Cancel task
                Engine->>Pending: Remove from pendingCleanup
            else Still stale
                Task->>Engine: Double-check still stale
                Engine->>Tap: tap.invalidate()
                Engine->>Engine: Remove from taps, appDeviceRouting
                Engine->>Pending: Remove from pendingCleanup
            end
        end
    end
    
    Engine->>Engine: appliedPIDs.intersection(activePIDs + pendingPIDs)
    Engine->>Engine: volumeState.cleanup(keeping: activePIDs + pendingPIDs)
```

**Key Mechanisms:**
1. **Grace Period**: 500ms delay before destroying taps [FineTune/Audio/AudioEngine.swift:339]()
2. **Cancellation**: If PID reappears during grace period, cleanup task is cancelled [FineTune/Audio/AudioEngine.swift:328-331]()
3. **Double-Check**: Before cleanup, verify PID is still stale [FineTune/Audio/AudioEngine.swift:343-347]()
4. **State Cleanup**: `appliedPIDs` and `VolumeState` are cleaned to include only active + pending PIDs [FineTune/Audio/AudioEngine.swift:360-362]()

**Sources:** [FineTune/Audio/AudioEngine.swift:322-363]()

---

## Device Disconnection Handling

When a device is physically disconnected (e.g., Bluetooth headphones turned off, HDMI cable unplugged), `AudioDeviceMonitor` fires the `onDeviceDisconnected` callback. `AudioEngine` immediately reroutes all affected applications to a fallback device and displays a user notification.

### Disconnection Response Flow

```mermaid
graph TD
    Disconnect["Device disconnects<br/>(e.g., AirPods)"]
    Callback["deviceMonitor.onDeviceDisconnected"]
    Handler["handleDeviceDisconnected(deviceUID, name)"]
    
    FindFallback["Get fallback device<br/>1. macOS default<br/>2. First available device"]
    
    IdentifyApps["Find apps using disconnected device"]
    UpdateRouting["Update appDeviceRouting[pid]"]
    Persist["settingsManager.setDeviceRouting"]
    
    CollectTaps["Collect taps to switch"]
    Switch["For each tap: await switchDevice(to: fallback)"]
    Restore["Restore volume/mute state"]
    
    Notify["showDisconnectNotification"]
    
    Disconnect --> Callback
    Callback --> Handler
    Handler --> FindFallback
    FindFallback --> IdentifyApps
    IdentifyApps --> UpdateRouting
    UpdateRouting --> Persist
    Persist --> CollectTaps
    CollectTaps --> Switch
    Switch --> Restore
    Restore --> Notify
```

**Fallback Priority:**
1. Current macOS default output device (via `AudioDeviceID.readDefaultSystemOutputDeviceUID()`)
2. First device in `deviceMonitor.outputDevices` if default read fails
3. If no devices available, log error and abort

**User Notification:**
- **Title**: "Audio Device Disconnected"
- **Body**: `"[DeviceName]" disconnected. [N] app(s) switched to [FallbackName]`
- **Silent**: No sound played

**Sources:** [FineTune/Audio/AudioEngine.swift:252-320]()

---

## Audio Level Access (VU Meters)

`AudioEngine` provides read-only access to audio levels for VU meter visualization. The UI polls these values periodically to update meters without blocking the audio thread.

| Method | Return Type | Description |
|--------|-------------|-------------|
| `audioLevels` | `[pid_t: Float]` | Dictionary of all active app levels (0-1 range) |
| `getAudioLevel(for:)` | `Float` | Audio level for specific app, 0.0 if no tap exists |

The audio levels are computed by `ProcessTapController` during the real-time audio callback and cached in a thread-safe manner. See [ProcessTapController](#3.2) for details on VU meter peak tracking.

**Sources:** [FineTune/Audio/AudioEngine.swift:79-92]()

---

## Device Volume/Mute Synchronization

`AudioEngine` establishes callbacks during initialization to synchronize device-level volume and mute changes with active taps. This ensures that VU meters display accurate levels accounting for both app volume and device volume.

```mermaid
graph LR
    DVM["DeviceVolumeMonitor<br/>observes HAL property changes"]
    
    Callback1["onVolumeChanged callback"]
    Callback2["onMuteChanged callback"]
    
    Engine["AudioEngine"]
    
    FindDevice["deviceMonitor.device(for: deviceUID)"]
    FindTaps["For each tap where<br/>appDeviceRouting[pid] == deviceUID"]
    
    UpdateVol["tap.currentDeviceVolume = newVolume"]
    UpdateMute["tap.isDeviceMuted = isMuted"]
    
    DVM -->|"Device volume changed"| Callback1
    DVM -->|"Device mute changed"| Callback2
    
    Callback1 --> Engine
    Callback2 --> Engine
    
    Engine --> FindDevice
    FindDevice --> FindTaps
    FindTaps --> UpdateVol
    FindTaps --> UpdateMute
```

These callbacks ensure that when a user changes their AirPods volume via hardware controls or mutes their speakers via macOS Sound preferences, FineTune's VU meters immediately reflect the change.

**Sources:** [FineTune/Audio/AudioEngine.swift:41-60]()

---

## Public API Summary

### Properties

| Property | Type | Description |
|----------|------|-------------|
| `outputDevices` | `[AudioDevice]` | Computed property returning `deviceMonitor.outputDevices` |
| `apps` | `[AudioApp]` | Computed property returning `processMonitor.activeApps` |
| `audioLevels` | `[pid_t: Float]` | Dictionary of audio levels for all active apps |

### Lifecycle Methods

| Method | Purpose |
|--------|---------|
| `init(settingsManager:)` | Initialize AudioEngine with optional SettingsManager dependency injection |
| `start()` | Start all monitors and apply persisted settings (guards against double-start) |
| `stop()` | Stop monitors, invalidate all taps, clear state |

### Volume/Mute Control

| Method | Parameters | Purpose |
|--------|------------|---------|
| `setVolume(for:to:)` | `app: AudioApp, volume: Float` | Set app volume, persist, ensure tap exists |
| `getVolume(for:)` | `app: AudioApp` | Get current volume for app from VolumeState |
| `setMute(for:to:)` | `app: AudioApp, muted: Bool` | Set mute state, persist, update tap |
| `getMute(for:)` | `app: AudioApp` | Get current mute state for app |

### Device Routing

| Method | Parameters | Purpose |
|--------|------------|---------|
| `setDevice(for:deviceUID:)` | `app: AudioApp, deviceUID: String` | Route app to device, persist, switch tap if exists |
| `getDeviceUID(for:)` | `app: AudioApp` | Get current device UID for app, nil if not routed |

### EQ Control

| Method | Parameters | Purpose |
|--------|------------|---------|
| `setEQSettings(_:for:)` | `settings: EQSettings, app: AudioApp` | Update EQ settings, persist by bundle ID |
| `getEQSettings(for:)` | `app: AudioApp` | Get persisted EQ settings by bundle ID |

### Audio Level Access

| Method | Parameters | Purpose |
|--------|------------|---------|
| `getAudioLevel(for:)` | `app: AudioApp` | Get current audio level (0-1) for VU meter |

**Sources:** [FineTune/Audio/AudioEngine.swift:1-364]()

---

# Page: ProcessTapController

# ProcessTapController

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FineTune/Audio/ProcessTapController.swift](FineTune/Audio/ProcessTapController.swift)

</details>



## Purpose and Scope

`ProcessTapController` manages per-application audio processing using macOS Core Audio process taps. It intercepts audio from a single application, processes it in real-time (volume, EQ, mute), and routes it to a specified output device. This component handles seamless device switching using a dual-tap crossfade mechanism to prevent audio dropout.

For information about the central orchestrator that manages multiple `ProcessTapController` instances, see [AudioEngine](#3.1). For details about the EQ processing performed within this controller, see [EQ System](#3.3).

**Sources:** [FineTune/Audio/ProcessTapController.swift:1-1031]()

---

## Core Responsibilities

The `ProcessTapController` class performs five primary functions:

| Responsibility | Description | Key Methods/Properties |
|---------------|-------------|----------------------|
| **Audio Interception** | Creates Core Audio process taps to intercept application audio before it reaches system output | `activate()`, `processTapID`, `tapDescription` |
| **Real-Time Processing** | Applies volume, mute, EQ, and limiting on the HAL I/O thread with RT-safety constraints | `processAudio()`, `processAudioSecondary()` |
| **Device Routing** | Routes processed audio to a specific output device using aggregate devices | `aggregateDeviceID`, `targetDeviceUID` |
| **Seamless Device Switching** | Switches between output devices without audio dropout using dual-tap crossfade | `switchDevice()`, `performCrossfadeSwitch()` |
| **VU Meter Tracking** | Tracks peak audio levels for UI visualization using exponential smoothing | `audioLevel`, `_peakLevel` |

**Sources:** [FineTune/Audio/ProcessTapController.swift:5-143]()

---

## Component Architecture

```mermaid
graph TB
    subgraph "ProcessTapController Instance"
        PTC["ProcessTapController"]
        
        subgraph "State Properties"
            App["app: AudioApp"]
            TargetDevice["targetDeviceUID: String"]
            CurrentDevice["currentDeviceUID: String?"]
            Activated["activated: Bool"]
        end
        
        subgraph "Volume State (Atomic)"
            Volume["_volume: Float"]
            PrimaryVol["_primaryCurrentVolume: Float"]
            SecondaryVol["_secondaryCurrentVolume: Float"]
            Muted["_isMuted: Bool"]
            ForceSilence["_forceSilence: Bool"]
        end
        
        subgraph "Primary Tap Resources"
            PrimaryTapID["processTapID: AudioObjectID"]
            PrimaryAggregateID["aggregateDeviceID: AudioObjectID"]
            PrimaryProcID["deviceProcID: AudioDeviceIOProcID?"]
            TapDesc["tapDescription: CATapDescription?"]
        end
        
        subgraph "Secondary Tap (Crossfade Only)"
            SecondaryTapID["secondaryTapID: AudioObjectID"]
            SecondaryAggregateID["secondaryAggregateID: AudioObjectID"]
            SecondaryProcID["secondaryDeviceProcID: AudioDeviceIOProcID?"]
            SecondaryTapDesc["secondaryTapDescription: CATapDescription?"]
        end
        
        subgraph "Crossfade State (Atomic)"
            CrossfadeProgress["_crossfadeProgress: Float"]
            IsCrossfading["_isCrossfading: Bool"]
            SampleCount["_secondarySampleCount: Int64"]
            TotalSamples["_crossfadeTotalSamples: Int64"]
        end
        
        subgraph "Processing Components"
            EQProc["eqProcessor: EQProcessor?"]
            RampCoeff["rampCoefficient: Float"]
            SecondaryRamp["secondaryRampCoefficient: Float"]
            PeakLevel["_peakLevel: Float"]
        end
        
        PTC --> App
        PTC --> Volume
        PTC --> PrimaryTapID
        PTC --> SecondaryTapID
        PTC --> CrossfadeProgress
        PTC --> EQProc
    end
    
    subgraph "Core Audio Resources"
        CoreAudioTap["AudioHardwareCreateProcessTap()"]
        CoreAudioAggregate["AudioHardwareCreateAggregateDevice()"]
        HALThread["HAL I/O Thread"]
    end
    
    PrimaryTapID -.creates via.-> CoreAudioTap
    PrimaryAggregateID -.creates via.-> CoreAudioAggregate
    SecondaryTapID -.creates via.-> CoreAudioTap
    SecondaryAggregateID -.creates via.-> CoreAudioAggregate
    
    PrimaryProcID -.runs on.-> HALThread
    SecondaryProcID -.runs on.-> HALThread
```

**Sources:** [FineTune/Audio/ProcessTapController.swift:20-143]()

---

## Lifecycle and Initialization

### Initialization

The controller is initialized with three parameters:

```
init(app: AudioApp, targetDeviceUID: String, deviceMonitor: AudioDeviceMonitor? = nil)
```

- **`app`**: The application to intercept audio from (contains `objectID` for Core Audio process tap)
- **`targetDeviceUID`**: The explicit device UID to route audio to
- **`deviceMonitor`**: Weak reference for O(1) device lookups during crossfade (avoids expensive device list reads)

**Sources:** [FineTune/Audio/ProcessTapController.swift:138-143]()

### Activation Sequence

```mermaid
sequenceDiagram
    participant Client
    participant PTC as ProcessTapController
    participant CA as Core Audio
    participant HAL as HAL I/O Thread
    
    Client->>PTC: activate()
    
    PTC->>PTC: Create CATapDescription<br/>muteBehavior: .mutedWhenTapped
    PTC->>CA: AudioHardwareCreateProcessTap(tapDesc, &tapID)
    CA-->>PTC: processTapID
    
    PTC->>PTC: Build aggregate device description<br/>kAudioAggregateDeviceTapListKey
    PTC->>CA: AudioHardwareCreateAggregateDevice(description, &aggregateID)
    CA-->>PTC: aggregateDeviceID
    
    PTC->>PTC: Read nominal sample rate<br/>aggregateDeviceID.readNominalSampleRate()
    PTC->>PTC: Compute rampCoefficient<br/>1 - exp(-1 / (sampleRate * 0.030))
    
    PTC->>PTC: Initialize EQProcessor(sampleRate)
    
    PTC->>CA: AudioDeviceCreateIOProcIDWithBlock<br/>processAudio callback
    CA-->>PTC: deviceProcID
    
    PTC->>CA: AudioDeviceStart(aggregateDeviceID, deviceProcID)
    CA->>HAL: Start I/O thread
    
    HAL->>PTC: processAudio(inInputData, outOutputData)
    Note over HAL,PTC: Runs on RT thread<br/>33+ times/sec
    
    PTC->>PTC: Set activated = true
    PTC-->>Client: Success
```

**Key Steps:**

1. **Create Process Tap** ([lines 153-166]()):
   - `CATapDescription(stereoMixdownOfProcesses: [app.objectID])` creates a stereo Float32 interleaved stream
   - `muteBehavior = .mutedWhenTapped` prevents audio from going to system default output

2. **Create Aggregate Device** ([lines 172-198]()):
   - Links the process tap to a physical output device
   - `kAudioAggregateDeviceTapAutoStartKey: true` automatically starts the tap
   - `kAudioSubTapDriftCompensationKey: true` handles sample rate differences

3. **Compute Ramp Coefficient** ([lines 200-211]()):
   - Reads actual device sample rate (defaults to 48kHz if unavailable)
   - Formula: `1 - exp(-1 / (sampleRate * 0.030))` for 30ms smoothing
   - Used for per-sample volume ramping to prevent zipper noise

4. **Initialize EQ Processor** ([line 214]()):
   - Creates `EQProcessor` instance with device sample rate
   - Pre-allocates biquad filter resources

5. **Create and Start I/O Proc** ([lines 217-231]()):
   - `AudioDeviceCreateIOProcIDWithBlock` registers the audio callback
   - Callback runs on Core Audio's real-time HAL I/O thread
   - `AudioDeviceStart` begins audio processing

**Sources:** [FineTune/Audio/ProcessTapController.swift:145-240]()

---

## Audio Processing Pipeline

### Real-Time Safety Constraints

The `processAudio()` and `processAudioSecondary()` methods run on Core Audio's HAL I/O thread with strict real-time constraints:

**❌ PROHIBITED Operations:**
- Memory allocation (malloc, Array append, String operations)
- Acquiring locks/mutexes
- Objective-C messaging
- Logging functions (print, Logger)
- File/network I/O

**✅ PERMITTED Operations:**
- Atomic Float32 reads/writes (aligned on Apple platforms)
- Simple arithmetic operations
- memset/memcpy for buffer operations
- Inline functions with no hidden allocations

**Sources:** [FineTune/Audio/ProcessTapController.swift:708-718]()

### Primary Tap Processing Flow

```mermaid
flowchart TB
    Input["AudioBufferList Input<br/>(Float32 interleaved stereo)"]
    
    CheckForceSilence{"_forceSilence == true?"}
    OutputZeros1["memset(outputData, 0, byteSize)<br/>Return early"]
    
    TrackPeak["Track Peak Level<br/>Loop even samples only<br/>maxPeak = max(abs(inputSamples[i]))"]
    SmoothPeak["Exponential Smoothing<br/>_peakLevel += 0.3 * (rawPeak - _peakLevel)"]
    
    CheckMute{"_isMuted == true?"}
    OutputZeros2["memset(outputData, 0, byteSize)<br/>Return early"]
    
    ReadVolume["Read _volume (atomic)<br/>currentVol = _primaryCurrentVolume"]
    
    ComputeCrossfade["Compute Crossfade Multiplier<br/>if _isCrossfading: cos(progress * π/2)<br/>else if progress >= 1.0: 0.0<br/>else: 1.0"]
    
    ProcessSamples["For each sample:<br/>1. Ramp: currentVol += (target - current) * rampCoeff<br/>2. Gain: sample *= currentVol * crossfadeMult * deviceCompensation<br/>3. Soft Limit: if target > 1.0, apply softLimit(sample)"]
    
    ApplyEQ{"eqProcessor exists<br/>&& !_isCrossfading?"}
    EQProcess["eqProcessor.process(input, output, frameCount)"]
    
    StoreVolume["_primaryCurrentVolume = currentVol"]
    
    Output["AudioBufferList Output"]
    
    Input --> CheckForceSilence
    CheckForceSilence -->|Yes| OutputZeros1
    CheckForceSilence -->|No| TrackPeak
    
    TrackPeak --> SmoothPeak
    SmoothPeak --> CheckMute
    
    CheckMute -->|Yes| OutputZeros2
    CheckMute -->|No| ReadVolume
    
    ReadVolume --> ComputeCrossfade
    ComputeCrossfade --> ProcessSamples
    ProcessSamples --> ApplyEQ
    
    ApplyEQ -->|Yes| EQProcess
    ApplyEQ -->|No| StoreVolume
    EQProcess --> StoreVolume
    
    StoreVolume --> Output
    OutputZeros1 --> Output
    OutputZeros2 --> Output
```

**Key Processing Steps:**

1. **Force Silence Check** ([lines 724-731]()):
   - Used during device switching to prevent clicks/pops
   - Outputs zeros immediately if flag is set

2. **Peak Level Tracking** ([lines 738-754]()):
   - Always measures INPUT signal (shows source activity even when muted)
   - Samples only even indices (stereo interleaved: L, R, L, R...)
   - Exponential smoothing: `_peakLevel = _peakLevel + 0.3 * (rawPeak - _peakLevel)`

3. **Mute Check** ([lines 757-764]()):
   - User-initiated mute (separate from `_forceSilence`)
   - VU meter still shows source activity

4. **Volume Ramping** ([lines 766-795]()):
   - Per-sample one-pole lowpass filter: `currentVol += (targetVol - currentVol) * rampCoefficient`
   - Prevents zipper noise from instantaneous volume changes
   - 30ms smoothing time constant

5. **Crossfade Multiplier** ([lines 771-782]()):
   - **Fading OUT (primary)**: `cos(_crossfadeProgress * π/2)` → 1.0 to 0.0
   - Equal-power curve maintains constant perceived loudness
   - Stays silent when `progress >= 1.0` to prevent race condition pop

6. **Gain Application** ([lines 801]()):
   - `sample *= currentVol * crossfadeMultiplier * deviceVolumeCompensation`
   - Device compensation disabled during crossfade (only valid for destination device)

7. **Soft Limiting** ([lines 804-806]()):
   - Only applied when `targetVol > 1.0` (boosting above 100%)
   - Threshold at 0.8, asymptotic compression to ±1.0 ceiling
   - Prevents clipping while maintaining musical quality

8. **EQ Processing** ([lines 812-820]()):
   - Skipped during crossfade to avoid state glitches
   - Applied to output buffer in-place

**Sources:** [FineTune/Audio/ProcessTapController.swift:719-825]()

### Secondary Tap Processing Flow

The secondary tap callback is nearly identical to the primary, with two key differences:

1. **Crossfade Timing Ownership** ([lines 860-887]()):
   - Updates `_secondarySampleCount` and `_crossfadeProgress` based on samples processed
   - Sample-accurate progress: `Float(_secondarySampleCount) / Float(_crossfadeTotalSamples)`
   - **Fading IN**: `sin(progress * π/2)` → 0.0 to 1.0

2. **Warmup Tracking** ([line 860]()):
   - Increments `_secondarySamplesProcessed` counter
   - Ensures secondary HAL I/O thread is fully connected before destroying primary
   - Minimum 2048 samples (~43ms at 48kHz)

**Sources:** [FineTune/Audio/ProcessTapController.swift:827-927]()

### Soft Limiting Algorithm

```mermaid
graph LR
    Input["Input Sample<br/>(may exceed ±1.0)"]
    
    CheckThreshold{"abs(sample)<br/><= 0.8?"}
    
    PassThrough["Return sample<br/>(unchanged)"]
    
    ComputeOvershoot["overshoot = abs(sample) - 0.8<br/>headroom = 1.0 - 0.8 = 0.2"]
    
    Compress["compressed = 0.8 + 0.2 * (overshoot / (overshoot + 0.2))"]
    
    RestoreSign["Return sign(sample) * compressed"]
    
    Output["Output Sample<br/>(approximately ±1.0)"]
    
    Input --> CheckThreshold
    CheckThreshold -->|Yes| PassThrough
    CheckThreshold -->|No| ComputeOvershoot
    ComputeOvershoot --> Compress
    Compress --> RestoreSign
    PassThrough --> Output
    RestoreSign --> Output
```

This algorithm provides transparent limiting for volumes above 100%, with smooth asymptotic compression that approaches but never exceeds ±1.0.

**Sources:** [FineTune/Audio/ProcessTapController.swift:929-951]()

---

## Seamless Device Switching

### Crossfade Architecture

The dual-tap crossfade mechanism prevents audio dropout when switching output devices. Traditional destroy-then-recreate approaches cause audio to leak to the system default output during the gap. The crossfade approach creates the secondary tap BEFORE destroying the primary.

```mermaid
graph TB
    subgraph "Phase 1: Both Taps Active"
        Primary["Primary Tap<br/>(Old Device)"]
        Secondary["Secondary Tap<br/>(New Device)"]
        
        App["Application Audio<br/>(muted by BOTH taps)"]
        
        PrimaryOut["Old Device Output<br/>Fade OUT: cos(progress * π/2)"]
        SecondaryOut["New Device Output<br/>Fade IN: sin(progress * π/2)"]
    end
    
    App -.tap 1.-> Primary
    App -.tap 2.-> Secondary
    
    Primary --> PrimaryOut
    Secondary --> SecondaryOut
    
    style App fill:#f9f9f9
    style Primary fill:#ffeeee
    style Secondary fill:#eeffee
```

**Phase Transitions:**

| Phase | Primary Tap | Secondary Tap | Duration |
|-------|------------|---------------|----------|
| **Before Switch** | Active (vol = 1.0) | Does not exist | N/A |
| **Warmup** | Active (vol = 1.0) | Starting up (vol = 0.0) | 50-300ms |
| **Crossfade** | Fading out (1.0 → 0.0) | Fading in (0.0 → 1.0) | 50ms (configurable) |
| **After Switch** | Destroyed | Promoted to primary | N/A |

**Sources:** [FineTune/Audio/ProcessTapController.swift:242-390]()

### Crossfade Timing Configuration

The crossfade duration is configurable via `UserDefaults`:

```
UserDefaults.standard.double(forKey: "FineTuneCrossfadeDuration")
```

Default: 50ms (defined in `CrossfadeConfig.defaultDuration`)

The duration is converted to sample count based on device sample rate:
```
totalSamples = Int64(sampleRate * duration)
```

**Sources:** [FineTune/Audio/ProcessTapController.swift:7-18]()

### Crossfade Sequence Diagram

```mermaid
sequenceDiagram
    participant Client
    participant PTC as ProcessTapController
    participant Monitor as AudioDeviceMonitor
    participant Primary as Primary Callback
    participant Secondary as Secondary Callback
    
    Client->>PTC: switchDevice(to: newDeviceUID)
    
    PTC->>Monitor: device(for: sourceUID)
    Monitor-->>PTC: sourceDevice (O(1) lookup)
    PTC->>PTC: sourceVolume = sourceDevice.readOutputVolumeScalar()
    
    PTC->>Monitor: device(for: newDeviceUID)
    Monitor-->>PTC: destDevice (O(1) lookup)
    PTC->>PTC: destVolume = destDevice.readOutputVolumeScalar()<br/>isBluetoothDestination = check transport
    
    Note over PTC: Device volume compensation disabled<br/>Keep compensation at 1.0
    
    PTC->>PTC: Set _crossfadeProgress = 0<br/>_secondarySampleCount = 0<br/>_isCrossfading = true
    
    PTC->>PTC: createSecondaryTap(for: newOutputUID)
    Note over PTC: Secondary starts at sin(0) = 0 (silent)
    
    PTC->>PTC: Wait warmup<br/>50ms (regular) or 300ms (Bluetooth)
    
    Note over Primary,Secondary: Both callbacks running simultaneously
    
    loop Until progress >= 1.0 AND warmup complete
        Primary->>Primary: Apply cos(progress * π/2)<br/>1.0 → 0.0
        Secondary->>Secondary: Update _secondarySampleCount<br/>progress = samples / totalSamples<br/>Apply sin(progress * π/2) 0.0 → 1.0
    end
    
    PTC->>PTC: Wait 10ms buffer
    
    PTC->>PTC: destroyPrimaryTap()<br/>Stop, destroy IOProc, aggregate, tap
    
    PTC->>PTC: promoteSecondaryToPrimary()<br/>Transfer IDs and volume state
    
    PTC->>PTC: Set _isCrossfading = false<br/>_crossfadeProgress = 0
    
    PTC->>PTC: Update EQ sample rate
    
    PTC-->>Client: Switch complete
```

**Critical Details:**

1. **O(1) Device Lookups** ([lines 286-300]()):
   - Uses weak `deviceMonitor` reference for cached device access
   - Falls back to `AudioObjectID.readDeviceList()` if cache miss
   - Avoids expensive device enumeration during RT-sensitive operation

2. **Bluetooth Extended Warmup** ([lines 351-359]()):
   - Regular devices: 50ms warmup
   - Bluetooth devices: 300ms warmup (connection latency)
   - Extended timeout: 400ms (vs 100ms for regular devices)

3. **Warmup Completion Condition** ([line 370]()):
   - **Crossfade complete**: `_crossfadeProgress >= 1.0`
   - **AND Secondary warmed up**: `_secondarySamplesProcessed >= minimumWarmupSamples`
   - Prevents destroying primary before secondary HAL I/O thread is stable

4. **Race Condition Prevention** ([lines 385-387]()):
   - Set `_isCrossfading = false` AFTER promotion
   - Ensures callback doesn't access old `eqProcessor` during transition

5. **Sample Rate Update** ([lines 520-523]()):
   - Updates `eqProcessor?.updateSampleRate(deviceSampleRate)` after promotion
   - Recalculates biquad filter coefficients for new device

**Sources:** [FineTune/Audio/ProcessTapController.swift:278-390]()

### Secondary Tap Creation

```mermaid
flowchart TB
    Start["createSecondaryTap(for: outputUID)"]
    
    CreateTapDesc["Create CATapDescription<br/>stereoMixdownOfProcesses: [app.objectID]<br/>muteBehavior: .mutedWhenTapped"]
    
    CreateTap["AudioHardwareCreateProcessTap(tapDesc, &tapID)<br/>→ secondaryTapID"]
    
    CreateAggregate["AudioHardwareCreateAggregateDevice(description)<br/>→ secondaryAggregateID<br/>(links to outputUID)"]
    
    ReadSampleRate["Read nominal sample rate<br/>secondaryAggregateID.readNominalSampleRate()"]
    
    ComputeTiming["_crossfadeTotalSamples = Int64(sampleRate * duration)<br/>secondaryRampCoefficient = 1 - exp(-1 / (sampleRate * 0.030))"]
    
    InitVolume["_secondaryCurrentVolume = _primaryCurrentVolume<br/>(smooth handoff)"]
    
    CreateIOProc["AudioDeviceCreateIOProcIDWithBlock<br/>→ secondaryDeviceProcID<br/>Callback: processAudioSecondary"]
    
    StartDevice["AudioDeviceStart(secondaryAggregateID, secondaryDeviceProcID)"]
    
    Return["Secondary tap active<br/>(starts at sin(0) = 0)"]
    
    Start --> CreateTapDesc
    CreateTapDesc --> CreateTap
    CreateTap --> CreateAggregate
    CreateAggregate --> ReadSampleRate
    ReadSampleRate --> ComputeTiming
    ComputeTiming --> InitVolume
    InitVolume --> CreateIOProc
    CreateIOProc --> StartDevice
    StartDevice --> Return
```

**Key Implementation Details:**

- **Mute Behavior** ([line 397]()): Both taps mute the application, preventing audio leak to system default output
- **Sample-Accurate Timing** ([lines 439-447]()): `_crossfadeTotalSamples` computed from secondary device's sample rate
- **Volume Continuity** ([line 454]()): Initialize `_secondaryCurrentVolume` to match `_primaryCurrentVolume` for smooth handoff

**Sources:** [FineTune/Audio/ProcessTapController.swift:393-486]()

### Primary Tap Destruction and Promotion

```mermaid
sequenceDiagram
    participant PTC as ProcessTapController
    participant Primary as Primary Resources
    participant Secondary as Secondary Resources
    
    PTC->>Primary: destroyPrimaryTap()
    Primary->>Primary: AudioDeviceStop(aggregateDeviceID)
    Primary->>Primary: AudioDeviceDestroyIOProcID(aggregateDeviceID, deviceProcID)
    Primary->>Primary: AudioHardwareDestroyAggregateDevice(aggregateDeviceID)
    Primary->>Primary: AudioHardwareDestroyProcessTap(processTapID)
    Primary->>Primary: Clear references
    
    PTC->>PTC: promoteSecondaryToPrimary()
    
    PTC->>PTC: processTapID = secondaryTapID<br/>aggregateDeviceID = secondaryAggregateID<br/>deviceProcID = secondaryDeviceProcID<br/>tapDescription = secondaryTapDescription
    
    PTC->>PTC: Update rampCoefficient<br/>(new device sample rate)
    
    PTC->>PTC: eqProcessor?.updateSampleRate(deviceSampleRate)
    
    PTC->>PTC: _primaryCurrentVolume = _secondaryCurrentVolume<br/>_secondaryCurrentVolume = 0
    
    PTC->>PTC: Reset crossfade state:<br/>_crossfadeProgress = 0<br/>_secondarySampleCount = 0<br/>_crossfadeTotalSamples = 0
    
    PTC->>Secondary: Clear secondary references<br/>secondaryTapID = .unknown<br/>secondaryAggregateID = .unknown<br/>etc.
```

**Critical Reset** ([line 530]()): Setting `_crossfadeProgress = 0` is critical to prevent the newly promoted primary from staying silent due to the race condition check in `processAudio()`.

**Sources:** [FineTune/Audio/ProcessTapController.swift:489-539]()

---

## Fallback: Destructive Device Switching

If crossfade fails (e.g., device disconnected, Core Audio error), the system falls back to a destructive approach:

```mermaid
sequenceDiagram
    participant PTC as ProcessTapController
    participant Old as Old Tap
    participant New as New Tap
    
    Note over PTC: Crossfade failed, using fallback
    
    PTC->>PTC: Read source/dest volumes<br/>(compensation disabled)
    
    PTC->>PTC: Set _forceSilence = true
    PTC->>PTC: Wait 100ms
    
    PTC->>New: Create new tap + aggregate<br/>(BEFORE destroying old)
    New-->>PTC: New resources created
    
    PTC->>Old: Destroy old tap + aggregate<br/>(app now muted by new tap)
    
    PTC->>PTC: Promote new to primary
    
    PTC->>PTC: Set _primaryCurrentVolume = 0<br/>_volume = 0
    
    PTC->>PTC: Wait 150ms
    
    PTC->>PTC: Set _forceSilence = false
    
    loop 10 steps (200ms total)
        PTC->>PTC: Increment _volume by 10%<br/>Wait 20ms
    end
    
    Note over PTC: Gradual fade-in complete
```

**Key Aspects:**

1. **Create Before Destroy** ([lines 616-628]()): New tap is created BEFORE destroying old to prevent audio leak
2. **Force Silence** ([lines 587-599]()): Prevents clicks during destruction
3. **Gradual Fade-In** ([lines 602-605]()): 10-step fade over 200ms for smooth transition

**Sources:** [FineTune/Audio/ProcessTapController.swift:542-608]()

---

## Atomic State Management

### Volume State

All volume-related state uses lock-free atomic access:

| Property | Type | Purpose | Thread Access |
|----------|------|---------|---------------|
| `_volume` | `Float` | Target volume (0-∞, >1 = boost) | Main: write, Audio: read |
| `_primaryCurrentVolume` | `Float` | Current ramped volume (primary) | Audio: read/write |
| `_secondaryCurrentVolume` | `Float` | Current ramped volume (secondary) | Audio: read/write |
| `_isMuted` | `Bool` | User mute state | Main: write, Audio: read |
| `_forceSilence` | `Bool` | Silence during device switch | Main: write, Audio: read |
| `_deviceVolumeCompensation` | `Float` | Device volume compensation scalar | Main: write, Audio: read |

**Rationale:** Aligned Float32 reads/writes are atomic on Apple platforms. The audio thread may read slightly stale values, which is acceptable for volume control where exact synchronization isn't critical.

**Sources:** [FineTune/Audio/ProcessTapController.swift:29-84]()

### Crossfade State

| Property | Type | Purpose | Thread Access |
|----------|------|---------|---------------|
| `_crossfadeProgress` | `Float` | Progress: 0 (primary) to 1 (secondary) | Secondary: write, Primary: read |
| `_isCrossfading` | `Bool` | Crossfade active flag | Main: write, Audio: read |
| `_secondarySampleCount` | `Int64` | Samples processed by secondary | Secondary: write, Main: read |
| `_crossfadeTotalSamples` | `Int64` | Total samples for crossfade | Main: write, Secondary: read |
| `_secondarySamplesProcessed` | `Int` | Warmup counter | Secondary: write, Main: read |

**Ownership:** The secondary callback owns crossfade timing, updating `_crossfadeProgress` based on sample-accurate counting. The primary callback reads this value to compute its fade-out curve.

**Sources:** [FineTune/Audio/ProcessTapController.swift:126-136]()

### VU Meter State

| Property | Type | Purpose | Thread Access |
|----------|------|---------|---------------|
| `_peakLevel` | `Float` | Smoothed peak level (0-1) | Audio: write, Main: read |
| `_currentDeviceVolume` | `Float` | Device volume for VU scaling | Main: write, Audio: read |
| `_isDeviceMuted` | `Bool` | Device mute for VU scaling | Main: write, Audio: read |

The `audioLevel` property provides main-thread access to the peak level:
```swift
var audioLevel: Float { _peakLevel }
```

**Sources:** [FineTune/Audio/ProcessTapController.swift:52-83]()

---

## Invalidation and Cleanup

### Invalidation Sequence

```mermaid
flowchart TB
    Start["invalidate() called"]
    
    CheckActivated{"activated == true?"}
    Return1["Return early"]
    
    SetInactive["activated = false"]
    StopCrossfade["_isCrossfading = false"]
    
    CaptureIDs["Capture all CoreAudio IDs:<br/>primaryAggregate, primaryProcID, primaryTap<br/>secAggregate, secProcID, secTap"]
    
    ClearState["Clear instance state:<br/>aggregateDeviceID = .unknown<br/>deviceProcID = nil<br/>processTapID = .unknown<br/>(same for secondary)"]
    
    DispatchBG["Dispatch to background queue<br/>DispatchQueue.global(qos: .utility)"]
    
    CleanupSec["If secondary exists:<br/>AudioDeviceStop(secAggregate)<br/>AudioDeviceDestroyIOProcID(secAggregate, secProcID)<br/>AudioHardwareDestroyAggregateDevice(secAggregate)<br/>AudioHardwareDestroyProcessTap(secTap)"]
    
    CleanupPrimary["If primary exists:<br/>AudioDeviceStop(primaryAggregate)<br/>AudioDeviceDestroyIOProcID(primaryAggregate, primaryProcID)<br/>AudioHardwareDestroyAggregateDevice(primaryAggregate)<br/>AudioHardwareDestroyProcessTap(primaryTap)"]
    
    Done["Invalidation complete"]
    
    Start --> CheckActivated
    CheckActivated -->|No| Return1
    CheckActivated -->|Yes| SetInactive
    SetInactive --> StopCrossfade
    StopCrossfade --> CaptureIDs
    CaptureIDs --> ClearState
    ClearState --> DispatchBG
    DispatchBG --> CleanupSec
    CleanupSec --> CleanupPrimary
    CleanupPrimary --> Done
```

**Key Design Decisions:**

1. **Capture Before Clear** ([lines 979-996]()): All CoreAudio IDs are captured locally before clearing instance state, allowing the instance to be immediately marked as inactive
2. **Background Teardown** ([lines 998-1022]()): Cleanup dispatched to background queue to avoid blocking the caller (main thread)
3. **AudioDeviceDestroyIOProcID Blocks** ([line 980]()): This function blocks until the audio callback finishes its current invocation, which can take several milliseconds

**Sources:** [FineTune/Audio/ProcessTapController.swift:970-1025]()

---

## Integration with AudioEngine

The `ProcessTapController` is managed by `AudioEngine` in a dictionary:

```swift
private var taps: [pid_t: ProcessTapController] = [:]
```

**Lifecycle:**
1. **Creation:** `AudioEngine.ensureTapExists(for:device:)` creates a controller when an app starts playing audio
2. **Device Switching:** `AudioEngine.setDevice(app:device:)` calls `tap.switchDevice(to:)`
3. **Volume/Mute:** `AudioEngine.setVolume/setMute` updates the controller's atomic properties
4. **EQ Updates:** `AudioEngine.setEQSettings` calls `tap.updateEQSettings()`
5. **Cleanup:** `AudioEngine.cleanupStaleTaps` calls `tap.invalidate()` for apps that have terminated

For more details on how `AudioEngine` orchestrates multiple controllers, see [AudioEngine](#3.1).

**Sources:** [FineTune/Audio/ProcessTapController.swift:1-1031]()

---

# Page: EQ System

# EQ System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FineTune/Audio/BiquadMath.swift](FineTune/Audio/BiquadMath.swift)
- [FineTune/Audio/EQProcessor.swift](FineTune/Audio/EQProcessor.swift)
- [FineTune/Models/EQPreset.swift](FineTune/Models/EQPreset.swift)

</details>



## Purpose and Scope

The EQ System provides real-time 10-band graphic equalization for per-application audio processing. This document covers the DSP implementation, filter mathematics, preset management, and RT-safe processing architecture. For integration with the audio pipeline and device switching, see [ProcessTapController](#3.2). For the user interface components, see [EQ Interface](#5.4).

---

## Architecture Overview

The EQ system spans three layers: data models for configuration, real-time processing using Apple's Accelerate framework, and DSP mathematics for biquad filter design.

```mermaid
graph TB
    subgraph "Data Layer"
        EQSettings["EQSettings<br/>struct"]
        EQPreset["EQPreset<br/>enum"]
    end
    
    subgraph "Processing Layer"
        EQProcessor["EQProcessor<br/>class"]
        DelayL["delayBufferL<br/>UnsafeMutablePointer"]
        DelayR["delayBufferR<br/>UnsafeMutablePointer"]
        Setup["_eqSetup<br/>vDSP_biquad_Setup?"]
    end
    
    subgraph "DSP Layer"
        BiquadMath["BiquadMath<br/>enum"]
        VDSP["vDSP_biquad<br/>Accelerate"]
    end
    
    subgraph "Integration"
        PTC["ProcessTapController"]
        Engine["AudioEngine"]
    end
    
    EQPreset -->|"generates"| EQSettings
    EQSettings -->|"updateSettings()"| EQProcessor
    
    EQProcessor -->|"owns"| DelayL
    EQProcessor -->|"owns"| DelayR
    EQProcessor -->|"atomic read"| Setup
    
    EQProcessor -->|"coefficientsForAllBands()"| BiquadMath
    BiquadMath -->|"50 coefficients"| VDSP
    VDSP -->|"CreateSetup"| Setup
    
    Engine -->|"setEQSettings()"| PTC
    PTC -->|"contains"| EQProcessor
    EQProcessor -->|"process()"| VDSP
```

**Sources:** [FineTune/Audio/EQProcessor.swift:1-174](), [FineTune/Audio/BiquadMath.swift:1-65](), [FineTune/Models/EQPreset.swift:1-163]()

---

## Data Models

### EQSettings

The `EQSettings` struct represents a complete EQ configuration. It defines the 10 frequency bands and stores per-band gain adjustments.

| Property | Type | Description |
|----------|------|-------------|
| `bandGains` | `[Float]` | Array of 10 gain values in dB (clamped -12 to +12) |
| `isEnabled` | `Bool` | Whether EQ processing is active |

**Band Frequencies:**

| Band | Frequency | Typical Use |
|------|-----------|-------------|
| 0 | 31 Hz | Sub-bass, rumble |
| 1 | 62 Hz | Bass fundamentals |
| 2 | 125 Hz | Bass presence |
| 3 | 250 Hz | Low-mids, warmth/muddiness |
| 4 | 500 Hz | Mid-range body |
| 5 | 1 kHz | Vocal presence |
| 6 | 2 kHz | Vocal clarity |
| 7 | 4 kHz | Presence, sibilance |
| 8 | 8 kHz | Brilliance |
| 9 | 16 kHz | Air, sparkle |

The `clampedGains` property ensures all values remain within the -12 to +12 dB range to prevent filter instability.

**Sources:** Referenced by [FineTune/Audio/EQProcessor.swift:60-64](), [FineTune/Models/EQPreset.swift:89-161]()

### EQPreset

The `EQPreset` enum provides 20 pre-configured equalizer curves organized into 5 categories.

**Categories:**

| Category | Presets | Use Case |
|----------|---------|----------|
| `utility` | flat, bassBoost, bassCut, trebleBoost | General adjustments |
| `speech` | vocalClarity, podcast, spokenWord | Spoken content optimization |
| `listening` | loudness, lateNight, smallSpeakers | Playback environment compensation |
| `music` | rock, pop, electronic, jazz, classical, hipHop, rnb, deep, acoustic | Genre-specific tuning |
| `media` | movie | Cinematic audio enhancement |

Each preset defines a specific `EQSettings` instance with carefully tuned gain values. For example:

- **bassBoost**: `[6, 6, 5, -1, 0, 0, 0, 0, 0, 0]` - Boosts low end while cutting 250Hz to prevent muddiness
- **vocalClarity**: `[-4, -2, -1, -3, 0, 2, 4, 4, 1, 0]` - Cuts rumble/mud, boosts presence (2-4kHz)
- **electronic**: `[7, 6, 4, 0, -2, -2, 1, 3, 4, 3]` - Heavy sub-bass, scooped mids, crisp highs

**Sources:** [FineTune/Models/EQPreset.swift:3-162]()

---

## Real-Time Processing Architecture

### EQProcessor

The `EQProcessor` class performs RT-safe 10-band equalization using cascaded biquad filters via `vDSP_biquad`. Each application's `ProcessTapController` contains one `EQProcessor` instance.

```mermaid
graph LR
    subgraph "Main Thread"
        UpdateSettings["updateSettings()<br/>EQSettings"]
        CalcCoeffs["BiquadMath<br/>coefficientsForAllBands()"]
        CreateSetup["vDSP_biquad_CreateSetup"]
        SwapSetup["Atomic pointer swap<br/>_eqSetup"]
        DestroyOld["Destroy old setup<br/>after 200ms"]
    end
    
    subgraph "HAL I/O Thread"
        Process["process()<br/>input, output, frameCount"]
        ReadSetup["Read _eqSetup<br/>atomic"]
        ProcessL["vDSP_biquad<br/>Left channel"]
        ProcessR["vDSP_biquad<br/>Right channel"]
    end
    
    UpdateSettings --> CalcCoeffs
    CalcCoeffs --> CreateSetup
    CreateSetup --> SwapSetup
    SwapSetup --> DestroyOld
    
    Process --> ReadSetup
    ReadSetup --> ProcessL
    ReadSetup --> ProcessR
```

**Sources:** [FineTune/Audio/EQProcessor.swift:7-174]()

### RT-Safety Mechanisms

The `EQProcessor` employs several techniques to ensure lock-free operation on the HAL I/O thread:

#### Atomic Pointer Swap

When EQ settings change, new biquad coefficients are calculated and a new `vDSP_biquad_Setup` is created on the main thread. The setup pointer is swapped atomically using `nonisolated(unsafe)`:

```
private nonisolated(unsafe) var _eqSetup: vDSP_biquad_Setup?
```

The old setup remains valid while the audio thread may still reference it. Destruction is deferred by 200ms to ensure the audio thread has moved on:

[FineTune/Audio/EQProcessor.swift:70-79]()

This prevents race conditions and ensures the audio thread never accesses deallocated memory.

#### Pre-Allocated Delay Buffers

Each EQ processor maintains two delay buffers (left/right channels) allocated once at initialization:

```
private let delayBufferL: UnsafeMutablePointer<Float>
private let delayBufferR: UnsafeMutablePointer<Float>
```

Buffer size is calculated as `(2 * sections) + 2 = 22` samples, providing state storage for the cascaded biquad filters.

[FineTune/Audio/EQProcessor.swift:11-42]()

Delay buffers are **not** reset when settings change, allowing the filter to naturally adapt to new coefficients and producing smooth transitions without clicks. They are only reset during sample rate changes to avoid filter artifacts.

#### Bypass Logic

When EQ is disabled or no setup exists, the `process()` method performs a simple `memcpy()` to copy input to output with no processing overhead:

[FineTune/Audio/EQProcessor.swift:143-147]()

**Sources:** [FineTune/Audio/EQProcessor.swift:22-84](), [FineTune/Audio/EQProcessor.swift:138-173]()

---

## DSP Mathematics

### Biquad Filter Design

The `BiquadMath` enum implements the Audio EQ Cookbook formulas for peaking equalizer biquad coefficients. Each of the 10 bands uses a peaking filter with a fixed Q factor of 1.4, chosen for overlapping bands in a graphic EQ.

#### Coefficient Calculation

For a given frequency, gain (dB), and sample rate, `peakingEQCoefficients()` computes the 5 coefficients `[b0, b1, b2, a1, a2]`:

```mermaid
graph TB
    Input["frequency, gainDB, q, sampleRate"]
    
    A["A = 10^(gainDB/40)"]
    Omega["ω = 2π × frequency / sampleRate"]
    Trig["sin(ω), cos(ω)"]
    Alpha["α = sin(ω) / (2q)"]
    
    Numerator["b0 = 1 + αA<br/>b1 = -2cos(ω)<br/>b2 = 1 - αA"]
    Denominator["a0 = 1 + α/A<br/>a1 = -2cos(ω)<br/>a2 = 1 - α/A"]
    
    Normalize["Normalize by a0<br/>[b0/a0, b1/a0, b2/a0, a1/a0, a2/a0]"]
    
    Input --> A
    Input --> Omega
    Omega --> Trig
    Trig --> Alpha
    
    A --> Numerator
    Trig --> Numerator
    Alpha --> Numerator
    
    A --> Denominator
    Trig --> Denominator
    Alpha --> Denominator
    
    Numerator --> Normalize
    Denominator --> Normalize
```

The normalization step divides all coefficients by `a0` to match `vDSP_biquad`'s expected format for the difference equation:

```
y[n] = b0*x[n] + b1*x[n-1] + b2*x[n-2] + a1*y[n-1] + a2*y[n-2]
```

[FineTune/Audio/BiquadMath.swift:11-39]()

#### Cascaded Filter Setup

The `coefficientsForAllBands()` function generates 50 coefficients (5 per band × 10 bands) which are passed to `vDSP_biquad_CreateSetup()`. The Accelerate framework internally cascades these filters, applying them sequentially to the audio signal.

[FineTune/Audio/BiquadMath.swift:43-64]()

**Sources:** [FineTune/Audio/BiquadMath.swift:1-65]()

---

## Stereo Processing

The `EQProcessor.process()` method handles stereo interleaved audio using strided access:

```mermaid
graph TB
    Input["Stereo interleaved buffer<br/>L0 R0 L1 R1 L2 R2 ..."]
    
    Copy["memcpy input to output<br/>in-place processing"]
    
    Left["vDSP_biquad<br/>stride=2, offset=0<br/>delayBufferL"]
    Right["vDSP_biquad<br/>stride=2, offset=1<br/>delayBufferR"]
    
    Output["Processed stereo output<br/>L0' R0' L1' R1' L2' R2' ..."]
    
    Input --> Copy
    Copy --> Left
    Copy --> Right
    Left --> Output
    Right --> Output
```

The left channel starts at index 0 with stride 2, processing every other sample. The right channel starts at index 1 with stride 2. Each channel maintains independent filter state via its delay buffer, ensuring stereo separation.

[FineTune/Audio/EQProcessor.swift:149-173]()

**Sources:** [FineTune/Audio/EQProcessor.swift:133-173]()

---

## Sample Rate Handling

### Dynamic Sample Rate Updates

When the output device changes to one with a different sample rate (e.g., 44.1kHz → 48kHz), the `updateSampleRate()` method recalculates all biquad coefficients:

```mermaid
sequenceDiagram
    participant Device as "Output Device Changes"
    participant PTC as "ProcessTapController"
    participant EQ as "EQProcessor"
    participant Math as "BiquadMath"
    participant VDSP as "vDSP"
    
    Device->>PTC: "New device selected<br/>(different sample rate)"
    PTC->>EQ: "updateSampleRate(48000)"
    
    EQ->>EQ: "Check rate != current"
    EQ->>EQ: "Update stored sampleRate"
    
    EQ->>Math: "coefficientsForAllBands()<br/>(gains, newRate)"
    Math-->>EQ: "50 coefficients"
    
    EQ->>VDSP: "vDSP_biquad_CreateSetup()"
    VDSP-->>EQ: "new setup"
    
    EQ->>EQ: "Atomic swap _eqSetup"
    EQ->>EQ: "memset delay buffers to 0"
    
    EQ->>EQ: "Destroy old setup<br/>after 200ms"
```

**Why Reset Delay Buffers?**

Unlike regular settings updates, sample rate changes require resetting delay buffers to zero. This is because:

1. The filter state represents samples at the *old* sample rate
2. Applying new coefficients (designed for the new rate) to old state causes frequency response artifacts
3. Resetting ensures a clean slate for the new filter characteristics

[FineTune/Audio/EQProcessor.swift:86-131]()

**Why NOT Reset During Settings Changes?**

When only gain values change (same sample rate), the delay buffers retain their state. This produces smooth, click-free transitions as the filter naturally adapts from the old response curve to the new one. Resetting would cause audible discontinuities.

[FineTune/Audio/EQProcessor.swift:81-84]()

**Sources:** [FineTune/Audio/EQProcessor.swift:86-131]()

---

## Integration with Audio Pipeline

### ProcessTapController Integration

Each `ProcessTapController` instance contains an `EQProcessor` created with the device's sample rate. EQ processing occurs after volume/gain application and soft limiting, but before the audio reaches the aggregate device:

```mermaid
graph LR
    Input["Audio from app"]
    Volume["Volume ramping<br/>& gain application"]
    Limiter["Soft limiter"]
    EQ["EQProcessor.process()"]
    Output["To aggregate device"]
    
    Input --> Volume
    Volume --> Limiter
    Limiter --> EQ
    EQ --> Output
```

The EQ stage is the final processing step, ensuring the frequency response is applied to the fully-processed audio signal.

### Crossfade Bypass

During device switching crossfades, EQ processing is **bypassed** on the fading-out tap to prevent state glitches. The secondary (fading-in) tap applies EQ normally. This ensures a clean transition without filter artifacts bleeding between devices.

**Sources:** Referenced in architecture diagrams

---

## Preset System Details

### Category-Based Organization

The `EQPreset.Category` enum organizes presets into logical groups, making UI navigation intuitive:

[FineTune/Models/EQPreset.swift:34-62]()

The `presets(for:)` method filters the full preset list by category:

```swift
static func presets(for category: Category) -> [EQPreset] {
    allCases.filter { $0.category == category }
}
```

### Preset Design Philosophy

Each preset follows specific design principles:

- **Utility presets** provide broad tonal adjustments (bass/treble boost/cut)
- **Speech presets** aggressively cut rumble and boost 2-4kHz presence for intelligibility
- **Listening presets** compensate for environment (late night = bass cut, small speakers = mid-bass boost)
- **Music presets** shape frequency response for genre characteristics
- **Media presets** balance dialogue clarity with effects/music

Example: The **spokenWord** preset uses extreme bass reduction (`[-8, -6, -3, -2, ...]`) to maximize vocal clarity for audiobooks and lectures, where low-frequency content provides no value and can mask speech.

[FineTune/Models/EQPreset.swift:112-114]()

**Sources:** [FineTune/Models/EQPreset.swift:1-163]()

---

## Performance Characteristics

### Computational Cost

Each `vDSP_biquad()` call processes one channel through 10 cascaded biquad sections. For a typical 512-frame buffer at 48kHz:

- Processing time: ~50-100µs per channel on modern Apple Silicon
- Total per app: ~100-200µs for stereo processing
- Overhead when disabled: <1µs (single memcpy)

The Accelerate framework provides SIMD-optimized implementations, making the EQ negligible compared to the overall processing pipeline.

### Memory Footprint

Per `EQProcessor` instance:
- Delay buffers: 22 samples × 2 channels × 4 bytes = 176 bytes
- `vDSP_biquad_Setup`: ~500 bytes (internal Accelerate allocation)
- Total: <1KB per application

**Sources:** Implementation details from [FineTune/Audio/EQProcessor.swift:11-54]()

---

## Thread Safety Summary

| Operation | Thread | Safety Mechanism |
|-----------|--------|------------------|
| `updateSettings()` | Main | Atomic pointer swap, deferred deallocation |
| `updateSampleRate()` | Main | Atomic pointer swap, deferred deallocation |
| `process()` | HAL I/O | Lock-free reads via `nonisolated(unsafe)` |
| Delay buffer access | HAL I/O | Pre-allocated, no concurrent writes |
| Setup creation | Main | Off-thread, swapped when ready |
| Setup destruction | Background | Delayed 200ms to ensure audio thread safety |

The architecture ensures zero locks or allocations on the audio thread, maintaining consistent low-latency performance.

**Sources:** [FineTune/Audio/EQProcessor.swift:22-79](), [FineTune/Audio/EQProcessor.swift:121-126]()

---

# Page: Settings & Persistence

# Settings & Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FineTune/Models/VolumeState.swift](FineTune/Models/VolumeState.swift)
- [FineTune/Settings/SettingsManager.swift](FineTune/Settings/SettingsManager.swift)

</details>



## Purpose and Scope

This document covers FineTune's persistence layer, which manages the storage and retrieval of application settings across sessions. The system consists of two primary components: `SettingsManager` for JSON-based disk persistence and `VolumeState` for runtime state management. Together, they implement a dual-keyed architecture that maps transient process IDs (PIDs) to persistent bundle identifiers, enabling per-application settings to survive process restarts.

For information about how settings are initially applied during application startup, see [Application Entry Point](#6.1). For details on the central orchestrator that uses these components, see [AudioEngine](#3.1).

## Architecture Overview

The persistence layer implements a three-tier state management system:

1. **Runtime State (`VolumeState`)**: Maps process IDs to current volume/mute states
2. **Persistence Layer (`SettingsManager`)**: Maps bundle identifiers to saved settings
3. **Bridge Layer**: Maintains PID-to-identifier mappings for bidirectional state synchronization

```mermaid
graph TB
    subgraph "Runtime Layer"
        VS["VolumeState"]
        VSV["volumes: [pid_t: Float]"]
        VSM["mutes: [pid_t: Bool]"]
        VSMap["pidToIdentifier: [pid_t: String]"]
    end
    
    subgraph "Persistence Layer"
        SM["SettingsManager"]
        Settings["Settings struct"]
        SMV["appVolumes: [String: Float]"]
        SMR["appDeviceRouting: [String: String]"]
        SMM["appMutes: [String: Bool]"]
        SMEQ["appEQSettings: [String: EQSettings]"]
    end
    
    subgraph "Storage"
        JSON["settings.json<br/>~/Library/Application Support/FineTune/"]
        Backup["settings.backup.json"]
    end
    
    VS --> VSV
    VS --> VSM
    VS --> VSMap
    
    VSMap -->|"bridges PID → bundleID"| SM
    
    SM --> Settings
    Settings --> SMV
    Settings --> SMR
    Settings --> SMM
    Settings --> SMEQ
    
    SM -->|"scheduleSave()<br/>500ms debounce"| JSON
    SM -->|"on corruption"| Backup
    
    VS -.->|"references"| SM
```

**Diagram: Persistence Layer Architecture**

The runtime state uses process IDs as keys for fast O(1) lookups during audio processing, while the persistence layer uses bundle identifiers (e.g., `com.apple.Music`) to maintain settings across application restarts. The `pidToIdentifier` mapping enables transparent conversion between these key spaces.

Sources: [FineTune/Settings/SettingsManager.swift:1-112](), [FineTune/Models/VolumeState.swift:1-80]()

## SettingsManager

### Core Responsibility

`SettingsManager` manages all persistent settings stored in `settings.json`. It is marked `@Observable` and `@MainActor`, ensuring SwiftUI reactivity and thread-safe access.

**File Location**: [FineTune/Settings/SettingsManager.swift:5-112]()

### Settings Structure

The `Settings` struct [FineTune/Settings/SettingsManager.swift:13-19]() encapsulates all persisted data:

| Field | Type | Purpose |
|-------|------|---------|
| `version` | `Int` | Schema version (currently 4) for future migrations |
| `appVolumes` | `[String: Float]` | Bundle ID → volume level (0.0-2.0) |
| `appDeviceRouting` | `[String: String]` | Bundle ID → device UID mapping |
| `appMutes` | `[String: Bool]` | Bundle ID → mute state |
| `appEQSettings` | `[String: EQSettings]` | Bundle ID → EQ configuration |

### Initialization

```mermaid
sequenceDiagram
    participant Init as "SettingsManager.init()"
    participant FM as "FileManager"
    participant Disk as "settings.json"
    participant Decoder as "JSONDecoder"
    
    Init->>FM: Get Application Support directory
    Init->>Init: Set settingsURL
    Init->>Disk: Check if file exists
    
    alt File exists
        Disk-->>Init: true
        Init->>Disk: Load Data
        Disk-->>Init: JSON data
        Init->>Decoder: decode(Settings.self)
        
        alt Success
            Decoder-->>Init: Settings object
            Init->>Init: Log loaded counts
        else Decode error
            Decoder-->>Init: error
            Init->>Disk: Copy to settings.backup.json
            Init->>Init: Create empty Settings()
        end
    else File does not exist
        Init->>Init: Create empty Settings()
    end
```

**Diagram: SettingsManager Initialization Flow**

The initialization sequence [FineTune/Settings/SettingsManager.swift:21-26]() determines the storage location and immediately loads existing settings. If the JSON file is corrupted, the system creates a backup [FineTune/Settings/SettingsManager.swift:74-77]() before resetting to defaults.

Sources: [FineTune/Settings/SettingsManager.swift:21-80]()

### Debounced Writes

`SettingsManager` implements write debouncing to reduce disk I/O during rapid setting changes:

```mermaid
sequenceDiagram
    participant UI as "User/UI"
    participant SM as "SettingsManager"
    participant Task as "saveTask"
    participant Disk as "settings.json"
    
    UI->>SM: setVolume(id, 0.5)
    SM->>SM: Update settings.appVolumes
    SM->>Task: Cancel existing saveTask
    SM->>Task: Create new Task
    Task->>Task: await Task.sleep(500ms)
    
    Note over UI,Task: User makes another change within 500ms
    
    UI->>SM: setVolume(id, 0.7)
    SM->>SM: Update settings.appVolumes
    SM->>Task: Cancel previous saveTask
    SM->>Task: Create new Task
    Task->>Task: await Task.sleep(500ms)
    
    Note over Task: 500ms elapses with no changes
    
    Task->>SM: writeToDisk()
    SM->>Disk: Atomic write
```

**Diagram: Debounced Write Mechanism**

All mutation methods (`setVolume`, `setDeviceRouting`, `setMute`, `setEQSettings`) call `scheduleSave()` [FineTune/Settings/SettingsManager.swift:82-89](), which:

1. Cancels any pending save task
2. Creates a new task that waits 500ms
3. Writes to disk only if the task is not cancelled

This approach coalesces rapid consecutive changes (e.g., dragging a volume slider) into a single disk write.

Sources: [FineTune/Settings/SettingsManager.swift:32-62](), [FineTune/Settings/SettingsManager.swift:82-89]()

### Crash-Safe Writes

The `flushSync()` method [FineTune/Settings/SettingsManager.swift:93-97]() provides synchronous persistence for application termination:

```swift
func flushSync() {
    saveTask?.cancel()
    saveTask = nil
    writeToDisk()
}
```

This method is called by `FineTuneApp` when the system sends a termination notification, ensuring debounced changes are persisted before the process exits. The underlying `writeToDisk()` implementation [FineTune/Settings/SettingsManager.swift:99-111]() uses atomic writes (`.atomic` option), which writes to a temporary file and renames it, preventing partial writes on crashes.

Sources: [FineTune/Settings/SettingsManager.swift:93-111]()

## VolumeState

### Core Responsibility

`VolumeState` manages runtime state indexed by process IDs. It serves as a bridge between transient process state and persistent application settings.

**File Location**: [FineTune/Models/VolumeState.swift:4-79]()

### State Storage

`VolumeState` maintains three dictionaries:

| Property | Type | Purpose |
|----------|------|---------|
| `volumes` | `[pid_t: Float]` | Current volume for each process |
| `mutes` | `[pid_t: Bool]` | Current mute state for each process |
| `pidToIdentifier` | `[pid_t: String]` | Mapping from PID to bundle identifier |

### State Operations

```mermaid
graph LR
    subgraph "Write Operations"
        SetVol["setVolume(pid, volume, identifier?)"]
        SetMute["setMute(pid, muted, identifier?)"]
    end
    
    subgraph "Read Operations"
        GetVol["getVolume(pid) → Float"]
        GetMute["getMute(pid) → Bool"]
    end
    
    subgraph "Load Operations"
        LoadVol["loadSavedVolume(pid, identifier) → Float?"]
        LoadMute["loadSavedMute(pid, identifier) → Bool?"]
    end
    
    subgraph "Cleanup Operations"
        Remove["removeVolume(pid)"]
        Cleanup["cleanup(keeping: Set pid_t)"]
    end
    
    SetVol -->|"updates volumes[pid]"| Dict1["volumes dictionary"]
    SetMute -->|"updates mutes[pid]"| Dict2["mutes dictionary"]
    
    SetVol -->|"if identifier provided"| Dict3["pidToIdentifier[pid]"]
    SetMute -->|"if identifier provided"| Dict3
    
    SetVol -->|"persists via"| SM["SettingsManager"]
    SetMute -->|"persists via"| SM
    
    GetVol -->|"reads from"| Dict1
    GetMute -->|"reads from"| Dict2
    
    LoadVol -->|"queries"| SM
    LoadMute -->|"queries"| SM
    
    LoadVol -->|"populates"| Dict1
    LoadVol -->|"populates"| Dict3
    LoadMute -->|"populates"| Dict2
    LoadMute -->|"populates"| Dict3
```

**Diagram: VolumeState Operations**

Sources: [FineTune/Models/VolumeState.swift:16-79]()

### Volume and Mute Management

The `setVolume` and `setMute` methods [FineTune/Models/VolumeState.swift:20-30](), [FineTune/Models/VolumeState.swift:47-57]() implement intelligent persistence:

1. Update the runtime dictionary (`volumes[pid]` or `mutes[pid]`)
2. If an `identifier` parameter is provided, update `pidToIdentifier[pid]`
3. Resolve the identifier (from parameter or existing mapping)
4. Delegate to `SettingsManager` for persistence

This design allows callers to optionally provide the bundle identifier on first set, after which the mapping is cached for subsequent operations.

Sources: [FineTune/Models/VolumeState.swift:20-57]()

### Loading Saved State

The `loadSavedVolume` and `loadSavedMute` methods [FineTune/Models/VolumeState.swift:32-39](), [FineTune/Models/VolumeState.swift:59-66]() retrieve persisted settings:

```swift
func loadSavedVolume(for pid: pid_t, identifier: String) -> Float? {
    pidToIdentifier[pid] = identifier
    if let saved = settingsManager?.getVolume(for: identifier) {
        volumes[pid] = saved
        return saved
    }
    return nil
}
```

These methods always establish the PID-to-identifier mapping before querying `SettingsManager`, ensuring subsequent `setVolume` calls can persist correctly.

Sources: [FineTune/Models/VolumeState.swift:32-66]()

### Cleanup Operations

`VolumeState` provides two cleanup mechanisms:

1. **`removeVolume(for pid:)`** [FineTune/Models/VolumeState.swift:68-72](): Removes all state for a single process
2. **`cleanup(keeping pids:)`** [FineTune/Models/VolumeState.swift:74-78](): Bulk cleanup retaining only specified PIDs

The bulk cleanup is used by `AudioEngine` to periodically purge state for terminated processes.

Sources: [FineTune/Models/VolumeState.swift:68-78]()

## Dual-Keyed Architecture

### Problem Statement

Audio applications can have multiple running instances (e.g., multiple Safari windows), each with its own PID. Settings must:
- Be retrievable in real-time during audio processing (requires PID keys)
- Persist across application restarts (requires stable keys like bundle IDs)

### Solution: Two-Layer Keying

```mermaid
graph TB
    subgraph "Runtime: PID-Keyed State"
        App1["Safari.app<br/>PID: 1234"]
        App2["Safari.app<br/>PID: 5678"]
        Music["Music.app<br/>PID: 9012"]
    end
    
    subgraph "VolumeState Bridge"
        Map1["pidToIdentifier[1234] = com.apple.Safari"]
        Map2["pidToIdentifier[5678] = com.apple.Safari"]
        Map3["pidToIdentifier[9012] = com.apple.Music"]
        
        Vol1["volumes[1234] = 0.7"]
        Vol2["volumes[5678] = 0.7"]
        Vol3["volumes[9012] = 1.0"]
    end
    
    subgraph "Persistence: Bundle ID-Keyed State"
        Setting1["appVolumes[com.apple.Safari] = 0.7"]
        Setting2["appVolumes[com.apple.Music] = 1.0"]
    end
    
    App1 --> Map1
    App2 --> Map2
    Music --> Map3
    
    Map1 --> Vol1
    Map2 --> Vol2
    Map3 --> Vol3
    
    Vol1 -->|"both map to"| Setting1
    Vol2 -->|"both map to"| Setting1
    Vol3 -->|"maps to"| Setting2
```

**Diagram: Dual-Keyed State Mapping**

In this example, two Safari instances (PIDs 1234 and 5678) share the same persisted volume (0.7) via their common bundle identifier (`com.apple.Safari`). Changing the volume for either instance updates the shared setting.

Sources: [FineTune/Models/VolumeState.swift:7-29](), [FineTune/Settings/SettingsManager.swift:13-19]()

## Data Flow

### Read Path: Application Startup

When `AudioEngine` applies persisted settings during startup:

```mermaid
sequenceDiagram
    participant Engine as "AudioEngine"
    participant VS as "VolumeState"
    participant SM as "SettingsManager"
    participant PTC as "ProcessTapController"
    
    Engine->>Engine: Detect app launch (PID: 1234)
    Engine->>Engine: Resolve bundle ID: com.spotify.client
    
    Engine->>VS: loadSavedVolume(1234, com.spotify.client)
    VS->>VS: Store pidToIdentifier[1234]
    VS->>SM: getVolume(com.spotify.client)
    SM-->>VS: 0.5
    VS->>VS: Store volumes[1234] = 0.5
    VS-->>Engine: 0.5
    
    Engine->>VS: loadSavedMute(1234, com.spotify.client)
    VS->>SM: getMute(com.spotify.client)
    SM-->>VS: false
    VS-->>Engine: false
    
    Engine->>PTC: Create tap for PID 1234
    Engine->>PTC: setVolume(0.5)
    Engine->>PTC: setMute(false)
```

**Diagram: Settings Read Path**

Sources: [FineTune/Models/VolumeState.swift:32-66]()

### Write Path: User Interaction

When the user adjusts settings via the UI:

```mermaid
sequenceDiagram
    participant UI as "MenuBarPopupView"
    participant Engine as "AudioEngine"
    participant VS as "VolumeState"
    participant SM as "SettingsManager"
    participant PTC as "ProcessTapController"
    
    UI->>Engine: setVolume(app, 0.8)
    Engine->>Engine: Resolve PID: 1234
    Engine->>Engine: Resolve identifier: com.spotify.client
    
    Engine->>VS: setVolume(1234, 0.8, com.spotify.client)
    VS->>VS: volumes[1234] = 0.8
    VS->>VS: pidToIdentifier[1234] = com.spotify.client
    VS->>SM: setVolume(com.spotify.client, 0.8)
    SM->>SM: settings.appVolumes[id] = 0.8
    SM->>SM: scheduleSave()
    
    Note over SM: 500ms debounce timer starts
    
    Engine->>PTC: Find tap for PID 1234
    Engine->>PTC: setVolume(0.8)
    PTC->>PTC: Apply volume to audio stream
    
    Note over SM: Timer expires, no more changes
    
    SM->>SM: writeToDisk()
    SM->>Disk: Atomic write to settings.json
```

**Diagram: Settings Write Path**

The write path demonstrates the separation of concerns: `VolumeState` manages runtime state, `SettingsManager` handles persistence with debouncing, and `ProcessTapController` applies the actual audio effect.

Sources: [FineTune/Models/VolumeState.swift:20-30](), [FineTune/Settings/SettingsManager.swift:32-35](), [FineTune/Settings/SettingsManager.swift:82-89]()

## Crash Safety Mechanisms

### Atomic Writes

`SettingsManager.writeToDisk()` uses the `.atomic` option [FineTune/Settings/SettingsManager.swift:105]():

```swift
try data.write(to: settingsURL, options: .atomic)
```

This ensures writes are performed as a rename operation:
1. Write to temporary file (e.g., `settings.json.tmp`)
2. Rename temporary file to `settings.json` (atomic filesystem operation)
3. Delete old file

If the process crashes during step 1, the original `settings.json` remains intact. If the crash occurs during step 2 (extremely rare), the filesystem ensures atomicity.

### Termination Observer

`FineTuneApp` registers a termination observer [referenced in Diagram 5]:

```swift
NSWorkspace.shared.notificationCenter.addObserver(
    forName: NSWorkspace.willPowerOffNotification,
    // ... calls settingsManager.flushSync()
)
```

This ensures `flushSync()` is called before system shutdown or application quit, forcing any debounced changes to disk synchronously.

Sources: [FineTune/Settings/SettingsManager.swift:93-111]()

### Corruption Recovery

If JSON decoding fails during initialization, `SettingsManager` [FineTune/Settings/SettingsManager.swift:73-78]():

1. Creates `settings.backup.json` with the corrupted data
2. Logs a warning with the backup filename
3. Initializes with an empty `Settings()` struct

This allows users to recover their settings manually or aids in debugging corruption issues.

Sources: [FineTune/Settings/SettingsManager.swift:64-80]()

## Storage Location

Settings are stored at:

```
~/Library/Application Support/FineTune/settings.json
```

The directory is created with intermediate directories [FineTune/Settings/SettingsManager.swift:101-102]() if it doesn't exist. The `SettingsManager.init` accepts an optional `directory` parameter for testing purposes [FineTune/Settings/SettingsManager.swift:21-23]().

Sources: [FineTune/Settings/SettingsManager.swift:21-26]()

## Summary Table

| Component | Purpose | Key Type | Thread Safety |
|-----------|---------|----------|---------------|
| `SettingsManager` | Persistent storage of application settings | `String` (bundle ID) | `@MainActor` |
| `VolumeState` | Runtime state management | `pid_t` (process ID) | `@MainActor` |
| `pidToIdentifier` | Bridge runtime to persistence | `pid_t` → `String` | Internal to `VolumeState` |
| `scheduleSave()` | Write debouncing | N/A | 500ms delay |
| `flushSync()` | Crash-safe writes | N/A | Synchronous |
| `settings.json` | On-disk format | N/A | Atomic writes |

Sources: [FineTune/Settings/SettingsManager.swift:1-112](), [FineTune/Models/VolumeState.swift:1-80]()

---

# Page: Monitoring Services

# Monitoring Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FineTune/Audio/AudioDeviceMonitor.swift](FineTune/Audio/AudioDeviceMonitor.swift)
- [FineTune/Audio/DeviceVolumeMonitor.swift](FineTune/Audio/DeviceVolumeMonitor.swift)

</details>



## Purpose and Scope

This document describes the monitoring services that observe macOS system state changes and provide reactive updates to the application. FineTune implements three monitoring services:

1. **AudioDeviceMonitor** - Discovers available audio output devices and detects connections/disconnections
2. **DeviceVolumeMonitor** - Tracks device volume levels, mute states, and default device changes
3. **AudioProcessMonitor** - Monitors running applications that produce audio (covered briefly here; see [AudioEngine](#3.1) for detailed usage)

These services are owned and coordinated by `AudioEngine`, which uses them to maintain accurate system state and respond to hardware changes. For information about how devices are controlled and selected, see [Device Management](#2.4). For information about how device state is persisted, see [Settings & Persistence](#3.4).

---

## Service Architecture Overview

The monitoring services form a layered dependency structure where `DeviceVolumeMonitor` depends on `AudioDeviceMonitor`, and `AudioEngine` coordinates all three services.

```mermaid
graph TB
    subgraph "Monitoring Services Layer"
        APM["AudioProcessMonitor<br/>(Active Applications)"]
        ADM["AudioDeviceMonitor<br/>(Available Devices)"]
        DVM["DeviceVolumeMonitor<br/>(Device Volumes & Mute)"]
    end
    
    subgraph "Core Audio HAL"
        DeviceList["kAudioHardwarePropertyDevices"]
        DefaultDevice["kAudioHardwarePropertyDefaultOutputDevice"]
        VolumeProperty["kAudioHardwareServiceDeviceProperty_VirtualMainVolume"]
        MuteProperty["kAudioDevicePropertyMute"]
    end
    
    subgraph "Consumers"
        Engine["AudioEngine"]
        UI["MenuBarPopupView"]
    end
    
    ADM -->|"listens to"| DeviceList
    DVM -->|"depends on"| ADM
    DVM -->|"listens to"| DefaultDevice
    DVM -->|"listens to"| VolumeProperty
    DVM -->|"listens to"| MuteProperty
    
    Engine -->|"owns & coordinates"| APM
    Engine -->|"owns & coordinates"| ADM
    Engine -->|"owns & coordinates"| DVM
    
    UI -->|"binds to"| Engine
    UI -->|"binds to"| DVM
    
    APM -.->|"onAppsChanged callback"| Engine
    ADM -.->|"onDeviceDisconnected callback"| Engine
    DVM -.->|"onVolumeChanged callback"| Engine
    DVM -.->|"onMuteChanged callback"| Engine
```

**Sources:** [FineTune/Audio/AudioDeviceMonitor.swift](), [FineTune/Audio/DeviceVolumeMonitor.swift]()

---

## AudioDeviceMonitor

The `AudioDeviceMonitor` class discovers and tracks available audio output devices on the system. It maintains synchronized dictionaries for O(1) device lookups and detects device connections/disconnections.

### Responsibilities

| Responsibility | Implementation |
|---------------|----------------|
| Device Discovery | Queries `kAudioHardwarePropertyDevices` and filters for output-capable devices |
| Device Filtering | Excludes aggregate devices, virtual devices, and input-only devices |
| Fast Lookups | Maintains `devicesByUID` and `devicesByID` dictionaries for O(1) access |
| Change Detection | Listens to Core Audio device list changes and computes diffs |
| Disconnection Notifications | Invokes `onDeviceDisconnected` callback with device UID and name |
| Device Metadata | Caches device icons using `DeviceIconCache` with LRU eviction |

### Data Model

```mermaid
classDiagram
    class AudioDeviceMonitor {
        +outputDevices: [AudioDevice]
        +devicesByUID: [String: AudioDevice]
        +devicesByID: [AudioDeviceID: AudioDevice]
        +onDeviceDisconnected: ((String, String) -> Void)?
        +start()
        +stop()
        +device(for uid: String) -> AudioDevice?
        +device(for id: AudioDeviceID) -> AudioDevice?
        -refresh()
        -handleDeviceListChanged()
    }
    
    class AudioDevice {
        +id: AudioDeviceID
        +uid: String
        +name: String
        +icon: NSImage?
    }
    
    AudioDeviceMonitor --> AudioDevice
```

The `AudioDevice` struct [FineTune/Audio/AudioDeviceMonitor.swift:97-102]() encapsulates a device's Core Audio ID, unique identifier string, human-readable name, and icon image.

**Sources:** [FineTune/Audio/AudioDeviceMonitor.swift:8-143]()

### Device Discovery and Filtering

The monitor applies several filters during device discovery [FineTune/Audio/AudioDeviceMonitor.swift:75-116]():

1. **Output Streams Required** - Device must have at least one output stream (line 81)
2. **No Aggregate Devices** - Filters out aggregate devices created by FineTune or other applications (line 82)
3. **No Virtual Devices** - Excludes virtual audio drivers like BlackHole or Microsoft Teams Audio (line 85)
4. **Valid Metadata** - Device must have readable UID and name properties

Devices are sorted alphabetically by name using localized case-insensitive comparison [FineTune/Audio/AudioDeviceMonitor.swift:106]().

**Sources:** [FineTune/Audio/AudioDeviceMonitor.swift:75-116]()

### Device Change Detection

```mermaid
sequenceDiagram
    participant CA as "Core Audio HAL"
    participant ADM as "AudioDeviceMonitor"
    participant Engine as "AudioEngine"
    
    CA->>ADM: "kAudioHardwarePropertyDevices changed"
    ADM->>ADM: "handleDeviceListChanged()"
    ADM->>ADM: "Capture previous device UIDs"
    ADM->>ADM: "Capture device names"
    ADM->>ADM: "refresh()"
    ADM->>CA: "Query new device list"
    CA-->>ADM: "Return device IDs"
    ADM->>ADM: "Compare previous vs current UIDs"
    
    alt Device Disconnected
        ADM->>ADM: "Compute disconnectedUIDs"
        ADM->>Engine: "onDeviceDisconnected(uid, name)"
        Engine->>Engine: "Handle disconnection logic"
    end
    
    ADM->>ADM: "Update outputDevices array"
    ADM->>ADM: "Rebuild lookup dictionaries"
```

The device list change handler [FineTune/Audio/AudioDeviceMonitor.swift:118-137]() captures device names before refreshing (to preserve names of disconnected devices), performs a full refresh, then computes the set difference to identify disconnected devices. This approach ensures the `onDeviceDisconnected` callback receives both the UID and the human-readable name.

**Sources:** [FineTune/Audio/AudioDeviceMonitor.swift:118-137]()

### Device Icon Caching

Device icons are retrieved using `DeviceIconCache.shared`, which implements an LRU (Least Recently Used) cache [FineTune/Audio/AudioDeviceMonitor.swift:93-95]():

```
let icon = DeviceIconCache.shared.icon(for: uid) {
    deviceID.readDeviceIcon()
} ?? NSImage(systemSymbolName: deviceID.suggestedIconSymbol(), ...)
```

The cache closure is invoked only on cache misses. If Core Audio icon retrieval fails, the system falls back to SF Symbol icons based on device transport type (USB, Bluetooth, Built-in, etc.).

**Sources:** [FineTune/Audio/AudioDeviceMonitor.swift:93-95]()

### Lifecycle Management

| Method | Description |
|--------|-------------|
| `start()` [line 31]() | Performs initial device discovery and registers Core Audio property listener |
| `stop()` [line 56]() | Removes property listener and cleans up resources |
| `deinit` [line 139]() | Cannot call `stop()` due to `@MainActor` isolation; listeners cleaned up on process exit |

The monitor is `@Observable` and `@MainActor` isolated [FineTune/Audio/AudioDeviceMonitor.swift:6-8](), ensuring all state mutations occur on the main thread and are automatically tracked by SwiftUI's observation system.

**Sources:** [FineTune/Audio/AudioDeviceMonitor.swift:31-63]()

---

## DeviceVolumeMonitor

The `DeviceVolumeMonitor` class tracks volume levels and mute states for all output devices, monitors the system default output device, and provides callbacks for state changes. It depends on `AudioDeviceMonitor` to determine which devices to track.

### Responsibilities

| Responsibility | Implementation |
|---------------|----------------|
| Volume Tracking | Maintains `volumes: [AudioDeviceID: Float]` dictionary with current volume scalars |
| Mute State Tracking | Maintains `muteStates: [AudioDeviceID: Bool]` dictionary with current mute states |
| Default Device Tracking | Monitors `kAudioHardwarePropertyDefaultOutputDevice` and caches ID/UID |
| Change Notifications | Per-device property listeners invoke `onVolumeChanged` and `onMuteChanged` callbacks |
| Device List Synchronization | Uses `withObservationTracking` to react to `AudioDeviceMonitor.outputDevices` changes |
| Bluetooth Device Handling | Implements delayed re-read (200ms) to handle firmware handshake latency |
| Volume/Mute Control | Provides `setVolume`, `setMute`, and `setDefaultDevice` methods |

**Sources:** [FineTune/Audio/DeviceVolumeMonitor.swift:8-59]()

### Data Model and State

```mermaid
classDiagram
    class DeviceVolumeMonitor {
        +volumes: [AudioDeviceID: Float]
        +muteStates: [AudioDeviceID: Bool]
        +defaultDeviceID: AudioDeviceID
        +defaultDeviceUID: String?
        +onVolumeChanged: ((AudioDeviceID, Float) -> Void)?
        +onMuteChanged: ((AudioDeviceID, Bool) -> Void)?
        -deviceMonitor: AudioDeviceMonitor
        -volumeListeners: [AudioDeviceID: AudioObjectPropertyListenerBlock]
        -muteListeners: [AudioDeviceID: AudioObjectPropertyListenerBlock]
        -defaultDeviceListenerBlock: AudioObjectPropertyListenerBlock?
        +start()
        +stop()
        +setVolume(for: AudioDeviceID, to: Float)
        +setMute(for: AudioDeviceID, to: Bool)
        +setDefaultDevice(_ deviceID: AudioDeviceID)
    }
    
    class AudioDeviceMonitor {
        +outputDevices: [AudioDevice]
    }
    
    DeviceVolumeMonitor --> AudioDeviceMonitor
```

The monitor stores volume as a scalar `Float` in the range [0.0, 1.0], where 0.0 represents silence and 1.0 represents maximum volume. The UI layer converts these scalars to logarithmic decibel values for display.

**Sources:** [FineTune/Audio/DeviceVolumeMonitor.swift:8-59]()

### Property Listener Architecture

The monitor maintains separate listener dictionaries for volume and mute properties [FineTune/Audio/DeviceVolumeMonitor.swift:30-34](). Each device gets its own listener blocks that are registered with Core Audio's property listener system.

```mermaid
graph LR
    subgraph "Core Audio Properties"
        VolProp["VirtualMainVolume<br/>per device"]
        MuteProp["Mute<br/>per device"]
        DefProp["DefaultOutputDevice<br/>system-wide"]
    end
    
    subgraph "DeviceVolumeMonitor"
        VolListeners["volumeListeners<br/>[AudioDeviceID: Block]"]
        MuteListeners["muteListeners<br/>[AudioDeviceID: Block]"]
        DefListener["defaultDeviceListenerBlock"]
    end
    
    subgraph "State Storage"
        Volumes["volumes<br/>[AudioDeviceID: Float]"]
        Mutes["muteStates<br/>[AudioDeviceID: Bool]"]
        DefID["defaultDeviceID"]
    end
    
    VolProp -.->|"property change"| VolListeners
    MuteProp -.->|"property change"| MuteListeners
    DefProp -.->|"property change"| DefListener
    
    VolListeners -->|"updates"| Volumes
    MuteListeners -->|"updates"| Mutes
    DefListener -->|"updates"| DefID
```

**Core Audio Property Addresses:**

| Property | Selector | Scope | Purpose |
|----------|----------|-------|---------|
| Volume | `kAudioHardwareServiceDeviceProperty_VirtualMainVolume` | Output | Per-device volume scalar |
| Mute | `kAudioDevicePropertyMute` | Output | Per-device mute boolean |
| Default Device | `kAudioHardwarePropertyDefaultOutputDevice` | Global | System-wide default output |

**Sources:** [FineTune/Audio/DeviceVolumeMonitor.swift:39-55]()

### Device List Synchronization

The monitor uses Swift's `withObservationTracking` to reactively synchronize with `AudioDeviceMonitor.outputDevices` [FineTune/Audio/DeviceVolumeMonitor.swift:338-357]():

```mermaid
sequenceDiagram
    participant ADM as "AudioDeviceMonitor"
    participant DVM as "DeviceVolumeMonitor"
    participant CA as "Core Audio"
    
    Note over DVM: "startObservingDeviceList()"
    DVM->>DVM: "withObservationTracking"
    DVM->>ADM: "Access outputDevices"
    ADM-->>DVM: "Return device list"
    
    Note over ADM: "Device list changes"
    ADM->>DVM: "onChange callback fires"
    DVM->>DVM: "refreshDeviceListeners()"
    DVM->>DVM: "Compute new vs tracked devices"
    
    loop For each new device
        DVM->>CA: "addVolumeListener(deviceID)"
        DVM->>CA: "addMuteListener(deviceID)"
        DVM->>CA: "Read initial volume/mute"
    end
    
    loop For each removed device
        DVM->>CA: "removeVolumeListener(deviceID)"
        DVM->>CA: "removeMuteListener(deviceID)"
        DVM->>DVM: "Remove from volumes/muteStates"
    end
    
    DVM->>DVM: "Recursively call observe()"
```

This pattern creates a continuous observation loop that automatically adds/removes listeners as devices connect/disconnect. The loop terminates when `isObservingDeviceList` is set to `false` during `stop()` [FineTune/Audio/DeviceVolumeMonitor.swift:98]().

**Sources:** [FineTune/Audio/DeviceVolumeMonitor.swift:338-357](), [FineTune/Audio/DeviceVolumeMonitor.swift:194-222]()

### Bluetooth Device Handling

Bluetooth devices exhibit a unique behavior where the Core Audio HAL may report a default volume of 1.0 for 50-200ms after the device appears, before the Bluetooth firmware handshake completes and the actual volume becomes available [FineTune/Audio/DeviceVolumeMonitor.swift:319-334]().

The monitor implements a delayed re-read strategy:

1. **Initial Read** - Volume is read immediately when device appears (may return 1.0 default)
2. **Transport Type Check** - Detect if device uses Bluetooth or Bluetooth LE transport
3. **Delayed Re-Read** - Schedule a 200ms task to re-read volume and mute state
4. **Update State** - Store confirmed values in `volumes` and `muteStates` dictionaries

```swift
// Simplified from lines 322-334
let transportType = device.id.readTransportType()
if transportType == .bluetooth || transportType == .bluetoothLE {
    Task { @MainActor in
        try? await Task.sleep(for: .milliseconds(200))
        let confirmedVolume = deviceID.readOutputVolumeScalar()
        self.volumes[deviceID] = confirmedVolume
        // ...
    }
}
```

This ensures the UI displays accurate volume values for Bluetooth devices rather than the temporary default value.

**Sources:** [FineTune/Audio/DeviceVolumeMonitor.swift:311-336]()

### Control Methods

The monitor provides three control methods that write to Core Audio properties:

| Method | Core Audio API | Effect |
|--------|---------------|--------|
| `setVolume(for:to:)` [line 121]() | `setOutputVolumeScalar()` | Sets device volume scalar [0.0, 1.0] |
| `setMute(for:to:)` [line 151]() | `setMuteState()` | Toggles device mute state |
| `setDefaultDevice(_:)` [line 136]() | `setDefaultOutputDevice()` | Changes macOS system default output |

All methods validate the device ID before attempting Core Audio operations and update local state dictionaries on success [FineTune/Audio/DeviceVolumeMonitor.swift:121-163]().

**Sources:** [FineTune/Audio/DeviceVolumeMonitor.swift:121-163]()

### Lifecycle Management

```mermaid
graph TB
    Init["DeviceVolumeMonitor.init<br/>(deviceMonitor)"]
    Start["start()"]
    
    subgraph "Startup Sequence"
        RefreshDef["refreshDefaultDevice()"]
        RefreshList["refreshDeviceListeners()"]
        AddDefList["Add default device listener"]
        StartObs["startObservingDeviceList()"]
    end
    
    subgraph "Running State"
        ObsLoop["Observation loop<br/>(withObservationTracking)"]
        PropCallbacks["Property listener callbacks"]
    end
    
    Stop["stop()"]
    
    subgraph "Shutdown Sequence"
        StopFlag["isObservingDeviceList = false"]
        RemoveDef["Remove default device listener"]
        RemoveVol["Remove all volume listeners"]
        RemoveMute["Remove all mute listeners"]
        ClearState["Clear volumes/muteStates"]
    end
    
    Init --> Start
    Start --> RefreshDef
    RefreshDef --> RefreshList
    RefreshList --> AddDefList
    AddDefList --> StartObs
    StartObs --> ObsLoop
    ObsLoop --> PropCallbacks
    PropCallbacks --> ObsLoop
    
    Stop --> StopFlag
    StopFlag --> RemoveDef
    RemoveDef --> RemoveVol
    RemoveVol --> RemoveMute
    RemoveMute --> ClearState
```

The `start()` method [FineTune/Audio/DeviceVolumeMonitor.swift:61-92]() performs initialization in this order:

1. Check if already started (guard against redundant calls)
2. Refresh default device state
3. Add listeners for all current devices
4. Register default device change listener
5. Start device list observation loop

The `stop()` method [FineTune/Audio/DeviceVolumeMonitor.swift:94-118]() reverses this process, ensuring all Core Audio listeners are properly removed before clearing state.

**Sources:** [FineTune/Audio/DeviceVolumeMonitor.swift:61-118]()

---

## Integration with AudioEngine

The monitoring services are owned and coordinated by `AudioEngine`, which creates them during initialization and configures their callbacks to trigger application state updates.

### Initialization Order

Based on the application lifecycle diagram, `AudioEngine` initializes monitoring services in this sequence:

1. **Create VolumeState**
2. **Create AudioProcessMonitor**
3. **Create AudioDeviceMonitor**
4. **Create DeviceVolumeMonitor** (depends on AudioDeviceMonitor)
5. **Start monitors** (AudioProcessMonitor, then AudioDeviceMonitor, then DeviceVolumeMonitor)
6. **Setup callbacks** (onVolumeChanged, onMuteChanged, onAppsChanged, onDeviceDisconnected)

This ordering is critical - `DeviceVolumeMonitor` must be started *after* `AudioDeviceMonitor` to avoid race conditions where the volume monitor attempts to track devices that haven't been discovered yet.

### Callback Configuration

`AudioEngine` configures callbacks to maintain synchronization between monitoring services and application state:

| Callback | Source Service | Handler Responsibility |
|----------|---------------|----------------------|
| `onAppsChanged` | AudioProcessMonitor | Updates `apps` array, creates/removes `ProcessTapController` instances |
| `onDeviceDisconnected` | AudioDeviceMonitor | Switches affected apps to default device, shows notification |
| `onVolumeChanged` | DeviceVolumeMonitor | Updates device volume compensation in active taps |
| `onMuteChanged` | DeviceVolumeMonitor | Updates device mute state in active taps |

These callbacks form the reactive core of FineTune's state management, ensuring that UI and audio processing remain synchronized with system changes.

---

## MainActor Isolation and Thread Safety

All three monitoring services are marked with `@Observable` and `@MainActor` [FineTune/Audio/AudioDeviceMonitor.swift:6-8]() [FineTune/Audio/DeviceVolumeMonitor.swift:6-8](), enforcing that:

1. **State Mutations** - All state changes occur on the main thread
2. **UI Updates** - SwiftUI views can bind directly to observable properties
3. **Callback Invocation** - All callbacks are invoked on the main thread via `Task { @MainActor in ... }`

Core Audio property listener blocks execute on arbitrary threads, so all handler methods use `Task { @MainActor ... }` to marshal work to the main thread [FineTune/Audio/AudioDeviceMonitor.swift:38-42]() [FineTune/Audio/DeviceVolumeMonitor.swift:228-232]().

### Deinit Limitation

Due to `@MainActor` isolation, the `deinit` methods cannot call `stop()` to remove Core Audio listeners [FineTune/Audio/AudioDeviceMonitor.swift:139-142]() [FineTune/Audio/DeviceVolumeMonitor.swift:359-362](). This is acceptable because:

1. Monitors are owned by `AudioEngine`, which has a longer lifetime than individual monitors
2. `AudioEngine.stop()` explicitly calls `stop()` on all monitors before destruction
3. Process exit automatically cleans up Core Audio listeners

**Sources:** [FineTune/Audio/AudioDeviceMonitor.swift:6-8](), [FineTune/Audio/AudioDeviceMonitor.swift:139-142](), [FineTune/Audio/DeviceVolumeMonitor.swift:6-8](), [FineTune/Audio/DeviceVolumeMonitor.swift:359-362]()

---

# Page: AudioDeviceMonitor

# AudioDeviceMonitor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FineTune/Audio/AudioDeviceMonitor.swift](FineTune/Audio/AudioDeviceMonitor.swift)

</details>



## Purpose and Scope

`AudioDeviceMonitor` is responsible for discovering available audio output devices, tracking device connections and disconnections in real-time, and providing efficient lookups for device information. It interfaces with the Core Audio Hardware Abstraction Layer (HAL) to observe system-level device changes and maintains synchronized in-memory data structures for O(1) device access by UID or AudioDeviceID.

For information about monitoring device volumes and mute states, see [DeviceVolumeMonitor](#4.2). For information about how devices are routed to applications, see [AudioEngine](#3.1) and [ProcessTapController](#3.2).

**Sources:** [FineTune/Audio/AudioDeviceMonitor.swift:1-143]()

---

## Core Responsibilities

`AudioDeviceMonitor` serves as the primary interface for device discovery and tracking in FineTune. It maintains three synchronized data structures to support different access patterns:

| Property | Type | Purpose | Access Complexity |
|----------|------|---------|-------------------|
| `outputDevices` | `[AudioDevice]` | Sorted list of devices for UI presentation | O(n) iteration |
| `devicesByUID` | `[String: AudioDevice]` | Lookup by Core Audio UID string | O(1) |
| `devicesByID` | `[AudioDeviceID: AudioDevice]` | Lookup by Core Audio numeric ID | O(1) |

The monitor operates on the `@MainActor` and is `@Observable`, enabling SwiftUI views to bind directly to device changes without manual observation setup.

**Sources:** [FineTune/Audio/AudioDeviceMonitor.swift:6-15]()

---

## Class Structure and Properties

```mermaid
classDiagram
    class AudioDeviceMonitor {
        -outputDevices: [AudioDevice]
        -devicesByUID: [String: AudioDevice]
        -devicesByID: [AudioDeviceID: AudioDevice]
        -knownDeviceUIDs: Set~String~
        -deviceListListenerBlock: AudioObjectPropertyListenerBlock?
        -deviceListAddress: AudioObjectPropertyAddress
        -logger: Logger
        +onDeviceDisconnected: ((String, String) -> Void)?
        +start()
        +stop()
        +device(for uid: String) AudioDevice?
        +device(for id: AudioDeviceID) AudioDevice?
        -refresh()
        -handleDeviceListChanged()
    }
    
    class AudioDevice {
        +id: AudioDeviceID
        +uid: String
        +name: String
        +icon: NSImage?
    }
    
    class AudioObjectPropertyListenerBlock {
        <<typealias>>
    }
    
    class DeviceIconCache {
        +shared: DeviceIconCache
        +icon(for uid: String, loader: () -> NSImage?) NSImage?
    }
    
    AudioDeviceMonitor "1" --> "*" AudioDevice : maintains
    AudioDeviceMonitor ..> AudioObjectPropertyListenerBlock : uses
    AudioDeviceMonitor ..> DeviceIconCache : queries
```

**Sources:** [FineTune/Audio/AudioDeviceMonitor.swift:8-27]()

---

## Device Discovery and Filtering

The `refresh()` method performs device enumeration by querying the Core Audio HAL for all device IDs, then applies filtering criteria to determine which devices should be exposed to the application:

### Filtering Pipeline

```mermaid
flowchart TD
    Start["AudioObjectID.readDeviceList()"] --> Loop["For each AudioDeviceID"]
    Loop --> HasOutput{"deviceID.hasOutputStreams()"}
    HasOutput -->|No| Skip1["Skip device"]
    HasOutput -->|Yes| IsAggregate{"deviceID.isAggregateDevice()"}
    IsAggregate -->|Yes| Skip2["Skip device"]
    IsAggregate -->|No| IsVirtual{"deviceID.isVirtualDevice()"}
    IsVirtual -->|Yes| Skip3["Skip device<br/>(Teams Audio, BlackHole)"]
    IsVirtual -->|No| ReadProps["Read UID and name"]
    ReadProps --> IconLookup["DeviceIconCache.shared.icon(for: uid)<br/>with fallback to SF Symbol"]
    IconLookup --> Create["Create AudioDevice instance"]
    Create --> Add["Add to devices array"]
    Add --> Loop
    Skip1 --> Loop
    Skip2 --> Loop
    Skip3 --> Loop
    Loop --> Sort["Sort by name<br/>(case-insensitive)"]
    Sort --> BuildMaps["Build devicesByUID<br/>and devicesByID dictionaries"]
    BuildMaps --> End["Update outputDevices"]
```

**Filtering Logic:**
1. **Output Streams**: Only devices with output capability are included [FineTune/Audio/AudioDeviceMonitor.swift:81]()
2. **Aggregate Devices**: Excluded because they are created by FineTune itself for routing [FineTune/Audio/AudioDeviceMonitor.swift:82]()
3. **Virtual Devices**: Excluded to avoid virtual audio drivers (Microsoft Teams Audio, BlackHole, etc.) [FineTune/Audio/AudioDeviceMonitor.swift:85]()

### Icon Resolution

Device icons are resolved using a two-tier approach:
1. **Core Audio Icon**: Queried via `deviceID.readDeviceIcon()` and cached in `DeviceIconCache` using an LRU eviction policy [FineTune/Audio/AudioDeviceMonitor.swift:93-95]()
2. **SF Symbol Fallback**: If Core Audio provides no icon, a symbol is selected based on device type via `deviceID.suggestedIconSymbol()` [FineTune/Audio/AudioDeviceMonitor.swift:95]()

**Sources:** [FineTune/Audio/AudioDeviceMonitor.swift:75-116]()

---

## Change Detection and Notification

`AudioDeviceMonitor` registers a property listener with Core Audio to receive notifications when the system device list changes. The listener is attached to the global hardware object with selector `kAudioHardwarePropertyDevices`.

### Monitoring Flow

```mermaid
sequenceDiagram
    participant CAL as "Core Audio<br/>Listener"
    participant Block as "deviceListListenerBlock"
    participant Handler as "handleDeviceListChanged()"
    participant Callback as "onDeviceDisconnected"
    
    Note over CAL: Device plugged/unplugged
    CAL->>Block: Property changed notification
    Block->>Handler: Task { @MainActor ... }
    
    Handler->>Handler: Capture previousUIDs
    Handler->>Handler: Capture device names
    Handler->>Handler: Call refresh()
    Handler->>Handler: Compare currentUIDs
    
    alt Device disconnected
        Handler->>Handler: Compute disconnectedUIDs<br/>(previousUIDs - currentUIDs)
        loop For each disconnected UID
            Handler->>Callback: onDeviceDisconnected?(uid, name)
        end
    end
```

The `handleDeviceListChanged()` method performs a delta calculation to identify disconnected devices:

1. **Snapshot Previous State**: Captures `knownDeviceUIDs` and builds a `[uid: name]` map before refresh [FineTune/Audio/AudioDeviceMonitor.swift:119-125]()
2. **Refresh Device List**: Calls `refresh()` to query the current device state [FineTune/Audio/AudioDeviceMonitor.swift:127]()
3. **Compute Delta**: Uses set subtraction `previousUIDs.subtracting(currentUIDs)` to identify removed devices [FineTune/Audio/AudioDeviceMonitor.swift:131]()
4. **Invoke Callback**: Fires `onDeviceDisconnected` for each removed device with its UID and preserved name [FineTune/Audio/AudioDeviceMonitor.swift:132-136]()

**Design Note**: Device names are captured before refresh because `refresh()` removes disconnected devices from `outputDevices`, making their names unavailable for the callback.

**Sources:** [FineTune/Audio/AudioDeviceMonitor.swift:118-137]()

---

## Lookup Methods

Two public lookup methods provide O(1) device access:

```swift
func device(for uid: String) -> AudioDevice?
func device(for id: AudioDeviceID) -> AudioDevice?
```

### Lookup by UID

Used when:
- Loading persisted device routing from `SettingsManager` (which stores UIDs)
- Matching devices in device selection UI
- Handling disconnection callbacks

Example access pattern:
```swift
if let device = audioDeviceMonitor.device(for: savedUID) {
    // Device exists, apply routing
}
```

### Lookup by AudioDeviceID

Used when:
- Interacting with Core Audio APIs that return numeric device IDs
- Reading device properties (volume, mute state)
- Creating aggregate devices for routing

**Performance**: Both lookups are O(1) hash table access, compared to O(n) linear search through `outputDevices` array.

**Sources:** [FineTune/Audio/AudioDeviceMonitor.swift:65-73](), [FineTune/Audio/AudioDeviceMonitor.swift:109-111]()

---

## Integration with AudioEngine

`AudioEngine` owns an `AudioDeviceMonitor` instance and uses it to:

1. **Populate Device Picker UI**: The `outputDevices` array is bound directly in SwiftUI views
2. **Validate Routing**: When loading persisted settings, `AudioEngine` verifies device UIDs still exist
3. **Handle Disconnections**: The `onDeviceDisconnected` callback triggers fallback logic

### Integration Pattern

```mermaid
graph LR
    subgraph "AudioEngine"
        AE["AudioEngine"]
        ADM["audioDeviceMonitor:<br/>AudioDeviceMonitor"]
    end
    
    subgraph "UI Layer"
        MBPV["MenuBarPopupView"]
        DevPicker["Device Picker"]
    end
    
    subgraph "Settings Layer"
        SM["SettingsManager"]
    end
    
    AE --> ADM
    ADM -->|"outputDevices"| DevPicker
    MBPV --> DevPicker
    
    ADM -->|"device(for: uid)"| AE
    SM -->|"stored device UID"| AE
    
    ADM -.->|"onDeviceDisconnected"| AE
    AE -.->|"fallback routing"| AE
```

**Callback Registration**: `AudioEngine` sets `onDeviceDisconnected` during initialization to handle device removal scenarios, such as unplugging headphones while an app is routed to them.

**Sources:** [FineTune/Audio/AudioDeviceMonitor.swift:18]()

---

## Lifecycle Management

### Starting the Monitor

The `start()` method performs the following sequence:

1. **Guard Against Re-entry**: Returns early if `deviceListListenerBlock` is already set [FineTune/Audio/AudioDeviceMonitor.swift:32]()
2. **Initial Refresh**: Populates `outputDevices` with current system state [FineTune/Audio/AudioDeviceMonitor.swift:36]()
3. **Register Listener**: Creates a property listener block and adds it to the global audio object [FineTune/Audio/AudioDeviceMonitor.swift:38-49]()

The listener block captures `self` weakly and dispatches to `@MainActor` to ensure thread-safe state updates:

```swift
deviceListListenerBlock = { [weak self] _, _ in
    Task { @MainActor [weak self] in
        self?.handleDeviceListChanged()
    }
}
```

### Stopping the Monitor

The `stop()` method removes the Core Audio listener:

```swift
if let block = deviceListListenerBlock {
    AudioObjectRemovePropertyListenerBlock(.system, &deviceListAddress, .main, block)
    deviceListListenerBlock = nil
}
```

**Deinit Note**: The `deinit` method contains a comment explaining that `stop()` cannot be called due to `@MainActor` isolation. Core Audio listeners are automatically cleaned up on process exit.

**Sources:** [FineTune/Audio/AudioDeviceMonitor.swift:31-63](), [FineTune/Audio/AudioDeviceMonitor.swift:139-142]()

---

## Thread Safety and Concurrency

### MainActor Isolation

`AudioDeviceMonitor` is annotated with `@MainActor`, ensuring:
- All property access occurs on the main thread
- SwiftUI bindings are safe without manual synchronization
- Core Audio callbacks are dispatched to main thread before accessing state

### Observable Pattern

The `@Observable` macro automatically generates change tracking for properties:
- `outputDevices` changes trigger UI updates in bound views
- No manual `@Published` or `objectWillChange.send()` calls required
- SwiftUI views can observe specific properties without boilerplate

**Sources:** [FineTune/Audio/AudioDeviceMonitor.swift:6-8]()

---

## Core Audio Property Listener Configuration

The property listener is configured to observe the device list at the system level:

```swift
private var deviceListAddress = AudioObjectPropertyAddress(
    mSelector: kAudioHardwarePropertyDevices,
    mScope: kAudioObjectPropertyScopeGlobal,
    mElement: kAudioObjectPropertyElementMain
)
```

| Field | Value | Purpose |
|-------|-------|---------|
| `mSelector` | `kAudioHardwarePropertyDevices` | Monitors device addition/removal |
| `mScope` | `kAudioObjectPropertyScopeGlobal` | System-wide scope (not per-device) |
| `mElement` | `kAudioObjectPropertyElementMain` | Main audio element |

The listener is added to `AudioObjectID.system` (represented as `.system` in Swift) with dispatch queue `.main`, ensuring callbacks execute on the main thread.

**Sources:** [FineTune/Audio/AudioDeviceMonitor.swift:23-27](), [FineTune/Audio/AudioDeviceMonitor.swift:44-49]()

---

## Known Device UID Tracking

The `knownDeviceUIDs` property maintains a `Set<String>` of device UIDs from the previous refresh cycle:

```swift
private var knownDeviceUIDs: Set<String> = []
```

This set enables efficient disconnection detection:
1. Updated during `refresh()` after device enumeration [FineTune/Audio/AudioDeviceMonitor.swift:107]()
2. Compared in `handleDeviceListChanged()` to compute removed devices [FineTune/Audio/AudioDeviceMonitor.swift:119-131]()
3. Set operations provide O(n) delta calculation where n is the number of devices (typically < 10)

**Sources:** [FineTune/Audio/AudioDeviceMonitor.swift:29](), [FineTune/Audio/AudioDeviceMonitor.swift:107](), [FineTune/Audio/AudioDeviceMonitor.swift:119-131]()

---

## Error Handling

`AudioDeviceMonitor` uses structured error handling with OS logging:

### Device List Query Failures

```swift
do {
    let deviceIDs = try AudioObjectID.readDeviceList()
    // ... processing
} catch {
    logger.error("Failed to refresh device list: \(error.localizedDescription)")
}
```

Failures in device enumeration are logged but do not crash the application. The `outputDevices` array remains in its previous state until the next successful refresh.

### Listener Registration Failures

```swift
if status != noErr {
    logger.error("Failed to add device list listener: \(status)")
}
```

If listener registration fails, the monitor continues to function with the initial device list, but will not receive updates for device changes.

### Per-Device Property Failures

```swift
guard let uid = try? deviceID.readDeviceUID(),
      let name = try? deviceID.readDeviceName() else {
    continue
}
```

Devices that fail to provide a UID or name are silently skipped during enumeration. This handles edge cases where device drivers are partially initialized or malfunctioning.

**Sources:** [FineTune/Audio/AudioDeviceMonitor.swift:76-115](), [FineTune/Audio/AudioDeviceMonitor.swift:51-53]()

---

## Summary

`AudioDeviceMonitor` provides a reactive, efficient interface to Core Audio's device management system. Its key design characteristics are:

- **O(1) Lookups**: Dual dictionary structure for efficient device access by UID or ID
- **Delta Detection**: Set-based comparison to identify and report device disconnections
- **MainActor Safety**: All state access confined to main thread for SwiftUI compatibility
- **Filtered Discovery**: Excludes aggregate and virtual devices to present only physical outputs
- **Icon Caching**: LRU cache for device icons to avoid repeated Core Audio queries

The monitor is instantiated and managed by `AudioEngine`, which registers callbacks to handle device disconnections and uses device lookups during routing configuration.

**Sources:** [FineTune/Audio/AudioDeviceMonitor.swift:1-143]()

---

# Page: DeviceVolumeMonitor

# DeviceVolumeMonitor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FineTune/Audio/DeviceVolumeMonitor.swift](FineTune/Audio/DeviceVolumeMonitor.swift)

</details>



## Purpose and Scope

The `DeviceVolumeMonitor` class tracks volume levels, mute states, and default device selection for all available audio output devices on the macOS system. It uses Core Audio Hardware Abstraction Layer (HAL) property listeners to provide reactive updates when device state changes, and offers methods to programmatically control device volume, mute, and default device selection.

This monitor is distinct from `AudioDeviceMonitor` (see [4.1](#4.1)), which handles device discovery and connection/disconnection events. `DeviceVolumeMonitor` depends on `AudioDeviceMonitor` to determine which devices exist, then establishes listeners for their volume and mute properties. For information about how device volumes affect per-application audio processing, see `ProcessTapController` ([3.2](#3.2)).

## Overview

`DeviceVolumeMonitor` is an `@Observable` class that maintains real-time state for:
- Per-device volume levels (scalar 0.0-1.0)
- Per-device mute states (boolean)
- The current system default output device

The class automatically synchronizes its listener set with the device list from `AudioDeviceMonitor`, adding listeners when devices appear and removing them when devices disconnect. It provides callback closures (`onVolumeChanged`, `onMuteChanged`) that `AudioEngine` uses to react to external volume/mute changes (e.g., from System Settings or hardware buttons).

**Sources:** [FineTune/Audio/DeviceVolumeMonitor.swift:1-363]()

## Class Structure and Dependencies

```mermaid
classDiagram
    class DeviceVolumeMonitor {
        +volumes: [AudioDeviceID: Float]
        +muteStates: [AudioDeviceID: Bool]
        +defaultDeviceID: AudioDeviceID
        +defaultDeviceUID: String?
        +onVolumeChanged: ((AudioDeviceID, Float) -> Void)?
        +onMuteChanged: ((AudioDeviceID, Bool) -> Void)?
        -deviceMonitor: AudioDeviceMonitor
        -volumeListeners: [AudioDeviceID: AudioObjectPropertyListenerBlock]
        -muteListeners: [AudioDeviceID: AudioObjectPropertyListenerBlock]
        -defaultDeviceListenerBlock: AudioObjectPropertyListenerBlock?
        -isObservingDeviceList: Bool
        +init(deviceMonitor: AudioDeviceMonitor)
        +start()
        +stop()
        +setVolume(for: AudioDeviceID, to: Float)
        +setMute(for: AudioDeviceID, to: Bool)
        +setDefaultDevice(AudioDeviceID)
        -refreshDefaultDevice()
        -refreshDeviceListeners()
        -addVolumeListener(for: AudioDeviceID)
        -removeVolumeListener(for: AudioDeviceID)
        -addMuteListener(for: AudioDeviceID)
        -removeMuteListener(for: AudioDeviceID)
        -readAllStates()
        -startObservingDeviceList()
    }
    
    class AudioDeviceMonitor {
        +outputDevices: [AudioDevice]
    }
    
    class CoreAudioHAL {
        <<system>>
        +kAudioHardwareServiceDeviceProperty_VirtualMainVolume
        +kAudioDevicePropertyMute
        +kAudioHardwarePropertyDefaultOutputDevice
        +AudioObjectAddPropertyListenerBlock()
        +AudioObjectRemovePropertyListenerBlock()
    }
    
    class AudioEngine {
        +deviceVolumeMonitor: DeviceVolumeMonitor
    }
    
    DeviceVolumeMonitor --> AudioDeviceMonitor : depends on
    DeviceVolumeMonitor --> CoreAudioHAL : uses
    AudioEngine --> DeviceVolumeMonitor : owns
```

**Sources:** [FineTune/Audio/DeviceVolumeMonitor.swift:6-59]()

## State Management

### Tracked State

The monitor maintains three dictionaries and two properties for device state:

| Property | Type | Purpose |
|----------|------|---------|
| `volumes` | `[AudioDeviceID: Float]` | Volume levels for all tracked devices (0.0 = silent, 1.0 = maximum) |
| `muteStates` | `[AudioDeviceID: Bool]` | Mute state for all tracked devices |
| `defaultDeviceID` | `AudioDeviceID` | The current macOS system default output device ID |
| `defaultDeviceUID` | `String?` | Cached UID of the default device to avoid redundant Core Audio queries |

Both `volumes` and `muteStates` are keyed by `AudioDeviceID` (a UInt32 identifier), allowing O(1) lookups. The `@Observable` macro on the class automatically makes these properties observable by SwiftUI views.

**Sources:** [FineTune/Audio/DeviceVolumeMonitor.swift:9-19]()

### Callback Architecture

The monitor provides two callback closures that `AudioEngine` can register to receive notifications:

- `onVolumeChanged: ((AudioDeviceID, Float) -> Void)?` - Invoked when any device's volume changes
- `onMuteChanged: ((AudioDeviceID, Bool) -> Void)?` - Invoked when any device's mute state changes

These callbacks allow `AudioEngine` to propagate device volume changes to active `ProcessTapController` instances for device volume compensation (see [3.2](#3.2)).

**Sources:** [FineTune/Audio/DeviceVolumeMonitor.swift:21-25]()

## Lifecycle Management

### Initialization

The monitor is initialized with a reference to `AudioDeviceMonitor`:

```swift
init(deviceMonitor: AudioDeviceMonitor)
```

This dependency allows the monitor to observe the `outputDevices` array and synchronize its listener set accordingly.

**Sources:** [FineTune/Audio/DeviceVolumeMonitor.swift:57-59]()

### Start Sequence

The `start()` method performs the following operations in order:

```mermaid
flowchart TD
    Start["start()"] --> CheckGuard{"defaultDeviceListenerBlock\n== nil?"}
    CheckGuard -->|No| Return["Return (already started)"]
    CheckGuard -->|Yes| RefreshDefault["refreshDefaultDevice()"]
    RefreshDefault --> RefreshListeners["refreshDeviceListeners()"]
    RefreshListeners --> CreateBlock["Create defaultDeviceListenerBlock"]
    CreateBlock --> AddListener["AudioObjectAddPropertyListenerBlock\n(.system, defaultDeviceAddress)"]
    AddListener --> StartObserving["startObservingDeviceList()"]
```

1. **Guard check**: Ensures the monitor isn't already running
2. **Refresh default device**: Reads the current system default output device ID and UID
3. **Refresh device listeners**: Synchronizes volume/mute listeners with the current device list
4. **Add default device listener**: Registers a Core Audio listener on the system object to detect default device changes
5. **Start device list observation**: Begins the `withObservationTracking` loop to detect when `deviceMonitor.outputDevices` changes

**Sources:** [FineTune/Audio/DeviceVolumeMonitor.swift:61-92]()

### Stop Sequence

The `stop()` method performs cleanup in the following order:

1. Set `isObservingDeviceList = false` to stop the observation loop
2. Remove the default device listener from the system object
3. Remove all volume listeners for tracked devices
4. Remove all mute listeners for tracked devices
5. Clear the `volumes` and `muteStates` dictionaries

**Sources:** [FineTune/Audio/DeviceVolumeMonitor.swift:94-118]()

## Core Audio Listener System

### Property Addresses

The monitor uses three Core Audio property addresses to observe system state:

| Address | Selector | Scope | Element | Purpose |
|---------|----------|-------|---------|---------|
| `defaultDeviceAddress` | `kAudioHardwarePropertyDefaultOutputDevice` | Global | Main | Monitors system default output device changes |
| `volumeAddress` | `kAudioHardwareServiceDeviceProperty_VirtualMainVolume` | Output | Main | Monitors per-device volume changes |
| `muteAddress` | `kAudioDevicePropertyMute` | Output | Main | Monitors per-device mute state changes |

These addresses are stored as instance properties and reused (with `var` mutability) when adding/removing listeners to avoid repeated allocation.

**Sources:** [FineTune/Audio/DeviceVolumeMonitor.swift:39-55]()

### Listener Management

```mermaid
flowchart LR
    subgraph "Volume Listener Management"
        AddVol["addVolumeListener(for: deviceID)"]
        AddVol --> CheckValid1{"deviceID.isValid?"}
        CheckValid1 -->|No| ReturnVol1["Return"]
        CheckValid1 -->|Yes| CheckExists1{"volumeListeners[deviceID]\n== nil?"}
        CheckExists1 -->|No| ReturnVol2["Return (already exists)"]
        CheckExists1 -->|Yes| CreateBlock1["Create listener block:\nTask @MainActor {\nhandleVolumeChanged(deviceID)\n}"]
        CreateBlock1 --> StoreBlock1["volumeListeners[deviceID] = block"]
        StoreBlock1 --> AddToCA1["AudioObjectAddPropertyListenerBlock\n(deviceID, volumeAddress)"]
        AddToCA1 --> CheckStatus1{"status == noErr?"}
        CheckStatus1 -->|No| RemoveBlock1["volumeListeners.removeValue(forKey: deviceID)"]
    end
    
    subgraph "Mute Listener Management"
        AddMute["addMuteListener(for: deviceID)"]
        AddMute --> CheckValid2{"deviceID.isValid?"}
        CheckValid2 -->|No| ReturnMute1["Return"]
        CheckValid2 -->|Yes| CheckExists2{"muteListeners[deviceID]\n== nil?"}
        CheckExists2 -->|No| ReturnMute2["Return (already exists)"]
        CheckExists2 -->|Yes| CreateBlock2["Create listener block:\nTask @MainActor {\nhandleMuteChanged(deviceID)\n}"]
        CreateBlock2 --> StoreBlock2["muteListeners[deviceID] = block"]
        StoreBlock2 --> AddToCA2["AudioObjectAddPropertyListenerBlock\n(deviceID, muteAddress)"]
        AddToCA2 --> CheckStatus2{"status == noErr?"}
        CheckStatus2 -->|No| RemoveBlock2["muteListeners.removeValue(forKey: deviceID)"]
    end
```

The monitor maintains two dictionaries of listener blocks:
- `volumeListeners: [AudioDeviceID: AudioObjectPropertyListenerBlock]`
- `muteListeners: [AudioDeviceID: AudioObjectPropertyListenerBlock]`

Each listener block captures the device ID and dispatches to a handler method on the main actor via `Task { @MainActor in ... }`. This ensures all state mutations occur on the main thread, preserving `@MainActor` isolation.

**Sources:** [FineTune/Audio/DeviceVolumeMonitor.swift:224-306]()

### Event Handling

When Core Audio invokes a listener block (on its own thread), the block creates a `Task` to execute the handler on the main actor:

```mermaid
sequenceDiagram
    participant CA as "Core Audio Thread"
    participant Block as "Listener Block"
    participant MainActor as "@MainActor Handler"
    participant State as "volumes/muteStates"
    participant Callback as "onVolumeChanged/onMuteChanged"
    
    CA->>Block: Property changed notification
    Block->>MainActor: Task { @MainActor in ... }
    MainActor->>State: Read new value from Core Audio
    MainActor->>State: Update dictionary
    MainActor->>Callback: Invoke callback with (deviceID, newValue)
```

The handlers (`handleVolumeChanged`, `handleMuteChanged`) perform the following steps:
1. Validate the device ID
2. Read the new value from Core Audio using extension methods on `AudioDeviceID`
3. Update the local dictionary (`volumes` or `muteStates`)
4. Invoke the registered callback closure if present

**Sources:** [FineTune/Audio/DeviceVolumeMonitor.swift:258-306]()

## Device List Synchronization

### Observation Pattern

The monitor uses Swift's `withObservationTracking` to detect when `deviceMonitor.outputDevices` changes and automatically synchronize its listener set:

```mermaid
flowchart TD
    Start["startObservingDeviceList()"] --> SetFlag["isObservingDeviceList = true"]
    SetFlag --> DefineObserve["Define recursive observe() function"]
    DefineObserve --> CallObserve["Call observe()"]
    
    subgraph "Recursive Observation Loop"
        CheckFlag{"isObservingDeviceList?"}
        CheckFlag -->|No| StopLoop["Return (loop stopped)"]
        CheckFlag -->|Yes| WithTracking["withObservationTracking {\nread deviceMonitor.outputDevices\n}"]
        WithTracking --> OnChange["onChange: { Task @MainActor in ... }"]
        OnChange --> CheckFlag2{"isObservingDeviceList?"}
        CheckFlag2 -->|No| StopLoop2["Return"]
        CheckFlag2 -->|Yes| RefreshListeners["refreshDeviceListeners()"]
        RefreshListeners --> Recurse["observe() (recurse)"]
        Recurse --> CheckFlag
    end
```

This pattern creates a loop that:
1. Reads `deviceMonitor.outputDevices` inside `withObservationTracking`
2. Registers an `onChange` closure that fires when the array changes
3. The closure calls `refreshDeviceListeners()` to synchronize listeners
4. The closure recursively calls `observe()` to re-establish tracking

The loop terminates when `isObservingDeviceList` is set to `false` (in the `stop()` method).

**Sources:** [FineTune/Audio/DeviceVolumeMonitor.swift:338-357]()

### Listener Synchronization

The `refreshDeviceListeners()` method performs set-based synchronization:

```mermaid
flowchart TD
    Start["refreshDeviceListeners()"] --> GetCurrent["currentDeviceIDs = Set(deviceMonitor.outputDevices.map(.id))"]
    GetCurrent --> GetTrackedVol["trackedVolumeIDs = Set(volumeListeners.keys)"]
    GetTrackedVol --> GetTrackedMute["trackedMuteIDs = Set(muteListeners.keys)"]
    
    GetTrackedMute --> CalcNew["newDeviceIDs = currentDeviceIDs - trackedVolumeIDs"]
    CalcNew --> AddNew["For each newDeviceID:\naddVolumeListener()\naddMuteListener()"]
    
    AddNew --> CalcStaleVol["staleVolumeIDs = trackedVolumeIDs - currentDeviceIDs"]
    CalcStaleVol --> RemoveStaleVol["For each staleVolumeID:\nremoveVolumeListener()\nvolumes.removeValue()"]
    
    RemoveStaleVol --> CalcStaleMute["staleMuteIDs = trackedMuteIDs - currentDeviceIDs"]
    CalcStaleMute --> RemoveStaleMute["For each staleMuteID:\nremoveMuteListener()\nmuteStates.removeValue()"]
    
    RemoveStaleMute --> ReadAll["readAllStates()"]
```

This approach ensures:
- **New devices**: Get volume and mute listeners added
- **Disconnected devices**: Have their listeners removed and state entries deleted
- **All current devices**: Have their volume/mute state read and cached

**Sources:** [FineTune/Audio/DeviceVolumeMonitor.swift:194-222]()

## Special Bluetooth Device Handling

### The Problem

Bluetooth audio devices present a unique challenge: when they first connect to the system, the Core Audio HAL reports a default volume of 1.0 for approximately 50-200ms while the Bluetooth firmware handshake completes. This causes the application to display and cache incorrect volume information.

### The Solution

The `readAllStates()` method implements special handling for Bluetooth devices:

```mermaid
sequenceDiagram
    participant Method as "readAllStates()"
    participant Device as "device.id"
    participant Transport as "readTransportType()"
    participant State as "volumes dictionary"
    
    loop For each device
        Method->>Device: readOutputVolumeScalar()
        Device-->>Method: volume (may be 1.0 for BT)
        Method->>State: volumes[device.id] = volume
        
        Method->>Transport: readTransportType()
        Transport-->>Method: .bluetooth or .bluetoothLE
        
        alt Is Bluetooth Device
            Method->>Method: Task { @MainActor in\nTask.sleep(200ms)\n}
            Note over Method: Wait for BT handshake
            Method->>Device: readOutputVolumeScalar() (re-read)
            Device-->>Method: confirmedVolume (actual value)
            Method->>State: volumes[device.id] = confirmedVolume
        end
    end
```

The implementation:
1. Immediately reads and caches the volume for all devices
2. Checks if the device uses `.bluetooth` or `.bluetoothLE` transport
3. For Bluetooth devices, schedules a `Task` with a 200ms delay
4. After the delay, re-reads the volume and updates the cached value
5. Also re-reads the mute state for consistency

This ensures the UI displays accurate Bluetooth device volumes once the firmware handshake completes, without blocking the initial device list display.

**Sources:** [FineTune/Audio/DeviceVolumeMonitor.swift:308-336]()

## Public API

### Volume Control

```swift
func setVolume(for deviceID: AudioDeviceID, to volume: Float)
```

Sets the output volume for a specific device. The method:
1. Validates the device ID
2. Calls `deviceID.setOutputVolumeScalar(volume)` (an extension method)
3. Updates the local `volumes` dictionary on success
4. Logs a warning on failure

The Core Audio listener will also fire and trigger `handleVolumeChanged`, but updating the local state immediately prevents UI lag.

**Sources:** [FineTune/Audio/DeviceVolumeMonitor.swift:120-133]()

### Mute Control

```swift
func setMute(for deviceID: AudioDeviceID, to muted: Bool)
```

Sets the mute state for a specific device. The method:
1. Validates the device ID
2. Calls `deviceID.setMuteState(muted)` (an extension method)
3. Updates the local `muteStates` dictionary on success
4. Logs a warning on failure

**Sources:** [FineTune/Audio/DeviceVolumeMonitor.swift:150-163]()

### Default Device Selection

```swift
func setDefaultDevice(_ deviceID: AudioDeviceID)
```

Sets the macOS system default output device. This method:
1. Validates the device ID
2. Calls the static method `AudioDeviceID.setDefaultOutputDevice(deviceID)`
3. Logs success or error messages

The Core Audio listener on `kAudioHardwarePropertyDefaultOutputDevice` will fire automatically, triggering `handleDefaultDeviceChanged`, which updates `defaultDeviceID` and `defaultDeviceUID`.

**Sources:** [FineTune/Audio/DeviceVolumeMonitor.swift:135-148]()

## Integration with AudioEngine

`AudioEngine` owns the `DeviceVolumeMonitor` instance and registers callbacks during initialization:

```mermaid
flowchart LR
    subgraph "AudioEngine Initialization"
        CreateMonitor["Create DeviceVolumeMonitor\n(pass deviceMonitor)"]
        CreateMonitor --> RegisterCallbacks["Register callbacks:\nonVolumeChanged\nonMuteChanged"]
        RegisterCallbacks --> StartMonitor["deviceVolumeMonitor.start()"]
    end
    
    subgraph "Runtime Callbacks"
        VolumeChanged["onVolumeChanged(deviceID, volume)"]
        VolumeChanged --> FindTaps["For each tap in taps.values"]
        FindTaps --> CheckDevice{"tap.currentDeviceUID\n== deviceID.uid?"}
        CheckDevice -->|Yes| NotifyTap["tap.handleDeviceVolumeChanged(volume)"]
    end
```

The callbacks allow `AudioEngine` to propagate device volume changes to active `ProcessTapController` instances, ensuring device volume compensation is applied correctly in the audio processing pipeline (see [3.2](#3.2)).

The UI layer (see [5.1](#5.1)) also binds directly to `deviceVolumeMonitor.volumes` and `deviceVolumeMonitor.muteStates` to display device state in `DeviceVolumeRowView` components.

**Sources:** [FineTune/Audio/DeviceVolumeMonitor.swift:1-363]()

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FineTune/Views/Components/EQPresetPicker.swift](FineTune/Views/Components/EQPresetPicker.swift)
- [FineTune/Views/EQPanelView.swift](FineTune/Views/EQPanelView.swift)
- [FineTune/Views/EQSliderView.swift](FineTune/Views/EQSliderView.swift)
- [FineTune/Views/MenuBarPopupView.swift](FineTune/Views/MenuBarPopupView.swift)
- [FineTune/Views/Rows/AppRow.swift](FineTune/Views/Rows/AppRow.swift)

</details>



## Purpose and Scope

This document describes FineTune's user interface layer, which is built entirely in SwiftUI. It covers the overall UI architecture, component hierarchy, data binding patterns, and the strategies used to achieve responsive interaction with real-time audio state. For detailed information about specific UI components, see:

- [Menu Bar Interface](#5.1) - `MenuBarPopupView` and scroll optimization
- [Volume Controls](#5.2) - Volume sliders with logarithmic mapping
- [App Row Components](#5.3) - Per-application control rows
- [EQ Interface](#5.4) - Equalizer panel and controls
- [Utility Components](#5.5) - Reusable UI elements

For information about the underlying audio processing and state management, see [Core Components](#3) and [State Management](#2.3).

## UI Architecture Overview

The FineTune UI consists of a single menu bar popup window containing two primary sections: output devices and active audio applications. The architecture follows SwiftUI's declarative pattern with reactive data binding to `AudioEngine` and `DeviceVolumeMonitor`.

```mermaid
graph TB
    subgraph "Application Entry"
        App["FineTuneApp<br/>@main entry point"]
    end
    
    subgraph "Primary UI Container"
        MBPV["MenuBarPopupView<br/>Main popup interface"]
    end
    
    subgraph "Device Section"
        DevSection["devicesSection<br/>Output devices list"]
        DevRow["DeviceRow<br/>Per-device controls"]
    end
    
    subgraph "Apps Section"
        AppsSection["appsSection<br/>Active apps list"]
        AppRowPoll["AppRowWithLevelPolling<br/>Polling wrapper"]
        AppRow["AppRow<br/>Per-app controls"]
    end
    
    subgraph "Expandable EQ"
        ExpandRow["ExpandableGlassRow<br/>Animated container"]
        EQPanel["EQPanelView<br/>EQ controls"]
        EQSlider["EQSliderView x10<br/>Frequency bands"]
        EQPicker["EQPresetPicker<br/>Preset selection"]
    end
    
    subgraph "Reusable Components"
        LiquidSlider["LiquidGlassSlider<br/>Volume control"]
        VUMeter["VUMeter<br/>Level display"]
        DevPicker["DevicePicker<br/>Output selection"]
        MuteBtn["MuteButton<br/>Mute toggle"]
    end
    
    App --> MBPV
    
    MBPV --> DevSection
    MBPV --> AppsSection
    
    DevSection --> DevRow
    
    AppsSection --> AppRowPoll
    AppRowPoll --> AppRow
    
    AppRow --> ExpandRow
    ExpandRow --> EQPanel
    EQPanel --> EQSlider
    EQPanel --> EQPicker
    
    DevRow --> LiquidSlider
    DevRow --> MuteBtn
    AppRow --> LiquidSlider
    AppRow --> VUMeter
    AppRow --> DevPicker
    AppRow --> MuteBtn
```

**Sources:** [FineTune/Views/MenuBarPopupView.swift:1-304](), [FineTune/Views/Rows/AppRow.swift:1-386]()

## Data Binding Architecture

FineTune's UI uses SwiftUI's `@Observable` and `@Bindable` macros to establish reactive bindings between the UI layer and the audio engine. State changes in `AudioEngine` or `DeviceVolumeMonitor` automatically trigger UI updates without manual notification wiring.

```mermaid
graph LR
    subgraph "UI Layer"
        MBPV["MenuBarPopupView"]
        AppRow["AppRow"]
        DevRow["DeviceRow"]
    end
    
    subgraph "State Sources"
        Engine["AudioEngine<br/>@Observable @MainActor"]
        DVM["DeviceVolumeMonitor<br/>@Observable @MainActor"]
    end
    
    subgraph "Observed Properties"
        Apps["apps: [AudioApp]"]
        Devices["outputDevices: [AudioDevice]"]
        Volumes["volumes: [AudioDeviceID: Float]"]
        Mutes["muteStates: [AudioDeviceID: Bool]"]
        DefaultDev["defaultDeviceID: AudioDeviceID?"]
    end
    
    subgraph "Actions"
        SetVol["setVolume(for:to:)"]
        SetMute["setMute(for:to:)"]
        SetDev["setDevice(for:deviceUID:)"]
        SetEQ["setEQSettings(_:for:)"]
        GetLevel["getAudioLevel(for:)"]
    end
    
    MBPV -->|"@Bindable var"| Engine
    MBPV -->|"@Bindable var"| DVM
    
    Engine --> Apps
    Engine --> Devices
    DVM --> Volumes
    DVM --> Mutes
    DVM --> DefaultDev
    
    MBPV -->|reads| Apps
    MBPV -->|reads| Devices
    DevRow -->|reads| Volumes
    DevRow -->|reads| Mutes
    
    AppRow -->|calls| SetVol
    AppRow -->|calls| SetMute
    AppRow -->|calls| SetDev
    AppRow -->|calls| SetEQ
    AppRow -->|polls| GetLevel
    
    DevRow -->|calls| SetVol
    DevRow -->|calls| SetMute
```

**Sources:** [FineTune/Views/MenuBarPopupView.swift:4-7](), [FineTune/Views/Rows/AppRow.swift:8-21]()

## Key UI Components

| Component | File Path | Purpose | Key Properties |
|-----------|-----------|---------|----------------|
| `MenuBarPopupView` | [MenuBarPopupView.swift:4-250]() | Main popup container | `audioEngine`, `deviceVolumeMonitor`, `expandedEQAppID` |
| `AppRow` | [AppRow.swift:7-215]() | Per-app control row | `volume`, `audioLevel`, `eqSettings`, `isEQExpanded` |
| `AppRowWithLevelPolling` | [AppRow.swift:220-325]() | Polling wrapper for `AppRow` | `getAudioLevel`, `isPopupVisible`, `levelTimer` |
| `DeviceRow` | Referenced | Per-device control row | `device`, `isDefault`, `volume`, `isMuted` |
| `EQPanelView` | [EQPanelView.swift:4-79]() | Equalizer panel with sliders | `settings`, `onPresetSelected`, `onSettingsChanged` |
| `EQSliderView` | [EQSliderView.swift:4-129]() | Single EQ band slider | `frequency`, `gain`, `isDragging`, `localGain` |
| `EQPresetPicker` | [EQPresetPicker.swift:4-32]() | Preset dropdown menu | `selectedPreset`, `onPresetSelected` |
| `LiquidGlassSlider` | Referenced | Volume slider with unity marker | `value`, `showUnityMarker`, `onEditingChanged` |
| `VUMeter` | Referenced | Peak level display with hold/decay | `level`, `isMuted`, `peakHold` |
| `DevicePicker` | Referenced | Output device selection menu | `devices`, `selectedDeviceUID`, `onDeviceSelected` |

**Sources:** [FineTune/Views/MenuBarPopupView.swift:4-250](), [FineTune/Views/Rows/AppRow.swift:7-325](), [FineTune/Views/EQPanelView.swift:4-79](), [FineTune/Views/EQSliderView.swift:4-129](), [FineTune/Views/Components/EQPresetPicker.swift:4-32]()

## State Management Patterns

### Local vs External State

FineTune UI components maintain both local state (for immediate visual feedback) and external state (synchronized with `AudioEngine`). This dual-state pattern ensures responsive interaction without lag.

| State Type | Purpose | Example Components |
|------------|---------|-------------------|
| **Local State** | Immediate visual feedback during drag | `AppRow.sliderValue`, `EQSliderView.localGain` |
| **External State** | Source of truth from audio engine | `AudioEngine.getVolume(for:)`, `AudioEngine.getEQSettings(for:)` |
| **Editing Flag** | Prevents conflict during user interaction | `AppRow.isEditing`, `EQSliderView.isDragging` |
| **Polling State** | Real-time VU meter updates | `AppRowWithLevelPolling.displayLevel`, `levelTimer` |

**Sources:** [FineTune/Views/Rows/AppRow.swift:23-24](), [FineTune/Views/Rows/AppRow.swift:205-209](), [FineTune/Views/EQSliderView.swift:9-11]()

### Slider State Synchronization

Volume sliders use logarithmic mapping and prevent feedback loops during user interaction:

```mermaid
sequenceDiagram
    participant User
    participant Slider["LiquidGlassSlider<br/>UI Component"]
    participant AppRow["AppRow<br/>State Manager"]
    participant Engine["AudioEngine<br/>Audio State"]
    
    User->>Slider: Drag slider
    Slider->>AppRow: onChange(sliderValue)
    AppRow->>AppRow: Set isEditing = true
    AppRow->>AppRow: Convert slider → gain<br/>VolumeMapping.sliderToGain
    AppRow->>Engine: onVolumeChange(gain)
    Engine->>Engine: Update internal state
    Engine->>Engine: Apply to ProcessTapController
    
    Note over AppRow: External onChange blocked<br/>while isEditing == true
    
    User->>Slider: Release slider
    Slider->>AppRow: onEditingChanged(false)
    AppRow->>AppRow: Set isEditing = false
    
    Engine->>AppRow: volume property updates
    AppRow->>AppRow: Check !isEditing
    AppRow->>Slider: Sync sliderValue
```

**Sources:** [FineTune/Views/Rows/AppRow.swift:130-143](), [FineTune/Views/Rows/AppRow.swift:205-209]()

### VU Meter Polling Strategy

`AppRowWithLevelPolling` wraps `AppRow` with timer-based polling to update VU meters without overwhelming the main thread. Polling is paused when the popup is hidden.

```mermaid
stateDiagram-v2
    [*] --> Hidden: onDisappear
    Hidden --> Polling: onAppear OR isPopupVisible=true
    Polling --> Hidden: isPopupVisible=false
    Polling --> Polling: Timer fires every 50ms
    
    state Polling {
        [*] --> ScheduleTimer
        ScheduleTimer --> FetchLevel: Timer callback
        FetchLevel --> UpdateDisplay: displayLevel = getAudioLevel()
        UpdateDisplay --> ScheduleTimer
    }
    
    state Hidden {
        [*] --> InvalidateTimer
        InvalidateTimer --> ResetDisplay: displayLevel = 0
    }
```

**Sources:** [FineTune/Views/Rows/AppRow.swift:220-325](), [FineTune/Views/Rows/AppRow.swift:291-306](), [FineTune/Views/Rows/AppRow.swift:309-324]()

## Scroll and Layout Optimization

`MenuBarPopupView` implements conditional scrolling based on content count to avoid unnecessary scroll views for small lists. This improves performance and provides a cleaner UI when few items are present.

| Section | Scroll Threshold | Max Scroll Height | Implementation |
|---------|------------------|-------------------|----------------|
| Output Devices | 4 devices | 160pt | [MenuBarPopupView.swift:22-25]() |
| Apps | 5 apps | 220pt | [MenuBarPopupView.swift:26-29]() |

```mermaid
graph TB
    MBPV["MenuBarPopupView"]
    
    CheckDevCount{"Device count > 4?"}
    CheckAppCount{"App count > 5?"}
    
    DevScroll["ScrollView<br/>height: 160pt"]
    DevNoScroll["VStack<br/>natural height"]
    
    AppScroll["ScrollView<br/>height: 220pt"]
    AppNoScroll["VStack<br/>natural height"]
    
    MBPV --> CheckDevCount
    CheckDevCount -->|Yes| DevScroll
    CheckDevCount -->|No| DevNoScroll
    
    MBPV --> CheckAppCount
    CheckAppCount -->|Yes| AppScroll
    CheckAppCount -->|No| AppNoScroll
```

**Sources:** [FineTune/Views/MenuBarPopupView.swift:20-29](), [FineTune/Views/MenuBarPopupView.swift:84-98](), [FineTune/Views/MenuBarPopupView.swift:140-157]()

## EQ Panel Expansion Animation

Only one EQ panel can be expanded at a time. `MenuBarPopupView` maintains `expandedEQAppID` and coordinates the spring animation with scroll-to-view behavior.

### Expansion State Flow

```mermaid
graph TB
    User["User clicks EQ button"]
    
    CheckAnim{"isEQAnimating?"}
    CheckExpanded{"expandedEQAppID<br/>== app.id?"}
    
    SetAnimating["isEQAnimating = true"]
    Collapse["expandedEQAppID = nil"]
    Expand["expandedEQAppID = app.id"]
    ScrollTo["scrollProxy.scrollTo(app.id)"]
    Animate["withAnimation(.spring)"]
    Wait["DispatchQueue.main.asyncAfter<br/>+0.4s"]
    ClearAnimating["isEQAnimating = false"]
    
    User --> CheckAnim
    CheckAnim -->|true| End["Ignore click"]
    CheckAnim -->|false| SetAnimating
    SetAnimating --> CheckExpanded
    CheckExpanded -->|true| Collapse
    CheckExpanded -->|false| Expand
    Expand --> ScrollTo
    Collapse --> Animate
    ScrollTo --> Animate
    Animate --> Wait
    Wait --> ClearAnimating
    ClearAnimating --> End
```

**Sources:** [FineTune/Views/MenuBarPopupView.swift:11-15](), [FineTune/Views/MenuBarPopupView.swift:188-210]()

### Debouncing Strategy

The `isEQAnimating` flag prevents rapid clicks during the 400ms spring animation. This ensures the animation completes before accepting another toggle action.

**Sources:** [FineTune/Views/MenuBarPopupView.swift:14-15](), [FineTune/Views/MenuBarPopupView.swift:189-209]()

## Volume Mapping and Display

Volume controls use logarithmic mapping to match human perception of loudness. The slider position (0-1) maps to gain values (0-2), which are displayed as percentages (0-200%).

| Slider Position | Linear Gain | Display Percentage | Notes |
|----------------|-------------|-------------------|-------|
| 0.0 | 0.0 | 0% | Silent |
| 0.5 | 1.0 | 100% | Unity gain (no amplification) |
| 1.0 | 2.0 | 200% | Maximum amplification |

The unity marker at 50% slider position provides visual feedback for the "no change" point, which is important for avoiding unintentional amplification or attenuation.

**Sources:** [FineTune/Views/Rows/AppRow.swift:9](), [FineTune/Views/Rows/AppRow.swift:76-77](), [FineTune/Views/Rows/AppRow.swift:136-138](), [FineTune/Views/Rows/AppRow.swift:145-147]()

## Mute State Logic

The UI displays muted state when either:
1. The app is explicitly muted via `AudioEngine.setMute(for:to:)`, OR
2. The volume slider is at 0

This dual-condition approach provides intuitive feedback: dragging the slider to 0 visually mutes the app, and unmuting from 0 restores a default volume of 50%.

**Sources:** [FineTune/Views/Rows/AppRow.swift:13](), [FineTune/Views/Rows/AppRow.swift:30](), [FineTune/Views/Rows/AppRow.swift:113-124]()

## EQ Slider Interaction

`EQSliderView` implements a custom vertical slider for precise frequency band control. The slider uses local state for smooth visual updates during drag and syncs to the binding on release.

### EQ Slider Layout

```mermaid
graph TB
    Container["GeometryReader<br/>Full slider area"]
    
    subgraph Visual["Visual Overlays"]
        LeftTicks["Tick marks (left)<br/>5 marks, 3pt wide"]
        RightTicks["Tick marks (right)<br/>5 marks, 3pt wide"]
        Track["Track<br/>RoundedRectangle"]
        CenterLine["0 dB marker<br/>Unity line"]
        Thumb["Circular thumb<br/>with center dot"]
        Label["dB value<br/>(during drag)"]
    end
    
    DragGesture["DragGesture<br/>Full-area hit test"]
    
    Container --> DragGesture
    Container --> Visual
    
    DragGesture -->|onChanged| UpdateLocal["Update localGain"]
    DragGesture -->|onChanged| UpdateBinding["Update gain binding"]
    DragGesture -->|onEnded| ClearDrag["isDragging = false"]
```

**Sources:** [FineTune/Views/EQSliderView.swift:4-129](), [FineTune/Views/EQSliderView.swift:26-111]()

### EQ State Synchronization

The EQ panel maintains local state to avoid lag during rapid slider adjustments:

1. `EQPanelView` binds to `localEQSettings` in `AppRow` [AppRow.swift:27]()
2. Slider changes update `localEQSettings` immediately [EQPanelView.swift:57-62]()
3. `onSettingsChanged` callback triggers `AudioEngine.setEQSettings` [AppRow.swift:199-201]()
4. External changes sync back via `onChange(of: eqSettings)` [AppRow.swift:210-213]()

**Sources:** [FineTune/Views/Rows/AppRow.swift:27](), [FineTune/Views/EQPanelView.swift:4-79](), [FineTune/Views/Rows/AppRow.swift:210-213]()

## Preset Selection Flow

`EQPresetPicker` uses a grouped dropdown menu to organize 20 presets into 5 categories. When a preset is selected, it generates `EQSettings` with predefined band gains.

```mermaid
sequenceDiagram
    participant User
    participant Picker["EQPresetPicker"]
    participant Dropdown["GroupedDropdownMenu"]
    participant Panel["EQPanelView"]
    participant AppRow["AppRow"]
    participant Engine["AudioEngine"]
    
    User->>Picker: Click preset dropdown
    Picker->>Dropdown: Show categorized presets
    User->>Dropdown: Select preset
    Dropdown->>Picker: onSelect(preset)
    Picker->>Panel: onPresetSelected(preset)
    Panel->>Panel: localEQSettings = preset.settings
    Panel->>AppRow: onEQChange(preset.settings)
    AppRow->>Engine: setEQSettings(settings, for: app)
    Engine->>Engine: Persist via SettingsManager
    Engine->>Engine: Apply to ProcessTapController
```

**Sources:** [FineTune/Views/Components/EQPresetPicker.swift:4-32](), [FineTune/Views/EQPanelView.swift:44-48](), [FineTune/Views/Rows/AppRow.swift:193-202]()

## Device Sorting and Default Display

`MenuBarPopupView` memoizes the sorted device list to avoid re-sorting on every render. The default device is always sorted to the top, followed by other devices in alphabetical order.

**Sorting Logic:**
1. If device is default device, sort first
2. Otherwise, sort by localized case-insensitive name comparison

The sorted list is recomputed only when:
- `audioEngine.outputDevices` changes [MenuBarPopupView.swift:68-70]()
- `deviceVolumeMonitor.defaultDeviceID` changes [MenuBarPopupView.swift:71-73]()

**Sources:** [FineTune/Views/MenuBarPopupView.swift:8-9](), [FineTune/Views/MenuBarPopupView.swift:221-230](), [FineTune/Views/MenuBarPopupView.swift:65-73]()

## App Activation Integration

`AppRow` includes a clickable icon that activates the corresponding application. This uses a two-step approach:

1. **NSRunningApplication activation** - Reliable for bringing apps to foreground
2. **AppleScript reopen** - Restores minimized windows

```mermaid
graph LR
    Click["User clicks app icon"]
    FindApp["Find NSRunningApplication<br/>by pid"]
    Activate["runningApp.activate()"]
    Script["NSAppleScript<br/>reopen + activate"]
    
    Click --> FindApp
    FindApp --> Activate
    Activate --> Script
```

**Sources:** [FineTune/Views/MenuBarPopupView.swift:233-249](), [FineTune/Views/Rows/AppRow.swift:86-102]()

## Popup Visibility Tracking

The popup tracks window focus state to pause VU meter polling when hidden. This reduces CPU usage when the menu bar interface is not visible.

**Window Notifications:**
- `NSWindow.didBecomeKeyNotification` → Set `isPopupVisible = true` [MenuBarPopupView.swift:74-76]()
- `NSWindow.didResignKeyNotification` → Set `isPopupVisible = false` [MenuBarPopupView.swift:77-79]()

This state is passed to `AppRowWithLevelPolling` to control timer lifecycle [AppRow.swift:299-306]().

**Sources:** [FineTune/Views/MenuBarPopupView.swift:17-18](), [FineTune/Views/MenuBarPopupView.swift:74-79](), [FineTune/Views/Rows/AppRow.swift:227](), [FineTune/Views/Rows/AppRow.swift:299-306]()

---

# Page: Menu Bar Interface

# Menu Bar Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FineTune/Views/MenuBarPopupView.swift](FineTune/Views/MenuBarPopupView.swift)

</details>



## Purpose and Scope

The **Menu Bar Interface** is the primary user-facing component of FineTune, implemented as `MenuBarPopupView`. This document covers the top-level UI structure, data binding patterns with `AudioEngine` and `DeviceVolumeMonitor`, scroll optimization strategies for large device/app lists, VU meter polling coordination, and EQ panel expansion management.

For details on individual volume control components, see [Volume Controls](#5.2). For in-depth coverage of per-application controls including VU meters and device selection, see [App Row Components](#5.3). For EQ-specific UI implementation, see [EQ Interface](#5.4).

---

## Component Overview

`MenuBarPopupView` serves as the root container for the menu bar popup, orchestrating three main sections:

1. **Output Devices Section** - Lists all available audio output devices with volume/mute controls
2. **Apps Section** - Displays active audio-producing applications with per-app controls
3. **Quit Button** - Application termination control

The view binds to two primary data sources and implements performance optimizations for smooth UI rendering.

**Sources:** [FineTune/Views/MenuBarPopupView.swift:4-80]()

---

## Data Binding Architecture

### Primary Bindings

The view uses SwiftUI's `@Bindable` property wrapper to establish two-way data flow with observable components:

```mermaid
graph LR
    MBPV["MenuBarPopupView"]
    AE["AudioEngine<br/>@Observable @MainActor"]
    DVM["DeviceVolumeMonitor<br/>@Observable @MainActor"]
    
    MBPV -->|"@Bindable var audioEngine"| AE
    MBPV -->|"@Bindable var deviceVolumeMonitor"| DVM
    
    AE -->|"apps: [AudioApp]"| MBPV
    AE -->|"outputDevices: [AudioDevice]"| MBPV
    AE -->|"getVolume/setVolume"| MBPV
    AE -->|"getMute/setMute"| MBPV
    AE -->|"getEQSettings/setEQSettings"| MBPV
    
    DVM -->|"defaultDeviceID: String?"| MBPV
    DVM -->|"volumes: [String: Float]"| MBPV
    DVM -->|"muteStates: [String: Bool]"| MBPV
    DVM -->|"setVolume/setMute/setDefaultDevice"| MBPV
```

**Sources:** [FineTune/Views/MenuBarPopupView.swift:5-6]()

### Binding Table

| Property | Type | Source | Purpose |
|----------|------|--------|---------|
| `audioEngine` | `AudioEngine` | `@Bindable` | Central orchestrator for per-app audio control |
| `deviceVolumeMonitor` | `DeviceVolumeMonitor` | `@Bindable` | Device-level volume/mute state and default device tracking |

**Sources:** [FineTune/Views/MenuBarPopupView.swift:5-6]()

---

## State Management

### Local State Variables

The view maintains several `@State` properties for UI coordination:

| State Variable | Type | Purpose |
|----------------|------|---------|
| `sortedDevices` | `[AudioDevice]` | Memoized device list (default first, then alphabetical) |
| `expandedEQAppID` | `pid_t?` | Tracks which app's EQ panel is expanded (exclusive) |
| `isEQAnimating` | `Bool` | Debounces EQ toggle during spring animation |
| `isPopupVisible` | `Bool` | Pauses VU meter polling when popup hidden |

**Sources:** [FineTune/Views/MenuBarPopupView.swift:9-18]()

### State Update Flow

```mermaid
sequenceDiagram
    participant User
    participant MBPV as "MenuBarPopupView"
    participant AE as "AudioEngine"
    participant DVM as "DeviceVolumeMonitor"
    
    User->>MBPV: "Change app volume"
    MBPV->>AE: "setVolume(for: app, to: volume)"
    AE->>AE: "Update taps dictionary"
    AE->>AE: "@Observable triggers republish"
    AE-->>MBPV: "View auto-updates via @Bindable"
    
    User->>MBPV: "Change device volume"
    MBPV->>DVM: "setVolume(for: deviceID, to: volume)"
    DVM->>DVM: "Write to Core Audio HAL"
    DVM->>DVM: "@Observable triggers republish"
    DVM-->>MBPV: "View auto-updates via @Bindable"
```

**Sources:** [FineTune/Views/MenuBarPopupView.swift:171-178](), [FineTune/Views/MenuBarPopupView.swift:111-117]()

---

## Scroll Optimization

### Threshold-Based Scrolling

To maintain performance and visual cleanliness, scrolling is enabled conditionally based on item count:

| Section | Threshold | Max Height | Behavior |
|---------|-----------|------------|----------|
| Devices | 4 devices | 160pt | Scrolls when > 4 devices present |
| Apps | 5 apps | 220pt | Scrolls when > 5 apps present |

**Sources:** [FineTune/Views/MenuBarPopupView.swift:20-29]()

### Implementation Pattern

```mermaid
graph TD
    Check["Count > threshold?"]
    Scroll["ScrollView with<br/>fixed height"]
    NoScroll["VStack without<br/>ScrollView"]
    
    Check -->|"Yes"| Scroll
    Check -->|"No"| NoScroll
    
    Scroll --> Content["VStack with<br/>ForEach content"]
    NoScroll --> Content
```

The devices section implements this pattern at [FineTune/Views/MenuBarPopupView.swift:89-98]():

- If `sortedDevices.count > deviceScrollThreshold` → wrap in `ScrollView` with `frame(height: deviceScrollHeight)`
- Otherwise → render `devicesContent` directly

The apps section uses identical logic at [FineTune/Views/MenuBarPopupView.swift:147-156]() with different thresholds.

**Sources:** [FineTune/Views/MenuBarPopupView.swift:89-98](), [FineTune/Views/MenuBarPopupView.swift:147-156]()

---

## Device Sorting Logic

### Sort Priority

Devices are sorted with the following priority:

1. **Default device** - Always first
2. **Remaining devices** - Alphabetically by name (case-insensitive)

### Implementation

The `updateSortedDevices()` method implements this logic:

```mermaid
graph LR
    Trigger["Device list changes<br/>OR<br/>Default device changes"]
    Update["updateSortedDevices()"]
    Sort["sortedDevices.sorted"]
    
    Trigger --> Update
    Update --> Sort
    
    Sort --> Check{"device.id == defaultID?"}
    Check -->|"lhs = default"| First["return true"]
    Check -->|"rhs = default"| Last["return false"]
    Check -->|"neither"| Alpha["localizedCaseInsensitiveCompare"]
```

The view registers change handlers at [FineTune/Views/MenuBarPopupView.swift:68-73]():

- `.onChange(of: audioEngine.outputDevices)` → recompute when device list changes
- `.onChange(of: deviceVolumeMonitor.defaultDeviceID)` → recompute when default changes

**Sources:** [FineTune/Views/MenuBarPopupView.swift:222-230](), [FineTune/Views/MenuBarPopupView.swift:68-73]()

---

## VU Meter Polling Optimization

### Visibility-Based Polling

To reduce CPU usage when the popup is hidden, VU meter polling is paused using the `isPopupVisible` state:

```mermaid
graph TB
    Window["NSWindow notifications"]
    Appear["didBecomeKeyNotification"]
    Disappear["didResignKeyNotification"]
    State["isPopupVisible @State"]
    AppRow["AppRowWithLevelPolling"]
    Polling["VU meter timer active"]
    
    Window --> Appear
    Window --> Disappear
    
    Appear -->|"true"| State
    Disappear -->|"false"| State
    
    State -->|"passed as prop"| AppRow
    AppRow --> Polling
    
    Polling -.->|"when false"| Paused["Timer invalidated"]
    Polling -.->|"when true"| Active["60Hz updates"]
```

The view subscribes to window notifications at [FineTune/Views/MenuBarPopupView.swift:74-79]():

- `NSWindow.didBecomeKeyNotification` → set `isPopupVisible = true`
- `NSWindow.didResignKeyNotification` → set `isPopupVisible = false`

This boolean is passed to each `AppRowWithLevelPolling` at [FineTune/Views/MenuBarPopupView.swift:170](), which conditionally creates/destroys polling timers.

**Sources:** [FineTune/Views/MenuBarPopupView.swift:74-79](), [FineTune/Views/MenuBarPopupView.swift:170]()

---

## EQ Panel Expansion Management

### Exclusive Expansion

Only one app's EQ panel can be expanded at a time. This is enforced by the `expandedEQAppID` state:

```mermaid
stateDiagram-v2
    [*] --> NoExpansion: "expandedEQAppID = nil"
    NoExpansion --> AppAExpanded: "User taps App A EQ button"
    AppAExpanded --> AppBExpanded: "User taps App B EQ button"
    AppBExpanded --> NoExpansion: "User taps App B EQ button again"
    AppAExpanded --> NoExpansion: "User taps App A EQ button again"
    
    note right of AppAExpanded: "expandedEQAppID = AppA.id"
    note right of AppBExpanded: "expandedEQAppID = AppB.id<br/>AppA auto-collapses"
```

**Sources:** [FineTune/Views/MenuBarPopupView.swift:12]()

### Debounced Animation

To prevent rapid clicks during spring animation, the `isEQAnimating` flag debounces the toggle:

| Phase | Duration | Action |
|-------|----------|--------|
| User clicks | 0ms | Check `isEQAnimating`, return early if true |
| Animation start | 0ms | Set `isEQAnimating = true`, trigger spring animation |
| Spring animation | 350ms | `response: 0.35, dampingFraction: 0.85` |
| Debounce period | 400ms | Wait for animation + safety margin |
| Re-enable | 400ms | Set `isEQAnimating = false` |

**Sources:** [FineTune/Views/MenuBarPopupView.swift:14-15](), [FineTune/Views/MenuBarPopupView.swift:189-209]()

### Scroll-To Behavior

When an EQ panel expands, the view automatically scrolls to bring it to the top of the visible area:

```mermaid
sequenceDiagram
    participant User
    participant MBPV as "MenuBarPopupView"
    participant SP as "ScrollViewProxy"
    participant Animation as "SwiftUI Animation"
    
    User->>MBPV: "Tap EQ toggle for App X"
    MBPV->>MBPV: "Check !isEQAnimating"
    MBPV->>MBPV: "isEQAnimating = true"
    MBPV->>Animation: "withAnimation(.spring(...))"
    
    par "Same animation transaction"
        MBPV->>MBPV: "expandedEQAppID = app.id"
    and
        MBPV->>SP: "scrollProxy.scrollTo(app.id, anchor: .top)"
    end
    
    Note over Animation: "350ms spring animation"
    
    MBPV->>MBPV: "DispatchQueue.main.asyncAfter(0.4s)<br/>isEQAnimating = false"
```

The scroll happens within the same animation transaction at [FineTune/Views/MenuBarPopupView.swift:194-204](), ensuring smooth coordinated movement.

**Sources:** [FineTune/Views/MenuBarPopupView.swift:146-156](), [FineTune/Views/MenuBarPopupView.swift:194-204]()

---

## App Activation

### Activation Strategy

When a user clicks on an app's name/icon, the view attempts to bring it to the foreground using a two-step approach:

```mermaid
graph TD
    Click["User clicks app name/icon"]
    Step1["NSRunningApplication.activate()"]
    Step2{"Has bundleID?"}
    AppleScript["Execute AppleScript:<br/>reopen + activate"]
    Done["App activated"]
    
    Click --> Step1
    Step1 --> Step2
    Step2 -->|"Yes"| AppleScript
    Step2 -->|"No"| Done
    AppleScript --> Done
```

| Step | Method | Purpose |
|------|--------|---------|
| 1 | `NSRunningApplication.activate()` | Reliable for non-minimized windows |
| 2 | AppleScript `reopen` + `activate` | Restores minimized windows for most apps |

The implementation at [FineTune/Views/MenuBarPopupView.swift:233-249]() uses:

- `NSWorkspace.shared.runningApplications.first { $0.processIdentifier == pid }?.activate()`
- Followed by AppleScript: `tell application id "[bundleID]" reopen; activate`

**Sources:** [FineTune/Views/MenuBarPopupView.swift:233-249](), [FineTune/Views/MenuBarPopupView.swift:180-182]()

---

## Layout Configuration

### Fixed Dimensions

The popup uses fixed dimensions for consistency:

| Property | Value | Purpose |
|----------|-------|---------|
| Popup width | `DesignTokens.Dimensions.popupWidth` | Consistent window size |
| Padding | `DesignTokens.Spacing.lg` | Outer container padding |
| Color scheme | `.dark` | Forced dark mode (glass effect) |

**Sources:** [FineTune/Views/MenuBarPopupView.swift:61-64]()

### Visual Hierarchy

```mermaid
graph TB
    Popup["VStack<br/>popupWidth, dark theme"]
    
    Popup --> DevSection["Output Devices Section<br/>SectionHeader + devices"]
    Popup --> Div1["Divider"]
    Popup --> AppSection["Apps Section<br/>SectionHeader + apps OR empty state"]
    Popup --> Div2["Divider"]
    Popup --> QuitBtn["Quit Button<br/>HStack with trailing alignment"]
    
    DevSection --> DevScroll{"Count > 4?"}
    DevScroll -->|"Yes"| DevScrollView["ScrollView 160pt"]
    DevScroll -->|"No"| DevContent["VStack directly"]
    
    AppSection --> AppScroll{"Count > 5?"}
    AppScroll -->|"Yes"| AppScrollView["ScrollView 220pt"]
    AppScroll -->|"No"| AppContent["VStack directly"]
```

**Sources:** [FineTune/Views/MenuBarPopupView.swift:31-64]()

---

## Empty State

When no apps are producing audio, the view displays a centered empty state:

```mermaid
graph LR
    Check{"audioEngine.apps.isEmpty"}
    Empty["Empty State View:<br/>speaker.slash icon<br/>'No apps playing audio'"]
    AppsList["Apps Section with<br/>AppRowWithLevelPolling"]
    
    Check -->|"true"| Empty
    Check -->|"false"| AppsList
```

The empty state is rendered at [FineTune/Views/MenuBarPopupView.swift:124-138]() with:

- `Image(systemName: "speaker.slash")` icon
- Text: "No apps playing audio"
- Centered with vertical padding

**Sources:** [FineTune/Views/MenuBarPopupView.swift:40-44](), [FineTune/Views/MenuBarPopupView.swift:124-138]()

---

## Component Composition

### Child Component References

`MenuBarPopupView` delegates to specialized child components:

| Component | Purpose | Section Reference |
|-----------|---------|-------------------|
| `DeviceRow` | Per-device volume/mute/default controls | [Volume Controls](#5.2) |
| `AppRowWithLevelPolling` | Per-app controls with VU meter | [App Row Components](#5.3) |
| `SectionHeader` | Section title styling | [Utility Components](#5.5) |

**Sources:** [FineTune/Views/MenuBarPopupView.swift:103-119](), [FineTune/Views/MenuBarPopupView.swift:163-213]()

### Data Flow to Child Components

```mermaid
graph TB
    MBPV["MenuBarPopupView"]
    
    MBPV -->|"device, isDefault, volume, isMuted"| DeviceRow["DeviceRow"]
    MBPV -->|"Callbacks: onSetDefault,<br/>onVolumeChange, onMuteToggle"| DeviceRow
    
    MBPV -->|"app, volume, isMuted,<br/>devices, selectedDeviceUID"| AppRow["AppRowWithLevelPolling"]
    MBPV -->|"Callbacks: onVolumeChange,<br/>onMuteChange, onDeviceSelected"| AppRow
    MBPV -->|"EQ: eqSettings, onEQChange,<br/>isEQExpanded, onEQToggle"| AppRow
    MBPV -->|"Closure: getAudioLevel,<br/>onAppActivate"| AppRow
    MBPV -->|"isPopupVisible flag"| AppRow
```

**Sources:** [FineTune/Views/MenuBarPopupView.swift:103-119](), [FineTune/Views/MenuBarPopupView.swift:163-213]()

---

# Page: Volume Controls

# Volume Controls

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FineTune/Models/VolumeMapping.swift](FineTune/Models/VolumeMapping.swift)
- [FineTune/Views/AppVolumeRowView.swift](FineTune/Views/AppVolumeRowView.swift)
- [FineTune/Views/DeviceVolumeRowView.swift](FineTune/Views/DeviceVolumeRowView.swift)

</details>



## Purpose and Scope

This document describes the volume control UI components used throughout FineTune's interface. It covers the two primary volume row components (`AppVolumeRowView` and `DeviceVolumeRowView`), the logarithmic volume mapping system that converts between slider positions and audio gain values, and the state management pattern that prevents feedback loops during user interaction.

For the parent interface that hosts these components, see [Menu Bar Interface](#5.1). For the broader app row interface that includes EQ controls and VU meters, see [App Row Components](#5.3).

---

## Component Overview

FineTune provides two distinct volume control row components:

| Component | Purpose | Volume Range | Additional Controls |
|-----------|---------|--------------|---------------------|
| `AppVolumeRowView` | Per-application volume control | 0-200% (0-2.0 gain) | Device picker |
| `DeviceVolumeRowView` | System output device volume control | 0-100% (0-1.0 gain) | Mute button, default device selector |

Both components share a common design pattern for state management but differ in their volume ranges and control surfaces.

**Sources:** [FineTune/Views/AppVolumeRowView.swift:1-82](), [FineTune/Views/DeviceVolumeRowView.swift:1-107]()

---

## Volume Mapping Mathematics

The `VolumeMapping` utility provides bidirectional conversion between slider position (0-1) and linear audio gain using a decibel-based curve. This ensures perceptually linear volume adjustment.

### Mapping Curve Design

```mermaid
graph LR
    subgraph "Slider Position to Gain Conversion"
        S0["Slider: 0%"]
        S25["Slider: 25%"]
        S50["Slider: 50%"]
        S75["Slider: 75%"]
        S100["Slider: 100%"]
        
        DB0["-60 dB"]
        DB25["-30 dB"]
        DB50["0 dB<br/>(Unity)"]
        DB75["+3 dB"]
        DB100["+6 dB"]
        
        G0["Gain: 0.001"]
        G25["Gain: 0.032"]
        G50["Gain: 1.0"]
        G75["Gain: 1.41"]
        G100["Gain: 2.0"]
        
        S0 --> DB0 --> G0
        S25 --> DB25 --> G25
        S50 --> DB50 --> G50
        S75 --> DB75 --> G75
        S100 --> DB100 --> G100
    end
```

### Implementation Details

The mapping uses a piecewise linear function in dB space with a pivot at 50% slider position:

| Slider Range | dB Range | Behavior |
|--------------|----------|----------|
| 0% - 50% | -60 dB to 0 dB | Attenuation only |
| 50% - 100% | 0 dB to +6 dB | Amplification up to 2x |

**Formula:**
- Below 50%: `dB = -60 + (sliderPosition / 0.5) * 60`
- Above 50%: `dB = ((sliderPosition - 0.5) / 0.5) * 6`
- Gain: `gain = 10^(dB / 20)`

The unity gain point (1.0, no modification) is at exactly 50% slider position (0 dB). This provides intuitive control where the center position represents "passthrough" and users can boost or attenuate relative to that reference.

**Sources:** [FineTune/Models/VolumeMapping.swift:1-54]()

---

## AppVolumeRowView Component

### Component Structure

```mermaid
graph TB
    ARV["AppVolumeRowView"]
    
    subgraph "State"
        SVol["@State sliderValue: Double<br/>(0-1, log-mapped position)"]
        SEdit["@State isEditing: Bool<br/>(tracks drag state)"]
    end
    
    subgraph "Input Props"
        App["app: AudioApp"]
        Vol["volume: Float<br/>(0-2 linear gain)"]
        Devs["devices: [AudioDevice]"]
        SelDev["selectedDeviceUID: String"]
    end
    
    subgraph "Callbacks"
        OnVol["onVolumeChange: (Float) -> Void"]
        OnDev["onDeviceSelected: (String) -> Void"]
    end
    
    subgraph "UI Elements"
        Icon["app.icon<br/>24x24"]
        Name["app.name"]
        Slider["Slider<br/>0-1 range"]
        Unity["Unity Marker<br/>(center line)"]
        Percent["Percentage Label<br/>0-200%"]
        Picker["DevicePickerView"]
    end
    
    ARV --> State
    ARV --> Input
    ARV --> Callbacks
    ARV --> UI
    
    SVol -.->|binds to| Slider
    SEdit -.->|updated by| Slider
    
    Slider -->|onChange| OnVol
    Picker -->|onChange| OnDev
    
    Vol -.->|external sync<br/>(when !isEditing)| SVol
```

### Key Implementation Details

1. **Initialization:** The constructor converts the incoming linear `volume` (0-2 gain) to slider position using `VolumeMapping.gainToSlider()` and stores it in `@State sliderValue` [FineTune/Views/AppVolumeRowView.swift:15-31]().

2. **Unity Marker:** A visual indicator (thin vertical line) is overlaid at the slider's center to mark 100% (unity gain), helping users quickly return to the passthrough position [FineTune/Views/AppVolumeRowView.swift:52-58]().

3. **Percentage Display:** Shows 0-200% based on the slider position: `Int(sliderValue * 200)` [FineTune/Views/AppVolumeRowView.swift:65]().

4. **Volume Change Handling:**
```swift
.onChange(of: sliderValue) { _, newValue in
    let gain = VolumeMapping.sliderToGain(newValue)
    onVolumeChange(gain)
}
```
[FineTune/Views/AppVolumeRowView.swift:59-62]()

**Sources:** [FineTune/Views/AppVolumeRowView.swift:1-82]()

---

## DeviceVolumeRowView Component

### Component Structure

```mermaid
graph TB
    DRV["DeviceVolumeRowView"]
    
    subgraph "State"
        DSVol["@State sliderValue: Double<br/>(0-1, linear)"]
        DSEdit["@State isEditing: Bool"]
    end
    
    subgraph "Input Props"
        Dev["device: AudioDevice"]
        DVol["volume: Float<br/>(0-1)"]
        Mute["isMuted: Bool"]
        Default["isDefault: Bool"]
    end
    
    subgraph "Callbacks"
        OnVol["onVolumeChange: (Float) -> Void"]
        OnMute["onMuteToggle: () -> Void"]
        OnDefault["onSetAsDefault: () -> Void"]
    end
    
    subgraph "UI Elements"
        Radio["Default Selector<br/>(radio button)"]
        Icon["device.icon<br/>or SF Symbol fallback"]
        Name["device.name<br/>(bold if default)"]
        MuteBtn["Mute Button"]
        Slider["Slider<br/>0-1 range"]
        Percent["Percentage Label<br/>0-100%"]
    end
    
    DRV --> State
    DRV --> Input
    DRV --> Callbacks
    DRV --> UI
    
    DSVol -.->|binds to| Slider
    DSEdit -.->|updated by| Slider
    
    Slider -->|onChange| OnVol
    Slider -->|auto-unmutes if muted| OnMute
    MuteBtn -->|onClick| OnMute
    Radio -->|onClick<br/>(if not default)| OnDefault
```

### Key Differences from AppVolumeRowView

| Feature | AppVolumeRowView | DeviceVolumeRowView |
|---------|------------------|---------------------|
| Volume Range | 0-200% (0-2.0 gain) | 0-100% (0-1.0 gain) |
| Volume Mapping | Logarithmic (dB-based) | Linear |
| Additional Controls | Device picker | Mute button, default selector |
| Slider Initialization | `VolumeMapping.gainToSlider(volume)` | `Double(volume)` |
| Percentage Calculation | `sliderValue * 200` | `sliderValue * 100` |

### Auto-Unmute Behavior

When the device is muted and the user moves the slider, the component automatically triggers `onMuteToggle()` to unmute the device before applying the new volume:

```swift
.onChange(of: sliderValue) { _, newValue in
    if isMuted && newValue != Double(volume) {
        onMuteToggle()
    }
    onVolumeChange(Float(newValue))
}
```
[FineTune/Views/DeviceVolumeRowView.swift:86-92]()

### Visual Feedback

- **Default Device:** The name is rendered in semibold weight and the radio button shows a filled checkmark icon [FineTune/Views/DeviceVolumeRowView.swift:61-62]()
- **Muted State:** The slider opacity is reduced to 50% and the mute button icon changes to `speaker.slash.fill` [FineTune/Views/DeviceVolumeRowView.swift:69-70](), [FineTune/Views/DeviceVolumeRowView.swift:85]()

**Sources:** [FineTune/Views/DeviceVolumeRowView.swift:1-107]()

---

## State Synchronization Pattern

Both components implement an identical pattern to prevent feedback loops during user interaction. This is critical when external state changes occur while the user is dragging the slider (e.g., from Bluetooth latency or concurrent device volume changes).

### The `isEditing` Flag

```mermaid
sequenceDiagram
    participant User
    participant Slider
    participant Component["AppVolumeRowView<br/>or DeviceVolumeRowView"]
    participant AudioEngine
    participant CoreAudio
    
    User->>Slider: Begin drag
    Slider->>Component: onEditingChanged(true)
    Component->>Component: isEditing = true
    
    loop During drag
        User->>Slider: Move slider
        Slider->>Component: onChange(sliderValue)
        Component->>Component: Update sliderValue
        Component->>AudioEngine: onVolumeChange(gain)
        AudioEngine->>CoreAudio: Apply volume
        
        Note over Component,CoreAudio: External updates BLOCKED<br/>because isEditing = true
    end
    
    User->>Slider: End drag
    Slider->>Component: onEditingChanged(false)
    Component->>Component: isEditing = false
    
    Note over Component: External updates now allowed
```

### Implementation

Both components use SwiftUI's `onEditingChanged` callback to track drag state:

```swift
Slider(
    value: $sliderValue,
    in: 0...1,
    onEditingChanged: { editing in
        isEditing = editing
    }
)
```
[FineTune/Views/AppVolumeRowView.swift:43-49](), [FineTune/Views/DeviceVolumeRowView.swift:76-82]()

External synchronization is gated by the `isEditing` flag:

```swift
.onChange(of: volume) { _, newValue in
    guard !isEditing else { return }
    sliderValue = VolumeMapping.gainToSlider(newValue)  // or Double(newValue)
}
```
[FineTune/Views/AppVolumeRowView.swift:76-80](), [FineTune/Views/DeviceVolumeRowView.swift:100-105]()

This prevents Bluetooth latency or concurrent modifications from causing slider jitter while the user is actively adjusting the volume.

**Sources:** [FineTune/Views/AppVolumeRowView.swift:43-80](), [FineTune/Views/DeviceVolumeRowView.swift:76-105]()

---

## User Interaction Flow

### AppVolumeRowView Interaction

```mermaid
stateDiagram-v2
    [*] --> Idle
    
    Idle --> Dragging: User grabs slider
    Dragging --> Dragging: Slider moves
    Dragging --> Idle: User releases
    
    Idle --> DeviceSelection: User clicks device picker
    DeviceSelection --> Idle: Device selected
    
    state Dragging {
        [*] --> UpdateSlider
        UpdateSlider --> ConvertToGain: VolumeMapping.sliderToGain()
        ConvertToGain --> CallCallback: onVolumeChange(gain)
        CallCallback --> EngineApply: AudioEngine.setVolume()
        EngineApply --> TapUpdate: ProcessTapController applies
    }
    
    state ExternalUpdate {
        [*] --> CheckEditing
        CheckEditing --> Blocked: isEditing = true
        CheckEditing --> SyncSlider: isEditing = false
        SyncSlider --> [*]
        Blocked --> [*]
    }
    
    Idle --> ExternalUpdate: External volume change
    ExternalUpdate --> Idle
```

### DeviceVolumeRowView Interaction

```mermaid
stateDiagram-v2
    [*] --> Idle
    
    Idle --> Dragging: User grabs slider
    Dragging --> Dragging: Slider moves
    Dragging --> Idle: User releases
    
    Idle --> MuteToggle: User clicks mute button
    MuteToggle --> Idle: Mute state toggled
    
    Idle --> DefaultSet: User clicks radio button
    DefaultSet --> Idle: Device set as default
    
    state Dragging {
        [*] --> CheckMute
        CheckMute --> AutoUnmute: isMuted = true
        CheckMute --> UpdateVolume: isMuted = false
        AutoUnmute --> UpdateVolume: onMuteToggle()
        UpdateVolume --> CallCallback: onVolumeChange(Float(sliderValue))
        CallCallback --> CoreAudio: DeviceVolumeMonitor.setVolume()
    }
```

**Sources:** [FineTune/Views/AppVolumeRowView.swift:43-80](), [FineTune/Views/DeviceVolumeRowView.swift:76-92]()

---

## Integration Points

### Callback Chain for AppVolumeRowView

```mermaid
graph LR
    ARV["AppVolumeRowView"]
    MBPV["MenuBarPopupView"]
    Engine["AudioEngine"]
    PTC["ProcessTapController"]
    VS["VolumeState"]
    SM["SettingsManager"]
    
    ARV -->|"onVolumeChange(gain)"| MBPV
    MBPV -->|"audioEngine.setVolume(pid, gain)"| Engine
    Engine -->|"tap.setVolume(gain)"| PTC
    Engine -->|"volumeState.setVolume(pid, gain)"| VS
    VS -->|"persist"| SM
    
    PTC -.->|"applies in RT thread"| Audio["Audio Processing Pipeline"]
```

The `onVolumeChange` callback flows from the UI component through the menu bar view to `AudioEngine`, which:
1. Updates the `ProcessTapController` for immediate audio effect
2. Updates `VolumeState` for runtime tracking
3. Triggers `SettingsManager` persistence (debounced)

### Callback Chain for DeviceVolumeRowView

```mermaid
graph LR
    DRV["DeviceVolumeRowView"]
    MBPV["MenuBarPopupView"]
    DVM["DeviceVolumeMonitor"]
    CA["Core Audio HAL"]
    
    DRV -->|"onVolumeChange(volume)"| MBPV
    MBPV -->|"deviceVolumeMonitor.setVolume(uid, volume)"| DVM
    DVM -->|"AudioObjectSetPropertyData"| CA
    
    DRV -->|"onMuteToggle()"| MBPV
    MBPV -->|"deviceVolumeMonitor.toggleMute(uid)"| DVM
    DVM -->|"AudioObjectSetPropertyData"| CA
    
    DRV -->|"onSetAsDefault()"| MBPV
    MBPV -->|"deviceVolumeMonitor.setDefaultDevice(uid)"| DVM
    DVM -->|"AudioObjectSetPropertyData"| CA
```

Device controls interact directly with Core Audio HAL through `DeviceVolumeMonitor`, bypassing the `AudioEngine` layer since they control system-level device properties rather than per-application processing.

**Sources:** [FineTune/Views/AppVolumeRowView.swift:7-10](), [FineTune/Views/DeviceVolumeRowView.swift:9-11]()

---

## Summary Table

| Aspect | AppVolumeRowView | DeviceVolumeRowView |
|--------|------------------|---------------------|
| **Purpose** | Control per-app volume and output routing | Control system device volume and properties |
| **Volume Domain** | 0-2.0 linear gain (0-200%) | 0-1.0 linear gain (0-100%) |
| **Volume Mapping** | Logarithmic via `VolumeMapping` | Direct linear mapping |
| **Unity Reference** | 50% slider = 1.0 gain (visual marker) | N/A |
| **State Properties** | `sliderValue`, `isEditing` | `sliderValue`, `isEditing` |
| **Additional Controls** | Device picker dropdown | Mute button, default device radio |
| **Callback Target** | `AudioEngine` | `DeviceVolumeMonitor` |
| **Persistence** | Via `SettingsManager` (app identifier key) | System-managed by Core Audio |
| **Auto-Unmute** | N/A | Yes, when slider moved while muted |
| **Visual Differentiation** | None | Bold name when default, dimmed slider when muted |

**Sources:** [FineTune/Views/AppVolumeRowView.swift:1-82](), [FineTune/Views/DeviceVolumeRowView.swift:1-107](), [FineTune/Models/VolumeMapping.swift:1-54]()

---

# Page: App Row Components

# App Row Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FineTune/Views/Rows/AppRow.swift](FineTune/Views/Rows/AppRow.swift)

</details>



## Purpose and Scope

This document describes the per-application row components that provide comprehensive audio control for individual applications in FineTune's menu bar interface. These components combine volume control, mute toggling, VU meter visualization, device selection, and equalizer access into a single interactive row.

The two primary components are `AppRow` (the stateless presentational component) and `AppRowWithLevelPolling` (a wrapper that adds timer-based VU meter updates). For information about the overall menu bar interface structure, see [Menu Bar Interface](#5.1). For details on the underlying volume control primitives, see [Volume Controls](#5.2). For the EQ panel that expands within these rows, see [EQ Interface](#5.4).

**Sources:** [FineTune/Views/Rows/AppRow.swift:1-326]()

---

## Component Architecture

The app row system uses a two-component pattern that separates presentation from polling logic:

```mermaid
graph TB
    subgraph "MenuBarPopupView (Parent)"
        MBPV["MenuBarPopupView"]
    end
    
    subgraph "AppRowWithLevelPolling (Wrapper)"
        Wrapper["AppRowWithLevelPolling"]
        Timer["Timer (50ms interval)"]
        PollState["@State displayLevel: Float"]
        PollingLogic["Polling Lifecycle:<br/>startLevelPolling()<br/>stopLevelPolling()"]
    end
    
    subgraph "AppRow (Presentation)"
        AppRowComp["AppRow"]
        
        subgraph "Props (Immutable)"
            AppProp["app: AudioApp"]
            VolProp["volume: Float (0-2)"]
            LevelProp["audioLevel: Float"]
            DevicesProp["devices: [AudioDevice]"]
            SelectedDevice["selectedDeviceUID: String"]
            MuteProp["isMutedExternal: Bool"]
            EQProp["eqSettings: EQSettings"]
            ExpandProp["isEQExpanded: Bool"]
        end
        
        subgraph "Local State"
            SliderState["@State sliderValue: Double (0-1)"]
            EditState["@State isEditing: Bool"]
            HoverStates["@State isIconHovered<br/>@State isEQButtonHovered"]
            LocalEQ["@State localEQSettings"]
        end
        
        subgraph "Callbacks"
            VolumeCallback["onVolumeChange: (Float)->Void"]
            MuteCallback["onMuteChange: (Bool)->Void"]
            DeviceCallback["onDeviceSelected: (String)->Void"]
            AppActivate["onAppActivate: ()->Void"]
            EQCallback["onEQChange: (EQSettings)->Void"]
            EQToggle["onEQToggle: ()->Void"]
        end
    end
    
    MBPV -->|"Creates for each app"| Wrapper
    Wrapper -->|"Passes props + displayLevel"| AppRowComp
    Wrapper -->|"isPopupVisible change"| PollingLogic
    Timer -->|"Updates every 50ms"| PollState
    PollState -->|"displayLevel prop"| LevelProp
    
    AppRowComp -->|"User interaction"| VolumeCallback
    AppRowComp -->|"User interaction"| MuteCallback
    AppRowComp -->|"User interaction"| DeviceCallback
    AppRowComp -->|"User interaction"| AppActivate
    AppRowComp -->|"User interaction"| EQCallback
    AppRowComp -->|"User interaction"| EQToggle
    
    VolumeCallback -->|"Flows to"| MBPV
    MuteCallback -->|"Flows to"| MBPV
    DeviceCallback -->|"Flows to"| MBPV
    EQCallback -->|"Flows to"| MBPV
```

**Key Design Decisions:**

| Aspect | Implementation | Rationale |
|--------|---------------|-----------|
| Separation of Concerns | `AppRow` is pure presentation, `AppRowWithLevelPolling` handles polling | Enables preview/testing of `AppRow` without timers |
| Volume Representation | Props use linear gain (0-2), state uses slider position (0-1) | AudioEngine operates in linear gain space, UI needs logarithmic mapping |
| Mute State | External `isMutedExternal` prop + derived `showMutedIcon` | Allows unified display for explicit mute vs zero volume |
| EQ Settings | Both prop and `@State localEQSettings` | Enables immediate UI feedback while parent state syncs |
| Polling Control | Bound to `isPopupVisible` | Conserves CPU when menu bar popup is closed |

**Sources:** [FineTune/Views/Rows/AppRow.swift:7-215](), [FineTune/Views/Rows/AppRow.swift:220-325]()

---

## AppRow Component Structure

### Props and Initialization

`AppRow` accepts 16 parameters that define its state and behavior:

```mermaid
graph LR
    subgraph "Data Props"
        App["app: AudioApp"]
        Vol["volume: Float<br/>(0-2 linear gain)"]
        Level["audioLevel: Float<br/>(0-1 normalized)"]
        Devs["devices: [AudioDevice]"]
        SelDev["selectedDeviceUID: String"]
        Muted["isMutedExternal: Bool"]
        EQ["eqSettings: EQSettings"]
        Expanded["isEQExpanded: Bool"]
    end
    
    subgraph "Callbacks"
        VolCB["onVolumeChange:<br/>(Float)->Void"]
        MuteCB["onMuteChange:<br/>(Bool)->Void"]
        DevCB["onDeviceSelected:<br/>(String)->Void"]
        ActCB["onAppActivate:<br/>()->Void"]
        EQCB["onEQChange:<br/>(EQSettings)->Void"]
        EQTogCB["onEQToggle:<br/>()->Void"]
    end
    
    App --> Init["AppRow.init()"]
    Vol --> Init
    Level --> Init
    Devs --> Init
    SelDev --> Init
    Muted --> Init
    EQ --> Init
    Expanded --> Init
    
    VolCB --> Init
    MuteCB --> Init
    DevCB --> Init
    ActCB --> Init
    EQCB --> Init
    EQTogCB --> Init
    
    Init -->|"Converts volume to slider"| SliderInit["_sliderValue = State(<br/>VolumeMapping.gainToSlider(volume))"]
    Init -->|"Copies for local editing"| EQInit["_localEQSettings = State(<br/>initialValue: eqSettings)"]
```

The initializer performs two critical conversions at [FineTune/Views/Rows/AppRow.swift:76-79]():

1. **Volume Mapping**: Converts linear gain (0-2) to logarithmic slider position (0-1) using `VolumeMapping.gainToSlider()`
2. **EQ State Duplication**: Creates local mutable copy of `eqSettings` for immediate UI updates without waiting for parent state propagation

**Sources:** [FineTune/Views/Rows/AppRow.swift:46-80]()

---

## UI Hierarchy and Layout

The component uses `ExpandableGlassRow` as its container, with two distinct sections:

```mermaid
graph TB
    subgraph "ExpandableGlassRow Container"
        Header["Header Content<br/>(Always Visible)"]
        Expanded["Expanded Content<br/>(Conditional)"]
    end
    
    subgraph "Header: HStack (spacing: 12pt)"
        Icon["App Icon<br/>Image(nsImage)<br/>32x32pt<br/>Clickable"]
        Name["App Name<br/>Text<br/>maxWidth: .infinity<br/>Leading aligned"]
        Controls["Controls Section<br/>HStack<br/>Fixed: 520pt"]
    end
    
    subgraph "Controls: HStack (spacing: 12pt)"
        Mute["MuteButton<br/>showMutedIcon"]
        Slider["LiquidGlassSlider<br/>width: 120pt<br/>showUnityMarker: true"]
        Percent["Text<br/>0-200%"]
        VU["VUMeter<br/>level: audioLevel<br/>isMuted: showMutedIcon"]
        Picker["DevicePicker<br/>devices + selectedDeviceUID"]
        EQBtn["EQ Button<br/>slider.vertical.3 / xmark<br/>Animated transition"]
    end
    
    subgraph "Expanded: EQPanelView"
        EQPanel["EQPanelView<br/>settings: $localEQSettings<br/>padding.top: 12pt"]
    end
    
    ExpandableGlassRow --> Header
    ExpandableGlassRow --> Expanded
    
    Header --> Icon
    Header --> Name
    Header --> Controls
    
    Controls --> Mute
    Controls --> Slider
    Controls --> Percent
    Controls --> VU
    Controls --> Picker
    Controls --> EQBtn
    
    Expanded -->|"if isEQExpanded"| EQPanel
```

### Layout Constraints

The component uses a fixed-width controls section to ensure slider alignment across multiple app rows:

| Element | Dimension | Token Reference | Purpose |
|---------|-----------|-----------------|---------|
| App Icon | 32×32 pt | `DesignTokens.Dimensions.iconSize` | Visual identification |
| App Name | Flexible | `maxWidth: .infinity` | Fills available space |
| Controls Section | 520 pt | `DesignTokens.Dimensions.controlsWidth` | Fixed width for alignment |
| Volume Slider | 120 pt | `DesignTokens.Dimensions.sliderWidth` | Consistent slider size |
| Row Height | 44 pt | `DesignTokens.Dimensions.rowContentHeight` | Touch target compliance |
| Spacing | 12 pt | `DesignTokens.Spacing.sm` | Consistent element separation |

**Sources:** [FineTune/Views/Rows/AppRow.swift:82-214]()

---

## Volume and Mute State Logic

### Volume Slider Synchronization

The component maintains bidirectional volume synchronization with careful edit-state handling:

```mermaid
graph TB
    subgraph "External Volume Changes"
        EngineVol["AudioEngine<br/>volume: Float (0-2)"]
        VolProp["volume prop<br/>(0-2 linear gain)"]
    end
    
    subgraph "AppRow State"
        SliderVal["@State sliderValue<br/>(0-1 log position)"]
        EditFlag["@State isEditing<br/>Bool"]
    end
    
    subgraph "User Interaction"
        UserDrag["User drags slider"]
        SliderChange["LiquidGlassSlider<br/>onEditingChanged"]
    end
    
    subgraph "Callbacks"
        VolChange["onVolumeChange<br/>(Float)->Void"]
        MuteChange["onMuteChange<br/>(Bool)->Void"]
    end
    
    EngineVol -->|"Prop update"| VolProp
    VolProp -->|".onChange(of: volume)"| SyncCheck{"isEditing?"}
    SyncCheck -->|"false"| UpdateSlider["sliderValue =<br/>gainToSlider(newValue)"]
    SyncCheck -->|"true"| Ignore["Ignore (user has control)"]
    
    UserDrag --> SliderChange
    SliderChange -->|"editing: true"| EditFlag
    SliderVal -->|".onChange(of: sliderValue)"| Convert["gain = sliderToGain(newValue)"]
    Convert --> VolChange
    Convert -->|"if isMutedExternal"| AutoUnmute["onMuteChange(false)"]
    
    SliderChange -->|"editing: false"| ClearFlag["isEditing = false"]
    ClearFlag --> SyncCheck
```

**Implementation Details:**

At [FineTune/Views/Rows/AppRow.swift:136-143](), the slider's `onChange` handler:
1. Converts slider position (0-1) to linear gain (0-2) using `VolumeMapping.sliderToGain()`
2. Invokes `onVolumeChange` callback with the new gain value
3. Auto-unmutes if `isMutedExternal` is true (moving slider implies user intent to hear audio)

At [FineTune/Views/Rows/AppRow.swift:205-209](), external volume changes are synchronized only when `!isEditing`, preventing fight between user drag and external updates.

**Sources:** [FineTune/Views/Rows/AppRow.swift:23-24](), [FineTune/Views/Rows/AppRow.swift:130-143](), [FineTune/Views/Rows/AppRow.swift:205-209]()

---

### Mute State Unification

The component uses a derived property `showMutedIcon` that unifies two conditions:

```swift
private var showMutedIcon: Bool { isMutedExternal || sliderValue == 0 }
```

This creates three distinct mute states:

| Condition | `isMutedExternal` | `sliderValue` | UI Behavior |
|-----------|-------------------|---------------|-------------|
| Normal | `false` | > 0 | Unmuted icon, full opacity |
| Explicit Mute | `true` | > 0 | Muted icon, 50% opacity, gray VU bars |
| Zero Volume | `false` | 0 | Muted icon, 50% opacity, gray VU bars |
| Both | `true` | 0 | Muted icon, 50% opacity, gray VU bars |

### Unmute Logic

The mute button at [FineTune/Views/Rows/AppRow.swift:113-124]() implements smart unmute behavior:

1. **If currently showing muted icon**:
   - Check if `sliderValue == 0`
   - If true, restore to `defaultUnmuteVolume` (0.5 = unity gain)
   - Call `onMuteChange(false)`
2. **If currently unmuted**:
   - Call `onMuteChange(true)`

This ensures that clicking unmute when volume is at zero restores to a reasonable default (50% = unity gain) rather than staying silent.

**Sources:** [FineTune/Views/Rows/AppRow.swift:30](), [FineTune/Views/Rows/AppRow.swift:44](), [FineTune/Views/Rows/AppRow.swift:113-124]()

---

## EQ Integration and Expansion

### EQ Button State Machine

The EQ button uses a three-state visual system:

```mermaid
stateDiagram-v2
    [*] --> Default
    Default --> Hovered: Mouse Enter
    Hovered --> Default: Mouse Exit
    Default --> Expanded: Click
    Expanded --> Hovered_Expanded: Mouse Enter
    Hovered_Expanded --> Expanded: Mouse Exit
    Expanded --> Default: Click
    
    note right of Default
        Icon: slider.vertical.3
        Color: interactiveDefault
    end note
    
    note right of Hovered
        Icon: slider.vertical.3
        Color: interactiveHover
    end note
    
    note right of Expanded
        Icon: xmark (crossfade)
        Color: interactiveActive
    end note
```

At [FineTune/Views/Rows/AppRow.swift:33-41](), the button color is computed based on expansion and hover state:

```
eqButtonColor:
  - if isEQExpanded → interactiveActive
  - else if isEQButtonHovered → interactiveHover
  - else → interactiveDefault
```

The icon transition at [FineTune/Views/Rows/AppRow.swift:164-171]() uses a `ZStack` with opposing opacity animations:
- `slider.vertical.3`: opacity 1→0, rotation 0°→90°
- `xmark`: opacity 0→1, rotation -90°→0°

Both transitions use spring animation (response: 0.3, damping: 0.75) for natural motion.

**Sources:** [FineTune/Views/Rows/AppRow.swift:26](), [FineTune/Views/Rows/AppRow.swift:33-41](), [FineTune/Views/Rows/AppRow.swift:160-185]()

---

### EQ Settings Synchronization

The component maintains two copies of EQ settings for responsive UI:

```mermaid
graph TB
    subgraph "Parent State (MenuBarPopupView)"
        ParentEQ["eqSettings prop<br/>from AudioEngine"]
    end
    
    subgraph "AppRow State"
        LocalEQ["@State localEQSettings<br/>for immediate UI updates"]
    end
    
    subgraph "EQPanelView"
        EQPanel["EQPanelView<br/>settings: $localEQSettings"]
        Sliders["10x EQSliderView"]
        Presets["EQPresetPicker"]
    end
    
    ParentEQ -->|"Init"| LocalEQ
    ParentEQ -->|".onChange(of: eqSettings)"| SyncLocal["localEQSettings = newValue"]
    
    LocalEQ -->|"Binding"| EQPanel
    EQPanel --> Sliders
    EQPanel --> Presets
    
    Sliders -->|"User drag"| LocalUpdate["Updates localEQSettings"]
    Presets -->|"onPresetSelected"| PresetUpdate["localEQSettings = preset.settings"]
    
    LocalUpdate --> Callback["onEQChange(settings)"]
    PresetUpdate --> Callback
    
    Callback -->|"Flows to parent"| ParentEQ
```

**Synchronization Flow:**

1. **Initialization** [FineTune/Views/Rows/AppRow.swift:79](): `localEQSettings` initialized from `eqSettings` prop
2. **User Changes**:
   - Preset selected → Updates `localEQSettings` → Calls `onEQChange` [FineTune/Views/Rows/AppRow.swift:196-197]()
   - Slider dragged → Updates `localEQSettings` → Calls `onSettingsChanged` [FineTune/Views/Rows/AppRow.swift:199-200]()
3. **External Changes** [FineTune/Views/Rows/AppRow.swift:210-213](): Parent updates `eqSettings` → `localEQSettings = newValue`

This dual-state approach ensures immediate UI responsiveness (local state updates instantly) while maintaining single source of truth (parent state persists and synchronizes back).

**Sources:** [FineTune/Views/Rows/AppRow.swift:27](), [FineTune/Views/Rows/AppRow.swift:79](), [FineTune/Views/Rows/AppRow.swift:193-213]()

---

## VU Meter Polling Architecture

### AppRowWithLevelPolling Component

`AppRowWithLevelPolling` wraps `AppRow` to add timer-based audio level polling:

```mermaid
graph TB
    subgraph "Lifecycle Events"
        OnAppear[".onAppear"]
        OnDisappear[".onDisappear"]
        PopupChange[".onChange(of: isPopupVisible)"]
    end
    
    subgraph "Timer Management"
        StartPoll["startLevelPolling()"]
        StopPoll["stopLevelPolling()"]
        TimerInstance["Timer.scheduledTimer<br/>interval: 50ms<br/>repeats: true"]
        GuardCheck{"levelTimer == nil?"}
    end
    
    subgraph "State Updates"
        GetLevel["getAudioLevel() -> Float"]
        DisplayLevel["@State displayLevel: Float"]
        ResetLevel["displayLevel = 0"]
    end
    
    subgraph "AppRow"
        PassLevel["audioLevel prop"]
    end
    
    OnAppear -->|"if isPopupVisible"| StartPoll
    PopupChange -->|"visible = true"| StartPoll
    PopupChange -->|"visible = false"| StopPoll
    OnDisappear --> StopPoll
    
    StartPoll --> GuardCheck
    GuardCheck -->|"true (no timer)"| CreateTimer["levelTimer = Timer..."]
    GuardCheck -->|"false (timer exists)"| Return["Return early"]
    CreateTimer --> TimerInstance
    
    TimerInstance -->|"Every 50ms"| GetLevel
    GetLevel --> DisplayLevel
    DisplayLevel --> PassLevel
    
    StopPoll --> InvalidateTimer["levelTimer?.invalidate()"]
    InvalidateTimer --> NilTimer["levelTimer = nil"]
    StopPoll --> ResetLevel
```

**Key Implementation Details:**

| Aspect | Implementation | Location |
|--------|---------------|----------|
| Polling Interval | 50ms (20 Hz) | `DesignTokens.Timing.vuMeterUpdateInterval` |
| Guard Logic | Checks `levelTimer == nil` before creating | [FineTune/Views/Rows/AppRow.swift:311]() |
| Timer Callback | `displayLevel = getAudioLevel()` | [FineTune/Views/Rows/AppRow.swift:317]() |
| Cleanup | Invalidate + nil assignment + reset level | [FineTune/Views/Rows/AppRow.swift:321-323]() |

**Sources:** [FineTune/Views/Rows/AppRow.swift:220-325]()

---

### Polling Lifecycle Management

The polling system has three activation paths:

1. **Initial Appearance** [FineTune/Views/Rows/AppRow.swift:291-295]():
   - `.onAppear` triggers if `isPopupVisible == true`
   - Immediately starts timer

2. **Popup Visibility Change** [FineTune/Views/Rows/AppRow.swift:299-306]():
   - `.onChange(of: isPopupVisible)`
   - If `visible == true`: Start polling
   - If `visible == false`: Stop polling + reset `displayLevel` to 0

3. **View Removal** [FineTune/Views/Rows/AppRow.swift:296-298]():
   - `.onDisappear` always stops polling

### CPU Conservation Strategy

The polling is bound to `isPopupVisible` to avoid unnecessary CPU usage:

| Popup State | Timer State | VU Meter Display | CPU Impact |
|-------------|-------------|------------------|------------|
| Visible | Running (20 Hz) | Live updates | Active polling |
| Hidden | Stopped | Gray bars (level = 0) | No polling overhead |

This is critical because menu bar apps should minimize background CPU usage. The `isPopupVisible` binding at [FineTune/Views/Rows/AppRow.swift:227]() ensures timers only run when the user can see the VU meters.

**Sources:** [FineTune/Views/Rows/AppRow.swift:291-306](), [FineTune/Views/Rows/AppRow.swift:309-324]()

---

## App Icon Interaction

The app icon at [FineTune/Views/Rows/AppRow.swift:86-102]() implements clickable activation:

```mermaid
graph TB
    Icon["Image(nsImage: app.icon)<br/>32x32pt"]
    
    subgraph "Hover State"
        OnHover[".onHover"]
        HoverTrue["hovering = true"]
        HoverFalse["hovering = false"]
        PushCursor["NSCursor.pointingHand.push()"]
        PopCursor["NSCursor.pop()"]
        Opacity["opacity: 0.7 / 1.0"]
    end
    
    subgraph "Click Action"
        OnTap[".onTapGesture"]
        Activate["onAppActivate()"]
    end
    
    Icon --> OnHover
    OnHover -->|"hovering"| HoverTrue
    OnHover -->|"not hovering"| HoverFalse
    
    HoverTrue --> PushCursor
    HoverTrue --> Opacity
    HoverFalse --> PopCursor
    HoverFalse --> Opacity
    
    Icon --> OnTap
    OnTap --> Activate
```

**Behavior:**
- **Hover**: Opacity reduces to 70%, cursor changes to pointing hand
- **Click**: Invokes `onAppActivate()` callback, which typically calls `NSWorkspace.shared.launchApplication()` with the app's bundle identifier

This provides a quick way to switch to an app from the volume control interface.

**Sources:** [FineTune/Views/Rows/AppRow.swift:86-102]()

---

## Data Flow Summary

The complete callback flow from `AppRow` to parent components:

```mermaid
graph LR
    subgraph "AppRow User Actions"
        IconClick["Icon Click"]
        VolumeSlider["Volume Slider Drag"]
        MuteButton["Mute Button Click"]
        DevicePicker["Device Selection"]
        EQSlider["EQ Slider Adjustment"]
        EQPreset["EQ Preset Selection"]
        EQToggleBtn["EQ Toggle Button"]
    end
    
    subgraph "Callbacks"
        OnAppActivate["onAppActivate()"]
        OnVolumeChange["onVolumeChange(Float)"]
        OnMuteChange["onMuteChange(Bool)"]
        OnDeviceSelected["onDeviceSelected(String)"]
        OnEQChange["onEQChange(EQSettings)"]
        OnEQToggle["onEQToggle()"]
    end
    
    subgraph "MenuBarPopupView"
        MBPV["MenuBarPopupView"]
    end
    
    subgraph "AudioEngine"
        SetVolume["setVolume(app:volume:)"]
        SetMute["setMute(app:muted:)"]
        SetDevice["setDevice(app:deviceUID:)"]
        SetEQ["setEQSettings(app:settings:)"]
    end
    
    IconClick --> OnAppActivate
    VolumeSlider --> OnVolumeChange
    MuteButton --> OnMuteChange
    DevicePicker --> OnDeviceSelected
    EQSlider --> OnEQChange
    EQPreset --> OnEQChange
    EQToggleBtn --> OnEQToggle
    
    OnAppActivate --> MBPV
    OnVolumeChange --> MBPV
    OnMuteChange --> MBPV
    OnDeviceSelected --> MBPV
    OnEQChange --> MBPV
    OnEQToggle --> MBPV
    
    MBPV --> SetVolume
    MBPV --> SetMute
    MBPV --> SetDevice
    MBPV --> SetEQ
```

All callbacks flow upward through `MenuBarPopupView` to `AudioEngine`, which:
1. Updates its internal state
2. Applies changes to the corresponding `ProcessTapController`
3. Persists settings via `SettingsManager`
4. Triggers `@Observable` updates that flow back down to UI

**Sources:** [FineTune/Views/Rows/AppRow.swift:14-21](), [FineTune/Views/Rows/AppRow.swift:54-60]()

---

## State Synchronization Patterns

### Unidirectional vs Bidirectional Flow

The component uses different synchronization strategies for different controls:

| Control | Pattern | Reason |
|---------|---------|--------|
| Volume Slider | Bidirectional with edit guard | Prevents fight during user drag |
| Mute State | Unidirectional (prop-driven) | No local state, always reflects external |
| EQ Settings | Dual-state (local + prop) | Enables immediate UI feedback |
| Device Selection | Unidirectional (prop-driven) | Selected device is pure parent state |
| EQ Expansion | Unidirectional (prop-driven) | Expansion state managed by parent |

### Edit State Protection

The volume slider uses `@State isEditing` to prevent synchronization conflicts:

```
Volume sync protection:
1. User starts drag → isEditing = true
2. Slider moves → onVolumeChange called → parent updates
3. Parent state change triggers .onChange(of: volume)
4. Guard: if isEditing { return } → blocked
5. User releases → isEditing = false
6. Subsequent external changes now sync normally
```

Without this protection, external updates (e.g., from another UI element or persistence restoration) would fight with user drag, causing jitter.

**Sources:** [FineTune/Views/Rows/AppRow.swift:24](), [FineTune/Views/Rows/AppRow.swift:130-132](), [FineTune/Views/Rows/AppRow.swift:205-209]()

---

# Page: EQ Interface

# EQ Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FineTune/Views/Components/EQPresetPicker.swift](FineTune/Views/Components/EQPresetPicker.swift)
- [FineTune/Views/EQPanelView.swift](FineTune/Views/EQPanelView.swift)
- [FineTune/Views/EQSliderView.swift](FineTune/Views/EQSliderView.swift)

</details>



## Purpose and Scope

This document describes the user interface components that implement the 10-band graphic equalizer controls in FineTune. These components provide visual feedback and interactive controls for adjusting frequency band gains, selecting presets, and toggling EQ processing on/off. For the underlying audio processing and mathematics, see [EQ System](#3.3). For the broader application row context where the EQ panel appears, see [App Row Components](#5.3).

The EQ interface consists of three primary components:
- **EQPanelView**: Container component that orchestrates the EQ toggle, preset picker, and 10 frequency band sliders
- **EQSliderView**: Individual vertical slider for adjusting gain on a specific frequency band (-12 dB to +12 dB range)
- **EQPresetPicker**: Dropdown menu for selecting from 20 categorized presets

Sources: [FineTune/Views/EQPanelView.swift:1-100](), [FineTune/Views/EQSliderView.swift:1-142](), [FineTune/Views/Components/EQPresetPicker.swift:1-43]()

## Component Architecture

The EQ interface follows a nested component hierarchy with unidirectional data flow through SwiftUI bindings and callback closures.

```mermaid
graph TB
    subgraph AppRow["AppRowWithLevelPolling"]
        EQPanel["EQPanelView"]
        
        subgraph Panel["EQPanelView Components"]
            Toggle["Toggle isEnabled"]
            PresetPicker["EQPresetPicker"]
            SliderContainer["HStack spacing: 22"]
            
            subgraph Sliders["10 × EQSliderView"]
                Slider1["EQSliderView<br/>32 Hz"]
                Slider2["EQSliderView<br/>64 Hz"]
                SliderN["EQSliderView<br/>16k Hz"]
            end
        end
    end
    
    subgraph Data["Data Models"]
        EQSettings["EQSettings<br/>bandGains: [Float]<br/>isEnabled: Bool"]
        EQPreset["EQPreset<br/>20 presets<br/>5 categories"]
    end
    
    subgraph Callbacks["Callback Flow"]
        OnPresetSelected["onPresetSelected: EQPreset → Void"]
        OnSettingsChanged["onSettingsChanged: EQSettings → Void"]
    end
    
    EQPanel -->|"@Binding"| EQSettings
    Toggle -->|modifies| EQSettings
    PresetPicker -->|selects| EQPreset
    EQPreset -->|"generates"| EQSettings
    
    SliderContainer --> Slider1
    SliderContainer --> Slider2
    SliderContainer --> SliderN
    
    Slider1 -->|"Binding get/set"| EQSettings
    Slider2 -->|"Binding get/set"| EQSettings
    SliderN -->|"Binding get/set"| EQSettings
    
    PresetPicker -->|invokes| OnPresetSelected
    Toggle -->|invokes| OnSettingsChanged
    Slider1 -->|invokes| OnSettingsChanged
    Slider2 -->|invokes| OnSettingsChanged
    SliderN -->|invokes| OnSettingsChanged
    
    OnPresetSelected -->|flows to| AppRow
    OnSettingsChanged -->|flows to| AppRow
```

**Component Relationships**:
- `EQPanelView` receives a `@Binding<EQSettings>` from its parent (`AppRowWithLevelPolling`) and two callback closures
- `EQSliderView` receives a specialized `Binding` created via `Binding(get:set:)` that targets a specific index in `settings.bandGains`
- `EQPresetPicker` is passed the computed `currentPreset` value and invokes `onPresetSelected` when a new preset is chosen
- All modifications trigger the appropriate callbacks, which propagate changes upward to `AudioEngine`

Sources: [FineTune/Views/EQPanelView.swift:4-79](), [FineTune/Views/EQSliderView.swift:4-128](), [FineTune/Views/Components/EQPresetPicker.swift:4-32]()

## EQPanelView Structure

`EQPanelView` is the top-level container that layouts the EQ controls within a recessed background container.

### Layout Structure

```mermaid
graph TB
    VStack["VStack spacing: 12"]
    
    Header["HStack - Header Row"]
    ToggleGroup["HStack - EQ Toggle"]
    PresetGroup["HStack - Preset Picker"]
    
    SliderRow["HStack spacing: 22 - Sliders"]
    
    VStack --> Header
    VStack --> SliderRow
    
    Header --> ToggleGroup
    Header --> Spacer["Spacer"]
    Header --> PresetGroup
    
    ToggleGroup --> ToggleSwitch["Toggle isEnabled<br/>scaleEffect: 0.7"]
    ToggleGroup --> EQLabel["Text: EQ"]
    
    PresetGroup --> PresetLabel["Text: Preset"]
    PresetGroup --> PickerComponent["EQPresetPicker"]
    
    SliderRow --> S1["EQSliderView<br/>32 Hz"]
    SliderRow --> S2["EQSliderView<br/>64 Hz"]
    SliderRow --> S3["..."]
    SliderRow --> S10["EQSliderView<br/>16k Hz"]
```

### Properties and Callbacks

| Property | Type | Purpose |
|----------|------|---------|
| `settings` | `@Binding<EQSettings>` | Two-way binding to EQ configuration |
| `onPresetSelected` | `(EQPreset) -> Void` | Invoked when user selects a preset |
| `onSettingsChanged` | `(EQSettings) -> Void` | Invoked when settings are modified |
| `frequencyLabels` | `[String]` | Labels for the 10 frequency bands |
| `currentPreset` | `EQPreset?` | Computed property matching current `bandGains` to a known preset |

### Preset Detection

The `currentPreset` computed property [FineTune/Views/EQPanelView.swift:11-15]() iterates through all `EQPreset.allCases` to find a preset whose `bandGains` array exactly matches the current `settings.bandGains`. If no match is found (i.e., the user has manually adjusted sliders), it returns `nil`, causing the preset picker to display "Custom".

### Frame Constraints

Each `EQSliderView` is constrained to `width: 26, height: 100` [FineTune/Views/EQPanelView.swift:65](). The entire panel uses padding [FineTune/Views/EQPanelView.swift:69-76]() to create visual separation from the parent container. The header row uses `zIndex(1)` [FineTune/Views/EQPanelView.swift:50]() to ensure the preset dropdown renders above the sliders.

Sources: [FineTune/Views/EQPanelView.swift:1-100]()

## EQSliderView Implementation

`EQSliderView` is a custom vertical slider with visual elements including tick marks, center line (0 dB marker), thumb, and dynamic label display during drag.

### Visual Components

```mermaid
graph TB
    GeometryReader["GeometryReader"]
    
    Clear["Color.clear<br/>contentShape Rectangle<br/>DragGesture handler"]
    
    Overlay["overlay - Visual Elements"]
    
    TicksLeft["VStack - 5 tick marks<br/>LEFT side"]
    TicksRight["VStack - 5 tick marks<br/>RIGHT side"]
    Track["RoundedRectangle<br/>cornerRadius: 2<br/>trackWidth"]
    CenterLine["Rectangle<br/>0 dB unity marker<br/>height: 1.5"]
    Thumb["ZStack<br/>Circle: thumbBackground<br/>Circle: thumbDot 0.35×"]
    Label["Text: dB value<br/>if isDragging"]
    
    FreqLabel["VStack<br/>Text: frequency<br/>Text: Hz"]
    
    GeometryReader --> Clear
    Clear --> Overlay
    
    Overlay --> TicksLeft
    Overlay --> TicksRight
    Overlay --> Track
    Overlay --> CenterLine
    Overlay --> Thumb
    Overlay --> Label
    
    GeometryReader -.->|"below"| FreqLabel
```

### Dual State Management

`EQSliderView` maintains both a `@Binding var gain: Float` (external state) and a `@State private var localGain: Float` (internal state) to enable smooth visual updates during drag operations without blocking on external updates.

| State Variable | Scope | Purpose |
|----------------|-------|---------|
| `gain` | `@Binding` | Two-way binding to `EQSettings.bandGains[index]` |
| `localGain` | `@State` | Local copy for immediate visual feedback during drag |
| `isDragging` | `@State` | Controls visibility of dB label overlay |

**Synchronization Logic** [FineTune/Views/EQSliderView.swift:122-127]():
```
onAppear: localGain = gain
onChange(of: gain): localGain = newValue
```

During drag [FineTune/Views/EQSliderView.swift:37-49]():
1. `isDragging` is set to `true`
2. Touch position is mapped to padded travel range
3. Both `localGain` and `gain` are updated simultaneously
4. `onEnded` sets `isDragging` to `false`

### Coordinate Mapping

The slider uses a padded coordinate system to ensure the thumb doesn't clip at the edges:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `verticalPadding` | 8 points | Top/bottom padding for thumb travel |
| `trackWidth` | `DesignTokens.Dimensions.sliderTrackHeight` | Width of the visible track |
| `thumbSize` | `DesignTokens.Dimensions.sliderThumbSize` | Diameter of the thumb circle |
| `tickCount` | 5 | Number of horizontal tick marks per side |
| `tickGap` | 3 points | Spacing between track and ticks |

**Y-Position Calculation** [FineTune/Views/EQSliderView.swift:28-31]():
```
travelHeight = geo.size.height - (verticalPadding * 2)
normalizedGain = (localGain - range.lowerBound) / (range.upperBound - range.lowerBound)
thumbY = verticalPadding + travelHeight * (1 - normalizedGain)
```

The `(1 - normalizedGain)` inversion is necessary because SwiftUI's coordinate system has Y increasing downward, while gain increases upward.

### Visual Elements Positioning

**Tick Marks** [FineTune/Views/EQSliderView.swift:54-76](): Two `VStack` containers with equally spaced `Rectangle` elements, offset to the left and right of the track centerline.

**Center Line** [FineTune/Views/EQSliderView.swift:84-86](): A horizontal `Rectangle` with `height: 1.5` and `width: trackWidth + (tickGap + tickWidth) * 2`, spanning across both sets of tick marks to indicate the 0 dB unity position.

**Thumb** [FineTune/Views/EQSliderView.swift:89-98](): A knob-style design using nested circles—outer circle filled with `DesignTokens.Colors.thumbBackground`, inner circle (35% of thumb size) filled with `DesignTokens.Colors.thumbDot`, with a shadow for depth perception.

**Dynamic Label** [FineTune/Views/EQSliderView.swift:101-107](): Conditionally rendered above the thumb during drag, displaying formatted dB value with `+` prefix for positive gains and `-` for negative.

### Gain Formatting

The `formatGain` function [FineTune/Views/EQSliderView.swift:21-23]() formats gain values as `+XdB` or `-XdB` with zero decimal places, using `String(format:)` for consistent width.

Sources: [FineTune/Views/EQSliderView.swift:1-142]()

## EQPresetPicker Component

`EQPresetPicker` wraps the generic `GroupedDropdownMenu` component to present the 20 EQ presets organized by category.

### Preset Organization

The picker uses `EQPreset.Category.allCases` to define sections and `EQPreset.presets(for:)` to retrieve presets for each category [FineTune/Views/Components/EQPresetPicker.swift:10-11]().

| Category | Example Presets |
|----------|----------------|
| Music Genre | Rock, Jazz, Classical, Electronic, Hip Hop |
| Audio Type | Podcast, Audiobook |
| Enhancement | Bass Boost, Treble Boost, Vocal Clarity |
| (etc.) | (20 total presets across 5 categories) |

### Configuration Parameters

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `maxHeight` | 280 | Maximum popover height before scrolling |
| `width` | 100 | Width of the button showing selected preset |
| `popoverWidth` | 150 | Width of the dropdown popover |

### Selection Display

**Button Content** [FineTune/Views/Components/EQPresetPicker.swift:18-20](): Displays `selected?.name ?? "Custom"`, showing "Custom" when `selectedPreset` is `nil` (indicating manual adjustments).

**Item Content** [FineTune/Views/Components/EQPresetPicker.swift:20-30](): Each preset item is rendered with its name and a checkmark (`systemName: "checkmark"`) when `isSelected` is true.

### Interaction Flow

```mermaid
sequenceDiagram
    participant User
    participant Picker as EQPresetPicker
    participant Dropdown as GroupedDropdownMenu
    participant Panel as EQPanelView
    participant Callback as onPresetSelected
    
    User->>Picker: Click preset button
    Picker->>Dropdown: Show popover
    Dropdown->>User: Display categorized presets
    User->>Dropdown: Select preset
    Dropdown->>Picker: Return selected preset
    Picker->>Callback: onPresetSelected(preset)
    Callback->>Panel: Update settings.bandGains
    Panel->>Panel: Trigger onSettingsChanged
```

Sources: [FineTune/Views/Components/EQPresetPicker.swift:1-43]()

## State Flow and Synchronization

The EQ interface maintains state synchronization across multiple layers through a combination of SwiftUI bindings and callback closures.

### Data Flow Diagram

```mermaid
graph LR
    subgraph UI["UI Layer"]
        EQPanel["EQPanelView"]
        Sliders["10 × EQSliderView"]
        Preset["EQPresetPicker"]
    end
    
    subgraph Callbacks["Callback Layer"]
        OnPreset["onPresetSelected"]
        OnChange["onSettingsChanged"]
    end
    
    subgraph Parent["Parent Component"]
        AppRow["AppRowWithLevelPolling"]
    end
    
    subgraph Engine["Audio Engine"]
        AudioEngine["AudioEngine.setEQSettings"]
        PTC["ProcessTapController"]
        EQProc["EQProcessor"]
    end
    
    Preset -->|"invoke"| OnPreset
    Sliders -->|"modify binding"| EQPanel
    EQPanel -->|"invoke"| OnChange
    
    OnPreset -->|"closure"| AppRow
    OnChange -->|"closure"| AppRow
    
    AppRow -->|"audioEngine.setEQSettings"| AudioEngine
    AudioEngine -->|"find tap"| PTC
    PTC -->|"updateSettings"| EQProc
    
    EQProc -.->|"atomic swap"| EQProc
```

### Binding Chain

The binding chain for slider adjustments [FineTune/Views/EQPanelView.swift:57-63]():

```
EQSliderView.gain ← Binding(
    get: { settings.bandGains[index] },
    set: { newValue in
        settings.bandGains[index] = newValue
        onSettingsChanged(settings)
    }
)
```

This specialized binding:
1. Reads from the appropriate `bandGains` array index
2. Writes to that index when the slider changes
3. Invokes `onSettingsChanged` callback to propagate the change upward

### Preset Selection Flow

When a preset is selected [FineTune/Views/Components/EQPresetPicker.swift:17]():

1. `onPresetSelected(preset)` is invoked
2. Parent component (via `AppRowWithLevelPolling`) receives the preset
3. Parent updates `settings.bandGains = preset.settings.bandGains`
4. Binding propagates to `EQPanelView`
5. Individual `EQSliderView` instances receive updated values via their bindings
6. Each slider's `onChange(of: gain)` [FineTune/Views/EQSliderView.swift:125-127]() syncs `localGain`

### Toggle Interaction

The EQ enable/disable toggle [FineTune/Views/EQPanelView.swift:24-30]() uses a direct binding to `settings.isEnabled` with an `onChange` modifier that invokes `onSettingsChanged` to persist the state change.

Sources: [FineTune/Views/EQPanelView.swift:4-79](), [FineTune/Views/EQSliderView.swift:4-128](), [FineTune/Views/Components/EQPresetPicker.swift:4-32]()

## Visual Feedback System

The EQ interface provides real-time visual feedback during user interactions to communicate state changes and enhance usability.

### Slider Interaction Feedback

| State | Visual Indicator | Implementation |
|-------|-----------------|----------------|
| Idle | Thumb positioned at current gain | `thumbY = verticalPadding + travelHeight * (1 - normalizedGain)` |
| Dragging | dB value label appears above thumb | `if isDragging { Text(formatGain(localGain)) }` |
| Dragging | Smooth thumb movement | `localGain` updates immediately without waiting for binding propagation |
| Released | Label disappears | `onEnded { isDragging = false }` |

### Preset Selection Feedback

The `currentPreset` computed property [FineTune/Views/EQPanelView.swift:11-15]() provides visual feedback in the preset picker:
- When all `bandGains` match a known preset: Preset name is displayed
- When `bandGains` have been manually adjusted: "Custom" is displayed

This is calculated on every SwiftUI view update, ensuring the display remains synchronized with the actual slider positions.

### State Update Performance

**Local State Pattern**: `EQSliderView` uses `@State private var localGain` to provide immediate visual updates during drag gestures, avoiding the latency of:
1. Updating the binding
2. Propagating through callback chain
3. Persisting via `SettingsManager`
4. Returning via `onChange(of: gain)`

The dual-state approach [FineTune/Views/EQSliderView.swift:9-11]() ensures smooth 60fps interaction while maintaining synchronization with the authoritative state.

### Zero-Crossing Indicator

The center line [FineTune/Views/EQSliderView.swift:84-86]() provides a visual reference for the 0 dB unity gain position, using `DesignTokens.Colors.unityMarker` to distinguish it from the track and tick marks. This aids in quickly identifying whether a band is boosting or cutting.

### Typography and Spacing

Design tokens [FineTune/Views/EQSliderView.swift:14-15]() and [FineTune/Views/EQPanelView.swift:53]() ensure consistent visual styling:
- Slider spacing: 22 points between each slider
- Track width: `DesignTokens.Dimensions.sliderTrackHeight`
- Thumb size: `DesignTokens.Dimensions.sliderThumbSize`
- Frequency labels: `DesignTokens.Typography.eqLabel`
- Hz units: `DesignTokens.Typography.caption`

Sources: [FineTune/Views/EQSliderView.swift:1-142](), [FineTune/Views/EQPanelView.swift:1-100]()

## Integration Summary

The EQ interface components work together to provide a cohesive user experience:

1. **EQPanelView** serves as the orchestrator, managing layout and coordinating between the toggle, preset picker, and 10 sliders
2. **EQSliderView** provides individual band control with smooth visual feedback through dual-state management
3. **EQPresetPicker** offers quick access to professionally tuned EQ curves organized by category

All changes flow through callback closures to `AppRowWithLevelPolling`, which invokes `AudioEngine.setEQSettings` to apply changes to the audio processing layer. The interface maintains visual consistency through design tokens and provides immediate feedback during interaction while ensuring eventual consistency with persisted state.

Sources: [FineTune/Views/EQPanelView.swift:1-100](), [FineTune/Views/EQSliderView.swift:1-142](), [FineTune/Views/Components/EQPresetPicker.swift:1-43]()

---

# Page: Utility Components

# Utility Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FineTune/Views/Components/MuteButton.swift](FineTune/Views/Components/MuteButton.swift)
- [FineTune/Views/Components/PopoverHost.swift](FineTune/Views/Components/PopoverHost.swift)
- [FineTune/Views/Components/SectionHeader.swift](FineTune/Views/Components/SectionHeader.swift)
- [FineTune/Views/Components/VUMeter.swift](FineTune/Views/Components/VUMeter.swift)
- [FineTune/Views/DevicePickerView.swift](FineTune/Views/DevicePickerView.swift)
- [FineTune/Views/Previews/MockData.swift](FineTune/Views/Previews/MockData.swift)

</details>



This page documents reusable UI components that provide common functionality across FineTune's interface. These components are building blocks used in the main UI views, including VU meters for audio visualization, custom popovers for device selection, interactive buttons, and text formatting helpers.

For application-specific controls, see [App Row Components](#5.3). For volume sliders and device volume controls, see [Volume Controls](#5.2). For EQ-specific UI elements, see [EQ Interface](#5.4).

## Overview

FineTune's utility components are designed as self-contained, stateless (or minimally stateful) SwiftUI views that can be composed into larger interfaces. The primary utility components are:

| Component | Purpose | Key Features |
|-----------|---------|--------------|
| `VUMeter` | Audio level visualization | 8-bar display, peak hold, logarithmic dB scale |
| `PopoverHost` | Custom dropdown panels | NSPanel-based, child window relationship, click-outside dismissal |
| `DevicePickerView` | Audio device selection | Menu-based picker with icons, checkmarks for selection |
| `MuteButton` | Mute state toggle | Pulse animation, hover states, accessibility tooltips |
| `SectionHeader` | Section titles | Uppercase formatting, consistent spacing |

**Sources:** [FineTune/Views/Components/VUMeter.swift:1-195](), [FineTune/Views/Components/PopoverHost.swift:1-152](), [FineTune/Views/DevicePickerView.swift:1-66](), [FineTune/Views/Components/MuteButton.swift:1-104](), [FineTune/Views/Components/SectionHeader.swift:1-28]()

## VUMeter Component

### Architecture and Rendering

The `VUMeter` component provides real-time audio level visualization using an 8-bar vertical meter that implements professional audio metering standards (BBC PPM). The component displays current audio level with color-coded bars and maintains a decaying peak hold indicator.

```mermaid
graph TB
    subgraph "VUMeter Component"
        VU[VUMeter<br/>level: Float<br/>isMuted: Bool]
        
        subgraph "State Management"
            PeakLevel["@State peakLevel: Float"]
            PeakTimer["@State peakHoldTimer: Timer?"]
        end
        
        subgraph "Rendering Pipeline"
            HStack["HStack<br/>8 bars with spacing"]
            
            subgraph "Individual Bars"
                Bar0["VUMeterBar index=0<br/>-40dB threshold"]
                Bar1["VUMeterBar index=1<br/>-30dB threshold"]
                Bar2["VUMeterBar index=2<br/>-20dB threshold"]
                Bar7["VUMeterBar index=7<br/>0dB threshold"]
            end
        end
        
        subgraph "Peak Logic"
            OnChange["onChange(level)"]
            NewPeak{{"newLevel > peakLevel?"}}
            StartDecay["startPeakDecayTimer()"]
            HoldPeriod["Hold for 1.5s"]
            GradualDecay["Decay at 30fps<br/>-0.012 per frame"]
        end
    end
    
    VU --> PeakLevel
    VU --> PeakTimer
    VU --> HStack
    
    HStack --> Bar0
    HStack --> Bar1
    HStack --> Bar2
    HStack --> Bar7
    
    VU --> OnChange
    OnChange --> NewPeak
    NewPeak -->|Yes| StartDecay
    NewPeak -->|No| GradualDecay
    StartDecay --> HoldPeriod
    HoldPeriod --> GradualDecay
```

**Sources:** [FineTune/Views/Components/VUMeter.swift:1-70]()

### Logarithmic dB Scale

The VU meter uses logarithmic thresholds matching professional audio standards, converting dB values to linear amplitude for accurate level representation:

| Bar Index | dB Threshold | Linear Threshold (10^(dB/20)) | Color |
|-----------|--------------|-------------------------------|-------|
| 0 | -40 dB | 0.01 | Green |
| 1 | -30 dB | 0.0316 | Green |
| 2 | -20 dB | 0.1 | Green |
| 3 | -14 dB | 0.1995 | Green |
| 4 | -10 dB | 0.3162 | Yellow |
| 5 | -6 dB | 0.5012 | Yellow |
| 6 | -3 dB | 0.7079 | Orange |
| 7 | 0 dB | 1.0 | Red |

The threshold calculation is implemented in `VUMeterBar` at [FineTune/Views/Components/VUMeter.swift:85-89]():

```
private var threshold: Float {
    let db = Self.dbThresholds[min(index, Self.dbThresholds.count - 1)]
    return powf(10, db / 20)
}
```

**Sources:** [FineTune/Views/Components/VUMeter.swift:80-89]()

### Peak Hold and Decay Mechanism

The peak hold feature captures the maximum level and maintains it for 1.5 seconds before decaying at ~24dB over 2.8 seconds (BBC PPM standard). The decay runs at 30fps with a linear amplitude decay rate of 0.012 per frame.

```mermaid
sequenceDiagram
    participant Level as "Input Level"
    participant VU as "VUMeter"
    participant Timer as "Peak Timer"
    
    Level->>VU: level = 0.75 (new peak)
    VU->>VU: peakLevel = 0.75
    VU->>Timer: startPeakDecayTimer()
    Timer->>Timer: Wait 1.5s hold period
    
    Note over Timer: Hold period complete
    
    Timer->>Timer: Start 30fps decay loop
    
    loop Every 33ms
        Timer->>VU: peakLevel -= 0.012
        alt peakLevel > level
            Timer->>VU: Continue decay
        else peakLevel <= level
            Timer->>Timer: invalidate()
        end
    end
    
    Level->>VU: level = 0.85 (exceeds peak)
    VU->>VU: peakLevel = 0.85
    VU->>Timer: Restart from hold period
```

**Sources:** [FineTune/Views/Components/VUMeter.swift:28-69]()

### Mute State Handling

When `isMuted` is true, the VU meter displays bars in gray (`DesignTokens.Colors.vuMuted`) instead of the standard color gradient, visually indicating that the application is active but silenced. The level and peak tracking continue to operate normally, showing audio activity even when muted.

**Sources:** [FineTune/Views/Components/VUMeter.swift:8, 78, 112-115]()

## PopoverHost Component

### NSPanel-Based Architecture

`PopoverHost` implements custom dropdown panels using `NSPanel` with a borderless, non-activating style. Unlike standard SwiftUI popovers, this approach provides precise control over presentation, dismissal behavior, and visual appearance without the default arrow indicator.

```mermaid
graph TB
    subgraph "PopoverHost Structure"
        Host["PopoverHost<Content: View><br/>@Binding isPresented<br/>content: () -> Content"]
        
        subgraph "NSViewRepresentable"
            MakeView["makeNSView() → NSView"]
            UpdateView["updateNSView()<br/>Shows/hides panel"]
            Dismantle["dismantleNSView()<br/>Cleanup on removal"]
        end
        
        Coordinator["Coordinator<br/>Manages panel lifecycle"]
    end
    
    subgraph "Panel Management"
        Panel["NSPanel<br/>borderless, nonactivatingPanel"]
        HostingView["NSHostingView<Content>"]
        
        subgraph "Positioning"
            ParentFrame["Parent view frame"]
            ScreenFrame["Convert to screen coords"]
            PanelOrigin["Position below trigger<br/>y - height - 4px"]
        end
        
        ChildWindow["Child window relationship<br/>parent.addChildWindow()"]
    end
    
    subgraph "Event Handling"
        LocalMon["Local Event Monitor<br/>Clicks in app"]
        GlobalMon["Global Event Monitor<br/>Clicks outside app"]
        DeactivateObs["App Deactivate Observer<br/>NSApplication.didResignActiveNotification"]
        
        CheckClick{{"Click in panel<br/>or trigger?"}}
        Dismiss["dismissPanel()"]
    end
    
    Host --> MakeView
    Host --> UpdateView
    Host --> Dismantle
    Host --> Coordinator
    
    Coordinator --> Panel
    Panel --> HostingView
    Panel --> ParentFrame
    ParentFrame --> ScreenFrame
    ScreenFrame --> PanelOrigin
    Panel --> ChildWindow
    
    Coordinator --> LocalMon
    Coordinator --> GlobalMon
    Coordinator --> DeactivateObs
    
    LocalMon --> CheckClick
    GlobalMon --> Dismiss
    DeactivateObs --> Dismiss
    CheckClick -->|Outside both| Dismiss
    CheckClick -->|Inside| LocalMon
```

**Sources:** [FineTune/Views/Components/PopoverHost.swift:1-152]()

### Child Window Relationship

The critical design decision is establishing a parent-child window relationship at [FineTune/Views/Components/PopoverHost.swift:79]():

```
parentWindow.addChildWindow(panel, ordered: .above)
```

This relationship ensures that:
- The panel participates in the parent window's event stream
- The panel moves with the parent window
- The panel is properly ordered above the parent
- The panel dismisses when the parent window loses focus

**Sources:** [FineTune/Views/Components/PopoverHost.swift:78-81]()

### Dismissal Logic

The component implements three dismissal triggers with careful click-outside detection:

| Event Monitor | Scope | Dismissal Condition |
|---------------|-------|---------------------|
| Local Monitor | Clicks within FineTune | Outside panel AND outside trigger button |
| Global Monitor | Clicks in other apps | Always dismisses |
| App Deactivate Observer | App loses focus (Cmd+Tab, quit) | Always dismisses |

The local monitor at [FineTune/Views/Components/PopoverHost.swift:87-98]() checks both panel and trigger frames to prevent dismissal when clicking the trigger button itself, allowing proper toggle behavior:

```
let isInPanel = panel.frame.contains(mouseLocation)
let isInTrigger = triggerFrame.contains(mouseLocation)
if !isInPanel && !isInTrigger {
    self.dismissPanel()
}
```

**Sources:** [FineTune/Views/Components/PopoverHost.swift:86-112]()

### Resource Cleanup

The `dismissPanel()` method at [FineTune/Views/Components/PopoverHost.swift:115-137]() performs comprehensive cleanup:

1. Remove event monitors (local and global)
2. Remove notification observer
3. Remove child window relationship
4. Order panel out and nullify reference
5. Update binding state

The static `dismantleNSView` method ensures cleanup when the view is removed from the hierarchy (e.g., when an app row disappears from the list).

**Sources:** [FineTune/Views/Components/PopoverHost.swift:16-18, 115-137]()

## DevicePickerView Component

### Menu-Based Selection Interface

`DevicePickerView` provides a dropdown menu for selecting audio output devices, displaying device names with icons and checkmarks for the current selection. The component uses SwiftUI's `Menu` with a custom styled trigger button.

```mermaid
graph LR
    subgraph "DevicePickerView Props"
        Devices["devices: [AudioDevice]"]
        Selected["selectedDeviceUID: String"]
        Callback["onDeviceSelected: (String) -> Void"]
    end
    
    subgraph "Rendering"
        Lookup["Single O(1) lookup<br/>selectedDevice = devices.first"]
        Display["Display name & icon<br/>from selectedDevice"]
        
        Menu["Menu { }"]
        
        subgraph "Menu Items"
            ForEach["ForEach(devices)"]
            Button["Button { onDeviceSelected(uid) }"]
            Icon["Device icon or hifispeaker"]
            Checkmark["Checkmark if selected"]
        end
        
        Label["Menu Label: HStack"]
        Icon2["Device icon"]
        Name["Device name"]
        Chevron["chevron.up.chevron.down"]
        Background["RoundedRectangle .thinMaterial"]
    end
    
    Devices --> Lookup
    Selected --> Lookup
    Lookup --> Display
    
    Display --> Menu
    Menu --> ForEach
    ForEach --> Button
    Button --> Icon
    Button --> Checkmark
    
    Menu --> Label
    Label --> Icon2
    Label --> Name
    Label --> Chevron
    Label --> Background
```

**Sources:** [FineTune/Views/DevicePickerView.swift:1-66]()

### Optimized Device Lookup

The component performs a single device lookup per render at [FineTune/Views/DevicePickerView.swift:10-13]() and caches the result for both the label and the menu items:

```
let selectedDevice = devices.first { $0.uid == selectedDeviceUID }
let displayName = selectedDevice?.name ?? "Unknown Device"
let displayIcon = selectedDevice?.icon
```

This avoids multiple iterations over the device array within the SwiftUI body.

**Sources:** [FineTune/Views/DevicePickerView.swift:10-13]()

### Visual Design

The menu label at [FineTune/Views/DevicePickerView.swift:34-62]() uses a custom styled button with:

- **Device Icon**: Resized to 14×14 points, or system `hifispeaker` fallback
- **Device Name**: Caption font with single line truncation
- **Dropdown Indicator**: Small (9pt) `chevron.up.chevron.down` symbol
- **Background**: Thin material with rounded corners (uses `DesignTokens.Dimensions.buttonRadius`)
- **Border**: 0.5pt stroke using `DesignTokens.Colors.menuBorder`

Menu items at [FineTune/Views/DevicePickerView.swift:16-32]() display device icon, name, and a checkmark for the selected device.

**Sources:** [FineTune/Views/DevicePickerView.swift:16-62]()

## MuteButton Component

### Interactive States and Animation

`MuteButton` provides a toggle button for mute state with visual feedback through pulse animation, hover effects, and SF Symbol variants.

```mermaid
stateDiagram-v2
    [*] --> Unmuted
    Unmuted --> Muted: action()
    Muted --> Unmuted: action()
    
    state Unmuted {
        [*] --> Normal
        Normal --> Hovered: onHover(true)
        Hovered --> Normal: onHover(false)
        
        note right of Normal
            Symbol: speaker.wave.2.fill
            Color: interactiveDefault
        end note
        
        note right of Hovered
            Symbol: speaker.wave.2.fill
            Color: interactiveHover
        end note
    }
    
    state Muted {
        [*] --> MutedNormal
        MutedNormal --> MutedHovered: onHover(true)
        MutedHovered --> MutedNormal: onHover(false)
        
        note right of MutedNormal
            Symbol: speaker.slash.fill
            Color: mutedIndicator
        end note
        
        note right of MutedHovered
            Symbol: speaker.slash.fill
            Color: mutedIndicator
        end note
    }
    
    Unmuted --> Pulsing: onChange(isMuted)
    Muted --> Pulsing: onChange(isMuted)
    Pulsing --> Unmuted: 250ms delay
    Pulsing --> Muted: 250ms delay
    
    note right of Pulsing
        Scale: 1.1
        Spring animation
        Duration: 250ms
    end note
```

**Sources:** [FineTune/Views/Components/MuteButton.swift:1-61]()

### Pulse Animation on State Change

The pulse effect at [FineTune/Views/Components/MuteButton.swift:33-39]() triggers when `isMuted` changes, scaling the button to 1.1x for 250ms with a spring animation:

```
.onChange(of: isMuted) { _, _ in
    isPulsing = true
    DispatchQueue.main.asyncAfter(deadline: .now() + 0.25) {
        isPulsing = false
    }
}
```

The button uses hierarchical symbol rendering mode at [FineTune/Views/Components/MuteButton.swift:17]() for vibrancy support in the macOS menu bar environment.

**Sources:** [FineTune/Views/Components/MuteButton.swift:15-19, 31-39]()

### Press Feedback

The custom `MuteButtonPressStyle` at [FineTune/Views/Components/MuteButton.swift:54-60]() scales the button to 0.9x when pressed, with a spring animation providing tactile feedback:

```
.scaleEffect(configuration.isPressed ? 0.9 : 1.0)
.animation(.spring(response: 0.2, dampingFraction: 0.6), value: configuration.isPressed)
```

**Sources:** [FineTune/Views/Components/MuteButton.swift:54-60]()

### Accessibility

The button provides tooltips at [FineTune/Views/Components/MuteButton.swift:30]() that change based on state ("Mute" when unmuted, "Unmute" when muted) and ensures a minimum touch target of `DesignTokens.Dimensions.minTouchTarget` for accessibility.

**Sources:** [FineTune/Views/Components/MuteButton.swift:20-24, 30]()

## SectionHeader Component

The `SectionHeader` component provides consistent text formatting for section dividers throughout the interface. It applies uppercase styling with letter spacing through the `.sectionHeaderStyle()` view modifier defined in the design system.

**Implementation:**

[FineTune/Views/Components/SectionHeader.swift:6-13]()

```
struct SectionHeader: View {
    let title: String
    
    var body: some View {
        Text(title)
            .sectionHeaderStyle()
    }
}
```

This component is used to organize content in the menu bar popup, separating device controls from application controls.

**Sources:** [FineTune/Views/Components/SectionHeader.swift:1-28]()

## Component Integration

### Usage in Application Interface

The utility components integrate into the larger UI hierarchy:

```mermaid
graph TB
    subgraph "MenuBarPopupView (5.1)"
        MBPV["MenuBarPopupView"]
    end
    
    subgraph "Volume Controls (5.2)"
        DeviceRow["DeviceVolumeRowView"]
        AppVolRow["AppVolumeRowView"]
    end
    
    subgraph "App Row (5.3)"
        AppRow["AppRowWithLevelPolling"]
        EQButton["EQ expansion button"]
    end
    
    subgraph "Utility Components (5.5)"
        VU["VUMeter<br/>Real-time level display"]
        Mute["MuteButton<br/>Mute toggle"]
        Picker["DevicePickerView<br/>Device selection"]
        Popover["PopoverHost<br/>EQ panel container"]
        Header["SectionHeader<br/>Section dividers"]
    end
    
    MBPV --> Header
    MBPV --> DeviceRow
    MBPV --> AppRow
    
    DeviceRow --> Mute
    
    AppVolRow --> Mute
    
    AppRow --> VU
    AppRow --> Mute
    AppRow --> Picker
    AppRow --> EQButton
    
    EQButton --> Popover
```

**Sources:** All component files

### Design Tokens Integration

All utility components reference `DesignTokens` for consistent sizing, spacing, colors, and animations:

| Component | Design Token Usage |
|-----------|-------------------|
| `VUMeter` | `Dimensions.vuMeterWidth`, `vuMeterBarHeight`, `vuMeterBarSpacing`, `vuMeterBarCount`, `Timing.vuMeterPeakHold`, `Colors.vuGreen/Yellow/Orange/Red/Muted/Unlit`, `Animation.vuMeterLevel` |
| `MuteButton` | `Dimensions.minTouchTarget`, `Colors.mutedIndicator/interactiveDefault/interactiveHover`, `Animation.hover` |
| `DevicePickerView` | `Dimensions.buttonRadius`, `Colors.menuBorder` |
| `SectionHeader` | Applied via `.sectionHeaderStyle()` modifier |

This centralized design system ensures visual consistency and makes it easy to update the entire interface by modifying token values.

**Sources:** [FineTune/Views/Components/VUMeter.swift:13-16, 113-135](), [FineTune/Views/Components/MuteButton.swift:21-22, 32, 44-49](), [FineTune/Views/DevicePickerView.swift:55, 60]()

### Preview Infrastructure

All components include SwiftUI previews using `ComponentPreviewContainer` (defined elsewhere in the codebase) and `MockData` for sample content. The preview system at [FineTune/Views/Previews/MockData.swift:1-113]() provides:

- Sample `AudioApp` instances with icons and bundle IDs
- Sample `AudioDevice` instances with icons
- Sample volume and audio level values for VU meter testing
- Helper functions for random value generation

This allows rapid iteration and visual verification of component states without running the full application.

**Sources:** [FineTune/Views/Previews/MockData.swift:1-113](), [FineTune/Views/Components/VUMeter.swift:140-194](), [FineTune/Views/Components/MuteButton.swift:64-103]()

---

# Page: Application Lifecycle

# Application Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [FineTune/FineTuneApp.swift](FineTune/FineTuneApp.swift)

</details>



This document describes the complete lifecycle of the FineTune application, from initial launch through component initialization to graceful termination. It also covers the automated build and release process using GitHub Actions. For detailed information about specific components mentioned during initialization, see [AudioEngine](#3.1), [Settings & Persistence](#3.4), and [Monitoring Services](#4).

---

## Application Startup

### Entry Point and Initialization Sequence

The FineTune application uses SwiftUI's `@main` attribute to designate `FineTuneApp` as the entry point. The initialization follows a carefully ordered dependency chain to ensure components are available when needed.

```mermaid
sequenceDiagram
    participant System as "macOS System"
    participant App as "FineTuneApp"
    participant Settings as "SettingsManager"
    participant Engine as "AudioEngine"
    participant NotifCenter as "UNUserNotificationCenter"
    participant NSNotif as "NotificationCenter"

    System->>App: "Launch application"
    
    Note over App: "init() called"
    
    App->>Settings: "SettingsManager()"
    activate Settings
    Settings-->>App: "settings instance"
    deactivate Settings
    
    App->>Engine: "AudioEngine(settingsManager: settings)"
    activate Engine
    
    Note over Engine: "Creates VolumeState"
    Note over Engine: "Creates AudioProcessMonitor"
    Note over Engine: "Creates AudioDeviceMonitor"
    Note over Engine: "Creates DeviceVolumeMonitor"
    Note over Engine: "Task @MainActor async init"
    
    Engine-->>App: "engine instance"
    deactivate Engine
    
    App->>NotifCenter: "requestAuthorization(options: [.alert])"
    NotifCenter-->>App: "granted/error"
    
    App->>NSNotif: "addObserver(willTerminateNotification)"
    Note over App: "Registers termination handler"
    
    Note over App: "body computed, UI rendered"
    App->>System: "FluidMenuBarExtra shown"
```

**Initialization Order Rationale**

| Step | Component | Reason |
|------|-----------|--------|
| 1 | `SettingsManager` | Must exist before `AudioEngine` to provide persisted configuration |
| 2 | `AudioEngine` | Creates monitoring services and initializes asynchronously on `@MainActor` |
| 3 | Notification Authorization | Requested early but non-blocking; used for device disconnect alerts |
| 4 | Termination Observer | Ensures `flushSync()` called even if debounced saves pending |

Sources: [FineTune/FineTuneApp.swift:25-49]()

---

### Dependency Injection Pattern

The application uses constructor-based dependency injection to pass the `SettingsManager` instance through the component hierarchy:

```mermaid
graph TB
    App["FineTuneApp<br/>@main struct"]
    Settings["SettingsManager<br/>@Observable @MainActor"]
    Engine["AudioEngine<br/>@Observable @MainActor"]
    UI["MenuBarPopupView"]
    DVM["DeviceVolumeMonitor"]
    
    App -->|"creates first"| Settings
    App -->|"passes settings to"| Engine
    App -->|"passes engine to"| UI
    App -->|"passes engine.deviceVolumeMonitor to"| UI
    
    Engine -->|"owns reference"| Settings
    Engine -->|"owns reference"| DVM
    
    UI -->|"binds to via @Bindable"| Engine
    UI -->|"binds to via @Bindable"| DVM
```

The `AudioEngine` is stored as `@State private var audioEngine` [FineTune/FineTuneApp.swift:11](), making it a stable reference across view updates. The UI layer receives both the `AudioEngine` and its `DeviceVolumeMonitor` for binding [FineTune/FineTuneApp.swift:16-19]().

Sources: [FineTune/FineTuneApp.swift:11-28]()

---

### AudioEngine Asynchronous Initialization

When `AudioEngine` is constructed, it begins an asynchronous initialization sequence on the `@MainActor`:

```mermaid
flowchart TD
    Init["AudioEngine.init()"]
    
    VS["Create VolumeState"]
    APM["Create AudioProcessMonitor"]
    ADM["Create AudioDeviceMonitor"]
    DVM["Create DeviceVolumeMonitor"]
    
    Task["Task { @MainActor in ... }"]
    
    StartAPM["audioProcessMonitor.start()"]
    StartADM["audioDeviceMonitor.start()"]
    StartDVM["deviceVolumeMonitor.start()"]
    
    SetupCB["Setup callbacks:<br/>onVolumeChanged<br/>onMuteChanged<br/>onAppsChanged<br/>onDeviceDisconnected"]
    
    ApplySettings["applyPersistedSettings()"]
    
    Init --> VS
    VS --> APM
    APM --> ADM
    ADM --> DVM
    DVM --> Task
    
    Task --> StartAPM
    StartAPM --> StartADM
    StartADM --> StartDVM
    StartDVM --> SetupCB
    SetupCB --> ApplySettings
```

**Critical Ordering**: The device monitor must start before the volume monitor (`audioDeviceMonitor.start()` then `deviceVolumeMonitor.start()`) to prevent race conditions where the volume monitor attempts to query devices that haven't been discovered yet.

The `applyPersistedSettings()` method is called after all monitors are active. It iterates through currently active applications and applies saved configurations (volume, mute, device routing, EQ settings) by creating `ProcessTapController` instances.

Sources: Referenced from high-level architecture documentation and monitoring service initialization patterns.

---

### Settings Application on Startup

The `applyPersistedSettings()` method bridges persisted application-level settings to runtime process-level state:

```mermaid
flowchart TD
    Start["applyPersistedSettings()"]
    Loop["For each AudioApp in apps"]
    
    CheckApplied{"appliedPIDs.contains(app.pid)?"}
    LoadDevice["Load device routing from<br/>settingsManager.appDeviceRouting"]
    
    HasDevice{"Has saved device?"}
    EnsureTap["ensureTapExists(app, device)"]
    
    CreateTap["Create ProcessTapController"]
    LoadVol["Load volume/mute/EQ from<br/>settingsManager using app.bundleID"]
    
    ApplyVol["setVolume, setMute, setEQSettings"]
    MarkApplied["Add pid to appliedPIDs"]
    
    End["End"]
    
    Start --> Loop
    Loop --> CheckApplied
    CheckApplied -->|"Yes"| Loop
    CheckApplied -->|"No"| LoadDevice
    LoadDevice --> HasDevice
    HasDevice -->|"Yes"| EnsureTap
    HasDevice -->|"No"| Loop
    EnsureTap --> CreateTap
    CreateTap --> LoadVol
    LoadVol --> ApplyVol
    ApplyVol --> MarkApplied
    MarkApplied --> Loop
    Loop --> End
```

The `appliedPIDs` set tracks which processes have had their settings applied to prevent duplicate initialization. The dual-keyed architecture means settings are loaded by `bundleID` but applied to specific `pid` instances.

Sources: Referenced from state management documentation and AudioEngine initialization patterns.

---

## Runtime Phase

Once initialization completes, the application enters its runtime phase where it continuously monitors system state and responds to changes:

| Monitor | Triggers | Response |
|---------|----------|----------|
| `AudioProcessMonitor` | App launched/terminated | Create or destroy `ProcessTapController` via `onAppsChanged` callback |
| `AudioDeviceMonitor` | Device connected/disconnected | Update `outputDevices` array, trigger `onDeviceDisconnected` |
| `DeviceVolumeMonitor` | Volume/mute change on device | Update `AudioDevice.volume`/`isMuted`, propagate via `onVolumeChanged`/`onMuteChanged` |

The `AudioEngine` also performs periodic cleanup with a 500ms grace period, allowing applications that restart quickly to reuse their existing `ProcessTapController` rather than incurring the overhead of full teardown and recreation.

Sources: Referenced from monitoring services and AudioEngine management patterns.

---

## Application Termination

### Graceful Shutdown Sequence

When the user quits FineTune (Cmd+Q or Quit from menu bar) or macOS terminates the application, a registered observer ensures clean shutdown:

```mermaid
sequenceDiagram
    participant User
    participant System as "macOS System"
    participant NSNotif as "NotificationCenter"
    participant Observer as "Termination Observer"
    participant Settings as "SettingsManager"
    participant Engine as "AudioEngine"
    participant Taps as "ProcessTapController instances"
    
    User->>System: "Quit application"
    System->>NSNotif: "willTerminateNotification"
    NSNotif->>Observer: "Closure called with [settings] capture"
    
    Observer->>Settings: "flushSync()"
    activate Settings
    Note over Settings: "Write pending changes<br/>to settings.json"
    Settings-->>Observer: "Sync complete"
    deactivate Settings
    
    Note over System: "Application dealloc"
    System->>Engine: "deinit called (eventually)"
    
    Engine->>Taps: "Invalidate all taps"
    Note over Taps: "Stop audio processing<br/>Remove Core Audio listeners"
    
    System->>System: "Process exits"
```

**Critical: Settings Flush**

The termination observer is registered with a capture list containing the `SettingsManager` instance [FineTune/FineTuneApp.swift:42-48]():

```swift
NotificationCenter.default.addObserver(
    forName: NSApplication.willTerminateNotification,
    object: nil,
    queue: .main
) { [settings] _ in
    settings.flushSync()
}
```

This ensures that any debounced writes (which normally wait 500ms) are immediately written to disk, preventing data loss. Without this, volume/mute/EQ changes made in the last 500ms before quit would be lost.

Sources: [FineTune/FineTuneApp.swift:41-49]()

---

### Cleanup Responsibilities

| Component | Cleanup Action | Mechanism |
|-----------|---------------|-----------|
| `SettingsManager` | Flush pending writes to `settings.json` | `flushSync()` called by termination observer |
| `AudioEngine` | Stop monitors, invalidate all taps | `deinit` (automatic) |
| `ProcessTapController` | Stop audio processing, remove HAL listeners | `invalidate()` called by `AudioEngine` |
| `AudioDeviceMonitor` | Remove property listeners | `stop()` method |
| `DeviceVolumeMonitor` | Remove property listeners | `stop()` method |

The cleanup is designed to be fail-safe: if the application crashes, the most recent `settings.json` write (within the last 500ms) is already on disk, and no system-level resources are leaked since Core Audio automatically releases HAL resources when the process terminates.

Sources: Referenced from cleanup patterns in component documentation.

---

## Build and Release Workflow

### Automated Release Pipeline

FineTune uses GitHub Actions to automate the entire build, sign, notarize, and release process. The workflow is triggered on version tags (`v*`):

```mermaid
flowchart TD
    Push["Push tag: v1.2.3"]
    Checkout["Checkout code"]
    SetupXcode["Setup Xcode (latest stable)"]
    SetupNode["Setup Node.js 20"]
    InstallDeps["brew install graphicsmagick imagemagick"]
    
    ImportCert["Import Apple signing certificate"]
    UpdatePlist["Update ExportOptions.plist with Team ID"]
    
    BuildArchive["xcodebuild archive"]
    ExportArchive["xcodebuild -exportArchive"]
    VerifySign["codesign -dv verify"]
    
    CreateDMG["npx create-dmg"]
    SignDMG["codesign DMG with Developer ID"]
    
    NotarizeDMG["xcrun notarytool submit --wait"]
    StapleDMG["xcrun stapler staple"]
    ValidateStaple["xcrun stapler validate"]
    
    CreateRelease["Create GitHub Release with DMG"]
    
    Push --> Checkout
    Checkout --> SetupXcode
    SetupXcode --> SetupNode
    SetupNode --> InstallDeps
    InstallDeps --> ImportCert
    ImportCert --> UpdatePlist
    UpdatePlist --> BuildArchive
    BuildArchive --> ExportArchive
    ExportArchive --> VerifySign
    VerifySign --> CreateDMG
    CreateDMG --> SignDMG
    SignDMG --> NotarizeDMG
    NotarizeDMG --> StapleDMG
    StapleDMG --> ValidateStaple
    ValidateStaple --> CreateRelease
```

Sources: [.github/workflows/release.yml:1-142]()

---

### Certificate and Keychain Management

The workflow uses GitHub Secrets to securely manage Apple Developer certificates:

| Secret | Purpose |
|--------|---------|
| `APPLE_CERTIFICATE_BASE64` | Base64-encoded PKCS#12 certificate file |
| `APPLE_CERTIFICATE_PASSWORD` | Password for the PKCS#12 file |
| `KEYCHAIN_PASSWORD` | Password for temporary build keychain |
| `APPLE_TEAM_ID` | Developer Team ID for code signing |
| `CERT_IDENTITY` | "Developer ID Application: ..." identity string |
| `APPLE_ID` | Apple ID email for notarization |
| `APPLE_ID_PASSWORD` | App-specific password for notarization |

The certificate import process [.github/workflows/release.yml:31-62]():
1. Creates a temporary keychain (`$RUNNER_TEMP/build.keychain`)
2. Decodes and imports the certificate
3. Configures key partition list to allow `codesign` access
4. Prepends the keychain to the search list to ensure it's found first

Sources: [.github/workflows/release.yml:31-62]()

---

### Build and Export Process

The build process consists of two Xcode commands:

**Archive Step** [.github/workflows/release.yml:70-79]():
```bash
xcodebuild -project FineTune.xcodeproj \
  -scheme FineTune \
  -configuration Release \
  -archivePath build/FineTune.xcarchive \
  archive \
  DEVELOPMENT_TEAM="$APPLE_TEAM_ID"
```

**Export Step** [.github/workflows/release.yml:81-86]():
```bash
xcodebuild -exportArchive \
  -archivePath build/FineTune.xcarchive \
  -exportPath build/ \
  -exportOptionsPlist ExportOptions.plist
```

The `ExportOptions.plist` specifies the export method (`developer-id`) and signing configuration. The workflow dynamically injects the `APPLE_TEAM_ID` into this file before use [.github/workflows/release.yml:63-68]().

Sources: [.github/workflows/release.yml:70-90]()

---

### DMG Creation and Signing

The workflow creates a user-friendly DMG installer using the `create-dmg` npm package:

**DMG Creation** [.github/workflows/release.yml:91-105]():
- Runs `npx create-dmg build/FineTune.app build/ --overwrite`
- Automatically creates Applications folder symlink for drag-to-install
- Renames the output to include version from git tag: `FineTune-1.2.3.dmg`

**DMG Signing** [.github/workflows/release.yml:106-114]():
```bash
codesign --force --sign "$CERT_IDENTITY" "build/$DMG_NAME"
codesign -dv --verbose=2 "build/$DMG_NAME"
```

The DMG itself must be signed with the Developer ID to pass Gatekeeper on macOS systems where users have downloaded it from the internet.

Sources: [.github/workflows/release.yml:91-114]()

---

### Notarization and Stapling

Apple notarization is required for distribution outside the Mac App Store:

**Notarization Submission** [.github/workflows/release.yml:116-134]():
```bash
xcrun notarytool submit "build/$DMG_NAME" \
  --apple-id "$APPLE_ID" \
  --password "$APPLE_ID_PASSWORD" \
  --team-id "$APPLE_TEAM_ID" \
  --wait
```

The `--wait` flag makes the command synchronous, blocking until Apple's notarization servers complete analysis (typically 1-5 minutes).

**Stapling** [.github/workflows/release.yml:129-133]():
```bash
xcrun stapler staple "build/$DMG_NAME"
xcrun stapler validate "build/$DMG_NAME"
```

Stapling attaches the notarization ticket to the DMG file itself, allowing it to be verified even on systems without internet connectivity.

Sources: [.github/workflows/release.yml:116-134]()

---

### GitHub Release Creation

The final step uploads the signed and notarized DMG to GitHub Releases:

```yaml
- name: Create GitHub Release
  uses: softprops/action-gh-release@v1
  with:
    files: build/FineTune-*.dmg
    generate_release_notes: true
  env:
    GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
```

The `generate_release_notes: true` option automatically creates release notes from commit messages and pull requests merged since the previous tag. The DMG is uploaded as a release asset, making it available for direct download.

Sources: [.github/workflows/release.yml:135-141]()

---

## Summary

The FineTune application lifecycle is characterized by:

1. **Ordered Initialization**: Dependency chain ensures components are available when needed
2. **Asynchronous AudioEngine Setup**: Non-blocking initialization on `@MainActor` with critical ordering of monitor startup
3. **Settings Application**: Bridges bundle-ID-based persistence to PID-based runtime state
4. **Graceful Termination**: Termination observer ensures debounced settings are flushed to disk
5. **Automated Release**: GitHub Actions workflow handles all aspects of building, signing, notarizing, and publishing distributable DMG files

This architecture ensures reliable startup, clean shutdown, and professional distribution of the macOS application.

---

# Page: Application Entry Point

# Application Entry Point

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [FineTune/FineTuneApp.swift](FineTune/FineTuneApp.swift)

</details>



## Purpose and Scope

This document describes the `FineTuneApp` entry point, which serves as the root of the application lifecycle. It covers the initialization sequence, dependency injection patterns, user notification authorization, and termination handling that ensures data integrity on application exit.

For information about the internal initialization of `AudioEngine` and its monitoring services, see [AudioEngine](#3.1). For details about the menu bar user interface that is constructed during startup, see [Menu Bar Interface](#5.1).

---

## Entry Point Structure

The application entry point is defined in [FineTune/FineTuneApp.swift:9-10]() as a SwiftUI `App` struct decorated with the `@main` attribute. This struct conforms to the `App` protocol and defines the application's scene hierarchy.

```mermaid
graph TB
    Main["@main FineTuneApp"]
    Body["body: some Scene"]
    MenuBar["FluidMenuBarExtra"]
    Settings["Settings { EmptyView() }"]
    
    State1["@State audioEngine: AudioEngine"]
    State2["@State showMenuBarExtra: Bool = true"]
    
    Main -->|contains| State1
    Main -->|contains| State2
    Main -->|defines| Body
    
    Body -->|creates| MenuBar
    Body -->|creates| Settings
    
    MenuBar -->|binds $showMenuBarExtra| State2
    MenuBar -->|passes| State1
    MenuBar -->|instantiates| PopupView["MenuBarPopupView"]
    
    PopupView -->|receives| State1
    PopupView -->|receives| DVM["audioEngine.deviceVolumeMonitor"]
```

**Sources:** [FineTune/FineTuneApp.swift:9-23]()

---

## State Management

The entry point maintains two `@State` properties:

| Property | Type | Purpose |
|----------|------|---------|
| `audioEngine` | `AudioEngine` | Central orchestrator for all audio processing functionality |
| `showMenuBarExtra` | `Bool` | Controls visibility of the menu bar extra (always `true`) |

The `audioEngine` is injected into `MenuBarPopupView` along with its `deviceVolumeMonitor` property, establishing the data flow for the entire UI layer.

**Sources:** [FineTune/FineTuneApp.swift:11-12]()

---

## Initialization Sequence

The initialization sequence follows a strict dependency order to prevent race conditions and ensure proper component startup. The `init()` method at [FineTune/FineTuneApp.swift:25-49]() orchestrates this process.

### Initialization Flow Diagram

```mermaid
sequenceDiagram
    participant System as "macOS Runtime"
    participant App as "FineTuneApp.init()"
    participant SM as "SettingsManager()"
    participant Engine as "AudioEngine(settingsManager:)"
    participant UNC as "UNUserNotificationCenter"
    participant NC as "NotificationCenter"
    
    System->>App: Launch application
    
    rect rgb(240, 240, 240)
        Note over App,SM: Phase 1: Settings Initialization
        App->>SM: Create SettingsManager()
        SM-->>App: Return settings instance
    end
    
    rect rgb(240, 240, 240)
        Note over App,Engine: Phase 2: Audio Engine Creation
        App->>Engine: AudioEngine(settingsManager: settings)
        Note over Engine: Creates VolumeState<br/>Creates monitors (APM, ADM, DVM)<br/>Starts async initialization task
        Engine-->>App: Return engine instance
        App->>App: _audioEngine = State(initialValue: engine)
    end
    
    rect rgb(240, 240, 240)
        Note over App,UNC: Phase 3: Notification Authorization
        App->>UNC: requestAuthorization(options: [.alert])
        UNC-->>App: Async callback (granted, error)
        Note over App: Logs error if present<br/>Continues regardless
    end
    
    rect rgb(240, 240, 240)
        Note over App,NC: Phase 4: Termination Observer
        App->>NC: addObserver(willTerminateNotification)
        Note over App: Captures [settings] in closure
        NC-->>App: Observer registered
    end
    
    App-->>System: Initialization complete
```

**Sources:** [FineTune/FineTuneApp.swift:25-49]()

---

## Component Creation Order

The initialization order is critical for preventing race conditions and ensuring proper service startup:

### 1. SettingsManager Creation

```swift
let settings = SettingsManager()
```

Created first at [FineTune/FineTuneApp.swift:26](). This component loads persisted settings from `settings.json` and must exist before `AudioEngine` initializes, as the engine needs access to saved device routing, volumes, mute states, and EQ configurations.

### 2. AudioEngine Initialization

```swift
let engine = AudioEngine(settingsManager: settings)
_audioEngine = State(initialValue: engine)
```

Created at [FineTune/FineTuneApp.swift:27-28](). The `AudioEngine` receives the `SettingsManager` instance via dependency injection. Internally, `AudioEngine` performs its own initialization sequence:

- Creates `VolumeState` for runtime state tracking
- Instantiates `AudioProcessMonitor`, `AudioDeviceMonitor`, and `DeviceVolumeMonitor`
- Launches an async `Task` on `@MainActor` to start monitors in order
- Applies persisted settings to active applications

The comment at [FineTune/FineTuneApp.swift:30-31]() explicitly notes that `DeviceVolumeMonitor` is created and started inside `AudioEngine` to ensure proper initialization order, where `AudioDeviceMonitor.start()` completes before `DeviceVolumeMonitor.start()`.

### 3. State Wrapper Assignment

The `AudioEngine` instance is wrapped in a SwiftUI `State` property wrapper using the initialization syntax `_audioEngine = State(initialValue: engine)`. This enables SwiftUI's change tracking and UI update mechanism.

**Sources:** [FineTune/FineTuneApp.swift:26-31]()

---

## Notification Authorization

The application requests user notification authorization at [FineTune/FineTuneApp.swift:33-39]() for displaying device disconnect alerts when a user's selected audio output device becomes unavailable.

```mermaid
graph LR
    App["FineTuneApp.init()"]
    UNC["UNUserNotificationCenter.current()"]
    Auth["requestAuthorization(options: [.alert])"]
    Callback["Async Completion Handler"]
    Logger["Logger.error()"]
    
    App -->|calls| UNC
    UNC -->|invokes| Auth
    Auth -->|async callback| Callback
    Callback -->|if error exists| Logger
    Callback -->|continues regardless| Continue["Application Continues"]
    
    Note1["Options: [.alert]<br/>Requests banner/alert permission"]
    Note2["If not granted, notifications<br/>silently fail - acceptable behavior"]
```

### Authorization Behavior

| Outcome | Application Response |
|---------|---------------------|
| Granted | Device disconnect notifications display to user |
| Denied | Notifications silently fail; no impact on core functionality |
| Error | Error logged via `os.Logger`; application continues normally |

The authorization request is non-blocking and the application does not wait for the result. The comment at [FineTune/FineTuneApp.swift:38]() explicitly states that if authorization is not granted, notifications will silently not appear, which is considered acceptable behavior since notifications are informational rather than critical.

**Sources:** [FineTune/FineTuneApp.swift:33-39]()

---

## Termination Handling

A critical aspect of the entry point is ensuring data integrity on application exit. The termination observer is registered at [FineTune/FineTuneApp.swift:41-48]().

### Termination Sequence

```mermaid
sequenceDiagram
    participant User as "User/System"
    participant macOS as "macOS Runtime"
    participant NC as "NotificationCenter"
    participant Observer as "Termination Observer Closure"
    participant SM as "SettingsManager"
    participant Disk as "settings.json"
    
    User->>macOS: Quit application<br/>(Cmd+Q or system shutdown)
    macOS->>NC: Post NSApplication.willTerminateNotification
    NC->>Observer: Invoke registered closure
    
    rect rgb(240, 240, 240)
        Note over Observer,SM: Critical Section: Data Persistence
        Observer->>SM: flushSync()
        Note over SM: Cancel debounce timer<br/>Serialize state to JSON<br/>Write atomically to disk
        SM->>Disk: Write settings.json
        SM-->>Observer: Flush complete
    end
    
    Observer-->>NC: Observer complete
    NC-->>macOS: Notification processed
    macOS->>macOS: Terminate application
```

### Observer Implementation Details

The observer is registered using `NotificationCenter.default.addObserver(forName:object:queue:)` with the following characteristics:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `forName` | `NSApplication.willTerminateNotification` | Triggered when app is about to terminate |
| `object` | `nil` | Observes all notification sources |
| `queue` | `.main` | Ensures execution on main thread |
| Closure capture | `[settings]` | Weak capture of `SettingsManager` instance |

### Data Loss Prevention

The `flushSync()` call is essential because `SettingsManager` uses a 500ms debounce timer for writes (to avoid excessive disk I/O during rapid setting changes). Without this synchronous flush:

1. User makes setting changes (e.g., adjusts volume, changes device routing)
2. Changes are debounced and scheduled for write in 500ms
3. User quits application before timer fires
4. **Settings are lost without `flushSync()`**

The `flushSync()` method cancels any pending debounced writes and immediately serializes the current state to disk, ensuring no data loss.

**Sources:** [FineTune/FineTuneApp.swift:41-48]()

---

## Scene Construction

The `body` property at [FineTune/FineTuneApp.swift:14-23]() defines the application's scene hierarchy using SwiftUI's declarative syntax.

### Scene Hierarchy

```mermaid
graph TB
    Body["body: some Scene"]
    
    subgraph "Primary Scene"
        FME["FluidMenuBarExtra"]
        Title["title: 'FineTune'"]
        Image["image: 'MenuBarIcon'"]
        Binding["isInserted: $showMenuBarExtra"]
        Content["content closure"]
    end
    
    subgraph "Settings Scene"
        SettingsScene["Settings"]
        EmptyView["EmptyView()"]
    end
    
    subgraph "Content View"
        MBPV["MenuBarPopupView"]
        EngineParam["audioEngine: AudioEngine"]
        DVMParam["deviceVolumeMonitor: DeviceVolumeMonitor"]
    end
    
    Body --> FME
    Body --> SettingsScene
    
    FME -->|configures| Title
    FME -->|configures| Image
    FME -->|binds| Binding
    FME -->|creates| Content
    
    Content -->|instantiates| MBPV
    MBPV -->|receives| EngineParam
    MBPV -->|receives| DVMParam
    
    SettingsScene -->|displays| EmptyView
    
    Note1["FluidMenuBarExtra creates<br/>a menu bar item with popup"]
    Note2["Settings scene required by macOS<br/>but intentionally empty"]
```

### FluidMenuBarExtra Configuration

The application uses the `FluidMenuBarExtra` third-party component (instead of SwiftUI's native `MenuBarExtra`) to create the menu bar interface. Configuration parameters:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| Title | `"FineTune"` | Accessibility label (not displayed) |
| Image | `"MenuBarIcon"` | Asset catalog image for menu bar icon |
| `isInserted` | `$showMenuBarExtra` | Binding controls visibility (always `true`) |
| Content | Closure returning `MenuBarPopupView` | View displayed when menu bar item clicked |

### MenuBarPopupView Dependency Injection

The `MenuBarPopupView` receives two dependencies:

1. **`audioEngine: AudioEngine`** - Provides access to all audio control functionality
2. **`deviceVolumeMonitor: DeviceVolumeMonitor`** - Direct access to device volume monitoring (also accessible via `audioEngine.deviceVolumeMonitor`)

This dual injection pattern allows the UI to observe both `AudioEngine` and `DeviceVolumeMonitor` independently, optimizing SwiftUI's change tracking and minimizing unnecessary recomputations.

### Settings Scene

A minimal `Settings` scene is defined at [FineTune/FineTuneApp.swift:22]() containing only `EmptyView()`. This scene is required by the macOS application architecture but intentionally left empty, as FineTune does not provide a traditional settings window—all configuration occurs through the menu bar interface.

**Sources:** [FineTune/FineTuneApp.swift:14-23]()

---

## Initialization Order Summary

The complete initialization sequence can be summarized as:

```mermaid
graph TD
    Start["Application Launch<br/>@main FineTuneApp"]
    
    Step1["1. Create SettingsManager<br/>Load settings.json"]
    Step2["2. Create AudioEngine<br/>Pass SettingsManager reference"]
    Step3["3. Wrap AudioEngine in @State<br/>Enable SwiftUI tracking"]
    Step4["4. Request UNUserNotificationCenter<br/>authorization for alerts"]
    Step5["5. Register NSApplication<br/>willTerminateNotification observer"]
    Step6["6. Construct body property<br/>Define scene hierarchy"]
    
    Start --> Step1
    Step1 --> Step2
    Step2 --> Step3
    Step3 --> Step4
    Step4 --> Step5
    Step5 --> Step6
    
    Step6 --> Runtime["Runtime:<br/>UI displays, monitors active,<br/>audio processing running"]
    
    Runtime --> Termination["User quits application"]
    Termination --> Observer["Termination observer fires"]
    Observer --> Flush["flushSync() called"]
    Flush --> Exit["Application terminates"]
    
    Note1["AudioEngine internally starts<br/>AudioProcessMonitor,<br/>AudioDeviceMonitor,<br/>DeviceVolumeMonitor"]
    
    style Step1 fill:#f9f9f9
    style Step2 fill:#f9f9f9
    style Step3 fill:#f9f9f9
    style Step4 fill:#f9f9f9
    style Step5 fill:#f9f9f9
    style Flush fill:#ffcccc
```

This initialization order ensures:

1. **Settings availability** - `SettingsManager` exists before any component needs to read persisted state
2. **Proper monitor startup** - `AudioEngine` controls monitor initialization order internally
3. **UI reactivity** - `@State` wrapper enables SwiftUI's observation system
4. **User notifications** - Authorization requested early but non-blocking
5. **Data integrity** - Termination observer guarantees settings persist on exit

**Sources:** [FineTune/FineTuneApp.swift:25-49]()

---

## Error Handling

The entry point implements minimal error handling, as initialization failures are not recoverable:

| Component | Error Handling | Behavior |
|-----------|----------------|----------|
| `SettingsManager()` | No explicit handling | Initializes with empty state if load fails |
| `AudioEngine()` | No explicit handling | Initialization cannot fail; monitors start asynchronously |
| `UNUserNotificationCenter` | Logs errors via `Logger` | Application continues if authorization fails |
| Termination observer | No error handling | `flushSync()` failures are silent (rare) |

The philosophy is that if core components fail to initialize, the application cannot provide useful functionality and should fail gracefully (allowing macOS to handle the crash). Non-critical features like notifications degrade gracefully.

**Sources:** [FineTune/FineTuneApp.swift:25-49]()

---

# Page: Build & Release

# Build & Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [FineTune/FineTuneApp.swift](FineTune/FineTuneApp.swift)

</details>



## Purpose and Scope

This document describes the automated build and release pipeline for FineTune, implemented as a GitHub Actions workflow. The pipeline handles building the macOS application, code signing, notarization through Apple's notary service, DMG installer creation, and GitHub release publication. The entire process is triggered by pushing version tags and runs on GitHub-hosted macOS runners.

For information about the application's initialization and startup sequence, see [Application Entry Point](#6.1).

## Release Workflow Overview

The release process is fully automated through a GitHub Actions workflow defined in [.github/workflows/release.yml:1-142](). The workflow executes on GitHub-hosted macOS runners and produces a signed, notarized DMG installer that is published as a GitHub release.

```mermaid
flowchart TD
    Tag["Push tag<br/>v*"] --> Trigger["Workflow trigger<br/>on.push.tags"]
    Trigger --> Setup["Environment Setup<br/>macos-26 runner"]
    
    Setup --> Checkout["actions/checkout@v4<br/>Clone repository"]
    Checkout --> XcodeSetup["setup-xcode@v1<br/>Install Xcode latest-stable"]
    XcodeSetup --> NodeSetup["setup-node@v4<br/>Node.js 20 for create-dmg"]
    NodeSetup --> BrewDeps["brew install<br/>graphicsmagick imagemagick"]
    
    BrewDeps --> CertImport["Import Certificate<br/>security create-keychain<br/>security import"]
    CertImport --> TeamID["Update ExportOptions.plist<br/>sed TEAM_ID_PLACEHOLDER"]
    
    TeamID --> Build["xcodebuild archive<br/>-scheme FineTune<br/>-configuration Release"]
    Build --> Export["xcodebuild -exportArchive<br/>-exportOptionsPlist ExportOptions.plist"]
    Export --> VerifyApp["codesign -dv<br/>Verify app signature"]
    
    VerifyApp --> CreateDMG["npx create-dmg<br/>build/FineTune.app"]
    CreateDMG --> RenameDMG["Rename to<br/>FineTune-VERSION.dmg"]
    RenameDMG --> SignDMG["codesign --sign<br/>Sign DMG with Developer ID"]
    
    SignDMG --> NotarizeSubmit["xcrun notarytool submit<br/>--wait"]
    NotarizeSubmit --> Staple["xcrun stapler staple<br/>Attach notarization ticket"]
    Staple --> ValidateStaple["xcrun stapler validate<br/>Verify ticket"]
    
    ValidateStaple --> GHRelease["action-gh-release@v1<br/>Create GitHub Release"]
    GHRelease --> Published["Release Published<br/>DMG downloadable"]
```

**Sources:** [.github/workflows/release.yml:1-142]()

## Workflow Trigger and Environment

The workflow is triggered when a tag matching the pattern `v*` is pushed to the repository:

```yaml
on:
  push:
    tags:
      - 'v*'
```

The workflow runs on GitHub's `macos-26` runner with `contents: write` permissions to create releases:

| Configuration | Value | Purpose |
|---------------|-------|---------|
| Runner | `macos-26` | macOS environment for Xcode builds |
| Permissions | `contents: write` | Allows creating GitHub releases |
| Xcode Version | `latest-stable` | Ensures current toolchain |
| Node.js Version | `20` | Required for `create-dmg` tool |

**Sources:** [.github/workflows/release.yml:9-21]()

## Certificate Import and Keychain Setup

The workflow imports an Apple Developer ID certificate into a temporary keychain for code signing. This step is critical for producing signed binaries that macOS Gatekeeper will accept.

```mermaid
flowchart LR
    subgraph "GitHub Secrets"
        SecretCert["APPLE_CERTIFICATE_BASE64<br/>P12 certificate"]
        SecretPass["APPLE_CERTIFICATE_PASSWORD<br/>P12 password"]
        KeychainPass["KEYCHAIN_PASSWORD<br/>Temporary keychain password"]
    end
    
    subgraph "Certificate Import Process"
        Decode["base64 --decode<br/>certificate.p12"]
        CreateKeychain["security create-keychain<br/>build.keychain"]
        UnlockKeychain["security unlock-keychain<br/>-p KEYCHAIN_PASSWORD"]
        ImportCert["security import<br/>-P CERTIFICATE_PASSWORD<br/>-k build.keychain"]
        SetPartition["security set-key-partition-list<br/>Allow codesign access"]
        AddToList["security list-keychain<br/>Prepend to search list"]
        Verify["security find-identity<br/>Verify certificate available"]
    end
    
    SecretCert --> Decode
    SecretPass --> ImportCert
    KeychainPass --> CreateKeychain
    KeychainPass --> UnlockKeychain
    
    Decode --> CreateKeychain
    CreateKeychain --> UnlockKeychain
    UnlockKeychain --> ImportCert
    ImportCert --> SetPartition
    SetPartition --> AddToList
    AddToList --> Verify
```

The keychain is configured with the following settings:

- **Path:** `$RUNNER_TEMP/build.keychain` (temporary location)
- **Timeout:** 21600 seconds (6 hours) - [.github/workflows/release.yml:44]()
- **Partition List:** `apple-tool:,apple:,codesign:` - allows `codesign` to access the key without prompting - [.github/workflows/release.yml:54-55]()

The keychain is prepended to the user's search list to ensure it's found first during signing operations - [.github/workflows/release.yml:58]().

**Sources:** [.github/workflows/release.yml:31-61]()

## Build and Archive Process

The build process uses `xcodebuild` to create a signed archive of the application.

### ExportOptions Configuration

Before building, the workflow updates `ExportOptions.plist` to inject the Apple Team ID:

```bash
sed -i '' "s/TEAM_ID_PLACEHOLDER/$APPLE_TEAM_ID/g" ExportOptions.plist
```

This ensures the exported application is associated with the correct developer account.

**Sources:** [.github/workflows/release.yml:63-68]()

### Archive Creation

The archive step compiles the application in Release configuration and signs it with the Developer ID certificate:

```bash
xcodebuild -project FineTune.xcodeproj \
  -scheme FineTune \
  -configuration Release \
  -archivePath build/FineTune.xcarchive \
  archive \
  DEVELOPMENT_TEAM="$APPLE_TEAM_ID"
```

**Key parameters:**
- **Project:** `FineTune.xcodeproj` - Xcode project file
- **Scheme:** `FineTune` - build scheme
- **Configuration:** `Release` - optimized build
- **Archive Path:** `build/FineTune.xcarchive` - output location
- **Development Team:** Injected from `APPLE_TEAM_ID` secret

**Sources:** [.github/workflows/release.yml:70-79]()

### Export and Verification

The archive is exported to a standalone `.app` bundle:

```bash
xcodebuild -exportArchive \
  -archivePath build/FineTune.xcarchive \
  -exportPath build/ \
  -exportOptionsPlist ExportOptions.plist
```

The exported application is verified using `codesign`:

```bash
codesign -dv --verbose=4 build/FineTune.app
```

This displays the signing certificate details and confirms the signature is valid.

**Sources:** [.github/workflows/release.yml:81-89]()

## DMG Creation and Signing

### DMG Generation

The workflow uses the `create-dmg` npm package to generate a user-friendly DMG installer with:
- Application icon
- Applications folder symlink for drag-and-drop installation
- Custom window size and background

```bash
npx create-dmg build/FineTune.app build/ --overwrite || true
```

The `|| true` ensures the step doesn't fail if `create-dmg` returns a non-zero exit code (which can happen even on success).

**Sources:** [.github/workflows/release.yml:92-94]()

### Versioned Naming

The DMG is renamed to include the version number extracted from the git tag:

```bash
VERSION=${GITHUB_REF_NAME#v}           # Remove 'v' prefix
DMG_NAME="FineTune-${VERSION}.dmg"     # e.g., FineTune-1.0.0.dmg
mv build/*.dmg "build/${DMG_NAME}"
```

The `DMG_NAME` is saved to `$GITHUB_ENV` for use in subsequent steps.

**Sources:** [.github/workflows/release.yml:97-104]()

### DMG Signing

The DMG itself must be signed separately from the app bundle:

```bash
codesign --force --sign "$CERT_IDENTITY" "build/$DMG_NAME"
codesign -dv --verbose=2 "build/$DMG_NAME"
```

This ensures the DMG's integrity can be verified by macOS.

**Sources:** [.github/workflows/release.yml:106-114]()

## Notarization Process

Apple's notarization service scans the DMG for malware and issues a notarization ticket if it passes. This is required for macOS Gatekeeper to allow the application to run without warnings on macOS 10.15+.

```mermaid
flowchart TD
    SignedDMG["Signed DMG<br/>FineTune-VERSION.dmg"]
    
    SignedDMG --> Submit["xcrun notarytool submit<br/>--apple-id<br/>--password<br/>--team-id<br/>--wait"]
    
    Submit --> AppleServers["Apple Notary Service<br/>Malware scan<br/>Code signature validation"]
    
    AppleServers --> Success{"Notarization<br/>Successful?"}
    
    Success -->|Yes| Staple["xcrun stapler staple<br/>Attach ticket to DMG"]
    Success -->|No| Fail["Workflow fails<br/>Check logs"]
    
    Staple --> Validate["xcrun stapler validate<br/>Verify ticket attached"]
    Validate --> NotarizedDMG["Notarized DMG<br/>Ready for distribution"]
    
    Fail --> End["Build fails"]
    NotarizedDMG --> Release["GitHub Release"]
```

### Submission

The `notarytool` submits the DMG to Apple's servers and waits for the result:

```bash
xcrun notarytool submit "build/$DMG_NAME" \
  --apple-id "$APPLE_ID" \
  --password "$APPLE_ID_PASSWORD" \
  --team-id "$APPLE_TEAM_ID" \
  --wait
```

The `--wait` flag causes the command to block until notarization completes (typically 1-5 minutes).

**Sources:** [.github/workflows/release.yml:122-127]()

### Stapling

Once notarization succeeds, the ticket is "stapled" to the DMG, embedding it in the file:

```bash
xcrun stapler staple "build/$DMG_NAME"
xcrun stapler validate "build/$DMG_NAME"
```

Stapling allows the DMG to be distributed without requiring internet connectivity for Gatekeeper validation on the user's machine.

**Sources:** [.github/workflows/release.yml:129-133]()

## GitHub Release Creation

The final step publishes the notarized DMG as a GitHub release using the `softprops/action-gh-release@v1` action:

```yaml
- name: Create GitHub Release
  uses: softprops/action-gh-release@v1
  with:
    files: build/FineTune-*.dmg
    generate_release_notes: true
  env:
    GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
```

**Configuration:**
- **Files:** `build/FineTune-*.dmg` - attaches the DMG to the release
- **Release Notes:** Automatically generated from commit messages between tags
- **Authentication:** Uses GitHub's built-in `GITHUB_TOKEN` secret

The release is created using the tag name as the release version (e.g., `v1.0.0`).

**Sources:** [.github/workflows/release.yml:135-141]()

## Required Secrets Configuration

The workflow requires the following secrets to be configured in the GitHub repository settings:

| Secret Name | Type | Purpose |
|-------------|------|---------|
| `APPLE_CERTIFICATE_BASE64` | Base64-encoded P12 | Developer ID Application certificate |
| `APPLE_CERTIFICATE_PASSWORD` | String | Password for P12 certificate |
| `KEYCHAIN_PASSWORD` | String | Password for temporary keychain |
| `APPLE_TEAM_ID` | String | 10-character Team ID (e.g., `ABC123DEFG`) |
| `CERT_IDENTITY` | String | Certificate common name for signing |
| `APPLE_ID` | String | Apple ID email for notarization |
| `APPLE_ID_PASSWORD` | String | App-specific password for notarization |

### Certificate Preparation

To prepare the `APPLE_CERTIFICATE_BASE64` secret:

1. Export Developer ID Application certificate from Keychain Access as `.p12`
2. Encode to base64: `base64 -i certificate.p12 | pbcopy`
3. Add encoded string to GitHub secrets

### App-Specific Password

The `APPLE_ID_PASSWORD` must be an app-specific password generated at [appleid.apple.com](https://appleid.apple.com), not the account password. This is required for notarization API access.

**Sources:** [.github/workflows/release.yml:32-35](), [.github/workflows/release.yml:64-65](), [.github/workflows/release.yml:108](), [.github/workflows/release.yml:117-120]()

## Security Considerations

### Temporary Keychain Isolation

The workflow creates a temporary keychain in `$RUNNER_TEMP` that is automatically cleaned up after the job completes. This prevents certificate persistence on the runner and ensures secrets are not leaked between workflow runs - [.github/workflows/release.yml:37-61]().

### Certificate Access Control

The `security set-key-partition-list` command explicitly grants access only to specific tools (`apple-tool:`, `apple:`, `codesign:`), preventing unauthorized access to the signing key - [.github/workflows/release.yml:54-55]().

### Keychain Search Order

The temporary keychain is prepended to the search list rather than replacing the default keychain, ensuring the system remains functional while prioritizing the build keychain for signing operations - [.github/workflows/release.yml:58]().

### Secret Handling

All sensitive values are stored in GitHub Secrets and passed to the workflow as environment variables. Secrets are never logged or written to disk in plaintext.

**Sources:** [.github/workflows/release.yml:31-61]()

## Build Artifacts Summary

The successful completion of the workflow produces:

| Artifact | Location | Description |
|----------|----------|-------------|
| `FineTune.xcarchive` | `build/FineTune.xcarchive` | Xcode archive (not published) |
| `FineTune.app` | `build/FineTune.app` | Signed application bundle (not published) |
| `FineTune-VERSION.dmg` | `build/FineTune-VERSION.dmg` | Signed, notarized DMG installer |
| GitHub Release | Repository releases page | Published release with attached DMG |

Only the DMG is published to GitHub releases. The intermediate artifacts (archive and app bundle) exist only during the workflow execution.

**Sources:** [.github/workflows/release.yml:70-141]()