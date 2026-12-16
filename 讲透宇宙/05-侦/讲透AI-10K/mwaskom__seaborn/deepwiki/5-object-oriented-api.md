<!-- source: DeepWiki mcp.deepwiki.com · repo mwaskom/seaborn · page 5 Object-Oriented API · fetched 2026-11-19 -->

# Object-Oriented API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/api.rst](doc/api.rst)
- [doc/conf.py](doc/conf.py)
- [doc/index.rst](doc/index.rst)
- [seaborn/_compat.py](seaborn/_compat.py)
- [seaborn/_core/plot.py](seaborn/_core/plot.py)
- [seaborn/_core/subplots.py](seaborn/_core/subplots.py)
- [tests/_core/test_plot.py](tests/_core/test_plot.py)

</details>



The Object-Oriented API in Seaborn provides a declarative interface for creating statistical graphics with a focus on composability and clear separation of concerns. This interface complements the traditional function-based API (covered in other sections of this wiki) and offers more flexibility and control over plot specification.

## Purpose and Design Philosophy

The Object-Oriented API enables users to:

- Create visualizations through declarative specification rather than imperative commands
- Compose plots from reusable, modular components
- Build complex visualizations through method chaining
- Maintain clear separation between data representation, statistical transformation, and visual encoding

This system is designed around the `Plot` class, which serves as the main entry point for creating visualizations, with supporting components including `Mark`, `Stat`, `Move`, and `Scale` classes.

Sources:
- [seaborn/_core/plot.py:1-140]()
- [seaborn/objects.py:1-28]()

## Architecture Overview

```mermaid
classDiagram
    class Plot {
        +data: PlotData
        +layers: list[Layer]
        +scales: dict[str, Scale]
        +facet_spec: FacetSpec
        +pair_spec: PairSpec
        +add(mark, *transforms)
        +scale(**scales)
        +facet(**vars)
        +pair(**vars)
        +theme(config)
        +plot()
        +show()
        +save(loc)
    }
    
    class Mark {
        +_plot(split_gen, scales, orient)
        +_legend_artist(variables, value, scales)
    }
    
    class Stat {
        +group_by_orient: bool
        +__call__(data, groupby, orient, scales)
    }
    
    class Move {
        +group_by_orient: bool
        +__call__(data, groupby, orient, scales)
    }
    
    class Scale {
        +__call__(values)
    }
    
    Plot --> "0..*" Mark: adds
    Plot --> "0..*" Stat: transforms data with
    Plot --> "0..*" Move: adjusts positions with
    Plot --> "0..*" Scale: maps data with
```

The Object-Oriented API follows a composable design where:
1. A `Plot` instance defines the data source and variable mappings
2. Layers are added via the `add()` method, each with a `Mark` and optional `Stat` and/or `Move` transforms
3. `Scale` objects control how data maps to visual properties
4. Methods like `facet()` and `pair()` control subplot structure

Sources:
- [seaborn/_core/plot.py:252-967]()
- [seaborn/_marks/base.py:106-224]()
- [seaborn/_stats/base.py:16-65]()
- [seaborn/_core/moves.py:15-269]()

## Components and Relationships

```mermaid
graph TD
    subgraph "Plot Creation and Data Mapping"
        Plot["Plot\n(Main class)"]
        PlotData["PlotData\n(Data container)"]
        Layer["Layer\n(Mark + transforms)"]
    end
    
    subgraph "Visual Representation"
        Mark["Mark\n(Visual element)"]
        Dot["Dot/Dots\n(Points)"]
        Line["Line/Lines\n(Connected segments)"]
        Bar["Bar/Bars\n(Rectangles)"]
        Area["Area/Band\n(Filled regions)"]
        Range["Range\n(Min/max lines)"]
        Dash["Dash\n(Short segments)"]
        Text["Text\n(Labels)"]
    end
    
    subgraph "Data Transformation"
        Stat["Stat\n(Base class)"]
        Agg["Agg\n(Aggregation)"]
        Est["Est\n(Error bars)"]
        Count["Count/Hist\n(Frequency)"]
        KDE["KDE\n(Density estimation)"]
        PolyFit["PolyFit\n(Regression)"]
    end
    
    subgraph "Position Adjustment"
        Move["Move\n(Base class)"]
        Dodge["Dodge\n(Side-by-side)"]
        Jitter["Jitter\n(Random noise)"]
        Stack["Stack\n(Cumulative)"]
        Shift["Shift\n(Fixed offset)"]
    end
    
    subgraph "Data to Visual Mapping"
        Scale["Scale\n(Base class)"]
        Continuous["Continuous\n(Numeric scale)"]
        Nominal["Nominal\n(Categorical scale)"]
        Temporal["Temporal\n(DateTime scale)"]
    end
    
    Plot --> PlotData: contains
    Plot --> Layer: has
    Layer --> Mark: contains
    Layer --> Stat: may apply
    Layer --> Move: may apply
    
    Mark --> Dot & Line & Bar & Area & Range & Dash & Text: subtypes
    Stat --> Agg & Est & Count & KDE & PolyFit: subtypes
    Move --> Dodge & Jitter & Stack & Shift: subtypes
    Scale --> Continuous & Nominal & Temporal: subtypes
    
    Plot --> Scale: configures
```

