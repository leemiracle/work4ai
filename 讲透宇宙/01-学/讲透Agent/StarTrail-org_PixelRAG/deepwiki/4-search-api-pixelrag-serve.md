<!-- source: DeepWiki mcp.deepwiki.com · repo StarTrail-org/PixelRAG · page 4 Search API (pixelrag serve) · fetched 2026-11-13 -->

# Search API (pixelrag serve)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [serve/src/pixelrag_serve/api.py](serve/src/pixelrag_serve/api.py)
- [tests/test_serve_cached_tiles.py](tests/test_serve_cached_tiles.py)
- [tests/test_serve_image_input.py](tests/test_serve_image_input.py)
- [tests/test_serve_ondemand_budget.py](tests/test_serve_ondemand_budget.py)

</details>



The **Search API** in PixelRAG is a FastAPI-based server that exposes visual search functionality over pre-built vector indexes of screenshot tiles. It enables querying both text and image inputs using the `Qwen3-VL-Embedding-2B` embedding model (`serve/src/pixelrag_serve/api.py:1-32]().) supporting multi-modal search scenarios. The server serves relevance-ranked hits from Wikipedia screenshots, news images, or any pre-indexed visual corpus.

---

## Overview

The search server is primarily implemented in `serve/src/pixelrag_serve/api.py`. It loads vector indexes and associated metadata (e.g., article catalog, tile directories) at startup and provides a REST HTTP interface for downstream clients such as the web frontend, Claude agent backend, or evaluation tools (`serve/src/pixelrag_serve/api.py:123-160]().)

Key features include:
- Support for **text**, **image**, or **embedding** queries via the `Query` model (`serve/src/pixelrag_serve/api.py:167-171]().)
- Optional overriding of embedding instructions via `instruction` parameters (`serve/src/pixelrag_serve/api.py:182-182]().)
- Filtering options to exclude Wikipedia meta pages like "Portal:" or "List of" using `_META_RE` (`serve/src/pixelrag_serve/api.py:192-195]().)
- On-demand rendering of missing tiles from Kiwix ZIM archives (`serve/src/pixelrag_serve/render_ondemand.py:1-82]().)
- Per-request tracing using `X-Request-ID` and `ContextVar` (`serve/src/pixelrag_serve/api.py:57-61]().)

The server is invoked via the `pixelrag-serve` CLI, which supports both CPU and CUDA execution (`serve/src/pixelrag_serve/api.py:10-27]().)

Sources: `[serve/src/pixelrag_serve/api.py:1-160]()`, `[serve/src/pixelrag_serve/render_ondemand.py:1-82]()`

---

## Core Concepts

- **`Query`**: Represents a single search intent. It can contain `text`, a base64-encoded `image`, or a pre-computed `embedding` (`serve/src/pixelrag_serve/api.py:167-171]().)
- **`SearchRequest`**: A batch of `Query` objects along with parameters like `n_docs` (number of results), `articles_only` (meta-page filtering), and department restrictions (`serve/src/pixelrag_serve/api.py:173-190]().)
- **`Hit`**: A single search result containing `article_id`, `tile_index`, and `chunk_index` coordinates, as well as retrieval scores (`tests/test_serve_ondemand_budget.py:47-62]().)
- **Backend Abstraction**: Pluggable vector backends in `serve/src/pixelrag_serve/backends.py` supporting FAISS and Qdrant (`serve/src/pixelrag_serve/backends.py:1-50]().)

Sources: `[serve/src/pixelrag_serve/api.py:167-190]()`, `[tests/test_serve_ondemand_budget.py:47-62]()`, `[serve/src/pixelrag_serve/backends.py:1-50]()`

---

## API Server Architecture

The following diagram depicts the logical flow of a search request through the server from input query to vector search and result enrichment:

```mermaid
flowchart TD
  A["ClientHTTPPOST"] --> B["FastAPIApp(api.py)"]
  B --> C["_request_id_middleware"]
  C --> D["_parse_queries"]
  D --> E["VectorBackend.raw_search"]
  E --> F["MetadataEnrichment"]
  F --> G["OnDemandTiles"]
  G --> H["SearchResponse"]
```
Sources: `[serve/src/pixelrag_serve/api.py:123-156]()`, `[serve/src/pixelrag_serve/api.py:213-240]()`

---

## Bridging Natural Language to Code Entity Space: Search Request & Parsing

This diagram maps natural language queries to the Pydantic request models and query parsing functions in `pixelrag_serve`.

