<!-- source: DeepWiki mcp.deepwiki.com · repo apple/embedding-atlas · page 6 API Reference · fetched 2026-11-28 -->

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

