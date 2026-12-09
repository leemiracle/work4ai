<!-- source: DeepWiki mcp.deepwiki.com · repo apple/embedding-atlas · page 2 User Guides · fetched 2026-11-28 -->

# User Guides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CITATION.cff](CITATION.cff)
- [README.md](README.md)
- [packages/backend/embedding_atlas/cli.py](packages/backend/embedding_atlas/cli.py)
- [packages/backend/embedding_atlas/projection.py](packages/backend/embedding_atlas/projection.py)
- [packages/backend/examples/notebook.ipynb](packages/backend/examples/notebook.ipynb)
- [packages/docs/develop.md](packages/docs/develop.md)
- [packages/docs/index.md](packages/docs/index.md)
- [packages/docs/overview.md](packages/docs/overview.md)

</details>



This document provides comprehensive guides for using embedding-atlas across different environments and integration patterns. It covers installation, basic usage, and workflows for the Python CLI tool, Jupyter widgets, Streamlit components, and JavaScript packages.

For detailed system architecture information, see [System Architecture](#3). For component-specific technical documentation, see [Component System](#4). For API reference materials, see [API Reference](#6).

## Overview

Embedding Atlas provides multiple interfaces for visualizing large-scale embeddings, each designed for different use cases and environments:

| Interface | Package | Primary Use Case | Target Environment |
|-----------|---------|------------------|-------------------|
| Command Line Tool | `embedding-atlas` (PyPI) | Data exploration and analysis | Terminal, shell scripts |
| Jupyter Widget | `embedding-atlas` (PyPI) | Interactive notebook analysis | Jupyter Lab/Notebook |
| Streamlit Component | `embedding-atlas` (PyPI) | Web application integration | Streamlit apps |
| JavaScript Components | `embedding-atlas` (npm) | Custom web applications | React, Svelte, vanilla JS |

## Installation Patterns

### Python Package Installation

The Python package provides all server-side functionality including the CLI, Jupyter widget, and Streamlit component:

```bash
pip install embedding-atlas
```

This installs the `embedding_atlas` Python package with the following key modules:
- `embedding_atlas.cli` - Command line interface
- `embedding_atlas.widget` - Jupyter widget implementation  
- `embedding_atlas.streamlit` - Streamlit component integration

### JavaScript Package Installation

The npm package provides client-side components for web applications:

```bash
npm install embedding-atlas
```

This provides framework-specific exports:
- `embedding-atlas` - Core components
- `embedding-atlas/react` - React component wrappers
- `embedding-atlas/svelte` - Svelte component exports

Sources: [README.md:34-65](), [packages/docs/overview.md:7-21]()

## Usage Pattern Overview

### Data Processing and Visualization Workflow

```mermaid
graph TD
    INPUT["Data Input"] --> CLI_CHECK{"Using CLI?"}
    
    CLI_CHECK -->|Yes| CLI_PROCESS["embedding-atlas CLI"]
    CLI_CHECK -->|No| WIDGET_CHECK{"Using Widget?"}
    
    WIDGET_CHECK -->|Yes| JUPYTER["EmbeddingAtlasWidget"]
    WIDGET_CHECK -->|No| STREAMLIT_CHECK{"Using Streamlit?"}
    
    STREAMLIT_CHECK -->|Yes| STREAMLIT_COMP["streamlit_embedding_atlas"]
    STREAMLIT_CHECK -->|No| JS_COMP["JavaScript Components"]
    
    CLI_PROCESS --> BACKEND_SERVER["FastAPI Server"]
    JUPYTER --> BACKEND_SERVER
    STREAMLIT_COMP --> BACKEND_SERVER
    
    BACKEND_SERVER --> DUCKDB["DuckDB Storage"]
    BACKEND_SERVER --> STATIC_FILES["Static Asset Serving"]
    
    JS_COMP --> DIRECT_RENDER["Direct Browser Rendering"]
    STATIC_FILES --> BROWSER_RENDER["Browser Visualization"]
    DIRECT_RENDER --> BROWSER_RENDER
    
    BROWSER_RENDER --> WEBGPU["WebGPU Renderer"]
    BROWSER_RENDER --> MOSAIC["Mosaic Data Queries"]
    
    WEBGPU --> UMAP_WASM["umap-wasm"]
    WEBGPU --> DENSITY_WASM["density-clustering"]
```

Sources: [README.md:34-65](), System architecture diagrams

### Code Entity Integration Map

```mermaid
graph TB
    subgraph "Python Backend Entities"
        CLI_MAIN["cli.main()"]
        WIDGET_CLASS["EmbeddingAtlasWidget"]
        STREAMLIT_FUNC["streamlit_embedding_atlas()"]
        SERVER_APP["app: FastAPI"]
    end
    
    subgraph "JavaScript Component Entities"
        EMBEDDING_ATLAS["EmbeddingAtlas.svelte"]
        EMBEDDING_VIEW["EmbeddingView.svelte"] 
        TABLE_COMP["Table.svelte"]
        REACT_WRAPPER["ReactWrapper.tsx"]
    end
    
    subgraph "WebAssembly Entities"
        UMAP_CREATE["createUMAP()"]
        FIND_CLUSTERS["findClusters()"]
        KNN_CREATE["createKNN()"]
    end
    
    subgraph "Data Processing Entities"
        DUCKDB_CONN["DuckDBConnection"]
        MOSAIC_CLIENT["MosaicClient"]
        PARQUET_LOADER["loadParquet()"]
    end
    
    CLI_MAIN --> SERVER_APP
    WIDGET_CLASS --> SERVER_APP  
    STREAMLIT_FUNC --> SERVER_APP
    
    SERVER_APP --> DUCKDB_CONN
    SERVER_APP --> PARQUET_LOADER
    
    EMBEDDING_ATLAS --> EMBEDDING_VIEW
    EMBEDDING_ATLAS --> TABLE_COMP
    REACT_WRAPPER --> EMBEDDING_ATLAS
    
    EMBEDDING_VIEW --> UMAP_CREATE
    EMBEDDING_VIEW --> FIND_CLUSTERS
    EMBEDDING_VIEW --> KNN_CREATE
    
    EMBEDDING_VIEW --> MOSAIC_CLIENT
    TABLE_COMP --> MOSAIC_CLIENT
    MOSAIC_CLIENT --> DUCKDB_CONN
```

Sources: [packages/docs/develop.md:8-27](), [README.md:105-124]()

## Choosing the Right Approach

### Decision Matrix

| Requirement | CLI Tool | Jupyter Widget | Streamlit | JavaScript |
|-------------|----------|----------------|-----------|------------|
| Quick data exploration | ✅ Best | ✅ Good | ❌ | ❌ |
| Notebook integration | ❌ | ✅ Best | ❌ | ❌ |
| Web app deployment | ❌ | ❌ | ✅ Best | ✅ Good |
| Custom UI integration | ❌ | ❌ | ❌ | ✅ Best |
| Server-side embedding computation | ✅ | ✅ | ✅ | ❌ |
| Offline operation | ✅ | ✅ | ❌ | ✅ |

### Common Workflows

**Data Scientists**: Start with CLI tool for initial exploration, then use Jupyter widget for detailed analysis.

**Application Developers**: Use JavaScript components for custom applications, or Streamlit component for rapid prototyping.

**Researchers**: Use CLI tool for batch processing, Jupyter widget for interactive analysis and publication.

## Next Steps

- **Command Line Usage**: See [Command Line Tool](#2.1) for complete CLI documentation
- **Jupyter Integration**: See [Jupyter Widget](#2.2) for notebook-specific features  
- **Streamlit Apps**: See [Streamlit Component](#2.3) for web app integration
- **Custom Applications**: See [JavaScript Package](#2.4) for component usage and API reference

Sources: [README.md:32-67](), [packages/docs/overview.md:9-21]()

---

