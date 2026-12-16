# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [plotly/__init__.py](plotly/__init__.py)
- [plotly/matplotlylib/mplexporter/__init__.py](plotly/matplotlylib/mplexporter/__init__.py)

</details>



[plotly.py](https://plotly.com/python/) is an interactive, open-source, and browser-based graphing library for Python. Built on top of [plotly.js](https://github.com/plotly/plotly.js), it provides a high-level, declarative interface for creating over 30 chart types, including scientific charts, 3D graphs, statistical charts, SVG maps, and financial charts.

Figures created with `plotly.py` can be viewed in Jupyter notebooks, standalone HTML files, or integrated into [Dash applications](https://dash.plotly.com/).

Sources: [README.md:52-59](), [plotly/__init__.py:1-27]()

## Main API Modules

The library is organized into several key subpackages and modules that cater to different levels of abstraction and functional requirements.

| Module | Role | Description |
| :--- | :--- | :--- |
| `plotly.express` | High-level API | A concise API (often referred to as `px`) for creating entire figures with a single function call. It is built on top of `graph_objects`. |
| `plotly.graph_objects` | Low-level API | Provides the class hierarchy (often referred to as `go`) for designing figures with fine-grained control over every attribute. |
| `plotly.io` | I/O & Rendering | Handles figure serialization, display renderers (Jupyter, Browser, etc.), and static image export. |

Sources: [plotly/__init__.py:37-78](), [README.md:40-50]()

### Plotly Express (`px`)
`plotly.express` is the recommended entry point for most users. it handles data visualization from tidy DataFrames (Pandas, Polars, etc.) and automatically configures traces and layouts. It includes functions like `scatter`, `line`, `bar`, `histogram`, and `imshow`.

Sources: [plotly/__init__.py:81-131](), [README.md:44-48]()

### Graph Objects (`go`)
For complex use cases requiring manual placement of traces or custom layout configurations, `plotly.graph_objects` provides explicit classes for every part of a figure (e.g., `go.Scatter`, `go.Layout`, `go.Figure`).

Sources: [plotly/__init__.py:13-14](), [plotly/__init__.py:68-69]()

### Plotly I/O (`pio`)
The `io` module manages how figures are communicated to the outside world. It includes the `templates` system for theming and the `renderers` system for environment-aware display logic.

Sources: [plotly/__init__.py:60-63](), [plotly/__init__.py:74]()

## System Architecture

The library acts as a Pythonic bridge to the `plotly.js` JavaScript engine. The following diagram illustrates how high-level user commands translate into the internal figure representation.

**From Natural Language to Code Entities**

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["'I want to make a Bar Chart'"]
        ExportIntent["'I want to save as PNG'"]
    end

    subgraph "Code Entity Space (plotly.py)"
        PX["plotly.express.bar()"]
        GO["plotly.graph_objects.Bar"]
        FIG["plotly.graph_objects.Figure"]
        PIO["plotly.io.write_image()"]
        KALEIDO["kaleido (External)"]
    end

    UserIntent --> PX
    PX --> FIG
    GO --> FIG
    ExportIntent --> PIO
    PIO --> KALEIDO
```

Sources: [README.md:40-48](), [README.md:106-111](), [plotly/__init__.py:81-100]()

## Figure Structure

At its core, a Plotly figure is a tree-like structure consisting of data traces, a layout, and optional frames for animation.

**Code Entity Relationship Diagram**

```mermaid
classDiagram
    class "plotly.graph_objects.Figure" as Figure {
        +data: list[BaseTraceType]
        +layout: Layout
        +frames: list[Frame]
        +show()
        +write_html()
    }
    class "plotly.graph_objects.Scatter" as Trace {
        +x: array
        +y: array
        +mode: str
    }
    class "plotly.graph_objects.Layout" as Layout {
        +title: str
        +xaxis: XAxis
        +yaxis: YAxis
        +template: str
    }

    Figure *-- Trace : contains 1..N
    Figure *-- Layout : contains 1
```

Sources: [plotly/__init__.py:13-14](), [plotly/__init__.py:60-63]()

## Key Sub-topics

- **[Installation and Setup](#1.1)**: Covers installing the core library via `pip` or `conda`, along with optional dependencies like `kaleido` for image export and `plotly-geo` for map data. For details, see [Installation and Setup](#1.1).
- **[Key Concepts](#1.2)**: Deep dive into the `Figure` object, the relationship between `plotly.express` and `graph_objects`, and how property validation works. For details, see [Key Concepts](#1.2).

Sources: [README.md:77-144]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CITATION.cff](CITATION.cff)
- [doc/apidoc/conf.py](doc/apidoc/conf.py)
- [doc/python/getting-started.md](doc/python/getting-started.md)
- [doc/requirements.txt](doc/requirements.txt)
- [plotly/io/__init__.py](plotly/io/__init__.py)
- [plotly/io/_defaults.py](plotly/io/_defaults.py)
- [plotly/io/_kaleido.py](plotly/io/_kaleido.py)
- [plotly/io/_utils.py](plotly/io/_utils.py)
- [plotly/io/kaleido.py](plotly/io/kaleido.py)
- [pyproject.toml](pyproject.toml)
- [tests/test_core/test_figure_widget_backend/test_missing_anywidget.py](tests/test_core/test_figure_widget_backend/test_missing_anywidget.py)
- [tests/test_optional/test_kaleido/test_kaleido.py](tests/test_optional/test_kaleido/test_kaleido.py)
- [uv.lock](uv.lock)

</details>



This page guides users through the installation and initial configuration of `plotly.py`. It details the core requirements, optional dependencies for extended functionality (like static image export and high-level APIs), and environment-specific setup for Jupyter ecosystems.

## Overview

Plotly.py is an interactive, open-source plotting library built on top of **plotly.js**. It enables the creation of web-based visualizations that can be displayed in Jupyter notebooks, saved as standalone HTML, or served via Dash applications [doc/python/getting-started.md:38-45]().

## Basic Installation

The library is distributed via PyPI and Conda. The core package includes the `plotly.js` bundle and the base graphing engines.

### Using pip
```bash
pip install plotly
```

### Using conda
```bash
conda install -c conda-forge plotly
```

Sources: [doc/python/getting-started.md:58-68](), [pyproject.toml:12]()

## Dependency Architecture

Plotly.py maintains a lean core with several optional "extra" dependency sets defined in `pyproject.toml`.

### Core Dependencies
The minimal installation requires only two external packages:
*   `narwhals`: Used for lightweight data interchange across different DataFrame libraries [pyproject.toml:37]().
*   `packaging`: For version parsing and compatibility checks [pyproject.toml:38]().

### Optional "Extras"
Users can install specific feature sets using the `bracket` notation (e.g., `pip install "plotly[express]"`).

| Extra | Purpose | Key Packages |
| :--- | :--- | :--- |
| `express` | High-level API support | `numpy>=1.22` [pyproject.toml:42]() |
| `kaleido` | Static image export | `kaleido>=1.1.0` [pyproject.toml:43]() |
| `dev` | Full development suite | `pytest`, `ruff`, `pandas`, `polars`, `xarray`, etc. [pyproject.toml:44-83]() |

### Natural Language to Code Entity Map: Dependencies
The following diagram maps high-level features to their internal `project.optional-dependencies` definitions in `pyproject.toml`.

```mermaid
graph TD
    subgraph "pyproject.toml [project]"
        Core["dependencies"] --> Nar["narwhals"]
        Core --> Pack["packaging"]
    end

    subgraph "pyproject.toml [project.optional-dependencies]"
        PX["express"] --> NP["numpy"]
        KLD["kaleido"] --> KL_PKG["kaleido"]
        
        DEV["dev"] --> DO["dev_optional"]
        DO --> DB["dev_build"]
        DO --> GEO["plotly-geo"]
        DO --> DF["pandas / polars / pyarrow"]
        
        DB --> DC["dev_core"]
        DC --> PT["pytest"]
        DC --> RF["ruff"]
    end

    Feature_PX["Plotly Express"] -.-> PX
    Feature_Img["Static Export"] -.-> KLD
    Feature_Map["Geo Maps"] -.-> GEO
    Feature_Test["Testing Suite"] -.-> DC
```
Sources: [pyproject.toml:36-83]()

## Jupyter Ecosystem Setup

Plotly.py provides deep integration with JupyterLab and classic Notebooks through the `anywidget` framework and custom labextensions.

### JupyterLab
To enable inline rendering and `FigureWidget` support in JupyterLab:
1. Install `jupyterlab` and `anywidget` [doc/python/getting-started.md:97-101]().
2. The package automatically includes a labextension located at `share/jupyter/labextensions/jupyterlab-plotly` [pyproject.toml:126-133]().

### Jupyter Notebook (v7+)
For the classic interface, ensure `notebook >= 7.0` and `anywidget >= 0.9.13` are installed [doc/python/getting-started.md:141-145]().

### Code Entity Map: Jupyter Integration
This diagram shows how Python classes interact with the Jupyter frontend via `anywidget`.

```mermaid
flowchart LR
    subgraph "Python Space (plotly.py)"
        FW["go.FigureWidget"]
        anyw["anywidget.AnyWidget"]
    end

    subgraph "Frontend Space (Jupyter)"
        JS["plotly/labextension/static"]
        MIME["MIME Bundle: 'application/vnd.plotly.v1+json'"]
    end

    FW -- "inherits" --> anyw
    FW -- "renders via" --> JS
    FW -- "serializes to" --> MIME
```
Sources: [doc/python/getting-started.md:123-132](), [pyproject.toml:126-133](), [tests/test_core/test_figure_widget_backend/test_missing_anywidget.py:1-20]()

## Static Image Export Configuration

Plotly.py uses the `kaleido` engine for high-quality static exports (PNG, SVG, PDF, etc.).

### Installation
```bash
pip install "plotly[kaleido]"
```

### Configuration and Defaults
The `plotly.io` module manages global defaults for image generation through the `_Defaults` class [plotly/io/_defaults.py:4-17]().

*   **Engine Detection**: The system checks for Kaleido availability via `kaleido_available()` and `kaleido_major()` [plotly/io/_kaleido.py:59-88]().
*   **Global Defaults**: Settings like `default_format`, `default_width`, and `default_height` can be modified via `plotly.io.defaults` [plotly/io/_defaults.py:10-13]().

### Chrome Requirement
For certain environments, Kaleido may require a headless browser. The utility `plotly_get_chrome` is provided as a script to facilitate this [pyproject.toml:86](), [plotly/io/_kaleido.py:16-25]().

Sources: [plotly/io/_kaleido.py:1-40](), [plotly/io/_defaults.py:1-20](), [plotly/io/kaleido.py:1-12]()

## Initial Configuration and Verification

Once installed, users can verify the setup and configure the default rendering template.

### Verification Script
```python
import plotly.express as px
import plotly.io as pio

# Verify basic rendering
fig = px.bar(x=["A", "B"], y=[1, 2])
fig.show()

# Check Kaleido status for image export
from plotly.io.kaleido import kaleido_available
print(f"Image Export Ready: {kaleido_available()}")
```

### Default Template
Upon initialization, `plotly.io` sets the default figure template to `"plotly"` [plotly/io/__init__.py:68-70](). This can be changed globally:
```python
import plotly.io as pio
pio.templates.default = "plotly_white"
```

Sources: [plotly/io/__init__.py:67-71](), [doc/python/getting-started.md:118-121]()

---

# Page: Key Concepts

# Key Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/python/3d-mesh.md](doc/python/3d-mesh.md)
- [doc/python/3d-scatter-plots.md](doc/python/3d-scatter-plots.md)
- [doc/python/animations.md](doc/python/animations.md)
- [doc/python/axes.md](doc/python/axes.md)
- [doc/python/bubble-charts.md](doc/python/bubble-charts.md)
- [doc/python/candlestick-charts.md](doc/python/candlestick-charts.md)
- [doc/python/categorical-axes.md](doc/python/categorical-axes.md)
- [doc/python/creating-and-updating-figures.md](doc/python/creating-and-updating-figures.md)
- [doc/python/dot-plots.md](doc/python/dot-plots.md)
- [doc/python/ecdf-plots.md](doc/python/ecdf-plots.md)
- [doc/python/figure-labels.md](doc/python/figure-labels.md)
- [doc/python/figure-structure.md](doc/python/figure-structure.md)
- [doc/python/graph-objects.md](doc/python/graph-objects.md)
- [doc/python/hover-text-and-formatting.md](doc/python/hover-text-and-formatting.md)
- [doc/python/imshow.md](doc/python/imshow.md)
- [doc/python/interactive-html-export.md](doc/python/interactive-html-export.md)
- [doc/python/legend.md](doc/python/legend.md)
- [doc/python/log-plot.md](doc/python/log-plot.md)
- [doc/python/network-graphs.md](doc/python/network-graphs.md)
- [doc/python/ohlc-charts.md](doc/python/ohlc-charts.md)
- [doc/python/orca-management.md](doc/python/orca-management.md)
- [doc/python/plot-data-from-csv.md](doc/python/plot-data-from-csv.md)
- [doc/python/plotly-express.md](doc/python/plotly-express.md)
- [doc/python/renderers.md](doc/python/renderers.md)
- [doc/python/sankey-diagram.md](doc/python/sankey-diagram.md)
- [doc/python/splom.md](doc/python/splom.md)
- [doc/python/static-image-export.md](doc/python/static-image-export.md)
- [doc/python/static-image-generation-migration.md](doc/python/static-image-generation-migration.md)
- [doc/python/styling-plotly-express.md](doc/python/styling-plotly-express.md)
- [doc/python/templates.md](doc/python/templates.md)
- [doc/python/time-series.md](doc/python/time-series.md)
- [doc/python/troubleshooting.md](doc/python/troubleshooting.md)
- [doc/python/v4-migration.md](doc/python/v4-migration.md)
- [doc/python/v6-changes.md](doc/python/v6-changes.md)

</details>



This page explains the fundamental concepts required to understand and use plotly.py effectively. It covers the core data structures (figures, traces, and layouts), the relationship between the high-level and low-level APIs, and the property system that underlies all plotly objects.

For details about the internal architecture and code generation system, see [Core Architecture](2). For information about specific chart types and customization options, see [High-Level API: Plotly Express](3) and [Low-Level API: Graph Objects](4).

---

## Figures: The Central Data Structure

Every plot in plotly.py is represented by a **figure** object. A figure is a complete, self-contained specification of a visualization that can be rendered in a browser, saved to a file, or displayed in a Jupyter notebook [doc/python/renderers.md:39-48]().

### Figure Representation: Dictionaries vs Graph Objects

Figures can be represented in two ways:

| Representation | Description | Use Case |
|----------------|-------------|----------|
| **Dictionary** | Plain Python dict with nested structure | Direct manipulation, JSON serialization |
| **Graph Object** | Instance of `plotly.graph_objects.Figure` class | Type-safe API, validation, convenience methods |

**Dictionary representation:**
```python
fig = {
    "data": [{"type": "scatter", "x": [1, 2, 3], "y": [1, 3, 2]}],
    "layout": {"title": {"text": "My Plot"}}
}
```

**Graph object representation:**
```python
import plotly.graph_objects as go
fig = go.Figure(
    data=[go.Scatter(x=[1, 2, 3], y=[1, 3, 2])],
    layout=go.Layout(title=dict(text="My Plot"))
)
```

Both representations describe the same figure and can be converted between each other using `fig.to_dict()` and `go.Figure(dict_data)` [doc/python/creating-and-updating-figures.md:44-88]().

**Sources:** [doc/python/creating-and-updating-figures.md:44-88](), [doc/python/figure-structure.md:1-20]()

---

### The Three Components of a Figure

Title: Figure Component Hierarchy
```mermaid
graph TB
    Figure["go.Figure<br/>(BaseFigure)"]
    
    subgraph Data["data: List of Traces"]
        Trace1["Trace 0<br/>go.Scatter"]
        Trace2["Trace 1<br/>go.Bar"]
        TraceN["Trace n<br/>go.Heatmap"]
    end
    
    subgraph Layout["layout: Layout Object"]
        Title["title"]
        Axes["xaxis, yaxis"]
        Margins["margin"]
        Template["template"]
        Other["annotations, shapes, etc."]
    end
    
    subgraph Frames["frames: List of Frame Objects"]
        Frame1["Frame 0<br/>(for animations)"]
        FrameN["Frame n<br/>(for animations)"]
    end
    
    Figure --> Data
    Figure --> Layout
    Figure --> Frames
```

Every figure consists of three primary components:
1. **`data`**: A list of trace objects that define what is plotted (the marks, lines, bars, etc.) [doc/python/figure-structure.md:25-30]().
2. **`layout`**: A single object that defines the overall appearance (axes, titles, styling, etc.) [doc/python/figure-structure.md:32-40]().
3. **`frames`**: An optional list of frame objects used for animations [doc/python/animations.md:1-50]().

**Sources:** [doc/python/figure-structure.md:1-50](), [doc/python/animations.md:1-50]()

---

## Traces: Individual Plot Elements

A **trace** is a single graphical element in a figure. Each trace has a specific type (e.g., `scatter`, `bar`, `heatmap`) and contains the data to be visualized along with trace-specific styling properties [doc/python/figure-structure.md:25-30]().

### Trace Types and Subplots

Title: Trace Type Classification
```mermaid
graph TB
    BaseTrace["Base Trace"]
    
    Cartesian["2D Cartesian"]
    ThreeD["3D Cartesian"]
    Geo["Geographic"]
    Polar["Polar"]
    Other["Other"]
    
    BaseTrace --> Cartesian
    BaseTrace --> ThreeD
    BaseTrace --> Geo
    BaseTrace --> Polar
    BaseTrace --> Other
    
    Cartesian --> Scatter["go.Scatter"]
    Cartesian --> Bar["go.Bar"]
    Cartesian --> Heatmap["go.Heatmap"]
    
    ThreeD --> Scatter3d["go.Scatter3d"]
    ThreeD --> Surface["go.Surface"]
    
    Geo --> Scattergeo["go.Scattergeo"]
    Geo --> Choropleth["go.Choropleth"]
    
    Polar --> Scatterpolar["go.Scatterpolar"]
    
    Other --> Pie["go.Pie"]
    Other --> Sankey["go.Sankey"]
```

All trace types are defined in the `plotly.graph_objects` module. Each trace type is a Python class with properties specific to that visualization type [doc/python/graph-objects.md:36-80]().

### Common Trace Properties
| Property | Description | Example |
|----------|-------------|---------|
| `type` | Trace type identifier | `"scatter"`, `"bar"`, `"heatmap"` |
| `name` | Trace name (appears in legend) | `"Series 1"` [doc/python/legend.md:93-96]() |
| `visible` | Visibility state | `True`, `False`, `"legendonly"` |
| `showlegend` | Whether to show in legend | `True`, `False` [doc/python/legend.md:38-40]() |
| `hovertemplate` | Custom hover text format | `"%{y:.2f}"` [doc/python/hover-text-and-formatting.md:72-84]() |

**Sources:** [doc/python/figure-structure.md:25-45](), [doc/python/graph-objects.md:36-80](), [doc/python/legend.md:38-40]()

---

## Layout: Figure-Wide Configuration

The **layout** object controls all aspects of the figure that are not specific to individual traces, including axes, titles, margins, and global styling [doc/python/figure-structure.md:32-40]().

Title: Layout Configuration Structure
```mermaid
graph LR
    Layout["go.Layout"]
    
    Titles["Titles<br/>title"]
    Axes["Axes<br/>xaxis, yaxis"]
    Legend["Legend<br/>showlegend, x, y"]
    Template["Template<br/>theme"]
    Annotations["Annotations<br/>text, shapes"]
    
    Layout --> Titles
    Layout --> Axes
    Layout --> Legend
    Layout --> Template
    Layout --> Annotations
```

### Key Layout Properties
- **Axes**: Configured via `xaxis` and `yaxis`. Plotly auto-detects types like `linear`, `log`, `date`, or `category` [doc/python/axes.md:49-65]().
- **Legend**: Controlled via `layout.legend`. Traces can be grouped using `legendgroup` [doc/python/legend.md:38-40]().
- **Hovermode**: Defines interaction behavior (e.g., `closest`, `x`, `x unified`) [doc/python/hover-text-and-formatting.md:39-72]().
- **Templates**: Figures use templates for consistent styling (e.g., `plotly_white`, `plotly_dark`) [doc/python/templates.md:1-20]().

**Sources:** [doc/python/axes.md:36-65](), [doc/python/legend.md:36-45](), [doc/python/hover-text-and-formatting.md:35-72]()

---

## The Two APIs: plotly.express vs plotly.graph_objects

Plotly.py provides two complementary APIs for creating figures:

Title: API Layer Relationship
```mermaid
graph TB
    User["User Code"]
    
    subgraph HighLevel["High-Level API: plotly.express"]
        PX["px.scatter()<br/>px.bar()<br/>px.line()"]
    end
    
    subgraph LowLevel["Low-Level API: plotly.graph_objects"]
        GO["go.Figure()<br/>go.Scatter()<br/>go.Bar()"]
    end
    
    Figure["go.Figure Instance"]
    
    User --> PX
    User --> GO
    
    PX -->|"Internally uses"| GO
    PX -->|"Returns"| Figure
    GO -->|"Constructs"| Figure
```

### plotly.express (PX)
- **High-level**: Create entire figures in one line [doc/python/plotly-express.md:39-41]().
- **Data-centric**: Native support for Pandas, Polars, and PyArrow via Narwhals [doc/python/v6-changes.md:63-66]().
- **Smart Defaults**: Automatically handles labels, legends, and facets [doc/python/plotly-express.md:73-81]().

### plotly.graph_objects (GO)
- **Low-level**: Fine-grained control over every property [doc/python/graph-objects.md:36-45]().
- **Declarative**: Build figures by adding traces and updating layout manually [doc/python/creating-and-updating-figures.md:91-115]().

**Sources:** [doc/python/plotly-express.md:37-82](), [doc/python/graph-objects.md:36-80](), [doc/python/v6-changes.md:63-66]()

---

## Graph Objects vs Dictionaries: Benefits

While dictionaries are flexible, `graph_objects` provide:
1. **Validation**: Immediate errors for invalid property names or types [doc/python/creating-and-updating-figures.md:68-75]().
2. **Magic Underscores**: Concise notation for nested properties (e.g., `title_text="Title"` instead of `title=dict(text="Title")`) [doc/python/creating-and-updating-figures.md:71-75]().
3. **Methods**: Convenience functions like `fig.update_layout()` and `fig.add_trace()` [doc/python/creating-and-updating-figures.md:147-155]().

**Sources:** [doc/python/creating-and-updating-figures.md:68-155]()

---

## Summary: Core Concepts

| Concept | Description |
|---------|-------------|
| **Figure** | The top-level container (`go.Figure`) [doc/python/figure-structure.md:1-10](). |
| **Trace** | A single set of data and its visualization type [doc/python/figure-structure.md:25-30](). |
| **Layout** | Global settings like axes, titles, and legends [doc/python/figure-structure.md:32-40](). |
| **Renderer** | The framework that displays the figure (e.g., `notebook`, `browser`) [doc/python/renderers.md:52-55](). |
| **Kaleido** | The engine used for static image export (PNG, PDF, etc.) [doc/python/static-image-export.md:43-49](). |

**Sources:** [doc/python/figure-structure.md:1-50](), [doc/python/renderers.md:37-60](), [doc/python/static-image-export.md:38-55]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [_plotly_utils/basevalidators.py](_plotly_utils/basevalidators.py)
- [codegen/__init__.py](codegen/__init__.py)
- [codegen/datatypes.py](codegen/datatypes.py)
- [codegen/figure.py](codegen/figure.py)
- [codegen/utils.py](codegen/utils.py)
- [codegen/validators.py](codegen/validators.py)
- [plotly/animation.py](plotly/animation.py)
- [plotly/basedatatypes.py](plotly/basedatatypes.py)
- [plotly/basewidget.py](plotly/basewidget.py)
- [plotly/graph_objs/__init__.py](plotly/graph_objs/__init__.py)
- [tests/test_plotly_utils/validators/test_subplotid_validator.py](tests/test_plotly_utils/validators/test_subplotid_validator.py)

</details>



This document explains the internal architecture of `plotly.py`, focusing on the class hierarchy, the property management system, and the automated code generation pipeline that synchronizes the Python API with the `plotly.js` engine.

## Overview

Plotly.py's architecture is organized into distinct layers that separate concerns between data specification, validation, code generation, and rendering. At the foundation is the `BaseFigure` class, which manages figure state through a property management system that tracks both user-specified values and library-generated defaults.

### Architectural Layers

```mermaid
graph TB
    subgraph "User-Facing APIs"
        PX["plotly.express<br/>High-level functions"]
        GO["plotly.graph_objects<br/>Figure, Scatter, Bar, etc."]
    end
    
    subgraph "Core Figure System"
        BaseFigure["BaseFigure<br/>plotly/basedatatypes.py:401"]
        BaseFigureWidget["BaseFigureWidget<br/>plotly/basewidget.py:12"]
        GraphObjs["Generated Graph Objects<br/>plotly/graph_objs/*"]
    end
    
    subgraph "Validation Layer"
        ValidatorCache["ValidatorCache<br/>plotly/validator_cache.py"]
        BaseValidator["BaseValidator classes<br/>_plotly_utils/basevalidators.py"]
        ValidatorJSON["_validators.json<br/>plotly/validators/_validators.json"]
    end
    
    subgraph "Code Generation"
        Schema["plot-schema.json<br/>codegen/resources/"]
        Codegen["codegen system<br/>codegen/__init__.py:111"]
        PlotlyNode["PlotlyNode hierarchy<br/>codegen/utils.py:212"]
    end
    
    subgraph "JavaScript Runtime"
        PlotlyJS["plotly.js bundle<br/>package_data/"]
    end
    
    PX --> GO
    GO --> BaseFigure
    BaseFigure --> GraphObjs
    BaseFigureWidget --> BaseFigure
    
    BaseFigure --> ValidatorCache
    ValidatorCache --> ValidatorJSON
    ValidatorJSON --> BaseValidator
    
    Schema --> Codegen
    Codegen --> PlotlyNode
    PlotlyNode --> GraphObjs
    PlotlyNode --> ValidatorJSON
    
    BaseFigure -.serializes to.-> PlotlyJS
```

Sources: [plotly/basedatatypes.py:401-666](), [plotly/basewidget.py:12-150](), [codegen/__init__.py:111-221](), [codegen/utils.py:212-240]()

## Core Figure Management

The `BaseFigure` class ([plotly/basedatatypes.py:401]()) is the central coordinator. It maintains the state of the figure across three primary dimensions: `data` (traces), `layout`, and `frames`.

### BaseFigure Class Hierarchy

```mermaid
classDiagram
    class BasePlotlyType {
        +_props: dict
        +_parent: BasePlotlyType
        +update(dict1, **kwargs)
    }

    class BaseFigure {
        +_data: list~dict~
        +_layout: dict
        +_data_defaults: list~dict~
        +_layout_defaults: dict
        +_data_objs: tuple
        +_layout_obj: Layout
        +add_trace(trace)
        +to_dict()
    }
    
    class BaseFigureWidget {
        +_widget_data: List
        +_widget_layout: Dict
        +_py2js_relayout: Dict
        +_js2py_traceDeltas: Dict
    }
    
    BasePlotlyType <|-- BaseFigure
    BaseFigure <|-- Figure
    BaseFigure <|-- BaseFigureWidget
```

Sources: [plotly/basedatatypes.py:401-666](), [plotly/basewidget.py:12-86](), [plotly/basedatatypes.py:3398-3405]()

### Property Storage and Defaults
`BaseFigure` implements a dual-dictionary system. User-specified values are stored in `_data` and `_layout`, while library-generated defaults (often returned from `plotly.js`) are stored in `_data_defaults` and `_layout_defaults` ([plotly/basedatatypes.py:542-552]()). This allows the library to distinguish between what the user explicitly requested and what the rendering engine provided.

For a deep dive into how these classes manage state, see [Figure Object](#2.1).

## Property System and Validation

Plotly.py uses a strict validation system to ensure that the Python figure structure matches the expectations of the `plotly.js` engine. 

### Validation Flow
When a property is set (e.g., `fig.layout.title = "My Plot"`), the system performs the following:
1. **Validator Lookup**: It retrieves a validator from the `ValidatorCache` ([plotly/validator_cache.py:1-50]()).
2. **Coercion**: The `BaseValidator.validate_coerce` method ([_plotly_utils/basevalidators.py:239]()) attempts to convert the input into a valid type (e.g., converting a list to a read-only numpy array via `copy_to_readonly_numpy_array` ([_plotly_utils/basevalidators.py:67]())).
3. **Storage**: If valid, the value is stored in the underlying `_props` dictionary of the object.

```mermaid
sequenceDiagram
    participant User
    participant GraphObj as "Graph Object (e.g. Scatter)"
    participant Validator as "BaseValidator Subclass"
    participant BaseFigure
    
    User->>GraphObj: set property (e.g. x=[1,2])
    GraphObj->>Validator: validate_coerce([1,2])
    Validator-->>GraphObj: return coerced value
    GraphObj->>BaseFigure: update _data/_layout
```

For more details on type coercion and specific validator types, see [Property System and Validation](#2.2).

## Code Generation Pipeline

Because `plotly.js` is updated frequently, `plotly.py` does not manually define every trace and layout property. Instead, it uses a code generation (`codegen`) system.

### The Codegen Process
1. **Schema Loading**: The system loads `plot-schema.json`, which contains the full specification of every plotly attribute ([codegen/__init__.py:125-130]()).
2. **Node Mapping**: It builds a tree of `PlotlyNode` objects ([codegen/utils.py:212]()) representing the hierarchy of traces and layout.
3. **Class Generation**:
   - `build_datatype_py` ([codegen/datatypes.py:59]()) generates the `graph_objs` classes.
   - `get_validator_params` ([codegen/validators.py:8]()) extracts validation rules into a JSON format used at runtime.
4. **Figure Method Generation**: `build_figure_py` ([codegen/figure.py:15]()) generates the `add_trace` style methods (e.g., `add_scatter`, `add_bar`) on the `Figure` class.

### Code Entity Mapping

```mermaid
graph LR
    subgraph "Natural Language (Schema)"
        S_Trace["'scatter' trace definition"]
        S_Attr["'marker.color' attribute"]
    end

    subgraph "Code Entity Space"
        C_Class["plotly.graph_objs.Scatter<br/>(Generated)"]
        C_Val["ColorValidator<br/>(_plotly_utils/basevalidators.py)"]
        C_Node["TraceNode<br/>(codegen/utils.py)"]
    end

    S_Trace -- mapped by --> C_Node
    C_Node -- generates --> C_Class
    S_Attr -- dictates --> C_Val
```

Sources: [codegen/__init__.py:111-221](), [codegen/datatypes.py:59-117](), [codegen/utils.py:212-240]()

For technical documentation on the `PlotlyNode` hierarchy and how to run the generator, see [Code Generation](#2.3).

---

# Page: Figure Object

# Figure Object

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [_plotly_utils/basevalidators.py](_plotly_utils/basevalidators.py)
- [codegen/__init__.py](codegen/__init__.py)
- [codegen/datatypes.py](codegen/datatypes.py)
- [codegen/figure.py](codegen/figure.py)
- [codegen/utils.py](codegen/utils.py)
- [codegen/validators.py](codegen/validators.py)
- [plotly/animation.py](plotly/animation.py)
- [plotly/basedatatypes.py](plotly/basedatatypes.py)
- [plotly/basewidget.py](plotly/basewidget.py)
- [plotly/graph_objs/__init__.py](plotly/graph_objs/__init__.py)
- [tests/test_plotly_utils/validators/test_subplotid_validator.py](tests/test_plotly_utils/validators/test_subplotid_validator.py)

</details>



The Figure object is the central data structure in Plotly.py, representing a complete visualization with its data, layout, and optional frames. It is primarily implemented through the `BaseFigure` class and its specialized subclasses like `Figure` and `FigureWidget`.

## Overview

The Figure object serves as the container for all elements of a Plotly visualization. It manages:

1.  **Data (`_data`)**: A list of trace dictionaries (scatter, bar, etc.) that define the datasets. [plotly/basedatatypes.py:519-525]()
2.  **Layout (`_layout`)**: Configuration for the visual container (axes, titles, margins). [plotly/basedatatypes.py:565-570]()
3.  **Frames (`_frame_objs`)**: A collection of frame objects used for animations. [plotly/basedatatypes.py:597-605]()

```mermaid
classDiagram
    class BaseFigure {
        -list _data
        -dict _layout
        -tuple _frame_objs
        -dict _data_defaults
        -dict _layout_defaults
        +add_trace(trace)
        +update_layout(dict)
        +to_dict()
    }
    
    class Figure {
        +add_scatter()
        +add_bar()
        +update_traces()
    }
    
    class BaseFigureWidget {
        -Dict _widget_layout
        -List _widget_data
        -Dict _py2js_restyle
        -Dict _js2py_relayout
        +observe()
    }
    
    BaseFigure <|-- Figure
    BaseFigure <|-- BaseFigureWidget
    anywidget_AnyWidget <|-- BaseFigureWidget
    
    note for BaseFigure "Core state management & validation"
    note for Figure "Standard graph_objects implementation"
    note for BaseFigureWidget "ipywidgets/anywidget integration"
```
Sources: [plotly/basedatatypes.py:401-643](), [plotly/basewidget.py:12-105]()

## Figure Class Hierarchy

The architecture separates core state logic from environment-specific display logic:

-   **`BaseFigure`**: Defined in `plotly/basedatatypes.py`. It handles property validation, the `batch_update` context manager, and the translation between graph object instances and JSON-serializable dictionaries. [plotly/basedatatypes.py:401-420]()
-   **`Figure`**: The standard class used in most scripts. It includes code-generated methods like `add_scatter` or `add_histogram` for every trace type defined in the plotly.js schema. [codegen/figure.py:15-108]()
-   **`BaseFigureWidget`**: Inherits from both `BaseFigure` and `anywidget.AnyWidget`. It enables bidirectional communication between the Python kernel and the browser (Jupyter/Lab). [plotly/basewidget.py:12-16]()

Sources: [plotly/basedatatypes.py:401-424](), [plotly/basewidget.py:12-105](), [codegen/figure.py:15-108]()

## Internal State Management

The Figure object maintains its state through several private properties that track user-defined values versus library defaults.

### State Properties
| Property | Description |
| :--- | :--- |
| `_data` | List of dictionaries representing the "clean" trace data (no defaults). [plotly/basedatatypes.py:519-525]() |
| `_layout` | Dictionary representing the "clean" layout properties. [plotly/basedatatypes.py:565-570]() |
| `_data_defaults` | Defaults populated by plotly.js (e.g., auto-calculated axis ranges). [plotly/basedatatypes.py:547-553]() |
| `_layout_defaults` | Defaults for the layout container. [plotly/basedatatypes.py:586-592]() |
| `_grid_str` | Internal representation for mixed-subplot figures. [plotly/basedatatypes.py:634-638]() |

### Data Flow: Property Access
When a user accesses `fig.layout.title`, the system performs a lookup in the `_layout_obj` (an instance of `plotly.graph_objs.Layout`). This object maps back to the Figure's internal `_layout` dictionary to ensure synchronization. [plotly/basedatatypes.py:736-771]()

Sources: [plotly/basedatatypes.py:519-643](), [plotly/basedatatypes.py:736-771]()

## The Validation System

Every assignment to a Figure property triggers the Validator system. This ensures that the Python state always represents a valid plotly.js specification.

```mermaid
sequenceDiagram
    participant User
    participant Figure
    participant Validator as BaseValidator
    participant State as _layout/_data

    User->>Figure: fig.layout.title = "New Title"
    Figure->>Validator: validate_coerce("New Title")
    alt is valid
        Validator-->>Figure: "New Title"
        Figure->>State: Update dict
    else is invalid
        Validator-->>Figure: Raise ValueError
        Figure-->>User: Show valid options
    end
```

Validators are generated during the `codegen` process from `plot-schema.json`. For example, `SubplotidValidator` ensures axis references (like `xaxis2`) are formatted correctly. [tests/test_plotly_utils/validators/test_subplotid_validator.py:11-59]()

Sources: [_plotly_utils/basevalidators.py:239-377](), [codegen/validators.py:8-33]()

## FigureWidget Interactivity

`BaseFigureWidget` manages synchronization with the browser using `traitlets` and `anywidget`. It uses specific message properties to communicate changes without re-rendering the entire figure.

-   **Python -> JS**: Properties like `_py2js_restyle` and `_py2js_relayout` are tagged with `sync=True`. Assigning a value to these triggers an incremental update in the browser. [plotly/basewidget.py:42-46]()
-   **JS -> Python**: Properties like `_js2py_pointsCallback` allow the browser to send click/selection data back to Python. [plotly/basewidget.py:66-71]()
-   **Edit IDs**: `_last_layout_edit_id` and `_last_trace_edit_id` prevent race conditions by tracking which updates have been acknowledged by the frontend. [plotly/basewidget.py:82-83]()

Sources: [plotly/basewidget.py:20-83](), [plotly/basewidget.py:167-170]()

## Code Generation of Figure Classes

The `Figure` class is not written manually; it is produced by `codegen/figure.py`. This script:
1.  Reads the `trace_node` from the schema. [codegen/figure.py:28-32]()
2.  Wraps core methods like `update_traces` and `add_trace`. [codegen/figure.py:122-150]()
3.  Generates typed `add_<trace_type>` methods (e.g., `add_scatter`, `add_bar`) with full docstrings and parameter validation based on the schema. [codegen/figure.py:188-208]()

```mermaid
graph LR
    Schema["plot-schema.json"] --> Generator["codegen/figure.py"]
    Generator --> FigClass["plotly.graph_objs.Figure"]
    Generator --> WidgetClass["plotly.graph_objs.FigureWidget"]
    
    subgraph "Generated Methods"
        FigClass --> add_scatter["add_scatter()"]
        FigClass --> add_histogram["add_histogram()"]
    end
```
Sources: [codegen/figure.py:15-208](), [codegen/__init__.py:135-175]()

## Batch Updates

To improve performance, especially in `FigureWidget`, users can wrap multiple modifications in a `batch_update()` context manager. This suppresses synchronization messages until the block exits, preventing the UI from flickering during multiple small updates. [plotly/basedatatypes.py:617-632]()

Sources: [plotly/basedatatypes.py:617-632]()

---

# Page: Property System and Validation

# Property System and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [_plotly_utils/basevalidators.py](_plotly_utils/basevalidators.py)
- [codegen/__init__.py](codegen/__init__.py)
- [codegen/datatypes.py](codegen/datatypes.py)
- [codegen/figure.py](codegen/figure.py)
- [codegen/utils.py](codegen/utils.py)
- [codegen/validators.py](codegen/validators.py)
- [plotly/animation.py](plotly/animation.py)
- [plotly/basedatatypes.py](plotly/basedatatypes.py)
- [plotly/basewidget.py](plotly/basewidget.py)
- [plotly/callbacks.py](plotly/callbacks.py)
- [plotly/exceptions.py](plotly/exceptions.py)
- [plotly/graph_objs/__init__.py](plotly/graph_objs/__init__.py)
- [plotly/matplotlylib/__init__.py](plotly/matplotlylib/__init__.py)
- [plotly/serializers.py](plotly/serializers.py)
- [plotly/utils.py](plotly/utils.py)
- [tests/test_plotly_utils/validators/test_subplotid_validator.py](tests/test_plotly_utils/validators/test_subplotid_validator.py)

</details>



The property system and validation layer in plotly.py manages how figure properties are stored, accessed, validated, and synchronized between Python objects and their underlying dictionaries. This system ensures type safety, provides helpful error messages, and enables features like nested property access and intelligent defaults.

## Overview

The property system consists of two tightly integrated components:

1.  **Property Management**: How properties are stored in `_props`, accessed via `__getitem__`/`__setitem__`, and synchronized between parent and child objects.
2.  **Validation Layer**: Type checking, value coercion, and schema conformance via validator classes generated from the plotly.js schema.

Title: Property System Architecture

```mermaid
flowchart TB
    subgraph "User API"
        UserCode["User Code:<br/>fig.layout.xaxis.title = 'X'<br/>trace.marker.color = 'red'"]
    end
    
    subgraph "Property Management"
        BasePlotlyType["BasePlotlyType<br/>__getitem__ / __setitem__<br/>_props dict<br/>_parent reference"]
        PathResolution["Path Resolution:<br/>_str_to_dict_path_full()<br/>_check_path_in_prop_tree()"]
        PropStorage["Property Storage:<br/>_props (user values)<br/>_prop_defaults (widget defaults)<br/>_orphan_props (unparented)"]
    end
    
    subgraph "Validation Layer"
        ValidatorCache["ValidatorCache:<br/>get_validator()"]
        Validators["Validator Classes:<br/>NumberValidator<br/>StringValidator<br/>CompoundValidator<br/>etc."]
        ValidateCoerce["validate_coerce():<br/>Type checking<br/>Value coercion<br/>Range validation"]
    end
    
    subgraph "Code Generation"
        Schema["plot-schema.json"]
        CodegenValidators["codegen/validators.py:<br/>get_validator_params()"]
        ValidatorJSON["validators/_validators.json"]
    end
    
    UserCode --> BasePlotlyType
    BasePlotlyType --> PathResolution
    BasePlotlyType --> PropStorage
    BasePlotlyType --> ValidatorCache
    ValidatorCache --> Validators
    Validators --> ValidateCoerce
    
    Schema --> CodegenValidators
    CodegenValidators --> ValidatorJSON
    ValidatorJSON -.loads at runtime.-> ValidatorCache
```

Sources: [plotly/basedatatypes.py:50-132](), [plotly/basedatatypes.py:159-249](), [codegen/validators.py:8-34](), [codegen/validators.py:57-84]()

## Property Management System

### BasePlotlyType and Property Storage

`BasePlotlyType` is the base class for all plotly graph objects (traces, layout components, etc.). It manages property storage and access through a dictionary-based system.

Title: BasePlotlyType Property Storage Model

```mermaid
classDiagram
    class BasePlotlyType {
        +_props: dict
        +_prop_defaults: dict
        +_orphan_props: dict
        +_parent: BasePlotlyType | BaseFigure
        +_validators: dict
        +__getitem__(prop)
        +__setitem__(prop, value)
        +_get_validator(prop)
    }
    
    class BaseFigure {
        +_data: list[dict]
        +_data_objs: tuple[BaseTraceType]
        +_data_defaults: list[dict]
        +_layout: dict
        +_layout_obj: Layout
        +_layout_defaults: dict
    }
    
    BaseFigure --> BasePlotlyType: uses for layout/traces
    BasePlotlyType --> BasePlotlyType: parent-child hierarchy
```

**Key Property Storage Locations:**

| Location | Purpose | When Used |
| :--- | :--- | :--- |
| `_props` | User-specified property values | When object has a parent (reparented) |
| `_orphan_props` | Property values before reparenting | When object created standalone |
| `_prop_defaults` | Widget-computed defaults | FigureWidget only, populated by JS |
| `_parent` | Reference to parent object | Links child to parent's storage |

Sources: [plotly/basedatatypes.py:159-249](), [plotly/basewidget.py:20-32]()

### Property Path Resolution

Property paths like `"layout.xaxis.title.text"` or `"data[0].marker.color"` are parsed into tuples for navigation through the object hierarchy.

Title: Property Path Processing

```mermaid
flowchart LR
    Input["'layout.xaxis.title'"]
    Parse["_str_to_dict_path_full()"]
    Tuple["('layout', 'xaxis', 'title')"]
    Traverse["Traverse hierarchy:<br/>fig['layout']['xaxis']['title']"]
    Result["Title object"]
    
    Input --> Parse
    Parse --> Tuple
    Tuple --> Traverse
    Traverse --> Result
```

The `_str_to_dict_path_full()` function handles:
*   Dot-separated paths: `"foo.bar.baz"` [plotly/basedatatypes.py:70-70]()
*   Array indices: `"data[0].x"` [plotly/basedatatypes.py:123-127]()
*   Underscore properties: `"error_x"` → special handling for `_valid_underscore_properties` [plotly/basedatatypes.py:74-83]()
*   Trailing underscores: `"title_"` → preserved as-is [plotly/basedatatypes.py:90-112]()

Sources: [plotly/basedatatypes.py:50-132]()

### Undefined Sentinel

The `Undefined` sentinel distinguishes between "remove property" (`None`) and "leave unchanged" (`Undefined`):
*   Setting a property to `None` removes any existing value. [plotly/basedatatypes.py:27-27]()
*   Setting a property to `Undefined` leaves the existing value unmodified. [plotly/basedatatypes.py:28-28]()

Sources: [plotly/basedatatypes.py:26-29]()

### Reparenting and Property Synchronization

When trace or layout objects are added to a figure, they are "reparented." Their `_parent` reference is updated to point to the figure, and their properties are moved from `_orphan_props` to the parent's storage dictionaries (e.g., `_data` or `_layout`).

Title: Reparenting Process

```mermaid
sequenceDiagram
    participant User
    participant Trace as "Scatter (orphaned)"
    participant Figure as "BaseFigure"
    
    User->>Trace: scatter = go.Scatter(x=[1,2], y=[3,4])
    Note over Trace: _orphan_props = {'x': [1,2], 'y': [3,4]}<br/>_parent = None
    
    User->>Figure: fig.add_trace(scatter)
    Figure->>Figure: Copy trace._orphan_props to _data[i]
    Figure->>Trace: trace._parent = fig<br/>trace._trace_ind = i
    Figure->>Trace: trace._orphan_props.clear()
    
    Note over Trace: Now reads/writes from fig._data[i]<br/>_parent = fig<br/>_orphan_props = {}
```

Sources: [plotly/basedatatypes.py:159-249](), [codegen/figure.py:147-150]()

## Validator System

### Validator Class Hierarchy

Validators check property types and values. Each validator type corresponds to a `valType` in the plotly.js schema.

Title: Validator Class Hierarchy

```mermaid
classDiagram
    class BaseValidator {
        +plotly_name: str
        +parent_name: str
        +validate_coerce(v, skip_invalid, _validate)
    }
    
    BaseValidator <|-- DataArrayValidator
    BaseValidator <|-- InfoArrayValidator
    BaseValidator <|-- EnumeratedValidator
    BaseValidator <|-- BooleanValidator
    BaseValidator <|-- NumberValidator
    BaseValidator <|-- IntegerValidator
    BaseValidator <|-- StringValidator
    BaseValidator <|-- ColorValidator
    BaseValidator <|-- ColorscaleValidator
    BaseValidator <|-- SubplotidValidator
    BaseValidator <|-- CompoundValidator
    BaseValidator <|-- CompoundArrayValidator
    BaseValidator <|-- BaseDataValidator
    
    class CompoundValidator {
        +data_class_str: str
        +validate_coerce(v)
    }
    
    class BaseDataValidator {
        +class_strs_map: dict
        +validate_coerce(v)
    }
```

**Common Validator Types:**

| Validator | Schema valType | Python Type | Example Properties |
| :--- | :--- | :--- | :--- |
| `NumberValidator` | `number`, `angle` | `int`, `float` | `opacity`, `width`, `angle` |
| `IntegerValidator` | `integer` | `int` | `nticks`, `ticklen` |
| `StringValidator` | `string` | `str` | `text`, `name` |
| `EnumeratedValidator` | `enumerated` | specific strings | `mode`, `barmode` |
| `BooleanValidator` | `boolean` | `bool` | `visible`, `showlegend` |
| `DataArrayValidator` | `data_array` | `numpy.ndarray` | `x`, `y`, `z` |
| `SubplotidValidator` | `subplotid` | `str` | `xaxis`, `yaxis`, `geo` |
| `CompoundValidator` | object | nested object | `marker`, `line` |

Sources: [codegen/datatypes.py:34-56](), [_plotly_utils/basevalidators.py:132-132](), [tests/test_plotly_utils/validators/test_subplotid_validator.py:10-11]()

### Validator Generation from Schema

Validators are generated at build time from `plot-schema.json`. The process extracts validation parameters from each property definition.

Title: Validator Generation Pipeline

```mermaid
flowchart LR
    Schema["plot-schema.json:<br/>traces, layout attributes"]
    TraverseSchema["PlotlyNode.get_all_datatype_nodes():<br/>Traverse schema tree"]
    ExtractParams["get_validator_params():<br/>Extract valType, min, max, etc."]
    StoreJSON["Write validators/_validators.json:<br/>{parent.property: {params, superclass}}"]
    Runtime["Runtime: ValidatorCache.get_validator():<br/>Load JSON, instantiate validator"]
    
    Schema --> TraverseSchema
    TraverseSchema --> ExtractParams
    ExtractParams --> StoreJSON
    StoreJSON --> Runtime
```

Key code generation functions:
*   `get_validator_params(node, store)`: Extracts validation params (min, max, values) from a `PlotlyNode` and adds them to a store dictionary. [codegen/validators.py:8-32]()
*   `get_data_validator_params(base_trace_node, store)`: Specifically generates parameters for the `BaseDataValidator` which handles lists of traces. [codegen/validators.py:35-54]()
*   `write_validator_json(outdir, params)`: Serializes all validator parameters into `validators/_validators.json`. [codegen/validators.py:57-83]()

Sources: [codegen/validators.py:8-83](), [codegen/__init__.py:176-196]()

## Validation and Coercion Process

### Type Coercion Logic

Validators attempt to coerce values to the expected type when possible. For example, `copy_to_readonly_numpy_array` handles conversion of lists, tuples, and pandas objects into read-only numpy arrays for `data_array` types. [_plotly_utils/basevalidators.py:67-179]()

**Coercion Examples:**
*   **Numbers**: Scalar values (like `numpy.float32`) are converted to native Python scalars via `to_scalar_or_list`. [_plotly_utils/basevalidators.py:41-64]()
*   **Subplot IDs**: `SubplotidValidator` coerces "geo1" to "geo" for consistency. [tests/test_plotly_utils/validators/test_subplotid_validator.py:32-34]()
*   **Numpy Conversion**: Heterogeneous arrays are forced to `object` type to avoid silent string conversion by numpy. [_plotly_utils/basevalidators.py:165-173]()

Sources: [_plotly_utils/basevalidators.py:41-179](), [tests/test_plotly_utils/validators/test_subplotid_validator.py:32-34]()

### Special Validators

**DataValidator** - Validates trace lists and dispatches to appropriate trace class:
*   Uses a `class_strs_map` to map trace type strings (e.g., "scatter") to their corresponding Python class names (e.g., "Scatter"). [codegen/validators.py:99-109]()
*   Constructed via `get_data_validator_instance`. [codegen/validators.py:112-132]()

**SubplotidValidator** - Validates IDs for subplots (e.g., "xaxis2", "geo"):
*   Enforces that IDs must not be empty and must follow naming conventions (e.g., must begin with the base name like 'geo'). [tests/test_plotly_utils/validators/test_subplotid_validator.py:47-59]()

Sources: [codegen/validators.py:86-132](), [tests/test_plotly_utils/validators/test_subplotid_validator.py:1-112]()

## Integration with Figure Objects

The validation system is integrated into the `BaseFigure` and `BaseFigureWidget` constructors.

```mermaid
classDiagram
    class BaseFigure {
        +__init__(data, layout_plotly, frames, skip_invalid)
    }
    
    class BaseFigureWidget {
        +_last_layout_edit_id: Integer
        +_last_trace_edit_id: Integer
        +__init__(data, layout, frames, skip_invalid)
    }
    
    BaseFigure <|-- BaseFigureWidget
```

*   **BaseFigure**: Validates initial data, layout, and frames during construction. [plotly/basedatatypes.py:159-249]()
*   **BaseFigureWidget**: Extends this by tracking "edit IDs" (`_last_layout_edit_id`) to ensure property defaults are not updated while frontend edits are in process. [plotly/basewidget.py:73-83]()
*   **Validation Control**: `BaseFigureWidget` explicitly disables the ability to disable validation (`_allow_disable_validation = False`) to maintain synchronization with the JavaScript frontend. [plotly/basewidget.py:86-86]()

Sources: [plotly/basewidget.py:12-148](), [codegen/figure.py:15-108]()

## Error Handling

Invalid property paths trigger detailed errors. The system uses `_check_path_in_prop_tree` to walk down the property tree and identify where a lookup fails (e.g., `KeyError`, `ValueError`). [plotly/basedatatypes.py:159-188]()

If a property path is invalid, the system can "cast" the resulting exception to a more relevant type to provide better feedback to the user. [plotly/basedatatypes.py:166-173]()

Sources: [plotly/basedatatypes.py:159-249]()

---

# Page: Code Generation

# Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [_plotly_utils/basevalidators.py](_plotly_utils/basevalidators.py)
- [codegen/__init__.py](codegen/__init__.py)
- [codegen/datatypes.py](codegen/datatypes.py)
- [codegen/figure.py](codegen/figure.py)
- [codegen/resources/plot-schema.json](codegen/resources/plot-schema.json)
- [codegen/utils.py](codegen/utils.py)
- [codegen/validators.py](codegen/validators.py)
- [js/package-lock.json](js/package-lock.json)
- [js/package.json](js/package.json)
- [plotly/animation.py](plotly/animation.py)
- [plotly/basedatatypes.py](plotly/basedatatypes.py)
- [plotly/basewidget.py](plotly/basewidget.py)
- [plotly/graph_objs/__init__.py](plotly/graph_objs/__init__.py)
- [plotly/graph_objs/_figure.py](plotly/graph_objs/_figure.py)
- [plotly/graph_objs/_figurewidget.py](plotly/graph_objs/_figurewidget.py)
- [plotly/graph_objs/layout/_legend.py](plotly/graph_objs/layout/_legend.py)
- [plotly/graph_objs/layout/_shape.py](plotly/graph_objs/layout/_shape.py)
- [plotly/graph_objs/layout/newshape/_label.py](plotly/graph_objs/layout/newshape/_label.py)
- [plotly/graph_objs/layout/shape/_label.py](plotly/graph_objs/layout/shape/_label.py)
- [plotly/graph_objs/scatter/marker/_line.py](plotly/graph_objs/scatter/marker/_line.py)
- [plotly/graph_objs/scattercarpet/marker/_line.py](plotly/graph_objs/scattercarpet/marker/_line.py)
- [plotly/graph_objs/scattergeo/marker/_line.py](plotly/graph_objs/scattergeo/marker/_line.py)
- [plotly/offline/_plotlyjs_version.py](plotly/offline/_plotlyjs_version.py)
- [plotly/package_data/plotly.min.js](plotly/package_data/plotly.min.js)
- [plotly/validators/_validators.json](plotly/validators/_validators.json)
- [tests/test_plotly_utils/validators/test_subplotid_validator.py](tests/test_plotly_utils/validators/test_subplotid_validator.py)

</details>



This document explains the code generation system in plotly.py, which automatically creates Python classes and validators from a JSON schema. The code generation system is responsible for creating the graph objects, validators, and figure classes that form the core of the plotly.py library.

For information about the validation system that uses the generated validators, see [2.2 Property System and Validation]().

## Overview

The plotly.py library uses a code generation approach to create Python classes from a JSON schema (`plot-schema.json`) that defines the structure of plotly figures. This approach ensures that the Python API stays in sync with the underlying plotly.js library and reduces the amount of boilerplate code that needs to be maintained manually.

The code generation process:
1. Reads a JSON schema file that defines the structure of plotly figures [codegen/__init__.py:125-130]().
2. Generates Python validator parameters stored in a JSON manifest [codegen/validators.py:57-83]().
3. Generates Python datatype classes (graph objects) for each compound object in the schema [codegen/datatypes.py:59-73]().
4. Generates `Figure` and `FigureWidget` classes that integrate these validators and datatypes [codegen/figure.py:14-14]().

Sources:
[codegen/__init__.py:111-218]()
[codegen/utils.py:10-15]()

## Code Generation Architecture

The following diagram illustrates the flow from the raw plotly.js schema to the generated Python source files.

### Codegen Data Flow
```mermaid
graph TD
    subgraph "Input Space"
        Schema["plot-schema.json"]
    end

    subgraph "Logic Space (codegen/)"
        Parser["PlotlyNode Hierarchy"]
        ValGen["validators.py: get_validator_params"]
        TypeGen["datatypes.py: build_datatype_py"]
        FigGen["figure.py: write_figure_classes"]
    end

    subgraph "Entity Space (plotly/)"
        ValJSON["validators/_validators.json"]
        GraphObjs["graph_objs/ (Generated Classes)"]
        BaseFigure["graph_objs/_figure.py"]
        BaseWidget["graph_objs/_figurewidget.py"]
    end

    Schema --> Parser
    Parser --> ValGen
    Parser --> TypeGen
    Parser --> FigGen
    
    ValGen --> ValJSON
    TypeGen --> GraphObjs
    FigGen --> BaseFigure
    FigGen --> BaseWidget
```

Sources:
[codegen/__init__.py:111-218]()
[codegen/utils.py:212-240]()
[codegen/validators.py:8-32]()
[codegen/datatypes.py:59-115]()

## Schema Parsing

The code generation process begins with parsing `plot-schema.json`. This schema defines all available trace types, layout properties, and frame properties. Before parsing, `preprocess_schema` is called to inject codegen-friendly structures, such as transforming the template system into a recursive object tree [codegen/__init__.py:42-89]().

The schema is traversed using the `PlotlyNode` class hierarchy. This hierarchy creates a tree of nodes representing the structure of the schema.

- **`PlotlyNode`**: The base class representing any node in the schema [codegen/utils.py:212-215]().
- **`TraceNode`**: Specialized for trace types (e.g., scatter, bar) [codegen/utils.py:16-16]().
- **`LayoutNode`**: Specialized for the layout object [codegen/utils.py:18-18]().
- **`FrameNode`**: Specialized for the frame object [codegen/utils.py:19-19]().

### Node Hierarchy Entity Mapping
```mermaid
classDiagram
    class PlotlyNode {
        +plotly_schema: dict
        +node_path: tuple
        +is_compound: bool
        +is_datatype: bool
        +get_validator_params()
    }
    
    class TraceNode {
        +trace_type: str
    }
    
    class LayoutNode {
        +layout_type: str
    }
    
    class FrameNode {
        +frame_type: str
    }
    
    PlotlyNode <|-- TraceNode
    PlotlyNode <|-- LayoutNode
    PlotlyNode <|-- FrameNode
```

Sources:
[codegen/utils.py:212-240]()
[codegen/__init__.py:132-166]()

## Validator Generation

Instead of generating unique Python files for every single property validator, the system generates a centralized `_validators.json` file. This file contains the constructor parameters for the base validator classes defined in `_plotly_utils.basevalidators` [codegen/validators.py:57-83]().

The `get_validator_params` function extracts attributes from a `PlotlyNode` (like `min`, `max`, `values`, or `dflt`) and maps them to a specific superclass name (e.g., `NumberValidator`, `EnumeratedValidator`) [codegen/validators.py:8-32]().

### Validator Mapping
| Plotly Type | Python Typing | Base Validator Class |
| :--- | :--- | :--- |
| `data_array` | `numpy.ndarray` | `DataArrayValidator` |
| `info_array` | `list` | `InfoArrayValidator` |
| `number` | `int\|float` | `NumberValidator` |
| `boolean` | `bool` | `BooleanValidator` |
| `enumerated` | `Any` | `EnumeratedValidator` |

Sources:
[codegen/datatypes.py:19-56]()
[codegen/validators.py:8-32]()
[_plotly_utils/basevalidators.py:685-761]()

## Datatype Generation

For each compound object (e.g., a Trace, a Layout, or a nested Marker object), a Python class is generated. These classes form the `graph_objs` API.

The `build_datatype_py` function constructs the source code for these classes [codegen/datatypes.py:59-73](). Key features of generated datatypes include:
- **Inheritance**: Compound nodes inherit from `BasePlotlyType` (aliased as `_BasePlotlyType`) [codegen/datatypes.py:100-117]().
- **Properties**: Every child attribute in the schema becomes a Python `@property` with a corresponding `@setter` [codegen/datatypes.py:228-248]().
- **Docstrings**: Descriptions are pulled from the schema and formatted for Python docstrings [codegen/datatypes.py:202-226]().
- **Validation Integration**: Setters perform validation by calling `self["prop"] = val`, which triggers the underlying `BasePlotlyType` validation logic [codegen/datatypes.py:243-248]().

Sources:
[codegen/datatypes.py:59-250]()
[plotly/basedatatypes.py:401-450]()

## Figure Class Generation

The `Figure` and `FigureWidget` classes are the primary containers for plotly data. These are generated to include specific validators for `data`, `layout`, and `frames` [codegen/figure.py:14-14]().

- **`Figure`**: Inherits from `BaseFigure` [codegen/__init__.py:214-219]().
- **`FigureWidget`**: Inherits from `BaseFigureWidget` (which in turn inherits from `anywidget.AnyWidget`) to support bidirectional communication in Jupyter environments [plotly/basewidget.py:12-20]().

Sources:
[codegen/figure.py:14-14]()
[plotly/basewidget.py:12-20]()
[plotly/graph_objs/__init__.py:43-43]()

## Execution Flow

The code generation is triggered by `perform_codegen(outdir)`. The sequence of operations is as follows:

1. **Cleanup**: Existing generated directories (`validators/`, `graph_objs/`) are removed [codegen/__init__.py:118-121]().
2. **Loading**: `plot-schema.json` is loaded and preprocessed [codegen/__init__.py:123-133]().
3. **Node Building**: The node tree is constructed for Traces, Layout, and Frames [codegen/__init__.py:138-174]().
4. **Validator Mapping**: Parameters for all property validators are aggregated into a dictionary [codegen/__init__.py:177-193]().
5. **Serialization**: `_validators.json` is written to disk [codegen/__init__.py:196-196]().
6. **Class Writing**: Python source files for all compound datatypes and figure classes are written using `write_datatype_py` and `write_figure_classes` [codegen/__init__.py:202-218]().
7. **Formatting**: The generated code is automatically formatted using `ruff` [codegen/__init__.py:105-108]().

Sources:
[codegen/__init__.py:92-293]()

## Example: Generated Property Logic

When a `Scatter` trace is generated, its `marker` property is defined as follows in the generated code:

```python
@property
def marker(self):
    """
    Sets the marker attributes.
    ...
    """
    return self["marker"]

@marker.setter
def marker(self, val):
    self["marker"] = val
```

The assignment `self["marker"] = val` internally looks up the `MarkerValidator` defined in the generated `_validators.json` to ensure the input `val` matches the expected schema [plotly/basedatatypes.py:159-193]().

Sources:
[codegen/datatypes.py:228-250]()
[plotly/basedatatypes.py:159-193]()

---

# Page: High-Level API: Plotly Express

# High-Level API: Plotly Express

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [_plotly_utils/colors/__init__.py](_plotly_utils/colors/__init__.py)
- [commands.py](commands.py)
- [doc/python/animations.md](doc/python/animations.md)
- [doc/python/candlestick-charts.md](doc/python/candlestick-charts.md)
- [doc/python/figure-labels.md](doc/python/figure-labels.md)
- [doc/python/figure-structure.md](doc/python/figure-structure.md)
- [doc/python/interactive-html-export.md](doc/python/interactive-html-export.md)
- [doc/python/legend.md](doc/python/legend.md)
- [doc/python/orca-management.md](doc/python/orca-management.md)
- [doc/python/plot-data-from-csv.md](doc/python/plot-data-from-csv.md)
- [doc/python/plotly-express.md](doc/python/plotly-express.md)
- [doc/python/sankey-diagram.md](doc/python/sankey-diagram.md)
- [doc/python/static-image-export.md](doc/python/static-image-export.md)
- [doc/python/static-image-generation-migration.md](doc/python/static-image-generation-migration.md)
- [doc/python/styling-plotly-express.md](doc/python/styling-plotly-express.md)
- [plotly/data/__init__.py](plotly/data/__init__.py)
- [plotly/express/_core.py](plotly/express/_core.py)
- [plotly/express/data/__init__.py](plotly/express/data/__init__.py)
- [plotly/graph_objs/layout/_template.py](plotly/graph_objs/layout/_template.py)
- [plotly/io/_templates.py](plotly/io/_templates.py)
- [tests/test_core/test_graph_objs/test_graph_objs.py](tests/test_core/test_graph_objs/test_graph_objs.py)
- [tests/test_optional/test_px/test_px.py](tests/test_optional/test_px/test_px.py)
- [tests/test_optional/test_px/test_px_functions.py](tests/test_optional/test_px/test_px_functions.py)

</details>



## Purpose and Scope

Plotly Express (`plotly.express`, commonly imported as `px`) is the high-level, declarative API for creating interactive visualizations in plotly.py. It provides a concise, one-line interface for generating complete figures with sensible defaults, automatic styling, and built-in support for faceting, animations, and color mapping [doc/python/plotly-express.md:25-39](). Plotly Express functions accept tabular data (DataFrames, arrays, or dictionaries) and return fully-configured `go.Figure` objects that can be further customized using the graph_objects API [plotly/express/_core.py:39]().

This page covers the architecture, design principles, and core functionality of Plotly Express. For specific chart types and their parameters, see:
- Basic chart types (scatter, line, bar): [Basic Chart Types](#3.1)
- Statistical charts (histogram, box, violin): [Statistical and Distribution Charts](#3.2)
- Geographic visualizations: [Maps and Geospatial Visualization](#3.3)
- 3D and network graphs: [3D and Scientific Charts](#3.4)
- Hierarchical and financial charts: [Hierarchical and Financial Charts](#3.5)
- Data processing and input formats: [Data Input and Processing](#3.6)

For low-level control over figure construction, see [Low-Level API: Graph Objects](#4).

---

## Architecture Overview

### Position in the System

Plotly Express sits at the user-facing API layer, serving as a convenience wrapper that generates graph_objects traces and layout configurations. It does not implement its own rendering logic; instead, it constructs `BaseFigure` instances populated with the appropriate trace objects [doc/python/plotly-express.md:39]().

Title: Plotly Express in the Architecture Stack
```mermaid
graph TB
    UserCode["User Code<br/>px.scatter(df, ...)"]
    PXModule["plotly.express module<br/>~30+ chart functions"]
    MakeTraces["Trace Generation<br/>_core.py:make_figure()"]
    DataProcessing["Data Processing<br/>Narwhals DataFrame API<br/>_core.py:build_dataframe()"]
    
    BaseFig["BaseFigure instance<br/>graph_objects.Figure"]
    GraphObjs["Graph Objects<br/>go.Scatter, go.Bar, etc."]
    
    Templates["Template System<br/>Default styling"]
    Validation["Property Validation<br/>validators/*"]
    
    UserCode --> PXModule
    PXModule --> DataProcessing
    PXModule --> MakeTraces
    
    DataProcessing --> MakeTraces
    MakeTraces --> GraphObjs
    MakeTraces --> BaseFig
    
    Templates -.applies defaults.-> MakeTraces
    GraphObjs --> Validation
    BaseFig --> Validation
```

The key architectural principle is that Plotly Express functions are **generators**, not a separate rendering system. Each `px.scatter()`, `px.bar()`, etc. call ultimately invokes code paths that create standard `go.Figure` objects with pre-configured traces and layout properties [doc/python/plotly-express.md:39-41]().

Sources: [doc/python/plotly-express.md:37-72](), [plotly/express/_core.py:1-52]()

---

## Core Design Principles

### Declarative API Surface

Plotly Express functions follow a consistent signature pattern, accepting a `data_frame` and mapping columns to visual arguments [doc/python/plotly-express.md:70-80](). All parameters are optional, and the API automatically infers reasonable defaults based on the data.

### DataFrame Agnostic via Narwhals

Plotly Express uses the [Narwhals](https://github.com/narwhals-dev/narwhals) library to provide a DataFrame-agnostic interface [plotly/express/_core.py:17-22](). This allows users to pass DataFrames from pandas, polars, pyarrow, and others [plotly/express/_core.py:161-167]().

Title: DataFrame Abstraction Layer
```mermaid
graph LR
    PandasDF["pandas.DataFrame"]
    PolarsDF["polars.DataFrame"]
    PyArrowTable["pyarrow.Table"]
    VaexDF["vaex.DataFrame"]
    
    NarwhalsAPI["Narwhals Wrapper<br/>_core.py:nw.from_native()"]
    
    PXFunction["px.scatter()<br/>px.bar()<br/>etc."]
    
    PandasDF --> NarwhalsAPI
    PolarsDF --> NarwhalsAPI
    PyArrowTable --> NarwhalsAPI
    VaexDF --> NarwhalsAPI
    
    NarwhalsAPI --> PXFunction
```

Sources: [plotly/express/_core.py:17-22](), [plotly/express/_core.py:161-167](), [tests/test_optional/test_px/test_px.py:12-14]()

---

## Figure Generation Pipeline

### From Data to Figure

The figure generation process in Plotly Express follows a multi-stage pipeline:

Title: Plotly Express Figure Generation Pipeline
```mermaid
graph TD
    Input["User Input<br/>df, x, y, color, etc."]
    
    ValidateArgs["Argument Validation<br/>_core.py"]
    ProcessData["Data Processing<br/>- Column selection<br/>- Type inference"]
    
    BuildMapping["Build Encodings<br/>- Color mapping<br/>- Size mapping"]
    
    GroupData["Group & Facet<br/>- Facet by row/col<br/>- Animation frames"]
    
    MakeTraces["Generate Traces<br/>One trace per group"]
    
    ConfigLayout["Configure Layout<br/>- Axes<br/>- Legend"]
    
    ApplyTemplate["Apply Template<br/>px.defaults.template"]
    
    Output["go.Figure<br/>Ready to display"]
    
    Input --> ValidateArgs
    ValidateArgs --> ProcessData
    ProcessData --> BuildMapping
    BuildMapping --> GroupData
    GroupData --> MakeTraces
    MakeTraces --> ConfigLayout
    ConfigLayout --> ApplyTemplate
    ApplyTemplate --> Output
```

Key functions and classes involved in this pipeline (all in `plotly/express/_core.py`):
1. **`PxDefaults`** - Manages global defaults for templates, colors, and labels [plotly/express/_core.py:54-95]().
2. **`Mapping`** - Named tuple defining how data columns map to visual variables [plotly/express/_core.py:127-138]().
3. **`TraceSpec`** - Defines the constructor and attributes for specific trace types [plotly/express/_core.py:139]().

Sources: [plotly/express/_core.py:31-140](), [doc/python/plotly-express.md:70-82]()

### Trace Generation Strategy

Unlike manual graph_objects construction where users create traces individually, Plotly Express automatically generates multiple traces based on the data structure [doc/python/plotly-express.md:75](). For example, mapping a column to `color` creates one trace per unique value to ensure a meaningful legend [doc/python/legend.md:38-40]().

Sources: [doc/python/legend.md:38-40](), [doc/python/plotly-express.md:75](), [plotly/express/_core.py:39-48]()

---

## Key Features

### Automatic Label Generation

Plotly Express automatically generates human-readable labels for axes, legends, and hover text based on column names [doc/python/figure-labels.md:37-43](). The `labels` parameter allows overriding these defaults using a dictionary mapping [plotly/express/_core.py:142-147]().

Sources: [doc/python/figure-labels.md:37-43](), [plotly/express/_core.py:142-147](), [tests/test_optional/test_px/test_px.py:71-82]()

### Faceting (Small Multiples)

The `facet_row` and `facet_col` parameters create subplot grids, where each subplot shows a subset of the data [doc/python/plotly-express.md:80](). This is managed internally by grouping data and assigning each group to a specific subplot reference [plotly/express/_core.py:39]().

Sources: [doc/python/plotly-express.md:80](), [plotly/express/_core.py:39](), [tests/test_optional/test_px/test_px.py:71-82]()

### Animation Support

The `animation_frame` parameter creates animated figures with time-slider controls [doc/python/animations.md:37-49](). Plotly Express generates a `frames` list in the figure object and configures `updatemenus` for play/pause functionality [doc/python/animations.md:88-105]().

Sources: [doc/python/animations.md:37-49](), [doc/python/animations.md:88-105](), [plotly/express/_core.py:39]()

### Color Management

Plotly Express handles both discrete and continuous color mapping automatically [doc/python/plotly-express.md:79]().
- **Discrete Colors**: Maps unique categorical values to a sequence of colors (e.g., `color_discrete_sequence`) [plotly/express/_core.py:59-60]().
- **Continuous Colors**: Maps numeric values to a colorscale (e.g., `color_continuous_scale`) [plotly/express/_core.py:61]().

Sources: [doc/python/plotly-express.md:79](), [plotly/express/_core.py:59-61](), [tests/test_optional/test_px/test_px.py:144-154]()

---

## Relationship to Graph Objects

Plotly Express and graph_objects are complementary. PX is built on top of `graph_objects` and returns `go.Figure` instances [doc/python/plotly-express.md:39]().

| Aspect | Plotly Express (`px`) | Graph Objects (`go`) |
|--------|----------------------|---------------------|
| **Purpose** | High-level, rapid creation | Low-level, granular control |
| **Code Verbosity** | Concise (one-liners) | Verbose (explicit traces) |
| **Data Handling** | Automatic (tidy data) | Manual (trace by trace) |
| **Output** | `go.Figure` instance | `go.Figure` instance |

### Combining px and go

Users often start with Plotly Express and then use `update_layout` or `update_traces` to refine the figure [doc/python/figure-labels.md:78-87]().

```python
import plotly.express as px
fig = px.scatter(df, x="x", y="y", color="cat")
fig.update_layout(title_font_size=20) # Refining with graph_objects methods
```

Sources: [doc/python/plotly-express.md:39](), [doc/python/figure-labels.md:78-87](), [doc/python/figure-structure.md:36-42]()

---

## Module Structure

The `plotly.express` module is organized into specialized chart type functions and a shared core engine.

Title: Plotly Express Module Organization
```mermaid
graph TB
    PublicAPI["plotly.express<br/>__init__.py"]
    
    Core["_core.py<br/>make_figure()<br/>build_dataframe()"]
    
    ChartTypes["_chart_types.py<br/>scatter(), line(), bar()"]
    SpecialInputs["_special_inputs.py<br/>Constant, Range, IdentityMap"]
    Data["data/ sub-module<br/>px.data.tips(), px.data.iris()"]
    
    PublicAPI --> ChartTypes
    ChartTypes --> Core
    Core --> SpecialInputs
    PublicAPI --> Data
```

Sources: [plotly/express/_core.py:1-48](), [plotly/express/_special_inputs.py:4](), [plotly/express/data/__init__.py]()

---

## Special Argument Types

Plotly Express supports several special classes in `plotly.express._special_inputs` for non-standard data mapping [plotly/express/_core.py:4]():

- **`Constant`**: Used to assign a single value to all data points without it being a column in the DataFrame.
- **`Range`**: Generates a numeric sequence (0, 1, 2...) to be used as an axis.
- **`IdentityMap`**: Used when the input data is already in the format required by the trace.

Sources: [plotly/express/_core.py:4](), [doc/python/plotly-express.md:72]()

---

## Template Integration

Plotly Express figures automatically apply the currently active template [tests/test_optional/test_px/test_px.py:122-124](). The global default can be set via `pio.templates.default` or specifically for Plotly Express via `px.defaults.template` [tests/test_optional/test_px/test_px.py:126-134]().

Sources: [tests/test_optional/test_px/test_px.py:122-134](), [plotly/express/_core.py:77]()

---

## Integration Points

Plotly Express integrates with the broader Plotly ecosystem:

Title: Plotly Express Integration Points
```mermaid
graph TB
    PX["plotly.express"]
    
    GO["graph_objects"]
    PIO["plotly.io"]
    Subplots["plotly.subplots"]
    
    Output["Output Methods<br/>fig.show()<br/>fig.write_image()"]
    
    PX --> GO
    PX --> Subplots
    GO --> PIO
    PIO --> Output
```

- **Subplots**: Faceting uses `make_subplots` internally [plotly/express/_core.py:11-15]().
- **Static Export**: Figures returned by PX support `write_image` via Kaleido [doc/python/static-image-export.md:89-94]().
- **HTML Export**: Figures support `write_html` for interactive sharing [doc/python/interactive-html-export.md:42-51]().

Sources: [plotly/express/_core.py:11-15](), [doc/python/static-image-export.md:89-94](), [doc/python/interactive-html-export.md:42-51]()

---

# Page: Basic Chart Types

# Basic Chart Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/python/2D-Histogram.md](doc/python/2D-Histogram.md)
- [doc/python/2d-histogram-contour.md](doc/python/2d-histogram-contour.md)
- [doc/python/annotated-heatmap.md](doc/python/annotated-heatmap.md)
- [doc/python/bar-charts.md](doc/python/bar-charts.md)
- [doc/python/box-plots.md](doc/python/box-plots.md)
- [doc/python/error-bars.md](doc/python/error-bars.md)
- [doc/python/gantt.md](doc/python/gantt.md)
- [doc/python/heatmaps.md](doc/python/heatmaps.md)
- [doc/python/histograms.md](doc/python/histograms.md)
- [doc/python/indicator.md](doc/python/indicator.md)
- [doc/python/line-and-scatter.md](doc/python/line-and-scatter.md)
- [doc/python/line-charts.md](doc/python/line-charts.md)
- [doc/python/polar-chart.md](doc/python/polar-chart.md)
- [doc/python/violin.md](doc/python/violin.md)

</details>



This page documents the fundamental chart types available in `plotly.py` for visualizing data. It focuses on the most common implementations using the high-level `plotly.express` (PX) API, while also referencing the underlying `plotly.graph_objects` (GO) classes.

## Overview of Basic Chart Types

The `plotly.express` module provides a consistent interface for creating complete figures with minimal code. Each function is designed to handle tidy data (long-form) or wide-form data and returns a `plotly.graph_objects.Figure` object.

| Chart Type | Primary Use Case | Plotly Express Function | Graph Objects Class |
| :--- | :--- | :--- | :--- |
| **Scatter Plot** | Relationship between two variables | `px.scatter()` | `go.Scatter(mode='markers')` |
| **Line Chart** | Trends over time or ordered categories | `px.line()` | `go.Scatter(mode='lines')` |
| **Bar Chart** | Categorical comparisons (raw data) | `px.bar()` | `go.Bar()` |
| **Histogram** | Distribution of a single variable | `px.histogram()` | `go.Histogram()` |
| **Box Plot** | Statistical distribution (quartiles) | `px.box()` | `go.Box()` |
| **Violin Plot** | Distribution with KDE | `px.violin()` | `go.Violin()` |
| **Heatmap** | 2D Matrix or image data | `px.imshow()` | `go.Heatmap()` |

Sources: [doc/python/line-and-scatter.md:37-42](), [doc/python/line-charts.md:37-41](), [doc/python/bar-charts.md:36-41](), [doc/python/histograms.md:48-51](), [doc/python/box-plots.md:45-50](), [doc/python/violin.md:47-50](), [doc/python/heatmaps.md:45-48]()

## Data Flow: From Dataframe to Trace

The following diagram illustrates how `plotly.express` functions map input data structures to specific `graph_objects` traces within a Figure.

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["'I want a Scatter Plot'"]
        UserBar["'I want a Bar Chart'"]
    end

    subgraph "Code Entity Space (Plotly Express)"
        PX_S["px.scatter()"]
        PX_B["px.bar()"]
        PX_H["px.histogram()"]
    end

    subgraph "Code Entity Space (Graph Objects)"
        GO_S["go.Scatter(mode='markers')"]
        GO_B["go.Bar()"]
        GO_H["go.Histogram()"]
        FIG["go.Figure"]
    end

    User --> PX_S
    UserBar --> PX_B
    
    PX_S -- "generates" --> GO_S
    PX_B -- "generates" --> GO_B
    PX_H -- "generates" --> GO_H
    
    GO_S -- "appended to" --> FIG
    GO_B -- "appended to" --> FIG
    GO_H -- "appended to" --> FIG
```

Sources: [doc/python/line-and-scatter.md:41-43](), [doc/python/bar-charts.md:40-41](), [doc/python/histograms.md:40-41]()

## Scatter and Line Plots

Scatter and line plots are both implemented using the `go.Scatter` trace type in the underlying engine. `px.scatter` defaults to `mode='markers'`, while `px.line` defaults to `mode='lines'`.

### Scatter Plots
With `px.scatter`, each data point is represented as a marker. You can map variables to `color`, `size` (creating bubble charts), and `symbol`.
- **Marginal Plots**: Support for `marginal_x` and `marginal_y` (e.g., "histogram", "rug", "box").
- **Trendlines**: Built-in support for OLS or Lowess trendlines.

Sources: [doc/python/line-and-scatter.md:41-87](), [doc/python/line-and-scatter.md:168-193]()

### Line Charts
Line charts in Plotly are "connected scatterplots". Points are connected in the order they appear in the data; they are **not automatically reordered** by the x-axis value.
- **Data Order**: Use `df.sort_values()` before plotting to avoid "backwards" lines.
- **Markers**: Set `markers=True` to show vertices.

Sources: [doc/python/line-charts.md:39-41](), [doc/python/line-charts.md:78-98](), [doc/python/line-charts.md:114-117]()

## Bar Charts and Histograms

While visually similar, these functions serve different purposes regarding data aggregation.

| Feature | `px.bar` | `px.histogram` |
| :--- | :--- | :--- |
| **Data Representation** | One mark per row of input | Aggregated bins (count, sum, avg) |
| **Default Mode** | Raw values | Count of observations |
| **Aggregation** | None (unless pre-aggregated) | `histfunc` (sum, avg, min, max, count) |

### Bar Chart Configurations
- **Barmode**: Controls how multiple series are displayed: `stack` (default), `group` (clustered), or `relative`.
- **Orientation**: Can be set to horizontal using `orientation='h'`.
- **Text**: `text_auto=True` displays values directly on bars.

Sources: [doc/python/bar-charts.md:40-43](), [doc/python/bar-charts.md:131-152](), [doc/python/bar-charts.md:168-185]()

### Histogram Normalization
Histograms support several `histnorm` modes:
- `percent` or `probability`: Fraction of total samples.
- `density`: Area sum equals total sample count.
- `probability density`: Area sum equals 1.

Sources: [doc/python/histograms.md:137-140]()

## Statistical Charts: Box and Violin

These charts are used to visualize the distribution of numerical data across categories.

```mermaid
flowchart LR
    subgraph "Statistical Trace Logic"
        direction TB
        Data["Input Data"] --> Calc["Quartile Calculation"]
        Calc --> Box["px.box()"]
        Calc --> Violin["px.violin()"]
        
        Box --> B_Attr["points='all' | 'outliers'"]
        Violin --> V_Attr["box=True (Inner Box)"]
        Violin --> KDE["Kernel Density Estimation"]
    end
```

### Box Plots
`px.box` represents the distribution through quartiles.
- **Quartile Methods**: Supports `linear` (default), `exclusive`, and `inclusive` algorithms via `fig.update_traces(quartilemethod=...)`.
- **Notches**: `notched=True` helps visualize the confidence interval of the median.

Sources: [doc/python/box-plots.md:40-43](), [doc/python/box-plots.md:95-113](), [doc/python/box-plots.md:148-154]()

### Violin Plots
Violin plots combine a box plot with a rotated KDE plot.
- **Inner Box**: `box=True` adds a standard box plot inside the violin.
- **Split Violins**: Using `go.Violin` directly, you can create "split" violins where each half represents a different category (e.g., Male vs Female) using the `side` attribute.

Sources: [doc/python/violin.md:42-44](), [doc/python/violin.md:65-70](), [doc/python/violin.md:176-191]()

## Heatmaps and 2D Histograms

Plotly provides several ways to visualize 2D density or matrix data.

### Matrix Heatmaps (`px.imshow`)
Used for visualizing 2D arrays, DataFrames, or images.
- **Text Auto**: `text_auto=True` places values in cells.
- **Aspect**: `aspect='auto'` allows non-square tiles to fill the plotting area.

Sources: [doc/python/heatmaps.md:41-54](), [doc/python/heatmaps.md:80-81](), [doc/python/heatmaps.md:113-115]()

### Density Heatmaps and Contours
- **`px.density_heatmap`**: 2D generalization of a histogram. It groups points into bins and applies an aggregation.
- **`px.density_contour`**: Similar to density heatmaps but represents the density using contour lines.

Sources: [doc/python/2D-Histogram.md:39-45](), [doc/python/2d-histogram-contour.md:37-43]()

## Summary Table of Key Parameters

| Parameter | PX Function(s) | Effect |
| :--- | :--- | :--- |
| `color` | All | Maps a column to discrete or continuous colors |
| `facet_col` / `facet_row` | All | Creates subplots (Small Multiples) based on a column |
| `hover_data` | All | Adds additional columns to the hover tooltip |
| `animation_frame` | All | Creates an animated slider based on a column |
| `text_auto` | `bar`, `imshow`, `histogram` | Automatically labels marks with their values |

Sources: [doc/python/line-and-scatter.md:60-66](), [doc/python/line-and-scatter.md:177-186](), [doc/python/bar-charts.md:107-119](), [doc/python/heatmaps.md:80-81]()

---

# Page: Statistical and Distribution Charts

# Statistical and Distribution Charts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/python/2D-Histogram.md](doc/python/2D-Histogram.md)
- [doc/python/2d-histogram-contour.md](doc/python/2d-histogram-contour.md)
- [doc/python/annotated-heatmap.md](doc/python/annotated-heatmap.md)
- [doc/python/bar-charts.md](doc/python/bar-charts.md)
- [doc/python/box-plots.md](doc/python/box-plots.md)
- [doc/python/distplot.md](doc/python/distplot.md)
- [doc/python/error-bars.md](doc/python/error-bars.md)
- [doc/python/filled-area-plots.md](doc/python/filled-area-plots.md)
- [doc/python/heatmaps.md](doc/python/heatmaps.md)
- [doc/python/histograms.md](doc/python/histograms.md)
- [doc/python/indicator.md](doc/python/indicator.md)
- [doc/python/line-and-scatter.md](doc/python/line-and-scatter.md)
- [doc/python/line-charts.md](doc/python/line-charts.md)
- [doc/python/ml-knn.md](doc/python/ml-knn.md)
- [doc/python/ml-pca.md](doc/python/ml-pca.md)
- [doc/python/ml-regression.md](doc/python/ml-regression.md)
- [doc/python/ml-roc-pr.md](doc/python/ml-roc-pr.md)
- [doc/python/polar-chart.md](doc/python/polar-chart.md)
- [doc/python/tick-formatting.md](doc/python/tick-formatting.md)
- [doc/python/violin.md](doc/python/violin.md)

</details>



## Purpose and Scope

This page documents the statistical and distribution visualization functions available in the `plotly.express` and `plotly.graph_objects` modules. These functions enable visualization of data distributions, statistical summaries, and uncertainty through specialized chart types including box plots, violin plots, histograms, density plots, ECDF plots, and error bars.

For basic chart types like scatter and line plots, see [Basic Chart Types](#3.1). For 3D scientific visualizations, see [3D and Scientific Charts](#3.4).

## Statistical Chart Functions Overview

### Statistical Chart Type Hierarchy

```mermaid
graph TB
    PX["plotly.express (High-level)"]
    GO["plotly.graph_objects (Low-level)"]
    
    subgraph Distribution["Distribution Charts"]
        Box["px.box() / go.Box<br/>Box plots with quartiles"]
        Violin["px.violin() / go.Violin<br/>Kernel density estimates"]
        Histogram["px.histogram() / go.Histogram<br/>Frequency distributions"]
    end
    
    subgraph Cumulative["Cumulative Distribution"]
        ECDF["px.ecdf()<br/>Empirical CDF"]
    end
    
    subgraph Density2D["2D Density"]
        DensityHeatmap["px.density_heatmap() / go.Histogram2d<br/>Binned 2D histogram"]
        DensityContour["px.density_contour() / go.Histogram2dContour<br/>2D density contours"]
    end
    
    subgraph ErrorViz["Error Visualization"]
        ErrorBars["error_x / error_y<br/>Statistical uncertainty"]
    end
    
    PX --> Distribution
    PX --> Cumulative
    PX --> Density2D
    PX --> ErrorViz
    
    GO --> Distribution
    GO --> Density2D
```

Sources: [doc/python/box-plots.md:45-158](), [doc/python/histograms.md:48-230](), [doc/python/violin.md:40-96](), [doc/python/2D-Histogram.md:43-113]()

### Function Parameters and Data Flow

```mermaid
graph LR
    subgraph InputData["Input Data Space"]
        DF["pandas.DataFrame"]
        NP["numpy.ndarray"]
        List["Python List"]
    end
    
    subgraph CodeEntities["Code Entity Space"]
        PXFunc["px.histogram / px.box / px.violin"]
        GOTrace["go.Histogram / go.Box / go.Violin"]
        StatCalc["Internal JS Engine<br/>(Aggregation/Binning)"]
    end
    
    subgraph FigureOutput["Output Figure"]
        Fig["plotly.graph_objects.Figure"]
    end
    
    InputData --> PXFunc
    PXFunc --> GOTrace
    GOTrace --> StatCalc
    StatCalc --> Fig
```

Sources: [doc/python/histograms.md:120-135](), [doc/python/box-plots.md:156-175](), [doc/python/2D-Histogram.md:111-132]()

## Histograms

### 1D Histograms
The `px.histogram()` function creates aggregated bar charts. Unlike `px.bar`, which represents each row as a mark, `px.histogram` bins data and applies aggregation functions.

**Key Features:**
- **Aggregation:** Controlled by `histfunc` (`count`, `sum`, `avg`, `min`, `max`). [doc/python/histograms.md:172-181]()
- **Normalization:** Controlled by `histnorm` (`percent`, `probability`, `density`, `probability density`). [doc/python/histograms.md:137-146]()
- **Automatic Binning:** Works on linear, categorical, and date axes. [doc/python/histograms.md:79-101]()

### 2D Histograms (Density Heatmaps)
The `px.density_heatmap()` function (and `go.Histogram2d`) groups points into 2D bins to visualize joint distributions, often used to manage over-plotting. [doc/python/2D-Histogram.md:39-41]()

| Feature | px.density_heatmap | go.Histogram2d |
| :--- | :--- | :--- |
| **Data Input** | Tidy DataFrames | Coordinate arrays (x, y) |
| **Marginals** | Supported (rug, box, violin) | Manual via subplots |
| **Aggregation** | `histfunc` parameter | `histfunc` parameter |

Sources: [doc/python/2D-Histogram.md:43-73](), [doc/python/2D-Histogram.md:111-132]()

## Box Plots

Box plots represent the distribution of a variable through its quartiles.

### Quartile Computation
Plotly supports three algorithms for computing quartiles via the `quartilemethod` attribute:
- **linear (default):** Linear interpolation. [doc/python/box-plots.md:95-97]()
- **exclusive:** Median is excluded from halves if the sample size is odd. [doc/python/box-plots.md:101-102]()
- **inclusive:** Median is included in both halves if the sample size is odd. [doc/python/box-plots.md:103-104]()

### Visual Configurations
- **Points:** Display underlying data using `points='all'`, `'outliers'`, or `False`. [doc/python/box-plots.md:84-93]()
- **Notches:** Set `notched=True` to show a confidence interval around the median. [doc/python/box-plots.md:142-153]()
- **Mean:** Display the mean line using `boxmean=True` or `boxmean='sd'` for standard deviation. [doc/python/box-plots.md:262-282]()

Sources: [doc/python/box-plots.md:45-153]()

## Violin Plots

Violin plots combine a box plot with a rotated kernel density estimation (KDE).

### Advanced Configurations in `go.Violin`
- **Split Violins:** Use the `side` parameter (`positive` or `negative`) to compare two groups within a single violin. [doc/python/violin.md:165-191]()
- **Inner Visuals:** Control internal components via `box_visible`, `meanline_visible`, and `points`. [doc/python/violin.md:107-112]()
- **Scaling:** Use `scalegroup` to ensure violins across different traces are scaled relative to each other. [doc/python/violin.md:151-162]()

Sources: [doc/python/violin.md:40-191]()

## ECDF Plots

Empirical Cumulative Distribution Function (ECDF) plots show the proportion or count of observations less than or equal to a value.

- **Modes:** `ecdfmode` can be `standard`, `complementary` (1-ECDF), or `reversed`.
- **Normalization:** `ecdfnorm` supports `probability` (default) or `percent`.
- **Marginals:** Supports marginal distributions (rug, histogram, etc.) similar to scatter plots.

Sources: [doc/python/histograms.md:43-43](), [doc/python/violin.md:44-44]()

## Error Bars

Error bars can be added to scatter, bar, and line charts to indicate uncertainty.

### Implementation in Plotly Express
Error bars are specified using `error_x` and `error_y` parameters which accept column names from the input DataFrame. [doc/python/line-and-scatter.md:153-164]()

```python
import plotly.express as px
df = px.data.iris()
df["error"] = df["sepal_width"]/100
fig = px.scatter(df, x="sepal_width", y="sepal_length", error_x="error", error_y="error")
```

### Advanced Error Bars in Graph Objects
- **Asymmetric Errors:** Use `array` and `arrayminus` within the `error_y` dictionary.
- **Styling:** Customize `thickness`, `width`, and `color` of the error bars.

Sources: [doc/python/line-and-scatter.md:153-164](), [doc/python/error-bars.md:1-50]()

## Marginal Distribution Plots

High-level functions like `px.scatter` and `px.density_heatmap` support "marginal" plots on the top (`marginal_x`) and right (`marginal_y`) of the main chart.

**Supported Types:**
- `histogram`
- `rug`
- `box`
- `violin`

Example:
```python
fig = px.scatter(df, x="total_bill", y="tip", marginal_x="histogram", marginal_y="rug")
```

Sources: [doc/python/line-and-scatter.md:166-175](), [doc/python/2D-Histogram.md:65-73]()

## Summary Table of Aggregation Functions

| Function | Default Aggregation | Typical Input |
| :--- | :--- | :--- |
| `px.bar` | None (1 row = 1 mark) | Tidy DataFrame |
| `px.histogram` | `count` (or `sum` if `y` provided) | 1D Array / Column |
| `px.density_heatmap` | `count` (or `sum` if `z` provided) | 2D Coordinates |
| `px.box` | Quartiles | 1D Array / Column |

Sources: [doc/python/bar-charts.md:40-40](), [doc/python/histograms.md:172-181](), [doc/python/2D-Histogram.md:39-41]()

---

# Page: Maps and Geospatial Visualization

# Maps and Geospatial Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/python/bubble-maps.md](doc/python/bubble-maps.md)
- [doc/python/choropleth-maps.md](doc/python/choropleth-maps.md)
- [doc/python/lines-on-maps.md](doc/python/lines-on-maps.md)
- [doc/python/location-mode.md](doc/python/location-mode.md)
- [doc/python/map-configuration.md](doc/python/map-configuration.md)
- [doc/python/scatter-plots-on-maps.md](doc/python/scatter-plots-on-maps.md)
- [plotly/figure_factory/_county_choropleth.py](plotly/figure_factory/_county_choropleth.py)

</details>



This page documents the geospatial visualization capabilities in Plotly.py, focusing on how to create various types of maps and geospatial visualizations. The library provides multiple approaches for visualizing geographical data, from simple scatter plots on maps to complex choropleth maps with custom geometries.

## Overview of Geospatial Visualization in Plotly

Plotly.py supports two main types of maps:

1.  **Outline-based maps** (Geo maps): Created using `px.scatter_geo`, `px.line_geo`, `px.choropleth`, or the corresponding graph objects `go.Scattergeo` and `go.Choropleth`. These maps use the `layout.geo` object for configuration and are rendered using vector data [doc/python/map-configuration.md:44-46]().
2.  **Tile-based maps**: Created using `px.scatter_map`, `px.choropleth_map`, or Mapbox-prefixed functions. These use the `layout.map` (or `layout.mapbox`) object [doc/python/map-configuration.md:40-42]().

This page focuses on **outline-based maps**.

### Bridge: Natural Language to Code Entity Space (Map Architecture)

The following diagram maps high-level map concepts to the specific Python classes and layout properties used in the codebase.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        Directional["Flows & Connections"]
        Regional["Regional Shading"]
        Points["Point Locations"]
        BaseMap["Map Styling"]
    end

    subgraph "Code Entity Space (plotly.py)"
        ScatterGeo["go.Scattergeo (mode='lines')"]
        Choropleth["go.Choropleth"]
        ScatterPoint["go.Scattergeo (mode='markers')"]
        GeoLayout["go.layout.Geo"]
    end

    Directional -- "implemented by" --> ScatterGeo
    Regional -- "implemented by" --> Choropleth
    Points -- "implemented by" --> ScatterPoint
    BaseMap -- "configured via" --> GeoLayout

    ScatterGeo -.-> GeoLayout
    Choropleth -.-> GeoLayout
```
Sources: [doc/python/map-configuration.md:44-48](), [doc/python/lines-on-maps.md:36-40](), [doc/python/choropleth-maps.md:38-42]()

## Map Types and Implementation

### Scatter and Bubble Maps
Geographical scatter plots highlight specific points. When the `size` parameter is used in `px.scatter_geo`, it creates a "Bubble Map" [doc/python/bubble-maps.md:42-43]().

*   **Implementation**: Uses `go.Scattergeo`.
*   **Key Properties**: `lat`, `lon`, and `marker.size` [doc/python/scatter-plots-on-maps.md:101-107]().
*   **Scaling**: For bubble maps, `sizeref` is used to scale markers relative to data values. Recommended formula: `sizeref = 2. * max(array) / (desired_max_size ** 2)` [doc/python/bubble-maps.md:71-73]().

### Line Maps
Used for flight paths or Great Circles.
*   **Performance Tip**: For >1000 lines, performance is improved by putting multiple paths into one trace using `None` as a coordinate separator to create breaks [doc/python/lines-on-maps.md:155-158]().
*   **Code Example Logic**:
    ```python
    # Combining coordinates with None to optimize rendering
    lons = [start_lon, end_lon, None, next_start_lon, next_end_lon, None]
    ```
    [doc/python/lines-on-maps.md:191-198]()

### Choropleth Maps
Choropleth maps color polygons based on data values. They require:
1.  **Geometry**: GeoJSON file or built-in geometries (US states/World countries) [doc/python/choropleth-maps.md:48-50]().
2.  **Indexing**: Locations are matched to geometries via `feature.id` or a specific property defined by `featureidkey` [doc/python/choropleth-maps.md:113-114]().

## Map Configuration and Projections

The `layout.geo` object controls the base map.

### Physical and Cultural Features
Plotly includes built-in base map layers. In version 6.3+, these layers use **UN data** for country borders and coastlines, and **Natural Earth** for sub-country units [doc/python/map-configuration.md:56-60]().

| Feature | Property | Description |
| :--- | :--- | :--- |
| **Resolution** | `resolution` | Scale of map (110, 50, or 20 for 1:110m, etc.) [doc/python/map-configuration.md:79]() |
| **Land** | `showland`, `landcolor` | Fills land masses [doc/python/map-configuration.md:81]() |
| **Borders** | `showcountries`, `countrycolor` | Administrative boundaries [doc/python/map-configuration.md:127-128]() |
| **Scope** | `scope` | Predefined views: 'usa', 'europe', 'asia', 'africa', etc. [doc/python/map-configuration.md:177-180]() |

### Projections
Projections flatten the sphere into 2D. Common types include:
*   `'orthographic'`: Globe view [doc/python/map-configuration.md:141]().
*   `'natural earth'`: Balanced global view [doc/python/map-configuration.md:150]().
*   `'albers usa'`: Optimized for US maps [doc/python/scatter-plots-on-maps.md:158]().

## Data Flow: GeoJSON to Trace

This diagram shows how `plotly.express` and `graph_objects` ingest geographic data and map it to the visual output.

```mermaid
flowchart LR
    subgraph "Data Sources"
        DF["Pandas DataFrame"]
        GJSON["GeoJSON / URL"]
    end

    subgraph "Mapping Logic"
        LOC["locations (ID/Code)"]
        VAL["z / color (Values)"]
        KEY["featureidkey (Property path)"]
    end

    subgraph "Visual Trace"
        TRACE["go.Choropleth / go.Scattergeo"]
    end

    DF -- "provides IDs" --> LOC
    DF -- "provides magnitude" --> VAL
    GJSON -- "provides geometry" --> TRACE
    LOC -- "matches" --> GJSON
    KEY -- "drills into" --> GJSON
    VAL -- "sets color of" --> TRACE
```
Sources: [doc/python/choropleth-maps.md:53-55](), [doc/python/choropleth-maps.md:113-116](), [doc/python/location-mode.md:39-53]()

## Location Modes
For outline-based maps, the `locationmode` parameter determines how `locations` strings are interpreted [doc/python/location-mode.md:49]():
*   `'ISO-3'`: Three-letter country codes (e.g., 'USA', 'CAN') [doc/python/location-mode.md:51]().
*   `'USA-states'`: Two-letter US state abbreviations (e.g., 'NY', 'TX') [doc/python/location-mode.md:52]().
*   `'country names'`: Full names (e.g., 'United States') [doc/python/location-mode.md:53]().

## Legacy: Figure Factory Choropleths
The `plotly.figure_factory` module contains a specialized `create_choropleth` function for US counties. It relies on the `plotly-geo` package and `geopandas` [plotly/figure_factory/_county_choropleth.py:18-21]().

*   **Data Source**: It reads shapefiles from the `_plotly_geo` package data directory [plotly/figure_factory/_county_choropleth.py:26-33]().
*   **FIPS Handling**: It constructs FIPS codes by concatenating State and County codes [plotly/figure_factory/_county_choropleth.py:36-37]().
*   **State Mapping**: Uses internal dictionaries `st_to_state_name_dict` and `state_to_st_dict` to resolve state identities [plotly/figure_factory/_county_choropleth.py:148-202]().

Sources: [plotly/figure_factory/_county_choropleth.py:24-145](), [doc/python/choropleth-maps.md:353-386]()

---

# Page: 3D and Scientific Charts

# 3D and Scientific Charts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/python/3d-bubble-charts.md](doc/python/3d-bubble-charts.md)
- [doc/python/3d-mesh.md](doc/python/3d-mesh.md)
- [doc/python/3d-scatter-plots.md](doc/python/3d-scatter-plots.md)
- [doc/python/3d-volume.md](doc/python/3d-volume.md)
- [doc/python/axes.md](doc/python/axes.md)
- [doc/python/bubble-charts.md](doc/python/bubble-charts.md)
- [doc/python/carpet-contour.md](doc/python/carpet-contour.md)
- [doc/python/categorical-axes.md](doc/python/categorical-axes.md)
- [doc/python/cone-plot.md](doc/python/cone-plot.md)
- [doc/python/contour-plots.md](doc/python/contour-plots.md)
- [doc/python/creating-and-updating-figures.md](doc/python/creating-and-updating-figures.md)
- [doc/python/dot-plots.md](doc/python/dot-plots.md)
- [doc/python/ecdf-plots.md](doc/python/ecdf-plots.md)
- [doc/python/funnel-charts.md](doc/python/funnel-charts.md)
- [doc/python/graph-objects.md](doc/python/graph-objects.md)
- [doc/python/hover-text-and-formatting.md](doc/python/hover-text-and-formatting.md)
- [doc/python/icicle-charts.md](doc/python/icicle-charts.md)
- [doc/python/imshow.md](doc/python/imshow.md)
- [doc/python/log-plot.md](doc/python/log-plot.md)
- [doc/python/mixed-subplots.md](doc/python/mixed-subplots.md)
- [doc/python/network-graphs.md](doc/python/network-graphs.md)
- [doc/python/ohlc-charts.md](doc/python/ohlc-charts.md)
- [doc/python/parallel-coordinates-plot.md](doc/python/parallel-coordinates-plot.md)
- [doc/python/pie-charts.md](doc/python/pie-charts.md)
- [doc/python/range-slider.md](doc/python/range-slider.md)
- [doc/python/renderers.md](doc/python/renderers.md)
- [doc/python/splom.md](doc/python/splom.md)
- [doc/python/streamtube-plot.md](doc/python/streamtube-plot.md)
- [doc/python/sunburst-charts.md](doc/python/sunburst-charts.md)
- [doc/python/templates.md](doc/python/templates.md)
- [doc/python/ternary-plots.md](doc/python/ternary-plots.md)
- [doc/python/time-series.md](doc/python/time-series.md)
- [doc/python/treemaps.md](doc/python/treemaps.md)
- [doc/python/troubleshooting.md](doc/python/troubleshooting.md)
- [doc/unconverted/python/cars-exploration.md](doc/unconverted/python/cars-exploration.md)

</details>



## Purpose and Scope

This page documents 3D visualizations and specialized scientific chart types in `plotly.py`. It covers 3D scatter, surface, and mesh plots, volumetric visualizations (volume and isosurface), vector field plots (cone and streamtube), network graphs, and Sankey diagrams.

For 2D cartesian charts, see [Basic Chart Types](3.1) and [Statistical and Distribution Charts](3.2). For geospatial visualizations, see [Maps and Geospatial Visualization](3.3). For configuration of 3D axes and scenes, see [Axes and Coordinate Systems](4.3).

---

## Overview of 3D and Scientific Trace Types

Plotly.py provides both high-level Plotly Express functions and low-level graph objects for creating 3D and scientific visualizations. The available trace types fall into several categories:

| Category | Trace Types | Use Cases |
|----------|-------------|-----------|
| **3D Cartesian** | `Scatter3d`, `Surface`, `Mesh3d` | Point clouds, mathematical surfaces, 3D meshes |
| **Vector Fields** | `Cone`, `Streamtube` | Direction and flow visualization, fluid dynamics |
| **Volumetric** | `Volume`, `Isosurface` | Medical imaging, scientific simulations, 3D scalar fields |
| **Flow Diagrams** | `Sankey` | Process flows, energy flows, network flows |
| **Network/Graph** | `Scatter` with lines | Node-link diagrams, relationship visualization |
| **Scientific 2D** | `Heatmap`, `Contour`, `Imshow` | Matrix visualization, topographic maps, image data |

Sources: `[doc/python/imshow.md:1-180]()`, `[doc/python/network-graphs.md:1-200]()`, `[doc/python/axes.md:40-45]()`

---

## 3D Chart Architecture

```mermaid
graph TB
    subgraph "Plotly Express 3D Functions"
        px_scatter3d["px.scatter_3d()"]
        px_line3d["px.line_3d()"]
    end
    
    subgraph "Graph Objects 3D Traces"
        go_scatter3d["go.Scatter3d"]
        go_surface["go.Surface"]
        go_mesh3d["go.Mesh3d"]
        go_cone["go.Cone"]
        go_streamtube["go.Streamtube"]
        go_volume["go.Volume"]
        go_isosurface["go.Isosurface"]
    end
    
    subgraph "3D Scene Configuration"
        layout_scene["go.layout.Scene"]
        scene_xaxis["scene.xaxis"]
        scene_yaxis["scene.yaxis"]
        scene_zaxis["scene.zaxis"]
        scene_camera["scene.camera"]
    end
    
    subgraph "Core Entity Space"
        base_fig["plotly.graph_objects.Figure"]
        prop_val["Property Validation"]
    end
    
    px_scatter3d --> go_scatter3d
    px_line3d --> go_scatter3d
    
    go_scatter3d --> layout_scene
    go_surface --> layout_scene
    go_mesh3d --> layout_scene
    
    layout_scene --> base_fig
    go_scatter3d --> base_fig
    
    base_fig -.validates.-> prop_val
```

**3D Chart Architecture**: This diagram shows how 3D charts are created through Plotly Express or graph objects, and how they reference `go.layout.Scene` for 3D axis configuration.

Sources: `[doc/python/axes.md:40-45]()`, `[doc/python/creating-and-updating-figures.md:62-90]()`

---

## 3D Scatter Plots

### Creating 3D Scatter Plots

3D scatter plots display points in three-dimensional space using the `Scatter3d` trace type. With Plotly Express, use `px.scatter_3d()` to quickly create 3D scatter plots from DataFrame columns:

```python
import plotly.express as px
df = px.data.iris()
fig = px.scatter_3d(df, x='sepal_length', y='sepal_width', z='petal_width',
                    color='species')
```

With graph objects, create a `go.Scatter3d` trace directly:

```python
import plotly.graph_objects as go
fig = go.Figure(data=[go.Scatter3d(
    x=[1, 2, 3], y=[2, 3, 4], z=[3, 4, 5],
    mode='markers',
    marker=dict(size=5, color='red')
)])
```

### 3D Scatter Properties

| Property | Description | Example Values |
|----------|-------------|----------------|
| `mode` | Display mode for data | `'markers'`, `'lines'`, `'markers+lines'`, `'text'` |
| `marker.size` | Size of markers | Scalar or array |
| `marker.color` | Color of markers | Color string or array for continuous coloring |
| `marker.symbol` | Marker symbol shape | `'circle'`, `'diamond'`, `'square'`, etc. |
| `line.width` | Line width for connections | Numeric value |

Sources: `[doc/python/axes.md:40-45]()`, `[doc/python/3d-scatter-plots.md:1-50]()`

---

## 3D Surface Plots

### Surface Plot Basics

Surface plots display 2D arrays as continuous surfaces in 3D space using the `go.Surface` trace type. The `z` parameter accepts a 2D array representing the height at each (x, y) coordinate.

### Surface Colorscales

Surface plots support continuous colorscales mapped to the `z` values. The `colorscale` attribute accepts built-in colorscale names or custom colorscale definitions.

Sources: `[doc/python/axes.md:40-45]()`, `[doc/python/imshow.md:77-110]()`

---

## Image and Matrix Visualization

### Scientific Image Display with `imshow`

The `px.imshow` function is the primary tool for displaying multichannel (RGB) or single-channel (grayscale) image data. It supports `numpy` arrays and `xarray` objects.

```python
import plotly.express as px
import numpy as np
img = np.random.rand(100, 100)
fig = px.imshow(img, color_continuous_scale='gray')
fig.show()
```

### Multichannel vs Single-channel
- **Multichannel**: Handled via `go.Image` internally. Accepts `z` as an array of RGB/RGBA values `[doc/python/imshow.md:168-180]()`.
- **Single-channel**: Handled via `go.Heatmap`. Uses a `colorscale` to map scalar data to colors `[doc/python/imshow.md:77-87]()`.

### XArray Integration
`px.imshow` automatically detects `xarray` coordinates and labels to populate axis titles and hover information `[doc/python/imshow.md:142-154]()`.

Sources: `[doc/python/imshow.md:43-167]()`

---

## Network Graphs

### Network Graph Structure

Network graphs (node-link diagrams) are created using `go.Scatter` traces with `mode='lines'` for edges and `mode='markers'` for nodes.

```mermaid
graph LR
    subgraph "Network Components"
        edge_trace["go.Scatter mode='lines'"]
        node_trace["go.Scatter mode='markers'"]
    end
    
    subgraph "Data Entities"
        edge_coords["x, y arrays with None separators"]
        node_coords["x, y coordinate arrays"]
    end
    
    edge_trace --> edge_coords
    node_trace --> node_coords
```

**Network Data Mapping**: Network graphs use `None` values in coordinate arrays to break line segments between edges, allowing a single trace to represent multiple disconnected links `[doc/python/network-graphs.md:1-200]()`.

Sources: `[doc/python/network-graphs.md:1-200]()`

---

## Sankey Diagrams

### Sankey Diagram Basics

Sankey diagrams visualize flows between nodes using the `go.Sankey` trace type. The diagram is defined by `node` and `link` dictionaries.

### Creating Sankey Diagrams

```python
import plotly.graph_objects as go
fig = go.Figure(data=[go.Sankey(
    node = dict(label = ["A1", "A2", "B1", "B2"]),
    link = dict(
      source = [0, 1, 0, 2], # indices of labels
      target = [2, 3, 3, 3],
      value = [8, 4, 2, 8]
    )
)])
```

Sources: `[doc/python/sankey-diagram.md:1-220]()`

---

## 3D Scene Configuration

### The `go.layout.Scene` Object

All 3D traces reference a `layout.scene` object which configures the 3D viewing environment, including axes (`xaxis`, `yaxis`, `zaxis`) and the `camera` `[doc/python/axes.md:40-45]()`.

### 3D Axis Types
3D axes support the same types as 2D Cartesian axes:
- `linear`
- `log`: Range is set using exponents (e.g., `range=[0, 5]` for $10^0$ to $10^5$) `[doc/python/log-plot:132-147]()`.
- `date`
- `category`

Sources: `[doc/python/axes.md:36-66]()`, `[doc/python/log-plot.md:115-147]()`

---

## Trace Type Reference Table

| Trace Type | Primary Use | Module |
|------------|-------------|--------|
| `Scatter3d` | 3D point clouds | `graph_objects` |
| `Surface` | 2D array height maps | `graph_objects` |
| `Mesh3d` | Triangulated 3D shapes | `graph_objects` |
| `Sankey` | Flow diagrams | `graph_objects` |
| `Heatmap` | 2D scalar matrices | `graph_objects` |
| `Image` | RGB image data | `graph_objects` |

Sources: `[doc/python/imshow.md:168-180]()`, `[doc/python/axes.md:40-45]()`, `[doc/python/sankey-diagram.md:1-220]()`

---

# Page: Hierarchical and Financial Charts

# Hierarchical and Financial Charts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/python/3d-volume.md](doc/python/3d-volume.md)
- [doc/python/animations.md](doc/python/animations.md)
- [doc/python/candlestick-charts.md](doc/python/candlestick-charts.md)
- [doc/python/cone-plot.md](doc/python/cone-plot.md)
- [doc/python/figure-labels.md](doc/python/figure-labels.md)
- [doc/python/figure-structure.md](doc/python/figure-structure.md)
- [doc/python/funnel-charts.md](doc/python/funnel-charts.md)
- [doc/python/icicle-charts.md](doc/python/icicle-charts.md)
- [doc/python/interactive-html-export.md](doc/python/interactive-html-export.md)
- [doc/python/legend.md](doc/python/legend.md)
- [doc/python/mixed-subplots.md](doc/python/mixed-subplots.md)
- [doc/python/orca-management.md](doc/python/orca-management.md)
- [doc/python/parallel-coordinates-plot.md](doc/python/parallel-coordinates-plot.md)
- [doc/python/pie-charts.md](doc/python/pie-charts.md)
- [doc/python/plot-data-from-csv.md](doc/python/plot-data-from-csv.md)
- [doc/python/plotly-express.md](doc/python/plotly-express.md)
- [doc/python/sankey-diagram.md](doc/python/sankey-diagram.md)
- [doc/python/static-image-export.md](doc/python/static-image-export.md)
- [doc/python/static-image-generation-migration.md](doc/python/static-image-generation-migration.md)
- [doc/python/streamtube-plot.md](doc/python/streamtube-plot.md)
- [doc/python/styling-plotly-express.md](doc/python/styling-plotly-express.md)
- [doc/python/sunburst-charts.md](doc/python/sunburst-charts.md)
- [doc/python/treemaps.md](doc/python/treemaps.md)
- [plotly/figure_factory/_2d_density.py](plotly/figure_factory/_2d_density.py)
- [plotly/figure_factory/_annotated_heatmap.py](plotly/figure_factory/_annotated_heatmap.py)
- [plotly/figure_factory/_candlestick.py](plotly/figure_factory/_candlestick.py)
- [plotly/figure_factory/_dendrogram.py](plotly/figure_factory/_dendrogram.py)
- [plotly/figure_factory/_distplot.py](plotly/figure_factory/_distplot.py)
- [plotly/figure_factory/_gantt.py](plotly/figure_factory/_gantt.py)
- [plotly/figure_factory/_ohlc.py](plotly/figure_factory/_ohlc.py)
- [plotly/figure_factory/_quiver.py](plotly/figure_factory/_quiver.py)
- [plotly/figure_factory/_scatterplot.py](plotly/figure_factory/_scatterplot.py)
- [plotly/figure_factory/_streamline.py](plotly/figure_factory/_streamline.py)
- [plotly/figure_factory/_table.py](plotly/figure_factory/_table.py)
- [plotly/figure_factory/_trisurf.py](plotly/figure_factory/_trisurf.py)
- [plotly/figure_factory/_violin.py](plotly/figure_factory/_violin.py)

</details>



## Purpose and Scope

This page documents the implementation and usage of hierarchical charts (Sunburst, Treemap, Icicle), financial charts (Candlestick, OHLC, Waterfall), and Funnel charts in `plotly.py`. These chart types are specialized for representing parent-child relationships, time-series financial data, and process stages.

Hierarchical charts visualize trees of data spanning from a root to leaves. Financial charts focus on open-high-low-close (OHLC) data structures typically used in stock market analysis. Funnel charts represent stages in a process, often used in sales or marketing conversion tracking.

## Overview of Chart Types

The library provides both high-level functions in `plotly.express` (PX) and low-level classes in `plotly.graph_objects` (GO) for these types.

**Chart Type Architecture**

```mermaid
flowchart TD
    subgraph HierarchicalCharts["Hierarchical Charts"]
        Treemap["go.Treemap<br/>px.treemap"]
        Sunburst["go.Sunburst<br/>px.sunburst"]
        Icicle["go.Icicle<br/>px.icicle"]
    end
    
    subgraph FinancialCharts["Financial Charts"]
        Candlestick["go.Candlestick"]
        OHLC["go.Ohlc"]
        Waterfall["go.Waterfall<br/>px.bar with<br/>base parameter"]
    end
    
    subgraph FlowCharts["Flow Charts"]
        Funnel["go.Funnel<br/>go.Funnelarea<br/>px.funnel<br/>px.funnel_area"]
    end
    
    HierarchicalCharts --> CommonHierarchical["Common Features:<br/>- labels/parents or path<br/>- Interactive zoom<br/>- Pathbar navigation<br/>- Color mapping"]
    
    FinancialCharts --> CommonFinancial["Common Features:<br/>- Time series x-axis<br/>- OHLC data structure<br/>- Range slider support<br/>- Increasing/decreasing colors"]
    
    FlowCharts --> CommonFunnel["Common Features:<br/>- Stage progression<br/>- Value reduction<br/>- Conversion tracking"]
```

Sources: [doc/python/treemaps.md:36-37](), [doc/python/sunburst-charts.md:36-37](), [doc/python/icicle-charts.md:36-38](), [doc/python/plotly-express.md:54-67]()

## Data Structure for Hierarchical Charts

Hierarchical charts in `plotly.py` use a unified data format. The hierarchy is defined using one of two methods:

1.  **Labels and Parents**: Explicitly defining a `labels` (or `names` in PX) array and a corresponding `parents` array where each element points to its parent label. The root node has an empty string `""` as its parent [doc/python/sunburst-charts.md:143-147]().
2.  **Path**: Used primarily in `plotly.express`, where a list of columns in a rectangular DataFrame defines the hierarchy levels [doc/python/treemaps.md:57-58]().

```mermaid
flowchart LR
    subgraph "Data Input Methods"
        direction TB
        LabelsParents["Labels & Parents Method"]
        PathMethod["Path Method"]
    end
    
    subgraph "Labels & Parents Example"
        direction TB
        Labels["labels/names: ['Eve', 'Cain', 'Seth', ...]"]
        Parents["parents: ['', 'Eve', 'Eve', ...]"]
    end
    
    subgraph "Path Example"
        direction TB
        PathColumns["path: [px.Constant('all'), 'day', 'time', 'sex']"]
        Values["values: 'total_bill'"]
    end
    
    LabelsParents --> Labels
    LabelsParents --> Parents
    PathMethod --> PathColumns
    PathMethod --> Values
```

Sources: [doc/python/treemaps.md:36-43](), [doc/python/sunburst-charts.md:36-43](), [doc/python/icicle-charts.md:36-43]()

## Hierarchical Chart Types

### Treemap
Treemaps visualize hierarchy using nested rectangles. The size of each rectangle is proportional to its `value`. Users can click sectors to zoom in/out, and a "pathbar" appears in the upper-left for navigation [doc/python/treemaps.md:36-37]().

*   **Implementation**: `px.treemap` or `go.Treemap` [doc/python/treemaps.md:44-53]().
*   **Visual Styling**: Supports `cornerradius` for rounded corners (introduced in v5.12) [doc/python/treemaps.md:151-163]().

### Sunburst
Sunburst plots visualize data radially. The root is the center circle, and children are added as outer rings [doc/python/sunburst-charts.md:36-37]().

*   **Implementation**: `px.sunburst` or `go.Sunburst` [doc/python/sunburst-charts.md:139-162]().
*   **Key Attribute**: `branchvalues`. When set to `"total"`, the value of a parent must be the sum of its children's values [doc/python/sunburst-charts.md:196-198]().

### Icicle
Icicle charts represent the hierarchy as cascading rectangular sectors. They support four growth directions: up, down, left, or right via the `tiling.orientation` and `tiling.flip` attributes [doc/python/icicle-charts.md:36-43]().

*   **Implementation**: `px.icicle` or `go.Icicle` [doc/python/icicle-charts.md:156-177]().

## Financial Chart Types

Financial charts are optimized for time-series data and often include built-in range sliders for temporal navigation.

### Candlestick and OHLC
These charts visualize the open, high, low, and close prices of an asset.
*   **Candlestick**: Uses a "box" (body) to represent the open-close range and "whiskers" for the high-low range.
*   **OHLC**: Uses a vertical line for the high-low range and horizontal ticks for open (left) and close (right).

Both types automatically color traces based on whether the closing price is higher (`increasing`) or lower (`decreasing`) than the opening price [doc/python/legend.md:38-42]().

### Waterfall
Waterfall charts show the cumulative effect of sequentially introduced positive or negative values.
*   **Implementation**: `go.Waterfall`.
*   **Measure Attribute**: Uses a `measure` array containing values like `"relative"`, `"total"`, or `"intermediate"` to define how the bars are calculated relative to previous steps.

## Funnel Charts
Funnel charts are used to visualize stages in a process.
*   **`go.Funnel`**: A standard funnel where stages are represented as trapezoids [doc/python/plotly-express.md:56]().
*   **`go.Funnelarea`**: Similar to a pie chart but for funnel stages; every distinct color gets a separate legend item [doc/python/legend.md:38]().

## Implementation Architecture

**Trace Type Hierarchy and Entity Mapping**

```mermaid
classDiagram
    class BaseTraceType {
        +_props: dict
        +type: str
        +showlegend: bool
    }
    
    class HierarchicalTrace {
        +labels: list
        +parents: list
        +values: list
        +branchvalues: str
    }
    
    class FinancialTrace {
        +x: list
        +open: list
        +high: list
        +low: list
        +close: list
    }

    class Treemap {
        +pathbar: dict
        +root_color: str
    }

    class Candlestick {
        +increasing: dict
        +decreasing: dict
    }

    BaseTraceType <|-- HierarchicalTrace
    BaseTraceType <|-- FinancialTrace
    HierarchicalTrace <|-- Treemap
    HierarchicalTrace <|-- Sunburst
    HierarchicalTrace <|-- Icicle
    FinancialTrace <|-- Candlestick
    FinancialTrace <|-- Ohlc
```

**Data Flow from Plotly Express to Graph Objects**

```mermaid
flowchart TD
    subgraph PX_Namespace["plotly.express"]
        px_sunburst["px.sunburst(df, path=['a','b'], values='v')"]
        px_treemap["px.treemap(df, path=['a','b'], values='v')"]
    end

    subgraph Internal_Processing["Internal Logic"]
        build_hierarchy["Build hierarchy from path/columns"]
        infer_colors["Infer discrete/continuous colors"]
    end

    subgraph GO_Namespace["plotly.graph_objects"]
        go_Figure["go.Figure"]
        go_Sunburst["go.Sunburst(labels=..., parents=...)"]
        go_Treemap["go.Treemap(labels=..., parents=...)"]
    end

    px_sunburst --> build_hierarchy
    px_treemap --> build_hierarchy
    build_hierarchy --> infer_colors
    infer_colors --> go_Sunburst
    infer_colors --> go_Treemap
    go_Sunburst --> go_Figure
    go_Treemap --> go_Figure
```

Sources: [doc/python/figure-structure.md:71-75](), [doc/python/plotly-express.md:39-41](), [doc/python/graph-objects.md:36-46]()

## Key Features and Customization

### Color Mapping
*   **Continuous**: If a `color` argument is passed to a PX hierarchical function, the color of a parent node is the average of its children's colors, weighted by their values [doc/python/treemaps.md:70-71]().
*   **Discrete**: Uses `color_discrete_sequence` or `color_discrete_map` to assign specific colors to categories [doc/python/treemaps.md:110-122]().

### Legend and Interaction
*   **Legend Behavior**: For `pie` and `funnelarea` traces, every distinct color represented in the trace gets a separate legend item [doc/python/legend.md:38]().
*   **Hover Labels**: PX functions automatically populate hover labels based on DataFrame columns, controllable via `hover_name` and `hover_data` [doc/python/plotly-express.md:77]().

### Performance and Export
*   **Static Export**: Hierarchical and financial figures can be exported to PNG, JPEG, SVG, or PDF using `fig.write_image()`, which utilizes the **Kaleido** engine [doc/python/static-image-export.md:45-51]().
*   **Note on WebGL**: Figures containing WebGL traces (like `scatter3d` or `surface`) exported in vector formats will include encapsulated rasters for those parts [doc/python/static-image-export.md:137-138]().

Sources: [doc/python/treemaps.md:68-71](), [doc/python/legend.md:38-42](), [doc/python/static-image-export.md:79-81]()

---

# Page: Data Input and Processing

# Data Input and Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [.gitignore](.gitignore)
- [doc/python/county-choropleth.md](doc/python/county-choropleth.md)
- [doc/python/facet-plots.md](doc/python/facet-plots.md)
- [doc/python/figure-factories.md](doc/python/figure-factories.md)
- [doc/python/graphing-multiple-chart-types.md](doc/python/graphing-multiple-chart-types.md)
- [doc/python/marginal-plots.md](doc/python/marginal-plots.md)
- [doc/python/pandas-backend.md](doc/python/pandas-backend.md)
- [doc/python/px-arguments.md](doc/python/px-arguments.md)
- [doc/python/ternary-contour.md](doc/python/ternary-contour.md)
- [doc/python/trisurf.md](doc/python/trisurf.md)
- [doc/python/wide-form.md](doc/python/wide-form.md)
- [tests/test_optional/test_px/test_px_input.py](tests/test_optional/test_px/test_px_input.py)

</details>



## Purpose and Scope

This page documents how Plotly Express processes and accepts data inputs from various sources. It covers supported DataFrame libraries via the Narwhals abstraction layer, direct array/list inputs, special argument types (`px.Constant`, `px.Range`, `px.IdentityMap`), and the internal data processing pipeline.

For information about creating charts with Plotly Express functions, see [Basic Chart Types](#3.1). For DataFrame output and figure manipulation, see [Figure Manipulation Methods](#6.4).

## Overview

Plotly Express accepts data inputs in multiple formats to provide maximum flexibility. All inputs are processed through a unified pipeline that normalizes data into a consistent internal representation using the Narwhals library for DataFrame abstraction.

Title: Plotly Express Data Input Pipeline
```mermaid
graph TD
    subgraph "Input Sources"
        DF["DataFrame Libraries<br/>pandas, polars, pyarrow, vaex"]
        Arrays["Arrays & Lists<br/>NumPy, Python lists"]
        Series["Series & Index<br/>DataFrame columns, index"]
        Special["Special Types<br/>Constant, Range, IdentityMap"]
        Dict["Python Dictionaries"]
    end
    
    subgraph "Processing Layer"
        Narwhals["Narwhals Abstraction<br/>narwhals.stable.v1"]
        Interchange["DataFrame Interchange Protocol<br/>__dataframe__()"]
        BuildDF["build_dataframe()<br/>plotly.express._core"]
    end
    
    subgraph "Internal Representation"
        NarwhalsDF["Narwhals DataFrame"]
        Validation["Dimension & Type Validation"]
        ColumnMap["Column Name Mapping"]
    end
    
    subgraph "Output"
        TraceData["Trace Data Arrays"]
        Figure["go.Figure Object"]
    end
    
    DF --> Narwhals
    Arrays --> BuildDF
    Series --> BuildDF
    Special --> BuildDF
    Dict --> BuildDF
    
    Narwhals --> NarwhalsDF
    Interchange --> Narwhals
    
    BuildDF --> NarwhalsDF
    NarwhalsDF --> Validation
    Validation --> ColumnMap
    ColumnMap --> TraceData
    TraceData --> Figure
```

**Sources:** [plotly/express/_core.py](), [tests/test_optional/test_px/test_px_input.py:1-746](), [doc/python/px-arguments.md:36-37]()

## DataFrame Support

### Supported Libraries via Narwhals

Plotly Express uses [Narwhals](https://narwhals-dev.github.io/narwhals/) as a DataFrame-agnostic abstraction layer [doc/python/px-arguments.md:124-124](). This enables native support for multiple DataFrame libraries without requiring library-specific code.

| Library | Support Method | Note |
|---------|----------------|------|
| pandas | Native Narwhals support | Default return type for `px.data` [doc/python/px-arguments.md:55-55]() |
| polars | Native Narwhals support | Supported via `return_type='polars'` [doc/python/px-arguments.md:58-60]() |
| pyarrow | Native Narwhals support | Requires PyArrow installed [doc/python/px-arguments.md:134-134]() |
| vaex | Narwhals support | Tested in optional suites [tests/test_optional/test_px/test_px_input.py:17-20]() |
| cuDF | Narwhals support | Supported through Narwhals [doc/python/px-arguments.md:124-125]() |
| modin | Narwhals support | Supported through Narwhals [doc/python/px-arguments.md:124-125]() |
| Spark | Internal conversion | Converted to pandas internally [doc/python/px-arguments.md:128-128]() |

Title: Narwhals Abstraction Flow
```mermaid
graph TB
    subgraph "DataFrame Input Flow"
        Input["User DataFrame<br/>any supported library"]
        CheckNarwhals["Check Narwhals<br/>native support"]
        CheckInterchange["Check __dataframe__()<br/>interchange protocol"]
        CheckToPandas["Check to_pandas()<br/>or toPandas()"]
        
        NarwhalsPath["nw.from_native()<br/>Direct conversion"]
        InterchangePath["Interchange → PyArrow<br/>→ Narwhals"]
        PandasPath["Convert to pandas<br/>→ Narwhals"]
        
        NarwhalsDF["Narwhals DataFrame<br/>Unified API"]
    end
    
    Input --> CheckNarwhals
    CheckNarwhals -->|Supported| NarwhalsPath
    CheckNarwhals -->|Not supported| CheckInterchange
    
    CheckInterchange -->|Protocol Exists| InterchangePath
    CheckInterchange -->|Not supported| CheckToPandas
    
    CheckToPandas -->|Method exists| PandasPath
    CheckToPandas -->|Not found| Error["ValueError"]
    
    NarwhalsPath --> NarwhalsDF
    InterchangePath --> NarwhalsDF
    PandasPath --> NarwhalsDF
```

**Sources:** [doc/python/px-arguments.md:122-134](), [tests/test_optional/test_px/test_px_input.py:17-21](), [tests/test_optional/test_px/test_px_input.py:352-368]()

### DataFrame Input Examples

The first argument of every `px` function is `data_frame` [doc/python/px-arguments.md:120-120]().

```python
import plotly.express as px

# Using Pandas (Default)
df_pd = px.data.iris()
fig = px.scatter(df_pd, x='sepal_length', y='sepal_width')

# Using Polars
df_pl = px.data.iris(return_type='polars')
fig = px.scatter(df_pl, x='sepal_length', y='sepal_width')
```

**Sources:** [doc/python/px-arguments.md:141-160](), [tests/test_optional/test_px/test_px_input.py:61-79]()

### DataFrame Interchange Protocol

Plotly Express supports dataframes that implement the [dataframe interchange protocol](https://data-apis.org/dataframe-protocol/latest/) [doc/python/px-arguments.md:126-127](). This typically requires `pyarrow` to be installed for the conversion process [doc/python/px-arguments.md:134-134]().

**Sources:** [doc/python/px-arguments.md:126-134](), [tests/test_optional/test_px/test_px_input.py:299-368]()

## Array and List Input

### NumPy Arrays and Python Lists

Plotly Express accepts raw NumPy arrays and Python lists directly without requiring a DataFrame wrapper. Internally, these are processed by `build_dataframe` [tests/test_optional/test_px/test_px_input.py:10-10]().

```python
import plotly.express as px
import numpy as np

# NumPy arrays
fig = px.scatter(x=np.array([1, 2, 3]), y=np.array([2, 3, 4]))

# Python lists
fig = px.scatter(x=[1, 2, 3], y=[2, 3, 4])
```

**Sources:** [tests/test_optional/test_px/test_px_input.py:23-35](), [tests/test_optional/test_px/test_px_input.py:268-288]()

### Mixed Input Sources

Multiple data sources can be combined. For example, using a column from one dataframe and a list for another argument:

```python
df = px.data.medals_long()
# Mix DF column names with external Series
fig = px.bar(df, x="nation", y=df["count"] * 2)
```

**Sources:** [tests/test_optional/test_px/test_px_input.py:81-160](), [doc/python/px-arguments.md:75-94]()

## Series and Index Handling

### Using DataFrame Index

If a dataframe has an index, it can be passed directly to arguments [doc/python/px-arguments.md:162-163](). Plotly Express does not allow the string `"index"` as a column reference; the index must be passed as `df.index` [tests/test_optional/test_px/test_px_input.py:51-54]().

```python
tips = px.data.tips()
# Correct way to use index
fig = px.scatter(tips, x=tips.index, y="total_bill")
```

**Sources:** [doc/python/px-arguments.md:162-169](), [tests/test_optional/test_px/test_px_input.py:37-59]()

### Multi-Index Limitations

Pandas `MultiIndex` is not natively supported and will raise a `TypeError` if passed directly as an axis argument [tests/test_optional/test_px/test_px_input.py:255-264]().

**Sources:** [tests/test_optional/test_px/test_px_input.py:255-264]()

## Special Argument Types

### px.Constant

`px.Constant` is used to provide a single value that applies to all data points, often used for labeling or color mapping [doc/python/graphing-multiple-chart-types.md:53-53]().

```python
fig = px.line(x=fruits, y=[1,3,2], color=px.Constant("This year"))
```

**Sources:** [doc/python/graphing-multiple-chart-types.md:53-54](), [tests/test_optional/test_px/test_px_input.py:552-580]()

### px.Range and px.IdentityMap

*   `px.Range`: Generates a sequence of integers (0, 1, 2...) for use as coordinates or indices [tests/test_optional/test_px/test_px_input.py:582-595]().
*   `px.IdentityMap`: Used in color/symbol mapping to indicate that the values in the data should be used directly as the visual property (e.g., actual color strings) [tests/test_optional/test_px/test_px_input.py:524-550]().

**Sources:** [tests/test_optional/test_px/test_px_input.py:524-595]()

## Data Processing Pipeline

### The build_dataframe Pipeline

The `build_dataframe` function in `plotly.express._core` is the central engine for normalizing inputs.

Title: Data Normalization Logic (Code Entity Space)
```mermaid
graph TD
    subgraph "plotly.express._core"
        BuildDF["build_dataframe()"]
        ProcessDF["_process_dataframe()"]
        Validate["_validate_dimensions()"]
    end
    
    subgraph "narwhals.stable.v1"
        FromNative["from_native()"]
        ToNative["to_native()"]
    end

    Input["Data Input"] --> BuildDF
    BuildDF --> FromNative
    FromNative --> ProcessDF
    ProcessDF --> Validate
    Validate --> ToNative
    ToNative --> Output["Internal Tidy DataFrame"]
```

**Sources:** [plotly/express/_core.py](), [tests/test_optional/test_px/test_px_input.py:10-10](), [tests/test_optional/test_px/test_px_input.py:268-298]()

### Column Name Resolution

Column names are resolved using a priority system:
1.  **Explicit String**: If `x="col_name"`, that name is used.
2.  **Series Name**: If `x=df["col_name"]`, the `.name` attribute is used [tests/test_optional/test_px/test_px_input.py:61-79]().
3.  **Index Name**: If `x=df.index`, the `.name` of the index is used [tests/test_optional/test_px/test_px_input.py:55-58]().

**Sources:** [tests/test_optional/test_px/test_px_input.py:37-79](), [tests/test_optional/test_px/test_px_input.py:162-178]()

## Wide-Form vs Long-Form Data

Plotly Express supports three data conventions [doc/python/px-arguments.md:64-68]():
*   **Long-form**: One row per observation, one column per variable ("Tidy" data).
*   **Wide-form**: One row per value of first variable, columns represent values of second variable. Triggered when `y` (or `x`) is passed as a list of column names [doc/python/wide-form.md:78-79]().
*   **Mixed-form**: A hybrid of long and wide formats [doc/python/px-arguments.md:68-68]().

**Sources:** [doc/python/px-arguments.md:62-115](), [doc/python/wide-form.md:43-88]()

---

# Page: Low-Level API: Graph Objects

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

# Page: Trace Types

# Trace Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/python/2D-Histogram.md](doc/python/2D-Histogram.md)
- [doc/python/2d-histogram-contour.md](doc/python/2d-histogram-contour.md)
- [doc/python/3d-isosurface-plots.md](doc/python/3d-isosurface-plots.md)
- [doc/python/annotated-heatmap.md](doc/python/annotated-heatmap.md)
- [doc/python/bar-charts.md](doc/python/bar-charts.md)
- [doc/python/box-plots.md](doc/python/box-plots.md)
- [doc/python/carpet-plot.md](doc/python/carpet-plot.md)
- [doc/python/error-bars.md](doc/python/error-bars.md)
- [doc/python/heatmaps.md](doc/python/heatmaps.md)
- [doc/python/histograms.md](doc/python/histograms.md)
- [doc/python/indicator.md](doc/python/indicator.md)
- [doc/python/line-and-scatter.md](doc/python/line-and-scatter.md)
- [doc/python/line-charts.md](doc/python/line-charts.md)
- [doc/python/polar-chart.md](doc/python/polar-chart.md)
- [doc/python/violin.md](doc/python/violin.md)
- [plotly/graph_objs/graph_objs.py](plotly/graph_objs/graph_objs.py)

</details>



## Purpose and Scope

This page documents all available trace types in the `plotly.graph_objects` module, their properties, typical use cases, and how they are organized. Trace types are the building blocks of plotly figures, representing different visualization types such as scatter plots, bar charts, heatmaps, and more.

For information about creating figures with the high-level Plotly Express API, see [3.1](). For information about the overall figure structure and how traces fit into it, see [2.1](). For information about layout configuration that applies to all traces, see [4.2]().

Sources: [plotly/graph_objs/graph_objs.py:1](), [doc/python/line-and-scatter.md:37-41]()

---

## Trace Type Overview

Plotly.py provides a wide array of trace types, each representing a distinct visualization method. All trace types are:

- **Automatically generated** from the plotly.js schema during the build process [plotly/graph_objs/graph_objs.py:1]().
- **Accessible** as classes in the `plotly.graph_objects` module (e.g., `go.Scatter`, `go.Bar`) [plotly/graph_objs/graph_objs.py:1]().
- **Validated** at runtime with helpful error messages for invalid properties.
- **Documented** with Python docstrings describing all valid properties.

Each trace type corresponds to a specific `type` field in the underlying JSON representation. For example, a `go.Scatter` object serializes to `{"type": "scatter", ...}`.

Sources: [plotly/graph_objs/graph_objs.py:1](), [doc/python/line-and-scatter.md:175-177]()

---

## Trace Type Hierarchy

The following diagram shows how trace types are organized by category and how they relate to the figure structure:

### Figure to Trace Entity Mapping
```mermaid
graph TB
    Figure["go.Figure<br/>BaseFigure"]
    DataList["fig.data<br/>tuple of traces"]
    
    Figure --> DataList
    
    subgraph "2D Cartesian Traces"
        Scatter["go.Scatter<br/>Lines/Markers"]
        Bar["go.Bar<br/>Rectangular marks"]
        Histogram["go.Histogram<br/>Aggregated bars"]
        Box["go.Box<br/>Quartile distribution"]
        Violin["go.Violin<br/>KDE distribution"]
        Heatmap["go.Heatmap<br/>Matrix tiles"]
    end
    
    subgraph "3D & Scientific"
        Scatter3d["go.Scatter3d"]
        Surface["go.Surface"]
        Isosurface["go.Isosurface"]
        Histogram2d["go.Histogram2d<br/>Density Heatmap"]
        Histogram2dContour["go.Histogram2dContour<br/>Density Contour"]
    end
    
    subgraph "Financial & Indicators"
        Indicator["go.Indicator<br/>Gauges/KPIs"]
        Candlestick["go.Candlestick"]
        Ohlc["go.Ohlc"]
    end
    
    DataList --> Scatter
    DataList --> Bar
    DataList --> Histogram
    DataList --> Box
    DataList --> Violin
    DataList --> Heatmap
    DataList --> Scatter3d
    DataList --> Surface
    DataList --> Isosurface
    DataList --> Histogram2d
    DataList --> Histogram2dContour
    DataList --> Indicator
    DataList --> Candlestick
    DataList --> Ohlc
```
Sources: [plotly/graph_objs/graph_objs.py:1](), [doc/python/line-and-scatter.md:175-177](), [doc/python/indicator.md:37-45](), [doc/python/2D-Histogram.md:111-113]()

---

## Trace Categories

### 2D Cartesian Traces

These traces render on standard 2D Cartesian coordinate systems with `xaxis` and `yaxis`.

#### Scatter Traces (`go.Scatter`)

The most versatile 2D trace type, supporting points, lines, and filled areas. It is implemented as a connected scatterplot, meaning points are connected in the order provided [doc/python/line-charts.md:78-82]().

**Key Properties:**
- `x`, `y`: Data coordinates [doc/python/line-and-scatter.md:41]().
- `mode`: `"markers"`, `"lines"`, `"markers+lines"`, `"text"`. Default is `"lines"` in some contexts or `"markers"` [doc/python/line-charts.md:177-179]().
- `marker`: Marker styling (size, color, symbol, line) [doc/python/line-and-scatter.md:60-65]().
- `line`: Line styling (color, width, dash) [doc/python/line-charts.md:177-179]().
- `error_x`, `error_y`: Error bar configurations [doc/python/line-and-scatter.md:153-155]().

Sources: [doc/python/line-and-scatter.md:41-43](), [doc/python/line-charts.md:78-82](), [doc/python/line-charts.md:175-179]()

#### Bar Traces (`go.Bar`)

Used for representing raw, unaggregated data with rectangular bars [doc/python/bar-charts.md:45-46]().

**Key Properties:**
- `x`, `y`: Category and value data [doc/python/bar-charts.md:47]().
- `orientation`: `"v"` (vertical) or `"h"` (horizontal).
- `barmode`: Layout setting (`"stack"`, `"group"`, `"relative"`) [doc/python/bar-charts.md:142-144]().
- `text`: Text labels displayed on bars [doc/python/bar-charts.md:182]().

Sources: [doc/python/bar-charts.md:40-47](), [doc/python/bar-charts.md:142-144]()

#### Box and Violin Traces (`go.Box`, `go.Violin`)

Statistical distribution visualizations. Violin plots add a rotated kernel density plot to the box plot structure [doc/python/violin.md:42]().

**Key Properties:**
- `quartilemethod`: Algorithm for quartile computation (`"linear"`, `"inclusive"`, `"exclusive"`) [doc/python/box-plots.md:95-103]().
- `points`: Display underlying data (`"all"`, `"outliers"`, `False`) [doc/python/box-plots.md:86-88]().
- `box_visible`: (Violin) Toggle internal box plot [doc/python/violin.md:107-109]().
- `side`: (Violin) Display half-violins (`"positive"`, `"negative"`, `"both"`) [doc/python/violin.md:179-180]().

Sources: [doc/python/box-plots.md:86-113](), [doc/python/violin.md:40-44](), [doc/python/violin.md:179-180]()

#### Heatmap and 2D Histogram Traces (`go.Heatmap`, `go.Histogram2d`)

Visualizes 2D data as colored rectangular tiles. `go.Heatmap` is for direct matrix visualization, while `go.Histogram2d` performs aggregation (density heatmap) [doc/python/heatmaps.md:39-42]().

**Key Properties:**
- `z`: 2D array of values [doc/python/heatmaps.md:166-169]().
- `colorscale`: Color mapping [doc/python/2D-Histogram.md:149]().
- `xbins`, `ybins`: (Histogram2d) Binning configurations [doc/python/2D-Histogram.md:146-148]().
- `text_auto`: Automatically display `z` values as text [doc/python/heatmaps.md:80]().

Sources: [doc/python/heatmaps.md:39-42](), [doc/python/2D-Histogram.md:39-41](), [doc/python/2D-Histogram.md:146-149]()

---

### Specialized Traces

#### Indicator Traces (`go.Indicator`)

Visualizes a single value using three elements: number, delta, and gauge [doc/python/indicator.md:37-38]().

**Key Properties:**
- `value`: The numeric value to visualize [doc/python/indicator.md:41]().
- `mode`: Combination of `"number"`, `"delta"`, `"gauge"` [doc/python/indicator.md:42]().
- `delta`: Comparison logic (reference, relative) [doc/python/indicator.md:55-58]().
- `gauge`: Shape configuration (`"angular"` or `"bullet"`) [doc/python/indicator.md:68]().

Sources: [doc/python/indicator.md:37-68]()

---

## Trace Implementation Flow

The following diagram illustrates how trace data flows from Python classes to the finalized JSON structure consumed by plotly.js.

### Code Entity Data Flow
```mermaid
sequenceDiagram
    participant User as User Code
    participant GO as go.Scatter/go.Bar
    participant Base as BaseTraceHierarchy
    participant Val as ValidatorSystem
    participant Fig as BaseFigure

    User->>GO: Instantiate (x=[1,2], marker_color='red')
    GO->>Val: validate_property('marker_color', 'red')
    Val-->>GO: Coerced Value
    GO->>Base: update_properties()
    User->>Fig: add_trace(trace_obj)
    Fig->>Fig: _data.append(trace_obj)
    Fig->>Fig: _emit_data_change()
```
Sources: [plotly/graph_objs/graph_objs.py:1](), [doc/python/line-and-scatter.md:111-118](), [doc/python/indicator.md:75-80]()

---

## Common Trace Properties

| Property | Type | Description |
|----------|------|-------------|
| `name` | string | Trace name for the legend. |
| `visible` | bool/str | Visibility (`True`, `False`, `"legendonly"`). |
| `opacity` | float | Transparency (0-1). |
| `hoverinfo` | string | Which fields to show on hover. |
| `hovertemplate` | string | Custom hover formatting using d3-format. [doc/python/2d-histogram-contour.md:80]() |
| `showlegend` | boolean | Toggle legend entry. [doc/python/2D-Histogram.md:207]() |

Sources: [doc/python/2d-histogram-contour.md:80](), [doc/python/2D-Histogram.md:207](), [doc/python/indicator.md:37-45]()

---

## Trace Type Selection Guidelines

| Use Case | Recommended Trace | Reason |
|----------|-------------------|--------|
| Discrete data points | `go.Scatter` | Supports markers and individual point styling. [doc/python/line-and-scatter.md:41]() |
| Continuous trends | `go.Scatter` | Connected scatterplot logic ensures order-based lines. [doc/python/line-charts.md:78-80]() |
| Distribution Summary | `go.Box` | Displays quartiles and outliers efficiently. [doc/python/box-plots.md:40]() |
| Density of points | `go.Histogram2d` | Groups overlapping points into color-coded bins. [doc/python/2D-Histogram.md:41]() |
| KPI Visualization | `go.Indicator` | Designed for single-value display with delta comparisons. [doc/python/indicator.md:37]() |
| Matrix/Image data | `go.Heatmap` | Direct mapping of 2D arrays to colored tiles. [doc/python/heatmaps.md:41]() |

Sources: [doc/python/line-and-scatter.md:41](), [doc/python/line-charts.md:78-80](), [doc/python/box-plots.md:40](), [doc/python/2D-Histogram.md:41](), [doc/python/indicator.md:37](), [doc/python/heatmaps.md:41]()

---

# Page: Layout Configuration

# Layout Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/python/3d-axes.md](doc/python/3d-axes.md)
- [doc/python/3d-mesh.md](doc/python/3d-mesh.md)
- [doc/python/3d-scatter-plots.md](doc/python/3d-scatter-plots.md)
- [doc/python/3d-surface-plots.md](doc/python/3d-surface-plots.md)
- [doc/python/axes.md](doc/python/axes.md)
- [doc/python/bubble-charts.md](doc/python/bubble-charts.md)
- [doc/python/categorical-axes.md](doc/python/categorical-axes.md)
- [doc/python/configuration-options.md](doc/python/configuration-options.md)
- [doc/python/creating-and-updating-figures.md](doc/python/creating-and-updating-figures.md)
- [doc/python/custom-buttons.md](doc/python/custom-buttons.md)
- [doc/python/dot-plots.md](doc/python/dot-plots.md)
- [doc/python/ecdf-plots.md](doc/python/ecdf-plots.md)
- [doc/python/graph-objects.md](doc/python/graph-objects.md)
- [doc/python/horizontal-bar-charts.md](doc/python/horizontal-bar-charts.md)
- [doc/python/horizontal-vertical-shapes.md](doc/python/horizontal-vertical-shapes.md)
- [doc/python/hover-text-and-formatting.md](doc/python/hover-text-and-formatting.md)
- [doc/python/images.md](doc/python/images.md)
- [doc/python/imshow.md](doc/python/imshow.md)
- [doc/python/linear-fits.md](doc/python/linear-fits.md)
- [doc/python/log-plot.md](doc/python/log-plot.md)
- [doc/python/network-graphs.md](doc/python/network-graphs.md)
- [doc/python/ohlc-charts.md](doc/python/ohlc-charts.md)
- [doc/python/performance.md](doc/python/performance.md)
- [doc/python/renderers.md](doc/python/renderers.md)
- [doc/python/shapes.md](doc/python/shapes.md)
- [doc/python/sliders.md](doc/python/sliders.md)
- [doc/python/splom.md](doc/python/splom.md)
- [doc/python/templates.md](doc/python/templates.md)
- [doc/python/text-and-annotations.md](doc/python/text-and-annotations.md)
- [doc/python/time-series.md](doc/python/time-series.md)
- [doc/python/troubleshooting.md](doc/python/troubleshooting.md)

</details>



## Purpose and Scope

This page documents the `Layout` object in `plotly.py` and its core configuration properties. The Layout controls the overall appearance and behavior of a figure, including titles, margins, fonts, hover behavior, drag modes, background colors, and global settings. 

For axis-specific configuration (tick marks, ranges, axis titles, etc.), see [Axes and Coordinate Systems (4.3)](). For detailed information on styling with templates and color scales, see [Styling and Theming (4.4)](). For legend-specific configuration, see [Legend and Color Bars (4.6)]().

---

## The Layout Object Structure

The `Layout` object is one of the three main components of a Plotly figure, alongside traces (`data`) and `frames` (animations). It is represented in the `plotly.graph_objects.Figure` class as the `_layout` property. [doc/python/creating-and-updating-figures.md:40-42]().

### Layout Component Hierarchy

```mermaid
graph TB
    Figure["go.Figure"]
    Data["data (traces)<br/>List of trace objects"]
    Layout["layout<br/>Layout object"]
    Frames["frames<br/>Animation frames"]
    
    Figure --> Data
    Figure --> Layout
    Figure --> Frames
    
    Layout --> Title["title<br/>Text, font, positioning, subtitle"]
    Layout --> Margin["margin<br/>l, r, t, b, pad, autoexpand"]
    Layout --> Font["font<br/>Global family, size, color"]
    Layout --> Hover["hovermode, hoverlabel<br/>Interaction behavior"]
    Layout --> Drag["dragmode<br/>zoom, pan, select, draw"]
    Layout --> Colors["paper_bgcolor, plot_bgcolor<br/>Background styling"]
    Layout --> Size["width, height<br/>Dimensions in pixels"]
    Layout --> Template["template<br/>Theming engine"]
    Layout --> Axes["xaxis, yaxis, scene, polar<br/>Coordinate systems"]
```

**Sources:** [doc/python/creating-and-updating-figures.md:78-91](), [doc/python/axes.md:36-45]()

---

## Accessing and Modifying the Layout

### Direct Attribute Access
The `Layout` object is accessible as the `layout` attribute. Individual properties can be modified using dot notation or dictionary-style lookup. [doc/python/creating-and-updating-figures.md:72-73]().

```python
import plotly.graph_objects as go
fig = go.Figure()
fig.layout.title.text = "My Chart Title"
fig.layout.width = 800
```

### The update_layout() Method
The `update_layout()` method is the standard high-level API for modifying multiple layout attributes at once. [doc/python/creating-and-updating-figures.md:73-74]().

```python
fig.update_layout(
    title="My Chart Title",
    width=800,
    height=600,
    font=dict(size=14)
)
```

### Magic Underscore Notation
Graph objects support "magic underscores" to access nested properties without nested dictionaries. [doc/python/creating-and-updating-figures.md:74-75]().

```python
# These are equivalent:
fig.update_layout(title_text="My Title", title_font_size=20)
fig.update_layout(title=dict(text="My Title", font=dict(size=20)))
```

**Sources:** [doc/python/creating-and-updating-figures.md:63-75](), [doc/python/axes.md:71-76]()

---

## Title Configuration

The figure title is configured through the `layout.title` property.

### Title and Subtitle
Newer versions of Plotly support a `subtitle` nested within the `title` object. [doc/python/creating-and-updating-figures.md:53-54]().

```python
fig.update_layout(
    title=dict(
        text="Main Analysis",
        subtitle=dict(text="Data from 2024 Q1"),
        font=dict(size=24),
        x=0.5,
        xanchor='center'
    )
)
```

**Sources:** [doc/python/creating-and-updating-figures.md:53-54](), [doc/python/text-and-annotations.md:61-64]()

---

## Margins and Figure Size

### Width and Height
Set the figure dimensions in pixels. By default, figures are responsive and resize with the window unless `responsive=False` is set in the `config`. [doc/python/configuration-options.md:67-72]().

```python
fig.update_layout(width=1000, height=600)
```

### Margin Control
Margins control the whitespace around the plotting area. [doc/python/horizontal-bar-charts.md:208-208]().

```python
fig.update_layout(
    margin=dict(l=50, r=50, t=100, b=50, pad=4)
)
```

### Automargin
The `automargin` property (usually on axes) automatically increases margins to accommodate long tick labels. [doc/python/axes.md:146-147]().

**Sources:** [doc/python/configuration-options.md:67-72](), [doc/python/horizontal-bar-charts.md:208-208](), [doc/python/axes.md:146-147]()

---

## Font Configuration

The `layout.font` property sets the global default. Specific components (like `title.font` or `xaxis.title.font`) inherit from this unless overridden. [doc/python/text-and-annotations.md:165-166]().

```python
fig.update_layout(
    font=dict(
        family="Arial, sans-serif",
        size=12,
        color="RebeccaPurple"
    )
)
```

### Uniform Text
For bar, pie, and treemap charts, `uniformtext` ensures all labels share the same size or are hidden if they cannot fit. [doc/python/text-and-annotations.md:123-125]().

```python
fig.update_layout(uniformtext_minsize=8, uniformtext_mode='hide')
```

**Sources:** [doc/python/text-and-annotations.md:123-125](), [doc/python/text-and-annotations.md:165-166]()

---

## Hover Behavior Configuration

### Hover Modes
The `hovermode` property determines which labels appear when a user hovers over the plot. [doc/python/hover-text-and-formatting.md:39-41]().

| Value | Description |
| :--- | :--- |
| `'closest'` | (Default) Shows hover info for the single closest point. |
| `'x'` | Shows hover info for all points sharing the same X coordinate. |
| `'x unified'` | Combines all point info at a given X into a single tooltip. |

```python
fig.update_layout(hovermode='x unified')
```

### Hover Label Styling
Global hover styling is managed via `layout.hoverlabel`. [doc/python/hover-text-and-formatting.md:35-37]().

```python
fig.update_layout(
    hoverlabel=dict(
        bgcolor="white",
        font_size=16,
        font_family="Rockwell"
    )
)
```

**Sources:** [doc/python/hover-text-and-formatting.md:39-84](), [doc/python/hover-text-and-formatting.md:166-167]()

---

## Drag Mode Configuration

The `dragmode` property defines the default mouse interaction. [doc/python/configuration-options.md:209-215]().

| Dragmode | Behavior |
| :--- | :--- |
| `'zoom'` | Draw a box to zoom in. |
| `'pan'` | Click and drag to move the view. |
| `'select'` | Select points with a rectangle. |
| `'lasso'` | Select points with a freeform shape. |
| `'drawrect'` | Enable interactive rectangle drawing. |

```python
fig.update_layout(dragmode='pan')
```

**Sources:** [doc/python/configuration-options.md:209-215](), [doc/python/shapes.md:111-131]()

---

## Background Colors

Plotly distinguishes between the "paper" (the entire canvas) and the "plot" (the area within the axes). [doc/python/horizontal-bar-charts.md:206-207]().

```python
fig.update_layout(
    paper_bgcolor='rgba(0,0,0,0)', # Transparent paper
    plot_bgcolor='lightgrey'       # Grey plot area
)
```

**Sources:** [doc/python/horizontal-bar-charts.md:206-207]()

---

## Templates and Theming

Templates allow for consistent styling. Applying a template overrides layout defaults with the template's values. [doc/python/imshow.md:79-80]().

```python
import plotly.io as pio
# Set default for all figures in the session
pio.templates.default = "plotly_dark"

# Apply to a specific figure
fig.update_layout(template="ggplot2")
```

**Sources:** [doc/python/imshow.md:79-80](), [doc/python/renderers.md:87-102]()

---

## Summary of Layout Methods

| Method | Role |
| :--- | :--- |
| `update_layout()` | Update multiple layout properties using keyword arguments or dicts. |
| `to_dict()` | Export the layout (and figure) to a Python dictionary. |
| `to_json()` | Export the layout (and figure) to a JSON string. |

```mermaid
graph LR
    subgraph "Data Flow"
    PyDict["Python Dict"] --> goFig["go.Figure"]
    goFig --> Update["update_layout()"]
    Update --> JSON["JSON Serialization"]
    JSON --> PlotlyJS["Plotly.js Renderer"]
    end
```

**Sources:** [doc/python/creating-and-updating-figures.md:40-42](), [doc/python/creating-and-updating-figures.md:110-112]()

---

# Page: Axes and Coordinate Systems

# Axes and Coordinate Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/python/3d-axes.md](doc/python/3d-axes.md)
- [doc/python/3d-mesh.md](doc/python/3d-mesh.md)
- [doc/python/3d-scatter-plots.md](doc/python/3d-scatter-plots.md)
- [doc/python/3d-surface-plots.md](doc/python/3d-surface-plots.md)
- [doc/python/axes.md](doc/python/axes.md)
- [doc/python/bubble-charts.md](doc/python/bubble-charts.md)
- [doc/python/categorical-axes.md](doc/python/categorical-axes.md)
- [doc/python/configuration-options.md](doc/python/configuration-options.md)
- [doc/python/creating-and-updating-figures.md](doc/python/creating-and-updating-figures.md)
- [doc/python/custom-buttons.md](doc/python/custom-buttons.md)
- [doc/python/dot-plots.md](doc/python/dot-plots.md)
- [doc/python/ecdf-plots.md](doc/python/ecdf-plots.md)
- [doc/python/graph-objects.md](doc/python/graph-objects.md)
- [doc/python/horizontal-bar-charts.md](doc/python/horizontal-bar-charts.md)
- [doc/python/horizontal-vertical-shapes.md](doc/python/horizontal-vertical-shapes.md)
- [doc/python/hover-text-and-formatting.md](doc/python/hover-text-and-formatting.md)
- [doc/python/images.md](doc/python/images.md)
- [doc/python/imshow.md](doc/python/imshow.md)
- [doc/python/linear-fits.md](doc/python/linear-fits.md)
- [doc/python/log-plot.md](doc/python/log-plot.md)
- [doc/python/network-graphs.md](doc/python/network-graphs.md)
- [doc/python/ohlc-charts.md](doc/python/ohlc-charts.md)
- [doc/python/performance.md](doc/python/performance.md)
- [doc/python/renderers.md](doc/python/renderers.md)
- [doc/python/shapes.md](doc/python/shapes.md)
- [doc/python/sliders.md](doc/python/sliders.md)
- [doc/python/splom.md](doc/python/splom.md)
- [doc/python/templates.md](doc/python/templates.md)
- [doc/python/text-and-annotations.md](doc/python/text-and-annotations.md)
- [doc/python/time-series.md](doc/python/time-series.md)
- [doc/python/troubleshooting.md](doc/python/troubleshooting.md)

</details>



This page documents the comprehensive configuration of 2-dimensional Cartesian axes in plotly.py, including axis types, coordinate reference systems, tick configuration, scaling, and multi-axis layouts. For 3D axes configuration, see page 3.4. For polar, ternary, geo, and map axes, see the respective visualization type pages. For general layout configuration including axis positioning within the figure, see [Layout Configuration](#4.2).

## Overview

Axes in plotly.py are represented by the `go.layout.XAxis` and `go.layout.YAxis` classes. Each Cartesian subplot has its own pair of axes, which can be configured independently. Axes control how data values are mapped to pixel coordinates, how tick marks and labels are displayed, and how the plotting area is styled.

**Sources:** [doc/python/axes.md:1-90]()

## Axis Types and Auto-Detection

### Supported Axis Types

Plotly supports five distinct axis types, each optimized for different data types:

```mermaid
graph TD
    AxisType["Axis Type<br/>(xaxis.type or yaxis.type)"]
    
    Linear["linear<br/>Continuous numerical data<br/>Default for numeric arrays"]
    Log["log<br/>Logarithmic scale<br/>Must be set explicitly"]
    Date["date<br/>Temporal data<br/>ISO dates or datetime"]
    Category["category<br/>Qualitative/nominal data<br/>String labels"]
    MultiCategory["multicategory<br/>Hierarchical categories<br/>Nested string arrays"]
    
    AxisType --> Linear
    AxisType --> Log
    AxisType --> Date
    AxisType --> Category
    AxisType --> MultiCategory
```

**Sources:** [doc/python/axes.md:49-65](), [doc/python/categorical-axes.md:36-55]()

### Auto-Detection Algorithm

When `xaxis.type` or `yaxis.type` is not explicitly set, plotly.py automatically detects the appropriate axis type by examining the first trace's data:

```mermaid
graph TD
    Start["Examine first trace data<br/>linked to axis"]
    
    CheckNested{"Is array<br/>nested?"}
    MultiCat["Set type:<br/>multicategory"]
    
    CountUnique["Count distinct values:<br/>- date/category strings<br/>- numeric values"]
    
    CheckRatio{"Strings > 2x<br/>numbers?"}
    
    CheckDate{"Valid date<br/>strings?"}
    DateType["Set type: date"]
    CatType["Set type: category"]
    
    LinearType["Set type: linear<br/>(default)"]
    
    Start --> CheckNested
    CheckNested -->|Yes| MultiCat
    CheckNested -->|No| CountUnique
    CountUnique --> CheckRatio
    CheckRatio -->|Yes| CheckDate
    CheckDate -->|Yes| DateType
    CheckDate -->|No| CatType
    CheckRatio -->|No| LinearType
```

The algorithm samples at most 1000 evenly-spaced values for efficiency. To override auto-detection, set `xaxis_type` or `yaxis_type` explicitly:

```python
fig.update_xaxes(type='category')  # Force categorical
fig.update_yaxes(type='log')       # Force logarithmic
```

**Sources:** [doc/python/axes.md:59-65](), [doc/python/categorical-axes.md:49-65]()

## Core Axis Properties

### Axis Property Hierarchy

Each axis object contains several property groups that control different aspects of appearance and behavior:

| Property Group | Purpose | Key Attributes |
|---------------|---------|----------------|
| `title` | Axis label configuration | `text`, `font`, `standoff` |
| `range` | Visible data range | `[min, max]` or `None` for auto |
| `domain` | Position within figure | `[start_fraction, end_fraction]` |
| `tickmode` | Tick placement method | `auto`, `linear`, `array`, `sync` |
| `tickvals` / `ticktext` | Explicit tick positions/labels | Arrays of values/strings |
| `showgrid` / `gridcolor` / `gridwidth` | Grid line styling | Boolean and style properties |
| `showline` / `linecolor` / `linewidth` | Axis line styling | Boolean and style properties |
| `zeroline` / `zerolinecolor` / `zerolinewidth` | Zero line styling | Boolean and style properties |
| `scaleanchor` / `scaleratio` | Fixed aspect ratio | Axis reference and ratio |
| `constrain` | Compression behavior | `range` or `domain` |

**Sources:** [doc/python/axes.md:79-88]()

### Axis Titles

Axis titles are configured through the nested `title` property. The title position is controlled by `standoff` (distance from tick labels) and constrained by `automargin`:

```mermaid
graph LR
    UpdateAxis["fig.update_xaxes() or<br/>fig.update_yaxes()"]
    TitleText["title_text='Label'<br/>(magic underscore)"]
    TitleDict["title=dict(<br/>text='Label',<br/>font=dict(...),<br/>standoff=25<br/>)"]
    
    UpdateAxis --> TitleText
    UpdateAxis --> TitleDict
    
    Result["Layout with<br/>xaxis.title or yaxis.title"]
    TitleText --> Result
    TitleDict --> Result
```

With Plotly Express, axis titles are auto-generated from column names but can be overridden using the `labels` parameter:

```python
px.scatter(df, x="col1", y="col2", 
           labels={"col1": "Custom X", "col2": "Custom Y"})
```

**Sources:** [doc/python/axes.md:92-230]()

## Coordinate Reference Systems

Plotly supports multiple coordinate reference systems for positioning elements relative to axes, subplots, or the entire figure:

```mermaid
graph TD
    CoordSys["Coordinate Reference<br/>System (xref/yref)"]
    
    Data["'x' / 'y'<br/>Data Coordinates<br/>Values in axis units"]
    Paper["'paper'<br/>Paper Coordinates<br/>Normalized [0-1] over<br/>entire figure"]
    Container["'x domain' / 'y domain'<br/>Domain Coordinates<br/>Normalized [0-1] within<br/>subplot area"]
    AxisID["'x2' / 'y3' / etc.<br/>Specific Axis<br/>Data coords for<br/>particular axis"]
    
    CoordSys --> Data
    CoordSys --> Paper
    CoordSys --> Container
    CoordSys --> AxisID
    
    Annotations["Used by:<br/>annotations"]
    Shapes["shapes"]
    Images["layout.images"]
    
    Data --> Annotations
    Paper --> Annotations
    Container --> Annotations
    Paper --> Shapes
    Container --> Shapes
    Paper --> Images
```

### Reference System Usage

| System | Use Case | Example |
|--------|----------|---------|
| `'x'`, `'y'` | Position at data values | Annotation at specific data point |
| `'paper'` | Position relative to figure | Title at top center `(x=0.5, y=1)` |
| `'x domain'`, `'y domain'` | Position within subplot | Label at subplot corner |
| `'x2'`, `'y2'`, etc. | Reference secondary axes | Multi-axis annotations |

**Sources:** [doc/python/axes.md:1-48](), [doc/python/imshow.md:126-140](), [doc/python/shapes.md:135-173]()

## Tick Configuration

### Tick Placement Methods

Plotly provides several methods for controlling tick placement:

```mermaid
graph TD
    TickMode["tickmode attribute"]
    
    Auto["'auto'<br/>Algorithm determines<br/>optimal spacing"]
    Linear["'linear'<br/>Use tick0 + dtick"]
    Array["'array'<br/>Use tickvals list"]
    Sync["'sync'<br/>Synchronize with<br/>another axis"]
    
    TickMode --> Auto
    TickMode --> Linear
    TickMode --> Array
    TickMode --> Sync
    
    AutoParams["nticks:<br/>approximate count"]
    LinearParams["tick0: first tick<br/>dtick: spacing"]
    ArrayParams["tickvals: positions<br/>ticktext: labels"]
    SyncParams["For aligned subplots"]
    
    Auto --> AutoParams
    Linear --> LinearParams
    Array --> ArrayParams
    Sync --> SyncParams
```

**Sources:** [doc/python/axes.md:251-296](), [doc/python/time-series.md:103-122]()

### Tick Styling Properties

| Property | Purpose | Example Values |
|----------|---------|----------------|
| `ticks` | Show tick marks | `"outside"`, `"inside"`, `""` (none) |
| `ticklen` | Tick mark length | `10` (pixels) |
| `tickwidth` | Tick mark thickness | `2` (pixels) |
| `tickcolor` | Tick mark color | `"crimson"`, `"#FF0000"` |
| `tickangle` | Label rotation | `-45`, `90`, `"auto"` |
| `tickfont` | Label font styling | `dict(family="Arial", size=14, color="blue")` |
| `tickformat` | Number/date formatting | `".2f"`, `"%B %Y"` (d3-format/d3-time-format) |
| `tickprefix` / `ticksuffix` | Label prefix/suffix | `"$"`, `" kg"` |
| `showticklabels` | Toggle label visibility | `True`, `False` |

**Sources:** [doc/python/axes.md:231-382]()

### Minor Ticks

Minor ticks (available since v5.8) provide additional grid lines and marks between major ticks:

```mermaid
graph LR
    UpdateAxis["fig.update_xaxes()"]
    MinorDict["minor=dict(<br/>ticks='inside',<br/>ticklen=4,<br/>tickcolor='gray',<br/>showgrid=True,<br/>griddash='dot',<br/>dtick=value<br/>)"]
    
    UpdateAxis --> MinorDict
    
    Result["Axis with minor ticks<br/>between major ticks"]
    MinorDict --> Result
```

For date axes, `minor.dtick` can specify intervals in milliseconds. For example, weekly minor ticks: `dtick=7*24*60*60*1000`.

**Sources:** [doc/python/axes.md:429-450](), [doc/python/time-series.md:142-190]()

### Tick Label Positioning

Advanced tick label positioning (v5.23+):

- **`ticklabelposition`**: Move labels inside plot area (`"inside"`, `"inside top"`, `"inside bottom"`, etc.) [doc/python/axes.md:144-155]()
- **`ticklabelshift`**: Shift labels along axis (positive = right/up, negative = left/down) [doc/python/axes.md:467-486]()
- **`ticklabelstandoff`**: Distance from axis (positive = away, negative = toward) [doc/python/axes.md:488-507]()
- **`ticklabelstep`**: Show every nth label (reduces clutter) [doc/python/axes.md:383-428]()

**Sources:** [doc/python/axes.md:144-507]()

## Axis Lines and Grid Styling

### Line Types and Visibility

```mermaid
graph TD
    LineTypes["Axis Line Types"]
    
    AxisLine["Axis Line<br/>showline, linecolor, linewidth<br/>mirror: duplicate on opposite side"]
    GridLine["Grid Lines<br/>showgrid, gridcolor, gridwidth<br/>griddash: solid/dash/dot"]
    ZeroLine["Zero Line<br/>zeroline, zerolinecolor, zerolinewidth<br/>zerolinelayer: below/above traces"]
    
    LineTypes --> AxisLine
    LineTypes --> GridLine
    LineTypes --> ZeroLine
    
    Control["Control via<br/>fig.update_xaxes()<br/>fig.update_yaxes()"]
    
    AxisLine --> Control
    GridLine --> Control
    ZeroLine --> Control
```

**Sources:** [doc/python/axes.md:509-655]()

### Grid Line Styling Options

Grid lines support multiple dash patterns (v5.8+):

| `griddash` Value | Appearance |
|-----------------|------------|
| `"solid"` | Continuous line (default) |
| `"dash"` | Dashed line |
| `"dot"` | Dotted line |
| `"dashdot"` | Alternating dash-dot |
| `"longdash"` | Long dashes |
| `"longdashdot"` | Long dash-dot pattern |

Minor grid lines can have independent styling via `minor.griddash`.

**Sources:** [doc/python/axes.md:577-606]()

## Range and Scale Configuration

### Setting Axis Ranges

```mermaid
graph TD
    RangeMethods["Range Configuration"]
    
    Auto["Automatic<br/>autorange: True/False<br/>'reversed'"]
    Manual["Manual<br/>range: [min, max]"]
    Partial["Partial<br/>range: [min, None] or<br/>[None, max]"]
    Constrained["Constrained<br/>minallowed, maxallowed<br/>clipmin, clipmax"]
    Inside["Inside Range<br/>insiderange: [min, max]<br/>Avoid overlap with<br/>inside tick labels"]
    
    RangeMethods --> Auto
    RangeMethods --> Manual
    RangeMethods --> Partial
    RangeMethods --> Constrained
    RangeMethods --> Inside
```

For logarithmic axes, the `range` property specifies **exponents**, not values: `range=[0, 5]` means 10^0 to 10^5.

**Sources:** [doc/python/axes.md:656-726](), [doc/python/log-plot.md:132-148]()

### Autorange Options

The `autorangeoptions` attribute provides fine-grained control over automatic ranging:

| Option | Purpose |
|--------|---------|
| `clipmin` / `clipmax` | Ensure range includes specific values |
| `minallowed` / `maxallowed` | Limit how far users can pan |
| `include` | Force specific values into range |

The `autorange` attribute supports:
- `True`: Standard auto-ranging (default)
- `False`: Use explicit `range`
- `"reversed"`: Auto-range but invert direction

**Sources:** [doc/python/axes.md:692-726]()

### Fixed Aspect Ratios

To maintain fixed pixel-per-unit ratios between axes (e.g., for geometric plots):

```mermaid
graph LR
    ScaleAnchor["scaleanchor='x'<br/>Link y-axis scale to x-axis"]
    ScaleRatio["scaleratio=1<br/>1:1 pixel ratio"]
    Constrain["constrain='domain'<br/>Compress domain, not range"]
    
    Config["Axis Configuration"] --> ScaleAnchor
    Config --> ScaleRatio
    Config --> Constrain
    
    Result["Square pixels<br/>Prevents distortion"]
    ScaleAnchor --> Result
    ScaleRatio --> Result
    Constrain --> Result
```

When `constrain="domain"`, the axis domain shrinks to fit the scale ratio. When `constrain="range"` (default), the range expands instead.

**Sources:** [doc/python/axes.md:741-827]()

### Range Breaks (Hiding Periods)

The `rangebreaks` attribute hides specific time periods on date axes (e.g., weekends, holidays, non-business hours):

```python
fig.update_xaxes(rangebreaks=[
    dict(bounds=["sat", "mon"]),  # Hide weekends
    dict(values=["2023-12-25"]),   # Hide specific dates
    dict(bounds=[17, 9], pattern="hour")  # Hide non-business hours
])
```

**Note:** `rangebreaks` does not support `scattergl` traces; use `render_mode="svg"` with Plotly Express for large datasets.

**Sources:** [doc/python/time-series.md:415-493](), [doc/python/performance.md:150-155]()

## Multiple Axes

### Secondary Axes

Figures can have multiple independent x and y axes, referenced as `xaxis`, `xaxis2`, `xaxis3`, etc.:

```mermaid
graph TD
    Figure["Figure Layout"]
    
    XAxis["layout.xaxis<br/>Primary x-axis"]
    XAxis2["layout.xaxis2<br/>Secondary x-axis"]
    YAxis["layout.yaxis<br/>Primary y-axis"]
    YAxis2["layout.yaxis2<br/>Secondary y-axis"]
    
    Figure --> XAxis
    Figure --> XAxis2
    Figure --> YAxis
    Figure --> YAxis2
    
    Trace1["Trace 1<br/>xaxis='x', yaxis='y'"]
    Trace2["Trace 2<br/>xaxis='x2', yaxis='y2'"]
    
    XAxis -.-> Trace1
    YAxis -.-> Trace1
    XAxis2 -.-> Trace2
    YAxis2 -.-> Trace2
```

**Sources:** [doc/python/axes.md:1-48]()

## Advanced Axis Features

### Category Ordering

For categorical axes, the `categoryorder` attribute controls display order:

| Value | Behavior |
|-------|----------|
| `"trace"` | Order as they appear in data (default) |
| `"category ascending"` | Alphabetical order |
| `"category descending"` | Reverse alphabetical |
| `"array"` | Use `categoryarray` list |
| `"total ascending"` | Order by sum of values |
| `"total descending"` | Reverse order by sum |

**Sources:** [doc/python/categorical-axes.md:100-166]()

### Multi-Category Axes

Hierarchical (multi-level) categorical axes are created by providing nested lists to the `x` or `y` parameter:

```python
fig = go.Figure()
fig.add_trace(go.Bar(
    x=[['Group1', 'Group1', 'Group2', 'Group2'],
       ['A', 'B', 'A', 'B']],
    y=[1, 2, 3, 4]
))
```

This automatically sets `xaxis.type='multicategory'` with outer categories (Group1, Group2) and inner categories (A, B).

**Sources:** [doc/python/categorical-axes.md:189-219]()

### Label Aliases

The `labelalias` attribute (v5.14+) remaps axis labels for display:

```python
fig.update_xaxes(labelalias={
    "Sat": "Saturday",
    "Sun": "Sunday"
})
```

This changes tick labels and hover text without modifying the underlying data.

**Sources:** [doc/python/axes.md:156-174]()

### Period Data

For data representing periods rather than instants (v4.11+):

```python
trace = go.Scatter(
    x=dates,
    y=values,
    xperiod="M1",           # Monthly periods
    xperiodalignment="middle"  # Display at period center
)
```

The `ticklabelmode` attribute controls instant vs. period display:
- `"instant"` (default): Labels at specific moments
- `"period"`: Labels span the period they represent

**Sources:** [doc/python/time-series.md:210-257]()

---

## Key Code References

**Core Axis Classes:**
- `plotly.graph_objects.layout.XAxis` - X-axis configuration object [doc/python/axes.md:36]()
- `plotly.graph_objects.layout.YAxis` - Y-axis configuration object [doc/python/axes.md:36]()
- `plotly.graph_objects.layout.Scene` - 3D axes configuration [doc/python/axes.md:40]()

**Update Methods:**
- `BaseFigure.update_xaxes()` - Method to update X axes [doc/python/creating-and-updating-figures.md:73]()
- `BaseFigure.update_yaxes()` - Method to update Y axes [doc/python/creating-and-updating-figures.md:73]()
- `BaseFigure.update_layout()` - Method to update layout properties [doc/python/creating-and-updating-figures.md:73]()

**Sources:** [doc/python/axes.md](), [doc/python/creating-and-updating-figures.md](), [doc/python/categorical-axes.md]()

---

# Page: Styling and Theming

# Styling and Theming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/apidoc/Makefile](doc/apidoc/Makefile)
- [doc/apidoc/index.rst](doc/apidoc/index.rst)
- [doc/apidoc/plotly.express.rst](doc/apidoc/plotly.express.rst)
- [doc/apidoc/plotly.graph_objects.rst](doc/apidoc/plotly.graph_objects.rst)
- [doc/python/builtin-colorscales.md](doc/python/builtin-colorscales.md)
- [doc/python/colorscales.md](doc/python/colorscales.md)
- [doc/python/discrete-color.md](doc/python/discrete-color.md)
- [doc/python/marker-style.md](doc/python/marker-style.md)
- [doc/python/multiple-axes.md](doc/python/multiple-axes.md)
- [doc/python/setting-graph-size.md](doc/python/setting-graph-size.md)
- [doc/python/subplots.md](doc/python/subplots.md)
- [doc/python/table.md](doc/python/table.md)

</details>



## Purpose and Scope

This page documents the styling and theming capabilities in plotly.py, covering the template system for reusable styling configurations, color scales and sequences for data representation, marker styling properties, pattern and hatching options for filling shapes, and font configuration throughout figures. These capabilities allow consistent, customizable visual presentation of graph objects.

For information about layout-level styling such as margins and backgrounds, see [Layout Configuration](#4.2). For axis-specific styling including grid lines and tick marks, see [Axes and Coordinate Systems](#4.3). For legend and colorbar styling, see [Legend and Color Bars](#4.6).

---

## Template System

### Overview

Templates in plotly.py provide a mechanism for defining and reusing default values for layout properties and trace properties across figures. Templates are stored in the `plotly.io.templates` registry and can be activated globally or applied to individual figures.

**Template Structure Diagram**

```mermaid
graph TB
    Template["Template Object"]
    
    Template --> LayoutDefaults["layout<br/>(dict)"]
    Template --> DataDefaults["data<br/>(dict of trace defaults)"]
    
    LayoutDefaults --> LayoutFont["font: dict"]
    LayoutDefaults --> LayoutColorway["colorway: list"]
    LayoutDefaults --> LayoutPaper["paper_bgcolor: str"]
    LayoutDefaults --> LayoutPlot["plot_bgcolor: str"]
    
    DataDefaults --> ScatterDefaults["scatter: list[dict]"]
    DataDefaults --> BarDefaults["bar: list[dict]"]
    DataDefaults --> OtherDefaults["<trace_type>: list[dict]"]
    
    ScatterDefaults --> MarkerDefaults["marker.colorscale"]
    ScatterDefaults --> LineDefaults["line.color"]
```

Sources: [doc/python/discrete-color.md:47](), [doc/python/colorscales.md:48]()

### Built-in Templates

Plotly.py includes several built-in templates that define complete styling configurations. By default, the `plotly` template is active, which uses the `Plasma` color scale for continuous data and the `plotly` colorway for discrete data.

| Template Name | Description |
|--------------|-------------|
| `plotly` | Default template with white background and `Plasma` colorscale |
| `plotly_white` | Clean white theme |
| `plotly_dark` | Dark background theme |
| `ggplot2` | Mimics ggplot2 styling from R |
| `seaborn` | Mimics seaborn styling |
| `simple_white` | Minimal white theme |
| `none` | No defaults applied |

Sources: [doc/python/colorscales.md:112](), [doc/python/discrete-color.md:120]()

### Template Registry and Activation

Templates are accessed through `plotly.io.templates` (aliased as `pio.templates`). The active template is set via `pio.templates.default`. Multiple templates can be combined using the `+` operator.

**Template Application Flow**

```mermaid
graph LR
    UserCode["User creates<br/>px.scatter() or<br/>go.Figure()"]
    
    UserCode --> CheckDefault["Check<br/>pio.templates.default"]
    
    CheckDefault --> ApplyLayout["Apply template.layout<br/>as defaults"]
    CheckDefault --> ApplyData["Apply template.data<br/>for trace types"]
    
    ApplyLayout --> MergeUser["Merge with user-<br/>specified properties"]
    ApplyData --> MergeUser
    
    MergeUser --> FinalFig["Final Figure<br/>with merged properties"]
```

Sources: [doc/python/colorscales.md:112](), [doc/python/discrete-color.md:120]()

---

## Color Scales for Continuous Data

### Color Scale Concepts

Color scales define a mapping from the normalized range [0, 1] to colors, used when representing continuous numerical data. They are used in `plotly.express` via `color_continuous_scale` and in `graph_objects` via `colorscale`.

**Color System Mapping**

```mermaid
graph LR
    subgraph "Natural Language Space"
        S_Name["'Viridis'"]
        S_Rev["'Viridis_r'"]
    end

    subgraph "Code Entity Space"
        PX_Colors["plotly.express.colors"]
        GO_Colors["plotly.colors"]
        
        Seq["sequential.Viridis"]
        Div["diverging.RdBu"]
        Cyc["cyclical.IceFire"]
    end

    S_Name --> PX_Colors
    S_Name --> GO_Colors
    PX_Colors --> Seq
    GO_Colors --> Div
    GO_Colors --> Cyc
```

Sources: [doc/python/colorscales.md:48-51](), [doc/python/builtin-colorscales.md:39-49]()

### Built-in Continuous Scales

Plotly provides a wide array of built-in scales accessible via `plotly.colors`.

| Category | Module | Appropriate For |
|----------|--------|-----------------|
| **Sequential** | `plotly.colors.sequential` | Progressing data (e.g., `Viridis`, `Plasma`, `Blues`) |
| **Diverging** | `plotly.colors.diverging` | Data with a midpoint (e.g., `RdBu`, `Spectral`) |
| **Cyclical** | `plotly.colors.cyclical` | Data that wraps (e.g., `IceFire`, `HSV`, `Phase`) |

Sources: [doc/python/builtin-colorscales.md:94-143]()

### Color Axes and Ranges

Continuous color is managed through several linked components:
- **Color Scales**: The mapping between [0, 1] and colors.
- **Color Ranges**: The data bounds (min/max) mapped to the scale, controlled via `range_color` (PX) or `cmin`/`cmax` (GO).
- **Color Bars**: The visual legend for the scale, configured in `layout.coloraxis.colorbar` or `marker.colorbar`.
- **Color Axes**: The mechanism to share scales across traces using `coloraxis` (e.g., `layout.coloraxis`).

Sources: [doc/python/colorscales.md:48-51]()

---

## Color Sequences for Discrete Data

### Discrete Color Assignment

Discrete color sequences (qualitative scales) are used for categorical data. Each unique category is assigned a color from the sequence.

**Discrete Color Assignment Flow**

```mermaid
graph TB
    Data["Categorical Data<br/>(Strings)"]
    
    Data --> Unique["Identify Unique Values"]
    
    Unique --> Seq["Apply Color Sequence<br/>(layout.colorway)"]
    
    Seq --> Assign["Assign Color[i] to Category[i]"]
    
    Assign --> Trace["Create Colored Traces"]
```

Sources: [doc/python/discrete-color.md:47-52]()

### Built-in Discrete Sequences

Standard sequences are available in `plotly.colors.qualitative`. The default is the `Plotly` sequence (10 colors).

| Sequence Name | Number of Colors | Use Case |
|--------------|------------------|----------|
| `Plotly` | 10 | Standard default |
| `D3` | 10 | D3.js category10 style |
| `Alphabet` | 26 | Many distinct categories |
| `Safe` | 10 | Colorblind accessible |

Sources: [doc/python/discrete-color.md:120-135]()

---

## Marker Styling

### Marker Properties and Borders

Markers support detailed styling including size, color, and border properties. Borders are controlled via the `line` attribute within the `marker` object.

**New in 6.6**: Marker borders now support dash patterns via `marker.line.dash`.

```python
# Example: Dashed Marker Borders
import plotly.graph_objects as go
fig = go.Figure(go.Scatter(
    x=[1, 2, 3], y=[4, 5, 6],
    mode="markers",
    marker=dict(
        size=25,
        line=dict(width=2, color="blue", dash="dot")
    )
))
```

Supported dash values include `'solid'`, `'dot'`, `'dash'`, `'longdash'`, `'dashdot'`, and `'longdashdot'`.

Sources: [doc/python/marker-style.md:35-52](), [doc/python/marker-style.md:110-152]()

### Opacity Levels

Opacity can be set at the trace level (affecting everything) or specifically for markers.
- `go.Scatter(opacity=0.5, ...)`: Affects markers and lines.
- `go.Scatter(marker=dict(opacity=0.5), ...)`: Affects only marker fill.

Sources: [doc/python/marker-style.md:170-224]()

---

## Pattern and Hatching

Patterns (textures) can be applied to filled areas in several trace types including `Bar`, `Pie`, `Sunburst`, `Icicle`, `Treemap`, and `Funnelarea`.

**Pattern Properties Table**

| Property | Description |
|----------|-------------|
| `shape` | Pattern type: `"/"`, `"\\"`, `"x"`, `"+"`, `"-"`, `"|"`, `"."` |
| `solidity` | Density of the pattern (0.0 to 1.0) |
| `size` | Size/spacing of the pattern elements |
| `fgcolor` | Foreground color of the pattern lines/dots |
| `bgcolor` | Background color behind the pattern |
| `fillmode` | `"overlay"` (default) or `"replace"` |

Sources: [doc/python/table.md:122-144]() (Pattern logic is shared across marker-based fills)

---

## Font Configuration

Fonts are configured via a font dictionary containing `family`, `size`, and `color`. Components like `Table` allow independent font styling for headers and cells.

```python
# Example: Table Font Styling
import plotly.graph_objects as go
fig = go.Figure(data=[go.Table(
    header=dict(
        values=['Header'],
        font=dict(color='white', size=12)
    ),
    cells=dict(
        values=[[100, 200]],
        font=dict(color='darkslategray', size=11)
    )
)])
```

Sources: [doc/python/table.md:125-140](), [doc/python/table.md:161-174]()

---

## Summary of Styling Locations

| Component | Path to Style |
|-----------|---------------|
| **Global Figure** | `layout.font`, `layout.template` |
| **Continuous Color** | `layout.coloraxis`, `trace.marker.colorscale` |
| **Discrete Color** | `layout.colorway`, `px.color_discrete_sequence` |
| **Markers** | `trace.marker`, `trace.marker.line` |
| **Text Elements** | `layout.title.font`, `layout.xaxis.tickfont` |

Sources: [doc/python/setting-graph-size.md:84-96](), [doc/python/colorscales.md:48-51](), [doc/python/discrete-color.md:47-48]()

---

# Page: Annotations, Shapes, and Images

# Annotations, Shapes, and Images

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/python/3d-axes.md](doc/python/3d-axes.md)
- [doc/python/3d-surface-plots.md](doc/python/3d-surface-plots.md)
- [doc/python/LaTeX.md](doc/python/LaTeX.md)
- [doc/python/configuration-options.md](doc/python/configuration-options.md)
- [doc/python/custom-buttons.md](doc/python/custom-buttons.md)
- [doc/python/horizontal-bar-charts.md](doc/python/horizontal-bar-charts.md)
- [doc/python/horizontal-vertical-shapes.md](doc/python/horizontal-vertical-shapes.md)
- [doc/python/images.md](doc/python/images.md)
- [doc/python/linear-fits.md](doc/python/linear-fits.md)
- [doc/python/ml-tsne-umap-projections.md](doc/python/ml-tsne-umap-projections.md)
- [doc/python/ml_apps.md](doc/python/ml_apps.md)
- [doc/python/performance.md](doc/python/performance.md)
- [doc/python/shapes.md](doc/python/shapes.md)
- [doc/python/sliders.md](doc/python/sliders.md)
- [doc/python/text-and-annotations.md](doc/python/text-and-annotations.md)

</details>



## Purpose and Scope

This document explains how to add annotations, geometric shapes, and images to Plotly figures using the low-level graph objects API. These layout-level elements enable figure decoration, highlighting regions of interest, and adding explanatory text or graphics. This page covers implementation details for `layout.annotations`, `layout.shapes`, and `layout.images`.

---

## Architectural Overview: Traces vs Layout Elements

Plotly provides two distinct approaches for adding visual elements to figures. Understanding the distinction is critical for choosing the right approach.

Title: Trace-Based vs Layout-Based Architecture
```mermaid
graph TB
    Figure["Figure Object<br/>(BaseFigure)"]
    
    subgraph "Trace-Based Approach"
        ScatterTrace["go.Scatter<br/>mode='lines' or 'text'"]
        TraceText["trace.text attribute"]
        TraceFill["trace.fill='toself'"]
    end
    
    subgraph "Layout-Based Approach"
        Shapes["layout.shapes"]
        Annotations["layout.annotations"]
        Images["layout.images"]
    end
    
    subgraph "Addition Methods"
        AddShape["fig.add_shape()"]
        AddAnnotation["fig.add_annotation()"]
        AddImage["fig.add_layout_image()"]
        AddHline["fig.add_hline()"]
        AddVline["fig.add_vline()"]
        AddHrect["fig.add_hrect()"]
        AddVrect["fig.add_vrect()"]
    end
    
    Figure --> ScatterTrace
    Figure --> Shapes
    Figure --> Annotations
    Figure --> Images
    
    AddShape --> Shapes
    AddAnnotation --> Annotations
    AddImage --> Images
    AddHline --> Shapes
    AddVline --> Shapes
    AddHrect --> Shapes
    AddVrect --> Shapes
```

**Key Differences Between Approaches**

| Feature | Trace-Based (Scatter) | Layout-Based (Shapes/Annotations) |
|---------|----------------------|-----------------------------------|
| Hover labels | ✓ Supported | ✗ Not supported |
| Legend entries | ✓ Supported | ✓ Supported (shapes only, v5.16+) |
| Positioning in 2D cartesian | ✓ Data coordinates only | ✓ Data, paper, domain coordinates |
| Positioning in 3D/geo/polar | ✓ Supported | Limited or not supported |
| Mouse-driven drawing | ✗ Not supported | ✓ Supported (shapes only) |

Sources: [doc/python/shapes.md:36-49](), [doc/python/text-and-annotations.md:36-46]()

---

## Shapes System

### Shape Types and Construction

Plotly supports four fundamental shape types, each defined via `layout.shapes` or added using `fig.add_shape()`.

Title: Shape Attribute Hierarchy
```mermaid
graph LR
    subgraph "Shape Types"
        Line["type='line'<br/>x0, y0, x1, y1"]
        Rect["type='rect'<br/>x0, y0, x1, y1"]
        Circle["type='circle'<br/>x0, y0, x1, y1"]
        Path["type='path'<br/>path (SVG string)"]
    end
    
    subgraph "Positioning Attributes"
        X0["x0, x1"]
        Y0["y0, y1"]
        XRef["xref (x, paper, x domain)"]
        YRef["yref (y, paper, y domain)"]
        X0Shift["x0shift, x1shift"]
        Y0Shift["y0shift, y1shift"]
    end
    
    subgraph "Styling Attributes"
        LineAttr["line (color, width, dash)"]
        FillColor["fillcolor"]
        Opacity["opacity"]
        Layer["layer (below, above)"]
    end
    
    Line --> X0
    Rect --> X0
    Circle --> X0
    Path --> XRef
    
    X0 --> XRef
    Y0 --> YRef
    
    XRef --> LineAttr
    YRef --> FillColor
```

Sources: [doc/python/shapes.md:36-49](), [doc/python/shapes.md:111-131]()

### Coordinate Reference Systems for Shapes

Shapes support multiple coordinate reference systems specified via `xref` and `yref` attributes:

| Reference Value | Description | Use Case |
|----------------|-------------|----------|
| `"x"`, `"y"` | Data coordinates on axes | Position shapes relative to data |
| `"paper"` | Normalized coordinates (0-1) | Position shapes relative to plot area |
| `"x domain"`, `"y domain"` | Normalized coordinates relative to axis domain | Position shapes relative to axis position |

**Example: Line positioned in data coordinates**
```python
# This creates a line from (x0=1, y0=0) to (x1=1, y1=2) in data coordinates
fig.add_shape(type="line", x0=1, y0=0, x1=1, y1=2, xref="x", yref="y")
```

Sources: [doc/python/shapes.md:135-173]()

### Helper Methods for Common Shapes

Four convenience methods simplify adding horizontal and vertical lines and rectangles that span an entire plot. These methods were introduced in Plotly 4.12.

Title: Horizontal and Vertical Shape Helpers
```mermaid
graph TB
    subgraph "Helper Methods"
        AddHline["fig.add_hline(y=value)"]
        AddVline["fig.add_vline(x=value)"]
        AddHrect["fig.add_hrect(y0=min, y1=max)"]
        AddVrect["fig.add_vrect(x0=min, x1=max)"]
    end
    
    subgraph "Implementation"
        ShapeDict["layout.shapes list"]
    end
    
    AddHline -->|"xref='paper', yref='y'"| ShapeDict
    AddVline -->|"xref='x', yref='paper'"| ShapeDict
    AddHrect -->|"xref='paper', yref='y'"| ShapeDict
    AddVrect -->|"xref='x', yref='paper'"| ShapeDict
```

Sources: [doc/python/horizontal-vertical-shapes.md:35-68]()

### Interactive Shape Drawing

Plotly supports user-driven shape creation via `dragmode` configuration and modebar buttons.

**Available Drag Modes for Shape Drawing:**
- `drawline`, `drawopenpath`, `drawclosedpath`, `drawcircle`, `drawrect`

**Shape Drawing Workflow:**

Title: Interactive Shape Drawing Logic
```mermaid
sequenceDiagram
    participant User
    participant Figure
    participant Dragmode["layout.dragmode"]
    participant NewShape["layout.newshape"]
    participant Shapes["layout.shapes"]
    
    User->>Figure: Set dragmode='drawrect'
    Figure->>Dragmode: Activate drawing mode
    User->>Figure: Click and drag on plot
    Figure->>NewShape: Apply style from newshape
    Figure->>Shapes: Append new shape dict
```

Sources: [doc/python/configuration-options.md:211-212](), [doc/python/horizontal-vertical-shapes.md:179-181]()

### Shape Labels

Shapes can display text labels (introduced in v5.14). The `label` attribute is now the recommended way to add text to shapes instead of separate annotations.

**Label Attributes:**
- `label.text`: Label content
- `label.textposition`: Position (e.g., `"top center"`, `"end"`)
- `label.font`: Font styling (color, size, family)

Sources: [doc/python/horizontal-vertical-shapes.md:144-175]()

---

## Annotations System

### Annotation Types and Positioning

Annotations are text elements with optional arrows, added via `fig.add_annotation()` or directly to `layout.annotations`.

Title: Annotation Entity Space
```mermaid
graph TB
    subgraph "Annotation Creation"
        AddAnnotation["fig.add_annotation()"]
        LayoutAnnotations["layout.annotations list"]
    end
    
    subgraph "Core Attributes"
        Text["text: str"]
        X["x, y: coordinates"]
        XRef["xref, yref: coordinate system"]
    end
    
    subgraph "Arrow Attributes"
        ShowArrow["showarrow: bool"]
        ArrowHead["arrowhead: int"]
        AxAy["ax, ay: tail offset (pixels)"]
    end
    
    AddAnnotation --> LayoutAnnotations
    LayoutAnnotations --> Text
    Text --> X
    X --> XRef
    XRef --> ShowArrow
    ShowArrow --> AxAy
```

Sources: [doc/python/text-and-annotations.md:176-208]()

### 3D Annotations

For 3D plots, annotations are specified within `layout.scene.annotations`. They require `x`, `y`, and `z` coordinates.

Sources: [doc/python/3d-axes.md:38-40](), [doc/python/text-and-annotations.md:39-43]()

### LaTeX Support

Figure titles, axis labels, and annotations accept LaTeX directives for rendering mathematical formulas when the string is surrounded by dollar signs `$ ... $`. This is handled by the MathJax library.

Sources: [doc/python/LaTeX.md:36-49]()

---

## Images System

### Layout Images

Images are added to figures via `layout.images` or `fig.add_layout_image()`. They can serve as background images, watermarks, or logos.

**Core Image Attributes:**
- `source`: URL string or PIL Image object.
- `xref`, `yref`: Coordinate system (`"paper"` or `"x"`/`"y"`).
- `sizex`, `sizey`: Image dimensions in units of the reference system.
- `sizing`: Scaling mode (`"fill"`, `"stretch"`, `"contain"`).
- `layer`: Rendering order (`"below"` or `"above"`).

Sources: [doc/python/images.md:36-69]()

---

## Performance Considerations

### WebGL vs SVG

Plotly renders figures using either SVG (vector) or WebGL (raster).
- **SVG**: Used for standard shapes, annotations, and most trace types. Supports high-quality vector export.
- **WebGL**: Used for high-performance traces like `scattergl` or 3D plots. WebGL traces have a limit of approximately 8 contexts per page.

Sources: [doc/python/performance.md:126-144]()

### Data Encoding

For high-performance rendering of large datasets, Plotly.py version 6+ supports base64 encoding of NumPy and NumPy-convertible arrays (pandas/Polars series). This significantly improves the speed of passing data to Plotly.js.

Sources: [doc/python/performance.md:49-79]()

---

## Implementation Reference

| Component | File Path | Class/Function |
|-----------|-----------|----------------|
| Figure Base | `plotly/basedatatypes.py` | `BaseFigure` |
| Shape Helpers | `plotly/basedatatypes.py` | `add_hline`, `add_vrect` |
| Trace Objects | `plotly/graph_objects/__init__.py` | `Scatter`, `Bar` |
| Layout Image | `doc/python/images.md` | `fig.add_layout_image` |

Sources: [doc/python/shapes.md:42](), [doc/python/images.md:41-43]()

---

# Page: Legend and Color Bars

# Legend and Color Bars

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/python/animations.md](doc/python/animations.md)
- [doc/python/builtin-colorscales.md](doc/python/builtin-colorscales.md)
- [doc/python/candlestick-charts.md](doc/python/candlestick-charts.md)
- [doc/python/colorscales.md](doc/python/colorscales.md)
- [doc/python/discrete-color.md](doc/python/discrete-color.md)
- [doc/python/figure-labels.md](doc/python/figure-labels.md)
- [doc/python/figure-structure.md](doc/python/figure-structure.md)
- [doc/python/interactive-html-export.md](doc/python/interactive-html-export.md)
- [doc/python/legend.md](doc/python/legend.md)
- [doc/python/marker-style.md](doc/python/marker-style.md)
- [doc/python/multiple-axes.md](doc/python/multiple-axes.md)
- [doc/python/orca-management.md](doc/python/orca-management.md)
- [doc/python/plot-data-from-csv.md](doc/python/plot-data-from-csv.md)
- [doc/python/plotly-express.md](doc/python/plotly-express.md)
- [doc/python/sankey-diagram.md](doc/python/sankey-diagram.md)
- [doc/python/setting-graph-size.md](doc/python/setting-graph-size.md)
- [doc/python/static-image-export.md](doc/python/static-image-export.md)
- [doc/python/static-image-generation-migration.md](doc/python/static-image-generation-migration.md)
- [doc/python/styling-plotly-express.md](doc/python/styling-plotly-express.md)
- [doc/python/subplots.md](doc/python/subplots.md)
- [doc/python/table.md](doc/python/table.md)

</details>



## Purpose and Scope

This document covers the configuration and customization of legends and color bars in plotly.py figures. Legends display symbolic representations of traces and shapes, while color bars display continuous color scale mappings. Both are essential components for making figures interpretable.

For information about discrete color sequences and their configuration, see [Styling and Theming](#4.4). For details on continuous color scales themselves (as opposed to their display in color bars), see [Styling and Theming](#4.4).

## Overview: Legends vs Color Bars

Legends and color bars serve complementary but distinct purposes in plotly figures:

```mermaid
graph TB
    subgraph "Legend System"
        Trace1["Scatter Trace<br/>name='Series A'"]
        Trace2["Bar Trace<br/>name='Series B'"]
        Shape1["Shape<br/>showlegend=True"]
        Legend["layout.legend<br/>Shows discrete items"]
    end
    
    subgraph "Color Bar System"
        Trace3["Heatmap Trace<br/>colorscale='Viridis'"]
        Trace4["Scatter Trace<br/>marker.color=values"]
        ColorAxis["layout.coloraxis<br/>or trace.marker.coloraxis"]
        ColorBar["Color Bar<br/>Shows continuous scale"]
    end
    
    Trace1 -->|showlegend=True| Legend
    Trace2 -->|showlegend=True| Legend
    Shape1 -->|showlegend=True| Legend
    
    Trace3 -->|coloraxis='coloraxis'| ColorAxis
    Trace4 -->|marker.coloraxis='coloraxis'| ColorAxis
    ColorAxis -->|colorbar settings| ColorBar
```

**Diagram: Legend and Color Bar Systems**

Sources: [doc/python/legend.md:36-42](), [doc/python/colorscales.md:46-52]()

## Legend Fundamentals

### Trace-Legend Association

Most trace types can be associated with a legend item. The association is controlled by the `showlegend` attribute, and the trace's `name` attribute provides the text displayed in the legend. Traces of type `pie` and `funnelarea` are exceptions where every distinct color gets a separate legend item.

```mermaid
graph LR
    subgraph "Trace Configuration"
        TraceName["trace.name<br/>'My Data'"]
        ShowLegend["trace.showlegend<br/>True/False"]
        LegendGroup["trace.legendgroup<br/>'group1'"]
        LegendRank["trace.legendrank<br/>1000 default"]
    end
    
    subgraph "Legend Display"
        LegendItem["Legend Item<br/>Click to show/hide"]
        LegendTitle["Legend Title<br/>layout.legend.title"]
        LegendPosition["Position<br/>layout.legend.x/y"]
    end
    
    TraceName --> LegendItem
    ShowLegend -->|if True| LegendItem
    LegendGroup -->|groups items| LegendItem
    LegendRank -->|controls order| LegendItem
    
    LegendItem --> LegendPosition
    LegendTitle --> LegendPosition
```

**Diagram: Trace to Legend Mapping**

The `legendgroup` attribute groups multiple traces together, making them show/hide as a unit when the legend item is clicked. The `legendrank` attribute controls the display order, with lower ranks appearing first.

Sources: [doc/python/legend.md:36-42](), [doc/python/legend.md:127-155]()

### Global Legend Visibility

The `layout.showlegend` attribute controls whether the legend appears at all. By default, the legend is displayed on charts with multiple traces.

Sources: [doc/python/legend.md:157-169]()

## Legend Positioning and Layout

### Coordinate System

Legends are positioned using a combination of anchor points and coordinates:

| Attribute | Description | Default |
|-----------|-------------|---------|
| `layout.legend.x` | X position (0-1 in paper coords, or px with xref) | 1.02 |
| `layout.legend.y` | Y position (0-1 in paper coords, or px with yref) | 1 |
| `layout.legend.xanchor` | Which part of legend aligns to x ('left', 'center', 'right', 'auto') | 'left' |
| `layout.legend.yanchor` | Which part of legend aligns to y ('top', 'middle', 'bottom', 'auto') | 'auto' |
| `layout.legend.xref` | Reference for x position ('container' or 'paper') | 'paper' |
| `layout.legend.yref` | Reference for y position ('container' or 'paper') | 'paper' |

When `xref='paper'` (default), the legend is positioned relative to the plotting area. When `xref='container'`, it is positioned relative to the entire figure container, and margins automatically expand to prevent overlap if `automargin=True` is set.

Sources: [doc/python/legend.md:172-191](), [doc/python/legend.md:799-833]()

### Orientation and Sizing

```mermaid
graph TB
    subgraph "Vertical Legend Default"
        V1["Item 1"]
        V2["Item 2"]
        V3["Item 3"]
        V1 --> V2 --> V3
    end
    
    subgraph "Horizontal Legend"
        H1["Item 1"]
        H2["Item 2"]
        H3["Item 3"]
        H1 -.-> H2 -.-> H3
    end
    
    OrientationAttr["layout.legend.orientation<br/>'v' or 'h'"]
    EntryWidthAttr["layout.legend.entrywidth<br/>pixels or fraction"]
    MaxHeightAttr["layout.legend.maxheight<br/>ratio or pixels"]
    
    OrientationAttr -->|'v'| V1
    OrientationAttr -->|'h'| H1
    EntryWidthAttr --> H1
    MaxHeightAttr --> V1
```

**Diagram: Legend Orientation Options**

Key sizing attributes:
- `layout.legend.orientation`: `'v'` (vertical, default) or `'h'` (horizontal).
- `layout.legend.entrywidth`: Width of entries in horizontal legends.
- `layout.legend.maxheight`: Maximum height as ratio (≤1) or pixels (>1).

Sources: [doc/python/legend.md:210-230](), [doc/python/legend.md:232-255](), [doc/python/legend.md:257-295]()

## Legend Styling

### Visual Attributes

Complete list of styling attributes:
- `layout.legend.font`: Dict with `family`, `size`, `color` for legend text.
- `layout.legend.title`: Dict with `text` and `font` for legend title.
- `layout.legend.bgcolor`: Background color (CSS color string).
- `layout.legend.bordercolor`: Border color.
- `layout.legend.borderwidth`: Border width in pixels.
- `layout.legend.indentation`: Indentation for legend entries in pixels.
- `layout.legend.itemsizing`: `'trace'` (default) or `'constant'` to keep symbols constant size regardless of trace styling.

Sources: [doc/python/legend.md:297-327](), [doc/python/legend.md:589-623]()

## Legend Item Management

### Ordering and Ranking

Legend items appear in a specific order determined by:

1. **Trace/Shape Order**: By default, items appear in the order traces/shapes are added to the figure.
2. **Legend Rank**: The `legendrank` attribute (default 1000) overrides default ordering. Lower ranks appear first.
3. **Shape Positioning**: Shapes configured to appear in a legend are displayed after all traces by default.

Sources: [doc/python/legend.md:87-102](), [doc/python/legend.md:127-155]()

### Legend Grouping

The `legendgroup` attribute groups traces together. Clicking any grouped item toggles all items in that group. The `legendgrouptitle` can add a title to each group.

```mermaid
graph TB
    subgraph "Trace Configuration"
        T1["Trace 1<br/>legendgroup='A'<br/>legendgrouptitle='Group A'"]
        T2["Trace 2<br/>legendgroup='A'"]
        T3["Trace 3<br/>legendgroup='B'<br/>legendgrouptitle='Group B'"]
        T4["Trace 4<br/>legendgroup='B'"]
    end
    
    subgraph "Legend Display"
        GA["Group A Title"]
        I1["● Trace 1"]
        I2["● Trace 2"]
        GB["Group B Title"]
        I3["■ Trace 3"]
        I4["■ Trace 4"]
    end
    
    T1 --> GA
    T1 --> I1
    T2 --> I2
    T3 --> GB
    T3 --> I3
    T4 --> I4
    
    GroupClick["layout.legend.groupclick<br/>'togglegroup' or 'toggleitem'"]
    GroupClick -.controls.-> I1
```

**Diagram: Legend Group Structure**

The `layout.legend.groupclick` attribute controls click behavior:
- `'togglegroup'` (default): Click any item to toggle entire group.
- `'toggleitem'`: Click to toggle only that specific item.

Sources: [doc/python/legend.md:488-538](), [doc/python/legend.md:625-678]()

## Multiple Legends

Since version 5.15, plotly.py supports multiple legends in a single figure. Each legend is configured separately in the layout (e.g., `legend`, `legend2`, `legend3`).

```mermaid
graph TB
    subgraph "Traces"
        T1["Trace 1<br/>legend='legend'"]
        T2["Trace 2<br/>legend='legend'"]
        T3["Trace 3<br/>legend='legend2'"]
        T4["Trace 4<br/>legend='legend2'"]
    end
    
    subgraph "Layout Configuration"
        L1["layout.legend<br/>title, position, style"]
        L2["layout.legend2<br/>title, position, style"]
    end
    
    subgraph "Rendered Figure"
        Legend1["Legend 1<br/>Items for T1, T2"]
        Legend2["Legend 2<br/>Items for T3, T4"]
    end
    
    T1 --> L1
    T2 --> L1
    T3 --> L2
    T4 --> L2
    
    L1 --> Legend1
    L2 --> Legend2
```

**Diagram: Multiple Legend System**

Sources: [doc/python/legend.md:725-797]()

## Color Axes and Color Bars

### Color Axis Concept

Color axes connect color scales, color ranges, and color bars to trace data. 

- **color scales**: mapping between 0 to 1 and a color domain.
- **color ranges**: minimum to maximum range of data (e.g., `cmin`/`cmax`).
- **color bars**: visible representations of the color range and scale.
- **color axes**: attributes that link these components to a trace (shared via `layout.coloraxis` or local to trace).

Sources: [doc/python/colorscales.md:46-52]()

### Local vs Shared Color Axes

**Local color axis**: Configured within the trace (e.g., `marker.colorscale`, `marker.colorbar`). Each trace has independent color mapping.
**Shared color axis**: Multiple traces reference the same axis via `trace.coloraxis='coloraxis'`. Configured in `layout.coloraxis`.

Sources: [doc/python/colorscales.md:46-52](), [doc/python/legend.md:681-723]()

### Color Bar Configuration

Key color bar attributes:

| Attribute | Description |
|-----------|-------------|
| `title` | Dict with `text` and `font` for color bar title |
| `orientation` | `'v'` (vertical, default) or `'h'` (horizontal) |
| `x`, `y` | Position (0-1 in paper/container coordinates) |
| `len` | Length as fraction or pixels |
| `thickness` | Thickness in pixels |
| `tickvals`, `ticktext` | Custom tick positions and labels |

Sources: [doc/python/colorscales.md:46-52]()

## Configuration Patterns

### Using Plotly Express

Plotly Express automatically labels axes and legends based on DataFrame column names. The `labels` argument can override these:

```python
import plotly.express as px
df = px.data.tips()
fig = px.scatter(df, x="total_bill", y="tip", color="sex",
                 labels={"sex": "Gender"})
```

Sources: [doc/python/legend.md:45-60](), [doc/python/figure-labels.md:37-66]()

### Using Graph Objects

Manual control over legend entries via the `name` attribute of traces:

```python
import plotly.graph_objects as go
fig = go.Figure()
fig.add_trace(go.Scatter(x=[1, 2], y=[1, 2], name="Trace 1"))
fig.update_layout(legend_title_text="My Legend")
```

Sources: [doc/python/figure-labels.md:125-174](), [doc/python/legend.md:87-98]()

## Code Entities Reference

### Key Layout Attributes
- `layout.legend`: Main legend configuration.
- `layout.coloraxis`: Shared color axis configuration.
- `layout.showlegend`: Boolean visibility toggle.

### Key Trace Attributes
- `trace.showlegend`: Boolean visibility for specific trace.
- `trace.name`: Text label in legend.
- `trace.legendgroup`: String identifier for interaction grouping.
- `trace.legendrank`: Integer for ordering priority.
- `trace.marker.colorbar`: Color bar configuration for local color axes.

Sources: [doc/python/legend.md:1-838](), [doc/python/colorscales.md:1-600](), [doc/python/figure-labels.md:1-200]()

---

# Page: Figure Factories and Utilities

# Figure Factories and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codegen/compatibility.py](codegen/compatibility.py)
- [doc/apidoc/plotly.figure_factory.rst](doc/apidoc/plotly.figure_factory.rst)
- [doc/python/hexbin-mapbox.md](doc/python/hexbin-mapbox.md)
- [plotly/figure_factory/_2d_density.py](plotly/figure_factory/_2d_density.py)
- [plotly/figure_factory/__init__.py](plotly/figure_factory/__init__.py)
- [plotly/figure_factory/_annotated_heatmap.py](plotly/figure_factory/_annotated_heatmap.py)
- [plotly/figure_factory/_bullet.py](plotly/figure_factory/_bullet.py)
- [plotly/figure_factory/_candlestick.py](plotly/figure_factory/_candlestick.py)
- [plotly/figure_factory/_dendrogram.py](plotly/figure_factory/_dendrogram.py)
- [plotly/figure_factory/_distplot.py](plotly/figure_factory/_distplot.py)
- [plotly/figure_factory/_facet_grid.py](plotly/figure_factory/_facet_grid.py)
- [plotly/figure_factory/_gantt.py](plotly/figure_factory/_gantt.py)
- [plotly/figure_factory/_hexbin_map.py](plotly/figure_factory/_hexbin_map.py)
- [plotly/figure_factory/_ohlc.py](plotly/figure_factory/_ohlc.py)
- [plotly/figure_factory/_quiver.py](plotly/figure_factory/_quiver.py)
- [plotly/figure_factory/_scatterplot.py](plotly/figure_factory/_scatterplot.py)
- [plotly/figure_factory/_streamline.py](plotly/figure_factory/_streamline.py)
- [plotly/figure_factory/_table.py](plotly/figure_factory/_table.py)
- [plotly/figure_factory/_ternary_contour.py](plotly/figure_factory/_ternary_contour.py)
- [plotly/figure_factory/_trisurf.py](plotly/figure_factory/_trisurf.py)
- [plotly/figure_factory/_violin.py](plotly/figure_factory/_violin.py)
- [plotly/figure_factory/utils.py](plotly/figure_factory/utils.py)
- [plotly/graph_objs/_deprecations.py](plotly/graph_objs/_deprecations.py)
- [plotly/tools.py](plotly/tools.py)
- [tests/test_core/test_graph_objs/test_figure_properties.py](tests/test_core/test_graph_objs/test_figure_properties.py)
- [tests/test_optional/test_figure_factory/test_figure_factory.py](tests/test_optional/test_figure_factory/test_figure_factory.py)

</details>



## Overview

This page documents the `plotly.figure_factory` and `plotly.tools` modules, which provide specialized chart creation functions and utility helpers. While many functions in these modules have been superseded by modern APIs like **Plotly Express**, they remain essential for specific scientific and statistical visualizations such as dendrograms, quiver plots, and trisurf plots.

The `plotly.figure_factory` module contains functions that create complex figures with specialized visualizations not directly available through standard trace types by combining multiple `graph_objects`. The `plotly.tools` module contains utility functions for figure manipulation, legacy subplot creation, and conversion operations.

---

## Deprecation Status and Migration

Most figure factory functions and tools utilities are deprecated as of plotly.py 5.5.0. The deprecation represents a consolidation around `plotly.express` as the primary high-level API and `plotly.subplots` for subplot creation.

### Deprecation Timeline

```mermaid
graph TB
    subgraph "Deprecated APIs"
        FFGantt["ff.create_gantt()"]
        FFHeatmap["ff.create_annotated_heatmap()"]
        FFBullet["ff.create_bullet()"]
        ToolsMS["tools.make_subplots()"]
        ToolsGS["tools.get_subplots()"]
        ToolsFF["tools.FigureFactory class"]
    end
    
    subgraph "Modern Replacements"
        PXTimeline["px.timeline()"]
        PXImshow["px.imshow() with text_auto"]
        GOIndicator["go.Indicator"]
        SubplotsMS["plotly.subplots.make_subplots()"]
        FFDirect["plotly.figure_factory.* direct import"]
    end
    
    FFGantt -->|"Replaced by"| PXTimeline
    FFHeatmap -->|"Replaced by"| PXImshow
    FFBullet -->|"Replaced by"| GOIndicator
    ToolsMS -->|"Moved to"| SubplotsMS
    ToolsGS -->|"Replaced by"| SubplotsMS
    ToolsFF -->|"Use instead"| FFDirect
```

**Sources:** [plotly/tools.py:159-161](), [plotly/tools.py:453-458](), [plotly/figure_factory/_bullet.py:198-199](), [plotly/figure_factory/_annotated_heatmap.py:60-61]()

### Migration Examples

| Feature | Old (Deprecated) | New (Modern) |
| :--- | :--- | :--- |
| **Subplots** | `tools.make_subplots()` | `plotly.subplots.make_subplots()` |
| **Gantt** | `ff.create_gantt()` | `px.timeline()` |
| **Heatmap** | `ff.create_annotated_heatmap()` | `px.imshow(text_auto=True)` |
| **Bullet** | `ff.create_bullet()` | `go.Indicator` |

**Sources:** [plotly/tools.py:453-458](), [plotly/figure_factory/_bullet.py:198-199](), [plotly/figure_factory/_annotated_heatmap.py:60-61]()

---

## Figure Factory Module

The `plotly.figure_factory` module generates fully-configured `plotly.graph_objects.Figure` instances. Unlike standard traces, these factories often perform complex data pre-processing (e.g., Kernel Density Estimation for distplots or Delaunay triangulation for trisurf).

### Data Flow in Figure Factories

```mermaid
graph LR
    InputData["Input Data (List/NP/PD)"] --> Validator["ff.utils Validation"]
    Validator --> Logic["Internal Factory Logic (_violin.py, _dendrogram.py, etc)"]
    Logic --> Subplots["plotly.subplots.make_subplots()"]
    Subplots --> TraceGen["Trace Generation (go.Scatter, go.Bar, etc)"]
    TraceGen --> FinalFig["go.Figure"]
```

**Sources:** [plotly/figure_factory/_violin.py:227-239](), [plotly/figure_factory/_bullet.py:35-41](), [plotly/figure_factory/_facet_grid.py:204-212]()

### Active Figure Factory Functions

| Function | Implementation File | Key Features |
| :--- | :--- | :--- |
| `create_distplot` | `_distplot.py` | Combines histogram, KDE, and rug plots. [plotly/figure_factory/__init__.py:19]() |
| `create_dendrogram` | `_dendrogram.py` | Thin wrapper around `scipy.cluster.hierarchy`. [plotly/figure_factory/_dendrogram.py:13-25]() |
| `create_quiver` | `_quiver.py` | Generates 2D arrow fields. [plotly/figure_factory/__init__.py:23]() |
| `create_trisurf` | `_trisurf.py` | Triangulated surface plots for irregular grids. [plotly/figure_factory/__init__.py:27]() |
| `create_violin` | `_violin.py` | Statistical distribution with KDE and box plot. [plotly/figure_factory/_violin.py:157-193]() |
| `create_hexbin_mapbox` | `_hexbin_map.py` | Spatial aggregation for Mapbox. [plotly/figure_factory/__init__.py:34]() |

### Statistical Logic: The Violin Factory
The `create_violin` factory illustrates the complexity of these modules. It calculates summary statistics (min, max, quartiles) and performs Kernel Density Estimation (KDE) using `scipy.stats.gaussian_kde` before constructing the visual traces.

**Logic Flow:**
1.  **Calculate Stats:** Computes `q1`, `q2`, `q3`, and whiskers. [plotly/figure_factory/_violin.py:13-38]()
2.  **KDE Estimation:** Evaluates the PDF at 100 points over the data interval. [plotly/figure_factory/_violin.py:171-176]()
3.  **Trace Assembly:** Creates two "half-violins" using `go.Scatter` with `fill='tonextx'`. [plotly/figure_factory/_violin.py:41-61]()

---

## Tools Module Utilities

The `plotly.tools` module serves as a collection of utilities for figure manipulation and legacy support.

### Core Utilities

#### Matplotlib Conversion (`mpl_to_plotly`)
Converts a Matplotlib figure into a Plotly figure dictionary. It uses `mplexporter` to crawl the MPL figure object and a `PlotlyRenderer` to generate the JSON structure.

**Location:** [plotly/tools.py:59-111]()

#### Subplot Management (Legacy)
- `make_subplots()`: Now a wrapper that emits a warning and calls `plotly.subplots.make_subplots`. [plotly/tools.py:453-468]()
- `get_subplots()`: A legacy function for grid generation, deprecated in favor of `make_subplots`. [plotly/tools.py:159-161]()

### Data Processing Utilities
- `_replace_newline()`: Recursively searches dictionaries and lists to replace `\n` with `<br>` for Plotly's HTML-based text rendering. [plotly/tools.py:495-521]()
- `return_figure_from_figure_or_data()`: A normalization utility that ensures various inputs (dicts, lists, Figures) are returned as a standard figure dictionary. [plotly/tools.py:523-564]()

---

## Constants and Configuration

`plotly.tools` defines global constants used across the library for styling and validation.

### Color and Scale Constants
- **DEFAULT_PLOTLY_COLORS**: The standard 10-color cycle (D3 category10). [plotly/tools.py:17-28]()
- **PLOTLY_SCALES**: A dictionary of standard colorscales including `Viridis`, `Jet`, and `RdBu`. [plotly/tools.py:32-50]()

### Validation Constants
- **REQUIRED_GANTT_KEYS**: `["Task", "Start", "Finish"]`. [plotly/tools.py:31]()
- **DIAG_CHOICES**: Valid diagonal types for scatter matrices: `["scatter", "histogram", "box"]`. [plotly/tools.py:571]()

---

## Internal Figure Factory Helpers (`ff.utils`)

The `plotly.figure_factory.utils` module provides shared logic for data validation and coordinate manipulation.

| Function | Purpose |
| :--- | :--- |
| `validate_dataframe` | Ensures columns contain uniform types (all numbers or all strings). [plotly/figure_factory/utils.py:38-64]() |
| `endpts_to_intervals` | Converts a list of numbers into mathematical intervals (e.g., `[1, 6]` to `[[-inf, 1], [1, 6], [6, inf]]`). [plotly/figure_factory/utils.py:113-163]() |
| `annotation_dict_for_label` | Generates complex annotation dictionaries for subplot labeling. [plotly/figure_factory/utils.py:166-215]() |

**Sources:** [plotly/figure_factory/utils.py:1-215]()

---

## Implementation Reference: The FigureFactory Class

The `FigureFactory` class in `plotly.tools` is a legacy static-method wrapper. It is essentially a redirection layer that maps old calls to the new `plotly.figure_factory` module while emitting deprecation warnings.

```mermaid
classDiagram
    class FigureFactory {
        +create_2D_density()
        +create_annotated_heatmap()
        +create_candlestick()
        +create_dendrogram()
        +create_distplot()
        +create_gantt()
        +create_table()
    }
    class FF_Module {
        <<module>>
        create_2d_density()
        create_annotated_heatmap()
        create_dendrogram()
    }
    FigureFactory ..> FF_Module : redirects with warning
```

**Sources:** [plotly/tools.py:576-684]()

---

# Page: Rendering and Output

# Rendering and Output

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plotly/io/_base_renderers.py](plotly/io/_base_renderers.py)
- [plotly/io/_html.py](plotly/io/_html.py)
- [plotly/io/_renderers.py](plotly/io/_renderers.py)
- [plotly/offline/__init__.py](plotly/offline/__init__.py)
- [plotly/offline/offline.py](plotly/offline/offline.py)
- [tests/test_core/test_offline/test_offline.py](tests/test_core/test_offline/test_offline.py)
- [tests/test_io/test_html.py](tests/test_io/test_html.py)
- [tests/test_io/test_renderers.py](tests/test_io/test_renderers.py)

</details>



This document explains how figures are rendered and exported to various formats in the `plotly.py` library. It covers the rendering system architecture managed by `plotly.io`, output formats, and the mechanisms for displaying figures in different environments such as Jupyter notebooks, browsers, and static files.

For information about creating figures using the high-level Plotly Express API, see [High-Level API: Plotly Express](#3). For details on customizing figures with the low-level Graph Objects API, see [Low-Level API: Graph Objects](#4).

## Overview of the Rendering System

The `plotly.py` rendering system converts figure objects into visual representations. It uses a flexible architecture that supports multiple output formats and display contexts by transforming internal figure dictionaries into environment-specific bundles.

The rendering process involves:
1. Converting a figure object to a standardized dictionary format via `validate_coerce_fig_to_dict` [plotly/io/_renderers.py:29-29]().
2. Selecting an appropriate renderer from the `RenderersConfig` singleton [plotly/io/_renderers.py:65-75]().
3. Using the selected renderer to transform the figure dictionary into a MIME bundle or external output.

Sources: [plotly/io/_renderers.py:65-110](), [plotly/io/_base_renderers.py:24-60]()

## Renderer Architecture

The system is built around a hierarchy of renderer classes defined in `plotly.io._base_renderers`.

```mermaid
classDiagram
    class BaseRenderer {
        +activate()
    }
    
    class MimetypeRenderer {
        +to_mimebundle(fig_dict)
    }
    
    class ExternalRenderer {
        +render(fig_dict)
    }
    
    BaseRenderer <|-- MimetypeRenderer
    BaseRenderer <|-- ExternalRenderer
    
    MimetypeRenderer <|-- JsonRenderer
    MimetypeRenderer <|-- PlotlyRenderer
    MimetypeRenderer <|-- ImageRenderer
    MimetypeRenderer <|-- NotebookRenderer
    
    ImageRenderer <|-- PngRenderer
    ImageRenderer <|-- SvgRenderer
    ImageRenderer <|-- PdfRenderer
    
    ExternalRenderer <|-- BrowserRenderer
```

**Diagram: Renderer Class Hierarchy**

Sources: [plotly/io/_base_renderers.py:24-227](), [plotly/io/_base_renderers.py:608-622]()

### Key Renderer Types

1.  **`MimetypeRenderer`**: Produces a dictionary of MIME types and data (MIME bundle) for inline display in IPython/Jupyter [plotly/io/_base_renderers.py:52-60]().
    *   **`JsonRenderer`**: Outputs `application/json` for JupyterLab/VSCode [plotly/io/_base_renderers.py:61-71]().
    *   **`PlotlyRenderer`**: Outputs `application/vnd.plotly.v1+json` for specialized Plotly viewers [plotly/io/_base_renderers.py:75-95]().
    *   **`ImageRenderer`**: Base for static formats like `PngRenderer` (`image/png`) and `PdfRenderer` (`application/pdf`) [plotly/io/_base_renderers.py:99-139]().
2.  **`ExternalRenderer`**: Handles display outside the execution environment [plotly/io/_base_renderers.py:608-615]().
    *   **`BrowserRenderer`**: Opens a temporary HTML file in a web browser using the `webbrowser` module [plotly/io/_base_renderers.py:681-729]().

Sources: [plotly/io/_base_renderers.py:52-139](), [plotly/io/_base_renderers.py:608-729]()

## Renderer Configuration and Selection

The `RenderersConfig` class manages active renderers. It is accessible via `plotly.io.renderers`.

```mermaid
flowchart TD
    subgraph "Code Entity Space"
        RC["RenderersConfig (Singleton)"]
        DR["_default_renderers (List)"]
        AMB["_activate_pending_renderers()"]
    end

    subgraph "Natural Language Space"
        Show["pio.show(fig)"]
        Env["Environment Detection"]
    end

    Show --> Env
    Env --> RC
    RC --> DR
    DR --> AMB
    AMB --> Out["Visual Output"]
```

**Diagram: Renderer Selection Logic**

Sources: [plotly/io/_renderers.py:65-220](), [plotly/io/_renderers.py:483-577]()

### Setting the Default Renderer
Users can set `pio.renderers.default` to a string. Multiple renderers can be combined using the `+` operator (e.g., `'notebook+pdf'`) [plotly/io/_renderers.py:140-181]().

## Output Formats

### HTML Export
HTML is the primary interactive format. The `to_html` function in `plotly.io._html` handles serialization [plotly/io/_html.py:35-48]().
*   **`include_plotlyjs`**: Can be `True` (bundled), `'cdn'`, `'directory'`, or a specific path [plotly/io/_html.py:62-87]().
*   **SRI Support**: When using `'cdn'`, `plotly.py` generates Subresource Integrity (SRI) hashes using `_generate_sri_hash` [plotly/io/_html.py:14-20]().

### Static Image Export
Static export is handled by `to_image` and `write_image` [plotly/io/_base_renderers.py:9-10](). It supports `png`, `jpg`, `webp`, `svg`, and `pdf` [plotly/offline/offline.py:16-16](). These functions typically rely on the `kaleido` engine [plotly/io/_base_renderers.py:112-112]().

Sources: [plotly/io/_html.py:35-136](), [plotly/io/_base_renderers.py:99-139](), [plotly/offline/offline.py:16-16]()

## Offline Mode and Notebooks

The `plotly.offline` module provides tools for working without a Plotly server.
*   **`get_plotlyjs()`**: Returns the minified `plotly.js` source bundled with the package [plotly/offline/offline.py:42-87]().
*   **`init_notebook_mode()`**: Prepares the notebook environment to display figures [plotly/offline/offline.py:249-288]().
*   **`iplot()`**: Legacy function for inline notebook display, now largely superseded by the renderer system's automatic `_ipython_display_` integration [plotly/offline/offline.py:291-395]().

Sources: [plotly/offline/offline.py:42-87](), [plotly/offline/offline.py:249-395]()

## Detailed Child Pages
For more technical depth on specific sub-systems, refer to:

*   **[Renderers System](#5.1)** — Environment detection, custom renderer creation, and the `RenderersConfig` state.
*   **[Static Image Export](#5.2)** — Configuration for Kaleido, resolution scaling, and binary stream handling.
*   **[HTML Export](#5.3)** — Deep dive into `to_html`, MathJax integration, and plotly.js inclusion strategies.
*   **[Interactive Display in Notebooks](#5.4)** — JupyterLab extensions, `FigureWidget` synchronization, and MIME bundle specifications.

---

# Page: Renderers System

# Renderers System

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
- [plotly/io/_base_renderers.py](plotly/io/_base_renderers.py)
- [plotly/io/_html.py](plotly/io/_html.py)
- [plotly/io/_renderers.py](plotly/io/_renderers.py)
- [plotly/offline/__init__.py](plotly/offline/__init__.py)
- [plotly/offline/offline.py](plotly/offline/offline.py)
- [tests/test_core/test_offline/test_offline.py](tests/test_core/test_offline/test_offline.py)
- [tests/test_io/test_html.py](tests/test_io/test_html.py)
- [tests/test_io/test_renderers.py](tests/test_io/test_renderers.py)

</details>



The Plotly.py Renderers System is the infrastructure responsible for displaying figures across diverse environments. It abstractly manages how a `plotly.graph_objects.Figure` is transformed into a visual output, whether that be an interactive HTML component in a Jupyter Notebook, a static image in a script, or a new tab in a web browser.

## Architecture Overview

The system is built on a plugin-style architecture where different "Renderer" classes implement specific output logic. A central configuration object, `RenderersConfig`, manages these instances and handles environment detection.

### Core Class Hierarchy

The framework distinguishes between renderers that produce a MIME bundle for inline display and those that trigger an external action.

```mermaid
classDiagram
    class BaseRenderer {
        <<abstract>>
        +activate()
    }
    class MimetypeRenderer {
        <<abstract>>
        +to_mimebundle(fig_dict)
    }
    class ExternalRenderer {
        <<abstract>>
        +render(fig_dict)
    }
    class ImageRenderer {
        +mime_type: str
        +format: str
        +to_mimebundle(fig_dict)
    }
    class HtmlRenderer {
        +post_script: str
        +to_mimebundle(fig_dict)
    }

    BaseRenderer <|-- MimetypeRenderer
    BaseRenderer <|-- ExternalRenderer
    MimetypeRenderer <|-- ImageRenderer
    MimetypeRenderer <|-- PlotlyRenderer
    MimetypeRenderer <|-- JsonRenderer
    MimetypeRenderer <|-- HtmlRenderer
    ImageRenderer <|-- PngRenderer
    HtmlRenderer <|-- NotebookRenderer
    ExternalRenderer <|-- BrowserRenderer
```
Sources: [plotly/io/_base_renderers.py:24-58](), [plotly/io/_base_renderers.py:99-139](), [plotly/io/_base_renderers.py:240-278](), [plotly/io/_base_renderers.py:608-621]()

### Key Components

| Entity | Role |
| :--- | :--- |
| `RenderersConfig` | A singleton (at `plotly.io.renderers`) that stores available renderers and the current default string. [plotly/io/_renderers.py:65-75]() |
| `MimetypeRenderer` | Base for inline display. Returns a dictionary of MIME types to data (e.g., `{'text/html': '...'}`). [plotly/io/_base_renderers.py:52-59]() |
| `ExternalRenderer` | Base for side-effect rendering. Opens a browser or writes to a temporary file. [plotly/io/_base_renderers.py:608-621]() |
| `pio.show()` | The entry point function that invokes the active renderers. [plotly/io/_renderers.py:379-434]() |

## Environment Detection Logic

Plotly.py attempts to automatically configure the best renderer by inspecting the Python runtime environment. This happens during the initialization of the `RenderersConfig` object.

### Detection Sequence and Code Entities

The following diagram maps the natural language environment names to the specific code checks performed in `plotly/io/_renderers.py`.

```mermaid
graph TD
    subgraph "Natural Language Space"
    EnvColab["Google Colab"]
    EnvVSCode["VS Code"]
    EnvKaggle["Kaggle"]
    EnvBrowser["Standard Browser"]
    EnvJupyter["JupyterLab / Notebook"]
    end

    subgraph "Code Entity Space"
    CheckColab["'google.colab' in sys.modules"]
    CheckVSCode["'VSCODE_PID' in os.environ"]
    CheckKaggle["'KAGGLE_KERNEL_RUN_TYPE' in os.environ"]
    CheckIPython["get_ipython().get_parent()"]
    CheckShell["IPython.terminal.interactiveshell"]
    
    FuncDetect["_detect_renderers()"]
    end

    EnvColab --> CheckColab
    EnvVSCode --> CheckVSCode
    EnvKaggle --> CheckKaggle
    EnvJupyter --> CheckIPython
    EnvBrowser --> CheckShell

    CheckColab --> FuncDetect
    CheckVSCode --> FuncDetect
    CheckKaggle --> FuncDetect
    CheckIPython --> FuncDetect
    CheckShell --> FuncDetect

    FuncDetect --> DefaultRenderer["pio.renderers.default"]
```
Sources: [plotly/io/_renderers.py:480-579](), [plotly/io/_renderers.py:37-61]()

## Data Flow: From Figure to Display

When `fig.show()` is called, the figure is serialized and passed through the renderer pipeline.

1.  **Validation**: The figure is coerced into a dictionary format via `validate_coerce_fig_to_dict`. [plotly/io/_renderers.py:388-390]()
2.  **MIME Bundle Construction**: For `MimetypeRenderer` types, `_build_mime_bundle` is called. It iterates through the active renderer string (e.g., `"notebook+pdf"`) and merges their outputs. [plotly/io/_renderers.py:283-327]()
3.  **Activation**: Before rendering, the `activate()` method is called once per session for renderers like `NotebookRenderer` to inject necessary JavaScript (plotly.js) into the notebook header. [plotly/io/_renderers.py:198-220](), [plotly/io/_base_renderers.py:280-309]()
4.  **Display**: The final bundle is passed to `IPython.display.display(bundle, raw=True)`. [plotly/io/_renderers.py:417-418]()

### Rendering Process Diagram

```mermaid
sequenceDiagram
    participant User
    participant Fig as go.Figure
    participant PIO as plotly.io
    participant RC as RenderersConfig
    participant Rnd as Renderer Instance

    User->>Fig: fig.show(renderer="svg")
    Fig->>PIO: show(fig, renderer="svg")
    PIO->>RC: _build_mime_bundle(fig_dict, "svg")
    RC->>Rnd: activate() (if pending)
    RC->>Rnd: to_mimebundle(fig_dict)
    Rnd->>PIO: to_image(fig_dict, format="svg")
    Note over Rnd, PIO: Uses Kaleido or Orca
    Rnd-->>RC: {"image/svg+xml": "..."}
    RC-->>PIO: bundle
    PIO->>User: IPython.display.display(bundle)
```
Sources: [plotly/io/_renderers.py:379-434](), [plotly/io/_base_renderers.py:122-138]()

## Configuration and Customization

### Setting Defaults
The default renderer can be set via the `pio.renderers.default` property. This property accepts a string of renderer names joined by `+`.
- **Single**: `pio.renderers.default = "browser"`
- **Multiple**: `pio.renderers.default = "notebook+pdf"` (Useful for generating notebooks that are also printable).

Sources: [plotly/io/_renderers.py:134-181]()

### Custom Renderer Implementation
To create a custom renderer, a developer must inherit from `MimetypeRenderer` or `ExternalRenderer` and register it in the `RenderersConfig` dictionary.

```python
from plotly.io._base_renderers import MimetypeRenderer
import plotly.io as pio

class MyRenderer(MimetypeRenderer):
    def to_mimebundle(self, fig_dict):
        return {"text/plain": "Figure with %d traces" % len(fig_dict['data'])}

pio.renderers['custom'] = MyRenderer()
pio.renderers.default = 'custom'
```
Sources: [plotly/io/_renderers.py:92-100]()

## Built-in Renderers Reference

| Name | Class | Implementation Detail |
| :--- | :--- | :--- |
| `plotly_mimetype` | `PlotlyRenderer` | Returns `application/vnd.plotly.v1+json`. [plotly/io/_base_renderers.py:75-96]() |
| `notebook` | `NotebookRenderer` | Injects full `plotly.js` (approx 3MB) into the notebook. [plotly/io/_base_renderers.py:341-364]() |
| `notebook_connected` | `NotebookRenderer` | References `plotly.js` via CDN. [plotly/io/_base_renderers.py:367-395]() |
| `colab` | `ColabRenderer` | Encapsulates figure in a full HTML document for Google Colab's security sandbox. [plotly/io/_base_renderers.py:441-475]() |
| `browser` | `BrowserRenderer` | Uses `webbrowser` module to open a temporary HTML file. [plotly/io/_base_renderers.py:624-678]() |
| `png` / `svg` / `pdf` | `ImageRenderer` | Invokes `plotly.io.to_image` using the Kaleido engine. [plotly/io/_base_renderers.py:141-226]() |

Sources: [plotly/io/_base_renderers.py:24-789](), [plotly/io/_renderers.py:437-479]()

---

# Page: Static Image Export

# Static Image Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CITATION.cff](CITATION.cff)
- [doc/python/animations.md](doc/python/animations.md)
- [doc/python/candlestick-charts.md](doc/python/candlestick-charts.md)
- [doc/python/figure-labels.md](doc/python/figure-labels.md)
- [doc/python/figure-structure.md](doc/python/figure-structure.md)
- [doc/python/interactive-html-export.md](doc/python/interactive-html-export.md)
- [doc/python/legend.md](doc/python/legend.md)
- [doc/python/orca-management.md](doc/python/orca-management.md)
- [doc/python/plot-data-from-csv.md](doc/python/plot-data-from-csv.md)
- [doc/python/plotly-express.md](doc/python/plotly-express.md)
- [doc/python/sankey-diagram.md](doc/python/sankey-diagram.md)
- [doc/python/static-image-export.md](doc/python/static-image-export.md)
- [doc/python/static-image-generation-migration.md](doc/python/static-image-generation-migration.md)
- [doc/python/styling-plotly-express.md](doc/python/styling-plotly-express.md)
- [plotly/io/__init__.py](plotly/io/__init__.py)
- [plotly/io/_defaults.py](plotly/io/_defaults.py)
- [plotly/io/_kaleido.py](plotly/io/_kaleido.py)
- [plotly/io/_orca.py](plotly/io/_orca.py)
- [plotly/io/_utils.py](plotly/io/_utils.py)
- [plotly/io/kaleido.py](plotly/io/kaleido.py)
- [pyproject.toml](pyproject.toml)
- [tests/test_core/test_figure_widget_backend/test_missing_anywidget.py](tests/test_core/test_figure_widget_backend/test_missing_anywidget.py)
- [tests/test_optional/test_kaleido/test_kaleido.py](tests/test_optional/test_kaleido/test_kaleido.py)
- [uv.lock](uv.lock)

</details>



This page documents the technical implementation of static image export in `plotly.py`, primarily utilizing the **Kaleido** engine. It covers the transition from legacy systems, the internal data flow for image generation, and configuration options for high-performance batch exports.

## Overview

Static image export allows interactive Plotly figures to be converted into various raster (PNG, JPEG, WebP) and vector (SVG, PDF) formats. The primary interface for these operations consists of `to_image`, `write_image`, and the batch-optimized `write_images` function [doc/python/static-image-export.md:79-81](), [doc/python/static-image-export.md:153-159]().

As of `plotly.py` 6.1, the library has transitioned to support **Kaleido v1**, which decouples the browser engine (Chrome/Chromium) from the Python package to improve installation flexibility and performance [doc/python/static-image-generation-migration.md:37-41]().

## Architecture and Data Flow

The image export system acts as a bridge between the Python figure specification (JSON-serializable dict) and a headless browser instance that renders the figure using `plotly.js`.

### Implementation Hierarchy
The following diagram maps the high-level user API to the internal execution logic within `plotly.io`.

```mermaid
graph TD
    subgraph "User API (plotly.graph_objects.Figure)"
        A["fig.write_image()"]
        B["fig.to_image()"]
    end

    subgraph "Internal Dispatcher (plotly.io._kaleido)"
        C["write_image()"]
        D["to_image()"]
        E["write_images()"]
        F["validate_coerce_fig_to_dict()"]
    end

    subgraph "Engine Selection"
        G{"Engine?"}
        H["Kaleido Engine"]
        I["Orca Engine (Deprecated)"]
    end

    subgraph "External Process"
        J["Kaleido (C++) / Chrome"]
        K["Plotly.js Rendering"]
    end

    A --> C
    B --> D
    C --> F
    D --> F
    F --> G
    G -- "Default / 'kaleido'" --> H
    G -- "'orca'" --> I
    H --> J
    E --> J
    J --> K
    K --> L["Image Bytes / File"]
```
Sources: [plotly/io/_kaleido.py:10-11](), [plotly/io/_kaleido.py:59-73](), [doc/python/static-image-export.md:79-85]()

## Supported Formats and Engines

### The Kaleido Engine
Kaleido is the default and recommended engine [doc/python/static-image-export.md:45-46](). 
*   **Kaleido v0 (Legacy):** Bundled a specific version of Chromium. Configuration was managed via `plotly.io.kaleido.scope` [plotly/io/_kaleido.py:92-95]().
*   **Kaleido v1 (Current):** Requires a system-installed Chrome/Chromium. Users can install it via the CLI utility `plotly_get_chrome` [plotly/io/_kaleido.py:16-25](), [pyproject.toml:85-86]().

### Deprecation of Orca and `engine` Parameter
Support for the **Orca** engine and the explicit `engine` parameter in export functions is deprecated and scheduled for removal after **September 2025** [plotly/io/_kaleido.py:31-38](). After this date, Kaleido will be the sole supported provider.

### Format Matrix
| Format | Type | Notes |
| :--- | :--- | :--- |
| **PNG** | Raster | Default format [tests/test_optional/test_kaleido/test_kaleido.py:182]() |
| **JPEG** | Raster | Supports quality settings |
| **WebP** | Raster | Modern high-compression format |
| **SVG** | Vector | Scalable, text remains selectable |
| **PDF** | Vector | Ideal for print; includes embedded rasters for WebGL traces [doc/python/static-image-export.md:137-138]() |
| **EPS** | Vector | Supported only in Kaleido < 1.0.0; deprecated [doc/python/static-image-export.md:127-129]() |

Sources: [doc/python/static-image-export.md:81-123](), [plotly/io/_kaleido.py:27-38]()

## Configuration and Defaults

Global export settings are managed through `plotly.io.defaults`. The legacy `plotly.io.kaleido.scope` now serves as a wrapper that redirects to `defaults` and issues deprecation warnings [plotly/io/_kaleido.py:155-180]().

### Key Configuration Attributes
| Attribute | Default | Description |
| :--- | :--- | :--- |
| `default_format` | `"png"` | Format used when not specified in filename or argument |
| `default_width` | `700` | Default width in logical pixels |
| `default_height` | `500` | Default height in logical pixels |
| `default_scale` | `1` | Resolution multiplier |
| `plotlyjs` | `None` | Path to a local `plotly.min.js` to override the bundled version |
| `mathjax` | `None` | URL/Path for MathJax to render LaTeX in images |

Sources: [tests/test_optional/test_kaleido/test_kaleido.py:181-188](), [plotly/io/_kaleido.py:139-149]()

## Batch Export with `write_images`

For workflows requiring the export of multiple figures, `plotly.io.write_images` (introduced in v6.1) provides significant performance improvements by reusing the underlying Kaleido process instead of spawning/initializing it for every figure [doc/python/static-image-export.md:153-157]().

### Batch Processing Logic
```mermaid
sequenceDiagram
    participant User
    participant PIO as plotly.io.write_images
    participant K as Kaleido Process
    User->>PIO: List of Figures [fig1, fig2, fig3]
    PIO->>K: Initialize Scope (if needed)
    loop for each figure
        PIO->>K: Send Figure JSON
        K->>K: Render in Headless Chrome
        K-->>PIO: Return Image Bytes
        PIO->>PIO: Write to File Path
    end
    Note right of K: Process stays alive for all figures
    PIO-->>User: Success
```
Sources: [doc/python/static-image-export.md:157-187](), [plotly/io/_kaleido.py:122-137]()

## Technical Considerations

### WebGL Limitations
Figures containing WebGL-based traces (e.g., `scatter3d`, `surface`, `parcoords`) cannot be fully exported as pure vectors. When exporting these to SVG or PDF, the WebGL subplots are rendered as encapsulated rasters within the vector container [doc/python/static-image-export.md:137-138]().

### Dimension Calculations
Image dimensions are calculated as `(width * scale, height * scale)`. For example, a figure with `width=700` and `scale=2` will result in a physical image width of 1400 pixels [tests/test_optional/test_kaleido/test_kaleido.py:115](), [doc/python/static-image-export.md:210-216]().

### Environment Detection
Kaleido v1 automatically detects the operating system to locate the Chrome/Chromium binary. If the binary is missing, `plotly.py` provides an error message directing users to the `plotly_get_chrome` utility [plotly/io/_kaleido.py:16-25]().

Sources: [plotly/io/_kaleido.py:59-89](), [doc/python/static-image-export.md:59-65]()

---

# Page: HTML Export

# HTML Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/python/animations.md](doc/python/animations.md)
- [doc/python/candlestick-charts.md](doc/python/candlestick-charts.md)
- [doc/python/figure-labels.md](doc/python/figure-labels.md)
- [doc/python/figure-structure.md](doc/python/figure-structure.md)
- [doc/python/interactive-html-export.md](doc/python/interactive-html-export.md)
- [doc/python/legend.md](doc/python/legend.md)
- [doc/python/orca-management.md](doc/python/orca-management.md)
- [doc/python/plot-data-from-csv.md](doc/python/plot-data-from-csv.md)
- [doc/python/plotly-express.md](doc/python/plotly-express.md)
- [doc/python/sankey-diagram.md](doc/python/sankey-diagram.md)
- [doc/python/static-image-export.md](doc/python/static-image-export.md)
- [doc/python/static-image-generation-migration.md](doc/python/static-image-generation-migration.md)
- [doc/python/styling-plotly-express.md](doc/python/styling-plotly-express.md)
- [plotly/io/_base_renderers.py](plotly/io/_base_renderers.py)
- [plotly/io/_html.py](plotly/io/_html.py)
- [plotly/io/_renderers.py](plotly/io/_renderers.py)
- [plotly/offline/__init__.py](plotly/offline/__init__.py)
- [plotly/offline/offline.py](plotly/offline/offline.py)
- [tests/test_core/test_offline/test_offline.py](tests/test_core/test_offline/test_offline.py)
- [tests/test_io/test_html.py](tests/test_io/test_html.py)
- [tests/test_io/test_renderers.py](tests/test_io/test_renderers.py)

</details>



This document covers HTML export functionality in Plotly.py, which converts figures to interactive HTML representations for web display. The system provides two primary functions: `to_html()` for generating HTML strings and `write_html()` for writing HTML files. For static image export, see page 5.2.

## Overview

HTML export converts Plotly figure dictionaries into HTML markup containing plotly.js visualization code. The core implementation resides in `plotly/io/_html.py` with primary exports being `to_html()` and `write_html()` functions.

Key capabilities:
- Generate full HTML documents or standalone `div` elements.
- Multiple plotly.js inclusion strategies (embedded, CDN with SRI, directory, custom URL).
- MathJax integration for LaTeX rendering.
- Animation frame support with configurable playback.
- Custom post-script injection for event handlers.

Sources: [plotly/io/_html.py:1-12](), [plotly/io/_html.py:35-518]()

## Core Functions

### to_html

The `to_html()` function converts a figure to an HTML string. It handles figure serialization, plotly.js loading logic, and HTML structure assembly.

**Function Signature:** [plotly/io/_html.py:35-56]()
```python
to_html(fig, config=None, auto_play=True, include_plotlyjs=True, 
        include_mathjax=False, post_script=None, full_html=True,
        animation_opts=None, default_width="100%", default_height="100%",
        validate=True, div_id=None)
```

**Core Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| `fig` | dict/Figure | Figure object or dictionary to convert. |
| `include_plotlyjs` | bool/str | Controls plotly.js inclusion method (True, False, 'cdn', 'directory', or URL). |
| `full_html` | bool | If True, returns complete `<html>` document; if False, returns `<div>` only. |
| `div_id` | str/None | Custom div ID (defaults to a random UUID). |
| `config` | dict/None | Plotly.js configuration options. |
| `post_script` | str/list/None | JavaScript snippets executed after plot creation. |

Sources: [plotly/io/_html.py:35-136]()

### write_html

The `write_html()` function wraps `to_html()` to write output to files or file-like objects. It additionally handles automatic browser opening and plotly.min.js file management for directory mode.

**Function Signature:** [plotly/io/_html.py:352-372]()
```python
write_html(fig, file, config=None, auto_play=True, include_plotlyjs=True,
           include_mathjax=False, post_script=None, full_html=True,
           animation_opts=None, validate=True, default_width="100%",
           default_height="100%", auto_open=False, div_id=None)
```

When `include_plotlyjs='directory'` and `full_html=True`, the function copies `plotly.min.js` to the output directory if not already present [plotly/io/_html.py:508-512]().

Sources: [plotly/io/_html.py:352-518]()

## HTML Export Architecture

**Diagram: HTML Export Function Call Graph**

```mermaid
graph TD
    fig["Figure dict/BaseFigure"]
    to_html["to_html()<br/>[plotly/io/_html.py:35]"]
    write_html["write_html()<br/>[plotly/io/_html.py:352]"]
    validate["validate_coerce_fig_to_dict()<br/>[plotly/io/_utils.py]"]
    to_json["to_json_plotly()<br/>[plotly/io/json.py]"]
    get_plotlyjs["get_plotlyjs()<br/>[plotly/offline/offline.py:42]"]
    _get_jconfig["_get_jconfig()<br/>[plotly/offline/offline.py:106]"]
    _generate_sri["_generate_sri_hash()<br/>[plotly/io/_html.py:14]"]
    plotly_cdn["plotly_cdn_url()<br/>[plotly/io/_utils.py]"]
    
    fig --> to_html
    fig --> write_html
    write_html --> to_html
    to_html --> validate
    to_html --> to_json
    to_html --> _get_jconfig
    to_html --> get_plotlyjs
    to_html --> _generate_sri
    to_html --> plotly_cdn
    
    to_html --> html_str["HTML string"]
    write_html --> file["File output"]
```

Sources: [plotly/io/_html.py:1-518](), [plotly/offline/offline.py:42-87](), [plotly/offline/offline.py:106-174]()

## Processing Pipeline

**Diagram: HTML Generation Flow**

```mermaid
graph TB
    input["Figure Object"]
    validate["validate_coerce_fig_to_dict()"]
    div_id["Generate UUID div_id<br/>[_html.py:143]"]
    serialize["Serialize Figure to JSON<br/>to_json_plotly()"]
    config["Process config<br/>_get_jconfig()"]
    dimensions["Calculate div dimensions<br/>[_html.py:161-180]"]
    script["Build Plotly.newPlot script<br/>[_html.py:230-246]"]
    
    subgraph "plotly.js Inclusion Strategy"
        check_include["Check include_plotlyjs<br/>[_html.py:249-251]"]
        cdn_branch["'cdn': CDN + SRI hash<br/>[_html.py:256-268]"]
        dir_branch["'directory': local plotly.min.js<br/>[_html.py:270-274]"]
        path_branch["'*.js': Custom URL<br/>[_html.py:276-280]"]
        embed_branch["True: Bundled JS<br/>[_html.py:282-286]"]
    end
    
    mathjax["Handle MathJax<br/>[_html.py:288-318]"]
    assemble["Assemble HTML div<br/>[_html.py:320-338]"]
    wrapper["Wrap in <html> if full_html<br/>[_html.py:340-348]"]
    
    input --> validate
    validate --> div_id
    div_id --> serialize
    serialize --> config
    config --> dimensions
    dimensions --> script
    script --> check_include
    
    check_include --> cdn_branch
    check_include --> dir_branch
    check_include --> path_branch
    check_include --> embed_branch
    
    cdn_branch --> mathjax
    dir_branch --> mathjax
    path_branch --> mathjax
    embed_branch --> mathjax
    
    mathjax --> assemble
    assemble --> wrapper
```

Sources: [plotly/io/_html.py:35-349]()

## Serialization and Config

The HTML export uses `to_json_plotly()` to serialize figure components into the JavaScript `Plotly.newPlot()` call [plotly/io/_html.py:230-246]().

The `config` dictionary is processed by `_get_jconfig()` [plotly/offline/offline.py:106-174](), which:
1. Validates keys against `configkeys` (e.g., `staticPlot`, `responsive`, `displayModeBar`) [plotly/offline/offline.py:107-143]().
2. Warns on unrecognized options [plotly/offline/offline.py:150-155]().
3. Sets default `plotlyServerURL` using `tools.get_config_plotly_server_url()` [plotly/offline/offline.py:161-164]().

Sources: [plotly/io/_html.py:137-152](), [plotly/offline/offline.py:106-174]()

## plotly.js Inclusion Strategies

The `include_plotlyjs` parameter determines how the required JavaScript library is loaded [plotly/io/_html.py:249-286]():

| Value | Implementation |
|-------|---------------|
| `True` | Embeds the full contents of the minified library via `get_plotlyjs()` [plotly/offline/offline.py:42](). |
| `'cdn'` | Script tag to `plotly_cdn_url()` with an SRI hash generated by `_generate_sri_hash()` [plotly/io/_html.py:14-19](). |
| `'directory'` | Script tag to a relative `plotly.min.js` file. |
| `'path/to/js'` | Script tag to a custom local path or URL. |
| `False` | No script tag is included (requires the library to be loaded elsewhere in the page). |

Sources: [plotly/io/_html.py:249-286](), [plotly/offline/offline.py:42-87]()

## MathJax and Animations

### MathJax Support
If `include_mathjax` is set, a script tag for MathJax is added to enable LaTeX rendering [plotly/io/_html.py:288-318](). The system uses a specific configuration to ensure SVG font compatibility [plotly/io/_html.py:29-32]().

### Animation Handling
For figures with frames, `to_html` generates additional JavaScript calls:
1. `Plotly.addFrames()` to register the frames [plotly/io/_html.py:213-216]().
2. `Plotly.animate()` if `auto_play` is True, using provided `animation_opts` [plotly/io/_html.py:218-225]().

Sources: [plotly/io/_html.py:213-225](), [plotly/io/_html.py:288-318]()

## Integration with Renderer System

The HTML export functions are utilized by various renderers in the `plotly.io` module.

**Diagram: Renderer Integration**

```mermaid
graph TD
    HtmlRenderer["HtmlRenderer<br/>[_base_renderers.py:238]"]
    NotebookRenderer["NotebookRenderer<br/>[_base_renderers.py:360]"]
    ColabRenderer["ColabRenderer<br/>[_base_renderers.py:448]"]
    BrowserRenderer["BrowserRenderer<br/>[_base_renderers.py:670]"]
    
    to_html["to_html()<br/>[_html.py:35]"]
    write_html["write_html()<br/>[_html.py:352]"]
    
    HtmlRenderer --> to_html
    NotebookRenderer --> to_html
    ColabRenderer --> to_html
    BrowserRenderer --> to_html
    
    IFrameRenderer["IFrameRenderer<br/>[_base_renderers.py:471]"] --> write_html
```

`HtmlRenderer` classes convert figures to HTML MIME bundles [plotly/io/_base_renderers.py:343-355](). `BrowserRenderer` generates a temporary HTML file and opens it using the `webbrowser` module [plotly/io/_base_renderers.py:613-667]().

Sources: [plotly/io/_base_renderers.py:238-358](), [plotly/io/_base_renderers.py:471-579](), [plotly/io/_base_renderers.py:613-667]()

---

# Page: Interactive Display in Notebooks

# Interactive Display in Notebooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/python/click-events.md](doc/python/click-events.md)
- [doc/python/figurewidget-app.md](doc/python/figurewidget-app.md)
- [doc/python/figurewidget.md](doc/python/figurewidget.md)
- [doc/python/peak-finding.md](doc/python/peak-finding.md)
- [doc/python/random-walk.md](doc/python/random-walk.md)
- [doc/python/smoothing.md](doc/python/smoothing.md)
- [js/lib/mimeExtension.js](js/lib/mimeExtension.js)
- [plotly/labextension/package.json](plotly/labextension/package.json)
- [plotly/labextension/static/340.330950829c5d59eca692.js](plotly/labextension/static/340.330950829c5d59eca692.js)
- [plotly/labextension/static/340.330950829c5d59eca692.js.LICENSE.txt](plotly/labextension/static/340.330950829c5d59eca692.js.LICENSE.txt)
- [plotly/labextension/static/remoteEntry.d9ed7f5a4589fd6764e9.js](plotly/labextension/static/remoteEntry.d9ed7f5a4589fd6764e9.js)
- [plotly/package_data/widgetbundle.js](plotly/package_data/widgetbundle.js)

</details>



## Purpose and Scope

This document explains how Plotly figures are displayed interactively in Jupyter notebook environments (Jupyter Notebook, JupyterLab, Google Colab, VSCode notebooks, etc.). It covers the MIME bundle rendering system, environment detection, renderer selection, and the `FigureWidget` class for bidirectional Python-JavaScript communication. For general renderer configuration and custom renderers, see [Renderers System](5.1). For static HTML export, see [HTML Export](5.3).

## Overview of Notebook Rendering Architecture

When a figure is displayed in a notebook environment, plotly.py uses a multi-layered rendering system that detects the environment, selects an appropriate renderer, and produces output using MIME bundles or external display mechanisms.

```mermaid
graph TB
    subgraph "User Code"
        FigShow["fig.show()"]
        FigDisplay["fig (cell output)"]
        FigWidget["go.FigureWidget()"]
    end
    
    subgraph "Renderer Selection"
        EnvDetect["Environment Detection<br/>_renderers.py:488-565"]
        DefaultRenderer["renderers.default<br/>RenderersConfig._default_name"]
        EnvVar["PLOTLY_RENDERER<br/>env variable"]
    end
    
    subgraph "Rendering Engine"
        ShowFunc["io.show()<br/>_renderers.py:369-424"]
        BuildMime["_build_mime_bundle()<br/>_renderers.py:273-317"]
        PerformExternal["_perform_external_rendering()<br/>_renderers.py:319-359"]
    end
    
    subgraph "Output Types"
        MimeBundle["MIME Bundle<br/>{application/vnd.plotly.v1+json,<br/>text/html}"]
        IPythonDisplay["IPython.display.display()<br/>raw=True"]
    end
    
    FigShow --> ShowFunc
    FigDisplay --> IPythonDisplay
    FigWidget --> IPythonDisplay
    
    EnvVar --> DefaultRenderer
    EnvDetect --> DefaultRenderer
    DefaultRenderer --> ShowFunc
    
    ShowFunc --> BuildMime
    ShowFunc --> PerformExternal
    BuildMime --> MimeBundle
    MimeBundle --> IPythonDisplay
```

**Sources:** [plotly/io/_renderers.py:369-424](), [plotly/io/_renderers.py:488-565]()

## MIME Bundle Rendering System

Plotly uses IPython's MIME bundle system to display figures. A MIME bundle is a dictionary mapping MIME types to representations. The notebook frontend selects the most appropriate representation based on its capabilities.

### MIME Types Used

| MIME Type | Renderer Class | Environment | Description |
|-----------|---------------|-------------|-------------|
| `application/vnd.plotly.v1+json` | `PlotlyRenderer` | JupyterLab, VSCode, nteract | Native plotly.js format, enables JupyterLab extension lazy loading |
| `text/html` | `NotebookRenderer` | Jupyter Notebook | Self-contained HTML with embedded plotly.js or CDN reference |
| `application/json` | `JsonRenderer` | JupyterLab, VSCode | Raw figure JSON for debugging |

**Sources:** [plotly/io/_base_renderers.py:75-96](), [plotly/io/_base_renderers.py:360-391]()

### MIME Bundle Construction

```mermaid
graph LR
    subgraph "Input"
        FigDict["Figure Dictionary"]
    end
    
    subgraph "Renderer Pipeline"
        Validate["Validate Renderers<br/>_validate_coerce_renderers()"]
        ActivateRenderers["Activate MimetypeRenderer<br/>renderer.activate()"]
        ToMime["renderer.to_mimebundle()<br/>_base_renderers.py:57-58"]
    end
    
    subgraph "Output Bundle"
        PlotlyMime["application/vnd.plotly.v1+json:<br/>{data, layout, config}"]
        HtmlMime["text/html:<br/>&lt;div&gt;...&lt;/div&gt;"]
    end
    
    FigDict --> Validate
    Validate --> ActivateRenderers
    ActivateRenderers --> ToMime
    ToMime --> PlotlyMime
    ToMime --> HtmlMime
```

**Sources:** [plotly/io/_renderers.py:273-317]()

The `_build_mime_bundle()` method iterates through active `MimetypeRenderer` instances and calls their `to_mimebundle()` method, merging results into a single dictionary passed to `IPython.display.display()`.

## Environment Detection and Renderer Selection

When no renderer is explicitly configured, plotly.py automatically detects the notebook environment and selects an appropriate default renderer.

### Detection Flow

```mermaid
graph TD
    Start["Check PLOTLY_RENDERER<br/>os.environ"]
    Start -->|Set| UseEnv["Use env var value"]
    Start -->|Not set| CheckIPython["IPython.get_ipython()"]
    
    CheckIPython -->|None| CheckBrowser["webbrowser.get()"]
    CheckBrowser -->|Available| UseBrowser["default = 'browser'"]
    CheckBrowser -->|None| NoRenderer["default = None"]
    
    CheckIPython -->|Found| CheckColab["google.colab module"]
    CheckColab -->|Found| UseColab["default = 'colab'"]
    CheckColab -->|Not found| CheckKaggle["/kaggle/input exists"]
    
    CheckKaggle -->|Found| UseKaggle["default = 'kaggle'"]
    CheckKaggle -->|Not found| CheckAzure["AZURE_NOTEBOOKS_HOST"]
    
    CheckAzure -->|Found| UseAzure["default = 'azure'"]
    CheckAzure -->|Not found| CheckVSCode["VSCODE_PID env var"]
    
    CheckVSCode -->|Found| UseVSCode["default = 'vscode'"]
    CheckVSCode -->|Not found| CheckNteract["NTERACT_EXE env var"]
    
    CheckNteract -->|Found| UseNteract["default = 'nteract'"]
    CheckNteract -->|Not found| CheckCoCalc["COCALC_PROJECT_ID"]
    
    CheckCoCalc -->|Found| UseCoCalc["default = 'cocalc'"]
    CheckCoCalc -->|Not found| CheckDatabricks["DATABRICKS_RUNTIME_VERSION"]
    
    CheckDatabricks -->|Found| UseDatabricks["default = 'databricks'"]
    CheckDatabricks -->|Not found| CheckShell["Shell type"]
    
    CheckShell -->|TerminalInteractiveShell| UseBrowser
    CheckShell -->|ZMQInteractiveShell| UsePlotlyMime["default = 'plotly_mimetype'"]
    CheckShell -->|Other| Fallback["default = 'plotly_mimetype+notebook'"]
```

**Sources:** [plotly/io/_renderers.py:476-567]()

## Notebook Renderer Types

### PlotlyRenderer (plotly_mimetype)

The `PlotlyRenderer` produces `application/vnd.plotly.v1+json` MIME type, which is the native format for plotly.js. This is the preferred renderer for JupyterLab and VSCode because it leverages the `jupyterlab-plotly` extension.

The extension is defined as a `mimeExtension` in the package configuration [plotly/labextension/package.json:31-38](). It bundles `plotly.js` version 3.4.0 [plotly/labextension/package.json:22]() and uses `esbuild` to generate the `mimeExtension.js` entry point [plotly/labextension/package.json:14]().

**Sources:** [plotly/io/_base_renderers.py:75-95](), [plotly/labextension/package.json:1-39]()

### NotebookRenderer

The `NotebookRenderer` produces `text/html` MIME type containing a complete `<div>` element with embedded plotly.js initialization. It performs global notebook initialization when first activated.

Key differences from `PlotlyRenderer`:
- **Global initialization**: Loads plotly.js once per notebook session using `activate()` [plotly/io/_base_renderers.py:265-302]()
- **Cleanup observers**: Includes JavaScript `MutationObserver` to purge figures when cells are cleared [plotly/io/_base_renderers.py:310-333]()
- **Connection modes**: Supports `connected=True` for CDN loading or `connected=False` for bundled plotly.js [plotly/io/_base_renderers.py:373-391]()

**Sources:** [plotly/io/_base_renderers.py:360-391](), [plotly/io/_base_renderers.py:265-302]()

## FigureWidget and Bidirectional Interactivity

`FigureWidget` allows Plotly charts to act as interactive widgets in Jupyter and other compatible notebooks [doc/python/figurewidget.md:37-41]().

### anywidget Integration

As of plotly.py v6.0.0, `FigureWidget` is built on the `anywidget` framework [doc/python/figurewidget.md:37-41](). This integration utilizes a bundled JavaScript widget [plotly/package_data/widgetbundle.js:1]() which is built from `src/widget.ts` using `esbuild` [plotly/labextension/package.json:13]().

### FigureWidget Interactivity Features

FigureWidget supports several bidirectional communication patterns:
- **Real-time updates**: Modifying properties like `f.layout.title` or `f.data[0].y` updates the displayed figure immediately [doc/python/figurewidget.md:56-68]().
- **Batch updates**: The `f.batch_update()` context manager allows multiple property changes to be sent to the frontend in a single message [doc/python/figurewidget-app.md:134-139](), [doc/python/click-events.md:63-65]().
- **Event Callbacks**: Traces support callbacks like `on_click`, `on_hover`, and `on_selection` [doc/python/click-events.md:57-68]().

```python
# Example click callback
def update_point(trace, points, selector):
    with f.batch_update():
        scatter.marker.color = new_colors
        scatter.marker.size = new_sizes

scatter.on_click(update_point)
```

**Sources:** [doc/python/figurewidget.md:37-109](), [doc/python/click-events.md:36-71](), [doc/python/figurewidget-app.md:110-146]()

### FigureWidget Data Flow

```mermaid
graph TB
    subgraph "Python Entity Space"
        FW["go.FigureWidget"]
        BW["BaseFigureWidget"]
        AnyW["anywidget.AnyWidget"]
    end
    
    subgraph "JavaScript Entity Space"
        WB["widgetbundle.js"]
        PJS["plotly.js (v3.4.0)"]
    end
    
    FW -- "Inherits" --> BW
    BW -- "Uses" --> AnyW
    AnyW -- "Syncs state" --> WB
    WB -- "Renders via" --> PJS
```

**Sources:** [doc/python/figurewidget.md:43-51](), [plotly/package_data/widgetbundle.js:1](), [plotly/labextension/package.json:22]()

## Display Methods

### fig.show() Method

The `fig.show()` method is the primary interface for displaying figures. It delegates to `plotly.io.show()` which handles renderer selection and MIME bundle generation.

```python
import plotly.graph_objects as go
fig = go.Figure(data=go.Scatter(y=[1, 3, 2]))
fig.show()
```

**Sources:** [plotly/io/_renderers.py:369-424](), [doc/python/smoothing.md:111]()

### Automatic Display in Notebooks

When a `FigureWidget` or `Figure` is the last expression in a notebook cell, it displays automatically [doc/python/figurewidget.md:49-51](). For `FigureWidget`, this triggers the widget rendering pipeline; for `Figure`, it uses the `_repr_mimebundle_` protocol.

**Sources:** [doc/python/figurewidget.md:43-51](), [plotly/io/_renderers.py:183-196]()

## Configuration and Customization

### Available Notebook Renderers

| Renderer Name | Use Case | Implementation |
|---------------|----------|----------------|
| `plotly_mimetype` | JupyterLab/VSCode | `PlotlyRenderer` |
| `notebook` | Jupyter Notebook | `NotebookRenderer` |
| `colab` | Google Colab | `ColabRenderer` |
| `kaggle` | Kaggle | `KaggleRenderer` |

**Sources:** [plotly/io/_renderers.py:428-468](), [plotly/io/_base_renderers.py:394-595]()

### Federated Extension

The JupyterLab extension is now "federated," meaning it is distributed as a pre-built package in `plotly/labextension/` [plotly/labextension/package.json:33](). It registers itself as a `mimeExtension` [plotly/labextension/package.json:32]() and provides the necessary logic to render `application/vnd.plotly.v1+json` data using the bundled `plotly.js` library [plotly/labextension/package.json:22]().

**Sources:** [plotly/labextension/package.json:1-39](), [plotly/labextension/static/remoteEntry.d9ed7f5a4589fd6764e9.js:1]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plotly/tools.py](plotly/tools.py)

</details>



This document provides an overview of advanced plotly.py capabilities that extend beyond basic chart creation. These features enable complex multi-panel layouts, animated visualizations, interactive configuration, and programmatic figure manipulation.

**Scope**: This page introduces subplots, animations, interactive configuration, and figure manipulation methods. For detailed usage:
- Subplots and multi-panel figures: see [Subplots and Multi-Panel Figures](#6.1)
- Animations and frame-based visualizations: see [Animations](#6.2)  
- Interactive configuration options: see [Interactive Configuration](#6.3)
- Figure manipulation methods: see [Figure Manipulation Methods](#6.4)

For basic figure creation, see plotly.express ([High-Level API: Plotly Express](#3)) and graph_objects ([Low-Level API: Graph Objects](#4)).

## Advanced Feature Categories

```mermaid
graph TB
    subgraph "Multi-Panel Layouts"
        MakeSubplots["make_subplots()<br/>plotly.subplots module"]
        Specs["specs parameter<br/>colspan, rowspan"]
        SharedAxes["shared_xaxes<br/>shared_yaxes"]
        SecondaryY["secondary_y<br/>Multiple y-axes"]
    end
    
    subgraph "Animations"
        AnimFrame["animation_frame<br/>Plotly Express"]
        Frames["figure.frames<br/>Frame objects"]
        UpdateMenus["updatemenus<br/>Play/pause buttons"]
        Sliders["sliders<br/>Frame navigation"]
    end
    
    subgraph "Interactive Configuration"
        ConfigDict["config dict<br/>fig.show(config={...})"]
        Modebar["displayModeBar<br/>modeBarButtonsToAdd"]
        Dragmode["dragmode<br/>zoom, pan, draw"]
        ScrollZoom["scrollZoom<br/>doubleClickDelay"]
    end
    
    subgraph "Figure Manipulation"
        Update["update_layout()<br/>update_traces()"]
        Add["add_trace()<br/>add_shape()"]
        Select["select_traces()<br/>for_each_trace()"]
        AxisMethods["update_xaxes()<br/>update_yaxes()"]
    end
    
    MakeSubplots --> Specs
    MakeSubplots --> SharedAxes
    MakeSubplots --> SecondaryY
    
    AnimFrame --> Frames
    Frames --> UpdateMenus
    Frames --> Sliders
    
    ConfigDict --> Modebar
    ConfigDict --> Dragmode
    ConfigDict --> ScrollZoom
    
    Update --> AxisMethods
    Add --> Select
```

**Advanced Feature Architecture**

Sources: [plotly/tools.py:116-161](), [plotly/graph_objs/_figure.py:1-50]()

## Subplot System

The `make_subplots()` function creates figures with multiple coordinate systems arranged in a grid. Traces are added to specific subplot cells using `row` and `col` parameters. While the legacy `get_subplots` exists in `tools.py`, it is deprecated in favor of `make_subplots`.

```mermaid
graph LR
    MakeSubplots["make_subplots(rows=2, cols=2)"]
    Figure["BaseFigure instance"]
    Layout["layout.xaxis, layout.xaxis2<br/>layout.yaxis, layout.yaxis2"]
    AddTrace["add_trace(..., row=1, col=2)"]
    
    MakeSubplots --> Figure
    Figure --> Layout
    Figure --> AddTrace
    AddTrace --> |"references"| Layout
```

**Subplot Creation Flow**

| Function | Module | Purpose |
|----------|--------|---------|
| `make_subplots()` | `plotly.subplots` | Create multi-panel figure |
| `add_trace()` | `BaseFigure` | Add trace to specific subplot |
| `update_xaxes()` | `BaseFigure` | Update properties of x-axes |
| `update_yaxes()` | `BaseFigure` | Update properties of y-axes |

**Key subplot parameters**:
- `rows`, `cols`: Grid dimensions [plotly/tools.py:164-167]()
- `horizontal_spacing`, `vertical_spacing`: Gap between subplots [plotly/tools.py:170-183]()
- `shared_xaxes`, `shared_yaxes`: Boolean or list for axis sharing
- `subplot_titles`: List of titles for each subplot

Sources: [plotly/tools.py:116-192]()

## Animation Framework

Animations are created either using the `animation_frame` parameter in Plotly Express or by constructing `frames` explicitly with graph objects.

```mermaid
graph TB
    subgraph "Plotly Express Path"
        PXFunc["px.scatter(df, animation_frame='year')"]
        AutoFrames["Automatic frame generation<br/>One frame per unique value"]
    end
    
    subgraph "Graph Objects Path"
        ManualFrames["go.Frame(data=[...], name='frame1')"]
        FigFrames["fig.frames = [frame1, frame2, ...]"]
    end
    
    subgraph "Animation Controls"
        UpdateMenus["layout.updatemenus<br/>Play/pause buttons"]
        Sliders["layout.sliders<br/>Frame selector"]
    end
    
    subgraph "Frame Structure"
        FrameData["frame.data<br/>Trace updates"]
        FrameLayout["frame.layout<br/>Layout updates"]
        FrameName["frame.name<br/>Frame identifier"]
    end
    
    PXFunc --> AutoFrames
    AutoFrames --> UpdateMenus
    AutoFrames --> Sliders
    
    ManualFrames --> FigFrames
    FigFrames --> UpdateMenus
    FigFrames --> Sliders
    
    ManualFrames --> FrameData
    ManualFrames --> FrameLayout
    ManualFrames --> FrameName
```

**Animation System Architecture**

**Frame object structure**:
- `data`: List of trace objects or dicts with updated data
- `layout`: Dict with layout updates for this frame
- `name`: String identifier used by sliders and updatemenus
- `traces`: Indices of traces to update (optional)

Sources: [plotly/graph_objs/_figure.py:1-50]()

## Interactive Configuration

The `config` parameter passed to `fig.show()` controls interactive behavior, modebar appearance, and user interaction modes.

```mermaid
graph TB
    ShowMethod["fig.show(config={...})"]
    
    subgraph "Modebar Configuration"
        DisplayModebar["displayModeBar: true/false"]
        DisplayLogo["displaylogo: false"]
        ButtonsToRemove["modeBarButtonsToRemove: ['zoom']"]
        ButtonsToAdd["modeBarButtonsToAdd: ['drawrect']"]
    end
    
    subgraph "Interaction Modes"
        ScrollZoom["scrollZoom: true"]
        Dragmode["dragmode: 'pan'/'zoom'/'select'"]
        DoubleClick["doubleClickDelay: 300"]
        StaticPlot["staticPlot: false"]
    end
    
    subgraph "Export Configuration"
        ToImageOpts["toImageButtonOptions<br/>format, filename, scale"]
        Responsive["responsive: true/false"]
    end
    
    ShowMethod --> DisplayModebar
    ShowMethod --> DisplayLogo
    ShowMethod --> ButtonsToRemove
    ShowMethod --> ButtonsToAdd
    ShowMethod --> ScrollZoom
    ShowMethod --> Dragmode
    ShowMethod --> DoubleClick
    ShowMethod --> StaticPlot
    ShowMethod --> ToImageOpts
    ShowMethod --> Responsive
```

**Configuration System**

| Config Key | Type | Purpose |
|------------|------|---------|
| `scrollZoom` | boolean | Enable scroll wheel zooming |
| `displayModeBar` | boolean/string | Show modebar ('hover', true, false) |
| `modeBarButtonsToRemove` | list | Remove specific buttons |
| `modeBarButtonsToAdd` | list | Add drawing/editing buttons |
| `dragmode` | string | Default drag behavior |
| `toImageButtonOptions` | dict | Configure download button |
| `responsive` | boolean | Auto-resize with window |

Sources: [plotly/tools.py:5-10]()

## Figure Manipulation Methods

`BaseFigure` provides methods for programmatically modifying figures after creation. These methods enable batch updates, selective trace modification, and dynamic figure construction.

```mermaid
graph TB
    subgraph "Update Methods"
        UpdateLayout["update_layout(**kwargs)<br/>Merge into layout"]
        UpdateTraces["update_traces(patch, selector)<br/>Update matching traces"]
        UpdateXaxes["update_xaxes(**kwargs, row, col)<br/>Update x-axes"]
        UpdateYaxes["update_yaxes(**kwargs, row, col)<br/>Update y-axes"]
    end
    
    subgraph "Add Methods"
        AddTrace["add_trace(trace, row, col)"]
        AddShape["add_shape(dict, row, col)"]
        AddAnnotation["add_annotation(dict, row, col)"]
        AddHline["add_hline(y, row, col)"]
        AddVline["add_vline(x, row, col)"]
        AddHrect["add_hrect(y0, y1, row, col)"]
        AddVrect["add_vrect(x0, x1, row, col)"]
    end
    
    subgraph "Selection Methods"
        SelectTraces["select_traces(selector)<br/>Return matching traces"]
        ForEachTrace["for_each_trace(fn, selector)<br/>Apply function"]
        ForEachAnnotation["for_each_annotation(fn, selector)"]
        ForEachShape["for_each_shape(fn, selector)"]
    end
    
    subgraph "Selector Syntax"
        SelectorDict["dict: {'type': 'scatter'}"]
        SelectorFunc["function: lambda t: t.mode=='markers'"]
        SelectorInt["int: trace index"]
    end
    
    UpdateTraces --> SelectorDict
    UpdateTraces --> SelectorFunc
    SelectTraces --> SelectorInt
    
    ForEachTrace --> SelectorDict
    ForEachTrace --> SelectorFunc
```

**Figure Manipulation API**

**Update methods** modify existing figure properties:
- `update_layout(**kwargs)`: Updates layout attributes
- `update_traces(patch, selector=None, row=None, col=None, **kwargs)`: Updates trace properties
- `update_xaxes(**kwargs, selector=None, row=None, col=None)`: Updates x-axis properties
- `update_yaxes(**kwargs, selector=None, row=None, col=None)`: Updates y-axis properties

**Add methods** insert new elements:
- `add_trace(trace, row=None, col=None)`: Adds a trace to the figure
- `add_shape(type=None, row=None, col=None, **kwargs)`: Adds a shape
- `add_annotation(**kwargs)`: Adds an annotation

**Magic underscore notation** is supported across these methods, allowing users to update nested properties like `marker_color` instead of passing a dictionary `marker={'color': ...}`.

Sources: [plotly/tools.py:116-128]()

## Matplotlib Conversion

Plotly provides a utility to convert existing Matplotlib figures into Plotly figures using the `mpl_to_plotly` function. This relies on the `matplotlylib` module.

```python
from plotly.tools import mpl_to_plotly
import matplotlib.pyplot as plt

fig, ax = plt.subplots()
ax.plot([1, 2, 3], [10, 20, 30])

plotly_fig = mpl_to_plotly(fig)
```

**Conversion behavior**:
- `resize`: Optionally resize the figure to match Matplotlib dimensions [plotly/tools.py:97-98]()
- `strip_style`: Optionally remove Matplotlib-specific styling [plotly/tools.py:99-100]()
- `renderer`: Uses `PlotlyRenderer` to crawl the Matplotlib figure object [plotly/tools.py:93-96]()

Sources: [plotly/tools.py:59-111]()

---

# Page: Subplots and Multi-Panel Figures

# Subplots and Multi-Panel Figures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/python/builtin-colorscales.md](doc/python/builtin-colorscales.md)
- [doc/python/colorscales.md](doc/python/colorscales.md)
- [doc/python/discrete-color.md](doc/python/discrete-color.md)
- [doc/python/marker-style.md](doc/python/marker-style.md)
- [doc/python/multiple-axes.md](doc/python/multiple-axes.md)
- [doc/python/setting-graph-size.md](doc/python/setting-graph-size.md)
- [doc/python/subplots.md](doc/python/subplots.md)
- [doc/python/table.md](doc/python/table.md)
- [plotly/_subplots.py](plotly/_subplots.py)
- [plotly/tools.py](plotly/tools.py)
- [plotly/validator_cache.py](plotly/validator_cache.py)

</details>



## Purpose and Scope

This document covers the creation of figures containing multiple plotting areas (subplots) arranged in a grid or custom layout within a single figure. Subplots enable side-by-side or stacked comparisons of related data visualizations.

For information about creating multiple separate axes on a single plot (e.g., dual y-axis plots), see [Multiple Axes](#multiple-axes). For faceted plots created with Plotly Express, which internally use subplots, see [Plotly Express Faceting](#plotly-express-faceting).

## Core Subplot System

The subplot system in `plotly.py` allows users to create figures with multiple coordinate systems arranged in a grid layout. Each subplot occupies a cell in this grid and can contain traces, shapes, and annotations.

### Subplot Creation Flow

```mermaid
graph TB
    User["User Code"]
    MakeSubplots["make_subplots()"]
    Figure["Figure with subplot<br/>layout configured"]
    AddTrace["fig.add_trace()<br/>with row, col params"]
    UpdateAxes["fig.update_xaxes()<br/>fig.update_yaxes()<br/>with row, col params"]
    Display["fig.show()"]
    
    User --> MakeSubplots
    MakeSubplots --> Figure
    Figure --> AddTrace
    Figure --> UpdateAxes
    AddTrace --> Display
    UpdateAxes --> Display
    
    MakeSubplots -.creates.-> XAxis["xaxis, xaxis2, xaxis3, ..."]
    MakeSubplots -.creates.-> YAxis["yaxis, yaxis2, yaxis3, ..."]
    MakeSubplots -.creates.-> Domains["axis domains<br/>(positioning)"]
    
    AddTrace -.assigns trace to.-> XAxis
    AddTrace -.assigns trace to.-> YAxis
```

**Diagram: Subplot Creation and Configuration Flow**

Sources: [doc/python/subplots.md:47-71](), [plotly/_subplots.py:42-62]()

## The make_subplots Function

The `make_subplots()` function, defined in `plotly.subplots` (and historically exposed via `plotly.tools`), is the primary interface for creating multi-panel figures. It returns a `Figure` object with a pre-configured layout containing multiple axes.

### Function Location and Basic Signature

```mermaid
graph LR
    SubplotsModule["plotly._subplots module"]
    MakeSubplots["make_subplots()"]
    ToolsModule["plotly.tools module<br/>(deprecated wrapper)"]
    Figure["returns Figure with<br/>layout.xaxis, layout.xaxis2, ...<br/>layout.yaxis, layout.yaxis2, ..."]
    
    SubplotsModule --> MakeSubplots
    ToolsModule -.deprecated wrapper.-> MakeSubplots
    MakeSubplots --> Figure
```

**Diagram: make_subplots Module Location**

### Key Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `rows` | int | 1 | Number of rows in grid [plotly/_subplots.py:69-70]() |
| `cols` | int | 1 | Number of columns in grid [plotly/_subplots.py:72-73]() |
| `shared_xaxes` | bool/str | False | Share x-axes across columns, rows, or all [plotly/_subplots.py:75-80]() |
| `shared_yaxes` | bool/str | False | Share y-axes across columns, rows, or all [plotly/_subplots.py:82-87]() |
| `start_cell` | str | "top-left" | "top-left" or "bottom-left" numbering [plotly/_subplots.py:89-91]() |
| `horizontal_spacing`| float | 0.2/cols| Space between columns (0 to 1) [plotly/_subplots.py:103-104]() |
| `vertical_spacing` | float | 0.3/rows| Space between rows (0 to 1) [plotly/_subplots.py:109-110]() |
| `subplot_titles` | list | None | Titles for each subplot in row-major order [plotly/_subplots.py:115-116]() |
| `specs` | list of lists| None | Per-subplot types, spans, and spacing [plotly/_subplots.py:121-123]() |
| `column_widths` | list | None | Relative widths of columns [plotly/_subplots.py:194-195]() |
| `row_heights` | list | None | Relative heights of rows [plotly/_subplots.py:195-196]() |

Sources: [plotly/_subplots.py:42-212](), [doc/python/subplots.md:194-212]()

## Grid Layout System

Subplots are positioned in a grid using a row and column coordinate system. By default, the grid starts at the top-left with `(1,1)`, but this can be changed with the `start_cell` parameter to `bottom-left` [plotly/_subplots.py:89-97]().

### Axis Naming Convention

When `make_subplots()` creates a grid, it automatically generates axis objects with specific naming patterns. The first subplot uses `xaxis` and `yaxis`, while subsequent subplots use incrementing integers (e.g., `xaxis2`, `yaxis2`) [plotly/tools.py:191-192]().

```mermaid
graph TB
    MakeSubplots["make_subplots(rows=2, cols=2)"]
    
    Subplot11["Subplot (1,1)"]
    Subplot12["Subplot (1,2)"]
    Subplot21["Subplot (2,1)"]
    Subplot22["Subplot (2,2)"]
    
    Axis1["xaxis / yaxis"]
    Axis2["xaxis2 / yaxis2"]
    Axis3["xaxis3 / yaxis3"]
    Axis4["xaxis4 / yaxis4"]
    
    MakeSubplots --> Subplot11
    MakeSubplots --> Subplot12
    MakeSubplots --> Subplot21
    MakeSubplots --> Subplot22
    
    Subplot11 --> Axis1
    Subplot12 --> Axis2
    Subplot21 --> Axis3
    Subplot22 --> Axis4
```

**Diagram: Axis Naming for 2x2 Grid**

Sources: [plotly/tools.py:188-227](), [doc/python/subplots.md:108-126]()

## Adding Traces to Subplots

Traces are added to specific subplots using the `add_trace()` method with `row` and `col` parameters. The library internally maps these coordinates to the corresponding axis IDs [doc/python/subplots.md:59-62]().

### Trace Assignment Flow

```mermaid
graph LR
    AddTrace["fig.add_trace(trace, row=r, col=c)"]
    IdentifySubplot["Identify subplot<br/>at (r, c)"]
    GetAxes["Get xaxis and yaxis<br/>for that subplot"]
    SetTraceAxes["Set trace.xaxis='x{n}'<br/>trace.yaxis='y{n}'"]
    AppendTrace["Append trace<br/>to fig.data"]
    
    AddTrace --> IdentifySubplot
    IdentifySubplot --> GetAxes
    GetAxes --> SetTraceAxes
    SetTraceAxes --> AppendTrace
```

**Diagram: Trace-to-Subplot Assignment Process**

Sources: [doc/python/subplots.md:52-71](), [plotly/_subplots.py:16-22]()

## Subplot Specifications (specs)

The `specs` parameter allows fine-grained control over each subplot's properties, including spanning multiple cells and specifying subplot types [plotly/_subplots.py:121-123]().

### Available Spec Keys

| Key | Type | Default | Description |
|-----|------|---------|-------------|
| `type` | str | "xy" | Subplot type: "xy", "scene", "polar", "ternary", "domain", "mapbox", "map" [plotly/_subplots.py:148-154]() |
| `colspan` | int | 1 | Number of columns this subplot spans [plotly/_subplots.py:163-164]() |
| `rowspan` | int | 1 | Number of rows this subplot spans [plotly/_subplots.py:165-166]() |
| `secondary_y` | bool | False | Enable secondary y-axis for this subplot [plotly/_subplots.py:160-162]() |
| `l, r, t, b` | float | 0.0 | Padding around the cell [plotly/_subplots.py:167-170]() |

Sources: [plotly/_subplots.py:147-170](), [doc/python/subplots.md:264-280]()

## Shared Axes

Shared axes synchronize the range and zooming behavior across multiple subplots. `shared_xaxes` and `shared_yaxes` can be set to `True`, `'rows'`, `'columns'`, or `'all'` [plotly/_subplots.py:75-87]().

```mermaid
graph TB
    SharedX["shared_xaxes=True"]
    Col1["Column 1 subplots"]
    Col2["Column 2 subplots"]
    
    SharedX --> Col1
    SharedX --> Col2
    
    Col1 --> ShareX1["Share single x-axis"]
    Col2 --> ShareX2["Share single x-axis"]
```

**Diagram: Shared Axes Behavior**

Sources: [plotly/_subplots.py:75-87](), [doc/python/subplots.md:157-175]()

## Secondary Y-Axes

For subplots requiring two different scales on the same x-axis, the `secondary_y` spec is used. This is configured by passing `specs=[[{"secondary_y": True}]]` to `make_subplots()` [doc/python/multiple-axes.md:49-50]().

### Secondary Y-Axis Configuration

```mermaid
graph TB
    MakeSubplots["make_subplots(<br/>specs=[[{secondary_y: True}]])"]
    
    CreateAxes["Creates:<br/>xaxis, yaxis (primary)<br/>yaxis2 (secondary)"]
    
    AddPrimary["fig.add_trace(...,<br/>secondary_y=False)"]
    AddSecondary["fig.add_trace(...,<br/>secondary_y=True)"]
    
    MakeSubplots --> CreateAxes
    CreateAxes --> AddPrimary
    CreateAxes --> AddSecondary
    
    AddPrimary -.uses.-> yaxis["yaxis"]
    AddSecondary -.uses.-> yaxis2["yaxis2"]
```

**Diagram: Secondary Y-Axis Setup**

Sources: [doc/python/multiple-axes.md:43-76](), [plotly/_subplots.py:160-162]()

## Multiple Axes on Single Plots

Beyond grid-based subplots, `plotly.py` supports arbitrary axis placement using the low-level `layout` API. Axes can be "anchored" to other axes or "free" (positioned at a specific fraction of the figure) [doc/python/multiple-axes.md:189-213]().

### Key Axis Layout Properties
- `overlaying`: Set to an existing axis ID (e.g., `'y'`) to make the current axis overlay it [doc/python/multiple-axes.md:210]().
- `side`: Position the axis on the `'left'` or `'right'` [doc/python/multiple-axes.md:211]().
- `anchor`: Link the axis position to another axis (e.g., `'x'`) or set to `'free'` [doc/python/multiple-axes.md:209]().
- `position`: For free axes, the 0-1 coordinate where the axis line is drawn [doc/python/multiple-axes.md:212]().
- `autoshift`: Automatically reposition axes to avoid overlap (requires `anchor="free"`) [doc/python/multiple-axes.md:252]().

Sources: [doc/python/multiple-axes.md:151-252](), [plotly/validator_cache.py:37-45]()

## Plotly Express Faceting

Plotly Express (PX) provides a high-level interface for creating subplots based on data dimensions using `facet_row` and `facet_col` [doc/python/subplots.md:38-44]().

### Faceting Architecture

PX internally calls `make_subplots()` to generate the grid. You can further customize these facets using standard figure methods like `update_xaxes(row=1, col=1)` [doc/python/subplots.md:44]().

```mermaid
graph TB
    PXFunc["px.scatter(<br/>...,<br/>facet_row='var1',<br/>facet_col='var2')"]
    
    CallMakeSubplots["Internally calls<br/>make_subplots()"]
    AddTraces["Add traces for<br/>each data group"]
    
    PXFunc --> CallMakeSubplots
    CallMakeSubplots --> AddTraces
```

**Diagram: Plotly Express Faceting Process**

Sources: [doc/python/subplots.md:38-44](), [doc/python/marker-style.md:39-45]()

## Implementation Details

### Subplot Types and Trace Mapping
The library maintains a set of subplot types that are positioned via domains. Traces are associated with subplots either by a property matching the type (e.g., `scatter3d.scene`) or a generic `subplot` property (e.g., `scatterpolar.subplot`) [plotly/_subplots.py:11-23]().

### Validator System for Subplots
The `ValidatorCache` handles the dynamic property names generated by subplots (like `xaxis2`). It uses regex to match these to the base axis schema [plotly/validator_cache.py:37-45]().

```mermaid
graph LR
    Layout["Layout Object"]
    PropName["'xaxis2'"]
    Regex["Layout._subplotid_prop_re"]
    Validator["XaxisValidator"]
    
    Layout --> PropName
    PropName --> Regex
    Regex --> Validator
```

**Diagram: Dynamic Subplot Axis Validation**

Sources: [plotly/_subplots.py:1-32](), [plotly/validator_cache.py:30-45]()

---

# Page: Animations

# Animations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [_plotly_utils/basevalidators.py](_plotly_utils/basevalidators.py)
- [codegen/__init__.py](codegen/__init__.py)
- [codegen/datatypes.py](codegen/datatypes.py)
- [codegen/figure.py](codegen/figure.py)
- [codegen/utils.py](codegen/utils.py)
- [codegen/validators.py](codegen/validators.py)
- [doc/python/animations.md](doc/python/animations.md)
- [doc/python/candlestick-charts.md](doc/python/candlestick-charts.md)
- [doc/python/dropdowns.md](doc/python/dropdowns.md)
- [doc/python/figure-labels.md](doc/python/figure-labels.md)
- [doc/python/figure-structure.md](doc/python/figure-structure.md)
- [doc/python/interactive-html-export.md](doc/python/interactive-html-export.md)
- [doc/python/legend.md](doc/python/legend.md)
- [doc/python/orca-management.md](doc/python/orca-management.md)
- [doc/python/plot-data-from-csv.md](doc/python/plot-data-from-csv.md)
- [doc/python/plotly-express.md](doc/python/plotly-express.md)
- [doc/python/sankey-diagram.md](doc/python/sankey-diagram.md)
- [doc/python/static-image-export.md](doc/python/static-image-export.md)
- [doc/python/static-image-generation-migration.md](doc/python/static-image-generation-migration.md)
- [doc/python/styling-plotly-express.md](doc/python/styling-plotly-express.md)
- [plotly/animation.py](plotly/animation.py)
- [plotly/basedatatypes.py](plotly/basedatatypes.py)
- [plotly/basewidget.py](plotly/basewidget.py)
- [plotly/graph_objs/__init__.py](plotly/graph_objs/__init__.py)
- [tests/test_plotly_utils/validators/test_subplotid_validator.py](tests/test_plotly_utils/validators/test_subplotid_validator.py)

</details>



Animations in plotly.py enable the visualization of data changing over time or across categories by displaying a sequence of frames. This document covers creating animations using the high-level `animation_frame` parameter in Plotly Express, constructing frames manually with graph objects, and configuring animation controls including sliders and play/pause buttons (updatemenus).

## Animation Architecture

Animations are built on the concept of **frames**, where each frame represents a snapshot of the figure at a particular point in the animation sequence. The animation system includes three main components: the frame data, slider controls for navigation, and updatemenus for play/pause functionality.

### Animation Component Structure

```mermaid
graph TB
    Figure["BaseFigure Instance (plotly/basedatatypes.py)"]
    Frames["_frames property<br/>(list of Frame objects)"]
    Layout["_layout property"]
    Sliders["layout.sliders<br/>(frame navigation)"]
    UpdateMenus["layout.updatemenus<br/>(play/pause buttons)"]
    Transition["layout.transition<br/>(animation settings)"]
    
    Figure --> Frames
    Figure --> Layout
    Layout --> Sliders
    Layout --> UpdateMenus
    Layout --> Transition
    
    FrameObj["Frame Object (plotly/graph_objs/_frame.py)"]
    FrameData["frame.data<br/>(trace data for this frame)"]
    FrameName["frame.name<br/>(frame identifier)"]
    FrameLayout["frame.layout<br/>(layout updates)"]
    FrameTraces["frame.traces<br/>(trace indices to update)"]
    
    Frames --> FrameObj
    FrameObj --> FrameData
    FrameObj --> FrameName
    FrameObj --> FrameLayout
    FrameObj --> FrameTraces
```

**Animation Data Flow**

```mermaid
graph LR
    DataInput["Input Data (DataFrame/Narwhals)"]
    PXFunction["Plotly Express Function<br/>(plotly/express/_core.py)"]
    AnimationFrame["animation_frame parameter"]
    FrameGeneration["_make_animation_frames()"]
    FrameList["List of Frame Objects"]
    SliderGen["Automatic Slider Generation"]
    ButtonGen["Automatic Button Generation"]
    
    DataInput --> PXFunction
    AnimationFrame --> PXFunction
    PXFunction --> FrameGeneration
    FrameGeneration --> FrameList
    FrameGeneration --> SliderGen
    FrameGeneration --> ButtonGen
    
    FrameList --> FigFrames["fig.frames"]
    SliderGen --> LayoutSliders["fig.layout.sliders"]
    ButtonGen --> LayoutMenus["fig.layout.updatemenus"]
```

Sources: [plotly/basedatatypes.py:91-104](), [plotly/graph_objs/__init__.py:44-44](), [plotly/basewidget.py:46-46](), [doc/python/plotly-express.md:75-75]()

## Plotly Express Animations

Plotly Express provides the simplest way to create animations through the `animation_frame` and `animation_group` parameters. These parameters automatically generate frames, sliders, and play/pause controls.

### The animation_frame Parameter

The `animation_frame` parameter accepts a column name from the input data. Plotly Express creates one frame for each unique value in this column.

**Key Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| `animation_frame` | str | Column name to use for frame creation |
| `animation_group` | str | Column name to match objects across frames (essential for scatter plots) |
| `range_x` | list | Fixed x-axis range (prevents axis rescaling) |
| `range_y` | list | Fixed y-axis range (prevents axis rescaling) |

### Automatic Frame Generation
When `animation_frame` is specified, the internal Plotly Express engine:
1. Groups data by the unique values in the specified column.
2. Creates one `go.Frame` for each group.
3. Sets `layout.updatemenus` to include "Play" and "Pause" buttons using the `animate` method.
4. Populates `layout.sliders` with steps corresponding to each frame name.

Sources: [doc/python/plotly-express.md:75-75](), [doc/python/legend.md:49-49]()

## Graph Objects Manual Animation

For fine-grained control, frames can be manually constructed using `plotly.graph_objects.Frame`.

### Frame Structure

```mermaid
graph TB
    ManualFrames["Manual Frame Creation"]
    
    FrameDict["go.Frame() object"]
    DataProp["data parameter<br/>(list of trace objects)"]
    NameProp["name parameter<br/>(frame identifier)"]
    LayoutProp["layout parameter<br/>(layout update dict)"]
    TracesProp["traces parameter<br/>(indices to update)"]
    
    ManualFrames --> FrameDict
    FrameDict --> DataProp
    FrameDict --> NameProp
    FrameDict --> LayoutProp
    FrameDict --> TracesProp
    
    FigConstruction["Figure Construction"]
    InitialData["fig.data"]
    FramesList["fig.frames"]
    
    ManualFrames --> FigConstruction
    FigConstruction --> InitialTraces["Initial traces"]
    FigConstruction --> FramesList
```

### Frame Properties
- **`data`**: A list of trace objects (e.g., `go.Scatter`) defining the data state for the frame.
- **`name`**: A string identifier used by sliders to jump to this specific frame.
- **`layout`**: A dictionary of layout updates (e.g., updating a title) specific to this frame.
- **`traces`**: An optional list of integer indices specifying which traces in `fig.data` should be modified by this frame.

Sources: [plotly/graph_objs/__init__.py:44-44](), [plotly/graph_objs/__init__.py:213-213](), [codegen/datatypes.py:160-165]()

## Animation Controls: Sliders and Buttons

Animation controls are configured within the `layout` of a figure.

### Updatemenus (Play/Pause)
The `updatemenus` attribute handles buttons. For animations, the `method` is set to `"animate"`.

| Method | Role in Animations |
|--------|-------------------|
| `"animate"` | Starts or pauses the animation sequence [doc/python/dropdowns.md:41-41]() |
| `"relayout"` | Can be used to reset layout during or after animation [doc/python/dropdowns.md:39-39]() |

**Standard Play Button Configuration:**
```python
dict(label="Play",
     method="animate",
     args=[None, {"frame": {"duration": 500, "redraw": False}, "fromcurrent": True}])
```

### Sliders
Sliders allow manual navigation. Each `step` in the slider `args` points to a frame `name`.

Sources: [doc/python/dropdowns.md:37-41](), [doc/python/legend.md:159-159]()

## Animation Settings and Performance

Animation behavior is controlled by `frame` and `transition` dictionaries passed in the `args` of buttons or sliders.

### Redraw Behavior
The `redraw` boolean is critical for performance:
- **`redraw: False`**: Only updates specific data properties. Faster and smoother for most trace types.
- **`redraw: True`**: Redraws the entire canvas. Required for certain complex layout changes or specific trace types like `Sankey` [doc/python/sankey-diagram.md:42-42]().

### Transition Easing
Transitions between frames can use various easing functions (e.g., `"cubic-in-out"`, `"linear"`) to control the interpolation of data points.

### FigureWidget Limitations
In `BaseFigureWidget`, frames are not supported for interactive syncing with the frontend. If `frames` are detected during `BaseFigureWidget` initialization, an error is displayed [plotly/basewidget.py:109-110](). For animations in a widget context, one must manually update `data` or use `_py2js_animate` messages [plotly/basewidget.py:46-46]().

Sources: [plotly/basewidget.py:46-46](), [plotly/basewidget.py:109-110](), [doc/python/dropdowns.md:37-41]()

## Grid and Column API (v2 Animations)

Legacy animations utilized the `plotly.grid_objs` API. This involved uploading a "Grid" to the Plotly server where columns represented different time steps. In modern `plotly.py` (v3+), this has been superseded by the `frames` attribute on the `Figure` object, which works locally and does not require a server-side grid.

Sources: [codegen/datatypes.py:34-40](), [plotly/basedatatypes.py:74-83]()

---

# Page: Interactive Configuration

# Interactive Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/python/3d-axes.md](doc/python/3d-axes.md)
- [doc/python/3d-surface-plots.md](doc/python/3d-surface-plots.md)
- [doc/python/configuration-options.md](doc/python/configuration-options.md)
- [doc/python/custom-buttons.md](doc/python/custom-buttons.md)
- [doc/python/dropdowns.md](doc/python/dropdowns.md)
- [doc/python/horizontal-bar-charts.md](doc/python/horizontal-bar-charts.md)
- [doc/python/horizontal-vertical-shapes.md](doc/python/horizontal-vertical-shapes.md)
- [doc/python/images.md](doc/python/images.md)
- [doc/python/linear-fits.md](doc/python/linear-fits.md)
- [doc/python/performance.md](doc/python/performance.md)
- [doc/python/selections.md](doc/python/selections.md)
- [doc/python/shapes.md](doc/python/shapes.md)
- [doc/python/sliders.md](doc/python/sliders.md)
- [doc/python/text-and-annotations.md](doc/python/text-and-annotations.md)

</details>



## Purpose and Scope

This page documents the configuration system for controlling interactive features in Plotly figures. Configuration is specified via the `config` parameter to `fig.show()` or `fig.write_html()`, and controls aspects like the modebar (toolbar), zoom/pan behavior, shape drawing, download options, and other user interaction behaviors.

For information about layout-level styling and theming, see [Styling and Theming](#4.4). For information about rendering figures to different output formats, see [Rendering and Output](#5).

## Configuration System Overview

The configuration system provides control over the interactive behavior of rendered Plotly figures without modifying the underlying data or layout. Configuration options are passed as a dictionary to the `config` parameter and affect how users can interact with the figure in a web browser or Jupyter environment.

### Configuration Flow

Title: Configuration Data Flow
```mermaid
graph TD
    UserCode["User Code<br/>fig.show(config={...})"]
    ConfigDict["Configuration Dictionary<br/>{'{scrollZoom: True, displayModeBar: True, ...}'}"]
    PlotlyJS["plotly.js Renderer"]
    InteractiveFig["Interactive Figure<br/>in Browser/Notebook"]
    
    UserCode -->|"passes config"| ConfigDict
    ConfigDict -->|"serialized with figure"| PlotlyJS
    PlotlyJS -->|"applies configuration"| InteractiveFig
    
    ModbarConfig["Modebar Settings<br/>displayModeBar<br/>modeBarButtonsToAdd<br/>modeBarButtonsToRemove"]
    InteractionConfig["Interaction Settings<br/>scrollZoom<br/>doubleClickDelay<br/>dragmode"]
    ExportConfig["Export Settings<br/>toImageButtonOptions<br/>displaylogo"]
    
    ConfigDict --> ModbarConfig
    ConfigDict --> InteractionConfig
    ConfigDict --> ExportConfig
```

**Configuration Architecture**

Title: Natural Language to Code Entity Mapping (Configuration)
```mermaid
graph LR
    subgraph "Python Layer (Natural Language Space)"
        FigShow["fig.show()"]
        WriteHTML["fig.write_html()"]
        ConfigParam["config parameter"]
    end
    
    subgraph "Serialization (Code Entity Space)"
        JSONConfig["config serialized<br/>to JSON"]
    end
    
    subgraph "JavaScript Layer (Code Entity Space)"
        PlotConfig["Plotly.newPlot()<br/>config argument"]
        PlotlyJSConfig["plotly.js<br/>plot_config.js"]
    end
    
    FigShow --> ConfigParam
    WriteHTML --> ConfigParam
    ConfigParam --> JSONConfig
    JSONConfig --> PlotConfig
    PlotConfig --> PlotlyJSConfig
```

Sources: [doc/python/configuration-options.md:37-45]()

## Passing Configuration to Figures

Configuration is specified as a dictionary passed to the `config` parameter. If an option is not specified, the default value from `plotly.js` is used.

### Basic Configuration Example

```python
config = {
    'scrollZoom': True,
    'displayModeBar': True,
    'displaylogo': False
}

fig.show(config=config)
```

The same configuration dictionary can be passed to `fig.write_html()` for HTML export.

Sources: [doc/python/configuration-options.md:37-44](), [doc/python/configuration-options.md:52-64]()

## Modebar Configuration

The modebar is the toolbar that appears when hovering over a figure. It contains buttons for zooming, panning, selecting, downloading, and other interactions.

### Modebar Configuration Options

| Option | Type | Description | Default |
|--------|------|-------------|---------|
| `displayModeBar` | bool/string | Control modebar visibility: `True` (always), `False` (never), `'hover'` | `'hover'` |
| `displaylogo` | bool | Show/hide Plotly logo in modebar | `True` |
| `modeBarButtonsToRemove` | list[str] | List of button names to remove | `[]` |
| `modeBarButtonsToAdd` | list[str] | List of button names to add | `[]` |

Title: Modebar Visibility and Content Control
```mermaid
graph TB
    Modebar["Modebar Component"]
    
    subgraph "Visibility Control"
        DisplayAlways["displayModeBar: True<br/>Always visible"]
        DisplayHover["displayModeBar: 'hover'<br/>Show on hover (default)"]
        DisplayNever["displayModeBar: False<br/>Never visible"]
    end
    
    subgraph "Button Configuration"
        ButtonsRemove["modeBarButtonsToRemove<br/>Remove specific buttons"]
        ButtonsAdd["modeBarButtonsToAdd<br/>Add optional buttons"]
    end
    
    subgraph "Content Control"
        LogoShow["displaylogo: True<br/>Show Plotly logo"]
        LogoHide["displaylogo: False<br/>Hide Plotly logo"]
    end
    
    Modebar --> DisplayAlways
    Modebar --> DisplayHover
    Modebar --> DisplayNever
    Modebar --> ButtonsRemove
    Modebar --> ButtonsAdd
    Modebar --> LogoShow
    Modebar --> LogoHide
```

### Modebar Button Names

Buttons are identified by string names. Different chart types have different default buttons:

| Category | Button Names |
|----------|--------------|
| **High-level** | `zoom`, `pan`, `select`, `zoomIn`, `zoomOut`, `autoScale`, `resetScale` |
| **2D** | `zoom2d`, `pan2d`, `select2d`, `lasso2d`, `zoomIn2d`, `zoomOut2d`, `autoScale2d`, `resetScale2d`, `v1hovermode` |
| **Shape Drawing** | `drawline`, `drawopenpath`, `drawclosedpath`, `drawcircle`, `drawrect`, `eraseshape` |
| **3D** | `zoom3d`, `pan3d`, `orbitRotation`, `tableRotation`, `handleDrag3d`, `resetCameraDefault3d`, `resetCameraLastSave3d`, `hoverClosest3d` |
| **Geo** | `zoomInGeo`, `zoomOutGeo`, `resetGeo`, `hoverClosestGeo` |

Sources: [doc/python/configuration-options.md:106-125](), [doc/python/configuration-options.md:127-146](), [doc/python/configuration-options.md:205-216]()

## Interactive Mode Configuration

### Zoom and Pan Behavior

Users can enable scroll-based zooming via the `scrollZoom` config key.

```python
# Enable scroll zoom
config = {'scrollZoom': True}
fig.show(config=config)
```

### Responsiveness

By default, figures are responsive. This can be disabled to force fixed dimensions.

```python
config = {'responsive': False}
fig.show(config=config)
```

### Static Display

To prevent all user interactions and render a non-interactive chart, set `staticPlot`.

```python
config = {'staticPlot': True}
fig.show(config=config)
```

Sources: [doc/python/configuration-options.md:47-64](), [doc/python/configuration-options.md:66-87](), [doc/python/configuration-options.md:89-104]()

## Shape Drawing and Selections

Plotly supports both persistent selections and user-drawn shapes. These are controlled via a combination of `config` (to enable buttons) and `layout` (to style the interactions).

### Selections

Persistent selections can be added using **Box Select** and **Lasso Select** tools in the modebar. Styling for new selections is managed via `layout.newselection`.

```python
fig.update_layout(
    dragmode='select',
    newselection=dict(line=dict(color='blue'))
)
```

### Shape Drawing Architecture

Title: Natural Language to Code Entity Mapping (Shapes)
```mermaid
graph TB
    subgraph "Natural Language (Actions)"
        Draw["User draws shape"]
        Edit["User edits shape"]
        Style["Set default style"]
    end
    
    subgraph "Code Entities (Implementation)"
        AddButtons["config: modeBarButtonsToAdd"]
        DragMode["layout.dragmode"]
        NewShape["layout.newshape"]
        Editable["shape.editable"]
    end
    
    Draw --> AddButtons
    Draw --> DragMode
    Edit --> Editable
    Style --> NewShape
```

### Styling User-Drawn Shapes

The `layout.newshape` attribute defines the default appearance for shapes drawn by the user.

```python
fig.update_layout(
    dragmode='drawrect',
    newshape=dict(line_color='yellow', fillcolor='turquoise', opacity=0.5)
)
```

Sources: [doc/python/selections.md:35-41](), [doc/python/selections.md:103-119](), [doc/python/shapes.md:38-50](), [doc/python/shapes.md:658-702]()

## Download and Export Configuration

The camera icon on the modebar triggers a static image download. This behavior is customized via `toImageButtonOptions`.

```python
config = {
  'toImageButtonOptions': {
    'format': 'svg', # png, svg, jpeg, webp
    'filename': 'custom_image',
    'height': 500,
    'width': 700,
    'scale': 1 
  }
}
fig.show(config=config)
```

Setting `height` and `width` to `None` ensures the download matches the current rendered size of the figure.

Sources: [doc/python/configuration-options.md:166-203]()

## Interactive Controls: Buttons, Dropdowns, and Sliders

Beyond the modebar, Plotly supports custom UI elements added to the layout via `updatemenus` and `sliders`.

### Update Methods

These controls use specific methods to interact with the figure state:
- `restyle`: Modifies **data** or trace attributes.
- `relayout`: Modifies **layout** attributes.
- `update`: Modifies both **data and layout** attributes.
- `animate`: Controls [Animations](#6.2).

### Control Implementation

Title: UI Control Interaction Flow
```mermaid
graph LR
    Control["UI Control<br/>(Button/Dropdown/Slider)"]
    Method["Method<br/>(restyle/relayout/update)"]
    Args["Args<br/>(Target attributes)"]
    FigureState["Figure State<br/>(Data/Layout)"]
    
    Control --> Method
    Method --> Args
    Args --> FigureState
```

Sources: [doc/python/dropdowns.md:36-42](), [doc/python/custom-buttons.md:36-42](), [doc/python/sliders.md:84-90]()

---

# Page: Figure Manipulation Methods

# Figure Manipulation Methods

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

</details>



This page documents the methods available on `plotly.graph_objects.Figure` (and `go.FigureWidget`) for modifying figures after they have been created. These methods provide a convenient, chainable API for updating layout properties, trace properties, axes, and for adding or selecting traces.

For information about creating figures from scratch, see [Key Concepts](#1.2). For information about the underlying data structure, see [Figure Object](#2.1).

## Overview

The `BaseFigure` class provides several categories of manipulation methods:

| Method Category | Methods | Purpose |
|----------------|---------|---------|
| **Layout Updates** | `update_layout()`, `update_xaxes()`, `update_yaxes()` | Modify layout and axis properties |
| **Trace Updates** | `update_traces()`, `update()` | Modify properties of existing traces |
| **Trace Addition** | `add_trace()`, `add_traces()` | Add new traces to the figure |
| **Trace Selection** | `select_traces()`, `for_each_trace()` | Query and iterate over traces |
| **Subplot Helpers** | `add_hline()`, `add_vline()`, `add_hrect()`, `add_vrect()` | Add shapes spanning subplots |
| **Batch Operations** | `batch_update()`, `batch_animate()` | Group multiple updates together |

All update methods support **magic underscore notation**, allowing nested property updates with a flat syntax (e.g., `fig.update_layout(title_text="My Title")` instead of `fig.update_layout(title=dict(text="My Title"))`).

### Method Chaining

All manipulation methods return the figure instance, enabling method chaining:

```python
fig.update_layout(title="My Chart") \
   .update_xaxes(showgrid=False) \
   .update_traces(marker_size=10)
```

Sources: [plotly/basedatatypes.py:1892-3062]()

## Update Architecture

The following diagram illustrates how user-facing manipulation methods interact with internal validation and storage.

**Figure Update Logic Flow**
```mermaid
graph TB
    User["User Code"]
    
    subgraph "BaseFigure Methods"
        UpdateLayout["update_layout()"]
        UpdateTraces["update_traces()"]
        UpdateXAxes["update_xaxes()"]
        UpdateYAxes["update_yaxes()"]
        Update["update()"]
    end
    
    subgraph "Internal Processing"
        MagicUnderscore["_process_kwargs()<br/>Magic underscore expansion"]
        Validator["Property validators<br/>Type checking & coercion"]
        Props["_layout, _data<br/>Property storage"]
    end
    
    subgraph "State Updates"
        LayoutObj["_layout_obj"]
        DataObjs["_data_objs[i]"]
        Sync["_send_*_msg()<br/>(FigureWidget only)"]
    end
    
    User --> UpdateLayout
    User --> UpdateTraces
    User --> UpdateXAxes
    User --> UpdateYAxes
    User --> Update
    
    UpdateLayout --> MagicUnderscore
    UpdateTraces --> MagicUnderscore
    UpdateXAxes --> MagicUnderscore
    UpdateYAxes --> MagicUnderscore
    Update --> MagicUnderscore
    
    MagicUnderscore --> Validator
    Validator --> Props
    
    Props --> LayoutObj
    Props --> DataObjs
    
    LayoutObj --> Sync
    DataObjs --> Sync
```

Sources: [plotly/basedatatypes.py:1892-3062](), [plotly/basedatatypes.py:74-87]()

## Updating Layout Properties

### update_layout()

The `update_layout()` method updates properties of the figure's layout. It accepts keyword arguments using either standard nested dictionaries or magic underscore notation [doc/python/creating-and-updating-figures.md:300-350]().

```python
# Standard dictionary approach
fig.update_layout({
    'title': {'text': 'My Chart', 'font': {'size': 20}},
    'xaxis': {'title': 'X Axis'}
})

# Magic underscore notation (recommended)
fig.update_layout(
    title_text='My Chart',
    title_font_size=20,
    xaxis_title='X Axis'
)
```

The method signature is defined in `BaseFigure` [plotly/basedatatypes.py:1892-1933]():

```python
update_layout(dict1=None, overwrite=False, **kwargs)
```

**Parameters:**
- `dict1`: Optional dict of layout properties to update.
- `overwrite`: If `True`, replace entire layout; if `False` (default), merge with existing properties.
- `**kwargs`: Layout properties specified as keyword arguments.

Sources: [plotly/basedatatypes.py:1892-1933](), [doc/python/creating-and-updating-figures.md:300-350]()

### update_xaxes() and update_yaxes()

These methods update properties of x-axes and y-axes respectively. They are particularly useful for figures with subplots, as they can target specific axes or apply updates to all axes [doc/python/axes.md:175-230]().

```python
# Update all x-axes
fig.update_xaxes(showgrid=False, zeroline=True)

# Update x-axis in specific subplot (row 1, col 2)
fig.update_xaxes(title_text="Time", row=1, col=2)

# Update multiple axes with selector
fig.update_xaxes(showticklabels=False, col=1)
```

**Method Signature:**

```python
update_xaxes(patch=None, selector=None, overwrite=False, row=None, col=None, **kwargs)
update_yaxes(patch=None, selector=None, overwrite=False, row=None, col=None, **kwargs)
```

**Subplot Targeting:**
- If `row` and `col` are both `None`: updates the first axis (or all axes if figure has subplots) [plotly/basedatatypes.py:2020-2200]().
- If `row` or `col` is `"all"`: updates all axes in the specified row(s)/column(s).
- If `row` and `col` are integers: updates the specific subplot axis.

Sources: [plotly/basedatatypes.py:2020-2200](), [doc/python/axes.md:175-230]()

### Axis Targeting in Subplots

**Subplot Axis Targeting Logic**
```mermaid
graph LR
    subgraph "Subplot Grid (2x2)"
        S11["(1,1)<br/>xaxis, yaxis"]
        S12["(1,2)<br/>xaxis2, yaxis2"]
        S21["(2,1)<br/>xaxis3, yaxis3"]
        S22["(2,2)<br/>xaxis4, yaxis4"]
    end
    
    subgraph "Method Calls"
        Call1["update_xaxes(row=1, col=2)<br/>→ xaxis2"]
        Call2["update_yaxes(col=1)<br/>→ yaxis, yaxis3"]
        Call3["update_xaxes(row='all')<br/>→ all x-axes"]
    end
    
    Call1 -.targets.-> S12
    Call2 -.targets.-> S11
    Call2 -.targets.-> S21
    Call3 -.targets.-> S11
    Call3 -.targets.-> S12
    Call3 -.targets.-> S21
    Call3 -.targets.-> S22
```

Sources: [plotly/basedatatypes.py:2020-2200](), [doc/python/axes.md:175-230]()

## Updating Trace Properties

### update_traces()

The `update_traces()` method modifies properties of one or more traces in the figure [plotly/basedatatypes.py:1935-2018]().

```python
# Update all traces
fig.update_traces(marker_size=10, marker_color='red')

# Update specific trace by index
fig.update_traces(marker_size=15, selector=0)

# Update traces matching a selector function
fig.update_traces(
    marker_size=20,
    selector=lambda trace: trace.type == 'scatter'
)
```

**Selector Types:**

| Selector Type | Example | Behavior |
|---------------|---------|----------|
| Integer | `selector=0` | Update trace at index 0 |
| Dict | `selector={"type": "scatter"}` | Update traces with matching properties |
| Function | `selector=lambda t: t.name == "A"` | Update traces where function returns `True` |
| `None` | (default) | Update all traces |

Sources: [plotly/basedatatypes.py:1935-2018](), [plotly/basedatatypes.py:2537-2649]()

### update()

The `update()` method allows updating both traces and layout simultaneously. This is useful for atomic updates that affect multiple parts of the figure [plotly/basedatatypes.py:2997-3062]().

```python
# With magic underscore notation
fig.update(
    data_marker_size=10,
    layout_title_text='Updated Chart'
)
```

Sources: [plotly/basedatatypes.py:2997-3062]()

## Adding Traces

### add_trace()

The `add_trace()` method adds a single trace to the figure, optionally positioning it in a specific subplot [plotly/basedatatypes.py:2260-2344]().

```python
import plotly.graph_objects as go
fig = go.Figure()
# Add a scatter trace
fig.add_trace(go.Scatter(x=[1, 2, 3], y=[4, 5, 6], name='Series A'))
```

**Parameters:**
- `trace`: A trace instance (e.g., `go.Scatter()`, `go.Bar()`) or a dict.
- `row`, `col`: Target subplot coordinates.
- `secondary_y`: Whether to add to secondary y-axis.

Sources: [plotly/basedatatypes.py:2260-2344]()

### Trace Addition Flow

**Trace Registration Process**
```mermaid
graph TB
    AddTrace["add_trace(trace, row, col)"]
    
    subgraph "Validation"
        ValidateTrace["Validate trace object<br/>via _data_validator"]
        ValidateSubplot["Validate row/col<br/>if provided"]
    end
    
    subgraph "State Update"
        AppendData["Append to _data list"]
        AppendObjs["Append to _data_objs tuple"]
        CreateDefaults["Create _data_defaults entry"]
        Reparent["Set trace._parent = self<br/>Set trace._trace_ind"]
    end
    
    subgraph "Subplot Handling"
        CheckSubplot{"Figure has<br/>subplots?"}
        SetXYRef["Set trace xaxis/yaxis<br/>to subplot refs"]
    end
    
    AddTrace --> ValidateTrace
    ValidateTrace --> ValidateSubplot
    ValidateSubplot --> AppendData
    AppendData --> AppendObjs
    AppendObjs --> CreateDefaults
    CreateDefaults --> Reparent
    Reparent --> CheckSubplot
    CheckSubplot -->|Yes| SetXYRef
    CheckSubplot -->|No| Done["Return self"]
    SetXYRef --> Done
```

Sources: [plotly/basedatatypes.py:2260-2344]()

## Selecting and Iterating Over Traces

### select_traces()

The `select_traces()` method returns a tuple of traces matching the specified criteria [plotly/basedatatypes.py:2537-2649]().

```python
# Select all scatter traces
scatter_traces = fig.select_traces(selector={"type": "scatter"})
```

**Important:** When `selector=0`, it returns the first trace. Previously, this incorrectly returned an empty tuple, but this was fixed in v4.x [CHANGELOG.md:368]().

### for_each_trace()

The `for_each_trace()` method applies a function to each matching trace [plotly/basedatatypes.py:2651-2701]().

```python
# Apply function to all traces
fig.for_each_trace(lambda trace: trace.update(marker_size=10))
```

Sources: [plotly/basedatatypes.py:2537-2649](), [plotly/basedatatypes.py:2651-2701]()

## Magic Underscore Notation

Magic underscore notation is a syntactic convenience that allows nested property updates using flat keyword arguments [plotly/basedatatypes.py:74-87]().

### How It Works

The `_process_kwargs()` method converts magic underscore notation to nested dictionaries:
1. Split parameter name on underscores: `title_font_size` → `['title', 'font', 'size']`.
2. Build nested dict: `{'title': {'font': {'size': 20}}}`.

### Protected Property Names

Some property names contain underscores and should not be split. These are defined in `BaseFigure._valid_underscore_properties` [plotly/basedatatypes.py:408-417]():

```python
_valid_underscore_properties = {
    "error_x": "error-x",
    "error_y": "error-y",
    "paper_bgcolor": "paper-bgcolor",
    "plot_bgcolor": "plot-bgcolor",
}
```

Sources: [plotly/basedatatypes.py:74-87](), [plotly/basedatatypes.py:408-417]()

## Subplot Helper Methods

The `BaseFigure` class provides convenience methods for adding shapes that span multiple subplots [plotly/basedatatypes.py:3318-3740]().

### add_hline() and add_vline()

Add horizontal or vertical lines that extend infinitely across subplots [doc/python/axes.md:509-656]().

```python
# Add horizontal line at y=0 across all subplots
fig.add_hline(y=0, line_dash="dash", line_color="gray")
```

### add_hrect() and add_vrect()

Add horizontal or vertical rectangular regions [doc/python/axes.md:509-656]().

```python
# Add horizontal rectangle (shaded region)
fig.add_hrect(y0=20, y1=30, fillcolor="lightblue", opacity=0.3)
```

Sources: [plotly/basedatatypes.py:3318-3740](), [doc/python/axes.md:509-656]()

## Batch Updates and Context Managers

### batch_update()

For `FigureWidget` objects, the `batch_update()` context manager groups multiple updates into a single render operation, improving performance [plotly/basedatatypes.py:2806-2851]().

```python
with fig.batch_update():
    fig.update_layout(title_text="Batched Update")
    fig.update_traces(marker_size=10)
```

**Note:** This is only relevant for `FigureWidget`, not regular `Figure` objects [doc/python/renderers.md:46-49]().

Sources: [plotly/basedatatypes.py:2806-2851](), [plotly/basedatatypes.py:2853-2934]()

---

# Page: Integration with Other Tools

# Integration with Other Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/Makefile](doc/Makefile)
- [doc/what_about_dash.md](doc/what_about_dash.md)
- [plotly/exceptions.py](plotly/exceptions.py)
- [plotly/matplotlylib/__init__.py](plotly/matplotlylib/__init__.py)
- [plotly/utils.py](plotly/utils.py)

</details>



This page provides a high-level overview of how `plotly.py` integrates with external libraries, data sources, and web frameworks. Plotly is designed to be a versatile component within the broader Python data science ecosystem, acting as the visualization layer for data processed in other tools.

## Purpose and Scope

The integration capabilities of `plotly.py` allow users to:
- Convert legacy static plots (Matplotlib) into interactive web-based figures.
- Build complex, bidirectional interactive widgets within Jupyter environments.
- Embed analytical charts into production-grade web applications (Dash).
- Ingest data directly from diverse sources like SQL databases, cloud warehouses, and modern DataFrame libraries.

For details on the rendering engine that powers these displays, see [Renderers System](#5.1).

---

## Matplotlib Conversion (#7.1)

The `matplotlylib` module allows for the conversion of Matplotlib figure objects into Plotly JSON structures. This is primarily handled by a renderer that intercepts Matplotlib's drawing calls.

### Architecture: From Artist to Trace
The conversion system uses an `Exporter` to walk the Matplotlib "Artist" tree and a `PlotlyRenderer` to map those artists to Plotly traces.

| Matplotlib Entity | Plotly Entity | Mapping Logic |
| :--- | :--- | :--- |
| `matplotlib.lines.Line2D` | `scatter` (mode: 'lines') | [plotly/matplotlylib/renderer.py:390-420]() |
| `matplotlib.patches.Rectangle` | `bar` or `layout.shapes` | [plotly/matplotlylib/renderer.py:460-490]() |
| `matplotlib.axes.Axes` | `layout.xaxis` / `layout.yaxis` | [plotly/matplotlylib/renderer.py:220-260]() |

**Key Components:**
- `PlotlyRenderer`: The primary class that implements the `mplexporter` interface to build Plotly figures [plotly/matplotlylib/renderer.py:25-40]().
- `mpl_to_plotly`: The high-level utility function for end-users.

For details, see [Matplotlib Conversion](#7.1).

---

## Jupyter and Interactive Widgets (#7.2)

Plotly provides deep integration with the Jupyter ecosystem through `FigureWidget`. Unlike standard figures that are exported as static HTML/JavaScript, `FigureWidget` maintains a live link between the Python kernel and the browser.

### Bidirectional Communication
`FigureWidget` inherits from `ipywidgets.DOMWidget`, allowing it to sync properties. When a user zooms in the browser, the Python `layout.xaxis.range` is updated automatically.

```mermaid
graph LR
    subgraph "Python Kernel"
        FW["FigureWidget (BaseFigureWidget)"]
        Callback["Python Callback Functions"]
    end
    
    subgraph "Jupyter Front-end"
        PJS["plotly.js"]
        Comm["Jupyter Comm Channel"]
    end

    FW -- "Property Sync" --> Comm
    Comm -- "JSON Patches" --> PJS
    PJS -- "on_click / on_selection" --> Comm
    Comm -- "Execute" --> Callback
```
Sources: [plotly/basewidget.py:1-50](), [plotly/utils.py:112-130]()

For details, see [Jupyter and Interactive Widgets](#7.2).

---

## Dash Integration (#7.3)

[Dash](https://dash.plot.ly/) is the recommended framework for moving from a single plot to a full analytical application. Plotly figures are passed directly to the `figure` property of the `dcc.Graph` component.

### The Dash Pattern
In Dash, `plotly.py` figures are treated as declarative state. A Python callback returns a `go.Figure` object, which Dash serializes to JSON using the `PlotlyJSONEncoder` [plotly/utils.py:4-5]() and sends to the browser to be rendered by `plotly.js`.

```python
from dash import Dash, dcc, html
import plotly.graph_objects as go

app = Dash(__name__)
fig = go.Figure(data=[go.Bar(y=[2, 1, 3])])

app.layout = html.Div([
    dcc.Graph(figure=fig) # Direct integration
])
```
Sources: [doc/what_about_dash.md:10-26]()

For details, see [Dash Integration](#7.3).

---

## Database and Data Source Integration (#7.4)

Plotly Express is designed to ingest data from various formats. While it doesn't contain database drivers itself, it is optimized to work with the output of popular data tools.

### Data Ingestion Pipeline
Plotly utilizes the `Narwhals` integration to support multiple DataFrame backends (Pandas, Polars, PyArrow, etc.) without explicit dependencies on each.

```mermaid
graph TD
    DB[("SQL / Redshift / BigQuery")] -->|pd.read_sql| DF["pandas.DataFrame"]
    CSV["CSV / Parquet"] -->|pl.read_csv| PL["polars.DataFrame"]
    
    DF --> PX["plotly.express"]
    PL --> PX
    
    PX --> FIG["plotly.graph_objects.Figure"]
```

**Key Utilities:**
- `PlotlyJSONEncoder`: Handles the conversion of NumPy arrays, Pandas series, and Datetime objects into JSON-compatible formats [plotly/utils.py:4-5]().
- `image_array_to_data_uri`: Utility for embedding raw image data into figures [plotly/utils.py:5-5]().

For details, see [Database and Data Source Integration](#7.4).

---

## Summary Table of Integrations

| Tool | Integration Method | Primary Module/Class |
| :--- | :--- | :--- |
| **Matplotlib** | Figure Conversion | `plotly.matplotlylib` |
| **Jupyter** | Interactive Widgets | `plotly.graph_objects.FigureWidget` |
| **Dash** | Web Applications | `dcc.Graph(figure=fig)` |
| **Pandas/Polars** | Data Ingestion | `plotly.express` |
| **Datashader** | Large Scale Data | `plotly.figure_factory` (legacy) / PX |

Sources: [plotly/matplotlylib/__init__.py:1-17](), [doc/what_about_dash.md:1-27](), [plotly/utils.py:1-10]()

---

# Page: Matplotlib Conversion

# Matplotlib Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plotly/exceptions.py](plotly/exceptions.py)
- [plotly/matplotlylib/__init__.py](plotly/matplotlylib/__init__.py)
- [plotly/matplotlylib/mplexporter/tests/test_basic.py](plotly/matplotlylib/mplexporter/tests/test_basic.py)
- [plotly/matplotlylib/mplexporter/tests/test_utils.py](plotly/matplotlylib/mplexporter/tests/test_utils.py)
- [plotly/matplotlylib/mpltools.py](plotly/matplotlylib/mpltools.py)
- [plotly/matplotlylib/renderer.py](plotly/matplotlylib/renderer.py)
- [plotly/matplotlylib/tests/__init__.py](plotly/matplotlylib/tests/__init__.py)
- [plotly/matplotlylib/tests/test_renderer.py](plotly/matplotlylib/tests/test_renderer.py)
- [plotly/utils.py](plotly/utils.py)

</details>



This page documents the `matplotlylib` system in `plotly.py`, which enables the conversion of Matplotlib figure objects into interactive Plotly figures. This sub-system allows users to leverage existing Matplotlib plotting code while gaining the interactive features of the Plotly.js engine.

## Overview

The conversion process is centered around a "Crawler-Renderer" architecture. The system crawls a Matplotlib figure's artist tree (axes, lines, patches, text) and translates these elements into Plotly's JSON-schema-compliant structures.

### High-Level Data Flow

```mermaid
graph TD
    subgraph "Matplotlib Space"
        MPL_FIG["matplotlib.figure.Figure"]
        MPL_AX["matplotlib.axes.Axes"]
        MPL_ART["Artists (Line2D, Patch, Text)"]
    end

    subgraph "matplotlylib Engine"
        EXPORTER["mplexporter.Exporter"]
        RENDERER["PlotlyRenderer"]
        MPL_TOOLS["mpltools.py (Utilities)"]
    end

    subgraph "Plotly Space"
        GO_FIG["plotly.graph_objs.Figure"]
        GO_LAY["plotly.graph_objs.Layout"]
        GO_DATA["plotly.graph_objs.Data (Traces)"]
    end

    MPL_FIG --> EXPORTER
    EXPORTER -- "crawl_fig()" --> MPL_AX
    MPL_AX -- "crawl_ax()" --> MPL_ART
    
    EXPORTER -- "Dispatch calls" --> RENDERER
    RENDERER -- "Coordinate mapping" --> MPL_TOOLS
    
    RENDERER -- "Builds" --> GO_FIG
    GO_FIG --> GO_LAY
    GO_FIG --> GO_DATA
```
Sources: [plotly/matplotlylib/renderer.py:17-57](), [plotly/matplotlylib/mplexporter/exporter.py:17-40](), [plotly/matplotlylib/mpltools.py:1-6]()

## Core Architecture

The conversion logic is split between a generic exporter and a Plotly-specific renderer.

### The PlotlyRenderer Class
The `PlotlyRenderer` (defined in `plotly/matplotlylib/renderer.py`) inherits from a base `Renderer` class. It maintains the state of the conversion, including the target `plotly.graph_objs.Figure` and counters for axes.

| Attribute | Role |
|-----------|------|
| `self.plotly_fig` | The `go.Figure` object being populated. [plotly/matplotlylib/renderer.py:45]() |
| `self.axis_ct` | Counter to track and name subplots (e.g., `xaxis1`, `xaxis2`). [plotly/matplotlylib/renderer.py:50]() |
| `self.current_mpl_ax` | Reference to the Matplotlib axes currently being processed. [plotly/matplotlylib/renderer.py:47]() |
| `self.msg` | A log of the conversion process, accessible if `verbose=True`. [plotly/matplotlylib/renderer.py:54]() |

### System Entity Map

This diagram maps internal class names and functions to their roles in the conversion pipeline.

```mermaid
flowchart DT
    subgraph "Conversion Entities"
        direction LR
        M_TLS["plotly.tools.mpl_to_plotly"]
        P_REND["plotly.matplotlylib.renderer.PlotlyRenderer"]
        M_EXP["plotly.matplotlylib.mplexporter.Exporter"]
        MTLS["plotly.matplotlylib.mpltools"]
    end

    M_TLS -- "Instantiates" --> P_REND
    M_TLS -- "Initializes" --> M_EXP
    M_EXP -- "Invokes hooks on" --> P_REND
    P_REND -- "Uses conversion logic in" --> MTLS

    subgraph "Logic Entities"
        MTLS -- "convert_dash()" --> DASH["Line Dash Mapping"]
        MTLS -- "convert_symbol()" --> SYMB["Marker Mapping"]
        MTLS -- "hex_to_rgb()" --> COL["Color Conversion"]
    end
```
Sources: [plotly/matplotlylib/renderer.py:17-57](), [plotly/matplotlylib/mpltools.py:56-104](), [plotly/matplotlylib/mplexporter/exporter.py:17-40]()

## Implementation Details

### Figure and Axes Setup
When `open_figure` is called, the renderer calculates the figure dimensions by multiplying `figwidth`/`figheight` by the `dpi`. It also sets `autosize=False` to ensure the Plotly figure matches the Matplotlib source dimensions exactly. [plotly/matplotlylib/renderer.py:58-91]()

For subplots, `open_axes` handles the mapping of Matplotlib axes to Plotly subplots. It creates `go.layout.XAxis` and `go.layout.YAxis` objects, anchoring them to each other (e.g., `xaxis1` anchored to `yaxis1`). [plotly/matplotlylib/renderer.py:107-171]()

### Legend Handling
A significant improvement in recent versions is the support for native Plotly legends.
- If a Matplotlib legend is present and visible, the renderer sets `self.plotly_fig["layout"]["showlegend"] = True`. [plotly/matplotlylib/renderer.py:531-542]()
- When processing traces, if a legend is active, the renderer assigns the Matplotlib label to the Plotly trace's `name` property. [plotly/matplotlylib/renderer.py:498-502]()
- This avoids "fake" legend shapes (annotations/rectangles) and uses Plotly's interactive legend toggle. [plotly/matplotlylib/tests/test_renderer.py:5-35]()

### Coordinate and Domain Mapping
Matplotlib uses figure coordinates (0 to 1) for placement, while Plotly uses domains within the layout. `mpltools.py` provides critical math for this translation:
- `convert_x_domain` and `convert_y_domain`: Maps Matplotlib plot bounds to Plotly's `[0, 1]` domain space. [plotly/matplotlylib/mpltools.py:160-218]()
- `get_axes_bounds`: Determines the maximum extent of all axes to set global margins. [plotly/matplotlylib/mpltools.py:284-312]()

## Conversion Capabilities

| Element | Matplotlib Logic | Plotly Logic |
| :--- | :--- | :--- |
| **Lines** | `Line2D` objects | `go.Scatter` with `mode='lines'`. [plotly/matplotlylib/renderer.py:390-410]() |
| **Markers** | `Line2D` with markers | `go.Scatter` with `mode='markers'`. [plotly/matplotlylib/renderer.py:412-430]() |
| **Bars** | `BarContainer` | `go.Bar` traces. The system groups individual rectangles into single traces. [plotly/matplotlylib/renderer.py:201-240]() |
| **Text** | `Text` objects | `layout.annotations`. Includes support for `xlabel`, `ylabel`, and `title`. [plotly/matplotlylib/renderer.py:615-640]() |
| **Colors** | Hex/Named colors | Converted to `rgb()` or `rgba()` strings using `hex_to_rgb`. [plotly/matplotlylib/mpltools.py:107-142]() |

### Dash and Symbol Mapping
The system maintains static maps to translate visual styles:
- **Dash Patterns**: Maps strings like `'--'` or `'-.'` to Plotly's `'dashed'` or `'dashdot'`. [plotly/matplotlylib/mpltools.py:56-83]()
- **Symbols**: Maps Matplotlib markers (e.g., `'o'`, `'s'`, `'+'`) to Plotly equivalents (e.g., `'circle'`, `'square'`, `'cross'`). [plotly/matplotlylib/mpltools.py:94-104]()

## Limitations

1. **Images**: `imshow` support is limited. While `draw_image` exists in the renderer, complex RGB/RGBA image arrays may not translate perfectly. [plotly/matplotlylib/mplexporter/exporter.py:302-317]()
2. **Path Collections**: Complex collections (like those used in some specialized 3D plots or advanced scatter plots) are converted to multiple Scatter traces, which can impact performance for very large datasets. [plotly/matplotlylib/renderer.py:433-475]()
3. **Interactive Widgets**: Matplotlib `Slider` or `Button` widgets are not converted; users should use Plotly's `updatemenus` or Dash instead.
4. **Z-Order**: While the exporter attempts to respect `zorder`, Plotly's layering is primarily determined by trace order in the `data` array. [plotly/matplotlylib/mplexporter/exporter.py:176-188]()

## Usage and Utilities

The primary entry point is `plotly.tools.mpl_to_plotly`.

### Helper Functions
- **`node_generator`**: Recursively yields dictionaries and their paths within the figure structure, useful for deep inspection of the converted figure. [plotly/utils.py:132-163]()
- **`get_by_path`**: Retrieves nested values from the figure using a path tuple (e.g., `('data', 0, 'marker', 'color')`). [plotly/utils.py:165-184]()
- **`ElidedPrettyPrinter`**: A specialized printer used during conversion debugging to display large figure dictionaries without flooding the console. [plotly/utils.py:112-130]()

Sources: [plotly/utils.py:1-209](), [plotly/matplotlylib/renderer.py:1-560](), [plotly/matplotlylib/mpltools.py:1-450]()

---

# Page: Jupyter and Interactive Widgets

# Jupyter and Interactive Widgets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [_plotly_utils/basevalidators.py](_plotly_utils/basevalidators.py)
- [codegen/__init__.py](codegen/__init__.py)
- [codegen/datatypes.py](codegen/datatypes.py)
- [codegen/figure.py](codegen/figure.py)
- [codegen/utils.py](codegen/utils.py)
- [codegen/validators.py](codegen/validators.py)
- [doc/python/click-events.md](doc/python/click-events.md)
- [doc/python/figurewidget-app.md](doc/python/figurewidget-app.md)
- [doc/python/figurewidget.md](doc/python/figurewidget.md)
- [doc/python/peak-finding.md](doc/python/peak-finding.md)
- [doc/python/random-walk.md](doc/python/random-walk.md)
- [doc/python/smoothing.md](doc/python/smoothing.md)
- [plotly/animation.py](plotly/animation.py)
- [plotly/basedatatypes.py](plotly/basedatatypes.py)
- [plotly/basewidget.py](plotly/basewidget.py)
- [plotly/graph_objs/__init__.py](plotly/graph_objs/__init__.py)
- [tests/test_plotly_utils/validators/test_subplotid_validator.py](tests/test_plotly_utils/validators/test_subplotid_validator.py)

</details>



This page documents the technical implementation of `FigureWidget`, the integration with the `anywidget` framework, and the bidirectional communication protocol between the Python kernel and Jupyter frontend in `plotly.py`.

## Overview

`FigureWidget` is a specialized subclass of `BaseFigure` that implements the Jupyter widget protocol. Unlike standard `Figure` objects which render as static HTML/MIME bundles, `FigureWidget` maintains a live, stateful connection between the Python object and the rendered view in a notebook. This enables real-time updates to data and layout without re-rendering the entire figure, as well as Python-side handling of frontend events like clicks and selections.

```mermaid
flowchart TD
    subgraph "Python (Kernel Space)"
        FW["BaseFigureWidget (plotly/basewidget.py)"]
        Validators["Property Validators"]
        Callbacks["Event Callbacks (on_click, etc)"]
    end

    subgraph "Communication Bridge"
        AnyWidget["anywidget (Traitlets)"]
        SyncData["_widget_data / _widget_layout"]
        MsgProps["_py2js_* / _js2py_* properties"]
    end

    subgraph "Frontend (Browser Space)"
        WidgetBundle["widgetbundle.js"]
        PlotlyJS["plotly.js engine"]
        View["Interactive DOM Element"]
    end

    FW <--> AnyWidget
    AnyWidget <--> WidgetBundle
    WidgetBundle <--> PlotlyJS
    PlotlyJS <--> View
    FW -- "Trigger" --> Callbacks
```
Sources: [plotly/basewidget.py:12-16](), [plotly/basewidget.py:18-18]()

## FigureWidget Architecture

The `BaseFigureWidget` class inherits from both `BaseFigure` and `anywidget.AnyWidget` [plotly/basewidget.py:12-12](). It uses the `anywidget` framework to synchronize state and send messages via the Jupyter COMMS channel.

### Implementation of State Synchronization
The widget state is managed through `traitlets` properties tagged with `sync=True`. 

| Property | Type | Role |
| :--- | :--- | :--- |
| `_widget_data` | `List` | Stores the current state of traces as JSON-style dicts [plotly/basewidget.py:31-31](). |
| `_widget_layout` | `Dict` | Stores the current state of the layout [plotly/basewidget.py:30-30](). |
| `_config` | `Dict` | Stores the plotly.js configuration options [plotly/basewidget.py:32-32](). |

These properties are only synced with the frontend on full assignment (initial construction) [plotly/basewidget.py:25-29](). Subsequent incremental updates (e.g., changing a single marker color) are handled via the message properties described below.

Sources: [plotly/basewidget.py:12-32]()

### Bidirectional Message Protocol
Communication is performed by assigning values to specific "message properties". 

#### Python to JavaScript (Outbound)
To perform an operation like `relayout`, the Python side assigns a dictionary to the property and immediately resets it to `None` [plotly/basewidget.py:34-38]().
*   `_py2js_addTraces`: Add new traces to the plot [plotly/basewidget.py:42-42]().
*   `_py2js_restyle`: Update trace properties [plotly/basewidget.py:43-43]().
*   `_py2js_relayout`: Update layout properties [plotly/basewidget.py:44-44]().
*   `_py2js_update`: Simultaneous trace and layout update [plotly/basewidget.py:45-45]().
*   `_py2js_animate`: Trigger plotly.js animations [plotly/basewidget.py:46-46]().

#### JavaScript to Python (Inbound)
The frontend sends messages back to Python by updating these properties, which are monitored via `observe` handlers [plotly/basewidget.py:56-62]().
*   `_js2py_restyle`: Captures changes made via frontend controls (e.g., legend toggles) [plotly/basewidget.py:68-68]().
*   `_js2py_relayout`: Captures changes from zooming, panning, or tool clicks [plotly/basewidget.py:69-69]().
*   `_js2py_pointsCallback`: Delivers data for click, hover, and selection events [plotly/basewidget.py:71-71]().

Sources: [plotly/basewidget.py:34-71]()

## Interactive Callbacks

`FigureWidget` supports high-level Python callbacks for user interactions. These are implemented by processing the `_js2py_pointsCallback` message.

### Point Events (on_click, on_hover, on_unhover)
Traces within a `FigureWidget` provide methods to register callback functions. When a user interacts with a point, the frontend sends a message containing:
1.  The trace index.
2.  The point indices.
3.  The input device state (Shift/Alt/Ctrl keys) [plotly/basewidget.py:7-7]().

```mermaid
sequenceDiagram
    participant User
    participant Browser as "Plotly.js (Frontend)"
    participant Comm as "anywidget/Traitlets"
    participant Python as "Python Callback"

    User->>Browser: Clicks data point
    Browser->>Comm: Update _js2py_pointsCallback
    Comm->>Python: _handler_js2py_pointsCallback()
    Python->>Python: Execute registered on_click(trace, points, state)
```
Sources: [plotly/basewidget.py:7-7](), [plotly/basewidget.py:71-71]()

### Selection Events (on_selection, on_deselect)
When using the Lasso or Box select tools, the frontend sends the coordinates of the selection area. Python processes these into `LassoSelector` or `BoxSelector` objects [plotly/basewidget.py:7-7]().

## Implementation Details

### Data Serialization
Because Jupyter widgets communicate via JSON, large datasets (NumPy arrays) must be serialized efficiently. `plotly.py` uses custom serializers to handle these conversions.
*   **Validators**: The `_plotly_utils.basevalidators` module ensures that data assigned to the widget is compatible with the plotly.js schema [plotly/basewidget.py:6-6]().
*   **Subplot IDs**: The `SubplotidValidator` manages the unique identifiers for axes and subplots (e.g., `xaxis2`, `geo3`), ensuring that the frontend can route updates to the correct DOM sub-element [tests/test_plotly_utils/validators/test_subplotid_validator.py:2-2]().

### Code Generation for Widgets
The `FigureWidget` class is partially generated. The `codegen` system parses the `plot-schema.json` and generates the property-specific logic for the widget subclasses [plotly/basewidget.py:14-16]().
*   `codegen/figure.py` builds the class definition for `Figure` and `FigureWidget` [codegen/figure.py:15-25]().
*   `codegen/datatypes.py` creates the nested property structures (e.g., `fig.layout.xaxis`) that allow dot-notation access [codegen/datatypes.py:59-73]().

Sources: [plotly/basewidget.py:6-16](), [codegen/figure.py:15-25](), [codegen/datatypes.py:59-73]()

## Integration with anywidget

The transition to `anywidget` [plotly/basewidget.py:9-9]() allows the `FigureWidget` to bundle its own JavaScript assets. The ESM (ECMAScript Module) for the widget is located at `plotly/package_data/widgetbundle.js` [plotly/basewidget.py:18-18]().

This architecture removes the need for separate Jupyter extensions (like the legacy `plotlywidget` extension) and ensures that the version of the JavaScript frontend always matches the version of the Python library.

Sources: [plotly/basewidget.py:9-18]()

---

# Page: Dash Integration

# Dash Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [doc/Makefile](doc/Makefile)
- [doc/what_about_dash.md](doc/what_about_dash.md)

</details>



Dash is an open-source framework for building analytical web applications using Python, requiring no JavaScript. It is tightly integrated with the Plotly graphing library, allowing `plotly.py` figures to serve as the primary interactive component of the user interface [doc/what_about_dash.md:4-6]().

## Overview

Every figure created in `plotly.py`—whether via `plotly.express` or `plotly.graph_objects`—is compatible with Dash. Instead of calling `fig.show()`, the figure object is passed to the `figure` argument of the `dcc.Graph` component [doc/what_about_dash.md:10-16]().

The following diagram maps the relationship between the Plotly figure generation entities and the Dash application structure:

**Natural Language to Code Entity Mapping: Figure Integration**

```mermaid
graph LR
    subgraph "Plotly Entity Space"
        PX["plotly.express"]
        GO["plotly.graph_objects.Figure"]
        FIG["Figure Object"]
    end

    subgraph "Dash Entity Space"
        DCC["dash.dcc.Graph"]
        HTML["dash.html.Div"]
        APP["dash.Dash()"]
        CALLBACK["@app.callback"]
    end

    PX -- "returns" --> FIG
    GO -- "instantiates" --> FIG
    FIG -- "passed to 'figure' prop" --> DCC
    DCC -- "child of" --> HTML
    HTML -- "assigned to 'layout'" --> APP
    CALLBACK -- "updates 'figure' prop" --> DCC
```

Sources:
- [doc/what_about_dash.md:10-26]()
- [README.md:54-58]()

## Implementation Pattern

To integrate a figure into a Dash application, the `dash`, `dash_core_components` (as `dcc`), and `dash_html_components` (as `html`) libraries are used. The standard implementation pattern involves defining a layout and running the server [doc/what_about_dash.md:18-26]().

### Component Usage

The `dcc.Graph` component acts as the bridge between the Python figure object and the `plotly.js` rendering engine in the browser.

| Dash Component | Role in Integration | Plotly.py Relation |
| :--- | :--- | :--- |
| `dcc.Graph` | Container for the visualization | Receives `go.Figure` or `px` output via `figure` property |
| `app.layout` | Defines the UI structure | Hosts the `dcc.Graph` instance |
| `@app.callback` | Logic for reactivity | Returns new `Figure` objects based on inputs |

**Code Entity Interaction: Data Flow**

```mermaid
sequenceDiagram
    participant PY as "Python Script"
    participant PX as "plotly.express"
    participant FIG as "Figure Object"
    participant DCC as "dcc.Graph (Dash)"
    participant JS as "plotly.js (Browser)"

    PY->>PX: Call px.bar(data_frame, ...)
    PX-->>FIG: Return serialized JSON/Dict
    PY->>DCC: Instantiate(figure=FIG)
    DCC->>JS: Send JSON via Dash Renderer
    JS->>JS: Render SVG/WebGL in DOM
```

Sources:
- [doc/what_about_dash.md:12-23]()
- [README.md:54-56]()

## Callback Patterns

Dash applications become interactive through callbacks. A callback can take inputs (like a dropdown selection) and return a modified Plotly figure. This allows for dynamic filtering, re-styling, or data updates without refreshing the page [doc/what_about_dash.md:6-10]().

### Figure Update Flow

1. **Input Trigger**: A user interacts with a Dash component (e.g., `dcc.Slider`).
2. **Logic Execution**: The `@app.callback` function is triggered in the Python backend.
3. **Figure Re-generation**: The function uses `plotly.express` or `graph_objects` to create a new figure based on the input value.
4. **Output Update**: The new figure is sent to the `figure` property of the `dcc.Graph` component.

Sources:
- [doc/what_about_dash.md:10-26]()
- [CHANGELOG.md:19-23]() (Referencing plotly.js capabilities available in Dash)

## Development Environment

When developing Dash applications within interactive environments like Jupyter, specific configurations are recommended to avoid conflicts with the notebook's own display logic.

- **Reloader**: It is often necessary to set `use_reloader=False` when calling `app.run()` inside a Jupyter notebook to prevent the kernel from attempting to restart the server incorrectly [doc/what_about_dash.md:25-25]().
- **Renderer**: While `plotly.py` uses renderers (e.g., `notebook_connected`), Dash handles its own rendering via the browser-based Dash renderer [doc/Makefile:2-2]().

Sources:
- [doc/what_about_dash.md:25-25]()
- [doc/Makefile:2-2]()

## Summary of Integration Benefits

Integrating `plotly.py` with Dash provides several technical advantages:
- **State Management**: Dash manages the synchronization between the Python state and the browser UI.
- **Serialization**: Plotly figures are automatically converted to JSON for transport to the frontend [doc/what_about_dash.md:10-15]().
- **Performance**: Support for large datasets via WebGL traces (like `Scattergl`) is maintained when rendered through Dash [CHANGELOG.md:62-63]().

Sources:
- [doc/what_about_dash.md:4-26]()
- [CHANGELOG.md:62-63]()

---

# Page: Database and Data Source Integration

# Database and Data Source Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/python/county-choropleth.md](doc/python/county-choropleth.md)
- [doc/python/facet-plots.md](doc/python/facet-plots.md)
- [doc/python/figure-factories.md](doc/python/figure-factories.md)
- [doc/python/graphing-multiple-chart-types.md](doc/python/graphing-multiple-chart-types.md)
- [doc/python/marginal-plots.md](doc/python/marginal-plots.md)
- [doc/python/pandas-backend.md](doc/python/pandas-backend.md)
- [doc/python/px-arguments.md](doc/python/px-arguments.md)
- [doc/python/ternary-contour.md](doc/python/ternary-contour.md)
- [doc/python/trisurf.md](doc/python/trisurf.md)
- [doc/python/wide-form.md](doc/python/wide-form.md)

</details>



## Purpose and Scope

This page documents connecting `plotly.py` to various data sources, including relational databases (Redshift, PostgreSQL), cloud data warehouses (BigQuery), and file-based stores (CSV, Parquet). Plotly.py is database-agnostic; it does not include built-in database connectors but accepts data as standard Python structures (lists, dictionaries, NumPy arrays) and DataFrames (pandas, Polars, PyArrow).

For detailed technical implementation of how `plotly.express` processes these inputs using the Narwhals abstraction layer, see [Data Input and Processing](#3.6).

## Overview: Plotly's Data Architecture

Plotly.py separates data acquisition from visualization. Users leverage standard Python libraries to load data and then pass that data to Plotly functions. `plotly.express` functions natively support multiple DataFrame types using [Narwhals](https://narwhals-dev.github.io/narwhals/) [doc/python/px-arguments.md:122-125]().

### Data Flow Architecture

Title: "Data Integration Flow"
```mermaid
graph TB
    subgraph "External Data Sources"
        RDB["Relational Databases<br/>(PostgreSQL, MySQL, Redshift)"]
        CDW["Cloud Data Warehouses<br/>(BigQuery, Snowflake)"]
        Files["File Sources<br/>(CSV, Excel, Parquet)"]
        Internal["px.data Built-in Datasets"]
    end
    
    subgraph "Python Connection Libraries"
        Psycopg2["psycopg2 / SQLAlchemy"]
        PandasGBQ["pandas-gbq"]
        PandasIO["pd.read_csv() / pd.read_parquet()"]
        PXData["px.data.iris() / px.data.tips()"]
    end
    
    subgraph "Data Structures (Memory)"
        DataFrames["DataFrames<br/>(pandas, Polars, PyArrow, cuDF)"]
        Interchange["Dataframe Interchange Protocol"]
        Arrays["NumPy / Lists"]
    end
    
    subgraph "Plotly APIs"
        Narwhals["Narwhals Abstraction Layer"]
        PX["plotly.express Functions"]
        GO["plotly.graph_objects Traces"]
    end
    
    RDB --> Psycopg2
    CDW --> PandasGBQ
    Files --> PandasIO
    Internal --> PXData
    
    Psycopg2 --> DataFrames
    PandasGBQ --> DataFrames
    PandasIO --> DataFrames
    PXData --> DataFrames
    
    DataFrames --> Narwhals
    Interchange --> Narwhals
    Narwhals --> PX
    DataFrames --> GO
    Arrays --> GO
    
    PX --> Figure["plotly.graph_objects.Figure"]
    GO --> Figure
```
Sources: [doc/python/px-arguments.md:36-55](), [doc/python/px-arguments.md:120-128]()

## Supported Data Formats

Plotly Express (`px`) functions operate on long-form, wide-form, and mixed-form data [doc/python/px-arguments.md:62-70]().

| Data Format | px Support | go Support | Notes |
|-------------|------------|------------|-------|
| pandas DataFrame | Native | Native | Most common format |
| Polars DataFrame | Native | Manual | Supported via Narwhals in `px` [doc/python/px-arguments.md:151-153]() |
| PyArrow Table | Native | Manual | Supported via Narwhals in `px` [doc/python/px-arguments.md:124-125]() |
| PySpark | Internal Conv | Manual | Converted to pandas internally by `px` [doc/python/px-arguments.md:128-128]() |
| NumPy arrays | Indirect | Native | Often used for matrix data in `px.imshow` [doc/python/wide-form.md:41-41]() |

### Long-form vs. Wide-form Data
*   **Long-form (Tidy):** One row per observation, one column per variable. Every `px` function supports this [doc/python/px-arguments.md:66-70]().
*   **Wide-form:** One row per value of the first variable, one column per value of the second. Supported by 2D-Cartesian functions like `px.scatter`, `px.line`, and `px.bar` [doc/python/px-arguments.md:70-70]().

Sources: [doc/python/px-arguments.md:62-87](), [doc/python/wide-form.md:43-53]()

## Database Connection Patterns

### Pattern 1: Cloud Data Warehouses (BigQuery/Redshift)

Title: "Cloud Data Warehouse to Plotly Express"
```mermaid
graph LR
    subgraph "BigQuery / Redshift"
        SQL["SQL Query"]
    end
    
    subgraph "Processing"
        Connector["Connector<br/>(pandas-gbq / psycopg2)"]
        DF["DataFrame<br/>(pandas/Polars)"]
    end
    
    subgraph "Visualization"
        PX_Func["px.scatter / px.bar"]
        Output["Interactive Figure"]
    end
    
    SQL --> Connector
    Connector --> DF
    DF --> PX_Func
    PX_Func --> Output
```

### Pattern 2: Geographic and Matrix Data
Certain data sources provide specialized formats:
*   **GeoJSON/GeoDataFrames:** Used for `px.choropleth` and `px.choropleth_mapbox` [doc/python/wide-form.md:41-41]().
*   **FIPS Codes:** Legacy USA County Choropleths use FIPS ID regulated by the US Federal Government [doc/python/county-choropleth.md:63-67]().

Sources: [doc/python/wide-form.md:37-41](), [doc/python/county-choropleth.md:63-67]()

## Data Preparation Best Practices

### 1. Handling Large Datasets (Faceting)
When a dataset contains many unique values for a dimension, use `facet_col` and `facet_row` to create "small multiples" (Trellis plots) [doc/python/facet-plots.md:39-42]().
*   Use `facet_col_wrap` to prevent horizontal overcrowding [doc/python/facet-plots.md:68-69]().
*   Use `matches=None` on axes if subplots require independent scales [doc/python/facet-plots.md:165-171]().

### 2. Using Pandas as a Plotting Backend
Instead of importing `plotly.express` directly, you can set Plotly as the backend for pandas. This allows calling `.plot()` directly on DataFrames loaded from databases [doc/python/pandas-backend.md:38-40]().

```python
import pandas as pd
pd.options.plotting.backend = "plotly"
# df loaded from SQL
fig = df.plot(kind='bar') 
```
Sources: [doc/python/pandas-backend.md:42-49](), [doc/python/facet-plots.md:39-74]()

### 3. Combining Multiple Sources
Plotly figures support adding traces from different data sources into a single figure using `add_trace()` [doc/python/graphing-multiple-chart-types.md:47-49]().

```python
import plotly.express as px
# Data source A (Line)
fig = px.line(df_a, x="date", y="sales")
# Data source B (Bar)
fig.add_bar(x=df_b["date"], y=df_b["targets"])
```
Sources: [doc/python/graphing-multiple-chart-types.md:52-57]()

## Summary of Integration Workflows

| Source Type | Recommended Library | Plotly Entry Point |
|-------------|---------------------|--------------------|
| SQL Databases | `SQLAlchemy` + `pandas` | `px.bar(df, ...)` |
| CSV/Excel | `pandas` / `Polars` | `px.scatter(df, ...)` |
| BigQuery | `pandas-gbq` | `px.line(df, ...)` |
| Parquet | `pyarrow` / `fastparquet` | `px.histogram(df, ...)` |
| GeoData | `geopandas` | `px.choropleth(gdf, ...)` |

Sources: [doc/python/px-arguments.md:120-135](), [doc/python/wide-form.md:37-41](), [doc/python/pandas-backend.md:38-41]()

---

# Page: Development and Contribution

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [MIGRATION_GUIDE.md](MIGRATION_GUIDE.md)
- [RELEASE.md](RELEASE.md)
- [doc/README.md](doc/README.md)
- [plotly/figure_factory/README.md](plotly/figure_factory/README.md)
- [tests/test_optional/test_px/test_px_input.py](tests/test_optional/test_px/test_px_input.py)

</details>



## Purpose and Scope

This page provides a comprehensive guide for developers who want to contribute to `plotly.py`. It covers the development environment setup, repository structure, contribution workflow, code quality standards, and the CI/CD pipeline that ensures code quality. 

For detailed information about specific aspects of development:
- Testing infrastructure and pytest usage: see [Testing Infrastructure](#8.1)
- Documentation building and the Sphinx/Jupyter pipeline: see [Documentation System](#8.2)
- Performance considerations for data serialization and optimization: see [Performance Optimization](#8.3)

---

## Development Environment Setup

### Prerequisites and Installation

The `plotly.py` repository uses modern Python tooling with `uv` for fast dependency management and virtual environment creation. The project supports Python 3.8 through 3.12+ in CI [ .circleci/config.yml:11-14 ]().

**Installation Steps:**

```bash
# Clone the repository
git clone https://github.com/your_github_id/plotly.py.git
cd plotly.py

# Install uv (package manager)
curl -LsSf https://astral.sh/uv/install.sh | sh

# Create virtual environment
uv venv --python 3.12
source .venv/bin/activate

# Install development dependencies (Editable install)
uv sync --extra dev
```

### Dependency Groups

The project organizes dependencies into several optional groups within `pyproject.toml` [ CONTRIBUTING.md:146-147 ]():

| Group | Purpose | Key Packages |
|-------|---------|--------------|
| `dev_core` | Core testing and code quality | `pytest`, `ruff` [ .circleci/config.yml:151-155 ]() |
| `dev_optional` | Full feature testing | `pandas`, `numpy`, `kaleido`, `narwhals`, `pyarrow` [ .circleci/config.yml:126-129 ]() |
| `dev` | General development | Includes core and optional requirements [ CONTRIBUTING.md:112-120 ]() |

Sources: [CONTRIBUTING.md:88-120](), [.circleci/config.yml:23-29]()

---

## Repository Structure Overview

### System Architecture to Code Entity Map

The following diagram bridges the high-level system components to their specific locations in the codebase.

**Codebase Entity Map**
```mermaid
graph TB
    subgraph "Natural Language Space"
        CoreLogic["Core Figure Logic"]
        HighLevelAPI["High-Level API (PX)"]
        LowLevelAPI["Low-Level API (GO)"]
        DataHandling["Data Processing"]
        RenderSystem["Rendering & I/O"]
    end

    subgraph "Code Entity Space"
        basedatatypes["plotly/basedatatypes.py<br/>BaseFigure class"]
        express["plotly/express/<br/>_core.py"]
        graph_objs["plotly/graph_objects.py<br/>Generated from codegen/"]
        narwhals["Narwhals integration<br/>test_px_input.py"]
        io_mod["plotly/io/<br/>_renderers.py"]
    end

    CoreLogic --- basedatatypes
    HighLevelAPI --- express
    LowLevelAPI --- graph_objs
    DataHandling --- narwhals
    RenderSystem --- io_mod

    style basedatatypes stroke-dasharray: 5 5
    style graph_objs stroke-dasharray: 5 5
```

### Key Directories

- **`plotly/`**: Main package source code.
  - **`graph_objects/`**: (often imported as `go`) generated from the `plotly.js` schema via the `codegen/` system [ CONTRIBUTING.md:19-22 ]().
  - **`express/`**: (imported as `px`) high-level API logic [ CONTRIBUTING.md:28-30 ]().
  - **`io/`**: Interface for displaying, reading, and writing figures [ CONTRIBUTING.md:34-35 ]().
- **`codegen/`**: Contains the scripts that transform the `plotly.js` JSON schema into Python classes [ CONTRIBUTING.md:22 ]().
- **`tests/`**: Organized by category: `test_core`, `test_optional`, `test_io`, and `test_init` [ .circleci/config.yml:75-113 ]().
- **`doc/`**: Documentation source files, including tutorials and API reference [ doc/README.md:5-10 ]().

Sources: [CONTRIBUTING.md:19-41](), [doc/README.md:1-15]()

---

## Contribution Workflow

### Git and PR Workflow

```mermaid
graph LR
    "git checkout -b branch" --> "Edit Code"
    "Edit Code" --> "ruff check ."
    "ruff check ." --> "pytest tests/"
    "pytest tests/" --> "git push origin branch"
    "git push origin branch" --> "Open PR"
    "Open PR" --> "CI Pipeline"
```

1. **Branching**: Never work on `main` directly. Use `git checkout -b your-branch` [ CONTRIBUTING.md:156-163 ]().
2. **Development**: If modifying `js/` components, run `npm run build` [ CONTRIBUTING.md:130-135 ]().
3. **Formatting**: Run `ruff check .` to ensure compliance with project style [ CONTRIBUTING.md:150-151 ]().
4. **Pull Request**: Fill out the PR template, linking the relevant issue and providing a demo [ .github/pull_request_template.md:7-17 ]().

Sources: [CONTRIBUTING.md:156-168](), [.github/pull_request_template.md:1-31]()

---

## CI/CD Pipeline Architecture

### CircleCI Workflow

The project uses CircleCI to validate contributions across a matrix of Python and dependency versions.

**CI Job Map**
```mermaid
graph TD
    subgraph "Validation Jobs"
        ruff_job["check-code-formatting<br/>ruff format --check"]
    end

    subgraph "Test Matrix"
        core_py["test_core_py<br/>tests/test_core"]
        opt_py["test_optional_py<br/>tests/test_optional"]
        kaleido_v0["test_kaleido_v0<br/>kaleido==0.2.1"]
    end

    subgraph "Visual Regression"
        percy_job["python_311_percy<br/>Visual Diff (Percy)"]
    end

    ruff_job --> core_py
    core_py --> opt_py
    opt_py --> percy_job
    opt_py --> kaleido_v0
```

### Test Categories

- **Core Tests**: Run via `python -m pytest tests/test_core` [ .circleci/config.yml:40 ]().
- **Optional Tests**: Covers integrations like `pandas`, `polars`, and `pyarrow` [ .circleci/config.yml:90 ]().
- **Initialization Tests**: Verifies `test_init/test_lazy_imports.py` to ensure heavy dependencies aren't imported on startup [ .circleci/config.yml:110-113 ]().
- **Visual Regression**: Uses `percy` to detect rendering regressions in `plotly-express.py` across different `pandas` versions [ .circleci/config.yml:204-242 ]().

Sources: [.circleci/config.yml:17-113](), [.circleci/config.yml:204-242]()

---

## Documentation Build System

The documentation is split into two primary components:

1. **Tutorials (`doc/python/`)**: Markdown files handled via `jupytext`. They are executed and converted to static HTML [ doc/README.md:15-18 ]().
2. **API Reference (`doc/apidoc/`)**: Generated using `Sphinx` and the `autodoc` extension from Python docstrings [ doc/README.md:80-83 ]().

For detailed instructions on the build pipeline, see [Documentation System](#8.2).

Sources: [doc/README.md:15-85]()

---

## Release Process

Releases involve a strict manual QA step for Jupyter environments since automated testing for Jupyter is not currently available [ RELEASE.md:49 ]().

1. **Version Update**: Update `pyproject.toml`, `CHANGELOG.md`, and `CITATION.cff` [ RELEASE.md:25-32 ]().
2. **Manual QA**: Install the generated `.whl` and verify `go.Figure()` and `go.FigureWidget()` render correctly in both JupyterLab and Jupyter Notebook [ RELEASE.md:61-88 ]().
3. **Publication**: Use `twine upload` to push artifacts to PyPI [ RELEASE.md:107-109 ]().

Sources: [RELEASE.md:21-109]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [.github/workflows/check-js-build.yml](.github/workflows/check-js-build.yml)
- [.github/workflows/test-release.yml](.github/workflows/test-release.yml)
- [.gitignore](.gitignore)
- [tests/test_optional/test_px/test_px_input.py](tests/test_optional/test_px/test_px_input.py)

</details>



## Purpose and Scope

This page documents the testing infrastructure for `plotly.py`, including test organization, execution frameworks, CI/CD pipelines, and environment matrix testing. It covers how tests are categorized, executed locally and in continuous integration, and how different dependency configurations are validated.

For information about the code generation system that produces tested artifacts, see [Code Generation](). For development setup and contribution guidelines, see [Development and Contribution]().

---

## Overview

The `plotly.py` testing infrastructure is built on `pytest` and executes across multiple Python versions (3.8-3.13) with varying dependency configurations. Tests are organized into distinct categories that can be run independently, with different dependency requirements for each category.

### Test Categories

| Category | Purpose | Location | Dependencies |
|----------|---------|----------|--------------|
| **Core** | Tests that do not require optional dependencies | `tests/test_core/` | Minimal (no pandas, numpy, etc.) |
| **Optional** | Tests requiring optional dependencies like pandas, numpy, narwhals | `tests/test_optional/` | Full optional dependencies |
| **I/O** | Tests for rendering and image export functionality | `tests/test_io/` | Kaleido, browser tools |
| **Utils** | Tests for utility modules | `tests/test_plotly_utils/` | Optional dependencies |
| **Init** | Tests for import behavior and lazy loading | `test_init/` | Varies |

**Sources:** [.circleci/config.yml:17-113]()

---

## Test Execution Framework

### Pytest Configuration

The project uses `pytest` as its primary testing framework. Tests are executed using the standard pytest command pattern:

```bash
python -m pytest tests/test_core
python -m pytest tests/test_optional
python -m pytest tests/test_io
```

**Test Discovery:** Pytest automatically discovers test files matching the pattern `test_*.py` and test functions/methods matching `test_*`.

**Sources:** [.circleci/config.yml:38-103]()

### Test Parameterization

Tests extensively use pytest's parametrization features to run the same test logic across multiple input configurations, such as different data backends (Pandas, Polars, Pyarrow, etc.):

```python
@pytest.mark.parametrize("backend", ["pandas", "polars", "pyarrow"])
```

**Fixtures:** The test suite defines reusable fixtures for common test objects like dataframe constructors and backends.

**Sources:** [tests/test_optional/test_px/test_px_input.py:61-80](), [tests/test_optional/test_px/test_px_input.py:180-200]()

---

## CI/CD Pipeline Architecture

```mermaid
graph TB
    subgraph "CircleCI Workflows"
        CodeFormat["code_formatting workflow<br/>check-code-formatting job"]
        DevBuild["dev_build workflow<br/>plotlyjs_dev_build job"]
        ReleaseBuild["release_build workflow<br/>full_build job"]
        MainBuild["build workflow<br/>Multiple parallel jobs"]
    end
    
    subgraph "Main Build Jobs"
        TestCore["test_core_py<br/>Python 3.8-3.13 matrix"]
        TestOptional["test_optional_py<br/>Python 3.8-3.13 matrix"]
        TestPandasLegacy["test_optional_py<br/>Python 3.9 + pandas 1.2.4"]
        TestKaleidoV0["test_kaleido_v0<br/>Python 3.12 + kaleido 0.2.1"]
        PercyTest["python_311_percy<br/>Visual regression testing"]
        DocBuild["build-doc<br/>Documentation build"]
    end
    
    subgraph "Executors"
        DockerContainer["docker-container executor<br/>cimg/python:X.Y-browsers"]
    end
    
    CodeFormat --> RuffCheck["ruff format --check"]
    DevBuild --> PlotlyJSDev["Update plotly.js to dev<br/>Run core tests"]
    ReleaseBuild --> PyPIBuild["Build sdist/wheel<br/>Store artifacts"]
    
    MainBuild --> TestCore
    MainBuild --> TestOptional
    MainBuild --> TestPandasLegacy
    MainBuild --> TestKaleidoV0
    MainBuild --> PercyTest
    MainBuild --> DocBuild
    
    TestCore --> DockerContainer
    TestOptional --> DockerContainer
    TestKaleidoV0 --> DockerContainer
```

**Sources:** [.circleci/config.yml:143-212](), [.circleci/config.yml:436-479]()

---

## Test Commands and Execution Flow

### Core Test Command

The `test_core` command ensures the base functionality works without heavy dependencies.

```mermaid
graph LR
    Checkout["checkout<br/>Clone repository"]
    InstallBrowser["browser-tools/install-chrome<br/>browser-tools/install-chromedriver"]
    InstallDeps["Install dependencies<br/>uv sync --extra dev_core"]
    ListPkgs["List installed packages<br/>uv pip list"]
    RunTests["python -m pytest tests/test_core<br/>timeout: 20m"]
    
    Checkout --> InstallBrowser
    InstallBrowser --> InstallDeps
    InstallDeps --> ListPkgs
    ListPkgs --> RunTests
```

**Sources:** [.circleci/config.yml:17-41]()

### Optional Test Command

The `test_optional` command extends the core flow with additional test suites, including specialized checks for lazy imports and dependency isolation.

```mermaid
graph LR
    Setup["Setup<br/>uv sync --extra dev_optional"]
    CoreTests["pytest tests/test_core"]
    OptionalTests["pytest tests/test_optional<br/>timeout: 40m"]
    UtilsTests["pytest tests/test_plotly_utils/"]
    IOTests["pytest tests/test_io"]
    DepsCheck["pytest test_init/test_dependencies_not_imported.py"]
    LazyCheck["pytest test_init/test_lazy_imports.py"]
    
    Setup --> CoreTests
    CoreTests --> OptionalTests
    OptionalTests --> UtilsTests
    UtilsTests --> IOTests
    IOTests --> DepsCheck
    DepsCheck --> LazyCheck
```

**Sources:** [.circleci/config.yml:43-113]()

---

## Environment Matrix Testing

### Python Version Matrix

Tests run across several Python versions to ensure compatibility:

| Python Version | Test Suites | Purpose |
|----------------|-------------|---------|
| **3.8** | Core, Optional | Minimum supported version |
| **3.9** | Core, Optional, Legacy pandas | General compatibility |
| **3.10** | Core, Optional | General compatibility |
| **3.11** | Core, Optional, Percy | General compatibility + visual tests |
| **3.12** | Core, Optional, Kaleido v0 | General compatibility + legacy Kaleido |
| **3.13** | Core, Optional | Latest Python support |

**Sources:** [.circleci/config.yml:448-478]()

### Dependency Version Matrix

The CI allows for testing against specific versions of Pandas and Numpy to catch regressions in the data processing layer.

**Conditional Installation:** The pipeline conditionally installs specific dependency versions using parameters:

```yaml
- when:
    condition:
      not:
        equal:
          - <<parameters.pandas_version>>
          - ""
    steps:
      - run:
          name: Install pandas
          command: |
            source .venv/bin/activate
            uv pip install pandas==<<parameters.pandas_version>> numpy==<<parameters.numpy_version>>
```

**Sources:** [.circleci/config.yml:61-73](), [.circleci/config.yml:173-191]()

---

## Specialized Test Types

### Visual Regression Testing with Percy

Visual regression testing compares rendered figures across pandas versions to ensure consistency in HTML output.

```mermaid
graph TB
    Setup["python_311_percy job<br/>Python 3.11<br/>PERCY_ENABLED=True"]
    BuildPandas2["Build HTML figures<br/>tests/percy/plotly-express.py<br/>Pandas 2.x"]
    BuildPandas1["Install pandas 1.5.3<br/>Rebuild figures<br/>Compare outputs"]
    RunPercy["npx percy snapshot<br/>tests/percy/snapshots.yml<br/>Upload to Percy"]
    
    Setup --> BuildPandas2
    BuildPandas2 --> BuildPandas1
    BuildPandas1 --> RunPercy
```

**Environment Variables:**
- `PERCY_ENABLED=True`
- `PERCY_PROJECT=plotly/plotly.py`
- `PERCY_TOKEN` (injected from CircleCI secrets)

**Sources:** [.circleci/config.yml:204-254]()

### Kaleido Version Compatibility

The `test_io_kaleido_v0` command explicitly tests backward compatibility with Kaleido v0 (0.2.1), ensuring that users on older image export engines are still supported.

```bash
# Uninstall default Kaleido v1
uv pip uninstall kaleido
# Install legacy Kaleido v0.2.1
uv pip install kaleido==0.2.1
# Run Kaleido-specific tests
python -m pytest tests/test_optional/test_kaleido
```

**Sources:** [.circleci/config.yml:115-141]()

### JS Build Artifact Verification

A GitHub Action `check-js-build.yml` verifies that the JupyterLab extension build artifacts match the expected output by comparing content hashes of static files.

```mermaid
graph TB
    Start["Check JS Build Artifacts"]
    Copy["Copy current plotly/labextension/"]
    Build["Install Node 22 & Build JS"]
    Hash["Hash static files (new vs old)"]
    Diff["Compare Hashes & package.json"]
    Result["Fail if content differs"]

    Start --> Copy
    Copy --> Build
    Build --> Hash
    Hash --> Diff
    Diff --> Result
```

**Sources:** [.github/workflows/check-js-build.yml:1-60]()

---

## Test Organization and Patterns

### Test File Structure

```mermaid
graph TB
    TestsRoot["tests/"]
    
    TestCore["test_core/<br/>No optional dependencies"]
    TestOptional["test_optional/<br/>Requires optional packages"]
    TestIO["test_io/<br/>Rendering and export"]
    TestUtils["test_plotly_utils/<br/>Utility functions"]
    TestInit["test_init/<br/>Import behavior"]
    
    TestsRoot --> TestCore
    TestsRoot --> TestOptional
    TestsRoot --> TestIO
    TestsRoot --> TestUtils
    TestsRoot --> TestInit
    
    TestOptional --> TestPX["test_px/<br/>Plotly Express tests"]
    TestPX --> TestPXInput["test_px_input.py<br/>DataFrame input handling"]
```

**Sources:** [.circleci/config.yml:38-113](), [tests/test_optional/test_px/test_px_input.py:1-20]()

### Common Test Patterns

**Backend Parameterization:** Tests support multiple DataFrame backends (Pandas, Polars, Pyarrow, Vaex) using `narwhals` to ensure uniform behavior across the data ecosystem.

```python
def test_series(request, backend):
    # Tests behavior for specific backend series
```

**Conditional Skipping:** Tests skip when dependencies are unavailable or when version constraints are not met.

```python
if optional_imports.get_module("vaex") is None and sys.version_info > (3, 9):
    TEST_LIBS = ["polars"]
else:
    TEST_LIBS = ["vaex", "polars"]
```

**Sources:** [tests/test_optional/test_px/test_px_input.py:17-21](), [tests/test_optional/test_px/test_px_input.py:61-80]()

---

## Docker Execution Environment

### Base Image Configuration

The CI uses `cimg/python` images which include browsers for headless testing of figure rendering.

**Docker Image:** `cimg/python:<<parameters.python_version>>-browsers`
- Pre-configured with Chrome and ChromeDriver for browser-based testing.

**Browser Tools Orb:** CircleCI's `browser-tools` orb ensures consistent browser installation.

**Sources:** [.circleci/config.yml:3-14](), [.circleci/config.yml:19-21]()

---

## Dependency Management

### UV Package Manager

The project uses `uv` as a fast Python package manager for all CI steps.

```bash
# Install uv
curl -LsSf https://astral.sh/uv/install.sh | sh
# Sync dependencies
uv sync --extra dev_core
```

**Sources:** [.circleci/config.yml:24-29](), [.circleci/config.yml:54-59]()

### Dependency Groups

| Group | Purpose | Key Packages |
|-------|---------|--------------|
| `dev_core` | Core testing | pytest, ruff |
| `dev_optional` | Full testing | pandas, numpy, narwhals, polars, kaleido |
| `dev_build` | Building packages | build, setuptools |

**Sources:** [.circleci/config.yml:29](), [.circleci/config.yml:59]()

---

## Build and Documentation Testing

### Full Build Pipeline

The `full_build` job tests the creation of distribution packages (sdist/wheel) and verifies the JS build.

**Sources:** [.circleci/config.yml:294-324]()

### Release Testing

A GitHub workflow `test-release.yml` automates the process of building the binary wheel and source tarball, followed by a dry-run publish to TestPyPI.

**Sources:** [.github/workflows/test-release.yml:1-71]()

---

## Summary

The `plotly.py` testing infrastructure is a robust system designed to maintain stability across a complex matrix of Python versions and data science libraries. Key components include:

1.  **Multi-tiered Testing:** Separation of core logic from optional dependency-heavy features.
2.  **Visual Regression:** Automated figure comparison via Percy.
3.  **Backward Compatibility:** Explicit testing for legacy versions of Kaleido and Pandas.
4.  **Modern Tooling:** Utilization of `uv` for environment management and `ruff` for code quality.
5.  **JS Verification:** Automated checks to ensure JupyterLab extension artifacts are consistent with the source code.

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [MIGRATION_GUIDE.md](MIGRATION_GUIDE.md)
- [RELEASE.md](RELEASE.md)
- [doc/README.md](doc/README.md)
- [doc/apidoc/conf.py](doc/apidoc/conf.py)
- [doc/python/getting-started.md](doc/python/getting-started.md)
- [doc/requirements.txt](doc/requirements.txt)
- [plotly/figure_factory/README.md](plotly/figure_factory/README.md)

</details>



This page documents the infrastructure for building, validating, and publishing plotly.py's documentation. The system consists of two primary components: user-facing documentation pages (tutorials, examples, guides) and auto-generated API reference documentation.

## Overview

The plotly.py documentation system uses **Sphinx** as the primary documentation generator, combined with **Jupytext** for managing example notebooks as markdown files. Documentation is automatically built and deployed via CI to separate repositories for narrative documentation and API reference [doc/README.md:6-10]().

The system supports:
*   Markdown files with executable Python code [doc/README.md:17-19]().
*   Automatic Jupyter notebook generation via `nbconvert` [doc/README.md:72-74]().
*   Interactive plotly figures embedded in documentation [doc/python/getting-started.md:117-121]().
*   Auto-generated API documentation from docstrings using `autodoc` [doc/apidoc/conf.py:39-46]().
*   Validation of front-matter metadata and page ordering [doc/python/getting-started.md:1-35]().

## Documentation Architecture

The following diagram illustrates the flow from source code and markdown files to the final hosted documentation sites.

**Documentation Pipeline Architecture**

```mermaid
graph TB
    subgraph "Source_Files"
        MDFiles["doc/python/*.md<br/>Markdown with YAML frontmatter<br/>jupytext format"]
        APISource["plotly/graph_objects/*.py<br/>plotly/express/*.py<br/>Docstrings"]
        Conf["doc/apidoc/conf.py<br/>Sphinx configuration"]
        Reqs["doc/requirements.txt<br/>Build dependencies"]
    end
    
    subgraph "Build_Tools"
        Jupytext["jupytext 1.16.4<br/>MD ↔ IPYNB conversion"]
        Sphinx["Sphinx 3.5.4<br/>Documentation generator"]
        Napoleon["sphinx.ext.napoleon<br/>Docstring parser"]
        Autodoc["sphinx.ext.autodoc<br/>API extractor"]
        NBConvert["nbconvert 5.6.1<br/>Notebook to HTML"]
    end
    
    subgraph "Processing_Pipeline"
        ExecNotebooks["Execute notebooks<br/>Generate figures"]
        BuildHTML["Sphinx make html<br/>Convert MD/RST to HTML"]
        BuildAPI["cd apidoc && make html<br/>Generate API docs"]
    end
    
    subgraph "Output_Artifacts"
        HTMLDocs["doc/build/html/<br/>Tutorials & Guides"]
        APIDocs["doc/apidoc/_build/html/<br/>API Reference"]
    end
    
    MDFiles --> Jupytext
    Jupytext --> ExecNotebooks
    ExecNotebooks --> NBConvert
    NBConvert --> HTMLDocs
    
    APISource --> Autodoc
    Autodoc --> BuildAPI
    Conf --> Sphinx
    BuildAPI --> APIDocs
    Reqs --> BuildHTML
```

**Sources:** [doc/README.md:5-13](), [doc/apidoc/conf.py:39-48](), [doc/requirements.txt:1-49]()

## Documentation Source Format

Documentation pages are written as **Markdown files with YAML frontmatter** using the Jupytext format [doc/README.md:17-19](). This allows documentation to be stored as readable markdown while remaining executable as Jupyter notebooks.

### Frontmatter Structure

Each documentation page includes YAML metadata in its frontmatter to define its place in the documentation site [doc/python/getting-started.md:1-35]().

| Key | Description | Example |
| :--- | :--- | :--- |
| `jupyter.jupytext` | Metadata for Jupytext conversion | `format_name: markdown` |
| `plotly.description` | SEO description for the page | "Getting Started with Plotly" |
| `plotly.name` | Title used in navigation | "Getting Started" |
| `plotly.permalink` | The URL path for the page | `python/getting-started/` |
| `plotly.layout` | The template used for rendering | `base` |

**Sources:** [doc/python/getting-started.md:1-35]()

### Code Execution in Documentation

Code blocks in documentation files are executed during the build process. Python code can generate interactive plotly figures that are embedded in the HTML output. Special directives like `hide_code=true` can be used to hide the source code while showing the output [doc/python/getting-started.md:85-89]().

## Build System Configuration

### Sphinx Configuration

The API documentation configuration is managed in `doc/apidoc/conf.py` [doc/apidoc/conf.py:1-5]().

*   **Extensions**: Includes `autodoc`, `autosummary`, `napoleon`, and `intersphinx` [doc/apidoc/conf.py:39-46]().
*   **Theme**: Uses `sphinx_bootstrap_theme` with the `flatly` bootswatch theme [doc/apidoc/conf.py:86-98]().
*   **Source Formats**: Supports both `.rst` and `.md` via `recommonmark` [doc/apidoc/conf.py:57-60]().

**Sources:** [doc/apidoc/conf.py:39-98]()

### Dependencies

The documentation build requires a significant stack of scientific and visualization libraries to execute the examples [doc/requirements.txt:1-49]().

| Category | Packages |
| :--- | :--- |
| **Documentation** | `sphinx==3.5.4`, `jupytext==1.16.4`, `nbconvert==5.6.1` |
| **Data Science** | `pandas==1.4.0`, `numpy==1.22.4`, `scipy==1.9.1`, `scikit-learn` |
| **Visualization** | `kaleido`, `datashader==0.14.4`, `geopandas==0.8.1`, `networkx==2.8.0` |
| **Plotly Ecosystem** | `plotly-geo`, `dash-bio`, `anywidget` |

**Sources:** [doc/requirements.txt:1-49]()

## API Reference Generation

The API reference is generated from docstrings in the source code using `sphinx.ext.autodoc` [doc/README.md:82-84]().

**API Docstring Extraction Flow**

```mermaid
graph LR
    subgraph "Code_Entity_Space"
        GO["plotly.graph_objects<br/>Generated Classes"]
        PX["plotly.express<br/>High-level Functions"]
        FF["plotly.figure_factory<br/>Legacy Wrappers"]
    end

    subgraph "Doc_Processing"
        Napoleon["Napoleon Extension<br/>Parses Google/NumPy styles"]
        Autodoc["Autodoc Extension<br/>Extracts __doc__"]
    end

    subgraph "Output"
        RST["doc/apidoc/*.rst<br/>Module index files"]
        HTML["API Reference HTML"]
    end

    GO --> Autodoc
    PX --> Autodoc
    FF --> Autodoc
    Autodoc --> Napoleon
    Napoleon --> RST
    RST --> HTML
```

**Sources:** [doc/README.md:82-94](), [doc/apidoc/conf.py:39-46]()

### Figure Factories Documentation

Figure factories (located in `plotly/figure_factory/`) require specific docstring formats including a `:param` list and examples to be correctly parsed [plotly/figure_factory/README.md:88-118](). Although new figure factories are generally not accepted, existing ones are maintained and documented via this pipeline [plotly/figure_factory/README.md:3-5]().

## Publishing and Release Process

Documentation updates are tied to the release cycle.

1.  **Version Updates**: During a release, version strings are updated in `doc/apidoc/conf.py` and `doc/requirements.txt` [RELEASE.md:117-119]().
2.  **Branching**:
    *   Features already released are documented in the `doc-prod` branch [doc/README.md:39-42]().
    *   New, unreleased features are documented in `main` and merged into `doc-prod` at release time [doc/README.md:43-46]().
3.  **Search Indexing**: After a release, Algolia search indices for the documentation site are rebuilt [RELEASE.md:127-128]().

**Sources:** [RELEASE.md:115-130](), [doc/README.md:34-46]()

---

# Page: Performance Optimization

# Performance Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/python/3d-axes.md](doc/python/3d-axes.md)
- [doc/python/3d-isosurface-plots.md](doc/python/3d-isosurface-plots.md)
- [doc/python/3d-surface-plots.md](doc/python/3d-surface-plots.md)
- [doc/python/carpet-plot.md](doc/python/carpet-plot.md)
- [doc/python/configuration-options.md](doc/python/configuration-options.md)
- [doc/python/custom-buttons.md](doc/python/custom-buttons.md)
- [doc/python/figure-introspection.md](doc/python/figure-introspection.md)
- [doc/python/horizontal-bar-charts.md](doc/python/horizontal-bar-charts.md)
- [doc/python/horizontal-vertical-shapes.md](doc/python/horizontal-vertical-shapes.md)
- [doc/python/images.md](doc/python/images.md)
- [doc/python/linear-fits.md](doc/python/linear-fits.md)
- [doc/python/performance.md](doc/python/performance.md)
- [doc/python/shapes.md](doc/python/shapes.md)
- [doc/python/sliders.md](doc/python/sliders.md)
- [doc/python/text-and-annotations.md](doc/python/text-and-annotations.md)

</details>



This document covers performance considerations and optimization techniques in `plotly.py`, including data serialization strategies (base64 encoding, `orjson`), WebGL hardware acceleration, large dataset handling via `datashader` integration, and internal system optimizations.

## Overview

`plotly.py` includes several performance optimization strategies implemented across different layers of the system:

1.  **Data Serialization**: Base64 encoding for typed arrays and `orjson` for faster JSON serialization.
2.  **Hardware Acceleration**: WebGL-based traces for rendering millions of points.
3.  **Validation**: Refactored validation code to reduce overhead and package bundle size.
4.  **Large Dataset Handling**: Integration with `datashader` for pre-rendering massive datasets.
5.  **Data Input Processing**: Optimized DataFrame operations in `plotly.express` using the Narwhals abstraction layer.

Sources: [doc/python/performance.md:39-55](), [doc/python/figure-introspection.md:36-42]()

## Data Serialization Architecture

`plotly.py` optimizes the data flow from Python memory to the browser's JavaScript engine by bypassing expensive string conversions for numeric data.

### Natural Language to Code Entity Space: Serialization Flow
```mermaid
graph TB
    subgraph "Python Data Space"
        NP["numpy.ndarray"]
        PD["pandas.Series / Index"]
        PL["polars.Series"]
        PA["pyarrow.ChunkedArray"]
    end
    
    subgraph "plotly.utils.PlotlyJSONEncoder"
        Detect["Type Detection"]
        B64["Base64 Encoding Logic"]
        Standard["Standard JSON Logic"]
    end
    
    subgraph "Serialized Output"
        B64_JSON["{bdata: str, dtype: str, shape: list}"]
        List_JSON["[1, 2, 3, ...]"]
    end
    
    subgraph "plotly.js (Client Side)"
        TypedArray["TypedArray (Float64Array, etc.)"]
    end
    
    NP --> Detect
    PD --> Detect
    PL --> Detect
    PA --> Detect
    
    Detect -->|"NumPy-convertible"| B64
    Detect -->|"Native List/Other"| Standard
    
    B64 --> B64_JSON
    Standard --> List_JSON
    
    B64_JSON --> TypedArray
    List_JSON --> TypedArray
```
Sources: [doc/python/performance.md:57-79]()

**Base64 Encoding for Typed Arrays**
Introduced in version 6, `plotly.py` uses base64 encoding for `numpy.ndarray` and convertible types (pandas, Polars, PyArrow). This preserves binary precision and significantly reduces serialization time by avoiding the overhead of converting floats to strings.

Supported data types for base64 encoding include:
*   `float32`, `float64`
*   `int8`, `int16`, `int32`
*   `uint8`, `uint16`, `uint32`

Note: `int64` and `uint64` are internally cast to supported types where possible to maintain compatibility with `plotly.js` typed arrays.

Sources: [doc/python/performance.md:49-79]()

**orjson for JSON Serialization**
When the `orjson` library is installed, `plotly.py` uses it as the primary engine for `fig.to_json()` and `fig.show()`. `orjson` is a fast C/Rust-based library that handles `numpy` types and `datetime` objects natively, providing a 2x-5x speedup over the standard library `json` module.

## WebGL vs SVG Rendering

`plotly.js` (the engine behind `plotly.py`) supports two rendering paths. Choosing the correct one is critical for performance.

| Feature | SVG Rendering | WebGL Rendering |
| :--- | :--- | :--- |
| **Trace Types** | `scatter`, `bar`, `pie` | `scattergl`, `scatter3d`, `mesh3d`, `heatmapgl` |
| **Point Limit** | ~10,000 points | 1,000,000+ points |
| **Output Type** | Vector (Scalable) | Raster (Pixels) |
| **Hardware** | CPU bound | GPU accelerated |
| **Contexts** | Unlimited | Browser limit (usually 8-16 per page) |

Sources: [doc/python/performance.md:124-146]()

### Trace Selection Flow
```mermaid
graph TD
    Start["Plotting Requirement"] --> Size{"Data Size > 15k points?"}
    Size -- "Yes" --> WebGL["Use WebGL Traces<br/>(e.g., go.Scattergl)"]
    Size -- "No" --> Dimension{"Is it 3D?"}
    Dimension -- "Yes" --> WebGL
    Dimension -- "No" --> SVG["Use SVG Traces<br/>(e.g., go.Scatter)"]
    
    WebGL --> Entity1["go.Scattergl"]
    WebGL --> Entity2["go.Scatter3d"]
    WebGL --> Entity3["go.Mesh3d"]
    
    SVG --> Entity4["go.Scatter"]
    SVG --> Entity5["go.Bar"]
```
Sources: [doc/python/performance.md:131-137]()

## Large Dataset Handling with Datashader

For datasets exceeding several million points, even WebGL may struggle with browser memory limits. `plotly.py` integrates with `datashader` to pre-render data into a raster image on the Python side.

1.  **Pipeline**: Data is aggregated into a 2D histogram or pixel grid using `datashader`.
2.  **Rendering**: The resulting grid is passed to `plotly` as a `go.Image` or `go.Heatmap`.
3.  **Interactivity**: High-level libraries like `Holoviews` or `Dash` can re-render the datashader image dynamically upon zooming, providing a "big data" interactive experience.

Sources: [doc/python/performance.md:162-167]()

## Internal System Optimizations

### Validation and Bundle Size
The `plotly.py` property system uses generated validators to ensure figure integrity. Recent refactoring in the `codegen` pipeline has reduced the package size by 18-24% by simplifying the validator logic and reducing the amount of redundant code in `_validators.py` files.

### Figure Introspection for Development
The method `fig.full_figure_for_development()` allows developers to access the final state of a figure after `plotly.js` has applied its defaults (e.g., auto-calculated axis ranges). This is useful for debugging performance bottlenecks related to complex layouts.

Sources: [doc/python/figure-introspection.md:61-82]()

## Best Practices for Optimization

### Configuration Options
Use the `config` parameter in `fig.show()` to toggle features that impact client-side performance:
*   `staticPlot`: Set to `True` to disable all interactivity, reducing CPU usage in the browser.
*   `responsive`: Set to `False` if the figure does not need to resize with the window.
*   `displayModeBar`: Set to `False` to prevent the UI overhead of the modebar.

Sources: [doc/python/configuration-options.md:66-104]()

### Data Handling in Plotly Express
`plotly.express` (PX) functions are optimized to handle diverse data types via the Narwhals library. To maximize PX performance:
*   Pass data as `pandas.DataFrame` or `polars.DataFrame` rather than lists of dictionaries.
*   Use `orientation='h'` for bar charts with many categories to improve readability and vertical scrolling performance.

Sources: [doc/python/performance.md:39-47](), [doc/python/horizontal-bar-charts.md:38-49]()

### Text and Annotations
Adding thousands of individual annotations via `fig.add_annotation()` is significantly slower than using a `scatter` trace with `mode='text'`.
*   **Trace-based text**: Batched rendering, highly efficient.
*   **Layout-based annotations**: Individual SVG elements, expensive for large counts.

Sources: [doc/python/text-and-annotations.md:35-46]()

---

# Page: Glossary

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