# Page: Overview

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

# Page: Package Structure

# Package Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [packages/backend/embedding_atlas/__init__.py](packages/backend/embedding_atlas/__init__.py)
- [packages/embedding-atlas/package.json](packages/embedding-atlas/package.json)
- [packages/viewer/src/assets/icons.ts](packages/viewer/src/assets/icons.ts)

</details>



This document provides a comprehensive overview of the monorepo structure and package organization within the embedding-atlas repository. It covers how the various packages are configured, their interdependencies, and how they work together to deliver both Python and JavaScript distributions.

For detailed information about the build system that orchestrates these packages, see [Build System and CI/CD](#5.1). For the monorepo's technical architecture, see [Monorepo Structure](#3.1).

## Workspace Configuration

The embedding-atlas repository is organized as a monorepo using npm workspaces, with the root configuration defining all packages and shared development tooling.

### Workspace Structure

```mermaid
graph TB
    root["Root Workspace<br/>(package.json)"]
    
    subgraph "Frontend Packages"
        component["@embedding-atlas/component<br/>packages/component"]
        viewer["@embedding-atlas/viewer<br/>packages/viewer"] 
        table["@embedding-atlas/table<br/>packages/table"]
        atlas["embedding-atlas<br/>packages/embedding-atlas"]
    end
    
    subgraph "Computational Packages"
        umap["@embedding-atlas/umap-wasm<br/>packages/umap-wasm"]
        density["@embedding-atlas/density-clustering<br/>packages/density-clustering"]
    end
    
    subgraph "Supporting Packages"
        examples["@embedding-atlas/examples<br/>packages/examples"]
        backend["@embedding-atlas/backend<br/>packages/backend"]
        docs["@embedding-atlas/docs<br/>packages/docs"]
    end
    
    root --> component
    root --> viewer
    root --> table
    root --> atlas
    root --> umap
    root --> density
    root --> examples
    root --> backend
    root --> docs
```

The workspace configuration is defined in the root `package.json` workspaces array, which includes nine distinct packages that serve different purposes in the overall system.

**Sources:** [package.json:3-13]()

### Package Dependencies

```mermaid
graph LR
    subgraph "Published Packages"
        atlas["embedding-atlas"]
        component["@embedding-atlas/component"]
        viewer["@embedding-atlas/viewer"]
        table["@embedding-atlas/table"]
        umap["@embedding-atlas/umap-wasm"]
        density["@embedding-atlas/density-clustering"]
    end
    
    subgraph "Development Packages"
        examples["@embedding-atlas/examples"]
        backend["@embedding-atlas/backend"]
        docs["@embedding-atlas/docs"]
    end
    
    atlas --> component
    atlas --> viewer
    atlas --> table
    atlas --> umap
    
    component --> umap
    component --> density
    
    examples --> atlas
    docs --> atlas
    
    viewer --> component
    viewer --> table
```

The main `embedding-atlas` package serves as the primary distribution point, aggregating functionality from the core component packages.

**Sources:** [packages/embedding-atlas/package.json:77-84]()

## Distribution Strategy

### Multi-Framework Exports

The main `embedding-atlas` package provides different entry points for various JavaScript frameworks and usage patterns:

| Export Path | Target Framework | TypeScript Support | Description |
|-------------|------------------|-------------------|-------------|
| `.` | Vanilla JS/React | ✓ | Main entry point with core functionality |
| `./react` | React | ✓ | React-specific components and hooks |
| `./svelte` | Svelte | ✓ | Svelte components and stores |

```mermaid
graph TD
    atlas["embedding-atlas"]
    
    subgraph "Export Paths"
        main[".<br/>dist/index.js<br/>dist/index.d.ts"]
        react["./react<br/>dist/react.js<br/>dist/react.d.ts"]  
        svelte["./svelte<br/>svelte/index.js<br/>svelte/index.d.ts"]
    end
    
    subgraph "Build Artifacts"
        dist["dist/<br/>Compiled TypeScript"]
        svelte_dir["svelte/<br/>Native Svelte Files"]
    end
    
    atlas --> main
    atlas --> react
    atlas --> svelte
    
    main --> dist
    react --> dist
    svelte --> svelte_dir
```

**Sources:** [packages/embedding-atlas/package.json:44-58]()

### Peer Dependencies

The package uses peer dependencies to avoid bundling large framework libraries:

```mermaid
graph TB
    atlas["embedding-atlas"]
    
    subgraph "Required Peer Dependencies"
        mosaic_core["@uwdata/mosaic-core>=0.15.0"]
        mosaic_spec["@uwdata/mosaic-spec>=0.15.0"] 
        mosaic_sql["@uwdata/mosaic-sql>=0.15.0"]
        vgplot["@uwdata/vgplot>=0.15.0"]
    end
    
    subgraph "Optional Peer Dependencies"
        react["react>=17.0.0<br/>(optional)"]
        svelte["svelte>=5.0.0<br/>(optional)"]
    end
    
    atlas -.-> mosaic_core
    atlas -.-> mosaic_spec
    atlas -.-> mosaic_sql
    atlas -.-> vgplot
    atlas -.->|optional| react
    atlas -.->|optional| svelte
```

**Sources:** [packages/embedding-atlas/package.json:60-75]()

## Build and Development Workflow

### Shared Scripts

The root workspace defines shared scripts that operate across all packages:

| Script | Purpose | Implementation |
|--------|---------|----------------|
| `build` | Build all packages | `./scripts/build.sh` |
| `test` | Run test suites | `./scripts/test.sh` |
| `check-format` | Code formatting validation | `prettier -c .` |

**Sources:** [package.json:14-18]()

### Version Management

```mermaid
graph LR
    subgraph "Version Sources"
        npm_version["package.json<br/>version: 0.8.0"]
        py_version["embedding_atlas/version.py<br/>__version__ = 0.8.0"]
        constants["constants.ts<br/>EMBEDDING_ATLAS_VERSION = 0.8.0"]
    end
    
    subgraph "Distribution Channels"
        npm_pub["npm Registry"]
        pypi_pub["PyPI"]
        docs_site["Documentation Site"]
    end
    
    npm_version --> npm_pub
    py_version --> pypi_pub
    constants --> docs_site
```

Version synchronization is maintained across multiple files to ensure consistency between JavaScript and Python distributions.

**Sources:** [packages/embedding-atlas/package.json:3](), [packages/backend/embedding_atlas/version.py:3](), [packages/viewer/src/lib/constants.ts:5]()

## Package Roles

### Core Packages

| Package | Purpose | Key Exports |
|---------|---------|-------------|
| `@embedding-atlas/component` | UI components and rendering | `EmbeddingView`, `EmbeddingViewMosaic` |
| `@embedding-atlas/viewer` | Standalone viewer application | Svelte app, server integration |
| `@embedding-atlas/table` | Data table components | Interactive table with filtering |

### Computational Packages

| Package | Purpose | Technology |
|---------|---------|------------|
| `@embedding-atlas/umap-wasm` | Dimensionality reduction | C++ compiled to WebAssembly |
| `@embedding-atlas/density-clustering` | Clustering algorithms | Rust compiled to WebAssembly |

### Development Packages

| Package | Purpose | Target Audience |
|---------|---------|----------------|
| `@embedding-atlas/examples` | Demo applications | Developers integrating the library |
| `@embedding-atlas/backend` | Python CLI and server | Data scientists and researchers |
| `@embedding-atlas/docs` | Documentation site | End users and developers |

**Sources:** [package.json:3-13](), [packages/embedding-atlas/package.json:77-84]()

---

# Page: Quick Start

# Quick Start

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



This page provides immediate getting-started instructions for using Embedding Atlas. It covers the minimal steps needed to visualize embeddings using either Python or JavaScript. For detailed usage of specific deployment modes, see [Command Line Tool](#2.1), [Jupyter Widget](#2.2), or [JavaScript Integration](#2.4). For complete API documentation, see [Python API](#6.1) and [JavaScript API](#6.2).

## Installation Overview

Embedding Atlas is distributed as two packages that can be used independently or together:

```mermaid
graph LR
    User["User"]
    
    subgraph "Python Package"
        PyPI["pip install embedding-atlas"]
        CLI["embedding-atlas CLI"]
        Widget["EmbeddingAtlasWidget"]
        Streamlit["streamlit component"]
    end
    
    subgraph "JavaScript Package"
        NPM["npm install embedding-atlas"]
        React["React components"]
        Svelte["Svelte components"]
        Vanilla["Vanilla JS"]
    end
    
    User --> PyPI
    User --> NPM
    PyPI --> CLI
    PyPI --> Widget
    PyPI --> Streamlit
    NPM --> React
    NPM --> Svelte
    NPM --> Vanilla
```

**Installation Pathways**

| User Type | Package | Installation Command | Primary Use Case |
|-----------|---------|---------------------|------------------|
| Data Scientist | Python | `pip install embedding-atlas` | CLI tool, Jupyter notebooks |
| Web Developer | JavaScript | `npm install embedding-atlas` | React/Svelte/vanilla JS apps |
| Both | Both | Install both packages | Full-stack integration |

Sources: [README.md:1-73](), [packages/docs/overview.md:1-22]()

## Python Quick Start

### Installation

```bash
pip install embedding-atlas
```

The Python package provides the `embedding-atlas` command-line tool and the `embedding_atlas` Python module.

Sources: [README.md:40-46]()

### Command Line Interface

The simplest way to start is with the CLI, which automatically computes embeddings, runs UMAP projection, and launches a web server:

```bash
# Visualize a local dataset
embedding-atlas dataset.parquet

# Load from Hugging Face datasets (short format)
embedding-atlas stanfordnlp/imdb

# Specify text column explicitly
embedding-atlas dataset.csv --text description

# Use pre-computed coordinates
embedding-atlas dataset.parquet --x projection_x --y projection_y
```

```mermaid
graph TB
    Input["Input Data<br/>Parquet, CSV, JSON, or HF dataset"]
    CLI["embedding-atlas CLI<br/>packages/backend/embedding_atlas/cli.py:main()"]
    
    subgraph "Data Loading"
        LoadDS["load_datasets()<br/>cli.py:60-87"]
        DetLoad["determine_and_load_data()<br/>cli.py:36-50"]
        LoadHF["load_huggingface_data()<br/>utils.py"]
        LoadPandas["load_pandas_data()<br/>utils.py"]
    end
    
    subgraph "Projection Computation"
        CheckCol["Check x_column, y_column<br/>cli.py:334"]
        ComputeProj["compute_text_projection()<br/>projection.py:331"]
        ComputeImg["compute_image_projection()<br/>projection.py:476"]
        ComputeVec["compute_vector_projection()<br/>projection.py:418"]
    end
    
    subgraph "Server Launch"
        MakeProps["make_embedding_atlas_props()<br/>options.py"]
        DataSrc["DataSource<br/>data_source.py"]
        MakeServer["make_server()<br/>server.py:make_server()"]
        Uvicorn["uvicorn.run()<br/>cli.py:466"]
    end
    
    Input --> CLI
    CLI --> LoadDS
    LoadDS --> DetLoad
    DetLoad --> LoadHF
    DetLoad --> LoadPandas
    
    LoadDS --> CheckCol
    CheckCol --> ComputeProj
    CheckCol --> ComputeImg
    CheckCol --> ComputeVec
    
    ComputeProj --> MakeProps
    ComputeImg --> MakeProps
    ComputeVec --> MakeProps
    MakeProps --> DataSrc
    DataSrc --> MakeServer
    MakeServer --> Uvicorn
    Uvicorn --> Browser["Browser at localhost:5055"]
```

**CLI Data Loading Flow**

Sources: [packages/backend/embedding_atlas/cli.py:122-467]()

#### Common CLI Options

| Option | Description | Example |
|--------|-------------|---------|
| `--text` | Column containing text data | `--text description` |
| `--image` | Column containing image data | `--image image_bytes` |
| `--vector` | Column with pre-computed embeddings | `--vector embeddings` |
| `--x`, `--y` | Pre-computed projection coordinates | `--x proj_x --y proj_y` |
| `--model` | Embedding model name | `--model all-MiniLM-L6-v2` |
| `--port` | Server port | `--port 8080` |
| `--duckdb` | DuckDB mode: `server`, `wasm`, or URI | `--duckdb wasm` |

For full CLI documentation, see [Command Line Tool](#2.1).

Sources: [packages/backend/embedding_atlas/cli.py:124-286]()

### Jupyter Notebook Widget

For interactive data exploration in notebooks:

```python
from embedding_atlas.widget import EmbeddingAtlasWidget
from embedding_atlas.projection import compute_text_projection
import pandas as pd

# Load your dataset
df = pd.DataFrame({
    'text': ['sample text 1', 'sample text 2', ...],
    'category': ['A', 'B', ...]
})

# Compute embeddings and projections
compute_text_projection(
    df,
    text='text',
    x='projection_x',
    y='projection_y',
    neighbors='neighbors'
)

# Display the widget
widget = EmbeddingAtlasWidget(
    df,
    text='text',
    x='projection_x',
    y='projection_y',
    neighbors='neighbors'
)
widget

# Retrieve user selection
selected_df = widget.selection()
```

```mermaid
graph TB
    DF["pandas DataFrame"]
    
    subgraph "Projection Computation"
        CompText["compute_text_projection()<br/>projection.py:331-416"]
        ProjText["_projection_for_texts()<br/>projection.py:173-230"]
        STrans["SentenceTransformer<br/>or litellm.embedding"]
        RunUMAP["_run_umap()<br/>projection.py:65-89"]
        Cache["File System Cache<br/>~/.cache/embedding_atlas"]
    end
    
    subgraph "Widget Display"
        Widget["EmbeddingAtlasWidget<br/>widget.py"]
        Props["make_embedding_atlas_props()<br/>options.py"]
        CommTarget["comm_target registration<br/>widget.py:__init__()"]
        Frontend["Jupyter Frontend<br/>distlib/widget.js"]
    end
    
    subgraph "Interaction"
        MsgHandler["_handle_msg()<br/>widget.py"]
        Selection["selection()<br/>widget.py"]
        Query["DuckDB query<br/>widget.py"]
    end
    
    DF --> CompText
    CompText --> ProjText
    ProjText --> STrans
    ProjText --> Cache
    STrans --> RunUMAP
    
    DF --> Widget
    Widget --> Props
    Widget --> CommTarget
    CommTarget --> Frontend
    
    Frontend --> MsgHandler
    MsgHandler --> Query
    Query --> Selection
```

**Jupyter Widget Architecture**

The widget uses Jupyter's comm infrastructure to communicate between Python and JavaScript. Selection queries are executed in Python using DuckDB.

Sources: [packages/backend/examples/notebook.ipynb:1-181](), [packages/backend/embedding_atlas/projection.py:331-416]()

#### Widget Configuration

```python
# Customize visualization
widget = EmbeddingAtlasWidget(
    df,
    text='text',
    x='proj_x',
    y='proj_y',
    neighbors='neighbors',
    row_id='id',  # Optional: unique row identifier
    point_size=3.0  # Optional: point size override
)
```

For complete widget API, see [Jupyter Widget](#2.2).

Sources: [packages/backend/examples/notebook.ipynb:46-49]()

## JavaScript Quick Start

### Installation

```bash
npm install embedding-atlas
```

The npm package provides components for vanilla JavaScript, React, and Svelte.

Sources: [README.md:57-71]()

### Framework-Specific Imports

```mermaid
graph TB
    NPM["npm package: embedding-atlas"]
    
    subgraph "Import Paths"
        Vanilla["import from 'embedding-atlas'<br/>Default export"]
        React["import from 'embedding-atlas/react'<br/>React wrappers"]
        Svelte["import from 'embedding-atlas/svelte'<br/>Svelte components"]
    end
    
    subgraph "Core Components"
        EA["EmbeddingAtlas<br/>Full application"]
        EV["EmbeddingView<br/>Embedding visualization"]
        Table["Table<br/>Data table"]
        Charts["Chart components<br/>CountPlot, Histogram, etc."]
    end
    
    subgraph "Backend Components"
        Component["@embedding-atlas/component<br/>packages/component"]
        Viewer["@embedding-atlas/viewer<br/>packages/viewer"]
        TablePkg["@embedding-atlas/table<br/>packages/table"]
    end
    
    NPM --> Vanilla
    NPM --> React
    NPM --> Svelte
    
    Vanilla --> EA
    Vanilla --> EV
    Vanilla --> Table
    Vanilla --> Charts
    
    React --> EA
    React --> EV
    React --> Table
    
    Svelte --> EA
    Svelte --> EV
    Svelte --> Table
    
    EA --> Viewer
    EV --> Component
    Table --> TablePkg
```

**JavaScript Package Structure**

Sources: [README.md:63-71](), [packages/docs/overview.md:16-21]()

### React Usage

```javascript
import { EmbeddingAtlas, EmbeddingView, Table } from 'embedding-atlas/react';
import * as duckdb from '@duckdb/duckdb-wasm';

function App() {
  // Initialize DuckDB
  const db = await duckdb.initDB();
  const conn = await db.connect();
  
  // Load data into DuckDB
  await db.registerFileURL('data.parquet', './data.parquet', duckdb.DuckDBDataProtocol.HTTP);
  
  // Use full application
  return (
    <EmbeddingAtlas
      duckdb="wasm"  // or "server" with backend
      dataUrl="data.parquet"
      config={{
        row_id: '__row_index__',
        x: 'projection_x',
        y: 'projection_y',
        text: 'description'
      }}
    />
  );
  
  // Or use individual components
  return (
    <div>
      <EmbeddingView
        data={dataArray}
        x="projection_x"
        y="projection_y"
        rowId="__row_index__"
      />
      <Table
        data={dataArray}
        columns={['text', 'category']}
      />
    </div>
  );
}
```

Sources: [README.md:66-68]()

### Svelte Usage

```svelte
<script>
  import { EmbeddingAtlas, EmbeddingView, Table } from 'embedding-atlas/svelte';
  
  const data = [...]; // Your data array
  const config = {
    row_id: '__row_index__',
    x: 'projection_x',
    y: 'projection_y',
    text: 'description'
  };
</script>

<EmbeddingAtlas
  duckdb="wasm"
  {data}
  {config}
/>

<!-- Or individual components -->
<EmbeddingView
  {data}
  x="projection_x"
  y="projection_y"
  rowId="__row_index__"
/>
```

Sources: [README.md:69-71]()

### Vanilla JavaScript Usage

```javascript
import { EmbeddingAtlas, EmbeddingView, Table } from 'embedding-atlas';

// Create full application
const app = new EmbeddingAtlas({
  target: document.getElementById('app'),
  props: {
    duckdb: 'wasm',
    data: dataArray,
    config: {
      row_id: '__row_index__',
      x: 'projection_x',
      y: 'projection_y',
      text: 'description'
    }
  }
});

// Or individual components
const embeddingView = new EmbeddingView({
  target: document.getElementById('embedding'),
  props: {
    data: dataArray,
    x: 'projection_x',
    y: 'projection_y',
    rowId: '__row_index__'
  }
});
```

Sources: [README.md:64-65]()

## Data Format Requirements

### Input Data Formats

Embedding Atlas accepts multiple input formats:

| Format | Extension | Python Loader | Notes |
|--------|-----------|---------------|-------|
| Parquet | `.parquet` | `load_pandas_data()` | Recommended for large datasets |
| CSV | `.csv` | `load_pandas_data()` | Standard tabular format |
| JSON | `.json` | `load_pandas_data()` | Record-oriented JSON |
| Hugging Face | N/A | `load_huggingface_data()` | Short dataset name (e.g., `imdb`) |

Sources: [packages/backend/embedding_atlas/cli.py:36-50]()

### Required Columns

```mermaid
graph TB
    subgraph "Minimum Required"
        RowID["row_id column<br/>Unique identifier<br/>Added as __row_index__ if missing"]
    end
    
    subgraph "For Embedding View"
        XY["x, y columns<br/>2D projection coordinates<br/>Float values"]
        OR["OR"]
        Source["text, image, or vector column<br/>For automatic projection"]
    end
    
    subgraph "Optional Enhancements"
        Neighbors["neighbors column<br/>JSON: {ids: [...], distances: [...]}"]
        Labels["labels data<br/>External file with x, y, text"]
        StopWords["stop_words data<br/>External file with word column"]
    end
    
    RowID --> Valid["Valid Dataset"]
    XY --> Valid
    Source --> Valid
    Neighbors -.-> Enhanced["Enhanced Dataset"]
    Labels -.-> Enhanced
    StopWords -.-> Enhanced
```

**Data Column Requirements**

Sources: [packages/backend/embedding_atlas/cli.py:414-436]()

### Column Data Types

```python
# Example data structure
df = pd.DataFrame({
    '__row_index__': [0, 1, 2, ...],           # int: unique row ID
    'projection_x': [1.23, -0.45, ...],        # float: x coordinate
    'projection_y': [0.67, 1.89, ...],         # float: y coordinate
    'text': ['sample', 'data', ...],           # str: text content
    'neighbors': [                              # Optional: dict with structure:
        {'ids': [1, 5, 3], 'distances': [0.1, 0.2, 0.3]},
        ...
    ],
    'category': ['A', 'B', ...],               # Any: metadata columns
    'score': [0.8, 0.6, ...]                   # Any: metadata columns
})
```

**Pre-computed Neighbors Format**: The `neighbors` column must contain dictionaries with `ids` (list of zero-based row indices) and `distances` (list of corresponding distances). This is automatically generated by `compute_text_projection()` and related functions.

Sources: [packages/backend/embedding_atlas/cli.py:411-415](), [packages/backend/embedding_atlas/projection.py:411-415]()

## Configuration Reference

### EmbeddingAtlasOptions

```python
from embedding_atlas.options import make_embedding_atlas_props

props = make_embedding_atlas_props(
    row_id='__row_index__',      # Required: unique identifier column
    x='projection_x',             # Required: x coordinate column
    y='projection_y',             # Required: y coordinate column
    neighbors='neighbors',        # Optional: pre-computed neighbors
    text='description',           # Optional: text column for search
    point_size=3.0,               # Optional: override automatic sizing
    stop_words=['the', 'a', ...], # Optional: list of stop words
    labels=[                      # Optional: list of label dicts
        {'x': 1.0, 'y': 2.0, 'text': 'Cluster 1', 'level': 0, 'priority': 1},
        ...
    ]
)
```

Sources: [packages/backend/embedding_atlas/cli.py:427-436]()

### DuckDB Connection Modes

```mermaid
graph LR
    Config["DuckDB Mode Configuration"]
    
    subgraph "Server Mode"
        Server["duckdb='server'<br/>Backend executes queries<br/>Python DuckDB"]
        ServerAdv["+ Lower browser memory<br/>+ Faster for large data<br/>- Requires Python backend"]
    end
    
    subgraph "WASM Mode"
        WASM["duckdb='wasm'<br/>Browser executes queries<br/>DuckDB WASM"]
        WASMAdv["+ No backend needed<br/>+ Fully client-side<br/>- Higher memory usage"]
    end
    
    subgraph "Remote Mode"
        Remote["duckdb='ws://host:port'<br/>Remote WebSocket server<br/>External DuckDB"]
        RemoteAdv["+ Shared data access<br/>+ Scalable<br/>- Network latency"]
    end
    
    Config --> Server
    Config --> WASM
    Config --> Remote
    
    Server --> ServerAdv
    WASM --> WASMAdv
    Remote --> RemoteAdv
```

**DuckDB Deployment Modes**

| Mode | Value | Use Case | Requirements |
|------|-------|----------|--------------|
| Server | `"server"` | CLI tool, FastAPI deployment | Python backend |
| WASM | `"wasm"` | Static websites, browser-only apps | DuckDB WASM loaded |
| Remote | `"ws://..."` | Multi-user shared datasets | WebSocket server |

Sources: [packages/backend/embedding_atlas/cli.py:234-238]()

## Next Steps

### For Python Users

- **CLI Advanced Usage**: See [Command Line Tool](#2.1) for embedding generation, UMAP parameters, and export options
- **Jupyter Widgets**: See [Jupyter Widget](#2.2) for interactive notebook workflows and selection APIs
- **Streamlit Apps**: See [Streamlit Component](#2.3) for Streamlit integration
- **Server Deployment**: See [FastAPI Server Deployment](#2.5) for production server setup
- **Projection API**: See [Python API - Projection](#6.1) for `compute_text_projection()`, `compute_image_projection()`, and `compute_vector_projection()`

### For JavaScript Users

- **Component Details**: See [Core Visualization Components](#4.1) for `EmbeddingView` configuration
- **Chart System**: See [Chart System](#4.2) for available chart types and customization
- **Mosaic Integration**: See [Data Integration with Mosaic](#4.5) for cross-filtering and selection
- **JavaScript API**: See [JavaScript API](#6.2) for complete TypeScript interfaces

### For All Users

- **Data Pipeline**: See [Data Processing Pipeline](#3.4) for understanding embedding generation and caching
- **Configuration Options**: See [Configuration Reference](#6.3) for complete option listings
- **Development**: See [Development Setup](#5.2) for contributing to the project

Sources: [README.md:1-136](), [packages/docs/overview.md:1-22]()

---

# Page: User Guides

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

# Page: Command Line Tool

# Command Line Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/backend/embedding_atlas/cli.py](packages/backend/embedding_atlas/cli.py)
- [packages/backend/embedding_atlas/projection.py](packages/backend/embedding_atlas/projection.py)
- [packages/backend/embedding_atlas/version.py](packages/backend/embedding_atlas/version.py)
- [packages/backend/examples/notebook.ipynb](packages/backend/examples/notebook.ipynb)
- [packages/backend/pyproject.toml](packages/backend/pyproject.toml)
- [packages/backend/start.sh](packages/backend/start.sh)
- [packages/backend/uv.lock](packages/backend/uv.lock)
- [packages/viewer/src/constants.ts](packages/viewer/src/constants.ts)

</details>



The `embedding-atlas` command line interface provides a streamlined way to visualize large datasets with embeddings through an interactive web application. This document covers installation, usage patterns, data loading mechanisms, and configuration options for the CLI tool.

For information about using embedding-atlas in Jupyter notebooks, see [Jupyter Widget](#2.2). For Streamlit integration, see [Streamlit Component](#2.3). For JavaScript/npm package usage, see [JavaScript Package](#2.4).

## Installation and Basic Usage

The CLI is distributed as part of the Python `embedding-atlas` package and can be installed via pip:

```bash
pip install embedding-atlas
```

The basic usage pattern launches a web server that serves an interactive visualization interface:

```bash
embedding-atlas [OPTIONS] INPUTS...
```

The tool accepts multiple input files or Hugging Face dataset identifiers and automatically determines the appropriate data loading strategy.

Sources: [packages/backend/README.md:8-18](), [packages/docs/tool.md:8-28]()

## Data Loading Architecture

The CLI supports two primary data sources: local files and Hugging Face datasets. The data loading system automatically detects the input type and applies the appropriate loading strategy.

### Data Loading Flow

```mermaid
graph TD
    CLI_INPUT["CLI Input Arguments"] --> DETERMINE_LOAD["determine_and_load_data()"]
    DETERMINE_LOAD --> HF_CHECK{"HuggingFace Dataset?"}
    
    HF_CHECK -->|"Yes: hf:// prefix or org/dataset format"| LOAD_HF["load_huggingface_data()"]
    HF_CHECK -->|"No: local file path"| LOAD_PANDAS["load_pandas_data()"]
    
    LOAD_HF --> DATAFRAME["pandas.DataFrame"]
    LOAD_PANDAS --> DATAFRAME
    
    DATAFRAME --> LOAD_DATASETS["load_datasets()"]
    LOAD_DATASETS --> FILE_COLUMN["Add FILE_NAME column"]
    FILE_COLUMN --> CONCAT["pd.concat() multiple sources"]
    CONCAT --> SAMPLE{"--sample specified?"}
    SAMPLE -->|"Yes"| SAMPLE_DF["df.sample(n=sample)"]
    SAMPLE -->|"No"| FINAL_DF["Final DataFrame"]
    SAMPLE_DF --> FINAL_DF
```

The `determine_and_load_data()` function [packages/backend/embedding_atlas/cli.py:35-49]() implements the detection logic:

- Hugging Face datasets are identified by the `hf://datasets/` prefix or organization/dataset naming pattern
- Local files are processed based on file extension through pandas
- Multiple datasets can be loaded and concatenated with automatic column name conflict resolution

Sources: [packages/backend/embedding_atlas/cli.py:35-73]()

### Data Source Integration

```mermaid
graph LR
    LOCAL_FILES["Local Files<br/>(CSV, Parquet)"] --> DETERMINE_LOAD["determine_and_load_data()"]
    HF_DATASETS["Hugging Face Datasets<br/>(org/dataset)"] --> DETERMINE_LOAD
    
    DETERMINE_LOAD --> UTILS_LOAD_PANDAS["utils.load_pandas_data()"]
    DETERMINE_LOAD --> UTILS_LOAD_HF["utils.load_huggingface_data()"]
    
    UTILS_LOAD_PANDAS --> PANDAS_DF["pandas.DataFrame"]
    UTILS_LOAD_HF --> PANDAS_DF
    
    PANDAS_DF --> LOAD_DATASETS["load_datasets()"]
    LOAD_DATASETS --> FINAL_DF["Consolidated DataFrame"]
```

Sources: [packages/backend/embedding_atlas/cli.py:17-19](), [packages/backend/embedding_atlas/cli.py:44-48]()

## Embedding and Projection Pipeline

The CLI provides automatic embedding generation and dimensionality reduction capabilities. When projection is enabled (default), the system can process text, images, or pre-computed vectors.

### Projection Computation Flow

```mermaid
graph TD
    ENABLE_PROJ{"enable_projection == True?"}
    ENABLE_PROJ -->|"No"| SKIP_PROJ["Skip projection computation"]
    ENABLE_PROJ -->|"Yes"| CHECK_COORDS{"x_column and y_column provided?"}
    
    CHECK_COORDS -->|"Yes"| SKIP_PROJ
    CHECK_COORDS -->|"No"| CHECK_DATA{"Data type specified?"}
    
    CHECK_DATA -->|"None"| PROMPT["prompt_for_column()"]
    CHECK_DATA -->|"Specified"| IMPORT_PROJ["Import projection functions"]
    PROMPT --> IMPORT_PROJ
    
    IMPORT_PROJ --> PROJ_TYPE{"Projection Type"}
    PROJ_TYPE -->|"text != None"| COMPUTE_TEXT["compute_text_projection()"]
    PROJ_TYPE -->|"image != None"| COMPUTE_IMAGE["compute_image_projection()"]
    PROJ_TYPE -->|"vector != None"| COMPUTE_VECTOR["compute_vector_projection()"]
    
    COMPUTE_TEXT --> ADD_COLUMNS["Add projection_x, projection_y, __neighbors columns"]
    COMPUTE_IMAGE --> ADD_COLUMNS
    COMPUTE_VECTOR --> ADD_COLUMNS
    
    ADD_COLUMNS --> UMAP_ARGS["Apply UMAP parameters"]
    UMAP_ARGS --> FINAL_PROJ["Projection Complete"]
```

The projection system [packages/backend/embedding_atlas/cli.py:240-305]() supports:

- **Text projection**: Uses SentenceTransformers models with configurable batch sizes
- **Image projection**: Processes image data through vision models  
- **Vector projection**: Applies UMAP to pre-computed embeddings
- **Interactive column selection**: Prompts user when data columns are not specified

Sources: [packages/backend/embedding_atlas/cli.py:240-305](), [packages/backend/embedding_atlas/cli.py:257-261]()

## Server Architecture and Data Source Integration

After data loading and projection computation, the CLI creates a `DataSource` object and launches a FastAPI-based web server to serve the visualization interface.

### Server Startup Flow

```mermaid
graph TD
    FINAL_DF["Final DataFrame"] --> CREATE_METADATA["Create metadata object"]
    CREATE_METADATA --> HASHER["Hasher.update()"]
    HASHER --> IDENTIFIER["Generate dataset identifier"]
    IDENTIFIER --> DATA_SOURCE["DataSource(identifier, df, metadata)"]
    
    DATA_SOURCE --> EXPORT_CHECK{"--export-application?"}
    EXPORT_CHECK -->|"Yes"| MAKE_ARCHIVE["dataset.make_archive()"]
    EXPORT_CHECK -->|"No"| MAKE_SERVER["make_server()"]
    
    MAKE_ARCHIVE --> ZIP_FILE["Export ZIP file and exit"]
    
    MAKE_SERVER --> STATIC_PATH["Resolve static files path"]
    STATIC_PATH --> FIND_PORT{"--auto-port enabled?"}
    
    FIND_PORT -->|"Yes"| FIND_AVAILABLE["find_available_port()"]
    FIND_PORT -->|"No"| USE_PORT["Use specified port"]
    
    FIND_AVAILABLE --> UVICORN_RUN["uvicorn.run()"]
    USE_PORT --> UVICORN_RUN
    UVICORN_RUN --> WEB_SERVER["FastAPI Web Server"]
```

The server integration [packages/backend/embedding_atlas/cli.py:325-348]() includes:

- **DataSource creation**: Wraps the DataFrame with metadata and generates a content hash identifier
- **Static file serving**: Serves frontend assets from the embedded static directory
- **Port management**: Automatic port discovery when the default port (5055) is unavailable
- **Export functionality**: Can package the visualization as a standalone ZIP archive

Sources: [packages/backend/embedding_atlas/cli.py:325-348](), [packages/backend/embedding_atlas/cli.py:93-99]()

## Configuration Options and Parameters

The CLI exposes extensive configuration through command-line options, organized into several categories:

### Data Processing Options

| Option | Type | Description |
|--------|------|-------------|
| `--text` | String | Column containing text data |
| `--image` | String | Column containing image data |  
| `--vector` | String | Column containing pre-computed embeddings |
| `--split` | String (multiple) | Dataset split names for Hugging Face datasets |
| `--sample` | Integer | Number of random samples to draw |

### Embedding and Projection Configuration

| Option | Type | Description |
|--------|------|-------------|
| `--enable-projection/--disable-projection` | Boolean | Toggle embedding projection computation |
| `--model` | String | SentenceTransformers model name |
| `--trust-remote-code` | Flag | Allow remote code execution for models |
| `--batch-size` | Integer | Processing batch size (default: 32 text, 16 images) |

### Pre-computed Data Options

| Option | Type | Description |
|--------|------|-------------|
| `--x` | String | Column with pre-computed X coordinates |
| `--y` | String | Column with pre-computed Y coordinates |
| `--neighbors` | String | Column with nearest neighbors JSON data |

### UMAP Algorithm Parameters

| Option | Type | Description |
|--------|------|-------------|
| `--umap-n-neighbors` | Integer | Number of neighbors for UMAP (default: 15) |
| `--umap-min-dist` | Float | Minimum distance parameter for UMAP |
| `--umap-metric` | String | Distance metric (default: 'cosine') |
| `--umap-random-state` | Integer | Random seed for reproducible results |

### Server and Database Configuration

| Option | Type | Description |
|--------|------|-------------|
| `--duckdb` | String | DuckDB mode: 'wasm', 'server', or WebSocket URI |
| `--host` | String | Server host address (default: localhost) |
| `--port` | Integer | Server port (default: 5055) |
| `--auto-port/--no-auto-port` | Boolean | Automatic port discovery |
| `--static` | String | Custom frontend static files directory |
| `--export-application` | String | Export as standalone ZIP file |

Sources: [packages/backend/embedding_atlas/cli.py:102-205](), [packages/docs/tool.md:95-147]()

## CLI Integration with System Components

The command line tool serves as the primary entry point that orchestrates multiple system components to create the complete visualization experience.

### System Component Integration

```mermaid
graph TB
    CLI_MAIN["cli.main()"] --> LOAD_DATASETS["load_datasets()"]
    CLI_MAIN --> PROJECTION_FUNCS["projection.compute_*_projection()"]
    CLI_MAIN --> DATA_SOURCE_CLASS["DataSource class"]
    CLI_MAIN --> SERVER_MODULE["server.make_server()"]
    
    PROJECTION_FUNCS --> SENTENCE_TRANSFORMERS["SentenceTransformers models"]
    PROJECTION_FUNCS --> UMAP_COMPUTATION["UMAP dimensionality reduction"]
    
    DATA_SOURCE_CLASS --> HASHER["utils.Hasher"]
    DATA_SOURCE_CLASS --> PANDAS_DF["pandas.DataFrame"]
    
    SERVER_MODULE --> FASTAPI_APP["FastAPI application"]
    SERVER_MODULE --> STATIC_FILES["Frontend static assets"]
    SERVER_MODULE --> DUCKDB_INTEGRATION["DuckDB database integration"]
    
    FASTAPI_APP --> UVICORN["uvicorn.run()"]
    UVICORN --> WEB_BROWSER["Browser visualization interface"]
    
    STATIC_FILES --> FRONTEND_COMPONENTS["Svelte components"]
    DUCKDB_INTEGRATION --> MOSAIC_QUERIES["Mosaic data queries"]
```

This integration pattern allows the CLI to:

- **Orchestrate data pipeline**: From raw input files through embedding computation to web visualization
- **Bridge Python and JavaScript ecosystems**: Serves frontend assets while providing backend data processing
- **Enable flexible deployment**: Supports both local development and standalone application export
- **Provide consistent interface**: Unified command-line experience regardless of data source type

Sources: [packages/backend/embedding_atlas/cli.py:206-352](), [packages/backend/embedding_atlas/cli.py:17-20]()

---

# Page: Jupyter Widget

# Jupyter Widget

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/backend/embedding_atlas/data_source.py](packages/backend/embedding_atlas/data_source.py)
- [packages/backend/embedding_atlas/server.py](packages/backend/embedding_atlas/server.py)
- [packages/backend/embedding_atlas/streamlit.py](packages/backend/embedding_atlas/streamlit.py)
- [packages/backend/embedding_atlas/utils.py](packages/backend/embedding_atlas/utils.py)
- [packages/backend/embedding_atlas/version.py](packages/backend/embedding_atlas/version.py)
- [packages/backend/embedding_atlas/widget.py](packages/backend/embedding_atlas/widget.py)
- [packages/backend/pyproject.toml](packages/backend/pyproject.toml)
- [packages/backend/src/anywidget/index.ts](packages/backend/src/anywidget/index.ts)
- [packages/backend/start.sh](packages/backend/start.sh)
- [packages/backend/uv.lock](packages/backend/uv.lock)
- [packages/viewer/src/constants.ts](packages/viewer/src/constants.ts)

</details>



The Jupyter Widget provides an interactive Embedding Atlas visualization within Jupyter notebooks (JupyterLab, Jupyter Notebook, VS Code) and other environments that support the anywidget protocol. It enables users to explore embeddings, interact with data through selections, and retrieve filtered results directly in Python. For command-line usage, see [Command Line Tool](#2.1). For Streamlit integration, see [Streamlit Component](#2.3).

## Architecture Overview

The widget follows a bidirectional communication architecture where the Python backend manages data operations through DuckDB while the TypeScript frontend handles visualization and user interaction.

**System Architecture: Jupyter Widget Components**

```mermaid
graph TB
    subgraph "Python Backend"
        Widget["EmbeddingAtlasWidget<br/>(widget.py)"]
        Connection["DuckDBPyConnection<br/>(in-memory)"]
        Traitlets["Traitlets<br/>_props, _state, _predicate"]
        SelectionAPI["selection() method"]
    end
    
    subgraph "anywidget Protocol"
        ESM["_esm file path<br/>widget_static/anywidget/index.js"]
        MsgChannel["Message Channel<br/>on_msg() / send()"]
    end
    
    subgraph "TypeScript Frontend"
        Render["render() function<br/>(index.ts)"]
        Connector["makeDatabaseConnector<br/>(index.ts:16-54)"]
        Component["EmbeddingAtlas component<br/>(@embedding-atlas/viewer)"]
        Coordinator["Mosaic Coordinator<br/>(@uwdata/mosaic-core)"]
    end
    
    subgraph "User Interaction"
        Notebook["Jupyter Notebook<br/>JupyterLab / VS Code"]
        UserCode["Python code:<br/>widget.selection()"]
    end
    
    Widget --> Traitlets
    Widget --> Connection
    Widget --> MsgChannel
    Widget --> SelectionAPI
    ESM --> Render
    MsgChannel --> Connector
    Render --> Component
    Render --> Coordinator
    Connector --> Coordinator
    Component --> Coordinator
    Notebook --> Widget
    UserCode --> SelectionAPI
    
    style Widget fill:#f9f9f9
    style Component fill:#f9f9f9
    style Coordinator fill:#f9f9f9
```

Sources: [packages/backend/embedding_atlas/widget.py:1-175](), [packages/backend/src/anywidget/index.ts:1-182]()

## Component Structure

### Python Widget Class

The `EmbeddingAtlasWidget` class extends `anywidget.AnyWidget` and manages the server-side state and data operations.

**Core Class Definition**

| Attribute | Type | Purpose |
|-----------|------|---------|
| `_esm` | `pathlib.Path` | Path to TypeScript frontend bundle |
| `_props` | `traitlets.Dict` | Configuration properties synced to frontend |
| `_state` | `traitlets.Any` | Serialized visualization state |
| `_predicate` | `traitlets.Any` | Current SQL selection predicate |
| `_connection` | `DuckDBPyConnection` | DuckDB connection for queries |
| `_table_name` | `str` | Name of the DuckDB table |

Sources: [packages/backend/embedding_atlas/widget.py:23-34](), [packages/backend/embedding_atlas/widget.py:124-130]()

### Frontend Implementation

The TypeScript frontend implements the anywidget protocol through `initialize` and `render` functions.

**Frontend Lifecycle**

```mermaid
graph LR
    Initialize["initialize()<br/>(index.ts:56)"]
    Render["render()<br/>(index.ts:58)"]
    CreateContainer["Create container<br/>div element"]
    CreateCoordinator["new Coordinator()<br/>(index.ts:86)"]
    MakeConnector["makeDatabaseConnector()<br/>(index.ts:16-54)"]
    CreateComponent["new EmbeddingAtlas()<br/>(index.ts:129)"]
    ObserveTheme["MutationObserver<br/>for theme changes"]
    
    Initialize --> Render
    Render --> CreateContainer
    Render --> CreateCoordinator
    Render --> MakeConnector
    CreateCoordinator --> CreateComponent
    MakeConnector --> CreateCoordinator
    CreateComponent --> ObserveTheme
    
    style CreateComponent fill:#f9f9f9
```

Sources: [packages/backend/src/anywidget/index.ts:56-153]()

## Initialization and Configuration

### Constructor Parameters

The `__init__` method accepts a data frame and configuration options:

**Initialization Flow**

```mermaid
graph TB
    Init["__init__()<br/>(widget.py:35-130)"]
    ValidateData["Validate data_frame"]
    MakeProps["make_embedding_atlas_props()<br/>(options.py)"]
    CreateConnection["duckdb.connect()<br/>or use provided"]
    CreateTable["CREATE TEMPORARY TABLE"]
    AddRowId["Add __row_index__ column<br/>if row_id not specified"]
    SetupHandler["self.on_msg()<br/>register handler"]
    
    Init --> ValidateData
    ValidateData --> MakeProps
    MakeProps --> CreateConnection
    CreateConnection --> CreateTable
    CreateTable --> AddRowId
    AddRowId --> SetupHandler
    
    style Init fill:#f9f9f9
```

**Key Configuration Options**

| Parameter | Type | Description |
|-----------|------|-------------|
| `data_frame` | DataFrame/Arrow | Data to visualize (registered with DuckDB) |
| `connection` | `DuckDBPyConnection` | Optional DuckDB connection (defaults to in-memory) |
| `row_id` | `str` | Column name for row ID (defaults to `__row_index__`) |
| `x`, `y` | `str` | Column names for embedding coordinates |
| `text` | `str` | Column name for textual data |
| `neighbors` | `str` | Column containing precomputed K-nearest neighbors |
| `labels` | `str \| list` | Label configuration (`"automatic"`, `"disabled"`, or list) |
| `point_size` | `float` | Override default point size |
| `show_table` | `bool` | Display data table on open |
| `show_charts` | `bool` | Display charts on open |
| `show_embedding` | `bool` | Display embedding view on open |

Sources: [packages/backend/embedding_atlas/widget.py:35-123](), [packages/backend/embedding_atlas/options.py]()

### Table Creation

The widget creates a temporary DuckDB table and optionally adds a row index column:

```python
# From widget.py:111-122
connection.sql(f"CREATE TEMPORARY TABLE {table_name} AS SELECT * FROM data_frame")

if options.get("row_id") is None:
    connection.sql("""
        CREATE TEMPORARY SEQUENCE row_id_sequence MINVALUE 0 START 0;
        ALTER TABLE {table_name} ADD COLUMN IF NOT EXISTS {row_id_column} 
            INTEGER DEFAULT nextval('row_id_sequence');
    """)
```

Sources: [packages/backend/embedding_atlas/widget.py:111-122]()

## Message Passing Architecture

The widget uses a bidirectional message passing system to communicate between Python and TypeScript.

**Message Flow: Frontend to Backend**

```mermaid
sequenceDiagram
    participant Frontend as TypeScript Frontend
    participant Connector as makeDatabaseConnector
    participant Channel as Message Channel
    participant Handler as _handle_custom_msg
    participant DuckDB as DuckDB Connection
    
    Frontend->>Connector: coordinator.query(sql)
    Connector->>Connector: Generate UUID
    Connector->>Channel: model.send({sql, type, uuid})
    Channel->>Handler: _handle_custom_msg(content, buffers)
    Handler->>DuckDB: connection.query(sql)
    DuckDB-->>Handler: Result
    Handler->>Channel: self.send({type, uuid, result}, buffers)
    Channel->>Connector: on("msg:custom")
    Connector->>Connector: openQueries.get(uuid)
    Connector-->>Frontend: resolve(result)
```

Sources: [packages/backend/src/anywidget/index.ts:16-54](), [packages/backend/embedding_atlas/widget.py:154-174]()

### Database Connector Implementation

The `makeDatabaseConnector` function creates a Mosaic-compatible connector that translates queries to widget messages:

**Connector Query Types**

| Query Type | Frontend Action | Backend Response |
|------------|-----------------|------------------|
| `"arrow"` | Requests Arrow IPC format | Returns `pa.Table` as IPC bytes |
| `"exec"` | Executes SQL (no return) | Returns empty response |
| `"json"` | Requests JSON format | Returns DataFrame as dict records |

```typescript
// From index.ts:50-53
return {
  query(query: any): Promise<any> {
    return new Promise((resolve, reject) => send(query, resolve, reject));
  }
}
```

Sources: [packages/backend/src/anywidget/index.ts:16-54]()

### Backend Message Handler

The `_handle_custom_msg` method processes incoming queries from the frontend:

```python
# From widget.py:154-174
def _handle_custom_msg(self, content: dict, buffers: list):
    uuid = content["uuid"]
    sql = content["sql"]
    command = content["type"]
    
    try:
        if command == "arrow":
            result = self._connection.query(sql).arrow()
            buf = arrow_to_bytes(result)
            self.send({"type": "arrow", "uuid": uuid}, buffers=[buf])
        elif command == "exec":
            self._connection.execute(sql)
            self.send({"type": "exec", "uuid": uuid})
        elif command == "json":
            result = self._connection.query(sql).df()
            json = result.to_dict(orient="records")
            self.send({"type": "json", "uuid": uuid, "result": json})
```

Sources: [packages/backend/embedding_atlas/widget.py:154-174]()

## State Synchronization

The widget maintains synchronized state between the Python backend and TypeScript frontend using traitlets.

**State Synchronization Mechanism**

```mermaid
graph TB
    subgraph "Frontend State Changes"
        UserAction["User interaction<br/>(selection, pan, zoom)"]
        StateChange["onStateChange callback<br/>(index.ts:116)"]
        Debounce["debounce(saveState, 200)<br/>(index.ts:116)"]
    end
    
    subgraph "Traitlets Sync"
        SetState["model.set('_state', JSON)<br/>(index.ts:92)"]
        SetPredicate["model.set('_predicate', pred)<br/>(index.ts:93)"]
        SaveChanges["model.save_changes()<br/>(index.ts:94)"]
    end
    
    subgraph "Python Backend"
        TraitState["_state traitlet<br/>(widget.py:32)"]
        TraitPredicate["_predicate traitlet<br/>(widget.py:33)"]
        SelectionMethod["selection() method<br/>(widget.py:132-152)"]
    end
    
    UserAction --> StateChange
    StateChange --> Debounce
    Debounce --> SetState
    Debounce --> SetPredicate
    SetState --> SaveChanges
    SetPredicate --> SaveChanges
    SaveChanges --> TraitState
    SaveChanges --> TraitPredicate
    TraitPredicate --> SelectionMethod
    
    style StateChange fill:#f9f9f9
    style SelectionMethod fill:#f9f9f9
```

**State Object Structure**

The `_state` traitlet stores a JSON-serialized `EmbeddingAtlasState` object containing:
- Viewport position and zoom level
- Current selection predicate
- Active chart configurations
- Panel visibility states

Sources: [packages/backend/src/anywidget/index.ts:91-117](), [packages/backend/embedding_atlas/widget.py:32-33]()

## Selection Retrieval

The `selection()` method provides Python access to the current selection in the widget.

**Selection API**

```python
# From widget.py:132-152
def selection(self, format: str = "dataframe") -> Any:
    """
    Returns the current selection in the widget.
    
    Args:
        format: 'dataframe', 'arrow', or 'predicate'
    """
    if self._predicate is not None:
        self._connection.execute(
            f"SELECT * FROM {self._table_name} WHERE {self._predicate}"
        )
    else:
        self._connection.execute(f"SELECT * FROM {self._table_name}")
        
    if format == "dataframe":
        return self._connection.fetch_df()
    elif format == "arrow":
        return self._connection.fetch_arrow_table()
```

**Selection Workflow**

```mermaid
graph LR
    UserSelection["User selects points<br/>in visualization"]
    UpdatePredicate["Frontend updates<br/>state.predicate"]
    SyncTraitlet["Sync _predicate traitlet<br/>to Python"]
    CallSelection["widget.selection()"]
    ExecuteQuery["Execute SQL WHERE<br/>predicate"]
    ReturnData["Return DataFrame<br/>or Arrow Table"]
    
    UserSelection --> UpdatePredicate
    UpdatePredicate --> SyncTraitlet
    SyncTraitlet --> CallSelection
    CallSelection --> ExecuteQuery
    ExecuteQuery --> ReturnData
    
    style CallSelection fill:#f9f9f9
```

**Example Usage**

```python
widget = EmbeddingAtlasWidget(df, x="x", y="y", text="content")

# After user makes selection in widget
selected_df = widget.selection(format="dataframe")
selected_arrow = widget.selection(format="arrow")
```

Sources: [packages/backend/embedding_atlas/widget.py:132-152]()

## Environment-Specific Adaptations

The widget adapts to different notebook environments through feature detection.

**Environment Detection**

```mermaid
graph TB
    DetectEnv["Detect Environment"]
    CheckVSCode["Check window.vscIPyWidgets<br/>(index.ts:155-157)"]
    VSCodePath["VS Code mode"]
    JupyterPath["Jupyter mode"]
    
    ApplyVSCodeFixes["Apply VS Code fixes:<br/>- Stop wheel propagation<br/>- Override background CSS<br/>(index.ts:68-84)"]
    
    DetectTheme["Detect color scheme<br/>(index.ts:159-179)"]
    VSCodeTheme["Read --theme-background<br/>CSS variable"]
    JupyterTheme["Read --jp-layout-color0<br/>CSS variable"]
    FallbackTheme["Check body.light/.dark<br/>classes"]
    
    DetectEnv --> CheckVSCode
    CheckVSCode -->|true| VSCodePath
    CheckVSCode -->|false| JupyterPath
    VSCodePath --> ApplyVSCodeFixes
    
    DetectEnv --> DetectTheme
    DetectTheme --> VSCodeTheme
    DetectTheme --> JupyterTheme
    DetectTheme --> FallbackTheme
    
    style CheckVSCode fill:#f9f9f9
    style DetectTheme fill:#f9f9f9
```

**VS Code Specific Adjustments**

```typescript
// From index.ts:68-84
if (isVSCode()) {
  // Prevent scroll conflicts
  container.onwheel = (e) => {
    e.stopPropagation();
  };
  
  // Remove default widget background
  let style = document.createElement("style");
  style.textContent = `
    .cell-output-ipywidget-background:has(.embedding-atlas-widget-container) {
      background: transparent !important;
      padding-left: 0 !important;
      padding-right: 0 !important;
    }
  `;
  view.el.appendChild(style);
}
```

**Theme Detection Logic**

```typescript
// From index.ts:159-179
function detectColorScheme(container: HTMLElement): "light" | "dark" | undefined {
  let color: string | undefined = undefined;
  if (isVSCode()) {
    color = getComputedStyle(container).getPropertyValue("--theme-background")?.trim();
  } else {
    color = getComputedStyle(container).getPropertyValue("--jp-layout-color0")?.trim();
  }
  
  if (color == undefined || color.trim() == "") {
    if (document.body.classList.contains("light")) return "light";
    if (document.body.classList.contains("dark")) return "dark";
    return undefined;
  }
  
  let { r, g, b } = parseCSSColor(color);
  let grayscale = 0.299 * r + 0.587 * g + 0.114 * b;
  return grayscale < 128 ? "dark" : "light";
}
```

Sources: [packages/backend/src/anywidget/index.ts:68-84](), [packages/backend/src/anywidget/index.ts:155-179]()

## Component Lifecycle

**Widget Creation and Destruction**

```mermaid
graph TB
    Create["User creates widget<br/>in Python"]
    InitWidget["EmbeddingAtlasWidget.__init__()"]
    LoadESM["anywidget loads<br/>index.js bundle"]
    CallRender["anywidget calls render()"]
    CreateContainer["Create container div<br/>(index.ts:60-66)"]
    InitCoordinator["Initialize Coordinator<br/>(index.ts:86-87)"]
    CreateComponent["Create EmbeddingAtlas<br/>(index.ts:129)"]
    SetupObserver["Setup MutationObserver<br/>(index.ts:132-140)"]
    
    Destroy["User closes notebook<br/>or cell output"]
    CallCleanup["anywidget calls<br/>cleanup function"]
    DestroyComponent["component.destroy()<br/>(index.ts:150)"]
    ClearCoordinator["coordinator.clear()<br/>(index.ts:151)"]
    
    Create --> InitWidget
    InitWidget --> LoadESM
    LoadESM --> CallRender
    CallRender --> CreateContainer
    CreateContainer --> InitCoordinator
    InitCoordinator --> CreateComponent
    CreateComponent --> SetupObserver
    
    Destroy --> CallCleanup
    CallCleanup --> DestroyComponent
    CallCleanup --> ClearCoordinator
    
    style InitWidget fill:#f9f9f9
    style CreateComponent fill:#f9f9f9
```

**Render Function Return Value**

The `render` function returns a cleanup callback that is invoked when the widget is destroyed:

```typescript
// From index.ts:149-152
return () => {
  component?.destroy();
  coordinator.clear();
};
```

Sources: [packages/backend/src/anywidget/index.ts:58-153]()

## Dependencies and Build

**Python Dependencies**

The widget requires the following packages (specified in [packages/backend/pyproject.toml:54-61]()):

| Package | Purpose |
|---------|---------|
| `anywidget >= 0.9.0` | anywidget protocol implementation |
| `duckdb >= 1.4.0` | In-memory analytical database |
| `pandas >= 2.2.0` | DataFrame support |
| `pyarrow >= 18.0.0` | Arrow format serialization |
| `traitlets` | State synchronization (dependency of anywidget) |

**Frontend Build Artifacts**

The TypeScript frontend is compiled to a single JavaScript bundle located at:
- `embedding_atlas/widget_static/anywidget/index.js` (referenced in [packages/backend/embedding_atlas/widget.py:26]())

This artifact is included in the Python package via hatchling configuration:

```toml
# From pyproject.toml:45-49
[tool.hatch.build]
artifacts = [
  "embedding_atlas/static",
  "embedding_atlas/widget_static"
]
```

Sources: [packages/backend/pyproject.toml:45-61](), [packages/backend/embedding_atlas/widget.py:26]()

---

# Page: Streamlit Component

# Streamlit Component

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/backend/embedding_atlas/data_source.py](packages/backend/embedding_atlas/data_source.py)
- [packages/backend/embedding_atlas/server.py](packages/backend/embedding_atlas/server.py)
- [packages/backend/embedding_atlas/streamlit.py](packages/backend/embedding_atlas/streamlit.py)
- [packages/backend/embedding_atlas/utils.py](packages/backend/embedding_atlas/utils.py)
- [packages/backend/embedding_atlas/widget.py](packages/backend/embedding_atlas/widget.py)
- [packages/backend/src/anywidget/index.ts](packages/backend/src/anywidget/index.ts)

</details>



The Streamlit Component provides integration between Embedding Atlas and Streamlit applications through the `embedding_atlas.streamlit` module. This component enables interactive embedding visualization within data science workflows by embedding the full Embedding Atlas interface into Streamlit apps and returning selection feedback as SQL predicates for further data analysis.

For information about other Python integrations, see the Command Line Tool ([2.1](#2.1)) and Jupyter Widget ([2.2](#2.2)). For web-based integration, see the JavaScript Package ([2.4](#2.4)).

## Installation

The Streamlit component is included with the main embedding-atlas package but requires Streamlit as an additional dependency:

```bash
pip install embedding-atlas streamlit
```

Alternatively, if developing with the repository, Streamlit is included in the dev dependencies:

```bash
pip install embedding-atlas[dev]
```

**Sources**: [packages/backend/pyproject.toml:57]()

## Module Architecture

The Streamlit Component is implemented in the `embedding_atlas.streamlit` module and integrates with core embedding-atlas functionality. It serves as one of three primary Python integration points alongside the CLI and Jupyter widget.

### Streamlit Integration Flow

```mermaid
graph TB
    subgraph "Data Input"
        pandas_df["pandas.DataFrame"]
        text_column["text column"]
        coord_columns["x, y coordinates"]
    end
    
    subgraph "embedding_atlas.projection"
        compute_text_projection["compute_text_projection()"]
        sentence_transformers["sentence-transformers"]
        umap_learn["umap-learn"]
    end
    
    subgraph "embedding_atlas.streamlit" 
        embedding_atlas_func["embedding_atlas()"]
        streamlit_component["Streamlit Component"]
        predicate_generator["SQL predicate generator"]
    end
    
    subgraph "Frontend Components"
        embedding_atlas_webcomp["embedding-atlas web component"]
        webgpu_renderer["WebGPU renderer"]
        table_component["Table component"]
    end
    
    subgraph "Data Interaction"
        user_selection["User selection"]
        sql_predicate["SQL WHERE clause"]
        duckdb_query_df["duckdb.query_df()"]
    end
    
    pandas_df --> compute_text_projection
    text_column --> compute_text_projection
    compute_text_projection --> sentence_transformers
    sentence_transformers --> umap_learn
    umap_learn --> coord_columns
    
    pandas_df --> embedding_atlas_func
    coord_columns --> embedding_atlas_func
    embedding_atlas_func --> streamlit_component
    streamlit_component --> embedding_atlas_webcomp
    
    embedding_atlas_webcomp --> webgpu_renderer
    embedding_atlas_webcomp --> table_component
    
    webgpu_renderer --> user_selection
    table_component --> user_selection
    user_selection --> predicate_generator
    predicate_generator --> sql_predicate
    sql_predicate --> duckdb_query_df
```

**Sources**: [packages/docs/streamlit.md:14-15](), [packages/backend/pyproject.toml:15-31]()

## Core API

The Streamlit Component is centered around the `embedding_atlas.streamlit.embedding_atlas()` function, which creates an interactive visualization widget within a Streamlit application context.

### Function Signature

```python
from embedding_atlas.streamlit import embedding_atlas

value = embedding_atlas(
    df,                    # pandas.DataFrame
    text=None,            # str, optional
    x=None,               # str, optional  
    y=None,               # str, optional
    neighbors=None,       # str, optional
    show_table=True       # bool, optional
)
```

### Parameter Specification

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `df` | `pandas.DataFrame` | Yes | Input data containing text and optional coordinates |
| `text` | `str` | No | Column name containing text data for visualization |
| `x` | `str` | No | Column name for x-axis projection coordinates |
| `y` | `str` | No | Column name for y-axis projection coordinates |
| `neighbors` | `str` | No | Column name containing k-nearest neighbor data |
| `show_table` | `bool` | No | Whether to display the data table component (default: True) |

### Return Value Structure

The function returns a dictionary with selection state information:

```mermaid
graph TD
    subgraph "embedding_atlas() return value"
        return_dict["dict"]
        predicate_key["'predicate': str or None"]
    end
    
    subgraph "Selection Processing"
        value_get["value.get('predicate')"]
        predicate_check["predicate is not None"]
        sql_where["'SELECT * FROM dataframe WHERE ' + predicate"]
    end
    
    subgraph "DuckDB Integration"
        duckdb_query_df["duckdb.query_df()"]
        filtered_df["filtered pandas.DataFrame"]
        st_dataframe["st.dataframe()"]
    end
    
    return_dict --> predicate_key
    predicate_key --> value_get
    value_get --> predicate_check
    predicate_check --> sql_where
    sql_where --> duckdb_query_df
    duckdb_query_df --> filtered_df
    filtered_df --> st_dataframe
```

**Sources**: [packages/docs/streamlit.md:23-27](), [packages/docs/streamlit.md:34-44]()

## Data Processing Integration  

The Streamlit Component integrates with the `embedding_atlas.projection` module for embedding computation and dimensionality reduction preprocessing.

### Projection Pipeline Integration

```mermaid
graph TD
    subgraph "Input Data"
        input_df["pandas.DataFrame"]
        text_col_name["text column name"]
    end
    
    subgraph "embedding_atlas.projection module"
        compute_text_projection_func["compute_text_projection()"]
        sentence_transformers_model["sentence-transformers model"]
        umap_learn_algo["umap-learn algorithm"]
        knn_computation["k-nearest neighbors"]
    end
    
    subgraph "Generated Columns"
        projection_x_col["'projection_x' column"]
        projection_y_col["'projection_y' column"] 
        neighbors_col["'neighbors' column"]
        modified_df["Modified DataFrame"]
    end
    
    subgraph "Streamlit Component"
        embedding_atlas_streamlit["embedding_atlas.streamlit.embedding_atlas()"]
        streamlit_widget["Streamlit widget"]
    end
    
    input_df --> compute_text_projection_func
    text_col_name --> compute_text_projection_func
    
    compute_text_projection_func --> sentence_transformers_model
    sentence_transformers_model --> umap_learn_algo  
    umap_learn_algo --> knn_computation
    
    knn_computation --> projection_x_col
    knn_computation --> projection_y_col
    knn_computation --> neighbors_col
    
    projection_x_col --> modified_df
    projection_y_col --> modified_df
    neighbors_col --> modified_df
    input_df --> modified_df
    
    modified_df --> embedding_atlas_streamlit
    embedding_atlas_streamlit --> streamlit_widget
```

### Dependency Integration

The projection system utilizes key dependencies defined in the project configuration:

| Package | Purpose | Configuration Reference |
|---------|---------|------------------------|
| `sentence-transformers` | Text embedding generation | [packages/backend/pyproject.toml:21]() |
| `umap-learn` | Dimensionality reduction | [packages/backend/pyproject.toml:20]() |
| `pandas` | DataFrame operations | [packages/backend/pyproject.toml:17]() |
| `duckdb` | SQL query processing | [packages/backend/pyproject.toml:26]() |

**Sources**: [packages/docs/streamlit.md:17-20](), [packages/backend/pyproject.toml:15-31]()

## Usage Patterns

The Streamlit component supports multiple usage patterns based on data preparation and visualization requirements.

### Complete Embedding Pipeline

For full text processing with embedding computation and projection:

```python
# Step 1: Import required modules
from embedding_atlas.projection import compute_text_projection
from embedding_atlas.streamlit import embedding_atlas
import duckdb
import streamlit as st

# Step 2: Compute embeddings and projections
compute_text_projection(
    df, 
    text="description",
    x="projection_x", 
    y="projection_y", 
    neighbors="neighbors"
)

# Step 3: Create interactive component
value = embedding_atlas(
    df, 
    text="description",
    x="projection_x", 
    y="projection_y", 
    neighbors="neighbors",
    show_table=True
)

# Step 4: Process selection feedback
predicate = value.get("predicate")
if predicate is not None:
    selection = duckdb.query_df(
        df, "dataframe", 
        "SELECT * FROM dataframe WHERE " + predicate
    )
    st.dataframe(selection)
```

### Pre-computed Coordinates Usage

When projection coordinates are already available:

```mermaid
graph LR
    subgraph "Pre-processed Data"
        existing_df["DataFrame with x, y coords"]
        text_column["text column"]
        x_column["x coordinate column"]
        y_column["y coordinate column"]
    end
    
    subgraph "Direct Component Usage"
        embedding_atlas_call["embedding_atlas(df, text='text', x='x_coord', y='y_coord')"]
        streamlit_rendering["Streamlit rendering"]
    end
    
    existing_df --> embedding_atlas_call
    text_column --> embedding_atlas_call
    x_column --> embedding_atlas_call
    y_column --> embedding_atlas_call
    embedding_atlas_call --> streamlit_rendering
```

### Fallback Mode - Table Only

For datasets without projection coordinates, the component falls back to table-only visualization:

```python
# Minimal usage - no coordinates required
value = embedding_atlas(df)
# Component automatically switches to table and charts only mode
```

```mermaid
graph TD
    subgraph "Input Validation"
        df_input["pandas.DataFrame input"]
        coord_check["x, y parameters check"]
        missing_coords["x=None or y=None"]
    end
    
    subgraph "Fallback Rendering"
        table_only_mode["Table and charts only mode"]
        no_scatter_plot["No scatter plot visualization"]
        data_table_component["Data table component"]
    end
    
    df_input --> coord_check
    coord_check --> missing_coords
    missing_coords --> table_only_mode
    table_only_mode --> no_scatter_plot
    table_only_mode --> data_table_component
```

**Sources**: [packages/docs/streamlit.md:13-28](), [packages/docs/streamlit.md:47-53]()

## Integration Architecture

The component architecture demonstrates how Streamlit applications can leverage the full Embedding Atlas visualization system while maintaining interactive data analysis capabilities.

```mermaid
graph TB
    subgraph "Streamlit Application Layer"
        APP_CODE["Streamlit App Code"]
        ST_COMPONENTS["Streamlit Components"]
        ST_DATAFRAME["st.dataframe()"]
    end
    
    subgraph "Embedding Atlas Integration"
        STREAMLIT_MOD["embedding_atlas.streamlit"]
        PROJECTION_MOD["embedding_atlas.projection"]
        ATLAS_FUNC["embedding_atlas()"]
    end
    
    subgraph "Web Component Layer"
        FRONTEND_COMP["embedding-atlas Web Component"]
        WEBGPU_RENDER["WebGPU Renderer"]
        TABLE_RENDER["Table Renderer"]
    end
    
    subgraph "Data Query Layer"
        DUCKDB_INTEGRATION["DuckDB Integration"]
        SQL_PREDICATE["SQL Predicate Generation"]
        FILTERED_RESULTS["Filtered Results"]
    end
    
    APP_CODE --> ST_COMPONENTS
    ST_COMPONENTS --> STREAMLIT_MOD
    STREAMLIT_MOD --> PROJECTION_MOD
    STREAMLIT_MOD --> ATLAS_FUNC
    
    ATLAS_FUNC --> FRONTEND_COMP
    FRONTEND_COMP --> WEBGPU_RENDER
    FRONTEND_COMP --> TABLE_RENDER
    
    FRONTEND_COMP --> SQL_PREDICATE
    SQL_PREDICATE --> DUCKDB_INTEGRATION
    DUCKDB_INTEGRATION --> FILTERED_RESULTS
    FILTERED_RESULTS --> ST_DATAFRAME
```

**Sources**: [packages/docs/streamlit.md:1-54]()

---

# Page: JavaScript Integration

# JavaScript Integration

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
- [packages/viewer/package.json](packages/viewer/package.json)
- [packages/viewer/src/assets/chart_icons.ts](packages/viewer/src/assets/chart_icons.ts)
- [packages/viewer/src/charts/basic/Markdown.svelte](packages/viewer/src/charts/basic/Markdown.svelte)
- [packages/viewer/src/charts/chart.ts](packages/viewer/src/charts/chart.ts)
- [packages/viewer/src/renderers/messages.ts](packages/viewer/src/renderers/messages.ts)
- [packages/viewer/src/widgets/CodeEditor.svelte](packages/viewer/src/widgets/CodeEditor.svelte)

</details>



This page documents how to integrate the `embedding-atlas` npm package into JavaScript, TypeScript, React, or Svelte applications. It covers package installation, available exports, framework-specific wrappers, and component usage patterns.

For documentation on individual components and their APIs, see [JavaScript API](#6.2). For Python-based deployment modes, see [Command Line Tool](#2.1), [Jupyter Widget](#2.2), or [Streamlit Component](#2.3).

---

## Package Overview

The `embedding-atlas` npm package provides framework-agnostic visualization components that can be integrated into web applications. The package supports three integration modes through conditional exports:

| Export Path | Target Framework | Module Type |
|-------------|-----------------|-------------|
| `embedding-atlas` | Vanilla JS/TS | ES Module |
| `embedding-atlas/react` | React ≥17.0.0 | React Components |
| `embedding-atlas/svelte` | Svelte ≥5.0.0 | Svelte Components |

**Diagram: Package Export Structure**

```mermaid
graph TB
    subgraph "embedding-atlas npm package"
        MainExport["Main Export<br/>'embedding-atlas'<br/>dist/index.js"]
        ReactExport["React Export<br/>'embedding-atlas/react'<br/>dist/react.js"]
        SvelteExport["Svelte Export<br/>'embedding-atlas/svelte'<br/>svelte/index.js"]
    end
    
    subgraph "Internal Packages"
        Component["@embedding-atlas/component<br/>Core EmbeddingView logic"]
        Viewer["@embedding-atlas/viewer<br/>EmbeddingAtlas application"]
        Table["@embedding-atlas/table<br/>Table component"]
        UmapWasm["@embedding-atlas/umap-wasm<br/>Client-side UMAP"]
    end
    
    subgraph "Peer Dependencies"
        Mosaic["@uwdata/mosaic-*<br/>Data coordination"]
        React["react ≥17.0.0<br/>optional"]
        Svelte["svelte ≥5.0.0<br/>optional"]
    end
    
    MainExport --> Component
    MainExport --> Viewer
    MainExport --> Table
    MainExport --> UmapWasm
    
    ReactExport --> Component
    ReactExport --> Viewer
    ReactExport --> Table
    
    SvelteExport --> Component
    SvelteExport --> Viewer
    SvelteExport --> Table
    
    Component --> Mosaic
    Viewer --> Mosaic
    Table --> Mosaic
    
    ReactExport -.optional.-> React
    SvelteExport -.optional.-> Svelte
```

Sources: [packages/embedding-atlas/package.json:45-59](), [README.md:57-71]()

---

## Installation

Install the package via npm:

```bash
npm install embedding-atlas
```

The package declares peer dependencies on Mosaic libraries (`@uwdata/mosaic-core`, `@uwdata/mosaic-spec`, `@uwdata/mosaic-sql`, `@uwdata/vgplot`). These must be installed separately:

```bash
npm install @uwdata/mosaic-core @uwdata/mosaic-spec @uwdata/mosaic-sql @uwdata/vgplot
```

Framework-specific peer dependencies (`react` or `svelte`) are optional and only required when using the corresponding export:

```bash
# For React integration
npm install react

# For Svelte integration  
npm install svelte
```

Sources: [packages/embedding-atlas/package.json:61-76](), [README.md:57-61]()

---

## Available Components

The package exports three primary visualization components:

**Diagram: Component Hierarchy and Data Flow**

```mermaid
graph TB
    subgraph "User Application"
        App["Application Code"]
    end
    
    subgraph "embedding-atlas Components"
        EA["EmbeddingAtlas<br/>Full dashboard application"]
        EV["EmbeddingView<br/>Embedding visualization only"]
        TB["Table<br/>Data table with filtering"]
    end
    
    subgraph "Data Layer"
        Coordinator["Mosaic Coordinator<br/>Query orchestration"]
        DuckDB["DuckDB Engine<br/>WASM or Server"]
        DataSource["Data Source<br/>Parquet/CSV/JSON"]
    end
    
    subgraph "Rendering"
        WebGPU["WebGPU/WebGL2<br/>Point rendering"]
        Charts["Chart System<br/>Histograms, plots"]
    end
    
    App --> EA
    App --> EV
    App --> TB
    
    EA --> EV
    EA --> TB
    EA --> Charts
    
    EV --> Coordinator
    TB --> Coordinator
    Charts --> Coordinator
    
    Coordinator --> DuckDB
    DuckDB --> DataSource
    
    EV --> WebGPU
```

| Component | Purpose | Key Features |
|-----------|---------|--------------|
| `EmbeddingAtlas` | Complete dashboard application | Multi-panel layout, chart registry, search, cross-filtering |
| `EmbeddingView` | Standalone embedding visualization | WebGPU rendering, density maps, labels, interactions |
| `Table` | Interactive data table | Sorting, filtering, pagination, custom cell renderers |

Sources: [README.md:64-71](), [packages/docs/overview.md:16-21]()

---

## Vanilla JavaScript Integration

Import components directly from the main package export:

```javascript
import { EmbeddingAtlas, EmbeddingView, Table } from "embedding-atlas";
```

These exports provide framework-agnostic access to the core components. The components are built using Svelte internally but can be instantiated and controlled through their JavaScript API.

**Typical Usage Pattern:**

```javascript
import { EmbeddingAtlas } from "embedding-atlas";
import { Coordinator } from "@uwdata/mosaic-core";

// Create data coordinator
const coordinator = new Coordinator();

// Mount component
const atlas = new EmbeddingAtlas({
  target: document.getElementById("container"),
  props: {
    coordinator: coordinator,
    tableName: "my_data",
    // ... additional configuration
  }
});

// Update props
atlas.$set({ /* new props */ });

// Cleanup
atlas.$destroy();
```

The main export path [packages/embedding-atlas/package.json:46-49]() resolves to `dist/index.js`, which contains compiled ES modules with TypeScript definitions at `dist/index.d.ts`.

Sources: [packages/embedding-atlas/package.json:46-49](), [README.md:64-65]()

---

## React Integration

The React export provides wrapped components with React-compatible props and lifecycle:

```javascript
import { EmbeddingAtlas, EmbeddingView, Table } from "embedding-atlas/react";
```

**Implementation Details:**

The React wrappers are generated from Svelte components and expose standard React component interfaces. They handle prop updates and cleanup automatically through React's lifecycle.

**Example Component Usage:**

```jsx
import { EmbeddingAtlas } from "embedding-atlas/react";
import { Coordinator } from "@uwdata/mosaic-core";
import { useEffect, useState } from "react";

function MyApp() {
  const [coordinator] = useState(() => new Coordinator());
  
  useEffect(() => {
    // Load data into coordinator
    // ...
  }, [coordinator]);
  
  return (
    <EmbeddingAtlas
      coordinator={coordinator}
      tableName="my_data"
      config={/* ... */}
    />
  );
}
```

The React export path [packages/embedding-atlas/package.json:50-53]() resolves to `dist/react.js` with type definitions at `dist/react.d.ts`. React is declared as an optional peer dependency [packages/embedding-atlas/package.json:66-76](), allowing the package to be installed without React when using other integration modes.

Sources: [packages/embedding-atlas/package.json:50-53](), [packages/embedding-atlas/package.json:66-76](), [README.md:66-68]()

---

## Svelte Integration

The Svelte export provides native Svelte 5 components:

```javascript
import { EmbeddingAtlas, EmbeddingView, Table } from "embedding-atlas/svelte";
```

**Component Structure:**

Svelte components use the native `.svelte` file format and support Svelte 5's runes-based reactivity system. The export path [packages/embedding-atlas/package.json:54-58]() resolves to `svelte/index.js`, which re-exports components from the underlying packages.

**Example Usage:**

```svelte
<script>
  import { EmbeddingAtlas } from "embedding-atlas/svelte";
  import { Coordinator } from "@uwdata/mosaic-core";
  
  let coordinator = new Coordinator();
  
  // Load data
  // ...
</script>

<EmbeddingAtlas
  {coordinator}
  tableName="my_data"
  config={/* ... */}
/>
```

**Diagram: Svelte Component Dependencies**

```mermaid
graph LR
    SvelteApp["User Svelte App"]
    
    EAExport["embedding-atlas/svelte<br/>svelte/index.js"]
    
    ViewerPkg["@embedding-atlas/viewer<br/>Viewer.svelte, EmbeddingAtlas.svelte"]
    ComponentPkg["@embedding-atlas/component<br/>EmbeddingView.svelte"]
    TablePkg["@embedding-atlas/table<br/>Table.svelte"]
    
    SvelteApp --> EAExport
    EAExport --> ViewerPkg
    EAExport --> ComponentPkg
    EAExport --> TablePkg
```

Svelte is declared as an optional peer dependency requiring version ≥5.0.0 [packages/embedding-atlas/package.json:73-75]().

Sources: [packages/embedding-atlas/package.json:54-58](), [packages/embedding-atlas/package.json:73-75](), [README.md:69-71]()

---

## Component Configuration

All components accept a common set of configuration props related to data coordination and visualization settings.

**Diagram: Configuration Flow**

```mermaid
graph TB
    UserConfig["User Configuration<br/>Props object"]
    
    subgraph "Component Props"
        CoordProp["coordinator<br/>Mosaic Coordinator"]
        TableProp["tableName<br/>DuckDB table name"]
        ConfigProp["config<br/>EmbeddingViewConfig"]
        ThemeProp["theme<br/>ChartThemeConfig"]
    end
    
    subgraph "Component Internals"
        Context["ChartContext<br/>Shared context"]
        Cache["ChartContextCache<br/>Intermediate results"]
        Selection["Selection<br/>Cross-filter state"]
    end
    
    subgraph "Rendering"
        Renderer["WebGPU/WebGL2<br/>Renderer"]
        Charts["Chart Views<br/>Histograms, plots"]
        Labels["Label System<br/>Hierarchical display"]
    end
    
    UserConfig --> CoordProp
    UserConfig --> TableProp
    UserConfig --> ConfigProp
    UserConfig --> ThemeProp
    
    CoordProp --> Context
    TableProp --> Context
    ConfigProp --> Context
    ThemeProp --> Context
    
    Context --> Cache
    Context --> Selection
    
    Context --> Renderer
    Context --> Charts
    Context --> Labels
```

### Core Props

| Prop | Type | Description |
|------|------|-------------|
| `coordinator` | `Coordinator` | Mosaic coordinator instance for data queries |
| `tableName` | `string` | Name of the DuckDB table containing data |
| `config` | `EmbeddingViewConfig` | Visualization settings (see Configuration Reference) |
| `theme` | `ChartThemeConfig` | Theme configuration for charts |

### EmbeddingViewConfig Properties

The `EmbeddingViewConfig` interface defines settings for the embedding visualization:

- `x`, `y`: Column names for 2D projection coordinates
- `category`: Column name for categorical coloring
- `densityContours`: Enable density contour rendering
- `highlightSelection`: Enable selection highlighting
- `maxPointsForRendering`: Maximum points to render (default ~100k)
- `labelColumn`: Column for automatic labeling
- Additional properties documented in [Configuration Reference](#6.3)

### ChartContext

The `ChartContext` interface [packages/viewer/src/charts/chart.ts:38-100]() provides shared state and utilities to all chart components:

```typescript
interface ChartContext {
  coordinator: Coordinator;
  table: string;
  id: string;
  columns: ColumnDesc[];
  filter: Selection;
  colorScheme: Readable<"light" | "dark">;
  theme: Readable<ChartThemeConfig | undefined>;
  cache: ChartContextCache;
  persistentCache: { get, set };
  search?: (query: any, mode: string) => void;
  searchModes?: string[];
  searchResult: Readable<...>;
  highlight: Writable<RowID | null>;
  embeddingViewConfig?: EmbeddingViewConfig | null;
  embeddingViewLabels?: Label[] | null;
  tableCellRenderers?: Record<string, CustomCell | "markdown">;
}
```

Sources: [packages/viewer/src/charts/chart.ts:38-100](), [packages/viewer/src/charts/chart.ts:102-153]()

---

## Custom Cell Renderers

The `Table` component supports custom cell renderers for displaying non-standard data types.

### Built-in Renderers

The package includes a `"markdown"` renderer for rendering Markdown content in table cells:

```javascript
{
  tableCellRenderers: {
    "description_column": "markdown"
  }
}
```

### Custom Renderer Interface

Custom renderers can be provided as `CustomCell` objects implementing a renderer class. The renderer pattern is demonstrated in [packages/viewer/src/renderers/messages.ts:65-128]() for displaying chat message arrays:

```typescript
class MessagesRenderer {
  element: HTMLDivElement;
  
  constructor(element: HTMLDivElement, props: { value: any }) {
    this.element = element;
    this.update(props);
  }
  
  update(props: { value: any }) {
    // Render value into this.element
  }
}
```

The renderer receives a container element and must implement `update(props)` to re-render when data changes.

Sources: [packages/viewer/src/charts/chart.ts:99](), [packages/viewer/src/renderers/messages.ts:65-128](), [packages/viewer/src/charts/basic/Markdown.svelte:1-31]()

---

## Code Editor Integration

For applications requiring code editing capabilities, the package includes a `CodeEditor` component [packages/viewer/src/widgets/CodeEditor.svelte:1-252]() built on CodeMirror 6.

**Supported Languages:**

- JSON with schema validation
- JSON5 with schema validation
- SQL with table/column autocomplete
- Markdown with preview

**Usage Pattern:**

```javascript
import { CodeEditor } from "embedding-atlas";

// Configuration
{
  value: "SELECT * FROM table",
  language: "sql",
  colorScheme: "dark",
  sql: {
    table: "my_data",
    columns: [
      { name: "id", type: "INTEGER" },
      { name: "text", type: "VARCHAR" }
    ]
  },
  onChange: (newValue) => { /* handle change */ }
}
```

The editor supports schema-aware autocomplete for JSON [packages/viewer/src/widgets/CodeEditor.svelte:123-128]() and table-aware autocomplete for SQL queries [packages/viewer/src/widgets/CodeEditor.svelte:129-150]().

Sources: [packages/viewer/src/widgets/CodeEditor.svelte:1-252](), [packages/viewer/src/widgets/CodeEditor.svelte:88-191]()

---

## Data Loading

The components require data to be loaded into a DuckDB instance managed by the Mosaic Coordinator. Data can be loaded client-side (using DuckDB-WASM) or from a server endpoint.

**Client-Side Loading Pattern:**

```javascript
import { Coordinator } from "@uwdata/mosaic-core";
import * as duckdb from "@duckdb/duckdb-wasm";

// Initialize coordinator with DuckDB-WASM
const db = await duckdb.createDB();
const coordinator = new Coordinator(db);

// Load data from URL
await coordinator.exec(`
  CREATE TABLE my_data AS 
  SELECT * FROM 'https://example.com/data.parquet'
`);

// Or from local file
await coordinator.exec(`
  CREATE TABLE my_data AS 
  SELECT * FROM read_parquet('data.parquet')
`);
```

**Server-Backed Loading:**

For large datasets, use the FastAPI server mode (see [FastAPI Server Deployment](#2.5)) which handles data loading and query execution server-side. The coordinator connects to the server endpoint instead of a local DuckDB instance.

Sources: [packages/docs/overview.md:5-14]()

---

## Framework-Specific Build Configuration

### Vite Configuration

When using Vite, configure WASM support for client-side UMAP and density clustering:

```javascript
// vite.config.js
import { defineConfig } from 'vite';
import wasm from 'vite-plugin-wasm';

export default defineConfig({
  plugins: [wasm()],
  // ... other config
});
```

The package includes pre-built WASM modules for UMAP [packages/umap-wasm]() and density clustering [packages/density-clustering]() that are loaded on-demand.

### TypeScript Configuration

Enable TypeScript definitions by ensuring `moduleResolution` is set to `bundler` or `node16`:

```json
{
  "compilerOptions": {
    "moduleResolution": "bundler",
    "types": ["vite/client"]
  }
}
```

Type definitions are provided at:
- `dist/index.d.ts` for main export
- `dist/react.d.ts` for React export
- `svelte/index.d.ts` for Svelte export

Sources: [packages/embedding-atlas/package.json:46-58](), [packages/viewer/package.json:74]()

---

## Build Artifacts

The published package structure:

```
embedding-atlas/
├── dist/                  # Compiled ES modules (Vite output)
│   ├── index.js          # Main export
│   ├── index.d.ts        # TypeScript definitions
│   ├── react.js          # React wrappers
│   └── react.d.ts        # React TypeScript definitions
├── svelte/               # Svelte source files
│   ├── index.js          # Svelte exports
│   └── index.d.ts        # Svelte TypeScript definitions
└── package.json          # Package metadata
```

The build process [packages/embedding-atlas/package.json:36-37]() uses Vite to compile TypeScript sources and generate type definitions via `vite-plugin-dts`.

Sources: [packages/embedding-atlas/package.json:41-44](), [packages/embedding-atlas/package.json:34-39]()

---

# Page: FastAPI Server Deployment

# FastAPI Server Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/backend/embedding_atlas/cli.py](packages/backend/embedding_atlas/cli.py)
- [packages/backend/embedding_atlas/data_source.py](packages/backend/embedding_atlas/data_source.py)
- [packages/backend/embedding_atlas/projection.py](packages/backend/embedding_atlas/projection.py)
- [packages/backend/embedding_atlas/server.py](packages/backend/embedding_atlas/server.py)
- [packages/backend/embedding_atlas/streamlit.py](packages/backend/embedding_atlas/streamlit.py)
- [packages/backend/embedding_atlas/utils.py](packages/backend/embedding_atlas/utils.py)
- [packages/backend/embedding_atlas/widget.py](packages/backend/embedding_atlas/widget.py)
- [packages/backend/examples/notebook.ipynb](packages/backend/examples/notebook.ipynb)
- [packages/backend/src/anywidget/index.ts](packages/backend/src/anywidget/index.ts)

</details>



This document covers server-side deployment of Embedding Atlas using the FastAPI framework. It explains the `make_server` function, available endpoints, DuckDB connection modes, query processing, and how the server integrates with the CLI tool.

For information about the CLI tool that launches this server, see [Command Line Tool](#2.1). For details about the Jupyter widget deployment, see [Jupyter Widget](#2.2).

---

## Overview

The FastAPI server provides a web-based interface for Embedding Atlas visualizations. It serves both static frontend files and dynamic data endpoints, supporting multiple DuckDB connection modes for flexible deployment scenarios.

The server is created using the `make_server` function [packages/backend/embedding_atlas/server.py:22-169]() and is typically launched by the CLI tool [packages/backend/embedding_atlas/cli.py:458-466]() via uvicorn.

**Sources:** [packages/backend/embedding_atlas/server.py:1-232](), [packages/backend/embedding_atlas/cli.py:458-466]()

---

## Server Architecture

```mermaid
graph TB
    subgraph "FastAPI Application"
        App["FastAPI app<br/>make_server()"]
        CORS["CORSMiddleware<br/>allow_origins: *"]
        Static["StaticFiles<br/>mount: /"]
    end
    
    subgraph "Data Endpoints"
        Metadata["/data/metadata.json<br/>GET"]
        Dataset["/data/dataset.parquet<br/>GET/HEAD"]
        Query["/data/query<br/>GET/POST"]
        Selection["/data/selection<br/>POST"]
        Cache_Get["/data/cache/{name}<br/>GET"]
        Cache_Post["/data/cache/{name}<br/>POST"]
        Archive["/data/archive.zip<br/>GET"]
    end
    
    subgraph "Data Layer"
        DataSource["DataSource<br/>identifier, dataset, metadata"]
        DuckDB["duckdb.DuckDBPyConnection<br/>make_duckdb_connection()"]
        Executor["ThreadPoolExecutor<br/>concurrent.futures"]
    end
    
    subgraph "Frontend"
        HTML["Static HTML/JS/CSS"]
        Browser["Browser Client"]
    end
    
    App --> CORS
    App --> Static
    App --> Metadata
    App --> Dataset
    App --> Query
    App --> Selection
    App --> Cache_Get
    App --> Cache_Post
    App --> Archive
    
    Metadata --> DataSource
    Dataset --> DataSource
    Query --> DuckDB
    Query --> Executor
    Selection --> DuckDB
    Selection --> Executor
    Cache_Get --> DataSource
    Cache_Post --> DataSource
    Archive --> DataSource
    
    Static --> HTML
    HTML --> Browser
    Browser --> Metadata
    Browser --> Query
```

**Sources:** [packages/backend/embedding_atlas/server.py:22-169]()

---

## Creating a Server

The `make_server` function creates a configured FastAPI application:

```python
def make_server(
    data_source: DataSource,
    static_path: str,
    duckdb_uri: str | None = None,
)
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `data_source` | `DataSource` | Container holding the dataset, metadata, and cache operations [packages/backend/embedding_atlas/data_source.py:13-60]() |
| `static_path` | `str` | Path to frontend static files directory (HTML, JS, CSS) |
| `duckdb_uri` | `str \| None` | DuckDB connection mode: `"wasm"`, `"server"`, or a URI (REST/WebSocket) |

**Example from CLI:**

[packages/backend/embedding_atlas/cli.py:448-458]() creates a `DataSource` and calls `make_server`:

```python
dataset = DataSource(identifier, df, metadata)
app = make_server(dataset, static_path=static, duckdb_uri=duckdb)
uvicorn.run(app, port=new_port, host=host, access_log=False)
```

**Sources:** [packages/backend/embedding_atlas/server.py:22-26](), [packages/backend/embedding_atlas/cli.py:448-466]()

---

## DuckDB Connection Modes

The server supports four DuckDB deployment modes, controlled by the `duckdb_uri` parameter:

### Mode Comparison Table

| Mode | URI Value | Database Location | Query Processing | Use Case |
|------|-----------|-------------------|------------------|----------|
| **WASM** | `"wasm"` or `None` | Browser (WebAssembly) | Client-side | Static deployments, no server queries |
| **Server** | `"server"` | Server (Python) | Server-side via `/data/query` | Default for CLI, server-side queries |
| **REST** | `http://...` | External HTTP server | External server | Multi-server architecture |
| **WebSocket** | `ws://...` | External WebSocket server | External server | Real-time connections |

### Mode Configuration Flow

```mermaid
graph TB
    Start["duckdb_uri parameter"]
    
    CheckWasm{"duckdb_uri == 'wasm'<br/>or None?"}
    CheckServer{"duckdb_uri == 'server'?"}
    CheckHTTP{"starts with 'http'?"}
    CheckWS{"starts with 'ws'?"}
    
    WasmConfig["metadata:<br/>{database: {type: 'wasm', load: true}}"]
    ServerConfig["metadata:<br/>{database: {type: 'rest'}}<br/>create duckdb_connection"]
    RESTConfig["metadata:<br/>{database: {type: 'rest', uri: duckdb_uri, load: true}}"]
    WSConfig["metadata:<br/>{database: {type: 'socket', uri: duckdb_uri, load: true}}"]
    Error["raise ValueError:<br/>'invalid DuckDB uri'"]
    
    Start --> CheckWasm
    CheckWasm -->|Yes| WasmConfig
    CheckWasm -->|No| CheckServer
    CheckServer -->|Yes| ServerConfig
    CheckServer -->|No| CheckHTTP
    CheckHTTP -->|Yes| RESTConfig
    CheckHTTP -->|No| CheckWS
    CheckWS -->|Yes| WSConfig
    CheckWS -->|No| Error
```

**Implementation:** [packages/backend/embedding_atlas/server.py:47-64]() configures metadata based on `duckdb_uri`:

- **WASM mode**: Client downloads `dataset.parquet` and runs queries in browser
- **Server mode**: Creates in-memory DuckDB connection [packages/backend/embedding_atlas/server.py:82-84]() with `make_duckdb_connection`
- **External modes**: Frontend connects to specified URI

**Sources:** [packages/backend/embedding_atlas/server.py:45-85](), [packages/backend/embedding_atlas/server.py:172-176]()

---

## Server Endpoints

### Data Endpoints

#### `/data/metadata.json` (GET)

Returns configuration metadata including database connection settings and visualization properties.

[packages/backend/embedding_atlas/server.py:45-64]()

**Response format:**
```json
{
  "props": { /* EmbeddingAtlasProps */ },
  "database": {
    "type": "wasm" | "rest" | "socket",
    "uri": "optional-external-uri",
    "load": true | false
  }
}
```

#### `/data/dataset.parquet` (GET/HEAD)

Serves the dataset as a Parquet file. Supports HTTP range requests for partial downloads.

[packages/backend/embedding_atlas/server.py:38-43]() uses `mount_bytes` helper to serve content with range support [packages/backend/embedding_atlas/server.py:191-231]().

- **HEAD request**: Returns `Content-Length` and `Content-Type` headers
- **GET request**: Returns full or partial content based on `Range` header

#### `/data/query` (GET/POST)

Executes SQL queries against the DuckDB database (only active in server mode).

[packages/backend/embedding_atlas/server.py:143-156]()

**Request format:**
```json
{
  "sql": "SELECT * FROM dataset WHERE ...",
  "type": "arrow" | "json" | "exec"
}
```

**Response types:**

| Type | Description | Content-Type |
|------|-------------|--------------|
| `arrow` | Returns Apache Arrow IPC stream | `application/octet-stream` |
| `json` | Returns JSON array of records | `application/json` |
| `exec` | Execute without returning data | `application/json` |

Query processing occurs in a thread pool [packages/backend/embedding_atlas/server.py:141]() via `handle_query` [packages/backend/embedding_atlas/server.py:87-107]().

#### `/data/selection` (POST)

Exports the current selection in various formats.

[packages/backend/embedding_atlas/server.py:158-164]()

**Request format:**
```json
{
  "predicate": "column_name > 10 AND category = 'A'",
  "format": "json" | "jsonl" | "csv" | "parquet"
}
```

Implementation uses DuckDB's `COPY ... TO` command [packages/backend/embedding_atlas/server.py:122-127]() to export data to a temporary file, which is then served and deleted.

#### `/data/cache/{name}` (GET/POST)

Stores and retrieves cached data (e.g., computed labels, clusters) per dataset identifier.

[packages/backend/embedding_atlas/server.py:66-75]()

- **POST**: Saves JSON data to cache directory [packages/backend/embedding_atlas/data_source.py:25-28]()
- **GET**: Retrieves cached JSON data or returns 404 [packages/backend/embedding_atlas/data_source.py:30-36]()

Cache path: `~/.cache/embedding_atlas/cache/{identifier}/{name}` [packages/backend/embedding_atlas/data_source.py:23]()

#### `/data/archive.zip` (GET)

Generates a standalone ZIP archive containing the complete visualization.

[packages/backend/embedding_atlas/server.py:77-80]()

Archive contents created by `DataSource.make_archive` [packages/backend/embedding_atlas/data_source.py:38-60]():
- `data/metadata.json` - Modified for static WASM mode
- `data/dataset.parquet` - Full dataset
- `data/cache/*` - Cached computations
- Static frontend files (HTML, JS, CSS)

**Sources:** [packages/backend/embedding_atlas/server.py:38-164](), [packages/backend/embedding_atlas/data_source.py:13-60]()

---

## Query Processing Architecture

```mermaid
graph TB
    subgraph "Client Request"
        Client["Browser/Frontend"]
        RequestGET["GET /data/query?query={...}"]
        RequestPOST["POST /data/query<br/>body: {...}"]
    end
    
    subgraph "FastAPI Handlers"
        GetHandler["@app.get('/data/query')<br/>async get_query()"]
        PostHandler["@app.post('/data/query')<br/>async post_query()"]
    end
    
    subgraph "Execution Layer"
        Executor["ThreadPoolExecutor<br/>run_in_executor()"]
        HandleQuery["handle_query(query)<br/>synchronous function"]
    end
    
    subgraph "Database Layer"
        DuckDBConn["duckdb_connection.cursor()"]
        Execute["cursor.execute(sql)"]
        ResultArrow["result.arrow()"]
        ResultDF["result.df().to_json()"]
    end
    
    subgraph "Response Processing"
        ArrowBytes["arrow_to_bytes()<br/>PyArrow IPC"]
        JSONResponse["JSONResponse"]
        Response206["Response<br/>status_code=206"]
    end
    
    Client --> RequestGET
    Client --> RequestPOST
    RequestGET --> GetHandler
    RequestPOST --> PostHandler
    
    GetHandler --> Executor
    PostHandler --> Executor
    Executor --> HandleQuery
    
    HandleQuery --> DuckDBConn
    DuckDBConn --> Execute
    Execute --> ResultArrow
    Execute --> ResultDF
    
    ResultArrow --> ArrowBytes
    ResultDF --> JSONResponse
    ArrowBytes --> Response206
    
    Response206 --> Client
    JSONResponse --> Client
```

**Key implementation details:**

1. **Async wrapper with sync execution**: FastAPI handlers are async but delegate to synchronous `handle_query` in a thread pool [packages/backend/embedding_atlas/server.py:146-148]() to avoid blocking the event loop during database operations.

2. **Error handling**: Exceptions are caught and returned as 500 responses with error messages [packages/backend/embedding_atlas/server.py:106-107]().

3. **Format switching**: Query response format determined by `type` field [packages/backend/embedding_atlas/server.py:90-105]():
   - `exec`: No data returned, just execute
   - `arrow`: Binary Apache Arrow stream
   - `json`: JSON array of records

**Sources:** [packages/backend/embedding_atlas/server.py:87-156](), [packages/backend/embedding_atlas/utils.py:70-82]()

---

## DuckDB Connection Lifecycle

```mermaid
sequenceDiagram
    participant CLI as cli.py main()
    participant MS as make_server()
    participant MDC as make_duckdb_connection()
    participant DDB as DuckDB
    participant HQ as handle_query()
    
    CLI->>MS: make_server(dataset, static_path, duckdb_uri="server")
    MS->>MS: Check duckdb_uri == "server"
    MS->>MDC: make_duckdb_connection(dataset.dataset)
    MDC->>DDB: duckdb.connect(":memory:")
    MDC->>DDB: con.sql("CREATE TABLE dataset AS (SELECT * FROM df)")
    DDB-->>MDC: connection object
    MDC-->>MS: duckdb_connection
    MS-->>CLI: app
    
    Note over CLI: uvicorn.run(app, port, host)
    
    loop Per Query Request
        HQ->>DDB: duckdb_connection.cursor()
        DDB-->>HQ: cursor
        HQ->>DDB: cursor.execute(sql)
        DDB-->>HQ: result
        HQ->>HQ: Format result (arrow/json)
        HQ-->>HQ: Return response
    end
```

**Connection creation:** [packages/backend/embedding_atlas/server.py:172-176]()

```python
def make_duckdb_connection(df):
    con = duckdb.connect(":memory:")
    _ = df  # used in the query
    con.sql("CREATE TABLE dataset AS (SELECT * FROM df)")
    return con
```

The pandas DataFrame `df` is implicitly referenced in the SQL query - DuckDB can directly query pandas DataFrames by variable name.

**Sources:** [packages/backend/embedding_atlas/server.py:82-84](), [packages/backend/embedding_atlas/server.py:172-176]()

---

## Static File Serving and CORS

### Static Files

Frontend files are mounted at the root path using `StaticFiles` [packages/backend/embedding_atlas/server.py:167]():

```python
app.mount("/", StaticFiles(directory=static_path, html=True))
```

The `html=True` parameter enables serving `index.html` for directory requests. Static path defaults to the bundled frontend [packages/backend/embedding_atlas/cli.py:450-451]() but can be overridden with `--static` CLI option.

### CORS Configuration

The server enables permissive CORS to support development scenarios [packages/backend/embedding_atlas/server.py:30-36]():

| Setting | Value | Purpose |
|---------|-------|---------|
| `allow_origins` | `["*"]` | Allow requests from any origin |
| `allow_methods` | `["*"]` | Allow all HTTP methods |
| `allow_headers` | `["*"]` | Allow all request headers |
| `expose_headers` | `["*"]` | Expose all response headers |

This configuration allows the frontend to be served from a different origin during development or when using custom frontend builds.

**Sources:** [packages/backend/embedding_atlas/server.py:30-36](), [packages/backend/embedding_atlas/server.py:167]()

---

## Range Request Support

The server implements HTTP range requests for efficient partial file downloads, particularly useful for large Parquet files.

### Range Header Parsing

[packages/backend/embedding_atlas/server.py:179-188]() parses `Range: bytes=start-end` headers:

```python
def parse_range_header(request: Request, content_length: int):
    value = request.headers.get("Range")
    if value is not None:
        m = re.match(r"^ *bytes *= *([0-9]+) *- *([0-9]+) *$", value)
        # Returns (start, end+1) tuple or None
```

### mount_bytes Helper

[packages/backend/embedding_atlas/server.py:191-231]() creates endpoints that support range requests:

1. **HEAD handler**: Returns `Content-Length` and `Content-Type`
2. **GET handler**: 
   - No `Range` header: Returns full content with status 200
   - With `Range` header: Returns partial content with status 206 and `Content-Range` header

The content is cached using `@lru_cache(maxsize=1)` [packages/backend/embedding_atlas/server.py:194-196]() to avoid regenerating it on each request.

**Sources:** [packages/backend/embedding_atlas/server.py:179-231]()

---

## Integration with CLI

The CLI tool [packages/backend/embedding_atlas/cli.py:122-467]() orchestrates server creation:

### Server Launch Flow

```mermaid
graph TB
    Start["cli.py main()"]
    LoadData["load_datasets()<br/>Load and combine data files"]
    Projection["compute_*_projection()<br/>Optional: Generate embeddings"]
    CreateID["Add __row_index__ column"]
    MakeProps["make_embedding_atlas_props()<br/>Configure visualization"]
    CreateDS["DataSource(identifier, df, metadata)"]
    MakeServer["make_server(dataset, static, duckdb)"]
    FindPort{"--auto-port?"}
    CheckPort["find_available_port()"]
    RunServer["uvicorn.run(app, port, host)"]
    
    Start --> LoadData
    LoadData --> Projection
    Projection --> CreateID
    CreateID --> MakeProps
    MakeProps --> CreateDS
    CreateDS --> MakeServer
    MakeServer --> FindPort
    FindPort -->|Yes| CheckPort
    FindPort -->|No| RunServer
    CheckPort --> RunServer
```

### Key CLI-Server Interactions

| CLI Component | Server Usage |
|---------------|--------------|
| `--duckdb` option [packages/backend/embedding_atlas/cli.py:234-238]() | Passed as `duckdb_uri` to `make_server` |
| `--static` option [packages/backend/embedding_atlas/cli.py:254]() | Custom frontend path, defaults to bundled [packages/backend/embedding_atlas/cli.py:450-451]() |
| `--port` / `--auto-port` [packages/backend/embedding_atlas/cli.py:245-252]() | Port selection with automatic fallback [packages/backend/embedding_atlas/cli.py:460-465]() |
| `--export-application` [packages/backend/embedding_atlas/cli.py:257-260]() | Generates archive without starting server [packages/backend/embedding_atlas/cli.py:453-456]() |

### Dataset Identifier

The CLI generates a unique identifier for each dataset [packages/backend/embedding_atlas/cli.py:442-446]():

```python
hasher = Hasher()
hasher.update(__version__)
hasher.update(inputs)  # Input file paths
hasher.update(metadata)  # Visualization configuration
identifier = hasher.hexdigest()
```

This identifier is used for cache isolation - different datasets or configurations get separate cache directories.

**Sources:** [packages/backend/embedding_atlas/cli.py:330-466](), [packages/backend/embedding_atlas/server.py:22-26]()

---

## Production Deployment Considerations

### Server Configuration

- **Host binding**: Use `--host 0.0.0.0` to accept external connections [packages/backend/embedding_atlas/cli.py:240-242]()
- **Port selection**: Automatic port finding enabled by default [packages/backend/embedding_atlas/cli.py:248-252]()
- **Access logs**: Disabled by default [packages/backend/embedding_atlas/cli.py:466]() for cleaner output

### DuckDB Mode Selection

| Scenario | Recommended Mode | Rationale |
|----------|------------------|-----------|
| Small datasets (<10MB) | `wasm` | Fast client-side queries, no server load |
| Large datasets (>100MB) | `server` | Server-side filtering reduces data transfer |
| Multiple concurrent users | `server` | Share database connection, reduce memory |
| Static hosting (S3, CDN) | `wasm` | No server required, export with `--export-application` |

### Performance Optimization

1. **Thread pool sizing**: Default `ThreadPoolExecutor` [packages/backend/embedding_atlas/server.py:141]() uses system defaults; consider configuring `max_workers` for high concurrency
2. **Content caching**: Parquet file cached in memory [packages/backend/embedding_atlas/server.py:194-196]()
3. **Range requests**: Enable efficient streaming of large files [packages/backend/embedding_atlas/server.py:179-231]()

**Sources:** [packages/backend/embedding_atlas/cli.py:240-466](), [packages/backend/embedding_atlas/server.py:141]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [packages/backend/embedding_atlas/__init__.py](packages/backend/embedding_atlas/__init__.py)
- [packages/embedding-atlas/package.json](packages/embedding-atlas/package.json)
- [packages/viewer/src/assets/icons.ts](packages/viewer/src/assets/icons.ts)

</details>



This document provides a technical overview of the embedding-atlas system architecture, covering the high-level design decisions, component interactions, and data flow patterns that enable scalable interactive visualization of large embedding datasets.

This page focuses on the overall system design and component relationships. For detailed package structure information, see [Monorepo Structure](#3.1). For implementation details of specific subsystems, see [Frontend Architecture](#3.2), [Backend Architecture](#3.3), [Data Processing Pipeline](#3.4), and [WebAssembly Integration](#3.5).

## System Overview

Embedding Atlas is architected as a distributed system with multiple deployment targets, built from a single monorepo. The system provides both Python and JavaScript interfaces while leveraging WebAssembly for high-performance algorithms.

### Core Architecture Layers

```mermaid
graph TB
    subgraph "User Interface Layer"
        CLI["embedding-atlas CLI<br/>packages/backend"]
        JUPYTER["EmbeddingAtlasWidget<br/>packages/backend"]
        STREAMLIT["streamlit_component<br/>packages/backend"]
        NPM["embedding-atlas npm<br/>packages/embedding-atlas"]
    end
    
    subgraph "Application Layer"
        VIEWER["EmbeddingAtlas<br/>packages/viewer"]
        COMPONENT["EmbeddingView<br/>packages/component"]
        TABLE["Table<br/>packages/table"]
    end
    
    subgraph "Computation Layer"
        UMAP_WASM["umap.wasm<br/>packages/umap-wasm"]
        DENSITY_WASM["density-clustering.wasm<br/>packages/density-clustering"]
        PYTHON_BACKEND["FastAPI server<br/>packages/backend"]
    end
    
    subgraph "Data Layer"
        DUCKDB["DuckDB database<br/>packages/backend"]
        MOSAIC["Mosaic queries<br/>packages/component"]
    end
    
    CLI --> PYTHON_BACKEND
    JUPYTER --> PYTHON_BACKEND
    STREAMLIT --> PYTHON_BACKEND
    NPM --> VIEWER
    NPM --> COMPONENT
    NPM --> TABLE
    
    VIEWER --> COMPONENT
    VIEWER --> TABLE
    COMPONENT --> UMAP_WASM
    COMPONENT --> DENSITY_WASM
    COMPONENT --> MOSAIC
    
    PYTHON_BACKEND --> DUCKDB
    MOSAIC --> DUCKDB
    
    style CLI fill:#e8f5e8
    style JUPYTER fill:#e8f5e8
    style STREAMLIT fill:#e8f5e8
    style NPM fill:#e1f5fe
```

Sources: [package.json:3-12](), [README.md:104-120](), [packages/docs/overview.md:7-21]()

## Data Processing Architecture

The system implements a multi-stage data processing pipeline that transforms raw datasets into interactive visualizations through embedding generation, dimensionality reduction, and clustering.

### Data Flow Pipeline

```mermaid
graph LR
    subgraph "Input Sources"
        PARQUET["*.parquet files"]
        CSV["*.csv files"] 
        HF_DATASETS["Hugging Face datasets"]
        UPLOAD["Browser file upload"]
    end
    
    subgraph "Python Processing"
        CLI_TOOL["embedding_atlas.cli"]
        EMBED_GEN["sentence_transformers"]
        PROJ_CALC["umap-learn"]
        CLUSTER_CALC["density clustering"]
    end
    
    subgraph "Data Storage"
        DUCKDB_FILE["data.duckdb"]
        STATIC_FILES["Static web assets"]
    end
    
    subgraph "Web Serving"
        FASTAPI["FastAPI application"]
        UVICORN["Uvicorn server"]
    end
    
    subgraph "Frontend Processing"
        MOSAIC_CLIENT["MosaicClient"]
        UMAP_JS["createUMAP()"]
        DENSITY_JS["findClusters()"]
        WEBGPU["WebGPU renderer"]
    end
    
    PARQUET --> CLI_TOOL
    CSV --> CLI_TOOL
    HF_DATASETS --> CLI_TOOL
    UPLOAD --> MOSAIC_CLIENT
    
    CLI_TOOL --> EMBED_GEN
    EMBED_GEN --> PROJ_CALC
    PROJ_CALC --> CLUSTER_CALC
    CLUSTER_CALC --> DUCKDB_FILE
    
    DUCKDB_FILE --> FASTAPI
    STATIC_FILES --> FASTAPI
    FASTAPI --> UVICORN
    
    UVICORN --> MOSAIC_CLIENT
    MOSAIC_CLIENT --> UMAP_JS
    MOSAIC_CLIENT --> DENSITY_JS
    UMAP_JS --> WEBGPU
    DENSITY_JS --> WEBGPU
```

Sources: [packages/backend/](), [packages/component/](), [packages/umap-wasm/](), [packages/density-clustering/]()

## Component Interaction Architecture

The frontend components form a coordinated system where data selection and filtering propagate across multiple views through Mosaic's coordinated view framework.

### Component Communication Pattern

```mermaid
graph TB
    subgraph "EmbeddingAtlas Component"
        ATLAS["EmbeddingAtlas<br/>packages/viewer"]
    end
    
    subgraph "Core Components"
        EMBEDDING_VIEW["EmbeddingView<br/>packages/component"]
        EMBEDDING_MOSAIC["EmbeddingViewMosaic<br/>packages/component"]
        TABLE_COMP["Table<br/>packages/table"]
    end
    
    subgraph "Mosaic Coordination"
        MOSAIC_CORE["MosaicClient"]
        SELECTION["Selection state"]
        FILTERING["Filter state"]
    end
    
    subgraph "Rendering Engine"
        WEBGPU_RENDERER["WebGPU renderer"]
        CANVAS_LAYER["Canvas layers"]
        INTERACTION["Interaction handlers"]
    end
    
    subgraph "Algorithm Integration"
        UMAP_WORKER["UMAP Web Worker"]
        DENSITY_WORKER["Clustering Web Worker"]
    end
    
    ATLAS --> EMBEDDING_VIEW
    ATLAS --> EMBEDDING_MOSAIC
    ATLAS --> TABLE_COMP
    
    EMBEDDING_VIEW --> MOSAIC_CORE
    EMBEDDING_MOSAIC --> MOSAIC_CORE
    TABLE_COMP --> MOSAIC_CORE
    
    MOSAIC_CORE --> SELECTION
    MOSAIC_CORE --> FILTERING
    SELECTION --> WEBGPU_RENDERER
    FILTERING --> WEBGPU_RENDERER
    
    EMBEDDING_VIEW --> WEBGPU_RENDERER
    WEBGPU_RENDERER --> CANVAS_LAYER
    WEBGPU_RENDERER --> INTERACTION
    
    EMBEDDING_VIEW --> UMAP_WORKER
    EMBEDDING_VIEW --> DENSITY_WORKER
```

Sources: [packages/viewer/](), [packages/component/](), [packages/table/]()

## WebAssembly Integration Architecture

High-performance algorithms are implemented in WebAssembly to enable real-time computation in the browser, with Web Workers providing non-blocking execution.

### WASM Module Architecture

```mermaid
graph TB
    subgraph "Source Languages"
        RUST_CODE["Rust source<br/>packages/density-clustering/src"]
        CPP_CODE["C++ source<br/>packages/umap-wasm/src"]
    end
    
    subgraph "External Libraries"
        UMAPPP["umappp library"]
        KNNCOLLE["knncolle library"]
        EIGEN["Eigen library"]
        HNSWLIB["hnswlib library"]
    end
    
    subgraph "Build Tools"
        WASM_PACK["wasm-pack"]
        EMSCRIPTEN["Emscripten toolchain"]
    end
    
    subgraph "WASM Outputs"
        DENSITY_WASM["density_clustering.wasm"]
        UMAP_WASM_MODULE["umap_wasm.wasm"]
        DENSITY_JS["density_clustering.js"]
        UMAP_JS_BINDINGS["umap_wasm.js"]
    end
    
    subgraph "JavaScript Interface"
        FIND_CLUSTERS["findClusters()"]
        CREATE_UMAP["createUMAP()"]
        CREATE_KNN["createKNN()"]
    end
    
    subgraph "Web Worker Integration"
        DENSITY_WORKER_IMPL["Density clustering worker"]
        UMAP_WORKER_IMPL["UMAP projection worker"]
    end
    
    RUST_CODE --> WASM_PACK
    CPP_CODE --> EMSCRIPTEN
    CPP_CODE --> UMAPPP
    CPP_CODE --> KNNCOLLE
    CPP_CODE --> EIGEN
    CPP_CODE --> HNSWLIB
    
    WASM_PACK --> DENSITY_WASM
    WASM_PACK --> DENSITY_JS
    EMSCRIPTEN --> UMAP_WASM_MODULE
    EMSCRIPTEN --> UMAP_JS_BINDINGS
    
    DENSITY_JS --> FIND_CLUSTERS
    UMAP_JS_BINDINGS --> CREATE_UMAP
    UMAP_JS_BINDINGS --> CREATE_KNN
    
    FIND_CLUSTERS --> DENSITY_WORKER_IMPL
    CREATE_UMAP --> UMAP_WORKER_IMPL
    CREATE_KNN --> UMAP_WORKER_IMPL
```

Sources: [packages/density-clustering/](), [packages/umap-wasm/](), [packages/docs/develop.md:36-39]()

## Deployment Architecture

The system supports multiple deployment modes through different build targets, each optimized for specific use cases and environments.

### Build and Distribution Pipeline

```mermaid
graph TB
    subgraph "Source Repository"
        MONOREPO["Monorepo<br/>package.json workspaces"]
    end
    
    subgraph "Build Processes"
        NPM_BUILD["npm run build<br/>scripts/build.sh"]
        WASM_BUILD["WASM compilation<br/>Emscripten + wasm-pack"]
        PYTHON_BUILD["Python package build<br/>uv + setuptools"]
        DOCS_BUILD["VitePress build<br/>packages/docs"]
    end
    
    subgraph "Distribution Artifacts"
        NPM_PACKAGE["embedding-atlas@npm"]
        PYTHON_PACKAGE["embedding-atlas@PyPI"]
        GITHUB_PAGES["Documentation site"]
        DEMO_DATA["Demo datasets"]
    end
    
    subgraph "Deployment Targets"
        NPM_REGISTRY["npm registry"]
        PYPI_REGISTRY["PyPI registry"]
        GH_PAGES_HOSTING["GitHub Pages"]
    end
    
    subgraph "CI/CD Pipeline"
        GITHUB_ACTIONS[".github/workflows/ci.yml"]
        VERSION_TAGS["Git tags vX.Y.Z"]
        AUTO_DEPLOY["Automated deployment"]
    end
    
    MONOREPO --> NPM_BUILD
    MONOREPO --> WASM_BUILD
    MONOREPO --> PYTHON_BUILD
    MONOREPO --> DOCS_BUILD
    
    NPM_BUILD --> NPM_PACKAGE
    PYTHON_BUILD --> PYTHON_PACKAGE
    DOCS_BUILD --> GITHUB_PAGES
    DOCS_BUILD --> DEMO_DATA
    
    NPM_PACKAGE --> NPM_REGISTRY
    PYTHON_PACKAGE --> PYPI_REGISTRY
    GITHUB_PAGES --> GH_PAGES_HOSTING
    
    GITHUB_ACTIONS --> NPM_BUILD
    GITHUB_ACTIONS --> PYTHON_BUILD
    GITHUB_ACTIONS --> DOCS_BUILD
    VERSION_TAGS --> AUTO_DEPLOY
    AUTO_DEPLOY --> NPM_REGISTRY
    AUTO_DEPLOY --> PYPI_REGISTRY
```

Sources: [package.json:14-18](), [packages/docs/develop.md:74-79](), [.github/workflows/ci.yml]()

## Performance Architecture

The system is designed for scalability with multiple performance optimization strategies operating at different layers of the stack.

| Layer | Optimization Strategy | Implementation |
|-------|----------------------|----------------|
| **Computation** | WebAssembly algorithms | `umap.wasm`, `density-clustering.wasm` |
| **Rendering** | WebGPU with WebGL2 fallback | GPU-accelerated point rendering |
| **Data Transfer** | Efficient serialization | Parquet, DuckDB, Arrow |
| **Concurrency** | Web Workers | Non-blocking algorithm execution |
| **Memory** | Streaming queries | Mosaic pagination, lazy loading |
| **Caching** | Browser storage | IndexedDB for computed projections |

The architecture supports datasets up to several million points through these combined optimizations, with graceful degradation on less capable hardware.

Sources: [README.md:19-20](), [packages/component/](), [packages/umap-wasm/](), [packages/density-clustering/]()

---

# Page: Monorepo Structure

# Monorepo Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [packages/backend/embedding_atlas/__init__.py](packages/backend/embedding_atlas/__init__.py)
- [packages/embedding-atlas/package.json](packages/embedding-atlas/package.json)
- [packages/viewer/src/assets/icons.ts](packages/viewer/src/assets/icons.ts)

</details>



This document describes the organization of packages within the Embedding Atlas monorepo and their interdependencies. The monorepo contains both JavaScript/TypeScript frontend packages and Python backend packages, with a unified build system coordinating across both ecosystems.

For information about the build system and CI/CD processes, see [Build System and CI/CD](#5.1). For details about individual package configurations, see [Package References](#6).

## Workspace Organization

The Embedding Atlas project uses npm workspaces to manage multiple interconnected packages within a single repository. The root workspace defines ten distinct packages that serve different roles in the overall system architecture.

### Root Workspace Configuration

The monorepo structure is defined in the root `package.json` with npm workspaces configuration. The workspace array declares all child packages that npm should manage:

```mermaid
graph TB
    subgraph "Root: @embedding-atlas/workspace"
        ROOT["package.json<br/>workspaces config"]
    end
    
    subgraph "Core Frontend Packages"
        UTILS["@embedding-atlas/utils<br/>packages/utils"]
        COMPONENT["@embedding-atlas/component<br/>packages/component"]
        VIEWER["@embedding-atlas/viewer<br/>packages/viewer"]
        TABLE["@embedding-atlas/table<br/>packages/table"]
    end
    
    subgraph "WebAssembly Modules"
        UMAP["@embedding-atlas/umap-wasm<br/>packages/umap-wasm"]
        DENSITY["@embedding-atlas/density-clustering<br/>packages/density-clustering"]
    end
    
    subgraph "Published Package"
        ATLAS_NPM["embedding-atlas<br/>packages/embedding-atlas"]
    end
    
    subgraph "Backend & Documentation"
        BACKEND["@embedding-atlas/backend<br/>packages/backend"]
        EXAMPLES["@embedding-atlas/examples<br/>packages/examples"]
        DOCS["@embedding-atlas/docs<br/>packages/docs"]
    end
    
    ROOT --> UTILS
    ROOT --> COMPONENT
    ROOT --> VIEWER
    ROOT --> TABLE
    ROOT --> UMAP
    ROOT --> DENSITY
    ROOT --> ATLAS_NPM
    ROOT --> BACKEND
    ROOT --> EXAMPLES
    ROOT --> DOCS
```

**Workspace Structure**

The workspace configuration is located at [package.json:4-14](), which declares all ten packages. The lockfile at [package-lock.json:8-19]() reflects the resolved workspace structure.

## Package Categories and Dependencies

The monorepo packages fall into distinct categories based on their functionality and target deployment environments.

### Frontend Package Dependencies

The frontend packages form a dependency hierarchy where higher-level packages consume lower-level components. The published `embedding-atlas` package aggregates functionality from internal packages:

```mermaid
graph TD
    subgraph "External: @uwdata Libraries"
        MOSAIC_CORE["@uwdata/mosaic-core<br/>Data coordination"]
        MOSAIC_SPEC["@uwdata/mosaic-spec<br/>Specification parser"]
        MOSAIC_SQL["@uwdata/mosaic-sql<br/>SQL query builder"]
        VGPLOT["@uwdata/vgplot<br/>Visualization grammar"]
    end
    
    subgraph "External: UI Frameworks"
        SVELTE["svelte<br/>^5.43.3"]
        D3["d3-* libraries<br/>Data utilities"]
    end
    
    subgraph "Internal: WebAssembly"
        UMAP_WASM["@embedding-atlas/umap-wasm<br/>C++ UMAP via Emscripten"]
        DENSITY_WASM["@embedding-atlas/density-clustering<br/>Rust via wasm-pack"]
    end
    
    subgraph "Internal: Core Packages"
        UTILS["@embedding-atlas/utils<br/>Shared utilities"]
        COMPONENT["@embedding-atlas/component<br/>Core visualization"]
        TABLE["@embedding-atlas/table<br/>Table component"]
        VIEWER["@embedding-atlas/viewer<br/>Svelte application"]
    end
    
    subgraph "Published Package"
        ATLAS_PKG["embedding-atlas<br/>Public API surface"]
    end
    
    VIEWER --> COMPONENT
    VIEWER --> TABLE  
    VIEWER --> UMAP_WASM
    VIEWER --> DENSITY_WASM
    VIEWER --> SVELTE
    VIEWER --> D3
    VIEWER --> VGPLOT
    
    COMPONENT --> UTILS
    COMPONENT --> UMAP_WASM
    COMPONENT --> DENSITY_WASM
    COMPONENT --> MOSAIC_CORE
    COMPONENT --> MOSAIC_SPEC
    
    TABLE --> MOSAIC_SQL
    TABLE --> UTILS
    
    ATLAS_PKG --> VIEWER
    ATLAS_PKG --> COMPONENT
    ATLAS_PKG --> TABLE
```

**Frontend Package Dependency Graph**

This graph shows how packages reference each other in their `package.json` files. The published `embedding-atlas` package at [packages/embedding-atlas/package.json:78-80]() depends on the internal packages, while the `viewer` package consumes both UI components and WASM modules.

Sources: [package.json:4-14](), [packages/embedding-atlas/package.json:78-80](), [package-lock.json:652-683]()

### Package Scope and Naming

The monorepo uses a consistent naming strategy with the `@embedding-atlas` npm scope for internal packages. All packages except the publicly published `embedding-atlas` use the scoped naming convention:

| Package Directory | npm Package Name | Visibility | Purpose |
|------------------|------------------|------------|---------|
| `packages/utils` | `@embedding-atlas/utils` | Private | Shared utilities |
| `packages/component` | `@embedding-atlas/component` | Private | Core UI components |
| `packages/viewer` | `@embedding-atlas/viewer` | Private | Main application |
| `packages/table` | `@embedding-atlas/table` | Private | Data table components |
| `packages/umap-wasm` | `@embedding-atlas/umap-wasm` | Private | UMAP WebAssembly (C++) |
| `packages/density-clustering` | `@embedding-atlas/density-clustering` | Private | Density clustering WebAssembly (Rust) |
| `packages/embedding-atlas` | `embedding-atlas` | Public | Published npm package |
| `packages/backend` | `@embedding-atlas/backend` | Private | Python backend & CLI |
| `packages/examples` | `@embedding-atlas/examples` | Private | Usage examples |
| `packages/docs` | `@embedding-atlas/docs` | Private | VitePress documentation |

Sources: [package.json:4-14](), [package-lock.json:652-683]()

## Inter-Package Relationships

The packages maintain specific dependency relationships that enable modular development while ensuring consistent functionality across the system.

### Development Dependencies vs Runtime Dependencies

The monorepo uses a specific dependency management strategy to separate build-time dependencies from runtime requirements. The published `embedding-atlas` package demonstrates this pattern:

```mermaid
graph TB
    subgraph "embedding-atlas package.json"
        PKG["embedding-atlas"]
    end
    
    subgraph "peerDependencies (>=0.19.0)"
        MOSAIC_CORE_PEER["@uwdata/mosaic-core"]
        MOSAIC_SPEC_PEER["@uwdata/mosaic-spec"]  
        MOSAIC_SQL_PEER["@uwdata/mosaic-sql"]
        VGPLOT_PEER["@uwdata/vgplot"]
        REACT_PEER["react (optional)<br/>>=17.0.0"]
        SVELTE_PEER["svelte (optional)<br/>>=5.0.0"]
    end
    
    subgraph "devDependencies (workspace packages)"
        COMPONENT_DEV["@embedding-atlas/component: *"]
        VIEWER_DEV["@embedding-atlas/viewer: *"]
        TABLE_DEV["@embedding-atlas/table: *"]
        UMAP_DEV["@embedding-atlas/umap-wasm: *"]
        VITE_DEV["vite: ^7.0.6"]
        TS_DEV["typescript: ^5.9.2"]
    end
    
    subgraph "dependencies (empty)"
        EMPTY["No direct dependencies"]
    end
    
    PKG -.->|"runtime (peer)"| MOSAIC_CORE_PEER
    PKG -.->|"runtime (peer)"| MOSAIC_SPEC_PEER
    PKG -.->|"runtime (peer)"| MOSAIC_SQL_PEER
    PKG -.->|"runtime (peer)"| VGPLOT_PEER
    PKG -.->|"runtime (optional)"| REACT_PEER
    PKG -.->|"runtime (optional)"| SVELTE_PEER
    
    PKG -->|"build time"| COMPONENT_DEV
    PKG -->|"build time"| VIEWER_DEV
    PKG -->|"build time"| TABLE_DEV
    PKG -->|"build time"| UMAP_DEV
    PKG -->|"build time"| VITE_DEV
    PKG -->|"build time"| TS_DEV
    
    PKG --> EMPTY
```

**Package Dependency Types in embedding-atlas**

The `dependencies` object is intentionally empty at [packages/embedding-atlas/package.json:60](). All functionality is provided through:
- **peerDependencies**: Runtime libraries that consumers must provide ([packages/embedding-atlas/package.json:61-68]())
- **devDependencies**: Build-time workspace packages and tooling ([packages/embedding-atlas/package.json:77-87]())

This pattern allows the published package to avoid bundling duplicate copies of shared libraries while maintaining access to internal package code during development.

Sources: [packages/embedding-atlas/package.json:60-87]()

### Workspace Linking

The monorepo uses npm workspace features to enable cross-package dependencies through symbolic linking. When `npm ci` is run, npm creates symlinks in `node_modules/` that point to the physical package directories:

```mermaid
graph TB
    subgraph "node_modules/@embedding-atlas/"
        NM_ROOT["node_modules/"]
        NM_UTILS["@embedding-atlas/utils"]
        NM_COMPONENT["@embedding-atlas/component"]
        NM_VIEWER["@embedding-atlas/viewer"]
        NM_TABLE["@embedding-atlas/table"]
        NM_UMAP["@embedding-atlas/umap-wasm"]
        NM_DENSITY["@embedding-atlas/density-clustering"]
        NM_BACKEND["@embedding-atlas/backend"]
        NM_EXAMPLES["@embedding-atlas/examples"]
    end
    
    subgraph "Physical Package Directories"
        PKG_UTILS["packages/utils/"]
        PKG_COMPONENT["packages/component/"]
        PKG_VIEWER["packages/viewer/"]
        PKG_TABLE["packages/table/"]
        PKG_UMAP["packages/umap-wasm/"]
        PKG_DENSITY["packages/density-clustering/"]
        PKG_BACKEND["packages/backend/"]
        PKG_EXAMPLES["packages/examples/"]
    end
    
    NM_ROOT --> NM_UTILS
    NM_ROOT --> NM_COMPONENT
    NM_ROOT --> NM_VIEWER
    NM_ROOT --> NM_TABLE
    NM_ROOT --> NM_UMAP
    NM_ROOT --> NM_DENSITY
    NM_ROOT --> NM_BACKEND
    NM_ROOT --> NM_EXAMPLES
    
    NM_UTILS -.->|"symlink"| PKG_UTILS
    NM_COMPONENT -.->|"symlink"| PKG_COMPONENT
    NM_VIEWER -.->|"symlink"| PKG_VIEWER
    NM_TABLE -.->|"symlink"| PKG_TABLE
    NM_UMAP -.->|"symlink"| PKG_UMAP
    NM_DENSITY -.->|"symlink"| PKG_DENSITY
    NM_BACKEND -.->|"symlink"| PKG_BACKEND
    NM_EXAMPLES -.->|"symlink"| PKG_EXAMPLES
```

**Workspace Symlink Structure**

Each workspace package is registered in the lockfile with `"link": true` ([package-lock.json:652-683]()). This enables packages to import from each other using their package names (e.g., `import { ... } from '@embedding-atlas/component'`) without requiring npm publish.

Sources: [package-lock.json:652-683]()

## Build System Integration

The monorepo coordinates builds across multiple package types through a unified script interface defined at the root level.

### Build Coordination

The root `package.json` defines build scripts that coordinate across all packages:

```mermaid
graph LR
    subgraph "Root Scripts"
        BUILD_SCRIPT["./scripts/build.sh"]
        FORMAT_CHECK["prettier -c ."]
    end
    
    subgraph "Package Build Targets"
        VIEWER_BUILD["packages/viewer: vite build"]
        COMPONENT_BUILD["packages/component: build"]
        TABLE_BUILD["packages/table: build"]
        UMAP_BUILD["packages/umap-wasm: build"]
        DENSITY_BUILD["packages/density-clustering: wasm-pack build"]
        BACKEND_BUILD["packages/backend: python build"]
        DOCS_BUILD["packages/docs: vitepress build"]
        EXAMPLES_BUILD["packages/examples: build"]
    end
    
    BUILD_SCRIPT --> VIEWER_BUILD
    BUILD_SCRIPT --> COMPONENT_BUILD
    BUILD_SCRIPT --> TABLE_BUILD
    BUILD_SCRIPT --> UMAP_BUILD
    BUILD_SCRIPT --> DENSITY_BUILD
    BUILD_SCRIPT --> BACKEND_BUILD
    BUILD_SCRIPT --> DOCS_BUILD
    BUILD_SCRIPT --> EXAMPLES_BUILD
```

**Unified Build System**
Sources: [package.json:14-17]()

The build system handles JavaScript/TypeScript compilation through Vite, WebAssembly compilation through wasm-pack and Emscripten, and Python packaging, ensuring all packages are built with compatible tooling and output formats suitable for their respective deployment targets.

Sources: [package.json:1-22](), [package-lock.json:1-21](), [packages/viewer/package.json:1-67]()

---

# Page: Frontend Architecture

# Frontend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package-lock.json](package-lock.json)
- [packages/embedding-atlas/package.json](packages/embedding-atlas/package.json)
- [packages/viewer/package.json](packages/viewer/package.json)
- [packages/viewer/src/assets/chart_icons.ts](packages/viewer/src/assets/chart_icons.ts)
- [packages/viewer/src/charts/basic/Markdown.svelte](packages/viewer/src/charts/basic/Markdown.svelte)
- [packages/viewer/src/charts/basic/types.ts](packages/viewer/src/charts/basic/types.ts)
- [packages/viewer/src/charts/chart.ts](packages/viewer/src/charts/chart.ts)
- [packages/viewer/src/charts/chart_types.ts](packages/viewer/src/charts/chart_types.ts)
- [packages/viewer/src/renderers/messages.ts](packages/viewer/src/renderers/messages.ts)
- [packages/viewer/src/widgets/CodeEditor.svelte](packages/viewer/src/widgets/CodeEditor.svelte)

</details>



## Purpose and Scope

This document describes the frontend architecture of Embedding Atlas, including the package hierarchy, framework abstraction strategy, component system, and chart registry. It covers how the codebase organizes frontend packages and provides a consistent API across React, Svelte, and vanilla JavaScript frameworks.

For information about the rendering pipeline and GPU-based visualization, see [Rendering Pipeline](#3.6). For backend integration and data processing, see [Backend Architecture](#3.3).

---

## Package Hierarchy

The frontend is organized as a layered architecture with clear dependencies between packages. The packages build on each other to provide progressively higher-level abstractions.

### Package Dependency Structure

```mermaid
graph TB
    Utils["@embedding-atlas/utils<br/>Shared utilities"]
    Component["@embedding-atlas/component<br/>Core visualization components<br/>EmbeddingView, WebGPU renderer"]
    Viewer["@embedding-atlas/viewer<br/>Application layer<br/>Charts, layouts, widgets"]
    Table["@embedding-atlas/table<br/>Table component"]
    UmapWasm["@embedding-atlas/umap-wasm<br/>C++ UMAP via WASM"]
    DensityClustering["@embedding-atlas/density-clustering<br/>Rust clustering via WASM"]
    EmbeddingAtlas["embedding-atlas<br/>Main npm package<br/>Framework wrappers"]
    
    Utils --> Component
    Component --> Viewer
    Table --> Viewer
    UmapWasm --> Viewer
    DensityClustering --> Viewer
    Utils --> Table
    
    Component --> EmbeddingAtlas
    Viewer --> EmbeddingAtlas
    Table --> EmbeddingAtlas
    UmapWasm --> EmbeddingAtlas
    
    style Component fill:#f9f9f9
    style Viewer fill:#f9f9f9
    style EmbeddingAtlas fill:#e8e8e8
```

**Sources:** [package-lock.json:1-27](), [packages/embedding-atlas/package.json:1-89](), [packages/viewer/package.json:1-76]()

### Package Responsibilities

| Package | Purpose | Key Exports |
|---------|---------|-------------|
| `@embedding-atlas/utils` | Shared utility functions | Common helpers, type definitions |
| `@embedding-atlas/component` | Core visualization engine | `EmbeddingView`, `EmbeddingViewImpl`, GPU renderers |
| `@embedding-atlas/table` | Data table component | Table rendering with custom cells |
| `@embedding-atlas/viewer` | Application and chart system | `Viewer.svelte`, chart types, layouts |
| `@embedding-atlas/umap-wasm` | UMAP projection | WebAssembly UMAP implementation |
| `@embedding-atlas/density-clustering` | Density clustering | Rust-based clustering via WASM |
| `embedding-atlas` | Main package | Framework wrappers, unified API |

The main `embedding-atlas` package serves as the distribution package, providing framework-specific wrappers around the lower-level packages.

**Sources:** [package-lock.json:8-19](), [packages/embedding-atlas/package.json:78-81]()

---

## Framework Abstraction

The `embedding-atlas` package provides three export paths to support different frontend frameworks while maintaining a single implementation of core components.

### Export Structure

```mermaid
graph LR
    subgraph "embedding-atlas package"
        MainExport["./dist/index.js<br/>Vanilla JS exports"]
        ReactExport["./dist/react.js<br/>React wrapper"]
        SvelteExport["./svelte/index.js<br/>Native Svelte components"]
    end
    
    subgraph "Underlying Implementation"
        Component["@embedding-atlas/component"]
        Viewer["@embedding-atlas/viewer"]
    end
    
    Component --> MainExport
    Viewer --> MainExport
    Component --> ReactExport
    Viewer --> ReactExport
    Component --> SvelteExport
    Viewer --> SvelteExport
    
    subgraph "User Applications"
        VanillaApp["Vanilla JS<br/>import from 'embedding-atlas'"]
        ReactApp["React<br/>import from 'embedding-atlas/react'"]
        SvelteApp["Svelte<br/>import from 'embedding-atlas/svelte'"]
    end
    
    MainExport --> VanillaApp
    ReactExport --> ReactApp
    SvelteExport --> SvelteApp
```

**Sources:** [packages/embedding-atlas/package.json:45-58]()

### Package Exports Configuration

The package uses conditional exports to provide framework-specific entry points:

```typescript
// From package.json exports field
{
  ".": {
    "types": "./dist/index.d.ts",
    "default": "./dist/index.js"
  },
  "./react": {
    "types": "./dist/react.d.ts",
    "default": "./dist/react.js"
  },
  "./svelte": {
    "types": "./svelte/index.d.ts",
    "svelte": "./svelte/index.js",
    "default": "./svelte/index.js"
  }
}
```

The React export provides wrapper components that adapt Svelte components to React's component model. The Svelte export provides native Svelte 5 components with full runes support. The default export provides vanilla JavaScript functions and classes that can be used without a framework.

**Sources:** [packages/embedding-atlas/package.json:45-58]()

### Peer Dependencies

The package declares optional peer dependencies for framework-specific features:

| Dependency | Version | Optional | Purpose |
|-----------|---------|----------|---------|
| `react` | >=17.0.0 | Yes | Required only for `embedding-atlas/react` |
| `svelte` | >=5.0.0 | Yes | Required only for `embedding-atlas/svelte` |
| `@uwdata/mosaic-core` | >=0.19.0 | No | Data coordination |
| `@uwdata/mosaic-spec` | >=0.19.0 | No | Specification system |
| `@uwdata/mosaic-sql` | >=0.19.0 | No | SQL query generation |
| `@uwdata/vgplot` | >=0.19.0 | No | Plotting library |

**Sources:** [packages/embedding-atlas/package.json:61-76]()

---

## Component Architecture

The frontend uses **Svelte 5** as its primary component framework. All core components are implemented in Svelte and compiled for use in other frameworks through the wrapper layer.

### Svelte 5 Runes System

The codebase extensively uses Svelte 5's runes system for reactivity:

- **`$props()`**: Declare component properties with type safety
- **`$state()`**: Create reactive state variables
- **`$derived`**: Compute derived values that update automatically
- **`$effect`**: Run side effects that respond to state changes
- **`$effect.pre()`**: Run effects before DOM updates

Example from `Markdown.svelte`:

```typescript
let { spec, width, height, mode, onSpecChange }: ChartViewProps<MarkdownSpec, {}> = $props();
```

**Sources:** [packages/viewer/src/charts/basic/Markdown.svelte:11]()

### Component Hierarchy

```mermaid
graph TB
    ViewerApp["Viewer.svelte<br/>Application Root"]
    
    subgraph "Layout Components"
        Dashboard["Dashboard.svelte<br/>Grid-based layout"]
        ListLayout["List.svelte<br/>Responsive list"]
    end
    
    subgraph "Chart Components"
        ChartView["ChartView.svelte<br/>Chart container"]
        Embedding["Embedding.svelte"]
        CountPlot["CountPlot.svelte"]
        Table["Table.svelte"]
        Markdown["Markdown.svelte"]
        ContentViewer["ContentViewer.svelte"]
        Predicates["Predicates.svelte"]
    end
    
    subgraph "Widget Components"
        CodeEditor["CodeEditor.svelte<br/>CodeMirror wrapper"]
        Input["Input.svelte"]
        Container["Container.svelte"]
    end
    
    ViewerApp --> Dashboard
    ViewerApp --> ListLayout
    Dashboard --> ChartView
    ListLayout --> ChartView
    ChartView --> Embedding
    ChartView --> CountPlot
    ChartView --> Table
    ChartView --> Markdown
    ChartView --> ContentViewer
    ChartView --> Predicates
    
    Markdown --> CodeEditor
    Markdown --> Input
    Markdown --> Container
```

**Sources:** [packages/viewer/src/charts/chart_types.ts:5-13]()

---

## Chart System

The chart system uses a **registry pattern** to support extensible chart types. Charts are registered with the system and can be instantiated dynamically based on specifications.

### Chart Type Registry

```mermaid
graph TB
    Registry["chartTypes: Record<string, ChartComponent><br/>Global chart registry"]
    
    subgraph "Registration"
        RegisterFunc["registerChartType(type, component, options)"]
    end
    
    subgraph "Lookup"
        FindFunc["findChartComponent(spec)"]
    end
    
    subgraph "Built-in Chart Types"
        CountPlot["'count-plot' → CountPlot.svelte"]
        Embedding["'embedding' → Embedding.svelte"]
        Table["'table' → Table.svelte"]
        Markdown["'markdown' → Markdown.svelte"]
        ContentViewer["'content-viewer' → ContentViewer.svelte"]
        Predicates["'predicates' → Predicates.svelte"]
        Builder["'builder' → Builder.svelte"]
    end
    
    RegisterFunc --> Registry
    Registry --> FindFunc
    
    CountPlot --> RegisterFunc
    Embedding --> RegisterFunc
    Table --> RegisterFunc
    Markdown --> RegisterFunc
    ContentViewer --> RegisterFunc
    Predicates --> RegisterFunc
    Builder --> RegisterFunc
```

**Sources:** [packages/viewer/src/charts/chart_types.ts:34-59]()

### Chart Registration API

The registration system provides functions to register chart types and builders:

```typescript
// Register a chart type
registerChartType(type: string, component: ChartComponent, options?: ChartTypeOptions)

// Register a chart builder
registerChartBuilder<Spec, T extends readonly UIElement[]>(builder: ChartBuilderDescription<Spec, T>)

// Find chart component by spec
findChartComponent(spec: any): ChartComponent
```

Built-in chart types are registered during module initialization:

```typescript
registerChartType("count-plot", CountPlot);
registerChartType("embedding", Embedding);
registerChartType("predicates", Predicates);
registerChartType("table", Table);
registerChartType("markdown", Markdown, { supportsEditMode: true });
registerChartType("content-viewer", ContentViewer);
```

**Sources:** [packages/viewer/src/charts/chart_types.ts:38-88]()

### ChartViewProps Interface

All chart components receive a standardized set of props defined by `ChartViewProps<Spec, State>`:

| Property | Type | Description |
|----------|------|-------------|
| `context` | `ChartContext` | Shared context including coordinator, table, filter |
| `width` | `number?` | Optional width constraint |
| `height` | `number?` | Optional height constraint |
| `spec` | `Spec` | Chart specification (JSON-serializable) |
| `state` | `State` | Interaction state (ephemeral) |
| `mode` | `"view" \| "edit"` | Display mode |
| `onStateChange` | `Function` | State update callback |
| `onSpecChange` | `Function` | Spec update callback |

**Sources:** [packages/viewer/src/charts/chart.ts:103-153]()

### ChartContext Interface

The `ChartContext` provides shared resources to all charts:

```mermaid
graph LR
    subgraph "ChartContext"
        Coordinator["coordinator: Coordinator<br/>Mosaic coordinator"]
        Table["table: string<br/>Data table name"]
        ID["id: string<br/>Row ID column"]
        Columns["columns: ColumnDesc[]<br/>Table schema"]
        Filter["filter: Selection<br/>Global filter"]
        ColorScheme["colorScheme: Readable<'light' | 'dark'>"]
        Theme["theme: Readable<ChartThemeConfig>"]
        Cache["cache: ChartContextCache"]
        PersistentCache["persistentCache: { get, set }"]
        Search["search?: Function"]
        SearchResult["searchResult: Readable<...>"]
        Highlight["highlight: Writable<RowID | null>"]
    end
    
    subgraph "Chart Component"
        ChartImpl["Chart Implementation"]
    end
    
    Coordinator --> ChartImpl
    Filter --> ChartImpl
    ColorScheme --> ChartImpl
    Theme --> ChartImpl
    Cache --> ChartImpl
```

**Sources:** [packages/viewer/src/charts/chart.ts:38-100]()

### Chart Builders

Chart builders provide a declarative way to create charts from field selections:

```typescript
interface ChartBuilderDescription<Spec, T> {
  icon: string;
  description: string;
  ui: T;  // Array of UI elements
  create: (values: any, context: ChartContext) => Spec | undefined;
  preview?: boolean;
}
```

Example builder registration:

```typescript
registerChartBuilder({
  icon: "chart-h-bar",
  description: "Create a count plot of a field",
  ui: [
    { field: { key: "x", label: "Field", types: ["number", "string", "string[]"], required: true } },
  ] as const,
  create: ({ x }): CountPlotSpec | undefined => ({
    title: x.name,
    type: "count-plot",
    data: { field: x.name },
  }),
});
```

**Sources:** [packages/viewer/src/charts/chart_types.ts:102-123]()

---

## Widget System

The viewer package provides reusable widget components that are used across different chart types.

### CodeEditor Widget

The `CodeEditor.svelte` component wraps **CodeMirror 6** with support for multiple languages:

```mermaid
graph TB
    CodeEditor["CodeEditor.svelte<br/>Svelte wrapper component"]
    
    subgraph "CodeMirror Setup"
        BasicExt["basicExtensions()<br/>Line numbers, history, etc."]
        LanguageExt["Language Extensions<br/>JSON, SQL, Markdown"]
        ThemeExt["Theme Extensions<br/>oneDark for dark mode"]
    end
    
    subgraph "Supported Languages"
        JSON["JSON with schema validation<br/>jsonSchema()"]
        JSON5["JSON5 with schema<br/>json5Schema()"]
        SQL["SQL with completion<br/>sql({ dialect: PostgreSQL })"]
        Markdown["Markdown<br/>markdown()"]
    end
    
    CodeEditor --> BasicExt
    CodeEditor --> LanguageExt
    CodeEditor --> ThemeExt
    
    LanguageExt --> JSON
    LanguageExt --> JSON5
    LanguageExt --> SQL
    LanguageExt --> Markdown
```

The component provides props for language-specific features:

```typescript
interface Props {
  value?: string | null;
  colorScheme?: "light" | "dark";
  language?: string;
  class?: string | null;
  
  json?: { schema?: any };
  sql?: { table?: string; columns?: { name: string; type: string }[] };
  
  onChange?: (value: string) => void;
}
```

**Sources:** [packages/viewer/src/widgets/CodeEditor.svelte:44-191](), [packages/viewer/src/widgets/CodeEditor.svelte:195-212]()

### Rendering Utilities

The `renderers` directory provides specialized rendering utilities:

- **`messages.ts`**: Renders chat-like message arrays with role-based formatting
- **`markdown.ts`**: Converts markdown to HTML using the `marked` library
- **`json.ts`**: Safe JSON serialization with fallback formatting

The `MessagesRenderer` class handles complex message structures with text and image content:

```typescript
class MessagesRenderer {
  element: HTMLDivElement;
  constructor(element: HTMLDivElement, props: { value: any })
  update(props: { value: any })
}
```

**Sources:** [packages/viewer/src/renderers/messages.ts:65-128]()

---

## Build and Distribution

### Build Pipeline

```mermaid
graph LR
    subgraph "Source Files"
        SvelteSrc["*.svelte<br/>Svelte components"]
        TSSrc["*.ts<br/>TypeScript code"]
        WGSLSrc["*.wgsl<br/>GPU shaders"]
    end
    
    subgraph "Build Tools"
        Vite["Vite<br/>Module bundler"]
        SveltePlugin["@sveltejs/vite-plugin-svelte<br/>Svelte compiler"]
        DtsPlugin["vite-plugin-dts<br/>TypeScript declarations"]
        WasmPlugin["vite-plugin-wasm<br/>WASM support"]
    end
    
    subgraph "Output Artifacts"
        JSBundle["distlib/*.js<br/>JavaScript bundles"]
        DTS["distlib/*.d.ts<br/>Type declarations"]
        Svelte["svelte/*.svelte<br/>Compiled components"]
    end
    
    SvelteSrc --> SveltePlugin
    TSSrc --> Vite
    WGSLSrc --> Vite
    
    SveltePlugin --> Vite
    DtsPlugin --> Vite
    WasmPlugin --> Vite
    
    Vite --> JSBundle
    Vite --> DTS
    SveltePlugin --> Svelte
```

**Sources:** [packages/viewer/package.json:8](), [packages/viewer/package.json:48-74]()

### Build Script

The viewer package uses a multi-stage build process:

```bash
# Download DuckDB extensions
uv run python scripts/download_duckdb_extensions.py

# Build application bundle
vite build

# Build library exports
vite build --config vite.config.lib.js
```

The build produces:
- Application artifacts in `dist/` (standalone viewer application)
- Library exports in `distlib/` (for consumption by `embedding-atlas` package)

**Sources:** [packages/viewer/package.json:8]()

### TypeScript Configuration

The packages use TypeScript with strict type checking enabled:

```json
{
  "compilerOptions": {
    "strict": true,
    "noImplicitAny": true,
    "moduleResolution": "bundler"
  }
}
```

Type declarations are generated via `vite-plugin-dts` and exported alongside JavaScript bundles.

**Sources:** [packages/embedding-atlas/package.json:82-86](), [packages/viewer/package.json:64-73]()

---

## Summary

The frontend architecture of Embedding Atlas achieves several key design goals:

1. **Layered Abstraction**: Clear separation between core visualization (`@embedding-atlas/component`), application logic (`@embedding-atlas/viewer`), and distribution layer (`embedding-atlas`)

2. **Framework Flexibility**: Support for React, Svelte, and vanilla JavaScript through a single implementation with framework-specific wrappers

3. **Extensible Chart System**: Registry-based architecture allows new chart types to be added without modifying core code

4. **Type Safety**: Comprehensive TypeScript coverage with generated type declarations for all exported APIs

5. **Modern Build Pipeline**: Vite-based build system with support for Svelte 5, WASM modules, and GPU shaders

The architecture enables the package to serve multiple user personas (see [User Guides](#2)) while maintaining a single, cohesive codebase.

---

# Page: Backend Architecture

# Backend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/backend/embedding_atlas/cli.py](packages/backend/embedding_atlas/cli.py)
- [packages/backend/embedding_atlas/data_source.py](packages/backend/embedding_atlas/data_source.py)
- [packages/backend/embedding_atlas/projection.py](packages/backend/embedding_atlas/projection.py)
- [packages/backend/embedding_atlas/server.py](packages/backend/embedding_atlas/server.py)
- [packages/backend/embedding_atlas/streamlit.py](packages/backend/embedding_atlas/streamlit.py)
- [packages/backend/embedding_atlas/utils.py](packages/backend/embedding_atlas/utils.py)
- [packages/backend/embedding_atlas/version.py](packages/backend/embedding_atlas/version.py)
- [packages/backend/embedding_atlas/widget.py](packages/backend/embedding_atlas/widget.py)
- [packages/backend/examples/notebook.ipynb](packages/backend/examples/notebook.ipynb)
- [packages/backend/pyproject.toml](packages/backend/pyproject.toml)
- [packages/backend/src/anywidget/index.ts](packages/backend/src/anywidget/index.ts)
- [packages/backend/start.sh](packages/backend/start.sh)
- [packages/backend/uv.lock](packages/backend/uv.lock)
- [packages/viewer/src/constants.ts](packages/viewer/src/constants.ts)

</details>



This document describes the Python backend architecture of embedding-atlas, which provides the CLI tool, data processing pipeline, and web server that powers the visualization system. For information about the TypeScript frontend components, see [Frontend Architecture](#3.2). For details on the overall data flow, see [Data Processing Pipeline](#3.4).

## System Overview

The backend is a Python package that serves as both a command-line application and a web server. It handles data ingestion from multiple sources, computes embeddings and projections using machine learning models, and serves the processed data through a FastAPI-based web server integrated with DuckDB for high-performance queries.

```mermaid
graph TB
    subgraph "CLI Layer"
        CLI_MAIN["main()"] 
        LOAD_DATA["load_datasets()"]
        FIND_PORT["find_available_port()"]
    end
    
    subgraph "Data Sources"
        HF_DATA["Hugging Face Datasets"]
        LOCAL_FILES["Local Files (Parquet/CSV)"]
        BROWSER_UPLOAD["Browser Upload"]
    end
    
    subgraph "Processing Layer"
        PROJECTION_MODULE["projection.py"]
        COMPUTE_TEXT["compute_text_projection()"]
        COMPUTE_IMAGE["compute_image_projection()"]
        COMPUTE_VECTOR["compute_vector_projection()"]
        PROJECTION_CLASS["Projection class"]
    end
    
    subgraph "ML/Compute Layer"
        SENTENCE_T["SentenceTransformer"]
        UMAP_ALGO["UMAP algorithm"]
        TRANSFORMERS["Transformers pipeline"]
    end
    
    subgraph "Storage Layer"
        CACHE_SYS["Projection Cache"]
        DUCKDB["DuckDB instance"]
        DATA_SOURCE["DataSource class"]
    end
    
    subgraph "Server Layer"
        FASTAPI_APP["FastAPI application"]
        UVICORN["Uvicorn ASGI server"]
        STATIC_FILES["Static file serving"]
    end
    
    CLI_MAIN --> LOAD_DATA
    LOAD_DATA --> HF_DATA
    LOAD_DATA --> LOCAL_FILES
    
    CLI_MAIN --> PROJECTION_MODULE
    PROJECTION_MODULE --> COMPUTE_TEXT
    PROJECTION_MODULE --> COMPUTE_IMAGE
    PROJECTION_MODULE --> COMPUTE_VECTOR
    
    COMPUTE_TEXT --> SENTENCE_T
    COMPUTE_IMAGE --> TRANSFORMERS
    COMPUTE_TEXT --> UMAP_ALGO
    COMPUTE_IMAGE --> UMAP_ALGO
    COMPUTE_VECTOR --> UMAP_ALGO
    
    PROJECTION_CLASS --> CACHE_SYS
    
    CLI_MAIN --> DATA_SOURCE
    DATA_SOURCE --> DUCKDB
    
    CLI_MAIN --> FASTAPI_APP
    FASTAPI_APP --> UVICORN
    FASTAPI_APP --> STATIC_FILES
```

Sources: [packages/backend/embedding_atlas/cli.py](), [packages/backend/embedding_atlas/projection.py](), [packages/backend/pyproject.toml]()

## Command Line Interface

The CLI serves as the primary entry point and orchestrates the entire backend system. The `main()` function in `cli.py` handles argument parsing, data loading, processing coordination, and server startup.

### Core CLI Functions

| Function | Purpose | Location |
|----------|---------|----------|
| `main()` | Primary CLI entry point with Click decorators | [packages/backend/embedding_atlas/cli.py:102-348]() |
| `load_datasets()` | Loads and concatenates data from multiple sources | [packages/backend/embedding_atlas/cli.py:52-73]() |
| `determine_and_load_data()` | Routes data loading based on source type | [packages/backend/embedding_atlas/cli.py:35-49]() |
| `find_available_port()` | Discovers available network ports | [packages/backend/embedding_atlas/cli.py:93-99]() |

### Data Source Detection and Loading

```mermaid
graph LR
    INPUT["Input String"] --> DETECT["determine_and_load_data()"]
    
    DETECT --> HF_CHECK{"Hugging Face format?"}
    HF_CHECK -->|Yes| HF_LOADER["load_huggingface_data()"]
    HF_CHECK -->|No| FILE_LOADER["load_pandas_data()"]
    
    HF_LOADER --> DATAFRAME["pandas.DataFrame"]
    FILE_LOADER --> DATAFRAME
    
    DATAFRAME --> CONCAT["load_datasets() concatenation"]
    CONCAT --> SAMPLE{"--sample specified?"}
    SAMPLE -->|Yes| SAMPLING["df.sample()"]
    SAMPLE -->|No| FINAL["Final DataFrame"]
    SAMPLING --> FINAL
```

The CLI automatically detects data source types and routes to appropriate loaders. Hugging Face datasets are identified by the pattern `dataset_name/config_name` or by the `hf://datasets/` prefix.

Sources: [packages/backend/embedding_atlas/cli.py:35-73]()

## Projection and Embedding System

The projection system handles the computation of high-dimensional embeddings and their reduction to 2D coordinates for visualization. This is implemented in `projection.py` with a caching layer for expensive computations.

### Projection Class Structure

```mermaid
classDiagram
    class Projection {
        +np.ndarray projection
        +np.ndarray knn_indices
        +np.ndarray knn_distances
        +exists(path) bool
        +save(path, value) void
        +load(path) Projection
    }
    
    class ProjectionFunctions {
        +compute_text_projection()
        +compute_image_projection()
        +compute_vector_projection()
        +_projection_for_texts()
        +_projection_for_images()
        +_run_umap()
    }
    
    ProjectionFunctions --> Projection : creates
    Projection --> "Cache Files" : serializes to
```

### Embedding Computation Pipeline

The system supports three types of embedding computation:

1. **Text Embeddings**: Uses `SentenceTransformer` models with configurable batch sizes
2. **Image Embeddings**: Uses `transformers` pipeline with vision models
3. **Vector Projections**: Processes pre-computed embeddings

```mermaid
graph TD
    INPUT_DATA["Input Data"] --> TEXT_CHECK{"Text Column?"}
    INPUT_DATA --> IMAGE_CHECK{"Image Column?"}
    INPUT_DATA --> VECTOR_CHECK{"Vector Column?"}
    
    TEXT_CHECK -->|Yes| SENTENCE_T["SentenceTransformer.encode()"]
    IMAGE_CHECK -->|Yes| VISION_PIPE["Transformers pipeline"]
    VECTOR_CHECK -->|Yes| NUMPY_STACK["np.stack()"]
    
    SENTENCE_T --> HIDDEN_VECS["Hidden Vectors"]
    VISION_PIPE --> HIDDEN_VECS
    NUMPY_STACK --> HIDDEN_VECS
    
    HIDDEN_VECS --> KNN_COMP["nearest_neighbors()"]
    HIDDEN_VECS --> UMAP_TRANS["UMAP.fit_transform()"]
    
    KNN_COMP --> PROJECTION_OBJ["Projection object"]
    UMAP_TRANS --> PROJECTION_OBJ
    
    PROJECTION_OBJ --> CACHE_SAVE["Cache save"]
    PROJECTION_OBJ --> DF_UPDATE["DataFrame update"]
```

Sources: [packages/backend/embedding_atlas/projection.py:64-323]()

### Caching System

Projections are cached based on content hashes to avoid recomputing expensive operations. The cache includes three files per projection:
- `.projection.npy`: 2D coordinates
- `.knn_indices.npy`: Nearest neighbor indices  
- `.knn_distances.npy`: Nearest neighbor distances

Sources: [packages/backend/embedding_atlas/projection.py:21-61]()

## Data Management Architecture

The backend uses a multi-layered data management approach combining pandas for processing, DuckDB for querying, and a `DataSource` abstraction for serving.

### Data Source Abstraction

```mermaid
graph TB
    subgraph "Data Layer"
        PANDAS_DF["pandas.DataFrame"]
        METADATA["Metadata dict"]
        IDENTIFIER["Content hash identifier"]
    end
    
    subgraph "DataSource Class"
        DATA_SOURCE["DataSource(identifier, df, metadata)"]
        MAKE_ARCHIVE["make_archive()"]
    end
    
    subgraph "Storage Systems" 
        DUCKDB_CONN["DuckDB connection"]
        ZIP_EXPORT["ZIP export"]
        HASHER["Hasher utility"]
    end
    
    PANDAS_DF --> DATA_SOURCE
    METADATA --> DATA_SOURCE
    IDENTIFIER --> DATA_SOURCE
    
    DATA_SOURCE --> DUCKDB_CONN
    DATA_SOURCE --> MAKE_ARCHIVE
    MAKE_ARCHIVE --> ZIP_EXPORT
    
    HASHER --> IDENTIFIER
```

The `DataSource` class encapsulates data with metadata and provides methods for export and integration with the query engine.

Sources: [packages/backend/embedding_atlas/cli.py:310-330]()

## Web Server Architecture

The backend serves the frontend application and provides data access through a FastAPI-based web server with DuckDB integration for high-performance querying.

### Server Components

```mermaid
graph TB
    subgraph "Server Configuration"
        MAKE_SERVER["make_server()"]
        STATIC_PATH["static_path parameter"]  
        DUCKDB_URI["duckdb_uri parameter"]
    end
    
    subgraph "FastAPI Application"
        FASTAPI_APP["FastAPI instance"]
        STATIC_ROUTES["Static file routes"]
        API_ROUTES["Data API routes"]
    end
    
    subgraph "ASGI Layer"
        UVICORN_SERVER["uvicorn.run()"]
        HOST_CONFIG["host configuration"]
        PORT_CONFIG["port configuration"]
    end
    
    subgraph "Data Integration"
        DUCKDB_BACKEND["DuckDB backend"]
        MOSAIC_COMPAT["Mosaic compatibility"]
    end
    
    MAKE_SERVER --> FASTAPI_APP
    STATIC_PATH --> STATIC_ROUTES
    DUCKDB_URI --> DUCKDB_BACKEND
    
    FASTAPI_APP --> UVICORN_SERVER
    HOST_CONFIG --> UVICORN_SERVER
    PORT_CONFIG --> UVICORN_SERVER
    
    API_ROUTES --> DUCKDB_BACKEND
    DUCKDB_BACKEND --> MOSAIC_COMPAT
```

### Server Startup Flow

The server startup process includes port detection, application configuration, and service initialization:

1. **Port Discovery**: `find_available_port()` searches for available ports starting from the specified port
2. **Application Creation**: `make_server()` creates the FastAPI application with static file serving
3. **DuckDB Integration**: Database connection established based on `--duckdb` parameter
4. **Frontend Serving**: Static files served from the specified directory

Sources: [packages/backend/embedding_atlas/cli.py:340-348]()

## Dependencies and Integration Points

The backend integrates with several key external systems and libraries:

### Core Dependencies

| Library | Purpose | Integration Point |
|---------|---------|-------------------|
| `fastapi` | Web framework | Server creation and routing |
| `uvicorn` | ASGI server | Production server runtime |
| `duckdb` | Query engine | Data access and analytics |
| `pandas` | Data processing | DataFrame operations |
| `umap-learn` | Dimensionality reduction | Projection computation |
| `sentence-transformers` | Text embeddings | Text processing pipeline |
| `transformers` | ML models | Image processing pipeline |

### External Service Integration

```mermaid
graph LR
    subgraph "External Services"
        HF_HUB["Hugging Face Hub"]
        HF_DATASETS["Hugging Face Datasets"]
    end
    
    subgraph "Backend Integration"
        MODEL_LOADING["Model loading"]
        DATASET_LOADING["Dataset loading"] 
        CACHE_MGMT["Cache management"]
    end
    
    HF_HUB --> MODEL_LOADING
    HF_DATASETS --> DATASET_LOADING
    MODEL_LOADING --> CACHE_MGMT
    DATASET_LOADING --> CACHE_MGMT
```

Sources: [packages/backend/pyproject.toml:15-31]()

## Configuration and Deployment

The backend supports flexible configuration through CLI arguments and environment detection:

### Deployment Modes

1. **Development Mode**: Local serving with auto-port detection
2. **Export Mode**: Standalone ZIP generation with `--export-application`
3. **Production Mode**: Custom static paths and host configurations

### DuckDB Integration Modes

- `wasm`: Client-side DuckDB execution in browser
- `server`: Server-side DuckDB with query proxying  
- Custom URI: WebSocket connection to external DuckDB instance

Sources: [packages/backend/embedding_atlas/cli.py:178-182]()

---

# Page: Data Processing Pipeline

# Data Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/backend/embedding_atlas/cli.py](packages/backend/embedding_atlas/cli.py)
- [packages/backend/embedding_atlas/projection.py](packages/backend/embedding_atlas/projection.py)
- [packages/backend/embedding_atlas/version.py](packages/backend/embedding_atlas/version.py)
- [packages/backend/examples/notebook.ipynb](packages/backend/examples/notebook.ipynb)
- [packages/backend/pyproject.toml](packages/backend/pyproject.toml)
- [packages/backend/start.sh](packages/backend/start.sh)
- [packages/backend/uv.lock](packages/backend/uv.lock)
- [packages/docs/.gitignore](packages/docs/.gitignore)
- [packages/docs/generate_assets.sh](packages/docs/generate_assets.sh)
- [packages/docs/generate_demo_data.py](packages/docs/generate_demo_data.py)
- [packages/viewer/src/constants.ts](packages/viewer/src/constants.ts)

</details>



This document describes the data processing pipeline that transforms raw data into embedding projections for visualization in embedding-atlas. The pipeline is implemented primarily in the `Projection` class and related functions, handling the complete flow from text/image/vector inputs through embedding generation, dimensionality reduction, and caching.

For information about the frontend rendering components, see [Component System](4). For backend server architecture, see [Backend Architecture](3.3).

## Overview

The data processing pipeline consists of several stages that transform high-dimensional embeddings into 2D projections suitable for visualization. The core pipeline is implemented in the `projection.py` module and supports three input types: raw text, pre-computed vectors, and images. All processing includes intelligent caching and k-nearest neighbor computation for interactive exploration.

### Pipeline Architecture

```mermaid
graph TD
    subgraph "Input Types"
        TEXT["Raw Text"]
        VECTORS["Pre-computed Vectors"] 
        IMAGES["Image Data"]
    end
    
    subgraph "Embedding Generation"
        SENTENCE_TRANSFORMER["SentenceTransformer.encode()"]
        HF_PIPELINE["HuggingFace pipeline()"]
        DIRECT_VECTORS["Direct vector processing"]
    end
    
    subgraph "Core Processing"
        CACHE_CHECK["Hasher.hexdigest() cache lookup"]
        RUN_UMAP["_run_umap()"]
        NEAREST_NEIGHBORS["umap.nearest_neighbors()"]
        UMAP_FIT_TRANSFORM["UMAP.fit_transform()"]
    end
    
    subgraph "Output Storage"
        PROJECTION_CLASS["Projection dataclass"]
        NUMPY_SAVE["np.save() cache files"]
        DATAFRAME_UPDATE["DataFrame column updates"]
    end
    
    TEXT --> SENTENCE_TRANSFORMER
    IMAGES --> HF_PIPELINE
    VECTORS --> DIRECT_VECTORS
    
    SENTENCE_TRANSFORMER --> CACHE_CHECK
    HF_PIPELINE --> CACHE_CHECK
    DIRECT_VECTORS --> CACHE_CHECK
    
    CACHE_CHECK --> RUN_UMAP
    RUN_UMAP --> NEAREST_NEIGHBORS
    RUN_UMAP --> UMAP_FIT_TRANSFORM
    
    NEAREST_NEIGHBORS --> PROJECTION_CLASS
    UMAP_FIT_TRANSFORM --> PROJECTION_CLASS
    
    PROJECTION_CLASS --> NUMPY_SAVE
    PROJECTION_CLASS --> DATAFRAME_UPDATE
```

**Sources**: [packages/backend/embedding_atlas/projection.py:12-61](), [packages/backend/embedding_atlas/projection.py:202-249](), [packages/backend/embedding_atlas/projection.py:251-306](), [packages/backend/embedding_atlas/projection.py:309-355]()

## Data Input Types and Processing

The pipeline supports three distinct input types through dedicated processing functions: `compute_text_projection()`, `compute_vector_projection()`, and `compute_image_projection()`. Each function handles data type-specific embedding generation before convergining on common UMAP processing.

### Text Processing Pipeline

```mermaid
graph TD
    subgraph "Text Input Processing"
        TEXT_COLUMN["DataFrame[text] column"]
        TEXT_SERIES["text_series.astype(str).fillna()"]
        TEXT_LIST["list(text_series)"]
    end
    
    subgraph "_projection_for_texts()"
        MODEL_DEFAULT["model='all-MiniLM-L6-v2'"]
        HASHER_UPDATE["Hasher().update()"]
        SENTENCE_TRANSFORMER["SentenceTransformer(model)"]
        TRANSFORMER_ENCODE["transformer.encode(texts)"]
    end
    
    subgraph "Caching System"
        CACHE_PATH["cache_path('projections') / digest"]
        PROJECTION_EXISTS["Projection.exists()"]
        PROJECTION_LOAD["Projection.load()"]
        PROJECTION_SAVE["Projection.save()"]
    end
    
    TEXT_COLUMN --> TEXT_SERIES
    TEXT_SERIES --> TEXT_LIST
    TEXT_LIST --> MODEL_DEFAULT
    MODEL_DEFAULT --> HASHER_UPDATE
    HASHER_UPDATE --> SENTENCE_TRANSFORMER
    SENTENCE_TRANSFORMER --> TRANSFORMER_ENCODE
    
    HASHER_UPDATE --> CACHE_PATH
    CACHE_PATH --> PROJECTION_EXISTS
    PROJECTION_EXISTS --> PROJECTION_LOAD
    TRANSFORMER_ENCODE --> PROJECTION_SAVE
```

### Image Processing Pipeline

```mermaid
graph TD
    subgraph "Image Input Processing"
        IMAGE_COLUMN["DataFrame[image] column"]
        IMAGE_LIST["list(image_series)"] 
        LOAD_IMAGE["load_image() function"]
        PIL_CONVERT["Image.open().convert('RGB')"]
    end
    
    subgraph "_projection_for_images()"
        MODEL_DEFAULT["model='google/vit-base-patch16-384'"]
        HF_PIPELINE["pipeline('image-feature-extraction')"]
        BATCH_PROCESSING["batch_size=16"]
        TORCH_NO_GRAD["@torch.no_grad()"]
    end
    
    subgraph "Batch Processing"
        PROCESS_BATCH["process_batch()"]
        PIPE_CALL["pipe(current_batch)"] 
        TENSOR_MEAN["tensor.mean(1) if 3D"]
        TORCH_CONCAT["torch.concat(tensors)"]
    end
    
    IMAGE_COLUMN --> IMAGE_LIST
    IMAGE_LIST --> LOAD_IMAGE
    LOAD_IMAGE --> PIL_CONVERT
    PIL_CONVERT --> MODEL_DEFAULT
    MODEL_DEFAULT --> HF_PIPELINE
    HF_PIPELINE --> BATCH_PROCESSING
    BATCH_PROCESSING --> TORCH_NO_GRAD
    TORCH_NO_GRAD --> PROCESS_BATCH
    PROCESS_BATCH --> PIPE_CALL
    PIPE_CALL --> TENSOR_MEAN
    TENSOR_MEAN --> TORCH_CONCAT
```

### Vector Processing Pipeline

```mermaid
graph TD
    subgraph "Vector Input Processing" 
        VECTOR_COLUMN["DataFrame[vector] column"]
        VECTOR_SERIES["vector_series"]
        VECTOR_CONVERSION["np.array() conversion"]
        NUMPY_STACK["np.stack(vector_list)"]
    end
    
    subgraph "Direct Processing"
        HIDDEN_VECTORS["hidden_vectors array"]
        RUN_UMAP_CALL["_run_umap(hidden_vectors)"]
        PROJECTION_RESULT["Projection result"]
    end
    
    VECTOR_COLUMN --> VECTOR_SERIES
    VECTOR_SERIES --> VECTOR_CONVERSION
    VECTOR_CONVERSION --> NUMPY_STACK
    NUMPY_STACK --> HIDDEN_VECTORS
    HIDDEN_VECTORS --> RUN_UMAP_CALL
    RUN_UMAP_CALL --> PROJECTION_RESULT
```

**Sources**: [packages/backend/embedding_atlas/projection.py:91-126](), [packages/backend/embedding_atlas/projection.py:129-199](), [packages/backend/embedding_atlas/projection.py:278-294]()

## UMAP Processing and K-Nearest Neighbors

The core dimensionality reduction is handled by the `_run_umap()` function, which computes k-nearest neighbors before applying UMAP transformation. This approach improves efficiency and enables consistent neighbor relationships across different UMAP runs.

### UMAP Processing Architecture

```mermaid
graph TD
    subgraph "_run_umap() Function"
        HIDDEN_VECTORS["hidden_vectors: np.ndarray"]
        UMAP_ARGS["umap_args: dict"]
        METRIC_COSINE["metric='cosine'"]
        N_NEIGHBORS_15["n_neighbors=15"]
    end
    
    subgraph "K-NN Computation"
        NEAREST_NEIGHBORS["umap.nearest_neighbors()"]
        KNN_RESULT["knn = (indices, distances)"]
        ANGULAR_FALSE["angular=False"]
        RANDOM_STATE_NONE["random_state=None"]
    end
    
    subgraph "UMAP Transformation" 
        UMAP_INIT["umap.UMAP(**umap_args)"]
        PRECOMPUTED_KNN["precomputed_knn=knn"]
        FIT_TRANSFORM["proj.fit_transform()"]
        RESULT_2D["result: np.ndarray (N, 2)"]
    end
    
    subgraph "Projection Dataclass"
        PROJECTION_CONSTRUCTOR["Projection()"]
        PROJECTION_ARRAY["projection=result"]
        KNN_INDICES["knn_indices=knn[0]"] 
        KNN_DISTANCES["knn_distances=knn[1]"]
    end
    
    HIDDEN_VECTORS --> NEAREST_NEIGHBORS
    UMAP_ARGS --> METRIC_COSINE
    METRIC_COSINE --> NEAREST_NEIGHBORS
    N_NEIGHBORS_15 --> NEAREST_NEIGHBORS
    ANGULAR_FALSE --> NEAREST_NEIGHBORS
    RANDOM_STATE_NONE --> NEAREST_NEIGHBORS
    
    NEAREST_NEIGHBORS --> KNN_RESULT
    KNN_RESULT --> UMAP_INIT
    UMAP_ARGS --> UMAP_INIT
    UMAP_INIT --> PRECOMPUTED_KNN
    PRECOMPUTED_KNN --> FIT_TRANSFORM
    FIT_TRANSFORM --> RESULT_2D
    
    RESULT_2D --> PROJECTION_CONSTRUCTOR
    RESULT_2D --> PROJECTION_ARRAY
    KNN_RESULT --> KNN_INDICES
    KNN_RESULT --> KNN_DISTANCES
```

### DataFrame Integration

The computed projections are integrated back into pandas DataFrames through standardized column updates:

| Column Type | Default Name | Data Type | Content |
|-------------|--------------|-----------|---------|
| X coordinate | `projection_x` | `float64` | `proj.projection[:, 0]` |
| Y coordinate | `projection_y` | `float64` | `proj.projection[:, 1]` |
| Neighbors | `neighbors` | `object` | `{"distances": distances, "ids": indices}` |

**Sources**: [packages/backend/embedding_atlas/projection.py:64-88](), [packages/backend/embedding_atlas/projection.py:242-248](), [packages/backend/embedding_atlas/projection.py:300-306]()

## Caching System

The pipeline implements a sophisticated caching system using content-based hashing to avoid recomputing expensive embeddings and projections. The `Hasher` class creates deterministic cache keys based on input data and model parameters.

### Cache Key Generation

```mermaid
graph TD
    subgraph "Hasher Content"
        VERSION["version: 1"]
        INPUT_DATA["texts/images/vectors"]
        MODEL_NAME["model: string"]
        UMAP_ARGS["umap_args: dict"]
    end
    
    subgraph "Hash Generation"
        HASHER_UPDATE["hasher.update()"]
        HEXDIGEST["hasher.hexdigest()"]
        CACHE_PATH["cache_path('projections') / digest"]
    end
    
    subgraph "Cache Files"
        PROJECTION_NPY["digest.projection.npy"]
        KNN_INDICES_NPY["digest.knn_indices.npy"] 
        KNN_DISTANCES_NPY["digest.knn_distances.npy"]
    end
    
    VERSION --> HASHER_UPDATE
    INPUT_DATA --> HASHER_UPDATE
    MODEL_NAME --> HASHER_UPDATE
    UMAP_ARGS --> HASHER_UPDATE
    
    HASHER_UPDATE --> HEXDIGEST
    HEXDIGEST --> CACHE_PATH
    CACHE_PATH --> PROJECTION_NPY
    CACHE_PATH --> KNN_INDICES_NPY
    CACHE_PATH --> KNN_DISTANCES_NPY
```

### Projection Storage Format

The `Projection` class provides standardized serialization with three separate numpy files:

| File Suffix | Content | Array Shape | Data Type |
|-------------|---------|-------------|-----------|
| `.projection.npy` | 2D coordinates | `(N, 2)` | `float64` |
| `.knn_indices.npy` | Neighbor indices | `(N, k)` | `int64` |
| `.knn_distances.npy` | Neighbor distances | `(N, k)` | `float64` |

**Sources**: [packages/backend/embedding_atlas/projection.py:20-61](), [packages/backend/embedding_atlas/projection.py:99-113](), [packages/backend/embedding_atlas/projection.py:137-151]()

## Public API Functions

The pipeline exposes three main entry points for different data types, each following a consistent interface pattern for DataFrame processing.

### Function Signatures

```mermaid
graph LR
    subgraph "compute_text_projection()"
        TEXT_DF["data_frame: pd.DataFrame"]
        TEXT_COL["text: str"]  
        TEXT_MODEL["model: str | None"]
        TEXT_TRUST["trust_remote_code: bool"]
    end
    
    subgraph "compute_vector_projection()"
        VECTOR_DF["data_frame: pd.DataFrame"]
        VECTOR_COL["vector: str"]
        VECTOR_UMAP["umap_args: dict"]
    end
    
    subgraph "compute_image_projection()"
        IMAGE_DF["data_frame: pd.DataFrame"] 
        IMAGE_COL["image: str"]
        IMAGE_MODEL["model: str | None"]
        IMAGE_TRUST["trust_remote_code: bool"]
    end
    
    subgraph "Common Parameters"
        X_COL["x: str = 'projection_x'"]
        Y_COL["y: str = 'projection_y'"]
        NEIGHBORS_COL["neighbors: str | None = 'neighbors'"]
        UMAP_ARGS["umap_args: dict = {}"]
    end
    
    TEXT_DF --> X_COL
    VECTOR_DF --> Y_COL
    IMAGE_DF --> NEIGHBORS_COL
    TEXT_MODEL --> UMAP_ARGS
```

### Default Model Selection

| Input Type | Default Model | Model Type | Purpose |
|------------|---------------|------------|---------|
| Text | `all-MiniLM-L6-v2` | SentenceTransformer | General text embeddings |
| Images | `google/vit-base-patch16-384` | Vision Transformer | Image feature extraction |
| Vectors | N/A | Pre-computed | Direct UMAP processing |

### DataFrame Modification Pattern

All functions modify the input DataFrame in-place, adding columns for:

- **Projection coordinates**: `data_frame[x]` and `data_frame[y]` containing 2D coordinates
- **Neighbor information**: `data_frame[neighbors]` containing `{"distances": array, "ids": array}` objects

**Sources**: [packages/backend/embedding_atlas/projection.py:202-248](), [packages/backend/embedding_atlas/projection.py:251-306](), [packages/backend/embedding_atlas/projection.py:309-355]()

## Database Processing and Analysis

The viewer application processes loaded datasets through the `TableInfo` class, which provides database analysis and visualization preparation capabilities. The system supports multiple database connector types for different deployment scenarios.

### Database Initialization and Connector Types

```mermaid
graph TD
    subgraph "Database Initialization"
        COORDINATOR["Coordinator"]
        INIT_DB["initializeDatabase()"]
        CREATE_DUCKDB["createDuckDB()"]
        CONNECTOR_TYPE["type: 'wasm'|'socket'|'rest'"]
    end
    
    subgraph "Connector Implementations"
        WASM_CONNECTOR["wasmConnector({duckdb, connection})"]
        SOCKET_CONNECTOR["socketConnector({uri})"]
        REST_CONNECTOR["restConnector({uri})"]
    end
    
    subgraph "Database Integration"
        DUCKDB_INSTANCE["DuckDB instance"]
        MOSAIC_CORE["@uwdata/mosaic-core"]
        TABLE_REGISTRATION["Table registration"]
    end
    
    COORDINATOR --> INIT_DB
    INIT_DB --> CREATE_DUCKDB
    INIT_DB --> CONNECTOR_TYPE
    CONNECTOR_TYPE --> WASM_CONNECTOR
    CONNECTOR_TYPE --> SOCKET_CONNECTOR
    CONNECTOR_TYPE --> REST_CONNECTOR
    WASM_CONNECTOR --> DUCKDB_INSTANCE
    SOCKET_CONNECTOR --> MOSAIC_CORE
    REST_CONNECTOR --> MOSAIC_CORE
    DUCKDB_INSTANCE --> TABLE_REGISTRATION
```

### Table Analysis Pipeline

```mermaid
graph TD
    subgraph "Table Analysis"
        TABLE_INFO["TableInfo class"]
        TABLE_CONSTRUCTOR["TableInfo(coordinator, table)"]
        DESCRIBE_QUERY["DESCRIBE ${table}"]
        COLUMN_DESC["columnDescriptions()"]
    end
    
    subgraph "Column Processing"
        JS_TYPE_FROM_DB["jsTypeFromDBType()"]
        DISTINCT_COUNT_QUERY["COUNT(DISTINCT column)"]
        NUMBER_TYPES["numberTypes Set"]
        STRING_TYPES["stringTypes Set"]
    end
    
    subgraph "Visualization Preparation"  
        DEFAULT_PLOTS["defaultPlots()"]
        MAKE_COUNT_PLOT["makeCountPlot()"]
        MAKE_HISTOGRAM["makeHistogram()"]
        DEFAULT_VIEWPORT_SCALE["defaultViewportScale()"]
    end
    
    TABLE_CONSTRUCTOR --> DESCRIBE_QUERY
    DESCRIBE_QUERY --> COLUMN_DESC
    COLUMN_DESC --> JS_TYPE_FROM_DB
    JS_TYPE_FROM_DB --> DISTINCT_COUNT_QUERY
    JS_TYPE_FROM_DB --> NUMBER_TYPES
    JS_TYPE_FROM_DB --> STRING_TYPES
    DISTINCT_COUNT_QUERY --> DEFAULT_PLOTS
    DEFAULT_PLOTS --> MAKE_COUNT_PLOT
    DEFAULT_PLOTS --> MAKE_HISTOGRAM
    DEFAULT_PLOTS --> DEFAULT_VIEWPORT_SCALE
```

### Column Type Mapping

The system maps DuckDB column types to JavaScript types for appropriate visualization:

| DuckDB Type | JS Type | Visualization Strategy |
|-------------|---------|----------------------|
| `INT`, `FLOAT`, `DOUBLE` | `"number"` | Histogram (>10 distinct) or Count plot (≤10) |
| `VARCHAR`, `TEXT`, `BOOLEAN` | `"string"` | Count plot (≤1000 distinct) |
| `VARCHAR[]`, `TEXT[]` | `"string[]"` | Array count plot |
| Other types | `null` | Skipped |

**Sources**: [packages/viewer/src/lib/database_utils.ts:13-29](), [packages/viewer/src/lib/database_utils.ts:48-153](), [packages/viewer/src/lib/database_utils.ts:335-375]()

## Column Type Processing and Legend Generation

The system automatically generates visualization legends for categorical and numeric columns through specialized processing functions.

### Categorical Column Processing

For categorical columns, the `makeCategoryColumn` function creates indexed categories with color mappings:

```mermaid
graph LR
    subgraph "Category Analysis"
        DISTINCT_VALUES["SELECT DISTINCT values"]
        COUNT_BY_CATEGORY["GROUP BY category"]
        LIMIT_MAX["LIMIT maxCategories"]
    end
    
    subgraph "Index Generation"
        INDEX_COLUMN["_ev_{column}_id"]
        CASE_STATEMENT["CASE expression"]
        OTHER_INDEX["Other category index"]
        NULL_INDEX["NULL category index"]
    end
    
    subgraph "Legend Creation"
        DEFAULT_COLORS["defaultCategoryColors()"]
        LEGEND_ITEMS["Legend entries"]
        PREDICATE_SQL["SQL predicates"]
        COUNT_MAPPING["Category counts"]
    end
    
    DISTINCT_VALUES --> COUNT_BY_CATEGORY
    COUNT_BY_CATEGORY --> LIMIT_MAX
    LIMIT_MAX --> INDEX_COLUMN
    INDEX_COLUMN --> CASE_STATEMENT
    CASE_STATEMENT --> OTHER_INDEX
    OTHER_INDEX --> NULL_INDEX
    NULL_INDEX --> DEFAULT_COLORS
    DEFAULT_COLORS --> LEGEND_ITEMS
    LEGEND_ITEMS --> PREDICATE_SQL
    PREDICATE_SQL --> COUNT_MAPPING
```

### Numeric Column Processing

For numeric columns, the `makeBinnedNumericColumn` function creates binned ranges with ordinal color scaling:

```mermaid
graph LR
    subgraph "Statistical Analysis"
        STATS_QUERY["MIN, MAX, MEAN, MEDIAN"]
        INFER_BINNING["inferBinning()"]
        BIN_PARAMETERS["binStart, binSize"]
    end
    
    subgraph "Bin Assignment"
        BIN_EXPR["FLOOR((value - binStart) / binSize)"]
        INDEX_UPDATE["UPDATE with bin index"]
        FINITE_CHECK["isFinite() condition"]
    end
    
    subgraph "Color Mapping"
        ORDINAL_COLORS["defaultOrdinalColors()"]
        BIN_RANGES["[lower, upper) labels"]
        NULL_HANDLING["NULL/NaN/Inf handling"]
    end
    
    STATS_QUERY --> INFER_BINNING
    INFER_BINNING --> BIN_PARAMETERS
    BIN_PARAMETERS --> BIN_EXPR
    BIN_EXPR --> INDEX_UPDATE
    INDEX_UPDATE --> FINITE_CHECK
    FINITE_CHECK --> ORDINAL_COLORS
    ORDINAL_COLORS --> BIN_RANGES
    BIN_RANGES --> NULL_HANDLING
```

Both processing functions generate `EmbeddingLegend` objects that contain indexed columns and legend entries with SQL predicates for efficient filtering.

**Sources**: [packages/viewer/src/lib/database_utils.ts:155-239](), [packages/viewer/src/lib/database_utils.ts:241-332]()

## Asset Generation and Deployment

The build process generates static assets and demo data through the `generate_assets.sh` script, which creates both upload and demo versions of the viewer application.

```mermaid
graph LR
    subgraph "Source Assets"
        VIEWER_DIST["../viewer/dist"]
        DEMO_DATA["demo-data/"]
    end
    
    subgraph "Asset Processing"
        UPLOAD_COPY["cp -r viewer/dist public/upload"]
        DEMO_COPY["cp -r viewer/dist public/demo"]
        DATA_COPY["cp -r demo-data public/demo/data"]
        HTML_REPLACE["Replace 'viewer' with 'upload'"]
    end
    
    subgraph "Output Assets"
        PUBLIC_UPLOAD["public/upload/"]
        PUBLIC_DEMO["public/demo/"]
        INTEGRATED_DATA["Demo data integrated"]
    end
    
    VIEWER_DIST --> UPLOAD_COPY
    VIEWER_DIST --> DEMO_COPY
    DEMO_DATA --> DATA_COPY
    UPLOAD_COPY --> HTML_REPLACE
    HTML_REPLACE --> PUBLIC_UPLOAD
    DEMO_COPY --> PUBLIC_DEMO
    DATA_COPY --> INTEGRATED_DATA
```

The asset generation creates two deployment variants: an upload version for user data and a demo version with pre-loaded sample data.

**Sources**: [packages/docs/generate_assets.sh:6-15]()

---

# Page: WebAssembly Integration

# WebAssembly Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [packages/backend/embedding_atlas/__init__.py](packages/backend/embedding_atlas/__init__.py)
- [packages/component/src/demo/EmbeddingViewDemo.svelte](packages/component/src/demo/EmbeddingViewDemo.svelte)
- [packages/component/src/lib/embedding_view/embedding_view_config.ts](packages/component/src/lib/embedding_view/embedding_view_config.ts)
- [packages/component/src/lib/webgpu_renderer/downsample.ts](packages/component/src/lib/webgpu_renderer/downsample.ts)
- [packages/component/src/lib/webgpu_renderer/draw_points.ts](packages/component/src/lib/webgpu_renderer/draw_points.ts)
- [packages/component/src/lib/webgpu_renderer/program.wgsl](packages/component/src/lib/webgpu_renderer/program.wgsl)
- [packages/embedding-atlas/package.json](packages/embedding-atlas/package.json)
- [packages/viewer/src/assets/icons.ts](packages/viewer/src/assets/icons.ts)

</details>



This page documents the WebAssembly modules that provide client-side computation for dimensionality reduction and clustering algorithms. Two WASM modules are compiled from C++ and Rust source code and integrated into the npm package distribution.

Related pages: [Data Processing Pipeline](#3.4) describes server-side projection computation, [Rendering Pipeline](#3.6) describes GPU rendering, [Frontend Architecture](#3.2) describes component structure.

## Module Overview

The system includes two WebAssembly modules compiled from different source languages:

| Module | Language | Compiler | Output Files | Package Location |
|--------|----------|----------|--------------|------------------|
| `umap-wasm` | C++ (via umappp) | Emscripten 4.0.13 | `runtime.js`, `*.wasm` | `packages/umap-wasm/` |
| `density-clustering` | Rust | wasm-pack | `density_clustering_wasm_bg.wasm` | `packages/density-clustering/` |

Both modules are pre-built and committed to the repository. The build process is defined in [scripts/build_wasm.sh:1-34]() and executed in the CI pipeline at [.github/workflows/ci.yml:69-70]().

Sources: [package-lock.json:9-14](), [.github/workflows/ci.yml:40-48](), [packages/umap-wasm/package.json](), [packages/density-clustering/package.json]()

## Compilation Architecture

The following diagram shows the compilation pipeline from source languages to WebAssembly modules and JavaScript bindings:

```mermaid
graph TB
    subgraph "Source Code"
        RustSrc["packages/density-clustering/<br/>density_clustering_wasm/src/"]
        CppSrc["packages/umap-wasm/src/<br/>C++ with umappp"]
    end
    
    subgraph "Build Tools"
        WasmPack["wasm-pack 0.2.100<br/>--target web"]
        Emscripten["Emscripten 4.0.13"]
    end
    
    subgraph "Compiled Artifacts"
        DensityWasm["density_clustering_wasm_bg.wasm"]
        DensityJs["density_clustering_wasm.js"]
        UmapWasm["umap.wasm"]
        RuntimeJs["runtime.js"]
    end
    
    subgraph "JavaScript API Layer"
        FindClusters["packages/density-clustering/<br/>density_clustering_wasm/js/index.js<br/>findClusters()"]
        UmapApi["packages/umap-wasm/index.js<br/>createUMAP(), createKNN()"]
    end
    
    RustSrc --> WasmPack
    CppSrc --> Emscripten
    
    WasmPack --> DensityWasm
    WasmPack --> DensityJs
    Emscripten --> UmapWasm
    Emscripten --> RuntimeJs
    
    DensityWasm --> FindClusters
    DensityJs --> FindClusters
    UmapWasm --> UmapApi
    RuntimeJs --> UmapApi
```

Build configuration files:
- Rust: [packages/density-clustering/package.json:10]() specifies `wasm-pack build --release --target web`
- C++: [.github/workflows/ci.yml:40-43]() installs Emscripten 4.0.13
- Build script: [scripts/build_wasm.sh]() orchestrates both compilations

Sources: [.github/workflows/ci.yml:40-48](), [packages/density-clustering/package.json:9-11](), [packages/umap-wasm/index.js:1]()

## UMAP WebAssembly Module

The UMAP module provides dimensionality reduction and k-nearest neighbor search. The JavaScript API at [packages/umap-wasm/index.js]() wraps Emscripten-compiled C++ code that uses the umappp library.

### Module Structure

```mermaid
graph TB
    subgraph "packages/umap-wasm/index.js"
        Initialize["initialize()<br/>line 21"]
        CreateUMAP["createUMAP(data, options)<br/>lines 65-122"]
        CreateKNN["createKNN(data, options)<br/>lines 124-179"]
    end
    
    subgraph "Emscripten Runtime"
        Runtime["runtime.js<br/>line 1 import"]
        MemoryAlloc["memory_allocate(size)<br/>line 4"]
        MemoryFree["memory_free(ptr)<br/>line 5"]
        WasmModule["WASM binary"]
    end
    
    subgraph "Return Objects"
        UMAPInstance["UMAP instance<br/>{embedding, run, epoch, destroy}"]
        KNNInstance["KNN instance<br/>{queryByIndex, queryByVector, destroy}"]
    end
    
    Initialize --> Runtime
    CreateUMAP --> MemoryAlloc
    CreateKNN --> MemoryAlloc
    Runtime --> WasmModule
    
    CreateUMAP --> UMAPInstance
    CreateKNN --> KNNInstance
    
    UMAPInstance --> MemoryFree
    KNNInstance --> MemoryFree
```

### API Functions

**`createUMAP(data, numDimensions, options)`** at [packages/umap-wasm/index.js:65-122]()

Creates a UMAP instance for dimensionality reduction. The function:
1. Validates input dimensions at lines 69-75
2. Allocates WASM memory for input data at line 78
3. Calls `runtime.umap_create()` at line 81
4. Returns an object with methods:
   - `get embedding()`: Returns `Float32Array` view of current embedding (lines 87-91)
   - `run(epochLimit)`: Runs optimization epochs (lines 108-111)
   - `get epoch()`: Returns current epoch count (lines 104-107)
   - `destroy()`: Frees WASM memory (lines 115-120)

**`createKNN(data, numNeighbors, options)`** at [packages/umap-wasm/index.js:124-179]()

Creates a k-nearest neighbor index. The function:
1. Validates input at lines 128-134
2. Allocates memory and builds index at lines 137-142
3. Returns an object with methods:
   - `queryByIndex(index, k)`: Query neighbors by point index (lines 145-153)
   - `queryByVector(vector, k)`: Query neighbors by vector (lines 155-163)
   - `destroy()`: Frees memory (lines 172-178)

Sources: [packages/umap-wasm/index.js:65-179](), [packages/umap-wasm/index.d.ts:28-94]()

### Memory Management

The module implements manual memory management through the Emscripten runtime. Memory operations are defined at [packages/umap-wasm/index.js:3-19]():

| Function | Purpose | Line |
|----------|---------|------|
| `memory_allocate(size)` | Allocates WASM heap memory | 4 |
| `memory_free(ptr)` | Frees allocated memory | 5 |
| `memory_size(ptr)` | Returns allocation size | 6 |
| `u8_array(ptr, length)` | Creates `Uint8Array` view | 8 |
| `f32_array(ptr, length)` | Creates `Float32Array` view | 10 |
| `i32_array(ptr, length)` | Creates `Int32Array` view | 11 |

Memory lifecycle for UMAP instances:

1. **Allocation**: Input data is copied to WASM heap via `memory_allocate()` at [packages/umap-wasm/index.js:78]()
2. **Access**: Results are accessed via `f32_array()` views at [packages/umap-wasm/index.js:89]()
3. **Cleanup**: `destroy()` calls `runtime.umap_destroy()` and `memory_free()` at [packages/umap-wasm/index.js:116-118]()

All instances require explicit cleanup by calling `destroy()` to prevent memory leaks. The typed array views (`f32_array`, `i32_array`) provide zero-copy access to the WASM linear memory.

Sources: [packages/umap-wasm/index.js:3-19](), [packages/umap-wasm/index.js:78-91](), [packages/umap-wasm/index.js:115-120]()

## Density Clustering WebAssembly Module

The density clustering module analyzes 2D density maps to identify connected regions of high density. The module is implemented in Rust and compiled with wasm-pack to generate JavaScript bindings.

### API Structure

```mermaid
graph TB
    subgraph "packages/density-clustering/density_clustering_wasm/js/index.js"
        FindClusters["findClusters(densityMap, width, height, options)<br/>lines 13-50"]
    end
    
    subgraph "wasm-pack Generated"
        WasmInit["density_clustering_wasm/pkg/<br/>density_clustering_wasm.js"]
        DensityMapNew["DensityMap.new(data, width, height)"]
        FindClustersRust["find_clusters(options)"]
    end
    
    subgraph "Input: FindClustersOptions"
        UnionThreshold["unionThreshold: number"]
        UseDisjointSet["use_disjoint_set: boolean"]
        DensityScale["densityScale: number"]
        MaxK["maxK: number"]
    end
    
    subgraph "Output: ClusterResult"
        Summaries["summaries: ClusterSummary[]"]
        Boundaries["boundaries: number[]"]
        BoundaryRects["boundary_rects: Rectangle[]"]
    end
    
    FindClusters --> DensityMapNew
    FindClusters --> FindClustersRust
    UnionThreshold --> FindClustersRust
    UseDisjointSet --> FindClustersRust
    DensityScale --> FindClustersRust
    MaxK --> FindClustersRust
    
    FindClustersRust --> Summaries
    FindClustersRust --> Boundaries
    FindClustersRust --> BoundaryRects
```

### Function Implementation

**`findClusters(densityMap, width, height, options)`** at [packages/density-clustering/density_clustering_wasm/js/index.js:13-50]()

Input parameters:
- `densityMap`: `Float32Array` of size `width * height` (line 17)
- `width`, `height`: Grid dimensions (line 17)
- `options`: Configuration object with clustering parameters (lines 18-30)

The function executes the following steps:

1. Creates `DensityMap` from input array at line 17
2. Calls Rust `find_clusters()` with options at lines 18-30:
   - `unionThreshold`: Minimum density to merge clusters (default: 0.0)
   - `use_disjoint_set`: Algorithm selection (default: false)
   - `densityScale`: Multiplier for density values (default: 1.0)
   - `maxK`: Maximum cluster count (default: 256)
3. Processes results into JavaScript objects at lines 32-45:
   - Extracts cluster summaries with `sumDensity`, `meanX`, `meanY`, `maxDensity`
   - Converts boundary pixel lists
   - Creates bounding rectangles

Return value structure at [packages/density-clustering/density_clustering_wasm/js/index.d.ts:23-33]():

```typescript
interface ClusterResult {
  summaries: ClusterSummary[];  // Per-cluster statistics
  boundaries: number[];          // Flattened boundary coordinates
  boundary_rects: Rectangle[];   // Bounding boxes
}
```

Sources: [packages/density-clustering/density_clustering_wasm/js/index.js:13-50](), [packages/density-clustering/density_clustering_wasm/js/index.d.ts:1-42]()

## Integration with Visualization System

The WebAssembly modules integrate with the component system for client-side computation. While the primary data processing pipeline uses server-side Python implementations (see [Data Processing Pipeline](#3.4)), the WASM modules enable browser-only deployments.

### Data Flow Architecture

```mermaid
graph TB
    subgraph "Data Sources"
        ServerData["Server-generated projections<br/>(Python UMAP)"]
        ClientData["Browser-loaded data<br/>(DuckDB-WASM)"]
    end
    
    subgraph "WASM Processing"
        UmapWasm["packages/umap-wasm/<br/>createUMAP()"]
        DensityWasm["packages/density-clustering/<br/>findClusters()"]
    end
    
    subgraph "Component Layer"
        EmbeddingView["EmbeddingView.svelte<br/>packages/component/src/lib/embedding_view/"]
        Renderer["WebGPU Renderer<br/>packages/component/src/lib/webgpu_renderer/"]
    end
    
    ServerData --> EmbeddingView
    ClientData --> UmapWasm
    UmapWasm --> EmbeddingView
    
    Renderer --> DensityWasm
    DensityWasm --> EmbeddingView
    
    EmbeddingView --> Renderer
```

The density clustering module integrates with the WebGPU rendering pipeline:

1. **Density accumulation**: GPU shader at [packages/component/src/lib/webgpu_renderer/program.wgsl:95-118]() accumulates point densities
2. **Gaussian blur**: GPU compute shaders at lines 297-389 smooth density maps
3. **Cluster detection**: WASM `findClusters()` processes blurred density maps
4. **Label generation**: Results are used for automatic cluster label placement

The UMAP module is used for client-side projection computation when server-side processing is unavailable. The Python backend at [packages/backend/embedding_atlas/projection.py]() is the primary projection method for production use.

Sources: [packages/component/src/demo/EmbeddingViewDemo.svelte:43-45](), [packages/component/src/lib/webgpu_renderer/program.wgsl:95-118](), [packages/component/src/lib/embedding_view/embedding_view_config.ts:19-27]()

## Build System Integration

The WebAssembly modules are built through the CI/CD pipeline defined at [.github/workflows/ci.yml:23-204](). The build process is orchestrated by [scripts/build_wasm.sh]().

### Build Dependencies

The CI workflow installs the following tools at [.github/workflows/ci.yml:35-51]():

| Tool | Version | Purpose | Installation Step |
|------|---------|---------|-------------------|
| Node.js | 24 | JavaScript toolchain | lines 30-33 |
| Python | 3.11 | Backend package build | lines 35-38 |
| Emscripten SDK | 4.0.13 | C++ to WASM compilation | lines 40-43 |
| Rust | latest | Rust to WASM compilation | lines 45-48 |
| wasm-bindgen-cli | 0.2.100 | Rust WASM bindings | line 48 |

### Compilation Process

**Density Clustering (Rust)**

Build configuration at [packages/density-clustering/package.json:9-11]():
```
wasm-pack build --release --target web
```

This produces:
- `density_clustering_wasm/pkg/density_clustering_wasm_bg.wasm`
- `density_clustering_wasm/pkg/density_clustering_wasm.js`

The JavaScript wrapper at [packages/density-clustering/density_clustering_wasm/js/index.js]() imports the wasm-pack output.

**UMAP (C++)**

The C++ source is compiled with Emscripten to produce:
- `runtime.js`: Emscripten runtime functions
- WASM binary

The JavaScript API at [packages/umap-wasm/index.js]() imports the runtime at line 1.

### Package Distribution

npm package configuration:

| Module | Package Name | Main Entry | Files |
|--------|-------------|------------|-------|
| density-clustering | `@embedding-atlas/density-clustering` | `density_clustering_wasm/js/index.js` | [packages/density-clustering/package.json:6]() |
| umap-wasm | `@embedding-atlas/umap-wasm` | `index.js` | [packages/umap-wasm/package.json]() |

Both packages are included in the main `embedding-atlas` npm distribution through workspace dependencies at [packages/embedding-atlas/package.json:78-81]().

Build artifacts are committed to the repository to simplify development. The CI workflow rebuilds WASM modules at [.github/workflows/ci.yml:69-70]() but does not require rebuilding for local development.

Sources: [.github/workflows/ci.yml:23-80](), [packages/density-clustering/package.json:1-17](), [packages/embedding-atlas/package.json:77-87]()

## Performance Characteristics

The WebAssembly integration provides significant performance benefits:

- **Near-native speed**: Both modules achieve performance close to native C++/Rust implementations
- **Memory efficiency**: Direct memory access without JavaScript object overhead
- **Incremental processing**: UMAP supports epoch-based incremental updates via `run(epochLimit)` at [packages/umap-wasm/index.js:108-111]()
- **Background execution**: Processing occurs in Web Workers to maintain UI responsiveness

The memory management system ensures efficient resource usage through explicit allocation/deallocation patterns and typed array views that provide zero-copy access to WebAssembly linear memory.

Sources: [packages/umap-wasm/index.js:104-107](), [packages/density-clustering/density_clustering_wasm/js/index.js:15-16](), [packages/density-clustering/density_clustering_wasm/js/index.js:47-48]()

---

# Page: Rendering Pipeline

# Rendering Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/component/src/demo/EmbeddingViewDemo.svelte](packages/component/src/demo/EmbeddingViewDemo.svelte)
- [packages/component/src/lib/embedding_view/EmbeddingViewImpl.svelte](packages/component/src/lib/embedding_view/EmbeddingViewImpl.svelte)
- [packages/component/src/lib/embedding_view/embedding_view_config.ts](packages/component/src/lib/embedding_view/embedding_view_config.ts)
- [packages/component/src/lib/embedding_view/labels.ts](packages/component/src/lib/embedding_view/labels.ts)
- [packages/component/src/lib/viewport_utils.ts](packages/component/src/lib/viewport_utils.ts)
- [packages/component/src/lib/webgpu_renderer/downsample.ts](packages/component/src/lib/webgpu_renderer/downsample.ts)
- [packages/component/src/lib/webgpu_renderer/draw_points.ts](packages/component/src/lib/webgpu_renderer/draw_points.ts)
- [packages/component/src/lib/webgpu_renderer/program.wgsl](packages/component/src/lib/webgpu_renderer/program.wgsl)

</details>



## Purpose and Scope

This document describes the GPU-based rendering architecture that powers Embedding Atlas's visualization of millions of points. The rendering pipeline supports two primary modes: discrete point rendering and kernel density estimation (KDE) with contour visualization. The system is built on WebGPU with WebGL2 fallback and implements advanced techniques including order-independent transparency, density-aware downsampling, and separable Gaussian blur using Deriche IIR filters.

For information about the higher-level component that manages the renderer, see [Core Visualization Components](#4.1). For data processing before rendering, see [Data Processing Pipeline](#3.4).

---

## Renderer Architecture

### Renderer Interface and Implementation

Embedding Atlas defines an abstract `EmbeddingRenderer` interface that is implemented by two concrete renderers:

- **`EmbeddingRendererWebGPU`**: Primary renderer using the WebGPU API
- **`EmbeddingRendererWebGL2`**: Fallback renderer using WebGL 2.0

The renderer is instantiated in `EmbeddingViewImpl.svelte` based on WebGPU availability:

| Capability | WebGPU | WebGL2 |
|------------|--------|--------|
| Max Points | ~16M (512MB buffers) | ~8M (typical) |
| Compute Shaders | ✓ (for downsampling) | ✗ |
| Performance | Higher | Lower |
| Browser Support | Modern browsers | Wider compatibility |

The initialization logic checks `isWebGPUAvailable()` and creates the appropriate renderer [packages/component/src/lib/embedding_view/EmbeddingViewImpl.svelte:383-392]().

```mermaid
graph TB
    subgraph "Renderer Initialization"
        EmbeddingViewImpl["EmbeddingViewImpl.svelte"]
        CheckWebGPU["isWebGPUAvailable()"]
        SetupWebGPU["setupWebGPURenderer()"]
        SetupWebGL["setupWebGLRenderer()"]
        
        EmbeddingViewImpl --> CheckWebGPU
        CheckWebGPU -->|"true"| SetupWebGPU
        CheckWebGPU -->|"false"| SetupWebGL
    end
    
    subgraph "WebGPU Setup"
        GetContext["canvas.getContext('webgpu')"]
        RequestAdapter["navigator.gpu.requestAdapter()"]
        RequestDevice["adapter.requestDevice()"]
        CreateRenderer["new EmbeddingRendererWebGPU()"]
        
        SetupWebGPU --> GetContext
        GetContext --> RequestAdapter
        RequestAdapter --> RequestDevice
        RequestDevice --> CreateRenderer
    end
    
    subgraph "WebGL2 Setup"
        GetGLContext["canvas.getContext('webgl2')"]
        Extensions["Load Extensions:<br/>EXT_color_buffer_float<br/>EXT_float_blend<br/>OES_texture_float_linear"]
        CreateGLRenderer["new EmbeddingRendererWebGL2()"]
        
        SetupWebGL --> GetGLContext
        GetGLContext --> Extensions
        Extensions --> CreateGLRenderer
    end
```

**Sources:** [packages/component/src/lib/embedding_view/EmbeddingViewImpl.svelte:325-373](), [packages/component/src/lib/webgpu_renderer/utils.js]()

### Device and Context Configuration

The WebGPU renderer requests specific device capabilities to handle large datasets:

- **`maxBufferSize`**: 512 MB (capped by adapter limits)
- **`maxStorageBufferBindingSize`**: 512 MB
- **Required features**: `shader-f16` for half-precision float storage in density buffers

The canvas context is configured with `alphaMode: "premultiplied"` to support proper alpha blending [packages/component/src/lib/embedding_view/EmbeddingViewImpl.svelte:363-367]().

**Sources:** [packages/component/src/lib/embedding_view/EmbeddingViewImpl.svelte:339-369]()

---

## Rendering Modes

The renderer supports three rendering modes controlled by `EmbeddingViewConfig.mode`:

### Points Mode

Renders each data point as a circular sprite. Point size is automatically calculated based on density, or can be manually specified via `config.pointSize`:

```typescript
// Automatic point size calculation
let pointSizeAtThreshold = 0.25 / Math.sqrt(maxPointDensity);
pointSize = Math.max(0.2, Math.min(5, pointSizeAtThreshold)) * pixelRatio;
```

The automatic sizing ensures points remain visible at all zoom levels [packages/component/src/lib/embedding_view/EmbeddingViewImpl.svelte:68-75]().

### Density Mode

Renders a kernel density estimation (KDE) visualization with:
- **Filled contours**: Quantized density levels with configurable `quantization_step`
- **Edge detection**: Sobel filter applied to quantized density for contour outlines
- **Multi-category support**: Overlapping density maps per category with additive blending

### Hybrid Rendering

The system dynamically blends points and density based on zoom level. The `viewingParameters` function computes alpha values that transition between modes:

```typescript
let factor = (Math.min(Math.max((scaleLevel - thresholdLevel) * 2, -1), 1) + 1) / 2;
let densityAlpha = 1 - factor;
let pointsAlpha = 0.5 + factor * 0.5;
```

This creates a smooth transition: zoomed out shows density, zoomed in shows individual points [packages/component/src/lib/embedding_view/EmbeddingViewImpl.svelte:44-89]().

**Sources:** [packages/component/src/lib/embedding_view/EmbeddingViewImpl.svelte:44-89](), [packages/component/src/lib/embedding_view/embedding_view_config.ts:1-44]()

---

## GPU Shader Pipelines

The rendering system consists of five main shader pipelines, all defined in a single WGSL module:

```mermaid
graph LR
    subgraph "Data Buffers (Bind Group 1)"
        XBuffer["x_buffer: array&lt;f32&gt;"]
        YBuffer["y_buffer: array&lt;f32&gt;"]
        CategoryBuffer["category_buffer: array&lt;u32&gt;"]
    end
    
    subgraph "Compute Pipelines"
        Accumulate["accumulate<br/>@compute @workgroup_size(64,1)"]
        BlurStage1["gaussian_blur_stage_1<br/>Vertical pass"]
        BlurStage2["gaussian_blur_stage_2<br/>Horizontal pass"]
        DownsampleCull["downsample_viewport_cull<br/>Pass 1: Culling + density lookup"]
        DownsampleSample["downsample_density_sample<br/>Pass 2: Probabilistic sampling"]
    end
    
    subgraph "Render Pipelines"
        DrawPoints["points_vs / points_fs<br/>4 vertices per point"]
        DrawPointsDS["points_downsampled_vs / points_fs<br/>Indexed rendering"]
        DrawDensity["draw_density_map_vs / _fs<br/>Fullscreen quad"]
        GammaCorrect["gamma_correction_vs / _fs<br/>Final composite"]
    end
    
    subgraph "Storage Buffers (Bind Group 2)"
        CountBuffer["count_buffer: atomic&lt;u32&gt;<br/>Density accumulation grid"]
        BlurBuffer["blur_buffer: array&lt;f16&gt;<br/>Blurred density"]
        BlurSwap["blur_swap_buffer: array&lt;f16&gt;<br/>Intermediate buffer"]
    end
    
    subgraph "Output Textures"
        ColorTex["color_texture<br/>Accumulated RGBA"]
        AlphaTex["log1malpha_texture<br/>log(1-α) for OIT"]
        Canvas["Canvas<br/>sRGB output"]
    end
    
    XBuffer --> Accumulate
    YBuffer --> Accumulate
    CategoryBuffer --> Accumulate
    
    Accumulate --> CountBuffer
    CountBuffer --> BlurStage1
    BlurStage1 --> BlurSwap
    BlurSwap --> BlurStage2
    BlurStage2 --> BlurBuffer
    
    BlurBuffer --> DrawDensity
    BlurBuffer --> DownsampleCull
    
    XBuffer --> DrawPoints
    YBuffer --> DrawPoints
    XBuffer --> DrawPointsDS
    YBuffer --> DrawPointsDS
    
    DrawPoints --> ColorTex
    DrawPoints --> AlphaTex
    DrawPointsDS --> ColorTex
    DrawPointsDS --> AlphaTex
    DrawDensity --> ColorTex
    DrawDensity --> AlphaTex
    
    ColorTex --> GammaCorrect
    AlphaTex --> GammaCorrect
    GammaCorrect --> Canvas
```

**Sources:** [packages/component/src/lib/webgpu_renderer/program.wgsl:1-534]()

### Density Accumulation Pipeline

The `accumulate` compute shader builds a density grid by splatting each point onto a 2D grid using bilinear interpolation. The grid resolution is specified by `uniforms.density_width` and `uniforms.density_height`.

**Algorithm:**
1. Transform point coordinates to grid space via `uniforms.matrix`
2. Compute bilinear weights for 4 adjacent grid cells
3. Use atomic operations to accumulate weights into `count_buffer`
4. Handle multiple categories by using separate grid planes per category

The atomic operations use a fixed-point representation with `ACCUMULATE_UNIT = 4096` to maintain precision [packages/component/src/lib/webgpu_renderer/program.wgsl:83-118]().

**Sources:** [packages/component/src/lib/webgpu_renderer/program.wgsl:83-118]()

### Gaussian Blur Pipeline (Deriche IIR Filter)

The blur is implemented as a separable 2-pass filter using the Deriche IIR (Infinite Impulse Response) algorithm, which provides O(n) complexity regardless of kernel size.

**Stage 1**: Vertical blur (`gaussian_blur_stage_1`)
- Processes columns of the density grid
- Each thread handles one column across all categories
- Dispatch: `[density_width, category_count]` workgroups

**Stage 2**: Horizontal blur (`gaussian_blur_stage_2`)
- Processes rows of the density grid
- Each thread handles one row across all categories
- Dispatch: `[density_height, category_count]` workgroups

The `deriche_conv_1d` function implements the core IIR filter with both causal and anti-causal passes. It includes optimizations to skip processing runs of zeros [packages/component/src/lib/webgpu_renderer/program.wgsl:331-389]().

**Filter coefficients** (`kde_causal`, `kde_anticausal`, `kde_a`) are precomputed based on the desired Gaussian bandwidth and passed via the uniforms buffer.

**Sources:** [packages/component/src/lib/webgpu_renderer/program.wgsl:296-389]()

### Point Rendering Pipelines

#### Standard Point Rendering

The `points_vs` vertex shader generates 4 vertices per point instance using `@builtin(instance_index)` and `@builtin(vertex_index)`:

- **Topology**: `triangle-strip` (4 vertices form 2 triangles)
- **Vertex positions**: Corners of a square sprite in screen space
- **Size**: `uniforms.point_size` in pixels

The fragment shader `points_fs` applies circular anti-aliasing by computing the distance from the sprite center and producing a smooth falloff [packages/component/src/lib/webgpu_renderer/program.wgsl:130-156]().

#### Downsampled Point Rendering

When downsampling is active, `points_downsampled_vs` reads from `point_data_read` (bind group 2) to determine if a point should be rendered:

```wgsl
let point_data = point_data_read[instance];
if (point_data < 0.0) {
  // Discard by setting out-of-viewport position
  out.position = vec4<f32>(-1000, -1000, 0.0, 1.0);
  return out;
}
```

This approach avoids fragment shader invocations for culled points [packages/component/src/lib/webgpu_renderer/program.wgsl:510-533]().

**Blend mode**: Both pipelines use additive blending (`srcFactor: "one", dstFactor: "one"`) for order-independent transparency accumulation.

**Sources:** [packages/component/src/lib/webgpu_renderer/program.wgsl:130-156](), [packages/component/src/lib/webgpu_renderer/program.wgsl:510-533](), [packages/component/src/lib/webgpu_renderer/draw_points.ts:1-132]()

### Density Map Rendering Pipeline

The `draw_density_map_vs` / `draw_density_map_fs` pipeline renders a fullscreen quad that samples from the blurred density grid.

**Fragment shader operations:**

1. **Bilinear interpolation**: `get_density(px, py, category)` samples the density grid with sub-pixel accuracy [packages/component/src/lib/webgpu_renderer/program.wgsl:190-202]()

2. **Quantization**: Density values are quantized using `uniforms.quantization_step` for stepped contours [packages/component/src/lib/webgpu_renderer/program.wgsl:204-207]()

3. **Sobel edge detection**: `get_density_quantized_sobel()` computes gradients on the quantized density for contour edges [packages/component/src/lib/webgpu_renderer/program.wgsl:209-222]()

4. **Multi-category blending**: Iterates over all categories, accumulating color and log(1-α) [packages/component/src/lib/webgpu_renderer/program.wgsl:224-256]()

**Sources:** [packages/component/src/lib/webgpu_renderer/program.wgsl:162-256]()

### Gamma Correction and Compositing Pipeline

The final `gamma_correction_vs` / `gamma_correction_fs` pipeline resolves the accumulated buffers into the final image:

**Order-Independent Transparency Resolution:**
```wgsl
let sum_color = textureSample(color_texture, ...);
let sum_log_one_minus_alpha = textureSample(log1malpha_texture, ...).r;

// Resolve: color / accumulated_alpha * (1 - product_of_transmittances)
color = sum_color / sum_color.a * (1.0 - exp(sum_log_one_minus_alpha));

// Composite with background
color = color + uniforms.background_color * (1 - color.a);

// Gamma correction
let rgb = pow(color.rgb, vec3(1.0 / uniforms.gamma));
```

The `view_xy_scaler` uniform handles viewport aspect ratio to ensure the rendered output matches the canvas dimensions [packages/component/src/lib/webgpu_renderer/program.wgsl:258-291]().

**Sources:** [packages/component/src/lib/webgpu_renderer/program.wgsl:258-291]()

---

## Downsampling System

The downsampling system enables interactive rendering of datasets exceeding the `downsampleMaxPoints` threshold (default: 4,000,000) by selectively culling points while preserving visual fidelity.

### Two-Pass Compute Shader Architecture

```mermaid
graph TB
    subgraph "Pass 1: Viewport Culling + Density Lookup"
        Input1["For each point (2D dispatch)"]
        Transform1["Transform to viewport coords<br/>via uniforms.matrix"]
        BoundsCheck["In viewport?<br/>[-1, 1] × [-1, 1]"]
        IncrementVisible["atomicAdd(&downsample_counters[0], 1)"]
        LookupDensity["Sample blur_buffer<br/>at point location"]
        StoreDensity["point_data[i] = density<br/>(positive = visible)"]
        StoreHidden["point_data[i] = -1.0<br/>(culled)"]
        TrackMax["atomicMax(&downsample_counters[1],<br/>density_fixed)"]
        
        Input1 --> Transform1
        Transform1 --> BoundsCheck
        BoundsCheck -->|"Yes"| IncrementVisible
        IncrementVisible --> LookupDensity
        LookupDensity --> StoreDensity
        StoreDensity --> TrackMax
        BoundsCheck -->|"No"| StoreHidden
    end
    
    subgraph "Pass 2: Probabilistic Sampling"
        Input2["For each point"]
        CheckVisible["point_data[i] >= 0?"]
        ReadCounters["visible_count = counters[0]<br/>max_density = counters[1]"]
        CheckLimit["visible_count <= render_limit?"]
        Accept["Keep (density >= 0)"]
        ComputeProb["base_rate = limit / visible_count<br/>inverse_weight = 1 / (1 + norm_density × weight)<br/>final_prob = base_rate × inverse_weight × 2"]
        Random["rand = pcg_hash(index ⊕ frame_seed)"]
        TestProb["rand < final_prob?"]
        Reject["point_data[i] = -1.0"]
        
        Input2 --> CheckVisible
        CheckVisible -->|"No (culled)"| End2["Skip"]
        CheckVisible -->|"Yes"| ReadCounters
        ReadCounters --> CheckLimit
        CheckLimit -->|"Yes"| Accept
        CheckLimit -->|"No"| ComputeProb
        ComputeProb --> Random
        Random --> TestProb
        TestProb -->|"Yes"| Accept
        TestProb -->|"No"| Reject
    end
```

**Sources:** [packages/component/src/lib/webgpu_renderer/program.wgsl:405-504](), [packages/component/src/lib/webgpu_renderer/downsample.ts:1-247]()

### Pass 1: Viewport Culling

The `downsample_viewport_cull` compute shader performs two operations per point:

1. **Spatial culling**: Tests if the transformed point falls within the viewport bounds
2. **Density lookup**: For visible points, samples the blurred density grid at the point's location

The shader accumulates density across all categories and stores it in `point_data[index]`. A negative value indicates the point is outside the viewport [packages/component/src/lib/webgpu_renderer/program.wgsl:413-453]().

**Atomic counters:**
- `downsample_counters[0]`: Count of visible points
- `downsample_counters[1]`: Maximum density (fixed-point, scaled by 65536)

### Pass 2: Density-Based Probabilistic Sampling

The `downsample_density_sample` shader computes acceptance probability using inverse density weighting:

```
normalized_density = density / max_density
inverse_weight = 1 / (1 + normalized_density × density_weight)
final_prob = min(1.0, base_rate × inverse_weight × 2.0)
```

**Key parameters:**
- `density_weight` (default: 5): Higher values increase culling in dense regions
- `frame_seed`: Changes per frame to avoid temporal aliasing

The shader uses PCG hash for deterministic randomness, ensuring stable frame-to-frame results [packages/component/src/lib/webgpu_renderer/program.wgsl:459-504]().

**Sources:** [packages/component/src/lib/webgpu_renderer/program.wgsl:459-504]()

### 2D Dispatch for Large Point Counts

To handle datasets exceeding 65,536 workgroups (the typical GPU limit), the system uses 2D dispatch with a fixed stride:

```typescript
const WORKGROUPS_X = 256;
const THREADS_PER_ROW = WORKGROUPS_X * WORKGROUP_SIZE; // 65,536

function computeDispatch(count: number): [number, number] {
  const totalWorkgroups = Math.ceil(count / WORKGROUP_SIZE);
  if (totalWorkgroups <= WORKGROUPS_X) {
    return [totalWorkgroups, 1];
  }
  const y = Math.ceil(count / THREADS_PER_ROW);
  return [WORKGROUPS_X, y];
}
```

The shader computes the linear index as `index = id.y * 65536 + id.x` [packages/component/src/lib/webgpu_renderer/downsample.ts:7-22]().

**Sources:** [packages/component/src/lib/webgpu_renderer/downsample.ts:7-22](), [packages/component/src/lib/webgpu_renderer/program.wgsl:411-414]()

### Bind Group Layout

The downsampling system uses bind group 3 for compute shaders and bind group 2 for vertex shaders:

| Bind Group | Usage | Buffers |
|------------|-------|---------|
| Group 3 (compute) | Read-write access | `downsample_uniforms`, `downsample_counters`, `point_data` |
| Group 2 (vertex) | Read-only access | `point_data_read` (same as `point_data`) |

This separation is necessary because WebGPU requires read-only storage buffers in vertex shaders [packages/component/src/lib/webgpu_renderer/downsample.ts:24-113]().

**Sources:** [packages/component/src/lib/webgpu_renderer/downsample.ts:24-113]()

---

## Order-Independent Transparency

The renderer implements order-independent transparency (OIT) using logarithmic alpha accumulation, which correctly blends overlapping semi-transparent primitives regardless of draw order.

### Mathematical Foundation

For `N` overlapping layers with colors `c_i` and alpha values `α_i`, the correct composite is:

```
final_color = Σ(c_i × α_i × Π(1 - α_j for j < i)) / final_alpha
final_alpha = 1 - Π(1 - α_i)
```

Using logarithms:
```
log(final_transmittance) = Σ log(1 - α_i)
```

### Implementation

Each fragment shader outputs two values:

```wgsl
struct FragmentOutput {
  @location(0) color: vec4<f32>,           // Pre-multiplied by alpha
  @location(1) log1malpha: f32,            // log(1 - alpha)
}
```

Both textures use additive blending. The gamma correction shader resolves:

```wgsl
let accumulated_alpha = sum_color.a;
let transmittance_product = exp(sum_log_one_minus_alpha);
let final_alpha = 1.0 - transmittance_product;
color = (sum_color / accumulated_alpha) * final_alpha;
```

This technique requires only two render targets and works with any blend order [packages/component/src/lib/webgpu_renderer/program.wgsl:41-44](), [packages/component/src/lib/webgpu_renderer/program.wgsl:149-156](), [packages/component/src/lib/webgpu_renderer/program.wgsl:279-284]().

**Sources:** [packages/component/src/lib/webgpu_renderer/program.wgsl:41-44](), [packages/component/src/lib/webgpu_renderer/program.wgsl:149-156](), [packages/component/src/lib/webgpu_renderer/program.wgsl:279-291]()

---

## Viewport and Coordinate Transformations

The `Viewport` class manages coordinate transformations between data space, normalized device coordinates (NDC), and pixel coordinates.

### Transformation Matrix

The viewport state `{x, y, scale}` is converted to a 3×3 transformation matrix:

```typescript
let sx = scale;
let sy = scale;
if (width < height) {
  sx *= height / width;  // Adjust for aspect ratio
} else {
  sy *= width / height;
}
matrix = [sx, 0, 0, 0, sy, 0, -x * sx, -y * sy, 1];
```

This matrix transforms data coordinates `(x, y, 1)` to NDC `[-1, 1] × [-1, 1]` [packages/component/src/lib/viewport_utils.ts:31-45]().

### Coordinate Conversion Functions

The `Viewport` class provides optimized conversion functions:

| Function | Purpose | Formula |
|----------|---------|---------|
| `pixelLocation(x, y)` | Data → Pixel | `(x * kx + bx, y * ky + by)` |
| `coordinateAtPixel(px, py)` | Pixel → Data | `((px - bx) / kx, (py - by) / ky)` |
| `scale()` | Scale factor | `abs(pixel_kx)` |

The coefficients `kx, ky, bx, by` are precomputed from the matrix to avoid repeated calculations [packages/component/src/lib/viewport_utils.ts:46-78]().

### Usage in Rendering

The transformation matrix is uploaded to the GPU via `uniforms.matrix` and used throughout the shaders:

```wgsl
let pos = uniforms.matrix * point.position;  // vec3(x, y, 1)
```

All density accumulation, point rendering, and selection queries use this consistent transformation [packages/component/src/lib/webgpu_renderer/program.wgsl:102](), [packages/component/src/lib/webgpu_renderer/program.wgsl:139]().

**Sources:** [packages/component/src/lib/viewport_utils.ts:1-79](), [packages/component/src/lib/webgpu_renderer/program.wgsl:5-27]()

---

## Rendering Execution Flow

```mermaid
graph TB
    SetProps["renderer.setProps({...})"]
    NeedsRender{"Props changed?"}
    RequestFrame["requestAnimationFrame(render)"]
    
    subgraph "Render Function"
        UpdateCanvas["Update canvas dimensions"]
        
        subgraph "Density Mode Path"
            ClearCounters["encoder.clearBuffer(count_buffer)"]
            Accumulate["Dispatch: accumulate"]
            BlurV["Dispatch: gaussian_blur_stage_1"]
            BlurH["Dispatch: gaussian_blur_stage_2"]
        end
        
        subgraph "Point Rendering Path"
            CheckDS{"Downsampling active?"}
            DSPass1["Dispatch: downsample_viewport_cull"]
            DSPass2["Dispatch: downsample_density_sample"]
            DrawStandard["RenderPass: points_vs/points_fs"]
            DrawDS["RenderPass: points_downsampled_vs/points_fs"]
        end
        
        DrawDensityMap["RenderPass: draw_density_map_vs/_fs"]
        GammaPass["RenderPass: gamma_correction_vs/_fs"]
        Submit["device.queue.submit([encoder.finish()])"]
    end
    
    SetProps --> NeedsRender
    NeedsRender -->|"Yes"| RequestFrame
    RequestFrame --> UpdateCanvas
    
    UpdateCanvas --> ClearCounters
    ClearCounters --> Accumulate
    Accumulate --> BlurV
    BlurV --> BlurH
    
    BlurH --> CheckDS
    CheckDS -->|"Yes"| DSPass1
    DSPass1 --> DSPass2
    DSPass2 --> DrawDS
    CheckDS -->|"No"| DrawStandard
    
    DrawStandard --> DrawDensityMap
    DrawDS --> DrawDensityMap
    DrawDensityMap --> GammaPass
    GammaPass --> Submit
```

The `render()` function is called via `requestAnimationFrame` when props change. It creates a `GPUCommandEncoder`, records all compute and render passes, and submits the command buffer to the GPU queue [packages/component/src/lib/embedding_view/EmbeddingViewImpl.svelte:282-299]().

**Sources:** [packages/component/src/lib/embedding_view/EmbeddingViewImpl.svelte:282-299](), [packages/component/src/lib/embedding_view/EmbeddingViewImpl.svelte:247-280]()

---

# Page: Component System

# Component System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/component/src/lib/embedding_view/EmbeddingViewImpl.svelte](packages/component/src/lib/embedding_view/EmbeddingViewImpl.svelte)
- [packages/component/src/lib/embedding_view/labels.ts](packages/component/src/lib/embedding_view/labels.ts)
- [packages/component/src/lib/viewport_utils.ts](packages/component/src/lib/viewport_utils.ts)
- [packages/viewer/src/charts/basic/types.ts](packages/viewer/src/charts/basic/types.ts)
- [packages/viewer/src/charts/chart_types.ts](packages/viewer/src/charts/chart_types.ts)

</details>



The Component System provides the visualization component library that powers Embedding Atlas. It consists of reusable Svelte components organized into a registry-based architecture, with the core `EmbeddingViewImpl` component handling GPU-accelerated rendering of embedding visualizations. This system includes chart types, layout managers, viewport controls, and label placement algorithms.

For information about the rendering pipeline and GPU shaders, see [Rendering Pipeline](#3.6). For data integration patterns, see [Data Integration with Mosaic](#4.5). For the application-level structure, see [Viewer Application](#4.4).

## Component Architecture

The component system is organized into distinct layers that work together to provide a complete visualization experience. Components are registered in a centralized registry and instantiated based on specification objects.

### Component Layer Hierarchy

```mermaid
graph TB
    subgraph "Application Container"
        Viewer["Viewer.svelte<br/>Application root"]
    end
    
    subgraph "Layout Layer"
        Dashboard["Dashboard Layout<br/>Grid-based panels"]
        ListLayout["List Layout<br/>Vertical stacking"]
    end
    
    subgraph "Chart Type Layer"
        ChartRegistry["Chart Registry<br/>chartTypes: Record<string, Component>"]
        Embedding["Embedding<br/>type: 'embedding'"]
        CountPlot["CountPlot<br/>type: 'count-plot'"]
        ChartSpec["Chart<br/>Mosaic-based charts"]
        Table["Table<br/>type: 'table'"]
        Builder["Builder<br/>type: 'builder'"]
    end
    
    subgraph "Core Visualization"
        EmbeddingViewImpl["EmbeddingViewImpl.svelte<br/>Props<Selection> interface"]
        ViewportMgmt["Viewport<br/>viewport_utils.ts"]
        LabelSystem["Label Layout<br/>labels.ts"]
        TooltipContainer["TooltipContainer<br/>Tooltip positioning"]
    end
    
    subgraph "Renderer Interface"
        RendererInterface["EmbeddingRenderer<br/>interface"]
        WebGPU["EmbeddingRendererWebGPU"]
        WebGL2["EmbeddingRendererWebGL2"]
    end
    
    Viewer --> Dashboard
    Viewer --> ListLayout
    Dashboard --> ChartRegistry
    ListLayout --> ChartRegistry
    ChartRegistry --> Embedding
    ChartRegistry --> CountPlot
    ChartRegistry --> ChartSpec
    ChartRegistry --> Table
    ChartRegistry --> Builder
    Embedding --> EmbeddingViewImpl
    EmbeddingViewImpl --> ViewportMgmt
    EmbeddingViewImpl --> LabelSystem
    EmbeddingViewImpl --> TooltipContainer
    EmbeddingViewImpl --> RendererInterface
    RendererInterface --> WebGPU
    RendererInterface --> WebGL2
```

**Sources:** [packages/component/src/lib/embedding_view/EmbeddingViewImpl.svelte:1-839](), [packages/viewer/src/charts/chart_types.ts:1-382]()

## Chart Type Registry

The chart system uses a centralized registry pattern where chart components are registered with string identifiers. The registry maps chart type strings to Svelte component implementations and configuration options.

### Registry Implementation

The registry maintains three data structures:

| Data Structure | Type | Purpose |
|---|---|---|
| `chartTypes` | `Record<string, ChartComponent>` | Maps type strings to component classes |
| `chartTypeOptions` | `Record<string, ChartTypeOptions>` | Stores per-type configuration options |
| `chartBuilders` | `ChartBuilderDescription[]` | Array of builder definitions for chart creation UI |

```mermaid
graph LR
    subgraph "Registration Functions"
        RegisterType["registerChartType()<br/>chart_types.ts:38-41"]
        RegisterBuilder["registerChartBuilder()<br/>chart_types.ts:43-45"]
    end
    
    subgraph "Registry Storage"
        TypesMap["chartTypes<br/>Record<string, ChartComponent>"]
        OptionsMap["chartTypeOptions<br/>Record<string, ChartTypeOptions>"]
        BuildersArray["chartBuilders<br/>ChartBuilderDescription[]"]
    end
    
    subgraph "Lookup Functions"
        FindComponent["findChartComponent()<br/>chart_types.ts:47-59"]
        FindOptions["findChartTypeOptions()<br/>chart_types.ts:61-73"]
        GetBuilders["chartBuilderDescriptions()<br/>chart_types.ts:75-77"]
    end
    
    RegisterType --> TypesMap
    RegisterType --> OptionsMap
    RegisterBuilder --> BuildersArray
    TypesMap --> FindComponent
    OptionsMap --> FindOptions
    BuildersArray --> GetBuilders
```

**Sources:** [packages/viewer/src/charts/chart_types.ts:34-77]()

### Registered Chart Types

The system includes eight built-in chart types registered at module initialization:

| Type String | Component | Supports Edit Mode | Description |
|---|---|---|---|
| `"builder"` | `Builder` | No | Interactive chart creation UI |
| `"count-plot"` | `CountPlot` | No | Categorical frequency distribution |
| `"embedding"` | `Embedding` | No | 2D embedding scatter plot |
| `"predicates"` | `Predicates` | No | SQL predicate filter editor |
| `"table"` | `Table` | No | Tabular data display |
| `"markdown"` | `Markdown` | Yes | Markdown content renderer |
| `"content-viewer"` | `ContentViewer` | No | Field content display for selected point |
| (no type) | `Chart` | No | Generic Mosaic-based chart (default) |

**Sources:** [packages/viewer/src/charts/chart_types.ts:80-88]()

### Chart Type Specifications

Each chart type defines a TypeScript interface for its specification:

```mermaid
graph TB
    subgraph "Specification Types"
        CountPlotSpec["CountPlotSpec<br/>basic/types.ts:5-31"]
        EmbeddingSpec["EmbeddingSpec<br/>embedding/types.ts"]
        PredicatesSpec["PredicatesSpec<br/>basic/types.ts:33-37"]
        MarkdownSpec["MarkdownSpec<br/>basic/types.ts:39-43"]
        ContentViewerSpec["ContentViewerSpec<br/>basic/types.ts:45-49"]
        TableSpec["TableSpec<br/>table/types.ts"]
        ChartSpec["ChartSpec<br/>spec/spec.ts"]
    end
    
    subgraph "Spec Fields"
        Type["type: string<br/>Chart type identifier"]
        Title["title?: string<br/>Display title"]
        Data["data: object<br/>Data field mappings"]
        Config["...type-specific config"]
    end
    
    CountPlotSpec --> Type
    CountPlotSpec --> Title
    CountPlotSpec --> Data
    CountPlotSpec --> Config
```

**Sources:** [packages/viewer/src/charts/basic/types.ts:1-50]()

#### CountPlotSpec Structure

```typescript
interface CountPlotSpec {
  type: "count-plot";
  title?: string;
  data: {
    field: SQLField;        // The data field to plot
    isList?: boolean;       // If field contains list[str] data
  };
  limit?: number;           // Max categories to show (default 10)
  labels?: "%" | "#" | "#/#";  // Labeling method
  order?: "total-descending" | "total-ascending" | 
          "selected-descending" | "selected-ascending" | 
          "alphabetical" | string[];
}
```

**Sources:** [packages/viewer/src/charts/basic/types.ts:5-31]()

## Core Visualization Component

The `EmbeddingViewImpl` component serves as the primary visualization component for embedding scatter plots. It handles rendering, interaction, viewport management, label placement, and selection state.

### Component Interface

The component accepts a generic `Props<Selection>` interface where `Selection` extends `SelectionBase`:

```mermaid
graph TB
    subgraph "Props Interface"
        Data["data<br/>x, y: Float32Array<br/>category: Uint8Array | null"]
        Display["Display Properties<br/>width, height, pixelRatio<br/>theme, config"]
        Interaction["Interaction State<br/>tooltip, selection<br/>rangeSelection"]
        Viewport["Viewport State<br/>defaultViewportState<br/>viewportState"]
        Queries["Query Functions<br/>querySelection<br/>queryClusterLabels"]
        Callbacks["Event Callbacks<br/>onViewportState<br/>onTooltip, onSelection"]
        Custom["Custom Components<br/>customTooltip<br/>customOverlay"]
    end
    
    subgraph "Component State"
        Renderer["renderer: EmbeddingRenderer | null"]
        ClusterLabels["clusterLabels: LabelWithPlacement[]"]
        SelectionMode["selectionMode: 'marquee' | 'lasso' | 'none'"]
        Canvas["canvas: HTMLCanvasElement | null"]
    end
    
    Data --> Renderer
    Display --> Renderer
    Viewport --> Renderer
    Interaction --> ClusterLabels
    Queries --> ClusterLabels
```

**Sources:** [packages/component/src/lib/embedding_view/EmbeddingViewImpl.svelte:3-33]()

### Props Interface Definition

The `Props<Selection>` interface defines 26 parameters:

| Category | Props | Type |
|---|---|---|
| **Data** | `data` | `{ x: Float32Array, y: Float32Array, category: Uint8Array \| null }` |
| | `categoryCount` | `number` |
| | `categoryColors` | `string[] \| null` |
| | `totalCount` | `number \| null` |
| | `maxDensity` | `number \| null` |
| **Display** | `width`, `height` | `number` |
| | `pixelRatio` | `number` |
| | `theme` | `ThemeConfig \| null` |
| | `config` | `EmbeddingViewConfig \| null` |
| **Labels** | `labels` | `Label[] \| null` |
| | `queryClusterLabels` | `(clusters: Rectangle[][]) => Promise<(string \| null)[]> \| null` |
| **Interaction** | `tooltip` | `Selection \| null` |
| | `selection` | `Selection[] \| null` |
| | `rangeSelection` | `Rectangle \| Point[] \| null` |
| | `querySelection` | `(x: number, y: number, unitDistance: number) => Promise<Selection \| null> \| null` |
| **Viewport** | `defaultViewportState` | `ViewportState \| null` |
| | `viewportState` | `ViewportState \| null` |
| **Callbacks** | `onViewportState` | `(value: ViewportState) => void \| null` |
| | `onTooltip` | `(value: Selection \| null) => void \| null` |
| | `onSelection` | `(value: Selection[] \| null) => void \| null` |
| | `onRangeSelection` | `(value: Rectangle \| Point[] \| null) => void \| null` |
| **Customization** | `customTooltip` | `CustomComponent<HTMLDivElement, { tooltip: Selection }> \| null` |
| | `customOverlay` | `CustomComponent<HTMLDivElement, { proxy: OverlayProxy }> \| null` |
| **Cache** | `cache` | `Cache \| null` |

**Sources:** [packages/component/src/lib/embedding_view/EmbeddingViewImpl.svelte:3-33]()

### Renderer Initialization

The component initializes either a WebGPU or WebGL2 renderer based on browser capabilities:

```mermaid
graph TB
    OnMount["onMount()<br/>line 383"]
    CheckWebGPU["isWebGPUAvailable()<br/>line 387"]
    SetupWebGPU["setupWebGPURenderer()<br/>line 325-373"]
    SetupWebGL["setupWebGLRenderer()<br/>line 301-323"]
    
    CreateWebGPU["Create WebGPU Context<br/>navigator.gpu.requestAdapter()<br/>line 333-336"]
    RequestDevice["Request Device<br/>adapter.requestDevice()<br/>line 350"]
    ConfigureCanvas["Configure Canvas<br/>context.configure()<br/>line 363-367"]
    RendererWebGPU["new EmbeddingRendererWebGPU<br/>line 369"]
    
    CreateWebGL["Create WebGL2 Context<br/>canvas.getContext('webgl2')<br/>line 305"]
    EnableExtensions["Enable Extensions<br/>EXT_color_buffer_float<br/>EXT_float_blend<br/>line 306-308"]
    RendererWebGL["new EmbeddingRendererWebGL2<br/>line 309"]
    
    OnMount --> CheckWebGPU
    CheckWebGPU -->|Available| SetupWebGPU
    CheckWebGPU -->|Unavailable| SetupWebGL
    SetupWebGPU --> CreateWebGPU
    CreateWebGPU --> RequestDevice
    RequestDevice --> ConfigureCanvas
    ConfigureCanvas --> RendererWebGPU
    SetupWebGL --> CreateWebGL
    CreateWebGL --> EnableExtensions
    EnableExtensions --> RendererWebGL
```

**Sources:** [packages/component/src/lib/embedding_view/EmbeddingViewImpl.svelte:301-393]()

### Interaction Handling

The component implements three interaction modes:

```mermaid
graph TB
    InteractionHandler["interactionHandler<br/>@embedding-atlas/utils<br/>line 718-722"]
    
    OnClick["onClick()<br/>line 503-530"]
    OnDrag["onDrag()<br/>line 431-501"]
    OnHover["onHover()<br/>line 547-555"]
    OnWheel["onWheel()<br/>line 405-410"]
    
    InteractionHandler --> OnClick
    InteractionHandler --> OnDrag
    InteractionHandler --> OnHover
    InteractionHandler --> OnWheel
    
    subgraph "Drag Modes"
        Pan["Pan Mode<br/>Update viewport position<br/>line 483-499"]
        Marquee["Marquee Mode<br/>Rectangle selection<br/>line 448-465"]
        Lasso["Lasso Mode<br/>Polygon selection<br/>line 467-481"]
    end
    
    subgraph "Click Actions"
        ToggleSelection["Toggle Selection<br/>Shift/Ctrl/Meta modifier<br/>line 512-523"]
        SetSingleSelection["Set Single Selection<br/>No modifier<br/>line 524-527"]
        ClearSelection["Clear Selection<br/>Click empty space<br/>line 509-510"]
    end
    
    OnDrag --> Pan
    OnDrag --> Marquee
    OnDrag --> Lasso
    OnClick --> ToggleSelection
    OnClick --> SetSingleSelection
    OnClick --> ClearSelection
    OnWheel --> ZoomAtPoint["onZoom()<br/>Scale viewport<br/>line 412-429"]
```

**Sources:** [packages/component/src/lib/embedding_view/EmbeddingViewImpl.svelte:405-570]()

### Viewing Parameter Calculation

The `viewingParameters` function computes rendering parameters based on density and zoom level:

```mermaid
graph LR
    subgraph "Inputs"
        MaxDensity["maxDensity<br/>Total point density"]
        MinDensity["minimumDensity<br/>Threshold value"]
        Scale["scale<br/>Current zoom level"]
        ViewDimensions["pixelWidth<br/>pixelHeight<br/>pixelRatio"]
        UserPointSize["userPointSize<br/>Manual override"]
    end
    
    subgraph "Calculations"
        PointDensity["maxPointDensity<br/>Density per CSS pixel<br/>line 54-56"]
        ThresholdCalc["threshold<br/>Scale where density = minDensity<br/>line 61"]
        Factor["factor<br/>Interpolation value [-1, 1]<br/>line 65"]
        PointSizeCalc["pointSize<br/>Automatic or manual<br/>line 67-75"]
    end
    
    subgraph "Outputs"
        DensityScaler["densityScaler<br/>line 58"]
        DensityAlpha["densityAlpha<br/>line 77"]
        PointsAlpha["pointsAlpha<br/>line 78"]
        PointSize["pointSize<br/>line 84"]
        PointAlpha["pointAlpha: 0.7<br/>line 85"]
        ContoursAlpha["contoursAlpha<br/>line 83"]
        DensityBandwidth["densityBandwidth: 20<br/>line 87"]
    end
    
    MaxDensity --> PointDensity
    Scale --> PointDensity
    ViewDimensions --> PointDensity
    PointDensity --> ThresholdCalc
    MinDensity --> ThresholdCalc
    ThresholdCalc --> Factor
    Scale --> Factor
    Factor --> DensityAlpha
    Factor --> PointsAlpha
    UserPointSize --> PointSizeCalc
    PointDensity --> PointSizeCalc
    ViewDimensions --> PointSizeCalc
    PointSizeCalc --> PointSize
```

**Sources:** [packages/component/src/lib/embedding_view/EmbeddingViewImpl.svelte:44-89]()

## Viewport Management

The `Viewport` class handles coordinate system transformations between data coordinates and screen pixels. It maintains an affine transformation matrix and provides efficient conversion functions.

### Viewport Class Structure

```mermaid
graph TB
    subgraph "Viewport Class"
        Constructor["constructor()<br/>viewport_utils.ts:17-22"]
        UpdateCoeffs["updateCoefficients()<br/>line 31-45"]
    end
    
    subgraph "State"
        ViewportState["viewport: ViewportState<br/>x, y, scale"]
        Dimensions["width, height: number"]
        Matrix["_matrix: Matrix3<br/>Affine transform"]
        Coefficients["_pixel_kx, _pixel_bx<br/>_pixel_ky, _pixel_by<br/>Linear coefficients"]
    end
    
    subgraph "Methods"
        GetMatrix["matrix(): Matrix3<br/>line 47-49"]
        GetScale["scale(): number<br/>line 51-53"]
        PixelLocation["pixelLocation(x, y)<br/>line 55-57"]
        CoordinateAtPixel["coordinateAtPixel(px, py)<br/>line 59-61"]
        PixelLocationFunction["pixelLocationFunction()<br/>line 63-69"]
        CoordinateAtPixelFunction["coordinateAtPixelFunction()<br/>line 71-77"]
    end
    
    Constructor --> UpdateCoeffs
    ViewportState --> UpdateCoeffs
    Dimensions --> UpdateCoeffs
    UpdateCoeffs --> Matrix
    UpdateCoeffs --> Coefficients
    Matrix --> GetMatrix
    Coefficients --> GetScale
    Coefficients --> PixelLocation
    Coefficients --> CoordinateAtPixel
    Coefficients --> PixelLocationFunction
    Coefficients --> CoordinateAtPixelFunction
```

**Sources:** [packages/component/src/lib/viewport_utils.ts:1-79]()

### Coordinate Transformation

The viewport implements aspect-ratio-aware coordinate transformations:

| Operation | Formula | Line Reference |
|---|---|---|
| **Matrix Coefficients** | `sx = scale * (height/width if width < height else 1)` | [viewport_utils.ts:33-38]() |
| | `sy = scale * (width/height if height < width else 1)` | |
| **Pixel X** | `px = x * _pixel_kx + _pixel_bx` | [viewport_utils.ts:56]() |
| | `where _pixel_kx = (sx * width) / 2` | [viewport_utils.ts:41]() |
| | `_pixel_bx = ((−x*sx + 1) * width) / 2` | [viewport_utils.ts:42]() |
| **Pixel Y** | `py = y * _pixel_ky + _pixel_by` | [viewport_utils.ts:56]() |
| | `where _pixel_ky = (−sy * height) / 2` | [viewport_utils.ts:43]() |
| | `_pixel_by = ((−y*sy + 1) * height) / 2` | [viewport_utils.ts:44]() |
| **Inverse X** | `x = (px − _pixel_bx) / _pixel_kx` | [viewport_utils.ts:60]() |
| **Inverse Y** | `y = (py − _pixel_by) / _pixel_ky` | [viewport_utils.ts:60]() |

**Sources:** [packages/component/src/lib/viewport_utils.ts:31-77]()

### ViewportState Type

The `ViewportState` type represents the canonical viewport configuration:

```typescript
interface ViewportState {
  x: number;      // X coordinate of viewport center
  y: number;      // Y coordinate of viewport center
  scale: number;  // Zoom scale factor
}
```

This state is used throughout the system for viewport synchronization and is passed to renderers, label layout algorithms, and cluster generation functions.

**Sources:** [packages/component/src/lib/utils.ts](), [packages/component/src/lib/embedding_view/EmbeddingViewImpl.svelte:24]()

## Label System

The label system generates, layouts, and displays text labels for clusters in the embedding space. It implements hierarchical visibility based on zoom level to prevent label overcrowding.

### Label Generation Pipeline

```mermaid
graph TB
    subgraph "Cluster Detection"
        GenerateClusters["generateClusters()<br/>line 572-604"]
        DensityMap["renderer.densityMap()<br/>1000x1000 resolution<br/>line 578"]
        FindClusters["findClusters()<br/>worker/index.js<br/>line 579"]
        FilterClusters["Filter by density threshold<br/>default: 0.005<br/>line 603"]
    end
    
    subgraph "Label Assignment"
        QueryLabels["queryClusterLabels()<br/>User-provided function<br/>line 631"]
        AssignLabels["Assign labels to clusters<br/>line 632-635"]
    end
    
    subgraph "Label Layout"
        LayoutLabels["layoutLabels()<br/>labels.ts:17-65"]
        MeasureText["measureText()<br/>Calculate bounds<br/>line 31-37"]
        DynamicPlacement["dynamicLabelPlacement()<br/>worker/index.js<br/>line 55"]
    end
    
    subgraph "Label Structure"
        InputLabel["Label<br/>x, y, text<br/>priority, level"]
        LabelWithPlacement["LabelWithPlacement<br/>fontSize, bounds<br/>coordinate, placement<br/>minScale, maxScale"]
    end
    
    GenerateClusters --> DensityMap
    DensityMap --> FindClusters
    FindClusters --> FilterClusters
    FilterClusters --> QueryLabels
    QueryLabels --> AssignLabels
    AssignLabels --> LayoutLabels
    LayoutLabels --> MeasureText
    MeasureText --> DynamicPlacement
    InputLabel --> LayoutLabels
    LayoutLabels --> LabelWithPlacement
```

**Sources:** [packages/component/src/lib/embedding_view/EmbeddingViewImpl.svelte:572-667](), [packages/component/src/lib/embedding_view/labels.ts:1-66]()

### Label Type Definitions

```typescript
// Input label specification
interface Label {
  x: number;              // X coordinate in data space
  y: number;              // Y coordinate in data space
  text: string;           // Label text (may contain \n)
  priority: number;       // Higher priority labels shown first
  level?: number;         // Hierarchy level (0 = top level)
}

// Label with computed placement
interface LabelWithPlacement {
  text: string;
  fontSize: number;       // 14 for level 0, 12 for level 1+
  bounds: Rectangle;      // Bounding box in data coordinates
  locationAtZero: Point;
  coordinate: Point;
  placement: {
    minScale: number;     // Minimum zoom to show label
    maxScale: number;     // Maximum zoom to show label
  } | null;
}
```

**Sources:** [packages/component/src/lib/embedding_view/types.ts](), [packages/component/src/lib/embedding_view/labels.ts:8-15]()

### Cluster Generation

The `generateClusters` function performs density-based cluster detection:

| Step | Operation | Code Reference |
|---|---|---|
| 1. Render density map | Render 1000×1000 density map at specified bandwidth | [EmbeddingViewImpl.svelte:578]() |
| 2. Find connected regions | Call `findClusters()` to detect connected regions | [EmbeddingViewImpl.svelte:579]() |
| 3. Extract cluster properties | Compute mean position, sum density, boundary rectangles | [EmbeddingViewImpl.svelte:581-600]() |
| 4. Filter by threshold | Keep clusters with `sumDensity / maxDensity > threshold` | [EmbeddingViewImpl.svelte:603]() |

**Sources:** [packages/component/src/lib/embedding_view/EmbeddingViewImpl.svelte:572-604]()

### Hierarchical Label Placement

Labels are assigned scale-dependent visibility ranges:

```mermaid
graph LR
    subgraph "Label Levels"
        Level0["Level 0<br/>fontSize: 14<br/>Top-level clusters"]
        Level1["Level 1<br/>fontSize: 12<br/>Sub-clusters"]
    end
    
    subgraph "Scale Ranges"
        MinScale["minScale = 1 / (threshold * 2^level * 1.2)<br/>level < maxLevel<br/>line 49"]
        MaxScale["maxScale = 1 / (threshold * 2^(level-1))<br/>level > minLevel<br/>line 50"]
        NoConstraint["null if level = minLevel or maxLevel<br/>line 49-50"]
    end
    
    subgraph "Visibility"
        Visible["Visible when:<br/>minScale ≤ currentScale ≤ maxScale<br/>EmbeddingViewImpl.svelte:764-765"]
    end
    
    Level0 --> MaxScale
    Level1 --> MinScale
    Level1 --> MaxScale
    MinScale --> Visible
    MaxScale --> Visible
```

**Sources:** [packages/component/src/lib/embedding_view/labels.ts:22-53](), [packages/component/src/lib/embedding_view/EmbeddingViewImpl.svelte:764-765]()

## Chart Builder System

The chart builder system provides an interactive UI for creating charts through a declarative description format. Builders define input fields and a creation function that generates chart specifications.

### ChartBuilderDescription Interface

```typescript
interface ChartBuilderDescription<Spec, T extends readonly UIElement[]> {
  icon: string;                    // Icon identifier
  description: string;             // User-facing description
  ui: T;                          // Array of UI element descriptions
  preview?: boolean;              // Show preview (default true)
  create: (                       // Chart creation function
    values: UIValues<T>,
    context: BuilderContext
  ) => Spec | undefined;
}
```

**Sources:** [packages/viewer/src/charts/builder/builder_description.ts]()

### Registered Chart Builders

The system includes 11 pre-registered chart builders:

```mermaid
graph TB
    subgraph "Statistical Charts"
        CountPlot["Count Plot Builder<br/>icon: 'chart-h-bar'<br/>Field → CountPlotSpec<br/>line 102-123"]
        Histogram["Histogram Builder<br/>icon: 'chart-stacked'<br/>Field + GroupField → ChartSpec<br/>line 125-133"]
        ECDF["eCDF Builder<br/>icon: 'chart-ecdf'<br/>Field → ChartSpec<br/>line 164-187"]
        BoxPlot["Box Plot Builder<br/>icon: 'chart-boxplot'<br/>XField + YField → ChartSpec<br/>line 228-280"]
    end
    
    subgraph "Relational Charts"
        LineChart["Line Chart Builder<br/>icon: 'chart-line'<br/>XField + YField → ChartSpec<br/>line 135-162"]
        Heatmap["Heatmap Builder<br/>icon: 'chart-heatmap'<br/>XField + YField → ChartSpec<br/>line 189-226"]
        Bubble["Bubble Chart Builder<br/>icon: 'chart-bubble'<br/>XField + YField + Color → ChartSpec<br/>line 282-317"]
    end
    
    subgraph "Specialized"
        EmbeddingBuilder["Embedding Builder<br/>icon: 'chart-embedding'<br/>XField + YField + Text → EmbeddingSpec<br/>line 319-339"]
        Predicates["Predicates Builder<br/>icon: 'chart-predicates'<br/>No fields → PredicatesSpec<br/>line 341-349"]
        Markdown["Markdown Builder<br/>icon: 'chart-markdown'<br/>Code → MarkdownSpec<br/>line 351-361"]
        ContentViewer["Content Viewer Builder<br/>icon: 'chart-content-viewer'<br/>Field → ContentViewerSpec<br/>line 363-373"]
    end
    
    subgraph "Advanced"
        CustomSpec["Custom Spec Builder<br/>icon: 'chart-spec'<br/>JSON → ChartSpec<br/>line 375-381"]
    end
```

**Sources:** [packages/viewer/src/charts/chart_types.ts:102-382]()

### Builder UI Element Types

Builders specify UI elements in the `ui` array:

| UI Element Type | Key | Description | Example |
|---|---|---|---|
| `field` | Field selector | Dropdown to select a data field with type constraints | `{ field: { key: "x", label: "Field", types: ["number"], required: true } }` |
| `code` | Code editor | Multi-line code input with syntax highlighting | `{ code: { key: "content", language: "markdown" } }` |
| `spec` | Spec editor | JSON editor for chart specifications | `{ spec: { key: "spec" } }` |

**Sources:** [packages/viewer/src/charts/builder/builder_description.ts]()

### Example: Histogram Builder

```typescript
registerChartBuilder({
  icon: "chart-stacked",
  description: "Create a histogram of a field",
  ui: [
    { field: { key: "x", label: "Field", types: ["number", "string"], required: true } },
    { field: { key: "color", label: "Group Field", types: ["number", "string"] } },
  ] as const,
  create: ({ x, color }): ChartSpec | undefined => histogramSpec(x.name, color?.name),
});
```

This builder:
1. Presents two field selectors (x required, color optional)
2. Constrains field types to numeric or string
3. Calls `histogramSpec()` to generate the chart specification

**Sources:** [packages/viewer/src/charts/chart_types.ts:125-133]()

## Component Lifecycle and Rendering

The component uses Svelte's reactive system to manage rendering lifecycle and state synchronization.

### Reactive Render Pipeline

```mermaid
graph TB
    subgraph "Props Changes"
        PropsChange["Props updated<br/>data, viewport, config, etc."]
    end
    
    subgraph "Effect Processing"
        EffectPre["$effect.pre(() => ...)<br/>line 247-280"]
        SetProps["renderer.setProps()<br/>line 248-264"]
        NeedsRender["needsRender flag<br/>returned by setProps()"]
        CheckLabels["Check if labels need update<br/>line 268-278"]
        UpdateLabels["updateLabels()<br/>line 276"]
    end
    
    subgraph "Render Scheduling"
        SetNeedsRender["setNeedsRender()<br/>line 295-299"]
        RequestFrame["requestAnimationFrame(render)<br/>line 297"]
        RenderFunc["render()<br/>line 282-292"]
    end
    
    subgraph "Render Execution"
        UpdateCanvas["Update canvas dimensions<br/>line 287-290"]
        RendererRender["renderer.render()<br/>line 291"]
    end
    
    PropsChange --> EffectPre
    EffectPre --> SetProps
    SetProps --> NeedsRender
    NeedsRender -->|true| CheckLabels
    CheckLabels --> UpdateLabels
    NeedsRender --> SetNeedsRender
    SetNeedsRender --> RequestFrame
    RequestFrame --> RenderFunc
    RenderFunc --> UpdateCanvas
    UpdateCanvas --> RendererRender
```

**Sources:** [packages/component/src/lib/embedding_view/EmbeddingViewImpl.svelte:247-299]()

### State Synchronization

The component implements shallow equality checks to prevent unnecessary updates:

| State | Setter Function | Comparison | Line Reference |
|---|---|---|---|
| `viewportState` | `setViewportState()` | `deepEquals(viewportState, state)` | [EmbeddingViewImpl.svelte:180-186]() |
| `tooltip` | `setTooltip()` | `deepEquals(tooltip, newValue)` | [EmbeddingViewImpl.svelte:188-194]() |
| `selection` | `setSelection()` | `deepEquals(selection, newValue)` | [EmbeddingViewImpl.svelte:196-202]() |
| `rangeSelection` | `setRangeSelection()` | `deepEquals(rangeSelection, newValue)` | [EmbeddingViewImpl.svelte:204-210]() |

Each setter checks for equality before updating and invokes the corresponding `on*` callback.

**Sources:** [packages/component/src/lib/embedding_view/EmbeddingViewImpl.svelte:180-210]()

## Tooltip System

The tooltip system manages hover popups with positioning logic to keep tooltips visible within the viewport.

### Tooltip Components

```mermaid
graph TB
    subgraph "Tooltip Container"
        TooltipContainer["TooltipContainer.svelte"]
        LocationProp["location: Point<br/>Screen coordinates"]
        AllowInteraction["allowInteraction: boolean<br/>Enable pointer events"]
        TargetHeight["targetHeight: number<br/>Hover target size"]
    end
    
    subgraph "Tooltip Content"
        CustomTooltip["customTooltip: CustomComponent<br/>User-provided renderer"]
        DefaultTooltip["DefaultTooltipRenderer<br/>Built-in renderer<br/>line 669-696"]
        TooltipData["tooltip: Selection<br/>Data to display"]
    end
    
    subgraph "Rendering"
        Position["Calculate position<br/>Keep within viewport"]
        RenderContent["Render content<br/>via CustomComponent"]
    end
    
    LocationProp --> Position
    TargetHeight --> Position
    Position --> TooltipContainer
    CustomTooltip --> RenderContent
    DefaultTooltip --> RenderContent
    TooltipData --> RenderContent
    RenderContent --> TooltipContainer
```

**Sources:** [packages/component/src/lib/embedding_view/EmbeddingViewImpl.svelte:669-696](), [packages/component/src/lib/embedding_view/TooltipContainer.svelte]()

### Default Tooltip Renderer

The built-in tooltip renderer displays selection data:

```typescript
class DefaultTooltipRenderer {
  content: HTMLElement;
  
  constructor(target: HTMLElement, props: { 
    tooltip: Selection; 
    colorScheme: "light" | "dark"; 
    fontFamily: string 
  }) {
    // Create and style content div
    let content = document.createElement("div");
    this.content = content;
    this.update(props);
    target.appendChild(content);
  }

  update(props) {
    // Apply theme-specific styling
    // Display tooltip.text or JSON.stringify(tooltip)
  }
}
```

**Sources:** [packages/component/src/lib/embedding_view/EmbeddingViewImpl.svelte:669-696]()

### Tooltip Throttling

Hover events are throttled to prevent excessive queries:

```typescript
let onHoverThrottle = throttleTooltip(
  async (pointer: CursorValue | null) => {
    let position = pointer ? localCoordinates(pointer) : null;
    if (selection != null && selection.length == 1) {
      // Show selection tooltip if hovering near selected point
      let cSelection = pointLocation(selection[0].x, selection[0].y);
      if (position != null && pointDistance(position, cSelection) < 10) {
        setTooltip(selection[0]);
      }
    } else {
      // Query for tooltip at hover position
      setTooltip(await selectionFromPoint(position));
    }
  },
  () => tooltip != null,  // Keep alive condition
);
```

**Sources:** [packages/component/src/lib/embedding_view/EmbeddingViewImpl.svelte:532-545]()

---

# Page: Core Visualization Components

# Core Visualization Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/component/src/demo/EmbeddingViewDemo.svelte](packages/component/src/demo/EmbeddingViewDemo.svelte)
- [packages/component/src/lib/embedding_view/EmbeddingViewImpl.svelte](packages/component/src/lib/embedding_view/EmbeddingViewImpl.svelte)
- [packages/component/src/lib/embedding_view/embedding_view_config.ts](packages/component/src/lib/embedding_view/embedding_view_config.ts)
- [packages/component/src/lib/embedding_view/labels.ts](packages/component/src/lib/embedding_view/labels.ts)
- [packages/component/src/lib/viewport_utils.ts](packages/component/src/lib/viewport_utils.ts)
- [packages/component/src/lib/webgpu_renderer/downsample.ts](packages/component/src/lib/webgpu_renderer/downsample.ts)
- [packages/component/src/lib/webgpu_renderer/draw_points.ts](packages/component/src/lib/webgpu_renderer/draw_points.ts)
- [packages/component/src/lib/webgpu_renderer/program.wgsl](packages/component/src/lib/webgpu_renderer/program.wgsl)

</details>



## Purpose and Scope

This page documents the core visualization components that render embedding data as interactive 2D scatter plots. These components handle viewport management, user interactions (pan, zoom, selection), label placement, tooltips, and GPU-based rendering. The primary component is `EmbeddingViewImpl`, which orchestrates all visualization behavior.

For information about different chart types (CountPlot, Histogram, etc.), see [Chart System](#4.2). For layout of multiple visualizations, see [Layout System](#4.3). For the complete viewer application, see [Viewer Application](#4.4).

## Component Architecture

The core visualization system is organized into several interconnected layers:

```mermaid
graph TB
    subgraph "Public API Layer"
        EV["EmbeddingView.svelte<br/>(Framework wrapper)"]
    end
    
    subgraph "Core Implementation"
        EVI["EmbeddingViewImpl.svelte<br/>(Main component)"]
        VP["Viewport class<br/>(viewport_utils.ts)"]
        IH["interactionHandler<br/>(utils package)"]
    end
    
    subgraph "Rendering Layer"
        RI["EmbeddingRenderer<br/>(interface)"]
        WGPU["EmbeddingRendererWebGPU"]
        WGL2["EmbeddingRendererWebGL2"]
    end
    
    subgraph "UI Overlays"
        TC["TooltipContainer.svelte"]
        SB["StatusBar.svelte"]
        ER["EditableRectangle.svelte"]
        LS["Lasso.svelte"]
        LB["Label Layout System"]
    end
    
    subgraph "Worker Threads"
        FC["findClusters<br/>(density clustering)"]
        DLP["dynamicLabelPlacement<br/>(label optimization)"]
    end
    
    EV --> EVI
    EVI --> VP
    EVI --> IH
    EVI --> RI
    RI --> WGPU
    RI --> WGL2
    EVI --> TC
    EVI --> SB
    EVI --> ER
    EVI --> LS
    EVI --> LB
    LB --> DLP
    EVI --> FC
```

**Sources:** [packages/component/src/lib/embedding_view/EmbeddingViewImpl.svelte:1-839](), [packages/component/src/lib/viewport_utils.ts:1-79](), [packages/component/src/lib/embedding_view/labels.ts:1-66]()

## EmbeddingViewImpl Component

`EmbeddingViewImpl` is the main Svelte component that implements the embedding visualization. It manages state, coordinates rendering, and handles all user interactions.

### Props Interface

The component accepts a generic `Props<Selection>` interface where `Selection` extends `SelectionBase`:

| Prop | Type | Description |
|------|------|-------------|
| `data` | `{x: Float32Array, y: Float32Array, category: Uint8Array\|null}` | Point coordinates and categories |
| `categoryCount` | `number` | Number of categories for coloring |
| `categoryColors` | `string[]\|null` | Color palette for categories |
| `width`, `height` | `number` | Canvas dimensions in CSS pixels |
| `pixelRatio` | `number` | Device pixel ratio for high-DPI displays |
| `theme` | `ThemeConfig\|null` | Visual theme configuration |
| `config` | `EmbeddingViewConfig\|null` | Visualization configuration |
| `totalCount` | `number\|null` | Total point count (if downsampled) |
| `maxDensity` | `number\|null` | Maximum density for rendering parameters |
| `labels` | `Label[]\|null` | Predefined labels to display |
| `queryClusterLabels` | Function | Callback to generate automatic labels |
| `tooltip` | `Selection\|null` | Currently displayed tooltip data |
| `selection` | `Selection[]\|null` | Currently selected points |
| `querySelection` | Function | Callback to query points at coordinates |
| `rangeSelection` | `Rectangle\|Point[]\|null` | Marquee or lasso selection |
| `viewportState` | `ViewportState\|null` | Current viewport (x, y, scale) |
| `customTooltip` | `CustomComponent` | Custom tooltip renderer |
| `customOverlay` | `CustomComponent` | Custom overlay component |

**Sources:** [packages/component/src/lib/embedding_view/EmbeddingViewImpl.svelte:3-33]()

### Rendering Parameters Calculation

The component automatically calculates rendering parameters based on viewport state and density using the `viewingParameters` function:

```mermaid
graph LR
    Input["Input:<br/>maxDensity, scale,<br/>viewport dimensions"]
    VPCalc["viewingParameters()<br/>(lines 44-89)"]
    Output["Output:<br/>pointSize, densityAlpha,<br/>pointsAlpha, bandwidth"]
    
    Input --> VPCalc
    VPCalc --> Output
    
    VPCalc --> Density["Calculate max point<br/>density per CSS pixel"]
    VPCalc --> Threshold["Compute scale threshold<br/>for mode switching"]
    VPCalc --> Factor["Interpolate factor between<br/>density and points mode"]
    
    Density --> Output
    Threshold --> Factor
    Factor --> Output
```

The function computes:
- **Point size**: Automatically sized based on density, or user-specified via `config.pointSize`
- **Alpha values**: Interpolated between density mode (zoomed out) and points mode (zoomed in)
- **Density bandwidth**: Fixed at 20 pixels for kernel density estimation

**Sources:** [packages/component/src/lib/embedding_view/EmbeddingViewImpl.svelte:44-89]()

### Lifecycle and Rendering

The component uses Svelte's reactive system to manage rendering:

```mermaid
sequenceDiagram
    participant Effect as "$effect.pre()"
    participant Renderer as "renderer.setProps()"
    participant RAF as "requestAnimationFrame"
    participant Canvas as "canvas element"
    
    Effect->>Renderer: Update props (mode, viewport, data)
    Renderer-->>Effect: needsRender = true
    Effect->>RAF: setNeedsRender()
    RAF->>Canvas: render()
    Canvas->>Renderer: renderer.render()
    Renderer->>Canvas: Draw to canvas
```

The render cycle:
1. `$effect.pre()` monitors prop changes [packages/component/src/lib/embedding_view/EmbeddingViewImpl.svelte:247-280]()
2. Calls `renderer.setProps()` to update GPU buffers
3. Calls `setNeedsRender()` to schedule a frame via `requestAnimationFrame`
4. `render()` function updates canvas dimensions and invokes `renderer.render()`

**Sources:** [packages/component/src/lib/embedding_view/EmbeddingViewImpl.svelte:282-299]()

## Viewport Management

### Viewport Class

The `Viewport` class ([packages/component/src/lib/viewport_utils.ts:6-78]()) manages coordinate transformations between data space and pixel space:

| Method | Purpose |
|--------|---------|
| `matrix(): Matrix3` | Returns 3x3 transformation matrix for GPU shaders |
| `scale(): number` | Returns current scale factor in pixels per unit |
| `pixelLocation(x, y)` | Converts data coordinates to pixel coordinates |
| `coordinateAtPixel(px, py)` | Converts pixel coordinates to data coordinates |
| `pixelLocationFunction()` | Returns optimized closure for batch conversions |
| `coordinateAtPixelFunction()` | Returns optimized closure for batch conversions |

The viewport applies aspect-ratio-aware scaling to ensure circles remain circular regardless of canvas dimensions.

**Sources:** [packages/component/src/lib/viewport_utils.ts:1-79]()

### Viewport State

`ViewportState` is a simple interface defining the camera:

```typescript
interface ViewportState {
  x: number;      // Center X coordinate in data space
  y: number;      // Center Y coordinate in data space
  scale: number;  // Zoom level (higher = zoomed in)
}
```

State updates are handled through callbacks:

```mermaid
graph LR
    UserAction["User Action<br/>(wheel, drag)"]
    LocalCalc["Local Calculation<br/>(onWheel, onDrag)"]
    SetVP["setViewportState()"]
    Callback["onViewportState callback"]
    ParentState["Parent component state"]
    
    UserAction --> LocalCalc
    LocalCalc --> SetVP
    SetVP --> Callback
    Callback --> ParentState
    ParentState -.reactive update.-> EVI["EmbeddingViewImpl"]
```

**Sources:** [packages/component/src/lib/embedding_view/EmbeddingViewImpl.svelte:180-186](), [packages/component/src/lib/embedding_view/EmbeddingViewImpl.svelte:405-429]()

## Interaction System

### Interaction Handler

The component uses `interactionHandler` from `@embedding-atlas/utils` to manage mouse and touch events. The handler is attached to the SVG overlay element:

```svelte
<svg
  use:interactionHandler={{
    click: onClick,
    drag: onDrag,
    hover: onHover,
  }}
>
```

**Sources:** [packages/component/src/lib/embedding_view/EmbeddingViewImpl.svelte:718-722]()

### Interaction Modes

The interaction system supports multiple modes:

```mermaid
stateDiagram-v2
    [*] --> Idle
    
    Idle --> Pan: Drag (no modifiers)
    Idle --> Marquee: Shift + Drag
    Idle --> Lasso: Shift + Meta + Drag
    Idle --> Click: Click
    Idle --> Hover: Mouse move
    
    Pan --> Idle: Release
    Marquee --> Idle: Release
    Lasso --> Idle: Release
    Click --> Idle
    Hover --> Idle
    
    state Marquee {
        [*] --> DrawRect
        DrawRect --> UpdateRect: Move
        UpdateRect --> [*]: Release
    }
    
    state Lasso {
        [*] --> DrawPoly
        DrawPoly --> AddPoint: Move
        AddPoint --> SimplifyPoly: Move
        SimplifyPoly --> [*]: Release
    }
```

**Drag Behavior** ([packages/component/src/lib/embedding_view/EmbeddingViewImpl.svelte:431-501]()):
- **Pan**: Default behavior, translates viewport
- **Marquee**: Shift key creates rectangular selection
- **Lasso**: Shift + Meta/Cmd creates polygon selection (simplified using Douglas-Peucker algorithm)

**Click Behavior** ([packages/component/src/lib/embedding_view/EmbeddingViewImpl.svelte:503-530]()):
- Single click: Selects point at cursor or clears selection
- Modifier keys (Shift/Ctrl/Meta): Toggles point in multi-selection

**Hover Behavior** ([packages/component/src/lib/embedding_view/EmbeddingViewImpl.svelte:547-555]()):
- Displays tooltip for point under cursor
- Throttled using `throttleTooltip()` utility

**Sources:** [packages/component/src/lib/embedding_view/EmbeddingViewImpl.svelte:431-570]()

### Selection Query

Point selection uses the `querySelection` callback to find the nearest point:

```mermaid
sequenceDiagram
    participant User
    participant EVI as "EmbeddingViewImpl"
    participant Callback as "querySelection"
    participant DuckDB as "DuckDB/Array scan"
    
    User->>EVI: Click at (px, py)
    EVI->>EVI: coordinateAtPoint(px, py)<br/>→ (x, y) in data space
    EVI->>EVI: Calculate unit distance
    EVI->>Callback: querySelection(x, y, unitDistance)
    Callback->>DuckDB: Query nearest point
    DuckDB-->>Callback: Selection object
    Callback-->>EVI: Selection | null
    EVI->>EVI: setSelection([selection])
    EVI->>EVI: setTooltip(selection)
```

**Sources:** [packages/component/src/lib/embedding_view/EmbeddingViewImpl.svelte:563-570]()

## Label System

### Label Generation

Labels can be provided explicitly or generated automatically using clustering and text analysis.

**Automatic Label Generation Pipeline**:

```mermaid
graph TB
    Start["generateLabels()<br/>(lines 606-652)"]
    Cache["Check cache<br/>(cacheKeyForObject)"]
    Cluster1["generateClusters()<br/>bandwidth=10"]
    Cluster2["generateClusters()<br/>bandwidth=5"]
    Query["queryClusterLabels()<br/>(user callback)"]
    Filter["Filter empty labels"]
    Result["Return Label[]"]
    
    Start --> Cache
    Cache -->|miss| Cluster1
    Cluster1 --> Cluster2
    Cluster2 --> Query
    Query --> Filter
    Filter --> Result
    Cache -->|hit| Result
```

**Cluster Detection** ([packages/component/src/lib/embedding_view/EmbeddingViewImpl.svelte:572-604]()):
1. Generate density map at specified bandwidth (5 or 10 pixels)
2. Call `findClusters()` web worker to detect connected components
3. Compute boundary rectangles for each cluster
4. Filter by density threshold (default 0.5%)

**Label Query** ([packages/component/src/lib/embedding_view/EmbeddingViewImpl.svelte:630-635]()):
- Calls `queryClusterLabels(rects)` callback with cluster boundaries
- In Mosaic integration, this performs SQL aggregation on text columns
- Returns array of label strings (or null for unlabeled clusters)

**Sources:** [packages/component/src/lib/embedding_view/EmbeddingViewImpl.svelte:572-652]()

### Label Layout

The `layoutLabels` function computes visibility ranges and positions for labels:

```mermaid
graph LR
    Input["Input: labels,<br/>normalScale, fontFamily"]
    Measure["measureText()<br/>Compute bounds"]
    Levels["Assign min/max scale<br/>by level (0 or 1)"]
    Worker["dynamicLabelPlacement()<br/>(web worker)"]
    Output["LabelWithPlacement[]"]
    
    Input --> Measure
    Measure --> Levels
    Levels --> Worker
    Worker --> Output
```

**Label Placement Properties**:
- `minScale`, `maxScale`: Viewport scale range where label is visible
- `fontSize`: 14px for level 0 (coarse clusters), 12px for level 1 (fine clusters)
- `placement`: Computed by optimization algorithm to minimize overlap

The `dynamicLabelPlacement` worker uses a greedy algorithm to assign visibility ranges that prevent labels from overlapping at any scale.

**Sources:** [packages/component/src/lib/embedding_view/labels.ts:17-65]()

### Label Rendering

Labels are rendered as SVG text elements overlaid on the canvas:

```svelte
<g>
  {#each clusterLabels as label}
    {@const location = pointLocation(label.coordinate.x, label.coordinate.y)}
    {@const scale = resolvedViewport.scale()}
    {@const isVisible = label.placement && 
      label.placement.minScale <= scale && 
      scale <= label.placement.maxScale}
    <g transform="translate({location.x},{location.y})">
      {#if isVisible}
        <text ...>{label.text}</text>
      {/if}
    </g>
  {/each}
</g>
```

Labels use SVG `paint-order: stroke` to create text outlines for readability.

**Sources:** [packages/component/src/lib/embedding_view/EmbeddingViewImpl.svelte:757-795]()

## Tooltip System

### Tooltip Container

The `TooltipContainer` component positions tooltips near the hovered point:

```mermaid
graph TB
    subgraph "TooltipContainer.svelte"
        Calc["Calculate position:<br/>- Avoid viewport edges<br/>- Above/below target"]
        Render["Render custom or<br/>default tooltip content"]
        Lock["Handle locked state<br/>(allow interaction)"]
    end
    
    Props["Props:<br/>location, tooltip,<br/>customTooltip,<br/>allowInteraction"]
    
    Props --> Calc
    Calc --> Render
    Render --> Lock
```

**Positioning Logic**:
- Default: Above the point
- If no space above: Below the point
- If near right edge: Align to left edge
- If locked (single selection): Allow mouse interaction

**Sources:** [packages/component/src/lib/embedding_view/EmbeddingViewImpl.svelte:814-826]()

### Default Tooltip Renderer

When no custom tooltip is provided, `DefaultTooltipRenderer` is used:

```typescript
class DefaultTooltipRenderer {
  content: HTMLElement;
  constructor(target: HTMLElement, 
              props: { tooltip: Selection; colorScheme: string; fontFamily: string })
  update(props: { ... })
}
```

The default renderer displays:
- `tooltip.text` if available
- Otherwise: JSON stringified tooltip object

**Sources:** [packages/component/src/lib/embedding_view/EmbeddingViewImpl.svelte:669-696]()

### Tooltip Throttling

Hover events are throttled to prevent excessive queries:

```mermaid
sequenceDiagram
    participant Mouse
    participant Throttle as "throttleTooltip"
    participant Query as "selectionFromPoint"
    participant SetTooltip
    
    Mouse->>Throttle: onHover(event)
    Throttle->>Throttle: Wait until stable<br/>(no tooltip) or<br/>immediate (has tooltip)
    Throttle->>Query: Query point at cursor
    Query->>SetTooltip: Update tooltip state
```

The `throttleTooltip` utility provides different delays:
- **No tooltip shown**: Waits for cursor to stabilize before querying
- **Tooltip shown**: Queries immediately to update content

**Sources:** [packages/component/src/lib/embedding_view/EmbeddingViewImpl.svelte:532-561]()

## Renderer Interface

### EmbeddingRenderer Interface

The `EmbeddingRenderer` interface ([packages/component/src/lib/renderer_interface.js]()) defines the contract for GPU renderers:

| Method | Purpose |
|--------|---------|
| `setProps(props): boolean` | Update rendering parameters; returns true if re-render needed |
| `render(): void` | Execute render pass to canvas |
| `densityMap(width, height, bandwidth, viewport): Promise<DensityMap>` | Generate density map for clustering |
| `destroy(): void` | Clean up GPU resources |

**Props Structure**:
```typescript
{
  mode: "points" | "density",
  colorScheme: "light" | "dark",
  viewportX, viewportY, viewportScale: number,
  width, height: number,
  x: Float32Array, y: Float32Array,
  category: Uint8Array | null,
  categoryCount: number,
  categoryColors: string[],
  downsampleMaxPoints: number,
  downsampleDensityWeight: number,
  pointSize, pointAlpha, pointsAlpha, densityAlpha, 
  contoursAlpha, densityScaler, densityBandwidth: number
}
```

**Sources:** Derived from [packages/component/src/lib/embedding_view/EmbeddingViewImpl.svelte:248-264]()

### Renderer Selection

The component automatically selects the best available renderer:

```mermaid
graph TD
    Mount["onMount()"]
    CheckGPU{"isWebGPUAvailable()"}
    SetupGPU["setupWebGPURenderer()<br/>(lines 325-373)"]
    SetupGL["setupWebGLRenderer()<br/>(lines 301-323)"]
    CreateGPU["new EmbeddingRendererWebGPU()"]
    CreateGL["new EmbeddingRendererWebGL2()"]
    Prompt["Set webGPUPrompt message"]
    
    Mount --> CheckGPU
    CheckGPU -->|true| SetupGPU
    CheckGPU -->|false| SetupGL
    SetupGPU --> CreateGPU
    SetupGL --> CreateGL
    SetupGL --> Prompt
```

**WebGPU Setup** ([packages/component/src/lib/embedding_view/EmbeddingViewImpl.svelte:325-373]()):
- Requests adapter with max buffer size limits
- Requires `shader-f16` feature for half-precision density buffers
- Configures canvas with premultiplied alpha
- Handles device lost events with automatic re-creation

**WebGL2 Setup** ([packages/component/src/lib/embedding_view/EmbeddingViewImpl.svelte:301-323]()):
- Requests required extensions: `EXT_color_buffer_float`, `EXT_float_blend`, `OES_texture_float_linear`
- Handles context lost/restored events

**Sources:** [packages/component/src/lib/embedding_view/EmbeddingViewImpl.svelte:301-393]()

## Configuration Options

The `EmbeddingViewConfig` interface provides visualization customization:

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `colorScheme` | `"light"\|"dark"` | `"light"` | Color scheme for rendering |
| `mode` | `"points"\|"density"` | `"points"` | Visualization mode |
| `minimumDensity` | `number` | `1/16` | Minimum density for contours (points per square pixel) |
| `pointSize` | `number` | auto | Override automatic point size calculation |
| `autoLabelEnabled` | `boolean` | `true` | Enable/disable automatic label generation |
| `autoLabelDensityThreshold` | `number` | `0.005` | Relative density threshold for cluster filtering |
| `autoLabelStopWords` | `string[]` | NLTK list | Stop words for label generation |
| `downsampleMaxPoints` | `number` | `4000000` | Maximum points to render (null to disable) |
| `downsampleDensityWeight` | `number` | `5` | Density bias for downsampling (0-10) |

**Sources:** [packages/component/src/lib/embedding_view/embedding_view_config.ts:3-43]()

## Status Bar

The `StatusBar` component displays information at the bottom of the visualization:

```mermaid
graph LR
    Status["StatusBar.svelte"]
    Info["Display:<br/>- Point count<br/>- Distance per point<br/>- Status messages"]
    Tools["Interaction tools:<br/>- Selection mode toggle<br/>- Marquee/Lasso buttons"]
    
    Status --> Info
    Status --> Tools
```

**Displayed Information**:
- Total point count
- Distance per point (for scale reference)
- Status messages (e.g., "Generating labels...")
- WebGPU availability warning
- Selection mode toggle buttons

**Sources:** [packages/component/src/lib/embedding_view/EmbeddingViewImpl.svelte:828-837]()

## Selection Overlays

### EditableRectangle

Displays and allows editing of rectangular selections:

```mermaid
graph TB
    Display["Display rectangle<br/>with 8 resize handles"]
    Drag["Drag to move"]
    Resize["Drag handles to resize"]
    Update["Call onChange with<br/>new Rectangle"]
    
    Display --> Drag
    Display --> Resize
    Drag --> Update
    Resize --> Update
```

**Sources:** [packages/component/src/lib/embedding_view/EmbeddingViewImpl.svelte:801-810]()

### Lasso

Displays polygon selections:

```svelte
<Lasso 
  value={rangeSelection} 
  pointLocation={pointLocation} 
/>
```

Renders polygon as SVG `<polyline>` with closed path.

**Sources:** [packages/component/src/lib/embedding_view/EmbeddingViewImpl.svelte:799]()

## WebGPU Rendering Pipeline

The WebGPU renderer implements a multi-pass pipeline for efficient rendering of millions of points:

```mermaid
graph TB
    subgraph "Downsampling (Optional)"
        DS1["Pass 1: Viewport Cull<br/>+ Density Lookup<br/>(downsample_viewport_cull)"]
        DS2["Pass 2: Probabilistic<br/>Acceptance<br/>(downsample_density_sample)"]
    end
    
    subgraph "Density Mode"
        Accum["Accumulate Pass<br/>(accumulate shader)"]
        Blur1["Gaussian Blur Stage 1<br/>(vertical pass)"]
        Blur2["Gaussian Blur Stage 2<br/>(horizontal pass)"]
        DrawDensity["Draw Density Map<br/>(draw_density_map_fs)"]
    end
    
    subgraph "Points Mode"
        DrawPoints["Draw Points<br/>(points_vs/points_fs)<br/>or points_downsampled_vs"]
    end
    
    subgraph "Final Compositing"
        Gamma["Gamma Correction<br/>(gamma_correction_fs)"]
    end
    
    DS1 --> DS2
    DS2 --> Accum
    DS2 --> DrawPoints
    
    Accum --> Blur1
    Blur1 --> Blur2
    Blur2 --> DrawDensity
    
    DrawDensity --> Gamma
    DrawPoints --> Gamma
```

**Pipeline Overview**:

1. **Downsampling** (if enabled, `downsampleMaxPoints < totalPoints`):
   - Pass 1 culls points outside viewport and looks up density
   - Pass 2 probabilistically accepts points with bias toward sparse regions
   - Uses atomic counter to track visible count

2. **Density Accumulation** ([packages/component/src/lib/webgpu_renderer/program.wgsl:95-118]()):
   - Each point contributes to 4 nearby grid cells using bilinear weights
   - Uses atomic operations for thread-safe accumulation
   - Grid resolution matches density map size

3. **Gaussian Blur** ([packages/component/src/lib/webgpu_renderer/program.wgsl:297-389]()):
   - Implements separable Deriche IIR filter (infinite impulse response)
   - Two passes: vertical then horizontal
   - Efficiently approximates Gaussian kernel with O(n) complexity

4. **Render Pass**:
   - **Density mode**: Draws quantized contours with Sobel edge detection
   - **Points mode**: Renders circular sprites with order-independent transparency
   - Both modes write to color and log(1-alpha) textures

5. **Gamma Correction** ([packages/component/src/lib/webgpu_renderer/program.wgsl:278-291]()):
   - Resolves order-independent transparency using log(1-alpha) accumulation
   - Applies gamma correction (default γ=2.2)
   - Composites with background color

**Sources:** [packages/component/src/lib/webgpu_renderer/program.wgsl:1-534](), [packages/component/src/lib/webgpu_renderer/downsample.ts:116-246](), [packages/component/src/lib/webgpu_renderer/draw_points.ts:8-131]()

---

# Page: Chart System

# Chart System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/viewer/src/app/Viewer.svelte](packages/viewer/src/app/Viewer.svelte)
- [packages/viewer/src/charts/basic/CountPlot.svelte](packages/viewer/src/charts/basic/CountPlot.svelte)
- [packages/viewer/src/charts/basic/CountPlotBar.svelte](packages/viewer/src/charts/basic/CountPlotBar.svelte)
- [packages/viewer/src/charts/basic/types.ts](packages/viewer/src/charts/basic/types.ts)
- [packages/viewer/src/charts/chart_types.ts](packages/viewer/src/charts/chart_types.ts)
- [packages/viewer/src/charts/common/theme.ts](packages/viewer/src/charts/common/theme.ts)
- [packages/viewer/src/charts/default_charts.ts](packages/viewer/src/charts/default_charts.ts)
- [packages/viewer/src/charts/embedding/Embedding.svelte](packages/viewer/src/charts/embedding/Embedding.svelte)
- [packages/viewer/src/charts/embedding/category_column.ts](packages/viewer/src/charts/embedding/category_column.ts)
- [packages/viewer/src/widgets/SegmentedControl.svelte](packages/viewer/src/widgets/SegmentedControl.svelte)

</details>



## Purpose and Scope

The Chart System provides an extensible registry and component framework for visualizing data in Embedding Atlas. It manages chart type registration, component resolution, builder interfaces for interactive chart creation, and theming. This system enables both built-in chart types (CountPlot, Embedding, Histogram) and custom chart implementations to be integrated into dashboards and list layouts.

For information about the layout containers that host charts, see [Layout System](#4.3). For the embedding-specific visualization, see [Core Visualization Components](#4.1). For integration with Mosaic's data layer, see [Data Integration with Mosaic](#4.5).

## Chart Type Registry

The chart type registry is a centralized system for managing chart components and their associated metadata. It provides functions to register chart types, locate components for specifications, and define interactive builders.

### Registration and Lookup

The registry maintains three data structures at the module level in [packages/viewer/src/charts/chart_types.ts:34-36]():

```typescript
const chartTypes: Record<string, ChartComponent> = {};
const chartTypeOptions: Record<string, ChartTypeOptions> = {};
const chartBuilders: ChartBuilderDescription<any, any>[] = [];
```

Chart types are registered using `registerChartType()` [packages/viewer/src/charts/chart_types.ts:38-41](), which associates a type string with a Svelte component and optional configuration:

```typescript
registerChartType(type: string, component: ChartComponent, options: ChartTypeOptions = {})
```

The `ChartTypeOptions` interface [packages/viewer/src/charts/chart_types.ts:25-32]() defines whether a chart supports edit mode. If `supportsEditMode` is true, the chart component handles its own editing interface; otherwise, a JSON editor is used.

Component lookup is performed by `findChartComponent()` [packages/viewer/src/charts/chart_types.ts:47-59](), which returns the appropriate Svelte component for a spec or falls back to a `Placeholder` component for unknown types.

**Sources:** [packages/viewer/src/charts/chart_types.ts:1-99]()

### Registry Architecture Diagram

```mermaid
graph TB
    Spec["Chart Spec<br/>(type: string)"]
    
    subgraph "Registry Module (chart_types.ts)"
        RegisterFn["registerChartType()<br/>Line 38"]
        FindFn["findChartComponent()<br/>Line 47"]
        ChartTypes["chartTypes: Record<br/>Line 34"]
        ChartOptions["chartTypeOptions: Record<br/>Line 35"]
        BuildersFn["registerChartBuilder()<br/>Line 43"]
        Builders["chartBuilders: Array<br/>Line 36"]
    end
    
    subgraph "Built-in Components"
        CountPlot["CountPlot.svelte<br/>type: count-plot"]
        Embedding["Embedding.svelte<br/>type: embedding"]
        Table["Table.svelte<br/>type: table"]
        Chart["Chart.svelte<br/>(Mosaic spec)"]
        Markdown["Markdown.svelte<br/>type: markdown"]
        Predicates["Predicates.svelte<br/>type: predicates"]
        ContentViewer["ContentViewer.svelte<br/>type: content-viewer"]
        Builder["Builder.svelte<br/>type: builder"]
        Placeholder["Placeholder.svelte<br/>(fallback)"]
    end
    
    RegisterFn --> ChartTypes
    RegisterFn --> ChartOptions
    BuildersFn --> Builders
    
    Spec --> FindFn
    FindFn --> ChartTypes
    FindFn --> CountPlot
    FindFn --> Embedding
    FindFn --> Table
    FindFn --> Markdown
    FindFn --> Predicates
    FindFn --> ContentViewer
    FindFn --> Builder
    FindFn --> Chart
    FindFn --> Placeholder
```

**Sources:** [packages/viewer/src/charts/chart_types.ts:23-99]()

## Chart Component Interface

All chart components receive props conforming to the `ChartViewProps<Spec, State>` interface. This interface is defined in the chart module and provides a standardized way for charts to access context, dimensions, and state management.

### ChartViewProps Structure

The interface provides:

- **`context`**: `ChartContext` - Provides access to the Coordinator, table name, filters, columns, color scheme, theming configuration, and other shared resources
- **`width`** and **`height`**: `number` - The allocated dimensions for the chart
- **`spec`**: `Spec` - The chart-specific specification (strongly typed per chart type)
- **`state`**: `State` - The chart's current state (e.g., selection, viewport)
- **`onStateChange`**: `(update: Partial<State>) => void` - Callback to update chart state
- **`onSpecChange`**: `(update: Partial<Spec>) => void` - Callback to update chart specification

This props interface ensures consistent communication between the layout system and individual chart implementations.

**Sources:** [packages/viewer/src/charts/chart.js]() (inferred from usage patterns in [packages/viewer/src/charts/basic/CountPlot.svelte:23-31]() and [packages/viewer/src/charts/embedding/Embedding.svelte:67-75]())

## Built-in Chart Types

### Type Definitions

Chart specifications are defined with TypeScript interfaces in [packages/viewer/src/charts/basic/types.ts]() and other type files. The `BuiltinChartSpec` union type [packages/viewer/src/charts/chart_types.ts:91-98]() encompasses all built-in types:

| Chart Type | Spec Interface | Component | Primary Use Case |
|------------|---------------|-----------|------------------|
| `count-plot` | `CountPlotSpec` | `CountPlot.svelte` | Categorical frequency visualization |
| `embedding` | `EmbeddingSpec` | `Embedding.svelte` | 2D embedding visualization with WebGPU/WebGL |
| `table` | `TableSpec` | `Table.svelte` | Tabular data display |
| `markdown` | `MarkdownSpec` | `Markdown.svelte` | Static markdown content |
| `predicates` | `PredicatesSpec` | `Predicates.svelte` | SQL predicate filters |
| `content-viewer` | `ContentViewerSpec` | `ContentViewer.svelte` | Display field content for selected point |
| `builder` | (internal) | `Builder.svelte` | Interactive chart creation UI |
| (no type) | `ChartSpec` | `Chart.svelte` | Mosaic-based declarative charts |

**Sources:** [packages/viewer/src/charts/chart_types.ts:82-98](), [packages/viewer/src/charts/basic/types.ts:1-50]()

### CountPlot Implementation

`CountPlot` [packages/viewer/src/charts/basic/CountPlot.svelte]() visualizes categorical data frequencies using horizontal bars. It supports both standard fields and list-type fields where values are arrays.

**Key Features:**
- **List data support**: When `spec.data.isList` is true [packages/viewer/src/charts/basic/CountPlot.svelte:38](), the chart unnests array values using SQL's `UNNEST()` [packages/viewer/src/charts/basic/CountPlot.svelte:151]()
- **Ordering**: Categories can be ordered by total count, selected count, or alphabetically [packages/viewer/src/charts/basic/CountPlot.svelte:91-111]()
- **Selection integration**: Uses Mosaic's `Selection` API to create brushable filters [packages/viewer/src/charts/basic/CountPlot.svelte:286-295]()
- **Special categories**: Handles `(null)` and `(other)` categories for null values and overflow [packages/viewer/src/charts/basic/CountPlot.svelte:20-21]()

**Query Structure:**

The component uses `makeClient()` [packages/viewer/src/charts/basic/CountPlot.svelte:125-236]() to set up a Mosaic client that queries counts. For standard fields:

```sql
SELECT CAST(field AS TEXT) AS value, 
       COUNT() AS count,
       SUM(CAST(predicate AS INT)) AS countSelected
FROM table
GROUP BY field
ORDER BY ...
LIMIT limit + 1
```

For list fields, an intermediate table is created with unnested values [packages/viewer/src/charts/basic/CountPlot.svelte:148-170]().

**Sources:** [packages/viewer/src/charts/basic/CountPlot.svelte:1-487]()

### Embedding Chart Implementation

The `Embedding` chart [packages/viewer/src/charts/embedding/Embedding.svelte]() is a wrapper around `EmbeddingViewMosaic` that adds UI controls for color mapping, display modes, and settings.

**Key Components:**
- **Category legend**: Generated by `makeCategoryColumn()` [packages/viewer/src/charts/embedding/category_column.ts:21-46](), which creates an indexed column for efficient GPU rendering
- **Viewport animation**: Implements smooth transitions using `interpolateViewport()` [packages/viewer/src/charts/embedding/viewport_animation.js]() with cubic easing [packages/viewer/src/charts/embedding/Embedding.svelte:176-202]()
- **Mode toggle**: Switches between `"points"` and `"density"` rendering modes [packages/viewer/src/charts/embedding/Embedding.svelte:296-302]()
- **Custom components**: Registers custom tooltip and overlay components using `createCustomComponentClass()` [packages/viewer/src/charts/embedding/Embedding.svelte:40-41]()

**Configuration Panel:**

The chart includes a popup settings panel [packages/viewer/src/charts/embedding/Embedding.svelte:291-358]() with controls for:
- Display mode (points/density)
- Minimum density threshold (for density mode)
- Point size adjustment
- Maximum rendered points (downsampling limit)

**Sources:** [packages/viewer/src/charts/embedding/Embedding.svelte:1-362](), [packages/viewer/src/charts/embedding/category_column.ts:1-271]()

### Histogram and Declarative Charts

Charts without an explicit `type` field use the `Chart` component [packages/viewer/src/charts/chart_types.ts:58](), which interprets `ChartSpec` objects as Mosaic-style declarative visualizations.

The `histogramSpec()` function [packages/viewer/src/charts/default_charts.ts:140-168]() generates a two-layer histogram:
1. **Background layer**: Shows total counts in a faded color [packages/viewer/src/charts/default_charts.ts:144-151]()
2. **Foreground layer**: Shows filtered counts with optional grouping [packages/viewer/src/charts/default_charts.ts:152-161]()

**Brush Selection:**

The spec includes a brush selection on the x encoding [packages/viewer/src/charts/default_charts.ts:162](), allowing users to filter data by dragging on the histogram.

**Sources:** [packages/viewer/src/charts/default_charts.ts:140-168]()

## Chart Builder System

Chart builders provide interactive UI for creating new charts. Each builder is registered with `registerChartBuilder()` [packages/viewer/src/charts/chart_types.ts:43-45]() and defines:

- **`icon`**: Icon name for the builder button
- **`description`**: Text description shown in the UI
- **`ui`**: Array of UI elements that define the input form
- **`create`**: Function that generates a chart spec from user inputs
- **`preview`**: Optional boolean (default true) to show/hide preview

### UI Element Types

The `ui` array consists of `UIElement` objects. Common types include:

- **`field`**: Field selector with type filtering [packages/viewer/src/charts/chart_types.ts:106]()
  ```typescript
  { field: { key: "x", label: "Field", types: ["number"], required: true } }
  ```
- **`code`**: Code editor input [packages/viewer/src/charts/chart_types.ts:355]()
- **`spec`**: Chart spec editor [packages/viewer/src/charts/chart_types.ts:379]()

### Builder Diagram

```mermaid
graph LR
    subgraph "Builder Registration"
        CountBuilder["Count Plot Builder<br/>Line 102-123"]
        HistBuilder["Histogram Builder<br/>Line 125-133"]
        LineBuilder["Line Chart Builder<br/>Line 135-162"]
        EmbedBuilder["Embedding Builder<br/>Line 319-339"]
    end
    
    subgraph "Builder Description"
        Icon["icon: string"]
        Desc["description: string"]
        UI["ui: UIElement[]"]
        Create["create: function"]
        Preview["preview: boolean"]
    end
    
    subgraph "UI Element Types"
        FieldUI["field selector<br/>(with type filtering)"]
        CodeUI["code editor"]
        SpecUI["spec editor"]
    end
    
    subgraph "Output Specs"
        CountSpec["CountPlotSpec"]
        ChartSpec["ChartSpec<br/>(Mosaic layers)"]
        EmbedSpec["EmbeddingSpec"]
    end
    
    CountBuilder --> Icon
    CountBuilder --> UI
    CountBuilder --> Create
    HistBuilder --> UI
    LineBuilder --> UI
    
    UI --> FieldUI
    UI --> CodeUI
    UI --> SpecUI
    
    Create --> CountSpec
    Create --> ChartSpec
    Create --> EmbedSpec
```

**Sources:** [packages/viewer/src/charts/chart_types.ts:101-382]()

### Pre-registered Builders

The following builders are registered by default in [packages/viewer/src/charts/chart_types.ts:101-382]():

| Builder | Icon | UI Elements | Output Type |
|---------|------|-------------|-------------|
| Count Plot | `chart-h-bar` | Field (x) | `CountPlotSpec` |
| Histogram | `chart-stacked` | Field (x), Field (color) | `ChartSpec` |
| Line Chart | `chart-line` | Field (x), Field (y), Field (color) | `ChartSpec` |
| ECDF | `chart-ecdf` | Field (x), Field (color) | `ChartSpec` |
| Heatmap | `chart-heatmap` | Field (x), Field (y) | `ChartSpec` |
| Box Plot | `chart-boxplot` | Field (x), Field (y) | `ChartSpec` |
| Bubble Chart | `chart-bubble` | Field (x, y, color, group) | `ChartSpec` |
| Embedding | `chart-embedding` | Field (x, y, text, category) | `EmbeddingSpec` |
| Predicates | `chart-predicates` | (none) | `PredicatesSpec` |
| Markdown | `chart-markdown` | Code (content) | `MarkdownSpec` |
| Content Viewer | `chart-content-viewer` | Field (field) | `ContentViewerSpec` |
| Custom Spec | `chart-spec` | Spec editor | `ChartSpec` |

**Sources:** [packages/viewer/src/charts/chart_types.ts:101-382]()

## Chart Theme System

Chart themes define visual appearance including colors, scales, and styling. The `ChartTheme` interface [packages/viewer/src/charts/common/theme.ts:9-54]() specifies:

### Theme Properties

| Property | Type | Purpose |
|----------|------|---------|
| `scheme` | `"light" \| "dark"` | Base color scheme |
| `interpolate` | `string \| string[] \| function` | Continuous color scale |
| `categoryColors` | `string[] \| function` | Discrete category colors |
| `ordinalColors` | `string[] \| function` | Ordered category colors |
| `otherColor` | `string` | Color for "(other)" category |
| `nullColor` | `string` | Color for "(null)" category |
| `markColor` | `string` | Primary mark color |
| `markColorFade` | `string` | Faded mark color (backgrounds) |
| `embeddingColor` | `string` | Default embedding point/contour color |
| `gridColor` | `string` | Chart grid line color |
| `labelColor` | `string` | Text label color |
| `brushBorder` | `string` | Selection border color |
| `brushFill` | `string` | Selection fill color |

### Theme Resolution

The `resolveChartTheme()` function [packages/viewer/src/charts/common/theme.ts:154-163]() merges user configuration with defaults. It supports scheme-specific overrides via `light` and `dark` properties in `ChartThemeConfig`.

Default themes are defined at [packages/viewer/src/charts/common/theme.ts:66-111]() with light and dark variants. The light theme uses "pubugn" interpolation, while the dark theme uses "inferno".

**Named Interpolates:**

The system includes 48 named D3 interpolators [packages/viewer/src/charts/common/theme.ts:113-152](), such as:
- Sequential: `blues`, `greens`, `reds`, `viridis`, `inferno`, `turbo`
- Diverging: `brbg`, `piyg`, `rdbu`, `spectral`
- Cyclical: `rainbow`, `sinebow`

**Sources:** [packages/viewer/src/charts/common/theme.ts:1-182]()

## Default Chart Generation

The `defaultCharts()` function [packages/viewer/src/charts/default_charts.ts:29-138]() automatically generates appropriate charts for a dataset by inspecting column types and cardinalities.

### Generation Logic

```mermaid
graph TB
    Start["defaultCharts()<br/>Line 29"]
    
    Columns["Query column descriptions<br/>Line 40"]
    
    AddEmbed["Add Embedding chart<br/>(if projection exists)<br/>Line 44-63"]
    
    AddPred["Add Predicates chart<br/>Line 65"]
    
    AddTable["Add Table chart<br/>(if not disabled)<br/>Line 67-73"]
    
    LoopColumns["For each column<br/>Line 75-136"]
    
    CheckInclude{"In include list?<br/>Line 81-83"}
    CheckExclude{"In exclude list?<br/>Line 85-87"}
    CheckOverride{"Has override?<br/>Line 90-96"}
    QueryDistinct["Query distinct count<br/>Line 98"]
    CheckDistinct{"distinct <= 1?<br/>Line 100-102"}
    
    TypeString{"jsType == string?<br/>Line 105"}
    TypeStringArray{"jsType == string[]?<br/>Line 115"}
    TypeNumber{"jsType == number?<br/>Line 123"}
    
    AddCountPlot["Add CountPlot<br/>Line 107-112"]
    AddCountPlotList["Add CountPlot (list mode)<br/>Line 116-121"]
    CheckNumDistinct{"distinct <= 10?<br/>Line 124-130"}
    AddHistogram["Add Histogram<br/>Line 131-133"]
    
    Result["Return chart specs"]
    
    Start --> Columns
    Columns --> AddEmbed
    AddEmbed --> AddPred
    AddPred --> AddTable
    AddTable --> LoopColumns
    
    LoopColumns --> CheckInclude
    CheckInclude -->|No| Skip
    CheckInclude -->|Yes| CheckExclude
    CheckExclude -->|Yes| Skip
    CheckExclude -->|No| CheckOverride
    CheckOverride -->|Yes| UseOverride
    CheckOverride -->|No| QueryDistinct
    QueryDistinct --> CheckDistinct
    CheckDistinct -->|Yes| Skip
    CheckDistinct -->|No| TypeString
    
    TypeString -->|Yes| TypeStringCheck{"distinct <= 1000?"}
    TypeStringCheck -->|Yes| AddCountPlot
    TypeStringCheck -->|No| Skip
    TypeString -->|No| TypeStringArray
    TypeStringArray -->|Yes| AddCountPlotList
    TypeStringArray -->|No| TypeNumber
    TypeNumber -->|Yes| CheckNumDistinct
    CheckNumDistinct -->|Yes| AddCountPlot
    CheckNumDistinct -->|No| AddHistogram
    
    AddCountPlot --> LoopColumns
    AddCountPlotList --> LoopColumns
    AddHistogram --> LoopColumns
    UseOverride --> LoopColumns
    Skip --> LoopColumns
    
    LoopColumns -->|Done| Result
```

**Sources:** [packages/viewer/src/charts/default_charts.ts:29-138]()

### Configuration Options

The `DefaultChartsConfig` interface [packages/viewer/src/charts/default_charts.ts:11-26]() allows customization:

- **`include`**: Whitelist of columns to process
- **`exclude`**: Blacklist of columns to skip
- **`override`**: Custom specs for specific columns (null to skip)
- **`table`**: Boolean or partial spec to configure/disable table chart
- **`embedding`**: Boolean or partial spec to configure/disable embedding chart

**Example Heuristics:**
- String columns with ≤1000 distinct values → `CountPlot`
- String columns with >1000 distinct values → Skip
- String array columns → `CountPlot` with `isList: true`
- Numeric columns with ≤10 distinct values → `CountPlot`
- Numeric columns with >10 distinct values → `Histogram`
- Columns with ≤1 distinct value → Skip

**Sources:** [packages/viewer/src/charts/default_charts.ts:11-138]()

## Chart State Management

Charts maintain state through the `state` prop and communicate changes via `onStateChange()`. State objects are chart-specific and persist user interactions like selections and viewport positions.

### Common State Patterns

**CountPlot State:**
```typescript
interface State {
  selection?: string[];  // Selected categories
}
```

**Embedding State:**
```typescript
interface State {
  viewport?: ViewportState;  // Camera position and scale
  legend?: { selection?: string[] };  // Selected legend items
  brush?: Rectangle | Point[] | null;  // Brush selection geometry
}
```

State updates are partial, merging with existing state [packages/viewer/src/charts/basic/CountPlot.svelte:314]():
```typescript
onStateChange({ selection: [value] })
```

**Sources:** [packages/viewer/src/charts/basic/CountPlot.svelte:15-18](), [packages/viewer/src/charts/embedding/Embedding.svelte:19-25]()

---

# Page: Layout System

# Layout System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/viewer/package.json](packages/viewer/package.json)
- [packages/viewer/src/assets/chart_icons.ts](packages/viewer/src/assets/chart_icons.ts)
- [packages/viewer/src/charts/basic/Markdown.svelte](packages/viewer/src/charts/basic/Markdown.svelte)
- [packages/viewer/src/charts/builder/Builder.svelte](packages/viewer/src/charts/builder/Builder.svelte)
- [packages/viewer/src/charts/chart.ts](packages/viewer/src/charts/chart.ts)
- [packages/viewer/src/layouts/dashboard/DashboardChartPanel.svelte](packages/viewer/src/layouts/dashboard/DashboardChartPanel.svelte)
- [packages/viewer/src/layouts/list/ListChartPanel.svelte](packages/viewer/src/layouts/list/ListChartPanel.svelte)
- [packages/viewer/src/layouts/list/ListLayout.svelte](packages/viewer/src/layouts/list/ListLayout.svelte)
- [packages/viewer/src/renderers/messages.ts](packages/viewer/src/renderers/messages.ts)
- [packages/viewer/src/widgets/CodeEditor.svelte](packages/viewer/src/widgets/CodeEditor.svelte)

</details>



The Layout System provides two distinct visualization organization modes for the Embedding Atlas viewer application: a **Dashboard Layout** with draggable, resizable panels on a grid, and a **List Layout** with vertically stacked, responsive panels. This system manages how multiple charts, embedding views, and tables are arranged, resized, and interacted with in the user interface.

For information about individual chart types and their implementations, see [Chart System](#4.2). For the overall viewer application structure, see [Viewer Application](#4.4).

**Sources:** [packages/viewer/src/layouts/dashboard/DashboardChartPanel.svelte](), [packages/viewer/src/layouts/list/ListLayout.svelte]()

---

## Layout Architecture

The layout system consists of two primary layout implementations that both conform to the `LayoutProps` interface. Each layout receives a dictionary of chart specifications and manages their visual presentation and user interactions.

```mermaid
graph TB
    subgraph "Layout System"
        LayoutProps["LayoutProps&lt;LayoutState&gt;<br/>Interface"]
        
        DashboardLayout["Dashboard Layout<br/>Grid-based positioning"]
        ListLayout["List Layout<br/>Vertical stacking"]
        
        LayoutProps --> DashboardLayout
        LayoutProps --> ListLayout
    end
    
    subgraph "Panel Components"
        DashboardChartPanel["DashboardChartPanel.svelte<br/>Draggable/resizable panel"]
        ListChartPanel["ListChartPanel.svelte<br/>Collapsible panel"]
        
        DashboardLayout --> DashboardChartPanel
        ListLayout --> ListChartPanel
    end
    
    subgraph "Shared Components"
        Resizer["Resizer.svelte<br/>Split pane divider"]
        SpecEditor["SpecEditor.svelte<br/>JSON editor"]
        
        ListLayout --> Resizer
        DashboardChartPanel --> SpecEditor
        ListChartPanel --> SpecEditor
    end
    
    subgraph "Chart System"
        ChartView["ChartView.svelte<br/>Renders individual charts"]
        
        DashboardChartPanel --> ChartView
        ListChartPanel --> ChartView
    end
```

**Interface Definition**

The `LayoutProps<LayoutState>` interface defines the contract for all layouts:

| Property | Type | Description |
|----------|------|-------------|
| `context` | `ChartContext` | Chart context with coordinator, data table, and theme |
| `charts` | `Record<string, any>` | Dictionary of chart specifications keyed by ID |
| `chartView` | Render function | Function to render a chart given its ID and dimensions |
| `state` | `LayoutState` | Layout-specific state (varies by layout type) |
| `onStateChange` | Callback | Notifies parent of layout state changes |
| `onChartsChange` | Callback | Notifies parent when charts are added/removed |
| `onChartStatesChange` | Callback | Notifies parent when individual chart states change |

**Sources:** [packages/viewer/src/layouts/layout.js](), [packages/viewer/src/charts/chart.ts:102-153]()

---

## Dashboard Layout

The Dashboard Layout provides a free-form grid system where charts can be positioned, resized, and dragged to any location. Each chart occupies a rectangular region defined by grid coordinates.

### Grid Placement System

```mermaid
graph LR
    subgraph "Grid System"
        Grid["Grid<br/>placement.ts"]
        
        NumColumns["numColumns: number<br/>Grid column count"]
        XScaler["xScaler: number<br/>Pixels per column"]
        YScaler["yScaler: number<br/>Pixels per row"]
        
        Grid --> NumColumns
        Grid --> XScaler
        Grid --> YScaler
    end
    
    subgraph "Placement"
        PlacementSpec["Placement Spec<br/>{x, y, width, height}"]
        ResolvedPlacement["Resolved Placement<br/>{x: px, y: px, width: px, height: px}"]
        
        PlacementSpec --> |"grid.resolvePlacement()"|ResolvedPlacement
    end
    
    subgraph "Panel"
        DashboardChartPanel2["DashboardChartPanel<br/>Positioned absolutely"]
        
        ResolvedPlacement --> DashboardChartPanel2
    end
```

Each panel placement is defined by grid coordinates:

```typescript
interface Placement {
  x: number;        // Column position (0-based)
  y: number;        // Row position (0-based)
  width: number;    // Width in columns
  height: number;   // Height in rows
}
```

The `Grid` object converts these logical coordinates to pixel positions based on the container size and number of columns.

**Sources:** [packages/viewer/src/layouts/dashboard/placement.js](), [packages/viewer/src/layouts/dashboard/DashboardChartPanel.svelte:58]()

### Drag and Resize Interactions

DashboardChartPanel implements eight interaction zones for resizing and one for dragging:

```mermaid
graph TB
    subgraph "Interaction Zones"
        DragZone["Drag Handle<br/>Title bar<br/>Mask: [1,1,1,1]"]
        
        ResizeLeft["Left Edge<br/>Mask: [1,0,0,0]"]
        ResizeRight["Right Edge<br/>Mask: [0,0,1,0]"]
        ResizeTop["Top Edge<br/>Mask: [0,1,0,0]"]
        ResizeBottom["Bottom Edge<br/>Mask: [0,0,0,1]"]
        
        ResizeTopLeft["Top-Left Corner<br/>Mask: [1,1,0,0]"]
        ResizeTopRight["Top-Right Corner<br/>Mask: [0,1,1,0]"]
        ResizeBottomLeft["Bottom-Left Corner<br/>Mask: [1,0,0,1]"]
        ResizeBottomRight["Bottom-Right Corner<br/>Mask: [0,0,1,1]"]
    end
    
    InteractionHandler["interactionHandler<br/>@embedding-atlas/utils"]
    
    DragZone --> InteractionHandler
    ResizeLeft --> InteractionHandler
    ResizeRight --> InteractionHandler
    ResizeTop --> InteractionHandler
    ResizeBottom --> InteractionHandler
    ResizeTopLeft --> InteractionHandler
    ResizeTopRight --> InteractionHandler
    ResizeBottomLeft --> InteractionHandler
    ResizeBottomRight --> InteractionHandler
```

The drag handler uses a **mask system** `[x1, y1, x2, y2]` where each element is 0 or 1, indicating which corners of the placement rectangle should move with the cursor:

- `[1,1,1,1]`: Drag (both corners move together)
- `[1,0,0,0]`: Resize left edge (only x1 moves)
- `[0,0,1,0]`: Resize right edge (only x2 moves)
- `[1,1,0,0]`: Resize top-left corner (x1 and y1 move)

**Constraint Enforcement**

During dragging, the system enforces:
- Minimum width and height of 2 grid units [packages/viewer/src/layouts/dashboard/DashboardChartPanel.svelte:88-89]()
- Panels cannot extend beyond grid boundaries [packages/viewer/src/layouts/dashboard/DashboardChartPanel.svelte:91-96]()
- Coordinate snapping to integer grid positions [packages/viewer/src/layouts/dashboard/DashboardChartPanel.svelte:84-87]()

**Sources:** [packages/viewer/src/layouts/dashboard/DashboardChartPanel.svelte:68-119](), [packages/viewer/src/layouts/dashboard/DashboardChartPanel.svelte:196-276]()

### Panel Management

Each `DashboardChartPanel` provides:

| Feature | Implementation |
|---------|----------------|
| **Z-ordering** | `order` prop sets CSS `z-index`; clicking brings panel to front |
| **Edit mode** | Toggle between view and edit modes; edit mode shows `SpecEditor` |
| **Remove** | Corner button to delete panel from dashboard |
| **Visual feedback** | Hover effects on resize handles; shadow and border styling |

Panels include transition animations (100ms fade) when added or removed.

**Sources:** [packages/viewer/src/layouts/dashboard/DashboardChartPanel.svelte:60-62](), [packages/viewer/src/layouts/dashboard/DashboardChartPanel.svelte:135-140]()

---

## List Layout

The List Layout organizes charts into three sections—embedding, table, and charts—with responsive behavior that adapts to mobile and desktop viewports.

### Section Organization

```mermaid
graph TB
    subgraph "Desktop Layout"
        LeftPanel["Left Panel<br/>Embedding + Table"]
        RightPanel["Right Panel<br/>Charts"]
        
        EmbeddingSection["Embedding Section<br/>sections.embedding[]"]
        TableSection["Table Section<br/>sections.table[]"]
        ChartSection["Chart Section<br/>sections.chart[]"]
        
        LeftPanel --> EmbeddingSection
        LeftPanel --> TableSection
        RightPanel --> ChartSection
        
        VerticalResizer["Vertical Resizer<br/>Between embedding/table"]
        HorizontalResizer["Horizontal Resizer<br/>Between left/right panels"]
        
        EmbeddingSection --> VerticalResizer
        VerticalResizer --> TableSection
        LeftPanel --> HorizontalResizer
        HorizontalResizer --> RightPanel
    end
    
    subgraph "Mobile Layout"
        SingleColumn["Single Column<br/>Vertical scroll"]
        
        MobileOrder["Order:<br/>1. Embedding<br/>2. Charts<br/>3. Table"]
        
        SingleColumn --> MobileOrder
    end
    
    ContainerWidth["containerWidth"]
    
    ContainerWidth --> |"< 500px"|SingleColumn
    ContainerWidth --> |">= 500px"|LeftPanel
```

The `getSections()` function categorizes charts by type [packages/viewer/src/layouts/list/ListLayout.svelte:25-38]():

```typescript
function getSections(charts: Record<string, any>): Record<Section, string[]> {
  let r: Record<Section, string[]> = {
    embedding: [],  // Charts with type "embedding"
    table: [],      // Charts with type "table"  
    chart: [],      // All other chart types
  };
  // ... categorization logic
}
```

**Sources:** [packages/viewer/src/layouts/list/ListLayout.svelte:13-38](), [packages/viewer/src/layouts/list/ListLayout.svelte:74]()

### Responsive Layout Switching

The layout switches between desktop and mobile modes based on container width:

| Viewport | Threshold | Behavior |
|----------|-----------|----------|
| **Desktop** | `>= 500px` | Two-panel layout with resizable dividers |
| **Mobile** | `< 500px` | Single-column vertical scroll |

**Desktop Layout Features:**
- Embedding and table stack vertically in left panel
- Charts displayed in right panel with wrapping grid
- `Resizer` components for adjustable panel sizes
- Panel width and table height stored in component state [packages/viewer/src/layouts/list/ListLayout.svelte:68-70]()

**Mobile Layout Features:**
- All charts in single column
- Order: embedding → charts → table
- No resizers (fixed proportions)
- Collapsible panels to save screen space

**Sources:** [packages/viewer/src/layouts/list/ListLayout.svelte:118-246]()

### Dynamic Chart Width Calculation

For desktop layout, the system calculates optimal chart width to fit multiple columns:

```typescript
function chartWidth(total: number, desiredWidth: number) {
  const gap = 7;
  let nApprox = Math.round((total + gap) / (desiredWidth + gap));
  // Try n-1, n, and n+1 columns to find best fit
  // Returns width rounded to nearest 0.5px
}
```

This ensures charts maintain consistent sizes while filling available horizontal space.

**Sources:** [packages/viewer/src/layouts/list/ListLayout.svelte:80-94]()

### Chart Ordering and Visibility

ListLayout maintains chart order and visibility state:

```typescript
interface ListLayoutState {
  showTable?: boolean;
  showEmbedding?: boolean;
  showCharts?: boolean;
  
  chartsOrder?: string[];               // Custom ordering of chart IDs
  chartVisibility?: Record<string, boolean>;  // Per-chart visibility
}
```

Charts can be reordered using "Move up" and "Move down" buttons, which modify the `chartsOrder` array [packages/viewer/src/layouts/list/ListLayout.svelte:98-110]().

**Sources:** [packages/viewer/src/layouts/list/ListLayout.svelte:3-10](), [packages/viewer/src/layouts/list/ListLayout.svelte:96]()

---

## Panel Components

### ListChartPanel

The `ListChartPanel` component provides a collapsible panel for individual charts in the list layout:

```mermaid
graph TB
    subgraph "ListChartPanel Structure"
        Header["Header Bar<br/>Title + Controls"]
        Content["Content Area<br/>grid-template-rows transition"]
        
        TitleButton["Title Button<br/>Toggle collapse"]
        ControlButtons["Control Buttons<br/>Edit, Up, Down, Close"]
        
        Header --> TitleButton
        Header --> ControlButtons
        
        ChartRenderer["Chart Renderer<br/>chartView()"]
        EditorPane["Editor Pane<br/>SpecEditor + Confirm"]
        
        Content --> ChartRenderer
        Content --> |"if editing"|EditorPane
    end
    
    CollapseState["isVisible state"]
    
    CollapseState --> |"true: 1fr"|Content
    CollapseState --> |"false: 0fr"|Content
```

**Collapse Animation**

The panel uses CSS grid animation for smooth collapse/expand:

```css
style:grid-template-rows={isVisible ? "1fr" : "0fr"}
style:transition="grid-template-rows 300ms ease-in-out"
```

This technique allows the content to animate height without knowing its exact pixel height.

**Control Buttons**

| Button | Icon | Condition | Action |
|--------|------|-----------|--------|
| **Edit** | `IconEdit`/`IconCheck` | `onSpecChange` defined | Toggle edit mode with `SpecEditor` |
| **Move Up** | `IconUp` | Not first in list | Reorder chart upward |
| **Move Down** | `IconDown` | Not last in list | Reorder chart downward |
| **Close** | `IconClose` | `onRemove` defined | Remove chart from layout |

Buttons are hidden by default and appear on hover (`sm:opacity-0 group-hover:opacity-100`).

**Sources:** [packages/viewer/src/layouts/list/ListChartPanel.svelte:51-122]()

### DashboardChartPanel

The `DashboardChartPanel` extends panel functionality with absolute positioning and resize handles:

**Visual Structure:**
- Outer container: Absolutely positioned with fade transition
- Inner container: Rounded card with shadow, flex column layout
- Header: Drag handle with title and controls
- Content area: Chart renderer or spec editor
- Resize zones: Eight invisible interaction areas overlaid on edges and corners

**Edit Mode Behavior:**

When editing is enabled:
1. Panel displays `SpecEditor` with current spec as initial value
2. User modifies JSON in editor
3. Clicking "Confirm" button calls `onSpecChange` with new spec
4. Edit mode exits and chart re-renders with new specification

**Bring to Front:**

Clicking anywhere on the panel calls `onBringToFront()`, which updates the panel's z-index order. This ensures the active panel appears above others.

**Sources:** [packages/viewer/src/layouts/dashboard/DashboardChartPanel.svelte:128-194](), [packages/viewer/src/layouts/dashboard/DashboardChartPanel.svelte:137-139]()

---

## Resizer Component

The `Resizer` component provides an interactive divider for adjusting split pane sizes in the list layout:

```mermaid
graph LR
    subgraph "Resizer Component"
        ResizerDiv["div.cursor-{ns/ew}-resize<br/>Interactive zone"]
        
        Axis["axis: 'x' | 'y'"]
        Value["value: number"]
        Min["min?: number"]
        Max["max?: number"]
        Scaler["scaler: 1 | -1"]
        
        ResizerDiv --> Axis
        ResizerDiv --> Value
        ResizerDiv --> Min
        ResizerDiv --> Max
        ResizerDiv --> Scaler
    end
    
    InteractionHandler2["interactionHandler<br/>drag handler"]
    
    ResizerDiv --> InteractionHandler2
    
    OnChange["onChange(newValue)<br/>Callback"]
    
    InteractionHandler2 --> OnChange
```

**Configuration:**

| Prop | Type | Purpose |
|------|------|---------|
| `axis` | `"x" \| "y"` | Whether to resize horizontally or vertically |
| `scaler` | `1 \| -1` | Direction: 1 = increase on drag down/right, -1 = decrease |
| `min`, `max` | `number?` | Optional bounds for the value |
| `value` | `number` | Current size value |
| `onChange` | `(v: number) => void` | Callback when value changes |

**Usage Example:**

In ListLayout, a vertical resizer adjusts table height:

```svelte
<Resizer
  class="h-2 flex-none"
  axis="y"
  min={100}
  max={containerHeight - 100}
  scaler={-1}
  value={tableHeight}
  onChange={(v) => (tableHeight = v)}
/>
```

The `scaler={-1}` means dragging down decreases the table height (increasing embedding height above it).

**Sources:** [packages/viewer/src/layouts/list/Resizer.svelte](), [packages/viewer/src/layouts/list/ListLayout.svelte:134-142]()

---

## Responsive Design Patterns

The layout system employs several responsive design patterns:

### Breakpoint Detection

```typescript
let isMobileLayout = $derived(containerWidth < 500);
```

The 500px threshold determines layout mode. This is based on container width, not viewport width, allowing the component to adapt when embedded in constrained spaces.

### Conditional Rendering

Both mobile and desktop layouts are defined in the same component with conditional blocks:

```svelte
{#if !isMobileLayout}
  <!-- Desktop layout structure -->
{:else}
  <!-- Mobile layout structure -->
{/if}
```

This ensures only one layout is in the DOM at a time, avoiding performance overhead.

### Flexible Chart Sizing

Desktop layout uses `chartWidth()` function to fit multiple columns of charts with consistent widths. Mobile layout uses full-width panels that stack vertically.

### Touch-Friendly Controls

Control buttons use adequate touch target sizes and are always visible on mobile (no hover requirement), while on desktop they appear on hover to reduce visual clutter:

```css
sm:opacity-0 group-hover:opacity-100
```

The `sm:` prefix applies styles only on small screens and up (desktop), while mobile gets full opacity by default.

**Sources:** [packages/viewer/src/layouts/list/ListLayout.svelte:74](), [packages/viewer/src/layouts/list/ListLayout.svelte:118-246]()

---

## State Persistence

Layout state is managed through the `onStateChange` callback, allowing parent components to persist layout configuration:

### Dashboard Layout State

```typescript
interface DashboardLayoutState {
  panels?: Record<string, {
    x: number;
    y: number;
    width: number;
    height: number;
  }>;
}
```

Panel placements are keyed by chart ID for persistence.

### List Layout State

```typescript
interface ListLayoutState {
  showTable?: boolean;
  showEmbedding?: boolean;
  showCharts?: boolean;
  chartsOrder?: string[];
  chartVisibility?: Record<string, boolean>;
}
```

This captures:
- Section visibility flags
- Custom chart ordering
- Individual chart collapse states

### State Updates

Layout components use partial updates to modify state:

```typescript
onStateChange({ chartsOrder: newOrder });
onStateChange({ chartVisibility: { [id]: visible } });
```

The parent component merges these updates into the full state object, which may be persisted to local storage or a backend service.

**Sources:** [packages/viewer/src/layouts/list/ListLayout.svelte:3-10](), [packages/viewer/src/layouts/layout.js]()

---

## Integration with Chart System

The layout system integrates with the chart system through the `chartView` render function passed in `LayoutProps`:

```typescript
chartView: (props: {
  id: string;
  width?: number | "container";
  height?: number | "container";
  mode?: "view" | "edit";
}) => SnippetResult
```

This function renders a chart given its ID. Layouts control:
- **Dimensions**: Pass specific pixel dimensions or `"container"` to fill available space
- **Mode**: `"view"` for normal display, `"edit"` for charts that support inline editing

The function abstracts away chart implementation details, allowing layouts to manage positioning and sizing without knowing chart internals. The actual rendering is delegated to `ChartView.svelte`, which looks up the chart spec and instantiates the appropriate chart component.

**Sources:** [packages/viewer/src/layouts/layout.js](), [packages/viewer/src/layouts/dashboard/DashboardChartPanel.svelte:171](), [packages/viewer/src/layouts/list/ListChartPanel.svelte:96]()

---

# Page: Viewer Application

# Viewer Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/viewer/package.json](packages/viewer/package.json)
- [packages/viewer/src/app/Viewer.svelte](packages/viewer/src/app/Viewer.svelte)
- [packages/viewer/src/assets/chart_icons.ts](packages/viewer/src/assets/chart_icons.ts)
- [packages/viewer/src/charts/basic/Markdown.svelte](packages/viewer/src/charts/basic/Markdown.svelte)
- [packages/viewer/src/charts/chart.ts](packages/viewer/src/charts/chart.ts)
- [packages/viewer/src/charts/common/theme.ts](packages/viewer/src/charts/common/theme.ts)
- [packages/viewer/src/charts/embedding/Embedding.svelte](packages/viewer/src/charts/embedding/Embedding.svelte)
- [packages/viewer/src/charts/embedding/category_column.ts](packages/viewer/src/charts/embedding/category_column.ts)
- [packages/viewer/src/renderers/messages.ts](packages/viewer/src/renderers/messages.ts)
- [packages/viewer/src/widgets/CodeEditor.svelte](packages/viewer/src/widgets/CodeEditor.svelte)
- [packages/viewer/src/widgets/SegmentedControl.svelte](packages/viewer/src/widgets/SegmentedControl.svelte)

</details>



## Purpose and Scope

The Viewer Application is a Svelte-based container application that orchestrates the visualization experience for Embedding Atlas. It initializes the database connection, manages the global `ChartContext` shared by all charts, handles theme resolution, and provides the code editing interface. This page documents the application-level coordination layer.

For information about the specific chart implementations that run within this application, see [Chart System](#4.2). For details on the layout containers (Dashboard and List), see [Layout System](#4.3). For the underlying visualization engine, see [Core Visualization Components](#4.1).

## Application Entry Point

The main application is defined in [packages/viewer/src/app/Viewer.svelte:1-91]() and serves as the initialization and coordination layer.

### Initialization Sequence

```mermaid
sequenceDiagram
    participant Browser
    participant Viewer.svelte
    participant DataSource
    participant Coordinator
    participant EmbeddingAtlas
    
    Browser->>Viewer.svelte: onMount()
    Viewer.svelte->>Viewer.svelte: getQueryPayload("state")
    Note over Viewer.svelte: Load saved state from URL
    
    Viewer.svelte->>DataSource: initializeCoordinator(coordinator, "dataset")
    DataSource->>Coordinator: Load data & configure
    DataSource-->>Viewer.svelte: config (EmbeddingAtlasProps)
    
    Viewer.svelte->>Viewer.svelte: Set ready = true
    Viewer.svelte->>EmbeddingAtlas: Render with coordinator, data, config
    EmbeddingAtlas->>Browser: Display visualization
```

**Sources:** [packages/viewer/src/app/Viewer.svelte:30-43]()

### State Management

The Viewer manages three levels of state:

| State Type | Storage | Purpose |
|------------|---------|---------|
| `initialState` | URL query parameter | Restores user's previous view configuration |
| `config` | Returned from DataSource | Data-specific configuration (columns, labels, etc.) |
| `ready` / `error` / `status` | Component state | Loading UI indicators |

The application persists state changes back to the URL with debouncing:

```typescript
function onStateChange(state: EmbeddingAtlasState) {
  setQueryPayload("state", { ...state, predicate: undefined });
}
```

**Sources:** [packages/viewer/src/app/Viewer.svelte:57-59](), [packages/viewer/src/app/Viewer.svelte:79]()

## ChartContext System

The `ChartContext` interface defined in [packages/viewer/src/charts/chart.ts:38-100]() is the primary mechanism for sharing state and services between the application and individual charts.

### ChartContext Structure

```mermaid
graph TB
    ChartContext["ChartContext"]
    
    DataAccess["Data Access"]
    coordinator["coordinator: Coordinator"]
    table["table: string"]
    id["id: string (row ID column)"]
    columns["columns: ColumnDesc[]"]
    
    StateManagement["State Management"]
    filter["filter: Selection"]
    highlight["highlight: Writable<RowID>"]
    searchResult["searchResult: Readable"]
    
    Theming["Theming"]
    colorScheme["colorScheme: Readable"]
    theme["theme: Readable<ChartThemeConfig>"]
    columnStyles["columnStyles: Readable"]
    
    Caching["Caching"]
    cache["cache: ChartContextCache"]
    persistentCache["persistentCache: {get, set}"]
    
    ViewConfig["View Configuration"]
    embeddingViewConfig["embeddingViewConfig"]
    embeddingViewLabels["embeddingViewLabels"]
    tableCellRenderers["tableCellRenderers"]
    
    Search["Search Integration"]
    search["search?: (query, mode) => void"]
    searchModes["searchModes?: string[]"]
    
    ChartContext --> DataAccess
    ChartContext --> StateManagement
    ChartContext --> Theming
    ChartContext --> Caching
    ChartContext --> ViewConfig
    ChartContext --> Search
    
    DataAccess --> coordinator
    DataAccess --> table
    DataAccess --> id
    DataAccess --> columns
    
    StateManagement --> filter
    StateManagement --> highlight
    StateManagement --> searchResult
    
    Theming --> colorScheme
    Theming --> theme
    Theming --> columnStyles
    
    Caching --> cache
    Caching --> persistentCache
    
    ViewConfig --> embeddingViewConfig
    ViewConfig --> embeddingViewLabels
    ViewConfig --> tableCellRenderers
    
    Search --> search
    Search --> searchModes
```

**Sources:** [packages/viewer/src/charts/chart.ts:38-100]()

### ChartContextCache Implementation

The `ChartContextCache` class provides a simple key-value cache for intermediate results computed by charts:

```typescript
class ChartContextCache {
  private contents: Map<string, any>;
  
  value<T>(key: string, valueFunc: () => T): T {
    if (this.contents.has(key)) {
      return this.contents.get(key) as T;
    }
    const value = valueFunc();
    this.contents.set(key, value);
    return value;
  }
}
```

Charts use this cache to avoid recomputing expensive queries. For example, the embedding chart caches category column mappings:

```typescript
$effect.pre(() => {
  let promise = context.cache.value(`embedding/category/${categoryColumn}`, () =>
    makeCategoryColumn(context.coordinator, context.table, categoryColumn, theme)
  );
  promise.then((v) => {
    categoryLegend = v;
  });
});
```

**Sources:** [packages/viewer/src/charts/chart.ts:11-34](), [packages/viewer/src/charts/embedding/Embedding.svelte:101-111]()

### ChartViewProps Interface

Every chart component receives a standardized set of props through `ChartViewProps`:

| Property | Type | Purpose |
|----------|------|---------|
| `context` | `ChartContext` | Shared services and state (constant during lifecycle) |
| `width` | `number?` | Suggested width for the chart |
| `height` | `number?` | Suggested height for the chart |
| `spec` | `Spec` | JSON-serializable chart specification (data columns, axes, etc.) |
| `state` | `State` | User interaction state (brush position, checked boxes, etc.) |
| `mode` | `"view" \| "edit"` | Whether chart is in viewing or editing mode |
| `onStateChange` | `(state, mode?) => void` | Callback to update state |
| `onSpecChange` | `(spec, mode?) => void` | Callback to update spec |

**Sources:** [packages/viewer/src/charts/chart.ts:102-153]()

## Theme Resolution System

Theme resolution occurs in two stages: color scheme determination and theme configuration merging.

### Color Scheme Resolution

```mermaid
graph LR
    SystemPreference["systemColorScheme<br/>writable store"]
    UserOverride["User override<br/>(if set)"]
    FinalScheme["colorScheme<br/>Readable<'light' | 'dark'>"]
    
    SystemPreference --> FinalScheme
    UserOverride --> FinalScheme
    
    FinalScheme --> Charts["Charts receive<br/>via ChartContext"]
```

The `systemColorScheme` store tracks the browser's preferred color scheme and provides a writable override.

**Sources:** [packages/viewer/src/utils/color_scheme.ts](), [packages/viewer/src/app/Viewer.svelte:85]()

### Theme Configuration Merging

The `resolveChartTheme` function merges theme configurations with scheme-specific overrides:

```typescript
function resolveChartTheme(
  scheme: "light" | "dark", 
  config?: ChartThemeConfig
): ChartTheme {
  let theme = defaultTheme[scheme];
  if (config != undefined) {
    // Merge top-level config
    theme = mergeUpdates(theme, 
      mergeUpdates(config, { light: undefined, dark: undefined }) ?? config
    ) ?? theme;
    // Apply scheme-specific overrides
    if (config[scheme] != undefined) {
      theme = mergeUpdates(theme, config[scheme]) ?? theme;
    }
  }
  return theme;
}
```

This allows users to specify:
- Global theme properties (apply to both light and dark)
- Scheme-specific overrides under `light:` or `dark:` keys

**Sources:** [packages/viewer/src/charts/common/theme.ts:154-163]()

### Default Theme Values

The default theme includes:

| Property | Light | Dark |
|----------|-------|------|
| `interpolate` | `"pubugn"` | `"inferno"` |
| `categoryColors` | `defaultCategoryColors` | `defaultCategoryColors` |
| `markColor` | `"#3b82f6"` | `"#3b82f6"` |
| `embeddingColor` | `"#1f77b4"` | `"#1f77b4"` |
| `gridColor` | `colors.slate[300]` | `colors.slate[700]` |
| `brushBorder` | `colors.slate[500]` | `colors.slate[400]` |

**Sources:** [packages/viewer/src/charts/common/theme.ts:66-111]()

## CodeEditor Widget

The CodeEditor widget provides a full-featured code editing experience using CodeMirror 6. It is used in chart editing modes (e.g., editing markdown content, SQL queries, JSON specifications).

### CodeEditor Component Architecture

```mermaid
graph TB
    CodeEditor["CodeEditor.svelte"]
    
    Props["Props"]
    value["value: string"]
    colorScheme["colorScheme: 'light' | 'dark'"]
    language["language: string"]
    langOptions["json?: {schema}<br/>sql?: {table, columns}"]
    onChange["onChange: (value) => void"]
    
    makeCodeMirror["makeCodeMirror()<br/>Factory function"]
    
    Extensions["CodeMirror Extensions"]
    basic["basicExtensions()<br/>lineNumbers, history,<br/>autocompletion, etc."]
    langExt["Language Extensions<br/>jsonSchema()<br/>sql()<br/>markdown()"]
    themeExt["Theme<br/>oneDark (if dark)"]
    changeExt["onChangeExtension<br/>Calls onChange callback"]
    
    EditorView["EditorView<br/>CodeMirror instance"]
    Container["<div> container<br/>Rendered in DOM"]
    
    CodeEditor --> Props
    Props --> value
    Props --> colorScheme
    Props --> language
    Props --> langOptions
    Props --> onChange
    
    CodeEditor --> makeCodeMirror
    makeCodeMirror --> Extensions
    
    Extensions --> basic
    Extensions --> langExt
    Extensions --> themeExt
    Extensions --> changeExt
    
    makeCodeMirror --> EditorView
    EditorView --> Container
```

**Sources:** [packages/viewer/src/widgets/CodeEditor.svelte:1-252]()

### Language Support

The CodeEditor supports multiple languages with contextual features:

| Language | Features |
|----------|----------|
| `json` / `json5` | Schema validation and autocomplete via `codemirror-json-schema` |
| `sql` | PostgreSQL syntax, table/column autocomplete |
| `markdown` | Syntax highlighting |

SQL autocomplete configuration example:

```typescript
if (options.language == "sql") {
  languageExtensions.push(
    sql({
      dialect: PostgreSQL,
      upperCaseKeywords: true,
      schema: table != null ? {
        [table]: columns?.map((x) => ({
          label: x.name,
          detail: x.type,
          type: "property",
        })) ?? []
      } : undefined,
      defaultTable: table,
    })
  );
}
```

**Sources:** [packages/viewer/src/widgets/CodeEditor.svelte:129-150]()

### Usage in Charts

The Markdown chart uses CodeEditor in edit mode:

```svelte
{#if mode == "view"}
  <Container>
    {@html renderMarkdown(spec.content ?? "")}
  </Container>
{:else}
  <Container>
    <Input bind:value={() => spec.title ?? "", (value) => onSpecChange({ title: value })} />
    <CodeEditor
      value={spec.content}
      class="flex-1"
      language="markdown"
      onChange={(value) => {
        onSpecChange({ content: value });
      }}
    />
  </Container>
{/if}
```

**Sources:** [packages/viewer/src/charts/basic/Markdown.svelte:14-30]()

## Embedding Chart Integration

The Embedding chart [packages/viewer/src/charts/embedding/Embedding.svelte:1-362]() demonstrates how charts integrate with the Viewer application's context system.

### State and Configuration Flow

```mermaid
graph TB
    ChartViewProps["ChartViewProps"]
    context["context: ChartContext"]
    spec["spec: EmbeddingSpec"]
    chartState["state: State"]
    
    Derived["Derived Values"]
    theme["theme = resolveChartTheme($colorScheme, $themeConfig)"]
    categoryLegend["categoryLegend<br/>(cached via context.cache)"]
    totalPointCount["totalPointCount<br/>(from SQL query)"]
    
    LocalState["Local State"]
    tooltip["tooltip: DataPoint | null"]
    selection["selection: DataPoint[] | null"]
    overlayProps["overlayProps: {center, points} | null"]
    
    EmbeddingViewMosaic["<EmbeddingViewMosaic>"]
    config["config prop:<br/>mode, minimumDensity, pointSize,<br/>downsampleMaxPoints"]
    
    UIControls["UI Controls"]
    colorSelect["Color dropdown<br/>(category column)"]
    modeSelect["Mode: points | density"]
    pointSizeSlider["Point size slider"]
    maxPointsSlider["Max points slider"]
    
    ChartViewProps --> context
    ChartViewProps --> spec
    ChartViewProps --> chartState
    
    context --> Derived
    spec --> Derived
    
    Derived --> theme
    Derived --> categoryLegend
    Derived --> totalPointCount
    
    spec --> LocalState
    chartState --> LocalState
    
    LocalState --> tooltip
    LocalState --> selection
    LocalState --> overlayProps
    
    spec --> EmbeddingViewMosaic
    Derived --> EmbeddingViewMosaic
    LocalState --> EmbeddingViewMosaic
    
    EmbeddingViewMosaic --> config
    
    UIControls --> colorSelect
    UIControls --> modeSelect
    UIControls --> pointSizeSlider
    UIControls --> maxPointsSlider
    
    colorSelect --> spec
    modeSelect --> spec
    pointSizeSlider --> spec
    maxPointsSlider --> spec
```

**Sources:** [packages/viewer/src/charts/embedding/Embedding.svelte:67-227]()

### Category Column Processing

When a category column is selected, the Embedding chart creates an indexed version for efficient GPU rendering:

1. Query distinct values and counts [packages/viewer/src/charts/embedding/category_column.ts:48-65]()
2. Create an integer index column `__ev_{column}_id` [packages/viewer/src/charts/embedding/category_column.ts:71-77]()
3. Assign colors based on theme [packages/viewer/src/charts/embedding/category_column.ts:94-96]()
4. Generate legend entries with predicates [packages/viewer/src/charts/embedding/category_column.ts:96-101]()

For numeric columns, the system automatically bins values into ranges [packages/viewer/src/charts/embedding/category_column.ts:144-244]().

**Sources:** [packages/viewer/src/charts/embedding/category_column.ts:21-244]()

### Viewport Animation

The Embedding chart implements smooth viewport transitions when highlighting points:

```typescript
function startViewportAnimation(newState: ViewportState) {
  let start = animatingViewport ?? chartState.viewport;
  let duration = 800;
  let t0 = new Date().getTime();
  let callback = () => {
    let t = (new Date().getTime() - t0) / duration;
    if (t > 1) t = 1;
    animatingViewport = interpolateViewport(start, newState, cubicOut(t));
    if (t < 1) {
      currentViewportAnimation = requestAnimationFrame(callback);
    } else {
      onStateChange({ viewport: animatingViewport });
    }
  };
  currentViewportAnimation = requestAnimationFrame(callback);
}
```

**Sources:** [packages/viewer/src/charts/embedding/Embedding.svelte:176-202]()

## Custom Component System

Charts can provide custom overlays and tooltips by implementing a specific class interface. The Embedding chart uses this for its tooltip and search result overlay.

### Custom Component Class Factory

```typescript
function createCustomComponentClass(SvelteComponent: any) {
  return class CustomComponent {
    element: HTMLDivElement;
    componentInstance: any;
    
    constructor(element: HTMLDivElement, props: any) {
      this.element = element;
      this.componentInstance = new SvelteComponent({
        target: element,
        props: props
      });
    }
    
    update(props: any) {
      this.componentInstance.$set(props);
    }
    
    destroy() {
      this.componentInstance.$destroy();
    }
  };
}
```

**Sources:** [packages/viewer/src/charts/embedding/custom_components.ts]()

### Usage Pattern

```typescript
const CustomTooltip = createCustomComponentClass(Tooltip);
const CustomOverlay = createCustomComponentClass(Overlay);

// Pass to EmbeddingViewMosaic
customTooltip={{
  class: CustomTooltip,
  props: {
    darkMode: $colorScheme,
    columnStyles: $columnStyles,
    onNearestNeighborSearch: (id) => context.search?.(id, "neighbors")
  }
}}
customOverlay={{
  class: CustomOverlay,
  props: { ...(overlayProps ?? { points: [], center: null }) }
}}
```

**Sources:** [packages/viewer/src/charts/embedding/Embedding.svelte:230-242]()

## Package Configuration

The viewer package is configured as a private package within the monorepo with peer dependencies on Mosaic libraries:

```json
{
  "name": "@embedding-atlas/viewer",
  "type": "module",
  "private": true,
  "peerDependencies": {
    "@uwdata/mosaic-core": ">=0.19.0",
    "@uwdata/mosaic-spec": ">=0.19.0",
    "@uwdata/mosaic-sql": ">=0.19.0",
    "@uwdata/vgplot": ">=0.19.0"
  }
}
```

The build process includes downloading DuckDB extensions and building both the application and library outputs:

```json
"scripts": {
  "build": "uv run python scripts/download_duckdb_extensions.py && vite build && vite build --config vite.config.lib.js"
}
```

**Sources:** [packages/viewer/package.json:1-22](), [packages/viewer/package.json:6-11]()

---

# Page: Data Integration with Mosaic

# Data Integration with Mosaic

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/backend/embedding_atlas/data_source.py](packages/backend/embedding_atlas/data_source.py)
- [packages/backend/embedding_atlas/server.py](packages/backend/embedding_atlas/server.py)
- [packages/backend/embedding_atlas/streamlit.py](packages/backend/embedding_atlas/streamlit.py)
- [packages/backend/embedding_atlas/utils.py](packages/backend/embedding_atlas/utils.py)
- [packages/backend/embedding_atlas/widget.py](packages/backend/embedding_atlas/widget.py)
- [packages/backend/src/anywidget/index.ts](packages/backend/src/anywidget/index.ts)
- [packages/viewer/src/charts/basic/CountPlot.svelte](packages/viewer/src/charts/basic/CountPlot.svelte)
- [packages/viewer/src/charts/basic/CountPlotBar.svelte](packages/viewer/src/charts/basic/CountPlotBar.svelte)
- [packages/viewer/src/charts/default_charts.ts](packages/viewer/src/charts/default_charts.ts)

</details>



This document explains how Embedding Atlas integrates with the [Mosaic](https://github.com/uwdata/mosaic) framework for coordinated data visualization. Mosaic provides a reactive SQL query engine that enables cross-filtering between charts and efficient database queries.

For information about individual chart implementations, see [Chart System](#4.2). For details on the overall component architecture, see [Core Visualization Components](#4.1).

## Overview

Embedding Atlas uses the `@uwdata/mosaic-core` and `@uwdata/mosaic-sql` libraries to implement a coordinated multi-view visualization system. The integration enables:

- **Reactive SQL queries**: Charts generate SQL queries that automatically update when selections change
- **Cross-filtering**: Selections in one chart filter data in other charts
- **Database abstraction**: Works with both client-side (DuckDB WASM) and server-side (Python DuckDB) databases
- **Efficient query coordination**: The Coordinator batches and optimizes database queries

Sources: [packages/viewer/src/charts/basic/CountPlot.svelte:1-10](), [packages/backend/src/anywidget/index.ts:1-10]()

## Architecture Overview

```mermaid
graph TB
    subgraph "Chart Components"
        CountPlot["CountPlot.svelte"]
        Histogram["Histogram chart"]
        EmbeddingChart["Embedding chart"]
    end
    
    subgraph "Mosaic Core (@uwdata/mosaic-core)"
        Coordinator["Coordinator<br/>Query orchestration"]
        Selection["Selection<br/>Filter state"]
        Client1["Client (CountPlot)"]
        Client2["Client (Histogram)"]
        Client3["Client (Embedding)"]
    end
    
    subgraph "Database Layer"
        Connector["Connector interface<br/>query(sql) → Promise"]
        DuckDBWASM["DuckDB WASM<br/>(client-side)"]
        ServerConnector["Server Connector<br/>(widget/server)"]
        PythonDuckDB["DuckDB Python<br/>(server-side)"]
    end
    
    subgraph "SQL Generation (@uwdata/mosaic-sql)"
        QueryBuilder["SQL.Query<br/>SQL.column<br/>SQL.and/or/not"]
    end
    
    CountPlot -->|"makeClient()"| Client1
    Histogram -->|"makeClient()"| Client2
    EmbeddingChart -->|"makeClient()"| Client3
    
    Client1 --> Coordinator
    Client2 --> Coordinator
    Client3 --> Coordinator
    
    Coordinator -->|"filter.update()"| Selection
    Selection -->|"predicate"| Client1
    Selection -->|"predicate"| Client2
    Selection -->|"predicate"| Client3
    
    Coordinator --> Connector
    Connector -->|"WASM mode"| DuckDBWASM
    Connector -->|"Server mode"| ServerConnector
    ServerConnector -->|"HTTP/WS"| PythonDuckDB
    
    CountPlot -->|"Build SQL"| QueryBuilder
    Histogram -->|"Build SQL"| QueryBuilder
    QueryBuilder -->|"SQL string"| Client1
```

**Diagram: Mosaic Integration Architecture**

The system consists of three layers: chart components create clients, clients coordinate through the Coordinator and Selection objects, and queries execute through a database Connector interface.

Sources: [packages/viewer/src/charts/basic/CountPlot.svelte:113-236](), [packages/backend/src/anywidget/index.ts:16-54]()

## Coordinator Pattern

The `Coordinator` is the central object that manages all data queries and cross-filtering between charts. Each visualization instance has a single Coordinator that all charts share.

### Coordinator Initialization

| Context | Location | Coordinator Creation |
|---------|----------|---------------------|
| Jupyter Widget | [packages/backend/src/anywidget/index.ts:86]() | `new Coordinator()` with custom database connector |
| Standalone Viewer | Viewer application | `new Coordinator()` with DuckDB WASM |
| React/Svelte Integration | User application code | User provides Coordinator instance |

### Setting the Database Connector

The Coordinator delegates all database queries to a `Connector` object:

```typescript
// From anywidget/index.ts
const coordinator = new Coordinator();
coordinator.databaseConnector(makeDatabaseConnector(view.model));
```

The `Connector` interface requires a single method:

```typescript
interface Connector {
  query(query: any): Promise<any>;
}
```

Sources: [packages/backend/src/anywidget/index.ts:86-87]()

## Database Connectors

Embedding Atlas supports multiple database connector implementations depending on the deployment mode.

### Server-Side Connector (Widget)

In Jupyter notebooks, the widget creates a connector that sends queries to the Python backend via Jupyter's message passing:

```mermaid
sequenceDiagram
    participant Chart as "Chart Component"
    participant Client as "Mosaic Client"
    participant Connector as "makeDatabaseConnector"
    participant Widget as "Jupyter Widget"
    participant Python as "Python Backend"
    participant DuckDB as "DuckDB Python"
    
    Chart->>Client: query(predicate)
    Client->>Connector: query({sql, type})
    Connector->>Widget: send({sql, type, uuid})
    Widget->>Python: _handle_custom_msg
    Python->>DuckDB: execute(sql)
    DuckDB->>Python: Arrow/JSON result
    Python->>Widget: send({type, uuid, result})
    Widget->>Connector: resolve(table)
    Connector->>Client: return table
    Client->>Chart: queryResult(table)
```

**Diagram: Server-Side Query Flow**

The connector implementation handles message routing and format conversion:

[packages/backend/src/anywidget/index.ts:16-54]()

Key aspects:
- **UUID tracking**: Each query gets a unique ID for response matching
- **Buffer handling**: Arrow data is sent as binary buffers
- **Error handling**: Query errors are caught and rejected
- **Format support**: `arrow`, `json`, and `exec` command types

The Python backend handles incoming queries:

[packages/backend/embedding_atlas/widget.py:154-174]()

### Client-Side Connector (WASM)

When using DuckDB WASM in the browser, Mosaic's built-in connector handles queries entirely client-side. No custom connector is needed:

```typescript
// Mosaic automatically uses DuckDB WASM connector
const coordinator = new Coordinator();
```

### HTTP Connector (Server Mode)

The FastAPI server exposes a `/data/query` endpoint that accepts SQL queries:

[packages/backend/embedding_atlas/server.py:143-156]()

The server can return data in two formats:
- **Arrow format**: Binary IPC stream for efficient transfer
- **JSON format**: Standard JSON records

Sources: [packages/backend/embedding_atlas/server.py:87-107]()

## Client Pattern and Query Generation

Charts create Mosaic clients using `makeClient`, which connects them to the Coordinator and handles reactive queries.

### Creating a Client

The `makeClient` function from `@uwdata/mosaic-core` establishes the connection:

[packages/viewer/src/charts/basic/CountPlot.svelte:125-236]()

Key properties:
- **`coordinator`**: The shared Coordinator instance
- **`selection`**: The Selection object to react to
- **`query(predicate)`**: Function that generates SQL based on current filter
- **`queryResult(result)`**: Callback invoked with query results

### SQL Query Generation

Charts use `@uwdata/mosaic-sql` to build type-safe SQL queries. The library provides a fluent API:

```typescript
// From CountPlot.svelte
SQL.Query.from(table)
  .select({
    value: SQL.cast(SQL.column(field), "TEXT"),
    count: SQL.count(),
    countSelected: SQL.sum(SQL.cast(predicate, "INT"))
  })
  .groupby(SQL.column(field))
  .orderby(SQL.desc("count"))
  .limit(limit + 1)
```

Common SQL builder functions:

| Function | Purpose | Example |
|----------|---------|---------|
| `SQL.Query.from(table)` | Start query | `SQL.Query.from("dataset")` |
| `SQL.column(name)` | Reference column | `SQL.column("category")` |
| `SQL.count()` | Count aggregation | `.select({ count: SQL.count() })` |
| `SQL.sum(expr)` | Sum aggregation | `SQL.sum("value")` |
| `SQL.and(...exprs)` | AND condition | `SQL.and(expr1, expr2)` |
| `SQL.or(...exprs)` | OR condition | `SQL.or(expr1, expr2)` |
| `SQL.isNull(expr)` | NULL check | `SQL.isNull(SQL.column("x"))` |
| `SQL.isIn(col, values)` | IN clause | `SQL.isIn("cat", [lit1, lit2])` |
| `SQL.literal(value)` | Literal value | `SQL.literal("text")` |
| `SQL.cast(expr, type)` | Type cast | `SQL.cast(col, "TEXT")` |

Sources: [packages/viewer/src/charts/basic/CountPlot.svelte:63-111]()

### Predicate Handling

The `query` function receives a `predicate` parameter representing the current filter state. Charts must:

1. **Include the predicate in queries**: Calculate both total and filtered counts
2. **Generate predicates from selections**: Convert UI selections to SQL expressions

Example from CountPlot:

```typescript
// Query includes both total and selected counts
.select({
  value: expr,
  count: SQL.count(),
  countSelected: SQL.sum(SQL.cast(predicate, "INT")),
  // ...
})
```

[packages/viewer/src/charts/basic/CountPlot.svelte:132-138]()

To generate predicates from selection state:

[packages/viewer/src/charts/basic/CountPlot.svelte:238-277]()

The `makePredicate` function handles:
- **NULL values**: Special handling with `SQL.isNull()`
- **"Other" category**: Negation of known values
- **List fields**: Using `list_contains()` for array columns

Sources: [packages/viewer/src/charts/basic/CountPlot.svelte:238-277]()

## Selection Propagation

Selections are managed through the `Selection` object, which coordinates filtering across all charts.

### Selection Update Flow

```mermaid
sequenceDiagram
    participant User as "User Interaction"
    participant Chart as "CountPlot"
    participant Source as "Selection Source"
    participant Selection as "Selection Object"
    participant Client1 as "Client (CountPlot)"
    participant Client2 as "Client (Other Charts)"
    participant Coordinator as "Coordinator"
    
    User->>Chart: Click category
    Chart->>Chart: toggleSelection()
    Chart->>Chart: onStateChange({selection})
    
    Note over Chart,Selection: $effect.pre() watches state
    
    Chart->>Source: Create SelectionClause
    Chart->>Selection: filter.update(clause)
    
    Note over Selection: clause = {<br/>  source: source,<br/>  clients: Set([client]),<br/>  value: ["cat1", "cat2"],<br/>  predicate: SQL expression<br/>}
    
    Selection->>Coordinator: Notify selection changed
    Coordinator->>Client1: Re-run query(predicate)
    Coordinator->>Client2: Re-run query(predicate)
    
    Client1->>Chart: queryResult(newData)
    Chart->>Chart: Update visualization
```

**Diagram: Selection Propagation Flow**

### SelectionClause Structure

When updating a selection, charts provide a `SelectionClause` object:

```typescript
interface SelectionClause {
  source: { reset: () => void };      // Object that "owns" this selection
  clients: Set<Client>;                // Clients that should receive updates
  value: any[] | null;                 // High-level selection value (e.g., category names)
  predicate: SQL.ExprNode | null;      // SQL expression for filtering
}
```

Example from CountPlot:

[packages/viewer/src/charts/basic/CountPlot.svelte:286-295]()

### Reactive Selection Updates

Svelte's `$effect.pre()` ensures selections stay synchronized:

[packages/viewer/src/charts/basic/CountPlot.svelte:286-295]()

The effect:
1. Watches the `selection` state variable
2. Generates a new predicate when selection changes
3. Updates the Selection object
4. Triggers re-queries in all connected clients

### Resetting Selections

The `source` object provides a `reset()` method to clear the selection:

[packages/viewer/src/charts/basic/CountPlot.svelte:279-283]()

Sources: [packages/viewer/src/charts/basic/CountPlot.svelte:279-305]()

## Database Query Utilities

The system provides utility functions for common database operations using the Coordinator.

### Column Descriptions

Query column metadata from the database:

```typescript
// From default_charts.ts
let columns = await columnDescriptions(coordinator, table);
// Returns: Array<{ name: string, type: string, jsType: string }>
```

This function queries the database schema to determine column types and infer appropriate JavaScript types for building charts.

### Distinct Count

Count unique values in a column:

```typescript
let distinct = await distinctCount(coordinator, table, columnName);
```

Used to determine whether a column should be visualized as a count plot or histogram.

Sources: [packages/viewer/src/charts/default_charts.ts:29-102]()

## Query Execution Modes

The server supports different query execution modes based on the `duckdb_uri` configuration:

| Mode | `duckdb_uri` | Behavior |
|------|--------------|----------|
| Client-side WASM | `"wasm"` | Metadata indicates browser should use DuckDB WASM |
| Server-side | `"server"` | Server executes queries using Python DuckDB |
| Remote HTTP | `"http://..."` | Metadata points to external DuckDB REST endpoint |
| Remote WebSocket | `"ws://..."` | Metadata points to external DuckDB socket endpoint |

The metadata endpoint configures the client:

[packages/backend/embedding_atlas/server.py:45-64]()

When `duckdb_uri == "server"`, the FastAPI server handles queries directly:

[packages/backend/embedding_atlas/server.py:82-108]()

Sources: [packages/backend/embedding_atlas/server.py:22-108]()

## List Data Support

CountPlot and other charts support list-valued columns (e.g., arrays of tags) through specialized SQL queries.

### Unnesting Lists

For list columns, queries use `UNNEST()` to expand array values:

[packages/viewer/src/charts/basic/CountPlot.svelte:146-170]()

The query:
1. Creates an intermediate table with unnested values
2. Counts occurrences across all list elements
3. Applies the filter predicate appropriately

### List Predicates

Selection predicates for lists use `list_contains()`:

```typescript
// Check if list contains a specific value
SQL.listContains(fieldExpr, SQL.literal(selectedValue))

// Check for "other" values not in known list
SQL.sql`len(list_filter(${expr}, x -> x NOT IN (${literals}))) > 0`
```

[packages/viewer/src/charts/basic/CountPlot.svelte:259-274]()

Sources: [packages/viewer/src/charts/basic/CountPlot.svelte:146-274]()

## Integration Examples

### Example: Creating a Custom Chart with Mosaic

To create a chart that integrates with the Mosaic system:

```typescript
import { makeClient, type Coordinator, type Selection } from "@uwdata/mosaic-core";
import * as SQL from "@uwdata/mosaic-sql";

function initializeChart(
  coordinator: Coordinator,
  table: string,
  filter: Selection
) {
  let client = makeClient({
    coordinator: coordinator,
    selection: filter,
    query: (predicate) => {
      return SQL.Query.from(table)
        .select({
          // Your aggregations here
          total: SQL.count(),
          filtered: SQL.sum(SQL.cast(predicate, "INT"))
        })
        // Add grouping, ordering, etc.
    },
    queryResult: (result) => {
      // Handle query results
      let rows = result.toArray();
      // Update visualization
    }
  });
  
  return () => client.destroy();
}
```

### Example: Updating Selection

To update the selection when user interacts with the chart:

```typescript
let source = { reset: () => { /* clear selection */ } };

// In reactive effect
$effect.pre(() => {
  let clause = {
    source: source,
    clients: new Set([client]),
    value: mySelection,
    predicate: mySelection ? generatePredicate(mySelection) : null
  };
  filter.update(clause);
});
```

Sources: [packages/viewer/src/charts/basic/CountPlot.svelte:113-310]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [packages/backend/embedding_atlas/__init__.py](packages/backend/embedding_atlas/__init__.py)
- [packages/embedding-atlas/package.json](packages/embedding-atlas/package.json)
- [packages/viewer/src/assets/icons.ts](packages/viewer/src/assets/icons.ts)

</details>



This page provides an overview of the development environment and workflow for the Embedding Atlas project. The codebase is organized as a monorepo with multiple programming languages and specialized build toolchains. This page introduces the key concepts and points to detailed documentation in child pages.

**Navigation:**
- For detailed build system and CI/CD information, see [Build System and CI/CD](#5.1)
- For local development setup instructions, see [Development Setup](#5.2)
- For documentation generation details, see [Documentation System](#5.3)
- For testing procedures and strategy, see [Testing Strategy](#5.4)

## Monorepo Structure

The project uses npm workspaces to manage multiple packages in a single repository. The workspace is defined at the repository root in `package.json`.

**Workspace Organization**
```mermaid
graph TB
    ROOT["@embedding-atlas/workspace<br/>package.json<br/>Root workspace"]
    
    subgraph "Frontend Packages"
        UTILS["@embedding-atlas/utils<br/>packages/utils"]
        COMPONENT["@embedding-atlas/component<br/>packages/component"]
        VIEWER["@embedding-atlas/viewer<br/>packages/viewer"]
        TABLE["@embedding-atlas/table<br/>packages/table"]
        ATLAS["embedding-atlas<br/>packages/embedding-atlas"]
    end
    
    subgraph "WASM Packages"
        UMAP_WASM["@embedding-atlas/umap-wasm<br/>packages/umap-wasm"]
        DENSITY["@embedding-atlas/density-clustering<br/>packages/density-clustering"]
    end
    
    subgraph "Backend & Docs"
        BACKEND["@embedding-atlas/backend<br/>packages/backend"]
        EXAMPLES["@embedding-atlas/examples<br/>packages/examples"]
        DOCS["@embedding-atlas/docs<br/>packages/docs"]
    end
    
    ROOT --> UTILS
    ROOT --> COMPONENT
    ROOT --> VIEWER
    ROOT --> TABLE
    ROOT --> ATLAS
    ROOT --> UMAP_WASM
    ROOT --> DENSITY
    ROOT --> BACKEND
    ROOT --> EXAMPLES
    ROOT --> DOCS
    
    COMPONENT --> UTILS
    VIEWER --> COMPONENT
    ATLAS --> VIEWER
    ATLAS --> TABLE
    ATLAS --> UMAP_WASM
    ATLAS --> DENSITY
```

Sources: [package.json:1-29](), [package-lock.json:1-27]()

The workspace configuration defines nine package locations under `workspaces` [package.json:4-14](). Each package has its own `package.json` file and can depend on other packages within the monorepo. The main distributable package is `embedding-atlas` [packages/embedding-atlas/package.json:2](), which exports framework-specific entry points for React and Svelte [packages/embedding-atlas/package.json:45-58]().

## Multi-Language Development

The project integrates five programming languages, each serving a specific purpose:

| Language | Purpose | Build Tool | Output Location |
|----------|---------|------------|-----------------|
| TypeScript/JavaScript | Frontend components, UI | Vite, esbuild | `packages/*/dist/` |
| Python | Backend API, ML algorithms | uv, setuptools | `packages/backend/dist/` |
| Rust | Density clustering algorithm | wasm-pack | `packages/density-clustering/` |
| C++ | UMAP projection algorithm | Emscripten | `packages/umap-wasm/` |
| WGSL | GPU shaders | Vite (inline) | Bundled in JS |

**Language Integration Architecture**
```mermaid
graph LR
    subgraph "Source Files"
        TS["TypeScript<br/>.ts, .svelte files"]
        PY["Python<br/>.py files"]
        RS["Rust<br/>.rs files"]
        CPP["C++<br/>.cpp, .h files"]
        WGSL["WGSL<br/>shader code"]
    end
    
    subgraph "Build Tools"
        VITE["Vite<br/>vite.config.ts"]
        UV["uv<br/>pyproject.toml"]
        WASM_PACK["wasm-pack<br/>Cargo.toml"]
        EMSCRIPTEN["emcc<br/>Makefile"]
    end
    
    subgraph "Artifacts"
        JS_BUNDLE["JavaScript<br/>dist/*.js"]
        PY_WHEEL["Python Wheel<br/>dist/*.whl"]
        WASM["WebAssembly<br/>*.wasm"]
    end
    
    TS --> VITE
    PY --> UV
    RS --> WASM_PACK
    CPP --> EMSCRIPTEN
    WGSL --> VITE
    
    VITE --> JS_BUNDLE
    UV --> PY_WHEEL
    WASM_PACK --> WASM
    EMSCRIPTEN --> WASM
```

Sources: [.github/workflows/ci.yml:30-43](), [package.json:16-20]()

## Development Scripts

The root `package.json` defines workspace-level scripts that orchestrate builds and checks across all packages:

| Script | Command | Purpose |
|--------|---------|---------|
| `build` | `./scripts/build.sh` | Build all JavaScript and Python packages |
| `test` | `npm run test -w ...` | Run tests for WASM and utility packages |
| `check` | `npm run check -w ...` | Type-check TypeScript packages |
| `check-format` | `prettier -c . && uvx ruff ...` | Verify code formatting |

Sources: [package.json:16-20]()

The `build` script [package.json:17]() orchestrates the complete build process by invoking `scripts/build.sh`, which builds packages in dependency order. The `check` script [package.json:19]() runs `svelte-check` on all TypeScript packages containing Svelte components.

## Key Development Workflows

### Building Packages Locally

To build all packages from source:

```bash
# Install JavaScript dependencies
npm ci

# Build WebAssembly modules (requires Emscripten and Rust)
./scripts/build_wasm.sh

# Build all packages
npm run build
```

The WASM build step requires Emscripten 4.0.13 and Rust toolchain [.github/workflows/ci.yml:40-48](). See [Development Setup](#5.2) for detailed environment configuration.

### Type Checking

Type checking is performed using `svelte-check` for packages with TypeScript and Svelte components:

```bash
npm run check
```

This runs `npm run check` in each TypeScript workspace [package.json:19]().

### Code Formatting

The project uses Prettier for JavaScript/TypeScript and Ruff for Python:

```bash
# Check formatting (CI mode)
npm run check-format

# Fix formatting
npx prettier --write .
uvx ruff format
```

Sources: [package.json:20]()

## CI/CD Integration

The continuous integration pipeline is defined in `.github/workflows/ci.yml` and runs on push to main, pull requests, and releases. The CI workflow:

1. Sets up build environment (Node.js 24, Python 3.11, Emscripten, Rust)
2. Generates demo data with caching
3. Builds WASM modules
4. Builds all JavaScript and Python packages
5. Runs type checks and tests
6. Publishes to npm, PyPI, and GitHub Pages on release

For detailed CI/CD documentation, see [Build System and CI/CD](#5.1).

Sources: [.github/workflows/ci.yml:1-204]()

## Package Distribution

The build system produces multiple distributable artifacts:

**npm Distribution (`embedding-atlas`)**
- Main entry point: `dist/index.js` [packages/embedding-atlas/package.json:46-48]()
- React integration: `dist/react.js` [packages/embedding-atlas/package.json:50-52]()
- Svelte integration: `svelte/index.js` [packages/embedding-atlas/package.json:54-58]()

**PyPI Distribution (`embedding-atlas`)**
- Command-line tool: `embedding_atlas.cli`
- Jupyter widget: `embedding_atlas.widget`
- FastAPI server: `embedding_atlas.server`
- Streamlit component: `embedding_atlas.streamlit`

**GitHub Pages**
- Documentation site built with VitePress
- Location: `packages/docs/.vitepress/dist/`

Sources: [packages/embedding-atlas/package.json:41-58](), [packages/backend/embedding_atlas/__init__.py:1-4]()

## CI/CD Pipeline Architecture

The continuous integration and deployment system is defined in [.github/workflows/ci.yml:1-153]() and handles building, testing, and publishing all packages.

**CI/CD Pipeline Flow**
```mermaid
graph TD
    subgraph "Triggers"
        PUSH["push to main<br/>lines 4-6"]
        PR["pull_request<br/>lines 7-9"]
        RELEASE["release published<br/>lines 10-12"]
        MANUAL["workflow_dispatch<br/>lines 13-18"]
    end
    
    subgraph "Setup Phase"
        CHECKOUT["actions/checkout@v4<br/>lines 24-25"]
        NODE_SETUP["actions/setup-node@v3<br/>Node.js 22<br/>lines 27-30"]
        PYTHON_SETUP["actions/setup-python@v4<br/>Python 3.11<br/>lines 32-35"]
        EMSDK_SETUP["mymindstorm/setup-emsdk@v14<br/>Emscripten 4.0.13<br/>lines 37-40"]
        UV_SETUP["astral-sh/setup-uv@v5<br/>lines 42-43"]
    end
    
    subgraph "Build Phase"
        NPM_INSTALL["npm ci<br/>line 46"]
        CACHE_DEMO["actions/cache@v4<br/>Demo data cache<br/>lines 48-52"]
        GEN_DEMO["uv run generate_demo_data.py<br/>lines 54-56"]
        BUILD_WASM["./scripts/build_wasm.sh<br/>lines 58-59"]
        BUILD_PACKAGES["./scripts/build.sh<br/>lines 61-62"]
        RUN_TESTS["./scripts/test.sh<br/>lines 64-65"]
    end
    
    subgraph "Artifacts"
        NODE_ARTIFACT["node-dist<br/>packages/embedding-atlas/<br/>lines 67-71"]
        PYTHON_ARTIFACT["python-dist<br/>packages/backend/dist/<br/>lines 73-77"]
        DOCS_ARTIFACT["docs pages artifact<br/>packages/docs/.vitepress/dist/<br/>lines 79-82"]
    end
    
    subgraph "Publishing"
        PYPI_PUBLISH["publish-pypi job<br/>PyPI release<br/>lines 84-106"]
        NPM_PUBLISH["publish-npmjs job<br/>npm registry<br/>lines 108-134"]
        PAGES_PUBLISH["publish-pages job<br/>GitHub Pages<br/>lines 136-152"]
    end
    
    PUSH --> CHECKOUT
    PR --> CHECKOUT
    RELEASE --> CHECKOUT
    MANUAL --> CHECKOUT
    
    CHECKOUT --> NODE_SETUP
    NODE_SETUP --> PYTHON_SETUP
    PYTHON_SETUP --> EMSDK_SETUP
    EMSDK_SETUP --> UV_SETUP
    
    UV_SETUP --> NPM_INSTALL
    NPM_INSTALL --> CACHE_DEMO
    CACHE_DEMO --> GEN_DEMO
    GEN_DEMO --> BUILD_WASM
    BUILD_WASM --> BUILD_PACKAGES
    BUILD_PACKAGES --> RUN_TESTS
    
    RUN_TESTS --> NODE_ARTIFACT
    RUN_TESTS --> PYTHON_ARTIFACT
    RUN_TESTS --> DOCS_ARTIFACT
    
    NODE_ARTIFACT --> NPM_PUBLISH
    PYTHON_ARTIFACT --> PYPI_PUBLISH
    DOCS_ARTIFACT --> PAGES_PUBLISH
```

Sources: [.github/workflows/ci.yml:1-153]()

### Build Environment Requirements

The CI pipeline establishes a comprehensive build environment with specific tool versions:

| Tool | Version | Purpose |
|------|---------|---------|
| Node.js | 22 | JavaScript package builds |
| Python | 3.11 | Backend package and demo data |
| Emscripten | 4.0.13 | WebAssembly compilation |
| uv | latest | Python package management |

Sources: [.github/workflows/ci.yml:27-43]()

## WebAssembly Compilation Process

The WebAssembly modules require a complex build process involving third-party C++ libraries and Rust code compilation.

**WASM Build Dependencies and Compilation**
```mermaid
graph TD
    subgraph "Source Languages"
        RUST_SRC["Rust source<br/>density-clustering package"]
        CPP_SRC["C++ source<br/>umap-wasm/src/*.cpp"]
    end
    
    subgraph "Third Party C++ Libraries"
        UMAPPP["umappp<br/>e6a0ad380594e8b67c3b5f1ba4b1e201c1cf33a7"]
        KNNCOLLE["knncolle<br/>513dc09b8a681274da83df97c3d5b353a2b61c4b"]
        CPPKMEANS["CppKmeans<br/>v3.1.2"]
        EIGEN["Eigen<br/>3.4.0"]
        HNSWLIB["hnswlib<br/>v0.8.0"]
        NNDESCENT["nndescent<br/>514275f263be010712530a95e56ffc9b81b9110b"]
    end
    
    subgraph "Build Tools"
        DOWNLOAD_DEPS["download_dependencies.sh<br/>Git clone + checkout"]
        EMCC["emcc compiler<br/>Emscripten toolchain"]
        WASM_PACK["wasm-pack<br/>Rust to WASM"]
    end
    
    subgraph "Build Outputs"
        UMAP_RUNTIME["runtime.js<br/>UMAP WASM module"]
        DENSITY_WASM["density-clustering WASM<br/>Clustering module"]
    end
    
    DOWNLOAD_DEPS --> UMAPPP
    DOWNLOAD_DEPS --> KNNCOLLE
    DOWNLOAD_DEPS --> CPPKMEANS
    DOWNLOAD_DEPS --> EIGEN
    DOWNLOAD_DEPS --> HNSWLIB
    DOWNLOAD_DEPS --> NNDESCENT
    
    CPP_SRC --> EMCC
    UMAPPP --> EMCC
    KNNCOLLE --> EMCC
    CPPKMEANS --> EMCC
    EIGEN --> EMCC
    HNSWLIB --> EMCC
    NNDESCENT --> EMCC
    
    RUST_SRC --> WASM_PACK
    
    EMCC --> UMAP_RUNTIME
    WASM_PACK --> DENSITY_WASM
```

Sources: [packages/umap-wasm/third_party/download_dependencies.sh:1-74](), [packages/umap-wasm/Makefile:1-34](), [scripts/build_wasm.sh:1-19]()

### UMAP WASM Compilation Details

The UMAP WebAssembly module compilation process involves specific Emscripten compiler flags and includes multiple C++ libraries:

**Compilation Configuration:**
- **Compiler:** `emcc` with C++20 standard [packages/umap-wasm/Makefile:4]()
- **Optimization:** `-O3` with SIMD support (`-msimd128`) [packages/umap-wasm/Makefile:4,28]()
- **Environment:** Web environment with memory growth support [packages/umap-wasm/Makefile:24-26]()
- **Output:** Single-file modularized JavaScript module [packages/umap-wasm/Makefile:25,29-30]()

**Source Files Compiled:**
- Core UMAP implementation: [packages/umap-wasm/Makefile:1]()
  - `src/umap.cpp` - Main UMAP algorithm
  - `src/knn.cpp` - K-nearest neighbors
  - `src/memory.cpp` - Memory management
- nndescent integration: [packages/umap-wasm/Makefile:8-12]()
  - Distance calculations, nearest neighbor descent, random projection trees

Sources: [packages/umap-wasm/Makefile:1-34]()

### Third-Party Dependency Management

The `download_dependencies.sh` script manages third-party C++ libraries with specific commit hashes to ensure reproducible builds:

**Key Dependencies:**
- **umappp:** BSD 2-Clause License, commit `e6a0ad3` [packages/umap-wasm/third_party/download_dependencies.sh:43]()
- **knncolle:** MIT License, commit `513dc09` [packages/umap-wasm/third_party/download_dependencies.sh:46]()
- **Eigen:** Mozilla Public License 2.0, version `3.4.0` [packages/umap-wasm/third_party/download_dependencies.sh:61]()
- **hnswlib:** Apache License 2.0, version `v0.8.0` [packages/umap-wasm/third_party/download_dependencies.sh:67]()

The script includes a patch application for the nndescent library [packages/umap-wasm/third_party/download_dependencies.sh:71-73]().

Sources: [packages/umap-wasm/third_party/download_dependencies.sh:1-74]()

## Development Environment Setup

To set up a development environment for embedding-atlas:

### Prerequisites

1. **Node.js 22+** for JavaScript package development
2. **Python 3.11+** with uv package manager for backend development
3. **Emscripten 4.0.13** for WebAssembly compilation
4. **Git** for third-party dependency management

### Build Process

1. **Install JavaScript dependencies:**
   ```bash
   npm ci
   ```

2. **Generate demo data (cached):**
   ```bash
   cd packages/docs && uv run generate_demo_data.py
   ```

3. **Build WebAssembly modules:**
   ```bash
   ./scripts/build_wasm.sh
   ```

4. **Build all packages:**
   ```bash
   ./scripts/build.sh
   ```

5. **Run tests:**
   ```bash
   ./scripts/test.sh
   ```

Sources: [.github/workflows/ci.yml:45-65]()

The build system produces three main artifact types: Node.js distributions for npm publishing, Python wheels for PyPI, and documentation sites for GitHub Pages deployment [.github/workflows/ci.yml:67-82]().

---

# Page: Build System and CI/CD

# Build System and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [packages/backend/embedding_atlas/__init__.py](packages/backend/embedding_atlas/__init__.py)
- [packages/embedding-atlas/package.json](packages/embedding-atlas/package.json)
- [packages/viewer/src/assets/icons.ts](packages/viewer/src/assets/icons.ts)

</details>



## Purpose and Scope

This document describes the multi-language build system and continuous integration/continuous deployment (CI/CD) pipeline for Embedding Atlas. The build system orchestrates compilation of TypeScript, Rust, C++, Python, and WGSL shader code into distributable packages for npm and PyPI, along with documentation deployment to GitHub Pages.

For information about setting up a local development environment, see [Development Setup](#5.2). For details on the documentation generation process, see [Documentation System](#5.3).

**Sources:** [.github/workflows/ci.yml:1-204](), [package.json:1-30](), [packages/embedding-atlas/package.json:1-89]()

---

## Build System Architecture

The Embedding Atlas build system handles five programming languages through specialized toolchains, producing artifacts for three distribution channels (npm, PyPI, GitHub Pages).

### Multi-Language Compilation Pipeline

```mermaid
graph TB
    subgraph Sources["Source Code"]
        TS["TypeScript/JavaScript<br/>component, viewer, table<br/>embedding-atlas"]
        Rust["Rust<br/>density-clustering<br/>packages/density-clustering"]
        CPP["C++<br/>umap-wasm<br/>packages/umap-wasm"]
        Python["Python<br/>backend package<br/>packages/backend"]
        WGSL["WGSL Shaders<br/>*.wgsl files"]
    end
    
    subgraph Tools["Build Toolchains"]
        Node["Node.js 24<br/>npm workspaces"]
        Vite["Vite 7<br/>vite build"]
        WasmPack["wasm-pack<br/>Rust → WASM"]
        Emscripten["Emscripten 4.0.13<br/>C++ → WASM"]
        UV["uv package manager<br/>Python build"]
        VitePluginDTS["vite-plugin-dts<br/>.d.ts generation"]
    end
    
    subgraph Scripts["Build Scripts"]
        BuildSh["./scripts/build.sh<br/>Master build script"]
        BuildWasmSh["./scripts/build_wasm.sh<br/>WASM compilation"]
    end
    
    subgraph Outputs["Build Artifacts"]
        JSBundles["JavaScript Bundles<br/>packages/*/dist/"]
        WASMModules["WASM Modules<br/>density.wasm<br/>umap.wasm"]
        PyWheel["Python Wheel<br/>packages/backend/dist/*.whl"]
        TypeDefs["Type Definitions<br/>*.d.ts files"]
        DocsStatic["Documentation Site<br/>packages/docs/.vitepress/dist/"]
    end
    
    TS --> Vite
    Rust --> WasmPack
    CPP --> Emscripten
    Python --> UV
    WGSL --> Vite
    
    Vite --> JSBundles
    Vite --> TypeDefs
    VitePluginDTS --> TypeDefs
    WasmPack --> WASMModules
    Emscripten --> WASMModules
    UV --> PyWheel
    
    BuildSh --> Node
    BuildWasmSh --> WasmPack
    BuildWasmSh --> Emscripten
    
    Node --> Vite
    Node --> UV
```

**Sources:** [.github/workflows/ci.yml:40-73](), [package.json:16-21]()

### Workspace Organization

The repository uses npm workspaces to manage interdependent packages:

| Workspace Package | Build Tool | Output Location | Purpose |
|------------------|------------|-----------------|---------|
| `@embedding-atlas/utils` | Vite | `packages/utils/dist/` | Shared utilities |
| `@embedding-atlas/component` | Vite | `packages/component/dist/` | Core UI components |
| `@embedding-atlas/viewer` | Vite | `packages/viewer/dist/` | Application & charts |
| `@embedding-atlas/table` | Vite | `packages/table/dist/` | Table component |
| `@embedding-atlas/umap-wasm` | Emscripten | `packages/umap-wasm/umap.wasm` | UMAP projection (C++) |
| `@embedding-atlas/density-clustering` | wasm-pack | `packages/density-clustering/density.wasm` | Clustering (Rust) |
| `@embedding-atlas/embedding-atlas` | Vite | `packages/embedding-atlas/dist/` | Main npm package |
| `@embedding-atlas/backend` | uv | `packages/backend/dist/*.whl` | Python package |
| `@embedding-atlas/docs` | VitePress | `packages/docs/.vitepress/dist/` | Documentation |

**Sources:** [package-lock.json:6-19](), [package.json:4-15]()

---

## GitHub Actions CI/CD Pipeline

### Workflow Configuration

```mermaid
graph TB
    subgraph Triggers["Workflow Triggers"]
        PushMain["push to main<br/>branches: [main]"]
        PullRequest["pull_request<br/>branches: [main]"]
        Release["release<br/>types: [published]"]
        Manual["workflow_dispatch<br/>input: publish_pages"]
    end
    
    subgraph Jobs["CI Jobs"]
        Build["build job<br/>ubuntu-latest"]
        TestPython["test-python job<br/>matrix: [3.11, 3.12, 3.13]"]
    end
    
    subgraph Publish["Publishing Jobs<br/>(release only)"]
        PublishPyPI["publish-pypi<br/>environment: pypi"]
        PublishNPM["publish-npmjs<br/>environment: npmjs"]
        PublishPages["publish-pages<br/>environment: github-pages"]
    end
    
    PushMain --> Build
    PullRequest --> Build
    Release --> Build
    Manual --> Build
    
    Build --> TestPython
    Build --> PublishPyPI
    Build --> PublishNPM
    Build --> PublishPages
    
    Release -.triggers.-> PublishPyPI
    Release -.triggers.-> PublishNPM
    Release -.triggers.-> PublishPages
```

**Sources:** [.github/workflows/ci.yml:6-22](), [.github/workflows/ci.yml:23-204]()

### Build Job Steps

The main `build` job executes the following pipeline:

```mermaid
graph TD
    Checkout["actions/checkout@v6<br/>Checkout repository"]
    SetupNode["actions/setup-node@v6<br/>Node.js 24"]
    SetupPython["actions/setup-python@v6<br/>Python 3.11"]
    SetupEmsdk["setup-emsdk@v14<br/>Emscripten 4.0.13"]
    SetupRust["rustup target add wasm32-unknown-unknown<br/>cargo install wasm-bindgen-cli 0.2.100"]
    SetupUV["astral-sh/setup-uv@v5<br/>uv package manager"]
    
    InstallDeps["npm ci<br/>uv sync --frozen"]
    
    CacheCheck["actions/cache@v5<br/>Check demo data cache<br/>key: generate_demo_data.py hash"]
    GenDemo["uv run python generate_demo_data.py<br/>Generate demo data (if cache miss)"]
    
    BuildWASM["./scripts/build_wasm.sh<br/>Build WASM modules"]
    BuildPackages["npm run build<br/>Build all packages"]
    
    TypeCheck["npm run check<br/>svelte-check on packages"]
    Tests["npm run test<br/>JS and Python tests"]
    FormatCheck["npm run check-format<br/>prettier and ruff"]
    
    UploadNode["actions/upload-artifact@v6<br/>Upload node-dist<br/>path: packages/embedding-atlas/"]
    UploadPython["actions/upload-artifact@v6<br/>Upload python-dist<br/>path: packages/backend/dist/"]
    UploadDocs["actions/upload-pages-artifact@v4<br/>path: packages/docs/.vitepress/dist/"]
    
    Checkout --> SetupNode
    SetupNode --> SetupPython
    SetupPython --> SetupEmsdk
    SetupEmsdk --> SetupRust
    SetupRust --> SetupUV
    SetupUV --> InstallDeps
    
    InstallDeps --> CacheCheck
    CacheCheck --> GenDemo
    GenDemo --> BuildWASM
    BuildWASM --> BuildPackages
    
    BuildPackages --> TypeCheck
    TypeCheck --> Tests
    Tests --> FormatCheck
    
    FormatCheck --> UploadNode
    FormatCheck --> UploadPython
    FormatCheck --> UploadDocs
```

**Sources:** [.github/workflows/ci.yml:26-99]()

### Python Test Matrix

The `test-python` job validates Python package compatibility across multiple versions:

```mermaid
graph LR
    Download["actions/download-artifact@v7<br/>Download python-dist wheel"]
    
    subgraph Matrix["Strategy Matrix"]
        Py311["Python 3.11"]
        Py312["Python 3.12"]
        Py313["Python 3.13"]
    end
    
    Install["pip install dist/*.whl"]
    
    subgraph Tests["Test Commands"]
        CLI["embedding-atlas --help"]
        Import["import embedding_atlas"]
        Projection["from embedding_atlas.projection import ..."]
        Widget["from embedding_atlas.widget import EmbeddingAtlasWidget"]
        Streamlit["from embedding_atlas.streamlit import embedding_atlas"]
    end
    
    Download --> Matrix
    Matrix --> Install
    Install --> Tests
```

**Sources:** [.github/workflows/ci.yml:101-134]()

---

## Build Process Details

### JavaScript and TypeScript Build

The primary build tool for frontend packages is **Vite** with the `vite-plugin-dts` plugin for TypeScript declaration generation.

**Main Build Configuration:**

- Entry point: [packages/embedding-atlas/package.json:35-36]()
- Build command: `vite build`
- Output directory: `packages/embedding-atlas/dist/`
- Type definitions generated via `vite-plugin-dts`

**Package Exports:**

```javascript
{
  ".": {
    "types": "./dist/index.d.ts",
    "default": "./dist/index.js"
  },
  "./react": {
    "types": "./dist/react.d.ts",
    "default": "./dist/react.js"
  },
  "./svelte": {
    "types": "./svelte/index.d.ts",
    "svelte": "./svelte/index.js",
    "default": "./svelte/index.js"
  }
}
```

**Sources:** [packages/embedding-atlas/package.json:45-59](), [packages/embedding-atlas/package.json:34-39]()

### WebAssembly Compilation

#### Rust → WASM (Density Clustering)

The `density-clustering` package compiles Rust to WebAssembly using `wasm-pack`:

- **Build script:** `./scripts/build_wasm.sh`
- **Target:** `wasm32-unknown-unknown`
- **Tool version:** `wasm-bindgen-cli` 0.2.100
- **Output:** `packages/density-clustering/density.wasm`

#### C++ → WASM (UMAP)

The `umap-wasm` package compiles C++ (via `umappp` library) using Emscripten:

- **Emscripten version:** 4.0.13
- **Build script:** `./scripts/build_wasm.sh`
- **Output:** `packages/umap-wasm/umap.wasm`

**Note:** WASM modules are pre-built and committed to the repository to simplify the development experience. They are only rebuilt during CI or when explicitly requested.

**Sources:** [.github/workflows/ci.yml:40-48](), [.github/workflows/ci.yml:69-70]()

### Python Package Build

The Python backend package uses **uv** as the package manager and build tool:

- **Package manager:** `uv` (setup via `astral-sh/setup-uv@v5`)
- **Installation:** `uv sync --frozen` (from `packages/backend`)
- **Build output:** `packages/backend/dist/*.whl`
- **Entry point:** `embedding-atlas` CLI command

**Sources:** [.github/workflows/ci.yml:50-57](), [.github/workflows/ci.yml:72-73]()

### Demo Data Generation

The CI pipeline generates demonstration data used in documentation:

```mermaid
graph LR
    CacheKey["Cache Key<br/>hash(generate_demo_data.py)"]
    CheckCache["actions/cache@v5<br/>Check packages/docs/demo-data/"]
    
    subgraph Generation["Demo Data Generation"]
        Script["generate_demo_data.py"]
        SentenceT["SentenceTransformers<br/>Embedding generation"]
        UMAP["UMAP Python<br/>Projection computation"]
    end
    
    Output["packages/docs/demo-data/<br/>Cached for future runs"]
    
    CacheKey --> CheckCache
    CheckCache -->|cache miss| Script
    Script --> SentenceT
    SentenceT --> UMAP
    UMAP --> Output
    Output --> CheckCache
```

The demo data generation runs only when `generate_demo_data.py` changes, using GitHub Actions cache for efficiency.

**Sources:** [.github/workflows/ci.yml:59-67]()

---

## Publishing and Distribution

### npm Publishing (`publish-npmjs` job)

```mermaid
graph TD
    Trigger["Release event<br/>github.event_name == 'release'"]
    Download["Download node-dist artifact<br/>packages/embedding-atlas/"]
    Setup["actions/setup-node@v6<br/>registry: npmjs.org"]
    Publish["npm publish --provenance --access public<br/>AUTH_TOKEN: secrets.NPM_TOKEN"]
    
    Trigger --> Download
    Download --> Setup
    Setup --> Publish
```

**Configuration:**
- **Environment:** `npmjs`
- **Provenance:** Enabled (supply chain security)
- **Access:** Public
- **Package name:** `embedding-atlas`
- **URL:** https://npmjs.com/package/embedding-atlas

**Sources:** [.github/workflows/ci.yml:159-186]()

### PyPI Publishing (`publish-pypi` job)

```mermaid
graph TD
    Trigger["Release event"]
    Download["Download python-dist artifact<br/>packages/backend/dist/*.whl"]
    Publish["pypa/gh-action-pypi-publish@release/v1<br/>Trusted publisher (OIDC)"]
    
    Trigger --> Download
    Download --> Publish
```

**Configuration:**
- **Environment:** `pypi`
- **Authentication:** Trusted Publisher (OIDC, id-token: write)
- **Package name:** `embedding-atlas`
- **URL:** https://pypi.org/p/embedding-atlas

**Sources:** [.github/workflows/ci.yml:135-158]()

### GitHub Pages Deployment (`publish-pages` job)

```mermaid
graph TD
    Trigger["Release event OR<br/>workflow_dispatch with publish_pages=true"]
    Download["Download pages artifact<br/>packages/docs/.vitepress/dist/"]
    Deploy["actions/deploy-pages@v4<br/>Deploy to GitHub Pages"]
    Output["https://apple.github.io/embedding-atlas"]
    
    Trigger --> Download
    Download --> Deploy
    Deploy --> Output
```

**Configuration:**
- **Environment:** `github-pages`
- **Permissions:** `pages: write`, `id-token: write`
- **Artifact:** VitePress-generated static site

**Sources:** [.github/workflows/ci.yml:187-204]()

---

## Testing and Quality Assurance

### Type Checking

Type checking runs across all TypeScript packages using `svelte-check`:

```bash
npm run check
```

This executes `svelte-check` in the following packages:
- `@embedding-atlas/component`
- `@embedding-atlas/table`
- `@embedding-atlas/viewer`
- `@embedding-atlas/embedding-atlas`
- `@embedding-atlas/examples`
- `@embedding-atlas/backend` (for TypeScript widget code)

**Sources:** [.github/workflows/ci.yml:75-76](), [package.json:19]()

### Format Checking

Code formatting validation uses **Prettier** for JavaScript/TypeScript and **Ruff** for Python:

```bash
npm run check-format
# Expands to:
# prettier -c .
# uvx ruff check
# uvx ruff format --check --exclude '*.ipynb'
```

**Sources:** [.github/workflows/ci.yml:81-82](), [package.json:20]()

### Test Execution

JavaScript/WASM tests run via:

```bash
npm run test
# Runs tests in:
# - @embedding-atlas/density-clustering
# - @embedding-atlas/umap-wasm
# - @embedding-atlas/utils
```

Python integration tests verify package installation and module imports across Python 3.11, 3.12, and 3.13.

**Sources:** [.github/workflows/ci.yml:78-79](), [package.json:18](), [.github/workflows/ci.yml:101-134]()

---

## Artifact Flow

The following diagram shows how build artifacts move through the CI/CD pipeline:

```mermaid
graph TB
    subgraph BuildJob["build Job"]
        BuildSteps["Build all packages"]
        NodeArtifact["Upload node-dist<br/>packages/embedding-atlas/"]
        PythonArtifact["Upload python-dist<br/>packages/backend/dist/"]
        DocsArtifact["Upload pages artifact<br/>packages/docs/.vitepress/dist/"]
    end
    
    BuildSteps --> NodeArtifact
    BuildSteps --> PythonArtifact
    BuildSteps --> DocsArtifact
    
    subgraph TestJob["test-python Job"]
        DownloadWheel["Download python-dist"]
        TestMatrix["Test on Python 3.11, 3.12, 3.13"]
    end
    
    PythonArtifact --> DownloadWheel
    DownloadWheel --> TestMatrix
    
    subgraph PublishJobs["Publishing Jobs (release only)"]
        DownloadNode["Download node-dist"]
        DownloadPython["Download python-dist"]
        DownloadDocs["Download pages artifact"]
        
        PublishNPM["Publish to npmjs.org"]
        PublishPyPI["Publish to pypi.org"]
        DeployPages["Deploy to GitHub Pages"]
    end
    
    NodeArtifact -.-> DownloadNode
    PythonArtifact -.-> DownloadPython
    DocsArtifact -.-> DownloadDocs
    
    DownloadNode --> PublishNPM
    DownloadPython --> PublishPyPI
    DownloadDocs --> DeployPages
```

**Sources:** [.github/workflows/ci.yml:84-99](), [.github/workflows/ci.yml:113-120](), [.github/workflows/ci.yml:148-186]()

---

# Page: Development Setup

# Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [packages/backend/embedding_atlas/__init__.py](packages/backend/embedding_atlas/__init__.py)
- [packages/backend/embedding_atlas/version.py](packages/backend/embedding_atlas/version.py)
- [packages/backend/pyproject.toml](packages/backend/pyproject.toml)
- [packages/backend/start.sh](packages/backend/start.sh)
- [packages/backend/uv.lock](packages/backend/uv.lock)
- [packages/embedding-atlas/package.json](packages/embedding-atlas/package.json)
- [packages/viewer/src/assets/icons.ts](packages/viewer/src/assets/icons.ts)
- [packages/viewer/src/constants.ts](packages/viewer/src/constants.ts)

</details>



This page provides instructions for setting up a local development environment for Embedding Atlas. It covers installation of required dependencies (Node.js, Python, Rust, Emscripten), workspace setup, and common development workflows. For information about the automated CI/CD pipeline, see [Build System and CI/CD](#5.1). For documentation-specific setup, see [Documentation System](#5.3).

## Prerequisites

Embedding Atlas uses a multi-language build system requiring several toolchains. The following diagram shows the dependencies between these toolchains and the packages they build:

```mermaid
graph TB
    subgraph "Required Toolchains"
        NodeJS["Node.js 24.x<br/>JavaScript/TypeScript"]
        Python["Python 3.11+<br/>Backend & ML"]
        Rust["Rust + wasm32-unknown-unknown<br/>Density clustering"]
        Emscripten["Emscripten 4.0.13<br/>C++ UMAP"]
        UV["uv<br/>Python package manager"]
        WasmBindgen["wasm-bindgen-cli 0.2.100<br/>Rust → JS bindings"]
    end
    
    subgraph "Build Outputs"
        JSPackages["JavaScript Packages<br/>@embedding-atlas/component<br/>@embedding-atlas/viewer<br/>@embedding-atlas/table<br/>embedding-atlas"]
        PyPackage["Python Package<br/>embedding-atlas"]
        UMAPWasm["@embedding-atlas/umap-wasm<br/>umap.wasm"]
        DensityWasm["@embedding-atlas/density-clustering<br/>density.wasm"]
    end
    
    NodeJS --> JSPackages
    Python --> PyPackage
    UV --> PyPackage
    Rust --> DensityWasm
    WasmBindgen --> DensityWasm
    Emscripten --> UMAPWasm
    NodeJS --> UMAPWasm
    NodeJS --> DensityWasm
```

**Sources:** [.github/workflows/ci.yml:30-51](), [package.json:1-29](), [packages/backend/pyproject.toml:1-62]()

### Required Software Versions

| Software | Minimum Version | Notes |
|----------|----------------|-------|
| Node.js | 24.x | Used in CI; earlier versions may work |
| Python | 3.11 | Required minimum; tested through 3.13 |
| Rust | Latest stable | For WebAssembly target |
| Emscripten | 4.0.13 | Specific version required for C++ UMAP |
| uv | Latest | Python package manager |
| wasm-bindgen-cli | 0.2.100 | Must match Rust dependencies |

**Sources:** [.github/workflows/ci.yml:30-51]()

## Installing Dependencies

### Node.js and npm

Install Node.js 24.x from [nodejs.org](https://nodejs.org) or use a version manager like `nvm`:

```bash
# Using nvm
nvm install 24
nvm use 24
```

Verify installation:

```bash
node --version  # Should output v24.x.x
npm --version
```

**Sources:** [.github/workflows/ci.yml:30-33]()

### Python and uv

Install Python 3.11 or later from [python.org](https://python.org) or using your system package manager.

Install the `uv` package manager:

```bash
# macOS/Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# Windows
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"

# Using pip
pip install uv
```

Verify installation:

```bash
python --version  # Should be 3.11+
uv --version
```

**Sources:** [.github/workflows/ci.yml:35-38](), [.github/workflows/ci.yml:50-51]()

### Rust and WebAssembly Toolchain

Install Rust from [rustup.rs](https://rustup.rs):

```bash
curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh
```

Add the WebAssembly target and install `wasm-bindgen-cli`:

```bash
rustup target add wasm32-unknown-unknown
cargo install -f wasm-bindgen-cli --version 0.2.100
```

Verify installation:

```bash
rustc --version
cargo --version
wasm-bindgen --version  # Should be 0.2.100
```

**Sources:** [.github/workflows/ci.yml:45-48]()

### Emscripten

Emscripten 4.0.13 is required for building the UMAP C++ WASM module. Install using `emsdk`:

```bash
# Clone emsdk repository
git clone https://github.com/emscripten-core/emsdk.git
cd emsdk

# Install and activate version 4.0.13
./emsdk install 4.0.13
./emsdk activate 4.0.13

# Set environment variables (add to shell profile)
source ./emsdk_env.sh
```

Verify installation:

```bash
emcc --version  # Should show 4.0.13
```

**Sources:** [.github/workflows/ci.yml:40-43]()

## Initial Setup

### Workspace Structure

The repository uses npm workspaces to manage multiple packages. Understanding the workspace layout is essential for development:

```mermaid
graph TB
    Root["Root Workspace<br/>package.json"]
    
    subgraph "Frontend Packages"
        Utils["@embedding-atlas/utils<br/>packages/utils"]
        Component["@embedding-atlas/component<br/>packages/component"]
        Viewer["@embedding-atlas/viewer<br/>packages/viewer"]
        Table["@embedding-atlas/table<br/>packages/table"]
        Atlas["embedding-atlas<br/>packages/embedding-atlas"]
    end
    
    subgraph "WASM Packages"
        UMAP["@embedding-atlas/umap-wasm<br/>packages/umap-wasm"]
        Density["@embedding-atlas/density-clustering<br/>packages/density-clustering"]
    end
    
    subgraph "Backend & Docs"
        Backend["@embedding-atlas/backend<br/>packages/backend<br/>Python package"]
        Examples["@embedding-atlas/examples<br/>packages/examples"]
        Docs["@embedding-atlas/docs<br/>packages/docs"]
    end
    
    Root --> Utils
    Root --> Component
    Root --> Viewer
    Root --> Table
    Root --> Atlas
    Root --> UMAP
    Root --> Density
    Root --> Backend
    Root --> Examples
    Root --> Docs
    
    Component --> Utils
    Viewer --> Component
    Atlas --> Viewer
    Atlas --> Component
    Atlas --> Table
    Atlas --> UMAP
    Atlas --> Density
```

**Sources:** [package.json:4-14](), [package-lock.json:6-18]()

### Clone Repository and Install Dependencies

Clone the repository and install all workspace dependencies:

```bash
# Clone repository
git clone https://github.com/apple/embedding-atlas.git
cd embedding-atlas

# Install JavaScript dependencies for all workspaces
npm ci

# Install Python dependencies
cd packages/backend
uv sync --frozen
cd ../..
```

The `npm ci` command installs all dependencies for all workspace packages defined in [package-lock.json](). The `uv sync --frozen` command installs Python dependencies defined in [packages/backend/uv.lock]().

**Sources:** [.github/workflows/ci.yml:53-57](), [package.json:4-14]()

## Building the Project

The build process consists of three main stages: WASM module compilation, JavaScript package bundling, and Python package assembly. The following diagram illustrates the build pipeline:

```mermaid
graph LR
    subgraph "Stage 1: WASM Modules"
        RustSrc["Rust source<br/>packages/density-clustering/src"]
        CppSrc["C++ source<br/>packages/umap-wasm/src"]
        
        RustBuild["wasm-pack build"]
        CppBuild["emcc + emscripten"]
        
        DensityOut["density.wasm<br/>packages/density-clustering/dist"]
        UMAPOut["umap.wasm<br/>packages/umap-wasm/dist"]
    end
    
    subgraph "Stage 2: JavaScript Packages"
        TsSrc["TypeScript sources<br/>packages/*/src"]
        ViteBuild["vite build"]
        JSDist["JavaScript bundles<br/>packages/*/dist"]
    end
    
    subgraph "Stage 3: Python Package"
        PySrc["Python source<br/>packages/backend/embedding_atlas"]
        StaticCopy["Copy static files<br/>from viewer/dist"]
        PyDist["Python wheel<br/>packages/backend/dist"]
    end
    
    RustSrc --> RustBuild
    RustBuild --> DensityOut
    
    CppSrc --> CppBuild
    CppBuild --> UMAPOut
    
    TsSrc --> ViteBuild
    DensityOut --> ViteBuild
    UMAPOut --> ViteBuild
    ViteBuild --> JSDist
    
    PySrc --> StaticCopy
    JSDist --> StaticCopy
    StaticCopy --> PyDist
```

**Sources:** [.github/workflows/ci.yml:69-73]()

### Build WASM Modules

WASM modules must be built before JavaScript packages. The `scripts/build_wasm.sh` script compiles both the Rust density clustering module and the C++ UMAP module:

```bash
./scripts/build_wasm.sh
```

This script:
1. Builds `@embedding-atlas/density-clustering` using `wasm-pack`
2. Builds `@embedding-atlas/umap-wasm` using Emscripten
3. Outputs WASM binaries to `packages/density-clustering/dist` and `packages/umap-wasm/dist`

**Note:** WASM modules are pre-built and committed to the repository for convenience. You only need to rebuild them if modifying the Rust or C++ source code.

**Sources:** [.github/workflows/ci.yml:69-70]()

### Build JavaScript and Python Packages

After WASM modules are available, build all JavaScript and Python packages:

```bash
npm run build
```

This command (defined in [package.json:17]()) executes `./scripts/build.sh`, which:
1. Builds JavaScript packages in dependency order using Vite
2. Copies built frontend assets to `packages/backend/embedding_atlas/static`
3. Builds the Python wheel using `hatchling`
4. Outputs the Python package to `packages/backend/dist`

The build artifacts include:
- JavaScript bundles in `packages/*/dist/` directories
- Python wheel in `packages/backend/dist/embedding_atlas-*.whl`

**Sources:** [.github/workflows/ci.yml:72-73](), [package.json:17]()

## Development Workflows

### Running Type Checks

Type checking ensures TypeScript code correctness across all packages:

```bash
npm run check
```

This runs `svelte-check` on packages that contain TypeScript code: `@embedding-atlas/component`, `@embedding-atlas/table`, `@embedding-atlas/viewer`, `@embedding-atlas/embedding-atlas`, `@embedding-atlas/examples`, and `@embedding-atlas/backend`.

**Sources:** [.github/workflows/ci.yml:75-76](), [package.json:19]()

### Running Tests

Execute the test suite for WASM packages:

```bash
npm run test
```

This runs tests for `@embedding-atlas/density-clustering`, `@embedding-atlas/umap-wasm`, and `@embedding-atlas/utils`.

For Python package testing, see the test matrix setup in [.github/workflows/ci.yml:101-134]() which tests against Python 3.11, 3.12, and 3.13.

**Sources:** [.github/workflows/ci.yml:78-79](), [package.json:18]()

### Code Formatting

Check code formatting without making changes:

```bash
npm run check-format
```

This runs:
1. `prettier -c .` for JavaScript/TypeScript/Svelte files
2. `uvx ruff check` for Python linting
3. `uvx ruff format --check` for Python formatting

To automatically fix formatting issues, use:

```bash
# Format JavaScript/TypeScript/Svelte
npx prettier -w .

# Format Python
uvx ruff check --fix
uvx ruff format
```

**Sources:** [.github/workflows/ci.yml:81-82](), [package.json:20]()

## Common Development Tasks

### Working on Frontend Components

When modifying frontend components in `packages/component`, `packages/viewer`, or `packages/table`:

1. **Development Server:** Run a development server with hot reload:
   ```bash
   cd packages/viewer
   npm run dev
   ```

2. **Build Package:** Rebuild the specific package:
   ```bash
   cd packages/component
   npm run build
   ```

3. **Type Check:** Verify TypeScript types:
   ```bash
   npm run check
   ```

Component dependencies follow this hierarchy: `component` → `viewer` → `embedding-atlas`. Changes to `component` require rebuilding downstream packages.

**Sources:** [packages/embedding-atlas/package.json:34-39]()

### Working on Python Backend

When modifying Python code in `packages/backend/embedding_atlas`:

1. **Install in Development Mode:** Use uv to install with development dependencies:
   ```bash
   cd packages/backend
   uv sync
   ```

2. **Run CLI Locally:** Test the command-line tool:
   ```bash
   uv run embedding-atlas --help
   ```

3. **Test Python Imports:** Verify module imports:
   ```bash
   uv run python -c "import embedding_atlas"
   uv run python -c "from embedding_atlas.projection import compute_text_projection"
   ```

4. **Build Wheel:** Create a distributable wheel:
   ```bash
   uv build
   ```

**Sources:** [.github/workflows/ci.yml:122-133](), [packages/backend/pyproject.toml:34-35]()

### Working on WASM Modules

#### Density Clustering (Rust)

When modifying `packages/density-clustering/src`:

1. **Build Module:**
   ```bash
   cd packages/density-clustering
   wasm-pack build --target web
   ```

2. **Run Tests:**
   ```bash
   npm test
   ```

3. **Update Bindings:** If Rust API changes, update TypeScript bindings in the package.

#### UMAP (C++)

When modifying `packages/umap-wasm/src`:

1. **Ensure Emscripten is Active:**
   ```bash
   source /path/to/emsdk/emsdk_env.sh
   ```

2. **Build Module:**
   ```bash
   cd packages/umap-wasm
   npm run build:wasm
   ```

3. **Run Tests:**
   ```bash
   npm test
   ```

**Sources:** Script execution implied by [.github/workflows/ci.yml:69-70]()

### Generating Demo Data

Demo data is used for documentation and examples. It is cached in CI to avoid regenerating on every build:

```bash
cd packages/docs
uv run --project ../backend python generate_demo_data.py
```

This script:
1. Uses `sentence-transformers` to generate embeddings
2. Computes UMAP projections
3. Saves data to `packages/docs/demo-data/`

The generated data is cached in CI using the hash of `generate_demo_data.py` as the cache key.

**Sources:** [.github/workflows/ci.yml:59-67]()

## Environment Variables

The following environment variables may be useful during development:

| Variable | Purpose | Default |
|----------|---------|---------|
| `NODE_ENV` | Node.js environment mode | `development` |
| `VITE_*` | Vite configuration overrides | - |
| `UV_SYSTEM_PYTHON` | Use system Python with uv | `0` |

**Sources:** Implied by build system usage

## Troubleshooting

### Common Issues

**WASM build failures:**
- Verify Emscripten version: `emcc --version` should show 4.0.13
- Verify wasm-bindgen version: `wasm-bindgen --version` should show 0.2.100
- Ensure `wasm32-unknown-unknown` target is installed: `rustup target list --installed`

**Python dependency conflicts:**
- Clear uv cache: `uv cache clean`
- Resync dependencies: `cd packages/backend && uv sync`

**npm workspace issues:**
- Clean node_modules: `rm -rf node_modules packages/*/node_modules`
- Reinstall: `npm ci`

**Build artifact location issues:**
- JavaScript bundles: `packages/*/dist/`
- Python wheel: `packages/backend/dist/`
- WASM modules: `packages/density-clustering/dist/` and `packages/umap-wasm/dist/`

**Sources:** Common development experience patterns

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/docs/.gitignore](packages/docs/.gitignore)
- [packages/docs/.vitepress/config.mts](packages/docs/.vitepress/config.mts)
- [packages/docs/generate_assets.sh](packages/docs/generate_assets.sh)
- [packages/docs/generate_demo_data.py](packages/docs/generate_demo_data.py)
- [packages/docs/public/social.png](packages/docs/public/social.png)
- [packages/docs/widget.md](packages/docs/widget.md)

</details>



## Purpose and Scope

The Documentation System manages the creation, build, and deployment of the embedding-atlas documentation website using VitePress. This system handles site configuration, demo data generation, asset processing, navigation structure, and the complete build pipeline that produces the static documentation site deployed to GitHub Pages.

The system includes two critical components: the VitePress-based documentation site and the demo data generation pipeline that creates interactive examples showcasing embedding visualization capabilities.

## Demo Data Generation Pipeline

The documentation system includes a demo data generation pipeline that creates interactive examples for the documentation site. The `generate_demo_data.py` script processes real-world datasets to demonstrate embedding visualization capabilities.

**Demo Data Generation Architecture**

```mermaid
graph TB
    main["main()<br/>CLI entry point"]
    
    subgraph "Data Source"
        load_dataset["load_dataset()<br/>spawn99/wine-reviews"]
        to_pandas["ds.to_pandas()"]
        columns["columns list<br/>line 49-58"]
    end
    
    subgraph "Embedding Pipeline"
        add_embedding_projection["add_embedding_projection()<br/>line 15"]
        SentenceTransformer["SentenceTransformer()<br/>all-MiniLM-L6-v2"]
        encode["transformer.encode()<br/>show_progress_bar=True"]
        nearest_neighbors["nearest_neighbors()<br/>n_neighbors=15, metric=cosine"]
        UMAP_fit_transform["UMAP().fit_transform()<br/>precomputed_knn"]
    end
    
    subgraph "Data Optimization"
        duckdb_connect["duckdb.connect()"]
        lindel_install["INSTALL lindel FROM community"]
        lindel_load["LOAD lindel"]
        hilbert_encode["hilbert_encode()<br/>ORDER BY clause"]
        copy_to_parquet["COPY TO dataset.parquet"]
    end
    
    subgraph "Output"
        dataset_parquet["demo-data/dataset.parquet"]
        metadata_json["demo-data/metadata.json<br/>props, database config"]
    end
    
    main --> load_dataset
    load_dataset --> to_pandas
    to_pandas --> columns
    columns --> add_embedding_projection
    add_embedding_projection --> SentenceTransformer
    SentenceTransformer --> encode
    encode --> nearest_neighbors
    encode --> UMAP_fit_transform
    nearest_neighbors --> UMAP_fit_transform
    UMAP_fit_transform --> duckdb_connect
    duckdb_connect --> lindel_install
    lindel_install --> lindel_load
    lindel_load --> hilbert_encode
    hilbert_encode --> copy_to_parquet
    copy_to_parquet --> dataset_parquet
    main --> metadata_json
```

### Dataset Processing Workflow

The `generate_demo_data.py` script implements the following pipeline:

| Stage | Function/Method | Details |
|-------|----------------|---------|
| **Data Loading** | `load_dataset("spawn99/wine-reviews")` | Loads wine reviews from Hugging Face |
| **Column Selection** | Lines 49-58 | Extracts 8 columns: title, country, province, description, points, price, variety, designation |
| **Row Indexing** | `df["__row_index__"] = range(len(df))` | Adds unique row identifiers |
| **Embedding Generation** | `add_embedding_projection()` | Calls SentenceTransformer with `all-MiniLM-L6-v2` model |
| **k-NN Computation** | `nearest_neighbors()` | Computes 15 neighbors with cosine metric |
| **UMAP Projection** | `UMAP().fit_transform()` | Reduces to 2D with precomputed k-NN |
| **Spatial Sorting** | `hilbert_encode([projection_x, projection_y])` | Orders data by Hilbert curve |
| **Export** | `COPY TO ... (FORMAT PARQUET)` | Writes sorted data to Parquet file |

The `add_embedding_projection()` function at [packages/docs/generate_demo_data.py:15-38]() encapsulates the embedding and projection logic. It adds three columns to the DataFrame:
- `projection_x` and `projection_y`: 2D coordinates from UMAP
- `neighbors`: JSON objects containing neighbor IDs and distances

### DuckDB Spatial Optimization

The script uses DuckDB with the `lindel` community extension for Hilbert curve encoding. The SQL query at [packages/docs/generate_demo_data.py:76-85]() performs spatial sorting:

```sql
ORDER BY hilbert_encode([projection_x, projection_y]::FLOAT[2])
```

This optimization ensures that spatially adjacent points in the 2D projection are stored contiguously in the Parquet file, improving query performance for viewport-based rendering.

### Metadata Configuration

The `metadata.json` file at [packages/docs/generate_demo_data.py:87-101]() specifies:
- **Column mappings**: Maps DataFrame columns to EmbeddingAtlas properties
- **Database configuration**: Specifies `"type": "wasm"` with `"load": True`
- **Static mode**: Sets `"isStatic": True` for client-side data loading

Sources: [packages/docs/generate_demo_data.py:1-106]()

## VitePress Configuration Architecture

The documentation site is built on VitePress, with core configuration in `.vitepress/config.mts`. This configuration manages site metadata, theme settings, navigation structure, markdown processing, and API documentation extraction.

**VitePress Configuration Structure**

```mermaid
graph TB
    defineConfig["defineConfig()<br/>line 6"]
    
    subgraph "Site Configuration"
        base["base: EMBEDDING_ATLAS_BASE<br/>default /embedding-atlas/"]
        title["title: Embedding Atlas"]
        description["description: Interactive visualizations..."]
        head["head[]<br/>favicon, og:image, twitter:image"]
    end
    
    subgraph "Theme Configuration"
        themeConfig["themeConfig object"]
        logo_obj["logo: light/dark SVG paths"]
        search_obj["search.provider: local"]
        nav_array["nav[]: Home, Docs, Demo"]
        sidebar_array["sidebar[]: Overview, Use, Component, Development"]
        socialLinks["socialLinks[]: GitHub"]
        footer_obj["footer.copyright: MIT license"]
    end
    
    subgraph "Markdown Processing"
        markdown_config["markdown.config()"]
        docComment["docComment plugin<br/>imported from doc_comment.mjs"]
        indexDts["indexDts path<br/>../embedding-atlas/dist/index.d.ts"]
    end
    
    subgraph "Vite Configuration"
        vite_obj["vite object"]
        clearScreen["clearScreen: false"]
    end
    
    defineConfig --> base
    defineConfig --> title
    defineConfig --> description
    defineConfig --> head
    defineConfig --> themeConfig
    defineConfig --> markdown_config
    defineConfig --> vite_obj
    
    themeConfig --> logo_obj
    themeConfig --> search_obj
    themeConfig --> nav_array
    themeConfig --> sidebar_array
    themeConfig --> socialLinks
    themeConfig --> footer_obj
    
    markdown_config --> docComment
    docComment --> indexDts
    
    vite_obj --> clearScreen
```

### Core Configuration Options

| Configuration | Location | Purpose |
|--------------|----------|---------|
| `base` | Line 7 | GitHub Pages base path, defaults to `/embedding-atlas/` |
| `title` | Line 8 | Site title shown in browser tab |
| `description` | Lines 9-10 | Meta description for SEO |
| `head` | Lines 11-16 | Favicon variants for light/dark mode, social preview images |
| `themeConfig.logo` | Lines 19-22 | Logo shown in navbar, responsive to color scheme |
| `themeConfig.search` | Lines 23-25 | Local search provider configuration |
| `themeConfig.nav` | Lines 26-30 | Top navigation bar items |
| `themeConfig.sidebar` | Lines 31-55 | Left sidebar navigation tree |
| `markdown.config` | Lines 64-68 | Markdown processing plugins |

### API Documentation Extraction

The configuration includes a custom markdown plugin at [packages/docs/.vitepress/config.mts:3]() and [packages/docs/.vitepress/config.mts:66]():

```typescript
import docComment from "./doc_comment.mjs";

markdown: {
  config: (md) => {
    md.use(docComment, { indexDts: "../embedding-atlas/dist/index.d.ts" });
  },
}
```

This `docComment` plugin enables extraction of API documentation from TypeScript declaration files. It allows documentation pages to reference TypeScript definitions using special markdown syntax, automatically rendering function signatures and JSDoc comments from the generated `.d.ts` files.

### Navigation Structure

The sidebar configuration at [packages/docs/.vitepress/config.mts:31-55]() defines a three-section hierarchy:

1. **Use Embedding Atlas**: CLI tool, Jupyter widget, Streamlit component
2. **Component Library**: Table, EmbeddingView, EmbeddingViewMosaic, EmbeddingAtlas, Algorithms
3. **Development**: Development instructions

The navigation at [packages/docs/.vitepress/config.mts:26-30]() includes a Demo link pointing to `/demo/index.html`, which loads the generated demo data through the viewer interface.

Sources: [packages/docs/.vitepress/config.mts:1-70]()

## Asset Generation and Build Pipeline

The documentation build process orchestrates demo data generation, asset copying, VitePress compilation, and deployment. The `generate_assets.sh` script coordinates viewer integration and demo setup.

**Complete Build Pipeline**

```mermaid
graph TB
    subgraph "Demo Data Pipeline"
        python_script["python generate_demo_data.py<br/>--output demo-data"]
        demo_data_dir["demo-data/<br/>dataset.parquet + metadata.json"]
    end
    
    subgraph "Asset Generation Script"
        generate_assets_sh["generate_assets.sh"]
        rm_app["rm -rf public/app"]
        cp_app["cp -r ../viewer/dist public/app"]
        sed_app["sed s/backend-viewer/file-viewer/g<br/>index.html patching"]
        conditional_demo["if [ -d demo-data ]"]
        rm_demo["rm -rf public/demo"]
        cp_demo["cp -r ../viewer/dist public/demo"]
        cp_data["cp -r demo-data public/demo/data"]
    end
    
    subgraph "VitePress Build"
        vitepress_build["vitepress build<br/>reads public/ directory"]
        vitepress_dist[".vitepress/dist/<br/>static site output"]
        gh_pages_deploy["GitHub Pages deployment"]
    end
    
    python_script --> demo_data_dir
    demo_data_dir --> generate_assets_sh
    
    generate_assets_sh --> rm_app
    rm_app --> cp_app
    cp_app --> sed_app
    
    generate_assets_sh --> conditional_demo
    conditional_demo --> rm_demo
    rm_demo --> cp_demo
    cp_demo --> cp_data
    
    sed_app --> vitepress_build
    cp_data --> vitepress_build
    vitepress_build --> vitepress_dist
    vitepress_dist --> gh_pages_deploy
```

### Asset Generation Script Operations

The `generate_assets.sh` script at [packages/docs/generate_assets.sh:1-16]() performs the following operations:

| Line | Operation | Purpose |
|------|-----------|---------|
| 6 | `rm -rf public/app` | Cleans previous app build |
| 7 | `cp -r ../viewer/dist public/app` | Copies viewer distribution to app directory |
| 8 | `sed 's/backend-viewer/file-viewer/g'` | Patches HTML to change viewer identifier |
| 11 | `if [ -d "demo-data" ]` | Checks for demo data availability |
| 12 | `rm -rf public/demo` | Cleans previous demo build |
| 13 | `cp -r ../viewer/dist public/demo` | Copies viewer for demo page |
| 14 | `cp -r demo-data public/demo/data` | Integrates generated demo data |

### Viewer Integration Strategy

The script creates two distinct viewer deployments:

1. **App Page** (`public/app`): General-purpose file viewer with modified identifier (`file-viewer` instead of `backend-viewer`)
2. **Demo Page** (`public/demo`): Demo-specific viewer pre-loaded with wine reviews dataset

The `sed` command at [packages/docs/generate_assets.sh:8]() performs an in-place string replacement on the HTML file, changing the viewer's internal identifier to distinguish between deployment modes.

### Conditional Demo Generation

The conditional block at [packages/docs/generate_assets.sh:11-15]() ensures demo pages are only created when demo data exists. This allows the documentation to build successfully even if demo data generation is skipped during development.

Sources: [packages/docs/generate_assets.sh:1-16](), [packages/docs/.gitignore:1-6]()

## Documentation Page Structure

Documentation pages use standard Markdown with VitePress extensions and custom plugins for API documentation extraction.

### API Documentation Integration

The `docComment` plugin enables inline API documentation extraction from TypeScript declaration files. For example, the widget documentation at [packages/docs/widget.md:52]() includes:

```markdown
<!-- @doc(python-docstring): embedding_atlas.widget:EmbeddingAtlasWidget.__init__ -->
```

This directive extracts the Python docstring from `EmbeddingAtlasWidget.__init__` and renders it as formatted API documentation. The plugin reads from the TypeScript declaration file specified in the VitePress config (`../embedding-atlas/dist/index.d.ts`).

### Page Template

Documentation pages follow this structure:

| Section | Purpose |
|---------|---------|
| **Title** | H1 heading with page topic |
| **Overview** | Brief introduction to functionality |
| **Installation** | Package installation instructions (if applicable) |
| **Example** | Code examples demonstrating usage |
| **Reference** | Detailed API documentation using `@doc` directives |

Sources: [packages/docs/widget.md:1-53](), [packages/docs/.vitepress/config.mts:64-68]()

## Development and Deployment Workflow

The documentation system supports both development and production workflows through distinct build configurations and deployment targets.

```mermaid
graph TB
    subgraph "Development Workflow"
        devstart["npm run dev"]
        devserver["VitePress Dev Server<br/>Hot Reload"]
        livereload["Live Preview<br/>Local Development"]
    end
    
    subgraph "Production Workflow"
        prodbuild["npm run build"]
        assetgen["Asset Generation<br/>generate_assets.sh"]
        vitebuild["VitePress Build<br/>--base /embedding-atlas/"]
        staticsite["Static Site Output<br/>dist/ directory"]
    end
    
    subgraph "Deployment Target"
        ghpages["GitHub Pages<br/>embedding-atlas.github.io"]
        basepath["Base Path<br/>/embedding-atlas/"]
    end
    
    devstart --> devserver
    devserver --> livereload
    
    prodbuild --> assetgen
    assetgen --> vitebuild
    vitebuild --> staticsite
    staticsite --> ghpages
    ghpages --> basepath
```

### Development Environment
The development workflow provides hot reloading and live preview capabilities through VitePress's development server, enabling rapid iteration on documentation content and structure.

### Production Build Process
The production build ensures all assets are properly generated and the site is configured with the correct base path for GitHub Pages deployment. This includes optimization of static assets and proper URL handling for the subdirectory deployment pattern.

Sources: [packages/docs/package.json:3-6]()

---

# Page: Testing Strategy

# Testing Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [packages/backend/embedding_atlas/__init__.py](packages/backend/embedding_atlas/__init__.py)
- [packages/embedding-atlas/package.json](packages/embedding-atlas/package.json)
- [packages/viewer/src/assets/icons.ts](packages/viewer/src/assets/icons.ts)

</details>



This document describes the testing approach, tooling, and validation processes for the Embedding Atlas codebase. The testing strategy encompasses type checking, unit tests, format validation, and cross-version compatibility testing across both JavaScript and Python packages.

For information about the build system and CI/CD pipeline configuration, see [Build System and CI/CD](#5.1). For development environment setup, see [Development Setup](#5.2).

## Overview

The Embedding Atlas project employs a multi-layered testing strategy that validates correctness across five programming languages (TypeScript, JavaScript, Rust, C++, Python) and multiple deployment targets. The testing approach prioritizes:

1. **Type Safety**: Static type checking for TypeScript and Python code
2. **Unit Testing**: Focused tests for WASM modules and utility functions
3. **Integration Testing**: Cross-package validation and installed package verification
4. **Format Compliance**: Automated code style enforcement
5. **Cross-Version Compatibility**: Python 3.11-3.13 test matrix

The test suite runs automatically on every pull request and main branch push via GitHub Actions, with additional validation during release publishing.

**Sources:** [.github/workflows/ci.yml:1-204](), [package.json:1-30]()

## Test Execution Architecture

The testing infrastructure is organized as a multi-stage pipeline that runs different validation types in parallel where possible:

```mermaid
graph TB
    subgraph "CI Pipeline"
        Build["build job<br/>(Ubuntu)"]
        TestPython["test-python job<br/>(Matrix: 3.11, 3.12, 3.13)"]
    end
    
    subgraph "Build Job Steps"
        Setup["Environment Setup<br/>Node 24, Python 3.11<br/>Rust, emsdk 4.0.13"]
        DemoData["Generate Demo Data<br/>(Cached)"]
        BuildWASM["Build WASM Modules<br/>./scripts/build_wasm.sh"]
        BuildPackages["Build JS/Python<br/>npm run build"]
        TypeCheck["Type Checking<br/>npm run check"]
        UnitTests["Unit Tests<br/>npm run test"]
        FormatCheck["Format Check<br/>npm run check-format"]
    end
    
    subgraph "Python Matrix Tests"
        DownloadWheel["Download Wheel Artifact"]
        InstallWheel["Install embedding_atlas"]
        CLITest["Test CLI: embedding-atlas --help"]
        ImportTest["Test Imports:<br/>projection, widget, streamlit"]
    end
    
    Build --> Setup
    Setup --> DemoData
    DemoData --> BuildWASM
    BuildWASM --> BuildPackages
    BuildPackages --> TypeCheck
    BuildPackages --> UnitTests
    BuildPackages --> FormatCheck
    
    Build --> TestPython
    TestPython --> DownloadWheel
    DownloadWheel --> InstallWheel
    InstallWheel --> CLITest
    InstallWheel --> ImportTest
```

**Sources:** [.github/workflows/ci.yml:24-134]()

## Type Checking System

Type checking validates static types across all TypeScript packages using `svelte-check`, which integrates the Svelte compiler's type checking with TypeScript's type system.

### Checked Packages

The type checking workflow runs on six packages in the workspace:

| Package | Type Checker | Purpose |
|---------|-------------|---------|
| `@embedding-atlas/component` | `svelte-check` | Core visualization components |
| `@embedding-atlas/table` | `svelte-check` | Table component |
| `@embedding-atlas/viewer` | `svelte-check` | Application & charts |
| `@embedding-atlas/embedding-atlas` | `svelte-check` | Main npm package |
| `@embedding-atlas/examples` | `svelte-check` | Usage examples |
| `@embedding-atlas/backend` | `svelte-check` | Widget TypeScript code |

### Execution

Type checking is invoked via the workspace-level script:

```bash
npm run check
```

This expands to:
```bash
npm run check -w @embedding-atlas/component \
              -w @embedding-atlas/table \
              -w @embedding-atlas/viewer \
              -w @embedding-atlas/embedding-atlas \
              -w @embedding-atlas/examples \
              -w @embedding-atlas/backend
```

Each package defines its own `check` script in `package.json`, typically:
```bash
svelte-check
```

**Sources:** [package.json:19](), [.github/workflows/ci.yml:75-76](), [packages/embedding-atlas/package.json:37]()

## JavaScript Unit Tests

Unit tests validate the correctness of compiled WebAssembly modules and utility functions. Testing focuses on computationally intensive components where logic errors would be critical.

### Test Coverage

```mermaid
graph LR
    subgraph "Tested Packages"
        DensityClustering["@embedding-atlas/density-clustering<br/>(Rust → WASM)"]
        UMAP["@embedding-atlas/umap-wasm<br/>(C++ → WASM)"]
        Utils["@embedding-atlas/utils<br/>(TypeScript utilities)"]
    end
    
    subgraph "Test Runners"
        Vitest["Vitest<br/>JavaScript test runner"]
    end
    
    DensityClustering --> Vitest
    UMAP --> Vitest
    Utils --> Vitest
```

### Execution

Unit tests are executed via:

```bash
npm run test
```

This expands to:
```bash
npm run test -w @embedding-atlas/density-clustering \
             -w @embedding-atlas/umap-wasm \
             -w @embedding-atlas/utils
```

The test suite runs after packages are built but before artifacts are published, ensuring WASM modules are correctly compiled and functional.

**Sources:** [package.json:18](), [.github/workflows/ci.yml:78-79]()

## Python Test Matrix

The Python testing strategy validates package installation and API availability across three Python versions to ensure broad compatibility with user environments.

### Test Matrix Configuration

```mermaid
graph TB
    subgraph "Python Versions"
        P311["Python 3.11"]
        P312["Python 3.12"]
        P313["Python 3.13"]
    end
    
    subgraph "Test Scenarios"
        Install["Install embedding_atlas<br/>from wheel"]
        CLI["CLI Validation<br/>embedding-atlas --help"]
        ProjectionImports["Projection API<br/>compute_text_projection<br/>compute_image_projection<br/>compute_vector_projection"]
        WidgetImports["Widget API<br/>EmbeddingAtlasWidget"]
        StreamlitImports["Streamlit API<br/>embedding_atlas"]
    end
    
    P311 --> Install
    P312 --> Install
    P313 --> Install
    
    Install --> CLI
    Install --> ProjectionImports
    Install --> WidgetImports
    Install --> StreamlitImports
```

### Test Implementation

The Python test matrix is defined in the `test-python` job with a strategy matrix:

[.github/workflows/ci.yml:101-134]()

```yaml
strategy:
  matrix:
    python-version: ["3.11", "3.12", "3.13"]
```

Each test run validates:

1. **CLI Availability**: `embedding-atlas --help` confirms the command-line interface is properly installed
2. **Core Imports**: `import embedding_atlas` verifies package structure
3. **Projection Functions**: Import test for `compute_text_projection`, `compute_image_projection`, `compute_vector_projection`
4. **Jupyter Widget**: Import test for `EmbeddingAtlasWidget` (requires `jupyterlab` and `anywidget`)
5. **Streamlit Component**: Import test for `embedding_atlas` function (requires `streamlit`)

The tests use the built wheel artifact from the `build` job, ensuring the published package is validated rather than source code.

**Sources:** [.github/workflows/ci.yml:101-134]()

## Code Format Validation

Format checking enforces consistent code style across JavaScript, TypeScript, Python, and Svelte files. The system uses two complementary tools:

| Tool | Language Coverage | Configuration |
|------|------------------|---------------|
| `prettier` | JavaScript, TypeScript, Svelte, JSON, YAML | `.prettierrc`, `prettier-plugin-svelte` |
| `ruff` | Python | `pyproject.toml` in `packages/backend/` |

### Validation Commands

The format check script validates without modifying files:

```bash
npm run check-format
```

This executes:
```bash
prettier -c . && uvx ruff check && uvx ruff format --check --exclude '*.ipynb'
```

**Components:**
- `prettier -c .`: Check all files in workspace for formatting consistency
- `uvx ruff check`: Lint Python code for style violations
- `uvx ruff format --check`: Verify Python code matches ruff's formatting standard
- `--exclude '*.ipynb'`: Skip Jupyter notebooks (often have formatting from notebook outputs)

Format checking runs after unit tests in the CI pipeline to catch style issues before merge.

**Sources:** [package.json:20](), [.github/workflows/ci.yml:81-82]()

## Integration Testing

Integration tests validate that built artifacts work correctly when installed in clean environments. This catches issues with package manifests, dependency specifications, and build output completeness.

### Test Workflow

```mermaid
graph TB
    subgraph "Artifact Creation"
        BuildJob["build job"]
        NodeArtifact["Upload node-dist<br/>packages/embedding-atlas/"]
        PythonArtifact["Upload python-dist<br/>packages/backend/dist/"]
    end
    
    subgraph "Integration Test"
        Download["Download python-dist<br/>artifact"]
        Install["pip install dist/*.whl"]
        TestCLI["embedding-atlas --help"]
        TestImports["Import validation<br/>projection, widget, streamlit"]
    end
    
    BuildJob --> NodeArtifact
    BuildJob --> PythonArtifact
    
    PythonArtifact --> Download
    Download --> Install
    Install --> TestCLI
    Install --> TestImports
```

### Python Integration Tests

The `test-python` job validates the Python wheel by installing it in a fresh environment and verifying all entry points:

1. **CLI Entry Point**: [.github/workflows/ci.yml:124]()
   ```bash
   embedding-atlas --help
   ```

2. **Core Package Import**: [.github/workflows/ci.yml:126]()
   ```python
   import embedding_atlas
   ```

3. **Projection Module**: [.github/workflows/ci.yml:127]()
   ```python
   from embedding_atlas.projection import compute_text_projection, compute_image_projection, compute_vector_projection
   ```

4. **Jupyter Widget**: [.github/workflows/ci.yml:129-130]()
   ```python
   from embedding_atlas.widget import EmbeddingAtlasWidget
   ```
   Requires: `jupyterlab`, `anywidget`

5. **Streamlit Component**: [.github/workflows/ci.yml:132-133]()
   ```python
   from embedding_atlas.streamlit import embedding_atlas
   ```
   Requires: `streamlit`

These tests ensure that:
- Entry points in `pyproject.toml` are correctly configured
- All modules are included in the wheel
- Optional dependencies install correctly
- Public APIs are importable

**Sources:** [.github/workflows/ci.yml:101-134]()

## CI Pipeline Configuration

The complete testing workflow is orchestrated by GitHub Actions with caching, artifact management, and parallel execution.

### Build Environment

The `build` job establishes the test environment:

| Component | Version | Setup Action |
|-----------|---------|--------------|
| Operating System | Ubuntu Latest | `runs-on: ubuntu-latest` |
| Node.js | 24 | `actions/setup-node@v6` |
| Python | 3.11 | `actions/setup-python@v6` |
| Emscripten | 4.0.13 | `mymindstorm/setup-emsdk@v14` |
| Rust | Default + `wasm32-unknown-unknown` | Manual install |
| wasm-bindgen-cli | 0.2.100 | `cargo install` |
| uv | Latest | `astral-sh/setup-uv@v5` |

### Caching Strategy

Demo data is cached to avoid regenerating embeddings on every build:

```yaml
- uses: actions/cache@v5
  id: cache-demo-data
  with:
    path: packages/docs/demo-data
    key: ${{ runner.os }}-${{ hashFiles('packages/docs/generate_demo_data.py') }}
```

Cache invalidation occurs when `generate_demo_data.py` changes, ensuring documentation examples stay current with any modifications to the data generation logic.

### Artifact Flow

```mermaid
graph LR
    subgraph "build Job Artifacts"
        NodeDist["node-dist<br/>packages/embedding-atlas/"]
        PythonDist["python-dist<br/>packages/backend/dist/"]
        DocsArtifact["pages artifact<br/>.vitepress/dist/"]
    end
    
    subgraph "Consuming Jobs"
        TestPython["test-python<br/>(matrix)"]
        PublishPyPI["publish-pypi<br/>(on release)"]
        PublishNPM["publish-npmjs<br/>(on release)"]
        PublishPages["publish-pages<br/>(on release)"]
    end
    
    PythonDist --> TestPython
    PythonDist --> PublishPyPI
    NodeDist --> PublishNPM
    DocsArtifact --> PublishPages
```

### Test Execution Order

The CI pipeline enforces dependencies between jobs:

1. **build** job: Runs first, produces artifacts
2. **test-python** job: Depends on `build`, runs in parallel across Python versions
3. **publish-*** jobs: Depend on `build`, only run on release events

This ensures that all tests pass before any publishing occurs.

**Sources:** [.github/workflows/ci.yml:1-204]()

## Test Failure Handling

Test failures are reported through GitHub Actions status checks, which block pull request merges when tests fail. The CI workflow exits with non-zero status codes on:

- Type checking errors from `svelte-check`
- Unit test failures from package test suites
- Format violations from `prettier` or `ruff`
- Python import failures in any tested version
- CLI execution failures

All test output is visible in the GitHub Actions UI, providing detailed error messages and stack traces for debugging failed test runs.

**Sources:** [.github/workflows/ci.yml:75-82](), [.github/workflows/ci.yml:122-133]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package-lock.json](package-lock.json)
- [packages/backend/embedding_atlas/cli.py](packages/backend/embedding_atlas/cli.py)
- [packages/backend/embedding_atlas/projection.py](packages/backend/embedding_atlas/projection.py)
- [packages/backend/examples/notebook.ipynb](packages/backend/examples/notebook.ipynb)
- [packages/embedding-atlas/package.json](packages/embedding-atlas/package.json)

</details>



This page provides a comprehensive overview of the Embedding Atlas API for both Python and JavaScript packages. It covers the public interfaces, their organization, and usage patterns across deployment modes.

For implementation details about specific user modes, see [User Guides](#2). For system internals and architecture, see [System Architecture](#3). For detailed API documentation of individual functions and classes, see [Python API](#6.1) and [JavaScript API](#6.2).

---

## API Organization

Embedding Atlas exposes two primary API surfaces:

1. **Python API** - Installed via `pip install embedding-atlas`, provides CLI, programmatic projection computation, Jupyter widget, FastAPI server, and Streamlit component.
2. **JavaScript API** - Installed via `npm install embedding-atlas`, provides framework-agnostic visualization components with React and Svelte wrappers.

Both APIs converge on a shared data format and configuration schema, enabling seamless integration between Python data processing and JavaScript visualization.

---

## Python API Structure

The Python package `embedding_atlas` is organized into functional modules, each providing a specific capability:

```mermaid
graph TB
    subgraph "embedding_atlas Package"
        CLI["cli.py<br/>Command-line interface<br/>main()"]
        Projection["projection.py<br/>ML algorithms<br/>compute_text_projection()<br/>compute_vector_projection()<br/>compute_image_projection()"]
        Widget["widget.py<br/>Jupyter integration<br/>EmbeddingAtlasWidget"]
        Server["server.py<br/>FastAPI server<br/>make_server()"]
        Streamlit["streamlit.py<br/>Streamlit component<br/>embedding_atlas()"]
        DataSource["data_source.py<br/>Data abstraction<br/>DataSource class"]
        Options["options.py<br/>Configuration<br/>make_embedding_atlas_props()"]
        Utils["utils.py<br/>Data loading<br/>load_pandas_data()<br/>load_huggingface_data()"]
    end
    
    CLI --> DataSource
    CLI --> Projection
    CLI --> Server
    CLI --> Options
    CLI --> Utils
    
    Widget --> DataSource
    Widget --> Options
    
    Server --> DataSource
    
    Streamlit --> Widget
    
    Projection --> Utils
    
    DataSource --> Options
```

**Sources:** [packages/backend/embedding_atlas/cli.py](), [packages/backend/embedding_atlas/projection.py](), [packages/backend/embedding_atlas/widget.py]()

### Core Python Modules

| Module | Primary Exports | Purpose |
|--------|----------------|---------|
| `cli` | `main()` function | Command-line entry point with option parsing |
| `projection` | `compute_text_projection()`, `compute_vector_projection()`, `compute_image_projection()` | Embedding generation and dimensionality reduction |
| `widget` | `EmbeddingAtlasWidget` class | Jupyter notebook integration with bidirectional communication |
| `server` | `make_server()` function | FastAPI application factory for server deployment |
| `streamlit` | `embedding_atlas()` function | Streamlit component wrapper |
| `data_source` | `DataSource` class | Abstraction for dataset management and serialization |
| `options` | `make_embedding_atlas_props()` function | Configuration object builder |
| `utils` | `load_pandas_data()`, `load_huggingface_data()`, `Hasher`, `cache_path()` | Data I/O and caching utilities |

**Sources:** [packages/backend/embedding_atlas/]()

---

## JavaScript API Structure

The JavaScript package exports visualization components at three levels of abstraction: vanilla JavaScript, React wrappers, and Svelte components.

```mermaid
graph TB
    subgraph "embedding-atlas npm Package"
        MainExport["dist/index.js<br/>Vanilla JS exports"]
        ReactExport["dist/react.js<br/>React component wrappers"]
        SvelteExport["svelte/index.js<br/>Native Svelte components"]
    end
    
    subgraph "Internal Packages (Workspace)"
        Viewer["@embedding-atlas/viewer<br/>Application component<br/>Viewer.svelte"]
        Component["@embedding-atlas/component<br/>Core UI components<br/>EmbeddingView<br/>ChartView"]
        Table["@embedding-atlas/table<br/>Table component"]
        UMAP["@embedding-atlas/umap-wasm<br/>WASM projection"]
        Density["@embedding-atlas/density-clustering<br/>WASM clustering"]
        Utils["@embedding-atlas/utils<br/>Shared utilities"]
    end
    
    MainExport --> Viewer
    MainExport --> Component
    MainExport --> Table
    MainExport --> UMAP
    
    ReactExport --> MainExport
    SvelteExport --> Viewer
    SvelteExport --> Component
    
    Viewer --> Component
    Viewer --> Table
    Component --> UMAP
    Component --> Density
    Component --> Utils
```

**Sources:** [packages/embedding-atlas/package.json:45-58](), [packages/viewer/](), [packages/component/]()

### JavaScript Package Exports

The package provides three entry points, each targeting different framework integrations:

| Export Path | Types | Purpose | Target Users |
|------------|-------|---------|--------------|
| `embedding-atlas` | `dist/index.d.ts` | Vanilla JavaScript exports for framework-agnostic integration | Vanilla JS, Vue, Angular, etc. |
| `embedding-atlas/react` | `dist/react.d.ts` | React component wrappers with hooks | React developers |
| `embedding-atlas/svelte` | `svelte/index.d.ts` | Native Svelte 5 components | Svelte developers |

**Sources:** [packages/embedding-atlas/package.json:45-58]()

---

## API Communication Patterns

The Python and JavaScript APIs communicate through standardized data structures and protocols:

```mermaid
graph LR
    subgraph "Python Backend"
        DataFrame["pandas.DataFrame<br/>Row data"]
        Props["EmbeddingAtlasOptions<br/>Configuration dict"]
        DS["DataSource<br/>Encapsulation"]
    end
    
    subgraph "Data Exchange Format"
        Parquet["Apache Parquet<br/>Column-oriented data"]
        JSON["JSON Metadata<br/>props, schema"]
    end
    
    subgraph "JavaScript Frontend"
        DuckDB["DuckDB-WASM<br/>Query engine"]
        MosaicCoord["Mosaic Coordinator<br/>Data orchestration"]
        ViewerComp["Viewer Component<br/>Rendering"]
    end
    
    DataFrame --> DS
    Props --> DS
    DS --> Parquet
    DS --> JSON
    
    Parquet --> DuckDB
    JSON --> MosaicCoord
    
    DuckDB --> MosaicCoord
    MosaicCoord --> ViewerComp
```

**Sources:** [packages/backend/embedding_atlas/data_source.py](), [packages/backend/embedding_atlas/options.py]()

### Data Exchange Contract

Both APIs adhere to a shared schema:

**Required DataFrame Columns (when using projection):**
- X coordinate column (typically `projection_x`)
- Y coordinate column (typically `projection_y`)
- Row ID column (typically `__row_index__`)

**Optional DataFrame Columns:**
- Neighbors column: JSON objects with `{"ids": [...], "distances": [...]}`
- Text columns: For display and word cloud generation
- Categorical columns: For color encoding and filtering

**Configuration Object (`EmbeddingAtlasOptions`):**
- `x`: Column name for X coordinates
- `y`: Column name for Y coordinates
- `rowId`: Column name for unique row identifiers
- `neighbors`: Column name for KNN data (optional)
- `text`: Column name for text content (optional)
- `pointSize`: Point rendering size (optional)
- `stopWords`: List of words to exclude from text analysis (optional)
- `labels`: Hierarchical label definitions (optional)

**Sources:** [packages/backend/embedding_atlas/options.py](), [packages/backend/embedding_atlas/cli.py:427-436]()

---

## CLI Command Reference

The command-line interface provides the most accessible entry point to Embedding Atlas functionality:

```bash
embedding-atlas [OPTIONS] INPUT_FILES...
```

### Essential CLI Options

| Option | Type | Purpose | Example |
|--------|------|---------|---------|
| `--text COLUMN` | string | Text column for embedding | `--text description` |
| `--image COLUMN` | string | Image column for embedding | `--image image_bytes` |
| `--vector COLUMN` | string | Pre-computed vector column | `--vector embeddings` |
| `--x COLUMN` | string | Pre-computed X coordinate | `--x projection_x` |
| `--y COLUMN` | string | Pre-computed Y coordinate | `--y projection_y` |
| `--model NAME` | string | Embedding model name | `--model all-MiniLM-L6-v2` |
| `--text-projector` | choice | Embedding provider | `--text-projector litellm` |
| `--duckdb MODE` | string | Database mode | `--duckdb server` or `--duckdb wasm` |
| `--port PORT` | int | Server port | `--port 5055` |
| `--export-application FILE` | path | Export standalone app | `--export-application app.zip` |

**Sources:** [packages/backend/embedding_atlas/cli.py:122-286]()

### UMAP Configuration Options

| Option | Type | Default | Purpose |
|--------|------|---------|---------|
| `--umap-n-neighbors` | int | 15 | Number of neighbors for UMAP |
| `--umap-min-dist` | float | 0.1 | Minimum distance between points |
| `--umap-metric` | string | "cosine" | Distance metric |
| `--umap-random-state` | int | None | Random seed for reproducibility |

**Sources:** [packages/backend/embedding_atlas/cli.py:215-232]()

---

## Projection API

The projection module provides three functions for computing embeddings and 2D projections:

### Text Projection

```python
def compute_text_projection(
    data_frame: pd.DataFrame,
    text: str,
    x: str = "projection_x",
    y: str = "projection_y",
    neighbors: str | None = "neighbors",
    model: str | None = None,
    batch_size: int | None = None,
    text_projector: Literal["sentence_transformers", "litellm"] = "sentence_transformers",
    umap_args: dict = {},
    **kwargs,
)
```

**Supported Text Projectors:**
1. `sentence_transformers` (default) - Local embedding computation using SentenceTransformers
2. `litellm` - API-based embedding via LiteLLM (supports OpenAI, Cohere, Azure, Ollama, etc.)

**Sources:** [packages/backend/embedding_atlas/projection.py:331-416]()

### Vector Projection

```python
def compute_vector_projection(
    data_frame: pd.DataFrame,
    vector: str,
    x: str = "projection_x",
    y: str = "projection_y",
    neighbors: str | None = "neighbors",
    umap_args: dict = {},
)
```

Projects pre-existing high-dimensional vectors to 2D using UMAP.

**Sources:** [packages/backend/embedding_atlas/projection.py:418-473]()

### Image Projection

```python
def compute_image_projection(
    data_frame: pd.DataFrame,
    image: str,
    x: str = "projection_x",
    y: str = "projection_y",
    neighbors: str | None = "neighbors",
    model: str | None = None,
    trust_remote_code: bool = False,
    batch_size: int | None = None,
    umap_args: dict = {},
)
```

Default model: `google/vit-base-patch16-384`

**Sources:** [packages/backend/embedding_atlas/projection.py:476-526]()

---

## Widget API

The Jupyter widget provides bidirectional communication between Python and the visualization:

```python
from embedding_atlas.widget import EmbeddingAtlasWidget

widget = EmbeddingAtlasWidget(
    df,
    text="description",
    x="projection_x",
    y="projection_y",
    neighbors="neighbors"
)

# Display widget in notebook
display(widget)

# Retrieve current selection
selected_df = widget.selection()
```

**Sources:** [packages/backend/examples/notebook.ipynb:46-59]()

---

## Server API

The FastAPI server factory creates a web application for serving visualizations:

```python
from embedding_atlas.server import make_server
from embedding_atlas.data_source import DataSource

app = make_server(
    dataset: DataSource,
    static_path: str = "./static",
    duckdb_uri: str = "server"
)
```

The server exposes endpoints for:
- Static file serving (HTML, JS, CSS)
- Dataset metadata (`/datasets/{id}/metadata`)
- Parquet data access (`/datasets/{id}/data.parquet`)
- DuckDB query execution (when `duckdb_uri="server"`)

**Sources:** [packages/backend/embedding_atlas/server.py](), [packages/backend/embedding_atlas/cli.py:458]()

---

## JavaScript Component APIs

### Vanilla JavaScript Usage

```javascript
import { Viewer } from 'embedding-atlas';

const viewer = new Viewer(targetElement, {
  duckdb: 'wasm', // or WebSocket URI
  dataset: 'dataset-id',
  // ... other configuration
});
```

### React Integration

```javascript
import { Viewer } from 'embedding-atlas/react';

function MyComponent() {
  return (
    <Viewer
      duckdb="wasm"
      dataset="dataset-id"
      {...otherProps}
    />
  );
}
```

### Svelte Integration

```svelte
<script>
  import { Viewer } from 'embedding-atlas/svelte';
</script>

<Viewer
  duckdb="wasm"
  dataset="dataset-id"
  {...otherProps}
/>
```

**Sources:** [packages/embedding-atlas/package.json:45-58]()

---

## Configuration Reference

For detailed documentation of all configuration options, including:
- `EmbeddingAtlasOptions` schema
- `EmbeddingViewConfig` parameters
- `ChartThemeConfig` properties
- Downsampling and rendering settings

See [Configuration Reference](#6.3).

---

## API Version Compatibility

The Python and JavaScript packages are version-synchronized and released together. The version number follows semantic versioning:

- Current version: `0.15.0` (as of this documentation)
- Breaking changes increment the minor version (currently in 0.x development)
- Python package: `embedding-atlas` on PyPI
- JavaScript package: `embedding-atlas` on npm

**Sources:** [packages/embedding-atlas/package.json:3](), [packages/backend/embedding_atlas/version.py]()

---

# Page: Python API

# Python API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/backend/embedding_atlas/cli.py](packages/backend/embedding_atlas/cli.py)
- [packages/backend/embedding_atlas/data_source.py](packages/backend/embedding_atlas/data_source.py)
- [packages/backend/embedding_atlas/projection.py](packages/backend/embedding_atlas/projection.py)
- [packages/backend/embedding_atlas/server.py](packages/backend/embedding_atlas/server.py)
- [packages/backend/embedding_atlas/streamlit.py](packages/backend/embedding_atlas/streamlit.py)
- [packages/backend/embedding_atlas/utils.py](packages/backend/embedding_atlas/utils.py)
- [packages/backend/embedding_atlas/version.py](packages/backend/embedding_atlas/version.py)
- [packages/backend/embedding_atlas/widget.py](packages/backend/embedding_atlas/widget.py)
- [packages/backend/examples/notebook.ipynb](packages/backend/examples/notebook.ipynb)
- [packages/backend/pyproject.toml](packages/backend/pyproject.toml)
- [packages/backend/src/anywidget/index.ts](packages/backend/src/anywidget/index.ts)
- [packages/backend/start.sh](packages/backend/start.sh)
- [packages/backend/uv.lock](packages/backend/uv.lock)
- [packages/viewer/src/constants.ts](packages/viewer/src/constants.ts)

</details>



This page provides a complete reference for the Python `embedding-atlas` package, covering all public classes, functions, and modules available for programmatic use. This includes the command-line interface, projection computation functions, data handling utilities, and server components.

For user-focused guides on using the CLI tool, see [Command Line Tool](#2.1). For information about using embedding-atlas in Jupyter notebooks or Streamlit applications, see [Jupyter Widget](#2.2) and [Streamlit Component](#2.3) respectively. For frontend JavaScript APIs, see [JavaScript API](#6.2).

## Package Structure

The `embedding-atlas` Python package is organized into several core modules that handle different aspects of the embedding visualization pipeline.

```mermaid
graph TB
    subgraph "embedding_atlas Package"
        CLI[cli.py<br/>"Command-line interface"]
        PROJ[projection.py<br/>"Embedding & UMAP computation"]
        DATA[data_source.py<br/>"Data handling & serving"]
        SERVER[server.py<br/>"FastAPI web server"]
        UTILS[utils.py<br/>"Caching & utilities"]
        VERSION[version.py<br/>"Package version"]
    end
    
    subgraph "Entry Points"
        SCRIPT["embedding-atlas CLI script"]
        MAIN["main() function"]
    end
    
    subgraph "External Dependencies"
        CLICK[click<br/>"CLI framework"]
        FASTAPI[fastapi<br/>"Web server"]
        UMAP[umap-learn<br/>"Dimensionality reduction"]
        SENTENCE[sentence-transformers<br/>"Text embeddings"]
        PANDAS[pandas<br/>"Data manipulation"]
    end
    
    SCRIPT --> MAIN
    MAIN --> CLI
    CLI --> PROJ
    CLI --> DATA
    CLI --> SERVER
    CLI --> UTILS
    PROJ --> UMAP
    PROJ --> SENTENCE
    CLI --> CLICK
    SERVER --> FASTAPI
    DATA --> PANDAS
```

Sources: [packages/backend/pyproject.toml:33-34](), [packages/backend/embedding_atlas/cli.py:1-353]()

## Command Line Interface Module

The `embedding_atlas.cli` module provides the primary entry point for the package through the `main()` function, which implements a comprehensive Click-based command-line interface.

### Main CLI Function

The core CLI functionality is implemented in the `main()` function, which accepts numerous parameters for data processing and visualization:

```mermaid
graph LR
    subgraph "CLI Parameters"
        INPUT["inputs (files/datasets)"]
        TEXT["--text (column name)"]
        IMAGE["--image (column name)"] 
        VECTOR["--vector (column name)"]
        MODEL["--model (embedding model)"]
        UMAP_PARAMS["--umap-* (UMAP parameters)"]
        SERVER_PARAMS["--host, --port (server config)"]
    end
    
    subgraph "Processing Flow"
        LOAD["load_datasets()"]
        PROMPT["prompt_for_column()"]
        COMPUTE["compute_*_projection()"]
        CREATE["DataSource()"]
        SERVE["make_server()"]
    end
    
    INPUT --> LOAD
    TEXT --> PROMPT
    LOAD --> COMPUTE
    COMPUTE --> CREATE
    CREATE --> SERVE
    MODEL --> COMPUTE
    UMAP_PARAMS --> COMPUTE
    SERVER_PARAMS --> SERVE
```

Key CLI parameters include:

| Parameter | Type | Description |
|-----------|------|-------------|
| `inputs` | `list[str]` | Input files or Hugging Face dataset names |
| `--text` | `str` | Column containing text data for embedding |
| `--image` | `str` | Column containing image data for embedding |
| `--vector` | `str` | Column with pre-computed embeddings |
| `--model` | `str` | Model name for generating embeddings |
| `--umap-n-neighbors` | `int` | UMAP n_neighbors parameter |
| `--umap-min-dist` | `float` | UMAP min_dist parameter |
| `--host` | `str` | Server host address |
| `--port` | `int` | Server port number |

Sources: [packages/backend/embedding_atlas/cli.py:102-230]()

### Data Loading Functions

The CLI module includes several utility functions for loading and processing datasets:

**`determine_and_load_data(filename, splits)`** - Automatically detects data format and loads from files or Hugging Face datasets.

**`load_datasets(inputs, splits, sample)`** - Loads multiple datasets and concatenates them with file name tracking.

**`prompt_for_column(df, message)`** - Interactive column selection using the `inquirer` library.

Sources: [packages/backend/embedding_atlas/cli.py:35-91]()

## Projection Module

The `embedding_atlas.projection` module provides the core functionality for computing embeddings and 2D projections using UMAP.

### Projection Data Structure

```mermaid
classDiagram
    class Projection {
        +ndarray projection
        +ndarray knn_indices  
        +ndarray knn_distances
        +exists(path) bool$
        +save(path, value)$
        +load(path) Projection$
    }
    
    class ProjectionFiles {
        +projection.npy
        +knn_indices.npy
        +knn_distances.npy
    }
    
    Projection --> ProjectionFiles : "serializes to"
```

The `Projection` dataclass encapsulates the results of dimensionality reduction:

- `projection`: NumPy array of shape `(N, 2)` containing 2D coordinates
- `knn_indices`: NumPy array of k-nearest neighbor indices  
- `knn_distances`: NumPy array of k-nearest neighbor distances

Sources: [packages/backend/embedding_atlas/projection.py:12-62]()

### Public Projection Functions

The module provides three main functions for computing projections from different data types:

**`compute_text_projection(data_frame, text, x, y, neighbors, model, trust_remote_code, batch_size, umap_args)`**

Computes embeddings for text data using SentenceTransformers and projects to 2D using UMAP.

Parameters:
- `data_frame`: pandas DataFrame containing the data
- `text`: Column name containing text strings
- `x`, `y`: Column names for output coordinates (default: "projection_x", "projection_y")
- `neighbors`: Column name for neighbor data (default: "neighbors")
- `model`: SentenceTransformers model name (default: "all-MiniLM-L6-v2")
- `batch_size`: Batch size for embedding computation (default: 32)

**`compute_vector_projection(data_frame, vector, x, y, neighbors, umap_args)`**

Projects pre-computed vector embeddings to 2D using UMAP.

**`compute_image_projection(data_frame, image, x, y, neighbors, model, trust_remote_code, batch_size, umap_args)`**

Computes embeddings for image data using HuggingFace transformers and projects to 2D.

Sources: [packages/backend/embedding_atlas/projection.py:215-377]()

### Internal Processing Pipeline

```mermaid
graph TD
    subgraph "Text Processing"
        TEXT_INPUT["text column"] --> SENTENCE_T["SentenceTransformer.encode()"]
        SENTENCE_T --> TEXT_VECTORS["hidden_vectors"]
    end
    
    subgraph "Image Processing"  
        IMAGE_INPUT["image column"] --> HF_PIPELINE["HuggingFace pipeline()"]
        HF_PIPELINE --> IMAGE_VECTORS["hidden_vectors"]
    end
    
    subgraph "Vector Processing"
        VECTOR_INPUT["vector column"] --> STACK["np.stack()"]
        STACK --> EXISTING_VECTORS["hidden_vectors"]
    end
    
    subgraph "UMAP Pipeline"
        VECTORS["hidden_vectors"] --> KNN["nearest_neighbors()"]
        KNN --> UMAP_FIT["UMAP.fit_transform()"]
        UMAP_FIT --> PROJECTION_RESULT["Projection object"]
    end
    
    TEXT_VECTORS --> VECTORS
    IMAGE_VECTORS --> VECTORS  
    EXISTING_VECTORS --> VECTORS
    
    subgraph "Caching"
        HASHER["Hasher.update()"] --> CACHE_KEY["cache digest"]
        CACHE_KEY --> CACHE_CHECK{"cache exists?"}
        CACHE_CHECK -->|yes| LOAD_CACHE["Projection.load()"]
        CACHE_CHECK -->|no| VECTORS
        PROJECTION_RESULT --> SAVE_CACHE["Projection.save()"]
    end
```

Sources: [packages/backend/embedding_atlas/projection.py:64-213]()

## Data Source and Server Components

The package includes components for serving data and hosting the visualization interface, though these are primarily used internally by the CLI.

### DataSource Class

The `DataSource` class handles data storage and serving through DuckDB integration. While not directly documented in the provided files, it is referenced extensively in the CLI module.

### Server Creation

The `make_server()` function creates a FastAPI application instance configured for serving the embedding atlas interface.

```mermaid
graph LR
    subgraph "Server Components"
        DATASET["DataSource"] --> FASTAPI_APP["FastAPI app"]
        STATIC_PATH["static files"] --> FASTAPI_APP
        DUCKDB_URI["DuckDB connection"] --> FASTAPI_APP
    end
    
    subgraph "Server Configuration"
        HOST["host address"] --> UVICORN["uvicorn.run()"]
        PORT["port number"] --> UVICORN
        FASTAPI_APP --> UVICORN
    end
```

Sources: [packages/backend/embedding_atlas/cli.py:340-348]()

## Utility Functions

The package provides several utility functions for common operations:

### Port Management

**`find_available_port(start_port, max_attempts, host)`** - Automatically finds an available port for the web server, starting from a specified port and checking up to `max_attempts` consecutive ports.

### Column Name Management  

**`find_column_name(existing_names, candidate)`** - Generates unique column names by appending numeric suffixes when conflicts occur.

Sources: [packages/backend/embedding_atlas/cli.py:23-99]()

## Package Configuration

The package is configured through `pyproject.toml` with the following key settings:

- **Version**: 0.8.0
- **Python requirement**: >=3.10  
- **Main dependencies**: click, pandas, fastapi, uvicorn, umap-learn, sentence-transformers
- **CLI entry point**: `embedding-atlas` command maps to `embedding_atlas.cli:main`

### Development Dependencies

Additional dependencies available in the `dev` group include:
- `datasets`: For Hugging Face dataset integration
- `jupyterlab`: For Jupyter notebook support  
- `streamlit`: For Streamlit component support
- `anywidget`: For custom widget development

Sources: [packages/backend/pyproject.toml:1-60]()

---

# Page: JavaScript API

# JavaScript API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package-lock.json](package-lock.json)
- [packages/component/src/lib/embedding_view/EmbeddingViewImpl.svelte](packages/component/src/lib/embedding_view/EmbeddingViewImpl.svelte)
- [packages/component/src/lib/embedding_view/labels.ts](packages/component/src/lib/embedding_view/labels.ts)
- [packages/component/src/lib/viewport_utils.ts](packages/component/src/lib/viewport_utils.ts)
- [packages/embedding-atlas/package.json](packages/embedding-atlas/package.json)
- [packages/viewer/package.json](packages/viewer/package.json)
- [packages/viewer/src/assets/chart_icons.ts](packages/viewer/src/assets/chart_icons.ts)
- [packages/viewer/src/charts/basic/Markdown.svelte](packages/viewer/src/charts/basic/Markdown.svelte)
- [packages/viewer/src/charts/chart.ts](packages/viewer/src/charts/chart.ts)
- [packages/viewer/src/renderers/messages.ts](packages/viewer/src/renderers/messages.ts)
- [packages/viewer/src/widgets/CodeEditor.svelte](packages/viewer/src/widgets/CodeEditor.svelte)

</details>



This document provides a complete reference for the embedding-atlas npm package, its components, and WebAssembly bindings. The JavaScript API enables interactive embedding visualization in web applications with high-performance algorithms for dimensionality reduction and clustering.

For information about the Python API, see [Python API](#6.1). For detailed algorithm documentation, see [Algorithm APIs](#6.3).

## Installation and Import

Install the main package via npm:

```bash
npm install embedding-atlas
```

**Main API Import Structure**

```mermaid
graph TD
    subgraph "embedding-atlas Package Exports"
        MAIN_EXPORT["import { ... } from 'embedding-atlas'"]
        REACT_EXPORT["import { ... } from 'embedding-atlas/react'"]
        SVELTE_EXPORT["import { ... } from 'embedding-atlas/svelte'"]
    end
    
    subgraph "Core APIs"
        UMAP_API["createUMAP()"]
        KNN_API["createKNN()"]
        CLUSTER_API["findClusters()"]
        MEMORY_API["memorySize()"]
    end
    
    subgraph "UI Components"
        EMBEDDING_VIEW["EmbeddingView"]
        TABLE_COMP["Table"]
        VIEWER_COMP["Viewer"]
    end
    
    subgraph "Framework Bindings"
        REACT_HOOKS["React hooks & components"]
        SVELTE_COMPS["Svelte components"]
    end
    
    MAIN_EXPORT --> UMAP_API
    MAIN_EXPORT --> KNN_API
    MAIN_EXPORT --> CLUSTER_API
    MAIN_EXPORT --> MEMORY_API
    MAIN_EXPORT --> EMBEDDING_VIEW
    MAIN_EXPORT --> TABLE_COMP
    MAIN_EXPORT --> VIEWER_COMP
    
    REACT_EXPORT --> REACT_HOOKS
    SVELTE_EXPORT --> SVELTE_COMPS
```

Sources: [packages/embedding-atlas/package.json:44-57]()

## WebAssembly Algorithms API

### UMAP Dimensionality Reduction

**Function: `createUMAP()`**

Creates a UMAP instance for dimensionality reduction.

| Parameter | Type | Description |
|-----------|------|-------------|
| `count` | `number` | Number of data points |
| `inputDim` | `number` | Input dimensionality |
| `outputDim` | `number` | Output dimensionality |
| `data` | `Float32Array` | Input data array (`count * inputDim` elements) |
| `options` | `UMAPOptions` | Configuration options |

**UMAP Instance Methods**

```mermaid
graph TD
    subgraph "UMAP Instance API"
        CREATE["createUMAP()"]
        INSTANCE["UMAP instance"]
        
        subgraph "Properties"
            EPOCH["get epoch()"]
            N_EPOCHS["get nEpochs()"]
            COUNT["get count()"]
            INPUT_DIM["get inputDim()"]
            OUTPUT_DIM["get outputDim()"]
            EMBEDDING["get embedding()"]
        end
        
        subgraph "Methods"
            RUN["run(epochLimit?)"]
            DESTROY["destroy()"]
        end
    end
    
    CREATE --> INSTANCE
    INSTANCE --> EPOCH
    INSTANCE --> N_EPOCHS
    INSTANCE --> COUNT
    INSTANCE --> INPUT_DIM
    INSTANCE --> OUTPUT_DIM
    INSTANCE --> EMBEDDING
    INSTANCE --> RUN
    INSTANCE --> DESTROY
```

**UMAPOptions Interface**

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `metric` | `"euclidean" \| "cosine"` | `"euclidean"` | Distance metric |
| `knnMethod` | `"hnsw" \| "nndescent" \| "vptree"` | `"hnsw"` | Nearest neighbor method |
| `initializeMethod` | `"spectral" \| "random" \| "none"` | `"spectral"` | Initialization method |
| `localConnectivity` | `number` | `1.0` | Local connectivity parameter |
| `bandwidth` | `number` | `1.0` | Bandwidth parameter |
| `spread` | `number` | `1.0` | Spread of low-dimensional representation |
| `minDist` | `number` | `0.1` | Minimum distance between points |
| `nNeighbors` | `number` | `15` | Number of neighbors |
| `nEpochs` | `number` | Auto | Number of optimization epochs |
| `learningRate` | `number` | `1.0` | Learning rate |
| `seed` | `number` | Random | Random seed |

**Example Usage:**

```javascript
import { createUMAP } from "embedding-atlas";

const count = 2000;
const inputDim = 100;
const outputDim = 2;
const data = new Float32Array(count * inputDim);

const umap = await createUMAP(count, inputDim, outputDim, data, {
  metric: "cosine",
  nNeighbors: 15
});

umap.run();
const embedding = umap.embedding;
umap.destroy();
```

Sources: [packages/umap-wasm/index.d.ts:1-72](), [packages/umap-wasm/index.js:65-122](), [packages/docs/algorithms.md:13-59]()

### K-Nearest Neighbors Search

**Function: `createKNN()`**

Creates a KNN instance for approximate nearest neighbor search.

| Parameter | Type | Description |
|-----------|------|-------------|
| `count` | `number` | Number of data points |
| `inputDim` | `number` | Input dimensionality |
| `data` | `Float32Array` | Input data array |
| `options` | `KNNOptions` | Configuration options |

**KNN Instance Methods**

| Method | Parameters | Returns | Description |
|--------|------------|---------|-------------|
| `queryByIndex` | `index: number, k: number` | `KNNQueryResult` | Query by point index |
| `queryByVector` | `data: Float32Array, k: number` | `KNNQueryResult` | Query by vector |
| `destroy` | - | `void` | Release resources |

**KNNQueryResult Interface**

| Property | Type | Description |
|----------|------|-------------|
| `indices` | `Int32Array` | Indices of nearest neighbors |
| `distances` | `Float32Array` | Distances to nearest neighbors |

Sources: [packages/umap-wasm/index.d.ts:74-94](), [packages/umap-wasm/index.js:124-179](), [packages/docs/algorithms.md:61-89]()

### Density-based Clustering

**Function: `findClusters()`**

Performs density-based clustering on 2D density maps.

| Parameter | Type | Description |
|-----------|------|-------------|
| `densityMap` | `Float32Array` | 2D density map |
| `width` | `number` | Map width |
| `height` | `number` | Map height |

```javascript
import { findClusters } from "embedding-atlas";

const densityMap = new Float32Array(width * height);
const clusters = await findClusters(densityMap, width, height);
```

Sources: [packages/docs/algorithms.md:90-103]()

## Version Management

The system uses a centralized versioning approach where the main version is defined in the viewer package:

```mermaid
graph LR
    CONSTANTS["constants.ts<br/>EMBEDDING_ATLAS_VERSION"] --> VIEWER["viewer package"]
    CONSTANTS --> BUILD["build system"]
    CONSTANTS --> PUBLISH["published npm package"]
    
    BUILD --> NPM_REGISTRY["npm registry"]
    PUBLISH --> NPM_REGISTRY
```

The current version is maintained at [packages/viewer/src/lib/constants.ts:5]():
```typescript
export const EMBEDDING_ATLAS_VERSION = "0.8.0";
```

Sources: [packages/viewer/src/lib/constants.ts:1-6]()

## Build System Integration

### Development Workflow

All packages use a consistent Vite-based build system:

| Script | Purpose |
|--------|---------|
| `dev` | Development server with hot module replacement |
| `build` | Production build with optimization |
| `package` | Build + validation (publint for publishable packages) |
| `preview` | Preview built package locally |

### TypeScript Configuration

Packages leverage shared TypeScript configurations:
- `@tsconfig/svelte` for Svelte-specific TypeScript settings
- Vite plugin for generating `.d.ts` files via `vite-plugin-dts`
- Type-only imports/exports for optimal bundle sizes

### Module System

All packages use ES modules (`"type": "module"`) with:
- Named exports for tree-shaking optimization
- Dual export paths (compiled and source) where appropriate
- Peer dependency declarations to avoid bundling conflicts

Sources: [packages/table/package.json:6-10](), [packages/examples/package.json:6-10]()

## External Ecosystem Integration

### UW Data Mosaic

The packages integrate heavily with the UW Data Mosaic ecosystem:

```mermaid
graph TD
    subgraph "Mosaic Ecosystem"
        MOSAIC_CORE["@uwdata/mosaic-core<br/>(coordination layer)"]
        MOSAIC_SQL["@uwdata/mosaic-sql<br/>(query layer)"]  
        MOSAIC_SPEC["@uwdata/mosaic-spec<br/>(specification)"]
        VGPLOT["@uwdata/vgplot<br/>(grammar of graphics)"]
    end
    
    subgraph "Atlas Packages"
        TABLE_PKG["@embedding-atlas/table"]
        EXAMPLES_PKG["@embedding-atlas/examples"]
    end
    
    TABLE_PKG --> MOSAIC_CORE
    TABLE_PKG --> MOSAIC_SQL
    
    EXAMPLES_PKG --> MOSAIC_CORE
    EXAMPLES_PKG --> MOSAIC_SPEC  
    EXAMPLES_PKG --> VGPLOT
```

### Framework Compatibility

The package system supports multiple frontend frameworks:
- **React** 19.1.1+ for React-based applications
- **Svelte** 5.37.3+ with dedicated export paths
- **Vanilla JavaScript/TypeScript** for framework-agnostic usage

Sources: [packages/table/package.json:29-32](), [packages/examples/package.json:17-24]()

---

# Page: Configuration Reference

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/backend/embedding_atlas/cli.py](packages/backend/embedding_atlas/cli.py)
- [packages/backend/embedding_atlas/projection.py](packages/backend/embedding_atlas/projection.py)
- [packages/backend/examples/notebook.ipynb](packages/backend/examples/notebook.ipynb)
- [packages/component/src/demo/EmbeddingViewDemo.svelte](packages/component/src/demo/EmbeddingViewDemo.svelte)
- [packages/component/src/lib/embedding_view/embedding_view_config.ts](packages/component/src/lib/embedding_view/embedding_view_config.ts)
- [packages/component/src/lib/webgpu_renderer/downsample.ts](packages/component/src/lib/webgpu_renderer/downsample.ts)
- [packages/component/src/lib/webgpu_renderer/draw_points.ts](packages/component/src/lib/webgpu_renderer/draw_points.ts)
- [packages/component/src/lib/webgpu_renderer/program.wgsl](packages/component/src/lib/webgpu_renderer/program.wgsl)
- [packages/viewer/src/app/Viewer.svelte](packages/viewer/src/app/Viewer.svelte)
- [packages/viewer/src/charts/common/theme.ts](packages/viewer/src/charts/common/theme.ts)
- [packages/viewer/src/charts/embedding/Embedding.svelte](packages/viewer/src/charts/embedding/Embedding.svelte)
- [packages/viewer/src/charts/embedding/category_column.ts](packages/viewer/src/charts/embedding/category_column.ts)
- [packages/viewer/src/widgets/SegmentedControl.svelte](packages/viewer/src/widgets/SegmentedControl.svelte)

</details>



This page provides a complete reference for all configuration options in Embedding Atlas. It covers command-line arguments for the Python CLI, frontend visualization configuration, UMAP projection parameters, GPU downsampling settings, and theme customization.

For usage examples of these configurations in specific deployment modes, see:
- Command Line Tool [2.1](#2.1)
- Jupyter Widget [2.2](#2.2)
- JavaScript Integration [2.4](#2.4)

---

## Configuration System Overview

```mermaid
graph TB
    subgraph "Python Backend Configuration"
        CLI["CLI Arguments<br/>cli.py::@click.command"]
        ProjectionArgs["UMAP Parameters<br/>compute_text_projection()<br/>umap_args: dict"]
        ModelArgs["Model Configuration<br/>text_projector, batch_size<br/>api_key, dimensions"]
    end
    
    subgraph "Frontend Configuration"
        EmbeddingViewConfig["EmbeddingViewConfig<br/>embedding_view_config.ts<br/>mode, pointSize, etc."]
        DownsampleConfig["DownsampleConfig<br/>downsample.ts<br/>maxPoints, densityWeight"]
        ThemeConfig["ChartThemeConfig<br/>theme.ts<br/>colors, fonts, etc."]
    end
    
    subgraph "Runtime Structures"
        Uniforms["GPU Uniforms<br/>program.wgsl::Uniforms"]
        DownsampleUniforms["GPU Downsampling<br/>program.wgsl::DownsampleUniforms"]
    end
    
    CLI --> EmbeddingViewConfig
    CLI --> ProjectionArgs
    CLI --> ModelArgs
    EmbeddingViewConfig --> Uniforms
    DownsampleConfig --> DownsampleUniforms
    ThemeConfig --> Uniforms
    
    ProjectionArgs --> UMAP["umap.UMAP(**umap_args)"]
    ModelArgs --> Embedding["SentenceTransformer<br/>or litellm"]
```

**Sources:** [packages/backend/embedding_atlas/cli.py:122-467](), [packages/component/src/lib/embedding_view/embedding_view_config.ts:3-43](), [packages/component/src/lib/webgpu_renderer/program.wgsl:5-27]()

---

## Command Line Interface Options

The CLI provides configuration through command-line arguments. All options can be viewed with `embedding-atlas --help`.

### Data Source Configuration

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `inputs` | positional | *required* | Input data files (Parquet, CSV, JSON) or Hugging Face dataset names |
| `--split` | multiple | `[]` | Dataset split name(s) to load from Hugging Face datasets |
| `--query` | string | `None` | SQL query to filter input data (reference data as `data` table) |
| `--sample` | integer | `None` | Number of random samples to draw from dataset |
| `--with` | multiple | `[]` | Python modules to import before loading data (e.g., fsspec filesystems) |

**Sources:** [packages/backend/embedding_atlas/cli.py:123-267]()

### Column Specification

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `--text` | string | `None` | Column containing text data for embedding |
| `--image` | string | `None` | Column containing image data for embedding |
| `--vector` | string | `None` | Column containing pre-computed vector embeddings |
| `--x` | string | `None` | Column containing pre-computed X coordinates |
| `--y` | string | `None` | Column containing pre-computed Y coordinates |
| `--neighbors` | string | `None` | Column containing pre-computed nearest neighbors in format `{"ids": [...], "distances": [...]}` |

**Sources:** [packages/backend/embedding_atlas/cli.py:124-202]()

### Embedding Generation Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `--enable-projection` / `--disable-projection` | flag | `True` | Compute embedding projections from text/image/vector data |
| `--model` | string | varies | Model name for embeddings (default: `all-MiniLM-L6-v2` for text, `google/vit-base-patch16-384` for images) |
| `--trust-remote-code` | flag | `False` | Allow execution of remote code when loading models from Hugging Face Hub |
| `--batch-size` | integer | `32` (text), `16` (images) | Batch size for processing embeddings |

**Sources:** [packages/backend/embedding_atlas/cli.py:135-157]()

### Text Projector Configuration

The `--text-projector` option selects between local and API-based embedding providers.

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `--text-projector` | choice | `sentence_transformers` | Embedding provider: `sentence_transformers` (local) or `litellm` (API-based) |
| `--api-key` | string | `None` | API key for litellm embedding provider |
| `--api-base` | string | `None` | API endpoint for litellm embedding provider |
| `--dimensions` | integer | `None` | Number of dimensions for output embeddings (litellm only, supported by OpenAI text-embedding-3+) |
| `--sync` | flag | `False` | Process embeddings synchronously (litellm only). Use for local servers like Ollama to avoid memory issues |

**Example:**
```bash
# Using Ollama locally
embedding-atlas data.parquet --text description \
  --text-projector litellm \
  --model ollama/nomic-embed-text \
  --api-base http://localhost:11434 \
  --sync

# Using OpenAI API
embedding-atlas data.parquet --text description \
  --text-projector litellm \
  --model openai/text-embedding-3-small \
  --api-key sk-xxx \
  --dimensions 512
```

**Sources:** [packages/backend/embedding_atlas/cli.py:158-187](), [packages/backend/embedding_atlas/projection.py:99-171]()

---

## UMAP Projection Parameters

UMAP dimensionality reduction parameters control how high-dimensional embeddings are projected to 2D coordinates.

### UMAP Configuration Table

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `--umap-n-neighbors` | integer | `15` | Number of neighbors to consider for UMAP. Higher values preserve more global structure |
| `--umap-min-dist` | float | `0.1` | Minimum distance between points in 2D space. Lower values allow tighter clustering |
| `--umap-metric` | string | `"cosine"` | Distance metric for UMAP computation (e.g., `euclidean`, `cosine`, `manhattan`) |
| `--umap-random-state` | integer | `None` | Random seed for reproducible UMAP results |

**UMAP Parameter Effects:**

```mermaid
graph LR
    subgraph "UMAP Pipeline"
        Input["High-Dimensional<br/>Embeddings<br/>(N x D)"]
        KNN["nearest_neighbors()<br/>n_neighbors<br/>metric"]
        UMAP["umap.UMAP()<br/>min_dist<br/>random_state<br/>precomputed_knn"]
        Output["2D Projection<br/>(N x 2)"]
    end
    
    Input --> KNN
    KNN --> UMAP
    UMAP --> Output
    
    subgraph "Cached Outputs"
        Projection["projection.npy<br/>2D coordinates"]
        KNNIndices["knn_indices.npy<br/>neighbor IDs"]
        KNNDistances["knn_distances.npy<br/>neighbor distances"]
    end
    
    UMAP --> Projection
    KNN --> KNNIndices
    KNN --> KNNDistances
```

**API Usage:**
```python
# In Python API
from embedding_atlas.projection import compute_text_projection

compute_text_projection(
    df, 
    text="description",
    umap_args={
        "n_neighbors": 30,      # More neighbors = more global structure
        "min_dist": 0.01,       # Tighter clusters
        "metric": "euclidean",
        "random_state": 42      # Reproducible results
    }
)
```

**Sources:** [packages/backend/embedding_atlas/cli.py:215-232](), [packages/backend/embedding_atlas/projection.py:65-90](), [packages/backend/embedding_atlas/projection.py:331-416]()

---

## EmbeddingViewConfig

Frontend visualization configuration controls rendering behavior, display modes, and interactive features.

### Display Mode Configuration

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `colorScheme` | `"light"` \| `"dark"` \| `null` | `null` | Color scheme for visualization. `null` uses system preference |
| `mode` | `"points"` \| `"density"` \| `null` | `"points"` | Visualization mode: discrete points or density contours |
| `minimumDensity` | `number` \| `null` | `1/16` | Minimum average density for density contours to appear (points per square pixel) |
| `pointSize` | `number` \| `null` | `null` | Override automatically calculated point size. `null` enables auto-sizing based on density |

**Sources:** [packages/component/src/lib/embedding_view/embedding_view_config.ts:3-16]()

### Automatic Label Generation

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `autoLabelEnabled` | `boolean` \| `null` | `true` | Enable automatic cluster label generation from text content |
| `autoLabelDensityThreshold` | `number` \| `null` | varies | Density threshold to filter clusters before generating labels (relative to max density) |
| `autoLabelStopWords` | `string[]` \| `null` | NLTK stop words | Stop words to exclude from automatic label generation |

**Sources:** [packages/component/src/lib/embedding_view/embedding_view_config.ts:18-30]()

### Usage in Different Contexts

```mermaid
graph TB
    subgraph "Configuration Contexts"
        CLI_Usage["CLI<br/>--point-size<br/>--stop-words file.csv"]
        React_Usage["React<br/>config prop on<br/>EmbeddingView"]
        Svelte_Usage["Svelte<br/>config prop on<br/>EmbeddingViewMosaic"]
        Widget_Usage["Jupyter Widget<br/>embeddingViewConfig<br/>parameter"]
    end
    
    subgraph "Configuration Objects"
        CLIConfig["make_embedding_atlas_props()<br/>options.py"]
        JSConfig["EmbeddingViewConfig<br/>embedding_view_config.ts"]
    end
    
    subgraph "Runtime Application"
        EmbeddingViewImpl["EmbeddingViewImpl.svelte<br/>Applies config to renderer"]
        Renderer["WebGPU/WebGL2 Renderer<br/>Uses config in shaders"]
    end
    
    CLI_Usage --> CLIConfig
    Widget_Usage --> CLIConfig
    React_Usage --> JSConfig
    Svelte_Usage --> JSConfig
    
    CLIConfig --> EmbeddingViewImpl
    JSConfig --> EmbeddingViewImpl
    EmbeddingViewImpl --> Renderer
```

**CLI Example:**
```bash
embedding-atlas data.parquet --text description \
  --point-size 2.5 \
  --stop-words stopwords.csv \
  --labels labels.csv
```

**JavaScript Example:**
```typescript
<EmbeddingView 
  config={{
    mode: "density",
    colorScheme: "dark",
    minimumDensity: 0.1,
    pointSize: 3.0,
    autoLabelEnabled: true
  }}
/>
```

**Sources:** [packages/backend/embedding_atlas/cli.py:269-285](), [packages/viewer/src/charts/embedding/Embedding.svelte:219-227]()

---

## Downsampling Configuration

Downsampling reduces the number of rendered points for performance while preserving visual quality. The system uses density-aware probabilistic sampling.

### Downsampling Parameters

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `downsampleMaxPoints` | `number` \| `null` | `4000000` | Maximum number of points to render. Points sampled with bias toward sparse regions |
| `downsampleDensityWeight` | `number` \| `null` | `5` | Density weight for downsampling (0-10). Higher values = more aggressive culling in dense areas |

### Downsampling Algorithm

The sampling probability for point `i` is computed as:

```
P(i) = (downsampleMaxPoints / numVisiblePoints) * (2 / (1 + density(i) / maxDensity * downsampleDensityWeight))
```

This formula ensures:
- Sparse regions have higher probability of keeping points
- Dense regions are aggressively downsampled
- Total points stay within `downsampleMaxPoints` limit

```mermaid
graph TB
    subgraph "Downsampling Pipeline"
        Input["All Points in Viewport<br/>visible_count"]
        Pass1["Pass 1: Viewport Culling<br/>downsample_viewport_cull<br/>Lookup density from blur_buffer"]
        Pass2["Pass 2: Density Sampling<br/>downsample_density_sample<br/>Probabilistic acceptance"]
        Output["Accepted Points<br/>point_data[i] >= 0"]
    end
    
    subgraph "GPU Buffers"
        Uniform["downsample_uniforms<br/>render_limit<br/>density_weight<br/>frame_seed"]
        Counters["downsample_counters<br/>visible_count<br/>max_density_fixed"]
        PointData["point_data<br/>density value<br/>>= 0 = accepted<br/>< 0 = rejected"]
    end
    
    Input --> Pass1
    Pass1 --> Pass2
    Pass2 --> Output
    
    Uniform --> Pass1
    Uniform --> Pass2
    Counters --> Pass1
    Counters --> Pass2
    Pass1 --> PointData
    Pass2 --> PointData
```

### GPU Shader Structures

The GPU shader defines downsampling uniforms in WGSL:

**DownsampleUniforms (WGSL):**
```wgsl
struct DownsampleUniforms {
  render_limit: u32,      // downsampleMaxPoints
  frame_seed: u32,        // Deterministic random seed
  density_weight: f32,    // downsampleDensityWeight
  _padding: f32,
}
```

**Configuration in UI:**

The Embedding chart component exposes downsampling controls:

```typescript
// Default values in Embedding.svelte
const defaultDownsampleMaxPoints = 4000000;
const minDownsampleMaxPoints = 50000;

// User can adjust via slider
spec.downsampleMaxPoints  // User-configured value
```

**Sources:** [packages/component/src/lib/embedding_view/embedding_view_config.ts:32-42](), [packages/component/src/lib/webgpu_renderer/downsample.ts:36-40](), [packages/component/src/lib/webgpu_renderer/program.wgsl:29-34](), [packages/component/src/lib/webgpu_renderer/program.wgsl:411-504](), [packages/viewer/src/charts/embedding/Embedding.svelte:63-65]()

---

## Chart Theme Configuration

Theme configuration controls colors, fonts, and visual styling across all chart types.

### ChartTheme Interface

| Property | Type | Description |
|----------|------|-------------|
| `scheme` | `"light"` \| `"dark"` | Base color scheme |
| `interpolate` | `string` \| `string[]` \| `function` | Default interpolation for continuous color scales. Can be d3 interpolator name (e.g., `"viridis"`, `"inferno"`) or custom function |
| `categoryColors` | `string[]` \| `function` | Colors for categorical data. Array of hex colors or function `(count: number) => string[]` |
| `ordinalColors` | `string[]` \| `function` | Colors for ordered categorical data |
| `otherColor` | `string` | Color for the "(other)" category when too many categories exist |
| `nullColor` | `string` | Color for null/NaN/Inf values |
| `embeddingColor` | `string` | Default point/contour color when no category encoding is applied |

### Typography and Layout

| Property | Type | Description |
|----------|------|-------------|
| `labelColor` | `string` | Color for cluster labels |
| `labelFontFamily` | `string` | Font family for labels |
| `labelFontSize` | `number` | Font size for labels (pixels) |
| `labelMaxWidth` | `number` | Maximum width for label text wrapping (pixels) |

### Mark and Grid Colors

| Property | Type | Description |
|----------|------|-------------|
| `markColor` | `string` | Primary color for chart marks (bars, lines) |
| `markColorFade` | `string` | Faded version of mark color for backgrounds |
| `markColorGray` | `string` | Grayscale version of mark color |
| `markColorGrayFade` | `string` | Faded grayscale mark color |
| `ruleColor` | `string` | Color for axis rules |
| `gridColor` | `string` | Color for grid lines |

### Brush Selection Styling

| Property | Type | Description |
|----------|------|-------------|
| `brushBorder` | `string` | Border color for brush selection rectangle |
| `brushBorderBack` | `string` | Back border color (creates double-line effect) |
| `brushFill` | `string` | Fill color for brush selection (typically semi-transparent) |

**Sources:** [packages/viewer/src/charts/common/theme.ts:9-54]()

### Theme Configuration Object

Themes can be customized with scheme-specific overrides:

```typescript
type ChartThemeConfig = Partial<ChartTheme> & {
  light?: Partial<ChartTheme>;
  dark?: Partial<ChartTheme>;
}
```

**Example:**
```typescript
const customTheme: ChartThemeConfig = {
  // Base settings applied to both schemes
  labelFontFamily: "Inter",
  embeddingColor: "#2563eb",
  
  // Light scheme overrides
  light: {
    interpolate: "blues",
    categoryColors: ["#3b82f6", "#10b981", "#f59e0b"],
  },
  
  // Dark scheme overrides
  dark: {
    interpolate: "inferno",
    categoryColors: ["#60a5fa", "#34d399", "#fbbf24"],
  }
}
```

### Default Color Schemes

The system provides default themes for light and dark modes:

```mermaid
graph LR
    subgraph "Default Themes"
        DefaultTheme["defaultTheme<br/>theme.ts::defaultTheme"]
        LightTheme["light<br/>interpolate: pubugn<br/>categoryColors: defaultCategoryColors"]
        DarkTheme["dark<br/>interpolate: inferno<br/>categoryColors: defaultCategoryColors"]
    end
    
    subgraph "Color Interpolators"
        D3Interpolate["d3 interpolators<br/>interpolateTurbo<br/>interpolateViridis<br/>etc."]
        CustomInterpolate["Custom function<br/>(v: number) => string"]
        ArrayInterpolate["Color array<br/>interpolateRgbBasis"]
    end
    
    DefaultTheme --> LightTheme
    DefaultTheme --> DarkTheme
    
    LightTheme --> D3Interpolate
    DarkTheme --> D3Interpolate
    LightTheme --> CustomInterpolate
    DarkTheme --> CustomInterpolate
    LightTheme --> ArrayInterpolate
    DarkTheme --> ArrayInterpolate
```

**Available d3 Interpolators:**
- Sequential: `blues`, `greens`, `reds`, `oranges`, `purples`, `greys`
- Diverging: `brbg`, `piyg`, `prgn`, `puor`, `rdbu`, `rdgy`, `rdylbu`, `rdylgn`, `spectral`
- Cyclical: `rainbow`, `sinebow`
- Perceptual: `viridis`, `inferno`, `magma`, `plasma`, `cividis`, `turbo`
- Multi-hue: `bugn`, `bupu`, `gnbu`, `orrd`, `pubu`, `pubugn`, `purd`, `rdpu`, `ylgn`, `ylgnbu`, `ylorbr`, `ylorrd`

**Sources:** [packages/viewer/src/charts/common/theme.ts:56-182]()

---

## Server and Deployment Configuration

### Server Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `--duckdb` | string | `"server"` | DuckDB connection mode: `"wasm"` (browser), `"server"` (Python backend), or WebSocket URI |
| `--host` | string | `"localhost"` | Host address for the web server |
| `--port` | integer | `5055` | Port number for the web server |
| `--auto-port` / `--no-auto-port` | flag | `True` | Automatically find available port if specified port is in use |
| `--static` | string | auto-detected | Custom path to frontend static files directory |
| `--export-application` | string | `None` | Export visualization as standalone web application to specified ZIP file and exit |

**Example:**
```bash
# Export standalone application
embedding-atlas data.parquet --text description \
  --export-application app.zip

# Custom server configuration
embedding-atlas data.parquet --text description \
  --host 0.0.0.0 \
  --port 8080 \
  --duckdb server
```

**Sources:** [packages/backend/embedding_atlas/cli.py:234-260]()

---

## Advanced Display Configuration

### Point Size Calculation

When `pointSize` is `null`, the system automatically calculates point size based on viewport density:

```mermaid
graph TB
    AutoSize["Automatic Point Sizing"]
    ViewportBounds["Query Viewport<br/>x_min, x_max<br/>y_min, y_max"]
    CountQuery["COUNT(*) in viewport"]
    DensityCalc["density = count / area"]
    SizeCalc["pointSize = f(density)"]
    
    AutoSize --> ViewportBounds
    ViewportBounds --> CountQuery
    CountQuery --> DensityCalc
    DensityCalc --> SizeCalc
    
    Manual["Manual Override<br/>pointSize = user value"]
    
    Config["config.pointSize"]
    Config -->|null| AutoSize
    Config -->|number| Manual
```

**Sources:** [packages/component/src/lib/embedding_view/embedding_view_config.ts:14-16]()

### Label Data Format

Custom labels can be provided via `--labels` CLI option or `labels` prop:

```typescript
interface Label {
  x: number;           // X coordinate
  y: number;           // Y coordinate
  text: string;        // Label text
  level?: number;      // Optional: hierarchy level for multi-scale labels
  priority?: number;   // Optional: display priority
}
```

**CSV Format:**
```csv
x,y,text,level,priority
0.5,0.3,"Cluster A",1,10
-0.2,0.8,"Cluster B",1,8
```

**Sources:** [packages/backend/embedding_atlas/cli.py:281-285](), [packages/backend/embedding_atlas/cli.py:422-425]()

### Stop Words Format

Custom stop words can be provided to exclude common words from automatic label generation:

**CSV Format:**
```csv
word
the
and
or
is
a
```

**Usage:**
```bash
embedding-atlas data.parquet --text description \
  --stop-words stopwords.csv
```

**Sources:** [packages/backend/embedding_atlas/cli.py:275-279](), [packages/backend/embedding_atlas/cli.py:417-420]()

---

## Configuration Flow Diagram

```mermaid
graph TB
    subgraph "Configuration Sources"
        CLI["CLI Arguments<br/>cli.py::main()"]
        PropsAPI["Python API<br/>EmbeddingAtlasWidget<br/>make_embedding_atlas_props"]
        JSProps["JavaScript Props<br/>EmbeddingView<br/>EmbeddingViewMosaic"]
    end
    
    subgraph "Configuration Objects"
        EmbeddingAtlasProps["EmbeddingAtlasProps<br/>data, embeddingViewConfig<br/>chartTheme, labels"]
        EmbeddingViewConfigObj["EmbeddingViewConfig<br/>mode, pointSize<br/>downsampleMaxPoints"]
        ChartThemeConfigObj["ChartThemeConfig<br/>colors, fonts<br/>scheme overrides"]
    end
    
    subgraph "Runtime Application"
        ViewerApp["Viewer.svelte<br/>EmbeddingAtlas.svelte"]
        EmbeddingChart["Embedding.svelte<br/>EmbeddingViewMosaic"]
        RendererConfig["Renderer Configuration<br/>Uniforms, bind groups"]
        GPUShaders["GPU Shaders<br/>program.wgsl"]
    end
    
    CLI --> EmbeddingAtlasProps
    PropsAPI --> EmbeddingAtlasProps
    JSProps --> EmbeddingViewConfigObj
    JSProps --> ChartThemeConfigObj
    
    EmbeddingAtlasProps --> ViewerApp
    EmbeddingViewConfigObj --> EmbeddingChart
    ChartThemeConfigObj --> EmbeddingChart
    
    ViewerApp --> EmbeddingChart
    EmbeddingChart --> RendererConfig
    RendererConfig --> GPUShaders
```

**Sources:** [packages/backend/embedding_atlas/cli.py:287-467](), [packages/viewer/src/charts/embedding/Embedding.svelte:67-227](), [packages/component/src/lib/webgpu_renderer/renderer.ts]()