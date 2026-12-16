<!-- source: DeepWiki mcp.deepwiki.com · repo ronitsingh10/FineTune · page 3 Core Components · fetched 2026-11-19 -->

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

