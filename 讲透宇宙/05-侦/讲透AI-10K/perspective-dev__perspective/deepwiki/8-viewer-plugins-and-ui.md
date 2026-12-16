<!-- source: DeepWiki mcp.deepwiki.com · repo perspective-dev/perspective · page 8 Viewer Plugins and UI · fetched 2026-11-19 -->

# Viewer Plugins and UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rust/perspective-viewer/src/rust/components/column_selector/aggregate_selector.rs](rust/perspective-viewer/src/rust/components/column_selector/aggregate_selector.rs)
- [rust/perspective-viewer/src/rust/components/containers/select.rs](rust/perspective-viewer/src/rust/components/containers/select.rs)
- [rust/perspective-viewer/src/rust/components/datetime_column_style.rs](rust/perspective-viewer/src/rust/components/datetime_column_style.rs)
- [rust/perspective-viewer/src/rust/components/modal.rs](rust/perspective-viewer/src/rust/components/modal.rs)
- [rust/perspective-viewer/src/rust/components/string_column_style.rs](rust/perspective-viewer/src/rust/components/string_column_style.rs)
- [rust/perspective-viewer/src/rust/custom_elements/debug_plugin.rs](rust/perspective-viewer/src/rust/custom_elements/debug_plugin.rs)
- [rust/perspective-viewer/src/rust/js/plugin.rs](rust/perspective-viewer/src/rust/js/plugin.rs)
- [rust/perspective-viewer/src/ts/extensions.ts](rust/perspective-viewer/src/ts/extensions.ts)
- [rust/perspective-viewer/src/ts/perspective-viewer.ts](rust/perspective-viewer/src/ts/perspective-viewer.ts)
- [rust/perspective-viewer/src/ts/plugin.ts](rust/perspective-viewer/src/ts/plugin.ts)

</details>



Perspective provides a powerful and extensible visualization system through its viewer plugins and UI components. This section offers a high-level overview of how these components work together to display and interact with data. It covers the core plugin architecture, the built-in datagrid and charting plugins, the workspace layout manager for multi-viewer dashboards, and framework integrations like React. Detailed explanations for each topic are provided in their respective child pages.

## Viewer Configuration and State

The state and behavior of a Perspective viewer are managed through configuration objects. The `ViewerConfig` defines the overall settings for a `<perspective-viewer>` instance, including the selected plugin, column configurations, and other display properties. This configuration can be serialized and restored via `save()` and `restore()` methods, allowing users to save and share their visualization setups [rust/perspective-viewer/src/ts/plugin.ts:51-55]().

