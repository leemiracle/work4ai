<!-- source: DeepWiki mcp.deepwiki.com · repo audacity/audacity · page 10 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- SetupConfigure.cmake
- buildscripts/ci/linux/ci_build.cmake
- buildscripts/ci/macos/ci_build.cmake
- buildscripts/ci/windows/ci_build.cmake
- ci_build.cmake
- help/CMakeLists.txt
- images/CMakeLists.txt
- src/CMakeLists.txt
- src/app/app_config.h.in
- src/app/windows_version.rc.in
- src/appshell/qml/Audacity/AppShell/mainwindowtitleprovider.cpp
- src/au3wrap/au3types.h
- src/au3wrap/internal/domaccessor.cpp
- src/au3wrap/internal/domaccessor.h
- src/au3wrap/internal/domconverter.cpp
- src/au3wrap/internal/domconverter.h
- src/effects/builtin/CMakeLists.txt
- src/effects/builtin/builtineffectsmodule.cpp
- src/effects/builtin/builtineffectsmodule.h
- src/effects/effects_base/CMakeLists.txt
- src/effects/effects_base/effecterrors.h
- src/effects/effects_base/effectsmodule.cpp
- src/effects/effects_base/effectsmodule.h
- src/effects/effects_base/effectstypes.h
- src/effects/effects_base/ieffectexecutionscenario.h
- src/effects/effects_base/ieffectsprovider.h
- src/effects/effects_base/internal/effectexecutionscenario.cpp
- src/effects/effects_base/internal/effectexecutionscenario.h
- src/effects/effects_base/internal/effectsprovider.cpp
- src/effects/effects_base/internal/effectsprovider.h
- src/effects/lv2/CMakeLists.txt
- src/effects/nyquist/nyquistprompt/nyquistpromptviewmodel.h
- src/playback/CMakeLists.txt
- src/projectscene/internal/projectsceneuiactions.cpp
- src/projectscene/internal/projectviewstate.cpp
- src/projectscene/internal/projectviewstate.h
- src/projectscene/iprojectviewstate.h
- src/projectscene/tests/CMakeLists.txt
- src/projectscene/tests/playcursorcontroller_tests.cpp
- src/projectscene/tests/snaptestaccess.h
- src/projectscene/types/projectscenetypes.h
- src/projectscene/view/common/tracksviewstatemodel.cpp
- src/projectscene/view/common/tracksviewstatemodel.h
- src/projectscene/view/playcursor/playcursorcontroller.cpp
- src/projectscene/view/playcursor/playcursorcontroller.h
- src/projectscene/view/playcursor/playpositionactioncontroller.cpp
- src/projectscene/view/timeline/timelinecontext.cpp
- src/projectscene/view/timeline/timelinecontext.h
- src/projectscene/view/toolbars/playbacktoolbarcustomisemodel.cpp
- src/projectscene/view/toolbars/playbacktoolbarmodel.cpp
- src/trackedit/dom/clip.h
- src/trackedit/internal/trackeditactionscontroller.cpp
- src/trackedit/internal/trackeditactionscontroller.h
- src/trackedit/internal/trackeditinteraction.cpp
- src/trackedit/internal/trackeditinteraction.h
- src/trackedit/internal/trackeditoperationcontroller.cpp
- src/trackedit/internal/trackeditoperationcontroller.h
- src/trackedit/itrackeditinteraction.h
- src/trackedit/tests/mocks/trackeditinteractionmock.h

</details>



This glossary defines the key codebase-specific terms, jargon, abbreviations, and domain concepts used in Audacity 4. It serves as a technical reference for onboarding engineers to quickly understand the dual-codebase architecture, important interfaces, and critical system components bridging the new Qt/QML frontend with the legacy Au3 backend.

---

## Core Architectural Terms

### AU3 / Legacy Backend
The original Audacity 3 backend codebase written in C++ with wxWidgets for UI. It contains the core audio engine, track, project, and effect processing logic.

- **Location:** `au3/` directory [CMakeLists.txt:41-41]()
- Covers ~2900 source files representing legacy domain objects and DSP algorithms.
- Interfaces with the new frontend via the `au3wrap` bridge.

---

### AU3WRAP (Legacy Bridge Module)
A wrapper module that exposes the legacy backend (`au3`) functionality via modern interfaces compatible with the Muse Framework and Qt/QML frontend.

- **Location:** `src/au3wrap/` directory [src/au3wrap/internal/domconverter.h:20-22]()
- Responsibilities:
  - Wraps legacy objects as interfaces.
  - Converts data between legacy `wxWidgets` types and Qt.
  - Manages legacy project lifecycle (`Au3Project`).
  - Provides implementations for track editing and playback.
- Key classes:
  - `Au3Project` manages current project state.
  - `DomConverter` synchronizes DOM models between modern and legacy representations.

