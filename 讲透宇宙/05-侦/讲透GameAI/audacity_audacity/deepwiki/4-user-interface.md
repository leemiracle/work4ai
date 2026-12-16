<!-- source: DeepWiki mcp.deepwiki.com · repo audacity/audacity · page 4 User Interface · fetched 2026-11-12 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/appshell/CMakeLists.txt
- src/appshell/appshellmodule.cpp
- src/appshell/appshellmodule.h
- src/appshell/qml/Audacity/AppShell/WelcomeDialog.qml
- src/appshell/qml/Audacity/AppShell/welcomedialogmodel.cpp
- src/appshell/qml/Audacity/AppShell/welcomedialogmodel.h
- src/appshell/resources/welcomedialog/AudioDotCom_Dark.png
- src/appshell/resources/welcomedialog/AudioDotCom_Light.png
- src/appshell/resources/welcomedialog/YT_Release_Video_Thumb_v1.png
- src/au3cloud/internal/cloudurlhandler.cpp
- src/au3cloud/internal/cloudurlhandler.h
- src/preferences/qml/Audacity/Preferences/PreferencesPage.qml
- src/project/view/projectspagemodel.cpp
- src/projectscene/CMakeLists.txt
- src/projectscene/projectscene.qrc
- src/projectscene/projectscenemodule.cpp
- src/projectscene/qml/Audacity/ProjectScene/qmldir
- src/projectscene/qml/Audacity/ProjectScene/tracksitemsview/VerticalRulersPanel.qml
- src/uicomponents/CMakeLists.txt
- src/uicomponents/uicomponentsmodule.cpp

</details>



Audacity's user interface is implemented using a modern **Qt/QML** framework, which provides a flexible and high-performance foundation for cross-platform UI development. The codebase leverages the **Muse Framework** for features including dependency injection, action dispatching, and QML UI infrastructure, enabling a clear separation between UI logic in C++ and presentation layers in QML.

The UI architecture cleanly separates concerns into distinct modules that encapsulate cohesive UI areas. This modular approach facilitates independent development, testing, and reuse of UI components throughout the application.

## UI Architecture Overview

The user interface follows a **Model-View-ViewModel (MVVM)** pattern:

- **QML files** define declarative visual layouts, interactive elements, and animations.
- **C++ classes**, typically suffixed with *Model* or *Controller*, encapsulate state management, application logic, and synchronize between the UI and backend.
- The **Muse Framework's IOC container** resolves dependencies and registers UI types with the QML engine via `qmlRegisterType` or `qmlRegisterUncreatableType`.

### Core UI Modules

| Module            | Purpose                                                                                             |
|-------------------|---------------------------------------------------------------------------------------------------|
| `projectscene`    | The primary editing workspace. Manages timeline, tracks, clip and label items, custom cursors, playback cursor, and interaction [src/projectscene/CMakeLists.txt:5-10]() |
| `appshell`       | Top-level application shell managing main window, menus, startup and session scenarios, dialog navigation, and global app state [src/appshell/appshellmodule.cpp:20-160]() |
| `preferences`    | Manages user settings dialogs, preference pages, audio API configuration, and persistence [Not shown in current files] |
| `spectrogram`    | Provides spectrogram rendering, spectral navigation, channel rulers, and frequency selection [Not shown in current files] |
| `uicomponents`   | Library of reusable QML components (knobs, tooltips, grid plots, volume meters) and theming support [src/uicomponents/CMakeLists.txt:1-22]() |

### Registration of UI Types

In the `projectscene` module, numerous C++ view-model and logic classes are registered for use inside QML:

| C++ Class                   | QML Name                  | Description                                                 |
|-----------------------------|---------------------------|-------------------------------------------------------------|
| `TracksViewStateModel`       | `TracksViewStateModel`    | Manages global track view state such as offsets, padding [src/projectscene/projectscenemodule.cpp:143-145]()|
| `TrackViewStateModel`        | `TrackViewStateModel`     | Per-track visual state such as height, collapse status [src/projectscene/projectscenemodule.cpp:145-147]()      |
| `CustomCursor`               | `CustomCursor`            | Provides custom mouse cursor functionality for editing [src/projectscene/projectscenemodule.cpp:146-150]()       |
| `ProjectToolBarModel`        | `ProjectToolBarModel`     | Logic behind the main project toolbar UI [src/projectscene/projectscenemodule.cpp:153-154]()                     |
| `UndoRedoToolBarModel`       | `UndoRedoToolBarModel`    | Undo/redo toolbar behavior                                  |
| `WorkspacesToolBarModel`     | `WorkspacesToolBarModel`  | Workspace management toolbar                                |
| `AudioSetupContextMenuModel` | `AudioSetupContextMenuModel`| Audio setup context menus                                   |
| `PanelTracksListModel`       | `PanelTracksListModel`    | Provides list model for track headers panel                 |
| `TrackRulerModel`            | `TrackRulerModel`         | Manages vertical rulers (amplitude, dB) displayed beside tracks |
| `TracksItemsView`            | QML component             | Main canvas for clip and label rendering [src/projectscene/qml/Audacity/ProjectScene/qmldir]()                   |

