<!-- source: DeepWiki mcp.deepwiki.com · repo matplotlib/matplotlib · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ci/schemas/README.md](ci/schemas/README.md)
- [ci/schemas/circleciconfig.json](ci/schemas/circleciconfig.json)
- [ci/schemas/codecov.json](ci/schemas/codecov.json)
- [ci/schemas/conda-environment.json](ci/schemas/conda-environment.json)
- [ci/schemas/github-funding.json](ci/schemas/github-funding.json)
- [ci/schemas/github-issue-config.json](ci/schemas/github-issue-config.json)
- [ci/schemas/github-issue-forms.json](ci/schemas/github-issue-forms.json)
- [ci/schemas/pull-request-labeler-5.json](ci/schemas/pull-request-labeler-5.json)
- [ci/schemas/vendor_schemas.py](ci/schemas/vendor_schemas.py)
- [doc/release/next_whats_new/README.rst](doc/release/next_whats_new/README.rst)
- [galleries/examples/color/color_demo.py](galleries/examples/color/color_demo.py)
- [galleries/examples/text_labels_and_annotations/line_with_text.py](galleries/examples/text_labels_and_annotations/line_with_text.py)
- [galleries/examples/text_labels_and_annotations/multiline.py](galleries/examples/text_labels_and_annotations/multiline.py)
- [galleries/examples/ticks/date.py](galleries/examples/ticks/date.py)
- [galleries/users_explain/artists/index.rst](galleries/users_explain/artists/index.rst)
- [galleries/users_explain/artists/paths.py](galleries/users_explain/artists/paths.py)
- [galleries/users_explain/axes/arranging_axes.py](galleries/users_explain/axes/arranging_axes.py)
- [galleries/users_explain/axes/axes_intro.rst](galleries/users_explain/axes/axes_intro.rst)
- [galleries/users_explain/axes/axes_scales.py](galleries/users_explain/axes/axes_scales.py)
- [galleries/users_explain/figure/backends.rst](galleries/users_explain/figure/backends.rst)
- [galleries/users_explain/figure/event_handling.rst](galleries/users_explain/figure/event_handling.rst)
- [galleries/users_explain/figure/figure_intro.rst](galleries/users_explain/figure/figure_intro.rst)
- [galleries/users_explain/figure/interactive.rst](galleries/users_explain/figure/interactive.rst)
- [galleries/users_explain/figure/interactive_guide.rst](galleries/users_explain/figure/interactive_guide.rst)
- [galleries/users_explain/figure/writing_a_backend_pyplot_interface.rst](galleries/users_explain/figure/writing_a_backend_pyplot_interface.rst)
- [galleries/users_explain/quick_start.py](galleries/users_explain/quick_start.py)
- [lib/matplotlib/axes/_axes.py](lib/matplotlib/axes/_axes.py)
- [lib/matplotlib/axes/_base.py](lib/matplotlib/axes/_base.py)
- [lib/matplotlib/axis.py](lib/matplotlib/axis.py)
- [lib/matplotlib/figure.py](lib/matplotlib/figure.py)
- [lib/matplotlib/gridspec.py](lib/matplotlib/gridspec.py)
- [lib/matplotlib/pyplot.py](lib/matplotlib/pyplot.py)
- [lib/matplotlib/tests/test_axes.py](lib/matplotlib/tests/test_axes.py)
- [lib/matplotlib/tests/test_figure.py](lib/matplotlib/tests/test_figure.py)
- [lib/matplotlib/tests/test_gridspec.py](lib/matplotlib/tests/test_gridspec.py)
- [lib/mpl_toolkits/mplot3d/art3d.py](lib/mpl_toolkits/mplot3d/art3d.py)
- [lib/mpl_toolkits/mplot3d/axes3d.py](lib/mpl_toolkits/mplot3d/axes3d.py)
- [lib/mpl_toolkits/mplot3d/axis3d.py](lib/mpl_toolkits/mplot3d/axis3d.py)
- [lib/mpl_toolkits/mplot3d/proj3d.py](lib/mpl_toolkits/mplot3d/proj3d.py)
- [lib/mpl_toolkits/mplot3d/tests/baseline_images/test_axes3d/axis_positions_inverted.png](lib/mpl_toolkits/mplot3d/tests/baseline_images/test_axes3d/axis_positions_inverted.png)
- [lib/mpl_toolkits/mplot3d/tests/test_art3d.py](lib/mpl_toolkits/mplot3d/tests/test_art3d.py)
- [lib/mpl_toolkits/mplot3d/tests/test_axes3d.py](lib/mpl_toolkits/mplot3d/tests/test_axes3d.py)