```mermaid
flowchart LR
  subgraph "NaturalLanguageSpace"
    NL1["'Find Nikola Tesla'"]
    NL2["'Image of Mars'"]
  end

  subgraph "CodeEntitySpace"
    C1["Query(api.py)"]
    C2["_parse_queries(api.py)"]
    C3["SearchRequest(api.py)"]
  end

  NL1 --> C1
  NL2 --> C1
  C1 --> C3
  C3 --> C2
```
Sources: `[serve/src/pixelrag_serve/api.py:167-190]`, `[tests/test_serve_image_input.py:1-58]()`

---

## Bridging Natural Language to Code Entity Space: Backends & Filtering

This diagram maps retrieval constraints (such as departments and vector IDs) to the backend abstraction layers in `serve/backends.py`.

```mermaid
flowchart LR
  subgraph "NaturalLanguageSpace"
    NL_Dept["'Search physics department'"]
    NL_Recon["'Reconstruct vector ID'"]
  end

  subgraph "CodeEntitySpace"
    CB1["FAISSBackend(backends.py)"]
    CB2["raw_search(backends.py)"]
    CB3["reconstruct(backends.py)"]
    CB4["IDSelector(backends.py)"]
  end

  NL_Dept --> CB1
  CB1 --> CB2
  CB2 --> CB4
  NL_Recon --> CB3
```
Sources: `[serve/src/pixelrag_serve/backends.py:1-150]()`

---

## Request Lifecycle and Tracing

Each incoming HTTP request is wrapped in `_request_id_middleware` (`serve/src/pixelrag_serve/api.py:134-156]().) This middleware:
1. Extracts or generates a unique `req_id`.
2. Sets it in `_request_id_ctx` (`serve/src/pixelrag_serve/api.py:149-149]().)
3. Uses `_RequestIDFilter` to inject the ID into all logs produced during that request's execution (`serve/src/pixelrag_serve/api.py:73-83]().)
4. Returns the ID in the `X-Request-ID` response header (`serve/src/pixelrag_serve/api.py:152-152]().)

Sources: `[serve/src/pixelrag_serve/api.py:57-156]()`

---

## Related Child Pages

This page provides a high-level overview. For implementation details, refer to the following child pages:

- **[API Endpoints Reference](#4.1)**  
  Complete reference for all HTTP endpoints: `POST /search` (query types, filters, response schema), `GET /tile/{article_id}/{tile_index}/{chunk_index}`, `GET /status`, `/health`, `/departments`, and `POST /reconstruct`. Covers `SearchRequest`, `SearchResponse`, `Hit`, `Query` models and input-hardening limits (`tests/test_serve_image_input.py:1-59]().)

- **[On-Demand Tile Rendering](#4.2)**  
  How the serve layer renders tiles on-demand from a Kiwix ZIM archive instead of requiring a pre-materialized tile directory. Covers `render_ondemand.py`, `zim_server.py`, `--render-on-demand`, `--kiwix-url`, render budgets (`tests/test_serve_ondemand_budget.py:1-125]().) and the render queue.

- **[Vector Backends and Department Filtering](#4.3)**  
  `serve/backends.py` abstraction over FAISS and Qdrant: `raw_search`, `reconstruct`, `IDSelector` vs payload filters, scalar quantization, and the department pre-filter / `articles_only` meta-page filtering behavior (`serve/src/pixelrag_serve/api.py:184-189]().)

Sources: `[tests/test_serve_image_input.py:1-59]`, `[tests/test_serve_ondemand_budget.py:1-125]`, `[serve/src/pixelrag_serve/api.py:184-189]()`

---

## Summary

- **Server**: FastAPI implementation in `api.py` (`serve/src/pixelrag_serve/api.py:123-124]().)
- **Model**: `Qwen3-VL-Embedding-2B` for multi-modal embedding (`serve/src/pixelrag_serve/api.py:16-25]().)
- **Index**: FAISS or Qdrant via `serve/backends.py`.
- **Storage**: Supports pre-materialized tiles or lazy on-demand rendering via `render_ondemand.py` (`serve/src/pixelrag_serve/render_ondemand.py:1-82]().)

**Sources:**
`[serve/src/pixelrag_serve/api.py:1-240]()`, `[serve/src/pixelrag_serve/render_ondemand.py:1-82]()`, `[serve/src/pixelrag_serve/backends.py:1-150]()`, `[tests/test_serve_image_input.py:1-58]()`, `[tests/test_serve_ondemand_budget.py:1-124]()`

---