These registrations enable QML to directly instantiate and bind UI components to the underlying data and logic.

Sources: [src/projectscene/projectscenemodule.cpp:130-156](), [src/projectscene/CMakeLists.txt:5-50]()

---

## Major UI Subsystems

### Project Scene and Track View

The **Project Scene** is the primary editing environment, where audio tracks, clips, and labels are visually arranged and manipulated on a timeline. It integrates multiple layers and controllers:

- **`TracksItemsView`**: The main area displaying audio clips and labels with waveform rendering, selection, and custom cursors.
- **`TrackClipsContainer`** and **`TrackLabelsContainer`**: Manage clip and label QML components within tracks.
- **Vertical rulers** show track amplitude and spectrogram scales and synchronize with scroll and focus.
- **Playback cursor** and **play region** overlays are controlled here.
- **Label editor dialogs** and context menu models provide user interaction overlays.
- **SelectionViewController** handles item selection and multi-clip operations.
- Synchronization of track heights and collapsible track views occur via `TrackViewStateModel`.

This subsystem is defined primarily within the `projectscene` module and its QML subcomponents. It also includes the toolbar models and action controllers for editing UI.

For comprehensive details, see the child page: [Project Scene and Track View](#4.1).

Example QML snippet (VerticalRulersPanel.qml) showing use of per-track state and waveform ruler loader:

```qml
TracksListView {
    id: verticalRulersListView
    model: root.model
    delegate: Loader {
        width: root.width
        height: trackViewState.trackHeight
        sourceComponent: model.trackType !== TrackType.LABEL ? waveComp : emptyComp
    }
}
```

Sources: [src/projectscene/projectscene.qrc:1-84](), [src/projectscene/qml/Audacity/ProjectScene/tracksitemsview/VerticalRulersPanel.qml:40-215](), [src/projectscene/projectscenemodule.cpp:30-90]()

---

### App Shell and Navigation

The **App Shell** module manages the top-level application window, menu model, and core navigation flow:

- Implements the main `AppWindow` QML structure.
- Controls the startup scenario: deciding whether to open a new project, restore a saved session, or show the welcome dialog.
- Manages dialogs including the welcome dialog, about dialog, and first-launch setup wizard.
- Orchestrates session management, home page, and toolbars.
- Registers interactive URIs to QML components for navigation (e.g., about dialog, welcome dialog).

The startup logic is encapsulated in the `StartupScenario` class, while user interface actions are routed through `ApplicationActionController`.

For details, see the child page: [App Shell and Navigation](#4.2).

The **WelcomeDialog** is implemented as a QML dialog backed by a `WelcomeDialogModel` C++ class that supplies dynamic content and action bindings based on the current UI theme.

Sources: [src/appshell/appshellmodule.cpp:20-160](), [src/appshell/qml/Audacity/AppShell/WelcomeDialog.qml:1-235](), [src/appshell/qml/Audacity/AppShell/welcomedialogmodel.cpp:20-215]()

---

### Preferences System

Audacity's preferences system is a modular QML dialog structured into multiple pages (General, Audio, Playback, Recording, etc.). Preference pages have corresponding C++ models which coordinate with the underlying settings framework to:

- Persist user choices between sessions.
- Apply configuration changes live.
- Support different audio API configuration options.

For details, see the child page: [Preferences System](#4.3).  
(Specific files not provided in current set.)

---

### Spectrogram View

The **Spectrogram View** module offers a spectral visual representation of audio data:

- Provides spectral display of audio clips alongside waveforms.
- Includes rulers and channel selectors for frequency axis manipulation.
- Implements efficient painter pipeline and caching (SpectrumCache) for performant visualization.
- Integrates with the main tracks items view for seamless user interactions.

For details, see the child page: [Spectrogram View](#4.4).  
(Specific files not provided in current set.)

---

### UI Components and Theming

The **UI Components** module (`uicomponents`) is a reusable QML library providing UI elements such as:

- Timecode displays.
- Grid plots.
- Marquee selection rectangles.
- Value tooltips.
- Volume pressure meters.
- Themed sliders and knobs.

Audacity’s theme system supports Light, Dark, High Contrast, and Classic themes via configuration files (e.g., light.cfg, dark.cfg).

The MeterPanel facilitates real-time audio level visualization using these components.

For details, see the child page: [UI Components and Theming](#4.5).

Sources: [src/uicomponents/CMakeLists.txt:1-22](), [src/projectscene/qml/Audacity/ProjectScene/trackspanel/audio/KnobControl.qml:1-35]().

---

## Code Entity Map: User Interface Modules

This diagram maps the major UI modules and some key classes/components to their respective logical layers and URI/QML connection points.

```mermaid
graph LR
    subgraph Project Scene Module [C++ ProjectSceneModule]
        PS_Mod["ProjectSceneModule\n[src/projectscene/projectscenemodule.cpp]"]
        TM["TracksViewStateModel\n(QML Registered)"]
        TVM["TrackViewStateModel\n(QML Registered)"]
        PTM["ProjectToolBarModel\n(QML Registered)"]
        CCM["CustomCursor\n(QML Registered)"]
    end
    subgraph Project Scene QML
        TIV["TracksItemsView.qml"]
        VRP["VerticalRulersPanel.qml"]
        PTB["ProjectToolBar.qml"]
        LEd["LabelEditorDialog.qml"]
    end
    subgraph App Shell Module [C++ AppShellModule]
        AS_Mod["AppShellModule\n[src/appshell/appshellmodule.cpp]"]
        AS_AC["ApplicationActionController"]
        SS["StartupScenario"]
        SM["SessionsManager"]
        WDM["WelcomeDialogModel"]
    end
    subgraph App Shell QML
        AW["AppWindow.qml"]
        WD["WelcomeDialog.qml"]
        AD["AboutDialog.qml"]
        FSU["FirstLaunchSetupDialog.qml"]
    end
    subgraph UI Components Module
        UIComp_Mod["uicomponentsmodule.cpp"]
        Knob["KnobControl.qml"]
        Tooltip["ValueTooltip.qml"]
        VPM["VolumePressureMeter.qml"]
    end

    %% Relationships
    PS_Mod -->|registers QML Types| TM & TVM & PTM & CCM
    PS_Mod -->|provides data| TIV & VRP & PTB & LEd
    AS_Mod -->|manages| AS_AC & SS & SM
    AS_Mod -->|registers| WDM
    AS_Mod -->|exposes dialogs| AW & WD & AD & FSU
    UIComp_Mod -->|provides| Knob & Tooltip & VPM

    WD -->|uses| WDM

    TIV -.-> TM
    TIV -.-> TVM
    VRP -.-> TM
    PTB -.-> PTM
    Knob -.-> UIComp_Mod
```

Sources:  
[src/projectscene/projectscenemodule.cpp:1-160](), [src/appshell/appshellmodule.cpp:20-160](),  
[src/appshell/qml/Audacity/AppShell/WelcomeDialog.qml:1-235](), [src/projectscene/qml/Audacity/ProjectScene/qmldir:1-23]()  

---

## Navigational and Action Flow in UI Startup

Below sequence outlines the flow of application startup and user action dispatching in the UI framework:

```mermaid
sequenceDiagram
    participant Main as main.cpp
    participant GuiApp
    participant CmdParser as CommandLineParser
    participant Start as StartupScenario
    participant Interactive as muse::IInteractive
    participant Dispatcher as muse::actions::IActionsDispatcher

    Main->>CmdParser: parseCommandLine(argc, argv)
    Main->>GuiApp: createGuiAppFromOptions()
    GuiApp->>Start: performStartupScenario(ctxId)
    Start->>Start: determineStartupMode()
    Start->>Interactive: openInitialUri("audacity://home" or project)
    Note over Start, Dispatcher: User triggers UI action (e.g., file-new)
    Start->>Dispatcher: dispatchAction("file-new")
```

This architecture allows smooth navigation and command handling through URI routing and the Muse framework’s centralized action dispatcher.

Sources: [src/app/main.cpp:191-198](), [src/appshell/internal/startupscenario.cpp:126-161](), [src/appshell/internal/startupscenario.cpp:200-230]()  

---

## Summary of Key UI Files

| File Path                                   | Description                                                    |
|---------------------------------------------|----------------------------------------------------------------|
| `src/projectscene/projectscenemodule.cpp`  | Entry point of projectscene module: registers exports, UI types [src/projectscene/projectscenemodule.cpp:1-160]() |
| `src/projectscene/projectscene.qrc`         | Qt resource file listing all QML and images for projectscene  |
| `src/projectscene/qml/Audacity/ProjectScene/tracksitemsview/VerticalRulersPanel.qml` | QML component for vertical rulers panel with track syncing    |
| `src/appshell/appshellmodule.cpp`            | Manages the App Shell including menus, dialogs, and startup   |
| `src/appshell/qml/Audacity/AppShell/WelcomeDialog.qml`             | Welcome screen UI with a list of introductory content          |
| `src/appshell/qml/Audacity/AppShell/welcomedialogmodel.cpp`        | Model providing data and actions for welcome dialog            |
| `src/uicomponents/uicomponentsmodule.cpp`    | UI components module providing reusable QML controls           |

Sources: [src/projectscene/projectscenemodule.cpp:1-160](), [src/projectscene/projectscene.qrc:1-84](), [src/projectscene/qml/Audacity/ProjectScene/tracksitemsview/VerticalRulersPanel.qml:1-215](),  
[src/appshell/appshellmodule.cpp:20-160](), [src/appshell/qml/Audacity/AppShell/WelcomeDialog.qml:1-235](), [src/appshell/qml/Audacity/AppShell/welcomedialogmodel.cpp:20-215](), [src/uicomponents/CMakeLists.txt:1-22]()

---

For detailed technical breakdowns and UI implementation specifics, see the following child pages:

- [Project Scene and Track View](#4.1)
- [App Shell and Navigation](#4.2)
- [Preferences System](#4.3)
- [Spectrogram View](#4.4)
- [UI Components and Theming](#4.5)

---

