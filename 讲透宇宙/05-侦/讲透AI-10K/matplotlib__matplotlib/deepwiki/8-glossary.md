<!-- source: DeepWiki mcp.deepwiki.com · repo matplotlib/matplotlib · page 8 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/matplotlib/__init__.py](lib/matplotlib/__init__.py)
- [lib/matplotlib/_cm.py](lib/matplotlib/_cm.py)
- [lib/matplotlib/axes/_axes.py](lib/matplotlib/axes/_axes.py)
- [lib/matplotlib/axes/_base.py](lib/matplotlib/axes/_base.py)
- [lib/matplotlib/axis.py](lib/matplotlib/axis.py)
- [lib/matplotlib/backend_bases.py](lib/matplotlib/backend_bases.py)
- [lib/matplotlib/backend_managers.py](lib/matplotlib/backend_managers.py)
- [lib/matplotlib/backend_tools.py](lib/matplotlib/backend_tools.py)
- [lib/matplotlib/backends/__init__.py](lib/matplotlib/backends/__init__.py)
- [lib/matplotlib/backends/_backend_tk.py](lib/matplotlib/backends/_backend_tk.py)
- [lib/matplotlib/backends/backend_gtk3.py](lib/matplotlib/backends/backend_gtk3.py)
- [lib/matplotlib/backends/backend_gtk4.py](lib/matplotlib/backends/backend_gtk4.py)
- [lib/matplotlib/backends/backend_macosx.py](lib/matplotlib/backends/backend_macosx.py)
- [lib/matplotlib/backends/backend_qt.py](lib/matplotlib/backends/backend_qt.py)
- [lib/matplotlib/backends/backend_qt5.py](lib/matplotlib/backends/backend_qt5.py)
- [lib/matplotlib/backends/backend_qt5agg.py](lib/matplotlib/backends/backend_qt5agg.py)
- [lib/matplotlib/backends/backend_qt5cairo.py](lib/matplotlib/backends/backend_qt5cairo.py)
- [lib/matplotlib/backends/backend_tkagg.py](lib/matplotlib/backends/backend_tkagg.py)
- [lib/matplotlib/backends/backend_wx.py](lib/matplotlib/backends/backend_wx.py)
- [lib/matplotlib/backends/qt_compat.py](lib/matplotlib/backends/qt_compat.py)
- [lib/matplotlib/cm.py](lib/matplotlib/cm.py)
- [lib/matplotlib/colorbar.py](lib/matplotlib/colorbar.py)
- [lib/matplotlib/colors.py](lib/matplotlib/colors.py)
- [lib/matplotlib/contour.py](lib/matplotlib/contour.py)
- [lib/matplotlib/contour.pyi](lib/matplotlib/contour.pyi)
- [lib/matplotlib/figure.py](lib/matplotlib/figure.py)
- [lib/matplotlib/gridspec.py](lib/matplotlib/gridspec.py)
- [lib/matplotlib/image.py](lib/matplotlib/image.py)
- [lib/matplotlib/mpl-data/matplotlibrc](lib/matplotlib/mpl-data/matplotlibrc)
- [lib/matplotlib/mpl-data/stylelib/classic.mplstyle](lib/matplotlib/mpl-data/stylelib/classic.mplstyle)
- [lib/matplotlib/path.pyi](lib/matplotlib/path.pyi)
- [lib/matplotlib/pyplot.py](lib/matplotlib/pyplot.py)
- [lib/matplotlib/rcsetup.py](lib/matplotlib/rcsetup.py)
- [lib/matplotlib/tests/test_axes.py](lib/matplotlib/tests/test_axes.py)
- [lib/matplotlib/tests/test_backend_bases.py](lib/matplotlib/tests/test_backend_bases.py)
- [lib/matplotlib/tests/test_backend_gtk3.py](lib/matplotlib/tests/test_backend_gtk3.py)
- [lib/matplotlib/tests/test_backend_qt.py](lib/matplotlib/tests/test_backend_qt.py)
- [lib/matplotlib/tests/test_colorbar.py](lib/matplotlib/tests/test_colorbar.py)
- [lib/matplotlib/tests/test_colors.py](lib/matplotlib/tests/test_colors.py)
- [lib/matplotlib/tests/test_contour.py](lib/matplotlib/tests/test_contour.py)
- [lib/matplotlib/tests/test_cycles.py](lib/matplotlib/tests/test_cycles.py)
- [lib/matplotlib/tests/test_figure.py](lib/matplotlib/tests/test_figure.py)
- [lib/matplotlib/tests/test_gridspec.py](lib/matplotlib/tests/test_gridspec.py)
- [lib/matplotlib/tests/test_image.py](lib/matplotlib/tests/test_image.py)
- [lib/matplotlib/tests/test_rcparams.py](lib/matplotlib/tests/test_rcparams.py)
- [lib/mpl_toolkits/mplot3d/art3d.py](lib/mpl_toolkits/mplot3d/art3d.py)
- [lib/mpl_toolkits/mplot3d/axes3d.py](lib/mpl_toolkits/mplot3d/axes3d.py)
- [lib/mpl_toolkits/mplot3d/axis3d.py](lib/mpl_toolkits/mplot3d/axis3d.py)
- [lib/mpl_toolkits/mplot3d/proj3d.py](lib/mpl_toolkits/mplot3d/proj3d.py)
- [lib/mpl_toolkits/mplot3d/tests/baseline_images/test_axes3d/axis_positions_inverted.png](lib/mpl_toolkits/mplot3d/tests/baseline_images/test_axes3d/axis_positions_inverted.png)
- [lib/mpl_toolkits/mplot3d/tests/test_art3d.py](lib/mpl_toolkits/mplot3d/tests/test_art3d.py)
- [lib/mpl_toolkits/mplot3d/tests/test_axes3d.py](lib/mpl_toolkits/mplot3d/tests/test_axes3d.py)
- [src/_macosx.m](src/_macosx.m)

