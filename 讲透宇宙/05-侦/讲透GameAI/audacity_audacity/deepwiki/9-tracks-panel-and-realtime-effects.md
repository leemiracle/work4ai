<!-- source: DeepWiki mcp.deepwiki.com · repo audacity/audacity · page 9 Tracks Panel and Realtime Effects · fetched 2026-11-12 -->

# Tracks Panel and Realtime Effects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/appshell/qml/Audacity/AppShell/ProjectPage/ProjectPage.qml
- src/effects/effects_base/internal/realtimeeffectservice.cpp
- src/effects/effects_base/internal/realtimeeffectservice.h
- src/effects/effects_base/irealtimeeffectservice.h
- src/playback/internal/au3/au3trackplaybackcontrol.cpp
- src/playback/internal/au3/au3trackplaybackcontrol.h
- src/playback/itrackplaybackcontrol.h
- src/projectscene/qml/Audacity/ProjectScene/trackspanel/AddNewTrackPopup.qml
- src/projectscene/qml/Audacity/ProjectScene/trackspanel/EditableLabel.qml
- src/projectscene/qml/Audacity/ProjectScene/trackspanel/LabelTrackItem.qml
- src/projectscene/qml/Audacity/ProjectScene/trackspanel/RealtimeEffectListItem.qml
- src/projectscene/qml/Audacity/ProjectScene/trackspanel/TrackEffectList.qml
- src/projectscene/qml/Audacity/ProjectScene/trackspanel/TrackEffectsSection.qml
- src/projectscene/qml/Audacity/ProjectScene/trackspanel/TrackItem.qml
- src/projectscene/qml/Audacity/ProjectScene/trackspanel/TracksPanel.qml
- src/projectscene/qml/Audacity/ProjectScene/trackspanel/TracksTitleBar.qml
- src/projectscene/qml/Audacity/ProjectScene/trackspanel/WaveTrackItem.qml
- src/projectscene/qml/Audacity/ProjectScene/trackspanel/audio/KnobControl.qml
- src/projectscene/view/trackspanel/realtimeeffectlistitemmodel.cpp
- src/projectscene/view/trackspanel/realtimeeffectlistitemmodel.h
- src/projectscene/view/trackspanel/realtimeeffectlistmodel.cpp
- src/projectscene/view/trackspanel/realtimeeffectlistmodel.h
- src/projectscene/view/trackspanel/trackitem.cpp
- src/projectscene/view/trackspanel/trackitem.h
- src/projectscene/view/trackspanel/wavetrackitem.cpp
- src/projectscene/view/trackspanel/wavetrackitem.h
- src/trackedit/tests/tracknavigationmodel_tests.cpp
- src/trackedit/view/tracknavigationmodel.cpp
- src/trackedit/view/tracknavigationmodel.h

</details>



This page provides a high-level overview of the Tracks Panel UI and the Realtime Effects system in Audacity. The Tracks Panel is the interface where users manage individual audio tracks, control their properties (volume, pan, mute, solo), and apply non-destructive realtime effects. The realtime effects system enables flexible, on-the-fly processing of audio without altering the original data, supporting seamless user experimentation.

As a parent page, this document summarizes the main components and their relationships. For detailed technical information, including QML and C++ component internals or real-time effect management internals, please refer to the linked child pages.

---

## Tracks Panel UI

The Tracks Panel is the central UI element for organizing and controlling audio tracks in a project. It is implemented primarily in QML, enabling a flexible, reactive layout and rich user interaction.

- The main QML component driving the panel is `TracksPanel.qml` [src/projectscene/qml/Audacity/ProjectScene/trackspanel/TracksPanel.qml]().

- Tracks are represented as list items using delegate components:
  - `TrackItem.qml` for generic tracks [src/projectscene/qml/Audacity/ProjectScene/trackspanel/TrackItem.qml]().
  - `WaveTrackItem.qml` specialized for audio waveform tracks [src/projectscene/qml/Audacity/ProjectScene/trackspanel/WaveTrackItem.qml]().

- The panel relies on `PanelTracksListModel` (QML model) to supply track data.

### Track Controls

Each track item UI contains controls to manage essential track properties:

- **Volume Control:** Users adjust track playback volume via a slider (`VolumeSlider.qml`) integrated in `WaveTrackItem.qml` [src/projectscene/qml/Audacity/ProjectScene/trackspanel/WaveTrackItem.qml:71-85]().

- **Pan Control:** Stereo pan position is adjusted with a knob control (e.g., `KnobControl.qml` or similar) included in track items [see WaveTrackItem.qml].

- **Mute and Solo:** Buttons to mute or solo the track are part of the standard track header controls.

- **Track Title and Rename:** Tracks display editable names using the `EditableLabel.qml` component [src/projectscene/qml/Audacity/ProjectScene/trackspanel/EditableLabel.qml](), allowing inline renaming via `TrackItem.qml` [src/projectscene/qml/Audacity/ProjectScene/trackspanel/TrackItem.qml:182-198]().

