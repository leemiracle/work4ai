<!-- source: DeepWiki mcp.deepwiki.com · repo perspective-dev/perspective · extra page Yew UI Components · fetched 2026-11-19 -->

# Yew UI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rust/perspective-viewer/build.rs](rust/perspective-viewer/build.rs)
- [rust/perspective-viewer/src/rust/components/column_dropdown.rs](rust/perspective-viewer/src/rust/components/column_dropdown.rs)
- [rust/perspective-viewer/src/rust/components/column_selector.rs](rust/perspective-viewer/src/rust/components/column_selector.rs)
- [rust/perspective-viewer/src/rust/components/column_selector/config_selector.rs](rust/perspective-viewer/src/rust/components/column_selector/config_selector.rs)
- [rust/perspective-viewer/src/rust/components/column_selector/empty_column.rs](rust/perspective-viewer/src/rust/components/column_selector/empty_column.rs)
- [rust/perspective-viewer/src/rust/components/column_selector/filter_column.rs](rust/perspective-viewer/src/rust/components/column_selector/filter_column.rs)
- [rust/perspective-viewer/src/rust/components/column_selector/pivot_column.rs](rust/perspective-viewer/src/rust/components/column_selector/pivot_column.rs)
- [rust/perspective-viewer/src/rust/components/column_selector/sort_column.rs](rust/perspective-viewer/src/rust/components/column_selector/sort_column.rs)
- [rust/perspective-viewer/src/rust/components/containers/dragdrop_list.rs](rust/perspective-viewer/src/rust/components/containers/dragdrop_list.rs)
- [rust/perspective-viewer/src/rust/components/containers/mod.rs](rust/perspective-viewer/src/rust/components/containers/mod.rs)
- [rust/perspective-viewer/src/rust/components/containers/scroll_panel.rs](rust/perspective-viewer/src/rust/components/containers/scroll_panel.rs)
- [rust/perspective-viewer/src/rust/components/containers/scroll_panel_item.rs](rust/perspective-viewer/src/rust/components/containers/scroll_panel_item.rs)
- [rust/perspective-viewer/src/rust/components/containers/split_panel.rs](rust/perspective-viewer/src/rust/components/containers/split_panel.rs)
- [rust/perspective-viewer/src/rust/components/expression_editor.rs](rust/perspective-viewer/src/rust/components/expression_editor.rs)
- [rust/perspective-viewer/src/rust/components/filter_dropdown.rs](rust/perspective-viewer/src/rust/components/filter_dropdown.rs)
- [rust/perspective-viewer/src/rust/components/form/code_editor.rs](rust/perspective-viewer/src/rust/components/form/code_editor.rs)
- [rust/perspective-viewer/src/rust/components/function_dropdown.rs](rust/perspective-viewer/src/rust/components/function_dropdown.rs)
- [rust/perspective-viewer/src/rust/components/style/mod.rs](rust/perspective-viewer/src/rust/components/style/mod.rs)
- [rust/perspective-viewer/src/rust/components/viewer.rs](rust/perspective-viewer/src/rust/components/viewer.rs)
- [rust/perspective-viewer/src/rust/custom_elements/modal.rs](rust/perspective-viewer/src/rust/custom_elements/modal.rs)

</details>



This page documents the Yew-based user interface components that make up the `<perspective-viewer>` web component. These components are written in Rust using the Yew framework and compile to WebAssembly to provide the interactive configuration interface for Perspective visualizations.

For information about the underlying Renderer system that manages plugins, see [Renderer and Plugin Orchestration](6.4.2). For Session state management, see [6.4.1 Session Management]().

---

## Architecture Overview

The `<perspective-viewer>` UI is built as a hierarchy of Yew components that compile to WebAssembly. The root component orchestrates child components for plugin selection, column configuration, status display, and settings panels. The UI is integrated into the host element via a Shadow DOM to ensure style encapsulation.

### Component Hierarchy and Data Flow

```mermaid
graph TB
    PV["PerspectiveViewer (viewer.rs)"]
    SP["SplitPanel (split_panel.rs)"]
    CS["ColumnSelector (column_selector.rs)"]
    CFS["ConfigSelector (config_selector.rs)"]
    EE["ExpressionEditor (expression_editor.rs)"]
    DDL["DragDropList (dragdrop_list.rs)"]
    SCP["ScrollPanel (scroll_panel.rs)"]

    PV --> SP
    SP --> CS
    CS --> SCP
    CS --> CFS
    CFS --> DDL
    EE --> PV
    
    subgraph "Logic Links"
        Session["Session (SessionProps)"]
        Renderer["Renderer (RendererProps)"]
        Presentation["Presentation (PresentationProps)"]
    end

    Session -.-> PV
    Renderer -.-> PV
    Presentation -.-> PV
```

**Sources:** [rust/perspective-viewer/src/rust/components/viewer.rs:71-139](), [rust/perspective-viewer/src/rust/components/column_selector.rs:56-106]()

---

## Root Component: PerspectiveViewer

The `PerspectiveViewer` struct is the root Yew component. It manages top-level UI state and orchestrates child components through a message dispatch table defined in `msg.rs` and engine wiring in `wiring.rs`.

### Component State and Lifecycle
The component maintains handles to the active `Session` and `Renderer`, falling back to "empty" handles if no panels are active in the `Workspace` [rust/perspective-viewer/src/rust/components/viewer.rs:82-93]().

