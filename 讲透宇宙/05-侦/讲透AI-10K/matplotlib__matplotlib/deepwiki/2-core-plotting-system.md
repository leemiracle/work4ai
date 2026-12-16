<!-- source: DeepWiki mcp.deepwiki.com · repo matplotlib/matplotlib · page 2 Core Plotting System · fetched 2026-11-19 -->

# Core Plotting System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/release/next_whats_new/fig_anchored_offsetbox.rst](doc/release/next_whats_new/fig_anchored_offsetbox.rst)
- [lib/matplotlib/artist.py](lib/matplotlib/artist.py)
- [lib/matplotlib/axes/_axes.py](lib/matplotlib/axes/_axes.py)
- [lib/matplotlib/axes/_base.py](lib/matplotlib/axes/_base.py)
- [lib/matplotlib/axis.py](lib/matplotlib/axis.py)
- [lib/matplotlib/collections.py](lib/matplotlib/collections.py)
- [lib/matplotlib/figure.py](lib/matplotlib/figure.py)
- [lib/matplotlib/gridspec.py](lib/matplotlib/gridspec.py)
- [lib/matplotlib/hatch.py](lib/matplotlib/hatch.py)
- [lib/matplotlib/legend.py](lib/matplotlib/legend.py)
- [lib/matplotlib/legend_handler.py](lib/matplotlib/legend_handler.py)
- [lib/matplotlib/lines.py](lib/matplotlib/lines.py)
- [lib/matplotlib/offsetbox.py](lib/matplotlib/offsetbox.py)
- [lib/matplotlib/patches.py](lib/matplotlib/patches.py)
- [lib/matplotlib/patheffects.py](lib/matplotlib/patheffects.py)
- [lib/matplotlib/pyplot.py](lib/matplotlib/pyplot.py)
- [lib/matplotlib/tests/test_axes.py](lib/matplotlib/tests/test_axes.py)
- [lib/matplotlib/tests/test_bbox_tight.py](lib/matplotlib/tests/test_bbox_tight.py)
- [lib/matplotlib/tests/test_collections.py](lib/matplotlib/tests/test_collections.py)
- [lib/matplotlib/tests/test_figure.py](lib/matplotlib/tests/test_figure.py)
- [lib/matplotlib/tests/test_gridspec.py](lib/matplotlib/tests/test_gridspec.py)
- [lib/matplotlib/tests/test_legend.py](lib/matplotlib/tests/test_legend.py)
- [lib/matplotlib/tests/test_lines.py](lib/matplotlib/tests/test_lines.py)
- [lib/matplotlib/tests/test_offsetbox.py](lib/matplotlib/tests/test_offsetbox.py)
- [lib/matplotlib/tests/test_patches.py](lib/matplotlib/tests/test_patches.py)
- [lib/matplotlib/tests/test_patheffects.py](lib/matplotlib/tests/test_patheffects.py)
- [lib/matplotlib/tests/test_text.py](lib/matplotlib/tests/test_text.py)
- [lib/matplotlib/text.py](lib/matplotlib/text.py)
- [lib/mpl_toolkits/mplot3d/art3d.py](lib/mpl_toolkits/mplot3d/art3d.py)
- [lib/mpl_toolkits/mplot3d/axes3d.py](lib/mpl_toolkits/mplot3d/axes3d.py)
- [lib/mpl_toolkits/mplot3d/axis3d.py](lib/mpl_toolkits/mplot3d/axis3d.py)
- [lib/mpl_toolkits/mplot3d/proj3d.py](lib/mpl_toolkits/mplot3d/proj3d.py)
- [lib/mpl_toolkits/mplot3d/tests/baseline_images/test_axes3d/axis_positions_inverted.png](lib/mpl_toolkits/mplot3d/tests/baseline_images/test_axes3d/axis_positions_inverted.png)
- [lib/mpl_toolkits/mplot3d/tests/test_art3d.py](lib/mpl_toolkits/mplot3d/tests/test_art3d.py)
- [lib/mpl_toolkits/mplot3d/tests/test_axes3d.py](lib/mpl_toolkits/mplot3d/tests/test_axes3d.py)

</details>



This page provides a high-level overview of the core plotting abstractions and scene graph architecture in Matplotlib. The plotting system is structured around a hierarchical container model rooted in the `Figure` and `Axes` classes, populated by visual elements inheriting from the `Artist` base class, and governed by transformation, path, and layout engines.

As a parent page, this section introduces the major subsystems and links to detailed child pages for deeper technical exploration.

## Figure, Axes, and Artist Hierarchy

The core plotting architecture relies on a strict container hierarchy. At the top of the scene graph is the `Figure` container (or `SubFigure`), which holds one or more `Axes` instances where individual plots are rendered. Everything visible in a figure—including lines, patches, text, and ticks—is an instance of the `Artist` base class defined in `[lib/matplotlib/artist.py:153-200]()`.

Container objects manage collections of child artists, propagate rendering commands, and handle state flags such as the `stale` property (`[lib/matplotlib/artist.py:400-420]()`) which coordinates efficient redraw cycles.

