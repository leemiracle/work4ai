<!-- source: DeepWiki mcp.deepwiki.com · repo rerun-io/rerun · page 5 Viewer Architecture · fetched 2026-11-19 -->

# Viewer Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ARCHITECTURE.md](ARCHITECTURE.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [crates/store/re_data_source/src/data_source.rs](crates/store/re_data_source/src/data_source.rs)
- [crates/store/re_data_source/src/lib.rs](crates/store/re_data_source/src/lib.rs)
- [crates/store/re_entity_db/src/chunk_requests.rs](crates/store/re_entity_db/src/chunk_requests.rs)
- [crates/store/re_entity_db/src/rrd_manifest_index.rs](crates/store/re_entity_db/src/rrd_manifest_index.rs)
- [crates/store/re_entity_db/src/rrd_manifest_index/chunk_prioritizer.rs](crates/store/re_entity_db/src/rrd_manifest_index/chunk_prioritizer.rs)
- [crates/store/re_entity_db/src/store_bundle.rs](crates/store/re_entity_db/src/store_bundle.rs)
- [crates/store/re_log_channel/Cargo.toml](crates/store/re_log_channel/Cargo.toml)
- [crates/store/re_log_channel/src/data_source_message.rs](crates/store/re_log_channel/src/data_source_message.rs)
- [crates/store/re_log_channel/src/lib.rs](crates/store/re_log_channel/src/lib.rs)
- [crates/store/re_log_channel/src/receiver.rs](crates/store/re_log_channel/src/receiver.rs)
- [crates/store/re_log_channel/src/receiver_set.rs](crates/store/re_log_channel/src/receiver_set.rs)
- [crates/store/re_log_channel/src/sender.rs](crates/store/re_log_channel/src/sender.rs)
- [crates/viewer/re_data_ui/src/entity_db_ui.rs](crates/viewer/re_data_ui/src/entity_db_ui.rs)
- [crates/viewer/re_data_ui/src/item_ui.rs](crates/viewer/re_data_ui/src/item_ui.rs)
- [crates/viewer/re_dataframe_ui/src/grid_view.rs](crates/viewer/re_dataframe_ui/src/grid_view.rs)
- [crates/viewer/re_dataframe_ui/src/preview_renderer.rs](crates/viewer/re_dataframe_ui/src/preview_renderer.rs)
- [crates/viewer/re_recording_panel/src/data.rs](crates/viewer/re_recording_panel/src/data.rs)
- [crates/viewer/re_recording_panel/src/recording_panel_ui.rs](crates/viewer/re_recording_panel/src/recording_panel_ui.rs)
- [crates/viewer/re_test_context/src/lib.rs](crates/viewer/re_test_context/src/lib.rs)
- [crates/viewer/re_ui/Cargo.toml](crates/viewer/re_ui/Cargo.toml)
- [crates/viewer/re_ui/data/dark_theme.ron](crates/viewer/re_ui/data/dark_theme.ron)
- [crates/viewer/re_ui/data/light_theme.ron](crates/viewer/re_ui/data/light_theme.ron)
- [crates/viewer/re_ui/examples/re_ui_example/main.rs](crates/viewer/re_ui/examples/re_ui_example/main.rs)
- [crates/viewer/re_ui/src/context_ext.rs](crates/viewer/re_ui/src/context_ext.rs)
- [crates/viewer/re_ui/src/design_tokens.rs](crates/viewer/re_ui/src/design_tokens.rs)
- [crates/viewer/re_ui/src/egui_ext/mod.rs](crates/viewer/re_ui/src/egui_ext/mod.rs)
- [crates/viewer/re_ui/src/icons.rs](crates/viewer/re_ui/src/icons.rs)
- [crates/viewer/re_ui/src/lib.rs](crates/viewer/re_ui/src/lib.rs)
- [crates/viewer/re_ui/src/ui_ext.rs](crates/viewer/re_ui/src/ui_ext.rs)
- [crates/viewer/re_viewer/Cargo.toml](crates/viewer/re_viewer/Cargo.toml)
- [crates/viewer/re_viewer/src/app_state.rs](crates/viewer/re_viewer/src/app_state.rs)
- [crates/viewer/re_viewer/src/lib.rs](crates/viewer/re_viewer/src/lib.rs)
- [crates/viewer/re_viewer/src/loading.rs](crates/viewer/re_viewer/src/loading.rs)
- [crates/viewer/re_viewer/src/prefetch_chunks.rs](crates/viewer/re_viewer/src/prefetch_chunks.rs)
- [crates/viewer/re_viewer/src/ui/top_panel.rs](crates/viewer/re_viewer/src/ui/top_panel.rs)
- [crates/viewer/re_viewer/src/viewer_analytics/event.rs](crates/viewer/re_viewer/src/viewer_analytics/event.rs)
- [crates/viewer/re_viewer/src/web_tools.rs](crates/viewer/re_viewer/src/web_tools.rs)
- [crates/viewer/re_viewer/tests/blueprint_test.rs](crates/viewer/re_viewer/tests/blueprint_test.rs)
- [crates/viewer/re_viewer/tests/time_control_blueprint_test.rs](crates/viewer/re_viewer/tests/time_control_blueprint_test.rs)
- [crates/viewer/re_viewer_context/src/command_sender.rs](crates/viewer/re_viewer_context/src/command_sender.rs)
- [crates/viewer/re_viewer_context/src/item_collection.rs](crates/viewer/re_viewer_context/src/item_collection.rs)
- [crates/viewer/re_viewer_context/src/open_url.rs](crates/viewer/re_viewer_context/src/open_url.rs)
- [crates/viewer/re_viewer_context/src/store_hub.rs](crates/viewer/re_viewer_context/src/store_hub.rs)
- [crates/viewer/re_viewer_context/src/time_control/command.rs](crates/viewer/re_viewer_context/src/time_control/command.rs)
- [crates/viewer/re_viewer_context/src/time_control/mod.rs](crates/viewer/re_viewer_context/src/time_control/mod.rs)
- [crates/viewer/re_viewer_context/src/view/view_states.rs](crates/viewer/re_viewer_context/src/view/view_states.rs)
- [crates/viewer/re_viewer_context/src/viewer_context.rs](crates/viewer/re_viewer_context/src/viewer_context.rs)
- [deny.toml](deny.toml)
- [examples/rust/clock/Cargo.toml](examples/rust/clock/Cargo.toml)
- [examples/rust/dna/Cargo.toml](examples/rust/dna/Cargo.toml)
- [examples/rust/extend_viewer_ui/Cargo.toml](examples/rust/extend_viewer_ui/Cargo.toml)
- [examples/rust/minimal/Cargo.toml](examples/rust/minimal/Cargo.toml)
- [examples/rust/minimal_options/Cargo.toml](examples/rust/minimal_options/Cargo.toml)
- [examples/rust/minimal_serve/Cargo.toml](examples/rust/minimal_serve/Cargo.toml)
- [examples/rust/objectron/Cargo.toml](examples/rust/objectron/Cargo.toml)
- [examples/rust/raw_mesh/Cargo.toml](examples/rust/raw_mesh/Cargo.toml)
- [examples/rust/template/Cargo.toml](examples/rust/template/Cargo.toml)
- [rerun_py/Cargo.toml](rerun_py/Cargo.toml)

