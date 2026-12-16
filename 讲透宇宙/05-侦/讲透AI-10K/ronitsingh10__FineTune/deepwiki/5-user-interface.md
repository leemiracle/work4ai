<!-- source: DeepWiki mcp.deepwiki.com · repo ronitsingh10/FineTune · page 5 User Interface · fetched 2026-11-19 -->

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

