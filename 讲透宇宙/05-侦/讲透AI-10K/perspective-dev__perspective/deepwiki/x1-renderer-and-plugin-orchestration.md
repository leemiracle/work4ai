<!-- source: DeepWiki mcp.deepwiki.com · repo perspective-dev/perspective · extra page Renderer and Plugin Orchestration · fetched 2026-11-19 -->

# Renderer and Plugin Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rust/perspective-viewer/src/rust/components/column_selector/aggregate_selector.rs](rust/perspective-viewer/src/rust/components/column_selector/aggregate_selector.rs)
- [rust/perspective-viewer/src/rust/components/containers/select.rs](rust/perspective-viewer/src/rust/components/containers/select.rs)
- [rust/perspective-viewer/src/rust/components/datetime_column_style.rs](rust/perspective-viewer/src/rust/components/datetime_column_style.rs)
- [rust/perspective-viewer/src/rust/components/modal.rs](rust/perspective-viewer/src/rust/components/modal.rs)
- [rust/perspective-viewer/src/rust/components/plugin_selector.rs](rust/perspective-viewer/src/rust/components/plugin_selector.rs)
- [rust/perspective-viewer/src/rust/components/status_bar.rs](rust/perspective-viewer/src/rust/components/status_bar.rs)
- [rust/perspective-viewer/src/rust/components/string_column_style.rs](rust/perspective-viewer/src/rust/components/string_column_style.rs)
- [rust/perspective-viewer/src/rust/custom_elements/debug_plugin.rs](rust/perspective-viewer/src/rust/custom_elements/debug_plugin.rs)
- [rust/perspective-viewer/src/rust/custom_elements/viewer.rs](rust/perspective-viewer/src/rust/custom_elements/viewer.rs)
- [rust/perspective-viewer/src/rust/custom_events.rs](rust/perspective-viewer/src/rust/custom_events.rs)
- [rust/perspective-viewer/src/rust/js/plugin.rs](rust/perspective-viewer/src/rust/js/plugin.rs)
- [rust/perspective-viewer/src/rust/lib.rs](rust/perspective-viewer/src/rust/lib.rs)
- [rust/perspective-viewer/src/rust/presentation.rs](rust/perspective-viewer/src/rust/presentation.rs)
- [rust/perspective-viewer/src/rust/renderer.rs](rust/perspective-viewer/src/rust/renderer.rs)
- [rust/perspective-viewer/src/rust/session.rs](rust/perspective-viewer/src/rust/session.rs)
- [rust/perspective-viewer/src/rust/session/metadata.rs](rust/perspective-viewer/src/rust/session/metadata.rs)
- [rust/perspective-viewer/src/rust/utils/mod.rs](rust/perspective-viewer/src/rust/utils/mod.rs)
- [rust/perspective-viewer/src/ts/extensions.ts](rust/perspective-viewer/src/ts/extensions.ts)
- [rust/perspective-viewer/src/ts/perspective-viewer.ts](rust/perspective-viewer/src/ts/perspective-viewer.ts)
- [rust/perspective-viewer/src/ts/plugin.ts](rust/perspective-viewer/src/ts/plugin.ts)

</details>



## Purpose and Scope

This document describes the `Renderer` component and its role in managing visualization plugins within `perspective-viewer`. The `Renderer` is responsible for:

- Maintaining a registry of available plugins (e.g., Datagrid, D3FC charts) via `PluginStore`.
- Activating and deactivating plugins based on user selection or state restoration.
- Orchestrating the render cycle, including `draw` calls, `update` cycles, and `resize` operations.
- Calculating and enforcing `RenderLimits` for performance optimization.
- Synchronizing plugin operations with the underlying data `View`.

The `Renderer` is implemented as a smart pointer to `RendererData`, allowing it to be shared across the Yew component hierarchy and custom element lifecycle.

**Sources:** [rust/perspective-viewer/src/rust/renderer.rs:13-18](), [rust/perspective-viewer/src/rust/renderer.rs:98-159]()

---

## Architecture Overview

The `Renderer` acts as the intermediary between the `Session` (data state) and the plugin Custom Elements (visual state). It manages a `DebounceMutex` to ensure that render operations are serialized and non-overlapping.

### Core Entities and Relationships

