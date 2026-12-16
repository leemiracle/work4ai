<!-- source: DeepWiki mcp.deepwiki.com · repo mwaskom/seaborn · page 3 Multi-plot Grid Systems · fetched 2026-11-19 -->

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