For details, see [Viewer Configuration and State](#8.1).

Sources:
- [rust/perspective-viewer/src/ts/perspective-viewer.ts:51-52]()
- [rust/perspective-viewer/src/ts/plugin.ts:51-55]()

## Plugin Architecture

Perspective's visualization capabilities are built on a plugin system. Each plugin is a custom HTML element that implements the `IPerspectiveViewerPlugin` interface [rust/perspective-viewer/src/ts/plugin.ts:80-205]() and is responsible for rendering data provided by a `View` object. The core `perspective-viewer` element acts as a container, managing the lifecycle of these plugins and providing them with data updates.

### Plugin Interface

The `IPerspectiveViewerPlugin` interface defines the contract for any Perspective viewer plugin. Key methods include:
- `get_static_config()`: Returns static metadata about the plugin, such as its name and supported column types [rust/perspective-viewer/src/ts/plugin.ts:86-86]().
- `draw(view: View)`: Renders the plugin's visualization based on a **new** engine `View` [rust/perspective-viewer/src/ts/plugin.ts:131-131]().
- `update(view: View)`: Updates the visualization when the underlying data or style changes but the `View` remains the same [rust/perspective-viewer/src/ts/plugin.ts:145-145]().
- `clear()`: Clears the plugin's display [rust/perspective-viewer/src/ts/plugin.ts:160-160]().
- `resize(view: View)`: Handles geometry or visibility changes [rust/perspective-viewer/src/ts/plugin.ts:170-170]().
- `restore(config: any)` / `save()`: State transfer methods for persisting plugin-specific settings [rust/perspective-viewer/src/ts/plugin.ts:188-198]().

The `PerspectiveDebugPluginElement` [rust/perspective-viewer/src/rust/custom_elements/debug_plugin.rs:33-35]() serves as the default implementation and base class for custom plugins.

### Plugin Interaction Logic

```mermaid
graph TD
    subgraph "Custom Element Space"
        A["<perspective-viewer>"] -- "calls" --> B["IPerspectiveViewerPlugin"]
        B -- "defines" --> C["draw(view)"]
        B -- "defines" --> D["update(view)"]
        B -- "defines" --> E["resize(view)"]
    end

    subgraph "Rust/Yew Renderer Space"
        F["Renderer"] -- "manages" --> G["JsPerspectiveViewerPlugin"]
        G -- "maps to" --> B
        F -- "triggers" --> H["RenderGuard"]
    end

    subgraph "Data Space"
        I["JsViewWindow"] -- "provides data to" --> C
        I -- "provides data to" --> D
    end

    H -- "serializes calls to" --> G
```
**Diagram: Plugin Interaction and Rendering Flow**

For details, see [Plugin Architecture](#8.2).

Sources:
- [rust/perspective-viewer/src/ts/plugin.ts:80-205]()
- [rust/perspective-viewer/src/rust/js/plugin.rs:120-130]()
- [rust/perspective-viewer/src/rust/custom_elements/debug_plugin.rs:33-35]()

## Datagrid Plugin

The Datagrid plugin (`<perspective-viewer-datagrid>`) provides a high-performance tabular display. It integrates with `regular-table` for efficient rendering of large datasets and supports features like sorting, filtering, and column styling. The plugin handles user interactions such as cell clicks, which emit `perspective-click` events containing row and configuration data [rust/perspective-viewer/src/ts/extensions.ts:74-79]().

For details, see [Datagrid Plugin](#8.3).

Sources:
- [rust/perspective-viewer/src/ts/perspective-viewer.ts:34-34]()
- [rust/perspective-viewer/src/ts/extensions.ts:74-79]()

## Charts Plugin

The Charts plugin (`<perspective-viewer-charts>`) offers interactive visualizations leveraging WebGL. It includes chart types such as scatter plots, line charts, and treemaps. The interaction system allows for complex selections that can be communicated back to the viewer via `PerspectiveSelectDetail` [rust/perspective-viewer/src/ts/extensions.ts:23-53]().

For details, see [Charts Plugin](#8.4).

Sources:
- [rust/perspective-viewer/src/ts/extensions.ts:23-53]()

## Plugin Render Limits

Perspective implements render limits to maintain responsiveness. These limits prevent plugins from attempting to render millions of points in a browser, instead utilizing windowing or sampling. The `Renderer` in the Rust layer calculates these limits before dispatching to the plugin's `update` or `draw` methods [rust/perspective-viewer/src/rust/js/plugin.rs:88-89]().

For details, see [Plugin Render Limits](#8.5).

Sources:
- [rust/perspective-viewer/src/rust/js/plugin.rs:88-89]()

## Workspace (Multi-Panel Layout)

The Workspace system (integrated into the `perspective-viewer` Rust crate) manages multi-panel layouts. It coordinates multiple viewer instances, allowing for master/detail relationships where selecting data in one panel filters another. It uses `PerspectiveSelectDetail` to handle global filtering across panels [rust/perspective-viewer/src/ts/extensions.ts:23-53]().

### Workspace Entity Mapping
```mermaid
graph LR
    subgraph "Logic Entities"
        A["WorkspaceConfig"] -- "contains" --> B["ViewerConfig"]
        C["PerspectiveSelectDetail"] -- "filters" --> D["Global Filter"]
    end

    subgraph "Code Entities"
        E["rust/perspective-viewer/src/ts/ts-rs/WorkspaceConfig.d.ts"]
        F["rust/perspective-viewer/src/ts/extensions.ts:PerspectiveSelectDetail"]
        G["rust/perspective-viewer/src/rust/components/column_selector/aggregate_selector.rs"]
    end

    A -.-> E
    C -.-> F
    D -.-> G
```
**Diagram: Workspace Logic to Code Mapping**

For details, see [Workspace (Multi-Panel Layout)](#8.6).

Sources:
- [rust/perspective-viewer/src/ts/perspective-viewer.ts:53-54]()
- [rust/perspective-viewer/src/ts/extensions.ts:23-53]()

## React Bindings

The `@perspective-dev/react` package provides React components. These bindings handle the registration of the `perspective-viewer` custom element and expose properties for declarative configuration. The bindings use `JsxPerspectiveViewerElement` to provide type safety for React 18 and 19 [rust/perspective-viewer/src/ts/extensions.ts:103-151]().

For details, see [React Bindings](#8.7).

Sources:
- [rust/perspective-viewer/src/ts/extensions.ts:103-151]()

## JupyterLab Extension

The `@perspective-dev/jupyterlab` extension integrates Perspective into notebooks via `@perspective-dev/anywidget`. This allows `PerspectiveWidget` to bridge the Python `Table` state with the browser-based `perspective-viewer` UI.

For details, see [JupyterLab Extension](#8.8).

---