```mermaid
classDiagram
    class Renderer {
        +Rc~RendererData~ 0
        +new(viewer_elem)
        +delete()
        +update(view)
        +restyle_all(view)
        +metadata() Rc~PluginStaticConfig~
        +is_chart() bool
        +can_render_column_styles() bool
    }
    class RendererData {
        +RefCell~RendererMutData~ plugin_data
        +DebounceMutex draw_lock
        +PubSub~JsPerspectiveViewerPlugin~ plugin_changed
        +PubSub~()~ style_changed
        +PubSub~()~ reset_changed
        +PubSub~Option~ViewWindow~~ selection_changed
        +PubSub~ColumnConfigMap~ column_style_changed
        +PubSub~serde_json::Map~String, serde_json::Value~~ plugin_config_changed
        +Cell~bool~ render_warning
        +RefCell~Option~Callback~RenderLimits~~~ on_render_limits_changed
    }
    class RendererMutData {
        +HtmlElement viewer_elem
        +Rc~PluginStaticConfig~ metadata
        +PluginStore plugin_store
        +Option~usize~ plugins_idx
        +MovingWindowRenderTimer timer
        +Option~ViewWindow~ selection
        +Option~usize~ pending_plugin
        +HashMap~String, PluginScopedConfig~ plugin_states
    }
    class PluginStore {
        +Vec~JsPerspectiveViewerPlugin~ plugins
        +HashMap~String, Vec~String~~ plugin_records
    }
    class JsPerspectiveViewerPlugin {
        <<interface>>
        +get_static_config(): PluginStaticConfig
        +column_style_config(view_type, group): any
        +draw(view): Promise~void~
        +update(view): Promise~void~
        +clear(): Promise~void~
        +resize(view): Promise~void~
        +restyle(): void
        +restore(config): void
        +delete(): void
        +supports_streaming(): boolean
    }
    class PluginStaticConfig {
        +name: String
        +category: Option~String~
        +select_mode: ColumnSelectMode
        +priority: Option~i32~
        +can_render_column_styles: bool
        +config_column_names: Vec~String~
        +min_config_columns: Option~u32~
    }
    class PluginScopedConfig {
        +columns: ColumnConfigMap
        +plugin: serde_json::Map~String, serde_json::Value~
    }

    Renderer *-- RendererData
    RendererData *-- RendererMutData
    RendererData *-- DebounceMutex
    RendererMutData *-- PluginStore
    RendererMutData *-- PluginStaticConfig
    RendererMutData *-- PluginScopedConfig
    PluginStore "1" *-- "n" JsPerspectiveViewerPlugin
    JsPerspectiveViewerPlugin -- PluginStaticConfig
```

**Sources:** [rust/perspective-viewer/src/rust/renderer.rs:99-160](), [rust/perspective-viewer/src/ts/plugin.ts:80-165](), [rust/perspective-viewer/src/rust/js/plugin.rs:120-140]()

### Component Roles

| Component | Role | File |
|-----------|------|------|
| `Renderer` | Principal interface for triggering renders and managing plugin state. | [rust/perspective-viewer/src/rust/renderer.rs:98-159]() |
| `PluginStore` | Manages the collection of registered plugins and their metadata. | [rust/perspective-viewer/src/rust/renderer/plugin_store.rs]() |
| `MovingWindowRenderTimer` | Tracks render durations to calculate adaptive throttling. | [rust/perspective-viewer/src/rust/renderer/render_timer.rs]() |
| `DebounceMutex` | Ensures mutually exclusive access to the plugin's draw/update methods. | [rust/perspective-viewer/src/rust/utils/debounce.rs]() |
| `PluginScopedConfig` | Stores per-plugin configuration, including column styles and plugin-specific settings. | [rust/perspective-viewer/src/rust/renderer.rs:43-43]() |
| `PluginStaticConfig` | Static metadata about a plugin, such as its name, category, and capabilities. | [rust/perspective-viewer/src/rust/config.rs:100-110]() |

**Sources:** [rust/perspective-viewer/src/rust/renderer.rs:43-46](), [rust/perspective-viewer/src/rust/config.rs:100-110]()

---

## Plugin Management

### Registration and Discovery

Plugins are registered globally via `registerPlugin`, which adds them to the `PLUGIN_REGISTRY`. The `Renderer` initializes its `PluginStore` by querying this registry. The `PLUGIN_REGISTRY` is a `thread_local!` static variable. Each record stores the plugin's tag name and its `PluginStaticConfig`.

```mermaid
sequenceDiagram
    participant JS as Global JS
    participant PR as PLUGIN_REGISTRY
    participant R as Renderer
    participant PS as PluginStore
    participant PD as PluginRecord

    JS->>PR: registerPlugin(name: &str)
    activate PR
    PR->>PR: register_plugin(name)
    PR->>PR: Add to internal Vec
    deactivate PR

    Note over R: On Renderer Initialization
    R->>PS: new()
    activate PS
    PS->>PR: plugins()
    activate PR
    PR-->>PS: Vec<JsPerspectiveViewerPlugin>
    deactivate PR
    PS-->>R: PluginStore
    deactivate PS
```

**Sources:** [rust/perspective-viewer/src/rust/lib.rs:125-130](), [rust/perspective-viewer/src/rust/renderer/registry.rs:45-50](), [rust/perspective-viewer/src/rust/renderer/plugin_store.rs:20-35]()

### Activation Lifecycle

When a plugin is selected (either via the `PluginSelector` UI or `restore()`), it enters a "pending" state. The `Renderer` must resolve requirements before final activation.

1.  **Pending Selection**: The `pending_plugin` index is set in `RendererMutData`.
2.  **Activation**: `apply_pending_plugin()` swaps the active plugin, updates `metadata` in `RendererMutData`, and notifies subscribers via `plugin_changed`.
3.  **DOM Attachment**: `activate_plugin()` ensures the plugin's Custom Element is attached to the `viewer_elem` in the Shadow DOM.