Sources:
- [seaborn/objects.py:29-49]()
- [seaborn/_core/plot.py:35-47]()
- [seaborn/_core/plot.py:284-576]()

## Data Flow

```mermaid
flowchart LR
    data["User Data\n(DataFrame, arrays)"] --> plot["Plot\n(Variable assignment)"]
    plot --> layer["Layer\n(Mark + transforms)"]
    layer --> stat["Stat\n(Statistical transform)"]
    stat --> move["Move\n(Position adjustment)"]
    move --> scale["Scale\n(Visual mapping)"]
    scale --> mark["Mark\n(Visual rendering)"]
    mark --> figure["Matplotlib Figure"]
```

The data flows through the Object-Oriented API in a sequential manner:
1. User data is provided to a `Plot` instance with variable assignments
2. Each layer processes its portion of the data
3. Statistical transformations are applied if specified
4. Position adjustments are made if needed
5. Data values are mapped to visual properties through scales
6. Marks render the visual representation using matplotlib

Sources:
- [seaborn/_core/plot.py:934-967]()

## Key Class: Plot

The `Plot` class is the main entry point for creating visualizations with the Object-Oriented API.

### Initialization

```python
Plot(data=None, x=None, y=None, **variables)
```

- `data`: A pandas DataFrame or dictionary with columns
- `x`, `y`: Variables for x and y axes, either column names or direct data
- `**variables`: Additional variable mappings (color, size, etc.)

### Core Methods

| Method | Purpose | Key Parameters |
|--------|---------|----------------|
| `add()` | Add a layer to the plot | `mark`, `*transforms`, `**variables` |
| `scale()` | Configure mappings from data to visual properties | `**scales` |
| `facet()` | Create subplots by variables | `col`, `row`, `wrap` |
| `pair()` | Create subplots by pairing variables | `x`, `y`, `cross` |
| `share()` | Control axis sharing across subplots | `x`, `y` |
| `limit()` | Set axis limits | variable names and `(min, max)` tuples |
| `label()` | Set axis labels and titles | `title`, `**variables` |
| `theme()` | Control visual appearance | `config` dict of matplotlib rc params |
| `plot()` | Compile the plot | `pyplot` flag for integration |
| `show()` | Display the plot | matplotlib kwargs |
| `save()` | Save the plot to a file | `loc` and matplotlib kwargs |

Sources:
- [seaborn/_core/plot.py:305-339]()
- [seaborn/_core/plot.py:483-927]()

## Creating Layers with Marks and Transformations

The `.add()` method is central to building plots with this API, allowing specification of visual representation and transformations.

```python
Plot.add(mark, *transforms, orient=None, legend=True, label=None, data=None, **variables)
```

- `mark`: A `Mark` instance defining the visual representation
- `*transforms`: Optional `Stat` and/or `Move` objects for data transformation
- `orient`: Orientation for the mark ("x", "y", "v", "h")
- `legend`: Whether to include this layer in the legend
- `label`: Text label for the layer in the legend
- `data`: Optional data source to override plot-level data
- `**variables`: Additional variable mappings for this layer

### Available Mark Types

| Mark Class | Visual Representation | Common Uses |
|------------|------------------------|------------|
| `Dot`, `Dots` | Points | Scatter plots |
| `Line`, `Lines`, `Path`, `Paths` | Connected lines | Line plots, paths |
| `Bar`, `Bars` | Rectangular bars | Bar charts |
| `Area`, `Band` | Filled regions | Area plots, confidence intervals |
| `Range` | Vertical/horizontal lines | Error bars, ranges |
| `Dash` | Short line segments | Statistical markers |
| `Text` | Text annotations | Labels |

Sources:
- [seaborn/_core/plot.py:483-575]()
- [seaborn/_marks/line.py:21-285]()
- [seaborn/_marks/area.py:21-170]()

### Statistical Transformations

| Stat Class | Transformation | Common Uses |
|------------|----------------|------------|
| `Agg` | Aggregation (mean, median, etc.) | Summary statistics |
| `Est` | Aggregation with error bars | Statistical summaries |
| `Count`, `Hist` | Frequency counts | Histograms, counts |
| `KDE` | Kernel density estimation | Density plots |
| `PolyFit` | Polynomial regression | Trend lines |
| `Perc` | Percentiles | Quantile plots |

