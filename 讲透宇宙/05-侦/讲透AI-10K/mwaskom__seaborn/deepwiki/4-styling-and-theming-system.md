<!-- source: DeepWiki mcp.deepwiki.com · repo mwaskom/seaborn · page 4 Styling and Theming System · fetched 2026-11-19 -->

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

