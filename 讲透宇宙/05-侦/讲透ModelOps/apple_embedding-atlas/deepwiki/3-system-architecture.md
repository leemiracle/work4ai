<!-- source: DeepWiki mcp.deepwiki.com · repo apple/embedding-atlas · page 3 System Architecture · fetched 2026-11-28 -->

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