| Field | Type | Purpose |
|-------|------|---------|
| `active_session` | `Session` | Handle to the current data engine state [rust/perspective-viewer/src/rust/components/viewer.rs:85](). |
| `active_renderer` | `Renderer` | Handle to the current plugin/rendering state [rust/perspective-viewer/src/rust/components/viewer.rs:86](). |
| `session_props` | `SessionProps` | Value-semantic snapshot of session state for reactive rendering [rust/perspective-viewer/src/rust/components/viewer.rs:116](). |
| `settings_open` | `bool` | Toggle for the configuration sidebar [rust/perspective-viewer/src/rust/components/viewer.rs:100](). |
| `global_filters` | `Vec<Filter>` | Snapshot of filters applied across the workspace [rust/perspective-viewer/src/rust/components/viewer.rs:106](). |

**Sources:** [rust/perspective-viewer/src/rust/components/viewer.rs:71-139](), [rust/perspective-viewer/src/rust/components/viewer.rs:145-168]()

---

## Layout and Container Components

Perspective uses specialized containers to handle complex layout requirements like virtual scrolling and resizable panels.

### SplitPanel
The `SplitPanel` provides resizable sub-panels separated by a draggable divider. It supports a `deferred` mode where resizing does not apply pane sizes directly until the parent is ready, preventing geometry from outrunning content rendering [rust/perspective-viewer/src/rust/components/containers/split_panel.rs:71-78]().

### ScrollPanel
The `ScrollPanel` implements virtual scrolling to handle long lists of columns efficiently. It calculates a `total_height` based on children's sizes and renders only the `content_window` visible in the viewport [rust/perspective-viewer/src/rust/components/containers/scroll_panel.rs:72-79](), [rust/perspective-viewer/src/rust/components/containers/scroll_panel.rs:196-205]().

**Sources:** [rust/perspective-viewer/src/rust/components/containers/split_panel.rs:22-79](), [rust/perspective-viewer/src/rust/components/containers/scroll_panel.rs:95-104]()

---

## Configuration and Column Selectors

The UI allows users to configure the view through drag-and-drop lists and specific column selectors.

### ConfigSelector
The `ConfigSelector` manages pivots, filters, and sorts. It listens for drop events from the `Presentation` handle to update the `ViewConfig` [rust/perspective-viewer/src/rust/components/column_selector/config_selector.rs:103-110]().

| Sub-component | Role | Data Target |
|---------------|------|-------------|
| `PivotColumn` | Draggable pill for pivots | `DragTarget::GroupBy` / `SplitBy` [rust/perspective-viewer/src/rust/components/column_selector/pivot_column.rs:32](). |
| `FilterColumn` | Input and operator selector for filters | `DragTarget::Filter` [rust/perspective-viewer/src/rust/components/column_selector/filter_column.rs:77-81](). |
| `SortColumn` | Toggle for sort direction | `DragTarget::Sort` [rust/perspective-viewer/src/rust/components/column_selector/config_selector.rs:134-141](). |

### DragDropList
A generic component that manages lists of draggable items. It uses a `Freeze` message to lock the container width during `dragenter` to prevent layout thrashing when new items are previewed [rust/perspective-viewer/src/rust/components/containers/dragdrop_list.rs:159-178]().

**Sources:** [rust/perspective-viewer/src/rust/components/column_selector/config_selector.rs:79-90](), [rust/perspective-viewer/src/rust/components/containers/dragdrop_list.rs:104-126](), [rust/perspective-viewer/src/rust/components/column_selector/pivot_column.rs:94-108]()

---

## Expression Editor

The `ExpressionEditor` provides a syntax-highlighted `CodeEditor` for writing Perspective expressions.

### Validation Logic
1. **Input**: User typing triggers `ExpressionEditorMsg::SetExpr` [rust/perspective-viewer/src/rust/components/expression_editor.rs:90]().
2. **Async Validation**: The component calls `validate_expression` with a `validation_req_id` to handle out-of-order responses from the engine [rust/perspective-viewer/src/rust/components/expression_editor.rs:96-102]().
3. **Completion**: If `ValidateComplete` returns no error, the UI emits `on_validate(true)` and updates the session metadata [rust/perspective-viewer/src/rust/components/expression_editor.rs:104-128]().

### CodeEditor Implementation
The `CodeEditor` is a functional component that uses `MirroredTextarea` to overlay syntax-highlighted HTML on top of a transparent `textarea` [rust/perspective-viewer/src/rust/components/form/code_editor.rs:188-201](). It integrates a `FunctionDropDownPortal` for auto-suggestion [rust/perspective-viewer/src/rust/components/form/code_editor.rs:203-206]().

**Sources:** [rust/perspective-viewer/src/rust/components/expression_editor.rs:54-67](), [rust/perspective-viewer/src/rust/components/form/code_editor.rs:57-70]()

---

## Modal and Portal Integration

Perspective UI elements often need to "break out" of their parent containers (e.g., dropdowns, context menus).

### ModalElement
`ModalElement` wraps a Yew component in a Custom Element and attaches it to a `ShadowRoot` [rust/perspective-viewer/src/rust/custom_elements/modal.rs:64-75](). It provides methods to `open()` the modal relative to a target element, calculating the best position within the viewport [rust/perspective-viewer/src/rust/custom_elements/modal.rs:106-145]().

### FilterDropDown
The `FilterDropDownElement` manages the state for filter autocompletion. It fetches column values via `crate::queries::get_column_values` and notifies the UI to render the results in a `PortalModal` [rust/perspective-viewer/src/rust/components/filter_dropdown.rs:104-131](), [rust/perspective-viewer/src/rust/components/filter_dropdown.rs:219-224]().

**Sources:** [rust/perspective-viewer/src/rust/custom_elements/modal.rs:44-57](), [rust/perspective-viewer/src/rust/components/filter_dropdown.rs:37-43](), [rust/perspective-viewer/src/rust/components/filter_dropdown.rs:181-183]()

---

