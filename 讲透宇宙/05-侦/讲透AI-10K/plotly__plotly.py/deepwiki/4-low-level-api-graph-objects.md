<!-- source: DeepWiki mcp.deepwiki.com · repo plotly/plotly.py · page 4 Low-Level API: Graph Objects · fetched 2026-11-19 -->

# Low-Level API: Graph Objects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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
- [plotly/graph_objs/graph_objs.py](plotly/graph_objs/graph_objs.py)

</details>



## Purpose and Scope

The `plotly.graph_objects` module provides the low-level, declarative API for creating and manipulating Plotly figures in Python. It offers fine-grained control over every aspect of a visualization by exposing Python classes that correspond directly to the [plotly.js JSON specification](https://plotly.com/javascript/reference/).

Graph objects provide:
- **Type safety and validation**: Properties are validated against the plotly.js schema at assignment time [plotly/basedatatypes.py:2315-2395]().
- **IDE autocomplete**: Class-based API enables editor support and type hints [doc/python/creating-and-updating-figures.md:70-71]().
- **Explicit control**: Every trace property and layout option is directly configurable through a generated hierarchy of classes [doc/python/creating-and-updating-figures.md:64-65]().
- **Documentation**: Auto-generated docstrings for all properties, serving as an offline API reference [doc/python/creating-and-updating-figures.md:70-71]().

For quick, high-level plotting with sensible defaults, see [High-Level API: Plotly Express](#3). For information about rendering figures to various output formats, see [Rendering and Output](#5).

**Sources:** [doc/python/creating-and-updating-figures.md:40-75](), [plotly/graph_objs/__init__.py:1-306]()

---

## Architecture Overview

The `plotly.graph_objects` module (conventionally imported as `go`) sits at the core of plotly.py's architecture. It bridges the gap between Python data structures and the underlying `plotly.js` engine.

```mermaid
graph TB
    subgraph "Natural Language / User Intent"
        Intent["'I want a scatter plot with log axes'"]
    end

    subgraph "Code Entity Space (High-Level)"
        PX["plotly.express.scatter()<br/>High-level convenience"]
    end
    
    subgraph "Code Entity Space (Low-Level API)"
        Figure["go.Figure<br/>Top-level container"]
        Scatter["go.Scatter<br/>Trace object"]
        Layout["go.Layout<br/>Layout object"]
        XAxis["go.layout.XAxis<br/>Axis configuration"]
    end
    
    subgraph "Core Logic (Internal)"
        BaseFigure["BaseFigure<br/>State management"]
        BasePlotlyType["BasePlotlyType<br/>Property validation"]
    end

    Intent --> PX
    PX --> Figure
    Figure --> Scatter
    Figure --> Layout
    Layout --> XAxis
    
    Figure --> BaseFigure
    Scatter --> BasePlotlyType
    Layout --> BasePlotlyType
    XAxis --> BasePlotlyType
```

**Sources:** [plotly/graph_objs/__init__.py:1-306](), [plotly/basedatatypes.py:401-428](), [doc/python/creating-and-updating-figures.md:62-91]()

---

## Graph Objects vs Dictionaries

While figures can be represented as plain Python dictionaries, using graph object classes provides significant benefits.

| Feature | Graph Objects (`go.Figure`) | Dictionaries (`dict`) |
| :--- | :--- | :--- |
| **Validation** | Immediate validation of property names and values [plotly/basedatatypes.py:2315-2395]() | No validation until rendering [doc/python/creating-and-updating-figures.md:70-71]() |
| **Access** | Attribute (`fig.layout`) and Key (`fig['layout']`) [doc/python/creating-and-updating-figures.md:72-72]() | Key-only access |
| **Methods** | Convenience methods like `.update_layout()` [doc/python/creating-and-updating-figures.md:73-73]() | Manual dictionary manipulation |
| **Syntax** | Supports "magic underscores" (e.g., `layout_title_text`) [doc/python/creating-and-updating-figures.md:74-74]() | Nested dictionary structure only |

**Sources:** [doc/python/creating-and-updating-figures.md:44-75](), [plotly/basedatatypes.py:2315-2430]()

---

## Core Components

The low-level API is divided into several logical areas, each covered in detail in its own child page.

### Trace Types
Traces represent the data to be drawn (e.g., Scatter, Bar, Heatmap). `plotly.py` supports over 40 trace types, including specialized scientific and financial charts like `go.Ohlc` or `go.Splom` [doc/python/ohlc-charts.md:1-10](), [doc/python/splom.md:81-85]().
For details, see [Trace Types](#4.1).

### Layout and Styling
The `go.Layout` object controls the "non-data" parts of the figure, such as the title, margins, and global font settings [doc/python/axes.md:36-36](). It also manages the visual theme through the `template` system [doc/python/imshow.md:79-80]().
For details, see [Layout Configuration](#4.2) and [Styling and Theming](#4.4).

### Axes and Coordinate Systems
Plotly supports multiple coordinate systems, including 2D Cartesian (`go.layout.XAxis`), 3D Scenes (`go.layout.Scene`), Polar, Ternary, and various Map projections [doc/python/axes.md:36-45](). Cartesian axes support linear, log, date, and categorical types with automatic type detection [doc/python/axes.md:49-65]().
For details, see [Axes and Coordinate Systems](#4.3).

### Interactivity: Hover and Legends
One of Plotly's core strengths is interactive labels. The API allows for sophisticated hover modes (e.g., `closest`, `x unified`) and formatted hover templates using d3-format strings [doc/python/hover-text-and-formatting.md:39-84](). Legends can be styled, grouped, and positioned precisely [doc/python/axes.md:105-105]().
For details, see [Legend and Color Bars](#4.6).

---

## Code Entity Mapping

This diagram illustrates how user-facing graph objects map to the internal validation and storage system.

```mermaid
graph LR
    subgraph "User-Facing Class"
        GO["go.Scatter<br/>(Generated Class)"]
    end

    subgraph "Internal Property System"
        BPT["BasePlotlyType<br/>(plotly/basedatatypes.py)"]
        Props["_props<br/>(Storage Dict)"]
        Val["Validator<br/>(Type Coercion)"]
    end

    subgraph "Output"
        JSON["to_plotly_json()<br/>(JSON Serialization)"]
    end

    GO -- inherits --> BPT
    BPT -- manages --> Props
    BPT -- uses --> Val
    Props -- serialized by --> JSON
```

**Sources:** [plotly/basedatatypes.py:2230-2315](), [plotly/basedatatypes.py:2832-2868](), [doc/python/creating-and-updating-figures.md:110-114]()

---

## Usage Example: Manual Figure Assembly

While `Plotly Express` is recommended for speed, `graph_objects` is used for complex, layered figures.

```python
import plotly.graph_objects as go

# Initialize a figure container
fig = go.Figure()

# Add a trace using a graph object class
fig.add_trace(go.Scatter(
    x=[1, 2, 3], 
    y=[10, 15, 13],
    mode='markers+lines',
    name='Low-Level Trace'
))

# Use update methods for layout configuration
fig.update_layout(
    title_text="Manually Constructed Figure",
    xaxis_type="log"  # Force a logarithmic axis
)

fig.show()
```

**Sources:** [doc/python/creating-and-updating-figures.md:81-91](), [doc/python/log-plot.md:120-130](), [doc/python/axes.md:67-76]()

---

## Child Pages
- [Trace Types](#4.1) — Document all available trace types (Scatter, Bar, Heatmap, etc.), their properties, and when to use each type
- [Layout Configuration](#4.2) — Document the Layout object and its properties (title, margins, fonts, hover behavior, drag modes, templates), and methods for updating layout
- [Axes and Coordinate Systems](#4.3) — Comprehensive guide to axis configuration including axis types (linear, log, date, category, multicategory), ranges, ticks, grid lines, and coordinate reference systems
- [Styling and Theming](#4.4) — Document the template system, built-in themes, color scales, discrete color sequences, and marker styling
- [Annotations, Shapes, and Images](#4.5) — Explain how to add text annotations, geometric shapes, and images to figures
- [Legend and Color Bars](#4.6) — Document legend configuration, color axes, and color bar customization
- [Figure Factories and Utilities](#4.7) — Document the figure_factory module and utility functions in plotly.tools

---

