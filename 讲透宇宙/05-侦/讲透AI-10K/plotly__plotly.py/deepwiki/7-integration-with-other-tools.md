<!-- source: DeepWiki mcp.deepwiki.com · repo plotly/plotly.py · page 7 Integration with Other Tools · fetched 2026-11-19 -->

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

