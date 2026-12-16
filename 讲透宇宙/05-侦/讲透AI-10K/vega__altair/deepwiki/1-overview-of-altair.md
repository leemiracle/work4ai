<!-- source: DeepWiki mcp.deepwiki.com · repo vega/altair · page 1 Overview of Altair · fetched 2026-11-19 -->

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

