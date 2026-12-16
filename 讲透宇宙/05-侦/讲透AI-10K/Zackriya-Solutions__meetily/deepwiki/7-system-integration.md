<!-- source: DeepWiki mcp.deepwiki.com · repo Zackriya-Solutions/meetily · page 7 System Integration · fetched 2026-11-19 -->

# System Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src-tauri/src/audio/device_monitor.rs](frontend/src-tauri/src/audio/device_monitor.rs)
- [frontend/src-tauri/src/audio/playback_monitor.rs](frontend/src-tauri/src/audio/playback_monitor.rs)
- [frontend/src-tauri/src/notifications/commands.rs](frontend/src-tauri/src/notifications/commands.rs)
- [frontend/src-tauri/src/notifications/manager.rs](frontend/src-tauri/src/notifications/manager.rs)
- [frontend/src-tauri/src/notifications/mod.rs](frontend/src-tauri/src/notifications/mod.rs)
- [frontend/src-tauri/src/notifications/settings.rs](frontend/src-tauri/src/notifications/settings.rs)
- [frontend/src-tauri/src/notifications/system.rs](frontend/src-tauri/src/notifications/system.rs)
- [frontend/src-tauri/src/notifications/types.rs](frontend/src-tauri/src/notifications/types.rs)
- [frontend/src-tauri/src/tray.rs](frontend/src-tauri/src/tray.rs)
- [frontend/src/app/page.tsx](frontend/src/app/page.tsx)
- [frontend/src/components/RecordingControls.tsx](frontend/src/components/RecordingControls.tsx)
- [frontend/src/components/TranscriptView.tsx](frontend/src/components/TranscriptView.tsx)

</details>



This page describes how Meetily integrates with the host operating system: the **system tray** for persistent recording controls, the **notification system** for lifecycle events, and the **recording lifecycle hooks** that synchronize the Rust backend with the React frontend.

