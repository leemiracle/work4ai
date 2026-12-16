<!-- source: DeepWiki mcp.deepwiki.com · repo perspective-dev/perspective · extra page Session Management · fetched 2026-11-19 -->

# Session Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rust/perspective-viewer/src/rust/components/plugin_selector.rs](rust/perspective-viewer/src/rust/components/plugin_selector.rs)
- [rust/perspective-viewer/src/rust/components/status_bar.rs](rust/perspective-viewer/src/rust/components/status_bar.rs)
- [rust/perspective-viewer/src/rust/config/view_config.rs](rust/perspective-viewer/src/rust/config/view_config.rs)
- [rust/perspective-viewer/src/rust/custom_elements/viewer.rs](rust/perspective-viewer/src/rust/custom_elements/viewer.rs)
- [rust/perspective-viewer/src/rust/custom_events.rs](rust/perspective-viewer/src/rust/custom_events.rs)
- [rust/perspective-viewer/src/rust/lib.rs](rust/perspective-viewer/src/rust/lib.rs)
- [rust/perspective-viewer/src/rust/presentation.rs](rust/perspective-viewer/src/rust/presentation.rs)
- [rust/perspective-viewer/src/rust/renderer.rs](rust/perspective-viewer/src/rust/renderer.rs)
- [rust/perspective-viewer/src/rust/session.rs](rust/perspective-viewer/src/rust/session.rs)
- [rust/perspective-viewer/src/rust/session/metadata.rs](rust/perspective-viewer/src/rust/session/metadata.rs)
- [rust/perspective-viewer/src/rust/session/view_subscription.rs](rust/perspective-viewer/src/rust/session/view_subscription.rs)
- [rust/perspective-viewer/src/rust/utils/mod.rs](rust/perspective-viewer/src/rust/utils/mod.rs)

</details>



The `Session` component in `rust/perspective-viewer` serves as the principal interface between the UI and the Perspective data engine. It manages the lifecycle of `Table` and `View` objects, maintains view configuration state (`ViewConfig`), handles error conditions with reconnection support, and coordinates event notifications to UI components. The Session acts as a state coordinator that ensures consistent data flow between user interactions, the underlying C++ engine, and the rendered visualization.

For information about the Renderer component that manages plugin lifecycle and drawing operations, see [6.4.2](). For details on the overall viewer component architecture, see [6.4]().

## Architecture Overview

The Session system is implemented as a reference-counted smart pointer wrapping immutable and mutable state. This design enables shared ownership across the application while centralizing data management logic.

Title: Session Structure and State
```mermaid
graph TB
    subgraph "Session Smart Pointer Structure"
        Session["Session<br/>(Rc wrapper)"]
        SessionHandle["SessionHandle<br/>(Immutable state)"]
        SessionData["SessionData<br/>(RefCell - Mutable state)"]
    end
    
    subgraph "Immutable State (SessionHandle)"
        PubSubTable["table_updated: PubSub"]
        PubSubLoaded["table_loaded: PubSub"]
        PubSubUnloaded["table_unloaded: PubSub"]
        PubSubCreated["view_created: PubSub"]
        PubSubConfig["view_config_changed: PubSub"]
        PubSubTitle["title_changed: PubSub"]
        PubSubStatusIndicatorClicked["status_indicator_clicked: PubSub"]
        ColumnStats["column_stats: RefCell<HashMap<String, ColumnStats>>"]
        CachedConfig["cached_config: RefCell<Option<PtrEqRc<ViewConfig>>>"]
        CachedMetadata["cached_metadata: RefCell<Option<SessionMetadataRc>>"]
        RunStateChanged["run_state_changed: PubSub<u32>"]
        InFlightRuns["in_flight_config_runs: Cell<u32>"]
    end
    
    subgraph "Mutable State (SessionData)"
        Client["client: Option<perspective_client::Client>"]
        Table["table: Option&lt;perspective_client::Table&gt;"]
        Metadata["metadata: SessionMetadata"]
        OldConfig["old_config: Option&lt;ViewConfig&gt;"]
        Config["config: ViewConfig"]
        ViewSub["view_sub: Option&lt;ViewSubscription&gt;"]
        Stats["stats: Option&lt;ViewStats&gt;"]
        IsLoading["is_loading: bool"]
        IsClean["is_clean: bool"]
        IsPaused["is_paused: bool"]
        ErrorState["error: Option&lt;TableErrorState&gt;"]
        Title["title: Option<String>"]
        LoadGen["load_generation: Cell<u32>"]
    end
    
    Session --> SessionHandle
    SessionHandle --> SessionData
    SessionHandle --> PubSubTable
    SessionHandle --> PubSubLoaded
    SessionHandle --> PubSubUnloaded
    SessionHandle --> PubSubCreated
    SessionHandle --> PubSubConfig
    SessionHandle --> PubSubTitle
    SessionHandle --> RunStateChanged
    SessionData --> Client
    SessionData --> Table
    SessionData --> Metadata
    SessionData --> Config
    SessionData --> ViewSub
    SessionData --> Stats
```

