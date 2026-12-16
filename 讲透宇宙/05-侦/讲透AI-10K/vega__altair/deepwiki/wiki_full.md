# Page: Overview of Altair

# Overview of Altair

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [NOTES_FOR_MAINTAINERS.md](NOTES_FOR_MAINTAINERS.md)
- [README.md](README.md)
- [RELEASING.md](RELEASING.md)
- [altair/__init__.py](altair/__init__.py)
- [doc/_static/custom.css](doc/_static/custom.css)
- [doc/_static/theme_overrides.css](doc/_static/theme_overrides.css)
- [doc/case_studies/exploring-weather.rst](doc/case_studies/exploring-weather.rst)
- [doc/conf.py](doc/conf.py)
- [doc/getting_started/installation.rst](doc/getting_started/installation.rst)
- [doc/getting_started/overview.rst](doc/getting_started/overview.rst)
- [doc/getting_started/project_philosophy.rst](doc/getting_started/project_philosophy.rst)
- [doc/getting_started/starting.rst](doc/getting_started/starting.rst)
- [doc/releases/changes.rst](doc/releases/changes.rst)
- [doc/user_guide/api.rst](doc/user_guide/api.rst)
- [images/cars.png](images/cars.png)
- [images/cars_scatter_bar.gif](images/cars_scatter_bar.gif)
- [paper/paper.bib](paper/paper.bib)
- [paper/paper.md](paper/paper.md)
- [paper/seattle_weather_interactive.png](paper/seattle_weather_interactive.png)
- [sphinxext/altairgallery.py](sphinxext/altairgallery.py)
- [tests/test_toplevel.py](tests/test_toplevel.py)
- [tools/__init__.py](tools/__init__.py)
- [tools/generate_api_docs.py](tools/generate_api_docs.py)

</details>