Sources:
- [seaborn/_stats/base.py:16-65]()
- [seaborn/objects.py:38-44]()

### Position Adjustments

| Move Class | Adjustment | Common Uses |
|------------|------------|------------|
| `Dodge` | Side-by-side displacement | Grouped bar charts |
| `Jitter` | Random noise | Reducing overlap in scatter plots |
| `Stack` | Cumulative stacking | Stacked bar/area charts |
| `Shift` | Fixed displacement | Manual positioning |
| `Norm` | Value normalization | Percentage plots |

Sources:
- [seaborn/_core/moves.py:15-269]()
- [seaborn/objects.py:45]()

## Configuring Scales

The `.scale()` method controls how data values map to visual properties.

```python
Plot.scale(**scales)
```

Where `scales` are keyword arguments mapping variable names to `Scale` objects or magic arguments.

### Scale Types

| Scale Class | Data Type | Purpose |
|-------------|-----------|---------|
| `Continuous` | Numeric | Linear, log, or other numeric transformations |
| `Nominal` | Categorical | Mapping categories to visual properties |
| `Temporal` | DateTime | Handling dates and times |
| `Boolean` | Binary | Handling True/False data |

### Magic Arguments

- Transform names: `"log"`, `"sqrt"`, etc.
- Tuples: Define the output range, e.g., `(1, 5)` 
- Lists: Define discrete values, e.g., `["red", "blue"]`
- Dicts: Define mappings, e.g., `{"A": "red", "B": "blue"}`

Sources:
- [seaborn/_core/plot.py:703-728]()
- [seaborn/objects.py:47-49]()

## Workflow Example

A typical workflow with the Object-Oriented API:

1. Create a `Plot` instance with data and variable assignments
2. Add one or more layers with marks and transformations
3. Configure scales, labels, and other properties
4. Display or save the plot

```python
# 1. Create Plot with data and variable assignments
plot = Plot(data=df, x="category", y="value", color="group")

# 2. Add layers with marks and transformations
plot = plot.add(Bars(), Dodge())
plot = plot.add(Dash(), Agg(), Dodge())

# 3. Configure scales, labels, etc.
plot = plot.scale(y="log")
plot = plot.label(x="Category", y="Value (log scale)")

# 4. Display the plot
plot.show()
```

Sources:
- [seaborn/_core/plot.py:252-339]()
- [seaborn/_core/plot.py:889-926]()

## Integration with Matplotlib

The Object-Oriented API produces matplotlib figures that can be further customized:

```python
# Create and configure plot
plot = Plot(data=df, x="x", y="y").add(Dot())

# Compile to get matplotlib objects
plotter = plot.plot()
fig = plotter._figure
ax = fig.axes[0]

# Add matplotlib customizations
ax.set_title("Custom Title")
ax.grid(True)

# Show the plot
plotter.show()
```

You can also use existing matplotlib objects with the `on()` method:

```python
fig, ax = plt.subplots()
Plot(data=df, x="x", y="y").add(Dot()).on(ax).show()
```

Sources:
- [seaborn/_core/plot.py:442-482]()
- [seaborn/_core/plot.py:927-967]()

## Theme and Display Configuration

The Object-Oriented API provides several ways to control the appearance of plots:

### Theme Configuration

```python
# Set theme parameters
Plot.theme({"axes.grid": True, "axes.facecolor": "white"})

# Access theme configuration
Plot.config.theme
```

### Display Configuration

```python
# Configure display for notebooks
Plot.config.display = {"format": "svg", "scaling": 1.0, "hidpi": True}
```

Sources:
- [seaborn/_core/plot.py:142-245]()
- [seaborn/_core/plot.py:881-887]()

## Subplots: Faceting and Pairing

### Faceting

Create subplots based on categorical variables:

```python
Plot(data=df, x="x", y="y").facet(col="category", row="group")
```

### Pairing

Create subplots by pairing variables:

```python
Plot(data=df).pair(x=["var1", "var2", "var3"], y=["response1", "response2"])
```

Sources:
- [seaborn/_core/plot.py:640-699]()
- [seaborn/_core/plot.py:577-638]()
- [seaborn/_core/subplots.py:16-263]()

## Key Advantages of the Object-Oriented API

1. **Composability**: Easily combine marks, transformations, and scales
2. **Expressiveness**: Clear mapping between data and visual properties
3. **Flexibility**: Fine-grained control over plot elements
4. **Method Chaining**: Build complex plots incrementally
5. **Declarative Style**: Focus on what to plot, not how to plot it

The Object-Oriented API represents an evolution in Seaborn's interface design, providing a more flexible and powerful approach to statistical visualization while maintaining compatibility with matplotlib.

---