</details>



## Purpose and Scope
This page defines Matplotlib-specific terms, jargon, abbreviations, and domain concepts encountered throughout the codebase and documentation. It maps natural-language architectural concepts to concrete Python classes, modules, and internal mechanisms using code citations.

---

## 1. Core Architecture and Scene Graph Terms

### Artist
The base primitive object hierarchy for everything that renders onto a figure [lib/matplotlib/__init__.py:38-39](). Subclasses include `Figure`, `Axes`, `Axis`, `Tick`, `Line2D`, `Patch`, `Text`, and `Collection`. 
* **Implementation:** Defined in `lib/matplotlib/artist.py` as `Artist`.
* **Key responsibilities:** Managing visibility (`set_visible`), z-ordering (`set_zorder`), transforms (`set_transform`), and clipping.

```mermaid
graph TD
    A["Artist"] --> B["FigureBase"]
    A --> C["Axes"]
    A --> D["Axis"]
    A --> E["Tick"]
    A --> F["Line2D"]
    A --> G["Patch"]
    A --> H["Text"]
    A --> I["Collection"]
```
> Sources: `lib/matplotlib/__init__.py:38-39`, `lib/matplotlib/artist.py`

### Figure
The top-level container (`Figure`) that holds all plot elements, subfigures, and axes [lib/matplotlib/figure.py:4-5]().
* **Implementation:** `lib/matplotlib/figure.py` (`Figure` inherits from `FigureBase` which inherits from `Artist`).
* **Key responsibilities:** Managing figure-level windows, subfigure layouts, background colors, and invoking canvas rendering.

### Axes
An individual subplot (`Axes`) containing the coordinate system, ticks, labels, and data artists [lib/matplotlib/axes/_axes.py:89-98](). Not to be confused with `Axis`.
* **Implementation:** `lib/matplotlib/axes/_axes.py` (`Axes` inherits from `_AxesBase`).
* **Key responsibilities:** Coordinating data plotting methods (`plot`, `scatter`, `imshow`), managing limits (`xlim`, `ylim`), and maintaining the `XAxis` and `YAxis` instances.

### Axis
The number line object (`XAxis`, `YAxis`, or `PolarAxes.ThetaAxis`) responsible for ticking, scaling, and formatting labels.
* **Implementation:** `lib/matplotlib/axis.py` (`Axis`, `XAxis`, `YAxis`).

### Tick
An atomic marker and text label component on an `Axis` representing a specific data value location [lib/matplotlib/axis.py:39-45]().
* **Implementation:** `lib/matplotlib/axis.py` (`Tick`).

---

## 2. Rendering and Backend Terms

### Backend
The subsystem responsible for drawing figures to a user interface window or rendering them to a file format (e.g., PDF, PNG, SVG).
* **Implementation:** `lib/matplotlib/backend_bases.py` (`FigureCanvasBase`, `RendererBase`), along with specific implementations in `lib/matplotlib/backends/`.

