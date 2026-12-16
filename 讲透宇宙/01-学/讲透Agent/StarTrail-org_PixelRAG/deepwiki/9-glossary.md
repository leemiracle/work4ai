<!-- source: DeepWiki mcp.deepwiki.com · repo StarTrail-org/PixelRAG · page 9 Glossary · fetched 2026-11-13 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [demos/quickstart.ipynb](demos/quickstart.ipynb)
- [eval/README.md](eval/README.md)
- [eval/lib/model_config.py](eval/lib/model_config.py)
- [eval/run_bench.py](eval/run_bench.py)
- [index/src/pixelrag_index/pipelines.py](index/src/pixelrag_index/pipelines.py)
- [render/src/pixelrag_render/backends/cdp.py](render/src/pixelrag_render/backends/cdp.py)
- [render/src/pixelrag_render/backends/fast_cdp.py](render/src/pixelrag_render/backends/fast_cdp.py)
- [serve/src/pixelrag_serve/api.py](serve/src/pixelrag_serve/api.py)
- [tests/test_cheaperinference_client.py](tests/test_cheaperinference_client.py)
- [tests/test_eval_model_config.py](tests/test_eval_model_config.py)
- [tests/test_incremental_rerun.py](tests/test_incremental_rerun.py)
- [tests/test_local_image_orientation.py](tests/test_local_image_orientation.py)
- [tests/test_minimax_client.py](tests/test_minimax_client.py)
- [tests/test_serve_cached_tiles.py](tests/test_serve_cached_tiles.py)
- [tests/test_serve_image_input.py](tests/test_serve_image_input.py)
- [tests/test_serve_ondemand_budget.py](tests/test_serve_ondemand_budget.py)
- [train/README.md](train/README.md)

</details>



This page defines key terms, abbreviations, and concepts specific to the PixelRAG codebase. It provides an onboarding engineer with a comprehensive understanding of the system's terminology, linking concepts directly to their implementation.

## Purpose and Scope
The PixelRAG glossary consolidates codebase-specific jargon, runtime flags, file layouts, and algorithmic paradigms. Every entry maps directly to implementation symbols in the repository to serve as a reference during onboarding and development.

Sources: [README.md:1-21]()

---

## Core Concepts and Architecture

### Tile
An image generated from a web page, document, or PDF by the rendering subsystem. Typically standardized at 875px width and vertically tiled into heights up to 8192px (`VIEWPORT_W`, `TILE_HEIGHT`).
Sources: [render/src/pixelrag_render/backends/cdp.py:43-44](), [render/src/pixelrag_render/backends/fast_cdp.py:42-43]()

### Chunk
The atomic unit of embedding and retrieval. An 8192px tile is split into smaller vertical strips or overlapping regions (e.g., 1024px chunks) to bound visual token counts and enhance fine-grained similarity matching.
Sources: [index/src/pixelrag_index/pipelines.py:127-170]()

### `article_id`
A string-formatted unique identifier assigned to each source document during ingestion, serving as the primary key linking vector search hits back to metadata and stored tiles.
Sources: [index/src/pixelrag_index/pipelines.py:140-149]()

### Department
A hierarchical category derived from the relative path of local document sources (the first sub-directory under the source root), used to pre-filter search queries via FAISS `IDSelector` or Qdrant filters.
Sources: [index/src/pixelrag_index/pipelines.py:65-86](), [serve/src/pixelrag_serve/api.py:185-189]()

Sources: [README.md:63-68](), [index/src/pixelrag_index/pipelines.py:65-149]()

---

## Rendering and Protocol Terms

### CDP (Chrome DevTools Protocol)
The native protocol used by `pixelshot` to communicate directly with a headless Chrome instance via WebSockets, bypassing Playwright overhead.
Sources: [render/src/pixelrag_render/backends/cdp.py:1-15]()

