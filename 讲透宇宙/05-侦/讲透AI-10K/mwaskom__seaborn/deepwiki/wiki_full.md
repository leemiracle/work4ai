# Page: Overview of Seaborn

# Overview of Seaborn

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [doc/api.rst](doc/api.rst)
- [doc/conf.py](doc/conf.py)
- [doc/index.rst](doc/index.rst)
- [doc/installing.rst](doc/installing.rst)
- [seaborn/__init__.py](seaborn/__init__.py)
- [seaborn/widgets.py](seaborn/widgets.py)

</details>



This page provides an introduction to the Seaborn library, its purpose, core architecture, and how it builds on matplotlib to provide statistical visualization capabilities. For detailed information about specific plotting systems, see [Core Plotting Systems](#2), and for information about the newer objects-oriented API, see [Object-Oriented API](#5).

## Introduction to Seaborn

Seaborn is a Python data visualization library built on top of matplotlib that provides a high-level interface for creating attractive and informative statistical graphics. The library focuses on making complex statistical visualizations more accessible and aesthetically pleasing while integrating seamlessly with pandas data structures.

Seaborn serves as an abstraction layer over matplotlib, allowing users to create sophisticated visualizations with less code while maintaining the flexibility to customize when needed. The library emphasizes the visualization of relationships between variables and patterns in datasets.

Sources: [README.md:5-14](), [doc/index.rst:44-47]()

## Library Architecture

The following diagram illustrates the high-level architecture of Seaborn:

```mermaid
graph TD
    subgraph "Core Systems"
        style["Styling System<br>rcmod.py, palettes.py"]
        utils["Utility Functions<br>utils.py"]
        core["Core Infrastructure<br>_core/*"]
    end

    subgraph "Visualization Systems"
        axisgrid["Multi-plot Grids<br>axisgrid.py"]
        cat["Categorical Plots<br>categorical.py"]
        dist["Distribution Plots<br>distributions.py"]
        mat["Matrix Plots<br>matrix.py"]
        rel["Relational Plots<br>relational.py"]
        objects["Objects API<br>objects.py, _core/plot.py"]
    end

    subgraph "External Dependencies"
        mpl["matplotlib"]
        pd["pandas"]
        np["numpy"]
        stats["statsmodels, scipy"]
    end

    style --> mpl
    utils --> mpl
    core --> mpl
    core --> pd
    core --> np
    
    axisgrid --> core
    cat --> core
    dist --> core
    mat --> core
    rel --> core
    objects --> core
    
    axisgrid --> style
    cat --> style
    dist --> style
    mat --> style
    rel --> style
    objects --> style
    
    cat --> stats
    dist --> stats
    mat --> stats
```

Sources: [seaborn/__init__.py:1-15](), [README.md:31]()

## API Layers

Seaborn's API is organized in multiple layers, allowing users to choose the level of abstraction appropriate for their needs:

```mermaid
graph TD
    subgraph "Figure-Level Functions"
        relplot["relplot()"]
        catplot["catplot()"]
        displot["displot()"]
        lmplot["lmplot()"]
        pairplot["pairplot()"]
        jointplot["jointplot()"]
        clustermap["clustermap()"]
    end
    
    subgraph "Axes-Level Functions"
        scatter["scatterplot()"]
        line["lineplot()"]
        box["boxplot()"]
        violin["violinplot()"]
        hist["histplot()"]
        kde["kdeplot()"]
        heatmap["heatmap()"]
        regplot["regplot()"]
    end
    
    subgraph "Grid Classes"
        FacetGrid["FacetGrid"]
        PairGrid["PairGrid"]
        JointGrid["JointGrid"]
    end
    
    subgraph "Plotter Classes"
        _RelationalPlotter["_RelationalPlotter"]
        _CategoricalPlotter["_CategoricalPlotter"]
        _DistributionPlotter["_DistributionPlotter"]
    end
    
    relplot --> scatter & line & FacetGrid
    catplot --> box & violin & FacetGrid
    displot --> hist & kde & FacetGrid
    lmplot --> regplot & FacetGrid
    
    pairplot --> PairGrid
    jointplot --> JointGrid
    
    scatter --> _RelationalPlotter
    line --> _RelationalPlotter
    box --> _CategoricalPlotter
    violin --> _CategoricalPlotter
    hist --> _DistributionPlotter
    kde --> _DistributionPlotter
    
    subgraph "Objects API (Newer)"
        Plot["Plot"]
        Mark["Mark subclasses"]
        Stat["Stat subclasses"]
        Move["Move subclasses"]
    end
```

Sources: [doc/api.rst:10-134](), [doc/api.rst:137-311]()

## Main Plotting Systems

Seaborn organizes its visualization capabilities into several core plotting systems:

| Plotting System | Main Functions | Purpose | Module |
|-----------------|----------------|---------|--------|
| Relational | `scatterplot()`, `lineplot()` | Visualize relationships between variables | relational.py |
| Distribution | `histplot()`, `kdeplot()`, `ecdfplot()` | Visualize univariate and bivariate distributions | distributions.py |
| Categorical | `boxplot()`, `violinplot()`, `stripplot()` | Visualize relationships with categorical variables | categorical.py |
| Regression | `regplot()`, `lmplot()` | Visualize linear relationships with models | regression.py |
| Matrix | `heatmap()`, `clustermap()` | Visualize matrix datasets | matrix.py |

Sources: [seaborn/__init__.py:5-9](), [doc/api.rst:142-212]()

## Data Flow in Seaborn

The following diagram illustrates how data flows through Seaborn's visualization process:

```mermaid
flowchart LR
    input["Input Data<br>DataFrame, arrays, etc."] --> prep["Data Preparation<br>PlotData"]
    prep --> transform["Statistical Transformation<br>aggregation, KDE, etc."]
    transform --> scale["Scale Mapping<br>coordinate, color, size"]
    scale --> mark["Visual Marks<br>points, lines, bars"]
    mark --> style["Styling<br>themes, palettes"]
    style --> mpl["matplotlib rendering"]
    mpl --> output["Visualization"]
    
    semantic["Semantic Mappings<br>hue, size, style"] --> scale
    
    subgraph "Data Processing"
        prep
        transform
    end
    
    subgraph "Visual Encoding"
        scale
        mark
        style
    end
```

Sources: [doc/index.rst:44-47]()

## Dependencies and Integration

Seaborn is designed to work with:

1. **Required Dependencies**:
   - **matplotlib**: Handles the actual rendering of visualizations
   - **numpy**: Provides array manipulation capabilities 
   - **pandas**: Provides data structures and data manipulation tools

2. **Optional Dependencies**:
   - **scipy**: Enables certain statistical functionality
   - **statsmodels**: Provides statistical models for regression plots

The library extends matplotlib rather than replacing it, allowing users to access the full power of matplotlib when needed while providing a more streamlined interface for common statistical visualizations.

Sources: [README.md:29-31](), [doc/installing.rst:35-51]()

## Theming and Customization

Seaborn provides a rich theming system that allows users to control the visual appearance of plots through:

- **Themes**: Control the overall visual style (e.g., `set_theme()`, `set_style()`)
- **Contexts**: Adjust plot sizes and formatting for different display contexts
- **Color Palettes**: Provide carefully designed color schemes for different data types

```mermaid
classDiagram
    class ThemingFunctions {
        +set_theme()
        +set_style()
        +set_context()
        +set_palette()
    }
    
    class StyleTypes {
        +darkgrid
        +whitegrid
        +dark
        +white
        +ticks
    }
    
    class ContextTypes {
        +paper
        +notebook
        +talk
        +poster
    }
    
    class PaletteTypes {
        +categorical
        +sequential
        +diverging
        +qualitative
    }
    
    ThemingFunctions --> StyleTypes
    ThemingFunctions --> ContextTypes
    ThemingFunctions --> PaletteTypes
```

Sources: [doc/api.rst:249-265](), [doc/api.rst:268-287]()

## Multiple Plot Grid Systems

Seaborn provides several grid systems for creating multi-plot figures:

1. **FacetGrid**: Creates multi-plot grids based on categorical variables in the data
2. **PairGrid**: Creates a matrix of plots showing relationships between pairs of variables
3. **JointGrid**: Creates a plot with a bivariate plot in the center and marginal univariate plots

```mermaid
classDiagram
    class _BaseGrid {
        +figure
        +axes
        +set()
        +savefig()
    }
    
    class FacetGrid {
        +map()
        +map_dataframe()
        +facet_data()
        +set_titles()
    }
    
    class PairGrid {
        +map()
        +map_diag()
        +map_lower()
        +map_upper()
    }
    
    class JointGrid {
        +plot_joint()
        +plot_marginals()
    }
    
    _BaseGrid <|-- FacetGrid
    _BaseGrid <|-- PairGrid
    _BaseGrid <|-- JointGrid
```

Sources: [doc/api.rst:213-246]()

## Objects API

The newer Objects API provides a more declarative, composable interface for creating visualizations:

```mermaid
graph TD
    subgraph "Objects API Components"
        Plot["Plot<br>Main container object"]
        Mark["Mark Objects<br>Visual representation"]
        Stat["Stat Objects<br>Statistical transformations"]
        Move["Move Objects<br>Position adjustments"]
        Scale["Scale Objects<br>Parameter mapping"]
    end
    
    subgraph "Mark Examples"
        Dot["Dot/Dots"]
        Line["Line/Lines"]
        Bar["Bar/Bars"]
        Area["Area"]
        Band["Band"]
    end
    
    subgraph "Stat Examples"
        Agg["Agg"]
        Hist["Hist"]
        KDE["KDE"]
        PolyFit["PolyFit"]
    end
    
    subgraph "Move Examples"
        Dodge["Dodge"]
        Jitter["Jitter"]
        Stack["Stack"]
    end
    
    Plot --> Mark
    Plot --> Stat
    Plot --> Move
    Plot --> Scale
    
    Mark --> Dot
    Mark --> Line
    Mark --> Bar
    Mark --> Area
    Mark --> Band
    
    Stat --> Agg
    Stat --> Hist
    Stat --> KDE
    Stat --> PolyFit
    
    Move --> Dodge
    Move --> Jitter
    Move --> Stack
```

Sources: [doc/api.rst:10-134]()

## Getting Started with Seaborn

To begin using Seaborn, you'll typically need to install it and import it along with its dependencies:

```python
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
```

For the newer Objects API, you would also import:

```python
import seaborn.objects as so
```

A simple example of creating a visualization with Seaborn:

```python
# Load an example dataset
df = sns.load_dataset("penguins")

# Create a visualization
sns.pairplot(df, hue="species")
```

Sources: [doc/installing.rst:53-82]()

## Design Philosophy

Seaborn's architecture demonstrates several key design patterns:

1. **Layered API**: Provides both high-level functions for quick visualizations and lower-level components for detailed customization
2. **Composition with matplotlib**: Builds on matplotlib rather than replacing it
3. **Separation of concerns**: Keeps data handling, statistical transformation, and visual representation separate
4. **Common base classes**: Implements shared functionality in base classes with specialized subclasses
5. **Evolution toward declarative APIs**: Shifts toward more declarative, composable interfaces while maintaining backward compatibility

Sources: [README.md:14](), [doc/index.rst:44-55]()

---

# Page: Core Plotting Systems

# Core Plotting Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [doc/installing.rst](doc/installing.rst)
- [seaborn/__init__.py](seaborn/__init__.py)
- [seaborn/categorical.py](seaborn/categorical.py)
- [seaborn/widgets.py](seaborn/widgets.py)

</details>



## Purpose and Scope

This document describes the function-based plotting interface that forms the primary user-facing API of seaborn. It explains the fundamental two-tier organization (axes-level vs figure-level functions), the five core plotting modules, and how they integrate with the underlying infrastructure. For detailed information about individual plotting systems, see the subsections: [Categorical Plotting System](#2.1), [Relational Plotting System](#2.2), [Distribution Plotting System](#2.3), and [Matrix Visualization System](#2.4). For the newer declarative interface, see [Object-Oriented API](#5).

**Sources:** [seaborn/__init__.py:1-22]()

## Two-Tier Function Organization

Seaborn's function interface is organized into two distinct tiers: **axes-level functions** that plot onto a single matplotlib `Axes` object, and **figure-level functions** that create multi-panel figures by instantiating grid classes and mapping axes-level functions across panels.

### Architecture Overview

```mermaid
graph TB
    subgraph "Figure-Level Layer"
        relplot["relplot()<br/>Multi-panel relational plots"]
        catplot["catplot()<br/>Multi-panel categorical plots"]
        displot["displot()<br/>Multi-panel distribution plots"]
        lmplot["lmplot()<br/>Multi-panel regression plots"]
        pairplot["pairplot()<br/>Pairwise relationships"]
        jointplot["jointplot()<br/>Bivariate + marginals"]
    end
    
    subgraph "Grid Infrastructure"
        FacetGrid["FacetGrid<br/>Row/col/hue faceting"]
        PairGrid["PairGrid<br/>Pairwise matrix"]
        JointGrid["JointGrid<br/>Joint + marginals"]
    end
    
    subgraph "Axes-Level Layer"
        scatter["scatterplot()"]
        line["lineplot()"]
        strip["stripplot()"]
        box["boxplot()"]
        hist["histplot()"]
        kde["kdeplot()"]
        reg["regplot()"]
    end
    
    relplot --> FacetGrid
    catplot --> FacetGrid
    displot --> FacetGrid
    lmplot --> FacetGrid
    pairplot --> PairGrid
    jointplot --> JointGrid
    
    FacetGrid --> scatter
    FacetGrid --> line
    FacetGrid --> strip
    FacetGrid --> box
    FacetGrid --> hist
    FacetGrid --> kde
    FacetGrid --> reg
    
    PairGrid --> scatter
    JointGrid --> scatter
    JointGrid --> hist
```

**Sources:** [seaborn/__init__.py:1-22](), [seaborn/categorical.py:38-46]()

### Axes-Level Functions

Axes-level functions accept an explicit `ax` parameter and draw directly onto the provided (or current) matplotlib `Axes`. They are designed for:

- Integration into existing matplotlib figure layouts
- Fine-grained control over plot positioning
- Combination with other matplotlib or seaborn plots
- Direct manipulation of axes properties

These functions work with seaborn's semantic mapping system (hue, size, style) but operate within a single subplot.

### Figure-Level Functions

Figure-level functions manage the entire matplotlib `Figure` and create one or more subplots. They are designed for:

- Quick exploratory visualization with faceting
- Consistent multi-panel layouts
- Automatic legend and label management
- Dataset-level operations with row/column conditioning

Figure-level functions use the `kind` parameter to select which axes-level function to map across subplots (for `relplot`, `catplot`, and `displot`).

**Sources:** [seaborn/categorical.py:41-46]()

## Core Plotting Modules

The function interface is organized into five domain-specific modules, each providing functions for a particular class of statistical graphics.

### Module Organization

| Module | File | Axes-Level Functions | Figure-Level Function | Primary Use Case |
|--------|------|---------------------|----------------------|------------------|
| Relational | `relational.py` | `scatterplot()`, `lineplot()` | `relplot()` | Relationships between continuous variables |
| Categorical | `categorical.py` | `stripplot()`, `swarmplot()`, `boxplot()`, `violinplot()`, `boxenplot()`, `barplot()`, `pointplot()`, `countplot()` | `catplot()` | Distributions across categorical groups |
| Distribution | `distributions.py` | `histplot()`, `kdeplot()`, `ecdfplot()`, `rugplot()` | `displot()` | Univariate and bivariate distributions |
| Regression | `regression.py` | `regplot()`, `residplot()` | `lmplot()` | Linear regression with confidence intervals |
| Matrix | `matrix.py` | `heatmap()`, `clustermap()` | N/A | 2D rectangular data visualization |

**Sources:** [seaborn/__init__.py:1-22](), [seaborn/categorical.py:41-46]()

### Module-to-Code Mapping

```mermaid
graph LR
    subgraph "seaborn.categorical"
        catplot_fn["catplot()"]
        stripplot_fn["stripplot()"]
        swarmplot_fn["swarmplot()"]
        boxplot_fn["boxplot()"]
        violinplot_fn["violinplot()"]
        boxenplot_fn["boxenplot()"]
        barplot_fn["barplot()"]
        pointplot_fn["pointplot()"]
        countplot_fn["countplot()"]
        CatPlotter["_CategoricalPlotter"]
    end
    
    subgraph "seaborn.relational"
        relplot_fn["relplot()"]
        scatterplot_fn["scatterplot()"]
        lineplot_fn["lineplot()"]
        RelPlotter["_RelationalPlotter"]
    end
    
    subgraph "seaborn.distributions"
        displot_fn["displot()"]
        histplot_fn["histplot()"]
        kdeplot_fn["kdeplot()"]
        ecdfplot_fn["ecdfplot()"]
        rugplot_fn["rugplot()"]
        DistPlotter["_DistributionPlotter"]
    end
    
    subgraph "seaborn.regression"
        lmplot_fn["lmplot()"]
        regplot_fn["regplot()"]
        residplot_fn["residplot()"]
        RegPlotter["_RegressionPlotter"]
    end
    
    subgraph "seaborn.matrix"
        heatmap_fn["heatmap()"]
        clustermap_fn["clustermap()"]
    end
    
    catplot_fn -.uses.-> stripplot_fn
    catplot_fn -.uses.-> boxplot_fn
    stripplot_fn --> CatPlotter
    boxplot_fn --> CatPlotter
    
    relplot_fn -.uses.-> scatterplot_fn
    relplot_fn -.uses.-> lineplot_fn
    scatterplot_fn --> RelPlotter
    lineplot_fn --> RelPlotter
    
    displot_fn -.uses.-> histplot_fn
    displot_fn -.uses.-> kdeplot_fn
    histplot_fn --> DistPlotter
    kdeplot_fn --> DistPlotter
    
    lmplot_fn -.uses.-> regplot_fn
    regplot_fn --> RegPlotter
```

**Sources:** [seaborn/__init__.py:1-22](), [seaborn/categorical.py:41-46]()

## Common Infrastructure

All plotting modules build upon shared infrastructure that handles data processing, semantic mapping, and visual encoding.

### Base Class Hierarchy

```mermaid
graph TB
    VectorPlotter["VectorPlotter<br/>seaborn._base.VectorPlotter<br/>Data normalization, variable assignment"]
    
    CatPlotter["_CategoricalPlotter<br/>seaborn.categorical._CategoricalPlotter<br/>Categorical axis handling, dodging"]
    
    RelPlotter["_RelationalPlotter<br/>seaborn.relational._RelationalPlotter<br/>Line aggregation, error estimation"]
    
    DistPlotter["_DistributionPlotter<br/>seaborn.distributions._DistributionPlotter<br/>Density estimation, binning"]
    
    RegPlotter["_RegressionPlotter<br/>seaborn.regression._RegressionPlotter<br/>Regression fitting, confidence bands"]
    
    VectorPlotter --> CatPlotter
    VectorPlotter --> RelPlotter
    VectorPlotter --> DistPlotter
    VectorPlotter --> RegPlotter
    
    CatPlotter --> plot_strips["plot_strips()"]
    CatPlotter --> plot_boxes["plot_boxes()"]
    CatPlotter --> plot_violins["plot_violins()"]
    
    RelPlotter --> plot_scatter["plot()"]
    RelPlotter --> plot_line["plot()"]
    
    DistPlotter --> plot_hist["plot_univariate_histogram()"]
    DistPlotter --> plot_kde["plot_univariate_density()"]
```

**Sources:** [seaborn/categorical.py:49-133](), [seaborn/_base.py:1-50]()

### _CategoricalPlotter Infrastructure

The `_CategoricalPlotter` class extends `VectorPlotter` to provide specialized functionality for categorical data:

**Key Features:**
- **Orientation inference**: Automatically determines horizontal vs vertical orientation [seaborn/categorical.py:109-114]()
- **Categorical axis handling**: Manages discrete category levels and ordering [seaborn/categorical.py:130-132]()
- **Dodging**: Offsets overlapping elements when using hue [seaborn/categorical.py:394-407]()
- **Wide-form handling**: Special logic for wide-format data interpretation [seaborn/categorical.py:78-90]()
- **Native width calculation**: Determines spacing between categories [seaborn/categorical.py:432-445]()

The class defines standard structures for data interpretation [seaborn/categorical.py:51-52]():
```python
wide_structure = {"x": "@columns", "y": "@values", "hue": "@columns"}
flat_structure = {"y": "@values"}
```

**Sources:** [seaborn/categorical.py:49-446]()

### Plot Rendering Methods

Each `_CategoricalPlotter` instance provides plot-specific rendering methods that are called by the public functions:

```mermaid
graph LR
    subgraph "Public Functions"
        stripplot
        swarmplot
        boxplot
        violinplot
        boxenplot
        barplot
        pointplot
    end
    
    subgraph "Rendering Methods"
        plot_strips["plot_strips()"]
        plot_swarms["plot_swarms()"]
        plot_boxes["plot_boxes()"]
        plot_violins["plot_violins()"]
        plot_boxens["plot_boxens()"]
        plot_bars["plot_bars()"]
        plot_points["plot_points()"]
    end
    
    stripplot --> plot_strips
    swarmplot --> plot_swarms
    boxplot --> plot_boxes
    violinplot --> plot_violins
    boxenplot --> plot_boxens
    barplot --> plot_bars
    pointplot --> plot_points
```

Each rendering method:
1. Iterates over subsets of data using `iter_data()` [seaborn/categorical.py:496-498]()
2. Applies transformations (e.g., dodging, jittering)
3. Inverts scale transformations for correct display [seaborn/categorical.py:509]()
4. Renders matplotlib artists (scatter, patches, lines)
5. Configures legends [seaborn/categorical.py:515]()

**Sources:** [seaborn/categorical.py:466-895]()

## Integration with Grid Systems

Figure-level functions instantiate grid classes to create multi-panel layouts. The integration follows a standard pattern:

### FacetGrid Integration Pattern

```mermaid
sequenceDiagram
    participant User
    participant catplot
    participant FacetGrid
    participant CatPlotter
    participant Axes
    
    User->>catplot: catplot(data, x, y, hue, kind="box")
    catplot->>FacetGrid: __init__(data, row, col, hue)
    FacetGrid->>FacetGrid: Create subplot grid
    catplot->>FacetGrid: map_dataframe(boxplot, x, y)
    
    loop For each facet
        FacetGrid->>CatPlotter: boxplot(subset_data, ax=ax)
        CatPlotter->>CatPlotter: __init__(data, variables)
        CatPlotter->>CatPlotter: plot_boxes()
        CatPlotter->>Axes: ax.bxp() or similar
    end
    
    FacetGrid->>FacetGrid: Add legends, labels
    FacetGrid-->>User: Return FacetGrid
```

The key steps in the integration:

1. **Figure-level function** (`catplot`, `relplot`, `displot`) parses parameters and instantiates a grid class [seaborn/categorical.py:3280-3300]()
2. **Grid class** creates subplot layout based on row/col/hue variables
3. **Grid mapping** calls axes-level function for each facet subset [seaborn/axisgrid.py:850-950]()
4. **Axes-level function** creates plotter instance and renders for single axes
5. **Grid finalization** adds legends, titles, and axis labels

**Sources:** [seaborn/categorical.py:3280-3450](), [seaborn/axisgrid.py:750-950]()

### Categorical Plot Function Signatures

Figure-level `catplot()` consolidates all categorical plot types through a `kind` parameter:

```python
def catplot(
    data=None, *, x=None, y=None, hue=None, row=None, col=None,
    kind="strip",  # Options: strip, swarm, box, violin, boxen, point, bar, count
    # ... faceting and styling parameters
)
```

Each axes-level function has a specialized signature:

| Function | Unique Parameters | Statistical Operation |
|----------|------------------|----------------------|
| `stripplot()` | `jitter`, `dodge` | None (raw data) |
| `swarmplot()` | `dodge`, `warn_thresh` | Beeswarm positioning |
| `boxplot()` | `whis`, `fliersize`, `linewidth` | Quartiles, outliers |
| `violinplot()` | `split`, `inner`, `density_norm` | KDE estimation |
| `boxenplot()` | `k_depth`, `width_method`, `outlier_prop` | Letter-value statistics |
| `barplot()` | `estimator`, `errorbar`, `err_kws` | Aggregation with CI |
| `pointplot()` | `markers`, `linestyles`, `dodge` | Aggregation with lines |
| `countplot()` | N/A | Count observations |

**Sources:** [seaborn/categorical.py:41-46](), [seaborn/categorical.py:2900-3100]()

## Data Flow Through Plotting Functions

Understanding how data flows from user input to rendered visualization is key to working with the function interface:

```mermaid
flowchart TD
    Input["User calls function<br/>data, x, y, hue, etc."]
    
    Plotter["Plotter instantiation<br/>_CategoricalPlotter(data, variables)"]
    
    VectorPlotter["VectorPlotter processing<br/>- Normalize to long-form<br/>- Infer variable types<br/>- Establish var_levels"]
    
    CatSpecific["Categorical-specific setup<br/>- Infer orientation<br/>- Set categorical order<br/>- Handle wide-form special cases"]
    
    Mapping["Semantic mapping<br/>HueMapping, SizeMapping<br/>Create lookup tables"]
    
    Iteration["Data iteration<br/>iter_data(grouping_vars)<br/>Subset by facet/hue"]
    
    Transform["Coordinate transform<br/>- Apply dodge offsets<br/>- Apply jitter<br/>- Compute statistics"]
    
    Scale["Scale inversion<br/>_invert_scale()<br/>Map back to axis space"]
    
    Render["Matplotlib rendering<br/>ax.scatter(), ax.bxp(), etc."]
    
    Legend["Legend configuration<br/>_configure_legend()"]
    
    Input --> Plotter
    Plotter --> VectorPlotter
    VectorPlotter --> CatSpecific
    CatSpecific --> Mapping
    Mapping --> Iteration
    Iteration --> Transform
    Transform --> Scale
    Scale --> Render
    Render --> Legend
```

**Key Processing Steps:**

1. **Variable Assignment** [seaborn/_base.py:300-500](): The `VectorPlotter.__init__()` method normalizes data format (wide to long), validates variable assignments, and infers variable types (numeric, categorical, temporal).

2. **Categorical Setup** [seaborn/categorical.py:56-132](): The `_CategoricalPlotter.__init__()` method handles orientation, establishes categorical order, and processes wide-form data conventions.

3. **Semantic Mapping** [seaborn/_base.py:600-800](): Creates `HueMapping`, `SizeMapping`, etc. objects that map data values to visual properties.

4. **Data Iteration** [seaborn/_base.py:1000-1200](): The `iter_data()` method yields subsets of data grouped by faceting variables and/or hue.

5. **Coordinate Transformation** [seaborn/categorical.py:394-420](): Apply position adjustments like dodging (`_dodge()`), compute statistics, apply jitter.

6. **Scale Inversion** [seaborn/categorical.py:409-420](): The `_invert_scale()` method converts computed values back to axis coordinate space, accounting for log scales or other transformations.

7. **Rendering** [seaborn/categorical.py:466-895](): Call matplotlib methods (`scatter()`, `bxp()`, `fill_betweenx()`, etc.) to create visual marks.

8. **Legend Configuration** [seaborn/categorical.py:421-430](): The `_configure_legend()` method adds legend with proper artists if semantic mappings are used.

**Sources:** [seaborn/categorical.py:49-895](), [seaborn/_base.py:100-1200]()

## Function Discovery and Module Exports

Each module explicitly declares its public API through the `__all__` list:

**Categorical Module** [seaborn/categorical.py:41-46]():
```python
__all__ = [
    "catplot",
    "stripplot", "swarmplot",
    "boxplot", "violinplot", "boxenplot",
    "pointplot", "barplot", "countplot",
]
```

The main package imports from all modules [seaborn/__init__.py:1-15]():
```python
from .relational import *
from .regression import *
from .categorical import *
from .distributions import *
from .matrix import *
from .axisgrid import *
```

This structure allows users to call functions directly as `sns.boxplot()` after `import seaborn as sns`.

**Sources:** [seaborn/__init__.py:1-22](), [seaborn/categorical.py:41-46]()

## Summary

The core plotting systems provide seaborn's primary user interface through a carefully designed two-tier architecture:

- **Axes-level functions** offer matplotlib-compatible plotting for single subplots with semantic mapping
- **Figure-level functions** create multi-panel visualizations through grid class integration
- **Five specialized modules** cover relational, categorical, distribution, regression, and matrix visualizations
- **Shared infrastructure** (`VectorPlotter`, semantic mapping, scale system) ensures consistency
- **Module-specific plotters** (`_CategoricalPlotter`, etc.) add domain-specific functionality

This architecture balances ease of use for quick exploratory analysis with fine-grained control for publication-quality figures, while maintaining a consistent API across all plot types.

For implementation details of specific plotting systems, see [Categorical Plotting System](#2.1), [Relational Plotting System](#2.2), [Distribution Plotting System](#2.3), and [Matrix Visualization System](#2.4). For multi-panel capabilities, see [Multi-plot Grid Systems](#3). For the internal infrastructure, see [Internal Architecture](#6).

**Sources:** [seaborn/__init__.py:1-22](), [seaborn/categorical.py:1-3450](), [seaborn/_base.py:1-1500]()

---

# Page: Categorical Plotting System

# Categorical Plotting System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/heat_scatter.py](examples/heat_scatter.py)
- [seaborn/_base.py](seaborn/_base.py)
- [seaborn/categorical.py](seaborn/categorical.py)
- [tests/test_axisgrid.py](tests/test_axisgrid.py)
- [tests/test_base.py](tests/test_base.py)
- [tests/test_categorical.py](tests/test_categorical.py)
- [tests/test_relational.py](tests/test_relational.py)
- [tests/test_utils.py](tests/test_utils.py)

</details>



## Purpose and Scope

The Categorical Plotting System provides functions for visualizing distributions and relationships where at least one variable is categorical (discrete, unordered groups). This system includes eight axes-level plotting functions organized by their visualization approach: scatter-based plots (`stripplot`, `swarmplot`), distribution plots (`boxplot`, `violinplot`, `boxenplot`), and statistical estimate plots (`barplot`, `pointplot`, `countplot`). These are unified under a single figure-level function `catplot` that creates multi-panel categorical visualizations.

For relational data visualization with continuous variables, see [Relational Plotting System](#2.2). For distribution visualization of continuous data, see [Distribution Plotting System](#2.3). For multi-panel grid layouts, see [FacetGrid System](#3.1).

**Sources:** [seaborn/categorical.py:41-46](), [seaborn/categorical.py:49-133]()

## Architecture Overview

The categorical plotting system is built around a shared infrastructure centered on the `_CategoricalPlotter` class, which extends `VectorPlotter` from the base layer. Each axes-level function creates a plotter instance, configures it, and calls specialized plotting methods.

```mermaid
graph TB
    subgraph "User Interface"
        catplot["catplot()<br/>Figure-level function"]
        stripplot["stripplot()"]
        swarmplot["swarmplot()"]
        boxplot["boxplot()"]
        violinplot["violinplot()"]
        boxenplot["boxenplot()"]
        barplot["barplot()"]
        pointplot["pointplot()"]
        countplot["countplot()"]
    end
    
    subgraph "Infrastructure Layer"
        CatPlotter["_CategoricalPlotter<br/>Base plotter class"]
        VectorPlotter["VectorPlotter<br/>from _base.py"]
    end
    
    subgraph "Statistical Components"
        KDE["KDE<br/>Kernel density estimation"]
        LetterValues["LetterValues<br/>Boxen statistics"]
        EstimateAggregator["EstimateAggregator<br/>Mean/median with CI"]
        WeightedAggregator["WeightedAggregator<br/>Weighted statistics"]
    end
    
    subgraph "Support Classes"
        Beeswarm["Beeswarm<br/>Swarm positioning algorithm"]
        BoxPlotContainer["BoxPlotContainer<br/>Matplotlib container"]
    end
    
    catplot --> FacetGrid["FacetGrid<br/>Multi-panel layout"]
    catplot --> stripplot
    catplot --> swarmplot
    catplot --> boxplot
    catplot --> violinplot
    catplot --> boxenplot
    catplot --> barplot
    catplot --> pointplot
    catplot --> countplot
    
    stripplot --> CatPlotter
    swarmplot --> CatPlotter
    boxplot --> CatPlotter
    violinplot --> CatPlotter
    boxenplot --> CatPlotter
    barplot --> CatPlotter
    pointplot --> CatPlotter
    countplot --> CatPlotter
    
    CatPlotter --> VectorPlotter
    
    violinplot -.uses.-> KDE
    boxenplot -.uses.-> LetterValues
    barplot -.uses.-> EstimateAggregator
    barplot -.uses.-> WeightedAggregator
    pointplot -.uses.-> EstimateAggregator
    swarmplot -.uses.-> Beeswarm
    boxplot -.uses.-> BoxPlotContainer
```

**Sources:** [seaborn/categorical.py:49-133](), [seaborn/categorical.py:1-46](), [seaborn/categorical.py:1543-1632]()

## The _CategoricalPlotter Base Class

`_CategoricalPlotter` provides the shared infrastructure for all categorical plotting functions. It extends `VectorPlotter` and adds categorical-specific functionality.

### Key Responsibilities

| Responsibility | Implementation |
|---------------|----------------|
| Data structure handling | Wide-form, long-form, and flat data support |
| Orientation inference | Automatic detection of vertical vs horizontal plots |
| Categorical axis setup | Ordered levels, tick positioning, limits |
| Hue backwards compatibility | Legacy color mapping behavior |
| Dodging/positioning | Offset calculation for nested categories |
| Scale inversion | Transform data back to original scale |
| Legend configuration | Automatic legend generation |

### Initialization and Variable Assignment

The plotter initializes with special handling for categorical data:

```mermaid
flowchart TD
    Init["_CategoricalPlotter.__init__()"]
    SuperInit["VectorPlotter.__init__()<br/>Parse data and variables"]
    OrientSwap["Wide-form orientation swap<br/>Swap x/y if orient='h'/'y'"]
    ColorBackcompat["Color backwards compatibility<br/>Remove hue if color specified"]
    InferOrient["infer_orient()<br/>Determine v/h orientation"]
    AddCatVar["Add categorical variable<br/>If univariate, create empty category"]
    CatOrder["categorical_order()<br/>Determine level ordering"]
    
    Init --> SuperInit
    SuperInit --> OrientSwap
    OrientSwap --> ColorBackcompat
    ColorBackcompat --> InferOrient
    InferOrient --> AddCatVar
    AddCatVar --> CatOrder
```

**Sources:** [seaborn/categorical.py:56-133](), [seaborn/categorical.py:78-91](), [seaborn/categorical.py:109-128]()

### Orientation System

The categorical system uses an orientation concept to distinguish vertical (categorical on x-axis) from horizontal (categorical on y-axis) plots:

```mermaid
graph LR
    subgraph "Orientation='x' (vertical)"
        CatX["Categorical<br/>on x-axis"]
        ValY["Values<br/>on y-axis"]
        CatX --- ValY
    end
    
    subgraph "Orientation='y' (horizontal)"
        CatY["Categorical<br/>on y-axis"]
        ValX["Values<br/>on x-axis"]
        ValX --- CatY
    end
```

The orientation is stored in `self.orient` and used throughout plotting to determine which axis contains categorical data and which contains values.

**Sources:** [seaborn/categorical.py:104-115](), [seaborn/_base.py:1113-1162]()

### Categorical Axis Management

The `_adjust_cat_axis` method configures categorical axes after plotting:

- Disables grid lines on the categorical axis
- Sets axis limits to `[-0.5, n-0.5]` where n is the number of categories
- Inverts y-axis limits for horizontal orientation (maintains top-to-bottom ordering)
- Uses matplotlib's categorical units for proper tick positioning

**Sources:** [seaborn/categorical.py:354-384]()

### Dodging and Positioning

When using `hue` with categorical plots, elements may need to be "dodged" (offset) to avoid overlap:

```mermaid
flowchart LR
    Check["_dodge_needed()<br/>Check if hue causes overlap"]
    Calc["_dodge()<br/>Calculate offsets"]
    Apply["Apply offset to position"]
    
    Check -->|"dodge=True"| Calc
    Calc --> Apply
```

The `_dodge` method calculates position offsets based on:
- Number of hue levels
- Current hue level index
- Width of the category

**Sources:** [seaborn/categorical.py:385-408](), [seaborn/categorical.py:447-458]()

## Plot Types and Axes-Level Functions

The categorical system provides eight axes-level functions, each serving different visualization needs:

### Scatter-Based Plots

#### stripplot

Creates a categorical scatterplot with optional jitter. Each observation is drawn as a point with configurable jitter to reduce overlap.

```mermaid
graph TB
    Data["Input data"]
    Plotter["_CategoricalPlotter"]
    Method["plot_strips()"]
    Jitter["Apply jitter<br/>Random uniform offset"]
    Dodge["Apply dodge offset<br/>If hue present"]
    Scatter["ax.scatter()"]
    
    Data --> Plotter
    Plotter --> Method
    Method --> Jitter
    Jitter --> Dodge
    Dodge --> Scatter
```

Key parameters:
- `jitter`: Amount of jitter (True=0.1, or float value)
- `dodge`: Whether to separate hue levels horizontally
- Standard scatter parameters (size, marker, edgecolor, etc.)

**Sources:** [seaborn/categorical.py:466-516](), [seaborn/categorical.py:1686-1856]()

#### swarmplot

Creates a categorical scatterplot with a beeswarm algorithm that positions points to show the distribution while avoiding overlap.

The `Beeswarm` class implements the positioning algorithm:

```mermaid
flowchart TD
    Init["Initialize Beeswarm<br/>with width and orientation"]
    Sort["Sort points by value"]
    Position["For each point:"]
    FindSlot["Find non-overlapping position<br/>using neighbor checks"]
    Adjust["Adjust x/y offset"]
    Update["Update point collection"]
    
    Init --> Sort
    Sort --> Position
    Position --> FindSlot
    FindSlot --> Adjust
    Adjust --> Update
    Update -->|"More points"| Position
```

**Sources:** [seaborn/categorical.py:517-590](), [seaborn/categorical.py:60-271]()

### Distribution Plots

#### boxplot

Creates box-and-whisker plots using matplotlib's `bxp` function. Shows quartiles, whiskers, and outliers.

Statistical values computed:
- Q1 (25th percentile), median (50th), Q3 (75th)
- Whiskers: extend to 1.5 × IQR or last data point within range
- Outliers: points beyond whiskers

**Sources:** [seaborn/categorical.py:591-754](), [seaborn/categorical.py:1858-2090]()

#### violinplot

Creates violin plots combining a KDE with a mirrored area plot. Shows the full distribution shape.

```mermaid
flowchart LR
    Data["Grouped data"]
    KDE["KDE estimation<br/>_stats.density.KDE"]
    Norm["Density normalization<br/>area/count/width"]
    CommonNorm["Common normalization<br/>across hue levels"]
    Poly["PolyCollection<br/>for violin shapes"]
    Inner["Inner representation<br/>box/quart/stick/point"]
    
    Data --> KDE
    KDE --> Norm
    Norm --> CommonNorm
    CommonNorm --> Poly
    Poly --> Inner
```

Key parameters:
- `density_norm`: How to normalize density ('area', 'count', 'width')
- `common_norm`: Whether to use common normalization across hue levels
- `inner`: Inner plot representation ('box', 'quart', 'stick', 'point')
- `split`: Split violins for two hue levels
- `bw_method`, `bw_adjust`: KDE bandwidth control

**Sources:** [seaborn/categorical.py:896-1154](), [seaborn/categorical.py:2092-2394]()

#### boxenplot

Creates letter-value plots (enhanced box plots) showing more detailed distribution quantiles. Uses the `LetterValues` estimator.

```mermaid
flowchart TD
    Data["Value data"]
    LV["LetterValues estimator"]
    Quantiles["Compute letter-value quantiles<br/>Median, fourths, eighths, etc."]
    Widths["Calculate box widths<br/>exponential/linear/area"]
    Boxes["Draw nested boxes<br/>PatchCollection"]
    Median["Draw median line"]
    Fliers["Draw outliers"]
    
    Data --> LV
    LV --> Quantiles
    Quantiles --> Widths
    Widths --> Boxes
    Boxes --> Median
    Median --> Fliers
```

**Sources:** [seaborn/categorical.py:755-895](), [seaborn/categorical.py:2396-2616]()

### Statistical Estimate Plots

#### barplot

Shows point estimates and confidence intervals as bars. Uses `EstimateAggregator` or `WeightedAggregator`.

```mermaid
flowchart LR
    Group["Group by category"]
    Agg["EstimateAggregator<br/>compute mean/median"]
    CI["Compute confidence interval<br/>bootstrap/sd/se"]
    Bar["Draw bars<br/>ax.bar()"]
    Err["Draw error bars<br/>ax.errorbar()"]
    
    Group --> Agg
    Agg --> CI
    CI --> Bar
    Bar --> Err
```

**Sources:** [seaborn/categorical.py:1156-1290](), [seaborn/categorical.py:2618-2795]()

#### pointplot

Shows point estimates connected with lines. Similar to barplot but emphasizes change across categories.

Key features:
- Points for estimates
- Lines connecting points (can be disabled)
- Error bars for uncertainty
- Markers and linestyles can be mapped to hue

**Sources:** [seaborn/categorical.py:1292-1452](), [seaborn/categorical.py:2797-3030]()

#### countplot

Shows counts of observations in each category. Specialized barplot for counting.

```mermaid
flowchart LR
    Data["Input data"]
    Count["Count observations<br/>per category"]
    Bar["Draw bars<br/>using barplot logic"]
    
    Data --> Count
    Count --> Bar
```

**Sources:** [seaborn/categorical.py:1454-1542](), [seaborn/categorical.py:3032-3131]()

## Figure-Level Interface: catplot

`catplot` provides a unified interface to all categorical plots with multi-panel layouts via `FacetGrid`:

```mermaid
flowchart TD
    catplot["catplot(kind=...)"]
    Map{"kind parameter"}
    Strip["kind='strip'<br/>→ stripplot"]
    Swarm["kind='swarm'<br/>→ swarmplot"]
    Box["kind='box'<br/>→ boxplot"]
    Violin["kind='violin'<br/>→ violinplot"]
    Boxen["kind='boxen'<br/>→ boxenplot"]
    Bar["kind='bar'<br/>→ barplot"]
    Point["kind='point'<br/>→ pointplot"]
    Count["kind='count'<br/>→ countplot"]
    FG["FacetGrid"]
    Result["Multi-panel figure"]
    
    catplot --> Map
    Map --> Strip
    Map --> Swarm
    Map --> Box
    Map --> Violin
    Map --> Boxen
    Map --> Bar
    Map --> Point
    Map --> Count
    
    Strip --> FG
    Swarm --> FG
    Box --> FG
    Violin --> FG
    Boxen --> FG
    Bar --> FG
    Point --> FG
    Count --> FG
    
    FG --> Result
```

The function signature combines parameters from:
- `FacetGrid`: `row`, `col`, `col_wrap`, `height`, `aspect`
- Semantic mapping: `hue`, `palette`, `hue_order`
- Plot-specific parameters passed as kwargs to the underlying function

**Sources:** [seaborn/categorical.py:3133-3379](), [seaborn/categorical.py:1543-1632]()

## Data Flow Through Categorical Plotting

```mermaid
flowchart TB
    Input["User Input<br/>data, x, y, hue, etc."]
    
    subgraph "Variable Assignment"
        Parse["VectorPlotter.assign_variables()<br/>Normalize data format"]
        Orient["Orientation detection<br/>infer_orient()"]
        CatVar["Add categorical variable<br/>if univariate"]
        Order["categorical_order()<br/>Determine level ordering"]
    end
    
    subgraph "Semantic Mapping"
        HueMap["HueMapping<br/>if hue specified"]
    end
    
    subgraph "Data Iteration"
        Group["iter_data()<br/>Group by orient + hue"]
        SubData["Subsets for each group"]
    end
    
    subgraph "Statistical Computation"
        Stats["Compute statistics<br/>KDE, quantiles, aggregates"]
    end
    
    subgraph "Position Calculation"
        Native["_native_width<br/>Category spacing"]
        Dodge["_dodge()<br/>Hue offsets"]
        Jitter["Apply jitter<br/>for stripplot"]
        Scale["_invert_scale()<br/>Back to original scale"]
    end
    
    subgraph "Rendering"
        Artist["Create matplotlib artists<br/>scatter, bar, polygon, etc."]
        Adjust["_adjust_cat_axis()<br/>Set limits and ticks"]
        Legend["_configure_legend()"]
    end
    
    Input --> Parse
    Parse --> Orient
    Orient --> CatVar
    CatVar --> Order
    Order --> HueMap
    HueMap --> Group
    Group --> SubData
    SubData --> Stats
    Stats --> Native
    Native --> Dodge
    Dodge --> Jitter
    Jitter --> Scale
    Scale --> Artist
    Artist --> Adjust
    Adjust --> Legend
```

**Sources:** [seaborn/categorical.py:49-133](), [seaborn/categorical.py:354-431](), [seaborn/categorical.py:466-516]()

## Backwards Compatibility Features

The `_CategoricalPlotter` class includes several methods to maintain backwards compatibility with older seaborn versions:

### Hue Backwards Compatibility

The `_hue_backcompat` method handles legacy behavior where categorical axis was automatically colored by default:

**Sources:** [seaborn/categorical.py:134-186]()

### Palette Without Hue

The `_palette_without_hue_backcompat` method provides warnings when palette is specified without hue:

**Sources:** [seaborn/categorical.py:187-206]()

### Parameter Deprecations

Several methods handle deprecated parameters:
- `_point_kwargs_backcompat`: `scale` and `join` parameters
- `_err_kws_backcompat`: `errcolor`, `errwidth`, `capsize` parameters  
- `_violin_scale_backcompat`: `scale` and `scale_hue` parameters
- `_violin_bw_backcompat`: `bw` parameter
- `_boxen_scale_backcompat`: `scale` parameter

**Sources:** [seaborn/categorical.py:207-311]()

## Helper Functions and Utilities

### Color Complement

The `_complement_color` method automatically determines appropriate colors (e.g., for violin inner elements) based on the hue palette:

**Sources:** [seaborn/categorical.py:312-337]()

### Property Mapping with Hue

The `_map_prop_with_hue` method supports pointplot's ability to vary markers/linestyles by hue:

**Sources:** [seaborn/categorical.py:338-353]()

### Scale Inversion

The `_invert_scale` method applies inverse transformations to handle non-linear scales (e.g., log scale):

**Sources:** [seaborn/categorical.py:409-420]()

### Native Width Calculation

The `_native_width` property determines the unit spacing between categories:

**Sources:** [seaborn/categorical.py:432-446]()

## Statistical Components

The categorical system uses several statistical estimators from `seaborn._statistics`:

| Class | Purpose | Used By |
|-------|---------|---------|
| `EstimateAggregator` | Compute mean/median with confidence intervals | barplot, pointplot |
| `WeightedAggregator` | Compute weighted aggregates | barplot (with weights) |
| `LetterValues` | Compute letter-value quantiles | boxenplot |
| `KDE` | Kernel density estimation | violinplot |

**Sources:** [seaborn/categorical.py:32-36](), [seaborn/_stats/density.py:1-347](), [seaborn/_statistics.py:1-500]()

## Testing Infrastructure

The categorical plotting system has extensive test coverage in `tests/test_categorical.py`:

### Test Organization

| Test Class | Coverage |
|-----------|----------|
| `TestCategoricalPlotterNew` | Core plotter functionality |
| `SharedAxesLevelTests` | Common axes-level behavior |
| `SharedScatterTests` | stripplot/swarmplot tests |
| `SharedAggTests` | barplot/pointplot tests |
| `SharedPatchArtistTests` | boxplot/violinplot/boxenplot tests |
| Individual test classes | Function-specific tests |

The tests verify:
- Axis labels and limits
- Data positioning and transformations
- Color/size/style mapping
- Statistical computations
- Legend creation
- Wide/long/flat data formats
- Orientation handling
- Dodging and ordering

**Sources:** [tests/test_categorical.py:54-109](), [tests/test_categorical.py:111-215](), [tests/test_categorical.py:216-726]()

---

# Page: Relational Plotting System

# Relational Plotting System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/heat_scatter.py](examples/heat_scatter.py)
- [seaborn/_base.py](seaborn/_base.py)
- [seaborn/relational.py](seaborn/relational.py)
- [tests/test_axisgrid.py](tests/test_axisgrid.py)
- [tests/test_base.py](tests/test_base.py)
- [tests/test_categorical.py](tests/test_categorical.py)
- [tests/test_relational.py](tests/test_relational.py)
- [tests/test_utils.py](tests/test_utils.py)

</details>



## Purpose and Scope

The Relational Plotting System provides functions for visualizing the relationship between two numeric variables (`x` and `y`). This system includes two primary plot types: scatter plots and line plots. It supports semantic mappings (`hue`, `size`, `style`) to represent additional dimensions of data, and provides both axes-level functions for single plots and a figure-level function for creating multi-panel visualizations.

This document covers the relational plotting functions (`scatterplot`, `lineplot`, `relplot`) and their underlying infrastructure. For categorical plotting, see [2.1](#2.1). For distribution plotting, see [2.3](#2.3). For the objects interface alternative, see [5](#5).

Sources: [seaborn/relational.py:1-983]()

## Architecture Overview

The relational plotting system follows seaborn's two-tier architecture pattern:

```mermaid
graph TB
    subgraph "User Interface"
        scatterplot["scatterplot()<br/>Axes-level"]
        lineplot["lineplot()<br/>Axes-level"]
        relplot["relplot()<br/>Figure-level"]
    end
    
    subgraph "Plotter Classes"
        RelationalPlotter["_RelationalPlotter<br/>Base class"]
        ScatterPlotter["_ScatterPlotter<br/>Scatter implementation"]
        LinePlotter["_LinePlotter<br/>Line implementation"]
    end
    
    subgraph "Base Infrastructure"
        VectorPlotter["VectorPlotter<br/>Data handling & mapping"]
        SemanticMapping["SemanticMapping classes<br/>HueMapping, SizeMapping, StyleMapping"]
        EstimateAgg["EstimateAggregator<br/>Line aggregation & CI"]
    end
    
    subgraph "Output"
        Axes["matplotlib Axes<br/>Single plot"]
        FacetGrid["FacetGrid<br/>Multi-panel figure"]
    end
    
    scatterplot --> ScatterPlotter
    lineplot --> LinePlotter
    relplot --> ScatterPlotter
    relplot --> LinePlotter
    relplot --> FacetGrid
    
    ScatterPlotter --> RelationalPlotter
    LinePlotter --> RelationalPlotter
    RelationalPlotter --> VectorPlotter
    
    VectorPlotter --> SemanticMapping
    LinePlotter --> EstimateAgg
    
    scatterplot --> Axes
    lineplot --> Axes
    relplot --> FacetGrid
    
    FacetGrid -.maps.-> scatterplot
    FacetGrid -.maps.-> lineplot
```

**Axes-level functions** (`scatterplot`, `lineplot`) draw onto a single matplotlib Axes object and return that Axes. They are suitable for composing multi-plot figures manually or adding to existing axes.

**Figure-level function** (`relplot`) creates a FacetGrid and maps an axes-level function across its panels. It accepts a `kind` parameter to choose between scatter and line plots, plus `row`/`col` parameters for faceting.

Sources: [seaborn/relational.py:26-27](), [seaborn/relational.py:471-516](), [seaborn/relational.py:606-638](), [seaborn/relational.py:700-900]()

## Core Plotter Classes

### _RelationalPlotter

The base class for relational plotters, inheriting from `VectorPlotter`.

```mermaid
classDiagram
    class VectorPlotter {
        +plot_data: DataFrame
        +variables: dict
        +var_types: dict
        +assign_variables()
        +map_hue()
        +map_size()
        +map_style()
    }
    
    class _RelationalPlotter {
        +wide_structure: dict
        +sort: bool
    }
    
    class _ScatterPlotter {
        +_legend_attributes: list
        +_default_size_range: tuple
        +plot(ax, kws)
    }
    
    class _LinePlotter {
        +_legend_attributes: list
        +_default_size_range: tuple
        +estimator: callable
        +errorbar: str or tuple
        +n_boot: int
        +seed: int
        +sort: bool
        +orient: str
        +err_style: str
        +err_kws: dict
        +plot(ax, kws)
    }
    
    VectorPlotter <|-- _RelationalPlotter
    _RelationalPlotter <|-- _ScatterPlotter
    _RelationalPlotter <|-- _LinePlotter
```

The `_RelationalPlotter` class defines the `wide_structure` mapping that specifies how wide-form data is converted to long-form for plotting:

| Variable | Wide-form Source |
|----------|------------------|
| `x` | `@index` (row indices) |
| `y` | `@values` (cell values) |
| `hue` | `@columns` (column names) |
| `style` | `@columns` (column names) |

Sources: [seaborn/relational.py:188-196](), [seaborn/_base.py:1-27]()

### _ScatterPlotter

Handles scatter plot rendering. The `plot` method:

1. Drops NA values from `comp_data`
2. Converts data coordinates using axis transformations
3. Calls `ax.scatter()` with base kwargs
4. Applies semantic mappings (hue, size, style) to the resulting PathCollection
5. Sets edge linewidth based on marker sizes
6. Adds legend if requested

The `_default_size_range` for scatter plots is defined as `0.5 * markersize^2` to `2 * markersize^2`, where markersize comes from matplotlib rcParams.

Sources: [seaborn/relational.py:383-469]()

### _LinePlotter

Handles line plot rendering with optional aggregation and error representation. The `plot` method:

1. Initializes an aggregator (`EstimateAggregator` or `WeightedAggregator`)
2. Iterates over semantic subsets
3. Sorts data by x/y position if `sort=True`
4. Aggregates multiple y values at each x position if `estimator` is specified
5. Draws lines with `ax.plot()`
6. Applies semantic mappings (color, linewidth, dashes, markers)
7. Draws confidence intervals as bands or error bars if `errorbar` is specified

The `_default_size_range` for line plots is `0.5 * linewidth` to `2 * linewidth`.

Sources: [seaborn/relational.py:198-381]()

## Axes-Level Functions

### scatterplot()

Creates a scatter plot on a single Axes.

**Function signature:**
```python
def scatterplot(
    data=None, *,
    x=None, y=None, hue=None, size=None, style=None,
    palette=None, hue_order=None, hue_norm=None,
    sizes=None, size_order=None, size_norm=None,
    markers=True, style_order=None, legend="auto", ax=None,
    **kwargs
)
```

**Process flow:**

```mermaid
flowchart LR
    Input["Input:<br/>data, x, y<br/>hue, size, style"] --> Plotter["_ScatterPlotter<br/>instance"]
    Plotter --> MapSem["map_hue()<br/>map_size()<br/>map_style()"]
    MapSem --> CheckData{"has_xy_data?"}
    CheckData -->|No| ReturnAx["Return ax"]
    CheckData -->|Yes| Attach["_attach(ax)"]
    Attach --> Plot["plot(ax, kwargs)"]
    Plot --> DrawScatter["ax.scatter()"]
    DrawScatter --> ApplySem["Apply semantic<br/>mappings to<br/>PathCollection"]
    ApplySem --> Legend["Add legend<br/>if requested"]
    Legend --> ReturnAx
```

**Key features:**
- Semantic variable `style` maps to marker shapes
- Semantic variable `size` maps to marker areas (not diameter)
- Semantic variable `hue` maps to marker facecolors
- Marker edge linewidth is automatically calculated as `0.08 * sqrt(10th percentile of sizes)` unless explicitly provided

Sources: [seaborn/relational.py:606-697]()

### lineplot()

Creates a line plot with optional aggregation and error representation.

**Function signature:**
```python
def lineplot(
    data=None, *,
    x=None, y=None, hue=None, size=None, style=None, units=None, weights=None,
    palette=None, hue_order=None, hue_norm=None,
    sizes=None, size_order=None, size_norm=None,
    dashes=True, markers=None, style_order=None,
    estimator="mean", errorbar=("ci", 95), n_boot=1000, seed=None,
    orient="x", sort=True, err_style="band", err_kws=None,
    legend="auto", ci="deprecated", ax=None, **kwargs
)
```

**Process flow:**

```mermaid
flowchart TB
    Input["Input:<br/>data, variables<br/>aggregation params"] --> Plotter["_LinePlotter<br/>instance"]
    Plotter --> MapSem["map_hue()<br/>map_size()<br/>map_style()"]
    MapSem --> Attach["_attach(ax)"]
    Attach --> IterGroups["Iterate over<br/>semantic groups"]
    
    IterGroups --> Sort{"sort=True?"}
    Sort -->|Yes| SortData["Sort by<br/>units, orient, other"]
    Sort -->|No| CheckEst
    SortData --> CheckEst
    
    CheckEst{"estimator<br/>specified?"}
    CheckEst -->|Yes| Group["Group by orient var"]
    CheckEst -->|No| SetNaN["Set min/max to NaN"]
    
    Group --> Agg["EstimateAggregator<br/>compute mean & CI"]
    Agg --> Transform
    SetNaN --> Transform
    
    Transform["Apply inverse<br/>axis transforms"] --> DrawLines["ax.plot()"]
    DrawLines --> ApplySem["Apply semantic<br/>mappings:<br/>color, linewidth<br/>dashes, markers"]
    
    ApplySem --> CheckErr{"errorbar<br/>specified?"}
    CheckErr -->|"band"| FillBetween["ax.fill_between()"]
    CheckErr -->|"bars"| ErrorBar["ax.errorbar()"]
    CheckErr -->|No| Legend
    
    FillBetween --> Legend["Add legend<br/>if requested"]
    ErrorBar --> Legend
    Legend --> Return["Return ax"]
```

**Key features:**
- `estimator` parameter: aggregates multiple y values at each x position (default: "mean")
- `errorbar` parameter: controls error representation ("ci" for confidence interval, "sd" for standard deviation, etc.)
- `err_style` parameter: "band" for shaded regions or "bars" for error bars
- `units` parameter: draws separate lines for each unit without legend entries
- `weights` parameter: enables weighted estimation (requires `WeightedAggregator`)

Sources: [seaborn/relational.py:471-603]()

## Figure-Level Function: relplot()

The `relplot()` function creates a FacetGrid and maps an axes-level function across its panels.

**Function signature:**
```python
def relplot(
    data=None, *,
    x=None, y=None, hue=None, size=None, style=None, units=None, weights=None,
    row=None, col=None, col_wrap=None, row_order=None, col_order=None,
    palette=None, hue_order=None, hue_norm=None,
    sizes=None, size_order=None, size_norm=None,
    markers=None, dashes=None, style_order=None,
    legend="auto", kind="scatter", height=5, aspect=1, facet_kws=None,
    **kwargs
)
```

**Workflow:**

```mermaid
flowchart TB
    Input["Input:<br/>kind='scatter'|'line'"] --> SelectPlotter{"kind?"}
    
    SelectPlotter -->|"scatter"| ScatterSetup["Plotter = _ScatterPlotter<br/>func = scatterplot<br/>markers = True"]
    SelectPlotter -->|"line"| LineSetup["Plotter = _LinePlotter<br/>func = lineplot<br/>dashes = True"]
    
    ScatterSetup --> CreatePlotter
    LineSetup --> CreatePlotter
    
    CreatePlotter["Create plotter instance<br/>with full dataset"] --> MapSem["Map semantics:<br/>hue, size, style"]
    
    MapSem --> ExtractMappings["Extract mapping tables<br/>from plotter"]
    ExtractMappings --> PrepareVars["Prepare variables for<br/>FacetGrid & plotting"]
    
    PrepareVars --> RenameVars["Rename plot vars<br/>with underscore prefix<br/>to avoid collisions"]
    
    RenameVars --> CreateGrid["FacetGrid(data, row, col,<br/>col_wrap, height, aspect)"]
    
    CreateGrid --> MapFunc["grid.map_dataframe(func,<br/>**plot_kws)"]
    
    MapFunc --> SetLabels["grid.set_axis_labels(x, y)"]
    
    SetLabels --> CheckLegend{"legend?"}
    CheckLegend -->|Yes| AddLegend["grid.add_legend()"]
    CheckLegend -->|No| Return
    AddLegend --> Return["Return FacetGrid"]
```

**Key implementation details:**

1. **Plotter selection** (lines 711-726): Based on `kind` parameter, selects `_ScatterPlotter` or `_LinePlotter` and sets appropriate defaults.

2. **Full-dataset mapping** (lines 748-756): Creates a plotter with the full dataset to establish semantic mappings once, then extracts the lookup tables.

3. **Variable renaming** (lines 809-825): Plot variables are renamed with underscore prefix (e.g., `_x`, `_y`) to avoid collisions with faceting variables.

4. **FacetGrid integration** (lines 829-835): Creates FacetGrid with the renamed data and maps the axes-level function across panels.

5. **Legend handling** (lines 844-879): Reconstructs legend using the original plotter's mapping data, filtering kwargs to include only relevant matplotlib artist properties.

Sources: [seaborn/relational.py:700-982]()

## Data Flow Through the System

```mermaid
flowchart TB
    subgraph "Input Stage"
        RawData["Raw data:<br/>DataFrame, arrays,<br/>or wide-form"]
        Variables["Variable assignments:<br/>x, y, hue, size, style"]
    end
    
    subgraph "VectorPlotter Processing"
        AssignVars["assign_variables()<br/>Normalize to long-form<br/>Infer variable types"]
        PlotData["plot_data: DataFrame<br/>Long-form, one row per point"]
        VarTypes["var_types: dict<br/>numeric/categorical/datetime"]
    end
    
    subgraph "Semantic Mapping"
        MapHue["map_hue()<br/>HueMapping → colors"]
        MapSize["map_size()<br/>SizeMapping → sizes"]
        MapStyle["map_style()<br/>StyleMapping → markers/dashes"]
    end
    
    subgraph "Statistical Processing (lineplot only)"
        Group["Group by x position"]
        Agg["EstimateAggregator<br/>Compute mean & CI"]
        SubData["Aggregated subset data"]
    end
    
    subgraph "Rendering"
        Transform["Apply inverse<br/>axis transforms"]
        Draw["ax.scatter() or ax.plot()"]
        ApplyMappings["Apply semantic mappings<br/>to artists"]
        Legend["Create legend<br/>from mapping data"]
    end
    
    RawData --> AssignVars
    Variables --> AssignVars
    AssignVars --> PlotData
    AssignVars --> VarTypes
    
    PlotData --> MapHue
    PlotData --> MapSize
    PlotData --> MapStyle
    VarTypes --> MapHue
    VarTypes --> MapSize
    VarTypes --> MapStyle
    
    MapHue --> Group
    MapSize --> Group
    MapStyle --> Group
    PlotData --> Group
    
    Group --> Agg
    Agg --> SubData
    
    SubData --> Transform
    Transform --> Draw
    Draw --> ApplyMappings
    
    MapHue -.lookup.-> ApplyMappings
    MapSize -.lookup.-> ApplyMappings
    MapStyle -.lookup.-> ApplyMappings
    
    ApplyMappings --> Legend
```

**Wide-form to long-form conversion** (for DataFrames, arrays, dicts):

| Wide Structure | Long Structure |
|----------------|----------------|
| Row indices → | x values |
| Cell values → | y values |
| Column names → | hue/style levels |

Sources: [seaborn/relational.py:188-196](), [seaborn/_base.py:600-850]()

## Semantic Mappings in Relational Plots

Relational plots support three semantic variables that map data to visual properties:

### Mapping Summary Table

| Semantic | Scatter Plot | Line Plot | Data Types | Default Behavior |
|----------|--------------|-----------|------------|------------------|
| `hue` | Facecolor | Line color | numeric, categorical, datetime | Categorical: color cycle; Numeric: sequential colormap |
| `size` | Marker area | Line width | numeric, categorical | Categorical: evenly-spaced; Numeric: linear scale |
| `style` | Marker shape | Dash pattern + marker | categorical | Unique markers/dashes from default sets |

### Hue Mapping

```mermaid
flowchart LR
    HueVar["hue variable"] --> InferType{"Variable type?"}
    
    InferType -->|numeric| NumMapping["Numeric mapping:<br/>- Default: 'ch:' colormap<br/>- Maps to continuous colors<br/>- Uses Normalize object"]
    InferType -->|categorical| CatMapping["Categorical mapping:<br/>- Default: color cycle<br/>- Dict lookup table<br/>- One color per level"]
    InferType -->|datetime| DateMapping["Datetime mapping:<br/>Treated as categorical"]
    
    NumMapping --> LookupNum["lookup_table:<br/>dict + colormap interpolation"]
    CatMapping --> LookupCat["lookup_table:<br/>dict with all levels"]
    DateMapping --> LookupCat
```

**Configuration parameters:**
- `palette`: Color specification (name, list, dict, or colormap object)
- `hue_order`: Order of categorical levels
- `hue_norm`: Normalization for numeric data (tuple or Normalize object)

Sources: [seaborn/_base.py:88-296](), [seaborn/relational.py:72-90]()

### Size Mapping

For scatter plots, size maps to marker area (in points squared). For line plots, size maps to line width (in points).

**Numeric data:**
- Default range: `_default_size_range` from plotter class
- Specified via `sizes=(min, max)` tuple
- Values normalized using `Normalize` object (default: linear)

**Categorical data:**
- Evenly-spaced values in descending order (largest for first level)
- Can specify explicit sizes via dict or list

Sources: [seaborn/_base.py:298-517](), [seaborn/relational.py:90-107]()

### Style Mapping

Style is always categorical. For scatter plots, it maps to marker shapes. For line plots, it maps to both dash patterns and marker shapes.

**Default behavior:**
- Uses `unique_markers()` and `unique_dashes()` to generate distinct styles
- Validates that markers are either all filled or all line-art (no mixing)

**Configuration:**
- `markers`: Boolean, list, or dict
  - `True`: Use default markers
  - `False`: No markers (line plots only)
  - List/dict: Explicit marker specification
- `dashes`: Boolean, list, or dict
  - `True`: Use default dash patterns
  - `False`: Solid lines only
  - List/dict: Explicit dash patterns

Sources: [seaborn/_base.py:519-617](), [seaborn/relational.py:108-130]()

## Line Aggregation and Error Representation

The `lineplot()` function includes sophisticated aggregation and error estimation capabilities.

### Aggregation Flow

```mermaid
flowchart TB
    Input["Multiple y values<br/>at same x position"] --> CheckEst{"estimator<br/>parameter?"}
    
    CheckEst -->|None| NoAgg["Draw all observations<br/>No aggregation"]
    CheckEst -->|Specified| GroupBy["groupby(x).apply(agg)"]
    
    GroupBy --> CheckWeight{"weights<br/>provided?"}
    CheckWeight -->|Yes| WeightedAgg["WeightedAggregator<br/>Weighted mean only"]
    CheckWeight -->|No| EstAgg["EstimateAggregator<br/>Any pandas method or callable"]
    
    WeightedAgg --> Compute
    EstAgg --> Compute
    
    Compute["Compute estimate<br/>and error bounds"] --> Result["Aggregated y value<br/>ymin, ymax"]
    
    Result --> CheckStyle{"err_style?"}
    CheckStyle -->|"band"| Band["ax.fill_between()<br/>Shaded region"]
    CheckStyle -->|"bars"| Bars["ax.errorbar()<br/>Error bars with caps"]
    CheckStyle -->|None| NoDraw["No error display"]
```

### EstimateAggregator

The `EstimateAggregator` class (from `seaborn/_statistics.py`) computes point estimates and confidence intervals:

**Parameters:**
- `estimator`: Pandas method name (e.g., "mean", "median") or callable
- `errorbar`: Error representation specification
  - `("ci", level)`: Bootstrap confidence interval (default: 95%)
  - `("pi", level)`: Percentile interval
  - `("se", multiplier)`: Standard error × multiplier
  - `"sd"`: Standard deviation
  - `None`: No error bars

**Output columns:**
- `{orient}`: The grouping variable (x or y)
- `{other}`: The estimated value
- `{other}min`: Lower error bound
- `{other}max`: Upper error bound

Sources: [seaborn/relational.py:256-302](), [seaborn/_statistics.py:EstimateAggregator]()

### Error Style Rendering

**Band style** (default):
```python
ax.fill_between(x, ymin, ymax, color=line_color, alpha=0.2, **err_kws)
```

**Bars style:**
```python
ax.errorbar(x, y, yerr=(y - ymin, ymax - y), 
            linestyle="", color=line_color, **err_kws)
```

The error bars inherit the line's capstyle and alpha properties.

Sources: [seaborn/relational.py:337-370]()

## Integration with FacetGrid

The `relplot()` function's integration with FacetGrid involves several key steps to ensure proper data handling and legend creation:

### Variable Collision Avoidance

```mermaid
flowchart LR
    OrigVars["Original variables:<br/>x, y, hue, size, style"] --> Plotter["Create plotter with<br/>full dataset"]
    
    Plotter --> Extract["Extract semantic<br/>mapping tables"]
    
    Extract --> Rename["Rename plot variables:<br/>x → _x<br/>y → _y<br/>hue → _hue<br/>etc."]
    
    Rename --> GridVars["Grid variables:<br/>row, col<br/>(keep original names)"]
    
    GridVars --> Merge["Merge into single<br/>DataFrame with<br/>both sets of names"]
    
    Merge --> FacetGrid["FacetGrid created with<br/>grid variable names"]
    
    FacetGrid --> MapDF["map_dataframe() with<br/>plot variable names<br/>(_x, _y, etc.)"]
```

This renaming strategy (lines 809-825) prevents collisions when a variable is used for both faceting and a semantic mapping (e.g., using "size" for both `col` and `size`).

Sources: [seaborn/relational.py:809-825]()

### Legend Reconstruction

Because FacetGrid creates multiple axes, the legend must be generated separately from the individual plot calls:

```mermaid
flowchart TB
    MapComplete["Mapping complete across<br/>all FacetGrid axes"] --> UseOriginal["Restore original<br/>plot_data to plotter"]
    
    UseOriginal --> FilterKwargs["Filter kwargs to include<br/>only artist properties:<br/>color, alpha, marker,<br/>linewidth, etc."]
    
    FilterKwargs --> AddLegendData["plotter.add_legend_data():<br/>Build legend_data dict<br/>with proper attributes"]
    
    AddLegendData --> CreateLegend["grid.add_legend():<br/>Create single legend<br/>for all panels"]
    
    CreateLegend --> Position["Position legend<br/>outside grid or<br/>in first axes"]
```

The legend uses the original un-aggregated data to ensure numeric semantics display correctly (e.g., with proper data types rather than forced categorical).

Sources: [seaborn/relational.py:844-879]()

### Mapping Strategy

The axes-level function is called via `map_dataframe()` rather than `map()`, which passes the subset DataFrame as a `data` argument. This allows the function to receive both the data and the variable names:

```python
g.map_dataframe(func, x="_x", y="_y", hue="_hue", ...)
```

Each subset is automatically filtered by the FacetGrid before being passed to the plotting function.

Sources: [seaborn/axisgrid.py:FacetGrid.map_dataframe](), [seaborn/relational.py:838-842]()

---

# Page: Distribution Plotting System

# Distribution Plotting System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/whatsnew/v0.12.2.rst](doc/whatsnew/v0.12.2.rst)
- [seaborn/_core/scales.py](seaborn/_core/scales.py)
- [seaborn/distributions.py](seaborn/distributions.py)
- [tests/_core/test_scales.py](tests/_core/test_scales.py)
- [tests/test_distributions.py](tests/test_distributions.py)

</details>



## Purpose and Scope

This document covers Seaborn's distribution plotting system, which provides visualization capabilities for univariate and bivariate statistical distributions. The system includes histograms, kernel density estimation (KDE) plots, empirical cumulative distribution function (ECDF) plots, and rug plots. For information about categorical plots (e.g., boxplots, violinplots), see [Categorical Plotting System](#2.1). For relational plots (e.g., scatterplots, lineplots), see [Relational Plotting System](#2.2).

## System Architecture

The distribution plotting system consists of a core plotter class, statistical estimators that transform data, and multiple user-facing functions for different visualization types.

### Overall Structure

```mermaid
classDiagram
    class VectorPlotter {
        +__init__(data, variables)
        +plot_data
        +comp_data
        +variables
        +var_types
    }
    
    class _DistributionPlotter {
        +__init__(data, variables)
        +univariate
        +data_variable
        +has_xy_data
        +plot_univariate_histogram()
        +plot_bivariate_histogram()
        +plot_univariate_density()
        +_compute_univariate_density()
        +_resolve_multiple()
    }
    
    class KDE {
        +__init__(bw_method, bw_adjust, gridsize, cut, clip, cumulative)
        +define_support()
        +__call__(x1, x2, weights)
    }
    
    class Histogram {
        +__init__(stat, bins, binwidth, binrange, discrete, cumulative)
        +define_bin_params()
        +__call__(x1, x2, weights)
    }
    
    class ECDF {
        +__init__(stat, complementary)
        +__call__(x1, x2, weights)
    }
    
    class UserFunctions {
        +histplot()
        +kdeplot()
        +ecdfplot()
        +rugplot()
        +displot()
    }
    
    VectorPlotter <|-- _DistributionPlotter
    _DistributionPlotter ..> KDE : uses
    _DistributionPlotter ..> Histogram : uses
    _DistributionPlotter ..> ECDF : uses
    UserFunctions ..> _DistributionPlotter : creates
```

Sources: [seaborn/distributions.py:98-1016](), [seaborn/_statistics.py:42-195](), [seaborn/_statistics.py:402-453]()

### Data Flow Process

```mermaid
flowchart LR
    inputData["Input Data"] --> DataProcessing
    
    subgraph DataProcessing
        transformation["Statistical Transformation"]
        discreteBins["Discrete Binning\n(for histograms)"]
        densityEstimation["Density Estimation\n(for KDE)"]
        cumulativeCalc["Cumulative Calculation\n(for ECDF)"]
    end
    
    subgraph Visualization
        drawing["Drawing Distribution"]
        multipleRes["Multiple Resolution\n(layer/stack/fill)"]
        styling["Visual Styling"]
    end
    
    DataProcessing --> Visualization
    Visualization --> Output["Rendered Plot"]
    
    StatClasses["Statistical Classes:\nKDE, Histogram, ECDF"] -.-> transformation
    PlotterClass["_DistributionPlotter"] -.-> drawing
    UserFunctions["User Functions:\nhistplot, kdeplot, etc."] -.-> inputData
```

Sources: [seaborn/distributions.py:298-370](), [seaborn/distributions.py:376-739](), [seaborn/distributions.py:897-1016]()

## Core Components

### _DistributionPlotter Class

The `_DistributionPlotter` class extends `VectorPlotter` and is the central class for plotting distributions. It handles both univariate and bivariate distributions with different visualization methods.

Key features:
- Determines whether a plot is univariate or bivariate
- Manages multiple distribution groups
- Handles different statistical transformations
- Controls visual attributes based on semantics

```
class _DistributionPlotter(VectorPlotter):
    # Handles univariate/bivariate determination
    @property
    def univariate(self):
        return bool({"x", "y"} - set(self.variables))
        
    # Core plotting methods
    def plot_univariate_histogram(self, multiple, element, fill, ...)
    def plot_bivariate_histogram(self, common_bins, common_norm, ...)
    def plot_univariate_density(self, multiple, common_norm, ...)
```

Sources: [seaborn/distributions.py:99-169](), [seaborn/distributions.py:376-739](), [seaborn/distributions.py:897-1016]()

### Statistical Estimators

Three main estimator classes handle the statistical transformations:

1. **KDE (Kernel Density Estimation)**:
   - Computes smooth density estimates
   - Controls bandwidth, grid size, and boundary handling
   - Supports univariate and bivariate estimation

2. **Histogram**:
   - Counts observations in discrete bins
   - Supports multiple statistics (count, density, probability)
   - Handles bin size determination

3. **ECDF (Empirical Cumulative Distribution Function)**:
   - Calculates cumulative distributions
   - Supports proportion, percent, or count statistics
   - Can produce complementary CDF (1-CDF)

Sources: [seaborn/_statistics.py:42-195](), [seaborn/_statistics.py:200-399](), [seaborn/_statistics.py:402-453]()

### User-Facing Functions

The distribution system exposes several functions for end users:

```mermaid
flowchart TD
    user["User"] --> functions

    subgraph functions["Public Functions"]
        displot["displot()\nFigure-level function"]
        histplot["histplot()\nAxes-level function"]
        kdeplot["kdeplot()\nAxes-level function"]
        ecdfplot["ecdfplot()\nAxes-level function"]
        rugplot["rugplot()\nAxes-level function"]
    end

    displot --> plotter["_DistributionPlotter"]
    histplot --> plotter
    kdeplot --> plotter
    ecdfplot --> plotter
    rugplot --> plotter

    subgraph estimators["Statistical Estimators"]
        kde["KDE"]
        hist["Histogram"]
        ecdf["ECDF"]
    end

    plotter --> kde
    plotter --> hist
    plotter --> ecdf
```

Sources: [seaborn/distributions.py:45](), [seaborn/_statistics.py:42-453]()

## Distribution Plot Types

### Histograms (histplot)

Histograms display the distribution by counting observations in discrete bins. The `histplot` function uses the `Histogram` estimator and `plot_univariate_histogram` or `plot_bivariate_histogram` methods.

Key features:
- Configurable binning (auto, fixed count, fixed width)
- Multiple statistics (count, frequency, density, probability)
- Multiple representations (bars, steps, polygon)
- Support for cumulative histograms

Sources: [seaborn/distributions.py:376-739](), [seaborn/_statistics.py:200-399]()

### Kernel Density Estimation (kdeplot)

KDE plots show a smoothed, continuous estimate of the distribution. The `kdeplot` function uses the `KDE` estimator and `plot_univariate_density` method.

Key features:
- Adjustable bandwidth for smoothing control
- Configurable grid size and boundary handling
- Support for weighted observations
- Cumulative density option

Sources: [seaborn/distributions.py:897-1016](), [seaborn/_statistics.py:42-195]()

### Empirical CDF Plots (ecdfplot)

ECDF plots show the empirical cumulative distribution function. The `ecdfplot` function uses the `ECDF` estimator.

Key features:
- Shows the proportion of data points below each value
- Can display counts, proportions, or percentages
- Supports complementary CDF (1-CDF)
- Handles weighted observations

Sources: [seaborn/_statistics.py:402-453](), [doc/_docstrings/ecdfplot.ipynb]()

### Multiple Distribution Handling

The distribution plotting system can handle multiple distributions with various visualization options:

```mermaid
flowchart LR
    data["Data with Groups\n(e.g., by hue)"] --> resolve["_resolve_multiple()"]
    
    resolve --> layer["multiple='layer'\nOverlapping distributions"]
    resolve --> stack["multiple='stack'\nStacked distributions"]
    resolve --> fill["multiple='fill'\nNormalized stacked distributions"]
    resolve --> dodge["multiple='dodge'\nSide-by-side distributions"]
    
    layer & stack & fill & dodge --> plot["Final Visualization"]
```

Sources: [seaborn/distributions.py:227-292]()

## Statistical Transformations

### Statistics Calculation

The distribution system offers multiple statistics for representing distributions:

| Statistic | Description | Implementation |
|-----------|-------------|----------------|
| count | Raw count of observations | Direct counting in bins |
| frequency | Count divided by bin width | Normalizing by bin width |
| density | Area under the curve equals 1 | KDE or normalized histogram |
| probability/proportion | Values sum to 1 | Dividing by total observations |
| percent | Values sum to 100 | Multiplying probability by 100 |

Sources: [seaborn/_statistics.py:200-245](), [seaborn/_statistics.py:369-390]()

### Kernel Density Estimation Details

The KDE implementation:
1. Estimates appropriate bandwidth based on data
2. Applies bandwidth adjustment factor
3. Creates evaluation grid
4. Computes density at each point

```
def __call__(self, x1, x2=None, weights=None):
    """Fit and evaluate on univariate or bivariate data."""
    if x2 is None:
        return self._eval_univariate(x1, weights)
    else:
        return self._eval_bivariate(x1, x2, weights)
```

Sources: [seaborn/_statistics.py:147-195]()

## Integration with Other Systems

### Interface with Semantic Mapping

The distribution system integrates with Seaborn's semantic mapping:

```mermaid
flowchart TD
    data["Input Data"] --> plotter["_DistributionPlotter"]
    
    subgraph semantic["Semantic Mapping"]
        hue["Hue Mapping\n(Color)"]
        size["Size Mapping"]
        style["Style Mapping"]
    end
    
    semantic --> visual["Visual Attributes"]
    plotter --> visual
    visual --> plot["Final Plot"]
```

Sources: [seaborn/distributions.py:136-168](), [seaborn/distributions.py:553-564]()

### Integration with FacetGrid

The distribution plotting system integrates with FacetGrid for creating multi-plot arrays:

```mermaid
flowchart LR
    displot["displot()"] --> facetgrid["FacetGrid"]
    facetgrid --> map["FacetGrid.map()"]
    map --> distplot["Distribution Plot Function\n(histplot, kdeplot, ecdfplot)"]
    distplot --> plotter["_DistributionPlotter"]
```

The `displot()` function is a figure-level interface that creates a FacetGrid and maps the appropriate axes-level function to it.

Sources: [seaborn/distributions.py:24-26]()

## Implementation Details

### Multiple Distributions Resolution

The `_resolve_multiple` method handles different ways of displaying multiple distributions:

```python
def _resolve_multiple(self, curves, multiple):
    """Modify the density data structure to handle multiple densities."""
    # Default baselines have all densities starting at 0
    baselines = {k: np.zeros_like(v) for k, v in curves.items()}
    
    # Handle stacking and filling
    if multiple in ("stack", "fill"):
        # Dataframe with all curves
        curves = pd.DataFrame(curves).iloc[:, ::-1]
        
        # Group by facet variables
        column_groups = {}
        # ... [grouping logic] ...
        
        baselines = curves.copy()
        
        # For each group
        for col_idxs in column_groups.values():
            cols = curves.columns[col_idxs]
            
            # Take cumulative sum to stack
            curves[cols] = curves[cols].cumsum(axis="columns")
            
            # Normalize to fill
            if multiple == "fill":
                norm_constant = curves[cols].sum(axis="columns")
                curves[cols] = curves[cols].div(norm_constant, axis="index")
                
            # Define baselines
            baselines[cols] = curves[cols].shift(1, axis=1).fillna(0)
    
    # ... [handling dodge logic] ...
    
    return curves, baselines
```

This method transforms the curves data structure based on the `multiple` parameter to create stacked, filled, or dodged layouts.

Sources: [seaborn/distributions.py:227-292]()

### Histogram Computation and Plotting

The histogram plotting process involves:
1. Setting up the histogram estimator with parameters
2. Computing bin edges and counts for each subset of data
3. Applying normalization if specified
4. Transforming the data based on the `multiple` parameter
5. Drawing the visual representation (bars, steps, or polygon)

The system has extensive logic for handling edge cases, aesthetics, and visual details like appropriate line widths.

Sources: [seaborn/distributions.py:376-739](), [seaborn/_statistics.py:200-399]()

---

# Page: Matrix Visualization System

# Matrix Visualization System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [seaborn/matrix.py](seaborn/matrix.py)
- [seaborn/regression.py](seaborn/regression.py)
- [tests/test_matrix.py](tests/test_matrix.py)

</details>



## Purpose and Scope

The Matrix Visualization System provides functionality for visualizing rectangular data matrices as color-encoded heatmaps with optional hierarchical clustering. This system consists of two main axes-level functions (`heatmap`, `dendrogram`) and one figure-level function (`clustermap`) that combines heatmaps with hierarchical dendrograms and optional color annotations.

For relational or categorical plotting systems, see [2.2](#2.2) and [2.1](#2.1). For the Grid infrastructure that supports multi-panel layouts, see [3](#3).

Sources: [seaborn/matrix.py:1-28]()

## Overview

```mermaid
graph TB
    subgraph "Public Functions"
        heatmap["heatmap()"]
        clustermap["clustermap()"]
        dendrogram["dendrogram()"]
    end
    
    subgraph "Internal Classes"
        HeatMapper["_HeatMapper"]
        ClusterGrid["ClusterGrid"]
        DendrogramPlotter["_DendrogramPlotter"]
    end
    
    subgraph "Helper Functions"
        matrix_mask["_matrix_mask()"]
        convert_colors["_convert_colors()"]
        index_helpers["_index_to_label()<br/>_index_to_ticklabels()"]
    end
    
    subgraph "External Dependencies"
        scipy["scipy.cluster.hierarchy<br/>scipy.spatial.distance"]
        matplotlib["matplotlib.pyplot<br/>matplotlib.gridspec<br/>matplotlib.collections"]
        pandas["pandas.DataFrame"]
    end
    
    heatmap --> HeatMapper
    clustermap --> ClusterGrid
    dendrogram --> DendrogramPlotter
    
    ClusterGrid --> HeatMapper
    ClusterGrid --> DendrogramPlotter
    ClusterGrid --> Grid["Grid (axisgrid.py)"]
    
    HeatMapper --> matrix_mask
    HeatMapper --> index_helpers
    ClusterGrid --> matrix_mask
    ClusterGrid --> convert_colors
    
    ClusterGrid --> scipy
    DendrogramPlotter --> scipy
    HeatMapper --> matplotlib
    DendrogramPlotter --> matplotlib
    
    style heatmap fill:#e1f5ff
    style clustermap fill:#e1f5ff
    style dendrogram fill:#e1f5ff
```

**Diagram: Matrix Visualization System Architecture**

This diagram shows the relationships between public functions, internal classes, and dependencies. The system has three public entry points that delegate to specialized internal classes for rendering.

Sources: [seaborn/matrix.py:1-28](), [seaborn/matrix.py:97-353](), [seaborn/matrix.py:463-639](), [seaborn/matrix.py:696-1143]()

## Public Function Interface

The matrix module exports three public functions:

| Function | Type | Purpose | Returns |
|----------|------|---------|---------|
| `heatmap()` | Axes-level | Plot a color-encoded matrix | matplotlib Axes |
| `clustermap()` | Figure-level | Plot a hierarchically-clustered heatmap | ClusterGrid |
| `dendrogram()` | Axes-level | Plot a dendrogram tree | _DendrogramPlotter |

### heatmap Function

The `heatmap()` function [seaborn/matrix.py:355-460]() creates a color-encoded matrix visualization on a single matplotlib Axes. It accepts rectangular data (DataFrame or array-like) and renders it using `matplotlib.pyplot.pcolormesh`.

**Key Parameters:**
- `data`: 2D dataset (DataFrame or array)
- `vmin/vmax`: Colormap anchoring values
- `cmap`: Colormap (defaults to `cm.rocket` or `cm.icefire` if centered)
- `center`: Value for centering diverging colormaps
- `annot`: Whether to annotate cells with values
- `mask`: Boolean array to hide cells
- `linewidths/linecolor`: Cell border styling
- `cbar`: Whether to draw a colorbar
- `xticklabels/yticklabels`: Tick label configuration

Sources: [seaborn/matrix.py:355-460]()

### clustermap Function

The `clustermap()` function [seaborn/matrix.py:1146-1262]() creates a figure-level plot with a central heatmap flanked by hierarchical dendrograms. It computes or accepts precomputed linkage matrices and reorders rows/columns accordingly.

**Key Parameters:**
- `data`: 2D dataset (cannot contain NAs for clustering)
- `method`: Linkage method (e.g., 'average', 'single', 'complete')
- `metric`: Distance metric (e.g., 'euclidean', 'cosine')
- `row_cluster/col_cluster`: Whether to cluster rows/columns
- `row_linkage/col_linkage`: Precomputed linkage matrices
- `row_colors/col_colors`: Color annotations for rows/columns
- `z_score/standard_scale`: Data normalization options
- `dendrogram_ratio/colors_ratio`: Size proportions for marginal elements

Sources: [seaborn/matrix.py:1146-1262]()

### dendrogram Function

The `dendrogram()` function [seaborn/matrix.py:642-693]() draws a hierarchical clustering tree on an Axes. It is primarily used internally by `clustermap()` but can be called directly.

Sources: [seaborn/matrix.py:642-693]()

## Heatmap Implementation

```mermaid
graph TB
    subgraph "heatmap() Function Flow"
        input["Input Data<br/>(DataFrame or array)"]
        create_mapper["Create _HeatMapper<br/>instance"]
        init_mapper["Initialize plotter:<br/>- Normalize data<br/>- Process mask<br/>- Configure colormap<br/>- Setup annotations"]
        plot_call["Call plotter.plot()"]
        render["Render with pcolormesh:<br/>- Draw heatmap<br/>- Add colorbar<br/>- Set tick labels<br/>- Annotate cells"]
        output["Return Axes"]
    end
    
    input --> create_mapper
    create_mapper --> init_mapper
    init_mapper --> plot_call
    plot_call --> render
    render --> output
```

**Diagram: Heatmap Function Execution Flow**

Sources: [seaborn/matrix.py:355-460]()

### _HeatMapper Class

The `_HeatMapper` class [seaborn/matrix.py:97-353]() encapsulates all heatmap rendering logic. It is instantiated by `heatmap()` and handles data preparation, colormap configuration, and rendering.

**Initialization** [seaborn/matrix.py:100-191]():

1. **Data Normalization**: Converts input to DataFrame and ndarray
2. **Mask Processing**: Via `_matrix_mask()` to handle missing data and explicit masks
3. **Tick Label Configuration**: Determines which labels to show and at what intervals
4. **Colormap Configuration**: Via `_determine_cmap_params()` to set color limits and center diverging colormaps
5. **Annotation Setup**: Prepares annotation data if requested

**Key Methods:**

| Method | Purpose | Line Reference |
|--------|---------|----------------|
| `__init__()` | Initialize plotter with all parameters | [seaborn/matrix.py:100-191]() |
| `_determine_cmap_params()` | Configure colormap, vmin, vmax, centering | [seaborn/matrix.py:192-247]() |
| `_annotate_heatmap()` | Add text annotations to cells | [seaborn/matrix.py:249-263]() |
| `_skip_ticks()` | Compute tick positions for interval display | [seaborn/matrix.py:265-276]() |
| `_auto_ticks()` | Determine optimal tick density | [seaborn/matrix.py:278-292]() |
| `plot()` | Render the complete heatmap | [seaborn/matrix.py:294-353]() |

Sources: [seaborn/matrix.py:97-353]()

### Colormap Configuration

The colormap configuration [seaborn/matrix.py:192-247]() follows this logic:

```mermaid
flowchart TD
    start["Start colormap config"]
    robust{"robust=True?"}
    calc_vmin["vmin = percentile(2)"]
    calc_vmax["vmax = percentile(98)"]
    use_data_min["vmin = nanmin(data)"]
    use_data_max["vmax = nanmax(data)"]
    
    choose_cmap{"cmap provided?"}
    use_provided["Use provided cmap"]
    has_center{"center provided?"}
    use_icefire["Use cm.icefire"]
    use_rocket["Use cm.rocket"]
    
    recenter{"center provided?"}
    apply_center["Recenter colormap:<br/>- Calculate vrange<br/>- Create new ListedColormap<br/>- Preserve bad/under/over"]
    done["Done"]
    
    start --> robust
    robust -->|Yes| calc_vmin
    robust -->|No| use_data_min
    calc_vmin --> calc_vmax
    use_data_min --> use_data_max
    calc_vmax --> choose_cmap
    use_data_max --> choose_cmap
    
    choose_cmap -->|Yes| use_provided
    choose_cmap -->|No| has_center
    has_center -->|Yes| use_icefire
    has_center -->|No| use_rocket
    
    use_provided --> recenter
    use_icefire --> recenter
    use_rocket --> recenter
    
    recenter -->|Yes| apply_center
    recenter -->|No| done
    apply_center --> done
```

**Diagram: Colormap Configuration Logic**

When `center` is specified, the colormap is recentered [seaborn/matrix.py:224-247]() by:
1. Computing symmetric range around center
2. Normalizing vmin/vmax to this range
3. Sampling 256 colors from the normalized range
4. Creating a new `ListedColormap` with preserved bad/under/over colors

Sources: [seaborn/matrix.py:192-247]()

### Mask Handling

The `_matrix_mask()` helper function [seaborn/matrix.py:60-94]() ensures masks are compatible with data:

1. **No mask provided**: Creates zero mask (show all cells)
2. **DataFrame mask**: Validates matching indices and columns
3. **Array mask**: Validates matching shape, converts to DataFrame
4. **Missing data**: Automatically masks cells with NaN values

This works around matplotlib's `pcolormesh` not properly handling missing data.

Sources: [seaborn/matrix.py:60-94]()

## Hierarchical Clustering System

```mermaid
graph TB
    subgraph "ClusterGrid Architecture"
        init["ClusterGrid.__init__()"]
        format["format_data():<br/>- Apply pivot_kws<br/>- z_score normalization<br/>- standard_scale normalization"]
        preprocess["_preprocess_colors():<br/>- Reindex to match data<br/>- Convert colors to RGB<br/>- Extract labels"]
        layout["Setup GridSpec layout:<br/>- Dendrograms<br/>- Color annotations<br/>- Heatmap<br/>- Colorbar"]
        plot_method["plot() method"]
    end
    
    subgraph "Plotting Steps"
        plot_dendro["plot_dendrograms():<br/>- Create _DendrogramPlotter<br/>- Compute linkage<br/>- Get reordered indices"]
        plot_colors["plot_colors():<br/>- Convert to matrix<br/>- Draw color bars"]
        plot_matrix["plot_matrix():<br/>- Reorder data<br/>- Call heatmap()"]
    end
    
    init --> format
    format --> preprocess
    preprocess --> layout
    layout --> plot_method
    
    plot_method --> plot_dendro
    plot_dendro --> plot_colors
    plot_colors --> plot_matrix
```

**Diagram: ClusterGrid Initialization and Plotting Flow**

Sources: [seaborn/matrix.py:696-1143]()

### ClusterGrid Class

The `ClusterGrid` class [seaborn/matrix.py:696-1143]() extends the `Grid` base class [seaborn/axisgrid.py]() and manages the complex multi-axes layout for clustered heatmaps.

**Axes Layout:**

| Axes | Purpose | GridSpec Position |
|------|---------|-------------------|
| `ax_row_dendrogram` | Row clustering tree | `gs[-1, 0]` |
| `ax_col_dendrogram` | Column clustering tree | `gs[0, -1]` |
| `ax_row_colors` | Row color annotations | `gs[-1, 1]` (if present) |
| `ax_col_colors` | Column color annotations | `gs[1, -1]` (if present) |
| `ax_heatmap` | Central heatmap | `gs[-1, -1]` |
| `ax_cbar` | Colorbar | Positioned via `cbar_pos` parameter |

The GridSpec layout [seaborn/matrix.py:742-744]() uses width and height ratios computed by `dim_ratios()` [seaborn/matrix.py:900-916]() to allocate space proportionally to dendrograms, color annotations, and the heatmap.

Sources: [seaborn/matrix.py:696-770]()

### Data Normalization

Two normalization methods are available:

**Z-score normalization** [seaborn/matrix.py:836-864]():
```
z = (x - mean) / std
```
Applied across specified axis (0=rows, 1=columns).

**Standard scaling** [seaborn/matrix.py:866-898]():
```
scaled = (x - min) / (max - min)
```
Normalizes to [0, 1] range across specified axis.

These are mutually exclusive and applied during `format_data()` [seaborn/matrix.py:816-834]().

Sources: [seaborn/matrix.py:816-898]()

### _DendrogramPlotter Class

The `_DendrogramPlotter` class [seaborn/matrix.py:463-639]() handles hierarchical clustering tree computation and rendering.

**Initialization Flow:**

```mermaid
flowchart TD
    input["Input data & params"]
    transpose{"axis==1?"}
    do_transpose["Transpose data"]
    skip_transpose["Keep data as-is"]
    
    linkage_provided{"linkage provided?"}
    use_provided["Use provided linkage"]
    compute["Compute linkage"]
    
    try_fast{"fastcluster<br/>available?"}
    use_fast["Use fastcluster"]
    check_size{"data size<br/> >= 10000?"}
    warn["Warn about performance"]
    use_scipy["Use scipy.cluster.hierarchy"]
    
    calc_dendro["Calculate dendrogram:<br/>hierarchy.dendrogram()"]
    setup_ticks["Setup tick labels and positions"]
    done["Store reordered_ind"]
    
    input --> transpose
    transpose -->|Yes| do_transpose
    transpose -->|No| skip_transpose
    do_transpose --> linkage_provided
    skip_transpose --> linkage_provided
    
    linkage_provided -->|Yes| use_provided
    linkage_provided -->|No| compute
    compute --> try_fast
    
    try_fast -->|Yes| use_fast
    try_fast -->|No| check_size
    check_size -->|Yes| warn
    check_size -->|No| use_scipy
    warn --> use_scipy
    
    use_provided --> calc_dendro
    use_fast --> calc_dendro
    use_scipy --> calc_dendro
    
    calc_dendro --> setup_ticks
    setup_ticks --> done
```

**Diagram: Dendrogram Computation Flow**

Sources: [seaborn/matrix.py:463-583]()

**Linkage Computation:**

The class attempts to use `fastcluster` [seaborn/matrix.py:534-549]() for better performance, falling back to scipy [seaborn/matrix.py:529-532]():

- **fastcluster**: Vectorized implementation for specific metrics/methods
- **scipy**: Standard hierarchical clustering via `scipy.cluster.hierarchy.linkage`

The `calculated_linkage` property [seaborn/matrix.py:551-562]() implements this fallback logic with a performance warning for large matrices.

**Dendrogram Plotting** [seaborn/matrix.py:585-639]():

The `plot()` method renders the dendrogram using `matplotlib.collections.LineCollection` with coordinates from `scipy.cluster.hierarchy.dendrogram`. It handles rotation and axis positioning based on the `axis` and `rotate` parameters.

Sources: [seaborn/matrix.py:463-639]()

## Color Annotation System

```mermaid
graph TB
    subgraph "Color Preprocessing"
        input_colors["Input colors:<br/>- List of colors<br/>- pd.Series<br/>- pd.DataFrame<br/>- Nested lists"]
        check_indexed{"Indexed<br/>(Series/DataFrame)?"}
        reindex["Reindex to match data:<br/>- data.index for rows<br/>- data.columns for cols"]
        fill_na["Fill NaN with 'white'"]
        extract["Extract:<br/>- Color values<br/>- Labels from columns/name"]
        convert["_convert_colors():<br/>Convert to RGB tuples"]
    end
    
    subgraph "Color Matrix Conversion"
        color_list["Color list"]
        detect_nested{"Nested structure?"}
        single_vec["Single vector: m=1"]
        multi_vec["Multiple vectors: m=len()"]
        map_unique["Create unique color mapping"]
        build_matrix["Build integer matrix<br/>indexing into colormap"]
        reorder["Reorder by dendrogram indices"]
        transpose_check{"axis==0?"}
        do_transpose["Transpose matrix"]
        create_cmap["Create ListedColormap"]
        output["Matrix + Colormap"]
    end
    
    input_colors --> check_indexed
    check_indexed -->|Yes| reindex
    check_indexed -->|No| convert
    reindex --> fill_na
    fill_na --> extract
    extract --> convert
    
    convert --> color_list
    color_list --> detect_nested
    detect_nested -->|No| single_vec
    detect_nested -->|Yes| multi_vec
    single_vec --> map_unique
    multi_vec --> map_unique
    map_unique --> build_matrix
    build_matrix --> reorder
    reorder --> transpose_check
    transpose_check -->|Yes| do_transpose
    transpose_check -->|No| create_cmap
    do_transpose --> create_cmap
    create_cmap --> output
```

**Diagram: Color Annotation Processing Pipeline**

Sources: [seaborn/matrix.py:774-814](), [seaborn/matrix.py:918-968]()

### Color Preprocessing

The `_preprocess_colors()` method [seaborn/matrix.py:774-814]() handles color input validation and preparation:

1. **Indexed Colors**: If colors are Series/DataFrame, they are reindexed to match data indices/columns
2. **Missing Values**: NaN values are filled with 'white' (should be transparent per TODO comment)
3. **Label Extraction**: Column names (DataFrame) or series name extracted as labels
4. **RGB Conversion**: All colors converted to RGB tuples via `_convert_colors()`

This enables users to provide colors that automatically align with data even when clustering reorders rows/columns.

Sources: [seaborn/matrix.py:774-814]()

### Color Matrix Conversion

The static method `color_list_to_matrix_and_cmap()` [seaborn/matrix.py:918-968]() converts color lists to plottable format:

1. **Structure Detection**: Determines if colors are single vector or nested (multiple annotation tracks)
2. **Unique Mapping**: Creates integer mapping for unique colors
3. **Matrix Building**: Builds integer matrix where each value indexes into colormap
4. **Reordering**: Applies dendrogram reordering to match clustered data
5. **Transposition**: Transposes if needed based on axis parameter

The resulting matrix can be plotted with `heatmap()` using the generated colormap.

Sources: [seaborn/matrix.py:918-968]()

### Color Plotting

The `plot_colors()` method [seaborn/matrix.py:995-1058]() renders color annotations:

1. Calls `color_list_to_matrix_and_cmap()` for row and column colors
2. Renders using `heatmap()` with:
   - `cbar=False` (no colorbar for annotations)
   - Custom xticklabels/yticklabels for annotation labels
   - Same kwargs as main heatmap (except excluded colormap params)
3. Adjusts label rotation for readability

Sources: [seaborn/matrix.py:995-1058]()

## Integration with Grid System

The `ClusterGrid` class inherits from `Grid` [seaborn/axisgrid.py]() to gain access to the base Grid infrastructure:

| Inherited Feature | Usage in ClusterGrid |
|-------------------|---------------------|
| `_figure` attribute | Stores the matplotlib Figure |
| `savefig()` method | Saves figure with proper clipping |
| Grid base class structure | Provides consistent interface |

However, `ClusterGrid` does not use the standard Grid mapping methods (`map`, `map_dataframe`) since the layout is fixed rather than data-driven.

Sources: [seaborn/matrix.py:696-701](), [seaborn/axisgrid.py:17]()

## Helper Utilities

### Index Conversion Functions

**`_index_to_label()`** [seaborn/matrix.py:31-36]():
Converts pandas Index or MultiIndex to axis label string. For MultiIndex, joins level names with hyphens.

**`_index_to_ticklabels()`** [seaborn/matrix.py:39-44]():
Converts pandas Index or MultiIndex to ticklabel strings. For MultiIndex, joins each tuple with hyphens.

These helpers enable automatic labeling from DataFrame indices.

Sources: [seaborn/matrix.py:31-44]()

### Color Conversion

**`_convert_colors()`** [seaborn/matrix.py:47-57]():
Recursively converts color specifications to RGB tuples. Handles both flat lists and nested lists (for multiple annotation tracks).

Sources: [seaborn/matrix.py:47-57]()

## Dependencies and Requirements

```mermaid
graph LR
    matrix["seaborn.matrix"]
    
    subgraph "Required"
        mpl["matplotlib"]
        pd["pandas"]
        np["numpy"]
    end
    
    subgraph "Optional"
        scipy["scipy.cluster.hierarchy<br/>scipy.spatial.distance"]
        fastcluster["fastcluster"]
    end
    
    matrix --> mpl
    matrix --> pd
    matrix --> np
    matrix -.->|clustermap/dendrogram| scipy
    matrix -.->|performance| fastcluster
    
    scipy -.-> fastcluster
```

**Diagram: Dependency Structure**

**Required Dependencies:**
- matplotlib: Plotting and colormaps
- pandas: DataFrame handling
- numpy: Array operations

**Optional Dependencies:**
- scipy: Required for `clustermap()` and `dendrogram()` functions
- fastcluster: Optional performance optimization for clustering

The module checks for scipy availability [seaborn/matrix.py:10-14]() and raises `RuntimeError` if clustering functions are called without it.

Sources: [seaborn/matrix.py:1-26](), [seaborn/matrix.py:684-685](), [seaborn/matrix.py:702-703](), [seaborn/matrix.py:1249-1250]()

## Key Design Patterns

### Plotter Pattern

Both `_HeatMapper` and `_DendrogramPlotter` follow the plotter pattern:
1. **Initialization**: Accept all parameters, process data, compute defaults
2. **Stateful Storage**: Store processed data and configuration as attributes
3. **Rendering**: Separate `plot()` method that renders to provided Axes

This separation allows configuration to be validated and defaults computed independently from rendering.

### Composition over Inheritance

`ClusterGrid` composes multiple components rather than inheriting complex behavior:
- Uses `_DendrogramPlotter` instances for dendrograms
- Uses `_HeatMapper` (via `heatmap()`) for the central heatmap
- Uses `heatmap()` again for color annotations

This keeps responsibilities separated and code reusable.

### Progressive Reordering

Data reordering happens progressively through the pipeline:
1. Dendrograms computed, yielding reordered indices
2. Color annotations reordered to match
3. Data reordered to match [seaborn/matrix.py:1061-1062]()
4. Masks and tick labels reordered consistently

This ensures all elements stay synchronized after clustering.

Sources: [seaborn/matrix.py:1117-1142]()

---

# Page: Multi-plot Grid Systems

# Multi-plot Grid Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [seaborn/axisgrid.py](seaborn/axisgrid.py)

</details>



## Purpose and Scope

This page provides an overview of seaborn's multi-plot grid systems: `FacetGrid`, `PairGrid`, and `JointGrid`. These classes provide infrastructure for creating complex multi-axes figure layouts. They manage subplot creation, coordinate axes sharing, handle legend placement, and provide mapping interfaces that apply plotting functions across multiple axes systematically.

The grid systems serve as the foundation for seaborn's figure-level functions. Each grid type addresses a specific multi-panel visualization pattern:
- `FacetGrid` creates conditional subplots (used by `relplot`, `catplot`, `displot`, `lmplot`)
- `PairGrid` creates pairwise relationship matrices (used by `pairplot`)
- `JointGrid` creates bivariate plots with marginals (used by `jointplot`)

For detailed documentation:
- See page 3.1 for `FacetGrid` implementation details
- See page 3.2 for `PairGrid` and `JointGrid` implementation details
- See page 2 for plotting functions that use these grids
- See page 5 for the objects interface which uses a different multi-plot approach

## Grid Architecture Overview

All grid classes are defined in [seaborn/axisgrid.py](). The architecture uses a two-level class hierarchy with shared base functionality and specialized grid implementations.

### Class Hierarchy

```mermaid
classDiagram
    class _BaseGrid {
        <<abstract base>>
        -_figure
        +figure property
        +axes property
        +set(kwargs)
        +savefig(args, kwargs)
        +apply(func, args, kwargs)
        +pipe(func, args, kwargs)
    }
    
    class Grid {
        <<intermediate base>>
        -_legend
        -_legend_data dict
        -_legend_out bool
        -_tight_layout_rect
        -_extract_legend_handles
        +add_legend()
        +_update_legend_data(ax)
        +_get_palette()
        +tick_params()
    }
    
    class FacetGrid {
        -_axes ndarray
        -_axes_dict dict
        -_row_var, _col_var
        -_hue_var
        -_col_wrap
        +facet_data() generator
        +map(func, *args, **kwargs)
        +map_dataframe(func, *args, **kwargs)
        +facet_axis(row_i, col_j)
        +set_titles()
        +set_axis_labels()
    }
    
    class PairGrid {
        -axes ndarray
        -x_vars, y_vars lists
        -hue_vals Series
        -_corner bool
        -diag_axes list
        +map(func, **kwargs)
        +map_diag(func, **kwargs)
        +map_lower(func, **kwargs)
        +map_upper(func, **kwargs)
        +map_offdiag(func, **kwargs)
    }
    
    class JointGrid {
        +ax_joint Axes
        +ax_marg_x Axes
        +ax_marg_y Axes
        +x, y, hue Series
        -_hue_params dict
        +plot(joint_func, marginal_func)
        +plot_joint(func, **kwargs)
        +plot_marginals(func, **kwargs)
    }
    
    _BaseGrid <|-- Grid
    _BaseGrid <|-- JointGrid
    Grid <|-- FacetGrid
    Grid <|-- PairGrid
```

Sources: [seaborn/axisgrid.py:37-102](), [seaborn/axisgrid.py:103-307](), [seaborn/axisgrid.py:368-550](), [seaborn/axisgrid.py:1177-1364](), [seaborn/axisgrid.py:1679-1767]()

### Base Class Responsibilities

**`_BaseGrid` [seaborn/axisgrid.py:37-102]()**
- Manages the matplotlib `Figure` object (stored in `_figure`, accessed via `figure` property)
- Provides the deprecated `fig` property for backwards compatibility
- Implements `set(**kwargs)` to apply settings to all axes
- Implements `savefig()` with `bbox_inches="tight"` as default
- Implements `apply()` and `pipe()` for functional composition

**`Grid` [seaborn/axisgrid.py:103-307]()**
- Adds legend management via `add_legend()` and `_update_legend_data()`
- Handles external legend placement with figure resizing
- Implements `_get_palette()` for hue mapping
- Provides `tight_layout()` with support for legend exclusion
- Stores legend data in `_legend_data` dictionary

**Note**: `JointGrid` inherits directly from `_BaseGrid` because it doesn't need the multi-panel legend logic. `FacetGrid` and `PairGrid` inherit from `Grid` because they use the legend system.

Sources: [seaborn/axisgrid.py:37-102](), [seaborn/axisgrid.py:103-307]()

### Grid Layout Patterns

Each grid class creates a distinct matplotlib subplot structure:

| Grid Class | Layout Structure | Axes Management | Use Case |
|-----------|------------------|----------------|----------|
| `FacetGrid` | `nrow × ncol` grid with optional wrapping | `_axes` (ndarray), `_axes_dict` (mapping) | Conditional subplots by categorical variables |
| `PairGrid` | `len(y_vars) × len(x_vars)` square/rectangular matrix | `axes` (ndarray) | Pairwise relationships between variables |
| `JointGrid` | 3-axes layout using GridSpec | `ax_joint`, `ax_marg_x`, `ax_marg_y` | Bivariate distribution with marginals |

Sources: [seaborn/axisgrid.py:450-498](), [seaborn/axisgrid.py:1276-1300](), [seaborn/axisgrid.py:1696-1707]()

## FacetGrid Overview

`FacetGrid` [seaborn/axisgrid.py:368-1176]() creates a grid of subplots conditioned on categorical variable values (small multiples / trellis plots). It is the most commonly used grid system in seaborn, serving as the backend for `relplot()`, `catplot()`, `displot()`, and `lmplot()`.

### Initialization and Subplot Creation

```mermaid
flowchart TD
    init["FacetGrid.__init__()"] --> params["Parse Parameters"]
    params --> rowcol["Determine row_names, col_names from data"]
    params --> hue["Determine hue_names from data"]
    params --> wrap["Handle col_wrap logic"]
    
    wrap --> createGrid["Create matplotlib subplots"]
    createGrid --> standard["Standard: fig.subplots(nrow, ncol)"]
    createGrid --> wrapped["Wrapped: individual add_subplot() calls"]
    
    standard --> axesArray["axes ndarray (nrow × ncol)"]
    wrapped --> axesFlat["axes ndarray (flat)"]
    
    axesArray --> axesDict["Build _axes_dict mapping"]
    axesFlat --> axesDict
    
    axesDict --> styling["Apply initial styling"]
    styling --> titles["set_titles()"]
    styling --> despine["despine() if requested"]
    styling --> hideLabels["Hide inner axis labels"]
```

Sources: [seaborn/axisgrid.py:371-550]()

### Data Iteration Strategy

The `facet_data()` generator [seaborn/axisgrid.py:643-681]() produces `(indices, data_subset)` tuples by combining boolean masks:

```mermaid
flowchart LR
    data["self.data"] --> masks["Create boolean masks"]
    masks --> rowMasks["row_masks: data[_row_var] == row_name"]
    masks --> colMasks["col_masks: data[_col_var] == col_name"]
    masks --> hueMasks["hue_masks: data[_hue_var] == hue_name"]
    
    rowMasks --> combine["Combine with & operator"]
    colMasks --> combine
    hueMasks --> combine
    combine --> notNa["Apply _not_na mask"]
    
    notNa --> yield["Yield ((i, j, k), data_ijk)"]
```

Sources: [seaborn/axisgrid.py:643-681]()

### Mapping Interface

`FacetGrid` provides two mapping methods:

**`map(func, *args, **kwargs)` [seaborn/axisgrid.py:683-763]()**
- Iterates through `facet_data()` generator
- Extracts column data as positional arguments
- Calls `func(*plot_args, **kwargs)` on each axes
- Suitable for matplotlib functions and seaborn functions that accept vectors

**`map_dataframe(func, *args, **kwargs)` [seaborn/axisgrid.py:765-834]()**
- Iterates through `facet_data()` generator  
- Passes column names as positional arguments
- Includes subset DataFrame in `kwargs["data"]`
- Suitable for seaborn functions that accept a DataFrame

Sources: [seaborn/axisgrid.py:683-834]()

### Integration with Figure-Level Functions

Figure-level functions create a `FacetGrid` and immediately call `map_dataframe()`:

```mermaid
flowchart TD
    relplot["relplot(data, x, y, row, col, hue, kind)"] --> createFG["Create FacetGrid(data, row, col, hue)"]
    catplot["catplot(data, x, y, row, col, hue, kind)"] --> createFG
    displot["displot(data, x, row, col, hue, kind)"] --> createFG
    lmplot["lmplot(data, x, y, row, col, hue)"] --> createFG
    
    createFG --> mapDF["fg.map_dataframe(axes_func, x, y, ...)"]
    
    mapDF --> scatterplot["scatterplot() / lineplot()"]
    mapDF --> categorical["boxplot() / violinplot() / etc"]
    mapDF --> distributions["histplot() / kdeplot() / etc"]
    mapDF --> regplot["regplot()"]
    
    scatterplot --> return["Return FacetGrid instance"]
    categorical --> return
    distributions --> return
    regplot --> return
```

Sources: [seaborn/axisgrid.py:551-641]()

**Detailed implementation**: See page 3.1 for `FacetGrid` internals including faceting logic, title/label management, and axes selection.

## PairGrid Overview

`PairGrid` [seaborn/axisgrid.py:1177-1676]() creates a matrix of axes for visualizing pairwise relationships between variables. Each row and column represents a variable, and off-diagonal cells show bivariate relationships while diagonal cells show univariate distributions.

### Subplot Matrix Construction

```mermaid
flowchart TD
    init["PairGrid.__init__(data, vars, x_vars, y_vars)"] --> findVars["_find_numeric_cols()"]
    findVars --> setVars["Set x_vars and y_vars"]
    
    setVars --> createFig["Create Figure"]
    createFig --> subplots["fig.subplots(len(y_vars), len(x_vars))"]
    
    subplots --> corner{"corner=True?"}
    corner -->|Yes| hideUpper["Remove upper triangle axes"]
    corner -->|No| keepAll["Keep all axes"]
    
    hideUpper --> storeAxes["Store in self.axes"]
    keepAll --> storeAxes
    
    storeAxes --> labels["_add_axis_labels()"]
```

Sources: [seaborn/axisgrid.py:1191-1364]()

### Mapping Methods

`PairGrid` provides five mapping methods that target different subsets of the grid:

| Method | Target Axes | Index Calculation |
|--------|-------------|-------------------|
| `map(func, **kwargs)` | All axes | All `(i, j)` pairs |
| `map_diag(func, **kwargs)` | Diagonal only | Where `x_vars[j] == y_vars[i]` |
| `map_lower(func, **kwargs)` | Lower triangle | `np.tril_indices_from(axes, -1)` |
| `map_upper(func, **kwargs)` | Upper triangle | `np.triu_indices_from(axes, 1)` |
| `map_offdiag(func, **kwargs)` | Off-diagonal | All except diagonal |

Sources: [seaborn/axisgrid.py:1366-1435]()

### Diagonal Handling

Diagonal plots require special treatment because they show univariate distributions:

```mermaid
flowchart TD
    mapDiag["map_diag(func)"] --> checkDiagAxes{"diag_axes exists?"}
    
    checkDiagAxes -->|No| createTwin["Create twinx() axes for each diagonal"]
    createTwin --> setOff["Set twin axes off"]
    createTwin --> sharing{"diag_sharey?"}
    sharing -->|Yes| shareAxes["Share y-axis across diag_axes"]
    sharing -->|No| independent["Independent scales"]
    
    shareAxes --> storeDiag["Store in self.diag_axes"]
    independent --> storeDiag
    
    checkDiagAxes -->|Yes| useDiag["Use existing diag_axes"]
    storeDiag --> useDiag
    
    useDiag --> iterate["Iterate over diag_vars, diag_axes"]
    iterate --> plotUni["Plot univariate distribution"]
```

Sources: [seaborn/axisgrid.py:1437-1482]()

### pairplot() Function

The `pairplot()` function [seaborn/axisgrid.py:2010-2181]() provides a convenience interface:

```mermaid
flowchart LR
    pairplot["pairplot(data, hue, kind, diag_kind)"] --> createPG["Create PairGrid"]
    createPG --> mapDiag["map_diag(histplot or kdeplot)"]
    mapDiag --> mapOffdiag["map_offdiag(scatterplot/regplot/kdeplot/histplot)"]
    mapOffdiag --> legend{"hue is not None?"}
    legend -->|Yes| addLegend["add_legend()"]
    legend -->|No| return["Return PairGrid"]
    addLegend --> return
```

Sources: [seaborn/axisgrid.py:2010-2181]()

**Detailed implementation**: See page 3.2 for `PairGrid` internals including bivariate/univariate plotting logic and hue iteration strategies.

## JointGrid Overview

`JointGrid` [seaborn/axisgrid.py:1679-1964]() creates a three-panel layout: a central bivariate plot with marginal univariate plots along the top and right edges. Unlike `FacetGrid` and `PairGrid`, it inherits directly from `_BaseGrid` because it doesn't use the multi-panel legend system.

### GridSpec-Based Layout

```mermaid
flowchart TD
    init["JointGrid.__init__(data, x, y, hue)"] --> createFig["Create Figure"]
    createFig --> gridSpec["GridSpec(ratio+1, ratio+1)"]
    
    gridSpec --> joint["ax_joint = f.add_subplot(gs[1:, :-1])"]
    gridSpec --> margX["ax_marg_x = f.add_subplot(gs[0, :-1], sharex=ax_joint)"]
    gridSpec --> margY["ax_marg_y = f.add_subplot(gs[1:, -1], sharey=ax_joint)"]
    
    joint --> vectorPlotter["VectorPlotter(data, x, y, hue)"]
    vectorPlotter --> extractData["Extract x, y, hue Series"]
    
    extractData --> styling["Hide marginal tick labels"]
    styling --> despine["despine(fig)"]
    despine --> layout["tight_layout() + subplots_adjust()"]
```

Sources: [seaborn/axisgrid.py:1687-1767]()

### Plotting Interface

`JointGrid` provides three methods for adding plots:

**`plot(joint_func, marginal_func, **kwargs)` [seaborn/axisgrid.py:1776-1800]()**
- Calls both `plot_marginals()` and `plot_joint()` with shared kwargs

**`plot_joint(func, **kwargs)` [seaborn/axisgrid.py:1802-1836]()**
- Plots on `ax_joint` using `self.x` and `self.y` data
- Injects `self._hue_params` if function accepts hue

**`plot_marginals(func, **kwargs)` [seaborn/axisgrid.py:1838-1897]()**
- Plots on `ax_marg_x` using `self.x` (x-axis) or `self.y` (y-axis)
- Handles orientation keywords for matplotlib vs seaborn functions
- Sets `legend=False` by default

Sources: [seaborn/axisgrid.py:1776-1897]()

### jointplot() Function

The `jointplot()` function [seaborn/axisgrid.py:2184-2341]() handles multiple plot kinds:

```mermaid
flowchart TD
    jointplot["jointplot(data, x, y, hue, kind)"] --> createJG["Create JointGrid"]
    
    createJG --> kind{"kind parameter"}
    
    kind -->|scatter| scatter["plot_joint(scatterplot)"]
    kind -->|hist| hist["plot_joint(histplot) + special marginals"]
    kind -->|kde| kde["plot_joint(kdeplot) + plot_marginals(kdeplot)"]
    kind -->|hex| hex["plot_joint(plt.hexbin) + plot_marginals(histplot)"]
    kind -->|reg| reg["plot_marginals(histplot) + plot_joint(regplot)"]
    kind -->|resid| resid["plot_joint(residplot) + custom marginals"]
    
    scatter --> marginals["Determine marginal function (histplot or kdeplot)"]
    marginals --> return["Return JointGrid"]
    
    hist --> return
    kde --> return
    hex --> return
    reg --> return
    resid --> return
```

Sources: [seaborn/axisgrid.py:2184-2341]()

**Detailed implementation**: See page 3.2 for `JointGrid` internals including axes setup, function parameter injection, and marginal plot coordination.

## Common Functionality

### Legend System

The `Grid` class [seaborn/axisgrid.py:103-307]() provides legend infrastructure for `FacetGrid` and `PairGrid`:

**`add_legend()` [seaborn/axisgrid.py:126-228]()**
- Reads from `self._legend_data` dictionary (populated by `_update_legend_data()`)
- If `self._legend_out` is True:
  - Creates figure-level legend with `fig.legend()`
  - Resizes figure width to accommodate legend
  - Adjusts subplot positions to make room
- If `self._legend_out` is False:
  - Creates axis-level legend on first axes

**`_update_legend_data(ax)` [seaborn/axisgrid.py:230-248]()**
- Extracts handles and labels from axes
- If `self._extract_legend_handles` is True, reads from `ax.legend_` object
- Otherwise uses `ax.get_legend_handles_labels()`
- Clears the axis legend (`ax.legend_ = None`)

Sources: [seaborn/axisgrid.py:126-248]()

### Method Chaining

All grid classes support method chaining by returning `self`:

```mermaid
flowchart LR
    grid["Grid Instance"] --> set["set(xlabel='X')"]
    set --> despine["despine()"]
    despine --> tight["tight_layout()"]
    tight --> legend["add_legend()"]
    legend --> savefig["savefig('plot.png')"]
    
    savefig --> void["(void)"]
```

Methods that return `self`: `set()`, `map()`, `map_dataframe()`, `add_legend()`, `set_titles()`, `set_axis_labels()`, `refline()`, `tick_params()`, `despine()`, `tight_layout()`

Sources: [seaborn/axisgrid.py:40-45](), [seaborn/axisgrid.py:61-89]()

### Reference Lines

**`FacetGrid.refline()` [seaborn/axisgrid.py:1035-1067]()**
- Uses `map(plt.axvline)` or `map(plt.axhline)` internally
- Applies to all facets in the grid

**`JointGrid.refline()` [seaborn/axisgrid.py:1899-1941]()**
- Has `joint` and `marginal` boolean parameters to control which axes get the line
- Directly calls `axvline()`/`axhline()` on individual axes

Sources: [seaborn/axisgrid.py:1035-1067](), [seaborn/axisgrid.py:1899-1941]()

## Integration with Seaborn's Plotting Functions

The grid systems are integrated with seaborn's plotting functions in different ways:

```mermaid
flowchart TD
    subgraph "Plotting Functions"
        figLevel["Figure-level Functions<br>relplot(), catplot(), displot()"]
        axesLevel["Axes-level Functions<br>scatterplot(), boxplot(), histplot()"]
        convFuncs["Convenience Functions<br>pairplot(), jointplot()"]
    end
    
    subgraph "Grid Systems"
        facetGrid["FacetGrid"]
        pairGrid["PairGrid"]
        jointGrid["JointGrid"]
    end
    
    figLevel --> facetGrid
    facetGrid --> axesLevel
    
    convFuncs --> pairGrid & jointGrid
    pairGrid --> axesLevel
    jointGrid --> axesLevel
    
    subgraph "Output"
        figure["Matplotlib Figure"]
    end
    
    facetGrid & pairGrid & jointGrid --> figure
```

Sources: [seaborn/axisgrid.py:29](), [seaborn/axisgrid.py:2010-2181](), [seaborn/axisgrid.py:2184-2401]()

This integration allows users to create complex multi-plot figures with a consistent API, while taking advantage of seaborn's statistical visualization capabilities.

---

# Page: FacetGrid System

# FacetGrid System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [seaborn/axisgrid.py](seaborn/axisgrid.py)

</details>



## Purpose and Scope

The FacetGrid system is a core component of Seaborn that enables the creation of multi-plot grids for displaying conditional relationships in data. It allows users to create arrays of subplots where each subplot shows the same type of visualization for different subsets of a dataset, with each subset defined by combinations of categorical variables.

This document covers the architecture, implementation, and usage patterns of the FacetGrid system. For information about other multi-plot grid systems such as PairGrid and JointGrid, see [PairGrid and JointGrid](#3.2).

Sources: [seaborn/axisgrid.py:368-1175]()

## Architecture Overview

The FacetGrid system is implemented through a hierarchical class structure that provides progressively more specialized functionality.

```mermaid
classDiagram
    class _BaseGrid {
        +figure
        +axes
        +set()
        +savefig()
        +tight_layout()
    }
    
    class Grid {
        +add_legend()
        +tight_layout()
        +_update_legend_data()
        +_get_palette()
    }
    
    class FacetGrid {
        +map()
        +map_dataframe()
        +facet_data()
        +set_titles()
        +refline()
    }
    
    _BaseGrid <|-- Grid
    Grid <|-- FacetGrid
    
    note for _BaseGrid "Base class for all grid types with core figure/axes management"
    note for Grid "Extends base with legend handling and aesthetics"
    note for FacetGrid "Specialized grid for conditional relationships"
```

Sources: [seaborn/axisgrid.py:37-101](), [seaborn/axisgrid.py:103-286](), [seaborn/axisgrid.py:368-550]()

The FacetGrid inherits from Grid, which inherits from _BaseGrid, forming a hierarchy that progressively adds functionality:

1. **_BaseGrid**: Provides foundational methods for working with matplotlib figures and axes
2. **Grid**: Adds legend handling, palette management, and basic aesthetics
3. **FacetGrid**: Implements the specific functionality for creating conditional plot arrays

## Core Components and Data Structure

The FacetGrid organizes subplots in a grid where:
- Rows correspond to levels of a "row" variable
- Columns correspond to levels of a "col" variable
- Colors (within each subplot) can correspond to levels of a "hue" variable

```mermaid
graph TD
    subgraph "FacetGrid Structure"
        Data["Input DataFrame"] --> FG["FacetGrid"]
        FG --> Axes["2D Array of Axes"]
        
        subgraph "Facet Variables"
            RowVar["Row Variable"]
            ColVar["Column Variable"]
            HueVar["Hue Variable"]
        end
        
        RowVar --> FG
        ColVar --> FG
        HueVar --> FG
        
        subgraph "Internal Data Organization"
            RowNames["row_names: levels of row variable"]
            ColNames["col_names: levels of col variable"]
            HueNames["hue_names: levels of hue variable"]
            AxesDict["axes_dict: mapping of (row,col) tuples to axes"]
        end
        
        FG --> RowNames
        FG --> ColNames
        FG --> HueNames
        FG --> AxesDict
    end
```

Sources: [seaborn/axisgrid.py:371-550]()

The input data is split into subsets based on the categorical variables specified for rows, columns, and hue. Each combination of variable levels corresponds to a cell in the grid, which contains a matplotlib Axes object for plotting.

## Initialization and Setup

When initializing a FacetGrid, the following key steps occur:

1. Process input variables and determine unique values for row, column, and hue variables
2. Set up the figure and subplot grid with appropriate sharing of axes
3. Create a mapping from variable combinations to Axes objects
4. Configure aesthetics and titles

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant FG as "FacetGrid"
    participant MPL as "Matplotlib"
    
    User->>FG: __init__(data, row, col, hue, ...)
    FG->>FG: Process categorical variables
    FG->>FG: Determine grid dimensions
    FG->>MPL: Create figure
    FG->>MPL: Create subplots array
    FG->>FG: Build axes_dict mapping
    FG->>FG: Apply initial styling
    FG->>FG: Set titles
    FG->>FG: Configure axis sharing
    FG-->>User: Return initialized FacetGrid
```

Sources: [seaborn/axisgrid.py:371-550]()

Key initialization parameters:
- `data`: The DataFrame containing the variables to plot
- `row`, `col`: Variables for faceting across rows and columns
- `hue`: Variable for color encoding within each facet
- `col_wrap`: Option to wrap columns for a more compact layout
- `height`, `aspect`: Control the size of each facet
- `sharex`, `sharey`: Control axis sharing between facets

## Data Subsetting and Iteration

The FacetGrid provides a mechanism to iterate over data subsets corresponding to each facet. This is implemented through the `facet_data()` method, which yields tuples of (row_idx, col_idx, hue_idx) and the corresponding data subset.

```mermaid
flowchart TD
    A["facet_data() method"] --> B{"For each row level"}
    B --> C{"For each column level"}
    C --> D{"For each hue level"}
    D --> E["Create boolean mask for this combination"]
    E --> F["Subset the data using the mask"]
    F --> G["Yield (i, j, k), data_subset"]
    G --> D
    D --> |Next hue| C
    C --> |Next column| B
```

Sources: [seaborn/axisgrid.py:643-681]()

This approach allows plotting functions to efficiently work with only the relevant subset of data for each facet, without having to filter the data repeatedly.

## Mapping Functions to Facets

The FacetGrid provides two primary methods for applying visualization functions to each facet:

1. `map()`: For functions that accept arrays of data values
2. `map_dataframe()`: For functions that accept a DataFrame and variable names

These methods iterate through each facet, subset the data appropriately, and call the plotting function with the correct data and styling parameters.

```mermaid
flowchart LR
    subgraph "map() / map_dataframe()"
        A["Start mapping"] --> B["Get next facet + data from facet_data()"]
        B --> C{"Is data subset empty?"}
        C -->|Yes| B
        C -->|No| D["Get appropriate Axes"]
        D --> E["Set color based on hue level"]
        E --> F["Apply plotting function to data subset"]
        F --> G["Update legend data"]
        G --> H{"More facets?"}
        H -->|Yes| B
        H -->|No| I["Finalize grid (labels, layout)"]
    end
```

Sources: [seaborn/axisgrid.py:683-834]()

Key details:
- Both methods handle empty facets gracefully
- Color and other aesthetic parameters are managed automatically
- Legend data is collected during the mapping process
- After all facets are plotted, axis labels and layout are finalized

## Special Axis Access Methods

FacetGrid provides several properties to access specific axes for customization:

```mermaid
graph TD
    FG["FacetGrid"] --> All["axes: Complete 2D array of axes"]
    FG --> Dict["axes_dict: Dictionary mapping facet names to axes"]
    FG --> Inner["_inner_axes: Axes in the inner region"]
    FG --> Left["_left_axes: Axes in leftmost column"]
    FG --> NotLeft["_not_left_axes: Axes not in leftmost column"]
    FG --> Bottom["_bottom_axes: Axes in bottom row"]
    FG --> NotBottom["_not_bottom_axes: Axes not in bottom row"]
```

Sources: [seaborn/axisgrid.py:1070-1174]()

These specialized accessors make it easy to modify specific parts of the grid, such as adding labels only to the leftmost column or hiding tick labels on inner axes.

## Customization and Styling

The FacetGrid offers several methods for customizing the appearance of the plot:

1. `set_titles()`: Add titles to each facet based on the values of faceting variables
2. `set_axis_labels()`: Set the x and y axis labels
3. `despine()`: Remove spines from the axes for a cleaner appearance
4. `refline()`: Add reference lines to all facets
5. `set_xticklabels()` / `set_yticklabels()`: Modify tick labels

```mermaid
graph LR
    subgraph "Customization Flow"
        A["Create FacetGrid"] --> B["Map plotting function"]
        B --> C["Add customizations"]
        C -->|"set_titles()"| D["Facet titles"]
        C -->|"set_axis_labels()"| E["Axis labels"]
        C -->|"despine()"| F["Remove spines"]
        C -->|"refline()"| G["Reference lines"]
        C -->|"add_legend()"| H["Add legend"]
    end
```

Sources: [seaborn/axisgrid.py:877-1067]()

## Margin Titles

A unique feature of FacetGrid is the ability to add titles in the margins, outside the main grid. This is controlled by the `margin_titles` parameter and implemented in the `set_titles()` method.

```mermaid
flowchart TD
    A["set_titles() with margin_titles=True"] --> B{"Has row variables?"}
    B -->|Yes| C["Add row titles on right margin"]
    B -->|No| D["Skip row titles"]
    C --> E{"Has column variables?"}
    D --> E
    E -->|Yes| F["Add column titles on top row"]
    E -->|No| G["Skip column titles"]
```

Sources: [seaborn/axisgrid.py:944-1033]()

When using margin titles, row variable levels are displayed in the right margin of the grid, rotated 270 degrees, providing a cleaner layout for complex grids.

## Integration with Seaborn Functions

The FacetGrid is designed to work seamlessly with Seaborn's plotting functions, but it can also accommodate matplotlib functions and custom plotting functions. The system detects the type of function being used and adapts accordingly.

```mermaid
graph TD
    subgraph "Function Integration"
        A["map() or map_dataframe()"] --> B{"Check function origin"}
        B -->|"Seaborn function"| C["Pass 'ax' and named parameters"]
        B -->|"Matplotlib function"| D["Set current axes and pass arrays"]
        C --> E["Update legend data"]
        D --> E
    end
```

Sources: [seaborn/axisgrid.py:825-858]()

When using Seaborn functions, the FacetGrid passes data as named parameters (`x`, `y`, etc.) and provides the current axes object. For matplotlib functions, it sets the current axes and passes data arrays as positional arguments.

## Usage Patterns

There are two primary ways to use FacetGrid:

1. **Direct usage**:
   ```python
   g = FacetGrid(data, row='category', col='region')
   g.map(plt.scatter, 'x_var', 'y_var')
   g.add_legend()
   ```

2. **Through figure-level functions** (recommended for most cases):
   ```python
   sns.relplot(data=data, x='x_var', y='y_var', row='category', col='region')
   ```

The figure-level functions (`relplot`, `displot`, `catplot`, etc.) create a FacetGrid internally and configure it appropriately for the specific plot type.

Sources: [seaborn/axisgrid.py:551-582]()

## Conclusion

The FacetGrid system is a powerful tool for creating multi-plot visualizations that show conditional relationships. It's built on a hierarchical class structure that provides a flexible and intuitive interface for creating complex visualizations with minimal code.

The system handles the complexity of creating and managing multiple subplots, subsetting data appropriately, applying consistent styling, and providing convenient customization options. This architecture allows users to focus on the insights in their data rather than the mechanics of creating multi-faceted visualizations.

---

# Page: PairGrid and JointGrid

# PairGrid and JointGrid

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [seaborn/axisgrid.py](seaborn/axisgrid.py)

</details>



## Purpose and Scope

This document describes the **PairGrid** and **JointGrid** classes in seaborn's multi-plot grid system. These classes enable specialized multi-panel visualizations: PairGrid creates grids showing pairwise relationships between variables, while JointGrid displays bivariate distributions with marginal plots. Both classes inherit from the `_BaseGrid` class and provide mapping methods to apply plotting functions across their respective layouts.

For information about conditional faceting across rows and columns, see [FacetGrid System](#3.1). For the overall grid architecture and base functionality, see [Multi-plot Grid Systems](#3).

Sources: [seaborn/axisgrid.py:1177-1965]()

---

## Grid Class Comparison

The three grid classes serve distinct visualization purposes:

| Grid Class | Purpose | Layout Structure | Primary Use Case |
|------------|---------|------------------|------------------|
| `FacetGrid` | Conditional subsets | Row × Col × Hue facets | Show how relationships vary by category |
| `PairGrid` | Pairwise relationships | Variable × Variable matrix | Explore correlations in multivariate data |
| `JointGrid` | Bivariate + marginals | Central plot + 2 marginal plots | Examine joint and marginal distributions |

Sources: [seaborn/axisgrid.py:368-1965]()

---

## PairGrid Architecture

### Class Structure and Initialization

```mermaid
graph TB
    subgraph "PairGrid Initialization"
        Init["PairGrid.__init__<br/>[lines 1191-1365]"]
        Init --> FindNumeric["_find_numeric_cols()<br/>Identify plottable variables"]
        Init --> SetupVars["Set x_vars, y_vars<br/>Define grid dimensions"]
        Init --> CreateFig["plt.figure()<br/>plt.subplots()"]
        Init --> CornerMode["Corner mode check<br/>Remove upper triangle if needed"]
        Init --> HueSetup["Configure hue mapping<br/>palette, hue_order"]
    end
    
    subgraph "Key Attributes"
        Attrs["x_vars: list<br/>y_vars: list<br/>axes: ndarray<br/>square_grid: bool<br/>diag_axes: list<br/>_corner: bool"]
    end
    
    Init --> Attrs
    
    subgraph "Inherited from Grid"
        BaseAttrs["_figure<br/>_legend_data<br/>_hue_var<br/>palette"]
    end
    
    Attrs --> BaseAttrs
```

**PairGrid Initialization Process**

The `PairGrid` class creates a square or rectangular grid where each axis represents a variable. The initialization process:

1. **Variable Selection** [seaborn/axisgrid.py:1250-1260](): Identifies numeric columns if `vars` not specified, handles `x_vars` and `y_vars` for non-square grids
2. **Figure Creation** [seaborn/axisgrid.py:1277-1284](): Creates figure with dimensions `len(x_vars) * height * aspect` by `len(y_vars) * height`
3. **Subplot Array** [seaborn/axisgrid.py:1282-1284](): Uses `fig.subplots()` with `sharex="col"` and `sharey="row"`
4. **Corner Mode** [seaborn/axisgrid.py:1291-1296](): Optionally removes upper triangle axes using `np.triu_indices_from()`
5. **Hue Mapping** [seaborn/axisgrid.py:1312-1339](): Configures color palette and hue ordering for semantic mapping

Key attributes:
- `axes`: 2D numpy array of matplotlib Axes objects
- `x_vars`, `y_vars`: Lists of variable names defining grid structure
- `square_grid`: Boolean indicating if `x_vars == y_vars`
- `diag_axes`: Special axes for diagonal univariate plots (created lazily)
- `_corner`: Boolean for corner plot mode

Sources: [seaborn/axisgrid.py:1177-1365]()

---

### Mapping Methods

```mermaid
graph TB
    subgraph "PairGrid Mapping Interface"
        Map["map(func, **kwargs)<br/>[lines 1366-1381]"]
        MapLower["map_lower(func, **kwargs)<br/>[lines 1383-1396]"]
        MapUpper["map_upper(func, **kwargs)<br/>[lines 1398-1411]"]
        MapOffdiag["map_offdiag(func, **kwargs)<br/>[lines 1413-1435]"]
        MapDiag["map_diag(func, **kwargs)<br/>[lines 1437-1517]"]
    end
    
    subgraph "Index Selection"
        AllIndices["np.indices(axes.shape)<br/>All i,j combinations"]
        LowerIndices["np.tril_indices_from(axes, -1)<br/>Lower triangle only"]
        UpperIndices["np.triu_indices_from(axes, 1)<br/>Upper triangle only"]
        DiagIndices["Diagonal: i==j<br/>Creates diag_axes"]
    end
    
    Map --> AllIndices
    MapLower --> LowerIndices
    MapUpper --> UpperIndices
    MapOffdiag --> LowerIndices
    MapOffdiag --> UpperIndices
    MapDiag --> DiagIndices
    
    subgraph "Plotting Execution"
        AllIndices --> BivariatePlot["_map_bivariate()<br/>[lines 1558-1579]"]
        LowerIndices --> BivariatePlot
        UpperIndices --> BivariatePlot
        DiagIndices --> DiagPlot["_map_diag_iter_hue()<br/>or direct func call<br/>[lines 1519-1556]"]
    end
    
    BivariatePlot --> PlotBivariate["_plot_bivariate()<br/>or _plot_bivariate_iter_hue()<br/>[lines 1580-1662]"]
```

**Mapping Method Behavior**

Each mapping method determines which subplot indices to plot on:

| Method | Indices | Purpose |
|--------|---------|---------|
| `map()` | All `(i, j)` | Plot same function on entire grid |
| `map_lower()` | `i > j` | Plot on lower triangle only |
| `map_upper()` | `i < j` | Plot on upper triangle only |
| `map_offdiag()` | `i ≠ j` | Plot on off-diagonal (both triangles) |
| `map_diag()` | `i == j` | Plot univariate distributions on diagonal |

**Bivariate Plotting** [seaborn/axisgrid.py:1580-1662]():

The `_plot_bivariate()` method handles two modes:
- **Function accepts `hue`**: Passes data directly with hue parameter [lines 1580-1617]()
- **Function doesn't accept `hue`**: Iterates over hue levels via `_plot_bivariate_iter_hue()` [lines 1619-1662]()

**Diagonal Plotting** [seaborn/axisgrid.py:1437-1556]():

Diagonal plots require special handling:
1. Creates `diag_axes` using `ax.twinx()` on first call [lines 1449-1482]()
2. Turns off y-axis for corner plots [lines 1470-1475]()
3. Supports `diag_sharey` to share y-axes across diagonal plots [lines 1477-1479]()
4. Checks if function accepts `hue` via `signature(func).parameters` [line 1484]()

Sources: [seaborn/axisgrid.py:1366-1662]()

---

### Corner Mode and Grid Structure

```mermaid
graph LR
    subgraph "Square Grid (corner=False)"
        SQ1["var1"] --> SQ2["var2"]
        SQ1 --> SQ3["var3"]
        SQ2 --> SQ1
        SQ2 --> SQ3
        SQ3 --> SQ1
        SQ3 --> SQ2
    end
    
    subgraph "Corner Grid (corner=True)"
        C1["var1"]
        C2["var2"] --> C1
        C3["var3"] --> C1
        C3 --> C2
    end
    
    subgraph "Non-Square Grid"
        NS1["x_var1"] --> NS3["y_var1"]
        NS1 --> NS4["y_var2"]
        NS2["x_var2"] --> NS3
        NS2 --> NS4
    end
```

**Corner Mode Implementation** [seaborn/axisgrid.py:1291-1296]():

When `corner=True`:
1. Uses `np.triu_indices_from(axes, 1)` to get upper triangle indices
2. Calls `.remove()` on each upper triangle axis and sets to `None`
3. Mapping methods check `if ax is None` before plotting [line 1572]()

**Non-Square Grids**:

When `x_vars != y_vars`, creates rectangular grid where:
- Columns correspond to `x_vars`
- Rows correspond to `y_vars`
- `square_grid` attribute is `False` [line 1269]()
- `map_offdiag()` plots all cells where `x_var != y_var` [lines 1429-1434]()

Sources: [seaborn/axisgrid.py:1191-1435]()

---

### Hue Handling and Color Mapping

```mermaid
graph TB
    subgraph "Hue Configuration"
        HueVar["_hue_var attribute<br/>Variable name"]
        HueOrder["_hue_order<br/>Categorical order"]
        HueNames["hue_names<br/>Display names (may be str)"]
        HueVals["hue_vals<br/>pd.Series from data"]
        Palette["palette<br/>Color list"]
    end
    
    subgraph "Iteration Strategy"
        CheckSig["Check signature(func).parameters<br/>for 'hue' keyword"]
        
        HasHue["Function accepts hue"]
        NoHue["Function doesn't accept hue"]
        
        CheckSig --> HasHue
        CheckSig --> NoHue
        
        HasHue --> PassHue["Pass data with hue parameter<br/>Let function handle colors"]
        NoHue --> IterHue["Iterate over hue levels<br/>hue_grouped = data.groupby(hue_vals)"]
    end
    
    subgraph "Color Assignment"
        IterHue --> GetColor["color = palette[k]<br/>for k in hue_order"]
        GetColor --> PlotWithColor["func(x, y, color=color, label=label_k)"]
    end
    
    HueVar --> CheckSig
    Palette --> GetColor
```

**Hue Variable Processing** [seaborn/axisgrid.py:1312-1339]():

PairGrid handles hue in a special way due to its ability to work with both modern seaborn functions (which accept `hue`) and legacy functions (which don't):

1. **Initialization**:
   - Stores `_hue_var` as the variable name
   - Computes `hue_names` using `categorical_order()` [line 1327]()
   - Creates `hue_vals` as a Series of hue values indexed by data [line 1332]()
   - Handles `dropna` by filtering NA from hue_names [lines 1328-1330]()

2. **Modern Functions** (accept `hue`) [seaborn/axisgrid.py:1580-1617]():
   - Passes entire data subset with `hue` parameter
   - Sets `hue_order` and `palette` to ensure consistent mapping
   - Example: `func(x=x, y=y, hue=hue, palette=self._orig_palette)`

3. **Legacy Functions** (no `hue` parameter) [seaborn/axisgrid.py:1619-1662]():
   - Groups data by `hue_vals`: `hue_grouped = data.groupby(self.hue_vals)`
   - Iterates over `_hue_order` levels
   - Manually assigns colors: `color = self.palette[k]`
   - Adds labels for legend: `kws["label"] = label_k`

4. **Additional Hue Keywords** [seaborn/axisgrid.py:1335, 1650-1651]():
   - `hue_kws` dict maps keyword arguments to lists of values
   - Applied per hue level: `kws[kw] = val_list[k]`
   - Useful for varying markers, line styles, etc.

Sources: [seaborn/axisgrid.py:1312-1662]()

---

## JointGrid Architecture

### Layout Structure

```mermaid
graph TB
    subgraph "JointGrid Layout"
        Init["JointGrid.__init__<br/>[lines 1687-1768]"]
        
        subgraph "GridSpec Configuration [lines 1696-1697]"
            GS["plt.GridSpec(ratio+1, ratio+1)<br/>Default: 6x6 grid"]
        end
        
        subgraph "Subplot Creation [lines 1699-1701]"
            Joint["ax_joint = gs[1:, :-1]<br/>Main bivariate plot<br/>(bottom-left, 5x5)"]
            MargX["ax_marg_x = gs[0, :-1]<br/>Top marginal (1x5)"]
            MargY["ax_marg_y = gs[1:, -1]<br/>Right marginal (5x1)"]
        end
        
        Init --> GS
        GS --> Joint
        GS --> MargX
        GS --> MargY
        
        subgraph "Axis Sharing [lines 1700-1701]"
            Share["sharex: ax_marg_x ↔ ax_joint<br/>sharey: ax_marg_y ↔ ax_joint"]
        end
        
        Joint --> Share
        MargX --> Share
        MargY --> Share
    end
    
    subgraph "Data Processing [lines 1728-1743]"
        VP["VectorPlotter(data, x, y, hue)<br/>Variable assignment & validation"]
        PlotData["plot_data<br/>Filtered for non-NA columns"]
        VP --> PlotData
        PlotData --> XYZ["self.x, self.y, self.hue<br/>pd.Series with variable names"]
    end
    
    Init --> VP
```

**JointGrid GridSpec Layout**

The `JointGrid` uses matplotlib's `GridSpec` to create a specialized layout [seaborn/axisgrid.py:1696-1701]():

- **Grid dimensions**: `(ratio + 1) × (ratio + 1)`, default `6 × 6`
- **Joint axes**: Occupies `gs[1:, :-1]` → bottom-left section (5×5 cells)
- **X marginal**: Occupies `gs[0, :-1]` → top section (1×5 cells)
- **Y marginal**: Occupies `gs[1:, -1]` → right section (5×1 cells)
- **Empty corner**: `gs[0, -1]` → top-right corner (1×1 cell) unused

The `ratio` parameter controls the relative size: `ratio=5` means the joint axes are 5× larger than each marginal axis.

**Space Parameter** [seaborn/axisgrid.py:1767]():
- Controls padding between axes: `f.subplots_adjust(hspace=space, wspace=space)`
- Default `space=0.2` provides 20% spacing

Sources: [seaborn/axisgrid.py:1687-1768]()

---

### Data Handling and VectorPlotter Integration

```mermaid
graph TB
    subgraph "JointGrid Data Flow"
        Input["data=DataFrame<br/>x='col1', y='col2', hue='col3'"]
        
        VP["VectorPlotter(data, variables=dict(x=x, y=y, hue=hue))<br/>[line 1728]"]
        
        Input --> VP
        
        subgraph "VectorPlotter Processing"
            Parse["Parse variable assignments<br/>Handle string/vector inputs"]
            Validate["Validate data types<br/>Check for numeric/categorical"]
            Filter["plot_data.loc[:, notna().any()]<br/>Remove all-NA columns [line 1729]"]
        end
        
        VP --> Parse
        Parse --> Validate
        Validate --> Filter
        
        subgraph "Dropna Handling [lines 1732-1733]"
            CheckDropna["if dropna:<br/>plot_data = plot_data.dropna()"]
        end
        
        Filter --> CheckDropna
        
        subgraph "Series Extraction [lines 1735-1743]"
            GetVar["get_var() helper function<br/>Extracts & renames Series"]
            XSeries["self.x: pd.Series"]
            YSeries["self.y: pd.Series"]
            HueSeries["self.hue: pd.Series or None"]
        end
        
        CheckDropna --> GetVar
        GetVar --> XSeries
        GetVar --> YSeries
        GetVar --> HueSeries
        
        subgraph "Axis Labels [lines 1745-1748]"
            SetLabels["ax_joint.set_xlabel(var_name)<br/>ax_joint.set_ylabel(var_name)"]
        end
        
        XSeries --> SetLabels
        YSeries --> SetLabels
    end
```

**VectorPlotter Usage** [seaborn/axisgrid.py:1728-1743]():

Unlike `FacetGrid` and `PairGrid`, `JointGrid` uses `VectorPlotter` directly for data processing:

1. **Variable Assignment**: Creates `VectorPlotter` with `x`, `y`, `hue` variables
2. **Data Filtering**: Removes columns that are entirely NA
3. **Optional Dropna**: Drops rows with any NA values if `dropna=True`
4. **Series Extraction**: The `get_var()` helper function:
   - Extracts the variable from `plot_data`
   - Renames the Series to the original variable name from `p.variables`
   - Returns `None` if variable wasn't specified

**Key Difference from Other Grids**:
- `FacetGrid` and `PairGrid` store raw data in `self.data`
- `JointGrid` stores processed Series in `self.x`, `self.y`, `self.hue`
- This simplifies the plotting methods since data is already prepared

Sources: [seaborn/axisgrid.py:1728-1753]()

---

### Plot Methods

```mermaid
graph TB
    subgraph "JointGrid Plotting Interface"
        Plot["plot(joint_func, marginal_func, **kwargs)<br/>[lines 1776-1800]"]
        PlotJoint["plot_joint(func, **kwargs)<br/>[lines 1802-1836]"]
        PlotMarginals["plot_marginals(func, **kwargs)<br/>[lines 1838-1897]"]
    end
    
    Plot --> PlotMarginals
    Plot --> PlotJoint
    
    subgraph "plot_joint Logic"
        CheckModule1["Check func.__module__.startswith('seaborn')"]
        
        SeabornFunc1["Seaborn function<br/>kwargs['ax'] = ax_joint"]
        NonSeaborn1["Non-seaborn function<br/>plt.sca(ax_joint)"]
        
        CheckModule1 --> SeabornFunc1
        CheckModule1 --> NonSeaborn1
        
        InjectHue1["if self.hue is not None:<br/>kwargs['hue'] = self.hue<br/>_inject_kwargs(func, kwargs, _hue_params)"]
        
        SeabornFunc1 --> InjectHue1
        NonSeaborn1 --> InjectHue1
        
        CallFunc1["Seaborn: func(x=self.x, y=self.y, **kwargs)<br/>Other: func(self.x, self.y, **kwargs)"]
        
        InjectHue1 --> CallFunc1
    end
    
    subgraph "plot_marginals Logic"
        CheckModule2["Check func.__module__"]
        
        SeabornFunc2["Seaborn function<br/>(not distplot)"]
        NonSeaborn2["Non-seaborn or distplot"]
        
        CheckModule2 --> SeabornFunc2
        CheckModule2 --> NonSeaborn2
        
        OrientKws["Set orientation keywords:<br/>plt.hist: 'orientation'<br/>sns.distplot: 'vertical'"]
        
        NonSeaborn2 --> OrientKws
        
        PlotX["X marginal:<br/>func(x=self.x, ax=ax_marg_x)<br/>or func(self.x, vertical=False)"]
        PlotY["Y marginal:<br/>func(y=self.y, ax=ax_marg_y)<br/>or func(self.y, vertical=True)"]
        
        SeabornFunc2 --> PlotX
        OrientKws --> PlotX
        SeabornFunc2 --> PlotY
        OrientKws --> PlotY
        
        HideLabels["ax_marg_x.yaxis.label.set_visible(False)<br/>ax_marg_y.xaxis.label.set_visible(False)"]
        
        PlotX --> HideLabels
        PlotY --> HideLabels
    end
```

**plot_joint() Method** [seaborn/axisgrid.py:1802-1836]():

Draws bivariate plot on the central axes:

1. **Axis Targeting**: 
   - Seaborn functions: Set `kwargs["ax"] = self.ax_joint`
   - Other functions: Call `plt.sca(self.ax_joint)`

2. **Hue Injection** [lines 1827-1829]():
   - If `self.hue` is not None, adds to kwargs
   - Calls `_inject_kwargs()` to conditionally add `palette`, `hue_order`, `hue_norm`

3. **Function Call**:
   - Seaborn: `func(x=self.x, y=self.y, **kwargs)`
   - Other: `func(self.x, self.y, **kwargs)`

**plot_marginals() Method** [seaborn/axisgrid.py:1838-1897]():

Draws univariate plots on top and right marginal axes:

1. **Function Detection** [lines 1859-1863]():
   - Checks if function is from seaborn and not the deprecated `distplot`
   - Determines orientation keywords from function signature

2. **Orientation Handling** [lines 1873-1880]():
   - Functions with `orientation` parameter (e.g., `plt.hist`): Use `"vertical"` or `"horizontal"`
   - Functions with `vertical` parameter (e.g., deprecated `distplot`): Use boolean

3. **Dual Plotting** [lines 1882-1892]():
   - X marginal: Plots on `ax_marg_x` with appropriate orientation
   - Y marginal: Plots on `ax_marg_y` with opposite orientation
   - Hides axis labels on marginal plots [lines 1894-1895]()

4. **Legend Suppression** [lines 1870-1871]():
   - Sets `kwargs["legend"] = False` if function accepts it
   - Prevents duplicate legends on marginal plots

**_inject_kwargs() Helper** [seaborn/axisgrid.py:1769-1774]():

Conditionally adds hue parameters only if the function accepts them:
```python
func_params = signature(func).parameters
for key, val in params.items():
    if key in func_params:
        kws.setdefault(key, val)
```

Sources: [seaborn/axisgrid.py:1769-1897]()

---

## Figure-Level Functions

### pairplot Function

```mermaid
graph TB
    subgraph "pairplot() [lines 2010-2182]"
        Input["pairplot(data, hue, vars, kind, diag_kind, ...)"]
        
        subgraph "Grid Creation"
            CreateGrid["grid = PairGrid(data, vars, hue, ...)<br/>[lines 2119-2121]"]
        end
        
        Input --> CreateGrid
        
        subgraph "Diagonal Plotting [lines 2146-2153]"
            DiagCheck["if diag_kind == 'hist':<br/>grid.map_diag(histplot)<br/>elif diag_kind == 'kde':<br/>grid.map_diag(kdeplot)"]
        end
        
        CreateGrid --> DiagCheck
        
        subgraph "Off-Diagonal Plotting [lines 2156-2173]"
            PlotterChoice["plotter = grid.map_offdiag if diag_kind else grid.map"]
            
            KindScatter["if kind == 'scatter':<br/>plotter(scatterplot)"]
            KindReg["if kind == 'reg':<br/>plotter(regplot)"]
            KindKDE["if kind == 'kde':<br/>plotter(kdeplot)"]
            KindHist["if kind == 'hist':<br/>plotter(histplot)"]
            
            PlotterChoice --> KindScatter
            PlotterChoice --> KindReg
            PlotterChoice --> KindKDE
            PlotterChoice --> KindHist
        end
        
        DiagCheck --> PlotterChoice
        
        subgraph "Legend & Layout [lines 2176-2179]"
            AddLegend["if hue is not None:<br/>grid.add_legend()"]
            TightLayout["grid.tight_layout()"]
        end
        
        PlotterChoice --> AddLegend
        AddLegend --> TightLayout
        
        Output["Returns PairGrid instance"]
        TightLayout --> Output
    end
```

**pairplot Workflow** [seaborn/axisgrid.py:2010-2182]():

The `pairplot()` function provides a simplified interface to `PairGrid`:

1. **Parameter Processing**:
   - `kind`: `{'scatter', 'kde', 'hist', 'reg'}` for off-diagonal plots
   - `diag_kind`: `{'auto', 'hist', 'kde', None}` for diagonal plots
   - Auto resolution [lines 2111-2115](): If `diag_kind='auto'`, chooses `'kde'` when `kind='kde'`, otherwise `'hist'`

2. **Marker Handling** [lines 2125-2143]():
   - For `kind='reg'`: Assigns markers via `grid.hue_kws` (regplot doesn't support style)
   - For `kind='scatter'`: Uses `style` parameter with markers list

3. **Diagonal Plotting** [lines 2146-2153]():
   - Always sets `legend=False` to prevent duplicate legends
   - For KDE: Sets `fill=True` and `warn_singular=False`

4. **Off-Diagonal Choice** [lines 2156-2159]():
   - If `diag_kind is not None`: Uses `grid.map_offdiag()` to skip diagonal
   - Otherwise: Uses `grid.map()` to plot on entire grid

5. **Return Value**: Returns the configured `PairGrid` instance for further customization

Sources: [seaborn/axisgrid.py:2010-2182]()

---

### jointplot Function

```mermaid
graph TB
    subgraph "jointplot() [lines 2184-2342]"
        Input["jointplot(data, x, y, hue, kind, height, ratio, ...)"]
        
        subgraph "Validation [lines 2221-2228]"
            CheckKind["Validate kind in:<br/>scatter, hist, hex, kde, reg, resid"]
            CheckHue["if hue and kind in [hex, reg, resid]:<br/>raise ValueError"]
        end
        
        Input --> CheckKind
        CheckKind --> CheckHue
        
        subgraph "Grid Creation [lines 2243-2248]"
            CreateJG["grid = JointGrid(data, x, y, hue,<br/>height, ratio, space, ...)"]
        end
        
        CheckHue --> CreateJG
        
        subgraph "Kind-Specific Plotting"
            Scatter["kind='scatter'<br/>plot_joint(scatterplot)<br/>plot_marginals(histplot or kdeplot)"]
            
            Hist["kind='hist'<br/>plot_joint(histplot)<br/>plot_marginals(histplot) separate x/y"]
            
            KDE["kind='kde'<br/>plot_joint(kdeplot)<br/>plot_marginals(kdeplot)"]
            
            Hex["kind='hex'<br/>plot_joint(plt.hexbin)<br/>plot_marginals(histplot)"]
            
            Reg["kind='reg'<br/>plot_marginals(histplot)<br/>plot_joint(regplot)"]
            
            Resid["kind='resid'<br/>plot_joint(residplot)<br/>Extract residuals for marginals"]
        end
        
        CreateJG --> Scatter
        CreateJG --> Hist
        CreateJG --> KDE
        CreateJG --> Hex
        CreateJG --> Reg
        CreateJG --> Resid
        
        Output["Returns JointGrid instance"]
        
        Scatter --> Output
        Hist --> Output
        KDE --> Output
        Hex --> Output
        Reg --> Output
        Resid --> Output
    end
```

**jointplot Workflow** [seaborn/axisgrid.py:2184-2342]():

The `jointplot()` function is a figure-level wrapper around `JointGrid` that handles six plot kinds:

1. **Scatter** [lines 2254-2267]():
   - Joint: `scatterplot()`
   - Marginals: `histplot()` if no hue, `kdeplot()` if hue present

2. **Hist** [lines 2269-2291]():
   - Special handling for paired parameters (`bins`, `binwidth`, `binrange`)
   - Splits tuple parameters to x and y components
   - Calls `histplot()` separately for each marginal to apply correct parameters

3. **KDE** [lines 2293-2303]():
   - Joint and marginals both use `kdeplot()`
   - Copies `fill` parameter from joint to marginals if specified

4. **Hex** [lines 2305-2317]():
   - Uses matplotlib's `plt.hexbin()` for joint plot
   - Computes gridsize using Freedman-Diaconis rule
   - Creates custom colormap from base color

5. **Reg** [lines 2319-2326]():
   - Joint: `regplot()` for regression with confidence interval
   - Marginals: `histplot()` with KDE overlay

6. **Resid** [lines 2328-2336]():
   - Joint: `residplot()` for regression residuals
   - Marginals: Extracts x and y from plotted collection for marginal distributions

**Color Handling** [lines 2230-2236]():
- Creates custom colormap for hexbin plots
- Uses `set_hls_values()` to generate gradient from base color
- `blend_palette()` converts to matplotlib colormap

Sources: [seaborn/axisgrid.py:2184-2342]()

---

## Integration with Base Classes

### Grid Inheritance Hierarchy

```mermaid
graph TB
    subgraph "Class Hierarchy"
        BaseGrid["_BaseGrid<br/>[lines 37-101]<br/>set(), savefig(), apply(), pipe()"]
        
        Grid["Grid<br/>[lines 103-307]<br/>add_legend(), tight_layout()"]
        
        FacetGrid["FacetGrid<br/>[lines 368-1175]<br/>Conditional faceting"]
        
        PairGrid["PairGrid<br/>[lines 1177-1677]<br/>Pairwise relationships"]
        
        JointGrid["JointGrid<br/>[lines 1679-1965]<br/>Bivariate + marginals"]
        
        BaseGrid --> Grid
        BaseGrid --> JointGrid
        Grid --> FacetGrid
        Grid --> PairGrid
    end
    
    subgraph "Shared _BaseGrid Methods"
        Set["set(**kwargs)<br/>Apply to all axes"]
        Fig["fig/figure properties<br/>Access underlying Figure"]
        Apply["apply(func)<br/>Pass grid to function"]
        Pipe["pipe(func)<br/>Return function result"]
        Save["savefig()<br/>Save with tight bbox"]
    end
    
    BaseGrid --> Set
    BaseGrid --> Fig
    BaseGrid --> Apply
    BaseGrid --> Pipe
    BaseGrid --> Save
    
    subgraph "Grid-Specific Methods"
        AddLegend["add_legend()<br/>External or internal legend"]
        TightLayout["tight_layout()<br/>Adjust layout excluding legend"]
        Palette["_get_palette()<br/>Color palette management"]
        TickParams["tick_params()<br/>Axis tick configuration"]
    end
    
    Grid --> AddLegend
    Grid --> TightLayout
    Grid --> Palette
    Grid --> TickParams
```

**Inheritance Structure**:

- **_BaseGrid** [seaborn/axisgrid.py:37-101](): Provides minimal shared functionality for all grids
  - `set()`: Apply keyword arguments to all axes [lines 40-45]()
  - `figure`/`fig`: Properties to access matplotlib Figure [lines 47-59]()
  - `apply()`: Pass grid to user function, return self [lines 61-74]()
  - `pipe()`: Pass grid to user function, return function result [lines 76-88]()
  - `savefig()`: Wrapper with `bbox_inches="tight"` default [lines 90-100]()

- **Grid** [seaborn/axisgrid.py:103-307](): Adds legend and layout management
  - `add_legend()`: Draw legend with optional external placement [lines 126-228]()
  - `tight_layout()`: Call with respect for legend space [lines 117-124]()
  - `_get_palette()`: Resolve color palette from hue variable [lines 249-277]()
  - `tick_params()`: Modify ticks on all axes [lines 287-306]()

**Key Differences**:

| Feature | FacetGrid + PairGrid | JointGrid |
|---------|---------------------|-----------|
| Base class | `Grid` | `_BaseGrid` |
| Legend support | Yes (external/internal) | No |
| `_legend_data` | Yes | No |
| `_get_palette()` | Yes | No |
| `add_legend()` | Yes | No |

JointGrid inherits only from `_BaseGrid` because:
- It has fixed 3-axes layout (not a variable grid)
- Legend is handled by individual plotting functions
- Color mapping delegated to `VectorPlotter` and plotting functions

Sources: [seaborn/axisgrid.py:37-307, 1177-1965]()

---

## Common Patterns and Utilities

### Marginal Tick Visibility

Both `PairGrid` and `JointGrid` hide certain tick labels to reduce visual clutter:

**PairGrid** [seaborn/axisgrid.py:1343-1357]():
```python
for ax in axes[:-1, :].flat:  # All except bottom row
    for label in ax.get_xticklabels():
        label.set_visible(False)
    ax.xaxis.offsetText.set_visible(False)
    ax.xaxis.label.set_visible(False)

for ax in axes[:, 1:].flat:  # All except left column
    for label in ax.get_yticklabels():
        label.set_visible(False)
    ax.yaxis.offsetText.set_visible(False)
    ax.yaxis.label.set_visible(False)
```

**JointGrid** [seaborn/axisgrid.py:1709-1725]():
```python
# Hide measure axis ticks on marginal plots
plt.setp(ax_marg_x.get_xticklabels(), visible=False)
plt.setp(ax_marg_y.get_yticklabels(), visible=False)

# Optionally hide density axis ticks
if not marginal_ticks:
    plt.setp(ax_marg_x.yaxis.get_majorticklines(), visible=False)
    plt.setp(ax_marg_x.get_yticklabels(), visible=False)
    ax_marg_x.yaxis.grid(False)
```

Sources: [seaborn/axisgrid.py:1343-1357, 1709-1725]()

---

### Reference Line Methods

```mermaid
graph TB
    subgraph "refline() Methods"
        PGRefline["PairGrid.refline(x, y, ...)<br/>[lines 1035-1067]"]
        JGRefline["JointGrid.refline(x, y, joint, marginal, ...)<br/>[lines 1899-1941]"]
    end
    
    subgraph "PairGrid Behavior"
        PGMap["Uses self.map() to apply<br/>plt.axvline or plt.axhline<br/>to all facets"]
    end
    
    subgraph "JointGrid Behavior"
        JGJoint["if joint:<br/>ax_joint.axvline/axhline"]
        JGMarg["if marginal:<br/>ax_marg_x.axvline<br/>ax_marg_y.axhline"]
    end
    
    PGRefline --> PGMap
    JGRefline --> JGJoint
    JGRefline --> JGMarg
```

**PairGrid.refline()** [seaborn/axisgrid.py:1035-1067]():
- Simple wrapper around `self.map(plt.axvline)` or `self.map(plt.axhline)`
- Adds reference lines to all grid panels
- Default style: gray dashed lines (`color='.5', linestyle='--'`)

**JointGrid.refline()** [seaborn/axisgrid.py:1899-1941]():
- More flexible: Can target `joint` and/or `marginal` axes
- Adds lines to specific axes based on boolean parameters
- Same default styling as PairGrid

Sources: [seaborn/axisgrid.py:1035-1067, 1899-1941]()

---

## Key Attributes Reference

### PairGrid Attributes

| Attribute | Type | Description | Set In |
|-----------|------|-------------|--------|
| `x_vars` | `list[str]` | Variable names for grid columns | `__init__` [line 1267]() |
| `y_vars` | `list[str]` | Variable names for grid rows | `__init__` [line 1268]() |
| `square_grid` | `bool` | True if x_vars == y_vars | `__init__` [line 1269]() |
| `axes` | `ndarray` | 2D array of Axes objects | `__init__` [line 1299]() |
| `data` | `DataFrame` | Original data | `__init__` [line 1300]() |
| `hue_names` | `list` | Hue level names (display) | `__init__` [line 1331]() |
| `hue_vals` | `Series` | Hue values indexed by data | `__init__` [line 1332]() |
| `_hue_var` | `str` | Hue variable name | `__init__` [line 1313]() |
| `_hue_order` | `list` | Hue level ordering | `__init__` [line 1338]() |
| `_corner` | `bool` | Corner plot mode | `__init__` [line 1291]() |
| `diag_axes` | `list` | Diagonal twinx axes | `map_diag()` [line 1482]() |
| `diag_vars` | `list` | Variables on diagonal | `map_diag()` [line 1481]() |
| `diag_sharey` | `bool` | Share y-axis on diagonals | `__init__` [line 1303]() |

### JointGrid Attributes

| Attribute | Type | Description | Set In |
|-----------|------|-------------|--------|
| `ax_joint` | `Axes` | Central bivariate axes | `__init__` [line 1699]() |
| `ax_marg_x` | `Axes` | Top marginal axes | `__init__` [line 1700]() |
| `ax_marg_y` | `Axes` | Right marginal axes | `__init__` [line 1701]() |
| `x` | `Series` | X variable data | `__init__` [line 1741]() |
| `y` | `Series` | Y variable data | `__init__` [line 1742]() |
| `hue` | `Series` | Hue variable data | `__init__` [line 1743]() |
| `_hue_params` | `dict` | Hue mapping parameters | `__init__` [line 1756]() |
| `_figure` | `Figure` | Underlying matplotlib Figure | `__init__` [line 1703]() |

Sources: [seaborn/axisgrid.py:1177-1965]()

---

# Page: Styling and Theming System

# Styling and Theming System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [seaborn/palettes.py](seaborn/palettes.py)
- [seaborn/rcmod.py](seaborn/rcmod.py)

</details>



## Purpose and Scope

This document explains Seaborn's styling and theming system, which controls the visual appearance of plots. This includes the plot styles (like background colors and grid lines), scaling parameters (like font sizes and line widths), and color palettes. The system builds on matplotlib's rcParams interface but provides a more streamlined API for common visualization styling tasks.

For information about the high-level plotting functions that use these styles, see [Core Plotting Systems](#2). For details on the newer object-oriented API's approach to styling, see [Object-Oriented API](#5).

## System Overview

Seaborn's styling system is designed to make it easy to create visually appealing statistical graphics with minimal effort, while still allowing for customization. The system is composed of three main components:

1. **Styles** - Control the general appearance of plots (background colors, grid lines, spine visibility)
2. **Contexts** - Control the scaling of plot elements (font sizes, line widths)
3. **Palettes** - Control the colors used for plot elements

These components can be set individually or together through a unified interface.

```mermaid
graph TD
    subgraph "User Interface"
        set_theme["set_theme()"]
        set_style["set_style()"]
        set_context["set_context()"]
        set_palette["set_palette()"]
    end
    
    subgraph "Implementation"
        axes_style["axes_style()"]
        plotting_context["plotting_context()"]
        color_palette["color_palette()"]
    end
    
    subgraph "Matplotlib"
        rcParams["matplotlib.rcParams"]
        prop_cycle["prop_cycle"]
    end
    
    set_theme --> set_style
    set_theme --> set_context
    set_theme --> set_palette
    
    set_style --> axes_style --> rcParams
    set_context --> plotting_context --> rcParams
    set_palette --> color_palette --> prop_cycle
```

Sources: [seaborn/rcmod.py:82-123](), [seaborn/rcmod.py:303-332](), [seaborn/rcmod.py:435-469](), [seaborn/rcmod.py:501-533]()

## Core Styling Functions

The main entry point for setting styles is `set_theme()`, which allows users to control all aspects of plot styling in a single function call. For backward compatibility, `set()` is provided as an alias.

### set_theme / set

This function configures the complete visual theme for all matplotlib and seaborn plots:

```python
set_theme(context="notebook", style="darkgrid", palette="deep",
         font="sans-serif", font_scale=1, color_codes=True, rc=None)
```

The function combines three independent styling systems:

1. `set_context()` - Controls scaling parameters
2. `set_style()` - Controls axes style parameters
3. `set_palette()` - Controls the color palette

Any additional custom parameters can be passed through the `rc` dictionary.

Sources: [seaborn/rcmod.py:82-123](), [seaborn/rcmod.py:126-132]()

## Style System

The style system controls the general appearance of plots, such as the background color, grid lines, and spine visibility.

```mermaid
graph TD
    subgraph "Style Functions"
        set_style["set_style()"]
        axes_style["axes_style()"]
    end
    
    subgraph "Style Parameters"
        bg["Background Colors"]
        grid["Grid Properties"]
        spines["Axis Spines"]
        ticks["Tick Properties"]
        text["Text Properties"]
    end
    
    subgraph "Preset Styles"
        darkgrid["darkgrid"]
        whitegrid["whitegrid"]
        dark["dark"]
        white["white"]
        ticks["ticks"]
    end
    
    set_style --> axes_style
    axes_style --> rcParams["matplotlib.rcParams"]
    
    darkgrid --> axes_style
    whitegrid --> axes_style
    dark --> axes_style
    white --> axes_style
    ticks --> axes_style
    
    axes_style --> bg
    axes_style --> grid
    axes_style --> spines
    axes_style --> ticks
    axes_style --> text
```

### Available Styles

Seaborn provides five preset styles:

| Style | Description |
|-------|-------------|
| `darkgrid` | Dark background with grid lines |
| `whitegrid` | White background with grid lines |
| `dark` | Dark background without grid lines |
| `white` | White background without grid lines |
| `ticks` | White background with axis ticks |

### Style Parameters

The style system controls the following key parameters:

- Background colors (`axes.facecolor`, `figure.facecolor`)
- Grid properties (`axes.grid`, `grid.color`, `grid.linestyle`)
- Spine visibility (`axes.spines.*`)
- Tick properties (`xtick.direction`, `ytick.direction`, etc.)
- Text colors (`text.color`, `axes.labelcolor`)

Sources: [seaborn/rcmod.py:13-51](), [seaborn/rcmod.py:146-300](), [seaborn/rcmod.py:303-332]()

## Context System

The context system controls the scaling of plot elements, making it easy to prepare graphics for different output targets like papers, presentations, or posters.

```mermaid
graph TD
    subgraph "Context Functions"
        set_context["set_context()"]
        plotting_context["plotting_context()"]
    end
    
    subgraph "Context Parameters"
        font_sizes["Font Sizes"]
        line_widths["Line Widths"]
        marker_sizes["Marker Sizes"]
        tick_sizes["Tick Sizes"]
    end
    
    subgraph "Preset Contexts"
        paper["paper (scale=0.8)"]
        notebook["notebook (scale=1.0)"]
        talk["talk (scale=1.5)"]
        poster["poster (scale=2.0)"]
    end
    
    set_context --> plotting_context
    plotting_context --> rcParams["matplotlib.rcParams"]
    
    paper --> plotting_context
    notebook --> plotting_context
    talk --> plotting_context
    poster --> plotting_context
    
    plotting_context --> font_sizes
    plotting_context --> line_widths
    plotting_context --> marker_sizes
    plotting_context --> tick_sizes
    
    font_scale["font_scale parameter"] --> font_sizes
```

### Available Contexts

Seaborn provides four preset contexts, each scaling the base parameters by a different factor:

| Context | Scale Factor | Description |
|---------|--------------|-------------|
| `paper` | 0.8 | Smaller elements suitable for printed papers |
| `notebook` | 1.0 | Default size for inline notebook display |
| `talk` | 1.5 | Larger elements suitable for presentations |
| `poster` | 2.0 | Very large elements suitable for posters |

The `font_scale` parameter allows additional independent scaling of font elements.

### Context Parameters

The context system controls the following key parameters:

- Font sizes (`font.size`, `axes.labelsize`, `axes.titlesize`, etc.)
- Line widths (`axes.linewidth`, `grid.linewidth`, `lines.linewidth`, etc.)
- Marker sizes (`lines.markersize`)
- Tick parameters (`xtick.major.width`, `ytick.major.size`, etc.)

Sources: [seaborn/rcmod.py:53-79](), [seaborn/rcmod.py:335-431](), [seaborn/rcmod.py:435-469]()

## Color Palette System

The color palette system provides a variety of color schemes for plots, ranging from carefully designed categorical palettes to sequential and diverging colormaps.

```mermaid
graph TD
    subgraph "Palette Functions"
        set_palette["set_palette()"]
        color_palette["color_palette()"]
    end
    
    subgraph "Palette Types"
        categorical["Categorical Palettes"]
        sequential["Sequential Palettes"]
        diverging["Diverging Palettes"]
        matplotlib["Matplotlib Colormaps"]
    end
    
    subgraph "Palette Creation Functions"
        hls_palette["hls_palette()"]
        husl_palette["husl_palette()"]
        cubehelix_palette["cubehelix_palette()"]
        light_palette["light_palette()"]
        dark_palette["dark_palette()"]
        diverging_palette["diverging_palette()"]
        blend_palette["blend_palette()"]
    end
    
    set_palette --> color_palette
    color_palette --> prop_cycle["matplotlib.rcParams['axes.prop_cycle']"]
    
    color_palette --> categorical
    color_palette --> sequential
    color_palette --> diverging
    color_palette --> matplotlib
    
    categorical --> SEABORN_PALETTES["SEABORN_PALETTES dictionary"]
    
    hls_palette --> color_palette
    husl_palette --> color_palette
    cubehelix_palette --> color_palette
    light_palette --> color_palette
    dark_palette --> color_palette
    diverging_palette --> color_palette
    blend_palette --> color_palette
```

### Seaborn Palettes

Seaborn provides several built-in categorical palettes, each available in full and 6-color variants:

| Palette | Description |
|---------|-------------|
| `deep` | Default palette with rich colors |
| `muted` | Pastel colors with good contrast |
| `bright` | Bright, saturated colors |
| `pastel` | Light pastel colors |
| `dark` | Darker variants of the colors |
| `colorblind` | Colorblind-friendly palette |

### Palette Creation Functions

In addition to predefined palettes, Seaborn offers several functions to create custom palettes:

- `hls_palette()`: Create palettes in the HLS color space
- `husl_palette()`: Create perceptually uniform palettes in the HUSL color space
- `cubehelix_palette()`: Create sequential palettes with good perceptual properties
- `light_palette()`: Create sequential palettes from light to a color
- `dark_palette()`: Create sequential palettes from dark to a color
- `diverging_palette()`: Create diverging palettes between two colors
- `blend_palette()`: Create palettes by blending between colors

Sources: [seaborn/palettes.py:20-45](), [seaborn/palettes.py:122-255](), [seaborn/rcmod.py:501-533](), 
[seaborn/palettes.py:258-379](), [seaborn/palettes.py:433-481](), [seaborn/palettes.py:484-529](), 
[seaborn/palettes.py:532-578](), [seaborn/palettes.py:581-609](), [seaborn/palettes.py:665-761]()

## Implementation Details

### Context Managers

Both the style and context systems provide context managers for temporarily changing plot appearance:

```python
# Temporarily use a different style
with sns.axes_style("whitegrid"):
    # Plots in this block will use the whitegrid style
    plt.plot(x, y)

# Temporarily use a different context
with sns.plotting_context("talk"):
    # Plots in this block will use the talk context
    plt.plot(x, y)

# Temporarily use a different palette
with sns.color_palette("pastel"):
    # Plots in this block will use the pastel palette
    plt.plot(x, y)
```

This functionality is implemented through the `_RCAesthetics`, `_AxesStyle`, and `_PlottingContext` classes, which save the original settings and restore them when exiting the context.

```mermaid
classDiagram
    class _RCAesthetics {
        +_keys: list
        +_set: function
        +__enter__()
        +__exit__()
        +__call__()
    }
    
    class _AxesStyle {
        +_keys: list = _style_keys
        +_set: function = set_style
    }
    
    class _PlottingContext {
        +_keys: list = _context_keys
        +_set: function = set_context
    }
    
    class _ColorPalette {
        +__enter__()
        +__exit__()
        +as_hex()
        +_repr_html_()
    }
    
    _RCAesthetics <|-- _AxesStyle
    _RCAesthetics <|-- _PlottingContext
```

### Color Code Remapping

The `set_color_codes()` function allows remapping of matplotlib's single-letter color codes (e.g., 'b', 'g', 'r') to colors from a seaborn palette. This means that when users use shorthand color specifications in matplotlib, they'll get colors consistent with the current seaborn theme.

Sources: [seaborn/rcmod.py:472-498](), [seaborn/palettes.py:61-91](), [seaborn/palettes.py:799-841]()

## Integration with Plotting Functions

The styling and theming system integrates seamlessly with Seaborn's plotting functions, allowing for consistent visual appearance across all plots.

### Default Style Application

When you import Seaborn, it sets default styles that apply to all matplotlib plots created afterward:

```python
import seaborn as sns
# The default style (darkgrid), context (notebook), and palette (deep) are applied
```

### Style Arguments in Plotting Functions

Most Seaborn plotting functions accept arguments to override the default palette:

```python
# Use a specific palette for this plot
sns.scatterplot(x="x", y="y", hue="category", data=df, palette="pastel")

# Use a specific context for this plot (using with statement)
with sns.plotting_context("poster"):
    sns.boxplot(x="x", y="y", data=df)
```

Sources: [seaborn/rcmod.py:82-123](), [seaborn/palettes.py:122-255]()

## Resetting Styles

Seaborn provides functions to reset styles to their defaults:

1. `reset_defaults()`: Restores all matplotlib rcParams to their default values
2. `reset_orig()`: Restores all rcParams to the values they had before importing Seaborn

These functions are useful when you want to revert style changes or ensure a clean state for new plots.

Sources: [seaborn/rcmod.py:135-143]()

---

# Page: Object-Oriented API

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

# Page: Plot Object and Compilation

# Plot and Mark Objects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [seaborn/_compat.py](seaborn/_compat.py)
- [seaborn/_core/plot.py](seaborn/_core/plot.py)
- [seaborn/_core/subplots.py](seaborn/_core/subplots.py)
- [tests/_core/test_plot.py](tests/_core/test_plot.py)

</details>



This page documents the core components of Seaborn's object-oriented (OO) plotting system. It focuses on the `Plot` class, which serves as the primary interface for creating declarative visualizations, and the `Mark` class, which defines the visual representations of data. For information about statistical transformations and position adjustments, see [Statistical Transformations and Moves](#5.2).

## Overview of the Objects API

The objects API in Seaborn provides a declarative, composable approach to creating statistical visualizations. Unlike the function-based API, the objects API separates the specification of a plot from its compilation and rendering, offering more flexibility and control.

```mermaid
flowchart TD
    subgraph "Plot Specification"
        Plot["Plot(data=...)"]
        Mark["Mark objects"]
        Stat["Stat objects"]
        Move["Move objects"]
        Scale["Scales"]
    end
    
    subgraph "Plot Compilation"
        Plotter["Plotter"]
        MPL["Matplotlib"]
    end
    
    data["Data Source\n(DataFrame, arrays)"] --> Plot
    Plot --> |"add()"| Mark
    Plot --> |"add()"| Stat
    Plot --> |"add()"| Move
    Plot --> |"scale()"| Scale
    
    Plot --> |"plot()"| Plotter
    Plotter --> MPL
    MPL --> Visualization["Visualization"]
```

Sources: [seaborn/_core/plot.py:1-52](), [seaborn/_marks/base.py:1-25]()

## Plot Class

The `Plot` class is the main entry point for creating visualizations with the objects API. It provides methods for specifying the data, visual encodings, transformations, and layout of a plot.

### Plot Creation and Data Specification

A `Plot` object is initialized with a data source and variable mappings. The data source can be a pandas DataFrame or other compatible object, and the variables can be specified by column names or directly as data vectors.

```mermaid
classDiagram
    class Plot {
        +_data: PlotData
        +_layers: list[Layer]
        +_scales: dict[str, Scale]
        +_shares: dict[str, bool|str]
        +_limits: dict[str, tuple]
        +_labels: dict[str, str|Callable]
        +_theme: dict[str, Any]
        +__init__(data, **variables)
        +add(mark, *transforms, **kwargs): Plot
        +pair(x, y, wrap, cross): Plot
        +facet(col, row, order, wrap): Plot
        +scale(**scales): Plot
        +share(**shares): Plot
        +limit(**limits): Plot
        +label(**variables): Plot
        +theme(config): Plot
        +plot(pyplot): Plotter
        +save(loc, **kwargs): Plot
        +show(**kwargs): None
    }
    
    class PlotData {
        +frame: DataFrame
        +source_data: DataSource
        +source_vars: dict
    }
    
    class Layer {
        +mark: Mark
        +stat: Stat
        +move: Move|list[Move]
        +data: PlotData
        +vars: dict
        +orient: str
    }
    
    Plot --> "1" PlotData: contains
    Plot --> "*" Layer: contains
```

Sources: [seaborn/_core/plot.py:252-373](), [seaborn/_core/plot.py:53-142]()

The `Plot` constructor accepts positional and keyword arguments:
- If the first positional argument is a DataFrame or similar, it's used as the data source
- The next two positional arguments (if present) are interpreted as `x` and `y` variables
- Additional variables can be specified as keyword arguments

### Adding Layers with Marks

Layers are added to a plot using the `add()` method, which takes a `Mark` object and optional transformation objects (`Stat` and/or `Move`). Each layer can override the global data source and variables.

```python
plot = (
    Plot(data=df, x="x_variable", y="y_variable")
    .add(Dot(), color="group_variable")
)
```

Sources: [seaborn/_core/plot.py:484-575]()

### Plot Configuration Methods

The `Plot` class provides methods for configuring various aspects of the visualization:

| Method | Purpose |
|--------|---------|
| `scale(**scales)` | Specify mappings from data to visual properties |
| `share(**shares)` | Control sharing of axis limits across subplots |
| `limit(**limits)` | Set the range of visible data (as `(min, max)` tuples) |
| `label(**variables)` | Control labels for axes, legends, and titles |
| `theme(config)` | Set appearance parameters (matplotlib rcParams) |
| `pair(x, y, wrap, cross)` | Create subplots by pairing x/y variables |
| `facet(col, row, order, wrap)` | Create subplots with conditional data subsets |
| `layout(size, engine, extent)` | Control figure size and layout behavior |

Sources: [seaborn/_core/plot.py:702-887]()

### Plot Rendering

Plot specification and rendering are separated in the objects API:

```mermaid
sequenceDiagram
    participant User
    participant Plot
    participant Plotter
    participant Matplotlib
    
    User->>Plot: Create & configure
    User->>Plot: plot()
    Plot->>Plotter: Create
    Plotter->>Plotter: _extract_data()
    Plotter->>Plotter: _setup_figure()
    Plotter->>Plotter: _setup_scales()
    Plotter->>Plotter: _compute_stats()
    Plotter->>Plotter: _setup_scales()
    
    loop For each layer
        Plotter->>Plotter: _plot_layer()
    end
    
    Plotter->>Plotter: _make_legend()
    Plotter->>Plotter: _finalize_figure()
    Plotter->>Matplotlib: Create Figure/Axes
    Plotter->>User: Return Plotter object
```

The rendering pipeline can be triggered with:
- `plot()` - Compiles the plot and returns a `Plotter` object for further customization
- `show()` - Compiles the plot and displays it (integrates with pyplot)
- `save(loc, **kwargs)` - Compiles the plot and writes it to a file

Sources: [seaborn/_core/plot.py:889-967](), [seaborn/_core/plot.py:974-1075]()

## Mark Class

The `Mark` class is the base class for objects that visually represent data. Different types of marks (like dots, lines, bars) inherit from this class to define specific visual representations.

### Mark Structure

```mermaid
classDiagram
    class Mark {
        +artist_kws: dict
        +_mappable_props: dict
        +_grouping_props: list
        +_resolve(data, name, scales): Any
        +_infer_orient(scales): str
        +_plot(split_generator, scales, orient): None
        +_legend_artist(variables, value, scales): Artist
    }
    
    class Mappable {
        +_val: Any
        +_rc: str
        +_depend: str
        +_auto: bool
        +_grouping: bool
        +depend: str
        +grouping: bool
        +default: Any
    }
    
    class Property {
        +variable: str
        +legend: bool
        +normed: bool
        +default_scale(data): Scale
        +infer_scale(arg, data): Scale
        +get_mapping(scale, data): Mapping
        +standardize(val): Any
    }
    
    Mark --> "many" Mappable: has properties
    Mappable --> Property: corresponds to
```

Sources: [seaborn/_marks/base.py:104-230](), [seaborn/_core/properties.py:44-133]()

### Mark Properties

Marks define visual properties using the `Mappable` class, which enables flexible default values and dependencies between properties. Properties can be:

- Set directly as constants
- Mapped from data variables
- Determined automatically based on other properties

The `Property` hierarchy in Seaborn defines different types of visual properties:

| Property Type | Examples | Scaling Behavior |
|---------------|----------|------------------|
| `Coordinate` | x, y | Maps to axis positions |
| `IntervalProperty` | pointsize, linewidth | Maps to numeric range |
| `ObjectProperty` | marker, linestyle | Maps to discrete objects |
| `Color` | color, fillcolor | Maps to color values |
| `Fill` | fill | Maps to boolean values |

Sources: [seaborn/_core/properties.py:136-802]()

### Property Resolution

When a plot is compiled, the `Mark._resolve()` method determines the final values for each property based on:

1. Directly specified values
2. Data mappings through scales
3. Dependencies on other properties
4. Default values

```mermaid
flowchart TD
    start["Property Resolution"]
    check_direct["Is property directly specified?"]
    check_data["Is property in data?"]
    check_scale["Is scale defined?"]
    check_depend["Does property depend on another?"]
    use_default["Use default value"]
    
    use_direct["Use specified value"]
    use_data["Use data value directly"]
    use_scaled["Apply scale to data value"]
    use_depend["Resolve dependency"]
    
    start --> check_direct
    check_direct -->|"Yes"| use_direct
    check_direct -->|"No"| check_data
    
    check_data -->|"Yes"| check_scale
    check_data -->|"No"| check_depend
    
    check_scale -->|"Yes"| use_scaled
    check_scale -->|"No"| use_data
    
    check_depend -->|"Yes"| use_depend
    check_depend -->|"No"| use_default
```

Sources: [seaborn/_marks/base.py:127-198](), [seaborn/_marks/base.py:232-296]()

## Data Flow Between Plot and Mark

The overall data flow in the objects API shows how data moves from the `Plot` object through transformations to the `Mark` for rendering:

```mermaid
flowchart LR
    subgraph "Plot Object"
        PlotData["PlotData\n(Internal data representation)"]
        Scales["Scales\n(Map data to visual properties)"]
    end
    
    subgraph "Transformation"
        Stat["Stat Objects\n(Statistical transformations)"]
        Move["Move Objects\n(Position adjustments)"]
    end
    
    subgraph "Mark Object"
        Properties["Visual Properties\n(color, size, etc.)"]
        Artists["Matplotlib Artists\n(Visual elements)"]
    end
    
    Data["Data Source\n(DataFrame, arrays)"] --> PlotData
    PlotData --> Stat
    Stat --> |"Transformed data"| Move
    Move --> |"Positioned data"| Properties
    PlotData --> |"Direct mapping"| Properties
    Scales --> Properties
    Properties --> Artists
```

Sources: [seaborn/_core/plot.py:934-965](), [seaborn/_marks/base.py:216-223]()

## Layer Architecture

Each layer in a plot consists of a `Mark` and optional transformations:

```mermaid
classDiagram
    class Layer {
        +mark: Mark
        +stat: Stat
        +move: Move|list[Move]
        +data: PlotData
        +source: DataSource
        +vars: dict
        +orient: str
        +legend: bool
        +label: str
    }
    
    class Mark {
        +_plot(split_generator, scales, orient): None
        +_legend_artist(variables, value, scales): Artist
    }
    
    class Stat {
        +__call__(data, groupby, orient, scales): DataFrame
    }
    
    class Move {
        +__call__(data, groupby, orient, scales): DataFrame
    }
    
    Layer --> "1" Mark: contains
    Layer --> "0..1" Stat: contains
    Layer --> "0..*" Move: contains
```

When a plot is compiled, each layer is processed as follows:

1. Extract data for the layer
2. Apply statistical transformation(s)
3. Apply position adjustment(s)
4. Resolve visual properties
5. Render the mark using matplotlib

Sources: [seaborn/_core/plot.py:59-69](), [seaborn/_core/plot.py:924-962]()

## Examples of Plot and Mark Usage

### Basic Scatter Plot

```python
from seaborn.objects import Plot, Dot

# Create a scatter plot with points colored by a categorical variable
plot = (
    Plot(data=df, x="x_var", y="y_var")
    .add(Dot(), color="category")
)
```

### Multiple Layers

```python
from seaborn.objects import Plot, Dot, Line

# Create a plot with points and a regression line
plot = (
    Plot(data=df, x="x_var", y="y_var")
    .add(Dot(), alpha=0.7)
    .add(Line(), Stat.linear())
)
```

### Faceted Plot

```python
from seaborn.objects import Plot, Dot

# Create a faceted scatter plot
plot = (
    Plot(data=df, x="x_var", y="y_var")
    .add(Dot(), color="category1")
    .facet(col="category2", row="category3")
)
```

Sources: [seaborn/_core/plot.py:461-475](), [seaborn/_core/plot.py:523-532](), [seaborn/_core/plot.py:646-665]()

## Extending with Custom Marks

To create custom marks, users can subclass the `Mark` base class and implement the required methods:

1. Define properties using `Mappable` attributes in a dataclass
2. Implement the `_plot()` method to create matplotlib artists
3. Optionally implement `_legend_artist()` to generate legend entries

```python
@dataclass
class CustomMark(Mark):
    # Define visual properties
    color: MappableColor = Mappable()
    linewidth: MappableFloat = Mappable(1.5)
    
    # Define how the mark is rendered
    def _plot(self, split_generator, scales, orient):
        for keys, data, ax in split_generator():
            # Resolve properties from data
            color = self._resolve(data, "color", scales)
            linewidth = self._resolve(data, "linewidth", scales)
            
            # Create matplotlib artists
            # ...
            
    # Define legend representation
    def _legend_artist(self, variables, value, scales):
        # Create artist for legend entry
        # ...
```

Sources: [seaborn/_marks/base.py:104-230]()

## Summary

The Plot and Mark objects form the foundation of Seaborn's declarative visualization API:

- `Plot` manages the overall specification of a visualization, including data sources, variable mappings, scales, and transformations
- `Mark` defines how data is visually represented through properties like color, size, and shape
- The separation of specification from rendering allows for flexible, composable visualizations
- The system supports multiple layers, faceting, and complex visual mappings

This architecture provides a powerful, flexible foundation for creating statistical graphics with a grammar-of-graphics approach while leveraging matplotlib for the actual rendering.

---

# Page: Mark Objects and Properties

# Mark Objects and Properties

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [seaborn/_compat.py](seaborn/_compat.py)
- [seaborn/_core/plot.py](seaborn/_core/plot.py)
- [seaborn/_core/properties.py](seaborn/_core/properties.py)
- [seaborn/_core/subplots.py](seaborn/_core/subplots.py)
- [seaborn/_marks/base.py](seaborn/_marks/base.py)
- [tests/_core/test_plot.py](tests/_core/test_plot.py)

</details>



## Purpose and Scope

This page documents the Mark base class and Property system that form the foundation of the seaborn objects interface. Marks are visual representations of data (e.g., dots, lines, bars), while Properties define how data values map to visual attributes (e.g., color, size, position). Together, they enable the declarative specification of statistical graphics.

For information about how marks are used within the Plot compilation pipeline, see [Plot Object and Compilation](#5.1). For information about statistical transformations applied to data before rendering marks, see [Statistical Transformations and Moves](#5.3).

## Mark Base Class

The `Mark` class serves as the abstract base for all visual representation objects in the seaborn objects interface. Each concrete mark subclass (e.g., `Dot`, `Line`, `Bar`) implements specific rendering logic while inheriting a common property resolution system.

### Mark Class Structure

```mermaid
graph TB
    subgraph "Mark Base Class"
        Mark["Mark<br/>[_marks/base.py]"]
        Mappable["Mappable descriptor<br/>[_marks/base.py:26-93]"]
        resolve["_resolve()<br/>[_marks/base.py:127-198]"]
        plot["_plot()<br/>[_marks/base.py:216-223]"]
        legend["_legend_artist()<br/>[_marks/base.py:225-229]"]
    end
    
    subgraph "Mark Properties"
        mappable_props["_mappable_props<br/>Dict of Mappable fields"]
        grouping_props["_grouping_props<br/>List of grouping properties"]
        artist_kws["artist_kws<br/>Dict for matplotlib kwargs"]
    end
    
    subgraph "Concrete Mark Implementations"
        Dot["Dot"]
        Line["Line"]
        Bar["Bar"]
        Area["Area"]
        Band["Band"]
        Text["Text"]
        Path["Path"]
    end
    
    Mark --> mappable_props
    Mark --> grouping_props
    Mark --> artist_kws
    Mark --> Mappable
    Mark --> resolve
    Mark --> plot
    Mark --> legend
    
    Dot -.inherits.-> Mark
    Line -.inherits.-> Mark
    Bar -.inherits.-> Mark
    Area -.inherits.-> Mark
    Band -.inherits.-> Mark
    Text -.inherits.-> Mark
    Path -.inherits.-> Mark
```

Sources: [seaborn/_marks/base.py:104-230]()

### Mark as Dataclass

Mark objects are defined as dataclasses with `Mappable` field defaults. This structure enables marks to have properties that can be:
- Set to constant values
- Mapped from data variables
- Derived from other properties
- Inferred from matplotlib rcParams

```mermaid
graph LR
    subgraph "Mark Definition Pattern"
        MarkClass["@dataclass<br/>class SomeMark(Mark)"]
        Field1["color: MappableColor = Mappable(rc='axes.edgecolor')"]
        Field2["pointsize: MappableFloat = Mappable(4)"]
        Field3["alpha: MappableFloat = Mappable(.7)"]
        MarkClass --> Field1
        MarkClass --> Field2
        MarkClass --> Field3
    end
    
    subgraph "Mark Instance Usage"
        Instance["SomeMark(color='red', pointsize=5)"]
        Constant["color → constant 'red'"]
        MappedVar["pointsize → mapped from data"]
        DefaultVal["alpha → default 0.7"]
        Instance --> Constant
        Instance --> MappedVar
        Instance --> DefaultVal
    end
```

Sources: [seaborn/_marks/base.py:104-125]()

## Mappable Descriptor System

The `Mappable` class is a descriptor that enables flexible property specification. It encapsulates multiple ways to define default values for mark properties.

### Mappable Parameters

| Parameter | Type | Purpose | Example |
|-----------|------|---------|---------|
| `val` | Any | Direct default value | `Mappable(0.5)` |
| `depend` | str | Derive from another property | `Mappable(depend="color")` |
| `rc` | str | Use matplotlib rcParam | `Mappable(rc="lines.linewidth")` |
| `auto` | bool | Computed at compile time | `Mappable(auto=True)` |
| `grouping` | bool | Whether property defines groups | `Mappable(grouping=True)` |

Sources: [seaborn/_marks/base.py:26-93]()

### Mappable Resolution Logic

```mermaid
flowchart TD
    Start["Mappable.default accessed"]
    HasVal{val is not None?}
    HasRC{rc is not None?}
    ReturnVal["Return val"]
    ReturnRC["Return mpl.rcParams[rc]"]
    ReturnNone["Return None"]
    
    Start --> HasVal
    HasVal -->|Yes| ReturnVal
    HasVal -->|No| HasRC
    HasRC -->|Yes| ReturnRC
    HasRC -->|No| ReturnNone
```

Sources: [seaborn/_marks/base.py:87-92]()

### Mappable in Mark Properties

The `_mappable_props` property extracts all fields with `Mappable` defaults, while `_grouping_props` identifies which properties should split data into visual groups:

```mermaid
graph TB
    MarkFields["Mark dataclass fields"]
    CheckDefault{"field.default<br/>isinstance(Mappable)?"}
    MappableProps["_mappable_props<br/>{name: Mappable}"]
    CheckGrouping{"Mappable.grouping<br/>== True?"}
    GroupingProps["_grouping_props<br/>[name, ...]"]
    
    MarkFields --> CheckDefault
    CheckDefault -->|Yes| MappableProps
    MappableProps --> CheckGrouping
    CheckGrouping -->|Yes| GroupingProps
```

Sources: [seaborn/_marks/base.py:110-124]()

## Property System

The `Property` base class and its subclasses define the type system for visual attributes. Each property knows how to:
1. Infer appropriate scale types from data
2. Create mappings from data domain to visual range
3. Standardize diverse input formats

### Property Class Hierarchy

```mermaid
graph TB
    Property["Property<br/>Base class<br/>[properties.py:44-133]"]
    
    Coordinate["Coordinate<br/>Spatial position<br/>[properties.py:140-144]"]
    
    IntervalProperty["IntervalProperty<br/>Numeric ranges<br/>[properties.py:151-268]"]
    PointSize["PointSize<br/>Area-scaled size<br/>[properties.py:270-280]"]
    LineWidth["LineWidth<br/>Line thickness<br/>[properties.py:283-289]"]
    EdgeWidth["EdgeWidth<br/>Edge thickness<br/>[properties.py:292-298]"]
    Stroke["Stroke<br/>Point glyph thickness<br/>[properties.py:301-303]"]
    Alpha["Alpha<br/>Opacity<br/>[properties.py:306-309]"]
    Offset["Offset<br/>Text offset<br/>[properties.py:312-315]"]
    FontSize["FontSize<br/>Text size<br/>[properties.py:318-326]"]
    
    ObjectProperty["ObjectProperty<br/>Nominal objects<br/>[properties.py:334-392]"]
    Marker["Marker<br/>Point shapes<br/>[properties.py:394-435]"]
    LineStyle["LineStyle<br/>Dash patterns<br/>[properties.py:438-532]"]
    HorizontalAlignment["HorizontalAlignment<br/>[properties.py:539-543]"]
    VerticalAlignment["VerticalAlignment<br/>[properties.py:546-550]"]
    
    Color["Color<br/>RGB(A) values<br/>[properties.py:558-724]"]
    Fill["Fill<br/>Boolean fill state<br/>[properties.py:732-793]"]
    
    Property --> Coordinate
    Property --> IntervalProperty
    Property --> ObjectProperty
    Property --> Color
    Property --> Fill
    
    IntervalProperty --> PointSize
    IntervalProperty --> LineWidth
    IntervalProperty --> EdgeWidth
    IntervalProperty --> Stroke
    IntervalProperty --> Alpha
    IntervalProperty --> Offset
    IntervalProperty --> FontSize
    
    ObjectProperty --> Marker
    ObjectProperty --> LineStyle
    ObjectProperty --> HorizontalAlignment
    ObjectProperty --> VerticalAlignment
```

Sources: [seaborn/_core/properties.py:44-793]()

### Property Attributes

Each `Property` subclass defines key attributes:

| Attribute | Type | Purpose |
|-----------|------|---------|
| `legend` | bool | Whether to include in legend by default |
| `normed` | bool | Whether to normalize data to [0, 1] before mapping |
| `variable` | str | Name of the plot variable (e.g., "color", "pointsize") |

Sources: [seaborn/_core/properties.py:44-57]()

### Property Registry

The `PROPERTIES` dictionary maps variable names to Property instances, serving as the global registry:

```python
PROPERTIES = {
    "x": Coordinate("x"),
    "y": Coordinate("y"),
    "color": Color("color"),
    "alpha": Alpha("alpha"),
    "fill": Fill("fill"),
    "marker": Marker("marker"),
    "pointsize": PointSize("pointsize"),
    # ... etc
}
```

Sources: [seaborn/_core/properties.py:803-834]()

## Property Categories

### Coordinate Properties

`Coordinate` properties represent spatial position on the plotting axes. They do not normalize data and are not included in legends.

- Variables: `x`, `y`, `xmin`, `xmax`, `ymin`, `ymax`
- Scale types: Continuous, Nominal, Temporal, Boolean

Sources: [seaborn/_core/properties.py:140-144]()

### IntervalProperty Subclasses

`IntervalProperty` defines numeric properties with continuous ranges. These properties normalize data to [0, 1] and use forward/inverse transforms for non-linear scaling.

#### PointSize Transform

`PointSize` scales by area rather than linearly, ensuring visual size corresponds to data magnitude:

```mermaid
flowchart LR
    DataValue["Data value:<br/>diameter in points"]
    Forward["_forward():<br/>square"]
    Mapping["Linear interpolation<br/>in squared space"]
    Inverse["_inverse():<br/>square root"]
    Visual["Visual output:<br/>diameter in points"]
    
    DataValue --> Forward
    Forward --> Mapping
    Mapping --> Inverse
    Inverse --> Visual
```

Sources: [seaborn/_core/properties.py:270-280]()

#### LineWidth and EdgeWidth

These properties derive default ranges from matplotlib rcParams:
- `LineWidth`: Uses `lines.linewidth` (typically 1.5) scaled to [0.5×base, 2×base]
- `EdgeWidth`: Uses `patch.linewidth` scaled to [0.5×base, 2×base]

Sources: [seaborn/_core/properties.py:283-298]()

### ObjectProperty Subclasses

`ObjectProperty` handles properties with inherently nominal values (markers, line styles, etc.). These cannot be meaningfully interpolated.

#### Marker Generation

The `Marker._default_values()` method generates distinguishable marker shapes:

```mermaid
graph TD
    Start["Generate n markers"]
    WellKnown["Well-known shapes:<br/>o, X, +, P, ^, v"]
    Sufficient{n <= 9?}
    Return1["Return first n shapes"]
    GenPolygons["Generate polygons<br/>of increasing sides"]
    Return2["Return generated list"]
    
    Start --> WellKnown
    WellKnown --> Sufficient
    Sufficient -->|Yes| Return1
    Sufficient -->|No| GenPolygons
    GenPolygons --> Return2
```

Sources: [seaborn/_core/properties.py:406-435]()

#### LineStyle Dash Patterns

`LineStyle` converts string specifications (e.g., "--", "-.") to (offset, dash_pattern) tuples. Custom patterns can be specified as tuples of on/off lengths.

Sources: [seaborn/_core/properties.py:438-532]()

### Color Property

The `Color` property handles RGB(A) values with special logic for both continuous gradients and discrete palettes.

#### Color Scale Inference

```mermaid
flowchart TD
    InferScale["infer_scale(arg, data)"]
    CheckType{Check arg type}
    IsDict{dict or list?}
    IsTuple{tuple?}
    IsCallable{callable?}
    IsString{string?}
    CheckPalette{In QUAL_PALETTES?}
    CheckVarType{Variable type?}
    
    InferScale --> CheckType
    CheckType --> IsDict
    IsDict -->|Yes| NominalDict["Return Nominal(arg)"]
    IsDict -->|No| IsTuple
    IsTuple -->|Yes| CheckVarCat{data categorical?}
    CheckVarCat -->|Yes| NominalTuple["Return Nominal(arg)"]
    CheckVarCat -->|No| ContinuousTuple["Return Continuous(arg)"]
    IsTuple -->|No| IsCallable
    IsCallable -->|Yes| ContinuousCall["Return Continuous(arg)"]
    IsCallable -->|No| IsString
    IsString -->|Yes| CheckPalette
    CheckPalette -->|Yes| NominalStr["Return Nominal(arg)"]
    CheckPalette -->|No| CheckVarType
    CheckVarType -->|numeric| ContinuousStr["Return Continuous(arg)"]
    CheckVarType -->|other| NominalOther["Return Nominal(arg)"]
```

Sources: [seaborn/_core/properties.py:586-625]()

### Fill Property

`Fill` is a boolean property indicating whether marks should be filled (solid) or outlined. It cycles between True and False for nominal mappings.

Sources: [seaborn/_core/properties.py:732-793]()

## Property Resolution Process

The `Mark._resolve()` method translates property specifications into concrete visual values, handling constant values, data mappings, and defaults.

### Resolution Decision Flow

```mermaid
flowchart TD
    Start["_resolve(data, name, scales)"]
    DirectSpec{Directly<br/>specified?}
    MultiReturn{Return<br/>multiple?}
    InData{name<br/>in data?}
    HasScale{name<br/>in scales?}
    ApplyScale["Apply scale(value)"]
    UseValue["Use data[name] directly"]
    HasDepend{feature.depend<br/>is not None?}
    RecurseDepend["Recursively resolve<br/>dependent property"]
    UseDefault["Use feature.default"]
    
    FormatReturn["Format as scalar,<br/>list, or array"]
    Return["Return value(s)"]
    
    Start --> DirectSpec
    DirectSpec -->|Yes| UseSpecified["Use specified value"]
    UseSpecified --> FormatReturn
    DirectSpec -->|No| InData
    InData -->|Yes| HasScale
    HasScale -->|Yes| ApplyScale
    HasScale -->|No| UseValue
    ApplyScale --> FormatReturn
    UseValue --> FormatReturn
    InData -->|No| HasDepend
    HasDepend -->|Yes| RecurseDepend
    RecurseDepend --> FormatReturn
    HasDepend -->|No| UseDefault
    UseDefault --> FormatReturn
    FormatReturn --> Return
```

Sources: [seaborn/_marks/base.py:127-198]()

### Resolve Color Helper

The `resolve_color()` function handles the relationship between color and alpha properties:

```mermaid
graph TB
    Input["resolve_color(mark, data, prefix, scales)"]
    ResolveColor["mark._resolve(f'{prefix}color', scales)"]
    CheckAlpha{prefix + 'alpha'<br/>in mark properties?}
    ResolvePrefixAlpha["mark._resolve(f'{prefix}alpha')"]
    ResolveAlpha["mark._resolve('alpha')"]
    Combine["Combine color + alpha<br/>to RGBA"]
    Output["Return RGB(A) tuple or array"]
    
    Input --> ResolveColor
    ResolveColor --> CheckAlpha
    CheckAlpha -->|Yes| ResolvePrefixAlpha
    CheckAlpha -->|No| ResolveAlpha
    ResolvePrefixAlpha --> Combine
    ResolveAlpha --> Combine
    Combine --> Output
```

Sources: [seaborn/_marks/base.py:232-296]()

## Property Mapping Functions

Each `Property` class implements `get_mapping()` to create a function that transforms scale-normalized values to visual property values.

### Mapping Function Types by Property Category

| Property Type | Input Domain | Output Range | Mapping Strategy |
|---------------|--------------|--------------|------------------|
| `Coordinate` | Data space | Axes coordinates | Identity (handled by matplotlib) |
| `IntervalProperty` | [0, 1] normalized | `[vmin, vmax]` interval | Linear interpolation with transforms |
| `ObjectProperty` | Integer indices | List of objects | Lookup table |
| `Color` (continuous) | [0, 1] normalized | RGB array | Colormap evaluation |
| `Color` (nominal) | Integer indices | RGB array | Palette lookup |
| `Fill` | Integer indices | Boolean list | Two-state cycle |

Sources: [seaborn/_core/properties.py:92-96](), [seaborn/_core/properties.py:190-216](), [seaborn/_core/properties.py:354-371](), [seaborn/_core/properties.py:627-666]()

### IntervalProperty Mapping

For continuous properties like `PointSize`, `LineWidth`, `Alpha`:

```mermaid
flowchart LR
    NormData["Normalized data<br/>[0, 1]"]
    ScaleValues{"scale.values<br/>specified?"}
    DefaultRange["Use default_range"]
    CustomRange["Use scale.values"]
    Forward["Apply _forward()<br/>transform"]
    Interpolate["Linear interpolate<br/>vmin to vmax"]
    Inverse["Apply _inverse()<br/>transform"]
    Visual["Visual values"]
    
    NormData --> ScaleValues
    ScaleValues -->|No| DefaultRange
    ScaleValues -->|Yes| CustomRange
    DefaultRange --> Forward
    CustomRange --> Forward
    Forward --> Interpolate
    Interpolate --> Inverse
    Inverse --> Visual
```

Sources: [seaborn/_core/properties.py:190-216]()

### Nominal Property Mapping

For nominal properties like `Marker`, `LineStyle`, `Color` (with nominal scale):

```mermaid
flowchart LR
    CatData["Categorical data<br/>as integer indices"]
    GetValues{"scale.values<br/>type?"}
    DictLookup["Map levels via dict"]
    ListIndex["Index into list"]
    GenerateDefault["Generate default values"]
    Lookup["Look up value<br/>by index"]
    Result["Property value(s)"]
    
    CatData --> GetValues
    GetValues -->|dict| DictLookup
    GetValues -->|list| ListIndex
    GetValues -->|None| GenerateDefault
    DictLookup --> Lookup
    ListIndex --> Lookup
    GenerateDefault --> Lookup
    Lookup --> Result
```

Sources: [seaborn/_core/properties.py:218-267](), [seaborn/_core/properties.py:373-391]()

## Integration with Plot Compilation

Marks interact with the Plot compilation pipeline through a standardized interface:

### Mark Methods Called During Compilation

```mermaid
sequenceDiagram
    participant Plotter
    participant Mark
    participant Property
    participant Scale
    
    Note over Plotter: For each layer
    Plotter->>Mark: _plot(split_generator, scales, orient)
    
    loop For each data split
        Note over Mark: split_gen() yields (keys, data, ax)
        Mark->>Mark: _resolve(data, prop_name, scales)
        Mark->>Property: standardize(value)
        Property-->>Mark: Standardized value
        Mark->>Scale: scale(data_value)
        Scale-->>Mark: Mapped value
        Note over Mark: Render artists to ax
    end
    
    Note over Plotter: Build legend
    Plotter->>Mark: _legend_artist(variables, value, scales)
    Mark-->>Plotter: Artist for legend entry
```

Sources: [seaborn/_marks/base.py:216-229](), [seaborn/_core/plot.py:961-962]()

### Resolve Properties Helper Function

The `resolve_properties()` helper creates a complete property dictionary for a data split:

```mermaid
flowchart TD
    Input["resolve_properties(mark, data, scales)"]
    GetMappable["Get mark._mappable_props"]
    LoopProps["For each property name"]
    CallResolve["mark._resolve(data, name, scales)"]
    AddToDict["Add to properties dict"]
    Return["Return properties dict"]
    
    Input --> GetMappable
    GetMappable --> LoopProps
    LoopProps --> CallResolve
    CallResolve --> AddToDict
    AddToDict --> LoopProps
    LoopProps --> Return
```

Sources: [seaborn/_marks/base.py:232-239]()

## Property Standardization

The `Property.standardize()` method coerces flexible input formats to canonical representations:

### Standardization Examples

| Property | Input | Standardized Output |
|----------|-------|---------------------|
| `Color` | `"red"` | `(1.0, 0.0, 0.0)` |
| `Color` | `"#FF0000"` | `(1.0, 0.0, 0.0)` |
| `Color` | `(1, 0, 0, 0.5)` | `(1.0, 0.0, 0.0, 0.5)` |
| `Marker` | `"o"` | `MarkerStyle("o")` |
| `LineStyle` | `"--"` | `(0, (4, 1.5))` |
| `LineStyle` | `(2, 3)` | `(0, (2, 3))` |
| `Fill` | `1` | `True` |
| `Alpha` | `0.5` | `0.5` |

Sources: [seaborn/_core/properties.py:98-100](), [seaborn/_core/properties.py:563-569](), [seaborn/_core/properties.py:403-404](), [seaborn/_core/properties.py:442-532](), [seaborn/_core/properties.py:745-746]()

## Type Hints and Aliases

The module defines type aliases for cleaner mark signatures:

```python
MappableBool = Union[bool, Mappable]
MappableString = Union[str, Mappable]
MappableFloat = Union[float, Mappable]
MappableColor = Union[str, tuple, Mappable]
MappableStyle = Union[str, DashPattern, DashPatternWithOffset, Mappable]
```

These allow mark definitions to accept either literal values or Mappable descriptors.

Sources: [seaborn/_marks/base.py:97-101]()

## Summary Table: Key Classes and Their Roles

| Class | Location | Role |
|-------|----------|------|
| `Mark` | [_marks/base.py:104-230]() | Abstract base for visual representations |
| `Mappable` | [_marks/base.py:26-93]() | Descriptor for flexible property defaults |
| `Property` | [_core/properties.py:44-133]() | Base class for visual attribute types |
| `Coordinate` | [_core/properties.py:140-144]() | Spatial position properties |
| `IntervalProperty` | [_core/properties.py:151-268]() | Numeric properties with ranges |
| `ObjectProperty` | [_core/properties.py:334-392]() | Nominal properties (markers, styles) |
| `Color` | [_core/properties.py:558-724]() | RGB(A) color properties |
| `Fill` | [_core/properties.py:732-793]() | Boolean fill state |
| `resolve_properties()` | [_marks/base.py:232-239]() | Resolve all properties for a mark |
| `resolve_color()` | [_marks/base.py:242-293]() | Resolve color with alpha handling |

---

# Page: Statistical Transformations and Moves

# Statistical Transformations and Moves

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [seaborn/_compat.py](seaborn/_compat.py)
- [seaborn/_core/plot.py](seaborn/_core/plot.py)
- [seaborn/_core/subplots.py](seaborn/_core/subplots.py)
- [seaborn/_stats/regression.py](seaborn/_stats/regression.py)
- [tests/_core/test_plot.py](tests/_core/test_plot.py)
- [tests/_stats/test_regression.py](tests/_stats/test_regression.py)

</details>



This document describes the statistical transformation and move systems in seaborn's object-oriented API, focusing on the `Stat` and `Move` abstractions. These systems are central to the declarative plotting interface (`seaborn.objects.Plot`), enabling users to specify how data is transformed and positioned before visual encoding.

**Scope:**  
- This page covers the design, usage, and implementation of statistical transformations (Stats) and positional adjustments (Moves) as used in the objects interface.
- For information about the overall objects interface and plot compilation, see [Plot Object and Compilation](#5.1).
- For details on mark objects and property mapping, see [Mark Objects and Properties](#5.2).
- For statistical algorithms and low-level computation utilities, see [Statistical Algorithms](#6.4).

---

## Purpose of Statistical Transformations and Moves

Statistical transformations (Stats) and moves (Moves) are composable, reusable objects that define how raw input data is processed before being rendered as visual marks. Stats perform data aggregation, summarization, or modeling (e.g., aggregation, histogramming, kernel density estimation, regression). Moves adjust the position of data points to improve interpretability or resolve overplotting (e.g., dodging, stacking, jittering).

These abstractions allow users to declaratively specify complex data transformations and visual arrangements in a modular way, independent of the specific mark or plot type.

**Sources:**  
[seaborn/_core/plot.py:27, 29, 485-576]()  
[seaborn/_stats/regression.py:7-51]()  

---

## System Overview

### Diagram: "Stat" and "Move" in the Objects API

```mermaid
flowchart TB
    subgraph "User Specification"
        Plot["Plot (seaborn/_core/plot.py:Plot)"]
        Add["Plot.add(mark, *transforms)"]
    end

    subgraph "Transform Layer"
        Stat["Stat (seaborn/_stats/base.py:Stat)"]
        Move["Move (seaborn/_core/moves.py:Move)"]
        Agg["Agg (seaborn/_stats/aggregation.py:Agg)"]
        Hist["Hist (seaborn/_stats/histogram.py:Hist)"]
        KDE["KDE (seaborn/_stats/density.py:KDE)"]
        PolyFit["PolyFit (seaborn/_stats/regression.py:PolyFit)"]
        Dodge["Dodge (seaborn/_core/moves.py:Dodge)"]
        Stack["Stack (seaborn/_core/moves.py:Stack)"]
        Jitter["Jitter (seaborn/_core/moves.py:Jitter)"]
    end

    Plot --> Add
    Add --> Stat
    Add --> Move
    Stat --> Agg
    Stat --> Hist
    Stat --> KDE
    Stat --> PolyFit
    Move --> Dodge
    Move --> Stack
    Move --> Jitter
```

**Sources:**  
[seaborn/_core/plot.py:485-576]()  
[seaborn/_stats/regression.py:7-51]()  

---

## Usage in the Objects API

### Layer Specification

In the objects interface, each layer of a plot is defined by a mark and optional transforms (Stats and/or Moves):

- **Mark**: Visual representation (e.g., Dot, Line, Bar).
- **Stat**: Statistical transformation (e.g., aggregation, histogram, regression).
- **Move**: Positional adjustment (e.g., dodge, stack, jitter).

The `Plot.add()` method accepts a mark and an arbitrary number of transforms. The first transform, if present, must be a `Stat`; subsequent transforms must be `Move` instances.

**Example (pseudocode):**
```python
Plot(data, x="category", y="value").add(Dot(), Agg(), Dodge())
```
This specifies a plot where data is aggregated (e.g., mean or sum) and then dodged to avoid overlap.

**Sources:**  
[seaborn/_core/plot.py:485-576]()  

---

## Stat Objects

### Purpose

Stat objects encapsulate statistical data transformations. They are responsible for:

- Aggregating or summarizing data (e.g., mean, count, sum).
- Computing distributions (e.g., histograms, kernel density estimates).
- Fitting models (e.g., polynomial regression).

Stat objects are subclasses of the `Stat` base class and implement the `__call__` method, which receives the data, grouping information, orientation, and scales.

### Common Stat Implementations

| Stat Class   | Purpose                                 | File/Location                                 |
|--------------|-----------------------------------------|-----------------------------------------------|
| `Agg`        | Aggregation (mean, sum, count, etc.)    | `seaborn/_stats/aggregation.py`               |
| `Hist`       | Histogram binning                       | `seaborn/_stats/histogram.py`                 |
| `KDE`        | Kernel density estimation               | `seaborn/_stats/density.py`                   |
| `PolyFit`    | Polynomial regression fit               | `seaborn/_stats/regression.py:PolyFit`        |

#### Example: PolyFit

The `PolyFit` stat fits a polynomial of a specified order to the data and returns predicted values on a grid. It is used for regression lines and curves.

**Relevant code:**  
[seaborn/_stats/regression.py:10-45]()

#### Stat Call Signature

```python
def __call__(self, data, groupby, orient, scales):
    # data: DataFrame with variables for the layer
    # groupby: GroupBy object for splitting data
    # orient: "x" or "y" (determines grouping axis)
    # scales: dict of variable-to-scale mappings
    ...
```

**Sources:**  
[seaborn/_core/plot.py:485-576]()  
[seaborn/_stats/regression.py:10-45]()  

---

## Move Objects

### Purpose

Move objects perform positional adjustments on data after statistical transformation but before visual encoding. They are used to:

- Separate overlapping elements (e.g., dodge for grouped bars).
- Stack elements (e.g., for stacked bar charts).
- Add random noise (jitter) to reduce overplotting.

Move objects are subclasses of the `Move` base class and implement the `__call__` method, similar to Stats.

### Common Move Implementations

| Move Class   | Purpose                                 | File/Location                        |
|--------------|-----------------------------------------|--------------------------------------|
| `Dodge`      | Offset groups to avoid overlap          | `seaborn/_core/moves.py:Dodge`       |
| `Stack`      | Stack groups on top of each other       | `seaborn/_core/moves.py:Stack`       |
| `Jitter`     | Add random noise to positions           | `seaborn/_core/moves.py:Jitter`      |
| `Shift`      | Shift positions by a fixed amount       | `seaborn/_core/moves.py:Shift`       |

**Sources:**  
[seaborn/_core/plot.py:485-576]()  

---

## Transform Application Order and Constraints

- At most one `Stat` can be used per layer, and it must be the first transform.
- Any number of `Move` objects can follow the `Stat`.
- If no `Stat` is provided, the data is passed directly to the mark (identity transform).
- The order of application is: **Stat → Move(s) → Mark**.

If the transform order or types are invalid, a `TypeError` is raised ([seaborn/_core/plot.py:540-561]()).

### Diagram: "Layer Transform Pipeline"

```mermaid
flowchart LR
    Data["Input Data"]
    Stat["Stat (optional)"]
    Move1["Move (0..n)"]
    Mark["Mark"]
    Axes["matplotlib.axes.Axes"]

    Data --> Stat
    Stat --> Move1
    Move1 --> Mark
    Mark --> Axes
```

**Sources:**  
[seaborn/_core/plot.py:485-576]()  

---

## Integration with Plot Compilation

During plot compilation (`Plot.plot()`), the system iterates over each layer, applies the specified Stat and Move transforms, and then passes the transformed data to the Mark for rendering. This process is orchestrated by the `Plotter` class.

### Diagram: "Stat and Move in Plot Compilation"

```mermaid
flowchart TD
    Plot["Plot"]
    Layer["Layer (dict: mark, stat, move, vars, ...)"]
    Plotter["Plotter"]
    Stat["Stat"]
    Move["Move"]
    Mark["Mark"]
    Axes["matplotlib.axes.Axes"]

    Plot --"plot()"--> Plotter
    Plotter --"for each layer"--> Layer
    Layer --"stat"--> Stat
    Layer --"move"--> Move
    Layer --"mark"--> Mark
    Stat --"__call__"--> Move
    Move --"__call__"--> Mark
    Mark --"render"--> Axes
```

**Sources:**  
[seaborn/_core/plot.py:927-969]()  

---

## Extending Stats and Moves

To implement a custom statistical transformation or move:

1. Subclass `Stat` or `Move`.
2. Implement the `__call__` method with the required signature.
3. Pass the custom object to `Plot.add()` as a transform.

This extensibility allows users to define domain-specific data processing and positioning logic, which can be reused across different plots and marks.

**Sources:**  
[seaborn/_core/plot.py:485-576]()  
[seaborn/_stats/regression.py:10-45]()  

---

## Summary Table: Stat and Move API

| Concept   | Base Class         | Key Method      | Used In                | Example Implementation         |
|-----------|--------------------|-----------------|------------------------|-------------------------------|
| Stat      | `Stat`             | `__call__`      | `Plot.add()`           | `Agg`, `Hist`, `KDE`, `PolyFit` |
| Move      | `Move`             | `__call__`      | `Plot.add()`           | `Dodge`, `Stack`, `Jitter`    |

**Sources:**  
[seaborn/_core/plot.py:485-576]()  
[seaborn/_stats/regression.py:10-45]()  

---

## References

- [seaborn/_core/plot.py](#) — Main objects interface, layer and transform handling.
- [seaborn/_stats/regression.py](#) — Example Stat implementation (`PolyFit`).
- [seaborn/_core/moves.py](#) — Move base class and implementations.
- [seaborn/_stats/aggregation.py](#) — Aggregation Stat.
- [seaborn/_stats/histogram.py](#) — Histogram Stat.
- [seaborn/_stats/density.py](#) — KDE Stat.

---

**End of document.**

---

# Page: Internal Architecture

# Internal Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/heat_scatter.py](examples/heat_scatter.py)
- [seaborn/_base.py](seaborn/_base.py)
- [seaborn/_compat.py](seaborn/_compat.py)
- [seaborn/_core/plot.py](seaborn/_core/plot.py)
- [seaborn/_core/subplots.py](seaborn/_core/subplots.py)
- [tests/_core/test_plot.py](tests/_core/test_plot.py)
- [tests/test_axisgrid.py](tests/test_axisgrid.py)
- [tests/test_base.py](tests/test_base.py)
- [tests/test_categorical.py](tests/test_categorical.py)
- [tests/test_relational.py](tests/test_relational.py)
- [tests/test_utils.py](tests/test_utils.py)

</details>



This page provides an overview of Seaborn's internal architecture, focusing on the foundational systems that support all plotting functions. These systems handle data processing, semantic mapping (translating data values to visual properties), scaling, and statistical transformations.

The internal architecture is organized into several key subsystems:

- **Data Handling** ([VectorPlotter and Data Handling](#6.1)): Core classes for normalizing input data and managing variable assignments
- **Scale System** ([Scale System](#6.2)): Classes for mapping data values to visual coordinate spaces
- **Semantic Mapping** ([Semantic Mapping System](#6.3)): Systems for translating data to visual attributes like color, size, and style
- **Statistical Algorithms** ([Statistical Algorithms](#6.4)): Functions for data transformation, bootstrapping, and statistical computation

For information about how these systems are used in plotting functions, see [Core Plotting Systems](#2). For the declarative objects interface, see [Object-Oriented API](#5).

## Architecture Overview

The following diagram shows the high-level architecture of Seaborn's internal systems and how they interact:

```mermaid
flowchart TB
    subgraph "Data Input"
        UserData["User Data<br>DataFrame/dict/arrays"]
        Variables["Variable Specs<br>x, y, hue, size, etc."]
    end
    
    subgraph "Data Processing Layer"
        PlotData["PlotData<br>seaborn/_core/data.py"]
        VectorPlotter["VectorPlotter<br>seaborn/_base.py"]
        TypeInference["variable_type()<br>infer_orient()"]
    end
    
    subgraph "Semantic Mapping Layer"
        HueMapping["HueMapping<br>seaborn/_base.py"]
        SizeMapping["SizeMapping<br>seaborn/_base.py"]
        StyleMapping["StyleMapping<br>seaborn/_base.py"]
    end
    
    subgraph "Scale & Transform Layer"
        ScaleSystem["Scale Classes<br>seaborn/_core/scales.py"]
        StatFunctions["Statistical Functions<br>Bootstrap, KDE, etc."]
    end
    
    subgraph "Output"
        MatplotlibArtists["Matplotlib Artists<br>Lines, patches, collections"]
    end
    
    UserData --> PlotData
    Variables --> PlotData
    PlotData --> VectorPlotter
    VectorPlotter --> TypeInference
    VectorPlotter --> HueMapping
    VectorPlotter --> SizeMapping
    VectorPlotter --> StyleMapping
    VectorPlotter --> ScaleSystem
    ScaleSystem --> StatFunctions
    StatFunctions --> MatplotlibArtists
    HueMapping --> MatplotlibArtists
    SizeMapping --> MatplotlibArtists
    StyleMapping --> MatplotlibArtists
```

Sources: [seaborn/_base.py:1-1000](), [seaborn/_core/data.py](), [seaborn/_core/plot.py:1-100]()

## Data Processing Pipeline

Seaborn's data processing pipeline normalizes diverse input formats into a consistent internal representation. This pipeline is shared by both the function interface and the objects interface.

### Pipeline Stages

The data processing pipeline follows these stages:

| Stage | Component | Description | Output |
|-------|-----------|-------------|--------|
| **Input** | User code | DataFrames, arrays, dicts, Series | Raw data structures |
| **Normalization** | `PlotData` | Convert to long-form DataFrame | Standardized `PlotData.frame` |
| **Type Detection** | `variable_type()` | Infer numeric/categorical/datetime/boolean | `VectorPlotter.var_types` dict |
| **Semantic Setup** | `VectorPlotter` | Create mapping objects for hue/size/style | `_hue_map`, `_size_map`, `_style_map` |
| **Scaling** | `Scale` classes | Transform data to visual coordinates | Scaled numerical values |
| **Statistical Transform** | Stat functions | Apply aggregation, smoothing, etc. | Transformed data |
| **Property Resolution** | Mapping objects | Lookup colors, sizes, markers | Visual property values |

Sources: [seaborn/_base.py:545-700](), [seaborn/_core/data.py]()

### PlotData Class

The `PlotData` class ([seaborn/_core/data.py]()) serves as the central data container throughout the plotting pipeline. It normalizes various input formats into a standard long-form DataFrame.

**Key attributes:**
- `frame`: The normalized long-form DataFrame with all variable data
- `source_data`: Reference to the original input data
- `source_vars`: Mapping of variable names to their source specifications
- `names`: Mapping of variables to their display names
- `ids`: Unique identifiers for each variable

**Key methods:**
- `join(data, variables)`: Merge additional data and variables
- `__contains__(key)`: Check if a variable exists in the data

Sources: [seaborn/_core/data.py](), [tests/_core/test_plot.py:76-193]()

## VectorPlotter Base Class

The `VectorPlotter` class ([seaborn/_base.py:545-1400]()) is the base class for all function-based plotting. It manages the complete lifecycle of data processing and semantic mapping.

### VectorPlotter Architecture

```mermaid
classDiagram
    class VectorPlotter {
        +plot_data: DataFrame
        +variables: dict
        +var_types: dict
        +_hue_map: HueMapping
        +_size_map: SizeMapping
        +_style_map: StyleMapping
        +assign_variables(data, variables)
        +map_hue(palette, order, norm)
        +map_size(sizes, order, norm)
        +map_style(markers, dashes, order)
        +iter_data(grouping_vars, reverse, from_comp_data)
    }
    
    class SemanticMapping {
        <<abstract>>
        +plotter: VectorPlotter
        +levels: list
        +map_type: str
        +lookup_table: dict
        +__call__(key)
    }
    
    class HueMapping {
        +palette: str or list
        +cmap: Colormap
        +norm: Normalize
        +categorical_mapping()
        +numeric_mapping()
    }
    
    class SizeMapping {
        +sizes: tuple or dict
        +size_range: tuple
        +norm: Normalize
    }
    
    class StyleMapping {
        +markers: list or dict
        +dashes: list or dict
        +paths: dict
    }
    
    VectorPlotter --> SemanticMapping: creates
    SemanticMapping <|-- HueMapping
    SemanticMapping <|-- SizeMapping
    SemanticMapping <|-- StyleMapping
```

Sources: [seaborn/_base.py:545-600](), [seaborn/_base.py:29-86]()

### Variable Type Detection

The `variable_type()` function ([seaborn/_core/rules.py:38-142]()) infers the semantic type of a data vector. This determines how the data will be scaled and mapped to visual properties.

**Detected types:**
- `"numeric"`: Continuous numerical data (integers, floats)
- `"categorical"`: Discrete categories (strings, explicit categorical dtype)
- `"datetime"`: Temporal data (timestamps, dates)
- `"boolean"`: Binary data (True/False, 0/1 with only two values)

**Type detection logic:**

```mermaid
flowchart TD
    vector["Input vector"] --> check_cat{"Pandas Categorical?"}
    check_cat -->|Yes| cat_type["'categorical'"]
    check_cat -->|No| check_null{"All null?"}
    check_null -->|Yes| numeric_default["'numeric'<br>(default)"]
    check_null -->|No| drop_na["Drop nulls"]
    drop_na --> check_bool{"Only 2 values<br>& boolean-like?"}
    check_bool -->|Yes| bool_param{"boolean_type<br>parameter"}
    bool_param --> bool_type["'boolean' or<br>'numeric' or<br>'categorical'"]
    check_bool -->|No| check_numeric{"Numeric dtype?"}
    check_numeric -->|Yes| numeric_type["'numeric'"]
    check_numeric -->|No| check_datetime{"Datetime dtype?"}
    check_datetime -->|Yes| datetime_type["'datetime'"]
    check_datetime -->|No| check_entries["Check first entry"]
    check_entries --> entry_numeric{"Numeric?"}
    entry_numeric -->|Yes| numeric_type
    entry_numeric -->|No| entry_datetime{"Datetime?"}
    entry_datetime -->|Yes| datetime_type
    entry_datetime -->|No| cat_type
```

Sources: [seaborn/_core/rules.py:38-142](), [tests/_core/test_rules.py:25-74]()

## Semantic Mapping System

Seaborn uses a hierarchy of mapping classes to translate data values into visual properties. The base `SemanticMapping` class ([seaborn/_base.py:29-86]()) defines the common interface, with specialized subclasses for different aesthetic dimensions.

### Mapping Class Hierarchy

```mermaid
classDiagram
    class SemanticMapping {
        <<abstract>>
        +plotter: VectorPlotter
        +map_type: str
        +levels: list
        +lookup_table: dict
        +__init__(plotter)
        +__call__(key)
        +_lookup_single(key)
        +_check_list_length(levels, values, variable)
    }
    
    class HueMapping {
        +palette: str or dict or list
        +cmap: Colormap
        +norm: Normalize
        +saturation: float
        +infer_map_type(palette, norm, input_format, var_type)
        +categorical_mapping(data, palette, order)
        +numeric_mapping(data, palette, norm)
        +_lookup_single(key)
    }
    
    class SizeMapping {
        +sizes: tuple or dict or list
        +size_range: tuple
        +norm: Normalize
        +infer_map_type(norm, sizes, var_type)
        +categorical_mapping(data, sizes, order)
        +numeric_mapping(data, sizes, norm)
    }
    
    class StyleMapping {
        +markers: dict or list
        +dashes: dict or list
        +paths: dict
        +categorical_mapping(data, markers, dashes, order)
    }
    
    SemanticMapping <|-- HueMapping
    SemanticMapping <|-- SizeMapping
    SemanticMapping <|-- StyleMapping
```

Sources: [seaborn/_base.py:29-86](), [seaborn/_base.py:88-296](), [seaborn/_base.py:298-478](), [seaborn/_base.py:480-543]()

### Mapping Lifecycle

The following table describes how mapping objects are created and used:

| Stage | Action | Example Code |
|-------|--------|--------------|
| **Creation** | `VectorPlotter` instantiates mapping based on variable presence | `self._hue_map = HueMapping(self)` |
| **Configuration** | User parameters passed to mapping methods | `p.map_hue(palette="viridis", order=["a", "b"])` |
| **Type Inference** | Mapping determines if data is numeric or categorical | `map_type = self.infer_map_type(...)` |
| **Level Detection** | Unique values extracted and ordered | `levels = categorical_order(data, order)` |
| **Lookup Table** | Data values mapped to visual properties | `lookup_table = dict(zip(levels, colors))` |
| **Application** | Mapping called to convert data to visual values | `colors = self._hue_map(data["hue"])` |

For detailed information on each mapping type, see [Semantic Mapping System](#6.3).

Sources: [seaborn/_base.py:545-700](), [tests/test_base.py:47-319]()

## Categorical Ordering

The `categorical_order()` function ([seaborn/_core/rules.py:145-173]()) provides consistent ordering for categorical variables. This function is used throughout Seaborn to ensure that categorical data appears in a predictable order.

**Ordering logic:**

1. If `order` parameter provided: Use that order
2. If pandas Categorical with defined categories: Use category order
3. If numeric data: Sort numerically
4. Otherwise: Use order of appearance (after removing nulls)

**Usage example:**

```python
# In VectorPlotter.assign_variables()
if var_type == "categorical":
    levels = categorical_order(data[col], order)
```

Sources: [seaborn/_core/rules.py:145-173](), [seaborn/_base.py:220-252](), [tests/_core/test_rules.py:77-112]()

## Scale System Integration

The Scale system ([seaborn/_core/scales.py]()) works closely with the semantic mapping system to transform data into visual coordinates. While semantic mappings handle color, size, and style, scales handle the `x` and `y` coordinate transformations.

### Scale and Mapping Interaction

```mermaid
flowchart LR
    subgraph "Input Data"
        x_data["x values"]
        y_data["y values"]
        hue_data["hue values"]
        size_data["size values"]
    end
    
    subgraph "Scale System"
        x_scale["Continuous/Nominal<br>x scale"]
        y_scale["Continuous/Nominal<br>y scale"]
    end
    
    subgraph "Semantic Mappings"
        hue_map["HueMapping"]
        size_map["SizeMapping"]
    end
    
    subgraph "Visual Output"
        x_coords["x coordinates"]
        y_coords["y coordinates"]
        colors["RGB colors"]
        sizes["Point sizes"]
    end
    
    x_data --> x_scale
    y_data --> y_scale
    hue_data --> hue_map
    size_data --> size_map
    
    x_scale --> x_coords
    y_scale --> y_coords
    hue_map --> colors
    size_map --> sizes
```

For detailed information on scales, see [Scale System](#6.2).

Sources: [seaborn/_core/scales.py](), [seaborn/_core/plot.py:946-953]()

## Compatibility Layer

The `_compat` module ([seaborn/_compat.py]()) handles differences across matplotlib versions, ensuring consistent behavior. Key compatibility functions include:

| Function | Purpose | Versions Handled |
|----------|---------|------------------|
| `norm_from_scale()` | Create Normalize object from Scale | All versions |
| `get_colormap()` | Access colormaps | < 3.6 vs >= 3.6 |
| `set_layout_engine()` | Configure layout engine | < 3.6 vs >= 3.6 |
| `get_layout_engine()` | Retrieve layout engine | < 3.6 vs >= 3.6 |
| `share_axis()` | Share axes post-creation | < 3.5 vs >= 3.5 |
| `get_legend_handles()` | Get legend handles | < 3.7 vs >= 3.7 |
| `get_converter()` | Get axis converter | < 3.10 vs >= 3.10 |

Sources: [seaborn/_compat.py:1-130]()

## Core Pipeline Architecture

The following table summarizes the key processing stages in Seaborn's internal pipeline:

| Stage | Description | Key Components |
|-------|-------------|----------------|
| Input Processing | Convert various input formats to a standardized internal representation | `PlotData` class |
| Type Detection | Determine appropriate variable types for visualization | `variable_type()`, `VarType` class |
| Data Transformation | Apply statistical transformations (aggregation, smoothing, etc.) | Bootstrap algorithms, utility functions |
| Scale Mapping | Map data values to visual properties | Color utilities, scale functions |
| Visual Encoding | Generate appropriate visual marks | Plotter classes |
| Output Rendering | Render final visualization through matplotlib | Matplotlib integration utilities |

Sources: [seaborn/_core/rules.py](), [tests/_core/test_data.py](), [seaborn/utils.py]()

## Testing Infrastructure

Seaborn maintains a robust testing infrastructure to ensure the reliability of its internal architecture:

```mermaid
flowchart TD
    subgraph "Test Fixtures"
        RNG["Random Number Generation<br>rng()"]
        DataFixtures["Data Fixtures<br>wide_df, long_df, etc."]
    end
    
    subgraph "Core Tests"
        RulesTests["Type System Tests<br>test_rules.py"]
        DataTests["Data Handling Tests<br>test_data.py"]
        AlgorithmTests["Algorithm Tests<br>test_algorithms.py"]
    end
    
    subgraph "Infrastructure"
        Setup["Test Setup<br>conftest.py"]
        CleanupFixture["Cleanup Fixture<br>close_figs()"]
    end
    
    Setup --> RNG
    Setup --> DataFixtures
    RNG --> RulesTests
    RNG --> DataTests
    RNG --> AlgorithmTests
    DataFixtures --> RulesTests
    DataFixtures --> DataTests
    DataFixtures --> AlgorithmTests
```

Sources: [tests/conftest.py](), [tests/_core/test_rules.py](), [tests/_core/test_data.py](), [tests/test_algorithms.py]()

## Design Principles

Seaborn's internal architecture is built on several key design principles:

1. **Type-driven visualization**: The system automatically detects data types and chooses appropriate visual representations.

2. **Flexible data input**: The architecture accepts various data formats and normalizes them for consistent processing.

3. **Statistical foundation**: Core statistical methods are built in for data transformation and uncertainty visualization.

4. **Separation of concerns**: Clear separation between data handling, statistical processing, and visual rendering.

5. **Extensibility**: Components are designed to be reusable and composable.

Sources: [seaborn/_core/rules.py](), [tests/_core/test_data.py](), [seaborn/utils.py]()

This architecture enables Seaborn to provide high-level, user-friendly plotting functions while maintaining the flexibility and power needed for sophisticated statistical visualizations.

---

# Page: VectorPlotter and Data Handling

# VectorPlotter and Data Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/heat_scatter.py](examples/heat_scatter.py)
- [seaborn/_base.py](seaborn/_base.py)
- [seaborn/relational.py](seaborn/relational.py)
- [tests/test_axisgrid.py](tests/test_axisgrid.py)
- [tests/test_base.py](tests/test_base.py)
- [tests/test_categorical.py](tests/test_categorical.py)
- [tests/test_relational.py](tests/test_relational.py)
- [tests/test_utils.py](tests/test_utils.py)

</details>



## Purpose and Scope

This page documents Seaborn's internal data handling infrastructure, focusing on the `VectorPlotter` base class, the `PlotData` system, variable assignment, wide vs. long-form data normalization, and type inference. These systems form the foundation for all axes-level and figure-level plotting functions, ensuring consistent and flexible data processing regardless of user input format.

For information about semantic mapping and scaling, see pages [6.2] and [6.3]. For statistical transformations, see [6.4].

Sources: [seaborn/_base.py:1-51910](), [seaborn/_core/data.py:1-320]()

## Overview: Data Handling in Seaborn

Seaborn's data handling system is responsible for:

- Accepting user data in various formats (DataFrame, dict, arrays, etc.)
- Assigning user-specified variables (e.g., `x`, `y`, `hue`) to columns or vectors
- Normalizing data into a consistent, long-form DataFrame
- Inferring variable types (numeric, categorical, datetime, boolean)
- Providing a unified interface for downstream plotting and semantic mapping

The core components are:

- `VectorPlotter` (base class for all plotters)
- `PlotData` (data normalization and storage)
- Variable assignment and type inference logic

### Diagram: Data Handling System and Code Entities

```mermaid
classDiagram
    class "VectorPlotter" {
        +plot_data: PlotData
        +variables: dict
        +var_types: dict
        +input_format: str
        +assign_variables()
        +map_hue()
        +map_size()
        +map_style()
    }
    class "PlotData" {
        +frame: DataFrame
        +names: dict
        +ids: dict
        +source_data
        +source_vars
        +__init__(data, variables)
        +join(data, variables)
    }
    class "variable_type()" {
        <<function>>
        Returns variable type
    }
    class "categorical_order()" {
        <<function>>
        Returns ordered levels
    }
    "VectorPlotter" --> "PlotData" : uses
    "VectorPlotter" --> "variable_type()" : uses
    "VectorPlotter" --> "categorical_order()" : uses
    "PlotData" --> "variable_type()" : uses
    "PlotData" --> "categorical_order()" : uses
```

Sources: [seaborn/_base.py:1-51910](), [seaborn/_core/data.py:1-320]()

## Core Type Definitions

Seaborn uses a set of type annotations to clarify the expected forms of data and variable specifications. These are defined in the typing module and used throughout the data handling and plotting code.

| Type Name      | Definition                                      | Purpose                                         |
|----------------|-------------------------------------------------|-------------------------------------------------|
| `ColumnName`   | str, bytes, date, datetime, etc.                | Valid column/index names in data sources         |
| `Vector`       | pandas.Series, pandas.Index, numpy.ndarray       | 1D columnar data                                |
| `VariableSpec` | ColumnName, Vector, or None                     | Plot variable specification (name or data)       |
| `DataSource`   | DataFrame, Mapping, or object with `__dataframe__` | User data input                                 |
| `PaletteSpec`  | str, list, dict, Colormap, or None              | Color palette specification                     |
| `Default`, `Deprecated` | Special sentinels                      | Mark parameter defaults and deprecated options   |

Sources: [seaborn/_core/typing.py:11-49]()

## Variable Type Inference

Seaborn uses the `variable_type()` function to classify each variable as one of: `"numeric"`, `"categorical"`, `"datetime"`, or `"boolean"`. This classification guides how variables are mapped to visual properties and how data is processed.

### Diagram: Variable Type Inference Logic

```mermaid
flowchart TD
    "InputVector"["Input Vector"] --> "IsCategorical"["Is Categorical Type?"]
    "IsCategorical" -- "Yes" --> "categorical"["VarType('categorical')"]
    "IsCategorical" -- "No" --> "IsAllNA"["Is All NA?"]
    "IsAllNA" -- "Yes" --> "numeric"["VarType('numeric')"]
    "IsAllNA" -- "No" --> "IsBoolean"["Is Boolean-like?"]
    "IsBoolean" -- "Yes, boolean_type='boolean'" --> "boolean"["VarType('boolean')"]
    "IsBoolean" -- "Yes, boolean_type='numeric'" --> "numeric"
    "IsBoolean" -- "Yes, boolean_type='categorical'" --> "categorical"
    "IsBoolean" -- "No" --> "IsNumeric"["Is Numeric?"]
    "IsNumeric" -- "Yes" --> "numeric"
    "IsNumeric" -- "No" --> "IsDatetime"["Is DateTime?"]
    "IsDatetime" -- "Yes" --> "datetime"["VarType('datetime')"]
    "IsDatetime" -- "No" --> "AllNumeric"["All Values Numeric?"]
    "AllNumeric" -- "Yes" --> "numeric"
    "AllNumeric" -- "No" --> "AllDatetime"["All Values DateTime?"]
    "AllDatetime" -- "Yes" --> "datetime"
    "AllDatetime" -- "No" --> "categorical"
```

- **numeric**: Continuous quantitative data
- **categorical**: Discrete qualitative data
- **datetime**: Temporal data
- **boolean**: Binary data

Sources: [seaborn/_core/rules.py:17-142]()

## Categorical Variable Ordering

The `categorical_order()` function determines the order of levels for categorical variables, which is important for axis and legend consistency.

Ordering rules:

1. Use explicit order if provided
2. Use pandas categorical order if present
3. For numeric data, sort values
4. Otherwise, use order of first appearance

Sources: [seaborn/_core/rules.py:145-173]()

## PlotData: Central Data Normalization

The `PlotData` class is responsible for transforming user data and variable specifications into a normalized, long-form DataFrame suitable for plotting. It is used by all plotter classes.

### Diagram: PlotData Structure and Assignment

```mermaid
classDiagram
    class "PlotData" {
        +frame: DataFrame
        +names: dict
        +ids: dict
        +source_data
        +source_vars
        +__init__(data, variables)
        +join(data, variables)
        +__contains__(key)
    }
    class "DataSource" {
        <<external>>
        DataFrame, Mapping, or __dataframe__ object
    }
    class "DataFrame" {
        <<pandas>>
    }
    "PlotData" --> "DataSource" : wraps
    "PlotData" --> "DataFrame" : contains
```

- `frame`: Normalized DataFrame with columns for each plot variable
- `names`: Maps plot variables to original column names
- `ids`: Unique identifiers for variables
- `source_data`: Original user data
- `source_vars`: Original variable specifications

Sources: [seaborn/_core/data.py:17-73]()

## Data Flow: From User Input to PlotData

Seaborn's data handling pipeline processes user input as follows:

1. User provides data (DataFrame, dict, arrays, etc.) and variable assignments (e.g., `x`, `y`, `hue`)
2. Data source is normalized (e.g., via `handle_data_source()`)
3. Variables are assigned and extracted using `_assign_variables()`
4. A `PlotData` object is created, containing the normalized data
5. PlotData is used by plotter classes for further processing and visualization

### Diagram: Data Assignment and Normalization Pipeline

```mermaid
flowchart TD
    "UserData"["User Data (DataFrame, dict, arrays)"] --> "handle_data_source()"
    "handle_data_source()" -->|"Normalized Data Source"| "assign_variables()"
    "UserVariables"["Variable Specifications (x, y, hue, ...)"] --> "assign_variables()"
    "assign_variables()" -->|"Extracted Variables"| "PlotData"
    "PlotData" -->|"Normalized DataFrame"| "VectorPlotter"
    "VectorPlotter" -->|"Downstream Plotting"| "Plotting Functions"
```

Sources: [seaborn/_core/data.py:127-267](), [seaborn/_base.py:1-51910]()

## Variable Assignment Logic

Variable assignment in Seaborn is flexible. Users can specify variables as:

- Column names in the data source
- Index level names
- Direct data vectors (arrays, Series, etc.)

The `_assign_variables()` method in `PlotData` implements this logic, extracting or converting data as needed. If a variable is a string, it is looked up in the data source; if it is a vector, it is used directly.

Sources: [seaborn/_core/data.py:127-267]()

## Data Source Handling

Seaborn supports multiple data source formats:

- pandas DataFrames
- Mappings (dictionaries)
- Objects implementing the DataFrame interchange protocol (pandas 1.5.0+)

The `handle_data_source()` function normalizes these sources into a consistent internal representation.

Sources: [seaborn/_core/data.py:270-320]()

## Data Joining and Layer Operations

The `join()` method of `PlotData` allows combining or updating datasets, supporting:

- Adding new variables
- Replacing existing variables
- Removing variables (by setting to None)
- Changing the data source

This enables layered plots where different elements can use different data or variable mappings.

Sources: [seaborn/_core/data.py:80-125]()

## Integration with Plotting Systems

The data handling system is tightly integrated with Seaborn's plotting infrastructure. All axes-level and figure-level plotting functions use the `VectorPlotter` base class (or its subclasses), which in turn uses `PlotData` for normalized data access.

### Diagram: Data Handling and Plotting Class Relationships

```mermaid
flowchart LR
    "UserInput"["User Data / Variable Specs"] --> "PlotData"
    "PlotData" --> "VectorPlotter"
    "VectorPlotter" --> "_RelationalPlotter"
    "VectorPlotter" --> "_CategoricalPlotter"
    "VectorPlotter" --> "_DistributionPlotter"
    "VectorPlotter" --> "SemanticMapping"
    "VectorPlotter" --> "Scale"
    "VectorPlotter" --> "Plotting Functions"
```

- Plot functions accept data and variable specifications
- These are converted to a `PlotData` object
- The `PlotData` object is passed to a plotter class (e.g., `VectorPlotter`)
- The plotter uses `variable_type()` and `categorical_order()` to determine visual encodings
- The plotter generates the visualization

Sources: [seaborn/_base.py:1-51910](), [seaborn/relational.py:10-983]()

## Advanced Feature: DataFrame Interchange Protocol

Seaborn supports the DataFrame interchange protocol (pandas 1.5.0+), allowing it to accept any object implementing the `__dataframe__` method (e.g., Polars, cuDF). The `convert_dataframe_to_pandas()` function handles this conversion, with error handling for unsupported cases.

Sources: [seaborn/_core/data.py:283-320]()

## Summary

Seaborn's data handling and type system provides a robust foundation for its visualization capabilities. By standardizing data processing, detecting variable types, and providing flexible variable assignment, it enables a user-friendly API that can handle diverse data inputs while maintaining consistent behavior across different plotting functions.

The core components—`PlotData`, `variable_type()`, and the type definitions—work together to bridge the gap between user-provided data and the requirements of the visualization system, ensuring that data is appropriately processed, transformed, and encoded visually.

---

# Page: Scale System

# Scale System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/whatsnew/v0.12.2.rst](doc/whatsnew/v0.12.2.rst)
- [seaborn/_compat.py](seaborn/_compat.py)
- [seaborn/_core/plot.py](seaborn/_core/plot.py)
- [seaborn/_core/scales.py](seaborn/_core/scales.py)
- [seaborn/_core/subplots.py](seaborn/_core/subplots.py)
- [tests/_core/test_plot.py](tests/_core/test_plot.py)
- [tests/_core/test_scales.py](tests/_core/test_scales.py)
- [tests/test_distributions.py](tests/test_distributions.py)

</details>



## Purpose and Scope

This document describes the **Scale System** in Seaborn, which is responsible for mapping data values to visual properties (such as position, color, size, etc.) in both the function and object-oriented plotting interfaces. The Scale System provides a unified abstraction for handling different data types (continuous, categorical, boolean, temporal) and for applying mathematical transformations, normalization, and property-specific mappings.

This page covers:

- The `Scale` class hierarchy and its main subclasses (`Continuous`, `Nominal`, `Boolean`, `Temporal`)
- The role of `PseudoAxis` and its integration with matplotlib axes
- How scales are configured, inferred, and used in the plotting pipeline
- The relationship between scales and visual property resolution

For information about how data is handled and normalized before scaling, see [VectorPlotter and Data Handling](#6.1). For details on how semantic mappings (e.g., hue, size, style) are managed, see [Semantic Mapping System](#6.3).

---

## Overview: The Role of the Scale System

The Scale System is a foundational component in Seaborn's plotting architecture. Its main responsibilities are:

- Mapping raw data values to the appropriate visual property domain (e.g., mapping categories to axis positions, numbers to colors, dates to axis ticks)
- Applying mathematical or functional transformations (e.g., log, sqrt, power)
- Providing tick and label configuration for axes and legends
- Integrating with matplotlib's scale, locator, and formatter infrastructure

The Scale System is used in both the function-based and object-oriented APIs, but is most explicit and extensible in the objects interface.

**Sources:**  
[seaborn/_core/scales.py:1-804]()  
[seaborn/_core/plot.py:30, 703-729]()  
[tests/_core/test_scales.py:31-804]()  

---

## Diagram: Scale System in the Plotting Pipeline

**Title:** "Scale System Integration in Plot Compilation"

```mermaid
flowchart TD
    subgraph "Plot Specification"
        Plot["Plot (seaborn._core.plot.Plot)"]
        Layer["Layer (dict with 'vars', 'mark', etc.)"]
    end
    subgraph "Data Handling"
        PlotData["PlotData"]
    end
    subgraph "Scale System"
        Scale["Scale (seaborn._core.scales.Scale)"]
        Continuous["Continuous"]
        Nominal["Nominal"]
        Boolean["Boolean"]
        Temporal["Temporal"]
        PseudoAxis["PseudoAxis"]
    end
    subgraph "Rendering"
        MatplotlibAxis["matplotlib.axis.Axis"]
        Property["Property (e.g., Color, Coordinate)"]
    end

    Plot -->|".add()"| Layer
    Plot -->|"_data"| PlotData
    Layer -->|"'vars'"| Scale
    Scale -->|"_setup()"| PseudoAxis
    Scale -->|"_setup()"| Property
    Scale -->|"_matplotlib_scale"| MatplotlibAxis
    Scale -->|"_pipeline"| Property
    Scale -->|"_finalize()"| MatplotlibAxis
    Scale -->|subclass| Continuous
    Scale -->|subclass| Nominal
    Scale -->|subclass| Boolean
    Scale -->|subclass| Temporal
```

**Sources:**  
[seaborn/_core/plot.py:30, 703-729]()  
[seaborn/_core/scales.py:1-804]()  

---

## Scale Class Hierarchy

The core of the system is the abstract `Scale` class, which defines the interface for all scale types. The main subclasses are:

| Class         | Description                                                                                  |
|---------------|---------------------------------------------------------------------------------------------|
| `Continuous`  | Maps numeric data to a continuous domain, supports transforms (log, sqrt, power, etc.)      |
| `Nominal`     | Maps categorical data to discrete positions or property values                              |
| `Boolean`     | Specialized for boolean data, mapping `True`/`False` to positions or property values        |
| `Temporal`    | Handles datetime-like data, mapping to axis positions and supporting date tick locators      |

Each subclass implements methods for:

- Setting up the scale for a given data series and property (`_setup`)
- Configuring tick and label behavior (`tick`, `label`)
- Providing a mapping pipeline for transforming data (`__call__`)
- Integrating with matplotlib's scale and axis system

**Sources:**  
[seaborn/_core/scales.py:55-804]()  
[tests/_core/test_scales.py:31-804]()  

---

## Diagram: Scale Class Hierarchy and Code Entities

**Title:** "Scale Class Hierarchy and Key Methods"

```mermaid
classDiagram
    class Scale {
        +__call__(data)
        +_setup(data, prop, axis)
        +_finalize(p, axis)
        +tick()
        +label()
        +_get_locators()
        +_get_formatter()
        +_get_scale()
        +_pipeline
        +_matplotlib_scale
    }
    class Continuous {
        +tick(locator, at, upto, count, every, between, minor)
        +label(formatter, like, base, unit)
        +_get_transform()
    }
    class Nominal {
        +tick(locator)
        +label(formatter)
    }
    class Boolean {
        +tick(locator)
        +label(formatter)
    }
    class Temporal {
        +tick(locator, upto)
        +label(formatter, concise)
    }
    class PseudoAxis

    Scale <|-- Continuous
    Scale <|-- Nominal
    Scale <|-- Boolean
    Scale <|-- Temporal
    Scale ..> PseudoAxis : uses
```

**Sources:**  
[seaborn/_core/scales.py:55-804]()  

---

## Scale Setup and Inference

### Automatic Scale Inference

When a plot is specified, Seaborn infers the appropriate scale type for each variable based on the data type:

- Numeric data → `Continuous`
- String or category data → `Nominal`
- Boolean data → `Boolean`
- Datetime-like data → `Temporal`

Users can override the inferred scale by explicitly passing a scale object or a recognized string (e.g., `"log"`, `"viridis"`) to the `scale()` method in the objects interface.

**Example:**

```python
Plot(x=[1, 10, 100]).scale(x="log")
Plot(y=["a", "b", "c"]).scale(y=Nominal(order=["c", "a", "b"]))
```

**Sources:**  
[seaborn/_core/plot.py:703-729]()  
[tests/_core/test_plot.py:339-417]()  

---

### Scale Setup Process

The setup process for a scale involves:

1. **Initialization:** The scale is created or inferred for a variable.
2. **Pipeline Construction:** A sequence of transformation functions is assembled (`_pipeline`), including unit conversion, mathematical transforms, normalization, and property-specific mapping.
3. **Matplotlib Integration:** A matplotlib scale object is created and attached to the axis (or a `PseudoAxis` if not yet rendering).
4. **Legend and Tick Configuration:** The scale prepares legend entries and tick/label formatters as needed.

**Sources:**  
[seaborn/_core/scales.py:55-804]()  
[tests/_core/test_scales.py:31-804]()  

---

## PseudoAxis: Decoupling from Matplotlib Axes

The `PseudoAxis` class is used to allow scale setup and data transformation before a real matplotlib axis exists. It mimics the interface of a matplotlib axis for unit conversion and tick/label management, enabling the scale system to be used in a backend-agnostic way during plot specification and compilation.

**Sources:**  
[seaborn/_core/scales.py:55-804]()  
[tests/_core/test_scales.py:17-804]()  

---

## Scale Configuration: Ticks and Labels

Each scale subclass provides methods for configuring tick locations and label formatting:

- `tick()`: Accepts parameters for controlling tick placement (e.g., `at`, `count`, `every`, `locator`)
- `label()`: Accepts parameters for controlling label formatting (e.g., `formatter`, `like`, `base`, `unit`)

These methods return a new scale instance with the updated configuration, supporting a functional, chainable API.

**Example Table: Tick and Label Options**

| Scale Type   | Tick Options (examples)         | Label Options (examples)         |
|--------------|---------------------------------|----------------------------------|
| Continuous   | `at`, `count`, `every`, `minor` | `formatter`, `like`, `base`, `unit` |
| Nominal      | `locator`                       | `formatter`                      |
| Boolean      | `locator`                       | `formatter`                      |
| Temporal     | `locator`, `upto`               | `formatter`, `concise`           |

**Sources:**  
[seaborn/_core/scales.py:338-381, 539-606, 220-229, 359-380, 653-680]()  
[tests/_core/test_scales.py:138-315, 651-681]()  

---

## Scale Application: Data Transformation Pipeline

The core of each scale is its `__call__` method, which applies a pipeline of transformations to the input data. This pipeline may include:

- Unit conversion (e.g., category to index, date to ordinal)
- Mathematical transformation (e.g., log, sqrt, power)
- Normalization (for color/size mapping)
- Property-specific mapping (e.g., mapping to color palette, size range)

This design allows scales to be used both for axis coordinates and for mapping data to visual properties such as color, size, or marker.

**Sources:**  
[seaborn/_core/scales.py:115-135, 316-318, 457-461]()  
[tests/_core/test_scales.py:52-137, 336-507]()  

---

## Legend and Axis Finalization

After artists are added to the plot, the scale's `_finalize()` method is called to perform any necessary axis tweaks, such as:

- Adjusting axis limits for categorical or boolean axes
- Disabling grid lines for nominal axes
- Ensuring correct tick and label order

This ensures that the visual representation matches the intended mapping from data to visual space.

**Sources:**  
[seaborn/_core/scales.py:111-114, 202-219, 324-336]()  
[tests/_core/test_scales.py:574-804]()  

---

## Diagram: Scale System and Property Resolution

**Title:** "Scale and Property Interaction in Data-to-Visual Mapping"

```mermaid
flowchart LR
    Data["Series (data)"] --> Scale["Scale.__call__()"]
    Scale -->|"_pipeline"| Property["Property.get_mapping()"]
    Scale -->|"_matplotlib_scale"| Axis["matplotlib.axis.Axis"]
    Property -->|mapping| Visual["Visual Property (e.g., color, size, position)"]
```

**Sources:**  
[seaborn/_core/scales.py:55-804]()  
[seaborn/_core/plot.py:703-729]()  

---

## Summary Table: Scale Subclasses and Use Cases

| Scale Class   | Data Type         | Typical Use Cases                | Example Configuration         |
|---------------|-------------------|----------------------------------|------------------------------|
| `Continuous`  | float, int        | Numeric axes, color gradients    | `Continuous(trans="log")`    |
| `Nominal`     | str, category     | Categorical axes, color palettes | `Nominal(order=["a","b"])`   |
| `Boolean`     | bool              | True/False axes, binary color    | `Boolean()`                  |
| `Temporal`    | datetime, period  | Date/time axes, time color maps  | `Temporal().tick(upto=5)`    |

**Sources:**  
[seaborn/_core/scales.py:148-804]()  
[tests/_core/test_scales.py:31-804]()  

---

## References

- [seaborn/_core/scales.py]()
- [seaborn/_core/plot.py]()
- [tests/_core/test_scales.py]()
- [tests/_core/test_plot.py]()

---

This document provides a technical overview of the Scale System in Seaborn, focusing on its class structure, configuration, and integration with the plotting pipeline. For further details on related systems, see the links at the top of this page.

---

# Page: Semantic Mapping System

# Semantic Mapping System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/heat_scatter.py](examples/heat_scatter.py)
- [seaborn/_base.py](seaborn/_base.py)
- [tests/test_axisgrid.py](tests/test_axisgrid.py)
- [tests/test_base.py](tests/test_base.py)
- [tests/test_categorical.py](tests/test_categorical.py)
- [tests/test_relational.py](tests/test_relational.py)
- [tests/test_utils.py](tests/test_utils.py)

</details>



## Purpose and Scope

This document describes the **Semantic Mapping System** in Seaborn, which is responsible for translating data values into visual attributes (such as color, size, and style) in plots. The system is implemented through a set of classes that map the "semantics" of data variables (e.g., `hue`, `size`, `style`) to corresponding artist properties in matplotlib.

This page covers:
- The architecture and responsibilities of the semantic mapping classes.
- How semantic mappings are constructed and used in the plotting pipeline.
- The relationship between semantic mapping and other internal systems.

**Related topics:**
- For data normalization and variable assignment, see [VectorPlotter and Data Handling](#6.1).
- For the scale system (mapping data to property ranges), see [Scale System](#6.2).
- For the overall internal architecture, see [Internal Architecture](#6).

---

## System Overview

The Semantic Mapping System is a core part of Seaborn's internal architecture. It is responsible for converting the values of semantic variables (such as `hue`, `size`, and `style`) into concrete visual attributes that matplotlib can use to render plots.

### Key Responsibilities

- **Identify unique levels** of each semantic variable in the data.
- **Map each level** to a visual attribute (e.g., a color, a marker, a line style, or a size).
- **Support both categorical and continuous mappings**, including normalization and palette/colormap selection.
- **Provide lookup functionality** for mapping data values to their corresponding visual attributes during plot rendering.

### Main Classes

| Class Name         | Purpose                                                      |
|--------------------|-------------------------------------------------------------|
| `SemanticMapping`  | Base class for all semantic mappings.                       |
| `HueMapping`       | Maps data values to colors (categorical or continuous).     |
| `SizeMapping`      | Maps data values to sizes (categorical or continuous).      |
| `StyleMapping`     | Maps data values to markers and/or line dashes (categorical).|

All of these classes are defined in [seaborn/_base.py:29-612]().

---

## System Architecture

### Diagram: Semantic Mapping Classes and Their Relationships

```mermaid
classDiagram
    class "SemanticMapping" {
        <<abstract>>
        +map_type
        +levels
        +lookup_table
        +__call__()
        +_lookup_single()
    }
    class "HueMapping" {
        +palette
        +norm
        +cmap
        +categorical_mapping()
        +numeric_mapping()
        +infer_map_type()
    }
    class "SizeMapping" {
        +sizes
        +norm
        +size_range
        +categorical_mapping()
        +numeric_mapping()
        +infer_map_type()
    }
    class "StyleMapping" {
        +markers
        +dashes
        +_map_attributes()
    }
    "HueMapping" --|> "SemanticMapping"
    "SizeMapping" --|> "SemanticMapping"
    "StyleMapping" --|> "SemanticMapping"
```
**Sources:**  
[seaborn/_base.py:29-612]()

---

## Data Flow and Integration

### Diagram: Data Flow from Data Variables to Visual Attributes

```mermaid
flowchart TD
    "VectorPlotter"["VectorPlotter (data normalization)"]
    "plot_data"["plot_data (normalized data)"]
    "map_hue"["map_hue()"]
    "map_size"["map_size()"]
    "map_style"["map_style()"]
    "HueMapping"["HueMapping"]
    "SizeMapping"["SizeMapping"]
    "StyleMapping"["StyleMapping"]
    "lookup_table"["lookup_table (data value → attribute)"]
    "matplotlib_artist"["matplotlib artist (e.g., color, marker, size)"]

    "VectorPlotter" --> "plot_data"
    "plot_data" --> "map_hue"
    "plot_data" --> "map_size"
    "plot_data" --> "map_style"
    "map_hue" --> "HueMapping"
    "map_size" --> "SizeMapping"
    "map_style" --> "StyleMapping"
    "HueMapping" --> "lookup_table"
    "SizeMapping" --> "lookup_table"
    "StyleMapping" --> "lookup_table"
    "lookup_table" --> "matplotlib_artist"
```
**Sources:**  
[seaborn/_base.py:616-862](), [seaborn/_base.py:29-612]()

---

## Detailed Class Descriptions

### 1. `SemanticMapping` (Base Class)

- **Role:** Abstract base for all semantic mapping classes.
- **Key attributes:**
  - `map_type`: Indicates mapping type (`"categorical"`, `"numeric"`, or `"datetime"`).
  - `levels`: Ordered list of unique data values.
  - `lookup_table`: Dictionary mapping data values to visual attributes.
- **Key methods:**
  - `__call__(key)`: Returns the mapped attribute(s) for a data value or list of values.
  - `_lookup_single(key)`: Internal method for single-value lookup.
  - `_check_list_length(levels, values, variable)`: Ensures provided attribute lists match the number of levels.

**Sources:**  
[seaborn/_base.py:29-87]()

---

### 2. `HueMapping`

- **Role:** Maps data values to colors.
- **Supports:**
  - Categorical mapping (discrete palette).
  - Numeric mapping (continuous colormap, normalization).
  - Datetime mapping (currently treated as categorical).
- **Key attributes:**
  - `palette`: Color palette or colormap.
  - `norm`: Normalization object for numeric mapping.
  - `cmap`: Colormap object for numeric mapping.
- **Key methods:**
  - `categorical_mapping(data, palette, order)`: Assigns colors to categorical levels.
  - `numeric_mapping(data, palette, norm)`: Assigns colors to numeric values using normalization and colormap.
  - `infer_map_type(palette, norm, input_format, var_type)`: Determines mapping type.

**Sources:**  
[seaborn/_base.py:88-297]()

---

### 3. `SizeMapping`

- **Role:** Maps data values to sizes (e.g., marker size, line width).
- **Supports:**
  - Categorical mapping (discrete size values).
  - Numeric mapping (continuous size range, normalization).
  - Datetime mapping (currently treated as categorical).
- **Key attributes:**
  - `sizes`: List, dict, or tuple specifying size values or range.
  - `norm`: Normalization object for numeric mapping.
  - `size_range`: Tuple specifying min/max size.
- **Key methods:**
  - `categorical_mapping(data, sizes, order)`: Assigns sizes to categorical levels.
  - `numeric_mapping(data, sizes, norm)`: Assigns sizes to numeric values using normalization.
  - `infer_map_type(norm, sizes, var_type)`: Determines mapping type.

**Sources:**  
[seaborn/_base.py:298-517]()

---

### 4. `StyleMapping`

- **Role:** Maps data values to marker styles and/or line dashes.
- **Supports:** Only categorical mapping.
- **Key attributes:**
  - `markers`: Marker styles for each level.
  - `dashes`: Line dash patterns for each level.
- **Key methods:**
  - `_map_attributes(arg, levels, defaults, attr)`: Handles mapping of style attributes.
  - `_lookup_single(key, attr=None)`: Returns marker/dash/path for a given value.

**Sources:**  
[seaborn/_base.py:519-612]()

---

## Usage in the Plotting Pipeline

Semantic mappings are constructed and used by the `VectorPlotter` class and its subclasses, which are the backbone of Seaborn's plotting functions. When a user specifies a semantic variable (e.g., `hue="species"`), the corresponding mapping class is instantiated and used to translate each data value into a visual property.

### Example: How `HueMapping` is Used

1. The user calls a plotting function with `hue="species"`.
2. The `VectorPlotter` assigns variables and normalizes the data.
3. The `map_hue()` method creates a `HueMapping` instance.
4. The `HueMapping` instance builds a lookup table from unique species to colors.
5. During rendering, each data point's species value is mapped to its color using the lookup table.

**Sources:**  
[seaborn/_base.py:616-862](), [seaborn/_base.py:29-612]()

---

## Supported Mapping Types

| Mapping Type   | Supported By      | Description                                                                 |
|----------------|-------------------|-----------------------------------------------------------------------------|
| Categorical    | All mappings      | Each unique data value is mapped to a distinct attribute.                   |
| Numeric        | Hue, Size         | Data values are normalized and mapped to a continuous range (colormap/size).|
| Datetime       | Hue, Size         | Currently treated as categorical.                                           |

**Sources:**  
[seaborn/_base.py:88-297](), [seaborn/_base.py:298-517](), [seaborn/_base.py:519-612]()

---

## Error Handling and Input Validation

- If a palette or size list is too short or too long for the number of levels, a warning is issued and the list is cycled or truncated.
- If a dict palette or size mapping is missing keys for some levels, a `ValueError` is raised.
- If a mixture of filled and unfilled markers is provided to `StyleMapping`, a `ValueError` is raised.
- If an unsupported type is provided for a mapping argument, a `ValueError` is raised.

**Sources:**  
[seaborn/_base.py:52-75](), [seaborn/_base.py:220-253](), [seaborn/_base.py:381-438](), [seaborn/_base.py:591-610]()

---

## Bridging Natural Language and Code Entities

### Diagram: Mapping User Arguments to Code Entities

```mermaid
graph TD
    "User_hue_argument"["User 'hue' argument"]
    "User_size_argument"["User 'size' argument"]
    "User_style_argument"["User 'style' argument"]
    "VectorPlotter.map_hue()"["VectorPlotter.map_hue()"]
    "VectorPlotter.map_size()"["VectorPlotter.map_size()"]
    "VectorPlotter.map_style()"["VectorPlotter.map_style()"]
    "HueMapping.__init__"["HueMapping.__init__"]
    "SizeMapping.__init__"["SizeMapping.__init__"]
    "StyleMapping.__init__"["StyleMapping.__init__"]

    "User_hue_argument" --> "VectorPlotter.map_hue()"
    "User_size_argument" --> "VectorPlotter.map_size()"
    "User_style_argument" --> "VectorPlotter.map_style()"
    "VectorPlotter.map_hue()" --> "HueMapping.__init__"
    "VectorPlotter.map_size()" --> "SizeMapping.__init__"
    "VectorPlotter.map_style()" --> "StyleMapping.__init__"
```
**Sources:**  
[seaborn/_base.py:616-862](), [seaborn/_base.py:88-297](), [seaborn/_base.py:298-517](), [seaborn/_base.py:519-612]()

---

### Diagram: Lookup Table Construction and Usage

```mermaid
sequenceDiagram
    participant "User" as "User"
    participant "VectorPlotter" as "VectorPlotter"
    participant "HueMapping" as "HueMapping"
    participant "matplotlib_artist" as "matplotlib artist"

    "User"->>"VectorPlotter": specifies hue="species"
    "VectorPlotter"->>"HueMapping": map_hue(palette, order, norm)
    "HueMapping"->>"HueMapping": build lookup_table (species → color)
    "VectorPlotter"->>"HueMapping": __call__(species_value)
    "HueMapping"->>"matplotlib_artist": returns color
```
**Sources:**  
[seaborn/_base.py:616-862](), [seaborn/_base.py:88-297]()

---

## Summary

The Semantic Mapping System in Seaborn provides a robust and extensible mechanism for translating data semantics into visual attributes. By encapsulating the logic for mapping data values to colors, sizes, and styles, it enables flexible, consistent, and user-friendly control over plot appearance across the library.

**For further details on related systems, see:**
- [VectorPlotter and Data Handling](#6.1)
- [Scale System](#6.2)
- [Internal Architecture](#6)

---

**Sources for this page:**  
[seaborn/_base.py:29-612]()  
[seaborn/_base.py:616-862]()  
[tests/test_base.py]()  
[tests/test_relational.py]()  
[tests/test_categorical.py]()  
[tests/test_axisgrid.py]()  
[tests/test_utils.py]()

---

# Page: Statistical Algorithms

# Statistical Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [seaborn/_stats/regression.py](seaborn/_stats/regression.py)
- [seaborn/algorithms.py](seaborn/algorithms.py)
- [tests/_stats/test_regression.py](tests/_stats/test_regression.py)

</details>



This document details the statistical algorithms and computation routines that underpin Seaborn's plotting systems. These algorithms are responsible for transforming raw data into statistically meaningful summaries, estimates, and fits that are visualized in Seaborn plots. For information about data normalization and semantic mapping prior to statistical transformation, see [6.1] and [6.3].

## Overview of Statistical Algorithms in Seaborn

Seaborn's statistical algorithms are implemented as a combination of standalone functions (notably in `seaborn/algorithms.py`) and as `Stat` classes (primarily in the objects interface, e.g., `seaborn._stats.regression.PolyFit`). These algorithms are invoked by plotting functions to perform tasks such as bootstrapping, regression fitting, and error bar computation.

### Diagram: Statistical Algorithm Flow and Code Entities

```mermaid
flowchart TD
    "InputData"["Input Data (array, DataFrame)"] --> "StatisticalFunction"["Statistical Function<br/>(e.g., bootstrap, PolyFit)"]
    "StatisticalFunction" --> "TransformedData"["Transformed Data"]
    "TransformedData" --> "PlottingFunction"["Plotting Function<br/>(e.g., scatterplot, regplot)"]

    subgraph "Code Entities"
        "bootstrap[seaborn/algorithms.py]"["bootstrap (seaborn/algorithms.py)"]
        "PolyFit[seaborn/_stats/regression.py]"["PolyFit (seaborn/_stats/regression.py)"]
    end

    "StatisticalFunction" --> "bootstrap[seaborn/algorithms.py]"
    "StatisticalFunction" --> "PolyFit[seaborn/_stats/regression.py]"
```

Sources: [seaborn/algorithms.py:1-121](), [seaborn/_stats/regression.py:1-51]()

## Kernel Density Estimation (KDE)

Kernel Density Estimation provides a smoothed representation of the distribution of a dataset. Seaborn implements both univariate and bivariate KDE with customizable bandwidth and evaluation grid parameters.

```mermaid
classDiagram
    class KDE {
        +bw_method
        +bw_adjust
        +gridsize
        +cut
        +clip
        +cumulative
        +support
        +__init__(bw_method, bw_adjust, gridsize, cut, clip, cumulative)
        +_define_support_grid(x, bw, cut, clip, gridsize)
        +_define_support_univariate(x, weights)
        +_define_support_bivariate(x1, x2, weights)
        +define_support(x1, x2, weights, cache)
        +_fit(fit_data, weights)
        +_eval_univariate(x, weights)
        +_eval_bivariate(x1, x2, weights)
        +__call__(x1, x2, weights)
    }
```

The KDE class:
- Accepts parameters to control bandwidth selection, adjustment, grid size, and other aspects of the density estimation
- Defines a support grid for evaluation
- Fits the KDE model using scipy's `gaussian_kde` or a fallback implementation
- Evaluates the density on the grid
- Can compute both regular and cumulative distributions

For univariate KDE, the class outputs a tuple of `(density, support)`, where `density` contains the PDF values and `support` contains the x-coordinates. For bivariate KDE, it returns a tuple of `(density, (xx, yy))`, where `density` is a 2D array and `xx`, `yy` are the coordinates.

Sources: [seaborn/_statistics.py:42-195]()

## Histogram

The Histogram class computes binned distributions of data with various normalization options. It supports both univariate and bivariate histograms.

```mermaid
classDiagram
    class Histogram {
        +stat
        +bins
        +binwidth
        +binrange
        +discrete
        +cumulative
        +bin_kws
        +__init__(stat, bins, binwidth, binrange, discrete, cumulative)
        +_define_bin_edges(x, weights, bins, binwidth, binrange, discrete)
        +define_bin_params(x1, x2, weights, cache)
        +_eval_bivariate(x1, x2, weights)
        +_eval_univariate(x, weights)
        +__call__(x1, x2, weights)
    }
```

Key features of the Histogram class:
- Flexible bin specification through various parameters (bins, binwidth, binrange)
- Support for different statistics (count, frequency, density, probability, percent)
- Options for discrete data and cumulative distributions
- Returns bin heights and edges for visualization

The stat parameter controls the normalization:
- `count`: raw counts in each bin
- `frequency`: counts divided by bin width
- `density`: normalized such that the total area equals 1
- `probability`/`proportion`: normalized such that heights sum to 1
- `percent`: normalized such that heights sum to 100

Sources: [seaborn/_statistics.py:198-399]()

## Empirical Cumulative Distribution Function (ECDF)

The ECDF class computes the empirical cumulative distribution function, showing the proportion of observations below each data point.

```mermaid
classDiagram
    class ECDF {
        +stat
        +complementary
        +__init__(stat, complementary)
        +_eval_bivariate(x1, x2, weights)
        +_eval_univariate(x, weights)
        +__call__(x1, x2, weights)
    }
```

The ECDF class:
- Supports different statistics (count, proportion, percent)
- Can compute the complementary CDF (1 - CDF)
- Currently only implements univariate ECDF
- Returns the cumulative statistic and corresponding data values

Sources: [seaborn/_statistics.py:402-454](), [doc/_docstrings/ecdfplot.ipynb:1-113]()

## Aggregation with Error Bars

Seaborn provides classes for data aggregation with error bar calculation, which are crucial for statistical visualizations like bar plots with confidence intervals.

```mermaid
flowchart TD
    data["Input Data"] --> est["Estimate<br>mean, median, etc."]
    est --> err["Error Bars<br>ci, pi, se, sd"]
    
    subgraph "ErrorBar Methods"
        ci["ci<br>Bootstrap confidence intervals"]
        pi["pi<br>Percentile intervals"]
        se["se<br>Standard error"]
        sd["sd<br>Standard deviation"]
    end
    
    err --> ci
    err --> pi
    err --> se
    err --> sd
    
    subgraph "Aggregator Classes"
        EstAgg["EstimateAggregator<br>Regular aggregation"]
        WgtAgg["WeightedAggregator<br>Weighted aggregation"]
    end
    
    est --> EstAgg
    est --> WgtAgg
    
    ci --> bootstrap["Bootstrap<br>Resampling"]
```

### EstimateAggregator

The `EstimateAggregator` class computes an estimate (like mean, median) and optional error bars:

```mermaid
classDiagram
    class EstimateAggregator {
        +estimator
        +error_method
        +error_level
        +boot_kws
        +__init__(estimator, errorbar, **boot_kws)
        +__call__(data, var)
    }
```

Key features:
- Supports various estimator functions (mean, median, etc.)
- Provides different error bar methods:
  - `sd`: standard deviation
  - `se`: standard error
  - `pi`: percentile interval
  - `ci`: bootstrap confidence interval
- Integrates with the bootstrap function for confidence intervals
- Returns a pandas Series with the estimate and error bounds

Sources: [seaborn/_statistics.py:457-520](), [seaborn/_stats/aggregation.py:55-122]()

### WeightedAggregator

The `WeightedAggregator` extends the aggregation functionality to handle weighted data:

```mermaid
classDiagram
    class WeightedAggregator {
        +estimator
        +error_method
        +error_level
        +boot_kws
        +__init__(estimator, errorbar, **boot_kws)
        +__call__(data, var)
    }
```

Currently, `WeightedAggregator` only supports:
- Mean as the estimator
- Bootstrap confidence intervals (`ci`) for error bars
- Takes weights from a "weight" column in the input data

Sources: [seaborn/_statistics.py:523-576](), [seaborn/_stats/aggregation.py:123-131]()

## Letter Values for Boxplot Visualization

The `LetterValues` class computes quantiles of a distribution to determine box edges for enhanced boxplots:

```mermaid
classDiagram
    class LetterValues {
        +k_depth
        +outlier_prop
        +trust_alpha
        +__init__(k_depth, outlier_prop, trust_alpha)
        +_compute_k(n)
        +__call__(x)
    }
```

This class:
- Implements "letter value" plots based on Hadley Wickham's paper
- Computes percentiles based on different stopping rules:
  - `tukey`: Similar to conventional boxplots
  - `proportion`: Shows approx. `outlier_prop` outliers
  - `trustworthy`: Uses `trust_alpha` confidence threshold
  - `full`: Extends to 100% of the data
- Returns a dictionary with levels, percentiles, values, fliers, and median

Sources: [seaborn/_statistics.py:579-660]()

## Bootstrap Resampling

The `bootstrap` function in `seaborn/algorithms.py` is a core statistical routine used throughout Seaborn for statistical inference, especially for computing confidence intervals and error bars.

### Key Features

- **Resampling**: Performs bootstrap resampling with replacement on one or more input arrays.
- **Custom Aggregation**: Applies a user-specified function (e.g., mean, median, or custom) to each resample.
- **Units-based Resampling**: Supports hierarchical resampling by units (e.g., clusters or subjects) via the `units` argument.
- **NaN Handling**: Automatically uses nan-aware versions of functions if missing data is detected.
- **Random Seed Control**: Accepts a variety of random seed types for reproducibility.
- **Flexible API**: Accepts both positional and keyword arguments for configuration.

### Diagram: `bootstrap` Function Workflow

```mermaid
flowchart TD
    "InputArrays"["Input Arrays"] --> "CheckLengths"["Check Array Lengths"]
    "CheckLengths" --> "InitRNG"["Initialize RNG (seed)"]
    "InitRNG" --> "ResampleLoop"["Resample Loop (n_boot)"]
    "ResampleLoop" --> "ResampleData"["Resample Data (with/without units)"]
    "ResampleData" --> "ApplyFunc"["Apply Function (mean/median/custom)"]
    "ApplyFunc" --> "CollectResults"["Collect Results"]
    "CollectResults" --> "ReturnArray"["Return Bootstrapped Array"]

    subgraph "Special Cases"
        "UnitsResampling"["Units-based Resampling"]
        "NaNHandling"["NaN-aware Function Selection"]
    end

    "ResampleData" --> "UnitsResampling"
    "ApplyFunc" --> "NaNHandling"
```

#### API Summary

- `bootstrap(*args, n_boot=10000, func="mean", axis=None, units=None, seed=None, ...)`
- Returns: array of bootstrapped statistic values

#### Units-based Resampling

The helper function `_structured_bootstrap` is used when the `units` argument is provided, enabling resampling at the group/cluster level.

Sources: [seaborn/algorithms.py:6-121]()

## Regression Fitting Algorithms

Seaborn provides regression fitting algorithms as part of its statistical transformation layer, especially for use in regression plots.

### PolyFit: Polynomial Regression

The `PolyFit` class in `seaborn._stats.regression` implements polynomial regression fitting. It is used to fit a polynomial of a specified order to the data and generate predicted values for visualization.

#### Features

- **Order Selection**: Fits a polynomial of configurable order (default: 2).
- **Grid Evaluation**: Generates a grid of x-values and evaluates the fitted polynomial for smooth curve plotting.
- **Missing Data Handling**: Drops missing values before fitting.
- **Group-wise Fitting**: Supports fitting separate polynomials for groups via a `groupby` object.

#### Diagram: PolyFit Class and Data Flow

```mermaid
classDiagram
    class PolyFit {
        +order: int
        +gridsize: int
        +__call__(data, groupby, orient, scales)
        +_fit_predict(data)
    }
    PolyFit : Fit polynomial to (x, y)
    PolyFit : Return DataFrame with predicted (x, y)
```

#### Example Usage in Code

- Used internally by regression plotting functions to compute fitted lines.
- Returns a DataFrame with predicted x and y values for plotting.

Sources: [seaborn/_stats/regression.py:10-45](), [tests/_stats/test_regression.py:13-62]()

## Statistical Algorithm Integration in the Seaborn Architecture

Seaborn's statistical algorithms are invoked by both the function-based and object-oriented plotting interfaces. The algorithms are called at the "Statistical Transformation" stage of the plotting pipeline, after data normalization and semantic mapping.

### Diagram: Statistical Algorithm Integration Points

```mermaid
flowchart TD
    "UserInput"["User Input"] --> "VectorPlotter"["VectorPlotter (Data Handling)"]
    "VectorPlotter" --> "SemanticMapping"["SemanticMapping"]
    "SemanticMapping" --> "StatisticalAlgorithm"["Statistical Algorithm<br/>(bootstrap, PolyFit, etc.)"]
    "StatisticalAlgorithm" --> "Scales"["Scale System"]
    "Scales" --> "Rendering"["Rendering (Marks, Matplotlib)"]

    subgraph "Statistical Algorithms"
        "bootstrap[seaborn/algorithms.py]"["bootstrap"]
        "PolyFit[seaborn/_stats/regression.py]"["PolyFit"]
    end

    "StatisticalAlgorithm" --> "bootstrap[seaborn/algorithms.py]"
    "StatisticalAlgorithm" --> "PolyFit[seaborn/_stats/regression.py]"
```

Sources: [seaborn/algorithms.py:1-121](), [seaborn/_stats/regression.py:1-51]()

## Key Design Patterns

The statistical components in Seaborn follow several consistent design patterns:

1. **Scikit-learn style interface**: Data-independent parameters in constructors, transformation logic in `__call__` methods
2. **Flexible parameter specification**: Multiple ways to specify parameters (strings, numbers, tuples)
3. **Caching of intermediate results**: Support for pre-computing parameters and reusing them
4. **Orientation-aware transformations**: Functions that work with either x or y as the statistical variable
5. **Consistent return formats**: Usually a tuple of (statistic, binning/support) for easy visualization

These patterns make the statistical components consistent, flexible, and easily composable with the various plotting functions in Seaborn.

Sources: [seaborn/_statistics.py:1-26]()

---

# Page: Utilities and Helper Functions

# Utilities and Helper Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [seaborn/utils.py](seaborn/utils.py)

</details>



This document describes the utility and helper functions provided by Seaborn, focusing on their roles in color manipulation, plot customization, legend management, and dataset loading. These functions are primarily implemented in `seaborn/utils.py` and are used internally throughout the library, but many are also available for end users to facilitate common tasks.

This page covers:
- Color manipulation utilities (`desaturate`, `saturate`, `set_hls_values`, etc.)
- Plot and axis customization helpers (`despine`, `move_legend`)
- Dataset loading and management (`load_dataset`, `get_dataset_names`, `get_data_home`)
- Miscellaneous helpers for error handling, tick label management, and legend formatting

For information about the core plotting systems, see [Core Plotting Systems](#2). For details on the styling and theming system, see [Styling and Theming System](#4).

---

## Purpose and Scope

The utilities documented here are designed to:
- Simplify common color and axis manipulations
- Provide convenient access to example datasets
- Support internal consistency and code reuse across Seaborn's plotting systems

They are not intended to replace the main plotting or styling APIs, but rather to support and extend them.

**Sources:**  
[seaborn/utils.py:1-898]()

---

## Overview Diagram: Utility Functions in Seaborn

**Diagram: "Seaborn Utility Functions and Their Roles"**

```mermaid
flowchart TD
    subgraph "Color Utilities"
        desaturate["desaturate()"]
        saturate["saturate()"]
        set_hls_values["set_hls_values()"]
        relative_luminance["relative_luminance()"]
    end

    subgraph "Plot Customization"
        despine["despine()"]
        move_legend["move_legend()"]
    end

    subgraph "Dataset Management"
        load_dataset["load_dataset()"]
        get_dataset_names["get_dataset_names()"]
        get_data_home["get_data_home()"]
    end

    subgraph "Legend and Label Helpers"
        adjust_legend_subtitles["adjust_legend_subtitles()"]
        axis_ticklabels_overlap["axis_ticklabels_overlap()"]
        axes_ticklabels_overlap["axes_ticklabels_overlap()"]
    end

    desaturate -->|used by| set_hls_values
    saturate -->|calls| set_hls_values
    move_legend -->|used by| despine
    load_dataset -->|uses| get_data_home
    load_dataset -->|uses| get_dataset_names
```
**Sources:**  
[seaborn/utils.py:21-22, 147-201, 277-377, 379-477, 493-630, 783-801, 632-671]()

---

## Color Manipulation Utilities

Seaborn provides several functions for manipulating and analyzing colors, which are used throughout the library to ensure consistent and visually appealing plots.

| Function            | Purpose                                                                 | Example Usage                |
|---------------------|-------------------------------------------------------------------------|------------------------------|
| `desaturate`        | Decreases the saturation of a color by a given proportion               | `desaturate("red", 0.5)`     |
| `saturate`          | Returns a fully saturated version of a color                            | `saturate("blue")`           |
| `set_hls_values`    | Sets the hue, lightness, or saturation of a color in HLS space          | `set_hls_values("green", s=0.8)` |
| `relative_luminance`| Computes the relative luminance of a color (W3C standard)               | `relative_luminance("gray")` |

These functions accept any valid matplotlib color specification (hex, RGB tuple, or HTML color name) and return RGB tuples.

**Sources:**  
[seaborn/utils.py:147-228, 699-719]()

---

### Diagram: "Color Manipulation Functions and Their Relationships"

```mermaid
graph TD
    desaturate["desaturate(color, prop)"]
    saturate["saturate(color)"]
    set_hls_values["set_hls_values(color, h, l, s)"]
    relative_luminance["relative_luminance(color)"]

    saturate --> set_hls_values
    desaturate --> set_hls_values
    set_hls_values -->|uses| "colorsys.rgb_to_hls"
    set_hls_values -->|uses| "matplotlib.colors.to_rgb"
    relative_luminance -->|uses| "matplotlib.colors.colorConverter"
```
**Sources:**  
[seaborn/utils.py:147-228, 699-719]()

---

## Plot and Axis Customization Helpers

Seaborn includes functions to adjust the appearance of matplotlib axes and figures, making it easier to produce publication-quality plots.

### `despine`

Removes the top and right (or optionally other) spines from a plot, and can adjust spine positions and trim them to the data range.

- Parameters: `fig`, `ax`, `top`, `right`, `left`, `bottom`, `offset`, `trim`
- Used to simplify plot appearance, especially for statistical graphics.

### `move_legend`

Recreates a plot's legend at a new location. Since matplotlib legends cannot be moved after creation, this function removes the old legend and creates a new one with the same handles and labels.

- Parameters: `obj` (Grid, Axes, or Figure), `loc`, additional legend kwargs
- Handles both seaborn grid objects and matplotlib axes/figures.

**Sources:**  
[seaborn/utils.py:277-377, 379-477]()

---

### Diagram: "Legend and Spine Customization Functions"

```mermaid
flowchart LR
    despine["despine()"]
    move_legend["move_legend()"]
    matplotlib_axes["matplotlib.axes.Axes"]
    matplotlib_figure["matplotlib.figure.Figure"]
    seaborn_Grid["seaborn.axisgrid.Grid"]

    move_legend -->|can operate on| matplotlib_axes
    move_legend -->|can operate on| matplotlib_figure
    move_legend -->|can operate on| seaborn_Grid
    despine -->|modifies| matplotlib_axes
    despine -->|modifies| matplotlib_figure
```
**Sources:**  
[seaborn/utils.py:277-377, 379-477]()

---

## Dataset Loading and Management

Seaborn provides a set of functions to access example datasets for demonstration, testing, and reproducibility.

| Function             | Purpose                                                                                   |
|----------------------|-------------------------------------------------------------------------------------------|
| `load_dataset`       | Loads a named example dataset as a pandas DataFrame, with optional caching                |
| `get_dataset_names`  | Returns a list of available example dataset names                                         |
| `get_data_home`      | Returns the path to the local cache directory for datasets                                |

- Datasets are fetched from the [seaborn-data](https://github.com/mwaskom/seaborn-data) repository.
- `load_dataset` applies some preprocessing to certain datasets for categorical ordering.

**Sources:**  
[seaborn/utils.py:493-630]()

---

### Table: Example Dataset Management Functions

| Function           | Key Parameters         | Returns                | Notes                                      |
|--------------------|-----------------------|------------------------|--------------------------------------------|
| `load_dataset`     | `name`, `cache`, `data_home`, `**kws` | `pandas.DataFrame`      | Loads and preprocesses example datasets    |
| `get_dataset_names`| None                  | `list`                 | Requires internet connection               |
| `get_data_home`    | `data_home`           | `str` (path)           | Uses `SEABORN_DATA` env or user cache dir  |

**Sources:**  
[seaborn/utils.py:493-630]()

---

## Legend and Tick Label Helpers

Seaborn includes several functions to assist with legend formatting and tick label management, which are important for producing clear and readable plots.

- `adjust_legend_subtitles`: Modifies legend entries to make subtitle entries appear more like titles (internal use).
- `axis_ticklabels_overlap`: Checks if a list of tick labels overlap.
- `axes_ticklabels_overlap`: Checks if x or y tick labels on an axis overlap.

These functions are used internally to improve plot aesthetics and avoid label collisions.

**Sources:**  
[seaborn/utils.py:783-801, 632-671]()

---

## Miscellaneous Internal Utilities

Seaborn's `utils.py` also contains a variety of internal helper functions, including:

- `_draw_figure`: Forces a matplotlib figure to draw, handling back-compatibility.
- `_default_color`: Determines a default color from the matplotlib property cycle.
- `remove_na`: Removes null values from a data vector.
- `get_color_cycle`: Returns the current matplotlib color cycle.
- `ci_to_errsize`, `ci`: Utilities for confidence interval and error bar calculations.
- `_kde_support`: Computes the support for kernel density estimates.
- `_check_argument`: Validates function arguments against allowed options.
- `_assign_default_kwargs`: Assigns default keyword arguments from one function to another.
- `_deprecate_ci`: Handles deprecation of the `ci` parameter in favor of `errorbar`.
- `_get_transform_functions`: Returns forward and inverse transforms for a given axis.
- `_disable_autolayout`: Context manager to temporarily disable matplotlib's auto-layout.
- `_version_predates`: Checks if a library version predates a given version.
- `_scatter_legend_artist`, `_get_patch_legend_artist`: Helpers for creating legend artists for scatter and patch plots.

These are primarily for internal use and are not part of the public API.

**Sources:**  
[seaborn/utils.py:28-146, 243-258, 260-275, 478-491, 750-898]()

---

### Diagram: "Mapping Utility Functions to Their Use Cases"

```mermaid
graph TD
    ci_to_errsize["ci_to_errsize()"]
    ci["ci()"]
    _kde_support["_kde_support()"]
    remove_na["remove_na()"]
    get_color_cycle["get_color_cycle()"]
    _draw_figure["_draw_figure()"]
    _default_color["_default_color()"]
    _check_argument["_check_argument()"]
    _assign_default_kwargs["_assign_default_kwargs()"]
    _deprecate_ci["_deprecate_ci()"]
    _get_transform_functions["_get_transform_functions()"]
    _disable_autolayout["_disable_autolayout()"]
    _version_predates["_version_predates()"]
    _scatter_legend_artist["_scatter_legend_artist()"]
    _get_patch_legend_artist["_get_patch_legend_artist()"]

    ci_to_errsize -->|used in| "error bar plotting"
    ci -->|used in| "confidence interval calculation"
    _kde_support -->|used in| "kernel density estimation"
    remove_na -->|used in| "data cleaning"
    get_color_cycle -->|used in| "color assignment"
    _draw_figure -->|used in| "figure rendering"
    _default_color -->|used in| "color selection"
    _check_argument -->|used in| "argument validation"
    _assign_default_kwargs -->|used in| "function call consistency"
    _deprecate_ci -->|used in| "API deprecation handling"
    _get_transform_functions -->|used in| "axis transformation"
    _disable_autolayout -->|used in| "layout management"
    _version_predates -->|used in| "version compatibility"
    _scatter_legend_artist -->|used in| "legend creation"
    _get_patch_legend_artist -->|used in| "legend creation"
```
**Sources:**  
[seaborn/utils.py:28-146, 243-258, 260-275, 478-491, 750-898]()

---

## Summary

Seaborn's utility and helper functions provide essential building blocks for color handling, plot customization, legend management, and dataset access. While many are used internally, several are exposed for user convenience, especially for color manipulation and dataset loading. Understanding these utilities can help advanced users customize their visualizations and contribute to Seaborn's development.

**Sources:**  
[seaborn/utils.py:1-898]()

---

# Page: Development and Testing

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yaml](.github/workflows/ci.yaml)
- [Makefile](Makefile)
- [ci/deps_pinned.txt](ci/deps_pinned.txt)
- [pyproject.toml](pyproject.toml)
- [seaborn/_stats/regression.py](seaborn/_stats/regression.py)
- [tests/_stats/test_regression.py](tests/_stats/test_regression.py)

</details>



This page documents the development, testing, and CI/CD systems for the Seaborn codebase. It describes how to set up a development environment, run and organize tests, use code quality tools, and understand the continuous integration pipeline.

For information about documentation generation, see [Documentation System](#9).

## Development Environment Setup

To contribute to Seaborn, set up a local development environment with all required dependencies. Seaborn uses `flit` as its build backend and manages dependencies in `pyproject.toml`.

**Development Setup Process**

```mermaid
flowchart TD
    A["CloneRepository [git clone https://github.com/mwaskom/seaborn.git]"]
    B["InstallDevDependencies [pip install -e '.[dev,stats]']"]
    C["PreCommitInstall [pre-commit install (optional)]"]
    D["ReadyForDevelopment"]

    A --> B --> C --> D
```

**Dependency Groups in `pyproject.toml`**

| Dependency Group | Purpose | Example Packages |
|------------------|---------|------------------|
| Core             | Required for basic use | numpy, pandas, matplotlib |
| Stats            | Statistical features   | scipy, statsmodels        |
| Dev              | Development/testing    | pytest, flake8, mypy, pre-commit, flit |
| Docs             | Documentation build    | sphinx, numpydoc, nbconvert |

Sources: [pyproject.toml:26-57]()

<!-- Section merged into the table above for clarity. -->

## Testing Framework

Seaborn uses `pytest` as its primary testing framework, with plugins for code coverage (`pytest-cov`) and parallel execution (`pytest-xdist`). Tests are organized to mirror the source code structure.

**Test Directory Structure**

```mermaid
flowchart TD
    subgraph "TestOrganization"
        Tests["tests/"]
        CoreTests["tests/_core/"]
        StatsTests["tests/_stats/"]
        MarksTests["tests/_marks/"]
        TestFiles["test_*.py"]
        Fixtures["conftest.py"]
    end

    Tests --> CoreTests
    Tests --> StatsTests
    Tests --> MarksTests
    CoreTests --> TestFiles
    StatsTests --> TestFiles
    MarksTests --> TestFiles
    Tests --> Fixtures
```

Sources: [tests/_stats/test_regression.py:1-62]()

### Test Structure

Test files use pytest's class-based and function-based organization. Test classes are named with a `Test` prefix and group related tests for a code entity.

**Example: Test Class for `PolyFit`**

- Uses fixtures for test data setup
- Uses assertion helpers from NumPy and Pandas
- Groups related tests in a class

```mermaid
classDiagram
    class "TestPolyFit" {
        +df() pytest.fixture
        +test_no_grouper()
        +test_one_grouper()
        +test_missing_data()
    }
    class "assert_array_equal"
    class "assert_frame_equal"
    "TestPolyFit" --> "assert_array_equal" : uses
    "TestPolyFit" --> "assert_frame_equal" : uses
```

Sources: [tests/_stats/test_regression.py:13-62]()

### Running Tests

Tests are run using the Makefile, which provides shortcuts for common development tasks.

| Makefile Target | Command Executed | Description |
|-----------------|------------------|-------------|
| test            | `pytest -n auto --cov=seaborn --cov=tests --cov-config=setup.cfg tests` | Run all tests with coverage and parallel execution |
| lint            | `flake8 seaborn/ tests/` | Run flake8 on source and test code |
| typecheck       | `mypy --follow-imports=skip seaborn/_core seaborn/_marks seaborn/_stats` | Run mypy on core modules |

To run all tests with coverage:

```bash
make test
```

Sources: [Makefile:3-10]()

## Continuous Integration (CI) Pipeline

Seaborn uses GitHub Actions for CI/CD. The pipeline is triggered on pushes to `master` and `v0.*` branches, pull requests to `master`, and on a schedule.

**CI Workflow Overview**

```mermaid
flowchart TD
    PR["PullRequestOrPush"]
    Build["build-docs (job in .github/workflows/ci.yaml)"]
    Tests["run-tests (job in .github/workflows/ci.yaml)"]
    Lint["lint (job in .github/workflows/ci.yaml)"]
    Coverage["UploadCoverage (codecov-action)"]

    PR --> Build
    PR --> Tests
    PR --> Lint
    Tests --> Coverage
```

Sources: [.github/workflows/ci.yaml:1-20]()

### CI Jobs and Code Entities

The CI pipeline consists of three main jobs, each mapped to specific code entities and scripts:

```mermaid
flowchart TD
    subgraph "CIJobs"
        BuildDocs["build-docs (job)"]
        RunTests["run-tests (job)"]
        Lint["lint (job)"]
    end

    BuildDocs -->|uses| "Makefile:doc targets"
    BuildDocs -->|installs| "pyproject.toml:[docs]"
    BuildDocs -->|caches| "seaborn-data"
    RunTests -->|runs| "make test"
    RunTests -->|installs| "pyproject.toml:[dev,stats]"
    RunTests -->|uses| "ci/deps_pinned.txt"
    RunTests -->|uploads| "codecov-action"
    Lint -->|runs| "make lint"
    Lint -->|runs| "make typecheck"
    Lint -->|uses| "flake8"
    Lint -->|uses| "mypy"
```

- **build-docs**: Installs documentation dependencies, caches datasets, builds notebooks and HTML docs.
- **run-tests**: Runs the test suite across a matrix of Python versions and dependency sets, uploads coverage.
- **lint**: Runs flake8 and mypy for code style and type checking.

Sources: [.github/workflows/ci.yaml:22-115](), [Makefile:3-10](), [pyproject.toml:37-57](), [ci/deps_pinned.txt:1-7]()

### Test Matrix

The `run-tests` job uses a matrix to test across multiple Python versions, installation types, and dependency sets.

**Test Matrix Structure**

```mermaid
flowchart TD
    subgraph "TestMatrix"
        P38["Python3.8"]
        P39["Python3.9"]
        P310["Python3.10"]
        P311["Python3.11"]
        P312["Python3.12"]
        Full["InstallType:full"]
        Light["InstallType:light"]
        Latest["Deps:latest"]
        Pinned["Deps:pinned"]
    end

    P38 --> Full --> Latest
    P38 --> Full --> Pinned
    P39 --> Full --> Latest
    P310 --> Full --> Latest
    P311 --> Full --> Latest
    P311 --> Light --> Latest
    P312 --> Full --> Latest
```

- Python versions: 3.8, 3.9, 3.10, 3.11, 3.12
- Install types: full (with stats), light (core only)
- Dependencies: latest, pinned (minimum versions in `ci/deps_pinned.txt`)

Sources: [.github/workflows/ci.yaml:56-71](), [ci/deps_pinned.txt:1-7]()

## Code Quality Tools

Seaborn enforces code quality using linting and type checking.

| Tool    | Makefile Target | Command | Scope |
|---------|----------------|---------|-------|
| Flake8  | lint           | `make lint` | `seaborn/`, `tests/` |
| Mypy    | typecheck      | `make typecheck` | `seaborn/_core`, `seaborn/_marks`, `seaborn/_stats` |

- Flake8 checks code style and potential errors.
- Mypy performs static type checking on core modules.

Sources: [Makefile:6-10]()

## Development Workflow

The standard workflow for contributing to Seaborn is as follows:

```mermaid
flowchart TD
    Fork["ForkRepository"]
    Branch["CreateFeatureBranch"]
    Develop["ImplementFeatureOrFix"]
    Test["make test"]
    Lint["make lint"]
    TypeCheck["make typecheck"]
    PR["SubmitPullRequest"]
    CI["CIChecks"]
    Review["CodeReview"]
    Merge["MergeToMaster"]

    Fork --> Branch --> Develop
    Develop --> Test
    Develop --> Lint
    Develop --> TypeCheck
    Test --> PR
    Lint --> PR
    TypeCheck --> PR
    PR --> CI --> Review --> Merge
```

Sources: [Makefile:3-10](), [.github/workflows/ci.yaml:3-7]()

## Dataset Handling in CI and Tests

Seaborn's tests and documentation builds require example datasets. To avoid race conditions during parallel execution, datasets are cached before running tests or building docs.

- The CI pipeline clones the `seaborn-data` repository and sets the `SEABORN_DATA` environment variable.
- This ensures all jobs have access to required datasets.

Sources: [.github/workflows/ci.yaml:18,42-45]()

## Test Architecture Patterns

Seaborn's tests use the following patterns:

- Fixtures for test data setup
- Assertion helpers from NumPy and Pandas
- Parametrized tests for multiple scenarios
- Grouping related tests in classes

**Test Class and Helper Relationships**

```mermaid
classDiagram
    class "TestPolyFit" {
        +df() fixture
        +test_no_grouper()
        +test_one_grouper()
        +test_missing_data()
    }
    class "assert_array_equal"
    class "assert_array_almost_equal"
    class "assert_frame_equal"
    "TestPolyFit" --> "assert_array_equal" : uses
    "TestPolyFit" --> "assert_array_almost_equal" : uses
    "TestPolyFit" --> "assert_frame_equal" : uses
```

Sources: [tests/_stats/test_regression.py:13-62]()

## Summary

Seaborn's development and testing infrastructure includes:

1. A comprehensive test suite using pytest
2. CI/CD automation via GitHub Actions
3. Code quality tools including linting and type checking
4. Testing across multiple Python versions and dependency configurations
5. Tools for generating coverage reports

This infrastructure helps maintain the library's quality and ensures compatibility across environments.

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/api.rst](doc/api.rst)
- [doc/conf.py](doc/conf.py)
- [doc/index.rst](doc/index.rst)

</details>



This page documents the system used to generate, structure, and maintain the Seaborn library's documentation. For information about development and testing, see page 8.

## Overview

Seaborn's documentation system is built on Sphinx and uses a combination of standard and custom Sphinx extensions to produce a unified documentation site. The system covers API reference generation, example galleries, tutorials, theming, and build automation.

### Main Components

- Sphinx documentation generator (`doc/conf.py`)
- API reference generation (autodoc, autosummary, numpydoc)
- Example gallery system (`gallery_generator` extension)
- Tutorial builder (`tutorial_builder` extension)
- Custom themes and static assets
- Build automation (Makefile)

### Documentation System Architecture

**Diagram: Documentation System Data Flow**

```mermaid
flowchart TD
    subgraph "DocumentationSources"
        docstrings["API Docstrings [NumpyDoc in Python source]"]
        examples["Example Scripts [.py]"]
        tutorials["Tutorial Sources [Jupyter Notebooks/_tutorial]"]
        static["Static Content [RST files]"]
    end

    subgraph "BuildSystem"
        sphinx["Sphinx Build Process"]
        gallery["gallery_generator [sphinxext/gallery_generator.py]"]
        tutbuilder["tutorial_builder [sphinxext/tutorial_builder.py]"]
        autodoc["autodoc/autosummary/numpydoc"]
    end

    subgraph "Output"
        html["HTML Documentation"]
        api["API Reference"]
        galleryout["Example Gallery"]
        tutout["Tutorials"]
    end

    docstrings --> autodoc
    autodoc --> sphinx
    examples --> gallery
    gallery --> sphinx
    tutorials --> tutbuilder
    tutbuilder --> sphinx
    static --> sphinx

    sphinx --> html
    sphinx --> api
    sphinx --> galleryout
    sphinx --> tutout

    config["doc/conf.py"] --> sphinx
```

Sources: [doc/conf.py:30-49](), [doc/api.rst:1-317]()

## Sphinx Configuration and Build System

Seaborn's documentation is built using Sphinx, configured via `doc/conf.py`. The configuration specifies project metadata, Sphinx extensions, theming, template paths, and intersphinx mappings for cross-referencing external documentation.

### Sphinx Configuration Structure

**Diagram: Sphinx Configuration to Extension Mapping**

```mermaid
flowchart LR
    conf["doc/conf.py"] --> ext["Sphinx Extensions"]
    conf --> theme["Theme Settings"]
    conf --> templates["Template Paths"]
    conf --> intersphinx["Intersphinx Mappings"]

    ext --> autodoc["sphinx.ext.autodoc"]
    ext --> autosummary["sphinx.ext.autosummary"]
    ext --> numpydoc["numpydoc"]
    ext --> gallery["gallery_generator"]
    ext --> tutorial["tutorial_builder"]
    ext --> plotdir["matplotlib.sphinxext.plot_directive"]
    ext --> design["sphinx_design"]
    ext --> copybutton["sphinx_copybutton"]
    ext --> issues["sphinx_issues"]
```

- The PyData Sphinx theme is used and customized with:
  - Custom CSS (`_static/css/custom.css`)
  - Navigation and sidebar configuration
  - Logo and favicon
  - External icon links

Sources: [doc/conf.py:23-27](), [doc/conf.py:35-49](), [doc/conf.py:119-169]()

## API Reference Generation

The API reference is generated automatically from Python docstrings using Sphinx's `autodoc` and `autosummary` extensions, with support from `numpydoc` for parsing docstring format.

### API Documentation Structure

The structure of the API documentation is defined in `doc/api.rst`. It is organized by interface and system:

| Section                | Code Entities Documented                | RST Section |
|------------------------|-----------------------------------------|-------------|
| Objects interface      | `Plot`, `Mark`, `Stat`, `Move`, `Scale`| Objects API |
| Function interface     | `relplot`, `scatterplot`, etc.          | Relational, Distribution, Categorical, Regression, Matrix |
| Multi-plot grids       | `FacetGrid`, `PairGrid`, `JointGrid`    | Grid API    |
| Theming and palettes   | `set_theme`, `set_palette`, etc.        | Style/Palette API |
| Utility functions      | `despine`, `load_dataset`, etc.         | Utility API |

Sources: [doc/api.rst:1-317]()

### Autosummary and Docstring Extraction Process

**Diagram: API Reference Generation Pipeline**

```mermaid
flowchart TD
    pyfiles["Python Source Files"] --> docstrings["Extract NumpyDoc Docstrings"]
    docstrings --> numpydoc["Parse with numpydoc"]
    numpydoc --> autosummary["autosummary Generates RST"]
    autosummary --> sphinx["Sphinx Builds HTML"]
    templates["_templates/ (Custom Templates)"] --> autosummary
```

- Custom templates in `_templates/` are used for different object types (e.g., `plot`, `object`, `scale`).
- The process is controlled by `autosummary_generate = True` in `conf.py`.

Sources: [doc/conf.py:65-67](), [doc/api.rst:16-31]()

## Example Gallery System

The example gallery demonstrates Seaborn's capabilities with executable scripts. It is generated using the custom `gallery_generator` Sphinx extension.

### Example Gallery Build Process

**Diagram: Example Gallery Generation**

```mermaid
flowchart TD
    examples["examples/*.py"] --> gallerygen["gallery_generator"]
    gallerygen --> exec["Execute Scripts"]
    exec --> figs["Generate Figures"]
    figs --> thumbs["Create Thumbnails [example_thumbs/]"]
    gallerygen --> htmlpages["Build Example HTML Pages"]
    htmlpages --> sphinx["Sphinx Build"]
    thumbs --> sphinx
    sphinx --> output["HTML Documentation"]
```

- Thumbnails are stored in `example_thumbs/` and referenced in the gallery index.
- The gallery generator parses scripts, executes them, generates figures and thumbnails, and builds HTML pages.

Sources: [doc/conf.py:42-44](), [doc/index.rst:11-37]()

## Tutorial System

Tutorials are built from Jupyter notebooks or similar sources using the custom `tutorial_builder` Sphinx extension.

### Tutorial Build Pipeline

**Diagram: Tutorial Generation Process**

```mermaid
flowchart TD
    notebooks["_tutorial/*.ipynb"] --> tutbuilder["tutorial_builder"]
    tutbuilder --> convert["Convert to RST"]
    tutbuilder --> exec["Execute Code"]
    exec --> figs["Generate Figures"]
    tutbuilder --> tutpages["Build Tutorial HTML Pages"]
    tutpages --> sphinx["Sphinx Build"]
    sphinx --> output["HTML Documentation"]
```

- Tutorials are sourced from `_tutorial/` as notebooks, converted to RST, executed for figures, and integrated into the documentation.

Sources: [doc/conf.py:44](), [doc/index.rst:48-55]()

## Documentation Build Process

The documentation build is automated using a Makefile, which defines targets for each stage of the process.

### Main Build Targets

| Target      | Description                        |
|-------------|------------------------------------|
| `clean`     | Remove generated files             |
| `tutorials` | Build tutorial content             |
| `docstrings`| Process API docstrings             |
| `notebooks` | Build tutorials and docstrings     |
| `html`      | Build complete HTML documentation  |
| `latexpdf`  | Build PDF documentation            |

Sources: [doc/conf.py:30-49]()

### Build Workflow

**Diagram: Makefile Build Workflow**

```mermaid
flowchart TD
    makefile["Makefile"] --> clean["make clean"]
    makefile --> tutorials["make tutorials"]
    makefile --> docstrings["make docstrings"]
    makefile --> html["make html"]
    clean --> tutorials
    tutorials --> docstrings
    docstrings --> html
    html --> sphinx["sphinx-build"]
```

Sources: [doc/conf.py:30-49]()

## Integration with External Documentation

Seaborn uses Sphinx's intersphinx extension to enable cross-references to external documentation, including:

- NumPy
- SciPy
- Matplotlib
- pandas
- statsmodels

This allows users to navigate seamlessly between Seaborn and related scientific Python libraries.

Sources: [doc/conf.py:173-179]()

## Custom Extensions and Templates

Seaborn's documentation system uses custom Sphinx extensions and templates for specialized documentation needs.

### Directory and Code Entity Mapping

**Diagram: Documentation Directory and Extension Mapping**

```mermaid
flowchart TD
    doc["doc/"] --> sphinxext["sphinxext/ [gallery_generator, tutorial_builder]"]
    doc --> templates["_templates/ [plot, object, scale templates]"]
    doc --> static["_static/ [CSS, images, logo]"]
    doc --> tutorial["_tutorial/ [Tutorial Notebooks]"]
    doc --> api["api.rst [API Structure]"]
```

- `gallery_generator`: Generates the example gallery ([doc/conf.py:42-44]())
- `tutorial_builder`: Processes tutorials ([doc/conf.py:44]())
- Templates in `_templates/` are referenced in `api.rst` for different object types ([doc/api.rst:18](), [doc/api.rst:30](), [doc/api.rst:114]())

Sources: [doc/conf.py:19](), [doc/conf.py:52](), [doc/api.rst:18](), [doc/api.rst:30](), [doc/api.rst:114]()

## Conclusion

Seaborn's documentation system is a comprehensive, automated framework that integrates API references, examples, tutorials, and styling information. It uses Sphinx with several custom extensions to generate thorough, visual, and interactive documentation that serves both new users and experienced developers.

The system is designed to maintain consistency while providing specialized presentation for different types of content, enabling users to effectively learn and utilize the library's capabilities.