---

### Muse Framework
A foundational infrastructure shared with MuseScore. Provides:

- **Dependency Injection (IoC):** via `muse::Inject` and `Contextable`.
- **Action Dispatching:** with `ActionCode` and `ActionQuery` for routing UI/user commands.
- **Modularity & Services:** loosely coupled service-provider architecture.
- **UI Infrastructure:** supports QML UI bindings and event channels.

- **Integration:** found in `muse/` submodule [CMakeLists.txt:24-31]()
- Used extensively in `projectscene`, `trackedit`, `effects`, and `playback` modules.

---

## Domain Concepts & Code Entities

### Interaction Interfaces
Abstract interfaces decouple the UI and logic from the concrete implementation, allowing gradual migration and mocking.

- **Examples:**
  - `ITrackeditInteraction` defines core track and clip editing operations (move clips, change title, trim, etc.) [src/trackedit/itrackeditinteraction.h:18-115]()
  - `IClipsInteraction`, `ITracksInteraction` separate clip-level and track-level operations.
- **Backend Implementation:** provided by `au3wrap` (`TrackeditInteraction`) and consumed by `TrackeditOperationController`.
- **Typical flow:** UI → TrackeditActionsController → TrackeditOperationController → ITrackeditInteraction → Au3 backend [src/trackedit/internal/trackeditactionscontroller.cpp:20-90](), [src/trackedit/internal/trackeditoperationcontroller.cpp:10-180]()

---

### ClipKey and TrackId
Opaque identifiers that represent audio clips and tracks within the project without exposing underlying pointers from legacy or modern domain models. They isolate frontend code from backend object lifetime.

- Defined in `trackedittypes.h` and exposed via interaction interfaces. [src/trackedit/itrackeditinteraction.h:25-33]()
- Used extensively for operations like moving clips, editing clip properties, and grouping.

---

### TrackFocus
A UI/interaction concept referring to which track currently has keyboard or editing focus, enabling keyboard shortcuts and multi-selection logic in the tracks panel.

- Managed within the `projectscene` module's interaction and selection controllers.
- Drives context-sensitive actions in track editing.

---

### Ripple Editing
An editing mode where cutting or inserting audio clips shifts downstream clips automatically to maintain seamless audio without gaps.

- Implemented via track and clip interaction interfaces.
- The `TrackeditOperationController` manages ripple edits as part of paste, cut, and delete operations.
- Supported by multiple action codes like `CUT_ALL_TRACKS_RIPPLE_CODE` and corresponding internal handlers. [src/trackedit/internal/trackeditactionscontroller.cpp:40-60]()

---

### Snap (Snapping)
A timeline editing feature that constrains clip movement or timeline selection edges to grid intervals, zero crossings, or clip boundaries for precision.

- Controlled via actions like `"snap"`, toggled in UI and commands. [src/projectscene/internal/projectsceneuiactions.cpp:120-130]()
- Snapping tolerance and behavior managed in `TimelineContext` which translates time to pixels and enforces snapping rules. [src/projectscene/view/timeline/timelinecontext.cpp:20-45]()

---

### EffectFamily
An enumerated grouping of effects by provenance or type, e.g., Builtin, Nyquist, Extension, VST, LV2.

- Used internally to categorize plugins and prioritize loading.
- The `EffectsProvider` consults EffectFamily to filter trusted plugins and obsolete extensions during scans. [src/effects/effects_base/internal/effectsprovider.cpp:90-150]()

---

### RealtimeEffectState
Data structure representing a non-destructive realtime effect applied to a track in real-time during playback.

- Managed in the `au3wrap` backend under the module `au3-realtime-effects`.
- Tracks panel UI components reflect realtime effects lists per track.
- Supports interaction with the AddEffectMenuModel for adding and managing realtime effects.

---

### TestFlow
A testing framework/module (`MUSE_MODULE_TESTFLOW`) integrated with the Muse Framework to support scripted UI and integration tests.

- Enables writing repeatable interaction scenarios for UI and backend functionality validation.
- Configured to be disabled in release builds for performance. [CMakeLists.txt:130-145]()

---

## Selected Technical Diagrams

### Mapping Natural Language Concepts to Track Editing Code Entities

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserAction["User requests clip move or edit"]
        Timeline["Timeline snapping & ripple editing"]
    end

    subgraph "Frontend Controllers"
        TAC["TrackeditActionsController"]
        TOC["TrackeditOperationController"]
    end

    subgraph "Interaction Layer"
        ITI["ITrackeditInteraction (interface)"]
        TI["TrackeditInteraction (Au3wrap impl)"]
    end

    subgraph "Legacy Backend"
        Au3Track["au3::WaveTrack / Clip objects"]
        DomConv["DomConverter"]
    end

    UserAction --> TAC
    Timeline --> TAC
    TAC --> TOC
    TOC --> ITI
    ITI --> TI
    TI --> DomConv
    DomConv --> Au3Track