**Sources:** [rust/perspective-viewer/src/rust/session.rs:53-105](), [rust/perspective-viewer/src/rust/session.rs:110-141]()

### Core Components

| Component | Type | Purpose |
|-----------|------|---------|
| `Session` | `Rc<SessionHandle>` | Reference-counted wrapper enabling shared ownership [rust/perspective-viewer/src/rust/session.rs:187-187]() |
| `SessionHandle` | Struct | Contains immutable PubSub event channels and cached state [rust/perspective-viewer/src/rust/session.rs:53-131]() |
| `SessionData` | Struct | Wrapped in `RefCell` for interior mutability of engine state [rust/perspective-viewer/src/rust/session.rs:110-158]() |
| `SessionMetadata` | Struct | Schema and column type information from the current table [rust/perspective-viewer/src/rust/session/metadata.rs:35-35]() |
| `ViewSubscription` | Struct | Manages view lifecycle, update callbacks, and stats [rust/perspective-viewer/src/rust/session/view_subscription.rs:48-50]() |
| `TableErrorState` | Struct | Encapsulates an `ApiError` with an optional `ReconnectCallback` [rust/perspective-viewer/src/rust/session.rs:159-160]() |
| `ViewStats` | Struct | Snapshot of table/view dimensions and aggregation state [rust/perspective-viewer/src/rust/session/view_subscription.rs:27-33]() |
| `ColumnStats` | Struct | Per-column numeric stats sourced from `View::get_min_max` [rust/perspective-viewer/src/rust/session.rs:47-49]() |

## State Management

The Session manages multiple layers of state with different lifecycles and mutability requirements. It uses a monotone `load_generation` counter to identify the latest load request and prevent stale async operations from clobbering newer state [rust/perspective-viewer/src/rust/session.rs:126-131]().

### Table and View Lifecycle

The Session coordinates the creation and destruction of Perspective `Table` and `View` objects. It ensures that old views are deleted before new ones are created. The `view_created` signal fires only when a new engine `View` is constructed [rust/perspective-viewer/src/rust/session.rs:64-64](), while `commit_reconciled` fires once per run that reconciled config against state [rust/perspective-viewer/src/rust/session.rs:72-72]().

Title: View Creation Sequence
```mermaid
sequenceDiagram
    participant UI as PerspectiveViewerElement
    participant Session as Session
    participant Table as perspective_client::Table
    participant ViewSub as ViewSubscription
    participant View as perspective_client::View
    
    UI->>Session: load(table_or_client)
    Session->>Session: begin_pending_load()
    Session->>Table: get_schema()
    Table-->>Session: Schema
    Session->>Session: metadata::from_table()
    Session->>Session: table_loaded.emit()
    
    UI->>Session: validate()
    Session->>Session: metadata.update_expressions()
    Session-->>UI: ValidSession guard
    
    UI->>Session: create_view()
    Session->>Table: view(config)
    Table-->>Session: View
    Session->>ViewSub: new(view, config, callbacks)
    ViewSub->>View: on_update(callback)
    View-->>ViewSub: callback_id
    ViewSub->>View: dimensions()
    View-->>ViewSub: ViewStats
    Session->>Session: view_created.emit()
```

**Sources:** [rust/perspective-viewer/src/rust/session.rs:267-300](), [rust/perspective-viewer/src/rust/session.rs:786-874](), [rust/perspective-viewer/src/rust/session/metadata.rs:77-89](), [rust/perspective-viewer/src/rust/session/view_subscription.rs:107-146]()

### ViewConfig Validation

Before creating a View, the Session validates the `ViewConfig`. This involves checking column existence against `SessionMetadata` and validating expressions via the engine. 

The `SessionMetadata` object stores the `table_schema`, `view_schema`, and `expression_schema` [rust/perspective-viewer/src/rust/session/metadata.rs:65-73](). It provides methods like `get_column_table_type` to resolve column types across these different schemas [rust/perspective-viewer/src/rust/session/metadata.rs:207-217]().

**Sources:** [rust/perspective-viewer/src/rust/session/metadata.rs:1-170](), [rust/perspective-viewer/src/rust/session.rs:689-777]()

## Error Handling and Reconnection

