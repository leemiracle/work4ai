<!-- source: DeepWiki mcp.deepwiki.com · repo ronitsingh10/FineTune · page 4 Monitoring Services · fetched 2026-11-19 -->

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