### Turbo Capture (`rawFilePath`)
An optimized capture path leveraging a custom-patched Chromium binary (`headless_shell`) that instructs Chrome to write raw BGRA frame data directly to shared memory (`/dev/shm`), decoupling capture speed from synchronous PNG/JPEG serialization.
Sources: [render/src/pixelrag_render/backends/cdp.py:6-10](), [render/src/pixelrag_render/backends/fast_cdp.py:1-20]()

### ZIM / Kiwix
Compressed archive formats storing offline Wikipedia dumps and web archives, supported natively via streaming and on-demand rendering backends during indexing and serve-time reconstruction.
Sources: [eval/README.md:80-94]()

Sources: [render/src/pixelrag_render/backends/cdp.py:1-20](), [render/src/pixelrag_render/backends/fast_cdp.py:1-20]()

---

## Indexing and Retrieval Parameters

### `nlist` / `nprobe`
FAISS index configuration parameters where `nlist` defines the number of Voronoi cells (clusters) constructed during index building (`build-index`), and `nprobe` controls how many centroids are searched at query time to balance recall and latency.
Sources: [eval/README.md:28-35]()

### GradCache
Gradient Caching technique used to train large vision-language embedding models (such as `Qwen3-VL-Embedding-2B`) with large effective batch sizes by splitting batches into micro-batches for forward passes before aggregating gradients.
Sources: [train/README.md:7-13]()

Sources: [index/src/pixelrag_index/pipelines.py:1-12](), [train/README.md:7-13]()

---

## Agentic and Operational Concepts

### ReAct (Reason + Act)
An agent execution loop pattern implemented in the evaluation and chat harnesses where the model alternates between reasoning about missing information and executing tools (such as visual search or tile fetching).
Sources: [eval/run_bench.py:1-20]()

### MCP Tool (Model Context Protocol)
A structured tool definition standard utilized by Claude and agent plugins (`pixelbrowse`) to invoke local CLI commands (`pixelshot`) or APIs without maintaining a heavy server architecture.
Sources: [README.md:70-95]()

### Blue-Green Deployment
A zero-downtime production release strategy implemented via systemd service pairs (`pixelrag-api.service` and `-green`) orchestrated by `api-switch.sh` and Nginx upstream reconfiguration.
Sources: [README.md:1-21]()

Sources: [eval/run_bench.py:1-20](), [README.md:70-95]()

---

## Diagrams

### Natural Language Space to Code Entity Space: Retrieval & Glossary Mapping
This diagram maps abstract glossary terms (such as Query, Tile, and Index) to concrete classes and runtime components in the serving and embedding pipelines.

```mermaid
graph LR
    subgraph "Natural Language Space"
        NLQuery[""What is the capital of France?""]
        NLVisual[""Visual Evidence / Screenshot""]
    end

    subgraph "Code Entity Space"
        Req["SearchRequest (class)"]
        QueryModel["Query (class)"]
        EmbedAPI["Qwen3-VL-Embedding-2B"]
        FAISSIdx["faiss.IndexIVFFlat"]
        HitModel["Hit (class)"]
    end

    NLQuery --> Req
    NLVisual --> Req
    Req --> QueryModel
    QueryModel --> EmbedAPI
    EmbedAPI --> FAISSIdx
    FAISSIdx --> HitModel
```
Sources: [serve/src/pixelrag_serve/api.py:167-190]()

### Data Flow: Pipeline Terminology Lifecycle
This diagram illustrates how raw documents flow through rendering (tiles), chunking, embedding, and indexing phases.

```mermaid
graph TD
    subgraph "Ingestion & Rendering"
        SourceDoc["Document Source"]
        Renderer["pixelshot / render_urls"]
        TileDir["*.png.tiles (Tiles)"]
    end

    subgraph "Embedding & Storage"
        Chunker["chunk_article"]
        Embedder["Embedder (NPZ Shards)"]
        IndexBuilder["build-index (FAISS)"]
    end

    SourceDoc --> Renderer
    Renderer --> TileDir
    TileDir --> Chunker
    Chunker --> Embedder
    Embedder --> IndexBuilder
```
Sources: [index/src/pixelrag_index/pipelines.py:88-170]()