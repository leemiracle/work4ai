<!-- source: DeepWiki mcp.deepwiki.com · repo audacity/audacity · page 3 Core Functionality · fetched 2026-11-12 -->

# Core Functionality

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/playback/internal/au3/au3player.cpp
- src/playback/internal/au3/au3player.h
- src/playback/internal/playbackcontroller.cpp
- src/playback/internal/playbackcontroller.h
- src/playback/internal/playbackuiactions.cpp
- src/playback/iplaybackcontroller.h
- src/playback/iplayer.h
- src/playback/tests/mocks/playbackcontrollermock.h
- src/playback/tests/mocks/playermock.h
- src/playback/tests/playbackcontroller_tests.cpp
- src/playback/view/common/playbackstatemodel.cpp
- src/playback/view/common/playbackstatemodel.h
- src/trackedit/internal/trackeditactionscontroller.cpp
- src/trackedit/internal/trackeditactionscontroller.h
- src/trackedit/internal/trackeditinteraction.cpp
- src/trackedit/internal/trackeditinteraction.h
- src/trackedit/internal/trackeditoperationcontroller.cpp
- src/trackedit/internal/trackeditoperationcontroller.h
- src/trackedit/itrackeditinteraction.h
- src/trackedit/tests/mocks/trackeditinteractionmock.h

</details>



Audacity 4 provides comprehensive audio editing, effects processing, recording, and playback capabilities. This page presents a high-level overview of these core user-facing functionalities, explaining how they integrate the modern Qt/QML frontend with the legacy Audacity 3 (au3) backend code via modular interfaces and controllers.

## Overview of Core Capabilities

Audacity's core user functionality is structured in major modules, coordinated by the Muse Framework's dependency injection and action dispatch systems. These modules handle the essential features vital for audio production workflows.

| Capability Area      | Primary Module        | Key Code Entities                                      |
|---------------------|----------------------|-------------------------------------------------------|
| **Track Editing**    | `trackedit/`          | `TrackeditActionsController`, `TrackeditOperationController`, `ITrackeditInteraction` |
| **Effects Processing** | `effects_base/`      | `EffectManager`, `RealtimeEffectList`, `PluginManager` |
| **Recording**       | `record/`             | `RecordController`, `Au3Record`                        |
| **Playback**        | `playback/`           | `PlaybackController`, `Au3Player`, `IPlayer`           |
| **Project Management** | `project/`           | `AudacityProject`, `ProjectActionsController`          |

Sources:  
- [src/trackedit/internal/trackeditactionscontroller.h:28-45]()  
- [src/project/internal/projectactionscontroller.h:30-52]()  
- [src/au3cloud/internal/au3audiocomservice.h:34-45]()

---

## Track Editing System

Track editing lies at the core of Audacity’s user functionality, enabling robust manipulation of audio data at both track and clip levels. The architecture employs layered abstractions to convert user actions into domain operations safely, supporting undo/redo and advanced editing behaviors.

### Core Editing Architecture

At the heart is the `ITrackeditInteraction` interface, defining editing-related functionalities such as clip trimming, silencing, moving, and track management. The typical implementation is `TrackeditOperationController`, which delegates work to specialized interfaces — `ITracksInteraction`, `IClipsInteraction`, and `ILabelsInteraction`.

The chain from user commands to track edit operations can be visualized as:

```mermaid
graph TD
    subgraph "User Intent & UI Layer"
        UserAction["User Action (e.g., Cut, Paste, Split)"]
    end

    subgraph "Action Dispatch & Handling"
        Dispatcher["muse::actions::IActionsDispatcher"]
        ActionsCtrl["au::trackedit::TrackeditActionsController"]
    end

    subgraph "Editing Domain Model & Operations"
        Interaction["au::trackedit::ITrackeditInteraction"]
        OpCtrl["au::trackedit::TrackeditOperationController"]
        TracksInt["au::trackedit::ITracksInteraction"]
        ClipsInt["au::trackedit::IClipsInteraction"]
        LabelsInt["au::trackedit::ILabelsInteraction"]
    end

    UserAction --> Dispatcher
    Dispatcher --> ActionsCtrl
    ActionsCtrl --> Interaction
    Interaction -.-> OpCtrl
    OpCtrl --> TracksInt
    OpCtrl --> ClipsInt
    OpCtrl --> LabelsInt
```

### Common Operations

| Category              | Example Methods in `ITrackeditInteraction`              |
|-----------------------|----------------------------------------------------------|
| **Track Management**  | `newMonoTrack()`, `newStereoTrack()`, `deleteTracks()`, `moveTracks()` |
| **Clip Editing**       | `changeClipStartTime()`, `splitClipsAtSilences()`, `trimClipsLeft()`, `silenceClips()` |
| **Clipboard Operations** | `cutClipIntoClipboard()`, `copyClipIntoClipboard()`, `pasteFromClipboard()` |
| **Clip Audio Processing** | `changeClipPitch()`, `changeClipSpeed()`, `renderClipPitchAndSpeed()` |

This modular design enables flexible, extendable audio editing functionality with consistent undo/redo integration through the `projectHistory` system.

Sources:  
- [src/trackedit/itrackeditinteraction.h:18-125]()  
- [src/trackedit/internal/trackeditoperationcontroller.cpp:14-147]()  
- [src/trackedit/internal/trackeditactionscontroller.cpp:16-100]()

