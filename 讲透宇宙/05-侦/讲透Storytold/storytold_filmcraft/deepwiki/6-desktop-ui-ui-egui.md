<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/filmcraft · page 6 Desktop UI (ui-egui) · fetched 2026-11-16 -->

# Desktop UI (ui-egui)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ui-egui/examples/bench_playback.rs](crates/ui-egui/examples/bench_playback.rs)
- [crates/ui-egui/src/control.rs](crates/ui-egui/src/control.rs)
- [crates/ui-egui/src/frames.rs](crates/ui-egui/src/frames.rs)
- [crates/ui-egui/src/lib.rs](crates/ui-egui/src/lib.rs)
- [crates/ui-egui/src/menus.rs](crates/ui-egui/src/menus.rs)
- [crates/ui-egui/src/panels/dialogs.rs](crates/ui-egui/src/panels/dialogs.rs)
- [crates/ui-egui/src/panels/graphics.rs](crates/ui-egui/src/panels/graphics.rs)
- [crates/ui-egui/src/panels/mod.rs](crates/ui-egui/src/panels/mod.rs)
- [crates/ui-egui/src/panels/monitor.rs](crates/ui-egui/src/panels/monitor.rs)
- [crates/ui-egui/src/panels/project.rs](crates/ui-egui/src/panels/project.rs)
- [crates/ui-egui/src/panels/timeline.rs](crates/ui-egui/src/panels/timeline.rs)
- [crates/ui-egui/src/state.rs](crates/ui-egui/src/state.rs)

</details>



## Purpose and Scope

The `ui-egui` crate provides the desktop graphical user interface for FilmCraft, built using the `egui` immediate-mode GUI framework. Designed to be thin, the frontend owns only presentation state, GPU textures, the playback clock, and control-channel handlers [crates/ui-egui/src/lib.rs:1-5](). All state mutations and project alterations are routed directly through `filmcraft_engine::Session::execute` [crates/ui-egui/src/lib.rs:3-5](). 

The core application container struct is `FilmcraftApp`, which manages the `Session`, presentation state via `UiState`, a background `FrameServer` for frame rendering, audio output hooks, and automation registries [crates/ui-egui/src/lib.rs:139-160]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Input / Agent Control"] --> UI["UI Frontend Layer"]
        UI --> Engine["Engine Session"]
    end
    subgraph "Code Entity Space"
        User -->|Events| App["crate::FilmcraftApp"]
        App -->|Dispatch| State["crate::state::UiState"]
        App -->|Session Command| Sess["filmcraft_engine::Session"]
        App -->|Frame Fetch| Frames["crate::frames::FrameServer"]
    end
    style App fill:#f9f,stroke:#333,stroke-width:2px
    style Sess fill:#bbf,stroke:#333,stroke-width:2px
    style Frames fill:#bfb,stroke:#333,stroke-width:2px
```
*Sources: [crates/ui-egui/src/lib.rs:1-160](), [crates/ui-egui/src/state.rs:1-28]*

---

## 6.1 App Shell, State & Docking

The application lifecycle, window shell, docking layout, themes, icons, header modes, internationalization, and crash recovery mechanisms are managed within the app shell components. `FilmcraftApp` coordinates initialization, window resizing, audio device bindings via the `AudioOut` trait [crates/ui-egui/src/lib.rs:42-58](), and host dialog hooks (`HostHooks`) [crates/ui-egui/src/lib.rs:73-92]().

Non-project presentation properties—such as active tool modes (`Tool`), view scaling, timeline zoom/scroll offsets, and layout panel arrangements—are stored in `UiState` and serialized for configuration and control channel persistence [crates/ui-egui/src/state.rs:1-28]().

For deep technical details on the app shell, state management, tool modes, docking configurations, themes, icons, header states, localization, and crash handlers, see [App Shell, State & Docking](#6.1).

```mermaid
graph TD
    App["FilmcraftApp"] --> State["UiState"]
    State --> Tool["Tool Modes (Tool)"]
    State --> Timeline["TimelineView"]
    App --> Hooks["HostHooks"]
    App --> Audio["AudioOut"]
    style App fill:#fff,stroke:#333,stroke-width:1px
    style State fill:#fff,stroke:#333,stroke-width:1px