```

This diagram illustrates how editing user intents (moving clips, snapping, ripple editing) flow from the UI action controller layer through interface abstractions into legacy backend domain objects via `DomConverter`.

**Sources:**  
[src/trackedit/internal/trackeditactionscontroller.cpp:25-140](),  
[src/trackedit/internal/trackeditoperationcontroller.cpp:10-180](),  
[src/trackedit/itrackeditinteraction.h:18-108](),  
[src/au3wrap/internal/domconverter.cpp:10-80]()

---

### Mapping Audio Effect Plugin Management from UI to Backend

```mermaid
graph TD
    subgraph "Top-Level UI / User"
        User["User loads or applies effects"]
        PluginMgr["Plugin Manager UI"]
    end
    
    subgraph "Audio Effects Module"
        EP["EffectsProvider"]
        EffectMeta["EffectMeta data"]
        PluginReg["Plugin registration scenario"]
    end
    
    subgraph "Backend & Legacy"
        LegacyEffects["au3-effects::EffectManager"]
        RealtimeState["RealtimeEffectState (au3-realtime-effects)"]
    end

    User --> PluginMgr
    PluginMgr --> EP
    EP --> PluginReg
    PluginReg --> LegacyEffects
    EP --> EffectMeta
    LegacyEffects --> RealtimeState
```

This shows how user-driven actions in the effects UI and plugin managers interact with the `EffectsProvider` service, which manages scanning, registering, and interfacing legacy effect plugins and their realtime states.

**Sources:**  
[src/effects/effects_base/internal/effectsprovider.cpp:5-158](),  
[src/effects/effects_base/effectsmodule.cpp:10-80](),  
[src/effects/effects_base/internal/RealtimeEffectState.h:10-40]()

---

## Summary of Important Terms

| Term                     | Description                                                                                                      | Key Code / Location                                 |
|--------------------------|------------------------------------------------------------------------------------------------------------------|----------------------------------------------------|
| **AU3**                  | Legacy Audacity 3 C++ backend with wxWidgets UI and core audio logic.                                           | `au3/` directory [CMakeLists.txt:41-41]()          |
| **AU3WRAP**              | Bridge module wrapping legacy AU3 for modern frontend consumption.                                              | `src/au3wrap/` [src/au3wrap/internal/domconverter.h]() |
| **Muse Framework**        | Shared application framework supporting IoC, action dispatch, and UI architecture.                              | `muse/` submodule [CMakeLists.txt:24-31]()         |
| **ITrackeditInteraction**| Interface for track editing operations (move clips, trim, silence, etc.)                                        | `src/trackedit/itrackeditinteraction.h:18-118`()   |
| **ClipKey / TrackId**    | Opaque handles to clips and tracks used in editing interfaces.                                                  | `src/trackedit/internal/trackeditoperationcontroller.cpp:14-22()` |
| **DomConverter**          | Utility to sync modern Muse DOM with legacy au3 DOM representations.                                            | `src/au3wrap/internal/domconverter.h:20-50`()       |
| **Ripple Editing**        | Editing mode that shifts downstream clips when inserting or deleting audio.                                    | `src/trackedit/internal/trackeditactionscontroller.cpp:40-60` |
| **Snap / Snapping**       | Constraint system to align clips or selections to grid, zero-crossings, or clip boundaries.                    | `src/projectscene/internal/projectsceneuiactions.cpp:120-130` |
| **EffectFamily**          | Enumeration for effect plugin type (Builtin, Nyquist, Extension, VST, etc.), used for filtering and loading.    | `src/effects/effects_base/internal/effectsprovider.cpp:90-150` |
| **RealtimeEffectState**   | Represents non-destructive realtime effects applied on tracks, managed in au3 backend.                         | `src/au3-realtime-effects/RealtimeEffectState.h` (not shown, referenced) |
| **Testflow**              | Muse Framework-based testing framework for scripted UI and integration tests.                                  | `CMakeLists.txt:130-145`                            |

---

This page provides a technical vocabulary framework to navigate Audacity's layered architecture, supporting efficient onboarding and understanding of audio editing, effect processing, and UI interaction flows.

---

**Sources:**  
[src/au3wrap/internal/domconverter.h:20-22](),  
[src/trackedit/itrackeditinteraction.h:18-118](),  
[src/trackedit/internal/trackeditoperationcontroller.cpp:10-180](),  
[src/trackedit/internal/trackeditactionscontroller.cpp:25-140](),  
[src/projectscene/internal/projectsceneuiactions.cpp:120-130](),  
[src/effects/effects_base/internal/effectsprovider.cpp:5-158](),  
[CMakeLists.txt:24-31](),  
[CMakeLists.txt:130-145]()