For details, see [Track Editing System](#3.1) and [Track and Clip Operations](#3.3).

---

## Action Dispatch and UI Integration

Audacity uses the Muse Framework's action system for a clean separation between UI elements and backend logic. Actions identified by URI-style `ActionCode` strings (e.g., `"action://trackedit/copy"`) decouple command plumbing, enabling consistent handling and easy extension.

### Action Flow

1. **Registration**: Controllers such as `TrackeditActionsController` and `ProjectActionsController` register handlers for various `ActionCode`s using the dispatcher’s `reg()` method during initialization.

2. **Triggering**: User input in the UI (menus, toolbar buttons, keyboard shortcuts) triggers actions through the centralized `IActionsDispatcher`.

3. **Validation**: Before dispatch, methods like `actionEnabled()`, `actionChecked()`, and `canReceiveAction()` verify if the action is presently allowed, considering context such as recording status or current selection.

4. **Execution**: The registered callback in the corresponding controller performs actual state mutations or commands.

Audacity also maintains lists of actions disabled while recording (`prohibitedActionsWhileRecording()`) to prevent invalid operations during live capture.

Sources:  
- [src/trackedit/internal/trackeditactionscontroller.cpp:16-130]()  
- [src/trackedit/internal/trackeditactionscontroller.h:52-57]()  
- [src/project/internal/projectactionscontroller.cpp:64-115]()  
- [src/project/internal/projectactionscontroller.cpp:136-151]()

For details, see [Action Dispatch and UI Integration](#3.2).

---

## Effects and Plugin System

Audacity supports a rich effects framework that encompasses both legacy destructive effects and modern realtime plugin processing.

- **Supported Plugin Formats**: Includes VST3, VST2, LV2, Audio Units (macOS), LADSPA, Nyquist scripts, and Vamp plugins.

- **Realtime Effects**: The `effects_base` module manages realtime effect chains applied to tracks or the master bus non-destructively.

- **Plugin Management**: Plugin scanning, metadata reading, the plugin manager dialog, effect presets, and configuration are handled here.

- **Nyquist Integration**: A specialized Lisp-like scripting language enabling flexible audio synthesis and effect scripting.

For details, see [Effects and Plugin System](#3.4).

---

## Playback and Recording

The playback and recording modules bridge the modern frontend to Audacity's legacy audio engine (`AudioIO`) via the `au3wrap` layer.

### Playback and Recording Architecture

```mermaid
graph LR
    subgraph "Frontend Controllers"
        PC["au::playback::PlaybackController"]
        RC["au::record::RecordController"]
    end

    subgraph "Legacy Backend Bridge"
        AP["au::au3::Au3Player"]
        AR["au::au3::Au3Record"]
    end

    subgraph "Legacy Core Audio Engine"
        AIO["AudioIO"]
        PA["PortAudio"]
    end

    PC --> AP
    RC --> AR
    AP --> AIO
    AR --> AIO
    AIO --> PA
```

### Key Components

- **`PlaybackController`**: Manages user controls for play, pause, stop, seek, and looping. It registers many action handlers for playback control and maintains playback state notifications for the UI.

- **`Au3Player`**: Implements the playback logic tied to the legacy audio engine, managing playback status, position tracking, region play, and interaction with the low-level audio system.

- **`RecordController` and `Au3Record`**: Handle audio recording, providing input device configuration, recording state, input metering, and prevention of disruptive editing during capture.

Sources:  
- [src/playback/internal/playbackcontroller.cpp:1-130]()  
- [src/playback/internal/au3/au3player.cpp:1-207]()  
- [src/trackedit/internal/trackeditinteraction.h:16-17]()  

For details, see [Playback and Recording](#3.5).

---

## Project Management and File I/O

Project management revolves around the `AudacityProject` domain object representing the current editing session and its persistence.

- **File Persistence**: Audacity projects are saved in an efficient SQLite-based file format (`.aup3`), supporting audio data storage, metadata, and thumbnails.

- **Undo/Redo Support**: The `IProjectHistory` module provides undo/redo capabilities by tracking stack states for track and clip changes.

- **Cloud Integration**: Integration with the Audio.com cloud service is managed by the `Au3AudioComService` which uses the underlying `CloudSyncService` and related database layers for project upload, sync, and sharing.

```mermaid
graph TD
    subgraph "Project Core Modules"
        AP["au::project::AudacityProject"]
        PAC["au::project::ProjectActionsController"]
        ACS["au::au3cloud::Au3AudioComService"]
    end

    subgraph "Cloud Service Backend"
        CSS["audacity::cloud::audiocom::CloudSyncService"]
        CPD["audacity::cloud::audiocom::sync::CloudProjectsDatabase"]
    end

    PAC --> AP
    PAC --> ACS
    ACS --> CSS
    CSS --> CPD
```

Sources:  
- [src/trackedit/internal/trackeditoperationcontroller.cpp:39-53]()  
- [src/project/internal/projectactionscontroller.cpp:52-91]()  
- [src/au3cloud/internal/au3audiocomservice.cpp:66-106]()  
- [src/au3cloud/internal/au3audiocomservice.cpp:198-200]()

For details, see [Project Management and File I/O](#3.6) and [Import and Export](#3.7).

---

This page gives a broad introduction to Audacity's core functionality and its code organization, enabling developers to locate relevant subsystems and delve deeper into each topic on the linked child pages.

---

