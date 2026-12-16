<!-- source: DeepWiki mcp.deepwiki.com · repo matplotlib/matplotlib · page 5 Data Visualization Components · fetched 2026-11-19 -->

# Data Visualization Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/matplotlib/_cm.py](lib/matplotlib/_cm.py)
- [lib/matplotlib/category.py](lib/matplotlib/category.py)
- [lib/matplotlib/cm.py](lib/matplotlib/cm.py)
- [lib/matplotlib/colorbar.py](lib/matplotlib/colorbar.py)
- [lib/matplotlib/colors.py](lib/matplotlib/colors.py)
- [lib/matplotlib/contour.py](lib/matplotlib/contour.py)
- [lib/matplotlib/contour.pyi](lib/matplotlib/contour.pyi)
- [lib/matplotlib/dates.py](lib/matplotlib/dates.py)
- [lib/matplotlib/image.py](lib/matplotlib/image.py)
- [lib/matplotlib/path.pyi](lib/matplotlib/path.pyi)
- [lib/matplotlib/scale.py](lib/matplotlib/scale.py)
- [lib/matplotlib/tests/test_category.py](lib/matplotlib/tests/test_category.py)
- [lib/matplotlib/tests/test_colorbar.py](lib/matplotlib/tests/test_colorbar.py)
- [lib/matplotlib/tests/test_colors.py](lib/matplotlib/tests/test_colors.py)
- [lib/matplotlib/tests/test_contour.py](lib/matplotlib/tests/test_contour.py)
- [lib/matplotlib/tests/test_dates.py](lib/matplotlib/tests/test_dates.py)
- [lib/matplotlib/tests/test_image.py](lib/matplotlib/tests/test_image.py)
- [lib/matplotlib/tests/test_scale.py](lib/matplotlib/tests/test_scale.py)
- [lib/matplotlib/tests/test_ticker.py](lib/matplotlib/tests/test_ticker.py)
- [lib/matplotlib/tests/test_units.py](lib/matplotlib/tests/test_units.py)
- [lib/matplotlib/ticker.py](lib/matplotlib/ticker.py)
- [lib/matplotlib/units.py](lib/matplotlib/units.py)

</details>



## Purpose and Scope

This section documents the systems that map raw data values to visual properties in Matplotlib. These components transform numerical data into colors, tick positions, tick labels, and other visual representations. The system is organized into several independent but coordinated subsystems:

