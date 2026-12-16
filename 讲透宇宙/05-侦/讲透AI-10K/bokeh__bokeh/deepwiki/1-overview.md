<!-- source: DeepWiki mcp.deepwiki.com · repo bokeh/bokeh · page 1 Overview · fetched 2026-11-19 -->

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

