<!-- source: DeepWiki mcp.deepwiki.com · repo plotly/plotly.py · page 9 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [_plotly_utils/basevalidators.py](_plotly_utils/basevalidators.py)
- [codegen/__init__.py](codegen/__init__.py)
- [codegen/datatypes.py](codegen/datatypes.py)
- [codegen/figure.py](codegen/figure.py)
- [codegen/utils.py](codegen/utils.py)
- [codegen/validators.py](codegen/validators.py)
- [doc/python/3d-mesh.md](doc/python/3d-mesh.md)
- [doc/python/3d-scatter-plots.md](doc/python/3d-scatter-plots.md)
- [doc/python/axes.md](doc/python/axes.md)
- [doc/python/bubble-charts.md](doc/python/bubble-charts.md)
- [doc/python/categorical-axes.md](doc/python/categorical-axes.md)
- [doc/python/creating-and-updating-figures.md](doc/python/creating-and-updating-figures.md)
- [doc/python/dot-plots.md](doc/python/dot-plots.md)
- [doc/python/ecdf-plots.md](doc/python/ecdf-plots.md)
- [doc/python/graph-objects.md](doc/python/graph-objects.md)
- [doc/python/hover-text-and-formatting.md](doc/python/hover-text-and-formatting.md)
- [doc/python/imshow.md](doc/python/imshow.md)
- [doc/python/log-plot.md](doc/python/log-plot.md)
- [doc/python/network-graphs.md](doc/python/network-graphs.md)
- [doc/python/ohlc-charts.md](doc/python/ohlc-charts.md)
- [doc/python/renderers.md](doc/python/renderers.md)
- [doc/python/splom.md](doc/python/splom.md)
- [doc/python/templates.md](doc/python/templates.md)
- [doc/python/time-series.md](doc/python/time-series.md)
- [doc/python/troubleshooting.md](doc/python/troubleshooting.md)
- [plotly/animation.py](plotly/animation.py)
- [plotly/basedatatypes.py](plotly/basedatatypes.py)
- [plotly/basewidget.py](plotly/basewidget.py)
- [plotly/graph_objs/__init__.py](plotly/graph_objs/__init__.py)
- [plotly/io/_base_renderers.py](plotly/io/_base_renderers.py)
- [plotly/io/_html.py](plotly/io/_html.py)
- [plotly/io/_renderers.py](plotly/io/_renderers.py)
- [plotly/offline/__init__.py](plotly/offline/__init__.py)
- [plotly/offline/offline.py](plotly/offline/offline.py)
- [plotly/tools.py](plotly/tools.py)
- [tests/test_core/test_offline/test_offline.py](tests/test_core/test_offline/test_offline.py)
- [tests/test_io/test_html.py](tests/test_io/test_html.py)
- [tests/test_io/test_renderers.py](tests/test_io/test_renderers.py)
- [tests/test_plotly_utils/validators/test_subplotid_validator.py](tests/test_plotly_utils/validators/test_subplotid_validator.py)

</details>



This glossary defines codebase-specific terms, jargon, and abbreviations used in `plotly.py`. It serves as a technical reference for engineers to understand the mapping between high-level concepts and the underlying implementation.

## Core Figure Concepts

### BaseFigure
The fundamental base class for all Plotly figures. It manages the internal state of the figure, including data (traces), layout, and frames. It provides the logic for property validation and figure manipulation methods like `update_layout` and `add_trace`.
*   **Implementation:** Defined in `plotly/basedatatypes.py`.
*   **Key State:**
    *   `_data`: A list of dictionaries representing the figure's traces [plotly/basewidget.py:31-31]().
    *   `_layout_obj`: A graph object representing the figure's layout [plotly/basewidget.py:146-146]().
    *   `_grid_str`: Used for subplot grid representations [plotly/tools.py:143-146]().

### BaseFigureWidget
A subclass of `BaseFigure` and `anywidget.AnyWidget` designed for interactive use in Jupyter environments. It enables bidirectional communication between Python and JavaScript, allowing the figure to update in response to frontend interactions (like zooming) and vice versa.
*   **Implementation:** [plotly/basewidget.py:12-16]().
*   **Communication:** Uses `_py2js_*` properties to send messages to the frontend and `_js2py_*` properties to receive updates from the frontend [plotly/basewidget.py:42-71]().

### Trace
A single "layer" of data in a figure (e.g., a Scatter plot, a Bar chart). Each trace has a `type` and a set of data and styling attributes.
*   **Data Flow:** Traces are stored in the `data` list of a figure. In `BaseFigureWidget`, these are synced via `_widget_data` [plotly/basewidget.py:31-31]().

### Layout
The global configuration for a figure that is not specific to any single trace. This includes titles, axes, margins, and legend settings.
*   **Implementation:** Accessed via `fig.layout` and managed as `go.Layout` [plotly/tools.py:185-185]().

## Property System & Validation