The Session implements error handling with support for automatic reconnection. The `TableErrorState` struct encapsulates the error and an optional `ReconnectCallback` [rust/perspective-viewer/src/rust/session.rs:159-160](). When a table is errored, the session tracks this state to prevent invalid operations [rust/perspective-viewer/src/rust/session.rs:155-155]().

**Sources:** [rust/perspective-viewer/src/rust/session.rs:159-160](), [rust/perspective-viewer/src/rust/session.rs:332-359]()

## ViewSubscription Management

The `ViewSubscription` struct manages the Perspective `View` lifecycle. It uses a `LocalPollLoop` to handle update notifications from the engine [rust/perspective-viewer/src/rust/session/view_subscription.rs:125-131]().

Title: ViewSubscription Data Flow
```mermaid
graph TB
    subgraph "ViewSubscription (view_subscription.rs)"
        View["perspective_client::View"]
        Config["perspective_client::config::ViewConfig"]
        CallbackID["callback_id: Rc<Cell<u32>>"]
        OnStats["on_stats: Callback<ViewStats>"]
        OnUpdate["on_update: Option<Callback<()>>"]
    end
    
    subgraph "Event Handling"
        NewSubscription["new()"]
        OnViewUpdate["on_view_update()"]
        FetchDimensions["view.dimensions().await"]
        EmitStats["on_stats.emit(stats)"]
        InternalDelete["internal_delete()"]
    end
    
    NewSubscription --> View
    View -- "on_update event" --> OnViewUpdate
    OnViewUpdate --> FetchDimensions
    FetchDimensions --> EmitStats
    
    ViewSubscription -- "delete()" --> InternalDelete
    InternalDelete --> View
```

**Sources:** [rust/perspective-viewer/src/rust/session/view_subscription.rs:36-44](), [rust/perspective-viewer/src/rust/session/view_subscription.rs:53-80](), [rust/perspective-viewer/src/rust/session/view_subscription.rs:107-146]()

### ViewStats Structure

`ViewStats` provides a snapshot of the current view state:

| Field | Type | Purpose |
|-------|------|---------|
| `is_group_by` | `bool` | True if `group_by` is not empty [rust/perspective-viewer/src/rust/session/view_subscription.rs:74-74]() |
| `is_split_by` | `bool` | True if `split_by` is not empty [rust/perspective-viewer/src/rust/session/view_subscription.rs:75-75]() |
| `is_filtered` | `bool` | True if `virtual_rows != num_rows` [rust/perspective-viewer/src/rust/session/view_subscription.rs:73-73]() |
| `num_table_cells` | `Option<(u32, u32)>` | Table row/column count [rust/perspective-viewer/src/rust/session/view_subscription.rs:71-71]() |
| `num_view_cells` | `Option<(u32, u32)>` | View row/column count [rust/perspective-viewer/src/rust/session/view_subscription.rs:72-72]() |

**Sources:** [rust/perspective-viewer/src/rust/session/view_subscription.rs:27-33]()

## Configuration Operations

The Session provides methods for manipulating the `ViewConfig`. Updates are applied via `ViewConfigUpdate`. The `SessionHandle` tracks `in_flight_config_runs` to drive the "updating" spinner in the UI [rust/perspective-viewer/src/rust/session.rs:77-83]().

| Method | Purpose |
|--------|---------|
| `update_view_config` | Applies a `ViewConfigUpdate` [rust/perspective-viewer/src/rust/session.rs:595-609]() |
| `reset` | Resets state based on `ResetOptions` [rust/perspective-viewer/src/rust/session.rs:190-218]() |
| `set_title` | Updates the session title [rust/perspective-viewer/src/rust/session.rs:180-184]() |

**Sources:** [rust/perspective-viewer/src/rust/session.rs:180-218](), [rust/perspective-viewer/src/rust/session.rs:595-609]()

## Integration with Viewer Components

The Session is the source of truth for the `PerspectiveViewer` component. It is passed through `SessionProps` to child components like `StatusBar` [rust/perspective-viewer/src/rust/components/status_bar.rs:47-47]().

Title: Session Integration
```mermaid
graph TD
    subgraph "PerspectiveViewerElement (viewer.rs)"
        Elem["PerspectiveViewerElement"]
        S["Session"]
    end
    
    subgraph "Yew Components"
        V["PerspectiveViewer (Component)"]
        SB["StatusBar"]
    end
    
    Elem -- "root" --> V
    V -- "session_props" --> SB
    
    S -- "run_state_changed" --> SB:update_count
    S -- "title_changed" --> SB:title
```

**Sources:** [rust/perspective-viewer/src/rust/custom_elements/viewer.rs:160-170](), [rust/perspective-viewer/src/rust/components/status_bar.rs:37-77](), [rust/perspective-viewer/src/rust/session.rs:92-92]()

---