For audio capture hardware integration (microphone and system audio capture backends), see [Audio Recording System](#3). For macOS-specific audio permissions during onboarding, see [Application Shell and Onboarding](#2.1).

---

## System Tray

The system tray icon provides a persistent presence in the OS menu bar so users can control recording without the Meetily window being open or focused. All tray logic lives in [frontend/src-tauri/src/tray.rs]().

### Tray Initialization

`create_tray` is called once at app startup. It:
1. Builds the initial menu via `build_menu` (with `RecordingState::Stopped`) [frontend/src-tauri/src/tray.rs:22-22]().
2. Registers the `"main-tray"` tray icon using `TrayIconBuilder::with_id` [frontend/src-tauri/src/tray.rs:24-29]().
3. Attaches `handle_menu_event` as the event callback [frontend/src-tauri/src/tray.rs:28-28]().
4. Immediately calls `update_tray_menu` to sync the menu with actual backend state [frontend/src-tauri/src/tray.rs:32-32]().

### Recording State Machine

The tray menu is driven by a local `RecordingState` enum that tracks transient UI states (e.g., "starting", "pausing") in addition to stable backend states [frontend/src-tauri/src/tray.rs:8-17]().

**Tray menu item IDs and their handlers:**

| Item ID | Handler | Description |
|---|---|---|
| `toggle_recording` | `toggle_recording_handler` | Starts recording or stops it with path generation [frontend/src-tauri/src/tray.rs:55-115]() |
| `pause_recording` | `pause_recording_handler` | Calls Rust `pause_recording` command [frontend/src-tauri/src/tray.rs:117-132]() |
| `resume_recording` | `resume_recording_handler` | Calls Rust `resume_recording` command [frontend/src-tauri/src/tray.rs:134-150]() |
| `stop_recording` | `stop_recording_handler` | Generates `.wav` path and calls `stop_recording` [frontend/src-tauri/src/tray.rs:152-201]() |
| `settings` | — | Focuses main window and navigates to `/settings` [frontend/src-tauri/src/tray.rs:44-49]() |

**Sources:** [frontend/src-tauri/src/tray.rs:1-201]()

---

### Tray Stop Flow

When the user stops recording from the tray, the Rust side calls `stop_recording` directly, then emits `recording-stop-complete` to the frontend so the post-processing provider can handle transcript saving and navigation.

**Tray stop sequence diagram:**

```mermaid
sequenceDiagram
    participant "Tray Menu" as Tray
    participant "tray.rs stop_recording_handler" as Handler
    participant "recording_commands::stop_recording" as StopCmd
    participant "AppHandle::emit" as Emit
    participant "RecordingPostProcessingProvider" as PPP
    participant "useRecordingStop::handleRecordingStop" as StopHook

    Tray->>Handler: click "⏹ Stop Recording"
    Handler->>Handler: set_tray_state(Stopping)
    Handler->>StopCmd: stop_recording(save_path)
    StopCmd-->>Handler: Ok(())
    Handler->>Emit: emit("recording-stop-complete", true)
    Emit-->>PPP: listen("recording-stop-complete")
    PPP->>StopHook: handleRecordingStop(callApi=true)
    StopHook->>StopHook: poll transcription, save to SQLite, navigate
```

**Sources:** [frontend/src-tauri/src/tray.rs:152-201](), [frontend/src/app/page.tsx:47-50]()

---

## Recording Lifecycle Hooks

The frontend coordinates recording start and stop through two custom hooks and a global provider.

### Frontend–Backend Event Naming

```mermaid
flowchart LR
    subgraph "Rust Backend (src-tauri)"
        R1["emit('recording-started')"]
        R2["emit('recording-stopped')"]
        R3["emit('recording-paused')"]
        R4["emit('recording-resumed')"]
        R5["emit('recording-stop-complete')"]
        R6["emit('speech-detected')"]
    end

    subgraph "React Frontend"
        C1["RecordingStateContext\nStatus Updates"]
        C5["RecordingPostProcessingProvider\nlisten('recording-stop-complete')"]
        C6["TranscriptView\nlisten('speech-detected')"]
    end

    R1 --> C1
    R2 --> C1
    R5 --> C5
    R6 --> C6
```

**Sources:** [frontend/src-tauri/src/tray.rs:94-96](), [frontend/src/components/TranscriptView.tsx:155-157]()

---

### `useRecordingStart` and `useRecordingStop`

These hooks manage the transition of the application state when recording begins or ends.
- **`useRecordingStart`**: Triggered by the `RecordingControls` component. It checks for microphone permissions and initializes the recording session [frontend/src/app/page.tsx:44-45]().
- **`useRecordingStop`**: Orchestrates the cleanup. It is used in the `Home` page and by the `RecordingPostProcessingProvider` [frontend/src/app/page.tsx:47-50](). It handles the transition from `STOPPING` to `SAVING` states.

**Sources:** [frontend/src/app/page.tsx:40-61]()

---

## Notification System

The notification system coordinates user alerts across the application and host OS.

### Module Structure

```mermaid
graph TD
    subgraph "src/notifications/"
        MOD["mod.rs"]
        TYPES["types.rs\nNotification Struct"]
        SETTINGS["settings.rs\nNotificationSettings"]
        SYSTEM["system.rs\nSystemNotificationHandler"]
        MANAGER["manager.rs\nNotificationManager"]
        COMMANDS["commands.rs\nTauri Commands"]
    end

    COMMANDS --> MANAGER
    MANAGER --> SYSTEM
    MANAGER --> SETTINGS
    SYSTEM --> "tauri_plugin_notification"
```

### `NotificationManager`

Defined in [frontend/src-tauri/src/notifications/manager.rs]().
The `NotificationManager` coordinates between user settings, OS permissions, and the system handler. It checks `should_show_notification` before dispatching, respecting Do Not Disturb (DND) and specific user preferences [frontend/src-tauri/src/notifications/manager.rs:88-91](). It provides high-level methods like `show_recording_started` [frontend/src-tauri/src/notifications/manager.rs:101-113]().

### `SystemNotificationHandler`

Defined in [frontend/src-tauri/src/notifications/system.rs]().
Uses the `tauri_plugin_notification` to show native alerts [frontend/src-tauri/src/notifications/system.rs:33-35](). It includes logic to bypass DND for `NotificationPriority::Critical` alerts [frontend/src-tauri/src/notifications/system.rs:83-88]().

### `NotificationSettings` and `ConsentManager`

User preferences are managed by the `ConsentManager` [frontend/src-tauri/src/notifications/settings.rs:97-101](). Settings include toggles for recording events, reminders, and system errors [frontend/src-tauri/src/notifications/settings.rs:39-63]().

**Sources:** [frontend/src-tauri/src/notifications/manager.rs:1-185](), [frontend/src-tauri/src/notifications/settings.rs:1-94](), [frontend/src-tauri/src/notifications/types.rs:1-199]()

---

## Device and Output Monitoring

Meetily monitors the system for hardware changes to ensure recording stability.

- **`AudioDeviceMonitor`**: Detects when a microphone or system audio device is disconnected or reconnected during a session [frontend/src-tauri/src/audio/device_monitor.rs:81-85]().
- **`AudioOutputInfo`**: Detects the active output device (e.g., AirPods, Speakers) and identifies if it is a Bluetooth device to adjust recording heuristics [frontend/src-tauri/src/audio/playback_monitor.rs:9-14]().
- **Bluetooth Detection**: Uses name-based heuristics (e.g., "WH-", "AirPods", "Beats") to identify wireless peripherals across macOS, Windows, and Linux [frontend/src-tauri/src/audio/playback_monitor.rs:52-60]().

**Sources:** [frontend/src-tauri/src/audio/device_monitor.rs:13-33](), [frontend/src-tauri/src/audio/playback_monitor.rs:35-79]()

---

## Transcript Recovery

Meetily includes a recovery system for meetings interrupted by app crashes or unexpected shutdowns.

- **Startup Check**: The `Home` page performs startup checks to clean up old data and check for recoverable transcripts [frontend/src/app/page.tsx:72-106]().
- **`useTranscriptRecovery`**: Detects recoverable meetings stored in IndexedDB [frontend/src/app/page.tsx:53-61]().
- **IndexedDB**: Used by `indexedDBService` to store temporary meeting data that can be recovered even if the SQLite database write was never finalized [frontend/src/app/page.tsx:86-93]().

**Sources:** [frontend/src/app/page.tsx:109-171]()

---