```
*Sources: [crates/ui-egui/src/lib.rs:42-160](), [crates/ui-egui/src/state.rs:1-28]*

---

## 6.2 Panels Reference

The UI presents an array of modular panels, including the Timeline, Source and Program Monitors, Project Bin manager, Effect Controls, Audio Track and Clip Mixers, Lumetri Color and Scopes, Essential Graphics, and media browsers [crates/ui-egui/src/panels/mod.rs:57-88](). 

Panels communicate layout interactions and drag-and-drop operations (such as dragging project items or effects onto the timeline) through transient temporary data contexts in `egui` [crates/ui-egui/src/panels/mod.rs:1-3]().

For detailed breakdowns of each panel's internal architecture, controls, mouse gestures, and layout logic, see [Panels Reference](#6.2).

```mermaid
graph TD
    PanelDispatch["panels::show"] --> Timeline["timeline::show"]
    PanelDispatch --> Monitor["monitor::show"]
    PanelDispatch --> Project["project::show"]
    PanelDispatch --> Effects["effects::show"]
    PanelDispatch --> Mixer["mixer::track_mixer"]
    style PanelDispatch fill:#fff,stroke:#333,stroke-width:1px
```
*Sources: [crates/ui-egui/src/panels/mod.rs:57-88](), [crates/ui-egui/src/panels/timeline.rs:155-161]*

---

## 6.3 Frame Server & Playback Performance

Background frame rendering, thumbnail generation, and playback prefetching are handled by the `FrameServer` [crates/ui-egui/src/frames.rs:1-9](). Worker threads evaluate prioritize jobs based on screen visibility and playback vectors, caching results in a byte-budgeted cache indexed by `FrameKey` structs [crates/ui-egui/src/frames.rs:1-50]().

Performance metrics, including frame decode and render timings, request hit rates, and recent job durations, are continuously tracked via `FrameStats` to support benchmarking and performance overlays [crates/ui-egui/src/frames.rs:97-148]().

For full details on worker thread scheduling, `FrameKey` cache eviction policies, playback resolution scaling, draft decoding modes, and performance benchmarking, see [Frame Server & Playback Performance](#6.3).

```mermaid
graph TD
    UIReq["Monitor / Playback Request"] --> FS["FrameServer"]
    FS --> WorkerPool["Background Worker Threads"]
    WorkerPool --> Cache["Byte-Budgeted Cache (FrameKey)"]
    Cache --> UI["UI Presentation Texture"]
    style FS fill:#fff,stroke:#333,stroke-width:1px
    style Cache fill:#fff,stroke:#333,stroke-width:1px
```
*Sources: [crates/ui-egui/src/frames.rs:1-98](), [crates/ui-egui/src/panels/monitor.rs:1-7]*

---

## 6.4 Menus & UI Commands

Frontend actions, view toggles, panel shortcuts, and menu layouts are organized via the `UI_COMMANDS` constant array and dispatched through `menus::invoke` [crates/ui-egui/src/menus.rs:1-4](). This system bridges native OS menu bars, keyboard shortcut bindings, and programmatic control requests from external automation agents.

For complete specifications on the `UI_COMMANDS` registry, menu tree dispatch structures, native menu event bridging, and automation identifiers, see [Menus & UI Commands](#6.4).

```mermaid
graph TD
    InputSrc["User Shortcut / Native Menu / Control Request"] --> Invoke["menus::invoke"]
    Invoke --> UICom["UI_COMMANDS Registry"]
    Invoke --> EngineSess["Session Execution"]
    style Invoke fill:#fff,stroke:#333,stroke-width:1px
    style UICom fill:#fff,stroke:#333,stroke-width:1px
```
*Sources: [crates/ui-egui/src/menus.rs:1-24](), [crates/ui-egui/src/control.rs:84-95]*

---

