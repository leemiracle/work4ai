<!-- source: DeepWiki mcp.deepwiki.com · repo marimo-team/marimo · page 4 Plugin and UI System · fetched 2026-11-19 -->

# Plugin and UI System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/plugins/impl/CheckboxPlugin.tsx](frontend/src/plugins/impl/CheckboxPlugin.tsx)
- [frontend/src/plugins/impl/RadioPlugin.tsx](frontend/src/plugins/impl/RadioPlugin.tsx)
- [frontend/src/plugins/impl/RefreshPlugin.tsx](frontend/src/plugins/impl/RefreshPlugin.tsx)
- [frontend/src/plugins/impl/SwitchPlugin.tsx](frontend/src/plugins/impl/SwitchPlugin.tsx)
- [marimo/_plugins/ui/_core/ui_element.py](marimo/_plugins/ui/_core/ui_element.py)
- [marimo/_plugins/ui/_impl/array.py](marimo/_plugins/ui/_impl/array.py)
- [marimo/_plugins/ui/_impl/batch.py](marimo/_plugins/ui/_impl/batch.py)
- [marimo/_plugins/ui/_impl/dictionary.py](marimo/_plugins/ui/_impl/dictionary.py)
- [marimo/_plugins/ui/_impl/microphone.py](marimo/_plugins/ui/_impl/microphone.py)
- [marimo/_plugins/ui/_impl/refresh.py](marimo/_plugins/ui/_impl/refresh.py)
- [marimo/_plugins/ui/_impl/run_button.py](marimo/_plugins/ui/_impl/run_button.py)
- [marimo/_plugins/ui/_impl/switch.py](marimo/_plugins/ui/_impl/switch.py)
- [marimo/_smoke_tests/arrays_and_dicts.py](marimo/_smoke_tests/arrays_and_dicts.py)
- [marimo/_smoke_tests/inputs.py](marimo/_smoke_tests/inputs.py)
- [marimo/_smoke_tests/refresh.py](marimo/_smoke_tests/refresh.py)
- [tests/_plugins/ui/_core/test_ui_element.py](tests/_plugins/ui/_core/test_ui_element.py)
- [tests/_plugins/ui/_impl/test_array.py](tests/_plugins/ui/_impl/test_array.py)
- [tests/_plugins/ui/_impl/test_batch.py](tests/_plugins/ui/_impl/test_batch.py)
- [tests/_plugins/ui/_impl/test_dictionary.py](tests/_plugins/ui/_impl/test_dictionary.py)
- [tests/_plugins/ui/_impl/test_refresh.py](tests/_plugins/ui/_impl/test_refresh.py)
- [tests/_plugins/ui/_impl/test_run_button.py](tests/_plugins/ui/_impl/test_run_button.py)

</details>





## Purpose and Scope

This document provides a high-level overview of marimo’s extensible UI plugin architecture. It enables interactive, reactive elements such as sliders, buttons, tables, dropdowns, and more, defined in Python and synchronized bidirectionally with a React-based frontend. The system underpins marimo’s interactive notebooks by delivering reactive value binding, dynamic updates, and a flexible connection between kernel and UI.

The architecture comprises several key layers:

- **Backend Core:**  
  The `UIElement` base class manages UI state, performs JSON-to-Python value conversions, and handles interaction callbacks. The `UIElementRegistry` maintains mappings from element IDs to instances and manages bindings to cells for reactive execution [marimo/_plugins/ui/_core/ui_element.py:85-143](), [marimo/_plugins/ui/_core/registry.py:21-172]().

- **Composite UI Elements:**  
  Higher-order elements like `array`, `dictionary`, and `batch` encapsulate collections of UI elements, offering composite state and nested views with update propagation [marimo/_plugins/ui/_impl/array.py:19-178](), [marimo/_plugins/ui/_impl/batch.py:52-161](), [marimo/_plugins/ui/_impl/dictionary.py:19-161]().

- **Frontend React Plugins:**  
  Each UI element has a corresponding React component implemented as a custom web component. These are registered via `registerReactComponent` and bootstrapped on the frontend with `initializeUIElement` for synchronized state and event handling [frontend/src/plugins/core/registerReactComponent.tsx:1-202]().

This page introduces the key components and their relationships at a conceptual level. For detailed documentation, API references, and implementation details, see the dedicated child pages:

