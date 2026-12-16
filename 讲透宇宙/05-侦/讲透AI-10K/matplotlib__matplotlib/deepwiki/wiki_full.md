# Page: Overview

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

# Page: Getting Started and Installation

# Getting Started and Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/labeler.yml](.github/labeler.yml)
- [.github/workflows/good-first-issue.yml](.github/workflows/good-first-issue.yml)
- [.github/workflows/nightlies.yml](.github/workflows/nightlies.yml)
- [LICENSE/LICENSE_SOLARIZED](LICENSE/LICENSE_SOLARIZED)
- [ci/check_version_number.py](ci/check_version_number.py)
- [ci/check_wheel_licenses.py](ci/check_wheel_licenses.py)
- [ci/export_sdist_name.py](ci/export_sdist_name.py)
- [ci/minver-requirements.txt](ci/minver-requirements.txt)
- [doc/api/next_api_changes/development/31740_REC.rst](doc/api/next_api_changes/development/31740_REC.rst)
- [doc/install/dependencies.rst](doc/install/dependencies.rst)
- [doc/release/next_whats_new/README.rst](doc/release/next_whats_new/README.rst)
- [doc/release/next_whats_new/minimum_macos.rst](doc/release/next_whats_new/minimum_macos.rst)
- [environment.yml](environment.yml)
- [extern/meson.build](extern/meson.build)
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
- [meson.build](meson.build)
- [pyproject.toml](pyproject.toml)
- [subprojects/freetype2.wrap](subprojects/freetype2.wrap)
- [subprojects/harfbuzz.wrap](subprojects/harfbuzz.wrap)
- [subprojects/libraqm.wrap](subprojects/libraqm.wrap)
- [subprojects/packagefiles/0001-Don-t-force-any-diagnostics-to-be-errors.patch](subprojects/packagefiles/0001-Don-t-force-any-diagnostics-to-be-errors.patch)
- [subprojects/packagefiles/freetype-2.14.1-static-harfbuzz.patch](subprojects/packagefiles/freetype-2.14.1-static-harfbuzz.patch)
- [subprojects/packagefiles/freetype-2.14.1-wasm-visibility.patch](subprojects/packagefiles/freetype-2.14.1-wasm-visibility.patch)
- [subprojects/sheenbidi.wrap](subprojects/sheenbidi.wrap)

</details>



This page covers the technical procedures for installing Matplotlib, managing its runtime and build-time dependencies, configuring the Meson-based compilation backend, and initializing quick-start usage patterns.

---

## 1. Installation Options & Environment Setup

Matplotlib can be installed via standard Python packaging tools (`pip`) or scientific distribution channels (`conda`). For developers working directly with the repository, editable installs combined with a virtual environment are standard.

### Conda Environment Configuration
The repository provides an `environment.yml` specification file to provision a full development environment containing all mandatory runtime dependencies, documentation tools, and test packages [environment.yml:1-32]():

```bash
conda env create -f environment.yml
conda activate mpl-dev
pip install --verbose --no-build-isolation --group dev --editable .
```

### Pyproject Specification
Package metadata, minimum Python version requirements (`>=3.12`), and project build systems are declared in `pyproject.toml` [pyproject.toml:1-62](). The build backend relies on `meson-python` [pyproject.toml:53-54]().

```mermaid
graph TD
    subgraph "Configuration & Setup"
        PT["pyproject.toml"] -->|Defines Metadata & Deps| MB["meson.build"]
        EY["environment.yml"] -->|Conda Setup| CE["mpl-dev Environment"]
    end
    subgraph "Build System"
        MB -->|Invokes| MP["mesonpy (build-backend)"]
        MP -->|Subprojects / Wraps| EM["extern/meson.build"]
        EM -->|Vendors / Links| C_LIBS["FreeType & Qhull"]
    end
    PT -->|Runtime Dependencies| RT["Python Runtime >=3.12"]
```
Sources: `pyproject.toml:1-62`, `meson.build:1-35`, `extern/meson.build:1-82`, `environment.yml:8-32`.

---

## 2. Dependencies & Vendored Libraries

Matplotlib requires several core Python libraries for array manipulation, geometry calculations, text handling, and layout management [doc/install/dependencies.rst:16-33]().

### Mandatory Runtime Dependencies
Defined under the `[project]` dependencies table in `pyproject.toml` [pyproject.toml:30-40]() and documented in `doc/install/dependencies.rst` [doc/install/dependencies.rst:16-33]():
* `contourpy` ($\ge 1.2.1$) — Contour calculation engine.
* `cycler` ($\ge 0.12.0$) — Composable style cycler.
* `fonttools` ($\ge 4.28.2$) — Font inspection and manipulation.
* `kiwisolver` ($\ge 1.3.1$) — Fast implementation of the Cassowary constraint solver for layout engines.
* `numpy` ($\ge 2.0$) — Fundamental array processing backbone.
* `packaging` ($\ge 23.2$) — Version parsing utilities.
* `pillow` ($\ge 9.0$) — Image processing operations and raster backends.
* `pyparsing` ($\ge 3.0$) — Grammar parsing for mathtext.
* `python-dateutil` ($\ge 2.7$) — Extended date/time parsing.

### C Libraries and Vendoring
Matplotlib bundles or links against core C rendering and geometric libraries [doc/install/dependencies.rst:110-121]():
* **Agg**: The Anti-Grain Geometry C++ rasterization engine, included directly within the source tree (`extern/agg24-svn`) [doc/install/dependencies.rst:112](), [meson.build:14]().
* **FreeType**: Font rasterization library (`>= 2.3`) [doc/install/dependencies.rst:116]().
* **Qhull**: Computational geometry library for Delaunay triangulations (`>= 8.0.2`) [doc/install/dependencies.rst:117]().

By default, Matplotlib downloads and builds its own static copies of `FreeType` and `Qhull` via Meson subprojects [doc/install/dependencies.rst:127](), [extern/meson.build:9-81]().

Sources: `pyproject.toml:30-40`, `doc/install/dependencies.rst:16-121`, `extern/meson.build:9-81`.

---

## 3. Build System & Meson Configuration

Matplotlib utilizes the `Meson` build system (`meson.build`) paired with `meson-python` (`pyproject.toml`) [pyproject.toml:53-54](), [meson.build:1-35](). 

### Forcing System Libraries
To bypass vendored subprojects and link against system-installed versions of `FreeType` or `Qhull`, configuration flags are passed via `meson-python` during the `pip install` phase [doc/install/dependencies.rst:135-144]():

```bash
python -m pip install \
  --config-settings=setup-args="-Dsystem-freetype=true" \
  --config-settings=setup-args="-Dsystem-qhull=true" \
  .
```

The underlying Meson configuration logic handles compiler discovery and optional package integration in `extern/meson.build` [extern/meson.build:9-81]():
* `freetype_proj = subproject(...)` or `dependency('freetype2', ...)`
* `qhull_proj = subproject(...)` or `dependency('qhull_r', ...)`

Sources: `pyproject.toml:53-62`, `meson.build:1-35`, `extern/meson.build:9-81`, `doc/install/dependencies.rst:132-191`.

---

## 4. Quick-Start Usage & Architecture Entry Point

Once installed, visualization scripts rely on importing `matplotlib.pyplot` alongside numerical libraries like `numpy` [galleries/users_explain/quick_start.py:16-17]().

### Basic Execution Flow
The following diagram links natural language plotting concepts directly to code entities (`matplotlib.pyplot`, `Figure`, `Axes`, and canvas backends):

```mermaid
graph TD
    subgraph "User Code Entrypoint"
        U1["matplotlib.pyplot.subplots()"] -->|Instantiates| F["matplotlib.figure.Figure"]
        F -->|Contains| AX["matplotlib.axes.Axes"]
        AX -->|Draws Artists| L["matplotlib.lines.Line2D"]
    end
    subgraph "Event Loop & Rendering"
        U1 -->|Initializes Canvas| CB["matplotlib.backend_bases.FigureCanvasBase"]
        CB -->|Starts Event Loop| EL["FigureCanvasBase.start_event_loop()"]
        EL -->|Delegates to GUI| BE["QtAgg / WxAgg / GTK4Agg Backend"]
    end
```
Sources: `galleries/users_explain/quick_start.py:30-36`, `galleries/users_explain/figure/interactive_guide.rst:109-111`, `galleries/users_explain/figure/interactive.rst:21-28`.

### Core Usage Example
A minimal script demonstrates object-oriented figure creation, data plotting via `Axes.plot`, and interactive window display using `pyplot.show()` [galleries/users_explain/quick_start.py:30-36]():

```python
import matplotlib.pyplot as plt
import numpy as np

# Create a figure containing a single Axes.
fig, ax = plt.subplots()

# Plot coordinate arrays on the Axes object.
ax.plot([1, 2, 3, 4], [1, 4, 2, 3])

# Display the figure window and launch backend event loop.
plt.show()
```

### Interactive IPython Integration
For interactive sessions, initializing the backend via IPython magic ensures that the GUI toolkit's event loop timeshares correctly with the command prompt [galleries/users_explain/figure/interactive.rst:65-84]():

```ipython
In [1]: %matplotlib
Using matplotlib backend: QtAgg

In [2]: import matplotlib.pyplot as plt

In [3]: fig, ax = plt.subplots()

In [4]: ax.plot(range(5))
```

Sources: `galleries/users_explain/quick_start.py:30-36`, `galleries/users_explain/figure/interactive.rst:65-121`, `galleries/users_explain/figure/interactive_guide.rst:109-111`.

---

# Page: Repository Layout

# Repository Layout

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
- [extern/agg24-svn/include/agg_color_gray.h](extern/agg24-svn/include/agg_color_gray.h)
- [extern/agg24-svn/include/agg_color_rgba.h](extern/agg24-svn/include/agg_color_rgba.h)
- [extern/agg24-svn/include/agg_pixfmt_gray.h](extern/agg24-svn/include/agg_pixfmt_gray.h)
- [extern/agg24-svn/include/agg_pixfmt_rgb.h](extern/agg24-svn/include/agg_pixfmt_rgb.h)
- [extern/agg24-svn/include/agg_pixfmt_rgba.h](extern/agg24-svn/include/agg_pixfmt_rgba.h)
- [extern/meson.build](extern/meson.build)
- [src/_image_resample.h](src/_image_resample.h)
- [src/agg_workaround.h](src/agg_workaround.h)
- [src/array.h](src/array.h)
- [subprojects/freetype2.wrap](subprojects/freetype2.wrap)
- [subprojects/harfbuzz.wrap](subprojects/harfbuzz.wrap)
- [subprojects/libraqm.wrap](subprojects/libraqm.wrap)
- [subprojects/packagefiles/0001-Don-t-force-any-diagnostics-to-be-errors.patch](subprojects/packagefiles/0001-Don-t-force-any-diagnostics-to-be-errors.patch)
- [subprojects/packagefiles/freetype-2.14.1-static-harfbuzz.patch](subprojects/packagefiles/freetype-2.14.1-static-harfbuzz.patch)
- [subprojects/packagefiles/freetype-2.14.1-wasm-visibility.patch](subprojects/packagefiles/freetype-2.14.1-wasm-visibility.patch)
- [subprojects/sheenbidi.wrap](subprojects/sheenbidi.wrap)

</details>



This page maps the architectural structure and directory layout of the Matplotlib codebase (`https://github.com/matplotlib/matplotlib`), detailing the organization of core Python packages, extension modules, bundled rendering libraries, testing frameworks, and continuous integration infrastructure.

---

## 1. Core Python Package (`lib/matplotlib/`)

The `lib/matplotlib/` directory contains the core pure-Python implementation of the library, including the state-based interface, object-oriented artist hierarchy, transformation machinery, and configuration handling.

### Key Submodules and Architectural Components
- `__init__.py`: Initializes package versioning, global configurations, and sets up local build checks [subprojects/freetype2.wrap:1-3]().
- `artist.py`: Implements the base `Artist` class, which serves as the root for all renderable visual elements in a figure.
- `axes/`: Contains the definition of `Axes` (`_base.py`, `__init__.py`), coordinate mapping, and axis management.
- `figure.py`: Implements the `Figure` container class, managing multiple axes, subplots, and canvas attachment.
- `backend_bases.py`: Defines abstract base classes `FigureCanvasBase`, `RendererBase`, and event handling loops.
- `rcsetup.py`: Manages `rcParams` validation, default values, and style configurations.

```mermaid
graph TD
    subgraph "Python Package Space"
        A["lib/matplotlib/__init__.py"] --> B["lib/matplotlib/figure.py"]
        A --> C["lib/matplotlib/artist.py"]
        B --> D["lib/matplotlib/axes/__init__.py"]
        A --> E["lib/matplotlib/backend_bases.py"]
        A --> F["lib/matplotlib/rcsetup.py"]
    end
    Sources: [subprojects/freetype2.wrap:1-3]()
```

Sources: [subprojects/freetype2.wrap:1-3]()

---

## 2. Auxiliary Toolkits (`lib/mpl_toolkits/`)

The `lib/mpl_toolkits/` directory houses specialized plotting extensions that build upon the core Matplotlib API:
- `mplot3d/`: Implements 3D perspective projection and 3D rendering artists (`Axes3D`).
- `axes_grid1/`: Provides helper classes for adjusting axes sizes, creating image grids, and adding colorbars or parasite axes.
- `axisartist/`: Implements a framework for custom, curvilinear coordinate systems and floating axes.

Sources: [README.md:1-20]()

---

## 3. C++ Extension Modules (`src/`)

Performance-critical rasterization, image resampling, text layout, and path processing algorithms are implemented as C++ extensions in the `src/` directory, exposing bindings to Python.

### Key Extension Headers
- `src/_image_resample.h`: Implements high-precision anti-aliased image resampling routines and custom gray/RGBA structs (`agg::gray64`) [src/_image_resample.h:50-60]().
- `src/agg_workaround.h`: Provides workaround blenders (`fixed_blender_rgba_plain`, `fixed_comp_op_adaptor_rgba8_plain`) and floating-point affine interpolators (`accurate_interpolator_affine_nn`) to bypass precision limitations in upstream AGG [src/agg_workaround.h:12-115]().
- `src/array.h`: Provides scalar and empty array utility wrappers (`array::scalar`, `array::empty`) that interface with NumPy array wrappers [src/array.h:1-45]().

```mermaid
graph TD
    subgraph "C++ Extension Space"
        S1["src/_image_resample.h"] -->|Implements| S2["agg::gray64"]
        S3["src/agg_workaround.h"] -->|Defines| S4["fixed_blender_rgba_plain"]
        S3 -->|Defines| S5["accurate_interpolator_affine_nn"]
        S6["src/array.h"] -->|Defines| S7["array::scalar"]
    end
    Sources: [src/_image_resample.h:50-60](), [src/agg_workaround.h:12-115](), [src/array.h:1-45]()
```

Sources: [src/_image_resample.h:50-60](), [src/agg_workaround.h:12-115](), [src/array.h:1-45]()

---

## 4. Bundled Rendering Library (`extern/agg24-svn/`)

Matplotlib bundles Anti-Grain Geometry (AGG) version 2.4 within `extern/agg24-svn/` to perform vector-to-raster conversion. 

- `extern/meson.build`: Configures bundled subprojects (`agg24-svn`), FreeType, HarfBuzz, SheenBidi, and Qhull dependencies [extern/meson.build:1-81]().
- `extern/agg24-svn/include/agg_color_rgba.h`: Defines color space orders (`order_rgba`, `order_bgra`) and the `rgba` struct [extern/agg24-svn/include/agg_color_rgba.h:37-47]().
- `extern/agg24-svn/include/agg_pixfmt_rgba.h`: Implements pixel format blenders (`blender_rgba`, `multiplier_rgba`) [extern/agg24-svn/include/agg_pixfmt_rgba.h:47-175]().

```mermaid
graph TD
    subgraph "Build and External Code Space"
        EM["extern/meson.build"] -->|Configures Subproject| F2["subprojects/freetype2.wrap"]
        EM -->|Configures Subproject| HB["subprojects/harfbuzz.wrap"]
        EM -->|Configures Subproject| SB["subprojects/sheenbidi.wrap"]
        EM -->|Includes Bundled| AGG["extern/agg24-svn/"]
    end
    Sources: [extern/meson.build:1-81](), [subprojects/freetype2.wrap:1-17](), [subprojects/sheenbidi.wrap:1-5]()
```

Sources: [extern/meson.build:1-81](), [subprojects/freetype2.wrap:1-17](), [subprojects/sheenbidi.wrap:1-5]()

---

## 5. Documentation, Galleries, Tools, and CI (`doc/`, `galleries/`, `tools/`, `ci/`)

The remaining root-level directories support building, testing, maintaining, and distributing the project:
- `doc/`: Contains Sphinx documentation sources, configuration files, and rst files.
- `galleries/`: Houses example scripts used to automatically generate the Matplotlib Example Gallery via Sphinx extensions.
- `tools/`: Contains release automation scripts, maintenance helpers, and code style checkers.
- `ci/`: Stores continuous integration pipeline workflows, service configurations, and vendored JSON schemas (`ci/schemas/vendor_schemas.py`) used for pre-commit linting without active network access [ci/schemas/vendor_schemas.py:1-25]().

Sources: [ci/schemas/vendor_schemas.py:1-25](), [README.md:30-46]()

---

# Page: Core Plotting System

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

# Page: Figure, Axes, and Artist Hierarchy

# Figure, Axes, and Artist Hierarchy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/matplotlib/axes/_axes.py](lib/matplotlib/axes/_axes.py)
- [lib/matplotlib/axes/_base.py](lib/matplotlib/axes/_base.py)
- [lib/matplotlib/axis.py](lib/matplotlib/axis.py)
- [lib/matplotlib/figure.py](lib/matplotlib/figure.py)
- [lib/matplotlib/gridspec.py](lib/matplotlib/gridspec.py)
- [lib/matplotlib/pyplot.py](lib/matplotlib/pyplot.py)
- [lib/matplotlib/spines.py](lib/matplotlib/spines.py)
- [lib/matplotlib/tests/test_artist.py](lib/matplotlib/tests/test_artist.py)
- [lib/matplotlib/tests/test_axes.py](lib/matplotlib/tests/test_axes.py)
- [lib/matplotlib/tests/test_figure.py](lib/matplotlib/tests/test_figure.py)
- [lib/matplotlib/tests/test_gridspec.py](lib/matplotlib/tests/test_gridspec.py)
- [lib/matplotlib/tests/test_spines.py](lib/matplotlib/tests/test_spines.py)
- [lib/mpl_toolkits/mplot3d/art3d.py](lib/mpl_toolkits/mplot3d/art3d.py)
- [lib/mpl_toolkits/mplot3d/axes3d.py](lib/mpl_toolkits/mplot3d/axes3d.py)
- [lib/mpl_toolkits/mplot3d/axis3d.py](lib/mpl_toolkits/mplot3d/axis3d.py)
- [lib/mpl_toolkits/mplot3d/proj3d.py](lib/mpl_toolkits/mplot3d/proj3d.py)
- [lib/mpl_toolkits/mplot3d/tests/baseline_images/test_axes3d/axis_positions_inverted.png](lib/mpl_toolkits/mplot3d/tests/baseline_images/test_axes3d/axis_positions_inverted.png)
- [lib/mpl_toolkits/mplot3d/tests/test_art3d.py](lib/mpl_toolkits/mplot3d/tests/test_art3d.py)
- [lib/mpl_toolkits/mplot3d/tests/test_axes3d.py](lib/mpl_toolkits/mplot3d/tests/test_axes3d.py)

</details>



## Purpose and Scope

This document describes the fundamental container hierarchy and `Artist` base class system that forms matplotlib's scene graph architecture. It explains how `Figure`, `Axes`, and `Artist` objects are organized, managed, and rendered to create visualizations.

For details on specific concrete implementations (such as `Line2D`, `Patch`, `Text`, etc.), see [Artist Classes](#2.3). For information on the state-based wrapper interface, see [pyplot State-Based Interface](#2.2).

Sources: `[lib/matplotlib/figure.py:1-27]()`, `[lib/matplotlib/axes/_axes.py:89-111]()`

---

## Overview of the Hierarchy

Matplotlib implements a hierarchical scene graph where containers manage collections of child elements. At the apex stands the `Figure`, which encapsulates one or more `Axes` instances representing distinct plotting areas. Each `Axes` in turn manages its own coordinate systems, axis spines, ticks, labels, and drawing primitives (`Artist` instances).

```mermaid
graph TD
    Figure["\"Figure (FigureBase)\""]
    Axes1["\"Axes (Axes)\""]
    Axes2["\"Axes (Axes)\""]
    Line2D["\"Line2D\""]
    Patch["\"Patch\""]
    Text["\"Text\""]
    Collection["\"Collection\""]
    Image["\"AxesImage\""]
    
    Figure --> Axes1
    Figure --> Axes2
    Axes1 --> Line2D
    Axes1 --> Patch
    Axes1 --> Text
    Axes2 --> Collection
    Axes2 --> Image
    
    Figure -.-> FigureArtists["\"fig.artists / fig.lines\""]
    Axes1 -.-> AxisComps["\"Axis, Ticks, Spines\""]
```

Sources: `[lib/matplotlib/figure.py:1-196]`, `[lib/matplotlib/axes/_axes.py:89-111]`, `[lib/matplotlib/axis.py:39-116]`

---

## The Artist Base Class

All visible and structural elements in a matplotlib visualization inherit from the base `Artist` class. The `Artist` base class provides the foundational protocol for rendering, transformation management, z-ordering, clipping, and hit-testing.

```mermaid
classDiagram
    class Artist {
        +draw(renderer)
        +set_visible(bool)
        +get_visible()
        +set_transform(transform)
        +get_transform()
        +set_clip_path(path)
        +set_clip_box(bbox)
        +contains(mouseevent)
        +get_children()
        +set_figure(fig)
        +get_figure()
        -stale: bool
        -_axes: Axes
    }
    
    class FigureBase {
        +patch: Rectangle
        +artists: list
        +lines: list
        +patches: list
        +texts: list
        +images: list
        +legends: list
        +subfigs: list
    }
    
    class Axes {
        +xaxis: XAxis
        +yaxis: YAxis
        +lines: list
        +patches: list
        +texts: list
        +collections: list
        +images: list
    }
    
    class Line2D {
        +set_data(x, y)
        +get_xydata()
    }
    
    class Patch {
        +get_path()
        +set_facecolor()
        +set_edgecolor()
    }
    
    class Text {
        +set_text(s)
        +get_text()
    }
    
    Artist <|-- FigureBase
    Artist <|-- Axes
    Artist <|-- Line2D
    Artist <|-- Patch
    Artist <|-- Text
    FigureBase <|-- Figure
```

### Key Artist Properties

| Property | Type | Description |
|----------|------|-------------|
| `stale` | bool | Flag indicating whether the artist requires a redraw |
| `visible` | bool | Determines if the artist is rendered |
| `zorder` | float | Drawing precedence (higher numbers render on top) |
| `alpha` | float | Transparency level ranging from 0.0 to 1.0 |
| `clip_on` | bool | Whether clipping to the axes bounding box is active |
| `transform` | Transform | Mapping between coordinate systems |
| `figure` | Figure | Reference to the root `Figure` instance |
| `axes` | Axes | Reference to the parent `Axes` instance (if applicable) |

Sources: `[lib/matplotlib/figure.py:183-196]`, `[lib/matplotlib/axes/_axes.py:89-111]`, `[lib/matplotlib/axis.py:39-116]`

---

## Figure: The Top-Level Container

The `Figure` class (implemented primarily through `FigureBase`) manages the canvas surface, layout engines, and top-level container lists.

### Figure Structure

```mermaid
graph TB
    subgraph Figure["\"Figure (FigureBase)\""]
        direction TB
        Patch["\"patch (Rectangle)\""]
        
        subgraph Lists["\"Artist Tracking Lists\""]
            LocalAxes["\"_localaxes: list[Axes]\""]
            Artists["\"artists: list\""]
            Lines["\"lines: list\""]
            Patches["\"patches: list\""]
            Texts["\"texts: list\""]
            Images["\"images: list\""]
            Subfigs["\"subfigs: list\""]
        end
        
        Canvas["\"canvas (FigureCanvasBase)\""]
        Engine["\"_layout_engine\""]
    end
```

### Figure Creation and Management Methods

- `Figure.add_axes(rect)`: Instantiates and adds an arbitrary `Axes` at normalized figure coordinates `[left, bottom, width, height]` `[lib/matplotlib/figure.py:800-1200]()`.
- `Figure.add_subplot(*args, **kwargs)`: Creates and registers a subplot grid element `[lib/matplotlib/figure.py:800-1200]()`.
- `Figure.subplots(nrows, ncols)`: Convenience helper returning a figure and an array of subplots `[lib/matplotlib/pyplot.py:34-37]()`.
- `Figure.add_subfigure(subplotspec)`: Creates a nested `SubFigure` container within a grid specification region `[lib/matplotlib/figure.py:8-11]`.

Sources: `[lib/matplotlib/figure.py:118-196]`, `[lib/matplotlib/pyplot.py:34-37]`

---

## Axes: The Plotting Area Container

The `Axes` class (`Axes` subclassing `_AxesBase`) represents an individual plotting region complete with its own coordinate systems, axis scales, ticks, and spines.

### Axes Structure

```mermaid
graph TB
    subgraph Axes["\"Axes (_AxesBase)\""]
        direction TB
        
        subgraph Core["\"Core Components\""]
            Patch["\"patch (Rectangle)\""]
            XAxis["\"xaxis (XAxis)\""]
            YAxis["\"yaxis (YAxis)\""]
            Spines["\"spines (dict)\""]
        end
        
        subgraph Collections["\"Artist Collections\""]
            Lines["\"lines: list[Line2D]\""]
            Patches["\"patches: list[Patch]\""]
            Texts["\"texts: list[Text]\""]
            CollectionsList["\"collections: list[Collection]\""]
            Images["\"images: list[AxesImage]\""]
        end
        
        subgraph Transforms["\"Coordinate Transforms\""]
            TransData["\"transData\""]
            TransAxes["\"transAxes\""]
        end
    end
```

### Axes Artist Lists and Mapping

| Container List | Associated Artist Class | Typical Creation Method |
|----------------|-------------------------|--------------------------|
| `ax.lines` | `Line2D` | `ax.plot()`, `ax.axhline()` |
| `ax.patches` | `Patch` subclasses | `ax.bar()`, `ax.fill()` |
| `ax.texts` | `Text` | `ax.text()`, `ax.annotate()` |
| `ax.collections`| `Collection` subclasses | `ax.scatter()`, `ax.pcolormesh()` |
| `ax.images` | `AxesImage` | `ax.imshow()` |
| `ax.artists` | Arbitrary `Artist` | `ax.add_artist()` |

Sources: `[lib/matplotlib/axes/_axes.py:89-111]`, `[lib/matplotlib/axes/_base.py:1-50]`

---

## Scene Graph and Drawing Order

Rendering proceeds recursively through the container hierarchy. During a draw pass, children are sorted by their `zorder` property before being passed to the backend renderer.

### Drawing Hierarchy Flow

```mermaid
graph TD
    Start["\"Figure.draw(renderer)\""] --> DrawPatch["\"Draw figure patch\""]
    DrawPatch --> LoopAxes["\"For each Axes in _localaxes\""]
    LoopAxes --> ApplyAspect["\"ax.apply_aspect()\""]
    ApplyAspect --> DrawAxesPatch["\"Draw ax.patch\""]
    DrawAxesPatch --> SortArtists["\"Sort child artists by zorder\""]
    SortArtists --> DrawArtists["\"Draw lines, patches, collections\""]
    DrawArtists --> DrawSpines["\"Draw ax.spines\""]
    DrawSpines --> DrawTicks["\"Draw xaxis and yaxis ticks/labels\""]
    DrawTicks --> DrawTitles["\"Draw titles and axis labels\""]
```

Sources: `[lib/matplotlib/figure.py:3100-3200]`, `[lib/matplotlib/axes/_base.py:3000-3100]`

---

## Artist Removal and State Management

Artists hold references to their parent containers through cleanup hooks and removal callbacks (`_remove_method`).

```python
# Calling remove() unregisters the artist from its parent collection
# [lib/matplotlib/artist.py:195-210]()
```

When an artist's properties change, it sets its `stale = True` attribute, which propagates upward through `_stale_figure_callback` to flag the parent `Figure` for a redraw.

Sources: `[lib/matplotlib/artist.py:195-250]`, `[lib/matplotlib/figure.py:66-70]`

---

## `_AxesStack`: Managing Axes Order

The `_AxesStack` helper class tracks active `Axes` instances within a `Figure`, maintaining both insertion order and the active axes index used by `pyplot.gca()` (`get_current_axes`).

```mermaid
classDiagram
    class _AxesStack {
        -_axes: dict~Axes, int~
        -_counter: itertools.count
        +as_list() list~Axes~
        +add(a: Axes)
        +remove(a: Axes)
        +bubble(a: Axes)
        +current() Axes
    }
    
    class Figure {
        -_axstack: _AxesStack
        +gca() Axes
    }
    
    Figure --> _AxesStack
```

Sources: `[lib/matplotlib/figure.py:70-116]`

---

## Container Relationships and Parent Tracking

Every artist maintains pointer references to its structural environment:

- `artist._axes`: Direct reference to the parent `Axes` instance (`None` for figure-level elements).
- `artist.axes`: Public property returning parent `Axes`.
- `artist.figure`: Property traversing upward to locate the root `Figure`.

Sources: `[lib/matplotlib/artist.py:230-290]`, `[lib/matplotlib/figure.py:232-292]`

---

## Coordinate Systems and Transforms

Containers define transform matrices converting local coordinates to display pixels:

| Container / Scope | Transform Property | Coordinate Space Description |
|-------------------|-------------------|------------------------------|
| `Figure` | `transFigure` | Normalized figure coordinates `[0, 1]` |
| `Figure` | `dpi_scale_trans` | Points to physical display pixels |
| `Axes` | `transData` | User data units to display pixels |
| `Axes` | `transAxes` | Normalized axes bounding box `[0, 1]` |
| `Axes` | `transScale` | Scale transform (e.g., logarithmic) |

Sources: `[lib/matplotlib/axes/_base.py:1000-1200]`, `[lib/matplotlib/figure.py:500-700]`

---

## Child Axes and Nested Containers

Advanced layouts require secondary, twin, or inset axes embedded within a parent `Axes`:

```mermaid
graph TD
    Parent["\"Parent Axes\""]
    TwinX["\"Twin Axes (twinx)\""]
    Inset["\"Inset Axes (inset_axes)\""]
    Secondary["\"Secondary Axis (secondary_xaxis)\""]
    
    Parent -->|"shares x-axis"| TwinX
    Parent -->|"child_axes collection"| Inset
    Parent -->|"dependent transform"| Secondary
```

Sources: `[lib/matplotlib/axes/_base.py:4600-4800]`, `[lib/matplotlib/axes/_axes.py:358-650]`

---

## Summary: Key Classes and Files

| Class Name | Module File | Core Responsibility |
|------------|-------------|---------------------|
| `Artist` | `lib/matplotlib/artist.py` | Base class for all renderable scene graph objects |
| `FigureBase` | `lib/matplotlib/figure.py` | Abstract base providing container and artist addition methods |
| `Figure` | `lib/matplotlib/figure.py` | Top-level window and canvas container |
| `SubFigure` | `lib/matplotlib/figure.py` | Nested logical figure layout region |
| `_AxesBase` | `lib/matplotlib/axes/_base.py` | Core geometry, limits, and axis transformation logic |
| `Axes` | `lib/matplotlib/axes/_axes.py` | Concrete plotting area with user-facing plotting wrappers |
| `_AxesStack` | `lib/matplotlib/figure.py` | Internal stack tracking active axes order |

Sources: `[lib/matplotlib/artist.py:1-100]`, `[lib/matplotlib/figure.py:1-120]`, `[lib/matplotlib/axes/_base.py:1-50]`, `[lib/matplotlib/axes/_axes.py:1-50]`

---

# Page: pyplot State-Based Interface

# pyplot State-Based Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/api/pyplot_summary.rst](doc/api/pyplot_summary.rst)
- [doc/api/sphinxext_figmpl_directive_api.rst](doc/api/sphinxext_figmpl_directive_api.rst)
- [doc/devel/min_dep_policy.rst](doc/devel/min_dep_policy.rst)
- [lib/matplotlib/_pylab_helpers.py](lib/matplotlib/_pylab_helpers.py)
- [lib/matplotlib/axes/_axes.py](lib/matplotlib/axes/_axes.py)
- [lib/matplotlib/axes/_base.py](lib/matplotlib/axes/_base.py)
- [lib/matplotlib/axis.py](lib/matplotlib/axis.py)
- [lib/matplotlib/figure.py](lib/matplotlib/figure.py)
- [lib/matplotlib/gridspec.py](lib/matplotlib/gridspec.py)
- [lib/matplotlib/pyplot.py](lib/matplotlib/pyplot.py)
- [lib/matplotlib/sphinxext/figmpl_directive.py](lib/matplotlib/sphinxext/figmpl_directive.py)
- [lib/matplotlib/sphinxext/plot_directive.py](lib/matplotlib/sphinxext/plot_directive.py)
- [lib/matplotlib/testing/__init__.py](lib/matplotlib/testing/__init__.py)
- [lib/matplotlib/testing/compare.py](lib/matplotlib/testing/compare.py)
- [lib/matplotlib/testing/conftest.py](lib/matplotlib/testing/conftest.py)
- [lib/matplotlib/testing/decorators.py](lib/matplotlib/testing/decorators.py)
- [lib/matplotlib/tests/conftest.py](lib/matplotlib/tests/conftest.py)
- [lib/matplotlib/tests/data/tinypages/some_plots.rst](lib/matplotlib/tests/data/tinypages/some_plots.rst)
- [lib/matplotlib/tests/test_axes.py](lib/matplotlib/tests/test_axes.py)
- [lib/matplotlib/tests/test_backend_cairo.py](lib/matplotlib/tests/test_backend_cairo.py)
- [lib/matplotlib/tests/test_backend_tk.py](lib/matplotlib/tests/test_backend_tk.py)
- [lib/matplotlib/tests/test_backends_interactive.py](lib/matplotlib/tests/test_backends_interactive.py)
- [lib/matplotlib/tests/test_compare_images.py](lib/matplotlib/tests/test_compare_images.py)
- [lib/matplotlib/tests/test_figure.py](lib/matplotlib/tests/test_figure.py)
- [lib/matplotlib/tests/test_getattr.py](lib/matplotlib/tests/test_getattr.py)
- [lib/matplotlib/tests/test_gridspec.py](lib/matplotlib/tests/test_gridspec.py)
- [lib/matplotlib/tests/test_pickle.py](lib/matplotlib/tests/test_pickle.py)
- [lib/matplotlib/tests/test_preprocess_data.py](lib/matplotlib/tests/test_preprocess_data.py)
- [lib/matplotlib/tests/test_pyplot.py](lib/matplotlib/tests/test_pyplot.py)
- [lib/matplotlib/tests/test_sphinxext.py](lib/matplotlib/tests/test_sphinxext.py)
- [lib/matplotlib/tests/test_testing.py](lib/matplotlib/tests/test_testing.py)
- [lib/mpl_toolkits/mplot3d/art3d.py](lib/mpl_toolkits/mplot3d/art3d.py)
- [lib/mpl_toolkits/mplot3d/axes3d.py](lib/mpl_toolkits/mplot3d/axes3d.py)
- [lib/mpl_toolkits/mplot3d/axis3d.py](lib/mpl_toolkits/mplot3d/axis3d.py)
- [lib/mpl_toolkits/mplot3d/proj3d.py](lib/mpl_toolkits/mplot3d/proj3d.py)
- [lib/mpl_toolkits/mplot3d/tests/baseline_images/test_axes3d/axis_positions_inverted.png](lib/mpl_toolkits/mplot3d/tests/baseline_images/test_axes3d/axis_positions_inverted.png)
- [lib/mpl_toolkits/mplot3d/tests/test_art3d.py](lib/mpl_toolkits/mplot3d/tests/test_art3d.py)
- [lib/mpl_toolkits/mplot3d/tests/test_axes3d.py](lib/mpl_toolkits/mplot3d/tests/test_axes3d.py)
- [tools/boilerplate.py](tools/boilerplate.py)

</details>



## Purpose and Scope

This document describes Matplotlib's `pyplot` state-based interface, a MATLAB-like API that maintains implicit references to the current figure and axes. This interface provides convenient functions for quick plotting without explicit object management. For information about the underlying object-oriented API, see [Figure, Axes, and Artist Hierarchy](#2.1). For backend selection and configuration, see [rcParams and Configuration Loading](#4.1).

**Sources:** [lib/matplotlib/pyplot.py:8-42]()

## Overview

The `matplotlib.pyplot` module implements a global state machine where plotting commands operate on an implicit "current figure" and "current axes". This design allows MATLAB-style workflows where users can issue plotting commands sequentially without managing figure and axes references explicitly:

```python
import matplotlib.pyplot as plt

x = np.arange(0, 5, 0.1)
y = np.sin(x)
plt.plot(x, y)
plt.show()
```

The state machine automatically creates figures and axes as needed, maintaining them in a global registry managed by `_pylab_helpers.Gcf` (Global Current Figure manager).

**Sources:** [lib/matplotlib/pyplot.py:8-42](), [lib/matplotlib/_pylab_helpers.py]()

## State Management Architecture

```mermaid
graph TB
    subgraph "User Code"
        UserPlot["plt.plot(x, y)"]
        UserXlabel["plt.xlabel('label')"]
        UserGcf["plt.gcf()"]
    end
    
    subgraph "lib/matplotlib/pyplot.py"
        PlotWrapper["plot() wrapper"]
        XlabelWrapper["xlabel() wrapper"]
        gcf["gcf()"]
        gca["gca()"]
        figure["figure()"]
    end
    
    subgraph "lib/matplotlib/_pylab_helpers.py"
        FigureManager["_pylab_helpers.Gcf class<br/>Global registry"]
        GetActive["get_active()<br/>Returns current FigureManager"]
        SetActive["set_active(manager)<br/>Sets current"]
        FigRegistry["figs: OrderedDict<br/>num -> FigureManager"]
    end
    
    subgraph "lib/matplotlib/figure.py and axes"
        FigureObj["Figure instance"]
        AxesObj["Axes instance"]
        AxesPlot["Axes.plot()"]
        AxesSetXlabel["Axes.set_xlabel()"]
    end
    
    UserPlot --> PlotWrapper
    UserXlabel --> XlabelWrapper
    UserGcf --> gcf
    
    PlotWrapper --> gca
    XlabelWrapper --> gca
    
    gca --> gcf
    gcf --> GetActive
    gca --> AxesObj
    
    GetActive --> FigRegistry
    SetActive --> FigRegistry
    
    gcf -.creates if none.-> figure
    figure --> FigureObj
    gca -.creates if none.-> AxesObj
    
    PlotWrapper --> AxesPlot
    XlabelWrapper --> AxesSetXlabel
    
    FigRegistry --> FigureObj
```

**Diagram: pyplot State Machine Flow**

The state management system consists of three distinct layers:
1. **`_pylab_helpers.Gcf` Manager**: A module-level singleton tracking open figures and the active figure.
2. **`matplotlib.pyplot` Wrappers**: Thin delegates that query the current figure/axes and forward calls.
3. **Object-Oriented Core**: `Figure` (`lib/matplotlib/figure.py`) and `Axes` (`lib/matplotlib/axes/_axes.py`) instances executing the rendering and data mapping.

**Sources:** [lib/matplotlib/pyplot.py:707-876](), [lib/matplotlib/_pylab_helpers.py](), [lib/matplotlib/figure.py]()

## The Gcf (Global Current Figure) Manager

The `_pylab_helpers.Gcf` class maintains the global figure registry:

```mermaid
graph LR
    subgraph "Gcf Class Methods"
        GetActive["get_active()<br/>-> FigureManagerBase"]
        GetFigManager["get_fig_manager(num)<br/>-> FigureManagerBase"]
        GetAllFigManagers["get_all_fig_managers()<br/>-> List"]
        GetNumFigures["get_num_fig_managers()<br/>-> int"]
        SetActive["set_active(manager)"]
        Destroy["destroy(num)"]
        DestroyFig["destroy_fig(fig)"]
        DestroyAll["destroy_all()"]
    end
    
    subgraph "Internal State"
        ActiveQue["figs: OrderedDict<br/>{num: FigureManagerBase}"]
    end
    
    GetActive --> ActiveQue
    GetFigManager --> ActiveQue
    GetAllFigManagers --> ActiveQue
    SetActive --> ActiveQue
    Destroy --> ActiveQue
```

**Diagram: Gcf Manager API**

Key functions in `pyplot` interacting with `_pylab_helpers.Gcf`:

| Function | Purpose | Returns | Source |
|----------|---------|---------|--------|
| `gcf()` | Get current figure, create if none exists | `Figure` | [lib/matplotlib/pyplot.py:793-817]() |
| `gca()` | Get current axes, create if none exists | `Axes` | [lib/matplotlib/pyplot.py:819-876]() |
| `get_fignums()` | Get all figure numbers | `List[int]` | [lib/matplotlib/pyplot.py:1070-1075]() |
| `get_figlabels()` | Get all figure labels | `List[str]` | [lib/matplotlib/pyplot.py:1078-1083]() |
| `figure(num)` | Create or activate figure | `Figure` | [lib/matplotlib/pyplot.py:878-1055]() |
| `close(fig)` | Close figure(s) | `None` | [lib/matplotlib/pyplot.py:1086-1115]() |

**Sources:** [lib/matplotlib/pyplot.py:707-1115](), [lib/matplotlib/_pylab_helpers.py]()

## Function Wrapping Mechanism

`matplotlib.pyplot` provides two types of wrapper functions:

### 1. Manual Wrappers for Core State Functions

Explicitly defined state management functions:

```mermaid
graph TB
    subgraph "Explicitly Defined Wrappers in pyplot.py"
        subplot["subplot(*args, **kwargs)"]
        subplots["subplots(...)"]
        axes["axes(*args, **kwargs)"]
        sca["sca(ax)<br/>Set Current Axes"]
        cla["cla()<br/>Clear Axes"]
        clf["clf()<br/>Clear Figure"]
    end
    
    subgraph "State Operations"
        FigCreation["Creates/selects Figure"]
        AxesCreation["Creates/adds Axes"]
        StateUpdate["Updates Gcf registry"]
    end
    
    subplot --> FigCreation
    subplot --> AxesCreation
    subplot --> StateUpdate
    
    subplots --> FigCreation
    subplots --> AxesCreation
    
    axes --> AxesCreation
    sca --> StateUpdate
    cla --> StateUpdate
    clf --> StateUpdate
```

**Diagram: Manual State Management Functions**

### 2. Auto-Generated Wrappers for Axes/Figure Methods

The bulk of plotting functions in `pyplot` are generated via `tools/boilerplate.py`. These wrappers follow a standard delegation pattern:

```mermaid
graph LR
    subgraph "Auto-Generated Wrappers"
        PlotFunc["pyplot.plot(...)"]
        ScatterFunc["pyplot.scatter(...)"]
        ImshowFunc["pyplot.imshow(...)"]
        XlabelFunc["pyplot.xlabel(...)"]
        TitleFunc["pyplot.title(...)"]
    end
    
    subgraph "Decorator Application"
        CopyDocs["_copy_docstring_and_deprecators"]
        AddNote["_add_pyplot_note()"]
    end
    
    subgraph "Delegation Pattern"
        GetCurrentAxes["ax = gca()"]
        CallMethod["ax.plot(...)"]
    end
    
    PlotFunc --> CopyDocs
    CopyDocs --> AddNote
    PlotFunc --> GetCurrentAxes
    GetCurrentAxes --> CallMethod
```

**Diagram: Auto-Generated Wrapper Pattern**

The auto-generation process in `tools/boilerplate.py`:
1. Discovers plotting methods on `Axes` (`lib/matplotlib/axes/_axes.py`) and `Figure` (`lib/matplotlib/figure.py`).
2. Generates module-level functions in `lib/matplotlib/pyplot.py` that call `gca()` or `gcf()`.
3. Copies docstrings using `_copy_docstring_and_deprecators`.

**Example wrapper structure:**
```python
@_copy_docstring_and_deprecators(Axes.plot)
def plot(*args, **kwargs):
    return gca().plot(*args, **kwargs)
```

**Sources:** [lib/matplotlib/pyplot.py:184-287](), [lib/matplotlib/pyplot.py:1127-2700](), [lib/matplotlib/axes/_axes.py]()

## Interactive Mode and Drawing

`pyplot` manages two aspects of interactive sessions:

### Interactive Mode Control

| Function | Purpose | Source |
|----------|---------|--------|
| `ion()` | Enable interactive mode | [lib/matplotlib/pyplot.py:649-674]() |
| `ioff()` | Disable interactive mode | [lib/matplotlib/pyplot.py:677-696]() |
| `isinteractive()` | Query interactive state | [lib/matplotlib/pyplot.py:649-705]() |

When interactive mode is enabled:
- Newly created figures are shown immediately.
- Figures automatically redraw on property changes.
- `show()` does not block execution by default.

### Drawing Functions

```mermaid
graph TB
    subgraph "User Drawing Commands"
        ShowFunc["show(block=None)"]
        PauseFunc["pause(interval)"]
        DrawFunc["draw()"]
        DrawIfInteractive["draw_if_interactive()"]
    end
    
    subgraph "Backend Drawing"
        BackendShow["Backend.show()"]
        FigureCanvasDraw["FigureCanvasBase.draw()"]
        FlushEvents["FigureCanvasBase.flush_events()"]
    end
    
    subgraph "State Queries"
        GetBackend["_get_backend_mod()"]
        IsInteractive["matplotlib.is_interactive()"]
    end
    
    ShowFunc --> GetBackend
    GetBackend --> BackendShow
    
    DrawFunc --> GcfGetAllManagers["Gcf.get_all_fig_managers()"]
    GcfGetAllManagers --> FigureCanvasDraw
    
    PauseFunc --> ShowFunc
    PauseFunc --> FlushEvents
    
    DrawIfInteractive --> IsInteractive
    DrawIfInteractive -.if True.-> FigureCanvasDraw
```

**Diagram: Drawing and Display Pipeline**

The `draw_if_interactive()` function is invoked automatically after plotting commands when interactive mode is active.

**Sources:** [lib/matplotlib/pyplot.py:580-646](), [lib/matplotlib/pyplot.py:297-354]()

## Backend Management

`pyplot` delegates backend handling to `matplotlib.backend_registry`:

### Backend Selection Flow

```mermaid
graph TB
    subgraph "Backend Selection Functions"
        Use["matplotlib.use(backend)"]
        SwitchBackend["pyplot.switch_backend(backend)"]
        GetBackend["pyplot.get_backend()"]
    end
    
    subgraph "Resolution Process"
        RcParams["rcParams['backend']"]
        EnvVar["MPLBACKEND env var"]
        AutoSentinel["_auto_backend_sentinel"]
        Detection["Auto-detection loop"]
    end
    
    subgraph "Backend Loading"
        Registry["backend_registry"]
        LoadModule["load_backend_module()"]
        FigureCanvas["FigureCanvasBase"]
        NewFigManager["new_figure_manager()"]
    end
    
    Use --> SwitchBackend
    SwitchBackend --> RcParams
    
    RcParams -.if auto.-> AutoSentinel
    AutoSentinel --> Detection
    Detection --> Registry
    
    SwitchBackend --> Registry
    Registry --> LoadModule
    LoadModule --> FigureCanvas
    LoadModule --> NewFigManager
```

**Diagram: Backend Selection and Loading**

The `switch_backend()` function [lib/matplotlib/pyplot.py:393-548]() closes existing figures, resolves auto-backends via `backend_registry`, loads the appropriate canvas module, and re-binds manager creation functions.

**Sources:** [lib/matplotlib/pyplot.py:393-548](), [lib/matplotlib/pyplot.py:376-391]()

## Comparison: pyplot vs Object-Oriented API

### pyplot State-Based Interface

```python
import matplotlib.pyplot as plt

plt.figure(1)
plt.subplot(211)
plt.plot([1, 2, 3], [1, 4, 9])
plt.xlabel('x')

plt.subplot(212)
plt.plot([1, 2, 3], [1, 2, 3])
plt.xlabel('x')

plt.show()
```

**Characteristics:**
- Implicit figure and axes creation via `_pylab_helpers.Gcf`.
- Global state tracking.
- Suitable for interactive use and concise scripts.

### Object-Oriented Interface

```python
import matplotlib.pyplot as plt

fig, (ax1, ax2) = plt.subplots(2, 1)
ax1.plot([1, 2, 3], [1, 4, 9])
ax1.set_xlabel('x')

ax2.plot([1, 2, 3], [1, 2, 3])
ax2.set_xlabel('x')

plt.show()
```

**Characteristics:**
- Explicit references to `Figure` and `Axes` instances.
- Zero dependency on global state or `Gcf`.
- Recommended for complex applications and multi-axes figure generation.

**Sources:** [lib/matplotlib/pyplot.py:8-42](), [lib/matplotlib/figure.py]()

## REPL Display Hook Integration

`pyplot` installs a display hook in interactive shells (such as IPython and Jupyter) to trigger automatic rendering:

```mermaid
graph TB
    subgraph "Hook Installation"
        InstallHook["install_repl_displayhook()"]
        CheckIPython["Check for IPython"]
        CheckVanilla["Check for vanilla Python"]
    end
    
    subgraph "IPython Integration"
        IPythonEvents["IPython.events"]
        PostExecute["post_execute event"]
        EnableGui["ip.enable_gui(gui_name)"]
    end
    
    subgraph "Drawing Trigger"
        DrawAllIfInteractive["_draw_all_if_interactive()"]
        IsInteractiveCheck["matplotlib.is_interactive()"]
        DrawAll["draw_all()"]
    end
    
    InstallHook --> CheckIPython
    CheckIPython -.if found.-> IPythonEvents
    IPythonEvents --> PostExecute
    PostExecute --> DrawAllIfInteractive
    
    DrawAllIfInteractive --> IsInteractiveCheck
    IsInteractiveCheck -.if True.-> DrawAll
    
    InstallHook --> EnableGui
```

**Diagram: REPL Display Hook System**

**Sources:** [lib/matplotlib/pyplot.py:302-354]()

## Key Functions Reference

### State Access Functions

| Function | Description | Returns | Source |
|----------|-------------|---------|--------|
| `gcf()` | Get/create current figure | `Figure` | [lib/matplotlib/pyplot.py:793-817]() |
| `gca()` | Get/create current axes | `Axes` | [lib/matplotlib/pyplot.py:819-876]() |
| `sca(ax)` | Set current axes | `None` | [lib/matplotlib/pyplot.py:1172-1179]() |
| `sci(im)` | Set current image | `None` | [lib/matplotlib/pyplot.py:2699-2717]() |
| `gci()` | Get current image | `ScalarMappable` | [lib/matplotlib/pyplot.py:2719-2736]() |

### Figure Management Functions

| Function | Description | Returns | Source |
|----------|-------------|---------|--------|
| `figure(num, ...)` | Create/activate figure | `Figure` | [lib/matplotlib/pyplot.py:878-1055]() |
| `close(fig)` | Close figure | `None` | [lib/matplotlib/pyplot.py:1086-1115]() |
| `clf()` | Clear current figure | `None` | [lib/matplotlib/pyplot.py:1186-1189]() |
| `fignum_exists(num)` | Check if figure exists | `bool` | [lib/matplotlib/pyplot.py:1117-1125]() |

### Axes Creation Functions

| Function | Description | Returns | Source |
|----------|-------------|---------|--------|
| `subplot(*args)` | Add subplot to current figure | `Axes` | [lib/matplotlib/pyplot.py:1249-1332]() |
| `subplots(...)` | Create figure with subplots | `(Figure, np.ndarray)` | [lib/matplotlib/pyplot.py:1334-1522]() |
| `axes(*args)` | Add axes to current figure | `Axes` | [lib/matplotlib/pyplot.py:1056-1068]() |
| `cla()` | Clear current axes | `None` | [lib/matplotlib/pyplot.py:1181-1184]() |

**Sources:** [lib/matplotlib/pyplot.py:707-2736]()

## Implementation Notes

### Thread Safety
`pyplot` state management is **not thread-safe**. The `_pylab_helpers.Gcf` registry is a module-level singleton without internal thread locks. Multi-threaded applications must use the object-oriented API directly.

**Sources:** [lib/matplotlib/pyplot.py:550-569]()

### Memory Management
Figures are retained in `_pylab_helpers.Gcf.figs` as strong references. They persist until explicitly closed via `close()` or `close('all')`, which can cause memory growth if figures are instantiated repeatedly inside unmanaged loops.

**Sources:** [lib/matplotlib/pyplot.py:1086-1115]()

### Decorator Chain
The `_copy_docstring_and_deprecators` decorator [lib/matplotlib/pyplot.py:198-217]() copies docstrings from underlying `Axes` or `Figure` methods, preserves parameter renaming / deprecation specifications, and adds documentation notices for `pyplot` wrappers.

**Sources:** [lib/matplotlib/pyplot.py:184-287]()

---

# Page: Artist Classes

# Artist Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/api/next_api_changes/deprecations/29152_REC.rst](doc/api/next_api_changes/deprecations/29152_REC.rst)
- [doc/release/next_whats_new/fig_anchored_offsetbox.rst](doc/release/next_whats_new/fig_anchored_offsetbox.rst)
- [doc/release/next_whats_new/pie_wedge_labels.rst](doc/release/next_whats_new/pie_wedge_labels.rst)
- [galleries/examples/axisartist/demo_axis_direction.py](galleries/examples/axisartist/demo_axis_direction.py)
- [galleries/examples/axisartist/demo_curvelinear_grid.py](galleries/examples/axisartist/demo_curvelinear_grid.py)
- [galleries/examples/axisartist/demo_floating_axes.py](galleries/examples/axisartist/demo_floating_axes.py)
- [galleries/examples/axisartist/demo_floating_axis.py](galleries/examples/axisartist/demo_floating_axis.py)
- [galleries/examples/axisartist/simple_axis_pad.py](galleries/examples/axisartist/simple_axis_pad.py)
- [galleries/examples/misc/svg_filter_pie.py](galleries/examples/misc/svg_filter_pie.py)
- [galleries/examples/pie_and_polar_charts/bar_of_pie.py](galleries/examples/pie_and_polar_charts/bar_of_pie.py)
- [galleries/examples/pie_and_polar_charts/pie_features.py](galleries/examples/pie_and_polar_charts/pie_features.py)
- [lib/matplotlib/artist.py](lib/matplotlib/artist.py)
- [lib/matplotlib/collections.py](lib/matplotlib/collections.py)
- [lib/matplotlib/container.py](lib/matplotlib/container.py)
- [lib/matplotlib/container.pyi](lib/matplotlib/container.pyi)
- [lib/matplotlib/hatch.py](lib/matplotlib/hatch.py)
- [lib/matplotlib/legend.py](lib/matplotlib/legend.py)
- [lib/matplotlib/legend_handler.py](lib/matplotlib/legend_handler.py)
- [lib/matplotlib/lines.py](lib/matplotlib/lines.py)
- [lib/matplotlib/markers.py](lib/matplotlib/markers.py)
- [lib/matplotlib/markers.pyi](lib/matplotlib/markers.pyi)
- [lib/matplotlib/offsetbox.py](lib/matplotlib/offsetbox.py)
- [lib/matplotlib/patches.py](lib/matplotlib/patches.py)
- [lib/matplotlib/patheffects.py](lib/matplotlib/patheffects.py)
- [lib/matplotlib/table.py](lib/matplotlib/table.py)
- [lib/matplotlib/tests/baseline_images/test_table/table_cell_manipulation.png](lib/matplotlib/tests/baseline_images/test_table/table_cell_manipulation.png)
- [lib/matplotlib/tests/test_bbox_tight.py](lib/matplotlib/tests/test_bbox_tight.py)
- [lib/matplotlib/tests/test_collections.py](lib/matplotlib/tests/test_collections.py)
- [lib/matplotlib/tests/test_container.py](lib/matplotlib/tests/test_container.py)
- [lib/matplotlib/tests/test_legend.py](lib/matplotlib/tests/test_legend.py)
- [lib/matplotlib/tests/test_lines.py](lib/matplotlib/tests/test_lines.py)
- [lib/matplotlib/tests/test_marker.py](lib/matplotlib/tests/test_marker.py)
- [lib/matplotlib/tests/test_offsetbox.py](lib/matplotlib/tests/test_offsetbox.py)
- [lib/matplotlib/tests/test_patches.py](lib/matplotlib/tests/test_patches.py)
- [lib/matplotlib/tests/test_patheffects.py](lib/matplotlib/tests/test_patheffects.py)
- [lib/matplotlib/tests/test_table.py](lib/matplotlib/tests/test_table.py)
- [lib/matplotlib/tests/test_text.py](lib/matplotlib/tests/test_text.py)
- [lib/matplotlib/text.py](lib/matplotlib/text.py)
- [lib/mpl_toolkits/axisartist/axisline_style.py](lib/mpl_toolkits/axisartist/axisline_style.py)
- [lib/mpl_toolkits/axisartist/tests/baseline_images/test_axislines/axisline_style.png](lib/mpl_toolkits/axisartist/tests/baseline_images/test_axislines/axisline_style.png)
- [lib/mpl_toolkits/axisartist/tests/baseline_images/test_axislines/axisline_style_size_color.png](lib/mpl_toolkits/axisartist/tests/baseline_images/test_axislines/axisline_style_size_color.png)
- [lib/mpl_toolkits/axisartist/tests/baseline_images/test_axislines/axisline_style_tight.png](lib/mpl_toolkits/axisartist/tests/baseline_images/test_axislines/axisline_style_tight.png)
- [lib/mpl_toolkits/axisartist/tests/test_axis_artist.py](lib/mpl_toolkits/axisartist/tests/test_axis_artist.py)
- [lib/mpl_toolkits/axisartist/tests/test_axislines.py](lib/mpl_toolkits/axisartist/tests/test_axislines.py)
- [lib/mpl_toolkits/axisartist/tests/test_floating_axes.py](lib/mpl_toolkits/axisartist/tests/test_floating_axes.py)
- [lib/mpl_toolkits/axisartist/tests/test_grid_helper_curvelinear.py](lib/mpl_toolkits/axisartist/tests/test_grid_helper_curvelinear.py)

</details>



## Purpose and Scope

This page catalogs the concrete `.Artist` implementations in Matplotlib responsible for rendering visual elements on plots. These include `Line2D` (`lib/matplotlib/lines.py`) for lines and markers, `Patch` subclasses (`lib/matplotlib/patches.py`) for 2D shapes, `Text` and `Annotation` (`lib/matplotlib/text.py`) for textual annotations, `Collection` subclasses (`lib/matplotlib/collections.py`) for efficient batch rendering of primitives, `_ImageBase` implementations (`lib/matplotlib/image.py`) for raster data, `Legend` (`lib/matplotlib/legend.py`), `Table` and `Cell` (`lib/matplotlib/table.py`), `Container` types (`lib/matplotlib/container.py`), and `MarkerStyle` (`lib/matplotlib/markers.py`). For the underlying base `Artist` class architecture, see [Figure, Axes, and Artist Hierarchy](#2.1). For coordinate transformations, see [Transformation System](#2.4).

Sources: `[lib/matplotlib/lines.py:1-1756]()`, `[lib/matplotlib/patches.py:1-4907]()`, `[lib/matplotlib/text.py:1-2314]()`, `[lib/matplotlib/collections.py:1-2710]`, `[lib/matplotlib/image.py:1-1500]()`, `[lib/matplotlib/legend.py:1-1430]()`, `[lib/matplotlib/table.py:1-859]()`, `[lib/matplotlib/container.py:1-100]()`, `[lib/matplotlib/markers.py:1-907]()`

## Artist Class Hierarchy

The primary artist classes inherit from `artist.Artist` and specialize in rendering different types of visual primitives and structural containers:

```mermaid
graph TB
    Artist["artist.Artist"]
    
    Line2D["lines.Line2D"]
    AxLine["lines.AxLine"]
    
    Patch["patches.Patch"]
    Rectangle["patches.Rectangle"]
    Circle["patches.Circle"]
    Ellipse["patches.Ellipse"]
    Polygon["patches.Polygon"]
    Wedge["patches.Wedge"]
    Arc["patches.Arc"]
    FancyArrowPatch["patches.FancyArrowPatch"]
    FancyBboxPatch["patches.FancyBboxPatch"]
    
    Text["text.Text"]
    Annotation["text.Annotation"]
    
    ColorizingArtist["colorizer.ColorizingArtist"]
    
    Collection["collections.Collection"]
    LineCollection["collections.LineCollection"]
    PathCollection["collections.PathCollection"]
    PolyCollection["collections.PolyCollection"]
    QuadMesh["collections.QuadMesh"]
    
    ImageBase["image._ImageBase"]
    AxesImage["image.AxesImage"]
    FigureImage["image.FigureImage"]
    
    Legend["legend.Legend"]
    Table["table.Table"]
    Cell["table.Cell"]
    Container["container.Container"]
    
    Artist --> Line2D
    Line2D --> AxLine
    
    Artist --> Patch
    Patch --> Rectangle
    Patch --> Circle
    Patch --> Ellipse
    Patch --> Polygon
    Patch --> Wedge
    Patch --> Arc
    Patch --> FancyArrowPatch
    Patch --> FancyBboxPatch
    
    Artist --> Text
    Text --> Annotation
    
    Artist --> ColorizingArtist
    ColorizingArtist --> Collection
    Collection --> LineCollection
    Collection --> PathCollection
    Collection --> PolyCollection
    Collection --> QuadMesh
    
    ColorizingArtist --> ImageBase
    ImageBase --> AxesImage
    ImageBase --> FigureImage
    
    Artist --> Legend
    Artist --> Table
    Artist --> Cell
    Artist --> Container
```

Sources: `[lib/matplotlib/artist.py:153-200]()`, `[lib/matplotlib/lines.py:30-100]()`, `[lib/matplotlib/patches.py:35-65]()`, `[lib/matplotlib/text.py:143-200]()`, `[lib/matplotlib/collections.py:36-65]()`, `[lib/matplotlib/legend.py:1-50]()`, `[lib/matplotlib/table.py:39-50]()`

## Line2D

`Line2D` (`lib/matplotlib/lines.py`) is the primary class for rendering 2D lines and markers, created via `Axes.plot()` or `Axes.axline()`.

### Core Properties and Dash Patterns

Line styles are converted to dash patterns via `_get_dash_pattern()` (`[lib/matplotlib/lines.py:33-60]()`). Scaled dash execution is handled by `_scale_dashes()` (`[lib/matplotlib/lines.py:89-95]()`). Marker subsampling is governed by `_mark_every_path()` (`[lib/matplotlib/lines.py:135-187]()`).

Sources: `[lib/matplotlib/lines.py:33-187]()`

## Patch and Subclasses

`Patch` (`[lib/matplotlib/patches.py:35-104]()`) serves as the base class for 2D shapes with face and edge colors. It inherits from `artist.Artist`.

### Concrete Patch Implementations

- `Rectangle` (`[lib/matplotlib/patches.py:904-1165]()`): Specified by `(x, y, width, height)`.
- `Circle` and `Ellipse` (`[lib/matplotlib/patches.py:1167-1338]()`): Center, axes diameters, and rotation angles.
- `Polygon` (`[lib/matplotlib/patches.py:1340-1480]()`): Nx2 vertex arrays.
- `Wedge` (`[lib/matplotlib/patches.py:1482-1653]()`) and `Arc` (`[lib/matplotlib/patches.py:1655-1773]()`): Angular sections and elliptical arcs.
- `FancyArrowPatch` (`[lib/matplotlib/patches.py:2877-3432]()`): Complex arrow geometries connecting points.

Sources: `[lib/matplotlib/patches.py:35-1773]()`

## Text and Annotation

`Text` (`[lib/matplotlib/text.py:143-175]()`) and `Annotation` (`[lib/matplotlib/text.py:1984-2314]()`) render textual content and callouts. Font metric caching relies on `_get_text_metrics_function()` (`[lib/matplotlib/text.py:92-162]()`).

Sources: `[lib/matplotlib/text.py:92-162]()`, `[lib/matplotlib/text.py:143-175]()`

## Collection Classes

`Collection` (`[lib/matplotlib/collections.py:36-65]()`) optimizes rendering for large sets of objects sharing properties. Subclasses include `LineCollection`, `PathCollection`, `PolyCollection`, and `QuadMesh`.

Sources: `[lib/matplotlib/collections.py:36-65]()`

## Image Classes

`_ImageBase` (`[lib/matplotlib/image.py:233-1114]()`) manages 2D raster data pipeline mapping through normalization and colormaps, subclassed by `AxesImage`, `FigureImage`, and `NonUniformImage`.

Sources: `[lib/matplotlib/image.py:233-1114]()`

## Legend

`Legend` (`[lib/matplotlib/legend.py:1-50]()`) manages legend handles and texts, backed by layout containers (`offsetbox.py`). `DraggableLegend` (`[lib/matplotlib/legend.py:54-97]()`) enables interactive drag-and-drop repositioning.

```mermaid
graph TB
    LegendClass["legend.Legend"]
    DraggableLegend["legend.DraggableLegend"]
    OffsetBox["offsetbox.OffsetBox"]
    VPacker["offsetbox.VPacker"]
    HPacker["offsetbox.HPacker"]
    DrawingArea["offsetbox.DrawingArea"]
    TextArea["offsetbox.TextArea"]
    
    LegendClass --> OffsetBox
    DraggableLegend --> LegendClass
    OffsetBox --> VPacker
    VPacker --> HPacker
    HPacker --> DrawingArea
    HPacker --> TextArea
```

Sources: `[lib/matplotlib/legend.py:1-97]()`, `[lib/matplotlib/offsetbox.py:1-40]()`

## Table and Cell

The `Table` and `Cell` classes (`[lib/matplotlib/table.py:39-107]()`) represent tabular data grids. `Cell` inherits from `Rectangle` and contains a `Text` instance (`[lib/matplotlib/table.py:104-106]()`), managing table cell borders (`visible_edges`) and text alignment during rendering (`[lib/matplotlib/table.py:142-151]()`).

Sources: `[lib/matplotlib/table.py:39-151]()`

## Container Classes

Containers group multiple related artists under a single logical unit without rendering directly themselves. These include `Container`, `BarContainer`, `ErrorbarContainer`, and `StemContainer` (`[lib/matplotlib/container.py]`).

Sources: `[lib/matplotlib/container.py:1-100]()`

## Markers and MarkerStyle

`MarkerStyle` (`[lib/matplotlib/markers.py:150-161]()`) encapsulates marker shapes, paths, rotation transforms, and cap/join styles used by `Line2D`, `Axes.plot`, and `Axes.scatter`.

Sources: `[lib/matplotlib/markers.py:150-161]()`

## Common Artist Rendering Flow

All concrete artists implement a `draw(renderer)` method following standard visibility, clipping, and graphics context configuration phases (`[lib/matplotlib/artist.py:87-127]()`).

Sources: `[lib/matplotlib/artist.py:87-127]()`

---

# Page: Transformation System

# Transformation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/matplotlib/path.py](lib/matplotlib/path.py)
- [lib/matplotlib/projections/__init__.py](lib/matplotlib/projections/__init__.py)
- [lib/matplotlib/projections/geo.py](lib/matplotlib/projections/geo.py)
- [lib/matplotlib/projections/polar.py](lib/matplotlib/projections/polar.py)
- [lib/matplotlib/tests/baseline_images/test_path/path_clipping.svg](lib/matplotlib/tests/baseline_images/test_path/path_clipping.svg)
- [lib/matplotlib/tests/test_agg.py](lib/matplotlib/tests/test_agg.py)
- [lib/matplotlib/tests/test_path.py](lib/matplotlib/tests/test_path.py)
- [lib/matplotlib/tests/test_polar.py](lib/matplotlib/tests/test_polar.py)
- [lib/matplotlib/tests/test_simplification.py](lib/matplotlib/tests/test_simplification.py)
- [lib/matplotlib/tests/test_subplots.py](lib/matplotlib/tests/test_subplots.py)
- [lib/matplotlib/tests/test_transforms.py](lib/matplotlib/tests/test_transforms.py)
- [lib/matplotlib/transforms.py](lib/matplotlib/transforms.py)
- [src/_backend_agg.cpp](src/_backend_agg.cpp)
- [src/_backend_agg.h](src/_backend_agg.h)
- [src/_backend_agg_wrapper.cpp](src/_backend_agg_wrapper.cpp)
- [src/_image_wrapper.cpp](src/_image_wrapper.cpp)
- [src/_path.h](src/_path.h)
- [src/_path_wrapper.cpp](src/_path_wrapper.cpp)
- [src/_tkagg.cpp](src/_tkagg.cpp)
- [src/_tkmini.h](src/_tkmini.h)
- [src/mplutils.h](src/mplutils.h)
- [src/path_converters.h](src/path_converters.h)
- [src/py_converters.cpp](src/py_converters.cpp)
- [src/py_converters.h](src/py_converters.h)

</details>



## Purpose and Scope

The transformation system is Matplotlib's framework for converting coordinates between different coordinate systems (data, axes, figure, display) and managing geometric transformations efficiently. It handles both affine and non-affine transformations through a hierarchical tree structure with automatic invalidation and caching to optimize rendering performance, as well as specialized projections such as polar and geographic coordinates.

Sources: [lib/matplotlib/transforms.py:1-32](), [lib/matplotlib/projections/polar.py:18-34]()

## Overview and Coordinate Systems

Matplotlib manages coordinate conversions through a tree of `TransformNode` objects. When child transforms change, their parents are automatically invalidated, triggering recomputation only when needed. This invalidation/caching mechanism is critical for interactive performance. Four primary coordinate systems exist:

1. **Data Coordinates**: The coordinate system of the data itself, mapped via scales (e.g., log, linear) and projections.
2. **Axes Coordinates**: Normalized coordinates ranging from `(0, 0)` (bottom-left of the axes box) to `(1, 1)` (top-right).
3. **Figure Coordinates**: Normalized coordinates ranging from `(0, 0)` (bottom-left of the figure) to `(1, 1)` (top-right).
4. **Display Coordinates**: Pixel coordinates relative to the backend display canvas, where `(0, 0)` is typically the top-left or bottom-left depending on the backend.

```mermaid
graph TB
    subgraph "CoordinateSystems"
        data["DataCoordinates"]
        axes["AxesCoordinates"]
        figure["FigureCoordinates"]
        display["DisplayCoordinates"]
    end
    
    subgraph "TransformChain"
        data_to_axes["DataToAxes<br/>ScaleTransforms"]
        axes_to_figure["AxesToFigure<br/>Positioning"]
        figure_to_display["FigureToDisplay<br/>DPIScaling"]
    end
    
    data --> data_to_axes
    data_to_axes --> axes
    axes --> axes_to_figure
    axes_to_figure --> figure
    figure --> figure_to_display
    figure_to_display --> display
```

**Core Transform Chain Architecture**

Sources: [lib/matplotlib/transforms.py:1-50]()

## Transform Tree and Invalidation

The system is built around `TransformNode`, which forms trees where child changes propagate upward. Each node tracks its invalidation state (`_invalid`) and maintains weak references to parent nodes in `_parents`.

```mermaid
graph TD
    subgraph "TransformNodeHierarchy"
        TN["TransformNode<br/>_parents: WeakRefs<br/>_invalid: State"]
        Transform["Transform<br/>is_affine: bool<br/>transform(points)"]
        BboxBase["BboxBase<br/>BoundingBoxBase"]
        
        TN --> Transform
        TN --> BboxBase
    end
    
    subgraph "ConcreteClasses"
        Affine2D["Affine2D<br/>2x3Matrix<br/>rotate, scale, translate"]
        CompositeTransform["CompositeGenericTransform<br/>_a + _b composition"]
        TransformedPath["TransformedPath<br/>Path + Transform cache"]
        Bbox["Bbox<br/>MutableBbox"]
        
        Transform --> Affine2D
        Transform --> CompositeTransform
        Transform --> TransformedPath
        BboxBase --> Bbox
    end
    
    subgraph "InvalidationStates"
        VALID["_VALID = 0"]
        INVALID_AFFINE["_INVALID_AFFINE_ONLY = 1"]
        INVALID_FULL["_INVALID_FULL = 2"]
    end
```

**Transform Class Hierarchy**

Sources: [lib/matplotlib/transforms.py:82-196](), [lib/matplotlib/transforms.py:1060-1200]()

## Affine vs. Non-Affine Transforms

The system separates transformations into affine and non-affine parts for backend optimization. Backends can handle affine transforms directly via hardware or native matrix routines, while non-affine transforms must be applied to data coordinates beforehand.

$$\text{Full Transform} = \text{Non-Affine Part} + \text{Affine Part}$$

```mermaid
graph LR
    subgraph "TransformDecomposition"
        full["FullTransform"]
        nonaffine["NonAffinePart<br/>AppliedToData"]
        affine["AffinePart<br/>HandledByBackend"]
        
        full --> nonaffine
        nonaffine --> affine
    end
    
    subgraph "AffineOperations"
        translate["translate(tx, ty)"]
        scale["scale(sx, sy)"]
        rotate["rotate(angle)"]
        skew["skew(x_angle, y_angle)"]
        
        affine --> translate
        affine --> scale
        affine --> rotate
        affine --> skew
    end
```

**Transform Type Separation**

The `Affine2D` class provides the core 2D affine transformation matrix operations via homogeneous coordinates, supporting composition, inverse computation, and matrix manipulation.

Sources: [lib/matplotlib/transforms.py:1896-2100](), [lib/matplotlib/transforms.py:25-28]()

## Projections: Polar and Geographic

Projections map non-Cartesian or transformed coordinate systems into standard 2D data coordinates. They implement both a non-affine transformation component (mapping data coordinates like $\theta, r$ to intermediate Cartesian coordinates $x, y$) and an affine component (scaling and positioning the projection within the Axes box).

For example, `PolarTransform` handles radial scaling and converts polar coordinates $\theta, r$ into Cartesian coordinates [lib/matplotlib/projections/polar.py:18-73]():

```python
class PolarTransform(mtransforms.Transform):
    input_dims = output_dims = 2
    # Converts (theta, r) -> (r * cos(theta), r * sin(theta))
```

`PolarAffine` scales the output so that the maximum radius matches the edge of the Axes circle, mapping the origin to `(0.5, 0.5)` [lib/matplotlib/projections/polar.py:133-170]().

```mermaid
graph TB
    subgraph "ProjectionPipeline"
        polar_input["InputData<br/>(theta, r)"]
        polar_transform["PolarTransform<br/>Non-affine mapping"]
        polar_affine["PolarAffine<br/>Affine scaling & centering"]
        axes_coord["AxesCoordinates"]
        
        polar_input --> polar_transform
        polar_transform --> polar_affine
        polar_affine --> axes_coord
    end
```

**Polar Projection Pipeline**

Sources: [lib/matplotlib/projections/polar.py:18-170]()

## Bounding Box System

Bounding boxes (`Bbox`) are `TransformNode` subclasses participating in the invalidation system. They provide spatial bounds for plot elements.

```mermaid
graph TD
    subgraph "BboxBaseInterface"
        BB["BboxBase<br/>get_points()<br/>immutable"]
        props["Properties:<br/>x0,y0,x1,y1<br/>xmin,ymin,xmax,ymax<br/>width,height"]
        ops["Operations:<br/>contains(x,y)<br/>overlaps(other)<br/>transformed(transform)"]
        
        BB --> props
        BB --> ops
    end
    
    subgraph "BboxImplementation"
        MutableBbox["Bbox<br/>_points: ndarray<br/>mutable"]
        constructors["Constructors:<br/>from_bounds(x,y,w,h)<br/>from_extents(x0,y0,x1,y1)"]
        updates["Updates:<br/>update_from_data_xy<br/>update_from_path"]
        
        MutableBbox --> constructors
        MutableBbox --> updates
    end
```

**Bounding Box System**

Sources: [lib/matplotlib/transforms.py:207-669](), [lib/matplotlib/transforms.py:669-1059]()

## Path Integration

The transformation system integrates closely with Matplotlib's `Path` system through `TransformedPath`, which caches transformed path vertices and automatically invalidates when the underlying transform changes [lib/matplotlib/transforms.py:2686-2800]().

```mermaid
graph TB
    subgraph "PathTransformIntegration"
        Path["matplotlib.path.Path<br/>vertices, codes"]
        TransformedPath["TransformedPath<br/>_path + _transform"]
        cache["_cached_path<br/>Performance cache"]
        
        Path --> TransformedPath
        TransformedPath --> cache
    end
    
    subgraph "TransformOperations"
        transform_path["transform_path()<br/>Apply to vertices"]
        transform_non_affine["transform_path_non_affine()<br/>Non-affine only"]
        get_affine["get_affine()<br/>Affine component"]
        
        TransformedPath --> transform_path
        TransformedPath --> transform_non_affine
        TransformedPath --> get_affine
    end
```

**Path-Transform Integration**

Sources: [lib/matplotlib/transforms.py:2686-2800](), [lib/matplotlib/path.py:508-520]()

## C++ Backend and AGG Integration

Performance-critical matrix operations and path conversions interface with C++ via pybind11 and Agg [src/_backend_agg.cpp:123-158](), [src/_path_wrapper.cpp:121-139]().

```mermaid
graph TB
    subgraph "PythonLayer"
        py_transform["Transform objects<br/>Python classes"]
        affine_matrix["3x3 matrix<br/>numpy arrays"]
    end
    
    subgraph "CppInterface"
        convert_trans["convert_trans_affine()<br/>Python -> agg::trans_affine"]
        agg_matrix["agg::trans_affine<br/>6-element structure"]
    end
    
    subgraph "AggBackend"
        agg_ops["Matrix Operations<br/>sx, shx, tx, shy, sy, ty"]
        path_transform["Path Transformation<br/>conv_transform<PathIterator>"]
    end
    
    py_transform --> convert_trans
    affine_matrix --> convert_trans
    convert_trans --> agg_matrix
    agg_matrix --> agg_ops
    agg_ops --> path_transform
```

**C++ Integration Architecture**

Sources: [src/py_converters.cpp:3-22](), [src/_backend_agg.h:469-470](), [src/_backend_agg.cpp:165]()

---

# Page: Path System

# Path System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/matplotlib/bezier.py](lib/matplotlib/bezier.py)
- [lib/matplotlib/bezier.pyi](lib/matplotlib/bezier.pyi)
- [lib/matplotlib/path.py](lib/matplotlib/path.py)
- [lib/matplotlib/projections/geo.py](lib/matplotlib/projections/geo.py)
- [lib/matplotlib/projections/polar.py](lib/matplotlib/projections/polar.py)
- [lib/matplotlib/tests/baseline_images/test_path/path_clipping.svg](lib/matplotlib/tests/baseline_images/test_path/path_clipping.svg)
- [lib/matplotlib/tests/test_agg.py](lib/matplotlib/tests/test_agg.py)
- [lib/matplotlib/tests/test_bezier.py](lib/matplotlib/tests/test_bezier.py)
- [lib/matplotlib/tests/test_path.py](lib/matplotlib/tests/test_path.py)
- [lib/matplotlib/tests/test_polar.py](lib/matplotlib/tests/test_polar.py)
- [lib/matplotlib/tests/test_simplification.py](lib/matplotlib/tests/test_simplification.py)
- [lib/matplotlib/tests/test_subplots.py](lib/matplotlib/tests/test_subplots.py)
- [lib/matplotlib/tests/test_transforms.py](lib/matplotlib/tests/test_transforms.py)
- [lib/matplotlib/transforms.py](lib/matplotlib/transforms.py)
- [src/_backend_agg.cpp](src/_backend_agg.cpp)
- [src/_backend_agg.h](src/_backend_agg.h)
- [src/_backend_agg_wrapper.cpp](src/_backend_agg_wrapper.cpp)
- [src/_image_wrapper.cpp](src/_image_wrapper.cpp)
- [src/_path.h](src/_path.h)
- [src/_path_wrapper.cpp](src/_path_wrapper.cpp)
- [src/_tkagg.cpp](src/_tkagg.cpp)
- [src/_tkmini.h](src/_tkmini.h)
- [src/mplutils.h](src/mplutils.h)
- [src/path_converters.h](src/path_converters.h)
- [src/py_converters.cpp](src/py_converters.cpp)
- [src/py_converters.h](src/py_converters.h)

</details>



## Purpose and Scope

The Path System provides Matplotlib's fundamental representation for vector graphics primitives. It defines how line segments, curves, and closed shapes are stored and processed throughout the rendering pipeline. All vector drawing in Matplotlib ultimately uses `Path` objects, which represent series of connected vertices with associated codes specifying segment types (lines, quadratic/cubic Bézier curves, etc.).

This document covers path representation, the multi-stage path processing pipeline, geometric operations, and integration with the rendering system. For coordinate transformations applied to paths, see [Transformation System](#2.4). For how paths are used in Artist rendering, see [Artist Classes](#2.3).

Sources: [lib/matplotlib/path.py:1-78]()

## Core Path Representation

### Path Class Structure

The `Path` class is defined in Python (`lib/matplotlib/path.py`) but relies on C++ implementations (`src/_path.h`, `src/_path_wrapper.cpp`) for performance-critical operations. A path consists of two parallel arrays:

- **vertices**: An `(N, 2)` float array of coordinate pairs
- **codes**: An `N`-length `uint8` array of path segment codes, or `None`

Title: Path Object Structure
```mermaid
graph TB
    Path["Path"]
    Path --> Vertices["_vertices: ndarray<br/>shape (N, 2)<br/>dtype: float64"]
    Path --> Codes["_codes: ndarray<br/>shape (N,)<br/>dtype: uint8<br/>or None"]
    Path --> Metadata["_simplify_threshold<br/>_should_simplify<br/>_interpolation_steps<br/>_readonly"]
    
    Vertices --> V1["(x0, y0)"]
    Vertices --> V2["(x1, y1)"]
    Vertices --> V3["(xN, yN)"]
    
    Codes --> C1["MOVETO"]
    Codes --> C2["LINETO"]
    Codes --> C3["CURVE4"]
```

Sources: [lib/matplotlib/path.py:24-78](), [lib/matplotlib/path.py:98-160]()

### Path Codes

Path codes specify the type of each vertex and determine how many vertices participate in each segment:

| Code Value | Name | Description | Vertices Used |
|------------|------|-------------|---------------|
| `0` | `STOP` | End marker (ignored) | 1 |
| `1` | `MOVETO` | Move without drawing | 1 |
| `2` | `LINETO` | Draw line to vertex | 1 |
| `3` | `CURVE3` | Quadratic Bézier curve | 2 (control point + endpoint) |
| `4` | `CURVE4` | Cubic Bézier curve | 3 (2 control points + endpoint) |
| `79` | `CLOSEPOLY` | Close path to start | 1 (ignored) |

When `codes` is `None`, the path is interpreted as `MOVETO` followed by `LINETO` segments.

Sources: [lib/matplotlib/path.py:79-96]()

### Path Creation

Title: Path Factory Methods and Standard Shapes
```mermaid
graph LR
    subgraph "Factory Methods"
        Init["Path.__init__"]
        FastFrom["Path._fast_from_codes_and_verts"]
        CreateClosed["Path._create_closed"]
        MakeCompound["Path.make_compound_path"]
        MakeCompoundPolys["Path.make_compound_path_from_polys"]
    end
    
    subgraph "Standard Shapes"
        UnitCircle["Path.unit_circle"]
        UnitRectangle["Path.unit_rectangle"]
        UnitRegularPoly["Path.unit_regular_polygon"]
        Arc["Path.arc"]
        Wedge["Path.wedge"]
    end
    
    Init --> PathObj["Path"]
    FastFrom --> PathObj
    CreateClosed --> PathObj
    MakeCompound --> PathObj
    MakeCompoundPolys --> PathObj
    
    UnitCircle --> PathObj
    UnitRectangle --> PathObj
    UnitRegularPoly --> PathObj
    Arc --> PathObj
    Wedge --> PathObj
```

Sources: [lib/matplotlib/path.py:98-200](), [lib/matplotlib/path.py:310-358](), [lib/matplotlib/path.py:754-1035]()

## Path Processing Pipeline

Paths undergo a multi-stage processing pipeline before rendering. This pipeline is implemented in C++ for performance and applied in the AGG backend rendering path via `RendererAgg::render_clippath` and `cleanup_path`.

### Pipeline Architecture

Title: Path Processing Pipeline Architecture
```mermaid
graph TB
    subgraph "Input"
        RawPath["Path"]
        Transform["trans_affine"]
    end
    
    subgraph "Stage 1: Transform"
        TransPath["agg::conv_transform"]
    end
    
    subgraph "Stage 2: NaN Removal"
        NanRemover["PathNanRemover"]
    end
    
    subgraph "Stage 3: Clipping"
        Clipper["PathClipper"]
    end
    
    subgraph "Stage 4: Snapping"
        Snapper["PathSnapper"]
    end
    
    subgraph "Stage 5: Simplification"
        Simplifier["PathSimplifier"]
    end
    
    subgraph "Stage 6: Curve Conversion"
        Curve["agg::conv_curve"]
    end
    
    subgraph "Stage 7: Sketch"
        Sketch["Sketch"]
    end
    
    subgraph "Output"
        FinalPath["ProcessedPath"]
    end
    
    RawPath --> TransPath
    Transform --> TransPath
    TransPath --> NanRemover
    NanRemover --> Clipper
    Clipper --> Snapper
    Snapper --> Simplifier
    Simplifier --> Curve
    Curve --> Sketch
    Sketch --> FinalPath
```

Sources: [src/_backend_agg.cpp:121-159](), [src/_path_wrapper.cpp:193-213]()

### Pipeline Stage Details

- **PathNanRemover**: Scans vertices for non-finite values (`NaN`, `inf`) and inserts `MOVETO` commands to skip invalid segments [src/_backend_agg.cpp:138-139]().
- **PathClipper**: Uses the Liang-Barsky line clipping algorithm to clip line segments to rectangular bounds [src/_path.h:1-714]().
- **PathSnapper**: Rounds vertices to nearest pixel centers controlled by `e_snap_mode` [src/_backend_agg.cpp:143-144]().
- **PathSimplifier**: Implements Douglas-Peucker simplification, threshold controlled by `path.simplify_threshold` [src/_backend_agg.cpp:145-148]().
- **Sketch**: Adds hand-drawn appearance by perturbing vertices [src/_path_wrapper.cpp:190-203]().

Sources: [src/_backend_agg.cpp:121-159](), [src/_path_wrapper.cpp:193-213]()

### Processing Control Flow

Title: Path Processing Control Flow
```mermaid
graph TD
    Start["Path + Transform"]
    CheckSimplify{"should_simplify?<br/>≥128 vertices?<br/>No curves?"}
    CheckSnap{"snap_mode?<br/>Rectilinear only?"}
    CheckClip{"clip_rect<br/>provided?"}
    CheckCurves{"has_codes?<br/>Contains curves?"}
    
    Start --> Transform["Apply Transform"]
    Transform --> RemoveNaN["Remove NaNs"]
    RemoveNaN --> CheckClip
    
    CheckClip -->|Yes| Clip["Clip to bbox"]
    CheckClip -->|No| CheckSnap
    Clip --> CheckSnap
    
    CheckSnap -->|Yes| Snap["Snap to pixels"]
    CheckSnap -->|No| CheckSimplify
    Snap --> CheckSimplify
    
    CheckSimplify -->|Yes| Simplify["Simplify path"]
    CheckSimplify -->|No| CheckCurves
    Simplify --> CheckCurves
    
    CheckCurves -->|Yes| ConvertCurve["Convert curves<br/>to line segments"]
    CheckCurves -->|No| Sketch
    ConvertCurve --> Sketch
    
    Sketch["Apply sketch<br/>(if enabled)"]
    Sketch --> Output["To Rasterizer"]
```

Sources: [src/_backend_agg.cpp:121-159](), [lib/matplotlib/path.py:366-431]()

## Path Operations

### Geometric Queries

The path system provides several geometric query operations implemented in C++:

- **Point Containment**: `Path.contains_point()`, `Path.contains_points()` delegate to `point_in_path_impl()` using the Crossings Multiply ray casting algorithm [lib/matplotlib/path.py:521-613](), [src/_path.h:107-194]().
- **Path Containment**: `Path.contains_path()` and `path_in_path()` check path-in-path containment [lib/matplotlib/path.py:615-686](), [src/_path_wrapper.cpp:105-110]().
- **Path Intersection**: `Path.intersects_path()`, `path_intersects_path()`, and `path_intersects_rectangle()` handle spatial intersections [lib/matplotlib/path.py:615-686](), [src/_path_wrapper.cpp:150-174]().

Sources: [lib/matplotlib/path.py:521-686](), [src/_path.h:107-194](), [src/_path_wrapper.cpp:105-174]()

### Path Transformations

- **Affine Transformations**: Executed via `Path.transformed()` or `affine_transform_2d()` [src/_path_wrapper.cpp:121-139]().
- **Path Cleaning**: `cleanup_path()` processes paths without rendering [src/_path_wrapper.cpp:193-213]().

Title: Path Conversion Operations
```mermaid
graph TB
    subgraph "Path Conversion Methods"
        ToPolygons["Path.to_polygons"]
        Interpolated["Path.interpolated"]
        GetExtents["Path.get_extents"]
        ClipToRect["clip_path_to_rect"]
        ToPathCollection["get_path_collection_extents"]
    end
    
    subgraph "Output Formats"
        PolyList["List of (N,2) arrays"]
        InterpPath["Path (subdivided)"]
        BBox["Bbox"]
        ClippedPolys["List of Polygons"]
    end
    
    ToPolygons --> PolyList
    Interpolated --> InterpPath
    GetExtents --> BBox
    ClipToRect --> ClippedPolys
```

Sources: [lib/matplotlib/path.py:489-727](), [src/_path_wrapper.cpp:59-85]()

## Path Iteration and Access

### Iteration Methods

Title: Path Iteration APIs
```mermaid
graph TB
    subgraph "Python Iteration APIs"
        IterSegments["Path.iter_segments"]
        IterBezier["Path.iter_bezier"]
        IterConnected["Path._iter_connected_components"]
    end
    
    subgraph "Output"
        Segments["yields (vertices, code)"]
        BezierSegs["yields (BezierSegment, code)"]
        SubPaths["yields Path objects"]
    end
    
    IterSegments --> Segments
    IterBezier --> BezierSegs
    IterConnected --> SubPaths
```

Sources: [lib/matplotlib/path.py:366-488]()

### C++ PathIterator

The C++ `mpl::PathIterator` class wraps Python Path objects for efficient C++ iteration during rendering and hit testing [src/_backend_agg_basic_types.h:1-248]().

Sources: [src/_backend_agg_basic_types.h:1-248]()

## Path Processing Functions

- `cleanup_path()`: Combines NaN removal, clipping, snapping, simplification, and curve conversion [src/_path_wrapper.cpp:193-213]().
- `point_in_path()` / `points_in_path()`: Hit testing functions [src/_path_wrapper.cpp:37-56]().

Sources: [src/_path_wrapper.cpp:37-213]()

## Path Usage in Rendering

Paths are rendered through `RendererAgg::draw_path`, `RendererAgg::draw_markers`, and `RendererAgg::draw_path_collection` [src/_backend_agg.cpp:121-165](), [src/_backend_agg_wrapper.cpp:46-176]().

Title: Path Rendering Pipeline in AGG Backend
```mermaid
graph TB
    subgraph "Artist Layer"
        Line2D["Line2D"]
        Patch["Patch"]
        Collection["Collection"]
    end
    
    subgraph "Rendering Call"
        DrawPath["RendererAgg::draw_path"]
    end
    
    subgraph "AGG Backend"
        Pipeline["Path Processing Pipeline"]
        Rasterizer["agg::rasterizer_scanline_aa"]
        Renderer["agg::renderer_base"]
    end
    
    Line2D --> DrawPath
    Patch --> DrawPath
    Collection --> DrawPath
    
    DrawPath --> Pipeline
    Pipeline --> Rasterizer
    Rasterizer --> Renderer
```

Sources: [src/_backend_agg.cpp:121-165](), [src/_backend_agg_wrapper.cpp:46-176]()

Sources: [src/_backend_agg.cpp:121-165](), [src/_backend_agg_wrapper.cpp:46-176]()

---

# Page: Layout Engines

# Layout Engines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/api/layout_engine_api.rst](doc/api/layout_engine_api.rst)
- [lib/matplotlib/_constrained_layout.py](lib/matplotlib/_constrained_layout.py)
- [lib/matplotlib/_layoutgrid.py](lib/matplotlib/_layoutgrid.py)
- [lib/matplotlib/_tight_bbox.py](lib/matplotlib/_tight_bbox.py)
- [lib/matplotlib/_tight_layout.py](lib/matplotlib/_tight_layout.py)
- [lib/matplotlib/layout_engine.py](lib/matplotlib/layout_engine.py)
- [lib/matplotlib/tests/baseline_images/test_bbox_tight/bbox_inches_inset_rasterized.pdf](lib/matplotlib/tests/baseline_images/test_bbox_tight/bbox_inches_inset_rasterized.pdf)
- [lib/matplotlib/tests/test_constrainedlayout.py](lib/matplotlib/tests/test_constrainedlayout.py)
- [lib/matplotlib/tests/test_tightlayout.py](lib/matplotlib/tests/test_tightlayout.py)

</details>



## Purpose and Scope

Matplotlib's layout engine subsystem manages the positioning and sizing of `Axes`, colorbars, and figure decorations (`supertitles`, `axis labels`, and `tick labels`) to prevent overlaps and produce cohesive visual output. This page details the architectural design and implementation of the `LayoutEngine` API (`lib/matplotlib/layout_engine.py` [lib/matplotlib/layout_engine.py:1-309]()), the constraint-based solver (`lib/matplotlib/_constrained_layout.py` [lib/matplotlib/_constrained_layout.py:1-824]() and `lib/matplotlib/_layoutgrid.py` [lib/matplotlib/_layoutgrid.py:1-547]()), the heuristic bounding box adjuster (`lib/matplotlib/_tight_layout.py` [lib/matplotlib/_tight_layout.py:1-301]()), and tight bounding box export computations (`lib/matplotlib/_tight_bbox.py` [lib/matplotlib/_tight_bbox.py:1-84]()).

---

## 1. The LayoutEngine API

The layout engine infrastructure is anchored by the abstract base class `LayoutEngine` defined in `lib/matplotlib/layout_engine.py` [lib/matplotlib/layout_engine.py:32-110](). Each `Figure` instance contains a `layout_engine` property referencing a subclass instance (or `None`). At draw time, `figure.get_layout_engine().execute(fig)` is invoked as a specialized draw-time hook. Unlike general draw callbacks, layout engines are temporarily disabled during final rasterization/printing output when specific bounding box saves occur, and they inform methods like `Figure.colorbar()` whether to construct axes using `GridSpec` or direct position scaling via properties like `colorbar_gridspec` and `adjust_compatible`.

### Built-in Layout Engine Subclasses

- `TightLayoutEngine` (`lib/matplotlib/layout_engine.py` [lib/matplotlib/layout_engine.py:137-196]()): Wraps legacy tight-layout routines. Computes margin padding iteratively based on font sizes and axes decorations, then applies adjustments via `Figure.subplots_adjust()`.
- `ConstrainedLayoutEngine`: Wraps the constraint solver in `_constrained_layout.py`, aligning nested `GridSpec` hierarchies via `kiwisolver`.
- `PlaceHolderLayoutEngine` (`lib/matplotlib/layout_engine.py` [lib/matplotlib/layout_engine.py:111-136]()): Acts as a dummy container when a user clears a layout engine, preventing incompatible reassignments while maintaining configuration flags.

```mermaid
graph TD
    Fig["Figure"] -->|has property| LE["LayoutEngine"]
    LE -->|subclass| TLE["TightLayoutEngine"]
    LE -->|subclass| CLE["ConstrainedLayoutEngine"]
    LE -->|subclass| PLE["PlaceHolderLayoutEngine"]
    TLE -->|calls| DTL["_tight_layout.get_tight_layout_figure"]
    CLE -->|calls| DCL["_constrained_layout.do_constrained_layout"]

    subclassDiagram["Code Entity Mapping"]
    classDef file fill:#f9f,stroke:#333,stroke-width:2px;
    class LE layout_engine.py:LayoutEngine
    class TLE layout_engine.py:TightLayoutEngine
    class CLE layout_engine.py:ConstrainedLayoutEngine
    class DTL _tight_layout.py:_auto_adjust_subplotpars
    class DCL _constrained_layout.py:do_constrained_layout
```

Sources: `lib/matplotlib/layout_engine.py`, `lib/matplotlib/_constrained_layout.py`, `lib/matplotlib/_tight_layout.py`

---

## 2. Constrained Layout Architecture

Constrained layout uses the `kiwisolver` cassowary constraint solver to dynamically compute margins around `Axes` objects and subplots (`lib/matplotlib/_constrained_layout.py` [lib/matplotlib/_constrained_layout.py:1-154]() and `lib/matplotlib/_layoutgrid.py` [lib/matplotlib/_layoutgrid.py:1-168]()).

### Data Flow and Execution Pipeline

When `do_constrained_layout(fig, h_pad, w_pad, ...)` executes during figure rendering:
1. `make_layoutgrids(fig, None, rect=rect)` builds a hierarchical tree of `LayoutGrid` instances mirroring the `GridSpec` and `SubFigure` nesting structure.
2. The algorithm loops twice to handle font/ticklabel size adjustments that mutate upon initial repositioning.
3. `make_layout_margins()` extracts bounding boxes of decorations (tick labels, axes labels, titles, and colorbars) using the active renderer.
4. `layoutgrids[fig].update_variables()` solves the linear constraint system.
5. `reposition_axes()` applies the resolved bounding coordinates back to the respective `Axes` instances.

```mermaid
graph TD
    Start["Figure.draw() / execute()"] --> MakeGrids["_constrained_layout.make_layoutgrids"]
    MakeGrids --> LoopInit["Begin Iteration Loop (x2)"]
    LoopInit --> Margins["_constrained_layout.make_layout_margins"]
    Margins --> Match["_constrained_layout.match_submerged_margins"]
    Match --> Solve["LayoutGrid.update_variables()"]
    Solve --> Check{"check_no_collapsed_axes?"}
    Check -->|Yes| Repos["_constrained_layout.reposition_axes"]
    Check -->|No| Warn["Emit Collapse Warning"]
    Repos --> Reset["_constrained_layout.reset_margins"]
    Reset --> EndLoop{"Loop Complete?"}
    EndLoop -->|No| LoopInit
    EndLoop -->|Yes| Finish["Return layoutgrids"]

    subclassDiagram["Code Entity Mapping"]
    class MakeGrids _constrained_layout.py:make_layoutgrids
    class Margins _constrained_layout.py:make_layout_margins
    class Solve _layoutgrid.py:LayoutGrid.update_variables
    class Repos _constrained_layout.py:reposition_axes
```

Sources: `lib/matplotlib/_constrained_layout.py`, `lib/matplotlib/_layoutgrid.py`

### The `LayoutGrid` Class

The `LayoutGrid` class (`lib/matplotlib/_layoutgrid.py` [lib/matplotlib/_layoutgrid.py:31-104]()) represents a `nrows` by `ncols` matrix of boxes analogous to a `GridSpec`. Each cell maintains:
- Left, right, bottom, and top boundary `kiwi.Variable` instances.
- Inner and outer margins (`left`, `right`, `bottom`, `top`, plus colorbar-specific margins `leftcb`, `rightcb`, etc.).
- Hard constraints ensuring right bounds exceed left bounds, and inner widths/heights respect `width_ratios` and `height_ratios` (`lib/matplotlib/_layoutgrid.py` [lib/matplotlib/_layoutgrid.py:130-163]()).

Sources: `lib/matplotlib/_layoutgrid.py`

---

## 3. Tight Layout Architecture

`TightLayoutEngine` relies on routines in `lib/matplotlib/_tight_layout.py` [lib/matplotlib/_tight_layout.py:1-157]() to analyze bounding boxes of figure components without a linear solver, returning fixed subplot parameters (`left`, `right`, `bottom`, `top`, `wspace`, `hspace`).

### Execution Pipeline

The core function `_auto_adjust_subplotpars()` (`lib/matplotlib/_tight_layout.py` [lib/matplotlib/_tight_layout.py:20-157]()) performs the following steps:
1. Computes base font size in inches and padding offsets (`pad_inch`, `vpad_inch`, `hpad_inch`).
2. Iterates over subplots and aggregates raw tight bounding boxes via `martist._get_tightbbox_for_layout_only(ax, renderer)`.
3. Calculates required space deltas (`hspaces`, `vspaces`) between axes and figure boundaries.
4. Adjusts margins if figure suptitles (`fig._suptitle`) or suplebels (`fig._supylabel`, `fig._supxlabel`) are present and active in layout.
5. Validates that margins do not exceed total figure dimensions ($\ge 1.0$), issuing a warning and aborting if constraints cannot be satisfied.

```mermaid
graph TD
    TLStart["TightLayoutEngine.execute()"] --> Renderer["fig._get_renderer()"]
    Renderer --> AutoAdj["_tight_layout._auto_adjust_subplotpars"]
    AutoAdj --> GetBBox["martist._get_tightbbox_for_layout_only"]
    GetBBox --> Accumulate["Compute hspaces and vspaces matrices"]
    Accumulate --> SupCheck["Evaluate Suptitle & Suplabel Extents"]
    SupCheck --> CheckLimits{"margin_left + margin_right >= 1?"}
    CheckLimits -->|Yes| WarnAbort["Warn & Return None"]
    CheckLimits -->|No| CalcSpacing["Compute wspace & hspace ratios"]
    CalcSpacing --> Apply["fig.subplots_adjust(**kwargs)"]

    subclassDiagram["Code Entity Mapping"]
    class TLStart layout_engine.py:TightLayoutEngine.execute
    class AutoAdj _tight_layout.py:_auto_adjust_subplotpars
    class GetBBox artist.py:_get_tightbbox_for_layout_only
    class Apply figure.py:Figure.subplots_adjust
```

Sources: `lib/matplotlib/_tight_layout.py`, `lib/matplotlib/layout_engine.py`

---

## 4. Tight Bounding Box Computation (`_tight_bbox.py`)

When exporting figures with `bbox_inches='tight'`, `matplotlib._tight_bbox` (`lib/matplotlib/_tight_bbox.py` [lib/matplotlib/_tight_bbox.py:1-84]()) temporarily rescales and repositions the figure canvas to clip out extraneous whitespace.

### Key Functions

- `adjust_bbox(fig, bbox_inches, renderer, fixed_dpi=None)` (`lib/matplotlib/_tight_bbox.py` [lib/matplotlib/_tight_bbox.py:8-70]()):
  - Iterates through all axes, disabling active `axes_locator` callbacks and overriding `apply_aspect` methods with no-ops to freeze positions.
  - Recalculates `fig.bbox`, `fig.bbox_inches`, and `fig.transFigure._boxout` based on target `bbox_inches` dimensions and DPI scaling.
  - Returns a `restore_bbox` closure function that reverts all figure transforms, bounding boxes, and aspect override hooks.
- `process_figure_for_rasterizing(fig, bbox_inches_restore, renderer, fixed_dpi=None)` (`lib/matplotlib/_tight_bbox.py` [lib/matplotlib/_tight_bbox.py:73-84]()): Restores and re-adjusts bounding boxes dynamically if figure DPI changes mid-draw during rasterization passes.

Sources: `lib/matplotlib/_tight_bbox.py`

---

## 5. Gridspec Interaction

Layout engines interact closely with `GridSpec` and `SubplotSpec`. 
- When `constrained_layout` is active, every `GridSpec` creates or attaches to a `LayoutGrid` node. Subgrid specs (`GridSpecFromSubplotSpec`) recursively nest child `LayoutGrid` objects into parent cells via `LayoutGrid.add_child()` (`lib/matplotlib/_layoutgrid.py` [lib/matplotlib/_layoutgrid.py:164-168]()).
- Colorbars created via `Figure.colorbar()` inspect the layout engine's `colorbar_gridspec` property (`lib/matplotlib/layout_engine.py` [lib/matplotlib/layout_engine.py:78-86]()). If `True`, colorbars occupy dedicated sub-cells within the parent `GridSpec`, allowing the constraint solver or tight layout algorithm to size them alongside primary axes.

Sources: `lib/matplotlib/_constrained_layout.py`, `lib/matplotlib/_layoutgrid.py`, `lib/matplotlib/layout_engine.py`

---

# Page: Backend and Rendering System

# Backend and Rendering System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/sphinxext/math_symbol_table.py](doc/sphinxext/math_symbol_table.py)
- [lib/matplotlib/_mathtext.py](lib/matplotlib/_mathtext.py)
- [lib/matplotlib/_mathtext_data.py](lib/matplotlib/_mathtext_data.py)
- [lib/matplotlib/backend_bases.py](lib/matplotlib/backend_bases.py)
- [lib/matplotlib/backend_managers.py](lib/matplotlib/backend_managers.py)
- [lib/matplotlib/backend_tools.py](lib/matplotlib/backend_tools.py)
- [lib/matplotlib/backends/__init__.py](lib/matplotlib/backends/__init__.py)
- [lib/matplotlib/backends/_backend_pdf_ps.py](lib/matplotlib/backends/_backend_pdf_ps.py)
- [lib/matplotlib/backends/_backend_tk.py](lib/matplotlib/backends/_backend_tk.py)
- [lib/matplotlib/backends/backend_agg.py](lib/matplotlib/backends/backend_agg.py)
- [lib/matplotlib/backends/backend_cairo.py](lib/matplotlib/backends/backend_cairo.py)
- [lib/matplotlib/backends/backend_gtk3.py](lib/matplotlib/backends/backend_gtk3.py)
- [lib/matplotlib/backends/backend_gtk4.py](lib/matplotlib/backends/backend_gtk4.py)
- [lib/matplotlib/backends/backend_macosx.py](lib/matplotlib/backends/backend_macosx.py)
- [lib/matplotlib/backends/backend_pdf.py](lib/matplotlib/backends/backend_pdf.py)
- [lib/matplotlib/backends/backend_ps.py](lib/matplotlib/backends/backend_ps.py)
- [lib/matplotlib/backends/backend_qt.py](lib/matplotlib/backends/backend_qt.py)
- [lib/matplotlib/backends/backend_qt5.py](lib/matplotlib/backends/backend_qt5.py)
- [lib/matplotlib/backends/backend_qt5agg.py](lib/matplotlib/backends/backend_qt5agg.py)
- [lib/matplotlib/backends/backend_qt5cairo.py](lib/matplotlib/backends/backend_qt5cairo.py)
- [lib/matplotlib/backends/backend_svg.py](lib/matplotlib/backends/backend_svg.py)
- [lib/matplotlib/backends/backend_tkagg.py](lib/matplotlib/backends/backend_tkagg.py)
- [lib/matplotlib/backends/backend_wx.py](lib/matplotlib/backends/backend_wx.py)
- [lib/matplotlib/backends/qt_compat.py](lib/matplotlib/backends/qt_compat.py)
- [lib/matplotlib/mathtext.py](lib/matplotlib/mathtext.py)
- [lib/matplotlib/tests/test_backend_bases.py](lib/matplotlib/tests/test_backend_bases.py)
- [lib/matplotlib/tests/test_backend_gtk3.py](lib/matplotlib/tests/test_backend_gtk3.py)
- [lib/matplotlib/tests/test_backend_pdf.py](lib/matplotlib/tests/test_backend_pdf.py)
- [lib/matplotlib/tests/test_backend_ps.py](lib/matplotlib/tests/test_backend_ps.py)
- [lib/matplotlib/tests/test_backend_qt.py](lib/matplotlib/tests/test_backend_qt.py)
- [lib/matplotlib/tests/test_backend_svg.py](lib/matplotlib/tests/test_backend_svg.py)
- [lib/matplotlib/tests/test_mathtext.py](lib/matplotlib/tests/test_mathtext.py)
- [src/_macosx.m](src/_macosx.m)

</details>



**Purpose**: This document provides a high-level overview of Matplotlib's backend architecture and rendering pipeline [lib/matplotlib/backend_bases.py:1-26](). It details how the core plotting system decouples scene graphs from specific output targets and introduces the child pages covering interactive GUI backends [lib/matplotlib/backends/backend_wx.py:1-35](), rasterization engines [lib/matplotlib/backends/backend_agg.py:1-22](), vector outputs [lib/matplotlib/backends/backend_pdf.py:1-46](), text rendering [lib/matplotlib/mathtext.py:1-16](), and web integration.

**Scope**: As a parent page, this document outlines the overall backend hierarchy and routing mechanisms. For deep technical details, implementations, and optimization strategies, refer to the respective child sections below.

---

## 3.1. Backend Architecture

The backend architecture uses an abstraction layer defined in `lib/matplotlib/backend_bases.py` that separates `.Figure` objects from backend-specific drawing surfaces and user interfaces [lib/matplotlib/backend_bases.py:1-26](). The primary abstract primitives include `FigureCanvasBase` for managing drawing areas and user input events, `RendererBase` for defining drawing operations, and `GraphicsContextBase` for holding styling states such as colors, line styles, and clipping regions [lib/matplotlib/backend_bases.py:1-20]().

Backends register themselves for specific file extensions or output formats using `register_backend()` and `get_registered_canvas_class()`, allowing Matplotlib to dynamically load the appropriate canvas module when saving or displaying figures [lib/matplotlib/backend_bases.py:101-132]().

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        FIG["FigureCanvasBase"]
        REND["RendererBase"]
        GC["GraphicsContextBase"]
    end

    subgraph "CodeEntitySpace - lib/matplotlib/backend_bases.py"
        CANVAS["class FigureCanvasBase<br/>lib/matplotlib/backend_bases.py:1703"]
        RENDERER["class RendererBase<br/>lib/matplotlib/backend_bases.py:134"]
        GCONTEXT["class GraphicsContextBase<br/>lib/matplotlib/backend_bases.py:693"]
        REG["def register_backend()<br/>lib/matplotlib/backend_bases.py:101"]
    end

    FIG --> CANVAS
    REND --> RENDERER
    GC --> GCONTEXT

    Sources: [lib/matplotlib/backend_bases.py:1-26](), [lib/matplotlib/backend_bases.py:101-132](), [lib/matplotlib/backend_bases.py:134-178](), [lib/matplotlib/backend_bases.py:693-742](), [lib/matplotlib/backend_bases.py:1703-1850]()
```

For details, see [Backend Architecture](#3.1).

---

## 3.2. Interactive GUI Backends

Interactive backends integrate Matplotlib canvases into native windowing toolkits such as Qt [lib/matplotlib/backends/backend_qt5.py:1-23](), Tkinter [lib/matplotlib/backends/_backend_tk.py:1-25](), WxPython [lib/matplotlib/backends/backend_wx.py:1-35](), GTK [lib/matplotlib/backends/backend_gtk3.py:1-42](), and macOS Cocoa [src/_macosx.m:1-90](). These backends handle native event loops, translate window manager events (mouse clicks, key presses, window resizing) into Matplotlib `MouseEvent` and `KeyEvent` instances, and manage cursor shapes and toolbars.

GUI backends typically employ multiple inheritance, combining a rendering backend (such as `RendererAgg`) with a framework-specific widget subclass (e.g., `FigureCanvasQT`, `FigureCanvasTk`, `FigureCanvasGTK3`) to ensure high-performance screen updates and proper scaling across high-DPI displays.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        QT["Qt Backend"]
        TK["Tkinter Backend"]
        MAC["macOS Backend"]
    end

    subgraph "CodeEntitySpace - lib/matplotlib/backends"
        QT_CLS["class _BackendQT5<br/>lib/matplotlib/backends/backend_qt5.py:21"]
        TK_CANVAS["class FigureCanvasTk<br/>lib/matplotlib/backends/_backend_tk.py"]
        MAC_VIEW["interface View : NSView<br/>src/_macosx.m:171"]
    end

    QT --> QT_CLS
    TK --> TK_CANVAS
    MAC --> MAC_VIEW

    Sources: [lib/matplotlib/backends/backend_qt5.py:1-23](), [lib/matplotlib/backends/_backend_tk.py:1-25](), [src/_macosx.m:166-180]()
```

For details, see [Interactive GUI Backends](#3.2).

---

## 3.3. AGG Rendering Engine

The Anti-Grain Geometry (AGG) backend provides high-quality 2D rasterization, serving as the default rendering engine for non-interactive PNG output and supporting most GUI backend screen displays [lib/matplotlib/backends/backend_agg.py:1-44](). The Python class `RendererAgg` interfaces with the compiled C++ extension `_RendererAgg` defined in `src/_backend_agg.cpp` [lib/matplotlib/backends/backend_agg.py:71-90]().

AGG handles complex vector primitives, alpha blending, anti-aliased scanline conversion, and pattern filling. Performance optimizations include path chunking to prevent cell buffer overflows on dense geometries [lib/matplotlib/backends/backend_agg.py:113-145]() and efficient region copying via `copy_from_bbox` for animation blitting [lib/matplotlib/backends/backend_agg.py:101-107]().

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        AGGR["AGG Renderer Wrapper"]
        CPP_EXT["C++ Rasterizer Extension"]
    end

    subgraph "CodeEntitySpace"
        PY_AGG["class RendererAgg<br/>lib/matplotlib/backends/backend_agg.py:71"]
        CPP_AGG["class RendererAgg<br/>src/_backend_agg.cpp"]
    end

    AGGR --> PY_AGG
    PY_AGG --> CPP_AGG

    Sources: [lib/matplotlib/backends/backend_agg.py:71-110]()
```

For details, see [AGG Rendering Engine](#3.3).

---

## 3.4. Vector Output Backends

Vector backends generate resolution-independent graphical output by emitting format-specific drawing commands and primitives [lib/matplotlib/backends/backend_ps.py:1-4](), [lib/matplotlib/backends/backend_pdf.py:1-50](), [lib/matplotlib/backends/backend_svg.py:107-150](). The PostScript (`backend_ps`) [lib/matplotlib/backends/backend_ps.py:1-4](), PDF (`backend_pdf`) [lib/matplotlib/backends/backend_pdf.py:1-50](), and SVG (`backend_svg`) [lib/matplotlib/backends/backend_svg.py:107-150]() backends directly translate paths, text, and styles into their respective specification formats. Additionally, the Cairo backend (`backend_cairo`) [lib/matplotlib/backends/backend_cairo.py:1-8]() provides vector rendering via pycairo or cairocffi, while `MixedModeRenderer` automatically switches between vector and raster modes to optimize file size and rendering fidelity for complex scenes.

Font embedding and subsetting are critical features of vector backends, ensuring that documents render identically across systems without requiring external font installations.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        PDF["PDF Output"]
        PS["PostScript Output"]
        SVG["SVG Output"]
    end

    subgraph "CodeEntitySpace - lib/matplotlib/backends"
        PDF_CLS["module backend_pdf<br/>lib/matplotlib/backends/backend_pdf.py:1"]
        PS_CLS["module backend_ps<br/>lib/matplotlib/backends/backend_ps.py:1"]
        SVG_WRITER["class _XMLWriter<br/>lib/matplotlib/backends/backend_svg.py:108"]
    end

    PDF --> PDF_CLS
    PS --> PS_CLS
    SVG --> SVG_WRITER

    Sources: [lib/matplotlib/backends/backend_pdf.py:1-50](), [lib/matplotlib/backends/backend_ps.py:1-10](), [lib/matplotlib/backends/backend_svg.py:107-150]()
```

For details, see [Vector Output Backends](#3.4).

---

## 3.5. Text and Font Rendering

Text rendering bridges high-level text artists with low-level font engines and backend display mechanisms [lib/matplotlib/backends/backend_agg.py:38-42](). Matplotlib integrates FreeType through the `ft2font` C++ extension wrapper to load font faces, extract glyph outlines, and compute character metrics [lib/matplotlib/mathtext.py:23-26]().

The `font_manager` subsystem scans system font paths to match requested `FontProperties` against available family names, weights, and styles. Renderers then either rasterize glyphs directly into pixel buffers (via AGG) or embed font descriptors and path vectors into vector output files.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        FONT["Font Manager and FT2Font"]
    end

    subgraph "CodeEntitySpace"
        FT["module matplotlib.ft2font<br/>lib/matplotlib/ft2font.py"]
        FM["module matplotlib.font_manager<br/>lib/matplotlib/font_manager.py"]
    end

    FONT --> FT
    FONT --> FM

    Sources: [lib/matplotlib/backends/backend_agg.py:35-44]()
```

For details, see [Text and Font Rendering](#3.5).

---

## 3.6. Mathtext and TeX Support

Matplotlib includes an internal parser (`MathTextParser`) that interprets a subset of TeX math syntax and renders mathematical expressions using specialized font sets such as Computer Modern, DejaVu, and STIX [lib/matplotlib/mathtext.py:1-16](). 

For full TeX rendering capabilities, the `texmanager` subsystem can delegate typesetting directly to an external LaTeX installation, compiling expressions into DVI or PDF fragments that are subsequently parsed (`dviread`) and rendered onto the canvas.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        PARSER["MathText Parser"]
    end

    subgraph "CodeEntitySpace"
        MTP["class MathTextParser<br/>lib/matplotlib/mathtext.py:37"]
    end

    PARSER --> MTP

    Sources: [lib/matplotlib/mathtext.py:37-65]()
```

For details, see [Mathtext and TeX Support](#3.6).

---

## 3.7. Web Backends (WebAgg/nbagg)

Web-based backends enable interactive Matplotlib figures within web browsers and Jupyter notebooks. The `backend_webagg_core` module establishes a communication protocol between the Python rendering engine and a client-side JavaScript implementation (`mpl.js`).

Using a Tornado web server, WebAgg transmits figure updates, image buffers, and user interaction events over WebSockets, allowing remote users to pan, zoom, and inspect plots seamlessly inside web clients and notebook environments.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        WEB["WebAgg and Jupyter Integration"]
    end

    subgraph "CodeEntitySpace"
        WCORE["module backend_webagg_core<br/>lib/matplotlib/backends/backend_webagg_core.py"]
    end

    WEB --> WCORE

    Sources: [lib/matplotlib/backend_bases.py:1-26]()
```

For details, see [Web Backends (WebAgg/nbagg)](#3.7).

---

# Page: Backend Architecture

# Backend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/matplotlib/_enums.py](lib/matplotlib/_enums.py)
- [lib/matplotlib/_enums.pyi](lib/matplotlib/_enums.pyi)
- [lib/matplotlib/backend_bases.py](lib/matplotlib/backend_bases.py)
- [lib/matplotlib/backend_managers.py](lib/matplotlib/backend_managers.py)
- [lib/matplotlib/backend_tools.py](lib/matplotlib/backend_tools.py)
- [lib/matplotlib/backend_tools.pyi](lib/matplotlib/backend_tools.pyi)
- [lib/matplotlib/backends/__init__.py](lib/matplotlib/backends/__init__.py)
- [lib/matplotlib/backends/_backend_tk.py](lib/matplotlib/backends/_backend_tk.py)
- [lib/matplotlib/backends/backend_gtk3.py](lib/matplotlib/backends/backend_gtk3.py)
- [lib/matplotlib/backends/backend_gtk4.py](lib/matplotlib/backends/backend_gtk4.py)
- [lib/matplotlib/backends/backend_macosx.py](lib/matplotlib/backends/backend_macosx.py)
- [lib/matplotlib/backends/backend_qt.py](lib/matplotlib/backends/backend_qt.py)
- [lib/matplotlib/backends/backend_qt5.py](lib/matplotlib/backends/backend_qt5.py)
- [lib/matplotlib/backends/backend_qt5agg.py](lib/matplotlib/backends/backend_qt5agg.py)
- [lib/matplotlib/backends/backend_qt5cairo.py](lib/matplotlib/backends/backend_qt5cairo.py)
- [lib/matplotlib/backends/backend_template.py](lib/matplotlib/backends/backend_template.py)
- [lib/matplotlib/backends/backend_tkagg.py](lib/matplotlib/backends/backend_tkagg.py)
- [lib/matplotlib/backends/backend_wx.py](lib/matplotlib/backends/backend_wx.py)
- [lib/matplotlib/backends/qt_compat.py](lib/matplotlib/backends/qt_compat.py)
- [lib/matplotlib/backends/registry.py](lib/matplotlib/backends/registry.py)
- [lib/matplotlib/backends/registry.pyi](lib/matplotlib/backends/registry.pyi)
- [lib/matplotlib/dviread.pyi](lib/matplotlib/dviread.pyi)
- [lib/matplotlib/tests/test_backend_bases.py](lib/matplotlib/tests/test_backend_bases.py)
- [lib/matplotlib/tests/test_backend_gtk3.py](lib/matplotlib/tests/test_backend_gtk3.py)
- [lib/matplotlib/tests/test_backend_nbagg.py](lib/matplotlib/tests/test_backend_nbagg.py)
- [lib/matplotlib/tests/test_backend_qt.py](lib/matplotlib/tests/test_backend_qt.py)
- [lib/matplotlib/tests/test_backend_registry.py](lib/matplotlib/tests/test_backend_registry.py)
- [lib/matplotlib/tests/test_backend_template.py](lib/matplotlib/tests/test_backend_template.py)
- [lib/matplotlib/tests/test_backend_webagg.py](lib/matplotlib/tests/test_backend_webagg.py)
- [lib/matplotlib/tests/test_determinism.py](lib/matplotlib/tests/test_determinism.py)
- [lib/matplotlib/tests/test_matplotlib.py](lib/matplotlib/tests/test_matplotlib.py)
- [lib/matplotlib/tests/test_texmanager.py](lib/matplotlib/tests/test_texmanager.py)
- [src/_macosx.m](src/_macosx.m)

</details>



This page documents Matplotlib's backend architecture, focusing on `FigureCanvasBase`, `RendererBase`, `GraphicsContextBase`, the event system, `ToolManager`, the backend registry, and `backend_template.py`. The backend system abstracts rendering and user interaction, allowing Matplotlib to support multiple GUI frameworks (Qt, Tk, Wx, GTK, macOS) and file formats (PNG, PDF, SVG, PS) through a common interface.

## Abstract Base Classes

The backend architecture is built on foundational abstract base classes defined in `lib/matplotlib/backend_bases.py`. These classes define the primitives that all renderers, graphics contexts, and canvases must implement.

```mermaid
classDiagram
    class RendererBase {
        +_texmanager: TexManager
        +_text2path: TextToPath
        +draw_path(gc, path, transform, rgbFace)*
        +draw_image(gc, x, y, im, transform)*
        +draw_gouraud_triangles(gc, triangles_array, colors_array, transform)*
        +new_gc() GraphicsContextBase
    }
    
    class GraphicsContextBase {
        -_alpha: float
        -_antialiased: int
        -_linewidth: float
        +set_alpha(alpha)
        +set_linewidth(w)
        +set_clip_rectangle(rectangle)
    }
    
    class FigureCanvasBase {
        +figure: Figure
        +manager: FigureManagerBase
        +draw()
        +draw_idle()
        +mpl_connect(s, func) int
        +mpl_disconnect(cid)
    }

    class FigureManagerBase {
        +canvas: FigureCanvasBase
        +num: int
        +show()
        +destroy()
    }
    
    RendererBase --> GraphicsContextBase : "creates via new_gc()"
    FigureManagerBase --> FigureCanvasBase : manages
```
Sources: [lib/matplotlib/backend_bases.py:134-153](), [lib/matplotlib/backend_bases.py:693-715](), [lib/matplotlib/backend_bases.py:1726-1750](), [lib/matplotlib/backend_bases.py:2728-2750]()

- **`RendererBase`** (`[lib/matplotlib/backend_bases.py:134-153]()`): Handles drawing and rendering operations. Backends must implement `draw_path()`, `draw_image()`, and `draw_gouraud_triangles()`.
- **`GraphicsContextBase`** (`[lib/matplotlib/backend_bases.py:693-715]()`): Encapsulates drawing state such as line width, alpha, dashes, and clipping regions.
- **`FigureCanvasBase`** (`[lib/matplotlib/backend_bases.py:1726-1750]()`): The abstraction layer separating the `.Figure` from backend-specific drawing areas and event loops.
- **`FigureManagerBase`** (`[lib/matplotlib/backend_bases.py:2728-2750]()`): Manages the window or container holding the canvas.

Sources: [lib/matplotlib/backend_bases.py:134-153](), [lib/matplotlib/backend_bases.py:693-715](), [lib/matplotlib/backend_bases.py:1726-1750](), [lib/matplotlib/backend_bases.py:2728-2750]()

## Backend Registry and the Backend Template

Matplotlib uses a registry mechanism to map file extensions to backend implementations and module paths.

```mermaid
flowchart TD
    Req["plt.savefig('plot.png')"] --> Ext["Extract Extension 'png'"]
    Ext --> Reg["register_backend() / _default_backends"]
    Reg --> Resolve["get_registered_canvas_class('png')"]
    Resolve --> Imp["importlib.import_module('matplotlib.backends.backend_agg')"]
    Imp --> Cls["FigureCanvasAgg"]
```
Sources: [lib/matplotlib/backend_bases.py:63-131]()

### Backend Registration Functions
- `register_backend(format, backend, description=None)` (`[lib/matplotlib/backend_bases.py:101-118]()`): Associates a file extension (`format`) with a backend module string or canvas class.
- `get_registered_canvas_class(format)` (`[lib/matplotlib/backend_bases.py:120-131]()`): Performs lazy import of the required backend module and returns the `FigureCanvas` class.

### Backend Template (`backend_template.py`)
`lib/matplotlib/backends/backend_template.py` serves as a reference implementation and skeleton for developers creating new backends. It defines minimal implementations of `FigureCanvas`, `FigureManager`, `GraphicsContext`, and `Renderer` subclasses.

Sources: [lib/matplotlib/backend_bases.py:63-131](), [lib/matplotlib/backends/backend_template.py:1-50]()

## Event System and Tool Manager

The event system translates GUI-level inputs into Matplotlib events (`Event`, `MouseEvent`, `KeyEvent`, etc.), processed via `CallbackRegistry` (`[lib/matplotlib/backend_bases.py]()`). 

### Tool Manager Architecture
The `ToolManager` (`[lib/matplotlib/backend_managers.py]()`) coordinates high-level UI tools (e.g., zoom, pan, save) independently of the underlying GUI toolbar.

```mermaid
classDiagram
    class ToolManager {
        +_canvas: FigureCanvasBase
        +active_toggle: ToolToggleBase
        +add_tool(name, tool_class, ...)
        +remove_tool(name)
        +trigger_tool(name, sender, event, data)
        +get_tool(name)
    }

    class ToolBase {
        +name: str
        +toolmanager: ToolManager
        +figure: Figure
        +trigger(sender, event, data)
    }

    class ToolToggleBase {
        +radio_group: str
        +toggled: bool
        +enable(event)
        +disable(event)
    }

    ToolManager --> ToolBase : manages
    ToolBase <|-- ToolToggleBase
```
Sources: [lib/matplotlib/backend_tools.py:73-213](), [lib/matplotlib/backend_managers.py:1-50]()

- **`ToolBase`** (`[lib/matplotlib/backend_tools.py:73-160]()`): Base class for stateless tools triggered by keymaps or toolbar actions.
- **`ToolToggleBase`** (`[lib/matplotlib/backend_tools.py:162-213]()`): Base class for stateful toggle tools (such as zoom/pan modes), supporting mutually exclusive `radio_group` configurations.

Sources: [lib/matplotlib/backend_bases.py:15-25](), [lib/matplotlib/backend_tools.py:73-213](), [lib/matplotlib/backend_managers.py:1-50]()

## Backend Types and Inheritance

Matplotlib backends generally fall into three design categories:
1. **Pure Rendering Backends**: Produce vector or raster files directly (`backend_agg`, `backend_pdf`, `backend_svg`, `backend_ps`).
2. **GUI Backends**: Provide windowing and event loops without direct high-level drawing (`backend_qt`, `_backend_tk`, `backend_wx`, `backend_gtk3`, `backend_macosx`).
3. **Composite Backends**: Combine AGG rasterization with GUI toolkits via multiple inheritance (e.g., `FigureCanvasQTAgg` inheriting from `FigureCanvasAgg` and `FigureCanvasQT` `[lib/matplotlib/backends/backend_qt.py]`, `FigureCanvasTkAgg` `[lib/matplotlib/backends/backend_tkagg.py:8-16]()`).

Sources: [lib/matplotlib/backends/backend_qt.py:1-20](), [lib/matplotlib/backends/backend_tkagg.py:8-16]()

## Timer and Animation Support

Interactive backends implement periodic timers subclassed from `TimerBase` (`[lib/matplotlib/backend_bases.py:1024-1225]()`) to drive animations (`FuncAnimation`) and asynchronous updates.

```mermaid
classDiagram
    class TimerBase {
        +interval: int
        +single_shot: bool
        +start()
        +stop()
        +add_callback(func, *args, **kwargs)
        +_timer_start()*
        +_timer_stop()*
    }

    class TimerQT {
        -_timer: QTimer
        +_timer_start()
        +_timer_stop()
    }

    class TimerTk {
        -_timer: str
        +parent: Widget
        +_timer_start()
        +_timer_stop()
    }

    TimerBase <|-- TimerQT
    TimerBase <|-- TimerTk
```
Sources: [lib/matplotlib/backend_bases.py:1024-1225](), [lib/matplotlib/backends/backend_qt.py:180-215](), [lib/matplotlib/backends/_backend_tk.py:152-188]()

- `TimerBase` (`[lib/matplotlib/backend_bases.py:1024-1225]()`): Manages callbacks, intervals, and single-shot execution states.
- `TimerQT` (`[lib/matplotlib/backends/backend_qt.py:180-215]()`): Wraps `QtCore.QTimer`.
- `TimerTk` (`[lib/matplotlib/backends/_backend_tk.py:152-188]()`): Uses Tkinter's `after()` and `after_cancel()` scheduling.

Sources: [lib/matplotlib/backend_bases.py:1024-1225](), [lib/matplotlib/backends/backend_qt.py:180-215](), [lib/matplotlib/backends/_backend_tk.py:152-188]()

---

# Page: Interactive GUI Backends

# Interactive GUI Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/matplotlib/backend_bases.py](lib/matplotlib/backend_bases.py)
- [lib/matplotlib/backend_managers.py](lib/matplotlib/backend_managers.py)
- [lib/matplotlib/backend_tools.py](lib/matplotlib/backend_tools.py)
- [lib/matplotlib/backends/__init__.py](lib/matplotlib/backends/__init__.py)
- [lib/matplotlib/backends/_backend_gtk.py](lib/matplotlib/backends/_backend_gtk.py)
- [lib/matplotlib/backends/_backend_tk.py](lib/matplotlib/backends/_backend_tk.py)
- [lib/matplotlib/backends/backend_gtk3.py](lib/matplotlib/backends/backend_gtk3.py)
- [lib/matplotlib/backends/backend_gtk3agg.py](lib/matplotlib/backends/backend_gtk3agg.py)
- [lib/matplotlib/backends/backend_gtk3cairo.py](lib/matplotlib/backends/backend_gtk3cairo.py)
- [lib/matplotlib/backends/backend_gtk4.py](lib/matplotlib/backends/backend_gtk4.py)
- [lib/matplotlib/backends/backend_gtk4agg.py](lib/matplotlib/backends/backend_gtk4agg.py)
- [lib/matplotlib/backends/backend_gtk4cairo.py](lib/matplotlib/backends/backend_gtk4cairo.py)
- [lib/matplotlib/backends/backend_macosx.py](lib/matplotlib/backends/backend_macosx.py)
- [lib/matplotlib/backends/backend_qt.py](lib/matplotlib/backends/backend_qt.py)
- [lib/matplotlib/backends/backend_qt5.py](lib/matplotlib/backends/backend_qt5.py)
- [lib/matplotlib/backends/backend_qt5agg.py](lib/matplotlib/backends/backend_qt5agg.py)
- [lib/matplotlib/backends/backend_qt5cairo.py](lib/matplotlib/backends/backend_qt5cairo.py)
- [lib/matplotlib/backends/backend_qtagg.py](lib/matplotlib/backends/backend_qtagg.py)
- [lib/matplotlib/backends/backend_qtcairo.py](lib/matplotlib/backends/backend_qtcairo.py)
- [lib/matplotlib/backends/backend_tkagg.py](lib/matplotlib/backends/backend_tkagg.py)
- [lib/matplotlib/backends/backend_tkcairo.py](lib/matplotlib/backends/backend_tkcairo.py)
- [lib/matplotlib/backends/backend_wx.py](lib/matplotlib/backends/backend_wx.py)
- [lib/matplotlib/backends/backend_wxagg.py](lib/matplotlib/backends/backend_wxagg.py)
- [lib/matplotlib/backends/backend_wxcairo.py](lib/matplotlib/backends/backend_wxcairo.py)
- [lib/matplotlib/backends/qt_compat.py](lib/matplotlib/backends/qt_compat.py)
- [lib/matplotlib/backends/qt_editor/_formlayout.py](lib/matplotlib/backends/qt_editor/_formlayout.py)
- [lib/matplotlib/backends/qt_editor/figureoptions.py](lib/matplotlib/backends/qt_editor/figureoptions.py)
- [lib/matplotlib/tests/test_backend_bases.py](lib/matplotlib/tests/test_backend_bases.py)
- [lib/matplotlib/tests/test_backend_gtk3.py](lib/matplotlib/tests/test_backend_gtk3.py)
- [lib/matplotlib/tests/test_backend_qt.py](lib/matplotlib/tests/test_backend_qt.py)
- [src/_macosx.m](src/_macosx.m)

</details>



## Purpose and Scope

This document describes the concrete GUI backend implementations that enable interactive matplotlib figures in various windowing systems. Each backend provides platform-specific integration with a native GUI toolkit, translating native events into matplotlib events and managing the display window lifecycle.

For the abstract backend architecture and base classes, see [Backend Architecture](#3.1). For rendering implementations, see [AGG Rendering Engine](#3.3) and [Vector Output Backends](#3.4).

Sources: `[lib/matplotlib/backend_bases.py:1-26]()`, `[lib/matplotlib/backends/backend_qt.py:1-20]()`, `[lib/matplotlib/backends/_backend_tk.py:1-25]()`

## Available GUI Backends

Matplotlib supports multiple GUI toolkits, each with multiple rendering combinations:

| Backend Name | GUI Toolkit | Renderer | Primary Module | Canvas Class |
|-------------|-------------|----------|----------------|--------------|
| QtAgg | Qt5/Qt6 | AGG | `backend_qtagg.py` | `FigureCanvasQTAgg` |
| Qt5Agg | Qt5 | AGG | `backend_qt5agg.py` | `FigureCanvasQTAgg` |
| QtCairo | Qt5/Qt6 | Cairo | `backend_qtcairo.py` | `FigureCanvasQTCairo` |
| Qt5Cairo | Qt5 | Cairo | `backend_qt5cairo.py` | `FigureCanvasQTCairo` |
| TkAgg | Tkinter | AGG | `backend_tkagg.py` | `FigureCanvasTkAgg` |
| TkCairo | Tkinter | Cairo | `backend_tkcairo.py` | `FigureCanvasTkCairo` |
| GTK3Agg | GTK 3.x | AGG | `backend_gtk3agg.py` | `FigureCanvasGTK3Agg` |
| GTK3Cairo | GTK 3.x | Cairo | `backend_gtk3cairo.py` | `FigureCanvasGTK3Cairo` |
| GTK4Agg | GTK 4.x | AGG | `backend_gtk4agg.py` | `FigureCanvasGTK4Agg` |
| GTK4Cairo | GTK 4.x | Cairo | `backend_gtk4cairo.py` | `FigureCanvasGTK4Cairo` |
| WxAgg | wxPython | AGG | `backend_wxagg.py` | `FigureCanvasWxAgg` |
| WxCairo | wxPython | Cairo | `backend_wxcairo.py` | `FigureCanvasWxCairo` |
| MacOSX | Cocoa | AGG | `backend_macosx.py` | `FigureCanvasMac` |

Sources: `[lib/matplotlib/backends/backend_qt.py:1-20]()`, `[lib/matplotlib/backends/_backend_tk.py:1-25]()`, `[lib/matplotlib/backends/backend_gtk3.py:1-35]()`, `[lib/matplotlib/backends/backend_wx.py:1-35]`, `[lib/matplotlib/backends/backend_macosx.py:1-25]()`

## Backend Class Hierarchy

```mermaid
graph TB
    subgraph "Abstract Base Layer"
        FCBase["FigureCanvasBase"]
        FMBase["FigureManagerBase"]
        TimerBase["TimerBase"]
        NavToolbar2["NavigationToolbar2"]
    end
    
    subgraph "Qt Backend"
        FCQt["FigureCanvasQT"]
        TimerQt["TimerQT"]
        FMQt["FigureManagerQT"]
        NavQt["NavigationToolbar2QT"]
        
        FCAgg["FigureCanvasAgg"]
        FCQtAgg["FigureCanvasQTAgg"]
    end
    
    subgraph "Tk Backend"
        FCTk["FigureCanvasTk"]
        TimerTk["TimerTk"]
        FMTk["FigureManagerTk"]
        NavTk["NavigationToolbar2Tk"]
        
        FCTkAgg["FigureCanvasTkAgg"]
    end
    
    subgraph "GTK Backend"
        FCGtk3["FigureCanvasGTK3"]
        FCGtk4["FigureCanvasGTK4"]
        TimerGtk["TimerGTK"]
        FMGtk["_FigureManagerGTK"]
        
        FCGtk3Agg["FigureCanvasGTK3Agg"]
    end
    
    subgraph "Wx Backend"
        FCWxBase["_FigureCanvasWxBase"]
        TimerWx["TimerWx"]
        FMWx["FigureManagerWx"]
        
        FCWxAgg["FigureCanvasWxAgg"]
    end
    
    subgraph "macOS Backend"
        FCMac["FigureCanvasMac"]
        TimerMac["TimerMac"]
        FMMac["FigureManagerMac"]
    end
    
    FCBase --> FCQt
    FCBase --> FCTk
    FCBase --> FCGtk3
    FCBase --> FCGtk4
    FCBase --> FCWxBase
    FCBase --> FCMac
    
    FMBase --> FMQt
    FMBase --> FMTk
    FMBase --> FMGtk
    FMBase --> FMWx
    FMBase --> FMMac
    
    TimerBase --> TimerQt
    TimerBase --> TimerTk
    TimerBase --> TimerGtk
    TimerBase --> TimerWx
    TimerBase --> TimerMac
    
    NavToolbar2 --> NavQt
    NavToolbar2 --> NavTk
    
    FCQt --> FCQtAgg
    FCAgg --> FCQtAgg
    
    FCTk --> FCTkAgg
    FCAgg --> FCTkAgg
    
    FCGtk3 --> FCGtk3Agg
    FCAgg --> FCGtk3Agg
    
    FCWxBase --> FCWxAgg
    FCAgg --> FCWxAgg
    
    FCAgg --> FCMac
```

**Backend Inheritance Pattern**: Each GUI backend follows the pattern of subclassing both `FigureCanvasBase` (`[lib/matplotlib/backend_bases.py:8]()`) and a native GUI widget class (`[lib/matplotlib/backends/backend_qt.py:216-220]()`, `[lib/matplotlib/backends/_backend_tk.py:190-193]()`, `[lib/matplotlib/backends/backend_gtk3.py:45-60]()`, `[lib/matplotlib/backends/backend_wx.py:393-405]()`, `[lib/matplotlib/backends/backend_macosx.py:24-40]()`). Agg-based variants add `FigureCanvasAgg` as an additional parent, creating a multiple-inheritance diamond pattern where the canvas integrates GUI toolkit event handling with AGG rasterization.

Sources: `[lib/matplotlib/backend_bases.py:8]()`, `[lib/matplotlib/backends/backend_qt.py:216-220]`, `[lib/matplotlib/backends/_backend_tk.py:190-193]()`, `[lib/matplotlib/backends/backend_gtk3.py:45-60]()`, `[lib/matplotlib/backends/backend_wx.py:393-405]`, `[lib/matplotlib/backends/backend_macosx.py:24-40]()`

## Event Handling Architecture

```mermaid
graph LR
    subgraph "Native GUI Events"
        QtEvent["QtEvent"]
        TkEvent["TkEvent"]
        GtkEvent["GtkEvent"]
        WxEvent["WxEvent"]
        CocoaEvent["CocoaEvent"]
    end
    
    subgraph "Backend Translation Layer"
        QtHandler["FigureCanvasQT"]
        TkHandler["FigureCanvasTk"]
        GtkHandler["FigureCanvasGTK3"]
        WxHandler["_FigureCanvasWxBase"]
        CocoaHandler["View"]
    end
    
    subgraph "Matplotlib Events"
        KeyEvent["KeyEvent"]
        MouseEvent["MouseEvent"]
        ScrollEvent["ScrollEvent"]
        ResizeEvent["ResizeEvent"]
        LocationEvent["LocationEvent"]
    end
    
    subgraph "Event Processing"
        Process["_process"]
    end
    
    QtEvent --> QtHandler
    TkEvent --> TkHandler
    GtkEvent --> GtkHandler
    WxEvent --> WxHandler
    CocoaEvent --> CocoaHandler
    
    QtHandler --> KeyEvent
    QtHandler --> MouseEvent
    TkHandler --> KeyEvent
    TkHandler --> MouseEvent
    GtkHandler --> KeyEvent
    GtkHandler --> MouseEvent
    WxHandler --> KeyEvent
    WxHandler --> MouseEvent
    CocoaHandler --> KeyEvent
    CocoaHandler --> MouseEvent
    
    QtHandler --> ScrollEvent
    TkHandler --> ScrollEvent
    GtkHandler --> ScrollEvent
    WxHandler --> ScrollEvent
    CocoaHandler --> ScrollEvent
    
    QtHandler --> ResizeEvent
    TkHandler --> ResizeEvent
    GtkHandler --> ResizeEvent
    WxHandler --> ResizeEvent
    CocoaHandler --> ResizeEvent
    
    QtHandler --> LocationEvent
    TkHandler --> LocationEvent
    GtkHandler --> LocationEvent
    WxHandler --> LocationEvent
    CocoaHandler --> LocationEvent
    
    KeyEvent --> Process
    MouseEvent --> Process
    ScrollEvent --> Process
    ResizeEvent --> Process
    LocationEvent --> Process
```

**Event Flow**: Native GUI events are captured by backend-specific handlers, translated to matplotlib event objects (`KeyEvent`, `MouseEvent`, etc.) from `backend_bases.py` (`[lib/matplotlib/backend_bases.py:15-18]()`), and then processed through the callback system via `event._process()`.

Sources: `[lib/matplotlib/backend_bases.py:15-18]()`, `[lib/matplotlib/backends/backend_qt.py:308-366]()`, `[lib/matplotlib/backends/_backend_tk.py:324-456]()`, `[lib/matplotlib/backends/backend_gtk3.py:125-178]()`, `[lib/matplotlib/backends/backend_wx.py:753-838]()`, `[src/_macosx.m:152-172]()`

## Qt Backend Implementation

### Qt Canvas and Event Handling

```mermaid
graph TB
    subgraph "Qt Integration"
        QWidget["QWidget"]
        FigureCanvasQT["FigureCanvasQT"]
        QWidget --> FigureCanvasQT
    end
    
    subgraph "Event Translation"
        keyPressEvent["keyPressEvent"]
        mousePressEvent["mousePressEvent"]
        resizeEvent["resizeEvent"]
        wheelEvent["wheelEvent"]
        enterEvent["enterEvent"]
    end
    
    subgraph "Key Translation"
        SPECIAL_KEYS["SPECIAL_KEYS"]
        _MODIFIER_KEYS["_MODIFIER_KEYS"]
        _get_key["_get_key"]
    end
    
    subgraph "Mouse Button Mapping"
        buttond["buttond"]
        mouseEventCoords["mouseEventCoords"]
    end
    
    subgraph "Device Pixel Ratio"
        devicePixelRatioF["devicePixelRatioF"]
        _update_pixel_ratio["_update_pixel_ratio"]
        _set_device_pixel_ratio["_set_device_pixel_ratio"]
    end
    
    FigureCanvasQT --> keyPressEvent
    FigureCanvasQT --> mousePressEvent
    FigureCanvasQT --> resizeEvent
    FigureCanvasQT --> wheelEvent
    FigureCanvasQT --> enterEvent
    
    keyPressEvent --> SPECIAL_KEYS
    keyPressEvent --> _MODIFIER_KEYS
    SPECIAL_KEYS --> _get_key
    _MODIFIER_KEYS --> _get_key
    
    mousePressEvent --> buttond
    mousePressEvent --> mouseEventCoords
    
    devicePixelRatioF --> _update_pixel_ratio
    _update_pixel_ratio --> _set_device_pixel_ratio
```

**Qt Event Handling**: Qt events arrive as method calls on the `FigureCanvasQT` widget (`[lib/matplotlib/backends/backend_qt.py:216]()`). Key translation uses `SPECIAL_KEYS` mapping (`[lib/matplotlib/backends/backend_qt.py:22-63]()`) to convert Qt key codes to matplotlib key strings. Mouse events are translated using `buttond` mapping (`[lib/matplotlib/backends/backend_qt.py:221-229]()`) and coordinate conversion accounts for device pixel ratio (`[lib/matplotlib/backends/backend_qt.py:286-306]()`).

**Qt Binding Selection**: The `qt_compat.py` module handles Qt binding selection (`[lib/matplotlib/backends/qt_compat.py:28-63]()`). The `_create_qApp()` function ensures a single QApplication instance (`[lib/matplotlib/backends/backend_qt.py:114-168]()`).

Sources: `[lib/matplotlib/backends/backend_qt.py:22-63]`, `[lib/matplotlib/backends/backend_qt.py:114-366]`, `[lib/matplotlib/backends/qt_compat.py:28-63]()`

### Qt Timer Implementation

The `TimerQT` class wraps `QtCore.QTimer`:
- **Construction**: Creates a QTimer and connects `timeout()` signal to `_on_timer()` (`[lib/matplotlib/backends/backend_qt.py:187-195]`)
- **Single-shot mode**: Uses `setSingleShot()` (`[lib/matplotlib/backends/backend_qt.py:203-204]()`)
- **Interval control**: Uses `setInterval()` (`[lib/matplotlib/backends/backend_qt.py:206-207]()`)
- **Start/Stop**: Uses `start()` and `stop()` methods (`[lib/matplotlib/backends/backend_qt.py:209-213]()`)

Sources: `[lib/matplotlib/backends/backend_qt.py:187-213]()`

## Tk Backend Implementation

### Tk Canvas and Bindings

```mermaid
graph TB
    subgraph "Tk Widget Structure"
        tkcanvas["Canvas"]
        tkphoto["PhotoImage"]
        tkcanvas_image["ImageRegion"]
    end
    
    subgraph "Event Bindings"
        bind_key["bind"]
        bind_button["bind"]
        bind_motion["bind"]
        bind_wheel["bind"]
        bind_resize["bind"]
    end
    
    subgraph "Coordinate Conversion"
        canvasx["canvasx"]
        canvasy["canvasy"]
        flipy["flipy"]
    end
    
    subgraph "Key Translation"
        keyvald["keyvald"]
        _get_key["_get_key"]
        _mpl_modifiers["_mpl_modifiers"]
    end
    
    subgraph "Blitting"
        blit["blit"]
        _blit_tcl_name["_blit_tcl_name"]
        _tkagg_blit["_tkagg.blit"]
    end
    
    tkcanvas --> bind_key
    tkcanvas --> bind_button
    tkcanvas --> bind_motion
    tkcanvas --> bind_wheel
    tkcanvas --> bind_resize
    
    bind_motion --> canvasx
    bind_motion --> canvasy
    canvasy --> flipy
    
    bind_key --> keyvald
    bind_key --> _get_key
    bind_key --> _mpl_modifiers
    
    tkphoto --> blit
    blit --> _blit_tcl_name
    _blit_tcl_name --> _tkagg_blit
```

**Tk Event System**: Tk uses string-based event binding with `_tkcanvas.bind()` (`[lib/matplotlib/backends/_backend_tk.py:206-243]()`).
**Key Translation**: Key events use `cbook._unikey_or_keysym_to_mplkey()` (`[lib/matplotlib/backends/_backend_tk.py:437-445]()`). Modifiers are extracted from `event.state` bit masks (`[lib/matplotlib/backends/_backend_tk.py:412-435]()`).
**Blitting**: The `blit()` function in `_backend_tk.py` (`[lib/matplotlib/backends/_backend_tk.py:98-149]()`) calls the C extension `_tkagg.blit()` via a Tcl command to ensure thread safety.

Sources: `[lib/matplotlib/backends/_backend_tk.py:84-149]`, `[lib/matplotlib/backends/_backend_tk.py:190-489]()`

### Tk Timer Implementation

`TimerTk` uses Tk's `after()` method (`[lib/matplotlib/backends/_backend_tk.py:152-188]()`).

Sources: `[lib/matplotlib/backends/_backend_tk.py:152-188]()`

## GTK Backend Implementation

### GTK Signal-Based Events

```mermaid
graph TB
    subgraph "GTK Widget"
        DrawingArea["DrawingArea"]
        FigureCanvasGTK3["FigureCanvasGTK3"]
        DrawingArea --> FigureCanvasGTK3
    end
    
    subgraph "Signal Connections"
        connect_scroll["connect"]
        connect_button["connect"]
        connect_key["connect"]
        connect_motion["connect"]
        connect_draw["connect"]
        connect_resize["connect"]
    end
    
    subgraph "Event Mask"
        event_mask["event_mask"]
        set_events["set_events"]
    end
    
    subgraph "Key/Button Translation"
        _get_key["_get_key"]
        _mpl_buttons["_mpl_buttons"]
        _mpl_modifiers["_mpl_modifiers"]
    end
    
    subgraph "Coordinate Conversion"
        _mpl_coords["_mpl_coords"]
        device_pixel_ratio["device_pixel_ratio"]
    end
    
    FigureCanvasGTK3 --> connect_scroll
    FigureCanvasGTK3 --> connect_button
    FigureCanvasGTK3 --> connect_key
    FigureCanvasGTK3 --> connect_motion
    FigureCanvasGTK3 --> connect_draw
    FigureCanvasGTK3 --> connect_resize
    
    FigureCanvasGTK3 --> event_mask
    event_mask --> set_events
    
    connect_key --> _get_key
    connect_button --> _mpl_buttons
    connect_key --> _mpl_modifiers
    
    connect_motion --> _mpl_coords
    _mpl_coords --> device_pixel_ratio
```

**GTK Signal System**: GTK uses a signal/slot mechanism where the canvas connects handler methods to named signals (`[lib/matplotlib/backends/backend_gtk3.py:66-79]()`). The `event_mask` class attribute specifies event types (`[lib/matplotlib/backends/backend_gtk3.py:50-58]()`).
**Key/Button Translation**: Uses `Gdk.keyval_to_unicode()` (`[lib/matplotlib/backends/backend_gtk3.py:211-218]()`) and modifier masks (`[lib/matplotlib/backends/backend_gtk3.py:188-209]()`).

Sources: `[lib/matplotlib/backends/backend_gtk3.py:45-303]`, `[lib/matplotlib/backends/_backend_gtk.py:138-159]()`

## Wx Backend Implementation

### Wx Event Binding System

```mermaid
graph TB
    subgraph "Wx Widget Structure"
        wxPanel["Panel"]
        _FigureCanvasWxBase["_FigureCanvasWxBase"]
        wxPanel --> _FigureCanvasWxBase
    end
    
    subgraph "Event Bindings"
        Bind_PAINT["Bind"]
        Bind_SIZE["Bind"]
        Bind_KEY["Bind"]
        Bind_MOUSE["Bind"]
        Bind_WHEEL["Bind"]
        Bind_MOTION["Bind"]
    end
    
    subgraph "Key Translation"
        keyvald["keyvald"]
        _get_key["_get_key"]
        _mpl_modifiers["_mpl_modifiers"]
    end
    
    subgraph "Mouse Translation"
        button_map["button_map"]
        _mpl_coords["_mpl_coords"]
        _mpl_buttons["_mpl_buttons"]
    end
    
    subgraph "Drawing Context"
        wxPaintDC["PaintDC"]
        wxClientDC["ClientDC"]
        DrawBitmap["DrawBitmap"]
    end
    
    _FigureCanvasWxBase --> Bind_PAINT
    _FigureCanvasWxBase --> Bind_SIZE
    _FigureCanvasWxBase --> Bind_KEY
    _FigureCanvasWxBase --> Bind_MOUSE
    _FigureCanvasWxBase --> Bind_WHEEL
    _FigureCanvasWxBase --> Bind_MOTION
    
    Bind_KEY --> keyvald
    Bind_KEY --> _get_key
    Bind_KEY --> _mpl_modifiers
    
    Bind_MOUSE --> button_map
    Bind_MOUSE --> _mpl_coords
    Bind_MOTION --> _mpl_buttons
    
    Bind_PAINT --> wxPaintDC
    wxPaintDC --> DrawBitmap
    wxClientDC --> DrawBitmap
```

**Wx Event System**: wxPython uses `self.Bind()` to connect event types to handler methods (`[lib/matplotlib/backends/backend_wx.py:488-513]()`).
**Key Translation**: Maps `wx.WXK_*` constants (`[lib/matplotlib/backends/backend_wx.py:407-465]()`) via `_get_key()` (`[lib/matplotlib/backends/backend_wx.py:719-734]()`).

Sources: `[lib/matplotlib/backends/backend_wx.py:54-71]`, `[lib/matplotlib/backends/backend_wx.py:393-870]()`

## macOS Backend Implementation

### Objective-C Integration

```mermaid
graph TB
    subgraph "Python Layer"
        FigureCanvasMac["FigureCanvasMac"]
        FigureManagerMac["FigureManagerMac"]
        TimerMac["TimerMac"]
    end
    
    subgraph "C Extension Layer"
        FigureCanvas_C["_macosx.FigureCanvas"]
        FigureManager_C["_macosx.FigureManager"]
        Timer_C["_macosx.Timer"]
    end
    
    subgraph "Objective-C Layer"
        View["View"]
        Window["Window"]
        MatplotlibAppDelegate["MatplotlibAppDelegate"]
    end
    
    subgraph "Event Methods"
        mouseDown["mouseDown"]
        keyDown["keyDown"]
        scrollWheel["scrollWheel"]
        drawRect["drawRect"]
        windowDidResize["windowDidResize"]
    end
    
    subgraph "Event Processing"
        process_event["process_event"]
        gil_call_method["gil_call_method"]
        mpl_buttons["mpl_buttons"]
        mpl_modifiers["mpl_modifiers"]
    end
    
    FigureCanvasMac --> FigureCanvas_C
    FigureManagerMac --> FigureManager_C
    TimerMac --> Timer_C
    
    FigureCanvas_C --> View
    FigureManager_C --> Window
    
    View --> mouseDown
    View --> keyDown
    View --> scrollWheel
    View --> drawRect
    View --> windowDidResize
    
    mouseDown --> process_event
    keyDown --> process_event
    process_event --> mpl_buttons
    process_event --> mpl_modifiers
    
    gil_call_method --> FigureCanvasMac
```

**Objective-C/Python Bridge**: Implemented in Objective-C (`src/_macosx.m`) and exposed via C extension types (`[src/_macosx.m:330-573]()`). The `View` class inherits from `NSView` (`[src/_macosx.m:171]()`).
**Event Processing**: Native Cocoa events are translated by calling Python from C using the GIL (`[src/_macosx.m:176-214]()`).

Sources: `[lib/matplotlib/backends/backend_macosx.py:24-197]`, `[src/_macosx.m:1-1301]()`

## Canvas Drawing and Blitting

### Drawing Lifecycle

```mermaid
graph TD
    subgraph "User Framework Trigger"
        draw_idle["draw_idle"]
        draw_direct["draw"]
        paint_event["PaintEvent"]
    end
    
    subgraph "Backend Scheduling"
        qt_pending["QtPending"]
        tk_after_idle["TkAfterIdle"]
        gtk_idle_add["GtkIdleAdd"]
        wx_refresh["WxRefresh"]
        macos_single_shot["MacSingleShot"]
    end
    
    subgraph "Renderer Drawing"
        get_renderer["get_renderer"]
        figure_draw["figure.draw"]
    end
    
    subgraph "Backend Blitting"
        qt_blit["QtBlit"]
        tk_blit["TkBlit"]
        gtk_blit["GtkBlit"]
        wx_blit["WxBlit"]
        macos_update["MacUpdate"]
    end
    
    draw_idle --> qt_pending
    draw_idle --> tk_after_idle
    draw_idle --> gtk_idle_add
    draw_idle --> wx_refresh
    draw_idle --> macos_single_shot
    
    qt_pending --> draw_direct
    tk_after_idle --> draw_direct
    gtk_idle_add --> draw_direct
    wx_refresh --> draw_direct
    macos_single_shot --> draw_direct
    paint_event --> draw_direct
    
    draw_direct --> get_renderer
    get_renderer --> figure_draw
    
    figure_draw --> qt_blit
    figure_draw --> tk_blit
    figure_draw --> gtk_blit
    figure_draw --> wx_blit
    figure_draw --> macos_update
```

**Draw Idle Pattern**: All backends implement `draw_idle()` to schedule deferred draws. Agg-based variants inherit from `FigureCanvasAgg` to obtain `RendererAgg`.

Sources: `[lib/matplotlib/backends/backend_qt.py:331-365]`, `[lib/matplotlib/backends/_backend_tk.py:295-306]`, `[lib/matplotlib/backends/backend_gtk3.py:281-296]`, `[lib/matplotlib/backends/backend_wx.py:542-553]`, `[lib/matplotlib/backends/backend_macosx.py:59-93]()`

## Device Pixel Ratio Handling

Modern displays use HiDPI scaling. Backends handle pixel ratios through methods like `devicePixelRatioF()` in Qt (`[lib/matplotlib/backends/backend_qt.py:248-255]()`), `get_scale_factor()` in GTK (`[lib/matplotlib/backends/backend_gtk3.py:220-228]()`), and equivalent platform scaling queries.

Sources: `[lib/matplotlib/backends/backend_qt.py:247-280]`, `[lib/matplotlib/backends/_backend_tk.py:263-277]`, `[lib/matplotlib/backends/backend_gtk3.py:220-228]`, `[lib/matplotlib/backends/backend_wx.py:536-540]()`

## Backend Selection and Loading

```mermaid
graph TD
    A["Import pyplot"] --> B{"Already imported?"}
    B -->|Yes| C["Use current backend"]
    B -->|No| D{"matplotlib.use?"}
    D -->|Yes| E["Use specified backend"]
    D -->|No| F{"MPLBACKEND env?"}
    F -->|Yes| G["Use env backend"]
    F -->|No| H{"rcParams['backend']?"}
    H -->|Yes| I["Use rcParams backend"]
    H -->|No| J["Platform default"]
    
    C --> K["Import module"]
    E --> K
    G --> K
    I --> K
    J --> K
    
    K --> L{"Available?"}
    L -->|No| M["Fallback"]
    L -->|Yes| N["Create FigureCanvas"]
    M --> N
```

**Backend Resolution**: Priority order: already-imported backend > `matplotlib.use()` > `MPLBACKEND` env var > `rcParams['backend']` > platform default.

Sources: `[lib/matplotlib/backend_bases.py:101-131]()`

## Manager and Toolbar Classes

Each backend provides `FigureManager` and `NavigationToolbar2` subclasses to handle window hosting, widget containment, and interactive navigation tools (`[lib/matplotlib/backends/backend_qt.py:375-629]()`, `[lib/matplotlib/backends/_backend_tk.py:491-798]()`).

Sources: `[lib/matplotlib/backends/backend_qt.py:375-629]`, `[lib/matplotlib/backends/_backend_tk.py:491-798]()`

---

# Page: AGG Rendering Engine

# AGG Rendering Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extern/agg24-svn/include/agg_color_gray.h](extern/agg24-svn/include/agg_color_gray.h)
- [extern/agg24-svn/include/agg_color_rgba.h](extern/agg24-svn/include/agg_color_rgba.h)
- [extern/agg24-svn/include/agg_pixfmt_gray.h](extern/agg24-svn/include/agg_pixfmt_gray.h)
- [extern/agg24-svn/include/agg_pixfmt_rgb.h](extern/agg24-svn/include/agg_pixfmt_rgb.h)
- [extern/agg24-svn/include/agg_pixfmt_rgba.h](extern/agg24-svn/include/agg_pixfmt_rgba.h)
- [extern/meson.build](extern/meson.build)
- [lib/matplotlib/path.py](lib/matplotlib/path.py)
- [lib/matplotlib/projections/geo.py](lib/matplotlib/projections/geo.py)
- [lib/matplotlib/projections/polar.py](lib/matplotlib/projections/polar.py)
- [lib/matplotlib/tests/baseline_images/test_path/path_clipping.svg](lib/matplotlib/tests/baseline_images/test_path/path_clipping.svg)
- [lib/matplotlib/tests/test_agg.py](lib/matplotlib/tests/test_agg.py)
- [lib/matplotlib/tests/test_path.py](lib/matplotlib/tests/test_path.py)
- [lib/matplotlib/tests/test_polar.py](lib/matplotlib/tests/test_polar.py)
- [lib/matplotlib/tests/test_simplification.py](lib/matplotlib/tests/test_simplification.py)
- [lib/matplotlib/tests/test_subplots.py](lib/matplotlib/tests/test_subplots.py)
- [lib/matplotlib/tests/test_transforms.py](lib/matplotlib/tests/test_transforms.py)
- [lib/matplotlib/transforms.py](lib/matplotlib/transforms.py)
- [src/_backend_agg.cpp](src/_backend_agg.cpp)
- [src/_backend_agg.h](src/_backend_agg.h)
- [src/_backend_agg_wrapper.cpp](src/_backend_agg_wrapper.cpp)
- [src/_image_resample.h](src/_image_resample.h)
- [src/_image_wrapper.cpp](src/_image_wrapper.cpp)
- [src/_path.h](src/_path.h)
- [src/_path_wrapper.cpp](src/_path_wrapper.cpp)
- [src/_tkagg.cpp](src/_tkagg.cpp)
- [src/_tkmini.h](src/_tkmini.h)
- [src/agg_workaround.h](src/agg_workaround.h)
- [src/array.h](src/array.h)
- [src/mplutils.h](src/mplutils.h)
- [src/path_converters.h](src/path_converters.h)
- [src/py_converters.cpp](src/py_converters.cpp)
- [src/py_converters.h](src/py_converters.h)
- [subprojects/freetype2.wrap](subprojects/freetype2.wrap)
- [subprojects/harfbuzz.wrap](subprojects/harfbuzz.wrap)
- [subprojects/libraqm.wrap](subprojects/libraqm.wrap)
- [subprojects/packagefiles/0001-Don-t-force-any-diagnostics-to-be-errors.patch](subprojects/packagefiles/0001-Don-t-force-any-diagnostics-to-be-errors.patch)
- [subprojects/packagefiles/freetype-2.14.1-static-harfbuzz.patch](subprojects/packagefiles/freetype-2.14.1-static-harfbuzz.patch)
- [subprojects/packagefiles/freetype-2.14.1-wasm-visibility.patch](subprojects/packagefiles/freetype-2.14.1-wasm-visibility.patch)
- [subprojects/sheenbidi.wrap](subprojects/sheenbidi.wrap)

</details>



## Purpose and Scope

The AGG (Anti-Grain Geometry) rendering engine provides matplotlib's core rasterization capabilities through the `RendererAgg` class defined in [src/_backend_agg.cpp]() and [src/_backend_agg.h](). This C++ implementation converts vector graphics into pixel arrays with high-quality anti-aliasing, handling paths, text, images, and geometric primitives. For information about the backend architecture that manages different rendering targets, see [Backend Architecture](#3.1). For details about path representation and geometric primitives, see [Path System](#2.5).

The AGG engine operates as matplotlib's primary software-based renderer, offering precise control over:
- **Anti-aliasing**: Sub-pixel coverage calculation via scanline rasterization
- **Alpha blending**: Compositing operations with pre-multiplied alpha
- **Pixel-perfect snapping**: Coordinate rounding based on `e_snap_mode` enum
- **Platform independence**: Pure software rendering without GPU dependencies

Sources: [src/_backend_agg.cpp:8-54](), [src/_backend_agg.h:108-289]()

## Architecture Overview

The AGG rendering system is built around a multi-layered architecture that transforms high-level matplotlib drawing commands into low-level pixel operations. The core components work together to provide a complete rasterization pipeline.

### AGG System Architecture Diagram

```mermaid
graph TD
    subgraph "High-Level Interface"
        A["RendererAgg"]
        B["GCAgg"]
        C["BufferRegion"]
    end
    
    subgraph "AGG Core Components"
        D["pixfmt"]
        E["renderer_base"]
        F["renderer_aa"]
        G["renderer_bin"]
        H["rasterizer"]
    end
    
    subgraph "Path Processing"
        I["PathIterator"]
        J["PathNanRemover"]
        K["PathClipper"]
        L["PathSnapper"]
        M["PathSimplifier"]
    end
    
    subgraph "Output Buffers"
        N["renderingBuffer"]
        O["alphaBuffer"]
        P["hatchBuffer"]
    end
    
    A --> B
    A --> D
    D --> E
    E --> F
    E --> G
    E --> H
    
    I --> J
    J --> K
    K --> L
    L --> M
    
    H --> N
    H --> O
    H --> P
    
    A --> C
```

Sources: [src/_backend_agg.h:108-289](), [src/_backend_agg.cpp:8-54]()

## Core Renderer Components

### RendererAgg Class

The `RendererAgg` class serves as the main interface to the AGG rendering system, instantiated via the pybind11 wrapper at [src/_backend_agg_wrapper.cpp:139-176](). The constructor validates dimensions and allocates buffers:

### RendererAgg Member Layout Diagram

```mermaid
graph TD
    subgraph "RendererAgg Constructor"
        A["RendererAgg(width, height, dpi)"]
        B["Dimension Validation<br/>(max 2^23 per axis)"]
        C["pixBuffer allocation<br/>(width*height*4 bytes)"]
        D["renderingBuffer.attach()"]
        E["pixFmt.attach()"]
        F["rendererBase.attach()"]
        G["hatchBuffer allocation<br/>(dpi*dpi*4 bytes)"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    A --> G
    
    subgraph "Rendering Pipeline Types"
        H["pixfmt (fixed_blender_rgba32_plain)"]
        I["renderer_base<pixfmt>"]
        J["renderer_aa (renderer_scanline_aa_solid)"]
        K["renderer_bin (renderer_scanline_bin_solid)"]
        L["rasterizer (rasterizer_scanline_aa)"]
    end
    
    E --> H
    F --> I
    I --> J
    I --> K
    I --> L
```

Sources: [src/_backend_agg.cpp:8-54](), [src/_backend_agg.h:108-289]()

The `RendererAgg` class maintains specialized buffers allocated in the constructor:

| Member Variable | Purpose | Type | Allocation |
|-----------------|---------|------|------------|
| `pixBuffer` | Main RGBA pixel buffer | `agg::int8u*` | `new agg::int8u[NUMBYTES]` |
| `renderingBuffer` | AGG buffer attachment | `agg::rendering_buffer` | Stack (attached to pixBuffer) |
| `pixFmt` | Pixel format with custom blender | `pixfmt` typedef | Stack (attached to renderingBuffer) |
| `rendererBase` | Base rendering operations | `renderer_base` typedef | Stack (attached to pixFmt) |
| `rendererAA` | Anti-aliased scanline renderer | `renderer_aa` typedef | Stack (attached to rendererBase) |
| `rendererBin` | Binary scanline renderer | `renderer_bin` typedef | Stack (attached to rendererBase) |
| `theRasterizer` | Scanline rasterizer | `rasterizer` typedef | Stack (32768 cell capacity) |
| `alphaBuffer` | Alpha mask for clipping | `agg::int8u*` | Lazy: created by `create_alpha_buffers()` |
| `hatchBuffer` | Pattern buffer for hatching | `agg::int8u*` | `new agg::int8u[hatch_size*hatch_size*4]` |
| `lastclippath` | Clippath ID caching | `void*` | Initialized to nullptr |

Sources: [src/_backend_agg.cpp:8-54](), [src/_backend_agg.h:108-289]()

### Graphics Context Integration

The `GCAgg` class (defined in [src/_backend_agg_basic_types.h:77-124]()) encapsulates all drawing state passed to rendering operations. It is converted from Python via the pybind11 type caster at [src/py_converters.h:49-152]().

### GCAgg to Rendering Operation Flow Diagram

```mermaid
graph LR
    subgraph "GCAgg Members"
        A["agg::rgba color"]
        B["double alpha"]
        C["double linewidth"]
        D["bool isaa"]
        E["Dashes dashes"]
        F["agg::rect_d cliprect"]
        G["ClipPath clippath"]
        H["e_snap_mode snap_mode"]
        I["bool has_hatchpath()"]
        J["SketchParams sketch"]
    end
    
    subgraph "RendererAgg Methods"
        K["draw_path(GCAgg&, PathIterator, trans, rgba)"]
        L["draw_markers(GCAgg&, ...)"]
        M["draw_text_image(GCAgg&, ...)"]
        N["draw_image(GCAgg&, ...)"]
    end
    
    A --> K
    B --> K
    C --> K
    D --> K
    E --> K
    F --> K
    G --> K
    H --> K
    I --> K
    J --> K
    
    K --> L
    K --> M
    K --> N
```

Sources: [src/_backend_agg_basic_types.h:77-124](), [src/_backend_agg_wrapper.cpp:45-136](), [src/py_converters.h:49-152]()

**GCAgg Member Details**

| Member | Type | Usage in Rendering |
|--------|------|-------------------|
| `color` | `agg::rgba` | Edge color for strokes |
| `alpha` | `double` | Global transparency (0-1) |
| `linewidth` | `double` | Stroke width in points, converted via `points_to_pixels()` |
| `isaa` | `bool` | Selects `rendererAA` vs `rendererBin` |
| `dashes` | `Dashes` | Dash pattern via `Dashes::dash_to_stroke()` |
| `cliprect` | `agg::rect_d` | Rectangular clipping via `set_clipbox()` |
| `clippath` | `ClipPath` | Complex clipping via `render_clippath()` |
| `snap_mode` | `e_snap_mode` | `SNAP_AUTO`/`SNAP_TRUE`/`SNAP_FALSE` for `PathSnapper` |
| `hatchpath` | `mpl::PathIterator` | Pattern fill accessed via `has_hatchpath()` |
| `sketch` | `SketchParams` | Randomization parameters for sketch effect |

Sources: [src/_backend_agg_basic_types.h:77-124](), [src/_backend_agg_wrapper.cpp:45-56](), [src/py_converters.h:49-152]()

## Rasterization Pipeline

The AGG rasterization pipeline transforms vector paths into pixel data through a series of well-defined stages. Each stage can be optimized independently while maintaining the overall rendering quality.

### Rasterization Flow Diagram

```mermaid
graph TD
    A["Path Data"] --> B["PathNanRemover"]
    B --> C["PathClipper"]
    C --> D["PathSnapper"]
    D --> E["PathSimplifier"]
    E --> F["Curve Conversion"]
    F --> G["Scanline Rasterizer"]
    G --> H["Anti-aliasing"]
    H --> I["Alpha Blending"]
    I --> J["Pixel Buffer"]
    
    K["Clipping Mask"] --> I
    L["Hatch Patterns"] --> I
```

Sources: [src/_backend_agg.h](), [src/path_converters.h]()

### Path Processing Pipeline

The path processing pipeline applies sequential vertex converters, each operating as an iterator without copying full data:

### Path Converter Chain Diagram

```mermaid
graph LR
    A["mpl::PathIterator"] --> B["agg::conv_transform<br/>(apply trans)"]
    B --> C["PathNanRemover<br/>(has_codes check)"]
    C --> D["PathClipper<br/>(width, height)"]
    D --> E["PathSnapper<br/>(snap_mode, linewidth)"]
    E --> F["PathSimplifier<br/>(should_simplify, threshold)"]
    F --> G["agg::conv_curve<br/>(Bezier flattening)"]
    G --> H["Sketch<br/>(scale, length, randomness)"]
    H --> I["theRasterizer.add_path()"]
```

Sources: [src/path_converters.h](), [src/_backend_agg.h]()

Each converter is a template type defined in [src/path_converters.h]() and instantiated in the `draw_path` method:

| Converter Type | Template Definition | Implementation Key |
|----------------|---------------------|-------------------|
| `agg::conv_transform<mpl::PathIterator>` | AGG built-in | Applies `agg::trans_affine` matrix |
| `PathNanRemover<transformed_path_t>` | [src/path_converters.h:161-193]() | Uses `EmbeddedQueue<4>` for handling NaN segments |
| `PathClipper<nan_removed_t>` | [src/path_converters.h:453-487]() | Liang-Barsky algorithm, only if `clip==true` |
| `PathSnapper<clipped_t>` | [src/path_converters.h:550-584]() | Rounds via `mpl_round()` based on `e_snap_mode` |
| `PathSimplifier<snapped_t>` | [src/path_converters.h:681-740]() | Douglas-Peucker-style algorithm if `should_simplify()` |
| `agg::conv_curve<simplify_t>` | AGG built-in | Flattens CURVE3/CURVE4 to LINETO segments |
| `Sketch<curve_t>` | [src/path_converters.h:898-1039]() | Adds `SketchParams` randomness to vertices |

Sources: [src/path_converters.h:161-193](), [src/path_converters.h:453-487](), [src/path_converters.h:550-584](), [src/path_converters.h:681-740]()

### Scanline Rasterization

The `theRasterizer` member (type `agg::rasterizer_scanline_aa<agg::rasterizer_sl_clip_dbl>`) converts processed paths into coverage masks. The rendering is invoked via `agg::render_scanlines()` template function with different scanline types.

### Rasterization Dispatch Diagram

```mermaid
graph TD
    A["path added via<br/>theRasterizer.add_path(sketch)"] --> B{"gc.isaa?"}
    B -->|"true"| C{"has_clippath?"}
    B -->|"false"| D{"has_clippath?"}
    
    C -->|"yes"| E["agg::render_scanlines(<br/>theRasterizer,<br/>scanlineAlphaMask,<br/>amask_aa_renderer_type)"]
    C -->|"no"| F["agg::render_scanlines(<br/>theRasterizer,<br/>slineP8,<br/>rendererAA)"]
    
    D -->|"yes"| G["agg::render_scanlines(<br/>theRasterizer,<br/>scanlineAlphaMask,<br/>amask_bin_renderer_type)"]
    D -->|"no"| H["agg::render_scanlines(<br/>theRasterizer,<br/>slineP8,<br/>rendererBin)"]
```

Sources: [src/_backend_agg.h:117-126](), [src/_backend_agg.h]()

The scanline types used in rendering:

| Scanline Type | Definition | Usage |
|---------------|------------|-------|
| `slineP8` | `agg::scanline32_p8` | 8-bit packed anti-aliased coverage |
| `slineBin` | `agg::scanline32_bin` | Binary (non-AA) scanlines |
| `scanlineAlphaMask` | `agg::scanline32_u8_am<alpha_mask_type>` | AA scanlines with alpha mask adapter |

Sources: [src/_backend_agg.h:117-126]()

## Font and Text Rendering Integration

The AGG engine integrates with the FreeType font system through the `draw_text_image` method, which composites pre-rasterized text onto the AGG canvas.

### Text-to-AGG Integration Flow Diagram

```mermaid
graph TD
    A["FT2Font.set_text()"] --> B["Glyph Loading & Positioning"]
    B --> C["FT2Font.draw_glyphs_to_bitmap()"]
    C --> D["py::array_t<uint8_t> image"]
    D --> E["RendererAgg.draw_text_image()"]
    E --> F["Template Dispatch"]
    F --> G["AGG Alpha Blending"]
    G --> H["pixBuffer Update"]
    
    I["GCAgg context"] --> E
    J["x,y position"] --> E
    K["angle rotation"] --> E
```

Sources: [src/_backend_agg.h](), [src/_backend_agg_wrapper.cpp]()

The integration leverages AGG's template-based image drawing system:

| Component Type | Role | Definition |
|----------------|------|------------|
| `py::array_t<uint8_t>` | FreeType glyph bitmap | Passed from `FT2Font.draw_glyphs_to_bitmap()` |
| `agg::pixfmt_gray8` | Grayscale pixel format | Wraps image buffer via `agg::rendering_buffer` |
| `agg::image_accessor_clip<agg::pixfmt_gray8>` | Bounds checking accessor | Bounds checking accessor |
| `agg::span_interpolator_linear<>` | Affine transform interpolator | Affine transform interpolator |
| `font_to_rgba` | Gray to RGBA converter | Custom converter |

Sources: [src/_backend_agg.h]()

## Buffer Management and Memory Layout

The AGG renderer manages multiple specialized buffers to support advanced rendering features like clipping, alpha blending, and pattern fills.

### Buffer Architecture Diagram

```mermaid
graph TD
    subgraph "Primary Buffers"
        A["pixBuffer<br/>RGBA Main Buffer"]
        B["renderingBuffer<br/>AGG Wrapper"]
    end
    
    subgraph "Alpha Masking"
        C["alphaBuffer<br/>Grayscale Mask"]
        D["alphaMaskRenderingBuffer<br/>AGG Wrapper"]
        E["rendererAlphaMask<br/>Mask Renderer"]
    end
    
    subgraph "Pattern Rendering"
        F["hatchBuffer<br/>Pattern Cache"]
        G["hatchRenderingBuffer<br/>AGG Wrapper"]
    end
    
    subgraph "Memory Management"
        H["BufferRegion<br/>Partial Updates"]
        I["copy_from_bbox"]
        J["restore_region"]
    end
    
    A --> B
    C --> D
    D --> E
    F --> G
    
    B --> H
    H --> I
    H --> J
```

Sources: [src/_backend_agg.h:54-105](), [src/_backend_agg.cpp:8-73]()

### Buffer Initialization and Management

The `RendererAgg` constructor at [src/_backend_agg.cpp:8-54]() performs validation and allocation:

| Method | Purpose | Implementation |
|--------|---------|----------------|
| Constructor | Allocate region buffer | `data = new agg::int8u[stride * height]` at [src/_backend_agg.h:62]() |
| `get_data()` | Return buffer pointer | Returns `agg::int8u*` at [src/_backend_agg.h:74]() |
| `get_rect()` | Get region bounds | Returns `agg::rect_i&` at [src/_backend_agg.h:79]() |
| Destructor | Free buffer | `delete[] data` at [src/_backend_agg.h:67]() |

Sources: [src/_backend_agg.cpp:8-54](), [src/_backend_agg.h:54-105]()

## Advanced Rendering Features

### Alpha Masking and Clipping

The AGG engine provides sophisticated clipping capabilities through alpha masking. Complex clip paths are rendered to a separate alpha buffer and then used to mask subsequent drawing operations.

### Clipping Pipeline Diagram

```mermaid
graph LR
    A["Clip Path"] --> B["render_clippath"]
    B --> C["Alpha Buffer"]
    C --> D["pixfmt_amask_adaptor"]
    D --> E["Masked Rendering"]
    E --> F["Final Output"]
    
    G["Main Content"] --> E
```

Sources: [src/_backend_agg.cpp:121-159]()

### Pattern and Hatch Rendering

Hatch rendering uses a separate `hatchBuffer` to pre-render tileable patterns, implemented in the `_draw_path()` method. The pattern is rendered to `hatchBuffer` (size `hatch_size × hatch_size` where `hatch_size = int(dpi)`) then applied via `agg::render_scanlines_aa()`.

Sources: [src/_backend_agg.cpp:51-53](), [src/_backend_agg.h]()

## Performance Optimizations

### Path Simplification

The `PathSimplifier` at [src/path_converters.h:681-895]() implements a custom Douglas-Peucker-style algorithm with specific optimizations for path rendering speed.

Sources: [src/path_converters.h:681-895]()

### Memory Access Patterns and Template Optimization

The rendering pipeline minimizes allocations through zero-copy path processing, template-based dispatch (`draw_path`, `draw_text_image`), and scanline caching for markers in `draw_markers()`.

Sources: [src/_backend_agg.h:141-197](), [src/_backend_agg.h:489-661]()

## Error Handling and Robustness

The AGG system includes comprehensive error handling for coordinate overflows beyond 24-bit signed integer limits, NaN/infinite coordinates, image dimension limitations, and RAII-based memory safety.

Sources: [src/_backend_agg.cpp:32-40](), [src/path_converters.h:161-193]()

---

# Page: Vector Output Backends

# Vector Output Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/sphinxext/math_symbol_table.py](doc/sphinxext/math_symbol_table.py)
- [lib/matplotlib/_mathtext.py](lib/matplotlib/_mathtext.py)
- [lib/matplotlib/_mathtext_data.py](lib/matplotlib/_mathtext_data.py)
- [lib/matplotlib/backends/_backend_pdf_ps.py](lib/matplotlib/backends/_backend_pdf_ps.py)
- [lib/matplotlib/backends/backend_agg.py](lib/matplotlib/backends/backend_agg.py)
- [lib/matplotlib/backends/backend_cairo.py](lib/matplotlib/backends/backend_cairo.py)
- [lib/matplotlib/backends/backend_mixed.py](lib/matplotlib/backends/backend_mixed.py)
- [lib/matplotlib/backends/backend_pdf.py](lib/matplotlib/backends/backend_pdf.py)
- [lib/matplotlib/backends/backend_ps.py](lib/matplotlib/backends/backend_ps.py)
- [lib/matplotlib/backends/backend_svg.py](lib/matplotlib/backends/backend_svg.py)
- [lib/matplotlib/mathtext.py](lib/matplotlib/mathtext.py)
- [lib/matplotlib/tests/test_backend_pdf.py](lib/matplotlib/tests/test_backend_pdf.py)
- [lib/matplotlib/tests/test_backend_ps.py](lib/matplotlib/tests/test_backend_ps.py)
- [lib/matplotlib/tests/test_backend_svg.py](lib/matplotlib/tests/test_backend_svg.py)
- [lib/matplotlib/tests/test_mathtext.py](lib/matplotlib/tests/test_mathtext.py)

</details>



## Purpose and Scope

This document describes Matplotlib's vector output backends: PostScript (`.ps` and `.eps`), PDF, SVG, Cairo, and mixed-mode renderers. These backends convert internal `Artist` representations into scalable vector graphics formats, emitting drawing commands (paths, text fills) that maintain resolution independence. 

For the general backend abstraction layer, see [Backend Architecture](#3.1). For raster rendering via Anti-Grain Geometry, see [AGG Rendering Engine](#3.3). For text and font management, see [Text and Font Rendering](#3.5).

Sources: [lib/matplotlib/backends/backend_ps.py:1-38](), [lib/matplotlib/backends/backend_pdf.py:1-44](), [lib/matplotlib/backends/backend_svg.py:1-28](), [lib/matplotlib/backends/backend_cairo.py:1-41]()

## Vector Backend Architecture

Vector backends implement the `RendererBase` and graphics context interfaces to receive primitive drawing calls from artists and translate them into format-specific representations.

```mermaid
graph TB
    subgraph "lib/matplotlib"
        Figure["Figure"] --> Axes["Axes"]
        Axes --> RendererBase["RendererBase"]
    end
    
    subgraph "lib/matplotlib/backends"
        RendererBase --> RendererPS["RendererPS<br/>backend_ps.py"]
        RendererBase --> RendererPdf["RendererPdf<br/>backend_pdf.py"]
        RendererBase --> RendererSVG["RendererSVG<br/>backend_svg.py"]
        RendererBase --> RendererCairo["RendererCairo<br/>backend_cairo.py"]
    end
    
    subgraph "Output Formats"
        RendererPS --> PSFile["PostScript / EPS"]
        RendererPdf --> PDFFile["PDF Document"]
        RendererSVG --> SVGFile["SVG XML / SVGZ"]
        RendererCairo --> CairoTarget["Cairo Surface"]
    end
```

Sources: [lib/matplotlib/backends/backend_ps.py:397-420](), [lib/matplotlib/backends/backend_pdf.py:1082-1110](), [lib/matplotlib/backends/backend_svg.py:289-320](), [lib/matplotlib/backends/backend_cairo.py:96-126]()

## Common Renderer Interface

All vector backends inherit from `RendererBase` (`[lib/matplotlib/backend_bases.py]()`) and implement core drawing methods:

| Method | Purpose | Implementation Modules |
|--------|---------|-------------------------|
| `draw_path(gc, path, transform, rgbFace)` | Draw arbitrary paths and filled polygons | `backend_ps.py`, `backend_pdf.py`, `backend_svg.py`, `backend_cairo.py` |
| `draw_markers(gc, marker_path, marker_trans, path, transform, rgbFace)` | Render marker symbols efficiently | `backend_ps.py`, `backend_pdf.py`, `backend_svg.py`, `backend_cairo.py` |
| `draw_text(gc, x, y, s, prop, angle, ismath, mtext)` | Render text strings with font properties | `backend_ps.py`, `backend_pdf.py`, `backend_svg.py`, `backend_cairo.py` |
| `draw_image(gc, x, y, im, transform)` | Render raster images | `backend_ps.py`, `backend_pdf.py`, `backend_svg.py`, `backend_cairo.py` |

Sources: [lib/matplotlib/backends/backend_ps.py:397-420](), [lib/matplotlib/backends/backend_pdf.py:1082-1110](), [lib/matplotlib/backends/backend_svg.py:289-320](), [lib/matplotlib/backends/backend_cairo.py:96-126]()

## Path-to-Command Conversion Pipeline

Paths are processed via the C++ `_path` module and converted into format-specific string commands.

```mermaid
graph LR
    Path["Path<br/>matplotlib.path.Path"] --> Conv["_path.convert_to_string()"]
    Transform["Affine2D"] --> Conv
    Conv --> PS["RendererPS<br/>backend_ps.py"]
    Conv --> PDF["RendererPdf<br/>backend_pdf.py"]
    Conv --> SVG["RendererSVG<br/>backend_svg.py"]
    Conv --> Cairo["RendererCairo<br/>backend_cairo.py"]
```

Sources: [lib/matplotlib/backends/backend_ps.py:547-554](), [lib/matplotlib/backends/backend_pdf.py:1312-1339](), [lib/matplotlib/backends/backend_svg.py:667-675](), [lib/matplotlib/backends/backend_cairo.py:52-68]()

## PostScript Backend

The PostScript backend (`[lib/matplotlib/backends/backend_ps.py]()`) produces `.ps` and `.eps` files.

### Core Classes and Functions

```mermaid
graph TB
    subgraph "backend_ps.py"
        FigureCanvasPS["FigureCanvasPS"] --> RendererPS["RendererPS"]
        RendererPS --> Type3["_font_to_ps_type3()"]
        RendererPS --> Type42["_font_to_ps_type42()"]
        Type42 --> TTFont["fontTools.ttLib.TTFont"]
    end
```

- `RendererPS` implements path conversion via `_convert_path()`, text rendering via `draw_text()`, and image embedding via `draw_image()` (`[lib/matplotlib/backends/backend_ps.py:397-609]()`).
- Font subsetting is handled by `_font_to_ps_type3()` (`[lib/matplotlib/backends/backend_ps.py:91-170]`) and `_font_to_ps_type42()` (`[lib/matplotlib/backends/backend_ps.py:172-205]()`).

Sources: [lib/matplotlib/backends/backend_ps.py:91-205](), [lib/matplotlib/backends/backend_ps.py:397-609]()

## PDF Backend

The PDF backend (`[lib/matplotlib/backends/backend_pdf.py]()`) builds comprehensive PDF 1.4+ documents, supporting compression, metadata, and multi-page output via `PdfPages`.

### Architecture and Data Flow

```mermaid
graph TB
    subgraph "backend_pdf.py"
        PdfPages["PdfPages"] --> PdfFile["PdfFile"]
        RendererPdf["RendererPdf"] --> PdfFile
        RendererPdf --> GraphicsContextPdf["GraphicsContextPdf"]
        PdfFile --> Stream["Stream<br/>backend_pdf.py:521"]
        PdfFile --> Reference["Reference<br/>backend_pdf.py:387"]
    end
```

- `PdfFile` manages indirect object references, cross-reference tables, resource dictionaries, and page trees (`[lib/matplotlib/backends/backend_pdf.py:660-1069]()`).
- `Stream` handles compression transparently using `zlib` when `pdf.compression` is enabled (`[lib/matplotlib/backends/backend_pdf.py:521-611]()`).
- `RendererPdf` translates drawing operations into PDF operators (`m`, `l`, `c`, `S`, `f`) (`[lib/matplotlib/backends/backend_pdf.py:1312-1625]()`).

Sources: [lib/matplotlib/backends/backend_pdf.py:387-611](), [lib/matplotlib/backends/backend_pdf.py:660-1069](), [lib/matplotlib/backends/backend_pdf.py:1312-1625]()

## SVG Backend

The SVG backend (`[lib/matplotlib/backends/backend_svg.py]()`) emits XML-compliant Scalable Vector Graphics files or gzipped `.svgz` archives.

### XML Generation and Elements

```mermaid
graph TB
    subgraph "backend_svg.py"
        FigureCanvasSVG["FigureCanvasSVG"] --> RendererSVG["RendererSVG"]
        RendererSVG --> XMLWriter["_XMLWriter<br/>backend_svg.py:108"]
        XMLWriter --> StartTag["start()"]
        XMLWriter --> Data["data()"]
        XMLWriter --> EndTag["end()"]
    end
```

- `_XMLWriter` manages stream writes, tags, attribute escaping, and indentation (`[lib/matplotlib/backends/backend_svg.py:108-248]()`).
- `RendererSVG` maps vector primitives to SVG tags (`<path>`, `<text>`, `<image>`) and manages definitions (`<defs>`) for clipping paths and patterns (`[lib/matplotlib/backends/backend_svg.py:513-675]()`).

Sources: [lib/matplotlib/backends/backend_svg.py:108-248](), [lib/matplotlib/backends/backend_svg.py:513-675]()

## Cairo Backend

The Cairo backend (`[lib/matplotlib/backends/backend_cairo.py]`) leverages `pycairo` or `cairocffi` to target vector and raster surfaces (PDF, PS, SVG, image surfaces).

### Implementation Details

- `RendererCairo` utilizes a Cairo context `gc.ctx` to execute path building via `_append_path()` (`[lib/matplotlib/backends/backend_cairo.py:52-68]`) and rendering via `draw_path()` (`[lib/matplotlib/backends/backend_cairo.py:136-186]()`).
- Supports complex blending groups and pattern fills for hatches and alpha composites.

Sources: [lib/matplotlib/backends/backend_cairo.py:52-68](), [lib/matplotlib/backends/backend_cairo.py:96-186]()

## Font Subsetting Across Backends

PostScript and PDF backends coordinate glyph tracking and subsetting through shared helpers in `_backend_pdf_ps.py`.

```mermaid
graph TB
    subgraph "lib/matplotlib/backends"
        Renderer["Renderer<br/>draw_text()"] --> Tracker["CharacterTracker"]
        Tracker --> Subset["get_glyphs_subset()"]
        Subset --> FontTools["fontTools.ttLib.TTFont"]
        FontTools --> PS["Type 3 / Type 42 (backend_ps.py)"]
        FontTools --> PDF["Type 3 / Type 42 (backend_pdf.py)"]
    end
```

- `CharacterTracker` records glyph usage during text rendering.
- `get_glyphs_subset()` utilizes `fontTools` to strip unused glyphs from TrueType fonts before embedding.

Sources: [lib/matplotlib/backends/backend_ps.py:91-205](), [lib/matplotlib/backends/backend_pdf.py:614-657]()

## Mixed Mode Rendering

The `MixedModeRenderer` (`[lib/matplotlib/backends/backend_mixed.py]()`) combines vector and raster renderers:
- Wraps vector backends and delegates drawing calls.
- When an artist or axes has `rasterized=True`, it switches rendering to a temporary `RendererAgg` instance (`[lib/matplotlib/backends/backend_agg.py]()`).
- Embeds the resulting raster chunk into the vector document stream.

Sources: [lib/matplotlib/backends/backend_agg.py:71-110]()

## Testing Vector Backends

Vector backend outputs are verified in test modules such as `[lib/matplotlib/tests/test_backend_ps.py]()`, `[lib/matplotlib/tests/test_backend_pdf.py]()`, and `[lib/matplotlib/tests/test_backend_svg.py]()` using image comparison decorators or structural validations against expected markup or bounding boxes.

Sources: [lib/matplotlib/tests/test_backend_ps.py:44-117](), [lib/matplotlib/tests/test_backend_pdf.py:25-44](), [lib/matplotlib/tests/test_backend_svg.py:23-40]()

---

# Page: Text and Font Rendering

# Text and Font Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [galleries/examples/misc/ftface_props.py](galleries/examples/misc/ftface_props.py)
- [lib/matplotlib/_afm.py](lib/matplotlib/_afm.py)
- [lib/matplotlib/_c_internal_utils.pyi](lib/matplotlib/_c_internal_utils.pyi)
- [lib/matplotlib/_text_helpers.py](lib/matplotlib/_text_helpers.py)
- [lib/matplotlib/font_manager.py](lib/matplotlib/font_manager.py)
- [lib/matplotlib/font_manager.pyi](lib/matplotlib/font_manager.pyi)
- [lib/matplotlib/ft2font.pyi](lib/matplotlib/ft2font.pyi)
- [lib/matplotlib/image.pyi](lib/matplotlib/image.pyi)
- [lib/matplotlib/testing/compare.pyi](lib/matplotlib/testing/compare.pyi)
- [lib/matplotlib/tests/baseline_images/test_axes/use_colorizer_keyword.png](lib/matplotlib/tests/baseline_images/test_axes/use_colorizer_keyword.png)
- [lib/matplotlib/tests/baseline_images/test_backend_pdf/pdf_use14corefonts.pdf](lib/matplotlib/tests/baseline_images/test_backend_pdf/pdf_use14corefonts.pdf)
- [lib/matplotlib/tests/baseline_images/test_colors/light_source_shading_topo.png](lib/matplotlib/tests/baseline_images/test_colors/light_source_shading_topo.png)
- [lib/matplotlib/tests/baseline_images/test_image/image_composite_alpha.pdf](lib/matplotlib/tests/baseline_images/test_image/image_composite_alpha.pdf)
- [lib/matplotlib/tests/baseline_images/test_image/image_composite_alpha.png](lib/matplotlib/tests/baseline_images/test_image/image_composite_alpha.png)
- [lib/matplotlib/tests/baseline_images/test_image/image_composite_alpha.svg](lib/matplotlib/tests/baseline_images/test_image/image_composite_alpha.svg)
- [lib/matplotlib/tests/baseline_images/test_image/interp_alpha.png](lib/matplotlib/tests/baseline_images/test_image/interp_alpha.png)
- [lib/matplotlib/tests/baseline_images/test_png/pngsuite.png](lib/matplotlib/tests/baseline_images/test_png/pngsuite.png)
- [lib/matplotlib/tests/test_afm.py](lib/matplotlib/tests/test_afm.py)
- [lib/matplotlib/tests/test_font_manager.py](lib/matplotlib/tests/test_font_manager.py)
- [lib/matplotlib/tests/test_ft2font.py](lib/matplotlib/tests/test_ft2font.py)
- [src/_c_internal_utils.cpp](src/_c_internal_utils.cpp)
- [src/ft2font.cpp](src/ft2font.cpp)
- [src/ft2font.h](src/ft2font.h)
- [src/ft2font_wrapper.cpp](src/ft2font_wrapper.cpp)
- [src/hidden-symbols.map](src/hidden-symbols.map)
- [src/meson.build](src/meson.build)

</details>



## Purpose and Scope

This page documents matplotlib's text and font rendering system, covering:

- **FreeType Integration**: Low-level font loading and glyph rendering via the `FT2Font` C++ wrapper [src/ft2font.cpp:183-206]() and pybind11 bindings [src/ft2font_wrapper.cpp:234-243]()
- **Font Management**: System font discovery, caching, and selection via `FontManager` [lib/matplotlib/font_manager.py:114-160]()
- **Text Layout**: Character positioning, kerning, and metrics calculation via `_text_helpers.py` [lib/matplotlib/_text_helpers.py:20-47]()
- **Mathematical Notation**: TeX-like math rendering via MathText parser [lib/matplotlib/mathtext.py:140]()
- **Font Subsetting**: Embedding font subsets in vector output formats [lib/matplotlib/backends/_backend_pdf_ps.py:24-147]()

The system bridges user-level text specifications to low-level glyph rendering across vector (PDF, PS, SVG), raster (PNG, AGG), and GUI backends.

For backend rendering implementation details, see [Backend Architecture](#3.1) and [Vector Output Backends](#3.4). For TeX integration, see [Mathtext and TeX Support](#3.6).

Sources: [lib/matplotlib/font_manager.py:1-16](), [src/ft2font.cpp:1-5](), [lib/matplotlib/_text_helpers.py:1-3]()

---

## Font Management System

The `FontManager` class (singleton instance `fontManager`) provides system-wide font discovery, caching, and CSS-like selection across platforms.

### Core Font Management Architecture

Title: "Font Manager Code and Data Flow Architecture"
```mermaid
graph TB
    subgraph "Platform_Discovery_Space"
        findSystemFonts["fm.findSystemFonts()"]
        win32["fm._get_win32_installed_fonts()"]
        fontconfig["fm._get_fontconfig_fonts()"]
        osx["fm._get_macos_fonts()"]
    end
    
    subgraph "FontManager_Entity_Space"
        FontManager["fm.FontManager<br/>(singleton)"]
        ttflist["ttflist: List[FontEntry]"]
        afmlist["afmlist: List[FontEntry]"]
        json_cache["fm.json_dump / json_load"]
    end
    
    subgraph "Selection_API_Space"
        FontProperties["fm.FontProperties<br/>(family, weight, style)"]
        findfont["fm.findfont()"]
        score_family["fm.FontManager.score_family()"]
        score_weight["fm.FontManager.score_weight()"]
        best_match["FontPath (str subclass)"]
    end
    
    subgraph "Font_Loading_Space"
        get_font["fm.get_font()"]
        FT2Font["ft2font.FT2Font<br/>(C++ wrapper)"]
    end
    
    findSystemFonts --> FontManager
    win32 --> findSystemFonts
    fontconfig --> findSystemFonts
    osx --> findSystemFonts
    
    FontManager --> ttflist
    FontManager --> afmlist
    FontManager --> json_cache
    
    FontProperties --> findfont
    ttflist --> findfont
    afmlist --> findfont
    findfont --> score_family
    findfont --> score_weight
    score_family --> best_match
    score_weight --> best_match
    
    best_match --> get_font
    get_font --> FT2Font
```
Sources: [lib/matplotlib/font_manager.py:114-160](), [lib/matplotlib/font_manager.pyi:65-104]()

**Key Components**

- **`FontManager`**: Defined in [lib/matplotlib/font_manager.py:114-160](), manages system fonts and scoring.
- **`FontEntry`**: Defined in [lib/matplotlib/font_manager.py:50-61]() (dataclass), holding metadata for individual font files (`fname`, `name`, `style`, `weight`, etc.).
- **`FontProperties`**: Defined in [lib/matplotlib/font_manager.py:350-500](), providing the user-facing property specification.
- **`findfont()`**: Defined in [lib/matplotlib/font_manager.py:1300-1380](), executing the CSS-compliant matching algorithm.
- **Font Cache**: Serialized via `json_dump` and `json_load` [lib/matplotlib/font_manager.py:970-1001]() into `~/.matplotlib/fontlist-v*.json`.

Sources: [lib/matplotlib/font_manager.py:50-160](), [lib/matplotlib/font_manager.py:970-1001]()

### Font Selection and Scoring

Title: "Font Scoring and Matching Pipeline"
```mermaid
graph LR
    subgraph "Input_Space"
        FontProperties["fm.FontProperties"]
        rcParams["mpl.rcParams"]
    end
    
    subgraph "Scoring_Code_Space"
        findfont["fm.FontManager.findfont()"]
        score_weight["fm.FontManager.score_weight()"]
        score_style["fm.FontManager.score_style()"]
        score_stretch["fm.FontManager.score_stretch()"]
        score_variant["fm.FontManager.score_variant()"]
        best_score["min() scoring logic"]
    end
    
    subgraph "Output_Space"
        FontPath["fm.FontPath"]
        FT2Font["ft2font.FT2Font"]
    end
    
    FontProperties --> findfont
    rcParams --> findfont
    findfont --> score_weight
    findfont --> score_style
    findfont --> score_stretch
    findfont --> score_variant
    score_weight --> best_score
    score_style --> best_score
    score_stretch --> best_score
    score_variant --> best_score
    best_score --> FontPath
    FontPath --> FT2Font
```
Sources: [lib/matplotlib/font_manager.py:114-160](), [lib/matplotlib/font_manager.pyi:34-48]()

The font selection implements a CSS-compliant scoring system [lib/matplotlib/font_manager.py:128-135]():

| Property | Scoring Function | Range |
|----------|------------------|-------|
| Family | `score_family()` [lib/matplotlib/font_manager.py:128-130]() | 0.0 (exact) to 0.1 (fallback) |
| Weight | `score_weight()` [lib/matplotlib/font_manager.py:134]() | 0.0 (match) to 1.0 (distance) |
| Style | `score_style()` [lib/matplotlib/font_manager.py:131]() | 0.0 (match) to 0.11 (mismatch) |
| Stretch | `score_stretch()` [lib/matplotlib/font_manager.py:133]() | 0.0 (match) to 1.0 (difference) |
| Variant | `score_variant()` [lib/matplotlib/font_manager.py:132]() | 0.0 (match) to 0.11 (mismatch) |

Sources: [lib/matplotlib/font_manager.py:114-160](), [lib/matplotlib/font_manager.pyi:114-153]()

---

## FreeType Integration and Glyph Rendering

### FT2Font Wrapper Architecture

Matplotlib's FreeType integration is implemented in C++ via `FT2Font` [src/ft2font.h:102-196]() and `FT2Image` [src/ft2font.h:69-100](), exposed through pybind11 in `src/ft2font_wrapper.cpp`.

Title: "FT2Font C++ and Python Architecture"
```mermaid
graph TB
    subgraph "Python_Binding_Space"
        get_font["fm.get_font()"]
        FT2Font_py["ft2font.FT2Font"]
        set_text["FT2Font.set_text()"]
        draw_glyphs["FT2Font.draw_glyphs_to_bitmap()"]
    end
    
    subgraph "CPP_Class_Space"
        FT2Font_cpp["FT2Font<br/>[src/ft2font.cpp:183]"]
        FT2Image_cpp["FT2Image<br/>[src/ft2font.cpp:19]"]
        load_char["FT2Font::load_char()"]
        get_path["FT2Font::get_path()"]
    end
    
    subgraph "FreeType_C_API"
        FT_Library["FT_Library"]
        FT_Open_Face["FT_Open_Face()"]
        FT_Load_Char["FT_Load_Char()"]
        FT_Outline_Decompose["FT_Outline_Decompose()"]
    end
    
    get_font --> FT2Font_py
    FT2Font_py --> set_text
    FT2Font_py --> draw_glyphs
    
    set_text --> FT2Font_cpp
    draw_glyphs --> FT2Image_cpp
    
    FT2Font_cpp --> FT_Library
    FT2Font_cpp --> FT_Open_Face
    load_char --> FT_Load_Char
    get_path --> FT_Outline_Decompose
```
Sources: [src/ft2font.h:69-196](), [src/ft2font.cpp:19-22](), [src/ft2font.cpp:183-206]()

**Key Operations & Flags** [src/ft2font_wrapper.cpp:103-130]():
- `LoadFlags`: Configuration flags for `load_char`, `load_glyph`, and `set_text` (`NO_HINTING`, `FORCE_AUTOHINT`, `MONOCHROME`, etc.) [src/ft2font_wrapper.cpp:103-130]().
- `RenderMode`: Target rendering modes (`NORMAL`, `LIGHT`, `MONO`, `LCD`, `SDF`) [src/ft2font_wrapper.cpp:72-79]().
- Contour decomposition via `get_path()` extracts outline path vertices and codes (`MOVETO`, `LINETO`, `CURVE3`, `CURVE4`, `CLOSEPOLY`) [src/ft2font.cpp:85-181]().

Sources: [src/ft2font.cpp:56-181](), [src/ft2font_wrapper.cpp:84-130](), [src/ft2font.h:121-158]()

### Text Layout and Positioning

The `_text_helpers.py` module provides low-level text layout integration using `ft2font` [lib/matplotlib/_text_helpers.py:1-47]().

- **`layout()` function** [lib/matplotlib/_text_helpers.py:20-47](): Iterates over characters in a string, invokes font layout via `font._layout()` [lib/matplotlib/_text_helpers.py:46-47](), and yields `LayoutItem` instances [lib/matplotlib/ft2font.pyi:218-232]().
- **`warn_on_missing_glyph()`** [lib/matplotlib/_text_helpers.py:13-17](): Emits warnings when code points are missing from the requested font(s).

Sources: [lib/matplotlib/_text_helpers.py:1-47](), [lib/matplotlib/ft2font.pyi:218-232]()

---

## Mathematical Text (MathText) System

MathText renders TeX-like mathematical expressions entirely within Matplotlib without external TeX dependencies.

- **`MathTextParser`** [lib/matplotlib/mathtext.py:140](): High-level entry point that parses expressions and builds box layouts.
- **`Parser`** [lib/matplotlib/_mathtext.py:1437-2097](): pyparsing-based grammar parser mapping LaTeX syntax to layout trees.
- **Box Containers** [lib/matplotlib/_mathtext.py:280-896](): Includes `Hlist`, `Vlist`, `Char`, `Kern`, and `Rule` for hierarchical box formatting.
- **Font Sets**: Supports Computer Modern (`cm`), STIX (`stix`, `stixsans`), and DejaVu (`dejavuserif`, `dejavusans`) through subclasses of `Fonts` [lib/matplotlib/_mathtext.py:434-1182]().

Sources: [lib/matplotlib/mathtext.py:140](), [lib/matplotlib/_mathtext.py:280-1182](), [lib/matplotlib/_mathtext.py:1437-2097]()

---

## Font Discovery and Caching

### System Font Detection

Font discovery scans platform-specific directories and APIs:
- **Windows**: Registry keys (`MSFontDirectories`, `MSUserFontDirectories`) [lib/matplotlib/font_manager.py:139-145]() and `win32FontDirectory()` [lib/matplotlib/font_manager.py:202-217]().
- **macOS**: `OSXFontDirectories` [lib/matplotlib/font_manager.py:161-169]() and CoreText bindings in `_c_internal_utils.cpp` [src/_c_internal_utils.cpp:114-171]().
- **Linux**: `X11FontDirectories` and `fontconfig` integration (`_get_fontconfig_fonts()`) [lib/matplotlib/font_manager.py:146-160]().

Sources: [lib/matplotlib/font_manager.py:132-170](), [src/_c_internal_utils.cpp:114-171]()

### Font Cache Management

`FontManager` serializes font entries to a JSON cache to accelerate startup [lib/matplotlib/font_manager.py:970-1001](). Cache validation relies on version checks and `json_dump`/`json_load` utilities [lib/matplotlib/font_manager.py:86-90]().

Sources: [lib/matplotlib/font_manager.py:86-100](), [lib/matplotlib/font_manager.py:970-1001]()

---

## Backend Integration and Font Embedding

### Text Rendering Strategies by Backend

- **PostScript (`backend_ps.py`)**: Uses `draw_text()` [lib/matplotlib/backends/backend_ps.py:762-818]() supporting Type 3 vector paths [lib/matplotlib/backends/backend_ps.py:91-169]() and Type 42 TrueType embedding [lib/matplotlib/backends/backend_ps.py:172-206]().
- **PDF (`backend_pdf.py`)**: Uses `draw_text()` [lib/matplotlib/backends/backend_pdf.py:1442-1501]() with font subsetting (`CharacterTracker`) [lib/matplotlib/backends/_backend_pdf_ps.py:24-147]().
- **SVG (`backend_svg.py`)**: Renders text via `<text>` or converted paths [lib/matplotlib/backends/backend_svg.py:1138-1286]().
- **AGG (`backend_agg.py`)**: Rasterizes glyphs directly into pixel buffers via `RendererAgg.draw_text()` [lib/matplotlib/backends/backend_agg.py:186-227]() and `draw_bitmap()` [src/ft2font.cpp:29-67]().

Sources: [lib/matplotlib/backends/backend_ps.py:91-206](), [lib/matplotlib/backends/backend_pdf.py:1442-1501](), [lib/matplotlib/backends/backend_svg.py:1138-1286](), [lib/matplotlib/backends/backend_agg.py:186-227](), [src/ft2font.cpp:29-67]()

### Font Subsetting for Vector Backends

Vector backends leverage `CharacterTracker` [lib/matplotlib/backends/_backend_pdf_ps.py:24-69]() to record used characters per font and generate subset fonts via `fontTools.subset` [lib/matplotlib/backends/_backend_pdf_ps.py:73-147]().

Sources: [lib/matplotlib/backends/_backend_pdf_ps.py:24-147]()

---

## Configuration and Customization

### Font Configuration Parameters

| Parameter | Purpose | Default | Example |
|-----------|---------|---------|---------|
| `font.family` | Default font families | `['sans-serif']` | `['DejaVu Sans']` |
| `font.size` | Default font size | `10.0` | `12.0` |
| `font.weight` | Default font weight | `'normal'` | `'bold'` |
| `mathtext.fontset` | Math font system | `'dejavusans'` | `'cm'`, `'stix'` |

Sources: [lib/matplotlib/font_manager.py:44-48]()

---
Sources: [lib/matplotlib/font_manager.py:1-16](), [src/ft2font.cpp:1-5](), [lib/matplotlib/_text_helpers.py:1-47]()

---

# Page: Mathtext and TeX Support

# Mathtext and TeX Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/api/testing_api.rst](doc/api/testing_api.rst)
- [doc/release/prev_whats_new/whats_new_3.10.0.rst](doc/release/prev_whats_new/whats_new_3.10.0.rst)
- [doc/release/prev_whats_new/whats_new_3.11.0.rst](doc/release/prev_whats_new/whats_new_3.11.0.rst)
- [doc/sphinxext/math_symbol_table.py](doc/sphinxext/math_symbol_table.py)
- [galleries/examples/text_labels_and_annotations/fonts_demo.py](galleries/examples/text_labels_and_annotations/fonts_demo.py)
- [galleries/users_explain/text/fonts.py](galleries/users_explain/text/fonts.py)
- [galleries/users_explain/text/mathtext.py](galleries/users_explain/text/mathtext.py)
- [galleries/users_explain/text/text_intro.py](galleries/users_explain/text/text_intro.py)
- [lib/matplotlib/_mathtext.py](lib/matplotlib/_mathtext.py)
- [lib/matplotlib/_mathtext_data.py](lib/matplotlib/_mathtext_data.py)
- [lib/matplotlib/_type1font.py](lib/matplotlib/_type1font.py)
- [lib/matplotlib/backends/_backend_pdf_ps.py](lib/matplotlib/backends/_backend_pdf_ps.py)
- [lib/matplotlib/backends/backend_agg.py](lib/matplotlib/backends/backend_agg.py)
- [lib/matplotlib/backends/backend_cairo.py](lib/matplotlib/backends/backend_cairo.py)
- [lib/matplotlib/backends/backend_pdf.py](lib/matplotlib/backends/backend_pdf.py)
- [lib/matplotlib/backends/backend_pgf.py](lib/matplotlib/backends/backend_pgf.py)
- [lib/matplotlib/backends/backend_ps.py](lib/matplotlib/backends/backend_ps.py)
- [lib/matplotlib/backends/backend_svg.py](lib/matplotlib/backends/backend_svg.py)
- [lib/matplotlib/dviread.py](lib/matplotlib/dviread.py)
- [lib/matplotlib/mathtext.py](lib/matplotlib/mathtext.py)
- [lib/matplotlib/sphinxext/mathmpl.py](lib/matplotlib/sphinxext/mathmpl.py)
- [lib/matplotlib/testing/__init__.pyi](lib/matplotlib/testing/__init__.pyi)
- [lib/matplotlib/tests/baseline_images/dviread/lualatex.json](lib/matplotlib/tests/baseline_images/dviread/lualatex.json)
- [lib/matplotlib/tests/baseline_images/dviread/pdflatex.json](lib/matplotlib/tests/baseline_images/dviread/pdflatex.json)
- [lib/matplotlib/tests/baseline_images/dviread/test.map](lib/matplotlib/tests/baseline_images/dviread/test.map)
- [lib/matplotlib/tests/baseline_images/dviread/test.tex](lib/matplotlib/tests/baseline_images/dviread/test.tex)
- [lib/matplotlib/tests/baseline_images/test_backend_pgf/pgf_bbox_inches.pdf](lib/matplotlib/tests/baseline_images/test_backend_pgf/pgf_bbox_inches.pdf)
- [lib/matplotlib/tests/baseline_images/test_backend_pgf/pgf_mixedmode.pdf](lib/matplotlib/tests/baseline_images/test_backend_pgf/pgf_mixedmode.pdf)
- [lib/matplotlib/tests/baseline_images/test_backend_pgf/pgf_pdflatex.pdf](lib/matplotlib/tests/baseline_images/test_backend_pgf/pgf_pdflatex.pdf)
- [lib/matplotlib/tests/baseline_images/test_backend_pgf/pgf_rcupdate1.pdf](lib/matplotlib/tests/baseline_images/test_backend_pgf/pgf_rcupdate1.pdf)
- [lib/matplotlib/tests/baseline_images/test_backend_pgf/pgf_rcupdate2.pdf](lib/matplotlib/tests/baseline_images/test_backend_pgf/pgf_rcupdate2.pdf)
- [lib/matplotlib/tests/baseline_images/test_backend_pgf/pgf_xelatex.pdf](lib/matplotlib/tests/baseline_images/test_backend_pgf/pgf_xelatex.pdf)
- [lib/matplotlib/tests/baseline_images/test_backends_rendering/fill_rules_pgf.pdf](lib/matplotlib/tests/baseline_images/test_backends_rendering/fill_rules_pgf.pdf)
- [lib/matplotlib/tests/baseline_images/test_mathtext/mathtext1_dejavusans_04.png](lib/matplotlib/tests/baseline_images/test_mathtext/mathtext1_dejavusans_04.png)
- [lib/matplotlib/tests/baseline_images/test_usetex/test_usetex.pdf](lib/matplotlib/tests/baseline_images/test_usetex/test_usetex.pdf)
- [lib/matplotlib/tests/baseline_images/test_usetex/test_usetex.png](lib/matplotlib/tests/baseline_images/test_usetex/test_usetex.png)
- [lib/matplotlib/tests/test_backend_inline.py](lib/matplotlib/tests/test_backend_inline.py)
- [lib/matplotlib/tests/test_backend_macosx.py](lib/matplotlib/tests/test_backend_macosx.py)
- [lib/matplotlib/tests/test_backend_pdf.py](lib/matplotlib/tests/test_backend_pdf.py)
- [lib/matplotlib/tests/test_backend_pgf.py](lib/matplotlib/tests/test_backend_pgf.py)
- [lib/matplotlib/tests/test_backend_ps.py](lib/matplotlib/tests/test_backend_ps.py)
- [lib/matplotlib/tests/test_backend_svg.py](lib/matplotlib/tests/test_backend_svg.py)
- [lib/matplotlib/tests/test_dviread.py](lib/matplotlib/tests/test_dviread.py)
- [lib/matplotlib/tests/test_mathtext.py](lib/matplotlib/tests/test_mathtext.py)
- [lib/matplotlib/tests/test_type1font.py](lib/matplotlib/tests/test_type1font.py)
- [lib/matplotlib/tests/test_usetex.py](lib/matplotlib/tests/test_usetex.py)
- [lib/matplotlib/texmanager.py](lib/matplotlib/texmanager.py)
- [lib/matplotlib/textpath.py](lib/matplotlib/textpath.py)

</details>



This section documents Matplotlib's mathematical text rendering engine (`mathtext`), external TeX typesetting via `TexManager`, DVI bytecode parsing (`dviread`), text-to-path conversion (`textpath`), and the PGF/LaTeX output backend.

---

## 3.6.1. Mathtext Architecture and Font Sets

Matplotlib includes a built-in math expression parser that interprets a subset of TeX math syntax without requiring an external TeX installation. The system is centered around the `MathTextParser` class defined in `lib/matplotlib/mathtext.py:37-107`.

### The `MathTextParser` Class

`MathTextParser` supports two primary output modes:
- `"vector"` (`"path"`): Produces vector glyph coordinates and geometric rectangles (`lib/matplotlib/mathtext.py:54-61`, `lib/matplotlib/_mathtext.py:74-91`).
- `"raster"` (`"agg"` or `"macosx"`): Renders glyphs directly onto a NumPy bitmap array (`lib/matplotlib/mathtext.py:54-61`, `lib/matplotlib/_mathtext.py:96-116`).

The parsing pipeline uses `pyparsing` (`lib/matplotlib/_mathtext.py:25-30`) to evaluate expressions against configured font sets. The resulting layout tree is shipped into positioned bounding boxes using `_mathtext.ship` (`lib/matplotlib/_mathtext.py:119-180`).

```mermaid
graph TD
    A["MathTextParser('path' or 'agg')"] --> B["MathTextParser.parse(s, dpi, prop)"]
    B --> C["_mathtext.Parser.parse(s, fontset, fontsize, dpi)"]
    C --> D["_mathtext.ship(box)"]
    D --> E["Output.to_vector() -> VectorParse"]
    D --> F["Output.to_raster() -> RasterParse"]

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
```
*Figure 1: Natural language parser flow mapped to `mathtext.py` and `_mathtext.py` entities.*

### Font Families and Font Sets

Mathtext supports multiple math font sets via `MathTextParser._font_type_mapping` (`lib/matplotlib/mathtext.py:39-46`):
- `'cm'` (Computer Modern, mapped to `_mathtext.BakomaFonts`)
- `'dejavuserif'` (`_mathtext.DejaVuSerifFonts`)
- `'dejavusans'` (`_mathtext.DejaVuSansFonts`)
- `'stix'` (`_mathtext.StixFonts`)
- `'stixsans'` (`_mathtext.StixSansFonts`)
- `'custom'` (`_mathtext.UnicodeFonts`)

Sources: `lib/matplotlib/mathtext.py:1-140`, `lib/matplotlib/_mathtext.py:1-180`

---

## 3.6.2. External TeX Rendering via `TexManager`

When `text.usetex` is set to `True`, Matplotlib delegates text rendering to an external LaTeX installation managed by `TexManager` (`lib/matplotlib/texmanager.py:55-179`).

### Caching and Compilation Workflow

`TexManager` compiles TeX snippets into DVI files using the system LaTeX compiler. The generated artifacts are cached in `~/.matplotlib/tex.cache` (`lib/matplotlib/texmanager.py:59-65`). The cache keys are generated from a cryptographic hash of the TeX source string, font size, and resolution DPI (`lib/matplotlib/texmanager.py:169-179`).

```mermaid
graph TD
    A["User Request: text.usetex = True"] --> B["TexManager._get_base_path(tex, fontsize, dpi)"]
    B --> C{"Cache Exists in ~/.matplotlib/tex.cache?"}
    C -->|Yes| D["Load Cached DVI/PNG File"]
    C -->|No| E["TexManager._generate_tex_source()"]
    E --> F["Invoke External LaTeX Compiler"]
    F --> G["Compile to DVI/PDF"]
    G --> H["Store Artifact in tex.cache"]

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
    style G fill:none,stroke:#000,stroke-width:2px
    style H fill:none,stroke:#000,stroke-width:2px
```
*Figure 2: `TexManager` execution and caching flow for external TeX rendering.*

Sources: `lib/matplotlib/texmanager.py:1-179`

---

## 3.6.3. DVI Bytecode Parsing (`dviread`)

The `dviread` module parses Device Independent (DVI) bytecode files produced by TeX compilers (`lib/matplotlib/dviread.py:1-18`). It is primarily utilized by the PDF backend to parse and layout usetex-generated text blocks.

### Core Data Structures

- `Dvi`: Main iterator class reading bytecode instructions.
- `Page`: Namedtuple containing `text`, `boxes`, `height`, `width`, and `descent` (`lib/matplotlib/dviread.py:64`).
- `Text`: Represents a glyph instance within a DVI page, linking a DVI character code to FreeType font indices via `Text.index` (`lib/matplotlib/dviread.py:69-89`).

Sources: `lib/matplotlib/dviread.py:1-140`

---

## 3.6.4. Text Path Conversion (`textpath`)

The `textpath` module provides utilities to convert standard text strings and mathtext expressions into `Path` objects (`lib/matplotlib/textpath.py`). This allows text to be manipulated geometrically, stroked, filled, or converted directly into vector outlines for backends that support path rendering.

Sources: `lib/matplotlib/textpath.py:1-100`

---

## 3.6.5. PGF and LaTeX Backend

The PGF backend (`lib/matplotlib/backends/backend_pgf.py`) generates TeX code and PGF/TikZ graphics primitives, allowing figures to be compiled directly into documents via LaTeX, XeLaTeX, or LuaLaTeX.

### Key Functions

- `_get_preamble()`: Constructs the LaTeX preamble from `rcParams["pgf.preamble"]` and font properties (`lib/matplotlib/backends/backend_pgf.py:40-80`).
- `_tex_escape()`: Handles special character substitution for LaTeX compatibility (`lib/matplotlib/backends/backend_pgf.py:90-96`).
- `make_pdf_to_png_converter()`: Discovers external tools like `pdftocairo` or Ghostscript to rasterize PDF output when needed (`lib/matplotlib/backends/backend_pgf.py:170-186`).

Sources: `lib/matplotlib/backends/backend_pgf.py:1-186`

---

# Page: Web Backends (WebAgg/nbagg)

# Web Backends (WebAgg/nbagg)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/matplotlib/backends/backend_nbagg.py](lib/matplotlib/backends/backend_nbagg.py)
- [lib/matplotlib/backends/backend_webagg.py](lib/matplotlib/backends/backend_webagg.py)
- [lib/matplotlib/backends/backend_webagg_core.py](lib/matplotlib/backends/backend_webagg_core.py)
- [lib/matplotlib/backends/web_backend/.eslintrc.js](lib/matplotlib/backends/web_backend/.eslintrc.js)
- [lib/matplotlib/backends/web_backend/.prettierignore](lib/matplotlib/backends/web_backend/.prettierignore)
- [lib/matplotlib/backends/web_backend/.prettierrc](lib/matplotlib/backends/web_backend/.prettierrc)
- [lib/matplotlib/backends/web_backend/all_figures.html](lib/matplotlib/backends/web_backend/all_figures.html)
- [lib/matplotlib/backends/web_backend/css/mpl.css](lib/matplotlib/backends/web_backend/css/mpl.css)
- [lib/matplotlib/backends/web_backend/css/page.css](lib/matplotlib/backends/web_backend/css/page.css)
- [lib/matplotlib/backends/web_backend/ipython_inline_figure.html](lib/matplotlib/backends/web_backend/ipython_inline_figure.html)
- [lib/matplotlib/backends/web_backend/js/mpl.js](lib/matplotlib/backends/web_backend/js/mpl.js)
- [lib/matplotlib/backends/web_backend/js/mpl_tornado.js](lib/matplotlib/backends/web_backend/js/mpl_tornado.js)
- [lib/matplotlib/backends/web_backend/js/nbagg_mpl.js](lib/matplotlib/backends/web_backend/js/nbagg_mpl.js)
- [lib/matplotlib/backends/web_backend/package.json](lib/matplotlib/backends/web_backend/package.json)
- [lib/matplotlib/backends/web_backend/single_figure.html](lib/matplotlib/backends/web_backend/single_figure.html)

</details>



The WebAgg and nbagg backends enable Matplotlib to render figures interactively inside web browsers and Jupyter notebooks. The architecture separates abstract rendering and communication logic from concrete server implementations and JavaScript clients. 

The web backend subsystem consists of three primary Python modules:
- `backend_webagg_core.py`: Implements the abstract canvas, figure manager, timers, and WebSocket protocol abstraction [lib/matplotlib/backends/backend_webagg_core.py:1-6].
- `backend_webagg.py`: Implements a concrete Tornado-based web application serving standalone figures [lib/matplotlib/backends/backend_webagg.py:8-10].
- `backend_nbagg.py`: Implements IPython/Jupyter notebook integration using `ipykernel.comm.Comm` sockets [lib/matplotlib/backends/backend_nbagg.py:1-22].

---

## 1. Core Architecture and `backend_webagg_core`

`backend_webagg_core` defines the base classes responsible for tracking figure state changes, handling browser events, and dispatching image updates over web sockets.

### FigureCanvasWebAggCore
`FigureCanvasWebAggCore` inherits from `FigureCanvasAgg` and manages browser-specific drawing states [lib/matplotlib/backends/backend_webagg_core.py:155]. Key attributes include:
- `self._png_is_old`: Tracks whether the AGG renderer contains data newer than the cached PNG buffer [lib/matplotlib/backends/backend_webagg_core.py:165-167].
- `self._force_full`: Forces a full frame render on the next client sync [lib/matplotlib/backends/backend_webagg_core.py:168-170].
- `self._current_image_mode`: Tracks whether updates are sent as `'full'` images or differential updates (`'diff'`) [lib/matplotlib/backends/backend_webagg_core.py:173-177].

When `draw()` or `blit()` is invoked, it marks the PNG as outdated and notifies the manager to refresh connected clients [lib/matplotlib/backends/backend_webagg_core.py:189-199].

### Timers (`TimerTornado` and `TimerAsyncio`)
WebAgg supports asynchronous event loops via two timer implementations:
- `TimerTornado`: Integrates with Tornado's `IOLoop` for periodic callbacks and timeouts [lib/matplotlib/backends/backend_webagg_core.py:81-119].
- `TimerAsyncio`: Uses standard `asyncio` tasks for interval-based execution [lib/matplotlib/backends/backend_webagg_core.py:120-154].

### Key Handling
JavaScript key events are normalized via `_handle_key`, mapping browser-specific names and shift states into Matplotlib's internal key event representation [lib/matplotlib/backends/backend_webagg_core.py:69-78].

Sources:
- `lib/matplotlib/backends/backend_webagg_core.py`

---

## 2. Tornado Server (`backend_webagg`)

`backend_webagg.py` provides a concrete multi-figure server application using Tornado [lib/matplotlib/backends/backend_webagg.py:8-10].

### `WebAggApplication`
`WebAggApplication` inherits from `tornado.web.Application` and configures URL routes for static assets, favicons, individual figures, and multi-figure dashboards [lib/matplotlib/backends/backend_webagg.py:68-190]:
- `/_static/(.*)`: Serves CSS and JavaScript assets [lib/matplotlib/backends/backend_webagg.py:175-177].
- `/_images/(.*)`: Serves toolbar icon images [lib/matplotlib/backends/backend_webagg.py:180-182].
- `/favicon.ico`: Serves the Matplotlib icon [lib/matplotlib/backends/backend_webagg.py:185].
- `/([0-9]+)`: Renders `single_figure.html` for a specific figure ID [lib/matplotlib/backends/backend_webagg.py:188].
- `/([0-9]+)/ws`: Handles WebSocket connections for a specific figure via `WebAggApplication.WebSocket` [lib/matplotlib/backends/backend_webagg.py:128-166].

### WebSocket Handler
The `WebSocket` inner class handles incoming browser messages (such as UI events, resize requests, and binary support flags) and dispatches them to the figure manager [lib/matplotlib/backends/backend_webagg.py:128-166]. It supports binary frame transmission for faster image updates [lib/matplotlib/backends/backend_webagg.py:159-166].

Sources:
- `lib/matplotlib/backends/backend_webagg.py`

---

## 3. Jupyter Notebook Integration (`nbagg`)

The `backend_nbagg` module allows interactive Matplotlib figures inside Jupyter notebooks without running an external Tornado server process.

### `FigureManagerNbAgg`
`FigureManagerNbAgg` extends `FigureManagerWebAgg` to manage inline notebook displays [lib/matplotlib/backends/backend_nbagg.py:64]:
- `show()`: Displays the frontend JavaScript and establishes the IPython Comm channel [lib/matplotlib/backends/backend_nbagg.py:92-98].
- `destroy()`: Closes open communication sockets and cleans up figure state [lib/matplotlib/backends/backend_nbagg.py:139-146].

### `CommSocket`
`CommSocket` acts as a bridge between IPython's `Comm` infrastructure and Matplotlib's messaging protocol [lib/matplotlib/backends/backend_nbagg.py:164-202]:
- It generates a unique UUID and injects an HTML container `div` into the notebook output area [lib/matplotlib/backends/backend_nbagg.py:174-180].
- It instantiates an IPython `Comm('matplotlib', data={'id': self.uuid})` object [lib/matplotlib/backends/backend_nbagg.py:182].
- It translates incoming and outgoing messages between Jupyter's kernel comms and WebAgg's expected socket interface [lib/matplotlib/backends/backend_nbagg.py:164-202].

Sources:
- `lib/matplotlib/backends/backend_nbagg.py`

---

## 4. JavaScript Client (`mpl.js` and `nbagg_mpl.js`)

The frontend relies on JavaScript to render images, capture user interactions, and communicate with the Python kernel.

### `mpl.figure`
Defined in `lib/matplotlib/backends/web_backend/js/mpl.js`, `mpl.figure` sets up the DOM elements for the figure window, toolbar, and HTML5 canvas [lib/matplotlib/backends/web_backend/js/mpl.js:20-90]:
- `_init_canvas`: Creates the primary drawing canvas, a secondary rubberband canvas for zoom/pan interactions, and attaches a `ResizeObserver` to handle dynamic container resizing [lib/matplotlib/backends/web_backend/js/mpl.js:111-205].
- Event listeners capture mouse clicks, movements, wheel scrolls, and keyboard inputs, serializing them into JSON payloads sent over the WebSocket.

### Notebook Adapter (`nbagg_mpl.js`)
`nbagg_mpl.js` provides `comm_websocket_adapter`, mimicking a WebSocket API on top of IPython Comm objects [lib/matplotlib/backends/web_backend/js/nbagg_mpl.js:3-42]. `mpl.mpl_figure_comm` initializes figures when the kernel pushes a new Matplotlib comm channel [lib/matplotlib/backends/web_backend/js/nbagg_mpl.js:44-75].

Sources:
- `lib/matplotlib/backends/web_backend/js/mpl.js`
- `lib/matplotlib/backends/web_backend/js/nbagg_mpl.js`

---

## 5. System Diagrams

### Component Architecture

```mermaid
classDiagram
    direction TB
    class FigureCanvasWebAggCore {
        +manager_class FigureManagerWebAgg
        +draw()
        +blit()
    }
    class FigureManagerWebAgg {
        +pyplot_show()
        +refresh_all()
    }
    class WebAggApplication {
        +SingleFigurePage
        +WebSocket
        +MplJs
    }
    class FigureManagerNbAgg {
        +create_with_canvas()
        +_create_comm()
    }
    class CommSocket {
        +Comm comm
        +send_json()
    }

    FigureCanvasWebAggCore --> FigureManagerWebAgg : "managed by"
    FigureManagerWebAgg <|-- FigureManagerNbAgg : "inherits"
    WebAggApplication --> FigureManagerWebAgg : "routes requests to"
    FigureManagerNbAgg --> CommSocket : "creates"
```
Sources:
- `lib/matplotlib/backends/backend_webagg_core.py`
- `lib/matplotlib/backends/backend_webagg.py`
- `lib/matplotlib/backends/backend_nbagg.py`

### WebSocket and Comm Data Flow

```mermaid
sequenceDiagram
    participant Browser as "mpl.js (Browser)"
    participant Server as "WebAggApplication / CommSocket"
    participant Canvas as "FigureCanvasWebAggCore"

    Browser->>Server: "WebSocket / Comm Open Event"
    Server->>Canvas: "Initialize figure & canvas"
    Canvas->>Server: "Send PNG / Draw Frame"
    Server->>Browser: "Binary/JSON Image Payload"
    Browser->>Browser: "Canvas Context drawImage()"
    Note over Browser,Canvas: "User interaction (Pan/Zoom/Key)"
    Browser->>Server: "JSON Event (mousemove / keypress)"
    Server->>Canvas: "Dispatch to backend event system"
    Canvas->>Canvas: "Update Artist state & redraw"
    Canvas->>Server: "Trigger refresh_all()"
    Server->>Browser: "Send updated frame"
```
Sources:
- `lib/matplotlib/backends/backend_webagg_core.py`
- `lib/matplotlib/backends/backend_webagg.py`
- `lib/matplotlib/backends/backend_nbagg.py`
- `lib/matplotlib/backends/web_backend/js/mpl.js`
- `lib/matplotlib/backends/web_backend/js/nbagg_mpl.js`

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/matplotlib/__init__.py](lib/matplotlib/__init__.py)
- [lib/matplotlib/mpl-data/matplotlibrc](lib/matplotlib/mpl-data/matplotlibrc)
- [lib/matplotlib/mpl-data/stylelib/classic.mplstyle](lib/matplotlib/mpl-data/stylelib/classic.mplstyle)
- [lib/matplotlib/rcsetup.py](lib/matplotlib/rcsetup.py)
- [lib/matplotlib/tests/test_cycles.py](lib/matplotlib/tests/test_cycles.py)
- [lib/matplotlib/tests/test_rcparams.py](lib/matplotlib/tests/test_rcparams.py)

</details>



## Purpose and Scope

Matplotlib's configuration architecture provides hierarchical control over plot appearance, behavior, backend selection, and runtime options. The system bridges user-facing configuration files, style sheets, and environment variables with core rendering and plotting components through validated dictionaries and runtime context managers. 

This page serves as a high-level overview of the configuration subsystem. For detailed technical specifications, refer to the child pages:
- [rcParams and Configuration Loading](#4.1) — rcParams system, `matplotlibrc` parsing, style sheets, and runtime modification.
- [Validation and Backend Selection](#4.2) — Parameter validation in `rcsetup`, backend resolution logic, and environment variables.
- [Utility Modules](#4.3) — `cbook` utilities, `mlab` numerical functions, `_api` deprecation machinery, docstring helpers, and typing stubs.

---

## Configuration Architecture Overview

The configuration system centers around global state dictionaries (`rcParams`, `rcParamsDefault`), configuration file locators, validation rules, and runtime context managers defined across `[lib/matplotlib/__init__.py]()` and `[lib/matplotlib/rcsetup.py]()`.

Title: Configuration System Architecture Bridge
```mermaid
graph TD
    subgraph "Natural Language Space"
        ConfigLoading["Configuration Loading & Files"]
        Validation["Type & Value Validation"]
        RuntimeControl["Runtime Contexts & Styles"]
    end
    
    subgraph "Code Entity Space"
        init["lib/matplotlib/__init__.py"]
        rcsetup["lib/matplotlib/rcsetup.py"]
        matplotlibrc["lib/matplotlib/mpl-data/matplotlibrc"]
        style["lib/matplotlib/style/core.py"]
    end
    
    ConfigLoading --> init
    ConfigLoading --> matplotlibrc
    Validation --> rcsetup
    RuntimeControl --> init
    RuntimeControl --> style
```
Sources: `[lib/matplotlib/__init__.py:110-135](), [lib/matplotlib/rcsetup.py:1-15]()`

---

## 4.1. rcParams and Configuration Loading

The configuration state is stored in the `RcParams` class (`[lib/matplotlib/__init__.py:664-829]()`), which extends `MutableMapping` to enforce validation upon assignment. Configuration is loaded from default templates, project-level `matplotlibrc` files, and user configuration directories (`[lib/matplotlib/__init__.py:580-658]()`).

Additionally, Matplotlib supports style sheets (stored in `lib/matplotlib/mpl-data/stylelib/` or user directories) which can be applied globally or temporarily via context managers to override default rc parameters.

For details, see [rcParams and Configuration Loading](#4.1).

Sources: `[lib/matplotlib/__init__.py:580-829]()`, `[lib/matplotlib/mpl-data/matplotlibrc:1-70]()`

---

## 4.2. Validation and Backend Selection

Every setting in `rcParams` is bound to a validator function located in `[lib/matplotlib/rcsetup.py]()`. Validators such as `validate_bool`, `validate_float`, `validate_color`, and `ValidateInStrings` guarantee type safety and valid bounds before parameters are committed.

Backend selection is handled during initialization, evaluating `MPLBACKEND` environment variables, explicit `matplotlib.use()` calls, and `rcParams['backend']` settings through a deferred sentinel mechanism (`[lib/matplotlib/rcsetup.py:270-279]()`).

Title: Configuration Loading and Validation Pipeline
```mermaid
graph LR
    File["matplotlib_fname()"] --> Parse["rc_params_from_file()"]
    Parse --> RcParams["RcParams"]
    RcParams --> Validate["rcsetup._validators"]
    Validate --> Apply["_set()"]
```
Sources: `[lib/matplotlib/__init__.py:616-778](), [lib/matplotlib/rcsetup.py:37-190]()`

For details, see [Validation and Backend Selection](#4.2).

Sources: `[lib/matplotlib/__init__.py:82-84](), [lib/matplotlib/rcsetup.py:37-210]()`

---

## 4.3. Utility Modules

Matplotlib includes shared internal utility modules that support the configuration system and general library operations. These include `cbook` for container and helper utilities, `mlab` for numerical functions, `_api` for versioning and deprecation warnings, and type stub files ensuring static analysis support.

For details, see [Utility Modules](#4.3).

Sources: `[lib/matplotlib/__init__.py:138-165]()`

---

# Page: rcParams and Configuration Loading

# rcParams and Configuration Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/api/sphinxext_roles.rst](doc/api/sphinxext_roles.rst)
- [lib/matplotlib/__init__.py](lib/matplotlib/__init__.py)
- [lib/matplotlib/_api/meson.build](lib/matplotlib/_api/meson.build)
- [lib/matplotlib/axes/meson.build](lib/matplotlib/axes/meson.build)
- [lib/matplotlib/backends/meson.build](lib/matplotlib/backends/meson.build)
- [lib/matplotlib/backends/qt_editor/meson.build](lib/matplotlib/backends/qt_editor/meson.build)
- [lib/matplotlib/backends/web_backend/meson.build](lib/matplotlib/backends/web_backend/meson.build)
- [lib/matplotlib/mpl-data/matplotlibrc](lib/matplotlib/mpl-data/matplotlibrc)
- [lib/matplotlib/mpl-data/stylelib/classic.mplstyle](lib/matplotlib/mpl-data/stylelib/classic.mplstyle)
- [lib/matplotlib/projections/meson.build](lib/matplotlib/projections/meson.build)
- [lib/matplotlib/rcsetup.py](lib/matplotlib/rcsetup.py)
- [lib/matplotlib/sphinxext/meson.build](lib/matplotlib/sphinxext/meson.build)
- [lib/matplotlib/sphinxext/roles.py](lib/matplotlib/sphinxext/roles.py)
- [lib/matplotlib/style/__init__.py](lib/matplotlib/style/__init__.py)
- [lib/matplotlib/style/__init__.pyi](lib/matplotlib/style/__init__.pyi)
- [lib/matplotlib/style/core.py](lib/matplotlib/style/core.py)
- [lib/matplotlib/style/meson.build](lib/matplotlib/style/meson.build)
- [lib/matplotlib/testing/jpl_units/meson.build](lib/matplotlib/testing/jpl_units/meson.build)
- [lib/matplotlib/tests/test_cycles.py](lib/matplotlib/tests/test_cycles.py)
- [lib/matplotlib/tests/test_rcparams.py](lib/matplotlib/tests/test_rcparams.py)
- [lib/matplotlib/tests/test_style.py](lib/matplotlib/tests/test_style.py)
- [lib/mpl_toolkits/axes_grid1/__init__.py](lib/mpl_toolkits/axes_grid1/__init__.py)
- [lib/mpl_toolkits/mplot3d/__init__.py](lib/mpl_toolkits/mplot3d/__init__.py)

</details>



## Purpose and Scope

The configuration system provides a centralized mechanism for controlling Matplotlib's default behavior through a validated, hierarchical settings system. This document covers the `RcParams` class, configuration file loading, validation infrastructure, runtime modification APIs, and style sheet integration. 

The configuration system affects all aspects of Matplotlib including figure appearance, backend selection, font properties, axis formatting, and rendering behavior. Settings are stored in a global `rcParams` dictionary [lib/matplotlib/__init__.py:71]() that is consulted throughout the codebase when default values are needed.

Sources: [lib/matplotlib/__init__.py:1-135](), [lib/matplotlib/rcsetup.py:1-15]()

## System Architecture

The configuration system consists of several interconnected components spanning configuration parsing, schema validation, global state instances, and runtime modification helpers.

```mermaid
graph TB
    subgraph "Configuration Sources"
        DefaultRC["lib/matplotlib/mpl-data/matplotlibrc"]
        UserRC["user_matplotlibrc"]
        EnvVars["environment_variables"]
    end
    
    subgraph "Core Components"
        RcParamsClass["matplotlib.RcParams"]
        Validators["matplotlib.rcsetup._validators"]
        ParserFunc["matplotlib._rc_params_in_file"]
    end
    
    subgraph "Global Instances"
        rcParamsDefault["matplotlib.rcParamsDefault"]
        rcParams["matplotlib.rcParams"]
        rcParamsOrig["matplotlib.rcParamsOrig"]
    end
    
    subgraph "Runtime APIs"
        rcFunc["matplotlib.rc"]
        rcContext["matplotlib.rc_context"]
        rcFile["matplotlib.rc_file"]
    end
    
    DefaultRC --> ParserFunc
    UserRC --> ParserFunc
    ParserFunc --> rcParamsDefault
    rcParamsDefault --> rcParams
    rcParams --> rcParamsOrig
    
    Validators --> RcParamsClass
    RcParamsClass --> rcParams
    
    rcFunc --> rcParams
    rcContext --> rcParams
    rcFile --> rcParams
    EnvVars --> rcParams
```
Sources: [lib/matplotlib/__init__.py:973-996](), [lib/matplotlib/rcsetup.py:926-1447]()

## RcParams Class

The `RcParams` class is a specialized dictionary that extends `MutableMapping` and `dict` to provide validated key-value storage for configuration parameters [lib/matplotlib/__init__.py:664-683]().

### Class Structure and Validation Flow

```mermaid
graph LR
    subgraph "Inheritance Space"
        MutableMapping["collections.abc.MutableMapping"]
        Dict["dict"]
        RcParams["matplotlib.RcParams"]
    end
    
    subgraph "Method Space"
        setitem["RcParams.__setitem__"]
        getitem["RcParams.__getitem__"]
        set_private["RcParams._set"]
        get_private["RcParams._get"]
        update_raw["RcParams._update_raw"]
    end
    
    subgraph "Validation Space"
        validate_dict["RcParams.validate"]
        ValidatorFunc["matplotlib.rcsetup validators"]
    end
    
    MutableMapping --> RcParams
    Dict --> RcParams
    RcParams --> setitem
    RcParams --> getitem
    RcParams --> set_private
    RcParams --> get_private
    RcParams --> update_raw
    
    validate_dict --> setitem
    ValidatorFunc --> validate_dict
```
Sources: [lib/matplotlib/__init__.py:664-742](), [lib/matplotlib/rcsetup.py:37-69]()

When a value is assigned via `rcParams[key] = value`, `RcParams.__setitem__` looks up the key in `rcsetup._validators` [lib/matplotlib/rcsetup.py:926-1447]() and executes the corresponding validator function, raising `ValueError` if validation fails [lib/matplotlib/tests/test_rcparams.py:103-108]().

### Private Access Methods

`RcParams` implements internal methods to bypass validation and lazy resolution logic:
- `_set(key, val)`: Directly sets a key without validation [lib/matplotlib/__init__.py:686]().
- `_get(key)`: Directly retrieves a key without triggering backend resolution [lib/matplotlib/__init__.py:694]().
- `_update_raw(other)`: Performs a bulk update bypassing per-key validation [lib/matplotlib/__init__.py:702]().

Sources: [lib/matplotlib/__init__.py:686-742]()

## Configuration File Hierarchy

Matplotlib loads configuration from multiple files in a strict precedence order, merging them into the active `rcParams`.

```mermaid
graph TB
    Start["matplotlib import"]
    
    subgraph "Loading Pipeline"
        ShippedRC["Load lib/matplotlib/mpl-data/matplotlibrc"]
        ParseDefaults["_rc_params_in_file()"]
        CreateDefault["Initialize rcParamsDefault"]
        CheckUser["matplotlib_fname() search"]
        OverlayUser["_rc_params_in_file(user_path)"]
        SaveOrig["Initialize rcParamsOrig"]
    end
    
    Start --> ShippedRC
    ShippedRC --> ParseDefaults
    ParseDefaults --> CreateDefault
    CreateDefault --> CheckUser
    CheckUser --> OverlayUser
    OverlayUser --> SaveOrig
```
Sources: [lib/matplotlib/__init__.py:616-658](), [lib/matplotlib/__init__.py:973-996]()

The configuration file search order implemented in `matplotlib_fname()` is:
1. `./matplotlibrc` (current working directory) [lib/matplotlib/__init__.py:616]()
2. `$MATPLOTLIBRC` environment variable path [lib/matplotlib/__init__.py:623]()
3. `$MPLCONFIGDIR/matplotlibrc` [lib/matplotlib/__init__.py:633]()
4. `{get_configdir()}/matplotlibrc` [lib/matplotlib/__init__.py:638]()
5. `{get_data_path()}/matplotlibrc` (fallback shipped default) [lib/matplotlib/__init__.py:649]()

Sources: [lib/matplotlib/__init__.py:616-658]()

## Validation System

Validation logic resides in `lib/matplotlib/rcsetup.py` [lib/matplotlib/rcsetup.py:1-15](). Each configuration key maps to a validator callable stored in `rcsetup._validators` [lib/matplotlib/rcsetup.py:926]().

### Validator Types and Wrappers

```mermaid
graph TB
    subgraph "Validation Functions"
        validate_bool["matplotlib.rcsetup.validate_bool"]
        validate_color["matplotlib.rcsetup.validate_color"]
        ValidateInStrings["matplotlib.rcsetup.ValidateInStrings"]
        validate_cycler["matplotlib.rcsetup.validate_cycler"]
    end
    
    subgraph "Validator Builders"
        listify["matplotlib.rcsetup._listify_validator"]
    end
    
    listify --> validate_color
    ValidatorsDict["rcsetup._validators"] --> validate_bool
    ValidatorsDict --> validate_color
    ValidatorsDict --> ValidateInStrings
    ValidatorsDict --> validate_cycler
```
Sources: [lib/matplotlib/rcsetup.py:37-189](), [lib/matplotlib/rcsetup.py:926-1447]()

- **`ValidateInStrings`**: Restricts parameters to a discrete set of strings, supporting case-insensitive checks [lib/matplotlib/rcsetup.py:42-74]().
- **`_listify_validator`**: Wraps scalar validators to accept comma-separated strings or iterable sequences [lib/matplotlib/rcsetup.py:126-162]().
- **`validate_cycler`**: Safely parses property cycles using `ast.parse()` to prevent arbitrary code execution [lib/matplotlib/rcsetup.py:530-580]().

Sources: [lib/matplotlib/rcsetup.py:37-891]()

## File Format and Parsing

Configuration files use an INI-style format parsed by `_rc_params_in_file()` [lib/matplotlib/__init__.py:865]().

### Syntax Rules
- Lines starting with `#` or `;` are treated as comments.
- Key-value pairs are separated by a colon (`:`) or equals sign (`=`) [lib/matplotlib/__init__.py:895]().
- String values may be enclosed in double quotes [lib/matplotlib/mpl-data/matplotlibrc:39]().

Sources: [lib/matplotlib/__init__.py:865-934](), [lib/matplotlib/mpl-data/matplotlibrc:1-42]()

## Runtime Configuration APIs

Modifications to settings at runtime are handled via public helper functions.

### Key Runtime Functions

| Function | Module Path | Purpose |
|----------|-------------|---------|
| `rc()` | `matplotlib.rc()` | Updates `rcParams` for a given group prefix [lib/matplotlib/__init__.py:1000]() |
| `rc_context()` | `matplotlib.rc_context()` | Context manager for temporary configuration scopes [lib/matplotlib/__init__.py:1083]() |
| `rcdefaults()` | `matplotlib.rcdefaults()` | Resets `rcParams` to `rcParamsDefault` [lib/matplotlib/__init__.py:1164]() |
| `rc_file()` | `matplotlib.rc_file()` | Loads configuration from an explicit file path [lib/matplotlib/__init__.py:1191]() |

Sources: [lib/matplotlib/__init__.py:998-1206]()

## Backend Selection and Sentinel

Backend resolution utilizes `_auto_backend_sentinel` to defer selection until the first plotting operation or explicit backend query [lib/matplotlib/__init__.py:770]().

```mermaid
graph TB
    subgraph "Backend Resolution State"
        Sentinel["_auto_backend_sentinel"]
        Check["rcParams['backend'] accessed"]
        SwitchBackend["pyplot.switch_backend()"]
        Resolve["Check MPLBACKEND -> GUI -> Agg"]
    end
    
    Sentinel --> Check
    Check --> SwitchBackend
    SwitchBackend --> Resolve
```
Sources: [lib/matplotlib/__init__.py:770-783](), [lib/matplotlib/rcsetup.py:270-279]()

The `backend_fallback` parameter determines whether Matplotlib falls back to `Agg` when a GUI backend fails to initialize [lib/matplotlib/mpl-data/matplotlibrc:103]().

Sources: [lib/matplotlib/__init__.py:770-783](), [lib/matplotlib/rcsetup.py:270-279]()

## Style Sheets Integration

The style package (`matplotlib.style`) provides an interface for applying preset configuration bundles via `style.use()` and `style.context()` [lib/matplotlib/style/__init__.py:46](). 

Certain parameters that affect core application state or backend setup are blacklisted from style files and ignored if specified [lib/matplotlib/style/__init__.py:35-40]():
- `backend`, `interactive`, `webagg.*`, `toolbar`, `timezone`, `figure.max_open_warning` [lib/matplotlib/style/__init__.py:35-40]()

Sources: [lib/matplotlib/style/__init__.py:35-146]()

---

# Page: Validation and Backend Selection

# Validation and Backend Selection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/matplotlib/__init__.py](lib/matplotlib/__init__.py)
- [lib/matplotlib/_enums.py](lib/matplotlib/_enums.py)
- [lib/matplotlib/_enums.pyi](lib/matplotlib/_enums.pyi)
- [lib/matplotlib/backend_tools.pyi](lib/matplotlib/backend_tools.pyi)
- [lib/matplotlib/backends/registry.py](lib/matplotlib/backends/registry.py)
- [lib/matplotlib/backends/registry.pyi](lib/matplotlib/backends/registry.pyi)
- [lib/matplotlib/dviread.pyi](lib/matplotlib/dviread.pyi)
- [lib/matplotlib/mpl-data/matplotlibrc](lib/matplotlib/mpl-data/matplotlibrc)
- [lib/matplotlib/mpl-data/stylelib/classic.mplstyle](lib/matplotlib/mpl-data/stylelib/classic.mplstyle)
- [lib/matplotlib/rcsetup.py](lib/matplotlib/rcsetup.py)
- [lib/matplotlib/tests/test_backend_nbagg.py](lib/matplotlib/tests/test_backend_nbagg.py)
- [lib/matplotlib/tests/test_backend_registry.py](lib/matplotlib/tests/test_backend_registry.py)
- [lib/matplotlib/tests/test_backend_template.py](lib/matplotlib/tests/test_backend_template.py)
- [lib/matplotlib/tests/test_backend_webagg.py](lib/matplotlib/tests/test_backend_webagg.py)
- [lib/matplotlib/tests/test_cycles.py](lib/matplotlib/tests/test_cycles.py)
- [lib/matplotlib/tests/test_determinism.py](lib/matplotlib/tests/test_determinism.py)
- [lib/matplotlib/tests/test_matplotlib.py](lib/matplotlib/tests/test_matplotlib.py)
- [lib/matplotlib/tests/test_rcparams.py](lib/matplotlib/tests/test_rcparams.py)
- [lib/matplotlib/tests/test_texmanager.py](lib/matplotlib/tests/test_texmanager.py)

</details>



This page documents matplotlib's parameter validation system and backend selection mechanism. It covers how configuration values in `rcParams` are validated through type-safe validators, and how matplotlib determines which rendering backend to use at initialization and runtime.

For information about the broader configuration system including file loading and context managers, see [rcParams and Configuration Loading](#4.1). For details on backend implementations themselves, see [Backend Architecture](#3.1).

---

## Purpose and Scope

The validation and backend selection system ensures that:
1. All configuration parameters stored in `rcParams` conform to expected types and value ranges
2. Invalid configuration values are rejected with clear error messages
3. A compatible rendering backend is automatically selected or explicitly configured
4. Backend selection respects environment variables, configuration files, and runtime calls

This system is implemented primarily in `lib/matplotlib/rcsetup.py` (validators) and `lib/matplotlib/__init__.py` (backend resolution).

Sources: [lib/matplotlib/__init__.py:1-128](), [lib/matplotlib/rcsetup.py:1-16](), [lib/matplotlib/mpl-data/matplotlibrc:1-85]()

---

## Parameter Validation Architecture

### Validator Pattern

Every parameter in `rcParams` has an associated validator function that converts and validates input values. Validators follow a consistent pattern:

```
validator(input_value) -> converted_value or raise ValueError
```

**Core Validator Types:**

| Validator Category | Example Function | Purpose |
|-------------------|-----------------|---------|
| Type validators | `validate_bool`, `validate_int`, `validate_float` | Convert to specific Python types |
| String validators | `ValidateInStrings` | Check against allowed string values |
| List validators | `_listify_validator` | Convert comma-separated strings to lists |
| Special validators | `validate_cycler`, `validate_backend` | Complex domain-specific validation |

Sources: [lib/matplotlib/rcsetup.py:42-244](), [lib/matplotlib/rcsetup.py:945-1639]()

### Validator Factory Pattern

```mermaid
graph TB
    Input["Input Value<br/>(str, int, etc)"]
    Factory["_make_type_validator(cls)<br/>Factory Function"]
    BaseValidator["validate_int/float/str<br/>Base Validators"]
    ListFactory["_listify_validator(scalar_validator)<br/>List Factory"]
    ListValidator["validate_intlist<br/>validate_floatlist"]
    
    Input --> BaseValidator
    Factory --> BaseValidator
    BaseValidator --> ListFactory
    ListFactory --> ListValidator
    ListValidator --> Output["Validated List"]
    BaseValidator --> ValidOutput["Validated Value"]
    
    Input2["Comma-separated<br/>string"] --> ListValidator
```

**Diagram: Validator Factory Pattern Creating Type-Safe Validators**

The validator factory creates reusable validation functions with consistent error handling. The `_make_type_validator` function creates validators that handle `None` values and type conversions uniformly.

Sources: [lib/matplotlib/rcsetup.py:213-244](), [lib/matplotlib/rcsetup.py:125-163]()

### ValidateInStrings Class

For parameters with enumerated string values, the `ValidateInStrings` class provides case-insensitive validation:

```mermaid
graph LR
    Input["Input String"]
    Normalize["Case Normalization<br/>(if ignorecase=True)"]
    Lookup["Dictionary Lookup<br/>self.valid"]
    Valid["Return Canonical Value"]
    Invalid["Raise ValueError"]
    
    Input --> Normalize
    Normalize --> Lookup
    Lookup -->|Found| Valid
    Lookup -->|Not Found| Invalid
```

**Diagram: ValidateInStrings String Enumeration Validation**

Example usage:
- `validate_fillstyle = ValidateInStrings('markers.fillstyle', ['full', 'left', 'right', ...])`
- `_validate_toolbar = ValidateInStrings('toolbar', ['None', 'toolbar2', 'toolmanager'])`

Sources: [lib/matplotlib/rcsetup.py:42-104](), [lib/matplotlib/rcsetup.py:567-568]()

---

## RcParams Validation Integration

### RcParams.__setitem__ Validation Flow

```mermaid
flowchart TD
    SetItem["RcParams.__setitem__(key, val)"]
    CheckBackend{"key == 'backend'<br/>AND<br/>val == sentinel?"}
    GetValidator["_api.check_getitem<br/>(self.validate, key)"]
    RunValidator["validator(val)"]
    ValidatorFail["ValueError"]
    Set["self._set(key, cval)"]
    Return["Return"]
    
    SetItem --> CheckBackend
    CheckBackend -->|Yes| Return
    CheckBackend -->|No| GetValidator
    GetValidator -->|Key Not Found| ValidatorFail
    GetValidator -->|Found| RunValidator
    RunValidator -->|Invalid| ValidatorFail
    RunValidator -->|Valid| Set
    Set --> Return
```

**Diagram: RcParams Validation on Assignment**

The validation occurs at assignment time through `RcParams.__setitem__`. Every assignment to `rcParams` triggers:

1. Special handling for the `backend` parameter if it's the sentinel value
2. Lookup of the appropriate validator in `rcsetup._validators` 
3. Execution of the validator with error enhancement
4. Storage of the validated value via `_set()`

Sources: [lib/matplotlib/__init__.py:746-758](), [lib/matplotlib/__init__.py:676-694]()

### Validator Registry

The complete validator mapping is defined in `rcsetup._validators`:

```python
_validators = {
    'backend': validate_backend,
    'figure.figsize': _listify_validator(validate_float, n=2),
    'lines.linewidth': validate_float,
    'lines.linestyle': _validate_linestyle,
    'axes.prop_cycle': validate_cycler,
    'text.usetex': validate_bool,
    # ... 300+ more validators
}
```

Sources: [lib/matplotlib/rcsetup.py:945-1639]()

---

## Backend Selection Logic

### Backend Auto-Selection Sentinel

Matplotlib uses a special sentinel object `_auto_backend_sentinel` to distinguish between "no backend specified" and an explicitly set backend:

```python
_auto_backend_sentinel = object()  # rcsetup.py
```

When `rcParams['backend']` equals this sentinel, matplotlib performs automatic backend selection on first use.

Sources: [lib/matplotlib/rcsetup.py:306](), [lib/matplotlib/__init__.py:734-744]()

### Backend Resolution Process

```mermaid
flowchart TD
    Start["RcParams.__getitem__('backend')"]
    CheckGlobal{"Is this the global<br/>rcParams instance?"}
    CheckSentinel{"val == _auto_<br/>backend_sentinel?"}
    TriggerResolution["pyplot.switch_backend<br/>(_auto_backend_sentinel)"]
    ReturnBackend["Return backend string"]
    
    Start --> CheckGlobal
    CheckGlobal -->|No| ReturnBackend
    CheckGlobal -->|Yes| CheckSentinel
    CheckSentinel -->|No| ReturnBackend
    CheckSentinel -->|Yes| TriggerResolution
    TriggerResolution --> ReturnBackend
    
    style TriggerResolution fill:#f9f9f9
```

**Diagram: Backend Lazy Resolution in RcParams.__getitem__**

The actual backend resolution is deferred until first access via lazy evaluation. This allows environment variables and configuration files to be fully processed before selecting a backend.

Sources: [lib/matplotlib/__init__.py:760-768](), [lib/matplotlib/__init__.py:770-773]()

### Backend Validation

```mermaid
graph TD
    Input["Backend String or Sentinel"]
    CheckSentinel{"val == _auto_<br/>backend_sentinel?"}
    CheckValid["backend_registry.<br/>is_valid_backend(s)"]
    AcceptSentinel["Accept (return s)"]
    AcceptValid["Accept (return s)"]
    Reject["ValueError with<br/>backend_registry.list_all()"]
    
    Input --> CheckSentinel
    CheckSentinel -->|Yes| AcceptSentinel
    CheckSentinel -->|No| CheckValid
    CheckValid -->|Valid| AcceptValid
    CheckValid -->|Invalid| Reject
```

**Diagram: validate_backend Function Decision Tree**

The `validate_backend` function accepts either the sentinel or any backend name registered in `backend_registry`:

**Backend Registry Sources:**

| Backend Type | Examples | Module |
|-------------|----------|---------|
| GUI Backends | `QtAgg`, `TkAgg`, `GTK3Agg`, `WxAgg`, `MacOSX` | `matplotlib.backends` |
| File Backends | `Agg`, `PS`, `PDF`, `SVG`, `Cairo` | `matplotlib.backends` |
| Custom Backends | `module://my.backend` | User-provided |

Sources: [lib/matplotlib/rcsetup.py:309-316](), [lib/matplotlib/backends/registry.py:15-62]()

---

## Backend Selection Sources

### Selection Priority Order

```mermaid
flowchart TD
    Start["matplotlib import"]
    LoadDefaults["Load matplotlibrc<br/>defaults"]
    CheckEnv{"MPLBACKEND<br/>environment<br/>variable set?"}
    UseEnv["Use MPLBACKEND"]
    CheckUserRC{"User matplotlibrc<br/>has backend line?"}
    UseUserRC["Use user config<br/>backend value"]
    CheckDefaultRC{"Default matplotlibrc<br/>has backend?"}
    UseDefault["Use default<br/>backend value"]
    UseSentinel["Use _auto_backend_sentinel"]
    Store["Store in rcParams['backend']"]
    
    Start --> LoadDefaults
    LoadDefaults --> CheckEnv
    CheckEnv -->|Yes| UseEnv
    CheckEnv -->|No| CheckUserRC
    CheckUserRC -->|Yes| UseUserRC
    CheckUserRC -->|No| CheckDefaultRC
    CheckDefaultRC -->|Yes| UseDefault
    CheckDefaultRC -->|No| UseSentinel
    
    UseEnv --> Store
    UseUserRC --> Store
    UseDefault --> Store
    UseSentinel --> Store
```

**Diagram: Backend Configuration Priority at Initialization**

Backend selection priority (highest to lowest):

1. **Environment Variable:** `MPLBACKEND` - checked during import
2. **User Config File:** `~/.config/matplotlib/matplotlibrc` (or `MPLCONFIGDIR`)
3. **Default Config:** `lib/matplotlib/mpl-data/matplotlibrc` (typically commented out)
4. **Automatic Selection:** `_auto_backend_sentinel` triggers auto-detection

Sources: [lib/matplotlib/__init__.py:963-974](), [lib/matplotlib/__init__.py:616-658]()

### Environment Variables

| Variable | Purpose | Example | Impact |
|----------|---------|---------|--------|
| `MPLBACKEND` | Force specific backend | `export MPLBACKEND=Qt5Agg` | Overrides all config files |
| `MPLCONFIGDIR` | Set config directory | `export MPLCONFIGDIR=/tmp/mpl` | Changes location of user config |
| `_MPLHIDEEXECUTABLES` | Hide external tools | `export _MPLHIDEEXECUTABLES=gs,inkscape` | For testing/debugging |

The environment variable check occurs during initialization when loading configuration files. If `MPLBACKEND` is set, it takes precedence over all file-based configuration.

Sources: [lib/matplotlib/__init__.py:80-94](), [lib/matplotlib/__init__.py:963-986]()

---

## Runtime Backend Management

### The use() Function

The `matplotlib.use()` function allows setting the backend before the first figure is created:

```mermaid
flowchart TD
    Call["matplotlib.use(backend)"]
    CheckPyplot{"pyplot imported<br/>and figures exist?"}
    RaiseError["Raise ImportError:<br/>'Cannot switch backend'"]
    Validate["validate_backend(backend)"]
    Store["rcParams['backend'] = backend"]
    Success["Return"]
    
    Call --> CheckPyplot
    CheckPyplot -->|Yes| RaiseError
    CheckPyplot -->|No| Validate
    Validate --> Store
    Store --> Success
```

**Diagram: matplotlib.use() Backend Switching Logic**

**Key Constraints:**

1. **Must be called early:** Before importing `matplotlib.pyplot` or creating figures
2. **Cannot switch after figures exist:** Raises `ImportError` if pyplot already has state
3. **Validates backend name:** Uses `validate_backend()` to ensure backend exists

Sources: [lib/matplotlib/__init__.py:1031-1076]()

### Backend State Tracking

```mermaid
graph LR
    subgraph "RcParams State"
        BackendParam["rcParams['backend']"]
        Sentinel["_auto_backend_sentinel"]
    end
    
    subgraph "Pyplot State"
        BackendMod["pyplot._backend_mod"]
        NoBackend["None"]
        LoadedBackend["Backend Module"]
    end
    
    BackendParam -->|"Initially"| Sentinel
    BackendMod -->|"Initially"| NoBackend
    Sentinel -->|"First pyplot access"| BackendParam
    NoBackend -->|"First pyplot access"| LoadedBackend
```

**Diagram: Backend State Before and After Initialization**

The system tracks two states:
- `rcParams['backend']`: The configured backend name (or sentinel)
- `pyplot._backend_mod`: The actually loaded backend module (or `None`)

Once `pyplot._backend_mod` is set to a module, the backend cannot be changed.

Sources: [lib/matplotlib/__init__.py:760-768](), [lib/matplotlib/__init__.py:1031-1076]()

---

## Validator Implementation Examples

### Simple Type Validators

```python
validate_string = _make_type_validator(str)
validate_int = _make_type_validator(int)
validate_float = _make_type_validator(float)
validate_float_or_None = _make_type_validator(float, allow_none=True)

# Usage in _validators dict:
_validators = {
    'lines.linewidth': validate_float,
    'lines.markersize': validate_float,
    'figure.dpi': validate_float,
}
```

Sources: [lib/matplotlib/rcsetup.py:247-257]()

### Complex Validators

**Cycler Validation** - Validates property cycles with security checks:

```python
def validate_cycler(s):
    if isinstance(s, str):
        # Parse string safely - only 'cycler' function allowed
        _DunderChecker().visit(ast.parse(s))  # Prevent __dunder__ access
        s = eval(s, {'cycler': cycler, '__builtins__': {}})
    
    # Validate all properties in the cycler
    for key, vals in s.by_key().items():
        _prop_validators[key](vals)
    
    return s
```

This validator demonstrates security considerations - it evaluates user strings but restricts the namespace to prevent code injection.

Sources: [lib/matplotlib/rcsetup.py:870-926](), [lib/matplotlib/rcsetup.py:818-823]()

### List Validators

The `_listify_validator` factory creates validators that convert comma-separated strings to validated lists:

```python
validate_intlist = _listify_validator(validate_int, n=2)  # Exactly 2 ints
validate_floatlist = _listify_validator(validate_float)   # Any number of floats

# Accepts: "1, 2, 3" or [1, 2, 3] or (1, 2, 3)
# Returns: [1, 2, 3]
```

Sources: [lib/matplotlib/rcsetup.py:125-163](), [lib/matplotlib/rcsetup.py:253-256]()

---

## Validation and Backend Testing

### Test Coverage

The validation system is extensively tested in `test_rcparams.py`:

**Key Test Areas:**

| Test Category | Tests | Coverage |
|--------------|-------|----------|
| Validator functions | `test_validator_valid`, `test_validator_invalid` | All validator types |
| Backend validation | `validate_backend` tests | Valid/invalid backend names |
| Cycler security | Dunder prevention tests | Code injection prevention |
| RcParams behavior | `test_rcparams_update`, `test_RcParams_class` | Assignment validation |

Sources: [lib/matplotlib/tests/test_rcparams.py:1-210]()

---

## Configuration Initialization Flow

### Complete Initialization Sequence

```mermaid
sequenceDiagram
    participant Import as "import matplotlib"
    participant Init as "__init__.py"
    participant RcSetup as "rcsetup.py"
    participant Config as "Configuration Files"
    participant RcParams as "rcParams (global)"
    
    Import->>Init: Module import
    Init->>Config: Load default matplotlibrc
    Config-->>Init: Default values (dict)
    Init->>RcSetup: Get _validators
    RcSetup-->>Init: Validator functions
    Init->>RcParams: Create rcParamsDefault
    Note over RcParams: Validate each default value
    Init->>Config: Load user matplotlibrc
    Config-->>Init: User overrides (dict)
    Init->>RcParams: Create rcParams
    Note over RcParams: Merge defaults + user<br/>Validate on assignment
    Init->>RcParams: _ensure_has_backend()
    Note over RcParams: Set backend to sentinel<br/>if not specified
    Init-->>Import: Ready for use
```

**Diagram: Complete rcParams Initialization with Validation**

The initialization performs:

1. Load default `matplotlibrc` from `mpl-data/` directory
2. Apply `_hardcoded_defaults` for values not in the file
3. Ensure backend entry exists (using sentinel if needed)
4. Load user `matplotlibrc` from config directory
5. Create global `rcParams` by merging and validating all values

Each assignment triggers the validator from `rcsetup._validators`.

Sources: [lib/matplotlib/__init__.py:963-986](), [lib/matplotlib/__init__.py:855-961](), [lib/matplotlib/__init__.py:734-744]()

---

## Key Code Entities Reference

### Primary Classes and Functions

| Entity | Location | Purpose |
|--------|----------|---------|
| `RcParams` | [lib/matplotlib/__init__.py:661-819]() | Dict-like config store with validation |
| `validate_backend` | [lib/matplotlib/rcsetup.py:309-316]() | Backend name validator |
| `ValidateInStrings` | [lib/matplotlib/rcsetup.py:42-104]() | Enumerated string validator class |
| `_make_type_validator` | [lib/matplotlib/rcsetup.py:213-244]() | Factory for type validators |
| `_listify_validator` | [lib/matplotlib/rcsetup.py:125-163]() | Factory for list validators |
| `matplotlib.use()` | [lib/matplotlib/__init__.py:1031-1076]() | Runtime backend selection |
| `_auto_backend_sentinel` | [lib/matplotlib/rcsetup.py:306]() | Marker for automatic backend |
| `_validators` | [lib/matplotlib/rcsetup.py:945-1639]() | Complete validator mapping |

### Configuration Constants

| Constant | Location | Value/Purpose |
|----------|----------|---------------|
| `_auto_backend_sentinel` | [lib/matplotlib/rcsetup.py:306]() | `object()` - triggers auto-selection |
| `rcParamsDefault` | [lib/matplotlib/__init__.py:963-969]() | Default values from matplotlibrc |
| `rcParams` | [lib/matplotlib/__init__.py:971-974]() | Global configuration instance |
| `rcParamsOrig` | [lib/matplotlib/__init__.py:974]() | Copy of initial rcParams |

Sources: [lib/matplotlib/__init__.py:661-986](), [lib/matplotlib/rcsetup.py:1-1639]()

---

# Page: Utility Modules

# Utility Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ci/mypy-stubtest-allowlist.txt](ci/mypy-stubtest-allowlist.txt)
- [doc/api/next_api_changes/behavior/text_set_font_partial_update.rst](doc/api/next_api_changes/behavior/text_set_font_partial_update.rst)
- [doc/api/next_api_changes/deprecations/31788-AL.rst](doc/api/next_api_changes/deprecations/31788-AL.rst)
- [doc/api/typing_api.rst](doc/api/typing_api.rst)
- [doc/release/next_whats_new/engformatter_locale.rst](doc/release/next_whats_new/engformatter_locale.rst)
- [galleries/examples/shapes_and_collections/ellipse_arrow.py](galleries/examples/shapes_and_collections/ellipse_arrow.py)
- [galleries/users_explain/artists/artist_intro.rst](galleries/users_explain/artists/artist_intro.rst)
- [lib/matplotlib/__init__.pyi](lib/matplotlib/__init__.pyi)
- [lib/matplotlib/_api/__init__.py](lib/matplotlib/_api/__init__.py)
- [lib/matplotlib/_api/__init__.pyi](lib/matplotlib/_api/__init__.pyi)
- [lib/matplotlib/_api/deprecation.py](lib/matplotlib/_api/deprecation.py)
- [lib/matplotlib/_api/deprecation.pyi](lib/matplotlib/_api/deprecation.pyi)
- [lib/matplotlib/_docstring.py](lib/matplotlib/_docstring.py)
- [lib/matplotlib/_docstring.pyi](lib/matplotlib/_docstring.pyi)
- [lib/matplotlib/artist.pyi](lib/matplotlib/artist.pyi)
- [lib/matplotlib/axes/__init__.pyi](lib/matplotlib/axes/__init__.pyi)
- [lib/matplotlib/axes/_axes.pyi](lib/matplotlib/axes/_axes.pyi)
- [lib/matplotlib/axes/_base.pyi](lib/matplotlib/axes/_base.pyi)
- [lib/matplotlib/axis.pyi](lib/matplotlib/axis.pyi)
- [lib/matplotlib/backend_bases.pyi](lib/matplotlib/backend_bases.pyi)
- [lib/matplotlib/backends/backend_pdf.pyi](lib/matplotlib/backends/backend_pdf.pyi)
- [lib/matplotlib/cbook.py](lib/matplotlib/cbook.py)
- [lib/matplotlib/cbook.pyi](lib/matplotlib/cbook.pyi)
- [lib/matplotlib/cm.pyi](lib/matplotlib/cm.pyi)
- [lib/matplotlib/collections.pyi](lib/matplotlib/collections.pyi)
- [lib/matplotlib/colorbar.pyi](lib/matplotlib/colorbar.pyi)
- [lib/matplotlib/figure.pyi](lib/matplotlib/figure.pyi)
- [lib/matplotlib/legend.pyi](lib/matplotlib/legend.pyi)
- [lib/matplotlib/lines.pyi](lib/matplotlib/lines.pyi)
- [lib/matplotlib/mathtext.pyi](lib/matplotlib/mathtext.pyi)
- [lib/matplotlib/mlab.py](lib/matplotlib/mlab.py)
- [lib/matplotlib/offsetbox.pyi](lib/matplotlib/offsetbox.pyi)
- [lib/matplotlib/patches.pyi](lib/matplotlib/patches.pyi)
- [lib/matplotlib/patheffects.pyi](lib/matplotlib/patheffects.pyi)
- [lib/matplotlib/projections/polar.pyi](lib/matplotlib/projections/polar.pyi)
- [lib/matplotlib/pylab.py](lib/matplotlib/pylab.py)
- [lib/matplotlib/rcsetup.pyi](lib/matplotlib/rcsetup.pyi)
- [lib/matplotlib/sankey.pyi](lib/matplotlib/sankey.pyi)
- [lib/matplotlib/spines.pyi](lib/matplotlib/spines.pyi)
- [lib/matplotlib/table.pyi](lib/matplotlib/table.pyi)
- [lib/matplotlib/testing/widgets.py](lib/matplotlib/testing/widgets.py)
- [lib/matplotlib/tests/baseline_images/test_widgets/check_radio_buttons.png](lib/matplotlib/tests/baseline_images/test_widgets/check_radio_buttons.png)
- [lib/matplotlib/tests/test_api.py](lib/matplotlib/tests/test_api.py)
- [lib/matplotlib/tests/test_cbook.py](lib/matplotlib/tests/test_cbook.py)
- [lib/matplotlib/tests/test_mlab.py](lib/matplotlib/tests/test_mlab.py)
- [lib/matplotlib/tests/test_typing.py](lib/matplotlib/tests/test_typing.py)
- [lib/matplotlib/tests/test_widgets.py](lib/matplotlib/tests/test_widgets.py)
- [lib/matplotlib/text.pyi](lib/matplotlib/text.pyi)
- [lib/matplotlib/textpath.pyi](lib/matplotlib/textpath.pyi)
- [lib/matplotlib/ticker.pyi](lib/matplotlib/ticker.pyi)
- [lib/matplotlib/transforms.pyi](lib/matplotlib/transforms.pyi)
- [lib/matplotlib/tri/_tricontour.py](lib/matplotlib/tri/_tricontour.py)
- [lib/matplotlib/typing.py](lib/matplotlib/typing.py)
- [lib/matplotlib/widgets.py](lib/matplotlib/widgets.py)
- [lib/matplotlib/widgets.pyi](lib/matplotlib/widgets.pyi)

</details>



This page documents the core utility modules that provide foundational support infrastructure for Matplotlib. These modules include general-purpose utilities in `cbook`, numerical/spectral functions in `mlab`, API management and deprecation machinery in `_api`, docstring interpolation helpers in `_docstring`, and type stubs/typing declarations in `typing.py`.

For information about the configuration system that uses these utilities, see [rcParams and Configuration Loading](#4.1) (rcParams and Configuration Loading) and [Validation and Backend Selection](#4.2) (Validation and Backend Selection). For data processing pipelines, see [Data Visualization Components](#5) (Data Visualization Components).

---

## cbook: General Utility Module

The `matplotlib.cbook` module provides a collection of utility functions and classes originally inspired by the Python Cookbook. It serves as Matplotlib's general-purpose utility library, providing infrastructure for callbacks, file handling, data manipulation, and various convenience functions.

Sources: [lib/matplotlib/cbook.py:1-626]()

### CallbackRegistry System

`CallbackRegistry` is a signal-callback management system that handles event registration, processing, blocking, and disconnection. It uses weak references to prevent memory leaks from dangling callbacks.

```mermaid
graph TB
    subgraph "CallbackRegistryStructure"
        CR[CallbackRegistry]
        CALLBACKS["callbacks dict<br/>{signal: {cid: weakref}}"]
        FUNCMAP["_func_cid_map<br/>_UnhashDict"]
        CIDGEN["_cid_gen<br/>itertools.count()"]
    end
    
    subgraph "UsagePattern"
        CONNECT["connect(signal, func)<br/>Returns: cid"]
        DISCONNECT["disconnect(cid)"]
        PROCESS["process(signal, *args)"]
        BLOCKED["blocked(signal=None)<br/>Context manager"]
    end
    
    subgraph "MemoryManagement"
        WEAKREF["WeakMethod/StrongRef"]
        CALLBACK["User callback function"]
        AUTO["Automatic cleanup<br/>when callback dies"]
    end
    
    CR --> CALLBACKS
    CR --> FUNCMAP
    CR --> CIDGEN
    
    CONNECT --> CR
    DISCONNECT --> CR
    PROCESS --> CR
    BLOCKED --> CR
    
    CALLBACKS --> WEAKREF
    WEAKREF -.weak reference.-> CALLBACK
    CALLBACK -.deleted.-> AUTO
    AUTO --> CALLBACKS
```

**Core classes and methods:**
- `CallbackRegistry`: Main registry class [lib/matplotlib/cbook.py:202-398]()
- `connect(signal, func)`: Register a callback [lib/matplotlib/cbook.py:297-307]()
- `disconnect(cid)`: Remove a callback [lib/matplotlib/cbook.py:334-350]()
- `process(s, *args, **kwargs)`: Execute all callbacks for a signal [lib/matplotlib/cbook.py:352-372]()
- `blocked(signal=None)`: Context manager to temporarily block signals [lib/matplotlib/cbook.py:374-397]()

**Memory management helpers:**
- `_weak_or_strong_ref(func, callback)`: Creates weak reference when possible [lib/matplotlib/cbook.py:137-144]()
- `_StrongRef`: Wrapper for non-weakreferenceable objects [lib/matplotlib/cbook.py:119-134]()
- `_UnhashDict`: Dict-like class supporting unhashable keys [lib/matplotlib/cbook.py:147-200]()

Sources: [lib/matplotlib/cbook.py:119-398]()

### File Handling Utilities

The cbook module provides utilities for working with files and file-like objects, including compression support and path handling.

| Function | Purpose | Location |
|----------|---------|----------|
| `to_filehandle(fname, flag, return_opened, encoding)` | Convert path to file handle or pass through file-like objects | [lib/matplotlib/cbook.py:510-559]() |
| `open_file_cm(path_or_file, mode, encoding)` | Context manager for file handling | [lib/matplotlib/cbook.py:562-565]() |
| `is_writable_file_like(obj)` | Check if object has a write method | [lib/matplotlib/cbook.py:492-494]() |
| `file_requires_unicode(x)` | Test if file requires Unicode writes | [lib/matplotlib/cbook.py:497-507]() |
| `get_sample_data(fname, asfileobj)` | Return sample data file from mpl-data | [lib/matplotlib/cbook.py:573-598]() |
| `_get_data_path(*args)` | Get path to matplotlib resource files | [lib/matplotlib/cbook.py:601-607]() |

**Supported compression formats:**
- `.gz` files via `gzip.open()`
- `.bz2` files via `bz2.BZ2File()`
- Automatic detection based on file extension

Sources: [lib/matplotlib/cbook.py:492-607]()

### Data Manipulation Utilities

```mermaid
graph LR
    subgraph "DataProcessingFunctions"
        FLATTEN["flatten(seq, scalarp)<br/>Generator for nested containers"]
        BOXPLOT["boxplot_stats(X)<br/>Statistical summary"]
        DELETE["delete_masked_points(*args)<br/>Remove NaN/masked values"]
        STRIP["strip_math(s)<br/>Remove LaTeX formatting"]
    end
    
    subgraph "HelperClasses"
        SILENT["silent_list<br/>Short repr for artist lists"]
        EXCINFO["_ExceptionInfo<br/>Exception storage without traceback"]
    end
    
    subgraph "InspectionFunctions"
        SCALAR["is_scalar_or_string(val)"]
        WRITABLE["is_writable_file_like(obj)"]
    end
```

**Key functions:**

- **`flatten(seq, scalarp=is_scalar_or_string)`**: Recursive generator that flattens nested containers [lib/matplotlib/cbook.py:610-635]()
  
- **`boxplot_stats(X, whis=1.5, bootstrap=None, labels=None, autorange=False)`**: Compute statistics for boxplot visualization [lib/matplotlib/cbook.py:1282-1459]()
  - Returns median, quartiles, whiskers, and outliers
  - Supports bootstrap confidence intervals
  - Configurable whisker calculation

- **`delete_masked_points(*args)`**: Remove NaN and masked values from multiple arrays consistently [lib/matplotlib/cbook.py:1462-1514]()
  - Handles masked arrays, datetime objects, and RGBA arrays
  - Maintains alignment across multiple input arrays

- **`strip_math(s)`**: Remove LaTeX formatting from mathtext strings [lib/matplotlib/cbook.py:449-469]()
  - Removes dollar signs and common LaTeX commands
  - Used for generating plain text from formatted strings

Sources: [lib/matplotlib/cbook.py:400-469](), [lib/matplotlib/cbook.py:610-635](), [lib/matplotlib/cbook.py:1282-1514]()

### Runtime Environment Detection

The cbook module includes utilities for detecting the running interactive framework, which affects exception handling and display behavior.

```mermaid
graph TD
    DETECT["_get_running_interactive_framework()"]
    
    QT["Check Qt<br/>QApplication.instance()"]
    GTK["Check GTK<br/>Gtk.main_level()"]
    WX["Check wx<br/>wx.GetApp()"]
    TK["Check Tkinter<br/>mainloop in frames"]
    MAC["Check macOS<br/>event_loop_is_running()"]
    HEADLESS["Check display<br/>display_is_valid()"]
    
    DETECT --> QT
    DETECT --> GTK
    DETECT --> WX
    DETECT --> TK
    DETECT --> MAC
    DETECT --> HEADLESS
    
    QT -->|"instance exists"| RET_QT["return 'qt'"]
    GTK -->|"main_level > 0"| RET_GTK["return 'gtk3/gtk4'"]
    WX -->|"GetApp() truthy"| RET_WX["return 'wx'"]
    TK -->|"mainloop in stack"| RET_TK["return 'tk'"]
    MAC -->|"loop running"| RET_MAC["return 'macosx'"]
    HEADLESS -->|"no display"| RET_HEAD["return 'headless'"]
    HEADLESS -->|"display valid"| RET_NONE["return None"]
```

**Functions:**
- `_get_running_interactive_framework()`: Detect current GUI framework [lib/matplotlib/cbook.py:62-109]()
- `_exception_printer(exc)`: Default exception handler respecting interactive state [lib/matplotlib/cbook.py:112-116]()

Sources: [lib/matplotlib/cbook.py:62-116]()

---

## mlab: Numerical Functions Module

The `matplotlib.mlab` module provides numerical Python functions for MATLAB compatibility, focusing on spectral computations and signal processing. Most numerical functionality has migrated to NumPy/SciPy, leaving primarily spectral analysis functions.

Sources: [lib/matplotlib/mlab.py:1-48]()

### Spectral Analysis Functions

The mlab module implements Welch's method for spectral density estimation, breaking signals into overlapping segments and averaging their periodograms.

```mermaid
graph TB
    subgraph "MainSpectralFunctions"
        PSD["psd(x, NFFT, Fs, ...)<br/>Power spectral density"]
        CSD["csd(x, y, NFFT, Fs, ...)<br/>Cross spectral density"]
        SPECGRAM["specgram(x, NFFT, Fs, ...)<br/>Spectrogram over time"]
        COHERE["cohere(x, y, ...)<br/>Coherence function"]
    end
    
    subgraph "SingleSpectrumFunctions"
        COMPLEX["complex_spectrum(x, ...)<br/>Complex frequency spectrum"]
        MAGNITUDE["magnitude_spectrum(x, ...)<br/>Magnitude spectrum"]
        ANGLE["angle_spectrum(x, ...)<br/>Angle spectrum"]
        PHASE["phase_spectrum(x, ...)<br/>Phase spectrum (unwrapped)"]
    end
    
    subgraph "CoreHelper"
        HELPER["_spectral_helper(x, y, NFFT, Fs, ...)<br/>Common spectral computation logic"]
    end
    
    PSD --> HELPER
    CSD --> HELPER
    SPECGRAM --> HELPER
    COHERE --> CSD
    COHERE --> PSD
    
    COMPLEX -.via.-> HELPER
    MAGNITUDE -.via.-> HELPER
    ANGLE -.via.-> HELPER
    PHASE -.via.-> HELPER
```

**Main spectral functions:**

1. **`psd(x, NFFT=None, Fs=None, ...)`**: Power spectral density using Welch's method [lib/matplotlib/mlab.py:480-532]()
   - Divides signal into overlapping segments
   - Applies window and detrending to each segment
   - Averages squared FFT magnitudes
   - Returns: `(Pxx, freqs)`

2. **`csd(x, y, NFFT=None, Fs=None, ...)`**: Cross spectral density [lib/matplotlib/mlab.py:536-596]()
   - Computes product of FFTs from x and y
   - Returns: `(Pxy, freqs)`

3. **`specgram(x, NFFT=None, Fs=None, ...)`**: Spectrogram (spectrum over time segments) [lib/matplotlib/mlab.py:656-735]()
   - Default overlap: 128 samples (vs. 0 for psd)
   - Returns: `(spectrum, freqs, t)` - 2D array of periodograms

4. **`cohere(x, y, ...)`**: Coherence function [lib/matplotlib/mlab.py:739-830]()
   - Computes `|Pxy|²/(Pxx*Pyy)` - normalized cross spectral density
   - Returns: `(Cxy, freqs)`

**Single spectrum functions:**
- `complex_spectrum(x, Fs, window, pad_to, sides)`: Complex-valued frequency spectrum [lib/matplotlib/mlab.py:637]()
- `magnitude_spectrum(x, ...)`: Magnitude spectrum [lib/matplotlib/mlab.py:641]()
- `angle_spectrum(x, ...)`: Angle (wrapped phase) spectrum [lib/matplotlib/mlab.py:645]()
- `phase_spectrum(x, ...)`: Phase spectrum (unwrapped angle) [lib/matplotlib/mlab.py:649]()

Sources: [lib/matplotlib/mlab.py:223-830]()

### Spectral Helper Pipeline

The `_spectral_helper()` function implements the common spectral computation pipeline used by all spectral functions.

```mermaid
graph TD
    INPUT["Input signal x, y<br/>Parameters: NFFT, Fs, noverlap, etc."]
    
    STRIDE["Stride into overlapping segments<br/>_stride_windows() or sliding_window_view()"]
    
    DETREND["Apply detrending<br/>detrend(result, detrend_func, axis=0)"]
    
    WINDOW["Apply window function<br/>result * window.reshape((-1, 1))"]
    
    FFT["Compute FFT<br/>np.fft.fft(result, n=pad_to, axis=0)"]
    
    COMPUTE["Compute mode-specific values<br/>psd: |FFT|²<br/>magnitude: |FFT|/sum(window)<br/>angle/phase: angle(FFT)<br/>complex: FFT/sum(window)"]
    
    SCALE["Scale results<br/>- Apply scaling_factor for onesided<br/>- Scale by Fs if scale_by_freq<br/>- Scale by window norm"]
    
    OUTPUT["Return (result, freqs, t)"]
    
    INPUT --> STRIDE
    STRIDE --> DETREND
    DETREND --> WINDOW
    WINDOW --> FFT
    FFT --> COMPUTE
    COMPUTE --> SCALE
    SCALE --> OUTPUT
```

**Key parameters:**
- `NFFT`: Number of data points per FFT segment
- `Fs`: Sampling frequency (default: 2)
- `noverlap`: Number of overlapping samples between segments
- `pad_to`: Zero-pad FFT to this length
- `sides`: 'onesided' (default for real data) or 'twosided'
- `scale_by_freq`: Scale density by frequency (default: True for psd)
- `mode`: 'psd', 'complex', 'magnitude', 'angle', or 'phase'

Sources: [lib/matplotlib/mlab.py:223-391](), [lib/matplotlib/mlab.py:394-417]()

### Detrending Functions

Detrending removes trends from signals before spectral analysis to avoid spectral leakage.

| Function | Operation | Location |
|----------|-----------|----------|
| `detrend_none(x, axis=None)` | Return original (identity) | [lib/matplotlib/mlab.py:158-177]() |
| `detrend_mean(x, axis=None)` | Remove mean | [lib/matplotlib/mlab.py:130-155]() |
| `detrend_linear(y)` | Remove best-fit line | [lib/matplotlib/mlab.py:180-211]() |
| `detrend(x, key=None, axis=None)` | Dispatcher function | [lib/matplotlib/mlab.py:81-127]() |

Sources: [lib/matplotlib/mlab.py:81-211]()

---

## _api: Deprecation Machinery and API Helpers

The `matplotlib._api` package provides internal tooling for maintaining API backwards compatibility, issuing warnings, checking argument types, and defining sentinel values [lib/matplotlib/_api/__init__.py:1-11]()].

### Sentinel Values and Descriptors

- **`UNSET`**: A singleton instance of `_Unset` used as a default argument value when `None` is a valid user-supplied parameter and must be distinguished from omitted parameters [lib/matplotlib/_api/__init__.py:28-34]().
- **`unsupported_method`**: A descriptor class that allows subclasses (such as `Axes3D`) to mark inherited methods as unsupported, raising `.UnsupportedError` when invoked [lib/matplotlib/_api/__init__.py:46-83]().
- **`classproperty`**: A property descriptor that functions on class-level access, passing the class object as the first argument [lib/matplotlib/_api/__init__.py:85-118]().

Sources: [lib/matplotlib/_api/__init__.py:28-118]()

### Validation Helpers

`_api` provides argument validation functions that format informative error messages:
- `check_isinstance(types, /, **kwargs)`: Validates that keyword argument values are instances of expected types [lib/matplotlib/_api/__init__.py:122-155]().
- `check_in_list(values, /, **kwargs)`: Validates that values belong to an allowed sequence of choices [lib/matplotlib/_api/__init__.py:187-208]().
- `list_suggestion_error_msg(...)`: Uses `difflib` to generate "Did you mean ...?" suggestions when invalid string choices are provided [lib/matplotlib/_api/__init__.py:157-184]().

Sources: [lib/matplotlib/_api/__init__.py:122-208]()

### Deprecation Machinery (`deprecation.py`)

Managed via `matplotlib._api.deprecation`, Matplotlib supplies decorators and helper functions for deprecating features and signatures:
- `@deprecated`: Decorates classes, functions, or attributes to issue `MatplotlibDeprecationWarning` upon access or invocation [lib/matplotlib/_api/__init__.py:20-25]().
- `rename_parameter(since, old, new)`: Renames a function parameter with backwards-compatibility warnings [lib/matplotlib/_api/__init__.py:20-25]().
- `delete_parameter(since, name)`: Removes a parameter while issuing warnings if it is supplied [lib/matplotlib/_api/__init__.py:20-25]().
- `make_keyword_only(since, name)`: Transitions positional parameters to keyword-only [lib/matplotlib/_api/__init__.py:20-25]().

Sources: [lib/matplotlib/_api/__init__.py:20-25]()

---

## _docstring: Docstring Helper Machinery

The `matplotlib._docstring` module provides parameter substitution and interpolation mechanisms for docstrings across Matplotlib modules [lib/matplotlib/_docstring.py:1-50]().

- **`Substitution`**: A class decorator or method decorator that performs string formatting substitution on docstrings using `str.format()` or `%` formatting.
- **`interpd`**: An interpolation decorator that pulls shared docstring snippets from a centralized dictionary (such as `artist.Artist` attributes or standard parameter descriptions) to reduce duplication across Axes, Figure, and Artist subclasses.

Sources: [lib/matplotlib/_docstring.py:1-50]()

---

## Typing and Type Stubs

Matplotlib provides type annotations and stubs to assist static type checkers (such as `mypy`) and IDEs.

### Typing Module (`lib/matplotlib/typing.py`)

The `matplotlib.typing` module defines common type aliases used throughout the codebase and exported for downstream packages [lib/matplotlib/typing.py:1-12]():
- **Color Specifications**: `ColorType`, `RGBColorType`, `RGBAColorType` [lib/matplotlib/typing.py:28-43]()
- **Style Specifiers**: `LineStyleType`, `DrawStyleType`, `FillStyleType`, `JoinStyleType`, `CapStyleType` [lib/matplotlib/typing.py:67-109]()
- **Markers and Events**: `MarkerType`, `MouseEventType`, `KeyEventType`, `EventType`, `LegendLocType` [lib/matplotlib/typing.py:88-192]()
- **Configuration Styles**: `RcStyleType` [lib/matplotlib/typing.py:123-132]()

Sources: [lib/matplotlib/typing.py:1-200]()

### Type Stubs (`.pyi`) and Stubtest

Public APIs and complex object structures (e.g., `Axes`, `Figure`, `Artist`, `transforms`) are supplemented with `.pyi` type stub files [lib/matplotlib/axes/_axes.pyi:1-203](), [lib/matplotlib/figure.pyi:1-187](). 

To accommodate dynamic monkeypatching, non-typed modules, or third-party library variations, Matplotlib maintains a mypy stubtest allowlist (`ci/mypy-stubtest-allowlist.txt`) [ci/mypy-stubtest-allowlist.txt:1-61]().

Sources: [ci/mypy-stubtest-allowlist.txt:1-61]()

---

## Module Relationships

The utility modules form a support layer used throughout Matplotlib's architecture.

```mermaid
graph TB
    subgraph "ConfigurationSystem"
        RCPARAMS["rcParams<br/>[4.1]"]
        RCSETUP["rcsetup validators<br/>[4.2]"]
    end
    
    subgraph "UtilityLayer"
        CBOOK["cbook<br/>Callbacks, files, data utils"]
        MLAB["mlab<br/>Spectral analysis, detrending"]
        API["_api<br/>Deprecation & validation"]
        DOC["_docstring<br/>Interpolation helpers"]
    end
    
    subgraph "CorePlotting"
        ARTISTS["Artists<br/>Use callbacks & docstrings"]
        AXES["Axes<br/>Uses spectral & _api"]
    end
    
    subgraph "Typing"
        TYPING["typing.py & .pyi stubs"]
    end
    
    RCSETUP --> CBOOK
    RCSETUP --> API
    ARTISTS --> DOC
    AXES --> MLAB
    AXES --> API
    TYPING --> ARTISTS
    TYPING --> AXES
```

Sources: [lib/matplotlib/__init__.py:1-1252](), [lib/matplotlib/cbook.py:1-2450](), [lib/matplotlib/mlab.py:1-837](), [lib/matplotlib/_api/__init__.py:1-498]()

---

## Summary

The utility modules provide foundational support infrastructure organized into five main areas:

| Module / System | Primary Purpose | Key Classes & Functions |
|-----------------|-----------------|-------------------------|
| **cbook** | Callbacks, file I/O, data manipulation, runtime detection | `CallbackRegistry`, `silent_list`, `boxplot_stats` |
| **mlab** | Spectral analysis, signal processing, detrending | `psd`, `csd`, `specgram`, `detrend_linear` |
| **_api** | Deprecation machinery, validation, sentinel values | `UNSET`, `check_isinstance`, `deprecated`, `unsupported_method` |
| **_docstring** | Docstring substitution and snippet interpolation | `Substitution`, `interpd` |
| **typing / stubs** | Type aliases (`ColorType`, `MarkerType`) and `.pyi` stubs | `lib/matplotlib/typing.py`, stubtest allowlist |

Sources: [lib/matplotlib/__init__.py:1-1252](), [lib/matplotlib/cbook.py:1-2450](), [lib/matplotlib/mlab.py:1-837](), [lib/matplotlib/_api/__init__.py:1-498](), [lib/matplotlib/typing.py:1-200]()

---

# Page: Data Visualization Components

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

# Page: Color Mapping System

# Color Mapping System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/api/cbook_api.rst](doc/api/cbook_api.rst)
- [doc/api/cm_api.rst](doc/api/cm_api.rst)
- [doc/api/collections_api.rst](doc/api/collections_api.rst)
- [doc/api/colorbar_api.rst](doc/api/colorbar_api.rst)
- [doc/api/colors_api.rst](doc/api/colors_api.rst)
- [doc/api/matplotlib_configuration_api.rst](doc/api/matplotlib_configuration_api.rst)
- [doc/api/next_api_changes/behavior/animation_stop_event_stop_not_null.rst](doc/api/next_api_changes/behavior/animation_stop_event_stop_not_null.rst)
- [galleries/examples/color/color_by_yvalue.py](galleries/examples/color/color_by_yvalue.py)
- [galleries/examples/color/color_cycle_default.py](galleries/examples/color/color_cycle_default.py)
- [galleries/examples/color/color_sequences.py](galleries/examples/color/color_sequences.py)
- [galleries/examples/color/colorbar_basics.py](galleries/examples/color/colorbar_basics.py)
- [galleries/examples/color/colormap_reference.py](galleries/examples/color/colormap_reference.py)
- [galleries/examples/color/individual_colors_from_cmap.py](galleries/examples/color/individual_colors_from_cmap.py)
- [galleries/examples/color/set_alpha.py](galleries/examples/color/set_alpha.py)
- [galleries/examples/lines_bars_and_markers/fill_between_alpha.py](galleries/examples/lines_bars_and_markers/fill_between_alpha.py)
- [galleries/examples/lines_bars_and_markers/scatter_demo2.py](galleries/examples/lines_bars_and_markers/scatter_demo2.py)
- [galleries/examples/misc/keyword_plotting.py](galleries/examples/misc/keyword_plotting.py)
- [galleries/examples/statistics/time_series_histogram.py](galleries/examples/statistics/time_series_histogram.py)
- [galleries/examples/ticks/centered_ticklabels.py](galleries/examples/ticks/centered_ticklabels.py)
- [galleries/examples/ticks/date_index_formatter.py](galleries/examples/ticks/date_index_formatter.py)
- [galleries/tutorials/pyplot.py](galleries/tutorials/pyplot.py)
- [galleries/users_explain/customizing.py](galleries/users_explain/customizing.py)
- [lib/matplotlib/_cm.py](lib/matplotlib/_cm.py)
- [lib/matplotlib/_cm_listed.py](lib/matplotlib/_cm_listed.py)
- [lib/matplotlib/_color_data.py](lib/matplotlib/_color_data.py)
- [lib/matplotlib/animation.pyi](lib/matplotlib/animation.pyi)
- [lib/matplotlib/cm.py](lib/matplotlib/cm.py)
- [lib/matplotlib/colorbar.py](lib/matplotlib/colorbar.py)
- [lib/matplotlib/colorizer.py](lib/matplotlib/colorizer.py)
- [lib/matplotlib/colorizer.pyi](lib/matplotlib/colorizer.pyi)
- [lib/matplotlib/colors.py](lib/matplotlib/colors.py)
- [lib/matplotlib/colors.pyi](lib/matplotlib/colors.pyi)
- [lib/matplotlib/contour.py](lib/matplotlib/contour.py)
- [lib/matplotlib/contour.pyi](lib/matplotlib/contour.pyi)
- [lib/matplotlib/image.py](lib/matplotlib/image.py)
- [lib/matplotlib/path.pyi](lib/matplotlib/path.pyi)
- [lib/matplotlib/tests/test_colorbar.py](lib/matplotlib/tests/test_colorbar.py)
- [lib/matplotlib/tests/test_colors.py](lib/matplotlib/tests/test_colors.py)
- [lib/matplotlib/tests/test_contour.py](lib/matplotlib/tests/test_contour.py)
- [lib/matplotlib/tests/test_image.py](lib/matplotlib/tests/test_image.py)

</details>



This wiki page documents Matplotlib's color mapping architecture, including normalization (`matplotlib.colors.Normalize`), colormaps (`matplotlib.colors.Colormap`), registries (`matplotlib.cm.ColormapRegistry`, `matplotlib.colors.ColorSequenceRegistry`), color conversion utilities, named color datasets, and the `ScalarMappable` / colorizer integration layer.

## Two-Stage Color Pipeline

The core data-to-color transformation follows a consistent two-stage pattern: data values are first mapped to the `[0, 1]` interval via a normalization subclass, and the normalized values are then mapped to RGBA color tuples via a colormap subclass.

```mermaid
flowchart LR
    subgraph "Stage 1: Normalization"
        Data["RawDataValues<br/>(arbitrary range)"]
        Norm["matplotlib.colors.Normalize<br/>(LogNorm, PowerNorm, etc.)"]
        Normalized["NormalizedValues<br/>[0,1] interval"]
    end
    
    subgraph "Stage 2: Colormap"
        Cmap["matplotlib.colors.Colormap<br/>(LinearSegmentedColormap, ListedColormap)"]
        Colors["RGBAColors<br/>(r, g, b, a) tuples"]
    end
    
    Data --> Norm
    Norm -->|"__call__(value)"| Normalized
    Normalized --> Cmap
    Cmap -->|"__call__(X)"| Colors
    
    subgraph "Pipeline Usage"
        Artist["matplotlib.artist.Artist"]
        SM["matplotlib.colorizer._ScalarMappable"]
        Render["RendererBase"]
    end
    
    Colors --> SM
    Artist --> SM
    SM --> Render
```

Sources: [lib/matplotlib/colors.py:1-40](), [lib/matplotlib/cm.py:1-22]()

## System Architecture and Code Entity Mapping

The color mapping subsystem bridges high-level visualization concepts to concrete Python classes, functions, and modules within `matplotlib.colors`, `matplotlib.cm`, and `matplotlib.colorizer`.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NSNorm["Data Normalization"]
        NSCmap["Colormap Generation"]
        NSReg["Colormap & Sequence Registries"]
        NSConv["Color Conversion & Parsing"]
    end

    subgraph "CodeEntitySpace"
        CCNorm["matplotlib.colors.Normalize<br/>lib/matplotlib/colors.py"]
        CCCmap["matplotlib.colors.Colormap<br/>lib/matplotlib/colors.py"]
        CCRegCM["matplotlib.cm.ColormapRegistry<br/>lib/matplotlib/cm.py"]
        CCRegSeq["matplotlib.colors.ColorSequenceRegistry<br/>lib/matplotlib/colors.py"]
        CCConv["to_rgba(), to_hex(), is_color_like()<br/>lib/matplotlib/colors.py"]
    end

    NSNorm --> CCNorm
    NSCmap --> CCCmap
    NSReg --> CCRegCM
    NSReg --> CCRegSeq
    NSConv --> CCConv
```

Sources: [lib/matplotlib/colors.py:94-201](), [lib/matplotlib/colors.py:704-1002](), [lib/matplotlib/cm.py:66-196]()

## Stage 1: Normalization

Normalization classes map arbitrary data bounds to the `[0, 1]` range. All normalization classes inherit from `Normalize` and implement `__call__(value, clip=None)` and `inverse(value, clip=None)` [lib/matplotlib/colors.py:950-1040]().

### Normalization Class Hierarchy

```mermaid
classDiagram
    class Normalize {
        +vmin: float
        +vmax: float
        +clip: bool
        +__call__(value, clip)
        +inverse(value)
        +autoscale(A)
    }
    class LogNorm {
        +__call__(value, clip)
    }
    class PowerNorm {
        +gamma: float
    }
    class SymLogNorm {
        +linthresh: float
        +linscale: float
    }
    class BoundaryNorm {
        +boundaries: array
        +ncolors: int
    }
    class CenteredNorm {
        +vcenter: float
        +halfrange: float
    }
    class NoNorm {
    }
    
    Normalize <|-- LogNorm
    Normalize <|-- PowerNorm
    Normalize <|-- SymLogNorm
    Normalize <|-- BoundaryNorm
    Normalize <|-- CenteredNorm
    Normalize <|-- NoNorm
```

Sources: [lib/matplotlib/colors.py:950-1040](), [lib/matplotlib/colors.py:1900-2300]()

### Normalization Reference Table

| Class | Module Path | Use Case |
|-------|-------------|----------|
| `Normalize` | `matplotlib.colors.Normalize` | Linear scaling between `vmin` and `vmax` [lib/matplotlib/colors.py:950-1040]() |
| `LogNorm` | `matplotlib.colors.LogNorm` | Logarithmic scaling (`base 10`) [lib/matplotlib/colors.py:1900-1980]() |
| `PowerNorm` | `matplotlib.colors.PowerNorm` | Power-law scaling via `gamma` [lib/matplotlib/colors.py:2000-2050]() |
| `SymLogNorm` | `matplotlib.colors.SymLogNorm` | Symmetric logarithmic scaling around zero [lib/matplotlib/colors.py:2060-2150]() |
| `BoundaryNorm` | `matplotlib.colors.BoundaryNorm` | Discrete bin assignment for contour/indexed data [lib/matplotlib/colors.py:2160-2300]() |
| `CenteredNorm` | `matplotlib.colors.CenteredNorm` | Symmetric scaling around a central value (`vcenter`) [lib/matplotlib/colors.py:2310-2380]() |
| `NoNorm` | `matplotlib.colors.NoNorm` | Direct pass-through of pre-scaled index values [lib/matplotlib/colors.py:2390-2430]() |

Sources: [lib/matplotlib/colors.py:950-2430]()

## Stage 2: Colormaps

Colormaps map normalized `[0, 1]` scalar values to RGBA color tuples. The base class `Colormap` manages lookup tables (`_lut`), bad/under/over values, and resampling [lib/matplotlib/colors.py:704-1002]().

### Colormap Execution and Lookup Flow

```mermaid
flowchart TD
    Input["Normalized Input X<br/>(values in [0,1])"]
    CallMethod["Colormap.__call__(X)<br/>lib/matplotlib/colors.py:755"]
    GetRGBA["_get_rgba_and_mask(X)<br/>lib/matplotlib/colors.py:783"]
    
    Input --> CallMethod --> GetRGBA
    
    GetRGBA --> CheckVal{"Value type / Range"}
    
    CheckVal -->|"X < 0"| Under["Map to _i_under<br/>(set_under)"]
    CheckVal -->|"0 <= X <= 1"| Valid["Scale to N entries<br/>_lut[0:N]"]
    CheckVal -->|"X > 1"| Over["Map to _i_over<br/>(set_over)"]
    CheckVal -->|"NaN / Masked"| Bad["Map to _i_bad<br/>(set_bad)"]
    
    Under --> Lookup["_lut.take() lookup"]
    Valid --> Lookup
    Over --> Lookup
    Bad --> Lookup
    
    Lookup --> Output["RGBA Array Output"]
```

Sources: [lib/matplotlib/colors.py:704-850]()

### Concrete Colormap Implementations

- **`LinearSegmentedColormap`**: Generates smooth colormaps using piecewise linear interpolation dictionaries or `from_list()` [lib/matplotlib/colors.py:1072-1500]().
- **`ListedColormap`**: Constructs colormaps from an explicit list of color specifications [lib/matplotlib/colors.py:1550-1800]().

Sources: [lib/matplotlib/colors.py:1072-1800]()

## Registries

Matplotlib maintains global registries for colormaps and color sequences via mapping interfaces.

- **`ColormapRegistry`**: Managed via `matplotlib.colormaps`, mapping names to `Colormap` instances [lib/matplotlib/cm.py:66-196](). Built-in colormaps are protected against unregistration or unauthorized overwriting.
- **`ColorSequenceRegistry`**: Managed via `matplotlib.color_sequences`, mapping names to lists of color specifications [lib/matplotlib/colors.py:99-201]().

Sources: [lib/matplotlib/cm.py:66-196](), [lib/matplotlib/colors.py:99-201]()

## Color Conversion Utilities and Named Colors

The module provides robust color specification parsing and conversion functions:

- `is_color_like(obj)`: Validates whether an object can be interpreted as a color [lib/matplotlib/colors.py]()
- `to_rgba(c, alpha=None)`: Converts any color specification to an `(r, g, b, a)` tuple [lib/matplotlib/colors.py]()
- `to_rgba_array(c, alpha=None)`: Converts a sequence of colors to an `(n, 4)` NumPy array [lib/matplotlib/colors.py]()
- `to_hex(c, keep_alpha=False)`: Converts a color to a hex string [lib/matplotlib/colors.py]()
- `hsv_to_rgb(hsv)` / `rgb_to_hsv(rgb)`: Color space transformations [lib/matplotlib/colors.py]()

Built-in named color datasets are exposed as dictionaries mapping color names to hex strings:
- `BASE_COLORS`, `TABLEAU_COLORS`, `CSS4_COLORS`, `XKCD_COLORS` [lib/matplotlib/_color_data.py](), [lib/matplotlib/colors.py:59]()

Sources: [lib/matplotlib/colors.py:1-96](), [lib/matplotlib/_color_data.py]()

---

# Page: Colorbars and Contours

# Colorbars and Contours

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [galleries/examples/images_contours_and_fields/gallery_order.txt](galleries/examples/images_contours_and_fields/gallery_order.txt)
- [galleries/examples/images_contours_and_fields/multi_image.py](galleries/examples/images_contours_and_fields/multi_image.py)
- [galleries/users_explain/colors/colorbar_only.py](galleries/users_explain/colors/colorbar_only.py)
- [galleries/users_explain/colors/colormapnorms.py](galleries/users_explain/colors/colormapnorms.py)
- [lib/matplotlib/_cm.py](lib/matplotlib/_cm.py)
- [lib/matplotlib/cm.py](lib/matplotlib/cm.py)
- [lib/matplotlib/colorbar.py](lib/matplotlib/colorbar.py)
- [lib/matplotlib/colors.py](lib/matplotlib/colors.py)
- [lib/matplotlib/contour.py](lib/matplotlib/contour.py)
- [lib/matplotlib/contour.pyi](lib/matplotlib/contour.pyi)
- [lib/matplotlib/image.py](lib/matplotlib/image.py)
- [lib/matplotlib/path.pyi](lib/matplotlib/path.pyi)
- [lib/matplotlib/tests/test_colorbar.py](lib/matplotlib/tests/test_colorbar.py)
- [lib/matplotlib/tests/test_colors.py](lib/matplotlib/tests/test_colors.py)
- [lib/matplotlib/tests/test_contour.py](lib/matplotlib/tests/test_contour.py)
- [lib/matplotlib/tests/test_image.py](lib/matplotlib/tests/test_image.py)

</details>



This page documents the colorbar and contour plotting systems in Matplotlib (`matplotlib.colorbar` and `matplotlib.contour`). Colorbars provide a visual mapping of scalar values to colors, while contours visualize data as lines or filled regions at specific levels. These systems work together to create effective visualizations of 2D scalar fields.

For information about the underlying color mapping and normalization system, see [Color Mapping System](#5.1). For tick locators and formatters used by colorbars, see [Tick Locators](#5.3) and [Tick Formatters](#5.4).

## Colorbar Architecture

### Colorbar Class Structure

The `Colorbar` class [lib/matplotlib/colorbar.py:198-1051]() is the primary component for creating colorbars. It is typically instantiated through `Figure.colorbar()` rather than directly by users, often using `_make_axes` or `_make_axes_gridspec` to allocate a dedicated Axes.

```mermaid
graph TB
    subgraph "ColorbarComponents"
        ColorbarClass["Colorbar"]
        ColorbarAxes["Colorbar.ax<br/>(dedicated Axes)"]
        SpineClass["_ColorbarSpine<br/>(outline)"]
        Solids["solids<br/>(QuadMesh/patches)"]
        Dividers["dividers<br/>(LineCollection)"]
        Extend["_extend_patches<br/>(triangles/rectangles)"]
    end
    
    subgraph "AssociatedData"
        Mappable["mappable<br/>(ColorizingArtist/ContourSet)"]
        Cmap["cmap<br/>(Colormap)"]
        Norm["norm<br/>(Normalize)"]
    end
    
    subgraph "TickSystem"
        Locator["locator<br/>(Locator)"]
        Formatter["formatter<br/>(Formatter)"]
        LongAxis["long_axis<br/>(XAxis or YAxis)"]
    end
    
    ColorbarClass --> ColorbarAxes
    ColorbarClass --> SpineClass
    ColorbarClass --> Solids
    ColorbarClass --> Dividers
    ColorbarClass --> Extend
    ColorbarClass --> Mappable
    Mappable --> Cmap
    Mappable --> Norm
    ColorbarClass --> Locator
    ColorbarClass --> Formatter
    ColorbarClass --> LongAxis
    Locator --> LongAxis
    Formatter --> LongAxis
```
Sources: [lib/matplotlib/colorbar.py:198-429]()

### Colorbar Initialization

The `Colorbar.__init__()` method [lib/matplotlib/colorbar.py:225-429]() accepts several key parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `ax` | Axes | Dedicated Axes for drawing the colorbar |
| `mappable` | ColorizingArtist | Source of colormap and norm |
| `location` | str | 'left', 'right', 'top', 'bottom' |
| `orientation` | str | 'vertical', 'horizontal' |
| `extend` | str | 'neither', 'min', 'max', 'both' |
| `spacing` | str | 'uniform', 'proportional' |
| `ticks` | Locator/list | Tick positions |
| `format` | Formatter/str | Tick label format |
| `drawedges` | bool | Draw lines between colors |

```mermaid
flowchart TD
    Init["Colorbar.__init__()"]
    MappableCheck{"mappable<br/>provided?"}
    CreateMappable["Create ColorizingArtist<br/>with cmap/norm"]
    Extract["Extract cmap, norm,<br/>alpha from mappable"]
    ContourSetCheck{"mappable is<br/>ContourSet?"}
    ExtractCS["Extract boundaries,<br/>values, extend<br/>from ContourSet"]
    DetermineLoc["Determine location<br/>and orientation"]
    SetupAxes["Configure colorbar axes<br/>set _ColorbarAxesLocator"]
    SetupSpine["Create _ColorbarSpine<br/>for outline"]
    ResetLocFmt["_reset_locator_formatter_scale()"]
    DrawAll["_draw_all()"]
    AddLinesCheck{"mappable is<br/>unfilled ContourSet?"}
    AddContourLines["add_lines(mappable)"]
    SetupInteractive["Setup interactive<br/>functions"]
    End["Colorbar ready"]
    
    Init --> MappableCheck
    MappableCheck -->|No| CreateMappable
    MappableCheck -->|Yes| Extract
    CreateMappable --> Extract
    Extract --> ContourSetCheck
    ContourSetCheck -->|Yes| ExtractCS
    ContourSetCheck -->|No| DetermineLoc
    ExtractCS --> DetermineLoc
    DetermineLoc --> SetupAxes
    SetupAxes --> SetupSpine
    SetupSpine --> ResetLocFmt
    ResetLocFmt --> DrawAll
    DrawAll --> AddLinesCheck
    AddLinesCheck -->|Yes| AddContourLines
    AddLinesCheck -->|No| SetupInteractive
    AddContourLines --> SetupInteractive
    SetupInteractive --> End
```
Sources: [lib/matplotlib/colorbar.py:225-429]()

### Colorbar Drawing and Updates

The `_draw_all()` method [lib/matplotlib/colorbar.py:522-564]() orchestrates the complete drawing process:

1. **Process Values**: `_process_values()` computes boundaries and values including extensions.
2. **Create Mesh**: `_mesh()` generates X/Y coordinate arrays for the colorbar.
3. **Draw Extensions**: `_do_extends()` adds triangular/rectangular end caps.
4. **Set Limits**: Configure axis limits based on vmin/vmax.
5. **Update Ticks**: `update_ticks()` configures tick locators and formatters.
6. **Add Solids**: `_add_solids()` creates colored patches via `pcolormesh()` or individual patches.

```mermaid
graph TB
    subgraph "DrawingPipeline"
        Process["_process_values()<br/>Calculate boundaries<br/>and values"]
        Mesh["_mesh()<br/>Generate X,Y arrays"]
        Extends["_do_extends()<br/>Add extension patches"]
        Limits["Set axis limits<br/>vmin to vmax"]
        Ticks["update_ticks()<br/>Configure locators"]
        Solids["_add_solids()<br/>Create color patches"]
    end
    
    Process --> Mesh
    Mesh --> Extends
    Extends --> Limits
    Limits --> Ticks
    Ticks --> Solids
    
    subgraph "ExtensionTypes"
        ExtendNeither["extend='neither'<br/>No extensions"]
        ExtendMin["extend='min'<br/>Under color triangle"]
        ExtendMax["extend='max'<br/>Over color triangle"]
        ExtendBoth["extend='both'<br/>Both extensions"]
    end
    
    Extends -.-> ExtendNeither
    Extends -.-> ExtendMin
    Extends -.-> ExtendMax
    Extends -.-> ExtendBoth
```
Sources: [lib/matplotlib/colorbar.py:522-594]()

### Extension Triangles and Rectangles

Extensions visualize out-of-range data using the colormap's `under` and `over` colors. The `_do_extends()` method [lib/matplotlib/colorbar.py:639-793]() creates these patches:

- **extendrect=False** (default): Triangular extensions pointing outward.
- **extendrect=True**: Rectangular extensions.
- **extendfrac**: Controls the size of extensions relative to the colorbar interior.

The `_ColorbarAxesLocator` [lib/matplotlib/colorbar.py:148-195]() shrinks the colorbar axes to accommodate extensions, ensuring the data range (vmin to vmax) is displayed in the colorbar interior.

Sources: [lib/matplotlib/colorbar.py:639-793](), [lib/matplotlib/colorbar.py:148-195]()

## Contour System

### ContourSet Class

`ContourSet` [lib/matplotlib/contour.py:557-1326]() (and its subclass `QuadContourSet`) stores contour lines or filled regions and inherits from both `ContourLabeler` and `Collection`. It is created by `Axes.contour()` for line contours or `Axes.contourf()` for filled contours.

```mermaid
graph TB
    subgraph "ContourHierarchy"
        ContourSetClass["ContourSet"]
        ContourLabelerClass["ContourLabeler<br/>mixin"]
        CollectionClass["Collection<br/>base class"]
    end
    
    subgraph "KeyAttributes"
        Levels["levels<br/>(contour values)"]
        Layers["layers<br/>(for filled contours)"]
        Paths["_paths<br/>(Path objects)"]
        Filled["filled<br/>(bool)"]
        CValues["cvalues<br/>(color values)"]
    end
    
    subgraph "CreationMethods"
        ContourMethod["Axes.contour()"]
        ContourfMethod["Axes.contourf()"]
    end
    
    ContourSetClass -.inherits.-> ContourLabelerClass
    ContourSetClass -.inherits.-> CollectionClass
    ContourSetClass --> Levels
    ContourSetClass --> Layers
    ContourSetClass --> Paths
    ContourSetClass --> Filled
    ContourSetClass --> CValues
    ContourMethod --> ContourSetClass
    ContourfMethod --> ContourSetClass
```
Sources: [lib/matplotlib/contour.py:557-650]()

### ContourSet Initialization

The `ContourSet.__init__()` method [lib/matplotlib/contour.py:600-705]() processes contour data via backend-agnostic routines using `contourpy`.

**Key Parameters:**

| Parameter | Description |
|-----------|-------------|
| `levels` | List of contour level values |
| `filled` | Boolean: True for filled contours, False for line contours |
| `linewidths` | Width of contour lines |
| `linestyles` | Style of contour lines (solid, dashed, etc.) |
| `colors` | Explicit colors for contours (overrides cmap) |
| `hatches` | Hatch patterns for filled contours |
| `extend` | Extension behavior: 'neither', 'min', 'max', 'both' |
| `negative_linestyles` | Linestyle for negative contours |
| `locator` | Locator for automatic level generation |

The initialization process checks for valid origin (`lower`, `upper`, `image`, None), processes colors vs cmap, calls `_process_args()` to extract line segments (`allsegs`) and kinds (`allkinds`), and finalizes level values.

Sources: [lib/matplotlib/contour.py:600-705]()

### Contour Level Generation

Contour levels can be specified explicitly or generated automatically. The level processing logic handles:
- Explicit lists of values.
- Automatic levels using a `Locator` (e.g., `MaxNLocator`, `LogLocator`).
- Single integer specifications generating approximately that many levels.
- Boundary norms (`BoundaryNorm`) for discrete boundaries.

Sources: [lib/matplotlib/contour.py:847-892]()

## Contour Labeling System

### ContourLabeler Mixin

`ContourLabeler` [lib/matplotlib/contour.py:59-506]() provides label placement functionality for line contours and is mixed into `ContourSet`.

```mermaid
flowchart TD
    ClabelCall["clabel(levels, ...)"]
    Setup["Setup label properties:<br/>fontsize, colors, fmt"]
    ManualCheck{"manual<br/>parameter?"}
    IterableCheck{"iterable of<br/>(x,y)?"}
    Blocking["blocking_input_loop()<br/>User clicks to place labels"]
    IterManual["Iterate manual positions<br/>call add_label_near()"]
    Auto["labels()<br/>Automatic placement"]
    Return["Return list of<br/>Text artists"]
    
    ClabelCall --> Setup
    Setup --> ManualCheck
    ManualCheck -->|False| Auto
    ManualCheck -->|True| IterableCheck
    IterableCheck -->|No| Blocking
    IterableCheck -->|Yes| IterManual
    IterManual --> Return
    Blocking --> Return
    Auto --> Return
    
    subgraph "AutomaticPlacement"
        AutoLoop["For each level"]
        SubPath["For each subpath"]
        LongEnough{"print_label()?"}
        Locate["locate_label()<br/>Find flat section"]
        Split["_split_path_and_get_label_rotation()<br/>Break path, get angle"]
        Add["add_label()<br/>Create Text artist"]
        
        AutoLoop --> SubPath
        SubPath --> LongEnough
        LongEnough -->|Yes| Locate
        LongEnough -->|No| SubPath
        Locate --> Split
        Split --> Add
    end
```
Sources: [lib/matplotlib/contour.py:59-216]()

### Label Placement Algorithm

The `labels()` method [lib/matplotlib/contour.py:475-501]() automatically places labels:
1. **Filter contours**: Check if contour is long enough via `print_label()` [lib/matplotlib/contour.py:217-221]().
2. **Find location**: `locate_label()` [lib/matplotlib/contour.py:251-283]() finds the flattest section of the contour.
3. **Split path**: `_split_path_and_get_label_rotation()` [lib/matplotlib/contour.py:285-405]() computes rotation angle and optionally breaks the contour for inline labels.
4. **Add label**: `add_label()` [lib/matplotlib/contour.py:407-428]() creates a `Text` artist with proper rotation and position.
5. **Avoid overlap**: `too_close()` [lib/matplotlib/contour.py:223-227]() prevents labels from overlapping.

Sources: [lib/matplotlib/contour.py:217-501]()

### Label Formatting

Labels are formatted using the `labelFmt` attribute set in `clabel()`, supporting formatters (`Formatter`), string format specs (`"%1.3f"`), callables, or dictionaries mapping levels to strings via `get_text()` [lib/matplotlib/contour.py:238-249]().

Sources: [lib/matplotlib/contour.py:62-159](), [lib/matplotlib/contour.py:238-249]()

## Integration: Colorbars with Contours

### Creating Colorbars for ContourSet

When a `ContourSet` is passed to `Figure.colorbar()`, special handling occurs:

```mermaid
flowchart LR
    CS[ContourSet]
    CBInit["Colorbar.__init__()"]
    Check{"isinstance(mappable,<br/>ContourSet)?"}
    Extract["Extract:<br/>- alpha<br/>- boundaries = cs._levels<br/>- values = cs.cvalues<br/>- extend = cs.extend<br/>- filled = cs.filled"]
    Ticks["Set ticks to<br/>FixedLocator(cs.levels)"]
    Draw["_draw_all()"]
    AddLinesCheck{"cs.filled?"}
    AddLinesCall["add_lines(cs)<br/>Add contour lines to colorbar"]
    Done["Colorbar complete"]
    
    CS --> CBInit
    CBInit --> Check
    Check -->|Yes| Extract
    Check -->|No| Draw
    Extract --> Ticks
    Ticks --> Draw
    Draw --> AddLinesCheck
    AddLinesCheck -->|No| AddLinesCall
    AddLinesCheck -->|Yes| Done
    AddLinesCall --> Done
```
Sources: [lib/matplotlib/colorbar.py:300-309](), [lib/matplotlib/colorbar.py:407-409]()

### Spacing: Uniform vs Proportional

For contours with non-uniform level spacing, colorbars support two spacing modes via the `spacing` parameter [lib/matplotlib/colorbar.py:324-357]():
- **uniform**: Each color gets equal space regardless of level spacing.
- **proportional**: Color space is proportional to level spacing.

Sources: [lib/matplotlib/colorbar.py:324-357]()

### Adding Contour Lines to Colorbar

The `add_lines()` method [lib/matplotlib/colorbar.py:858-914]() draws contour lines on the colorbar to show exact level positions by extracting contour levels and line properties from the `ContourSet` and creating segment collections.

Sources: [lib/matplotlib/colorbar.py:858-914]()

## Data Flow: From Values to Visualization

```mermaid
flowchart TB
    subgraph "InputSpace"
        Data["2D array Z(x, y)"]
    end
    
    subgraph "ContourGeneration"
        Compute["contourpy library<br/>Compute contour paths<br/>at specified levels"]
        CS[ContourSet<br/>Store paths and levels]
    end
    
    subgraph "ColorMapping"
        Norm["Normalize<br/>Map levels to [0,1]"]
        Cmap["Colormap<br/>Map [0,1] to RGBA"]
        Colors["Color array<br/>for each level"]
    end
    
    subgraph "VisualizationSpace"
        DrawContours["Draw contour lines/fills<br/>LineCollection or PolyCollection"]
        CB["Create Colorbar"]
        CBSolids["Draw colored patches<br/>via pcolormesh()"]
        CBExtend["Add extension patches<br/>for out-of-range values"]
        CBTicks["Add ticks and labels"]
        CBLines["Add contour lines<br/>(optional)"]
    end
    
    Data --> Compute
    Compute --> CS
    CS --> Norm
    Norm --> Cmap
    Cmap --> Colors
    Colors --> DrawContours
    CS --> CB
    CB --> CBSolids
    CB --> CBExtend
    CB --> CBTicks
    CS --> CBLines
    CBLines --> CB
```
Sources: [lib/matplotlib/contour.py:600-1326](), [lib/matplotlib/colorbar.py:198-1051]()

## Special Cases and Advanced Features

### Hatching in Filled Contours

Filled contours support hatch patterns through the `hatches` parameter. When hatches are present, `Colorbar._add_solids_patches()` [lib/matplotlib/colorbar.py:620-638]() creates individual `PathPatch` objects instead of using `pcolormesh()`, allowing each region to have a different hatch pattern.

Sources: [lib/matplotlib/colorbar.py:584-594](), [lib/matplotlib/colorbar.py:620-638]()

### LogNorm with Contours and Colorbars

When using `LogNorm` with contours and colorbars, `LogLocator` is used for tick placement, level generation respects logarithmic scaling, and colorbar extensions handle the full data range.

Sources: [lib/matplotlib/contour.py:683-689]()

### Negative Linestyles

Line contours can use different linestyles for negative values via the `negative_linestyles` parameter (defaulting to rcParams `'contour.negative_linestyle'`), processed during `ContourSet` initialization.

Sources: [lib/matplotlib/contour.py:701-702]()

### Interactive Colorbar Updates

Colorbars are linked to their mappable via callbacks. When the mappable's norm or colormap changes, `update_normal()` [lib/matplotlib/colorbar.py:485-521]() is triggered to redraw the colorbar, ensuring synchronization.

Sources: [lib/matplotlib/colorbar.py:313-315](), [lib/matplotlib/colorbar.py:485-521]()

---

# Page: Tick Locators

# Tick Locators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [galleries/examples/images_contours_and_fields/image_transparency_blend.py](galleries/examples/images_contours_and_fields/image_transparency_blend.py)
- [galleries/examples/misc/anchored_artists.py](galleries/examples/misc/anchored_artists.py)
- [galleries/examples/subplots_axes_and_figures/axes_zoom_effect.py](galleries/examples/subplots_axes_and_figures/axes_zoom_effect.py)
- [galleries/examples/ticks/date_formatters_locators.py](galleries/examples/ticks/date_formatters_locators.py)
- [galleries/examples/user_interfaces/embedding_in_wx2_sgskip.py](galleries/examples/user_interfaces/embedding_in_wx2_sgskip.py)
- [galleries/examples/user_interfaces/embedding_in_wx3_sgskip.py](galleries/examples/user_interfaces/embedding_in_wx3_sgskip.py)
- [galleries/examples/user_interfaces/embedding_in_wx4_sgskip.py](galleries/examples/user_interfaces/embedding_in_wx4_sgskip.py)
- [galleries/examples/user_interfaces/embedding_in_wx5_sgskip.py](galleries/examples/user_interfaces/embedding_in_wx5_sgskip.py)
- [galleries/examples/user_interfaces/embedding_webagg_sgskip.py](galleries/examples/user_interfaces/embedding_webagg_sgskip.py)
- [galleries/examples/user_interfaces/mplcvd.py](galleries/examples/user_interfaces/mplcvd.py)
- [galleries/tutorials/lifecycle.py](galleries/tutorials/lifecycle.py)
- [lib/matplotlib/category.py](lib/matplotlib/category.py)
- [lib/matplotlib/dates.py](lib/matplotlib/dates.py)
- [lib/matplotlib/scale.py](lib/matplotlib/scale.py)
- [lib/matplotlib/tests/test_category.py](lib/matplotlib/tests/test_category.py)
- [lib/matplotlib/tests/test_dates.py](lib/matplotlib/tests/test_dates.py)
- [lib/matplotlib/tests/test_scale.py](lib/matplotlib/tests/test_scale.py)
- [lib/matplotlib/tests/test_ticker.py](lib/matplotlib/tests/test_ticker.py)
- [lib/matplotlib/tests/test_units.py](lib/matplotlib/tests/test_units.py)
- [lib/matplotlib/ticker.py](lib/matplotlib/ticker.py)
- [lib/matplotlib/units.py](lib/matplotlib/units.py)

</details>



## Purpose and Scope

This document describes the tick locator system in Matplotlib, which determines the positions of tick marks on axes. Locators are responsible for:
- Computing tick positions based on data limits and viewing intervals (`[lib/matplotlib/ticker.py:18-22]()`)
- Supporting various scaling strategies (linear, logarithmic, logit, asinh, dates, and categories) (`[lib/matplotlib/ticker.py:24-50]`, `[lib/matplotlib/dates.py:102-158]()`)
- Autoscaling axis limits to accommodate data (`[lib/matplotlib/ticker.py:18-19]()`)
- Providing both major and minor tick placement (`[lib/matplotlib/ticker.py:9-10]()`)

For information about formatting tick labels, see [Tick Formatters](#5.4). For information about axis scaling transformations, see [Scales and Axis Transformations](#5.5).

Sources: `[lib/matplotlib/ticker.py:1-131]()`, `[lib/matplotlib/dates.py:1-174]()`

## System Architecture

Tick locators are part of the axis tick positioning pipeline implemented in `lib/matplotlib/ticker.py` and `lib/matplotlib/dates.py`, transforming axis ranges into discrete tick locations.

```mermaid
graph LR
    subgraph "Axis_Configuration_Space"
        A["Axis.set_view_interval"]
        B["Axis.get_data_interval"]
    end
    
    subgraph "Locator_System_matplotlib.ticker"
        C["Locator.__call__"]
        D["Locator.tick_values(vmin, vmax)"]
        E["Locator.view_limits(vmin, vmax)"]
    end
    
    subgraph "Scale_System_matplotlib.scale"
        F["ScaleBase.set_default_locators_and_formatters"]
        G["Axis.set_major_locator"]
        H["Axis.set_minor_locator"]
    end
    
    subgraph "Output_Space"
        I["Tick_Positions_Array"]
        J["Axis_Limits_Tuple"]
    end
    
    A --> C
    B --> E
    C --> D
    D --> I
    E --> J
    F --> G
    F --> H
    G --> C
    H --> C
```
Sources: `[lib/matplotlib/ticker.py:1-82]()`, `[lib/matplotlib/scale.py:100-115]()`

## Base Classes

### TickHelper and Locator

The `TickHelper` class (`[lib/matplotlib/ticker.py]()`) provides the connection between locators/formatters and axes, managing the axis reference or falling back to `_DummyAxis`.

```mermaid
classDiagram
    class TickHelper {
        +axis: Axis
        +set_axis(axis)
        +create_dummy_axis(**kwargs)
    }
    
    class _DummyAxis {
        -_data_interval: tuple
        -_view_interval: tuple
        -_minpos: float
        +get_view_interval()
        +set_view_interval(vmin, vmax)
        +get_minpos()
        +get_data_interval()
        +set_data_interval(vmin, vmax)
        +get_tick_space()
    }
    
    class Locator {
        +__call__()
        +tick_values(vmin, vmax)
        +view_limits(vmin, vmax)
        +nonsingular(v0, v1)
        +raise_if_exceeds(locs)
    }
    
    class Formatter {
        +locs: list
        +__call__(x, pos)
        +format_ticks(values)
        +set_locs(locs)
    }
    
    TickHelper <|-- Locator
    TickHelper <|-- Formatter
    TickHelper --> _DummyAxis : "creates when axis=None"
```
Sources: `[lib/matplotlib/ticker.py:160-197]()`, `[lib/matplotlib/ticker.py:1597-1673]()`

The `Locator` abstract base class defines the interface all tick locators implement (`[lib/matplotlib/ticker.py:1597-1673]()`):

| Method | Purpose | Required Override |
|--------|---------|------------------|
| `__call__()` | Return tick locations for current axis state | No (calls `tick_values`) |
| `tick_values(vmin, vmax)` | Compute tick locations for given range | Yes |
| `view_limits(vmin, vmax)` | Adjust axis limits for autoscaling | No (default: return unchanged) |
| `nonsingular(v0, v1)` | Expand singular intervals | No (default implementation) |
| `raise_if_exceeds(locs)` | Check for too many ticks | No (default: raise if >1000) |

Sources: `[lib/matplotlib/ticker.py:1597-1673]()`

## Locator Classes Catalog

### AutoLocator
`AutoLocator` is the default locator for linear axes (`[lib/matplotlib/ticker.py:2166-2236]()`). It inherits from `MaxNLocator` with preset nice steps `[1, 2, 2.5, 5, 10]`.

Sources: `[lib/matplotlib/ticker.py:2166-2236]()`

### MaxNLocator
Finds up to a maximum number of intervals with ticks at "nice" locations (`[lib/matplotlib/ticker.py:2354-2577]()`).

```mermaid
graph TD
    A["MaxNLocator.tick_values(vmin, vmax)"]
    B["Compute range span"]
    C["Determine power of 10 scale"]
    D["Select step from allowed steps"]
    E{"Integer constraint?"}
    F["Round to integer multiples"]
    G["Generate tick array"]
    H["Check tick count"]
    I{"Too many ticks?"}
    J["Increase step size"]
    K["Return ticks"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    E -- Yes --> F
    E -- No --> G
    F --> G
    G --> H
    H --> I
    I -- Yes --> J
    I -- No --> K
    J --> D
```
Sources: `[lib/matplotlib/ticker.py:2354-2577]()`

### LinearLocator
Evenly spaces a fixed number of ticks from minimum to maximum using `np.linspace(vmin, vmax, numticks)` (`[lib/matplotlib/ticker.py:1877-1958]()`).

Sources: `[lib/matplotlib/ticker.py:1877-1958]()`

### MultipleLocator
Places ticks at multiples of a specified base value, with an optional offset (`[lib/matplotlib/ticker.py:2238-2352]()`). When `axes.autolimit_mode` is set to `'round_numbers'`, view limits expand to the nearest base multiple.

Sources: `[lib/matplotlib/ticker.py:2238-2352]()`

### LogLocator
Specialized locator for logarithmic scales (`[lib/matplotlib/ticker.py:1960-2164]()`). Places ticks at powers of the base and optionally at subdivisions (`subs`). Automatically falls back to `AutoLocator` if the decade range is too narrow.

Sources: `[lib/matplotlib/ticker.py:1960-2164]()`

### SymmetricalLogLocator
Locator for symmetric log (`symlog`) scales (`[lib/matplotlib/ticker.py:2709-2944]()`), applying `LogLocator` logic outside the linear threshold (`linthresh`) and adding zero if within range.

Sources: `[lib/matplotlib/ticker.py:2709-2944]()`

### AsinhLocator
Locator for inverse hyperbolic sine (`asinh`) scales (`[lib/matplotlib/ticker.py:2946-3145]()`), combining linear spacing in the central region with logarithmic spacing in outer regions.

Sources: `[lib/matplotlib/ticker.py:2946-3145]()`

### LogitLocator
Specialized locator for logit scales (`[lib/matplotlib/ticker.py:3145]()`), placing ticks at probability-based locations.

Sources: `[lib/matplotlib/ticker.py:3145]()`

### FixedLocator, IndexLocator, NullLocator, AutoMinorLocator
- `FixedLocator`: Fixed explicit tick locations (`[lib/matplotlib/ticker.py:1750-1854]()`).
- `IndexLocator`: For index plots where $x = \text{range}(\text{len}(y))$ (`[lib/matplotlib/ticker.py:1675-1748]()`).
- `NullLocator`: Generates no ticks (`[lib/matplotlib/ticker.py:1856-1875]()`).
- `AutoMinorLocator`: Automatically places minor ticks between major linear ticks (`[lib/matplotlib/ticker.py:2579-2707]()`).

Sources: `[lib/matplotlib/ticker.py:1675-1875]`, `[lib/matplotlib/ticker.py:2579-2707]()`

---

## Date Locators (`matplotlib.dates`)

Matplotlib provides specialized date tick locators in `lib/matplotlib/dates.py` that handle datetime arithmetic, timezones, and calendar intervals (`[lib/matplotlib/dates.py:102-158]()`).

```mermaid
graph TD
    subgraph "Date_Locator_Code_Entities"
        ADL["AutoDateLocator"]
        RRL["RRuleLocator"]
        YRL["YearLocator"]
        MRL["MonthLocator"]
        WRL["WeekdayLocator"]
        DRL["DayLocator"]
        HRL["HourLocator"]
        MIRL["MinuteLocator"]
        SRL["SecondLocator"]
        MCRL["MicrosecondLocator"]
    end
    
    subgraph "Base_Ticker_System"
        LOC["ticker.Locator"]
        RRW["rrulewrapper"]
    end
    
    LOC <|-- ADL
    LOC <|-- RRL
    LOC <|-- YRL
    LOC <|-- MRL
    LOC <|-- WRL
    LOC <|-- DRL
    LOC <|-- HRL
    LOC <|-- MIRL
    LOC <|-- SRL
    LOC <|-- MCRL
    
    RRW --> RRL
    ADL --> RRL
```
Sources: `[lib/matplotlib/dates.py:102-158]`, `[lib/matplotlib/dates.py:176-189]()`

### Available Date Locators
- `MicrosecondLocator`: Locate microseconds (`[lib/matplotlib/dates.py:131]()`).
- `SecondLocator`: Locate seconds (`[lib/matplotlib/dates.py:133]()`).
- `MinuteLocator`: Locate minutes (`[lib/matplotlib/dates.py:135]()`).
- `HourLocator`: Locate hours (`[lib/matplotlib/dates.py:137]()`).
- `DayLocator`: Locate specified days of the month (`[lib/matplotlib/dates.py:139]()`).
- `WeekdayLocator`: Locate days of the week (e.g., `MO`, `TU`) with interval support (`[lib/matplotlib/dates.py:141]()`).
- `MonthLocator`: Locate months (`[lib/matplotlib/dates.py:143]()`).
- `YearLocator`: Locate years that are multiples of a base (`[lib/matplotlib/dates.py:145]()`).
- `RRuleLocator`: General date ticking wrapping `dateutil.rrule` via `rrulewrapper` (`[lib/matplotlib/dates.py:147-150]()`).
- `AutoDateLocator`: Automatically selects the best `DateLocator` on autoscale, aligning with sensible tick intervals when `interval_multiples=True` (`[lib/matplotlib/dates.py:152-157]()`).

Sources: `[lib/matplotlib/dates.py:102-158]()`

## Locator Selection by Scale

Different scale types in `lib/matplotlib/scale.py` configure appropriate default locators (`[lib/matplotlib/scale.py:40-43]()`):

| Scale Class (`matplotlib.scale`) | Default Major Locator (`matplotlib.ticker`) | Default Minor Locator (`matplotlib.ticker`) |
|----------------------------------|---------------------------------------------|---------------------------------------------|
| `LinearScale`                    | `AutoLocator`                               | `AutoMinorLocator`                          |
| `LogScale`                       | `LogLocator`                                | `LogLocator` (with `subs`)                  |
| `SymmetricalLogScale`            | `SymmetricalLogLocator`                     | `SymmetricalLogLocator` (with `subs`)       |
| `AsinhScale`                     | `AsinhLocator`                              | `AsinhLocator` (with `subs`)                |
| `LogitScale`                     | `LogitLocator`                              | `LogitLocator` (`minor=True`)               |

Sources: `[lib/matplotlib/scale.py:40-43]`, `[lib/matplotlib/scale.py:180-191]()`

## Usage Patterns

### Setting Locators on Axes
```python
# Direct assignment
ax.xaxis.set_major_locator(MultipleLocator(5))
ax.xaxis.set_minor_locator(AutoMinorLocator())

# Via scale
ax.set_xscale('log')
```
*Note:* Locator instances should not be shared across multiple axes or Axis instances (`[lib/matplotlib/ticker.py:70-82]()`). Instantiate a new locator object for each axis.

Sources: `[lib/matplotlib/ticker.py:61-82]()`

## Autoscaling Behavior

Locators control axis limits via `view_limits(vmin, vmax)` (`[lib/matplotlib/ticker.py:1656-1673]()`). Under `'data'` mode, exact data bounds are preserved, whereas `'round_numbers'` expands limits to clean multiples based on the locator (`[lib/matplotlib/tests/test_ticker.py:107-132]()`).

Sources: `[lib/matplotlib/ticker.py:1656-1673]`, `[lib/matplotlib/tests/test_ticker.py:107-132]()`

## Creating Custom Locators

Subclass `Locator` (`[lib/matplotlib/ticker.py:55-58]`, `[lib/matplotlib/ticker.py:1597-1673]()`) and override `tick_values(vmin, vmax)`:

```python
class CustomLocator(Locator):
    def __init__(self, base=1.0):
        self.base = base
    
    def tick_values(self, vmin, vmax):
        if vmax < vmin:
            vmin, vmax = vmax, vmin
        return np.arange(vmin, vmax, self.base)
```
Sources: `[lib/matplotlib/ticker.py:55-58]`, `[lib/matplotlib/ticker.py:1597-1673]()`

## Internal Implementation Details
- `Locator.MAXTICKS = 1000` prevents infinite loops and memory exhaustion by raising a `RuntimeError` if exceeded (`[lib/matplotlib/ticker.py:1638-1654]()`).
- `_DummyAxis` supplies interval properties when locators operate outside an active `Axis` (`[lib/matplotlib/ticker.py:160-186]()`).

Sources: `[lib/matplotlib/ticker.py:160-186]`, `[lib/matplotlib/ticker.py:1638-1654]()`

## Testing Strategy
The test suite in `lib/matplotlib/tests/test_ticker.py` and `lib/matplotlib/tests/test_dates.py` validates basic tick generation (`tick_values`), view limits, edge cases (singular and negative intervals), and date/scale integrations (`[lib/matplotlib/tests/test_ticker.py:17-826]()`, `[lib/matplotlib/tests/test_dates.py:1-150]()`).

Sources: `[lib/matplotlib/tests/test_ticker.py:17-826]`, `[lib/matplotlib/tests/test_dates.py:1-150]()`

---

# Page: Tick Formatters

# Tick Formatters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/matplotlib/category.py](lib/matplotlib/category.py)
- [lib/matplotlib/dates.py](lib/matplotlib/dates.py)
- [lib/matplotlib/scale.py](lib/matplotlib/scale.py)
- [lib/matplotlib/tests/test_category.py](lib/matplotlib/tests/test_category.py)
- [lib/matplotlib/tests/test_dates.py](lib/matplotlib/tests/test_dates.py)
- [lib/matplotlib/tests/test_datetime.py](lib/matplotlib/tests/test_datetime.py)
- [lib/matplotlib/tests/test_scale.py](lib/matplotlib/tests/test_scale.py)
- [lib/matplotlib/tests/test_ticker.py](lib/matplotlib/tests/test_ticker.py)
- [lib/matplotlib/tests/test_units.py](lib/matplotlib/tests/test_units.py)
- [lib/matplotlib/ticker.py](lib/matplotlib/ticker.py)
- [lib/matplotlib/units.py](lib/matplotlib/units.py)

</details>



## Purpose and Scope

This document describes the tick formatter system in Matplotlib, which converts numeric tick values into string labels displayed on plot axes. Formatters work in conjunction with tick locators (see [Tick Locators](#5.3)), which determine tick positions, and are configured by scale classes (see [Scales and Axis Transformations](#5.5)) or unit conversion interfaces (see [Units and Categorical Data](#5.6)), which set appropriate default formatters for dates, categories, and numeric scales.

Formatters operate on individual tick values and their positions to generate label strings, with access to the complete set of tick locations and axis view limits to make context-aware formatting decisions.

Sources: [lib/matplotlib/ticker.py:1-131](), [lib/matplotlib/dates.py:1-174](), [lib/matplotlib/category.py:1-11]()

## Formatter Base Class and Interface

All numeric and general formatters inherit from `Formatter` [lib/matplotlib/ticker.py:199-260](), which defines the core interface:

```python
class Formatter(TickHelper):
    """Create a string based on a tick value and location."""
    locs = []  # All tick locations
    
    def __call__(self, x, pos=None):
        """Return the format for tick value x at position pos."""
        raise NotImplementedError('Derived must override')
    
    def format_ticks(self, values):
        """Return the tick labels for all ticks at once."""
        self.set_locs(values)
        return [self(value, i) for i, value in enumerate(values)]
    
    def set_locs(self, locs):
        """Set the locations of the ticks."""
        self.locs = locs
```

The `__call__` method is the primary formatting interface, taking a tick value `x` and optional position `pos`, returning a string. The `set_locs` method is called before formatting to provide all tick locations, enabling formatters to make context-aware decisions about precision and notation.

Sources: [lib/matplotlib/ticker.py:199-260]()

## Formatter Class Hierarchy & Code Entity Mapping

The diagram below bridges natural language concepts of formatting categories to their precise code entities across `lib/matplotlib/ticker.py`, `lib/matplotlib/dates.py`, and `lib/matplotlib/category.py`.

```mermaid
graph TB
    subgraph "Natural Language & Code Mapping"
        NL_Scalar["Scalar Formatting System"] --> Code_Scalar["matplotlib.ticker.ScalarFormatter"]
        NL_Log["Logarithmic Formatting System"] --> Code_Log["matplotlib.ticker.LogFormatterSciNotation"]
        NL_Date["Date Formatting System"] --> Code_Date["matplotlib.dates.AutoDateFormatter"]
        NL_Category["Categorical Formatting System"] --> Code_Category["matplotlib.category.StrCategoryFormatter"]
    end

    subgraph "Inheritance Hierarchy"
        TickHelper["matplotlib.ticker.TickHelper"] --> Formatter["matplotlib.ticker.Formatter"]
        Formatter --> Code_Scalar
        Formatter --> Code_Log
        Formatter --> Code_Category
        DatesBase["matplotlib.dates.DateFormatter"] --> Code_Date
    end
```

Sources: [lib/matplotlib/ticker.py:148-157](), [lib/matplotlib/ticker.py:199-1523](), [lib/matplotlib/dates.py:164-174](), [lib/matplotlib/category.py:139-168]()

## Generic Formatter Classes

### NullFormatter

`NullFormatter` [lib/matplotlib/ticker.py:263-268]() always returns an empty string, effectively suppressing tick labels. Commonly used for minor ticks or when custom tick rendering is required.

```python
formatter = NullFormatter()
ax.xaxis.set_minor_formatter(formatter)
```

### FixedFormatter

`FixedFormatter` [lib/matplotlib/ticker.py:271-302]() returns fixed strings based solely on tick position (index), ignoring the actual tick value. Must be used with `FixedLocator` to ensure labels align with positions.

```python
formatter = FixedFormatter(['Low', 'Medium', 'High'])
ax.xaxis.set_major_formatter(formatter)
```

### FuncFormatter

`FuncFormatter` [lib/matplotlib/ticker.py:305-330]() delegates formatting to a user-supplied function:

```python
def format_func(value, pos):
    """Custom formatting function."""
    return f'${value:.2f}'

formatter = FuncFormatter(format_func)
ax.xaxis.set_major_formatter(formatter)
```

The function receives the tick value and position, returning a formatted string. Axes also accept functions directly: `ax.xaxis.set_major_formatter(format_func)`, which internally creates a `FuncFormatter`.

### FormatStrFormatter

`FormatStrFormatter` [lib/matplotlib/ticker.py:333-354]() uses old-style Python `%` formatting with a single format specifier:

```python
formatter = FormatStrFormatter('%1.2f')  # Two decimal places
ax.xaxis.set_major_formatter(formatter)
```

This formatter does not respect `rcParams['axes.unicode_minus']` and uses ASCII dashes for negative numbers.

### StrMethodFormatter

`StrMethodFormatter` [lib/matplotlib/ticker.py:369-394]() uses Python's `str.format()` method with keywords `x` (value) and `pos` (position):

```python
formatter = StrMethodFormatter('{x:.2f}')
ax.xaxis.set_major_formatter(formatter)
```

This formatter respects `rcParams['axes.unicode_minus']` and can be set directly as a string: `ax.xaxis.set_major_formatter('{x:.2f}')`.

Sources: [lib/matplotlib/ticker.py:263-394]()

## ScalarFormatter

`ScalarFormatter` [lib/matplotlib/ticker.py:397-846]() is the default formatter for linear scales, providing automatic formatting with offset notation, scientific notation, and precision selection based on tick spacing.

### Formatting Modes

```mermaid
graph TB
    ScalarFormatter["matplotlib.ticker.ScalarFormatter"]
    
    OffsetMode["Offset Notation<br/>Enabled: useOffset=True"]
    SciMode["Scientific Notation<br/>Controlled by: _scientific, _powerlimits"]
    FloatMode["Floating-Point Notation<br/>Fallback mode"]
    
    ComputeOffset["matplotlib.ticker.ScalarFormatter._compute_offset()"]
    SetOrderMag["matplotlib.ticker.ScalarFormatter._set_order_of_magnitude()"]
    SetFormat["matplotlib.ticker.ScalarFormatter._set_format()"]
    
    GetOffset["matplotlib.ticker.ScalarFormatter.get_offset()"]
    Call["matplotlib.ticker.ScalarFormatter.__call__()"]
    
    ScalarFormatter --> OffsetMode
    ScalarFormatter --> SciMode
    ScalarFormatter --> FloatMode
    
    OffsetMode --> ComputeOffset
    SciMode --> SetOrderMag
    FloatMode --> SetFormat
    
    ComputeOffset --> GetOffset
    SetOrderMag --> GetOffset
    SetFormat --> Call
```

### Key Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `useOffset` | bool/float | rcParam | Enable automatic offset notation or set explicit offset |
| `useMathText` | bool | rcParam | Format scientific notation with mathtext (e.g., $1.2 \times 10^3$) |
| `useLocale` | bool | rcParam | Use locale settings for decimal separators |
| `usetex` | bool | rcParam | Use TeX for rendering numbers |

### Offset vs Scientific Notation

ScalarFormatter distinguishes between two types of notation [lib/matplotlib/ticker.py:422-448]():

- **Offset notation**: Separates an additive constant (e.g., values `1000000, 1000002, 1000004` displayed as `0, 2, 4` with `+1e6` at axis edge)
- **Scientific notation**: Separates a multiplicative factor (e.g., values displayed as `0, 2e6, 4e6` with `×10⁶` implied)

The offset string always has a `+` or `-` prefix to distinguish it from order-of-magnitude notation.

### Precision Selection

ScalarFormatter automatically selects precision through `_set_format()` [lib/matplotlib/ticker.py:814-845]():

1. Calculate tick spacing in transformed coordinates
2. Estimate required significant figures based on spacing
3. Refine by checking if rounding produces distinct labels
4. Generate format string (e.g., `'%1.3f'`)

Sources: [lib/matplotlib/ticker.py:397-846](), [lib/matplotlib/scale.py:180-191]()

## Log Scale Formatters

### LogFormatter Base Class

`LogFormatter` [lib/matplotlib/ticker.py:848-1013]() is the base class for formatting logarithmic scales, with subsetting logic to prevent label crowding:

```mermaid
graph TB
    SetLocs["matplotlib.ticker.LogFormatter.set_locs()"]
    
    CheckThresh["Check minor_thresholds<br/>(subset, all)<br/>Default: (1, 0.4)"]
    
    LabelAll["Label all ticks<br/>_sublabels = set(1..base)"]
    LabelSubset["Label subset<br/>_sublabels = {1, 2, 3, 4, 6, 10}"]
    LabelBase["Label only base powers<br/>_sublabels = {1}"]
    
    Call["matplotlib.ticker.LogFormatter.__call__()"]
    
    SetLocs --> CheckThresh
    CheckThresh -->|"Few major ticks<br/>Narrow range"| LabelAll
    CheckThresh -->|"Medium range"| LabelSubset
    CheckThresh -->|"Many major ticks<br/>Wide range"| LabelBase
    
    LabelAll --> Call
    LabelSubset --> Call
    LabelBase --> Call
```

The `minor_thresholds` parameter `(subset, all)` controls labeling [lib/matplotlib/ticker.py:863-878]():
- **subset**: Maximum number of major ticks for which to label minor ticks
- **all**: Axis range threshold (in decades) below which all minor ticks are labeled

### LogFormatterSciNotation

`LogFormatterSciNotation` [lib/matplotlib/ticker.py:1063-1095]() formats values in scientific notation: `1e0, 1e1, 1e2, ...`. This is the default formatter for log scales.

### LogFormatterMathtext

`LogFormatterMathtext` [lib/matplotlib/ticker.py:1039-1061]() uses mathtext rendering: $10^0, 10^1, 10^2, ...$. Useful when `text.usetex` is False but mathematical notation is desired.

### LogFormatterExponent

`LogFormatterExponent` [lib/matplotlib/ticker.py:1015-1037]() formats only the exponent: `0, 1, 2, ...` (omitting the base). Appropriate when the base is obvious from context.

Sources: [lib/matplotlib/ticker.py:848-1095](), [lib/matplotlib/scale.py:377-384]()

## Date Formatters

Matplotlib provides date formatters in `matplotlib.dates` [lib/matplotlib/dates.py:164-174]() to handle time-series data conversion from internal numeric representations (days since epoch) to calendar dates:

- `DateFormatter` [lib/matplotlib/dates.py:173-174](): Wraps Python's `datetime.datetime.strftime` format strings to format ticks using a user-specified pattern.
- `AutoDateFormatter`: Automatically selects an appropriate format string based on the current tick interval and axis span.
- `ConciseDateFormatter`: Produces compact date labels by showing larger time units (years, months) only when they change or at the first tick, reducing visual clutter on time axes.

Sources: [lib/matplotlib/dates.py:164-174]()

## Categorical Formatters

The `matplotlib.category` module provides string category formatters [lib/matplotlib/category.py:139-168]() used when plotting string categorical data (e.g., `ax.plot(['a', 'b', 'c'], [1, 2, 3])`):

- `StrCategoryFormatter`: Maps integer coordinates back to their corresponding string category labels using an internal mapping dictionary managed by `UnitData` [lib/matplotlib/category.py:139-168]().

```python
class StrCategoryFormatter(ticker.Formatter):
    def __init__(self, units_mapping):
        self._units = units_mapping

    def format_ticks(self, values):
        r_mapping = {v: self._text(k) for k, v in self._units.items()}
        return [r_mapping.get(round(val), '') for val in values]
```

Sources: [lib/matplotlib/category.py:139-168]()

## Specialized Formatters

### LogitFormatter

`LogitFormatter` [lib/matplotlib/ticker.py:1097-1315]() formats tick labels for logit scales (which map [0,1] to [-∞,∞]):

```mermaid
graph TB
    Init["matplotlib.ticker.LogitFormatter"]
    
    OneHalf["one_half parameter<br/>Default: r'\frac{1}{2}'"]
    UseOverline["use_overline parameter<br/>Use 1-x notation"]
    
    FormatFrac["matplotlib.ticker.LogitFormatter._format_as_%-or-lnot()"]
    
    Minor["minor=False"]
    MinorTrue["minor=True"]
    
    Init --> OneHalf
    Init --> UseOverline
    Init --> Minor
    Init --> MinorTrue
    
    OneHalf --> FormatFrac
    UseOverline --> FormatFrac
```

Key features [lib/matplotlib/ticker.py:1122-1187]():
- Formats 0.5 using customizable mathtext (default: $\frac{1}{2}$)
- Formats values near 0 as fractions: $\frac{1}{10}, \frac{1}{100}$
- Formats values near 1 as complements: $1-\frac{1}{10}$ or $\overline{\frac{1}{10}}$
- Minor ticks labeled selectively to avoid crowding

### EngFormatter

`EngFormatter` [lib/matplotlib/ticker.py:1317-1399]() formats values in engineering notation (powers of 10³):

```python
formatter = EngFormatter(unit='Hz', places=1)
# Formats: 1.0 kHz, 1.5 kHz, 2.0 kHz
```

Key parameters:
- `unit`: Unit string appended to values
- `places`: Decimal places (default: None for automatic)
- `sep`: Separator between number and unit (default: space)

Engineering prefixes: f, p, n, µ, m, (none), k, M, G, T, P, E.

### PercentFormatter

`PercentFormatter` [lib/matplotlib/ticker.py:1401-1523]() converts values to percentages:

```python
# If data is in [0, 1]
formatter = PercentFormatter(xmax=1.0)  # 0.5 → 50%

# If data is in [0, 100]
formatter = PercentFormatter(xmax=100)  # 50 → 50%
```

Parameters:
- `xmax`: Value corresponding to 100% (default: 100)
- `decimals`: Decimal places (default: None for automatic)
- `symbol`: Percent symbol (default: '%')
- `is_latex`: Whether to escape LaTeX special characters

Sources: [lib/matplotlib/ticker.py:1097-1523](), [lib/matplotlib/scale.py:773-790]()

## Formatter Usage and Configuration

### Setting Formatters on Axes

```mermaid
graph LR
    Axis["matplotlib.axis.Axis<br/>(XAxis or YAxis)"]
    
    SetMajor["matplotlib.axis.Axis.set_major_formatter()"]
    SetMinor["matplotlib.axis.Axis.set_minor_formatter()"]
    
    FormatterObj["Formatter object"]
    StringFmt["String (creates StrMethodFormatter)"]
    FuncFmt["Function (creates FuncFormatter)"]
    
    Axis --> SetMajor
    Axis --> SetMinor
    
    SetMajor --> FormatterObj
    SetMajor --> StringFmt
    SetMajor --> FuncFmt
    
    SetMinor --> FormatterObj
    SetMinor --> StringFmt
    SetMinor --> FuncFmt
```

Axes provide convenience methods that accept multiple input types [lib/matplotlib/ticker.py:122-126]():

```python
# Explicit formatter object
ax.xaxis.set_major_formatter(ScalarFormatter())

# String (creates StrMethodFormatter)
ax.xaxis.set_major_formatter('{x:.2f}')

# Function (creates FuncFormatter)
ax.xaxis.set_major_formatter(lambda x, pos: f'{x:.1f}')
```

### Scale-Specific Defaults

Each scale type sets appropriate default formatters through `set_default_locators_and_formatters()`:

| Scale | Major Formatter | Minor Formatter |
|-------|----------------|-----------------|
| Linear | `ScalarFormatter` | `NullFormatter` |
| Log | `LogFormatterSciNotation` | `LogFormatterSciNotation(labelOnlyBase=True)` |
| Symlog | `LogFormatterSciNotation` | `NullFormatter` |
| Logit | `LogitFormatter` | `LogitFormatter(minor=True)` |
| Asinh | `LogFormatterSciNotation` (if base>1) or `'{x:.3g}'` | `NullFormatter` |

Sources: [lib/matplotlib/scale.py:100-105](), [lib/matplotlib/scale.py:180-191](), [lib/matplotlib/scale.py:377-384](), [lib/matplotlib/scale.py:550-557](), [lib/matplotlib/scale.py:676-686](), [lib/matplotlib/scale.py:773-790]()

## Formatter Workflow

```mermaid
sequenceDiagram
    participant Axis as matplotlib.axis.Axis
    participant Locator as matplotlib.ticker.Locator
    participant Formatter as matplotlib.ticker.Formatter
    
    Note over Axis: Drawing phase begins
    Axis->>Locator: __call__() - get tick locations
    Locator-->>Axis: tick_values array
    
    Axis->>Formatter: set_locs(tick_values)
    Note over Formatter: Store all locations<br/>for context awareness
    
    loop For each tick
        Axis->>Formatter: __call__(value, pos)
        Formatter->>Formatter: Apply formatting logic
        Formatter-->>Axis: label string
    end
    
    Axis->>Formatter: get_offset()
    Formatter-->>Axis: offset string (if any)
    
    Note over Axis: Render labels and offset
```

**Key steps:**

1. **Locator generates tick positions** - see [Tick Locators](#5.3)
2. **`set_locs()` called** - Provides all tick locations to formatter [lib/matplotlib/ticker.py:237-244]()
3. **Each tick formatted individually** - `__call__(x, pos)` generates label string
4. **Offset retrieved** - `get_offset()` returns any offset/scaling text [lib/matplotlib/ticker.py:234-235]()

Sources: [lib/matplotlib/ticker.py:199-260]()

## Creating Custom Formatters

### Method 1: Derive from Formatter

```python
from matplotlib.ticker import Formatter

class CustomFormatter(Formatter):
    def __call__(self, x, pos=None):
        """Format tick value x."""
        if x == 0:
            return 'Zero'
        elif x > 0:
            return f'+{x:.1f}'
        else:
            return f'{x:.1f}'
```

Override `__call__(self, x, pos=None)` to implement custom formatting logic. Optionally override `set_locs(self, locs)` for context-aware formatting [lib/matplotlib/ticker.py:55-58](), [lib/matplotlib/ticker.py:110-112]().

### Method 2: Use FuncFormatter

```python
def custom_format(value, pos):
    """Custom formatting function."""
    if value >= 1e6:
        return f'{value/1e6:.1f}M'
    elif value >= 1e3:
        return f'{value/1e3:.1f}k'
    return f'{value:.0f}'

formatter = FuncFormatter(custom_format)
ax.xaxis.set_major_formatter(formatter)
```

### Method 3: Direct Function Assignment

```python
ax.xaxis.set_major_formatter(lambda x, pos: f'${x:.2f}')
```

Sources: [lib/matplotlib/ticker.py:55-58](), [lib/matplotlib/ticker.py:110-112](), [lib/matplotlib/ticker.py:305-330]()

## Unicode Minus Sign Handling

Formatters can use the proper Unicode minus sign (U+2212: −) instead of ASCII hyphen-minus (U+002D: -) for typographical correctness. The `fix_minus()` static method [lib/matplotlib/ticker.py:246-256]() performs this replacement when `rcParams['axes.unicode_minus']` is True:

```python
def fix_minus(s):
    """Replace hyphen with Unicode minus if enabled."""
    return (s.replace('-', '\N{MINUS SIGN}')
            if mpl.rcParams['axes.unicode_minus']
            else s)
```

Formatters that respect this setting:
- `StrMethodFormatter` (via `_UnicodeMinusFormat` [lib/matplotlib/ticker.py:357-366]())
- `ScalarFormatter` (via `fix_minus()` calls)
- `LogFormatter` subclasses

Formatters that do not respect this setting:
- `FormatStrFormatter` (uses raw `%` formatting)
- Custom formatters (unless explicitly implemented)

Sources: [lib/matplotlib/ticker.py:246-256](), [lib/matplotlib/ticker.py:357-366]()

## Integration with Tests

The test suite extensively validates formatter behavior:

**Test Coverage:**
- Offset computation for various value ranges [lib/matplotlib/tests/test_ticker.py:754-785]()
- Scientific notation threshold logic [lib/matplotlib/tests/test_ticker.py:792-802]()
- Locale-aware formatting [lib/matplotlib/tests/test_ticker.py:848-868]()
- Log formatter subsetting behavior [lib/matplotlib/tests/test_ticker.py:1137-1188]()
- Engineering notation prefix selection [lib/matplotlib/tests/test_ticker.py:1375-1419]()
- Percent formatter scaling [lib/matplotlib/tests/test_ticker.py:1422-1490]()
- Date formatters [lib/matplotlib/tests/test_dates.py:1-181]()
- Categorical formatters [lib/matplotlib/tests/test_category.py:137-160]()

Sources: [lib/matplotlib/tests/test_ticker.py:753-1490](), [lib/matplotlib/tests/test_dates.py:1-181](), [lib/matplotlib/tests/test_category.py:137-160]()

---

# Page: Scales and Axis Transformations

# Scales and Axis Transformations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/devel/tag_glossary.rst](doc/devel/tag_glossary.rst)
- [doc/devel/tag_guidelines.rst](doc/devel/tag_guidelines.rst)
- [galleries/examples/scales/custom_scale.py](galleries/examples/scales/custom_scale.py)
- [galleries/examples/subplots_axes_and_figures/secondary_axis.py](galleries/examples/subplots_axes_and_figures/secondary_axis.py)
- [galleries/examples/subplots_axes_and_figures/two_scales.py](galleries/examples/subplots_axes_and_figures/two_scales.py)
- [galleries/examples/ticks/ticklabels_rotation.py](galleries/examples/ticks/ticklabels_rotation.py)
- [lib/matplotlib/axes/_secondary_axes.py](lib/matplotlib/axes/_secondary_axes.py)
- [lib/matplotlib/category.py](lib/matplotlib/category.py)
- [lib/matplotlib/dates.py](lib/matplotlib/dates.py)
- [lib/matplotlib/scale.py](lib/matplotlib/scale.py)
- [lib/matplotlib/tests/baseline_images/test_axes/secondary_xy.png](lib/matplotlib/tests/baseline_images/test_axes/secondary_xy.png)
- [lib/matplotlib/tests/baseline_images/test_constrainedlayout/constrained_layout1.png](lib/matplotlib/tests/baseline_images/test_constrainedlayout/constrained_layout1.png)
- [lib/matplotlib/tests/baseline_images/test_constrainedlayout/constrained_layout10.png](lib/matplotlib/tests/baseline_images/test_constrainedlayout/constrained_layout10.png)
- [lib/matplotlib/tests/baseline_images/test_constrainedlayout/constrained_layout11.png](lib/matplotlib/tests/baseline_images/test_constrainedlayout/constrained_layout11.png)
- [lib/matplotlib/tests/baseline_images/test_constrainedlayout/constrained_layout11rat.png](lib/matplotlib/tests/baseline_images/test_constrainedlayout/constrained_layout11rat.png)
- [lib/matplotlib/tests/baseline_images/test_constrainedlayout/constrained_layout13.png](lib/matplotlib/tests/baseline_images/test_constrainedlayout/constrained_layout13.png)
- [lib/matplotlib/tests/baseline_images/test_constrainedlayout/constrained_layout14.png](lib/matplotlib/tests/baseline_images/test_constrainedlayout/constrained_layout14.png)
- [lib/matplotlib/tests/baseline_images/test_constrainedlayout/constrained_layout15.png](lib/matplotlib/tests/baseline_images/test_constrainedlayout/constrained_layout15.png)
- [lib/matplotlib/tests/baseline_images/test_constrainedlayout/constrained_layout16.png](lib/matplotlib/tests/baseline_images/test_constrainedlayout/constrained_layout16.png)
- [lib/matplotlib/tests/baseline_images/test_constrainedlayout/constrained_layout2.png](lib/matplotlib/tests/baseline_images/test_constrainedlayout/constrained_layout2.png)
- [lib/matplotlib/tests/baseline_images/test_constrainedlayout/constrained_layout3.png](lib/matplotlib/tests/baseline_images/test_constrainedlayout/constrained_layout3.png)
- [lib/matplotlib/tests/baseline_images/test_constrainedlayout/constrained_layout4.png](lib/matplotlib/tests/baseline_images/test_constrainedlayout/constrained_layout4.png)
- [lib/matplotlib/tests/baseline_images/test_constrainedlayout/constrained_layout5.png](lib/matplotlib/tests/baseline_images/test_constrainedlayout/constrained_layout5.png)
- [lib/matplotlib/tests/baseline_images/test_constrainedlayout/constrained_layout9.png](lib/matplotlib/tests/baseline_images/test_constrainedlayout/constrained_layout9.png)
- [lib/matplotlib/tests/baseline_images/test_constrainedlayout/test_colorbar_location.png](lib/matplotlib/tests/baseline_images/test_constrainedlayout/test_colorbar_location.png)
- [lib/matplotlib/tests/baseline_images/test_table/table_auto_column.png](lib/matplotlib/tests/baseline_images/test_table/table_auto_column.png)
- [lib/matplotlib/tests/baseline_images/test_table/table_labels.png](lib/matplotlib/tests/baseline_images/test_table/table_labels.png)
- [lib/matplotlib/tests/baseline_images/test_table/table_zorder.png](lib/matplotlib/tests/baseline_images/test_table/table_zorder.png)
- [lib/matplotlib/tests/baseline_images/test_text/large_subscript_title.png](lib/matplotlib/tests/baseline_images/test_text/large_subscript_title.png)
- [lib/matplotlib/tests/test_category.py](lib/matplotlib/tests/test_category.py)
- [lib/matplotlib/tests/test_dates.py](lib/matplotlib/tests/test_dates.py)
- [lib/matplotlib/tests/test_scale.py](lib/matplotlib/tests/test_scale.py)
- [lib/matplotlib/tests/test_ticker.py](lib/matplotlib/tests/test_ticker.py)
- [lib/matplotlib/tests/test_units.py](lib/matplotlib/tests/test_units.py)
- [lib/matplotlib/ticker.py](lib/matplotlib/ticker.py)
- [lib/matplotlib/units.py](lib/matplotlib/units.py)

</details>



## Purpose and Scope

This document explains the **scale system** and **axis transformations** in Matplotlib, which control how data values are distributed along an axis and how secondary axes relate to parent axes. Scales define non-linear transformations (e.g., logarithmic, symlog, logit, asinh) that map data coordinates to display coordinates. This page covers the `ScaleBase` class hierarchy, built-in scale types, secondary axes (`SecondaryAxis`), transform integration, and scale registration.

For information about tick positioning algorithms, see [Tick Locators](#5.3). For tick label formatting, see [Tick Formatters](#5.4). For underlying geometric transformations, see [Transformation System](#2.4).

Sources: [lib/matplotlib/scale.py:1-30](), [lib/matplotlib/axes/_secondary_axes.py:13-17]()

---

## Architecture Overview

The scale system is built around the `ScaleBase` abstract class, a registration mechanism allowing users to apply scales by name (e.g., `ax.set_xscale('log')`), and secondary axis support via `SecondaryAxis`.

### System-to-Code Architecture Bridge

This diagram bridges natural language scale concepts to their underlying Python code entities in `matplotlib.scale` and `matplotlib.axes`.

```mermaid
graph TB
    subgraph "Natural Language Concepts"
        A["Scale Registration Name"]
        B["Abstract Scale Base"]
        C["Custom Mapping Function"]
        D["Secondary Axis"]
    end
    
    subgraph "Code Entity Space (lib/matplotlib)"
        E["_scale_mapping (lib/matplotlib/scale.py)"]
        F["ScaleBase (lib/matplotlib/scale.py:47)"]
        G["FuncScale & FuncScaleLog (lib/matplotlib/scale.py:236)"]
        H["SecondaryAxis (lib/matplotlib/axes/_secondary_axes.py:13)"]
    end
    
    A --> E
    B --> F
    C --> G
    D --> H
```

Sources: [lib/matplotlib/scale.py:47-67](), [lib/matplotlib/scale.py:236-283](), [lib/matplotlib/axes/_secondary_axes.py:13-16]()

---

## ScaleBase: The Abstract Base Class

Every scale must inherit from `ScaleBase` and implement required methods to define its transform, default locators, formatters, and limit behaviors.

| Method / Attribute | Purpose | Return Type / Value |
|----------------|---------|---------------------|
| `name` | Class attribute identifying the scale name | `str` |
| `get_transform()` | Returns the `.Transform` object converting data to scaled coordinates | `Transform` |
| `set_default_locators_and_formatters(axis)` | Configures default major/minor locators and formatters | `None` |
| `limit_range_for_scale(vmin, vmax, minpos)` | Restricts axis limits to the valid domain | `tuple` |

### ScaleBase Class Structure

```mermaid
classDiagram
    class ScaleBase {
        +__init__(axis)
        +get_transform() Transform
        +set_default_locators_and_formatters(axis)
        +limit_range_for_scale(vmin, vmax, minpos) tuple
        +val_in_range(val) bool|ndarray
    }
    
    class LinearScale {
        +name = "linear"
        +get_transform() IdentityTransform
    }
    
    class LogScale {
        +name = "log"
        +get_transform() LogTransform
    }
    
    ScaleBase <|-- LinearScale
    ScaleBase <|-- LogScale
```

Sources: [lib/matplotlib/scale.py:47-135]()

---

## Scale Registration and Factory System

Scales are registered in the internal `_scale_mapping` dictionary and instantiated dynamically via `scale_factory()`.

### Scale Factory Flow

```mermaid
flowchart LR
    A["User Code:<br/>ax.set_xscale('log', base=10)"] --> B["scale_factory('log', axis, base=10)"]
    B --> C["_scale_mapping['log']"]
    C --> D["LogScale class"]
    D --> E["LogScale instance"]
    E --> F["axis.set_scale(scale)"]
    
    G["register_scale(CustomScale)"] --> H["_scale_mapping['custom']<br/>= CustomScale"]
```

Sources: [lib/matplotlib/scale.py:802-841]()

---

## Built-In Scale Types

Matplotlib provides built-in scales mapped through transformations:

| Scale Name | Class | Transform | Inverted Transform |
|------------|-------|-----------|--------------------|
| `"asinh"` | `AsinhScale` | `AsinhTransform` | `InvertedAsinhTransform` |
| `"function"` | `FuncScale` | `FuncTransform` | `FuncTransform` |
| `"functionlog"` | `FuncScaleLog` | `FuncTransform` + `LogTransform` | `InvertedLogTransform` + `FuncTransform` |
| `"linear"` | `LinearScale` | `.IdentityTransform` | `.IdentityTransform` |
| `"log"` | `LogScale` | `LogTransform` | `InvertedLogTransform` |
| `"logit"` | `LogitScale` | `LogitTransform` | `LogisticTransform` |
| `"symlog"` | `SymmetricalLogScale` | `SymmetricalLogTransform` | `InvertedSymmetricalLogTransform` |

Sources: [lib/matplotlib/scale.py:10-20]()

---

## Secondary Axes (`SecondaryAxis`)

A secondary axis provides an auxiliary scale/coordinate mapping relative to a parent axis (e.g., converting Celsius to Fahrenheit or radians to degrees) using forward and inverse functions or transforms [lib/matplotlib/axes/_secondary_axes.py:13-17](), [galleries/examples/subplots_axes_and_figures/secondary_axis.py:6-15]().

### SecondaryAxis Class Architecture

```mermaid
classDiagram
    class _AxesBase {
        +set_xticks()
        +set_yticks()
    }
    
    class SecondaryAxis {
        -_functions: tuple
        -_parent: Axes
        -_orientation: str
        +__init__(parent, orientation, location, functions, transform)
        +set_location(location, transform)
        +set_functions(functions)
        +set_alignment(align)
    }
    
    _AxesBase <|-- SecondaryAxis
```

Sources: [lib/matplotlib/axes/_secondary_axes.py:13-173]()

---

## Transform System Integration

Scale transformations inherit from `.Transform` (defined in `matplotlib.transforms`) and maintain 1D input/output dimensions.

### Transform Code Hierarchy

```mermaid
graph TB
    subgraph "matplotlib.transforms"
        A["Transform"]
    end
    
    subgraph "matplotlib.scale"
        B["LogTransform"]
        C["SymmetricalLogTransform"]
        D["AsinhTransform"]
        E["LogitTransform"]
        F["FuncTransform"]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    A --> F
    
    B -->|inverted()| G["InvertedLogTransform"]
    C -->|inverted()| H["InvertedSymmetricalLogTransform"]
    D -->|inverted()| I["InvertedAsinhTransform"]
    E -->|inverted()| J["LogisticTransform"]
```

Sources: [lib/matplotlib/scale.py:44-45](), [lib/matplotlib/scale.py:285-341]()

---

## Locators and Formatters for Scales

Each scale class configures appropriate tick locators and formatters via `set_default_locators_and_formatters(axis)` [lib/matplotlib/scale.py:100-105](). For example, `LogScale` utilizes `LogLocator` and `LogFormatterSciNotation` [lib/matplotlib/scale.py:40-43](), while categorical scales use `StrCategoryLocator` and `StrCategoryFormatter` [lib/matplotlib/category.py:84-85]().

Sources: [lib/matplotlib/scale.py:40-43](), [lib/matplotlib/category.py:84-85]()

---

## Axis Limit Handling

Scales validate and restrict view limits using `limit_range_for_scale(vmin, vmax, minpos)` [lib/matplotlib/scale.py:107-115](). For instance, logarithmic and logit scales restrict their domains to strictly positive numbers or open intervals `(0, 1)` to prevent undefined mathematical operations.

Sources: [lib/matplotlib/scale.py:107-115]()

---

## Creating Custom Scales

Custom scales inherit from `ScaleBase` [lib/matplotlib/scale.py:47-67](), implement `get_transform()` and `set_default_locators_and_formatters()`, and are registered using `register_scale()` [lib/matplotlib/scale.py:27-29](). The optional `@_make_axis_parameter_optional` decorator ensures backward compatibility for constructors accepting or omitting the `axis` parameter [lib/matplotlib/scale.py:137-172]().

Sources: [lib/matplotlib/scale.py:47-67](), [lib/matplotlib/scale.py:137-172]()

---

## Testing and Validation

The scale and secondary axis subsystems are validated via test suites in `lib/matplotlib/tests/test_scale.py` [lib/matplotlib/tests/test_scale.py:1-213]() and `lib/matplotlib/tests/test_units.py` [lib/matplotlib/tests/test_units.py:1-199](), covering transform round-trips, nan/mask propagation, optional constructor signatures, and rendering parity.

Sources: [lib/matplotlib/tests/test_scale.py:23-213](), [lib/matplotlib/tests/test_units.py:1-199]()

---

## Summary

Matplotlib's scale and transformation architecture provides:
1. An abstract base class (`ScaleBase`) for separable 1D coordinate transformations [lib/matplotlib/scale.py:47-51]().
2. Built-in scales (`log`, `symlog`, `logit`, `asinh`, `function`, `functionlog`) [lib/matplotlib/scale.py:10-20]().
3. Secondary axes (`SecondaryAxis`) for coupled auxiliary axes [lib/matplotlib/axes/_secondary_axes.py:13-17]().
4. Automatic configuration of locators and formatters [lib/matplotlib/scale.py:100-105]().
5. Seamless extensibility via custom scale classes and registration [lib/matplotlib/scale.py:27-29]().

Sources: [lib/matplotlib/scale.py:10-67](), [lib/matplotlib/axes/_secondary_axes.py:13-17]()

---

# Page: Units and Categorical Data

# Units and Categorical Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/matplotlib/category.py](lib/matplotlib/category.py)
- [lib/matplotlib/dates.py](lib/matplotlib/dates.py)
- [lib/matplotlib/scale.py](lib/matplotlib/scale.py)
- [lib/matplotlib/testing/jpl_units/Duration.py](lib/matplotlib/testing/jpl_units/Duration.py)
- [lib/matplotlib/testing/jpl_units/Epoch.py](lib/matplotlib/testing/jpl_units/Epoch.py)
- [lib/matplotlib/testing/jpl_units/EpochConverter.py](lib/matplotlib/testing/jpl_units/EpochConverter.py)
- [lib/matplotlib/testing/jpl_units/StrConverter.py](lib/matplotlib/testing/jpl_units/StrConverter.py)
- [lib/matplotlib/testing/jpl_units/UnitDbl.py](lib/matplotlib/testing/jpl_units/UnitDbl.py)
- [lib/matplotlib/testing/jpl_units/UnitDblConverter.py](lib/matplotlib/testing/jpl_units/UnitDblConverter.py)
- [lib/matplotlib/testing/jpl_units/UnitDblFormatter.py](lib/matplotlib/testing/jpl_units/UnitDblFormatter.py)
- [lib/matplotlib/testing/jpl_units/__init__.py](lib/matplotlib/testing/jpl_units/__init__.py)
- [lib/matplotlib/tests/test_category.py](lib/matplotlib/tests/test_category.py)
- [lib/matplotlib/tests/test_dates.py](lib/matplotlib/tests/test_dates.py)
- [lib/matplotlib/tests/test_scale.py](lib/matplotlib/tests/test_scale.py)
- [lib/matplotlib/tests/test_ticker.py](lib/matplotlib/tests/test_ticker.py)
- [lib/matplotlib/tests/test_units.py](lib/matplotlib/tests/test_units.py)
- [lib/matplotlib/ticker.py](lib/matplotlib/ticker.py)
- [lib/matplotlib/units.py](lib/matplotlib/units.py)

</details>



The purpose and scope of this document is to detail Matplotlib's unit conversion and categorical data subsystems. These mechanisms allow non-numeric or custom data types—such as physical quantities, date-times, strings, and custom user classes—to be automatically converted into numeric arrays suitable for plotting by the core scene graph and transformation pipeline.

---

## 1. Unit Conversion Registry and ConversionInterface

Matplotlib does not assume a built-in type system beyond standard numeric types and masked arrays. Instead, it delegates custom type handling to `matplotlib.units`, which defines a global registry and a minimal interface contract that third-party libraries implement.

### The Registry Class

The `Registry` class inherits from Python's built-in `dict` and maps data types to their corresponding conversion handlers (`[lib/matplotlib/units.py:161-191]`). When data is passed to plotting methods, Matplotlib queries the global `registry` instance to obtain a suitable converter via `Registry.get_converter(x)` (`[lib/matplotlib/units.py:164-191]`).

`Registry.get_converter` handles unpacking of wrapped objects (such as Pandas or xarray structures) via `cbook._unpack_to_numpy` (`[lib/matplotlib/units.py:167-167]`), inspects the Method Resolution Order (`__mro__`) of the data type (`[lib/matplotlib/units.py:177-181]`), and inspects finite elements in case of nested iterables (`[lib/matplotlib/units.py:182-190]`).

### ConversionInterface and AxisInfo

The abstract base class `ConversionInterface` defines the mandatory static methods required for a unit converter (`[lib/matplotlib/units.py:108-133]`). Subclasses must implement:
- `axisinfo(unit, axis)`: Returns an `AxisInfo` instance providing default locators, formatters, axis labels, and default limits (`[lib/matplotlib/units.py:114-117]()`).
- `default_units(x, axis)`: Infers and returns the default unit for a given data sample (`[lib/matplotlib/units.py:120-122]()`).
- `convert(obj, unit, axis)`: Converts custom objects or sequences into scalar or array types digestible by NumPy and Matplotlib's transformation pipeline (`[lib/matplotlib/units.py:125-132]()`).

The `AxisInfo` class encapsulates default axis configuration properties (`[lib/matplotlib/units.py:72-106]()`), including major/minor locators (`majloc`, `minloc`), major/minor formatters (`majfmt`, `minfmt`), default axis text (`label`), and default view limits (`default_limits`).

```mermaid
graph TD
    DataInput["User Data Input"] --> GetConv["Registry.get_converter(x)"]
    GetConv --> CheckMRO["Inspect type(x).__mro__"]
    CheckMRO --> MatchConv["ConversionInterface Subclass"]
    MatchConv --> DefUnits["ConversionInterface.default_units()"]
    DefUnits --> AxisInf["ConversionInterface.axisinfo()"]
    AxisInf --> ConvExec["ConversionInterface.convert()"]
    ConvExec --> NumericArray["NumPy Scalar / Array"]

    subcode1["lib/matplotlib/units.py:Registry"]
    subcode2["lib/matplotlib/units.py:ConversionInterface"]
    subcode3["lib/matplotlib/units.py:AxisInfo"]
```
*Diagram 1: Unit Resolution and Conversion Pipeline mapping logical resolution steps to internal code entities.*

Sources: `[lib/matplotlib/units.py:72-195]()`

---

## 2. Categorical Data Handling

Categorical plotting (e.g., plotting strings against numerical values) is implemented as an application of the `matplotlib.units` framework within `matplotlib.category`.

### StrCategoryConverter and UnitData

String categories are converted into integer indices using `StrCategoryConverter`, which implements `ConversionInterface` (`[lib/matplotlib/category.py:26-60]()`). 

The mapping between category labels (strings or bytes) and integer identifiers is managed by the `UnitData` class (`[lib/matplotlib/category.py:169-216]()`). `UnitData` maintains an internal `OrderedDict` (`[lib/matplotlib/category.py:179-179]()`) that assigns sequential integer IDs to unique category strings as they are encountered via `UnitData.update()` (`[lib/matplotlib/category.py:199-216]()`).

### StrCategoryLocator and StrCategoryFormatter

Once categorical strings are mapped to integer coordinates, custom tick positioning and formatting are handled by:
- `StrCategoryLocator`: Inherits from `ticker.Locator` and returns the integer index values corresponding to all unique category mappings (`[lib/matplotlib/category.py:119-137]()`).
- `StrCategoryFormatter`: Inherits from `ticker.Formatter` and maps numeric tick coordinates back to their corresponding string labels via the shared `UnitData` mapping dictionary (`[lib/matplotlib/category.py:139-167]()`).

```mermaid
graph TD
    CatStrings["Categorical Input Strings"] --> UnitDataMap["UnitData.update()"]
    UnitDataMap --> OrderedDictStore["OrderedDict Mapping (str -> int)"]
    OrderedDictStore --> Conv["StrCategoryConverter.convert()"]
    Conv --> NumericIndices["Integer Array Coordinates"]
    OrderedDictStore --> Loc["StrCategoryLocator"]
    OrderedDictStore --> Formatter["StrCategoryFormatter"]
    Loc --> AxisTicks["Axis Major Ticks"]
    Formatter --> AxisLabels["Axis Tick Labels"]

    catcode1["lib/matplotlib/category.py:UnitData"]
    catcode2["lib/matplotlib/category.py:StrCategoryConverter"]
    catcode3["lib/matplotlib/category.py:StrCategoryLocator"]
    catcode4["lib/matplotlib/category.py:StrCategoryFormatter"]
```
*Diagram 2: Categorical Data Mapping Pipeline associating category processing components with code entities.*

Sources: `[lib/matplotlib/category.py:26-216]()`

---

## 3. JPL Units Test Converters

Matplotlib includes a dedicated test utility suite in `matplotlib.testing.jpl_units` to validate custom unit conversion logic under complex user-defined classes (simulating space mission telemetry data types).

### EpochConverter and Duration Handling

The `EpochConverter` class inherits from `ConversionInterface` to provide unit conversion for Monte `Epoch` and `Duration` objects (`[lib/matplotlib/testing/jpl_units/EpochConverter.py:9-94]()`). 
- `EpochConverter.convert()` inspects whether incoming values are `Duration` or `Epoch` instances (`[lib/matplotlib/testing/jpl_units/EpochConverter.py:83-86]()`).
- Durations are converted to fractional days (`[lib/matplotlib/testing/jpl_units/EpochConverter.py:59-70]()`), while Epochs are converted to floating-point Julian date offsets relative to a reference epoch (`jdRef = 1721425.5`) (`[lib/matplotlib/testing/jpl_units/EpochConverter.py:15-16]`, `[lib/matplotlib/testing/jpl_units/EpochConverter.py:44-56]()`).
- `EpochConverter.axisinfo()` configures axes with `AutoDateLocator` and `AutoDateFormatter` to render temporal units correctly (`[lib/matplotlib/testing/jpl_units/EpochConverter.py:18-22]()`).

### UnitDbl Converter

The `UnitDbl` module implements physical quantities with dimension checking across distance (`km`, `m`, `mile`), angle (`rad`, `deg`), and time (`sec`, `min`, `hour`) (`[lib/matplotlib/testing/jpl_units/UnitDbl.py:9-33]()`). `UnitDblConverter` (housed alongside the module) registers these dimensioned objects with the main `matplotlib.units.registry`, ensuring dimensional consistency and automatic scalar extraction during plotting operations.

Sources: `[lib/matplotlib/testing/jpl_units/EpochConverter.py:9-95]`, `[lib/matplotlib/testing/jpl_units/UnitDbl.py:9-180]()`

---

# Page: Extensions and Specialized Plotting

# Extensions and Specialized Plotting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/matplotlib/quiver.py](lib/matplotlib/quiver.py)
- [lib/matplotlib/quiver.pyi](lib/matplotlib/quiver.pyi)
- [lib/matplotlib/tests/baseline_images/test_quiver/barbs_test_flip.png](lib/matplotlib/tests/baseline_images/test_quiver/barbs_test_flip.png)
- [lib/matplotlib/tests/baseline_images/test_quiver/barbs_test_image.png](lib/matplotlib/tests/baseline_images/test_quiver/barbs_test_image.png)
- [lib/matplotlib/tests/baseline_images/test_quiver/quiver_key_pivot.png](lib/matplotlib/tests/baseline_images/test_quiver/quiver_key_pivot.png)
- [lib/matplotlib/tests/baseline_images/test_quiver/quiver_key_xy.png](lib/matplotlib/tests/baseline_images/test_quiver/quiver_key_xy.png)
- [lib/matplotlib/tests/baseline_images/test_quiver/quiver_with_key_test_image.png](lib/matplotlib/tests/baseline_images/test_quiver/quiver_with_key_test_image.png)
- [lib/matplotlib/tests/test_quiver.py](lib/matplotlib/tests/test_quiver.py)
- [lib/mpl_toolkits/axes_grid1/anchored_artists.py](lib/mpl_toolkits/axes_grid1/anchored_artists.py)
- [lib/mpl_toolkits/axes_grid1/axes_divider.py](lib/mpl_toolkits/axes_grid1/axes_divider.py)
- [lib/mpl_toolkits/axes_grid1/axes_grid.py](lib/mpl_toolkits/axes_grid1/axes_grid.py)
- [lib/mpl_toolkits/axes_grid1/axes_rgb.py](lib/mpl_toolkits/axes_grid1/axes_rgb.py)
- [lib/mpl_toolkits/axes_grid1/axes_size.py](lib/mpl_toolkits/axes_grid1/axes_size.py)
- [lib/mpl_toolkits/axes_grid1/inset_locator.py](lib/mpl_toolkits/axes_grid1/inset_locator.py)
- [lib/mpl_toolkits/axes_grid1/parasite_axes.py](lib/mpl_toolkits/axes_grid1/parasite_axes.py)
- [lib/mpl_toolkits/axes_grid1/tests/test_axes_grid1.py](lib/mpl_toolkits/axes_grid1/tests/test_axes_grid1.py)
- [lib/mpl_toolkits/mplot3d/tests/test_legend3d.py](lib/mpl_toolkits/mplot3d/tests/test_legend3d.py)

</details>



## Purpose and Scope

This page provides an overview of Matplotlib's extension architecture and major specialized plotting subsystems. Extensions and toolkits allow users and developers to introduce advanced visualization types, custom coordinate systems, and interactive behaviors while remaining integrated with the core artist and transform hierarchies. 

For deep technical details, implementation specifics, and API references, refer to the child pages:
- [3D Plotting (mplot3d)](#6.1) — Documenting `Axes3D`, 3D artists, projection systems, and view configurations.
- [Interactive Widgets](#6.2) — Documenting `AxesWidget`, selectors, and UI control elements.
- [axes_grid1 and axisartist Toolkits](#6.3) — Documenting axes dividers, inset locators, parasite axes, and ImageGrid.
- [Vector Fields, Streamplots, and Triangulation](#6.4) — Documenting `quiver`, `barbs`, and vector visualization.
- [Animation Framework](#6.5) — Documenting animation classes, writers, and blitting.

Sources: [lib/matplotlib/quiver.py:1-29](), [lib/mpl_toolkits/axes_grid1/axes_grid.py:27-56]()

## Extension Architecture Overview

Matplotlib's extension and toolkit systems build upon core abstractions like `Artist` [lib/matplotlib/artist.py](), `Axes` [lib/matplotlib/axes/_base.py](), and `Transform` [lib/matplotlib/transforms.py](). Toolkits such as `mpl_toolkits.mplot3d` and `mpl_toolkits.axes_grid1` register custom projections or override layout behaviors to support specialized multi-axes layouts and non-standard coordinate geometries.

```mermaid
---
title: "Extension Subsystems and Core Mapping"
---
graph TB
    subgraph "Core Entity Space"
        Artist["matplotlib.artist.Artist"]
        Axes["matplotlib.axes.Axes"]
        Transform["matplotlib.transforms.Transform"]
    end
    
    subgraph "Extension Subsystems"
        Axes3D["mpl_toolkits.mplot3d.axes3d.Axes3D"]
        Divider["mpl_toolkits.axes_grid1.axes_divider.Divider"]
        HostAxes["mpl_toolkits.axes_grid1.parasite_axes.HostAxes"]
        Quiver["matplotlib.quiver.Quiver"]
    end
    
    Axes --> Axes3D
    Axes --> HostAxes
    Divider --> HostAxes
    Artist --> Quiver
    Transform --> Axes3D
```

Sources: [lib/matplotlib/artist.py:1-50](), [lib/mpl_toolkits/mplot3d/axes3d.py:44-54](), [lib/mpl_toolkits/axes_grid1/axes_divider.py:16-26](), [lib/mpl_toolkits/axes_grid1/parasite_axes.py:83-87]()

## 6.1. 3D Plotting (mplot3d)

The `mpl_toolkits.mplot3d` package introduces three-dimensional plotting capabilities into Matplotlib. It defines a custom projection (`projection='3d'`) managed by the `Axes3D` class [lib/mpl_toolkits/mplot3d/axes3d.py:44](), along with specialized 3D artist classes located in the `art3d` module [lib/mpl_toolkits/mplot3d/tests/test_legend3d.py:9]().

```mermaid
---
title: "3D Plotting Component Architecture"
---
graph LR
    subgraph "Code Entity Space"
        ProjRegistry["matplotlib.projections.projection_registry"]
        Axes3D["mpl_toolkits.mplot3d.axes3d.Axes3D"]
        Poly3D["mpl_toolkits.mplot3d.art3d.Poly3DCollection"]
        Line3D["mpl_toolkits.mplot3d.art3d.Line3D"]
    end
    
    ProjRegistry --> Axes3D
    Axes3D --> Poly3D
    Axes3D --> Line3D
```

For complete coverage of view matrices, perspective/orthographic projections, and 3D rendering pipelines, see [3D Plotting (mplot3d)](#6.1).

Sources: [lib/mpl_toolkits/mplot3d/axes3d.py:44-60](), [lib/mpl_toolkits/mplot3d/tests/test_legend3d.py:9-11]()

## 6.2. Interactive Widgets

The `matplotlib.widgets` module provides a platform-agnostic framework for interactive user interface components. All interactive widgets inherit from `Widget` or `AxesWidget` [lib/matplotlib/widgets.py:94-171](), connecting canvas event handling directly to axis domains and callback registries (`cbook.CallbackRegistry`).

```mermaid
---
title: "Widget Hierarchy and Base Classes"
---
graph TB
    subgraph "Code Entity Space"
        Widget["matplotlib.widgets.Widget"]
        AxesWidget["matplotlib.widgets.AxesWidget"]
        Button["matplotlib.widgets.Button"]
        RectangleSelector["matplotlib.widgets.RectangleSelector"]
    end
    
    Widget --> AxesWidget
    AxesWidget --> Button
    AxesWidget --> RectangleSelector
```

For details on state management, event connections, and selector implementations, see [Interactive Widgets](#6.2).

Sources: [lib/matplotlib/widgets.py:66-171]()

## 6.3. axes_grid1 and axisartist Toolkits

The `axes_grid1` toolkit provides helper classes to adjust and coordinate the positions of multiple `Axes` instances at drawing time. Core components include `Divider` [lib/mpl_toolkits/axes_grid1/axes_divider.py:16](), `HostAxes` and `ParasiteAxes` [lib/mpl_toolkits/axes_grid1/parasite_axes.py:8,83](), and `Grid`/`ImageGrid` [lib/mpl_toolkits/axes_grid1/axes_grid.py:27](), which manage complex multi-panel image alignments and colorbar placements.

```mermaid
---
title: "Toolkit Layout and Divider Subsystem"
---
graph TB
    subgraph "Code Entity Space"
        Divider["mpl_toolkits.axes_grid1.axes_divider.Divider"]
        HostAxes["mpl_toolkits.axes_grid1.parasite_axes.HostAxes"]
        Grid["mpl_toolkits.axes_grid1.axes_grid.Grid"]
        RGBAxes["mpl_toolkits.axes_grid1.axes_rgb.RGBAxes"]
    end
    
    Divider --> HostAxes
    Divider --> Grid
    HostAxes --> RGBAxes
```

For details on layout computation, inset locators [lib/mpl_toolkits/axes_grid1/inset_locator.py:1-3](), and parasite axes synchronization, see [axes_grid1 and axisartist Toolkits](#6.3).

Sources: [lib/mpl_toolkits/axes_grid1/axes_divider.py:16-30](), [lib/mpl_toolkits/axes_grid1/parasite_axes.py:8-15](), [lib/mpl_toolkits/axes_grid1/axes_grid.py:27-36](), [lib/mpl_toolkits/axes_grid1/axes_rgb.py:62-68]()

## 6.4. Vector Fields, Streamplots, and Triangulation

Vector field visualization is supported via `Quiver` and `Barbs` in `matplotlib.quiver` [lib/matplotlib/quiver.py:1-15](), which represent vector directions and magnitudes using polygon collections (`mcollections.PolyCollection`) [lib/matplotlib/quiver.py:53-56](). Additional specialized plotting routines cover streamplots, stackplots, and unstructured triangular grid operations.

```mermaid
---
title: "Vector Field Subsystem"
---
graph LR
    subgraph "Code Entity Space"
        PolyCollection["matplotlib.collections.PolyCollection"]
        Quiver["matplotlib.quiver.Quiver"]
        Barbs["matplotlib.quiver.Barbs"]
        QuiverKey["matplotlib.quiver.QuiverKey"]
    end
    
    PolyCollection --> Quiver
    PolyCollection --> Barbs
    Quiver --> QuiverKey
```

For detailed discussion of scaling units, angle calculation modes (`angles='uv'`, `angles='xy'`), and triangulation algorithms, see [Vector Fields, Streamplots, and Triangulation](#6.4).

Sources: [lib/matplotlib/quiver.py:1-58](), [lib/matplotlib/quiver.pyi:14-140]()

## 6.5. Animation Framework

The animation subsystem provides classes to generate sequential frames for dynamic visualizations. It revolves around `Animation` base classes, concrete implementations like `FuncAnimation` and `ArtistAnimation`, and integration with various file writers (such as `ffmpeg` and `pillow`) along with rendering optimizations like blitting.

```mermaid
---
title: "Animation Subsystem Structure"
---
graph TB
    subgraph "Code Entity Space"
        BaseAnim["matplotlib.animation.Animation"]
        FuncAnim["matplotlib.animation.FuncAnimation"]
        ArtistAnim["matplotlib.animation.ArtistAnimation"]
        MovieWriter["matplotlib.animation.MovieWriter"]
    end
    
    BaseAnim --> FuncAnim
    BaseAnim --> ArtistAnim
    BaseAnim --> MovieWriter
```

For complete documentation on frame scheduling, caching, blit lifecycle management, and output formats, see [Animation Framework](#6.5).

Sources: [lib/matplotlib/quiver.py:1-20]()

---

# Page: 3D Plotting (mplot3d)

# 3D Plotting (mplot3d)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/_static/mplot3d_view_angles.png](doc/_static/mplot3d_view_angles.png)
- [doc/api/toolkits/mplot3d.rst](doc/api/toolkits/mplot3d.rst)
- [doc/api/toolkits/mplot3d/faq.rst](doc/api/toolkits/mplot3d/faq.rst)
- [doc/api/toolkits/mplot3d/view_angles.rst](doc/api/toolkits/mplot3d/view_angles.rst)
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

This document describes the `mplot3d` toolkit, which extends matplotlib with 3D plotting capabilities. The toolkit provides specialized classes for creating and rendering 3D visualizations by projecting 3D data onto 2D display surfaces. For information about the core 2D plotting system that mplot3d extends, see [Figure, Axes, and Artist Hierarchy](#2.1). For backend rendering details, see [Backend Architecture](#3.1).

The mplot3d system comprises four main subsystems:
1. **Axes3D** - A 3D axes class that extends the standard `Axes` `[lib/mpl_toolkits/mplot3d/axes3d.py:64-78]()`
2. **art3d** - 3D artist implementations (lines, patches, collections) `[lib/mpl_toolkits/mplot3d/art3d.py:5-8]()`
3. **axis3d** - 3D axis rendering (x, y, z axes) `[lib/mpl_toolkits/mplot3d/axis3d.py:65-66]()`
4. **proj3d** - Projection transformations from 3D world coordinates to 2D display coordinates `[lib/mpl_toolkits/mplot3d/axes3d.py:16-31]()`

Sources: `[lib/mpl_toolkits/mplot3d/axes3d.py:64-78]()`, `[lib/mpl_toolkits/mplot3d/art3d.py:5-8]()`, `[lib/mpl_toolkits/mplot3d/axis3d.py:65-66]()`

## Architecture Overview

The mplot3d toolkit integrates with matplotlib by extending the core `Axes` class and providing specialized 3D artists. The system projects 3D data onto a 2D plane using configurable viewing angles and projection types.

```mermaid
graph TB
    subgraph User_API["User API"]
        PyPlotAPI["pyplot.subplot(projection='3d')"]
        FigAddSubplot["Figure.add_subplot(projection='3d')"]
        Axes3DInit["Axes3D.__init__()"]
    end
    
    subgraph Core_3D["Core 3D Classes"]
        Axes3D["Axes3D<br/>axes3d.py:64<br/>name='3d'"]
        XAxis3D["axis3d.XAxis<br/>axis3d.py:65"]
        YAxis3D["axis3d.YAxis<br/>axis3d.py:65"]
        ZAxis3D["axis3d.ZAxis<br/>axis3d.py:65"]
    end
    
    subgraph Artists_3D["3D Artists (art3d.py)"]
        Line3D["Line3D<br/>art3d.py:226<br/>_verts3d storage"]
        Patch3D["Patch3D<br/>art3d.py:525<br/>_segment3d storage"]
        Text3D["Text3D<br/>art3d.py:124<br/>_dir_vec direction"]
        Collection3D["Collection3D<br/>art3d.py:410<br/>do_3d_projection()"]
        Line3DCollection["Line3DCollection<br/>art3d.py:440<br/>_segments3d"]
        Patch3DCollection["Patch3DCollection<br/>art3d.py:682<br/>depthshade support"]
        Path3DCollection["Path3DCollection<br/>art3d.py:858<br/>scatter plots"]
    end
    
    subgraph Projection["Projection System (proj3d.py)"]
        ProjTransform["proj_transform()<br/>proj3d.py:206"]
        ProjTransformClip["_proj_transform_clip()<br/>proj3d.py:219"]
        ViewAxes["_view_axes()<br/>proj3d.py:49"]
        ViewTransform["_view_transformation_uvw()<br/>proj3d.py:88"]
        PerspTransform["_persp_transformation()<br/>proj3d.py:111"]
        OrthoTransform["_ortho_transformation()<br/>proj3d.py:123"]
    end
    
    subgraph Backend["Backend System"]
        RendererBase["RendererBase<br/>backend_bases.py"]
        DrawPath["renderer.draw_path()"]
        DrawMarkers["renderer.draw_markers()"]
    end
    
    PyPlotAPI --> FigAddSubplot
    FigAddSubplot --> Axes3DInit
    Axes3DInit --> Axes3D
    
    Axes3D -->|"self.xaxis"| XAxis3D
    Axes3D -->|"self.yaxis"| YAxis3D
    Axes3D -->|"self.zaxis"| ZAxis3D
    
    Axes3D -->|"plot()"| Line3D
    Axes3D -->|"add_patch()"| Patch3D
    Axes3D -->|"text()"| Text3D
    Axes3D -->|"scatter()"| Path3DCollection
    
    Collection3D --> Line3DCollection
    Collection3D --> Patch3DCollection
    Collection3D --> Path3DCollection
    
    Line3D -->|"draw()"| ProjTransformClip
    Patch3D -->|"do_3d_projection()"| ProjTransformClip
    Collection3D -->|"do_3d_projection()"| ProjTransform
    XAxis3D -->|"draw()"| ProjTransform
    
    ProjTransform --> ViewAxes
    ProjTransformClip --> ViewAxes
    ViewAxes --> ViewTransform
    ViewTransform -->|"persp"| PerspTransform
    ViewTransform -->|"ortho"| OrthoTransform
    
    Line3D -->|"set_data(xs_2d, ys_2d)"| DrawPath
    Patch3D -->|"_path2d"| DrawPath
    Collection3D -->|"_paths 2D"| DrawPath
    Path3DCollection --> DrawMarkers
    
    DrawPath --> RendererBase
    DrawMarkers --> RendererBase
```

Sources: `[lib/mpl_toolkits/mplot3d/axes3d.py:64-175]`, `[lib/mpl_toolkits/mplot3d/art3d.py:100-1033]`, `[lib/mpl_toolkits/mplot3d/axis3d.py:38-143]`

## Axes3D: The 3D Plotting Canvas

`Axes3D` is the central class for 3D plotting, extending `matplotlib.axes.Axes` to provide a 3D coordinate system `[lib/mpl_toolkits/mplot3d/axes3d.py:64-78]`. It manages the projection matrix, viewing angles, and 3D-specific axis limits.

### Class Structure and Initialization

```mermaid
graph TB
    MatplotlibAxes["matplotlib.axes.Axes<br/>(Base class)"]
    Axes3D["Axes3D<br/>(axes3d.py:64)"]
    
    Axes3D --|"inherits from"--> MatplotlibAxes
    
    subgraph "Key Attributes"
        xy_viewLim["self.xy_viewLim<br/>X-Y view limits (Bbox)"]
        zz_viewLim["self.zz_viewLim<br/>Z view limits (Bbox)"]
        xy_dataLim["self.xy_dataLim<br/>X-Y data limits (Bbox)"]
        zz_dataLim["self.zz_dataLim<br/>Z data limits (Bbox)"]
    end
    
    subgraph "Initialization Parameters"
        elev["elev (default: 30)<br/>Elevation angle"]
        azim["azim (default: -60)<br/>Azimuthal angle"]
        roll["roll (default: 0)<br/>Roll angle"]
        proj_type["proj_type ('persp'/'ortho')"]
        focal_length["focal_length<br/>Camera focal length"]
        box_aspect["box_aspect<br/>Physical dimensions ratio"]
        computed_zorder["computed_zorder<br/>Auto z-ordering"]
    end
    
    Axes3D --> xy_viewLim
    Axes3D --> zz_viewLim
    Axes3D --> xy_dataLim
    Axes3D --> zz_dataLim
    
    elev --> Axes3D
    azim --> Axes3D
    roll --> Axes3D
    proj_type --> Axes3D
    focal_length --> Axes3D
    box_aspect --> Axes3D
    computed_zorder --> Axes3D
```

Sources: `[lib/mpl_toolkits/mplot3d/axes3d.py:64-193]`

### Key Methods

| Method | Purpose | Key Operations | Line Reference |
|--------|---------|----------------|----------------|
| `view_init(elev, azim, roll)` | Set viewing angles | Updates elevation, azimuth, roll angles | `[lib/mpl_toolkits/mplot3d/axes3d.py:1063-1179]()` |
| `set_proj_type(proj_type, focal_length)` | Set projection type | Sets projection style and focal length | `[lib/mpl_toolkits/mplot3d/axes3d.py:994-1061]()` |
| `get_proj()` | Compute projection matrix | Composes world, view, and projection transforms | `[lib/mpl_toolkits/mplot3d/axes3d.py:1181-1253]()` |
| `set_xlim3d(left, right)` | Set x-axis limits | Configures x-axis limits in 3D | `[lib/mpl_toolkits/mplot3d/axes3d.py:794-864]()` |
| `set_ylim3d(bottom, top)` | Set y-axis limits | Configures y-axis limits in 3D | `[lib/mpl_toolkits/mplot3d/axes3d.py:866-936]()` |
| `set_zlim3d(bottom, top)` | Set z-axis limits | Configures z-axis limits in 3D | `[lib/mpl_toolkits/mplot3d/axes3d.py:938-992]()` |
| `draw(renderer)` | Render the 3D axes | Computes projection, sorts artists by z, draws elements | `[lib/mpl_toolkits/mplot3d/axes3d.py:406-464]()` |

Sources: `[lib/mpl_toolkits/mplot3d/axes3d.py:406-1253]`

## 3D Artists (art3d)

The `art3d` module provides 3D-aware artist classes that extend their 2D counterparts. These artists store 3D coordinates and project them to 2D during rendering `[lib/mpl_toolkits/mplot3d/art3d.py:5-8]`.

### Artist Class Hierarchy

```mermaid
graph TB
    subgraph "2D Base Classes"
        Line2D["matplotlib.lines.Line2D"]
        Text2D["matplotlib.text.Text"]
        Patch2D["matplotlib.patches.Patch"]
        Collection2D["matplotlib.collections.Collection"]
        LineCollection2D["matplotlib.collections.LineCollection"]
        PatchCollection2D["matplotlib.collections.PatchCollection"]
        PathCollection2D["matplotlib.collections.PathCollection"]
    end
    
    subgraph "3D Artist Classes (art3d.py)"
        Line3D["Line3D<br/>(art3d.py:226)"]
        Text3D["Text3D<br/>(art3d.py:124)"]
        Patch3D["Patch3D<br/>(art3d.py:525)"]
        PathPatch3D["PathPatch3D<br/>(art3d.py:595)"]
        Collection3D["Collection3D<br/>(art3d.py:410)"]
        Line3DCollection["Line3DCollection<br/>(art3d.py:440)"]
        Patch3DCollection["Patch3DCollection<br/>(art3d.py:682)"]
        Path3DCollection["Path3DCollection<br/>(art3d.py:858)"]
    end
    
    Line2D --> Line3D
    Text2D --> Text3D
    Patch2D --> Patch3D
    Patch2D --> PathPatch3D
    Collection2D --> Collection3D
    LineCollection2D --> Line3DCollection
    PatchCollection2D --> Patch3DCollection
    PathCollection2D --> Path3DCollection
```

Sources: `[lib/mpl_toolkits/mplot3d/art3d.py:100-670]`

### Line3D

`Line3D` extends `Line2D` to store and render 3D line data. It stores 3D vertices in `self._verts3d` and utilizes `proj3d._proj_transform_clip()` for clipping and projection during rendering `[lib/mpl_toolkits/mplot3d/art3d.py:226-364]`.

Sources: `[lib/mpl_toolkits/mplot3d/art3d.py:226-364]`

## 3D Axes System (axis3d)

The `axis3d` module provides 3D-aware axis rendering. Unlike 2D axes, 3D axes must determine which edges of the 3D bounding box are visible and draw axes, ticks, and labels accordingly `[lib/mpl_toolkits/mplot3d/axis3d.py:38-143]`.

### Axis3D Class Structure

```mermaid
graph TB
    MAxisXAxis["matplotlib.axis.XAxis"]
    Axis3D["axis3d.Axis<br/>(axis3d.py:38)"]
    
    MAxisXAxis --> Axis3D
    
    subgraph "Key Components"
        Line["self.line<br/>Axis line (Line2D)"]
        Pane["self.pane<br/>Axis pane (Polygon)"]
    end
    
    Axis3D --> Line
    Axis3D --> Pane
```

Sources: `[lib/mpl_toolkits/mplot3d/axis3d.py:38-186]`

## Projection System (proj3d)

The `proj3d` module implements the mathematical transformations to project 3D world coordinates onto a 2D display plane `[lib/mpl_toolkits/mplot3d/proj3d.py:1-237]`.

### Transformation Pipeline

```mermaid
graph TB
    subgraph World["3D World Coordinates"]
        WorldCoords["User data: (x, y, z)"]
    end
    
    subgraph WorldTrans["World Transformation"]
        WorldFunc["world_transformation()<br/>proj3d.py:10"]
    end
    
    subgraph ViewTrans["View Transformation"]
        ViewAxesFunc["_view_axes()<br/>proj3d.py:49"]
    end
    
    subgraph ProjTrans["Projection Transformation"]
        PerspFunc["_persp_transformation()<br/>proj3d.py:111"]
        OrthoFunc["_ortho_transformation()<br/>proj3d.py:123"]
    end
    
    WorldCoords --> WorldFunc
    WorldFunc --> ViewAxesFunc
    ViewAxesFunc --> PerspFunc
    ViewAxesFunc --> OrthoFunc
```

Sources: `[lib/mpl_toolkits/mplot3d/proj3d.py:10-237]`

## 3D to 2D Rendering Data Flow

The complete rendering pipeline flows from user data input, through 3D artist storage, projection calculations via `proj3d`, sorting by depth (`computed_zorder`), and finally rendering via standard 2D backend paths `[lib/mpl_toolkits/mplot3d/axes3d.py:406-464]`, `[lib/mpl_toolkits/mplot3d/art3d.py:317-332]`.

Sources: `[lib/mpl_toolkits/mplot3d/axes3d.py:406-464]`, `[lib/mpl_toolkits/mplot3d/art3d.py:317-332]`

---

# Page: Interactive Widgets

# Interactive Widgets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ci/mypy-stubtest-allowlist.txt](ci/mypy-stubtest-allowlist.txt)
- [doc/api/next_api_changes/behavior/text_set_font_partial_update.rst](doc/api/next_api_changes/behavior/text_set_font_partial_update.rst)
- [doc/api/next_api_changes/deprecations/31788-AL.rst](doc/api/next_api_changes/deprecations/31788-AL.rst)
- [doc/api/typing_api.rst](doc/api/typing_api.rst)
- [doc/release/next_whats_new/engformatter_locale.rst](doc/release/next_whats_new/engformatter_locale.rst)
- [galleries/examples/shapes_and_collections/ellipse_arrow.py](galleries/examples/shapes_and_collections/ellipse_arrow.py)
- [galleries/users_explain/artists/artist_intro.rst](galleries/users_explain/artists/artist_intro.rst)
- [lib/matplotlib/__init__.pyi](lib/matplotlib/__init__.pyi)
- [lib/matplotlib/artist.pyi](lib/matplotlib/artist.pyi)
- [lib/matplotlib/axes/__init__.pyi](lib/matplotlib/axes/__init__.pyi)
- [lib/matplotlib/axes/_axes.pyi](lib/matplotlib/axes/_axes.pyi)
- [lib/matplotlib/axes/_base.pyi](lib/matplotlib/axes/_base.pyi)
- [lib/matplotlib/axis.pyi](lib/matplotlib/axis.pyi)
- [lib/matplotlib/backend_bases.pyi](lib/matplotlib/backend_bases.pyi)
- [lib/matplotlib/backends/backend_pdf.pyi](lib/matplotlib/backends/backend_pdf.pyi)
- [lib/matplotlib/cm.pyi](lib/matplotlib/cm.pyi)
- [lib/matplotlib/collections.pyi](lib/matplotlib/collections.pyi)
- [lib/matplotlib/colorbar.pyi](lib/matplotlib/colorbar.pyi)
- [lib/matplotlib/figure.pyi](lib/matplotlib/figure.pyi)
- [lib/matplotlib/legend.pyi](lib/matplotlib/legend.pyi)
- [lib/matplotlib/lines.pyi](lib/matplotlib/lines.pyi)
- [lib/matplotlib/mathtext.pyi](lib/matplotlib/mathtext.pyi)
- [lib/matplotlib/offsetbox.pyi](lib/matplotlib/offsetbox.pyi)
- [lib/matplotlib/patches.pyi](lib/matplotlib/patches.pyi)
- [lib/matplotlib/patheffects.pyi](lib/matplotlib/patheffects.pyi)
- [lib/matplotlib/projections/polar.pyi](lib/matplotlib/projections/polar.pyi)
- [lib/matplotlib/rcsetup.pyi](lib/matplotlib/rcsetup.pyi)
- [lib/matplotlib/sankey.pyi](lib/matplotlib/sankey.pyi)
- [lib/matplotlib/spines.pyi](lib/matplotlib/spines.pyi)
- [lib/matplotlib/table.pyi](lib/matplotlib/table.pyi)
- [lib/matplotlib/testing/widgets.py](lib/matplotlib/testing/widgets.py)
- [lib/matplotlib/tests/baseline_images/test_widgets/check_radio_buttons.png](lib/matplotlib/tests/baseline_images/test_widgets/check_radio_buttons.png)
- [lib/matplotlib/tests/test_typing.py](lib/matplotlib/tests/test_typing.py)
- [lib/matplotlib/tests/test_widgets.py](lib/matplotlib/tests/test_widgets.py)
- [lib/matplotlib/text.pyi](lib/matplotlib/text.pyi)
- [lib/matplotlib/textpath.pyi](lib/matplotlib/textpath.pyi)
- [lib/matplotlib/ticker.pyi](lib/matplotlib/ticker.pyi)
- [lib/matplotlib/transforms.pyi](lib/matplotlib/transforms.pyi)
- [lib/matplotlib/typing.py](lib/matplotlib/typing.py)
- [lib/matplotlib/widgets.py](lib/matplotlib/widgets.py)
- [lib/matplotlib/widgets.pyi](lib/matplotlib/widgets.pyi)

</details>



Interactive widgets provide GUI-neutral components for building interactive matplotlib applications. These widgets enable user interaction with plots through buttons, sliders, selectors, and other controls that work consistently across different matplotlib backends. For 3D plotting capabilities, see [3D Plotting (mplot3d)](#6.1). For animation functionality that can be controlled by widgets, see [Animation Framework](#6.5).

## Architecture Overview

The interactive widgets system provides a backend-agnostic layer for user interaction components that work with any matplotlib figure. Widgets connect to Axes instances and handle mouse and keyboard events to provide interactive functionality.

### Widget System Architecture

```mermaid
graph TB
    subgraph "Widget Base Classes"
        Widget["Widget<br/>Abstract base"]
        AxesWidget["AxesWidget<br/>Axes-connected base"]
        LockDraw["LockDraw<br/>Drawing coordination"]
    end
    
    subgraph "Control Widgets"
        Button["Button<br/>Clickable button"]
        CheckButtons["CheckButtons<br/>Multiple checkboxes"]
        RadioButtons["RadioButtons<br/>Single selection"]
        TextBox["TextBox<br/>Text input"]
    end
    
    subgraph "Value Input Widgets"
        SliderBase["SliderBase<br/>Slider foundation"]
        Slider["Slider<br/>Single value"]
        RangeSlider["RangeSlider<br/>Value range"]
    end
    
    subgraph "Selection Widgets"
        SpanSelector["SpanSelector<br/>1D span selection"]
        RectangleSelector["RectangleSelector<br/>2D rectangle selection"]
        EllipseSelector["EllipseSelector<br/>2D ellipse selection"]
        LassoSelector["LassoSelector<br/>Freeform selection"]
        PolygonSelector["PolygonSelector<br/>Multi-point selection"]
    end
    
    subgraph "Event System"
        EventCallbacks["Event callbacks<br/>Mouse/keyboard handling"]
        CallbackRegistry["CallbackRegistry<br/>Observer pattern"]
    end
    
    subgraph "Backend Integration"
        FigureCanvas["FigureCanvasBase<br/>Event source"]
        Backends["Interactive backends<br/>Qt, Tk, GTK, etc."]
    end
    
    Widget --> AxesWidget
    AxesWidget --> Button
    AxesWidget --> CheckButtons
    AxesWidget --> RadioButtons
    AxesWidget --> TextBox
    AxesWidget --> SliderBase
    SliderBase --> Slider
    SliderBase --> RangeSlider
    AxesWidget --> SpanSelector
    AxesWidget --> RectangleSelector
    AxesWidget --> EllipseSelector
    AxesWidget --> LassoSelector
    AxesWidget --> PolygonSelector
    
    AxesWidget --> EventCallbacks
    EventCallbacks --> CallbackRegistry
    FigureCanvas --> EventCallbacks
    Backends --> FigureCanvas
```

Sources: [lib/matplotlib/widgets.py:1-197](), [lib/matplotlib/widgets.pyi:1-211]()

## Core Widget Classes

### Base Widget Architecture

The widget system is built on a hierarchy of base classes that provide common functionality for event handling, drawing coordination, and axes integration.

```mermaid
classDiagram
    class Widget {
        +bool drawon
        +bool eventson  
        +bool _active
        +set_active(active)
        +get_active()
        +ignore(event) bool
    }
    
    class AxesWidget {
        +Axes ax
        +FigureCanvasBase canvas
        +list _cids
        +__init__(ax)
        +connect_event(event, callback)
        +disconnect_events()
        +_set_cursor(cursor)
    }
    
    class LockDraw {
        +object _owner
        +__call__(o)
        +release(o)
        +available(o) bool
        +isowner(o) bool
        +locked() bool
    }
    
    Widget <|-- AxesWidget
    
    note for Widget "Abstract base class\nDefines active state\nand event filtering"
    note for AxesWidget "Connects widgets to\nspecific Axes instance\nHandles event management"
    note for LockDraw "Prevents drawing conflicts\nbetween multiple widgets"
```

Sources: [lib/matplotlib/widgets.py:29-170](), [lib/matplotlib/widgets.pyi:19-43]()

The `Widget` class (`[lib/matplotlib/widgets.py:67-93]()`) provides the fundamental active/inactive state management, while `AxesWidget` (`[lib/matplotlib/widgets.py:95-170]()`) adds the connection to a specific `Axes` instance and manages event callback registration. The `LockDraw` class (`[lib/matplotlib/widgets.py:29-65]`) prevents drawing conflicts when multiple widgets might try to draw simultaneously.

## Control Widgets

Control widgets provide basic user interface elements like buttons and selection controls that trigger actions when interacted with.

### Button Widget

The `Button` class creates clickable rectangular areas that can contain text labels or images:

```mermaid
graph LR
    subgraph "Button Components"
        AxesInstance["Axes instance<br/>Button container"]
        TextLabel["Text label<br/>Button caption"]
        BackgroundRect["Background rectangle<br/>Visual styling"]
        EventHandlers["Mouse event handlers<br/>click/hover detection"]
    end
    
    subgraph "Event Flow"
        MousePress["button_press_event"]
        MouseRelease["button_release_event"] 
        MouseMotion["motion_notify_event"]
        CallbackTrigger["User callback<br/>on_clicked()"]
    end
    
    AxesInstance --> TextLabel
    AxesInstance --> BackgroundRect
    AxesInstance --> EventHandlers
    
    MousePress --> EventHandlers
    MouseRelease --> EventHandlers
    MouseMotion --> EventHandlers
    EventHandlers --> CallbackTrigger
```

Sources: [lib/matplotlib/widgets.pyi:44-60]()

Button widgets handle three types of mouse events: press (to detect initial clicks), motion (for hover effects), and release (to trigger the callback). The button changes color on hover using the `hovercolor` parameter.

### Check and Radio Buttons

Check buttons and radio buttons provide selection interfaces for multiple or single-choice options:

| Widget Type | Selection Mode | Use Case |
|-------------|----------------|-----------|
| `CheckButtons` | Multiple selection | Enable/disable multiple features |
| `RadioButtons` | Single selection | Choose one option from several |

Sources: [lib/matplotlib/widgets.pyi:150-173](), [lib/matplotlib/widgets.pyi:202-211]()

Both widgets use scatter plots and geometric patches to render the button frames and check marks or radio indicators, with separate properties for styling flexibility.

## Value Input Widgets

Value input widgets allow users to select numeric values or ranges through interactive controls.

### Slider Widgets

Sliders provide continuous value selection within defined ranges:

```mermaid
graph TD
    subgraph "Slider Architecture"
        SliderBase["SliderBase<br/>Common functionality"]
        Slider["Slider<br/>Single value selection"]
        RangeSlider["RangeSlider<br/>Range selection"]
    end
    
    subgraph "Visual Components"
        Track["Track rectangle<br/>Background area"]
        Handle["Handle marker<br/>Draggable indicator"]
        ValueText["Value text<br/>Current value display"]
        Label["Label text<br/>Slider description"]
    end
    
    subgraph "Interaction Features"
        MouseDrag["Mouse dragging<br/>Value adjustment"]
        ValueSnapping["Value stepping<br/>Discrete values"]
        BoundsChecking["Bounds validation<br/>Min/max enforcement"]
        Callbacks["Change callbacks<br/>User notifications"]
    end
    
    SliderBase --> Slider
    SliderBase --> RangeSlider
    
    Slider --> Track
    Slider --> Handle
    Slider --> ValueText
    Slider --> Label
    
    MouseDrag --> ValueSnapping
    ValueSnapping --> BoundsChecking
    BoundsChecking --> Callbacks
```

Sources: [lib/matplotlib/widgets.pyi:61-149]()

The `SliderBase` class (`[lib/matplotlib/widgets.pyi:61-84]()`) handles common functionality like value stepping, bounds checking, and formatting. The `Slider` class (`[lib/matplotlib/widgets.pyi:85-119]()`) provides a single draggable handle, while `RangeSlider` (`[lib/matplotlib/widgets.pyi:120-149]()`) provides two handles for selecting value ranges.

#### Slider Value Processing

Sliders support both continuous and discrete value selection through the `valstep` parameter:

- **Continuous**: Values can be any float within the range.
- **Discrete numeric**: Values snap to multiples of `valstep`.
- **Discrete array**: Values snap to specific values in an array.

Sources: [lib/matplotlib/widgets.pyi:61-84]()

## Selection Widgets

Selection widgets enable users to select regions or areas within plots through various geometric shapes.

### Selector Widget Types

```mermaid
graph TB
    subgraph "1D Selectors"
        SpanSelector["SpanSelector<br/>Horizontal/vertical spans"]
    end
    
    subgraph "2D Geometric Selectors" 
        RectangleSelector["RectangleSelector<br/>Rectangular regions"]
        EllipseSelector["EllipseSelector<br/>Elliptical regions"]
    end
    
    subgraph "Freeform Selectors"
        LassoSelector["LassoSelector<br/>Arbitrary closed paths"]
        PolygonSelector["PolygonSelector<br/>Multi-point polygons"]
    end
    
    subgraph "Common Features"
        InteractiveHandles["Interactive handles<br/>Resize/move selection"]
        KeyboardModifiers["Keyboard modifiers<br/>Constraint behavior"]
        SelectionCallbacks["Selection callbacks<br/>User notifications"]
        VisualFeedback["Visual feedback<br/>Selection highlighting"]
    end
    
    SpanSelector --> InteractiveHandles
    RectangleSelector --> InteractiveHandles
    EllipseSelector --> InteractiveHandles
    
    InteractiveHandles --> KeyboardModifiers
    KeyboardModifiers --> SelectionCallbacks
    SelectionCallbacks --> VisualFeedback
```

Sources: [lib/matplotlib/tests/test_widgets.py:64-92]()

### Selector Event Handling

Selection widgets implement sophisticated event handling for different interaction modes:

| Interaction Mode | Description | Key Events |
|------------------|-------------|------------|
| **Creation** | Initial selection drawing | `button_press`, `motion_notify`, `button_release` |
| **Modification** | Resize existing selection | Handle dragging, keyboard modifiers |
| **Movement** | Drag entire selection | Click inside selection area |
| **Clearing** | Remove selection | Click outside or escape key |

Sources: [lib/matplotlib/tests/test_widgets.py:70-155]()

## Event Handling System

The widget event system coordinates user interactions across different backends and provides consistent behavior.

### Event Processing Flow

```mermaid
sequenceDiagram
    participant User
    participant Backend as "Backend<br/>(Qt/Tk/etc)"
    participant Canvas as "FigureCanvas"
    participant Widget as "Widget Instance"
    participant Callback as "User Callback"
    
    User->>Backend: "Mouse/keyboard interaction"
    Backend->>Canvas: "Native GUI event"
    Canvas->>Canvas: "Convert to matplotlib event"
    Canvas->>Widget: "Process matplotlib event"
    Widget->>Widget: "ignore() check"
    alt Event not ignored
        Widget->>Widget: "Update widget state"
        Widget->>Canvas: "Request redraw if needed"
        Widget->>Callback: "Trigger user callback"
    end
```

Sources: [lib/matplotlib/widgets.py:126-147](), [lib/matplotlib/widgets.py:86-93]()

### Event Connection Management

Widgets automatically manage event connections to prevent memory leaks and ensure proper cleanup:

```mermaid
graph LR
    subgraph "Widget Lifecycle"
        Creation["Widget creation"]
        EventConnection["connect_event()<br/>Register callbacks"]
        EventProcessing["Event processing<br/>During widget lifetime"]
        Cleanup["disconnect_events()<br/>Cleanup on destruction"]
    end
    
    subgraph "Connection Storage"
        CidList["_cids list<br/>Connection IDs"]
        CanvasCallbacks["Canvas callback<br/>registry"]
    end
    
    Creation --> EventConnection
    EventConnection --> CidList
    CidList --> CanvasCallbacks
    EventConnection --> EventProcessing
    EventProcessing --> Cleanup
    Cleanup --> CidList
```

Sources: [lib/matplotlib/widgets.py:126-140]()

## Testing Infrastructure

The widget testing system provides utilities for simulating user interactions and validating widget behavior across different scenarios.

### Testing Architecture

```mermaid
graph TB
    subgraph "Test Utilities"
        WidgetTestUtils["testing.widgets<br/>Test utilities"]
        ClickAndDrag["click_and_drag()<br/>Simulate mouse operations"]
        GetAx["get_ax()<br/>Create test axes"]
        Noop["noop()<br/>No-operation callback"]
    end
    
    subgraph "Event Simulation"
        MouseEvent["MouseEvent<br/>Synthetic mouse events"]
        KeyEvent["KeyEvent<br/>Synthetic key events"]
        EventProcessing["_process()<br/>Event injection"]
    end
    
    subgraph "Test Categories"
        FunctionalTests["Functional tests<br/>Widget behavior"]
        InteractionTests["Interaction tests<br/>User workflow"]
        RenderingTests["Rendering tests<br/>Visual output"]
        BackendTests["Backend tests<br/>Cross-platform"]
    end
    
    ClickAndDrag --> MouseEvent
    MouseEvent --> EventProcessing
    KeyEvent --> EventProcessing
    
    WidgetTestUtils --> FunctionalTests
    EventProcessing --> InteractionTests
    InteractionTests --> RenderingTests
    RenderingTests --> BackendTests
```

Sources: [lib/matplotlib/tests/test_widgets.py:70-92]()

### Test Event Simulation

The testing framework provides high-level functions for simulating complex user interactions:

```python
# Example: Testing rectangle selector interaction
def test_rectangle_selector(ax, kwargs):
    onselect = mock.Mock(spec=noop, return_value=None)
    tool = widgets.RectangleSelector(ax, onselect=onselect, **kwargs)
    MouseEvent._from_ax_coords("button_press_event", ax, (100, 100), 1)._process()
    MouseEvent._from_ax_coords("motion_notify_event", ax, (199, 199), 1)._process()
    MouseEvent._from_ax_coords("button_release_event", ax, (250, 250), 1)._process()
```

Sources: [lib/matplotlib/tests/test_widgets.py:70-78]()

The testing utilities encapsulate the sequence of press, motion, and release events needed to simulate dragging operations, while handling coordinate transformations and event processing.

Sources: [lib/matplotlib/widgets.py:1-197](), [lib/matplotlib/tests/test_widgets.py:1-179](), [lib/matplotlib/widgets.pyi:1-211]()

---

# Page: axes_grid1 and axisartist Toolkits

# axes_grid1 and axisartist Toolkits

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [galleries/tutorials/coding_shortcuts.py](galleries/tutorials/coding_shortcuts.py)
- [galleries/tutorials/index.rst](galleries/tutorials/index.rst)
- [galleries/users_explain/index.rst](galleries/users_explain/index.rst)
- [galleries/users_explain/toolkits/axes_grid.rst](galleries/users_explain/toolkits/axes_grid.rst)
- [galleries/users_explain/toolkits/axisartist.rst](galleries/users_explain/toolkits/axisartist.rst)
- [lib/mpl_toolkits/axes_grid1/anchored_artists.py](lib/mpl_toolkits/axes_grid1/anchored_artists.py)
- [lib/mpl_toolkits/axes_grid1/axes_divider.py](lib/mpl_toolkits/axes_grid1/axes_divider.py)
- [lib/mpl_toolkits/axes_grid1/axes_grid.py](lib/mpl_toolkits/axes_grid1/axes_grid.py)
- [lib/mpl_toolkits/axes_grid1/axes_rgb.py](lib/mpl_toolkits/axes_grid1/axes_rgb.py)
- [lib/mpl_toolkits/axes_grid1/axes_size.py](lib/mpl_toolkits/axes_grid1/axes_size.py)
- [lib/mpl_toolkits/axes_grid1/inset_locator.py](lib/mpl_toolkits/axes_grid1/inset_locator.py)
- [lib/mpl_toolkits/axes_grid1/mpl_axes.py](lib/mpl_toolkits/axes_grid1/mpl_axes.py)
- [lib/mpl_toolkits/axes_grid1/parasite_axes.py](lib/mpl_toolkits/axes_grid1/parasite_axes.py)
- [lib/mpl_toolkits/axes_grid1/tests/test_axes_grid1.py](lib/mpl_toolkits/axes_grid1/tests/test_axes_grid1.py)
- [lib/mpl_toolkits/axisartist/angle_helper.py](lib/mpl_toolkits/axisartist/angle_helper.py)
- [lib/mpl_toolkits/axisartist/axis_artist.py](lib/mpl_toolkits/axisartist/axis_artist.py)
- [lib/mpl_toolkits/axisartist/axislines.py](lib/mpl_toolkits/axisartist/axislines.py)
- [lib/mpl_toolkits/axisartist/floating_axes.py](lib/mpl_toolkits/axisartist/floating_axes.py)
- [lib/mpl_toolkits/axisartist/grid_finder.py](lib/mpl_toolkits/axisartist/grid_finder.py)
- [lib/mpl_toolkits/axisartist/grid_helper_curvelinear.py](lib/mpl_toolkits/axisartist/grid_helper_curvelinear.py)
- [lib/mpl_toolkits/mplot3d/tests/test_legend3d.py](lib/mpl_toolkits/mplot3d/tests/test_legend3d.py)

</details>



This page documents section 6.3 of the Matplotlib codebase wiki: the `axes_grid1` and `axisartist` toolkits (`lib/mpl_toolkits/axes_grid1/` and `lib/mpl_toolkits/axisartist/`). These extensions provide advanced layout management, helper containers, parasite axes, specialized image grids, and a modular curvilinear axis-drawing architecture.

---

## 1. Introduction and Architectural Purpose

Standard Matplotlib `Axes` positioning is done via normalized figure coordinates (`[left, bottom, width, height]`), which makes aligning multiple adjacent subplots with fixed physical padding, equal data aspect ratios, or shared colorbars difficult. The `mpl_toolkits` namespace provides two major toolkits to solve these challenges:

- **`axes_grid1`**: Focuses on geometry management, layout division (`Divider`, `SubplotDivider`), grid creation (`Grid`, `AxesGrid`, `ImageGrid`), parasite axes (`HostAxes`, `ParasiteAxes`), and inset locators.
- **`axisartist`**: Re-architects how axis elements (spines, ticks, ticklabels, axis labels, and grid lines) are rendered by separating them from standard Matplotlib `Axis` classes into modular `AxisArtist` containers, facilitating curvilinear grids and angled axes.

---

## 2. `axes_grid1` Toolkit Architecture

### 2.1 Dividers and Sizes (`axes_divider.py` and `axes_size.py`)
The layout engine in `axes_grid1` is driven by the `Divider` class [lib/mpl_toolkits/axes_grid1/axes_divider.py:16-26] and sizing specifications from `axes_size`. 
- `Divider` takes lists of horizontal and vertical size constraints (`Size.Fixed`, `Size.Scaled`, `Size.FromAxes`, etc.) and calculates precise runtime bounding boxes for sub-cells.
- `make_axes_locatable` wraps an existing `Axes` in a `Divider`, allowing the programmatic appending of adjacent axes (`top`, `bottom`, `left`, `right`) with strict padding (`Divider.append_axes`).

```mermaid
graph TD
    A["Figure"] --> B["SubplotDivider / Divider"]
    B --> C["Size Specs (axes_size.py)"]
    B --> D["new_locator(nx, ny)"]
    D --> E["Axes instance"]
    
    subgraph "Code Entities"
    B
    C
    D
    E
    end

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
```
*Sources: [lib/mpl_toolkits/axes_grid1/axes_divider.py:16-200](), [lib/mpl_toolkits/axes_grid1/tests/test_axes_grid1.py:37-62]()*

### 2.2 Grids: `Grid`, `AxesGrid`, and `ImageGrid` (`axes_grid.py`)
`Grid` and its subclasses manage rectangular arrangements of `Axes`:
- **`Grid`**: Basic uniform grid layout.
- **`AxesGrid`**: Extends `Grid` with shared axes options (`share_x`, `share_y`, `share_all`), configurable tick label display modes (`label_mode`), and built-in colorbar integration via `CbarAxesBase`.
- **`ImageGrid`**: Specialized for displaying images with uniform aspect ratios, automatically adjusting cell dimensions to match data extents and colorbar placement.

```mermaid
graph TD
    Grid["Grid (axes_grid.py)"] --> AxesGrid["AxesGrid"]
    AxesGrid --> ImageGrid["ImageGrid"]
    AxesGrid --> CbarAxes["CbarAxesBase / colorbar()"]

    subgraph "Code Entities"
    Grid
    AxesGrid
    ImageGrid
    CbarAxes
    end
```
*Sources: [lib/mpl_toolkits/axes_grid1/axes_grid.py:14-177]*

### 2.3 Parasite Axes (`parasite_axes.py`)
Parasite axes share data coordinates or transformation pipelines with a host axes without obscuring or conflicting with primary ticks and grids.
- **`HostAxesBase`**: Mixin or base implementation providing `.get_aux_axes()`, `.twinx()`, and `.twiny()` [lib/mpl_toolkits/axes_grid1/parasite_axes.py:83-181].
- **`ParasiteAxesBase`**: Manages synchronized view limits (`_sync_lims`) and secondary coordinate transformations (`transAux`) [lib/mpl_toolkits/axes_grid1/parasite_axes.py:8-79].

```mermaid
graph TD
    Host["HostAxesBase / HostAxes"] -->|"get_aux_axes()"| Parasite["ParasiteAxesBase / ParasiteAxes"]
    Host -->|"twinx() / twiny()"| Parasite
    Parasite -->|"_sync_lims()"| Host

    subgraph "Code Entities"
    Host
    Parasite
    end
```
*Sources: [lib/mpl_toolkits/axes_grid1/parasite_axes.py:8-181]*

### 2.4 Inset Locators and Anchored Artists (`inset_locator.py` and `anchored_artists.py`)
- **`inset_axes` & `zoomed_inset_axes`**: Dynamically position subset or zoomed inset views relative to a parent axes [lib/mpl_toolkits/axes_grid1/tests/test_axes_grid1.py:137-160].
- **`BboxConnector` & `BboxConnectorPatch`**: Draw connecting lines or quadrilaterals between parent bounding boxes and inset axes.
- **`AnchoredDrawingArea`, `AnchoredAuxTransformBox`, `AnchoredSizeBar`, `AnchoredDirectionArrows`**: Provide fixed-position legend-like annotation boxes with drawing areas or data-scaled size bars (`anchored_artists.py`) [lib/mpl_toolkits/axes_grid1/anchored_artists.py:12-162].

---

## 3. `axisartist` Toolkit Architecture

Standard Matplotlib couples axes spine rendering, ticks, and ticklabels tightly inside `matplotlib.axis.Axis`. The `axisartist` toolkit decouples these components to support complex layouts, angled ticks, and curvilinear coordinate systems.

### 3.1 Core Components and Hierarchy
- **`Axes` (`axislines.py`)**: A modified `Axes` subclass where standard `xaxis` and `yaxis` are hidden by default, replaced by an `.axis` dictionary containing `AxisArtist` instances (e.g., `ax.axis["bottom"]`) [lib/mpl_toolkits/axisartist/axislines.py:1-40].
- **`AxisArtist` (`axis_artist.py`)**: A container artist that manages child artists:
  - `.line` (the axis spine path)
  - `.major_ticks`, `.major_ticklabels`
  - `.minor_ticks`, `.minor_ticklabels`
  - `.label` (axis label) [lib/mpl_toolkits/axisartist/axis_artist.py:1-68]

```mermaid
graph TD
    Ax["axislines.Axes"] -->|"axis dictionary"| AA["AxisArtist (axis_artist.py)"]
    AA --> Line["line (Path)"]
    AA --> MajTicks["major_ticks (Ticks)"]
    AA --> MajLabels["major_ticklabels (TickLabels)"]
    AA --> Lab["label (AxisLabel)"]
    
    subgraph "Code Entities"
    Ax
    AA
    Line
    MajTicks
    MajLabels
    Lab
    end
```
*Sources: [lib/mpl_toolkits/axisartist/axislines.py:1-40](), [lib/mpl_toolkits/axisartist/axis_artist.py:1-68]*

### 3.2 Curvilinear Grids and Grid Finders (`grid_helper_curvelinear.py`, `grid_finder.py`, `angle_helper.py`)
To render non-rectilinear, polar, or map-projection coordinate systems:
- **`GridHelperCurveLinear`**: Bridges user-defined forward/backward coordinate transformations with `AxisArtist` generation.
- **`GridFinder`**: Automatically calculates tick locations and grid line crossings within a bounded view using locator and formatter helpers (`angle_helper.py`).
- **`ExtremeFinderSimple` / `ExtremeFinderFixed`**: Sample bounding boxes numerically to determine the valid visible range of transformed grid lines (`grid_finder.py`) [lib/mpl_toolkits/axisartist/grid_finder.py:46-100].

```mermaid
graph TD
    GHCL["GridHelperCurveLinear"] --> GF["GridFinder"]
    GHCL --> EF["ExtremeFinderSimple / Fixed"]
    GF --> Loc["grid_locator1 / 2"]
    GF --> Fm["tick_formatter1 / 2"]
    GHCL --> AA["AxisArtist"]

    subgraph "Code Entities"
    GHCL
    GF
    EF
    Loc
    Fm
    AA
    end
```
*Sources: [lib/mpl_toolkits/axisartist/grid_helper_curvelinear.py:1-115](), [lib/mpl_toolkits/axisartist/grid_finder.py:46-157]*

---

## 4. Summary Table of Key Classes

| Toolkit | Class Name | Module Path | Primary Responsibility |
| :--- | :--- | :--- | :--- |
| `axes_grid1` | `Divider` | `mpl_toolkits.axes_grid1.axes_divider` | Rectangular area layout and sizing calculations. |
| `axes_grid1` | `AxesGrid` | `mpl_toolkits.axes_grid1.axes_grid` | Multi-axes grid with shared axes and label modes. |
| `axes_grid1` | `ImageGrid` | `mpl_toolkits.axes_grid1.axes_grid` | Grid optimized for equal aspect ratio image display. |
| `axes_grid1` | `HostAxes` | `mpl_toolkits.axes_grid1.parasite_axes` | Host container supporting parasite axes (`twinx`, etc.). |
| `axisartist` | `Axes` | `mpl_toolkits.axisartist.axislines` | Modified axes using decoupled `AxisArtist` elements. |
| `axisartist` | `AxisArtist` | `mpl_toolkits.axisartist.axis_artist` | Container managing spine lines, ticks, and labels. |
| `axisartist` | `GridHelperCurveLinear` | `mpl_toolkits.axisartist.grid_helper_curvelinear` | Helper for curvilinear coordinate systems and grid lines. |

---
Sources: [lib/mpl_toolkits/axes_grid1/axes_divider.py](), [lib/mpl_toolkits/axes_grid1/axes_grid.py](), [lib/mpl_toolkits/axes_grid1/parasite_axes.py](), [lib/mpl_toolkits/axisartist/axislines.py](), [lib/mpl_toolkits/axisartist/axis_artist.py](), [lib/mpl_toolkits/axisartist/grid_helper_curvelinear.py]()

---

# Page: Vector Fields, Streamplots, and Triangulation

# Vector Fields, Streamplots, and Triangulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/matplotlib/_image.pyi](lib/matplotlib/_image.pyi)
- [lib/matplotlib/_path.pyi](lib/matplotlib/_path.pyi)
- [lib/matplotlib/_qhull.pyi](lib/matplotlib/_qhull.pyi)
- [lib/matplotlib/_tri.pyi](lib/matplotlib/_tri.pyi)
- [lib/matplotlib/backends/_backend_agg.pyi](lib/matplotlib/backends/_backend_agg.pyi)
- [lib/matplotlib/backends/_macosx.pyi](lib/matplotlib/backends/_macosx.pyi)
- [lib/matplotlib/backends/_tkagg.pyi](lib/matplotlib/backends/_tkagg.pyi)
- [lib/matplotlib/py.typed](lib/matplotlib/py.typed)
- [lib/matplotlib/quiver.py](lib/matplotlib/quiver.py)
- [lib/matplotlib/quiver.pyi](lib/matplotlib/quiver.pyi)
- [lib/matplotlib/sankey.py](lib/matplotlib/sankey.py)
- [lib/matplotlib/stackplot.py](lib/matplotlib/stackplot.py)
- [lib/matplotlib/streamplot.py](lib/matplotlib/streamplot.py)
- [lib/matplotlib/tests/baseline_images/test_quiver/barbs_test_flip.png](lib/matplotlib/tests/baseline_images/test_quiver/barbs_test_flip.png)
- [lib/matplotlib/tests/baseline_images/test_quiver/barbs_test_image.png](lib/matplotlib/tests/baseline_images/test_quiver/barbs_test_image.png)
- [lib/matplotlib/tests/baseline_images/test_quiver/quiver_key_pivot.png](lib/matplotlib/tests/baseline_images/test_quiver/quiver_key_pivot.png)
- [lib/matplotlib/tests/baseline_images/test_quiver/quiver_key_xy.png](lib/matplotlib/tests/baseline_images/test_quiver/quiver_key_xy.png)
- [lib/matplotlib/tests/baseline_images/test_quiver/quiver_with_key_test_image.png](lib/matplotlib/tests/baseline_images/test_quiver/quiver_with_key_test_image.png)
- [lib/matplotlib/tests/baseline_images/test_streamplot/streamplot_colormap.png](lib/matplotlib/tests/baseline_images/test_streamplot/streamplot_colormap.png)
- [lib/matplotlib/tests/baseline_images/test_streamplot/streamplot_linewidth.png](lib/matplotlib/tests/baseline_images/test_streamplot/streamplot_linewidth.png)
- [lib/matplotlib/tests/baseline_images/test_streamplot/streamplot_masks_and_nans.png](lib/matplotlib/tests/baseline_images/test_streamplot/streamplot_masks_and_nans.png)
- [lib/matplotlib/tests/test_quiver.py](lib/matplotlib/tests/test_quiver.py)
- [lib/matplotlib/tests/test_streamplot.py](lib/matplotlib/tests/test_streamplot.py)
- [lib/matplotlib/tri/_triangulation.py](lib/matplotlib/tri/_triangulation.py)
- [src/_backend_agg_basic_types.h](src/_backend_agg_basic_types.h)
- [src/_qhull_wrapper.cpp](src/_qhull_wrapper.cpp)
- [src/tri/_tri.cpp](src/tri/_tri.cpp)
- [src/tri/_tri.h](src/tri/_tri.h)
- [src/tri/_tri_wrapper.cpp](src/tri/_tri_wrapper.cpp)

</details>



## Purpose and Scope
This page documents Matplotlib's specialized plotting and geometry extensions for vector fields (`quiver` and `barbs`), streamline integration (`streamplot`), stacked area plots (`stackplot`), flow-conservation diagrams (`sankey`), and the underlying C++ unstructured triangulation and Qhull Delaunay engine (`tri`). These subsystems bridge high-level data specifications to high-performance vector/raster rendering pipelines.

---

## 1. Vector Field Rendering: Quiver and Barbs
Vector fields in Matplotlib are handled via `lib/matplotlib/quiver.py`, which defines classes for rendering arrows (`Quiver`) and meteorological wind barbs (`Barbs`). 

### Implementation Architecture
The `Quiver` class extends collection-based artists to render 2D fields of arrows [lib/matplotlib/quiver.py:1-171](). Rather than using individual line primitives, each arrow is represented internally as a filled polygon with a default edge linewidth of 0 via `.PolyCollection`. 

Key components include:
- `Quiver`: Manages coordinate grids `X`, `Y`, vector components `U`, `V`, and color data `C`.
- `QuiverKey`: Places a reference arrow legend annotation on the axes.
- `Barbs`: Renders meteorological barbs where magnitude and direction are shown via flags and barbs attached to a stem.

```mermaid
graph TD
    UserCall["User Call plt.quiver()"] --> QuiverInit["Quiver.__init__()"]
    QuiverInit --> ProcessArgs["Process X, Y, U, V, C arrays"]
    ProcessArgs --> ScaleCalc["Calculate arrow scales and pivot transforms"]
    ScaleCalc --> PolyGen["Generate polygon vertices for arrow heads and shafts"]
    PolyGen --> PolyColl["Create mcollections.PolyCollection"]
    
    subgraph "Code Entity Space"
        QuiverInit
        ProcessArgs
        ScaleCalc
        PolyGen
        PolyColl
    end
```
*Figure 1: Quiver data flow from user arguments to collection generation.*

Sources: `lib/matplotlib/quiver.py` [lib/matplotlib/quiver.py:1-171]()

---

## 2. Streamline Generation and Integration
Streamlines for 2D vector fields are implemented in `lib/matplotlib/streamplot.py`. The `streamplot` function computes continuous flow paths through an interpolated vector grid using numerical integration [lib/matplotlib/streamplot.py:18-114]().

### Integration Pipeline
1. **Grid Setup**: Validates input coordinate arrays `x`, `y` and velocity components `u`, `v` using the internal `Grid` class [lib/matplotlib/streamplot.py:115]() -> [lib/matplotlib/streamplot.py:172]().
2. **Density Masking**: Maintains a spatial tracking grid via `StreamMask` to prevent streamlines from getting too close to one another [lib/matplotlib/streamplot.py:116]().
3. **Domain Mapping**: Maps data coordinates to screen or axes coordinates via `DomainMap` [lib/matplotlib/streamplot.py:117]().
4. **Integration Loop**: Integrates step-by-step using configurable scaling and error bounds (`integration_max_step_scale`, `integration_max_error_scale`) [lib/matplotlib/streamplot.py:77]().
5. **Output Container**: Returns a `StreamplotSet` holding a `.LineCollection` for the paths and a `.PatchCollection` of `.FancyArrowPatch` items for intermediate flow directions [lib/matplotlib/streamplot.py:101]().

```mermaid
graph TD
    StreamCall["streamplot()"] --> GridInit["Grid(x, y)"]
    GridInit --> MaskInit["StreamMask(density)"]
    MaskInit --> DomainInit["DomainMap(grid, mask)"]
    DomainInit --> Integrate["Numerical ODE Integration loop"]
    Integrate --> LineColl["mcollections.LineCollection"]
    Integrate --> ArrowColl["mcollections.PatchCollection"]
    LineColl --> StreamSet["StreamplotSet container"]
    ArrowColl --> StreamSet
    
    subgraph "Code Entity Space"
        StreamCall
        GridInit
        MaskInit
        DomainInit
        LineColl
        ArrowColl
        StreamSet
    end
```
*Figure 2: Streamplot architecture and object construction pipeline.*

Sources: `lib/matplotlib/streamplot.py` [lib/matplotlib/streamplot.py:18-114](), [lib/matplotlib/streamplot.py:115-172]()

---

## 3. Specialized Flow and Stack Plots: Stackplot and Sankey
Cumulative or conservation-based flow visualizations are provided by `stackplot.py` and `sankey.py`.

### Stackplot
`stackplot` calculates stacked area plots or streamgraphs for 1D `x` coordinates and multiple 2D/1D `y` series [lib/matplotlib/stackplot.py:17-83]().
- Baselines are computed based on the `baseline` parameter (`'zero'`, `'sym'`, `'wiggle'`, or `'weighted_wiggle'`) [lib/matplotlib/stackplot.py:34-43]().
- Areas between successive cumulative arrays are rendered using `.Axes.fill_between` and returned as a list of `.PolyCollection` instances [lib/matplotlib/stackplot.py:80]().

Sources: `lib/matplotlib/stackplot.py` [lib/matplotlib/stackplot.py:17-143]()

### Sankey Diagrams
The `Sankey` class in `lib/matplotlib/sankey.py` coordinates flow conservation diagrams [lib/matplotlib/sankey.py:30-40]().
- Subdiagrams are added sequentially via `Sankey.add()` and finalized with `Sankey.finish()`.
- Internally builds custom paths using `.Path` and `.PathPatch` combined with affine transformations (`Affine2D`) to scale flow widths proportionally to quantities [lib/matplotlib/sankey.py:10-13]().

Sources: `lib/matplotlib/sankey.py` [lib/matplotlib/sankey.py:30-168]()

---

## 4. Triangulation and Qhull C++ Subsystem
Unstructured triangular grids and Delaunay triangulations are powered by a combination of Python frontend modules and high-performance C++ extensions located in `src/tri/` and wrapped via pybind11.

### Component Layout
- **Python Frontend**: `lib/matplotlib/tri/_triangulation.py` defines the user-facing `Triangulation` class, which manages point arrays and handles automatic Delaunay generation via `_qhull.delaunay()` [lib/matplotlib/tri/_triangulation.py:8-41]().
- **Qhull C++ Wrapper**: `src/_qhull_wrapper.cpp` interfaces with `libqhull_r` to perform robust Delaunay triangulation and compute facet vertices and neighbors [src/_qhull_wrapper.cpp:1-201]().
- **Triangulation C++ Subsystem**: `src/tri/_tri.cpp` and `src/tri/_tri.h` implement core grid topology queries, boundary extraction (`calculate_boundaries()`), and plane coefficient calculations [src/tri/_tri.cpp:204-263]().
- **pybind11 Module**: `src/tri/_tri_wrapper.cpp` exposes `Triangulation`, `TriContourGenerator`, and `TrapezoidMapTriFinder` to Python [src/tri/_tri_wrapper.cpp:1-69]().

```mermaid
graph TD
    PyTri["Triangulation (Python)"] -->|No triangles provided| Qhull["_qhull.delaunay()"]
    Qhull -->|C++ wrapper| QhullCpp["src/_qhull_wrapper.cpp"]
    PyTri -->|User triangles or computed| CppTriInit["_tri.Triangulation (C++)"]
    CppTriInit --> CppImpl["src/tri/_tri.cpp"]
    CppImpl --> BoundCalc["calculate_boundaries()"]
    CppImpl --> PlaneCoeff["calculate_plane_coefficients()"]
    
    subgraph "Code Entity Space"
        PyTri["matplotlib.tri.Triangulation"]
        Qhull["matplotlib._qhull.delaunay"]
        QhullCpp["src/_qhull_wrapper.cpp"]
        CppTriInit["_tri.Triangulation"]
        CppImpl["src/tri/_tri.cpp"]
        BoundCalc["Triangulation::calculate_boundaries"]
        PlaneCoeff["Triangulation::calculate_plane_coefficients"]
    end
```
*Figure 3: Architecture of the unstructured triangulation and Qhull backend.*

Sources: `lib/matplotlib/tri/_triangulation.py` [lib/matplotlib/tri/_triangulation.py:8-132](), `src/tri/_tri.cpp` [src/tri/_tri.cpp:204-263](), `src/tri/_tri_wrapper.cpp` [src/tri/_tri_wrapper.cpp:1-69](), `src/_qhull_wrapper.cpp` [src/_qhull_wrapper.cpp:1-201]()

---

# Page: Animation Framework

# Animation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/api/animation_api.rst](doc/api/animation_api.rst)
- [doc/release/next_whats_new/animation_default.rst](doc/release/next_whats_new/animation_default.rst)
- [galleries/examples/animation/animated_histogram.py](galleries/examples/animation/animated_histogram.py)
- [galleries/examples/animation/bayes_update.py](galleries/examples/animation/bayes_update.py)
- [galleries/examples/animation/double_pendulum.py](galleries/examples/animation/double_pendulum.py)
- [galleries/examples/animation/dynamic_image.py](galleries/examples/animation/dynamic_image.py)
- [galleries/examples/animation/multiple_axes.py](galleries/examples/animation/multiple_axes.py)
- [galleries/examples/animation/random_walk.py](galleries/examples/animation/random_walk.py)
- [galleries/examples/animation/strip_chart.py](galleries/examples/animation/strip_chart.py)
- [galleries/examples/event_handling/resample.py](galleries/examples/event_handling/resample.py)
- [galleries/examples/lines_bars_and_markers/bar_colors.py](galleries/examples/lines_bars_and_markers/bar_colors.py)
- [galleries/examples/lines_bars_and_markers/hat_graph.py](galleries/examples/lines_bars_and_markers/hat_graph.py)
- [galleries/examples/lines_bars_and_markers/line_demo_dash_control.py](galleries/examples/lines_bars_and_markers/line_demo_dash_control.py)
- [galleries/examples/lines_bars_and_markers/simple_plot.py](galleries/examples/lines_bars_and_markers/simple_plot.py)
- [galleries/examples/lines_bars_and_markers/span_regions.py](galleries/examples/lines_bars_and_markers/span_regions.py)
- [galleries/examples/lines_bars_and_markers/timeline.py](galleries/examples/lines_bars_and_markers/timeline.py)
- [galleries/examples/pie_and_polar_charts/polar_scatter.py](galleries/examples/pie_and_polar_charts/polar_scatter.py)
- [galleries/users_explain/animations/animations.py](galleries/users_explain/animations/animations.py)
- [lib/matplotlib/animation.py](lib/matplotlib/animation.py)
- [lib/matplotlib/tests/test_animation.py](lib/matplotlib/tests/test_animation.py)

</details>



## Purpose and Scope

The animation framework in Matplotlib, defined primarily in `lib/matplotlib/animation.py` [lib/matplotlib/animation.py:1-216](), provides facilities for generating dynamic, time-varying plots and exporting them to video files, animated GIFs, or interactive HTML representations. This document details the core animation classes (`Animation`, `FuncAnimation`, `ArtistAnimation`), the rendering pipeline optimization known as "blitting", and the modular movie writer backend architecture (`MovieWriterRegistry`, `AbstractMovieWriter`).

Sources:
- `lib/matplotlib/animation.py` [lib/matplotlib/animation.py:1-216]()
- `doc/api/animation_api.rst` [doc/api/animation_api.rst:1-48]()

---

## 1. Animation Base and Concrete Classes

The animation hierarchy centers around the abstract base class `Animation`, which manages GUI timer events to advance frames. 

* **`Animation`**: Base class that holds a reference to the active timer (typically driven by the host GUI framework). Keeping a reference to the animation instance is mandatory; if the instance is garbage-collected, the timer is destroyed and the animation stops [doc/api/animation_api.rst:35-40]().
* **`FuncAnimation`**: Generates an initial plot and updates data via a user-defined update function (`func`) called iteratively across a sequence of `frames` [galleries/users_explain/animations/animations.py:28-29](). This is memory-efficient because artists are drawn once and modified in place [galleries/users_explain/animations/animations.py:34-35]().
* **`ArtistAnimation`**: Operates on a pre-generated sequence (iterable) of artist collections, where each element in the sequence represents a complete set of artists to display for that specific frame [galleries/users_explain/animations/animations.py:31-32]().

### Diagram: Animation Class Hierarchy

```mermaid
classDiagram
    class Animation{
        +__init__(fig, event_source)
        +new_frame_seq()
        +new_saved_frame_seq()
        +_step()
        +save(filename)
    }
    class FuncAnimation{
        +__init__(fig, func, frames, init_func, fargs, interval, repeat, blit)
        +_init_draw()
        +_draw_frame(cachedata)
    }
    class ArtistAnimation{
        +__init__(fig, artists, interval, repeat, blit)
        +_init_draw()
        +_draw_frame(artists)
    }
    Animation <|-- FuncAnimation
    Animation <|-- ArtistAnimation
```

Sources:
- `doc/api/animation_api.rst` [doc/api/animation_api.rst:24-34]()
- `galleries/users_explain/animations/animations.py` [galleries/users_explain/animations/animations.py:26-38]()

---

## 2. The Core Loop and Blitting Mechanics

### Standard vs. Blitted Rendering
Without blitting, `FuncAnimation` redraws the entire canvas (`fig.canvas.draw_idle()`) for every frame [doc/api/animation_api.rst:54-60](). When blitting is enabled (`blit=True`), Matplotlib caches a rasterized background bitmap of the axes and selectively draws only the modified artists (`a.axes.draw_artist(a)`) on top, followed by copying the updated bounding box (`fig.canvas.blit(ax.bbox)`) [doc/api/animation_api.rst:66-96]().

### Diagram: FuncAnimation Blitting Execution Flow

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant FA as "FuncAnimation"
    participant Canvas as "FigureCanvasBase"
    participant Ax as "Axes"

    User->>FA: "FuncAnimation(fig, func, blit=True)"
    FA->>Canvas: "draw()"
    FA->>Canvas: "copy_from_bbox(ax.bbox)"
    Note over FA, Canvas: "Background region cached"
    loop For each frame in frames
        FA->>User: "func(frame, *fargs)"
        User-->FA: "updated_artists"
        FA->>Canvas: "restore_region(bg_cache)"
        loop For each artist
            FA->>Ax: "draw_artist(a)"
        end
        FA->>Canvas: "blit(ax.bbox)"
    end
```

Sources:
- `doc/api/animation_api.rst` [doc/api/animation_api.rst:54-107]()

---

## 3. Movie Writers and Registry

Animations can be serialized to disk using concrete implementations of `AbstractMovieWriter`. The `MovieWriterRegistry` maps human-readable names (e.g., `'ffmpeg'`, `'pillow'`, `'html'`) to writer classes [lib/matplotlib/animation.py:69-126]().

### Key Writer Classes
* **`AbstractMovieWriter`**: Abstract base class defining `setup()`, `grab_frame()`, `finish()`, and the `saving()` context manager [lib/matplotlib/animation.py:129-216]().
* **`PillowWriter`**: Uses the Pillow library to accumulate and serialize frames in memory into an animated GIF or WebP [doc/api/animation_api.rst:201-209]().
* **`HTMLWriter`**: Generates a self-contained HTML file embedding base64-encoded frames or interactive JavaScript controls (`to_jshtml`) [doc/api/animation_api.rst:210-217]().
* **`FFMpegWriter`**: Streams raw frame buffers over a pipe to an external `ffmpeg` process, offering high performance and broad codec support [doc/api/animation_api.rst:218-228]().

### Diagram: MovieWriter Architecture

```mermaid
classDiagram
    class MovieWriterRegistry{
        +_registered: dict
        +register(name)
        +is_available(name)
        +__getitem__(name)
    }
    class AbstractMovieWriter{
        +fps: int
        +metadata: dict
        +setup(fig, outfile, dpi)
        +grab_frame(**savefig_kwargs)
        +finish()
        +saving(fig, outfile, dpi)
    }
    class MovieWriter{
        +_args()
        +_run()
    }
    class PillowWriter{
        +setup(fig, outfile, dpi)
        +grab_frame()
        +finish()
    }
    class HTMLWriter{
        +setup(fig, outfile, dpi)
        +grab_frame()
        +finish()
    }
    MovieWriterRegistry --> AbstractMovieWriter : "manages"
    AbstractMovieWriter <|-- MovieWriter
    AbstractMovieWriter <|-- PillowWriter
    AbstractMovieWriter <|-- HTMLWriter
    MovieWriter <|-- FFMpegWriter
```

Sources:
- `lib/matplotlib/animation.py` [lib/matplotlib/animation.py:69-216]()
- `doc/api/animation_api.rst` [doc/api/animation_api.rst:192-228]()

---

## 4. Saving Pipeline Data Flow

When `Animation.save()` is called, the framework iterates through frames, renders each frame via `Figure.savefig()` or direct buffer grabs, and feeds the output to the selected `AbstractMovieWriter`.

### Diagram: Animation Saving Data Flow

```mermaid
graph TD
    A[Animation.save] --> B[MovieWriter.setup]
    B --> C[Iterate over frames]
    C --> D[FuncAnimation._draw_frame]
    D --> E[FigureCanvasBase.print_figure]
    E --> F[AbstractMovieWriter.grab_frame]
    F --> G{Writer Type?}
    G -->|FFMpegWriter| H[Subprocess Pipe stdin]
    G -->|PillowWriter| I[PIL.Image Accumulation]
    G -->|HTMLWriter| J[Base64 Encoding]
    H --> K[Output File]
    I --> K
    J --> K
    K --> L[MovieWriter.finish]
```

Sources:
- `lib/matplotlib/animation.py` [lib/matplotlib/animation.py:129-216]()
- `lib/matplotlib/tests/test_animation.py` [lib/matplotlib/tests/test_animation.py:84-104]()

---

# Page: Development Infrastructure

# Development Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.devcontainer/setup.sh](.devcontainer/setup.sh)
- [.github/workflows/autoclose_comment.yml](.github/workflows/autoclose_comment.yml)
- [.github/workflows/autoclose_schedule.yml](.github/workflows/autoclose_schedule.yml)
- [.github/workflows/cibuildwheel.yml](.github/workflows/cibuildwheel.yml)
- [.github/workflows/circleci.yml](.github/workflows/circleci.yml)
- [.github/workflows/clean_pr.yml](.github/workflows/clean_pr.yml)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/cygwin.yml](.github/workflows/cygwin.yml)
- [.github/workflows/labeler.yml](.github/workflows/labeler.yml)
- [.github/workflows/linting.yml](.github/workflows/linting.yml)
- [.github/workflows/mypy-stubtest.yml](.github/workflows/mypy-stubtest.yml)
- [.github/workflows/stale-tidy.yml](.github/workflows/stale-tidy.yml)
- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.github/workflows/wasm.yml](.github/workflows/wasm.yml)
- [.github/workflows/zizmor.yml](.github/workflows/zizmor.yml)
- [INSTALL.rst](INSTALL.rst)
- [doc/devel/MEP/MEP13.rst](doc/devel/MEP/MEP13.rst)
- [doc/devel/codespaces.md](doc/devel/codespaces.md)
- [doc/devel/coding_guide.rst](doc/devel/coding_guide.rst)
- [doc/devel/contribute.rst](doc/devel/contribute.rst)
- [doc/devel/development_setup.rst](doc/devel/development_setup.rst)
- [doc/devel/development_workflow.rst](doc/devel/development_workflow.rst)
- [doc/devel/document.rst](doc/devel/document.rst)
- [doc/devel/index.rst](doc/devel/index.rst)
- [doc/devel/pr_guide.rst](doc/devel/pr_guide.rst)
- [doc/devel/release_guide.rst](doc/devel/release_guide.rst)
- [doc/devel/testing.rst](doc/devel/testing.rst)
- [tools/autoclose_prs.py](tools/autoclose_prs.py)
- [tools/gh_api.py](tools/gh_api.py)
- [tools/github_stats.py](tools/github_stats.py)

</details>



This page provides a high-level overview of the documentation, testing, build, and contribution infrastructure that supports Matplotlib development. These systems enable contributors to build the library across multiple platforms, execute robust test suites, compile documentation, and manage releases.

For comprehensive details on each sub-topic, refer to the child pages:
- **Documentation Build System**: [Documentation Build System](#7.1)
- **Testing Infrastructure**: [Testing Infrastructure](#7.2)
- **Build System and CI**: [Build System and CI](#7.3)
- **Contributing and Project Governance**: [Contributing and Project Governance](#7.4)

---

## 7.1 Documentation Build System

Matplotlib's documentation relies on Sphinx, combining narrative documentation in reStructuredText (`doc/**/*.rst`), docstrings parsed via Numpydoc, and example galleries generated via `sphinx-gallery`. The build configuration is defined in `doc/conf.py`, utilizing custom Sphinx extensions for mathematical rendering and plot execution (`matplotlib.sphinxext.plot_directive`) [doc/conf.py:1-200](). 

For full details on Sphinx configuration, custom extensions, gallery generation, and the documentation workflow, see [Documentation Build System](#7.1).

Sources: [doc/conf.py:1-200](), [doc/devel/contribute.rst:93-149]()

---

## 7.2 Testing Infrastructure

Testing in Matplotlib is powered by `pytest` (`doc/devel/testing.rst`), utilizing image comparison testing against baseline images to prevent visual regressions (`lib/matplotlib/testing/compare.py`) [doc/devel/testing.rst:1-100](). Custom fixtures (`matplotlib.testing.conftest.mpl_test_settings`) handle automatic cleanup of test state and `.rcParams` modifications [doc/devel/testing.rst:148-154](). Developers use specialized diagnostic utilities like `tools/visualize_tests.py` and `tools/triage_tests.py` to inspect and accept image comparison outputs [doc/devel/testing.rst:83-99]().

For detailed coverage of pytest fixtures, decorators, baseline images, triage tools, and interactive backend tests, see [Testing Infrastructure](#7.2).

Sources: [doc/devel/testing.rst:1-154]()

---

## 7.3 Build System and CI

Matplotlib uses `meson` and `meson-python` to compile C++ extensions located in `src/` (such as AGG rendering wrappers and FreeType bindings) [doc/devel/coding_guide.rst:112-161](). Binary dependency wraps and vendored sources reside in `extern/`. Continuous integration workflows, defined in `.github/workflows/tests.yml`, `.github/workflows/cibuildwheel.yml`, and `.circleci/config.yml`, execute cross-platform test matrices, static analysis with `clang-tidy`, and multi-architecture wheel builds [.github/workflows/tests.yml:1-110](), [.github/workflows/cibuildwheel.yml:1-108](), [.circleci/config.yml:1-150]().

CI and Build Subsystem Architecture
```mermaid
graph TB
    subgraph "CI Configuration Code Entities"
        tests_yml[".github/workflows/tests.yml"]
        cibuild_yml[".github/workflows/cibuildwheel.yml"]
        circle_yml[".circleci/config.yml"]
        codeql_yml[".github/workflows/codeql-analysis.yml"]
    end
    
    subgraph "Build & Analysis Subsystems"
        meson_build["meson.build / meson-python"]
        agg_extern["extern/agg24-svn/"]
        pytest_runner["pytest Test Matrix"]
        sphinx_builder["sphinx-build / make html"]
    end
    
    tests_yml --> pytest_runner
    cibuild_yml --> meson_build
    circle_yml --> sphinx_builder
    codeql_yml --> agg_extern
```
Sources: [.github/workflows/tests.yml:1-110](), [.github/workflows/cibuildwheel.yml:1-108](), [.circleci/config.yml:1-150](), [.github/workflows/codeql-analysis.yml:1-48]()

For complete details on meson configuration, package wrapping, CI runners, wheel generation, and pre-commit linting, see [Build System and CI](#7.3).

Sources: [.github/workflows/tests.yml:1-110](), [.github/workflows/cibuildwheel.yml:1-108](), [.circleci/config.yml:1-150]()

---

## 7.4 Contributing and Project Governance

Contributing guidelines are organized around PEP8 compliance (enforced via `ruff`), type hint validation (`mypy` and `stubtest`), and a structured feature branch workflow (`doc/devel/development_workflow.rst`) [doc/devel/coding_guide.rst:16-103](), [doc/devel/development_workflow.rst:1-52](). Release procedures, versioning (EffVer), and automated GitHub statistics generation (`tools/github_stats.py`) are maintained in the release guide [doc/devel/release_guide.rst:16-148](). Helper utilities for maintenance and code quality are located in `tools/` [doc/devel/coding_guide.rst:134-161]().

Contributor Tooling and Workflow Code Entities
```mermaid
graph TB
    subgraph "Tooling & Guidelines Code Entities"
        coding_guide["doc/devel/coding_guide.rst"]
        testing_doc["doc/devel/testing.rst"]
        release_guide["doc/devel/release_guide.rst"]
        dev_workflow["doc/devel/development_workflow.rst"]
        github_stats["tools/github_stats.py"]
        clang_tidy["tools/run_clang_tidy.py"]
    end
    
    subgraph "Project Subsystems"
        ruff_linting["Ruff Linting & PEP8"]
        clang_analysis["clang-tidy Analysis"]
        stats_gen["GitHub Statistics Generation"]
        pr_management["Feature Branch Workflow"]
    end
    
    coding_guide --> ruff_linting
    clang_tidy --> clang_analysis
    github_stats --> stats_gen
    dev_workflow --> pr_management
```
Sources: [doc/devel/coding_guide.rst:16-161](), [doc/devel/development_workflow.rst:1-52](), [doc/devel/release_guide.rst:16-148]()

For detailed documentation on the coding standard, pull request processes, release management, project governance, and helper scripts, see [Contributing and Project Governance](#7.4).

Sources: [doc/devel/coding_guide.rst:1-178](), [doc/devel/development_workflow.rst:1-100](), [doc/devel/release_guide.rst:1-150]()

---

# Page: Documentation Build System

# Documentation Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/README.txt](doc/README.txt)
- [doc/_static/mpl.css](doc/_static/mpl.css)
- [doc/_templates/cheatsheet_sidebar.html](doc/_templates/cheatsheet_sidebar.html)
- [doc/_templates/donate_sidebar.html](doc/_templates/donate_sidebar.html)
- [doc/_templates/sidebar_announcement.html](doc/_templates/sidebar_announcement.html)
- [doc/_templates/sidebar_versions.html](doc/_templates/sidebar_versions.html)
- [doc/api/index.rst](doc/api/index.rst)
- [doc/api/prev_api_changes/api_changes_3.5.0/development.rst](doc/api/prev_api_changes/api_changes_3.5.0/development.rst)
- [doc/conf.py](doc/conf.py)
- [doc/index.rst](doc/index.rst)
- [doc/install/environment_variables_faq.rst](doc/install/environment_variables_faq.rst)
- [doc/install/index.rst](doc/install/index.rst)
- [doc/install/quick_install.inc.rst](doc/install/quick_install.inc.rst)
- [doc/install/troubleshooting_faq.inc.rst](doc/install/troubleshooting_faq.inc.rst)
- [doc/missing-references.json](doc/missing-references.json)
- [doc/sphinxext/gallery_order.py](doc/sphinxext/gallery_order.py)
- [doc/sphinxext/missing_references.py](doc/sphinxext/missing_references.py)
- [doc/sphinxext/redirect_from.py](doc/sphinxext/redirect_from.py)
- [doc/sphinxext/util.py](doc/sphinxext/util.py)
- [doc/users/getting_started/index.rst](doc/users/getting_started/index.rst)
- [doc/users/index.rst](doc/users/index.rst)
- [galleries/examples/animation/gallery_order.txt](galleries/examples/animation/gallery_order.txt)
- [galleries/examples/color/gallery_order.txt](galleries/examples/color/gallery_order.txt)
- [galleries/examples/mplot3d/scales3d.py](galleries/examples/mplot3d/scales3d.py)
- [galleries/examples/pie_and_polar_charts/gallery_order.txt](galleries/examples/pie_and_polar_charts/gallery_order.txt)
- [galleries/examples/scales/asinh_demo.py](galleries/examples/scales/asinh_demo.py)
- [galleries/examples/scales/gallery_order.txt](galleries/examples/scales/gallery_order.txt)
- [galleries/examples/scales/logit_demo.py](galleries/examples/scales/logit_demo.py)
- [galleries/examples/scales/scales.py](galleries/examples/scales/scales.py)
- [galleries/examples/spines/gallery_order.txt](galleries/examples/spines/gallery_order.txt)
- [galleries/plot_types/basic/gallery_order.txt](galleries/plot_types/basic/gallery_order.txt)
- [galleries/plot_types/stats/gallery_order.txt](galleries/plot_types/stats/gallery_order.txt)
- [galleries/plot_types/unstructured/gallery_order.txt](galleries/plot_types/unstructured/gallery_order.txt)
- [galleries/tutorials/gallery_order.txt](galleries/tutorials/gallery_order.txt)
- [lib/matplotlib/tests/test_doc.py](lib/matplotlib/tests/test_doc.py)
- [src/checkdep_freetype2.c](src/checkdep_freetype2.c)

</details>



The matplotlib documentation build system is built on Sphinx with extensive customization through custom extensions, automated gallery generation, and theme integration. The system transforms reStructuredText files, Python docstrings, and executable example code into a comprehensive documentation website with API references, tutorials, and interactive examples.

The build process is coordinated through [doc/conf.py:1-183](), which configures Sphinx, loads extensions, and defines build parameters. For information about testing documentation, see page 7.2. For CI/CD deployment, see page 7.3.

Sources: [doc/conf.py:1-183](), [doc/README.txt:1-66]()

## Sphinx Build Configuration

The build system is centered on [doc/conf.py:1-183](), which serves as the central configuration file for Sphinx.

### Build Orchestration Flow

```mermaid
flowchart TD
    A["MakeHTMLCommand" --> B["doc/Makefile"]
    B --> C["SphinxBuildApp" --> D["doc/conf.py"]
    D --> E["setup" --> F1["ExtensionLoading"]
    E --> F2["ConfigurationValues"]
    E --> F3["EventHandlers"]
    
    F1 --> G1["matplotlib.sphinxext.mathmpl" --> H1["mathmpl_fontsize"]
    F1 --> G2["matplotlib.sphinxext.plot_directive" --> H2["plot_formats"]
    F1 --> G3["sphinx_gallery.gen_gallery" --> H3["sphinx_gallery_conf"]
    F1 --> G4["sphinx.ext.autodoc" --> H4["autosummary_generate"]
    
    F3 --> I1["autodoc_process_bases"]
    F3 --> I2["html_page_context"]
    F3 --> I3["config_inited"]
    
    G1 --> J["ContentProcessingEngine"]
    G2 --> J
    G3 --> J
    G4 --> J
    
    J --> K["doc/build/html/"]
```

Sources: [doc/conf.py:1-183](), [doc/README.txt:1-32]()

### Natural Language to Code Entity Mapping: Extension Architecture

```mermaid
flowchart TB
    subgraph NaturalLanguageSpace ["Natural Language & Documentation Features"]
        NL1["Inline Math & Block Equations"]
        NL2["Executable Code Plots"]
        NL3["Old URL Redirection"]
        NL4["Missing Reference Allowlist"]
        NL5["Example Gallery Generation"]
    end

    subgraph CodeEntitySpace ["Code Entities & Implementation Files"]
        CE1["lib/matplotlib/sphinxext/mathmpl.py<br/>math_role(), MathDirective, latex2png()"]
        CE2["lib/matplotlib/sphinxext/plot_directive.py<br/>PlotDirective, render_figures()"]
        CE3["doc/sphinxext/redirect_from.py<br/>RedirectFrom, RedirectFromDomain"]
        CE4["doc/sphinxext/missing_references.py<br/>handle_missing_reference(), save_missing_references()"]
        CE5["sphinx_gallery.gen_gallery<br/>gen_gallery module"]
    end

    NL1 --> CE1
    NL2 --> CE2
    NL3 --> CE3
    NL4 --> CE4
    NL5 --> CE5
```

Sources: [doc/conf.py:119-144](), [lib/matplotlib/sphinxext/mathmpl.py:1-242](), [doc/sphinxext/redirect_from.py:1-132](), [doc/sphinxext/missing_references.py:1-179]()

### Build Targets and Entry Points

The build system provides multiple targets through `make` commands:

| Target | Purpose | Sphinx Options |
|--------|---------|----------------|
| `html` | Full HTML build | Default |
| `html-noplot` | Skip gallery plot generation | `plot_gallery=0` |
| `html-skip-subdirs` | Partial build for development | `skip_sub_dirs=1` |
| `latexpdf` | PDF documentation via LaTeX | `latex` builder |
| `clean` | Remove build artifacts | N/A |

The `html-skip-subdirs` target uses [doc/conf.py:50-84]() to read `.mpl_skip_subdirs.yaml` and exclude specified directories from the build.

**Configuration Variables**

Key configuration is set in [doc/conf.py:36-48]():

- `is_release_build`: Controls optimization features (image compression, navigation collapse)
- `CIRCLECI`: Detects CircleCI environment for specialized build paths
- `DEVDOCS`: Determines if building for matplotlib.org/devdocs deployment

Sources: [doc/conf.py:36-48](), [doc/conf.py:50-84]()

### Extension Loading and Configuration

The `extensions` list in [doc/conf.py:119-144]() loads both standard Sphinx extensions and matplotlib-specific ones.

**Extension Dependencies**

The `_check_dependencies()` function in [doc/conf.py:155-183]() validates required packages:
- Imports each extension to verify availability
- Checks for system tools: `dot` (graphviz) and `latex`
- Reports version information for `mpl_sphinx_theme` and `pydata_sphinx_theme`

Sources: [doc/conf.py:119-144](), [doc/conf.py:155-183]()

## Custom Extensions

Matplotlib provides custom Sphinx extensions in `doc/sphinxext/` and `lib/matplotlib/sphinxext/` to handle specialized documentation needs.

### mathmpl Extension

The `mathmpl` extension in [lib/matplotlib/sphinxext/mathmpl.py:1-242]() renders mathematical expressions using matplotlib's mathtext engine instead of MathJax.

**Key Functions and Classes**

- `latex_math` node class in [lib/matplotlib/sphinxext/mathmpl.py:87-88](): Custom docutils node for math content
- `math_role()` in [lib/matplotlib/sphinxext/mathmpl.py:95-107](): Role handler for inline math
- `MathDirective` in [lib/matplotlib/sphinxext/mathmpl.py:109-127](): Directive handler for block math
- `latex2png()` in [lib/matplotlib/sphinxext/mathmpl.py:131-139](): Converts LaTeX to PNG using mathtext
- `latex2html()` in [lib/matplotlib/sphinxext/mathmpl.py:143-181](): Generates HTML `<img>` tags with srcset support

Sources: [lib/matplotlib/sphinxext/mathmpl.py:1-242]()

### redirect_from Extension

The `redirect_from` extension in [doc/sphinxext/redirect_from.py:1-132]() enables automatic page redirection when reStructuredText files are moved or renamed.

**Key Classes and Functions**
- `RedirectFromDomain` in [doc/sphinxext/redirect_from.py:63-87](): Stores redirection mappings safely across parallel builds.
- `RedirectFrom` in [doc/sphinxext/redirect_from.py:89-107](): Sphinx directive that registers a source-to-destination redirect.
- `_generate_redirects()` in [doc/sphinxext/redirect_from.py:110-126](): Generates HTML refresh redirect stubs upon build completion.

Sources: [doc/sphinxext/redirect_from.py:1-132]()

### missing_references Extension

The `missing_references` extension in [doc/sphinxext/missing_references.py:1-179]() freezes broken reference issues under `nitpicky = True`.

**Key Functions**
- `handle_missing_reference()` in [doc/sphinxext/missing_references.py:94-117](): Records missing references and compares against `missing-references.json`.
- `warn_unused_missing_references()` in [doc/sphinxext/missing_references.py:119-154](): Warns if any reference in the JSON allowlist is no longer missing.
- `save_missing_references()` in [doc/sphinxext/missing_references.py:156-179](): Serializes active missing references back to JSON.

Sources: [doc/sphinxext/missing_references.py:1-179]()

## sphinx-gallery Configuration

Automated example gallery generation is managed via `sphinx_gallery.gen_gallery` configuration in [doc/conf.py:1-183](), working in tandem with sorting helpers defined in [doc/sphinxext/gallery_order.py:1-175]().

### Gallery Ordering and Sorting Classes

- `MplExplicitOrder` in [doc/sphinxext/gallery_order.py:80-88](): Manages section ordering in example galleries.
- `MplFileExplicitOrder` in [doc/sphinxext/gallery_order.py:90-165](): Reads example ordering from `gallery_order.txt` files inside source directories.

Sources: [doc/sphinxext/gallery_order.py:1-175]()

## Theme Customization

The documentation uses `mpl_sphinx_theme` which extends `pydata_sphinx_theme` with matplotlib-specific customizations.

### Custom CSS and Styling

The [doc/_static/mpl.css:1-242]() file provides matplotlib-specific styling for dark mode, layout margins, gallery thumbnail containers (`.sphx-glr-thumbcontainer`), and scrollable inheritance diagrams (`div.graphviz`).

Sources: [doc/_static/mpl.css:1-242]()

### Custom Sidebar Components

Templates in `doc/_templates/` (such as [doc/_templates/donate_sidebar.html:1-5]()) provide custom sidebar widgets like donation buttons and cheatsheet links.

Sources: [doc/_templates/donate_sidebar.html:1-5](), [doc/README.txt:46-54]()

## Build Optimization and Automation

The build system includes automation features such as autodoc base class filtering, parallel gallery execution, source code linking via `linkcode_resolve`, and strict reference checking against [doc/missing-references.json:1-110]().

Sources: [doc/conf.py:1-183](), [doc/missing-references.json:1-110]()

## Dependencies and Requirements

The documentation system relies on packages defined in requirements files and validated via `_check_dependencies()` in [doc/conf.py:155-183]().

Sources: [doc/conf.py:155-183](), [doc/README.txt:1-66]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/api/pyplot_summary.rst](doc/api/pyplot_summary.rst)
- [doc/api/sphinxext_figmpl_directive_api.rst](doc/api/sphinxext_figmpl_directive_api.rst)
- [doc/devel/min_dep_policy.rst](doc/devel/min_dep_policy.rst)
- [lib/matplotlib/mpl-data/images/back.svg](lib/matplotlib/mpl-data/images/back.svg)
- [lib/matplotlib/mpl-data/images/filesave.svg](lib/matplotlib/mpl-data/images/filesave.svg)
- [lib/matplotlib/mpl-data/images/forward.svg](lib/matplotlib/mpl-data/images/forward.svg)
- [lib/matplotlib/mpl-data/images/help.svg](lib/matplotlib/mpl-data/images/help.svg)
- [lib/matplotlib/mpl-data/images/home.svg](lib/matplotlib/mpl-data/images/home.svg)
- [lib/matplotlib/mpl-data/images/move.svg](lib/matplotlib/mpl-data/images/move.svg)
- [lib/matplotlib/mpl-data/images/qt4_editor_options.svg](lib/matplotlib/mpl-data/images/qt4_editor_options.svg)
- [lib/matplotlib/mpl-data/images/subplots.svg](lib/matplotlib/mpl-data/images/subplots.svg)
- [lib/matplotlib/mpl-data/images/zoom_to_rect.svg](lib/matplotlib/mpl-data/images/zoom_to_rect.svg)
- [lib/matplotlib/sphinxext/figmpl_directive.py](lib/matplotlib/sphinxext/figmpl_directive.py)
- [lib/matplotlib/sphinxext/plot_directive.py](lib/matplotlib/sphinxext/plot_directive.py)
- [lib/matplotlib/testing/__init__.py](lib/matplotlib/testing/__init__.py)
- [lib/matplotlib/testing/compare.py](lib/matplotlib/testing/compare.py)
- [lib/matplotlib/testing/conftest.py](lib/matplotlib/testing/conftest.py)
- [lib/matplotlib/testing/decorators.py](lib/matplotlib/testing/decorators.py)
- [lib/matplotlib/tests/__init__.py](lib/matplotlib/tests/__init__.py)
- [lib/matplotlib/tests/conftest.py](lib/matplotlib/tests/conftest.py)
- [lib/matplotlib/tests/data/tinypages/some_plots.rst](lib/matplotlib/tests/data/tinypages/some_plots.rst)
- [lib/matplotlib/tests/test_backend_cairo.py](lib/matplotlib/tests/test_backend_cairo.py)
- [lib/matplotlib/tests/test_backend_tk.py](lib/matplotlib/tests/test_backend_tk.py)
- [lib/matplotlib/tests/test_backends_interactive.py](lib/matplotlib/tests/test_backends_interactive.py)
- [lib/matplotlib/tests/test_compare_images.py](lib/matplotlib/tests/test_compare_images.py)
- [lib/matplotlib/tests/test_getattr.py](lib/matplotlib/tests/test_getattr.py)
- [lib/matplotlib/tests/test_pickle.py](lib/matplotlib/tests/test_pickle.py)
- [lib/matplotlib/tests/test_preprocess_data.py](lib/matplotlib/tests/test_preprocess_data.py)
- [lib/matplotlib/tests/test_pyplot.py](lib/matplotlib/tests/test_pyplot.py)
- [lib/matplotlib/tests/test_sphinxext.py](lib/matplotlib/tests/test_sphinxext.py)
- [lib/matplotlib/tests/test_testing.py](lib/matplotlib/tests/test_testing.py)
- [tools/boilerplate.py](tools/boilerplate.py)
- [tools/make_icons.py](tools/make_icons.py)
- [tools/triage_tests.py](tools/triage_tests.py)
- [tools/visualize_tests.py](tools/visualize_tests.py)

</details>



## Purpose and Scope

Matplotlib utilizes a comprehensive testing infrastructure built on top of `pytest` to ensure numerical precision, rendering fidelity across backends, backward compatibility, and proper interactive behavior. The testing system covers baseline image comparisons, configuration isolation fixtures, subprocess-isolated interactive backend checks, and regression utilities.

Sources: `lib/matplotlib/testing/conftest.py:10-84` [lib/matplotlib/testing/conftest.py:10-84](), `lib/matplotlib/testing/decorators.py:23-33` [lib/matplotlib/testing/decorators.py:23-33]()

---

## Image Comparison and Reference Testing (`baseline_images`)

Image regression testing is driven by decorators that render figures and compare output files (`.png`, `.pdf`, `.svg`, `.eps`) against known-good baseline images. 

The core comparison machinery resides in `lib/matplotlib/testing/compare.py` [lib/matplotlib/testing/compare.py:1-546]() and `lib/matplotlib/testing/decorators.py` [lib/matplotlib/testing/decorators.py:1-476](). When an image comparison test runs via `_ImageComparisonBase.compare()` [lib/matplotlib/testing/decorators.py:154-178](), the actual figure is saved to disk, the corresponding baseline image is located and linked via `_ImageComparisonBase.copy_baseline()` [lib/matplotlib/testing/decorators.py:128-152](), and `compare_images()` evaluates pixel differences. If the root-mean-square (RMS) error exceeds the specified tolerance (`tol`), `_raise_on_image_difference()` [lib/matplotlib/testing/decorators.py:101-111]() raises an `ImageComparisonFailure`.

```mermaid
graph TD
    A["TestFunction"] -->|Calls| B["_ImageComparisonBase.compare"]
    B -->|Saves actual figure| C["actual_path"]
    B -->|Retrieves reference| D["_ImageComparisonBase.copy_baseline"]
    D -->|Copies or symlinks| E["expected_path"]
    C --> F["compare_images"]
    E --> F
    F -->|Computes RMS error| G{"Error > tol?"}
    G -->|Yes| H["ImageComparisonFailure"]
    G -->|No| I["TestPass"]

    sub5["Code Entity Space"]
    B --- B_ent["_ImageComparisonBase.compare()"]
    D --- D_ent["_ImageComparisonBase.copy_baseline()"]
    F --- F_ent["compare_images()"]
    H --- H_ent["ImageComparisonFailure"]
```
*Figure 1: Data flow and execution path for image regression comparison.*

Sources: `lib/matplotlib/testing/compare.py:1-547` [lib/matplotlib/testing/compare.py:1-546](), `lib/matplotlib/testing/decorators.py:101-178` [lib/matplotlib/testing/decorators.py:101-178]()

---

## Test Decorators and Conftest Fixtures

Pytest configuration and test setup are controlled by `lib/matplotlib/testing/conftest.py` [lib/matplotlib/testing/conftest.py:1-210]() and `lib/matplotlib/testing/decorators.py` [lib/matplotlib/testing/decorators.py:1-476]().

The `pytest_configure()` hook registers custom markers (`flaky`, `timeout`, `backend`, `baseline_images`, `pytz`) and forces the non-interactive `agg` backend for test runs [lib/matplotlib/testing/conftest.py:10-33]().

The autouse fixture `mpl_test_settings()` wraps every test case by entering `_cleanup_cm()` [lib/matplotlib/testing/decorators.py:23-33]() to reset the unit registry [lib/matplotlib/testing/decorators.py:25-31](), close all open figures [lib/matplotlib/testing/decorators.py:32](), and restore `rcParams` defaults using `matplotlib.rcdefaults()` [lib/matplotlib/testing/conftest.py:40-61]().

```mermaid
graph TD
    A["pytest execution"] --> B["pytest_configure"]
    B -->|Sets default backend| C["matplotlib.use('agg')"]
    D["Test execution"] --> E["mpl_test_settings (autouse fixture)"]
    E --> F["_cleanup_cm context manager"]
    F -->|Resets state| G["matplotlib.units.registry.clear()"]
    F -->|Closes figures| H["plt.close('all')"]
    F -->|Restores rc| I["matplotlib.rcdefaults()"]

    sub6["Code Entity Space"]
    B --- B_ent["pytest_configure()"]
    E --- E_ent["mpl_test_settings()"]
    F --- F_ent["_cleanup_cm()"]
    G --- G_ent["matplotlib.units.registry"]
    H --- H_ent["plt.close()"]
    I --- I_ent["matplotlib.rcdefaults()"]
```
*Figure 2: Lifecycle of test setup, isolation fixtures, and cleanup procedures.*

Sources: `lib/matplotlib/testing/conftest.py:10-84` [lib/matplotlib/testing/conftest.py:10-84](), `lib/matplotlib/testing/decorators.py:23-33` [lib/matplotlib/testing/decorators.py:23-33]()

---

## Interactive and GUI Backend Testing

Testing interactive event loops, toolbars, and GUI backends (such as `TkAgg`, `QtAgg`, `Gtk4Agg`) requires process isolation to prevent event queue pollution and mainloop deadlocks between test cases. 

Helper utilities in `lib/matplotlib/testing/__init__.py` [lib/matplotlib/testing/__init__.py:1-317]() (`subprocess_run_helper()`) and specialized test modules like `lib/matplotlib/tests/test_backend_tk.py` [lib/matplotlib/tests/test_backend_tk.py:1-327]() and `lib/matplotlib/tests/test_backends_interactive.py` [lib/matplotlib/tests/test_backends_interactive.py:1-797]() execute tests in separate Python processes.

- `_isolated_tk_test()` wraps Tkinter tests, enforcing backend configuration via environment variables (`MPLBACKEND="TkAgg"`) and verifying clean exit statuses [lib/matplotlib/tests/test_backend_tk.py:18-68]().
- `_WaitForStringPopen` subclasses `subprocess.Popen` to manage interactive processes, providing timeout safeguards and stream synchronization [lib/matplotlib/tests/test_backends_interactive.py:25-50]().

Sources: `lib/matplotlib/testing/__init__.py:132-181` [lib/matplotlib/testing/__init__.py:132-181](), `lib/matplotlib/tests/test_backend_tk.py:18-68` [lib/matplotlib/tests/test_backend_tk.py:18-68](), `lib/matplotlib/tests/test_backends_interactive.py:25-50` [lib/matplotlib/tests/test_backends_interactive.py:25-50]()

---

## Triage and Visualization Tools

Matplotlib includes helper scripts under `tools/` for managing and inspecting test failures:
- `tools/triage_tests.py`: Assists developers in reviewing failed image comparison tests by displaying actual, expected, and difference images side-by-side.
- `tools/visualize_tests.py`: Generates HTML summaries of test artifacts.
- Caching helpers (`_get_cache_path()`) in `lib/matplotlib/testing/compare.py` [lib/matplotlib/testing/compare.py:38-42]() maintain persistent lookup directories for test hashes and conversion outputs.

Sources: `lib/matplotlib/testing/compare.py:38-42` [lib/matplotlib/testing/compare.py:38-42]()

---

# Page: Build System and CI

# Build System and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [.clang-tidy](.clang-tidy)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/labeler.yml](.github/labeler.yml)
- [.github/workflows/autoclose_schedule.yml](.github/workflows/autoclose_schedule.yml)
- [.github/workflows/cibuildwheel.yml](.github/workflows/cibuildwheel.yml)
- [.github/workflows/circleci.yml](.github/workflows/circleci.yml)
- [.github/workflows/clean_pr.yml](.github/workflows/clean_pr.yml)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/cygwin.yml](.github/workflows/cygwin.yml)
- [.github/workflows/good-first-issue.yml](.github/workflows/good-first-issue.yml)
- [.github/workflows/labeler.yml](.github/workflows/labeler.yml)
- [.github/workflows/linting.yml](.github/workflows/linting.yml)
- [.github/workflows/mypy-stubtest.yml](.github/workflows/mypy-stubtest.yml)
- [.github/workflows/nightlies.yml](.github/workflows/nightlies.yml)
- [.github/workflows/stale-tidy.yml](.github/workflows/stale-tidy.yml)
- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.github/workflows/wasm.yml](.github/workflows/wasm.yml)
- [.github/workflows/zizmor.yml](.github/workflows/zizmor.yml)
- [.github/zizmor.yml](.github/zizmor.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [.svglintrc.mjs](.svglintrc.mjs)
- [LICENSE/LICENSE_SOLARIZED](LICENSE/LICENSE_SOLARIZED)
- [ci/check_version_number.py](ci/check_version_number.py)
- [ci/check_wheel_licenses.py](ci/check_wheel_licenses.py)
- [ci/codespell-ignore-words.txt](ci/codespell-ignore-words.txt)
- [ci/export_sdist_name.py](ci/export_sdist_name.py)
- [ci/minver-requirements.txt](ci/minver-requirements.txt)
- [doc/api/next_api_changes/README.rst](doc/api/next_api_changes/README.rst)
- [doc/api/next_api_changes/development/31740_REC.rst](doc/api/next_api_changes/development/31740_REC.rst)
- [doc/devel/api_changes.rst](doc/devel/api_changes.rst)
- [doc/install/dependencies.rst](doc/install/dependencies.rst)
- [doc/release/next_whats_new/minimum_macos.rst](doc/release/next_whats_new/minimum_macos.rst)
- [environment.yml](environment.yml)
- [extern/meson.build](extern/meson.build)
- [meson.build](meson.build)
- [pyproject.toml](pyproject.toml)
- [subprojects/freetype2.wrap](subprojects/freetype2.wrap)
- [subprojects/harfbuzz.wrap](subprojects/harfbuzz.wrap)
- [subprojects/libraqm.wrap](subprojects/libraqm.wrap)
- [subprojects/packagefiles/0001-Don-t-force-any-diagnostics-to-be-errors.patch](subprojects/packagefiles/0001-Don-t-force-any-diagnostics-to-be-errors.patch)
- [subprojects/packagefiles/freetype-2.14.1-static-harfbuzz.patch](subprojects/packagefiles/freetype-2.14.1-static-harfbuzz.patch)
- [subprojects/packagefiles/freetype-2.14.1-wasm-visibility.patch](subprojects/packagefiles/freetype-2.14.1-wasm-visibility.patch)
- [subprojects/sheenbidi.wrap](subprojects/sheenbidi.wrap)
- [tools/run_clang_tidy.py](tools/run_clang_tidy.py)

</details>



### Purpose and Scope
This document details Matplotlib's build infrastructure, configuration files, subproject wrapping strategy, continuous integration (CI) workflows on GitHub Actions and CircleCI, binary wheel compilation via `cibuildwheel`, and code quality enforcement using pre-commit hooks and static analysis tools.

---

## 1. Build Configuration and Meson Integration (`pyproject.toml`)

Matplotlib uses `meson-python` as its build backend, specified inside `pyproject.toml` [pyproject.toml:53-54](). The build system requires `meson-python`, `pybind11`, and `setuptools_scm` to orchestrate compilation of C++ extensions and packaging of Python modules [pyproject.toml:56-62]().

Metadata, runtime dependencies (such as `contourpy`, `numpy`, `cycler`, and `fonttools`), and minimum Python requirements (`>=3.12`) are declared under the `[project]` table [pyproject.toml:1-42](). Version management is handled dynamically by `setuptools_scm` using git tags and release branch semantics [pyproject.toml:164-169]().

```mermaid
graph TD
    A["pyproject.toml"] -->|Defines build-backend| B["mesonpy"]
    A -->|Declares requirements| C["setuptools_scm"]
    A -->|Specifies pybind11| D["pybind11"]
    B -->|Invokes build steps| E["meson.build"]
    C -->|Generates dynamic version| F["matplotlib/__init__.py"]
```
*Diagram 1: Build System Entity Relationships*

Sources: `pyproject.toml` [pyproject.toml:1-169]()

---

## 2. Vendored Code and Subproject Wraps (`extern/agg` and `subprojects/`)

Matplotlib bundles its own copy of the Anti-Grain Geometry (AGG) C++ rendering engine under `extern/agg` [doc/install/dependencies.rst:110-112](). 

For external C/C++ dependencies like FreeType, HarfBuzz, and Qhull, Meson subproject wrap files are provided in `subprojects/` [doc/install/dependencies.rst:114-129](). By default, Matplotlib downloads and builds vendored versions during installation to ensure reproducible font rasterization across testing platforms [doc/install/dependencies.rst:127-129](). System libraries can be enforced by passing setup arguments to Meson (e.g., `-Dsystem-freetype=true`) [doc/install/dependencies.rst:135-144]().

| Subproject Wrap | Purpose | Source / Reference |
| :--- | :--- | :--- |
| `subprojects/freetype2.wrap` | Font rendering library | [doc/install/dependencies.rst:116-120]() |
| `subprojects/harfbuzz.wrap` | Text shaping engine | [subprojects/harfbuzz.wrap]() |
| `subprojects/sheenbidi.wrap` | Bidirectional text algorithm | [subprojects/sheenbidi.wrap]() |
| `subprojects/libraqm.wrap` | Complex text layout library | [subprojects/libraqm.wrap]() |

Sources: `doc/install/dependencies.rst` [doc/install/dependencies.rst:110-144](), `subprojects/`

---

## 3. Continuous Integration Workflows (GitHub Actions & CircleCI)

Matplotlib relies on a hybrid CI architecture utilizing GitHub Actions for core test matrices [-.github/workflows/tests.yml:32-101](), linting [-.github/workflows/linting.yml:1-139](), and wheel building [-.github/workflows/cibuildwheel.yml:24-147](), alongside CircleCI for documentation builds [-.circleci/config.yml:132-152]().

```mermaid
graph TD
    A["GitHub Actions PR / Push"] --> B["tests.yml Test Matrix"]
    A --> C["linting.yml Ruff & Mypy"]
    A --> D["cibuildwheel.yml Wheels"]
    E["CircleCI Pipeline"] --> F["config.yml doc-build"]
    F --> G["Artifacts Redirector"]
```
*Diagram 2: CI Architecture Job Dispatch*

### GitHub Actions Test Matrix
The test workflow (`.github/workflows/tests.yml`) executes tests across a matrix of operating systems (Ubuntu, macOS) and Python versions (including free-threaded builds like `3.14t` and `3.15t`) [-.github/workflows/tests.yml:48-101](). It installs OS dependencies, compilers, and rendering libraries prior to running pytest [-.github/workflows/tests.yml:115-183]().

### CircleCI Documentation Pipeline
Documentation is compiled using CircleCI (`.circleci/config.yml`), which executes `make html` within the `doc/` directory, caches Sphinx environments, and posts build errors/warnings back to pull requests using `reviewdog` [-.circleci/config.yml:132-188]().

Sources: `-.github/workflows/tests.yml` [-.github/workflows/tests.yml:32-183](), `-.circleci/config.yml` [-.circleci/config.yml:132-188](), `-.github/workflows/circleci.yml` [-.github/workflows/circleci.yml:1-79]()

---

## 4. Binary Wheel Generation and Distribution (`cibuildwheel`)

Binary wheel compilation is managed by `.github/workflows/cibuildwheel.yml` [-.github/workflows/cibuildwheel.yml:1-148](). The workflow consists of two main jobs:

1. **`build_sdist`**: Builds the source distribution (`.tar.gz`) using `python -m build --sdist` and validates README rendering with `twine check` [-.github/workflows/cibuildwheel.yml:24-73]().
2. **`build_wheels`**: Uses `pypa/cibuildwheel` across Linux (`x86_64`, `aarch64`), Windows (`AMD64`, `ARM64`), and macOS (`x86_64`, `arm64`) for supported CPython versions [-.github/workflows/cibuildwheel.yml:74-147]().

Nightly wheels are automatically collected and uploaded to Anaconda Cloud via `.github/workflows/nightlies.yml` [-.github/workflows/nightlies.yml:1-67]().

Sources: `-.github/workflows/cibuildwheel.yml` [-.github/workflows/cibuildwheel.yml:1-148](), `-.github/workflows/nightlies.yml` [-.github/workflows/nightlies.yml:1-67]()

---

## 5. Code Quality Control, Linting, and Pre-Commit Hooks (`.pre-commit-config.yaml`)

Local and CI code hygiene is enforced via `pre-commit` hooks configured in `.pre-commit-config.yaml` [-.pre-commit-config.yaml:1-135]() and checked on pull requests via `.github/workflows/linting.yml` [-.github/workflows/linting.yml:1-139]().

Key integrated linters and static analysis tools include:
* **Ruff (`ruff-check`)**: Lints Python files and sorts gallery imports [-.pre-commit-config.yaml:45-56]().
* **Mypy**: Performs static type checking against codebase annotations [-.pre-commit-config.yaml:31-44]().
* **Codespell**: Detects spelling errors across source, documentation, and configuration files [-.pre-commit-config.yaml:57-66]().
* **Yamllint & Shellcheck**: Validates YAML configurations and shell scripts [-.pre-commit-config.yaml:74-82]().
* **JSON Schema Validators**: Ensures correctness of GitHub workflows, CircleCI configurations, and Conda environment files [-.pre-commit-config.yaml:95-130]().

Sources: `-.pre-commit-config.yaml` [-.pre-commit-config.yaml:1-135](), `-.github/workflows/linting.yml` [-.github/workflows/linting.yml:1-139]()

---

# Page: Contributing and Project Governance

# Contributing and Project Governance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.devcontainer/setup.sh](.devcontainer/setup.sh)
- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/documentation.yml](.github/ISSUE_TEMPLATE/documentation.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/ISSUE_TEMPLATE/maintenance.yml](.github/ISSUE_TEMPLATE/maintenance.yml)
- [.github/ISSUE_TEMPLATE/tag_proposal.yml](.github/ISSUE_TEMPLATE/tag_proposal.yml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/codecov.yml](.github/codecov.yml)
- [.github/workflows/autoclose_comment.yml](.github/workflows/autoclose_comment.yml)
- [.mailmap](.mailmap)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [INSTALL.rst](INSTALL.rst)
- [doc/api/prev_api_changes/api_changes_0.99.rst](doc/api/prev_api_changes/api_changes_0.99.rst)
- [doc/devel/MEP/MEP08.rst](doc/devel/MEP/MEP08.rst)
- [doc/devel/MEP/MEP09.rst](doc/devel/MEP/MEP09.rst)
- [doc/devel/MEP/MEP10.rst](doc/devel/MEP/MEP10.rst)
- [doc/devel/MEP/MEP11.rst](doc/devel/MEP/MEP11.rst)
- [doc/devel/MEP/MEP12.rst](doc/devel/MEP/MEP12.rst)
- [doc/devel/MEP/MEP13.rst](doc/devel/MEP/MEP13.rst)
- [doc/devel/MEP/MEP14.rst](doc/devel/MEP/MEP14.rst)
- [doc/devel/MEP/MEP15.rst](doc/devel/MEP/MEP15.rst)
- [doc/devel/MEP/MEP19.rst](doc/devel/MEP/MEP19.rst)
- [doc/devel/MEP/MEP22.rst](doc/devel/MEP/MEP22.rst)
- [doc/devel/MEP/MEP24.rst](doc/devel/MEP/MEP24.rst)
- [doc/devel/MEP/MEP25.rst](doc/devel/MEP/MEP25.rst)
- [doc/devel/MEP/MEP26.rst](doc/devel/MEP/MEP26.rst)
- [doc/devel/MEP/MEP27.rst](doc/devel/MEP/MEP27.rst)
- [doc/devel/MEP/MEP28.rst](doc/devel/MEP/MEP28.rst)
- [doc/devel/MEP/MEP29.rst](doc/devel/MEP/MEP29.rst)
- [doc/devel/MEP/README.rst](doc/devel/MEP/README.rst)
- [doc/devel/MEP/index.rst](doc/devel/MEP/index.rst)
- [doc/devel/MEP/template.rst](doc/devel/MEP/template.rst)
- [doc/devel/codespaces.md](doc/devel/codespaces.md)
- [doc/devel/coding_guide.rst](doc/devel/coding_guide.rst)
- [doc/devel/contribute.rst](doc/devel/contribute.rst)
- [doc/devel/development_setup.rst](doc/devel/development_setup.rst)
- [doc/devel/development_workflow.rst](doc/devel/development_workflow.rst)
- [doc/devel/document.rst](doc/devel/document.rst)
- [doc/devel/index.rst](doc/devel/index.rst)
- [doc/devel/license.rst](doc/devel/license.rst)
- [doc/devel/pr_guide.rst](doc/devel/pr_guide.rst)
- [doc/devel/release_guide.rst](doc/devel/release_guide.rst)
- [doc/devel/style_guide.rst](doc/devel/style_guide.rst)
- [doc/devel/testing.rst](doc/devel/testing.rst)
- [doc/devel/triage.rst](doc/devel/triage.rst)
- [doc/project/code_of_conduct.rst](doc/project/code_of_conduct.rst)
- [doc/project/credits.rst](doc/project/credits.rst)
- [doc/project/generate_credits.py](doc/project/generate_credits.py)
- [doc/project/history.rst](doc/project/history.rst)
- [doc/project/index.rst](doc/project/index.rst)
- [doc/project/mission.rst](doc/project/mission.rst)
- [tools/autoclose_prs.py](tools/autoclose_prs.py)
- [tools/gh_api.py](tools/gh_api.py)
- [tools/github_stats.py](tools/github_stats.py)

</details>



## Purpose and Scope

This wiki page documents the development infrastructure, coding standards, contribution workflows, release processes, issue triage, project governance, and utility tools for the Matplotlib codebase. It provides a technical reference for contributors and maintainers working within `matplotlib/matplotlib`.

Sources: `doc/devel/contribute.rst:1-172()`, `doc/devel/index.rst:1-235()`

---

## 1. Coding Guidelines and Style

Matplotlib enforces strict coding standards to maintain readability, cross-platform consistency, and performance across its Python and C++ layers.

### Python Formatting and PEP 8
Python source files adhere to PEP 8 standards with a modified maximum line length of 88 characters [doc/devel/coding_guide.rst:18-22()]. Compliance is verified using `ruff` [doc/devel/coding_guide.rst:18-21()]. Developers run checks via:
```bash
python -m pip install ruff
ruff check /path/to/module.py
ruff check --fix
```
Matplotlib explicitly avoids the `black` auto-formatter due to its limitations in handling mathematical expression semantics [doc/devel/coding_guide.rst:34-36()].

### Import Conventions
Modules must follow standard scientific Python import conventions [doc/devel/coding_guide.rst:49-56()]:
* `import numpy as np`
* `import numpy.ma as ma`
* `import matplotlib as mpl`
* `import matplotlib.pyplot as plt`
* `import matplotlib.cbook as cbook`
* `import matplotlib.patches as mpatches`

Internal modules must access configuration parameters via `mpl.rcParams` rather than `from matplotlib import rcParams` to avoid initialization order failures before the configuration singleton is built [doc/devel/coding_guide.rst:58-61()].

### Type Hints and Mypy
Public APIs utilize mypy type hints primarily stored in external stub files (`*.pyi`), with exceptions like `pyplot.py` which is type-hinted inline [doc/devel/coding_guide.rst:90-96()]. Stub files can be validated locally via `tox -e stubtest` [doc/devel/coding_guide.rst:98-100()].

### C/C++ Extensions and `clang-tidy`
C and C++ extensions reside in `src/` and conform to PEP 7 guidelines [doc/devel/coding_guide.rst:112-118()]. Python-C interface binders are isolated into files ending in `_wrap.cpp` or `_wrapper.cpp` [doc/devel/coding_guide.rst:119-122()]. Static analysis is performed using `clang-tidy` configured via `.clang-tidy` and executed by `tools/run_clang_tidy.py` [doc/devel/coding_guide.rst:136-161()].

```mermaid
graph TD
    A["DeveloperCli"] -->|executes| B["tools/run_clang_tidy.py"]
    B -->|reads config| C[".clang-tidy"]
    B -->|analyzes sources| D["src/ C++ extensions"]
    D -->|checks headers| E["extern/agg24-svn"]
    
    sub: "Code Entity Space"
    class A,B,C,D,E codeEntity;
```
*Figure 1: Static analysis pipeline mapping developer commands to C++ extension analysis files.*

Sources: `doc/devel/coding_guide.rst:1-178()`

---

## 2. Development Workflow and Pull Requests

Contributing code involves branching from `upstream/main`, implementing features or fixes, and submitting pull requests via GitHub.

### Repository Setup and Remotes
Developers fork the canonical repository (`https://github.com/matplotlib/matplotlib.git`) and clone their fork (`origin`) while registering the main repository as `upstream` [doc/devel/development_setup.rst:26-108()].

### Branching and Committing Strategy
To maintain a clean commit history:
1. Always create a task-specific feature branch from `upstream/main` [doc/devel/development_workflow.rst:19-24()]:
   ```bash
   git fetch upstream
   git checkout -b my-new-feature upstream/main
   ```
2. Stage and commit changes with concise messages [doc/devel/development_workflow.rst:44-48()]:
   ```bash
   git add lib/matplotlib/collections.py
   git commit -m 'Fix collection clipping bug'
   ```
3. Push changes to the fork and open a Pull Request against `matplotlib/matplotlib:main` [doc/devel/development_workflow.rst:49-51(), doc/devel/development_workflow.rst:170-176()].

### Pull Request Checklist
Pull requests must satisfy structural guidelines defined in `.github/PULL_REQUEST_TEMPLATE.md`, including:
* Descriptive titles [`.github/PULL_REQUEST_TEMPLATE.md:17-17()`].
* Unit or image-comparison tests for new code [`.github/PULL_REQUEST_TEMPLATE.md:18-18()`].
* Inclusion of examples or tutorials for plotting features [`.github/PULL_REQUEST_TEMPLATE.md:19-19()`].
* Release notes entries for public API alterations [`.github/PULL_REQUEST_TEMPLATE.md:20-20()`].

```mermaid
graph TD
    A["DeveloperFork"] -->|git clone| B["LocalWorkingCopy"]
    B -->|git checkout -b| C["FeatureBranch"]
    C -->|git push origin| D["GitHubPullRequest"]
    D -->|reviewed by maintainers| E["matplotlib/matplotlib:main"]

    sub: "Code Entity Space"
    class A,B,C,D,E codeEntity;
```
*Figure 2: Git workflow mapping repository forks to upstream integration.*

Sources: `doc/devel/development_setup.rst:1-202()`, `doc/devel/development_workflow.rst:1-190()`, `.github/PULL_REQUEST_TEMPLATE.md:1-22()`

---

## 3. Issue Triage and Helper Tools

The GitHub issue tracker serves as the primary coordination hub for bug reports, feature requests, and major development tracks [doc/devel/index.rst:29-34()].

### Triage Responsibilities
Contributors assist in triage by verifying reported bugs, applying descriptive issue labels, linking duplicate tickets, and guiding discussions [doc/contribute.rst:150-164()].

### GitHub Statistics Script (`tools/github_stats.py`)
Release managers aggregate closed pull requests, issues, and unique contributor metrics for release announcements using `tools/github_stats.py` [tools/github_stats.py:1-47()]. The script queries the GitHub REST API via helper functions in `tools/gh_api.py` [tools/github_stats.py:19-22()].

Sources: `doc/devel/contribute.rst:150-168()`, `tools/github_stats.py:1-209()`

---

## 4. Release Process and Versioning

Matplotlib uses **Intended Effort Versioning (EffVer)** (*macro.meso.micro*) to communicate upgrade complexity [doc/devel/release_guide.rst:16-20()].

* **Macro**: Releases requiring major user migration effort (e.g., v2.0, v3.0) [doc/devel/release_guide.rst:23-29()].
* **Meso**: Feature releases occurring approximately every 6 months [doc/devel/release_guide.rst:31-36()].
* **Micro**: Bug-fix releases published every 1-2 months [doc/devel/release_guide.rst:37-44()].

### Release Branching and Milestones
1. Upon entering feature freeze for a meso release (e.g., `v3.7.0`), a maintenance branch (`v3.7.x`) is created and pushed [doc/devel/release_guide.rst:57-70()]:
   ```bash
   git switch main
   git pull
   git switch -c v3.7.x
   git push DANGER v3.7.x
   ```
2. Active GitHub milestones are updated to require explicit backport targeting via labels [doc/devel/release_guide.rst:71-86()].

Sources: `doc/devel/release_guide.rst:1-187()`

---

## 5. Matplotlib Enhancement Proposals (MEPs) and Governance

Major architectural overhauls, new subsystem additions, or breaking changes follow the **Matplotlib Enhancement Proposal (MEP)** process. MEP documents reside in `doc/devel/MEP/` (e.g., `MEP12.rst`, `MEP25.rst`) and detail design rationales, proposed syntax modifications, and backward-compatibility considerations.

Project governance relies on core developers and steering committee consensus for roadmap prioritization, release approvals, and code merge authorities.

Sources: `doc/devel/index.rst:1-235()`

---

## 6. Helper Tools Catalog (`tools/`)

The repository includes automation and diagnostic utilities located in `tools/`:

| Tool Script | Purpose |
| :--- | :--- |
| `tools/run_clang_tidy.py` | Executes static analysis checks on C/C++ sources [doc/devel/coding_guide.rst:139-161()]. |
| `tools/github_stats.py` | Extracts GitHub contributor counts, closed issues, and pull request lists for release changelogs [tools/github_stats.py:3-48()]. |
| `tools/visualize_tests.py` | Compiles image-comparison test failure results into an HTML report [doc/devel/testing.rst:83-91()]. |
| `tools/triage_tests.py` | Interactive utility for accepting or rejecting test image regressions [doc/devel/testing.rst:92-99()]. |

Sources: `doc/devel/coding_guide.rst:136-161()`, `doc/devel/testing.rst:83-99()`, `tools/github_stats.py:1-48()`

---

# Page: Glossary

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