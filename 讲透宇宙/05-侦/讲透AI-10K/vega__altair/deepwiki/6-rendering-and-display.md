<!-- source: DeepWiki mcp.deepwiki.com · repo vega/altair · page 6 Rendering and Display · fetched 2026-11-19 -->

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