- **Color Mapping**: Converting scalar data to colors via normalization and colormaps (detailed in [Color Mapping System](#5.1))
- **Tick System**: Positioning and formatting axis labels (detailed in [Tick Locators](#5.3) and [Tick Formatters](#5.4))
- **Scales**: Non-linear axis transformations like logarithmic scaling (detailed in [Scales and Axis Transformations](#5.5))
- **Colorbars and Contours**: Specialized visualization components (detailed in [Colorbars and Contours](#5.2))
- **Units and Categorical Data**: Unit conversion registry and category handling (detailed in [Units and Categorical Data](#5.6))

For information about the rendering pipeline that uses these components, see [Backend and Rendering System](#3).

Sources: [lib/matplotlib/colors.py:1-40](), [lib/matplotlib/ticker.py:1-131](), [lib/matplotlib/scale.py:1-30]()

## Data-to-Visual Mapping Architecture

The data visualization pipeline processes numerical data through multiple parallel transformation stages before rendering. Each stage is independent and can be configured separately.

**Data Visualization Pipeline Architecture**

```mermaid
graph TB
    subgraph Input["Input Data"]
        RawData["NumPy arrays<br/>scalar values"]
    end
    
    subgraph ColorPipe["Color Mapping Pipeline"]
        ColorNorm["Normalize<br/>colors.py:Normalize"]
        ColorMap["Colormap<br/>colors.py:Colormap"]
        RGBA["RGBA values"]
    end
    
    subgraph TickPipe["Tick Generation Pipeline"]
        TickLoc["Locator<br/>ticker.py:Locator"]
        TickFmt["Formatter<br/>ticker.py:Formatter"]
        TickLabels["Tick positions<br/>and labels"]
    end
    
    subgraph ScalePipe["Scale Transform Pipeline"]
        ScaleBase["ScaleBase<br/>scale.py:ScaleBase"]
        Transform["Transform<br/>scale.py:LogTransform, etc"]
        ScaledCoords["Scaled coordinates"]
    end
    
    subgraph Visual["Visual Rendering"]
        Artists["Artist objects"]
        Renderer["Backend Renderer"]
    end
    
    RawData --> ColorNorm
    ColorNorm --> ColorMap
    ColorMap --> RGBA
    
    RawData --> TickLoc
    TickLoc --> TickFmt
    TickFmt --> TickLabels
    
    RawData --> ScaleBase
    ScaleBase --> Transform
    Transform --> ScaledCoords
    
    RGBA --> Artists
    TickLabels --> Artists
    ScaledCoords --> Artists
    
    Artists --> Renderer
```

Sources: [lib/matplotlib/colors.py:1-40](), [lib/matplotlib/ticker.py:1-131](), [lib/matplotlib/scale.py:47-116]()

## Color Mapping System Overview

The color mapping system converts scalar data values to RGBA colors through a two-stage process: normalization followed by colormap application. For details, see [Color Mapping System](#5.1).

**Color Mapping Components**

```mermaid
graph LR
    subgraph Norm["Normalization Classes"]
        NormalizeBase["Normalize<br/>vmin/vmax → 0-1"]
        BoundaryNorm["BoundaryNorm<br/>discrete boundaries"]
        LogNorm["LogNorm<br/>logarithmic scale"]
        PowerNorm["PowerNorm<br/>power-law scale"]
        CenteredNorm["CenteredNorm<br/>diverging data"]
        NoNorm["NoNorm<br/>no normalization"]
    end
    
    subgraph Cmap["Colormap Classes"]
        ColormapBase["Colormap<br/>base class"]
        LinearSegmented["LinearSegmentedColormap<br/>interpolated colors"]
        Listed["ListedColormap<br/>discrete colors"]
    end
    
    subgraph Registry["Global Registries"]
        ColormapRegistry["ColormapRegistry<br/>cm.py:ColormapRegistry"]
        ColorSequenceRegistry["ColorSequenceRegistry<br/>colors.py:ColorSequenceRegistry"]
    end
    
    NormalizeBase --> ColormapBase
    BoundaryNorm --> ColormapBase
    LogNorm --> ColormapBase
    PowerNorm --> ColormapBase
    CenteredNorm --> ColormapBase
    NoNorm --> ColormapBase
    
    ColormapBase --> LinearSegmented
    ColormapBase --> Listed
    
    LinearSegmented --> ColormapRegistry
    Listed --> ColormapRegistry
```

Sources: [lib/matplotlib/colors.py:99-140](), [lib/matplotlib/cm.py:66-121]()

### Key Color System Components

| Component | Location | Purpose |
|-----------|----------|---------|
| `Normalize` | [lib/matplotlib/colors.py]() | Maps data to [0, 1] interval using vmin/vmax |
| `Colormap` | [lib/matplotlib/colors.py]() | Base class for all colormaps |
| `LinearSegmentedColormap` | [lib/matplotlib/colors.py]() | Interpolates colors from segment definitions |
| `ListedColormap` | [lib/matplotlib/colors.py]() | Uses discrete list of colors |
| `ColormapRegistry` | [lib/matplotlib/cm.py:66-121]() | Global registry of named colormaps (`mpl.colormaps`) |
| `ColorSequenceRegistry` | [lib/matplotlib/colors.py:99-140]() | Global registry of named color sequences (`mpl.color_sequences`) |

Sources: [lib/matplotlib/colors.py:1-40](), [lib/matplotlib/cm.py:66-121]()

## Tick Location and Formatting System

The tick system consists of two independent components: **Locators** (which determine tick positions) and **Formatters** (which generate tick labels). These work together with the axis scaling system to display meaningful axis labels. For details, see [Tick Locators](#5.3) and [Tick Formatters](#5.4).

**Tick System Architecture**

```mermaid
graph TB
    subgraph AxisConfig["Axis Configuration"]
        Axis["Axis object"]
        MajorLoc["major_locator"]
        MinorLoc["minor_locator"]
        MajorFmt["major_formatter"]
        MinorFmt["minor_formatter"]
    end
    
    subgraph Locators["Locator Classes<br/>ticker.py"]
        AutoLocator["AutoLocator<br/>automatic spacing"]
        MaxNLocator["MaxNLocator<br/>max N intervals"]
        LinearLocator["LinearLocator<br/>evenly spaced"]
        LogLocator["LogLocator<br/>logarithmic"]
        MultipleLocator["MultipleLocator<br/>fixed interval"]
        FixedLocator["FixedLocator<br/>explicit positions"]
        NullLocator["NullLocator<br/>no ticks"]
    end
    
    subgraph Formatters["Formatter Classes<br/>ticker.py"]
        ScalarFormatter["ScalarFormatter<br/>automatic decimal"]
        LogFormatter["LogFormatter<br/>logarithmic labels"]
        StrMethodFormatter["StrMethodFormatter<br/>format string"]
        FuncFormatter["FuncFormatter<br/>custom function"]
        FixedFormatter["FixedFormatter<br/>explicit strings"]
        NullFormatter["NullFormatter<br/>no labels"]
    end
    
    Axis --> MajorLoc
    Axis --> MinorLoc
    Axis --> MajorFmt
    Axis --> MinorFmt
    
    AutoLocator --> MajorLoc
    MaxNLocator --> MajorLoc
    LinearLocator --> MajorLoc
    LogLocator --> MajorLoc
    MultipleLocator --> MajorLoc
    FixedLocator --> MajorLoc
    NullLocator --> MinorLoc
    
    ScalarFormatter --> MajorFmt
    LogFormatter --> MajorFmt
    StrMethodFormatter --> MajorFmt
    FuncFormatter --> MajorFmt
    FixedFormatter --> MajorFmt
    NullFormatter --> MinorFmt
```

Sources: [lib/matplotlib/ticker.py:18-131]()

### Locator and Formatter Classes

Locators determine where ticks appear on an axis, implementing the `__call__(self)` method [lib/matplotlib/ticker.py:55-58](). Formatters convert tick values to string labels, implementing the `__call__(self, x, pos)` method. Specialized date locators and formatters are also provided in `matplotlib.dates` [lib/matplotlib/dates.py:1-174]().

Sources: [lib/matplotlib/ticker.py:18-131](), [lib/matplotlib/dates.py:1-174]()

## Scale Transformation System

The scale system applies non-linear transformations to axis coordinates. Each scale associates an axis with a `Transform` object and default locators and formatters. For details, see [Scales and Axis Transformations](#5.5).

**Scale System Components**

```mermaid
graph TB
    subgraph ScaleClasses["Scale Classes<br/>scale.py"]
        ScaleBase["ScaleBase<br/>base class"]
        LinearScale["LinearScale<br/>no transformation"]
        LogScale["LogScale<br/>logarithmic"]
        SymLogScale["SymmetricalLogScale<br/>symlog"]
        LogitScale["LogitScale<br/>logit"]
        AsinhScale["AsinhScale<br/>inverse hyperbolic sine"]
        FuncScale["FuncScale<br/>arbitrary function"]
    end
    
    subgraph TransformClasses["Transform Classes<br/>scale.py"]
        IdentityTransform["IdentityTransform"]
        LogTransform["LogTransform"]
        SymLogTransform["SymmetricalLogTransform"]
        LogitTransform["LogitTransform"]
        AsinhTransform["AsinhTransform"]
        FuncTransform["FuncTransform"]
    end
    
    subgraph AxisIntegration["Axis Integration"]
        SetScale["ax.set_xscale()<br/>ax.set_yscale()"]
    end
    
    LinearScale --> IdentityTransform
    LogScale --> LogTransform
    SymLogScale --> SymLogTransform
    LogitScale --> LogitTransform
    AsinhScale --> AsinhTransform
    FuncScale --> FuncTransform
    
    SetScale --> ScaleBase
```

Sources: [lib/matplotlib/scale.py:1-45], [lib/matplotlib/scale.py:47-116]

Each `ScaleBase` subclass provides `get_transform()`, `set_default_locators_and_formatters()`, and `limit_range_for_scale()` [lib/matplotlib/scale.py:47-116]().

Sources: [lib/matplotlib/scale.py:1-116]()

## Colorbars, Contours, and Categorical Units

Specialized visualization components combine multiple data-to-visual systems:
- **Colorbars**: Visualizes the mapping from scalar values to colors inside a dedicated `~.axes.Axes` [lib/matplotlib/colorbar.py:1-12](). For details, see [Colorbars and Contours](#5.2).
- **Contours**: Renders line or filled contour plots using `ContourSet` and C++ generators [lib/matplotlib/contour.py:1-3](). For details, see [Colorbars and Contours](#5.2).
- **Units and Categorical Data**: Handles custom data types, non-numeric labels, and categorical variables via `ConversionInterface` and registration registries [lib/matplotlib/units.py](). For details, see [Units and Categorical Data](#5.6).

Sources: [lib/matplotlib/colorbar.py:1-12](), [lib/matplotlib/contour.py:1-3]()

## Integration with Rendering Pipeline

All data visualization components produce output consumed by the rendering pipeline:
- **Colors**: RGBA arrays passed to artists and collections [lib/matplotlib/colors.py:1-40]()
- **Tick Positions & Labels**: Positions and text elements rendered via the backend renderer [lib/matplotlib/ticker.py:1-131]()
- **Transforms**: Coordinate mappings applied during layout and drawing [lib/matplotlib/scale.py:1-45]()

For implementation details of each subsystem, see the dedicated child pages:
- [Color Mapping System](#5.1)
- [Colorbars and Contours](#5.2)
- [Tick Locators](#5.3)
- [Tick Formatters](#5.4)
- [Scales and Axis Transformations](#5.5)
- [Units and Categorical Data](#5.6)

Sources: [lib/matplotlib/colors.py:1-40](), [lib/matplotlib/ticker.py:1-131](), [lib/matplotlib/scale.py:1-45](), [lib/matplotlib/colorbar.py:1-12](), [lib/matplotlib/contour.py:1-3]()

---

