<!-- source: DeepWiki mcp.deepwiki.com · repo mwaskom/seaborn · page 2 Core Plotting Systems · fetched 2026-11-19 -->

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

