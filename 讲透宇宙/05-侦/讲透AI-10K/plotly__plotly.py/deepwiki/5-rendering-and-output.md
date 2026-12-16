<!-- source: DeepWiki mcp.deepwiki.com · repo plotly/plotly.py · page 5 Rendering and Output · fetched 2026-11-19 -->

# Rendering and Output

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plotly/io/_base_renderers.py](plotly/io/_base_renderers.py)
- [plotly/io/_html.py](plotly/io/_html.py)
- [plotly/io/_renderers.py](plotly/io/_renderers.py)
- [plotly/offline/__init__.py](plotly/offline/__init__.py)
- [plotly/offline/offline.py](plotly/offline/offline.py)
- [tests/test_core/test_offline/test_offline.py](tests/test_core/test_offline/test_offline.py)
- [tests/test_io/test_html.py](tests/test_io/test_html.py)
- [tests/test_io/test_renderers.py](tests/test_io/test_renderers.py)

</details>



This document explains how figures are rendered and exported to various formats in the `plotly.py` library. It covers the rendering system architecture managed by `plotly.io`, output formats, and the mechanisms for displaying figures in different environments such as Jupyter notebooks, browsers, and static files.

For information about creating figures using the high-level Plotly Express API, see [High-Level API: Plotly Express](#3). For details on customizing figures with the low-level Graph Objects API, see [Low-Level API: Graph Objects](#4).

## Overview of the Rendering System

The `plotly.py` rendering system converts figure objects into visual representations. It uses a flexible architecture that supports multiple output formats and display contexts by transforming internal figure dictionaries into environment-specific bundles.

The rendering process involves:
1. Converting a figure object to a standardized dictionary format via `validate_coerce_fig_to_dict` [plotly/io/_renderers.py:29-29]().
2. Selecting an appropriate renderer from the `RenderersConfig` singleton [plotly/io/_renderers.py:65-75]().
3. Using the selected renderer to transform the figure dictionary into a MIME bundle or external output.

Sources: [plotly/io/_renderers.py:65-110](), [plotly/io/_base_renderers.py:24-60]()

## Renderer Architecture

The system is built around a hierarchy of renderer classes defined in `plotly.io._base_renderers`.

```mermaid
classDiagram
    class BaseRenderer {
        +activate()
    }
    
    class MimetypeRenderer {
        +to_mimebundle(fig_dict)
    }
    
    class ExternalRenderer {
        +render(fig_dict)
    }
    
    BaseRenderer <|-- MimetypeRenderer
    BaseRenderer <|-- ExternalRenderer
    
    MimetypeRenderer <|-- JsonRenderer
    MimetypeRenderer <|-- PlotlyRenderer
    MimetypeRenderer <|-- ImageRenderer
    MimetypeRenderer <|-- NotebookRenderer
    
    ImageRenderer <|-- PngRenderer
    ImageRenderer <|-- SvgRenderer
    ImageRenderer <|-- PdfRenderer
    
    ExternalRenderer <|-- BrowserRenderer
```

**Diagram: Renderer Class Hierarchy**

Sources: [plotly/io/_base_renderers.py:24-227](), [plotly/io/_base_renderers.py:608-622]()

### Key Renderer Types

1.  **`MimetypeRenderer`**: Produces a dictionary of MIME types and data (MIME bundle) for inline display in IPython/Jupyter [plotly/io/_base_renderers.py:52-60]().
    *   **`JsonRenderer`**: Outputs `application/json` for JupyterLab/VSCode [plotly/io/_base_renderers.py:61-71]().
    *   **`PlotlyRenderer`**: Outputs `application/vnd.plotly.v1+json` for specialized Plotly viewers [plotly/io/_base_renderers.py:75-95]().
    *   **`ImageRenderer`**: Base for static formats like `PngRenderer` (`image/png`) and `PdfRenderer` (`application/pdf`) [plotly/io/_base_renderers.py:99-139]().
2.  **`ExternalRenderer`**: Handles display outside the execution environment [plotly/io/_base_renderers.py:608-615]().
    *   **`BrowserRenderer`**: Opens a temporary HTML file in a web browser using the `webbrowser` module [plotly/io/_base_renderers.py:681-729]().

Sources: [plotly/io/_base_renderers.py:52-139](), [plotly/io/_base_renderers.py:608-729]()

## Renderer Configuration and Selection

The `RenderersConfig` class manages active renderers. It is accessible via `plotly.io.renderers`.

```mermaid
flowchart TD
    subgraph "Code Entity Space"
        RC["RenderersConfig (Singleton)"]
        DR["_default_renderers (List)"]
        AMB["_activate_pending_renderers()"]
    end

    subgraph "Natural Language Space"
        Show["pio.show(fig)"]
        Env["Environment Detection"]
    end

    Show --> Env
    Env --> RC
    RC --> DR
    DR --> AMB
    AMB --> Out["Visual Output"]
```

**Diagram: Renderer Selection Logic**

Sources: [plotly/io/_renderers.py:65-220](), [plotly/io/_renderers.py:483-577]()

### Setting the Default Renderer
Users can set `pio.renderers.default` to a string. Multiple renderers can be combined using the `+` operator (e.g., `'notebook+pdf'`) [plotly/io/_renderers.py:140-181]().

## Output Formats

### HTML Export
HTML is the primary interactive format. The `to_html` function in `plotly.io._html` handles serialization [plotly/io/_html.py:35-48]().
*   **`include_plotlyjs`**: Can be `True` (bundled), `'cdn'`, `'directory'`, or a specific path [plotly/io/_html.py:62-87]().
*   **SRI Support**: When using `'cdn'`, `plotly.py` generates Subresource Integrity (SRI) hashes using `_generate_sri_hash` [plotly/io/_html.py:14-20]().

### Static Image Export
Static export is handled by `to_image` and `write_image` [plotly/io/_base_renderers.py:9-10](). It supports `png`, `jpg`, `webp`, `svg`, and `pdf` [plotly/offline/offline.py:16-16](). These functions typically rely on the `kaleido` engine [plotly/io/_base_renderers.py:112-112]().

Sources: [plotly/io/_html.py:35-136](), [plotly/io/_base_renderers.py:99-139](), [plotly/offline/offline.py:16-16]()

## Offline Mode and Notebooks

The `plotly.offline` module provides tools for working without a Plotly server.
*   **`get_plotlyjs()`**: Returns the minified `plotly.js` source bundled with the package [plotly/offline/offline.py:42-87]().
*   **`init_notebook_mode()`**: Prepares the notebook environment to display figures [plotly/offline/offline.py:249-288]().
*   **`iplot()`**: Legacy function for inline notebook display, now largely superseded by the renderer system's automatic `_ipython_display_` integration [plotly/offline/offline.py:291-395]().

Sources: [plotly/offline/offline.py:42-87](), [plotly/offline/offline.py:249-395]()

## Detailed Child Pages
For more technical depth on specific sub-systems, refer to:

*   **[Renderers System](#5.1)** — Environment detection, custom renderer creation, and the `RenderersConfig` state.
*   **[Static Image Export](#5.2)** — Configuration for Kaleido, resolution scaling, and binary stream handling.
*   **[HTML Export](#5.3)** — Deep dive into `to_html`, MathJax integration, and plotly.js inclusion strategies.
*   **[Interactive Display in Notebooks](#5.4)** — JupyterLab extensions, `FigureWidget` synchronization, and MIME bundle specifications.

---