**Sources:** [rust/perspective-viewer/src/rust/renderer.rs:157-159](), [rust/perspective-viewer/src/rust/renderer/activate.rs:20-50]()

---

## Render Orchestration

### Draw vs. Update

The `Renderer` distinguishes between a full `draw` (initialization) and an `update` (incremental data changes).

-   **`draw(view)`**: Used for new views or plugin changes. It acquires a lock and calls the plugin's `draw()` method. Implementations may treat `draw` as a "new data shape" license to reset zoom/scroll state.
-   **`update(view)`**: Used for data updates on the same `View`. It uses `debounce()` on the `draw_lock`, applying adaptive throttling based on the `MovingWindowRenderTimer`.

**Sources:** [rust/perspective-viewer/src/rust/js/plugin.rs:72-83](), [rust/perspective-viewer/src/rust/renderer.rs:100-102]()

### Adaptive Throttling

The `MovingWindowRenderTimer` prevents the UI from becoming unresponsive during high-frequency updates. It calculates a "throttle" period based on the last few render durations. If a render takes significant time, subsequent updates may be delayed to maintain a consistent frame rate.

**Sources:** [rust/perspective-viewer/src/rust/renderer/render_timer.rs:20-45](), [rust/perspective-viewer/src/rust/renderer.rs:47-47]()

---

## Render Limits Calculation

To maintain performance with large datasets, the `Renderer` calculates `RenderLimits`. This determines whether a plugin should receive the full dataset or a virtualized window.

```mermaid
flowchart TD
    A["Renderer::draw/update"] --> B["calculate_render_limits()"]
    B --> C{"Plugin.supports_streaming()?"}
    C -- "No" --> D["Limit = Total Rows/Cols"]
    C -- "Yes" --> E["Limit = Visible Viewport Rows/Cols"]
    D --> F["Plugin.draw(view, limits)"]
    E --> F
    F --> G["Emit on_render_limits_changed"]
```

The limits are calculated in `limits.rs`. If the plugin reports a `render_warning` requirement, the viewer may display a performance warning if the data volume exceeds the plugin's efficient threshold. The `on_render_limits_changed` PubSub is used to notify components like `StatusBar` to display this warning.

**Sources:** [rust/perspective-viewer/src/rust/renderer/limits.rs:20-60](), [rust/perspective-viewer/src/rust/renderer.rs:137-138](), [rust/perspective-viewer/src/rust/renderer.rs:115-118]()

---

## UI Components and Orchestration

### PluginSelector

The `PluginSelector` Yew component renders the list of available plugins. It uses `PluginSelectorProps` to receive the current `plugin_name` and `available_plugins` list.

**Sources:** [rust/perspective-viewer/src/rust/components/plugin_selector.rs:19-29]()

### Custom Events

The system wires internal Rust/Yew state changes into standard DOM `CustomEvent` objects. This allows external JavaScript to react to viewer changes.

| Event Name | Trigger | Source PubSub |
|------------|---------|---------------|
| `perspective-plugin-update` | Plugin changed | `renderer.plugin_changed` |
| `perspective-config-update` | View/Viewer config changed | `session.view_created`, `session.commit_reconciled` |
| `perspective-toggle-settings` | Settings panel opened/closed | `presentation.settings_open_changed` |
| `perspective-toggle-column-settings` | Column settings panel toggled | `presentation.column_settings_open_changed` |
| `perspective-select` | Selection changed | `renderer.selection_changed` |
| `perspective-status-indicator-click` | Status indicator clicked | `session.status_indicator_clicked` |

**Sources:** [rust/perspective-viewer/src/rust/custom_events.rs:34-45](), [rust/perspective-viewer/src/rust/custom_events.rs:131-139](), [rust/perspective-viewer/src/rust/custom_events.rs:147-160]()

### Resizing Orchestration

Resizing is handled via `resize()` and `presize()`. `presize` is specifically used when opening or closing UI panels (like the Settings panel) to coordinate the animation with the plugin's internal layout logic. It uses a `DebounceSlot` and `GeometryCmd` to coalesce multiple resize requests.

**Sources:** [rust/perspective-viewer/src/rust/renderer.rs:56-70](), [rust/perspective-viewer/src/rust/renderer.rs:129-135]()

---

## Data Flow Summary

```mermaid
sequenceDiagram
    participant PV as PerspectiveViewerElement
    participant S as Session
    participant R as Renderer
    participant P as JsPerspectiveViewerPlugin
    
    PV->>S: load(table/client)
    S->>S: create_view()
    S->>S: view_created.emit()
    S->>R: update(view)
    activate R
    R->>R: draw_lock.debounce()
    Note over R: Wait for Throttle (if needed)
    R->>R: calculate_render_limits()
    R->>P: update(view)
    activate P
    P-->>R: Promise resolved
    deactivate P
    R->>R: timer.capture_time()
    R->>R: on_render_limits_changed.emit()
    deactivate R
```

**Sources:** [rust/perspective-viewer/src/rust/custom_elements/viewer.rs:158-170](), [rust/perspective-viewer/src/rust/session.rs:64-72](), [rust/perspective-viewer/src/rust/renderer.rs:101-104]()

---

