<!-- source: DeepWiki mcp.deepwiki.com · repo ronitsingh10/FineTune · page 1 Overview · fetched 2026-11-19 -->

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

