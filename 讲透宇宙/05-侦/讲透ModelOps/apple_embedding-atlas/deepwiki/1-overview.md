<!-- source: DeepWiki mcp.deepwiki.com · repo apple/embedding-atlas · page 1 Overview · fetched 2026-11-28 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CITATION.cff](CITATION.cff)
- [README.md](README.md)
- [package-lock.json](package-lock.json)
- [packages/docs/develop.md](packages/docs/develop.md)
- [packages/docs/index.md](packages/docs/index.md)
- [packages/docs/overview.md](packages/docs/overview.md)
- [packages/embedding-atlas/package.json](packages/embedding-atlas/package.json)

</details>



This document introduces Embedding Atlas, its architecture, and distribution strategy. For detailed information about specific deployment modes, see [User Guides](#2). For technical architecture details, see [System Architecture](#3). For development setup, see [Development](#5).

## What is Embedding Atlas

Embedding Atlas is an interactive visualization system for large-scale embeddings. It enables users to visualize, cross-filter, and search embeddings and associated metadata, handling datasets with up to millions of points through GPU-accelerated rendering.

The system provides a complete workflow from data ingestion to interactive visualization, supporting both server-side and client-side computation. Users can compute embeddings using machine learning models (via `sentence-transformers` or LiteLLM), generate 2D projections using UMAP, and explore the results through an interactive web interface.

**Sources:** [README.md:1-10](), [packages/docs/overview.md:1-3](), [packages/embedding-atlas/package.json:6-9]()

## Core Features

Embedding Atlas provides the following capabilities:

| Feature | Description | Implementation |
|---------|-------------|----------------|
| **Automatic Clustering & Labeling** | Density-based clustering with hierarchical labels | `@embedding-atlas/density-clustering` (Rust → WASM) |
| **Kernel Density Estimation** | GPU-accelerated KDE with Deriche IIR filter | WebGPU/WebGL2 shaders in `@embedding-atlas/component` |
| **Order-Independent Transparency** | Clear rendering of overlapping points | Custom GPU rendering pipeline |
| **Real-Time Search** | Nearest neighbor search and similarity queries | DuckDB vector operations |
| **WebGPU Rendering** | High-performance visualization with WebGL2 fallback | `@embedding-atlas/component` renderer |
| **Multi-Coordinated Views** | Cross-filtering across metadata columns | Mosaic framework integration |

**Sources:** [README.md:11-30](), [packages/docs/index.md:26-49]()

## Dual-Distribution Strategy

Embedding Atlas follows a dual-distribution strategy, publishing both Python and JavaScript packages from a single monorepo. This enables users to choose their preferred integration method while maintaining consistent functionality.

```mermaid
graph TB
    subgraph "Monorepo [@embedding-atlas/workspace]"
        subgraph "Frontend Packages"
            Component["@embedding-atlas/component<br/>Core visualization"]
            Viewer["@embedding-atlas/viewer<br/>Application & charts"]
            Table["@embedding-atlas/table<br/>Table component"]
            UmapWasm["@embedding-atlas/umap-wasm<br/>C++ UMAP"]
            Density["@embedding-atlas/density-clustering<br/>Rust clustering"]
            Utils["@embedding-atlas/utils<br/>Utilities"]
        end
        
        subgraph "Backend Package"
            Backend["embedding_atlas<br/>Python module"]
            CLI["cli.py<br/>Command-line tool"]
            Server["server.py<br/>FastAPI server"]
            Widget["widget.py<br/>Jupyter widget"]
            Projection["projection.py<br/>ML algorithms"]
            Streamlit["streamlit.py<br/>Streamlit component"]
        end
        
        MainPkg["embedding-atlas<br/>Main npm package"]
    end
    
    subgraph "Distribution Channels"
        NPM["npmjs.com<br/>embedding-atlas"]
        PyPI["pypi.org<br/>embedding-atlas"]
    end
    
    Component --> MainPkg
    Viewer --> MainPkg
    Table --> MainPkg
    UmapWasm --> MainPkg
    Density --> MainPkg
    Utils --> MainPkg
    
    MainPkg --> NPM
    Backend --> PyPI
    
    CLI -.part of.-> Backend
    Server -.part of.-> Backend
    Widget -.part of.-> Backend
    Projection -.part of.-> Backend
    Streamlit -.part of.-> Backend
```

**Distribution Strategy Diagram: Monorepo packages published to npm and PyPI**

**Sources:** [package-lock.json:1-27](), [packages/docs/overview.md:7-14]()

### Python Package (`embedding-atlas`)

The Python package provides three primary deployment modes:

**Command-Line Interface** ([packages/backend/src/embedding_atlas/cli.py]()):
```bash
pip install embedding-atlas
embedding-atlas <your-dataset.parquet>
```

**Jupyter Widget** ([packages/backend/src/embedding_atlas/widget.py]()):
```python
from embedding_atlas.widget import EmbeddingAtlasWidget
EmbeddingAtlasWidget(df)
```

**Streamlit Component** ([packages/backend/src/embedding_atlas/streamlit.py]()):
```python
from embedding_atlas.streamlit import embedding_atlas
embedding_atlas(df)
```

The Python package handles:
- Data loading from Parquet, CSV, JSON, and Hugging Face datasets
- Embedding generation using `sentence-transformers` or LiteLLM API
- UMAP projection computation with caching
- FastAPI server for client-server deployments
- DuckDB integration for data queries

**Sources:** [README.md:40-55](), [packages/docs/overview.md:9-13](), [packages/docs/develop.md:21-23]()

### JavaScript Package (`embedding-atlas`)

The npm package exposes UI components for integration into web applications. It provides framework-specific exports for vanilla JavaScript, React, and Svelte.

**Package Exports** ([packages/embedding-atlas/package.json:45-59]()):
```typescript
// Vanilla JavaScript / TypeScript
import { EmbeddingAtlas, EmbeddingView, Table } from "embedding-atlas";

// React
import { EmbeddingAtlas, EmbeddingView, Table } from "embedding-atlas/react";

// Svelte
import { EmbeddingAtlas, EmbeddingView, Table } from "embedding-atlas/svelte";
```

The npm package includes:
- `EmbeddingView`: Core 2D embedding visualization component
- `EmbeddingAtlas`: Full application with multi-coordinated views
- `Table`: Data table with sorting and filtering
- WASM modules for client-side UMAP and clustering

**Sources:** [README.md:57-71](), [packages/embedding-atlas/package.json:45-59](), [packages/docs/overview.md:16-21]()

## Package Structure

The monorepo contains the following packages organized by functionality:

```mermaid
graph LR
    subgraph "Core Visualization"
        Component["@embedding-atlas/component"]
        Viewer["@embedding-atlas/viewer"]
        Table["@embedding-atlas/table"]
    end
    
    subgraph "WASM Algorithms"
        UmapWasm["@embedding-atlas/umap-wasm<br/>(C++ via Emscripten)"]
        Density["@embedding-atlas/density-clustering<br/>(Rust via wasm-pack)"]
    end
    
    subgraph "Infrastructure"
        Utils["@embedding-atlas/utils"]
    end
    
    subgraph "Published Package"
        Main["embedding-atlas<br/>(npm)"]
    end
    
    subgraph "Backend"
        Backend["embedding-atlas<br/>(PyPI)"]
    end
    
    subgraph "Documentation"
        Docs["@embedding-atlas/docs<br/>(VitePress)"]
    end
    
    Viewer --> Component
    Component --> Utils
    Viewer --> Table
    Main --> Component
    Main --> Viewer
    Main --> Table
    Main --> UmapWasm
    Main --> Density
    Backend --> Main
```

**Package Dependency Graph**

**Package Details:**

| Package | Purpose | Technology |
|---------|---------|------------|
| `component` | Core `EmbeddingView` and `EmbeddingViewMosaic` components | TypeScript, Svelte |
| `viewer` | Full application with dashboard layout and chart system | TypeScript, Svelte |
| `table` | Data table component with sorting/filtering | TypeScript, Svelte |
| `umap-wasm` | Client-side UMAP projection | C++ (umappp) → WebAssembly |
| `density-clustering` | Client-side density clustering | Rust → WebAssembly |
| `utils` | Shared utilities | TypeScript |
| `embedding-atlas` | Main published npm package | TypeScript (aggregator) |
| `backend` | Python CLI, server, and widgets | Python |
| `docs` | Documentation website | VitePress, Markdown |

**Sources:** [README.md:107-130](), [packages/docs/develop.md:5-27](), [package-lock.json:8-19]()

## Usage Modes

Embedding Atlas supports multiple integration patterns, each optimized for different use cases and user workflows:

```mermaid
graph TB
    subgraph "Entry Points"
        CLI["Command Line<br/>embedding-atlas CLI"]
        Jupyter["Jupyter Notebook<br/>EmbeddingAtlasWidget"]
        StreamlitApp["Streamlit App<br/>embedding_atlas()"]
        ReactApp["React App<br/>import from 'embedding-atlas/react'"]
        SvelteApp["Svelte App<br/>import from 'embedding-atlas/svelte'"]
        VanillaJS["Vanilla JS<br/>import from 'embedding-atlas'"]
    end
    
    subgraph "Backend Processing"
        PythonBackend["embedding_atlas.projection<br/>compute_embeddings()<br/>compute_projection()"]
        Cache["File System Cache<br/>SHA-256 keyed"]
    end
    
    subgraph "Data Layer"
        DuckDBServer["DuckDB<br/>(Python server)"]
        DuckDBWASM["DuckDB WASM<br/>(Browser)"]
    end
    
    subgraph "Visualization Core"
        EmbeddingView["EmbeddingView<br/>@embedding-atlas/component"]
        Renderer["WebGPU/WebGL2 Renderer"]
    end
    
    CLI --> PythonBackend
    Jupyter --> PythonBackend
    StreamlitApp --> PythonBackend
    
    PythonBackend --> Cache
    Cache --> DuckDBServer
    
    ReactApp --> EmbeddingView
    SvelteApp --> EmbeddingView
    VanillaJS --> EmbeddingView
    
    DuckDBServer --> EmbeddingView
    DuckDBWASM --> EmbeddingView
    
    EmbeddingView --> Renderer
```

**Usage Mode Architecture: Entry points to visualization pipeline**

### Python-Based Workflows

**CLI Mode** ([packages/backend/src/embedding_atlas/cli.py]()):
- Launches local FastAPI server
- Computes embeddings and projections
- Opens browser to visualization interface
- Suitable for: Quick exploration, ad-hoc analysis

**Jupyter Widget** ([packages/backend/src/embedding_atlas/widget.py]()):
- Embeds visualization in notebook cell
- Bidirectional communication via Jupyter Comm
- Returns selected data to Python
- Suitable for: Interactive data science workflows

**Streamlit Integration** ([packages/backend/src/embedding_atlas/streamlit.py]()):
- Streamlit component wrapper
- Integrated with Streamlit's data flow
- Suitable for: Data apps, dashboards

### JavaScript-Based Integrations

**React/Svelte/Vanilla** ([packages/embedding-atlas/package.json:45-59]()):
- Direct component import
- Full control over data pipeline
- Optional server-backed or fully client-side
- Suitable for: Custom web applications, embedded visualizations

**Sources:** [README.md:40-71](), [packages/docs/overview.md:9-21]()

## Data Processing Pipeline

Embedding Atlas supports both server-side and client-side data processing:

```mermaid
graph LR
    subgraph "Input"
        Data["Data Sources<br/>Parquet, CSV, JSON<br/>Hugging Face"]
    end
    
    subgraph "Server-Side Pipeline"
        Load["utils.load_data()<br/>packages/backend/utils.py"]
        Embed["projection.compute_embeddings()<br/>sentence-transformers or LiteLLM"]
        UMAP["projection.compute_projection()<br/>umap-learn"]
        CachePy["Cache<br/>.embedding-atlas-cache/"]
    end
    
    subgraph "Client-Side Pipeline"
        UMAPWasm["umapProject()<br/>@embedding-atlas/umap-wasm"]
        DensityWasm["computeDensityClustering()<br/>@embedding-atlas/density-clustering"]
    end
    
    subgraph "Query Layer"
        DuckDB["DuckDB<br/>(Python or WASM)"]
        Mosaic["Mosaic Coordinator<br/>@uwdata/mosaic-core"]
    end
    
    subgraph "Rendering"
        GPU["GPU Renderer<br/>WebGPU/WebGL2"]
    end
    
    Data --> Load
    Load --> Embed
    Embed --> UMAP
    UMAP --> CachePy
    CachePy --> DuckDB
    
    Data -.client-side.-> DuckDB
    DuckDB --> UMAPWasm
    DuckDB --> DensityWasm
    
    DuckDB --> Mosaic
    Mosaic --> GPU
```

**Data Processing Pipeline: Server-side and client-side paths**

**Server-Side:** The Python backend ([packages/backend/src/embedding_atlas/projection.py]()) handles embedding generation and projection computation with file-system caching.

**Client-Side:** WebAssembly modules enable browser-based computation for deployments without a backend server.

**Sources:** [packages/docs/develop.md:15-17](), Diagram 3 from system architecture

## Next Steps

- For getting started with Python or JavaScript, see [Quick Start](#1.2)
- For detailed deployment mode documentation, see [User Guides](#2)
- For architecture and implementation details, see [System Architecture](#3)
- For API documentation, see [API Reference](#6)

**Sources:** [packages/docs/overview.md:1-22]()

---

