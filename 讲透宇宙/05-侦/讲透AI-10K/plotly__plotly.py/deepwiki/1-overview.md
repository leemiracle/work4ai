<!-- source: DeepWiki mcp.deepwiki.com · repo plotly/plotly.py · page 1 Overview · fetched 2026-11-19 -->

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