### Magic Underscore Notation
A convenience syntax used in `plotly.py` to set nested properties. For example, `dict(xaxis_title="Title")` is automatically expanded to `{'xaxis': {'title': 'Title'}}`.
*   **Implementation:** Handled by `_str_to_dict_path_full` which splits keys on dots, brackets, and underscores [plotly/basedatatypes.py:50-132]().

### Validator
A class responsible for validating and coercing values assigned to graph object properties. Validators ensure that data types match the [plotly.js](https://github.com/plotly/plotly.js) schema.
*   **Implementation:** Base logic in `_plotly_utils/basevalidators.py`.
*   **Coercion:** Handles conversion from NumPy arrays, Pandas Series, and Narwhals-compatible dataframes to the standard format required by the library [_plotly_utils/basevalidators.py:108-128]().

### Undefined
A sentinel object used to distinguish between a property being set to `None` (which often removes the value) and a property being left unmodified.
*   **Implementation:** `Undefined = object()` in [plotly/basedatatypes.py:29-29]().

## Data & Serialization

### Narwhals
A compatibility layer used to support multiple DataFrame libraries (Pandas, Polars, PyArrow, etc.) without requiring them as hard dependencies.
*   **Usage:** Used in validators to convert various inputs into NumPy-compatible formats [_plotly_utils/basevalidators.py:10-10](), [_plotly_utils/basevalidators.py:110-112]().

### Image Export Engines
*   **Kaleido:** The current recommended engine for static image export (PNG, SVG, PDF) [README.md:108-114]().
*   **Orca:** The legacy command-line utility for image export, now deprecated in favor of Kaleido [README.md:110-111]().

## System Architecture Diagrams

### Figure State & Communication
The following diagram illustrates how `BaseFigureWidget` bridges the Python environment and the browser-based `plotly.js` renderer.

**Figure Communication Flow**
```mermaid
graph TD
    subgraph "Python Environment"
        A["User Script"] --> B["BaseFigureWidget"]
        B --> C["_py2js_relayout / _py2js_restyle"]
        D["_js2py_relayout / _js2py_traceDeltas"] --> B
    end

    subgraph "Frontend (Browser/Jupyter)"
        C --> E["widgetbundle.js (anywidget)"]
        E --> F["plotly.js Renderer"]
        F --> G["User Interaction (Zoom/Pan)"]
        G --> E
        E --> D
    end

    subgraph "Data Storage"
        B -- "Maintains" --> H["_widget_data (List)"]
        B -- "Maintains" --> I["_widget_layout (Dict)"]
    end
```
*Sources: [plotly/basewidget.py:12-71](), [plotly/basewidget.py:146-148]()*

### Property Validation Pipeline
This diagram shows how a value assigned via the API is processed before being stored in the figure's internal state.

**Validation and Coercion Logic**
```mermaid
graph LR
    input["API Input (e.g. fig.update_traces)"] --> magic["_str_to_dict_path_full"]
    magic --> validator["BaseValidator (e.g. DataArrayValidator)"]
    
    subgraph "Coercion Logic"
        validator --> nw["narwhals.from_native()"]
        nw --> np["copy_to_readonly_numpy_array()"]
        np --> dtype["Dtype Check (numeric_kinds)"]
    end
    
    dtype --> storage["BaseFigure._data / _layout"]
```
*Sources: [plotly/basedatatypes.py:50-132](), [_plotly_utils/basevalidators.py:67-128]()*

## Rendering & Output Terms

| Term | Definition | Reference |
| :--- | :--- | :--- |
| **Renderer** | A plugin that defines how a figure is displayed (e.g., `'browser'`, `'notebook'`, `'json'`). | [doc/python/renderers.md:52-54]() |
| **Plotly Offline** | The module enabling figure generation without a connection to a Plotly server. | [plotly/offline/offline.py:1-5]() |
| **Figure Factory** | Legacy utility functions for creating complex chart types (e.g., Gantt, Dendrograms). | [plotly/tools.py:31-31]() |
| **Template** | A collection of default layout and trace attributes used to style figures consistently. | [doc/python/imshow.md:79-80]() |

## Code Entities Reference Table

| Code Entity | File Path | Role |
| :--- | :--- | :--- |
| `BaseFigure` | `plotly/basedatatypes.py` | Primary state manager for all figure objects. |
| `BaseFigureWidget` | `plotly/basewidget.py` | IPyWidget integration for Jupyter interactivity. |
| `copy_to_readonly_numpy_array` | `_plotly_utils/basevalidators.py` | Core utility for converting input data to optimized, immutable arrays. |
| `mpl_to_plotly` | `plotly/tools.py` | Utility for converting Matplotlib figures to Plotly JSON. |
| `get_plotlyjs` | `plotly/offline/offline.py` | Retrieves the bundled `plotly.min.js` for standalone HTML export. |

**Sources:**
*   [plotly/basedatatypes.py]()
*   [plotly/basewidget.py]()
*   [_plotly_utils/basevalidators.py]()
*   [plotly/offline/offline.py]()
*   [plotly/tools.py]()
*   [README.md]()
*   [doc/python/renderers.md]()