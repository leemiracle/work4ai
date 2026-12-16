<!-- source: DeepWiki mcp.deepwiki.com · repo perspective-dev/perspective · page 9 Configuration and State · fetched 2026-11-19 -->

# Configuration and State

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rust/perspective-client/src/rust/config/view_config.rs](rust/perspective-client/src/rust/config/view_config.rs)
- [rust/perspective-server/cpp/perspective/src/include/perspective/config.h](rust/perspective-server/cpp/perspective/src/include/perspective/config.h)
- [rust/perspective-server/cpp/perspective/src/include/perspective/view_config.h](rust/perspective-server/cpp/perspective/src/include/perspective/view_config.h)
- [rust/perspective-viewer/src/rust/components/form/debug.rs](rust/perspective-viewer/src/rust/components/form/debug.rs)
- [rust/perspective-viewer/src/rust/components/settings_panel.rs](rust/perspective-viewer/src/rust/components/settings_panel.rs)
- [rust/perspective-viewer/src/rust/config/view_config.rs](rust/perspective-viewer/src/rust/config/view_config.rs)
- [rust/perspective-viewer/src/rust/session/column_defaults_update.rs](rust/perspective-viewer/src/rust/session/column_defaults_update.rs)
- [rust/perspective-viewer/src/rust/session/props.rs](rust/perspective-viewer/src/rust/session/props.rs)
- [rust/perspective-viewer/src/rust/session/replace_expression_update.rs](rust/perspective-viewer/src/rust/session/replace_expression_update.rs)
- [rust/perspective-viewer/src/rust/session/view_subscription.rs](rust/perspective-viewer/src/rust/session/view_subscription.rs)
- [rust/perspective-viewer/test/js/column_settings/sidebar.spec.ts](rust/perspective-viewer/test/js/column_settings/sidebar.spec.ts)

</details>



This document describes the configuration system that controls how Perspective displays and processes data. Configuration in Perspective consists of two primary structures: `ViewConfig` (data processing configuration) and `ViewerConfig` (complete UI state including `ViewConfig`). These configurations control aggregations, filters, sorting, grouping, column visibility, plugin selection, themes, and all other visual and computational aspects of the viewer.