</details>



## Purpose and Scope

This document describes the technical architecture of the Rerun Viewer application, covering the native and web implementations. It focuses on the core data structures, UI organization, state management, and data flow from storage to visualization.

For details on application lifecycle and state, see [Application Structure](#5.1). For information on the view system and UI panels, see [View System and UI Panels](#5.2). For details on the blueprint system, see [Blueprint System](#5.3). For the rendering engine, see [Rendering Engine](#5.4).

---

## Core Components Overview

The Rerun Viewer is built around three primary architectural pillars: the `App` structure (application lifecycle), `StoreHub` (data management), and `ViewerContext` (per-frame rendering context).

Title: Viewer Architecture Overview
```mermaid
graph TB
    App["App (re_viewer::app::App)"]
    AppState["AppState (re_viewer::app_state::AppState)"]
    StoreHub["StoreHub (re_viewer_context::store_hub::StoreHub)"]
    CommandChannel["CommandChannel (re_viewer_context::command_sender)"]
    
    subgraph "Per-Frame Context"
        ViewerContext["ViewerContext (re_viewer_context::viewer_context::ViewerContext)"]
        AppContext["AppContext (re_viewer_context::app_context::AppContext)"]
        ActiveStoreContext["ActiveStoreContext (re_viewer_context::active_store_context::ActiveStoreContext)"]
    end
    
    subgraph "UI Rendering"
        Panels["UI Panels (SelectionPanel, TimePanel, etc.)"]
        Viewport["Viewport (re_viewport::ViewportUi)"]
        Views["Views (re_view_spatial, re_view_time_series, etc.)"]
    end
    
    App --> AppState
    App --> StoreHub
    App --> CommandChannel
    
    App --> ViewerContext
    ViewerContext --> AppContext
    ViewerContext --> ActiveStoreContext
    
    StoreHub --> ActiveStoreContext
    
    ViewerContext --> Panels
    ViewerContext --> Viewport
    Viewport --> Views
```
Sources: [crates/viewer/re_viewer/src/lib.rs:67-68](), [crates/viewer/re_viewer/src/app_state.rs:44-124](), [crates/viewer/re_viewer_context/src/store_hub.rs:107-135](), [crates/viewer/re_test_context/src/lib.rs:22-28]()

---

## Application Structure

### App: Main Application Entry Point

The `App` struct is the root of the viewer application, implementing the `eframe::App` trait for both native and web platforms. It manages the high-level lifecycle, command routing, and resource ownership. On web, the application is initialized via the `web` module [crates/viewer/re_viewer/src/lib.rs:108-109]().

Title: App Ownership Structure
```mermaid
graph LR
    subgraph "App Ownership"
        App["App (re_viewer::app::App)"]
        StartupOptions["StartupOptions (re_viewer::startup_options::StartupOptions)"]
        AppState["AppState (re_viewer::app_state::AppState)"]
        StoreHub["StoreHub (re_viewer_context::store_hub::StoreHub)"]
        CommandChannels["CommandSender / CommandReceiver"]
        ViewClassRegistry["ViewClassRegistry (re_viewer_context::view::ViewClassRegistry)"]
    end
    
    App --> StartupOptions
    App --> AppState
    App --> StoreHub
    App --> CommandChannels
    App --> ViewClassRegistry
```
Sources: [crates/viewer/re_viewer/src/lib.rs:67-75](), [crates/viewer/re_viewer/src/app_state.rs:44-124](), [crates/viewer/re_viewer/src/startup_options.rs:1-10]()

For details on application lifecycle, command processing, and navigation, see [Application Structure](#5.1).

---

## Data Management: StoreHub

The `StoreHub` is the central data management abstraction, tracking all recordings and blueprints. It provides the interface to resolve which data should be active based on the current `Route`.

### StoreHub Architecture

Key responsibilities of `StoreHub`:
- **Store Bundle**: Manages the `StoreBundle` which aggregates `EntityDb` instances [crates/viewer/re_viewer_context/src/store_hub.rs:118-118]().
- **Blueprint Management**: Tracks active and default blueprints per `ApplicationId` [crates/viewer/re_viewer_context/src/store_hub.rs:111-112]().
- **Persistence**: Handles loading and saving blueprints via `BlueprintPersistence` callbacks [crates/viewer/re_viewer_context/src/store_hub.rs:109-109]().
- **Caching**: Manages `StoreCache` instances for viewer-specific state like image/video decodes [crates/viewer/re_viewer_context/src/store_hub.rs:125-125]().

Sources: [crates/viewer/re_viewer_context/src/store_hub.rs:107-135](), [crates/viewer/re_viewer_context/src/store_hub.rs:171-177]()

---

## ViewerContext: Per-Frame Rendering Context

`ViewerContext` provides immutable access to all data needed for rendering a single frame. It bridges the gap between the persistent application state and the immediate-mode UI.

| Field | Type | Description |
|-------|------|-------------|
| `app_ctx` | `AppContext` | Shared context across all parts of the viewer. |
| `query_results` | `HashMap<ViewId, DataQueryResult>` | Pre-computed results for all views in the current frame. |
| `time_ctrl` | `&TimeControl` | UI config for the current recording timeline. |
| `store_context` | `&ActiveStoreContext` | References to the active recording and blueprint `EntityDb`. |

Sources: [crates/viewer/re_test_context/src/lib.rs:22-28](), [crates/viewer/re_viewer/src/app_state.rs:17-24]()

---

## Remote Data Integration: Redap Browser

The viewer integrates with remote Rerun Data API (Redap) servers. This is managed via `RedapServers` in the `AppState` [crates/viewer/re_viewer/src/app_state.rs:73-73]().

- **Server Browsing**: The `re_redap_browser` crate provides UI for exploring remote catalogs and datasets.
- **Credential Management**: Handled via `re_auth` [crates/viewer/re_viewer/src/lib.rs:62-62]() and passed to the viewer via `ConnectionRegistryHandle` [crates/viewer/re_test_context/src/lib.rs:79-79]().
- **Web Integration**: The viewer handles remote data sources via `re_data_source` and `re_redap_client` [crates/viewer/re_viewer/Cargo.toml:73-89]().

Sources: [crates/viewer/re_viewer/src/app_state.rs:72-73](), [crates/viewer/re_viewer/Cargo.toml:88-89]()

---

## UI and View System

The Rerun Viewer UI is a composition of specialized panels and a central viewport.

- **Panels**: Includes the `SelectionPanel`, `TimePanel`, `BlueprintTree`, and `RecordingPanel` [crates/viewer/re_viewer/src/app_state.rs:58-64]().
- **View System**: A plugin architecture where different `ViewClass` implementations (Spatial, TimeSeries, etc.) handle data visualization [crates/viewer/re_viewer/Cargo.toml:102-111]().
- **Blueprint**: A specialized `EntityDb` that stores the layout and configuration of the viewer.
- **Design Tokens**: The UI uses a unified system for colors, spacing, and icons defined in `re_ui` [crates/viewer/re_ui/src/ui_ext.rs:25-27]().

For more details, see:
- [View System and UI Panels](#5.2) — For details on how data is transformed into visual primitives.
- [Blueprint System](#5.3) — For details on how layouts are persisted and modified.
- [Rendering Engine](#5.4) — For details on the underlying `wgpu` renderer.

---

## Data Fetching and Prefetching

The viewer implements sophisticated prefetching to ensure a smooth experience when browsing remote data.
- **RrdManifestIndex**: Tracks which chunks are available on the server and which are already loaded [crates/store/re_entity_db/src/rrd_manifest_index.rs:113-150]().
- **ChunkPrioritizer**: Calculates the priority of missing chunks based on the current time cursor and visible entities [crates/store/re_entity_db/src/rrd_manifest_index.rs:127-127]().
- **Loading State**: Chunks transition from `Unloaded` to `InTransit` to `FullyLoaded` [crates/store/re_entity_db/src/rrd_manifest_index.rs:32-48]().

Sources: [crates/store/re_entity_db/src/rrd_manifest_index.rs:113-150](), [crates/viewer/re_viewer/src/prefetch_chunks.rs:1-10]()

---

## Memory Management

The viewer monitors memory usage and performs garbage collection on the `ChunkStore` when limits are reached.
- **Store Stats**: `StoreHub` tracks statistics for each recording and blueprint, including query cache and VRAM usage [crates/viewer/re_viewer_context/src/store_hub.rs:182-191]().
- **Garbage Collection**: Uses `GarbageCollectionOptions` to purge old data while respecting memory targets [crates/viewer/re_viewer_context/src/store_hub.rs:8-11]().
- **External Memory**: The viewer tracks external memory users to maintain a global budget [crates/viewer/re_viewer/src/external_memory.rs:1-10]().

Sources: [crates/viewer/re_viewer_context/src/store_hub.rs:194-200](), [crates/viewer/re_viewer/src/lib.rs:38-38]()

---

