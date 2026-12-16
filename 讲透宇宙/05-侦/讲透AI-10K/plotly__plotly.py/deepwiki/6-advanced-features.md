<!-- source: DeepWiki mcp.deepwiki.com · repo plotly/plotly.py · page 6 Advanced Features · fetched 2026-11-19 -->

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