</details>



## Purpose and Scope

Matplotlib is a comprehensive library for creating static, animated, and interactive visualizations in Python. This page provides a high-level introduction to Matplotlib's architecture, major subsystems, and design philosophy. It outlines how user requests flow from high-level APIs down to concrete rendering backends, and links to specialized child pages for deeper technical details.

For detailed information on setting up the environment and exploring the codebase layout, see the child pages:
- [Getting Started and Installation](#1.1)
- [Repository Layout](#1.2)

Sources: [lib/matplotlib/__init__.py:1-102](), [lib/matplotlib/pyplot.py:1-42]()

## Getting Started and Installation

Getting Matplotlib running involves satisfying core Python dependencies, configuring build tools such as Meson, and setting up development or user environments. For comprehensive instructions covering installation options, dependency management, building from source with Meson, environment variables, and quick-start usage patterns, refer to [Getting Started and Installation](#1.1).

Sources: [README.md:1-60]()

## Repository Layout

The Matplotlib codebase is structured into core Python packages, C++ extension modules, documentation galleries, testing suites, and continuous integration pipelines. For a detailed breakdown of directories such as `lib/matplotlib`, `lib/mpl_toolkits`, `src/` C++ extensions, `extern/agg24-svn`, `galleries/`, `doc/`, `tools/`, and `ci/`, see [Repository Layout](#1.2).

Sources: [README.md:61-73]()

## Design Philosophy

Matplotlib provides two complementary interfaces to cater to both interactive exploration and complex application development:

1. **State-Based Interface** (`matplotlib.pyplot`): A MATLAB-like procedural API that implicitly manages figures and axes for rapid scripting and interactive analysis [lib/matplotlib/pyplot.py:8-42]().
2. **Object-Oriented Interface** (`Figure`, `Axes`, `Artist` classes): An explicit API offering direct control over the scene graph, ideal for embedded applications, complex multi-plot layouts, and fine-grained property tuning [lib/matplotlib/figure.py:1-27](), [lib/matplotlib/axes/_axes.py:87-109]().

Both paradigms rely on the same underlying object model; `pyplot` functions simply maintain global state and delegate calls to the active object-oriented instances.

Sources: [lib/matplotlib/__init__.py:20-26](), [lib/matplotlib/pyplot.py:8-42]()

## System Architecture

```mermaid
graph TB
    subgraph "User Code"
        UserPyplot["matplotlib.pyplot"]
        UserOO["Figure and Axes OO API"]
    end
    
    subgraph "Scene Graph Layer"
        Figure["matplotlib.figure.Figure"]
        Axes["matplotlib.axes._axes.Axes"]
        Artists["matplotlib.artist.Artist"]
    end
    
    subgraph "Processing Layer"
        Transforms["matplotlib.transforms"]
        Colors["matplotlib.colors"]
        Ticker["matplotlib.ticker"]
    end
    
    subgraph "Configuration"
        RcParams["matplotlib.rcParams"]
        RcSetup["matplotlib.rcsetup"]
    end
    
    subgraph "Backend Abstraction"
        FigureCanvas["matplotlib.backend_bases.FigureCanvasBase"]
        Renderer["matplotlib.backend_bases.RendererBase"]
    end
    
    subgraph "Output Layer"
        GUIBackends["GUI Backends"]
        FileBackends["File Backends"]
        CPPCore["C++ Core and AGG"]
    end
    
    UserPyplot --> Figure
    UserOO --> Figure
    Figure --> Axes
    Axes --> Artists
    
    Artists --> Transforms
    Artists --> Colors
    Axes --> Ticker
    
    RcParams -.configures.-> Figure
    RcParams -.configures.-> Axes
    RcSetup --> RcParams
    
    Figure --> FigureCanvas
    FigureCanvas --> Renderer
    
    Renderer --> GUIBackends
    Renderer --> FileBackends
    GUIBackends --> CPPCore
    FileBackends --> CPPCore
```

**Diagram: Matplotlib System Architecture**

The architecture is layered to decouple high-level plotting logic from hardware-specific rendering:
1. **User Code Layer**: Entry points via `pyplot` or explicit OO calls.
2. **Scene Graph Layer**: Hierarchical containment of visual elements (`Figure` → `Axes` → `Artist`).
3. **Processing Layer**: Coordinate transformations, color normalization, and tick locator algorithms.
4. **Configuration Layer**: Global configuration management through `rcParams` and validation logic.
5. **Backend Abstraction Layer**: Standardized canvas and renderer interfaces.
6. **Output Layer**: Concrete GUI windows, vector documents, and rasterized images backed by C++ extensions.

Sources: [lib/matplotlib/__init__.py:28-68](), [lib/matplotlib/figure.py:1-27](), [lib/matplotlib/backend_bases.py:1-26]()

## Core Scene Graph

```mermaid
graph TB
    Figure["matplotlib.figure.Figure"]
    Axes["matplotlib.axes._axes.Axes"]
    XAxis["matplotlib.axis.XAxis"]
    YAxis["matplotlib.axis.YAxis"]
    Line2D["matplotlib.lines.Line2D"]
    Patch["matplotlib.patches.Patch"]
    Text["matplotlib.text.Text"]
    Collection["matplotlib.collections.Collection"]
    
    Figure --> Axes
    Axes --> XAxis
    Axes --> YAxis
    Axes --> Line2D
    Axes --> Patch
    Axes --> Text
    Axes --> Collection
```

**Diagram: Scene Graph Hierarchy**

All visual components inherit from the base `Artist` class [lib/matplotlib/artist.py:1-21](). The primary top-level container is the `Figure`, which manages one or more `Axes` areas [lib/matplotlib/figure.py:118-154](). Each `Axes` governs its own coordinate system, axis tick managers (`XAxis`, `YAxis`), and child drawing primitives such as lines, patches, text, and collections [lib/matplotlib/axes/_axes.py:87-109]().

Sources: [lib/matplotlib/figure.py:118-154](), [lib/matplotlib/axes/_axes.py:87-109](), [lib/matplotlib/artist.py:1-21]()

## Configuration System

Matplotlib's appearance and operational defaults are governed by a centralized configuration dictionary (`rcParams`) validated via `rcsetup` [lib/matplotlib/__init__.py:661-1060](), [lib/matplotlib/rcsetup.py:1-14](). Settings can be customized system-wide, via user configuration files (`matplotlibrc`), or overridden dynamically at runtime using `matplotlib.rc_context`.

Sources: [lib/matplotlib/__init__.py:661-1060](), [lib/matplotlib/rcsetup.py:1-70]()

## Backend System

The rendering pipeline interfaces with concrete display targets through abstract canvas and renderer base classes (`FigureCanvasBase`, `RendererBase`) defined in `backend_bases.py` [lib/matplotlib/backend_bases.py:1-26](). Backends are categorized into interactive GUI implementations (such as Qt, Tk, Wx) and non-interactive file format generators (such as AGG for PNG, PDF, PS, and SVG).

Sources: [lib/matplotlib/backend_bases.py:1-26](), [lib/matplotlib/backend_bases.py:134-298](), [lib/matplotlib/backends/backend_agg.py:1-10]()

---