- **Add Track UI:** The `TracksTitleBar.qml` component contains the "Add Track" button and the controls for toggling the realtime effects panel [src/projectscene/qml/Audacity/ProjectScene/trackspanel/TracksTitleBar.qml]().

Focus and keyboard navigation within the Tracks Panel are structured around `NavigationPanel` and `NavigationControl` entities. Navigation panels are created per track and include sub-panels for the track body, header controls, clips, labels, and vertical rulers.

```mermaid
graph TD
    TracksPanel["TracksPanel.qml"]
    StyledListView["StyledListView (track list)"]
    PanelTracksListModel["PanelTracksListModel (model)"]
    Loader["Loader (Loads TrackItem components)"]
    TrackItem["TrackItem.qml"]
    WaveTrackItem["WaveTrackItem.qml"]
    EditableLabel["EditableLabel.qml (Track Title)"]
    VolumeSlider["VolumeSlider.qml (Volume Control)"]
    PanKnob["PanKnob.qml (Pan Control)"]
    TracksTitleBar["TracksTitleBar.qml"]
    AddNewTrackPopup["AddNewTrackPopup.qml (Add Track Popup)"]

    TracksPanel --> StyledListView
    StyledListView --> PanelTracksListModel
    StyledListView --> Loader
    Loader --> TrackItem
    TrackItem --> WaveTrackItem
    TrackItem --> EditableLabel
    WaveTrackItem --> VolumeSlider
    WaveTrackItem --> PanKnob
    TracksPanel --> TracksTitleBar
    TracksTitleBar --> AddNewTrackPopup
```

**Tracks Panel UI Structure**

Sources:
- [src/projectscene/qml/Audacity/ProjectScene/trackspanel/TracksPanel.qml]()
- [src/projectscene/qml/Audacity/ProjectScene/trackspanel/TrackItem.qml]()
- [src/projectscene/qml/Audacity/ProjectScene/trackspanel/WaveTrackItem.qml]()
- [src/projectscene/qml/Audacity/ProjectScene/trackspanel/TracksTitleBar.qml]()
- [src/projectscene/qml/Audacity/ProjectScene/trackspanel/EditableLabel.qml]()
- [src/projectscene/qml/Audacity/ProjectScene/trackspanel/audio/VolumeSlider.qml]()
- [src/projectscene/qml/Audacity/ProjectScene/trackspanel/audio/KnobControl.qml]()
- [src/projectscene/view/trackspanel/paneltrackslistmodel.cpp]()

---

## Realtime Effects

Audacity features a sophisticated realtime effects subsystem that permits non-destructive effect processing on audio tracks and the master track. These effects can be added, reordered, modified, or removed in real time without modifying the underlying audio.

### Core Realtime Effect Service

- The `RealtimeEffectService` (C++ class in `realtimeeffectservice.cpp`) is the central backend component managing all realtime effect chains for tracks and the master track [src/effects/effects_base/internal/realtimeeffectservice.cpp]().

- It listens for project events such as track addition/removal and undo/redo to keep the effect state synchronized.

- It manages subscriptions to each track's `RealtimeEffectList` (effect chains) and emits signals on changes (add/remove/replace/move effects) to update UI models and views accordingly.

### UI Components for Realtime Effects

- Each track with effects displays them in a dedicated section managed by `TrackEffectsSection.qml` [src/projectscene/qml/Audacity/ProjectScene/trackspanel/TrackEffectsSection.qml]().

- Effects are listed with `TrackEffectList.qml` [src/projectscene/qml/Audacity/ProjectScene/trackspanel/TrackEffectList.qml](), which is backed by the `RealtimeEffectListModel` C++ model [src/projectscene/view/trackspanel/realtimeeffectlistmodel.cpp]() to reflect the current effects on a track.

- Each realtime effect item is shown using `RealtimeEffectListItem.qml` [src/projectscene/qml/Audacity/ProjectScene/trackspanel/RealtimeEffectListItem.qml](), which connects to a `RealtimeEffectListItemModel` for effect state and interaction.

- The `AddEffectMenuModel` (instantiated in `TrackEffectsSection.qml` in the "Add effect" button) provides a menu of available effects, allowing users to add new realtime effects to tracks.

### Interaction Flow

- When the user adds or modifies effects, `RealtimeEffectService` updates the track's `RealtimeEffectList`.

- The UI model `RealtimeEffectListModel` receives these updates and refreshes the list view shown in the track's effect section.

- Effect list items support reorder operations with visual drag handles and keyboard navigation support.

- Master track effects are handled similarly but are flagged distinctly (`isMasterTrack` property).