Altair is a declarative statistical visualization library for Python that provides an expressive, concise API for creating interactive data visualizations. Built on the [Vega-Lite](https://vega.github.io/vega-lite/) JSON specification, Altair emphasizes a declarative approach that allows users to focus on describing what they want to visualize rather than how to draw it. This overview introduces the core architecture, key components, and fundamental principles of the Altair codebase.

For information about architecture and design principles, see [Architecture and Design Principles](#1.1). For information about installation procedures, see [Installation and Dependencies](#1.2).

## Architecture and Design Philosophy

Altair follows a layered architecture that separates concerns between the Python API, the underlying Vega-Lite specification, and the rendering system:

```mermaid
flowchart TD
    subgraph UserCode["User Code"]
        UC["Chart Creation\n(alt.Chart)"]
    end

    subgraph CoreAPI["Core API"]
        CA["Chart API\n(altair.api.Chart)"]
        SGW["Schema Generation\n(tools/generate_schema_wrapper.py)"]
        SAP["Schema API\n(altair.utils.schemapi.SchemaBase)"]
        VLS["Vega-Lite Schema JSON"]
    end

    subgraph Data["Data Processing"]
        DT["Data Transformers\n(altair.utils.data)"]
        VF["VegaFusion Integration"]
    end

    subgraph Rendering["Rendering System"]
        RR["Renderer Registry\n(altair.utils.display.RendererRegistry)"]
        SR["Save/Export\n(altair.api.TopLevelMixin.save)"]
        DR["Display Renderers\n(html, svg, png)"]
    end

    UC --> CA
    VLS --> SGW
    SGW --> SAP
    SAP --> CA
    UC --> DT
    DT --> VF
    CA --> SR
    CA --> RR
    RR --> DR
```

Sources: [altair/__init__.py:51](), [tools/generate_schema_wrapper.py:1-25](), [altair/utils/schemapi.py:1](), [paper/paper.md:61-76]()

### Key Design Principles

1.  **Code Generation from Schema**: Much of Altair's Python code is generated from the Vega-Lite JSON schema, ensuring strict conformance to the specification [paper/paper.md:78-81]().
2.  **Declarative Grammar**: Visualizations are specified by mapping data to visual properties (position, color, size) using a visualization grammar [paper/paper.md:61-66]().
3.  **Composition over Configuration**: Complex visualizations are built by combining simpler charts (layering, concatenation) using a view composition algebra [paper/paper.md:67-69]().
4.  **Extensible Plugin System**: Altair provides multiple extension points through registries for renderers, data transformers, and themes [doc/user_guide/api.rst:174-191]().

## Chart Creation Flow

The typical flow of creating and displaying a chart in Altair follows these steps:

```mermaid
flowchart LR
    Data["Data Source\n(DataFrame, Dict, URL)"] --> Chart["alt.Chart()"]
    Chart --> Mark["mark_*()\n(point, bar, line, etc.)"]
    Mark --> Encode["encode()\n(x, y, color, etc.)"]
    Encode --> Interactive["add_params()\n(selection, parameters)"]
    Interactive --> Rendered["Rendered Visualization\n(HTML, SVG, PNG)"]
```

Sources: [README.md:30-41](), [README.md:49-74](), [paper/paper.md:92-100]()

## Core Components

### Chart API

The `Chart` class is the primary entry point for creating visualizations. It inherits from `TopLevelMixin` which provides high-level methods for saving and displaying [doc/user_guide/api.rst:15-30]().

| Class | Role |
|-------|------|
| `Chart` | Main class for unit visualizations [altair/__init__.py:51]() |
| `LayerChart` | For overlapping multiple charts [doc/user_guide/api.rst:26]() |
| `ConcatChart` | For horizontal/vertical concatenation [doc/user_guide/api.rst:23]() |
| `FacetChart` | For creating trellis plots [doc/user_guide/api.rst:24]() |

Sources: [doc/user_guide/api.rst:22-29](), [altair/__init__.py:51]()

### Schema Generation System

The schema generation system converts the Vega-Lite JSON schema into Python classes. This process is driven by `tools/generate_schema_wrapper.py` [NOTES_FOR_MAINTAINERS.md:9-14]().

```mermaid
flowchart TD
    VLSchema["Vega-Lite Schema JSON"] --> SchemaGen["tools/generate_schema_wrapper.py"]
    SchemaGen --> CoreSchema["altair/vegalite/v6/schema/core.py"]
    SchemaGen --> Channels["altair/vegalite/v6/schema/channels.py"]
    SchemaGen --> Mixins["altair/vegalite/v6/schema/mixins.py"]
    
    CoreSchema --> SchemaBase["altair.utils.schemapi.SchemaBase"]
    Channels --> EncodingChannels["X, Y, Color, etc."]
    Mixins --> MarkMethods["mark_*, encode()"]
```

Sources: [NOTES_FOR_MAINTAINERS.md:3-25](), [tools/generate_api_docs.py:192-200]()

### Data Handling

Altair works with various data sources and provides transformation capabilities through the `altair.datasets` and `altair.utils.data` modules.

| Data Source Type | Description |
|------------------|-------------|
| pandas DataFrame | Standard in-memory tabular data [README.md:33-35]() |
| URL string | Remote data sources to avoid embedding large JSON [paper/paper.md:70-73]() |
| vega_datasets | Built-in example datasets with multi-backend support [altair/__init__.py:126]() |

For details, see [Data Handling and Transformation](#3).

Sources: [altair/__init__.py:126](), [tools/generate_api_docs.py:113-123]()

### Rendering and Display

The rendering system uses a registry pattern to support different display environments like JupyterLab, VS Code, or static HTML export [README.md:84-87]().

- **Renderers**: Registered via `alt.renderers.register` [doc/user_guide/api.rst:189]().
- **Export**: Handled via `vl-convert` for PNG/SVG/PDF formats [NOTES_FOR_MAINTAINERS.md:46-52]().
- **Jupyter**: Integrated via the `JupyterChart` class [altair/__init__.py:238]().

Sources: [README.md:80-89](), [doc/getting_started/installation.rst:27-32]()

## Installation and Version Information

Altair can be installed using pip or conda, with optional extras for specialized functionality [doc/getting_started/installation.rst:8-18]().

```bash
# Install with all dependencies (vegafusion, vl-convert, etc.)
pip install "altair[all]"
```

Key version information:
- **Altair Version**: `6.1.0dev` [altair/__init__.py:2](), [doc/conf.py:82]()
- **Documentation Build**: Uses Sphinx with `pydata_sphinx_theme` [doc/conf.py:32-45](), [doc/conf.py:136]()

Sources: [doc/getting_started/installation.rst:8-32](), [altair/__init__.py:2]()

## Extension Points

Altair provides several extension mechanisms for customization:
- **Themes**: Managed via `altair.theme` [doc/user_guide/api.rst:174-191]().
- **Data Transformers**: Plugin architecture for processing data before visualization [NOTES_FOR_MAINTAINERS.md:44]().
- **Custom Renderers**: Registry for different output formats [doc/user_guide/api.rst:189]().

Sources: [doc/user_guide/api.rst:174-261](), [NOTES_FOR_MAINTAINERS.md:44-58]()

---

# Page: Architecture and Design Principles

# Architecture and Design Principles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [NOTES_FOR_MAINTAINERS.md](NOTES_FOR_MAINTAINERS.md)
- [README.md](README.md)
- [RELEASING.md](RELEASING.md)
- [altair/utils/__init__.py](altair/utils/__init__.py)
- [altair/utils/core.py](altair/utils/core.py)
- [altair/utils/schemapi.py](altair/utils/schemapi.py)
- [doc/getting_started/installation.rst](doc/getting_started/installation.rst)
- [doc/user_guide/compound_charts.rst](doc/user_guide/compound_charts.rst)
- [doc/user_guide/configuration.rst](doc/user_guide/configuration.rst)
- [doc/user_guide/customization.rst](doc/user_guide/customization.rst)
- [doc/user_guide/internals.rst](doc/user_guide/internals.rst)
- [images/cars.png](images/cars.png)
- [images/cars_scatter_bar.gif](images/cars_scatter_bar.gif)
- [pyproject.toml](pyproject.toml)
- [tests/test_toplevel.py](tests/test_toplevel.py)
- [tests/utils/test_schemapi.py](tests/utils/test_schemapi.py)
- [tools/__init__.py](tools/__init__.py)
- [tools/schemapi/schemapi.py](tools/schemapi/schemapi.py)
- [tools/update_init_file.py](tools/update_init_file.py)
- [uv.lock](uv.lock)

</details>



This page explains the high-level architecture and design principles of Altair, detailing the layered design, the declarative approach, and the relationship between the Python API and Vega-Lite specifications.

## Key Design Principles

Altair is built on several core design principles that prioritize a user-friendly Pythonic interface while maintaining strict adherence to the Vega-Lite grammar:

1.  **Declarative Visualization**: Users describe *what* the visualization should look like (data, marks, encodings) rather than *how* to render pixels on a screen [README.md:8-11]().
2.  **Schema-Driven API**: The majority of Altair's classes are automatically generated from the Vega-Lite JSON schema, ensuring 1:1 parity with the underlying specification [altair/utils/schemapi.py:1-2]().
3.  **Type Safety and Validation**: By using `jsonschema`, Altair validates the chart specification against the Vega-Lite requirements during object instantiation or serialization [altair/utils/schemapi.py:124-160]().
4.  **Data Agnostic**: Through the use of `narwhals`, Altair supports multiple data backends including pandas, polars, and pyarrow [pyproject.toml:24-25]().

Sources: [README.md:8-11](), [altair/utils/schemapi.py:1-2](), [altair/utils/schemapi.py:124-160](), [pyproject.toml:24-25]()

## Layered Architecture Overview

Altair's architecture separates the high-level Pythonic API from the low-level JSON specification and the final rendering process.

### System Components and Code Entities
The following diagram maps high-level architectural concepts to specific classes and modules within the codebase.

```mermaid
flowchart TD
    subgraph "User Interface Layer"
        Chart["alt.Chart (altair/vegalite/v6/api.py)"]
        Shorthand["parse_shorthand (altair/utils/core.py)"]
    end

    subgraph "Schema Logic Layer"
        SchemaBase["SchemaBase (altair/utils/schemapi.py)"]
        CoreSchema["core.py (Generated Classes)"]
        Validation["validate_jsonschema (altair/utils/schemapi.py)"]
    end

    subgraph "Data Transformation Layer"
        Registry["PluginRegistry (altair/utils/plugin_registry.py)"]
        Sanitize["sanitize_pandas_dataframe (altair/utils/core.py)"]
        Narwhals["narwhals (External Dependency)"]
    end

    subgraph "Output & Rendering Layer"
        ToDict["to_dict (altair/utils/schemapi.py)"]
        VlConvert["vl-convert (Optional Dependency)"]
        Html["spec_to_html (altair/utils/html.py)"]
    end

    Chart --> Shorthand
    Chart --> SchemaBase
    SchemaBase --> CoreSchema
    CoreSchema --> Validation
    Chart --> Registry
    Registry --> Sanitize
    Sanitize --> Narwhals
    Chart --> ToDict
    ToDict --> VlConvert
    ToDict --> Html
```
Sources: [altair/vegalite/v6/api.py:1-20](), [altair/utils/schemapi.py:1-30](), [altair/utils/core.py:1-40](), [altair/utils/plugin_registry.py:1-15](), [pyproject.toml:18-25]()

## Schema-to-Python Mapping

Altair's core engine is `SchemaBase`, a class designed to wrap JSON schema definitions into Python objects.

### Data Flow: From Python Object to JSON Spec
When a user defines a chart, Altair builds a tree of `SchemaBase` objects. The final step is converting this tree into a JSON dictionary that Vega-Lite understands.

```mermaid
sequenceDiagram
    participant U as User Code
    participant C as Chart Object
    participant S as SchemaBase
    participant V as jsonschema Validator
    participant J as Vega-Lite JSON

    U->>C: alt.Chart(data).mark_point().encode(x='col')
    C->>S: Instantiate generated classes (X, MarkDef, etc.)
    Note over S: Store attributes in _args and _kwds
    U->>C: chart.to_dict()
    C->>S: Recursive call to to_dict()
    S->>V: validate_jsonschema(spec, schema)
    V-->>S: Success / ValidationError
    S-->>C: Return Python Dictionary
    C-->>J: Final Vega-Lite Specification
```

### Key Classes in `schemapi.py`
- `SchemaBase`: The root class for all generated objects. It handles the internal storage of attributes and the conversion logic [altair/utils/schemapi.py:31-32]().
- `Undefined`: A sentinel value used to distinguish between a property being explicitly set to `None` versus not being set at all [altair/utils/schemapi.py:31-32]().
- `validate_jsonschema`: The primary entry point for validation, which utilizes the `jsonschema` library to check the specification against the draft-07 URL [altair/utils/schemapi.py:70-71](), [altair/utils/schemapi.py:124-130]().

Sources: [altair/utils/schemapi.py:31-32](), [altair/utils/schemapi.py:70-71](), [altair/utils/schemapi.py:124-160]()

## Data Handling and Shorthand Parsing

Altair simplifies chart creation through a "shorthand" syntax that is parsed into formal schema objects.

### Shorthand Logic
The `parse_shorthand` function in `altair/utils/core.py` uses regular expressions to decompose strings like `count(Horsepower):Q` into their constituent parts:
- **Aggregate**: `count`
- **Field**: `Horsepower`
- **Type**: `quantitative` (Q)

| Shorthand Code | Full Type Name | Mapping Entity |
| :--- | :--- | :--- |
| `Q` | `quantitative` | `TYPECODE_MAP` [altair/utils/core.py:71-77]() |
| `O` | `ordinal` | `TYPECODE_MAP` [altair/utils/core.py:71-77]() |
| `N` | `nominal` | `TYPECODE_MAP` [altair/utils/core.py:71-77]() |
| `T` | `temporal` | `TYPECODE_MAP` [altair/utils/core.py:71-77]() |
| `G` | `geojson` | `TYPECODE_MAP` [altair/utils/core.py:71-77]() |

### Data Sanitization
Before serialization, dataframes are passed through `sanitize_pandas_dataframe` or `sanitize_narwhals_dataframe`. This ensures that:
1.  Date-time objects are converted to ISO strings [altair/utils/core.py:257-266]().
2.  Special floating-point values (NaN, Inf) are handled correctly for JSON compatibility.
3.  Column names are stringified to prevent JSON key errors.

Sources: [altair/utils/core.py:71-77](), [altair/utils/core.py:213-221](), [altair/utils/core.py:228-266]()

## Rendering and Plugin System

Altair does not render charts itself; it generates specifications that are rendered by Javascript libraries (Vega-Lite/Vega). The connection is managed by a `PluginRegistry`.

### Renderer Registry
The `renderers` registry allows Altair to support multiple output environments (Jupyter, VS Code, Browser) by switching how the JSON spec is wrapped in HTML or metadata.
- **Mimetype Renderers**: Return a dictionary of data keyed by MIME types for Jupyter integration.
- **HTML Renderers**: Use `Jinja2` templates to create a full HTML page with `vega-embed` [pyproject.toml:20-21]().

### Exporting via `vl-convert`
For static exports (PNG, SVG, PDF), Altair integrates with `vl-convert-python`. This library provides a Rust-based engine to perform the Vega-Lite to Vega conversion and subsequent image rendering without requiring a full browser environment [pyproject.toml:58-60]().

Sources: [altair/utils/plugin_registry.py:15-20](), [pyproject.toml:20-21](), [pyproject.toml:58-60]()

---

# Page: Installation and Dependencies

# Installation and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [NOTES_FOR_MAINTAINERS.md](NOTES_FOR_MAINTAINERS.md)
- [README.md](README.md)
- [RELEASING.md](RELEASING.md)
- [doc/_static/custom.css](doc/_static/custom.css)
- [doc/_static/theme_overrides.css](doc/_static/theme_overrides.css)
- [doc/case_studies/exploring-weather.rst](doc/case_studies/exploring-weather.rst)
- [doc/getting_started/installation.rst](doc/getting_started/installation.rst)
- [doc/getting_started/overview.rst](doc/getting_started/overview.rst)
- [doc/getting_started/project_philosophy.rst](doc/getting_started/project_philosophy.rst)
- [doc/getting_started/resources.rst](doc/getting_started/resources.rst)
- [doc/getting_started/starting.rst](doc/getting_started/starting.rst)
- [images/cars.png](images/cars.png)
- [images/cars_scatter_bar.gif](images/cars_scatter_bar.gif)
- [sphinxext/altairgallery.py](sphinxext/altairgallery.py)
- [tests/test_toplevel.py](tests/test_toplevel.py)
- [tools/__init__.py](tools/__init__.py)

</details>



This page documents how to install Altair and its dependencies for different use cases. It covers standard installation methods, optional components, and setup for development environments.

## Basic Installation

Altair is a declarative statistical visualization library for Python [README.md:8-11](). It can be installed using standard Python package managers:

### Using pip
```bash
pip install altair
```

### Using conda
```bash
conda install altair -c conda-forge
```

Sources: [README.md:92-100](), [doc/getting_started/installation.rst:14-19]()

## Installation Options

Altair provides several "extras" to simplify the installation of optional features [doc/getting_started/installation.rst:8-32]().

| Option | Command | Description |
| :--- | :--- | :--- |
| **Standard** | `pip install altair` | Minimum dependencies for generating Vega-Lite JSON. |
| **Full** | `pip install "altair[all]"` | Includes all optional dependencies (vegafusion, vl-convert, etc.). |
| **Save** | `pip install "altair[save]"` | Dependencies for saving to HTML, PNG, SVG, or PDF. |

Sources: [doc/getting_started/installation.rst:8-32]()

## Dependency Architecture

Altair's architecture relies on a core set of Python libraries to generate JSON specifications, while offloading heavy lifting (like image rendering or large data processing) to specialized optional packages.

### System Dependency Mapping
The following diagram bridges the natural language components to the specific code entities and packages used in the Altair ecosystem.

```mermaid
graph TD
    subgraph "Altair Core (altair/)"
        A["alt.Chart"] --> B["alt.utils.schemapi"]
        B --> C["jsonschema validation"]
    end

    subgraph "Data Handling"
        D["alt.datasets"] --> E["vega_datasets"]
        F["Data Transformers"] --> G["narwhals"]
        G --> H["pandas/polars/pyarrow"]
    end

    subgraph "External Helpers (Optional)"
        I["Chart.save()"] -- "calls" --> J["vl_convert"]
        K["alt.data_transformers.enable('vegafusion')"] -- "uses" --> L["vegafusion"]
        M["alt.Chart.to_html()"] -- "uses" --> N["jinja2"]
    end

    C -- "defined in" --> O["project.dependencies"]
    J -- "imported via" --> P["altair.utils._importers"]
    L -- "imported via" --> P
```
Sources: [NOTES_FOR_MAINTAINERS.md:31-72](), [README.md:30-42](), [doc/getting_started/starting.rst:55-63]()

### Dependency Data Flow
This diagram illustrates how dependencies interact during the lifecycle of a visualization.

```mermaid
sequenceDiagram
    participant U as User Code
    participant A as Altair (Python)
    participant N as Narwhals/Pandas
    participant V as vl-convert / VegaFusion
    participant R as Renderer (Browser/IDE)

    U->>A: alt.Chart(df)
    A->>N: Process Data
    U->>A: .mark_point().encode(...)
    A->>A: Validate against Vega-Lite Schema
    alt Save to PNG
        U->>A: .save('plot.png')
        A->>V: Send JSON Spec to vl_convert
        V-->>A: Return Image Bytes
    else Interactive Display
        U->>A: display()
        A->>R: Emit JSON + vega-embed HTML
    end
```
Sources: [doc/getting_started/installation.rst:27-32](), [NOTES_FOR_MAINTAINERS.md:46-53](), [doc/getting_started/starting.rst:165-185]()

## Optional Components

### vl-convert
Used for converting Vega-Lite specifications into static images (PNG, SVG) or Vega specifications without requiring a browser or Node.js [doc/getting_started/resources.rst:75-81](). Altair maintainers ensure compatibility between `vl-convert` and the supported `Vega-Lite` version [NOTES_FOR_MAINTAINERS.md:46-53]().

### VegaFusion
Provides server-side scaling. It accelerates interactive charts by performing data-intensive aggregations on the server and pruning unused columns, which results in smaller JSON payloads for the browser [doc/getting_started/resources.rst:83-89]().

### WebAssembly (WASM) / Pyodide
Altair is compatible with browser-based Python environments. It is included in the official Pyodide distribution and can be installed via `micropip` [doc/getting_started/installation.rst:33-55]().

```python
import micropip
await micropip.install("altair")
```
Sources: [doc/getting_started/installation.rst:43-49]()

## Development Installation

For developers contributing to the repository, Altair uses `uv` for environment management [CONTRIBUTING.md:32-36]().

1. **Clone and Setup**:
   ```bash
   git clone https://github.com/vega/altair.git
   cd altair/
   uv venv -p 3.12
   source .venv/bin/activate  # or .venv\Scripts\activate on Windows
   ```
2. **Install Dev Dependencies**:
   ```bash
   uv sync --all-extras
   ```
3. **Schema Generation**:
   Since much of Altair's API is auto-generated from the Vega-Lite JSON schema, developers must often run the generation task [CONTRIBUTING.md:92-99]():
   ```bash
   uv run task generate-schema-wrapper
   ```

Sources: [CONTRIBUTING.md:18-49](), [CONTRIBUTING.md:72-75](), [NOTES_FOR_MAINTAINERS.md:9-14]()

## Versioning and Releases
Altair's versioning is tied to the underlying Vega-Lite schema version. The `SCHEMA_VERSION` is maintained in `tools/generate_schema_wrapper.py` [NOTES_FOR_MAINTAINERS.md:79-80](). 

When releasing a new version:
- Versions are updated in `altair/__init__.py` and `doc/conf.py` [RELEASING.md:24-28]().
- Packages are published to PyPI using `uv run task publish` [RELEASING.md:42-45]().
- Documentation is published to GitHub Pages using `uv run task doc-publish-clean-build` [RELEASING.md:47-49]().

Sources: [RELEASING.md:1-78](), [NOTES_FOR_MAINTAINERS.md:31-32]()

---

# Page: Core API and Schema Generation

# Core API and Schema Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [altair/__init__.py](altair/__init__.py)
- [altair/utils/__init__.py](altair/utils/__init__.py)
- [altair/utils/core.py](altair/utils/core.py)
- [altair/utils/schemapi.py](altair/utils/schemapi.py)
- [doc/conf.py](doc/conf.py)
- [doc/releases/changes.rst](doc/releases/changes.rst)
- [doc/user_guide/api.rst](doc/user_guide/api.rst)
- [pyproject.toml](pyproject.toml)
- [tests/utils/test_schemapi.py](tests/utils/test_schemapi.py)
- [tools/generate_api_docs.py](tools/generate_api_docs.py)
- [tools/generate_schema_wrapper.py](tools/generate_schema_wrapper.py)
- [tools/schemapi/codegen.py](tools/schemapi/codegen.py)
- [tools/schemapi/schemapi.py](tools/schemapi/schemapi.py)
- [tools/schemapi/utils.py](tools/schemapi/utils.py)
- [tools/update_init_file.py](tools/update_init_file.py)
- [uv.lock](uv.lock)

</details>



This document provides an overview of Altair's core API design and the schema generation system that powers it. The core API is the foundation of Altair, enabling users to create visualizations through a Pythonic interface, while the schema generation system automatically translates the Vega-Lite JSON schema into typed Python classes. Together, these components form the backbone of Altair's programming interface.

For specifics on how to use the API for creating visualizations, see [Chart API](#2.1). For details on the code generation logic, see [Schema Generation System](#2.2).

## Architecture Overview

Altair's Core API and Schema Generation system forms a critical bridge between the Vega-Lite specification (a JSON schema) and Altair's Python interface. This architecture allows Altair to:

1.  Automatically generate Python classes from the Vega-Lite JSON schema using `tools/generate_schema_wrapper.py`.
2.  Provide type-checking and validation for visualization specifications via `jsonschema` [altair/utils/schemapi.py:22-24]().
3.  Convert Python objects to Vega-Lite JSON specifications at runtime using the `SchemaBase.to_dict` method [altair/utils/schemapi.py:571-596]().
4.  Maintain compatibility with the evolving Vega-Lite specification by targeting specific versions [tools/generate_schema_wrapper.py:54-54]().

### Core Architecture
```mermaid
flowchart TB
    VegaLiteSchemaNode["Vega-Lite JSON Schema"] -->|"tools/generate_schema_wrapper.py"| SchemaGeneratorNode["Schema Generator"]
    SchemaGeneratorNode --> CoreClassesNode["Generated Schema Classes (altair.vegalite.v6.schema.core)"]
    SchemaGeneratorNode --> ChannelClassesNode["Generated Channel Classes (altair.vegalite.v6.schema.channels)"]
    CoreClassesNode --> APINode["altair.Chart API"]
    ChannelClassesNode --> APINode
    APINode -->|"Runtime"| ValidationNode["altair.utils.schemapi.validate_jsonschema"]
    ValidationNode --> JSONNode["Final Vega-Lite JSON Spec"]
```

Sources: [tools/generate_schema_wrapper.py:1-48](), [altair/utils/schemapi.py:1-89](), [pyproject.toml:112-117]()

## Schema Generation System

The schema generation system is a build-time process that automatically creates Python classes from the Vega-Lite JSON schema. This enables Altair to provide a type-safe API that closely follows the Vega-Lite specification.

### Schema Generation Process
```mermaid
flowchart TB
    SchemaNode["Vega-Lite JSON Schema"] -->|"load_schema()"| ParseNode["Parse Schema"]
    ParseNode -->|"tools/generate_schema_wrapper.py"| CoreNode["core.py (Schema Wrappers)"]
    ParseNode -->|"tools/generate_schema_wrapper.py"| ChannelsNode["channels.py (Encoding Wrappers)"]
    CoreNode --> TypesNode["_typing.py (TypeAlias Definitions)"]
    ParseNode --> MixinsNode["Mixins (FieldChannelMixin, etc.)"]
```

Sources: [tools/generate_schema_wrapper.py:95-103](), [tools/generate_schema_wrapper.py:107-173](), [tools/schemapi/utils.py:90-113]()

For details, see [Schema Generation System](#2.2).

## Core API Components

The Core API builds on the generated schema classes to provide a user-friendly interface. The primary base class for all generated objects is `SchemaBase` [altair/utils/schemapi.py:31-31]().

### Core API Structure
```mermaid
flowchart TB
    BaseNode["altair.utils.schemapi.SchemaBase"] --> SchemaNode["altair.vegalite.v6.schema.core.VegaLiteSchema"]
    SchemaNode --> ChartNode["altair.Chart"]
    ChartNode --> LayerNode["altair.LayerChart"]
    ChartNode --> FacetNode["altair.FacetChart"]
    
    MixinNode["FieldChannelMixin / ValueChannelMixin"] --> EncodingNode["Encoding Channels (X, Y, Color)"]
    ChartNode -->|"encode()"| EncodingNode
```

Sources: [altair/utils/schemapi.py:31-31](), [altair/__init__.py:51-63](), [tools/generate_schema_wrapper.py:107-195]()

### Chart Class

The `Chart` class is the main entry point for users. It inherits from generated schema classes (typically `TopLevelUnitSpec`) and provides high-level methods like `mark_point()` and `encode()` [altair/__init__.py:51-51](). For details, see [Chart API](#2.1).

### Encoding System

The encoding system maps data fields to visual properties. It uses generated channel classes (e.g., `X`, `Y`, `Color`) that inherit from mixins like `FieldChannelMixin` [tools/generate_schema_wrapper.py:107-173](). These mixins handle the parsing of shorthand strings (e.g., `"x='column_name:Q'"`) into structured schema objects [tools/generate_schema_wrapper.py:137-142]().

## Runtime Behavior

At runtime, Altair objects maintain their state in the `_kwds` dictionary [tools/generate_schema_wrapper.py:126-126](). When a user calls `to_dict()`, the library recursively processes these objects, applying data transformers and validating the result against the original Vega-Lite schema [altair/utils/schemapi.py:124-159]().

### Runtime Flow
```mermaid
flowchart LR
    CodeNode["User Python Code"] --> ChartObj["altair.Chart Instance"]
    ChartObj -->|"to_dict(validate=True)"| ValidationNode["altair.utils.schemapi.validate_jsonschema"]
    ValidationNode -->|"jsonschema.validate"| ResultNode["Vega-Lite JSON Output"]
```

Sources: [altair/utils/schemapi.py:124-159](), [altair/utils/schemapi.py:571-596]()

### Schema Validation

Validation is primarily handled by `validate_jsonschema`, which uses the `jsonschema` library to check the specification against the draft-07 schema [altair/utils/schemapi.py:70-70](). Altair includes a `DEBUG_MODE` which, when enabled, performs validation at object instantiation time to provide more immediate feedback [altair/utils/schemapi.py:78-78]().

Sources: [altair/utils/schemapi.py:70-101](), [altair/utils/schemapi.py:124-159]()

---

# Page: Chart API

# Chart API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [altair/__init__.py](altair/__init__.py)
- [altair/vegalite/v6/api.py](altair/vegalite/v6/api.py)
- [altair/vegalite/v6/schema/mixins.py](altair/vegalite/v6/schema/mixins.py)
- [doc/conf.py](doc/conf.py)
- [doc/releases/changes.rst](doc/releases/changes.rst)
- [doc/user_guide/api.rst](doc/user_guide/api.rst)
- [doc/user_guide/compound_charts.rst](doc/user_guide/compound_charts.rst)
- [doc/user_guide/configuration.rst](doc/user_guide/configuration.rst)
- [doc/user_guide/customization.rst](doc/user_guide/customization.rst)
- [doc/user_guide/internals.rst](doc/user_guide/internals.rst)
- [tests/vegalite/v6/test_api.py](tests/vegalite/v6/test_api.py)
- [tests/vegalite/v6/test_params.py](tests/vegalite/v6/test_params.py)
- [tools/generate_api_docs.py](tools/generate_api_docs.py)
- [tools/versioning.py](tools/versioning.py)

</details>



The Chart API is the core interface for creating and customizing visualizations in Altair. It provides a Pythonic interface to generate Vega-Lite specifications by mapping data to visual properties following the Grammar of Graphics principles. This document details the `Chart` class and its methods used to create, customize, and combine visualizations.

## Chart API Overview

The Chart API implements a declarative grammar where visualizations are created by defining:
- The **data source** to visualize.
- The **visual mark** to represent the data (points, bars, lines, etc.).
- **Encodings** that map data fields to visual properties (position, color, size, etc.).
- **Transformations** to reshape, filter, or aggregate the data.
- **Configurations** to customize the appearance.

```mermaid
flowchart LR
    subgraph "Chart Creation [altair.vegalite.v6.api]"
        C["Chart(data)"] --> M["mark_*(...)"]
        M --> E["encode(...)"]
        E --> T["transform_*(...)"]
        T --> CF["configure_*(...)"]
    end
    
    subgraph "Vega-Lite Output"
        CF --> V["to_dict()"] 
        V --> JS["JSON Specification"]
    end
```

Sources: [altair/vegalite/v6/api.py:153-204](), [altair/vegalite/v6/api.py:303-316]()

## Chart Class Architecture

The `Chart` class is the primary entry point for creating visualizations. It inherits from `TopLevelMixin`, which provides high-level methods for exporting and displaying charts, and `SchemaBase`, the foundation for all Altair objects generated from the Vega-Lite schema.

```mermaid
classDiagram
    direction TB
    
    class SchemaBase {
        <<altair.utils.schemapi>>
        +_schema: dict
        +copy()
        +to_dict()
    }

    class TopLevelMixin {
        <<altair.vegalite.v6.api>>
        +save()
        +display()
        +to_json()
    }
    
    class Chart {
        <<altair.vegalite.v6.api>>
        +mark: MarkDef
        +encoding: FacetedEncoding
        +data: Data
        +mark_point()
        +mark_bar()
        +encode()
        +transform_filter()
        +configure_mark()
    }
    
    SchemaBase <|-- TopLevelMixin
    TopLevelMixin <|-- Chart
```

Sources: [altair/vegalite/v6/api.py:353-362](), [altair/__init__.py:51](), [doc/user_guide/internals.rst:66-72]()

## Creating Charts

### Basic Chart Construction

Charts are created by instantiating a `Chart` object with data, then applying marks and encodings. The construction follows a fluent API pattern where each method returns a new chart instance.

```python
import altair as alt
import pandas as pd

data = pd.DataFrame({'x': [1, 2, 3], 'y': [4, 5, 6]})

chart = alt.Chart(data).mark_point().encode(
    x='x',
    y='y'
)
```

Sources: [altair/vegalite/v6/api.py:303-316](), [tests/vegalite/v6/test_api.py:95-103]()

### Data Sources

The `Chart` constructor accepts various data formats, including `pandas` DataFrames, `narwhals` DataFrames, URL strings, and dictionary-based inline data.

```mermaid
flowchart TD
    subgraph "Data Input [altair.vegalite.v6.api.ChartDataType]"
        direction TB
        DF["pandas.DataFrame"] --> Chart
        NW["narwhals.DataFrame"] --> Chart
        URL["URL string"] --> Chart
        Inline["dict / list"] --> Chart
        Gen["Generator (sequence/sphere)"] --> Chart
    end
    
    Chart --> Consolidate["_consolidate_data()"]
    Consolidate --> VL["Vega-Lite Spec"]
```

Sources: [altair/vegalite/v6/api.py:206-207](), [altair/vegalite/v6/api.py:235-256](), [tests/vegalite/v6/test_api.py:200-235]()

## Chart Customization

### Configuration Methods

Charts can be customized using `configure_*()` methods. These methods set global defaults for the entire chart (axes, marks, legends, etc.) and are valid only at the top level of a chart specification.

| Method | Description | Source |
|--------|-------------|--------|
| `configure()` | Add a general `Config` instance | [doc/user_guide/configuration.rst:35-38]() |
| `configure_axis()` | Define default settings for all axes | [doc/user_guide/configuration.rst:45-49]() |
| `configure_mark()` | Set default properties for all marks | [doc/user_guide/configuration.rst:172-174]() |
| `configure_title()` | Configure chart title appearance | [doc/user_guide/configuration.rst:26]() |
| `configure_view()` | Define default properties for the chart view | [doc/user_guide/configuration.rst:27]() |

### Customization Approaches

Altair provides three ways to set visual properties, following a strict precedence order:

1.  **Global Config** (Lowest Precedence): Set via `configure_*()` methods.
2.  **Local Config**: Set as arguments directly in `mark_*()` methods (e.g., `mark_point(color='red')`).
3.  **Encoding** (Highest Precedence): Set via the `encode()` method using `alt.value()`.

Sources: [doc/user_guide/customization.rst:14-37](), [doc/user_guide/customization.rst:110-121]()

## Compound Charts

Altair supports combining multiple `Chart` objects into complex visualizations through layering and concatenation.

| Class | Functional Form | Operator | Purpose |
|-------|-----------------|----------|---------|
| `LayerChart` | `alt.layer(c1, c2)` | `c1 + c2` | Overlay charts on same axes |
| `HConcatChart` | `alt.hconcat(c1, c2)` | `c1 \| c2` | Side-by-side charts |
| `VConcatChart` | `alt.vconcat(c1, c2)` | `c1 & c2` | Vertical stack of charts |
| `FacetChart` | `chart.facet(...)` | N/A | Small multiples by data field |
| `RepeatChart` | `chart.repeat(...)` | N/A | Repeat chart with different fields |

Sources: [doc/user_guide/compound_charts.rst:11-24](), [altair/vegalite/v6/api.py:159-177](), [tests/vegalite/v6/test_api.py:53-57]()

## Encoding and Channels

The `encode()` method maps data fields to visual properties using channel classes (e.g., `X`, `Y`, `Color`).

```python
chart.encode(
    x=alt.X('Horsepower:Q', scale=alt.Scale(zero=False)),
    y='Miles_per_Gallon:Q',
    color='Origin:N'
)
```

Sources: [doc/user_guide/api.rst:31-140](), [doc/user_guide/customization.rst:91-102]()

## Transformations

Data can be transformed within the chart specification using `transform_*` methods. These are executed by the Vega-Lite renderer rather than in Python.

| Method | Purpose |
|--------|---------|
| `transform_filter()` | Filter data based on an expression or selection |
| `transform_calculate()` | Create new fields using expressions |
| `transform_aggregate()` | Compute aggregate statistics (mean, sum, etc.) |
| `transform_bin()` | Discretize quantitative values into bins |
| `transform_lookup()` | Join data from another source |

Sources: [doc/user_guide/internals.rst:68-70](), [altair/__init__.py:199-229]()

## Interactive Features

Interactivity is added via parameters and selections. Parameters can be bound to UI widgets (sliders, checkboxes) or used to capture user input like mouse clicks and drags.

```python
# Create an interval selection
brush = alt.selection_interval()

# Apply to chart
chart.add_params(brush)
```

Sources: [altair/vegalite/v6/api.py:169-197](), [doc/user_guide/compound_charts.rst:184-198]()

## Export and Serialization

The `Chart` object can be serialized to Vega-Lite JSON or rendered to various formats.

- `to_dict()`: Returns the Python dictionary representation of the Vega-Lite spec.
- `to_json()`: Returns the JSON string representation.
- `save()`: Exports the chart to HTML, PNG, SVG, or JSON files.

Sources: [doc/user_guide/internals.rst:23-27](), [doc/user_guide/internals.rst:44-46](), [altair/vegalite/v6/api.py:354-356]()

---

# Page: Schema Generation System

# Schema Generation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [altair/utils/__init__.py](altair/utils/__init__.py)
- [altair/utils/core.py](altair/utils/core.py)
- [altair/utils/schemapi.py](altair/utils/schemapi.py)
- [pyproject.toml](pyproject.toml)
- [tests/utils/test_schemapi.py](tests/utils/test_schemapi.py)
- [tools/generate_schema_wrapper.py](tools/generate_schema_wrapper.py)
- [tools/schemapi/codegen.py](tools/schemapi/codegen.py)
- [tools/schemapi/schemapi.py](tools/schemapi/schemapi.py)
- [tools/schemapi/utils.py](tools/schemapi/utils.py)
- [tools/update_init_file.py](tools/update_init_file.py)
- [uv.lock](uv.lock)

</details>



The Schema Generation System is the core infrastructure that converts Vega-Lite JSON schemas into Python classes, enabling Altair to provide a pythonic API for creating Vega-Lite visualizations. This system reduces maintenance burden by automatically generating much of Altair's API code from the Vega-Lite schema, ensuring that Altair stays synchronized with updates to the Vega-Lite specification.

For information about how to use the API that this system generates, see [Chart API](#2.1). For details on how Schema objects work at runtime, see [Core API and Schema Generation](#2).

## System Overview

The Schema Generation System follows a pipeline architecture that transforms Vega-Lite's JSON schema into Python classes that form Altair's API. This process is executed during Altair's development and build process—not at runtime by users. The system is primarily driven by `tools/generate_schema_wrapper.py`.

### Code-to-System Mapping: Generation Pipeline
This diagram associates natural language steps with the specific code entities that implement them.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        STEP1["Download Schema"]
        STEP2["Parse Schema"]
        STEP3["Generate Classes"]
        STEP4["Format & Lint"]
    end

    subgraph "Code Entity Space"
        FUNC1["urllib.request.urlopen"]
        CLASS1["SchemaInfo"]
        CLASS2["SchemaGenerator"]
        TOOL1["tools.codemod.ruff"]
    end

    STEP1 <--> FUNC1
    STEP2 <--> CLASS1
    STEP3 <--> CLASS2
    STEP4 <--> TOOL1

    FUNC1 --> CLASS1
    CLASS1 --> CLASS2
    CLASS2 --> TOOL1
```
Sources: 
- [tools/generate_schema_wrapper.py:16-16]()
- [tools/generate_schema_wrapper.py:30-30]()
- [tools/generate_schema_wrapper.py:169-172]()
- [tools/schemapi/utils.py:364-365]()

## Key Components

The schema generation system consists of several key components that work together to transform the Vega-Lite JSON schema into Python classes.

```mermaid
classDiagram
    class SchemaGenerator {
        +classname: str
        +schema: dict
        +rootschema: dict
        +basename: str
        +schema_class_template: str
        +init_template: str
        +render() str
    }
    
    class SchemaInfo {
        +raw_schema: dict
        +rootschema: dict
        +properties: SchemaProperties
        +is_object() bool
        +is_array() bool
        +is_allOf() bool
        +is_anyOf() bool
    }
    
    class ArgInfo {
        +required: set[str]
        +kwds: set[str]
        +invalid_kwds: set[str]
        +nonkeyword: bool
        +iter_args()
    }
    
    SchemaGenerator ..> SchemaInfo : inspects
    SchemaGenerator ..> ArgInfo : uses for __init__
```

Sources:
- [tools/generate_schema_wrapper.py:169-212]()
- [tools/schemapi/codegen.py:55-62]()
- [tools/schemapi/codegen.py:122-122]()
- [tools/schemapi/utils.py:364-416]()

### SchemaGenerator
`SchemaGenerator` is the core class responsible for generating Python class definitions from JSON schema fragments. It uses `textwrap.dedent` and string formatting with templates like `schema_class_template` and `init_template` to produce the final Python source code [tools/schemapi/codegen.py:195-211]().

### SchemaInfo
`SchemaInfo` provides a wrapper for inspecting JSON schemas. It handles the logic for determining if a schema fragment represents an object, an array, or a compound type (like `anyOf` or `allOf`) [tools/schemapi/utils.py:465-515](). It also manages property extraction via `SchemaProperties` [tools/schemapi/utils.py:320-320]().

### ArgInfo
`ArgInfo` extracts information about required and optional arguments from a schema. This is crucial for generating the `__init__` method of classes, ensuring that Python keywords (like `for` or `as`) are handled correctly by moving them to `invalid_kwds` [tools/schemapi/codegen.py:122-166]().

## Schema Translation Process

The translation process converts JSON types to Python types using a mapping defined in `tools/schemapi/utils.py`.

| JSON Type | Python Type |
|-----------|-------------|
| string    | str         |
| number    | float       |
| integer   | int         |
| object    | Map         |
| boolean   | bool        |
| array     | list        |
| null      | None        |

Sources:
- [tools/schemapi/utils.py:55-63]()

### Handling Schema References
JSON Schema uses `$ref` to reference definitions. The generation system resolves these using `resolve_references` (aliased from `schemapi._resolve_references`) to ensure that generated classes correctly inherit from their intended parents or reference existing types [tools/schemapi/utils.py:21-21]().

### Class Generation Process
For each schema definition, the system:
1. Creates a Python class extending `SchemaBase` (or a specialized base).
2. Generates an `__init__` method using `ArgInfo`.
3. Injects `_schema` and `_rootschema` class attributes [tools/schemapi/codegen.py:195-203]().

## Special Handling for Channels and Encodings

The system provides special handling for encoding channels. This logic is embedded in `tools/generate_schema_wrapper.py` through templates for mixins.

### Code-to-System Mapping: Encoding Mixins
This diagram maps the functional mixins to their implementation names in the generator.

```mermaid
flowchart LR
    subgraph "System Role"
        ROLE1["Handle Shorthand Parsing"]
        ROLE2["Handle Static Values"]
        ROLE3["Handle Literal Data"]
    end

    subgraph "Code Implementation"
        IMPL1["FieldChannelMixin"]
        IMPL2["ValueChannelMixin"]
        IMPL3["DatumChannelMixin"]
    end

    ROLE1 <--> IMPL1
    ROLE2 <--> IMPL2
    ROLE3 <--> IMPL3

    IMPL1 --> |uses| FUNC_PARSE["parse_shorthand"]
```
Sources:
- [tools/generate_schema_wrapper.py:107-172]()
- [tools/generate_schema_wrapper.py:174-195]()
- [tools/generate_schema_wrapper.py:198-200]()
- [altair/utils/core.py:281-281]()

Each channel type implements `to_dict()` to handle Altair-specific logic before passing the result to the standard `SchemaBase.to_dict()` [tools/generate_schema_wrapper.py:109-114]().

## Type Definitions and Special Handling

The system uses `_TypeAliasTracer` to record and generate Python type aliases from the schema's `enum` and `anyOf` definitions [tools/schemapi/utils.py:90-113]().

- **Literal Generation**: Enums are converted to `Literal[...]` types [tools/schemapi/utils.py:140-153]().
- **Union Types**: Complex `anyOf` structures are converted to `Union[...]` or `TypeAlias` statements [tools/schemapi/utils.py:171-182]().
- **Type Checking**: Imports are wrapped in `TYPE_CHECKING` blocks to avoid runtime overhead [tools/schemapi/utils.py:125-133]().

## Runtime Operation

While the classes are generated, they rely on a runtime utility layer in `altair/utils/schemapi.py`.

### SchemaBase
All generated classes inherit from `SchemaBase`. It manages:
- **Storage**: Attributes are stored in `self._kwds` [altair/utils/schemapi.py:615-615]().
- **Validation**: The `validate()` method uses `jsonschema` to check the object against its `_schema` [altair/utils/schemapi.py:882-901]().
- **Serialization**: `to_dict()` recursively converts the object and its children into a JSON-serializable dictionary [altair/utils/schemapi.py:756-775]().

### Debug Mode
Altair includes a `DEBUG_MODE` that validates objects at instantiation time. This is useful for development but can be disabled for performance [altair/utils/schemapi.py:78-90]().

Sources:
- [altair/utils/schemapi.py:78-81]()
- [altair/utils/schemapi.py:615-615]()
- [altair/utils/schemapi.py:756-775]()
- [altair/utils/schemapi.py:882-901]()

## Running the Schema Generation Process

The generation is automated via `hatch` and `taskipy`. The configuration in `pyproject.toml` defines the task.

```toml
[tool.taskipy.tasks]
generate-schema-wrapper = "python tools/generate_schema_wrapper.py"
```

The script performs the following:
1. Loads the Vega-Lite version from `tool.altair.vega` [pyproject.toml:116-116]().
2. Fetches the schema from the Vega GitHub repository [tools/generate_schema_wrapper.py:66-70]().
3. Writes the generated code to `altair/vegalite/v6/schema/` [tools/generate_schema_wrapper.py:72-74]().
4. Formats the output using `ruff` [tools/generate_schema_wrapper.py:28-28]().

Sources:
- [pyproject.toml:116-116]()
- [tools/generate_schema_wrapper.py:66-74]()
- [tools/generate_schema_wrapper.py:28-28]()

---

# Page: Data Handling and Transformation

# Data Handling and Transformation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [altair/_magics.py](altair/_magics.py)
- [altair/datasets/_data.py](altair/datasets/_data.py)
- [altair/datasets/_metadata/metadata.csv.gz](altair/datasets/_metadata/metadata.csv.gz)
- [altair/datasets/_metadata/metadata.parquet](altair/datasets/_metadata/metadata.parquet)
- [altair/datasets/_typing.py](altair/datasets/_typing.py)
- [altair/utils/_transformed_data.py](altair/utils/_transformed_data.py)
- [altair/utils/_vegafusion_data.py](altair/utils/_vegafusion_data.py)
- [altair/utils/data.py](altair/utils/data.py)
- [altair/vegalite/data.py](altair/vegalite/data.py)
- [doc/case_studies/index.rst](doc/case_studies/index.rst)
- [doc/case_studies/numpy-tooltip-images.rst](doc/case_studies/numpy-tooltip-images.rst)
- [doc/user_guide/data.rst](doc/user_guide/data.rst)
- [doc/user_guide/interactions/bindings_widgets.rst](doc/user_guide/interactions/bindings_widgets.rst)
- [doc/user_guide/interactions/expressions.rst](doc/user_guide/interactions/expressions.rst)
- [doc/user_guide/interactions/index.rst](doc/user_guide/interactions/index.rst)
- [doc/user_guide/interactions/jupyter_chart.rst](doc/user_guide/interactions/jupyter_chart.rst)
- [doc/user_guide/interactions/parameters.rst](doc/user_guide/interactions/parameters.rst)
- [doc/user_guide/marks/index.rst](doc/user_guide/marks/index.rst)
- [doc/user_guide/scale_resolve.rst](doc/user_guide/scale_resolve.rst)
- [doc/user_guide/times_and_dates.rst](doc/user_guide/times_and_dates.rst)
- [tests/examples_arguments_syntax/maps_faceted_species.py](tests/examples_arguments_syntax/maps_faceted_species.py)
- [tests/examples_methods_syntax/maps_faceted_species.py](tests/examples_methods_syntax/maps_faceted_species.py)
- [tests/test_transformed_data.py](tests/test_transformed_data.py)
- [tests/utils/test_data.py](tests/utils/test_data.py)
- [tools/datasets/npm.py](tools/datasets/npm.py)

</details>



This page documents how Altair handles different data sources, transforms them for visualization, and the architecture of the data transformation system. For information about data transformations applied within Vega-Lite (like aggregations, binning, etc.), see [Visualization Components](#4) or [Interactivity and Expressions](#5).

## Overview

Before data can be visualized, it must be processed into a format compatible with Vega-Lite specifications. Altair provides a flexible system for handling various data formats and transforming them appropriately through a plugin-based architecture.

```mermaid
flowchart TD
    subgraph "Natural Language Space (Input)"
        DF["Pandas DataFrame"]
        NDF["Narwhals/Polars/Arrow"]
        DD["Python Dictionary"]
        URL["URL String"]
        GEO["Geo-interface Object"]
    end

    subgraph "Code Entity Space (System)"
        direction TB
        is_data_type["is_data_type()"]
        DTR["DataTransformerRegistry"]
        DTT["DataTransformerType (Callable)"]
        LRows["limit_rows()"]
        ToV["to_values()"]
    end

    subgraph "Vega-Lite Spec (Output)"
        INLINE["'values': [...]"]
        URLREF["'url': '...'"]
    end

    DF & NDF & DD & URL & GEO --> is_data_type
    is_data_type --> DTR
    DTR --> DTT
    DTT --> LRows --> ToV
    ToV --> INLINE
    DTT -- "to_json/to_csv" --> URLREF
```

Sources: [altair/utils/data.py:69-73](), [altair/utils/data.py:91-94](), [altair/utils/data.py:135-137](), [altair/vegalite/data.py:32-41]()

## Supported Data Formats

Altair accepts multiple data formats, primarily tabular in nature [doc/user_guide/data.rst:8-11](). The `DataType` alias defines the union of supported types [altair/utils/data.py:57-59]().

1.  **Pandas DataFrames**: The most common input. Altair uses pandas type information to automatically determine encoding types (e.g., Quantitative, Nominal) [doc/user_guide/data.rst:25-29]().
2.  **Interchange Protocol (Narwhals)**: Supports Polars, PyArrow, and other DataFrames via the `__dataframe__` protocol [doc/user_guide/data.rst:18-19]().
3.  **Dictionaries**: Data provided as a list of records under a `values` key [doc/user_guide/data.rst:46-57]().
4.  **URLs**: Strings pointing to `json` or `csv` files [doc/user_guide/data.rst:21-21]().
5.  **Geo-spatial data**: Objects supporting `__geo_interface__`, such as GeoPandas GeoDataFrames [doc/user_guide/data.rst:22-22]().

Sources: [altair/utils/data.py:52-59](), [doc/user_guide/data.rst:16-24]()

## Data Transformer Registry

The `DataTransformerRegistry` manages how data is converted into a dictionary compatible with the Vega-Lite schema [altair/utils/data.py:79-81](). It inherits from `PluginRegistry` to allow users to swap transformation logic [altair/utils/data.py:94-94]().

```mermaid
classDiagram
    class PluginRegistry {
        +register(name, value)
        +enable(name, **options)
        +get()
    }
    
    class DataTransformerRegistry {
        +consolidate_datasets: bool
        +disable_max_rows()
    }
    
    class DataTransformerType {
        <<Callable>>
        +__call__(data: DataType) R
    }
    
    PluginRegistry <|-- DataTransformerRegistry
    DataTransformerRegistry o-- DataTransformerType : manages
```

For details on the plugin architecture, see [Data Transformer Registry](#3.1).

Sources: [altair/utils/data.py:94-105](), [altair/vegalite/data.py:47-54]()

## Large Dataset Handling

Altair implements a default safety limit of 5,000 rows to prevent browser crashes when embedding large datasets directly into HTML [altair/vegalite/data.py:33-33](). If this limit is exceeded, a `MaxRowsError` is raised [altair/utils/data.py:107-112]().

Strategies for large data include:
*   **Sampling**: Using the `sample()` utility to reduce rows without replacement [altair/utils/data.py:180-185]().
*   **External Files**: Using `to_json` or `to_csv` to store data externally [altair/utils/data.py:214-214]().
*   **VegaFusion**: A specialized transformer that pre-evaluates transforms in Python [altair/utils/_vegafusion_data.py:90-93]().

For detailed strategies, see [Large Dataset Handling](#3.2).

Sources: [altair/utils/data.py:115-128](), [altair/vegalite/data.py:32-44]()

## Built-in Datasets

The `altair.datasets` module provides access to standard Vega example datasets (e.g., `cars`, `iris`, `seattle_weather`) [altair/datasets/_typing.py:22-96](). These datasets support multiple backends, including pandas and polars, and provide metadata such as file size and format [altair/datasets/_typing.py:100-129]().

For a list of available datasets and usage, see [Built-in Datasets](#3.3).

Sources: [altair/datasets/_typing.py:186-198](), [doc/user_guide/data.rst:71-74]()

## Data Transformation Evaluation

Altair provides a utility function `transformed_data()` that allows users to inspect the result of data transformations (like filters or aggregations) defined in the chart before they are rendered [altair/utils/_transformed_data.py:78-83](). This function uses `VegaFusion` internally to execute the Vega-Lite transformation pipeline in the Python environment [altair/utils/_transformed_data.py:101-101]().

```python
import altair as alt
from altair.datasets import data

chart = alt.Chart(data.cars.url).transform_filter(
    alt.datum.Horsepower > 150
).mark_point().encode(x='Weight_in_lbs', y='Acceleration')

# Get the filtered data as a pandas DataFrame
df = chart.transformed_data()
```

Sources: [altair/utils/_transformed_data.py:62-75](), [tests/test_transformed_data.py:91-93]()

## Long-form vs. Wide-form Data

Altair's grammar is optimized for **long-form** data, where each row is a single observation [doc/user_guide/data.rst:133-134](). While wide-form data is common in spreadsheets, it often requires a `transform_fold` operation within Altair to map multiple columns to a single visual encoding [doc/user_guide/scale_resolve.rst:81-85]().

Sources: [doc/user_guide/data.rst:120-131](), [doc/user_guide/data.rst:154-168]()

---

# Page: Data Transformer Registry

# Data Transformer Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [altair/_magics.py](altair/_magics.py)
- [altair/utils/_transformed_data.py](altair/utils/_transformed_data.py)
- [altair/utils/_vegafusion_data.py](altair/utils/_vegafusion_data.py)
- [altair/utils/data.py](altair/utils/data.py)
- [altair/utils/display.py](altair/utils/display.py)
- [altair/utils/plugin_registry.py](altair/utils/plugin_registry.py)
- [altair/vegalite/data.py](altair/vegalite/data.py)
- [altair/vegalite/display.py](altair/vegalite/display.py)
- [doc/getting_started/getting_help.rst](doc/getting_started/getting_help.rst)
- [doc/user_guide/custom_renderers.rst](doc/user_guide/custom_renderers.rst)
- [doc/user_guide/data_transformers.rst](doc/user_guide/data_transformers.rst)
- [doc/user_guide/display_frontends.rst](doc/user_guide/display_frontends.rst)
- [tests/utils/test_data.py](tests/utils/test_data.py)

</details>



The Data Transformer Registry is a plugin architecture in Altair that handles the conversion of data objects (such as pandas DataFrames, dictionaries, etc.) into formats suitable for Vega-Lite visualizations. This system is a critical part of Altair's pipeline for processing data before it's incorporated into chart specifications.

For information about large dataset handling specifically, see [Large Dataset Handling](#3.2).

## Purpose and Function

Before a visualization can be rendered, data typically needs to be processed in various ways:

- Pandas DataFrames must be sanitized and serialized to JSON.
- The rows of a DataFrame might need to be sampled or limited to a maximum number.
- Data might be written to an external `.csv` or `.json` file for performance reasons.
- Geo data may need special handling.

The Data Transformer Registry manages these transformations through a plugin system, allowing both built-in and custom transformers to be registered and applied to data.

Sources: [altair/utils/data.py:75-85](), [doc/user_guide/data_transformers.rst:1-14]()

## Architecture

The Data Transformer Registry is implemented as a specialized plugin registry built on Altair's generic plugin system defined in `altair.utils.plugin_registry`.

### System Entity Map

The following diagram bridges the conceptual transformation steps to the specific code entities in the `altair` codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["Input Data Object"]
        ActivePlugin["Active Transformer"]
        Output["Vega-Lite Data Dict"]
    end

    subgraph "Code Entity Space"
        DT["DataType Union"]
        DTR["DataTransformerRegistry"]
        DTT["DataTransformerType (Callable)"]
        VLDD["VegaLiteDataDict"]
        
        subgraph "Implementations"
            DDT["default_data_transformer"]
            VFDT["vegafusion_data_transformer"]
            TJ["to_json"]
            TV["to_values"]
        end
    end

    Input -- "is instance of" --> DT
    ActivePlugin -- "is instance of" --> DTR
    ActivePlugin -- "executes" --> DTT
    Output -- "is instance of" --> VLDD

    DTR -- "manages" --> DDT
    DTR -- "manages" --> VFDT
    DDT -- "calls" --> TV
    VFDT -- "returns" --> VLDD
```
Sources: [altair/utils/data.py:57-64](), [altair/utils/data.py:91-94](), [altair/vegalite/data.py:47-54]()

### Plugin Registry Implementation

The `DataTransformerRegistry` class inherits from `PluginRegistry`, providing methods to register, enable, and manage data transformers. It adds specific functionality for data transformer management:

- **Global setting** for dataset consolidation via `_global_settings`.
- **Row limit management** via `disable_max_rows`.

```mermaid
flowchart TD
    subgraph "altair.utils.plugin_registry"
        PR["PluginRegistry[PluginT, R]"]
        PE["PluginEnabler"]
    end

    subgraph "altair.utils.data"
        DTR_Base["DataTransformerRegistry"]
    end

    subgraph "altair.vegalite.data"
        DTR_Final["DataTransformerRegistry"]
    end

    PR --> DTR_Base
    DTR_Base --> DTR_Final
    PE -- "returned by" --> DTR_Final
```
Sources: [altair/utils/data.py:94-105](), [altair/utils/plugin_registry.py:83-100](), [altair/vegalite/data.py:47-54]()

## Data Flow and Processing

When a chart is converted to a dictionary (e.g., during rendering), the data is passed through the active transformer.

### Transformation Pipeline

1. **Input Validation**: Data is checked against supported types (pandas, polars, pyarrow, dict, or geo-interface) using `is_data_type`. [altair/utils/data.py:69-73]()
2. **Execution**: The active plugin (a `DataTransformerType` callable) is retrieved from the registry. [altair/utils/plugin_registry.py:205-224]()
3. **Internal Processing**: Built-in transformers often pipe together multiple functions like `limit_rows` and `to_values`. [altair/vegalite/data.py:32-44]()
4. **Output**: Returns a `VegaLiteDataDict` which contains either raw values or a URL reference. [altair/utils/data.py:64-65]()

### Code Entity Interaction

```mermaid
sequenceDiagram
    participant C as Chart
    participant DTR as DataTransformerRegistry
    participant DT as DataTransformer (Callable)
    participant LR as limit_rows
    participant TV as to_values

    C->>DTR: get() active transformer
    DTR-->>C: returns DT (e.g. default_data_transformer)
    C->>DT: DT(data, **options)
    activate DT
    DT->>LR: limit_rows(data, max_rows)
    LR-->>DT: returns data (or raises MaxRowsError)
    DT->>TV: to_values(data)
    TV-->>DT: returns {"values": [...]}
    deactivate DT
    DT-->>C: returns VegaLiteDataDict
```
Sources: [altair/utils/data.py:135-165](), [altair/utils/data.py:316-337](), [altair/vegalite/data.py:32-44]()

## Built-in Data Transformers

Altair includes several built-in data transformers accessible via `alt.data_transformers.names()`. [doc/user_guide/data_transformers.rst:135-142]()

| Transformer | Function | Description |
| :--- | :--- | :--- |
| `default` | `default_data_transformer` | Applies `limit_rows` (default 5000) then `to_values`. [altair/vegalite/data.py:32-44]() |
| `json` | `to_json` | Writes data to a local `.json` file and returns a URL. [altair/utils/data.py:245-258]() |
| `csv` | `to_csv` | Writes data to a local `.csv` file and returns a URL. [altair/utils/data.py:281-294]() |
| `vegafusion` | `vegafusion_data_transformer` | Offloads transformation to the VegaFusion engine. [altair/utils/_vegafusion_data.py:90-105]() |

### Row Limiting and Sampling

- **`limit_rows`**: Raises a `MaxRowsError` if the dataset exceeds the `max_rows` threshold. This is a safety mechanism to prevent browser crashes from oversized specs. [altair/utils/data.py:107-128](), [altair/utils/data.py:135-165]()
- **`sample`**: Reduces dataset size by randomly selecting a subset of rows (using `n` or `frac`). [altair/utils/data.py:180-211]()

## Dataset Consolidation

The `DataTransformerRegistry` tracks a `consolidate_datasets` setting. [altair/utils/data.py:98-103]()

When enabled (default), Altair moves directly-specified datasets into a top-level `datasets` entry in the Vega-Lite JSON. It uses a unique hash-based name for each dataset. This ensures that if the same DataFrame is used in multiple layers of a chart, it is only serialized once in the final output. [doc/user_guide/data_transformers.rst:31-51]()

## VegaFusion Integration

The `vegafusion_data_transformer` provides a specialized flow for large datasets.

1. It checks if data is supported by VegaFusion (e.g., `DataFrameLike`). [altair/utils/_vegafusion_data.py:54-62]()
2. It generates a unique table name and stores the data in `extracted_inline_tables` (a `WeakValueDictionary`). [altair/utils/_vegafusion_data.py:38](), [altair/utils/_vegafusion_data.py:98-99]()
3. It returns a URL with the `vegafusion+dataset://` prefix. [altair/utils/_vegafusion_data.py:43](), [altair/utils/_vegafusion_data.py:100]()
4. During compilation, `get_inline_tables` retrieves these DataFrames to perform server-side (Python-side) pre-transformation. [altair/utils/_vegafusion_data.py:153-176]()

Sources: [altair/utils/_vegafusion_data.py:90-105](), [altair/utils/_vegafusion_data.py:179-214]()

## Usage Examples

### Enabling and Disabling

```python
import altair as alt

# Enable the JSON transformer permanently
alt.data_transformers.enable('json')

# Disable the row limit temporarily
with alt.data_transformers.disable_max_rows():
    # Large chart code here
    pass
```
Sources: [altair/utils/plugin_registry.py:52-81](), [altair/vegalite/data.py:48-54]()

### Registering a Custom Transformer

```python
def my_transformer(data):
    # custom logic
    return alt.to_values(data)

alt.data_transformers.register('custom', my_transformer)
alt.data_transformers.enable('custom')
```
Sources: [altair/utils/plugin_registry.py:147-173](), [doc/user_guide/data_transformers.rst:172-174]()

---

# Page: Large Dataset Handling

# Large Dataset Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [altair/_magics.py](altair/_magics.py)
- [altair/datasets/_data.py](altair/datasets/_data.py)
- [altair/datasets/_metadata/metadata.csv.gz](altair/datasets/_metadata/metadata.csv.gz)
- [altair/datasets/_metadata/metadata.parquet](altair/datasets/_metadata/metadata.parquet)
- [altair/datasets/_typing.py](altair/datasets/_typing.py)
- [altair/utils/_transformed_data.py](altair/utils/_transformed_data.py)
- [altair/utils/_vegafusion_data.py](altair/utils/_vegafusion_data.py)
- [altair/utils/data.py](altair/utils/data.py)
- [altair/vegalite/data.py](altair/vegalite/data.py)
- [doc/user_guide/large_datasets.rst](doc/user_guide/large_datasets.rst)
- [tests/test_transformed_data.py](tests/test_transformed_data.py)
- [tests/utils/test_data.py](tests/utils/test_data.py)
- [tools/datasets/npm.py](tools/datasets/npm.py)

</details>



This page documents the strategies Altair provides for visualizing large datasets. By default, Altair has built-in limitations for dataset size to ensure visualizations remain responsive in browser environments. This document covers techniques to work around these limitations, including sampling, URL-based data loading, and the VegaFusion integration.

## Default Behavior and Row Limits

By default, Altair limits datasets to **5,000 rows**. When this limit is exceeded during the conversion of a chart to a specification, Altair raises a `MaxRowsError` [altair/utils/data.py:107-112](). This check is performed by the `limit_rows` function [altair/utils/data.py:135-137]().

```mermaid
flowchart TD
    subgraph "limit_rows() Implementation"
        A["Input Data"] --> B{"Is Data None?"}
        B -- "Yes" --> C["Return partial(limit_rows)"]
        B -- "No" --> D["Check Data Type"]
        D --> E{"Type Check"}
        E -- "GeoInterface" --> F["Extract Features"]
        E -- "Dict" --> G["Extract 'values'"]
        E -- "DataFrame-like" --> H["Convert to Eager Narwhals"]
        F & G & H --> I["Calculate len(values)"]
        I --> J{"n > max_rows?"}
        J -- "Yes" --> K["Raise MaxRowsError"]
        J -- "No" --> L["Return Data"]
    end
```
Sources: [altair/utils/data.py:135-165](), [altair/vegalite/data.py:32-44]()

The `MaxRowsError` provides a detailed message suggesting the use of the VegaFusion data transformer to handle larger datasets [altair/utils/data.py:115-128]().

## Data Transformer Architecture

Data transformers are callables that take a supported data type and return a dictionary compatible with the Vega-Lite schema [altair/utils/data.py:79-85](). They are managed via the `DataTransformerRegistry` [altair/utils/data.py:94-105]().

### Code Entity Mapping: Data Transformation
The following diagram maps high-level data processing concepts to specific classes and functions in the codebase.

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        direction LR
        "Limit Rows" --> "Sampling" --> "To Values"
    end

    subgraph "Code Entity Space"
        direction LR
        FUNC1["limit_rows()"]
        FUNC2["sample()"]
        FUNC3["to_values()"]
        REG["DataTransformerRegistry"]
    end

    "Limit Rows" -.-> FUNC1
    "Sampling" -.-> FUNC2
    "To Values" -.-> FUNC3
    FUNC1 & FUNC2 & FUNC3 -- "Registered in" --> REG
```
Sources: [altair/utils/data.py:94-105](), [altair/vegalite/data.py:7-15](), [altair/vegalite/data.py:47-56]()

## Strategies for Handling Large Datasets

### 1. Disabling Row Limits
If you are certain you want to embed the full dataset, you can disable the check globally:
```python
import altair as alt
alt.data_transformers.disable_max_rows()
```
This method copies current options and sets `max_rows` to `None` within the active registry [altair/vegalite/data.py:48-54]().

### 2. Sampling
The `sample` function reduces dataset size by randomly selecting rows without replacement [altair/utils/data.py:185](). It supports Pandas DataFrames directly via `.sample()` [altair/utils/data.py:189-190]() and other formats via Narwhals [altair/utils/data.py:204-211]().

### 3. URL-Based Data Loading
Instead of embedding data as JSON values, transformers like `to_json` and `to_csv` save data to disk and return a URL reference [altair/utils/data.py:232-295](). This keeps the notebook or HTML file size small.

### 4. VegaFusion Integration
VegaFusion is the recommended approach for datasets up to 100,000 rows [doc/user_guide/large_datasets.rst:83-89](). It pre-evaluates transformations (aggregations, binning, filtering) in Python/Rust before sending the result to the browser [doc/user_guide/large_datasets.rst:86-89]().

```mermaid
sequenceDiagram
    participant U as User/Chart
    participant T as vegafusion_data_transformer
    participant R as extracted_inline_tables
    participant V as VegaFusion Runtime

    U->>T: vegafusion_data_transformer(data)
    Note over T: Generate UUID table name
    T->>R: Store DataFrame (WeakValueDictionary)
    T-->>U: Return {"url": "vegafusion+dataset://table_..."}
    
    Note over U: Chart is rendered/compiled
    U->>V: pre_transform_spec(spec, inline_datasets=R)
    V-->>U: Return transformed Vega spec
```
Sources: [altair/utils/_vegafusion_data.py:38-43](), [altair/utils/_vegafusion_data.py:90-105](), [altair/utils/_vegafusion_data.py:216-230]()

#### Key VegaFusion Components:
*   **`vegafusion_data_transformer`**: Extracts supported data types and stores them in a `WeakValueDictionary` called `extracted_inline_tables` [altair/utils/_vegafusion_data.py:38-100]().
*   **`VEGAFUSION_PREFIX`**: A special URL prefix (`vegafusion+dataset://`) used to denote datasets that should be handled by the VegaFusion runtime [altair/utils/_vegafusion_data.py:43]().
*   **`transformed_data()`**: A utility that uses VegaFusion to evaluate a Chart's transforms and return the resulting DataFrames [altair/utils/_transformed_data.py:78-148]().

## Data Evaluation with `transformed_data`
Altair provides a `transformed_data` function to inspect what the data looks like *after* Vega-Lite transforms (like `transform_aggregate` or `transform_calculate`) have been applied [altair/utils/_transformed_data.py:78-83](). This relies internally on the VegaFusion runtime to execute the logic defined in the Vega-Lite spec [altair/utils/_transformed_data.py:101-138]().

### Code Entity Mapping: Transformed Data Flow
This diagram shows how a Chart object is processed to retrieve transformed data.

```mermaid
flowchart TD
    subgraph "Chart to DataFrame"
        C["Chart Object"] --> N["name_views()"]
        N --> COMP["chart.to_dict(format='vega')"]
        COMP --> IT["get_inline_tables()"]
        IT --> VF["vf.runtime.pre_transform_datasets()"]
        VF --> DF["DataFrame(s)"]
    end

    subgraph "Internal Functions"
        F1["_assign_chart_name()"]
        F2["_get_subcharts()"]
    end

    N -- "uses" --> F1
    N -- "recurses via" --> F2
```
Sources: [altair/utils/_transformed_data.py:111-138](), [altair/utils/_transformed_data.py:161-182]()

## Comparison of Strategies

| Strategy | Implementation | Row Limit | Best For |
| :--- | :--- | :--- | :--- |
| **Default** | `default_data_transformer` | 5,000 | Small datasets, simple charts. |
| **Sampling** | `sample(n=N)` | User defined | Exploratory analysis of massive data. |
| **JSON/CSV** | `to_json()` / `to_csv()` | None (Disk limited) | Sharing static HTML files with data. |
| **VegaFusion** | `vegafusion_data_transformer` | 100,000 | Interactive charts, complex transforms. |

Sources: [altair/utils/data.py:136](), [altair/utils/_vegafusion_data.py:91](), [altair/vegalite/data.py:33](), [doc/user_guide/large_datasets.rst:123]()

---

# Page: Built-in Datasets

# Built-in Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [altair/datasets/__init__.py](altair/datasets/__init__.py)
- [altair/datasets/_cache.py](altair/datasets/_cache.py)
- [altair/datasets/_constraints.py](altair/datasets/_constraints.py)
- [altair/datasets/_loader.py](altair/datasets/_loader.py)
- [altair/datasets/_metadata/schemas.json.gz](altair/datasets/_metadata/schemas.json.gz)
- [altair/datasets/_reader.py](altair/datasets/_reader.py)
- [altair/datasets/_readimpl.py](altair/datasets/_readimpl.py)
- [altair/vegalite/v6/schema/_config.py](altair/vegalite/v6/schema/_config.py)
- [altair/vegalite/v6/schema/_typing.py](altair/vegalite/v6/schema/_typing.py)
- [altair/vegalite/v6/schema/channels.py](altair/vegalite/v6/schema/channels.py)
- [tests/test_datasets.py](tests/test_datasets.py)
- [tools/datasets/__init__.py](tools/datasets/__init__.py)
- [tools/datasets/datapackage.py](tools/datasets/datapackage.py)
- [tools/datasets/models.py](tools/datasets/models.py)

</details>



The `altair.datasets` module provides a streamlined interface for accessing over 70 example datasets from the [vega-datasets](https://github.com/vega/vega-datasets) repository. It features a multi-backend loading system supporting **Pandas**, **Polars**, and **PyArrow**, alongside a local metadata caching layer to optimize performance and enable offline URL lookups.

Sources: `altair/datasets/__init__.py:1-74`(), `altair/datasets/_reader.py:120-147`()

## Architecture and Data Flow

The dataset system is structured into three layers: the user-facing **Data Object**, the **Loader** orchestration layer, and the **Reader** implementation which handles format-specific logic and backend dispatching.

### System Entity Map

The following diagram maps the logical components of the dataset system to their specific code entities.

**Dataset System Components**
```mermaid
graph TD
    subgraph "User Interface"
        DATA["DataObject (altair.datasets.data)"]
        LOAD_FN["load() function"]
        URL_FN["url() function"]
    end

    subgraph "Orchestration"
        LOADER["Loader class"]
    end

    subgraph "Execution & IO"
        READER["Reader class"]
        CACHE["DatasetCache"]
        IMPL["BaseImpl (Read/Scan)"]
    end

    DATA -->|calls| LOADER
    LOAD_FN -->|calls| LOADER
    LOADER -->|delegates to| READER
    READER -->|checks| CACHE
    READER -->|executes| IMPL
```
Sources: `altair/datasets/__init__.py:98-185`(), `altair/datasets/_loader.py:31-47`(), `altair/datasets/_reader.py:120-165`()

## Multi-Backend Support

Altair supports different DataFrame libraries as backends for loading data. The system automatically infers the "best" available backend based on the environment's installed packages, following a priority order: `polars` > `pandas[pyarrow]` > `pandas` > `pyarrow`.

### Backend Implementation Details

| Backend | Implementation Key | Requirement | Characteristics |
| :--- | :--- | :--- | :--- |
| **Polars** | `polars` | `polars` | Supports eager and lazy loading; fastest for large JSON. |
| **Pandas** | `pandas` | `pandas` | Default fallback; uses `SchemaCache` for temporal inference. |
| **Pandas (Arrow)** | `pandas[pyarrow]` | `pandas`, `pyarrow` | Uses Arrow-backed dtypes within Pandas DataFrames. |
| **PyArrow** | `pyarrow` | `pyarrow` | Loads as `pa.Table`; limited support for nested JSON. |

Sources: `altair/datasets/_loader.py:50-125`(), `altair/datasets/_reader.py:68-72`(), `tests/test_datasets.py:163-205`()

## The Reader and Constraints System

The `Reader` class manages the mapping between dataset file extensions (CSV, JSON, Parquet, etc.) and the specific functions required to load them into the target backend.

### Logical Data Flow: Remote to Local Object

The `Reader` utilizes `BaseImpl` objects which wrap native read functions (like `pd.read_csv`) with `include` and `exclude` constraints to ensure the backend can handle the specific dataset format.

**Reader Execution Flow**
```mermaid
sequenceDiagram
    participant User
    participant Loader
    participant Reader
    participant Cache as DatasetCache
    participant Registry as BaseImpl Registry

    User->>Loader: load("cars")
    Loader->>Reader: dataset("cars")
    Reader->>Reader: _query("cars") -> Metadata
    Reader->>Cache: check local cache
    alt Cache Miss
        Reader->>Registry: solve(metadata)
        Registry-->>Reader: return ReadFn (e.g. pl.read_json)
        Reader->>Reader: execute ReadFn(url)
        Reader->>Cache: write to disk
    else Cache Hit
        Cache-->>Reader: return Local Path
        Reader->>Reader: execute ReadFn(local_path)
    end
    Reader-->>User: return DataFrame
```
Sources: `altair/datasets/_reader.py:177-221`(), `altair/datasets/_readimpl.py:84-150`(), `altair/datasets/_cache.py:236-258`()

## Metadata and Caching

To avoid unnecessary network requests and package imports, the module includes pre-generated metadata stored in `altair/datasets/_metadata/`.

### Metadata Components
1.  **`metadata.parquet`**: The primary registry containing dataset names, URLs, sizes, and formats. [altair/datasets/_reader.py:150-152]()
2.  **`metadata.csv.gz`**: A lightweight fallback used when `pyarrow` is unavailable for reading Parquet. [altair/datasets/_cache.py:129-148]()
3.  **`schemas.json.gz`**: Contains [Frictionless Table Schema](https://datapackage.org/standard/table-schema/) definitions. This is critical for the `pandas` backend to correctly parse temporal columns that would otherwise be loaded as strings. [altair/datasets/_cache.py:204-218]()

### Dataset Caching
The `DatasetCache` (accessible via `Loader.cache`) manages local persistence of downloaded datasets. By default, it uses the XDG cache directory (e.g., `~/.cache/altair_datasets/`).
*   **Active Status**: Caching is enabled if the `ALTAIR_DATASETS_DIR` environment variable is set or if the default XDG path is writable.
*   **Format**: Data is typically cached in its native remote format (e.g., `.json` or `.csv`).

Sources: `altair/datasets/_cache.py:236-285`(), `tests/test_datasets.py:78-87`()

## Developer Tooling: Metadata Generation

The metadata files are not authored manually; they are generated from the upstream `vega-datasets` repository using the tools in `tools/datasets/`.

*   **`Application.refresh()`**: Syncs the local metadata by fetching the latest `datapackage.json` from the Vega repository. [tools/datasets/__init__.py:71-91]()
*   **`DataPackage` Parser**: Translates Frictionless Data Package specifications into the internal `Metadata` TypedDict and Polars schemas used by Altair. [tools/datasets/datapackage.py:54-102]()
*   **Typing Generation**: Automatically generates `altair/datasets/_typing.py`, which provides IDE autocompletion for over 70 dataset names as `Literal` strings. [tools/datasets/__init__.py:158-195]()

Sources: `tools/datasets/__init__.py:49-65`(), `tools/datasets/models.py:99-116`()

---

# Page: Visualization Components

# Visualization Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/user_guide/compound_charts.rst](doc/user_guide/compound_charts.rst)
- [doc/user_guide/configuration.rst](doc/user_guide/configuration.rst)
- [doc/user_guide/customization.rst](doc/user_guide/customization.rst)
- [doc/user_guide/encodings/index.rst](doc/user_guide/encodings/index.rst)
- [doc/user_guide/internals.rst](doc/user_guide/internals.rst)
- [doc/user_guide/marks/geoshape.rst](doc/user_guide/marks/geoshape.rst)
- [doc/user_guide/marks/text.rst](doc/user_guide/marks/text.rst)
- [doc/user_guide/transform/aggregate.rst](doc/user_guide/transform/aggregate.rst)
- [doc/user_guide/transform/bin.rst](doc/user_guide/transform/bin.rst)
- [doc/user_guide/transform/calculate.rst](doc/user_guide/transform/calculate.rst)
- [doc/user_guide/transform/density.rst](doc/user_guide/transform/density.rst)
- [doc/user_guide/transform/flatten.rst](doc/user_guide/transform/flatten.rst)
- [doc/user_guide/transform/fold.rst](doc/user_guide/transform/fold.rst)
- [doc/user_guide/transform/impute.rst](doc/user_guide/transform/impute.rst)
- [doc/user_guide/transform/joinaggregate.rst](doc/user_guide/transform/joinaggregate.rst)
- [doc/user_guide/transform/loess.rst](doc/user_guide/transform/loess.rst)
- [doc/user_guide/transform/pivot.rst](doc/user_guide/transform/pivot.rst)
- [doc/user_guide/transform/stack.rst](doc/user_guide/transform/stack.rst)
- [doc/user_guide/transform/timeunit.rst](doc/user_guide/transform/timeunit.rst)
- [doc/user_guide/transform/window.rst](doc/user_guide/transform/window.rst)
- [tests/examples_arguments_syntax/interactive_column_selection.py](tests/examples_arguments_syntax/interactive_column_selection.py)
- [tests/examples_arguments_syntax/interval_selection_map_quakes.py](tests/examples_arguments_syntax/interval_selection_map_quakes.py)
- [tests/examples_arguments_syntax/selection_zorder.py](tests/examples_arguments_syntax/selection_zorder.py)
- [tests/examples_arguments_syntax/strip_plot_jitter.py](tests/examples_arguments_syntax/strip_plot_jitter.py)
- [tests/examples_methods_syntax/interactive_column_selection.py](tests/examples_methods_syntax/interactive_column_selection.py)
- [tests/examples_methods_syntax/interval_selection_map_quakes.py](tests/examples_methods_syntax/interval_selection_map_quakes.py)
- [tests/examples_methods_syntax/strip_plot_jitter.py](tests/examples_methods_syntax/strip_plot_jitter.py)

</details>



This wiki page documents the building blocks used to construct visualizations in Altair. These components allow you to control how data is presented visually, from individual marks representing data points to the configuration of axes, scales, legends, and other elements that provide context and meaning.

## Chart Component Hierarchy

Altair charts consist of various components that work together to create a complete visualization. Understanding this hierarchy helps in creating and customizing charts effectively.

```mermaid
flowchart TD
    Chart["alt.Chart"]
    
    Data["Data (alt.Data)"]
    Mark["Mark (alt.MarkDef)"]
    Encoding["Encoding (alt.FacetedEncoding)"]
    Config["Configuration (alt.Config)"]
    
    Chart --> Data
    Chart --> Mark
    Chart --> Encoding
    Chart --> Config
    
    Mark --> MarkType["Mark Type (point, bar, line, etc.)"]
    Mark --> MarkProps["Mark Properties (color, size, etc.)"]
    
    Encoding --> Position["Position Channels (x, y)"]
    Encoding --> Appearance["Appearance Channels (color, size, etc.)"]
    
    Position --> Scale1["Scales (alt.Scale)"]
    Appearance --> Scale2["Scales (alt.Scale)"]
    
    Scale1 --> Axis["Axes (alt.Axis)"]
    Scale2 --> Legend["Legends (alt.Legend)"]
    
    Config --> ViewConfig["View Config (alt.ViewConfig)"]
    Config --> AxisConfig["Axis Config (alt.AxisConfig)"]
    Config --> LegendConfig["Legend Config (alt.LegendConfig)"]
    Config --> MarkConfig["Mark Config (alt.MarkConfig)"]
```

Sources: [doc/user_guide/customization.rst:14-121](), [doc/user_guide/configuration.rst:5-27](), [doc/user_guide/internals.rst:77-105]()

## Marks

Marks are the basic visual elements in a chart that represent data points. Each mark type provides a different visual representation and is suitable for different types of data and analysis goals.

### Mark Types

Altair provides two categories of marks:

```mermaid
flowchart TD
    Mark["Marks"]
    
    PrimitiveMark["Primitive Marks"]
    CompositeMark["Composite Marks"]
    
    Mark --> PrimitiveMark
    Mark --> CompositeMark
    
    PrimitiveMark --> MarkPoint["mark_point()"]
    PrimitiveMark --> MarkCircle["mark_circle()"]
    PrimitiveMark --> MarkSquare["mark_square()"]
    PrimitiveMark --> MarkText["mark_text()"]
    PrimitiveMark --> MarkTick["mark_tick()"]
    PrimitiveMark --> MarkBar["mark_bar()"]
    PrimitiveMark --> MarkRect["mark_rect()"]
    PrimitiveMark --> MarkLine["mark_line()"]
    PrimitiveMark --> MarkArea["mark_area()"]
    PrimitiveMark --> MarkTrail["mark_trail()"]
    PrimitiveMark --> MarkRule["mark_rule()"]
    PrimitiveMark --> MarkArc["mark_arc()"]
    PrimitiveMark --> MarkImage["mark_image()"]
    PrimitiveMark --> MarkGeoshape["mark_geoshape()"]
    
    CompositeMark --> MarkBoxplot["mark_boxplot()"]
    CompositeMark --> MarkErrorbar["mark_errorbar()"]
    CompositeMark --> MarkErrorband["mark_errorband()"]
```

#### Primitive Marks
Primitive marks represent basic geometric shapes. For example, `mark_geoshape` represents arbitrary shapes whose geometry is determined by spatial data [doc/user_guide/marks/geoshape.rst:5-7](). `mark_text` represents data points with text labels instead of points [doc/user_guide/marks/text.rst:5-7]().

#### Composite Marks
Composite marks are macros that expand into multiple primitive marks, such as `mark_boxplot`, `mark_errorbar`, and `mark_errorband` [doc/user_guide/configuration.rst:184-190]().

Sources: [doc/user_guide/configuration.rst:170-200](), [doc/user_guide/marks/geoshape.rst:1-12](), [doc/user_guide/marks/text.rst:1-10]()

### Mark Properties

Every mark type can be customized with properties that control its appearance. These properties can be set in three ways:

1.  **Global Config**: Acts as a theme for the whole chart via `configure_*` methods [doc/user_guide/customization.rst:38-48]().
2.  **Local Config**: Set as arguments to the `mark_*` method (e.g., `mark_point(color='red')`) [doc/user_guide/customization.rst:68-75]().
3.  **Encoding**: Mapping a property directly to a value using the `alt.value()` function within `encode()` [doc/user_guide/customization.rst:90-94]().

The precedence order (from lowest to highest) is: **Global Config < Local Config < Encoding** [doc/user_guide/customization.rst:110-113]().

Sources: [doc/user_guide/customization.rst:14-121](), [doc/user_guide/configuration.rst:170-205]()

## Encodings

Encodings map properties of the data to visual properties of the marks. This mapping is primarily handled through the `Chart.encode()` method [doc/user_guide/encodings/index.rst:8-12]().

### Encoding Data Types
Altair recognizes five main data types, which determine how scales and legends are generated [doc/user_guide/encodings/index.rst:115-130]():

| Data Type | Shorthand | Description |
| :--- | :--- | :--- |
| **quantitative** | `Q` | Continuous real-valued quantity |
| **ordinal** | `O` | Discrete ordered quantity |
| **nominal** | `N` | Discrete unordered category |
| **temporal** | `T` | Time or date value |
| **geojson** | `G` | Geographic shape |

For details, see [Marks and Encodings](#4.1).

Sources: [doc/user_guide/encodings/index.rst:115-126](), [doc/user_guide/marks/geoshape.rst:120-126]()

### Channel Options
Encoding channels (like `x`, `y`, `color`) accept options to configure axes, scales, and legends. Altair 5+ prefers a **method-based syntax** for these options (e.g., `alt.X('field').axis(tickMinStep=50)`) over the traditional attribute-based syntax [doc/user_guide/encodings/index.rst:33-53]().

Sources: [doc/user_guide/encodings/index.rst:33-77]()

## Compound Charts

Altair provides compound plot types to create stacked, layered, faceted, and repeated charts [doc/user_guide/compound_charts.rst:7-9]().

| Class | Functional Form | Operator | Reference |
| :--- | :--- | :--- | :--- |
| `LayerChart` | `alt.layer(c1, c2)` | `c1 + c2` | [Compound Charts](#4.2) |
| `HConcatChart` | `alt.hconcat(c1, c2)` | `c1 | c2` | [Compound Charts](#4.2) |
| `VConcatChart` | `alt.vconcat(c1, c2)` | `c1 & c2` | [Compound Charts](#4.2) |

Compound charts like `FacetChart` and `RepeatChart` allow for multi-view visualizations where panels are generated based on data categories or encoding modifications [doc/user_guide/compound_charts.rst:211-215]().

For details, see [Compound Charts](#4.2).

Sources: [doc/user_guide/compound_charts.rst:5-24](), [doc/user_guide/compound_charts.rst:115-120]()

## Geographical Visualization

Geographical visualizations in Altair primarily use the `mark_geoshape` mark type. It supports various data formats, including GeoJSON, TopoJSON, and GeoPandas `GeoDataFrame` [doc/user_guide/marks/geoshape.rst:5-15]().

Key features include:
*   **Projections**: Customizing map projections via the `.project()` method (e.g., `type='albers'`, `type='mercator'`) [doc/user_guide/marks/geoshape.rst:29-37](), [tests/examples_methods_syntax/interval_selection_map_quakes.py:45-45]().
*   **Spatial Encodings**: Mapping geographic coordinates to `longitude` and `latitude` channels [doc/user_guide/marks/geoshape.rst:194-203]().

For details, see [Geographical Visualization](#4.3).

Sources: [doc/user_guide/marks/geoshape.rst:5-37](), [tests/examples_methods_syntax/interval_selection_map_quakes.py:24-46]()

## Configuration and Themes

The appearance of charts can be controlled at a high level using `configure_*()` methods. These act as a "chart theme," setting default styles that can be overridden by local settings [doc/user_guide/configuration.rst:7-12]().

Common configuration methods include:
*   `Chart.configure_axis()`: Default settings for all axes [doc/user_guide/configuration.rst:45-48]().
*   `Chart.configure_legend()`: Customizes appearance of legends [doc/user_guide/configuration.rst:138-139]().
*   `Chart.configure_title()`: Configures font, anchor, and orientation of chart titles [doc/user_guide/configuration.rst:266-267]().

Sources: [doc/user_guide/configuration.rst:5-27](), [doc/user_guide/customization.rst:120-122]()

---

# Page: Marks and Encodings

# Marks and Encodings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/user_guide/compound_charts.rst](doc/user_guide/compound_charts.rst)
- [doc/user_guide/configuration.rst](doc/user_guide/configuration.rst)
- [doc/user_guide/customization.rst](doc/user_guide/customization.rst)
- [doc/user_guide/encodings/index.rst](doc/user_guide/encodings/index.rst)
- [doc/user_guide/internals.rst](doc/user_guide/internals.rst)
- [doc/user_guide/marks/line.rst](doc/user_guide/marks/line.rst)
- [doc/user_guide/transform/aggregate.rst](doc/user_guide/transform/aggregate.rst)
- [doc/user_guide/transform/bin.rst](doc/user_guide/transform/bin.rst)
- [doc/user_guide/transform/calculate.rst](doc/user_guide/transform/calculate.rst)
- [doc/user_guide/transform/density.rst](doc/user_guide/transform/density.rst)
- [doc/user_guide/transform/flatten.rst](doc/user_guide/transform/flatten.rst)
- [doc/user_guide/transform/fold.rst](doc/user_guide/transform/fold.rst)
- [doc/user_guide/transform/impute.rst](doc/user_guide/transform/impute.rst)
- [doc/user_guide/transform/joinaggregate.rst](doc/user_guide/transform/joinaggregate.rst)
- [doc/user_guide/transform/loess.rst](doc/user_guide/transform/loess.rst)
- [doc/user_guide/transform/stack.rst](doc/user_guide/transform/stack.rst)
- [doc/user_guide/transform/timeunit.rst](doc/user_guide/transform/timeunit.rst)
- [doc/user_guide/transform/window.rst](doc/user_guide/transform/window.rst)
- [tests/examples_arguments_syntax/multiline_highlight.py](tests/examples_arguments_syntax/multiline_highlight.py)
- [tests/examples_arguments_syntax/multiline_tooltip.py](tests/examples_arguments_syntax/multiline_tooltip.py)
- [tests/examples_arguments_syntax/multiline_tooltip_standard.py](tests/examples_arguments_syntax/multiline_tooltip_standard.py)
- [tests/examples_arguments_syntax/strip_plot_jitter.py](tests/examples_arguments_syntax/strip_plot_jitter.py)
- [tests/examples_arguments_syntax/us_state_capitals.py](tests/examples_arguments_syntax/us_state_capitals.py)
- [tests/examples_methods_syntax/multiline_highlight.py](tests/examples_methods_syntax/multiline_highlight.py)
- [tests/examples_methods_syntax/multiline_tooltip.py](tests/examples_methods_syntax/multiline_tooltip.py)
- [tests/examples_methods_syntax/multiline_tooltip_standard.py](tests/examples_methods_syntax/multiline_tooltip_standard.py)
- [tests/examples_methods_syntax/strip_plot_jitter.py](tests/examples_methods_syntax/strip_plot_jitter.py)
- [tests/examples_methods_syntax/us_state_capitals.py](tests/examples_methods_syntax/us_state_capitals.py)

</details>



## Purpose and Scope
This document explains the fundamental building blocks of visualizations in Altair: marks and encodings. Marks are the visual elements that represent data points (like bars, lines, or points), while encodings map data attributes to visual properties of these marks (like position, color, or size). Together, they define how data is visually represented in the Altair grammar of graphics.

For information about combining multiple charts, see [Compound Charts](#4.2). For information about specialized geographical visualizations, see [Geographical Visualization](#4.3).

## Marks and Encodings in Altair's Architecture

The following diagram illustrates the data flow from high-level Python user code to the low-level Vega-Lite JSON specification.

**Data Flow: From API to Specification**
```mermaid
flowchart TD
    subgraph "UserCode"
        UC["alt.Chart(data).mark_*().encode()"]
    end
    
    subgraph "AltairComponents"
        Chart["alt.Chart"]
        MarkMethod["mark_point(), mark_bar(), etc."]
        EncodingMethod["encode() method"]
        FieldDefs["Field Definitions\n(alt.X, alt.Y, etc.)"]
        SchemaAPI["altair.utils.schemapi.SchemaBase"]
    end
    
    subgraph "VegaLiteSpec"
        Data["'data': {...}"]
        Mark["'mark': {...}"]
        Encoding["'encoding': {...}"]
    end
    
    UC --> Chart
    Chart --> MarkMethod
    MarkMethod --> EncodingMethod
    EncodingMethod --> FieldDefs
    
    MarkMethod --> Mark
    EncodingMethod --> Encoding
    Chart --> Data
    
    SchemaAPI --> Chart
    Data & Mark & Encoding --> JSON["to_json() / to_dict()"]
    JSON --> Renderer["Vega-Lite Renderer"]
```

In Altair, a visualization is created by first specifying a data source with `alt.Chart(data)`, then choosing a mark type with `.mark_*()`, and finally mapping data columns to visual properties with `.encode()`. [doc/user_guide/internals.rst:11-21](). This creates a declarative specification that is validated against the Vega-Lite schema using the `jsonschema` package. [doc/user_guide/internals.rst:46-50]().

Sources: [doc/user_guide/internals.rst:11-120](), [doc/user_guide/encodings/index.rst:8-12]()

## Marks

Marks are the visual elements representing data. Each mark type has a corresponding method on the `alt.Chart` object. [doc/user_guide/customization.rst:74-76]().

### Primitive Mark Types

Altair supports a wide variety of primitive mark types. Unlike most other marks that represent one data element per mark, marks like `line`, `area`, and `trail` represent multiple data elements as a single visual object. [doc/user_guide/marks/line.rst:7-9]().

| Mark | Method | Description |
|------|--------|-------------|
| Arc | `mark_arc()` | Pie or donut chart segments. |
| Area | `mark_area()` | A filled area plot. [doc/user_guide/customization.rst:135-135]() |
| Bar | `mark_bar()` | A bar plot. [doc/user_guide/transform/aggregate.rst:28-28]() |
| Circle | `mark_circle()` | A scatter plot with filled circles. [doc/user_guide/compound_charts.rst:92-92]() |
| Line | `mark_line()` | Depicts trajectories or change over time. [doc/user_guide/marks/line.rst:7-7]() |
| Point | `mark_point()` | Configurable point shapes. [doc/user_guide/customization.rst:26-26]() |
| Rect | `mark_rect()` | Filled rectangles, often for heatmaps. [doc/user_guide/compound_charts.rst:86-86]() |
| Rule | `mark_rule()` | Vertical/horizontal lines spanning an axis or connecting segments. [doc/user_guide/marks/line.rst:9-9]() |
| Text | `mark_text()` | Points represented by text labels. [tests/examples_methods_syntax/multiline_tooltip.py:52-52]() |
| Trail | `mark_trail()` | Continuous lines with varying size. [doc/user_guide/marks/line.rst:9-9]() |

### Mark Properties and Configuration

Mark appearance can be controlled at three levels of precedence (lowest to highest): **Global Config**, **Local Config**, and **Encoding**. [doc/user_guide/customization.rst:112-114]().

**Mark Configuration Hierarchy**
```mermaid
graph TD
    subgraph "Precedence (Highest to Lowest)"
        E["Encoding\nalt.Chart().encode(color=alt.value('red'))"]
        LC["Local Config\nalt.Chart().mark_point(color='red')"]
        GC["Global Config\nalt.Chart().configure_mark(color='red')"]
    end
    
    E -- "Overrides" --> LC
    LC -- "Overrides" --> GC
```

- **Global Config**: Set via `Chart.configure_mark()` or mark-specific methods like `Chart.configure_area()`. These affect every mark in the chart and are only valid at the top level. [doc/user_guide/configuration.rst:7-12](), [doc/user_guide/configuration.rst:170-180]().
- **Local Config**: Set as arguments directly in the `mark_*()` call (e.g., `mark_line(interpolate='basis')`). [doc/user_guide/marks/line.rst:62-70](), [doc/user_guide/customization.rst:74-76]().
- **Encoding**: Using `alt.value()` within the `encode()` method to map a property directly to a constant. [doc/user_guide/customization.rst:91-102]().

Sources: [doc/user_guide/customization.rst:14-122](), [doc/user_guide/configuration.rst:170-205](), [doc/user_guide/marks/line.rst:7-75]()

## Encodings

Encodings define the mapping between data columns and visual properties. [doc/user_guide/encodings/index.rst:8-12]().

### Encoding Channels

Altair provides various channels to map data:
- **Position**: `x`, `y` [doc/user_guide/encodings/index.rst:15-16]().
- **Appearance**: `color`, `opacity`, `fill`, `stroke` [doc/user_guide/customization.rst:100-101]().
- **Geometry**: `size`, `shape`, `strokeDash` [doc/user_guide/encodings/index.rst:16-16](), [doc/user_guide/marks/line.rst:149-149]().
- **Interactive/Informative**: `tooltip`, `detail`, `text` [doc/user_guide/marks/line.rst:183-183](), [tests/examples_methods_syntax/multiline_tooltip_standard.py:46-46]().

### Encoding Data Types

Specifying the correct type is critical as it determines the scale and legend behavior. [doc/user_guide/encodings/index.rst:165-166]().

| Data Type | Shorthand | Description |
|-----------|-----------|-------------|
| quantitative | `Q` | Continuous real-valued quantity. [doc/user_guide/encodings/index.rst:121-121]() |
| ordinal | `O` | Discrete ordered quantity. [doc/user_guide/encodings/index.rst:122-122]() |
| nominal | `N` | Discrete unordered category. [doc/user_guide/encodings/index.rst:123-123]() |
| temporal | `T` | Time or date value. [doc/user_guide/encodings/index.rst:124-124]() |
| geojson | `G` | Geographic shape. [doc/user_guide/encodings/index.rst:125-125]() |

Sources: [doc/user_guide/encodings/index.rst:111-158]()

### Syntax Styles

Altair 5+ prefers a **Method-Based Syntax** for setting channel options like `scale`, `axis`, and `bin`. [doc/user_guide/encodings/index.rst:37-45]().

```python
# Method-Based Syntax (Preferred)
alt.X('Horsepower').axis(ticks=False).bin(maxbins=10)

# Attribute-Based Syntax (Traditional)
alt.X('Horsepower', axis=alt.Axis(ticks=False), bin=alt.Bin(maxbins=10))
```
Sources: [doc/user_guide/encodings/index.rst:47-110]()

## Data Transformations in Encodings

Encodings often perform inline transformations:
- **Aggregation**: Computing `mean()`, `sum()`, or `count()` directly within a channel string (e.g., `x='mean(Acceleration):Q'`). [doc/user_guide/transform/aggregate.rst:7-32]().
- **Binning**: Discretizing quantitative data into intervals using `.bin()`. [doc/user_guide/encodings/index.rst:65-72]().
- **Windowing**: Performing calculations over sorted groups, such as cumulative sums or z-scores, which are then referenced by encodings. [doc/user_guide/transform/window.rst:7-28]().

Sources: [doc/user_guide/transform/aggregate.rst:7-59](), [doc/user_guide/transform/window.rst:5-96](), [doc/user_guide/transform/density.rst:7-25]()

---

# Page: Compound Charts

# Compound Charts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/user_guide/compound_charts.rst](doc/user_guide/compound_charts.rst)
- [doc/user_guide/configuration.rst](doc/user_guide/configuration.rst)
- [doc/user_guide/customization.rst](doc/user_guide/customization.rst)
- [doc/user_guide/internals.rst](doc/user_guide/internals.rst)
- [tests/examples_arguments_syntax/ridgeline_plot.py](tests/examples_arguments_syntax/ridgeline_plot.py)
- [tests/examples_methods_syntax/beckers_barley_facet.py](tests/examples_methods_syntax/beckers_barley_facet.py)
- [tests/examples_methods_syntax/beckers_barley_wrapped_facet.py](tests/examples_methods_syntax/beckers_barley_wrapped_facet.py)
- [tests/examples_methods_syntax/comet_chart.py](tests/examples_methods_syntax/comet_chart.py)
- [tests/examples_methods_syntax/isotype.py](tests/examples_methods_syntax/isotype.py)
- [tests/examples_methods_syntax/layered_chart_with_dual_axis.py](tests/examples_methods_syntax/layered_chart_with_dual_axis.py)
- [tests/examples_methods_syntax/ridgeline_plot.py](tests/examples_methods_syntax/ridgeline_plot.py)
- [tests/examples_methods_syntax/scatter_with_layered_histogram.py](tests/examples_methods_syntax/scatter_with_layered_histogram.py)
- [tests/examples_methods_syntax/seattle_weather_interactive.py](tests/examples_methods_syntax/seattle_weather_interactive.py)

</details>



This page documents Altair's compound chart system, which enables the creation of complex visualizations by combining multiple charts in different arrangements. For information about individual chart elements like marks and encodings, see [Marks and Encodings](4.1).

## Overview

Altair provides several compound plot types that can be used to create stacked, layered, faceted, and repeated charts [doc/user_guide/compound_charts.rst:7-9](). These structures allow for the creation of multi-view visualizations by combining simpler `Chart` objects.

Compound charts in Altair fall into four main categories:
1.  **Layered Charts**: Overlay multiple charts on the same set of axes [doc/user_guide/compound_charts.rst:28-30]().
2.  **Concatenated Charts**: Arrange charts side-by-side (horizontally) or stacked (vertically) [doc/user_guide/compound_charts.rst:115-119](), [doc/user_guide/compound_charts.rst:169-173]().
3.  **Repeated Charts**: Create a grid where only one or more encodings change between panels [doc/user_guide/compound_charts.rst:211-215]().
4.  **Faceted Charts**: Create a grid showing different subsets of data (small multiples) [tests/examples_methods_syntax/ridgeline_plot.py:4-6]().

## Compound Chart Types and Creation Methods

Altair maps these visualization concepts to specific Python classes and provides multiple syntaxes (functional, operator, and method-based) for instantiation.

### Mapping Natural Language to Code Entities

The following diagram bridges the conceptual "Compound Chart" space to the specific Altair class hierarchy and API methods.

```mermaid
flowchart TD
    subgraph "Natural Language Concepts"
        Layer["Overlay/Layer"]
        H_Concat["Side-by-side"]
        V_Concat["Stacked/Vertical"]
        Repeat["Variable Grid"]
        Facet["Data Subsets"]
    end

    subgraph "Altair Code Entity Space"
        LCN["LayerChart"]
        HCCN["HConcatChart"]
        VCCN["VConcatChart"]
        RCN["RepeatChart"]
        FCN["FacetChart"]
        
        LCF["alt.layer()"]
        LCO["+ operator"]
        
        HCCF["alt.hconcat()"]
        HCCO["| operator"]
        
        VCCF["alt.vconcat()"]
        VCCO["& operator"]
        
        RCM["Chart.repeat()"]
        FCM["Chart.facet()"]
    end

    Layer --> LCN
    H_Concat --> HCCN
    V_Concat --> VCCN
    Repeat --> RCN
    Facet --> FCN

    LCN --- LCF
    LCN --- LCO
    HCCN --- HCCF
    HCCN --- HCCO
    VCCN --- VCCF
    VCCN --- VCCO
    RCN --- RCM
    FCN --- FCM
```
Sources: [doc/user_guide/compound_charts.rst:11-24]()

### Summary of API Syntaxes

| Class | Functional Form | Operator Form | Method Form | Reference |
| :--- | :--- | :--- | :--- | :--- |
| `LayerChart` | `alt.layer(c1, c2)` | `c1 + c2` | - | [doc/user_guide/compound_charts.rst:14]() |
| `HConcatChart` | `alt.hconcat(c1, c2)` | `c1 \| c2` | - | [doc/user_guide/compound_charts.rst:15]() |
| `VConcatChart` | `alt.vconcat(c1, c2)` | `c1 & c2` | - | [doc/user_guide/compound_charts.rst:16]() |
| `RepeatChart` | - | - | `chart.repeat()` | [doc/user_guide/compound_charts.rst:22]() |
| `FacetChart` | - | - | `chart.facet()` | [doc/user_guide/compound_charts.rst:23]() |

## Layered Charts

`LayerChart` allows overlaying different marks on the same axes [doc/user_guide/compound_charts.rst:28-30](). This is common for adding trend lines to scatter plots or dual-axis charts.

### Layer Order and Precedence
The order of layers is determined by the order in which they are specified. In `layer1 + layer2`, `layer1` is the bottom layer, and `layer2` is drawn on top [doc/user_guide/compound_charts.rst:71-74]().

### Configuration and Layers
While `Chart.configure_*` methods (Global Config) act on the entire chart, they are only permissible at the top level [doc/user_guide/customization.rst:41-44](), [doc/user_guide/customization.rst:63-65](). If you try to layer a chart that already has a global configuration, it will result in an error [doc/user_guide/customization.rst:63-65](). Use "Local Config" (arguments inside `mark_*`) if the chart is intended to be a layer [doc/user_guide/customization.rst:84-85]().

Sources: [doc/user_guide/compound_charts.rst:26-111](), [doc/user_guide/customization.rst:41-85]()

## Concatenation

Concatenation combines independent charts into a single specification.

*   **Horizontal (`HConcatChart`)**: Uses the `|` operator or `alt.hconcat()` [doc/user_guide/compound_charts.rst:117-119]().
*   **Vertical (`VConcatChart`)**: Uses the `&` operator or `alt.vconcat()` [doc/user_guide/compound_charts.rst:171-173]().

### Shared Data Flow
You can pass data at the top level of a concatenation to share it across all sub-charts, reducing the size of the generated Vega-Lite JSON [tests/examples_methods_syntax/seattle_weather_interactive.py:55-60]().

Sources: [doc/user_guide/compound_charts.rst:113-208](), [tests/examples_methods_syntax/seattle_weather_interactive.py:55-60]()

## Faceting and Repeating

These methods generate grids of charts based on data variables or encoding channels.

### Faceting
Faceting (Small Multiples) creates a grid where each panel shows a different subset of the data [tests/examples_methods_syntax/ridgeline_plot.py:4-6]().
*   **Encoding-based**: Use `facet`, `row`, or `column` inside `encode()` [tests/examples_methods_syntax/beckers_barley_facet.py:29-31](), [tests/examples_methods_syntax/beckers_barley_wrapped_facet.py:22]()
*   **Method-based**: Use `Chart.facet()` for more complex base charts [tests/examples_methods_syntax/ridgeline_plot.py:45-49]().

### Repeating
`RepeatChart` is a specialized concatenation where only the field assigned to an encoding changes [doc/user_guide/compound_charts.rst:211-215](). It uses the `alt.repeat()` placeholder to reference variables defined in the `.repeat()` method.

Sources: [doc/user_guide/compound_charts.rst:211-286](), [tests/examples_methods_syntax/ridgeline_plot.py:45-49](), [tests/examples_methods_syntax/beckers_barley_facet.py:29-31]()

## Implementation Architecture

Altair is a wrapper that generates validated Vega-Lite specifications [doc/user_guide/internals.rst:15-16](). Compound charts are represented in the low-level object hierarchy as specific types that hold a list of child specifications.

### Internal Data Flow Diagram

The following diagram illustrates how the Python API translates compound chart structures into the low-level schema objects that eventually become the Vega-Lite JSON.

```mermaid
flowchart LR
    subgraph "Altair Python API"
        API_Layer["chart1 + chart2"]
        API_Facet["chart.facet()"]
    end

    subgraph "Low-Level Object Hierarchy"
        LL_Layer["altair.LayerChart"]
        LL_Facet["altair.FacetChart"]
        LL_Spec["altair.Chart (Spec)"]
    end

    subgraph "Output Space"
        JSON["Vega-Lite JSON Spec"]
    end

    API_Layer --> LL_Layer
    API_Facet --> LL_Facet
    LL_Layer -->|contains| LL_Spec
    LL_Facet -->|contains| LL_Spec
    
    LL_Layer -.->|to_dict()| JSON
    LL_Facet -.->|to_dict()| JSON
```
Sources: [doc/user_guide/internals.rst:21-25](), [doc/user_guide/internals.rst:70-72](), [doc/user_guide/compound_charts.rst:11-24]()

## Configuration in Compound Charts

Compound charts support specific configuration methods to control the spacing and appearance of the grid:
*   `configure_concat()`: Sets defaults for concatenated charts [doc/user_guide/configuration.rst:24]().
*   `configure_facet()`: Sets defaults for faceted charts, such as `spacing` [doc/user_guide/configuration.rst:24](), [tests/examples_methods_syntax/ridgeline_plot.py:52-54]().
*   `configure_header()`: Customizes labels for rows and columns in facets [doc/user_guide/configuration.rst:94-96]().

### Resolve Scales
When layering or concatenating, scales are shared by default. Use `.resolve_scale()` to make scales independent (e.g., for dual-axis charts) [tests/examples_methods_syntax/layered_chart_with_dual_axis.py:26-28]().

Sources: [doc/user_guide/configuration.rst:7-27](), [tests/examples_methods_syntax/layered_chart_with_dual_axis.py:26-28](), [tests/examples_methods_syntax/ridgeline_plot.py:52-54]()

---

# Page: Geographical Visualization

# Geographical Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/case_studies/index.rst](doc/case_studies/index.rst)
- [doc/case_studies/numpy-tooltip-images.rst](doc/case_studies/numpy-tooltip-images.rst)
- [doc/user_guide/data.rst](doc/user_guide/data.rst)
- [doc/user_guide/interactions/bindings_widgets.rst](doc/user_guide/interactions/bindings_widgets.rst)
- [doc/user_guide/interactions/expressions.rst](doc/user_guide/interactions/expressions.rst)
- [doc/user_guide/interactions/index.rst](doc/user_guide/interactions/index.rst)
- [doc/user_guide/interactions/jupyter_chart.rst](doc/user_guide/interactions/jupyter_chart.rst)
- [doc/user_guide/interactions/parameters.rst](doc/user_guide/interactions/parameters.rst)
- [doc/user_guide/marks/geoshape.rst](doc/user_guide/marks/geoshape.rst)
- [doc/user_guide/marks/index.rst](doc/user_guide/marks/index.rst)
- [doc/user_guide/marks/text.rst](doc/user_guide/marks/text.rst)
- [doc/user_guide/scale_resolve.rst](doc/user_guide/scale_resolve.rst)
- [doc/user_guide/times_and_dates.rst](doc/user_guide/times_and_dates.rst)
- [doc/user_guide/transform/pivot.rst](doc/user_guide/transform/pivot.rst)
- [tests/examples_arguments_syntax/interactive_column_selection.py](tests/examples_arguments_syntax/interactive_column_selection.py)
- [tests/examples_arguments_syntax/interval_selection_map_quakes.py](tests/examples_arguments_syntax/interval_selection_map_quakes.py)
- [tests/examples_arguments_syntax/maps_faceted_species.py](tests/examples_arguments_syntax/maps_faceted_species.py)
- [tests/examples_arguments_syntax/selection_zorder.py](tests/examples_arguments_syntax/selection_zorder.py)
- [tests/examples_methods_syntax/interactive_column_selection.py](tests/examples_methods_syntax/interactive_column_selection.py)
- [tests/examples_methods_syntax/interval_selection_map_quakes.py](tests/examples_methods_syntax/interval_selection_map_quakes.py)
- [tests/examples_methods_syntax/maps_faceted_species.py](tests/examples_methods_syntax/maps_faceted_species.py)

</details>



This document covers Altair's capabilities for creating maps and geographical visualizations. It explains how to use the `mark_geoshape` mark type to create various geospatial visualizations, including basic maps, choropleth maps, and interactive maps. It also covers different ways to input geographic data, apply map projections, and customize the appearance of geographic visualizations.

For general information about data handling, see [Data Handling and Transformation](#3). For information about interactive visualizations, see [Interactivity and Expressions](#5).

## Overview of Geographic Visualization in Altair

Altair's geographical visualization capabilities are built around the `mark_geoshape` mark type, which allows for rendering of arbitrary shapes based on spatial data. This enables the creation of maps and other geospatial visualizations by mapping longitude/latitude data or other spatial coordinates to visual properties.

```mermaid
flowchart TD
    subgraph "Geographic Data Sources"
        GDF["GeoDataFrame\n(GeoPandas)"]
        GJS["GeoJSON Objects"]
        TJS["TopoJSON Objects"]
        GEN["Generated Data\n(sphere, graticule)"]
    end

    subgraph "Altair Geographical Components"
        MG["mark_geoshape()"]
        PROJ["project()"]
        CRD["Encoding Channels\n(longitude, latitude)"]
        MC["mark_circle()\nfor point data"]
    end

    subgraph "Geographic Visualization Types"
        BM["Basic Maps"]
        CM["Choropleth Maps"]
        LM["Line Maps"]
        PM["Point Maps"]
        IM["Interactive Maps"]
    end

    GDF --> MG
    GJS --> MG
    TJS --> MG
    GEN --> MG
    MG --> BM
    MG --> CM
    MG --> LM
    MC --> PM
    PROJ --> BM
    PROJ --> CM
    PROJ --> LM
    PROJ --> PM
    CRD --> PM
    BM --> IM
    CM --> IM
    LM --> IM
    PM --> IM
```

Sources: [doc/user_guide/marks/geoshape.rst:7-37](), [doc/user_guide/data.rst:16-24]()

## Geographic Data Sources

Altair supports multiple sources of geographic data that can be used to create maps and other geographic visualizations:

### GeoPandas GeoDataFrame

The most convenient approach for working with geographic data in Altair is to use a `geopandas.GeoDataFrame` [doc/user_guide/marks/geoshape.rst:15-21](). Altair automatically handles the geometry column and coordinate reference systems.

```python
import geopandas as gpd
import altair as alt

# Load a GeoDataFrame
gdf = gpd.read_file(url)
# Create a basic map
alt.Chart(gdf).mark_geoshape()
```

### GeoJSON and TopoJSON Data

Altair can work with both GeoJSON and TopoJSON data formats. TopoJSON is often preferred for web visualizations as it encodes topology to reduce file size [doc/user_guide/marks/geoshape.rst:15-16]().

- **TopoJSON**: Use `alt.topo_feature(url, feature_name)` to reference specific layers within a TopoJSON file [tests/examples_arguments_syntax/maps_faceted_species.py:17]().
- **GeoJSON**: Objects supporting the `__geo_interface__` are automatically recognized [doc/user_guide/data.rst:22]().

```mermaid
flowchart LR
    subgraph "Spatial Data Input"
        GDFIN["GeoDataFrame"]
        GJSIN["GeoJSON Object\nor URL"]
        TJSIN["topo_feature()\n(TopoJSON)"]
        GEOIF["__geo_interface__\nObjects"]
    end

    subgraph "Altair Processing"
        PARSE["Data Processing"]
        MARK["mark_geoshape()"]
        PROJ["project()"]
    end

    GDFIN --> PARSE
    GJSIN --> PARSE
    TJSIN --> PARSE
    GEOIF --> PARSE
    
    PARSE --> MARK
    PROJ --> MARK
```

Sources: [doc/user_guide/data.rst:16-24](), [doc/user_guide/marks/geoshape.rst:15-27](), [tests/examples_arguments_syntax/maps_faceted_species.py:17]()

### Generated Geographic Data

Altair provides utility functions to generate geographic data directly:

- `alt.graticule()`: Creates a grid of latitude and longitude lines.
- `alt.sphere()`: Creates a background sphere representing the Earth's extent [tests/examples_methods_syntax/interval_selection_map_quakes.py:24-26]().

Sources: [tests/examples_methods_syntax/interval_selection_map_quakes.py:24-26]()

## The mark_geoshape Mark

The `mark_geoshape` mark type represents arbitrary shapes whose geometry is determined by specified spatial data [doc/user_guide/marks/geoshape.rst:7]().

### Basic Properties

`mark_geoshape` supports standard mark properties [doc/user_guide/marks/geoshape.rst:9-11]():

| Property | Description |
|----------|-------------|
| `fill` | The fill color of the shape [doc/user_guide/marks/geoshape.rst:34]() |
| `stroke` | The border color [doc/user_guide/marks/geoshape.rst:34]() |
| `strokeWidth` | The width of the border [doc/user_guide/marks/geoshape.rst:34]() |
| `filled` | Boolean; set to `False` for line-based data [doc/user_guide/marks/geoshape.rst:142-160]() |
| `clip` | Whether to clip the shape to the chart extent [doc/user_guide/marks/geoshape.rst:47]() |

### Basic Map Example

```python
alt.Chart(gdf_ne).mark_geoshape(
    fill='lightgrey', stroke='white', strokeWidth=0.5
).project(
    type='albers'
)
```

Sources: [doc/user_guide/marks/geoshape.rst:33-37]()

## Working with Projections

Projections transform spherical geographic coordinates into planar (x, y) coordinates. Altair provides the `.project()` method to define these transformations [doc/user_guide/marks/geoshape.rst:29-30]().

### Common Projection Types

| Projection Type | Description |
|-----------------|-------------|
| `equalEarth` | Default; accurately represents relative landmass areas [doc/user_guide/marks/geoshape.rst:102]() |
| `albers` | Equal-area conic projection [doc/user_guide/marks/geoshape.rst:36]() |
| `mercator` | Preserves angles [tests/examples_methods_syntax/interval_selection_map_quakes.py:45]() |
| `identity` | Raw coordinates; requires `reflectY=True` for correct orientation [doc/user_guide/marks/geoshape.rst:105-112]() |

### Projection Configuration

The `project()` method accepts several parameters to control focus:
- `scale`: Controls zoom level [doc/user_guide/marks/geoshape.rst:72]().
- `translate`: Controls panning (longitude, latitude) [doc/user_guide/marks/geoshape.rst:73]().
- `fit`: Automatically fits the projection to a GeoJSON-like Feature [doc/user_guide/marks/geoshape.rst:76-98]().

Sources: [doc/user_guide/marks/geoshape.rst:29-37](), [doc/user_guide/marks/geoshape.rst:67-98](), [doc/user_guide/marks/geoshape.rst:102-112]()

## Mapping Techniques

### Focus and Filtering

Altair offers multiple ways to focus on specific regions [doc/user_guide/marks/geoshape.rst:39-42]():
1. **Source Filtering**: Filter the `GeoDataFrame` before passing it to `alt.Chart` [doc/user_guide/marks/geoshape.rst:55-57]().
2. **Transform Filter**: Use `transform_filter` with `alt.datum` [doc/user_guide/marks/geoshape.rst:63-65]().
3. **Manual Projection**: Specify `scale` and `translate` [doc/user_guide/marks/geoshape.rst:71-74]().
4. **Automatic Fit**: Use the `fit` property with `clip=True` [doc/user_guide/marks/geoshape.rst:96-98]().

### Choropleth Maps

Choropleth maps map data values to the `color` encoding of geographic regions [doc/user_guide/marks/geoshape.rst:120-126]().

```python
alt.Chart(gdf_sel).mark_geoshape().encode(
    color='NAME:N'
)
```

For complex choropleths, use `transform_lookup` to join attribute data (like CSVs) with geographic features (like TopoJSON) [tests/examples_arguments_syntax/maps_faceted_species.py:32-36]().

### Mapping Points, Lines, and Polygons

- **Polygons**: The default for `mark_geoshape` [doc/user_guide/marks/geoshape.rst:128]().
- **Lines**: Use `mark_geoshape(filled=False)` to prevent lines from being filled as closed shapes [doc/user_guide/marks/geoshape.rst:141-160]().
- **Points**: Use `mark_circle()` with `longitude` and `latitude` encoding channels to enable `size` encoding [doc/user_guide/marks/geoshape.rst:194-203]().

Sources: [doc/user_guide/marks/geoshape.rst:39-98](), [doc/user_guide/marks/geoshape.rst:120-203](), [tests/examples_arguments_syntax/maps_faceted_species.py:32-36]()

## Interactivity and Advanced Layouts

### Interactive Maps

Interactivity is implemented using parameters and selections. A common pattern is using an `interval_selection` (brush) to filter or highlight data [tests/examples_methods_syntax/interval_selection_map_quakes.py:17-21]().

```python
brush = alt.selection_interval(encodings=["longitude"])
chart.encode(
    color=alt.when(brush).then(alt.value("goldenrod")).otherwise(alt.value("steelblue"))
).add_params(brush)
```

### Faceted Maps

Maps can be arranged in grids using the `facet` encoding or `FacetChart` [tests/examples_arguments_syntax/maps_faceted_species.py:31]().

```python
alt.Chart(csv_data).mark_geoshape().encode(
    shape='geo:G',
    facet=alt.Facet('common_name:N', columns=2)
).transform_lookup(
    lookup='county_id',
    from_=alt.LookupData(data=counties, key='id'),
    as_='geo'
)
```

### Scale Resolution in Compound Maps

When layering or concatenating maps with different data ranges, use `resolve_scale` to control whether scales (like color) are shared or independent [doc/user_guide/scale_resolve.rst:7-10]().

```python
alt.layer(map1, map2).resolve_scale(color='independent')
```

Sources: [tests/examples_methods_syntax/interval_selection_map_quakes.py:17-42](), [tests/examples_arguments_syntax/maps_faceted_species.py:19-36](), [doc/user_guide/scale_resolve.rst:7-47]()

---

# Page: Interactivity and Expressions

# Interactivity and Expressions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [altair/expr/consts.py](altair/expr/consts.py)
- [altair/expr/core.py](altair/expr/core.py)
- [altair/expr/funcs.py](altair/expr/funcs.py)
- [doc/case_studies/index.rst](doc/case_studies/index.rst)
- [doc/case_studies/numpy-tooltip-images.rst](doc/case_studies/numpy-tooltip-images.rst)
- [doc/user_guide/data.rst](doc/user_guide/data.rst)
- [doc/user_guide/interactions/bindings_widgets.rst](doc/user_guide/interactions/bindings_widgets.rst)
- [doc/user_guide/interactions/expressions.rst](doc/user_guide/interactions/expressions.rst)
- [doc/user_guide/interactions/index.rst](doc/user_guide/interactions/index.rst)
- [doc/user_guide/interactions/jupyter_chart.rst](doc/user_guide/interactions/jupyter_chart.rst)
- [doc/user_guide/interactions/parameters.rst](doc/user_guide/interactions/parameters.rst)
- [doc/user_guide/marks/geoshape.rst](doc/user_guide/marks/geoshape.rst)
- [doc/user_guide/marks/index.rst](doc/user_guide/marks/index.rst)
- [doc/user_guide/marks/text.rst](doc/user_guide/marks/text.rst)
- [doc/user_guide/scale_resolve.rst](doc/user_guide/scale_resolve.rst)
- [doc/user_guide/times_and_dates.rst](doc/user_guide/times_and_dates.rst)
- [doc/user_guide/transform/pivot.rst](doc/user_guide/transform/pivot.rst)
- [tests/examples_arguments_syntax/interactive_column_selection.py](tests/examples_arguments_syntax/interactive_column_selection.py)
- [tests/examples_arguments_syntax/interval_selection_map_quakes.py](tests/examples_arguments_syntax/interval_selection_map_quakes.py)
- [tests/examples_arguments_syntax/maps_faceted_species.py](tests/examples_arguments_syntax/maps_faceted_species.py)
- [tests/examples_arguments_syntax/selection_zorder.py](tests/examples_arguments_syntax/selection_zorder.py)
- [tests/examples_methods_syntax/interactive_column_selection.py](tests/examples_methods_syntax/interactive_column_selection.py)
- [tests/examples_methods_syntax/interval_selection_map_quakes.py](tests/examples_methods_syntax/interval_selection_map_quakes.py)
- [tests/examples_methods_syntax/maps_faceted_species.py](tests/examples_methods_syntax/maps_faceted_species.py)
- [tests/expr/test_expr.py](tests/expr/test_expr.py)

</details>



This document provides a comprehensive overview of Altair's interactivity capabilities and expression system. It covers how to create interactive visualizations using parameters, conditions, filters, and expressions in Altair charts.

## 1. Overview of Interactivity Architecture

Altair offers a declarative grammar for both visualization and interaction, making it possible to create sophisticated interactive charts with minimal code. The interactivity system consists of several interconnected components:

Title: Altair Interactivity Architecture
```mermaid
flowchart TD
    subgraph InteractiveElements["Interactive Elements"]
        Parameters["Parameters"] --> |"accessed by"| Expressions["Expression System"]
        Parameters --> |"update"| VizComponents["Visualization Components"]
    end

    subgraph Parameters["Parameters"]
        VariableParams["Variable Parameters\nalt.param()"]
        SelectionParams["Selection Parameters\nalt.selection_point()\nalt.selection_interval()"]
    end

    subgraph VizComponents["Visualization Components"]
        Conditions["Conditions\nalt.when()"]
        Filters["Filters\ntransform_filter()"]
    end

    subgraph Bindings["Bindings"]
        Widgets["Widget Bindings\nalt.binding_*()"]
        Legends["Legend Bindings\nbind='legend'"]
        Scales["Scale Bindings\nbind='scales'"]
    end

    Bindings --> Parameters
    Expressions --> |"used in"| Conditions
    
    subgraph PythonAccess["Python Access"]
        JupyterChart["JupyterChart Class"]
    end
    
    JupyterChart --> |"observes"| Parameters
    JupyterChart --> |"updates"| Parameters
```

Sources:
- [doc/user_guide/interactions/index.rst:1-10]()
- [doc/user_guide/interactions/parameters.rst:8-142]()
- [doc/user_guide/interactions/expressions.rst:1-15]()

## 2. Parameter System: Variables and Selections

Parameters are the fundamental building blocks of interactivity in Altair. There are two types of parameters:

### 2.1 Variable Parameters
Variable parameters store simple values that can be reused throughout the chart and optionally bound to input elements using `alt.param` [doc/user_guide/interactions/parameters.rst:40-61]().

### 2.2 Selection Parameters
Selection parameters define data queries driven by interactive manipulation (mouse clicks, drags). There are two primary types: `selection_interval` and `selection_point` [doc/user_guide/interactions/parameters.rst:96-142]().

Title: Selection Configuration and Behavior
```mermaid
flowchart TD
    subgraph SelectionTypes["Selection Types"]
        Point["Point Selection\nalt.selection_point()"]
        Interval["Interval Selection\nalt.selection_interval()"]
    end
    
    subgraph Targeting["Selection Targeting"]
        Fields["fields=['column']"]
        Encodings["encodings=['x', 'y']"]
    end
    
    subgraph Events["Event Triggers"]
        Click["Click (default)"]
        Hover["Hover\n(on='pointerover')"]
        Drag["Drag (interval)"]
    end
    
    subgraph Behavior["Selection Behavior"]
        Empty["empty=True/False"]
        Nearest["nearest=True/False"]
        Toggle["toggleable=True/False"]
    end
    
    Point --> |"configures"| Targeting
    Interval --> |"configures"| Targeting
    Point --> |"responds to"| Events
    Interval --> |"responds to"| Events
    Point --> |"modified by"| Behavior
    Interval --> |"modified by"| Behavior
```

Sources:
- [doc/user_guide/interactions/parameters.rst:16-167]()
- [doc/user_guide/interactions/parameters.rst:343-421]()

## 3. Conditions and Filters

### 3.1 Conditions with `when()`
Conditions change chart properties based on parameter state. The `when()` function (introduced in 5.4.0) is preferred over the older `condition()` function [doc/user_guide/interactions/parameters.rst:157-161](). It follows a `when-then-otherwise` syntax [doc/user_guide/interactions/parameters.rst:183-205]().

### 3.2 Filters with `transform_filter()`
Filters remove data points that do not match a predicate or selection. For example, `chart.mark_geoshape().transform_filter(alt.datum.CONTINENT == 'Africa')` restricts the rendered map [doc/user_guide/marks/geoshape.rst:63-65]().

Sources:
- [doc/user_guide/interactions/parameters.rst:165-235]()
- [doc/user_guide/marks/geoshape.rst:59-66]()

## 4. Expression System

Altair's expression system allows for custom calculations using a JavaScript-like syntax. It builds on Vega's expression language but provides a Python interface via `altair.expr` and `altair.datum` [altair/expr/core.py:15-34]().

Title: Mapping Python Expressions to Vega-Lite
```mermaid
flowchart TD
    subgraph PythonAPI["Python Expression API"]
        Datum["datum\naltair.expr.core.DatumType"]
        ExprFuncs["expr functions\naltair.expr.funcs"]
        Ops["Operator Overloading\naltair.expr.core.OperatorMixin"]
    end

    subgraph InternalEntities["Code Entities"]
        BinaryExpr["BinaryExpression"]
        UnaryExpr["UnaryExpression"]
        FuncExpr["FunctionExpression"]
        GetAttr["GetAttrExpression"]
    end

    subgraph Output["Vega-Lite Output"]
        JSString["JS Expression String"]
    end

    Datum --> |"__getattr__"| GetAttr
    Ops --> |"__add__, __eq__, etc"| BinaryExpr
    ExprFuncs --> |"math.abs, etc"| FuncExpr
    
    GetAttr --> |"_to_expr()"| JSString
    BinaryExpr --> |"_to_expr()"| JSString
    FuncExpr --> |"_to_expr()"| JSString
```

### 4.1 The `datum` Object
The `datum` object references individual records during encoding or transformation [altair/expr/core.py:15-34]().
- `alt.datum.field_name` maps to `datum.field_name` in JS [altair/expr/core.py:21-24]().
- It supports standard Python operators like `==`, `>`, `+`, and `&` [altair/expr/core.py:100-213]().

### 4.2 Expression Functions and Constants
Altair provides a wide range of math, logic, and string functions in `altair.expr` [altair/expr/funcs.py:3-51](). For example, `alt.expr.abs(alt.datum.x)` [tests/expr/test_expr.py:102-104]().

Sources:
- [altair/expr/core.py:15-292]()
- [altair/expr/funcs.py:1-51]()
- [tests/expr/test_expr.py:56-104]()

## 5. Bindings and Widgets

Bindings connect parameters to UI elements. 

### 5.1 Widget Bindings
Widgets allow users to manipulate chart parameters via HTML inputs:
- `binding_range()`: Creates a slider [doc/user_guide/interactions/parameters.rst:79-80]().
- `binding_select()`: Creates a dropdown menu [doc/case_studies/numpy-tooltip-images.rst:169-172]().

### 5.2 Scale and Legend Bindings
- **Scales**: `selection_interval(bind='scales')` enables zooming and panning [doc/user_guide/interactions/parameters.rst:430-450]().
- **Legends**: `selection_point(bind='legend')` allows clicking legend items to filter/highlight data [doc/user_guide/scale_resolve.rst:75-78]().

For details, see [Selections and Parameters](#5.1).

Sources:
- [doc/user_guide/interactions/parameters.rst:75-91]()
- [doc/case_studies/numpy-tooltip-images.rst:169-176]()
- [doc/user_guide/scale_resolve.rst:75-102]()

## 6. Jupyter Integration

The `JupyterChart` class provides a bridge for two-way communication between the Python kernel and the rendered interactive chart in Jupyter environments. This allows Python code to "observe" changes made by the user in the browser and vice versa.

For details, see [Jupyter Integration](#6.3) on the Rendering page.

Sources:
- [doc/user_guide/interactions/jupyter_chart.rst:1-50]()

---

# Page: Selections and Parameters

# Selections and Parameters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [altair/vegalite/v6/api.py](altair/vegalite/v6/api.py)
- [altair/vegalite/v6/schema/mixins.py](altair/vegalite/v6/schema/mixins.py)
- [doc/case_studies/index.rst](doc/case_studies/index.rst)
- [doc/case_studies/numpy-tooltip-images.rst](doc/case_studies/numpy-tooltip-images.rst)
- [doc/user_guide/data.rst](doc/user_guide/data.rst)
- [doc/user_guide/interactions/bindings_widgets.rst](doc/user_guide/interactions/bindings_widgets.rst)
- [doc/user_guide/interactions/expressions.rst](doc/user_guide/interactions/expressions.rst)
- [doc/user_guide/interactions/index.rst](doc/user_guide/interactions/index.rst)
- [doc/user_guide/interactions/jupyter_chart.rst](doc/user_guide/interactions/jupyter_chart.rst)
- [doc/user_guide/interactions/parameters.rst](doc/user_guide/interactions/parameters.rst)
- [doc/user_guide/marks/geoshape.rst](doc/user_guide/marks/geoshape.rst)
- [doc/user_guide/marks/index.rst](doc/user_guide/marks/index.rst)
- [doc/user_guide/marks/text.rst](doc/user_guide/marks/text.rst)
- [doc/user_guide/scale_resolve.rst](doc/user_guide/scale_resolve.rst)
- [doc/user_guide/times_and_dates.rst](doc/user_guide/times_and_dates.rst)
- [doc/user_guide/transform/pivot.rst](doc/user_guide/transform/pivot.rst)
- [tests/examples_arguments_syntax/interactive_column_selection.py](tests/examples_arguments_syntax/interactive_column_selection.py)
- [tests/examples_arguments_syntax/interval_selection_map_quakes.py](tests/examples_arguments_syntax/interval_selection_map_quakes.py)
- [tests/examples_arguments_syntax/maps_faceted_species.py](tests/examples_arguments_syntax/maps_faceted_species.py)
- [tests/examples_arguments_syntax/selection_zorder.py](tests/examples_arguments_syntax/selection_zorder.py)
- [tests/examples_methods_syntax/interactive_column_selection.py](tests/examples_methods_syntax/interactive_column_selection.py)
- [tests/examples_methods_syntax/interval_selection_map_quakes.py](tests/examples_methods_syntax/interval_selection_map_quakes.py)
- [tests/examples_methods_syntax/maps_faceted_species.py](tests/examples_methods_syntax/maps_faceted_species.py)
- [tests/vegalite/v6/test_api.py](tests/vegalite/v6/test_api.py)
- [tests/vegalite/v6/test_params.py](tests/vegalite/v6/test_params.py)
- [tools/versioning.py](tools/versioning.py)

</details>



Selections and parameters are the foundation of interactive visualizations in Altair. This page explains how to use them to build charts that respond to user input through highlighting, filtering, and dynamic updates. For information about expressions that can be used with parameters, see [Vega-Lite Expression System](#5.2).

## Overview

Parameters are the building blocks of interactivity in Altair. There are two types of parameters defined in the schema:

1.  **Variable parameters** (`VariableParameter`): Store simple values that can be reused and updated throughout a chart [altair/vegalite/v6/api.py:38]().
2.  **Selection parameters** (`SelectionParameter`): Define data queries driven by user interactions like mouse clicks and drags [altair/vegalite/v6/api.py:36]().

These parameters are integrated into the top-level chart specification using `TopLevelSelectionParameter` [altair/vegalite/v6/api.py:37]().

```mermaid
flowchart TD
    subgraph "Code Entity Space: Parameter Classes"
        VP["VariableParameter\n(core.py)"]
        SP["SelectionParameter\n(core.py)"]
        TLSP["TopLevelSelectionParameter\n(core.py)"]
    end

    subgraph "Natural Language: Parameter Types"
        Var["Variable Parameters"]
        Sel["Selection Parameters"]
        Sel --> SPInt["Interval Selection"]
        Sel --> SPPt["Point Selection"]
    end

    subgraph "API Functions"
        F_param["alt.param()"]
        F_sel_pt["alt.selection_point()"]
        F_sel_int["alt.selection_interval()"]
    end

    F_param --> VP
    F_sel_pt --> SP
    F_sel_int --> SP
    VP --> TLSP
    SP --> TLSP
```

Sources: [altair/vegalite/v6/api.py:35-39](), [doc/user_guide/interactions/parameters.rst:8-12]()

## Parameter Types

### Variable Parameters

Variable parameters allow a value to be defined once and then reused. They are created using the `param()` function and must be explicitly added to the chart using the `add_params()` method [doc/user_guide/interactions/parameters.rst:40-49]().

```python
op_var = alt.param(value=0.1)  # Create parameter with default value

chart = alt.Chart(data).mark_circle(opacity=op_var).encode(
    x='Horsepower:Q',
    y='Miles_per_Gallon:Q'
).add_params(op_var)  # Add parameter to chart
```

Variable parameters support mathematical expressions in Python, which are translated to Vega expressions [tests/vegalite/v6/test_params.py:44-55]().

Sources: [doc/user_guide/interactions/parameters.rst:23-61](), [tests/vegalite/v6/test_params.py:13-42]()

### Selection Parameters

Selection parameters capture chart interactions. Altair 5+ uses two primary functions for this [doc/user_guide/interactions/parameters.rst:102-103]():

#### Interval Selections
Created via `selection_interval()`, these allow "brushing" or dragging a box over a region [doc/user_guide/interactions/parameters.rst:124-130]().

#### Point Selections
Created via `selection_point()`, these allow selecting discrete elements via clicks or hovers [doc/user_guide/interactions/parameters.rst:103](). Note that `selection_single()` and `selection_multi()` are deprecated in favor of `selection_point()` [tests/vegalite/v6/test_params.py:75-89]().

Sources: [doc/user_guide/interactions/parameters.rst:96-130](), [tests/vegalite/v6/test_params.py:75-99]()

## Conditions and Logic

The `when-then-otherwise` syntax (introduced in Altair 5.4.0) is the preferred way to handle conditional logic based on parameters [doc/user_guide/interactions/parameters.rst:159-160]().

### The `when()` Function
The `when()` function creates a `ChainedWhen` object that allows for expressive conditional encodings [altair/vegalite/v6/api.py:158]().

```python
# Conditional color based on a 'brush' selection
conditional = alt.when(brush).then("Origin:N").otherwise(alt.value("lightgray"))
```

### Logical Composition
Selections can be combined using bitwise operators which map to `PredicateComposition` in the schema [altair/vegalite/v6/api.py:136]():
*   `&` (AND): `alt.when(sel1 & sel2)`
*   `|` (OR): `alt.when(sel1 | sel2)`
*   `~` (NOT): `alt.when(~sel1)`

Sources: [doc/user_guide/interactions/parameters.rst:162-205](), [altair/vegalite/v6/api.py:203](), [tests/vegalite/v6/test_params.py:120-130]()

## Parameter Binding

Parameters can be bound to external UI elements or chart components using the `bind` argument [doc/user_guide/interactions/parameters.rst:75-80]().

| Binding Function | UI Element | Source |
| :--- | :--- | :--- |
| `binding_range()` | Slider | [altair/vegalite/v6/api.py:182]() |
| `binding_select()` | Dropdown | [altair/vegalite/v6/api.py:183]() |
| `binding_radio()` | Radio Buttons | [altair/vegalite/v6/api.py:181]() |
| `binding_checkbox()` | Checkbox | [altair/vegalite/v6/api.py:180]() |

### Special Bindings
*   **Scales**: `alt.selection_interval(bind='scales')` enables pan and zoom by binding the selection to the chart's x and y scales [doc/user_guide/interactions/bindings_widgets.rst:315-320]().
*   **Legend**: `alt.selection_point(bind='legend')` allows clicking legend items to filter or highlight data [doc/user_guide/interactions/bindings_widgets.rst:250-255]().

Sources: [altair/vegalite/v6/api.py:179-183](), [doc/user_guide/interactions/parameters.rst:75-90]()

## Data Flow and Implementation

When a chart is rendered, parameters are serialized into the `params` array of the Vega-Lite JSON [tests/vegalite/v6/test_params.py:32-41]().

```mermaid
sequenceDiagram
    participant User as "User (Python API)"
    participant Chart as "alt.Chart"
    participant Params as "alt.param / alt.selection"
    participant VL as "Vega-Lite JSON"

    User->>Params: Create parameter (e.g. name='my_param')
    User->>Chart: .add_params(my_param)
    User->>Chart: .to_dict()
    Chart->>VL: Serialize to "params": [{"name": "my_param", ...}]
    Chart->>VL: Map encodings to {"expr": "my_param"} or {"param": "my_param"}
```

### Parameter Naming
Altair uses hash-based naming for parameters if a name is not explicitly provided. Identical parameter specifications will result in the same hash-based name to allow for deduplication [tests/vegalite/v6/test_params.py:102-118]().

Sources: [tests/vegalite/v6/test_params.py:29-42](), [tests/vegalite/v6/test_params.py:102-118](), [altair/vegalite/v6/api.py:212-232]()

## Geographic Selections

Interactivity also extends to geographic visualizations. While `mark_geoshape` handles complex geometries, selections can be used to filter or highlight specific regions [doc/user_guide/marks/geoshape.rst:39-47](). For example, `transform_filter` can use a parameter to dynamically focus on different continents or countries [doc/user_guide/marks/geoshape.rst:59-65]().

Sources: [doc/user_guide/marks/geoshape.rst:39-65]()

---

# Page: Vega-Lite Expression System

# Vega-Lite Expression System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [altair/expr/__init__.py](altair/expr/__init__.py)
- [altair/expr/consts.py](altair/expr/consts.py)
- [altair/expr/core.py](altair/expr/core.py)
- [altair/expr/funcs.py](altair/expr/funcs.py)
- [sphinxext/code_ref.py](sphinxext/code_ref.py)
- [tests/altair_theme_test.py](tests/altair_theme_test.py)
- [tests/expr/test_expr.py](tests/expr/test_expr.py)
- [tools/markup.py](tools/markup.py)
- [tools/vega_expr.py](tools/vega_expr.py)

</details>



The Vega-Lite Expression System is a core component of Altair that enables the creation of dynamic, data-driven properties and transformations in visualizations. It provides a Python interface to write JavaScript-like expressions that can access data fields, perform calculations, and create conditional logic that gets translated into Vega-Lite compatible specifications. For information about related interactive components, see the Selections and Parameters page [5.1]().

## Architecture Overview

The expression system bridges the gap between Python's syntax and Vega-Lite's JavaScript-based expression system, allowing users to write familiar Python code that generates valid Vega-Lite expressions.

Title: Expression Translation Flow
```mermaid
flowchart TD
    subgraph "Python Environment"
        PyCode["Python Expression Code"]
        Datum["datum Object"]
        ExprClass["Expression Classes"]
        OperMix["OperatorMixin"]
    end

    subgraph "Translation Layer"
        JsRepr["_js_repr()"]
        toExpr["_to_expr()"]
    end

    subgraph "Vega-Lite Environment"
        VLExpr["Vega-Lite Expression String"]
        VLSpec["Vega-Lite Specification"]
    end

    PyCode -->|"Uses"| Datum
    PyCode -->|"Constructs"| ExprClass
    ExprClass -->|"Inherits from"| OperMix
    ExprClass -->|"Converted via"| JsRepr
    Datum -->|"Becomes"| JsRepr
    JsRepr -->|"Generates"| VLExpr
    OperMix -->|"Provides"| toExpr
    toExpr -->|"Produces"| VLExpr
    VLExpr -->|"Incorporated into"| VLSpec
```
Sources: [altair/expr/core.py:15-215](), [altair/expr/__init__.py:76-119]()

## Core Components

### `datum` Object

The `datum` object is a key entry point for accessing data fields in expressions. It allows users to reference data values in filters, calculations, and conditional encodings.

Title: datum Entity Mapping
```mermaid
classDiagram
    class DatumType {
        +__repr__() str
        +__getattr__(attr) GetAttrExpression
        +__getitem__(attr) GetItemExpression
        +__call__(datum, **kwargs) dict
    }
    
    class datum {
        <<instance>>
    }
    
    DatumType -- datum : instantiates
```

Example usage:
- `datum.field_name` - Accesses a field in the data [altair/expr/core.py:21-24]()
- `datum['field name']` - Accesses a field with spaces or special characters [altair/expr/core.py:26-27]()
- `datum.field > 5` - Creates a comparative expression [altair/expr/core.py:173-175]()

Sources: [altair/expr/core.py:15-34]()

### Expression Classes

The expression system is built around a hierarchy of expression classes that represent different types of expressions and operations. All expressions inherit from `OperatorMixin` to support standard Python operators (e.g., `+`, `-`, `*`, `/`, `==`, `>`).

Title: Expression Class Hierarchy
```mermaid
classDiagram
    class SchemaBase {
        <<external>>
    }
    
    class OperatorMixin {
        +_to_expr() str
        +_from_expr(expr) Any
        +__add__(other)
        +__sub__(other)
        +__mul__(other)
        +__truediv__(other)
        +__eq__(other)
        +__gt__(other)
        +__and__(other)
        +__or__(other)
    }
    
    class Expression {
        +_schema: {"type": "string"}
        +to_dict(*args, **kwargs)
        +__getitem__(val)
    }
    
    class UnaryExpression {
        +__init__(op, val)
        +__repr__()
    }
    
    class BinaryExpression {
        +__init__(op, lhs, rhs)
        +__repr__()
    }
    
    class FunctionExpression {
        +__init__(name, args)
        +__repr__()
    }
    
    class GetAttrExpression {
        +__init__(group, name)
        +__repr__()
    }
    
    class GetItemExpression {
        +__init__(group, name)
        +__repr__()
    }
    
    SchemaBase <|-- Expression
    OperatorMixin <|-- Expression
    Expression <|-- UnaryExpression
    Expression <|-- BinaryExpression
    Expression <|-- FunctionExpression
    Expression <|-- GetAttrExpression
    Expression <|-- GetItemExpression
```
Sources: [altair/expr/core.py:93-292]()

### The `expr` Class

The `expr` class provides a public API for creating expressions, with both class properties for constants and class methods for specific functions. It inherits from `_ExprRef` to allow direct inclusion in Vega-Lite specifications.

Title: expr Utility Mapping
```mermaid
flowchart TD
    subgraph "expr Class (altair/expr/__init__.py)"
        Constructor["__new__(cls, expr)"]
        Constants["PI, NaN, E, etc."]
        Methods["if_, isArray, abs, etc."]
    end
    
    subgraph "Code Entities"
        InlineExpr["expr('datum.value * 2')"]
        FuncExpr["expr.if_(datum.value > 0, 'pos', 'neg')"]
        ConstExpr["ConstExpression('PI')"]
    end
    
    Constructor -->|"Returns"| InlineExpr
    Methods -->|"Returns"| FuncExpr
    Constants -->|"Returns"| ConstExpr
```
Sources: [altair/expr/__init__.py:76-119](), [altair/expr/core.py:215-225]()

## Expression Types and Operations

### Creating Basic Expressions

Expressions can be created in several ways:

1.  **Using the `datum` object**: Accessing fields via attribute or item access [altair/expr/core.py:21-27]().
2.  **Using operators**: `OperatorMixin` implements dunder methods like `__add__` and `__eq__` to wrap operations in `BinaryExpression` or `UnaryExpression` [altair/expr/core.py:100-212]().
3.  **Using functions**: The `expr` class contains auto-generated methods for all Vega functions, returning `FunctionExpression` objects [altair/expr/__init__.py:236-240]().
4.  **Using constants**: Properties like `alt.expr.PI` return `ConstExpression` objects [altair/expr/__init__.py:30-74]().

### Expression Conversion Flow

When a Python expression is evaluated, it constructs a tree of `Expression` objects. The `_js_repr` function is responsible for converting Python primitives (like `True`, `False`, `None`) and `datetime` objects into their JavaScript equivalents (`true`, `false`, `null`, `datetime(...)`) [altair/expr/core.py:37-52]().

Sources: [altair/expr/core.py:37-80](), [altair/expr/core.py:93-215]()

## Common Expression Functions

The expression system provides numerous functions that mirror JavaScript's functionality, defined in `altair/expr/funcs.py` and exposed via `alt.expr`.

| Category | Functions | Description |
|----------|-----------|-------------|
| **Type Checking** | `isArray`, `isNumber`, `isString` | Check value types [altair/expr/funcs.py:4-11]() |
| **Math** | `abs`, `sqrt`, `pow`, `min`, `max` | Mathematical operations [altair/expr/funcs.py:20-38]() |
| **Conditional** | `if_` | Conditional expression (ternary operator) [altair/expr/funcs.py:17]() |
| **String** | `length`, `substring`, `replace` | String operations [altair/expr/funcs.py:72-82]() |
| **Date/Time** | `datetime`, `year`, `month`, `hours` | Date and time manipulation [altair/expr/funcs.py:53-67]() |
| **Statistical** | `sampleNormal`, `quantileNormal` | Statistical distributions [altair/expr/funcs.py:40-43]() |

Sources: [altair/expr/funcs.py:3-120](), [altair/expr/__init__.py:232-241]()

## Date and Time Handling

The expression system provides specialized logic in `_from_date_datetime` to convert Python `datetime` objects. It handles both naive and UTC timezones, converting them to Vega's `datetime()` or `utc()` functions. Note that months are converted to 0-based integers (e.g., January is 0) to match JavaScript conventions [altair/expr/core.py:55-80]().

```python
import datetime as dt
from altair import datum

# Becomes "datetime(2000,0,1)" in Vega-Lite
datum.date == dt.date(2000, 1, 1)

# Becomes "utc(2003,4,1,1,30,0,0)" in Vega-Lite
datum.date == dt.datetime(2003, 5, 1, 1, 30, tzinfo=dt.timezone.utc)
```

Sources: [altair/expr/core.py:55-80](), [tests/expr/test_expr.py:194-211]()

## Implementation Details

### Operator Mapping
Altair maps Python operators to their JavaScript equivalents to ensure correct behavior in the browser:
- `==` becomes `===` [altair/expr/core.py:164-166]()
- `!=` becomes `!==` [altair/expr/core.py:168-170]()
- `&` becomes `&&` [altair/expr/core.py:194-196]()
- `|` becomes `||` [altair/expr/core.py:202-204]()
- `~` becomes `!` [altair/expr/core.py:210-212]()

### Serialization
The `Expression` class overrides `to_dict` to return the string representation of the expression (via `__repr__`), as Vega-Lite expects expressions as raw strings in the final JSON specification [altair/expr/core.py:226-231]().

Sources: [altair/expr/core.py:93-231](), [tests/expr/test_expr.py:63-87]()

---

# Page: Rendering and Display

# Rendering and Display

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [altair/jupyter/jupyter_chart.py](altair/jupyter/jupyter_chart.py)
- [altair/utils/display.py](altair/utils/display.py)
- [altair/utils/html.py](altair/utils/html.py)
- [altair/utils/mimebundle.py](altair/utils/mimebundle.py)
- [altair/utils/plugin_registry.py](altair/utils/plugin_registry.py)
- [altair/utils/save.py](altair/utils/save.py)
- [altair/vegalite/display.py](altair/vegalite/display.py)
- [doc/_static/chart.html](doc/_static/chart.html)
- [doc/user_guide/saving_charts.rst](doc/user_guide/saving_charts.rst)
- [tests/test_jupyter_chart.py](tests/test_jupyter_chart.py)
- [tests/utils/test_compiler.py](tests/utils/test_compiler.py)
- [tests/utils/test_html.py](tests/utils/test_html.py)
- [tests/utils/test_mimebundle.py](tests/utils/test_mimebundle.py)
- [tests/vegalite/test_common.py](tests/vegalite/test_common.py)

</details>



This page documents Altair's rendering system, which is responsible for converting Vega-Lite chart specifications into visual representations. It covers how charts are displayed in different environments, how to save charts to various formats, and how to customize the rendering process. For information about chart exporting specifically, see [Chart Export](#6.2). For information about Jupyter integration, see [Jupyter Integration](#6.3).

## Overview of the Rendering System

Altair uses a pluggable renderer architecture to support displaying charts across different environments. The rendering system converts Vega-Lite specifications (JSON) into various formats such as HTML, PNG, SVG, or PDF.

```mermaid
flowchart TD
    subgraph "Chart Creation"
        SPEC["Chart Specification\n(JSON)"]
    end

    subgraph "Renderer System"
        RR["RendererRegistry"]
        HTML["HTMLRenderer"]
        MIME["DefaultRenderer"]
        PNG["PNG Renderer"]
        SVG["SVG Renderer"]
        JUP["JupyterChart"]
        JSON["json_renderer_base"]
    end

    subgraph "Output Formats"
        HTMLOUT["HTML Output"]
        IMGOUT["Image Output\n(PNG/SVG/PDF)"]
        JUPOUT["Jupyter Widget"]
        JSONOUT["Raw JSON"]
    end

    SPEC --> RR
    RR --> HTML
    RR --> MIME
    RR --> PNG
    RR --> SVG
    RR --> JUP
    RR --> JSON
    
    HTML --> HTMLOUT
    PNG --> IMGOUT
    SVG --> IMGOUT
    JUP --> JUPOUT
    MIME --> HTMLOUT
    JSON --> JSONOUT
```

Sources: [altair/utils/display.py:37-47](), [altair/utils/html.py:13-96](), [altair/utils/mimebundle.py:65-169]()

## Renderer Registry and Selection

Altair's renderer system is managed by a `RendererRegistry` (inherited from `PluginRegistry`) that maintains a collection of available renderers. The active renderer determines how charts are displayed when a chart object's `_repr_mimebundle_` is called by a frontend.

```mermaid
flowchart LR
    subgraph "PluginRegistry[RendererType, MimeBundleType]"
        RR["register()"]
        RE["enable()"]
        RN["names()"]
        SEO["set_embed_options()"]
    end

    subgraph "Built-in Renderers"
        HTML["html (default)"]
        MIME["mimetype"]
        PNG["png"]
        SVG["svg"]
        JUP["jupyter"]
        JSON["json"]
    end

    CHART["Chart Object"] --> REPR["_repr_mimebundle_"]
    REPR --> ACT["Active Renderer"]
    RR --> ACT
    RE --> ACT
    SEO --> ACT
    ACT --> DISPLAY["MimeBundleType"]
```

Sources: [altair/utils/display.py:37-117](), [altair/utils/plugin_registry.py:83-146](), [altair/utils/display.py:158-167]()

### Built-in Renderers

Altair provides several built-in renderers for different use cases:

| Renderer     | Description                                              | Primary Use Case                                |
|--------------|----------------------------------------------------------|------------------------------------------------|
| `html`       | Outputs HTML with JavaScript from CDN (default)          | General purpose, works in most environments     |
| `mimetype`   | Uses Vega-Lite specific MIME type                        | JupyterLab, nteract, VSCode                    |
| `jupyter`    | Uses `JupyterChart` anywidget                            | Interactive Jupyter environments                |
| `png`        | Renders chart as PNG image                               | Static image output (requires `vl-convert`)     |
| `svg`        | Renders chart as SVG image                               | Vector graphics output (requires `vl-convert`)  |
| `json`       | Outputs raw JSON specification                           | Debugging, integration with other tools         |

The renderer can be enabled with:

```python
import altair as alt
alt.renderers.enable('html')  # Enable the HTML renderer
```

Sources: [altair/utils/display.py:37-47](), [altair/utils/mimebundle.py:135-168](), [doc/user_guide/saving_charts.rst:177-191]()

## HTML Generation and Templates

When rendering to HTML, Altair uses a templating system to generate the necessary HTML, CSS, and JavaScript. Several templates are available for different scenarios in `altair/utils/html.py`.

The `spec_to_html` function handles the conversion of Vega-Lite specifications to HTML using one of several templates:

- `HTML_TEMPLATE`: Basic HTML template with external JavaScript dependencies [altair/utils/html.py:13-96]().
- `HTML_TEMPLATE_UNIVERSAL`: More robust template for cross-environment compatibility [altair/utils/html.py:99-169]().
- `INLINE_HTML_TEMPLATE`: Embeds JavaScript libraries directly in HTML for offline use [altair/utils/html.py:177-209]().
- `HTML_TEMPLATE_OLLI`: Template that adds accessibility features via Olli [altair/utils/html.py:212-230]().

Sources: [altair/utils/html.py:1-230](), [altair/utils/mimebundle.py:145-155]()

## MIME Bundle Generation

For integration with Jupyter and other interactive environments, Altair converts specifications to MIME bundles using `spec_to_mimebundle`. This function maps a chart format to specific MIME types.

| Format | MIME Type | Implementation |
| :--- | :--- | :--- |
| `html` | `text/html` | Calls `spec_to_html` [altair/utils/mimebundle.py:145-155]() |
| `json` | `application/json` | Returns raw spec [altair/utils/mimebundle.py:161-162]() |
| `vega-lite` | `application/vnd.vegalite.v6+json` | Returns spec with versioned MIME [altair/utils/mimebundle.py:156-160]() |
| `png` | `image/png` | Uses `vl-convert` engine [altair/utils/mimebundle.py:135-144]() |
| `svg` | `image/svg+xml` | Uses `vl-convert` engine [altair/utils/mimebundle.py:135-144]() |

If `using_vegafusion()` is true, the specification is compiled to Vega before MIME bundle generation [altair/utils/mimebundle.py:123-125]().

Sources: [altair/utils/mimebundle.py:65-169](), [altair/utils/_importers.py:8-12]()

## Chart Saving Functionality

The `save()` function in `altair/utils/save.py` provides a unified interface for exporting charts to disk.

```python
import altair as alt
chart = alt.Chart(data).mark_point().encode(x='x', y='y')
chart.save('chart.png', scale_factor=2.0)
```

The saving process:
1. **Format Inspection**: Determines the format from the file extension if not provided [altair/utils/save.py:32-50]().
2. **MIME Generation**: Calls `spec_to_mimebundle` with appropriate parameters (scale factor, engine, etc.) [altair/utils/save.py:98-168]().
3. **File Writing**: Writes the resulting bytes or string to the filesystem [altair/utils/save.py:18-30]().

For details, see [Chart Export](#6.2).

Sources: [altair/utils/save.py:171-224](), [doc/user_guide/saving_charts.rst:7-33]()

## Environment Integration

Altair integrates deeply with Jupyter through the `JupyterChart` class, which uses the `anywidget` framework to provide bi-directional communication between the Python kernel and the browser-side Vega-Lite visualization.

- **Offline Support**: `JupyterChart.enable_offline()` bundles JavaScript dependencies using `vl-convert` to allow widgets to work without a CDN connection [altair/jupyter/jupyter_chart.py:132-179]().
- **State Management**: Uses `traitlets` to synchronize chart specifications, selections, and parameters [altair/jupyter/jupyter_chart.py:108-127]().

For details, see [Jupyter Integration](#6.3).

Sources: [altair/jupyter/jupyter_chart.py:98-130](), [tests/test_jupyter_chart.py:51-74]()

---

# Page: Renderer System

# Renderer System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [altair/utils/compiler.py](altair/utils/compiler.py)
- [altair/utils/display.py](altair/utils/display.py)
- [altair/utils/plugin_registry.py](altair/utils/plugin_registry.py)
- [altair/vegalite/display.py](altair/vegalite/display.py)
- [doc/getting_started/getting_help.rst](doc/getting_started/getting_help.rst)
- [doc/user_guide/custom_renderers.rst](doc/user_guide/custom_renderers.rst)
- [doc/user_guide/data_transformers.rst](doc/user_guide/data_transformers.rst)
- [doc/user_guide/display_frontends.rst](doc/user_guide/display_frontends.rst)
- [tests/utils/test_plugin_registry.py](tests/utils/test_plugin_registry.py)

</details>



## Purpose and Scope

The Renderer System in Altair is responsible for converting Vega-Lite specifications into visual representations that can be displayed in various environments. This system uses a plugin-based architecture to bridge the gap between a declarative JSON specification and the specific requirements of display frontends like JupyterLab, VS Code, or web browsers.

## Architecture Overview

The system is built on a specialized registry that manages `RendererType` callables. These callables take a Vega-Lite specification (a Python `dict`) and return a Jupyter-compatible MIME bundle.

### Data Flow and Component Interaction

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        UserChart["User's Chart Object"]
        DisplayRequest["Display in Frontend"]
    end

    subgraph "Code Entity Space: altair/utils/display.py"
        Displayable["class Displayable"]
        RendererRegistry["class RendererRegistry"]
        MimeBundle["MimeBundleType (Dict)"]
    end

    subgraph "Code Entity Space: altair/utils/plugin_registry.py"
        PluginRegistry["class PluginRegistry"]
        PluginEnabler["class PluginEnabler"]
    end

    UserChart -->|trigger| Displayable
    Displayable -->|calls| RendererRegistry
    RendererRegistry --"inherits"--> PluginRegistry
    RendererRegistry -->|returns| MimeBundle
    MimeBundle -->|rendered by| DisplayRequest
    RendererRegistry -->|provides context| PluginEnabler
```
Sources: [altair/utils/display.py:37-47](), [altair/utils/display.py:124-167](), [altair/utils/plugin_registry.py:83-109]()

### Key Classes and Interfaces

| Entity | Location | Role |
| :--- | :--- | :--- |
| `RendererRegistry` | [altair/utils/display.py:37-117]() | A specialized `PluginRegistry` that stores functions mapping specs to MIME bundles. |
| `Displayable` | [altair/utils/display.py:124-167]() | Base class that implements `_repr_mimebundle_`, the entry point for Jupyter display. |
| `PluginRegistry` | [altair/utils/plugin_registry.py:83-204]() | Generic base class for managing named plugins, enabling them, and handling entry points. |
| `RendererType` | [altair/utils/display.py:29-29]() | Type alias for `Callable[..., MimeBundleType]`. |

## The Renderer Registry

The registry (typically accessed via `alt.renderers`) allows users to switch between different output formats. It supports both internal registration and external plugins via Python entry points.

### Registry State Management
The `PluginRegistry` manages the active renderer and its options. When a renderer is enabled, it can be passed global options (like `embed_options`) that persist for the session or a `with` block.

```mermaid
flowchart LR
    subgraph "Registry Logic (altair/utils/plugin_registry.py)"
        Enable["_enable(name, **options)"]
        Get["get()"]
        Register["register(name, value)"]
    end

    subgraph "Storage"
        Active["_active: Plugin"]
        Opts["_options: Dict"]
        Plugins["_plugins: Dict"]
    end

    Register --> Plugins
    Enable --> Active
    Enable --> Opts
    Get -->|returns| Active
```
Sources: [altair/utils/plugin_registry.py:141-150](), [altair/utils/plugin_registry.py:205-230]()

## Built-in Renderers

Altair provides several standard renderers out of the box. These are typically registered in version-specific display modules (e.g., `altair/vegalite/v6/display.py`).

| Name | Function/Base | Output MIME Type | Environment |
| :--- | :--- | :--- | :--- |
| `html` | `HTMLRenderer` | `text/html` | Jupyter Notebook, VSCode, Dashboards |
| `mimetype` | `default_renderer_base` | `application/vnd.vegalite.v6+json` | JupyterLab, nteract |
| `jupyter` | `jupyter_renderer` | `application/vnd.jupyter.widget-view+json` | Interactive Widgets (Colab, Lab) |
| `png` | `spec_to_mimebundle` | `image/png` | Static exports, GitHub |
| `svg` | `spec_to_mimebundle` | `image/svg+xml` | Vector exports |
| `json` | `json_renderer_base` | `application/json` | Debugging |

Sources: [doc/user_guide/display_frontends.rst:27-74](), [altair/utils/display.py:170-182]()

### HTML and Embed Options
The `RendererRegistry` includes a specific helper, `set_embed_options`, to configure how `vega-embed` handles the chart in the browser (e.g., changing the renderer to "svg" or toggling the action menu).

Sources: [altair/utils/display.py:49-116]()

## Data Flow: From Spec to Display

When a chart is displayed in a Jupyter environment, the following sequence occurs:

1.  **MIME Request**: The frontend calls `chart._repr_mimebundle_()`.
2.  **Renderer Selection**: `Displayable` calls `self.renderers.get()` to retrieve the active renderer function [altair/utils/display.py:163-165]().
3.  **Transformation**: The renderer function (e.g., `HTMLRenderer`) processes the `spec` [altair/utils/display.py:165-165]().
4.  **Data Processing**: Before rendering, data transformers (like `limit_rows` or `to_json`) may have already modified the spec [doc/user_guide/data_transformers.rst:6-14]().
5.  **MIME Bundle Return**: A dictionary containing the formatted output and metadata is returned to the frontend [doc/user_guide/custom_renderers.rst:6-20]().

## Extending the System

### Custom Renderers
A custom renderer is a simple function that returns a MIME bundle. Users can register these to support proprietary frontends or custom output logic.

```python
def my_custom_renderer(spec):
    return {'text/plain': f"Chart with {len(spec.get('data', []))} data points"}

alt.renderers.register('custom', my_custom_renderer)
alt.renderers.enable('custom')
```
Sources: [doc/user_guide/custom_renderers.rst:32-44]()

### Entry Point Integration
Third-party packages can provide renderers by defining entry points in their `pyproject.toml` under the group specified when the `RendererRegistry` was initialized (e.g., `altair.vegalite.v6.renderer`).

Sources: [altair/utils/plugin_registry.py:87-98](), [altair/utils/plugin_registry.py:177-181]()

## Related Systems
*   **Data Transformers**: Managed via `alt.data_transformers`, these process the data before it reaches the renderer [doc/user_guide/data_transformers.rst:132-143]().
*   **Compiler Registry**: A separate registry (`VegaLiteCompilerRegistry`) handles the conversion from Vega-Lite to Vega specs [altair/utils/compiler.py:9-14]().

Sources: [altair/utils/compiler.py:12-13](), [doc/user_guide/data_transformers.rst:1-14]()

---

# Page: Chart Export

# Chart Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [altair/jupyter/js/index.js](altair/jupyter/js/index.js)
- [altair/utils/_importers.py](altair/utils/_importers.py)
- [altair/utils/html.py](altair/utils/html.py)
- [altair/utils/mimebundle.py](altair/utils/mimebundle.py)
- [altair/utils/save.py](altair/utils/save.py)
- [doc/_static/chart.html](doc/_static/chart.html)
- [doc/getting_started/getting_help.rst](doc/getting_started/getting_help.rst)
- [doc/user_guide/custom_renderers.rst](doc/user_guide/custom_renderers.rst)
- [doc/user_guide/data_transformers.rst](doc/user_guide/data_transformers.rst)
- [doc/user_guide/display_frontends.rst](doc/user_guide/display_frontends.rst)
- [doc/user_guide/saving_charts.rst](doc/user_guide/saving_charts.rst)

</details>



This page documents Altair's chart export capabilities, which allow visualizations to be saved in various formats for sharing, publication, or further processing. For information about displaying charts during interactive exploration, see [Renderer System](6.1).

## Overview

Altair provides a flexible system for exporting charts to different formats through the `Chart.save()` method. The primary supported export formats are:

- **JSON**: Raw Vega-Lite specifications for further processing.
- **HTML**: Web-ready visualizations with embedded Vega libraries.
- **PNG, SVG, PDF**: Static image formats for publication.
- **Vega**: Compiled Vega specifications (low-level).

The export system is designed to handle these formats with a consistent API while providing format-specific customization options.

Sources: [altair/utils/save.py:171-185](), [doc/user_guide/saving_charts.rst:7-19]()

## Export Architecture

The chart export system converts Altair chart objects into various output formats using a pipeline architecture that often leverages `spec_to_mimebundle`.

### Export Architecture Diagram

```mermaid
flowchart TD
    subgraph "Chart Object"
        chart["alt.Chart instance"]
    end

    subgraph "Export Pipeline"
        toDict["to_dict() → JSON Spec"]
        saveFunc["altair.utils.save.save()"]
        mimeBundle["altair.utils.mimebundle.spec_to_mimebundle()"]
    end

    subgraph "Format Handlers"
        json["JSON.dumps"]
        html["altair.utils.html.spec_to_html()"]
        imgGen["vl-convert-python engine"]
    end

    subgraph "Output Formats"
        jsonOut[".json file"]
        htmlOut[".html file"]
        pngOut[".png file"]
        svgOut[".svg file"]
        pdfOut[".pdf file"]
    end

    chart -- "calls .save()" --> saveFunc
    saveFunc -- "extracts" --> toDict
    saveFunc -- "calls" --> mimeBundle
    
    mimeBundle -- "format='json'" --> json
    mimeBundle -- "format='html'" --> html
    mimeBundle -- "format='png'|'svg'|'pdf'" --> imgGen
    
    json --> jsonOut
    html --> htmlOut
    imgGen --> pngOut
    imgGen --> svgOut
    imgGen --> pdfOut
```

Sources: [altair/utils/save.py:78-169](), [altair/utils/mimebundle.py:65-168]()

### Key Components

The export system consists of several key components:

1.  **`save()` function**: The core logic defined in `altair/utils/save.py` which is called by the `Chart.save` method. It handles format detection from file extensions [altair/utils/save.py:32-49]().
2.  **`spec_to_mimebundle()`**: A utility that converts a Python dictionary (the Vega-Lite spec) into a MIME bundle [altair/utils/mimebundle.py:65-75]().
3.  **`spec_to_html()`**: Generates HTML strings using Jinja2 templates like `HTML_TEMPLATE` or `INLINE_HTML_TEMPLATE` [altair/utils/html.py:13-209]().
4.  **`vl-convert`**: An external dependency (`vl-convert-python`) used as the engine for converting Vega-Lite specs to high-quality static images or compiled Vega [altair/utils/_importers.py:40-63]().

```mermaid
classDiagram
    class Chart {
        +save(fp, format, ...)
    }
    
    class SaveLogic {
        <<module>>
        +save(chart, fp, format, ...)
        +write_file_or_filename(fp, content)
    }
    
    class MimeBundleLogic {
        <<module>>
        +spec_to_mimebundle(spec, format, ...)
        +_spec_to_mimebundle_with_engine()
    }
    
    class HTMLUtils {
        <<module>>
        +spec_to_html(spec, mode, ...)
        +HTML_TEMPLATE
        +INLINE_HTML_TEMPLATE
    }
    
    Chart ..> SaveLogic : invokes
    SaveLogic --> MimeBundleLogic : calls
    MimeBundleLogic --> HTMLUtils : for 'html' format
    MimeBundleLogic --> vl_convert : for static images
```

Sources: [altair/utils/save.py:171-185](), [altair/utils/mimebundle.py:135-155](), [altair/utils/html.py:307-356]()

## Export Formats

### JSON Format
The fundamental representation of an Altair chart is a JSON string. The `Chart.to_json()` method returns this string directly, while `Chart.save('filename.json')` writes it to a file [doc/user_guide/saving_charts.rst:12-33]().

### HTML Format
Saving to HTML creates a file that loads the necessary Javascript (Vega, Vega-Lite, Vega-Embed) to render the chart in a browser [doc/user_guide/saving_charts.rst:71-81]().

-   **Templates**: Altair uses several Jinja2 templates: `standard`, `universal`, `inline`, and `olli` [altair/utils/html.py:10]().
-   **Offline Support**: By setting `inline=True` in `save()`, Altair uses the `INLINE_HTML_TEMPLATE` which bundles the required Javascript libraries directly into the HTML file [altair/utils/html.py:177-209](), [doc/user_guide/saving_charts.rst:160-168]().

### Static Images (PNG, SVG, PDF)
Static export requires the `vl-convert-python` package [doc/user_guide/saving_charts.rst:219-229]().
-   **Scale Factor**: The `scale_factor` argument allows increasing the physical size of the output without losing resolution [doc/user_guide/saving_charts.rst:211-215]().
-   **PPI**: For PNGs, the `ppi` argument can be used to set pixels-per-inch [doc/user_guide/saving_charts.rst:201-209]().

Sources: [altair/utils/save.py:110-153](), [altair/utils/mimebundle.py:135-144]()

## Export API and Logic

### Format Detection
The `set_inspect_format_argument` function automatically determines the output format from the file extension if the `format` parameter is not explicitly provided [altair/utils/save.py:32-49]().

### Data Flow for File Writing
The `write_file_or_filename` utility handles writing both string and byte content to file-like objects or paths, ensuring the correct mode (`'w'` or `'wb'`) and encoding are used [altair/utils/save.py:18-30]().

| Format | Mode | Content Type |
| :--- | :--- | :--- |
| HTML | `w` | String (HTML) |
| JSON | `w` | String (JSON) |
| PNG | `wb` | Bytes (Binary) |
| SVG | `w` | String (XML) |
| PDF | `wb` | Bytes (Binary) |

Sources: [altair/utils/save.py:109-168]()

## Dependencies

-   **Base**: Altair (no extra dependencies for JSON or standard HTML).
-   **Image/Offline Export**: `vl-convert-python` is required for PNG, SVG, PDF, and `inline=True` HTML [altair/utils/_importers.py:40-63](), [doc/user_guide/saving_charts.rst:219-229]().
-   **VegaFusion**: If `using_vegafusion()` is active, the spec is compiled to Vega before being passed to the mimebundle logic [altair/utils/mimebundle.py:123-125]().

Sources: [altair/utils/_importers.py:40-63](), [altair/utils/mimebundle.py:123-125]()

---

# Page: Jupyter Integration

# Jupyter Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [altair/jupyter/js/index.js](altair/jupyter/js/index.js)
- [altair/jupyter/jupyter_chart.py](altair/jupyter/jupyter_chart.py)
- [altair/utils/_importers.py](altair/utils/_importers.py)
- [doc/case_studies/index.rst](doc/case_studies/index.rst)
- [doc/case_studies/numpy-tooltip-images.rst](doc/case_studies/numpy-tooltip-images.rst)
- [doc/user_guide/data.rst](doc/user_guide/data.rst)
- [doc/user_guide/interactions/bindings_widgets.rst](doc/user_guide/interactions/bindings_widgets.rst)
- [doc/user_guide/interactions/expressions.rst](doc/user_guide/interactions/expressions.rst)
- [doc/user_guide/interactions/index.rst](doc/user_guide/interactions/index.rst)
- [doc/user_guide/interactions/jupyter_chart.rst](doc/user_guide/interactions/jupyter_chart.rst)
- [doc/user_guide/interactions/parameters.rst](doc/user_guide/interactions/parameters.rst)
- [doc/user_guide/marks/index.rst](doc/user_guide/marks/index.rst)
- [doc/user_guide/scale_resolve.rst](doc/user_guide/scale_resolve.rst)
- [doc/user_guide/times_and_dates.rst](doc/user_guide/times_and_dates.rst)
- [tests/examples_arguments_syntax/maps_faceted_species.py](tests/examples_arguments_syntax/maps_faceted_species.py)
- [tests/examples_methods_syntax/maps_faceted_species.py](tests/examples_methods_syntax/maps_faceted_species.py)
- [tests/test_jupyter_chart.py](tests/test_jupyter_chart.py)
- [tests/utils/test_compiler.py](tests/utils/test_compiler.py)
- [tests/utils/test_html.py](tests/utils/test_html.py)
- [tests/utils/test_mimebundle.py](tests/utils/test_mimebundle.py)
- [tests/vegalite/test_common.py](tests/vegalite/test_common.py)

</details>



This page documents Altair's integration with Jupyter environments through the `JupyterChart` widget class, which provides enhanced interactivity and selection management capabilities. For information about general rendering systems, see [Renderer System](#6.1), and for exporting charts to static formats, see [Chart Export](#6.2).

## Overview

The `JupyterChart` class provides a bidirectional communication channel between Altair charts in Python and their rendered Vega-Lite visualizations in Jupyter notebooks. This enables real-time access to selections and parameters, allowing for more interactive data exploration workflows.

A `JupyterChart` instance acts as a wrapper around an Altair `Chart` object, using the `anywidget` framework to synchronize state between the Python kernel and the browser's JavaScript environment.

Title: Jupyter Integration Data Flow
```mermaid
flowchart TB
    subgraph "Python Environment (Kernel)"
        ALT["altair.Chart"]
        JC["altair.JupyterChart"]
        SEL["altair.jupyter.jupyter_chart.Selections"]
        PAR["altair.jupyter.jupyter_chart.Params"]
    end

    subgraph "Jupyter Frontend (Browser)"
        VE["vega-embed"]
        WID["anywidget DOM Element"]
        INT["User Interactions (Click/Drag)"]
    end

    ALT --> JC
    JC --> SEL
    JC --> PAR
    JC <--> WID
    WID --> VE
    VE --> INT
    INT --> VE
    VE --> WID
```
Sources: [altair/jupyter/jupyter_chart.py:98-128](), [altair/jupyter/js/index.js:9-91]()

## Basic Usage

To create an interactive chart in Jupyter, pass an Altair chart object to the `JupyterChart` constructor:

```python
import altair as alt
from altair.datasets import data

source = data.cars()
brush = alt.selection_interval(name='brush')
chart = alt.Chart(source).mark_point().encode(
    x='Horsepower:Q',
    y='Miles_per_Gallon:Q',
    color=alt.when(brush).then('Origin:N').otherwise(alt.value('lightgray'))
).add_params(brush)

# Create a JupyterChart from the Altair chart
j_chart = alt.JupyterChart(chart)
j_chart
```
Sources: [doc/user_guide/interactions/parameters.rst:167-177](), [altair/jupyter/jupyter_chart.py:180-188]()

### Configuration Options

The `JupyterChart` constructor accepts parameters to tune the communication bridge:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `chart` | `TopLevelSpec` | Required | The Altair chart instance to display. |
| `debounce_wait` | `int` | `10` | Wait time in ms before syncing updates to the kernel. |
| `max_wait` | `bool` | `True` | If True, forces updates every `debounce_wait` ms during active interaction. |
| `debug` | `bool` | `False` | Enables debug logging for widget communication. |
| `embed_options` | `dict` | `None` | Dictionary of options passed to `vegaEmbed`. |

Sources: [altair/jupyter/jupyter_chart.py:180-218]()

## Selections and Parameters Architecture

The integration leverages `traitlets` to mirror the state of Vega signals in Python.

Title: Selection and Parameter Synchronization
```mermaid
flowchart LR
    subgraph "Widget Components"
        JS["altair/jupyter/js/index.js"]
        PY["altair.JupyterChart"]
    end

    subgraph "Python Traitlets"
        PT["Params (traitlets.HasTraits)"]
        ST["Selections (traitlets.HasTraits)"]
        IC["_vl_selections / _params traitlets"]
    end

    subgraph "JavaScript (Vega Runtime)"
        VO["Vega View API"]
        CL["addSignalListener"]
        SW["lodashDebounce handler"]
    end

    PY -- "spec trait" --> JS
    JS -- "vegaEmbed(el, spec)" --> VO
    VO -- "Signal Change" --> CL
    CL -- "Debounced" --> SW
    SW -- "model.set()" --> IC
    IC -- "Notify" --> ST
    IC -- "Notify" --> PT
```
Sources: [altair/jupyter/jupyter_chart.py:21-92](), [altair/jupyter/js/index.js:56-90]()

### Accessing Selections

Selections are accessible via the `selections` property. Altair maps Vega selection stores to Python objects:
* `PointSelection`: For discrete points.
* `IntervalSelection`: For continuous ranges (brushes).
* `IndexSelection`: For index-based point selections.

Selections in `JupyterChart` are **read-only** from the Python side to prevent state desynchronization with the browser's Vega runtime. Attempting to set a selection trait from Python will raise a `ValueError`.

Sources: [altair/jupyter/jupyter_chart.py:49-92](), [altair/jupyter/jupyter_chart.py:238-278](), [tests/test_jupyter_chart.py:105-142]()

### Parameters

Variable parameters (created via `alt.param`) are synchronized through the `params` property. Unlike selections, parameters can be updated from Python, which triggers a signal update in the Vega view via `api.view.signal(param, value)`.

Sources: [altair/jupyter/jupyter_chart.py:21-47](), [altair/jupyter/js/index.js:93-98]()

## Advanced Integration Features

### Offline Mode

By default, `JupyterChart` loads its JavaScript dependencies (like `vega-embed`) from a CDN. For environments without internet access, `enable_offline` can be used to bundle dependencies using `vl-convert`.

```python
alt.JupyterChart.enable_offline(True)
```
This method uses `vl_convert.javascript_bundle` to create a self-contained ES module for the widget.

Sources: [altair/jupyter/jupyter_chart.py:132-178](), [altair/utils/_importers.py:40-63]()

### VegaFusion Integration

When the `vegafusion` transformer is enabled, `JupyterChart` can offload data transformations to the Python kernel. This is critical for large datasets that would otherwise exceed browser memory limits.

1. The chart is compiled to a VegaFusion chart state.
2. A "watch plan" is sent to the frontend to specify which signals or data objects need to be synchronized.
3. When a watched signal changes in the browser, the update is sent to Python, processed by VegaFusion, and the resulting data is sent back to the browser.

Sources: [altair/jupyter/jupyter_chart.py:302-346](), [altair/utils/_importers.py:14-37]()

### Timezone Handling

To ensure that temporal data is rendered consistently with the user's environment, `JupyterChart` detects the browser's local timezone using `Intl.DateTimeFormat().resolvedOptions().timeZone` and synchronizes it to the `local_tz` traitlet.

Sources: [altair/jupyter/js/index.js:27](), [altair/jupyter/jupyter_chart.py:112]()

## Implementation Details

### JavaScript Rendering and Listeners

The frontend implementation in `altair/jupyter/js/index.js` performs the following key tasks:
* **Initialization**: Calls `vegaEmbed` and stores the resulting `api` object.
* **Selection Monitoring**: Iterates over `_vl_selections` and attaches listeners using `api.view.addSignalListener`.
* **Debouncing**: Uses `lodash/debounce` to group rapid interactions (like dragging a brush) into a single update to the Python kernel.
* **Cleanup**: Uses `api.finalize()` when the widget is destroyed to prevent memory leaks.

Sources: [altair/jupyter/js/index.js:9-55](), [altair/jupyter/js/index.js:58-75]()

### Error Reporting

If the chart specification contains errors that prevent rendering, the widget replaces the chart area with a red error message pointing to the JavaScript console for details.

Sources: [altair/jupyter/js/index.js:12-20]()

---

# Page: Development and Extension

# Development and Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-free-threaded.yml](.github/workflows/build-free-threaded.yml)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/docbuild.yml](.github/workflows/docbuild.yml)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.github/workflows/weekly.yml](.github/workflows/weekly.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [NOTES_FOR_MAINTAINERS.md](NOTES_FOR_MAINTAINERS.md)
- [README.md](README.md)
- [RELEASING.md](RELEASING.md)
- [altair/__init__.py](altair/__init__.py)
- [doc/conf.py](doc/conf.py)
- [doc/getting_started/installation.rst](doc/getting_started/installation.rst)
- [doc/releases/changes.rst](doc/releases/changes.rst)
- [doc/user_guide/api.rst](doc/user_guide/api.rst)
- [images/cars.png](images/cars.png)
- [images/cars_scatter_bar.gif](images/cars_scatter_bar.gif)
- [tests/test_toplevel.py](tests/test_toplevel.py)
- [tools/__init__.py](tools/__init__.py)
- [tools/cleanup_nightlies.py](tools/cleanup_nightlies.py)
- [tools/generate_api_docs.py](tools/generate_api_docs.py)
- [tools/generate_nightly_version.py](tools/generate_nightly_version.py)

</details>



This page provides a high-level overview of how to contribute to the Altair codebase and extend its functionality. It covers the development environment, the schema-driven architecture, and the systems for testing and documentation.

## Development Environment Setup

Altair uses `uv` as its primary package and project manager for development. The workflow involves forking the repository, setting up a virtual environment, and installing all development extras.

```mermaid
graph TD
    subgraph "Local Setup"
    A["git clone"] --> B["uv venv -p 3.12"]
    B --> C["source .venv/bin/activate"]
    C --> D["uv sync --all-extras"]
    end

    subgraph "Development Cycle"
    D --> E["Edit Code"]
    E --> F["uv run task generate-schema-wrapper"]
    F --> G["uv run task test"]
    G -->|Failures| E
    G -->|Pass| H["git commit & push"]
    end

    H --> I["Create Pull Request"]
```

The `uv sync --all-extras` command ensures that all dependencies for testing, documentation building, and optional data backends are available [CONTRIBUTING.md:72-75]().

Sources: [CONTRIBUTING.md:18-88]()

## Schema Generation System

A defining characteristic of Altair's architecture is that the majority of the Python API is automatically generated from the Vega-Lite JSON schema. This ensures full conformance with the specification.

| Component | Description | Source File |
|:---|:---|:---|
| **Generator Script** | Downloads schemas and generates Python wrappers | `tools/generate_schema_wrapper.py` |
| **Low-level Wrappers** | Classes directly mapping to schema definitions | `altair/vegalite/v6/schema/core.py` |
| **High-level Wrappers** | Channel and Mixin classes for the user-facing API | `altair/vegalite/v6/schema/channels.py` |
| **Schema Versions** | Defined in project metadata | `pyproject.toml` |

The generation script is designed to be deterministic; if the Vega-Lite version is unchanged, the output remains identical [NOTES_FOR_MAINTAINERS.md:26-28]().

Sources: [NOTES_FOR_MAINTAINERS.md:3-28](), [CONTRIBUTING.md:92-99]()

## Build and Testing Infrastructure

Altair employs several GitHub Actions workflows to maintain code quality and cross-version compatibility.

*   **Build Pipeline (`build.yml`)**: Tests Altair against a matrix of Python versions (3.10 through 3.14) and dependency sets (minimum vs. latest) [.github/workflows/build.yml:9-14](). It also validates that the local schema generation matches the committed code [.github/workflows/build.yml:51-75]().
*   **Linting (`lint.yml`)**: Executes `ruff` for linting and formatting, and `mypy` for static type checking [.github/workflows/lint.yml:25-33]().
*   **Documentation Build (`docbuild.yml`)**: Verifies that the documentation and example gallery can be compiled without errors [.github/workflows/docbuild.yml:23-30]().

For more details on the infrastructure, see **[Build and Release Pipeline](#7.1)**.

Sources: [.github/workflows/build.yml:1-90](), [.github/workflows/lint.yml:1-34](), [.github/workflows/docbuild.yml:1-32]()

## Documentation System

The documentation is built using Sphinx and a set of custom extensions that allow embedding live Altair charts directly into the documentation pages.

```mermaid
graph LR
    subgraph "Input Space"
    DOC["doc/*.rst"]
    GAL["tests/examples_methods_syntax/*.py"]
    SRC["altair/*.py docstrings"]
    end

    subgraph "Processing (Sphinx)"
    CONF["doc/conf.py"]
    API_GEN["tools/generate_api_docs.py"]
    EXT["sphinxext/altairgallery.py"]
    end

    DOC --> CONF
    GAL --> EXT
    SRC --> API_GEN
    
    CONF --> HTML["HTML Documentation"]
    EXT --> HTML
    API_GEN --> HTML
```

The `doc/conf.py` file configures the `pydata_sphinx_theme` and various extensions like `sphinxext_altair.altairplot` for rendering charts [doc/conf.py:32-45]().

For more details on contributing to the docs, see **[Documentation System](#7.2)**.

Sources: [doc/conf.py:1-165](), [tools/generate_api_docs.py:1-20]()

## Extension Mechanisms

Altair is designed to be extensible through registry-based systems. This allows users and developers to plug in custom behaviors for data processing, rendering, and styling.

*   **Theming System**: Custom themes can be registered to provide consistent styling across visualizations. For details, see **[Theming System](#7.3)**.
*   **Renderer Registry**: Manages how the resulting Vega-Lite JSON is displayed (e.g., in Jupyter, as a PNG, or in a web browser).
*   **Data Transformers**: Allows for custom handling of large datasets, such as automatic conversion to Parquet or integration with `vegafusion`.

Sources: [altair/__init__.py:6-246](), [doc/conf.py:197-200]()

## Release Process

Releasing a new version of Altair involves a coordinated set of steps to update version strings, tag the repository, and publish to PyPI.

1.  **Version Update**: Version numbers must be synchronized in `altair/__init__.py` [altair/__init__.py:2]() and `doc/conf.py` [doc/conf.py:82]().
2.  **Publication**: The package is published using `uv run task publish` [RELEASING.md:45]().
3.  **Documentation Deployment**: The documentation is pushed to the GitHub Pages repository via `uv run task doc-publish-clean-build` [RELEASING.md:49]().

Sources: [RELEASING.md:1-78]()

---

# Page: Build and Release Pipeline

# Build and Release Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-free-threaded.yml](.github/workflows/build-free-threaded.yml)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/docbuild.yml](.github/workflows/docbuild.yml)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.github/workflows/weekly.yml](.github/workflows/weekly.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [NOTES_FOR_MAINTAINERS.md](NOTES_FOR_MAINTAINERS.md)
- [README.md](README.md)
- [RELEASING.md](RELEASING.md)
- [doc/getting_started/installation.rst](doc/getting_started/installation.rst)
- [images/cars.png](images/cars.png)
- [images/cars_scatter_bar.gif](images/cars_scatter_bar.gif)
- [tests/__init__.py](tests/__init__.py)
- [tests/examples_arguments_syntax/__init__.py](tests/examples_arguments_syntax/__init__.py)
- [tests/examples_methods_syntax/__init__.py](tests/examples_methods_syntax/__init__.py)
- [tests/test_examples.py](tests/test_examples.py)
- [tests/test_toplevel.py](tests/test_toplevel.py)
- [tests/utils/test_core.py](tests/utils/test_core.py)
- [tests/utils/test_server.py](tests/utils/test_server.py)
- [tests/utils/test_to_values_narwhals.py](tests/utils/test_to_values_narwhals.py)
- [tests/utils/test_utils.py](tests/utils/test_utils.py)
- [tools/__init__.py](tools/__init__.py)
- [tools/cleanup_nightlies.py](tools/cleanup_nightlies.py)
- [tools/generate_nightly_version.py](tools/generate_nightly_version.py)

</details>



This document provides a comprehensive guide to the build, testing, and release process for the Altair visualization library. It covers the development workflow, automated testing, and release procedures used to maintain and publish new versions of the package.

## Development Environment and Tools

Altair's development environment relies on `uv` for managing dependencies, running tasks, and handling virtual environments.

```mermaid
flowchart TD
    subgraph "Development Environment"
        UV["uv\nPackage & Environment Manager"]
        Python["Python (3.10-3.14)"]
        Ruff["Ruff\nLinter & Formatter"]
        MyPy["MyPy\nType Checker"]
        Pytest["Pytest\nTest Runner"]
    end

    UV --> Python
    UV --> Ruff
    UV --> MyPy
    UV --> Pytest
    
    subgraph "Development Tasks (pyproject.toml)"
        GenSchema["generate-schema-wrapper\nVega-Lite Schema to Python"]
        TestTask["test\nUnit Tests & Linting"]
        DocTask["doc-publish-clean-build\nDocumentation Build"]
        PublishTask["publish\nPackage Release"]
    end
    
    UV --> GenSchema
    UV --> TestTask
    UV --> DocTask
    UV --> PublishTask
```

Sources: [CONTRIBUTING.md:32-49](), [CONTRIBUTING.md:72-75](), [RELEASING.md:7-8](), [.github/workflows/build.yml:23-29]()

### Key Tools

- **uv**: Primary tool for environment synchronization (`uv sync --all-extras`) and running defined tasks. [CONTRIBUTING.md:32-75]()
- **Ruff**: Handles both linting (`ruff check`) and formatting (`ruff format`). [.github/workflows/lint.yml:25-30]()
- **MyPy**: Performs static type checking on the `altair` and `tests` directories. [.github/workflows/lint.yml:31-33]()
- **Pytest**: The core test runner, often executed via `uv run pytest`. [.github/workflows/build.yml:76-78]()

## Continuous Integration Pipeline

Altair uses GitHub Actions to validate code changes across a matrix of environments.

```mermaid
flowchart TD
    PR["Pull Request\nor Push"] --> |"Trigger"| GHA["GitHub Actions"]
    
    subgraph "GitHub Actions Workflows"
        Build["build.yml\nMatrix testing across\nPython & Dependency versions"]
        Lint["lint.yml\nCode quality checks\n(Ruff & MyPy)"]
        DocBuild["docbuild.yml\nDocumentation build\nand doctests"]
        Weekly["weekly.yml\nWeekly dev builds\nand dependency audits"]
    end
    
    GHA --> Build
    GHA --> Lint
    GHA --> DocBuild
    GHA --> Weekly
    
    subgraph "Build Workflow Steps"
        Matrix["Test Matrix\nPython: 3.10-3.14\nDeps: minimum & latest"]
        SchemaGen["Schema Generation Check\nVerifies no changes in generated code"]
        UnitTests["Unit Tests\nRun with pytest --numprocesses=logical"]
        SchemaValidation["check-jsonschema\nVerify Vega-Lite schema integrity"]
    end
    
    Build --> Matrix
    Matrix --> SchemaGen
    Matrix --> UnitTests
    Matrix --> SchemaValidation
```

Sources: [.github/workflows/build.yml:1-87](), [.github/workflows/docbuild.yml:1-30](), [.github/workflows/lint.yml:1-34](), [.github/workflows/weekly.yml:1-90]()

### GitHub Actions Workflows

1. **Build Workflow** (`build.yml`):
   - Tests across Python 3.10 to 3.14. [.github/workflows/build.yml:13-13]()
   - Tests "minimum" dependency versions (e.g., `jsonschema==3.0`, `narwhals==1.27.1`) to ensure backward compatibility. [.github/workflows/build.yml:31-35]()
   - Uninstalls optional dependencies (like `pyarrow` or `vegafusion`) on specific jobs to verify the core library remains functional without them. [.github/workflows/build.yml:36-43]()
   - Validates the local `vega-lite-schema.json` against metaschemas. [.github/workflows/build.yml:79-87]()

2. **Lint Workflow** (`lint.yml`):
   - Executes `ruff check` and `ruff format --check`. [.github/workflows/lint.yml:25-30]()
   - Runs `mypy altair tests`. [.github/workflows/lint.yml:31-33]()

3. **Weekly Workflow** (`weekly.yml`):
   - Runs every Monday to detect breakages from upstream dependency updates. [.github/workflows/weekly.yml:3-5]()
   - Generates a PEP 440 compliant `.devYYYYMMDD` version and publishes to PyPI. [.github/workflows/weekly.yml:116-147]()
   - Audits dependency changes by comparing `uv.lock` snapshots. [.github/workflows/weekly.yml:148-178]()

## Code Generation System

Altair's core API is programmatically derived from the Vega-Lite JSON schema to ensure 1:1 specification compliance.

```mermaid
flowchart TD
    subgraph "tools/generate_schema_wrapper.py"
        Schema["vega-lite-schema.json"] --> Generator["Schema Wrapper Generator"]
        Generator --> Core["altair/vegalite/v6/schema/core.py"]
        Generator --> Channels["altair/vegalite/v6/schema/channels.py"]
        Generator --> Mixins["altair/vegalite/v6/schema/mixins.py"]
    end
    
    subgraph "CI Verification"
        RunGen["python tools/generate_schema_wrapper.py"]
        GitDiff["git ls-files --modified"]
        RunGen --> GitDiff
        GitDiff --> |"Changes detected?"| Fail["Fail Build"]
    end
```

Sources: [NOTES_FOR_MAINTAINERS.md:3-25](), [.github/workflows/build.yml:51-75](), [CONTRIBUTING.md:92-99]()

The generation script performs the following:
- Downloads schema files from specific Vega-Lite releases. [NOTES_FOR_MAINTAINERS.md:18-20]()
- Generates low-level `schemapi` wrappers in `core.py`. [NOTES_FOR_MAINTAINERS.md:21-22]()
- Generates high-level abstractions for encoding channels and mixins. [NOTES_FOR_MAINTAINERS.md:23-24]()
- The CI pipeline verifies that the generated code is up-to-date by running the script and checking for `git` diffs. [.github/workflows/build.yml:51-75]()

## Testing Infrastructure

The testing suite uses `pytest` and incorporates various decorators to handle optional dependencies and platform-specific issues.

### Test Utilities and Marks
The `tests/__init__.py` file defines custom marks to manage the test execution flow:
- `@slow`: Marks tests for exclusion in fast runs. [tests/__init__.py:43-60]()
- `@skip_requires_vl_convert`: Skips tests if `vl-convert` is missing. [tests/__init__.py:84-86]()
- `@skip_requires_pyarrow`: Skips tests if `pyarrow` is missing, with special handling for Windows timezone data issues. [tests/__init__.py:161-186]()

### Data Sanitization Tests
Crucial tests in `tests/utils/test_utils.py` ensure that various data backends (Pandas, Polars, PyArrow, Narwhals) are correctly converted to JSON-serializable formats.
- `test_infer_vegalite_type`: Validates mapping of Python/Pandas types to Vega-Lite types (quantitative, nominal, temporal). [tests/utils/test_utils.py:17-36]()
- `test_sanitize_dataframe`: Verifies that DataFrames with nulls and mixed types are cleaned for JSON serialization. [tests/utils/test_utils.py:37-88]()

Sources: [tests/__init__.py:1-215](), [tests/utils/test_utils.py:1-210](), [CONTRIBUTING.md:104-133]()

## Release Process

Releases are coordinated through a manual checklist involving version bumps and automated publishing tasks.

### Release Workflow
1. **Sync**: Ensure the local `main` branch is clean and synced with upstream. [RELEASING.md:9-14]()
2. **Version Bump**: Update `__version__` in `altair/__init__.py` and `release` in `doc/conf.py`. [RELEASING.md:24-28]()
3. **Publishing**: Execute `uv run task publish` to build the source distribution and universal wheel, then upload to PyPI. [RELEASING.md:42-46]()
4. **Docs**: Execute `uv run task doc-publish-clean-build` to push the new documentation to the `altair-viz.github.io` repository. [RELEASING.md:47-50]()
5. **Post-Release**: Tag the commit (e.g., `v6.0.0`) and bump the version to the next `dev` cycle. [RELEASING.md:51-64]()

### Version Management
Versions for the entire ecosystem are tracked in `pyproject.toml` under `[tool.altair.vega]`, including:
- `vega-datasets`
- `vega-embed`
- `vega-lite`

Sources: [RELEASING.md:1-78](), [NOTES_FOR_MAINTAINERS.md:31-72]()

## Package Distribution

Altair is distributed via PyPI and Conda-Forge.

| Channel | Install Command | Primary Artifacts |
| :--- | :--- | :--- |
| **PyPI** | `pip install altair[all]` | Source Dist (.tar.gz), Universal Wheel (.whl) |
| **Conda-Forge** | `conda install -c conda-forge altair-all` | Conda package |
| **Pyodide/WASM** | `micropip.install("altair")` | Pure Python Wheel |

Sources: [README.md:90-102](), [doc/getting_started/installation.rst:8-55](), [RELEASING.md:73-75]()

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [altair/__init__.py](altair/__init__.py)
- [altair/expr/__init__.py](altair/expr/__init__.py)
- [doc/_static/altair-gallery.css](doc/_static/altair-gallery.css)
- [doc/_static/altair-plot.css](doc/_static/altair-plot.css)
- [doc/_templates/navbar-project.html](doc/_templates/navbar-project.html)
- [doc/_templates/sidebar-logo.html](doc/_templates/sidebar-logo.html)
- [doc/conf.py](doc/conf.py)
- [doc/index.rst](doc/index.rst)
- [doc/releases/changes.rst](doc/releases/changes.rst)
- [doc/user_guide/api.rst](doc/user_guide/api.rst)
- [sphinxext/code_ref.py](sphinxext/code_ref.py)
- [tests/altair_theme_test.py](tests/altair_theme_test.py)
- [tools/generate_api_docs.py](tools/generate_api_docs.py)
- [tools/markup.py](tools/markup.py)
- [tools/vega_expr.py](tools/vega_expr.py)

</details>



This document details Altair's documentation generation system, including the infrastructure, automated API documentation, and the example gallery processing. The system leverages Sphinx with several custom extensions to bridge the gap between Python source code, Vega-Lite schemas, and interactive web visualizations.

## Overview

Altair's documentation system is designed to keep technical documentation in sync with the auto-generated API classes derived from the Vega-Lite schema. It consists of a Sphinx-based build process, custom tools for parsing Vega documentation, and specialized extensions for rendering live charts.

The following diagram maps the documentation components to the specific code entities responsible for their generation:

**Documentation System Implementation Map**
```mermaid
flowchart TD
    subgraph SourceCode["Code Entity Space"]
        CONF["doc/conf.py"]
        GEN_API["tools/generate_api_docs.py"]
        VEGA_EXPR["tools/vega_expr.py"]
        CODE_REF["sphinxext/code_ref.py"]
        GALLERY_EXT["sphinxext/altairgallery.py"]
    end

    subgraph DocOutput["Natural Language / UI Space"]
        API_REF["API Reference Page"]
        EX_GALLERY["Example Gallery"]
        EXPR_DOCS["alt.expr Documentation"]
        THEME_PREV["Interactive Theme Preview"]
    end

    GEN_API -- "Writes" --> API_REF
    VEGA_EXPR -- "Parses Vega Docs to" --> EXPR_DOCS
    GALLERY_EXT -- "Generates" --> EX_GALLERY
    CODE_REF -- "Provides" --> THEME_PREV
    CONF -- "Configures Extensions" --> SourceCode
```
Sources: [doc/conf.py:32-45](), [tools/generate_api_docs.py:15-17](), [tools/vega_expr.py:1-6](), [sphinxext/code_ref.py:169-177]()

## API Reference Generation

The API reference is not purely static; it is partially managed by `tools/generate_api_docs.py`. This script fills the contents of `doc/user_guide/api.rst` by inspecting the `altair` module at build time.

### Automated API Mapping
The script categorizes Altair objects into several sections using specific filters:
*   **Top-Level Objects**: Classes inheriting from `alt.TopLevelMixin` (e.g., `Chart`, `LayerChart`) [tools/generate_api_docs.py:153-154]().
*   **Encoding Channels**: Classes inheriting from `alt.SchemaBase` found in `alt.channels` [tools/generate_api_docs.py:157-158]().
*   **Low-Level Schema Wrappers**: Classes in `alt.schema.core` that are not shadowed by higher-level channel names like `Color` or `Text` [tools/generate_api_docs.py:192-200]().

### Data Flow for API Docs
```mermaid
flowchart LR
    subgraph Inspection["Introspection (tools/generate_api_docs.py)"]
        ITER["iter_objects()"]
        FILT["Type/Subclass Filters"]
    end

    subgraph Template["Output (doc/user_guide/api.rst)"]
        API_FILE["api.rst"]
    end

    ALTAIR_MOD["altair Module"] --> ITER
    ITER --> FILT
    FILT -->|"format()"| API_FILE
```
Sources: [tools/generate_api_docs.py:132-151](), [tools/generate_api_docs.py:203-219](), [doc/user_guide/api.rst:1-350]()

## Vega Expression Documentation

The `alt.expr` module documentation and implementation are unique because they are parsed directly from the official Vega documentation.

The tool `tools/vega_expr.py` performs the following:
1.  Fetches or reads the Vega Expressions markdown documentation [tools/vega_expr.py:46-49]().
2.  Uses `mistune` to parse the markdown into an Abstract Syntax Tree (AST) [tools/markup.py:161-176]().
3.  Extracts function definitions and constants (e.g., `NaN`, `PI`) [tools/vega_expr.py:123-167]().
4.  Generates the `altair/expr/__init__.py` file with full docstrings and Python-compatible signatures [tools/vega_expr.py:220-240]().

Sources: [tools/vega_expr.py:1-6](), [altair/expr/__init__.py:1-74](), [tools/markup.py:107-116]()

## Sphinx Extensions

Altair uses specialized extensions to handle the unique requirements of a visualization library.

### The `altair-plot` Extension
Configured in `doc/conf.py`, the `sphinxext_altair.altairplot` extension allows embedding live Vega-Lite charts directly in the documentation. Configuration options like `altair_plot_links` determine if "Editor", "Source", or "Export" links appear below the charts [doc/conf.py:39](), [doc/conf.py:47]().

### The `code_ref` and `ThemeDirective`
The `sphinxext/code_ref.py` file provides a `ThemeDirective` that uses **PyScript** to allow users to preview Altair themes interactively in the browser.

**Theme Preview Logic**
*   **Class**: `ThemeDirective` [sphinxext/code_ref.py:169]().
*   **Functionality**: It generates a dropdown of available themes (e.g., "default", "carbon") and uses a PyScript block to re-render a chart when the selection changes [sphinxext/code_ref.py:194-211]().
*   **Integration**: It uses `extract_func_def_embed` to pull Python code from the codebase and inject it into the HTML for PyScript execution [sphinxext/code_ref.py:212-214]().

Sources: [sphinxext/code_ref.py:1-13](), [sphinxext/code_ref.py:156-166](), [sphinxext/code_ref.py:189-215]()

## Styling and Assets

The visual presentation of the documentation is controlled via a combination of the `pydata_sphinx_theme` and custom CSS files defined in `doc/conf.py`.

| File Path | Purpose |
| :--- | :--- |
| `doc/_static/altair-gallery.css` | Controls the layout of the example gallery, including hover effects and responsive grid calculations [doc/_static/altair-gallery.css:108-148](). |
| `doc/_static/custom.css` | General styling overrides for the Sphinx site [doc/conf.py:199](). |
| `doc/_static/theme_overrides.css` | Specific overrides for the PyData theme [doc/conf.py:198](). |

Sources: [doc/conf.py:136](), [doc/conf.py:191](), [doc/_static/altair-gallery.css:1-6]()

## Release Notes
Release notes are no longer maintained within the RST files of the repository. The file `doc/releases/changes.rst` is an orphan page that redirects users to the GitHub Releases page [doc/releases/changes.rst:1-7]().

Sources: [doc/releases/changes.rst:1-7]()

---

# Page: Theming System

# Theming System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [altair/__init__.py](altair/__init__.py)
- [doc/conf.py](doc/conf.py)
- [doc/releases/changes.rst](doc/releases/changes.rst)
- [doc/user_guide/api.rst](doc/user_guide/api.rst)
- [doc/user_guide/compound_charts.rst](doc/user_guide/compound_charts.rst)
- [doc/user_guide/configuration.rst](doc/user_guide/configuration.rst)
- [doc/user_guide/customization.rst](doc/user_guide/customization.rst)
- [doc/user_guide/internals.rst](doc/user_guide/internals.rst)
- [tools/generate_api_docs.py](tools/generate_api_docs.py)

</details>



The Altair theming system provides a mechanism for applying consistent styling across multiple charts within a Python session. Unlike individual chart customization methods which apply to a single chart, themes set global defaults that affect all subsequently created charts. This system is built upon a plugin registry that allows users to define, register, and enable collections of Vega-Lite configurations.

## Theme Registry Architecture

Altair maintains a theme registry that stores theme definitions and manages which theme is currently active. Each theme is implemented as a function that returns a configuration dictionary containing styling properties.

### Theme System Architecture

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User wants 'Dark Mode'"]
        Style["Consistent Font & Colors"]
    end

    subgraph "Code Entity Space"
        Registry["altair.theme.PluginRegistry"]
        ActiveTheme["altair.theme.active"]
        ThemeFunc["Theme Function (e.g., 'default')"]
        ChartObj["altair.Chart"]
        Config["altair.Config"]
    end

    User -->|"alt.theme.enable('theme_name')"| ActiveTheme
    Style -->|"returns Dict"| ThemeFunc
    ThemeFunc -->|"registered via"| Registry
    ActiveTheme -->|"retrieves from"| Registry
    ChartObj -->|"to_dict() merges"| Config
    ActiveTheme -.->|"provides defaults for"| Config
```

Sources: [doc/user_guide/customization.rst:38-48](), [doc/user_guide/internals.rst:110-120](), [tools/generate_api_docs.py:180-185]()

## Using Themes

Altair provides a set of built-in themes and a standard API for managing them via the `altair.theme` module.

### Core Theme API
The following functions in `altair.theme` manage the global state:

| Function | Purpose |
| :--- | :--- |
| `enable(name)` | Sets the active theme by name. |
| `register(name, func)` | Adds a new theme function to the registry. |
| `unregister(name)` | Removes a theme from the registry. |
| `get()` | Returns the currently active theme function. |
| `names()` | Returns a list of all registered theme names. |

Sources: [doc/user_guide/api.rst:174-190](), [tools/generate_api_docs.py:180-185]()

### Enabling a Theme
By default, Altair uses the `'default'` theme, which provides standard sizing for the chart view.

```python
import altair as alt

# Enable the opaque theme (white background)
alt.theme.enable('opaque')

# Check active theme
current = alt.theme.active  
```

Sources: [doc/user_guide/customization.rst:41-48](), [doc/user_guide/configuration.rst:7-12]()

## Creating Custom Themes

Custom themes are defined as Python functions that return a dictionary compliant with the `altair.Config` schema.

### Data Flow for Theme Application

```mermaid
sequenceDiagram
    participant U as User Code
    participant R as altair.theme
    participant C as altair.Chart
    participant V as Vega-Lite Spec

    U->>R: register("my_theme", my_func)
    U->>R: enable("my_theme")
    U->>C: Chart(data).mark_point().encode(...)
    Note over C: Chart object created
    U->>C: to_dict()
    C->>R: get_active_config()
    R-->>C: { "config": { ... } }
    C->>V: Final JSON with Theme merged
```

Sources: [doc/user_guide/internals.rst:21-45](), [doc/user_guide/configuration.rst:35-41]()

### Theme Implementation Example
A theme function typically returns a dictionary containing a `"config"` key. This key maps to an `alt.Config` object or equivalent dictionary.

```python
def my_custom_theme():
    return {
        "config": {
            "view": {"continuousWidth": 400, "continuousHeight": 400},
            "mark": {"color": "steelblue"},
            "axis": {"labelFontSize": 12, "titleFontSize": 14}
        }
    }

alt.theme.register("my_theme", my_custom_theme)
alt.theme.enable("my_theme")
```

Sources: [doc/user_guide/configuration.rst:35-41](), [doc/user_guide/configuration.rst:172-180]()

## Configuration Hierarchy and Precedence

Themes provide the "Global Config," which is the lowest level of the styling hierarchy. Specific chart methods can override these defaults.

| Level | Method | Precedence |
| :--- | :--- | :--- |
| **Encoding** | `.encode(color=alt.value('red'))` | 1 (Highest) |
| **Local Config** | `.mark_point(color='red')` | 2 |
| **Global Config** | `.configure_mark(color='red')` | 3 |
| **Theme** | `alt.theme.enable('theme_with_red')` | 4 (Lowest) |

Settings in a theme are effectively treated as a base `alt.Config` object that is merged into the chart's specification during the `to_dict()` or `to_json()` call.

Sources: [doc/user_guide/customization.rst:110-121](), [doc/user_guide/configuration.rst:7-12]()

## Themeable Components

The following table lists core configuration areas available for theming, mapped to their Altair classes:

| Configuration Area | Method / Class | Source |
| :--- | :--- | :--- |
| **General Chart** | `alt.Config` | [doc/user_guide/configuration.rst:40]() |
| **Axes** | `alt.AxisConfig` | [doc/user_guide/configuration.rst:87]() |
| **Marks** | `alt.MarkConfig` | [doc/user_guide/configuration.rst:204]() |
| **Legends** | `alt.LegendConfig` | [doc/user_guide/configuration.rst:165]() |
| **Headers** | `alt.HeaderConfig` | [doc/user_guide/configuration.rst:131]() |
| **Scales** | `alt.ScaleConfig` | [doc/user_guide/configuration.rst:220]() |
| **Titles** | `alt.TitleConfig` | [doc/user_guide/api.rst:254]() |

Sources: [doc/user_guide/configuration.rst:14-27](), [doc/user_guide/api.rst:191-260]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [NOTES_FOR_MAINTAINERS.md](NOTES_FOR_MAINTAINERS.md)
- [README.md](README.md)
- [RELEASING.md](RELEASING.md)
- [altair/__init__.py](altair/__init__.py)
- [altair/_magics.py](altair/_magics.py)
- [altair/expr/consts.py](altair/expr/consts.py)
- [altair/expr/core.py](altair/expr/core.py)
- [altair/expr/funcs.py](altair/expr/funcs.py)
- [altair/utils/__init__.py](altair/utils/__init__.py)
- [altair/utils/_transformed_data.py](altair/utils/_transformed_data.py)
- [altair/utils/_vegafusion_data.py](altair/utils/_vegafusion_data.py)
- [altair/utils/core.py](altair/utils/core.py)
- [altair/utils/data.py](altair/utils/data.py)
- [altair/utils/schemapi.py](altair/utils/schemapi.py)
- [altair/vegalite/data.py](altair/vegalite/data.py)
- [doc/conf.py](doc/conf.py)
- [doc/getting_started/installation.rst](doc/getting_started/installation.rst)
- [doc/releases/changes.rst](doc/releases/changes.rst)
- [doc/user_guide/api.rst](doc/user_guide/api.rst)
- [images/cars.png](images/cars.png)
- [images/cars_scatter_bar.gif](images/cars_scatter_bar.gif)
- [pyproject.toml](pyproject.toml)
- [tests/expr/test_expr.py](tests/expr/test_expr.py)
- [tests/test_toplevel.py](tests/test_toplevel.py)
- [tests/utils/test_data.py](tests/utils/test_data.py)
- [tests/utils/test_schemapi.py](tests/utils/test_schemapi.py)
- [tools/__init__.py](tools/__init__.py)
- [tools/generate_api_docs.py](tools/generate_api_docs.py)
- [tools/generate_schema_wrapper.py](tools/generate_schema_wrapper.py)
- [tools/schemapi/codegen.py](tools/schemapi/codegen.py)
- [tools/schemapi/schemapi.py](tools/schemapi/schemapi.py)
- [tools/schemapi/utils.py](tools/schemapi/utils.py)
- [tools/update_init_file.py](tools/update_init_file.py)
- [uv.lock](uv.lock)

</details>



This glossary defines codebase-specific terms, jargon, and architectural concepts used within the Vega-Altair repository. It is intended to help onboarding engineers navigate the relationship between Python-side abstractions and the underlying Vega-Lite specification.

## Core Concepts

### Vega-Lite
The underlying JSON specification that Altair targets. Altair acts as a Python "wrapper" or "compiler" that produces Vega-Lite JSON [pyproject.toml:34-35]().

### SchemaBase
The fundamental base class for almost every object in Altair. It provides the logic for converting Python objects into JSON dictionaries and validating them against the Vega-Lite schema [altair/utils/schemapi.py:31-31]().

### Shorthand
A string-based syntax used in Altair to quickly define a field, its data type, and an aggregate. For example, `count(Horsepower):Q`.
*   **Implementation**: Parsed by `parse_shorthand` within `FieldChannelMixin` [tools/generate_schema_wrapper.py:137-142]().
*   **Keys**: Supports `field`, `aggregate`, `type`, and `timeUnit` [altair/utils/core.py:223-225]().

### Undefined
A unique sentinel object used to distinguish between a parameter being explicitly set to `None` versus not being provided at all. This is crucial for maintaining a clean JSON output where only specified keys are present [altair/utils/core.py:31-31]().

---

## Vega Ecosystem Terminology

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **Mark** | The visual primitive used to represent data (e.g., bar, line, point, area). | `AnyMark` [altair/__init__.py:17-17]() |
| **Encoding** | Mapping between data fields and visual properties of marks (e.g., x-position, color). | `Encoding` [altair/__init__.py:144-144]() |
| **Channel** | A specific visual property that can be encoded (e.g., `X`, `Y`, `Color`, `Size`). | `FieldChannelMixin` [tools/generate_schema_wrapper.py:107-107]() |
| **Transform** | Data manipulations performed within the visualization engine (e.g., `filter`, `calculate`, `aggregate`). | `FilterTransform` [altair/__init__.py:199-199]() |
| **Parameter** | Variables that can drive interactive behaviors or dynamic values. | `add_params` [README.md:61-63]() |

---

## Internal Architecture

### Schema API System
The logic located in `altair/utils/schemapi.py` handles the heavy lifting of mapping Python class attributes to JSON schema properties.

**Data Flow: From Python Class to JSON**
The following diagram illustrates how a `Chart` object is serialized into the final Vega-Lite specification.

Title: Serialization Flow
```mermaid
graph TD
    User["User Code"] -- "alt.Chart(data).mark_point()" --> ChartObj["Chart Instance"]
    ChartObj -- "calls .to_dict()" --> SchemaBase["SchemaBase.to_dict"]
    SchemaBase -- "validates if DEBUG_MODE" --> Validator["validate_jsonschema"]
    Validator -- "uses" --> Registry["referencing.Registry"]
    SchemaBase -- "recursively processes" --> AttributeMap["_kwds dictionary"]
    AttributeMap -- "final output" --> JSON["Vega-Lite JSON Spec"]

    subgraph "Code Entities"
        SchemaBase["altair.utils.schemapi.SchemaBase"]
        Validator["altair.utils.schemapi.validate_jsonschema"]
        Registry["referencing.Registry"]
    end
```
Sources: [altair/utils/schemapi.py:124-160](), [altair/utils/schemapi.py:190-195](), [tools/generate_schema_wrapper.py:109-114]()

### Data Transformer Registry
A plugin system that determines how Python data structures (Pandas, Polars, etc.) are converted into a format Vega-Lite understands.

*   **Registry**: `DataTransformerRegistry` [altair/utils/data.py:94-94]().
*   **Default Behavior**: Often converts DataFrames to inline JSON values or links to a URL.
*   **Large Datasets**: If data exceeds `max_rows` (default 5000), a `MaxRowsError` is raised to prevent browser performance issues [altair/utils/data.py:107-112]().

Title: Data Transformation Mapping
```mermaid
graph LR
    Input["Python Data (Pandas/Polars)"] --> DT["DataTransformerRegistry"]
    DT --> Consolidate["consolidate_datasets"]
    Consolidate --> Output["VegaLiteDataDict"]

    subgraph "Code Implementation"
        DT["altair.utils.data.DataTransformerRegistry"]
        Output["altair.utils.data.VegaLiteDataDict"]
    end
```
Sources: [altair/utils/data.py:57-64](), [altair/utils/data.py:94-103]()

---

## Technical Jargon & Abbreviations

*   **VL**: Abbreviation for **Vega-Lite**.
*   **VLC**: Refers to `vl-convert`, a tool used for converting Vega-Lite specs to SVG/PNG or older Vega versions [tools/generate_schema_wrapper.py:23-23]().
*   **Narwhals**: A lightweight compatibility layer used by Altair to support multiple DataFrame libraries (Pandas, Polars, PyArrow) without direct dependencies [pyproject.toml:24-24](), [altair/utils/core.py:27-27]().
*   **Mixin**: Classes like `FieldChannelMixin` or `ValueChannelMixin` that provide shared functionality to generated schema classes [tools/generate_schema_wrapper.py:107-174]().
*   **Typecode**: One-letter abbreviations for data types used in shorthands: `Q` (quantitative), `N` (nominal), `O` (ordinal), `T` (temporal), `G` (geojson) [altair/utils/core.py:71-77]().

---

## Build and Generation Terms

### Wrapper Generation
The process of reading the `vega-lite-schema.json` and programmatically creating the Python classes found in `altair/vegalite/v6/schema/`.
*   **Tool**: `tools/generate_schema_wrapper.py` [tools/generate_schema_wrapper.py:1-1]().
*   **Template**: Uses `HEADER_COMMENT` to mark files that should not be edited manually [tools/generate_schema_wrapper.py:57-60]().

### Debug Mode
A global setting in `schemapi.py`. When `DEBUG_MODE` is `True`, Altair validates every object against the JSON schema at instantiation time, providing immediate feedback but slower performance [altair/utils/schemapi.py:78-78]().

Sources: [altair/utils/schemapi.py:73-85](), [tools/generate_schema_wrapper.py:1-20](), [altair/utils/core.py:71-80]()