<!-- source: DeepWiki mcp.deepwiki.com · repo mwaskom/seaborn · page 1 Overview of Seaborn · fetched 2026-11-19 -->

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