```mermaid
graph TD
    TracksPanel["TracksPanel.qml"]
    EffectColumn["ColumnLayout (Effect Section)"]
    RealtimeEffectSectionModel["RealtimeEffectSectionModel (QML)"]
    TrackEffectsSection["TrackEffectsSection.qml"]
    TrackEffectList["TrackEffectList.qml"]
    RealtimeEffectListModel["RealtimeEffectListModel (C++)"]
    RealtimeEffectListItem["RealtimeEffectListItem.qml"]
    RealtimeEffectListItemModel["RealtimeEffectListItemModel (C++)"]
    AddEffectButton["FlatButton 'Add effect'"]
    AddEffectMenuModel["AddEffectMenuModel (Effect Menu Model)"]
    RealtimeEffectService["RealtimeEffectService (C++)"]
    RealtimeEffectState["RealtimeEffectState (Effect data)"]

    TracksPanel --> EffectColumn
    EffectColumn --> RealtimeEffectSectionModel
    EffectColumn --> TrackEffectsSection

    TrackEffectsSection --> TrackEffectList
    TrackEffectList --> RealtimeEffectListModel
    TrackEffectList --> RealtimeEffectListItem

    RealtimeEffectListItem --> RealtimeEffectListItemModel
    RealtimeEffectListItemModel --> RealtimeEffectService
    AddEffectButton --> AddEffectMenuModel
    AddEffectMenuModel --> RealtimeEffectService
    RealtimeEffectService --> RealtimeEffectState
    RealtimeEffectListModel --> RealtimeEffectService
```

**Realtime Effects System Overview**

Sources:
- [src/projectscene/qml/Audacity/ProjectScene/trackspanel/TracksPanel.qml]()
- [src/projectscene/qml/Audacity/ProjectScene/trackspanel/TrackEffectsSection.qml]()
- [src/projectscene/qml/Audacity/ProjectScene/trackspanel/TrackEffectList.qml]()
- [src/projectscene/qml/Audacity/ProjectScene/trackspanel/RealtimeEffectListItem.qml]()
- [src/projectscene/view/trackspanel/realtimeeffectlistmodel.cpp]()
- [src/projectscene/view/trackspanel/realtimeeffectlistitemmodel.cpp]()
- [src/effects/effects_base/internal/realtimeeffectservice.cpp]()

---

## Navigation and Focus Management

The Tracks Panel integrates with the navigation system, which organizes keyboard focus and accessibility within various UI panels. This system uses logical `NavigationPanel` and `NavigationControl` objects.

- Per track, four navigation panels are maintained: track body, header controls, clip/label items, and vertical ruler.

- The `TrackNavigationModel` C++ class manages these panels and their order, ensuring seamless keyboard navigation across tracks and their controls [src/trackedit/view/tracknavigationmodel.cpp][src/trackedit/view/tracknavigationmodel.h]().

- The navigation controller listens to track list changes, updates panels, and routes focus accordingly.

---

## Child Pages

This parent page connects to two detailed child pages:

### 9.1 Track Panel Components

Documents the detailed QML and C++ components of the tracks panel UI, including:

- `TracksPanel.qml`, `TrackItem.qml`, `WaveTrackItem.qml`, `LabelTrackItem.qml`
- `TracksTitleBar.qml`
- Track controls like `KnobControl.qml`, `VolumeSlider.qml`, and `EditableLabel.qml`
- Track playback controls and context menus
- `AddNewTrackPopup.qml` and `TrackContextMenuModel`

For full component-level details, see [Track Panel Components](#9.1).

### 9.2 Realtime Effects Management

Covers the realtime effects subsystem:

- `RealtimeEffectService`
- `RealtimeEffectListModel` and `RealtimeEffectListItemModel`
- `RealtimeEffectListItemMenuModel`
- `AddEffectMenuModel`
- au3 RealtimeEffectState/List backend integration
- Handling of missing plugins
- The "Get Effects" MuseHub dialog
- Application of realtime effects per track in a non-destructive, live manner

For architecture and implementation of realtime effect handling, see [Realtime Effects Management](#9.2).

---

# Summary

The Tracks Panel and Realtime Effects form a tightly integrated part of Audacity's editing workflow, combining rich track control UI with a powerful realtime effect processing backend. This design supports a flexible, real-time responsive audio editing environment where users manage track properties and effects intuitively.

---

# References

The information in this page is based on the following source files:

- `src/projectscene/qml/Audacity/ProjectScene/trackspanel/TracksPanel.qml`
- `src/projectscene/qml/Audacity/ProjectScene/trackspanel/TrackItem.qml`
- `src/projectscene/qml/Audacity/ProjectScene/trackspanel/WaveTrackItem.qml`
- `src/projectscene/qml/Audacity/ProjectScene/trackspanel/TracksTitleBar.qml`
- `src/projectscene/qml/Audacity/ProjectScene/trackspanel/TrackEffectsSection.qml`
- `src/projectscene/qml/Audacity/ProjectScene/trackspanel/TrackEffectList.qml`
- `src/projectscene/qml/Audacity/ProjectScene/trackspanel/RealtimeEffectListItem.qml`
- `src/projectscene/view/trackspanel/realtimeeffectlistmodel.cpp`
- `src/projectscene/view/trackspanel/realtimeeffectlistitemmodel.cpp`
- `src/effects/effects_base/internal/realtimeeffectservice.cpp`
- `src/trackedit/view/tracknavigationmodel.cpp`
- `src/trackedit/view/tracknavigationmodel.h`

For detailed component and subsystem documentation, please follow the child pages linked above.

---

