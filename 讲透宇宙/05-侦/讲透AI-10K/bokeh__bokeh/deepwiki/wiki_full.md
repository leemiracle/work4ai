# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bokehjs/src/lib/version.ts](bokehjs/src/lib/version.ts)
- [docs/bokeh/source/_images/examples/server/app/population.png](docs/bokeh/source/_images/examples/server/app/population.png)
- [docs/bokeh/source/_images/examples/server/app/population@2x.png](docs/bokeh/source/_images/examples/server/app/population@2x.png)
- [docs/bokeh/source/_templates/sections/footer.html](docs/bokeh/source/_templates/sections/footer.html)
- [docs/bokeh/source/docs/dev_guide/bokehjs.rst](docs/bokeh/source/docs/dev_guide/bokehjs.rst)
- [docs/bokeh/source/docs/dev_guide/documentation.rst](docs/bokeh/source/docs/dev_guide/documentation.rst)
- [docs/bokeh/source/docs/dev_guide/python.rst](docs/bokeh/source/docs/dev_guide/python.rst)
- [docs/bokeh/source/docs/dev_guide/setup.rst](docs/bokeh/source/docs/dev_guide/setup.rst)
- [docs/bokeh/source/docs/dev_guide/testing.rst](docs/bokeh/source/docs/dev_guide/testing.rst)
- [docs/bokeh/source/docs/dev_guide/writing_tests.rst](docs/bokeh/source/docs/dev_guide/writing_tests.rst)
- [docs/bokeh/source/docs/first_steps/first_steps_7.rst](docs/bokeh/source/docs/first_steps/first_steps_7.rst)
- [docs/bokeh/source/docs/gallery.json](docs/bokeh/source/docs/gallery.json)
- [docs/bokeh/source/docs/gallery.rst](docs/bokeh/source/docs/gallery.rst)
- [docs/bokeh/source/docs/user_guide/advanced/compat.rst](docs/bokeh/source/docs/user_guide/advanced/compat.rst)
- [docs/bokeh/source/docs/user_guide/output/export.rst](docs/bokeh/source/docs/user_guide/output/export.rst)
- [docs/bokeh/source/docs/user_guide/output/jupyter.rst](docs/bokeh/source/docs/user_guide/output/jupyter.rst)
- [examples/output/jupyter/ipywidgets/README.md](examples/output/jupyter/ipywidgets/README.md)
- [examples/plotting/customjs_expr.py](examples/plotting/customjs_expr.py)
- [examples/plotting/filtering.py](examples/plotting/filtering.py)
- [examples/server/app/README.md](examples/server/app/README.md)
- [src/bokeh/document/__init__.py](src/bokeh/document/__init__.py)
- [src/bokeh/plotting/__init__.py](src/bokeh/plotting/__init__.py)
- [src/bokeh/sampledata/__init__.py](src/bokeh/sampledata/__init__.py)
- [src/bokeh/server/views/app_index.html](src/bokeh/server/views/app_index.html)
- [tests/codebase/test_code_quality.py](tests/codebase/test_code_quality.py)
- [tests/codebase/test_no_request_host.py](tests/codebase/test_no_request_host.py)

</details>



Bokeh is an interactive visualization library that generates browser-based graphics from Python code. The project consists of two main components: a Python library for defining visualizations ([src/bokeh/]()) and a TypeScript library (BokehJS, [bokehjs/src/]()) for rendering them in web browsers.

Sources:
- [README.md:8-8]()
- [pyproject.toml:8-8]()
- [docs/bokeh/source/docs/dev_guide/setup.rst:6-8]()

## Core Purpose

Bokeh enables users to:

1. Create interactive plots and dashboards using Python code
2. Visualize large or streaming datasets with high performance
3. Deploy visualizations as standalone HTML files, Jupyter notebooks, or web applications
4. Build data applications without writing JavaScript

The library supports Python 3.10+ and runs in modern web browsers without requiring browser plugins.

Sources:
- [README.md:8-8]()
- [pyproject.toml:10-10]()

## Dual Architecture

Bokeh uses a two-language architecture where Python defines visualizations and TypeScript renders them.

**Dual Language Architecture**

```mermaid
graph LR
    User["User Code"] --> bokeh.plotting.figure
    bokeh.plotting.figure --> bokeh.models.Model
    bokeh.models.Model --> bokeh.document.Document
    bokeh.document.Document --> bokeh.core.json_encoder
    bokeh.core.json_encoder --> JSON["JSON"]
    JSON --> bokehjs.embed.standalone
    bokehjs.embed.standalone --> bokehjs.document.Document
    bokehjs.document.Document --> bokehjs.models.plots.Plot
    bokehjs.models.plots.Plot --> Canvas["HTML Canvas/SVG"]
```

### Data Flow Pipeline

1. **Python Models**: User creates visualization objects using classes from [src/bokeh/models/]() (e.g., `Plot`, `Circle`, `ColumnDataSource`)
2. **Document Container**: `bokeh.document.Document` ([src/bokeh/document/document.py]()) manages model lifecycle and relationships
3. **JSON Serialization**: `bokeh.core.json_encoder` converts Python models to JSON format
4. **HTML Generation**: `bokeh.embed` ([src/bokeh/embed/]()) generates HTML with embedded or linked JavaScript
5. **BokehJS Runtime**: Browser loads BokehJS from [bokehjs/src/lib/]() which deserializes JSON
6. **Rendering**: `PlotView` and related classes render to HTML Canvas, SVG, or WebGL

Sources:
- [docs/bokeh/source/docs/dev_guide/setup.rst:6-8]()
- [docs/bokeh/source/docs/dev_guide/python.rst:98-176]()
- [docs/bokeh/source/docs/dev_guide/bokehjs.rst:14-33]()

## Key Systems

### Python Model System

All Bokeh visualizations are built from model objects defined in [src/bokeh/models/](). Models use a property system for type-safe attribute definition.

**Model Hierarchy (Python)**

```mermaid
graph TD
    bokeh.core.has_props.HasProps --> bokeh.model.Model
    bokeh.model.Model --> bokeh.models.plots.Plot
    bokeh.model.Model --> bokeh.models.renderers.Renderer
    bokeh.model.Model --> bokeh.models.sources.ColumnDataSource
    bokeh.model.Model --> bokeh.models.tools.Tool
    bokeh.model.Model --> bokeh.models.widgets.Widget
    
    bokeh.models.renderers.Renderer --> bokeh.models.renderers.GlyphRenderer
    bokeh.models.renderers.Renderer --> bokeh.models.annotations.Annotation
```

**Key Model Classes:**
- `bokeh.core.has_props.HasProps`: Base class providing property system
- `bokeh.model.Model`: Base for all Bokeh models, adds serialization
- `bokeh.models.plots.Plot`: Main plotting container
- `bokeh.models.sources.ColumnDataSource`: Stores data as columns
- `bokeh.models.renderers.GlyphRenderer`: Renders visual glyphs
- `bokeh.models.glyphs.Circle`, `bokeh.models.glyphs.Line`: Visual mark types

**Property Types:**
- Defined in [src/bokeh/core/properties.py]()
- Examples: `Int`, `Float`, `String`, `List`, `Dict`, `Instance`, `Enum`
- Properties provide type validation and serialization

Sources:
- [docs/bokeh/source/docs/dev_guide/python.rst:98-176]()
- [src/bokeh/core/property/data_frame.py:50-127]()

### Document System

`bokeh.document.Document` ([src/bokeh/document/document.py]()) is the container for all models in a visualization. It manages:

- Model lifecycle and references via `DocumentModelManager`
- Event callbacks through `DocumentCallbackManager`
- Serialization to JSON for transmission to browser
- Synchronization between Python and JavaScript

Sources:
- [docs/bokeh/source/docs/dev_guide/python.rst:98-176]()

### BokehJS Frontend

BokehJS is the TypeScript library ([bokehjs/src/lib/]()) that runs in browsers. It mirrors the Python model structure and handles rendering and interaction.

**BokehJS Component Hierarchy**

```mermaid
graph TD
    bokehjs.models.plots.Plot --> bokehjs.models.plots.PlotView
    bokehjs.models.plots.PlotView --> bokehjs.models.canvas.Canvas
    bokehjs.models.plots.PlotView --> bokehjs.models.renderers.Renderer
    
    bokehjs.models.renderers.Renderer --> bokehjs.models.renderers.GlyphRenderer
    bokehjs.models.renderers.GlyphRenderer --> bokehjs.models.glyphs.Glyph
    
    bokehjs.models.plots.PlotView --> bokehjs.models.tools.Toolbar
    bokehjs.models.tools.Toolbar --> bokehjs.models.tools.PanTool
    bokehjs.models.tools.Toolbar --> bokehjs.models.tools.WheelZoomTool
    
    bokehjs.models.canvas.Canvas --> CanvasRenderingContext2D["Canvas 2D API"]
    bokehjs.models.canvas.Canvas --> SVGRenderingContext2D["SVG Rendering"]
    bokehjs.models.canvas.Canvas --> WebGLRenderingContext["WebGL via regl"]
```

**Key BokehJS Classes:**
- `bokehjs/src/lib/models/plots/plot.ts`: `Plot` model and `PlotView` for rendering
- `bokehjs/src/lib/models/canvas/canvas.ts`: Manages rendering layers
- `bokehjs/src/lib/models/renderers/glyph_renderer.ts`: `GlyphRenderer` for drawing glyphs
- `bokehjs/src/lib/core/ui_events.ts`: `UIEventBus` for event routing
- `bokehjs/src/lib/models/layouts/layout_dom.ts`: `LayoutDOM` for responsive layouts

Sources:
- [docs/bokeh/source/docs/dev_guide/bokehjs.rst:40-56]()
- [docs/bokeh/source/docs/dev_guide/bokehjs.rst:180-285]()

## Build Integration

Bokeh's build system ([setup.py](), [bokehjs/make/]()) coordinates Python packaging with BokehJS compilation.

**Build Process**

```mermaid
graph LR
    setup.py --> build_or_install_bokehjs
    build_or_install_bokehjs --> node_make_build["node make build"]
    node_make_build --> TypeScript["TypeScript 5.9.2"]
    node_make_build --> LESS["LESS Stylesheets"]
    TypeScript --> Terser["Terser Minification"]
    LESS --> Terser
    Terser --> bokeh-3.8.0.min.js
    Terser --> bokeh-widgets-3.8.0.min.js
    Terser --> bokeh-tables-3.8.0.min.js
    bokeh-3.8.0.min.js --> src/bokeh/server/static
    bokeh-widgets-3.8.0.min.js --> src/bokeh/server/static
    bokeh-tables-3.8.0.min.js --> src/bokeh/server/static
```

**Key Build Files:**
- [setup.py](): Python package build, invokes BokehJS compilation
- [bokehjs/make/main.ts](): BokehJS build orchestration
- [bokehjs/package.json](): npm workspace configuration, defines `@bokeh/bokehjs` package
- [pyproject.toml](): Project metadata and dependencies

The build produces:
- Python wheel with BokehJS embedded in [src/bokeh/server/static/]()
- npm package `@bokeh/bokehjs`
- Multiple specialized bundles (core, widgets, tables, mathjax, WebGL)
- SRI hashes for CDN distribution

Sources:
- [docs/bokeh/source/docs/dev_guide/setup.rst:223-260]()
- [pyproject.toml:1-8]()

## Development Setup

Setting up a Bokeh development environment requires both Python and Node.js toolchains.

**Environment Setup:**
1. Install conda package manager
2. Create environment from [conda/environment-test-3.10.yml]() (or 3.11, 3.12, 3.13)
3. Run `npm ci` in [bokehjs/]() to install JavaScript dependencies
4. Run `pip install -e .` to build BokehJS and install Bokeh in editable mode

**Key Environment Variables:**
- `BOKEH_RESOURCES`: Controls which BokehJS version to load (`inline`, `absolute-dev`, `server-dev`)
- `BOKEH_DEV`: Enables development settings (unminified JS, debug logging)

**Testing Commands:**
- `pytest tests/unit`: Python unit tests
- `pytest tests/test_bokehjs.py`: All BokehJS tests
- `node make test`: BokehJS unit and integration tests
- `pytest tests/codebase`: Code quality checks (ruff, ESLint, isort)

Sources:
- [docs/bokeh/source/docs/dev_guide/setup.rst:99-260]()
- [docs/bokeh/source/docs/dev_guide/testing.rst:52-78]()
- [.pre-commit-config.yaml:1-90]()

## Distribution Channels

Bokeh is distributed through multiple package managers:

| Channel | Command | Contents |
|---------|---------|----------|
| PyPI | `pip install bokeh` | Python library + embedded BokehJS |
| Conda | `conda install bokeh` | Python library + embedded BokehJS |
| npm | `npm install @bokeh/bokehjs` | JavaScript library only |
| CDN | `<script src="https://cdn.bokeh.org/...">` | Hosted JavaScript bundles |

All distributions include the same BokehJS bundles compiled from [bokehjs/src/lib/](). The Python packages embed these in [src/bokeh/server/static/]().

Sources:
- [README.md:145-154]()
- [conda/recipe/meta.yaml:1-52]()

## Output Methods

Bokeh supports three primary output methods:

**Standalone HTML Files**

```python
from bokeh.plotting import figure, output_file, save, show
from bokeh.embed import file_html
from bokeh.resources import CDN

output_file("plot.html")  # Configure output
p = figure()
p.circle([1, 2], [3, 4])
show(p)  # Generates HTML and opens browser
```

Uses [src/bokeh/io/output.py]() and [src/bokeh/embed/standalone.py]() to generate HTML with embedded or linked BokehJS.

**Jupyter Notebooks**

```python
from bokeh.plotting import figure, output_notebook, show

output_notebook()  # Configure for notebook display
p = figure()
p.circle([1, 2], [3, 4])
show(p)  # Displays inline in notebook
```

Uses [src/bokeh/io/notebook.py]() to render in Jupyter environments. Requires `jupyter_bokeh` extension for JupyterLab.

**Bokeh Server**

```python
# Run with: bokeh serve app.py
from bokeh.plotting import curdoc, figure

p = figure()
p.circle([1, 2], [3, 4])
curdoc().add_root(p)
```

Uses [src/bokeh/server/]() to create interactive web applications with Python callbacks.

Sources:
- [docs/bokeh/source/docs/first_steps/first_steps_7.rst:14-46]()
- [docs/bokeh/source/docs/user_guide/output/jupyter.rst:1-89]()
- [docs/bokeh/source/docs/user_guide/output/export.rst:1-113]()

## Visualization Examples

Bokeh includes extensive examples in [examples/](). Categories include:

- **Basic plots**: Scatter, line, bar, area plots ([examples/basic/]())
- **Styling**: Themes, colors, layouts ([examples/styling/]())
- **Topics**: Geographic, network, statistical visualizations ([examples/topics/]())
- **Interaction**: Tools, linking, JavaScript callbacks ([examples/interaction/]())
- **Server apps**: Full applications with Python callbacks ([examples/server/app/]())

Example gallery available at: [docs/bokeh/source/docs/gallery.json]()

Sources:
- [docs/bokeh/source/docs/gallery.json:1-100]()
- [docs/bokeh/source/docs/gallery.rst:1-81]()
- [examples/server/app/README.md:1-74]()

## Version and Release Management

Bokeh follows semantic versioning and has a structured release process:

1. **Development**: Daily development on the main branch
2. **Release Candidates**: Pre-release versions for testing
3. **Releases**: Stable releases published to PyPI, Conda, and NPM

Sources:
- [docs/CHANGELOG:1-58]()
- [docs/bokeh/switcher.json:1-31]()

This overview provides a high-level understanding of the Bokeh system architecture and components. For more detailed information about specific subsystems, please refer to the other wiki pages in this documentation.

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bokehjs/src/lib/base.ts](bokehjs/src/lib/base.ts)
- [bokehjs/src/lib/core/resolvers.ts](bokehjs/src/lib/core/resolvers.ts)
- [bokehjs/src/lib/document/defs.ts](bokehjs/src/lib/document/defs.ts)
- [bokehjs/src/lib/index.ts](bokehjs/src/lib/index.ts)
- [docs/bokeh/source/_images/examples/server/app/population.png](docs/bokeh/source/_images/examples/server/app/population.png)
- [docs/bokeh/source/_images/examples/server/app/population@2x.png](docs/bokeh/source/_images/examples/server/app/population@2x.png)
- [docs/bokeh/source/_templates/sections/footer.html](docs/bokeh/source/_templates/sections/footer.html)
- [docs/bokeh/source/docs/dev_guide/bokehjs.rst](docs/bokeh/source/docs/dev_guide/bokehjs.rst)
- [docs/bokeh/source/docs/dev_guide/documentation.rst](docs/bokeh/source/docs/dev_guide/documentation.rst)
- [docs/bokeh/source/docs/dev_guide/python.rst](docs/bokeh/source/docs/dev_guide/python.rst)
- [docs/bokeh/source/docs/dev_guide/setup.rst](docs/bokeh/source/docs/dev_guide/setup.rst)
- [docs/bokeh/source/docs/dev_guide/testing.rst](docs/bokeh/source/docs/dev_guide/testing.rst)
- [docs/bokeh/source/docs/dev_guide/writing_tests.rst](docs/bokeh/source/docs/dev_guide/writing_tests.rst)
- [docs/bokeh/source/docs/first_steps/first_steps_7.rst](docs/bokeh/source/docs/first_steps/first_steps_7.rst)
- [docs/bokeh/source/docs/gallery.json](docs/bokeh/source/docs/gallery.json)
- [docs/bokeh/source/docs/gallery.rst](docs/bokeh/source/docs/gallery.rst)
- [docs/bokeh/source/docs/user_guide/advanced/compat.rst](docs/bokeh/source/docs/user_guide/advanced/compat.rst)
- [docs/bokeh/source/docs/user_guide/output/export.rst](docs/bokeh/source/docs/user_guide/output/export.rst)
- [docs/bokeh/source/docs/user_guide/output/jupyter.rst](docs/bokeh/source/docs/user_guide/output/jupyter.rst)
- [docs/bokeh/source/docs/user_guide/topics/graph.rst](docs/bokeh/source/docs/user_guide/topics/graph.rst)
- [examples/output/jupyter/ipywidgets/README.md](examples/output/jupyter/ipywidgets/README.md)
- [examples/plotting/customjs_expr.py](examples/plotting/customjs_expr.py)
- [examples/plotting/filtering.py](examples/plotting/filtering.py)
- [examples/server/app/README.md](examples/server/app/README.md)
- [src/bokeh/document/__init__.py](src/bokeh/document/__init__.py)
- [src/bokeh/plotting/__init__.py](src/bokeh/plotting/__init__.py)
- [src/bokeh/sampledata/__init__.py](src/bokeh/sampledata/__init__.py)
- [src/bokeh/server/views/app_index.html](src/bokeh/server/views/app_index.html)
- [src/bokeh/util/strings.py](src/bokeh/util/strings.py)
- [tests/codebase/test_code_quality.py](tests/codebase/test_code_quality.py)
- [tests/codebase/test_no_request_host.py](tests/codebase/test_no_request_host.py)
- [tests/unit/bokeh/core/test_query.py](tests/unit/bokeh/core/test_query.py)
- [tests/unit/bokeh/util/test_strings.py](tests/unit/bokeh/util/test_strings.py)

</details>



## Purpose and Scope

This document explains Bokeh's high-level system architecture, focusing on how its dual Python/TypeScript design enables interactive visualizations in web browsers. It covers:

- The Python backend's role in model definition, state management, and HTML generation
- The TypeScript frontend (BokehJS) responsible for browser-based rendering and interaction
- The build system that bridges Python and JavaScript during package installation
- The data flow from Python code to rendered browser output

For details on specific subsystems, see:
- Python model and property system: [Model and Property System](#3.1)
- Document state management: [Document System](#3.2)
- HTML generation: [HTML and Template Generation](#3.5)
- BokehJS rendering: [Rendering Pipeline](#2.2)
- Build process: [Build Integration](#4)

## Dual-Architecture Overview

Bokeh uses a client-server architecture where Python code runs on the backend and TypeScript code runs in the browser:

```mermaid
graph TB
    subgraph "Python Backend"
        PY_CODE["Python User Code"]
        MODELS["Model System<br/>HasProps, Property types"]
        DOCUMENT["Document<br/>State container"]
        EMBED["embed.file_html<br/>Template rendering"]
    end
    
    subgraph "Build System"
        SETUP["setup.py<br/>Build, EditableWheel, Sdist"]
        NODE_BUILD["node make build<br/>TypeScript compilation"]
    end
    
    subgraph "TypeScript Frontend (BokehJS)"
        BOKEHJS["@bokeh/lib<br/>Core implementation"]
        VIEWS["Model Views<br/>PlotView, GlyphRendererView"]
        CANVAS["Canvas Rendering<br/>Canvas2D/SVG/WebGL"]
    end
    
    subgraph "Browser"
        HTML["HTML + JavaScript"]
        DISPLAY["Rendered Output"]
    end
    
    PY_CODE --> MODELS
    MODELS --> DOCUMENT
    DOCUMENT -->|JSON serialization| EMBED
    EMBED --> HTML
    
    SETUP -.->|triggers at build time| NODE_BUILD
    NODE_BUILD -.->|produces| BOKEHJS
    
    HTML -->|loads| BOKEHJS
    BOKEHJS --> VIEWS
    VIEWS --> CANVAS
    CANVAS --> DISPLAY
```

**Communication Flow**: Python models serialize to JSON, which is embedded in HTML templates. BokehJS deserializes the JSON in the browser and creates corresponding view objects that render to canvas.

**Sources**: High-level diagrams, [setup.py:1-178](), [bokehjs/package.json:1-65]()

## Python Backend Components

The Python backend consists of three primary systems:

### Model System

Defines visualization components using a property-based system. The `Model` class and `HasProps` base provide type-safe properties that automatically serialize to JSON.

```mermaid
graph LR
    HASPROPS["HasProps<br/>Base class"]
    MODEL["Model<br/>Serializable base"]
    PROPERTIES["Property System<br/>Int, String, Instance, List"]
    PLOT["Plot"]
    GLYPH["GlyphRenderer"]
    WIDGET["Widget"]
    
    HASPROPS --> MODEL
    MODEL --> PROPERTIES
    MODEL --> PLOT
    MODEL --> GLYPH
    MODEL --> WIDGET
```

Key property types include primitives (`Int`, `Float`, `String`), containers (`List`, `Dict`), and references (`Instance`). See [Model and Property System](#3.1) for details.

### Document System

Manages the lifecycle of models and coordinates state changes. `Document` serves as the container for all models in a visualization and tracks references between them.

Key components:
- `Document`: Root container managing model lifecycle
- `DocumentCallbackManager`: Handles event callbacks
- `DocumentModelManager`: Tracks model references and dependencies

See [Document System](#3.2) for implementation details.

### HTML Generation

Converts Python models into browser-ready HTML. The `file_html` function renders Jinja templates that include serialized JSON and BokehJS loading code.

Template locations: [src/bokeh/core/_templates/]()

See [HTML and Template Generation](#3.5) for the embedding workflow.

**Sources**: [setup.py:1-178](), High-level diagrams

## TypeScript Frontend (BokehJS)

BokehJS is organized as an npm monorepo with five internal packages:

```mermaid
graph TB
    ROOT["bokehjs/package.json<br/>Root workspace"]
    
    subgraph "Internal Packages"
        MAKE["@bokeh/make<br/>Build system tools"]
        COMPILER["@bokeh/compiler<br/>Extension compiler"]
        LIB["@bokeh/lib<br/>Core implementation"]
        SERVER["@bokeh/server<br/>Server components"]
        TEST["@bokeh/test<br/>Testing framework"]
    end
    
    subgraph "Core Systems in @bokeh/lib"
        MODELS_JS["Model implementations"]
        VIEWS_JS["View rendering layer"]
        CANVAS_JS["Canvas/SVG/WebGL backends"]
        EVENTS_JS["UIEventBus"]
        LAYOUT_JS["Layout system"]
    end
    
    ROOT --> MAKE
    ROOT --> COMPILER
    ROOT --> LIB
    ROOT --> SERVER
    ROOT --> TEST
    
    LIB --> MODELS_JS
    LIB --> VIEWS_JS
    LIB --> CANVAS_JS
    LIB --> EVENTS_JS
    LIB --> LAYOUT_JS
```

### Package Workspaces

The monorepo defines workspaces in [bokehjs/package.json:28-34]():

- `./make` - Build system ([bokehjs/make/package.json:1-33]())
- `./src/compiler` - Extension compiler ([bokehjs/src/compiler/package.json:1-28]())
- `./src/lib` - Core library ([bokehjs/src/lib/package.json:1-12]())
- `./src/server` - Server integration ([bokehjs/src/server/package.json:1-22]())
- `./test` - Test infrastructure ([bokehjs/test/package.json:1-40]())

### Core Capabilities

The `@bokeh/lib` package provides:

- **Model Views**: TypeScript counterparts to Python models that render to DOM/canvas
- **Canvas Backends**: Three rendering options:
  - Canvas 2D API (default)
  - `SVGRenderingContext2D` for vector output ([bokehjs/src/lib/core/util/svg.ts:335-1827]())
  - WebGL via regl for hardware acceleration
- **Event System**: `UIEventBus` routes user interactions to tools and callbacks
- **Layout Engine**: Computes sizes and positions for responsive layouts

See [Rendering Pipeline](#2.2) and [Event and Interaction System](#2.3) for details.

**Sources**: [bokehjs/package.json:1-65](), [bokehjs/make/package.json:1-33](), [bokehjs/src/compiler/package.json:1-28](), [bokehjs/src/lib/package.json:1-12](), [bokehjs/src/server/package.json:1-22](), [bokehjs/test/package.json:1-40](), [bokehjs/src/lib/core/util/svg.ts:335-434]()

## Build System Integration

The build system coordinates Python package building with BokehJS compilation using custom setuptools commands:

```mermaid
graph TB
    USER["pip install -e ."]
    
    subgraph "setup.py Custom Commands"
        BUILD["Build<br/>setup.py:159-163"]
        EDITABLE["EditableWheel<br/>setup.py:165-169"]
        SDIST["Sdist<br/>setup.py:171-175"]
    end
    
    ORCHESTRATE["build_or_install_bokehjs()<br/>setup.py:109-122"]
    
    subgraph "BokehJS Build"
        BUILD_JS["build_js()<br/>setup.py:48-78<br/>node make build"]
        INSTALL_JS["install_js()<br/>setup.py:80-107<br/>Copy artifacts"]
    end
    
    subgraph "Paths"
        BUILD_JS_DIR["bokehjs/build/js/<br/>setup.py:39"]
        PKG_JS_DIR["src/bokeh/server/static/js/<br/>setup.py:42"]
    end
    
    USER --> BUILD
    USER --> EDITABLE
    USER --> SDIST
    
    BUILD --> ORCHESTRATE
    EDITABLE --> ORCHESTRATE
    SDIST --> ORCHESTRATE
    
    ORCHESTRATE -->|if needed| BUILD_JS
    BUILD_JS --> INSTALL_JS
    
    BUILD_JS -.->|produces| BUILD_JS_DIR
    INSTALL_JS -.->|copies to| PKG_JS_DIR
```

### Build Process

The `build_or_install_bokehjs` function [setup.py:109-122]() determines whether to:

1. **Build** (default): Execute `node make build` in `bokehjs/` directory [setup.py:52]()
2. **Install**: Copy pre-built artifacts from `bokehjs/build/`
3. **Skip**: Use artifacts already packaged in `bokeh.server.static`

The choice is controlled by the `BOKEHJS_ACTION` environment variable [setup.py:110]() and whether the code is running from a packaged distribution [setup.py:46]().

### Artifact Generation

BokehJS compilation produces multiple distribution bundles:

| File | Purpose |
|------|---------|
| `bokeh-*.min.js` | Core library (minified) |
| `bokeh-api-*.min.js` | Python-like plotting API |
| `bokeh-gl-*.min.js` | WebGL rendering backend |
| `bokeh-tables-*.min.js` | DataTable widget |
| `bokeh-widgets-*.min.js` | Interactive widgets |
| `bokeh-mathjax-*.min.js` | LaTeX math rendering |

Files are generated in [bokehjs/build/js/]() [setup.py:39]() and copied to [src/bokeh/server/static/js/]() [setup.py:42]().

### Distribution Files

The manifest [MANIFEST.in:1-30]() specifies which files are included in the Python package:

- JavaScript bundles [MANIFEST.in:17-18]()
- TypeScript definitions [MANIFEST.in:28-29]()
- Extension compiler [MANIFEST.in:25]()
- SRI hashes for CDN integrity [MANIFEST.in:9]()

**Sources**: [setup.py:1-178](), [MANIFEST.in:1-30](), [bokehjs/package.json:36-38]()

## Data Flow Pipeline

The complete pipeline from Python code to browser rendering:

```mermaid
sequenceDiagram
    participant USER as Python Code
    participant MODEL as Model System
    participant DOC as Document
    participant EMBED as embed.file_html
    participant BUILD as Build System
    participant BROWSER as Browser
    participant BOKEHJS as BokehJS
    
    Note over BUILD: Build time (once)
    BUILD->>BUILD: node make build
    BUILD->>BUILD: Copy to<br/>src/bokeh/server/static/
    
    Note over USER,EMBED: Runtime (each use)
    USER->>MODEL: Create Plot, Glyphs
    MODEL->>DOC: Add to Document
    DOC->>DOC: Validate models
    DOC->>EMBED: Serialize to JSON
    EMBED->>EMBED: Render Jinja template
    EMBED->>BROWSER: Output HTML + JSON
    
    Note over BROWSER,BOKEHJS: Browser runtime
    BROWSER->>BOKEHJS: Load BokehJS bundle
    BOKEHJS->>BOKEHJS: Parse JSON models
    BOKEHJS->>BOKEHJS: Create Views
    BOKEHJS->>BROWSER: Render to Canvas
```

### Serialization Format

Models serialize to JSON with this structure:

```javascript
{
  "type": "Plot",
  "id": "1001",
  "attributes": {
    "width": 600,
    "height": 400,
    "renderers": [{"id": "1002"}],
    // ... other properties
  }
}
```

References between models use ID strings that BokehJS resolves during deserialization.

### Template Rendering

The `file_html` function uses Jinja templates from [src/bokeh/core/_templates/]() to generate output. Templates include:

- `autoload_nb_js.js.jinja`: Notebook integration [tests/unit/bokeh/core/test_templates.py:73]()
- Main plot template (referenced in [tests/unit/bokeh/core/test_templates.py:62]())

A pinned SHA256 hash ensures notebook template stability [tests/unit/bokeh/core/test_templates.py:65]().

**Sources**: High-level diagrams, [setup.py:48-122](), [tests/unit/bokeh/core/test_templates.py:54-96]()

## Distribution and Resources

### Resource Modes

Bokeh supports multiple strategies for loading BokehJS:

| Mode | Description | Use Case |
|------|-------------|----------|
| `inline` | Embed full JS in HTML | Standalone files |
| `cdn` | Load from CDN with SRI | Public hosting |
| `server` | Load from Bokeh server | Server applications |
| `absolute` | Absolute file paths | Local file systems |
| `relative` | Relative file paths | Local file systems |

Tested in [tests/unit/bokeh/core/test_templates.py:86-95]().

### SRI Hashes

Subresource Integrity (SRI) hashes ensure CDN-loaded files haven't been tampered with. Hashes are stored per version:

- [src/bokeh/_sri/3.8.0.json:1-14]() for version 3.8.0
- [src/bokeh/_sri/3.6.0.json:1-14]() for version 3.6.0

Each bundle has a SHA-384 hash [src/bokeh/_sri/3.8.0.json:2-3]() used in HTML `integrity` attributes.

### Version Management

Version information is maintained in multiple locations:

- Python: `bokeh.__version__` [tests/unit/bokeh/util/test_version.py:30]()
- JavaScript: Package versions [bokehjs/package.json:3]()
- Build coordination ensures version synchronization

The version check system uses regex patterns to identify release vs. development versions [tests/unit/bokeh/util/test_version.py:45-54]().

**Sources**: [tests/unit/bokeh/core/test_templates.py:59-96](), [src/bokeh/_sri/3.8.0.json:1-14](), [src/bokeh/_sri/3.6.0.json:1-14](), [tests/unit/bokeh/util/test_version.py:30-77]()

## Canvas Rendering Abstraction

BokehJS provides `SVGRenderingContext2D` [bokehjs/src/lib/core/util/svg.ts:335-1827]() as a Canvas2D-compatible API that outputs SVG instead of raster graphics:

```mermaid
graph LR
    PLOT["PlotView"]
    GLYPH["GlyphRenderer"]
    
    subgraph "Rendering Context API"
        CTX["Context Interface<br/>beginPath, lineTo, fill, stroke"]
    end
    
    subgraph "Backend Implementations"
        CANVAS2D["Canvas2D<br/>browser default"]
        SVG["SVGRenderingContext2D<br/>bokehjs/src/lib/core/util/svg.ts"]
        WEBGL["WebGL via regl"]
    end
    
    PLOT --> GLYPH
    GLYPH --> CTX
    CTX --> CANVAS2D
    CTX --> SVG
    CTX --> WEBGL
```

### SVGRenderingContext2D Implementation

Key features of the SVG rendering context:

- **Canvas2D API compatibility**: Implements standard methods like `beginPath`, `moveTo`, `lineTo`, `arc`, `bezierCurveTo` [bokehjs/src/lib/core/util/svg.ts:673-778]()
- **Transform stack**: Manages `save`/`restore` state [bokehjs/src/lib/core/util/svg.ts:578-601]()
- **Style mapping**: Converts canvas styles to SVG attributes [bokehjs/src/lib/core/util/svg.ts:117-215]()
- **Gradient support**: `CanvasGradient` class for linear/radial gradients [bokehjs/src/lib/core/util/svg.ts:233-277]()
- **Pattern support**: `CanvasPattern` class for repeated images [bokehjs/src/lib/core/util/svg.ts:279-291]()

The implementation allows glyphs to render identically whether targeting Canvas2D, SVG, or WebGL backends by using the same drawing commands.

**Sources**: [bokehjs/src/lib/core/util/svg.ts:1-1827]()

## Key Directories and Files

### Python Backend

| Path | Purpose |
|------|---------|
| `src/bokeh/models/` | Model class definitions |
| `src/bokeh/plotting/` | High-level plotting API |
| `src/bokeh/embed.py` | HTML generation functions |
| `src/bokeh/core/_templates/` | Jinja templates |
| `src/bokeh/server/static/` | Installed BokehJS artifacts |

### TypeScript Frontend

| Path | Purpose |
|------|---------|
| `bokehjs/src/lib/` | Core BokehJS implementation |
| `bokehjs/src/compiler/` | Extension compiler |
| `bokehjs/make/` | Build system utilities |
| `bokehjs/build/js/` | Compiled output bundles |
| `bokehjs/test/` | Test infrastructure |

### Build System

| Path | Purpose |
|------|---------|
| `setup.py` | Python package build coordination |
| `bokehjs/package.json` | npm workspace configuration |
| `MANIFEST.in` | Python package file inclusion rules |

**Sources**: [setup.py:37-43](), [bokehjs/package.json:28-34](), [MANIFEST.in:1-30](), [.gitignore:1-74]()

---

# Page: Setup and Development

# Setup and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [conda/environment-release-build.yml](conda/environment-release-build.yml)
- [conda/environment-test-3.10.yml](conda/environment-test-3.10.yml)
- [conda/environment-test-3.11.yml](conda/environment-test-3.11.yml)
- [conda/environment-test-3.12.yml](conda/environment-test-3.12.yml)
- [conda/environment-test-3.13.yml](conda/environment-test-3.13.yml)
- [conda/environment-test-3.14.yml](conda/environment-test-3.14.yml)
- [conda/environment-test-core.yml](conda/environment-test-core.yml)
- [conda/environment-test-downstream.yml](conda/environment-test-downstream.yml)
- [conda/environment-test-minimal-deps.yml](conda/environment-test-minimal-deps.yml)
- [docs/bokeh/source/_images/examples/server/app/population.png](docs/bokeh/source/_images/examples/server/app/population.png)
- [docs/bokeh/source/_images/examples/server/app/population@2x.png](docs/bokeh/source/_images/examples/server/app/population@2x.png)
- [docs/bokeh/source/_templates/sections/footer.html](docs/bokeh/source/_templates/sections/footer.html)
- [docs/bokeh/source/docs/dev_guide/bokehjs.rst](docs/bokeh/source/docs/dev_guide/bokehjs.rst)
- [docs/bokeh/source/docs/dev_guide/documentation.rst](docs/bokeh/source/docs/dev_guide/documentation.rst)
- [docs/bokeh/source/docs/dev_guide/python.rst](docs/bokeh/source/docs/dev_guide/python.rst)
- [docs/bokeh/source/docs/dev_guide/setup.rst](docs/bokeh/source/docs/dev_guide/setup.rst)
- [docs/bokeh/source/docs/dev_guide/testing.rst](docs/bokeh/source/docs/dev_guide/testing.rst)
- [docs/bokeh/source/docs/dev_guide/writing_tests.rst](docs/bokeh/source/docs/dev_guide/writing_tests.rst)
- [docs/bokeh/source/docs/first_steps/first_steps_7.rst](docs/bokeh/source/docs/first_steps/first_steps_7.rst)
- [docs/bokeh/source/docs/gallery.json](docs/bokeh/source/docs/gallery.json)
- [docs/bokeh/source/docs/gallery.rst](docs/bokeh/source/docs/gallery.rst)
- [docs/bokeh/source/docs/user_guide/advanced/compat.rst](docs/bokeh/source/docs/user_guide/advanced/compat.rst)
- [docs/bokeh/source/docs/user_guide/output/export.rst](docs/bokeh/source/docs/user_guide/output/export.rst)
- [docs/bokeh/source/docs/user_guide/output/jupyter.rst](docs/bokeh/source/docs/user_guide/output/jupyter.rst)
- [examples/output/jupyter/ipywidgets/README.md](examples/output/jupyter/ipywidgets/README.md)
- [examples/plotting/customjs_expr.py](examples/plotting/customjs_expr.py)
- [examples/plotting/filtering.py](examples/plotting/filtering.py)
- [examples/server/app/README.md](examples/server/app/README.md)
- [pyproject.toml](pyproject.toml)
- [src/bokeh/document/__init__.py](src/bokeh/document/__init__.py)
- [src/bokeh/plotting/__init__.py](src/bokeh/plotting/__init__.py)
- [src/bokeh/sampledata/__init__.py](src/bokeh/sampledata/__init__.py)
- [src/bokeh/server/util.py](src/bokeh/server/util.py)
- [src/bokeh/server/views/app_index.html](src/bokeh/server/views/app_index.html)
- [src/bokeh/server/views/ws.py](src/bokeh/server/views/ws.py)
- [tests/codebase/test_code_quality.py](tests/codebase/test_code_quality.py)
- [tests/codebase/test_no_request_host.py](tests/codebase/test_no_request_host.py)
- [tests/unit/bokeh/server/test_util.py](tests/unit/bokeh/server/test_util.py)
- [tests/unit/bokeh/server/views/test_ws.py](tests/unit/bokeh/server/views/test_ws.py)

</details>



This page provides a comprehensive guide on setting up a development environment for Bokeh and the workflows for contributing to the project. For information about the high-level architecture of Bokeh, see [Architecture](#1.1).

## Overview

Bokeh consists of two main components:
1. **Python library** (Bokeh): Located in [src/bokeh/](), provides the Python API for creating visualizations
2. **JavaScript library** (BokehJS): Located in [bokehjs/src/lib/](), provides the client-side rendering engine

Development requires configuring both Python and JavaScript toolchains. The Python side uses `conda` for dependency management, while the JavaScript side uses `npm`. The build process connects these components through a custom TypeScript compilation pipeline defined in [bokehjs/src/compiler/]().

Development Environment Setup Flow

```mermaid
flowchart TD
    Git["git (version control)"]
    
    Git --> Clone["git clone bokeh/bokeh"]
    Clone --> AddUpstream["git remote add upstream"]
    
    Clone --> CondaEnv["conda env create -n bkdev"]
    CondaEnv --> CondaFiles["conda/environment-test-3.X.yml"]
    
    CondaFiles --> PythonDeps["Python packages:<br/>pytest, mypy, ruff, selenium"]
    CondaFiles --> NodeInstall["nodejs 24.*, npm"]
    
    NodeInstall --> NpmCi["npm ci (in bokehjs/)"]
    NpmCi --> JSPackages["node_modules/<br/>typescript, eslint, terser"]
    
    Clone --> PreCommit["python scripts/hooks/install.py"]
    PreCommit --> GitHooks[".git/hooks/pre-push"]
    
    PythonDeps --> PipInstall["pip install -e ."]
    JSPackages --> PipInstall
    
    PipInstall --> BuildBokehJS["node make build"]
    BuildBokehJS --> Artifacts["bokeh/server/static/<br/>bokeh-*.min.js"]
    
    PipInstall --> DevReady["Development Environment Ready"]
    Artifacts --> DevReady
```

Sources: [README.md:139-156](), [docs/bokeh/source/docs/dev_guide/setup.rst:1-12](), [conda/environment-test-3.10.yml:1-90](), [bokehjs/package.json:1-60]()

## 1. Basic Requirements

Before setting up the Bokeh development environment, ensure you have the following prerequisites installed:

### Git

Git is required for cloning the Bokeh repository and managing source code. If you don't have Git installed, follow the instructions in the [Pro Git Book](https://git-scm.com/book/en/v2/Getting-Started-Installing-Git).

### Conda Package Manager

Bokeh uses the conda package manager to manage both Python and non-Python dependencies in one place. Install [Anaconda](https://www.anaconda.com/) or [Miniconda](https://docs.conda.org/en/latest/miniconda.html) to get started.

If conda is already installed, ensure it's up to date:

```bash
conda update -n base -c defaults conda
```

Sources: [docs/bokeh/source/docs/dev_guide/setup.rst:16-57]()

## 2. Forking and Cloning the Repository

### Fork the Repository

Unless you're a member of the Bokeh development team, you'll need to create a fork of the Bokeh repository:

1. Go to https://github.com/bokeh/bokeh
2. Click on the "Fork" button
3. When forking, make sure to uncheck the checkbox that limits copying to a specific branch

### Clone the Repository

After forking, clone your fork to your local machine:

```bash
# Using SSH
git clone git@github.com:YOUR-USERNAME/bokeh.git

# Using HTTPS
git clone https://github.com/YOUR-USERNAME/bokeh.git
```

### Add Upstream Remote

Add the main Bokeh repository as an upstream remote:

```bash
# Using SSH
git remote add upstream git@github.com:bokeh/bokeh.git
git fetch upstream

# Using HTTPS
git remote add upstream https://github.com/bokeh/bokeh.git
git fetch upstream
```

Sources: [docs/bokeh/source/docs/dev_guide/setup.rst:59-98]()

## 3. Creating a Conda Environment

The Bokeh repository contains test environment files in the [conda/]() directory that can be used to automatically create a development environment. Bokeh supports Python 3.10, 3.11, 3.12, and 3.13.

### Available Environment Files

| Environment File | Python Version | Special Features |
|-----------------|----------------|------------------|
| `conda/environment-test-3.10.yml` | 3.10 | pandas 2.x |
| `conda/environment-test-3.11.yml` | 3.11 | pandas 3.x |
| `conda/environment-test-3.12.yml` | 3.12 | pandas 3.x |
| `conda/environment-test-3.13.yml` | 3.13 | Latest Python |
| `conda/environment-test-3.14.yml` | 3.14 | Experimental |
| `conda/environment-test-minimal-deps.yml` | 3.10 | Minimal dependencies |
| `conda/environment-release-build.yml` | 3.10 | Release building |
| `conda/environment-test-downstream.yml` | 3.10 | Downstream testing |
| `conda/environment-test-core.yml` | 3.13 | Core dependencies only |

Navigate to the root of your cloned repository and run:

```bash
# For Python 3.10 (recommended for most development)
conda env create -n bkdev -f conda/environment-test-3.10.yml
```

This creates a conda environment named `bkdev` with all necessary dependencies.

### Key Dependencies by Category

**Required Runtime Dependencies** (defined in [pyproject.toml:11-21]()):
```
Jinja2 >=2.9
contourpy >=1.2
narwhals >=1.13
numpy >=1.16
packaging >=16.8
pillow >=7.1.0
PyYAML >=3.10
tornado >=6.2
xyzservices >=2021.09.1
```

**Testing and Development Tools** (from [conda/environment-test-3.10.yml:23-54]()):
- **Test runners**: `pytest >=7.0`, `pytest-asyncio`, `pytest-cov`, `pytest-xdist`, `pytest-timeout`
- **Browser testing**: `selenium 4.2`, `firefox >=96`, `geckodriver`
- **Code quality**: `ruff ==0.14.0`, `mypy >=1.17`, `isort 5.8`, `pre-commit`
- **JavaScript tooling**: `nodejs 24.*`

**Documentation Tools** (from [conda/environment-test-3.10.yml:71-79]()):
- `sphinx >=7.1.0`, `sphinx-copybutton`, `sphinx-design`, `bokeh_sampledata`

**Example Dependencies** (from [conda/environment-test-3.10.yml:57-65]()):
- `cartopy`, `flask`, `networkx`, `scikit-learn`, `scipy`

Once created, activate the environment:

```bash
conda activate bkdev
```

To update your environment when dependencies change:

```bash
conda env update --name bkdev -f conda/environment-test-3.10.yml
```

Sources: [conda/environment-test-3.10.yml:1-90](), [conda/environment-test-3.11.yml:1-90](), [conda/environment-test-3.12.yml:1-92](), [conda/environment-test-3.13.yml:1-93](), [conda/environment-test-minimal-deps.yml:1-75](), [docs/bokeh/source/docs/dev_guide/setup.rst:100-140]()

## 4. Installing Node.js Packages

Building BokehJS requires installing JavaScript dependencies using npm (Node Package Manager). Conda should have already installed the necessary `npm` and `node.js` packages in your environment.

### Update npm

To ensure you have the latest version of npm:

```bash
cd bokehjs
npm install --location=global npm
```

### Install JavaScript Dependencies

Install all JavaScript dependencies for BokehJS:

```bash
cd bokehjs
npm ci
```

The `npm ci` command (clean install) reads [bokehjs/package-lock.json]() and installs exact versions into `bokehjs/node_modules/`. This ensures reproducible builds across all development environments.

**Note**: Whenever [bokehjs/package.json:42-60]() is updated (adding/removing dependencies), you must run `npm ci` again before rebuilding BokehJS.

BokehJS Package Structure

```mermaid
flowchart TD
    subgraph "bokehjs/ (root)"
        PackageJSON["package.json<br/>Main workspace config"]
        NodeModules["node_modules/<br/>Installed packages"]
    end
    
    subgraph "Runtime Dependencies (package.json:42-60)"
        Numbro["@bokeh/numbro<br/>Number formatting"]
        SlickGrid["@bokeh/slickgrid<br/>DataTable widget"]
        Flatpickr["flatpickr<br/>DatePicker widget"]
        MathJax["mathjax-full<br/>LaTeX rendering"]
        NoUISlider["nouislider<br/>Slider widget"]
        Proj4["proj4<br/>Coordinate projections"]
        Regl["regl<br/>WebGL rendering"]
    end
    
    subgraph "bokehjs/make/ (build tools)"
        MakePackageJSON["make/package.json<br/>Build dependencies"]
        MakeTasks["make/tasks/<br/>scripts.ts, test.ts"]
    end
    
    subgraph "Build Tool Dependencies (make/package.json:14-31)"
        TypeScript["typescript@5.9.2<br/>TS compiler"]
        ESLint["@eslint/js@9.18.0<br/>Linting"]
        TSNode["ts-node<br/>TS execution"]
        Terser["terser<br/>Minification"]
        Less["less<br/>CSS preprocessing"]
        Esbuild["esbuild<br/>Fast bundling"]
    end
    
    PackageJSON --> NodeModules
    MakePackageJSON --> NodeModules
    
    NodeModules --> Numbro
    NodeModules --> SlickGrid
    NodeModules --> Flatpickr
    NodeModules --> MathJax
    NodeModules --> NoUISlider
    NodeModules --> Proj4
    NodeModules --> Regl
    
    NodeModules --> TypeScript
    NodeModules --> ESLint
    NodeModules --> TSNode
    NodeModules --> Terser
    NodeModules --> Less
    NodeModules --> Esbuild
    
    TypeScript --> MakeTasks
    ESLint --> MakeTasks
    Terser --> MakeTasks
```

Sources: [bokehjs/package.json:1-60](), [bokehjs/make/package.json:1-31](), [docs/bokeh/source/docs/dev_guide/setup.rst:141-179]()

## 5. Setting Up Pre-commit

Bokeh uses pre-commit to help prevent common mistakes in your commits. The configuration is defined in [.pre-commit-config.yaml:1-90]().

Set up pre-commit locally by running:

```bash
python scripts/hooks/install.py
```

This configures pre-commit hooks that run on `pre-push` (by default) to execute the following checks:

### Pre-commit Hook Checks

The pre-commit configuration in [.pre-commit-config.yaml:1-90]() defines hooks that run automatically when you push to GitHub. These hooks help maintain code quality and prevent common mistakes.

**Fast Validation Checks** (run on `pre-commit` stage):
- `ruff` - Python linter (from [.pre-commit-config.yaml:11-15]())
- `validate-pyproject` - validates [pyproject.toml]() structure
- `check-yaml`, `check-json` - validates config files

**Codebase Quality Tests** (run on `pre-push` stage, from [.pre-commit-config.yaml:29-78]()):
```yaml
run-code-quality:    pytest tests/codebase/test_code_quality.py
run-eslint:          pytest tests/codebase/test_eslint.py  
run-isort:           pytest tests/codebase/test_isort.py
run-mypy:            pytest tests/codebase/test_mypy.py
run-ruff:            pytest tests/codebase/test_ruff.py
run-vermin:          pytest tests/codebase/test_python_version.py
validate-license:    pytest tests/codebase/test_licenses.py
check-exclusions:    pytest tests/codebase/test_package_exclusions.py
```

These tests verify:
- Files end with single newline (from [tests/codebase/test_code_quality.py:36-48]())
- No trailing whitespace ([tests/codebase/test_code_quality.py:60]())
- No tabs in leading whitespace ([tests/codebase/test_code_quality.py:61]())
- Lines don't exceed 160 characters ([tests/codebase/test_code_quality.py:58]())
- Python imports are sorted correctly (`isort`)
- Type hints are valid (`mypy`)
- Code style follows rules (`ruff`, `eslint`)

**Branch Protection** (from [.pre-commit-config.yaml:85-89]()):
- `protect-branches` - prevents accidental pushes to protected branches `main` and `branch-x.y`

To uninstall the Git hooks:

```bash
python scripts/hooks/uninstall.py
```

Sources: [.pre-commit-config.yaml:1-90](), [docs/bokeh/source/docs/dev_guide/setup.rst:180-220]()

## 6. Building and Installing Locally

After installing all required dependencies, you can build and install Bokeh and BokehJS using pip. Make sure you've activated the `bkdev` environment before continuing.

### Build System Overview

The build process is defined in [pyproject.toml:1-280]() and uses:
- **Build backend**: `setuptools.build_meta` (from [pyproject.toml:3]())
- **Build requirements**: `setuptools>=77`, `setuptools-git-versioning`, `colorama` (from [pyproject.toml:2]())
- **Python requirement**: `>=3.10` (from [pyproject.toml:10]())

### Installation Methods

#### Development Mode (Recommended)

```bash
pip install -e .
```

With this method, Bokeh refers to your local source directory at [src/bokeh/](). Any changes to Python source code are immediately available without reinstallation.

#### Regular Install

```bash
pip install .
```

Bokeh is installed in your local Python `site-packages` directory. Changes to Python source require reinstallation.

### BokehJS Build Control

Both installation methods build and install BokehJS. To skip building BokehJS and use an existing local version:

```bash
BOKEHJS_ACTION="install" pip install -e .
```

**Important**: Rebuild BokehJS whenever:
- You modify TypeScript/JavaScript code in [bokehjs/src/]()
- You pull updated code from GitHub that includes BokehJS changes
- JavaScript dependencies in [bokehjs/package.json:42-60]() change

Simply re-run `pip install -e .` to rebuild and reinstall BokehJS.

### What Gets Built

The build process transforms TypeScript source into production-ready JavaScript bundles through several stages:

1. **TypeScript Compilation** (using `typescript@5.9.2`):
   - Compiles [bokehjs/src/lib/**/*.ts]() → JavaScript with type checking
   - Applies AST transforms in [bokehjs/src/compiler/transforms.ts]()

2. **Module Linking** (in [bokehjs/src/compiler/linker.ts:58-247]()):
   - Resolves module dependencies across multiple bases
   - Rewrites module IDs for bundling
   - Detects circular dependencies

3. **Asset Processing**:
   - Compiles LESS stylesheets: [bokehjs/src/less/**/*.less]() → CSS
   - Wraps GLSL shaders for WebGL
   - Compiles Nearley grammars

4. **Bundling and Minification** (using `terser`):
   - Creates multiple bundle variants with entry points
   - Generates source maps for debugging
   - Produces both minified and development versions

5. **Output Artifacts** (written to `src/bokeh/server/static/js/`):

| Bundle | Entry Point | Purpose |
|--------|-------------|---------|
| `bokeh-{version}.js` | [bokehjs/src/lib/index.ts]() | Core library |
| `bokeh-api-{version}.js` | [bokehjs/src/lib/api/index.ts]() | JavaScript API |
| `bokeh-gl-{version}.js` | [bokehjs/src/lib/models/glyphs/webgl/index.ts]() | WebGL rendering |
| `bokeh-widgets-{version}.js` | [bokehjs/src/lib/models/widgets/index.ts]() | Widget models |
| `bokeh-tables-{version}.js` | [bokehjs/src/lib/models/widgets/tables/index.ts]() | DataTable widget |
| `bokeh-mathjax-{version}.js` | [bokehjs/src/lib/models/text/mathjax/index.ts]() | LaTeX support |

Each bundle has both `.js` and `.min.js` variants, plus corresponding `.json` source maps.

Bokeh Build Pipeline

```mermaid
flowchart TD
    PipInstall["pip install -e ."]
    
    PipInstall --> PyBuild["setuptools build"]
    PipInstall --> JSBuild["BOKEHJS_ACTION env check"]
    
    PyBuild --> CreateSymlink["Create src/bokeh symlink<br/>to site-packages"]
    
    JSBuild --> |"if build or install"| NodeMake["subprocess: node make build"]
    
    NodeMake --> ScriptsTask["make/tasks/scripts.ts:<br/>compile() task"]
    
    ScriptsTask --> TSC["compiler/compiler.ts:<br/>TSC.compile()"]
    ScriptsTask --> Styles["compiler/styles.ts:<br/>compile_styles()"]
    
    TSC --> Transforms["compiler/transforms.ts:<br/>insert_class_name()<br/>relativize_modules()<br/>rename_exports()"]
    
    Transforms --> Linker["compiler/linker.ts:<br/>link() function"]
    
    Linker --> ResolveModules["resolve_modules()<br/>Dependency graph"]
    Linker --> RewriteDeps["rewrite_deps()<br/>Module ID rewriting"]
    
    ResolveModules --> Assemble["assemble()<br/>Bundle construction"]
    RewriteDeps --> Assemble
    
    Assemble --> Minify["Terser.minify()<br/>Code compression"]
    
    Minify --> OutputBundles["bokeh/server/static/js/<br/>bokeh-*.min.js<br/>bokeh-*.js<br/>bokeh-*.json (source maps)"]
    
    Styles --> OutputCSS["bokeh/server/static/css/<br/>bokeh.css<br/>bokeh-*.css"]
    
    OutputBundles --> Complete["Build Complete"]
    OutputCSS --> Complete
    CreateSymlink --> Complete
```

Sources: [pyproject.toml:1-10](), [bokehjs/make/tasks/scripts.ts:1-169](), [bokehjs/src/compiler/compiler.ts:1-100](), [bokehjs/src/compiler/linker.ts:1-500](), [bokehjs/src/compiler/transforms.ts:1-200](), [docs/bokeh/source/docs/dev_guide/setup.rst:221-260]()

## 7. Setting Environment Variables

Bokeh uses environment variables to control how the library operates. The most important ones for development are:

### BOKEH_RESOURCES

This variable controls which version of BokehJS to use. By default, Bokeh downloads JavaScript code from a CDN. When developing, you'll want to use your local version:

#### Option 1: Use `absolute-dev`

```bash
# Linux/macOS
export BOKEH_RESOURCES=absolute-dev

# Windows (PowerShell)
$Env:BOKEH_RESOURCES = "absolute-dev"

# Windows (CMD)
set BOKEH_RESOURCES=absolute-dev
```

This loads JavaScript from the static directory of your locally installed Bokeh and uses unminified resources for better readability.

#### Option 2: Use `inline`

```bash
# Linux/macOS
export BOKEH_RESOURCES=inline

# Windows (PowerShell)
$Env:BOKEH_RESOURCES = "inline"

# Windows (CMD)
set BOKEH_RESOURCES=inline
```

This includes all local JavaScript resources directly inside the generated HTML.

#### Option 3: Use `server-dev`

Start a local server:

```bash
# Linux/macOS
BOKEH_DEV=true bokeh static

# Windows (PowerShell)
$Env:BOKEH_DEV = "true"
bokeh.exe static

# Windows (CMD)
set BOKEH_DEV=true
bokeh static
```

Then in a new terminal:

```bash
# Linux/macOS
export BOKEH_RESOURCES=server-dev

# Windows (PowerShell)
$Env:BOKEH_RESOURCES = "server-dev"

# Windows (CMD)
set BOKEH_RESOURCES=server-dev
```

This provides access to development functions like source maps for debugging.

### BOKEH_DEV

For local development, set `BOKEH_DEV` to `true` to enable developer-friendly defaults:

```bash
# Linux/macOS
export BOKEH_DEV=true

# Windows (PowerShell)
$Env:BOKEH_DEV = "true"

# Windows (CMD)
set BOKEH_DEV=true
```

This environment variable (checked in [src/bokeh/settings.py]()) activates the following settings:
- `BOKEH_BROWSER=none` - Suppresses automatic browser opening when calling `show()`
- `BOKEH_LOG_LEVEL=debug` - Increases JavaScript console logging
- `BOKEH_MINIFIED=false` - Uses unminified JavaScript for easier debugging
- `BOKEH_PRETTY=true` - Pretty-prints HTML and JSON output
- `BOKEH_PY_LOG_LEVEL=debug` - Increases Python logging verbosity
- `BOKEH_RESOURCES=server` - Expects BokehJS to be served from local server

**Note**: When using `BOKEH_DEV=true`, you must run a resource server in a separate terminal:

```bash
BOKEH_DEV=true bokeh static
```

This starts a static file server (from [src/bokeh/command/subcommands/static.py]()) on `http://localhost:5006/static/` that serves the BokehJS files from your local build.

**Alternative**: For simpler setups without a resource server, use `BOKEH_RESOURCES=absolute-dev` or `inline` instead.

Sources: [docs/bokeh/source/docs/dev_guide/setup.rst:261-467]()

## 8. Testing Your Setup

After completing all the steps above, verify your setup:

### Test Bokeh Core

Run the following command to test your Bokeh installation:

```bash
python -m bokeh info
```

You should see output similar to:

```
Python version        :  3.12.3 | packaged by conda-forge | (main, Apr 15 2024, 18:38:13) [GCC 12.3.0]
IPython version       :  8.19.0
Tornado version       :  6.3.3
NumPy version         :  2.0.0
Bokeh version         :  3.5.1
BokehJS static path   :  /opt/anaconda/envs/test/lib/python3.12/site-packages/bokeh/server/static
node.js version       :  v20.12.2
npm version           :  10.8.2
```

### Run Examples

Test with a standalone example:

```bash
# Linux/macOS
BOKEH_RESOURCES=inline python examples/basic/data/transform_markers.py

# Windows (PowerShell)
$Env:BOKEH_RESOURCES = "inline"
python examples/basic/data/transform_markers.py

# Windows (CMD)
set BOKEH_RESOURCES=inline
python examples/basic/data/transform_markers.py
```

This generates `transform_markers.html` with a scatter plot using the Palmer penguins dataset (from [examples/basic/data/transform_markers.py:1-40]()).

### Run Bokeh Server Example

Test the server functionality:

```bash
# Linux/macOS
BOKEH_DEV=false bokeh serve --show examples/server/app/sliders.py

# Windows (PowerShell)
$Env:BOKEH_DEV = "false"
bokeh serve --show examples/server/app/sliders.py

# Windows (CMD)
set BOKEH_DEV=false
bokeh serve --show examples/server/app/sliders.py
```

This launches a Bokeh server application at `http://localhost:5006/sliders` with interactive sliders controlling a sine wave plot.

### Run Basic Tests

Verify your setup by running a subset of tests:

```bash
# Test code quality (runs fast)
pytest tests/codebase/test_code_quality.py

# Test a specific Python module
pytest tests/unit/bokeh/test__testing.py

# Test BokehJS compilation
cd bokehjs
node make test:unit -k "display"

# Test that models sync between Python and JavaScript
pytest tests/test_defaults.py
```

Sources: [docs/bokeh/source/docs/dev_guide/setup.rst:468-543](), [examples/basic/data/transform_markers.py:1-40]()

## Development Workflow

Once your environment is set up, follow this workflow for making changes:

### 1. Create a Feature Branch

Always work on a feature branch, not directly on `main`:

```bash
# Sync with upstream first
git fetch upstream
git checkout main
git merge upstream/main

# Create and switch to feature branch
git checkout -b descriptive-feature-name
```

### 2. Make Code Changes

**For Python changes** (in [src/bokeh/]()):
- Modify Python files directly
- Changes are immediately available due to `pip install -e .` (editable install)
- Python files are symlinked to site-packages, not copied

**For TypeScript/JavaScript changes** (in [bokehjs/src/lib/]()):
- Modify `.ts` files in [bokehjs/src/lib/]()
- Must rebuild BokehJS to see changes: `pip install -e .`
- Or rebuild just BokehJS: `cd bokehjs && node make build`

**For LESS/CSS changes** (in [bokehjs/src/less/]()):
- Modify `.less` files
- Must rebuild: `cd bokehjs && node make build`

### 3. Test Your Changes

Run tests appropriate to your changes:

```bash
# Python unit tests (fast)
pytest tests/unit/bokeh/models/test_plots.py

# Integration tests (slower, requires Chrome)
cd bokehjs
node make test:integration -k "Legend"

# Defaults sync test (ensures Python/JS models match)
pytest tests/test_defaults.py

# Code quality checks
pytest tests/codebase/
```

### 4. Verify Pre-commit Checks

Before pushing, pre-commit hooks will run automatically. To run them manually:

```bash
# Run all hooks on staged files
pre-commit run

# Run specific hook
pre-commit run ruff --all-files

# Run codebase quality checks
pytest tests/codebase/test_code_quality.py
```

### 5. Commit and Push

```bash
# Stage your changes
git add src/bokeh/models/plots.py
git add bokehjs/src/lib/models/plots/plot.ts

# Commit with descriptive message
git commit -m "Add new feature to Plot model

- Implement feature X in Python
- Add corresponding TypeScript implementation
- Update tests and documentation"

# Push to your fork
git push origin descriptive-feature-name
```

### 6. Create Pull Request

1. Go to https://github.com/bokeh/bokeh
2. Click "New Pull Request"
3. Select your fork and branch
4. Fill out the PR template with description, testing notes, and any related issues

Sources: [docs/bokeh/source/docs/dev_guide/testing.rst:1-50](), [.pre-commit-config.yaml:1-90]()

## BokehJS Development

BokehJS is written in TypeScript and uses a custom `make` task runner (implemented in [bokehjs/make/main.ts]()) instead of traditional build tools like Webpack or Rollup.

### BokehJS Directory Structure

```
bokehjs/
├── package.json                    # Main package, runtime dependencies
├── package-lock.json               # Locked dependency versions
├── make/
│   ├── main.ts                     # Task runner entry point
│   ├── task.ts                     # Task execution framework
│   ├── package.json                # Build tool dependencies
│   └── tasks/
│       ├── scripts.ts              # Compilation and bundling
│       ├── test.ts                 # Test execution
│       ├── styles.ts               # LESS compilation
│       └── lint.ts                 # Linting
├── src/
│   ├── compiler/                   # Build system (@bokeh/compiler)
│   │   ├── compiler.ts             # TypeScript compilation
│   │   ├── linker.ts               # Module linking and bundling
│   │   ├── transforms.ts           # AST transformations
│   │   └── styles.ts               # LESS compilation
│   ├── lib/                        # Core library (@bokeh/bokehjs)
│   │   ├── index.ts                # Main entry point
│   │   ├── models/                 # Model implementations
│   │   │   ├── plots/              # Plot models (Plot, GridPlot, etc.)
│   │   │   ├── renderers/          # Renderer models (GlyphRenderer, etc.)
│   │   │   ├── glyphs/             # Glyph models (Circle, Line, etc.)
│   │   │   ├── tools/              # Tool models (PanTool, BoxZoomTool, etc.)
│   │   │   ├── widgets/            # Widget models (Button, Slider, etc.)
│   │   │   └── ...
│   │   ├── core/                   # Core utilities
│   │   │   ├── properties.ts       # Property system
│   │   │   ├── view.ts             # View base class
│   │   │   └── ...
│   │   └── api/                    # JavaScript API
│   ├── less/                       # Stylesheets
│   │   ├── bokeh.less              # Main stylesheet
│   │   ├── widgets.less            # Widget styles
│   │   └── ...
│   └── ...
└── test/
    ├── unit/                       # Unit tests (*.ts files)
    ├── integration/                # Visual integration tests
    │   ├── annotations.ts          # Annotation tests
    │   ├── glyphs.ts               # Glyph rendering tests
    │   └── ...
    ├── baselines/                  # Baseline files for comparison
    │   ├── linux/                  # Linux-specific baselines
    │   ├── macos/                  # macOS-specific baselines
    │   └── windows/                # Windows-specific baselines
    └── devtools/                   # Test infrastructure
        ├── server.ts               # DevTools HTTP server
        └── devtools.ts             # Chrome DevTools Protocol client
```

### BokehJS Build Commands

From the `bokehjs/` directory:

| Command | Source | Description |
|---------|--------|-------------|
| `node make build` | [make/tasks/scripts.ts:compile()]() | Full production build with all bundles |
| `node make dev` | [make/tasks/scripts.ts:dev()]() | Fast dev build (no extensions compiler) |
| `node make test` | [make/tasks/test.ts:test()]() | Run all test suites |
| `node make test:unit` | [make/tasks/test.ts:unit()]() | Unit tests only |
| `node make test:integration` | [make/tasks/test.ts:integration()]() | Visual integration tests |
| `node make test:defaults` | [make/tasks/test.ts:defaults()]() | Python/JS sync validation |
| `node make lint` | [make/tasks/lint.ts:lint()]() | ESLint code quality checks |
| `node make lint --fix` | [make/tasks/lint.ts:lint()]() | Auto-fix ESLint issues |
| `node make styles` | [make/tasks/styles.ts]() | Compile LESS to CSS |

### Running BokehJS Tests

The BokehJS test infrastructure uses a custom framework with Chrome DevTools Protocol for integration tests.

From the `bokehjs/` directory:

```bash
# Run all tests (codebase + defaults + unit + integration)
node make test

# Run specific test suites
node make test:unit           # Unit tests (in test/unit/)
node make test:integration    # Integration tests (in test/integration/)
node make test:defaults       # Validates Python/JS model synchronization
node make test:codebase       # File size checks

# Filter tests by keyword (case-sensitive, matches describe/it strings)
node make test:unit -k "Legend"
node make test:integration -k "Axis"
node make test:integration -k "HoverTool"
```

**Test Output**:
- Unit tests: Console output with pass/fail status
- Integration tests: Generates `.blf` (baseline) and `.png` files in `test/baselines/{platform}/`
- Failures create diff images showing expected vs actual

### DevTools Server for Interactive Testing

The DevTools server (implemented in [bokehjs/test/devtools/server.ts]()) provides a web interface for running tests interactively:

```bash
cd bokehjs
node test/devtools server
# listening on 127.0.0.1:5777
```

**Available Endpoints**:

| URL | Purpose |
|-----|---------|
| `http://127.0.0.1:5777/unit` | Load unit tests (run with `Tests.run_all()` in console) |
| `http://127.0.0.1:5777/integration` | Load integration tests |
| `http://127.0.0.1:5777/defaults` | Load defaults validation tests |
| `http://127.0.0.1:5777/unit/run` | Auto-run unit tests |
| `http://127.0.0.1:5777/integration/run` | Auto-run integration tests |
| `http://127.0.0.1:5777/integration/report` | Visual diff report (after running integration tests) |

**Interactive Testing**:
1. Navigate to a test endpoint (e.g., `/integration`)
2. Open browser DevTools console (F12)
3. Run specific tests: `Tests.run_all(query=/HoverTool/)`
4. Set breakpoints in source code for debugging

The DevTools server connects to Chrome via the Chrome DevTools Protocol (CDP) client in [bokehjs/test/devtools/devtools.ts](), enabling programmatic control of the browser for automated testing.

Sources: [bokehjs/make/tasks/test.ts:1-43](), [bokehjs/test/devtools/server.ts:1-200](), [bokehjs/test/devtools/devtools.ts:1-300](), [docs/bokeh/source/docs/dev_guide/testing.rst:319-388]()

## Conclusion

You now have a fully configured development environment for Bokeh. The setup allows you to make changes to both the Python library and BokehJS, test your changes, and contribute to the project. 

For more information on specific development topics, refer to:
- [Python Development Guide](#3)
- [BokehJS Development Guide](#2)
- [Testing Guide](#4)

---

# Page: BokehJS Frontend

# BokehJS Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bokehjs/make/main.ts](bokehjs/make/main.ts)
- [bokehjs/make/package.json](bokehjs/make/package.json)
- [bokehjs/make/paths.ts](bokehjs/make/paths.ts)
- [bokehjs/make/task.ts](bokehjs/make/task.ts)
- [bokehjs/make/tasks/_util.ts](bokehjs/make/tasks/_util.ts)
- [bokehjs/make/tasks/clean.ts](bokehjs/make/tasks/clean.ts)
- [bokehjs/make/tasks/compiler.ts](bokehjs/make/tasks/compiler.ts)
- [bokehjs/make/tasks/default.ts](bokehjs/make/tasks/default.ts)
- [bokehjs/make/tasks/examples.ts](bokehjs/make/tasks/examples.ts)
- [bokehjs/make/tasks/index.ts](bokehjs/make/tasks/index.ts)
- [bokehjs/make/tasks/lint.ts](bokehjs/make/tasks/lint.ts)
- [bokehjs/make/tasks/scripts.ts](bokehjs/make/tasks/scripts.ts)
- [bokehjs/make/tasks/styles.ts](bokehjs/make/tasks/styles.ts)
- [bokehjs/make/tasks/test.ts](bokehjs/make/tasks/test.ts)
- [bokehjs/make/tasks/watch.ts](bokehjs/make/tasks/watch.ts)
- [bokehjs/package-lock.json](bokehjs/package-lock.json)
- [bokehjs/package.json](bokehjs/package.json)
- [bokehjs/src/compiler/build.ts](bokehjs/src/compiler/build.ts)
- [bokehjs/src/compiler/compile.ts](bokehjs/src/compiler/compile.ts)
- [bokehjs/src/compiler/compiler.ts](bokehjs/src/compiler/compiler.ts)
- [bokehjs/src/compiler/linker.ts](bokehjs/src/compiler/linker.ts)
- [bokehjs/src/compiler/main.ts](bokehjs/src/compiler/main.ts)
- [bokehjs/src/compiler/package.json](bokehjs/src/compiler/package.json)
- [bokehjs/src/compiler/styles.ts](bokehjs/src/compiler/styles.ts)
- [bokehjs/src/compiler/transforms.ts](bokehjs/src/compiler/transforms.ts)
- [bokehjs/src/compiler/tsconfig.ext.json](bokehjs/src/compiler/tsconfig.ext.json)
- [bokehjs/src/lib/core/dom.ts](bokehjs/src/lib/core/dom.ts)
- [bokehjs/src/lib/core/dom_view.ts](bokehjs/src/lib/core/dom_view.ts)
- [bokehjs/src/lib/core/util/canvas.ts](bokehjs/src/lib/core/util/canvas.ts)
- [bokehjs/src/lib/core/util/eq.ts](bokehjs/src/lib/core/util/eq.ts)
- [bokehjs/src/lib/core/util/svg.ts](bokehjs/src/lib/core/util/svg.ts)
- [bokehjs/src/lib/core/util/templating.ts](bokehjs/src/lib/core/util/templating.ts)
- [bokehjs/src/lib/core/view_manager.ts](bokehjs/src/lib/core/view_manager.ts)
- [bokehjs/src/lib/models/annotations/contour_color_bar.ts](bokehjs/src/lib/models/annotations/contour_color_bar.ts)
- [bokehjs/src/lib/models/callbacks/open_url.ts](bokehjs/src/lib/models/callbacks/open_url.ts)
- [bokehjs/src/lib/models/canvas/canvas.ts](bokehjs/src/lib/models/canvas/canvas.ts)
- [bokehjs/src/lib/models/dom/dom_element.ts](bokehjs/src/lib/models/dom/dom_element.ts)
- [bokehjs/src/lib/models/glyphs/image.ts](bokehjs/src/lib/models/glyphs/image.ts)
- [bokehjs/src/lib/models/glyphs/image_base.ts](bokehjs/src/lib/models/glyphs/image_base.ts)
- [bokehjs/src/lib/models/glyphs/image_rgba.ts](bokehjs/src/lib/models/glyphs/image_rgba.ts)
- [bokehjs/src/lib/models/glyphs/image_stack.ts](bokehjs/src/lib/models/glyphs/image_stack.ts)
- [bokehjs/src/lib/models/layouts/layout_dom.ts](bokehjs/src/lib/models/layouts/layout_dom.ts)
- [bokehjs/src/lib/models/plots/plot_canvas.ts](bokehjs/src/lib/models/plots/plot_canvas.ts)
- [bokehjs/src/lib/models/plots/range_manager.ts](bokehjs/src/lib/models/plots/range_manager.ts)
- [bokehjs/src/lib/models/renderers/composite_renderer.ts](bokehjs/src/lib/models/renderers/composite_renderer.ts)
- [bokehjs/src/lib/models/renderers/contour_renderer.ts](bokehjs/src/lib/models/renderers/contour_renderer.ts)
- [bokehjs/src/lib/models/renderers/glyph_renderer.ts](bokehjs/src/lib/models/renderers/glyph_renderer.ts)
- [bokehjs/src/lib/models/renderers/graph_renderer.ts](bokehjs/src/lib/models/renderers/graph_renderer.ts)
- [bokehjs/src/lib/models/renderers/renderer.ts](bokehjs/src/lib/models/renderers/renderer.ts)
- [bokehjs/src/lib/models/selections/selection.ts](bokehjs/src/lib/models/selections/selection.ts)
- [bokehjs/src/lib/models/tools/inspectors/hover_tool.ts](bokehjs/src/lib/models/tools/inspectors/hover_tool.ts)
- [bokehjs/src/lib/models/ui/icons/builtin_icon.ts](bokehjs/src/lib/models/ui/icons/builtin_icon.ts)
- [bokehjs/src/lib/models/ui/icons/svg_icon.ts](bokehjs/src/lib/models/ui/icons/svg_icon.ts)
- [bokehjs/src/lib/models/ui/icons/tabler_icon.ts](bokehjs/src/lib/models/ui/icons/tabler_icon.ts)
- [bokehjs/src/lib/models/ui/pane.ts](bokehjs/src/lib/models/ui/pane.ts)
- [bokehjs/src/lib/models/ui/styled_element.ts](bokehjs/src/lib/models/ui/styled_element.ts)
- [bokehjs/src/lib/models/ui/ui_element.ts](bokehjs/src/lib/models/ui/ui_element.ts)
- [bokehjs/src/lib/package.json](bokehjs/src/lib/package.json)
- [bokehjs/src/server/package.json](bokehjs/src/server/package.json)
- [bokehjs/test/baselines/linux/Bug__in_issue_#14168__doesn't_allow_to_add_multiple_TileRenderer_instances_to_a_plot.blf](bokehjs/test/baselines/linux/Bug__in_issue_#14168__doesn't_allow_to_add_multiple_TileRenderer_instances_to_a_plot.blf)
- [bokehjs/test/baselines/linux/Bug__in_issue_#14168__doesn't_allow_to_add_multiple_TileRenderer_instances_to_a_plot.png](bokehjs/test/baselines/linux/Bug__in_issue_#14168__doesn't_allow_to_add_multiple_TileRenderer_instances_to_a_plot.png)
- [bokehjs/test/baselines/linux/Bug__in_issue_#14422__doesn't_allow_to_correctly_export_image_with_Legend_annotation_with_scaling.blf](bokehjs/test/baselines/linux/Bug__in_issue_#14422__doesn't_allow_to_correctly_export_image_with_Legend_annotation_with_scaling.blf)
- [bokehjs/test/baselines/linux/Bug__in_issue_#14422__doesn't_allow_to_correctly_export_image_with_Legend_annotation_with_scaling.png](bokehjs/test/baselines/linux/Bug__in_issue_#14422__doesn't_allow_to_correctly_export_image_with_Legend_annotation_with_scaling.png)
- [bokehjs/test/baselines/linux/Bug__in_issue_#14458__doesn't_allow_to_update_layout_children_without_removing_them_from_DOM.blf](bokehjs/test/baselines/linux/Bug__in_issue_#14458__doesn't_allow_to_update_layout_children_without_removing_them_from_DOM.blf)
- [bokehjs/test/baselines/linux/Bug__in_issue_#14458__doesn't_allow_to_update_layout_children_without_removing_them_from_DOM.png](bokehjs/test/baselines/linux/Bug__in_issue_#14458__doesn't_allow_to_update_layout_children_without_removing_them_from_DOM.png)
- [bokehjs/test/baselines/linux/Bug__in_issue_#14602__doesn't_allow_to_correctly_export_plots_with_inner_plots.blf](bokehjs/test/baselines/linux/Bug__in_issue_#14602__doesn't_allow_to_correctly_export_plots_with_inner_plots.blf)
- [bokehjs/test/baselines/linux/Bug__in_issue_#14602__doesn't_allow_to_correctly_export_plots_with_inner_plots.png](bokehjs/test/baselines/linux/Bug__in_issue_#14602__doesn't_allow_to_correctly_export_plots_with_inner_plots.png)
- [bokehjs/test/devtools/baselines.ts](bokehjs/test/devtools/baselines.ts)
- [bokehjs/test/devtools/devtools.ts](bokehjs/test/devtools/devtools.ts)
- [bokehjs/test/devtools/index.js](bokehjs/test/devtools/index.js)
- [bokehjs/test/devtools/server.ts](bokehjs/test/devtools/server.ts)
- [bokehjs/test/devtools/server_home.html](bokehjs/test/devtools/server_home.html)
- [bokehjs/test/framework.ts](bokehjs/test/framework.ts)
- [bokehjs/test/globals.d.ts](bokehjs/test/globals.d.ts)
- [bokehjs/test/integration/regressions.ts](bokehjs/test/integration/regressions.ts)
- [bokehjs/test/package.json](bokehjs/test/package.json)
- [bokehjs/test/unit/core/dom.ts](bokehjs/test/unit/core/dom.ts)
- [bokehjs/test/unit/core/util/eq.ts](bokehjs/test/unit/core/util/eq.ts)
- [bokehjs/test/unit/core/util/templating.ts](bokehjs/test/unit/core/util/templating.ts)
- [bokehjs/test/unit/core/view.ts](bokehjs/test/unit/core/view.ts)
- [bokehjs/test/unit/models/callbacks/openurl.ts](bokehjs/test/unit/models/callbacks/openurl.ts)
- [bokehjs/test/unit/models/renderers/glyph_renderer.ts](bokehjs/test/unit/models/renderers/glyph_renderer.ts)
- [bokehjs/test/unit/models/ui/ui_element.ts](bokehjs/test/unit/models/ui/ui_element.ts)
- [bokehjs/test/unit/regressions.ts](bokehjs/test/unit/regressions.ts)
- [docs/CHANGELOG](docs/CHANGELOG)
- [src/bokeh/_sri/3.6.0.json](src/bokeh/_sri/3.6.0.json)
- [src/bokeh/_sri/3.8.0.json](src/bokeh/_sri/3.8.0.json)

</details>



**Purpose**: This document provides an overview of the BokehJS frontend library—the TypeScript/JavaScript component that renders interactive visualizations in web browsers. It covers the package structure, architecture patterns, core subsystems, and the connection to the Python backend.

**Scope**: This page focuses on the high-level architecture and organization of BokehJS. For detailed information about specific subsystems, see:
- Build system and compilation: [Build System](#2.1)
- Rendering pipeline and canvas management: [Rendering Pipeline](#2.2)
- Interactive tools and event handling: [Interaction and Tool System](#2.3)
- Layout engine and DOM management: [Layout System](#2.4)
- Testing infrastructure: [Testing Infrastructure](#2.5)

For information about the Python-JavaScript synchronization protocol, see [Architecture](#1.1).

## Package Structure

BokehJS is organized as an npm workspace with multiple internal packages that handle different concerns.

### Workspace Organization

```mermaid
graph TB
    Root["@bokeh/bokehjs<br/>(bokehjs/package.json)"]
    
    subgraph "Internal Packages"
        Make["@bokeh/make<br/>(make/package.json)<br/>Build orchestration"]
        Compiler["@bokeh/compiler<br/>(src/compiler/package.json)<br/>TS compilation & bundling"]
        Lib["@bokeh/lib<br/>(src/lib/package.json)<br/>Core implementation"]
        Server["@bokeh/server<br/>(src/server/package.json)<br/>Dev server"]
        Test["@bokeh/test<br/>(test/package.json)<br/>Test framework"]
    end
    
    subgraph "Runtime Dependencies"
        Preact["preact<br/>Reactive UI"]
        SlickGrid["@bokeh/slickgrid<br/>Table widget"]
        Numbro["@bokeh/numbro<br/>Number formatting"]
        Flatpickr["flatpickr<br/>Date picker"]
        Regl["regl<br/>WebGL wrapper"]
        MathJax["mathjax-full<br/>Math rendering"]
        Marked["marked<br/>Markdown"]
    end
    
    Root --> Make
    Root --> Compiler
    Root --> Lib
    Root --> Server
    Root --> Test
    
    Lib --> Preact
    Lib --> SlickGrid
    Lib --> Numbro
    Lib --> Flatpickr
    Lib --> Regl
    Lib --> MathJax
    Lib --> Marked
```

**Sources**: [bokehjs/package.json:1-69](), [bokehjs/make/package.json:1-36](), [bokehjs/src/compiler/package.json:1-27](), [bokehjs/src/lib/package.json:1-11](), [bokehjs/src/server/package.json:1-20](), [bokehjs/test/package.json:1-39]()

### Main Package Configuration

The root `package.json` defines BokehJS as version `3.9.0-dev.9` with the following key characteristics:

| Property | Value | Description |
|----------|-------|-------------|
| `main` | `build/js/lib/bokeh.js` | CommonJS entry point |
| `types` | `build/js/lib/bokeh.d.ts` | TypeScript definitions |
| `files` | `build/js/bokeh*.min.js`, `build/js/lib/**/*` | Published artifacts |
| `engines` | `node>=16.0`, `npm>=8.0` | Runtime requirements |

**Build Scripts**:
- `prepare`: Pre-build setup via [bokehjs/prepare.mjs]()
- `build`: Production build via `node make build`
- `dev-build`: Development build via `node make dev-build`

**Sources**: [bokehjs/package.json:1-69]()

## Architecture Overview

BokehJS follows a Model-View architecture where models define visualization structure and views handle rendering and interaction.

### Model-View Pattern

```mermaid
graph TB
    subgraph "Python Backend"
        PyModel["Python Model<br/>(HasProps)"]
        PyProperties["Properties<br/>(bokeh.core.properties)"]
        PyModel --> PyProperties
    end
    
    subgraph "JSON Protocol"
        Serialize["Serialization<br/>(util/serialization.py)"]
        DocJSON["Document JSON<br/>{defs, roots, version}"]
        PyModel --> Serialize
        Serialize --> DocJSON
    end
    
    subgraph "JavaScript Frontend"
        JSModel["Model<br/>(model.ts)<br/>HasProps subclass"]
        JSProperties["Properties<br/>(core/properties.ts)"]
        JSView["View<br/>(view.ts)<br/>Rendering logic"]
        
        DocJSON --> JSModel
        JSModel --> JSProperties
        JSModel --> JSView
    end
    
    subgraph "View Hierarchy"
        DOMView["DOMView<br/>(core/dom_view.ts)<br/>DOM management"]
        UIElementView["UIElementView<br/>(models/ui/ui_element.ts)<br/>UI components"]
        LayoutDOMView["LayoutDOMView<br/>(models/layouts/layout_dom.ts)<br/>Layout container"]
        RendererView["RendererView<br/>(models/renderers/renderer.ts)<br/>Canvas rendering"]
        
        JSView --> DOMView
        DOMView --> UIElementView
        UIElementView --> LayoutDOMView
        UIElementView --> RendererView
    end
    
    style JSModel fill:#ffcccc
    style JSView fill:#ccffcc
    style JSProperties fill:#ccccff
```

**Sources**: [bokehjs/src/lib/models/layouts/layout_dom.ts:29-463](), [bokehjs/src/lib/models/renderers/renderer.ts:1-200](), [bokehjs/src/lib/core/dom_view.ts:1-150]()

### Core Class Hierarchy

The key base classes that define BokehJS's architecture:

**Model** ([model.ts]()):
- Base class for all model objects
- Manages properties and change events
- Handles serialization/deserialization

**View** ([core/view.ts]()):
- Base class for all view objects
- Manages lifecycle (initialize, render, remove)
- Connects to model signals

**DOMView** ([core/dom_view.ts:1-150]()):
- Extends `View` with DOM element management
- Handles CSS styles and classes
- Provides shadow DOM support

**UIElementView** ([models/ui/ui_element.ts]()):
- Base for user-facing UI components
- Manages bounding boxes and layout
- Provides resize observation

**LayoutDOMView** ([models/layouts/layout_dom.ts:29-463]()):
- Container for child elements
- Implements CSS-based layout
- Manages child view lifecycle

**RendererView** ([models/renderers/renderer.ts:1-200]()):
- Base for canvas-based rendering
- Integrates with coordinate systems
- Handles render levels (image, underlay, glyph, annotation, overlay)

**Sources**: [bokehjs/src/lib/core/view.ts](), [bokehjs/src/lib/core/dom_view.ts:1-150](), [bokehjs/src/lib/models/ui/ui_element.ts](), [bokehjs/src/lib/models/layouts/layout_dom.ts:29-463](), [bokehjs/src/lib/models/renderers/renderer.ts:1-200]()

## Main Subsystems

BokehJS is organized into five major subsystems that work together to provide interactive visualizations.

### Subsystem Overview Diagram

```mermaid
graph TB
    subgraph "1. Build System"
        TSCompiler["TypeScript Compiler<br/>(compiler/compiler.ts)"]
        Linker["Module Linker<br/>(compiler/linker.ts)"]
        Transforms["AST Transforms<br/>(compiler/transforms.ts)"]
        
        TSCompiler --> Transforms
        Transforms --> Linker
    end
    
    subgraph "2. Rendering Pipeline"
        PlotView["PlotView<br/>(models/plots/plot_canvas.ts)<br/>Main orchestrator"]
        CanvasView["CanvasView<br/>(models/canvas/canvas.ts)<br/>Multi-backend canvas"]
        FrameView["CartesianFrameView<br/>(models/canvas/cartesian_frame.ts)<br/>Coordinate transforms"]
        GlyphRendererView["GlyphRendererView<br/>(models/renderers/glyph_renderer.ts)<br/>Data visualization"]
        
        PlotView --> CanvasView
        PlotView --> FrameView
        PlotView --> GlyphRendererView
    end
    
    subgraph "3. Interaction System"
        UIEvents["UIEventBus<br/>(core/ui_events.ts)<br/>Event routing"]
        HoverTool["HoverToolView<br/>(models/tools/inspectors/hover_tool.ts)<br/>Tooltip inspection"]
        PanTool["PanTool<br/>Pan navigation"]
        BoxSelectTool["BoxSelectTool<br/>Selection tool"]
        
        UIEvents --> HoverTool
        UIEvents --> PanTool
        UIEvents --> BoxSelectTool
    end
    
    subgraph "4. Layout System"
        LayoutEngine["Layout Engine<br/>(core/layout/*)<br/>Size computation"]
        BorderLayout["BorderLayout<br/>Plot panel arrangement"]
        GridLayout["Grid/Row/Column<br/>Container layouts"]
        
        LayoutEngine --> BorderLayout
        LayoutEngine --> GridLayout
    end
    
    subgraph "5. Testing Infrastructure"
        DevTools["DevTools Protocol Client<br/>(test/devtools/devtools.ts)<br/>Chrome control"]
        TestServer["Express Server<br/>(test/devtools/server.ts)<br/>Test page serving"]
        Baselines["Baseline System<br/>(test/devtools/baselines.ts)<br/>Visual regression"]
        
        DevTools --> TestServer
        DevTools --> Baselines
    end
    
    Linker --> PlotView
    GlyphRendererView --> HoverTool
    PlotView --> LayoutEngine
```

**Sources**: [bokehjs/src/lib/models/plots/plot_canvas.ts:85-1000](), [bokehjs/src/lib/models/canvas/canvas.ts:1-200](), [bokehjs/src/lib/models/renderers/glyph_renderer.ts:1-400](), [bokehjs/src/lib/models/tools/inspectors/hover_tool.ts:1-800](), [bokehjs/test/devtools/devtools.ts:1-500]()

### Build System (Details in [Build System](#2.1))

The build system compiles TypeScript to JavaScript, applies AST transformations, and produces multiple bundle formats.

**Key Components**:
- `TypeScript Compiler` ([compiler/compiler.ts]()): Compiles `.ts` files to `.js`
- `AST Transforms` ([compiler/transforms.ts:1-400]()): `insert_class_name`, `relativize_modules`, `rename_exports`, `rewrite_deps`
- `Module Linker` ([compiler/linker.ts:1-900]()): Resolves dependencies, builds bundles, generates source maps
- `Task System` ([make/tasks/scripts.ts:1-200]()): Orchestrates build steps

**Output Artifacts**:
- `bokeh.esm.js` / `bokeh.esm.min.js`: ES module bundles
- `bokeh.js` / `bokeh.min.js`: CommonJS bundles
- `bokeh-widgets.js`, `bokeh-tables.js`, `bokeh-api.js`, `bokeh-gl.js`: Sub-bundles

**Sources**: [bokehjs/src/compiler/linker.ts:1-900](), [bokehjs/src/compiler/transforms.ts:1-400](), [bokehjs/make/tasks/scripts.ts:1-200]()

### Rendering Pipeline (Details in [Rendering Pipeline](#2.2))

The rendering pipeline manages canvas-based drawing with multiple backend support (Canvas 2D, WebGL, SVG).

**Key Components**:
- `PlotView` ([models/plots/plot_canvas.ts:85-1000]()): Main plot orchestrator, manages subviews and paint cycles
- `CanvasView` ([models/canvas/canvas.ts:1-200]()): Multi-backend canvas abstraction
- `CartesianFrameView`: Coordinate system and range management
- `GlyphRendererView` ([models/renderers/glyph_renderer.ts:56-400]()): Renders data glyphs with selection states

**Render Levels**:
1. `image`: Background images/tiles
2. `underlay`: Underlay renderers
3. `glyph`: Data glyphs
4. `annotation`: Annotations
5. `overlay`: Interactive overlays

**Sources**: [bokehjs/src/lib/models/plots/plot_canvas.ts:85-1000](), [bokehjs/src/lib/models/canvas/canvas.ts:1-200](), [bokehjs/src/lib/models/renderers/glyph_renderer.ts:56-400]()

### Interaction System (Details in [Interaction and Tool System](#2.3))

Interactive tools handle user input and provide features like tooltips, panning, zooming, and selection.

**Key Components**:
- `UIEventBus` ([core/ui_events.ts]()): Routes DOM events to tools
- `HoverTool` ([models/tools/inspectors/hover_tool.ts:129-800]()): Implements tooltip inspection with hit-testing
- `PanTool`, `BoxZoomTool`, `WheelZoomTool`: Navigation tools
- `TapTool`, `BoxSelectTool`, `LassoSelectTool`: Selection tools

**Tooltip System**:
- Template parsing with `@field{format}` syntax
- Formatter system ([core/util/templating.ts:1-300]()): `basic`, `numeral`, `datetime`, `printf`, `raw`
- Custom formatters via `CustomJSHover`

**Sources**: [bokehjs/src/lib/models/tools/inspectors/hover_tool.ts:129-800](), [bokehjs/src/lib/core/util/templating.ts:1-300]()

### Layout System (Details in [Layout System](#2.4))

The layout system manages element sizing and positioning using a hybrid CSS/canvas approach.

**Key Components**:
- `LayoutDOMView` ([models/layouts/layout_dom.ts:29-463]()): Base class for layouts, manages child views
- `BorderLayout`: Arranges plot panels (above, below, left, right, center)
- `Row`, `Column`, `Grid`: Container layouts
- Sizing policies: `auto`, `fixed`, `fit`, `min`, `max`

**Layout Flow**:
1. `update_layout()`: Compute CSS styles from sizing policies
2. `measure_layout()`: Measure actual DOM sizes
3. `compute_layout()`: Run canvas layout algorithm
4. `after_layout()`: Apply computed sizes to DOM

**Sources**: [bokehjs/src/lib/models/layouts/layout_dom.ts:29-463]()

### Testing Infrastructure (Details in [Testing Infrastructure](#2.5))

BokehJS uses Chrome DevTools Protocol for integration testing with visual regression.

**Key Components**:
- `DevTools Client` ([test/devtools/devtools.ts:1-500]()): Controls headless Chrome via CDP
- `Test Server` ([test/devtools/server.ts:1-200]()): Serves test pages on port 5777
- `Baseline System` ([test/devtools/baselines.ts]()): Captures and compares `.blf` (state) and `.png` (screenshots)

**Test Flow**:
1. Start headless Chrome on port 9222
2. Start Express server on port 5777
3. Navigate to test pages
4. Execute tests via JavaScript evaluation
5. Capture state and screenshots
6. Compare against reference baselines

**Sources**: [bokehjs/test/devtools/devtools.ts:1-500](), [bokehjs/test/devtools/server.ts:1-200](), [bokehjs/make/tasks/test.ts:1-400]()

## Connection to Python Backend

BokehJS communicates with the Python backend through a JSON serialization protocol that maintains model synchronization.

### Serialization Protocol

```mermaid
graph LR
    subgraph "Python Side"
        PyDocument["Document<br/>(document.py)"]
        PyModel["Model<br/>(model.py)"]
        PyProp["Property<br/>(core/properties.py)"]
        Serializer["Serializer<br/>(util/serialization.py)"]
        
        PyDocument --> PyModel
        PyModel --> PyProp
        PyModel --> Serializer
    end
    
    subgraph "JSON Format"
        DocJSON["Document JSON"]
        ModelDef["Model Definition<br/>{type, name, id, attributes}"]
        PropertyRef["Property Reference<br/>{id: ref_id}"]
        
        Serializer --> DocJSON
        DocJSON --> ModelDef
        ModelDef --> PropertyRef
    end
    
    subgraph "JavaScript Side"
        Deserializer["Document.from_json<br/>(document/defs.ts)"]
        JSDocument["Document<br/>(document.ts)"]
        JSModel["Model<br/>(model.ts)"]
        JSProp["Property<br/>(core/properties.ts)"]
        
        DocJSON --> Deserializer
        Deserializer --> JSDocument
        JSDocument --> JSModel
        JSModel --> JSProp
    end
    
    style DocJSON fill:#ffcccc
```

**Document JSON Structure**:
```json
{
  "defs": [],
  "roots": [
    {
      "type": "object",
      "name": "Plot",
      "id": "1002",
      "attributes": {
        "renderers": [{id: "1005"}],
        "x_range": {id: "1008"},
        "x_scale": {id: "1010"}
      }
    }
  ],
  "title": "Bokeh Application",
  "version": "3.9.0"
}
```

**Property Synchronization**:
- Property types must match exactly between Python and JavaScript
- Default values must be identical
- Changes trigger events that propagate through the system
- The `defaults.json5` baseline ensures synchronization

**Sources**: [bokehjs/test/unit/regressions.ts:308-448]()

## Canvas Backends

BokehJS supports three rendering backends, abstracted through the `CanvasView` class.

### Backend Architecture

```mermaid
graph TB
    CanvasView["CanvasView<br/>(models/canvas/canvas.ts)"]
    
    subgraph "Backends"
        Canvas2D["Canvas 2D<br/>ctx.getContext('2d')"]
        WebGL["WebGL<br/>regl_wrapper"]
        SVG["SVG<br/>SVGRenderingContext2D"]
    end
    
    subgraph "Layers"
        PrimaryLayer["Primary Layer<br/>Plot content"]
        OverlayLayer["Overlay Layer<br/>Interaction UI"]
    end
    
    CanvasView --> Canvas2D
    CanvasView --> WebGL
    CanvasView --> SVG
    
    CanvasView --> PrimaryLayer
    CanvasView --> OverlayLayer
    
    Canvas2D --> PrimaryLayer
    WebGL --> PrimaryLayer
    SVG --> PrimaryLayer
```

**Backend Selection**:
- Controlled by `output_backend` property: `"canvas"`, `"webgl"`, or `"svg"`
- Canvas 2D: Standard HTML5 canvas, broadest compatibility
- WebGL: High-performance rendering via `regl` wrapper, limited to supported glyphs
- SVG: Vector output for export, exact pixel rendering

**WebGL Initialization** ([models/canvas/canvas.ts:35-62]()):
```
async function init_webgl(): Promise<WebGLState | null>
- Creates hidden global WebGL canvas
- Initializes regl wrapper with extensions check
- Returns {canvas, regl_wrapper} or null if unavailable
```

**Layer System**:
- Each canvas maintains multiple `CanvasLayer` instances
- Layers composite final output
- Separate layers for content and overlay prevent full repaints

**Sources**: [bokehjs/src/lib/models/canvas/canvas.ts:1-200](), [bokehjs/src/lib/core/util/svg.ts:1-1000]()

## DOM and Style Management

BokehJS uses a shadow DOM approach with CSS-in-JS for style isolation.

### Style System

```mermaid
graph TB
    subgraph "Style Sources"
        GlobalCSS["Global CSS<br/>(styles/*.css)"]
        InlineSheet["InlineStyleSheet<br/>(core/dom.ts)"]
        ComputedSheet["Computed Styles<br/>Generated at runtime"]
    end
    
    subgraph "View Styling"
        DOMView["DOMView<br/>Base view class"]
        StyleSheets["stylesheets()<br/>Returns StyleSheetLike[]"]
        ShadowRoot["Shadow DOM<br/>this.shadow_el"]
        
        DOMView --> StyleSheets
        StyleSheets --> ShadowRoot
    end
    
    GlobalCSS --> StyleSheets
    InlineSheet --> StyleSheets
    ComputedSheet --> StyleSheets
    
    subgraph "CSS Application"
        ClassList["ClassList<br/>CSS class management"]
        ApplyStyles["apply_styles<br/>(core/css.ts)"]
        
        ShadowRoot --> ClassList
        ShadowRoot --> ApplyStyles
    end
```

**DOM Creation Utilities** ([core/dom.ts:34-119]()):
- `div()`, `span()`, `canvas()`, etc.: Create typed DOM elements
- `create_element()`: Generic element factory
- Attribute handling: `class`, `style`, `data`, `aria-*`, `role`

**Style Isolation**:
- Each view has a shadow root via `attachShadow({mode: "open"})`
- Styles scoped to shadow root don't leak to parent document
- Global stylesheets loaded once per view

**CSS-in-JS Pattern**:
- TypeScript CSS modules compiled to JavaScript objects
- Runtime injection into shadow DOM
- Type-safe CSS property access

**Sources**: [bokehjs/src/lib/core/dom.ts:1-600](), [bokehjs/src/lib/core/dom_view.ts:1-150]()

## Development Workflow

### Building BokehJS

```bash
# Full production build
npm run build

# Development build (faster, no minification)
npm run dev-build

# Watch mode for incremental compilation
node make watch
```

### Task System

The custom `make` system ([make/main.ts]()) provides granular control:

```bash
# Compile TypeScript only
node make scripts:compile

# Bundle JavaScript
node make scripts:bundle

# Run tests
node make test:unit
node make test:integration

# Lint code
node make lint
```

**Common Tasks**:
- `scripts:compile`: TypeScript → JavaScript
- `scripts:bundle`: Link modules → bundles
- `styles:compile`: LESS → CSS
- `test:codebase`: Code quality checks
- `test:unit`: Unit tests
- `test:integration`: Browser integration tests

**Sources**: [bokehjs/make/tasks/scripts.ts:1-200](), [bokehjs/make/tasks/test.ts:1-400]()

### Key File Locations

| Path | Purpose |
|------|---------|
| `bokehjs/src/lib/` | Core library implementation |
| `bokehjs/src/lib/models/` | Model definitions (plots, glyphs, tools) |
| `bokehjs/src/lib/core/` | Core utilities (properties, layout, DOM) |
| `bokehjs/src/compiler/` | Build system compiler |
| `bokehjs/make/` | Build orchestration |
| `bokehjs/test/` | Test framework and suites |
| `bokehjs/build/js/` | Compiled JavaScript output |
| `bokehjs/build/css/` | Compiled CSS output |

**Sources**: [bokehjs/package.json:23-34]()

## Extension Points

BokehJS provides several mechanisms for extending functionality without modifying core code.

### Custom Models

Developers can create custom models by:
1. Subclassing existing model classes in TypeScript
2. Compiling with the BokehJS compiler
3. Loading via `bokeh.models.register` in Python

**Example Pattern**:
```typescript
// my_extension.ts
import {UIElement, UIElementView} from "@bokehjs/models/ui/ui_element"

export class MyCustomView extends UIElementView {
  // Implementation
}

export namespace MyCustom {
  export type Attrs = p.AttrsOf<Props>
  export type Props = UIElement.Props & {
    custom_prop: p.Property<string>
  }
}

export class MyCustom extends UIElement {
  properties: MyCustom.Props
  __view_type__: MyCustomView
  
  static __module__ = "my_extension"
  
  static {
    this.prototype.default_view = MyCustomView
    this.define<MyCustom.Props>({
      custom_prop: [String, "default"],
    })
  }
}
```

**Sources**: [bokehjs/test/unit/regressions.ts:95-104]()

### Custom Formatters

The tooltip system supports custom formatters via `CustomJSHover`:

```python
from bokeh.models import CustomJSHover

formatter = CustomJSHover(code="""
    return value.toFixed(2) + " units"
""")
```

**Built-in Formatters** ([core/util/templating.ts:28-34]()):
- `raw`: ToString without formatting
- `basic`: Automatic number formatting
- `numeral`: Numbro.js formatting
- `datetime`: Timezone-aware date formatting
- `printf`: C-style printf formatting

**Sources**: [bokehjs/src/lib/core/util/templating.ts:1-300]()

### WebGL Glyphs

High-performance glyphs can use WebGL via the `regl` wrapper:

**Requirements**:
- Implement `_render()` method using REGL commands
- Declare support via `use_regl` property
- Handle data transformations for GPU

**Sources**: [bokehjs/src/lib/models/canvas/canvas.ts:35-62]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bokehjs/make/main.ts](bokehjs/make/main.ts)
- [bokehjs/make/package.json](bokehjs/make/package.json)
- [bokehjs/make/paths.ts](bokehjs/make/paths.ts)
- [bokehjs/make/task.ts](bokehjs/make/task.ts)
- [bokehjs/make/tasks/_util.ts](bokehjs/make/tasks/_util.ts)
- [bokehjs/make/tasks/clean.ts](bokehjs/make/tasks/clean.ts)
- [bokehjs/make/tasks/compiler.ts](bokehjs/make/tasks/compiler.ts)
- [bokehjs/make/tasks/default.ts](bokehjs/make/tasks/default.ts)
- [bokehjs/make/tasks/examples.ts](bokehjs/make/tasks/examples.ts)
- [bokehjs/make/tasks/index.ts](bokehjs/make/tasks/index.ts)
- [bokehjs/make/tasks/lint.ts](bokehjs/make/tasks/lint.ts)
- [bokehjs/make/tasks/scripts.ts](bokehjs/make/tasks/scripts.ts)
- [bokehjs/make/tasks/styles.ts](bokehjs/make/tasks/styles.ts)
- [bokehjs/make/tasks/test.ts](bokehjs/make/tasks/test.ts)
- [bokehjs/make/tasks/watch.ts](bokehjs/make/tasks/watch.ts)
- [bokehjs/package-lock.json](bokehjs/package-lock.json)
- [bokehjs/package.json](bokehjs/package.json)
- [bokehjs/src/compiler/build.ts](bokehjs/src/compiler/build.ts)
- [bokehjs/src/compiler/compile.ts](bokehjs/src/compiler/compile.ts)
- [bokehjs/src/compiler/compiler.ts](bokehjs/src/compiler/compiler.ts)
- [bokehjs/src/compiler/linker.ts](bokehjs/src/compiler/linker.ts)
- [bokehjs/src/compiler/main.ts](bokehjs/src/compiler/main.ts)
- [bokehjs/src/compiler/package.json](bokehjs/src/compiler/package.json)
- [bokehjs/src/compiler/styles.ts](bokehjs/src/compiler/styles.ts)
- [bokehjs/src/compiler/transforms.ts](bokehjs/src/compiler/transforms.ts)
- [bokehjs/src/compiler/tsconfig.ext.json](bokehjs/src/compiler/tsconfig.ext.json)
- [bokehjs/src/lib/package.json](bokehjs/src/lib/package.json)
- [bokehjs/src/server/package.json](bokehjs/src/server/package.json)
- [bokehjs/test/baselines/linux/Bug__in_issue_#14422__doesn't_allow_to_correctly_export_image_with_Legend_annotation_with_scaling.blf](bokehjs/test/baselines/linux/Bug__in_issue_#14422__doesn't_allow_to_correctly_export_image_with_Legend_annotation_with_scaling.blf)
- [bokehjs/test/baselines/linux/Bug__in_issue_#14422__doesn't_allow_to_correctly_export_image_with_Legend_annotation_with_scaling.png](bokehjs/test/baselines/linux/Bug__in_issue_#14422__doesn't_allow_to_correctly_export_image_with_Legend_annotation_with_scaling.png)
- [bokehjs/test/devtools/baselines.ts](bokehjs/test/devtools/baselines.ts)
- [bokehjs/test/devtools/devtools.ts](bokehjs/test/devtools/devtools.ts)
- [bokehjs/test/devtools/index.js](bokehjs/test/devtools/index.js)
- [bokehjs/test/devtools/server.ts](bokehjs/test/devtools/server.ts)
- [bokehjs/test/devtools/server_home.html](bokehjs/test/devtools/server_home.html)
- [bokehjs/test/framework.ts](bokehjs/test/framework.ts)
- [bokehjs/test/globals.d.ts](bokehjs/test/globals.d.ts)
- [bokehjs/test/package.json](bokehjs/test/package.json)
- [docs/CHANGELOG](docs/CHANGELOG)
- [src/bokeh/_sri/3.6.0.json](src/bokeh/_sri/3.6.0.json)
- [src/bokeh/_sri/3.8.0.json](src/bokeh/_sri/3.8.0.json)

</details>



This document describes the Bokeh build system, which is responsible for compiling, bundling, and packaging the BokehJS JavaScript library. The build system is a critical component that transforms TypeScript source code, CSS/LESS files, and other assets into the distributable JavaScript bundles that are used by the Bokeh Python library. For information about the CI/CD pipeline, see [CI/CD and Deployment](#4).

## Overview

The Bokeh build system is a sophisticated, task-based framework built primarily in TypeScript. It handles the entire workflow of transforming source files into distributable packages, including TypeScript compilation, LESS/CSS processing, module linking, bundling, and minification.

```mermaid
flowchart TD
    subgraph BuildSystem ["Bokeh Build System"]
        direction LR
        TaskSystem["Task System"] --> Compiler["TypeScript Compiler"]
        TaskSystem --> StyleProcessor["Style Processor"]
        TaskSystem --> Linker["Module Linker"]
        Compiler --> Linker
        StyleProcessor --> BundleSystem["Bundle System"]
        Linker --> BundleSystem
        BundleSystem --> Minifier["Minifier"]
        Minifier --> OutputFiles["Output Files"]
    end
```

Sources: [bokehjs/make/task.ts](), [bokehjs/src/compiler/compiler.ts](), [bokehjs/src/compiler/linker.ts](), [bokehjs/src/compiler/styles.ts]()

## Architecture

The build system is organized around a central task runner with dedicated components for different aspects of the build process:

```mermaid
flowchart TD
    subgraph Architecture ["Build System Architecture"]
        direction TB
        subgraph TaskSystem ["Task System (make/task.ts)"]
            Tasks["Tasks"] --> TaskRunner["Task Runner"]
            TaskDeps["Task Dependencies"] --> TaskRunner
        end
        
        subgraph Compilation ["Compilation System"]
            TSCompiler["TypeScript Compiler"]
            StyleCompiler["LESS/CSS Compiler"]
            Linker["Module Linker"]
        end
        
        subgraph Bundling ["Bundling System"]
            Bundler["JavaScript Bundler"]
            Minifier["Terser Minifier"]
        end
        
        TaskRunner --> TSCompiler
        TaskRunner --> StyleCompiler
        TSCompiler --> Linker
        StyleCompiler --> Bundler
        Linker --> Bundler
        Bundler --> Minifier
    end
```

Sources: [bokehjs/make/task.ts](), [bokehjs/make/tasks/scripts.ts](), [bokehjs/make/tasks/styles.ts](), [bokehjs/src/compiler/linker.ts]()

### Task System

The build system is built on a task-based architecture defined in `make/task.ts`. Tasks represent individual build steps, and they can depend on other tasks, creating a dependency graph. The task system ensures that tasks are executed in the correct order.

```typescript
// Example of task definition
task("scripts:compile", ["scripts:styles", "scripts:glsl", "scripts:version"], async () => {
  compile_typescript(join(paths.src_dir.lib, "tsconfig.json"))
})

task("scripts:bundle", [passthrough("scripts:compile")], async () => {
  // Bundle the compiled code
})
```

Sources: [bokehjs/make/task.ts](), [bokehjs/make/tasks/scripts.ts]()

### TypeScript Compilation

The TypeScript compiler transforms TypeScript files into JavaScript. It uses the TypeScript compiler API to perform this transformation, with custom transformers that handle special cases like module resolution.

```mermaid
flowchart LR
    subgraph TypeScriptCompilation ["TypeScript Compilation"]
        direction TB
        TSFiles["TypeScript Files"] --> TSConfig["tsconfig.json"]
        TSConfig --> TSCompiler["TypeScript Compiler"]
        CustomTransformers["Custom Transformers"] --> TSCompiler
        TSCompiler --> JSFiles["JavaScript Files"]
        TSCompiler --> DtsFiles["Declaration Files (.d.ts)"]
    end
```

Sources: [bokehjs/src/compiler/compiler.ts](), [bokehjs/src/lib/tsconfig.json](), [bokehjs/make/tasks/scripts.ts:58-60]()

### Style Processing

The style processor compiles LESS files to CSS and wraps the CSS in JavaScript modules. This allows stylesheets to be imported and managed alongside JavaScript code.

```mermaid
flowchart LR
    subgraph StyleProcessing ["Style Processing"]
        direction TB
        LESSFiles["LESS Files"] --> LESSCompiler["LESS Compiler"]
        CSSFiles["CSS Files"] --> CSSModuleWrapper["CSS Module Wrapper"]
        LESSCompiler --> CSSFiles
        CSSModuleWrapper --> JSStyling["JavaScript Style Modules"]
    end
```

Sources: [bokehjs/src/compiler/styles.ts](), [bokehjs/make/tasks/styles.ts]()

### Module Linking and Bundling

Unlike many modern JavaScript projects that use tools like Webpack or Rollup, Bokeh uses a custom linker that resolves dependencies between modules and bundles them together. The linker creates a dependency graph, resolves module references, and produces optimized bundles.

```mermaid
flowchart TD
    subgraph LinkingBundling ["Linking and Bundling"]
        direction TB
        JSFiles["JavaScript Files"] --> ModuleResolver["Module Resolver"]
        ModuleResolver --> DependencyGraph["Dependency Graph"]
        DependencyGraph --> Linker["Linker"]
        Linker --> Bundle["JavaScript Bundle"]
        Bundle --> Minifier["Terser Minifier"]
        Minifier --> MinifiedBundle["Minified Bundle"]
    end
```

Sources: [bokehjs/src/compiler/linker.ts](), [bokehjs/make/tasks/scripts.ts:66-126]()

## Build Process Flow

The build process transforms source files into distributable packages through several stages:

```mermaid
flowchart TD
    subgraph BuildFlow ["Build Process Flow"]
        direction TB
        subgraph SourceFiles ["Source Files"]
            TS["TypeScript (.ts)"]
            LESS["LESS (.less)"]
            CSS["CSS (.css)"]
            GLSL["GLSL Shaders (.vert/.frag)"]
        end
        
        subgraph IntermediateFiles ["Intermediate Files"]
            JS["JavaScript (.js)"]
            CompiledCSS["Compiled CSS (.css)"]
            DTS["TypeScript Declarations (.d.ts)"]
            CSSModules["CSS Modules (.js)"]
            ShaderModules["Shader Modules (.js)"]
        end
        
        subgraph BundleFiles ["Bundle Files"]
            BokehJS["bokeh.js"]
            BokehJSMin["bokeh.min.js"]
            BokehWidgets["bokeh-widgets.js"]
            BokehWidgetsMin["bokeh-widgets.min.js"]
            BokehTables["bokeh-tables.js"]
            BokehTablesMin["bokeh-tables.min.js"]
            BokehGL["bokeh-gl.js"]
            BokehGLMin["bokeh-gl.min.js"]
            BokehAPI["bokeh-api.js"]
            BokehAPIMin["bokeh-api.min.js"]
            BokehMathJax["bokeh-mathjax.js"]
            BokehMathJaxMin["bokeh-mathjax.min.js"]
            ESModules["ES Modules (.esm.js/.esm.min.js)"]
        end
        
        TS --> |"compile_typescript()"| JS
        TS --> |"compile_typescript()"| DTS
        LESS --> |"compile_styles()"| CompiledCSS
        CSS --> CompiledCSS
        GLSL --> |"scripts:glsl"| ShaderModules
        CompiledCSS --> |"wrap_css_modules()"| CSSModules
        
        JS --> |"Linker.link()"| BokehJS
        CSSModules --> |"included in"| BokehJS
        ShaderModules --> |"included in"| BokehJS
        
        BokehJS --> |"minify"| BokehJSMin
        BokehJS --> |"convert to ESM"| ESModules
        
        subgraph ModuleSystem ["Similar process for all bundles"]
            BokehWidgets
            BokehTables
            BokehGL
            BokehAPI
            BokehMathJax
        end
    end
```

Sources: [bokehjs/make/tasks/scripts.ts](), [setup.py](), [bokehjs/make/tasks/styles.ts]()

### Compilation Stage

The compilation stage transforms source files into intermediate JavaScript and CSS files:

1. TypeScript files (`.ts`) are compiled to JavaScript (`.js`) and declaration files (`.d.ts`)
2. LESS files (`.less`) are compiled to CSS (`.css`)
3. GLSL shader files (`.vert`, `.frag`) are wrapped as JavaScript modules
4. CSS files are wrapped as JavaScript modules with exported class names

Sources: [bokehjs/make/tasks/scripts.ts:58-60](), [bokehjs/src/compiler/styles.ts:8-36](), [bokehjs/make/tasks/scripts.ts:32-56]()

### Linking and Bundling Stage

The linking stage analyzes the dependencies between modules and bundles them together:

1. The linker creates a dependency graph of all modules
2. It resolves module references and merges them into bundles
3. External dependencies are handled appropriately
4. Bundles are wrapped with preludes and postludes that set up the module system

Sources: [bokehjs/src/compiler/linker.ts:324-474](), [bokehjs/make/tasks/scripts.ts:66-126]()

### Minification and Output Stage

The final stage produces the distributable files:

1. Bundles are minified using Terser (a JavaScript minifier)
2. Both regular and minified versions are generated
3. ES Modules versions are also created for modern JavaScript environments
4. Output files are written to the build directory

Sources: [bokehjs/make/tasks/scripts.ts:119-125](), [bokehjs/src/compiler/linker.ts:434-461]()

## Python Integration

The build system is integrated with Python's setuptools to enable building BokehJS during Python package installation:

```mermaid
flowchart TD
    subgraph PythonIntegration ["Python Integration"]
        direction TB
        SetupPy["setup.py"] --> BuildCommand["Build Command"]
        BuildCommand --> NodeJS["Node.js Process"]
        NodeJS --> |"node make build"| BokehJSBuild["BokehJS Build"]
        BokehJSBuild --> CopyFiles["Copy Files to Python Package"]
        CopyFiles --> BokehServerStatic["bokeh/server/static/"]
    end
```

Sources: [setup.py:48-70](), [setup.py:80-107](), [setup.py:159-177]()

The `setup.py` file defines custom commands that:

1. Build BokehJS using Node.js by executing `node make build`
2. Copy the built files to the Python package's `bokeh/server/static/` directory
3. Handle installation of pre-built files when installing from a package (like PyPI)

Sources: [setup.py:109-122](), [MANIFEST.in:13-29]()

## Key Components in Detail

### Task System

The task system is defined in `make/task.ts` and provides a way to define build tasks with dependencies:

```typescript
// Task definition
export class Task<T = unknown> {
  constructor(readonly name: string,
              readonly deps: Dependency[],
              readonly fn?: Fn<unknown[], T>) {}
}

// Task execution
export async function run<T>(task: Task<T>): Promise<Result<T>> {
  // Execute the task and its dependencies
}
```

Tasks can be defined with or without dependencies, and they can return values that are passed to dependent tasks:

```typescript
// Simple task
task("scripts:version", async () => {
  // Task implementation
})

// Task with dependencies
task("scripts:bundle", [passthrough("scripts:compile")], async () => {
  // Task implementation that runs after scripts:compile
})
```

Sources: [bokehjs/make/task.ts:74-82](), [bokehjs/make/task.ts:161-214](), [bokehjs/make/tasks/scripts.ts:18-24]()

### TypeScript Compiler

The TypeScript compiler uses the TypeScript compiler API to transform TypeScript files to JavaScript:

```typescript
export function compile_typescript(tsconfig_path: string, config?: CompileConfig): void {
  // Read tsconfig.json
  // Set up compiler options
  // Run the TypeScript compiler
  // Apply custom transformers
  // Output JavaScript and declaration files
}
```

Custom transformers are used to modify the emitted JavaScript:

- `insert_class_name`: Adds a `__name__` property to classes
- `remove_use_strict`: Removes "use strict" directives
- `relativize_modules`: Rewrites module paths to be relative
- `rewrite_deps`: Rewrites dependency references for bundling

Sources: [bokehjs/src/compiler/compiler.ts:118-132](), [bokehjs/src/compiler/transforms.ts:82-119]()

### Linker and Bundler

The linker and bundler handle module resolution and bundling:

```typescript
export class Linker {
  // Configuration options
  constructor(opts: LinkerOpts) { /* ... */ }

  // Main linking method
  async link(): Promise<{bundles: Bundle[], status: boolean}> {
    // Resolve modules
    // Create dependency graph
    // Link modules together
    // Create bundles
    // Minify bundles
    // Return the result
  }
}

export class Bundle {
  // Assemble the bundle
  assemble(options: AssemblyOptions): Artifact {
    // Create the bundle with appropriate wrapper
    // Add source maps
    // Return the artifact
  }
}
```

The linker supports:
- Module resolution and dependency tracking
- Code transformations
- Caching to speed up rebuilds
- Detection of circular dependencies
- Generation of source maps

Sources: [bokehjs/src/compiler/linker.ts:249-314](), [bokehjs/src/compiler/linker.ts:324-474](), [bokehjs/src/compiler/linker.ts:98-171]()

### Style Processor

The style processor handles LESS compilation and CSS module wrapping:

```typescript
export async function compile_styles(paths: string[], styles_dir: string, css_dir: string): Promise<boolean> {
  // Compile LESS files to CSS
  // Write output to css_dir
}

export function wrap_css_modules(css_dir: string, js_dir: string, dts_dir: string, dts_internal_dir: string): void {
  // Find CSS class names in CSS files
  // Create JavaScript modules that export these class names
  // Create TypeScript declaration files
}
```

This allows CSS to be imported in TypeScript files and provides type safety for CSS class names.

Sources: [bokehjs/src/compiler/styles.ts:19-36](), [bokehjs/src/compiler/styles.ts:38-117]()

## Command Line Interface

The build system is controlled via npm scripts defined in `package.json`:

```json
"scripts": {
  "prepare": "node ./prepare.js",
  "build": "node make build",
  "dev-build": "node make dev-build"
}
```

These scripts invoke the build system with different tasks. Additionally, the build system supports command-line arguments for controlling specific aspects of the build:

```
node make <task> [options]

Options:
  --build-dir     Set the build directory
  --cache         Enable/disable the build cache
  --rebuild       Force a full rebuild
  --detect-cycles Enable/disable circular dependency detection
```

Sources: [bokehjs/package.json:35-39](), [bokehjs/make/main.ts:7-33]()

## Integration with Extensions

The build system also supports building Bokeh extensions with the same toolchain:

```mermaid
flowchart TD
    subgraph ExtensionBuild ["Extension Build Process"]
        direction TB
        BokehExt["bokeh.ext.json"] --> ExtConfig["Extension Configuration"]
        PackageJSON["package.json"] --> ExtDeps["Extension Dependencies"]
        TSConfig["tsconfig.json"] --> ExtTSCompiler["TypeScript Compiler"]
        
        ExtConfig --> ExtBuilder["Extension Builder"]
        ExtDeps --> ExtBuilder
        ExtTSCompiler --> ExtBuilder
        
        ExtBuilder --> ExtBuild["Extension Build"]
        ExtBuild --> ExtDist["dist/extension.js"]
        ExtBuild --> ExtMinDist["dist/extension.min.js"]
    end
```

Extensions use a simplified version of the main build process, with special handling for:
- Extension-specific configuration in `bokeh.ext.json`
- Dependency resolution between the extension and BokehJS
- Proper bundling and exports

Sources: [bokehjs/src/compiler/build.ts:226-458](), [src/bokeh/ext.py]()

## Conclusion

The Bokeh build system is a sophisticated, custom-built system that handles the full lifecycle of transforming source files into distributable JavaScript bundles. It integrates TypeScript compilation, CSS processing, module linking, and bundle generation into a cohesive workflow. The system is designed to be extensible, maintainable, and performant, supporting both development and production builds.

The modular architecture with task-based organization allows for flexibility and extensibility, while the custom linker provides fine-grained control over the bundling process that wouldn't be possible with off-the-shelf tools.

---

# Page: Compilation and Linking

# Compilation and Linking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bokehjs/make/main.ts](bokehjs/make/main.ts)
- [bokehjs/make/package.json](bokehjs/make/package.json)
- [bokehjs/make/paths.ts](bokehjs/make/paths.ts)
- [bokehjs/make/task.ts](bokehjs/make/task.ts)
- [bokehjs/make/tasks/_util.ts](bokehjs/make/tasks/_util.ts)
- [bokehjs/make/tasks/clean.ts](bokehjs/make/tasks/clean.ts)
- [bokehjs/make/tasks/compiler.ts](bokehjs/make/tasks/compiler.ts)
- [bokehjs/make/tasks/default.ts](bokehjs/make/tasks/default.ts)
- [bokehjs/make/tasks/examples.ts](bokehjs/make/tasks/examples.ts)
- [bokehjs/make/tasks/index.ts](bokehjs/make/tasks/index.ts)
- [bokehjs/make/tasks/lint.ts](bokehjs/make/tasks/lint.ts)
- [bokehjs/make/tasks/scripts.ts](bokehjs/make/tasks/scripts.ts)
- [bokehjs/make/tasks/styles.ts](bokehjs/make/tasks/styles.ts)
- [bokehjs/make/tasks/test.ts](bokehjs/make/tasks/test.ts)
- [bokehjs/make/tasks/watch.ts](bokehjs/make/tasks/watch.ts)
- [bokehjs/package-lock.json](bokehjs/package-lock.json)
- [bokehjs/package.json](bokehjs/package.json)
- [bokehjs/src/compiler/build.ts](bokehjs/src/compiler/build.ts)
- [bokehjs/src/compiler/compile.ts](bokehjs/src/compiler/compile.ts)
- [bokehjs/src/compiler/compiler.ts](bokehjs/src/compiler/compiler.ts)
- [bokehjs/src/compiler/linker.ts](bokehjs/src/compiler/linker.ts)
- [bokehjs/src/compiler/main.ts](bokehjs/src/compiler/main.ts)
- [bokehjs/src/compiler/package.json](bokehjs/src/compiler/package.json)
- [bokehjs/src/compiler/styles.ts](bokehjs/src/compiler/styles.ts)
- [bokehjs/src/compiler/transforms.ts](bokehjs/src/compiler/transforms.ts)
- [bokehjs/src/compiler/tsconfig.ext.json](bokehjs/src/compiler/tsconfig.ext.json)
- [bokehjs/src/lib/package.json](bokehjs/src/lib/package.json)
- [bokehjs/src/server/package.json](bokehjs/src/server/package.json)
- [bokehjs/test/baselines/linux/Bug__in_issue_#14422__doesn't_allow_to_correctly_export_image_with_Legend_annotation_with_scaling.blf](bokehjs/test/baselines/linux/Bug__in_issue_#14422__doesn't_allow_to_correctly_export_image_with_Legend_annotation_with_scaling.blf)
- [bokehjs/test/baselines/linux/Bug__in_issue_#14422__doesn't_allow_to_correctly_export_image_with_Legend_annotation_with_scaling.png](bokehjs/test/baselines/linux/Bug__in_issue_#14422__doesn't_allow_to_correctly_export_image_with_Legend_annotation_with_scaling.png)
- [bokehjs/test/devtools/baselines.ts](bokehjs/test/devtools/baselines.ts)
- [bokehjs/test/devtools/devtools.ts](bokehjs/test/devtools/devtools.ts)
- [bokehjs/test/devtools/index.js](bokehjs/test/devtools/index.js)
- [bokehjs/test/devtools/server.ts](bokehjs/test/devtools/server.ts)
- [bokehjs/test/devtools/server_home.html](bokehjs/test/devtools/server_home.html)
- [bokehjs/test/framework.ts](bokehjs/test/framework.ts)
- [bokehjs/test/globals.d.ts](bokehjs/test/globals.d.ts)
- [bokehjs/test/package.json](bokehjs/test/package.json)
- [docs/CHANGELOG](docs/CHANGELOG)
- [src/bokeh/_sri/3.6.0.json](src/bokeh/_sri/3.6.0.json)
- [src/bokeh/_sri/3.8.0.json](src/bokeh/_sri/3.8.0.json)

</details>



## Purpose and Scope

This document details the TypeScript compilation and module linking pipeline that transforms BokehJS source code into distributable JavaScript bundles. It covers the compilation process with custom AST transformations, module resolution across multiple bases, dependency graph construction, cycle detection, bundle assembly with preludes/postludes, and the caching system that enables incremental builds.

For information about LESS/CSS style compilation and GLSL shader processing, see [Asset Processing](#2.1.2). For broader build system orchestration and task management, see [Build System](#2.1).

---

## Compilation Pipeline Overview

The compilation and linking process transforms TypeScript source files through several stages to produce optimized, bundled JavaScript output.

**Pipeline Flow Diagram**

```mermaid
graph TB
    TSSource["TypeScript Source Files<br/>src/lib/**/*.ts"]
    CompileTS["compile_typescript()<br/>compiler.ts:118"]
    
    subgraph "AST Transformations"
        InsertClassName["insert_class_name()<br/>transforms.ts:86"]
        RelativizeModules["relativize_modules()<br/>transforms.ts:19"]
        RemoveUseStrict["remove_use_strict()<br/>transforms.ts:121"]
        FixESModule["fix_esmodule()<br/>transforms.ts"]
        RewriteDeps["rewrite_deps()<br/>transforms.ts:240"]
        WrapFunction["wrap_in_function()<br/>transforms.ts"]
    end
    
    CompiledModules["Compiled JS Modules<br/>build/js/lib/**/*.js"]
    
    Linker["Linker.link()<br/>linker.ts:328"]
    
    subgraph "Module Resolution"
        ResolveRelative["resolve_relative()<br/>linker.ts:612"]
        ResolveAbsolute["resolve_absolute()<br/>linker.ts:645"]
        BuildDepGraph["Build Dependency Graph<br/>linker.ts:362"]
    end
    
    DetectCycles["detect_cycles()<br/>graph.ts"]
    
    subgraph "Bundle Assembly"
        Artifacts["Generate Artifacts<br/>linker.ts:432"]
        Minify["Terser Minification<br/>linker.ts:449"]
        AssembleBundle["Bundle.assemble()<br/>linker.ts:105"]
    end
    
    Output["Output Bundles<br/>bokeh.js, bokeh.min.js<br/>bokeh.esm.js, etc."]
    
    TSSource --> CompileTS
    CompileTS --> InsertClassName
    InsertClassName --> RelativizeModules
    RelativizeModules --> RemoveUseStrict
    RemoveUseStrict --> FixESModule
    FixESModule --> RewriteDeps
    RewriteDeps --> WrapFunction
    WrapFunction --> CompiledModules
    
    CompiledModules --> Linker
    Linker --> ResolveRelative
    Linker --> ResolveAbsolute
    ResolveRelative --> BuildDepGraph
    ResolveAbsolute --> BuildDepGraph
    BuildDepGraph --> DetectCycles
    
    DetectCycles --> Artifacts
    Artifacts --> Minify
    Minify --> AssembleBundle
    AssembleBundle --> Output
```

**Sources:** [bokehjs/src/compiler/compiler.ts:1-203](), [bokehjs/src/compiler/linker.ts:1-906](), [bokehjs/src/compiler/transforms.ts:1-524](), [bokehjs/make/tasks/scripts.ts:102-168]()

---

## TypeScript Compilation

### Compilation Entry Point

The `compile_typescript` function in [bokehjs/src/compiler/compiler.ts:153-203]() serves as the main entry point for TypeScript compilation. It can be invoked in two modes:

1. **Standard compilation** with a `tsconfig.json` path
2. **Dynamic compilation** with an `inputs` callback that generates source files programmatically

```mermaid
graph TB
    Entry["compile_typescript(path, config?)<br/>compiler.ts:153"]
    
    subgraph "Configuration Loading"
        LoadTSConfig["read_tsconfig()<br/>compiler.ts:152"]
        ParseTSConfig["parse_tsconfig()<br/>compiler.ts:136"]
        MergePreconfigure["Merge preconfigure options<br/>compiler.ts:144"]
    end
    
    subgraph "File Discovery"
        StaticFiles["tsconfig.files<br/>Static file list"]
        InputsCallback["config.inputs(files)<br/>Dynamic generation"]
        GeneratedSources["Map<Path, string><br/>Generated sources"]
    end
    
    subgraph "Compilation"
        CompilerHost["compiler_host()<br/>compiler.ts:55"]
        Transformers["default_transformers()<br/>compiler.ts:85"]
        CompileFiles["compile_files()<br/>compiler.ts:118"]
        TSProgram["ts.createIncrementalProgram<br/>TypeScript API"]
    end
    
    Diagnostics["ts.Diagnostic[]<br/>Errors and warnings"]
    Success["Compilation Success"]
    
    Entry --> LoadTSConfig
    LoadTSConfig --> ParseTSConfig
    ParseTSConfig --> MergePreconfigure
    
    MergePreconfigure --> StaticFiles
    MergePreconfigure --> InputsCallback
    InputsCallback --> GeneratedSources
    
    StaticFiles --> CompilerHost
    GeneratedSources --> CompilerHost
    
    CompilerHost --> Transformers
    Transformers --> CompileFiles
    CompileFiles --> TSProgram
    
    TSProgram --> Diagnostics
    TSProgram --> Success
```

**Sources:** [bokehjs/src/compiler/compiler.ts:55-203](), [bokehjs/make/tasks/scripts.ts:82-84]()

### Compiler Host Implementation

The custom `compiler_host` [bokehjs/src/compiler/compiler.ts:55-83]() extends TypeScript's default compiler host to support:

- **In-memory source files**: The `inputs` map provides source code without filesystem access
- **Custom library location**: The `tslib_dir` parameter overrides TypeScript's lib location
- **Version tracking**: Source files include content hashes for incremental compilation

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `fileExists` | Check file availability | Checks `inputs` map first, then delegates to default host |
| `readFile` | Read file content | Returns from `inputs` map or filesystem via default host |
| `getSourceFile` | Parse TypeScript AST | Creates `ts.SourceFile` with content hash as version |
| `getDefaultLibLocation` | Locate TypeScript libs | Returns custom `tslib_dir` if provided |

**Sources:** [bokehjs/src/compiler/compiler.ts:55-83]()

### Compilation Options

Standard TypeScript compiler options are loaded from `tsconfig.json` with these key settings:

```
noImplicitAny: true
strictNullChecks: true
module: "esnext"
target: "ES2020"
declaration: true
sourceMap: true
experimentalDecorators: true
```

**Sources:** [bokehjs/src/compiler/tsconfig.ext.json:1-30]()

---

## AST Transformations

TypeScript's transformer API is used to apply custom transformations during compilation. The `default_transformers` function [bokehjs/src/compiler/compiler.ts:85-116]() registers transformers that run in specific phases:

### Transformation Phases

```mermaid
graph LR
    subgraph "Before Type Checking"
        InsertCN["insert_class_name"]
    end
    
    subgraph "After Type Checking<br/>(before emit)"
        RelMod["relativize_modules"]
    end
    
    subgraph "After Declaration Emit"
        RelModDTS["relativize_modules<br/>(for .d.ts)"]
    end
    
    TSSource["TypeScript AST"] --> InsertCN
    InsertCN --> TypeCheck["Type Checking"]
    TypeCheck --> RelMod
    RelMod --> JSEmit["JavaScript Emit"]
    JSEmit --> RelModDTS
    RelModDTS --> Output["Output .js & .d.ts"]
```

**Sources:** [bokehjs/src/compiler/compiler.ts:85-116]()

### insert_class_name

The `insert_class_name` transformer [bokehjs/src/compiler/transforms.ts:86-119]() adds a static `__name__` property to all named class declarations. This enables runtime introspection of class names even after minification.

**Before transformation:**
```typescript
class MyModel extends HasProps {
  // ...
}
```

**After transformation:**
```typescript
class MyModel extends HasProps {
  static __name__ = "MyModel"
  // ...
}
```

This transformer visits each class declaration node and checks if it already has a `__name__` property. If not, it creates a static property declaration with the class name as a string literal.

**Sources:** [bokehjs/src/compiler/transforms.ts:86-119]()

### relativize_modules

The `relativize_modules` transformer [bokehjs/src/compiler/transforms.ts:19-80]() converts absolute module specifiers to relative paths when the target module exists in the source tree. This enables proper module resolution in the bundled output.

**Transformation logic:**
- Checks all import/export declarations, require calls, and dynamic imports
- For non-relative module paths, tests if a file exists in the base directory
- Converts absolute paths to relative using `relative(dirname(file), module_file)`
- Ensures relative paths start with `./` or `../`

**Example:**
```typescript
// Before: import {Model} from "models/model"
// After:  import {Model} from "./models/model"
```

**Sources:** [bokehjs/src/compiler/transforms.ts:19-80](), [bokehjs/src/compiler/compiler.ts:96-112]()

### Linker-Specific Transformations

When modules are processed by the `Linker`, additional transformations are applied [bokehjs/src/compiler/linker.ts:381-408]():

| Transformer | Purpose | Location |
|-------------|---------|----------|
| `remove_use_strict` | Removes `"use strict"` directives | [transforms.ts:121-137]() |
| `fix_esmodule` | Normalizes ES module flags | [transforms.ts]() |
| `remove_void0` | Replaces `void 0` with `undefined` | [transforms.ts]() |
| `fix_esexports` | Fixes CommonJS export patterns | [transforms.ts]() |
| `fix_regl` | Patches regl library compatibility | [transforms.ts]() |
| `rewrite_deps` | Rewrites module IDs to numeric/hash IDs | [transforms.ts:240-282]() |
| `wrap_in_function` | Wraps module in function scope | [transforms.ts]() |

**Sources:** [bokehjs/src/compiler/linker.ts:381-408](), [bokehjs/src/compiler/transforms.ts:121-524]()

### rewrite_deps Transformer

The `rewrite_deps` transformer [bokehjs/src/compiler/transforms.ts:240-282]() is critical for module bundling. It replaces string-based module specifiers with numeric or hash-based IDs:

**Before:**
```javascript
const module_1 = require("./models/model");
```

**After:**
```javascript
const module_1 = require(42); // or require("abc123def45")
```

This transformer:
1. Identifies all `require()` calls and dynamic `import()` expressions
2. Looks up the module ID from the dependency map
3. Replaces the string literal with a numeric literal (for main bundles) or string literal containing a hash (for plugin bundles)

**Sources:** [bokehjs/src/compiler/transforms.ts:240-282]()

---

## Module Resolution

The `Linker` class [bokehjs/src/compiler/linker.ts:249-906]() implements a sophisticated module resolution system that handles both local and external modules.

### Linker Configuration

```typescript
// From bokehjs/make/tasks/scripts.ts:106-120
const linker = new Linker({
  entries: [bokehjs.main, gl.main, api.main, widgets.main, tables.main, mathjax.main],
  bases: [paths.build_dir.lib, "./node_modules"],
  cache: join(paths.build_dir.js, "bokeh.json"),
  target: "ES2020",
  exports: ["tslib"],
  detect_cycles: true,
  overrides: {
    "mathjax-full/js/components/version.js": "/* custom content */"
  }
})
```

**Sources:** [bokehjs/make/tasks/scripts.ts:106-120](), [bokehjs/src/compiler/linker.ts:269-318]()

### Resolution Bases

The linker resolves modules by searching multiple base directories in order:

```mermaid
graph TB
    ModulePath["Module Path<br/>'@bokehjs/models/model'"]
    
    subgraph "Base Directories"
        Base1["build/js/lib"]
        Base2["node_modules"]
    end
    
    subgraph "Resolution Strategies"
        RelativeResolve["resolve_relative()<br/>linker.ts:612"]
        AbsoluteResolve["resolve_absolute()<br/>linker.ts:645"]
    end
    
    subgraph "File Resolution"
        ExactFile["Exact file match<br/>path"]
        JSFile["Add .js extension<br/>path.js"]
        JSONFile["Add .json extension<br/>path.json"]
        IndexJS["Directory index<br/>path/index.js"]
        PackageMain["package.json main<br/>pkg.main"]
    end
    
    ModuleInfo["ModuleInfo{<br/>file: Path,<br/>base: Path,<br/>type: 'js'|'json',<br/>dependencies: Map<br/>}"]
    
    ModulePath --> RelativeResolve
    ModulePath --> AbsoluteResolve
    
    AbsoluteResolve --> Base1
    AbsoluteResolve --> Base2
    
    Base1 --> ExactFile
    Base2 --> ExactFile
    
    ExactFile --> JSFile
    JSFile --> JSONFile
    JSONFile --> IndexJS
    IndexJS --> PackageMain
    
    PackageMain --> ModuleInfo
```

**Sources:** [bokehjs/src/compiler/linker.ts:612-688]()

### Module Types

The linker recognizes different module types [bokehjs/src/compiler/linker.ts:32]():

| Type | Description | Handling |
|------|-------------|----------|
| `"js"` | JavaScript/TypeScript modules | AST parsed, transformed, bundled |
| `"json"` | JSON data files | Wrapped in CommonJS export |
| `"json5"` | JSON5 data files | Parsed and wrapped |
| `"yaml"` | YAML data files | Parsed and wrapped |
| `"css"` | CSS modules | Stringified and exported |

**Sources:** [bokehjs/src/compiler/linker.ts:32]()

### External Module Handling

The linker tracks external modules that should not be bundled [bokehjs/src/compiler/linker.ts:320-326]():

```typescript
is_external(dep: string): boolean {
  return this.external_modules.has(dep) || 
         this.external_regex.some((re) => re.test(dep))
}
```

External modules are:
- Listed in `externals` option (strings or regexes)
- Node.js built-ins when `builtins: true`
- Marked in the dependency map as requiring external `require()`

**Sources:** [bokehjs/src/compiler/linker.ts:320-326](), [bokehjs/src/compiler/linker.ts:273-291]()

---

## Dependency Graph Construction

### ModuleInfo Structure

Each resolved module is represented by a `ModuleInfo` object [bokehjs/src/compiler/linker.ts:34-52]():

```typescript
type ModuleInfo = {
  file: Path                           // Absolute file path
  base: Path                           // Base directory
  base_path: Path                      // Relative path from base
  canonical?: string                   // Canonical module name
  resolution: "ESM" | "CJS"            // Module format
  id: number | string                  // Numeric or hash ID
  hash: string                         // Content hash
  changed: boolean                     // Changed since cache
  type: "js" | "json" | "json5" | ...  // Module type
  source: string                       // Source code
  ast?: ts.SourceFile                  // Parsed AST
  dependency_paths: Map<string, Path>  // Import specifier → file path
  dependency_map: Map<string, number>  // Import specifier → module ID
  dependencies: Map<string, ModuleInfo> // Import specifier → ModuleInfo
  exported: Exports[]                  // Export declarations
  externals: Set<string>               // External dependencies
  shims: Set<string>                   // Shimmed dependencies
}
```

**Sources:** [bokehjs/src/compiler/linker.ts:34-52]()

### Graph Building Process

```mermaid
graph TB
    Entries["Entry Modules<br/>bokehjs.main, gl.main, etc."]
    
    subgraph "Resolve Phase"
        ResolveEntry["resolve(entries)<br/>linker.ts:689"]
        CollectDeps["collect_deps(ast)<br/>transforms.ts:442"]
        ResolveRecursive["Recursive resolution<br/>linker.ts:728"]
    end
    
    subgraph "Module Processing"
        ParseAST["Parse TypeScript AST<br/>parse_module() linker.ts:871"]
        ExtractImports["Extract import/require<br/>transforms.ts:442-474"]
        ResolveImport["Resolve each import<br/>linker.ts:612-688"]
    end
    
    subgraph "Graph Structure"
        MainModules["Main Module Set<br/>reachable(main) linker.ts:758"]
        PluginModules["Plugin Module Sets<br/>reachable(plugin) per plugin"]
        AllModules["All Modules<br/>main + plugins"]
    end
    
    AssignIDs["Assign Module IDs<br/>linker.ts:350-354"]
    
    Entries --> ResolveEntry
    ResolveEntry --> CollectDeps
    CollectDeps --> ResolveRecursive
    
    ResolveRecursive --> ParseAST
    ParseAST --> ExtractImports
    ExtractImports --> ResolveImport
    ResolveImport --> ResolveRecursive
    
    ResolveRecursive --> MainModules
    ResolveRecursive --> PluginModules
    
    MainModules --> AllModules
    PluginModules --> AllModules
    AllModules --> AssignIDs
```

**Sources:** [bokehjs/src/compiler/linker.ts:328-379](), [bokehjs/src/compiler/linker.ts:689-757](), [bokehjs/src/compiler/transforms.ts:442-474]()

### Dependency Collection

The `collect_deps` function [bokehjs/src/compiler/transforms.ts:442-474]() walks the AST to find all module dependencies:

**Import forms recognized:**
- `import {x} from "module"`
- `export {x} from "module"`
- `require("module")`
- `import("module")` (dynamic)
- `import type {...} from "module"` (ignored)

Each dependency is resolved to a file path, then to a `ModuleInfo` object, building the complete dependency graph.

**Sources:** [bokehjs/src/compiler/transforms.ts:442-474]()

### Reachability Analysis

The `reachable` method [bokehjs/src/compiler/linker.ts:758-790]() performs a depth-first traversal to find all modules transitively reachable from an entry point, optionally excluding modules that match a predicate:

```typescript
protected reachable(module: ModuleInfo, is_excluded?: (module: ModuleInfo) => boolean): ModuleInfo[] {
  const visited = new Set<ModuleInfo>()
  const pending = [module]
  
  while (pending.length > 0) {
    const module = pending.pop()!
    if (visited.has(module) || (is_excluded?.(module) ?? false))
      continue
    visited.add(module)
    pending.push(...module.dependencies.values())
  }
  
  return [...visited]
}
```

**Sources:** [bokehjs/src/compiler/linker.ts:758-790]()

---

## Cycle Detection

### Cycle Detection Algorithm

When `detect_cycles` is enabled [bokehjs/src/compiler/linker.ts:356-378](), the linker checks for circular dependencies using Tarjan's strongly connected components algorithm:

```mermaid
graph TB
    AllModules["All Modules<br/>with IDs assigned"]
    
    subgraph "Filter Internal Modules"
        FilterInternal["Filter modules with<br/>canonical names"]
        BuildGraph["Build adjacency graph<br/>Map<ModuleInfo, ModuleInfo[]>"]
    end
    
    subgraph "Cycle Detection"
        Tarjan["detect_cycles(graph)<br/>graph.ts"]
        SCC["Find Strongly Connected<br/>Components"]
        FilterCycles["Filter cycles > 1 node"]
    end
    
    Report["Report Cycles<br/>with module paths"]
    SetFailure["status = false"]
    
    AllModules --> FilterInternal
    FilterInternal --> BuildGraph
    BuildGraph --> Tarjan
    Tarjan --> SCC
    SCC --> FilterCycles
    FilterCycles --> Report
    Report --> SetFailure
```

Example cycle output:
```
✗ cycle detected:
├─ @bokehjs/models/selections/interaction_policy
├─ @bokehjs/models/tools/edit/edit_tool
├─ @bokehjs/models/tools/edit/poly_edit_tool
└─ @bokehjs/models/selections/interaction_policy
```

**Sources:** [bokehjs/src/compiler/linker.ts:356-378](), [bokehjs/src/compiler/graph.ts]()

---

## Bundle Assembly

### Bundle Structure

The `Bundle` class [bokehjs/src/compiler/linker.ts:98-201]() represents a collection of modules to be assembled into a single JavaScript file:

```typescript
class Bundle {
  constructor(
    readonly entry: ModuleInfo,
    readonly artifacts: ModuleArtifact[],
    readonly builtins: boolean,
    readonly bases: Bundle[] = []
  ) {}
}
```

**Bundle types:**
- **Main bundle**: Contains all BokehJS core modules
- **Plugin bundles**: Contain extension modules, reference main bundle as base

**Sources:** [bokehjs/src/compiler/linker.ts:98-201]()

### Assembly Formats

The `assemble` method [bokehjs/src/compiler/linker.ts:105-171]() produces different output formats:

| Format | Assembly Type | Module Wrapper | Use Case |
|--------|---------------|----------------|----------|
| Main | Dense | `[module0, module1, ...]` | Core library bundle |
| Plugin | Sparse | `{id0: module0, id1: module1}` | Extensions |

**Dense assembly** (main bundle):
```javascript
(function(modules, entry, aliases, externals) {
  // runtime prelude
})(
  [
    function(require, module, exports) { /* module 0 */ },
    function(require, module, exports) { /* module 1 */ },
    // ...
  ],
  0, // entry ID
  {}, // aliases
  {} // externals
)
```

**Sparse assembly** (plugin bundle):
```javascript
(function(modules, entry, aliases, externals) {
  // plugin prelude
})(
  {
    "abc123def45": function(require, module, exports) { /* module */ },
    // ...
  },
  "abc123def45", // entry ID
  {}, // aliases
  {} // externals
)
```

**Sources:** [bokehjs/src/compiler/linker.ts:105-171]()

### Prelude and Postlude

Assembly includes runtime code that implements the module system:

**Prelude** [bokehjs/src/compiler/prelude.ts]():
- Implements `require()` function
- Manages module cache
- Handles module execution
- Resolves aliases and externals

**Postlude** [bokehjs/src/compiler/prelude.ts]():
- Exports entry module
- Sets up global `Bokeh` object
- Registers plugins (for plugin bundles)

Different preludes exist for different output formats:
- `prelude()` - Standard UMD bundle
- `prelude_esm()` - ES module bundle
- `plugin_prelude()` - Plugin bundle

**Sources:** [bokehjs/src/compiler/linker.ts:128-138]()

### Artifact Generation

The artifact generation process [bokehjs/src/compiler/linker.ts:432-458]() transforms each module:

```mermaid
graph TB
    ModuleInfo["ModuleInfo with<br/>dependencies resolved"]
    
    CheckCache["Check cache<br/>module.changed?"]
    
    subgraph "Transform & Print"
        ApplyTransforms["Apply transformers<br/>linker.ts:412"]
        PrintAST["print_es(ast)<br/>transforms.ts:515"]
        RemoveSourceMap["Remove source map comments"]
    end
    
    subgraph "Minification"
        TerserMinify["terser.minify()<br/>linker.ts:449"]
        ECMATarget["ECMA target selection<br/>ES2022/2020/2017/2015"]
    end
    
    ModuleCode["ModuleCode{<br/>source,<br/>map,<br/>min_source,<br/>min_map<br/>}"]
    
    ModuleArtifact["ModuleArtifact{<br/>module: ModuleInfo,<br/>code: ModuleCode<br/>}"]
    
    ModuleInfo --> CheckCache
    
    CheckCache -->|changed| ApplyTransforms
    CheckCache -->|unchanged| CachedCode["Use cached code"]
    
    ApplyTransforms --> PrintAST
    PrintAST --> RemoveSourceMap
    RemoveSourceMap --> TerserMinify
    TerserMinify --> ECMATarget
    ECMATarget --> ModuleCode
    
    CachedCode --> ModuleCode
    
    ModuleCode --> ModuleArtifact
```

**Sources:** [bokehjs/src/compiler/linker.ts:432-458]()

### Minification

Terser is used for minification when enabled [bokehjs/src/compiler/linker.ts:440-450]():

```typescript
const ecma = (() => {
  switch (this.target) {
    case "ES2022": return 2020 // TODO: 2022
    case "ES2020": return 2020
    case "ES2017": return 2017
    case "ES2015": return 5
  }
})()
const minified = await minify(module, source, ecma)
```

Terser configuration:
- Preserves function names (`keep_fnames: true`)
- Optimizes for browser target
- Generates source maps
- Applies target-specific transformations

**Sources:** [bokehjs/src/compiler/linker.ts:440-450]()

---

## Caching System

### Cache Structure

The linker maintains a persistent cache [bokehjs/src/compiler/linker.ts:480-550]() to avoid recompiling unchanged modules:

```typescript
type CacheEntry = {
  module: {
    file: Path
    base_path: Path
    canonical?: string
    id: number | string
    hash: string
    type: ModuleType
    dependency_map: [string, number][]
    dependency_paths: [string, Path][]
    externals: string[]
    shims: string[]
  }
  code: ModuleCode
}

type Cache = {
  version: number
  artifacts: CacheEntry[]
}
```

**Sources:** [bokehjs/src/compiler/linker.ts:480-550]()

### Cache Operations

**Loading cache** [bokehjs/src/compiler/linker.ts:480-520]():
1. Read cache file as JSON
2. Verify cache version matches current version
3. Reconstruct `ModuleInfo` objects
4. Rebuild inter-module references

**Storing cache** [bokehjs/src/compiler/linker.ts:522-550]():
1. Serialize all `ModuleArtifact` objects
2. Convert maps to arrays for JSON serialization
3. Write to cache file

**Cache invalidation:**
- Content hash comparison for each module
- Dependency changes (different module IDs)
- Cache version mismatch

**Sources:** [bokehjs/src/compiler/linker.ts:480-550]()

### Content Hashing

Each module's content is hashed [bokehjs/src/compiler/linker.ts:22]():

```typescript
const cache_version = 4
```

The cache version is incremented when the cache format changes, forcing a full rebuild. Individual modules use content hashing to detect changes:

```typescript
hash: string  // SHA-256 hash of source code
changed: boolean  // True if hash differs from cache
```

**Sources:** [bokehjs/src/compiler/linker.ts:22]()

---

## Output Formats

### Multiple Bundle Variants

The build task generates multiple output formats [bokehjs/make/tasks/scripts.ts:140-163]():

| Variant | Format | Minified | File Pattern |
|---------|--------|----------|--------------|
| CommonJS | UMD | No | `bokeh.js` |
| CommonJS | UMD | Yes | `bokeh.min.js` |
| ES Module | ESM | No | `bokeh.esm.js` |
| ES Module | ESM | Yes | `bokeh.esm.min.js` |

Each package (bokeh, bokeh-gl, bokeh-api, bokeh-widgets, bokeh-tables, bokeh-mathjax) is built in all four variants.

**Sources:** [bokehjs/make/tasks/scripts.ts:140-163]()

### Artifact Writing

The `Artifact` class [bokehjs/src/compiler/linker.ts:203-228]() handles writing bundles to disk:

```typescript
write(path: string): void {
  const dir = dirname(path)
  const name = basename(path, ".js")
  write(path, this.full_source(`${name}.js.map`))
  if (this.sourcemap != null) {
    write(join(dir, `${name}.js.map`), JSON.stringify(this.sourcemap))
  }
}
```

Output includes:
- JavaScript bundle with source map comment
- Separate `.js.map` source map file
- Module alias map in bundle header

**Sources:** [bokehjs/src/compiler/linker.ts:203-228]()

---

## Extension Building

### Extension Compilation

The `build` function in [bokehjs/src/compiler/build.ts:232-426]() orchestrates extension building:

```mermaid
graph TB
    ExtDir["Extension Directory<br/>bokeh.ext.json"]
    
    subgraph "Setup"
        CheckPackage["Check package.json"]
        CheckTSConfig["Check/load tsconfig.json"]
        NPMInstall["npm install if needed<br/>build.ts:276-284"]
    end
    
    subgraph "Style Compilation"
        CollectStyles["Collect .less/.css<br/>from styles/"]
        CompileStyles["compile_styles()<br/>styles.ts:20"]
        WrapCSS["wrap_css_modules()<br/>styles.ts:39"]
    end
    
    subgraph "TypeScript Compilation"
        CompileTS["compile_files()<br/>compiler.ts:118"]
        Transform["Apply transformers<br/>insert_class_name, etc."]
    end
    
    subgraph "Linking"
        CreateLinker["new Linker({<br/>entries: [dist/lib/index.js],<br/>plugin: true<br/>})"]
        LinkModules["linker.link()"]
        AssemblePlugin["Assemble plugin bundle"]
    end
    
    Output["dist/extension.js"]
    
    ExtDir --> CheckPackage
    CheckPackage --> CheckTSConfig
    CheckTSConfig --> NPMInstall
    
    NPMInstall --> CollectStyles
    CollectStyles --> CompileStyles
    CompileStyles --> WrapCSS
    
    WrapCSS --> CompileTS
    CompileTS --> Transform
    
    Transform --> CreateLinker
    CreateLinker --> LinkModules
    LinkModules --> AssemblePlugin
    
    AssemblePlugin --> Output
```

**Key differences for extensions:**
- `plugin: true` in linker config uses hash-based module IDs
- `excluded: (dep) => dep.startsWith("@bokehjs/")` excludes BokehJS core
- Extensions reference the main bundle as a base

**Sources:** [bokehjs/src/compiler/build.ts:232-426]()

### Extension Module Resolution

Extensions can import from BokehJS core [bokehjs/src/compiler/build.ts:311-317]():

```typescript
const preconfigure: ts.CompilerOptions = {
  paths: {
    "@bokehjs/*": [
      join(bokehjs_dir, "js/lib/*"),
    ],
  },
}
```

The TypeScript compiler resolves `@bokehjs/*` imports, but the linker marks them as external, generating `require("@bokehjs/...")` calls that are satisfied by the main bundle at runtime.

**Sources:** [bokehjs/src/compiler/build.ts:311-317]()

---

## Summary

The compilation and linking system transforms TypeScript source code through a multi-stage pipeline:

1. **TypeScript compilation** with custom compiler host and AST transformers
2. **Module resolution** across multiple base directories with fallback strategies
3. **Dependency graph construction** with cycle detection
4. **Bundle assembly** with preludes, postludes, and multiple output formats
5. **Minification** with Terser and source map generation
6. **Caching** based on content hashing for incremental builds

The `Linker` class [bokehjs/src/compiler/linker.ts:249-906]() is the central orchestrator, coordinating all phases and maintaining the module graph. The system supports both main bundles (for the core library) and plugin bundles (for extensions), with different assembly strategies optimized for each use case.

**Sources:** [bokehjs/src/compiler/compiler.ts:1-203](), [bokehjs/src/compiler/linker.ts:1-906](), [bokehjs/src/compiler/transforms.ts:1-524](), [bokehjs/make/tasks/scripts.ts:1-173](), [bokehjs/src/compiler/build.ts:1-426]()

---

# Page: Asset Processing

# Asset Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bokehjs/make/main.ts](bokehjs/make/main.ts)
- [bokehjs/make/package.json](bokehjs/make/package.json)
- [bokehjs/make/paths.ts](bokehjs/make/paths.ts)
- [bokehjs/make/task.ts](bokehjs/make/task.ts)
- [bokehjs/make/tasks/_util.ts](bokehjs/make/tasks/_util.ts)
- [bokehjs/make/tasks/clean.ts](bokehjs/make/tasks/clean.ts)
- [bokehjs/make/tasks/compiler.ts](bokehjs/make/tasks/compiler.ts)
- [bokehjs/make/tasks/default.ts](bokehjs/make/tasks/default.ts)
- [bokehjs/make/tasks/examples.ts](bokehjs/make/tasks/examples.ts)
- [bokehjs/make/tasks/index.ts](bokehjs/make/tasks/index.ts)
- [bokehjs/make/tasks/lint.ts](bokehjs/make/tasks/lint.ts)
- [bokehjs/make/tasks/scripts.ts](bokehjs/make/tasks/scripts.ts)
- [bokehjs/make/tasks/styles.ts](bokehjs/make/tasks/styles.ts)
- [bokehjs/make/tasks/test.ts](bokehjs/make/tasks/test.ts)
- [bokehjs/make/tasks/watch.ts](bokehjs/make/tasks/watch.ts)
- [bokehjs/package-lock.json](bokehjs/package-lock.json)
- [bokehjs/package.json](bokehjs/package.json)
- [bokehjs/src/compiler/build.ts](bokehjs/src/compiler/build.ts)
- [bokehjs/src/compiler/compile.ts](bokehjs/src/compiler/compile.ts)
- [bokehjs/src/compiler/compiler.ts](bokehjs/src/compiler/compiler.ts)
- [bokehjs/src/compiler/linker.ts](bokehjs/src/compiler/linker.ts)
- [bokehjs/src/compiler/main.ts](bokehjs/src/compiler/main.ts)
- [bokehjs/src/compiler/package.json](bokehjs/src/compiler/package.json)
- [bokehjs/src/compiler/styles.ts](bokehjs/src/compiler/styles.ts)
- [bokehjs/src/compiler/transforms.ts](bokehjs/src/compiler/transforms.ts)
- [bokehjs/src/compiler/tsconfig.ext.json](bokehjs/src/compiler/tsconfig.ext.json)
- [bokehjs/src/less/logo.less](bokehjs/src/less/logo.less)
- [bokehjs/src/lib/package.json](bokehjs/src/lib/package.json)
- [bokehjs/src/server/package.json](bokehjs/src/server/package.json)
- [bokehjs/test/baselines/linux/Bug__in_issue_#14422__doesn't_allow_to_correctly_export_image_with_Legend_annotation_with_scaling.blf](bokehjs/test/baselines/linux/Bug__in_issue_#14422__doesn't_allow_to_correctly_export_image_with_Legend_annotation_with_scaling.blf)
- [bokehjs/test/baselines/linux/Bug__in_issue_#14422__doesn't_allow_to_correctly_export_image_with_Legend_annotation_with_scaling.png](bokehjs/test/baselines/linux/Bug__in_issue_#14422__doesn't_allow_to_correctly_export_image_with_Legend_annotation_with_scaling.png)
- [bokehjs/test/devtools/baselines.ts](bokehjs/test/devtools/baselines.ts)
- [bokehjs/test/devtools/devtools.ts](bokehjs/test/devtools/devtools.ts)
- [bokehjs/test/devtools/index.js](bokehjs/test/devtools/index.js)
- [bokehjs/test/devtools/server.ts](bokehjs/test/devtools/server.ts)
- [bokehjs/test/devtools/server_home.html](bokehjs/test/devtools/server_home.html)
- [bokehjs/test/framework.ts](bokehjs/test/framework.ts)
- [bokehjs/test/globals.d.ts](bokehjs/test/globals.d.ts)
- [bokehjs/test/package.json](bokehjs/test/package.json)
- [docs/CHANGELOG](docs/CHANGELOG)
- [src/bokeh/_sri/3.6.0.json](src/bokeh/_sri/3.6.0.json)
- [src/bokeh/_sri/3.8.0.json](src/bokeh/_sri/3.8.0.json)

</details>



## Purpose and Scope

This document describes how non-TypeScript assets—LESS stylesheets, GLSL shaders, and Nearley grammars—are compiled and integrated into the BokehJS build system. These assets are processed into JavaScript modules that can be imported by the TypeScript codebase.

For information about TypeScript compilation and module linking, see [Compilation and Linking](#2.1.1). For the overall build system architecture, see [Build System](#2.1).

---

## Asset Types Overview

BokehJS processes three categories of non-TypeScript assets during the build:

| Asset Type | Source Extensions | Output Format | Purpose |
|------------|------------------|---------------|----------|
| Stylesheets | `.less`, `.css` | JavaScript modules with CSS strings | UI styling and class name exports |
| GLSL Shaders | `.vert`, `.frag` | JavaScript modules with shader strings | WebGL rendering programs |
| Grammars | `.ne` | JavaScript modules with parser logic | Expression parsing (Nearley) |

Each asset type undergoes a specific compilation or wrapping process before being integrated into the module graph.

**Sources:**
- [bokehjs/make/tasks/scripts.ts:29-80]()
- [bokehjs/src/compiler/styles.ts:9-91]()

---

## LESS/CSS Compilation Pipeline

### Collection and Compilation

The style compilation process begins with `collect_styles`, which scans the styles directory for `.less` and `.css` files, excluding files that start with underscore (partial/mixin files).

```mermaid
graph TB
    ScanDir["scan(styles_dir, ['.less', '.css'])"]
    Filter["Filter: exclude files starting with '_'"]
    CompileEach["For each style file"]
    LessRender["lesscss.render(style, {filename, compress})"]
    WriteCSS["write(dst, css)"]
    
    ScanDir --> Filter
    Filter --> CompileEach
    CompileEach --> LessRender
    LessRender --> WriteCSS
    
    style CompileEach fill:#f9f9f9
    style LessRender fill:#f9f9f9
```

The `compile_styles` function processes each stylesheet:
1. Reads the source file content
2. Invokes `lesscss.render()` with the filename context
3. Writes the compiled CSS to the output directory
4. Reports compilation errors if any occur

**Sources:**
- [bokehjs/src/compiler/styles.ts:9-37]()

### CSS Module Wrapping

After compilation, CSS files are wrapped into JavaScript and TypeScript modules through `wrap_css_modules`. This process extracts CSS class names and generates importable module exports.

```mermaid
graph LR
    subgraph "Input"
        CSS["Compiled CSS file<br/>build/css/*.css"]
    end
    
    subgraph "Processing"
        Parse["CSS.parse(css_in)"]
        Extract["Extract .bk-* classes"]
        Generate["Generate exports"]
    end
    
    subgraph "Outputs"
        JS["JS module<br/>lib/*.css.js"]
        DTS["Type definitions<br/>lib/*.css.d.ts"]
        DTSInt["Internal types<br/>dts/*.css.d.ts"]
    end
    
    CSS --> Parse
    Parse --> Extract
    Extract --> Generate
    Generate --> JS
    Generate --> DTS
    Generate --> DTSInt
```

The wrapping process:
1. Parses CSS using the `css` package to generate an AST
2. Traverses rule selectors to find class names matching `.bk-*` pattern
3. Generates JavaScript exports for each class (e.g., `export const my_class = "bk-my-class"`)
4. Exports the compressed CSS string as the default export
5. Creates corresponding TypeScript type definition files

**Example output for a CSS file with `.bk-toolbar` and `.bk-button` classes:**

```javascript
// styles/toolbar.css.js
export const toolbar = "bk-toolbar"
export const button = "bk-button"
export default `.bk-toolbar{...}.bk-button{...}`
```

**Sources:**
- [bokehjs/src/compiler/styles.ts:39-91]()
- [bokehjs/make/tasks/scripts.ts:29-36]()

### Build Task Integration

The `styles:compile` task orchestrates the compilation, and `scripts:styles` handles the wrapping:

```mermaid
graph TB
    StylesCompile["Task: styles:compile"]
    CollectStyles["collect_styles(less_dir)"]
    CompileStyles["compile_styles(styles, less_dir, css_dir)"]
    
    ScriptsStyles["Task: scripts:styles"]
    WrapModules["wrap_css_modules(css_dir, js_dir, dts_dir, dts_internal_dir)"]
    
    StylesCompile --> CollectStyles
    CollectStyles --> CompileStyles
    
    ScriptsStyles -.depends on.-> StylesCompile
    ScriptsStyles --> WrapModules
```

**Sources:**
- [bokehjs/make/tasks/styles.ts:5-12]()
- [bokehjs/make/tasks/scripts.ts:29-36]()

---

## GLSL Shader Processing

GLSL shader files (`.vert` for vertex shaders, `.frag` for fragment shaders) are wrapped into JavaScript modules without any compilation. The shaders are used as-is by the WebGL rendering backend.

### Wrapping Process

The `scripts:glsl` task scans for shader files and wraps them:

```mermaid
graph TB
    Scan["scan(lib_base, ['.vert', '.frag'])"]
    ReadShader["read(glsl_path)"]
    GenerateJS["Generate JS module:<br/>export default shader string"]
    GenerateDTS["Generate .d.ts:<br/>declare const shader: string"]
    WriteJS["write(js_path, js_content)"]
    WriteDTS["write(dts_path, dts_content)"]
    
    Scan --> ReadShader
    ReadShader --> GenerateJS
    ReadShader --> GenerateDTS
    GenerateJS --> WriteJS
    GenerateDTS --> WriteDTS
```

**Generated module structure:**

```javascript
// From markers.vert → markers.vert.js
const shader = `
attribute vec2 a_position;
// ... shader code ...
`;
export default shader;
```

The corresponding TypeScript definition:
```typescript
// markers.vert.d.ts
declare const shader: string;
export default shader;
```

This allows TypeScript code to import shaders as strings:
```typescript
import vertex_shader from "./shaders/markers.vert"
import fragment_shader from "./shaders/markers.frag"
```

**Sources:**
- [bokehjs/make/tasks/scripts.ts:59-80]()

---

## Nearley Grammar Compilation

Nearley grammars (`.ne` files) define parsing rules for expression languages. These are compiled using the `nearleyc` command-line tool into JavaScript parser modules.

### Grammar Compilation Flow

```mermaid
graph LR
    subgraph "Input"
        Grammar[".ne grammar file<br/>src/grammar/*.ne"]
    end
    
    subgraph "Compilation"
        Nearleyc["npx nearleyc<br/>External tool"]
        SpawnSync["cp.spawnSync()"]
    end
    
    subgraph "Output"
        Parser["Parser module<br/>lib/*.js"]
    end
    
    Grammar --> SpawnSync
    SpawnSync --> Nearleyc
    Nearleyc --> Parser
```

The `scripts:grammar` task:
1. Scans for `.ne` files in the grammar source directory
2. For each grammar file, creates an output path in the build directory
3. Executes `npx nearleyc` via `child_process.spawnSync`
4. Checks the exit status and reports errors if compilation fails

**Platform handling:** The task explicitly handles Windows platform by using `npx.cmd` instead of `npx`.

**Sources:**
- [bokehjs/make/tasks/scripts.ts:38-57]()

---

## Build Pipeline Integration

All asset processing tasks are dependencies of the main compilation pipeline:

```mermaid
graph TB
    ScriptsCompile["Task: scripts:compile"]
    
    ScriptsStyles["scripts:styles<br/>(CSS wrapping)"]
    ScriptsGLSL["scripts:glsl<br/>(Shader wrapping)"]
    ScriptsGrammar["scripts:grammar<br/>(Grammar compilation)"]
    
    StylesCompile["styles:compile<br/>(LESS → CSS)"]
    
    TSCompile["TypeScript Compilation"]
    
    StylesCompile --> ScriptsStyles
    
    ScriptsStyles --> ScriptsCompile
    ScriptsGLSL --> ScriptsCompile
    ScriptsGrammar --> ScriptsCompile
    
    ScriptsCompile --> TSCompile
    
    TSCompile --> Bundle["scripts:bundle<br/>Module linking"]
```

### Execution Order

1. **LESS/CSS Compilation** (`styles:compile`) runs independently to generate CSS files
2. **Asset Processing Tasks** run in parallel as dependencies of `scripts:compile`:
   - `scripts:styles` wraps compiled CSS into modules
   - `scripts:glsl` wraps GLSL shaders into modules  
   - `scripts:grammar` compiles Nearley grammars
3. **TypeScript Compilation** runs after asset processing, as TypeScript code imports these generated modules
4. **Module Linking** bundles everything together

**Sources:**
- [bokehjs/make/tasks/scripts.ts:82-84]()

---

## File Locations and Naming

### Input Locations

| Asset Type | Source Directory | File Pattern |
|------------|-----------------|--------------|
| LESS/CSS | `bokehjs/src/less/` | `*.less`, `*.css` (excluding `_*.less`) |
| GLSL | `bokehjs/src/lib/**` | `*.vert`, `*.frag` |
| Nearley | `bokehjs/src/grammar/` | `*.ne` |

### Output Locations

| Asset Type | JavaScript Output | Type Definitions |
|------------|------------------|------------------|
| LESS/CSS | `bokehjs/build/js/lib/**/*.css.js` | `bokehjs/build/js/lib/**/*.css.d.ts` |
| GLSL | `bokehjs/build/js/lib/**/*.vert.js`, `*.frag.js` | `bokehjs/build/js/lib/**/*.vert.d.ts`, `*.frag.d.ts` |
| Nearley | `bokehjs/build/js/lib/**/*.js` | N/A (generated by nearleyc) |

**Sources:**
- [bokehjs/make/paths.ts:23-31]()
- [bokehjs/make/tasks/scripts.ts:29-80]()

---

## Extension System Support

The asset processing pipeline is also used when building Bokeh extensions via the compiler's `build` command. The same compilation functions are reused:

```mermaid
graph TB
    ExtBuild["Extension Build<br/>bokeh build"]
    
    CollectExt["collect_styles(styles_dir)"]
    CompileExt["compile_styles()"]
    WrapExt["wrap_css_modules()"]
    
    CompileTS["compile_typescript()"]
    LinkMods["Linker.link()"]
    
    ExtBuild --> CollectExt
    CollectExt --> CompileExt
    CompileExt --> WrapExt
    WrapExt --> CompileTS
    CompileTS --> LinkMods
```

Extensions follow the same directory structure:
- `styles/*.less` → compiled to CSS → wrapped as modules
- GLSL and Nearley assets are handled if present in the extension source

**Sources:**
- [bokehjs/src/compiler/build.ts:343-353]()

---

## Error Handling and Reporting

Each asset processing stage includes error handling:

### LESS Compilation Errors

```typescript
try {
  const {css} = await lesscss.render(style, {filename: path})
  // write output
} catch (error) {
  success = false
  console.log(`${chalk.red("\u2717")} failed to compile ${chalk.magenta(path)}:`)
  console.log(`${error}`)
}
```

Compilation continues even if individual files fail, with all errors reported at the end.

### Grammar Compilation Errors

```typescript
const {status, stdout, stderr} = cp.spawnSync(`${npx} nearleyc ...`)
if (status !== 0) {
  console.error(stdout)
  console.error(stderr)
  throw new BuildError("pack", `failed to run '${npx} nearleyc'`)
}
```

Grammar compilation fails fast—if `nearleyc` exits with non-zero status, the build stops immediately.

**Sources:**
- [bokehjs/src/compiler/styles.ts:24-34]()
- [bokehjs/make/tasks/scripts.ts:42-47]()

---

# Page: Rendering Pipeline

# Rendering Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bokehjs/src/lib/core/dom.ts](bokehjs/src/lib/core/dom.ts)
- [bokehjs/src/lib/core/dom_view.ts](bokehjs/src/lib/core/dom_view.ts)
- [bokehjs/src/lib/core/util/canvas.ts](bokehjs/src/lib/core/util/canvas.ts)
- [bokehjs/src/lib/core/util/eq.ts](bokehjs/src/lib/core/util/eq.ts)
- [bokehjs/src/lib/core/util/svg.ts](bokehjs/src/lib/core/util/svg.ts)
- [bokehjs/src/lib/core/util/templating.ts](bokehjs/src/lib/core/util/templating.ts)
- [bokehjs/src/lib/core/view_manager.ts](bokehjs/src/lib/core/view_manager.ts)
- [bokehjs/src/lib/models/annotations/contour_color_bar.ts](bokehjs/src/lib/models/annotations/contour_color_bar.ts)
- [bokehjs/src/lib/models/callbacks/open_url.ts](bokehjs/src/lib/models/callbacks/open_url.ts)
- [bokehjs/src/lib/models/canvas/canvas.ts](bokehjs/src/lib/models/canvas/canvas.ts)
- [bokehjs/src/lib/models/dom/dom_element.ts](bokehjs/src/lib/models/dom/dom_element.ts)
- [bokehjs/src/lib/models/glyphs/image.ts](bokehjs/src/lib/models/glyphs/image.ts)
- [bokehjs/src/lib/models/glyphs/image_base.ts](bokehjs/src/lib/models/glyphs/image_base.ts)
- [bokehjs/src/lib/models/glyphs/image_rgba.ts](bokehjs/src/lib/models/glyphs/image_rgba.ts)
- [bokehjs/src/lib/models/glyphs/image_stack.ts](bokehjs/src/lib/models/glyphs/image_stack.ts)
- [bokehjs/src/lib/models/layouts/layout_dom.ts](bokehjs/src/lib/models/layouts/layout_dom.ts)
- [bokehjs/src/lib/models/plots/plot_canvas.ts](bokehjs/src/lib/models/plots/plot_canvas.ts)
- [bokehjs/src/lib/models/plots/range_manager.ts](bokehjs/src/lib/models/plots/range_manager.ts)
- [bokehjs/src/lib/models/renderers/composite_renderer.ts](bokehjs/src/lib/models/renderers/composite_renderer.ts)
- [bokehjs/src/lib/models/renderers/contour_renderer.ts](bokehjs/src/lib/models/renderers/contour_renderer.ts)
- [bokehjs/src/lib/models/renderers/glyph_renderer.ts](bokehjs/src/lib/models/renderers/glyph_renderer.ts)
- [bokehjs/src/lib/models/renderers/graph_renderer.ts](bokehjs/src/lib/models/renderers/graph_renderer.ts)
- [bokehjs/src/lib/models/renderers/renderer.ts](bokehjs/src/lib/models/renderers/renderer.ts)
- [bokehjs/src/lib/models/selections/selection.ts](bokehjs/src/lib/models/selections/selection.ts)
- [bokehjs/src/lib/models/tools/inspectors/hover_tool.ts](bokehjs/src/lib/models/tools/inspectors/hover_tool.ts)
- [bokehjs/src/lib/models/ui/icons/builtin_icon.ts](bokehjs/src/lib/models/ui/icons/builtin_icon.ts)
- [bokehjs/src/lib/models/ui/icons/svg_icon.ts](bokehjs/src/lib/models/ui/icons/svg_icon.ts)
- [bokehjs/src/lib/models/ui/icons/tabler_icon.ts](bokehjs/src/lib/models/ui/icons/tabler_icon.ts)
- [bokehjs/src/lib/models/ui/pane.ts](bokehjs/src/lib/models/ui/pane.ts)
- [bokehjs/src/lib/models/ui/styled_element.ts](bokehjs/src/lib/models/ui/styled_element.ts)
- [bokehjs/src/lib/models/ui/ui_element.ts](bokehjs/src/lib/models/ui/ui_element.ts)
- [bokehjs/test/baselines/linux/Bug__in_issue_#14168__doesn't_allow_to_add_multiple_TileRenderer_instances_to_a_plot.blf](bokehjs/test/baselines/linux/Bug__in_issue_#14168__doesn't_allow_to_add_multiple_TileRenderer_instances_to_a_plot.blf)
- [bokehjs/test/baselines/linux/Bug__in_issue_#14168__doesn't_allow_to_add_multiple_TileRenderer_instances_to_a_plot.png](bokehjs/test/baselines/linux/Bug__in_issue_#14168__doesn't_allow_to_add_multiple_TileRenderer_instances_to_a_plot.png)
- [bokehjs/test/baselines/linux/Bug__in_issue_#14458__doesn't_allow_to_update_layout_children_without_removing_them_from_DOM.blf](bokehjs/test/baselines/linux/Bug__in_issue_#14458__doesn't_allow_to_update_layout_children_without_removing_them_from_DOM.blf)
- [bokehjs/test/baselines/linux/Bug__in_issue_#14458__doesn't_allow_to_update_layout_children_without_removing_them_from_DOM.png](bokehjs/test/baselines/linux/Bug__in_issue_#14458__doesn't_allow_to_update_layout_children_without_removing_them_from_DOM.png)
- [bokehjs/test/baselines/linux/Bug__in_issue_#14602__doesn't_allow_to_correctly_export_plots_with_inner_plots.blf](bokehjs/test/baselines/linux/Bug__in_issue_#14602__doesn't_allow_to_correctly_export_plots_with_inner_plots.blf)
- [bokehjs/test/baselines/linux/Bug__in_issue_#14602__doesn't_allow_to_correctly_export_plots_with_inner_plots.png](bokehjs/test/baselines/linux/Bug__in_issue_#14602__doesn't_allow_to_correctly_export_plots_with_inner_plots.png)
- [bokehjs/test/integration/regressions.ts](bokehjs/test/integration/regressions.ts)
- [bokehjs/test/unit/core/dom.ts](bokehjs/test/unit/core/dom.ts)
- [bokehjs/test/unit/core/util/eq.ts](bokehjs/test/unit/core/util/eq.ts)
- [bokehjs/test/unit/core/util/templating.ts](bokehjs/test/unit/core/util/templating.ts)
- [bokehjs/test/unit/core/view.ts](bokehjs/test/unit/core/view.ts)
- [bokehjs/test/unit/models/callbacks/openurl.ts](bokehjs/test/unit/models/callbacks/openurl.ts)
- [bokehjs/test/unit/models/renderers/glyph_renderer.ts](bokehjs/test/unit/models/renderers/glyph_renderer.ts)
- [bokehjs/test/unit/models/ui/ui_element.ts](bokehjs/test/unit/models/ui/ui_element.ts)
- [bokehjs/test/unit/regressions.ts](bokehjs/test/unit/regressions.ts)

</details>



## Purpose and Scope

The rendering pipeline is the core system responsible for transforming plot specifications and data into visual output in the browser. It orchestrates layout computation, coordinate transformations, range management, and the actual drawing of glyphs and annotations onto canvas layers. This page covers the main rendering orchestration and coordinate systems. For details on canvas backends and layer management, see [Canvas and Multi-Backend System](#2.2.1). For glyph-specific rendering logic, see [Glyph and Graph Rendering](#2.2.2). For interactive tools and event handling, see [Interaction and Tool System](#2.3).

## Architecture Overview

The rendering pipeline centers around `PlotView`, which serves as the main orchestrator. It manages a hierarchy of views, coordinates layout computation, handles range updates, and triggers paint operations across multiple canvas layers.

```mermaid
graph TB
    PlotView["PlotView<br/>(plot_canvas.ts)"]
    LayoutDOMView["LayoutDOMView<br/>(layout_dom.ts)"]
    CartesianFrameView["CartesianFrameView<br/>(cartesian_frame.ts)"]
    CanvasView["CanvasView<br/>(canvas.ts)"]
    RangeManager["RangeManager<br/>(range_manager.ts)"]
    StateManager["StateManager<br/>(state_manager.ts)"]
    RendererViews["RendererView[]<br/>(renderer.ts)"]
    
    PlotView --> LayoutDOMView
    PlotView --> CartesianFrameView
    PlotView --> CanvasView
    PlotView --> RangeManager
    PlotView --> StateManager
    PlotView --> RendererViews
    
    CartesianFrameView --> Scales["x_scale, y_scale"]
    CartesianFrameView --> Ranges["x_range, y_range"]
    
    RangeManager --> DataRange["DataRange1d"]
    RangeManager --> AutoRanging["Auto-ranging logic"]
    
    StateManager --> History["Navigation history"]
    StateManager --> InitialState["Initial state"]
    
    RendererViews --> GlyphRenderers["GlyphRendererView"]
    RendererViews --> Annotations["AnnotationView"]
```

**Sources:** [bokehjs/src/lib/models/plots/plot_canvas.ts:85-304](), [bokehjs/src/lib/models/layouts/layout_dom.ts:29-152]()

## PlotView: Main Orchestrator

`PlotView` extends `LayoutDOMView` and is the central coordinator for all rendering operations. It maintains references to the frame, canvas, renderers, and manages the rendering lifecycle.

### Key Responsibilities

| Responsibility | Implementation | File Reference |
|---------------|----------------|----------------|
| Layout orchestration | `_update_layout()`, `compute_layout()` | [plot_canvas.ts:531-759]() |
| Range management | `_range_manager: RangeManager` | [plot_canvas.ts:148]() |
| State tracking | `_state_manager: StateManager` | [plot_canvas.ts:147]() |
| Paint coordination | `request_paint()`, `repaint()` | [plot_canvas.ts:234-265]() |
| View storage | `renderer_views`, `tool_views` | [plot_canvas.ts:202-203]() |

### Initialization Flow

```mermaid
graph LR
    Init["initialize()"]
    LazyInit["lazy_initialize()"]
    BuildViews["build_tool_views()<br/>build_renderer_views()"]
    UpdateRanges["_range_manager.update_dataranges()"]
    Render["render()"]
    AfterRender["r_after_render()"]
    
    Init --> LazyInit
    LazyInit --> BuildViews
    BuildViews --> UpdateRanges
    UpdateRanges --> Render
    Render --> AfterRender
```

The initialization process creates all necessary sub-views before any rendering occurs:

1. **`initialize()`** [plot_canvas.ts:304-399](): Creates model instances for panels, frame, canvas, and managers
2. **`lazy_initialize()`** [plot_canvas.ts:419-442](): Builds views asynchronously for all child elements
3. **`build_tool_views()`** and **`build_renderer_views()`**: Construct views for tools and renderers
4. **Range initialization**: `_range_manager.update_dataranges()` computes initial data ranges
5. **First render**: Triggers layout computation and initial paint

**Sources:** [bokehjs/src/lib/models/plots/plot_canvas.ts:304-442]()

## Frame and Coordinate System

The `CartesianFrameView` provides the coordinate transformation infrastructure, mapping between data space and screen space. It maintains separate scales for x and y dimensions, supporting multiple coordinate systems via `extra_x_ranges` and `extra_y_ranges`.

### Coordinate Transformation

```mermaid
graph TB
    DataSpace["Data Space<br/>(x, y values)"]
    Scale["Scale<br/>(LinearScale, LogScale, etc.)"]
    ScreenSpace["Screen Space<br/>(sx, sy pixels)"]
    
    DataSpace -->|"scale.compute(x)"| Scale
    Scale --> ScreenSpace
    ScreenSpace -->|"scale.invert(sx)"| Scale
    Scale --> DataSpace
    
    Frame["CartesianFrameView"]
    Frame --> XScale["x_scale"]
    Frame --> YScale["y_scale"]
    Frame --> BBox["bbox: BBox"]
    
    XScale --> Compute["compute(x) → sx"]
    XScale --> Invert["invert(sx) → x"]
```

The frame's `bbox` defines the plot's inner dimensions in screen coordinates. Each scale provides:
- `compute(value)`: Data → Screen transformation
- `invert(screen_value)`: Screen → Data transformation

**Sources:** [bokehjs/src/lib/models/canvas/cartesian_frame.ts](), [bokehjs/src/lib/models/plots/plot_canvas.ts:326-338]()

### Panel System

PlotView organizes annotations and axes into panels around the frame:

```mermaid
graph TB
    subgraph "Panel Layout"
        OuterTop["outer_top_panel<br/>CanvasPanel (above)"]
        OuterLeft["outer_left_panel<br/>CanvasPanel (left)"]
        Center["Center: CartesianFrame<br/>Data visualization area"]
        OuterRight["outer_right_panel<br/>CanvasPanel (right)"]
        OuterBottom["outer_bottom_panel<br/>CanvasPanel (below)"]
        
        InnerTop["inner_top_panel<br/>Inside frame, top"]
        InnerBottom["inner_bottom_panel<br/>Inside frame, bottom"]
        InnerLeft["inner_left_panel<br/>Inside frame, left"]
        InnerRight["inner_right_panel<br/>Inside frame, right"]
        
        OuterTop -.-> Center
        OuterLeft -.-> Center
        OuterRight -.-> Center
        OuterBottom -.-> Center
        
        Center --> InnerTop
        Center --> InnerBottom
        Center --> InnerLeft
        Center --> InnerRight
    end
```

Outer panels contain axes, titles, and toolbars. Inner panels contain annotations rendered on top of the frame but constrained to its boundaries.

**Sources:** [bokehjs/src/lib/models/plots/plot_canvas.ts:91-109](), [bokehjs/src/lib/models/plots/plot_canvas.ts:459-525]()

## Range Management

The `RangeManager` handles automatic range computation for `DataRange1d` instances. It collects bounds from all renderers and updates ranges accordingly.

### Range Update Process

```mermaid
sequenceDiagram
    participant RV as RendererView
    participant RM as RangeManager
    participant DR as DataRange1d
    participant Frame as CartesianFrame
    
    RV->>RM: Renderer has new data
    RM->>RM: invalidate_dataranges = true
    RM->>RV: bounds()
    RV-->>RM: x_bounds, y_bounds
    RM->>RM: Compute union of bounds
    RM->>DR: Update start/end
    DR->>Frame: Range changed signal
    Frame->>Frame: Recompute scales
```

The process:

1. **Invalidation**: When data changes, `invalidate_dataranges` is set [plot_canvas.ts:154-156]()
2. **Bounds collection**: `update_dataranges()` calls `bounds()` on all `auto_ranged_renderers` [range_manager.ts:54-125]()
3. **Range computation**: Aggregates bounds with padding and constraints
4. **Range update**: Sets `DataRange1d.start` and `DataRange1d.end` properties
5. **Invalidation cascade**: Range changes trigger scale recomputation and repaint

**Sources:** [bokehjs/src/lib/models/plots/range_manager.ts:23-150](), [bokehjs/src/lib/models/plots/plot_canvas.ts:184-186]()

### Range Options

When updating ranges (e.g., during pan or zoom), `RangeManager.update()` accepts options:

| Option | Purpose | Default |
|--------|---------|---------|
| `panning` | Skip callbacks during pan | `false` |
| `scrolling` | Skip callbacks during scroll | `false` |
| `maintain_focus` | Keep focus point centered | `false` |

**Sources:** [bokehjs/src/lib/models/plots/range_manager.ts:17-21](), [bokehjs/src/lib/models/plots/range_manager.ts:34-42]()

## State Management

The `StateManager` tracks plot state for undo/redo operations. It maintains a history stack of range states and selections.

```mermaid
graph LR
    StateManager["StateManager"]
    History["_history: StateInfo[]"]
    Index["_index: number"]
    
    StateManager --> History
    StateManager --> Index
    
    Push["push_state()"]
    Undo["undo()"]
    Redo["redo()"]
    Clear["clear()"]
    
    Push --> History
    Undo --> Index
    Redo --> Index
    Clear --> History
    Clear --> Index
```

### State Information

Each state entry (`StateInfo`) contains:
- `selection`: Map of data sources to their selection states
- (Future: range states for undo/redo of pan/zoom)

**Sources:** [bokehjs/src/lib/models/plots/state_manager.ts](), [bokehjs/src/lib/models/plots/plot_canvas.ts:341]()

## Rendering Lifecycle

The complete rendering process involves multiple phases coordinated by `PlotView`:

```mermaid
graph TB
    Start["Layout Invalidated"]
    
    UpdateLayout["update_layout()<br/>Compute CSS layout"]
    MeasureLayout["measure_layout()<br/>Measure elements"]
    ComputeLayout["compute_layout()<br/>Compute canvas layout"]
    UpdateBBox["update_bbox()<br/>Synchronize bboxes"]
    
    AfterLayout["after_layout()<br/>Finalize layout"]
    
    RequestPaint["request_paint()<br/>Schedule repaint"]
    ThrottledPaint["throttled_paint()<br/>Throttled to 60 FPS"]
    Repaint["repaint()<br/>Execute paint"]
    
    UpdateDataRanges["_range_manager.update_dataranges()"]
    MapData["renderer.map_data()<br/>Data → Screen transform"]
    PaintRenderers["Paint all renderers"]
    
    Start --> UpdateLayout
    UpdateLayout --> MeasureLayout
    MeasureLayout --> ComputeLayout
    ComputeLayout --> UpdateBBox
    UpdateBBox --> AfterLayout
    
    AfterLayout --> RequestPaint
    RequestPaint --> ThrottledPaint
    ThrottledPaint --> Repaint
    
    Repaint --> UpdateDataRanges
    UpdateDataRanges --> MapData
    MapData --> PaintRenderers
```

### Key Methods

**Layout Phase:**
- **`update_layout()`** [plot_canvas.ts:531-759](): Constructs the `BorderLayout` tree and configures all panel layouts
- **`compute_layout()`** [layout_dom.ts:410-420](): Propagates layout constraints through the tree
- **`after_layout()`** [layout_dom.ts:464-469](): Post-layout finalization

**Paint Phase:**
- **`request_paint()`** [plot_canvas.ts:238-241](): Invalidates painters and schedules paint
- **`throttled_paint()`** [plot_canvas.ts:343-347](): Rate-limited wrapper (60 FPS max)
- **`repaint()`** [plot_canvas.ts:761-840](): Executes the actual painting

**Sources:** [bokehjs/src/lib/models/plots/plot_canvas.ts:531-840](), [bokehjs/src/lib/models/layouts/layout_dom.ts:376-487]()

## Paint and Repaint Strategy

BokehJS uses an intelligent invalidation system to minimize unnecessary repaints. Instead of always repainting everything, it tracks which renderers need updating.

### Invalidation Tracking

```mermaid
graph TB
    RequestPaint["request_paint(...to_invalidate)"]
    
    CheckEmpty{"to_invalidate<br/>empty?"}
    InvalidateAll["_invalidate_all = true"]
    InvalidateSpecific["Add to<br/>_invalidated_painters"]
    
    SchedulePaint["schedule_paint()"]
    ThrottledPaint["throttled_paint()"]
    Repaint["repaint()"]
    
    CheckInvalidateAll{"_invalidate_all?"}
    PaintAll["Paint all renderers"]
    PaintSubset["Paint only<br/>invalidated renderers"]
    
    RequestPaint --> CheckEmpty
    CheckEmpty -->|Yes| InvalidateAll
    CheckEmpty -->|No| InvalidateSpecific
    
    InvalidateAll --> SchedulePaint
    InvalidateSpecific --> SchedulePaint
    
    SchedulePaint --> ThrottledPaint
    ThrottledPaint --> Repaint
    
    Repaint --> CheckInvalidateAll
    CheckInvalidateAll -->|Yes| PaintAll
    CheckInvalidateAll -->|No| PaintSubset
```

### Invalidation Logic

- **Full invalidation**: When `request_paint()` is called without arguments, `_invalidate_all = true` [plot_canvas.ts:244-247]()
- **Partial invalidation**: Specific renderers are added to `_invalidated_painters` set [plot_canvas.ts:249-259]()
- **Paint execution**: `repaint()` checks `_invalidate_all` to determine scope [plot_canvas.ts:761-840]()

### Layer-Based Painting

The canvas system uses multiple layers for efficient rendering:

| Layer | Purpose | Repaint Trigger |
|-------|---------|-----------------|
| `primary` | Main plot content | Data or glyph changes |
| `overlays` | Interaction overlays | Tool state changes |

Annotations and tools can specify a `level` property (`"image"`, `"underlay"`, `"glyph"`, `"guide"`, `"annotation"`, `"overlay"`) to control draw order within a layer.

**Sources:** [bokehjs/src/lib/models/plots/plot_canvas.ts:234-265](), [bokehjs/src/lib/models/plots/plot_canvas.ts:761-840]()

## Rendering Backends

PlotView supports multiple rendering backends through the canvas system:

```mermaid
graph LR
    PlotView["PlotView"]
    CanvasView["CanvasView"]
    
    Canvas2D["Canvas 2D Context<br/>(primary.ctx)"]
    WebGL["WebGL Context<br/>(webgl.canvas)"]
    SVG["SVG Context<br/>(SVGRenderingContext2D)"]
    
    PlotView --> CanvasView
    CanvasView --> Canvas2D
    CanvasView --> WebGL
    CanvasView --> SVG
    
    OutputBackend["model.output_backend"]
    OutputBackend -->|"canvas"| Canvas2D
    OutputBackend -->|"webgl"| WebGL
    OutputBackend -->|"svg"| SVG
```

The backend is selected via `Plot.output_backend` property. Details on backend implementation are covered in [Canvas and Multi-Backend System](#2.2.1).

**Sources:** [bokehjs/src/lib/models/canvas/canvas.ts:75-123]()

## Performance Optimizations

### Throttling

Paint operations are throttled to 60 FPS using `throttle()`:

```typescript
this.throttled_paint = throttle(() => {
  if (!this.is_destroyed) {
    this.repaint()
  }
}, 1000/60)
```

[plot_canvas.ts:343-347]()

### Pausing

During multi-step operations (e.g., data updates), rendering can be paused:

```typescript
this.pause()       // Increment pause counter
// ... multiple updates ...
this.unpause()     // Decrement and trigger repaint if counter reaches 0
```

[plot_canvas.ts:218-227]()

### Level-of-Detail (LOD)

For large datasets, renderers can switch to decimated glyphs during interaction:

- **`lod_factor`**: Sample every Nth point [glyph_renderer.ts:268-273]()
- **`lod_threshold`**: Minimum points to trigger LOD [plot_canvas.ts:381]()
- **`lod_started`**: Tracks whether LOD is active [plot_canvas.ts:158]()

**Sources:** [bokehjs/src/lib/models/plots/plot_canvas.ts:158](), [bokehjs/src/lib/models/plots/plot_canvas.ts:218-227](), [bokehjs/src/lib/models/plots/plot_canvas.ts:343-347](), [bokehjs/src/lib/models/renderers/glyph_renderer.ts:268-273]()

## Renderer Integration

Renderers are organized by render level and painted in order:

```mermaid
graph TB
    PlotView["PlotView.repaint()"]
    
    ComputeRenderers["computed_renderers<br/>(visible renderers)"]
    SortByLevel["Sort by render level"]
    
    ImageLevel["RenderLevel: image"]
    UnderlayLevel["RenderLevel: underlay"]
    GlyphLevel["RenderLevel: glyph"]
    AnnotationLevel["RenderLevel: annotation"]
    OverlayLevel["RenderLevel: overlay"]
    
    PlotView --> ComputeRenderers
    ComputeRenderers --> SortByLevel
    
    SortByLevel --> ImageLevel
    ImageLevel --> UnderlayLevel
    UnderlayLevel --> GlyphLevel
    GlyphLevel --> AnnotationLevel
    AnnotationLevel --> OverlayLevel
```

Each renderer's `paint()` method is called with the appropriate canvas context. Renderers manage their own glyph views and data mapping.

**Sources:** [bokehjs/src/lib/models/plots/plot_canvas.ts:164-186](), [bokehjs/src/lib/models/renderers/renderer.ts:1-108]()

---

# Page: Canvas and Multi-Backend System

# Canvas and Multi-Backend System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bokehjs/src/lib/core/dom.ts](bokehjs/src/lib/core/dom.ts)
- [bokehjs/src/lib/core/dom_view.ts](bokehjs/src/lib/core/dom_view.ts)
- [bokehjs/src/lib/core/util/canvas.ts](bokehjs/src/lib/core/util/canvas.ts)
- [bokehjs/src/lib/core/util/eq.ts](bokehjs/src/lib/core/util/eq.ts)
- [bokehjs/src/lib/core/util/svg.ts](bokehjs/src/lib/core/util/svg.ts)
- [bokehjs/src/lib/core/util/templating.ts](bokehjs/src/lib/core/util/templating.ts)
- [bokehjs/src/lib/core/view_manager.ts](bokehjs/src/lib/core/view_manager.ts)
- [bokehjs/src/lib/models/annotations/contour_color_bar.ts](bokehjs/src/lib/models/annotations/contour_color_bar.ts)
- [bokehjs/src/lib/models/callbacks/open_url.ts](bokehjs/src/lib/models/callbacks/open_url.ts)
- [bokehjs/src/lib/models/canvas/canvas.ts](bokehjs/src/lib/models/canvas/canvas.ts)
- [bokehjs/src/lib/models/dom/dom_element.ts](bokehjs/src/lib/models/dom/dom_element.ts)
- [bokehjs/src/lib/models/glyphs/image.ts](bokehjs/src/lib/models/glyphs/image.ts)
- [bokehjs/src/lib/models/glyphs/image_base.ts](bokehjs/src/lib/models/glyphs/image_base.ts)
- [bokehjs/src/lib/models/glyphs/image_rgba.ts](bokehjs/src/lib/models/glyphs/image_rgba.ts)
- [bokehjs/src/lib/models/glyphs/image_stack.ts](bokehjs/src/lib/models/glyphs/image_stack.ts)
- [bokehjs/src/lib/models/layouts/layout_dom.ts](bokehjs/src/lib/models/layouts/layout_dom.ts)
- [bokehjs/src/lib/models/plots/plot_canvas.ts](bokehjs/src/lib/models/plots/plot_canvas.ts)
- [bokehjs/src/lib/models/plots/range_manager.ts](bokehjs/src/lib/models/plots/range_manager.ts)
- [bokehjs/src/lib/models/renderers/composite_renderer.ts](bokehjs/src/lib/models/renderers/composite_renderer.ts)
- [bokehjs/src/lib/models/renderers/contour_renderer.ts](bokehjs/src/lib/models/renderers/contour_renderer.ts)
- [bokehjs/src/lib/models/renderers/glyph_renderer.ts](bokehjs/src/lib/models/renderers/glyph_renderer.ts)
- [bokehjs/src/lib/models/renderers/graph_renderer.ts](bokehjs/src/lib/models/renderers/graph_renderer.ts)
- [bokehjs/src/lib/models/renderers/renderer.ts](bokehjs/src/lib/models/renderers/renderer.ts)
- [bokehjs/src/lib/models/selections/selection.ts](bokehjs/src/lib/models/selections/selection.ts)
- [bokehjs/src/lib/models/tools/inspectors/hover_tool.ts](bokehjs/src/lib/models/tools/inspectors/hover_tool.ts)
- [bokehjs/src/lib/models/ui/icons/builtin_icon.ts](bokehjs/src/lib/models/ui/icons/builtin_icon.ts)
- [bokehjs/src/lib/models/ui/icons/svg_icon.ts](bokehjs/src/lib/models/ui/icons/svg_icon.ts)
- [bokehjs/src/lib/models/ui/icons/tabler_icon.ts](bokehjs/src/lib/models/ui/icons/tabler_icon.ts)
- [bokehjs/src/lib/models/ui/pane.ts](bokehjs/src/lib/models/ui/pane.ts)
- [bokehjs/src/lib/models/ui/styled_element.ts](bokehjs/src/lib/models/ui/styled_element.ts)
- [bokehjs/src/lib/models/ui/ui_element.ts](bokehjs/src/lib/models/ui/ui_element.ts)
- [bokehjs/test/baselines/linux/Bug__in_issue_#14168__doesn't_allow_to_add_multiple_TileRenderer_instances_to_a_plot.blf](bokehjs/test/baselines/linux/Bug__in_issue_#14168__doesn't_allow_to_add_multiple_TileRenderer_instances_to_a_plot.blf)
- [bokehjs/test/baselines/linux/Bug__in_issue_#14168__doesn't_allow_to_add_multiple_TileRenderer_instances_to_a_plot.png](bokehjs/test/baselines/linux/Bug__in_issue_#14168__doesn't_allow_to_add_multiple_TileRenderer_instances_to_a_plot.png)
- [bokehjs/test/baselines/linux/Bug__in_issue_#14458__doesn't_allow_to_update_layout_children_without_removing_them_from_DOM.blf](bokehjs/test/baselines/linux/Bug__in_issue_#14458__doesn't_allow_to_update_layout_children_without_removing_them_from_DOM.blf)
- [bokehjs/test/baselines/linux/Bug__in_issue_#14458__doesn't_allow_to_update_layout_children_without_removing_them_from_DOM.png](bokehjs/test/baselines/linux/Bug__in_issue_#14458__doesn't_allow_to_update_layout_children_without_removing_them_from_DOM.png)
- [bokehjs/test/baselines/linux/Bug__in_issue_#14602__doesn't_allow_to_correctly_export_plots_with_inner_plots.blf](bokehjs/test/baselines/linux/Bug__in_issue_#14602__doesn't_allow_to_correctly_export_plots_with_inner_plots.blf)
- [bokehjs/test/baselines/linux/Bug__in_issue_#14602__doesn't_allow_to_correctly_export_plots_with_inner_plots.png](bokehjs/test/baselines/linux/Bug__in_issue_#14602__doesn't_allow_to_correctly_export_plots_with_inner_plots.png)
- [bokehjs/test/integration/regressions.ts](bokehjs/test/integration/regressions.ts)
- [bokehjs/test/unit/core/dom.ts](bokehjs/test/unit/core/dom.ts)
- [bokehjs/test/unit/core/util/eq.ts](bokehjs/test/unit/core/util/eq.ts)
- [bokehjs/test/unit/core/util/templating.ts](bokehjs/test/unit/core/util/templating.ts)
- [bokehjs/test/unit/core/view.ts](bokehjs/test/unit/core/view.ts)
- [bokehjs/test/unit/models/callbacks/openurl.ts](bokehjs/test/unit/models/callbacks/openurl.ts)
- [bokehjs/test/unit/models/renderers/glyph_renderer.ts](bokehjs/test/unit/models/renderers/glyph_renderer.ts)
- [bokehjs/test/unit/models/ui/ui_element.ts](bokehjs/test/unit/models/ui/ui_element.ts)
- [bokehjs/test/unit/regressions.ts](bokehjs/test/unit/regressions.ts)

</details>



## Purpose and Scope

The Canvas and Multi-Backend System provides the foundational rendering infrastructure for Bokeh plots. It manages multiple canvas layers, abstracts over different rendering backends (Canvas 2D, WebGL, and SVG), and handles pixel density scaling for HiDPI displays. This system enables Bokeh to render visualizations efficiently across different browsers and devices while supporting both interactive and exportable output.

For information about the plot rendering orchestration that uses this canvas system, see [2.2 Rendering Pipeline](#2.2). For details about glyph rendering that draws into these canvases, see [2.2.2 Glyph and Graph Rendering](#2.2.2).

## Canvas Architecture

The canvas system is built around the `Canvas` model and `CanvasView` class, which manages multiple rendering layers and coordinates between different output backends.

**Canvas View Structure**

```mermaid
graph TB
    CanvasView["CanvasView"]
    
    subgraph "DOM Structure"
        underlays_el["underlays_el<br/>(HTML layer)"]
        primary["primary<br/>(CanvasLayer)"]
        overlays["overlays<br/>(CanvasLayer)"]
        overlays_el["overlays_el<br/>(HTML layer)"]
        events_el["events_el<br/>(event capture)"]
    end
    
    subgraph "Backend Support"
        Canvas2D["Canvas 2D<br/>HTMLCanvasElement"]
        WebGL["WebGL<br/>Global shared context"]
        SVG["SVG<br/>SVGRenderingContext2D"]
    end
    
    subgraph "Related Components"
        UIEventBus["UIEventBus<br/>Event handling"]
        PlotViews["plot_views: PlotView[]<br/>Managed plots"]
    end
    
    CanvasView --> underlays_el
    CanvasView --> primary
    CanvasView --> overlays
    CanvasView --> overlays_el
    CanvasView --> events_el
    
    CanvasView --> UIEventBus
    CanvasView --> PlotViews
    
    primary -.uses.-> Canvas2D
    primary -.or.-> SVG
    CanvasView -.manages.-> WebGL
    
    overlays -.uses.-> Canvas2D
    overlays -.or.-> SVG
```

**Sources:**
- [bokehjs/src/lib/models/canvas/canvas.ts:75-146]()
- [bokehjs/src/lib/core/util/canvas.ts:19-89]()

### Layer Management

The canvas system maintains five distinct layers stacked vertically, enabling efficient compositing and event handling:

| Layer | Type | Purpose |
|-------|------|---------|
| `underlays_el` | HTML div | Contains renderer overlay elements below the plot |
| `primary` | CanvasLayer | Main rendering surface for plot content |
| `overlays` | CanvasLayer | UI overlays (tooltips, selection boxes) |
| `overlays_el` | HTML div | Contains renderer overlay elements above the plot |
| `events_el` | HTML div | Captures user interaction events |

The layering strategy allows:
- **Separation of concerns**: Plot content renders to `primary`, interaction UI to `overlays`
- **Performance**: Only dirty layers need repainting
- **Event handling**: `events_el` captures all mouse/touch events without affecting rendering
- **HTML integration**: Annotations can be positioned in HTML layers

**Sources:**
- [bokehjs/src/lib/models/canvas/canvas.ts:95-111]()
- [bokehjs/src/lib/models/plots/plot_canvas.ts:661-690]()

## Backend Abstraction

Bokeh supports three rendering backends through a unified API, allowing the same glyph code to target different output formats.

```mermaid
graph LR
    subgraph "Output Backend Selection"
        OutputBackend["model.output_backend<br/>Property"]
        canvas_value["'canvas'"]
        webgl_value["'webgl'"]
        svg_value["'svg'"]
        
        OutputBackend --> canvas_value
        OutputBackend --> webgl_value
        OutputBackend --> svg_value
    end
    
    subgraph "Backend Implementation"
        CanvasLayer["CanvasLayer<br/>core/util/canvas.ts"]
        Canvas2DCtx["HTMLCanvasElement<br/>ctx: CanvasRenderingContext2D"]
        SVGCtx["SVGRenderingContext2D<br/>core/util/svg.ts"]
    end
    
    subgraph "WebGL Path"
        WebGLState["WebGLState<br/>Shared global context"]
        ReglWrapper["ReglWrapper<br/>WebGL abstraction"]
        WebGLCanvas["canvas: HTMLCanvasElement<br/>WebGL rendering target"]
    end
    
    canvas_value --> Canvas2DCtx
    svg_value --> SVGCtx
    webgl_value --> WebGLState
    
    CanvasLayer -.contains.-> Canvas2DCtx
    CanvasLayer -.or contains.-> SVGCtx
    
    WebGLState --> ReglWrapper
    WebGLState --> WebGLCanvas
    
    Canvas2DCtx -.blits from.-> WebGLCanvas
```

**Sources:**
- [bokehjs/src/lib/models/canvas/canvas.ts:30-62]()
- [bokehjs/src/lib/core/util/canvas.ts:20-89]()

### Canvas 2D Backend

The default backend uses HTML5 Canvas 2D API through the standard `CanvasRenderingContext2D`. The `CanvasLayer` class wraps canvas management:

**CanvasLayer Interface:**
```
class CanvasLayer {
  canvas: HTMLCanvasElement
  ctx: Context2d  // CanvasRenderingContext2D or SVGRenderingContext2D
  pixel_ratio: number
  
  resize(width: number, height: number): void
  prepare(): void  // Saves state, applies transforms
  clear(): void
  finish(): void   // Restores state
  
  to_blob(): Promise<Blob>
  to_data_url(): string
}
```

The Canvas 2D backend:
- Provides full feature support for all glyphs
- Supports anti-aliasing and alpha blending
- Efficient for moderate data sizes
- Default choice for compatibility

**Sources:**
- [bokehjs/src/lib/core/util/canvas.ts:19-89]()
- [bokehjs/src/lib/models/canvas/canvas.ts:96-97]()

### SVG Backend

The SVG backend creates vector output using a custom `SVGRenderingContext2D` implementation that emulates the Canvas 2D API while generating SVG markup.

**SVG Context Architecture:**

```mermaid
graph TB
    SVGRenderingContext2D["SVGRenderingContext2D<br/>core/util/svg.ts"]
    
    subgraph "Canvas 2D API Emulation"
        fillRect["fillRect()"]
        strokeRect["strokeRect()"]
        beginPath["beginPath()"]
        moveTo["moveTo()"]
        lineTo["lineTo()"]
        arc["arc()"]
        fill["fill()"]
        stroke["stroke()"]
        drawImage["drawImage()"]
        fillText["fillText()"]
    end
    
    subgraph "SVG Generation"
        SVGElement["&lt;svg&gt; element"]
        PathElement["&lt;path&gt; elements"]
        ImageElement["&lt;image&gt; elements"]
        TextElement["&lt;text&gt; elements"]
        DefsElement["&lt;defs&gt; for patterns"]
    end
    
    subgraph "State Management"
        TransformStack["AffineTransform stack"]
        StyleStack["Style state stack"]
        ClipStack["Clipping paths"]
    end
    
    SVGRenderingContext2D --> fillRect
    SVGRenderingContext2D --> strokeRect
    SVGRenderingContext2D --> beginPath
    SVGRenderingContext2D --> moveTo
    SVGRenderingContext2D --> lineTo
    SVGRenderingContext2D --> arc
    SVGRenderingContext2D --> fill
    SVGRenderingContext2D --> stroke
    SVGRenderingContext2D --> drawImage
    SVGRenderingContext2D --> fillText
    
    fillRect --> PathElement
    stroke --> PathElement
    drawImage --> ImageElement
    fillText --> TextElement
    
    SVGRenderingContext2D --> TransformStack
    SVGRenderingContext2D --> StyleStack
    SVGRenderingContext2D --> ClipStack
    
    PathElement --> SVGElement
    ImageElement --> SVGElement
    TextElement --> SVGElement
    DefsElement --> SVGElement
```

**Key SVG Implementation Details:**

The `SVGRenderingContext2D` class maintains complete parity with Canvas 2D API:
- **Transform management**: Uses `AffineTransform` stack matching canvas `save()`/`restore()`
- **Path operations**: Converts Canvas path commands to SVG path `d` attribute syntax
- **Text rendering**: Maps Canvas text baseline/alignment to SVG attributes
- **Image handling**: Embeds images as data URLs in `<image>` elements
- **Patterns and gradients**: Converted to SVG `<defs>` definitions

The SVG backend provides:
- **Vector output**: Scales without quality loss
- **Export capability**: Direct SVG format output
- **Accessibility**: Text remains selectable
- **File size**: Efficient for simple plots, can grow large with many points

**Limitations:**
- No hatch patterns support
- Some performance overhead for path-heavy rendering
- Limited clipping compared to canvas

**Sources:**
- [bokehjs/src/lib/core/util/svg.ts:1-1534]()
- [bokehjs/src/lib/core/util/canvas.ts:20-89]()

## WebGL Backend

The WebGL backend provides high-performance rendering for large datasets by leveraging GPU acceleration through a shared global WebGL context.

### WebGL State Management

```mermaid
graph TB
    subgraph "Global WebGL Context"
        global_webgl["global_webgl()<br/>Singleton initializer"]
        WebGLState["WebGLState"]
        canvas["canvas: HTMLCanvasElement<br/>Shared rendering target"]
        regl_wrapper["regl_wrapper: ReglWrapper<br/>WebGL abstraction layer"]
    end
    
    subgraph "Canvas Integration"
        CanvasView["CanvasView"]
        webgl_field["webgl: WebGLState | null"]
        prepare_webgl["prepare_webgl(frame_box)"]
        blit_webgl["blit_webgl(ctx)"]
    end
    
    subgraph "Initialization Flow"
        init_webgl["init_webgl()"]
        createElement["document.createElement('canvas')"]
        getContext["canvas.getContext('webgl', options)"]
        load_webgl_module["load_module(import('../glyphs/webgl'))"]
        get_regl["get_regl(gl)"]
    end
    
    subgraph "Rendering Cycle"
        PlotView["PlotView.repaint()"]
        prepare["CanvasView.prepare_webgl()"]
        set_scissor["regl_wrapper.set_scissor()"]
        clear_webgl["_clear_webgl()"]
        glyph_render["Glyph WebGL rendering"]
        blit["CanvasView.blit_webgl()"]
        drawImage["ctx.drawImage(webgl.canvas)"]
    end
    
    global_webgl --> WebGLState
    WebGLState --> canvas
    WebGLState --> regl_wrapper
    
    CanvasView --> webgl_field
    webgl_field -.references.-> WebGLState
    
    init_webgl --> createElement
    createElement --> getContext
    getContext --> load_webgl_module
    load_webgl_module --> get_regl
    get_regl --> regl_wrapper
    
    PlotView --> prepare
    prepare --> set_scissor
    set_scissor --> clear_webgl
    clear_webgl --> glyph_render
    glyph_render --> blit
    blit --> drawImage
```

**WebGL Context Initialization:**

The WebGL backend uses a lazy-initialized global context to work around browser limitations on concurrent WebGL contexts (typically 16):

```
async function init_webgl(): Promise<WebGLState | null>
  1. Create offscreen canvas element
  2. Get WebGL context with configuration:
     - alpha: true (transparency support)
     - antialias: false (performance)
     - depth: false (2D rendering)
     - premultipliedAlpha: true (correct blending)
  3. Dynamically load WebGL module
  4. Initialize ReglWrapper with context
  5. Return WebGLState or null if unavailable
```

**Sources:**
- [bokehjs/src/lib/models/canvas/canvas.ts:30-73]()
- [bokehjs/src/lib/models/canvas/canvas.ts:114-123]()

### WebGL Rendering Process

The WebGL rendering follows a prepare-render-blit cycle:

**Prepare Phase** (`prepare_webgl`):
1. Sync WebGL canvas size to match plot canvas (accounting for pixel ratio)
2. Set scissor rectangle to frame bounds for clipping
3. Clear WebGL canvas

**Render Phase** (in glyph views):
- Glyphs with WebGL support render directly to the shared WebGL canvas
- Uses ReglWrapper to manage WebGL state and draw calls
- Multiple glyphs can render to the same canvas

**Blit Phase** (`blit_webgl`):
1. Temporarily remove HiDPI transform from 2D context
2. Draw WebGL canvas to 2D canvas using `drawImage()`
3. Restore HiDPI transform

This architecture allows:
- **Shared resources**: All plots use one WebGL context
- **Compositing**: WebGL content blends with 2D canvas content
- **Fallback**: Glyphs without WebGL support render to 2D canvas
- **Export**: Final output is still a 2D canvas/PNG

**Sources:**
- [bokehjs/src/lib/models/canvas/canvas.ts:198-230]()
- [bokehjs/src/lib/models/renderers/glyph_renderer.ts:320-322]()

## Pixel Ratio and HiDPI Support

The canvas system automatically scales for high-density displays (Retina, etc.) through pixel ratio management.

**Pixel Ratio Strategy:**

```mermaid
graph TB
    subgraph "Pixel Ratio Detection"
        get_pixel_ratio["get_pixel_ratio()<br/>core/util/canvas.ts"]
        devicePixelRatio["window.devicePixelRatio"]
        settings_hidpi["settings.device_pixel_ratio"]
        computed_ratio["Computed pixel_ratio"]
    end
    
    subgraph "Canvas Sizing"
        logical_size["Logical size<br/>(CSS pixels)"]
        physical_size["Physical size<br/>(backing store)"]
        canvas_width["canvas.width = logical * ratio"]
        canvas_height["canvas.height = logical * ratio"]
        css_size["CSS: width/height in px"]
    end
    
    subgraph "Context Transform"
        ctx_scale["ctx.scale(ratio, ratio)"]
        drawing_coords["Drawing coordinates<br/>(logical space)"]
    end
    
    subgraph "Change Detection"
        pixel_ratio_changed["pixel_ratio_changed<br/>boolean flag"]
        resize_observer["ResizeObserver<br/>Detects ratio changes"]
    end
    
    get_pixel_ratio --> devicePixelRatio
    get_pixel_ratio --> settings_hidpi
    devicePixelRatio --> computed_ratio
    settings_hidpi --> computed_ratio
    
    computed_ratio --> canvas_width
    computed_ratio --> canvas_height
    logical_size --> canvas_width
    logical_size --> canvas_height
    
    canvas_width --> css_size
    canvas_height --> css_size
    
    computed_ratio --> ctx_scale
    ctx_scale --> drawing_coords
    
    resize_observer --> pixel_ratio_changed
    pixel_ratio_changed -.triggers.-> canvas_width
```

**HiDPI Implementation Details:**

The `CanvasLayer` class manages pixel ratio through these mechanisms:

1. **Ratio Calculation** ([core/util/canvas.ts:109-124]()):
   - Defaults to `window.devicePixelRatio` (typically 2.0 on Retina)
   - Can be overridden via `settings.device_pixel_ratio`
   - Falls back to 1.0 if unavailable

2. **Canvas Scaling** ([core/util/canvas.ts:133-141]()):
   - Backing store: `canvas.width = logical_width * pixel_ratio`
   - CSS display: `canvas.style.width = logical_width + "px"`
   - Context transform: `ctx.scale(pixel_ratio, pixel_ratio)`

3. **Change Detection** ([core/util/canvas.ts:126-131]()):
   - `pixel_ratio_changed` flag set when ratio changes
   - Triggers canvas resize and repaint
   - Typically occurs when dragging window between displays

4. **Coordinate Space**:
   - Drawing code uses logical coordinates
   - Transform automatically scales to physical pixels
   - Ensures crisp rendering on high-DPI displays

**WebGL Pixel Ratio:**

WebGL rendering also respects pixel ratio ([canvas.ts:203-205]()):
```
webgl.canvas.width = this.pixel_ratio * width
webgl.canvas.height = this.pixel_ratio * height
```

**Sources:**
- [bokehjs/src/lib/core/util/canvas.ts:109-141]()
- [bokehjs/src/lib/models/canvas/canvas.ts:148-172]()
- [bokehjs/src/lib/models/canvas/canvas.ts:203-205]()

## Integration with Plot Rendering

The canvas system integrates with `PlotView` to provide the rendering surface for all plot content.

**Canvas-Plot Integration Flow:**

```mermaid
graph TB
    subgraph "Plot Initialization"
        PlotView_init["PlotView.initialize()"]
        create_canvas["new Canvas({hidpi, output_backend})"]
        canvas_view["await build_view(canvas)"]
        set_plot_views["canvas_view.plot_views = [this]"]
    end
    
    subgraph "Layout and Sizing"
        update_layout["PlotView._update_layout()"]
        compute_layout["compute_layout()"]
        resize["CanvasView.resize()"]
        update_bbox["update_bbox()"]
    end
    
    subgraph "Rendering Cycle"
        repaint["PlotView.repaint()"]
        prepare_webgl["canvas.prepare_webgl(frame_box)"]
        paint_frame["_paint_frame(primary.ctx)"]
        clear_canvas["primary.ctx.clearRect()"]
        paint_background["Paint background"]
        paint_renderers["Paint all renderers"]
        blit_webgl["canvas.blit_webgl(primary.ctx)"]
        paint_overlays["_paint_overlays(overlays.ctx)"]
    end
    
    subgraph "Event Handling"
        ui_event_bus["canvas.ui_event_bus"]
        mouse_events["Mouse/Touch events"]
        tool_interaction["Tool event handlers"]
    end
    
    PlotView_init --> create_canvas
    create_canvas --> canvas_view
    canvas_view --> set_plot_views
    
    update_layout --> compute_layout
    compute_layout --> resize
    resize --> update_bbox
    
    repaint --> prepare_webgl
    prepare_webgl --> paint_frame
    paint_frame --> clear_canvas
    clear_canvas --> paint_background
    paint_background --> paint_renderers
    paint_renderers --> blit_webgl
    blit_webgl --> paint_overlays
    
    ui_event_bus --> mouse_events
    mouse_events --> tool_interaction
```

**Canvas Creation and Setup:**

During plot initialization ([plot_canvas.ts:361-362]()):
```
const {hidpi, output_backend} = this.model
this._canvas = new Canvas({hidpi, output_backend})
```

The canvas view is built and configured ([plot_canvas.ts:422-423]()):
```
this.canvas_view = this._element_views.get(this._canvas)
this.canvas_view.plot_views = [this]
```

**Painting Protocol:**

The `PlotView` controls rendering to canvas layers:

1. **Primary Layer** - Plot content ([plot_canvas.ts:886-928]()):
   - Frame background and outlines
   - All renderers (glyphs, annotations, axes)
   - WebGL content (if enabled)

2. **Overlays Layer** - Interaction UI ([plot_canvas.ts:930-952]()):
   - Selection boxes
   - Active tool overlays
   - Temporary interaction indicators

**Repainting Strategy:**

The plot uses a smart repaint system:
- `_invalidate_all`: Full repaint of all renderers
- `_invalidated_painters`: Set of specific renderers needing repaint
- `request_paint()`: Throttled repaint requests (60 FPS max)
- Layer isolation: Only dirty layers repaint

**Sources:**
- [bokehjs/src/lib/models/plots/plot_canvas.ts:361-362]()
- [bokehjs/src/lib/models/plots/plot_canvas.ts:419-423]()
- [bokehjs/src/lib/models/plots/plot_canvas.ts:234-265]()
- [bokehjs/src/lib/models/plots/plot_canvas.ts:842-952]()

## Export Functionality

The canvas system provides export capabilities through the `CanvasLayer` class, supporting both PNG and SVG output formats.

**Export Architecture:**

| Format | Backend Used | Method | Output |
|--------|-------------|---------|--------|
| PNG | Canvas 2D or WebGL → Canvas 2D | `to_blob()` | Blob (image/png) |
| PNG | Canvas 2D | `to_data_url()` | Data URL string |
| SVG | SVG backend | Direct access | SVG markup |

**Export Implementation:**

The `CanvasLayer` provides two export methods ([canvas.ts:68-89]()):

```
async to_blob(): Promise<Blob>
  - canvas.toBlob() with "image/png" MIME type
  - Returns Promise<Blob> for download/upload

to_data_url(): string
  - canvas.toDataURL() 
  - Returns data URL for embedding
```

**Plot Export Process:**

When exporting a plot ([layout_dom.ts:581-606]()):
1. Create temporary `CanvasLayer` with target backend
2. Render all child views to the layer
3. For WebGL: blit to Canvas 2D before export
4. Call appropriate export method
5. Return `CanvasLayer` for further processing

**SVG Export Specifics:**

For SVG export, the `SVGRenderingContext2D` can directly return the `<svg>` element:
- No rasterization occurs
- Vector output preserves scalability
- Text remains editable
- File size depends on complexity

**Sources:**
- [bokehjs/src/lib/core/util/canvas.ts:68-89]()
- [bokehjs/src/lib/models/layouts/layout_dom.ts:581-606]()
- [bokehjs/src/lib/core/util/svg.ts:287-305]()

---

# Page: Glyph and Graph Rendering

# Glyph and Graph Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bokehjs/src/less/icons.less](bokehjs/src/less/icons.less)
- [bokehjs/src/less/icons/open.svg](bokehjs/src/less/icons/open.svg)
- [bokehjs/src/lib/core/dom.ts](bokehjs/src/lib/core/dom.ts)
- [bokehjs/src/lib/core/dom_view.ts](bokehjs/src/lib/core/dom_view.ts)
- [bokehjs/src/lib/core/enums.ts](bokehjs/src/lib/core/enums.ts)
- [bokehjs/src/lib/core/hittest.ts](bokehjs/src/lib/core/hittest.ts)
- [bokehjs/src/lib/core/util/canvas.ts](bokehjs/src/lib/core/util/canvas.ts)
- [bokehjs/src/lib/core/util/eq.ts](bokehjs/src/lib/core/util/eq.ts)
- [bokehjs/src/lib/core/util/svg.ts](bokehjs/src/lib/core/util/svg.ts)
- [bokehjs/src/lib/core/util/templating.ts](bokehjs/src/lib/core/util/templating.ts)
- [bokehjs/src/lib/core/view_manager.ts](bokehjs/src/lib/core/view_manager.ts)
- [bokehjs/src/lib/models/annotations/contour_color_bar.ts](bokehjs/src/lib/models/annotations/contour_color_bar.ts)
- [bokehjs/src/lib/models/callbacks/open_url.ts](bokehjs/src/lib/models/callbacks/open_url.ts)
- [bokehjs/src/lib/models/canvas/canvas.ts](bokehjs/src/lib/models/canvas/canvas.ts)
- [bokehjs/src/lib/models/dom/dom_element.ts](bokehjs/src/lib/models/dom/dom_element.ts)
- [bokehjs/src/lib/models/glyphs/block.ts](bokehjs/src/lib/models/glyphs/block.ts)
- [bokehjs/src/lib/models/glyphs/image.ts](bokehjs/src/lib/models/glyphs/image.ts)
- [bokehjs/src/lib/models/glyphs/image_base.ts](bokehjs/src/lib/models/glyphs/image_base.ts)
- [bokehjs/src/lib/models/glyphs/image_rgba.ts](bokehjs/src/lib/models/glyphs/image_rgba.ts)
- [bokehjs/src/lib/models/glyphs/image_stack.ts](bokehjs/src/lib/models/glyphs/image_stack.ts)
- [bokehjs/src/lib/models/glyphs/index.ts](bokehjs/src/lib/models/glyphs/index.ts)
- [bokehjs/src/lib/models/glyphs/step.ts](bokehjs/src/lib/models/glyphs/step.ts)
- [bokehjs/src/lib/models/glyphs/webgl/step.ts](bokehjs/src/lib/models/glyphs/webgl/step.ts)
- [bokehjs/src/lib/models/graphs/graph_hit_test_policy.ts](bokehjs/src/lib/models/graphs/graph_hit_test_policy.ts)
- [bokehjs/src/lib/models/layouts/layout_dom.ts](bokehjs/src/lib/models/layouts/layout_dom.ts)
- [bokehjs/src/lib/models/plots/plot_canvas.ts](bokehjs/src/lib/models/plots/plot_canvas.ts)
- [bokehjs/src/lib/models/plots/range_manager.ts](bokehjs/src/lib/models/plots/range_manager.ts)
- [bokehjs/src/lib/models/renderers/composite_renderer.ts](bokehjs/src/lib/models/renderers/composite_renderer.ts)
- [bokehjs/src/lib/models/renderers/contour_renderer.ts](bokehjs/src/lib/models/renderers/contour_renderer.ts)
- [bokehjs/src/lib/models/renderers/glyph_renderer.ts](bokehjs/src/lib/models/renderers/glyph_renderer.ts)
- [bokehjs/src/lib/models/renderers/graph_renderer.ts](bokehjs/src/lib/models/renderers/graph_renderer.ts)
- [bokehjs/src/lib/models/renderers/renderer.ts](bokehjs/src/lib/models/renderers/renderer.ts)
- [bokehjs/src/lib/models/selections/selection.ts](bokehjs/src/lib/models/selections/selection.ts)
- [bokehjs/src/lib/models/tools/actions/action_tool.ts](bokehjs/src/lib/models/tools/actions/action_tool.ts)
- [bokehjs/src/lib/models/tools/actions/save_tool.ts](bokehjs/src/lib/models/tools/actions/save_tool.ts)
- [bokehjs/src/lib/models/tools/inspectors/hover_tool.ts](bokehjs/src/lib/models/tools/inspectors/hover_tool.ts)
- [bokehjs/src/lib/models/ui/icons/builtin_icon.ts](bokehjs/src/lib/models/ui/icons/builtin_icon.ts)
- [bokehjs/src/lib/models/ui/icons/svg_icon.ts](bokehjs/src/lib/models/ui/icons/svg_icon.ts)
- [bokehjs/src/lib/models/ui/icons/tabler_icon.ts](bokehjs/src/lib/models/ui/icons/tabler_icon.ts)
- [bokehjs/src/lib/models/ui/pane.ts](bokehjs/src/lib/models/ui/pane.ts)
- [bokehjs/src/lib/models/ui/styled_element.ts](bokehjs/src/lib/models/ui/styled_element.ts)
- [bokehjs/src/lib/models/ui/ui_element.ts](bokehjs/src/lib/models/ui/ui_element.ts)
- [bokehjs/test/baselines/linux/Bug__in_issue_#12412__displays_canvas_step_glyph_with_incorrect_alpha.blf](bokehjs/test/baselines/linux/Bug__in_issue_#12412__displays_canvas_step_glyph_with_incorrect_alpha.blf)
- [bokehjs/test/baselines/linux/Bug__in_issue_#12412__displays_canvas_step_glyph_with_incorrect_alpha.png](bokehjs/test/baselines/linux/Bug__in_issue_#12412__displays_canvas_step_glyph_with_incorrect_alpha.png)
- [bokehjs/test/baselines/linux/Bug__in_issue_#12430__doesn't_correctly_show_selected_indices_of_Step_glyph.blf](bokehjs/test/baselines/linux/Bug__in_issue_#12430__doesn't_correctly_show_selected_indices_of_Step_glyph.blf)
- [bokehjs/test/baselines/linux/Bug__in_issue_#12430__doesn't_correctly_show_selected_indices_of_Step_glyph.png](bokehjs/test/baselines/linux/Bug__in_issue_#12430__doesn't_correctly_show_selected_indices_of_Step_glyph.png)
- [bokehjs/test/baselines/linux/Bug__in_issue_#14168__doesn't_allow_to_add_multiple_TileRenderer_instances_to_a_plot.blf](bokehjs/test/baselines/linux/Bug__in_issue_#14168__doesn't_allow_to_add_multiple_TileRenderer_instances_to_a_plot.blf)
- [bokehjs/test/baselines/linux/Bug__in_issue_#14168__doesn't_allow_to_add_multiple_TileRenderer_instances_to_a_plot.png](bokehjs/test/baselines/linux/Bug__in_issue_#14168__doesn't_allow_to_add_multiple_TileRenderer_instances_to_a_plot.png)
- [bokehjs/test/baselines/linux/Bug__in_issue_#14458__doesn't_allow_to_update_layout_children_without_removing_them_from_DOM.blf](bokehjs/test/baselines/linux/Bug__in_issue_#14458__doesn't_allow_to_update_layout_children_without_removing_them_from_DOM.blf)
- [bokehjs/test/baselines/linux/Bug__in_issue_#14458__doesn't_allow_to_update_layout_children_without_removing_them_from_DOM.png](bokehjs/test/baselines/linux/Bug__in_issue_#14458__doesn't_allow_to_update_layout_children_without_removing_them_from_DOM.png)
- [bokehjs/test/baselines/linux/Bug__in_issue_#14602__doesn't_allow_to_correctly_export_plots_with_inner_plots.blf](bokehjs/test/baselines/linux/Bug__in_issue_#14602__doesn't_allow_to_correctly_export_plots_with_inner_plots.blf)
- [bokehjs/test/baselines/linux/Bug__in_issue_#14602__doesn't_allow_to_correctly_export_plots_with_inner_plots.png](bokehjs/test/baselines/linux/Bug__in_issue_#14602__doesn't_allow_to_correctly_export_plots_with_inner_plots.png)
- [bokehjs/test/baselines/linux/Bug__in_issue_#14750__doesn't_allow_to_render_Block_glyph_with_reversed_axes.blf](bokehjs/test/baselines/linux/Bug__in_issue_#14750__doesn't_allow_to_render_Block_glyph_with_reversed_axes.blf)
- [bokehjs/test/baselines/linux/Bug__in_issue_#14750__doesn't_allow_to_render_Block_glyph_with_reversed_axes.png](bokehjs/test/baselines/linux/Bug__in_issue_#14750__doesn't_allow_to_render_Block_glyph_with_reversed_axes.png)
- [bokehjs/test/baselines/linux/Glyph_models__should_support_Step.png](bokehjs/test/baselines/linux/Glyph_models__should_support_Step.png)
- [bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_NaN.png](bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_NaN.png)
- [bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_pad_after.blf](bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_pad_after.blf)
- [bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_pad_after.png](bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_pad_after.png)
- [bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_pad_before.blf](bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_pad_before.blf)
- [bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_pad_before.png](bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_pad_before.png)
- [bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_pad_before_and_pad_after.blf](bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_pad_before_and_pad_after.blf)
- [bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_pad_before_and_pad_after.png](bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_pad_before_and_pad_after.png)
- [bokehjs/test/baselines/linux/Icons__should_support_all_icons_defined_in_less_icons.less.png](bokehjs/test/baselines/linux/Icons__should_support_all_icons_defined_in_less_icons.less.png)
- [bokehjs/test/baselines/linux/Tools__should_support_SaveTool's_setup_menu.png](bokehjs/test/baselines/linux/Tools__should_support_SaveTool's_setup_menu.png)
- [bokehjs/test/integration/glyphs/glyphs.ts](bokehjs/test/integration/glyphs/glyphs.ts)
- [bokehjs/test/integration/regressions.ts](bokehjs/test/integration/regressions.ts)
- [bokehjs/test/unit/core/dom.ts](bokehjs/test/unit/core/dom.ts)
- [bokehjs/test/unit/core/enums.ts](bokehjs/test/unit/core/enums.ts)
- [bokehjs/test/unit/core/hittest.ts](bokehjs/test/unit/core/hittest.ts)
- [bokehjs/test/unit/core/util/eq.ts](bokehjs/test/unit/core/util/eq.ts)
- [bokehjs/test/unit/core/util/templating.ts](bokehjs/test/unit/core/util/templating.ts)
- [bokehjs/test/unit/core/view.ts](bokehjs/test/unit/core/view.ts)
- [bokehjs/test/unit/models/callbacks/openurl.ts](bokehjs/test/unit/models/callbacks/openurl.ts)
- [bokehjs/test/unit/models/graphs/graph_hit_test_policy.ts](bokehjs/test/unit/models/graphs/graph_hit_test_policy.ts)
- [bokehjs/test/unit/models/renderers/glyph_renderer.ts](bokehjs/test/unit/models/renderers/glyph_renderer.ts)
- [bokehjs/test/unit/models/ui/ui_element.ts](bokehjs/test/unit/models/ui/ui_element.ts)
- [bokehjs/test/unit/regressions.ts](bokehjs/test/unit/regressions.ts)
- [docs/bokeh/source/docs/reference/models/glyphs/ngon.rst](docs/bokeh/source/docs/reference/models/glyphs/ngon.rst)
- [docs/bokeh/source/docs/releases/3.9.0.rst](docs/bokeh/source/docs/releases/3.9.0.rst)
- [docs/bokeh/source/docs/user_guide/basic/areas.rst](docs/bokeh/source/docs/user_guide/basic/areas.rst)
- [src/bokeh/core/enums.py](src/bokeh/core/enums.py)
- [src/bokeh/models/glyphs.py](src/bokeh/models/glyphs.py)
- [src/bokeh/models/tools.py](src/bokeh/models/tools.py)
- [src/bokeh/plotting/glyph_api.py](src/bokeh/plotting/glyph_api.py)
- [tests/baselines/defaults.json5](tests/baselines/defaults.json5)
- [tests/unit/bokeh/core/test_enums.py](tests/unit/bokeh/core/test_enums.py)
- [tests/unit/bokeh/core/test_validation.py](tests/unit/bokeh/core/test_validation.py)
- [tests/unit/bokeh/models/test_glyphs.py](tests/unit/bokeh/models/test_glyphs.py)

</details>



This document describes the glyph rendering system in BokehJS, which is responsible for drawing visual marks (circles, lines, rectangles, etc.) on the plot canvas. It covers the `GlyphRenderer` architecture, how it integrates with data sources, the different visual states for selection and interaction, hit testing for user interactions, and the specialized `GraphRenderer` for network graphs. For information about the canvas system and rendering backends, see [2.2.1](#2.2.1). For information about coordinate transformations and the frame system, see [2.2](#2.2).

## GlyphRenderer Architecture

The `GlyphRenderer` is the primary mechanism for rendering data-driven visual marks. It acts as a bridge between data sources, glyph specifications, and the rendering canvas.

```mermaid
graph TB
    GlyphRenderer["GlyphRenderer<br/>(model)"]
    GlyphRendererView["GlyphRendererView<br/>(view)"]
    
    DataSource["ColumnDataSource<br/>(data container)"]
    CDSView["CDSView<br/>(filtering)"]
    
    BaseGlyph["glyph<br/>(base visual)"]
    SelectionGlyph["selection_glyph<br/>(selected visual)"]
    NonselectionGlyph["nonselection_glyph<br/>(non-selected visual)"]
    HoverGlyph["hover_glyph<br/>(inspected visual)"]
    MutedGlyph["muted_glyph<br/>(muted visual)"]
    DecimatedGlyph["decimated_glyph<br/>(LOD visual)"]
    
    GlyphView["GlyphView<br/>(drawing logic)"]
    
    GlyphRenderer --> GlyphRendererView
    GlyphRenderer --> DataSource
    GlyphRenderer --> CDSView
    GlyphRenderer --> BaseGlyph
    GlyphRenderer --> SelectionGlyph
    GlyphRenderer --> NonselectionGlyph
    GlyphRenderer --> HoverGlyph
    GlyphRenderer --> MutedGlyph
    
    GlyphRendererView --> GlyphView
    GlyphRendererView --> DecimatedGlyph
    
    DataSource --> CDSView
    CDSView --> GlyphView
```

**Key Components:**

| Component | Type | Purpose |
|-----------|------|---------|
| `GlyphRenderer` | Model | Configuration and properties for a glyph renderer |
| `GlyphRendererView` | View | Orchestrates rendering, manages glyph instances |
| `GlyphView` | View | Abstract base for specific glyph drawing logic |
| `ColumnDataSource` | Model | Contains the data to visualize |
| `CDSView` | Model | Filters and transforms data before rendering |

Sources: [bokehjs/src/lib/models/renderers/glyph_renderer.ts:56-86]()

## Data Source Integration

The renderer reads data from a `ColumnDataSource` through an optional `CDSView` filter. The data flows through multiple stages before reaching the canvas.

```mermaid
graph LR
    CDS["ColumnDataSource<br/>data: Dict"]
    CDSView["CDSView<br/>indices/filter"]
    AllIndices["all_indices<br/>(visible data)"]
    MaskedIndices["masked indices<br/>(in-range data)"]
    Decimated["decimated<br/>(LOD subset)"]
    
    CDS --> CDSView
    CDSView --> AllIndices
    AllIndices --> MaskedIndices
    AllIndices --> Decimated
    
    MaskedIndices --> Render["render()"]
    Decimated --> LODRender["render()<br/>(when LOD active)"]
```

**Data Processing Pipeline:**

1. **Source Data**: `ColumnDataSource.data` contains column arrays
2. **View Filter**: `CDSView.indices` or `CDSView.filter` selects subset
3. **All Indices**: `GlyphRendererView.all_indices` = view-filtered indices
4. **Masking**: `glyph.mask_data()` removes out-of-range points
5. **Decimation**: For LOD, every Nth point from `all_indices`

Sources: [bokehjs/src/lib/models/renderers/glyph_renderer.ts:238-276]()

## Glyph View Lifecycle

Each `GlyphRendererView` manages multiple `GlyphView` instances representing different visual states. The lifecycle involves initialization, data binding, and rendering.

### Initialization

```mermaid
graph TB
    LazyInit["lazy_initialize()"]
    BuildViews["build_glyph_view()"]
    
    BaseGlyph["Build base glyph"]
    MkSelection["Create selection glyph<br/>(auto or custom)"]
    MkNonselection["Create nonselection glyph<br/>(auto or custom)"]
    MkHover["Create hover glyph<br/>(if specified)"]
    MkMuted["Create muted glyph<br/>(auto or custom)"]
    MkDecimated["Create decimated glyph<br/>(auto)"]
    
    SetBase["set_base()<br/>Link to base glyph"]
    SetData["set_data()"]
    
    LazyInit --> BuildViews
    BuildViews --> BaseGlyph
    BuildViews --> MkSelection
    BuildViews --> MkNonselection
    BuildViews --> MkHover
    BuildViews --> MkMuted
    BuildViews --> MkDecimated
    
    BaseGlyph --> SetBase
    MkSelection --> SetBase
    MkNonselection --> SetBase
    MkHover --> SetBase
    MkMuted --> SetBase
    MkDecimated --> SetBase
    
    SetBase --> SetData
```

**Glyph Mode Creation:**

The renderer creates different glyph instances for visual states:

- **Base glyph**: Primary visual specification from `model.glyph`
- **Selection glyph**: Rendered for selected data points (default: same as base)
- **Nonselection glyph**: Rendered for non-selected points (default: 20% alpha)
- **Hover glyph**: Rendered when hovering (optional, requires `HoverTool`)
- **Muted glyph**: Rendered when renderer is muted (default: 20% alpha)
- **Decimated glyph**: Used during LOD (30% alpha gray)

Sources: [bokehjs/src/lib/models/renderers/glyph_renderer.ts:87-146](), [bokehjs/src/lib/models/renderers/glyph_renderer.ts:36-54]()

### Data Setting

The `set_data()` method prepares all glyph views with data from the source:

```mermaid
graph TB
    SetData["set_data(source, all_indices, indices?)"]
    
    UpdateViews["Update all glyph views:<br/>glyph, decimated_glyph,<br/>selection_glyph, etc."]
    
    SetVisuals["set_visuals()"]
    UpdateMask["_update_masked_indices()"]
    CreateDecimated["Create decimated indices<br/>(every lod_factor points)"]
    InvalidateRanges["Invalidate data ranges"]
    
    SetData --> UpdateViews
    UpdateViews --> SetVisuals
    SetVisuals --> UpdateMask
    UpdateMask --> CreateDecimated
    CreateDecimated --> InvalidateRanges
```

**Parameters:**
- `source`: The `ColumnDataSource` to read from
- `all_indices`: The set of indices to consider (from view filter)
- `indices`: Optional specific indices for partial updates (patching)

Sources: [bokehjs/src/lib/models/renderers/glyph_renderer.ts:251-276]()

### Rendering

The `render()` method selects which glyph view to use based on current state:

```mermaid
graph TB
    Render["render(ctx, indices)"]
    
    CheckVisible["visible?"]
    CheckLOD["LOD active?"]
    CheckMuted["muted?"]
    CheckSelection["has selection?"]
    CheckHover["inspected indices?"]
    
    RenderDecimated["Render decimated_glyph"]
    RenderMuted["Render muted_glyph"]
    RenderNonselection["Render nonselection_glyph<br/>(non-selected indices)"]
    RenderSelection["Render selection_glyph<br/>(selected indices)"]
    RenderBase["Render glyph<br/>(all indices)"]
    RenderHover["Render hover_glyph<br/>(over nonselection/selection)"]
    
    Render --> CheckVisible
    CheckVisible -->|no| End["return"]
    CheckVisible -->|yes| CheckLOD
    CheckLOD -->|yes| RenderDecimated
    CheckLOD -->|no| CheckMuted
    CheckMuted -->|yes| RenderMuted
    CheckMuted -->|no| CheckSelection
    CheckSelection -->|yes| RenderNonselection
    RenderNonselection --> RenderSelection
    RenderSelection --> CheckHover
    CheckSelection -->|no| RenderBase
    RenderBase --> CheckHover
    CheckHover -->|yes| RenderHover
    CheckHover -->|no| End
    RenderHover --> End
```

**Rendering Logic:**

1. **LOD (Level of Detail)**: When `lod_started` is true, render only `decimated` indices with `decimated_glyph`
2. **Muted**: If `model.muted`, render all with `muted_glyph`
3. **Selection**: If data source has selection:
   - Render non-selected indices with `nonselection_glyph`
   - Render selected indices with `selection_glyph`
4. **Hover**: If `hover_glyph` exists and indices are inspected, render those with `hover_glyph`
5. **Base**: Otherwise, render all indices with base `glyph`

Sources: [bokehjs/src/lib/models/renderers/glyph_renderer.ts:327-430]()

## Selection States and Visual Modes

The glyph renderer supports five distinct visual states, each with its own glyph instance. This enables rich visual feedback during user interaction.

### Default Glyph Specifications

```mermaid
graph LR
    BaseGlyph["Base Glyph<br/>User specified"]
    
    Auto["'auto' mode"]
    Custom["Custom Glyph"]
    
    SelectionDefault["selection_defaults<br/>fill: {}, line: {}"]
    NonselectionDefault["nonselection_defaults<br/>fill: {fill_alpha: 0.2}<br/>line: {}"]
    MutedDefault["muted_defaults<br/>fill: {fill_alpha: 0.2}<br/>line: {}"]
    DecimatedDefault["decimated_defaults<br/>fill: {fill_alpha: 0.3, fill_color: 'grey'}<br/>line: {line_alpha: 0.3, line_color: 'grey'}"]
    
    BaseGlyph --> Auto
    BaseGlyph --> Custom
    
    Auto --> SelectionDefault
    Auto --> NonselectionDefault
    Auto --> MutedDefault
    Auto --> DecimatedDefault
```

**Glyph Mode Configuration:**

| Glyph Mode | Model Property | Default Behavior | Purpose |
|------------|---------------|------------------|---------|
| Base | `glyph` | User-specified | Normal rendering |
| Selection | `selection_glyph` | "auto" → same as base | Highlight selected data |
| Nonselection | `nonselection_glyph` | "auto" → 20% alpha | Dim non-selected data |
| Hover | `hover_glyph` | null (optional) | Highlight hovered data |
| Muted | `muted_glyph` | "auto" → 20% alpha | Show muted state |
| Decimated | (internal) | 30% alpha gray | LOD rendering |

Sources: [bokehjs/src/lib/models/renderers/glyph_renderer.ts:31-54](), [bokehjs/src/lib/models/renderers/glyph_renderer.ts:101-136]()

### Selection Rendering Example

When a selection is active, the renderer must draw both selected and non-selected data:

```mermaid
graph TB
    HasSelection["Selection active?"]
    
    ComputeSelected["selected = all_indices ∩<br/>data_source.selected.indices"]
    ComputeNonselected["nonselected = all_indices -<br/>selected"]
    
    RenderNonselected["nonselection_glyph.render()<br/>with nonselected indices"]
    RenderSelected["selection_glyph.render()<br/>with selected indices"]
    
    HasSelection -->|yes| ComputeSelected
    ComputeSelected --> ComputeNonselected
    ComputeNonselected --> RenderNonselected
    RenderNonselected --> RenderSelected
    
    HasSelection -->|no| RenderBase["glyph.render()<br/>with all_indices"]
```

Sources: [bokehjs/src/lib/models/renderers/glyph_renderer.ts:327-430]()

## Hit Testing and Geometry

Glyphs support hit testing to determine which data points are under a cursor position or within a selection geometry. This enables interactive tools like `HoverTool`, `TapTool`, and `BoxSelectTool`.

### Hit Test Flow

```mermaid
graph TB
    Tool["Tool generates geometry"]
    
    PointGeom["PointGeometry<br/>{type: 'point', sx, sy}"]
    SpanGeom["SpanGeometry<br/>{type: 'span', direction, sx, sy}"]
    RectGeom["RectGeometry<br/>{type: 'rect', sx0, sy0, sx1, sy1}"]
    PolyGeom["PolyGeometry<br/>{type: 'poly', sx, sy}"]
    
    HitTest["glyph.hit_test(geometry)"]
    
    Selection["Selection<br/>{indices: [...],<br/>line_indices: [...],<br/>multiline_indices: {...},<br/>image_indices: [...]}"]
    
    Tool --> PointGeom
    Tool --> SpanGeom
    Tool --> RectGeom
    Tool --> PolyGeom
    
    PointGeom --> HitTest
    SpanGeom --> HitTest
    RectGeom --> HitTest
    PolyGeom --> HitTest
    
    HitTest --> Selection
```

**Geometry Types:**

| Type | Fields | Used By |
|------|--------|---------|
| `point` | `sx, sy` | `HoverTool` (mouse mode), `TapTool` |
| `span` | `direction, sx, sy` | `HoverTool` (vline/hline mode) |
| `rect` | `sx0, sy0, sx1, sy1` | `BoxSelectTool`, `LassoSelectTool` |
| `poly` | `sx: number[], sy: number[]` | `PolySelectTool` |

**Selection Structure:**

- `indices`: Regular data point indices (for scatter, circle, etc.)
- `line_indices`: Segment indices for line/multi-line glyphs
- `multiline_indices`: Map of line index to segment indices
- `image_indices`: Array of `{index, i, j, flat_index}` for image glyphs

Sources: [bokehjs/src/lib/models/renderers/glyph_renderer.ts:432-489](), [bokehjs/src/lib/core/geometry.ts]()

### Image Glyph Hit Testing

Image glyphs have specialized hit testing that returns pixel coordinates within the image:

```mermaid
graph TB
    PointGeom["Point Geometry<br/>(sx, sy)"]
    
    Transform["Transform screen → data<br/>using scales"]
    
    CheckBounds["Check if point inside<br/>image bounds"]
    
    ComputePixel["Compute pixel indices<br/>(i, j) and flat_index"]
    
    ImageIndex["ImageIndex:<br/>{index, i, j, flat_index}"]
    
    PointGeom --> Transform
    Transform --> CheckBounds
    CheckBounds -->|inside| ComputePixel
    CheckBounds -->|outside| NoHit["null"]
    ComputePixel --> ImageIndex
```

**ImageIndex Structure:**
- `index`: Which image in the data array (for multiple images)
- `i`: Column index within the image
- `j`: Row index within the image  
- `flat_index`: Flattened array index (for 1D representation)

Sources: [bokehjs/src/lib/models/glyphs/image_base.ts:133-236](), [bokehjs/src/lib/models/selections/selection.ts]()

## GraphRenderer Architecture

`GraphRenderer` is a specialized renderer for network graphs, composed of two separate `GlyphRenderer` instances for nodes and edges, with a `LayoutProvider` controlling positions.

```mermaid
graph TB
    GraphRenderer["GraphRenderer"]
    
    NodeRenderer["node_renderer<br/>GlyphRenderer"]
    EdgeRenderer["edge_renderer<br/>GlyphRenderer"]
    
    LayoutProvider["layout_provider"]
    StaticLayout["StaticLayoutProvider<br/>graph_layout: Map"]
    
    NodeGlyph["Node Glyph<br/>(e.g., Circle)"]
    EdgeGlyph["Edge Glyph<br/>(e.g., MultiLine)"]
    
    NodeSource["Node ColumnDataSource<br/>data.index = node IDs"]
    EdgeSource["Edge ColumnDataSource<br/>data.start = [...],<br/>data.end = [...]"]
    
    GraphRenderer --> NodeRenderer
    GraphRenderer --> EdgeRenderer
    GraphRenderer --> LayoutProvider
    
    LayoutProvider --> StaticLayout
    
    NodeRenderer --> NodeGlyph
    NodeRenderer --> NodeSource
    
    EdgeRenderer --> EdgeGlyph
    EdgeRenderer --> EdgeSource
    
    StaticLayout --> NodeSource
    StaticLayout --> EdgeSource
```

**Key Components:**

| Component | Purpose |
|-----------|---------|
| `node_renderer` | Renders graph nodes (typically circles or markers) |
| `edge_renderer` | Renders graph edges (typically lines or multi-lines) |
| `layout_provider` | Computes x, y positions for nodes from graph structure |
| `selection_policy` | Controls how node/edge selections interact |
| `inspection_policy` | Controls how hover inspection works |

### Layout Provider

The layout provider translates graph structure (node IDs and edges) into spatial coordinates:

```mermaid
graph LR
    GraphLayout["graph_layout<br/>Map&lt;NodeID, [x, y]&gt;"]
    
    NodeX["node x positions"]
    NodeY["node y positions"]
    
    EdgeStart["edge start IDs"]
    EdgeEnd["edge end IDs"]
    
    EdgeX["edge xs: [[x0, x1], ...]"]
    EdgeY["edge ys: [[y0, y1], ...]"]
    
    GraphLayout --> NodeX
    GraphLayout --> NodeY
    GraphLayout --> EdgeStart
    GraphLayout --> EdgeEnd
    
    EdgeStart --> EdgeX
    EdgeEnd --> EdgeX
    EdgeStart --> EdgeY
    EdgeEnd --> EdgeY
```

Sources: [bokehjs/src/lib/models/renderers/graph_renderer.ts:1-148]()

### Graph Selection Policies

Graph selections can propagate between nodes and edges:

| Policy | Behavior |
|--------|----------|
| `NodesOnly` | Only nodes can be selected |
| `NodesAndLinkedEdges` | Selecting a node selects connected edges |
| `EdgesAndLinkedNodes` | Selecting an edge selects its endpoint nodes |

Sources: [bokehjs/src/lib/models/graphs/layout_provider.ts](), [bokehjs/src/lib/models/graphs/graph_hit_test_policy.ts]()

## Multi-Backend Support

Glyphs can render to three different backends: Canvas 2D, WebGL, and SVG. Each glyph view implements rendering for available backends.

```mermaid
graph TB
    GlyphView["GlyphView"]
    
    Render2D["_render(ctx, indices, data)"]
    RenderWebGL["_render_webgl?(ctx, indices, data)"]
    
    Canvas2D["Canvas 2D Context<br/>CanvasRenderingContext2D"]
    WebGLContext["WebGL Context<br/>regl_wrapper"]
    SVGContext["SVG Context<br/>SVGRenderingContext2D"]
    
    GlyphView --> Render2D
    GlyphView --> RenderWebGL
    
    Render2D --> Canvas2D
    Render2D --> SVGContext
    
    RenderWebGL --> WebGLContext
```

**Backend Characteristics:**

| Backend | Implementation | Use Case | Glyph Support |
|---------|---------------|----------|---------------|
| Canvas 2D | Standard HTML5 Canvas API | Default, universal | All glyphs |
| SVG | Custom SVG DOM generation | Vector export, print | Most glyphs |
| WebGL | REGL wrapper over WebGL | Large datasets (>10k points) | Markers, lines, limited |

**WebGL Rendering:**

Only certain glyphs have WebGL implementations for performance with large datasets:
- Markers (Circle, Scatter, etc.)
- Line, MultiLine
- Patches (limited)

Sources: [bokehjs/src/lib/models/glyphs/glyph.ts](), [bokehjs/src/lib/models/canvas/canvas.ts:30-62](), [bokehjs/src/lib/core/util/svg.ts]()

## View Conversion and Filtering

The renderer uses a `CDSView` to filter data before rendering. The view can be subset further at render time:

```mermaid
graph LR
    AllIndices["all_indices<br/>(from CDSView)"]
    
    ConvertFull["convert_indices_from_subset()"]
    ConvertSubset["convert_selection_to_subset()"]
    
    FullIndices["Indices in full dataset"]
    SubsetIndices["Indices in subset"]
    
    AllIndices --> ConvertFull
    AllIndices --> ConvertSubset
    
    ConvertFull --> FullIndices
    ConvertSubset --> SubsetIndices
```

**Index Conversion:**

When a `CDSView` filters data, indices must be converted:
- `convert_indices_from_subset()`: subset indices → full dataset indices
- `convert_selection_to_subset()`: selection in full dataset → subset indices

This ensures tools can select data in the full dataset while rendering only views the filtered subset.

Sources: [bokehjs/src/lib/models/renderers/glyph_renderer.ts:491-505]()

## Performance Optimizations

The glyph renderer includes several optimizations for large datasets:

### Level of Detail (LOD)

When panning/zooming with many glyphs, LOD temporarily renders a decimated subset:

- **Trigger**: Set `lod_started = true` when interaction begins
- **Decimation**: Render every Nth point (controlled by `plot.lod_factor`)
- **Visual**: Uses `decimated_glyph` (gray, low alpha)
- **Reset**: Set `lod_started = false` when interaction ends

### Incremental Updates

The `set_data()` method accepts an optional `indices` parameter for partial updates:

```typescript
async set_data(source, all_indices, indices?: number[]): Promise<void>
```

When `indices` is provided (e.g., from patching), only those data points are updated, avoiding full re-computation.

### Masking

The `mask_data()` method removes out-of-range points before rendering:

```mermaid
graph LR
    AllIndices["all_indices"]
    
    MaskData["glyph.mask_data()<br/>Check against frame bounds"]
    
    MaskedIndices["masked indices<br/>(visible only)"]
    
    Render["render(ctx, masked)"]
    
    AllIndices --> MaskData
    MaskData --> MaskedIndices
    MaskedIndices --> Render
```

This prevents wasting effort on data points outside the visible frame.

Sources: [bokehjs/src/lib/models/renderers/glyph_renderer.ts:238-242](), [bokehjs/src/lib/models/renderers/glyph_renderer.ts:268-273](), [bokehjs/src/lib/models/glyphs/glyph.ts]()

---

Sources: [bokehjs/src/lib/models/renderers/glyph_renderer.ts:1-595](), [bokehjs/src/lib/models/renderers/graph_renderer.ts:1-148](), [bokehjs/src/lib/models/glyphs/image_base.ts:1-300](), [bokehjs/src/lib/models/selections/selection.ts:1-200](), [bokehjs/test/integration/regressions.ts:1-1500](), [bokehjs/test/unit/regressions.ts:1-1000]()

---

# Page: Interaction and Tool System

# Event and Interaction System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bokehjs/src/less/icons.less](bokehjs/src/less/icons.less)
- [bokehjs/src/less/icons/open.svg](bokehjs/src/less/icons/open.svg)
- [bokehjs/src/lib/core/dom.ts](bokehjs/src/lib/core/dom.ts)
- [bokehjs/src/lib/core/dom_view.ts](bokehjs/src/lib/core/dom_view.ts)
- [bokehjs/src/lib/core/enums.ts](bokehjs/src/lib/core/enums.ts)
- [bokehjs/src/lib/core/hittest.ts](bokehjs/src/lib/core/hittest.ts)
- [bokehjs/src/lib/core/util/canvas.ts](bokehjs/src/lib/core/util/canvas.ts)
- [bokehjs/src/lib/core/util/eq.ts](bokehjs/src/lib/core/util/eq.ts)
- [bokehjs/src/lib/core/util/svg.ts](bokehjs/src/lib/core/util/svg.ts)
- [bokehjs/src/lib/core/util/templating.ts](bokehjs/src/lib/core/util/templating.ts)
- [bokehjs/src/lib/core/view_manager.ts](bokehjs/src/lib/core/view_manager.ts)
- [bokehjs/src/lib/models/annotations/contour_color_bar.ts](bokehjs/src/lib/models/annotations/contour_color_bar.ts)
- [bokehjs/src/lib/models/callbacks/open_url.ts](bokehjs/src/lib/models/callbacks/open_url.ts)
- [bokehjs/src/lib/models/canvas/canvas.ts](bokehjs/src/lib/models/canvas/canvas.ts)
- [bokehjs/src/lib/models/dom/dom_element.ts](bokehjs/src/lib/models/dom/dom_element.ts)
- [bokehjs/src/lib/models/glyphs/block.ts](bokehjs/src/lib/models/glyphs/block.ts)
- [bokehjs/src/lib/models/glyphs/image.ts](bokehjs/src/lib/models/glyphs/image.ts)
- [bokehjs/src/lib/models/glyphs/image_base.ts](bokehjs/src/lib/models/glyphs/image_base.ts)
- [bokehjs/src/lib/models/glyphs/image_rgba.ts](bokehjs/src/lib/models/glyphs/image_rgba.ts)
- [bokehjs/src/lib/models/glyphs/image_stack.ts](bokehjs/src/lib/models/glyphs/image_stack.ts)
- [bokehjs/src/lib/models/glyphs/index.ts](bokehjs/src/lib/models/glyphs/index.ts)
- [bokehjs/src/lib/models/glyphs/step.ts](bokehjs/src/lib/models/glyphs/step.ts)
- [bokehjs/src/lib/models/glyphs/webgl/step.ts](bokehjs/src/lib/models/glyphs/webgl/step.ts)
- [bokehjs/src/lib/models/layouts/layout_dom.ts](bokehjs/src/lib/models/layouts/layout_dom.ts)
- [bokehjs/src/lib/models/plots/plot_canvas.ts](bokehjs/src/lib/models/plots/plot_canvas.ts)
- [bokehjs/src/lib/models/plots/range_manager.ts](bokehjs/src/lib/models/plots/range_manager.ts)
- [bokehjs/src/lib/models/renderers/composite_renderer.ts](bokehjs/src/lib/models/renderers/composite_renderer.ts)
- [bokehjs/src/lib/models/renderers/contour_renderer.ts](bokehjs/src/lib/models/renderers/contour_renderer.ts)
- [bokehjs/src/lib/models/renderers/glyph_renderer.ts](bokehjs/src/lib/models/renderers/glyph_renderer.ts)
- [bokehjs/src/lib/models/renderers/graph_renderer.ts](bokehjs/src/lib/models/renderers/graph_renderer.ts)
- [bokehjs/src/lib/models/renderers/renderer.ts](bokehjs/src/lib/models/renderers/renderer.ts)
- [bokehjs/src/lib/models/selections/selection.ts](bokehjs/src/lib/models/selections/selection.ts)
- [bokehjs/src/lib/models/tools/actions/action_tool.ts](bokehjs/src/lib/models/tools/actions/action_tool.ts)
- [bokehjs/src/lib/models/tools/actions/save_tool.ts](bokehjs/src/lib/models/tools/actions/save_tool.ts)
- [bokehjs/src/lib/models/tools/inspectors/hover_tool.ts](bokehjs/src/lib/models/tools/inspectors/hover_tool.ts)
- [bokehjs/src/lib/models/ui/icons/builtin_icon.ts](bokehjs/src/lib/models/ui/icons/builtin_icon.ts)
- [bokehjs/src/lib/models/ui/icons/svg_icon.ts](bokehjs/src/lib/models/ui/icons/svg_icon.ts)
- [bokehjs/src/lib/models/ui/icons/tabler_icon.ts](bokehjs/src/lib/models/ui/icons/tabler_icon.ts)
- [bokehjs/src/lib/models/ui/pane.ts](bokehjs/src/lib/models/ui/pane.ts)
- [bokehjs/src/lib/models/ui/styled_element.ts](bokehjs/src/lib/models/ui/styled_element.ts)
- [bokehjs/src/lib/models/ui/ui_element.ts](bokehjs/src/lib/models/ui/ui_element.ts)
- [bokehjs/test/baselines/linux/Bug__in_issue_#12412__displays_canvas_step_glyph_with_incorrect_alpha.blf](bokehjs/test/baselines/linux/Bug__in_issue_#12412__displays_canvas_step_glyph_with_incorrect_alpha.blf)
- [bokehjs/test/baselines/linux/Bug__in_issue_#12412__displays_canvas_step_glyph_with_incorrect_alpha.png](bokehjs/test/baselines/linux/Bug__in_issue_#12412__displays_canvas_step_glyph_with_incorrect_alpha.png)
- [bokehjs/test/baselines/linux/Bug__in_issue_#12430__doesn't_correctly_show_selected_indices_of_Step_glyph.blf](bokehjs/test/baselines/linux/Bug__in_issue_#12430__doesn't_correctly_show_selected_indices_of_Step_glyph.blf)
- [bokehjs/test/baselines/linux/Bug__in_issue_#12430__doesn't_correctly_show_selected_indices_of_Step_glyph.png](bokehjs/test/baselines/linux/Bug__in_issue_#12430__doesn't_correctly_show_selected_indices_of_Step_glyph.png)
- [bokehjs/test/baselines/linux/Bug__in_issue_#14168__doesn't_allow_to_add_multiple_TileRenderer_instances_to_a_plot.blf](bokehjs/test/baselines/linux/Bug__in_issue_#14168__doesn't_allow_to_add_multiple_TileRenderer_instances_to_a_plot.blf)
- [bokehjs/test/baselines/linux/Bug__in_issue_#14168__doesn't_allow_to_add_multiple_TileRenderer_instances_to_a_plot.png](bokehjs/test/baselines/linux/Bug__in_issue_#14168__doesn't_allow_to_add_multiple_TileRenderer_instances_to_a_plot.png)
- [bokehjs/test/baselines/linux/Bug__in_issue_#14458__doesn't_allow_to_update_layout_children_without_removing_them_from_DOM.blf](bokehjs/test/baselines/linux/Bug__in_issue_#14458__doesn't_allow_to_update_layout_children_without_removing_them_from_DOM.blf)
- [bokehjs/test/baselines/linux/Bug__in_issue_#14458__doesn't_allow_to_update_layout_children_without_removing_them_from_DOM.png](bokehjs/test/baselines/linux/Bug__in_issue_#14458__doesn't_allow_to_update_layout_children_without_removing_them_from_DOM.png)
- [bokehjs/test/baselines/linux/Bug__in_issue_#14602__doesn't_allow_to_correctly_export_plots_with_inner_plots.blf](bokehjs/test/baselines/linux/Bug__in_issue_#14602__doesn't_allow_to_correctly_export_plots_with_inner_plots.blf)
- [bokehjs/test/baselines/linux/Bug__in_issue_#14602__doesn't_allow_to_correctly_export_plots_with_inner_plots.png](bokehjs/test/baselines/linux/Bug__in_issue_#14602__doesn't_allow_to_correctly_export_plots_with_inner_plots.png)
- [bokehjs/test/baselines/linux/Bug__in_issue_#14750__doesn't_allow_to_render_Block_glyph_with_reversed_axes.blf](bokehjs/test/baselines/linux/Bug__in_issue_#14750__doesn't_allow_to_render_Block_glyph_with_reversed_axes.blf)
- [bokehjs/test/baselines/linux/Bug__in_issue_#14750__doesn't_allow_to_render_Block_glyph_with_reversed_axes.png](bokehjs/test/baselines/linux/Bug__in_issue_#14750__doesn't_allow_to_render_Block_glyph_with_reversed_axes.png)
- [bokehjs/test/baselines/linux/Glyph_models__should_support_Step.png](bokehjs/test/baselines/linux/Glyph_models__should_support_Step.png)
- [bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_NaN.png](bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_NaN.png)
- [bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_pad_after.blf](bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_pad_after.blf)
- [bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_pad_after.png](bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_pad_after.png)
- [bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_pad_before.blf](bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_pad_before.blf)
- [bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_pad_before.png](bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_pad_before.png)
- [bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_pad_before_and_pad_after.blf](bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_pad_before_and_pad_after.blf)
- [bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_pad_before_and_pad_after.png](bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_pad_before_and_pad_after.png)
- [bokehjs/test/baselines/linux/Icons__should_support_all_icons_defined_in_less_icons.less.png](bokehjs/test/baselines/linux/Icons__should_support_all_icons_defined_in_less_icons.less.png)
- [bokehjs/test/baselines/linux/Tools__should_support_SaveTool's_setup_menu.png](bokehjs/test/baselines/linux/Tools__should_support_SaveTool's_setup_menu.png)
- [bokehjs/test/integration/glyphs/glyphs.ts](bokehjs/test/integration/glyphs/glyphs.ts)
- [bokehjs/test/integration/regressions.ts](bokehjs/test/integration/regressions.ts)
- [bokehjs/test/unit/core/dom.ts](bokehjs/test/unit/core/dom.ts)
- [bokehjs/test/unit/core/enums.ts](bokehjs/test/unit/core/enums.ts)
- [bokehjs/test/unit/core/hittest.ts](bokehjs/test/unit/core/hittest.ts)
- [bokehjs/test/unit/core/util/eq.ts](bokehjs/test/unit/core/util/eq.ts)
- [bokehjs/test/unit/core/util/templating.ts](bokehjs/test/unit/core/util/templating.ts)
- [bokehjs/test/unit/core/view.ts](bokehjs/test/unit/core/view.ts)
- [bokehjs/test/unit/models/callbacks/openurl.ts](bokehjs/test/unit/models/callbacks/openurl.ts)
- [bokehjs/test/unit/models/renderers/glyph_renderer.ts](bokehjs/test/unit/models/renderers/glyph_renderer.ts)
- [bokehjs/test/unit/models/ui/ui_element.ts](bokehjs/test/unit/models/ui/ui_element.ts)
- [bokehjs/test/unit/regressions.ts](bokehjs/test/unit/regressions.ts)
- [docs/bokeh/source/docs/reference/models/glyphs/ngon.rst](docs/bokeh/source/docs/reference/models/glyphs/ngon.rst)
- [docs/bokeh/source/docs/releases/3.9.0.rst](docs/bokeh/source/docs/releases/3.9.0.rst)
- [docs/bokeh/source/docs/user_guide/basic/areas.rst](docs/bokeh/source/docs/user_guide/basic/areas.rst)
- [src/bokeh/core/enums.py](src/bokeh/core/enums.py)
- [src/bokeh/models/glyphs.py](src/bokeh/models/glyphs.py)
- [src/bokeh/models/tools.py](src/bokeh/models/tools.py)
- [src/bokeh/plotting/glyph_api.py](src/bokeh/plotting/glyph_api.py)
- [tests/baselines/defaults.json5](tests/baselines/defaults.json5)
- [tests/unit/bokeh/core/test_enums.py](tests/unit/bokeh/core/test_enums.py)
- [tests/unit/bokeh/models/test_glyphs.py](tests/unit/bokeh/models/test_glyphs.py)

</details>



This document explains BokehJS's event and interaction system, which handles user input (mouse, touch, keyboard) and routes it to appropriate tools and renderers. This system powers all interactive features in Bokeh plots.

For layout and sizing concerns, see [Layout System](#2.4). For rendering concerns, see [Rendering Pipeline](#2.2).

## Purpose and Scope

The event and interaction system consists of:
- **UIEventBus**: Central event router that manages event signals and dispatches to tools
- **UIGestures**: Low-level gesture recognition (tap, pan, pinch, rotate, move)
- **Hit testing**: Determining which plot elements are under the cursor
- **Tool integration**: How tools subscribe to and handle events
- **Touch action management**: Browser touch behavior configuration

## Architecture Overview

```mermaid
graph TB
    subgraph "Browser Events"
        MOUSE["Mouse Events<br/>click, mousedown, etc"]
        TOUCH["Touch Events<br/>touchstart, touchmove, etc"]
        WHEEL["Wheel Events"]
        KEY["Keyboard Events"]
    end
    
    subgraph "Gesture Recognition"
        UIGESTURES["UIGestures<br/>bokehjs/src/lib/core/ui_gestures.ts"]
        UIGESTURES_TAP["tap recognition"]
        UIGESTURES_PAN["pan recognition"]
        UIGESTURES_PINCH["pinch recognition"]
        UIGESTURES_ROTATE["rotate recognition"]
        UIGESTURES_MOVE["move tracking"]
    end
    
    subgraph "Event Bus"
        UIEVENTBUS["UIEventBus<br/>bokehjs/src/lib/core/ui_events.ts"]
        SIGNALS["UISignals<br/>pan_start, pan, tap, etc"]
    end
    
    subgraph "Event Consumers"
        TOOLS["Tools<br/>PanTool, WheelZoomTool, etc"]
        RENDERERS["Renderers<br/>hit testing & interaction"]
        HITTEST["Hit Testing<br/>hit_test_plot()<br/>hit_test_frame()<br/>hit_test_renderers()"]
    end
    
    subgraph "Canvas Layer"
        CANVAS["CanvasView<br/>bokehjs/src/lib/models/canvas/canvas.ts"]
        EVENTS_EL["events_el<br/>DOM element"]
    end
    
    MOUSE --> EVENTS_EL
    TOUCH --> EVENTS_EL
    WHEEL --> EVENTS_EL
    KEY --> EVENTS_EL
    
    EVENTS_EL --> UIGESTURES
    UIGESTURES --> UIGESTURES_TAP
    UIGESTURES --> UIGESTURES_PAN
    UIGESTURES --> UIGESTURES_PINCH
    UIGESTURES --> UIGESTURES_ROTATE
    UIGESTURES --> UIGESTURES_MOVE
    
    UIGESTURES_TAP --> UIEVENTBUS
    UIGESTURES_PAN --> UIEVENTBUS
    UIGESTURES_PINCH --> UIEVENTBUS
    UIGESTURES_ROTATE --> UIEVENTBUS
    UIGESTURES_MOVE --> UIEVENTBUS
    
    WHEEL --> UIEVENTBUS
    KEY --> UIEVENTBUS
    
    UIEVENTBUS --> SIGNALS
    SIGNALS --> TOOLS
    SIGNALS --> RENDERERS
    
    UIEVENTBUS --> HITTEST
    HITTEST --> RENDERERS
```

**Diagram: Event Flow from Browser to Tools and Renderers**

Sources: [bokehjs/src/lib/core/ui_events.ts:1-700](), [bokehjs/src/lib/models/canvas/canvas.ts:75-242]()

## UIEventBus: Central Event Router

The `UIEventBus` class is the hub for all user interaction events. It receives gesture events from `UIGestures` and low-level events directly, then emits typed signals that tools and renderers subscribe to.

### Core Components

```mermaid
graph LR
    subgraph "UIEventBus Class"
        SIGNALS["Event Signals"]
        HITTEST_METHODS["Hit Test Methods"]
        CURSOR["Cursor Management"]
        TOOL_REGISTRY["Tool Registry"]
    end
    
    subgraph "Signals"
        PAN_START["pan_start: UISignal"]
        PAN["pan: UISignal"]
        PAN_END["pan_end: UISignal"]
        TAP["tap: UISignal"]
        DOUBLETAP["doubletap: UISignal"]
        MOVE_ENTER["move_enter: UISignal"]
        MOVE["move: UISignal"]
        MOVE_EXIT["move_exit: UISignal"]
        SCROLL["scroll: UISignal"]
        KEYDOWN["keydown: UISignal"]
        KEYUP["keyup: UISignal"]
    end
    
    SIGNALS --> PAN_START
    SIGNALS --> PAN
    SIGNALS --> PAN_END
    SIGNALS --> TAP
    SIGNALS --> DOUBLETAP
    SIGNALS --> MOVE_ENTER
    SIGNALS --> MOVE
    SIGNALS --> MOVE_EXIT
    SIGNALS --> SCROLL
    SIGNALS --> KEYDOWN
    SIGNALS --> KEYUP
```

**Diagram: UIEventBus Signal Types**

The event bus is created by `CanvasView` and bound to the `events_el` element:

| Property | Type | Purpose |
|----------|------|---------|
| `hit_area` | `HTMLElement` | The DOM element that receives events (`canvas_view.events_el`) |
| `ui_gestures` | `UIGestures` | Gesture recognizer instance |
| `_tools` | `ViewStorage<ToolLike<Tool>>` | Registry of tool views |
| Signal properties | `UISignal<EventType>` | Typed signals for each event type |

Sources: [bokehjs/src/lib/core/ui_events.ts:111-188](), [bokehjs/src/lib/models/canvas/canvas.ts:86-102]()

### Event Signal Structure

Each `UISignal` emits events with this structure:

```typescript
{
  tool: ToolLike<Tool> | null,  // Active tool handling the event
  e: EventType                   // The typed event data
}
```

Event data types include:

| Event Type | Key Properties | Source |
|------------|----------------|--------|
| `PanEvent` | `type, sx, sy, dx, dy, modifiers, native` | Drag gestures |
| `TapEvent` | `type, sx, sy, modifiers, native` | Clicks, presses |
| `MoveEvent` | `type, sx, sy, modifiers, native` | Mouse movement |
| `ScrollEvent` | `type, sx, sy, delta, modifiers, native` | Wheel events |
| `PinchEvent` | `type, sx, sy, scale, modifiers, native` | Two-finger pinch |
| `RotateEvent` | `type, sx, sy, rotation, modifiers, native` | Two-finger rotate |
| `KeyEvent` | `type, key, modifiers, native` | Keyboard events |

Sources: [bokehjs/src/lib/core/ui_events.ts:16-106]()

## Gesture Recognition

The `UIGestures` class converts low-level mouse/touch events into high-level gestures. It handles:

- **Tap recognition**: Single tap vs double tap vs press (long tap)
- **Pan recognition**: Drag operations with start/move/end phases
- **Pinch recognition**: Two-finger scaling gestures
- **Rotate recognition**: Two-finger rotation gestures
- **Move tracking**: Hover and cursor movement

### Gesture Event Lifecycle

```mermaid
sequenceDiagram
    participant Browser
    participant EventsEl as events_el
    participant Gestures as UIGestures
    participant EventBus as UIEventBus
    participant Tool
    
    Browser->>EventsEl: mousedown
    EventsEl->>Gestures: _mouse_down()
    Gestures->>Gestures: Track pointer state
    
    Browser->>EventsEl: mousemove
    EventsEl->>Gestures: _mouse_move()
    Gestures->>Gestures: Check if pan started
    Gestures->>EventBus: on_pan_start(event)
    EventBus->>EventBus: _trigger(pan_start)
    EventBus->>Tool: on_pan_start(event)
    
    Browser->>EventsEl: mousemove (continued)
    Gestures->>EventBus: on_pan(event)
    EventBus->>Tool: on_pan(event)
    
    Browser->>EventsEl: mouseup
    EventsEl->>Gestures: _mouse_up()
    Gestures->>EventBus: on_pan_end(event)
    EventBus->>Tool: on_pan_end(event)
```

**Diagram: Pan Gesture Lifecycle**

Sources: [bokehjs/src/lib/core/ui_events.ts:156-167]()

## Hit Testing

Hit testing determines which plot and renderers are under a given screen coordinate. The `UIEventBus` provides three hit testing methods:

### Hit Test Methods

| Method | Purpose | Returns |
|--------|---------|---------|
| `hit_test_plot(sx, sy)` | Find which plot contains the point | `PlotView \| null` |
| `hit_test_frame(plot_view, sx, sy)` | Check if point is inside plot frame | `boolean` |
| `hit_test_renderers(plot_view, sx, sy)` | Find renderers under the point | `RendererView[]` |

```mermaid
graph TB
    EVENT["User Event<br/>sx, sy coordinates"]
    
    HIT_PLOT["hit_test_plot(sx, sy)"]
    HIT_FRAME["hit_test_frame(plot_view, sx, sy)"]
    HIT_RENDERERS["hit_test_renderers(plot_view, sx, sy)"]
    
    PLOT_BBOX["Check plot_view.bbox.contains(sx, sy)"]
    FRAME_BBOX["Check frame.bbox.contains(sx, sy)"]
    RENDERER_CHECK["For each renderer:<br/>renderer.interactive_hit(sx, sy)"]
    
    EVENT --> HIT_PLOT
    HIT_PLOT --> PLOT_BBOX
    PLOT_BBOX --> |"found plot"| HIT_FRAME
    PLOT_BBOX --> |"found plot"| HIT_RENDERERS
    
    HIT_FRAME --> FRAME_BBOX
    HIT_RENDERERS --> RENDERER_CHECK
```

**Diagram: Hit Testing Flow**

The `hit_test_renderers` method iterates through renderers in reverse order (top-to-bottom) and calls their `interactive_hit` method:

```typescript
hit_test_renderers(plot_view: PlotView, sx: number, sy: number): RendererView[] {
  const collected = []
  for (const view of reversed(plot_view.all_renderer_views)) {
    if (view.interactive_hit?.(sx, sy) ?? false) {
      collected.push(view)
    }
  }
  return collected
}
```

Sources: [bokehjs/src/lib/core/ui_events.ts:212-240]()

## Event Interfaces and Tool Integration

Tools implement specific interfaces to receive events. The system provides type guards to check which events a tool supports.

### Event Handler Interfaces

```mermaid
graph TB
    TOOL["Tool/RendererView"]
    
    subgraph "Event Interfaces"
        TAPABLE["Tapable<br/>on_tap()<br/>on_doubletap?()<br/>on_press?()<br/>on_pressup?()"]
        MOVEABLE["Moveable<br/>on_enter()<br/>on_move()<br/>on_leave()"]
        PANNABLE["Pannable<br/>on_pan_start()<br/>on_pan()<br/>on_pan_end()"]
        PINCHABLE["Pinchable<br/>on_pinch_start()<br/>on_pinch()<br/>on_pinch_end()"]
        ROTATABLE["Rotatable<br/>on_rotate_start()<br/>on_rotate()<br/>on_rotate_end()"]
        SCROLLABLE["Scrollable<br/>on_scroll()"]
        KEYABLE["Keyable<br/>on_keydown()<br/>on_keyup()"]
    end
    
    TOOL --> TAPABLE
    TOOL --> MOVEABLE
    TOOL --> PANNABLE
    TOOL --> PINCHABLE
    TOOL --> ROTATABLE
    TOOL --> SCROLLABLE
    TOOL --> KEYABLE
```

**Diagram: Tool Event Handler Interfaces**

Type guards verify interface implementation:

| Type Guard | Checks For | Usage |
|------------|------------|-------|
| `is_Tapable(obj)` | `"on_tap" in obj` | Tap/click handling |
| `is_Moveable(obj)` | `"on_enter" in obj && "on_move" in obj && "on_leave" in obj` | Hover handling |
| `is_Pannable(obj)` | `"on_pan_start" in obj && "on_pan" in obj && "on_pan_end" in obj` | Drag handling |
| `is_Scrollable(obj)` | `"on_scroll" in obj` | Wheel handling |
| `is_Keyable(obj)` | `"on_keydown" in obj && "on_keyup" in obj` | Keyboard handling |

Sources: [bokehjs/src/lib/core/ui_events.ts:19-85]()

### Tool Registration and Event Dispatch

Tools register with the event bus using `register_tool()`:

```typescript
register_tool(tool_view: ToolView): void {
  const {model: tool} = tool_view
  if (this._tools.has(tool)) {
    throw new Error(`${tool} already registered`)
  } else {
    this._tools.set(tool, tool_view)
  }
}
```

When an event occurs, `_trigger()` determines which tool should handle it:

```mermaid
sequenceDiagram
    participant Gesture as UIGestures
    participant Bus as UIEventBus
    participant Signal as UISignal
    participant Tool as Active Tool
    participant Renderer as RendererView
    
    Gesture->>Bus: on_pan(event)
    Bus->>Bus: _trigger(pan, event)
    Bus->>Bus: hit_test_plot(sx, sy)
    Bus->>Bus: Determine active tool
    Bus->>Signal: emit({tool, e})
    Signal->>Tool: on_pan(event)
    Signal->>Renderer: on_pan(event)
```

**Diagram: Event Trigger and Dispatch**

Sources: [bokehjs/src/lib/core/ui_events.ts:202-210](), [bokehjs/src/lib/core/ui_events.ts:247-425]()

## Event Flow Example: WheelZoomTool

The `WheelZoomTool` demonstrates the complete event handling pattern:

```mermaid
graph TB
    SCROLL["User scrolls wheel"]
    
    EVENTBUS["UIEventBus receives<br/>wheel event"]
    TRIGGER["_trigger(scroll, event)"]
    
    CHECK_TOOL["Find active tool:<br/>WheelZoomTool"]
    CHECK_ACTIVE["Tool.active = true?"]
    CHECK_MODIFIERS["satisfies_modifiers()?"]
    
    HANDLE["WheelZoomToolView._scroll()"]
    ZOOM["zoom(sx, sy, delta)"]
    UPDATE_RANGE["update_range(ranges, info)"]
    PAINT["request_paint()"]
    
    NOTIFY["notify_about()<br/>modifier hint"]
    
    SCROLL --> EVENTBUS
    EVENTBUS --> TRIGGER
    TRIGGER --> CHECK_TOOL
    CHECK_TOOL --> CHECK_ACTIVE
    CHECK_ACTIVE --> |"yes"| CHECK_MODIFIERS
    CHECK_MODIFIERS --> |"match"| HANDLE
    CHECK_MODIFIERS --> |"no match"| NOTIFY
    HANDLE --> ZOOM
    ZOOM --> UPDATE_RANGE
    UPDATE_RANGE --> PAINT
```

**Diagram: WheelZoomTool Event Handling**

The tool's `_scroll` method checks modifiers before handling:

```typescript
override _scroll(ev: ScrollEvent): boolean {
  const {modifiers} = this.model
  if (!satisfies_modifiers(modifiers, ev.modifiers)) {
    this.plot_view.notify_about(`use ${print_modifiers(modifiers)} + scroll to zoom`)
    return false
  }
  const {sx, sy, delta} = ev
  this.zoom(sx, sy, delta)
  return true
}
```

Sources: [bokehjs/src/lib/models/tools/gestures/wheel_zoom_tool.ts:23-36](), [bokehjs/src/lib/core/ui_events.ts:484-528]()

## Cursor Management

The event bus manages cursor appearance through the `set_cursor()` method. Tools can set cursors during event handling:

```typescript
set_cursor(cursor?: string | null): void {
  this.hit_area.style.cursor = cursor ?? "default"
}
```

Common cursor patterns:

| Tool Type | Cursor States |
|-----------|---------------|
| PanTool | `"default"` → `"move"` (during pan) |
| BoxSelectTool | `"crosshair"` |
| HoverTool | `"default"` (changes based on hover state) |
| ResizeTool | `"ew-resize"`, `"ns-resize"`, `"nwse-resize"` |

Sources: [bokehjs/src/lib/core/ui_events.ts:222-224]()

## Touch Action Management

The canvas manages browser touch behavior via the `touch-action` CSS property. This prevents default browser gestures from interfering with Bokeh's gesture system.

The `InlineStyleSheet` named `touch_action` is updated based on active tools:

```mermaid
graph LR
    TOOLS["Active Tools"]
    TOUCH_ACTION["touch-action CSS"]
    
    subgraph "Tool Configurations"
        PAN["PanTool<br/>touch-action: none"]
        WHEEL["WheelZoomTool<br/>touch-action: pan-x pan-y"]
        TAP["TapTool<br/>touch-action: auto"]
    end
    
    TOOLS --> PAN
    TOOLS --> WHEEL
    TOOLS --> TAP
    
    PAN --> TOUCH_ACTION
    WHEEL --> TOUCH_ACTION
    TAP --> TOUCH_ACTION
```

**Diagram: Touch Action Configuration**

The touch action is computed by combining requirements from all active tools. When a tool needs full gesture control (like PanTool), it sets `touch-action: none` to disable browser default behaviors.

Sources: [bokehjs/src/lib/models/canvas/canvas.ts:88-90](), [bokehjs/less/canvas.less:19]()

## Event Coordinates

All events include screen coordinates (`sx`, `sy`) relative to the canvas. These are converted to data coordinates by tools as needed:

```typescript
interface BaseEvent {
  sx: number        // Screen X (pixels from canvas left)
  sy: number        // Screen Y (pixels from canvas top)
  modifiers: {
    shift: boolean
    ctrl: boolean
    alt: boolean
  }
  native: Event     // Original browser event
}
```

Tools typically:
1. Use `sx`, `sy` for hit testing
2. Convert to frame coordinates for range updates
3. Convert to data coordinates for glyph interaction

## Testing Interactions

The test suite provides utilities for simulating interactions:

```typescript
// From bokehjs/test/interactive.ts
export class PlotActions {
  async tap(p: Point): Promise<void>
  async hover(p: Point): Promise<void>
  async pan(start: Point, end: Point): Promise<void>
  async scroll_up(p: Point): Promise<void>
  async scroll_down(p: Point): Promise<void>
}
```

Example test pattern:

```typescript
const {view} = await display(plot)
const actions = new PlotActions(view)
await actions.tap(xy(100, 100))
expect(source.selected.indices).to.be.equal([0])
```

Sources: [bokehjs/test/interactive.ts:1-300](), [bokehjs/test/integration/regressions.ts:1-100]()

## Summary

The event and interaction system provides:

1. **UIEventBus**: Central router with typed signals for each event type
2. **UIGestures**: Gesture recognition converting raw events to semantic gestures
3. **Hit testing**: Methods to determine plot and renderer under cursor
4. **Tool interfaces**: Type-safe contracts for tool event handling
5. **Cursor management**: Centralized cursor state control
6. **Touch action**: CSS-based browser gesture prevention

This architecture enables Bokeh's rich interactive features while maintaining clean separation between event detection, routing, and handling.

Sources: [bokehjs/src/lib/core/ui_events.ts:1-700](), [bokehjs/src/lib/models/canvas/canvas.ts:75-242](), [bokehjs/src/lib/models/plots/plot_canvas.ts:1-100]()

---

# Page: Layout System

# Layout System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bokehjs/src/lib/core/dom.ts](bokehjs/src/lib/core/dom.ts)
- [bokehjs/src/lib/core/dom_view.ts](bokehjs/src/lib/core/dom_view.ts)
- [bokehjs/src/lib/core/util/canvas.ts](bokehjs/src/lib/core/util/canvas.ts)
- [bokehjs/src/lib/core/util/eq.ts](bokehjs/src/lib/core/util/eq.ts)
- [bokehjs/src/lib/core/util/svg.ts](bokehjs/src/lib/core/util/svg.ts)
- [bokehjs/src/lib/core/util/templating.ts](bokehjs/src/lib/core/util/templating.ts)
- [bokehjs/src/lib/core/view_manager.ts](bokehjs/src/lib/core/view_manager.ts)
- [bokehjs/src/lib/models/annotations/contour_color_bar.ts](bokehjs/src/lib/models/annotations/contour_color_bar.ts)
- [bokehjs/src/lib/models/callbacks/open_url.ts](bokehjs/src/lib/models/callbacks/open_url.ts)
- [bokehjs/src/lib/models/canvas/canvas.ts](bokehjs/src/lib/models/canvas/canvas.ts)
- [bokehjs/src/lib/models/dom/dom_element.ts](bokehjs/src/lib/models/dom/dom_element.ts)
- [bokehjs/src/lib/models/glyphs/image.ts](bokehjs/src/lib/models/glyphs/image.ts)
- [bokehjs/src/lib/models/glyphs/image_base.ts](bokehjs/src/lib/models/glyphs/image_base.ts)
- [bokehjs/src/lib/models/glyphs/image_rgba.ts](bokehjs/src/lib/models/glyphs/image_rgba.ts)
- [bokehjs/src/lib/models/glyphs/image_stack.ts](bokehjs/src/lib/models/glyphs/image_stack.ts)
- [bokehjs/src/lib/models/layouts/layout_dom.ts](bokehjs/src/lib/models/layouts/layout_dom.ts)
- [bokehjs/src/lib/models/plots/plot_canvas.ts](bokehjs/src/lib/models/plots/plot_canvas.ts)
- [bokehjs/src/lib/models/plots/range_manager.ts](bokehjs/src/lib/models/plots/range_manager.ts)
- [bokehjs/src/lib/models/renderers/composite_renderer.ts](bokehjs/src/lib/models/renderers/composite_renderer.ts)
- [bokehjs/src/lib/models/renderers/contour_renderer.ts](bokehjs/src/lib/models/renderers/contour_renderer.ts)
- [bokehjs/src/lib/models/renderers/glyph_renderer.ts](bokehjs/src/lib/models/renderers/glyph_renderer.ts)
- [bokehjs/src/lib/models/renderers/graph_renderer.ts](bokehjs/src/lib/models/renderers/graph_renderer.ts)
- [bokehjs/src/lib/models/renderers/renderer.ts](bokehjs/src/lib/models/renderers/renderer.ts)
- [bokehjs/src/lib/models/selections/selection.ts](bokehjs/src/lib/models/selections/selection.ts)
- [bokehjs/src/lib/models/tools/inspectors/hover_tool.ts](bokehjs/src/lib/models/tools/inspectors/hover_tool.ts)
- [bokehjs/src/lib/models/ui/icons/builtin_icon.ts](bokehjs/src/lib/models/ui/icons/builtin_icon.ts)
- [bokehjs/src/lib/models/ui/icons/svg_icon.ts](bokehjs/src/lib/models/ui/icons/svg_icon.ts)
- [bokehjs/src/lib/models/ui/icons/tabler_icon.ts](bokehjs/src/lib/models/ui/icons/tabler_icon.ts)
- [bokehjs/src/lib/models/ui/pane.ts](bokehjs/src/lib/models/ui/pane.ts)
- [bokehjs/src/lib/models/ui/styled_element.ts](bokehjs/src/lib/models/ui/styled_element.ts)
- [bokehjs/src/lib/models/ui/ui_element.ts](bokehjs/src/lib/models/ui/ui_element.ts)
- [bokehjs/test/baselines/linux/Bug__in_issue_#14168__doesn't_allow_to_add_multiple_TileRenderer_instances_to_a_plot.blf](bokehjs/test/baselines/linux/Bug__in_issue_#14168__doesn't_allow_to_add_multiple_TileRenderer_instances_to_a_plot.blf)
- [bokehjs/test/baselines/linux/Bug__in_issue_#14168__doesn't_allow_to_add_multiple_TileRenderer_instances_to_a_plot.png](bokehjs/test/baselines/linux/Bug__in_issue_#14168__doesn't_allow_to_add_multiple_TileRenderer_instances_to_a_plot.png)
- [bokehjs/test/baselines/linux/Bug__in_issue_#14458__doesn't_allow_to_update_layout_children_without_removing_them_from_DOM.blf](bokehjs/test/baselines/linux/Bug__in_issue_#14458__doesn't_allow_to_update_layout_children_without_removing_them_from_DOM.blf)
- [bokehjs/test/baselines/linux/Bug__in_issue_#14458__doesn't_allow_to_update_layout_children_without_removing_them_from_DOM.png](bokehjs/test/baselines/linux/Bug__in_issue_#14458__doesn't_allow_to_update_layout_children_without_removing_them_from_DOM.png)
- [bokehjs/test/baselines/linux/Bug__in_issue_#14602__doesn't_allow_to_correctly_export_plots_with_inner_plots.blf](bokehjs/test/baselines/linux/Bug__in_issue_#14602__doesn't_allow_to_correctly_export_plots_with_inner_plots.blf)
- [bokehjs/test/baselines/linux/Bug__in_issue_#14602__doesn't_allow_to_correctly_export_plots_with_inner_plots.png](bokehjs/test/baselines/linux/Bug__in_issue_#14602__doesn't_allow_to_correctly_export_plots_with_inner_plots.png)
- [bokehjs/test/integration/regressions.ts](bokehjs/test/integration/regressions.ts)
- [bokehjs/test/unit/core/dom.ts](bokehjs/test/unit/core/dom.ts)
- [bokehjs/test/unit/core/util/eq.ts](bokehjs/test/unit/core/util/eq.ts)
- [bokehjs/test/unit/core/util/templating.ts](bokehjs/test/unit/core/util/templating.ts)
- [bokehjs/test/unit/core/view.ts](bokehjs/test/unit/core/view.ts)
- [bokehjs/test/unit/models/callbacks/openurl.ts](bokehjs/test/unit/models/callbacks/openurl.ts)
- [bokehjs/test/unit/models/renderers/glyph_renderer.ts](bokehjs/test/unit/models/renderers/glyph_renderer.ts)
- [bokehjs/test/unit/models/ui/ui_element.ts](bokehjs/test/unit/models/ui/ui_element.ts)
- [bokehjs/test/unit/regressions.ts](bokehjs/test/unit/regressions.ts)

</details>



## Purpose and Scope

The Layout System manages the sizing and positioning of all visual elements in BokehJS. It bridges CSS-based browser layout with canvas-based rendering by computing precise pixel positions for all components while respecting user-specified sizing constraints. This system handles both simple cases (fixed dimensions) and complex responsive layouts (flexible sizing, aspect ratios, nested containers).

For information about the rendering pipeline that paints into positioned canvas regions, see [Rendering Pipeline](#2.2). For information about how tools and annotations are positioned within plots, see [Interaction and Tool System](#2.3).

---

## Architecture Overview

```mermaid
graph TB
    subgraph "Base Layer"
        LayoutDOM["LayoutDOM<br/>(model)"]
        LayoutDOMView["LayoutDOMView<br/>(view)"]
        Layoutable["Layoutable<br/>(core/layout)"]
    end
    
    subgraph "Sizing Configuration"
        BoxSizing["DOMBoxSizing<br/>{width_policy, height_policy,<br/>width, height, aspect_ratio}"]
        SizingMode["sizing_mode<br/>(fixed, stretch_*, scale_*)"]
        Dimensions["Dimensions<br/>(width, height, min/max)"]
    end
    
    subgraph "Layout Managers"
        BorderLayout["BorderLayout<br/>(PlotView)"]
        GridLayout["GridBox<br/>(grid layouts)"]
        Alignments["HStack/VStack<br/>(panel alignment)"]
    end
    
    subgraph "CSS Generation"
        UpdateLayout["_update_layout()<br/>Generate CSS styles"]
        CSSStyles["CSS width/height/<br/>margin/display"]
        IntrinsicDisplay["_intrinsic_display()<br/>{inner, outer}"]
    end
    
    subgraph "Layout Computation"
        MeasureLayout["measure_layout()<br/>Read browser layout"]
        ComputeLayout["compute_layout()<br/>Calculate positions"]
        UpdateBBox["update_bbox()<br/>Read element rect"]
    end
    
    subgraph "Child Management"
        ChildModels["child_models<br/>(abstract)"]
        ChildViews["child_views<br/>(filtered)"]
        LayoutableViews["layoutable_views<br/>(LayoutDOMView only)"]
    end
    
    LayoutDOM --> LayoutDOMView
    LayoutDOMView --> Layoutable
    
    LayoutDOMView --> BoxSizing
    BoxSizing --> SizingMode
    BoxSizing --> Dimensions
    
    LayoutDOMView --> UpdateLayout
    UpdateLayout --> IntrinsicDisplay
    UpdateLayout --> CSSStyles
    
    LayoutDOMView --> MeasureLayout
    MeasureLayout --> UpdateBBox
    UpdateBBox --> ComputeLayout
    
    LayoutDOMView --> ChildModels
    ChildModels --> ChildViews
    ChildViews --> LayoutableViews
    
    BorderLayout --> Layoutable
    GridLayout --> Layoutable
    Alignments --> Layoutable
    
    ComputeLayout --> BorderLayout
    ComputeLayout --> GridLayout
```

**Sources:**
- [bokehjs/src/lib/models/layouts/layout_dom.ts:29-607]()
- [bokehjs/src/lib/core/layout/index.ts]()

---

## Core Classes and Hierarchy

### LayoutDOM Model and View

```mermaid
graph TB
    Pane["Pane<br/>(base model)"]
    PaneView["PaneView<br/>(base view)"]
    
    LayoutDOM["LayoutDOM<br/>Properties:<br/>• width, height<br/>• min_width/height, max_width/height<br/>• margin<br/>• width_policy, height_policy<br/>• aspect_ratio<br/>• flow_mode<br/>• sizing_mode<br/>• align<br/>• resizable<br/>• disabled"]
    
    LayoutDOMView["LayoutDOMView<br/>Methods:<br/>• box_sizing(): DOMBoxSizing<br/>• update_layout(): void<br/>• compute_layout(): void<br/>• invalidate_layout(): void<br/>• measure_layout(): void<br/>Properties:<br/>• layout?: Layoutable<br/>• child_models: UIElement[]<br/>• child_views: UIElementView[]<br/>• layoutable_views: LayoutDOMView[]<br/>• is_layout_root: boolean"]
    
    Row["Row<br/>(grid container)"]
    Column["Column<br/>(grid container)"]
    GridBox["GridBox<br/>(explicit grid)"]
    Spacer["Spacer<br/>(empty space)"]
    
    Plot["Plot<br/>(visualization)"]
    PlotView["PlotView<br/>Layout: BorderLayout<br/>Panels: outer/inner × 4 sides"]
    
    Pane --> LayoutDOM
    PaneView --> LayoutDOMView
    LayoutDOM --> Row
    LayoutDOM --> Column
    LayoutDOM --> GridBox
    LayoutDOM --> Spacer
    LayoutDOM --> Plot
    LayoutDOMView --> PlotView
```

**Sources:**
- [bokehjs/src/lib/models/layouts/layout_dom.ts:609-651]()
- [bokehjs/src/lib/models/ui/pane.ts:1-60]()

---

## Sizing System

The layout system uses a two-level sizing specification: **sizing policies** (low-level) and **sizing modes** (high-level convenience).

### Sizing Policies

| Policy | Behavior | CSS Translation |
|--------|----------|-----------------|
| `"auto"` | Use specified size or auto | `size ?? auto_size` |
| `"fixed"` | Use exact size | `px(size) ?? "fit-content"` |
| `"fit"` | Fit content | `"fit-content"` |
| `"min"` | Minimum content size | `"min-content"` |
| `"max"` | Fill available space | `"100%"` (minus margins) |

**Implementation:** [bokehjs/src/lib/models/layouts/layout_dom.ts:201-214]()

### Sizing Modes

Sizing modes are convenience properties that set both `width_policy` and `height_policy`:

| Sizing Mode | Width Policy | Height Policy | Aspect Ratio |
|-------------|--------------|---------------|--------------|
| `"fixed"` | `"fixed"` | `"fixed"` | - |
| `"stretch_both"` | `"max"` | `"max"` | - |
| `"stretch_width"` | `"max"` | `"auto"` | - |
| `"stretch_height"` | `"auto"` | `"max"` | - |
| `"scale_width"` | `"max"` | `"min"` | `"auto"` |
| `"scale_height"` | `"min"` | `"max"` | `"auto"` |
| `"scale_both"` | `"max"` | `"max"` | `"auto"` |
| `"inherit"` | Inherit from parent | Inherit from parent | - |

**Implementation:** [bokehjs/src/lib/models/layouts/layout_dom.ts:513-555]()

### DOMBoxSizing Structure

```typescript
type DOMBoxSizing = {
  width_policy: SizingPolicy | "auto"
  height_policy: SizingPolicy | "auto"
  width: number | null
  height: number | null
  aspect_ratio: number | "auto" | null
  halign?: Align
  valign?: Align
}
```

The `box_sizing()` method resolves sizing modes into concrete policies and dimensions.

**Sources:**
- [bokehjs/src/lib/models/layouts/layout_dom.ts:513-579]()
- [bokehjs/src/lib/core/layout/index.ts]()

---

## Layout Computation Process

### Two-Phase Layout Algorithm

```mermaid
graph TB
    Start["Layout Invalidation"]
    
    subgraph "Phase 1: CSS Update"
        UpdateLayout["update_layout()<br/>• Compute CSS styles<br/>• Set width/height/margin<br/>• Set display mode<br/>• Handle aspect ratio"]
        UpdateStyle["update_style()<br/>Apply to DOM"]
        ChildrenUpdate["Recurse to children<br/>child_view.update_layout()"]
    end
    
    subgraph "Phase 2: Measurement"
        MeasureLayout["measure_layout()<br/>• Read browser layout<br/>• Recurse to children"]
        UpdateBBox["update_bbox()<br/>• Read offsetWidth/Height<br/>• Update BBox"]
    end
    
    subgraph "Phase 3: Computation"
        ComputeLayout["compute_layout()<br/>Root computes layout"]
        LayoutCompute["layout.compute(bbox.size)<br/>Canvas layout"]
        PropagateLayout["_propagate_layout()<br/>Recurse to children"]
        AfterLayout["after_layout()<br/>Finalize positions"]
    end
    
    Start --> UpdateLayout
    UpdateLayout --> UpdateStyle
    UpdateStyle --> ChildrenUpdate
    ChildrenUpdate --> MeasureLayout
    MeasureLayout --> UpdateBBox
    UpdateBBox --> ComputeLayout
    ComputeLayout --> LayoutCompute
    LayoutCompute --> PropagateLayout
    PropagateLayout --> AfterLayout
```

### Method Call Flow

```mermaid
sequenceDiagram
    participant User
    participant Root as LayoutDOMView<br/>(root)
    participant Child as LayoutDOMView<br/>(child)
    participant Browser
    
    User->>Root: invalidate_layout()
    Root->>Root: update_layout()
    Root->>Root: _update_layout()<br/>Generate CSS
    Root->>Browser: Apply styles
    Root->>Child: child.update_layout()
    Child->>Child: _update_layout()
    Child->>Browser: Apply styles
    
    Root->>Root: measure_layout()
    Root->>Child: child.measure_layout()
    Child->>Browser: Read element rect
    Child->>Child: update_bbox()
    
    Root->>Browser: Read element rect
    Root->>Root: update_bbox()
    Root->>Root: _compute_layout()
    Root->>Root: layout.compute(bbox.size)
    Root->>Child: child._compute_layout()
    Child->>Child: layout.compute()
    
    Root->>Root: after_layout()
    Root->>Child: child.after_layout()
```

**Sources:**
- [bokehjs/src/lib/models/layouts/layout_dom.ts:376-419]()
- [bokehjs/src/lib/models/layouts/layout_dom.ts:448-469]()

---

## CSS Style Generation

### Display Modes

The `_intrinsic_display()` method returns `{inner, outer}` display modes:

| Inner | Outer | CSS Display |
|-------|-------|-------------|
| `"block"` | `"flow"` | `"block"` |
| `"inline"` | `"flow"` | `"inline"` |
| `"block"` | `"flow-root"` | `"flow-root"` |
| `"inline"` | `"flow-root"` | `"inline-block"` |
| `"block"` | `"flex"` | `"flex"` |
| `"block"` | `"grid"` | `"grid"` |

**Implementation:** [bokehjs/src/lib/models/layouts/layout_dom.ts:196-232]()

### Margin Handling

Margins can be specified as:
- Single number: `margin: 5` → uniform 5px margin
- Two values: `margin: [5, 10]` → vertical/horizontal
- Four values: `margin: [5, 10, 15, 20]` → top/right/bottom/left

Margins affect the `"max"` sizing policy calculation by subtracting from `100%`.

**Sources:**
- [bokehjs/src/lib/models/layouts/layout_dom.ts:268-286]()

### Aspect Ratio

When `aspect_ratio` is set (or `"auto"` with both width and height), the layout system chooses which dimension to constrain:

```typescript
if (width_policy != height_policy) {
  if (width_policy == "fixed") return [css_width, "auto"]
  if (height_policy == "fixed") return ["auto", css_height]
  if (width_policy == "max") return [css_width, "auto"]
  if (height_policy == "max") return ["auto", css_height]
}
```

**Implementation:** [bokehjs/src/lib/models/layouts/layout_dom.ts:288-321]()

**Sources:**
- [bokehjs/src/lib/models/layouts/layout_dom.ts:200-374]()

---

## Layout Managers

### BorderLayout (Plot Layout)

`PlotView` uses `BorderLayout` to arrange panels around a central frame:

```mermaid
graph TB
    subgraph BorderLayout
        direction TB
        OuterTop["Outer Top Panel<br/>(e.g., title, toolbar)"]
        
        subgraph InnerStructure
            direction LR
            OuterLeft["Outer<br/>Left<br/>Panel"]
            
            subgraph FrameArea
                direction TB
                InnerTop["Inner Top"]
                CenterWithInner["Center Frame<br/>(CartesianFrame)"]
                InnerBottom["Inner Bottom"]
                
                InnerTop --> CenterWithInner
                CenterWithInner --> InnerBottom
            end
            
            OuterRight["Outer<br/>Right<br/>Panel"]
            
            OuterLeft --> FrameArea
            FrameArea --> OuterRight
        end
        
        OuterBottom["Outer Bottom Panel"]
        
        OuterTop --> InnerStructure
        InnerStructure --> OuterBottom
    end
    
    subgraph PanelContents
        Axes["Axes<br/>(LinearAxis, etc.)"]
        Annotations["Annotations<br/>(Title, Legend, etc.)"]
        Toolbar["ToolbarPanel"]
    end
    
    Axes --> OuterTop
    Axes --> OuterBottom
    Axes --> OuterLeft
    Axes --> OuterRight
    Annotations --> OuterTop
    Annotations --> OuterBottom
    Annotations --> OuterLeft
    Annotations --> OuterRight
    Toolbar --> OuterTop
```

**Panel Layout Code:**

The `_compute_layout_panels()` method organizes annotations, axes, and toolbars into 8 panels (4 outer + 4 inner). The `toolbar_inner` and `toolbar_sticky` properties control toolbar placement.

**Key methods:**
- `_make_layout()`: Creates `BorderLayout` instance
- `_update_layout()`: Configures panel layouts with `set_layouts()`
- Panel callbacks: `on_resize()` sets geometry for each panel view

**Sources:**
- [bokehjs/src/lib/models/plots/plot_canvas.ts:459-709]()
- [bokehjs/src/lib/core/layout/border.ts]()

---

## Child View Management

### View Hierarchy

```mermaid
graph TB
    LayoutDOMView["LayoutDOMView"]
    
    ChildModels["child_models: UIElement[]<br/>(abstract getter)"]
    ChildViews["_child_views: ViewStorage"]
    
    BuildViews["build_child_views()<br/>• Create new views<br/>• Remove old views<br/>• Setup resize observers"]
    
    FilteredViews["child_views: UIElementView[]<br/>Filter non-null from _child_views"]
    
    LayoutableOnly["layoutable_views: LayoutDOMView[]<br/>Filter instanceof LayoutDOMView"]
    
    UpdateChildren["update_children()<br/>• Build new views<br/>• Reorder DOM elements<br/>• Optimize insertions"]
    
    LayoutDOMView --> ChildModels
    ChildModels --> BuildViews
    BuildViews --> ChildViews
    ChildViews --> FilteredViews
    FilteredViews --> LayoutableOnly
    
    LayoutDOMView --> UpdateChildren
    UpdateChildren --> BuildViews
```

### Update Children Algorithm

When children change, `update_children()` efficiently updates the DOM:

1. Build new views with `build_child_views()`
2. Find matching prefix of current vs new view order
3. Append only views that need repositioning (optimization)
4. Call `invalidate_layout()`

**Implementation:** [bokehjs/src/lib/models/layouts/layout_dom.ts:155-191]()

**Sources:**
- [bokehjs/src/lib/models/layouts/layout_dom.ts:111-136]()
- [bokehjs/src/lib/models/layouts/layout_dom.ts:155-191]()

---

## Layout Root Behavior

### Root Detection

```typescript
get is_layout_root(): boolean {
  return this.is_root || !(this.parent instanceof LayoutDOMView)
}
```

Layout roots are responsible for:
- Computing their own layout (calling `compute_layout()`)
- Applying max-width/max-height constraints without relative sizing
- Triggering layout computation without delegating to parent

**Max Size Handling:**

Non-root elements clamp max sizes relative to parent:
```typescript
if (!this.is_layout_root) {
  if (max_width != null) {
    styles.max_width = `min(${to_css(max_width)}, 100%)`
  } else if (width_policy != "fixed") {
    styles.max_width = "100%"
  }
}
```

**Sources:**
- [bokehjs/src/lib/models/layouts/layout_dom.ts:42-44]()
- [bokehjs/src/lib/models/layouts/layout_dom.ts:336-356]()
- [bokehjs/src/lib/models/layouts/layout_dom.ts:410-419]()

---

## Layout Invalidation

### Invalidation Triggers

Layout invalidation occurs when properties change that affect sizing or positioning:

```typescript
this.on_change([
  p.css_classes,
  p.stylesheets,
  p.width, p.height,
  p.min_width, p.min_height,
  p.max_width, p.max_height,
  p.margin,
  p.width_policy, p.height_policy,
  p.flow_mode, p.sizing_mode,
  p.aspect_ratio,
  p.visible,
], () => this.invalidate_layout())
```

**Implementation:** [bokehjs/src/lib/models/layouts/layout_dom.ts:93-104]()

### Propagation Strategy

```mermaid
graph TB
    ChildView["Child LayoutDOMView"]
    
    CheckParent{"Is parent<br/>LayoutDOMView?"}
    
    ParentInvalidate["parent.invalidate_layout()<br/>(recursive)"]
    
    SelfUpdate["this.update_layout()<br/>this.compute_layout()"]
    
    ChildView --> CheckParent
    CheckParent -->|Yes| ParentInvalidate
    CheckParent -->|No| SelfUpdate
    ParentInvalidate --> SelfUpdate
```

**Key insight:** Invalidation always bubbles to the layout root, which then performs a full update/compute pass. This ensures consistency but can be expensive for deep hierarchies.

**Sources:**
- [bokehjs/src/lib/models/layouts/layout_dom.ts:478-487]()

---

## Resize Observation

### ResizeObserver Integration

`LayoutDOMView` uses `ResizeObserver` to detect when child elements change size:

```typescript
async build_child_views(): Promise<UIElementView[]> {
  const {created, removed} = await build_views(...)
  
  for (const view of removed) {
    this._resize_observer.unobserve(view.el)
  }
  
  for (const view of created) {
    this._resize_observer.observe(view.el, {box: "border-box"})
  }
  
  return created
}
```

When a resize is detected, `_after_resize()` is called, which triggers layout computation for layout roots.

**Sources:**
- [bokehjs/src/lib/models/layouts/layout_dom.ts:124-136]()
- [bokehjs/src/lib/core/dom_view.ts]()

---

## Special Cases

### Resizable Elements

The `resizable` property allows users to manually resize elements:

```typescript
const {resizable} = this.model
if (resizable !== false) {
  const resize = (() => {
    switch (resizable) {
      case "width": return "horizontal"
      case "height": return "vertical"
      case true:
      case "both": return "both"
    }
  })()
  
  styles.resize = resize
  styles.overflow = "auto"
}
```

**Sources:**
- [bokehjs/src/lib/models/layouts/layout_dom.ts:358-371]()

### Disabled State

The `disabled` property propagates down the hierarchy:

```typescript
if (this.parent instanceof LayoutDOMView) {
  this.connect(this.parent.disabled, (disabled) => {
    this.disabled.emit(disabled || this.model.disabled)
  })
}
```

**Sources:**
- [bokehjs/src/lib/models/layouts/layout_dom.ts:82-86]()

---

## Testing and Examples

### GridBox Dynamic Resizing

Test case demonstrating layout invalidation when `cols` property changes:

```typescript
const box = new GridBox({
  children: [[p1, 0, 0], [p2, 0, 1]],
  cols: ["300px", "300px"],
  sizing_mode: "fixed",
})
// ... display box
box.cols = ["100px", "500px"]
await view.ready
```

**Source:** [bokehjs/test/integration/regressions.ts:888-915]()

### Viewport Resizing

Test case for incorrect layout when viewport differs from optimal size:

```typescript
function box(width: number, height: number): HTMLElement {
  return div({style: {width: `${width}px`, height: `${height}px`, backgroundColor: "red"}})
}

const layout = row([p0, p1], {sizing_mode: "scale_width", styles: {background_color: "orange"}})

// Display in smaller viewport
await display(layout, [500, 300], box(350, 175))
```

**Source:** [bokehjs/test/integration/regressions.ts:1001-1019]()

---

## Performance Considerations

### Layout Caching

The `_layout_computed` flag prevents redundant computations:

```typescript
has_finished(): boolean {
  if (!super.has_finished()) return false
  if (this.is_layout_root && !this._layout_computed) return false
  // ...
}
```

**Source:** [bokehjs/src/lib/models/layouts/layout_dom.ts:495-511]()

### Incremental Updates

Child view updates optimize DOM operations by skipping already-ordered elements:

```typescript
let matching_index = null
for (let i = 0; i < current_views.length; i++) {
  if (current_views[i] === this.child_views[i]) {
    matching_index = i
  } else {
    break
  }
}
```

**Source:** [bokehjs/src/lib/models/layouts/layout_dom.ts:166-173]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bokehjs/make/main.ts](bokehjs/make/main.ts)
- [bokehjs/make/package.json](bokehjs/make/package.json)
- [bokehjs/make/paths.ts](bokehjs/make/paths.ts)
- [bokehjs/make/task.ts](bokehjs/make/task.ts)
- [bokehjs/make/tasks/_util.ts](bokehjs/make/tasks/_util.ts)
- [bokehjs/make/tasks/clean.ts](bokehjs/make/tasks/clean.ts)
- [bokehjs/make/tasks/compiler.ts](bokehjs/make/tasks/compiler.ts)
- [bokehjs/make/tasks/default.ts](bokehjs/make/tasks/default.ts)
- [bokehjs/make/tasks/examples.ts](bokehjs/make/tasks/examples.ts)
- [bokehjs/make/tasks/index.ts](bokehjs/make/tasks/index.ts)
- [bokehjs/make/tasks/lint.ts](bokehjs/make/tasks/lint.ts)
- [bokehjs/make/tasks/scripts.ts](bokehjs/make/tasks/scripts.ts)
- [bokehjs/make/tasks/styles.ts](bokehjs/make/tasks/styles.ts)
- [bokehjs/make/tasks/test.ts](bokehjs/make/tasks/test.ts)
- [bokehjs/make/tasks/watch.ts](bokehjs/make/tasks/watch.ts)
- [bokehjs/package-lock.json](bokehjs/package-lock.json)
- [bokehjs/package.json](bokehjs/package.json)
- [bokehjs/src/compiler/build.ts](bokehjs/src/compiler/build.ts)
- [bokehjs/src/compiler/compile.ts](bokehjs/src/compiler/compile.ts)
- [bokehjs/src/compiler/compiler.ts](bokehjs/src/compiler/compiler.ts)
- [bokehjs/src/compiler/linker.ts](bokehjs/src/compiler/linker.ts)
- [bokehjs/src/compiler/main.ts](bokehjs/src/compiler/main.ts)
- [bokehjs/src/compiler/package.json](bokehjs/src/compiler/package.json)
- [bokehjs/src/compiler/styles.ts](bokehjs/src/compiler/styles.ts)
- [bokehjs/src/compiler/transforms.ts](bokehjs/src/compiler/transforms.ts)
- [bokehjs/src/compiler/tsconfig.ext.json](bokehjs/src/compiler/tsconfig.ext.json)
- [bokehjs/src/less/icons.less](bokehjs/src/less/icons.less)
- [bokehjs/src/less/icons/open.svg](bokehjs/src/less/icons/open.svg)
- [bokehjs/src/lib/core/enums.ts](bokehjs/src/lib/core/enums.ts)
- [bokehjs/src/lib/core/hittest.ts](bokehjs/src/lib/core/hittest.ts)
- [bokehjs/src/lib/models/glyphs/block.ts](bokehjs/src/lib/models/glyphs/block.ts)
- [bokehjs/src/lib/models/glyphs/index.ts](bokehjs/src/lib/models/glyphs/index.ts)
- [bokehjs/src/lib/models/glyphs/step.ts](bokehjs/src/lib/models/glyphs/step.ts)
- [bokehjs/src/lib/models/glyphs/webgl/step.ts](bokehjs/src/lib/models/glyphs/webgl/step.ts)
- [bokehjs/src/lib/models/tools/actions/action_tool.ts](bokehjs/src/lib/models/tools/actions/action_tool.ts)
- [bokehjs/src/lib/models/tools/actions/save_tool.ts](bokehjs/src/lib/models/tools/actions/save_tool.ts)
- [bokehjs/src/lib/package.json](bokehjs/src/lib/package.json)
- [bokehjs/src/server/package.json](bokehjs/src/server/package.json)
- [bokehjs/test/baselines/linux/Bug__in_issue_#12412__displays_canvas_step_glyph_with_incorrect_alpha.blf](bokehjs/test/baselines/linux/Bug__in_issue_#12412__displays_canvas_step_glyph_with_incorrect_alpha.blf)
- [bokehjs/test/baselines/linux/Bug__in_issue_#12412__displays_canvas_step_glyph_with_incorrect_alpha.png](bokehjs/test/baselines/linux/Bug__in_issue_#12412__displays_canvas_step_glyph_with_incorrect_alpha.png)
- [bokehjs/test/baselines/linux/Bug__in_issue_#12430__doesn't_correctly_show_selected_indices_of_Step_glyph.blf](bokehjs/test/baselines/linux/Bug__in_issue_#12430__doesn't_correctly_show_selected_indices_of_Step_glyph.blf)
- [bokehjs/test/baselines/linux/Bug__in_issue_#12430__doesn't_correctly_show_selected_indices_of_Step_glyph.png](bokehjs/test/baselines/linux/Bug__in_issue_#12430__doesn't_correctly_show_selected_indices_of_Step_glyph.png)
- [bokehjs/test/baselines/linux/Bug__in_issue_#14422__doesn't_allow_to_correctly_export_image_with_Legend_annotation_with_scaling.blf](bokehjs/test/baselines/linux/Bug__in_issue_#14422__doesn't_allow_to_correctly_export_image_with_Legend_annotation_with_scaling.blf)
- [bokehjs/test/baselines/linux/Bug__in_issue_#14422__doesn't_allow_to_correctly_export_image_with_Legend_annotation_with_scaling.png](bokehjs/test/baselines/linux/Bug__in_issue_#14422__doesn't_allow_to_correctly_export_image_with_Legend_annotation_with_scaling.png)
- [bokehjs/test/baselines/linux/Bug__in_issue_#14750__doesn't_allow_to_render_Block_glyph_with_reversed_axes.blf](bokehjs/test/baselines/linux/Bug__in_issue_#14750__doesn't_allow_to_render_Block_glyph_with_reversed_axes.blf)
- [bokehjs/test/baselines/linux/Bug__in_issue_#14750__doesn't_allow_to_render_Block_glyph_with_reversed_axes.png](bokehjs/test/baselines/linux/Bug__in_issue_#14750__doesn't_allow_to_render_Block_glyph_with_reversed_axes.png)
- [bokehjs/test/baselines/linux/Glyph_models__should_support_Step.png](bokehjs/test/baselines/linux/Glyph_models__should_support_Step.png)
- [bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_NaN.png](bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_NaN.png)
- [bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_pad_after.blf](bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_pad_after.blf)
- [bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_pad_after.png](bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_pad_after.png)
- [bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_pad_before.blf](bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_pad_before.blf)
- [bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_pad_before.png](bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_pad_before.png)
- [bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_pad_before_and_pad_after.blf](bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_pad_before_and_pad_after.blf)
- [bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_pad_before_and_pad_after.png](bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_pad_before_and_pad_after.png)
- [bokehjs/test/baselines/linux/Icons__should_support_all_icons_defined_in_less_icons.less.png](bokehjs/test/baselines/linux/Icons__should_support_all_icons_defined_in_less_icons.less.png)
- [bokehjs/test/baselines/linux/Tools__should_support_SaveTool's_setup_menu.png](bokehjs/test/baselines/linux/Tools__should_support_SaveTool's_setup_menu.png)
- [bokehjs/test/devtools/baselines.ts](bokehjs/test/devtools/baselines.ts)
- [bokehjs/test/devtools/devtools.ts](bokehjs/test/devtools/devtools.ts)
- [bokehjs/test/devtools/index.js](bokehjs/test/devtools/index.js)
- [bokehjs/test/devtools/server.ts](bokehjs/test/devtools/server.ts)
- [bokehjs/test/devtools/server_home.html](bokehjs/test/devtools/server_home.html)
- [bokehjs/test/framework.ts](bokehjs/test/framework.ts)
- [bokehjs/test/globals.d.ts](bokehjs/test/globals.d.ts)
- [bokehjs/test/integration/glyphs/glyphs.ts](bokehjs/test/integration/glyphs/glyphs.ts)
- [bokehjs/test/package.json](bokehjs/test/package.json)
- [bokehjs/test/unit/core/enums.ts](bokehjs/test/unit/core/enums.ts)
- [bokehjs/test/unit/core/hittest.ts](bokehjs/test/unit/core/hittest.ts)
- [docs/CHANGELOG](docs/CHANGELOG)
- [docs/bokeh/source/docs/reference/models/glyphs/ngon.rst](docs/bokeh/source/docs/reference/models/glyphs/ngon.rst)
- [docs/bokeh/source/docs/releases/3.9.0.rst](docs/bokeh/source/docs/releases/3.9.0.rst)
- [docs/bokeh/source/docs/user_guide/basic/areas.rst](docs/bokeh/source/docs/user_guide/basic/areas.rst)
- [src/bokeh/_sri/3.6.0.json](src/bokeh/_sri/3.6.0.json)
- [src/bokeh/_sri/3.8.0.json](src/bokeh/_sri/3.8.0.json)
- [src/bokeh/core/enums.py](src/bokeh/core/enums.py)
- [src/bokeh/models/glyphs.py](src/bokeh/models/glyphs.py)
- [src/bokeh/models/tools.py](src/bokeh/models/tools.py)
- [src/bokeh/plotting/glyph_api.py](src/bokeh/plotting/glyph_api.py)
- [tests/baselines/defaults.json5](tests/baselines/defaults.json5)
- [tests/unit/bokeh/core/test_enums.py](tests/unit/bokeh/core/test_enums.py)
- [tests/unit/bokeh/models/test_glyphs.py](tests/unit/bokeh/models/test_glyphs.py)

</details>



This document describes Bokeh's comprehensive testing infrastructure, including pytest-based Python tests, custom JavaScript testing framework, Selenium integration tests, and visual regression testing with baseline comparisons.

For information about running tests in CI/CD workflows, see [GitHub Actions](#5.2). For local test execution procedures, see the contributor guide documentation.

## Overview

Bokeh's testing infrastructure spans multiple languages and testing paradigms to ensure quality across the Python library and TypeScript/JavaScript frontend. The system includes unit tests, integration tests, code quality checks, and visual regression tests.

```mermaid
graph TB
    subgraph "Testing Infrastructure"
        PYTEST["pytest Framework<br/>(Python Tests)"]
        BOKEHJS_TEST["Custom Test Framework<br/>(BokehJS Tests)"]
        SELENIUM["Selenium Integration"]
        VISUAL["Visual Regression<br/>Baseline Comparison"]
        QUALITY["Code Quality Tests<br/>ruff, ESLint, isort"]
    end
    
    subgraph "Test Types"
        PY_UNIT["Python Unit Tests<br/>tests/unit/"]
        PY_INTEG["Python Integration Tests"]
        JS_UNIT["JavaScript Unit Tests<br/>bokehjs/test/unit/"]
        JS_VISUAL["JavaScript Visual Tests<br/>bokehjs/test/integration/"]
        CODEBASE["Codebase Tests<br/>tests/codebase/"]
        CROSS["Cross Tests<br/>tests/test_cross.py"]
    end
    
    PYTEST --> PY_UNIT
    PYTEST --> PY_INTEG
    PYTEST --> CODEBASE
    PYTEST --> CROSS
    
    BOKEHJS_TEST --> JS_UNIT
    BOKEHJS_TEST --> JS_VISUAL
    
    SELENIUM --> PY_INTEG
    SELENIUM --> JS_VISUAL
    
    VISUAL --> JS_VISUAL
    QUALITY --> CODEBASE
    
    PY_UNIT -.->|validates| PY_CODE["Python Library<br/>src/bokeh/"]
    JS_UNIT -.->|validates| JS_CODE["BokehJS Code<br/>bokehjs/src/lib/"]
    JS_VISUAL -.->|validates| RENDER["Rendering Output"]
```

Sources: [docs/bokeh/source/docs/dev_guide/testing.rst:1-600](), [bokehjs/test/package.json:1-39]()

## Test Organization Structure

Bokeh's tests are organized into distinct directories with specific purposes:

| Directory | Purpose | Test Runner |
|-----------|---------|-------------|
| `tests/unit/` | Python unit tests for core functionality | pytest |
| `tests/integration/` | Python integration tests | pytest |
| `tests/codebase/` | Code quality and style checks | pytest |
| `tests/test_cross.py` | Python-to-JS interface tests | pytest |
| `bokehjs/test/unit/` | JavaScript/TypeScript unit tests | Custom framework |
| `bokehjs/test/integration/` | Visual regression tests | Custom framework |

Sources: [docs/bokeh/source/docs/dev_guide/testing.rst:99-228](), [docs/bokeh/source/docs/dev_guide/writing_tests.rst:1-280]()

## Python Testing Infrastructure

### Pytest Framework

Bokeh uses `pytest` as the primary test runner for all Python tests. The framework provides test discovery, parameterization, fixtures, and plugins.

```mermaid
graph LR
    PYTEST["pytest"]
    
    subgraph "Test Discovery"
        DISCOVER["Test Discovery<br/>tests/**/test_*.py"]
    end
    
    subgraph "Test Execution"
        MARKERS["Markers<br/>-m selenium"]
        SELECT["Selection<br/>-k pattern"]
        PARALLEL["Parallel Execution<br/>-n auto"]
    end
    
    subgraph "Plugins"
        COV["pytest-cov<br/>Coverage Reports"]
        XDIST["pytest-xdist<br/>Parallel Testing"]
    end
    
    subgraph "Output"
        REPORTS["Test Reports"]
        COVERAGE["Coverage Data"]
    end
    
    PYTEST --> DISCOVER
    DISCOVER --> MARKERS
    DISCOVER --> SELECT
    MARKERS --> PARALLEL
    SELECT --> PARALLEL
    
    PYTEST --> COV
    PYTEST --> XDIST
    
    COV --> COVERAGE
    PARALLEL --> REPORTS
```

Key pytest command-line options:

- `-k EXPRESSION`: Filter tests by name pattern
- `-m MARKER`: Run tests with specific markers (e.g., `not selenium`)
- `-n NUM`: Distribute tests across multiple CPUs
- `--cov=bokeh`: Generate coverage reports
- `--driver=DRIVER`: Specify Selenium web driver

Sources: [docs/bokeh/source/docs/dev_guide/testing.rst:114-131]()

### Python Unit Tests

Python unit tests validate individual components and functions in isolation. Located in [tests/unit/bokeh/](), the structure mirrors the source code organization.

**Test File Naming Convention**: `test_<module_name>.py`

**Import Convention**:
```python
import bokeh.plotting.graph as bpg  # Use module initials with 'as'
```

**Example Test Structure**:
```
tests/unit/bokeh/
├── models/
│   ├── test_annotations.py
│   ├── test_glyphs.py
│   └── test_widgets.py
├── test_objects.py
└── test_plotting.py
```

Unit tests exclude Selenium-based tests by default for local execution:
```bash
pytest -m "not selenium" tests/unit
```

Sources: [docs/bokeh/source/docs/dev_guide/writing_tests.rst:44-72](), [docs/bokeh/source/docs/dev_guide/testing.rst:132-152]()

### Code Quality Tests

Code quality tests enforce style guidelines and detect common issues. Located in [tests/codebase/](), these tests run on every file in the repository.

```mermaid
graph TB
    QUALITY["Code Quality Tests<br/>tests/codebase/"]
    
    subgraph "Python Checks"
        RUFF["ruff<br/>Code Style"]
        ISORT["isort<br/>Import Sorting"]
        MYPY["mypy<br/>Type Checking"]
    end
    
    subgraph "JavaScript Checks"
        ESLINT["ESLint<br/>JS/TS Linting"]
    end
    
    subgraph "General Checks"
        TABS["No Tabs"]
        TRAILING["No Trailing Whitespace"]
        LINE_LENGTH["Max Line Length: 160"]
        NEWLINES["File Endings"]
    end
    
    QUALITY --> RUFF
    QUALITY --> ISORT
    QUALITY --> MYPY
    QUALITY --> ESLINT
    QUALITY --> TABS
    QUALITY --> TRAILING
    QUALITY --> LINE_LENGTH
    QUALITY --> NEWLINES
```

Key checks enforced by [tests/codebase/test_code_quality.py:36-48]():

- No tabs in files (except Makefiles)
- No trailing whitespace
- Files end with exactly one newline
- Lines do not exceed 160 characters
- No carriage returns at line endings

Execution:
```bash
pytest tests/codebase
```

Sources: [docs/bokeh/source/docs/dev_guide/testing.rst:82-98](), [tests/codebase/test_code_quality.py:36-112]()

### Cross Integration Tests

Cross tests validate the Python-to-JavaScript interface by comparing serialized output. The workflow:

1. Python test case in [tests/test_cross.py]() generates JSON
2. JSON stored as baseline in `tests/baselines/cross/`
3. Corresponding BokehJS test in [bokehjs/test/integration/cross.ts]() validates against baseline

```mermaid
sequenceDiagram
    participant PY as Python Test<br/>tests/test_cross.py
    participant JSON as Baseline JSON<br/>tests/baselines/cross/
    participant JS as BokehJS Test<br/>bokehjs/test/integration/cross.ts
    participant OUTPUT as Visual Output
    
    PY->>PY: Create plot/widget
    PY->>PY: Serialize to JSON
    PY->>JSON: Store baseline<br/>(committed to repo)
    
    Note over JSON: Test execution
    
    JS->>JSON: Load baseline
    JS->>JS: Deserialize JSON
    JS->>JS: Create JS objects
    JS->>OUTPUT: Render plot
    JS->>OUTPUT: Validate output<br/>(optional image diff)
```

Sources: [docs/bokeh/source/docs/dev_guide/testing.rst:180-207]()

## BokehJS Testing Infrastructure

### Custom Testing Framework

BokehJS uses a custom testing framework requiring **Google Chrome or Chromium**. The framework provides `describe()`, `it()`, `expect()`, and `assert()` functions similar to Mocha/Jasmine.

```mermaid
graph TB
    FRAMEWORK["Custom Test Framework<br/>bokehjs/test/"]
    
    subgraph "Test Types"
        UNIT_JS["Unit Tests<br/>bokehjs/test/unit/"]
        INTEGRATION_JS["Visual Tests<br/>bokehjs/test/integration/"]
    end
    
    subgraph "Test Execution"
        CHROME["Chrome/Chromium<br/>Headless Browser"]
        SERVER["Devtools Server<br/>Test Runner"]
    end
    
    subgraph "Assertions"
        EXPECT["expect()<br/>Chai-style assertions"]
        ASSERT["assert()<br/>Type narrowing"]
    end
    
    FRAMEWORK --> UNIT_JS
    FRAMEWORK --> INTEGRATION_JS
    
    UNIT_JS --> CHROME
    INTEGRATION_JS --> CHROME
    
    CHROME --> SERVER
    
    EXPECT --> UNIT_JS
    EXPECT --> INTEGRATION_JS
    ASSERT --> UNIT_JS
```

**Assertion Methods** (via `expect()`):

- `to.be.equal(value)`: Deep value equality
- `to.be.identical(value)`: Strict equality (`===`)
- `to.be.instanceof(Constructor)`: Instance check
- `to.be.null`, `to.be.undefined`, `to.be.true`, `to.be.false`
- `to.be.above(n)`, `to.be.below(n)`: Numeric comparisons
- `to.throw(ErrorType, pattern)`: Exception assertions
- `to.be.similar(value, tolerance)`: Approximate equality

Sources: [docs/bokeh/source/docs/dev_guide/writing_tests.rst:74-150](), [docs/bokeh/source/docs/dev_guide/bokehjs.rst:1-200]()

### BokehJS Unit Tests

JavaScript unit tests validate individual TypeScript/JavaScript components. Located in [bokehjs/test/unit/](), these tests use the custom framework.

Test Dependencies from [bokehjs/test/package.json:14-38]():

| Dependency | Purpose |
|------------|---------|
| `sinon` | Test mocking and spies |
| `chrome-remote-interface` | Browser automation |
| `@types/sinon` | TypeScript definitions |
| `source-map-support` | Stack trace mapping |

Example test structure:
```typescript
describe("ModelName", () => {
  it("should have expected property", () => {
    const model = new ModelName()
    expect(model.property).to.be.equal(expected_value)
  })
})
```

Sources: [docs/bokeh/source/docs/dev_guide/writing_tests.rst:100-150]()

## Visual Regression Testing

Visual regression tests ensure consistent visual output by comparing screenshots against baseline images. This is the primary integration testing mechanism for BokehJS.

### Baseline Comparison Types

```mermaid
graph TB
    TEST["Visual Test<br/>bokehjs/test/integration/"]
    
    subgraph "Baseline Files"
        BLF["Textual Baseline<br/>.blf file<br/>Element positions"]
        PNG["Visual Baseline<br/>.png file<br/>Pixel-by-pixel"]
    end
    
    subgraph "Test Execution"
        RENDER["Render Plot<br/>in Headless Browser"]
        CAPTURE["Capture Screenshot"]
        MEASURE["Measure Element Positions"]
    end
    
    subgraph "Comparison"
        TEXT_DIFF["Compare Positions<br/>Platform-independent"]
        PIXEL_DIFF["Compare Pixels<br/>Platform-dependent"]
    end
    
    TEST --> RENDER
    RENDER --> CAPTURE
    RENDER --> MEASURE
    
    CAPTURE --> PIXEL_DIFF
    MEASURE --> TEXT_DIFF
    
    BLF --> TEXT_DIFF
    PNG --> PIXEL_DIFF
    
    TEXT_DIFF --> PASS["Test Pass/Fail"]
    PIXEL_DIFF --> PASS
```

### Baseline File Types

**Textual Baselines (`.blf` files)**:
- Store pixel coordinates of DOM elements
- Platform-independent
- Plain text format
- Always generated for all tests

**Visual Baselines (`.png` files)**:
- Store reference screenshots
- Platform-dependent (affected by font rendering, etc.)
- Used for pixel-by-pixel comparison
- Optional, can be skipped for tests not requiring visual inspection

When adding new visual tests:
1. Run tests to generate initial baselines
2. Commit both `.blf` and `.png` files to repository
3. Test runner compares future runs against committed baselines

Sources: [docs/bokeh/source/docs/dev_guide/writing_tests.rst:152-200](), [docs/bokeh/source/docs/dev_guide/testing.rst:180-207]()

## Test Execution and Commands

### Python Test Commands

Execute from repository root:

| Command | Purpose |
|---------|---------|
| `pytest tests/codebase` | Run code quality checks |
| `pytest -m "not selenium" tests/unit` | Run Python unit tests (no Selenium) |
| `pytest tests/unit` | Run all Python unit tests |
| `pytest --cov=bokeh tests/unit` | Run with coverage report |
| `pytest tests/test_cross.py` | Run cross-integration tests |
| `pytest -n auto tests/unit` | Parallel execution (all CPUs) |
| `pytest -k test_name tests/unit` | Run specific tests by pattern |
| `pytest --driver=firefox tests/unit` | Use specific Selenium driver |

### BokehJS Test Commands

Execute from `bokehjs/` directory:

```bash
node make test        # Run all BokehJS tests
node make test:unit   # Run unit tests only
node make test:integration  # Run visual regression tests
node make lint        # Run ESLint checks
node make lint --fix  # Auto-fix lint issues
```

Sources: [docs/bokeh/source/docs/dev_guide/testing.rst:114-240](), [bokehjs/package.json:35-38]()

## Test Dependencies and Environments

### Python Test Environment

Test environments defined in [conda/*.yml]() files, versioned by Python version (3.10-3.13).

Key test dependencies:
- `pytest`: Test framework
- `pytest-cov`: Coverage reporting
- `pytest-xdist`: Parallel execution
- `selenium`: Browser automation
- `ChromeDriver` / `geckodriver`: Browser drivers
- `bokeh_sampledata`: Sample datasets

Create test environment:
```bash
conda env create -n bkdev -f conda/environment-test-3.10.yml
```

Sources: [docs/bokeh/source/docs/dev_guide/setup.rst:100-140](), [docs/bokeh/source/docs/dev_guide/testing.rst:52-78]()

### JavaScript Test Environment

Test dependencies from [bokehjs/test/package.json:14-38]():

```json
{
  "sinon": "Test mocking framework",
  "chrome-remote-interface": "Chrome DevTools Protocol",
  "pngjs": "PNG image manipulation",
  "express": "HTTP server for tests",
  "cors": "CORS middleware",
  "nunjucks": "Template rendering",
  "cli-progress": "Progress bars"
}
```

Install from `bokehjs/` directory:
```bash
npm ci
```

### Browser Requirements

**Required for BokehJS tests**: Chrome or Chromium 118+

**Selenium support**: Chrome, Firefox, or Safari with corresponding web drivers:
- ChromeDriver for Chrome
- geckodriver for Firefox
- SafariDriver (built-in)

Sources: [bokehjs/test/package.json:1-39](), [docs/bokeh/source/docs/dev_guide/bokehjs.rst:116-136]()

## Test Selection and Filtering

### Pytest Markers

Tests can be filtered using pytest markers defined in test files:

```bash
# Exclude Selenium-based tests
pytest -m "not selenium" tests/unit

# Include only Selenium tests
pytest -m "selenium" tests/unit
```

### Keyword Filtering

Filter tests by name pattern:

```bash
# Run only tests matching "plot"
pytest -k "plot" tests/unit

# Exclude tests matching "widget"
pytest -k "not widget" tests/unit
```

### Path Selection

Run specific test files or directories:

```bash
# Single test file
pytest tests/unit/bokeh/models/test_glyphs.py

# All tests in directory
pytest tests/unit/bokeh/models/

# Specific test function
pytest tests/unit/bokeh/test_objects.py::test_function_name
```

Sources: [docs/bokeh/source/docs/dev_guide/testing.rst:218-240]()

## Integration with Development Workflow

```mermaid
graph LR
    DEV["Developer<br/>Makes Changes"]
    PRE["Pre-commit Hooks<br/>scripts/hooks/install.py"]
    LOCAL["Local Tests<br/>pytest/node make test"]
    PR["Pull Request"]
    CI["CI/CD<br/>GitHub Actions"]
    MERGE["Merge"]
    
    DEV --> PRE
    PRE --> LOCAL
    LOCAL --> PR
    PR --> CI
    CI --> MERGE
    
    PRE -.->|runs| CODEBASE["Codebase Tests"]
    LOCAL -.->|runs| UNIT["Unit Tests"]
    CI -.->|runs| ALL["All Tests<br/>Multiple Environments"]
```

**Pre-commit hooks** ([scripts/hooks/install.py]()) automatically run:
1. Codebase quality tests (ruff, ESLint, isort)
2. Protected branch checks

**Local testing** validates changes before pushing:
- Code quality: `pytest tests/codebase`
- Python unit tests: `pytest -m "not selenium" tests/unit`
- BokehJS tests: `node make test` (from `bokehjs/`)

**CI/CD testing** runs comprehensive test suite on multiple platforms and Python versions (see [GitHub Actions](#5.2)).

Sources: [docs/bokeh/source/docs/dev_guide/setup.rst:180-220](), [docs/bokeh/source/docs/dev_guide/testing.rst:16-27]()

---

# Page: Python Library

# Python Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bokehjs/src/lib/base.ts](bokehjs/src/lib/base.ts)
- [bokehjs/src/lib/core/resolvers.ts](bokehjs/src/lib/core/resolvers.ts)
- [bokehjs/src/lib/document/defs.ts](bokehjs/src/lib/document/defs.ts)
- [bokehjs/src/lib/index.ts](bokehjs/src/lib/index.ts)
- [docs/bokeh/source/_images/examples/server/app/population.png](docs/bokeh/source/_images/examples/server/app/population.png)
- [docs/bokeh/source/_images/examples/server/app/population@2x.png](docs/bokeh/source/_images/examples/server/app/population@2x.png)
- [docs/bokeh/source/_templates/sections/footer.html](docs/bokeh/source/_templates/sections/footer.html)
- [docs/bokeh/source/docs/dev_guide/bokehjs.rst](docs/bokeh/source/docs/dev_guide/bokehjs.rst)
- [docs/bokeh/source/docs/dev_guide/documentation.rst](docs/bokeh/source/docs/dev_guide/documentation.rst)
- [docs/bokeh/source/docs/dev_guide/python.rst](docs/bokeh/source/docs/dev_guide/python.rst)
- [docs/bokeh/source/docs/dev_guide/setup.rst](docs/bokeh/source/docs/dev_guide/setup.rst)
- [docs/bokeh/source/docs/dev_guide/testing.rst](docs/bokeh/source/docs/dev_guide/testing.rst)
- [docs/bokeh/source/docs/dev_guide/writing_tests.rst](docs/bokeh/source/docs/dev_guide/writing_tests.rst)
- [docs/bokeh/source/docs/first_steps/first_steps_7.rst](docs/bokeh/source/docs/first_steps/first_steps_7.rst)
- [docs/bokeh/source/docs/gallery.json](docs/bokeh/source/docs/gallery.json)
- [docs/bokeh/source/docs/gallery.rst](docs/bokeh/source/docs/gallery.rst)
- [docs/bokeh/source/docs/user_guide/advanced/compat.rst](docs/bokeh/source/docs/user_guide/advanced/compat.rst)
- [docs/bokeh/source/docs/user_guide/output/export.rst](docs/bokeh/source/docs/user_guide/output/export.rst)
- [docs/bokeh/source/docs/user_guide/output/jupyter.rst](docs/bokeh/source/docs/user_guide/output/jupyter.rst)
- [docs/bokeh/source/docs/user_guide/topics/graph.rst](docs/bokeh/source/docs/user_guide/topics/graph.rst)
- [examples/output/jupyter/ipywidgets/README.md](examples/output/jupyter/ipywidgets/README.md)
- [examples/plotting/customjs_expr.py](examples/plotting/customjs_expr.py)
- [examples/plotting/filtering.py](examples/plotting/filtering.py)
- [examples/server/app/README.md](examples/server/app/README.md)
- [src/bokeh/document/__init__.py](src/bokeh/document/__init__.py)
- [src/bokeh/plotting/__init__.py](src/bokeh/plotting/__init__.py)
- [src/bokeh/sampledata/__init__.py](src/bokeh/sampledata/__init__.py)
- [src/bokeh/server/views/app_index.html](src/bokeh/server/views/app_index.html)
- [src/bokeh/util/strings.py](src/bokeh/util/strings.py)
- [tests/codebase/test_code_quality.py](tests/codebase/test_code_quality.py)
- [tests/codebase/test_no_request_host.py](tests/codebase/test_no_request_host.py)
- [tests/unit/bokeh/core/test_query.py](tests/unit/bokeh/core/test_query.py)
- [tests/unit/bokeh/util/test_strings.py](tests/unit/bokeh/util/test_strings.py)

</details>



## Purpose and Scope

The Python Library is the backend component of Bokeh, responsible for defining visualization models, managing data, and generating output for display in web browsers. This page provides an overview of the Python library's architecture, core components, and primary APIs.

For information about the JavaScript frontend that renders visualizations, see [BokehJS Frontend](#2). For details about the Bokeh Server's session management and WebSocket communication, see [Bokeh Server](#4).

## Architecture Overview

The Python library consists of several interconnected subsystems that work together to define, serialize, and output interactive visualizations:

```mermaid
graph TB
    subgraph "Python Library Core"
        Models["Models<br/>(HasProps subclasses)"]
        Properties["Properties<br/>(bokeh.core.properties)"]
        Document["Document<br/>(model container)"]
    end
    
    subgraph "Data Management"
        ColumnDataSource["ColumnDataSource"]
        DataDict["data: dict[str, array]"]
    end
    
    subgraph "Plotting APIs"
        Figure["Figure<br/>(bokeh.plotting)"]
        GlyphMethods["Glyph methods<br/>(scatter, line, etc)"]
    end
    
    subgraph "Output Generation"
        FileHTML["file_html<br/>(bokeh.embed)"]
        OutputFile["output_file<br/>(bokeh.io)"]
        OutputNotebook["output_notebook<br/>(bokeh.io)"]
        ExportPNG["export_png<br/>(bokeh.io)"]
    end
    
    subgraph "Serialization"
        Serializer["Serializer<br/>(bokeh.core.serialization)"]
        JSON["JSON Protocol"]
    end
    
    Models --> Properties
    Document --> Models
    ColumnDataSource --> DataDict
    Figure --> GlyphMethods
    GlyphMethods --> Models
    Figure --> ColumnDataSource
    Document --> Serializer
    Serializer --> JSON
    JSON --> FileHTML
    FileHTML --> OutputFile
    FileHTML --> OutputNotebook
    FileHTML --> ExportPNG
```

**Sources:**
- [src/bokeh/model.py]()
- [src/bokeh/core/properties.py]()
- [src/bokeh/document/__init__.py:1-50]()
- [src/bokeh/plotting/__init__.py:1-50]()
- [src/bokeh/io.py]()
- [src/bokeh/embed.py]()

## Source Code Organization

The Python library is located in the `src/bokeh/` directory with the following key modules:

| Directory/Module | Purpose |
|-----------------|---------|
| `src/bokeh/models/` | All Bokeh model definitions (glyphs, tools, widgets, layouts, etc.) |
| `src/bokeh/core/` | Core infrastructure: properties, serialization, validation, has_props |
| `src/bokeh/plotting/` | High-level plotting interface with `figure()` and glyph methods |
| `src/bokeh/io/` | Output functions: `output_file()`, `output_notebook()`, `show()`, `save()` |
| `src/bokeh/embed/` | HTML generation and embedding logic |
| `src/bokeh/document/` | Document container and change tracking |
| `src/bokeh/server/` | Bokeh server implementation (see [Bokeh Server](#4)) |
| `src/bokeh/colors/` | Color handling utilities |
| `src/bokeh/palettes.py` | Built-in color palettes |
| `src/bokeh/util/` | Utility functions (strings, serialization, warnings) |
| `src/bokeh/sampledata/` | Sample datasets for examples |

**Sources:**
- [docs/bokeh/source/docs/dev_guide/python.rst:47-95]()
- [src/bokeh/sampledata/__init__.py:1-30]()

## Model and Property System

All visualization elements in Bokeh are subclasses of `HasProps`, which provides a declarative property system for type-safe, serializable attributes. The model system ensures Python and JavaScript representations remain synchronized.

```mermaid
graph TB
    HasProps["HasProps<br/>(bokeh.core.has_props)"]
    Model["Model<br/>(bokeh.model)"]
    PropertyDescriptor["PropertyDescriptor<br/>(type checking)"]
    
    subgraph "Property Types"
        Int["Int"]
        Float["Float"]
        String["String"]
        List["List(item_type)"]
        Dict["Dict(key_type, value_type)"]
        Enum["Enum(*values)"]
        Instance["Instance(model_type)"]
        Either["Either(type1, type2, ...)"]
    end
    
    subgraph "Concrete Models"
        Plot["Plot"]
        Axis["Axis"]
        Glyph["Glyph"]
        Tool["Tool"]
        Widget["Widget"]
    end
    
    HasProps --> Model
    HasProps --> PropertyDescriptor
    PropertyDescriptor --> Int
    PropertyDescriptor --> Float
    PropertyDescriptor --> String
    PropertyDescriptor --> List
    PropertyDescriptor --> Dict
    PropertyDescriptor --> Enum
    PropertyDescriptor --> Instance
    PropertyDescriptor --> Either
    
    Model --> Plot
    Model --> Axis
    Model --> Glyph
    Model --> Tool
    Model --> Widget
```

Example model definition pattern:

```python
# From src/bokeh/models/some_model.py
from bokeh.model import Model
from bokeh.core.properties import Int, String, Either, List

class SomeModel(Model):
    prop1 = Int(default=127)
    prop2 = Either(Int, String)
    prop3 = List(Instance(SomeOtherModel))
```

The property system performs runtime validation, ensures type safety, and generates serialization metadata automatically. See [Model and Property System](#3.1) for detailed documentation.

**Sources:**
- [docs/bokeh/source/docs/dev_guide/python.rst:98-181]()
- [bokehjs/src/lib/document/defs.ts:1-50]()

## Data Management

### ColumnDataSource

The `ColumnDataSource` is the fundamental data container in Bokeh. It stores data as a dictionary mapping column names to arrays:

```python
from bokeh.models import ColumnDataSource

source = ColumnDataSource(data={
    'x': [1, 2, 3, 4, 5],
    'y': [2, 5, 8, 2, 7],
    'color': ['red', 'green', 'blue', 'red', 'green']
})
```

Data columns must be array-like (lists, NumPy arrays, pandas Series). The `ColumnDataSource` enables:
- Sharing data between multiple glyphs
- Linked selections across plots
- Efficient streaming updates
- Client-side data transformations

### Document System

The `Document` class is the container for all models in a visualization. It tracks:
- Model references and relationships
- Property change events
- Serialization state for transmission to BokehJS

```mermaid
graph TB
    Document["Document"]
    Models["models: list[Model]"]
    Roots["roots: list[Model]"]
    Callbacks["callbacks: dict"]
    
    Document --> Models
    Document --> Roots
    Document --> Callbacks
    
    Models --> Plot["Plot instances"]
    Models --> DataSource["DataSource instances"]
    Models --> Tools["Tool instances"]
    
    Roots --> LayoutDOM["LayoutDOM roots<br/>(top-level elements)"]
```

The document maintains the object graph, enabling serialization to JSON and synchronization with browser-side representations. See [Data Sources and Document System](#3.2) for more details.

**Sources:**
- [src/bokeh/document/__init__.py:1-30]()
- [examples/plotting/filtering.py:78-84]()

## Plotting Interface

The `bokeh.plotting` module provides a high-level API for creating visualizations through the `figure()` function and glyph methods.

```mermaid
graph LR
    figure["figure()"]
    Figure["Figure<br/>(Plot + Axes + Grid)"]
    GlyphAPI["Glyph Methods"]
    
    figure --> Figure
    Figure --> GlyphAPI
    
    subgraph "Glyph Methods"
        circle["circle()"]
        line["line()"]
        scatter["scatter()"]
        rect["rect()"]
        wedge["wedge()"]
        patches["patches()"]
    end
    
    GlyphAPI --> circle
    GlyphAPI --> line
    GlyphAPI --> scatter
    GlyphAPI --> rect
    GlyphAPI --> wedge
    GlyphAPI --> patches
    
    subgraph "Creates"
        GlyphRenderer["GlyphRenderer"]
        DataSource["ColumnDataSource"]
    end
    
    circle --> GlyphRenderer
    circle --> DataSource
```

Example usage pattern:

```python
from bokeh.plotting import figure, show

p = figure(width=400, height=400, title="Example")
p.circle([1, 2, 3], [4, 5, 6], size=10, color="navy")
show(p)
```

Each glyph method creates a `GlyphRenderer` that wraps a glyph model (e.g., `Circle`, `Line`) and a `ColumnDataSource`. The plotting interface automatically constructs axes, grids, and default tools. See [Plotting and Glyph API](#3.4) for comprehensive coverage.

**Sources:**
- [src/bokeh/plotting/__init__.py:1-30]()
- [docs/bokeh/source/docs/user_guide/topics/graph.rst:48-92]()

## Output and Embedding

The Python library provides multiple output targets through the `bokeh.io` and `bokeh.embed` modules:

```mermaid
graph TB
    subgraph "Output Functions"
        output_file["output_file()"]
        output_notebook["output_notebook()"]
        show["show()"]
        save["save()"]
        export_png["export_png()"]
    end
    
    subgraph "Core Generation"
        file_html["file_html()<br/>(bokeh.embed)"]
        Resources["Resources<br/>(mode: inline, cdn, server)"]
        Templates["Jinja2 Templates<br/>(bokeh.core.templates)"]
    end
    
    subgraph "Output Targets"
        StandaloneHTML["Standalone HTML File"]
        JupyterOutput["Jupyter Notebook Cell"]
        PNGFile["PNG Image File"]
    end
    
    output_file --> file_html
    output_notebook --> file_html
    show --> file_html
    save --> file_html
    export_png --> Selenium["Selenium<br/>(headless browser)"]
    
    file_html --> Resources
    file_html --> Templates
    
    Resources --> BokehJS["BokehJS Loading<br/>(inline/CDN/server)"]
    Templates --> HTMLGeneration["HTML Generation"]
    
    file_html --> StandaloneHTML
    file_html --> JupyterOutput
    Selenium --> PNGFile
```

### HTML Generation Workflow

1. **Configure output**: Call `output_file("plot.html")` or `output_notebook()`
2. **Create visualization**: Build plot with `figure()` and glyph methods
3. **Generate HTML**: Call `show()` or `save()` to invoke `file_html()`
4. **Resource embedding**: `Resources` class determines BokehJS loading strategy
5. **Template rendering**: Jinja2 templates generate final HTML with embedded JSON

### Resource Modes

| Mode | Description | Use Case |
|------|-------------|----------|
| `inline` | Embed full BokehJS in HTML | Completely self-contained files |
| `cdn` | Load BokehJS from CDN | Web hosting, smaller file size |
| `server` | Load from Bokeh server | Development with local builds |
| `absolute` | Absolute file paths | Local viewing with separate files |

### Jupyter Integration

The `output_notebook()` function enables inline display in Jupyter notebooks:

```python
from bokeh.plotting import output_notebook, figure, show

output_notebook()  # Load BokehJS in notebook
p = figure()
p.circle([1, 2], [3, 4])
show(p)  # Display inline
```

For JupyterLab, the `jupyter_bokeh` extension is required. See [Embedding and Output](#3.5) for detailed coverage including the critical `autoload_nb_js.js.jinja` template.

**Sources:**
- [docs/bokeh/source/docs/first_steps/first_steps_7.rst:1-113]()
- [docs/bokeh/source/docs/user_guide/output/jupyter.rst:1-100]()
- [docs/bokeh/source/docs/user_guide/output/export.rst:1-50]()

## Validation System

Bokeh includes a validation framework that checks model correctness and generates warnings or errors for common issues. Validators run automatically during document construction and can be invoked explicitly.

The validation system ensures:
- Property values match declared types
- Required properties are set
- Model relationships are valid
- References don't create circular dependencies

See [Validation System](#3.3) for complete documentation.

**Sources:**
- [docs/bokeh/source/docs/dev_guide/python.rst:98-181]()

## Extension System

Developers can create custom Bokeh models and extensions by:
1. Defining Python model classes that inherit from `Model`
2. Implementing corresponding TypeScript models and views
3. Using the compiler's `init` and `build` commands to package extensions

See [Extension System](#5.2) for detailed instructions on creating custom extensions.

**Sources:**
- [docs/bokeh/source/docs/dev_guide/bokehjs.rst:1-50]()

## Python-JavaScript Synchronization

The Python library maintains strict synchronization with BokehJS through:

1. **Model definitions**: Python models in `src/bokeh/models/` match TypeScript models in `bokehjs/src/lib/models/`
2. **Property types**: Python property types map to TypeScript property types
3. **Defaults tests**: Automated tests verify default values match between Python and JavaScript
4. **Serialization protocol**: JSON serialization preserves type information and object references

The defaults test baseline file [tests/baselines/defaults.json5]() defines canonical default values for all models. Any mismatch between Python and JavaScript breaks the entire system.

**Sources:**
- [docs/bokeh/source/docs/dev_guide/python.rst:98-145]()
- [bokehjs/src/lib/document/defs.ts:1-151]()
- [docs/bokeh/source/docs/dev_guide/testing.rst:180-207]()

---

# Page: Model and Property System

# Model and Property System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bokehjs/src/less/icons.less](bokehjs/src/less/icons.less)
- [bokehjs/src/less/icons/open.svg](bokehjs/src/less/icons/open.svg)
- [bokehjs/src/lib/base.ts](bokehjs/src/lib/base.ts)
- [bokehjs/src/lib/core/enums.ts](bokehjs/src/lib/core/enums.ts)
- [bokehjs/src/lib/core/hittest.ts](bokehjs/src/lib/core/hittest.ts)
- [bokehjs/src/lib/core/resolvers.ts](bokehjs/src/lib/core/resolvers.ts)
- [bokehjs/src/lib/document/defs.ts](bokehjs/src/lib/document/defs.ts)
- [bokehjs/src/lib/index.ts](bokehjs/src/lib/index.ts)
- [bokehjs/src/lib/models/glyphs/block.ts](bokehjs/src/lib/models/glyphs/block.ts)
- [bokehjs/src/lib/models/glyphs/index.ts](bokehjs/src/lib/models/glyphs/index.ts)
- [bokehjs/src/lib/models/glyphs/step.ts](bokehjs/src/lib/models/glyphs/step.ts)
- [bokehjs/src/lib/models/glyphs/webgl/step.ts](bokehjs/src/lib/models/glyphs/webgl/step.ts)
- [bokehjs/src/lib/models/tools/actions/action_tool.ts](bokehjs/src/lib/models/tools/actions/action_tool.ts)
- [bokehjs/src/lib/models/tools/actions/save_tool.ts](bokehjs/src/lib/models/tools/actions/save_tool.ts)
- [bokehjs/test/baselines/linux/Bug__in_issue_#12412__displays_canvas_step_glyph_with_incorrect_alpha.blf](bokehjs/test/baselines/linux/Bug__in_issue_#12412__displays_canvas_step_glyph_with_incorrect_alpha.blf)
- [bokehjs/test/baselines/linux/Bug__in_issue_#12412__displays_canvas_step_glyph_with_incorrect_alpha.png](bokehjs/test/baselines/linux/Bug__in_issue_#12412__displays_canvas_step_glyph_with_incorrect_alpha.png)
- [bokehjs/test/baselines/linux/Bug__in_issue_#12430__doesn't_correctly_show_selected_indices_of_Step_glyph.blf](bokehjs/test/baselines/linux/Bug__in_issue_#12430__doesn't_correctly_show_selected_indices_of_Step_glyph.blf)
- [bokehjs/test/baselines/linux/Bug__in_issue_#12430__doesn't_correctly_show_selected_indices_of_Step_glyph.png](bokehjs/test/baselines/linux/Bug__in_issue_#12430__doesn't_correctly_show_selected_indices_of_Step_glyph.png)
- [bokehjs/test/baselines/linux/Bug__in_issue_#14750__doesn't_allow_to_render_Block_glyph_with_reversed_axes.blf](bokehjs/test/baselines/linux/Bug__in_issue_#14750__doesn't_allow_to_render_Block_glyph_with_reversed_axes.blf)
- [bokehjs/test/baselines/linux/Bug__in_issue_#14750__doesn't_allow_to_render_Block_glyph_with_reversed_axes.png](bokehjs/test/baselines/linux/Bug__in_issue_#14750__doesn't_allow_to_render_Block_glyph_with_reversed_axes.png)
- [bokehjs/test/baselines/linux/Glyph_models__should_support_Step.png](bokehjs/test/baselines/linux/Glyph_models__should_support_Step.png)
- [bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_NaN.png](bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_NaN.png)
- [bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_pad_after.blf](bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_pad_after.blf)
- [bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_pad_after.png](bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_pad_after.png)
- [bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_pad_before.blf](bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_pad_before.blf)
- [bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_pad_before.png](bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_pad_before.png)
- [bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_pad_before_and_pad_after.blf](bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_pad_before_and_pad_after.blf)
- [bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_pad_before_and_pad_after.png](bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_pad_before_and_pad_after.png)
- [bokehjs/test/baselines/linux/Icons__should_support_all_icons_defined_in_less_icons.less.png](bokehjs/test/baselines/linux/Icons__should_support_all_icons_defined_in_less_icons.less.png)
- [bokehjs/test/baselines/linux/Tools__should_support_SaveTool's_setup_menu.png](bokehjs/test/baselines/linux/Tools__should_support_SaveTool's_setup_menu.png)
- [bokehjs/test/integration/glyphs/glyphs.ts](bokehjs/test/integration/glyphs/glyphs.ts)
- [bokehjs/test/unit/core/enums.ts](bokehjs/test/unit/core/enums.ts)
- [bokehjs/test/unit/core/hittest.ts](bokehjs/test/unit/core/hittest.ts)
- [docs/bokeh/source/docs/reference/models/glyphs/ngon.rst](docs/bokeh/source/docs/reference/models/glyphs/ngon.rst)
- [docs/bokeh/source/docs/releases/3.9.0.rst](docs/bokeh/source/docs/releases/3.9.0.rst)
- [docs/bokeh/source/docs/user_guide/basic/areas.rst](docs/bokeh/source/docs/user_guide/basic/areas.rst)
- [docs/bokeh/source/docs/user_guide/topics/graph.rst](docs/bokeh/source/docs/user_guide/topics/graph.rst)
- [src/bokeh/core/enums.py](src/bokeh/core/enums.py)
- [src/bokeh/models/glyphs.py](src/bokeh/models/glyphs.py)
- [src/bokeh/models/tools.py](src/bokeh/models/tools.py)
- [src/bokeh/plotting/glyph_api.py](src/bokeh/plotting/glyph_api.py)
- [src/bokeh/util/strings.py](src/bokeh/util/strings.py)
- [tests/baselines/defaults.json5](tests/baselines/defaults.json5)
- [tests/unit/bokeh/core/test_enums.py](tests/unit/bokeh/core/test_enums.py)
- [tests/unit/bokeh/core/test_query.py](tests/unit/bokeh/core/test_query.py)
- [tests/unit/bokeh/models/test_glyphs.py](tests/unit/bokeh/models/test_glyphs.py)
- [tests/unit/bokeh/util/test_strings.py](tests/unit/bokeh/util/test_strings.py)

</details>



This page documents Bokeh's model and property system, which provides the foundation for defining visualization components that synchronize between Python and JavaScript. This includes the `HasProps` base class, property type definitions, the model registry, and the mechanisms ensuring Python and JavaScript models remain synchronized.

For information about the overall Python-to-JavaScript architecture and JSON serialization protocol, see [Architecture](#1.1). For details about data sources and documents, see [Data Sources and Document System](#3.2).

## Overview

Bokeh's architecture relies on models—Python objects that mirror JavaScript counterparts. The model system uses a declarative property mechanism where each model class defines typed properties that can be serialized, validated, and synchronized across the Python/JavaScript boundary.

**Sources:** [src/bokeh/models/tools.py:1-237](), [src/bokeh/models/glyphs.py:1-1000]()

## HasProps Base Class

All Bokeh models inherit from `HasProps`, which provides the property declaration and management infrastructure. `HasProps` is an abstract base class located in `bokeh.core.has_props`.

### Class Hierarchy

```mermaid
graph TB
    HasProps["HasProps<br/>(bokeh.core.has_props)"]
    Model["Model<br/>(bokeh.model)"]
    DataModel["DataModel"]
    Annotation["Annotation"]
    Tool["Tool"]
    Glyph["Glyph"]
    
    HasProps --> Model
    Model --> DataModel
    Model --> Annotation
    Model --> Tool
    Model --> Glyph
    
    Tool --> ActionTool["ActionTool"]
    Tool --> GestureTool["GestureTool"]
    Tool --> InspectTool["InspectTool"]
    
    Glyph --> XYGlyph["XYGlyph"]
    Glyph --> LineGlyph["LineGlyph"]
    Glyph --> FillGlyph["FillGlyph"]
    
    ActionTool --> CustomAction["CustomAction"]
    ActionTool --> PlotActionTool["PlotActionTool"]
    
    GestureTool --> Drag["Drag"]
    GestureTool --> Scroll["Scroll"]
    GestureTool --> Tap["Tap"]
```

**Sources:** [src/bokeh/models/tools.py:184-311](), [src/bokeh/models/glyphs.py:161-217]()

### Model Base Class

The `Model` class extends `HasProps` and adds model-specific functionality like event callbacks and tags:

| Property | Type | Default | Purpose |
|----------|------|---------|---------|
| `name` | `Nullable(String)` | `null` | Optional name for the model |
| `tags` | `List(Any)` | `[]` | User-defined tags for organization |
| `js_event_callbacks` | `Dict(String, List(CustomJS))` | `{}` | JavaScript event callbacks |
| `js_property_callbacks` | `Dict(String, List(CustomJS))` | `{}` | Property change callbacks |
| `subscribed_events` | `Set(String)` | `set()` | Event subscriptions |
| `syncable` | `Bool` | `True` | Whether to sync across sessions |

**Sources:** [tests/baselines/defaults.json5:166-179](), [src/bokeh/models/tools.py:184-191]()

## Property System

Properties are declared as class attributes using property descriptor classes. Each property type provides validation, serialization, and default value handling.

### Property Declaration Pattern

```mermaid
graph LR
    Class["Model Class<br/>Definition"]
    PropDescriptor["Property<br/>Descriptor"]
    PropInstance["Property<br/>Instance"]
    Validation["Validation<br/>Logic"]
    Serialization["Serialization<br/>to JSON"]
    
    Class -->|"declares"| PropDescriptor
    PropDescriptor -->|"creates"| PropInstance
    PropInstance --> Validation
    PropInstance --> Serialization
```

### Example: Tool Properties

From the `Tool` class definition:

```python
# [src/bokeh/models/tools.py:193-219]()
icon = Nullable(IconLike, help="""
An icon to display in the toolbar.
...
""")

description = Nullable(String, help="""
A string describing the purpose of this tool.
...
""")

visible = Bool(default=True, help="""
Whether a tool button associated with this tool should appear in the toolbar.
""")

group = Either(String, Bool, default=True, help="""
The name of the group this tool belongs to.
...
""")
```

**Sources:** [src/bokeh/models/tools.py:193-219]()

### Example: Glyph Properties

From the `Marker` glyph class:

```python
# [src/bokeh/models/glyphs.py:183-216]()
x = NumberSpec(default=field("x"), help="""
The x-axis coordinates for the center of the markers.
""")

y = NumberSpec(default=field("y"), help="""
The y-axis coordinates for the center of the markers.
""")

size = SizeSpec(default=4, help="""
The size (diameter) values for the markers in screen space units.
""")

angle = AngleSpec(default=0.0, help="""
The angles to rotate the markers.
""")

line_props = Include(LineProps, help="""
The {prop} values for the markers.
""")

fill_props = Include(FillProps, help="""
The {prop} values for the markers.
""")
```

**Sources:** [src/bokeh/models/glyphs.py:183-216]()

## Property Types

Bokeh provides a rich taxonomy of property types organized into several categories:

### Core Property Types

| Type | Module | Purpose |
|------|--------|---------|
| `Bool` | `bokeh.core.property.primitive` | Boolean values |
| `Int` | `bokeh.core.property.primitive` | Integer values |
| `Float` | `bokeh.core.property.primitive` | Floating-point values |
| `String` | `bokeh.core.property.primitive` | String values |
| `Null` | `bokeh.core.property.primitive` | Null/None values |
| `Bytes` | `bokeh.core.property.primitive` | Binary data |

**Sources:** [src/bokeh/models/tools.py:79-86]()

### Container Property Types

| Type | Module | Purpose |
|------|--------|---------|
| `List` | `bokeh.core.property.container` | Lists of values |
| `Tuple` | `bokeh.core.property.container` | Fixed-length tuples |
| `Dict` | `bokeh.core.property.container` | Dictionaries |
| `Seq` | `bokeh.core.property.container` | Generic sequences |

**Sources:** [src/bokeh/models/tools.py:66-71]()

### Special Property Types

| Type | Module | Purpose |
|------|--------|---------|
| `Enum` | `bokeh.core.property.enum` | Enumerated values |
| `Instance` | `bokeh.core.property.instance` | Model references |
| `Nullable` | `bokeh.core.property.nullable` | Optional values |
| `Either` | `bokeh.core.property.either` | Union types |
| `Auto` | `bokeh.core.property.auto` | Automatic values |
| `Required` | `bokeh.core.property.required` | Mandatory values |

**Sources:** [src/bokeh/models/tools.py:64-87]()

### Data Specification Types

Data specification types allow properties to accept either scalar values or field references:

| Type | Purpose |
|------|---------|
| `NumberSpec` | Numeric values or field references |
| `SizeSpec` | Size values with units |
| `AngleSpec` | Angular values with units |
| `DistanceSpec` | Distance values with units |
| `StringSpec` | String values or field references |
| `ColorSpec` | Color values or field references |
| `MarkerSpec` | Marker type specifications |

**Sources:** [src/bokeh/models/glyphs.py:52-62]()

### Property Mixins

Property mixins group related properties for reuse across model classes:

```mermaid
graph TB
    LineProps["LineProps"]
    FillProps["FillProps"]
    TextProps["TextProps"]
    HatchProps["HatchProps"]
    ImageProps["ImageProps"]
    
    LineProps --> line_color["line_color"]
    LineProps --> line_alpha["line_alpha"]
    LineProps --> line_width["line_width"]
    LineProps --> line_join["line_join"]
    LineProps --> line_cap["line_cap"]
    LineProps --> line_dash["line_dash"]
    LineProps --> line_dash_offset["line_dash_offset"]
    
    FillProps --> fill_color["fill_color"]
    FillProps --> fill_alpha["fill_alpha"]
    
    TextProps --> text_color["text_color"]
    TextProps --> text_alpha["text_alpha"]
    TextProps --> text_font["text_font"]
    TextProps --> text_font_size["text_font_size"]
    TextProps --> text_baseline["text_baseline"]
    TextProps --> text_align["text_align"]
```

**Sources:** [src/bokeh/models/glyphs.py:83-92](), [tests/baselines/defaults.json5:2-152]()

## Enumeration System

Bokeh uses a custom enumeration system for constrained string values. Enumerations are defined using the `enumeration()` function and used with the `Enum` property type.

### Python Enumerations

```python
# [src/bokeh/core/enums.py:209-268]()
def enumeration(*values, case_sensitive=True, quote=False):
    """Create an Enumeration object from a sequence of values."""
    # Returns an Enumeration instance with validation
```

Example enumerations:

| Enumeration | Values |
|-------------|--------|
| `Anchor` | `"top_left"`, `"top_center"`, `"top_right"`, `"center_left"`, `"center_center"`, `"center_right"`, `"bottom_left"`, `"bottom_center"`, `"bottom_right"` |
| `Direction` | `"clock"`, `"anticlock"` |
| `Dimension` | `"width"`, `"height"` |
| `Dimensions` | `"width"`, `"height"`, `"both"` |
| `StepMode` | `"after"`, `"before"`, `"center"` |

**Sources:** [src/bokeh/core/enums.py:287-361](), [bokehjs/src/lib/core/enums.ts:1-359]()

### JavaScript Enumerations

JavaScript enumerations mirror Python definitions:

```typescript
// [bokehjs/src/lib/core/enums.ts:3-10]()
export const Align = Enum("start", "center", "end")
export type Align = typeof Align["__type__"]

export const Direction = Enum("clock", "anticlock")
export type Direction = typeof Direction["__type__"]

export const StepMode = Enum("after", "before", "center")
export type StepMode = typeof StepMode["__type__"]
```

**Sources:** [bokehjs/src/lib/core/enums.ts:1-231]()

## Model Registry

The model registry maintains a mapping between model names and their class definitions, enabling dynamic model instantiation during deserialization.

### Python Model Registry

```mermaid
graph LR
    ModelClass["Model Class<br/>Definition"]
    Registration["Automatic<br/>Registration"]
    Registry["Model Registry<br/>(global)"]
    Lookup["Name Lookup<br/>get_class()"]
    Instantiation["Model<br/>Instantiation"]
    
    ModelClass -->|"on import"| Registration
    Registration --> Registry
    Registry --> Lookup
    Lookup --> Instantiation
```

Models are automatically registered when their module is imported. The registry uses the qualified name (e.g., `"bokeh.models.tools.PanTool"`).

**Sources:** [src/bokeh/models/tools.py:1-158]()

### JavaScript Model Registry

```typescript
// [bokehjs/src/lib/base.ts:11-42]()
export const Models = new Proxy(default_resolver, {
  get(target: ModelResolver, name: PropertyKey, receiver: unknown): unknown {
    if (isString(name)) {
      const model = target.get(name)
      if (model != null) {
        return model
      }
    }
    return Reflect.get(target, name, receiver)
  },
  // ... additional proxy handlers
})
```

The `Models` proxy provides convenient access to registered models:

```typescript
// [bokehjs/src/lib/base.ts:48-54]()
export function register_models(models: {[key: string]: unknown} | unknown[], force: boolean = false): void {
  for (const model of isArray(models) ? models : values(models)) {
    if (is_HasProps(model)) {
      default_resolver.register(model, force)
    }
  }
}
```

**Sources:** [bokehjs/src/lib/base.ts:1-55]()

## Python/JavaScript Synchronization

The critical aspect of Bokeh's model system is maintaining synchronization between Python and JavaScript property definitions. This ensures that models behave identically on both sides.

### Synchronization Architecture

```mermaid
graph TB
    subgraph Python["Python Side"]
        PyModel["Model Class<br/>(HasProps)"]
        PyProps["Property<br/>Descriptors"]
        PyDefaults["Default<br/>Values"]
        PySerialize["JSON<br/>Serializer"]
    end
    
    subgraph Protocol["Synchronization Protocol"]
        DefaultsJSON["defaults.json5<br/>(canonical reference)"]
        DefaultsTest["Defaults Test<br/>(validation)"]
    end
    
    subgraph JavaScript["JavaScript Side"]
        JSModel["Model Class<br/>(HasProps)"]
        JSProps["Property<br/>Definitions"]
        JSDefaults["Default<br/>Values"]
        JSDeserialize["JSON<br/>Deserializer"]
    end
    
    PyModel --> PyProps
    PyProps --> PyDefaults
    PyDefaults --> PySerialize
    PySerialize --> DefaultsJSON
    
    DefaultsJSON --> DefaultsTest
    DefaultsTest -.validates.-> PyDefaults
    DefaultsTest -.validates.-> JSDefaults
    
    DefaultsJSON --> JSDeserialize
    JSDeserialize --> JSDefaults
    JSDefaults --> JSProps
    JSProps --> JSModel
```

**Sources:** [tests/baselines/defaults.json5:1-10000]()

### Property Default Values

The `defaults.json5` file serves as the canonical reference for property defaults across all models. This file is used by the defaults test to ensure Python and JavaScript implementations remain synchronized.

#### Mixin Defaults Example

```json5
// [tests/baselines/defaults.json5:2-72]()
FillProps: {
  fill_color: {
    type: "value",
    value: "gray",
  },
  fill_alpha: {
    type: "value",
    value: 1.0,
  },
},
LineProps: {
  line_color: {
    type: "value",
    value: "black",
  },
  line_alpha: {
    type: "value",
    value: 1.0,
  },
  line_width: {
    type: "value",
    value: 1,
  },
  line_join: {
    type: "value",
    value: "bevel",
  },
  line_cap: {
    type: "value",
    value: "butt",
  },
  line_dash: {
    type: "value",
    value: [],
  },
  line_dash_offset: {
    type: "value",
    value: 0,
  },
}
```

**Sources:** [tests/baselines/defaults.json5:2-98]()

#### Model Defaults Example

```json5
// [tests/baselines/defaults.json5:166-179]()
Model: {
  name: null,
  tags: [],
  js_event_callbacks: {
    type: "map",
  },
  js_property_callbacks: {
    type: "map",
  },
  subscribed_events: {
    type: "set",
  },
  syncable: true,
}
```

**Sources:** [tests/baselines/defaults.json5:166-179]()

### Model Definition Protocol

JavaScript models can be defined dynamically using model definitions deserialized from JSON:

```typescript
// [bokehjs/src/lib/document/defs.ts:10-43]()
export type ModelDef = {
  type: "model"
  name: string
  extends?: Ref
  properties?: PropertyDef[]
  overrides?: OverrideDef[]
}

export type PropertyDef = {
  name: string
  kind: KindRef
  default?: unknown
}

export type OverrideDef = {
  name: string
  default: unknown
}
```

**Sources:** [bokehjs/src/lib/document/defs.ts:10-43]()

### Kind System

The kind system defines property type specifications that can be serialized:

| Kind | Python Type | JavaScript Type |
|------|-------------|-----------------|
| `"Bool"` | `Bool` | `boolean` |
| `"Int"` | `Int` | `number` |
| `"Float"` | `Float` | `number` |
| `"Str"` | `String` | `string` |
| `["Nullable", kind]` | `Nullable(prop)` | `kind \| null` |
| `["List", kind]` | `List(prop)` | `kind[]` |
| `["Enum", ...values]` | `Enum(values)` | `enum` |
| `["Ref", ref]` | `Instance(model)` | `model` |

**Sources:** [bokehjs/src/lib/document/defs.ts:18-32]()

## Defaults Testing

The defaults test is a critical piece of infrastructure that validates Python and JavaScript property definitions match exactly. This test compares the serialized defaults from both implementations against the canonical `defaults.json5` file.

### Test Flow

```mermaid
graph TB
    PyModels["Python Models"]
    JSModels["JavaScript Models"]
    PyDefaults["Serialize Python<br/>Defaults"]
    JSDefaults["Serialize JavaScript<br/>Defaults"]
    Canonical["defaults.json5<br/>(canonical)"]
    Compare["Compare<br/>Defaults"]
    Pass["Test Pass"]
    Fail["Test Fail<br/>(mismatch detected)"]
    
    PyModels --> PyDefaults
    JSModels --> JSDefaults
    PyDefaults --> Compare
    JSDefaults --> Compare
    Canonical --> Compare
    Compare -->|"match"| Pass
    Compare -->|"mismatch"| Fail
```

The test ensures:
1. All property names match between Python and JavaScript
2. Default values are identical (accounting for type differences)
3. Property types are compatible
4. No properties are missing or extra on either side

**Sources:** [tests/baselines/defaults.json5:1-10000]()

## Property Specification Pattern

Data-driven properties use a specification pattern that allows values to be either scalar (constant for all data) or field references (from a data source):

### Specification Structure

```python
# Scalar value
glyph.line_width = 2

# Field reference
glyph.line_width = field("width")

# With transform
glyph.line_width = {"field": "width", "transform": mapper}
```

### Internal Representation

```json5
// Scalar specification
{
  "type": "value",
  "value": 2
}

// Field specification
{
  "type": "field",
  "field": "width"
}
```

**Sources:** [tests/baselines/defaults.json5:209-235](), [src/bokeh/models/glyphs.py:183-204]()

## Common Model Patterns

### Abstract Base Models

```python
# [src/bokeh/models/tools.py:183-191]()
@abstract
class Tool(Model):
    """A base class for all interactive tool types."""
    
    # explicit __init__ to support Init signatures
    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
```

The `@abstract` decorator marks classes that should not be instantiated directly.

**Sources:** [src/bokeh/models/tools.py:183-191](), [src/bokeh/models/glyphs.py:161-175]()

### Property Inheritance

Models inherit properties from their parent classes:

```python
# [src/bokeh/models/tools.py:253-271]()
@abstract
class ActionTool(Tool):
    """A base class for tools that are buttons in the toolbar."""
    pass

@abstract
class PlotActionTool(ActionTool):
    """A base class action tools acting on plots."""
    pass
```

All properties from `Tool` are inherited by `ActionTool` and `PlotActionTool`.

**Sources:** [src/bokeh/models/tools.py:253-271]()

### Property Overrides

Derived classes can override property defaults:

```python
# [src/bokeh/models/glyphs.py:741]()
line_color = Override(default=None)
```

The `Override` class allows changing just the default value without redefining the entire property.

**Sources:** [src/bokeh/models/glyphs.py:741]()

### Property Includes

Mixins are included using the `Include` class:

```python
# [src/bokeh/models/glyphs.py:206-216]()
line_props = Include(LineProps, help="""
The {prop} values for the markers.
""")

fill_props = Include(FillProps, help="""
The {prop} values for the markers.
""")

hatch_props = Include(HatchProps, help="""
The {prop} values for the markers.
""")
```

This pattern copies all properties from the mixin into the class.

**Sources:** [src/bokeh/models/glyphs.py:206-216]()

---

# Page: Data Sources and Document System

# Data Sources and Document System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bokehjs/src/lib/base.ts](bokehjs/src/lib/base.ts)
- [bokehjs/src/lib/core/resolvers.ts](bokehjs/src/lib/core/resolvers.ts)
- [bokehjs/src/lib/document/defs.ts](bokehjs/src/lib/document/defs.ts)
- [bokehjs/src/lib/index.ts](bokehjs/src/lib/index.ts)
- [docs/bokeh/source/docs/user_guide/topics/graph.rst](docs/bokeh/source/docs/user_guide/topics/graph.rst)
- [src/bokeh/util/strings.py](src/bokeh/util/strings.py)
- [tests/unit/bokeh/core/test_query.py](tests/unit/bokeh/core/test_query.py)
- [tests/unit/bokeh/util/test_strings.py](tests/unit/bokeh/util/test_strings.py)

</details>



This page describes the two fundamental data management systems in Bokeh: **Data Sources** (primarily `ColumnDataSource`) for storing tabular data and the **Document** container system for managing models and their serialization.

For information on the Model and Property System that underlies all Bokeh objects, see page [3.1](#3.1).

## Overview

**Data Sources and Document System Architecture**

```mermaid
graph TB
    subgraph "Python Backend"
        ColumnDataSource[ColumnDataSource<br/>Tabular data storage]
        Document[Document<br/>Model container]
        Models[Model instances<br/>Plot, Glyph, etc.]
        
        Models --> |"reference"| ColumnDataSource
        Document --> |"contains roots"| Models
        Document --> |"tracks all"| ColumnDataSource
    end
    
    subgraph "Serialization Layer"
        Serializer[Serialization<br/>util/serialization.py]
        JSONProtocol[JSON Protocol<br/>Type-safe format]
        
        Document --> Serializer
        ColumnDataSource --> Serializer
        Serializer --> JSONProtocol
    end
    
    subgraph "JavaScript Frontend"
        Deserializer[Deserializer<br/>document/defs.ts]
        ModelResolver[ModelResolver<br/>core/resolvers.ts]
        JSColumnDataSource[ColumnDataSource<br/>JavaScript instance]
        JSDocument[Document<br/>JavaScript instance]
        
        JSONProtocol --> Deserializer
        Deserializer --> ModelResolver
        ModelResolver --> JSColumnDataSource
        ModelResolver --> JSDocument
    end
```

**Key Responsibilities:**

| Component | Purpose |
|-----------|---------|
| `ColumnDataSource` | Column-based storage for visualization data with efficient updates |
| `Document` | Container managing model lifecycle, references, and root objects |
| Serialization | Converting Python models to JSON and deserializing in JavaScript |
| `ModelResolver` | Registry mapping model names to JavaScript classes |

Sources: [bokehjs/src/lib/document/defs.ts](), [bokehjs/src/lib/core/resolvers.ts](), [bokehjs/src/lib/base.ts](), [tests/unit/bokeh/core/test_query.py]()

## ColumnDataSource

`ColumnDataSource` is the primary data container in Bokeh for storing tabular data. It organizes data in columns (like a spreadsheet or dataframe), where each column is identified by a string name and contains an array of values.

### Data Structure

**ColumnDataSource stores data as a dictionary of columns:**

| Aspect | Description |
|--------|-------------|
| Storage format | `dict[str, list]` where keys are column names |
| Data access | Columns referenced by name in glyph specifications |
| Updates | Supports efficient partial updates and streaming |
| Sharing | Multiple glyphs/renderers can share the same data source |

**Usage Example from Graph Rendering:**

```python
# Node data source with required 'index' column
node_data_source.data = dict(
    index=node_indices,           # Required: unique node IDs
    fill_color=Spectral8          # Optional: styling data
)

# Edge data source with required 'start' and 'end' columns  
edge_data_source.data = dict(
    start=[0]*N,                  # Required: starting node index
    end=node_indices              # Required: ending node index
)
```

Sources: [docs/bokeh/source/docs/user_guide/topics/graph.rst:36-83](), [tests/unit/bokeh/core/test_query.py:79]()

### Required Column Names

Certain renderers require specific column names:

| Renderer Type | Required Columns | Purpose |
|---------------|------------------|---------|
| `GraphRenderer` nodes | `"index"` | Unique identifier for each node |
| `GraphRenderer` edges | `"start"`, `"end"` | Node indices defining edge endpoints |
| Explicit edge paths | `"xs"`, `"ys"` | Lists of coordinate paths |

Sources: [docs/bokeh/source/docs/user_guide/topics/graph.rst:36-42](), [docs/bokeh/source/docs/user_guide/topics/graph.rst:125-131]()

### Glyph Integration

Glyphs reference `ColumnDataSource` columns using field names:

```python
# Glyph properties reference column names as strings
scatter = Scatter(x="x", y="y", fill_color="red", size=5)
plot.add_glyph(source, scatter)

# The glyph reads values from source.data["x"] and source.data["y"]
```

This indirection allows:
- Multiple glyphs to share the same data
- Dynamic updates by modifying the data source
- Selection states to be tracked independently

Sources: [docs/bokeh/source/docs/user_guide/topics/graph.rst:94-98](), [tests/unit/bokeh/core/test_query.py:94-101]()

### Data Updates and Events

When data in a `ColumnDataSource` changes, events are generated:

| Event Type | When Fired |
|------------|------------|
| `ColumnDataChangedEvent` | Complete replacement of data dictionary |
| `ColumnsStreamedEvent` | New data appended to existing columns |
| `ColumnsPatchedEvent` | Partial updates to specific indices |

These events enable efficient synchronization between Python and JavaScript without retransmitting the entire dataset.

Sources: [tests/unit/bokeh/document/test_events__document.py]()

## Document as Model Container

The `Document` class is the central container that manages all model instances in a Bokeh visualization. It tracks root models, maintains references, and coordinates serialization.

### Document Structure

**Document Component Architecture**

```mermaid
graph TB
    subgraph "Document"
        Doc[Document instance]
        Roots[roots: list<br/>Top-level models]
        ModelManager[models: DocumentModelManager<br/>Model tracking]
        ModuleManager[modules: DocumentModuleManager<br/>Python module tracking]
        
        Doc --> Roots
        Doc --> ModelManager
        Doc --> ModuleManager
        
        Roots --> Plot1[Plot]
        Roots --> Layout1[Layout]
        
        Plot1 --> Renderers[renderers]
        Renderers --> GlyphRenderer[GlyphRenderer]
        GlyphRenderer --> CDS[ColumnDataSource]
        GlyphRenderer --> Glyph[Glyph]
        
        ModelManager --> |"tracks by ID"| AllModels[All model instances]
        AllModels -.contains.-> Plot1
        AllModels -.contains.-> GlyphRenderer
        AllModels -.contains.-> CDS
    end
```

**Key Properties:**

| Property | Type | Purpose |
|----------|------|---------|
| `roots` | `list[Model]` | Top-level models (entry points) |
| `models` | `DocumentModelManager` | Tracks all models by ID and name |
| `modules` | `DocumentModuleManager` | Manages Python modules for server apps |
| `title` | `str` | Document title |

Sources: [tests/unit/bokeh/document/test_models.py]()

### Root Models

Root models are entry points to the model graph. When you add a root, the `Document` automatically discovers and tracks all referenced models.

**Root Model Operations:**

```python
# Adding a root model (automatically discovers all references)
document.add_root(model)

# Removing a root model
document.remove_root(model)

# Accessing all roots
roots = document.roots
```

**Reference Discovery:**

When a model is added as a root, the `Document`:
1. Traverses all property values
2. Discovers referenced models (plots, glyphs, data sources, etc.)
3. Adds them to the model tracking system
4. Generates `RootAddedEvent`

Sources: [tests/unit/bokeh/document/test_models.py:57-70]()

## Model Registration and Resolution

Bokeh uses a model registry system to map model names (strings) to their corresponding Python or JavaScript classes. This enables serialization and deserialization.

### ModelResolver (JavaScript)

**ModelResolver Implementation:**

```mermaid
graph LR
    subgraph "JavaScript Model Resolution"
        DefaultResolver[default_resolver<br/>ModelResolver instance]
        Models[Models proxy<br/>base.ts]
        
        RegisterModels[register_models<br/>function]
        ModelClass[HasProps subclass]
        
        RegisterModels --> |"registers"| DefaultResolver
        ModelClass --> RegisterModels
        DefaultResolver --> |"provides"| Models
        
        Models --> |"get('Plot')"| PlotClass[Plot class]
        Models --> |"get('ColumnDataSource')"| CDSClass[ColumnDataSource class]
    end
```

**Key Functions:**

| Function/Class | Location | Purpose |
|----------------|----------|---------|
| `ModelResolver` | [bokehjs/src/lib/core/resolvers.ts:3-31]() | Maintains `Map<string, typeof HasProps>` |
| `default_resolver` | [bokehjs/src/lib/base.ts:7]() | Global singleton resolver |
| `Models` | [bokehjs/src/lib/base.ts:11-42]() | Proxy for accessing models by name |
| `register_models()` | [bokehjs/src/lib/base.ts:48-54]() | Registers models with resolver |

**Usage:**

```typescript
// Get model class by qualified name
const PlotClass = Models.get("bokeh.models.Plot")

// Check if model exists
if ("Plot" in Models) { ... }

// List all registered models
const names = default_resolver.names
```

Sources: [bokehjs/src/lib/base.ts:1-55](), [bokehjs/src/lib/core/resolvers.ts:1-32]()

### Model Lookup and Querying

Python provides query capabilities for finding models in a document:

**Query Operations:**

| Query Type | Selector | Example |
|------------|----------|---------|
| By type | `dict(type=ModelClass)` | `find(refs, dict(type=Plot))` |
| By name | `dict(name="myname")` | `find(refs, dict(name="myscatter"))` |
| By tag | `dict(tags="tag")` | `find(refs, dict(tags="foo"))` |
| Disjunction | `{OR: [dict(...), ...]}` | `{OR: [dict(type=Axis), dict(name="x")]}` |

Sources: [tests/unit/bokeh/core/test_query.py:118-223]()

## Serialization and Deserialization

Bokeh's architecture relies on converting Python models to JSON and then deserializing them in JavaScript. This process must preserve all type information and property values.

### Python to JSON Serialization

**Python serialization** (located in `src/bokeh/util/serialization.py`) converts model instances to JSON:

| Data Type | Serialization |
|-----------|---------------|
| Primitive types | Direct JSON encoding |
| Model references | `{"id": "model-id"}` reference objects |
| Arrays/lists | JSON arrays |
| Dictionaries | JSON objects |
| Special types | Custom encoding (colors, dates, etc.) |

Sources: High-level overview diagram (Python-JavaScript Architecture Bridge)

### ModelDef Structure

JavaScript receives models as `ModelDef` objects that define the model structure:

**ModelDef Type Definition:**

```typescript
type ModelDef = {
  type: "model"
  name: string              // Fully qualified model name
  extends?: Ref             // Base class reference
  properties?: PropertyDef[]
  overrides?: OverrideDef[]
}

type PropertyDef = {
  name: string              // Property name
  kind: KindRef            // Type specification
  default?: unknown        // Default value
}
```

**KindRef Types (Type System):**

| KindRef | Description | Example |
|---------|-------------|---------|
| Primitive | `"Int"`, `"Float"`, `"Str"`, `"Bool"` | Basic types |
| `["Nullable", KindRef]` | Optional value | `["Nullable", "Int"]` |
| `["List", KindRef]` | Array of values | `["List", "Float"]` |
| `["Dict", KindRef]` | Dictionary values | `["Dict", "Any"]` |
| `["Ref", Ref]` | Model reference | `["Ref", {id: "ColumnDataSource"}]` |
| `["Enum", ...string[]]` | Enumeration | `["Enum", "start", "end"]` |

Sources: [bokehjs/src/lib/document/defs.ts:10-43]()

### JavaScript Deserialization

**decode_def Function (JavaScript):**

The `decode_def` function in [bokehjs/src/lib/document/defs.ts:45-151]() converts `ModelDef` to JavaScript model classes:

```mermaid
graph TB
    subgraph "Deserialization Process"
        ModelDef[ModelDef JSON]
        DecodeDef[decode_def function<br/>defs.ts]
        
        BaseResolution[Resolve base class<br/>Model or custom]
        CreateClass[Create class extending base]
        
        KindOf[kind_of helper<br/>Convert KindRef to Kind]
        DefineProps[Define properties<br/>model.define]
        OverrideProps[Override defaults<br/>model.override]
        
        Register[Register with resolver]
        
        ModelDef --> DecodeDef
        DecodeDef --> BaseResolution
        BaseResolution --> CreateClass
        CreateClass --> KindOf
        KindOf --> DefineProps
        DefineProps --> OverrideProps
        OverrideProps --> Register
    end
```

**Deserialization Steps:**

1. **Resolve base class**: Look up extends reference (defaults to `Model`)
2. **Create derived class**: `class extends base { static __qualified__ = def.name }`
3. **Convert property types**: Map `KindRef` to `kinds.Kind<T>` instances
4. **Define properties**: Call `model.define<any>({[name]: [kind, default]})`
5. **Apply overrides**: Call `model.override<any>({[name]: default})`
6. **Register**: Add to deserializer's resolver

Sources: [bokehjs/src/lib/document/defs.ts:45-151]()

### Kind Type Resolution

The `kind_of` helper function maps `KindRef` specifications to runtime type validators:

**Example Conversions:**

```typescript
// Primitive
"Int" → kinds.Int

// Nullable
["Nullable", "Str"] → kinds.Nullable(kinds.Str)

// List
["List", "Float"] → kinds.List(kinds.Float)

// Model reference
["Ref", {id: "Plot"}] → kinds.Ref(PlotClass)

// Complex nested type
["List", ["Nullable", ["Ref", {id: "ColumnDataSource"}]]]
  → kinds.List(kinds.Nullable(kinds.Ref(ColumnDataSourceClass)))
```

This type system ensures JavaScript models have the same type constraints as their Python counterparts.

Sources: [bokehjs/src/lib/document/defs.ts:47-112]()

## Complete Data Flow Example

**End-to-End: Python Model → JSON → JavaScript Model**

```mermaid
graph TB
    subgraph "Python Side"
        PythonCode[Python Code:<br/>source = ColumnDataSource<br/>data=dict x=[1,2], y=[3,4]]
        PythonModel[ColumnDataSource instance<br/>ID: 'abc123']
        Document[Document.add_root plot]
        
        PythonCode --> PythonModel
        PythonModel --> Document
    end
    
    subgraph "Serialization"
        Serialize[Serializer traverses<br/>model properties]
        JSONOutput[JSON output:<br/>type: 'model'<br/>name: 'ColumnDataSource'<br/>id: 'abc123'<br/>properties: data: ...]
        
        Document --> Serialize
        Serialize --> JSONOutput
    end
    
    subgraph "JavaScript Side"
        JSONInput[Receive JSON]
        DecodeDef[decode_def<br/>creates JS class]
        Resolver[Resolver.get<br/>'ColumnDataSource']
        Instantiate[new ColumnDataSource<br/>props from JSON]
        JSModel[JavaScript model<br/>ID: 'abc123']
        
        JSONOutput --> JSONInput
        JSONInput --> DecodeDef
        DecodeDef --> Resolver
        Resolver --> Instantiate
        Instantiate --> JSModel
    end
```

**Step-by-Step Process:**

1. **Python**: Create `ColumnDataSource(data=dict(x=[1,2], y=[3,4]))`
2. **Python**: Add to document via plot/renderer
3. **Serialization**: Convert to JSON with `ModelDef` structure
4. **JavaScript**: Receive JSON, parse `ModelDef`
5. **JavaScript**: Call `decode_def()` to get/create model class
6. **JavaScript**: Instantiate with deserialized properties
7. **Result**: JavaScript `ColumnDataSource` mirrors Python instance

Sources: [bokehjs/src/lib/document/defs.ts](), [bokehjs/src/lib/base.ts](), [bokehjs/src/lib/core/resolvers.ts]()

## Document Events and Synchronization

Changes to the `Document` or its models generate events that enable synchronization:

**Event Hierarchy:**

```mermaid
graph TB
    DocumentChangedEvent[DocumentChangedEvent<br/>Base event]
    
    DocumentPatchedEvent[DocumentPatchedEvent<br/>Serializable events]
    SessionEvents[SessionCallbackAdded<br/>SessionCallbackRemoved]
    
    ModelChangedEvent[ModelChangedEvent<br/>Property changes]
    RootEvents[RootAddedEvent<br/>RootRemovedEvent]
    TitleChangedEvent[TitleChangedEvent]
    
    DataEvents[ColumnDataChangedEvent<br/>ColumnsStreamedEvent<br/>ColumnsPatchedEvent]
    
    DocumentChangedEvent --> DocumentPatchedEvent
    DocumentChangedEvent --> SessionEvents
    
    DocumentPatchedEvent --> ModelChangedEvent
    DocumentPatchedEvent --> RootEvents
    DocumentPatchedEvent --> TitleChangedEvent
    
    ModelChangedEvent --> DataEvents
```

**Key Event Types:**

| Event | Trigger | Contains |
|-------|---------|----------|
| `ModelChangedEvent` | Property value changes | Model ID, attribute name, old/new value |
| `ColumnDataChangedEvent` | `data` dict replaced | Complete new data dictionary |
| `ColumnsStreamedEvent` | Data appended | New rows to append |
| `ColumnsPatchedEvent` | Specific indices updated | Patch instructions |
| `RootAddedEvent` | `add_root()` called | New root model |

These events are serialized and transmitted to connected clients for live synchronization.

Sources: [tests/unit/bokeh/document/test_events__document.py]()

## Summary

The Bokeh Document System provides a robust framework for managing models, tracking changes, and ensuring consistent state. It serves as the foundation for Bokeh's interactive visualizations, particularly in server-based applications.

Key components include:
- Document class for managing models
- DocumentModelManager for efficient model tracking
- Event system for change propagation
- Thread-safety mechanisms
- Module management for server contexts
- ServerSession for client-server communication

Together, these components enable the creation of complex, interactive visualizations that can be rendered in the browser and synchronized between Python and JavaScript.

---

# Page: Validation System

# Validation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bokehjs/src/lib/models/graphs/graph_hit_test_policy.ts](bokehjs/src/lib/models/graphs/graph_hit_test_policy.ts)
- [bokehjs/test/unit/models/graphs/graph_hit_test_policy.ts](bokehjs/test/unit/models/graphs/graph_hit_test_policy.ts)
- [tests/unit/bokeh/core/test_validation.py](tests/unit/bokeh/core/test_validation.py)

</details>



## Purpose and Scope

The Validation System provides a framework for checking the integrity of Bokeh models and reporting errors and warnings to users. It enables model authors to define validation rules using decorators, executes these checks on model instances, and processes any issues found by logging them appropriately. The system also includes a mechanism to selectively suppress warnings.

This document covers the validation decorators (`@error`, `@warning`), the check execution process (`check_integrity`), issue processing (`process_validation_issues`), and warning suppression (`silence`). For information about the Model and Property System that these validations check, see [Model and Property System](#3.1). For information about the Document System that triggers validation, see [Document System](#3.2).

---

## System Overview

The validation system operates in three phases:

1. **Definition Phase**: Model authors decorate validation methods with `@error` or `@warning` decorators
2. **Execution Phase**: `check_integrity()` collects and executes all validation checks across model instances
3. **Processing Phase**: `process_validation_issues()` logs errors and warnings, respecting any silenced warnings

```mermaid
graph TB
    subgraph "Definition Phase"
        ModelDef["Model Definition"]
        ErrorDec["@error decorator"]
        WarnDec["@warning decorator"]
        ValidMethod["Validation methods"]
    end
    
    subgraph "Execution Phase"
        CheckIntegrity["check_integrity()"]
        CollectChecks["Collect validation methods"]
        ExecuteChecks["Execute each check"]
        ValidationIssues["ValidationIssues<br/>(error, warning lists)"]
    end
    
    subgraph "Processing Phase"
        ProcessIssues["process_validation_issues()"]
        CheckSilenced["Check if warning silenced"]
        LogError["log.error()"]
        LogWarn["log.warning()"]
    end
    
    subgraph "Silence Mechanism"
        SilenceFunc["silence(warning, False)"]
        Silencers["_silencers set"]
    end
    
    ModelDef --> ErrorDec
    ModelDef --> WarnDec
    ErrorDec --> ValidMethod
    WarnDec --> ValidMethod
    
    ValidMethod --> CheckIntegrity
    CheckIntegrity --> CollectChecks
    CollectChecks --> ExecuteChecks
    ExecuteChecks --> ValidationIssues
    
    ValidationIssues --> ProcessIssues
    ProcessIssues --> CheckSilenced
    CheckSilenced -->|error| LogError
    CheckSilenced -->|warning not silenced| LogWarn
    
    SilenceFunc --> Silencers
    Silencers --> CheckSilenced
```

**Sources**: [tests/unit/bokeh/core/test_validation.py:1-258]()

---

## Core Data Structures

### ValidationIssue

`ValidationIssue` represents a single validation problem found during checking. It contains:

| Field | Type | Description |
|-------|------|-------------|
| `code` | `int` | Numeric error/warning code |
| `name` | `str` | Human-readable name (e.g., "EXT:E") |
| `description` | `str` | General description of the issue type |
| `text` | `str` | Specific details about this instance |

Example from tests: `ValidationIssue(9999, "EXT:E", "Custom extension reports error", "err")`

### ValidationIssues

`ValidationIssues` is a container that separates errors from warnings:

```python
ValidationIssues(
    error=[ValidationIssue(...), ...],
    warning=[ValidationIssue(...), ...]
)
```

This structure allows the system to process errors and warnings differently.

### Error and Warning Enumerations

The `Error` and `Warning` classes define predefined validation issue types. Each has:
- `.code`: Numeric identifier
- `.name`: String identifier
- `.description`: Explanation of the issue
- `.all()`: Class method that returns all defined errors/warnings

**Sources**: [tests/unit/bokeh/core/test_validation.py:24-28](), [tests/unit/bokeh/core/test_validation.py:44-66]()

---

## Validation Decorators

### @error Decorator

The `@error` decorator marks a method as an error check. The method should return `None` if validation passes, or a string describing the problem if it fails.

**Usage with predefined errors:**
```python
@error(Error.SOME_ERROR_TYPE)
def _check_something(self):
    if condition_fails:
        return "description of what went wrong"
    return None
```

**Usage with custom errors:**
```python
@error("MY_CUSTOM_ERROR")
def _check_custom(self):
    if custom_condition_fails:
        return "custom error details"
    return None
```

Custom errors use code `9999` and are prefixed with `"EXT:"` in the name field (e.g., `"EXT:MY_CUSTOM_ERROR"`).

### @warning Decorator

The `@warning` decorator works identically to `@error` but creates warnings instead of errors. Warnings can be suppressed using the `silence()` mechanism.

**Example from tests:**
```python
class Mod(Model):
    foo = Int(default=0)

    @error("E")
    def _check_error(self):
        if self.foo > 5: 
            return "err"

    @warning("W")
    def _check_warning(self):
        if self.foo < -5: 
            return "wrn"
```

**Sources**: [tests/unit/bokeh/core/test_validation.py:44-88](), [tests/unit/bokeh/core/test_validation.py:90-101]()

---

## Check Execution

### check_integrity()

The `check_integrity()` function executes all validation checks across a collection of models and returns aggregated results.

**Signature:**
```python
def check_integrity(models: list[Model]) -> ValidationIssues
```

**Process:**
1. Iterate through all provided models
2. Find all methods decorated with `@error` or `@warning`
3. Execute each validation method
4. Collect returned error messages into `ValidationIssue` objects
5. Return `ValidationIssues` with separated error and warning lists

**Example usage:**
```python
m = Mod(foo=10)  # Will trigger error check
issues = check_integrity([m])
# issues.error = [ValidationIssue(9999, "EXT:E", ...)]
# issues.warning = []
```

```mermaid
graph TB
    Start["check_integrity(models)"]
    IterModels["For each model in models"]
    FindChecks["Find decorated validation methods"]
    IterChecks["For each validation check"]
    ExecuteCheck["Execute check method"]
    CheckResult{"Return value?"}
    CreateIssue["Create ValidationIssue"]
    AddToList["Add to error or warning list"]
    ReturnIssues["Return ValidationIssues"]
    
    Start --> IterModels
    IterModels --> FindChecks
    FindChecks --> IterChecks
    IterChecks --> ExecuteCheck
    ExecuteCheck --> CheckResult
    CheckResult -->|"None"| IterChecks
    CheckResult -->|"string"| CreateIssue
    CreateIssue --> AddToList
    AddToList --> IterChecks
    IterChecks -->|done| IterModels
    IterModels -->|done| ReturnIssues
```

**Sources**: [tests/unit/bokeh/core/test_validation.py:102-122]()

---

## Processing Validation Issues

### process_validation_issues()

The `process_validation_issues()` function logs validation issues to the console using Python's logging framework.

**Signature:**
```python
def process_validation_issues(issues: ValidationIssues) -> None
```

**Behavior:**
- **Errors**: Always logged via `log.error()`
- **Warnings**: Logged via `log.warning()` unless silenced

The function checks the `_silencers` set before logging warnings. If a warning's code is in the silencers set, it is not logged.

**Example:**
```python
m = Mod(foo=10)
issues = check_integrity([m])
process_validation_issues(issues)  # Logs error to console
```

```mermaid
graph TB
    Start["process_validation_issues(issues)"]
    IterErrors["For each error in issues.error"]
    LogError["log.error(error details)"]
    IterWarnings["For each warning in issues.warning"]
    CheckSilenced{"warning.code<br/>in _silencers?"}
    LogWarning["log.warning(warning details)"]
    Skip["Skip (silenced)"]
    End["Return"]
    
    Start --> IterErrors
    IterErrors --> LogError
    LogError --> IterErrors
    IterErrors -->|done| IterWarnings
    IterWarnings --> CheckSilenced
    CheckSilenced -->|No| LogWarning
    CheckSilenced -->|Yes| Skip
    LogWarning --> IterWarnings
    Skip --> IterWarnings
    IterWarnings -->|done| End
```

**Sources**: [tests/unit/bokeh/core/test_validation.py:123-150](), [tests/unit/bokeh/core/test_validation.py:223-249]()

---

## Silence Mechanism

The `silence()` function allows users to suppress specific warnings. This is useful when a warning is expected or not relevant to a particular use case.

### silence() Function

**Signature:**
```python
def silence(warning: Warning, silence: bool = True) -> set
```

**Parameters:**
- `warning`: A `Warning` enum object (not a string)
- `silence`: If `True`, adds warning to silencers; if `False`, removes it

**Returns:** The updated `_silencers` set

**Behavior:**
- When `silence=True`: Adds the warning to the internal `_silencers` set
- When `silence=False`: Removes the warning from the `_silencers` set
- Silencing the same warning multiple times is a no-op
- Removing a warning not in silencers is a no-op

**Example usage:**
```python
from bokeh.core.validation.warnings import EXT

# Suppress EXT warnings
silence(EXT)

# Model with warning condition
m = Mod(foo=-10)
issues = check_integrity([m])
process_validation_issues(issues)  # Warning not logged

# Re-enable warnings
silence(EXT, False)
issues = check_integrity([m])
process_validation_issues(issues)  # Warning logged
```

**Error handling:**
The function validates that the input is a `Warning` object:
```python
if not isinstance(warning, Warning):
    raise ValueError("Input to silence should be a warning object")
```

**Sources**: [tests/unit/bokeh/core/test_validation.py:153-220]()

---

## Complete Validation Workflow

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Model as "Model Class"
    participant CheckInt as "check_integrity()"
    participant ProcIssues as "process_validation_issues()"
    participant Silencers as "_silencers set"
    participant Logger as "log.error/warning()"
    
    Note over Model: Definition Phase
    User->>Model: Define model with @error/@warning methods
    
    Note over User,CheckInt: Execution Phase
    User->>Model: Create model instance
    User->>CheckInt: check_integrity([model])
    CheckInt->>Model: Find validation methods
    CheckInt->>Model: Execute each check
    Model-->>CheckInt: Return error/warning strings or None
    CheckInt-->>User: Return ValidationIssues
    
    Note over User,Logger: Processing Phase
    User->>ProcIssues: process_validation_issues(issues)
    
    loop For each error
        ProcIssues->>Logger: log.error(error)
    end
    
    loop For each warning
        ProcIssues->>Silencers: Check if silenced
        alt Warning not silenced
            ProcIssues->>Logger: log.warning(warning)
        else Warning silenced
            ProcIssues->>ProcIssues: Skip
        end
    end
```

**Sources**: [tests/unit/bokeh/core/test_validation.py:1-258]()

---

## Code Entity Reference

| Entity | Location | Purpose |
|--------|----------|---------|
| `@error` decorator | `bokeh.core.validation` | Marks method as error check |
| `@warning` decorator | `bokeh.core.validation` | Marks method as warning check |
| `check_integrity()` | `bokeh.core.validation` | Executes all validation checks |
| `process_validation_issues()` | `bokeh.core.validation` | Logs validation issues |
| `silence()` | `bokeh.core.validation` | Suppresses specific warnings |
| `ValidationIssue` | `bokeh.core.validation.check` | Represents single issue |
| `ValidationIssues` | `bokeh.core.validation.check` | Container for errors/warnings |
| `Error` | `bokeh.core.validation.issue` | Predefined error types |
| `Warning` | `bokeh.core.validation.issue` | Predefined warning types |
| `EXT` | `bokeh.core.validation.warnings` | Custom extension warning |

**Sources**: [tests/unit/bokeh/core/test_validation.py:24-31](), [tests/unit/bokeh/core/test_validation.py:154]()

---

## Usage Patterns

### Adding Validation to a Model

1. Import the validation decorator
2. Define a validation method that returns `None` or an error string
3. Decorate the method with `@error()` or `@warning()`

```python
from bokeh.model import Model
from bokeh.core.validation import error, warning

class MyModel(Model):
    @error("INVALID_STATE")
    def _check_state(self):
        if self.is_invalid():
            return "Model is in invalid state"
        return None
```

### Checking Models Programmatically

```python
from bokeh.core.validation import check_integrity, process_validation_issues

models = [model1, model2, model3]
issues = check_integrity(models)
process_validation_issues(issues)  # Logs to console
```

### Temporarily Suppressing Warnings

```python
from bokeh.core.validation import silence
from bokeh.core.validation.warnings import SOME_WARNING

try:
    silence(SOME_WARNING)
    # Code that triggers warning
finally:
    silence(SOME_WARNING, False)  # Re-enable
```

**Sources**: [tests/unit/bokeh/core/test_validation.py:90-101](), [tests/unit/bokeh/core/test_validation.py:153-167]()

---

# Page: Plotting and Glyph API

# Plotting and Glyph API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bokehjs/src/less/icons.less](bokehjs/src/less/icons.less)
- [bokehjs/src/less/icons/open.svg](bokehjs/src/less/icons/open.svg)
- [bokehjs/src/lib/core/enums.ts](bokehjs/src/lib/core/enums.ts)
- [bokehjs/src/lib/core/hittest.ts](bokehjs/src/lib/core/hittest.ts)
- [bokehjs/src/lib/models/glyphs/block.ts](bokehjs/src/lib/models/glyphs/block.ts)
- [bokehjs/src/lib/models/glyphs/index.ts](bokehjs/src/lib/models/glyphs/index.ts)
- [bokehjs/src/lib/models/glyphs/step.ts](bokehjs/src/lib/models/glyphs/step.ts)
- [bokehjs/src/lib/models/glyphs/webgl/step.ts](bokehjs/src/lib/models/glyphs/webgl/step.ts)
- [bokehjs/src/lib/models/tools/actions/action_tool.ts](bokehjs/src/lib/models/tools/actions/action_tool.ts)
- [bokehjs/src/lib/models/tools/actions/save_tool.ts](bokehjs/src/lib/models/tools/actions/save_tool.ts)
- [bokehjs/test/baselines/linux/Bug__in_issue_#12412__displays_canvas_step_glyph_with_incorrect_alpha.blf](bokehjs/test/baselines/linux/Bug__in_issue_#12412__displays_canvas_step_glyph_with_incorrect_alpha.blf)
- [bokehjs/test/baselines/linux/Bug__in_issue_#12412__displays_canvas_step_glyph_with_incorrect_alpha.png](bokehjs/test/baselines/linux/Bug__in_issue_#12412__displays_canvas_step_glyph_with_incorrect_alpha.png)
- [bokehjs/test/baselines/linux/Bug__in_issue_#12430__doesn't_correctly_show_selected_indices_of_Step_glyph.blf](bokehjs/test/baselines/linux/Bug__in_issue_#12430__doesn't_correctly_show_selected_indices_of_Step_glyph.blf)
- [bokehjs/test/baselines/linux/Bug__in_issue_#12430__doesn't_correctly_show_selected_indices_of_Step_glyph.png](bokehjs/test/baselines/linux/Bug__in_issue_#12430__doesn't_correctly_show_selected_indices_of_Step_glyph.png)
- [bokehjs/test/baselines/linux/Bug__in_issue_#14750__doesn't_allow_to_render_Block_glyph_with_reversed_axes.blf](bokehjs/test/baselines/linux/Bug__in_issue_#14750__doesn't_allow_to_render_Block_glyph_with_reversed_axes.blf)
- [bokehjs/test/baselines/linux/Bug__in_issue_#14750__doesn't_allow_to_render_Block_glyph_with_reversed_axes.png](bokehjs/test/baselines/linux/Bug__in_issue_#14750__doesn't_allow_to_render_Block_glyph_with_reversed_axes.png)
- [bokehjs/test/baselines/linux/Glyph_models__should_support_Step.png](bokehjs/test/baselines/linux/Glyph_models__should_support_Step.png)
- [bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_NaN.png](bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_NaN.png)
- [bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_pad_after.blf](bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_pad_after.blf)
- [bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_pad_after.png](bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_pad_after.png)
- [bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_pad_before.blf](bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_pad_before.blf)
- [bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_pad_before.png](bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_pad_before.png)
- [bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_pad_before_and_pad_after.blf](bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_pad_before_and_pad_after.blf)
- [bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_pad_before_and_pad_after.png](bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_pad_before_and_pad_after.png)
- [bokehjs/test/baselines/linux/Icons__should_support_all_icons_defined_in_less_icons.less.png](bokehjs/test/baselines/linux/Icons__should_support_all_icons_defined_in_less_icons.less.png)
- [bokehjs/test/baselines/linux/Tools__should_support_SaveTool's_setup_menu.png](bokehjs/test/baselines/linux/Tools__should_support_SaveTool's_setup_menu.png)
- [bokehjs/test/integration/glyphs/glyphs.ts](bokehjs/test/integration/glyphs/glyphs.ts)
- [bokehjs/test/unit/core/enums.ts](bokehjs/test/unit/core/enums.ts)
- [bokehjs/test/unit/core/hittest.ts](bokehjs/test/unit/core/hittest.ts)
- [docs/bokeh/source/_images/examples/server/app/population.png](docs/bokeh/source/_images/examples/server/app/population.png)
- [docs/bokeh/source/_images/examples/server/app/population@2x.png](docs/bokeh/source/_images/examples/server/app/population@2x.png)
- [docs/bokeh/source/_templates/sections/footer.html](docs/bokeh/source/_templates/sections/footer.html)
- [docs/bokeh/source/docs/dev_guide/bokehjs.rst](docs/bokeh/source/docs/dev_guide/bokehjs.rst)
- [docs/bokeh/source/docs/dev_guide/documentation.rst](docs/bokeh/source/docs/dev_guide/documentation.rst)
- [docs/bokeh/source/docs/dev_guide/python.rst](docs/bokeh/source/docs/dev_guide/python.rst)
- [docs/bokeh/source/docs/dev_guide/setup.rst](docs/bokeh/source/docs/dev_guide/setup.rst)
- [docs/bokeh/source/docs/dev_guide/testing.rst](docs/bokeh/source/docs/dev_guide/testing.rst)
- [docs/bokeh/source/docs/dev_guide/writing_tests.rst](docs/bokeh/source/docs/dev_guide/writing_tests.rst)
- [docs/bokeh/source/docs/first_steps/first_steps_7.rst](docs/bokeh/source/docs/first_steps/first_steps_7.rst)
- [docs/bokeh/source/docs/gallery.json](docs/bokeh/source/docs/gallery.json)
- [docs/bokeh/source/docs/gallery.rst](docs/bokeh/source/docs/gallery.rst)
- [docs/bokeh/source/docs/reference/models/glyphs/ngon.rst](docs/bokeh/source/docs/reference/models/glyphs/ngon.rst)
- [docs/bokeh/source/docs/releases/3.9.0.rst](docs/bokeh/source/docs/releases/3.9.0.rst)
- [docs/bokeh/source/docs/user_guide/advanced/compat.rst](docs/bokeh/source/docs/user_guide/advanced/compat.rst)
- [docs/bokeh/source/docs/user_guide/basic/areas.rst](docs/bokeh/source/docs/user_guide/basic/areas.rst)
- [docs/bokeh/source/docs/user_guide/output/export.rst](docs/bokeh/source/docs/user_guide/output/export.rst)
- [docs/bokeh/source/docs/user_guide/output/jupyter.rst](docs/bokeh/source/docs/user_guide/output/jupyter.rst)
- [examples/output/jupyter/ipywidgets/README.md](examples/output/jupyter/ipywidgets/README.md)
- [examples/plotting/customjs_expr.py](examples/plotting/customjs_expr.py)
- [examples/plotting/filtering.py](examples/plotting/filtering.py)
- [examples/server/app/README.md](examples/server/app/README.md)
- [src/bokeh/core/enums.py](src/bokeh/core/enums.py)
- [src/bokeh/document/__init__.py](src/bokeh/document/__init__.py)
- [src/bokeh/models/glyphs.py](src/bokeh/models/glyphs.py)
- [src/bokeh/models/tools.py](src/bokeh/models/tools.py)
- [src/bokeh/plotting/__init__.py](src/bokeh/plotting/__init__.py)
- [src/bokeh/plotting/glyph_api.py](src/bokeh/plotting/glyph_api.py)
- [src/bokeh/sampledata/__init__.py](src/bokeh/sampledata/__init__.py)
- [src/bokeh/server/views/app_index.html](src/bokeh/server/views/app_index.html)
- [tests/baselines/defaults.json5](tests/baselines/defaults.json5)
- [tests/codebase/test_code_quality.py](tests/codebase/test_code_quality.py)
- [tests/codebase/test_no_request_host.py](tests/codebase/test_no_request_host.py)
- [tests/unit/bokeh/core/test_enums.py](tests/unit/bokeh/core/test_enums.py)
- [tests/unit/bokeh/models/test_glyphs.py](tests/unit/bokeh/models/test_glyphs.py)

</details>



## Purpose and Scope

The Plotting and Glyph API provides the high-level Python interface for creating visualizations in Bokeh. This API consists of convenience methods for adding visual marks (glyphs) to plots, along with the underlying glyph model classes and property system that define their appearance and behavior.

This document covers:
- The `GlyphAPI` class and its convenience methods for adding glyphs
- Glyph model classes and their hierarchy
- The property system (visual mixins and data specifications)
- Glyph method decorators and renderer creation

For information about the low-level model and property system, see [Model and Property System](#3.1). For rendering implementation details in BokehJS, see [Glyph and Graph Rendering](#2.2.2). For the broader plotting interface including figure creation, see documentation on `bokeh.plotting`.

**Sources:** [src/bokeh/plotting/glyph_api.py:1-300](), [src/bokeh/models/glyphs.py:1-160]()

---

## Architecture Overview

The plotting and glyph API operates through a layered architecture where high-level convenience methods create low-level model objects that are serialized to BokehJS for rendering.

```mermaid
graph TB
    subgraph "User-Facing API Layer"
        Figure["Figure<br/>(plotting interface)"]
        GlyphAPI["GlyphAPI<br/>Convenience methods"]
    end
    
    subgraph "Decorator Layer"
        GlyphMethod["@glyph_method<br/>decorator"]
        MarkerMethod["@marker_method<br/>decorator"]
    end
    
    subgraph "Model Creation Layer"
        GlyphModels["Glyph Models<br/>Circle, Line, Rect, etc."]
        DataSource["ColumnDataSource<br/>Data container"]
        GlyphRenderer["GlyphRenderer<br/>Rendering wrapper"]
    end
    
    subgraph "Property System"
        PropertySpecs["Property Specs<br/>NumberSpec, DistanceSpec, etc."]
        VisualMixins["Visual Mixins<br/>LineProps, FillProps, HatchProps"]
    end
    
    subgraph "Serialization & Rendering"
        JSONSerialization["JSON Serialization<br/>Python to JavaScript"]
        BokehJSGlyphs["BokehJS Glyph Views<br/>Browser rendering"]
    end
    
    Figure --> GlyphAPI
    GlyphAPI --> GlyphMethod
    GlyphAPI --> MarkerMethod
    
    GlyphMethod --> GlyphModels
    MarkerMethod --> GlyphModels
    
    GlyphModels --> PropertySpecs
    GlyphModels --> VisualMixins
    
    GlyphMethod --> DataSource
    GlyphMethod --> GlyphRenderer
    
    GlyphRenderer --> JSONSerialization
    DataSource --> JSONSerialization
    JSONSerialization --> BokehJSGlyphs
```

**Key Components:**

| Component | Purpose | File Location |
|-----------|---------|---------------|
| `GlyphAPI` | Provides convenience methods like `circle()`, `line()`, `rect()` | [src/bokeh/plotting/glyph_api.py:48-300]() |
| Glyph Models | Define visual mark types (Circle, Line, Patch, etc.) | [src/bokeh/models/glyphs.py:160-1200]() |
| `@glyph_method` | Decorator that creates GlyphRenderer from method call | [src/bokeh/plotting/_decorators.py]() |
| Property Specs | Define how properties map to data (scalars, fields, expressions) | [src/bokeh/core/property/dataspec.py]() |
| Visual Mixins | Group related visual properties (line, fill, hatch, text) | [src/bokeh/core/property_mixins.py]() |

**Sources:** [src/bokeh/plotting/glyph_api.py:48-62](), [src/bokeh/models/glyphs.py:1-160]()

---

## GlyphAPI Class

The `GlyphAPI` class is the central convenience API that bundles all glyph renderer methods. It provides methods for each supported glyph type, decorated to automatically create and configure `GlyphRenderer` instances.

### Class Structure

```mermaid
graph LR
    GlyphAPI["GlyphAPI"]
    
    subgraph "Properties"
        Plot["plot: Plot | None"]
        Coords["coordinates: CoordinateMapping | None"]
    end
    
    subgraph "Area Glyphs"
        AnnularWedge["annular_wedge()"]
        Annulus["annulus()"]
        Block["block()"]
        Quad["quad()"]
        Rect["rect()"]
        HBar["hbar()"]
        VBar["vbar()"]
    end
    
    subgraph "Line Glyphs"
        Arc["arc()"]
        Bezier["bezier()"]
        Line["line()"]
        MultiLine["multi_line()"]
        Step["step()"]
        Ray["ray()"]
    end
    
    subgraph "Marker Glyphs"
        Circle["circle()"]
        Asterisk["asterisk()"]
        Cross["cross()"]
        Diamond["diamond()"]
        Square["square()"]
        Triangle["triangle()"]
    end
    
    subgraph "Patch Glyphs"
        Patch["patch()"]
        Patches["patches()"]
        MultiPolygons["multi_polygons()"]
    end
    
    subgraph "Image & Text Glyphs"
        Image["image()"]
        ImageRGBA["image_rgba()"]
        ImageURL["image_url()"]
        Text["text()"]
    end
    
    GlyphAPI --> Plot
    GlyphAPI --> Coords
    GlyphAPI --> AnnularWedge
    GlyphAPI --> Annulus
    GlyphAPI --> Line
    GlyphAPI --> Circle
    GlyphAPI --> Patch
    GlyphAPI --> Image
```

### Method Signature Pattern

All glyph methods in `GlyphAPI` follow a consistent pattern:

```python
@glyph_method(glyphs.Circle)
def circle(self, **kwargs: Any) -> GlyphRenderer:
    pass
```

The decorator handles:
1. Creating the glyph model instance (e.g., `glyphs.Circle`)
2. Processing keyword arguments into property values
3. Creating or using a `ColumnDataSource` for data
4. Wrapping in a `GlyphRenderer`
5. Adding to the parent plot if available

**Sources:** [src/bokeh/plotting/glyph_api.py:48-300](), [src/bokeh/plotting/_decorators.py]()

---

## Glyph Categories

Bokeh provides over 30 glyph types organized into logical categories. Each glyph type has specific positioning properties and visual properties.

### Complete Glyph Inventory

| Glyph Type | Category | Positioning Properties | Visual Properties | File Reference |
|------------|----------|----------------------|-------------------|----------------|
| `AnnularWedge` | Radial | x, y, inner_radius, outer_radius, start_angle, end_angle, direction | Line, Fill, Hatch | [src/bokeh/models/glyphs.py:233-284]() |
| `Annulus` | Radial | x, y, inner_radius, outer_radius | Line, Fill, Hatch | [src/bokeh/models/glyphs.py:286-325]() |
| `Arc` | Line | x, y, radius, start_angle, end_angle, direction | Line | [src/bokeh/models/glyphs.py:327-366]() |
| `Bezier` | Line | x0, y0, x1, y1, cx0, cy0, cx1, cy1 | Line | [src/bokeh/models/glyphs.py:368-419]() |
| `Block` | Area | x, y, width, height | Line, Fill, Hatch | [src/bokeh/models/glyphs.py:421-460]() |
| `Circle` | Marker | x, y, radius OR size | Line, Fill, Hatch | [src/bokeh/models/glyphs.py:462-520]() |
| `Ellipse` | Area | x, y, width, height, angle | Line, Fill, Hatch | [src/bokeh/models/glyphs.py:522-565]() |
| `HArea` | Area | x1, x2, y | Fill, Hatch | [src/bokeh/models/glyphs.py:567-599]() |
| `HAreaStep` | Area | x1, x2, y, step_mode | Fill, Hatch | [src/bokeh/models/glyphs.py:601-642]() |
| `HBar` | Area | y, height, left, right | Line, Fill, Hatch | [src/bokeh/models/glyphs.py:644-684]() |
| `HexTile` | Area | q, r, size, orientation | Line, Fill, Hatch | [src/bokeh/models/glyphs.py:686-749]() |
| `Image` | Image | x, y, dw, dh, image | Image | [src/bokeh/models/glyphs.py:751-850]() |
| `ImageRGBA` | Image | x, y, dw, dh, image | Image | [src/bokeh/models/glyphs.py:852-900]() |
| `ImageURL` | Image | x, y, url, w, h, angle | None | [src/bokeh/models/glyphs.py:902-1000]() |
| `Line` | Line | x, y | Line | [src/bokeh/models/glyphs.py:1002-1050]() |
| `MultiLine` | Line | xs, ys | Line | [src/bokeh/models/glyphs.py:1052-1100]() |
| `MultiPolygons` | Area | xs, ys | Line, Fill, Hatch | [src/bokeh/models/glyphs.py:1102-1150]() |
| `Patch` | Area | x, y | Line, Fill, Hatch | [src/bokeh/models/glyphs.py:1152-1200]() |
| `Patches` | Area | xs, ys | Line, Fill, Hatch | [src/bokeh/models/glyphs.py:1202-1250]() |
| `Quad` | Area | left, right, top, bottom | Line, Fill, Hatch | [src/bokeh/models/glyphs.py:1252-1300]() |
| `Rect` | Area | x, y, width, height, angle | Line, Fill, Hatch | [src/bokeh/models/glyphs.py:1302-1360]() |
| `Scatter` | Marker | x, y, size, angle, marker | Line, Fill, Hatch | [src/bokeh/models/glyphs.py:1362-1420]() |
| `Segment` | Line | x0, y0, x1, y1 | Line | [src/bokeh/models/glyphs.py:1422-1470]() |
| `Step` | Line | x, y, mode, pad_before, pad_after | Line | [src/bokeh/models/glyphs.py:1472-1530]() |
| `Text` | Text | x, y, text, angle | Text | [src/bokeh/models/glyphs.py:1532-1600]() |
| `VArea` | Area | x, y1, y2 | Fill, Hatch | [src/bokeh/models/glyphs.py:1602-1650]() |
| `VAreaStep` | Area | x, y1, y2, step_mode | Fill, Hatch | [src/bokeh/models/glyphs.py:1652-1700]() |
| `VBar` | Area | x, width, top, bottom | Line, Fill, Hatch | [src/bokeh/models/glyphs.py:1702-1750]() |
| `Wedge` | Radial | x, y, radius, start_angle, end_angle, direction | Line, Fill, Hatch | [src/bokeh/models/glyphs.py:1752-1800]() |

### Marker Glyph Types

The `Scatter` glyph and marker-specific methods support the following marker types (defined in [src/bokeh/core/enums.py:482-489]()):

`"asterisk"`, `"circle"`, `"circle_cross"`, `"circle_dot"`, `"circle_x"`, `"circle_y"`, `"cross"`, `"dash"`, `"diamond"`, `"diamond_cross"`, `"diamond_dot"`, `"dot"`, `"hex"`, `"hex_dot"`, `"inverted_triangle"`, `"plus"`, `"square"`, `"square_cross"`, `"square_dot"`, `"square_pin"`, `"square_x"`, `"star"`, `"star_dot"`, `"triangle"`, `"triangle_dot"`, `"triangle_pin"`, `"x"`, `"y"`

**Sources:** [src/bokeh/models/glyphs.py:110-155](), [src/bokeh/core/enums.py:482-489](), [src/bokeh/plotting/glyph_api.py:63-300]()

---

## Property System

The property system defines how glyph visual attributes are specified and mapped to data. Properties can be provided as scalars (single values), field references (column names), or expressions (transforms).

### Visual Property Mixins

```mermaid
graph TB
    subgraph "Property Mixin Classes"
        LineProps["LineProps<br/>Line styling"]
        FillProps["FillProps<br/>Fill styling"]
        HatchProps["HatchProps<br/>Hatch patterns"]
        TextProps["TextProps<br/>Text styling"]
        ImageProps["ImageProps<br/>Image transparency"]
    end
    
    subgraph "LineProps Properties"
        LineColor["line_color: ColorSpec<br/>default: 'black'"]
        LineAlpha["line_alpha: NumberSpec<br/>default: 1.0"]
        LineWidth["line_width: NumberSpec<br/>default: 1"]
        LineJoin["line_join: Enum<br/>default: 'bevel'"]
        LineCap["line_cap: Enum<br/>default: 'butt'"]
        LineDash["line_dash: DashPattern<br/>default: []"]
    end
    
    subgraph "FillProps Properties"
        FillColor["fill_color: ColorSpec<br/>default: 'gray'"]
        FillAlpha["fill_alpha: NumberSpec<br/>default: 1.0"]
    end
    
    subgraph "HatchProps Properties"
        HatchColor["hatch_color: ColorSpec<br/>default: 'black'"]
        HatchAlpha["hatch_alpha: NumberSpec<br/>default: 1.0"]
        HatchScale["hatch_scale: NumberSpec<br/>default: 12.0"]
        HatchPattern["hatch_pattern: HatchPattern<br/>default: null"]
    end
    
    subgraph "TextProps Properties"
        TextFont["text_font: StringSpec<br/>default: 'helvetica'"]
        TextFontSize["text_font_size: StringSpec<br/>default: '16px'"]
        TextColor["text_color: ColorSpec<br/>default: '#444444'"]
        TextAlign["text_align: Enum<br/>default: 'left'"]
        TextBaseline["text_baseline: Enum<br/>default: 'bottom'"]
    end
    
    LineProps --> LineColor
    LineProps --> LineAlpha
    LineProps --> LineWidth
    LineProps --> LineJoin
    LineProps --> LineCap
    LineProps --> LineDash
    
    FillProps --> FillColor
    FillProps --> FillAlpha
    
    HatchProps --> HatchColor
    HatchProps --> HatchAlpha
    HatchProps --> HatchScale
    HatchProps --> HatchPattern
    
    TextProps --> TextFont
    TextProps --> TextFontSize
    TextProps --> TextColor
    TextProps --> TextAlign
    TextProps --> TextBaseline
```

### Property Default Values

Default values for all property mixins are defined in [tests/baselines/defaults.json5:2-152]():

| Mixin | Properties | Default Values |
|-------|-----------|----------------|
| `LineProps` | line_color, line_alpha, line_width, line_join, line_cap, line_dash, line_dash_offset | black, 1.0, 1, bevel, butt, [], 0 |
| `FillProps` | fill_color, fill_alpha | gray, 1.0 |
| `HatchProps` | hatch_color, hatch_alpha, hatch_scale, hatch_pattern, hatch_weight, hatch_extra | black, 1.0, 12.0, null, 1.0, {} |
| `TextProps` | text_color, text_alpha, text_font, text_font_size, text_font_style, text_align, text_baseline, text_line_height, text_outline_color, text_outline_width | #444444, 1.0, helvetica, 16px, normal, left, bottom, 1.2, null, 1 |
| `ImageProps` | global_alpha | 1.0 |

**Sources:** [tests/baselines/defaults.json5:2-152](), [src/bokeh/core/property_mixins.py]()

### Property Specification Types

Properties use specialized specification classes to define how values map to data:

```mermaid
graph LR
    subgraph "Specification Classes"
        NumberSpec["NumberSpec<br/>Numeric values"]
        DistanceSpec["DistanceSpec<br/>Screen/data distances"]
        AngleSpec["AngleSpec<br/>Angular values"]
        ColorSpec["ColorSpec<br/>Colors"]
        StringSpec["StringSpec<br/>Text values"]
        MarkerSpec["MarkerSpec<br/>Marker types"]
        SizeSpec["SizeSpec<br/>Sizes in screen units"]
    end
    
    subgraph "Value Types"
        Scalar["Scalar Value<br/>e.g., 10, 'red'"]
        Field["Field Reference<br/>field('column_name')"]
        Expression["Expression<br/>transform or expr"]
    end
    
    NumberSpec --> Scalar
    NumberSpec --> Field
    NumberSpec --> Expression
    
    DistanceSpec --> Scalar
    DistanceSpec --> Field
    DistanceSpec --> Expression
    
    ColorSpec --> Scalar
    ColorSpec --> Field
    ColorSpec --> Expression
```

**Example Usage:**

```python
# Scalar values
p.circle(x=[1, 2, 3], y=[1, 2, 3], size=10, color="red")

# Field references
from bokeh.core.property.vectorization import field
p.circle(x=field("x"), y=field("y"), size=field("size"), color=field("color"))

# Mixed scalar and field
p.circle(x=[1, 2, 3], y=[1, 2, 3], size=field("sizes"), color="blue")
```

**Sources:** [src/bokeh/core/property/dataspec.py](), [src/bokeh/core/property/vectorization.py](), [tests/baselines/defaults.json5:2-152]()

---

## Glyph Hierarchy

Glyph model classes inherit from a hierarchy of base classes that provide common functionality and property groups.

```mermaid
graph TB
    Model["Model<br/>Base for all Bokeh models"]
    Glyph["Glyph<br/>Abstract base for all glyphs"]
    
    XYGlyph["XYGlyph<br/>Has x, y properties"]
    ConnectedXYGlyph["ConnectedXYGlyph<br/>Connected x, y sequences"]
    RadialGlyph["RadialGlyph<br/>Has radius property"]
    
    LineGlyph["LineGlyph<br/>+ LineProps mixin"]
    FillGlyph["FillGlyph<br/>+ FillProps mixin"]
    HatchGlyph["HatchGlyph<br/>+ HatchProps mixin"]
    TextGlyph["TextGlyph<br/>+ TextProps mixin"]
    
    Marker["Marker<br/>XYGlyph + Line + Fill + Hatch"]
    LRTBGlyph["LRTBGlyph<br/>Left, Right, Top, Bottom"]
    
    Circle["Circle<br/>RadialGlyph + Line + Fill + Hatch"]
    Line["Line<br/>ConnectedXYGlyph + LineProps"]
    Rect["Rect<br/>XYGlyph + Line + Fill + Hatch"]
    HBar["HBar<br/>LRTBGlyph"]
    VBar["VBar<br/>LRTBGlyph"]
    Patch["Patch<br/>XYGlyph + Line + Fill + Hatch"]
    Text["Text<br/>XYGlyph + TextProps"]
    
    Model --> Glyph
    
    Glyph --> XYGlyph
    Glyph --> ConnectedXYGlyph
    
    XYGlyph --> RadialGlyph
    
    Glyph --> LineGlyph
    Glyph --> FillGlyph
    Glyph --> HatchGlyph
    Glyph --> TextGlyph
    
    XYGlyph --> Marker
    LineGlyph --> Marker
    FillGlyph --> Marker
    HatchGlyph --> Marker
    
    Glyph --> LRTBGlyph
    
    RadialGlyph --> Circle
    LineGlyph --> Circle
    FillGlyph --> Circle
    HatchGlyph --> Circle
    
    ConnectedXYGlyph --> Line
    LineGlyph --> Line
    
    XYGlyph --> Rect
    LineGlyph --> Rect
    FillGlyph --> Rect
    HatchGlyph --> Rect
    
    LRTBGlyph --> HBar
    LRTBGlyph --> VBar
    
    XYGlyph --> Patch
    LineGlyph --> Patch
    FillGlyph --> Patch
    HatchGlyph --> Patch
    
    XYGlyph --> Text
    TextGlyph --> Text
```

### Base Class Responsibilities

| Base Class | Purpose | Key Properties |
|------------|---------|----------------|
| `Glyph` | Root for all glyphs | visible, x_range_name, y_range_name, syncable, decorations | 
| `XYGlyph` | Provides x, y positioning | x, y (as NumberSpec) |
| `ConnectedXYGlyph` | For line-like glyphs with connected points | Inherits x, y |
| `RadialGlyph` | Adds radius property | radius (as DistanceSpec), radius_dimension |
| `LineGlyph` | Mixes in line visual properties | All LineProps properties |
| `FillGlyph` | Mixes in fill visual properties | All FillProps properties |
| `HatchGlyph` | Mixes in hatch pattern properties | All HatchProps properties |
| `TextGlyph` | Mixes in text visual properties | All TextProps properties |
| `Marker` | For point markers | x, y, size, angle + Line + Fill + Hatch |
| `LRTBGlyph` | For axis-aligned rectangles | left, right, top, bottom, border_radius |

**Sources:** [src/bokeh/models/glyphs.py:1-220](), [src/bokeh/models/glyph.py]()

---

## Glyph Method Decorators

The `@glyph_method` and `@marker_method` decorators transform simple method signatures into full glyph renderer creation logic.

### Decorator Flow

```mermaid
graph TB
    UserCall["User calls p.circle(...)"]
    Decorator["@glyph_method decorator<br/>intercepts call"]
    
    ProcessArgs["Process kwargs<br/>Separate data vs properties"]
    CreateSource["Create/update<br/>ColumnDataSource"]
    CreateGlyph["Instantiate glyph model<br/>e.g., Circle(**props)"]
    CreateRenderer["Create GlyphRenderer<br/>wrapping glyph + source"]
    AddToPlot["Add renderer to plot<br/>if plot is available"]
    ReturnRenderer["Return GlyphRenderer"]
    
    UserCall --> Decorator
    Decorator --> ProcessArgs
    ProcessArgs --> CreateSource
    ProcessArgs --> CreateGlyph
    CreateGlyph --> CreateRenderer
    CreateSource --> CreateRenderer
    CreateRenderer --> AddToPlot
    AddToPlot --> ReturnRenderer
```

### @glyph_method Decorator

The `@glyph_method(glyph_class)` decorator is used for most glyph methods:

```python
@glyph_method(glyphs.Circle)
def circle(self, **kwargs: Any) -> GlyphRenderer:
    pass
```

**Responsibilities:**
1. Extract data columns from kwargs
2. Create or update a `ColumnDataSource` with the data
3. Instantiate the glyph model (e.g., `glyphs.Circle`) with visual properties
4. Create a `GlyphRenderer` wrapping the glyph and data source
5. Set selection and nonselection glyphs if provided
6. Add the renderer to the parent plot
7. Return the `GlyphRenderer` instance

**Sources:** [src/bokeh/plotting/_decorators.py](), [src/bokeh/plotting/glyph_api.py:63-97]()

### @marker_method Decorator

The `@marker_method()` decorator is specialized for marker glyphs:

```python
@marker_method()
def asterisk(self, **kwargs: Any) -> GlyphRenderer:
    pass
```

**Differences from @glyph_method:**
- Automatically sets the `marker` property based on the method name
- All marker methods create `Scatter` glyph instances
- Method names correspond to marker type enums (e.g., `asterisk()` → `marker="asterisk"`)

**Marker Methods:** `asterisk()`, `circle_cross()`, `circle_dot()`, `circle_x()`, `circle_y()`, `cross()`, `dash()`, `diamond()`, `diamond_cross()`, `diamond_dot()`, `hex()`, `hex_dot()`, `inverted_triangle()`, `plus()`, `square()`, `square_cross()`, `square_dot()`, `square_pin()`, `square_x()`, `star()`, `star_dot()`, `triangle()`, `triangle_dot()`, `triangle_pin()`, `x()`, `y()`

**Sources:** [src/bokeh/plotting/_decorators.py](), [src/bokeh/plotting/glyph_api.py:98-267]()

---

## Common Usage Patterns

### Pattern 1: Basic Glyph with Scalar Properties

```python
from bokeh.plotting import figure

p = figure()
# All properties are scalars - same for all points
p.circle(x=[1, 2, 3], y=[4, 5, 6], size=10, color="red", alpha=0.5)
```

### Pattern 2: Field-Mapped Properties

```python
from bokeh.models import ColumnDataSource

source = ColumnDataSource(data={
    'x': [1, 2, 3],
    'y': [4, 5, 6],
    'sizes': [10, 20, 30],
    'colors': ['red', 'green', 'blue']
})

p.circle(x='x', y='y', size='sizes', color='colors', source=source)
```

### Pattern 3: Mixed Scalar and Field Properties

```python
# x, y from fields; size and color are scalars
p.circle(x='x_col', y='y_col', size=15, color='navy', source=source)
```

### Pattern 4: Multiple Glyphs on Same Plot

```python
p = figure()
# Layer multiple glyphs
p.circle(x=[1, 2, 3], y=[1, 2, 3], color="red", legend_label="Series 1")
p.line(x=[1, 2, 3], y=[2, 3, 4], color="blue", legend_label="Series 2")
p.triangle(x=[1, 2, 3], y=[3, 4, 5], color="green", legend_label="Series 3")
```

### Pattern 5: Customizing Visual Properties

```python
# Customize line and fill properties
p.rect(x=[1, 2, 3], y=[1, 2, 3], width=0.5, height=0.5,
       fill_color="lightblue", fill_alpha=0.7,
       line_color="navy", line_width=2, line_dash="dashed")
```

### Pattern 6: Using Property Defaults

When properties are not specified, they use default values from [tests/baselines/defaults.json5]():

```python
# Uses defaults: fill_color='gray', fill_alpha=1.0,
#                line_color='black', line_width=1, etc.
p.circle(x=[1, 2, 3], y=[4, 5, 6])
```

**Sources:** [src/bokeh/plotting/glyph_api.py:63-300](), [tests/baselines/defaults.json5:2-152]()

---

## Enumeration Values for Glyph Properties

Several glyph properties accept enumerated values defined in [src/bokeh/core/enums.py]():

### Direction (for Arc, Wedge, AnnularWedge)
- `"clock"`: Clockwise direction
- `"anticlock"`: Anticlockwise direction (default)

**Definition:** [src/bokeh/core/enums.py:358-359]()

### StepMode (for Step, HAreaStep, VAreaStep)
- `"after"`: Step after each point
- `"before"`: Step before each point (default)
- `"center"`: Step centered on each point

**Definition:** [src/bokeh/core/enums.py:196-197]()

### HexTileOrientation
- `"pointytop"`: Hexagons with point at top (default)
- `"flattop"`: Hexagons with flat side at top

**Definition:** [src/bokeh/core/enums.py:82-83]()

### RadiusDimension (for Circle)
- `"x"`: Measure radius in x dimension
- `"y"`: Measure radius in y dimension
- `"max"`: Use maximum of x and y dimensions
- `"min"`: Use minimum of x and y dimensions

**Definition:** [src/bokeh/core/enums.py:158]()

### ImageOrigin
- `"bottom_left"`: Origin at bottom-left corner
- `"top_left"`: Origin at top-left corner
- `"bottom_right"`: Origin at bottom-right corner
- `"top_right"`: Origin at top-right corner

**Definition:** [src/bokeh/core/enums.py:88-89]()

**Sources:** [src/bokeh/core/enums.py:1-600](), [src/bokeh/models/glyphs.py:40-75]()

---

# Page: Embedding and Output

# Embedding and Output

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/bokeh/source/_images/examples/server/app/population.png](docs/bokeh/source/_images/examples/server/app/population.png)
- [docs/bokeh/source/_images/examples/server/app/population@2x.png](docs/bokeh/source/_images/examples/server/app/population@2x.png)
- [docs/bokeh/source/_templates/sections/footer.html](docs/bokeh/source/_templates/sections/footer.html)
- [docs/bokeh/source/docs/dev_guide/bokehjs.rst](docs/bokeh/source/docs/dev_guide/bokehjs.rst)
- [docs/bokeh/source/docs/dev_guide/documentation.rst](docs/bokeh/source/docs/dev_guide/documentation.rst)
- [docs/bokeh/source/docs/dev_guide/python.rst](docs/bokeh/source/docs/dev_guide/python.rst)
- [docs/bokeh/source/docs/dev_guide/setup.rst](docs/bokeh/source/docs/dev_guide/setup.rst)
- [docs/bokeh/source/docs/dev_guide/testing.rst](docs/bokeh/source/docs/dev_guide/testing.rst)
- [docs/bokeh/source/docs/dev_guide/writing_tests.rst](docs/bokeh/source/docs/dev_guide/writing_tests.rst)
- [docs/bokeh/source/docs/first_steps/first_steps_7.rst](docs/bokeh/source/docs/first_steps/first_steps_7.rst)
- [docs/bokeh/source/docs/gallery.json](docs/bokeh/source/docs/gallery.json)
- [docs/bokeh/source/docs/gallery.rst](docs/bokeh/source/docs/gallery.rst)
- [docs/bokeh/source/docs/user_guide/advanced/compat.rst](docs/bokeh/source/docs/user_guide/advanced/compat.rst)
- [docs/bokeh/source/docs/user_guide/output/export.rst](docs/bokeh/source/docs/user_guide/output/export.rst)
- [docs/bokeh/source/docs/user_guide/output/jupyter.rst](docs/bokeh/source/docs/user_guide/output/jupyter.rst)
- [examples/output/jupyter/ipywidgets/README.md](examples/output/jupyter/ipywidgets/README.md)
- [examples/plotting/customjs_expr.py](examples/plotting/customjs_expr.py)
- [examples/plotting/filtering.py](examples/plotting/filtering.py)
- [examples/server/app/README.md](examples/server/app/README.md)
- [src/bokeh/document/__init__.py](src/bokeh/document/__init__.py)
- [src/bokeh/plotting/__init__.py](src/bokeh/plotting/__init__.py)
- [src/bokeh/sampledata/__init__.py](src/bokeh/sampledata/__init__.py)
- [src/bokeh/server/views/app_index.html](src/bokeh/server/views/app_index.html)
- [tests/codebase/test_code_quality.py](tests/codebase/test_code_quality.py)
- [tests/codebase/test_no_request_host.py](tests/codebase/test_no_request_host.py)
- [tests/unit/bokeh/core/test_templates.py](tests/unit/bokeh/core/test_templates.py)

</details>



## Purpose and Scope

This document describes Bokeh's output and embedding system, which provides multiple methods for displaying and exporting visualizations. The system supports HTML file generation, Jupyter notebook integration, and image export, allowing Bokeh visualizations to be used in various contexts from standalone web pages to scientific publications.

The embedding and output system handles:
- Standalone HTML file generation with configurable resource loading
- Jupyter notebook and JupyterLab integration
- PNG and SVG image export via headless browsers
- Multiple embedding scenarios for web applications

For detailed information about HTML template rendering and the Jinja2 template system, see [HTML Generation and Templates](#3.5.1). For information about resource loading strategies, see [Resource Management](#3.5.2). For information about the model serialization process, see [Model and Property System](#3.1) and [Document System](#3.2).

## Output Methods Overview

Bokeh provides three primary output methods for displaying and exporting visualizations:

### Output Methods Architecture

```mermaid
graph TB
    subgraph "User Code"
        CREATE["Create Plot/Widgets"]
        DOC["Document (implicit)"]
    end
    
    subgraph "Output API (bokeh.io)"
        OUTPUT_FILE["output_file()"]
        OUTPUT_NOTEBOOK["output_notebook()"]
        SHOW["show()"]
        SAVE["save()"]
        EXPORT_PNG["export_png()"]
        EXPORT_SVG["export_svg()"]
    end
    
    subgraph "HTML Generation (bokeh.embed)"
        FILE_HTML["file_html()"]
        JSON_ITEM["json_item()"]
        AUTOLOAD_NB["autoload_nb_js.js.jinja"]
    end
    
    subgraph "Resource System (bokeh.resources)"
        RESOURCES["Resources"]
        INLINE_MODE["inline"]
        CDN_MODE["cdn"]
        SERVER_MODE["server"]
        ABSOLUTE_MODE["absolute"]
        RELATIVE_MODE["relative"]
    end
    
    subgraph "Output Targets"
        HTML_FILE["Standalone HTML File"]
        JUPYTER["Jupyter Notebook Cell"]
        PNG_FILE["PNG Image File"]
        SVG_FILE["SVG Image File"]
    end
    
    subgraph "Export System"
        SELENIUM["Selenium WebDriver"]
        GECKODRIVER["geckodriver (Firefox)"]
        CHROMEDRIVER["chromedriver (Chrome)"]
        HEADLESS["Headless Browser Render"]
    end
    
    CREATE --> DOC
    DOC --> OUTPUT_FILE
    DOC --> OUTPUT_NOTEBOOK
    DOC --> SHOW
    DOC --> SAVE
    DOC --> EXPORT_PNG
    
    OUTPUT_FILE --> FILE_HTML
    OUTPUT_NOTEBOOK --> AUTOLOAD_NB
    SHOW --> FILE_HTML
    SAVE --> FILE_HTML
    
    FILE_HTML --> RESOURCES
    RESOURCES --> INLINE_MODE
    RESOURCES --> CDN_MODE
    RESOURCES --> SERVER_MODE
    RESOURCES --> ABSOLUTE_MODE
    RESOURCES --> RELATIVE_MODE
    
    FILE_HTML --> HTML_FILE
    AUTOLOAD_NB --> JUPYTER
    
    EXPORT_PNG --> SELENIUM
    EXPORT_SVG --> SELENIUM
    SELENIUM --> GECKODRIVER
    SELENIUM --> CHROMEDRIVER
    GECKODRIVER --> HEADLESS
    CHROMEDRIVER --> HEADLESS
    HEADLESS --> PNG_FILE
    HEADLESS --> SVG_FILE
```

**Sources:** [docs/bokeh/source/docs/first_steps/first_steps_7.rst:1-113](), [docs/bokeh/source/docs/user_guide/output/jupyter.rst:1-417](), [docs/bokeh/source/docs/user_guide/output/export.rst:1-150]()

## Core Output API Functions

The `bokeh.io` module provides the main user-facing API for output control. These functions determine where and how Bokeh visualizations are displayed.

### Output Configuration Functions

| Function | Purpose | Usage Context |
|----------|---------|---------------|
| `output_file()` | Configure HTML file output | Set filename and title for HTML generation |
| `output_notebook()` | Configure Jupyter notebook output | Enable inline display in notebook cells |
| `reset_output()` | Clear output configuration | Reset to default state |

### Display and Export Functions

| Function | Purpose | Output Format |
|----------|---------|---------------|
| `show()` | Display visualization | HTML file (opens browser) or notebook cell |
| `save()` | Save without displaying | HTML file (no browser) |
| `export_png()` | Export to PNG image | PNG file via headless browser |
| `export_svg()` | Export to SVG image | SVG file via headless browser |

### Basic Usage Pattern

```python
# HTML file output
from bokeh.plotting import figure, output_file, show

output_file("plot.html", title="My Plot")
p = figure()
p.circle([1, 2, 3], [4, 5, 6])
show(p)  # Generates plot.html and opens in browser
```

```python
# Jupyter notebook output
from bokeh.plotting import figure, output_notebook, show

output_notebook()
p = figure()
p.circle([1, 2, 3], [4, 5, 6])
show(p)  # Displays inline in notebook cell
```

```python
# PNG export
from bokeh.io import export_png
from bokeh.plotting import figure

p = figure()
p.circle([1, 2, 3], [4, 5, 6])
export_png(p, filename="plot.png")
```

**Sources:** [docs/bokeh/source/docs/first_steps/first_steps_7.rst:14-56](), [docs/bokeh/source/docs/first_steps/first_steps_7.rst:59-74](), [docs/bokeh/source/docs/first_steps/first_steps_7.rst:82-112]()

## HTML File Output

HTML file generation is the most common output method, producing standalone HTML files that can be viewed in any web browser.

### HTML Generation Components

The `file_html()` function in `bokeh.embed` is the core HTML generator. It coordinates model serialization, template rendering, and resource management to produce complete HTML documents.

```mermaid
graph TB
    subgraph "Input"
        MODEL["Model (Plot/Widget)"]
        RESOURCES["Resources Configuration"]
        TITLE["Title (optional)"]
        TEMPLATE["Template (optional)"]
    end
    
    subgraph "file_html() Processing"
        SERIALIZE["Model Serialization"]
        JSON_DOC["Document JSON"]
        RESOLVE["Resource URLs/Content"]
        LOAD_TMPL["Load Template"]
        RENDER["Render Template"]
    end
    
    subgraph "Output"
        HTML_STR["HTML String"]
        DOCTYPE["<!DOCTYPE html>"]
        HEAD["<head> with resources"]
        BODY["<body> with plot div"]
        SCRIPT_JSON["<script> with model JSON"]
        SCRIPT_INIT["<script> to initialize"]
    end
    
    MODEL --> SERIALIZE
    SERIALIZE --> JSON_DOC
    RESOURCES --> RESOLVE
    JSON_DOC --> RENDER
    RESOLVE --> RENDER
    TITLE --> RENDER
    TEMPLATE --> LOAD_TMPL
    LOAD_TMPL --> RENDER
    
    RENDER --> HTML_STR
    HTML_STR --> DOCTYPE
    HTML_STR --> HEAD
    HTML_STR --> BODY
    HTML_STR --> SCRIPT_JSON
    HTML_STR --> SCRIPT_INIT
```

### Output Functions Workflow

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Config as "output_file()"
    participant Show as "show()"
    participant Save as "save()"
    participant FileHTML as "file_html()"
    participant File as "HTML File"
    participant Browser as "Web Browser"
    
    User->>Config: output_file('plot.html')
    Note over Config: Store filename/title
    
    User->>Show: show(plot)
    Show->>FileHTML: Generate HTML
    FileHTML-->>Show: HTML string
    Show->>File: Write to disk
    Show->>Browser: Open file
    
    alt save() instead
        User->>Save: save(plot)
        Save->>FileHTML: Generate HTML
        FileHTML-->>Save: HTML string
        Save->>File: Write to disk
        Note over Save: No browser open
    end
```

**Sources:** [tests/unit/bokeh/core/test_templates.py:26-28](), [tests/unit/bokeh/core/test_templates.py:59-63](), [docs/bokeh/source/docs/first_steps/first_steps_7.rst:14-46]()

### Resource Loading Modes

The `Resources` class determines how BokehJS and CSS files are included in the HTML output. Five modes are available:

| Mode | JavaScript/CSS Location | Use Case |
|------|------------------------|----------|
| `inline` | Embedded in HTML | Self-contained files, no external dependencies |
| `cdn` | CDN URLs with SRI hashes | Production web apps, browser caching |
| `server` | Bokeh server static paths | Development with running server |
| `absolute` | Absolute file system paths | Custom deployments |
| `relative` | Relative file system paths | Static file hosting |

The `BOKEH_RESOURCES` environment variable can be set to control the default resource mode during development. For detailed information about resource management, see [Resource Management](#3.5.2).

**Sources:** [tests/unit/bokeh/core/test_templates.py:86-88](), [docs/bokeh/source/docs/dev_guide/setup.rst:272-408]()

## Jupyter Notebook Integration

Bokeh integrates with Jupyter notebooks to display visualizations inline within notebook cells. This integration supports both classic Jupyter notebooks and JupyterLab.

### Notebook Output Architecture

```mermaid
graph TB
    subgraph "Python Kernel"
        USER["User Code"]
        OUTPUT_NB["output_notebook()"]
        SHOW_NB["show(plot)"]
        FILE_HTML["file_html()"]
        AUTOLOAD_NB["autoload_nb_js.js.jinja"]
    end
    
    subgraph "Jupyter Frontend"
        CELL_OUTPUT["Notebook Cell Output"]
        BOKEHJS_LOAD["BokehJS Loading Logic"]
        BOKEHJS_LIB["BokehJS Library"]
        RENDER["Plot Rendering"]
    end
    
    subgraph "JupyterLab Extension"
        JUPYTER_BOKEH["jupyter_bokeh"]
        WIDGET_MGR["Widget Manager"]
        IPYWIDGETS["ipywidgets Integration"]
    end
    
    USER --> OUTPUT_NB
    OUTPUT_NB --> SHOW_NB
    SHOW_NB --> FILE_HTML
    FILE_HTML --> AUTOLOAD_NB
    AUTOLOAD_NB --> CELL_OUTPUT
    
    CELL_OUTPUT --> BOKEHJS_LOAD
    BOKEHJS_LOAD --> BOKEHJS_LIB
    BOKEHJS_LIB --> RENDER
    
    JUPYTER_BOKEH --> WIDGET_MGR
    WIDGET_MGR --> IPYWIDGETS
    IPYWIDGETS --> BOKEHJS_LIB
```

### Classic Jupyter Notebooks

For classic Jupyter notebooks, calling `output_notebook()` configures Bokeh to generate inline output. The `show()` function then displays plots directly in the cell output area.

```python
from bokeh.plotting import figure, output_notebook, show

output_notebook()  # Configure notebook output
p = figure()
p.circle([1, 2, 3], [4, 5, 6])
show(p)  # Displays in cell output
```

The `autoload_nb_js.js.jinja` template generates JavaScript that:
- Checks if BokehJS is already loaded
- Loads BokehJS if necessary
- Handles script execution order
- Manages multiple plot insertions in a single cell

**Sources:** [docs/bokeh/source/docs/user_guide/output/jupyter.rst:8-48](), [tests/unit/bokeh/core/test_templates.py:67-79]()

### JupyterLab Integration

JupyterLab requires the `jupyter_bokeh` extension for full Bokeh support. This extension provides proper widget rendering and server application embedding.

Installation:
```bash
# With conda
conda install jupyter_bokeh

# With pip
pip install jupyter_bokeh
```

The extension integrates with JupyterLab's widget system, enabling:
- Inline plot display
- Bokeh server applications in notebooks
- IPyWidgets interoperability

**Sources:** [docs/bokeh/source/docs/user_guide/output/jupyter.rst:50-99]()

### Notebook Handles and Push Updates

Classic Jupyter notebooks support interactive updates via notebook handles. Passing `notebook_handle=True` to `show()` returns a handle that can be used with `push_notebook()` to update the plot without re-rendering.

```python
from bokeh.io import push_notebook, show, output_notebook
from bokeh.plotting import figure

output_notebook()
p = figure()
r = p.circle([1, 2, 3], [4, 5, 6])
handle = show(p, notebook_handle=True)

# Later, update the plot
r.glyph.size = 20
push_notebook(handle=handle)  # Updates existing plot
```

This feature is not yet available in JupyterLab.

**Sources:** [docs/bokeh/source/docs/user_guide/output/jupyter.rst:246-301]()

### JupyterHub Configuration

For JupyterHub deployments, additional configuration is required to enable Bokeh server applications. The `JUPYTER_BOKEH_EXTERNAL_URL` environment variable can be set to automatically configure the connection URL.

**Sources:** [docs/bokeh/source/docs/user_guide/output/jupyter.rst:112-214]()

## Image Export

Bokeh supports exporting visualizations to PNG and SVG image formats using Selenium to drive a headless web browser. This enables publication-quality output for scientific papers, presentations, and reports.

### Export System Architecture

```mermaid
graph TB
    subgraph "Python Application"
        PLOT["Plot/Widget"]
        EXPORT_PNG["export_png()"]
        EXPORT_SVG["export_svg()"]
    end
    
    subgraph "Export Processing"
        FILE_HTML_GEN["file_html() Generation"]
        TEMP_HTML["Temporary HTML File"]
        SELENIUM_DRIVER["Selenium WebDriver"]
    end
    
    subgraph "Web Drivers"
        GECKODRIVER["geckodriver<br/>(Firefox)"]
        CHROMEDRIVER["chromedriver<br/>(Chrome/Chromium)"]
    end
    
    subgraph "Headless Browser"
        BROWSER["Headless Browser Instance"]
        HTML_LOAD["Load HTML"]
        BOKEHJS_EXEC["Execute BokehJS"]
        CANVAS_RENDER["Canvas Rendering"]
        CAPTURE["Capture Screenshot"]
    end
    
    subgraph "Output"
        PNG_FILE["PNG File"]
        SVG_FILE["SVG File"]
    end
    
    PLOT --> EXPORT_PNG
    PLOT --> EXPORT_SVG
    
    EXPORT_PNG --> FILE_HTML_GEN
    EXPORT_SVG --> FILE_HTML_GEN
    FILE_HTML_GEN --> TEMP_HTML
    
    TEMP_HTML --> SELENIUM_DRIVER
    SELENIUM_DRIVER --> GECKODRIVER
    SELENIUM_DRIVER --> CHROMEDRIVER
    
    GECKODRIVER --> BROWSER
    CHROMEDRIVER --> BROWSER
    
    BROWSER --> HTML_LOAD
    HTML_LOAD --> BOKEHJS_EXEC
    BOKEHJS_EXEC --> CANVAS_RENDER
    CANVAS_RENDER --> CAPTURE
    
    CAPTURE --> PNG_FILE
    CAPTURE --> SVG_FILE
```

### Dependencies

Image export requires additional dependencies beyond the base Bokeh installation:

| Dependency | Purpose | Installation |
|------------|---------|--------------|
| Selenium | Browser automation | `pip install selenium` or `conda install selenium` |
| geckodriver | Firefox driver | `conda install geckodriver -c conda-forge` |
| Firefox | Browser for geckodriver | System installation or `conda install firefox` |
| ChromeDriver | Chrome/Chromium driver | System installation or package manager |
| Chrome/Chromium | Browser for ChromeDriver | System installation |

The recommended installation method uses conda to install Selenium with geckodriver and Firefox:

```bash
conda install selenium geckodriver firefox -c conda-forge
```

**Sources:** [docs/bokeh/source/docs/user_guide/output/export.rst:6-106](), [docs/bokeh/source/docs/first_steps/first_steps_7.rst:82-102]()

### Export Functions

The `bokeh.io` module provides two export functions:

```python
from bokeh.io import export_png, export_svg
from bokeh.plotting import figure

p = figure()
p.circle([1, 2, 3], [4, 5, 6])

# Export to PNG
export_png(p, filename="plot.png")

# Export to SVG
export_svg(p, filename="plot.svg")
```

Optional parameters include:
- `filename` - Output file path
- `height` - Image height in pixels
- `width` - Image width in pixels
- `webdriver` - Specific WebDriver instance to use

**Sources:** [docs/bokeh/source/docs/first_steps/first_steps_7.rst:104-112](), [docs/bokeh/source/docs/user_guide/output/export.rst:108-150]()

### Export Process

The export process follows these steps:

1. Generate complete HTML with inline resources (using `file_html()`)
2. Write HTML to a temporary file
3. Launch headless browser with Selenium WebDriver
4. Navigate browser to the temporary HTML file
5. Wait for BokehJS to render the plot
6. Capture screenshot or SVG from the canvas
7. Save to the specified output file
8. Clean up temporary files and close browser

The headless browser approach ensures that the exported image matches exactly what would be displayed in a regular browser, including fonts, layout, and rendering details.

**Sources:** [docs/bokeh/source/docs/user_guide/output/export.rst:1-150]()

## Embedding Scenarios

Beyond standalone HTML files and notebooks, Bokeh supports various embedding scenarios for web applications and content management systems.

### Embedding Methods

| Method | Function | Use Case |
|--------|----------|----------|
| Components | `components()` | Embed in existing HTML pages (separate script and div) |
| JSON Item | `json_item()` | Embed via JavaScript API |
| Autoload Static | `autoload_static()` | Lazy-load plots with JavaScript |
| Server Document | `server_document()` | Embed Bokeh server applications |

### Components Embedding

The `components()` function returns a script and div separately, allowing integration into existing HTML documents:

```python
from bokeh.embed import components
from bokeh.plotting import figure

p = figure()
p.circle([1, 2, 3], [4, 5, 6])

script, div = components(p)
# Insert script in <head> and div in <body> of your HTML
```

This is useful for content management systems, web frameworks (Django, Flask), and static site generators.

### JSON Item Embedding

The `json_item()` function serializes a plot to JSON, enabling JavaScript-driven embedding:

```python
from bokeh.embed import json_item
from bokeh.plotting import figure
import json

p = figure()
p.circle([1, 2, 3], [4, 5, 6])

item = json_item(p, target="myplot")
json_str = json.dumps(item)
# Pass json_str to JavaScript: Bokeh.embed.embed_item(item)
```

This approach is useful for single-page applications and JavaScript frameworks (React, Vue, Angular).

### Server Application Embedding

The `server_document()` function embeds Bokeh server applications, maintaining the WebSocket connection for bidirectional communication:

```python
from bokeh.embed import server_document

script = server_document("http://localhost:5006/myapp")
# Include script in HTML page
```

This enables Python callbacks and server-side data updates in embedded applications.

**Sources:** [docs/bokeh/source/docs/user_guide/output/jupyter.rst:101-111](), [docs/bokeh/source/docs/user_guide/advanced/compat.rst:1-101]()

## Testing and Validation

The template system includes several specialized tests to ensure correct HTML generation across all resource modes and use cases.

### Template Integrity Testing

A SHA256 hash check ensures the `autoload_nb_js.js.jinja` template is not modified without proper testing. This is critical because notebook integration involves complex script loading scenarios.

```mermaid
graph LR
    TEMPLATE["autoload_nb_js.js.jinja"]
    READ["Read Template File"]
    NORMALIZE["Normalize Line Endings<br/>CRLF/CR to LF"]
    HASH["Compute SHA256"]
    COMPARE["Compare to Pinned Hash"]
    
    TEMPLATE --> READ
    READ --> NORMALIZE
    NORMALIZE --> HASH
    HASH --> COMPARE
    
    COMPARE -->|Match| PASS["Test Passes"]
    COMPARE -->|Mismatch| FAIL["Test Fails with Message"]
    
    FAIL --> MESSAGE["Reminder: Test notebook<br/>plot insertion if changed"]
```

The pinned hash value: `9bcfc2a1515403eb002238ba6c83c5d3ef5eb7f0d27154bc77f8514ccc39ee9b`

**Sources:** [tests/unit/bokeh/core/test_templates.py:54-79]()

### HTML Structure Validation

Multiple tests validate the generated HTML structure:

1. **No leading whitespace** - The HTML should start immediately with `<!DOCTYPE>` without any leading whitespace that could cause parsing issues or unexpected rendering behavior.

2. **Script tag separation** - Script tags should not both open and close on the same line after another script closes. This prevents potential parsing issues where `</script><script>` on a single line could be misinterpreted.

3. **Multi-mode consistency** - HTML generation is tested across all resource modes (inline, cdn, server, absolute, relative) to ensure consistent structure regardless of how resources are loaded.

**Sources:** [tests/unit/bokeh/core/test_templates.py:81-95]()

### Test Helper Functions

The test suite includes helper functions for HTML validation:

```mermaid
graph TB
    GET_HTML["get_html_lines(mode)"]
    FIGURE["Create figure()"]
    SCATTER["Add scatter glyph"]
    FILE_HTML["file_html(plot, resources)"]
    SPLIT["Split into lines"]
    RETURN["Return list[str]"]
    
    GET_HTML --> FIGURE
    FIGURE --> SCATTER
    SCATTER --> FILE_HTML
    FILE_HTML --> SPLIT
    SPLIT --> RETURN
    
    NORMALIZE["_crlf_cr_2_lf_bin(s)"]
    REGEX["re.sub() line endings"]
    BINARY["Return normalized binary"]
    
    NORMALIZE --> REGEX
    REGEX --> BINARY
    
    COMPUTE["compute_sha256(data)"]
    HASH_OBJ["hashlib.sha256()"]
    UPDATE["update(data)"]
    DIGEST["hexdigest()"]
    
    COMPUTE --> HASH_OBJ
    HASH_OBJ --> UPDATE
    UPDATE --> DIGEST
```

**Sources:** [tests/unit/bokeh/core/test_templates.py:47-63]()

## Integration with Document System

The HTML generation system integrates closely with the Document system (see [Document System](#3.2)) to ensure all models are properly serialized and included in the output.

Key integration points:
- Document provides the model graph for serialization
- DocumentModelManager tracks all model references
- Model IDs are used to establish references in JSON
- Document callbacks are not included in static HTML output
- Model validation occurs before serialization

The generated HTML is a snapshot of the document state at the time of serialization. Unlike server-connected documents, standalone HTML files do not maintain a connection to Python and cannot respond to server-side events or data updates.

For server-connected documents, the `server_document()` and related functions generate HTML that establishes a WebSocket connection to the Bokeh server, enabling bi-directional communication and Python callbacks.

**Sources:** [tests/unit/bokeh/core/test_templates.py:60-62]()

---

# Page: HTML Generation and Templates

# HTML Generation and Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/unit/bokeh/core/test_templates.py](tests/unit/bokeh/core/test_templates.py)

</details>



## Purpose and Scope

This document details the Jinja2-based template system that generates HTML output for Bokeh visualizations. It covers the core `file_html` function, the template files in `bokeh/core/_templates/`, and how templates coordinate with the Resources system to embed BokehJS code and plot data into various output formats.

For information about how Resources controls BokehJS loading modes (inline, CDN, server, absolute), see [Resource Management](#3.5.2). For the broader output API (output_file, output_notebook, show, save), see [Embedding and Output](#3.5).

---

## Template System Architecture

Bokeh uses Jinja2 templates located in `bokeh/core/_templates/` to generate HTML documents and JavaScript fragments. The template system supports multiple output targets:

- **Standalone HTML files** - Complete HTML documents with embedded visualizations
- **Plot divs** - HTML fragments containing only the plot container
- **Autoload scripts** - JavaScript that loads plots dynamically
- **Notebook integration** - Scripts for embedding in Jupyter environments

```mermaid
graph TB
    subgraph "Template Files"
        file_html_tpl["file.html<br/>(Complete page)"]
        plot_div_tpl["plot_div.html<br/>(Container only)"]
        doc_js_tpl["doc_js.js.jinja<br/>(Document serialization)"]
        autoload_js_tpl["autoload_js.js.jinja<br/>(Lazy loading)"]
        autoload_nb_tpl["autoload_nb_js.js.jinja<br/>(Notebook integration)"]
        js_resources_tpl["js_resources.html<br/>(Script tags)"]
        css_resources_tpl["css_resources.html<br/>(Style tags)"]
    end
    
    subgraph "Template Orchestration"
        templates_module["bokeh.core.templates"]
        env["Jinja2 Environment"]
        get_template["get_template()"]
    end
    
    subgraph "Usage Points"
        file_html_func["file_html()"]
        components_func["components()"]
        autoload_static["autoload_static()"]
        notebook_div["notebook_div()"]
    end
    
    templates_module --> env
    env --> get_template
    get_template --> file_html_tpl
    get_template --> plot_div_tpl
    get_template --> doc_js_tpl
    get_template --> autoload_js_tpl
    get_template --> autoload_nb_tpl
    get_template --> js_resources_tpl
    get_template --> css_resources_tpl
    
    file_html_func --> file_html_tpl
    components_func --> plot_div_tpl
    autoload_static --> autoload_js_tpl
    notebook_div --> autoload_nb_tpl
    
    file_html_tpl --> plot_div_tpl
    file_html_tpl --> js_resources_tpl
    file_html_tpl --> css_resources_tpl
    file_html_tpl --> doc_js_tpl
```

**Sources:** [bokeh/core/templates.py](), [bokeh/core/_templates/]()

---

## The `file_html` Function

The `file_html` function in `bokeh/embed.py` is the central orchestrator for HTML generation. It coordinates template rendering, resource management, and document serialization.

```mermaid
graph LR
    subgraph "Input"
        models["Plot/Layout models"]
        resources["Resources object"]
        title["Title string"]
        template["Template string/file"]
    end
    
    subgraph "file_html Processing"
        validate["Validate models"]
        serialize["Serialize document<br/>to JSON"]
        render_resources["Render js_resources.html<br/>css_resources.html"]
        render_doc["Render doc_js.js.jinja"]
        render_main["Render file.html or<br/>custom template"]
    end
    
    subgraph "Output"
        html_doc["Complete HTML string"]
    end
    
    models --> file_html
    resources --> file_html
    title --> file_html
    template --> file_html
    
    file_html --> validate
    validate --> serialize
    serialize --> render_resources
    render_resources --> render_doc
    render_doc --> render_main
    render_main --> html_doc
```

The function signature and key behavior:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `models` | Model or Sequence[Model] | Plot(s) or layout(s) to embed |
| `resources` | Resources | Controls BokehJS loading mode |
| `title` | str | HTML document title |
| `template` | str or Template | Custom template (optional) |
| `template_variables` | dict | Additional variables for template |

**Sources:** [bokeh/embed.py](), [tests/unit/bokeh/core/test_templates.py:59-63]()

---

## Key Template Files

### file.html

The main template for complete HTML documents. It includes DOCTYPE, HTML structure, head section with resources, and body with plot container.

**Template composition:**
- Includes `js_resources.html` in `<head>`
- Includes `css_resources.html` in `<head>`
- Includes `plot_div.html` in `<body>`
- Includes `doc_js.js.jinja` as inline script

**Variables received:**
- `title` - Document title
- `bokeh_js` - Rendered JavaScript resources
- `bokeh_css` - Rendered CSS resources
- `plot_div` - Rendered plot container
- `docs_json` - Serialized document JSON
- `base` - Base URL for relative resources

### plot_div.html

Generates the HTML container element for a plot. Creates a `<div>` with appropriate Bokeh-specific classes and data attributes.

**Output structure:**
```html
<div class="bk-root" id="<plot-id>"></div>
```

### doc_js.js.jinja

Generates JavaScript that deserializes the document JSON and renders the visualization into the DOM.

**Key responsibilities:**
1. Parse document JSON
2. Call `Bokeh.embed.embed_item(docs_json, render_item)`
3. Handle rendering into specific container IDs

### autoload_js.js.jinja

Creates a JavaScript snippet for lazy-loading plots from external URLs. Used by `autoload_static()` and `autoload_server()` functions.

**Mechanism:**
- Dynamically creates script tags for BokehJS resources
- Fetches plot JSON from specified URL
- Embeds plot once resources are loaded

### autoload_nb_js.js.jinja

**Critical template for Jupyter notebook integration.** This template has special integrity protection due to its importance for notebook functionality.

```mermaid
graph TB
    subgraph "Notebook Integration Flow"
        output_notebook["output_notebook()"]
        notebook_div["notebook_div()"]
        render_tpl["Render autoload_nb_js.js.jinja"]
        display["IPython.display.HTML()"]
    end
    
    subgraph "Template Output"
        check_bokeh["Check if Bokeh.embed exists"]
        load_resources["Load BokehJS if needed"]
        render_plot["Render plot into cell"]
        element_id["Generate unique element ID"]
    end
    
    output_notebook --> notebook_div
    notebook_div --> render_tpl
    render_tpl --> check_bokeh
    check_bokeh --> load_resources
    load_resources --> render_plot
    render_plot --> display
    
    element_id --> render_plot
```

**Special considerations:**
- Must handle multiple plots in same notebook
- Must detect if BokehJS already loaded
- Must work with notebook_load.html resource loading
- Cannot use `document.write()` (breaks in notebooks)

**Sources:** [bokeh/core/_templates/autoload_nb_js.js.jinja](), [tests/unit/bokeh/core/test_templates.py:67-79]()

### js_resources.html and css_resources.html

These templates generate `<script>` and `<link>` tags for BokehJS resources based on the ResourcesMode.

**js_resources.html behavior by mode:**

| Mode | Output |
|------|--------|
| `inline` | `<script>` tags with full BokehJS code inline |
| `cdn` | `<script src="https://cdn.bokeh.org/...">` tags |
| `server` | `<script src="/static/js/bokeh.js">` tags |
| `absolute` | `<script src="file:///path/to/bokeh.js">` tags |
| `relative` | `<script src="../bokeh.js">` tags |

**css_resources.html** follows similar pattern for CSS files.

**Sources:** [bokeh/core/_templates/js_resources.html](), [bokeh/core/_templates/css_resources.html]()

---

## Template Rendering Process

```mermaid
graph TD
    subgraph "Python API Call"
        show_call["show(plot)"]
        save_call["save(plot, 'file.html')"]
        file_html_call["file_html(plot, resources)"]
    end
    
    subgraph "Document Preparation"
        get_doc["Get or create Document"]
        add_models["Add models to document"]
        serialize_doc["Serialize to JSON<br/>(util/serialization.py)"]
    end
    
    subgraph "Resource Processing"
        res_obj["Resources object"]
        determine_mode["Determine ResourcesMode"]
        get_urls["Get JS/CSS URLs or content"]
    end
    
    subgraph "Template Rendering"
        load_tpl["Load Jinja2 template"]
        render_resources["Render js_resources.html<br/>css_resources.html"]
        render_plot_div["Render plot_div.html"]
        render_doc_js["Render doc_js.js.jinja"]
        render_file["Render file.html"]
    end
    
    subgraph "Output"
        html_string["HTML string"]
        write_file["Write to file"]
        open_browser["Open in browser"]
    end
    
    show_call --> file_html_call
    save_call --> file_html_call
    
    file_html_call --> get_doc
    get_doc --> add_models
    add_models --> serialize_doc
    
    file_html_call --> res_obj
    res_obj --> determine_mode
    determine_mode --> get_urls
    
    serialize_doc --> load_tpl
    get_urls --> render_resources
    render_resources --> render_plot_div
    serialize_doc --> render_doc_js
    
    render_resources --> render_file
    render_plot_div --> render_file
    render_doc_js --> render_file
    
    render_file --> html_string
    html_string --> write_file
    html_string --> open_browser
```

**Template variable flow:**

1. **Document serialization** - `util/serialization.py` converts Python models to JSON
2. **Resource rendering** - `Resources.render()` generates script/link tags
3. **Plot div generation** - Creates container with unique IDs
4. **Document JavaScript** - Embeds JSON and rendering code
5. **Final composition** - Assembles all parts into complete HTML

**Sources:** [bokeh/embed.py](), [bokeh/util/serialization.py](), [bokeh/resources.py]()

---

## Template Data Context

Each template receives specific context variables during rendering:

### file.html Context

```
{
    "title": str,
    "bokeh_js": str,        # Rendered js_resources.html
    "bokeh_css": str,       # Rendered css_resources.html
    "plot_div": str,        # Rendered plot_div.html
    "docs_json": str,       # JSON.stringify(docs)
    "render_items": list,   # Plot render specifications
    "base": str,            # Base URL for relative paths
}
```

### autoload_nb_js.js.jinja Context

```
{
    "docs_json": str,       # Serialized document
    "render_items": list,   # What to render where
    "element_id": str,      # Target DOM element
}
```

### js_resources.html Context

```
{
    "js_raw": list,         # Inline JavaScript content (inline mode)
    "js_files": list,       # JavaScript URLs (CDN/server/absolute modes)
}
```

**Sources:** [bokeh/core/templates.py](), [bokeh/embed.py]()

---

## Notebook Integration and Template Integrity

The `autoload_nb_js.js.jinja` template requires special protection because changes can break Jupyter notebook integration. The test suite includes SHA256 hash verification:

```mermaid
graph LR
    subgraph "Template Change Detection"
        template_file["autoload_nb_js.js.jinja"]
        compute_hash["Compute SHA256 hash"]
        pinned_hash["Pinned hash in test"]
        compare["Compare hashes"]
    end
    
    subgraph "Test Outcome"
        match["Hashes match<br/>✓ Test passes"]
        mismatch["Hashes differ<br/>✗ Test fails with warning"]
    end
    
    template_file --> compute_hash
    compute_hash --> compare
    pinned_hash --> compare
    
    compare --> match
    compare --> mismatch
```

**Protection mechanism:**

[tests/unit/bokeh/core/test_templates.py:65-79]() defines:
- `pinned_template_sha256` - Expected hash of template
- `test_autoload_template_has_changed()` - Verification test

**Purpose of protection:**
1. Prevents accidental breaking changes to notebook integration
2. Forces developer awareness when modifying this template
3. Ensures proper testing before template updates
4. Documents that this template is critical infrastructure

**When hash mismatch occurs:**
1. Verify notebook integration still works
2. Test in multiple Jupyter environments (classic, JupyterLab)
3. Update pinned hash in test file
4. Document changes in commit message

**Sources:** [tests/unit/bokeh/core/test_templates.py:65-79](), [bokeh/core/_templates/autoload_nb_js.js.jinja]()

---

## Template Testing

The test suite includes multiple validation strategies for templates:

### Formatting Tests

**No whitespace at top of HTML:**
[tests/unit/bokeh/core/test_templates.py:81-84]() ensures generated HTML starts immediately with `<!DOCTYPE>`, not whitespace. This prevents rendering quirks in some browsers.

**Script tag placement:**
[tests/unit/bokeh/core/test_templates.py:91-95]() verifies that opening and closing script tags never appear on the same line with the closing tag before the opening tag. This prevents JavaScript parsing errors.

```python
def test_dont_start_script_on_same_line_after_another_ends(mode):
    lines = get_html_lines(mode)
    for line in lines:
        if "<script" in line and "</script" in line:
            assert line.rfind("<script") < line.rfind("</script")
```

### Resource Mode Testing

Tests run against all ResourcesMode values to ensure templates handle each mode correctly:

| Mode | Test Coverage |
|------|---------------|
| `inline` | Full BokehJS embedded |
| `cdn` | External CDN links |
| `server` | Bokeh server paths |
| `absolute` | Absolute file paths |
| `relative` | Relative paths (non-Windows) |

**Test execution:**
[tests/unit/bokeh/core/test_templates.py:86-95]() parametrizes tests across modes using `pytest.mark.parametrize("mode", MODES)`.

### Template Integrity Testing

As discussed above, critical templates have hash-based integrity checks to prevent accidental breaking changes.

**Sources:** [tests/unit/bokeh/core/test_templates.py]()

---

## Template Locations and Organization

```
bokeh/core/_templates/
├── file.html                    # Main HTML document template
├── plot_div.html                # Plot container div
├── doc_js.js.jinja              # Document deserialization JS
├── autoload_js.js.jinja         # Dynamic plot loading
├── autoload_nb_js.js.jinja      # Jupyter notebook integration (PROTECTED)
├── notebook_load.html           # Notebook BokehJS loading
├── js_resources.html            # JavaScript resource tags
├── css_resources.html           # CSS resource tags
└── macros.html                  # Shared Jinja2 macros
```

**Template selection logic:**
1. `file_html()` uses `file.html` by default
2. Custom templates can be passed via `template` parameter
3. Component functions use specific templates (e.g., `components()` uses `plot_div.html`)
4. Template extension allows customization of headers, footers, etc.

**Sources:** [bokeh/core/_templates/](), [bokeh/core/templates.py]()

---

## Summary

The template system provides flexible HTML generation through:

| Component | Purpose | Critical? |
|-----------|---------|-----------|
| `file_html()` | Main orchestration function | High |
| `file.html` | Complete HTML document structure | High |
| `autoload_nb_js.js.jinja` | Notebook integration | **Critical** (hash-protected) |
| `doc_js.js.jinja` | Document deserialization | High |
| `js_resources.html` | BokehJS loading tags | High |
| `plot_div.html` | Plot container generation | Medium |
| Template tests | Prevent regressions | High |

The system coordinates with the Resources module ([see Resource Management](#3.5.2)) to support multiple deployment scenarios while maintaining a consistent API for users.

---

# Page: Resource Management

# Resource Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/unit/bokeh/core/test_templates.py](tests/unit/bokeh/core/test_templates.py)

</details>



## Purpose and Scope

This document explains how Bokeh manages the loading of BokehJS JavaScript and CSS resources in generated HTML output. The `Resources` class and `ResourcesMode` type control how `<script>` and `<link>` tags reference BokehJS assets, supporting different deployment scenarios from self-contained standalone files to server-hosted applications.

For information about the HTML generation process and Jinja2 templates that consume these resources, see [HTML Generation and Templates](#3.5.1). For details about output targets and embedding mechanisms, see [Embedding and Output](#3.5).

## Overview

When Bokeh generates HTML output (via `file_html`, `output_file`, `output_notebook`, etc.), it must include the BokehJS library and CSS styles. The `Resources` class provides a configurable abstraction for specifying **how** these assets should be loaded—whether embedded inline, loaded from a CDN, served by Bokeh server, or referenced via absolute/relative paths.

The choice of resource mode affects:
- **File size**: Inline mode creates large self-contained files; CDN mode creates minimal files
- **Network requirements**: Inline mode works offline; CDN mode requires internet access
- **Deployment complexity**: Different modes suit different hosting environments

## ResourcesMode Options

Bokeh supports five distinct resource loading strategies through the `ResourcesMode` type. Each mode generates different HTML for including BokehJS assets.

### Supported Modes

| Mode | Description | Use Case | Network Required |
|------|-------------|----------|------------------|
| `"inline"` | Embeds full BokehJS code directly in HTML | Self-contained files, offline viewing | No |
| `"cdn"` | References BokehJS via CDN URLs | Web hosting, minimal file size | Yes |
| `"server"` | References BokehJS served by Bokeh server | Bokeh server applications | Local/internal |
| `"absolute"` | References BokehJS via absolute file paths | Local file systems with known paths | No |
| `"relative"` | References BokehJS via relative file paths | Local file systems, portable directories | No |

**Note**: The `"relative"` mode is not available on Windows platforms due to path handling differences ([tests/unit/bokeh/core/test_templates.py:86-88]()).

Sources: [tests/unit/bokeh/core/test_templates.py:86-88]()

### Mode Details

#### Inline Mode

In inline mode, the complete BokehJS JavaScript bundle and CSS are embedded directly in the generated HTML as inline `<script>` and `<style>` tags. This creates a single, self-contained HTML file that can be opened anywhere without network access or external dependencies.

**Advantages**:
- No external dependencies
- Works offline
- Portable across systems

**Disadvantages**:
- Large file size (typically several MB)
- Not suitable for serving multiple plots (each includes full library)
- Slower initial load time

#### CDN Mode

In CDN mode, the HTML references BokehJS assets hosted on the Bokeh CDN (typically via `cdn.bokeh.org`). This generates minimal HTML with external `<script src="...">` tags.

**Advantages**:
- Minimal file size
- Browser caching benefits
- Latest stable versions

**Disadvantages**:
- Requires internet access
- Depends on CDN availability
- Version must match Python package version

#### Server Mode

In server mode, the HTML references BokehJS assets that will be served by the Bokeh server application itself. The server provides routes for serving the required JavaScript and CSS files.

**Advantages**:
- No external dependencies
- Works in isolated networks
- Consistent with server architecture

**Disadvantages**:
- Requires Bokeh server to be running
- Not suitable for static HTML files

#### Absolute Mode

In absolute mode, the HTML uses absolute file paths to reference local BokehJS files. This is typically used for development or testing scenarios where the exact filesystem location is known.

**Advantages**:
- Direct file access
- No server required
- Useful for testing

**Disadvantages**:
- Not portable across systems
- Requires BokehJS files at specified locations

#### Relative Mode

In relative mode, the HTML uses relative file paths to reference BokehJS files in a known directory structure relative to the HTML file location.

**Advantages**:
- Portable directory structures
- No server required

**Disadvantages**:
- Requires careful directory layout
- Not available on Windows ([tests/unit/bokeh/core/test_templates.py:87-88]())

Sources: [tests/unit/bokeh/core/test_templates.py:86-88]()

## Resources Class Architecture

```mermaid
graph TB
    subgraph "Python API Layer"
        output_file["output_file()"]
        output_notebook["output_notebook()"]
        save["save()"]
        show["show()"]
        file_html["file_html()"]
    end
    
    subgraph "Resource Management"
        Resources["Resources class"]
        ResourcesMode["ResourcesMode type"]
        
        Resources --> inline_mode["inline mode"]
        Resources --> cdn_mode["cdn mode"]
        Resources --> server_mode["server mode"]
        Resources --> absolute_mode["absolute mode"]
        Resources --> relative_mode["relative mode"]
    end
    
    subgraph "Template System"
        js_resources["js_resources.html template"]
        css_resources["css_resources.html template"]
        FileTemplate["file.html template"]
    end
    
    subgraph "Generated HTML Output"
        InlineHTML["Inline HTML<br/>Full BokehJS embedded"]
        CDNHTML["CDN HTML<br/>External script tags"]
        ServerHTML["Server HTML<br/>Server-relative paths"]
        AbsoluteHTML["Absolute HTML<br/>Absolute file paths"]
    end
    
    output_file --> file_html
    output_notebook --> file_html
    save --> file_html
    show --> file_html
    
    file_html --> Resources
    Resources --> js_resources
    Resources --> css_resources
    
    js_resources --> FileTemplate
    css_resources --> FileTemplate
    
    inline_mode --> InlineHTML
    cdn_mode --> CDNHTML
    server_mode --> ServerHTML
    absolute_mode --> AbsoluteHTML
    relative_mode --> AbsoluteHTML
    
    FileTemplate --> InlineHTML
    FileTemplate --> CDNHTML
    FileTemplate --> ServerHTML
    FileTemplate --> AbsoluteHTML
```

Sources: [tests/unit/bokeh/core/test_templates.py:26-28](), [tests/unit/bokeh/core/test_templates.py:59-63]()

## Resource Mode Selection

The resource mode is specified when creating a `Resources` object, which is then passed to HTML generation functions:

```python
# Example usage (conceptual, based on test patterns)
from bokeh.resources import Resources, ResourcesMode

# Create resources with specific mode
resources = Resources("inline")  # or "cdn", "server", "absolute", "relative"

# Use in HTML generation
html = file_html(plot, resources=resources)
```

The `file_html` function and related output functions accept a `resources` parameter to control asset loading behavior ([tests/unit/bokeh/core/test_templates.py:62]()).

Sources: [tests/unit/bokeh/core/test_templates.py:62]()

## Resource Loading in Different Contexts

Different output contexts have default or recommended resource modes:

| Output Context | Default/Recommended Mode | Rationale |
|----------------|--------------------------|-----------|
| Standalone HTML files | `inline` | Self-contained, portable |
| Web-hosted static files | `cdn` | Minimal size, browser caching |
| Bokeh server apps | `server` | Consistent with server architecture |
| Jupyter notebooks | `inline` | Self-contained notebook files |
| Development/testing | `absolute` or `relative` | Direct access to built assets |

## HTML Structure Differences

The resource mode affects the structure of generated HTML, particularly the `<head>` section:

```mermaid
graph LR
    subgraph "Inline Mode"
        inline_head["&lt;head&gt;"]
        inline_script["&lt;script&gt;<br/>...BokehJS code...<br/>&lt;/script&gt;"]
        inline_style["&lt;style&gt;<br/>...CSS...<br/>&lt;/style&gt;"]
        inline_head --> inline_script
        inline_head --> inline_style
    end
    
    subgraph "CDN Mode"
        cdn_head["&lt;head&gt;"]
        cdn_script["&lt;script src='cdn.bokeh.org/...'&gt;&lt;/script&gt;"]
        cdn_link["&lt;link rel='stylesheet' href='cdn.bokeh.org/...'&gt;"]
        cdn_head --> cdn_script
        cdn_head --> cdn_link
    end
    
    subgraph "Server Mode"
        server_head["&lt;head&gt;"]
        server_script["&lt;script src='/static/js/bokeh.js'&gt;&lt;/script&gt;"]
        server_link["&lt;link rel='stylesheet' href='/static/css/bokeh.css'&gt;"]
        server_head --> server_script
        server_head --> server_link
    end
```

Sources: [tests/unit/bokeh/core/test_templates.py:59-63]()

## Testing and Validation

### Resource Mode Testing

The test suite validates that all resource modes generate well-formed HTML:

```mermaid
graph TB
    subgraph "Test Coverage"
        test_runner["test_dont_start_script_on_same_line_after_another_ends()"]
        mode_param["@pytest.mark.parametrize<br/>mode parameter"]
        
        test_runner --> mode_param
    end
    
    subgraph "Tested Modes"
        mode_param --> inline["inline"]
        mode_param --> cdn["cdn"]
        mode_param --> server["server"]
        mode_param --> absolute["absolute"]
        mode_param --> relative["relative<br/>(non-Windows only)"]
    end
    
    subgraph "Validation Checks"
        inline --> html_gen["Generate HTML with mode"]
        cdn --> html_gen
        server --> html_gen
        absolute --> html_gen
        relative --> html_gen
        
        html_gen --> parse_lines["Parse HTML lines"]
        parse_lines --> check_script["Check script tag formatting"]
        parse_lines --> check_structure["Check HTML structure"]
    end
```

The test suite validates several HTML quality properties across all resource modes:

1. **No whitespace at top of HTML**: Ensures generated HTML starts with a valid tag ([tests/unit/bokeh/core/test_templates.py:81-84]())
2. **Script tag separation**: Ensures `<script>` opening and closing tags don't appear on the same line after another script closes, preventing parsing issues ([tests/unit/bokeh/core/test_templates.py:91-95]())

Sources: [tests/unit/bokeh/core/test_templates.py:81-95]()

### Platform-Specific Handling

The relative path mode is excluded from testing on Windows platforms due to path handling differences:

```python
MODES: list[ResourcesMode] = ["inline", "cdn", "server", "absolute"]
if sys.platform != "win32":
    MODES.append("relative")
```

This platform check ensures tests only run for supported modes on each operating system ([tests/unit/bokeh/core/test_templates.py:86-88]()).

Sources: [tests/unit/bokeh/core/test_templates.py:86-88]()

## Resource Management Implementation Flow

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant OutputAPI as "output_file/show/save"
    participant FileHTML as "file_html()"
    participant Resources as "Resources"
    participant Templates as "Jinja2 Templates"
    participant Output as "HTML File"
    
    User->>OutputAPI: "Call with plot"
    OutputAPI->>Resources: "Create Resources(mode)"
    OutputAPI->>FileHTML: "file_html(plot, resources)"
    FileHTML->>Resources: "Get JS resources HTML"
    Resources->>Resources: "Determine mode-specific paths/content"
    Resources->>Templates: "Render js_resources.html"
    Templates-->>FileHTML: "Script tags (inline/external)"
    FileHTML->>Resources: "Get CSS resources HTML"
    Resources->>Templates: "Render css_resources.html"
    Templates-->>FileHTML: "Style tags (inline/external)"
    FileHTML->>Templates: "Render file.html with resources"
    Templates-->>Output: "Complete HTML document"
```

Sources: [tests/unit/bokeh/core/test_templates.py:59-63]()

## Best Practices

### Mode Selection Guidelines

1. **For distribution**: Use `inline` mode for maximum portability and offline access
2. **For web hosting**: Use `cdn` mode for minimal file size and browser caching benefits
3. **For Bokeh server**: Use `server` mode for consistency with the server architecture
4. **For development**: Use `absolute` or `relative` mode for direct access to local BokehJS builds
5. **For Jupyter notebooks**: Use `inline` mode to keep notebooks self-contained

### Performance Considerations

- **Inline mode**: Large file size (~2-3 MB per file) but single HTTP request
- **CDN mode**: Minimal file size but requires external network access
- **Server mode**: Medium file size, local network only
- **File path modes**: Fast access but requires filesystem availability

### Security Considerations

- **CDN mode**: Trusts external CDN infrastructure; uses versioned URLs for integrity
- **Server mode**: Assets served by application itself, under application's security model
- **Inline mode**: No external dependencies, suitable for isolated environments

## Integration with Template System

Resource management is tightly integrated with Bokeh's Jinja2 template system. The `Resources` object provides methods that generate HTML fragments for inclusion in templates:

- `js_resources.html` template: Renders `<script>` tags based on resource mode
- `css_resources.html` template: Renders `<link>` or `<style>` tags based on resource mode
- `file.html` template: Includes these resource fragments in the final HTML document

The templates adapt their output based on the resource mode, generating either inline content or external references as appropriate. For details on the template system, see [HTML Generation and Templates](#3.5.1).

Sources: [tests/unit/bokeh/core/test_templates.py:59-63]()

---

# Page: Bokeh Server

# Bokeh Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [conda/environment-release-build.yml](conda/environment-release-build.yml)
- [conda/environment-test-3.10.yml](conda/environment-test-3.10.yml)
- [conda/environment-test-3.11.yml](conda/environment-test-3.11.yml)
- [conda/environment-test-3.12.yml](conda/environment-test-3.12.yml)
- [conda/environment-test-3.13.yml](conda/environment-test-3.13.yml)
- [conda/environment-test-3.14.yml](conda/environment-test-3.14.yml)
- [conda/environment-test-core.yml](conda/environment-test-core.yml)
- [conda/environment-test-downstream.yml](conda/environment-test-downstream.yml)
- [conda/environment-test-minimal-deps.yml](conda/environment-test-minimal-deps.yml)
- [docs/bokeh/source/_images/examples/server/app/population.png](docs/bokeh/source/_images/examples/server/app/population.png)
- [docs/bokeh/source/_images/examples/server/app/population@2x.png](docs/bokeh/source/_images/examples/server/app/population@2x.png)
- [docs/bokeh/source/_templates/sections/footer.html](docs/bokeh/source/_templates/sections/footer.html)
- [docs/bokeh/source/docs/dev_guide/bokehjs.rst](docs/bokeh/source/docs/dev_guide/bokehjs.rst)
- [docs/bokeh/source/docs/dev_guide/documentation.rst](docs/bokeh/source/docs/dev_guide/documentation.rst)
- [docs/bokeh/source/docs/dev_guide/python.rst](docs/bokeh/source/docs/dev_guide/python.rst)
- [docs/bokeh/source/docs/dev_guide/setup.rst](docs/bokeh/source/docs/dev_guide/setup.rst)
- [docs/bokeh/source/docs/dev_guide/testing.rst](docs/bokeh/source/docs/dev_guide/testing.rst)
- [docs/bokeh/source/docs/dev_guide/writing_tests.rst](docs/bokeh/source/docs/dev_guide/writing_tests.rst)
- [docs/bokeh/source/docs/first_steps/first_steps_7.rst](docs/bokeh/source/docs/first_steps/first_steps_7.rst)
- [docs/bokeh/source/docs/gallery.json](docs/bokeh/source/docs/gallery.json)
- [docs/bokeh/source/docs/gallery.rst](docs/bokeh/source/docs/gallery.rst)
- [docs/bokeh/source/docs/user_guide/advanced/compat.rst](docs/bokeh/source/docs/user_guide/advanced/compat.rst)
- [docs/bokeh/source/docs/user_guide/output/export.rst](docs/bokeh/source/docs/user_guide/output/export.rst)
- [docs/bokeh/source/docs/user_guide/output/jupyter.rst](docs/bokeh/source/docs/user_guide/output/jupyter.rst)
- [examples/output/jupyter/ipywidgets/README.md](examples/output/jupyter/ipywidgets/README.md)
- [examples/plotting/customjs_expr.py](examples/plotting/customjs_expr.py)
- [examples/plotting/filtering.py](examples/plotting/filtering.py)
- [examples/server/app/README.md](examples/server/app/README.md)
- [pyproject.toml](pyproject.toml)
- [src/bokeh/document/__init__.py](src/bokeh/document/__init__.py)
- [src/bokeh/plotting/__init__.py](src/bokeh/plotting/__init__.py)
- [src/bokeh/sampledata/__init__.py](src/bokeh/sampledata/__init__.py)
- [src/bokeh/server/util.py](src/bokeh/server/util.py)
- [src/bokeh/server/views/app_index.html](src/bokeh/server/views/app_index.html)
- [src/bokeh/server/views/ws.py](src/bokeh/server/views/ws.py)
- [tests/codebase/test_code_quality.py](tests/codebase/test_code_quality.py)
- [tests/codebase/test_no_request_host.py](tests/codebase/test_no_request_host.py)
- [tests/unit/bokeh/server/test_util.py](tests/unit/bokeh/server/test_util.py)
- [tests/unit/bokeh/server/views/test_ws.py](tests/unit/bokeh/server/views/test_ws.py)

</details>



The Bokeh Server is a Tornado-based application server that enables Python callbacks and real-time interactivity in Bokeh visualizations. It maintains bidirectional WebSocket connections between browser clients and Python, allowing plot updates in response to UI events, streaming data, and custom Python logic. This document covers the server's architecture, connection lifecycle, and security model.

For information about embedding Bokeh content in HTML files without a server, see [Embedding and Output](#3.5). For information about general output options including Jupyter notebooks, see the User Guide documentation.

## Architecture Overview

The Bokeh Server consists of several key layers that work together to enable Python-driven interactivity:

```mermaid
graph TB
    subgraph "Client Layer"
        Browser["Browser Client<br/>(BokehJS)"]
    end
    
    subgraph "Tornado Application Layer"
        BokehTornado["BokehTornado<br/>Main application"]
        HTTPServer["HTTPServer<br/>Static files & apps"]
        WSEndpoint["/ws endpoint"]
    end
    
    subgraph "Connection Layer"
        WSHandler["WSHandler<br/>WebSocket handler"]
        AuthRequestHandler["AuthRequestHandler<br/>Authentication base"]
        ProtocolHandler["ProtocolHandler<br/>Message handling"]
    end
    
    subgraph "Session Layer"
        ServerConnection["ServerConnection<br/>Client connection"]
        Session["Session<br/>Document container"]
        ApplicationContext["ApplicationContext<br/>App management"]
    end
    
    subgraph "Protocol Layer"
        Protocol["Protocol<br/>Message definitions"]
        Receiver["Receiver<br/>Fragment assembly"]
        Messages["Messages<br/>ACK, PATCH-DOC, etc"]
    end
    
    Browser -->|"WebSocket"| WSEndpoint
    WSEndpoint --> WSHandler
    WSHandler --|"inherits"| AuthRequestHandler
    WSHandler --> ProtocolHandler
    WSHandler --> ServerConnection
    ServerConnection --> Session
    Session --> ApplicationContext
    ProtocolHandler --> Protocol
    Protocol --> Receiver
    Protocol --> Messages
    BokehTornado --> HTTPServer
    BokehTornado --> WSEndpoint
```

**Sources:** [src/bokeh/server/views/ws.py:1-362](), [tests/unit/bokeh/server/views/test_ws.py:1-168](), [pyproject.toml:19]()

## Core Components

### Tornado Application (BokehTornado)

The server runs on Tornado, an asynchronous Python web framework. The `BokehTornado` class is the main application that manages:

- **HTTP routes** for serving static files and application pages
- **WebSocket endpoints** at `/ws` for real-time communication
- **Application contexts** that instantiate Bokeh applications
- **Allowed origin lists** for WebSocket security

The application is configured with parameters including `extra_websocket_origins` to control which domains can connect, `sign_sessions` for token security, and `secret_key` for signing.

**Sources:** [tests/unit/bokeh/server/views/test_ws.py:137-142](), [src/bokeh/server/views/ws.py:111-122]()

### WebSocket Handler (WSHandler)

The `WSHandler` class in [src/bokeh/server/views/ws.py:65-362]() handles WebSocket connections from clients:

```mermaid
graph TB
    WSHandler["WSHandler"]
    
    subgraph "Initialization"
        Init["__init__<br/>receiver, handler, connection<br/>write_lock, token"]
    end
    
    subgraph "Connection Lifecycle"
        SelectSubprotocol["select_subprotocol<br/>Extract token"]
        CheckOrigin["check_origin<br/>Validate origin"]
        Open["open<br/>Verify token & create connection"]
        AsyncOpen["_async_open<br/>Create session, protocol, ACK"]
    end
    
    subgraph "Message Handling"
        OnMessage["on_message<br/>Process fragments"]
        Receive["_receive<br/>Assemble messages"]
        Handle["_handle<br/>Execute handler"]
        Schedule["_schedule<br/>Send responses"]
    end
    
    subgraph "Utilities"
        SendMessage["send_message<br/>Send to client"]
        WriteMessage["write_message<br/>Locked write"]
        OnPong["on_pong<br/>Ping response"]
        OnClose["on_close<br/>Cleanup"]
    end
    
    WSHandler --> Init
    WSHandler --> SelectSubprotocol
    WSHandler --> CheckOrigin
    WSHandler --> Open
    Open --> AsyncOpen
    WSHandler --> OnMessage
    OnMessage --> Receive
    OnMessage --> Handle
    OnMessage --> Schedule
    WSHandler --> SendMessage
    WSHandler --> WriteMessage
    WSHandler --> OnPong
    WSHandler --> OnClose
```

Key methods and their responsibilities:

| Method | Purpose | Lines |
|--------|---------|-------|
| `check_origin` | Validates request origin against allowlist | [93-122]() |
| `select_subprotocol` | Extracts JWT token from subprotocol header | [165-171]() |
| `open` | Verifies token and initiates connection | [125-163]() |
| `_async_open` | Creates session, protocol, and sends ACK | [181-223]() |
| `on_message` | Processes incoming message fragments | [225-262]() |
| `send_message` | Sends protocol messages to client | [274-288]() |
| `on_close` | Cleans up connection and notifies session | [302-309]() |

**Sources:** [src/bokeh/server/views/ws.py:65-362]()

### Session Management

Sessions represent the state of a connected client and contain the Bokeh document being displayed. The session lifecycle involves:

1. **Token Generation**: Each session has a JWT token with expiry time
2. **Session Creation**: `ApplicationContext.create_session_if_needed` creates sessions on demand
3. **Document Management**: Each session contains a `Document` with models
4. **Connection Tracking**: Multiple connections (browser tabs) can share a session

The token structure includes:
- `session_id`: Unique identifier for the session
- `session_expiry`: Unix timestamp when token expires

**Sources:** [src/bokeh/server/views/ws.py:142-155](), [src/bokeh/server/views/ws.py:200-213](), [tests/unit/bokeh/server/views/test_ws.py:150-158]()

### Protocol Layer

Communication between client and server uses a custom protocol with typed messages:

```mermaid
graph LR
    subgraph "Protocol Classes"
        Protocol["Protocol<br/>create messages"]
        Receiver["Receiver<br/>assemble fragments"]
        Message["Message<br/>base class"]
    end
    
    subgraph "Message Types"
        ACK["ACK<br/>Connection acknowledgment"]
        PatchDoc["PATCH-DOC<br/>Document updates"]
        PullDocReq["PULL-DOC-REQ<br/>Request document"]
        PullDocReply["PULL-DOC-REPLY<br/>Send document"]
        PushDoc["PUSH-DOC<br/>Update from client"]
    end
    
    Protocol --> Message
    Receiver --> Message
    Message --> ACK
    Message --> PatchDoc
    Message --> PullDocReq
    Message --> PullDocReply
    Message --> PushDoc
```

The `Receiver` class assembles WebSocket fragments into complete messages. The `ProtocolHandler` dispatches messages to appropriate handlers.

**Sources:** [src/bokeh/server/views/ws.py:205-210](), [src/bokeh/server/views/ws.py:311-327]()

## Connection Lifecycle

The following diagram shows the complete lifecycle of a WebSocket connection:

```mermaid
sequenceDiagram
    participant Browser
    participant WSHandler
    participant Token as Token Validation
    participant ApplicationContext
    participant Session
    participant Protocol
    
    Browser->>WSHandler: WebSocket Handshake<br/>Origin + Subprotocol
    WSHandler->>WSHandler: select_subprotocol<br/>Extract token
    WSHandler->>WSHandler: check_origin<br/>Validate against allowlist
    
    alt Origin not allowed
        WSHandler-->>Browser: 403 Forbidden
    end
    
    WSHandler->>Token: Verify token signature
    Token->>Token: Check expiry time
    
    alt Token invalid or expired
        WSHandler-->>Browser: Close with ProtocolError
    end
    
    WSHandler->>WSHandler: open()<br/>Connection accepted
    WSHandler->>ApplicationContext: create_session_if_needed
    ApplicationContext->>Session: Create or retrieve
    WSHandler->>Protocol: Create Protocol instance
    WSHandler->>WSHandler: Create Receiver + ProtocolHandler
    WSHandler->>Session: new_connection<br/>Create ServerConnection
    WSHandler->>Browser: Send ACK message
    
    loop Message Exchange
        Browser->>WSHandler: WebSocket fragment
        WSHandler->>WSHandler: _receive<br/>Assemble message
        WSHandler->>WSHandler: _handle<br/>Process message
        WSHandler->>Browser: Send response message
    end
    
    Browser->>WSHandler: Close connection
    WSHandler->>Session: notify_connection_lost
    WSHandler->>ApplicationContext: client_lost
```

**Sources:** [src/bokeh/server/views/ws.py:125-223](), [src/bokeh/server/views/ws.py:225-262](), [src/bokeh/server/views/ws.py:302-309]()

## Security Features

### Origin Validation

The `check_origin` method prevents unauthorized cross-origin WebSocket connections:

```python
# Pattern matching supported:
allowed_origins = [
    "example.com",           # Exact match (port 80 implied)
    "example.com:8080",      # Explicit port
    "*.example.com",         # Wildcard subdomain
    "example.com:*",         # Wildcard port
    "*"                      # Global wildcard (not recommended)
]
```

The validation logic in [src/bokeh/server/views/ws.py:93-122]():
1. Parses the `Origin` header from the WebSocket request
2. Compares against `application.websocket_origins` or `BOKEH_ALLOW_WS_ORIGIN` environment variable
3. Logs rejection if origin not allowed
4. Returns `False` to close connection with 403 status

The underlying validation uses `check_allowlist` from [src/bokeh/server/util.py:77-101]() which supports wildcard matching and prevents subdomain confusion attacks.

**Sources:** [src/bokeh/server/views/ws.py:93-122](), [src/bokeh/server/util.py:77-101](), [tests/unit/bokeh/server/views/test_ws.py:75-125]()

### Token Authentication

WebSocket connections require a JWT token passed via the `Sec-WebSocket-Protocol` header:

```mermaid
graph TD
    SelectSubprotocol["select_subprotocol"]
    ExtractToken["Extract token from<br/>subprotocol[1]"]
    Open["open"]
    GetPayload["get_token_payload"]
    CheckExpiry["Check session_expiry"]
    CheckSignature["check_token_signature"]
    
    SelectSubprotocol --> ExtractToken
    ExtractToken --> Open
    Open --> GetPayload
    GetPayload --> CheckExpiry
    CheckExpiry --> CheckSignature
    
    CheckExpiry -->|"Expired"| CloseExpired["Close: Token expired"]
    CheckSignature -->|"Invalid"| CloseInvalid["Close: Invalid signature"]
    CheckSignature -->|"Valid"| Proceed["Create connection"]
```

The token validation process in [src/bokeh/server/views/ws.py:142-155]():
1. Extracts `session_expiry` from token payload
2. Compares against current UTC time
3. Verifies signature using `sign_sessions` and `secret_key` settings
4. Closes connection if validation fails

Token generation and validation functions come from `bokeh.util.token`:
- `generate_jwt_token(session_id)` - Creates signed token
- `get_token_payload(token)` - Extracts claims
- `check_token_signature(token, signed, secret_key)` - Verifies signature
- `get_session_id(token)` - Extracts session identifier

**Sources:** [src/bokeh/server/views/ws.py:133-155](), [src/bokeh/server/views/ws.py:165-171](), [tests/unit/bokeh/server/views/test_ws.py:149-158]()

### Host Allowlist Management

The `create_hosts_allowlist` function in [src/bokeh/server/util.py:103-164]() creates validated allowlists:

```python
# Default behavior (no hosts specified)
create_hosts_allowlist(None, 5006)  # Returns ['localhost:5006']

# Explicit hosts
create_hosts_allowlist(['example.com', 'app.example.com'], 5006)
# Returns ['example.com:80', 'app.example.com:80']

# Wildcard warning
create_hosts_allowlist(['*'], 5006)  # Logs security warning
```

The function:
- Validates host format (no empty hosts, max one colon)
- Adds implicit `:80` for hosts without ports
- Logs warnings for wildcards
- Raises `ValueError` for invalid formats

**Sources:** [src/bokeh/server/util.py:103-164](), [tests/unit/bokeh/server/test_util.py:81-114]()

## Running Bokeh Server

### Command Line Interface

The primary way to run Bokeh Server is through the `bokeh serve` command:

```bash
# Serve a single script
bokeh serve app.py

# Serve with automatic browser open
bokeh serve --show app.py

# Serve a directory-based app
bokeh serve myapp/

# Custom port and address
bokeh serve app.py --port 5007 --address 0.0.0.0

# Allow specific origins
bokeh serve app.py --allow-websocket-origin=example.com
```

The server can also be configured with environment variables:
- `BOKEH_ALLOW_WS_ORIGIN` - Allowed WebSocket origins
- `BOKEH_DEV=true` - Development mode settings
- `GOOGLE_API_KEY` - For examples with maps

**Sources:** [docs/bokeh/source/docs/dev_guide/setup.rst:544-586](), [examples/server/app/README.md:1-12]()

### Application Structure

Bokeh server applications can be:

**Single Script** (e.g., `app.py`):
```python
from bokeh.plotting import curdoc, figure

p = figure()
# ... build visualization ...

def callback(attr, old, new):
    # Python callback logic
    pass

# Add to document
curdoc().add_root(p)
```

**Directory Structure** (e.g., `myapp/`):
```
myapp/
├── main.py        # Application code
├── static/        # Static assets
└── theme.yaml     # Custom theme
```

The `ApplicationContext` manages application lifecycle, creating sessions as clients connect.

**Sources:** [examples/server/app/README.md:1-166](), [docs/bokeh/source/docs/dev_guide/setup.rst:544-586]()

## Integration with Other Systems

### Jupyter Integration

Bokeh Server can embed applications in Jupyter notebooks using `show()` with special configuration:

```python
from bokeh.io import show
from bokeh.layouts import column

# For JupyterHub, may need notebook_url parameter
show(layout, notebook_url=remote_jupyter_proxy_url)
```

When running in JupyterHub, the `JUPYTER_BOKEH_EXTERNAL_URL` environment variable configures automatic URL computation. The `jupyter-server-proxy` extension is required.

**Sources:** [docs/bokeh/source/docs/user_guide/output/jupyter.rst:101-214]()

### IPyWidgets Integration

The `ipywidgets_bokeh` extension allows Jupyter widgets in Bokeh applications:

```python
from ipywidgets import FloatSlider
from ipywidgets_bokeh import IPyWidget

angle = FloatSlider(min=0, max=360, value=0)
ipywidget = IPyWidget(widget=angle)

# Add to Bokeh document
curdoc().add_root(ipywidget)
```

This enables rich Jupyter ecosystem widgets like `ipyleaflet` and `ipyvolume` in server applications.

**Sources:** [docs/bokeh/source/docs/user_guide/output/jupyter.rst:351-416](), [examples/output/jupyter/ipywidgets/README.md:1-10]()

## Message Flow

The following diagram shows how messages flow through the system during document updates:

```mermaid
graph TB
    subgraph "Client Side"
        UserAction["User Action<br/>slider change, click, etc"]
        BokehJS["BokehJS"]
    end
    
    subgraph "Network"
        WSConnection["WebSocket Connection"]
    end
    
    subgraph "Server Message Processing"
        OnMessage["on_message<br/>Receive fragment"]
        Receive["_receive<br/>Receiver.consume"]
        Handle["_handle<br/>ProtocolHandler.handle"]
        
        OnMessage --> Receive
        Receive --> Handle
    end
    
    subgraph "Session Update"
        ExecuteCallback["Execute Python Callback"]
        ModifyDocument["Modify Document Models"]
        GeneratePatch["Generate PATCH-DOC"]
    end
    
    subgraph "Response"
        Schedule["_schedule"]
        SendMessage["send_message"]
        WriteMessage["write_message<br/>with write_lock"]
    end
    
    UserAction --> BokehJS
    BokehJS -->|"PUSH-DOC"| WSConnection
    WSConnection --> OnMessage
    Handle --> ExecuteCallback
    ExecuteCallback --> ModifyDocument
    ModifyDocument --> GeneratePatch
    GeneratePatch --> Schedule
    Schedule --> SendMessage
    SendMessage --> WriteMessage
    WriteMessage --> WSConnection
    WSConnection --> BokehJS
```

The `write_lock` in [src/bokeh/server/views/ws.py:80]() ensures atomic message transmission when multiple async operations attempt to send messages simultaneously.

**Sources:** [src/bokeh/server/views/ws.py:225-262](), [src/bokeh/server/views/ws.py:290-300](), [src/bokeh/server/views/ws.py:274-288]()

## Testing Infrastructure

The server includes comprehensive tests covering:

| Test Suite | Purpose | Location |
|------------|---------|----------|
| WebSocket Handler Tests | Connection lifecycle, origin validation | [tests/unit/bokeh/server/views/test_ws.py]() |
| Utility Function Tests | Allowlist validation, host matching | [tests/unit/bokeh/server/test_util.py]() |
| Integration Tests | Full application scenarios | Various test files |

Key test patterns:

**Origin Validation Tests** [tests/unit/bokeh/server/views/test_ws.py:75-125]():
- Tests wildcards: `*`, `example.*`, `*:80`
- Tests port matching: implicit port 80, explicit ports
- Tests rejection: subdomain confusion, exact mismatches

**Utility Function Tests** [tests/unit/bokeh/server/test_util.py:41-134]():
- `check_allowlist`: Pattern matching logic
- `create_hosts_allowlist`: Host parsing and validation
- `match_host`: Individual host-pattern matching

**Sources:** [tests/unit/bokeh/server/views/test_ws.py:1-168](), [tests/unit/bokeh/server/test_util.py:1-146]()

## Configuration Options

The server supports various configuration through arguments and environment variables:

| Setting | Source | Purpose |
|---------|--------|---------|
| `extra_websocket_origins` | Application constructor | Allowed connection origins |
| `sign_sessions` | Application constructor | Enable token signing |
| `secret_key` | Application constructor | Secret for signing tokens |
| `compression_level` | WSHandler kwargs | WebSocket compression |
| `mem_level` | WSHandler kwargs | Compression memory usage |
| `BOKEH_ALLOW_WS_ORIGIN` | Environment variable | Override allowed origins |

The compression options are passed to `get_compression_options` in [src/bokeh/server/views/ws.py:173-179]() to configure per-message deflate WebSocket extension.

**Sources:** [src/bokeh/server/views/ws.py:72-88](), [src/bokeh/server/views/ws.py:111-113](), [src/bokeh/server/views/ws.py:173-179]()

---

# Page: WebSocket Communication

# WebSocket Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [conda/environment-release-build.yml](conda/environment-release-build.yml)
- [conda/environment-test-3.10.yml](conda/environment-test-3.10.yml)
- [conda/environment-test-3.11.yml](conda/environment-test-3.11.yml)
- [conda/environment-test-3.12.yml](conda/environment-test-3.12.yml)
- [conda/environment-test-3.13.yml](conda/environment-test-3.13.yml)
- [conda/environment-test-3.14.yml](conda/environment-test-3.14.yml)
- [conda/environment-test-core.yml](conda/environment-test-core.yml)
- [conda/environment-test-downstream.yml](conda/environment-test-downstream.yml)
- [conda/environment-test-minimal-deps.yml](conda/environment-test-minimal-deps.yml)
- [pyproject.toml](pyproject.toml)
- [src/bokeh/server/util.py](src/bokeh/server/util.py)
- [src/bokeh/server/views/ws.py](src/bokeh/server/views/ws.py)
- [tests/unit/bokeh/server/test_util.py](tests/unit/bokeh/server/test_util.py)
- [tests/unit/bokeh/server/views/test_ws.py](tests/unit/bokeh/server/views/test_ws.py)

</details>



This page documents the WebSocket communication system in Bokeh Server, which enables bidirectional, real-time communication between the Python backend and JavaScript frontend. For information about session management and lifecycle, see [Session Management](#4.2). For details about the broader server architecture, see [Bokeh Server](#4).

## Overview

The Bokeh Server uses WebSocket connections to maintain persistent, bidirectional communication channels between the browser-based BokehJS frontend and the Python backend. This enables interactive applications where Python callbacks can respond to user interactions in real-time, and server-side data updates can be pushed to clients without polling.

The WebSocket system handles:
- Connection establishment with token-based authentication
- Origin validation for security
- Bidirectional message passing using the Bokeh protocol
- Connection lifecycle management
- Error recovery and connection cleanup

**Sources:** [src/bokeh/server/views/ws.py:1-362]()

## WSHandler Architecture

The `WSHandler` class is the core component that implements WebSocket communication. It inherits from both `AuthRequestHandler` (for authentication) and Tornado's `WebSocketHandler` (for WebSocket protocol handling).

```mermaid
graph TB
    subgraph "Class Hierarchy"
        TornadoWS["WebSocketHandler<br/>(Tornado)"]
        AuthRH["AuthRequestHandler<br/>(Bokeh)"]
        WSH["WSHandler<br/>Main WebSocket handler"]
        
        TornadoWS --> WSH
        AuthRH --> WSH
    end
    
    subgraph "Key Components"
        Receiver["Receiver<br/>Protocol message assembly"]
        ProtocolHandler["ProtocolHandler<br/>Message handling"]
        ServerConnection["ServerConnection<br/>Session connection"]
        WriteLock["locks.Lock<br/>Atomic message writing"]
    end
    
    subgraph "Lifecycle Methods"
        CheckOrigin["check_origin()<br/>Validate request origin"]
        SelectSubprotocol["select_subprotocol()<br/>Extract token"]
        Open["open()<br/>Initialize connection"]
        OnMessage["on_message()<br/>Process messages"]
        OnClose["on_close()<br/>Cleanup"]
    end
    
    WSH --> Receiver
    WSH --> ProtocolHandler
    WSH --> ServerConnection
    WSH --> WriteLock
    
    WSH --> CheckOrigin
    WSH --> SelectSubprotocol
    WSH --> Open
    WSH --> OnMessage
    WSH --> OnClose
```

**Sources:** [src/bokeh/server/views/ws.py:65-89](), [src/bokeh/server/views/ws.py:44]()

### Key Instance Variables

| Variable | Type | Purpose |
|----------|------|---------|
| `receiver` | `Receiver` | Assembles protocol fragments into complete messages |
| `handler` | `ProtocolHandler` | Handles protocol messages and produces work |
| `connection` | `ServerConnection` | Represents the connection to a session |
| `application_context` | Application context | Manages sessions and applications |
| `write_lock` | `locks.Lock` | Ensures atomic multi-message sends |
| `_token` | `str` | JWT token extracted from subprotocol header |
| `_compression_level` | `int` | WebSocket compression level (optional) |
| `_mem_level` | `int` | Compression memory level (optional) |

**Sources:** [src/bokeh/server/views/ws.py:72-86]()

## Connection Establishment Flow

The WebSocket connection establishment involves multiple steps including subprotocol negotiation, token validation, and session creation.

```mermaid
sequenceDiagram
    participant Client as "BokehJS Client"
    participant WSH as "WSHandler"
    participant AppCtx as "ApplicationContext"
    participant Session as "Session"
    
    Client->>WSH: WebSocket connect request<br/>Headers: Origin, Sec-WebSocket-Protocol
    WSH->>WSH: check_origin(origin)
    alt Origin not allowed
        WSH->>Client: 403 Forbidden
    end
    
    WSH->>WSH: select_subprotocol(subprotocols)
    Note over WSH: Extract token from<br/>subprotocol[1]
    
    WSH->>WSH: open()
    WSH->>WSH: Validate token signature
    WSH->>WSH: Check token expiry
    alt Token invalid or expired
        WSH->>Client: Close connection<br/>ProtocolError
    end
    
    WSH->>WSH: _async_open(token)
    WSH->>WSH: get_session_id(token)
    WSH->>AppCtx: create_session_if_needed(session_id)
    AppCtx->>Session: Create or retrieve session
    
    WSH->>WSH: Create Receiver and ProtocolHandler
    WSH->>WSH: Create ServerConnection
    WSH->>Client: Send ACK message
    
    Note over Client,WSH: Connection established
```

**Sources:** [src/bokeh/server/views/ws.py:124-163](), [src/bokeh/server/views/ws.py:165-172](), [src/bokeh/server/views/ws.py:181-223]()

### Subprotocol Negotiation

The WebSocket connection uses the `Sec-WebSocket-Protocol` header to pass authentication information. The client sends two values:
1. `"bokeh"` - The protocol identifier
2. `<token>` - A JWT token containing session information

The `select_subprotocol()` method extracts and stores the token before the connection is fully opened.

```python
# From src/bokeh/server/views/ws.py:165-172
def select_subprotocol(self, subprotocols: list[str]) -> str | None:
    log.debug('Subprotocol header received')
    log.trace('Supplied subprotocol headers: %r', subprotocols)
    if not len(subprotocols) == 2:
        return None
    self._token = subprotocols[1]
    return subprotocols[0]
```

**Sources:** [src/bokeh/server/views/ws.py:165-172]()

### Token Validation

During `open()`, the handler performs comprehensive token validation:

1. **Subprotocol Check:** Ensures selected subprotocol is `"bokeh"`
2. **Token Presence:** Verifies a token was received
3. **Token Expiry:** Checks `session_expiry` timestamp against current time
4. **Signature Validation:** Verifies token signature if session signing is enabled

**Sources:** [src/bokeh/server/views/ws.py:133-155]()

## Origin Validation

Origin validation is a critical security feature that prevents unauthorized cross-origin WebSocket connections. The `check_origin()` method is called by Tornado before accepting a connection.

```mermaid
graph TB
    CheckOrigin["check_origin(origin)"]
    ParseOrigin["Parse origin URL<br/>Extract host:port"]
    GetAllowlist["Get allowed origins<br/>From app config or BOKEH_ALLOW_WS_ORIGIN"]
    CheckAllowlist["check_allowlist(origin_host, allowed_hosts)"]
    MatchPatterns["Match against patterns<br/>Supports wildcards"]
    
    CheckOrigin --> ParseOrigin
    ParseOrigin --> GetAllowlist
    GetAllowlist --> CheckAllowlist
    CheckAllowlist --> MatchPatterns
    
    MatchPatterns -->|Match found| Accept["Return True<br/>Accept connection"]
    MatchPatterns -->|No match| Reject["Log error<br/>Return False"]
```

**Sources:** [src/bokeh/server/views/ws.py:93-122]()

### Allowlist Patterns

The origin validation system supports various pattern types:

| Pattern | Example Request Origin | Matches |
|---------|------------------------|---------|
| `*` | Any origin | ✓ |
| `example.com` | `http://example.com` or `http://example.com:80` | ✓ |
| `example.com:8080` | `http://example.com:8080` | ✓ |
| `example.*` | `http://example.com`, `http://example.net` | ✓ |
| `*:81` | Any host on port 81 | ✓ |
| `example.com:*` | `example.com` on any port | ✓ |

**Pattern Matching Implementation:**

The `match_host()` function in [src/bokeh/server/util.py:166-255]() implements the pattern matching logic:

1. Splits host and port (assumes port 80 if not specified)
2. Handles `*` wildcard for universal match
3. Checks port matching if pattern includes port
4. Splits host into parts and matches each part (supports `*` per part)
5. Enforces exact part count to prevent subdomain matching

**Sources:** [src/bokeh/server/util.py:77-101](), [src/bokeh/server/util.py:166-255](), [tests/unit/bokeh/server/views/test_ws.py:75-125]()

### Security Considerations

The origin validation explicitly prevents:
- Subdomain hijacking (e.g., `example.com.bad.com` does not match `example.com`)
- Port mismatch attacks
- Unauthorized cross-origin requests

When validation fails, the handler logs a detailed error message and rejects the connection with HTTP 403:

```python
# From src/bokeh/server/views/ws.py:119-122
log.error("Refusing websocket connection from Origin '%s'; \
            use --allow-websocket-origin=%s or set BOKEH_ALLOW_WS_ORIGIN=%s to permit this; currently we allow origins %r",
            origin, origin_host, origin_host, allowed_hosts)
return False
```

**Sources:** [src/bokeh/server/views/ws.py:119-122](), [tests/unit/bokeh/server/views/test_ws.py:108-124]()

## Message Protocol

The WebSocket handler implements the Bokeh protocol for bidirectional message passing. Messages are assembled from fragments, handled, and potentially trigger work to be scheduled.

```mermaid
graph TB
    subgraph "Incoming Message Flow"
        Fragment["on_message(fragment)<br/>String or bytes from wire"]
        Receive["_receive(fragment)<br/>Assemble message"]
        ReceiverConsume["receiver.consume(fragment)<br/>Protocol assembly"]
        Handle["_handle(message)<br/>Process message"]
        HandlerHandle["handler.handle(message, connection)<br/>Returns work"]
        Schedule["_schedule(work)<br/>Execute work"]
    end
    
    subgraph "Outgoing Message Flow"
        SendMsg["send_message(message)<br/>Public API"]
        MessageSend["message.send(self)<br/>Protocol message send"]
        WriteMessage["write_message(data, binary, locked)<br/>Locked write"]
        TornadoWrite["super().write_message()<br/>Tornado WebSocket"]
    end
    
    Fragment --> Receive
    Receive --> ReceiverConsume
    ReceiverConsume -->|Complete message| Handle
    Handle --> HandlerHandle
    HandlerHandle -->|Work to do| Schedule
    Schedule --> SendMsg
    
    SendMsg --> MessageSend
    MessageSend --> WriteMessage
    WriteMessage --> TornadoWrite
    
    style ReceiverConsume fill:#f9f9f9
    style HandlerHandle fill:#f9f9f9
    style MessageSend fill:#f9f9f9
```

**Sources:** [src/bokeh/server/views/ws.py:225-262](), [src/bokeh/server/views/ws.py:274-288](), [src/bokeh/server/views/ws.py:311-336]()

### Message Reception

The `on_message()` method is called by Tornado when a WebSocket frame is received. It coordinates a multi-step process:

1. **Fragment Reception:** Receives string (text frame) or bytes (binary frame)
2. **Message Assembly:** `receiver.consume(fragment)` assembles fragments into complete protocol messages
3. **Message Handling:** `handler.handle(message, connection)` processes the message and may return work
4. **Work Scheduling:** `_schedule(work)` executes any resulting work (typically sending response messages)

The method includes comprehensive error handling:
- Protocol/validation errors trigger `_protocol_error()` (close code 10001)
- Internal errors trigger `_internal_error()` (close code 10000)
- Unexpected exceptions are logged with full traceback

**Sources:** [src/bokeh/server/views/ws.py:225-262](), [src/bokeh/server/views/ws.py:311-343]()

### Message Transmission

Outgoing messages are sent through the `send_message()` method, which:

1. Calls `message.send(self)` to serialize the protocol message
2. Handles `WebSocketClosedError` gracefully (connection already closed)
3. Logs warnings on send failures

For test purposes, the handler supports an optional `_message_test_port` that records sent/received messages.

**Sources:** [src/bokeh/server/views/ws.py:274-288](), [src/bokeh/server/views/ws.py:352-357]()

### Atomic Message Writing

The `write_message()` override uses a `write_lock` to ensure atomic multi-message sends:

```python
# From src/bokeh/server/views/ws.py:290-300
async def write_message(self, message: bytes | str | dict[str, Any],
        binary: bool = False, locked: bool = True) -> None:
    if locked:
        with await self.write_lock.acquire():
            await super().write_message(message, binary)
    else:
        await super().write_message(message, binary)
```

The `locked` parameter allows bypassing the lock when needed for specific use cases.

**Sources:** [src/bokeh/server/views/ws.py:290-300](), [src/bokeh/server/views/ws.py:79-80]()

## Ping/Pong Mechanism

The handler implements WebSocket ping/pong for connection liveness detection:

```python
# From src/bokeh/server/views/ws.py:264-272
def on_pong(self, data: bytes) -> None:
    try:
        self.latest_pong = int(data.decode("utf-8"))
    except UnicodeDecodeError:
        log.trace("received invalid unicode in pong %r", data, exc_info=True)
    except ValueError:
        log.trace("received invalid integer in pong %r", data, exc_info=True)
```

The `latest_pong` attribute stores the timestamp of the most recent pong response. The server can send ping frames with timestamps and validate responses to detect dead connections.

**Sources:** [src/bokeh/server/views/ws.py:264-272](), [src/bokeh/server/views/ws.py:77]()

## Compression Support

WebSocket compression can be configured through constructor parameters:

```python
# From src/bokeh/server/views/ws.py:173-179
def get_compression_options(self) -> dict[str, Any] | None:
    if self._compression_level is None:
        return None
    options = {'compression_level': self._compression_level}
    if self._mem_level is not None:
        options['mem_level'] = self._mem_level
    return options
```

Tornado uses these options to enable per-message-deflate WebSocket compression extension. This is configured during handler initialization:

**Sources:** [src/bokeh/server/views/ws.py:84-85](), [src/bokeh/server/views/ws.py:173-179]()

## Connection Cleanup

When a WebSocket connection closes, `on_close()` performs cleanup:

1. Logs the close event with code and reason
2. Notifies the session that the connection was lost
3. Removes the connection from the application's active client list

```python
# From src/bokeh/server/views/ws.py:302-309
def on_close(self) -> None:
    log.info('WebSocket connection closed: code=%s, reason=%r', self.close_code, self.close_reason)
    if self.connection is not None:
        self.connection.session.notify_connection_lost()
        self.application.client_lost(self.connection)
```

**Sources:** [src/bokeh/server/views/ws.py:302-309]()

## Error Handling

The handler defines two types of errors with distinct close codes:

### Protocol Errors (Code 10001)

Protocol errors occur when the client sends invalid protocol messages or violates the protocol specification:

- Invalid message format
- Message validation failures
- Protocol version mismatches

```python
# From src/bokeh/server/views/ws.py:341-343
def _protocol_error(self, message: str) -> None:
    log.error("Bokeh Server protocol error: %s, closing connection", message)
    self.close(10001, message)
```

**Sources:** [src/bokeh/server/views/ws.py:341-343]()

### Internal Errors (Code 10000)

Internal errors occur when the server encounters unexpected conditions:

- Handler failures
- Internal exceptions during message processing
- Unexpected work types from message handling

```python
# From src/bokeh/server/views/ws.py:337-339
def _internal_error(self, message: str) -> None:
    log.error("Bokeh Server internal error: %s, closing connection", message)
    self.close(10000, message)
```

**Sources:** [src/bokeh/server/views/ws.py:337-339]()

## Testing Infrastructure

The test suite validates WebSocket behavior extensively:

### Origin Validation Tests

Test cases cover various origin patterns and validation scenarios:

```mermaid
graph LR
    subgraph "Valid Origin Tests"
        V1["Global wildcard: *"]
        V2["Partial wildcard: example.*"]
        V3["Port wildcard: example.com:*"]
        V4["Host wildcard: *:81"]
        V5["Implicit port 80"]
        V6["Explicit port match"]
        V7["Exact match"]
    end
    
    subgraph "Invalid Origin Tests"
        I1["Subdomain rejection"]
        I2["Host mismatch"]
        I3["Pattern mismatch"]
        I4["Port mismatch"]
    end
```

**Sources:** [tests/unit/bokeh/server/views/test_ws.py:75-125]()

### Test Fixtures

The test suite uses fixtures to create temporary WebSocket servers:

- `websocket_url_factory`: Creates test WebSocket endpoints with configurable origin allowlists
- `build_ws_request()`: Constructs WebSocket requests with proper headers and tokens

**Sources:** [tests/unit/bokeh/server/views/test_ws.py:131-158]()

### Key Test Cases

| Test Case | Purpose |
|-----------|---------|
| `test_send_message_raises` | Validates graceful handling of closed connections |
| `test_uses_auth_request_handler` | Confirms inheritance hierarchy |
| `test_ws_handler_accepts_allowed_origins` | Validates origin matching patterns |
| `test_ws_handler_rejects_disallowed_origins` | Ensures invalid origins are rejected with proper logging |

**Sources:** [tests/unit/bokeh/server/views/test_ws.py:55-125]()

## Configuration and Settings

WebSocket behavior can be configured through several mechanisms:

### Application Configuration

- `websocket_origins`: List of allowed origin patterns (configured on `BokehTornado`)
- `sign_sessions`: Whether to verify JWT token signatures
- `secret_key`: Secret key for JWT signature validation
- `extra_websocket_origins`: Additional origins beyond defaults

### Environment Variables

- `BOKEH_ALLOW_WS_ORIGIN`: Comma-separated list of allowed origins (overrides application config)

### Command-Line Arguments

- `--allow-websocket-origin=ORIGIN`: Add allowed origins (can be specified multiple times)
- `--session-token-expiration=SECONDS`: Configure token expiry duration

**Sources:** [src/bokeh/server/views/ws.py:111-114](), [pyproject.toml:19]()

---

# Page: Session Management

# Session Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [conda/environment-release-build.yml](conda/environment-release-build.yml)
- [conda/environment-test-3.10.yml](conda/environment-test-3.10.yml)
- [conda/environment-test-3.11.yml](conda/environment-test-3.11.yml)
- [conda/environment-test-3.12.yml](conda/environment-test-3.12.yml)
- [conda/environment-test-3.13.yml](conda/environment-test-3.13.yml)
- [conda/environment-test-3.14.yml](conda/environment-test-3.14.yml)
- [conda/environment-test-core.yml](conda/environment-test-core.yml)
- [conda/environment-test-downstream.yml](conda/environment-test-downstream.yml)
- [conda/environment-test-minimal-deps.yml](conda/environment-test-minimal-deps.yml)
- [pyproject.toml](pyproject.toml)
- [src/bokeh/server/util.py](src/bokeh/server/util.py)
- [src/bokeh/server/views/ws.py](src/bokeh/server/views/ws.py)
- [tests/unit/bokeh/server/test_util.py](tests/unit/bokeh/server/test_util.py)
- [tests/unit/bokeh/server/views/test_ws.py](tests/unit/bokeh/server/views/test_ws.py)

</details>



## Purpose and Scope

Session Management in Bokeh Server handles the lifecycle of user sessions, token-based authentication, and the mapping between WebSocket connections and server-side document state. A **session** represents a unique instance of a Bokeh application with its own `Document` and associated state. Multiple WebSocket connections can connect to the same session, allowing features like collaborative editing or reconnection after network interruption.

For information about the WebSocket protocol and message handling, see [WebSocket Communication](#4.1). For server-level architecture, see [Bokeh Server](#4).

---

## Session Lifecycle Overview

Each Bokeh session follows a well-defined lifecycle managed by the `ApplicationContext` and coordinated through token-based authentication.

```mermaid
stateDiagram-v2
    [*] --> TokenGeneration: "Client requests session"
    TokenGeneration --> SessionCreation: "Token includes session_id"
    SessionCreation --> ConnectionOpen: "WebSocket connects"
    ConnectionOpen --> Active: "Connection established"
    Active --> Active: "Messages exchanged"
    Active --> MultipleConnections: "Additional clients connect"
    MultipleConnections --> Active: "All connections active"
    Active --> ConnectionClosed: "Client disconnects"
    ConnectionClosed --> Active: "Other connections remain"
    ConnectionClosed --> SessionCleanup: "Last connection closes"
    SessionCleanup --> [*]
```

**Sources:**
- [src/bokeh/server/views/ws.py:181-223]()

---

## Token-Based Authentication

Bokeh Server uses JWT (JSON Web Token) tokens to authenticate WebSocket connections and associate them with sessions. The token is transmitted via the WebSocket subprotocol header.

### Token Structure

A JWT token contains:
- **session_id**: Unique identifier for the session
- **session_expiry**: Unix timestamp indicating when the session expires
- **signature** (optional): HMAC signature when `sign_sessions=True`

### Authentication Flow

```mermaid
sequenceDiagram
    participant Client
    participant WSHandler
    participant TokenValidator as "Token Validator<br/>(bokeh.util.token)"
    participant AppContext as "ApplicationContext"
    participant Session

    Client->>WSHandler: "WebSocket handshake with token"
    WSHandler->>WSHandler: "select_subprotocol()<br/>Extract token from headers"
    WSHandler->>TokenValidator: "get_token_payload(token)"
    TokenValidator-->>WSHandler: "payload dict"
    WSHandler->>WSHandler: "Check session_expiry"
    
    alt Token expired
        WSHandler->>Client: "Close connection<br/>ProtocolError"
    else Token valid
        WSHandler->>TokenValidator: "check_token_signature()"
        TokenValidator-->>WSHandler: "signature valid"
        
        alt Signature invalid
            WSHandler->>Client: "Close connection<br/>ProtocolError"
        else Signature valid
            WSHandler->>TokenValidator: "get_session_id(token)"
            TokenValidator-->>WSHandler: "session_id"
            WSHandler->>AppContext: "create_session_if_needed(session_id)"
            AppContext->>Session: "Create or retrieve"
            Session-->>AppContext: "session object"
            AppContext-->>WSHandler: "session"
            WSHandler->>Client: "Send ACK message"
        end
    end
```

**Sources:**
- [src/bokeh/server/views/ws.py:165-172]()
- [src/bokeh/server/views/ws.py:124-163]()
- [tests/unit/bokeh/server/views/test_ws.py:149-158]()

### Token Validation Logic

The token validation occurs in `WSHandler.open()` and checks three conditions:

| Validation Check | Code Reference | Error Response |
|-----------------|----------------|----------------|
| Subprotocol must be 'bokeh' | [ws.py:135-137]() | Close with `ProtocolError` |
| Token must be present | [ws.py:138-140]() | Close with `ProtocolError` |
| Token must not be expired | [ws.py:142-149]() | Close with `ProtocolError` |
| Signature must be valid (if signing enabled) | [ws.py:150-155]() | Close with `ProtocolError`, log error |

**Sources:**
- [src/bokeh/server/views/ws.py:124-163]()
- [tests/unit/bokeh/server/views/test_ws.py:55-68]()

---

## Connection Management

### ServerConnection and Session Relationship

Each WebSocket connection is represented by a `ServerConnection` object, which links the WebSocket handler, protocol, and session. Multiple `ServerConnection` objects can reference the same session.

```mermaid
graph TB
    subgraph "Client 1"
        WS1["WebSocket 1"]
    end
    
    subgraph "Client 2"
        WS2["WebSocket 2"]
    end
    
    subgraph "Bokeh Server"
        WSH1["WSHandler 1<br/>(ws.py)"]
        WSH2["WSHandler 2<br/>(ws.py)"]
        
        SC1["ServerConnection 1<br/>self.connection"]
        SC2["ServerConnection 2<br/>self.connection"]
        
        Session["Session<br/>(session_id='abc123')"]
        Doc["Document<br/>(models and state)"]
        
        AppContext["ApplicationContext<br/>self.application_context"]
        Protocol1["Protocol 1"]
        Protocol2["Protocol 2"]
    end
    
    WS1 -.->|"connects"| WSH1
    WS2 -.->|"connects"| WSH2
    
    WSH1 --> SC1
    WSH2 --> SC2
    
    SC1 --> Protocol1
    SC2 --> Protocol2
    
    SC1 --> Session
    SC2 --> Session
    
    Session --> Doc
    
    AppContext -->|"manages"| Session
    
    WSH1 -.->|"references"| AppContext
    WSH2 -.->|"references"| AppContext
```

**Sources:**
- [src/bokeh/server/views/ws.py:70-88]()
- [src/bokeh/server/views/ws.py:212]()

### Connection Initialization

The connection establishment happens asynchronously in `_async_open()`:

```mermaid
flowchart TD
    Start["open() called"] --> ExtractToken["Extract session_id from token<br/>get_session_id(token)"]
    ExtractToken --> CreateSession["application_context.create_session_if_needed()<br/>(session_id, request, token)"]
    CreateSession --> GetSession["application_context.get_session(session_id)"]
    GetSession --> CreateProtocol["Create Protocol() instance"]
    CreateProtocol --> CreateReceiver["Create Receiver(protocol)"]
    CreateReceiver --> CreateHandler["Create ProtocolHandler()"]
    CreateHandler --> CreateConnection["application.new_connection()<br/>(protocol, self, app_context, session)"]
    CreateConnection --> AssignConnection["Assign to self.connection"]
    AssignConnection --> SendACK["Send ACK message to client"]
    SendACK --> Ready["Connection ready"]
    
    CreateSession -.->|"ProtocolError"| ErrorClose["Close connection<br/>Log error"]
```

**Sources:**
- [src/bokeh/server/views/ws.py:181-223]()

### Connection Cleanup

When a WebSocket connection closes, the cleanup process notifies both the session and the application:

```mermaid
flowchart LR
    ClientDisconnect["Client disconnects<br/>or timeout"] --> OnClose["on_close() called"]
    OnClose --> NotifySession["connection.session.notify_connection_lost()"]
    OnClose --> NotifyApp["application.client_lost(connection)"]
    NotifySession --> SessionCheck{"Last connection<br/>to session?"}
    SessionCheck -->|"Yes"| SessionDestroy["Session may be destroyed<br/>(depending on session lifetime)"]
    SessionCheck -->|"No"| SessionActive["Session remains active"]
```

**Sources:**
- [src/bokeh/server/views/ws.py:302-310]()

---

## WSHandler Lifecycle

The `WSHandler` class manages the complete lifecycle of a single WebSocket connection.

### Handler Initialization

Key attributes initialized in `WSHandler.__init__()`:

| Attribute | Type | Purpose |
|-----------|------|---------|
| `receiver` | `Receiver` | Assembles protocol messages from wire fragments |
| `handler` | `ProtocolHandler` | Handles received messages |
| `connection` | `ServerConnection` | Links to session and protocol |
| `application_context` | `ApplicationContext` | Manages sessions |
| `latest_pong` | `int` | Tracks last ping/pong for health monitoring |
| `write_lock` | `locks.Lock` | Ensures atomic multi-message sends |
| `_token` | `str` | JWT token extracted from subprotocol |
| `_compression_level` | `int` | WebSocket compression settings |

**Sources:**
- [src/bokeh/server/views/ws.py:72-88]()

### Message Handling Loop

```mermaid
sequenceDiagram
    participant Client
    participant WSHandler
    participant Receiver
    participant ProtHandler as "ProtocolHandler"
    participant Connection as "ServerConnection"
    
    Client->>WSHandler: "WebSocket message (fragment)"
    WSHandler->>Receiver: "consume(fragment)"
    Receiver-->>WSHandler: "Complete message or None"
    
    alt Message complete
        WSHandler->>ProtHandler: "handle(message, connection)"
        ProtHandler->>Connection: "Execute message logic"
        Connection-->>ProtHandler: "Response work"
        ProtHandler-->>WSHandler: "Response message"
        WSHandler->>WSHandler: "send_message(response)"
        WSHandler->>Client: "Write to socket"
    end
    
    alt Error during receive
        Receiver-->>WSHandler: "MessageError/ProtocolError"
        WSHandler->>WSHandler: "_protocol_error()"
        WSHandler->>Client: "Close connection (code 10001)"
    end
    
    alt Error during handle
        ProtHandler-->>WSHandler: "Exception"
        WSHandler->>WSHandler: "_internal_error()"
        WSHandler->>Client: "Close connection (code 10000)"
    end
```

**Sources:**
- [src/bokeh/server/views/ws.py:225-262]()
- [src/bokeh/server/views/ws.py:311-343]()

---

## Session Token Security

### Token Signing

Bokeh Server can optionally sign session tokens using HMAC signatures. This is controlled by two settings:

```python
# In application configuration
application.sign_sessions = True  # Enable token signing
application.secret_key = b"..."   # Secret key for HMAC
```

When signing is enabled, the token includes a signature that is validated on every connection:

**Sources:**
- [src/bokeh/server/views/ws.py:150-155]()

### Session Expiry Configuration

The session expiry is set when generating tokens. The token payload includes a `session_expiry` field (Unix timestamp):

```python
# Example token payload structure
{
    "session_id": "abc123...",
    "session_expiry": 1234567890
}
```

The expiry check compares the current time against the token's `session_expiry`:

**Sources:**
- [src/bokeh/server/views/ws.py:142-149]()

### Origin Validation

In addition to token authentication, `WSHandler.check_origin()` validates the request origin against an allowlist. This prevents connections from unauthorized domains:

```mermaid
flowchart TD
    RequestOrigin["WebSocket request with Origin header"] --> ParseOrigin["Parse origin host:port"]
    ParseOrigin --> CheckSettings{"BOKEH_ALLOW_WS_ORIGIN<br/>environment variable set?"}
    CheckSettings -->|"Yes"| UseSettings["Use settings.allowed_ws_origin()"]
    CheckSettings -->|"No"| UseApp["Use application.websocket_origins"]
    UseSettings --> CheckAllowlist["check_allowlist(origin_host, allowed_hosts)"]
    UseApp --> CheckAllowlist
    CheckAllowlist --> Match{"Origin matches<br/>allowlist?"}
    Match -->|"Yes"| Allow["Return True - allow connection"]
    Match -->|"No"| Reject["Log error, Return False"]
    Reject --> ClientError["Client receives HTTP 403"]
```

The `check_allowlist()` function supports wildcards for flexible origin matching:

| Pattern | Example Match | Description |
|---------|--------------|-------------|
| `*` | Any origin | Global wildcard (use with caution) |
| `example.com` | `http://example.com` | Exact host, implicit port 80 |
| `example.com:8080` | `http://example.com:8080` | Exact host and port |
| `example.*` | `http://example.com`, `http://example.org` | Wildcard domain |
| `*:80` | Any host on port 80 | Wildcard host, specific port |
| `192.168.0.*` | `http://192.168.0.1` | Wildcard IP octets |

**Sources:**
- [src/bokeh/server/views/ws.py:93-122]()
- [src/bokeh/server/util.py:77-101]()
- [src/bokeh/server/util.py:166-256]()
- [tests/unit/bokeh/server/views/test_ws.py:75-125]()
- [tests/unit/bokeh/server/test_util.py:41-80]()

---

## Application Context and Session Storage

The `ApplicationContext` manages sessions for a single Bokeh application. While the `ApplicationContext` class itself is not in the provided files, we can see its interface through `WSHandler`:

### ApplicationContext Interface

Based on usage in `WSHandler._async_open()`:

| Method | Purpose |
|--------|---------|
| `create_session_if_needed(session_id, request, token)` | Creates a new session if one doesn't exist for the given ID |
| `get_session(session_id)` | Retrieves an existing session by ID |

This design allows multiple connections to share the same session by using the same `session_id` in their tokens.

### Session Creation Flow

```mermaid
flowchart TD
    ConnectRequest["WebSocket connection request<br/>with token"] --> ExtractID["Extract session_id from token<br/>get_session_id(token)"]
    ExtractID --> CheckExists["application_context.create_session_if_needed()"]
    CheckExists --> SessionExists{"Session exists?"}
    SessionExists -->|"No"| CreateNew["Create new session<br/>Initialize Document<br/>Run app code"]
    SessionExists -->|"Yes"| UseExisting["Retrieve existing session"]
    CreateNew --> ReturnSession["Return session object"]
    UseExisting --> ReturnSession
    ReturnSession --> CreateConnection["Create ServerConnection<br/>Link handler, session, protocol"]
```

**Sources:**
- [src/bokeh/server/views/ws.py:200-213]()

---

## Health Monitoring

### Ping/Pong Mechanism

`WSHandler` tracks WebSocket health using ping/pong frames:

```python
# In WSHandler
self.latest_pong = -1  # Initialized to -1

def on_pong(self, data: bytes) -> None:
    # Parse integer timestamp from pong data
    try:
        self.latest_pong = int(data.decode("utf-8"))
    except (UnicodeDecodeError, ValueError):
        log.trace("received invalid pong data")
```

The server can send ping frames with timestamps and track when clients respond with pong frames. This allows detection of stale or unresponsive connections.

**Sources:**
- [src/bokeh/server/views/ws.py:77]()
- [src/bokeh/server/views/ws.py:264-273]()

---

## Thread Safety and Locking

### Write Lock

`WSHandler` uses a Tornado `Lock` to ensure atomic writes when sending multiple messages:

```python
async def write_message(self, message, binary=False, locked=True):
    if locked:
        with await self.write_lock.acquire():
            await super().write_message(message, binary)
    else:
        await super().write_message(message, binary)
```

This prevents message interleaving when multiple coroutines attempt to send messages simultaneously.

**Sources:**
- [src/bokeh/server/views/ws.py:80]()
- [src/bokeh/server/views/ws.py:290-301]()

---

## Error Handling

### Error Types

`WSHandler` distinguishes between protocol errors (client fault) and internal errors (server fault):

| Error Type | Close Code | Handler Method | Use Case |
|------------|-----------|----------------|----------|
| Protocol Error | 10001 | `_protocol_error()` | Invalid message format, protocol violations |
| Internal Error | 10000 | `_internal_error()` | Server-side exceptions, unexpected states |

**Sources:**
- [src/bokeh/server/views/ws.py:337-343]()

### Connection Close Handling

When sending messages fails due to closed connection:

```python
async def send_message(self, message):
    try:
        await message.send(self)
    except WebSocketClosedError:
        # on_close() will be called anyway
        log.warning("Failed sending message as connection was closed")
    return None
```

This graceful handling prevents cascading errors when a client disconnects during message transmission.

**Sources:**
- [src/bokeh/server/views/ws.py:274-289]()
- [tests/unit/bokeh/server/views/test_ws.py:55-68]()

---

## Key Components Summary

| Component | File | Purpose |
|-----------|------|---------|
| `WSHandler` | [src/bokeh/server/views/ws.py:65-343]() | Manages WebSocket lifecycle, authentication, message routing |
| `ApplicationContext` | (Referenced in ws.py) | Stores and manages sessions for an application |
| `ServerConnection` | (Referenced in ws.py) | Links WebSocket handler to session and protocol |
| `Session` | (Referenced in ws.py) | Server-side representation of a user session with Document |
| `generate_jwt_token()` | bokeh.util.token | Creates JWT tokens with session_id and expiry |
| `get_session_id()` | bokeh.util.token | Extracts session_id from token |
| `check_token_signature()` | bokeh.util.token | Validates HMAC signature if signing enabled |
| `check_allowlist()` | [src/bokeh/server/util.py:77-101]() | Validates origin against allowlist patterns |

**Sources:**
- [src/bokeh/server/views/ws.py]()
- [src/bokeh/server/util.py]()

---

# Page: Build Integration

# Build Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [MANIFEST.in](MANIFEST.in)
- [bokehjs/make/main.ts](bokehjs/make/main.ts)
- [bokehjs/make/package.json](bokehjs/make/package.json)
- [bokehjs/make/paths.ts](bokehjs/make/paths.ts)
- [bokehjs/make/task.ts](bokehjs/make/task.ts)
- [bokehjs/make/tasks/_util.ts](bokehjs/make/tasks/_util.ts)
- [bokehjs/make/tasks/clean.ts](bokehjs/make/tasks/clean.ts)
- [bokehjs/make/tasks/compiler.ts](bokehjs/make/tasks/compiler.ts)
- [bokehjs/make/tasks/default.ts](bokehjs/make/tasks/default.ts)
- [bokehjs/make/tasks/examples.ts](bokehjs/make/tasks/examples.ts)
- [bokehjs/make/tasks/index.ts](bokehjs/make/tasks/index.ts)
- [bokehjs/make/tasks/lint.ts](bokehjs/make/tasks/lint.ts)
- [bokehjs/make/tasks/scripts.ts](bokehjs/make/tasks/scripts.ts)
- [bokehjs/make/tasks/styles.ts](bokehjs/make/tasks/styles.ts)
- [bokehjs/make/tasks/test.ts](bokehjs/make/tasks/test.ts)
- [bokehjs/make/tasks/watch.ts](bokehjs/make/tasks/watch.ts)
- [bokehjs/package-lock.json](bokehjs/package-lock.json)
- [bokehjs/package.json](bokehjs/package.json)
- [bokehjs/src/compiler/build.ts](bokehjs/src/compiler/build.ts)
- [bokehjs/src/compiler/compile.ts](bokehjs/src/compiler/compile.ts)
- [bokehjs/src/compiler/compiler.ts](bokehjs/src/compiler/compiler.ts)
- [bokehjs/src/compiler/linker.ts](bokehjs/src/compiler/linker.ts)
- [bokehjs/src/compiler/main.ts](bokehjs/src/compiler/main.ts)
- [bokehjs/src/compiler/package.json](bokehjs/src/compiler/package.json)
- [bokehjs/src/compiler/styles.ts](bokehjs/src/compiler/styles.ts)
- [bokehjs/src/compiler/transforms.ts](bokehjs/src/compiler/transforms.ts)
- [bokehjs/src/compiler/tsconfig.ext.json](bokehjs/src/compiler/tsconfig.ext.json)
- [bokehjs/src/lib/package.json](bokehjs/src/lib/package.json)
- [bokehjs/src/server/package.json](bokehjs/src/server/package.json)
- [bokehjs/test/baselines/linux/Bug__in_issue_#14422__doesn't_allow_to_correctly_export_image_with_Legend_annotation_with_scaling.blf](bokehjs/test/baselines/linux/Bug__in_issue_#14422__doesn't_allow_to_correctly_export_image_with_Legend_annotation_with_scaling.blf)
- [bokehjs/test/baselines/linux/Bug__in_issue_#14422__doesn't_allow_to_correctly_export_image_with_Legend_annotation_with_scaling.png](bokehjs/test/baselines/linux/Bug__in_issue_#14422__doesn't_allow_to_correctly_export_image_with_Legend_annotation_with_scaling.png)
- [bokehjs/test/devtools/baselines.ts](bokehjs/test/devtools/baselines.ts)
- [bokehjs/test/devtools/devtools.ts](bokehjs/test/devtools/devtools.ts)
- [bokehjs/test/devtools/index.js](bokehjs/test/devtools/index.js)
- [bokehjs/test/devtools/server.ts](bokehjs/test/devtools/server.ts)
- [bokehjs/test/devtools/server_home.html](bokehjs/test/devtools/server_home.html)
- [bokehjs/test/framework.ts](bokehjs/test/framework.ts)
- [bokehjs/test/globals.d.ts](bokehjs/test/globals.d.ts)
- [bokehjs/test/package.json](bokehjs/test/package.json)
- [docs/CHANGELOG](docs/CHANGELOG)
- [setup.py](setup.py)
- [src/bokeh/_sri/3.6.0.json](src/bokeh/_sri/3.6.0.json)
- [src/bokeh/_sri/3.8.0.json](src/bokeh/_sri/3.8.0.json)
- [tests/unit/bokeh/util/test_version.py](tests/unit/bokeh/util/test_version.py)

</details>



This page explains how Python packaging integrates with the BokehJS build system and how the extension compiler enables third-party developers to create custom Bokeh extensions. For details on the BokehJS build system itself, see [Build System](#2.1). For Python packaging mechanics, see [Python Packaging](#5.1). For extension development workflows, see [Extension System](#5.2).

## Purpose and Scope

Build Integration bridges the Python and JavaScript halves of Bokeh by ensuring that:
1. **Python distributions contain compiled BokehJS artifacts** - JavaScript bundles, type definitions, and the compiler are packaged with Python wheels and sdists
2. **Extensions can be compiled** - Third-party developers can use the `bokeh` CLI to initialize and build custom extensions that integrate with Bokeh's type system and build pipeline

This integration ensures that installing Bokeh via `pip install bokeh` or `conda install bokeh` provides a complete, working system without requiring separate NPM installation or manual JavaScript builds.

---

## Python Packaging Integration

### Overview

The Python packaging system uses setuptools with custom build commands to trigger BokehJS compilation and include the resulting artifacts in distributions.

```mermaid
graph TB
    subgraph "User Actions"
        PipInstall["pip install -e .<br/>pip install .<br/>python -m build"]
        CondaBuild["conda build"]
    end
    
    subgraph "setuptools Entry Points"
        SetupPy["setup.py<br/>cmdclass"]
        Build["Build command<br/>Line 159-163"]
        EditableWheel["EditableWheel command<br/>Line 165-169"]
        Sdist["Sdist command<br/>Line 171-175"]
    end
    
    subgraph "Build Orchestration"
        CheckTags["check_tags()<br/>Line 124-131"]
        BuildOrInstall["build_or_install_bokehjs()<br/>Line 109-122"]
        ActionEnv["BOKEHJS_ACTION env var<br/>build | install"]
    end
    
    subgraph "BokehJS Build"
        BuildJS["build_js()<br/>Line 48-78<br/>node make build"]
        InstallJS["install_js()<br/>Line 80-107"]
        SubProc["subprocess.run<br/>bokehjs/"]
    end
    
    subgraph "File System"
        BUILD_JS["bokehjs/build/js/<br/>bokeh*.js bundles"]
        BUILD_TSLIB["bokehjs/node_modules/<br/>typescript/lib/*.d.ts"]
        PKG_STATIC["src/bokeh/server/static/<br/>js/ and lib/"]
    end
    
    PipInstall --> SetupPy
    CondaBuild --> SetupPy
    
    SetupPy --> Build
    SetupPy --> EditableWheel
    SetupPy --> Sdist
    
    Build --> CheckTags
    EditableWheel --> CheckTags
    Sdist --> CheckTags
    
    CheckTags --> BuildOrInstall
    BuildOrInstall --> ActionEnv
    
    ActionEnv -->|"action=build"| BuildJS
    ActionEnv -->|"action=install"| InstallJS
    
    BuildJS --> SubProc
    SubProc --> BUILD_JS
    BuildJS --> InstallJS
    
    InstallJS --> BUILD_JS
    InstallJS --> BUILD_TSLIB
    InstallJS --> PKG_STATIC
```

**Diagram: Python Packaging Build Flow**

**Sources:**
- [setup.py:1-177]()
- [MANIFEST.in:1-30]()

### Custom Build Commands

The [setup.py:159-177]() file registers three custom setuptools commands that ensure BokehJS is built before packaging:

| Command | Triggered By | Purpose |
|---------|-------------|---------|
| `Build` | `pip install .` | Standard installation |
| `EditableWheel` | `pip install -e .` | Development installation |
| `Sdist` | `python -m build --sdist` | Source distribution |

Each command:
1. Calls `check_tags()` to verify the git repository has full tag history (required for version computation)
2. Calls `build_or_install_bokehjs()` to compile JavaScript
3. Executes the parent setuptools command

### Build Action Environment Variable

The `build_or_install_bokehjs()` function [setup.py:109-122]() checks the `BOKEHJS_ACTION` environment variable to determine behavior:

| Action | Behavior | Use Case |
|--------|----------|----------|
| `"build"` | Runs `node make build` in `bokehjs/` | Normal builds, CI |
| `"install"` | Copies pre-built artifacts from `bokehjs/build/` | Faster iteration when JS unchanged |
| (packaged) | Uses artifacts from `src/bokeh/server/static/` | Installed packages (detected via `PKG-INFO` file) |

**Sources:**
- [setup.py:109-122]()
- [setup.py:48-78]() (build_js function)
- [setup.py:80-107]() (install_js function)

### File Layout

```mermaid
graph TB
    subgraph "Source Tree"
        BokehJSBuild["bokehjs/build/js/<br/>• bokeh.js, bokeh.min.js<br/>• bokeh-*.js bundles<br/>• lib/**/*.d.ts<br/>• compiler.js"]
        BokehJSNodeModules["bokehjs/node_modules/<br/>typescript/lib/<br/>• lib.d.ts<br/>• lib.*.d.ts"]
    end
    
    subgraph "Python Package Tree"
        PkgStatic["src/bokeh/server/static/"]
        PkgJS["src/bokeh/server/static/js/<br/>Copied from build/js/"]
        PkgTSLib["src/bokeh/server/static/lib/<br/>Copied from node_modules/"]
    end
    
    subgraph "Distribution Artifacts"
        Wheel["wheel (.whl)<br/>bokeh-*.whl"]
        Sdist["source dist (.tar.gz)<br/>bokeh-*.tar.gz"]
    end
    
    BokehJSBuild -->|"copytree()"| PkgJS
    BokehJSNodeModules -->|"copy() .d.ts files"| PkgTSLib
    
    PkgJS --> PkgStatic
    PkgTSLib --> PkgStatic
    
    PkgStatic -->|"MANIFEST.in"| Wheel
    PkgStatic -->|"MANIFEST.in"| Sdist
```

**Diagram: File Layout and Copying**

The [setup.py:80-107]() `install_js()` function copies built artifacts into the Python package structure:
- `bokehjs/build/js/` → `src/bokeh/server/static/js/`
- `bokehjs/node_modules/typescript/lib/lib.*.d.ts` → `src/bokeh/server/static/lib/`

**Sources:**
- [setup.py:37-46]() (path constants)
- [setup.py:80-107]() (install_js function)
- [MANIFEST.in:1-30]()

### MANIFEST.in Configuration

The [MANIFEST.in:1-30]() file specifies which files are included in source distributions:

| Pattern | Purpose |
|---------|---------|
| `include src/bokeh/server/static/js/bokeh*.js` | Include all bundles (normal and minified) |
| `exclude src/bokeh/server/static/js/bokeh*.esm.js` | Exclude ESM bundles (not yet released) |
| `include src/bokeh/server/static/js/compiler.js` | Include extension compiler |
| `recursive-include src/bokeh/server/static/js/lib *.d.ts` | Include BokehJS type definitions |
| `recursive-include src/bokeh/server/static/lib *.d.ts` | Include TypeScript library definitions |

**Sources:**
- [MANIFEST.in:1-30]()

---

## Extension System Architecture

### Overview

The extension system allows third-party developers to create custom Bokeh models (glyphs, widgets, layouts) with TypeScript/JavaScript implementations. The `bokeh` CLI provides `init` and `build` commands that use the same compiler infrastructure as the core BokehJS build.

```mermaid
graph TB
    subgraph "Developer Workflow"
        BokehInit["bokeh init<br/>my_extension/"]
        EditCode["Edit TypeScript<br/>index.ts, models/"]
        BokehBuild["bokeh build<br/>my_extension/"]
    end
    
    subgraph "Extension Directory Structure"
        BokehExtJSON["bokeh.ext.json<br/>Extension marker"]
        PackageJSON["package.json<br/>NPM dependencies"]
        TSConfig["tsconfig.json<br/>TypeScript config"]
        IndexTS["index.ts<br/>Entry point"]
        DistDir["dist/<br/>Compiled output"]
    end
    
    subgraph "Compiler Entry Point"
        CompilerMain["src/compiler/main.ts<br/>Line 1-85"]
        InitCmd["init() function<br/>build.ts:123-224"]
        BuildCmd["build() function<br/>build.ts:232-451"]
    end
    
    subgraph "Build Pipeline"
        CompileTS["compile_typescript()<br/>compile.ts:20-58"]
        Linker["Linker<br/>linker.ts:249-550"]
        Transforms["AST Transforms<br/>transforms.ts"]
        Bundle["Bundle Assembly<br/>preludes + modules"]
    end
    
    subgraph "Output Artifacts"
        DistJS["dist/index.js<br/>Bundle"]
        DistDTS["dist/**/*.d.ts<br/>Type definitions"]
        DistCSS["dist/**/*.css<br/>Styles"]
    end
    
    BokehInit --> CompilerMain
    CompilerMain --> InitCmd
    
    InitCmd --> BokehExtJSON
    InitCmd --> PackageJSON
    InitCmd --> TSConfig
    InitCmd --> IndexTS
    
    EditCode --> BokehBuild
    BokehBuild --> CompilerMain
    CompilerMain --> BuildCmd
    
    BuildCmd --> CompileTS
    CompileTS --> Transforms
    Transforms --> Linker
    Linker --> Bundle
    
    Bundle --> DistJS
    CompileTS --> DistDTS
    BuildCmd --> DistCSS
```

**Diagram: Extension System Flow**

**Sources:**
- [bokehjs/src/compiler/main.ts:1-85]()
- [bokehjs/src/compiler/build.ts:123-451]()

### Extension Marker: bokeh.ext.json

An extension directory is identified by the presence of [bokehjs/src/compiler/build.ts:141]() `bokeh.ext.json`. This empty JSON file signals to the compiler that the directory should be treated as a Bokeh extension.

The `init` command creates this file automatically [bokehjs/src/compiler/build.ts:151-152]().

**Sources:**
- [bokehjs/src/compiler/build.ts:123-224]()

### Init Command

The `init` command [bokehjs/src/compiler/build.ts:123-224]() scaffolds a new extension:

```mermaid
graph LR
    subgraph "Interactive Prompts"
        AskPackage["Create package.json?"]
        AskName["Extension name?"]
        AskVersion["Version?"]
        AskDesc["Description?"]
        AskTSConfig["Create tsconfig.json?"]
    end
    
    subgraph "Generated Files"
        GenBokehExt["bokeh.ext.json<br/>{}"]
        GenPackage["package.json<br/>@bokeh/bokehjs dependency"]
        GenTSConfig["tsconfig.json<br/>From tsconfig.ext.json"]
        GenIndex["index.ts<br/>export {}"]
    end
    
    AskPackage -->|Yes| AskName
    AskName --> AskVersion
    AskVersion --> AskDesc
    AskDesc --> GenPackage
    
    AskTSConfig -->|Yes| GenTSConfig
    
    GenBokehExt
    GenIndex
```

**Diagram: init Command Flow**

Key features:
- **Interactive mode** (`--interactive`): Prompts for package.json fields
- **Non-interactive mode**: Creates minimal scaffolding with defaults
- **BokehJS dependency**: Adds `@bokeh/bokehjs` with version matching current Bokeh
- **TypeScript configuration**: Uses embedded [bokehjs/src/compiler/tsconfig.ext.json:1-29]()

**Sources:**
- [bokehjs/src/compiler/build.ts:123-224]()
- [bokehjs/src/compiler/tsconfig.ext.json:1-29]()

### Build Command

The `build` command [bokehjs/src/compiler/build.ts:232-451]() compiles an extension:

```mermaid
graph TB
    subgraph "Pre-Build Checks"
        CheckExtMarker["Check bokeh.ext.json exists<br/>Line 242-247"]
        LoadMetadata["Load .bokeh metadata<br/>Line 249-260"]
        CheckNPMInstall["Check package.json changed<br/>Line 271-285"]
    end
    
    subgraph "TypeScript Compilation"
        LoadTSConfig["Load tsconfig.json<br/>Or use embedded default"]
        CompileStyles["Compile LESS to CSS<br/>styles/ → dist/css/"]
        WrapCSS["Wrap CSS as JS modules<br/>dist/css/ → dist/lib/"]
        CompileTS["compile_typescript()<br/>*.ts → *.js + *.d.ts"]
        Transforms["Apply transforms:<br/>• insert_class_name<br/>• relativize_modules"]
    end
    
    subgraph "Linking & Bundling"
        CreateLinker["new Linker({<br/>  entries: [dist/lib/index.js]<br/>  bases: [dist/lib, node_modules]<br/>})"]
        LoadCache["Load .bokeh cache"]
        LinkModules["linker.link()<br/>Resolve dependencies"]
        Minify["Terser minification"]
        Assemble["Bundle.assemble()<br/>+ prelude/postlude"]
    end
    
    subgraph "Output"
        WriteBundle["Write dist/index.js"]
        WriteMetadata["Update .bokeh metadata<br/>Store signatures"]
    end
    
    CheckExtMarker --> LoadMetadata
    LoadMetadata --> CheckNPMInstall
    CheckNPMInstall -->|Changed| NPMInstall["npm install"]
    
    NPMInstall --> LoadTSConfig
    CheckNPMInstall -->|Unchanged| LoadTSConfig
    
    LoadTSConfig --> CompileStyles
    CompileStyles --> WrapCSS
    WrapCSS --> CompileTS
    CompileTS --> Transforms
    
    Transforms --> CreateLinker
    CreateLinker --> LoadCache
    LoadCache --> LinkModules
    LinkModules --> Minify
    Minify --> Assemble
    
    Assemble --> WriteBundle
    WriteBundle --> WriteMetadata
```

**Diagram: build Command Detailed Flow**

**Sources:**
- [bokehjs/src/compiler/build.ts:232-451]()
- [bokehjs/src/compiler/compile.ts:20-124]()

### TypeScript Compilation for Extensions

The [bokehjs/src/compiler/compile.ts:20-58]() `compile_typescript()` function handles extension compilation:

| Configuration | Value | Purpose |
|--------------|-------|---------|
| `module` | `ts.ModuleKind.CommonJS` | Output CommonJS modules for bundling |
| `target` | `ts.ScriptTarget.ES2020` | Target modern JavaScript |
| `paths` | `{"*": ["bokehjs_dir/js/lib/*"]}` | Resolve `@bokehjs/*` imports |

The function:
1. Creates a patched tsconfig using [bokehjs/src/compiler/tsconfig.ext.json:1-29]()
2. Resolves TypeScript library path (either from extension's node_modules or Bokeh's static files)
3. Creates a custom compiler host that provides inputs as in-memory strings
4. Applies default transformers [bokehjs/src/compiler/compiler.ts:85-116]():
   - `insert_class_name`: Adds static `__name__` property to classes
   - `relativize_modules`: Converts absolute imports to relative paths

**Sources:**
- [bokehjs/src/compiler/compile.ts:20-58]()
- [bokehjs/src/compiler/compiler.ts:55-83]() (compiler_host)
- [bokehjs/src/compiler/compiler.ts:85-116]() (default_transformers)

### Linker Integration

Extensions use the same [bokehjs/src/compiler/linker.ts:249-550]() `Linker` class as core BokehJS:

```typescript
// From build.ts:395-406
const linker = new Linker({
  entries: [join(lib_dir, "index.js")],
  bases: [lib_dir, join(base_dir, "node_modules")],
  cache: join(dist_dir, ".bokeh", "linker.json"),
  target: "ES2020",
  es_modules: false,
  minify: true,
  plugin: true,  // Extensions are plugins
  detect_cycles: true,
})
```

Key differences from core build:
- **`plugin: true`**: Uses sparse module IDs (hashes) instead of dense integers [bokehjs/src/compiler/linker.ts:350-354]()
- **Custom preludes**: Uses `plugin_prelude()` and `plugin_postlude()` [bokehjs/src/compiler/prelude.ts]()
- **External dependencies**: Extensions can depend on external NPM packages

**Sources:**
- [bokehjs/src/compiler/build.ts:395-406]()
- [bokehjs/src/compiler/linker.ts:249-318]() (Linker constructor)
- [bokehjs/src/compiler/linker.ts:328-478]() (link method)

### Caching and Incremental Builds

The [bokehjs/src/compiler/build.ts:249-260]() metadata system tracks file signatures to enable incremental builds:

```typescript
type Metadata = {
  bokeh_version?: string
  signatures: {[key: string]: string | undefined}
}
```

Functions:
- `is_up_to_date()` [bokehjs/src/compiler/build.ts:90-103](): Compares file hash against stored signature
- `needs_install()` [bokehjs/src/compiler/build.ts:105-115](): Determines if `npm install` is required

The linker has its own cache [bokehjs/src/compiler/linker.ts:480-550]() that stores compiled module artifacts, dramatically speeding up rebuilds when only a few files change.

**Sources:**
- [bokehjs/src/compiler/build.ts:85-115]() (metadata functions)
- [bokehjs/src/compiler/linker.ts:480-520]() (load_cache)
- [bokehjs/src/compiler/linker.ts:522-550]() (store_cache)

### Extension Module Resolution

Extensions resolve imports using a multi-base module resolution system [bokehjs/src/compiler/linker.ts:554-709]():

1. **Local base**: `dist/lib/` (compiled extension code)
2. **Node modules base**: `node_modules/` (external dependencies)

The resolution algorithm:
1. Try exact file match
2. Try with `.js` extension
3. Try `index.js` in directory
4. Check package.json `exports` map [bokehjs/src/compiler/linker.ts:563-573]()
5. Check package.json `main` field [bokehjs/src/compiler/linker.ts:575-600]()

**Sources:**
- [bokehjs/src/compiler/linker.ts:554-709]() (module resolution methods)

---

## Integration with Python Side

### Python Loading of Extensions

When a Python script uses a custom extension:

```python
from my_extension import MyCustomModel
```

Bokeh's model loading system:
1. Imports the Python class (which inherits from `bokeh.model.Model`)
2. Registers the model in the document's `_all_models` registry
3. Includes the compiled JavaScript bundle via `<script>` tag when rendering

The JavaScript bundle location is specified in the Python model's `__javascript__` class attribute.

**Sources:**
- [setup.py:1-177]() (packaging integration)

### Version Coordination

The [bokehjs/package.json:1-69]() version field must be synchronized with Python's version. The release process:
1. Updates version in `bokehjs/package.json` [bokehjs/package.json:3]()
2. BokehJS build stamps version into [bokehjs/src/lib/version.ts]() via [bokehjs/make/tasks/scripts.ts:22-27]()
3. Python packaging reads version from [src/bokeh/_version.py]()
4. CI verifies version consistency

**Sources:**
- [bokehjs/package.json:1-69]()
- [bokehjs/make/tasks/scripts.ts:22-27]() (version stamping)

---

## Summary

The build integration system provides:

1. **Seamless Python-JavaScript integration**: Custom setuptools commands ensure JavaScript is always built before packaging
2. **Complete distributions**: MANIFEST.in ensures wheels and sdists contain all necessary JavaScript artifacts
3. **Extension ecosystem**: The `bokeh init` and `bokeh build` commands enable third-party developers to create custom Bokeh components
4. **Incremental compilation**: Caching systems in both the linker and build command minimize rebuild times

This architecture allows Bokeh to maintain a single source of truth in the TypeScript codebase while distributing JavaScript in a Python-friendly way.

---

# Page: Python Packaging

# Python Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [MANIFEST.in](MANIFEST.in)
- [setup.py](setup.py)
- [tests/unit/bokeh/util/test_version.py](tests/unit/bokeh/util/test_version.py)

</details>



## Purpose and Scope

This document details how Bokeh's Python package is built and distributed, focusing on the custom build commands in `setup.py` that integrate BokehJS compilation into the Python packaging process. This covers how JavaScript assets are included in Python distributions (wheels, sdist, conda packages) and the build orchestration logic.

For information about creating external Bokeh extensions, see [Extension System](#5.2). For the underlying BokehJS build system that this integrates with, see [Build System](#2.1).

---

## Overview

Bokeh's Python packaging is unique because it must incorporate pre-compiled JavaScript artifacts from the BokehJS build system. The `setup.py` file implements custom `setuptools` commands that either trigger a full BokehJS build or copy previously-built artifacts into the package structure before creating distribution artifacts.

```mermaid
graph TB
    subgraph "Entry Points"
        PipInstall["pip install -e ."]
        PipBuild["pip wheel ."]
        PythonSetup["python -m build"]
    end
    
    subgraph "setup.py Custom Commands"
        Build["Build command<br/>setup.py:159-163"]
        EditableWheel["EditableWheel command<br/>setup.py:165-169"]
        Sdist["Sdist command<br/>setup.py:171-175"]
    end
    
    subgraph "Build Orchestration"
        CheckTags["check_tags()<br/>setup.py:124-131"]
        BuildOrInstall["build_or_install_bokehjs()<br/>setup.py:109-122"]
        EnvAction["BOKEHJS_ACTION<br/>environment variable"]
    end
    
    subgraph "BokehJS Integration"
        BuildJS["build_js()<br/>setup.py:48-78"]
        InstallJS["install_js()<br/>setup.py:80-107"]
        NodeMake["node make build<br/>in bokehjs/"]
    end
    
    subgraph "Package Structure"
        SrcBokeh["src/bokeh/"]
        PKGStatic["src/bokeh/server/static/"]
        PKGJS["src/bokeh/server/static/js/"]
        PKGTslib["src/bokeh/server/static/lib/"]
    end
    
    subgraph "Build Artifacts"
        BuildJSDir["bokehjs/build/js/"]
        BuildTslib["bokehjs/node_modules/<br/>typescript/lib/"]
    end
    
    PipInstall --> EditableWheel
    PipBuild --> Build
    PythonSetup --> Sdist
    
    Build --> CheckTags
    EditableWheel --> CheckTags
    Sdist --> CheckTags
    
    CheckTags --> BuildOrInstall
    BuildOrInstall --> EnvAction
    
    EnvAction -->|"build"| BuildJS
    EnvAction -->|"install"| InstallJS
    EnvAction -->|"packaged"| Skip["Skip (use static/)"]
    
    BuildJS --> NodeMake
    NodeMake --> BuildJSDir
    BuildJS --> InstallJS
    
    InstallJS --> BuildJSDir
    InstallJS --> BuildTslib
    BuildJSDir --> PKGJS
    BuildTslib --> PKGTslib
    
    PKGJS --> SrcBokeh
    PKGTslib --> SrcBokeh
```

**Sources:** [setup.py:1-177]()

---

## Setup.py Architecture

The `setup.py` file extends `setuptools` with three custom command classes that intercept standard packaging operations:

### Custom Command Classes

| Command Class | Base Class | Purpose | Triggered By |
|---------------|------------|---------|--------------|
| `Build` | `setuptools.command.build.build` | Standard build for wheel creation | `pip wheel`, `python -m build` |
| `EditableWheel` | `setuptools.command.editable_wheel.editable_wheel` | Editable install build | `pip install -e .` |
| `Sdist` | `setuptools.command.sdist.sdist` | Source distribution creation | `python -m build --sdist` |

Each command follows the same pattern [setup.py:159-175]():

1. Call `check_tags()` to ensure full git tag history exists
2. Call `build_or_install_bokehjs()` to handle JavaScript assets
3. Delegate to the parent class `run()` method

```mermaid
graph TB
    CustomCommand["Custom Command<br/>(Build/EditableWheel/Sdist)"]
    
    CheckTags["check_tags()<br/>Verify git tags present"]
    BuildOrInstall["build_or_install_bokehjs()<br/>Handle JS assets"]
    SuperRun["super().run()<br/>Standard setuptools logic"]
    
    CustomCommand --> CheckTags
    CheckTags -->|"Tags OK"| BuildOrInstall
    CheckTags -->|"Missing tags"| Die["die() with error"]
    BuildOrInstall --> SuperRun
```

**Sources:** [setup.py:159-177]()

---

## Build Orchestration Logic

The `build_or_install_bokehjs()` function implements a three-way decision tree controlled by the `BOKEHJS_ACTION` environment variable and package state [setup.py:109-122]():

```mermaid
graph TB
    Start["build_or_install_bokehjs()"]
    
    CheckPackaged{"PACKAGED = <br/>(ROOT / 'PKG-INFO').exists()"}
    CheckAction{"BOKEHJS_ACTION<br/>environment variable"}
    
    UsePackaged["Use PACKAGED BokehJS<br/>from bokeh.server.static"]
    BuildNew["Build NEWLY BUILT BokehJS<br/>via node make build"]
    InstallPrev["Use PREVIOUSLY BUILT BokehJS<br/>from bokehjs/build"]
    ErrorState["Raise ValueError"]
    
    Start --> CheckPackaged
    CheckPackaged -->|"True"| UsePackaged
    CheckPackaged -->|"False"| CheckAction
    
    CheckAction -->|"'build'"| BuildNew
    CheckAction -->|"'install'"| InstallPrev
    CheckAction -->|"other"| ErrorState
    
    BuildNew --> BuildJS["build_js()"]
    BuildNew --> InstallJSFunc["install_js()"]
    InstallPrev --> InstallJSFunc
    
    BuildJS --> NodeMake["subprocess.run(['node', 'make', 'build'])"]
```

### Decision Logic

1. **PACKAGED Mode** [setup.py:111-112](): When `PKG-INFO` exists (indicating an already-packaged distribution), JavaScript assets are already present in `bokeh.server.static` and no action is needed.

2. **Build Mode** [setup.py:116-119](): When `BOKEHJS_ACTION=build` (the default), runs the full BokehJS compilation via `node make build` in the `bokehjs/` directory, then copies artifacts.

3. **Install Mode** [setup.py:113-115](): When `BOKEHJS_ACTION=install`, skips compilation and copies existing artifacts from `bokehjs/build/js/`.

**Sources:** [setup.py:109-122](), [setup.py:46]()

---

## BokehJS Compilation Integration

### build_js() Function

The `build_js()` function executes the BokehJS build system as a subprocess [setup.py:48-78]():

```mermaid
graph TB
    BuildJS["build_js()"]
    
    SubProc["subprocess.run(['node', 'make', 'build'],<br/>capture_output=True, cwd='bokehjs')"]
    
    CheckReturn{"returncode == 0?"}
    
    ParseOutput["Parse stdout for timestamps<br/>using regex pattern"]
    PrintSuccess["Print success message<br/>with build output"]
    ReportSizes["Report artifact sizes<br/>for all JS_FILES"]
    
    Die["die() with stderr"]
    
    BuildJS --> SubProc
    SubProc --> CheckReturn
    
    CheckReturn -->|"Yes"| ParseOutput
    CheckReturn -->|"No"| Die
    
    ParseOutput --> PrintSuccess
    PrintSuccess --> ReportSizes
```

Key implementation details:

- **Output Capture** [setup.py:52](): Both stdout and stderr are captured for error reporting
- **Regex Parsing** [setup.py:63-68](): Parses timestamped log lines matching pattern `(\[.*\]) (.*)`
- **Size Reporting** [setup.py:72-78](): Reports sizes for all components defined in `JS_FILES` constant

### Expected Artifacts

The build process expects these files in `bokehjs/build/js/` [setup.py:44-45]():

```python
COMPONENTS = ("bokeh", "bokeh-widgets", "bokeh-tables", "bokeh-api", "bokeh-gl", "bokeh-mathjax")
JS_FILES = [f"{c}{m}.js" for c, m in product(COMPONENTS, ("", ".min"))]
```

This produces 12 JavaScript files (6 components × 2 variants each: normal and minified).

**Sources:** [setup.py:48-78](), [setup.py:44-45]()

---

## Asset Installation

### install_js() Function

The `install_js()` function copies JavaScript assets from the build directory to the package structure [setup.py:80-107]():

```mermaid
graph LR
    subgraph "Source Locations"
        BuildJS["bokehjs/build/js/<br/>bokeh*.js files"]
        BuildTslib["bokehjs/node_modules/<br/>typescript/lib/<br/>lib.*.d.ts files"]
    end
    
    subgraph "Validation"
        CheckMissing["Check all JS_FILES exist<br/>setup.py:83-85"]
    end
    
    subgraph "Target Locations"
        PKGJS["src/bokeh/server/static/js/<br/>setup.py:42"]
        PKGTslib["src/bokeh/server/static/lib/<br/>setup.py:43"]
    end
    
    subgraph "Copy Operations"
        CopyTree["copytree(BUILD_JS, PKG_JS)<br/>setup.py:90"]
        CopyLibs["copy lib.*.d.ts files<br/>setup.py:97-98"]
    end
    
    BuildJS --> CheckMissing
    CheckMissing -->|"All present"| CopyTree
    CheckMissing -->|"Missing files"| Die["die() with error"]
    CopyTree --> PKGJS
    
    BuildTslib --> CopyLibs
    CopyLibs --> PKGTslib
```

### Symlink Handling

The function includes special handling for symlinks [setup.py:87-88, 92-93]():

- **Check for Symlinks**: If `PKG_JS` or `PKG_TSLIB` are symlinks (development setup), skip copying
- **Remove Existing**: Otherwise, remove any existing directories before copying
- **Purpose**: Prevents overwriting developer's symlinked development setup

### Package Discovery

After copying assets, the function dynamically discovers new packages [setup.py:100-105]():

```python
new = set(
    ".".join([*Path(parent).relative_to(SRC_ROOT).parts, d])
    for parent, dirs, _ in os.walk(PKG_STATIC) for d in dirs
)
existing = set(packages)
packages.extend(tuple(new-existing))
```

This ensures `setuptools` includes the newly-created `bokeh.server.static.js` and `bokeh.server.static.lib` packages.

**Sources:** [setup.py:80-107]()

---

## Package Contents Control

### MANIFEST.in

The `MANIFEST.in` file explicitly controls which files are included in source distributions [MANIFEST.in:1-30]():

```mermaid
graph TB
    subgraph "Included Patterns"
        IncludeBundles["include src/bokeh/server/static/js/bokeh*.js<br/>include src/bokeh/server/static/js/bokeh*.min.js"]
        IncludeCompiler["include src/bokeh/server/static/js/compiler.js"]
        IncludeDecls["recursive-include src/bokeh/server/static/js/lib *.d.ts<br/>recursive-include src/bokeh/server/static/lib *.d.ts"]
        IncludeData["graft src/bokeh/_sri<br/>graft src/bokeh/core/_templates<br/>graft src/bokeh/sampledata/_data"]
        IncludeMisc["include src/bokeh/LICENSE.txt<br/>include src/bokeh/py.typed<br/>include src/bokeh/_sri.json"]
    end
    
    subgraph "Excluded Patterns"
        PruneStatic["prune src/bokeh/server/static"]
        ExcludeESM["exclude src/bokeh/server/static/js/bokeh*.esm.js<br/>exclude src/bokeh/server/static/js/bokeh*.esm.min.js"]
    end
    
    PruneStatic -.->|"then selectively include"| IncludeBundles
    IncludeBundles --> Package["sdist/wheel"]
    IncludeCompiler --> Package
    IncludeDecls --> Package
    IncludeData --> Package
    IncludeMisc --> Package
```

### Key Inclusions

| Pattern | Purpose |
|---------|---------|
| `src/bokeh/server/static/js/bokeh*.js` | Core BokehJS bundles (normal) |
| `src/bokeh/server/static/js/bokeh*.min.js` | Core BokehJS bundles (minified) |
| `src/bokeh/server/static/js/compiler.js` | Extension compiler for custom extensions |
| `src/bokeh/server/static/js/lib/*.d.ts` | TypeScript declarations for BokehJS |
| `src/bokeh/server/static/lib/*.d.ts` | TypeScript standard library declarations |

### Key Exclusions

- **ESM Bundles** [MANIFEST.in:21-22](): ES Module versions are excluded (not yet used in distribution)
- **Static Directory** [MANIFEST.in:14](): The entire `static/` directory is pruned first, then specific files are re-included

This pattern ensures that only built artifacts are included, not development files.

**Sources:** [MANIFEST.in:1-30]()

---

## Git Tag Requirements

The `check_tags()` function enforces that the repository has full git tag history [setup.py:124-131]():

```mermaid
graph TB
    CheckTags["check_tags()"]
    
    IsPackaged{"PACKAGED?"}
    RunGitTag["subprocess.check_output(['git', 'tag', '-l'])"]
    CountTags{"len(tags) >= 5?"}
    
    Success["Continue"]
    Warning["Print warning:<br/>Could not check repo tags"]
    Error["die() with error:<br/>Missing git tags"]
    
    CheckTags --> IsPackaged
    IsPackaged -->|"True"| Success
    IsPackaged -->|"False"| RunGitTag
    
    RunGitTag --> CountTags
    RunGitTag -.exception.-> Warning
    
    CountTags -->|"Yes"| Success
    CountTags -->|"No"| Error
```

### Why Tags Are Required

Version determination in Bokeh relies on git tags. The version string is computed from git describe output, which requires tag history. The check uses an arbitrary threshold of 5 tags to detect incomplete clones [setup.py:128]().

### Error Message

When tags are missing, users see [setup.py:137-141]():

```
!!! This repository is missing git tags! Full tag history is required to build Bokeh.
!!!
!!! See https://docs.bokeh.org/en/latest/docs/dev_guide/setup.html#troubleshooting
```

**Sources:** [setup.py:124-141]()

---

## Directory Structure and Constants

The `setup.py` file defines several path constants that map build outputs to package locations [setup.py:37-43]():

| Constant | Value | Purpose |
|----------|-------|---------|
| `ROOT` | Repository root | Base for all paths |
| `SRC_ROOT` | `ROOT / "src"` | Python source root |
| `BUILD_JS` | `ROOT / 'bokehjs' / 'build' / 'js'` | BokehJS build output |
| `BUILD_TSLIB` | `ROOT / 'bokehjs' / 'node_modules' / 'typescript' / 'lib'` | TypeScript type definitions |
| `PKG_STATIC` | `SRC_ROOT / 'bokeh' / 'server' / 'static'` | Package static directory |
| `PKG_JS` | `PKG_STATIC / 'js'` | JavaScript bundle destination |
| `PKG_TSLIB` | `PKG_STATIC / 'lib'` | Type definition destination |

```mermaid
graph LR
    subgraph "Repository Structure"
        Root["/"]
        Bokehjs["bokehjs/"]
        Src["src/"]
    end
    
    subgraph "BokehJS Build"
        BuildDir["bokehjs/build/"]
        BuildJS["bokehjs/build/js/"]
        NodeMods["bokehjs/node_modules/"]
        TsLib["typescript/lib/"]
    end
    
    subgraph "Python Package"
        SrcBokeh["src/bokeh/"]
        ServerDir["server/"]
        StaticDir["static/"]
        JSDir["js/"]
        LibDir["lib/"]
    end
    
    Root --> Bokehjs
    Root --> Src
    Bokehjs --> BuildDir
    BuildDir --> BuildJS
    Bokehjs --> NodeMods
    NodeMods --> TsLib
    
    Src --> SrcBokeh
    SrcBokeh --> ServerDir
    ServerDir --> StaticDir
    StaticDir --> JSDir
    StaticDir --> LibDir
    
    BuildJS -.copy.-> JSDir
    TsLib -.copy.-> LibDir
```

**Sources:** [setup.py:37-43]()

---

## Error Handling and User Feedback

The `setup.py` file implements colorized console output using the `colorama` library when available [setup.py:25-35]():

### Styled Messages

| Function | Effect | Usage |
|----------|--------|-------|
| `bright(text)` | Bold text | Emphasis |
| `dim(text)` | Dimmed text | Timestamps, less important info |
| `red(text)` | Red text | Errors |
| `green(text)` | Green text | Success |
| `yellow(text)` | Yellow text | Warnings, timing info |

### Error Messages

The file defines several formatted error messages [setup.py:142-155]():

- **BUILD_EXEC_FAIL_MSG**: When `node make build` fails to execute
- **BUILD_FAIL_MSG**: When build returns non-zero exit code
- **BUILD_SIZE_FAIL_MSG**: When artifact size calculation fails
- **BOKEHJS_INSTALL_FAIL**: When expected build artifacts are missing

All error messages are output via `die()` function [setup.py:133-135]() which prints the message and exits with status 1.

**Sources:** [setup.py:25-35](), [setup.py:133-155]()

---

## Version Management

While version string computation happens elsewhere (in `bokeh.util.version`), the packaging system interacts with versioning in several ways:

### Version Testing

The test file [tests/unit/bokeh/util/test_version.py:1-81]() validates version string formatting:

```mermaid
graph TB
    VersionStr["__version__ string"]
    
    IsFullRelease["is_full_release()"]
    BaseVersion["base_version()"]
    
    VersionPat["VERSION_PAT regex<br/>^(\d+\.\d+\.\d+)$"]
    BaseHelper["_base_version_helper()"]
    
    VersionStr --> IsFullRelease
    VersionStr --> BaseVersion
    
    IsFullRelease --> VersionPat
    VersionPat -.match.-> FullRelease["Full release:<br/>1.5.0"]
    VersionPat -.no match.-> DevRelease["Dev release:<br/>1.2.3.dev2<br/>1.4.5.rc3"]
    
    BaseVersion --> BaseHelper
    BaseHelper --> StripSuffix["Strip .dev/.rc suffix<br/>Return base version"]
```

### Version String Formats

| Format | Example | Purpose |
|--------|---------|---------|
| Full release | `1.5.0` | Official releases |
| Dev release | `1.2.3.dev2` | Development snapshots |
| Release candidate | `1.4.5.rc3` | Pre-release testing |

The `_base_version_helper()` function strips dev/rc suffixes to get the base version [tests/unit/bokeh/util/test_version.py:66-76]().

**Sources:** [tests/unit/bokeh/util/test_version.py:1-81]()

---

## Build Workflow Examples

### Development Installation

For editable development installations:

```bash
pip install -e .
```

This triggers:
1. `EditableWheel.run()` [setup.py:165-169]()
2. `check_tags()` validates git tags
3. `build_or_install_bokehjs()` with `BOKEHJS_ACTION=build` (default)
4. `build_js()` runs `node make build`
5. `install_js()` copies artifacts to `src/bokeh/server/static/`
6. Standard setuptools editable install

### Wheel Creation

For wheel building (e.g., CI or release):

```bash
pip wheel .
# or
python -m build
```

This triggers:
1. `Build.run()` [setup.py:159-163]()
2. Same flow as editable install
3. Wheel file includes copied JavaScript assets via `MANIFEST.in`

### Source Distribution

For sdist creation:

```bash
python -m build --sdist
```

This triggers:
1. `Sdist.run()` [setup.py:171-175]()
2. Same JavaScript build/install flow
3. `MANIFEST.in` controls included files
4. Tarball contains JavaScript assets for distribution

**Sources:** [setup.py:159-177]()

---

## Integration with CI/CD

The packaging system integrates with the release pipeline (see [Release Process](#6.3)):

```mermaid
graph TB
    ReleaseBuild["release/build.py"]
    
    UpdateVersions["Update BokehJS version<br/>in package.json"]
    BuildJS["Build BokehJS<br/>node make build"]
    BuildPip["Build Python packages<br/>python -m build"]
    
    SetupPy["setup.py Build command"]
    NodeMake["node make build<br/>in bokehjs/"]
    
    Wheel["bokeh-{version}-py3-none-any.whl"]
    Sdist["bokeh-{version}.tar.gz"]
    
    ReleaseBuild --> UpdateVersions
    UpdateVersions --> BuildJS
    BuildJS --> BuildPip
    
    BuildPip --> SetupPy
    SetupPy --> NodeMake
    
    SetupPy --> Wheel
    SetupPy --> Sdist
```

The release build process:
1. Updates version numbers in BokehJS package.json
2. Runs `node make build` to compile BokehJS
3. Runs `python -m build` which invokes custom `setup.py` commands
4. Sets `BOKEHJS_ACTION=install` to use already-built artifacts
5. Produces wheel and sdist with JavaScript included

**Sources:** [setup.py:1-177]()

---

# Page: Extension System

# Extension System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bokehjs/make/main.ts](bokehjs/make/main.ts)
- [bokehjs/make/package.json](bokehjs/make/package.json)
- [bokehjs/make/paths.ts](bokehjs/make/paths.ts)
- [bokehjs/make/task.ts](bokehjs/make/task.ts)
- [bokehjs/make/tasks/_util.ts](bokehjs/make/tasks/_util.ts)
- [bokehjs/make/tasks/clean.ts](bokehjs/make/tasks/clean.ts)
- [bokehjs/make/tasks/compiler.ts](bokehjs/make/tasks/compiler.ts)
- [bokehjs/make/tasks/default.ts](bokehjs/make/tasks/default.ts)
- [bokehjs/make/tasks/examples.ts](bokehjs/make/tasks/examples.ts)
- [bokehjs/make/tasks/index.ts](bokehjs/make/tasks/index.ts)
- [bokehjs/make/tasks/lint.ts](bokehjs/make/tasks/lint.ts)
- [bokehjs/make/tasks/scripts.ts](bokehjs/make/tasks/scripts.ts)
- [bokehjs/make/tasks/styles.ts](bokehjs/make/tasks/styles.ts)
- [bokehjs/make/tasks/test.ts](bokehjs/make/tasks/test.ts)
- [bokehjs/make/tasks/watch.ts](bokehjs/make/tasks/watch.ts)
- [bokehjs/package-lock.json](bokehjs/package-lock.json)
- [bokehjs/package.json](bokehjs/package.json)
- [bokehjs/src/compiler/build.ts](bokehjs/src/compiler/build.ts)
- [bokehjs/src/compiler/compile.ts](bokehjs/src/compiler/compile.ts)
- [bokehjs/src/compiler/compiler.ts](bokehjs/src/compiler/compiler.ts)
- [bokehjs/src/compiler/linker.ts](bokehjs/src/compiler/linker.ts)
- [bokehjs/src/compiler/main.ts](bokehjs/src/compiler/main.ts)
- [bokehjs/src/compiler/package.json](bokehjs/src/compiler/package.json)
- [bokehjs/src/compiler/styles.ts](bokehjs/src/compiler/styles.ts)
- [bokehjs/src/compiler/transforms.ts](bokehjs/src/compiler/transforms.ts)
- [bokehjs/src/compiler/tsconfig.ext.json](bokehjs/src/compiler/tsconfig.ext.json)
- [bokehjs/src/lib/package.json](bokehjs/src/lib/package.json)
- [bokehjs/src/server/package.json](bokehjs/src/server/package.json)
- [bokehjs/test/baselines/linux/Bug__in_issue_#14422__doesn't_allow_to_correctly_export_image_with_Legend_annotation_with_scaling.blf](bokehjs/test/baselines/linux/Bug__in_issue_#14422__doesn't_allow_to_correctly_export_image_with_Legend_annotation_with_scaling.blf)
- [bokehjs/test/baselines/linux/Bug__in_issue_#14422__doesn't_allow_to_correctly_export_image_with_Legend_annotation_with_scaling.png](bokehjs/test/baselines/linux/Bug__in_issue_#14422__doesn't_allow_to_correctly_export_image_with_Legend_annotation_with_scaling.png)
- [bokehjs/test/devtools/baselines.ts](bokehjs/test/devtools/baselines.ts)
- [bokehjs/test/devtools/devtools.ts](bokehjs/test/devtools/devtools.ts)
- [bokehjs/test/devtools/index.js](bokehjs/test/devtools/index.js)
- [bokehjs/test/devtools/server.ts](bokehjs/test/devtools/server.ts)
- [bokehjs/test/devtools/server_home.html](bokehjs/test/devtools/server_home.html)
- [bokehjs/test/framework.ts](bokehjs/test/framework.ts)
- [bokehjs/test/globals.d.ts](bokehjs/test/globals.d.ts)
- [bokehjs/test/package.json](bokehjs/test/package.json)
- [docs/CHANGELOG](docs/CHANGELOG)
- [src/bokeh/_sri/3.6.0.json](src/bokeh/_sri/3.6.0.json)
- [src/bokeh/_sri/3.8.0.json](src/bokeh/_sri/3.8.0.json)

</details>



## Purpose and Scope

The Extension System enables external developers to create custom Bokeh components (models, widgets, glyphs, etc.) that integrate seamlessly with the core library. This system provides command-line tools (`bokeh init` and `bokeh build`) that leverage BokehJS's compiler infrastructure to package extensions as standalone JavaScript bundles.

This page documents the extension creation and build workflow. For information about how Python packaging integrates with BokehJS builds, see [Python Packaging](#5.1). For details on the core BokehJS build system, see [Build System](#2.1).

---

## Extension Lifecycle Overview

The following diagram illustrates the complete lifecycle of a Bokeh extension, from initialization through distribution:

**Extension Lifecycle Flow**

```mermaid
graph TB
    Developer["Developer"]
    
    subgraph "Initialization Phase"
        InitCmd["bokeh init &lt;dir&gt;<br/>(Python CLI)"]
        InitNode["node make/compiler.js init<br/>(Node.js process)"]
        InitFunc["init() function<br/>src/compiler/build.ts"]
        ProjectFiles["Project Files Created:<br/>• bokeh.ext.json<br/>• package.json<br/>• tsconfig.json<br/>• index.ts"]
    end
    
    subgraph "Development Phase"
        WriteCode["Write Extension Code<br/>TypeScript/JavaScript"]
        AddDeps["Add npm Dependencies<br/>(optional)"]
        AddStyles["Add LESS/CSS Styles<br/>(optional)"]
    end
    
    subgraph "Build Phase"
        BuildCmd["bokeh build &lt;dir&gt;<br/>(Python CLI)"]
        BuildNode["node make/compiler.js build<br/>(Node.js process)"]
        BuildFunc["build() function<br/>src/compiler/build.ts"]
        NPMInstall["npm install<br/>(if needed)"]
        CompileProcess["Compilation Pipeline:<br/>1. LESS → CSS<br/>2. TypeScript → JavaScript<br/>3. Module Linking<br/>4. Minification"]
        DistFiles["Distribution Artifacts:<br/>• dist/lib/*.js<br/>• dist/lib/*.d.ts<br/>• dist/extension.js<br/>• dist/extension.min.js"]
    end
    
    subgraph "Distribution Phase"
        Package["Python Package<br/>(includes JS bundle)"]
        Publish["Publish to PyPI/Conda"]
    end
    
    Developer --> InitCmd
    InitCmd --> InitNode
    InitNode --> InitFunc
    InitFunc --> ProjectFiles
    
    ProjectFiles --> WriteCode
    WriteCode --> AddDeps
    AddDeps --> AddStyles
    
    AddStyles --> BuildCmd
    BuildCmd --> BuildNode
    BuildNode --> BuildFunc
    BuildFunc --> NPMInstall
    NPMInstall --> CompileProcess
    CompileProcess --> DistFiles
    
    DistFiles --> Package
    Package --> Publish
```

**Sources:**
- [bokehjs/src/compiler/build.ts:123-224]()
- [bokehjs/src/compiler/build.ts:232-445]()
- [bokehjs/src/compiler/main.ts:57-86]()

---

## Initialization Process

### Command Entry Point

The `bokeh init` command is invoked from Python but delegates to Node.js via the compiler's main entry point:

```mermaid
graph LR
    PythonCLI["Python bokeh CLI<br/>bokeh.command.subcommands.init"]
    NodeProcess["Node.js Process<br/>bokehjs/build/js/compiler.js"]
    MainTS["main() function<br/>src/compiler/main.ts:57-86"]
    InitFunction["init() function<br/>src/compiler/build.ts:123-224"]
    
    PythonCLI -->|spawns| NodeProcess
    NodeProcess -->|calls| MainTS
    MainTS -->|routes to| InitFunction
```

**Sources:**
- [bokehjs/src/compiler/main.ts:1-112]()
- [bokehjs/src/compiler/build.ts:123-224]()

### Project Structure Creation

The `init()` function creates the following files in the target directory:

| File | Purpose | Content |
|------|---------|---------|
| `bokeh.ext.json` | Extension marker | Empty JSON object `{}` |
| `package.json` | npm package definition | Name, version, dependencies including `@bokeh/bokehjs` |
| `tsconfig.json` | TypeScript configuration | Extends `tsconfig.ext.json` with paths configured |
| `index.ts` | Entry point | Initially `export {}` |

**Initialization Logic Flow**

```mermaid
graph TB
    CheckExists["Check if bokeh.ext.json exists"]
    CreateMarker["Create bokeh.ext.json<br/>(empty object)"]
    
    Interactive{"Interactive mode<br/>enabled?"}
    PromptUser["Prompt user for:<br/>• Package name<br/>• Version<br/>• Description"]
    UseDefaults["Use default values:<br/>• name: dirname<br/>• version: 0.0.1<br/>• dependencies: @bokeh/bokehjs"]
    
    WritePkgJSON["Write package.json"]
    WriteTSConfig["Write tsconfig.json<br/>(from tsconfig.ext.json template)"]
    WriteIndex["Write index.ts<br/>(empty export)"]
    
    Complete["Extension initialized"]
    
    CheckExists -->|doesn't exist| CreateMarker
    CheckExists -->|exists| Exit["Exit: Already initialized"]
    
    CreateMarker --> Interactive
    Interactive -->|yes| PromptUser
    Interactive -->|no| UseDefaults
    
    PromptUser --> WritePkgJSON
    UseDefaults --> WritePkgJSON
    
    WritePkgJSON --> WriteTSConfig
    WriteTSConfig --> WriteIndex
    WriteIndex --> Complete
```

**Key Implementation Details:**

The `package.json` template includes the `@bokeh/bokehjs` dependency with version matching the current Bokeh version:

```json
{
  "dependencies": {
    "@bokeh/bokehjs": "^${bokehjs_version}"
  }
}
```

The `tsconfig.json` is generated from a template [bokehjs/src/compiler/tsconfig.ext.json:1-29]() with module resolution paths configured to find BokehJS types:

```json
{
  "compilerOptions": {
    "paths": {
      "@bokehjs/*": ["<bokehjs_dir>/js/lib/*"]
    }
  }
}
```

**Sources:**
- [bokehjs/src/compiler/build.ts:123-224]()
- [bokehjs/src/compiler/tsconfig.ext.json:1-29]()

---

## Build Process

### Build Command Flow

The build process is significantly more complex than initialization, involving dependency management, compilation, linking, and bundling:

**High-Level Build Architecture**

```mermaid
graph TB
    BuildEntry["bokeh build &lt;dir&gt;<br/>(Python CLI)"]
    MainFunction["main() in compiler/main.ts"]
    BuildFunction["build() function<br/>compiler/build.ts:232-445"]
    
    subgraph "Pre-Build Checks"
        CheckMarker["Verify bokeh.ext.json exists"]
        LoadMetadata["Load .bokeh metadata file"]
        CheckVersion["Check Bokeh version"]
    end
    
    subgraph "Dependency Management"
        CheckNPM["needs_install() check<br/>• node_modules exists?<br/>• package.json changed?<br/>• package-lock.json changed?"]
        RunNPM["Run npm install<br/>(if needed or --rebuild)"]
    end
    
    subgraph "Compilation Pipeline"
        CompileStyles["compile_styles()<br/>LESS → CSS"]
        WrapCSS["wrap_css_modules()<br/>Generate *.css.js wrappers"]
        CompileTS["compile_files()<br/>TypeScript → JavaScript<br/>+ AST transformers"]
        LinkModules["Linker.link()<br/>Resolve dependencies<br/>Build dependency graph"]
        AssembleBundle["bundle.assemble()<br/>Generate final bundle"]
    end
    
    subgraph "Output Generation"
        WriteJS["Write dist/lib/*.js"]
        WriteDTS["Write dist/lib/*.d.ts"]
        WriteBundle["Write dist/&lt;name&gt;.js"]
        WriteMinBundle["Write dist/&lt;name&gt;.min.js"]
    end
    
    BuildEntry --> MainFunction
    MainFunction --> BuildFunction
    
    BuildFunction --> CheckMarker
    CheckMarker --> LoadMetadata
    LoadMetadata --> CheckVersion
    
    CheckVersion --> CheckNPM
    CheckNPM --> RunNPM
    
    RunNPM --> CompileStyles
    CompileStyles --> WrapCSS
    WrapCSS --> CompileTS
    CompileTS --> LinkModules
    LinkModules --> AssembleBundle
    
    AssembleBundle --> WriteJS
    WriteJS --> WriteDTS
    WriteDTS --> WriteBundle
    WriteBundle --> WriteMinBundle
```

**Sources:**
- [bokehjs/src/compiler/build.ts:232-445]()
- [bokehjs/src/compiler/styles.ts:20-37]()
- [bokehjs/src/compiler/linker.ts:328-478]()

### Metadata and Caching

The build system maintains a `.bokeh` metadata file to track:
- Last used Bokeh version
- File content hashes (for `package.json`, `package-lock.json`)

This enables incremental builds and automatic detection of when `npm install` is needed:

```mermaid
graph LR
    MetadataFile[".bokeh file<br/>{<br/>  bokeh_version: string<br/>  signatures: {[file]: hash}<br/>}"]
    
    CheckVersion["Compare bokeh_version"]
    CheckSigs["Compare file hashes"]
    
    Rebuild["Force full rebuild"]
    NPMInstall["Run npm install"]
    IncrementalBuild["Use cached artifacts"]
    
    MetadataFile --> CheckVersion
    MetadataFile --> CheckSigs
    
    CheckVersion -->|changed| Rebuild
    CheckSigs -->|package.json changed| NPMInstall
    CheckSigs -->|unchanged| IncrementalBuild
```

**Sources:**
- [bokehjs/src/compiler/build.ts:85-115]()
- [bokehjs/src/compiler/build.ts:249-265]()

### TypeScript Compilation

Extensions use the same TypeScript compilation infrastructure as core BokehJS, but with module resolution configured to find BokehJS types:

**TypeScript Configuration Workflow**

```mermaid
graph TB
    TSConfigUser["User's tsconfig.json<br/>(if exists)"]
    TSConfigTemplate["Template: tsconfig.ext.json"]
    Preconfigure["Preconfigure options:<br/>• paths: @bokehjs/* → bokehjs_dir<br/>• module: CommonJS<br/>• target: ES2020"]
    
    LoadConfig["load_tsconfig() or<br/>parse_tsconfig()"]
    
    subgraph "Compilation"
        Transformers["Apply transformers:<br/>• insert_class_name<br/>• relativize_modules"]
        CompilerHost["compiler_host()<br/>Custom file resolution"]
        Compile["compile_files()<br/>Generate .js and .d.ts"]
    end
    
    TSConfigUser --> LoadConfig
    TSConfigTemplate --> LoadConfig
    Preconfigure --> LoadConfig
    
    LoadConfig --> Transformers
    Transformers --> CompilerHost
    CompilerHost --> Compile
```

Key transformers applied:
- **`insert_class_name`**: Adds static `__name__` property to classes for debugging
- **`relativize_modules`**: Converts absolute imports to relative paths when resolving local modules

**Sources:**
- [bokehjs/src/compiler/build.ts:311-380]()
- [bokehjs/src/compiler/compiler.ts:85-116]()
- [bokehjs/src/compiler/transforms.ts:86-119]()

### Module Linking (Plugin Mode)

Extensions are linked with `plugin: true` mode, which differs from the main BokehJS bundle:

| Setting | Main Bundle | Extension (Plugin) |
|---------|-------------|-------------------|
| Module IDs | Sequential integers (0, 1, 2...) | Hash-based strings (first 10 chars of content hash) |
| Assembly format | Dense array `[mod0, mod1, ...]` | Sparse object `{hash0: mod0, hash1: mod1, ...}` |
| Base bundles | None | Main BokehJS bundle |
| External dependencies | Exported | Delegated to parent |

**Plugin Linking Architecture**

```mermaid
graph TB
    EntryPoint["Entry: dist/lib/index.js"]
    
    subgraph "Linker Configuration"
        LinkerOpts["new Linker({<br/>  entries: [index.js]<br/>  bases: [lib_dir, node_modules]<br/>  excluded: tslib, @bokehjs/*<br/>  plugin: true<br/>  target: ES2020<br/>})"]
    end
    
    subgraph "Resolution & Graph Building"
        ResolveModules["Resolve all modules<br/>• Local: dist/lib/**<br/>• External: node_modules/**<br/>• Excluded: @bokehjs/*"]
        BuildGraph["Build dependency graph<br/>Detect cycles"]
        AssignIDs["Assign module IDs<br/>hash.slice(0, 10)"]
    end
    
    subgraph "Code Generation"
        ApplyTransforms["Apply transforms:<br/>• rewrite_deps (use hash IDs)<br/>• wrap_in_function"]
        Minify["Minify with Terser<br/>(optional)"]
        AssembleBundle["Assemble bundle:<br/>• prelude: plugin_prelude()<br/>• modules: sparse object<br/>• postlude: plugin_postlude()"]
    end
    
    EntryPoint --> LinkerOpts
    LinkerOpts --> ResolveModules
    ResolveModules --> BuildGraph
    BuildGraph --> AssignIDs
    
    AssignIDs --> ApplyTransforms
    ApplyTransforms --> Minify
    Minify --> AssembleBundle
```

The resulting bundle format looks like:

```javascript
(function(modules, entry, aliases, externals) {
  // Plugin prelude code
})({
  "a1b2c3d4e5": function(require, module, exports) { /* module code */ },
  "f6g7h8i9j0": function(require, module, exports) { /* module code */ },
  // ...
}, "a1b2c3d4e5", {"canonical/path": "a1b2c3d4e5"}, {"@bokehjs/models": true})
```

**Sources:**
- [bokehjs/src/compiler/linker.ts:269-318]()
- [bokehjs/src/compiler/linker.ts:328-478]()
- [bokehjs/src/compiler/linker.ts:98-201]()

---

## File Structure and Artifacts

### Input Directory Structure

A typical extension project has the following structure:

```
my_extension/
├── bokeh.ext.json          # Extension marker (empty object)
├── package.json            # npm package definition
├── package-lock.json       # npm lock file (auto-generated)
├── tsconfig.json           # TypeScript config (optional)
├── index.ts                # Entry point
├── src/                    # Additional source files (optional)
│   ├── models.ts
│   └── views.ts
└── styles/                 # Styles (optional)
    └── extension.less
```

### Output Directory Structure

After building, the `dist/` directory contains:

```
dist/
├── lib/                    # Compiled JavaScript
│   ├── index.js
│   ├── index.d.ts
│   ├── models.js
│   ├── models.d.ts
│   └── ...
├── css/                    # Compiled CSS (if styles exist)
│   └── extension.css
├── dts/                    # Internal type declarations
├── my_extension.json       # Linker cache
├── my_extension.js         # Unminified bundle
└── my_extension.min.js     # Minified bundle
```

**File Generation Mapping**

```mermaid
graph LR
    subgraph "Source Files"
        IndexTS["index.ts"]
        ModelsTS["src/models.ts"]
        StyleLESS["styles/extension.less"]
    end
    
    subgraph "Intermediate Files"
        IndexJS["dist/lib/index.js"]
        IndexDTS["dist/lib/index.d.ts"]
        ModelsJS["dist/lib/models.js"]
        ModelsDTS["dist/lib/models.d.ts"]
        StyleCSS["dist/css/extension.css"]
        StyleCSSJS["dist/lib/extension.css.js"]
    end
    
    subgraph "Final Artifacts"
        Bundle["dist/my_extension.js"]
        BundleMin["dist/my_extension.min.js"]
    end
    
    IndexTS -->|TypeScript Compiler| IndexJS
    IndexTS -->|TypeScript Compiler| IndexDTS
    ModelsTS -->|TypeScript Compiler| ModelsJS
    ModelsTS -->|TypeScript Compiler| ModelsDTS
    StyleLESS -->|LESS Compiler| StyleCSS
    StyleCSS -->|wrap_css_modules| StyleCSSJS
    
    IndexJS -->|Linker| Bundle
    ModelsJS -->|Linker| Bundle
    StyleCSSJS -->|Linker| Bundle
    Bundle -->|Terser| BundleMin
```

**Sources:**
- [bokehjs/src/compiler/build.ts:336-353]()
- [bokehjs/src/compiler/styles.ts:39-91]()

---

## External Dependencies

Extensions can declare npm dependencies in `package.json`. The build system:

1. **Includes** dependencies from `node_modules/` in the bundle
2. **Excludes** `tslib` and anything under `@bokehjs/*` (marked as external)
3. **Resolves** modules from both `dist/lib/` and `node_modules/`

This is configured in the `Linker` constructor:

```javascript
new Linker({
  entries: [join(lib_dir, "index.js")],
  bases: [lib_dir, join(base_dir, "node_modules")],
  excluded: (dep) => dep == "tslib" || dep.startsWith("@bokehjs/"),
  plugin: true,
  // ...
})
```

**Dependency Resolution Order**

```mermaid
graph TB
    Import["import {Model} from '@bokehjs/model'<br/>or<br/>import {something} from 'external-lib'"]
    
    CheckLocal["Check dist/lib/ base"]
    CheckNodeModules["Check node_modules/ base"]
    CheckExcluded["Check excluded list"]
    
    LocalResolved["Resolve to dist/lib/path"]
    NodeResolved["Resolve to node_modules/path"]
    External["Mark as external<br/>(delegate to parent bundle)"]
    
    Import --> CheckLocal
    CheckLocal -->|found| LocalResolved
    CheckLocal -->|not found| CheckNodeModules
    
    CheckNodeModules -->|found| CheckExcluded
    CheckExcluded -->|not excluded| NodeResolved
    CheckExcluded -->|excluded| External
    
    CheckNodeModules -->|not found| External
```

**Sources:**
- [bokehjs/src/compiler/build.ts:388-401]()
- [bokehjs/src/compiler/linker.ts:269-318]()
- [bokehjs/src/compiler/linker.ts:320-327]()

---

## Integration with Python

While this page focuses on the JavaScript build process, extensions are ultimately distributed as Python packages. The compiled JavaScript bundles are:

1. **Included** in the Python package (typically in a `_static/` directory)
2. **Registered** with Bokeh's extension mechanism via Python code
3. **Loaded** by the client when the extension's models are used

For details on how Python packaging integrates with these built artifacts, see [Python Packaging](#5.1).

**Sources:**
- [bokehjs/src/compiler/build.ts:232-445]()

---

# Page: CI/CD and Deployment

# CI/CD and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/codeql/codeql-config.yml](.github/codeql/codeql-config.yml)
- [.github/workflows/bokeh-ci.yml](.github/workflows/bokeh-ci.yml)
- [.github/workflows/bokeh-release-build.yml](.github/workflows/bokeh-release-build.yml)
- [.github/workflows/bokeh-release-deploy.yml](.github/workflows/bokeh-release-deploy.yml)
- [.github/workflows/bokehjs-ci.yml](.github/workflows/bokehjs-ci.yml)
- [.github/workflows/bokehjs-test-chromium.yml](.github/workflows/bokehjs-test-chromium.yml)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/composite/build/action.yml](.github/workflows/composite/build/action.yml)
- [.github/workflows/composite/test-setup/action.yml](.github/workflows/composite/test-setup/action.yml)
- [.github/workflows/downstream.yml](.github/workflows/downstream.yml)
- [.github/workflows/lock-threads.yml](.github/workflows/lock-threads.yml)
- [.gitignore](.gitignore)
- [MANIFEST.in](MANIFEST.in)
- [conda/environment-build.yml](conda/environment-build.yml)
- [conda/environment-release-deploy.yml](conda/environment-release-deploy.yml)
- [conda/recipe/meta.yaml](conda/recipe/meta.yaml)
- [examples/basic/scatters/markers.py](examples/basic/scatters/markers.py)
- [release/__main__.py](release/__main__.py)
- [release/action.py](release/action.py)
- [release/build.py](release/build.py)
- [release/checks.py](release/checks.py)
- [release/config.py](release/config.py)
- [release/credentials.py](release/credentials.py)
- [release/deploy.py](release/deploy.py)
- [release/enums.py](release/enums.py)
- [release/git.py](release/git.py)
- [release/logger.py](release/logger.py)
- [release/pipeline.py](release/pipeline.py)
- [release/remote.py](release/remote.py)
- [release/stages.py](release/stages.py)
- [release/system.py](release/system.py)
- [release/ui.py](release/ui.py)
- [scripts/ci/build_conda_package.sh](scripts/ci/build_conda_package.sh)
- [scripts/ci/install_downstream_packages.sh](scripts/ci/install_downstream_packages.sh)
- [scripts/ci/run_downstream_tests.sh](scripts/ci/run_downstream_tests.sh)
- [setup.py](setup.py)
- [src/bokeh/ext.py](src/bokeh/ext.py)
- [src/bokeh/transform.py](src/bokeh/transform.py)
- [tests/unit/bokeh/test_transform.py](tests/unit/bokeh/test_transform.py)
- [tests/unit/bokeh/util/test_version.py](tests/unit/bokeh/util/test_version.py)

</details>



This page provides a comprehensive overview of Bokeh's Continuous Integration (CI), Continuous Deployment (CD), and release processes. It describes the automated workflows used to test, build, and deploy Bokeh to various distribution channels. For information about the build system specifically, see [Build System](#2.1).

## Overview of Bokeh's CI/CD Pipeline

Bokeh uses GitHub Actions for continuous integration and deployment. The CI/CD system runs on every pull request and push to protected branches, executing a comprehensive test suite across multiple platforms and Python versions. The system is organized into distinct workflows for different purposes: testing Python code, testing BokehJS, building packages, and deploying releases.

```mermaid
flowchart TB
    subgraph "Triggers"
        PR["Pull Request"]
        Push["Push to main/branch"]
        Manual["Manual Workflow Dispatch"]
    end

    subgraph "CI Process"
        Build["Build Step"]
        CodeCheck["Codebase Checks"]
        UnitTest["Unit Tests"]
        MinDeps["Minimal Dependencies Tests"]
        Examples["Examples Tests"]
        BokehJS["BokehJS Tests"]
        Docs["Documentation Build"]
    end

    subgraph "Release Process"
        ReleaseBuild["Release Build"]
        ReleaseDeploy["Release Deploy"]
    end

    subgraph "Deployment Targets"
        PyPI["PyPI Package"]
        NPM["NPM Package"]
        Conda["Conda Package"]
        DocSite["Documentation Site"]
    end

    PR --> Build
    Push --> Build
    Manual --> ReleaseBuild

    Build --> CodeCheck
    Build --> UnitTest
    Build --> MinDeps
    Build --> Examples
    Build --> BokehJS
    Build --> Docs

    ReleaseBuild --> ReleaseDeploy

    ReleaseDeploy --> PyPI
    ReleaseDeploy --> NPM
    ReleaseDeploy --> Conda
    ReleaseDeploy --> DocSite
```

Sources: [.github/workflows/bokeh-ci.yml:1-254](), [.github/workflows/bokehjs-ci.yml:1-126](), [.github/workflows/bokeh-release-build.yml:1-72](), [.github/workflows/bokeh-release-deploy.yml:1-64]()

## Testing Infrastructure

Bokeh's testing infrastructure uses multiple test frameworks and tools:

**Python Testing**
- `pytest` for unit and integration tests ([tests/unit/]()), [tests/codebase/]())
- `mypy` for type checking ([.github/workflows/bokeh-ci.yml:62-64]())
- `ruff` for code quality ([tests/codebase/test_code_quality.py:36-48]())
- Selenium with ChromeDriver for browser-based tests

**JavaScript Testing**
- Custom testing framework in `bokehjs/test/` requiring Chrome/Chromium
- Unit tests ([bokehjs/test/unit/]())
- Integration tests with visual regression ([bokehjs/test/integration/]())
- Baseline comparison using `.blf` and `.png` files ([bokehjs/test/baselines/]())

**Test Environments**
The CI uses conda environments defined in [conda/environment-test-*.yml]() files for different Python versions (3.10, 3.11, 3.12, 3.13) and a minimal dependencies environment ([conda/environment-test-minimal-deps.yml]()).

Sources: [docs/bokeh/source/docs/dev_guide/testing.rst:1-493](), [.github/workflows/bokeh-ci.yml:1-254](), [.github/workflows/bokehjs-ci.yml:1-126]()

## GitHub Actions Workflows

### Main CI Workflow (bokeh-ci.yml)

The primary CI workflow runs on pull requests and pushes to `main` or `branch-*` branches. It orchestrates multiple test jobs that run in parallel after a successful build.

```mermaid
flowchart TB
    subgraph "bokeh-ci.yml"
        build["build job<br/>(composite/build/action.yml)"]
        codebase["codebase job<br/>(pytest tests/codebase, mypy)"]
        examples["examples job<br/>(pytest tests/test_examples.py)"]
        unit["unit-test job<br/>(pytest tests/unit)"]
        minimal["minimal-deps job<br/>(environment-test-minimal-deps.yml)"]
        docs["documentation job<br/>(scripts/ci/build_docs.sh)"]
    end

    build --> codebase
    build --> examples
    build --> unit
    build --> minimal
    build --> docs

    subgraph "unit-test matrix"
        os["ubuntu-24.04, macos-latest, windows-latest"]
        py["Python 3.10, 3.11, 3.12, 3.13"]
    end

    unit --- os
    unit --- py
```

**Job Descriptions:**

| Job | Command/Script | Environment File | Description |
|-----|----------------|------------------|-------------|
| build | `composite/build/action.yml` | `environment-build.yml` | Builds wheel and bokehjs packages |
| codebase | `pytest tests/codebase`, `mypy` | `environment-test-3.10.yml` | Runs code quality checks |
| examples | `pytest tests/test_examples.py` | `environment-test-3.10.yml` | Tests examples with headless Chrome |
| unit-test | `pytest tests/unit` | `environment-test-{3.10-3.13}.yml` | Runs unit tests across platforms |
| minimal-deps | `pytest tests/unit` | `environment-test-minimal-deps.yml` | Tests with minimal dependencies |
| documentation | `scripts/ci/build_docs.sh` | `environment-test-3.10.yml` | Builds documentation |

Sources: [.github/workflows/bokeh-ci.yml:1-254](), [.github/workflows/composite/build/action.yml:1-72]()

### BokehJS CI Workflow (bokehjs-ci.yml)

A separate workflow tests the JavaScript components independently across platforms:

```mermaid
flowchart TB
    subgraph "bokehjs-ci.yml"
        direction TB
        checkout["actions/checkout@v4"]
        setup["actions/setup-node@v4<br/>(Node 20.x)"]
        npm_upgrade["npm install --location=global npm"]
        chromium["Install chromium<br/>(Linux only, version 118.0.5993.88)"]
        deps["npm ci --no-progress<br/>(bokehjs/)"]
        build["node make build<br/>(bokehjs/)"]
        test["node make test<br/>(bokehjs/)"]
        lint["node make lint<br/>(bokehjs/)"]
        status["git status check<br/>(bokehjs/test/baselines)"]
    end

    checkout --> setup --> npm_upgrade --> chromium --> deps
    deps --> build --> test
    build --> lint --> status
```

**Key Steps:**
- Runs on `ubuntu-24.04`, `macos-latest`, and `windows-latest`
- Uses Node.js 20.x with globally upgraded npm
- Installs specific Chromium version on Linux ([CHROME_VER: "118.0.5993.88"]())
- Executes `npm ci` to install dependencies from `package-lock.json`
- Builds BokehJS with `node make build`
- Runs tests with `node make test` (Linux only due to platform-specific issues)
- Lints with ESLint via `node make lint`
- Verifies no untracked changes in baselines

Sources: [.github/workflows/bokehjs-ci.yml:1-126]()

### Additional CI Workflows

**CodeQL Security Analysis** ([codeql-analysis.yml]())
- Runs on pushes to `main`, `branch-*`, `future` branches
- Analyzes both JavaScript and Python code for security vulnerabilities
- Uses configuration from [.github/codeql/codeql-config.yml]()

**Downstream Dependency Testing** ([downstream.yml]())
- Runs weekly or on manual dispatch
- Tests compatibility with downstream packages that depend on Bokeh
- Installs and tests packages via [scripts/ci/install_downstream_packages.sh]() and [scripts/ci/run_downstream_tests.sh]()

**Chromium Version Testing** ([bokehjs-test-chromium.yml]())
- Tests BokehJS against different Chromium channels (stable, beta, candidate, edge)
- Runs weekly on Wednesdays before team meetings
- Helps catch compatibility issues with upcoming browser versions

Sources: [.github/workflows/codeql-analysis.yml:1-48](), [.github/workflows/downstream.yml:1-49](), [.github/workflows/bokehjs-test-chromium.yml:1-119]()

## Build Process

The build process is implemented as a composite GitHub Action ([composite/build/action.yml]()) that ensures consistent builds across all workflows.

Build Process Steps (composite/build/action.yml)
```mermaid
flowchart TB
    subgraph "composite/build/action.yml"
        direction TB
        setup["conda-incubator/setup-miniconda@v3<br/>(environment-build.yml)"]
        libmamba["Install libmamba solver<br/>(conda install conda-libmamba-solver)"]
        nodeModules["scripts/ci/install_node_modules.sh<br/>(npm ci in bokehjs/)"]
        buildJS["node make build<br/>(bokehjs/)"]
        buildPip["python -m build .<br/>(BOKEHJS_ACTION=install)"]
        verifyPip["scripts/ci/verify_pip_install_*.sh<br/>(sdist, wheel tests)"]
        buildConda["scripts/ci/build_conda_package.sh<br/>(conda build conda/recipe)"]
        verifyConda["scripts/ci/verify_conda_install.sh"]
        upload["actions/upload-artifact@v4<br/>(wheel-package, bokehjs-package)"]
    end

    setup --> libmamba --> nodeModules --> buildJS --> buildPip
    buildPip --> verifyPip --> buildConda --> verifyConda --> upload
```

**Key Build Scripts:**
- [scripts/ci/install_node_modules.sh]() - Installs npm dependencies
- [scripts/ci/build_conda_package.sh]() - Builds conda package with `conda build`
- [scripts/ci/verify_pip_install_from_sdist.sh]() - Tests pip install from source distribution
- [scripts/ci/verify_pip_install_using_sdist.sh]() - Tests pip install using sdist
- [scripts/ci/verify_pip_install_using_wheel.sh]() - Tests pip install using wheel
- [scripts/ci/verify_conda_install.sh]() - Tests conda install

**Environment Variables:**
- `BOKEHJS_ACTION=install` - Tells `setup.py` to use pre-built BokehJS instead of building

Sources: [.github/workflows/composite/build/action.yml:1-72](), [scripts/ci/build_conda_package.sh:1-10]()

### Test Setup Process

After the build job completes, test jobs use a test-setup composite action to prepare their environment:

Test Setup Steps (composite/test-setup/action.yml)
```mermaid
flowchart TB
    subgraph "composite/test-setup/action.yml"
        direction TB
        miniconda["conda-incubator/setup-miniconda@v3"]
        libmamba["Install libmamba solver"]
        update["conda env update -f environment-test-*.yml"]
        download_wheel["actions/download-artifact@v4<br/>(wheel-package)"]
        install_wheel["pip install dist/bokeh-*.whl"]
        download_js["actions/download-artifact@v4<br/>(bokehjs-package)"]
        symlink["ln -s bokeh-bokehjs-*.tgz bokeh-bokehjs.tgz"]
        npm_upgrade["npm install --location=global npm"]
        node_modules["scripts/ci/install_node_modules.sh<br/>(if source-tree=keep)"]
        delete_src["rm -rf src/bokeh<br/>(if source-tree=delete)"]
    end

    miniconda --> libmamba --> update --> download_wheel --> install_wheel
    install_wheel --> download_js --> symlink --> npm_upgrade --> node_modules
    install_wheel --> download_js --> symlink --> npm_upgrade --> delete_src
```

**Parameters:**
- `test-env` - Specifies which environment file to use (e.g., "3.10", "minimal-deps")
- `source-tree` - Whether to keep or delete source tree ("keep" or "delete")

Sources: [.github/workflows/composite/test-setup/action.yml:1-80]()

### Build Artifacts

| Artifact | Path | Description | Used By |
|----------|------|-------------|---------|
| wheel-package | `dist/bokeh-*-py3-none-any.whl` | Python wheel | Test jobs, PyPI deployment |
| bokehjs-package | `bokehjs/build/dist/bokeh-bokehjs-*.tgz` | npm package | Test jobs, npm deployment |
| docs-html | `docs/bokeh/docs-html.tgz` | Documentation | Documentation deployment |
| bokehjs-report | `bokehjs-report/` | Visual test results | Test review |
| examples-report | `examples-report/` | Examples screenshots | Test review |

Sources: [.github/workflows/composite/build/action.yml:62-71](), [.github/workflows/bokeh-ci.yml:115-253]()

## Build System Integration

Bokeh's build system coordinates Python packaging with BokehJS compilation. The [setup.py]() file includes custom build commands that handle this integration.

**Key Functions:**
- `build_or_install_bokehjs()` ([setup.py:48-89]()) - Main entry point that decides whether to build or install BokehJS
- `build_js()` ([setup.py:91-104]()) - Builds BokehJS using `node make build`
- `install_js()` ([setup.py:106-122]()) - Installs pre-built BokehJS from tarball
- `check_tags()` ([setup.py:159-178]()) - Validates git tags for proper versioning

**Environment Variables:**
- `BOKEHJS_ACTION` - Controls BokehJS handling:
  - `"build"` - Build from source
  - `"install"` - Use pre-built tarball
  - Not set - Auto-detect based on whether running from git or sdist

**Custom setuptools Commands:**
- `Build` class - Extends `build` command to include BokehJS
- `EditableWheel` class - Handles editable installs (`pip install -e .`)
- `Sdist` class - Ensures BokehJS is included in source distributions

Sources: [setup.py:48-178]()

## Release Process

Bokeh's release process uses two manually-triggered workflows: `bokeh-release-build.yml` and `bokeh-release-deploy.yml`. Both workflows include authorization checks to ensure only release managers can trigger them.

### Release Build Workflow (bokeh-release-build.yml)

Release Build Authorization and Execution
```mermaid
flowchart TB
    subgraph "bokeh-release-build.yml"
        direction TB
        trigger["workflow_dispatch<br/>(version input)"]
        auth["tspascoal/get-user-teams-membership@v3<br/>(team: release-manager, GH_TOKEN)"]
        
        auth_check{"isTeamMember?"}
        
        setup["conda-incubator/setup-miniconda@v3<br/>(environment-release-build.yml)"]
        build["python -m release build $BOKEH_VERSION"]
        
        trigger --> auth --> auth_check
        auth_check -->|true| setup --> build
        auth_check -->|false| fail["Exit 1: Not authorized"]
    end
```

**Required Secrets:**
- `GH_TOKEN` - GitHub token for team membership check
- `AWS_SECRET_ACCESS_KEY`, `AWS_ACCESS_KEY_ID` - For uploading build artifacts
- `GOOGLE_API_KEY` - For building documentation with map examples
- `SLACK_TOKEN` - For build notifications

**Environment:**
- Uses [conda/environment-release-build.yml]()
- Runs on `ubuntu-24.04`

Sources: [.github/workflows/bokeh-release-build.yml:1-72]()

### Release Deploy Workflow (bokeh-release-deploy.yml)

Release Deploy Authorization and Execution
```mermaid
flowchart TB
    subgraph "bokeh-release-deploy.yml"
        direction TB
        trigger["workflow_dispatch<br/>(version input)"]
        auth["tspascoal/get-user-teams-membership@v3<br/>(team: release-manager)"]
        
        auth_check{"isTeamMember?"}
        
        setup["conda-incubator/setup-miniconda@v3<br/>(environment-release-deploy.yml)"]
        deploy["python -m release deploy $BOKEH_VERSION"]
        
        targets["PyPI, NPM, Anaconda, Docs Site"]
        
        trigger --> auth --> auth_check
        auth_check -->|true| setup --> deploy --> targets
        auth_check -->|false| fail["Exit 1: Not authorized"]
    end
```

**Required Secrets:**
- `GH_TOKEN` - GitHub token for team membership check
- `ANACONDA_TOKEN` - For uploading to Anaconda.org
- `AWS_SECRET_ACCESS_KEY`, `AWS_ACCESS_KEY_ID` - For uploading to CDN
- `NPM_TOKEN` - For publishing to npm registry
- `PYPI_TOKEN` - For publishing to PyPI
- `SLACK_TOKEN` - For deployment notifications

**Environment:**
- Uses [conda/environment-release-deploy.yml]()
- Runs on `ubuntu-24.04`

Sources: [.github/workflows/bokeh-release-deploy.yml:1-64]()

## Deployment Targets

Bokeh packages are deployed to multiple distribution channels during the release process:

| Target | Package Type | Token/Credential | Source Files |
|--------|-------------|------------------|--------------|
| **PyPI** | Python wheel & sdist | `PYPI_TOKEN` | `dist/bokeh-*.whl`, `dist/bokeh-*.tar.gz` |
| **npm Registry** | JavaScript package | `NPM_TOKEN` | `bokehjs/build/dist/bokeh-bokehjs-*.tgz` |
| **Anaconda.org** | Conda package | `ANACONDA_TOKEN` | Built by `conda build conda/recipe` |
| **CDN** | BokehJS bundles with SRI | AWS credentials | `bokehjs/build/js/*.min.js`, `bokehjs/build/css/*.min.css` |
| **Documentation** | HTML + assets | AWS credentials | `docs/bokeh/docs-html.tgz` |

**CDN Bundle Files:**
- `bokeh-{version}.min.js` - Core BokehJS library
- `bokeh-api-{version}.min.js` - Plotting API
- `bokeh-gl-{version}.min.js` - WebGL rendering
- `bokeh-tables-{version}.min.js` - DataTable widget
- `bokeh-widgets-{version}.min.js` - Interactive widgets
- `bokeh-mathjax-{version}.min.js` - LaTeX support
- Each bundle includes an SRI (Subresource Integrity) hash for security

Sources: [.github/workflows/bokeh-release-deploy.yml:54-63](), [scripts/ci/build_conda_package.sh:1-10]()

## Downstream Testing

The `downstream.yml` workflow runs weekly to test compatibility with packages that depend on Bokeh. This helps catch breaking changes before they affect the ecosystem.

Downstream Testing Workflow
```mermaid
flowchart TB
    subgraph "downstream.yml"
        direction TB
        trigger["workflow_dispatch or<br/>weekly schedule (Wednesday 3pm UTC)"]
        build["build job<br/>(composite/build/action.yml)"]
        setup["test-setup<br/>(environment-downstream.yml)"]
        install["scripts/ci/install_downstream_packages.sh"]
        test["scripts/ci/run_downstream_tests.sh"]
    end
    
    trigger --> build --> setup --> install --> test
    
    subgraph "Tested packages"
        direction LR
        packages["Panel, HoloViews, hvPlot,<br/>GeoViews, Datashader, etc."]
    end
    
    test --> packages
```

**Installation Script** ([scripts/ci/install_downstream_packages.sh]()):
- Installs downstream packages from conda-forge and PyPI
- Uses specific versions or latest releases
- May install from git for development versions

**Test Script** ([scripts/ci/run_downstream_tests.sh]()):
- Runs each package's test suite
- Captures test results and logs
- Reports failures without blocking CI

Sources: [.github/workflows/downstream.yml:1-49]()

## Conda Package Building

Bokeh's conda package is built using a recipe in [conda/recipe/]() that coordinates the Python package with BokehJS bundles.

Conda Package Build Process
```mermaid
flowchart TB
    subgraph "conda build process"
        direction TB
        version["export VERSION from wheel filename"]
        build_cmd["conda build conda/recipe<br/>--no-test --no-anaconda-upload"]
        recipe["meta.yaml uses {{ environ['VERSION'] }}"]
        source["source: path to built wheel"]
        output["conda package in conda-bld/"]
    end
    
    version --> build_cmd --> recipe --> source --> output
```

**Key Points:**
- Version is extracted from the wheel filename: `bokeh-{VERSION}-py3-none-any.whl`
- Recipe uses the pre-built wheel rather than building from source
- BokehJS bundles are included in the wheel
- Conda package is not uploaded during CI (only during release)

Sources: [scripts/ci/build_conda_package.sh:1-10]()

## Versioning

Bokeh's version scheme supports both release and development versions:
- Release versions: `"3.7.0"`, `"3.8.0"`
- Development versions: `"3.6.0.dev3"`, `"3.8.0.dev1"`

Version functions in [src/bokeh/util/version.py]() handle version parsing and validation.

**Packaging Files:**
- [MANIFEST.in]() - Specifies files to include in sdist:
  - BokehJS source code (`bokehjs/src/`, `bokehjs/make/`, etc.)
  - Built BokehJS bundles (`src/bokeh/server/static/js/`, `src/bokeh/server/static/css/`)
  - Templates (`src/bokeh/core/_templates/`, `src/bokeh/server/templates/`)
  - Type stubs (`src/typings/`)

Sources: [MANIFEST.in:1-30]()

## Summary

Bokeh's CI/CD and deployment system provides a robust framework for:

1. Automated testing across multiple platforms and Python versions
2. JavaScript component testing and validation
3. Documentation building and verification
4. Controlled release processes with authorization checks
5. Deployment to multiple distribution channels
6. Downstream dependency testing

This infrastructure enables the Bokeh team to maintain high code quality and reliable release cycles.

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bokehjs/make/main.ts](bokehjs/make/main.ts)
- [bokehjs/make/package.json](bokehjs/make/package.json)
- [bokehjs/make/paths.ts](bokehjs/make/paths.ts)
- [bokehjs/make/task.ts](bokehjs/make/task.ts)
- [bokehjs/make/tasks/_util.ts](bokehjs/make/tasks/_util.ts)
- [bokehjs/make/tasks/clean.ts](bokehjs/make/tasks/clean.ts)
- [bokehjs/make/tasks/compiler.ts](bokehjs/make/tasks/compiler.ts)
- [bokehjs/make/tasks/default.ts](bokehjs/make/tasks/default.ts)
- [bokehjs/make/tasks/examples.ts](bokehjs/make/tasks/examples.ts)
- [bokehjs/make/tasks/index.ts](bokehjs/make/tasks/index.ts)
- [bokehjs/make/tasks/lint.ts](bokehjs/make/tasks/lint.ts)
- [bokehjs/make/tasks/scripts.ts](bokehjs/make/tasks/scripts.ts)
- [bokehjs/make/tasks/styles.ts](bokehjs/make/tasks/styles.ts)
- [bokehjs/make/tasks/test.ts](bokehjs/make/tasks/test.ts)
- [bokehjs/make/tasks/watch.ts](bokehjs/make/tasks/watch.ts)
- [bokehjs/package-lock.json](bokehjs/package-lock.json)
- [bokehjs/package.json](bokehjs/package.json)
- [bokehjs/src/compiler/build.ts](bokehjs/src/compiler/build.ts)
- [bokehjs/src/compiler/compile.ts](bokehjs/src/compiler/compile.ts)
- [bokehjs/src/compiler/compiler.ts](bokehjs/src/compiler/compiler.ts)
- [bokehjs/src/compiler/linker.ts](bokehjs/src/compiler/linker.ts)
- [bokehjs/src/compiler/main.ts](bokehjs/src/compiler/main.ts)
- [bokehjs/src/compiler/package.json](bokehjs/src/compiler/package.json)
- [bokehjs/src/compiler/styles.ts](bokehjs/src/compiler/styles.ts)
- [bokehjs/src/compiler/transforms.ts](bokehjs/src/compiler/transforms.ts)
- [bokehjs/src/compiler/tsconfig.ext.json](bokehjs/src/compiler/tsconfig.ext.json)
- [bokehjs/src/less/icons.less](bokehjs/src/less/icons.less)
- [bokehjs/src/less/icons/open.svg](bokehjs/src/less/icons/open.svg)
- [bokehjs/src/lib/core/enums.ts](bokehjs/src/lib/core/enums.ts)
- [bokehjs/src/lib/core/hittest.ts](bokehjs/src/lib/core/hittest.ts)
- [bokehjs/src/lib/models/glyphs/block.ts](bokehjs/src/lib/models/glyphs/block.ts)
- [bokehjs/src/lib/models/glyphs/index.ts](bokehjs/src/lib/models/glyphs/index.ts)
- [bokehjs/src/lib/models/glyphs/step.ts](bokehjs/src/lib/models/glyphs/step.ts)
- [bokehjs/src/lib/models/glyphs/webgl/step.ts](bokehjs/src/lib/models/glyphs/webgl/step.ts)
- [bokehjs/src/lib/models/tools/actions/action_tool.ts](bokehjs/src/lib/models/tools/actions/action_tool.ts)
- [bokehjs/src/lib/models/tools/actions/save_tool.ts](bokehjs/src/lib/models/tools/actions/save_tool.ts)
- [bokehjs/src/lib/package.json](bokehjs/src/lib/package.json)
- [bokehjs/src/server/package.json](bokehjs/src/server/package.json)
- [bokehjs/test/baselines/linux/Bug__in_issue_#12412__displays_canvas_step_glyph_with_incorrect_alpha.blf](bokehjs/test/baselines/linux/Bug__in_issue_#12412__displays_canvas_step_glyph_with_incorrect_alpha.blf)
- [bokehjs/test/baselines/linux/Bug__in_issue_#12412__displays_canvas_step_glyph_with_incorrect_alpha.png](bokehjs/test/baselines/linux/Bug__in_issue_#12412__displays_canvas_step_glyph_with_incorrect_alpha.png)
- [bokehjs/test/baselines/linux/Bug__in_issue_#12430__doesn't_correctly_show_selected_indices_of_Step_glyph.blf](bokehjs/test/baselines/linux/Bug__in_issue_#12430__doesn't_correctly_show_selected_indices_of_Step_glyph.blf)
- [bokehjs/test/baselines/linux/Bug__in_issue_#12430__doesn't_correctly_show_selected_indices_of_Step_glyph.png](bokehjs/test/baselines/linux/Bug__in_issue_#12430__doesn't_correctly_show_selected_indices_of_Step_glyph.png)
- [bokehjs/test/baselines/linux/Bug__in_issue_#14422__doesn't_allow_to_correctly_export_image_with_Legend_annotation_with_scaling.blf](bokehjs/test/baselines/linux/Bug__in_issue_#14422__doesn't_allow_to_correctly_export_image_with_Legend_annotation_with_scaling.blf)
- [bokehjs/test/baselines/linux/Bug__in_issue_#14422__doesn't_allow_to_correctly_export_image_with_Legend_annotation_with_scaling.png](bokehjs/test/baselines/linux/Bug__in_issue_#14422__doesn't_allow_to_correctly_export_image_with_Legend_annotation_with_scaling.png)
- [bokehjs/test/baselines/linux/Bug__in_issue_#14750__doesn't_allow_to_render_Block_glyph_with_reversed_axes.blf](bokehjs/test/baselines/linux/Bug__in_issue_#14750__doesn't_allow_to_render_Block_glyph_with_reversed_axes.blf)
- [bokehjs/test/baselines/linux/Bug__in_issue_#14750__doesn't_allow_to_render_Block_glyph_with_reversed_axes.png](bokehjs/test/baselines/linux/Bug__in_issue_#14750__doesn't_allow_to_render_Block_glyph_with_reversed_axes.png)
- [bokehjs/test/baselines/linux/Glyph_models__should_support_Step.png](bokehjs/test/baselines/linux/Glyph_models__should_support_Step.png)
- [bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_NaN.png](bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_NaN.png)
- [bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_pad_after.blf](bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_pad_after.blf)
- [bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_pad_after.png](bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_pad_after.png)
- [bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_pad_before.blf](bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_pad_before.blf)
- [bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_pad_before.png](bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_pad_before.png)
- [bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_pad_before_and_pad_after.blf](bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_pad_before_and_pad_after.blf)
- [bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_pad_before_and_pad_after.png](bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_pad_before_and_pad_after.png)
- [bokehjs/test/baselines/linux/Icons__should_support_all_icons_defined_in_less_icons.less.png](bokehjs/test/baselines/linux/Icons__should_support_all_icons_defined_in_less_icons.less.png)
- [bokehjs/test/baselines/linux/Tools__should_support_SaveTool's_setup_menu.png](bokehjs/test/baselines/linux/Tools__should_support_SaveTool's_setup_menu.png)
- [bokehjs/test/devtools/baselines.ts](bokehjs/test/devtools/baselines.ts)
- [bokehjs/test/devtools/devtools.ts](bokehjs/test/devtools/devtools.ts)
- [bokehjs/test/devtools/index.js](bokehjs/test/devtools/index.js)
- [bokehjs/test/devtools/server.ts](bokehjs/test/devtools/server.ts)
- [bokehjs/test/devtools/server_home.html](bokehjs/test/devtools/server_home.html)
- [bokehjs/test/framework.ts](bokehjs/test/framework.ts)
- [bokehjs/test/globals.d.ts](bokehjs/test/globals.d.ts)
- [bokehjs/test/integration/glyphs/glyphs.ts](bokehjs/test/integration/glyphs/glyphs.ts)
- [bokehjs/test/package.json](bokehjs/test/package.json)
- [bokehjs/test/unit/core/enums.ts](bokehjs/test/unit/core/enums.ts)
- [bokehjs/test/unit/core/hittest.ts](bokehjs/test/unit/core/hittest.ts)
- [docs/CHANGELOG](docs/CHANGELOG)
- [docs/bokeh/source/_images/examples/server/app/population.png](docs/bokeh/source/_images/examples/server/app/population.png)
- [docs/bokeh/source/_images/examples/server/app/population@2x.png](docs/bokeh/source/_images/examples/server/app/population@2x.png)
- [docs/bokeh/source/_templates/sections/footer.html](docs/bokeh/source/_templates/sections/footer.html)
- [docs/bokeh/source/docs/dev_guide/bokehjs.rst](docs/bokeh/source/docs/dev_guide/bokehjs.rst)
- [docs/bokeh/source/docs/dev_guide/documentation.rst](docs/bokeh/source/docs/dev_guide/documentation.rst)
- [docs/bokeh/source/docs/dev_guide/python.rst](docs/bokeh/source/docs/dev_guide/python.rst)
- [docs/bokeh/source/docs/dev_guide/setup.rst](docs/bokeh/source/docs/dev_guide/setup.rst)
- [docs/bokeh/source/docs/dev_guide/testing.rst](docs/bokeh/source/docs/dev_guide/testing.rst)
- [docs/bokeh/source/docs/dev_guide/writing_tests.rst](docs/bokeh/source/docs/dev_guide/writing_tests.rst)
- [docs/bokeh/source/docs/first_steps/first_steps_7.rst](docs/bokeh/source/docs/first_steps/first_steps_7.rst)
- [docs/bokeh/source/docs/gallery.json](docs/bokeh/source/docs/gallery.json)
- [docs/bokeh/source/docs/gallery.rst](docs/bokeh/source/docs/gallery.rst)
- [docs/bokeh/source/docs/reference/models/glyphs/ngon.rst](docs/bokeh/source/docs/reference/models/glyphs/ngon.rst)
- [docs/bokeh/source/docs/releases/3.9.0.rst](docs/bokeh/source/docs/releases/3.9.0.rst)
- [docs/bokeh/source/docs/user_guide/advanced/compat.rst](docs/bokeh/source/docs/user_guide/advanced/compat.rst)
- [docs/bokeh/source/docs/user_guide/basic/areas.rst](docs/bokeh/source/docs/user_guide/basic/areas.rst)
- [docs/bokeh/source/docs/user_guide/output/export.rst](docs/bokeh/source/docs/user_guide/output/export.rst)
- [docs/bokeh/source/docs/user_guide/output/jupyter.rst](docs/bokeh/source/docs/user_guide/output/jupyter.rst)
- [examples/output/jupyter/ipywidgets/README.md](examples/output/jupyter/ipywidgets/README.md)
- [examples/plotting/customjs_expr.py](examples/plotting/customjs_expr.py)
- [examples/plotting/filtering.py](examples/plotting/filtering.py)
- [examples/server/app/README.md](examples/server/app/README.md)
- [src/bokeh/_sri/3.6.0.json](src/bokeh/_sri/3.6.0.json)
- [src/bokeh/_sri/3.8.0.json](src/bokeh/_sri/3.8.0.json)
- [src/bokeh/core/enums.py](src/bokeh/core/enums.py)
- [src/bokeh/document/__init__.py](src/bokeh/document/__init__.py)
- [src/bokeh/models/glyphs.py](src/bokeh/models/glyphs.py)
- [src/bokeh/models/tools.py](src/bokeh/models/tools.py)
- [src/bokeh/plotting/__init__.py](src/bokeh/plotting/__init__.py)
- [src/bokeh/plotting/glyph_api.py](src/bokeh/plotting/glyph_api.py)
- [src/bokeh/sampledata/__init__.py](src/bokeh/sampledata/__init__.py)
- [src/bokeh/server/views/app_index.html](src/bokeh/server/views/app_index.html)
- [tests/baselines/defaults.json5](tests/baselines/defaults.json5)
- [tests/codebase/test_code_quality.py](tests/codebase/test_code_quality.py)
- [tests/codebase/test_no_request_host.py](tests/codebase/test_no_request_host.py)
- [tests/unit/bokeh/core/test_enums.py](tests/unit/bokeh/core/test_enums.py)
- [tests/unit/bokeh/models/test_glyphs.py](tests/unit/bokeh/models/test_glyphs.py)

</details>



## Purpose and Scope

This document describes Bokeh's comprehensive testing infrastructure, which validates both Python and JavaScript components through multiple testing strategies. The infrastructure includes codebase quality checks, unit tests, integration tests, and defaults synchronization tests that ensure Python and JavaScript model definitions remain consistent.

For information about continuous integration workflows and deployment pipelines, see [GitHub Actions](#6.2) and [Release Process](#6.3). For BokehJS-specific testing details within the build system context, see [BokehJS Testing Infrastructure](#2.5).

## Test Type Categories

Bokeh's testing system is organized into four primary categories, each serving a distinct validation purpose:

```mermaid
graph TB
    subgraph "Test Categories"
        Codebase["Codebase Tests<br/>(code quality)"]
        Unit["Unit Tests<br/>(logic validation)"]
        Defaults["Defaults Tests<br/>(Python/JS sync)"]
        Integration["Integration Tests<br/>(visual regression)"]
    end
    
    subgraph "Execution Environment"
        Node["Node.js<br/>(codebase + unit)"]
        Headless["Headless Chrome<br/>(defaults + integration)"]
        DevServer["DevTools Server<br/>(test page serving)"]
    end
    
    subgraph "Test Runners"
        Pytest["pytest<br/>(Python tests)"]
        MakeTasks["node make test:*<br/>(TypeScript tests)"]
    end
    
    Codebase --> Node
    Unit --> Node
    Defaults --> Headless
    Integration --> Headless
    
    Headless --> DevServer
    
    Pytest --> Codebase
    MakeTasks --> Unit
    MakeTasks --> Defaults
    MakeTasks --> Integration
    
    style Defaults fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Integration fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:**
- [bokehjs/make/tasks/test.ts:42-48]()
- [bokehjs/make/tasks/test.ts:351-396]()

### Codebase Tests

Codebase tests validate code quality, style consistency, and static analysis. These tests run without requiring a browser:

| Tool | Purpose | File Types |
|------|---------|-----------|
| **Ruff** | Python linting and formatting | `.py` |
| **isort** | Python import organization | `.py` |
| **ESLint** | TypeScript/JavaScript linting | `.ts`, `.tsx` |
| **mypy** | Python type checking | `.py` |

The codebase test task compiles TypeScript configuration and executes validation:

- **Task**: `test:codebase`
- **Compile step**: [bokehjs/make/tasks/test.ts:42-44]()
- **Execution**: [bokehjs/make/tasks/test.ts:46-48]()

**Sources:**
- [bokehjs/make/tasks/test.ts:42-48]()
- [tests/codebase/test_code_quality.py]()

### Unit Tests

Unit tests validate individual components and functions in isolation. They test TypeScript/JavaScript logic and Python model behavior:

- **TypeScript Tests**: Located in `bokehjs/test/unit/`
- **Python Tests**: Located in `tests/unit/`
- **Auto-indexing**: Test files are automatically discovered and imported via [bokehjs/make/tasks/test.ts:288-314]()
- **Bundling**: Tests are compiled and bundled for browser execution via [bokehjs/make/tasks/test.ts:317-349]()

**Sources:**
- [bokehjs/make/tasks/test.ts:351-357]()
- [bokehjs/test/framework.ts:1-50]()

### Defaults Tests

Defaults tests ensure Python and JavaScript model definitions remain synchronized. This is critical because Bokeh's architecture requires exact matching of property types and default values between Python (`HasProps`) and JavaScript (`HasProps`):

```mermaid
graph LR
    subgraph "Python Models"
        PyModel["bokeh.model.Model"]
        PyProps["core.properties"]
        PyDefaults["Default Values"]
    end
    
    subgraph "JavaScript Models"
        JSModel["@bokehjs/models"]
        JSProps["core/properties"]
        JSDefaults["Default Values"]
    end
    
    subgraph "Validation"
        BaselineFile["tests/baselines/<br/>defaults.json5"]
        DefaultsTest["test:defaults"]
    end
    
    PyDefaults --> BaselineFile
    JSDefaults --> BaselineFile
    BaselineFile --> DefaultsTest
    
    DefaultsTest -->|"validates"| PyDefaults
    DefaultsTest -->|"validates"| JSDefaults
    
    style BaselineFile fill:#f9f9f9,stroke:#333,stroke-width:2px
    style DefaultsTest fill:#f9f9f9,stroke:#333,stroke-width:2px
```

The canonical baseline is stored at [tests/baselines/defaults.json5]() with entries like:

```json5
{
  Model: {
    name: null,
    tags: [],
    js_event_callbacks: {type: "map"},
    // ...
  },
  // ... hundreds of model definitions
}
```

**Sources:**
- [tests/baselines/defaults.json5:1-100]()
- [bokehjs/make/tasks/test.ts:375-392]()

### Integration Tests

Integration tests validate complete visual rendering and interactions. They generate screenshots compared against reference baselines stored in Git:

- **Test Location**: `bokehjs/test/integration/`
- **Baseline Storage**: `tests/baselines/<platform>/`
- **Platforms**: `linux`, `macos`, `windows`
- **Formats**: `.blf` (serialized state), `.png` (screenshots)

**Sources:**
- [bokehjs/make/tasks/test.ts:359-373]()
- [bokehjs/test/integration/glyphs/glyphs.ts:1-50]()

## Test Orchestration

### Task System

The test execution is orchestrated through a custom task system defined in the `make` directory:

```mermaid
graph TB
    subgraph "Test Entry Points"
        TestCmd["node make test"]
        TestUnit["node make test:unit"]
        TestIntegration["node make test:integration"]
        TestDefaults["node make test:defaults"]
        TestCodebase["node make test:codebase"]
    end
    
    subgraph "Compilation Tasks"
        CompileUnit["test:compile:unit"]
        CompileIntegration["test:compile:integration"]
        CompileDefaults["test:defaults:compile"]
        CompileCodebase["test:codebase:compile"]
    end
    
    subgraph "Build Tasks"
        BuildUnit["test:build:unit<br/>(bundles unit tests)"]
        BuildIntegration["test:build:integration<br/>(bundles integration tests)"]
        BuildDefaults["test:build:defaults<br/>(bundles defaults tests)"]
    end
    
    subgraph "Infrastructure Tasks"
        StartHeadless["test:start:headless<br/>(port 9222)"]
        StartServer["test:start:server<br/>(port 5777)"]
    end
    
    TestUnit --> CompileUnit
    CompileUnit --> BuildUnit
    BuildUnit --> StartHeadless
    BuildUnit --> StartServer
    
    TestIntegration --> CompileIntegration
    CompileIntegration --> BuildIntegration
    BuildIntegration --> StartHeadless
    
    TestDefaults --> CompileDefaults
    CompileDefaults --> BuildDefaults
    BuildDefaults --> StartHeadless
    
    TestCodebase --> CompileCodebase
    
    style StartHeadless fill:#f9f9f9,stroke:#333,stroke-width:2px
    style StartServer fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Key Task Definitions:**

| Task | Description | File Reference |
|------|-------------|----------------|
| `test:start:headless` | Launches headless Chrome on port 9222 | [bokehjs/make/tasks/test.ts:261-269]() |
| `test:start:server` | Launches DevTools server on port 5777 | [bokehjs/make/tasks/test.ts:271-278]() |
| `test:start` | Starts both headless and server | [bokehjs/make/tasks/test.ts:280-282]() |
| `test:build:unit` | Compiles and bundles unit tests | [bokehjs/make/tasks/test.ts:352]() |
| `test:build:integration` | Compiles and bundles integration tests | [bokehjs/make/tasks/test.ts:360]() |
| `test:build:defaults` | Compiles and bundles defaults tests | [bokehjs/make/tasks/test.ts:384-387]() |

**Sources:**
- [bokehjs/make/tasks/test.ts:261-282]()
- [bokehjs/make/tasks/test.ts:351-394]()

### Test Compilation and Bundling

Tests follow a compile-then-bundle workflow:

```mermaid
graph LR
    subgraph "Source Files"
        TestTS["test/**/*.ts<br/>(TypeScript tests)"]
        IndexTS["test/*/index.ts<br/>(auto-generated)"]
    end
    
    subgraph "Compilation"
        TSC["compile_typescript()<br/>(tsconfig.json)"]
        BuildJS["build/test/**/*.js<br/>(compiled JS)"]
    end
    
    subgraph "Bundling"
        Linker["Linker<br/>(module resolution)"]
        Bundle["build/test/*.js<br/>(test bundles)"]
    end
    
    TestTS --> IndexTS
    IndexTS --> TSC
    TSC --> BuildJS
    BuildJS --> Linker
    Linker --> Bundle
    
    style Linker fill:#f9f9f9,stroke:#333,stroke-width:2px
```

The compilation step uses [bokehjs/make/tasks/test.ts:284-315]() with auto-indexing that:
1. Scans all `.ts` files in the test directory
2. Generates import statements for non-private files
3. Creates a synthetic `index.ts` entry point

The bundling step [bokehjs/make/tasks/test.ts:317-349]() uses the `Linker` class to:
1. Resolve module dependencies
2. Apply transforms (same as production builds)
3. Generate a single executable bundle with preludes

**Sources:**
- [bokehjs/make/tasks/test.ts:284-349]()
- [bokehjs/src/compiler/linker.ts:1-50]()

## Headless Chrome and DevTools Protocol

### Browser Configuration

The test infrastructure uses headless Chrome controlled via the Chrome DevTools Protocol (CDP). The browser is launched with specific flags to ensure consistent rendering across platforms:

```mermaid
graph TB
    subgraph "Headless Chrome Launch"
        FindChrome["chrome()<br/>Find chromium executable"]
        LaunchArgs["Launch Arguments"]
        SpawnProc["spawn(exec, args)"]
    end
    
    subgraph "Launch Arguments"
        Headless["--headless=new"]
        UserData["--user-data-dir=/tmp/..."]
        RemoteDebug["--remote-debugging-port=9222"]
        FontHinting["--font-render-hinting=none"]
        DisableSubpixel["--disable-font-subpixel-positioning"]
        ColorProfile["--force-color-profile=srgb"]
        ScaleFactor["--force-device-scale-factor=1"]
        NoSandbox["--no-sandbox<br/>(Docker only)"]
    end
    
    FindChrome --> LaunchArgs
    LaunchArgs --> Headless
    LaunchArgs --> UserData
    LaunchArgs --> RemoteDebug
    LaunchArgs --> FontHinting
    LaunchArgs --> DisableSubpixel
    LaunchArgs --> ColorProfile
    LaunchArgs --> ScaleFactor
    LaunchArgs --> NoSandbox
    LaunchArgs --> SpawnProc
    
    style FontHinting fill:#f9f9f9,stroke:#333,stroke-width:2px
    style DisableSubpixel fill:#f9f9f9,stroke:#333,stroke-width:2px
    style ColorProfile fill:#f9f9f9,stroke:#333,stroke-width:2px
    style ScaleFactor fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Chromium Version Tracking:**

The supported Chromium version is declared at [bokehjs/make/tasks/test.ts:79]():

```typescript
const supported_chromium_revision = "r3265" // 141.0.7390.54
```

This must be kept in sync with:
- [bokehjs/test/devtools/devtools.ts]() (same constant)
- `.github/workflows/bokehjs-ci.yml` (CI environment)
- `.github/workflows/bokeh-ci.yml` (CI environment)

**Executable Resolution:**

The `chrome()` function [bokehjs/make/tasks/test.ts:81-101]() searches for Chromium in this order:
1. `BOKEH_CHROME` environment variable
2. `chromium_r3265` (versioned)
3. `chromium`, `chromium-browser`
4. `chrome`, `google-chrome`, `Google Chrome for Testing`

**Sources:**
- [bokehjs/make/tasks/test.ts:72-155]()
- [bokehjs/test/devtools/devtools.ts:76-82]()

### DevTools Protocol Architecture

The test infrastructure communicates with Chrome via the DevTools Protocol:

```mermaid
graph TB
    subgraph "Test Process"
        DevToolsClient["devtools.ts<br/>CDP Client"]
        TestRunner["Test Execution Logic"]
        Baseline["Baseline Comparison"]
    end
    
    subgraph "Chrome DevTools Protocol"
        CDPPort["localhost:9222"]
        CDPEndpoints["CDP Domains"]
        Runtime["Runtime Domain<br/>(JS evaluation)"]
        Page["Page Domain<br/>(navigation)"]
        Network["Network Domain<br/>(cache control)"]
        Emulation["Emulation Domain<br/>(device metrics)"]
        Browser["Browser Domain<br/>(permissions)"]
        DOM["DOM Domain<br/>(tree access)"]
    end
    
    subgraph "Headless Chrome"
        ChromeInstance["Chrome Instance"]
        V8["V8 JavaScript Engine"]
        RenderEngine["Blink Rendering Engine"]
    end
    
    DevToolsClient -->|"CDP messages"| CDPPort
    CDPPort --> CDPEndpoints
    CDPEndpoints --> Runtime
    CDPEndpoints --> Page
    CDPEndpoints --> Network
    CDPEndpoints --> Emulation
    CDPEndpoints --> Browser
    CDPEndpoints --> DOM
    
    Runtime --> V8
    Page --> RenderEngine
    Network --> RenderEngine
    Emulation --> RenderEngine
    
    V8 --> ChromeInstance
    RenderEngine --> ChromeInstance
    
    TestRunner --> DevToolsClient
    Baseline --> DevToolsClient
    
    style CDPPort fill:#f9f9f9,stroke:#333,stroke-width:2px
    style DevToolsClient fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Key CDP Operations:**

| Domain | Method | Purpose | Code Reference |
|--------|--------|---------|----------------|
| **Runtime** | `evaluate()` | Execute JavaScript, check readiness | [bokehjs/test/devtools/devtools.ts:207-220]() |
| **Page** | `navigate()`, `loadEventFired()` | Load test pages | [bokehjs/test/devtools/devtools.ts:232-271]() |
| **Network** | `setCacheDisabled()` | Disable caching | [bokehjs/test/devtools/devtools.ts:228-229]() |
| **Emulation** | `setDeviceMetricsOverride()` | Set DPR, scale | [bokehjs/test/devtools/devtools.ts:240-247]() |
| **Browser** | `grantPermissions()` | Allow clipboard | [bokehjs/test/devtools/devtools.ts:253-255]() |
| **DOM** | `enable()` | Access DOM tree | [bokehjs/test/devtools/devtools.ts:234]() |

**Connection Establishment:**

[bokehjs/test/devtools/devtools.ts:136-138]():
```typescript
client = await CDP({port, host})
const {Emulation, Network, Browser, Page, DOM, Runtime, Log, Performance} = client
```

**Sources:**
- [bokehjs/test/devtools/devtools.ts:133-238]()
- [bokehjs/make/tasks/test.ts:109-155]()

### DevTools Server

A custom Express server serves test pages and assets:

```mermaid
graph TB
    subgraph "Server Routes"
        Root["/  <br/>(home page)"]
        UnitRoute["/unit<br/>(unit tests)"]
        IntegrationRoute["/integration<br/>(integration tests)"]
        DefaultsRoute["/defaults<br/>(defaults tests)"]
        ReportRoute["/integration/report<br/>(test report viewer)"]
        MetricsRoute["/integration/metrics<br/>(performance data)"]
        ExamplesRoute["/examples<br/>(example gallery)"]
    end
    
    subgraph "Static Assets"
        StaticJS["/static → build/"]
        StaticAssets["/assets → test/assets/"]
        StaticCases["/cases → tests/baselines/cross/"]
    end
    
    subgraph "Template Rendering"
        Nunjucks["Nunjucks Template Engine"]
        TestHTML["test/devtools/test.html"]
        ReportHTML["test/devtools/report.html"]
        MetricsHTML["test/devtools/metrics.html"]
    end
    
    Express["Express Server<br/>(port 5777)"]
    
    Root --> Express
    UnitRoute --> Express
    IntegrationRoute --> Express
    DefaultsRoute --> Express
    ReportRoute --> Express
    MetricsRoute --> Express
    ExamplesRoute --> Express
    
    Express --> StaticJS
    Express --> StaticAssets
    Express --> StaticCases
    
    UnitRoute --> Nunjucks
    IntegrationRoute --> Nunjucks
    DefaultsRoute --> Nunjucks
    Nunjucks --> TestHTML
    ReportRoute --> Nunjucks
    Nunjucks --> ReportHTML
    MetricsRoute --> Nunjucks
    Nunjucks --> MetricsHTML
    
    style Express fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Server Initialization:**

[bokehjs/test/devtools/server.ts:12-23]():
```typescript
const app = express()
nunjucks.configure(".", {
  autoescape: true,
  express: app,
  noCache: true,
})
app.use(cors())
app.use("/static", express.static("build/"))
app.use("/assets", express.static("test/assets/"))
```

**Test Page Rendering:**

The `test()` function [bokehjs/test/devtools/server.ts:29-36]() creates route handlers that render test pages with appropriate test bundles:

```typescript
app.get("/unit", test("unit.js", "Unit Tests")())
app.get("/integration", test("integration.js", "Integration Tests")())
app.get("/defaults", test("defaults.js", "Defaults Tests")())
```

**Sources:**
- [bokehjs/test/devtools/server.ts:1-125]()
- [bokehjs/make/tasks/test.ts:157-182]()

## Visual Regression Testing

### Baseline System Architecture

Visual regression testing compares rendered output against stored reference baselines:

```mermaid
graph TB
    subgraph "Test Execution"
        RunTest["Execute Integration Test"]
        Render["Render Plot in Chrome"]
        CaptureState["Serialize Model State"]
        CaptureScreen["Capture Screenshot via CDP"]
    end
    
    subgraph "Baseline Storage"
        BLF["baseline_name.blf<br/>(serialized state JSON)"]
        PNG["baseline_name.png<br/>(reference screenshot)"]
        Platform["tests/baselines/<platform>/"]
    end
    
    subgraph "Comparison"
        LoadExisting["load_baselines()"]
        DiffState["diff_baseline()<br/>(compare state)"]
        DiffImage["diff_image()<br/>(compare pixels)"]
        Report["Generate Report<br/>(report.json)"]
    end
    
    subgraph "Result"
        Pass["Test Pass"]
        Fail["Test Fail<br/>(show diff)"]
        Update["Save New Baseline<br/>(if --ref HEAD)"]
    end
    
    RunTest --> Render
    Render --> CaptureState
    Render --> CaptureScreen
    
    CaptureState -->|"compare"| LoadExisting
    CaptureScreen -->|"compare"| LoadExisting
    
    LoadExisting --> BLF
    LoadExisting --> PNG
    BLF --> Platform
    PNG --> Platform
    
    DiffState --> Pass
    DiffState --> Fail
    DiffImage --> Pass
    DiffImage --> Fail
    
    CaptureState --> DiffState
    CaptureScreen --> DiffImage
    
    Fail --> Report
    Pass --> Report
    
    Update --> BLF
    Update --> PNG
    
    style BLF fill:#f9f9f9,stroke:#333,stroke-width:2px
    style PNG fill:#f9f9f9,stroke:#333,stroke-width:2px
    style DiffImage fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Baseline File Naming:**

Test descriptions are encoded into baseline filenames [bokehjs/test/devtools/devtools.ts:120-122]():
```typescript
function encode(s: string): string {
  return s.replace(/[ \/\[\]:]/g, "_")
}
```

For example, a test `"Glyph models / should support Circle"` becomes:
- `tests/baselines/linux/Glyph_models__should_support_Circle.blf`
- `tests/baselines/linux/Glyph_models__should_support_Circle.png`

**Sources:**
- [bokehjs/test/devtools/devtools.ts:393-415]()
- [bokehjs/test/devtools/baselines.ts]()

### Baseline Loading and Comparison

**Loading Process:**

The `load_baselines()` function [bokehjs/test/devtools/baselines.ts]() loads reference baselines from Git:

1. Check if baseline files exist locally
2. If `--ref` argument provided, load from that Git revision
3. Parse `.blf` (JSON5 serialized state)
4. Load `.png` (binary image data)

**State Comparison:**

The `diff_baseline()` function compares serialized model states:

```typescript
export function diff_baseline(baseline: string, state: State): string | null {
  const baseline_state = JSON5.parse(baseline)
  // Deep comparison of model properties, collections, arrays
  // Returns diff string if mismatch, null if identical
}
```

**Image Comparison:**

The `diff_image()` function performs pixel-by-pixel comparison:

```typescript
export function diff_image(ref: Buffer, img: Buffer, threshold?: number): ImageDiff {
  // Parse PNG buffers
  // Compare pixel RGBA values
  // Generate diff image highlighting changes
  // Return {pixels, diff_pixels, diff_image}
}
```

**Platform-Specific Baselines:**

Different operating systems produce slightly different rendering output, requiring platform-specific baselines:

| Platform | Directory | Notes |
|----------|-----------|-------|
| **linux** | `tests/baselines/linux/` | Primary CI platform |
| **macos** | `tests/baselines/macos/` | macOS-specific rendering |
| **windows** | `tests/baselines/windows/` | Windows-specific rendering |

The platform is detected at [bokehjs/test/devtools/devtools.ts:362-373]():

```typescript
const baselines_root = (() => {
  if (platform == "linux") {
    return "test/baselines"
  } else {
    console.log(`warning: baseline testing is not supported on this platform`)
    return undefined
  }
})()
```

**Sources:**
- [bokehjs/test/devtools/baselines.ts]()
- [bokehjs/test/devtools/image.ts]()
- [bokehjs/test/devtools/devtools.ts:362-415]()

### Test Execution Flow

```mermaid
sequenceDiagram
    participant DevTools as devtools.ts
    participant Chrome as Headless Chrome
    participant Server as DevTools Server
    participant Baseline as Baseline System
    
    DevTools->>Chrome: CDP.connect(port:9222)
    DevTools->>Server: GET /integration
    Server-->>DevTools: test HTML + JS bundle
    DevTools->>Chrome: Page.navigate(url)
    Chrome-->>DevTools: Page.loadEventFired()
    DevTools->>Chrome: Runtime.evaluate("preload_fonts()")
    DevTools->>Chrome: Runtime.evaluate("Tests.top_level")
    Chrome-->>DevTools: Suite{suites, tests}
    
    loop For each test
        DevTools->>Chrome: Runtime.evaluate("test.run()")
        Chrome-->>DevTools: Result{state, time, error?}
        DevTools->>Chrome: Page.captureScreenshot()
        Chrome-->>DevTools: PNG buffer
        DevTools->>Baseline: load_baselines(name)
        Baseline-->>DevTools: {blf, png}
        DevTools->>Baseline: diff_baseline(state)
        DevTools->>Baseline: diff_image(screenshot)
        Baseline-->>DevTools: Comparison result
    end
    
    DevTools->>DevTools: Generate report.json
    DevTools->>Chrome: CDP.close()
```

**Test Discovery:**

[bokehjs/test/devtools/devtools.ts:279-324]():
```typescript
const result = await evaluate<Suite>("Tests.top_level")
const top_level = result.value
const all_tests = [...iter(top_level)]  // Flatten suite hierarchy
```

**Test Filtering:**

Tests can be filtered by keyword [bokehjs/test/devtools/devtools.ts:361-379]():
```typescript
if (keyword != null) {
  for (const [suites, test] of all_tests) {
    if (!keywords.some((keyword) => description(suites, test).includes(keyword))) {
      test.omit = true
    }
  }
}
```

**Sources:**
- [bokehjs/test/devtools/devtools.ts:133-470]()
- [bokehjs/test/framework.ts:50-150]()

## Test Framework

### Test Definition DSL

The test framework provides a describe/it style API:

```mermaid
graph TB
    subgraph "Test Definition"
        Describe["describe(description, fn)"]
        It["it(description, fn)"]
        Before["before_each(fn)"]
        After["after_each(fn)"]
    end
    
    subgraph "Test Modifiers"
        Skip["it.skip()"]
        Allowing["it.allowing(threshold)"]
        Dpr["it.dpr(scale)"]
        Retries["it.retries(n)"]
    end
    
    subgraph "Assertion Helpers"
        Display["display(model)"]
        Fig["fig([w, h], options)"]
        Row["row(plots)"]
        Column["column(plots)"]
    end
    
    subgraph "Test Execution"
        Suite["Suite{description, suites, tests}"]
        Test["Test{description, fn, skip, threshold}"]
        Run["test.run(ctx)"]
    end
    
    Describe --> Suite
    It --> Test
    Before --> Suite
    After --> Suite
    
    Skip --> Test
    Allowing --> Test
    Dpr --> Test
    Retries --> Test
    
    Display --> Test
    Fig --> Test
    Row --> Test
    Column --> Test
    
    Suite --> Run
    Test --> Run
    
    style Suite fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Test fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Framework API:**

[bokehjs/test/framework.ts:90-200]():

| Function | Purpose | Returns |
|----------|---------|---------|
| `describe(desc, fn)` | Define test suite | `Suite` |
| `it(desc, fn)` | Define test case | `Test` |
| `it.skip(desc, fn)` | Skip test | `Test` |
| `it.allowing(n)` | Allow n pixel differences | `Test` |
| `it.dpr(scale)` | Set device pixel ratio | `Test` |
| `it.retries(n)` | Retry test n times on failure | `Test` |
| `before_each(fn)` | Run before each test | `void` |
| `after_each(fn)` | Run after each test | `void` |

**Display Helpers:**

[bokehjs/test/framework.ts:300-400]():
```typescript
export async function display(obj: UIElement | DOMNode, viewport?: [number, number]): Promise<void>
export function fig(dimensions: [number, number], attrs: PlotAttrs): Plot
export function row(children: (UIElement | null)[]): Row
export function column(children: (UIElement | null)[]): Column
```

**Sources:**
- [bokehjs/test/framework.ts:50-500]()

### Test Lifecycle

```mermaid
graph TB
    subgraph "Test Lifecycle Hooks"
        BeforeEach["before_each()"]
        Test["Test Execution"]
        AfterEach["after_each()"]
    end
    
    subgraph "Test Execution Steps"
        Setup["1. Create Test Container"]
        Build["2. Build Document"]
        Show["3. Show UIElement"]
        Wait["4. Wait for Rendering"]
        Capture["5. Capture State/Screenshot"]
        Cleanup["6. Cleanup Container"]
    end
    
    BeforeEach --> Setup
    Setup --> Build
    Build --> Show
    Show --> Wait
    Wait --> Capture
    Capture --> Cleanup
    Cleanup --> AfterEach
    AfterEach --> Test
    
    style Setup fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Capture fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Test Container Management:**

Each test receives an isolated DOM container [bokehjs/test/framework.ts:200-250]():

```typescript
let current_test: Test | undefined
let current_el: HTMLElement | undefined

export function get_current_test(): Test {
  return current_test
}

function setup_test_element(): HTMLElement {
  const el = div({style: {display: "flex"}})
  document.body.appendChild(el)
  return el
}

function teardown_test_element(el: HTMLElement): void {
  empty(el)
  el.remove()
}
```

**Display Implementation:**

[bokehjs/test/framework.ts:300-350]():

```typescript
export async function display(obj: UIElement | DOMNode, viewport?: [number, number]): Promise<void> {
  const document = new Document()
  
  if (obj instanceof LayoutDOM) {
    document.add_root(obj)
  } else {
    // Wrap DOMNode in UIElement
  }
  
  const element = current_el!
  await show(document.roots()[0], element)
  
  // Store views for later inspection
  const test = get_current_test()
  test.views.push(...document.roots().map(r => r.get_view()!))
}
```

**Sources:**
- [bokehjs/test/framework.ts:200-400]()

## Running Tests Locally

### Command Line Interface

**Basic Commands:**

```bash
# Run all tests
node make test

# Run specific test suites
node make test:codebase    # Code quality checks
node make test:unit        # Unit tests
node make test:integration # Integration tests (Linux only)
node make test:defaults    # Defaults synchronization

# With options
node make test:integration --grep="Circle"  # Filter by regex
node make test:integration --keyword="Glyph" # Filter by keyword
node make test:integration --screenshot=save # Save new baselines
node make test:integration --randomize --seed=12345  # Randomize test order
```

**Command Line Options:**

| Option | Purpose | Example |
|--------|---------|---------|
| `--grep <regex>` | Filter tests by regex | `--grep="Circle\|Rect"` |
| `--keyword <word>` | Filter tests by keyword | `--keyword=Glyph` |
| `--screenshot <mode>` | Control baseline behavior | `test\|save\|skip` |
| `--ref <git-ref>` | Load baselines from Git ref | `--ref=HEAD~1` |
| `--randomize` | Randomize test order | `--randomize --seed=42` |
| `--pedantic` | Strict mode (no pixel diff tolerance) | `--pedantic` |
| `--executable <path>` | Use specific Chrome binary | `--executable=/usr/bin/chromium` |

**Sources:**
- [bokehjs/test/devtools/devtools.ts:68-84]()
- [bokehjs/make/tasks/test.ts:184-207]()

### Environment Variables

| Variable | Purpose | Example |
|----------|---------|---------|
| `BOKEH_CHROME` | Override Chrome executable path | `/opt/chrome/chrome` |
| `BOKEH_IN_DOCKER` | Disable Chrome sandbox in Docker | `1` |
| `NODE_PATH` | Node module resolution path | Set automatically |

**Sources:**
- [bokehjs/make/tasks/test.ts:82-90]()
- [bokehjs/make/tasks/test.ts:125-128]()

### Test Output and Reports

**Console Output:**

Tests use a progress bar showing:
- Total tests: `{value} of {total}`
- Failed tests: `| N failed`
- Skipped tests: `| N skipped`
- Duration: `{duration}s`

[bokehjs/test/devtools/devtools.ts:417-454]()

**Report Generation:**

Integration tests generate a JSON report at:
- `test/baselines/<platform>/report.json`

Report structure:
```typescript
type Report = {
  results: [string[], {
    failure: boolean
    image?: Base64
    image_diff?: Base64
    reference?: Base64
  }][]
  metrics: {[key: string]: number[]}
}
```

**Report Viewer:**

Access at `http://localhost:5777/integration/report`:
- Shows all test results
- Displays image diffs for failures
- Side-by-side comparison of reference vs actual

**Metrics Viewer:**

Access at `http://localhost:5777/integration/metrics`:
- Performance metrics: `JSHeapUsedSize`, `Nodes`, `LayoutCount`
- Visualized with charts

**Sources:**
- [bokehjs/test/devtools/devtools.ts:417-470]()
- [bokehjs/test/devtools/server.ts:39-89]()

## CI Integration

### GitHub Actions Workflow

The testing infrastructure integrates with GitHub Actions CI:

```mermaid
graph TB
    subgraph "CI Trigger"
        Push["Push to main/PR"]
        Workflow["bokeh-ci.yml"]
    end
    
    subgraph "CI Jobs"
        BuildJob["build<br/>(composite/build)"]
        CodebaseJob["codebase<br/>(quality checks)"]
        TestJob["test<br/>(matrix: OS × Python)"]
        DefaultsJob["defaults<br/>(Python/JS sync)"]
        IntegrationJob["integration<br/>(Linux only)"]
        ExamplesJob["examples<br/>(documentation)"]
    end
    
    subgraph "Test Execution"
        SetupEnv["Setup test environment"]
        InstallDeps["Install dependencies"]
        BuildBokehJS["Build BokehJS"]
        RunTests["Run tests via node make"]
        UploadResults["Upload test results/artifacts"]
    end
    
    Push --> Workflow
    Workflow --> BuildJob
    Workflow --> CodebaseJob
    Workflow --> TestJob
    Workflow --> DefaultsJob
    Workflow --> IntegrationJob
    Workflow --> ExamplesJob
    
    TestJob --> SetupEnv
    SetupEnv --> InstallDeps
    InstallDeps --> BuildBokehJS
    BuildBokehJS --> RunTests
    RunTests --> UploadResults
    
    style RunTests fill:#f9f9f9,stroke:#333,stroke-width:2px
    style IntegrationJob fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Test Matrix:**

CI runs tests across multiple configurations:
- **Operating Systems**: Ubuntu (Linux), macOS, Windows
- **Python Versions**: 3.10, 3.11, 3.12, 3.13
- **BokehJS**: Pre-built in build job, shared via artifacts

**Platform-Specific Testing:**

- **Integration Tests**: Only run on Linux (primary platform for visual regression)
- **Unit Tests**: Run on all platforms
- **Defaults Tests**: Run on all platforms

**Baseline Management:**

CI workflow:
1. Check out baseline files from Git
2. Run integration tests
3. Compare against baselines
4. Upload diff images as artifacts if tests fail
5. Fail job if any test fails

**Sources:**
- [README.md:90-114]()
- [docs/bokeh/source/docs/dev_guide/setup.rst:1-50]()

### Performance Metrics Collection

During CI test runs, the system collects performance metrics:

**Metric Types:**

| Metric | Description | Domain |
|--------|-------------|--------|
| `JSEventListeners` | Number of active event listeners | Performance |
| `Nodes` | DOM node count | Performance |
| `Resources` | Resource count (images, scripts) | Performance |
| `LayoutCount` | Number of layout recalculations | Performance |
| `RecalcStyleCount` | Number of style recalculations | Performance |
| `JSHeapUsedSize` | JavaScript heap usage (bytes) | Memory |
| `JSHeapTotalSize` | Total JavaScript heap (bytes) | Memory |

**Metric Collection:**

[bokehjs/test/devtools/devtools.ts:456-470]():
```typescript
async function add_datapoint(): Promise<void> {
  if (baselines_root == null) return
  
  const data = await Performance.getMetrics()
  for (const {name, value} of data.metrics) {
    if (name in metrics) {
      metrics[name as MetricKeys].push(value)
    }
  }
}
```

Metrics are collected after each test and stored in `report.json`.

**Sources:**
- [bokehjs/test/devtools/devtools.ts:456-470]()
- [bokehjs/test/devtools/server.ts:87-89]()

---

**Document Sources:**
- [bokehjs/make/tasks/test.ts:1-398]()
- [bokehjs/test/devtools/devtools.ts:1-600]()
- [bokehjs/test/devtools/server.ts:1-220]()
- [bokehjs/test/devtools/baselines.ts]()
- [bokehjs/test/framework.ts:1-500]()
- [tests/baselines/defaults.json5:1-100]()
- [README.md:90-114]()

---

# Page: GitHub Actions

# GitHub Actions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/codeql/codeql-config.yml](.github/codeql/codeql-config.yml)
- [.github/workflows/bokeh-ci.yml](.github/workflows/bokeh-ci.yml)
- [.github/workflows/bokeh-release-build.yml](.github/workflows/bokeh-release-build.yml)
- [.github/workflows/bokeh-release-deploy.yml](.github/workflows/bokeh-release-deploy.yml)
- [.github/workflows/bokehjs-ci.yml](.github/workflows/bokehjs-ci.yml)
- [.github/workflows/bokehjs-test-chromium.yml](.github/workflows/bokehjs-test-chromium.yml)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/composite/build/action.yml](.github/workflows/composite/build/action.yml)
- [.github/workflows/composite/test-setup/action.yml](.github/workflows/composite/test-setup/action.yml)
- [.github/workflows/downstream.yml](.github/workflows/downstream.yml)
- [.github/workflows/lock-threads.yml](.github/workflows/lock-threads.yml)
- [conda/environment-build.yml](conda/environment-build.yml)
- [conda/environment-release-deploy.yml](conda/environment-release-deploy.yml)
- [conda/recipe/meta.yaml](conda/recipe/meta.yaml)
- [examples/basic/scatters/markers.py](examples/basic/scatters/markers.py)
- [release/__main__.py](release/__main__.py)
- [release/action.py](release/action.py)
- [release/build.py](release/build.py)
- [release/checks.py](release/checks.py)
- [release/config.py](release/config.py)
- [release/credentials.py](release/credentials.py)
- [release/deploy.py](release/deploy.py)
- [release/enums.py](release/enums.py)
- [release/git.py](release/git.py)
- [release/logger.py](release/logger.py)
- [release/pipeline.py](release/pipeline.py)
- [release/remote.py](release/remote.py)
- [release/stages.py](release/stages.py)
- [release/system.py](release/system.py)
- [release/ui.py](release/ui.py)
- [scripts/ci/build_conda_package.sh](scripts/ci/build_conda_package.sh)
- [scripts/ci/install_downstream_packages.sh](scripts/ci/install_downstream_packages.sh)
- [scripts/ci/run_downstream_tests.sh](scripts/ci/run_downstream_tests.sh)
- [src/bokeh/ext.py](src/bokeh/ext.py)
- [src/bokeh/transform.py](src/bokeh/transform.py)
- [tests/unit/bokeh/test_transform.py](tests/unit/bokeh/test_transform.py)

</details>



This document explains the GitHub Actions CI/CD system used in the Bokeh project. It describes the workflow files, their purposes, how they interact, and the overall CI/CD pipeline architecture. For information about the release process itself, see [Release Process](#4.2).

## Overview

Bokeh uses GitHub Actions as its primary CI/CD platform to automate building, testing, and deploying the project. The workflows handle testing across multiple operating systems and Python versions, building and testing BokehJS, static code analysis, security scanning, and deployment of releases.

### Workflow Structure

```mermaid
graph TD
    subgraph "GitHub Actions Workflows"
        direction LR
        BokehCI["Bokeh CI<br>bokeh-ci.yml"]
        BokehJSCI["BokehJS CI<br>bokehjs-ci.yml"]
        ReleaseBuild["Release Build<br>bokeh-release-build.yml"]
        ReleaseDeploy["Release Deploy<br>bokeh-release-deploy.yml"]
        CodeQL["Security Analysis<br>codeql-analysis.yml"]
        Downstream["Downstream Tests<br>downstream.yml"]
    end
    
    subgraph "Composite Actions"
        Build["build"]
        TestSetup["test-setup"]
    end
    
    BokehCI --> Build
    BokehCI --> TestSetup
    Downstream --> Build
    Downstream --> TestSetup
    
    ReleaseBuild --> ReleaseDeploy
    
    classDef workflow stroke-width:2px;
    class BokehCI,BokehJSCI,ReleaseBuild,ReleaseDeploy,CodeQL,Downstream workflow;
```

Sources:
- [.github/workflows/bokeh-ci.yml:1-253]()
- [.github/workflows/bokehjs-ci.yml:1-126]()
- [.github/workflows/bokeh-release-build.yml:1-72]()
- [.github/workflows/bokeh-release-deploy.yml:1-64]()
- [.github/workflows/codeql-analysis.yml:1-48]()
- [.github/workflows/downstream.yml:1-49]()
- [.github/workflows/composite/build/action.yml:1-72]()
- [.github/workflows/composite/test-setup/action.yml:1-80]()

## Main CI Workflow

The primary CI workflow is defined in `bokeh-ci.yml` and runs on every push to main and branch-* branches, as well as on pull requests. This workflow consists of several jobs:

```mermaid
flowchart TD
    subgraph "bokeh-ci.yml"
        direction TB
        Build["build"] --> |artifacts| CodeBase["codebase"]
        Build --> |artifacts| Examples["examples"]
        Build --> |artifacts| UnitTest["unit-test"]
        Build --> |artifacts| MinimalDeps["minimal-deps"]
        Build --> |artifacts| Documentation["documentation"]
    end
    
    CodeBase --> |"runs on<br>ubuntu, macOS, Windows"| CodeChecks["Code Quality Checks<br>- pytest tests/codebase<br>- mypy"]
    
    UnitTest --> |"Matrix:<br>OS × Python Versions"| Tests["Test Suite<br>- defaults test<br>- cross test<br>- unit tests"]
    
    Examples --> |"Chrome Headless"| ExampleTests["Test Examples<br>- Visual examples"]
    
    MinimalDeps --> |"Minimal Dependencies"| MinTests["Test with Minimal Deps<br>- Limited functionality test"]
    
    Documentation --> DocBuild["Documentation Build<br>- Generate HTML docs"]
```

Sources:
- [.github/workflows/bokeh-ci.yml:19-253]()

### Build Job

The build job compiles BokehJS and creates Python packages:

1. Sets up the build environment
2. Builds BokehJS
3. Creates pip packages (wheel and sdist)
4. Verifies pip installation
5. Builds a conda package
6. Verifies conda installation
7. Uploads artifacts for other jobs

Sources:
- [.github/workflows/bokeh-ci.yml:19-29]()
- [.github/workflows/composite/build/action.yml:1-72]()

### Codebase Job

The codebase job runs code quality checks:

1. Runs codebase tests (`pytest tests/codebase`)
2. Performs static type checking with MyPy

This job runs on Ubuntu, macOS, and Windows.

Sources:
- [.github/workflows/bokeh-ci.yml:30-65]()

### Examples Job

The examples job tests the Bokeh examples:

1. Sets up a test environment
2. Installs Chrome/Chromium for headless testing
3. Runs tests on examples
4. Generates a test report

Sources:
- [.github/workflows/bokeh-ci.yml:66-128]()

### Unit Test Job

The unit test job runs the unit test suite:

1. Runs on a matrix of operating systems (Ubuntu, macOS, Windows) and Python versions (3.10, 3.11, 3.12, 3.13)
2. Runs tests for defaults and cross configuration
3. Executes the unit test suite
4. Uploads coverage data to Codecov

Sources:
- [.github/workflows/bokeh-ci.yml:130-184]()

### Minimal Dependencies Job

This job tests Bokeh with minimal dependencies:

1. Runs on Ubuntu and Windows
2. Uses a specialized minimal dependencies environment
3. Runs tests with optional dependencies disabled

Sources:
- [.github/workflows/bokeh-ci.yml:185-225]()

### Documentation Job

The documentation job builds the Bokeh documentation:

1. Runs the documentation build script
2. Uploads the resulting HTML documentation as an artifact

Sources:
- [.github/workflows/bokeh-ci.yml:226-253]()

## BokehJS CI Workflow

The BokehJS CI workflow tests the JavaScript component of Bokeh:

```mermaid
flowchart TD
    subgraph "bokehjs-ci.yml"
        direction TB
        Checkout["Checkout Code"] --> SetupNode["Setup Node.js"]
        SetupNode --> InstallChromium["Install Chromium<br>(Linux only)"]
        InstallChromium --> InstallDeps["Install npm<br>Dependencies"]
        InstallDeps --> BuildBokehJS["Build BokehJS"]
        BuildBokehJS --> RunTests["Run Tests<br>(primarily Linux)"]
        RunTests --> LintCode["Lint Code"]
        LintCode --> CheckStatus["Check Repository<br>Status"]
        CheckStatus --> UploadArtifacts["Upload Artifacts"]
    end
```

Sources:
- [.github/workflows/bokehjs-ci.yml:1-126]()

This workflow:
1. Runs on Ubuntu, macOS, and Windows with Node.js
2. Installs dependencies and builds BokehJS
3. Runs tests (primarily on Linux due to issue #14117)
4. Lints the code
5. Uploads the BokehJS package and test report as artifacts

## Release Workflows

Bokeh has two workflows for releases:

### Release Build Workflow

```mermaid
flowchart TD
    subgraph "bokeh-release-build.yml"
        direction TB
        Trigger["Manual Trigger<br>with Version Input"] --> CheckUser["Check User<br>is Release Manager"]
        CheckUser --> |"If authorized"| Setup["Setup Environment"]
        Setup --> Build["Build Release Tarball"]
        Build --> |"Creates release artifacts"| Complete["Build Complete"]
    end
```

Sources:
- [.github/workflows/bokeh-release-build.yml:1-72]()

The release build workflow:
1. Triggered manually with a version parameter
2. Checks if the user is a member of the 'release-manager' team
3. Sets up a specialized release build environment
4. Builds release packages
5. Outputs artifacts for deployment

### Release Deploy Workflow

```mermaid
flowchart TD
    subgraph "bokeh-release-deploy.yml"
        direction TB
        Trigger["Manual Trigger<br>with Version Input"] --> CheckUser["Check User<br>is Release Manager"]
        CheckUser --> |"If authorized"| Setup["Setup Environment"]
        Setup --> Deploy["Deploy Release Tarball"]
        Deploy --> |"Deploys to:<br>- PyPI<br>- npm<br>- Anaconda"| Complete["Deploy Complete"]
    end
```

Sources:
- [.github/workflows/bokeh-release-deploy.yml:1-64]()

The release deploy workflow:
1. Triggered manually with a version parameter
2. Checks if the user is a member of the 'release-manager' team
3. Sets up a specialized release deploy environment
4. Deploys packages to PyPI, npm, and Anaconda repositories

## Security Analysis Workflow

The CodeQL security analysis workflow scans the codebase for security vulnerabilities:

```mermaid
flowchart TD
    subgraph "codeql-analysis.yml"
        direction TB
        Checkout["Checkout Code"] --> InitCodeQL["Initialize CodeQL"]
        InitCodeQL --> |"Analyze JavaScript"| JSBuild["JavaScript Autobuild"]
        InitCodeQL --> |"Analyze Python"| PyBuild["Python Autobuild"]
        JSBuild --> Analyze["Perform CodeQL Analysis"]
        PyBuild --> Analyze
    end
```

Sources:
- [.github/workflows/codeql-analysis.yml:1-48]()
- [.github/codeql/codeql-config.yml:1-8]()

This workflow:
1. Runs on branch pushes and pull requests
2. Analyzes both JavaScript and Python code
3. Uses CodeQL to find security vulnerabilities and code quality issues
4. Focuses on specific paths defined in the configuration file

## Downstream Testing Workflow

The downstream workflow tests packages that depend on Bokeh:

```mermaid
flowchart TD
    subgraph "downstream.yml"
        direction TB
        Build["build"] --> |"Artifacts"| Downstream["downstream"]
        Downstream --> SetupEnv["Prepare Environment"]
        SetupEnv --> InstallPackages["Install Downstream Packages<br>- Dask<br>- Distributed<br>- Panel<br>- Holoviews"]
        InstallPackages --> RunTests["Run Downstream Tests"]
    end
```

Sources:
- [.github/workflows/downstream.yml:1-49]()
- [scripts/ci/install_downstream_packages.sh:1-33]()
- [scripts/ci/run_downstream_tests.sh:1-45]()

This workflow:
1. Runs weekly and on manual trigger
2. Builds Bokeh and its JavaScript component
3. Sets up a test environment
4. Installs downstream packages (Dask, Distributed, Panel, Holoviews)
5. Runs tests to ensure compatibility with these packages

## Composite Actions

Bokeh uses composite actions to share common workflow steps:

### Build Action

The build composite action:
1. Sets up the conda environment
2. Builds BokehJS
3. Creates pip packages
4. Verifies installations
5. Builds conda package
6. Uploads artifacts

Sources:
- [.github/workflows/composite/build/action.yml:1-72]()

### Test Setup Action

The test setup composite action:
1. Sets up the conda environment
2. Installs dependencies
3. Downloads and installs the wheel package
4. Downloads and links the BokehJS package
5. Optionally configures node modules and manages the source tree

Sources:
- [.github/workflows/composite/test-setup/action.yml:1-80]()

## CI/CD Pipeline Architecture

The overall CI/CD architecture connects these workflows:

```mermaid
flowchart TD
    PR["Pull Request<br>or Push"] --> |"Triggers"| CI["Bokeh CI"]
    PR --> |"Triggers"| JSCI["BokehJS CI"]
    PR --> |"Triggers"| CodeQL["CodeQL Analysis"]
    
    CI --> |"Success"| MergeReady["Ready to Merge"]
    JSCI --> |"Success"| MergeReady
    CodeQL --> |"Success"| MergeReady
    
    ReleaseDecision["Release Decision"] --> |"Manual Trigger"| ReleaseBuild["Release Build"]
    
    ReleaseBuild --> |"Manual Trigger<br>with Version"| ReleaseDeploy["Release Deploy"]
    
    Schedule["Weekly Schedule"] --> |"Triggers"| Downstream["Downstream Tests"]
    
    ReleaseDeploy --> |"Packages deployed to"| PyPI["PyPI"]
    ReleaseDeploy --> |"Packages deployed to"| npm["npm"]
    ReleaseDeploy --> |"Packages deployed to"| Anaconda["Anaconda"]
```

Sources:
- [.github/workflows/bokeh-ci.yml:3-9]()
- [.github/workflows/bokehjs-ci.yml:3-9]()
- [.github/workflows/bokeh-release-build.yml:4-10]()
- [.github/workflows/bokeh-release-deploy.yml:4-10]()
- [.github/workflows/codeql-analysis.yml:3-10]()
- [.github/workflows/downstream.yml:3-6]()

## Environment Configuration

The GitHub Actions workflows use conda environments defined in YAML files:

- `conda/environment-build.yml`: For building Bokeh
- `conda/environment-test-*.yml`: For testing with different Python versions
- `conda/environment-release-build.yml`: For building releases
- `conda/environment-release-deploy.yml`: For deploying releases

Each workflow configures the appropriate environment based on its requirements.

Sources:
- [.github/workflows/composite/build/action.yml:21-24]()
- [.github/workflows/composite/test-setup/action.yml:32-35]()
- [.github/workflows/bokeh-release-build.yml:49-54]()
- [.github/workflows/bokeh-release-deploy.yml:47-52]()

## Workflow Triggers

The workflows are triggered by different events:

| Workflow | Triggers |
|----------|----------|
| bokeh-ci.yml | Pushes to main and branch-* branches, Pull requests |
| bokehjs-ci.yml | Pushes to main and branch-* branches, Pull requests |
| codeql-analysis.yml | Pushes to main, branch-*, and future branches, Pull requests to branch-* |
| downstream.yml | Weekly schedule (Wednesdays), Manual trigger |
| bokeh-release-build.yml | Manual trigger with version parameter |
| bokeh-release-deploy.yml | Manual trigger with version parameter |

Sources:
- [.github/workflows/bokeh-ci.yml:3-9]()
- [.github/workflows/bokehjs-ci.yml:3-9]()
- [.github/workflows/codeql-analysis.yml:3-14]()
- [.github/workflows/downstream.yml:3-6]()
- [.github/workflows/bokeh-release-build.yml:4-10]()
- [.github/workflows/bokeh-release-deploy.yml:4-10]()

---

# Page: Release Process

# Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/codeql/codeql-config.yml](.github/codeql/codeql-config.yml)
- [.github/workflows/bokeh-ci.yml](.github/workflows/bokeh-ci.yml)
- [.github/workflows/bokeh-release-build.yml](.github/workflows/bokeh-release-build.yml)
- [.github/workflows/bokeh-release-deploy.yml](.github/workflows/bokeh-release-deploy.yml)
- [.github/workflows/bokehjs-ci.yml](.github/workflows/bokehjs-ci.yml)
- [.github/workflows/bokehjs-test-chromium.yml](.github/workflows/bokehjs-test-chromium.yml)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/composite/build/action.yml](.github/workflows/composite/build/action.yml)
- [.github/workflows/composite/test-setup/action.yml](.github/workflows/composite/test-setup/action.yml)
- [.github/workflows/downstream.yml](.github/workflows/downstream.yml)
- [.github/workflows/lock-threads.yml](.github/workflows/lock-threads.yml)
- [.gitignore](.gitignore)
- [MANIFEST.in](MANIFEST.in)
- [conda/environment-build.yml](conda/environment-build.yml)
- [conda/environment-release-deploy.yml](conda/environment-release-deploy.yml)
- [conda/recipe/meta.yaml](conda/recipe/meta.yaml)
- [examples/basic/scatters/markers.py](examples/basic/scatters/markers.py)
- [release/__main__.py](release/__main__.py)
- [release/action.py](release/action.py)
- [release/build.py](release/build.py)
- [release/checks.py](release/checks.py)
- [release/config.py](release/config.py)
- [release/credentials.py](release/credentials.py)
- [release/deploy.py](release/deploy.py)
- [release/enums.py](release/enums.py)
- [release/git.py](release/git.py)
- [release/logger.py](release/logger.py)
- [release/pipeline.py](release/pipeline.py)
- [release/remote.py](release/remote.py)
- [release/stages.py](release/stages.py)
- [release/system.py](release/system.py)
- [release/ui.py](release/ui.py)
- [scripts/ci/build_conda_package.sh](scripts/ci/build_conda_package.sh)
- [scripts/ci/install_downstream_packages.sh](scripts/ci/install_downstream_packages.sh)
- [scripts/ci/run_downstream_tests.sh](scripts/ci/run_downstream_tests.sh)
- [setup.py](setup.py)
- [src/bokeh/ext.py](src/bokeh/ext.py)
- [src/bokeh/transform.py](src/bokeh/transform.py)
- [tests/unit/bokeh/test_transform.py](tests/unit/bokeh/test_transform.py)
- [tests/unit/bokeh/util/test_version.py](tests/unit/bokeh/util/test_version.py)

</details>



## Purpose and Scope

This document describes the manual release process for building and deploying Bokeh releases to distribution platforms (PyPI, Conda, NPM, documentation site, CDN). The release system is a Python-based pipeline that orchestrates building all artifacts, verifying installations, and publishing to multiple targets.

For information about continuous integration testing, see [GitHub Actions](#6.2). For details on the build system that produces BokehJS artifacts, see [Build System](#2.1).

---

## Release Architecture Overview

The release process consists of two separate manual workflows: **build** and **deploy**. The build phase creates all release artifacts and packages them into a single deployment tarball. The deploy phase unpacks this tarball and publishes artifacts to distribution platforms.

```mermaid
graph TB
    subgraph "Build Phase (Manual Trigger)"
        BuildWorkflow["bokeh-release-build.yml<br/>workflow_dispatch"]
        BuildPipeline["release/__main__.py<br/>python -m release build VERSION"]
        BuildChecks["BUILD_CHECKS<br/>Pre-flight validation"]
        BuildSteps["BUILD_STEPS<br/>Artifact generation"]
    end
    
    subgraph "Build Artifacts"
        JSPackage["bokeh-bokehjs-VERSION.tgz"]
        CondaPkg["bokeh-VERSION-py_0.tar.bz2"]
        Wheel["bokeh-VERSION-py3-none-any.whl"]
        Sdist["bokeh-VERSION.tar.gz"]
        Docs["docs/bokeh/build/html"]
        DeployTarball["deployment-VERSION.tgz"]
    end
    
    subgraph "Deploy Phase (Manual Trigger)"
        DeployWorkflow["bokeh-release-deploy.yml<br/>workflow_dispatch"]
        DeployPipeline["release/__main__.py<br/>python -m release deploy VERSION"]
        DeployChecks["DEPLOY_CHECKS<br/>Credential verification"]
        DeploySteps["DEPLOY_STEPS<br/>Publication"]
    end
    
    subgraph "Distribution Targets"
        NPM["npmjs.com<br/>@bokeh/bokehjs"]
        PyPI["pypi.org<br/>bokeh package"]
        Conda["anaconda.org<br/>bokeh/bokeh"]
        DocsSite["docs.bokeh.org<br/>S3 + CloudFront"]
        CDN["cdn.bokeh.org<br/>S3 BokehJS files"]
    end
    
    BuildWorkflow --> BuildPipeline
    BuildPipeline --> BuildChecks
    BuildChecks --> BuildSteps
    BuildSteps --> JSPackage
    BuildSteps --> CondaPkg
    BuildSteps --> Wheel
    BuildSteps --> Sdist
    BuildSteps --> Docs
    BuildSteps --> DeployTarball
    
    DeployTarball --> DeployWorkflow
    DeployWorkflow --> DeployPipeline
    DeployPipeline --> DeployChecks
    DeployChecks --> DeploySteps
    
    DeploySteps --> NPM
    DeploySteps --> PyPI
    DeploySteps --> Conda
    DeploySteps --> DocsSite
    DeploySteps --> CDN
```

**Sources:** [.github/workflows/bokeh-release-build.yml:1-72](), [.github/workflows/bokeh-release-deploy.yml:1-66](), [release/__main__.py:1-72](), [release/stages.py:1-156]()

---

## Release Module Entry Point

The release system is implemented as a Python module that can be invoked with `python -m release`. The main entry point handles multiple command forms:

| Command | Description |
|---------|-------------|
| `python -m release build VERSION` | Execute full build pipeline |
| `python -m release deploy VERSION` | Execute full deploy pipeline |
| `python -m release generate-config VERSION` | Generate config for inspection |
| `python -m release STEP_NAME` | Execute single step |

```mermaid
graph TB
    CLI["python -m release build VERSION"]
    Main["release/__main__.py"]
    ConfigClass["Config(version)"]
    SystemClass["System()"]
    Pipeline["Pipeline(steps, config, system)"]
    
    CLI --> Main
    Main --> ConfigClass
    Main --> SystemClass
    Main --> Pipeline
    
    ConfigClass --> VersionParsing["Parse version string<br/>Extract base_version, ext_type"]
    Pipeline --> ExecuteSteps["Execute steps sequentially<br/>Abort on FAILED"]
```

**Sources:** [release/__main__.py:1-72](), [release/pipeline.py:1-61](), [release/config.py:1-111]()

---

## Version Handling

The `Config` class parses version strings and derives properties used throughout the release process.

### Version String Format

```python
# Format: MAJOR.MINOR.PATCH[.TYPE#]
# Examples:
"3.7.0"           # Full release
"3.7.0.dev1"      # Development build
"3.7.0.rc2"       # Release candidate
```

### Config Properties

| Property | Example | Description |
|----------|---------|-------------|
| `version` | `"3.7.0.dev1"` | Full version string |
| `base_version` | `"3.7.0"` | Version without extension |
| `base_version_tuple` | `("3", "7", "0")` | Tuple of version parts |
| `js_version` | `"3.7.0-dev.1"` | NPM-compatible version |
| `release_level` | `"3.7"` | Major.minor for branching |
| `staging_branch` | `"staging-3.7.0.dev1"` | Temporary branch name |
| `base_branch` | `"branch-3.7"` | Target release branch |
| `prerelease` | `True` | Whether version is pre-release |
| `version_type` | `VersionType.DEV` | FULL, DEV, or RC |

**Sources:** [release/config.py:20-111](), [release/enums.py:23-27]()

---

## Build Phase

### Build Checks

Before building, the system runs pre-flight validation checks:

```mermaid
graph TB
    ChecksStart["BUILD_CHECKS"]
    
    ToolChecks["Tool Presence<br/>check_aws_present<br/>check_git_present"]
    RepoChecks["Repository State<br/>check_repo_is_bokeh<br/>check_checkout_is_clean<br/>check_checkout_on_base_branch<br/>check_checkout_matches_remote"]
    VersionChecks["Version Validation<br/>check_release_tag_is_available<br/>check_version_order<br/>check_staging_branch_is_available"]
    ContentChecks["Content Validation<br/>check_docs_version_config<br/>check_release_notes_present<br/>check_milestone_labels"]
    CredChecks["Credential Verification<br/>verify_aws_credentials<br/>verify_google_credentials"]
    
    ChecksStart --> ToolChecks
    ChecksStart --> RepoChecks
    ChecksStart --> VersionChecks
    ChecksStart --> ContentChecks
    ChecksStart --> CredChecks
```

**Sources:** [release/stages.py:88-103](), [release/checks.py:1-187](), [release/credentials.py:1-107]()

### Build Steps

The build pipeline executes these steps in sequence:

| Step | Function | Description |
|------|----------|-------------|
| 1 | `clean_repo` | Execute `git clean -fdx` |
| 2 | `checkout_staging_branch` | Create `staging-VERSION` branch |
| 3 | `update_bokehjs_versions` | Update `package.json` files with `js_version` |
| 4 | `update_changelog` | Run `scripts/milestone.py` (skip for pre-releases) |
| 5 | `npm_install` | Execute `npm ci` in bokehjs/ |
| 6 | `build_bokehjs` | Execute `node make build` |
| 7 | `dev_install_bokehjs` | Execute `pip install -e .` |
| 8 | `install_bokehjs` | Execute `pip install .` |
| 9 | `update_hash_manifest` | Generate `src/bokeh/_sri/VERSION.json` (skip for pre-releases) |
| 10 | `commit_staging_branch` | Commit all changes to staging branch |
| 11 | `check_checkout_is_clean` | Verify no uncommitted changes |
| 12 | `tag_release_version` | Create annotated tag `VERSION` |
| 13 | `build_npm_packages` | Execute `npm pack` → `bokeh-bokehjs-VERSION.tgz` |
| 14 | `build_pip_packages` | Execute `python -m build` → wheel + sdist |
| 15 | `verify_pip_install_from_sdist` | Test installation from sdist |
| 16 | `verify_pip_install_using_sdist` | Test installation using sdist |
| 17 | `verify_pip_install_using_wheel` | Test installation from wheel |
| 18 | `build_conda_packages` | Execute `conda build conda/recipe` |
| 19 | `verify_conda_install` | Test conda installation |
| 20 | `build_docs` | Execute `make clean all` in docs/bokeh |
| 21 | `pack_deployment_tarball` | Bundle all artifacts into `deployment-VERSION.tgz` |
| 22 | `upload_deployment_tarball` | Upload to `s3://bokeh-deployments/` |
| 23 | `publish_bokehjs_to_cdn` | Upload JS files to CDN buckets |
| 24 | `checkout_base_branch` | Switch to `branch-MAJOR.MINOR` |
| 25 | `merge_staging_branch` | Merge staging branch with `--no-ff` |
| 26 | `push_to_github` | Push branch and tag to origin |
| 27 | `delete_staging_branch` | Delete local staging branch |

**Sources:** [release/stages.py:105-133](), [release/build.py:1-223](), [release/git.py:1-110](), [release/remote.py:1-82]()

### Deployment Tarball Structure

The `pack_deployment_tarball` function creates a single archive containing all release artifacts:

```
deployment-VERSION.tgz
├── bokeh-bokehjs-VERSION.tgz           # NPM package
├── bokeh-VERSION-py_0.tar.bz2          # Conda package
├── bokeh-VERSION.tar.gz                # Source distribution (sdist)
├── bokeh-VERSION-py3-none-any.whl      # Python wheel
├── bokehjs/build/                      # BokehJS build artifacts
└── docs/bokeh/
    ├── build/html/                     # Built documentation
    └── switcher.json                   # Version switcher config
```

**Sources:** [release/build.py:113-131]()

---

## Deploy Phase

### Deploy Checks

The deploy pipeline verifies tools and credentials before publication:

```mermaid
graph TB
    DeployChecks["DEPLOY_CHECKS"]
    
    Tools["Tool Verification<br/>check_aws_present<br/>check_anaconda_present<br/>check_npm_present<br/>check_twine_present<br/>check_git_present"]
    
    Creds["Credential Verification<br/>verify_anaconda_credentials<br/>verify_aws_credentials<br/>verify_npm_credentials<br/>verify_pypi_credentials"]
    
    Branch["Branch Check<br/>check_checkout_on_base_branch"]
    
    DeployChecks --> Tools
    DeployChecks --> Creds
    DeployChecks --> Branch
```

**Sources:** [release/stages.py:135-146](), [release/credentials.py:1-107]()

### Deploy Steps

| Step | Function | Target | Command |
|------|----------|--------|---------|
| 1 | `download_deployment_tarball` | S3 | `aws s3 cp s3://bokeh-deployments/deployment-VERSION.tgz .` |
| 2 | `unpack_deployment_tarball` | Local | `tar xvf deployment-VERSION.tgz` |
| 3 | `publish_npm_package` | npmjs.com | `npm publish --access=public [--tag=dev]` |
| 4 | `publish_conda_package` | anaconda.org | `anaconda upload -u bokeh [labels]` |
| 5 | `publish_pip_packages` | pypi.org | `twine upload [sdist] [wheel]` |
| 6 | `publish_documentation` | docs.bokeh.org | `aws s3 sync` + CloudFront invalidation |

**Sources:** [release/stages.py:148-155](), [release/deploy.py:1-91]()

### Publication Details

#### NPM Publication

```bash
# Full releases
npm publish --access=public bokeh-bokehjs-VERSION.tgz

# Pre-releases (dev/rc)
npm publish --access=public --tag=dev bokeh-bokehjs-VERSION.tgz
```

#### Conda Publication

Labels control availability on different channels:

| Version Type | Labels Applied |
|--------------|----------------|
| Full release | `main`, `rc`, `dev` |
| RC release | `rc`, `dev` |
| Dev release | `dev` only |

```bash
anaconda -t TOKEN upload -u bokeh PATH [-l main] [-l rc] -l dev --force
```

#### Documentation Deployment

Documentation is published to S3 with CloudFront for CDN distribution:

```mermaid
graph LR
    LocalDocs["deployment-VERSION/docs/bokeh/build/html"]
    
    S3Version["s3://docs.bokeh.org/en/VERSION/"]
    S3Latest["s3://docs.bokeh.org/en/latest/"]
    S3Dev["s3://docs.bokeh.org/en/dev-X.Y/"]
    
    CloudFront["CloudFront Distribution<br/>E2OC6Q27H5UQ63"]
    
    LocalDocs -->|Full release| S3Version
    LocalDocs -->|Full release| S3Latest
    LocalDocs -->|Pre-release| S3Dev
    
    S3Version --> CloudFront
    S3Latest --> CloudFront
    S3Dev --> CloudFront
```

Full releases are published to both versioned and `latest` paths with different cache settings:
- Versioned path: 1 year cache (`max-age=31536000`)
- Latest path: 1 week cache (`max-age=604800`)

Pre-releases only publish to `en/dev-MAJOR.MINOR/` with 1 year cache.

**Sources:** [release/deploy.py:51-72](), [release/deploy.py:23-24]()

#### BokehJS CDN Publication

BokehJS files are uploaded to multiple S3 buckets in different regions:

```python
BOKEHJS_BUCKETS = [
    ("bokeh-cdn", "us-west-1"),
    # Additional buckets for redundancy
]
```

Files are organized by release type:

```
s3://bokeh-cdn/bokeh/release/bokeh-VERSION.js
s3://bokeh-cdn/bokeh/release/bokeh-VERSION.min.js
s3://bokeh-cdn/bokeh/dev/bokeh-VERSION.js        # pre-releases
```

All BokehJS CDN files use 1-year cache control headers.

**Sources:** [release/remote.py:34-74](), [release/__init__.py:8-13]()

---

## GitHub Actions Workflows

### Release Build Workflow

The build workflow requires authorization and runs on Ubuntu:

```yaml
# Trigger: workflow_dispatch with version input
# File: .github/workflows/bokeh-release-build.yml

jobs:
  build:
    runs-on: ubuntu-24.04
    steps:
      - Check team membership (release-manager)
      - Checkout repository
      - Setup conda environment (environment-release-build.yml)
      - Run: python -m release build $BOKEH_VERSION
```

Required secrets:
- `GH_TOKEN` - GitHub API access
- `AWS_ACCESS_KEY_ID` / `AWS_SECRET_ACCESS_KEY` - S3 access
- `GOOGLE_API_KEY` - Geocoding API
- `SLACK_TOKEN` - Notification (optional)

**Sources:** [.github/workflows/bokeh-release-build.yml:1-72](), [conda/environment-release-build.yml:1-14]()

### Release Deploy Workflow

The deploy workflow also requires authorization and uses OIDC for NPM:

```yaml
# Trigger: workflow_dispatch with version input
# File: .github/workflows/bokeh-release-deploy.yml

permissions:
  id-token: write  # Required for OIDC/trusted providers

jobs:
  deploy:
    runs-on: ubuntu-24.04
    steps:
      - Check team membership (release-manager)
      - Checkout repository
      - Setup conda environment (environment-release-deploy.yml)
      - Run: python -m release deploy $BOKEH_VERSION
```

Required secrets:
- `GH_TOKEN` - GitHub API access
- `AWS_ACCESS_KEY_ID` / `AWS_SECRET_ACCESS_KEY` - S3 and CDN
- `ANACONDA_TOKEN` - Conda package upload
- `PYPI_TOKEN` - PyPI upload
- `SLACK_TOKEN` - Notification (optional)

**Sources:** [.github/workflows/bokeh-release-deploy.yml:1-66](), [conda/environment-release-deploy.yml:1-16]()

---

## Setup.py Integration

The `setup.py` file contains custom build commands that integrate with the release process:

### Custom Commands

```python
class Build(build):
    def run(self):
        check_tags()                           # Verify git tag history
        build_or_install_bokehjs(packages)     # Build or use existing BokehJS
        super().run()

class Sdist(sdist):
    def run(self):
        check_tags()
        build_or_install_bokehjs(packages)
        super().run()
```

### BokehJS Action Control

The `BOKEHJS_ACTION` environment variable controls BokehJS handling:

| Value | Behavior | Used By |
|-------|----------|---------|
| `"build"` | Build BokehJS from source | Development installs |
| `"install"` | Copy from `bokehjs/build` | CI, release builds |
| (empty) | Determined by PKG-INFO presence | Default behavior |

```bash
# Release builds use pre-built BokehJS
BOKEHJS_ACTION=install python -m build .
```

**Sources:** [setup.py:109-122](), [setup.py:159-176](), [release/build.py:79-84]()

---

## Manual Release Execution

### Prerequisites

1. Ensure you are on the correct branch (`branch-MAJOR.MINOR`)
2. Ensure local repository is clean and up-to-date with origin
3. Create release notes file: `docs/bokeh/source/docs/releases/VERSION.rst` (full releases only)
4. Update `docs/bokeh/switcher.json` to include new version (full releases only)
5. Have all required credentials available as environment variables

### Build Command

```bash
# Activate conda environment
conda activate bk-release-build

# Set version
export BOKEH_VERSION="3.7.0"

# Execute build
python -m release build $BOKEH_VERSION
```

The build process will:
1. Run all BUILD_CHECKS (abort on failure)
2. Execute all BUILD_STEPS sequentially
3. Output success/failure for each step
4. Upload deployment tarball to S3
5. Push commits and tags to GitHub

### Deploy Command

```bash
# Activate conda environment
conda activate bk-release-deploy

# Set version and credentials
export BOKEH_VERSION="3.7.0"
export ANACONDA_TOKEN="..."
export PYPI_TOKEN="..."
export AWS_ACCESS_KEY_ID="..."
export AWS_SECRET_ACCESS_KEY="..."

# Execute deploy
python -m release deploy $BOKEH_VERSION
```

The deploy process will:
1. Run all DEPLOY_CHECKS (abort on failure)
2. Download deployment tarball from S3
3. Publish to NPM, Conda, PyPI
4. Upload documentation and BokehJS to S3
5. Invalidate CloudFront cache

**Sources:** [release/__main__.py:49-69]()

---

## Action Return System

All steps return `ActionReturn` objects that indicate success/failure:

```python
class ActionReturn:
    kind: ActionResult      # PASS, FAIL, SKIP
    message: str            # Description
    details: Sequence[str]  # Additional info

# Factory functions
PASSED("message")
FAILED("message", details=["error1", "error2"])
SKIPPED("message")
```

The pipeline aborts on the first `FAILED` result.

**Sources:** [release/action.py:1-57](), [release/pipeline.py:39-61]()

---

## Credential Management

Credentials are collected from environment variables and scrubbed from logs:

```python
@collect_credential(access_key_id="AWS_ACCESS_KEY_ID", 
                    secret_access_key="AWS_SECRET_ACCESS_KEY")
def verify_aws_credentials(config, system, *, access_key_id, secret_access_key):
    # Verify credentials work
    # Scrubbers automatically registered to prevent logging secrets
    ...
```

The `Config` object maintains scrubbers that replace secrets with `<xxxxx>` in all logged output.

**Sources:** [release/credentials.py:39-107](), [release/logger.py:24-43](), [release/config.py:48-53]()

---

## Version-Specific Behavior

Some steps are skipped for pre-release versions using the `@skip_for_prerelease` decorator:

```python
@skip_for_prerelease
def update_changelog(config, system):
    # Only run for full releases
    ...
```

Skipped steps for pre-releases:
- `update_changelog` - No CHANGELOG update
- `update_hash_manifest` - No SRI hash generation
- `check_release_notes_present` - No release notes required
- `check_docs_version_config` - No switcher.json check
- `check_milestone_labels` - No milestone validation

**Sources:** [release/util.py:1-32](), [release/build.py:173-195](), [release/checks.py:77-86]()

---

# Page: Project Configuration

# Project Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [conda/environment-release-build.yml](conda/environment-release-build.yml)
- [conda/environment-test-3.10.yml](conda/environment-test-3.10.yml)
- [conda/environment-test-3.11.yml](conda/environment-test-3.11.yml)
- [conda/environment-test-3.12.yml](conda/environment-test-3.12.yml)
- [conda/environment-test-3.13.yml](conda/environment-test-3.13.yml)
- [conda/environment-test-3.14.yml](conda/environment-test-3.14.yml)
- [conda/environment-test-core.yml](conda/environment-test-core.yml)
- [conda/environment-test-downstream.yml](conda/environment-test-downstream.yml)
- [conda/environment-test-minimal-deps.yml](conda/environment-test-minimal-deps.yml)
- [pyproject.toml](pyproject.toml)
- [src/bokeh/server/util.py](src/bokeh/server/util.py)
- [src/bokeh/server/views/ws.py](src/bokeh/server/views/ws.py)
- [tests/unit/bokeh/server/test_util.py](tests/unit/bokeh/server/test_util.py)
- [tests/unit/bokeh/server/views/test_ws.py](tests/unit/bokeh/server/views/test_ws.py)

</details>



This document describes the configuration files that define the Bokeh project's metadata, build requirements, development environments, and code quality tools. These configurations centralize settings used by the build system, testing infrastructure, and CI/CD workflows.

For information about the build system that consumes these configurations, see [Build Integration](#4). For details on how CI/CD workflows use these settings, see [CI/CD and Deployment](#5). For developer setup procedures, see [Setup and Development](#1.2).

## Overview

Bokeh's project configuration is distributed across several files:

- **`pyproject.toml`**: Main Python project metadata and tool configuration (PEP 621 compliant)
- **`conda/*.yml`**: Environment specifications for different testing and build scenarios
- **`.pre-commit-config.yaml`**: Pre-commit hook definitions for code quality checks
- **`conda/recipe/meta.yaml`**: Conda package recipe for distribution

## pyproject.toml Structure

The `pyproject.toml` file serves as the central configuration for the Python project, defining build system requirements, project metadata, dependencies, and tool settings.

### High-Level Organization

```mermaid
graph TB
    PYPROJECT["pyproject.toml"]
    
    subgraph "Build Configuration"
        BUILD["[build-system]"]
        VERSIONING["[tool.setuptools-git-versioning]"]
        PACKAGES["[tool.setuptools.packages.find]"]
    end
    
    subgraph "Project Metadata"
        PROJECT["[project]"]
        DEPS["dependencies"]
        URLS["urls"]
        SCRIPTS["scripts"]
    end
    
    subgraph "Testing Tools"
        PYTEST["[tool.pytest.ini_options]"]
        COVERAGE["[tool.coverage.*]"]
    end
    
    subgraph "Type Checking"
        MYPY["[tool.mypy]"]
        MYPY_OVER["[[tool.mypy.overrides]]"]
    end
    
    subgraph "Linting"
        RUFF["[tool.ruff]"]
        RUFF_LINT["lint.select / lint.ignore"]
    end
    
    PYPROJECT --> BUILD
    PYPROJECT --> PROJECT
    PYPROJECT --> PYTEST
    PYPROJECT --> MYPY
    PYPROJECT --> RUFF
    PYPROJECT --> COVERAGE
    
    BUILD --> VERSIONING
    BUILD --> PACKAGES
    PROJECT --> DEPS
    PROJECT --> URLS
    PROJECT --> SCRIPTS
    MYPY --> MYPY_OVER
    RUFF --> RUFF_LINT
```

**Sources:** [pyproject.toml:1-180]()

### Build System Configuration

The `[build-system]` section defines the build backend and dependencies:

[pyproject.toml:1-3]()

| Setting | Value | Purpose |
|---------|-------|---------|
| `requires` | `setuptools>=77, setuptools-git-versioning, colorama` | Build-time dependencies |
| `build-backend` | `setuptools.build_meta` | PEP 517 build backend |

The `setuptools-git-versioning` plugin automatically generates version numbers from git tags:

[pyproject.toml:70-73]()

| Setting | Template | Description |
|---------|----------|-------------|
| `dev_template` | `{tag}+{ccount}.g{sha}` | Development version format |
| `dirty_template` | `{tag}+{ccount}.g{sha}.dirty` | Dirty working tree format |

**Sources:** [pyproject.toml:1-73]()

### Project Metadata

The `[project]` section defines core metadata:

[pyproject.toml:5-57]()

**Key fields:**

| Field | Value | Notes |
|-------|-------|-------|
| `name` | `"bokeh"` | Package name |
| `requires-python` | `">=3.10"` | Minimum Python version |
| `dynamic` | `["version"]` | Version determined by git |
| `license` | `"BSD-3-Clause"` | License identifier |

**Runtime dependencies** include:

[pyproject.toml:11-22]()

```
Jinja2 >=2.9
contourpy >=1.2
narwhals>=1.13
numpy >=1.16
packaging >=16.8
pandas >=1.2
pillow >=7.1.0
PyYAML >=3.10
tornado >=6.2; sys_platform != 'emscripten'
xyzservices >=2021.09.1
```

**Entry points** define the command-line interface:

[pyproject.toml:64-65]()

The `bokeh` command maps to `bokeh.__main__:main`.

**Sources:** [pyproject.toml:5-65]()

### pytest Configuration

The `[tool.pytest.ini_options]` section configures test execution:

[pyproject.toml:75-113]()

**Key settings:**

| Setting | Value | Purpose |
|---------|-------|---------|
| `timeout` | `300` | Test timeout in seconds |
| `asyncio_mode` | `"strict"` | Asyncio test mode |
| `norecursedirs` | `"build _build node_modules tests/support"` | Directories to skip |
| `python_files` | `"*_tests.py *_test.py test_*.py"` | Test file patterns |

**Custom markers:**

[pyproject.toml:80-83]()

- `sampledata`: Tests requiring `bokeh.sampledata`
- `selenium`: Tests requiring Selenium browser automation

**Filter warnings:** The configuration includes extensive warning filters to suppress known deprecations from third-party libraries and expected warnings in test scenarios.

**Sources:** [pyproject.toml:75-113]()

### mypy Configuration

The `[tool.mypy]` section configures static type checking:

[pyproject.toml:119-136]()

**Core settings:**

| Setting | Value | Purpose |
|---------|-------|---------|
| `python_version` | `"3.13"` | Target Python version |
| `mypy_path` | `"src/typings/"` | Custom type stubs location |
| `files` | `["src/typings", "src/bokeh", "release", "tests"]` | Paths to check |
| `strict` | `true` | Enable all strict checks |

**Overrides:** The configuration includes module-specific overrides to incrementally enable type checking:

[pyproject.toml:182-279]()

Most modules initially have `ignore_errors = true`, with specific modules explicitly enabled for type checking, including:
- `bokeh.colors.*`
- `bokeh.command.*`
- `bokeh.core.property.*` (many submodules)
- `bokeh.document.*`
- `bokeh.util.*`
- Selected test modules

**Sources:** [pyproject.toml:119-279]()

### ruff Configuration

The `[tool.ruff]` section configures the Ruff linter:

[pyproject.toml:143-179]()

**Basic settings:**

| Setting | Value | Purpose |
|---------|-------|---------|
| `line-length` | `165` | Maximum line length |
| `target-version` | `"py310"` | Target Python version |

**Lint rules enabled:**

[pyproject.toml:150]()

```
["B", "COM", "E", "F", "NPY", "RUF", "TID", "UP", "W"]
```

These correspond to:
- `B`: flake8-bugbear
- `COM`: flake8-commas
- `E`: pycodestyle errors
- `F`: Pyflakes
- `NPY`: NumPy-specific rules
- `RUF`: Ruff-specific rules
- `TID`: flake8-tidy-imports
- `UP`: pyupgrade
- `W`: pycodestyle warnings

**Ignored rules:** Specific rules are disabled to accommodate existing code style:

[pyproject.toml:151-177]()

Notable exceptions include `B006` (mutable argument defaults), `E731` (lambda assignments), and `RUF012` (mutable class attributes).

**Sources:** [pyproject.toml:143-179]()

### coverage Configuration

Code coverage configuration appears in two sections:

[pyproject.toml:115-117]()

```toml
[tool.coverage.run]
source = ["src/bokeh"]
omit = ["*/sampledata/*", "*/sphinxext/*", "*/tmp/tmp*.py"]
```

[pyproject.toml:137-141]()

```toml
[tool.coverage.report]
exclude_also = [
    "if TYPE_CHECKING:",
    "@overload",
]
```

These settings ensure coverage measurement focuses on core library code while excluding type checking blocks and overload definitions.

**Sources:** [pyproject.toml:115-141]()

## Conda Environment Files

Bokeh maintains multiple conda environment specifications to support different testing scenarios, Python versions, and build/release workflows.

### Environment File Structure

```mermaid
graph TB
    subgraph "Test Environments - Python Versions"
        TEST310["environment-test-3.10.yml"]
        TEST311["environment-test-3.11.yml"]
        TEST312["environment-test-3.12.yml"]
        TEST313["environment-test-3.13.yml"]
    end
    
    subgraph "Special Test Environments"
        MINIMAL["environment-test-minimal-deps.yml"]
        DOWNSTREAM["environment-test-downstream.yml"]
    end
    
    subgraph "Build and Release"
        BUILD["environment-build.yml"]
        REL_BUILD["environment-release-build.yml"]
        REL_DEPLOY["environment-release-deploy.yml"]
    end
    
    subgraph "Dependency Categories"
        RUNTIME["Runtime Dependencies"]
        TESTS["Test Tools"]
        EXAMPLES["Example Dependencies"]
        DOCS["Documentation Tools"]
        BUILD_TOOLS["Build Tools"]
    end
    
    TEST310 --> RUNTIME
    TEST310 --> TESTS
    TEST310 --> EXAMPLES
    TEST310 --> DOCS
    
    TEST311 --> RUNTIME
    TEST311 --> TESTS
    TEST311 --> EXAMPLES
    TEST311 --> DOCS
    
    TEST312 --> RUNTIME
    TEST312 --> TESTS
    TEST312 --> EXAMPLES
    TEST312 --> DOCS
    
    TEST313 --> RUNTIME
    TEST313 --> TESTS
    
    MINIMAL --> RUNTIME
    MINIMAL --> TESTS
    
    DOWNSTREAM --> RUNTIME
    DOWNSTREAM --> TESTS
    
    BUILD --> BUILD_TOOLS
    REL_BUILD --> BUILD_TOOLS
    REL_BUILD --> DOCS
    REL_DEPLOY --> BUILD_TOOLS
```

**Sources:** [conda/environment-test-3.10.yml:1-90](), [conda/environment-test-3.11.yml:1-90](), [conda/environment-test-3.12.yml:1-92](), [conda/environment-test-3.13.yml:1-93](), [conda/environment-test-minimal-deps.yml:1-75](), [conda/environment-test-downstream.yml:1-24](), [conda/environment-build.yml:1-15](), [conda/environment-release-build.yml:1-46](), [conda/environment-release-deploy.yml:1-16]()

### Standard Test Environments

The four main test environment files (`environment-test-3.10.yml` through `environment-test-3.13.yml`) share a common structure with version-specific variations:

[conda/environment-test-3.10.yml:1-90]()

**Common dependency categories:**

| Category | Key Packages | Purpose |
|----------|-------------|---------|
| **Runtime** | `numpy`, `pandas`, `jinja2`, `tornado`, `narwhals` | Core library dependencies |
| **Tests** | `pytest`, `selenium`, `firefox`, `geckodriver` | Test execution and browser automation |
| **Examples** | `flask`, `scikit-learn`, `sympy` | Running example code |
| **Documentation** | `sphinx`, `pydata_sphinx_theme` | Building documentation |

**Version-specific notes:**

- **Python 3.13** ([conda/environment-test-3.13.yml:1-93]()): Uses `conda-forge/label/python_rc` channel and omits packages not yet available (`channels`, `nbconvert`, `h5py`, `notebook`)
- **Python 3.12** ([conda/environment-test-3.12.yml:1-92]()): Some packages like `squarify` installed via pip instead of conda
- **Python 3.10-3.11** ([conda/environment-test-3.10.yml:1-90](), [conda/environment-test-3.11.yml:1-90]()): Full package availability

**Node.js version:** All test environments pin Node.js to version 20:

```yaml
- nodejs 20.*
```

This ensures consistent BokehJS compilation across environments.

**Sources:** [conda/environment-test-3.10.yml:1-90](), [conda/environment-test-3.11.yml:1-90](), [conda/environment-test-3.12.yml:1-92](), [conda/environment-test-3.13.yml:1-93]()

### Minimal Dependencies Environment

The `environment-test-minimal-deps.yml` file tests compatibility with minimum supported dependency versions:

[conda/environment-test-minimal-deps.yml:1-75]()

**Key constraints:**

| Package | Constraint | Purpose |
|---------|-----------|---------|
| `narwhals` | `<1.14` | Test lower bound compatibility |
| `numpy` | `<1.25` | Test lower bound compatibility |
| `pandas` | `1*,>=1.2` | Pin to pandas 1.x series |
| `tornado` | `6.2.*` | Pin to specific version |

This environment omits optional dependencies like `networkx`, `scipy`, and `bokeh_sampledata` to verify the library works with minimal requirements.

**Sources:** [conda/environment-test-minimal-deps.yml:1-75]()

### Downstream Testing Environment

The `environment-test-downstream.yml` file defines a lightweight environment for testing downstream compatibility:

[conda/environment-test-downstream.yml:1-24]()

This minimal environment includes only runtime dependencies and pytest, enabling fast validation that API changes don't break downstream consumers.

**Sources:** [conda/environment-test-downstream.yml:1-24]()

### Build Environments

Three specialized environments support building and releasing:

**`environment-build.yml`**: Basic build environment

[conda/environment-build.yml:1-15]()

Contains `conda-build`, `setuptools`, `nodejs`, and `ripgrep` for package building.

**`environment-release-build.yml`**: Full release build environment

[conda/environment-release-build.yml:1-46]()

Extends the basic build environment with documentation dependencies (`sphinx`, `bokeh_sampledata`) and example dependencies needed for building release documentation.

**`environment-release-deploy.yml`**: Deployment environment

[conda/environment-release-deploy.yml:1-16]()

Contains `anaconda-client`, `twine`, and `boto3` for uploading packages to PyPI, Anaconda Cloud, and CDN.

**Sources:** [conda/environment-build.yml:1-15](), [conda/environment-release-build.yml:1-46](), [conda/environment-release-deploy.yml:1-16]()

## Pre-commit Configuration

The `.pre-commit-config.yaml` file defines automated code quality checks that run before commits are pushed to the repository.

### Hook Execution Flow

```mermaid
graph LR
    DEVELOPER["Developer runs<br/>git push"]
    
    subgraph "Pre-commit Framework"
        RUFF_PRE["ruff<br/>(pre-commit stage)"]
        VALIDATE["validate-pyproject"]
        CHECK_YAML["check-yaml"]
        CHECK_JSON["check-json"]
    end
    
    subgraph "Local Hooks (conda)"
        CODE_QUAL["run-code-quality<br/>tests/codebase/test_code_quality.py"]
        ESLINT["run-eslint<br/>tests/codebase/test_eslint.py"]
        ISORT["run-isort<br/>tests/codebase/test_isort.py"]
        RUFF_CHECK["run-ruff<br/>tests/codebase/test_ruff.py"]
        VERMIN["run-vermin<br/>tests/codebase/test_vermin.py"]
        LICENSE["validate-license<br/>tests/codebase/test_license.py"]
        EXCLUSIONS["check-exclusions<br/>tests/codebase -k test_no"]
        OPTIMIZED["check-optimized<br/>test_python_execution_with_OO.py"]
        WINDOWS["check-windows-filenames<br/>test_windows_reserved_filenames.py"]
        PROTECT["protect-branches<br/>scripts/hooks/protect_branches.py"]
    end
    
    DEVELOPER --> RUFF_PRE
    RUFF_PRE --> VALIDATE
    VALIDATE --> CHECK_YAML
    CHECK_YAML --> CHECK_JSON
    CHECK_JSON --> CODE_QUAL
    CODE_QUAL --> ESLINT
    ESLINT --> ISORT
    ISORT --> RUFF_CHECK
    RUFF_CHECK --> VERMIN
    VERMIN --> LICENSE
    LICENSE --> EXCLUSIONS
    EXCLUSIONS --> OPTIMIZED
    OPTIMIZED --> WINDOWS
    WINDOWS --> PROTECT
    
    PROTECT --> SUCCESS["Push allowed"]
```

**Sources:** [.pre-commit-config.yaml:1-90]()

### Hook Configuration

The configuration uses `default_stages: [pre-push]` to run checks before pushing rather than before each commit:

[.pre-commit-config.yaml:5]()

**External hooks:**

[.pre-commit-config.yaml:8-27]()

| Hook | Repository | Purpose |
|------|-----------|---------|
| `ruff` | `astral-sh/ruff-pre-commit` | Fast Python linting (runs at pre-commit stage) |
| `validate-pyproject` | `abravalheri/validate-pyproject` | Validates `pyproject.toml` structure |
| `check-yaml` | `pre-commit/pre-commit-hooks` | YAML syntax validation |
| `check-json` | `pre-commit/pre-commit-hooks` | JSON syntax validation |

**Local hooks:** These hooks run pytest tests from the codebase test suite:

[.pre-commit-config.yaml:29-90]()

| Hook ID | Entry Point | Purpose |
|---------|-------------|---------|
| `run-code-quality` | `pytest tests/codebase/test_code_quality.py` | General code quality checks |
| `run-eslint` | `pytest tests/codebase/test_eslint.py` | JavaScript/TypeScript linting |
| `run-isort` | `pytest tests/codebase/test_isort.py` | Import sorting verification |
| `run-ruff` | `pytest tests/codebase/test_ruff.py` | Ruff configuration validation |
| `run-vermin` | `pytest tests/codebase/test_vermin.py` | Python version compatibility check |
| `validate-license` | `pytest tests/codebase/test_license.py` | License header validation |
| `check-exclusions` | `pytest tests/codebase -k test_no` | Package exclusion verification |
| `check-optimized` | `pytest tests/codebase/test_python_execution_with_OO.py` | Python -OO mode compatibility |
| `check-windows-filenames` | `pytest tests/codebase/test_windows_reserved_filenames.py` | Windows filename validation |
| `protect-branches` | `python scripts/hooks/protect_branches.py` | Branch protection |

All local hooks use `language: conda` to run in the project's conda environment and `pass_filenames: false` since they operate on the entire codebase.

**Sources:** [.pre-commit-config.yaml:1-90]()

## Conda Package Recipe

The `conda/recipe/meta.yaml` file defines the conda package structure:

[conda/recipe/meta.yaml:1-52]()

### Recipe Structure

```mermaid
graph TB
    META["meta.yaml"]
    
    subgraph "Dynamic Loading"
        LOAD["load_file_data<br/>'../../pyproject.toml'"]
    end
    
    subgraph "Package Definition"
        PKG_NAME["package.name: bokeh"]
        PKG_VER["package.version: {{ VERSION }}"]
    end
    
    subgraph "Source"
        SOURCE["url: ../../dist/bokeh-{{ VERSION }}-py3-none-any.whl"]
    end
    
    subgraph "Build"
        NOARCH["noarch: python"]
        SCRIPT["script: pip install wheel"]
        ENTRY["entry_points: bokeh command"]
    end
    
    subgraph "Requirements"
        BUILD_REQ["build: jinja2, setuptools, etc."]
        HOST_REQ["host: python >=3.10"]
        RUN_REQ["run: dependencies from pyproject.toml"]
    end
    
    subgraph "Metadata"
        LICENSE["license: BSD-3-Clause"]
        URLS["home/doc/dev URLs"]
    end
    
    META --> LOAD
    LOAD --> PKG_NAME
    LOAD --> PKG_VER
    
    META --> SOURCE
    META --> NOARCH
    META --> SCRIPT
    META --> ENTRY
    META --> BUILD_REQ
    META --> HOST_REQ
    META --> RUN_REQ
    META --> LICENSE
    META --> URLS
    
    LOAD -.->|"data['project']['dependencies']"| RUN_REQ
```

**Sources:** [conda/recipe/meta.yaml:1-52]()

### Key Features

**Dynamic data loading:**

[conda/recipe/meta.yaml:1]()

The recipe loads `pyproject.toml` at build time using Jinja2 templating to extract dependencies and metadata.

**Version injection:**

[conda/recipe/meta.yaml:5]()

The `VERSION` environment variable is set by the build workflow and injected into the recipe.

**Noarch build:**

[conda/recipe/meta.yaml:11]()

The package is marked as `noarch: python`, meaning it's platform-independent (pure Python with bundled JavaScript).

**Dependency extraction:**

[conda/recipe/meta.yaml:41-43]()

```yaml
{% for dep in data['project']['dependencies'] %}
- {{ dep.lower().split(";")[0] }}
{% endfor %}
```

Runtime dependencies are automatically extracted from `pyproject.toml`, with environment markers (`;`) stripped for conda compatibility.

**Sources:** [conda/recipe/meta.yaml:1-52]()

## Integration with Build and CI/CD

The configuration files work together to support the complete development lifecycle:

```mermaid
graph TB
    subgraph "Developer Workstation"
        DEV["Developer"]
        GIT["git push"]
    end
    
    subgraph "Pre-commit Hooks"
        HOOKS[".pre-commit-config.yaml"]
        CHECKS["Code quality checks"]
    end
    
    subgraph "Configuration Sources"
        PYPROJECT["pyproject.toml"]
        CONDA_TEST["conda/environment-test-*.yml"]
        CONDA_BUILD["conda/environment-release-build.yml"]
        RECIPE["conda/recipe/meta.yaml"]
    end
    
    subgraph "Build System"
        SETUPPY["setup.py"]
        NODE_BUILD["node make build"]
        PIP_BUILD["python -m build"]
    end
    
    subgraph "Testing"
        PYTEST["pytest"]
        MYPY["mypy"]
        RUFF["ruff"]
    end
    
    subgraph "CI Workflows"
        GH_CI["GitHub Actions<br/>bokeh-ci.yml"]
        GH_JS["GitHub Actions<br/>bokehjs-ci.yml"]
    end
    
    subgraph "Release"
        CONDA_BUILD_PKG["conda-build"]
        PYPI["PyPI"]
        ANACONDA["Anaconda Cloud"]
    end
    
    DEV --> GIT
    GIT --> HOOKS
    HOOKS --> CHECKS
    
    CHECKS --> GH_CI
    CHECKS --> GH_JS
    
    PYPROJECT --> SETUPPY
    PYPROJECT --> PYTEST
    PYPROJECT --> MYPY
    PYPROJECT --> RUFF
    
    CONDA_TEST --> GH_CI
    CONDA_TEST --> GH_JS
    
    PYPROJECT --> SETUPPY
    SETUPPY --> NODE_BUILD
    NODE_BUILD --> PIP_BUILD
    
    GH_CI --> PYTEST
    GH_CI --> MYPY
    GH_CI --> RUFF
    
    CONDA_BUILD --> CONDA_BUILD_PKG
    RECIPE --> CONDA_BUILD_PKG
    PYPROJECT --> RECIPE
    
    PIP_BUILD --> PYPI
    CONDA_BUILD_PKG --> ANACONDA
```

**Sources:** [pyproject.toml:1-180](), [.pre-commit-config.yaml:1-90](), [conda/environment-test-3.10.yml:1-90](), [conda/environment-release-build.yml:1-46](), [conda/recipe/meta.yaml:1-52]()

### Configuration Flow

1. **Development**: Developers work in conda environments defined by `environment-test-*.yml` files
2. **Pre-commit**: Before pushing, `.pre-commit-config.yaml` runs quality checks that read configuration from `pyproject.toml`
3. **CI Testing**: GitHub Actions workflows create conda environments and run tests using `pytest`, `mypy`, and `ruff` settings from `pyproject.toml`
4. **Building**: `setup.py` reads metadata from `pyproject.toml` to build the Python package
5. **Release**: `conda/recipe/meta.yaml` loads `pyproject.toml` to generate conda packages

This centralized configuration approach ensures consistency across all development, testing, and release processes.