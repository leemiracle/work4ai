<!-- source: DeepWiki mcp.deepwiki.com · repo bokeh/bokeh · page 3 Python Library · fetched 2026-11-19 -->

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