**Title: Core Plotting System Code Entity Mapping**
```mermaid
graph TD
    Artist["ArtistBase <br/>lib/matplotlib/artist.py"] --> FigureBase["FigureBase / Figure <br/>lib/matplotlib/figure.py"]
    Artist --> AxesBase["_AxesBase / Axes <br/>lib/matplotlib/axes/_base.py"]
    FigureBase --> SubFigure["SubFigure <br/>lib/matplotlib/figure.py"]
    AxesBase --> AxesObj["Axes <br/>lib/matplotlib/axes/_axes.py"]
    AxesObj --> AxisObj["XAxis / YAxis <br/>lib/matplotlib/axis.py"]
    AxesObj --> SpineObj["Spine <br/>lib/matplotlib/spines.py"]
```

For detailed explanations of the container hierarchy, container management, and the `Artist` base class system, see [Figure, Axes, and Artist Hierarchy](#2.1).

Sources: `[lib/matplotlib/artist.py:153-200]()`, `[lib/matplotlib/figure.py:183-196]()`, `[lib/matplotlib/axes/_axes.py:89-111]()`

## pyplot State-Based Interface

To facilitate interactive usage and quick script writing, Matplotlib provides `matplotlib.pyplot`, a state-based interface that mimics MATLAB plotting commands (`[lib/matplotlib/pyplot.py:9-42]()`). Behind the scenes, `pyplot` manages an implicit figure and axes state via a figure manager registry (`_pylab_helpers`), automatically creating figures and tracking the "current axes" (`gca()`).

While `pyplot` is ideal for interactive sessions, complex or modular applications should utilize the explicit object-oriented API (`Figure` and `Axes` methods).

For documentation on the MATLAB-like pyplot interface, figure manager registry, and its relationship to the object-oriented API, see [pyplot State-Based Interface](#2.2).

Sources: `[lib/matplotlib/pyplot.py:9-42]()`

## Artist Classes

Concrete implementations of the `Artist` base class handle specific types of visual primitives and collections. These include `Line2D` for line plots (`[lib/matplotlib/lines.py:1-3]`), `Patch` and its subclasses (`Rectangle`, `Circle`, `Polygon`) for 2D filled shapes (`[lib/matplotlib/patches.py:1-3]()`), `Text` for annotations (`[lib/matplotlib/text.py:1-3]()`), and high-performance `Collection` classes (`LineCollection`, `PathCollection`, `PolyCollection`) for rendering large batches of similar graphical elements efficiently (`[lib/matplotlib/collections.py:1-10]()`). Additional specialized artists include images (`_ImageBase`), legends, tables, and containers (`BarContainer`, `ErrorbarContainer`).

**Title: Concrete Artist Implementation Map**
```mermaid
graph LR
    Artist["Artist <br/>lib/matplotlib/artist.py"] --> Line["Line2D <br/>lib/matplotlib/lines.py"]
    Artist --> Patch["Patch <br/>lib/matplotlib/patches.py"]
    Artist --> Text["Text <br/>lib/matplotlib/text.py"]
    Artist --> Coll["Collection <br/>lib/matplotlib/collections.py"]
    Artist --> Img["_ImageBase <br/>lib/matplotlib/image.py"]
```

For a comprehensive catalog of concrete Artist implementations and marker specifications, see [Artist Classes](#2.3).

Sources: `[lib/matplotlib/lines.py:1-3]`, `[lib/matplotlib/patches.py:1-3]()`, `[lib/matplotlib/text.py:1-3]()`, `[lib/matplotlib/collections.py:1-10]()`

## Transformation System

Matplotlib's transformation engine manages coordinate conversions across multiple spaces (data coordinates, axes fraction coordinates, figure coordinates, and display pixel coordinates). The transform tree combines affine and non-affine transformations (`Affine2D`, `Bbox`, `TransformedPath`) and powers specialized projections such as polar and geographical coordinate systems.

For an in-depth explanation of the transform tree, coordinate systems, and projection handlers, see [Transformation System](#2.4).

Sources: `[lib/matplotlib/transforms.py:1-50]()`

## Path System

Vector graphics and geometric outlines in Matplotlib are constructed using `Path` objects. A `Path` encapsulates vertices and vertex control codes (`MOVETO`, `LINETO`, `CURVE3`, `CURVE4`, `CLOSEPOLY`) that define polygonal and Bézier-based shapes. The path processing pipeline handles operations such as clipping, interpolation, simplification, and bounding-box calculations.

For details on Path objects, vertex codes, Bézier utilities, and geometric operations, see [Path System](#2.5).

Sources: `[lib/matplotlib/path.py:1-50]()`

## Layout Engines

To automatically organize and space figures containing multiple subplots, Matplotlib employs layout engines. These include constrained layout (`ConstrainedLayoutEngine`), tight layout (`TightLayoutEngine`), legacy `GridSpec` integration, and precise bounding-box computation algorithms.

For documentation on layout engine APIs, gridspec interactions, and tight bounding boxes, see [Layout Engines](#2.6).

Sources: `[lib/matplotlib/layout_engine.py:1-40]()`, `[lib/matplotlib/gridspec.py:1-30]()`

---