- [UI Element Architecture](#4.1) — Core base class, element registry, reactive binding, form and batch wrappers, lens support, and input plugin implementations  
- [Table and DataFrame System](#4.2) — Table/dataframe abstractions, frontend data grid plugin, column summaries, filtering, sorting, and selection modes  
- [Output System](#4.3) — Output rendering, formatter registry, media plugins, progress reporting, and output serialization  
- [Visualization Plugins](#4.4) — Altair/Vega-Lite, Plotly, Matplotlib integration, Panel/HoloViews, and interactive data explorer  
- [Data Sources and SQL Integration](#4.5) — SQL execution engines, dataset discovery, connection UIs, cloud storage browsing, and SQL cells in the reactive graph  

---

## UIElement Architecture and Reactive Value Binding

At the core of marimo’s plugin system is the generic abstract base class:

```python
class UIElement[S, T](Html):
    ...
```

- `S` is the JSON-serializable value type exchanged with the frontend (e.g., `bool`, `str`, `dict`).
- `T` is the Python-side value type after converting from `S`.

The class extends a generic `Html` output element with reactive state and event callbacks. Its key responsibilities include:

- Maintaining a unique object ID to identify UI elements across kernel/frontend boundaries.
- Bridging frontend JSON values to Python semantics via the `_convert_value` method.
- Allowing callback hooks (`on_change`) executed server-side when the frontend value changes.
- Managing lenses for nested views of higher-order elements, enabling composite UI interactions.

This abstraction allows various input widgets and layouts (e.g., sliders, switches, forms) to implement custom conversion and behavior while aligning with marimo’s reactive execution model [marimo/_plugins/ui/_core/ui_element.py:85-143]().

### Reactive Update Flow

The value update workflow typically proceeds as follows:

1. The user interacts with a widget in the frontend React UI; this emits a new JSON value snapshot `S`.
2. The frontend transmits the element’s update, identified by its unique object ID, back to the marimo kernel.
3. The kernel’s `UIElementRegistry` resolves the ID to a `UIElement` instance and applies `_convert_value` to decode the new Python value `T`.
4. It triggers reactive re-execution of all notebook cells that bind to the element’s state.
5. The kernel pushes updated values downstream, leading to UI refresh and continued synchronization.

### Higher-Order Elements and Lensing

Marimo supports composite UI elements that wrap collections of child `UIElement`s with integrated value propagation:

- `array`: an ordered sequence of UIElements, exposing a list-like value [marimo/_plugins/ui/_impl/array.py:19-178]().
- `dictionary`: a mapping of named UIElements, providing dict-like access and reactive updates [marimo/_plugins/ui/_impl/dictionary.py:19-161]().
- `batch`: encapsulates named UI elements composed within a templated HTML or markdown string, merging values in one cohesive batch object [marimo/_plugins/ui/_impl/batch.py:52-161]().

Complex updates to nested elements are managed with a **Lens** abstraction that tracks parent-child relationships via element IDs and keys. This enables updates to propagate correctly from child views back to parent containers and ultimately to the reactive notebook graph [marimo/_plugins/ui/_core/ui_element.py:53-67](), [marimo/_plugins/ui/_core/registry.py:129-153]().

### Backend & Frontend UI Plugin Relationship

```mermaid
graph TD

  subgraph "Backend (Python / marimo/_plugins/ui/)"
    UIElement["UIElement[S, T]"]
    Registry["UIElementRegistry"]
    Array["array (UIElement subclass)"]
    Dictionary["dictionary (extends batch)"]
    Batch["_batch_base (UIElement container)"]
    Refresh["refresh UIElement (auto refresh-triggering)"]
  end

  subgraph "Frontend (React Components)"
    Register["registerReactComponent()"]
    Initialize["initializeUIElement()"]
    RadioPlugin["RadioPlugin (marimo-radio)"]
    CheckboxPlugin["CheckboxPlugin (marimo-checkbox)"]
    RefreshPlugin["RefreshPlugin (marimo-refresh)"]
    DataTablePlugin["DataTablePlugin"]
  end

  UIElement --> Registry
  Batch --> UIElement
  Array --> UIElement
  Dictionary --> Batch
  Refresh --> UIElement

  Registry --> Initialize
  Initialize --> Register
  Register --> RadioPlugin
  Register --> CheckboxPlugin
  Register --> RefreshPlugin
  Register --> DataTablePlugin

  UIElement -- "syncs values/events" --> Register
```

This diagram illustrates the split between backend Python UIElement instances managing reactive dataflow and the frontend React plugin components registered as custom web components that render UI and send updates.

**Sources:**  
[marimo/_plugins/ui/_core/ui_element.py:53-143](), [marimo/_plugins/ui/_core/registry.py:21-172](), [marimo/_plugins/ui/_impl/array.py:19-178](), [marimo/_plugins/ui/_impl/batch.py:52-161](), [marimo/_plugins/ui/_impl/dictionary.py:19-161](), [frontend/src/plugins/core/registerReactComponent.tsx:1-202](), [frontend/src/plugins/impl/RadioPlugin.tsx:1-81](), [frontend/src/plugins/impl/CheckboxPlugin.tsx:1-59](), [marimo/_plugins/ui/_impl/refresh.py:14-111]()

---

## Table and DataFrame System

Marimo’s UI plugin system includes a comprehensive facility for tabular data exploration:

- `mo.ui.table` and `mo.ui.dataframe` expose interactive data grids backed by a Python TableManager abstraction.
- The frontend DataTablePlugin enables features like sorting, filtering, pagination, and cell selection.
- These plugins tightly integrate with marimo’s reactive dataflow, allowing data transforms and selections to trigger kernel recalculations.
- The Data Editor plugin supports inline editing of data frames with reactive synchronization.

This subsystem empowers creating rich data exploration and manipulation panels directly within notebooks, tightly integrated with SQL engines and dataframe backends.

Refer to [Table and DataFrame System](#4.2) for in-depth coverage including transform handlers, code printing, column summaries, and selection modes.

**Sources:**  
[marimo/_plugins/ui/_impl/table.py:88-107](), [marimo/_plugins/ui/_impl/data_editor.py:51-54](), [frontend/src/plugins/plugins.ts:63-97]()

---

## Output and Layout System

Marimo distinguishes between **Stateful UIElements** with reactive values and **Stateless UI Layouts** that structure content:

- Stateless layout components like `mo.hstack`, `mo.vstack`, `mo.accordion`, and `mo.tabs` are implemented as pure output elements arranging children without reactive state [marimo/__init__.py:118-140]().
- Output formatting functions like `mo.md`, `mo.Html`, and `mo.as_html` handle Markdown and HTML serialization for rich outputs.
- The output system supports media plugins (images, downloads), progress/status reporting, console output capturing, and output serialization for notebook display.

This layered output architecture enables flexible UI layouts and extensible output formats alongside reactive widgets.

See [Output System](#4.3) for technical details on formatting, serialization, layout functions, and plugin integration.

**Sources:**  
[marimo/_plugins/ui/_core/ui_element.py:85-112](), [marimo/_plugins/stateless/flex.py:123-140](), [marimo/__init__.py:109-140]()

---

## Visualization and Specialized Plugins

Marimo’s ecosystem features specialized plugins for interactive data visualization and utility:

- **Altair/Vega-Lite** plugin provides interactive chart specification, transformation, and selection [frontend/src/plugins/plugins.ts:60-97]().
- **Plotly** plugin allows dynamic, interactive charts in outputs.
- **Matplotlib** integration renders static and animated figures bound to notebook cells.
- The lightweight **refresh** plugin triggers automatic periodic re-execution of notebook cells for dynamic updates [marimo/_plugins/ui/_impl/refresh.py:14-58]().

These plugins extend marimo’s reactive UI capabilities with rich visual and automated behaviors.

For complete documentation, see the [Visualization Plugins](#4.4) page.

**Sources:**  
[frontend/src/plugins/plugins.ts:60-97](), [marimo/_plugins/ui/_impl/refresh.py:14-58]()

---

## Data Sources and SQL Integration

Marimo integrates SQL execution deeply into its UI and reactive kernel:

- SQL statement execution uses DuckDB internally, with an abstraction layer supporting multiple SQL engines like SQLAlchemy, Ibis, ClickHouse, and DBAPI drivers [marimo/_plugins/ui/__init__.py:50-89]().
- Dataset discovery and connection forms are exposed as UI panels, enabling seamless browsing and targeting of data sources.
- External cloud storage browsing and dataset registration extend the data sources panel.
- SQL cells link into the reactive execution graph, triggering downstream updates.

For technical details on SQL execution, data source management, connection UIs, and SQL cells, see [Data Sources and SQL Integration](#4.5).

**Sources:**  
[marimo/_plugins/ui/__init__.py:50-89]()

---

# Summary

The marimo plugin and UI system implements a robust, extensible framework for interactive notebook user interfaces with seamless synchronization between Python kernel state and React frontend components. The `UIElement` base class defines the core widget contract of reactive value binding with comprehensive type conversion and nested views via lenses. Composite elements like arrays, dictionaries, and batches enable complex UI layouts and state grouping.

In conjunction, the system includes sophisticated table/dataframe support, a flexible output rendering pipeline, rich visualization plugins, and integrated SQL data sources. Together these subsystems empower building rich, reactive data-driven notebooks with an interactive user experience.

For extensive in-depth details on each subsystem, API, and implementation, please refer to the corresponding child pages.

---

**Sources:**  
- [marimo/_plugins/ui/_core/ui_element.py:53-143]()  
- [marimo/_plugins/ui/_core/registry.py:21-172]()  
- [marimo/_plugins/ui/_impl/array.py:19-178]()  
- [marimo/_plugins/ui/_impl/batch.py:52-161]()  
- [marimo/_plugins/ui/_impl/dictionary.py:19-161]()  
- [frontend/src/plugins/core/registerReactComponent.tsx:1-202]()  
- [frontend/src/plugins/impl/RadioPlugin.tsx:1-81]()  
- [frontend/src/plugins/impl/CheckboxPlugin.tsx:1-59]()  
- [marimo/_plugins/ui/_impl/refresh.py:14-111]()  
- [marimo/_plugins/ui/_impl/table.py:88-107]()  
- [marimo/_plugins/ui/_impl/data_editor.py:51-54]()  
- [marimo/__init__.py:109-140]()  
- [marimo/_plugins/stateless/flex.py:123-140]()  
- [marimo/_plugins/ui/__init__.py:50-89]()

---