For information about how the Session manages state lifecycle and subscriptions, see [Session Management](#6.4.1). For details on how plugins use configuration, see [Datagrid Plugin](#8.3).

---

## Configuration Architecture Overview

Configuration in Perspective follows a hierarchical structure where `ViewerConfig` wraps `ViewConfig` along with viewer-specific settings. The system is designed to allow partial updates through `ViewConfigUpdate` and `ViewerConfigUpdate` structs, which use optional fields to represent incremental changes.

### Configuration Hierarchy and Data Flow

Perspective bridges the gap between high-level user intent and low-level engine execution through a structured configuration flow.

```mermaid
graph TB
    UserAction["User Interaction<br/>(UI, API calls)"]
    
    subgraph "Configuration Layer"
        ViewerConfig["ViewerConfig<br/>rust/perspective-viewer/src/rust/config/viewer_config.rs"]
        ViewConfig["ViewConfig<br/>rust/perspective-client/src/rust/config/view_config.rs"]
        
        ViewerConfig -->|"#[serde(flatten)]"| ViewConfig
    end
    
    subgraph "ViewConfig Entities"
        GroupBy["group_by: Vec&lt;String&gt;"]
        SplitBy["split_by: Vec&lt;String&gt;"]
        Columns["columns: Vec&lt;Option&lt;String&gt;&gt;"]
        Filter["filter: Vec&lt;Filter&gt;"]
        Sort["sort: Vec&lt;Sort&gt;"]
        Aggregates["aggregates: HashMap&lt;String, Aggregate&gt;"]
        Expressions["expressions: Expressions"]
    end
    
    subgraph "ViewerConfig Entities"
        Plugin["plugin: String"]
        PluginConfig["plugin_config: serde_json::Value"]
        Settings["settings: bool"]
        Theme["theme: Option&lt;String&gt;"]
        Title["title: Option&lt;String&gt;"]
        ColumnsConfig["columns_config: ColumnConfigMap"]
    end
    
    UserAction --> ViewerConfig
    ViewConfig --> GroupBy
    ViewConfig --> SplitBy
    ViewConfig --> Columns
    ViewConfig --> Filter
    ViewConfig --> Sort
    ViewConfig --> Aggregates
    ViewConfig --> Expressions
    
    ViewerConfig --> Plugin
    ViewerConfig --> PluginConfig
    ViewerConfig --> Settings
    ViewerConfig --> Theme
    ViewerConfig --> Title
    ViewerConfig --> ColumnsConfig
    
    Session["Session<br/>rust/perspective-viewer/src/rust/session/mod.rs"]
    Renderer["Renderer<br/>rust/perspective-viewer/src/rust/renderer/mod.rs"]
    View["View<br/>rust/perspective-client/src/rust/view.rs"]
    
    ViewerConfig -->|"save()/restore()"| Session
    ViewConfig --> View
    Plugin --> Renderer
```

**Sources:** [rust/perspective-client/src/rust/config/view_config.rs:113-155](), [rust/perspective-viewer/src/rust/session/props.rs:38-67](), [rust/perspective-viewer/src/rust/session/view_subscription.rs:26-33]()

---

## ViewConfig Structure

`ViewConfig` defines how data is processed by the Perspective engine. It is the primary interface for the C++ engine's `t_view_config` class [rust/perspective-server/cpp/perspective/src/include/perspective/view_config.h:36-66]().

### Core ViewConfig Fields

| Field | Type | Purpose |
| :--- | :--- | :--- |
| `group_by` | `Vec<String>` | Columns to group by (row pivots) |
| `split_by` | `Vec<String>` | Columns to split by (column pivots) |
| `columns` | `Vec<Option<String>>` | Visible columns in order |
| `filter` | `Vec<Filter>` | Filter expressions to apply |
| `sort` | `Vec<Sort>` | Sort specifications |
| `aggregates` | `HashMap<String, Aggregate>` | Custom aggregation operation per column |
| `expressions` | `Expressions` | Computed columns defined by expressions |
| `group_rollup_mode` | `GroupRollupMode` | Controls rollup behavior (Rollup, Flat, Total) |
| `split_rollup_mode` | `SplitRollupMode` | Controls split behavior (Flat, Rollup) |

The `ViewConfig` struct [rust/perspective-client/src/rust/config/view_config.rs:113-155]() is the source of truth for the engine's query state. It supports complex operations like `create_replace_expression_update` [rust/perspective-viewer/src/rust/session/replace_expression_update.rs:26-132]() to handle user edits to computed columns.

For in-depth details about all `ViewConfig` fields, see [ViewConfig Structure](#9.1).

**Sources:** [rust/perspective-client/src/rust/config/view_config.rs:113-155](), [rust/perspective-server/cpp/perspective/src/include/perspective/view_config.h:36-66](), [rust/perspective-viewer/src/rust/session/replace_expression_update.rs:26-132]()

---

## ViewerConfig Structure

`ViewerConfig` extends `ViewConfig` with viewer-specific settings including plugin selection, user theme, presentation configuration, and metadata. It represents the complete serializable state of a `<perspective-viewer>`.

### Configuration Update Logic
When a user interacts with the UI (e.g., dragging a column), the system generates a `ViewConfigUpdate` [rust/perspective-client/src/rust/config/view_config.rs:161-220](). The `SessionProps` struct uses helpers like `set_update_column_defaults` [rust/perspective-viewer/src/rust/session/props.rs:141-152]() to ensure that updates result in a valid engine state, such as ensuring a scatter plot has the minimum required numeric columns.

For comprehensive details, see [ViewerConfig Structure](#9.2).

**Sources:** [rust/perspective-viewer/src/rust/session/props.rs:38-67](), [rust/perspective-viewer/src/rust/session/column_defaults_update.rs:87-166]()

---

## Aggregate Types and Operations

Aggregates define how columns are computed when data is grouped. Perspective supports both simple single-parameter (e.g., "sum", "mean") and multi-parameter aggregates (e.g., "weighted mean").

### Aggregate Data Structure
Aggregates are stored in a `HashMap` within the `ViewConfig` [rust/perspective-client/src/rust/config/view_config.rs:150](). The engine translates these into `t_aggspec` objects in C++ [rust/perspective-server/cpp/perspective/src/include/perspective/view_config.h:111]().

For detailed explanation of supported aggregates, see [Aggregate Types and Operations](#9.3).

**Sources:** [rust/perspective-client/src/rust/config/view_config.rs:150](), [rust/perspective-server/cpp/perspective/src/include/perspective/view_config.h:111]()

---

## Expression Language

Expressions allow defining computed columns using the ExprTk expression language. The `Expressions` type is a wrapper around a `HashMap<String, String>` mapping aliases to formula strings [rust/perspective-client/src/rust/config/view_config.rs:140]().

- **Validation**: Expressions are validated against the `SessionMetadata` before being applied to the engine.
- **Replacement**: When an expression is edited, `create_replace_expression_update` [rust/perspective-viewer/src/rust/session/replace_expression_update.rs:26-132]() updates all references to that expression across pivots, filters, and sorts.

For in-depth documentation and editor UI, see [Expressions Engine](#9.4).

**Sources:** [rust/perspective-client/src/rust/config/view_config.rs:140](), [rust/perspective-viewer/src/rust/session/replace_expression_update.rs:26-132]()

---

## Column Styling and Formatting

Column-level styling (number formatting, color ranges, etc.) is managed via the `columns_config` field. The `SettingsPanel` [rust/perspective-viewer/src/rust/components/settings_panel.rs:140-166]() provides the UI for these configurations, allowing users to toggle between "Style" and "Attributes" tabs in the `ColumnSettingsSidebar` [rust/perspective-viewer/test/js/column_settings/sidebar.spec.ts:24-59]().

For complete details see [Column Styling and Formatting](#9.5).

**Sources:** [rust/perspective-viewer/src/rust/components/settings_panel.rs:140-166](), [rust/perspective-viewer/test/js/column_settings/sidebar.spec.ts:24-59]()

---

## SessionMetadata

`SessionMetadata` is the bridge between the raw `Table` schema and the `ViewConfig`. It provides the necessary type information to validate configuration changes.

```mermaid
classDiagram
    class SessionMetadata {
        +get_column_table_type(name) ColumnType
        +get_table_columns() Vec~String~
        +get_expression_by_alias(alias) String
        +get_features() ConfigFeatures
    }
    
    class ViewConfigUpdate {
        +set_update_column_defaults(metadata, current, config_static)
        +set_update_rollup_defaults(metadata, current, config_static)
    }
    
    ViewConfigUpdate ..> SessionMetadata : uses for validation
```

The `set_update_column_defaults` function [rust/perspective-viewer/src/rust/session/column_defaults_update.rs:87-166]() heavily relies on `SessionMetadata` to select appropriate default columns when a user switches plugins.

For details on `SessionMetadata` usage, see [SessionMetadata](#9.6).

**Sources:** [rust/perspective-viewer/src/rust/session/column_defaults_update.rs:87-166](), [rust/perspective-viewer/src/rust/session/props.rs:55-59]()

---

# Child Pages

- [ViewConfig Structure](#9.1) — Document ViewConfig: group_by, split_by, columns, filter, sort, aggregates, expressions
- [ViewerConfig Structure](#9.2) — Document ViewerConfig: plugin selection, settings, theme, title, and full viewer state
- [Aggregate Types and Operations](#9.3) — Document aggregation types, behavior, and implementation
- [Expressions Engine](#9.4) — Document the ExprTk-based expression syntax, built-in functions, validation, and editing UI
- [Column Styling and Formatting](#9.5) — Document column-level styling: formatting, color ranges, symbol mapping, sidebar UI
- [SessionMetadata](#9.6) — Document metadata validation role derived from tables

---