```mermaid
graph TD
    A["Figure"] -->|renders via| B["FigureCanvasBase"]
    B -->|delegates drawing to| C["RendererBase"]
    C -->|rasterizes via| D["_image.resample (AGG C++)"]
    C -->|vectorizes via| E["Backend Specifics (PDF/SVG/PS)"]
```
> Sources: `lib/matplotlib/backend_bases.py:1-26`, `lib/matplotlib/image.py:109-110`

### FigureCanvasBase
The abstraction layer that separates the `.Figure` from backend-specific drawing areas or user interface widget classes [lib/matplotlib/backend_bases.py:8-10]().
* **Implementation:** `lib/matplotlib/backend_bases.py` (`FigureCanvasBase`).

### RendererBase
The abstract base class handling primitive drawing operations such as `draw_path`, `draw_image`, and `draw_text` [lib/matplotlib/backend_bases.py:5-6, 134-153]().
* **Implementation:** `lib/matplotlib/backend_bases.py` (`RendererBase`).

### AGG (Anti-Grain Geometry)
The high-performance C++ 2D vector graphics and rasterization engine used by the default user-interface and raster file backends.
* **Implementation:** C++ extensions located in `src/` and wrapped via `lib/matplotlib/backends/backend_agg.py`.

---

## 3. Data Mapping and Styling Terms

### Colormap
A mapping from scalar data values (typically normalized to the range `[0, 1]`) to RGBA colors [lib/matplotlib/colors.py:8-15]().
* **Implementation:** `lib/matplotlib/colors.py` (`Colormap`, `LinearSegmentedColormap`, `ListedColormap`).

### Normalize
A data transformation helper class that scales scalar data values into the interval `[0, 1]` before colormap lookup [lib/matplotlib/colors.py:10-12]().
* **Implementation:** `lib/matplotlib/colors.py` (`Normalize`).

### rcParams
A global dictionary-like runtime configuration structure holding default styling and behavior properties loaded from `matplotlibrc` files [lib/matplotlib/__init__.py:71-73]().
* **Implementation:** `lib/matplotlib/__init__.py` (`rcParams`), defined and validated in `lib/matplotlib/rcsetup.py`.

---

## 4. Transforms and Geometry Terms

### Transformation (Transform)
The coordinate system mapping machinery that translates coordinates between data space, axes space, figure space, and display (pixel) space.
* **Implementation:** `lib/matplotlib/transforms.py` (`Transform`, `Affine2D`, `Bbox`).

```mermaid
graph LR
    A["Data Coordinates"] -->|Data Transform| B["Transformed Coordinates"]
    B -->|Axes/Figure Transform| C["Display / Pixel Coordinates"]
```
> Sources: `lib/mpl_toolkits/mplot3d/axes3d.py:12-31`, `lib/matplotlib/transforms.py`

### Path
A collection of vertices and connection codes (such as `MOVETO`, `LINETO`, `CURVE3`, `CLOSEPOLY`) defining compound 2D vector shapes.
* **Implementation:** `lib/matplotlib/path.py` (`Path`).

---

## 5. UI and Interactive Terms

### Gcf (Manager of Figures)
The internal singleton registry tracking all open figures, their canvases, and window managers across pyplot and interactive backends [lib/matplotlib/backend_bases.py:52]().
* **Implementation:** `lib/matplotlib/_pylab_helpers.py` (`Gcf`).

### ToolManager / Tool
The modular toolbar and command action infrastructure handling interactive actions (such as zoom, pan, save, and custom user tools) independently of underlying GUI frameworks [lib/matplotlib/backend_bases.py:50, 53]().
* **Implementation:** `lib/matplotlib/backend_managers.py` (`ToolManager`), `lib/matplotlib/backend_tools.py`.

---

Sources: 
- `lib/matplotlib/__init__.py:38-73`
- `lib/matplotlib/artist.py`
- `lib/matplotlib/axes/_axes.py:89-98`
- `lib/matplotlib/axis.py:39-45`
- `lib/matplotlib/backend_bases.py:1-53, 134-153`
- `lib/matplotlib/figure.py:4-5`
- `lib/matplotlib/colors.py:8-15`
- `lib/matplotlib/transforms.py`
- `lib/matplotlib/path.py`
- `lib/matplotlib/_pylab_helpers.py`
- `lib/matplotlib/backend_managers.py`
- `lib/matplotlib/backend_tools.py`
- `lib/mpl_toolkits/mplot3d/axes3d.py:12-31`