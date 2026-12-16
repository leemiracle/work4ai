# Page: PixelRAG Overview

# PixelRAG Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [README.md](README.md)
- [assets/pixelrag-paper.pdf](assets/pixelrag-paper.pdf)
- [demos/quickstart.ipynb](demos/quickstart.ipynb)
- [pyproject.toml](pyproject.toml)
- [tests/test_local_source_text.py](tests/test_local_source_text.py)
- [train/README.md](train/README.md)
- [uv.lock](uv.lock)

</details>



PixelRAG is a high-performance system for **Visual Retrieval-Augmented Generation (RAG)** that processes documents as screenshots rather than plain text [README.md:65-68](). By capturing web pages, PDFs, and images as visual tiles, the system preserves vital spatial and structural context—such as tables, charts, infographics, and complex multi-column layouts—that traditional HTML-to-text parsing typically discards [README.md:65-68, 108-117]().

This page provides a high-level introduction to PixelRAG, its core visual RAG paradigm, and how its major subsystems integrate. For deep dives into specific components, refer to the linked child sections.

## The Core Visual RAG Concept

In standard text-based RAG pipelines, web pages or documents are stripped of their styling and layout, converted to text streams, and chunked. This leads to information loss when answers depend on visual placement or tabular alignment [README.md:108-117](). PixelRAG solves this by rendering documents directly into **screenshot tiles**, embedding them via a specialized Vision-Language model (`Qwen3-VL-Embedding-2B`), and indexing them for direct visual retrieval [README.md:115-121]().

```mermaid
graph TD
    subgraph "Text-based RAG"
        Doc[Document] --> Parse["Parse to Text"]
        Parse --> Chunks[Text Chunks]
        Chunks --> TextIndex["Index Text"]
        TextIndex --> RetrieveTxt["Retrieve Text"]
        RetrieveTxt --> ReaderTxt[Reader Model]
        ReaderTxt --> AnswerTxt[Answer with Lost Context]
        Parse -- "Loses tables & charts" --> Chunks
    end

    subgraph "PixelRAG (Visual RAG)"
        DocV[Document] --> Render["pixelrag_render.render:main"]
        Render --> Tiles[Screenshot Tiles]
        Tiles --> Embed["pixelrag_embed (Qwen3-VL-Embedding)"]
        Embed --> Index["FAISS Vector Index"]
        Index --> RetrieveImg["Retrieve Tiles"]
        RetrieveImg --> ReaderImg[Reader Model]
        ReaderImg --> AnswerImg[Answer with Rich Visual Context]
        Render -- "Preserves layout & visuals" --> Tiles
    end
```
**Diagram 1: Visual RAG vs. Text-based RAG Pipeline**  
Sources: [README.md:108-121](), [pyproject.toml:81-84]()

## Major Subsystems

PixelRAG is architected as a modular suite of stages managed via unified CLI interfaces (`pixelshot` and `pixelrag`) [README.md:124-136]().

*   **Rendering Pipeline (`pixelshot`)**: Converts URLs, local HTML files, and PDFs into tiled JPEG screenshot sequences using Playwright, CDP, or a custom turbo backend [README.md:129]().
*   **Embedding and Indexing Pipeline**: Splits tiles into manageable segments (`pixelrag chunk`), computes dense vector representations via `Qwen3-VL-Embedding-2B` (`pixelrag embed`), and builds highly optimized FAISS IVF/IVFPQ indices (`pixelrag build-index` / `pixelrag index`) [README.md:130-131]().
*   **Search API (`pixelrag serve`)**: Exposes a FastAPI-based high-throughput search server supporting both text and image queries against pre-built or custom vector indices [README.md:132]().
*   **Web Frontend & Agent**: A Next.js web application paired with an agentic backend that provides interactive visual search, chat interfaces, and tool integration (e.g., the `pixelbrowse` Claude Code skill) [README.md:70-106]()
*   **Model Training & Evaluation**: PyTorch/PEFT fine-tuning recipes, SFT data generation pipelines, and retrieval evaluation harnesses [train/README.md:1-45]().

## Code Entity Architecture

The following diagram maps the natural language subsystems of PixelRAG to their exact codebase entities, package paths, and command entrypoints.

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NS_Render["Render Document"]
        NS_Chunk["Chunk Tiles"]
        NS_Embed["Embed Images"]
        NS_Index["Build Index"]
        NS_Serve["Search API"]
        NS_Agent["Chat & UI"]
    end

    subgraph "CodeEntitySpace"
        CE_Render["render/src/pixelrag_render/render.py<br/>pixelshot = pixelrag_render.render:main"]
        CE_Chunk["src/pixelrag/cli.py<br/>pixelrag chunk"]
        CE_Embed["embed/src/pixelrag_embed/<br/>pixelrag embed"]
        CE_Index["index/src/pixelrag_index/<br/>pixelrag build-index"]
        CE_Serve["serve/src/pixelrag_serve/api.py<br/>pixelrag serve"]
        CE_Agent["web/app/api/chat/route.ts<br/>agent-server.mjs"]
    end

    NS_Render --> CE_Render
    NS_Chunk --> CE_Chunk
    NS_Embed --> CE_Embed
    NS_Index --> CE_Index
    NS_Serve --> CE_Serve
    NS_Agent --> CE_Agent
```
**Diagram 2: Bridging Natural Language Space to Code Entity Space**  
Sources: [pyproject.toml:81-84](), [README.md:124-136]()

## Navigation and Child Pages

For detailed documentation on specific subsystems, please proceed to the child sections:

*   **[Getting Started](#1.1)** — Step-by-step guide covering repository cloning, `uv` dependency management, optional package extras (`embed`, `serve`, `index`, `qdrant`, `gpu`), running the quickstart notebook, and utilizing the `pixelshot` and `pixelrag` CLIs [README.md:39-61]().
*   **[Architecture Overview](#1.2)** — Comprehensive diagram and narrative of the end-to-end pipeline (`Render → Chunk → Embed → Index → Serve → Web UI → Agent`), tracking data flow through `src/`, `render/`, `embed/`, `index/`, `serve/`, and `web/` [README.md:115-136]().
*   **[Demos and Examples](#1.3)** — Tour of the `demos/` directory, including `quickstart.ipynb`, the concurrent `parallel_search` project, and end-to-end rendering scripts [README.md:59-61]().

Sources: [README.md:39-136](), [pyproject.toml:1-101](), [train/README.md:1-50]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [README.md](README.md)
- [demos/quickstart.ipynb](demos/quickstart.ipynb)
- [pyproject.toml](pyproject.toml)
- [tests/test_cli.py](tests/test_cli.py)
- [tests/test_local_source_text.py](tests/test_local_source_text.py)
- [train/README.md](train/README.md)
- [uv.lock](uv.lock)

</details>



This page provides a step-by-step technical guide for new contributors and users to initialize the PixelRAG codebase. It covers cloning the repository, managing dependencies with `uv` [pyproject.toml:115-118](), installing optional functional extras [pyproject.toml:33-66](), running the interactive quickstart notebook [demos/quickstart.ipynb:1-43](), and utilizing the two primary command-line interfaces: `pixelshot` and `pixelrag` [pyproject.toml:81-84]().

Sources: `README.md:1-20`, `pyproject.toml:1-118`, `demos/quickstart.ipynb:1-43`

## 1. Cloning the Repository

To acquire the source code, clone the PixelRAG repository using Git:

```bash
git clone https://github.com/StarTrail-org/PixelRAG.git
cd PixelRAG
```

Sources: `README.md:1-20`

## 2. Installing Dependencies with `uv`

PixelRAG uses `uv` for fast and reproducible environment provisioning. The exact dependency graph is locked in `uv.lock` [uv.lock:1-13](). The core package distribution is kept lightweight by excluding heavy machine learning libraries (such as `torch` and `faiss`) from the default installation [pyproject.toml:15-17]().

To install the core light environment (supporting rendering and basic CLI operations):

```bash
pip install uv
uv sync
```

### Optional Extras

Heavy components are modularized into optional dependency extras defined in `pyproject.toml` [pyproject.toml:33-66]():

| Extra Name | Key Dependencies | Associated Subsystem / Module |
| :--- | :--- | :--- |
| `embed` | `torch`, `transformers`, `faiss-cpu` | `pixelrag_embed` |
| `serve` | `fastapi`, `uvicorn`, `qwen-vl-utils` | `pixelrag_serve` |
| `index` | `pixelrag[embed]`, `markdown` | `pixelrag_index` |
| `qdrant` | `qdrant-client` | Qdrant vector backend |
| `gpu` | `faiss-gpu-cu12` (Linux) | GPU-accelerated FAISS search |
| `playwright` | `playwright` | Alternate rendering backend |
| `pdf` | `pdf2image` | PDF conversion utilities |
| `kiwix` | `libzim` | On-demand ZIM archive rendering |
| `distributed`| `boto3` | AWS S3 coordinator support |
| `eval` | `pandas`, `datasets`, `openai` | Evaluation harness |
| `dev` | `pytest`, `httpx` | Test suite environment |

For instance, to install all core and embedding capabilities:

```bash
uv pip install -e ".[embed]"
```

> **Note on Training:** The model training subsystem located in `train/` functions as an isolated `uv` workspace project with pinned strict versions (`torch==2.9.1+cu129`, `transformers==4.57.1`) [train/README.md:98-113](). It must be invoked from within its own directory [train/README.md:111]().

Sources: `pyproject.toml:15-79`, `train/README.md:98-113`, `README.md:122-133`

## 3. Running the Quickstart Notebook

The interactive guide `demos/quickstart.ipynb` demonstrates rendering documents into screenshot tiles and querying visual indexes [demos/quickstart.ipynb:1-53](). 

You can launch it inside Google Colab using the badge in the repository root [README.md:59-61](), or execute it locally:

```bash
pip install jupyter
jupyter notebook demos/quickstart.ipynb
```

The setup cell automatically detects Linux environments and installs required headless Chrome shared libraries (such as `libnss3`, `libgbm1`, and `libasound2`) [demos/quickstart.ipynb:26-43]().

Sources: `README.md:59-61`, `demos/quickstart.ipynb:26-43`

## 4. The Two CLIs: `pixelshot` and `pixelrag`

PixelRAG exposes two standalone entry points configured in `pyproject.toml` [pyproject.toml:81-84](): `pixelshot` for document capture and `pixelrag` for pipeline orchestration.

### 4.1. `pixelshot` (Rendering Pipeline Entrypoint)

The `pixelshot` script maps directly to `pixelrag_render.render:main` [pyproject.toml:82]() and drives the websocket CDP backend (`pixelrag_render.backends.websocket`) to capture web pages or local documents into tiled JPEGs [tests/test_cli.py:28-64]().

```bash
pixelshot https://en.wikipedia.org/wiki/Python --output ./tiles
```

Title: "pixelshot CLI Execution Architecture"
```mermaid
graph TD
    CLI["pixelshot script \n (pixelrag_render.render:main)"] --> MOD["Render Module \n (pixelrag_render.render)"]
    MOD --> BACKEND["CDP Websocket Backend \n (pixelrag_render.backends.websocket)"]
    BACKEND --> CHROME["Headless Chrome / Playwright"]
    CHROME --> TILES["Output Tile Directory \n (tile_0000.jpg)"]
```
Sources: `pyproject.toml:82`, `tests/test_cli.py:28-64`, `demos/quickstart.ipynb:72-90`

### 4.2. `pixelrag` (Umbrella Pipeline CLI)

The `pixelrag` script maps to `pixelrag.cli:main` [pyproject.toml:83]() and dynamically dispatches subcommands across different internal modules [tests/test_cli.py:79-129]().

**Core Subcommands:**
*   `chunk`: Splits vertical tiles into bounded sub-images.
*   `embed`: Invokes `pixelrag_embed` to compute embeddings via `Qwen3-VL-Embedding-2B`.
*   `build-index`: Aggregates embeddings into FAISS or Qdrant vector spaces.
*   `index`: Executes end-to-end document ingestion through source adapters (`pixelrag_index.sources`) [tests/test_local_source_text.py:22-31]().
*   `serve`: Boots the FastAPI server (`pixelrag_serve`) for HTTP-based retrieval [pyproject.toml:40-49]().

Title: "pixelrag Umbrella CLI Dispatcher Mapping"
```mermaid
graph TD
    UMBRELLA["pixelrag CLI \n (pixelrag.cli:main)"] --> CHUNK["chunk subcommand"]
    UMBRELLA --> EMBED["embed subcommand \n (pixelrag_embed)"]
    UMBRELLA --> BUILD["build-index subcommand \n (pixelrag_index)"]
    UMBRELLA --> INDEX["index subcommand \n (pixelrag_index.sources.local)"]
    UMBRELLA --> SERVE["serve subcommand \n (pixelrag_serve.api)"]
    
    SERVE --> API["FastAPI Endpoint \n (/search)"]
```
Sources: `pyproject.toml:83`, `tests/test_cli.py:79-130`, `src/pixelrag/cli.py`

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [README.md](README.md)
- [demos/quickstart.ipynb](demos/quickstart.ipynb)
- [index/src/pixelrag_index/pipelines.py](index/src/pixelrag_index/pipelines.py)
- [pyproject.toml](pyproject.toml)
- [tests/test_incremental_rerun.py](tests/test_incremental_rerun.py)
- [tests/test_local_image_orientation.py](tests/test_local_image_orientation.py)
- [tests/test_local_source_text.py](tests/test_local_source_text.py)
- [train/README.md](train/README.md)
- [uv.lock](uv.lock)

</details>



This page provides a comprehensive overview of the PixelRAG pipeline, detailing each stage from document rendering to agent interaction. It explains how data flows between components, identifies key packages and modules involved, and illustrates the architecture with Mermaid diagrams.

## PixelRAG Pipeline Overview

The PixelRAG system processes documents through a series of stages to enable visual Retrieval-Augmented Generation. The core idea is to convert documents into visual representations (screenshots), embed these visuals into a vector space, index them for efficient retrieval, and then serve these visual chunks to a language model agent.

The main stages are:
1.  **Render**: Converts various document types (URLs, PDFs, local files) into tiled JPEG screenshots.
2.  **Chunk**: Splits large rendered tiles into smaller, manageable chunks.
3.  **Embed**: Generates vector embeddings for these visual chunks using a specialized vision-language model.
4.  **Index**: Organizes the embeddings into a searchable FAISS index.
5.  **Serve**: Provides an HTTP API for searching the FAISS index and retrieving visual chunks.
6.  **Web UI**: A Next.js frontend for user interaction, including search and chat.
7.  **Agent**: An LLM agent (e.g., Claude) that uses the search API as a tool to answer queries based on visual information.

The `pixelrag` command-line interface orchestrates most of these stages via `pixelrag index` [index/src/pixelrag_index/pipelines.py:14-18](), while `pixelshot` handles the rendering, and the web UI and agent operate independently.

### High-Level Data Flow

```mermaid
graph TD
    subgraph "Document Ingestion"
        A["Document (URL, PDF, HTML)"] --> B["Render: pixelshot"]
        B --> C["Tiled JPEG Screenshots"]
    end

    subgraph "Vectorization and Indexing"
        C --> D["Chunk: pixelrag chunk"]
        D --> E["Visual Chunks"]
        E --> F["Embed: pixelrag embed"]
        F --> G["Vector Embeddings (.npz)"]
        G --> H["Index: pixelrag build-index"]
        H --> I["FAISS Vector Index"]
    end

    subgraph "Retrieval and Interaction"
        I --> J["Serve: pixelrag serve"]
        J -- "HTTP API" --> K["Web UI"]
        J -- "HTTP API" --> L["Agent"]
        K --> M["User"]
        L --> M
    end
```
**Diagram: PixelRAG End-to-End Pipeline**
Sources: [README.md:115-120](), [index/src/pixelrag_index/pipelines.py:17-18]()

## 1. Render Stage (`pixelshot`)

The first step is to convert various document formats into a standardized visual representation: tiled JPEG screenshots. This is handled by the `pixelshot` command-line tool.

### Implementation Details

The `pixelshot` tool uses browser automation (specifically, the Chrome DevTools Protocol or Playwright) to render web pages. For PDFs, it uses a dedicated backend. It captures full-page screenshots and then tiles them into smaller JPEG images.

-   **Input**: URLs (http/https), local HTML files, PDF files.
-   **Output**: A directory structure containing JPEG tiles and a `tiles.json` manifest. [render/src/pixelrag_render/backends/pdf.py:59-60]()
-   **PDF Backend**: Uses `pdf2image` to convert pages to JPEG. Each page is treated as a natural semantic unit and saved as a tile. [render/src/pixelrag_render/backends/pdf.py:16-42]()
-   **Manifests**: Generates `tiles.json` for general tile info and `chunks.json` to inform the next stage about semantic units. [render/src/pixelrag_render/backends/pdf.py:106-128]()

### Example Usage

```bash
pixelshot https://en.wikipedia.org/wiki/Python --output ./tiles
```
Sources: [README.md:47](), [render/src/pixelrag_render/backends/pdf.py:1-23](), [index/src/pixelrag_index/pipelines.py:43-47]()

## 2. Chunk Stage (`pixelrag chunk`)

After rendering, large tiles (often 8192px height) are divided into smaller chunks, typically 1024px in height. This improves embedding throughput by reducing visual token counts. [embed/src/pixelrag_embed/embed.py:13-17]()

-   **Input**: Directories of JPEG tiles.
-   **Output**: `chunks.json` manifest describing the offset and dimensions of each 1024px strip. [embed/src/pixelrag_embed/embed.py:14-15]()
-   **Execution**: Triggered via `python -m pixelrag_embed.chunk`. [index/src/pixelrag_index/pipelines.py:129]()

Sources: [embed/src/pixelrag_embed/embed.py:13-17](), [index/src/pixelrag_index/pipelines.py:123-136]()

## 3. Embed Stage (`pixelrag embed`)

This stage takes the visual chunks and converts them into high-dimensional vector embeddings capturing visual and semantic content.

-   **Model**: Defaults to `Qwen/Qwen3-VL-Embedding-2B`. [embed/src/pixelrag_embed/embed_cpu.py:202]()
-   **Backends**: 
    *   **GPU**: Uses `vLLM` or `sglang` for high-throughput batching. [embed/src/pixelrag_embed/embed.py:24-25]()
    *   **Local**: Uses `transformers` on CPU or Apple MPS for accessibility. [embed/src/pixelrag_embed/embed_cpu.py:2-15]()
-   **Output**: `.npz` files containing `embeddings` (float16), `article_ids`, `tile_indices`, and `chunk_indices`. [embed/src/pixelrag_embed/embed.py:27-41]()

Sources: [embed/src/pixelrag_embed/embed.py:1-41](), [embed/src/pixelrag_embed/embed_cpu.py:1-15](), [index/src/pixelrag_index/pipelines.py:138-172]()

## 4. Index Stage (`pixelrag build-index`)

Organizes the embeddings into a searchable FAISS index.

-   **FAISS Type**: Uses an IVF (Inverted File) index. [index/src/pixelrag_index/pipelines.py:182]()
-   **Optimization**: Auto-adjusts `nlist` based on the total number of vectors (e.g., `total_vectors // 40`). [index/src/pixelrag_index/pipelines.py:182]()
-   **Metadata**: Saves an `articles.json` mapping to link search hits back to titles and URLs. [index/src/pixelrag_index/pipelines.py:106-118]()

Sources: [index/src/pixelrag_index/pipelines.py:174-205]()

## 5. Serve Stage (`pixelrag serve`)

Provides a FastAPI-based HTTP API for searching the index and retrieving visual chunks.

-   **Framework**: FastAPI. [serve/src/pixelrag_serve/api.py:92]()
-   **Search Types**: Supports text queries (embedded on-the-fly) or direct image/vector queries. [serve/src/pixelrag_serve/api.py:142-150]()
-   **Response**: Returns `SearchResponse` containing `Hit` objects with article metadata and visual coordinates. [serve/src/pixelrag_serve/api.py:168-183]()

Sources: [serve/src/pixelrag_serve/api.py:1-183](), [README.md:120]()

## Code Entity Relationship

The following diagrams map the logical pipeline stages to specific Python classes, modules, and functions within the codebase, bridging natural language spaces to code entity spaces.

### Pipeline to Code Entity Mapping

```mermaid
graph LR
    subgraph "pixelrag_index.pipelines.build"
        direction TB
        S1["render_urls / render_pdf"]
        S2["pixelrag_embed.chunk"]
        S3["pixelrag_embed.embed / embed_cpu"]
        S4["pixelrag_embed.index build"]
        
        S1 --> S2 --> S3 --> S4
    end

    subgraph "pixelrag_serve.api"
        direction TB
        App["FastAPI app"]
        Search["POST /search"]
        Tile["GET /tile/{id}/{t}/{c}"]
        
        App --> Search
        App --> Tile
    end

    S4 -- "FAISS Index" --> App
```
**Diagram: Pipeline to Code Entity Mapping**
Sources: [index/src/pixelrag_index/pipelines.py:14-205](), [serve/src/pixelrag_serve/api.py:1-183]()

### Service and Ingestion Subsystems

```mermaid
graph TD
    subgraph "render/src/pixelrag_render"
        R["render.py:render_urls"] --> B["backends/cdp.py"]
        R --> P["backends/pdf.py"]
    end

    subgraph "index/src/pixelrag_index"
        I["pipelines.py:build"] --> Src["sources/local.py:LocalSource"]
        I --> SrcW["sources/web.py:WebSource"]
    end

    subgraph "serve/src/pixelrag_serve"
        API["api.py:search_endpoint"] --> BE["backends.py:FAISSBackend"]
    end

    R --> I
    I --> API
```
**Diagram: Subsystem Code Entities**
Sources: [render/src/pixelrag_render/render.py:1-50](), [index/src/pixelrag_index/pipelines.py:127-172](), [serve/src/pixelrag_serve/api.py:90-150]()

## Deployment and Package Structure

PixelRAG is structured as a modular project with optional dependencies to keep the core installation light.

| Package | Role | Key Files |
| :--- | :--- | :--- |
| `pixelrag` | Umbrella CLI & core | `src/pixelrag/cli.py` |
| `pixelrag-render` | `pixelshot` engine | `render/src/pixelrag_render/render.py` |
| `pixelrag-embed` | Embedding & FAISS logic | `embed/src/pixelrag_embed/embed.py` |
| `pixelrag-index` | Pipeline orchestration | `index/src/pixelrag_index/pipelines.py` |
| `pixelrag-serve` | Search API server | `serve/src/pixelrag_serve/api.py` |

Sources: [pyproject.toml:78-84](), [README.md:115-120]()

---

# Page: Demos and Examples

# Demos and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [demos/parallel_search/.gitignore](demos/parallel_search/.gitignore)
- [demos/parallel_search/README.md](demos/parallel_search/README.md)
- [demos/parallel_search/pyproject.toml](demos/parallel_search/pyproject.toml)
- [demos/parallel_search/run.py](demos/parallel_search/run.py)
- [demos/parallel_search/test_run.py](demos/parallel_search/test_run.py)
- [demos/parallel_search/uv.lock](demos/parallel_search/uv.lock)
- [demos/quickstart.ipynb](demos/quickstart.ipynb)
- [train/README.md](train/README.md)

</details>



### Purpose and Scope

This page provides a comprehensive technical tour of the `demos/` directory in the PixelRAG codebase. It covers the interactive Jupyter quickstart notebook (`quickstart.ipynb`) and the standalone, concurrent search implementation (`parallel_search/`) which features its own isolated `uv` project. It details the underlying data flows, key functions, MCP protocol integration, and renderer handoffs.

Sources: `README.md:59-61`, `demos/quickstart.ipynb:1-17`, `demos/parallel_search/README.md:1-46`

---

## 1. Quickstart Notebook (`quickstart.ipynb`)

The `demos/quickstart.ipynb` notebook serves as an introductory, executable tutorial demonstrating how to render web documents into screenshot tiles and query them. 

### Implementation and Data Flow

The notebook executes a sequence of cells that:
1. Installs the `pixelrag` package dynamically via `%pip install -q pixelrag` [demos/quickstart.ipynb:29-29]().
2. Conditionally provisions system-level Chrome dependencies (`libnss3`, `libatk-bridge2.0-0`, `libgbm1`, etc.) when running on Linux virtual environments [demos/quickstart.ipynb:35-41]().
3. Invokes the rendering subsystem to capture web pages into tiled JPEG screenshots using `pixelrag_render.render:render_urls` [demos/quickstart.ipynb:67-91]().

```mermaid
graph TD
    A["ColabNotebook"] --> B["EnvironmentBootstrap"]
    B --> C["AptGetDependencies"]
    B --> D["PixelRagPipInstall"]
    D --> E["PixelShotRenderer"]
    E --> F["pixelrag_render.render:render_urls"]
    F --> G["TileOutputDirectory"]

    style A fill:#none,stroke:#333,stroke-width:2px
    style F fill:#none,stroke:#333,stroke-width:2px
```
*Diagram 1: Natural Language Space to Code Entity Space mapping for the Quickstart rendering pipeline.*

Sources: `demos/quickstart.ipynb:1-235`, `README.md:59-61`

---

## 2. Parallel Search Demo (`parallel_search/`)

The `demos/parallel_search/` directory contains an isolated sub-project demonstrating how to discover web pages beyond PixelRAG's pre-built Wikipedia index using the anonymous Parallel Model Context Protocol (MCP) server, and subsequently hand off those URLs to PixelRAG's rendering pipeline.

### Project Structure and Dependencies

The sub-project maintains its own dependency declarations via `pyproject.toml` [demos/parallel_search/pyproject.toml:1-11]() and `uv.lock` [demos/parallel_search/uv.lock:1-10](), pinning dependencies such as `mcp>=1.26,<2` and `httpx>=0.28,<1`, while linking `pixelrag` back to the repository root:

```toml
[project]
name = "pixelrag-parallel-search-demo"
version = "0.1.0"
requires-python = ">=3.12"
dependencies = ["pixelrag", "mcp>=1.26,<2", "httpx>=0.28,<1"]

[tool.uv.sources]
pixelrag = { path = "../.." }
```
Sources: `demos/parallel_search/pyproject.toml:1-12`, `demos/parallel_search/uv.lock:1-10`

### Core Functions and MCP Client Workflow

The execution logic resides in `demos/parallel_search/run.py` [demos/parallel_search/run.py:1-175](). The workflow connects to `https://search.parallel.ai/mcp` over Streamable HTTP, initializes an MCP session, and executes `web_search` and `web_fetch` tool calls.

- `tool_data()` [demos/parallel_search/run.py:19-34](): Validates tool execution error states and extracts structured or JSON-encoded text blocks from MCP responses.
- `select_results()` [demos/parallel_search/run.py:36-50](): Filters raw search hits, ensuring only distinct `http` or `https` pages without embedded credentials are retained up to a specified limit.
- `search_pages()` [demos/parallel_search/run.py:53-107](): Asynchronously sets up an `httpx.AsyncClient` with `streamable_http_client` [demos/parallel_search/run.py:61-65]() and `ClientSession` [demos/parallel_search/run.py:66-68]() to initialize tools, execute queries, and fetch optional text excerpts.
- `render_pages()` [demos/parallel_search/run.py:110-130](): Imports `pixelrag_render.render:render_urls` [demos/parallel_search/run.py:112-120]() to convert selected URLs into screenshot tile collections under a unique UUID output path.

```mermaid
graph TD
    A["ParallelSearchCLI"] --> B["run.search_pages"]
    B --> C["httpx.AsyncClient"]
    C --> D["mcp.client.streamable_http:streamable_http_client"]
    D --> E["mcp:ClientSession"]
    E --> F["run.tool_data"]
    F --> G["run.select_results"]
    G --> H["run.render_pages"]
    H --> I["pixelrag_render.render:render_urls"]

    style A fill:#none,stroke:#333,stroke-width:2px
    style B fill:#none,stroke:#333,stroke-width:2px
    style D fill:#none,stroke:#333,stroke-width:2px
    style E fill:#none,stroke:#333,stroke-width:2px
    style F fill:#none,stroke:#333,stroke-width:2px
    style G fill:#none,stroke:#333,stroke-width:2px
    style H fill:#none,stroke:#333,stroke-width:2px
    style I fill:#none,stroke:#333,stroke-width:2px
```
*Diagram 2: Natural Language Space to Code Entity Space mapping for Parallel Search and Renderer Handoff.*

Sources: `demos/parallel_search/run.py:1-175`, `demos/parallel_search/README.md:1-46`

---

## 3. Running and Testing Demos

### Running the Parallel Search Demo

To execute the parallel search demo with `uv`, run the following commands from the repository root:

```bash
uv sync --project demos/parallel_search --locked
uv run --project demos/parallel_search python demos/parallel_search/run.py \
  "Find explanations of retrieval augmented generation" \
  --query "retrieval augmented generation overview" --limit 2 --fetch --render
```

### Executing Demo Tests

The parallel search demo includes a comprehensive test suite in `demos/parallel_search/test_run.py` [demos/parallel_search/test_run.py:1-143]() that exercises the MCP mock transport, result filtering logic, and renderer handoff using `pytest`:

```bash
uv run --project demos/parallel_search pytest demos/parallel_search/test_run.py
```

| Test Function | Target Logic Verified |
| :--- | :--- |
| `test_mcp_search_fetch_requests` [demos/parallel_search/test_run.py:13-94]() | Mocks `httpx.AsyncClient` transport to validate MCP initialization, `tools/list`, and `tools/call` payloads for `web_search` and `web_fetch`. |
| `test_selection_and_errors` [demos/parallel_search/test_run.py:96-115]() | Verifies URL deduplication, HTTP/HTTPS schema enforcement, credential stripping in `select_results`, and error handling in `tool_data`. |
| `test_public_renderer_handoff` [demos/parallel_search/test_run.py:117-143]() | Monkeyspatches `pixelrag_render.render:render_urls` to ensure proper manifest creation, isolation between runs, and error raising when zero tiles are produced. |

Sources: `demos/parallel_search/test_run.py:1-144`, `demos/parallel_search/README.md:1-46`

---

# Page: Rendering Pipeline (pixelshot)

# Rendering Pipeline (pixelshot)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [index/src/pixelrag_index/monitor.py](index/src/pixelrag_index/monitor.py)
- [render/src/pixelrag_render/backends/cdp.py](render/src/pixelrag_render/backends/cdp.py)
- [render/src/pixelrag_render/backends/fast_cdp.py](render/src/pixelrag_render/backends/fast_cdp.py)
- [render/src/pixelrag_render/render.py](render/src/pixelrag_render/render.py)
- [tests/test_extract_text.py](tests/test_extract_text.py)
- [tests/test_network_idle.py](tests/test_network_idle.py)

</details>



The `pixelshot` rendering subsystem is responsible for converting various document types, such as web pages and PDFs, into a standardized format of tiled JPEG images. These tiles serve as the visual input for subsequent stages of the PixelRAG pipeline, enabling visual understanding and retrieval.

At its core, `pixelshot` leverages Chromium's rendering capabilities, primarily through the Chrome DevTools Protocol (CDP). It supports both a standard CDP backend, compatible with any stock Chrome browser, and a highly optimized "turbo" path that utilizes a custom-patched `headless_shell` binary for significantly faster capture.

The `pixelshot` CLI provides a unified interface for rendering different input types:
- **URLs (HTTP/HTTPS)** are rendered using a browser backend [render/src/pixelrag_render/render.py:163-164]().
- **Local HTML files** are treated as `file://` URLs and rendered by the browser [render/src/pixelrag_render/render.py:172-174]().
- **PDF files** are converted to images using a dedicated PDF rendering backend [render/src/pixelrag_render/render.py:169-170]().
- **Image files** (PNG, JPG, WebP) are simply copied to the output directory [render/src/pixelrag_render/render.py:176-181]().

The primary entry point for rendering is the `pixelrag_render.render.render_urls` function for web content [render/src/pixelrag_render/render.py:59-70]() and `pixelrag_render.render.render_pdf` for PDFs [render/src/pixelrag_render/render.py:111-133](). The `render_file` function provides an auto-detection mechanism for various input types [render/src/pixelrag_render/render.py:136-186]().

## Rendering Process Overview

The rendering process involves launching a headless Chrome instance, navigating to the target content, waiting for the page to stabilize, and then capturing screenshots in a tiled fashion.

### Diagram: Pixelshot Rendering Flow & Code Entities
```mermaid
graph TD
    Input[""Input: URL, PDF, HTML, Image""] --> FileRouter[""pixelrag_render.render.render_file()""]
    FileRouter -- ""URL/HTML"" --> BackendSelect{""Backend Selection""}
    FileRouter -- "".pdf"" --> PdfRender[""pixelrag_render.render.render_pdf()""]
    FileRouter -- "".png/.jpg"" --> ImageCopy[""Copy Image File""]

    BackendSelect -- ""backend='cdp'"" --> CdpRender[""pixelrag_render.backends.cdp.render_urls()""]

    CdpRender --> FindChrome[""pixelrag_render.chrome.find_chrome()""]
    FindChrome --> TurboCheck{""pixelrag_render.chrome.is_turbo_capable()""}

    TurboCheck -- ""Yes"" --> FastCdp[""pixelrag_render.backends.fast_cdp.render_articles()""]
    TurboCheck -- ""No"" --> StdCdp[""pixelrag_render.backends.cdp (Page.captureScreenshot)""]

    FastCdp --> TileGen[""Tile Generation & Manifests""]
    StdCdp --> TileGen
    PdfRender --> TileGen
    ImageCopy --> TileGen

    TileGen --> Output[""Output: Tiled JPEG Directories""]
```
Sources:
- [render/src/pixelrag_render/render.py:59-186]()
- [render/src/pixelrag_render/backends/cdp.py:1-20]()
- [render/src/pixelrag_render/backends/fast_cdp.py:1-20]()

---

## CDP and Fast-CDP Backends

The core of web page rendering in `pixelshot` is handled by the `pixelrag_render.backends.cdp` module and its optimized companion `pixelrag_render.backends.fast_cdp`. The standard CDP path uses stock Chrome capabilities via `Page.captureScreenshot`, while the turbo path writes raw BGRA dumps directly into `/dev/shm` using custom CDP extensions and offloads compression to a separate pool of workers.

For deep technical details on worker architecture, network-idle readiness, text extraction (`text.md`), and performance characteristics, see [CDP and Fast-CDP Backends](#2.1).

Sources:
- [render/src/pixelrag_render/backends/cdp.py:1-20]()
- [render/src/pixelrag_render/backends/fast_cdp.py:1-20]()
- [tests/test_extract_text.py:8-32]()
- [tests/test_network_idle.py:37-44]()

---

## Chrome Binary Management

`pixelshot` relies on a Chromium `headless_shell` binary for rendering web content. The `pixelrag_render.chrome` module is responsible for locating, installing, and verifying this binary. It manages candidate path search orders, version constraints (`CHROME_VERSION`), installation directories (`INSTALL_DIR`), and turbo capability checks (`is_turbo_capable`).

For a comprehensive guide on how PixelRAG handles browser binaries and candidates, see [Chrome Binary Management](#2.2).

Sources:
- [render/src/pixelrag_render/render.py:212-220]()
- [render/src/pixelrag_render/backends/cdp.py:70-74]()

---

## Building the Patched Chromium

The turbo capture path relies on a custom-patched version of Chromium's `headless_shell`. The source patch `pixelrag-chrome.patch` introduces the `rawFilePath`, `directClip`, and `skipRedraw` CDP extensions which enable direct shared-memory dumping without IPC serialization bottlenecks. The build process is orchestrated using `build-headless-shell.sh` via depot_tools and GitHub Actions.

For step-by-step instructions on building the patched binary from source, see [Building the Patched Chromium](#2.3).

Sources:
- [render/src/pixelrag_render/backends/fast_cdp.py:1-12]()

---

## PDF and Image Rendering

Beyond web pages, `pixelshot` supports local document conversions. The PDF backend (`pixelrag_render.backends.pdf`) transforms multi-page documents into tiled representations, tracking page indices, generating `tiles.json` manifests, correcting EXIF orientations, and deriving deterministic `article_id` values.

For details on how local PDFs and images are processed into tiles, see [PDF and Image Rendering](#2.4).

Sources:
- [render/src/pixelrag_render/render.py:110-137]()

---

## Render Strategies and Throughput Benchmarks

To maximize hardware utilization, PixelRAG implements an experimental family of rendering strategies under `render/src/pixelrag_render/strategies/` (such as `cdp_overlap`, `cdp_pipelined_dc`, `cdp_pipelined_tabs`, `cdp_multitab`, `directclip`, and `phased`). These strategies explore pipelining, tab pooling, and overlap metrics evaluated via `bench_throughput`.

For benchmark results and implementation details of these strategies, see [Render Strategies and Throughput Benchmarks](#2.5).

Sources:
- [render/src/pixelrag_render/render.py:58-108]()

---

# Page: CDP and Fast-CDP Backends

# CDP and Fast-CDP Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [index/src/pixelrag_index/monitor.py](index/src/pixelrag_index/monitor.py)
- [render/src/pixelrag_render/backends/cdp.py](render/src/pixelrag_render/backends/cdp.py)
- [render/src/pixelrag_render/backends/fast_cdp.py](render/src/pixelrag_render/backends/fast_cdp.py)
- [render/src/pixelrag_render/render.py](render/src/pixelrag_render/render.py)
- [tests/test_cdp_attach.py](tests/test_cdp_attach.py)
- [tests/test_extract_text.py](tests/test_extract_text.py)
- [tests/test_network_idle.py](tests/test_network_idle.py)

</details>



This page provides a deep dive into the two rendering backends powering PixelRAG's `pixelshot` subsystem: the standard Chrome DevTools Protocol (CDP) backend (`pixelrag_render.backends.cdp`) and the turbo Fast-CDP backend (`pixelrag_render.backends.fast_cdp`) [render/src/pixelrag_render/backends/cdp.py:1](), [render/src/pixelrag_render/backends/fast_cdp.py:1](). We examine their data flows, worker architectures, network-idle readiness algorithms, text extraction support, and performance trade-offs.

---

## 1. Standard CDP Backend

The standard CDP backend controls a headless Chrome instance via a raw WebSocket connection using the Chrome DevTools Protocol [render/src/pixelrag_render/backends/cdp.py:3](). Designed for maximum portability, it operates with any stock Chrome browser on any operating system without requiring external automation frameworks like Playwright [render/src/pixelrag_render/backends/cdp.py:6-7]().

### Core Data Flow & Execution Path

When a rendering batch is requested through `render_urls()` [render/src/pixelrag_render/render.py:58](), the system either launches an isolated Chrome subprocess or attaches to an existing browser instance using `--cdp-url` / `PIXELSHOT_CDP_URL` [render/src/pixelrag_render/backends/cdp.py:102-148](), [tests/test_cdp_attach.py:26-61]().

```mermaid
graph TD
    Start["User Request"] --> Dispatch["pixelrag_render.render.render_urls()"]
    Dispatch --> CheckAttach{"cdp_url provided?"}
    CheckAttach -- Yes --> NormURL["cdp._http_base_from_cdp_url()"]
    NormURL --> AttachBatch["cdp._run_batch_attached()"]
    CheckAttach -- No --> FindChrome["cdp._find_chrome()"]
    FindChrome --> LaunchChrome["cdp._launch_chrome()"]
    LaunchChrome --> ConnectCDP["cdp._connect_cdp()"]
    AttachBatch --> ConnectWS["cdp._connect_ws()"]
    ConnectCDP --> Nav["cdp._cdp_send('Page.navigate')"]
    ConnectWS --> Nav
    Nav --> WaitIdle["cdp._wait_load_and_network_idle()"]
    WaitIdle --> Metrics["cdp._cdp_send('Page.getLayoutMetrics')"]
    Metrics --> LoopTiles["cdp.capture_url() tile loop"]
    LoopTiles --> Capture["cdp._cdp_send('Page.captureScreenshot')"]
    Capture --> Decode["PIL.Image.open() & save()"]
    Decode --> Output["Saved JPEG Tiles"]

    subgraph "Code Entity Space"
        Dispatch
        NormURL
        AttachBatch
        FindChrome
        LaunchChrome
        ConnectCDP
        ConnectWS
        Nav
        WaitIdle
        Metrics
        LoopTiles
        Capture
        Decode
    end
```
**Diagram 1: Standard CDP Execution and Control Flow**
Sources: [render/src/pixelrag_render/backends/cdp.py:76-148](), [render/src/pixelrag_render/render.py:58-107](), [tests/test_cdp_attach.py:18-46]()

1. **Launcher or Attachment**: `render_urls()` delegates to `cdp.render_urls()` [render/src/pixelrag_render/render.py:90](). If a `cdp_url` or `PIXELSHOT_CDP_URL` is set, `_http_base_from_cdp_url()` normalizes the endpoint, and `_run_batch_attached()` creates a transient target (`Target.createTarget`) without killing or affecting pre-existing browser tabs [render/src/pixelrag_render/backends/cdp.py:102-148](), [tests/test_cdp_attach.py:18-144](). Otherwise, `_find_chrome()` locates a local binary, launches it with isolated `--user-data-dir` arguments, and connects via `_connect_cdp()` [render/src/pixelrag_render/backends/cdp.py:70-99]().
2. **Navigation & Readiness**: The page navigates via `Page.navigate`, and the worker blocks until the page is fully loaded and network-idle using `_wait_load_and_network_idle()` [render/src/pixelrag_render/backends/cdp.py:1-41]().
3. **Capture Loop**: `Page.getLayoutMetrics` determines the total scroll height. The page is partitioned into vertical slices, and `Page.captureScreenshot` requests base64-encoded JPEGs which are decoded via Pillow (`Image.open`) and persisted to disk [render/src/pixelrag_render/backends/cdp.py:1-41]().

### Network-Idle Readiness (`_NetIdleState`)

To handle modern Single Page Applications (SPAs) and avoid waiting on endless analytics or long-polling connections, PixelRAG implements Puppeteer-style `networkidle2` semantics via `_NetIdleState` and `_wait_load_and_network_idle()` [tests/test_network_idle.py:1-9](). 

Instead of resetting timers on every resource completion (which stalls on rapid sub-500ms beacons), the Python-side watcher tracks *in-flight* requests [tests/test_network_idle.py:1-9]():
* **In-Flight Threshold**: $\le 2$ pending requests count as quiet [tests/test_network_idle.py:1-9]().
* **Persistent Connections**: Long-poll and analytics connections that never terminate are automatically tolerated after load [tests/test_network_idle.py:63-71]().
* **Hard Cap**: A 12-second upper bound ensures permanently busy pages exit reliably without hanging the rendering pipeline [tests/test_network_idle.py:1-9]().

### Hybrid Text Extraction (`--extract-text`)

When `extract_text=True` is passed to `render_file()` or `render_urls()`, the standard CDP path evaluates an extraction script that produces a `text.md` file alongside the rendered image tiles [tests/test_extract_text.py:8-31]().

Sources:
* [render/src/pixelrag_render/backends/cdp.py:1-1063]()
* [render/src/pixelrag_render/render.py:20-107]()
* [tests/test_extract_text.py:1-61]()
* [tests/test_network_idle.py:1-192]()
* [tests/test_cdp_attach.py:1-170]()

---

## 2. Fast-CDP Backend (Turbo Path)

The Fast-CDP backend, implemented in `pixelrag_render.backends.fast_cdp` [render/src/pixelrag_render/backends/fast_cdp.py:1](), is an optimized turbo rendering path that achieves roughly $2\times$ throughput at batch scale by decoupling raw image capture from JPEG compression [render/src/pixelrag_render/backends/cdp.py:8-10](), [render/src/pixelrag_render/backends/fast_cdp.py:1-13]().

### Architecture and Data Flow

```mermaid
graph TD
    RenderArticles["fast_cdp.render_articles()"] --> LaunchChrome["fast_cdp._launch_chrome()"]
    LaunchChrome --> Conn["fast_cdp._Conn (Websocket)"]
    Conn --> PageNav["Page.navigate & Wait"]
    PageNav --> Metrics["Page.getLayoutMetrics"]
    Metrics --> RawCapture["Page.captureScreenshot(rawFilePath)"]
    RawCapture --> Shm["/dev/shm/pixelrag_render-{uid}/raw/"]
    Shm --> Q["Asyncio Compression Queue"]
    Q --> Pool["ProcessPoolExecutor (compress_tile)"]
    Pool --> ReadRaw["Struct Unpack BGRA"]
    ReadRaw --> SaveJPEG["PIL.Image.convert('RGB').save(JPEG)"]
    SaveJPEG --> Clean["Unlink Raw BGRA File"]

    subgraph "Code Entity Space"
        RenderArticles
        LaunchChrome
        Conn
        PageNav
        Metrics
        RawCapture
        Shm
        Q
        Pool
        ReadRaw
        SaveJPEG
        Clean
    end
```
**Diagram 2: Fast-CDP Turbo Data Flow and Decoupled Compression**
Sources: [render/src/pixelrag_render/backends/fast_cdp.py:115-340]()

1. **Shared Memory Scratch (`/dev/shm`)**: Chrome writes raw BGRA pixel buffers directly to `/dev/shm/pixelrag_render-{uid}/raw/` using the custom `rawFilePath` CDP parameter [render/src/pixelrag_render/backends/fast_cdp.py:115-136]() without passing image payloads over the WebSocket IPC.
2. **Decoupled Compression**: Captured raw file paths are enqueued into an asynchronous queue. A background task drains the queue and dispatches jobs to a `ProcessPoolExecutor` running `compress_tile()` [render/src/pixelrag_render/backends/fast_cdp.py:3-13](), [render/src/pixelrag_render/backends/fast_cdp.py:139-156]().
3. **Unpacking and Compression**: `compress_tile()` reads the uint32 LE header (`width`, `height`, `rowBytes`), interprets the pixel payload via `Image.frombuffer("RGBA", ..., "raw", "BGRA", ...)`, converts to RGB, and saves out compressed JPEGs before unlinking the raw scratch file [render/src/pixelrag_render/backends/fast_cdp.py:139-156]().

### Chromium Patches (`headless_shell`)

The turbo path relies on a custom-patched Chromium `headless_shell` binary that exposes three specialized CDP extensions [render/src/pixelrag_render/backends/cdp.py:8-10]():
* `rawFilePath`: Direct zero-copy or direct-disk raw surface dumping to shared memory.
* `directClip`: Captures specific bounding boxes directly without viewport resizing overhead.
* `skipRedraw`: Bypasses redundant layout redraws during batch pipelining.

Sources:
* [render/src/pixelrag_render/backends/fast_cdp.py:1-743]()
* [render/src/pixelrag_render/backends/cdp.py:1-1063]()

---

## 3. Worker Architecture and Feature Fallbacks

Both backends manage concurrency via worker pools, process isolation, and intelligent feature fallbacks:

* **Concurrency Control**: Standard CDP uses `asyncio.Semaphore` [render/src/pixelrag_render/backends/cdp.py:317]() to limit concurrent browser workers, while Fast-CDP uses explicit worker counts (`n_workers`) alongside core-pinned compression pools (`_pin_to_cores`) [render/src/pixelrag_render/backends/fast_cdp.py:103-113]().
* **Profile Isolation**: Each launched Chrome worker initializes a unique temporary profile via `--user-data-dir` to prevent session collisions and hanging navigations [render/src/pixelrag_render/backends/fast_cdp.py:172-179]().
* **Automatic Turbo Fallback**: If a request requires features unsupported by the raw turbo path (such as text extraction via `extract_text=True` or explicit `wait_network_idle` flags), PixelRAG automatically routes the job down the standard CDP path even if a turbo-capable binary is present, preventing silent feature drops [tests/test_extract_text.py:45-61]().

Sources:
* [render/src/pixelrag_render/backends/cdp.py:302-350]()
* [render/src/pixelrag_render/backends/fast_cdp.py:170-250]()
* [tests/test_extract_text.py:45-61]()

---

# Page: Chrome Binary Management

# Chrome Binary Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [render/src/pixelrag_render/chrome.py](render/src/pixelrag_render/chrome.py)
- [tests/test_chrome_paths.py](tests/test_chrome_paths.py)

</details>



This page details how PixelRAG manages the Chrome browser binary, specifically focusing on how `pixelrag_render.chrome` locates, installs, and verifies the custom-patched `headless_shell` binary. This patched version is crucial for enabling "turbo" capture features (`rawFilePath`, `directClip`, `skipRedraw`) within the rendering pipeline. We cover `find_chrome`, `install_chrome`, `is_turbo_capable`, `INSTALL_DIR`, `CHROME_VERSION`, `sandbox_args`, and the candidate path search order.

Sources:
* [render/src/pixelrag_render/chrome.py:1-14]()

## Core Constants and Configuration

The module defines several module-level constants and path configurations to manage browser artifacts and installation targets:

*   `INSTALL_DIR`: Set to `Path.home() / ".cache" / "pixelrag" / "chrome"`, representing the local directory where the patched `headless_shell` is unpacked [render/src/pixelrag_render/chrome.py:28]().
*   `VERSION_FILE`: Named `"version.json"`, stored inside `INSTALL_DIR` to record the installed release version [render/src/pixelrag_render/chrome.py:29]().
*   `CHROME_VERSION`: Defines the targeted upstream version string, currently pinned to `"150.0.7844.0"` [render/src/pixelrag_render/chrome.py:35]().
*   `RELEASE_URL_TEMPLATE`: The GitHub release archive URL template pointing to `headless_shell-linux-x64.tar.zst` [render/src/pixelrag_render/chrome.py:36-39]().

Additionally, `sandbox_args()` inspects the environment (`PIXELSHOT_NO_SANDBOX`) and root UID status to decide whether to append `--no-sandbox` when launching Chrome [render/src/pixelrag_render/chrome.py:42-62]().

Sources:
* [render/src/pixelrag_render/chrome.py:28-62]()

## Chrome Binary Discovery (`find_chrome`)

The `find_chrome()` function scans a prioritized list of candidate paths generated by `_candidate_chrome_paths()` [render/src/pixelrag_render/chrome.py:76-136](). 

### Candidate Path Search Order

The candidate search order prioritizes user overrides (`CHROME_PATH`), followed by PixelRAG's local `headless_shell`, Playwright's local Chromium cache (sorted by integer revision via `_playwright_revision()`), and finally system-wide installations [render/src/pixelrag_render/chrome.py:76-136]().

**Diagram: Code Entity Search Mapping for `find_chrome`**
```mermaid
graph TD
    subgraph "Code Entity Space"
        A["find_chrome(auto_install=True)"] --> B["_candidate_chrome_paths(system)"]
        B --> C["os.environ.get('CHROME_PATH')"]
        B --> D["INSTALL_DIR / 'headless_shell'"]
        B --> E["_playwright_revision()"]
        B --> F["System Chrome/Chromium paths"]
    end
    subgraph "Execution Flow"
        C --> G{{"Path exists and executable?"}}
        D --> G
        E --> G
        F --> G
        G -- "Yes" --> H["Return valid path"]
        G -- "No" --> I{{"Linux x64 and auto_install?"}}
        I -- "Yes" --> J["install_chrome()"]
        I -- "No" --> K["Raise FileNotFoundError"]
    end
```
Sources:
* [render/src/pixelrag_render/chrome.py:65-164]()
* [tests/test_chrome_paths.py:7-61]()

## Chrome Binary Installation (`install_chrome`)

When `find_chrome()` encounters a missing binary on a supported Linux x64 environment, it triggers `install_chrome()` [render/src/pixelrag_render/chrome.py:139-164]().

**Diagram: `install_chrome` Data Flow and System Interactions**
```mermaid
graph TD
    subgraph "pixelrag_render.chrome"
        A["install_chrome()"] --> B{{"get_installed_version() == CHROME_VERSION?"}}
        B -- "Match" --> C["Return existing INSTALL_DIR / headless_shell"]
        B -- "Mismatch / Force" --> D{{"platform.system() == Linux & x86_64?"}}
        D -- "No" --> E["Raise RuntimeError"]
        D -- "Yes" --> F["Download RELEASE_URL_TEMPLATE via urllib"]
        F --> G["Decompress .tar.zst using zstd"]
        G --> H["Extract archive to INSTALL_DIR via tarfile"]
        H --> I["chmod +x INSTALL_DIR / headless_shell"]
        I --> J["Write version.json"]
        J --> K["Return binary path"]
    end
```
Sources:
* [render/src/pixelrag_render/chrome.py:139-230]()

## Turbo Capability Verification (`is_turbo_capable`)

To avoid runtime errors or hangs when invoking custom CDP extensions (`rawFilePath`, `directClip`, `skipRedraw`), PixelRAG checks whether the resolved binary supports these extensions using `is_turbo_capable(chrome_path)` [render/src/pixelrag_render/chrome.py:178-187](). Rather than running an active probe, it performs a strict provenance check: verifying that `chrome_path` corresponds exactly to the managed path inside `INSTALL_DIR` and that `version.json` exists [render/src/pixelrag_render/chrome.py:178-187]().

Sources:
* [render/src/pixelrag_render/chrome.py:178-187]()

---

# Page: Building the Patched Chromium

# Building the Patched Chromium

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/chrome-build.yml](.github/workflows/chrome-build.yml)
- [render/chrome-build/BUILD.md](render/chrome-build/BUILD.md)
- [render/chrome-build/build-headless-shell.sh](render/chrome-build/build-headless-shell.sh)
- [render/chrome-build/pixelrag-chrome.patch](render/chrome-build/pixelrag-chrome.patch)

</details>



This page details the process of building a custom `headless_shell` binary for PixelRAG's `pixelshot` component. This custom binary enables the "turbo" capture path, which offers significant performance improvements over the standard CDP capture method. We will cover the `pixelrag-chrome.patch` that introduces the necessary CDP extensions, the `build-headless-shell.sh` script that orchestrates the build, the `depot_tools` workflow, and the GitHub Actions `chrome-build` workflow used for automated builds.

The turbo capture path is not strictly required for `pixelshot` to function; if the patched binary is not available, `pixelshot` will fall back to a standard, albeit slower, capture method [render/chrome-build/BUILD.md:8-10](). The patched binary primarily enhances throughput by approximately 2× at batch scale [render/chrome-build/BUILD.md:10-11]().

## The `pixelrag-chrome.patch`

The `pixelrag-chrome.patch` file introduces three custom CDP (Chrome DevTools Protocol) extensions to the `Page.captureScreenshot` method in Chromium [render/chrome-build/BUILD.md:14-15](). These extensions are crucial for the turbo capture path's performance benefits. The patch modifies five files and involves approximately 265 insertions [render/chrome-build/BUILD.md:15](). It is designed to be cross-platform, with no platform-specific `#if` directives, allowing it to apply and build on Linux, macOS, and Windows [render/chrome-build/BUILD.md:23-25]().

The three key features added by the patch are:

| Feature | Effect |
|---|---|
| `rawFilePath` | Asynchronously writes raw BGRA pixel data directly to a file, bypassing in-Chrome PNG/JPEG encoding [render/chrome-build/BUILD.md:19](). |
| `directClip` | Allows `CopyFromSurface(src_rect)` to capture a specific region without modifying the viewport or emulation state, enabling parallel tile capture [render/chrome-build/BUILD.md:20](). This involves a `ForceRedraw` to ensure the renderer has submitted a `CompositorFrame` before `CopyFromSurface` to prevent stale frame captures [render/chrome-build/pixelrag-chrome.patch:60-66](). |
| `skipRedraw` / `ForceRedrawWithCallback` | Provides a lightweight `ForceRedraw` mechanism that includes a commit callback. This is faster than a full `GetSnapshotFromBrowser` as it skips the presentation feedback wait [render/chrome-build/BUILD.md:21](), [render/chrome-build/pixelrag-chrome.patch:141-147](). |

The patch primarily modifies `content/browser/devtools/protocol/page_handler.cc` to add these new parameters and their handling to the `CaptureScreenshot` method [render/chrome-build/pixelrag-chrome.patch:422]().

### Diagram: CDP Extension Logic in `page_handler.cc`

This diagram maps the natural language requirements to the specific C++ entities introduced or modified in the Chromium source.

```mermaid
graph TD
    subgraph "DevToolsProtocolSpace"
        "Page.captureScreenshot"["Page.captureScreenshot (CDP)"]
    end

    subgraph "CodeEntitySpace"
        PH["PageHandler::CaptureScreenshot"]
        PSR["PendingScreenshotRequest struct"]
        DRD["PageHandler::DirectClipForceRedrawDone"]
        SRD["PageHandler::SkipRedrawForceRedrawDone"]
    end

    subgraph "ChromiumInternals"
        RWH["RenderWidgetHostImpl"]
        CFS["CopyFromSurface"]
    end

    "Page.captureScreenshot" -- "calls" --> PH
    PH -- "populates" --> PSR
    
    PH -- "if directClip" --> RWH
    RWH -- "ForceRedrawWithCallback" --> DRD
    DRD -- "triggers" --> CFS

    PH -- "if skipRedraw" --> RWH
    RWH -- "ForceRedrawWithCallback" --> SRD
    SRD -- "triggers" --> CFS

    PSR -- "contains" --> "raw_file_path"
    PSR -- "contains" --> "direct_clip_src_rect"
```

Sources: [render/chrome-build/BUILD.md:14-25](), [render/chrome-build/pixelrag-chrome.patch:1-163]()

## Building with `build-headless-shell.sh`

The `build-headless-shell.sh` script automates the process of building the patched `headless_shell` binary [render/chrome-build/build-headless-shell.sh:1-2](). It expects a Chromium checkout at a specific version (currently Chromium 150, matching `CHROME_VERSION` in `render/src/pixelrag_render/chrome.py`) [render/chrome-build/BUILD.md:28-29]().

### Prerequisites

Before running the script, the following prerequisites must be met:
*   **`depot_tools`**: The Chromium `depot_tools` must be installed and available in the system's `PATH` [render/chrome-build/build-headless-shell.sh:17-18]().
*   **Chromium Checkout**: A Chromium source code checkout must exist, typically at `$CHROMIUM_DIR/src` [render/chrome-build/build-headless-shell.sh:12]().
*   **Disk Space**: Approximately 100 GB of free disk space is required for a full Chromium build [render/chrome-build/BUILD.md:33]().
*   **Platform Toolchain**: The appropriate platform toolchain must be installed (e.g., Xcode on macOS, Visual Studio on Windows, clang on Linux) [render/chrome-build/BUILD.md:34-35]().

### Build Workflow

The script performs the following steps:

1.  **Environment Setup**: It verifies that `CHROMIUM_DIR` is set and that `gn` and `autoninja` (from `depot_tools`) are on the `PATH` [render/chrome-build/build-headless-shell.sh:12-18]().
2.  **`gclient sync`**: It synchronizes the Chromium checkout and its dependencies using `gclient sync --with_branch_heads --with_tags --delete_unversioned_trees -j 32` [render/chrome-build/build-headless-shell.sh:25]().
3.  **`gclient runhooks`**: Executes necessary hooks to prepare the build environment [render/chrome-build/build-headless-shell.sh:26]().
4.  **Apply Patch**: It applies the `pixelrag-chrome.patch` to the Chromium source. The script checks if the patch is already applied to ensure idempotency [render/chrome-build/build-headless-shell.sh:29-35]().
5.  **Generate Build Arguments**: It creates an `args.gn` file in `src/out/Headless` with optimized build flags for a headless, official build [render/chrome-build/build-headless-shell.sh:37-45]().
    ```gn
    import("//build/args/headless.gn")
    is_official_build = true
    is_debug = false
    symbol_level = 0
    blink_symbol_level = 0
    chrome_pgo_phase = 0
    ```
6.  **`gn gen`**: Generates the build files using `gn gen "$OUT"` [render/chrome-build/build-headless-shell.sh:47]().
7.  **`autoninja`**: Compiles the `headless_shell` target using `autoninja -C "$OUT" headless_shell` [render/chrome-build/build-headless-shell.sh:48]().

The `gn` tool builds for the host OS/architecture by default, meaning running the script on macOS will produce a macOS binary, and so on [render/chrome-build/BUILD.md:57-59]().

### Diagram: `build-headless-shell.sh` Workflow

```mermaid
graph TD
    A["StartBuild"] --> B{"CheckPrerequisites"};
    B -- "CHROMIUM_DIR set" --> C{"depot_tools on PATH?"};
    C -- "Yes" --> D{"Chromium checkout at $SRC?"};
    D -- "Yes" --> E["cd $CHROMIUM_DIR"];
    E --> F["gclient sync"];
    F --> G["gclient runhooks"];
    G --> H["cd $SRC"];
    H --> I{"Patch already applied?"};
    I -- "No" --> J["git apply pixelrag-chrome.patch"];
    I -- "Yes" --> K["Patch already applied (skip)"];
    J --> L["mkdir -p $OUT"];
    K --> L;
    L --> M["Create $OUT/args.gn"];
    M --> N["gn gen $OUT"];
    N --> O["autoninja -C $OUT headless_shell"];
    O --> P["List built files"];
    P --> Q["EndBuild"];

    subgraph "Prerequisites"
        B
        C
        D
    end

    subgraph "ChromiumSetup"
        E
        F
        G
        H
    end

    subgraph "Patching"
        I
        J
        K
    end

    subgraph "BuildConfiguration"
        L
        M
    end

    subgraph "Compilation"
        N
        O
    end
```
Sources: [render/chrome-build/build-headless-shell.sh:1-52](), [render/chrome-build/BUILD.md:31-61]()

## GitHub Actions `chrome-build` Workflow

The `chrome-build` GitHub Actions workflow (`.github/workflows/chrome-build.yml`) automates the building and releasing of the patched `headless_shell` binary [render/chrome-build/chrome-build.yml:1-3](). Due to the substantial resource requirements (approximately 100 GB disk space and 1-2 hours build time), this workflow targets **self-hosted runners** rather than GitHub-hosted runners [render/chrome-build/chrome-build.yml:5-7]().

### Workflow Trigger and Inputs

The workflow is manually triggered using `workflow_dispatch` [render/chrome-build/chrome-build.yml:11-12](). It accepts the following inputs:
*   **`version`**: The Chromium version tag (e.g., "150.0.7844.0"), which should match `CHROME_VERSION` in `render/src/pixelrag_render/chrome.py` [render/chrome-build/chrome-build.yml:13-17]().
*   **`platform`**: The target platform for the build (e.g., `linux-x64`, `darwin-arm64`, `darwin-x64`, `win-x64`) [render/chrome-build/chrome-build.yml:18-23]().

### Job Execution

The `build` job runs on a self-hosted runner that must be labeled with `chromium-build` and the specified `platform` (e.g., `linux-x64`) [render/chrome-build/chrome-build.yml:26-28](). It has a timeout of 480 minutes (8 hours) [render/chrome-build/chrome-build.yml:29]().

The job consists of the following steps:

1.  **Checkout Repo**: Checks out the PixelRAG repository to access the patch and build script [render/chrome-build/chrome-build.yml:31-32]().
2.  **Build Patched `headless_shell`**: Executes the `build-headless-shell.sh` script. The `CHROMIUM_DIR` environment variable, which points to the Chromium checkout, is expected to be set on the self-hosted runner [render/chrome-build/chrome-build.yml:34-41]().
3.  **Package**: Archives the built `headless_shell` binary and its associated files (like `headless_shell.pak`) into a `.tar.zst` file, named `headless_shell-<platform>.tar.zst` [render/chrome-build/chrome-build.yml:43-51]().
4.  **Upload to Release**: Uses the `softprops/action-gh-release@v2` action to upload the packaged binary as an asset to a GitHub release tagged `chrome-<version>` [render/chrome-build/chrome-build.yml:56-59]().

### Diagram: Infrastructure and Deployment Flow

This diagram shows how the build script integrates with GitHub Actions and the eventual distribution of binaries.

```mermaid
graph LR
    subgraph "GitHubInfrastructure"
        GA[".github/workflows/chrome-build.yml"]
        REL["GitHub Releases (chrome-VERSION)"]
    end

    subgraph "SelfHostedRunner"
        ENV["CHROMIUM_DIR Environment Variable"]
        SH["build-headless-shell.sh"]
        PATCH["pixelrag-chrome.patch"]
        OUT["out/Headless/headless_shell"]
    end

    subgraph "UserMachine"
        INST["pixelshot install-chrome"]
    end

    GA -- "triggers" --> SH
    ENV -- "locates" --> SH
    PATCH -- "applied by" --> SH
    SH -- "produces" --> OUT
    OUT -- "packaged & uploaded" --> REL
    REL -- "downloaded by" --> INST
```

Sources: [render/chrome-build/chrome-build.yml:1-60](), [render/chrome-build/BUILD.md:71-73]()

---

# Page: PDF and Image Rendering

# PDF and Image Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [embed/src/pixelrag_embed/embed.py](embed/src/pixelrag_embed/embed.py)
- [embed/src/pixelrag_embed/embed_cpu.py](embed/src/pixelrag_embed/embed_cpu.py)
- [render/src/pixelrag_render/backends/pdf.py](render/src/pixelrag_render/backends/pdf.py)
- [tests/test_article_id.py](tests/test_article_id.py)
- [tests/test_local_image_render.py](tests/test_local_image_render.py)
- [tests/test_pdf_manifest.py](tests/test_pdf_manifest.py)
- [tests/test_pdf_page_indices.py](tests/test_pdf_page_indices.py)

</details>



This page details how static documents (PDFs) and local images are ingested, rendered into standardized JPEG tiles, wrapped with manifest metadata, and structured for downstream chunking and embedding within the PixelRAG pipeline.

---

## 1. PDF Rendering Backend (`pdf.py`)

The PDF rendering subsystem is implemented in `render/src/pixelrag_render/backends/pdf.py`. It relies on `pdf2image` (a Python wrapper around Poppler's `pdftoppm`) to rasterize PDF pages into individual image files.

The core entry point is `render_pdf()`, which accepts a source path, an output directory, and rendering configuration flags such as DPI, page selections, and JPEG quality [render/src/pixelrag_render/backends/pdf.py:16-24]. Each page is assigned a zero-based index and serialized to a JPEG tile inside a `.png.tiles` subdirectory [render/src/pixelrag_render/backends/pdf.py:27-28].

```mermaid
graph TD
    A["render_pdf"] --> B["PathValidation"]
    B --> C["pdf2image.convert_from_path"]
    C --> D["IteratePages"]
    D --> E["SaveJPEGtile_NNNN.jpg"]
    E --> F["Writetiles.json"]
    E --> G["Writechunks.json"]

    subgraph CodeEntities
        A:::cls
        C:::cls
        F:::cls
        G:::cls
    end
```
*Sources: [render/src/pixelrag_render/backends/pdf.py:16-146]*

---

## 2. Local Image Rendering and Resizing

Local image ingestion (handling standalone PNG and JPEG files) mirrors the directory structure produced by URL and PDF renders. Local images are processed to ensure that oversized assets do not cause excessive VRAM consumption during embedding [tests/test_local_image_render.py:94-95].

Images exceeding the maximum width threshold (typically `4000px` for local pipeline ingestion or `875px` for viewport-clamped rendering) are resized using `Image.LANCZOS` resampling while preserving their original aspect ratios [tests/test_local_image_render.py:63-68, embed/src/pixelrag_embed/embed_cpu.py:38-46]. Each local image is saved into its own `{index}.png.tiles/` directory alongside a `tiles.json` manifest recording its dimensions and completeness status [tests/test_local_image_render.py:58-79].

*Sources: [tests/test_local_image_render.py:1-128], [embed/src/pixelrag_embed/embed_cpu.py:38-46]*

---

## 3. Page Index Handling and Manifests

Both the PDF backend and local image processors output two key metadata manifests per document: `tiles.json` and `chunks.json`.

### Zero-Based Indexing and Sparse Selection
When rendering a subset of pages via the `pages` argument, the resulting tile filenames and chunk metadata retain their original zero-based source page indices (`tile_NNNN.jpg`) [render/src/pixelrag_render/backends/pdf.py:87-97]. Sparse page selections maintain correct positional correspondence with the original document [tests/test_pdf_page_indices.py:13-43].

### The Completeness Contract (`complete` flag)
To prevent downstream consumers from treating an isolated page fragment as a full document, the `tiles.json` manifest includes a `complete` boolean flag and a `requested_pages` array [render/src/pixelrag_render/backends/pdf.py:113-127]:
* `complete: True` is set only when rendering the entire document unconditionally (`pages is None`) [render/src/pixelrag_render/backends/pdf.py:126].
* `complete: False` is set when a subset or explicit range of pages is requested, even if that range happens to cover all pages [render/src/pixelrag_render/backends/pdf.py:126, tests/test_pdf_manifest.py:61-73].

```mermaid
graph TD
    A["scan_chunks / scan_shard_chunks"] --> B["Read chunks.json or tiles.json"]
    B --> C["Extract article_id"]
    C --> D{"article_id found?"}
    D -- Yes --> E["Use manifest article_id"]
    D -- No --> F{"Numeric dir name?"}
    F -- Yes --> G["Parse int(dir_name)"]
    F -- No --> H["Stable sha1 hash fallback"]

    subgraph CodeEntities
        A:::cls
        B:::cls
        C:::cls
        H:::cls
    end
```
*Sources: [render/src/pixelrag_render/backends/pdf.py:113-143], [tests/test_pdf_manifest.py:1-74], [tests/test_pdf_page_indices.py:1-44]*

---

## 4. Article ID Derivation and Fallbacks

Downstream embedding scanners (`scan_chunks` in `embed_cpu.py` and `scan_shard_chunks` in `embed.py`) resolve the unique numeric `article_id` for each tile directory using a robust fallback chain [embed/src/pixelrag_embed/embed_cpu.py:62-108]:

1. **Manifest Inspection**: The scanner checks `chunks.json` or `tiles.json` for an explicit `article_id` key [embed/src/pixelrag_embed/embed_cpu.py:90-96].
2. **Directory Name Parsing**: If the manifest lacks an `article_id`, it attempts to parse the parent directory name (e.g., stripping `.png.tiles`) as an integer [embed/src/pixelrag_embed/embed_cpu.py:97-100].
3. **Stable Cryptographic Hash**: If the directory name is non-numeric (such as a string slug or report name), it computes a deterministic `sha1` hash of the directory name and casts the first 8 hex characters to an integer [embed/src/pixelrag_embed/embed_cpu.py:101-107]. This avoids non-reproducible index builds caused by Python's salted built-in `hash()` function [tests/test_article_id.py:89-100].

*Sources: [embed/src/pixelrag_embed/embed_cpu.py:62-142], [embed/src/pixelrag_embed/embed.py:185-190], [tests/test_article_id.py:1-101]*

---

# Page: Render Strategies and Throughput Benchmarks

# Render Strategies and Throughput Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/screenshot-throughput-optimization.md](docs/screenshot-throughput-optimization.md)
- [eval/.gitignore](eval/.gitignore)
- [render/src/pixelrag_render/bench/bench_throughput.py](render/src/pixelrag_render/bench/bench_throughput.py)
- [render/src/pixelrag_render/strategies/cdp_overlap.py](render/src/pixelrag_render/strategies/cdp_overlap.py)
- [render/src/pixelrag_render/strategies/cdp_pipelined_dc.py](render/src/pixelrag_render/strategies/cdp_pipelined_dc.py)
- [render/src/pixelrag_render/strategies/cdp_pipelined_tabs.py](render/src/pixelrag_render/strategies/cdp_pipelined_tabs.py)
- [render/src/pixelrag_render/strategies/connection.py](render/src/pixelrag_render/strategies/connection.py)

</details>



## Purpose and Scope
This document covers the experimental rendering strategies and performance benchmarking architecture located in `render/src/pixelrag_render/strategies/` [render/src/pixelrag_render/strategies/cdp_overlap.py:1-12]() and `render/src/pixelrag_render/bench/bench_throughput.py` [render/src/pixelrag_render/bench/bench_throughput.py:1-18](). It details how PixelRAG explores multi-tab concurrency, direct-clip captures, pipelined navigation, low-level Chrome DevTools Protocol (CDP) WebSocket communication [render/src/pixelrag_render/strategies/connection.py:1-37](), and the empirical findings documented in `docs/screenshot-throughput-optimization.md` [docs/screenshot-throughput-optimization.md:1-21]().

---

## 1. Strategy Architecture and Implementations

The `pixelrag_render.strategies` package provides modular implementations for capturing HTML articles as vertical tile strips (875px × 8192px) using Google Chrome via CDP [render/src/pixelrag_render/strategies/cdp_overlap.py:28-29](). 

### Key Strategy Classes

- `CDPOverlapStrategy`: Implements a 2-tab per-process model where navigation (I/O-bound) and capture (CPU/memory bandwidth-bound) alternate across tabs to hide navigation latency [render/src/pixelrag_render/strategies/cdp_overlap.py:1-10]().
- `CDPPipelinedDCStrategy`: Combines 2-tab ping-pong execution with `directClip` captures, bypassing `ForceRedraw` bottlenecks [render/src/pixelrag_render/strategies/cdp_pipelined_dc.py:1-10]().
- `CDPPipelinedTabsStrategy`: Executes overlapping navigation and capture phases across two independent tabs within a single Chrome subprocess [render/src/pixelrag_render/strategies/cdp_pipelined_tabs.py:1-10]().

### Strategy to Code Mapping

Title: "Strategy Implementation Classes and Modules"
```mermaid
graph TD
    sub1[""CDPOverlapStrategy""`render/src/pixelrag_render/strategies/cdp_overlap.py:130`--] --> sub4[""WebsocketConnection""`render/src/pixelrag_render/strategies/connection.py:36`--]
    sub2[""CDPPipelinedDCStrategy""`render/src/pixelrag_render/strategies/cdp_pipelined_dc.py:136`--] --> sub4
    sub3[""CDPPipelinedTabsStrategy""`render/src/pixelrag_render/strategies/cdp_pipelined_tabs.py:51`--] --> sub4
```
Sources: [render/src/pixelrag_render/strategies/cdp_overlap.py:130-151](), [render/src/pixelrag_render/strategies/cdp_pipelined_dc.py:136-150](), [render/src/pixelrag_render/strategies/cdp_pipelined_tabs.py:50-72](), [render/src/pixelrag_render/strategies/connection.py:36-41]()

Sources: [render/src/pixelrag_render/strategies/cdp_overlap.py:1-182](), [render/src/pixelrag_render/strategies/cdp_pipelined_dc.py:1-183](), [render/src/pixelrag_render/strategies/cdp_pipelined_tabs.py:1-174]()

---

## 2. Connection Management and CDP Protocol

The lower-level communication layer (`connection.py`) manages direct raw WebSocket connections to Chrome's debugging port, bypassing heavyweight abstraction layers like Playwright for maximum performance [render/src/pixelrag_render/strategies/connection.py:1-37]().

### `WebsocketConnection` Lifecycle

The `WebsocketConnection` class handles asynchronous message dispatching, response futures matching, and background event listeners [render/src/pixelrag_render/strategies/connection.py:36-50]().

```mermaid
graph TD
    start[""User Call cdp()""] --> ensure[""_ensure_recv_loop()""]
    ensure --> send[""ws.send(json.dumps)""]
    send --> wait[""asyncio.wait_for(fut)""]
    loop[""_recv_loop()""] -->|"Incoming WebSocket Frame"| parse[""json.loads(raw)""]
    parse -->|"Has msg_id"| resolve[""fut.set_result(msg)""]
    parse -->|"No msg_id (Event)"| notify[""Trigger event_listeners""]
```
Sources: [render/src/pixelrag_render/strategies/connection.py:36-121]()

### Target Discovery (`pick_page_ws_url`)

Chrome's `/json` endpoint frequently lists internal background targets (such as media router extensions) ahead of actual pages. The helper function `pick_page_ws_url` filters targets by `type == "page"` to prevent hanging on background page targets [render/src/pixelrag_render/strategies/connection.py:22-34]().

Sources: [render/src/pixelrag_render/strategies/connection.py:1-176]()

---

## 3. Throughput Benchmarking Harness (`bench_throughput.py`)

The benchmark runner `Bench` is a measurement harness that executes a strategy, validates output correctness against cached ground truth, and reports aggregate throughput [render/src/pixelrag_render/bench/bench_throughput.py:1-18]().

### Benchmark Execution Flow

Title: "Benchmark Execution and Verification Flow"
```mermaid
graph TD
    b[""Bench""]`render/src/pixelrag_render/bench/bench_throughput.py:13` --> prep[""prepare_articles""]`render/src/pixelrag_render/bench/bench_throughput.py:51`
    prep --> gt[""generate_ground_truth""]`render/src/pixelrag_render/bench/bench_throughput.py:138`
    gt --> strat[""strategy.capture_articles""]
    strat --> verify[""Correctness Verification Threshold""]`render/src/pixelrag_render/bench/bench_throughput.py:41`
```
Sources: [render/src/pixelrag_render/bench/bench_throughput.py:13-18](), [render/src/pixelrag_render/bench/bench_throughput.py:51-114](), [render/src/pixelrag_render/bench/bench_throughput.py:138-190](), [render/src/pixelrag_render/bench/bench_throughput.py:41-44]()

### Ground Truth Caching and Correctness

To ensure optimizations do not compromise rendering fidelity, `bench_throughput.py` hashes sampled article paths to generate a unique cache key (`gt_cache_key`), validating generated tiles against cached reference images within defined mean difference thresholds (`CORRECT_THRESHOLD = 99.0`) [render/src/pixelrag_render/bench/bench_throughput.py:41-45], [render/src/pixelrag_render/bench/bench_throughput.py:132-136]().

Sources: [render/src/pixelrag_render/bench/bench_throughput.py:1-197]()

---

## 4. Optimization Findings and Bottleneck Analysis

Empirical findings from `docs/screenshot-throughput-optimization.md` outline scaling dynamics on high-core hardware (AMD EPYC 7763, 128 cores, 995GB RAM) [docs/screenshot-throughput-optimization.md:3-6]().

### Pipeline Bottlenecks

A closed queueing model analysis reveals that capture is the primary system bottleneck, governed by IPC roundtrips and GPU composite passes rather than network navigation latency [docs/screenshot-throughput-optimization.md:38-60]().

| Stage | Workers | Per-op Latency | Capacity | Bottleneck? |
| :--- | :--- | :--- | :--- | :--- |
| **Navigation** | 48 | 186ms | 258 pg/s | No |
| **Capture** | 48 | 321ms | 150 t/s | **YES** |
| **Compression** | async | ~10ms | ∞ | No (ThreadPool) |
| **Disk Write** | async | ~1ms | ∞ | No |

Sources: [docs/screenshot-throughput-optimization.md:38-54]()

### Key Performance Optimizations

1. **Direct CDP Websocket**: Bypasses the Node.js Playwright layer, lifting throughput by +14% [docs/screenshot-throughput-optimization.md:88-90]().
2. **Event-Driven Readiness**: Relies on `document.fonts.ready` and eager image loading events instead of arbitrary polling sleeps [docs/screenshot-throughput-optimization.md:90-92]().
3. **`rawFilePath` Patch**: Direct asynchronous writing of raw BGRA/JPEG buffers from Chrome's internal ThreadPool directly to disk, eliminating base64 transfer overhead [docs/screenshot-throughput-optimization.md:91-93]().
4. **Work-Stealing Queue**: Distributes article captures evenly across 48 concurrent worker processes [docs/screenshot-throughput-optimization.md:93-95]().

### Failed Approaches

- **`--in-process-gpu`**: Achieved 120 t/s but suffered from compositor surface race conditions where about:blank states were captured instead of fully rendered content (~90% correctness) [docs/screenshot-throughput-optimization.md:113-115], [docs/screenshot-throughput-optimization.md:127-141]().
- **Two-Tab Pipelining**: Dropped to 8 t/s because Chrome's main UI thread serializes `ForceRedraw` operations across tabs sharing a single process [docs/screenshot-throughput-optimization.md:115-116]().
- **External ProcessPoolExecutor JPEG**: Limited to 40 t/s due to heavy cross-process IPC memory serialization overhead [docs/screenshot-throughput-optimization.md:120-121]().

Sources: [docs/screenshot-throughput-optimization.md:1-146]()

---

# Page: Embedding and Indexing Pipeline

# Embedding and Indexing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [embed/src/pixelrag_embed/chunk.py](embed/src/pixelrag_embed/chunk.py)
- [index/src/pixelrag_index/pipelines.py](index/src/pixelrag_index/pipelines.py)
- [tests/test_incremental_rerun.py](tests/test_incremental_rerun.py)
- [tests/test_local_image_orientation.py](tests/test_local_image_orientation.py)

</details>



This page provides a high-level overview of how rendered screenshot tiles are processed into searchable vector indexes within PixelRAG. It covers the end-to-end orchestration handled by `pixelrag_index.pipelines.build` [index/src/pixelrag_index/pipelines.py:88-92](), linking to child pages for detailed technical dives into chunking, embedding, indexing, document sources, and distributed monitoring.

## Overview of the Pipeline

The embedding and indexing pipeline takes visual outputs from the rendering phase (screenshot tiles) and transforms them into a searchable vector database. This entails chunking large tiles, embedding them with a vision-language model, aggregating them into a FAISS IVF/IVFPQ index or Qdrant collection, and monitoring distributed builds.

```mermaid
graph TD
    A["Document Sources\n" + "pixelrag_index.sources"] --> B["Render & Chunk\n" + "pixelrag_embed.chunk"]
    B --> C["Embedding Generation\n" + "pixelrag_embed"]
    C --> D["FAISS / Qdrant Index\n" + "pixelrag_index.pipelines"]
    D --> E["Distributed Monitoring\n" + "pixelrag-monitor"]

    subgraph "Natural Language Space"
        A
        E
    end

    subgraph "Code Entity Space"
        B
        C
        D
    end
```
Sources: [index/src/pixelrag_index/pipelines.py:88-92](), [embed/src/pixelrag_embed/chunk.py:2-10]()

## 3.1. Tile Chunking and Embedding

After documents are rendered into large screenshot tiles (e.g., up to 8192px), they are split into manageable segments via `pixelrag_embed.chunk.chunk_article` [embed/src/pixelrag_embed/chunk.py:67-77](). Standard web tiles are split into 1024px-tall strips [embed/src/pixelrag_embed/chunk.py:49-50](), while wider sources like PDFs use a 2D grid layout [embed/src/pixelrag_embed/chunk.py:7-9](). 

Chunks are subsequently passed to the `Qwen3-VL-Embedding-2B` model to produce `float16` vector representations [embed/src/pixelrag_embed/embed.py:27-41](). For a comprehensive breakdown of CPU/MPS/GPU backends, multi-GPU scaling, and `.npz` storage formats, see [Tile Chunking and Embedding](#3.1).

```mermaid
graph TD
    A["tile_0000.png" + "index/src/pixelrag_index/pipelines.py"] --> B["chunk_article()" + "embed/src/pixelrag_embed/chunk.py"]
    B --> C["chunk_0000_00.png" + "embed/src/pixelrag_embed/chunk.py"]
    C --> D["Qwen3VLForConditionalGeneration" + "embed/src/pixelrag_embed/embed.py"]
    D --> E["float16 Vector" + "embed/src/pixelrag_embed/embed.py"]

    subgraph "Entity Mapping"
        B
        D
    end
```
Sources: [index/src/pixelrag_index/pipelines.py:127-136](), [embed/src/pixelrag_embed/chunk.py:142-182](), [embed/src/pixelrag_embed/embed.py:27-41]()

## 3.2. FAISS Index Construction

Once embeddings are written to disk, `pixelrag build-index` and `pixelrag index` aggregate them into a searchable index [index/src/pixelrag_index/pipelines.py:88-92](). The orchestration logic in `pipelines.py` manages incremental builds, checks for stale tile directories via `_needs_render` [index/src/pixelrag_index/pipelines.py:17-31](), and automatically tunes `nlist` parameters for FAISS IVF indexes.

Alternatively, PixelRAG supports a Qdrant backend for cloud-native vector storage. For details on configuration schemas in `pixelrag.yaml` and index build stages, see [FAISS Index Construction](#3.2).

Sources: [index/src/pixelrag_index/pipelines.py:17-62](), [index/src/pixelrag_index/pipelines.py:88-92]()

## 3.3. Document Sources

PixelRAG ingests content through pluggable source adapters located under `index/src/pixelrag_index/sources/`. These include `LocalSource` for markdown, text, HTML, and images (with automatic department path derivation) [index/src/pixelrag_index/pipelines.py:65-86](), `WebSource` for URL lists, `PdfSource`, and `KiwixSource` for ZIM archive extraction.

For details on source configuration parameters and adapter implementations, see [Document Sources](#3.3).

Sources: [index/src/pixelrag_index/pipelines.py:65-86](), [index/src/pixelrag_index/pipelines.py:95-100]()

## 3.4. Distributed Build Monitoring

To oversee large-scale cluster index construction, the `pixelrag-monitor` dashboard tracks shard coordination via `S3ShardCoordinator`. It reports sliding-window throughput, monitors disk capacities, and runs Gemini-based visual tile quality validations.

For a full overview of dashboard metrics and health checks, see [Distributed Build Monitoring](#3.4).

Sources: [embed/src/pixelrag_embed/chunk.py:11-26]()

---

# Page: Tile Chunking and Embedding

# Tile Chunking and Embedding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [embed/src/pixelrag_embed/chunk.py](embed/src/pixelrag_embed/chunk.py)
- [embed/src/pixelrag_embed/embed.py](embed/src/pixelrag_embed/embed.py)
- [embed/src/pixelrag_embed/embed_cpu.py](embed/src/pixelrag_embed/embed_cpu.py)
- [render/src/pixelrag_render/backends/pdf.py](render/src/pixelrag_render/backends/pdf.py)
- [tests/test_article_id.py](tests/test_article_id.py)
- [tests/test_chunk.py](tests/test_chunk.py)
- [tests/test_pdf_manifest.py](tests/test_pdf_manifest.py)
- [tests/test_pdf_page_indices.py](tests/test_pdf_page_indices.py)

</details>



This page provides a comprehensive technical breakdown of the tile processing and vector embedding subsystem in PixelRAG, covering the `pixelrag chunk` and `pixelrag embed` commands. It details how large 8192px screenshot tiles produced by `pixelshot` are split into 1024px chunks using 2D grid tiling, how the `Qwen3-VL-Embedding-2B` model generates float16 vectors across CPU, Apple Silicon MPS, and multi-GPU execution backends, and the exact structure of the resulting NPZ output files.

---

## 1. Tile Chunking (`pixelrag chunk`)

The `pixelrag chunk` utility processes article directories (ending in `.png.tiles`), transforming raw capture outputs into fine-grained chunks suitable for vision-language embedding models [embed/src/pixelrag_embed/chunk.py:2-9]().

### 2D Tiling and Viewport Constraints
While standard web page tiles are captured as vertical strips of height 8192px (`tile_height`) and a narrow viewport width (typically 875px), documents like PDFs or landscape pages often exceed standard web widths [embed/src/pixelrag_embed/chunk.py:134-136](). Because embedding models perform best when input widths match their pre-training dimensions (`_MAX_CHUNK_WIDTH = 875`), the chunker implements 2D tiling [embed/src/pixelrag_embed/chunk.py:7-9](), [embed/src/pixelrag_embed/embed.py:114-114]():
*   **Height Splitting**: Tiles are divided into strips of `CHUNK_HEIGHT = 1024` pixels [embed/src/pixelrag_embed/chunk.py:48-49]().
*   **Width Splitting**: If a tile's width exceeds `viewport_width`, it is split horizontally into columns no wider than 875px [embed/src/pixelrag_embed/chunk.py:7-9]().
*   **Fast Path**: Narrow web tiles (`w <= viewport_width` and `h <= CHUNK_HEIGHT`) are copied verbatim to avoid unnecessary overhead [embed/src/pixelrag_embed/chunk.py:159-163]().

The results are recorded in a `chunks.json` manifest containing metadata (`x_offset`, `y_offset`, `width`, `height`, `tile_index`, `chunk_index`) for every chunk [embed/src/pixelrag_embed/chunk.py:171-182](). For PDFs, `pdf.py` pre-generates a `chunks.json` immediately during rendering, allowing the chunker to pass over them cleanly [render/src/pixelrag_render/backends/pdf.py:131-143]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        N1["Raw 8192px Tile"] --> N2["2D Grid Split"]
        N2 --> N3["1024px x 875px Chunks"]
    end

    subgraph "Code Entity Space"
        E1["chunk.py: chunk_article()"] --> E2["chunk.py: _compute_tile_hashes()"]
        E2 --> E3["chunk.py: chunks.json Manifest"]
    end

    N1 -.-> E1
    N2 -.-> E2
    N3 -.-> E3
```
**Diagram 1: Logical to Code Mapping for Tile Chunking**  
Sources: [embed/src/pixelrag_embed/chunk.py:53-64](), [embed/src/pixelrag_embed/chunk.py:67-77](), [embed/src/pixelrag_embed/chunk.py:131-143]()

Sources: [embed/src/pixelrag_embed/chunk.py:2-184](), [render/src/pixelrag_render/backends/pdf.py:131-143]()

---

## 2. Vector Embedding Generation (`pixelrag embed` & `embed_cpu.py`)

Once chunking is complete, each chunk image is fed into the embedding backend to produce dense numerical representations.

### GPU Execution Path (`embed.py`)
For production-scale embedding, `embed.py` orchestrates multi-GPU execution using high-throughput engines [embed/src/pixelrag_embed/embed.py:2-11]().
*   **Device Discovery**: `resolve_gpu_ids()` parses CLI arguments (such as `"all"` or `"0,1,2,3"`) utilizing `nvidia-smi` queries or `CUDA_VISIBLE_DEVICES` to configure execution worker pools [embed/src/pixelrag_embed/embed.py:81-110]().
*   **Image Alignment**: Before inference, `_smart_resize_pil()` scales images to fit maximum pixel constraints while rounding dimensions to multiples of `_RESIZE_FACTOR = 28` to satisfy `Qwen3-VL` patch alignment requirements [embed/src/pixelrag_embed/embed.py:117-128]().
*   **Batching**: Chunks are processed in configurable batches (default batch size 128) to saturate GPU memory and maximize throughput [embed/src/pixelrag_embed/embed.py:22-25]().

### CPU and Apple Silicon MPS Path (`embed_cpu.py`)
For local testing, debugging, or macOS environments lacking CUDA, `embed_cpu.py` provides a native `transformers` pipeline [embed/src/pixelrag_embed/embed_cpu.py:2-5]().
*   **Device Resolution**: `_resolve_device()` auto-detects CUDA, Apple Silicon `mps`, or falls back to `cpu` [embed/src/pixelrag_embed/embed_cpu.py:49-59]().
*   **Precision**: Loads `Qwen3VLForConditionalGeneration` using `torch.float16` for GPU/MPS devices and `torch.float32` for CPU backends [embed/src/pixelrag_embed/embed_cpu.py:152-168]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        L1["Scan Shard Directory"] --> L2["Load & Resize Chunk Image"]
        L2 --> L3["Qwen3-VL-Embedding-2B Inference"]
        L3 --> L4["Export float16 Vectors"]
    end

    subgraph "Code Entity Space"
        E1["embed.py: scan_shard_chunks()"] --> E2["embed.py: _smart_resize_pil()"]
        E2 --> E3["embed.py: PersistentGpuWorkerPool"]
        E3 --> E4["embed.py: save_npz()"]
    end

    L1 -.-> E1
    L2 -.-> E2
    L3 -.-> E3
    L4 -.-> E4
```
**Diagram 2: Embedding Pipeline Architecture**  
Sources: [embed/src/pixelrag_embed/embed.py:78-78](), [embed/src/pixelrag_embed/embed.py:117-128](), [embed/src/pixelrag_embed/embed.py:148-153]()

Sources: [embed/src/pixelrag_embed/embed.py:2-128](), [embed/src/pixelrag_embed/embed_cpu.py:2-59]()

---

## 3. NPZ Output Format and Data Schema

The embedding process serializes output arrays into NumPy `.npz` archives per shard [embed/src/pixelrag_embed/embed.py:27-38](). These archives act as intermediate data contracts between the embedding step and the FAISS/Qdrant index builder.

| Array Name | Data Type | Shape | Description |
| :--- | :--- | :--- | :--- |
| `embeddings` | `float16` | `[N, D]` | Dense visual embedding vector (dimension $D$) |
| `article_ids` | `int64` | `[N]` | Unique Wikipedia or document article identifier |
| `tile_indices` | `int32` | `[N]` | 0-based index of the parent 8192px tile |
| `chunk_indices`| `int32` | `[N]` | 0-based index of the 1024px strip within the tile |
| `y_offsets` | `int32` | `[N]` | Y-coordinate offset of the chunk top edge in pixels |
| `tile_heights` | `int32` | `[N]` | Actual pixel height of the specific chunk |
| `page_heights` | `int32` | `[N]` | Full source page height in pixels |
| `viewport_widths`| `int32` | `[N]` | Render viewport width (capped at 875px) |
| `image_hashes` | `S32` | `[N]` | MD5 checksum of the source PNG for deduplication |
| `tile_paths` | `S512` | `[N]` | Absolute filesystem path to the chunk PNG file |
| `shard_id` | `int32` | `scalar` | Identifier for the processed shard partition |

Sources: [embed/src/pixelrag_embed/embed.py:27-41]()

---

## 4. Pipeline Integration

The chunking and embedding steps fit into the broader pipeline orchestrated by `pipelines.py` [index/src/pixelrag_index/pipelines.py:14-20]().

```mermaid
graph LR
    subgraph "Execution Stages"
        S1["render_urls / render_pdf"] --> S2["pixelrag chunk"]
        S2 --> S3["pixelrag embed"]
        S3 --> S4["pixelrag build-index"]
    end

    subgraph "Data Artifacts"
        D1["tiles.json"]
        D2["chunks.json"]
        D3["shard_NNN.npz"]
    end

    S1 -.-> D1
    S2 -.-> D2
    S3 -.-> D3
```
**Diagram 3: Pipeline Execution and Intermediate Data Artifacts**  
Sources: [index/src/pixelrag_index/pipelines.py:123-172](), [embed/src/pixelrag_embed/chunk.py:77-78](), [embed/src/pixelrag_embed/embed.py:27-38]()

Sources: [index/src/pixelrag_index/pipelines.py:14-202](), [embed/src/pixelrag_embed/chunk.py:77-78]()

---

# Page: FAISS Index Construction

# FAISS Index Construction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [embed/src/pixelrag_embed/index.py](embed/src/pixelrag_embed/index.py)
- [index/src/pixelrag_index/config.py](index/src/pixelrag_index/config.py)
- [index/src/pixelrag_index/pipelines.py](index/src/pixelrag_index/pipelines.py)
- [index/src/pixelrag_index/sources/kiwix.py](index/src/pixelrag_index/sources/kiwix.py)
- [tests/test_bug_fixes.py](tests/test_bug_fixes.py)
- [tests/test_incremental_rerun.py](tests/test_incremental_rerun.py)
- [tests/test_ivfpq_index.py](tests/test_ivfpq_index.py)
- [tests/test_local_image_orientation.py](tests/test_local_image_orientation.py)

</details>



This page details the implementation and data flow for aggregating visual chunk embeddings into a searchable FAISS (Facebook AI Similarity Search) index within PixelRAG. This stage is triggered via the `pixelrag build-index` and `pixelrag index` command-line interfaces, translating raw `.npz` vector shards and document manifests into a high-performance inverted file index.

## Purpose and Scope

The index construction subsystem bridges the embedding output space and the vector search backend used by `pixelrag serve`. It manages configuration parsing (`pixelrag.yaml`), multi-stage end-to-end pipeline execution (`pipelines.py`), robust incremental re-run checks, shard merging with vectorized deduplication, and FAISS parameter tuning (including IVF and IVFPQ quantization options).

Sources:
[index/src/pixelrag_index/pipelines.py:1-92]()
[embed/src/pixelrag_embed/index.py:1-44]()

## Configuration Schema and `pixelrag.yaml`

PixelRAG configuration is defined in `pixelrag.yaml` (or `.yml`) and loaded using `load_config()` [index/src/pixelrag_index/config.py:17-37](). The loader implements a deep-merge strategy against `DEFAULT_CONFIG` [index/src/pixelrag_index/config.py:10-14]() to ensure partial overrides do not wipe out sibling default attributes.

```python
DEFAULT_CONFIG = {
    "ingest": {"backend": "cdp", "quality": 85, "tile_height": 8192},
    "embed": {"model": "Qwen/Qwen3-VL-Embedding-2B", "device": "cuda"},
    "output": "./index",
}
```

| Section / Field | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `ingest.backend` | string | `"cdp"` | Rendering backend (`cdp`, `turbo`, etc.) |
| `ingest.quality` | int | `85` | JPEG/PNG render compression quality |
| `ingest.tile_height` | int | `8192` | Maximum vertical pixel height per tile |
| `embed.model` | string | `"Qwen/Qwen3-VL-Embedding-2B"` | Vision-Language embedding model identifier |
| `embed.device` | string | `"cuda"` | Compute target (`cuda`, `cpu`, `mps`) |
| `output` | string | `"./index"` | Target directory for tiles, embeddings, and indices |

Sources:
[index/src/pixelrag_index/config.py:1-37]()

## Pipeline Stages (`pipelines.py`)

The end-to-end orchestration is handled by `build()` in `index/src/pixelrag_index/pipelines.py` [index/src/pixelrag_index/pipelines.py:88-172](). Before rendering, it validates cache freshness and assigns departmental hierarchies.

### Incremental Re-Run Safety (`_needs_render`)
To prevent stale or mismatched tile directories when source document sets shift between runs, `_needs_render()` inspects existing `{idx}.png.tiles/tiles.json` manifests [index/src/pixelrag_index/pipelines.py:17-62](). If the recorded `source` (or legacy `url`) does not match the document currently occupying position `idx`, or if a capture is marked `complete: false`, the stale directory is purged via `shutil.rmtree()` before re-rendering.

### Department Derivation (`_department_of`)
Document hierarchies are organized by departments, determined by extracting the first subdirectory beneath the source root [index/src/pixelrag_index/pipelines.py:65-86](). Web URLs or files residing directly at the root evaluate to an empty string (`""`).

```mermaid
graph TD
    subgraph "index/src/pixelrag_index/pipelines.py"
        Build["build()"] --> LoadConfig["load_config()"]
        LoadConfig --> MakeSource["make_source()"]
        MakeSource --> DocEnum["Iterate Documents"]
        
        DocEnum --> CheckRender["_needs_render() check"]
        CheckRender -- "Stale/Missing" --> Render["Render Stage (cdp/pdf/local)"]
        CheckRender -- "Valid Cache" --> SkipRender["Skip Render"]
        
        Render --> StageChunk["Stage 2: Chunk Subprocess"]
        SkipRender --> StageChunk
        
        StageChunk --> StageEmbed["Stage 3: Embed Subprocess"]
        StageEmbed --> StageBuild["Stage 4: Build Index"]
    end
```
**Diagram 1: Pipeline Execution Flow**

Sources:
[index/src/pixelrag_index/pipelines.py:17-172]()

## Shard Merging and Deduplication (`embed/index.py`)

Once embedding shards are generated as `.npz` files, `embed/src/pixelrag_embed/index.py` loads and unifies them [index/src/pixelrag_embed/index.py:46-141]().

1. **Shard Loading**: `_load_shards()` locates all `shard_*.npz` files in the embeddings directory [index/src/pixelrag_embed/index.py:46-54]().
2. **Concatenation & Dimension Verification**: `_merge_all_shards()` performs a fast mmap-based pass to confirm uniform vector dimensions (`dim`), allocates flat output arrays, and concatenates all shards [index/src/pixelrag_embed/index.py:57-103]().
3. **Vectorized Deduplication**: It packs keys into a single `int64` array using the formula:
   $$\text{key} = \text{article\_id} \times 10^8 + \text{tile\_index} \times 10^4 + \text{chunk\_index}$$
   It then applies `np.unique(keys, return_index=True)` to strip duplicates while preserving original sequence order [index/src/pixelrag_embed/index.py:104-141]().

```mermaid
graph LR
    subgraph "embed/src/pixelrag_embed/index.py"
        Shards["shard_*.npz files"] --> LoadShards["_load_shards()"]
        LoadShards --> Merge["_merge_all_shards()"]
        
        Merge --> Concat["Concatenate Arrays (mmap)"]
        Concat --> Pack["Vectorized Key Packing: aid*1e8 + tile*1e4 + chunk"]
        Pack --> Unique["np.unique() Global Deduplication"]
        Unique --> CleanData["Unified Embeddings & Metadata"]
    end
```
**Diagram 2: Shard Merging and Deduplication Flow**

Sources:
[embed/src/pixelrag_embed/index.py:46-141]()

## FAISS Index Building and Quantization (`build_ivf`)

The core index construction function `build_ivf()` builds either an uncompressed `IndexIVFFlat` or a compressed `IndexIVFPQ` (Product Quantization) index [index/src/pixelrag_embed/index.py:143-194]().

* **Metric Type**: Since embeddings are L2-normalized during generation, inner product (`faiss.METRIC_INNER_PRODUCT`) is explicitly set. This ensures cosine similarity ranking is preserved, overriding FAISS's default L2 metric [tests/test_ivfpq_index.py:1-6]().
* **IVFPQ Compression**: When `pq_m > 0`, it builds an `IndexIVFPQ` index using `pq_m` sub-quantizers and `pq_nbits` bits per sub-quantizer. This reduces memory usage by roughly 128x (for `dim=2048`, `pq_m=64`), requiring `pq_m` to divide `dim` evenly [index/src/pixelrag_embed/index.py:143-166]().
* **Clustering (`nlist`)**: The number of Voronoi cells (`nlist`) defaults to `4096`, optimized for large document collections.

Sources:
[index/src/pixelrag_index/pipelines.py:173-195]()
[embed/src/pixelrag_embed/index.py:143-194]()
[tests/test_ivfpq_index.py:1-71]()

## Qdrant and Alternative Backends

While FAISS (`IndexIVFFlat` / `IndexIVFPQ`) serves as the default high-throughput local vector engine, PixelRAG's configuration and backend abstraction layers also support alternative database backends (such as DiskANN and Qdrant) via modular indexing scripts and serving abstractions in `serve/backends.py` [embed/src/pixelrag_embed/index.py:4-7]().

Sources:
[embed/src/pixelrag_embed/index.py:1-7]()

---

# Page: Document Sources

# Document Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [index/src/pixelrag_index/config.py](index/src/pixelrag_index/config.py)
- [index/src/pixelrag_index/sources/__init__.py](index/src/pixelrag_index/sources/__init__.py)
- [index/src/pixelrag_index/sources/kiwix.py](index/src/pixelrag_index/sources/kiwix.py)
- [index/src/pixelrag_index/sources/local.py](index/src/pixelrag_index/sources/local.py)
- [index/src/pixelrag_index/sources/pdf.py](index/src/pixelrag_index/sources/pdf.py)
- [index/src/pixelrag_index/sources/web.py](index/src/pixelrag_index/sources/web.py)
- [tests/test_bug_fixes.py](tests/test_bug_fixes.py)
- [tests/test_source_single_file.py](tests/test_source_single_file.py)
- [tests/test_web_source_urls.py](tests/test_web_source_urls.py)

</details>



## Purpose and Scope

The Document Sources subsystem [index/src/pixelrag_index/sources/]() forms the foundational ingestion layer of PixelRAG. Its primary responsibility is to abstract away the heterogeneity of various input media—such as local files, directory hierarchies, raw URL flatfiles, and compressed ZIM archives—and normalize them into a uniform stream of `Document` iterables. These documents are subsequently consumed by the rendering, chunking, and embedding pipelines.

This page covers the architectural design of the pluggable source adapters (`LocalSource`, `PDFSource`, `WebSource`, and `KiwixSource`), their underlying base classes, the configuration schema (`pixelrag.yaml`) that controls them, and the instantiation factory pattern.

---

## 1. Architectural Overview and Base Abstractions

All source adapters inherit from a common abstract base class `Source` and yield instances of the `Document` data class [index/src/pixelrag_index/sources/base.py:1-10](). The subsystem uses Python's standard iterator protocol (`__iter__` and `__len__`), allowing memory-efficient streaming of large document collections without loading entire corpuses into RAM.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NS1["UserConfigYAML"] --> NS2["SourceFactory"]
        NS3["LocalFilesOrZIM"] --> NS4["AdapterIteration"]
    end

    subgraph "CodeEntitySpace"
        CE1["pixelrag_index/config.py:make_source()"] --> CE2["pixelrag_index/sources/__init__.py:SOURCES"]
        CE2 --> CE3["LocalSource|PDFSource|WebSource|KiwixSource"]
        CE3 --> CE4["pixelrag_index/sources/base.py:Source"]
        CE4 --> CE5["pixelrag_index/sources/base.py:Document"]
    end

    NS1 -.-> CE1
    NS2 -.-> CE2
    NS3 -.-> CE3
    NS4 -.-> CE5
```
*Sources: [index/src/pixelrag_index/config.py:39-46](), [index/src/pixelrag_index/sources/__init__.py:1-13](), [index/src/pixelrag_index/sources/base.py:1-20]() *

---

## 2. Pluggable Source Adapters

PixelRAG implements four primary source adapters registered in the `SOURCES` mapping dictionary [index/src/pixelrag_index/sources/__init__.py:8-13]().

### LocalSource
The `LocalSource` adapter processes single files or recursive directory trees, auto-detecting file types based on file extensions [index/src/pixelrag_index/sources/local.py:1-55](). Supported extensions include `.pdf`, `.html`, `.htm`, `.png`, `.jpg`, `.jpeg`, `.md`, and `.txt` [index/src/pixelrag_index/sources/local.py:8-17]().

* **Single File vs. Directory Handling**: If the provided path points directly to a file, it treats it as a single-item source. Otherwise, it executes an `rglob("*")` traversal [index/src/pixelrag_index/sources/local.py:23-30]().
* **URI Generation**: Web/HTML files are converted to RFC 8089-compliant file URIs via `as_uri()`, ensuring spaces and special characters are percent-encoded without raw backslashes [tests/test_bug_fixes.py:38-54]().
* **Department Derivation**: File paths are evaluated to extract hierarchical department metadata using path matching against the base corpus directory [tests/test_bug_fixes.py:56-67]().

### PDFSource
The `PDFSource` adapter is specialized exclusively for Portable Document Format files [index/src/pixelrag_index/sources/pdf.py:1-25](). Like `LocalSource`, it accommodates both single `.pdf` files and recursive directory globs (`**/*.pdf`) [index/src/pixelrag_index/sources/pdf.py:10-18](). Each discovered file yields a `Document` with `metadata={"type": "pdf"}` [index/src/pixelrag_index/sources/pdf.py:20-22]().

### WebSource
The `WebSource` adapter ingests lists of URLs from plain-text flatfiles (one URL per line) [index/src/pixelrag_index/sources/web.py:1-88](). 
* **Parsing Rules**: Lines starting with `#` (comments) and whitespace-only lines are automatically skipped [index/src/pixelrag_index/sources/web.py:67-75]().
* **Presets**: Supports configuration presets such as `"news"`, which defines domain concurrency limits and standard cookie banner CSS selectors (`_COOKIE_BANNER_CSS`) for clean extraction [index/src/pixelrag_index/sources/web.py:19-46]().

### KiwixSource and KiwixServeManager
The `KiwixSource` adapter interfaces with ZIM archives (offline Wikipedia/Kiwix dumps), enabling zero-network local serving of HTML and image assets [index/src/pixelrag_index/sources/kiwix.py:1-195]().
* **KiwixServeManager**: Manages multiple concurrent `kiwix-serve` subprocesses in round-robin fashion across configured base ports to bypass single-process decompression bottlenecks [index/src/pixelrag_index/sources/kiwix.py:22-83]().
* **Binary Auto-Discovery & Installation**: Automatically locates `kiwix-serve` across standard search paths (`.local/bin/`, `/usr/bin/`, etc.) or downloads and unpacks `kiwix-tools` dynamically if missing [index/src/pixelrag_index/sources/kiwix.py:35-131]().
* **Process Health & TTL Watcher**: Implements active HTTP HEAD health checks (`_health_check`), automatic process group termination via POSIX signal propagation (`_kill_proc`), and an idle TTL watcher that shuts down idle instances after 5 minutes [index/src/pixelrag_index/sources/kiwix.py:133-195]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL1["ZIMArchiveInput"] --> NL2["MultiProcessManager"]
        NL2 --> NL3["RoundRobinPortCycle"]
    end

    subgraph "CodeEntitySpace"
        CE1["pixelrag_index/sources/kiwix.py:KiwixSource"] --> CE2["pixelrag_index/sources/kiwix.py:KiwixServeManager"]
        CE2 --> CE3["pixelrag_index/sources/kiwix.py:KiwixServeManager._find_binary()"]
        CE3 --> CE4["pixelrag_index/sources/kiwix.py:KiwixServeManager._start_instance()"]
        CE4 --> CE5["pixelrag_index/sources/kiwix.py:KiwixServeManager._health_check()"]
    end

    NL1 -.-> CE1
    NL2 -.-> CE2
    NL3 -.-> CE4
```
*Sources: [index/src/pixelrag_index/sources/kiwix.py:22-195]() *

---

## 3. Configuration Schema and Instantiation

Source selection is governed by the `pixelrag.yaml` configuration file and parsed via `load_config()` and `make_source()` [index/src/pixelrag_index/config.py:1-46]().

### Configuration Structure

The configuration schema supports distinct ingestion parameters and source declarations:

```yaml
ingest:
  backend: cdp
  quality: 85
  tile_height: 8192

embed:
  model: Qwen/Qwen3-VL-Embedding-2B
  device: cuda

source:
  type: local          # Options: local, pdf, web, kiwix
  path: ./documents    # Or urls_file, zim_path depending on type
```
*Sources: [index/src/pixelrag_index/config.py:10-14]()*

### Instantiation Flow

When building an index, `make_source()` extracts the `source` dictionary from the loaded configuration, pops the `type` selector (defaulting to `"local"`), expands user paths (`~`), and dynamically instantiates the appropriate adapter from the `SOURCES` registry [index/src/pixelrag_index/config.py:39-46](), [index/src/pixelrag_index/sources/__init__.py:8-13]().

---
*Sources: [index/src/pixelrag_index/config.py:1-46](), [index/src/pixelrag_index/sources/__init__.py:1-13]()*

---

# Page: Distributed Build Monitoring

# Distributed Build Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [index/src/pixelrag_index/monitor.py](index/src/pixelrag_index/monitor.py)
- [render/src/pixelrag_render/render.py](render/src/pixelrag_render/render.py)
- [tests/test_extract_text.py](tests/test_extract_text.py)
- [tests/test_network_idle.py](tests/test_network_idle.py)

</details>



The `pixelrag-monitor` dashboard provides cross-machine build monitoring for distributed index construction [index/src/pixelrag_index/monitor.py:2-4]. It tracks shard claims and worker heartbeats coordinated through S3 via `S3ShardCoordinator`, calculates sliding-window throughput and rates, monitors storage and disk allocations, and integrates Gemini Vision (`validate_tiles.py`) for automated tile quality validation [index/src/pixelrag_index/monitor.py:25,index/src/pixelrag_index/monitor.py:94-143].

---

## 1. Monitor Architecture and Shard Coordination

The monitoring subsystem acts as an observability layer for multi-node scraping and embedding pipelines. By inspecting shard state files in the S3 bucket, `pixelrag-monitor` aggregates progress across distinct builder instances [index/src/pixelrag_index/monitor.py:2-4].

Host identification is normalized from machine IDs (such as AWS instance strings or bare IP identifiers combined with process IDs) using `_extract_host()` [index/src/pixelrag_index/monitor.py:74-91]. This groups concurrent processes belonging to the same physical node into a unified view.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["S3 Shard Claims"] --> B["Global Progress Monitor"]
        B --> C["Gemini Vision Quality Check"]
    end

    subgraph "Code Entity Space"
        D["index/src/pixelrag_index/distributed.py:S3ShardCoordinator"] --> E["index/src/pixelrag_index/monitor.py:_extract_host"]
        E --> F["index/src/pixelrag_index/monitor.py:_run_validate_tiles"]
        F --> G["index/src/pixelrag_index/validate_tiles.py"]
    end

    A -.-> D
    B -.-> E
    C -.-> F
```

Sources: `index/src/pixelrag_index/monitor.py:2-12`, `index/src/pixelrag_index/monitor.py:74-91`

---

## 2. Sliding-Window Throughput and Rate Calculations

To display real-time progress without skewing due to bursty worker activity, `pixelrag-monitor` calculates sliding-window rates and formats durations [index/src/pixelrag_index/monitor.py:50-66]. 

Helper utilities format rates adaptively based on the magnitude of items processed per second, minute, or hour via `_format_rate()` [index/src/pixelrag_index/monitor.py:60-66], and compute human-readable durations via `_format_duration()` [index/src/pixelrag_index/monitor.py:50-58]. Terminal rendering is managed via ANSI escape sequences and custom ASCII progress bars (`_progress_bar()`) [index/src/pixelrag_index/monitor.py:28-48].

```mermaid
graph TD
    A["Raw Shard Progress Data"] --> B["index/src/pixelrag_index/monitor.py:_format_duration"]
    A --> C["index/src/pixelrag_index/monitor.py:_format_rate"]
    B --> D["Terminal Dashboard View"]
    C --> D
    E["index/src/pixelrag_index/monitor.py:_progress_bar"] --> D
```

Sources: `index/src/pixelrag_index/monitor.py:28-66`

---

## 3. Disk Space Alerts and Storage Monitoring

Distributed workers generate substantial intermediate data when rendering web pages and storing chunked NPZ embeddings. The monitoring tool inspects local and remote storage metrics reported through worker heartbeats, raising visual alerts when storage consumption exceeds safety thresholds on target shards.

Sources: `index/src/pixelrag_index/monitor.py:2-12`

---

## 4. Gemini-Based Tile Quality Validation

A key capability of `pixelrag-monitor` is its integration with Gemini Vision for automated visual validation of generated tiles [index/src/pixelrag_index/monitor.py:94-143]. 

When invoked, the monitor spawns local subprocesses running `validate_tiles.py` against local directories or remote S3 prefixes [index/src/pixelrag_index/monitor.py:152-231]. It handles API authentication securely by loading `.env` files via `_validate_env()` (overriding conflicting shell variables like `GOOGLE_API_KEY`) [index/src/pixelrag_index/monitor.py:100-114]. Incremental results are parsed from JSONL output files using `_parse_new_jsonl()` to track failure modes and isolate transient API errors from actual rendering defects [index/src/pixelrag_index/monitor.py:116-143].

```mermaid
graph TD
    A["index/src/pixelrag_index/monitor.py:_run_validate_tiles"] -->|Spawns| B["index/src/pixelrag_index/validate_tiles.py"]
    B -->|Queries| C["Gemini Vision API"]
    C -->|Writes JSONL| D["Results File Stream"]
    D -->|Parsed by| E["index/src/pixelrag_index/monitor.py:_parse_new_jsonl"]
    E -->|Updates State| F["Dashboard Issue Counter"]
```

Sources: `index/src/pixelrag_index/monitor.py:94-231`

---

# Page: Search API (pixelrag serve)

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

# Page: API Endpoints Reference

# API Endpoints Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [serve/src/pixelrag_serve/api.py](serve/src/pixelrag_serve/api.py)
- [serve/src/pixelrag_serve/backends.py](serve/src/pixelrag_serve/backends.py)
- [tests/test_serve_backends.py](tests/test_serve_backends.py)
- [tests/test_serve_cached_tiles.py](tests/test_serve_cached_tiles.py)
- [tests/test_serve_image_input.py](tests/test_serve_image_input.py)
- [tests/test_serve_ondemand_budget.py](tests/test_serve_ondemand_budget.py)
- [tests/test_serve_reconstruct.py](tests/test_serve_reconstruct.py)

</details>



This page provides a comprehensive technical reference for all HTTP API endpoints served by the PixelRAG backend (`serve/src/pixelrag_serve/api.py`) [serve/src/pixelrag_serve/api.py:1-492](). It covers request and response schemas, Pydantic data models, vector backends, on-demand tile rendering integration, and strict input-hardening limits designed to prevent denial-of-service (DoS) and out-of-memory (OOM) conditions.

---

## Overview

The PixelRAG API is built with FastAPI and exposes visual search, index status, vector reconstruction, and on-demand or pre-rendered tile retrieval. 

Summary of endpoints:

| HTTP Method | Path | Purpose |
|-------------|------|---------|
| POST | `/search` | Execute multimodal vector similarity search (text, image, embedding) |
| GET | `/tile/{article_id}/{tile_index}/{chunk_index}` | Retrieve a rendered tile chunk PNG/JPEG image |
| GET | `/status` | Get index status, model metadata, and backend configuration |
| GET | `/departments` | List available document departments |
| GET | `/health` | Liveness check |
| POST | `/reconstruct` | Retrieve raw embedding vectors by vector IDs |

Sources: [serve/src/pixelrag_serve/api.py:1-492](), [tests/test_serve_backends.py:1-200]()

---

## Input-Hardening and Safety Limits

To safeguard public and internal deployments against abusive payloads or resource exhaustion attacks, the API enforces several strict bounds via Pydantic validation and internal request limiters:

- **Query Batch Size**: `SearchRequest.queries` is bounded to a maximum length of 32 queries per request (`max_length=32`) [serve/src/pixelrag_serve/api.py:173-176]().
- **Result Count ($n\_docs$)**: Bounded between 1 and 1000 (`ge=1, le=1000`) [serve/src/pixelrag_serve/api.py:177-179]().
- **Image Payload Limits**: Base64-encoded image strings are checked against `_MAX_IMAGE_B64_LEN`, and decoded PIL images are guarded against decompression bombs via `_MAX_IMAGE_PIXELS` [tests/test_serve_image_input.py:45-58](). Corrupt or oversized inputs immediately return a `400 Bad Request` rather than a server-side 500 error [tests/test_serve_image_input.py:38-58]().
- **On-Demand Render Budget**: When using `--render-on-demand`, requests with `include_images=True` are capped by `_MAX_ONDEMAND_RENDERS` to prevent cascading synchronous Chrome headless rendering stalls [tests/test_serve_ondemand_budget.py:1-124]().
- **Reconstruct Vector IDs Cap**: `ReconstructRequest` restricts the batch size of requested vector IDs via `_MAX_RECONSTRUCT_IDS` to limit memory consumption during matrix reconstruction [tests/test_serve_reconstruct.py:1-18]().

Sources: [serve/src/pixelrag_serve/api.py:173-190](), [tests/test_serve_image_input.py:1-58](), [tests/test_serve_ondemand_budget.py:1-124](), [tests/test_serve_reconstruct.py:1-18]()

---

## Core Data Models

### Query

Encapsulates a single search query item, supporting text strings, base64-encoded images, or pre-computed embedding vectors.

```python
class Query(BaseModel):
    text: str | None = None
    image: str | None = None  # base64-encoded image
    embedding: list[float] | None = None  # pre-computed query embedding
```
Sources: [serve/src/pixelrag_serve/api.py:167-171]()

### SearchRequest

Defines parameters for `/search`.

```python
class SearchRequest(BaseModel):
    queries: list[Query] = Field(max_length=32)
    n_docs: int = Field(default=10, ge=1, le=1000)
    nprobe: int | None = None  # override default nprobe
    min_tile_height: int | None = None  # filter out small/blank chunks
    instruction: str | None = None  # override query embedding instruction
    include_images: bool = False  # return base64-encoded tile images
    articles_only: bool = False  # drop Wikipedia meta pages (Portal:, List_of_, …)
    department: str | None = None  # restrict search to one department via IDSelector
```
Sources: [serve/src/pixelrag_serve/api.py:173-190]()

### Hit

Represents an individual matched chunk returned by search backends (FAISS or Qdrant).

```python
class SearchHit(TypedDict):
    score: float
    vector_id: int | str
    article_id: int
    tile_index: int
    chunk_index: int
    y_offset: int
    tile_height: int
```
Sources: [serve/src/pixelrag_serve/backends.py:7-15](), [serve/src/pixelrag_serve/api.py:140-158]()

---

## Endpoint Reference

### POST /search

Executes a similarity search across the vector index using Qwen3-VL-Embedding-2B vectors or precomputed embeddings.

- **Request Body**: JSON conforming to `SearchRequest`.
- **Response Schema**: Returns a list of result objects containing ranked `Hit` elements, with optional base64-encoded tile previews if `include_images=True`.
- **Filtering**: Supports `department` pre-filtering via native FAISS `IDSelectorBatch` (or Qdrant payload filters) and `articles_only` filtering using regular expression patterns (`_META_RE`) [serve/src/pixelrag_serve/api.py:122-190](), [serve/src/pixelrag_serve/backends.py:109-138]().

```mermaid
flowchart TD
    "Client" -- "POST /search (SearchRequest)" --> "api.py"
    subgraph "PixelRAG Serve Process"
        "api.py" -- "Parse queries & check limits" --> "QueryParser"["_parse_queries()"]
        "QueryParser" -- "Text/Image/Embedding" --> "Embedder"["Embeddings Model / Cache"]
        "Embedder" -- "Query Vectors" --> "Backend"["VectorBackend.raw_search()"]
        "Backend" -- "FAISS IDSelector / Qdrant Filter" --> "Index"["FAISS/Qdrant Index"]
        "Index" -- "Raw Search Hits" --> "PostFilter"["Filter min_tile_height / Meta"]
        "PostFilter" -- "Format Results" --> "Response"["SearchResponse JSON"]
    end
    "Response" --> "Client"
```
Sources: [serve/src/pixelrag_serve/api.py:134-190](), [serve/src/pixelrag_serve/backends.py:31-158]()

### GET /tile/{article_id}/{tile_index}/{chunk_index}

Retrieves the PNG or JPEG image binary for a specific tile chunk coordinate.

- **Path Parameters**:
  - `article_id`: Integer or string identifier of the source article.
  - `tile_index`: Index of the rendered page tile.
  - `chunk_index`: Vertical chunk offset index within the tile.
- **Behavior**:
  - Checks materialized tile directories first (flat, sharded, or PDF layout) [tests/test_serve_cached_tiles.py:53-73]().
  - If missing and `--render-on-demand` is active, delegates to `OnDemandTiles` to render the page dynamically from a Kiwix ZIM archive subject to render budgets [tests/test_serve_ondemand_budget.py:1-124](), [tests/test_serve_cached_tiles.py:136-152]().
  - Returns `404` for invalid coordinates or missing assets without triggering accidental render loops [tests/test_serve_cached_tiles.py:75-88]().

```mermaid
flowchart TD
    "Client" -- "GET /tile/{aid}/{ti}/{ci}" --> "ApiRouter"["FastAPI /tile route"]
    subgraph "Tile Resolution"
        "ApiRouter" -- "Check Materialized Store" --> "Disk"{"File Exists on Disk?"}
        "Disk" -- "Yes" --> "ServeFile"["FileResponse (png/jpg)"]
        "Disk" -- "No & --render-on-demand" --> "OnDemand"["OnDemandTiles.chunk_path()"]
        "OnDemand" -- "Render from ZIM / Chrome" --> "RenderedFile"["Generate & Cache Chunk"]
        "RenderedFile" -- "Yes" --> "ServeFile"
        "OnDemand" -- "Failed / Missing" --> "NotFound"["HTTP 404"]
    end
    "ServeFile" --> "Client"
```
Sources: [tests/test_serve_cached_tiles.py:1-152](), [tests/test_serve_ondemand_budget.py:1-124]()

### GET /status

Provides introspection metadata regarding the active index and service configuration:
- Total indexed vectors (`ntotal`), vector dimensionality (`dimension`), `nlist`, and current `nprobe` [serve/src/pixelrag_serve/backends.py:17-41]().
- Model name, index storage directory, and dataset paths.

Sources: [serve/src/pixelrag_serve/backends.py:17-41]()

### GET /departments

Returns the list of available document departments derived from source directory layouts during index construction (`pixelrag index build`) [serve/src/pixelrag_serve/api.py:185-189]().

Sources: [serve/src/pixelrag_serve/api.py:185-189]()

### GET /health

Liveness probe returning a simple health confirmation:
```json
{"status": "ok"}
```

Sources: [serve/src/pixelrag_serve/api.py:1-492]()

### POST /reconstruct

Retrieves raw embedding vectors corresponding to a batch of vector IDs.

- **Request Body**: `{"vector_ids": [123, 456]}` (capped by `_MAX_RECONSTRUCT_IDS`) [tests/test_serve_reconstruct.py:1-18]().
- **Response Body**: `{"embeddings": [[0.1, ...], [0.2, ...]]}` [serve/src/pixelrag_serve/backends.py:160-198]().
- **Implementation**: Leverages FAISS direct map construction (`make_direct_map()`) or Qdrant point retrieval [serve/src/pixelrag_serve/backends.py:160-198]().

Sources: [serve/src/pixelrag_serve/backends.py:160-198](), [tests/test_serve_reconstruct.py:1-18]()

---

# Page: On-Demand Tile Rendering

# On-Demand Tile Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [serve/src/pixelrag_serve/render_ondemand.py](serve/src/pixelrag_serve/render_ondemand.py)
- [serve/src/pixelrag_serve/zim_server.py](serve/src/pixelrag_serve/zim_server.py)
- [tests/test_serve_render_queue.py](tests/test_serve_render_queue.py)

</details>



## Purpose and Scope

The `serve` layer of PixelRAG supports dynamic rendering of image tiles directly from a Kiwix ZIM archive on cache misses, removing the requirement for a pre-materialized, potentially multi-terabyte `tiles/` directory on disk [serve/src/pixelrag_serve/render_ondemand.py:1-12](). Only the source pages corresponding to vector search hits returned by retrieval are rendered lazily and subsequently cached locally [serve/src/pixelrag_serve/render_ondemand.py:3-7](). 

This page details the implementation of `OnDemandTiles`, persistent headless Chrome management, the render queue and timeout budgets, the multi-threaded `zim_server.py` alternative, and command-line flags.

Sources:
- [serve/src/pixelrag_serve/render_ondemand.py:1-12]()

## On-Demand Rendering Implementation

The core rendering engine is encapsulated in the `OnDemandTiles` class [serve/src/pixelrag_serve/render_ondemand.py:42-50](). Rather than spawning a separate browser process for every single page render—which introduces severe cold-start latencies—`OnDemandTiles` maintains a long-lived, persistent headless Chrome instance reused across requests via the Chrome DevTools Protocol (CDP) [serve/src/pixelrag_serve/render_ondemand.py:57-63]().

### The `OnDemandTiles` Class and Lifecycle

The `OnDemandTiles` constructor sets up the Kiwix base URL, target ZIM book, local cache directories, viewport widths, and chunking parameters [serve/src/pixelrag_serve/render_ondemand.py:42-56](). It also registers an exit handler to cleanly terminate the browser process and remove temporary user data directories [serve/src/pixelrag_serve/render_ondemand.py:64-76]().

When a render is triggered, `_ensure_chrome()` binds an ephemeral local port, spawns a headless Chrome child process with remote debugging enabled, and polls the `/json/version` endpoint until the browser is ready [serve/src/pixelrag_serve/render_ondemand.py:78-121]().

```mermaid
graph TD
    subgraph "Code Entity Space"
      A["OnDemandTiles.chunk_path()"] --> B["OnDemandTiles.cached_chunk_path()"]
      B --> C{"Cache Hit?"}
      C -- "No" --> D["OnDemandTiles._render_lock.acquire()"]
      D --> E["OnDemandTiles._ensure_chrome()"]
      E --> F["subprocess.Popen(chrome --remote-debugging-port)"]
      F --> G["OnDemandTiles._render_and_chunk()"]
      G --> H["pixelrag_embed.chunk.chunk_article()"]
      H --> I["os.replace() to cache_dir"]
      I --> J["OnDemandTiles._render_lock.release()"]
      C -- "Yes" --> K["Return File Path"]
      J --> K
    end
```
**Diagram: On-Demand Rendering Data Flow**

Sources:
- [serve/src/pixelrag_serve/render_ondemand.py:42-50]()
- [serve/src/pixelrag_serve/render_ondemand.py:57-63]()
- [serve/src/pixelrag_serve/render_ondemand.py:78-121]()
- [serve/src/pixelrag_serve/render_ondemand.py:130-161]()

## Render Budgets and the Render Queue

Because browser rendering is resource-intensive, PixelRAG serializes renders process-wide using a threading lock (`_render_lock`) [serve/src/pixelrag_serve/render_ondemand.py:28](). Two primary timeouts govern the behavior under high concurrency:

1. `_RENDER_TIMEOUT`: Hard ceiling (default 120 seconds, controlled by `PIXELRAG_RENDER_TIMEOUT`) for a single page render subprocess [serve/src/pixelrag_serve/render_ondemand.py:29-30]().
2. `_RENDER_QUEUE_TIMEOUT`: Maximum time a caller will wait in line for its turn at `_render_lock` before abandoning the render [serve/src/pixelrag_serve/render_ondemand.py:31-39](). 

If the queue timeout is exceeded, `chunk_path()` returns `None` rather than blocking the event loop or failing the HTTP request entirely; the search hit is still served to the client, omitting only the specific image tile [serve/src/pixelrag_serve/render_ondemand.py:34-39](), [tests/test_serve_render_queue.py:1-6]().

```mermaid
graph LR
    subgraph "Code Entity Space"
      REQ["Client Request"] --> CP["OnDemandTiles.chunk_path()"]
      CP --> LCK["_render_lock.acquire(timeout=_RENDER_QUEUE_TIMEOUT)"]
      LCK -- "Acquired" --> REN["_render_and_chunk()"]
      LCK -- "Timeout" --> GIVEUP["Return None (Graceful Degradation)"]
    end
```
**Diagram: Render Queue Contention & Graceful Shedding**

Sources:
- [serve/src/pixelrag_serve/render_ondemand.py:28-40]()
- [serve/src/pixelrag_serve/render_ondemand.py:149-160]()
- [tests/test_serve_render_queue.py:1-51]()

## ZIM HTTP Server (`zim_server.py`)

While standard Kiwix deployments rely on `kiwix-serve`, that binary is single-threaded and can create severe bottlenecks under heavy concurrent load from multiple headless Chrome processes [serve/src/pixelrag_serve/zim_server.py:1-5](). PixelRAG includes a multi-threaded alternative (`zim_server.py`) utilizing `libzim.reader.Archive` and Python's `ThreadingMixIn` [serve/src/pixelrag_serve/zim_server.py:10-21]().

Sources:
- [serve/src/pixelrag_serve/zim_server.py:1-21]()

## Command-Line Configuration

To run the search server with on-demand tile generation enabled, specific flags are passed to the serve command:

| Flag | Description |
| :--- | :--- |
| `--render-on-demand` | Enables lazy ZIM rendering on cache misses. |
| `--kiwix-url` | Base URL of the running Kiwix or `zim_server.py` instance. |
| `--kiwix-book` | Identifier/slug of the ZIM archive book. |
| `--cache-dir` | Local storage directory for rendered chunk assets. |

Sources:
- [serve/src/pixelrag_serve/render_ondemand.py:42-56]()

---

# Page: Vector Backends and Department Filtering

# Vector Backends and Department Filtering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [serve/src/pixelrag_serve/backends.py](serve/src/pixelrag_serve/backends.py)
- [tests/test_department_filter.py](tests/test_department_filter.py)
- [tests/test_department_search.py](tests/test_department_search.py)
- [tests/test_serve_backends.py](tests/test_serve_backends.py)
- [tests/test_serve_reconstruct.py](tests/test_serve_reconstruct.py)

</details>



### Purpose and Scope
This page details the vector search abstraction layer implemented in `serve/src/pixelrag_serve/backends.py`. It covers the `VectorBackend` protocol, the dual implementation for FAISS (`FaissBackend`) and Qdrant (`QdrantBackend`), memory-mapped index loading, search parameter handling with `IDSelectorBatch`, vector reconstruction via direct maps, and the department pre-filtering pipeline that restricts search domains by directory structure or article metadata.

---

### 1. The `VectorBackend` Protocol and Abstraction
PixelRAG decouples the FastAPI search endpoints from underlying vector search engines by defining a runtime-checkable protocol, `VectorBackend`. Implementations must provide uniform interfaces for similarity search (`raw_search`) and vector retrieval (`reconstruct`), while managing index configurations such as `dimension`, `nlist`, and `nprobe`.

```python
class SearchHit(TypedDict):
    score: float
    vector_id: int | str
    article_id: int
    tile_index: int
    chunk_index: int
    y_offset: int
    tile_height: int
```

The protocol mandates methods for setting and resetting `nprobe` dynamically, allowing runtime tuning of retrieval recall versus speed.

Sources:
- `serve/src/pixelrag_serve/backends.py:1-42`

---

### 2. FAISS Backend Implementation
`FaissBackend` wraps FAISS vector indexes (`IndexFlatIP`, `IndexIVFFlat`, etc.) alongside a companion `metadata.npz` NumPy archive containing structural metadata (`article_ids`, `tile_indices`, `chunk_indices`, `y_offsets`, `tile_heights`).

#### Memory-Mapped Loading
To support massive multi-gigabyte production indexes without exhausting RAM or stalling startup over network filesystems (such as NFS), `FaissBackend` checks for the `PIXELRAG_INDEX_MMAP` environment variable. When enabled, it opens indexes using `faiss.IO_FLAG_MMAP`:
```python
if os.environ.get("PIXELRAG_INDEX_MMAP"):
    self.index = faiss.read_index(index_path, faiss.IO_FLAG_MMAP)
```
This loads index headers and pages inverted lists into memory on demand via the operating system page cache.

#### Pre-Filtering with `IDSelectorBatch`
When queries include specific `article_ids` (implementing department pre-filtering), FAISS restricts the search space using an `IDSelectorBatch` rather than post-filtering results. This guarantees that top-$k$ results are fully satisfied within the filtered subset:
- For `IndexIVF` instances, it wraps the selector in a `SearchParametersIVF` object containing the configured `nprobe`.
- For flat indexes, it uses a standard `SearchParameters` object.

Filter positions are cached via `_filter_positions` using a `filter_cache_key` to avoid repeating $O(n_{\text{total}})$ `np.isin` scans across repeated queries for the same department.

#### Vector Reconstruction
Reconstruction via `reconstruct()` uses FAISS's `make_direct_map()` on IVF indexes to allow O(1) vector recovery by identifier. Invalid or out-of-range integer IDs safely return `None` rather than triggering unhandled exceptions.

Sources:
- `serve/src/pixelrag_serve/backends.py:43-178`
- `tests/test_serve_backends.py:62-84`

---

### 3. Qdrant Backend Implementation
As an alternative to FAISS, `QdrantBackend` communicates with Qdrant vector databases (including in-memory instances for testing via `QdrantClient(":memory:")`). While FAISS relies on `IDSelectorBatch` over flat NumPy metadata arrays, Qdrant encodes metadata attributes directly into point payloads (`article_id`, `tile_index`, `chunk_index`, `y_offset`, `tile_height`), executing pre-filters natively via Qdrant's payload filtering engine during vector search.

Sources:
- `tests/test_serve_backends.py:87-119`

---

### 4. Department Pre-Filtering and Article Routing
Department-based search partitioning is established during index construction and resolved at query time:

1. **Directory Structure Derivation (`_department_of`)**: During document indexing, the pipeline inspects relative file paths or file URLs against the source root directory. Files residing in subdirectories (e.g., `hr/sop_tuyen_dung.pdf`) inherit the subdirectory name (`hr`) as their department tag. Files at the root have an empty department string (`""`).
2. **Article ID Mapping**: The serve state maintains a mapping from department names to their constituent article IDs (`dept_to_aids`).
3. **Error Handling**: 
   - Requesting an unknown department returns an HTTP `404` error listing available departments.
   - Searching by department on an index lacking department metadata raises an HTTP `400` error.

Sources:
- `tests/test_department_filter.py:19-52`
- `tests/test_department_search.py:24-40`

---

### 5. Data Flow and Code-Entity Mapping Diagrams

#### Diagram 1: Search Request and Department Pre-Filtering Flow
This diagram maps natural language search requests containing department filters to the underlying FAISS code entities (`raw_search`, `_positions_for`, `IDSelectorBatch`, `SearchParametersIVF`).

```mermaid
graph TD
    ClientSearch["Natural Language Search Query"] --> ApiRoute["pixelrag_serve.api FastAPI Endpoint"]
    ApiRoute --> RawSearch["FaissBackend.raw_search"]
    RawSearch --> CheckFilter{{"article_ids provided?"}}
    CheckFilter -->|Yes| PosFor["FaissBackend._positions_for"]
    PosFor --> IsinScan["np.isin over metadata['article_ids']"]
    IsinScan --> CacheCheck{{"filter_cache_key present?"}}
    CacheKeyCheck -->|Hit| ReuseCache["Retrieve cached int64 positions"]
    CacheKeyCheck -->|Miss| StoreCache["Store positions in _filter_positions"]
    ReuseCache --> IDSel["faiss.IDSelectorBatch"]
    StoreCache --> IDSel
    IDSel --> CheckIVF{{"isinstance(self.index, faiss.IndexIVF)?"}}
    CheckIVF -->|Yes| ParamsIVF["faiss.SearchParametersIVF(sel, nprobe)"]
    CheckIVF -->|No| ParamsFlat["faiss.SearchParameters(sel)"]
    ParamsIVF --> SearchExec["self.index.search(query_vectors, k, params)"]
    ParamsFlat --> SearchExec
    CheckFilter -->|No| UnfilteredSearch["self.index.search(query_vectors, k)"]
    SearchExec --> FormatHits["Map distances/indices to SearchHit TypedDicts"]
    UnfilteredSearch --> FormatHits
```

Sources:
- `serve/src/pixelrag_serve/backends.py:93-158`
- `tests/test_serve_backends.py:130-178`

---

#### Diagram 2: Vector Reconstruction Flow
This diagram maps client-side vector reconstruction requests to the internal direct map construction and vector lookup logic in `FaissBackend`.

```mermaid
graph TD
    ClientRecon["Client /reconstruct Request (vector_ids)"] --> ValidateIDs["Validate length <= _MAX_RECONSTRUCT_IDS"]
    ValidateIDs --> ApiRoute2["pixelrag_serve.api Endpoint Handler"]
    ApiRoute2 --> ReconMethod["FaissBackend.reconstruct(vids)"]
    ReconMethod --> CheckDirectMap{{"_direct_map_built is False and hasattr(index, 'make_direct_map')"}}
    CheckDirectMap -->|Yes| BuildMap["self.index.make_direct_map()"]
    CheckDirectMap -->|No| LoopIDs["Iterate over vids"]
    BuildMap --> SetBuilt["self._direct_map_built = True"]
    SetBuilt --> LoopIDs
    LoopIDs --> TryCast["int(v) check and bounds validation (0 <= i < ntotal)"]
    TryCast -->|Valid| FaissRecon["self.index.reconstruct(i)"]
    TryCast -->|Invalid or Out-of-Bounds| AppendNone["Append None"]
    FaissRecon --> ReturnVectors["Return list[list[float] | None]"]
    AppendNone --> ReturnVectors
```

Sources:
- `serve/src/pixelrag_serve/backends.py:160-189`
- `tests/test_serve_reconstruct.py:15-19`

---

# Page: Web Frontend

# Web Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web/app/chat/page.tsx](web/app/chat/page.tsx)
- [web/app/docs/page.tsx](web/app/docs/page.tsx)
- [web/app/layout.tsx](web/app/layout.tsx)
- [web/app/page.tsx](web/app/page.tsx)
- [web/components/NavLinks.tsx](web/components/NavLinks.tsx)
- [web/components/SearchBar.tsx](web/components/SearchBar.tsx)
- [web/lib/history.ts](web/lib/history.ts)

</details>



The PixelRAG web frontend is a Next.js application housed in the `web/` directory [web/app/layout.tsx:1-94](). It provides the primary user interfaces for visual search [web/app/page.tsx:20-163](), multi-modal chat investigations powered by agents [web/app/chat/page.tsx:75-682](), and an interactive API documentation portal [web/app/docs/page.tsx:126-136](). This page provides a high-level overview of the application architecture, pages, components, and how the frontend connects to backend APIs.

## Architecture Overview

The application utilizes Next.js App Router conventions. The global layout [web/app/layout.tsx:26-94]() wraps all routes, providing a persistent navigation bar (`NavLinks`) [web/components/NavLinks.tsx:13-48]() and theme provider context. Client-side state and browser persistence are heavily utilized for search history [web/lib/history.ts:8-33]() and modal interactions.

### Diagram: Frontend Component Architecture

```mermaid
graph TD
    RootLayout[""RootLayout\nweb/app/layout.tsx:26-94""] --> NavLinks[""NavLinks\nweb/components/NavLinks.tsx:13-48""]
    RootLayout --> SearchPage[""SearchPageContent\nweb/app/page.tsx:20-163""]
    RootLayout --> ChatPage[""ChatPageInner\nweb/app/chat/page.tsx:75-683""]
    RootLayout --> DocsPage[""DocsPage\nweb/app/docs/page.tsx:126-136""]
    SearchPage --> SearchBar[""SearchBar\nweb/components/SearchBar.tsx:41-191""]
    SearchPage --> Lightbox[""Lightbox\nweb/components/Lightbox.tsx""]
    ChatPage --> Lightbox
```
Sources: [web/app/layout.tsx:26-94](), [web/components/NavLinks.tsx:13-48](), [web/app/page.tsx:20-163](), [web/app/chat/page.tsx:75-682](), [web/components/SearchBar.tsx:41-191]()

### Diagram: Natural Language Space to Code Entity Mapping

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        NL_Search[""Visual Search Box""]
        NL_Agent[""Conversational Chat Agent""]
        NL_History[""Client Storage History""]
        NL_ApiDocs[""Interactive API Docs""]
    end

    subgraph "Code_Entity_Space"
        CE_Search[""SearchPageContent\nweb/app/page.tsx:20""]
        CE_Chat[""ChatPageInner\nweb/app/chat/page.tsx:75""]
        CE_History[""getHistory / addHistory\nweb/lib/history.ts:8-21""]
        CE_Docs[""DocsPage\nweb/app/docs/page.tsx:126""]
    end

    NL_Search --> CE_Search
    NL_Agent --> CE_Chat
    NL_History --> CE_History
    NL_ApiDocs --> CE_Docs
```
Sources: [web/app/page.tsx:20-163](), [web/app/chat/page.tsx:75-682](), [web/lib/history.ts:8-33](), [web/app/docs/page.tsx:126-136]()

Sources: [web/app/layout.tsx:26-94](), [web/components/NavLinks.tsx:13-48](), [web/lib/history.ts:8-33]()

---

## Search and Chat UI

The visual search interface (`app/page.tsx`) allows users to query millions of indexed Wikipedia screenshot tiles using text, images, or a combination of both [web/app/page.tsx:44-77](). The `SearchBar` component handles drag-and-drop image uploads, clipboard pasting, and keyboard shortcuts [web/components/SearchBar.tsx:57-117](). Query history is persisted locally using helper utilities in `lib/history.ts` [web/lib/history.ts:8-33](). 

The chat interface (`app/chat/page.tsx`) handles Server-Sent Events (SSE) streaming [web/app/chat/page.tsx:153-167](), rendering thinking traces, search hits, and tile galleries dynamically.

For details on the main search page, `SearchBar`, SSE streaming, `Lightbox`, layouts, and `localStorage` persistence, see **[Search and Chat UI](#5.1)**.

Sources: [web/app/page.tsx:44-77](), [web/components/SearchBar.tsx:57-117](), [web/lib/history.ts:8-33](), [web/app/chat/page.tsx:153-167]()

---

## Agent Backend

The conversational chat experience is backed by the Claude Agent SDK and managed via Next.js API routes (`/api/chat`) or a standalone agent server [web/app/chat/page.tsx:146-151](). The agent interacts with custom tool definitions (`pixelrag_search` and `pixelrag_tile`) to perform iterative visual retrieval and reasoning across Wikipedia pages.

For a detailed explanation of proxy vs. local SDK modes, rate limiting, budget caps, retrieval-health tracking, and tool definitions, see **[Agent Backend](#5.2)**.

Sources: [web/app/chat/page.tsx:146-151]()

---

## API Documentation Page

The `/docs` route provides an interactive, self-contained API reference for developers integrating directly with `pixelrag serve` [web/app/docs/page.tsx:126-136](). It features live endpoint definitions, an interactive `ApiPlayground` component, generated `curl` snippets, and documentation on the two-step search-then-tile retrieval flow [web/app/docs/page.tsx:30-124]().

For an in-depth look at endpoint type definitions, request/response models, and the API playground, see **[API Documentation Page](#5.3)**.

Sources: [web/app/docs/page.tsx:30-136]()

---

# Page: Search and Chat UI

# Search and Chat UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web/app/chat/layout.tsx](web/app/chat/layout.tsx)
- [web/app/chat/page.tsx](web/app/chat/page.tsx)
- [web/app/docs/layout.tsx](web/app/docs/layout.tsx)
- [web/app/page.tsx](web/app/page.tsx)
- [web/components/AboutSection.tsx](web/components/AboutSection.tsx)
- [web/components/Lightbox.tsx](web/components/Lightbox.tsx)
- [web/components/SearchBar.tsx](web/components/SearchBar.tsx)
- [web/lib/history.ts](web/lib/history.ts)
- [web/next.config.ts](web/next.config.ts)
- [web/public/berkeley-logo.png](web/public/berkeley-logo.png)

</details>



## Introduction and Scope
This page details the implementation of the Next.js frontend user interface for PixelRAG, covering the main visual search page (`web/app/page.tsx`), the multi-modal `SearchBar` component (`web/components/SearchBar.tsx`), the agent chat page (`web/app/chat/page.tsx`), the interactive `Lightbox` (`web/components/Lightbox.tsx`), the `AboutSection` component (`web/components/AboutSection.tsx`), page layouts (`web/app/chat/layout.tsx`, `web/app/docs/layout.tsx`), proxy configuration (`web/next.config.ts`), and client-side history persistence (`web/lib/history.ts`).

Sources:
- [web/app/page.tsx:1-20]()
- [web/app/chat/page.tsx:1-30]()
- [web/components/SearchBar.tsx:1-40]()
- [web/components/Lightbox.tsx:1-15]()
- [web/components/AboutSection.tsx:1-19]()
- [web/lib/history.ts:1-10]()
- [web/next.config.ts:1-30]()

## Main Search Page (`web/app/page.tsx`)
The `SearchPageContent` component in `web/app/page.tsx` manages visual search interactions, query states, results grouping via `groupHitsByArticle` [web/app/page.tsx:8-8](), loading indicators, error handling, and navigation between visual search and ask modes.

### State Management & Data Flow
- `groups`: `ArticleGroup[]` grouped by article ID [web/app/page.tsx:25-25]().
- `allHits`: `Hit[]` flat array of search results [web/app/page.tsx:26-26]().
- `isLoading`: boolean tracking network requests [web/app/page.tsx:27-27]().
- `error`: string | null for capturing fetch exceptions [web/app/page.tsx:28-28]().
- `resultMeta`: object holding hit count and latency in milliseconds [web/app/page.tsx:29-32]().
- `selectedHits`: `Set<number>` for comparison selections [web/app/page.tsx:33-33]().
- `lightboxHit`: `Hit | null` controlling the active preview tile [web/app/page.tsx:34-34]().
- `mode`: `"search" | "ask"` determining whether submissions execute visual search or hand off to the `/chat` agent router [web/app/page.tsx:40-40]().

When `handleSearch` is called [web/app/page.tsx:44-107](), if `mode` is `"ask"` [web/app/page.tsx:46-46](), it encodes the query and stores base64 images in `sessionStorage` (`pixelrag:pending-image`) before pushing to `/chat` [web/app/page.tsx:47-60](). Otherwise, it invokes `search` from `web/lib/api.ts` [web/app/page.tsx:71-77](), calculates elapsed time, updates `allHits` and `groups`, records history via `addHistory` [web/app/page.tsx:87-87](), and updates URL parameters via `router.push` [web/app/page.tsx:96-96]() for browser history synchronization.

Title: "SearchPageContent Data Flow and Code Entity Mapping"
```mermaid
graph TD
    "UserInput" -->|"handleSearch(query, image)"| SearchPageContent["SearchPageContent() in web/app/page.tsx"]
    SearchPageContent -->|"mode === 'ask'"| Router["router.push(/chat) in Next.js"]
    SearchPageContent -->|"mode === 'search'"| ApiSearch["search() in web/lib/api.ts"]
    ApiSearch -->|"SearchResponse"| SearchPageContent
    SearchPageContent -->|"groupHitsByArticle()"| GroupHits["ArticleGroup[] in web/lib/types.ts"]
    SearchPageContent -->|"addHistory(query)"| HistoryModule["addHistory() in web/lib/history.ts"]
    SearchPageContent -->|"setLightboxHit(hit)"| LightboxComp["Lightbox() in web/components/Lightbox.tsx"]
    SearchPageContent -->|"setSelectedHits(hit)"| ComparePanel["ComparePanel() in web/components/ComparePanel.tsx"]
```
Sources:
- [web/app/page.tsx:1-163]()
- [web/lib/history.ts:21-33]()

## SearchBar Component (`web/components/SearchBar.tsx`)
The `SearchBar` component supports multi-modal query entry, integrating text inputs, file uploads (`fileInputRef`) [web/components/SearchBar.tsx:46-46](), drag-and-drop events (`handleDrop`) [web/components/SearchBar.tsx:92-97](), clipboard paste (`handlePaste`) [web/components/SearchBar.tsx:109-117](), and `localStorage` history retrieval [web/components/SearchBar.tsx:53-55]().

### Features and Keyboard Navigation
- **Global Shortcut**: `Cmd+K` / `Ctrl+K` listens via `window.addEventListener("keydown")` to focus the search input field [web/components/SearchBar.tsx:58-68]().
- **Image Handling**: `handleFile` uses `FileReader` to read uploaded or dropped images into base64 data URLs (`imageData`) [web/components/SearchBar.tsx:70-78]().
- **History Dropdown**: Focusing the input calls `refreshHistory()` to load recent queries from `getHistory()` [web/components/SearchBar.tsx:53-55, 168-171]().

Title: "SearchBar Event Handling and Code Entity Mapping"
```mermaid
graph TD
    "UserInteraction" -->|"TypeQuery"| TextInput["Input Component in web/components/ui/input"]
    "UserInteraction" -->|"DropOrPasteImage"| DragDrop["handleDrop() / handlePaste() in web/components/SearchBar.tsx"]
    "UserInteraction" -->|"ClickImagePlus"| FileInput["fileInputRef in web/components/SearchBar.tsx"]
    DragDrop --> HandleFile["handleFile()"]
    FileInput --> HandleFile
    HandleFile --> FileReader["FileReader API"]
    FileReader --> ImageDataState["imageData state"]
    TextInput --> QueryState["query state"]
    QueryState --> HandleSubmit["handleSubmit() in web/components/SearchBar.tsx"]
    ImageDataState --> HandleSubmit
    HandleSubmit --> OnSearchProp["onSearch(query, imageData)"]
    TextInput -->|"onFocus"| RefreshHist["refreshHistory()"]
    RefreshHist --> GetHist["getHistory() in web/lib/history.ts"]
    GetHist --> LocalStorage["localStorage"]
```
Sources:
- [web/components/SearchBar.tsx:1-203]()
- [web/lib/history.ts:8-19]()

## Chat Page and SSE Streaming (`web/app/chat/page.tsx`)
The `ChatPageInner` component in `web/app/chat/page.tsx` drives agent interactions via Server-Sent Events (SSE).

### Execution Flow and SSE Event Handling
1. **Initialization**: Checks `searchParams` for `q` and `sessionStorage` for `pixelrag:pending-image`, automatically triggering `handleSend` on mount [web/app/chat/page.tsx:104-124]().
2. **Request Submission**: `handleSend` posts conversation history to `/api/chat` using an `AbortController` [web/app/chat/page.tsx:126-151]().
3. **Stream Parsing**: Reads the response body reader chunk by chunk, decodes UTF-8 text, buffers lines, and dispatches SSE event types (`thinking`, `text`, `searching`, `search_results`, `viewing_tile`) to `handleSSEEvent` [web/app/chat/page.tsx:153-181]().

Title: "ChatPageInner SSE Streaming Architecture"
```mermaid
graph TD
    "UserMessage" -->|"handleSend()"| FetchChat["fetch('/api/chat') in web/app/chat/page.tsx"]
    FetchChat -->|"ReadableStream"| Reader["Reader.read()"]
    Reader --> Decoder["TextDecoder & Line Buffer"]
    Decoder -->|"ParsedSSELine"| SSEEvent["handleSSEEvent(msgId, event, data)"]
    SSEEvent -->|"event: thinking"| ThinkState["thinking state"]
    SSEEvent -->|"event: text"| ContentState["content state"]
    SSEEvent -->|"event: searching"| SearchingState["searching indicator"]
    SSEEvent -->|"event: search_results"| SearchResults["searches array"]
    SSEEvent -->|"event: viewing_tile"| TileView["tiles array"]
    ThinkState --> ThinkingTrace["ThinkingTrace Component"]
    ContentState --> Markdown["ReactMarkdown Component"]
    SearchResults --> TileGallery["TileGallery Component"]
```
Sources:
- [web/app/chat/page.tsx:1-181]()

## Lightbox and Result Inspection (`web/components/Lightbox.tsx`)
The `Lightbox` component provides a full-screen interactive viewer for screenshot tiles (`Hit`) returned by search results [web/components/Lightbox.tsx:10-15]().

### Features
- **Pan and Zoom**: Mouse wheel events adjust `scale` between `0.5` and `5` [web/components/Lightbox.tsx:61-68](). Dragging via `handleMouseDown`, `handleMouseMove`, and `handleMouseUp` updates `translate` coordinates (`x, y`) with `grab`/`grabbing` cursors [web/components/Lightbox.tsx:71-88]().
- **Keyboard Navigation**: `Escape` closes the lightbox, while left/right arrow keys navigate through `allHits` via `onNavigate` [web/components/Lightbox.tsx:46-54]().
- **Metadata Sidebar**: Displays article title (decoded from `hit.url`) [web/components/Lightbox.tsx:30-33](), similarity score [web/components/Lightbox.tsx:174](), rank, tile index, and direct link to Wikipedia [web/components/Lightbox.tsx:164-171]().

Sources:
- [web/components/Lightbox.tsx:1-234]()

## About Section, Layouts, and Configuration (`web/components/AboutSection.tsx`, `web/app/chat/layout.tsx`, `web/app/docs/layout.tsx`, `web/next.config.ts`)
- **`AboutSection`**: Renders the "Why pixels" narrative, 4-stage pipeline summary (`Render`, `Embed`, `Index`, `Serve`), scale statistics (8.28M Wikipedia articles, 28.1M tiles, 2048 dim, 214 GB index), research paper references, and UC Berkeley branding [web/components/AboutSection.tsx:1-137]().
- **Layouts**: `ChatLayout` and `DocsLayout` configure Next.js metadata titles and descriptions for `/chat` and `/docs` [web/app/chat/layout.tsx:1-15](), [web/app/docs/layout.tsx:1-15]().
- **`next.config.ts`**: Configures permanent redirects for `/status` to `https://status.pixelrag.ai` and API route rewrites (`/api/:path*`) targeting the backend search proxy (`PIXELRAG_SEARCH_PROXY` or `https://api.pixelrag.ai`) [web/next.config.ts:1-30]().

Sources:
- [web/components/AboutSection.tsx:1-137]()
- [web/app/chat/layout.tsx:1-15]()
- [web/app/docs/layout.tsx:1-15]()
- [web/next.config.ts:1-30]()

## Client-Side History Persistence (`web/lib/history.ts`)
The `history.ts` module manages local storage persistence for search and ask queries across two namespaces (`"search"` and `"ask"`) [web/lib/history.ts:1-6]().

### Core Functions
- `getHistory(kind: Kind)`: Safe JSON retrieval from `localStorage.getItem(keyFor(kind))`, returning up to `MAX = 10` strings [web/lib/history.ts:8-19]().
- `addHistory(query: string, kind: Kind)`: Trims queries, deduplicates existing entries, prepends the new query, truncates to 10 items, and saves back to `localStorage` [web/lib/history.ts:21-33]().
- `clearHistory(kind: Kind)`: Removes the `localStorage` key for the specified namespace [web/lib/history.ts:35-42]().

Sources:
- [web/lib/history.ts:1-42]()

---

# Page: Agent Backend

# Agent Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web/agent-server.mjs](web/agent-server.mjs)
- [web/app/api/chat/route.ts](web/app/api/chat/route.ts)
- [web/lib/api.ts](web/lib/api.ts)
- [web/lib/retrieval-health.d.mts](web/lib/retrieval-health.d.mts)
- [web/lib/retrieval-health.mjs](web/lib/retrieval-health.mjs)
- [web/lib/retrieval-health.test.mjs](web/lib/retrieval-health.test.mjs)
- [web/lib/types.ts](web/lib/types.ts)
- [web/package.json](web/package.json)

</details>



This page details how the PixelRAG chat interface leverages the Claude Agent SDK to provide its conversational capabilities. It covers the Next.js `/api/chat` route, which acts as a proxy or runs the SDK locally, and the standalone `web/agent-server.mjs` for production deployments. Key components include retrieval-health tracking via `web/lib/retrieval-health.mjs`, the definition of the `pixelrag_search` and `pixelrag_tile` tools, and the rate-limiting mechanisms in the standalone server.

For details on the alternative Codex backend and shared tooling, see [Codex Backend and Agent Tools](#5.2.1).

Sources:
- [web/agent-server.mjs:1-24]()
- [web/app/api/chat/route.ts:1-20]()

## Next.js `/api/chat` Route

The `/api/chat` route in the Next.js frontend ([web/app/api/chat/route.ts:1-11]()) serves as the primary entry point for chat interactions. It operates in two modes:

1.  **Local SDK Mode**: When the proxy environment variable is unset, the route directly initializes and executes the Claude Agent SDK within the Next.js serverless function environment.
2.  **Proxy Mode**: If configured via environment variables, the route acts as a proxy, forwarding chat requests to an external `web/agent-server.mjs` instance. This is recommended for production environments like Vercel where the native CLI binary and credentials are unavailable.

The route handles incoming `POST` requests containing chat messages and streams back responses using Server-Sent Events (SSE) via helper functions like `sseEvent` [web/app/api/chat/route.ts:53-55]().

Diagram: `/api/chat` Execution Flow

```mermaid
graph TD
    A["Web Frontend"] --> B["POST /api/chat route.ts"]
    B --> C{"Is Proxy Configured?"}
    C -- "Yes" --> D["Forward to agent-server.mjs"]
    C -- "No" --> E["Local Claude Agent SDK query()"]
    E --> F["createTools()"]
    F --> G["pixelrag_search / pixelrag_tile"]
    G --> H["PixelRAG Search API /search"]
    H --> G
    G --> E
    E --> I["SSE Stream sseEvent()"]
    D --> I
    I --> A
```
Sources:
- [web/app/api/chat/route.ts:1-279]()

## Standalone `agent-server.mjs`

The `web/agent-server.mjs` script provides a standalone SSE server that runs the Claude Agent SDK. Designed for deployment on a host where the `claude` CLI is authenticated, it uses subscription-based authentication without requiring `ANTHROPIC_API_KEY` [web/agent-server.mjs:2-10]().

### Configuration and Rate Limiting

The server accepts configuration via environment variables such as `AGENT_PORT`, `PIXELRAG_SEARCH_URL`, `CHAT_MAX_BUDGET_USD`, and `CHAT_MAX_TURNS` [web/agent-server.mjs:36-44](). To protect backend resources and subscriptions, it implements strict rate-limiting policies via `rateLimit`:
- `RL_PER_IP`: Max requests per IP per window [web/agent-server.mjs:48]().
- `RL_WINDOW_MS`: Sliding window duration (default 1 hour) [web/agent-server.mjs:49]().
- `RL_GLOBAL_DAILY`: Total daily request ceiling [web/agent-server.mjs:50]().
- `RL_MAX_CONCURRENT`: Maximum simultaneous active conversations [web/agent-server.mjs:51]().

Sources:
- [web/agent-server.mjs:1-68]()

## Retrieval-Health Tracking

Both chat implementations use `web/lib/retrieval-health.mjs` to track whether the vector index is reachable during a conversation turn. Rather than treating an unreachable search backend as an empty result set (which can cause the model to hallucinate answers from memory), `retrieval-health.mjs` classifies outcomes into `RETRIEVAL_OK`, `RETRIEVAL_BACKEND_DOWN`, and `RETRIEVAL_BAD_REQUEST` [web/lib/retrieval-health.mjs:20-22]().

If `isUngrounded()` evaluates to true (meaning the backend failed and zero successful retrievals occurred), the conversation turn is flagged as degraded and the model is instructed to halt rather than answer ungrounded [web/lib/retrieval-health.mjs:58-72]().

Sources:
- [web/lib/retrieval-health.mjs:1-75]()
- [web/lib/retrieval-health.test.mjs:1-73]()

## Tool Definitions and System Prompt

The agent interacts with the retrieval index via two specific tools defined with Zod schemas:
1.  `pixelrag_search`: Queries the visual index via text, uploaded image, or both [web/app/api/chat/route.ts:87-106](). Returns ranked hits with article URLs, tile indices, and chunk range metadata (`pages`) [web/app/api/chat/route.ts:89]().
2.  `pixelrag_tile`: Fetches specific rendered screenshot tiles for visual reading and verification [web/app/api/chat/route.ts:164-171]().

The `SYSTEM_PROMPT` mandates that the model always execute search and tile inspection steps before formulating answers, explicitly forbidding reliance on internal parametric memory for factual queries [web/app/api/chat/route.ts:35-51]().

Diagram: Agent Tooling and Search Architecture

```mermaid
graph TD
    subgraph "Agent Runtime Space"
        SDK["Claude Agent SDK query()"]
        Tools["createTools()"]
        Health["createRetrievalHealth()"]
    end

    subgraph "Search API Space"
        Search["POST /search"]
        Tile["GET /tile/:article_id/:tile/:chunk"]
    end

    SDK --> Tools
    Tools --> Health
    Tools -- "Fetch Search Results" --> Search
    Tools -- "Fetch Rendered Tiles" --> Tile
    Search -- "SearchResponse Hits" --> Tools
    Tile -- "PNG/JPEG Tile" --> Tools
    Tools -- "Tool Result Content" --> SDK
```

Sources:
- [web/app/api/chat/route.ts:35-180]()
- [web/lib/retrieval-health.mjs:39-41]()

---

# Page: Codex Backend and Agent Tools

# Codex Backend and Agent Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deploy/CODEX.md](deploy/CODEX.md)
- [deploy/pixelrag-agent-codex.conf](deploy/pixelrag-agent-codex.conf)
- [web/lib/agent-tools.mjs](web/lib/agent-tools.mjs)
- [web/lib/codex-backend.mjs](web/lib/codex-backend.mjs)
- [web/lib/codex-backend.test.mjs](web/lib/codex-backend.test.mjs)
- [web/lib/codex-mcp.mjs](web/lib/codex-mcp.mjs)

</details>



## Purpose and Scope

The Codex backend path (`CHAT_BACKEND=codex`) provides an alternative to the default Claude Agent SDK within the PixelRAG chat system. Instead of querying the Claude SDK directly, this subsystem invokes the logged-in Codex CLI (`codex exec`) in non-interactive JSON mode, attaching a per-conversation stdio Model Context Protocol (MCP) bridge (`codex-mcp.mjs`) to expose PixelRAG search and tile retrieval capabilities (`agent-tools.mjs`). 

This page details the implementation of the HTTP bridge, the subprocess lifecycle management, Zod-validated tool schemas, the MCP JSON-RPC protocol translation layer, testing harnesses, and the systemd deployment configuration.

Sources: `web/lib/codex-backend.mjs:1-18`, `deploy/CODEX.md:1-10`

---

## Architecture and Data Flow

The following diagram maps the natural language chat request from the web frontend through the Codex backend subprocess, HTTP bridge, and MCP server back to the PixelRAG search API.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQuery[""User Chat Prompt & Optional Image""] --> AgentServer[""agent-server.mjs / Next.js API""]
    end

    subgraph "Code Entity Space"
        AgentServer -->|Calls| RunCodex[""runCodex() in codex-backend.mjs""]
        RunCodex -->|Spawns| CodexCLI[""codex exec --json""]
        CodexCLI -->|Stdio JSON-RPC| CodexMCP[""codex-mcp.mjs""]
        CodexMCP -->|HTTP POST + Bearer Token| Bridge[""http.createServer() bridge in codex-backend.mjs""]
        Bridge -->|Validates Schema| ToolCall[""codexTool() / createTools()""]
        ToolCall -->|HTTP /search & /tile| SearchAPI[""PixelRAG Search API (SEARCH_URL)""]
        CodexCLI -->|stdout streaming events| ParseStream[""readline.createInterface() stdout parser""]
        ParseStream -->|Emits SSE events| SendCallback[""send('text' | 'thinking', data)""]
    end

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
Sources: `web/lib/codex-backend.mjs:16-118`, `web/lib/codex-mcp.mjs:1-29`, `deploy/CODEX.md:1-12`

---

## Codex Backend Execution Engine (`runCodex`)

The primary orchestration function `runCodex` manages ephemeral execution directories, secure random token generation, an internal HTTP bridge server for tool dispatch, process spawning, stream parsing, and timeout handling.

### Key Implementation Details
* **Ephemeral Sandboxing**: Creates a temporary directory via `mkdtemp` (`[web/lib/codex-backend.mjs:17]()`) and passes `--sandbox read-only`, `--disable shell_tool`, `--disable code_mode`, `--enable code_mode_host`, and restricts available tools (`[web/lib/codex-backend.mjs:54-55]()`).
* **HTTP Bridge**: Sets up an ephemeral `http.createServer` instance bound to `127.0.0.1` (`[web/lib/codex-backend.mjs:23-53]()`). All requests require a matching `Authorization: Bearer <token>` header (`[web/lib/codex-backend.mjs:25]()`).
* **Subprocess Spawning**: Invokes `spawn(process.env.CODEX_BIN || "codex", args)` with piped stdio (`[web/lib/codex-backend.mjs:73]()`). If an uploaded image is provided, it validates the data URL pattern (`[web/lib/codex-backend.mjs:64-66]()`), writes a restricted file (`[web/lib/codex-backend.mjs:67-68]()`), and passes `--image` (`[web/lib/codex-backend.mjs:69]()`).
* **Event Parsing**: Consumes `child.stdout` line-by-line using `readline.createInterface` (`[web/lib/codex-backend.mjs:96]()`). Recognizes `item.completed` events for `agent_message` (mapped to text SSE events) and `reasoning` (mapped to thinking SSE events), alongside `turn.failed` or `error` events (`[web/lib/codex-backend.mjs:99-105]()`).
* **Cancellation & Timeouts**: Enforces `CHAT_CODEX_TIMEOUT_MS` (defaulting to 180,000ms) and listens to AbortSignals, sending `SIGTERM` followed by a 2-second fallback `SIGKILL` (`[web/lib/codex-backend.mjs:45-50]`, `[web/lib/codex-backend.mjs:91]()`).

Sources: `web/lib/codex-backend.mjs:16-118`

```mermaid
graph TD
    Start[""runCodex()""] --> MkDir[""mkdtemp() sandbox""]
    MkDir --> StartBridge[""http.createServer() ephemeral port""]
    StartBridge --> SpawnCodex[""spawn('codex', args)""]
    SpawnCodex --> PipeStdin[""child.stdin.end(textPrompt)""]
    PipeStdin --> ReadStdout[""readline on child.stdout""]
    ReadStdout --> ParseEvent[""JSON.parse(line)""]
    ParseEvent -->|"item.completed (agent_message)"| SendText[""send('text', ...)""]
    ParseEvent -->|"item.completed (reasoning)"| SendThink[""send('thinking', ...)""]
    ParseEvent -->|"turn.failed / error"| CaptureErr[""Record failure message""]
    ReadStdout -->|"Process close"| Cleanup[""Clear timeout, close bridge, rm temp dir""]

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
Sources: `web/lib/codex-backend.mjs:16-118`

---

## MCP Bridge and Shared Tools (`codex-mcp.mjs` and `agent-tools.mjs`)

Model Context Protocol (MCP) communication between the Codex CLI process and the PixelRAG backend is mediated by `codex-mcp.mjs`, which translates stdio JSON-RPC messages to HTTP requests targeting the internal bridge server.

### Stdio MCP Protocol Translation (`codex-mcp.mjs`)
* Reads JSON-RPC lines from `process.stdin` (`[web/lib/codex-mcp.mjs:7]()`).
* Intercepts `initialize` and `ping` requests to respond directly (`[web/lib/codex-mcp.mjs:12-15]()`).
* Relays `tools/list` and `tools/call` via `fetch` to the ephemeral HTTP endpoint, attaching the conversation bearer token and a 65-second timeout (`[web/lib/codex-mcp.mjs:16-20]()`).

### Shared Tool Definitions (`agent-tools.mjs` and `codex-backend.mjs`)
* **`codexTool` Wrapper**: Wraps Zod object schemas (`[web/lib/codex-backend.mjs:11-14]()`) into standard tool declarations with read-only hints and invocation handlers.
* **`pixelrag_search`**: Handles natural language queries, image-plus-text joint queries, and returns ranked hit structures containing article URLs, scores, and valid page chunk ranges (`[web/lib/agent-tools.mjs:23-83]()`).
* **`pixelrag_tile`**: Fetches specific tile images by `article_id`, `tile_index`, and `chunk_index`, returning base64-encoded image payloads for visual context inspection (`[web/lib/agent-tools.mjs:85-116]()`).

Sources: `web/lib/codex-mcp.mjs:1-29`, `web/lib/codex-backend.mjs:11-14`, `web/lib/agent-tools.mjs:21-118`

---

## Testing and Reliability (`codex-backend.test.mjs`)

The test suite in `web/lib/codex-backend.test.mjs` validates the MCP protocol handler, tool validation logic, and SSE event translation without requiring live model calls or external API keys.

### Test Scenarios
* **Fake CLI Adapter**: Implements a mock CLI process in Node.js that simulates `initialize`, `tools/list`, and `tools/call` over stdio (`[web/lib/codex-backend.test.mjs:11-41]()`).
* **Event Conversion**: Asserts that simulated reasoning items and tool responses correctly trigger expected callback sequences (`[web/lib/codex-backend.test.mjs:60-62]()`).
* **Error Handling & Limits**: Exercises failure flags, abort signals, invalid uploaded image payloads, and `maxToolCalls` enforcement (`[web/lib/codex-backend.test.mjs:63-74]()`).
* **Schema Validation**: Ensures Zod input schemas reject invalid coordinate types (e.g., string instead of integer) prior to retrieval invocation (`[web/lib/codex-backend.test.mjs:95-101]()`).

Sources: `web/lib/codex-backend.test.mjs:1-102`

---

## Production Deployment (`deploy/CODEX.md` and `pixelrag-agent-codex.conf`)

Production operation of the Codex backend requires systemd configuration overrides and specific OS user accounts possessing valid Codex CLI authentication.

### Prerequisites and Environment Variables
* Requires Node.js 22+, existing web dependencies, Codex CLI `0.159.1` (tested version), and a completed `codex login` session under the designated service account (`[deploy/CODEX.md:11-13]()`).
* **Key Configuration Variables**:
  * `CHAT_BACKEND=codex`: Selects the Codex agent backend (`[deploy/CODEX.md:3]`, `[deploy/pixelrag-agent-codex.conf:10]()`).
  * `CODEX_BIN`: Path to the Codex CLI binary (`[deploy/pixelrag-agent-codex.conf:11]()`).
  * `CHAT_CODEX_TIMEOUT_MS`: Wall-time timeout bounds (default `180000`) (`[deploy/CODEX.md:22]`, `[deploy/pixelrag-agent-codex.conf:12]()`).

### Systemd Integration (`pixelrag-agent-codex.conf`)
The systemd drop-in configuration file `pixelrag-agent-codex.conf` executes the service under the dedicated user `zlab-ssd1` to inherit its authenticated Codex session state:

```ini
[Service]
User=zlab-ssd1
Group=zlab-ssd1
WorkingDirectory=/home/yichuan/visrag/web
Environment=HOME=/home/zlab-ssd1
Environment=CODEX_HOME=/home/zlab-ssd1/.codex
Environment=CHAT_BACKEND=codex
Environment=CODEX_BIN=/home/zlab-ssd1/.local/bin/codex
Environment=CHAT_CODEX_TIMEOUT_MS=180000
ExecStart=
ExecStart=/home/yichuan/.nix-profile/bin/node /home/yichuan/visrag/web/agent-server.mjs
```

Administrators install and activate the drop-in using systemctl commands (`[deploy/CODEX.md:39-48]`). Health endpoints verify operational status by returning `backend: "codex"` (`[deploy/CODEX.md:49-51]`).

Sources: `deploy/CODEX.md:1-62`, `deploy/pixelrag-agent-codex.conf:1-15`

---

# Page: API Documentation Page

# API Documentation Page

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web/app/docs/page.tsx](web/app/docs/page.tsx)
- [web/app/layout.tsx](web/app/layout.tsx)
- [web/components/NavLinks.tsx](web/components/NavLinks.tsx)

</details>



This page details the interactive API documentation available at the `/docs` route of the PixelRAG web application (`web/app/docs/page.tsx`). It covers the structure of the API endpoint definitions, the `endpoints` array that drives the documentation, the `ApiPlayground` component for interactive testing, `ShellBlock` for `curl` examples, and the `MethodBadge` and `TypeBadge` UI components. It also explains the typical two-step search-then-tile flow for interacting with the PixelRAG API.

## Endpoint Type Definitions

The API documentation is built upon a set of TypeScript interface definitions that describe the structure of API requests and responses. These interfaces, `Field` and `Endpoint`, are crucial for defining the schema of each API endpoint.

The `Field` interface defines a single field within a request or response body. It includes properties such as `name`, `type`, `required` (optional), `description` (optional), and `children` (optional, for nested objects).

The `Endpoint` defines the complete structure of an API endpoint. Key properties include:
*   `id`: A unique identifier for the endpoint.
*   `method`: The HTTP method (e.g., "GET", "POST").
*   `path`: The URL path of the endpoint.
*   `summary`: A brief description of the endpoint's purpose.
*   `description`: A more detailed explanation.
*   `requestFields`: An array of `Field` objects describing the request body.
*   `responseFields`: An array of `Field` objects describing the response body.
*   `curlPrefix`: The base `curl` command for the endpoint.
*   `defaultBody`: Default JSON body for POST requests.
*   `defaultParams`: Default URL parameters for GET requests.
*   `buildPath`: An optional function to dynamically construct the path based on parameters.

### Data Model for API Entities

The following diagram maps the documentation interface definitions to the logical structure used by the Next.js frontend to render the `/docs` page.

```mermaid
classDiagram
    class "Endpoint" {
        +String id
        +String method
        +String path
        +String summary
        +String description
        +Field[] requestFields
        +Field[] responseFields
        +String curlPrefix
        +String defaultBody
    }
    class "Field" {
        +String name
        +String type
        +Boolean required
        +String description
        +Field[] children
    }
    Endpoint *-- Field : "requestFields"
    Endpoint *-- Field : "responseFields"
    Field *-- Field : "children"
```
**Diagram: API Documentation Schema**  
Sources: [web/app/docs/page.tsx:8-28]()

Sources: [web/app/docs/page.tsx:8-28]()

## The `endpoints` Array

The core of the API documentation is the `endpoints` array [web/app/docs/page.tsx:30-124](). This array is an instance of `Endpoint[]` and contains the definitions for all documented API endpoints. Each object in this array corresponds to a specific API route and provides all the necessary information for its documentation and interactive testing.

Currently, the `endpoints` array defines the following API routes:

*   **`/search` (POST)**: Used to search for visually similar tiles based on text, image, or embedding queries. It returns `article_id`, `tile_index`, and `chunk_index` for matching tiles [web/app/docs/page.tsx:32-68]().
    *   Example `defaultBody`: `{"queries": [{"text": "solar system"}], "n_docs": 5}` [web/app/docs/page.tsx:67]().
*   **`/tile/{article_id}/{tile_index}/{chunk_index}` (GET)**: Retrieves the actual screenshot image for a given `article_id`, `tile_index`, and `chunk_index` obtained from a `/search` result [web/app/docs/page.tsx:70-90]().
    *   Example `defaultParams`: `article_id=698618&tile_index=0&chunk_index=0` [web/app/docs/page.tsx:85]().
*   **`/status` (GET)**: Provides metadata about the FAISS index, including vector count, dimension, model, and configuration [web/app/docs/page.tsx:92-111]().
*   **`/health` (GET)**: A simple health check endpoint that returns `{"status": "ok"}` [web/app/docs/page.tsx:113-123]().

The `DocsPage` component iterates over this `endpoints` array to render the documentation for each endpoint [web/app/docs/page.tsx:126-150]().

Sources: [web/app/docs/page.tsx:30-124](), [web/app/docs/page.tsx:126-150]()

## ApiPlayground Component

The `ApiPlayground` component is a key interactive element of the API documentation page imported from `@/components/ApiPlayground` [web/app/docs/page.tsx:6](). It allows users to directly interact with the API endpoints by providing input fields for request bodies and parameters, executing the requests, and displaying the responses.

The `ApiPlayground` component receives an `Endpoint` object as a prop, which it uses to dynamically render the appropriate UI for input and display. It handles:
*   Rendering input fields for `defaultBody` (for POST requests) and `defaultParams` (for GET requests).
*   Constructing the full API URL, potentially using the `buildPath` function defined in the `Endpoint` object [web/app/docs/page.tsx:27]().
*   Executing the HTTP request to the PixelRAG API.
*   Displaying the raw JSON response or the image data for `/tile` requests.
*   Generating `curl` examples using the underlying shell block wrappers.

Sources: [web/app/docs/page.tsx:6](), [web/app/docs/page.tsx:27]()

## ShellBlock curl Examples

For each API endpoint, the documentation page provides a `curl` example configuration. This setup displays the `curl` command that can be used to replicate the API request from the command line.

The `curl` command is constructed using the `curlPrefix` property of the `Endpoint` object [web/app/docs/page.tsx:24](), combined with the `defaultBody` or `defaultParams` as appropriate. For instance, the `/search` endpoint's `curlPrefix` is defined as:
```typescript
curlPrefix: `curl -X POST https://pixelrag.ai/api/search \\
  -H "Content-Type: application/json"`,
```
[web/app/docs/page.tsx:65-66]()
This provides a ready-to-use command for developers to integrate with their own tools.

Sources: [web/app/docs/page.tsx:24](), [web/app/docs/page.tsx:65-66]()

## MethodBadge and TypeBadge UI Components

To enhance readability and provide quick visual cues, the documentation page utilizes badge components imported from `@/components/ui/badge` [web/app/docs/page.tsx:5]().

*   **`MethodBadge`**: This component displays the HTTP method (e.g., "GET", "POST") for each endpoint in a visually distinct badge. This helps users quickly identify the type of operation an endpoint performs [web/app/docs/page.tsx:18]().
*   **`TypeBadge`**: This component is used to display the data type of fields within request and response schemas (e.g., "string", "number", "boolean", "Query[]", "Hit[]") [web/app/docs/page.tsx:10](). It helps in understanding the expected data format for each parameter.

These badges are rendered dynamically based on the `method` and `type` properties defined in the `Endpoint` and `Field` interfaces, respectively.

Sources: [web/app/docs/page.tsx:5](), [web/app/docs/page.tsx:10](), [web/app/docs/page.tsx:18]()

## Two-Step Search → Tile Flow

A common interaction pattern with the PixelRAG API involves a two-step process:
1.  **Search**: A client first makes a `POST` request to the `/search` endpoint [web/app/docs/page.tsx:32-68](). This request can include text, image, or embedding queries. The response contains a list of `Hit` objects [web/app/docs/page.tsx:52-62](), each providing `article_id`, `tile_index`, and `chunk_index` for matching screenshot chunks.
2.  **Retrieve Tile**: Once the relevant `article_id`, `tile_index`, and `chunk_index` are identified from the search results, the client then makes a `GET` request to the `/tile/{article_id}/{tile_index}/{chunk_index}` endpoint [web/app/docs/page.tsx:70-90](). This request fetches the actual PNG image data of the specific screenshot chunk.

This two-step flow allows for efficient searching across a large index of visual information, followed by on-demand retrieval of the visual content itself.

### Code Execution Flow

The following sequence diagram illustrates how the `ApiPlayground` component interacts with the backend endpoints defined in the `endpoints` array, bridging the client interface with the serve layer and vector indices.

```mermaid
sequenceDiagram
    participant C as "ApiPlayground(Client)"
    participant S as "FastAPI(ServeLayer)"
    participant F as "FAISSIndex"
    participant T as "TileStorage"

    Note over C,S: "Step 1: Search Flow"
    C->>S: "POST /search { queries: [{ text: '...' }] }"
    activate S
    S->>F: "Search(embedding)"
    F-->>S: "List[Hit]"
    S-->>C: "{ results: [{ hits: [...] }] }"
    deactivate S

    Note over C,S: "Step 2: Tile Retrieval Flow"
    C->>S: "GET /tile/{article_id}/{tile_index}/{chunk_index}"
    activate S
    S->>T: "fetch_tile(article_id, tile_index, chunk_index)"
    T-->>S: "binary PNG"
    S-->>C: "image/png"
    deactivate S
```
**Diagram: Search and Tile Retrieval Workflow**  
Sources: [web/app/docs/page.tsx:32-68](), [web/app/docs/page.tsx:70-90]()

Sources: [web/app/docs/page.tsx:32-68](), [web/app/docs/page.tsx:70-90]()

---

# Page: Model Training

# 6. Model Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [demos/quickstart.ipynb](demos/quickstart.ipynb)
- [train/README.md](train/README.md)
- [train/docs/natural_filtered_v2.md](train/docs/natural_filtered_v2.md)
- [train/docs/synthetic_data_pipeline.md](train/docs/synthetic_data_pipeline.md)

</details>



This section provides a high-level overview of the LoRA fine-tuning sub-project for the `Qwen3-VL-Embedding-2B` model. The goal is to adapt this vision-language model for effective visual document retrieval within the PixelRAG system, specifically reaching a peak QA score of approximately 0.785 on the `miniv8` test set [train/README.md:7-10]().

The `train` component of PixelRAG is managed as a separate `uv` project with its own pinned environment, including specific versions of PyTorch (`2.9.1+cu129`), `transformers` (`4.57.1`), and cuDNN (`9.20.0.48`) [train/README.md:100-106](). This isolation ensures numerical stability and prevents dependency conflicts with the core rendering or serving pipelines.

For detailed information on the synthetic data generation process, refer to the [Synthetic Training Data Pipeline](#6.1) page. For specifics on the fine-tuning recipes and environment setup, see the [SFT Training Recipes](#6.2) page.

## Training Workflow Overview

The fine-tuning process transitions from raw Wikipedia screenshots to a specialized embedding space where visual features (like tables and charts) are mapped to natural language queries.

### Visual to Code Entity Mapping
The following diagram illustrates how the conceptual training stages map to specific scripts and data entities within the `train/` directory.

```mermaid
graph LR
    subgraph "Natural Language & Visual Space"
        "User Queries"
        "Wikipedia Tiles"
    end

    subgraph "Code Entity Space (train/)"
        "Wikipedia Tiles" --> "generate_query_pairs.py"
        "generate_query_pairs.py" --> "raw_query_pairs.jsonl"
        "raw_query_pairs.jsonl" --> "filter_self_contained.py"
        "filter_self_contained.py" --> "mine_hard_negatives.py"
        "mine_hard_negatives.py" --> "screenshot-training-natural-filtered-v2"
        "screenshot-training-natural-filtered-v2" --> "LlamaFactory SFT"
    end

    subgraph "Model Space"
        "LlamaFactory SFT" --> "PeftModel"
        "PeftModel" --> "adapter_model.safetensors"
    end
```
Sources: [train/docs/synthetic_data_pipeline.md:14-67](), [train/README.md:34-45]()

## Synthetic Training Data Pipeline

The synthetic data generation pipeline is the engine for creating the `screenshot-training-natural-filtered-v2` dataset. This pipeline produces approximately 115,593 high-quality query-screenshot-chunk pairs with a join success rate of 100% [train/docs/natural_filtered_v2.md:81-97]().

The pipeline consists of two primary tracks:
1. **Visual Query Pipeline**: Uses Gemini (e.g., `gemini-2.0-flash-001`) to read screenshot chunks and generate Q/A pairs, followed by rigorous filtering for naturalness and style fit using scripts like `clean_queries_simpleqa_style.py` [train/docs/synthetic_data_pipeline.md:16-46](), [train/docs/natural_filtered_v2.md:68-73]().
2. **Text Warmup Pipeline**: Generates text-only Q/A pairs from `text_baseline.db` to provide a baseline alignment before visual training begins [train/docs/synthetic_data_pipeline.md:48-66]().

For a detailed breakdown of the filtering logic and Hugging Face upload procedures, see [Synthetic Training Data Pipeline](#6.1).

Sources: [train/docs/synthetic_data_pipeline.md:1-67](), [train/docs/natural_filtered_v2.md:1-114]()

## SFT Training Recipes

The Supervised Fine-Tuning (SFT) recipes utilize the LlamaFactory framework to apply LoRA (Low-Rank Adaptation) to the `Qwen3-VL-Embedding-2B` base model [train/README.md:7-10]().

### SFT Execution Flow
This diagram shows the relationship between the training configuration and the resulting model artifacts.

```mermaid
graph TD
    "train_hn.jsonl" --> "prepare_sft_data.py"
    "prepare_sft_data.py" --> "LlamaFactory"
    "YAML Recipes" --> "LlamaFactory"
    "LlamaFactory" --> "ckpt200/adapter_config.json"
    "LlamaFactory" --> "ckpt200/adapter_model.safetensors"
    "ckpt200/adapter_model.safetensors" --> "PeftModel.from_pretrained()"
```
Sources: [train/README.md:18-45](), [train/docs/synthetic_data_pipeline.md:1-10]()

The training configuration focuses on **ViT LoRA + text warmup + hard negatives** [train/README.md:8-9](). The best overall checkpoint released is `lora_vit/ckpt200`, which is a standard PEFT adapter of approximately 102 MB [train/README.md:24-27]().

For an in-depth explanation of the YAML recipe variants (2x/3x/5x/9x) and environment pins, please visit [SFT Training Recipes](#6.2). For model evaluation helpers (`eval_baseline.py`, `eval_multiimage.py`) and vLLM configs, see [Training Evaluation Scripts](#6.3).

Sources: [train/README.md:7-45](), [train/docs/synthetic_data_pipeline.md:1-10]()

---

# Page: Synthetic Training Data Pipeline

# Synthetic Training Data Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/29058_1780726525.mp4](assets/29058_1780726525.mp4)
- [train/docs/natural_filtered_v2.md](train/docs/natural_filtered_v2.md)
- [train/docs/synthetic_data_pipeline.md](train/docs/synthetic_data_pipeline.md)
- [train/filter_self_contained.py](train/filter_self_contained.py)
- [train/generate_query_pairs.py](train/generate_query_pairs.py)
- [train/generate_text_query_pairs.py](train/generate_text_query_pairs.py)
- [train/run_generate_batches.sh](train/run_generate_batches.sh)

</details>



## Purpose and Scope

This page details the end-to-end synthetic training data pipeline for generating the `screenshot-training-natural-filtered-v2` dataset (`Chrisyichuan/screenshot-training-natural-filtered-v2`). This dataset is used to fine-tune the `Qwen3-VL-Embedding-2B` model for visual document retrieval. The pipeline produces approximately 115K high-quality query-screenshot-chunk pairs with mined hard negatives, derived from raw Wikipedia screenshot tiles and text passages.

Sources: [train/docs/synthetic_data_pipeline.md:1-8](), [train/docs/natural_filtered_v2.md:3-9]()

---

## Pipeline Architecture and Code Entity Mapping

The synthetic data generation architecture is split into two primary workflows: the Visual Query Pipeline, which processes screenshot tiles via multimodal models, and the Text Warmup Pipeline, which handles text-only passage queries.

### Visual Query Pipeline Architecture

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Wikipedia Screenshot Tiles"] --> B["Visual Q/A Generation"]
        B --> C["Self-Contained Query Filtering"]
        C --> D["Hard-Negative Mining"]
        D --> E["VQA False-Negative Removal"]
        E --> F["SimpleQA Naturalness Scoring"]
        F --> G["Strict Subset Export & Splitting"]
        G --> H["Hugging Face Upload"]
    end

    subgraph "Code Entity Space"
        I["kiwix_tiles/ & index.jsonl"] --> J["train/generate_query_pairs.py"]
        J -- "classify_batch / parse_batch_response" --> K["train/filter_self_contained.py"]
        K --> L["mine_hard_negatives.py"]
        L --> M["filter_hard_negatives_vqa.py"]
        M --> N["clean_queries_simpleqa_style.py"]
        N --> O["export_natural_filtered_v2.py & split_first5_chunks.py"]
        O --> P["prepare_hf_dataset.py & upload_hf_dataset.py"]
    end
```
**Diagram: Visual Query Pipeline Mapping to Code Entities**
Sources: [train/docs/synthetic_data_pipeline.md:12-46](), [train/generate_query_pairs.py](), [train/filter_self_contained.py]()

### Text Warmup Pipeline Architecture

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Text Passage DB"] --> B["Text Q/A Pair Generation"]
        B --> C["Self-Contained Filtering"]
        C --> D["Text Hard-Negative Mining"]
        D --> E["LLM False-Negative Filtering"]
        E --> F["Text Warmup Dataset"]
    end

    subgraph "Code Entity Space"
        G["text_baseline.db"] --> H["train/generate_text_query_pairs.py"]
        H --> I["train/filter_self_contained.py"]
        I --> J["mine_text_hard_negatives.py"]
        J --> K["filter_text_hard_negatives_llm.py"]
        K --> L["text-qa-pair dataset"]
    end
```
**Diagram: Text Warmup Pipeline Mapping to Code Entities**
Sources: [train/docs/synthetic_data_pipeline.md:48-66](), [train/generate_text_query_pairs.py](), [train/filter_self_contained.py]()

---

## Prerequisites and Data Sources

The pipeline requires specific data sources and API authentication:

| Resource / Key | Purpose | Approx. Size / Backend |
|---|---|---|
| `kiwix_tiles/` directory | Wikipedia screenshot tiles with `index.jsonl` | ~500 GB |
| `text_baseline.db` | Wikipedia text passages for text warmup | ~20 GB SQLite DB |
| Search API (`:30888`) | Hard negative mining over the tile index | Running service |
| Google Cloud ADC | Vertex AI Gemini access (`generate_query_pairs.py`, `generate_text_query_pairs.py`) | Vertex AI |
| `OPENAI_API_KEY` | GPT-4o query filtering and VQA false-negative removal | OpenAI API |

Sources: [train/docs/synthetic_data_pipeline.md:73-87]()

---

## Step-by-Step Reproduction

### Step 1: Generate Visual Query Pairs

The `train/generate_query_pairs.py` script samples informative Wikipedia pages from `kiwix_tiles`, extracts chunks, and prompts Gemini to create factual Q&A pairs.

**Implementation Details:**
- Loads page metadata from `index.jsonl` using `load_and_sample_pages` [train/generate_query_pairs.py:208-225]().
- Filters out non-informative pages (disambiguation, elections, lists, short pages) using `is_informative_page` [train/generate_query_pairs.py:165-185]() backed by `SKIP_PATTERNS` and `SKIP_CONTENT_PATTERNS` [train/generate_query_pairs.py:66-112]().
- Validates generated questions via `is_natural_question` [train/generate_query_pairs.py:187-205]() using `BAD_QUESTION_PATTERNS` [train/generate_query_pairs.py:114-143]().

**Single Batch Run:**
```bash
uv run python generate_query_pairs.py \
    --tiles-dir /opt/dlami/nvme/kiwix_tiles \
    --num-pages 2000 \
    --model gemini-3.1-flash-lite-preview \
    --output batches/batch_000.jsonl \
    --seed 0
```
Sources: [train/docs/synthetic_data_pipeline.md:101-123](), [train/generate_query_pairs.py:66-225]()

**Full-Scale Generation:**
The `train/run_generate_batches.sh` script coordinates non-overlapping batches across the pool [train/run_generate_batches.sh:4-5]():
```bash
bash run_generate_batches.sh /opt/dlami/nvme/kiwix_tiles 0 119 gemini-3.1-flash-lite-preview
```
Sources: [train/docs/synthetic_data_pipeline.md:125-128](), [train/run_generate_batches.sh:1-33]()

Sources: [train/docs/synthetic_data_pipeline.md:101-154](), [train/generate_query_pairs.py](), [train/run_generate_batches.sh]()

### Step 2: Filter Self-Contained Queries

The `train/filter_self_contained.py` script inspects raw queries in batches to ensure they do not depend on external context or document layouts [train/filter_self_contained.py:3-9]().

**Implementation Details:**
- Groups queries into batches of 50 via `BATCH_SIZE` [train/filter_self_contained.py:43]().
- Sends structured classification prompts (`FILTER_PROMPT`) to OpenAI models using `classify_batch` [train/filter_self_contained.py:46-135]().
- Parses `YES`/`NO` outputs via `parse_batch_response` [train/filter_self_contained.py:81-96]().

**Execution Command:**
```bash
OPENAI_API_KEY=sk-... uv run python filter_self_contained.py \
    --input raw_query_pairs.jsonl \
    --output filtered_query_pairs.jsonl \
    --model gpt-4o
```
Sources: [train/docs/synthetic_data_pipeline.md:156-167](), [train/filter_self_contained.py:43-135]()

Sources: [train/docs/synthetic_data_pipeline.md:156-170](), [train/filter_self_contained.py]()

### Steps 3 & 4: Hard-Negative Mining and VQA Filtering

- **Hard-Negative Mining (`mine_hard_negatives.py`):** Queries the local PixelRAG Search API (`:30888`) to retrieve top-K confusable chunks for each query, excluding the positive chunk [train/docs/synthetic_data_pipeline.md:173-185]().
- **VQA Filtering (`filter_hard_negatives_vqa.py`):** Passes mined negative chunks through a Vision Language Model (GPT-4o) to eliminate false negatives (chunks that inadvertently answer the query) [train/docs/synthetic_data_pipeline.md:188-200]().

Sources: [train/docs/synthetic_data_pipeline.md:173-200]()

### Steps 5 & 6: Query Cleaning and Export

- **Query Cleaning (`clean_queries_simpleqa_style.py`):** Evaluates queries against factoid-style references, scoring `naturalness` and `simpleqa_style_fit` on a 1–5 scale using Gemini (`gemini-2.0-flash-001`) [train/docs/natural_filtered_v2.md:36-42]().
- **Export (`export_natural_filtered_v2.py`):** Retains rows meeting strict quality thresholds (`naturalness >= 4` and `simpleqa_style_fit >= 4`) [train/docs/natural_filtered_v2.md:36-38]().

```bash
uv run python clean_queries_simpleqa_style.py \
    --model gemini-2.0-flash-001 \
    --target-count 50000 \
    --batch-size 20 \
    --concurrency 8 \
    --dedupe-query \
    --output training/data/lite-query-v2-full-filtered-hn-v2-chunks/simpleqa_style_cleaned_50k.jsonl \
    --reviews-output training/data/lite-query-v2-full-filtered-hn-v2-chunks/simpleqa_style_cleaned_50k.reviews.jsonl

uv run python export_natural_filtered_v2.py \
    --reviews training/data/lite-query-v2-full-filtered-hn-v2-chunks/simpleqa_style_cleaned_50k.reviews.jsonl \
    --output-dir training/data/natrual_filtered_v2 \
    --min-naturalness 4 \
    --min-style-fit 4
```
Sources: [train/docs/natural_filtered_v2.md:36-56](), [train/docs/natural_filtered_v2.md:174-195]()

Sources: [train/docs/synthetic_data_pipeline.md:203-218](), [train/docs/natural_filtered_v2.md:36-56](), [train/docs/natural_filtered_v2.md:174-195]()

### Steps 7 & 8: Splitting and Hugging Face Upload

- **Splitting (`split_first5_chunks.py`):** Divides the cleaned dataset into 90% train, 5% eval, and 5% test subsets [train/docs/natural_filtered_v2.md:57]().
- **Packaging & Upload (`prepare_hf_dataset.py`, `package_hf_image_shards.py`, `upload_hf_dataset.py`):** Shards images into 1000 tar archives (~93.5 GB total) and publishes them to Hugging Face under `Chrisyichuan/screenshot-training-natural-filtered-v2` [train/docs/natural_filtered_v2.md:57-58](), [train/docs/natural_filtered_v2.md:144](), [train/docs/natural_filtered_v2.md:154-158]().

Sources: [train/docs/synthetic_data_pipeline.md:221-232](), [train/docs/natural_filtered_v2.md:57-58](), [train/docs/natural_filtered_v2.md:144-167]()

---

## Text Warmup Pipeline Details

The Text Warmup Pipeline generates text-only query-passage pairs via `train/generate_text_query_pairs.py` to support `--text-warmup-steps` during model training [train/docs/synthetic_data_pipeline.md:48-66](), [train/generate_text_query_pairs.py:3-9]().

**Implementation Highlights:**
- Connects to `text_baseline.db` SQLite database [train/generate_text_query_pairs.py:19]() to sample passage chunks.
- Filters uninformative articles using `SKIP_PATTERNS` and `SKIP_CONTENT_PATTERNS` [train/generate_text_query_pairs.py:57-82]().
- Prompts Gemini using built-in few-shot examples (`BUILTIN_FEWSHOT`) [train/generate_text_query_pairs.py:119-147]() or an external file.
- Applies question-level validation filters (`BAD_QUESTION_PATTERNS`) [train/generate_text_query_pairs.py:86-116]() to reject boilerplate phrasings.

Sources: [train/docs/synthetic_data_pipeline.md:48-66](), [train/generate_text_query_pairs.py:19-147]()

---

# Page: SFT Training Recipes

# SFT Training Recipes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [train/sft/generate_think_traces.py](train/sft/generate_think_traces.py)
- [train/sft/prepare_sft_data.py](train/sft/prepare_sft_data.py)
- [train/sft/prepare_sft_data_multiimage.py](train/sft/prepare_sft_data_multiimage.py)
- [train/sft/prepare_think_data.py](train/sft/prepare_think_data.py)
- [train/sft/push_to_hf.py](train/sft/push_to_hf.py)

</details>



## Purpose and Scope

This page details the supervised fine-tuning (SFT) workflows and recipes for adapting multimodal embedding and vision-language models within PixelRAG, specifically targeting `Qwen/Qwen3-VL-4B-Instruct` and related vision-language models. It covers dataset compression variants (`2x`, `3x`, `5x`, `9x`), synthetic reasoning (think-trace) generation via GPT-4 mini, single and multi-image data preparation scripts, LlamaFactory configuration strategies (`llmvit` vs. `scratch`), Hugging Face publishing pipelines, and `uv`-based environment isolation.

Sources:
- [train/sft/prepare_sft_data.py:1-15]()
- [train/sft/generate_think_traces.py:1-11]()
- [train/sft/push_to_hf.py:1-6]()

---

## 1. Data Preparation and Compression Variants

Training multimodal retrievers on high-resolution screenshots requires balancing visual fidelity with token efficiency. PixelRAG provides data preparation scripts that compress positive and hard-negative image tiles while formatting inputs into LlamaFactory-compatible ShareGPT JSON structures.

### Single-Image Preparation (`prepare_sft_data.py`)
The script `train/sft/prepare_sft_data.py` reads JSONL records (e.g., `train_hn_with_answer.jsonl`), scales image dimensions by a factor of $1 / \sqrt{\text{ratio}}$, and writes out compressed PNG files using high-quality LANCZOS resampling [train/sft/prepare_sft_data.py:67-82]().

```python
# Core scaling logic from train/sft/prepare_sft_data.py
scale_factor = 1.0 / math.sqrt(args.compress_ratio)
```

Each entry is mapped to a ShareGPT dialogue structure:
```json
{
  "messages": [
    {"role": "user", "content": "<image>\n{query}"},
    {"role": "assistant", "content": "{answer}"}
  ],
  "images": ["/path/to/compressed_image.png"]
}
```
[train/sft/prepare_sft_data.py:7-14]()

### Multi-Image Retrieval Training (`prepare_sft_data_multiimage.py`)
To train models robustly against retrieval noise, `train/sft/prepare_sft_data_multiimage.py` constructs multi-image examples from top-6 retrieval outputs (`fetch_top6_retrieval.py`) [train/sft/prepare_sft_data_multiimage.py:4-19](). It composes each example using the gold chunk combined with non-gold hits, shuffling the gold image's index position randomly per example to prevent positional shortcut learning [train/sft/prepare_sft_data_multiimage.py:83-94]().

Sources:
- [train/sft/prepare_sft_data.py:67-118]()
- [train/sft/prepare_sft_data_multiimage.py:78-95]()

---

## 2. Reasoning and Think-Trace Generation

To improve the model's complex multi-step retrieval and fact-lookup capabilities, PixelRAG incorporates "think traces" modeled after reasoning-oriented LLMs.

### Trace Generation (`generate_think_traces.py`)
`train/sft/generate_think_traces.py` queries an OpenAI model (`gpt-4.1-mini-2025-04-14`) using text-only inputs (query and correct answer) to synthesize short 2–3 sentence reasoning traces explaining how a user would locate the answer inside a screenshot [train/sft/generate_think_traces.py:2-29](). It utilizes a thread pool with resume-caching to process large JSONL files efficiently [train/sft/generate_think_traces.py:74-104]().

```python
PROMPT = """Given this fact-lookup question from a Wikipedia screenshot:

Question: {query}
Correct answer: {answer}

Write a brief reasoning trace (2-3 sentences) showing how someone would find this answer by examining the screenshot. Mention what specific text/detail they would look for. Be natural and concise. No preamble. Output ONLY the reasoning, nothing else."""
```
[train/sft/generate_think_traces.py:24-29]()

### Think-SFT Dataset Compilation (`prepare_think_data.py`)
`train/sft/prepare_think_data.py` aggregates pre-generated reasoning traces across compression ratios (`2x`, `3x`, `5x`, `9x`) and constructs a mixed-compression training dataset [train/sft/prepare_think_data.py:4-11](). The assistant's target output is formatted with explicit tags:
```python
def format_assistant(reasoning: str, answer: str) -> str:
    return f"\n\n{answer.strip()}"
```
[train/sft/prepare_think_data.py:24-26]()

Sources:
- [train/sft/generate_think_traces.py:24-51]()
- [train/sft/prepare_think_data.py:24-76]()

---

## 3. LlamaFactory Recipes and Initialization Strategies

Training configurations reside in `train/sft/` as YAML recipes consumed by LlamaFactory. These configurations define hyper-parameters for LoRA adaptation, deepspeed zero stages, and initialization strategies.

### Initialization Strategies: `llmvit` vs. `scratch`
* **`llmvit`**: Initializes the vision tower and language backbone from pre-trained checkpoints (e.g., `Qwen/Qwen3-VL-4B-Instruct` with unfrozen or partially unfrozen ViT layers), accelerating convergence on visual text extraction tasks.
* **`scratch`**: Trains adapter parameters initialized from standard distributions without specialized vision tower pre-warming.
* **Mixed-Compression (`universal`)**: Trains across `2x + 3x + 5x + 9x` data distributions simultaneously to produce a single robust adapter [train/sft/push_to_hf.py:21-28]().

Sources:
- [train/sft/push_to_hf.py:20-28]()

---

## 4. Checkpoint Management and Hugging Face Push

Once training completes, the `train/sft/push_to_hf.py` script filters out bulky optimizer states, RNG states, and temporary zero-to-fp32 shards, retaining only essential PEFT files (`adapter_config.json`, `adapter_model.safetensors`, tokenizer files) [train/sft/push_to_hf.py:4-56](). It automatically generates model card READMEs with benchmark comparisons against baseline uncompressed and compressed models and uploads the adapters to Hugging Face [train/sft/push_to_hf.py:59-168]().

```python
KEEP_FILES = {
    "adapter_config.json",
    "adapter_model.safetensors",
    "added_tokens.json",
    "chat_template.jinja",
    "merges.txt",
    "preprocessor_config.json",
    "special_tokens_map.json",
    "tokenizer.json",
    "tokenizer_config.json",
    "training_args.bin",
    "trainer_state.json",
    "video_preprocessor_config.json",
    "vocab.json",
}
```
[train/sft/push_to_hf.py:42-56]()

Sources:
- [train/sft/push_to_hf.py:1-168]()

---

## 5. Environment Isolation and Dependency Pins

To ensure reproducibility and prevent numerical drift across cluster nodes, the training subsystem operates inside an isolated environment managed by `uv`.

### Dependency Pins
* **PyTorch**: `2.9.1+cu129`
* **cuDNN**: `9.20.0.48`
* **Transformers**: `4.57.1`

Execution of training and data prep commands must be invoked through `uv run` to guarantee that the locked project dependencies and environment variables are enforced.

Sources:
- [train/README.md:98-115]()

---

## 6. SFT Training & Data Flow Architecture

The following diagram bridges the conceptual data generation and training pipeline to the concrete code entities implementing each stage.

```mermaid
graph TD
    NL_Data["Synthetic Natural QA Pairs"] --> CE_Prep["train/sft/prepare_sft_data.py"]
    NL_Multi["Top-6 Retrieval Results"] --> CE_Multi["train/sft/prepare_sft_data_multiimage.py"]
    NL_Trace["Reasoning & Question Text"] --> CE_Trace["train/sft/generate_think_traces.py"]
    
    CE_Trace --> CE_ThinkPrep["train/sft/prepare_think_data.py"]
    CE_Prep --> CE_LF["LlamaFactory CLI"]
    CE_Multi --> CE_LF
    CE_ThinkPrep --> CE_LF
    
    NL_Recipe["YAML Training Recipes"] --> CE_Config["train/sft/*.yaml"]
    CE_Config --> CE_LF
    
    CE_LF --> CE_Ckpt["Checkpoint Output Directory"]
    CE_Ckpt --> CE_Push["train/sft/push_to_hf.py"]
    CE_Push --> NL_HF["HuggingFace Hub Adapter"]

    style NL_Data fill:#fff,stroke:#333,stroke-width:2px
    style NL_Multi fill:#fff,stroke:#333,stroke-width:2px
    style NL_Trace fill:#fff,stroke:#333,stroke-width:2px
    style NL_Recipe fill:#fff,stroke:#333,stroke-width:2px
    style NL_HF fill:#fff,stroke:#333,stroke-width:2px
    style CE_Prep fill:#fff,stroke:#333,stroke-width:2px
    style CE_Multi fill:#fff,stroke:#333,stroke-width:2px
    style CE_Trace fill:#fff,stroke:#333,stroke-width:2px
    style CE_ThinkPrep fill:#fff,stroke:#333,stroke-width:2px
    style CE_LF fill:#fff,stroke:#333,stroke-width:2px
    style CE_Config fill:#fff,stroke:#333,stroke-width:2px
    style CE_Ckpt fill:#fff,stroke:#333,stroke-width:2px
    style CE_Push fill:#fff,stroke:#333,stroke-width:2px
```
**Diagram 1: Data Pipeline and Training Architecture Mapping**
Sources:
- [train/sft/prepare_sft_data.py:1-247]()
- [train/sft/prepare_sft_data_multiimage.py:1-260]()
- [train/sft/generate_think_traces.py:1-112]()
- [train/sft/prepare_think_data.py:1-140]()
- [train/sft/push_to_hf.py:1-178]()

---

## 7. Execution and Deployment Workflow

```mermaid
graph TD
    EnvSetup["uv sync / Project Isolation"] --> DataGen["Image Compression & Resampling"]
    DataGen --> FormatShare["ShareGPT JSON Construction"]
    FormatShare --> TrainRun["llamafactory-cli train recipe.yaml"]
    TrainRun --> FilterFiles["train/sft/push_to_hf.py (Strip Optimizer)"]
    FilterFiles --> PushHF["HuggingFace Hub Upload"]

    style EnvSetup fill:#fff,stroke:#333,stroke-width:2px
    style DataGen fill:#fff,stroke:#333,stroke-width:2px
    style FormatShare fill:#fff,stroke:#333,stroke-width:2px
    style TrainRun fill:#fff,stroke:#333,stroke-width:2px
    style FilterFiles fill:#fff,stroke:#333,stroke-width:2px
    style PushHF fill:#fff,stroke:#333,stroke-width:2px
```
**Diagram 2: Execution and Deployment Workflow**
Sources:
- [train/sft/prepare_sft_data.py:67-82]()
- [train/sft/prepare_think_data.py:53-80]()
- [train/sft/push_to_hf.py:42-168]()

---

# Page: Training Evaluation Scripts

# Training Evaluation Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [train/sft/download_tiles.py](train/sft/download_tiles.py)
- [train/sft/eval_baseline.py](train/sft/eval_baseline.py)
- [train/sft/eval_multiimage.py](train/sft/eval_multiimage.py)
- [train/sft/fetch_top6_retrieval.py](train/sft/fetch_top6_retrieval.py)

</details>



This page documents the model-side evaluation helpers, retrieval harvesting pipelines, tile materialization scripts, and vLLM serving configurations located under `train/sft/` and `train/serving/`. These utilities bridge the gap between PixelRAG's vector retrieval system and the downstream vision-language model (e.g., Qwen3-VL) fine-tuning and evaluation loops.

---

## 1. Retrieval Top-K Harvesting (`fetch_top6_retrieval.py`)

The script `train/sft/fetch_top6_retrieval.py` evaluates and dumps top-$K$ retrieval hits for text queries across training, evaluation, and test splits [train/sft/fetch_top6_retrieval.py:2-20](). It queries the wiki-screenshot search API via HTTP `POST /search` and records gold target rankings, hit scores, and article metadata into JSONL files.

### Key Functions and Data Flow
- `search_batch`: Packs multiple text queries into a batch request, handles exponential backoff retries over HTTP `urllib`, and parses the JSON response containing search hits [train/sft/fetch_top6_retrieval.py:51-75]().
- `process_split`: Iterates through dataset splits, supports checkpoint resumption by counting existing lines in the output JSONL, tracks retrieval metrics (`SplitStats`), and logs progress rates and gold hit ratios (`gold@1`, `gold@3`, `gold@6`, and `miss`) [train/sft/fetch_top6_retrieval.py:78-196]().
- `shard_suffix`: Normalizes absolute or relative tile paths to a stable shard-relative suffix (`shard_.../chunk.png`) for robust cross-source deduplication [train/sft/fetch_top6_retrieval.py:43-48]().

```mermaid
graph TD
    A["DatasetSplitJSONL"] --> B["process_split"]
    B --> C["search_batch"]
    C -->|POST /search| D["SearchAPIEndpoint"]
    D --> E["HitResultsJSON"]
    E --> F["shard_suffix"]
    F --> G["RetrievalRawJSONL"]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Diagram 1: Natural Language Space to Code Entity Space for Retrieval Harvesting (`fetch_top6_retrieval.py`)*

**Sources:** [train/sft/fetch_top6_retrieval.py:2-196]()

---

## 2. Tile Mirroring and Materialization (`download_tiles.py`)

Once retrieval hits are harvested, `train/sft/download_tiles.py` materializes the unique set of tile images required for multi-image training or evaluation into a local mirror directory [train/sft/download_tiles.py:2-14]().

### Implementation Mechanics
- `collect_paths`: Aggregates unique tile paths from both gold targets and top-$K$ hit lists, normalizing them via `shard_suffix` [train/sft/fetch_top6_retrieval.py:43-48](), [train/sft/download_tiles.py:37-63]().
- `try_local_link`: Optimizes tile acquisition by attempting to create hardlinks directly from the local dataset's image tree (`<dataset-dir>/images/...`) into the mirror directory, falling back to file copying across distinct filesystems [train/sft/download_tiles.py:66-83]().
- `fetch_tile`: Downloads missing tiles via HTTP `GET /tile?path=...` with retry loops and atomic file replacement using `.tmp` suffixes [train/sft/download_tiles.py:86-111]().

```mermaid
graph TD
    A["collect_paths"] --> B["UniqueTileSuffixes"]
    B --> C{"try_local_link"}
    C -->|Exists locally| D["os.link / shutil.copy2"]
    C -->|Missing locally| E["fetch_tile"]
    E -->|GET /tile?path=...| F["SearchAPIEndpoint"]
    D --> G["MirrorDirectory"]
    F --> G

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Diagram 2: Tile Mirroring Pipeline (`download_tiles.py`)*

**Sources:** [train/sft/download_tiles.py:2-111]()

---

## 3. Single-Image and Baseline Evaluation (`eval_baseline.py`)

The script `train/sft/eval_baseline.py` evaluates base or SFT-LoRA Qwen3-VL models on single-image Visual Question Answering (VQA) benchmark sets [train/sft/eval_baseline.py:2-12]().

### Evaluation Metrics and Grading
- `run_inference`: Resolves local image paths [train/sft/eval_baseline.py:76-83](), constructs chat message payloads with vision tags, formats templates using `AutoProcessor.apply_chat_template`, extracts vision tensors via `process_vision_info`, and performs batched generation without sampling [train/sft/eval_baseline.py:85-150]().
- `compute_em_char`: Calculates exact match (`exact_match`) and character-level fuzzy match accuracy (`char_accuracy`) over valid scored examples [train/sft/eval_baseline.py:153-174]().
- `grade_with_gpt`: Sends questions, gold targets, and model predictions to an OpenAI-compatible endpoint using a SimpleQA-style grading prompt (`_GRADER_TEMPLATE`) to categorize outputs into `CORRECT`, `INCORRECT`, or `NOT_ATTEMPTED` [train/sft/eval_baseline.py:55-73](), [train/sft/eval_baseline.py:177-201]().

**Sources:** [train/sft/eval_baseline.py:2-201]()

---

## 4. Multi-Image Evaluation (`eval_multiimage.py`)

For multi-image retrieval-augmented tasks (where models ingest up to 6 visual tiles alongside a text query), `train/sft/eval_multiimage.py` provides an evaluation harness compatible with ShareGPT-formatted JSON files produced by multi-image preparation scripts [train/sft/eval_multiimage.py:2-8]().

### Core Components
- `strip_image_tokens`: Cleans markdown prompt content by removing `<image>` placeholders prior to answer comparison [train/sft/eval_multiimage.py:73-75]().
- `run_inference`: Loads a sequence of image paths per example, builds multi-image message structures (`{"type": "image", ...}`), invokes `Qwen3VLForConditionalGeneration.generate`, and records golden versus predicted text outputs alongside metadata like gold hit positions (`gold_pos`, `gold_in_top6_pos`) [train/sft/eval_multiimage.py:77-144]().
- Metrics computation mirrors `eval_baseline.py`, supporting exact match, character accuracy, and GPT-4.1 LLM-as-a-judge grading [train/sft/eval_multiimage.py:147-204]().

**Sources:** [train/sft/eval_multiimage.py:2-204]()

---

## 5. vLLM Serving Configurations (`train/serving/`)

The `train/serving/` directory contains configuration files and deployment scripts tailored for serving fine-tuned Qwen3-VL models using vLLM [train/sft/eval_baseline.py:2-12](). These setups allow high-throughput inference for evaluation pipelines and production search integration by leveraging vLLM's vLLM-VL support for interleaved multimodal inputs, paged attention, and tensor parallelism.

**Sources:** [train/sft/eval_baseline.py:2-12]()

---

# Page: Evaluation

# Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eval/README.md](eval/README.md)
- [eval/lib/model_config.py](eval/lib/model_config.py)
- [eval/reproduce.sh](eval/reproduce.sh)
- [eval/run_bench.py](eval/run_bench.py)
- [tests/test_cheaperinference_client.py](tests/test_cheaperinference_client.py)
- [tests/test_eval_model_config.py](tests/test_eval_model_config.py)
- [tests/test_minimax_client.py](tests/test_minimax_client.py)

</details>



This page provides a high-level overview of PixelRAG's evaluation harness, which measures retrieval and question-answering performance across multimodal benchmarks, reproduces paper results, and routes requests across various model providers [eval/run_bench.py:1-20](). 

The evaluation framework is structured into three main areas covered by the following child pages:
- [Benchmark Reproduction](#7.1) — Step-by-step instructions for reproducing Table 1 from the PixelRAG paper, including environment setup (`uv sync`), serve topologies, and `reproduce.sh` execution [eval/README.md:1-121]().
- [Evaluation Benchmarks and Grader](#7.2) — Details of the harness loops (`run_bench.py`), dataset loaders (`benchmarks.py`), LLM judges (`grader.py`), and retrievers [eval/run_bench.py:43-73]().
- [Model Clients and Provider Routing](#7.3) — Model configuration and routing across MiniMax, Atlas Cloud, Cheaper Inference, OrcaRouter, OpenRouter, and Gemini via `eval/lib/llm.py` and `eval/lib/model_config.py` [eval/run_bench.py:74-80]().

---

## Evaluation Harness Overview

The evaluation harness orchestrates benchmark datasets, retrieval APIs, reader language models, and grading judges to evaluate end-to-end RAG pipelines [eval/run_bench.py:187-200](). 

### Diagram: Evaluation Pipeline Architecture

```mermaid
graph TD
    subgraph "Natural Language Space"
        Q["User Question"]
        A["Generated Answer"]
        G["Evaluation Grade"]
    end

    subgraph "Code Entity Space"
        Q --> RB["run_bench.py"]
        RB --> RET["lib/retrieval.py"]
        RET --> SERVE["pixelrag serve / FAISS"]
        SERVE --> HIT["SearchResponse (Hits)"]
        HIT --> LLM["LLMClient (eval/lib/llm.py)"]
        LLM --> A
        A --> GR["lib/grader.py"]
        GR --> GPT["GPT-4.1 LLM Judge"]
        GPT --> G
    end
```
Sources:
- [eval/run_bench.py:1-20]()
- [eval/README.md:3-5]()

---

## Summary of Sub-Topics

### 1. Benchmark Reproduction
Reproducing Table 1 from the PixelRAG paper requires configuring an H100 GPU reader running `Qwen/Qwen3.5-4B` via vLLM, launching FAISS search servers (`pixelrag serve`) loaded with normed indices, and executing reproduction scripts [eval/README.md:1-35](). For complete instructions, see [Benchmark Reproduction](#7.1).

### 2. Evaluation Benchmarks and Grader
The evaluation harness supports a diverse suite of benchmarks—including SimpleQA, Natural Questions (NQ), NQ-Tables, EVQA, MMSearch, and LiveVQA [eval/run_bench.py:3-73](). It uses async concurrency via `tqdm_asyncio` [eval/run_bench.py:30]() and grades responses using semantic string matching or LLM judges (`grader.py`). For details, see [Evaluation Benchmarks and Grader](#7.2).

### 3. Model Clients and Provider Routing
Model selection, parameter mapping, and gateway authentication are centralized in `eval/lib/model_config.py` [eval/lib/model_config.py:1-4]() and `eval/lib/llm.py`. The framework supports regional routing for MiniMax models [eval/lib/model_config.py:70-78](), Atlas Cloud [eval/lib/model_config.py:81-93](), Cheaper Inference [eval/lib/model_config.py:96-110](), and OrcaRouter [eval/lib/model_config.py:64-68](). For details, see [Model Clients and Provider Routing](#7.3).

### Diagram: Provider Routing and Config Resolution

```mermaid
graph LR
    subgraph "Natural Language Space"
        REQ["Model Name Request (e.g., MiniMax-M3)"]
        CFG["Resolved Client Parameters"]
    end

    subgraph "Code Entity Space"
        REQ --> GMC["get_model_config() in model_config.py"]
        GMC --> MIN["MINIMAX_MODELS / REGIONS"]
        GMC --> ORC["OrcaRouter Gateway"]
        GMC --> ATL["get_atlascloud_config()"]
        MIN --> CFG
        ORC --> CFG
        ATL --> CFG
        CFG --> LLMCLIENT["LLMClient in eval/lib/llm.py"]
    end
```
Sources:
- [eval/lib/model_config.py:9-111]()
- [tests/test_eval_model_config.py:24-40]()

---

## Evaluation Components Reference

| Module / Script | Role / Responsibility | Key Functions & Classes |
| :--- | :--- | :--- |
| `eval/run_bench.py` | Main evaluation driver for single-turn and ReAct benchmarks [eval/run_bench.py:1-20]() | `process_example()`, `_build_run_metadata()` |
| `eval/lib/model_config.py` | Model endpoints, regional API bases, and pricing catalogs [eval/lib/model_config.py:1-78]() | `get_model_config()`, `get_atlascloud_config()` |
| `eval/lib/grader.py` | LLM-as-a-judge grading logic and exact match scoring | `grade_answer()`, semantic matchers |
| `eval/reproduce.sh` | Shell script wrapper for preflight checks and paper cell execution [eval/reproduce.sh:1-122]() | `reproduce.sh` |

Sources:
- [eval/run_bench.py:1-136]()
- [eval/lib/model_config.py:1-111]()
- [eval/reproduce.sh:1-122]()

---

# Page: Benchmark Reproduction

# Benchmark Reproduction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eval/dump_bench.sh](eval/dump_bench.sh)
- [eval/lib/dump_retrieval.py](eval/lib/dump_retrieval.py)
- [eval/pack_bench.py](eval/pack_bench.py)
- [eval/pyproject.toml](eval/pyproject.toml)
- [eval/reproduce.sh](eval/reproduce.sh)
- [eval/run_livevqa.py](eval/run_livevqa.py)
- [eval/serve_up.sh](eval/serve_up.sh)
- [eval/uv.lock](eval/uv.lock)
- [tests/test_litellm_client.py](tests/test_litellm_client.py)

</details>



This page provides step-by-step instructions for reproducing the results presented in Table 1 of the PixelRAG paper [assets/pixelrag-paper.pdf](). The reproduction harness is fully self-contained within the `eval/` directory, orchestrating environment setup via `uv`, service topology configuration (`serve_up.sh`), data sources, benchmark execution (`reproduce.sh`), and dataset packing/dump scripts.

Sources: [eval/reproduce.sh:1-122](), [eval/serve_up.sh:1-63]()

---

## 1. Environment Setup

The evaluation harness resides in `eval/` and is managed using `uv` with strict lockfile reproducibility (`uv.lock`) [eval/uv.lock:1-3]() and `pyproject.toml` [eval/pyproject.toml:1-38](). 

1. **Navigate to the evaluation directory**:
   ```bash
   cd eval
   ```
   Sources: [eval/reproduce.sh:22]()

2. **Install dependencies**: The base harness runs as a pure HTTP client (retrieval and reader run as remote services), so it requires no heavy PyTorch/vLLM installations unless self-hosting the reader model locally [eval/pyproject.toml:6-10]().
   ```bash
   uv sync --frozen
   ```
   To self-host the Qwen3.5-4B reader locally with vLLM, include the `reader` extra [eval/pyproject.toml:33-35]():
   ```bash
   uv sync --frozen --extra reader
   ```
   Sources: [eval/pyproject.toml:1-38]()

Sources: [eval/pyproject.toml:1-38](), [eval/uv.lock:1-3]()

---

## 2. Serve Topology Configuration

The benchmark suite requires running multiple search backends and a VLM reader service. The `eval/serve_up.sh` script automates downloading required FAISS indexes from Hugging Face and launching the appropriate services [eval/serve_up.sh:1-63]().

### Service Ports and Roles
* **Reader**: Qwen3.5-4B via vLLM on port `8010` (`READER_URL`) [eval/reproduce.sh:27]()
* **Base Pixel Index**: Standard normalized tile index on port `30088` (`BASE_PORT`) [eval/reproduce.sh:28]()
* **LoRA Pixel Index**: Fine-tuned LoRA ViT index on port `30096` (`LORA_PORT`) [eval/reproduce.sh:28]()
* **Text Index**: Trafilatura text search index on port `30097` (`TEXT_PORT`) [eval/reproduce.sh:29]()
* **News Index**: LiveVQA news tile search index on port `30095` (`NEWS_PORT`) [eval/reproduce.sh:29]()

### Launching Services
Run `serve_up.sh` to fetch indexes from Hugging Face (`StarTrail-org/pixelrag-indexes`) and spin up background worker processes [eval/serve_up.sh:10-44]():
```bash
bash serve_up.sh all
```
Or launch individual roles (e.g., `base`, `lora`, `text`, `news`, `reader`) [eval/serve_up.sh:55-61]():
```bash
bash serve_up.sh base lora reader
```
Sources: [eval/serve_up.sh:1-63]()

### Serve Topology & Code Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQuery[""User Query / Benchmark Task""]
        ReproductionScript[""reproduce.sh Harness""]
    end

    subgraph "Code Entity Space"
        Runner[""eval/run_bench.py""]
        ServerAPI[""pixelrag serve (pixelrag_serve.api)""]
        ReaderSrv[""vllm serve Qwen/Qwen3.5-4B""]
    end

    subgraph "Service Ports"
        BasePort["":30088 (Base Pixel)""]
        LoraPort["":30096 (LoRA Pixel)""]
        TextPort["":30097 (Text Index)""]
        ReaderPort["":8010 (Reader API)""]
    end

    UserQuery --> ReproductionScript
    ReproductionScript --> Runner
    Runner -->|HTTP POST /search| BasePort
    Runner -->|HTTP POST /search| LoraPort
    Runner -->|HTTP POST /search| TextPort
    Runner -->|HTTP/v1 Completions| ReaderPort
    BasePort --> ServerAPI
    LoraPort --> ServerAPI
    TextPort --> ServerAPI
    ReaderPort --> ReaderSrv
```
Sources: [eval/reproduce.sh:27-29](), [eval/serve_up.sh:23-52]()

---

## 3. Executing `reproduce.sh`

The `eval/reproduce.sh` script executes the full pipeline—retrieval, reader inference, and grading—for any specified benchmark and retrieval condition [eval/reproduce.sh:1-122]().

### Usage Syntax
```bash
bash reproduce.sh <bench> <retrieval>
```
* **Supported Benchmarks (`<bench>`)**: `nq`, `nqt` (NQ-Tables), `sqa` (SimpleQA), `mms` (MMSearch), `evqa` (Encyclopedic VQA), `livevqa` [eval/reproduce.sh:6-7,54-60]()
* **Supported Retrieval Modes (`<retrieval>`)**: `naive`, `traf` (text retrieval), `base` (base pixel search), `lora` (LoRA pixel search) [eval/reproduce.sh:7,70-76]()

### Preflight Validation
Before running any evaluation, `reproduce.sh` performs an automated preflight check using `curl` to verify that all required services are active, responding on their respective ports, and hosting the correct minimum vector counts or model weights [eval/serve_up.sh:3-4]():
* Verifies `Qwen/Qwen3.5-4B` is loaded on the reader endpoint [eval/reproduce.sh:82-88]()
* Verifies vector counts (e.g., $\ge 26,000,000$ vectors for LoRA pixel index) [eval/reproduce.sh:90-98]()

If preflight checks fail, reproduction aborts immediately to prevent silent empty runs [eval/reproduce.sh:106]().

Sources: [eval/reproduce.sh:1-122]()

---

## 4. Benchmark Packing and Dump Scripts

To support evaluation without hosting live vector indexes or large tile corpora, PixelRAG provides benchmark dumping and packing scripts that export frozen retrieval states into Hugging Face Parquet datasets [eval/pack_bench.py:1-124](), [eval/dump_bench.sh:1-43](), [eval/lib/dump_retrieval.py:1-168]().

### Dumping Retrieval Results
`dump_bench.sh` runs retrieval against a live serve instance and records fetched tiles and records to disk without invoking the reader model [eval/dump_bench.sh:1-43](), [eval/lib/dump_retrieval.py:1-14]():
```bash
bash dump_bench.sh nq /path/to/dump_root
```
This writes:
* `records.jsonl`: Metadata and retrieval hit summaries per example [eval/lib/dump_retrieval.py:8]()
* `tiles/<article_id>/<chunk file>`: Decoded image tiles [eval/lib/dump_retrieval.py:9]()
* `query_images/`: Query images for multimodal benchmarks [eval/lib/dump_retrieval.py:12]()

### Packing into Parquet
`pack_bench.py` converts raw dump directories into Parquet shards ready for Hugging Face Dataset publishing [eval/pack_bench.py:1-124]():
```python
python pack_bench.py <dump_root> <out_dir> [--commit SHA] [--allow-missing FILE]
```
Sources: [eval/pack_bench.py:1-10](), [eval/dump_bench.sh:1-43]()

### Data Flow for Dump & Pack

```mermaid
graph TD
    subgraph "Natural Language Space"
        DumpCommand[""Dump Benchmark Script""]
        PackCommand[""Pack Parquet Script""]
    end

    subgraph "Code Entity Space"
        DumpScript[""eval/dump_bench.sh""]
        DumpModule[""eval/lib/dump_retrieval.py""]
        PackModule[""eval/pack_bench.py""]
        Grader[""eval/lib/grader.py""]
    end

    subgraph "Storage / Artifacts"
        Records[""records.jsonl""]
        Tiles[""tiles/<article_id>/<chunk>""]
        Parquet[""Parquet Shards (test-*.parquet)""]
    end

    DumpCommand --> DumpScript
    DumpScript --> DumpModule
    DumpModule --> Records
    DumpModule --> Tiles
    Records --> PackModule
    Tiles --> PackModule
    PackModule --> Parquet
    Records --> Grader
```
Sources: [eval/pack_bench.py:1-124](), [eval/dump_bench.sh:1-43](), [eval/lib/dump_retrieval.py:1-168]()

---

# Page: Evaluation Benchmarks and Grader

# Evaluation Benchmarks and Grader

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [eval/README.md](eval/README.md)
- [eval/lib/__init__.py](eval/lib/__init__.py)
- [eval/lib/benchmarks.py](eval/lib/benchmarks.py)
- [eval/lib/grader.py](eval/lib/grader.py)
- [eval/lib/model_config.py](eval/lib/model_config.py)
- [eval/lib/pixel_query.py](eval/lib/pixel_query.py)
- [eval/lib/retrieval.py](eval/lib/retrieval.py)
- [eval/lib/retrievers.py](eval/lib/retrievers.py)
- [eval/lib/screenshot.py](eval/lib/screenshot.py)
- [eval/lib/simpleqa_data.py](eval/lib/simpleqa_data.py)
- [eval/run_bench.py](eval/run_bench.py)
- [tests/test_cheaperinference_client.py](tests/test_cheaperinference_client.py)
- [tests/test_eval_model_config.py](tests/test_eval_model_config.py)
- [tests/test_minimax_client.py](tests/test_minimax_client.py)
- [tests/test_pixel_query_paths.py](tests/test_pixel_query_paths.py)
- [tests/test_wiki_title_extraction.py](tests/test_wiki_title_extraction.py)

</details>



This page details the evaluation harness used in PixelRAG to measure retrieval and QA performance across single-turn and ReAct evaluation loops. It covers benchmark dataset loaders (`benchmarks.py`), execution orchestration (`run_bench.py`), specialized visual tasks (`run_livevqa.py`, `run_monaco.py`), retrieval abstraction (`retrievers.py`), query rendering (`pixel_query.py`), screenshot capture helpers (`screenshot.py`), and the LLM-judge grader (`grader.py`).

## Evaluation Harness and Execution Loops (`run_bench.py`)

The evaluation harness orchestrates the end-to-end evaluation pipeline, iterating over benchmark datasets, invoking retrieval strategies, managing model generation via `LLMClient`, and recording results.

### Execution Control and Metadata

`run_bench.py` supports single-turn and ReAct generation loops across naive, pixel-based, and text-based retrieval paths [eval/run_bench.py:1-20](). Every run automatically stamps reproducibility metadata into output records via `_build_run_metadata` and fetches server status via `_fetch_status` [eval/run_bench.py:110-184]().

### Natural Language Space to Code Entity Space: Evaluation Dataflow

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQ["\"What is the capital of France?\""]
    end

    subgraph "Code Entity Space: eval/run_bench.py"
        MainLoop["asyncio.run(process_example)"]
        Meta["_build_run_metadata()"]
    end

    subgraph "Code Entity Space: eval/lib/retrievers.py"
        Retriever["BaseRetriever.retrieve()"]
        PixelRet["PixelRetriever"]
    end

    subgraph "Code Entity Space: pixelrag/serve/api.py"
        ServeAPI["POST /search"]
    end

    UserQ --> MainLoop
    MainLoop --> Meta
    MainLoop --> Retriever
    Retriever --> PixelRet
    PixelRet --> ServeAPI
```

Sources:
- [`eval/run_bench.py`](eval/run_bench.py)
- [`eval/lib/retrieval.py`](eval/lib/retrieval.py)

---

## Benchmark Dataset Loaders (`benchmarks.py`)

Benchmark datasets are loaded and normalized through dataset adapters and mapping tables. `run_bench.py` maps benchmark task names to default splits via `_DEFAULT_SPLIT_FOR_TASK` [eval/run_bench.py:87-107]() and loads datasets via task-specific loaders such as `load_simpleqa_wikipedia`, `load_nq_data`, `load_encyclopedic_vqa_data`, and `load_worldvqa_data` [eval/run_bench.py:43-73]().

Supported tasks span a wide array of text and multimodal QA benchmarks:
*   **SimpleQA / SimpleQA Verified:** Factual knowledge evaluation [eval/run_bench.py:88-89]().
*   **Natural Questions (NQ) & NQ-Tables:** Standard open-domain QA and table-based QA [eval/run_bench.py:98-100]().
*   **Encyclopedic VQA (EVQA) & WorldVQA:** Visually grounded knowledge datasets [eval/run_bench.py:90-91]().
*   **MMSearch & WebQA:** Multimodal search benchmarks [eval/run_bench.py:95-96]().

Sources:
- [`eval/run_bench.py`](eval/run_bench.py)

---

## Retrieval Subsystems and Strategies (`retrievers.py`)

The `retrievers.py` module defines abstract retrieval interfaces and concrete implementations that communicate with the `pixelrag serve` backend or local data stores [eval/lib/retrieval.py:1-78]().

### Retriever Classes
*   **`BaseRetriever`**: Abstract base class requiring an asynchronous `retrieve(query, example)` method [eval/lib/retrieval.py:62-77]().
*   **`PixelRetriever` / `TiledQwen3VLEmbeddingRetriever`**: Sends text or multimodal queries to the search API to retrieve relevant screenshot tiles and source URLs [eval/lib/retrieval.py:23-55]().
*   **`TextRetriever`**: Fetches text-based evidence to serve as a traditional RAG baseline.

Timeouts for HTTP retrieval requests are controlled via `_RETRIEVAL_TIMEOUT` (defaulting to 600 seconds, and extendable for on-demand rendering tasks) [eval/lib/retrieval.py:20-25](). Query image resolution helpers like `_get_inat_image_path_for_example` and `_get_landmark_image_path_for_example` fetch and cache raw specimen or landmark photos for multimodal queries [eval/lib/retrieval.py:92-162]().

Sources:
- [`eval/lib/retrieval.py`](eval/lib/retrieval.py)

---

## Multimodal and Text Query Renderers (`pixel_query.py`)

To evaluate whether Vision-Language Models can process queries provided visually, `pixel_query.py` implements text-to-image and multimodal card renderers [eval/lib/pixel_query.py:1-197]().

### Key Classes and Functions
*   **`PixelQueryRenderer`**: Renders text queries into clean PNG images using system TrueType fonts (discovered via `_find_font`) with word-wrapping (`_wrap_text_by_pixel_width`) [eval/lib/pixel_query.py:39-142]().
*   **`QueryImageTextRenderer`**: Combines a query image (e.g., landmark photo) and accompanying text into a single VQA-style card image [eval/lib/pixel_query.py:172-197]().
*   **Path Traversal Hardening (`_safe_stem`)**: Sanitizes example IDs by stripping directory separators (`Path(x).name`), preventing path traversal vulnerabilities when caching rendered query images [eval/lib/pixel_query.py:21-29]().

Sources:
- [`eval/lib/pixel_query.py`](eval/lib/pixel_query.py)
- [`tests/test_pixel_query_paths.py`](tests/test_pixel_query_paths.py)

---

## Screenshot Capture Helpers (`screenshot.py`)

The `screenshot.py` module provides Selenium WebDriver automation utilities used when capturing live web page screenshots (`--url-screenshot` mode) [eval/lib/screenshot.py:1-10]().

*   **`setup_driver`**: Configures headless Chrome with specific viewport dimensions, device scale factors (for retina quality), and container/sandbox arguments (`sandbox_args`) [eval/lib/screenshot.py:18-77]().
*   **`_capture_with_scroll`**: Handles full-page capture of infinite scroll pages and PDF viewers by dispatching CDP mouse wheel events (`Input.dispatchMouseEvent`) and stitching overlapping viewport screenshots [eval/lib/screenshot.py:80-195]().

Sources:
- [`eval/lib/screenshot.py`](eval/lib/screenshot.py)

---

## LLM Judge Grader (`grader.py`)

The `grader.py` module implements the automated LLM judge (typically backed by `gpt-4o-2025-04-14`) used to score retrieval relevance and answer correctness.

### The `Grader` Class
*   **`grade_retrieval`**: Evaluates whether retrieved context contains sufficient information to answer the target question.
*   **`grade_answer_with_gt`**: Compares the model-generated answer against ground truth annotations to output a binary score.

### Code Entity Space: Grader Logic

```mermaid
graph TD
    subgraph "Code Entity Space: eval/lib/grader.py"
        GraderClass["class Grader"]
        GradeRet["grade_retrieval()"]
        GradeAns["grade_answer_with_gt()"]
        BuildPrompt["Construct ChatCompletion Prompt"]
    end

    subgraph "External API"
        OpenAIAPI["OpenAI API (GPT-4o Judge)"]
    end

    GraderClass --> GradeRet
    GraderClass --> GradeAns
    GradeRet --> BuildPrompt
    GradeAns --> BuildPrompt
    BuildPrompt -- "openai.ChatCompletion.create" --> OpenAIAPI
    OpenAIAPI -- "JSON Judgment Response" --> GraderClass
```

Sources:
- [`eval/lib/grader.py`](eval/lib/grader.py)

---

## Model Client Routing (`model_config.py`)

Model endpoints, capabilities, pricing, and provider routing are centralized in `model_config.py` [eval/lib/model_config.py:1-244]().

*   **`get_model_config`**: Resolves model configurations for MiniMax models, OrcaRouter, Gemini (supporting Vertex AI), Atlas Cloud (`get_atlascloud_config`), and Cheaper Inference (`get_cheaperinference_config`) [eval/lib/model_config.py:81-244]().
*   **Regional Endpoints**: Manages regional base URLs (`global_en` vs `cn_zh`) and fallback API keys for enterprise providers [eval/lib/model_config.py:69-78]().

Sources:
- [`eval/lib/model_config.py`](eval/lib/model_config.py)
- [`tests/test_eval_model_config.py`](tests/test_eval_model_config.py)
- [`tests/test_minimax_client.py`](tests/test_minimax_client.py)

---

# Page: Model Clients and Provider Routing

# Model Clients and Provider Routing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eval/README.md](eval/README.md)
- [eval/lib/llm.py](eval/lib/llm.py)
- [eval/lib/model_config.py](eval/lib/model_config.py)
- [eval/run_bench.py](eval/run_bench.py)
- [tests/test_atlascloud_client.py](tests/test_atlascloud_client.py)
- [tests/test_cheaperinference_client.py](tests/test_cheaperinference_client.py)
- [tests/test_eval_model_config.py](tests/test_eval_model_config.py)
- [tests/test_minimax_client.py](tests/test_minimax_client.py)

</details>



## Purpose and Scope

This page documents the model configuration and client routing infrastructure in PixelRAG's evaluation harness, located in `eval/lib/`. The subsystem is responsible for normalizing model names, resolving regional API endpoints, managing credentials across multiple commercial providers and gateways (MiniMax, Atlas Cloud, Cheaper Inference, OrcaRouter, OpenRouter, LiteLLM, and Google Gemini), embedding pricing and capability metadata, and executing generation requests through a unified `LLMClient` interface (`[eval/lib/llm.py]()`, `[eval/lib/model_config.py]()`).

---

## 1. Model Routing and Configuration Subsystem (`model_config.py`)

The configuration subsystem provides centralized model resolution via `get_model_config(model_name: str)` (`[eval/lib/model_config.py:113-161]()`). Depending on the model name prefix or signature, the function routes configuration resolution to provider-specific handlers or environment-based gateways.

### Provider Routing Logic

```mermaid
graph TD
    A["get_model_config(model_name)"] --> B{"Model name matches?"}
    B -->|"minimax / MiniMax"| C["MiniMax Handler\nMINIMAX_MODELS / MINIMAX_ENDPOINTS"]
    B -->|"orcarouter"| D["OrcaRouter Handler\nORCAROUTER_API_BASE"]
    B -->|"gemini"| E["Gemini Handler\nVertex AI vs Standard API"]
    B -->|"Other / Custom"| F["Fallback / LiteLLM / Custom Base"]
    C --> G["Return Endpoint, Key & Metadata"]
    D --> G
    E --> G
    F --> G
```
*Sources: [eval/lib/model_config.py:113-181](), [tests/test_eval_model_config.py:1-40]()*

* **MiniMax Routing**: Recognizes models like `MiniMax-M3.1-Flash`, `MiniMax-M3`, and legacy `MiniMax-M2.7`. It resolves regional endpoints (`global_en` vs `cn_zh`) via `MINIMAX_ENDPOINTS` (`[eval/lib/model_config.py:69-78]()`) or explicit `MINIMAX_API_BASE` and `MINIMAX_ANTHROPIC_API_BASE` overrides (`[eval/lib/model_config.py:135-150]()`).
* **Atlas Cloud**: Resolved via `get_atlascloud_config(model_name, api_key)` (`[eval/lib/model_config.py:81-94]()`), routing to `https://api.atlascloud.ai/v1` with isolation of `ATLASCLOUD_API_KEY`.
* **Cheaper Inference**: Resolved via `get_cheaperinference_config(model_name, api_key)` (`[eval/lib/model_config.py:96-110]()`), routing to `https://api.cheaperinference.com/v1` with mandatory `CHEAPER_INFERENCE_API_KEY` validation.
* **OrcaRouter**: Matches `"orcarouter"` in model names, pointing to `ORCAROUTER_API_BASE` (`https://api.orcarouter.ai/v1`) (`[eval/lib/model_config.py:67](), [eval/lib/model_config.py:164-169]()`).
* **Gemini**: Detects `"gemini"`, checking `GOOGLE_GENAI_USE_VERTEXAI` and `GEMINI_API_KEY` for Vertex AI versus standard Google GenAI API configurations.

### Pricing and Capability Metadata

`MINIMAX_MODEL_METADATA` embeds context window limits, maximum output tokens, modality supports (text, image, video), reasoning efforts, and token pricing (input, output, cache read/write) per million tokens (`[eval/lib/model_config.py:17-62]()`). For example, `MiniMax-M3` supports long-context pricing tiers for inputs exceeding 512k tokens (`[eval/lib/model_config.py:41-47]()`).

Sources: `[eval/lib/model_config.py:1-181](), [tests/test_eval_model_config.py:1-191]()`

---

## 2. LLM Client Abstraction (`llm.py`)

The `LLMClient` class in `[eval/lib/llm.py]()` unifies asynchronous text and multimodal generation across different model providers, handling retry logic, temperature constraints for reasoning models, message payload formatting, and Google GenAI SDK integration.

### Client Generation Flow

```mermaid
graph TD
    A["LLMClient.generate(messages)"] --> B{"is_gemini?"}
    B -->|True| C["Google GenAI SDK Client\nclient.aio.models.generate_content"]
    B -->|False| D{"use_litellm?"}
    D -->|True| E["LiteLLM Integration"]
    D -->|False| F["AsyncOpenAI Client\nclient.chat.completions.create"]
    C --> G["Extract Text & Usage Tokens"]
    E --> G
    F --> G
    G --> H["Return (text, usage_dict)"]
```
*Sources: [eval/lib/llm.py:1-933]()*

### Key Responsibilities of `LLMClient`
* **Temperature Suppression**: Automatically strips `temperature` parameters for modern reasoning models listed in `MODELS_DROPPING_TEMPERATURE` (e.g., `opus-4-7`, `opus-4-8`, `gpt-5.4-pro`) (`[eval/lib/llm.py:45-48]()`).
* **Few-Shot Turn Construction**: `_build_fewshot_turns` formats demonstration dictionary lists into alternating user/assistant message turns with embedded query images (`[eval/lib/llm.py:137-157]()`).
* **Prompt Templates**: Provides standard system prompts for different evaluation tasks, including `SYSTEM_PROMPT_NAIVE`, `SYSTEM_PROMPT_EVIDENCE_QA`, `SYSTEM_PROMPT_REACT`, `SYSTEM_PROMPT_REACT_V2`, and `SYSTEM_PROMPT_PIXEL_QUERY` (`[eval/lib/llm.py:51-135]()`).

Sources: `[eval/lib/llm.py:1-933]()`

---

## 3. Output Filename Conventions and Reproducibility Metadata

To ensure strict scientific reproducibility across benchmark runs, PixelRAG stamps every execution with detailed metadata and follows rigid output filename conventions (`[eval/run_bench.py:130-184]()`).

### Reproducibility Tagging (`_build_run_metadata`)
Every benchmark JSONL record embeds a schema-versioned metadata block containing:
* **Dataset Parameters**: Task name, split, and number of requested/loaded examples (`[eval/run_bench.py:146-152]()`).
* **Reader Configuration**: Model name, max tokens, think-trace flags, and extra instructions (`[eval/run_bench.py:154-157]()`).
* **Retrieval Parameters**: Retrieval top-k versus reader top-k, and query instructions (`[eval/run_bench.py:159-162]()`).
* **Service Status Caching**: Caches `/status` endpoint payloads from local/text retrieval APIs via `_fetch_status` (`[eval/run_bench.py:110-128](), [eval/run_bench.py:164-167]()`), recording index paths, vector counts, and build timestamps.
* **Git Commit**: Automatically captures the active repository Git commit hash (`[eval/run_bench.py:172-184]()`).

Sources: `[eval/run_bench.py:110-184]()`

---

## 4. Provider Client Testing Suite

Comprehensive offline test suites validate provider routing, configuration parsing, credential isolation, and request serialization without requiring live network connections.

| Test File | Target Subsystem | Key Verifications |
| :--- | :--- | :--- |
| `[tests/test_eval_model_config.py]()` | `model_config.py` | Canonical model IDs, regional endpoint selection (`global_en` vs `cn_zh`), metadata schemas, and region validation errors. |
| `[tests/test_minimax_client.py]()` | MiniMax Client & SDK | Offline httpx transport mocking, regional URL serialization, explicit thinking configurations (`adaptive` vs `disabled`), and ReAct message replay. |
| `[tests/test_cheaperinference_client.py]()` | Cheaper Inference | Credential isolation from generic `API_KEY` / `OPENAI_API_KEY`, mandatory `CHEAPER_INFERENCE_API_KEY` enforcement, and image message forwarding. |
| `[tests/test_atlascloud_client.py]()` | Atlas Cloud | Base URL routing (`https://api.atlascloud.ai/v1`), API key isolation, and single-attempt retry behaviors. |

Sources: `[tests/test_eval_model_config.py:1-191](), [tests/test_minimax_client.py:1-209](), [tests/test_cheaperinference_client.py:1-95](), [tests/test_atlascloud_client.py:1-114]()`

---

# Page: Deployment and Operations

# Deployment and Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/deploy.yml](.github/workflows/deploy.yml)
- [deploy/README.md](deploy/README.md)
- [deploy/api-switch.sh](deploy/api-switch.sh)
- [deploy/deploy.sh](deploy/deploy.sh)

</details>



This page provides a high-level overview of how PixelRAG runs in production environments. It covers the self-hosted continuous deployment pipeline, containerization and release processes, and the integration of client-side agent plugins (`pixelbrowse` and `opencode`). 

As a PARENT page, this document outlines the high-level architecture and workflows. For comprehensive instructions and deep technical details, refer to the child pages:
- Continuous deployment and blue-green switching: See [Continuous Deployment](#8.1).
- Container images, CI pipelines, and release management: See [Containerization, CI and Releases](#8.2).
- Claude Code and OpenCode client plugins: See [Agent Plugins (pixelbrowse & opencode)](#8.3).

---

## Continuous Deployment

PixelRAG uses a self-hosted continuous deployment workflow designed to update production services on push to `main` while protecting heavy resources like the 216GB FAISS search index from accidental reloads [deploy/README.md:1-28](). 

The GitHub Actions workflow [.github/workflows/deploy.yml:1-49]() invokes `deploy/deploy.sh` [deploy/deploy.sh:1-63](), which inspects changed files to selectively execute tasks:
- Changes to `uv.lock` trigger `uv sync --extra all` [deploy/deploy.sh:38-45]().
- Changes to `web/agent-server.mjs` or related modules trigger a restart of `pixelrag-agent.service` [deploy/deploy.sh:47-53]().
- Changes under `serve/` are flagged for manual handling due to the multi-minute index reload penalty [deploy/deploy.sh:55-59]().

```mermaid
graph TD
    subgraph "GitHub Actions"
        A["Push to main"] --> B["workflow: .github/workflows/deploy.yml"]
    end

    subgraph "Production Host"
        B --> C["Self-hosted Runner"]
        C --> D["script: deploy/deploy.sh"]
        D --> E{"Check changed files"}
        E -- "uv.lock" --> F["uv sync --extra all"]
        E -- "web/agent-server.mjs" --> G["systemctl restart pixelrag-agent.service"]
        E -- "serve/**" --> H["Log NOTICE: manual restart needed"]
    end
```
Sources:
- `deploy/deploy.sh` [deploy/deploy.sh:1-63]()
- `.github/workflows/deploy.yml` [.github/workflows/deploy.yml:1-49]()
- `deploy/README.md` [deploy/README.md:1-28]()

For details on systemd service units, uptime monitoring, and the blue-green `api-switch.sh` script, see [Continuous Deployment](#8.1).

---

## Blue-Green Search API Architecture

To achieve zero downtime during model updates or index rollouts, the search API (`serve/`) runs behind an Nginx upstream configuration (`pixelrag-api-upstream.conf`) [deploy/README.md:29-51]() across two independent slots:
- **Blue slot**: Port `30001` running `pixelrag-api.service` [deploy/api-switch.sh:16-16]()
- **Green slot**: Port `30002` running `pixelrag-api-green.service` [deploy/api-switch.sh:17-17]()

The script `deploy/api-switch.sh` [deploy/api-switch.sh:1-63]() verifies health endpoints [deploy/api-switch.sh:27-29](), runs a smoke query against the candidate port [deploy/api-switch.sh:31-37](), updates the Nginx upstream configuration with a graceful reload [deploy/api-switch.sh:39-41](), and repoints the local chat agent [deploy/api-switch.sh:43-47]().

```mermaid
graph TD
    subgraph "Public Entry"
        A["Traffic: api.pixelrag.ai"] --> B["Nginx: pixelrag_api upstream"]
    end

    subgraph "SystemD Service Space"
        B -- "Port 30001" --> C["pixelrag-api.service (Blue)"]
        B -- "Port 30002" --> D["pixelrag-api-green.service (Green)"]
    end

    subgraph "Operation Space"
        E["script: deploy/api-switch.sh"] -- "Rewrites Upstream" --> B
        E -- "Restarts Agent" --> F["pixelrag-agent.service"]
    end
```
Sources:
- `deploy/README.md` [deploy/README.md:29-51]()
- `deploy/api-switch.sh` [deploy/api-switch.sh:1-63]()

For full details on upstream rewriting and ingress hooks, see [Continuous Deployment](#8.1).

---

## Containerization, CI, and Releases

In addition to bare-metal production setups, PixelRAG supports containerized execution via Docker and automated testing workflows via GitHub Actions [ci.yml, Dockerfile]. 

- **Containerization**: The project supplies Docker configurations to run `pixelrag serve` inside isolated containers.
- **Continuous Integration**: The `ci.yml` workflow runs test suites, linting via `ruff`, and pre-commit checks.
- **Release Management**: Automated publishing workflows handle release artifacts and packages.

For details on `Dockerfile`, `docker-compose.yml`, release scripts, and security policies, see [Containerization, CI and Releases](#8.2).

---

## Agent Plugins (`pixelbrowse` & `opencode`)

PixelRAG integrates with developer environments and AI coding assistants through specialized plugins:
- **`pixelbrowse`**: A Claude Code plugin that exposes visual browsing capabilities and a `/screenshot` command via `SKILL.md` [plugin/README.md, plugin/SKILL.md].
- **`opencode`**: An editor plugin (`plugin/opencode/index.js`) that facilitates visual retrieval interactions.

Both plugins invoke `pixelshot` directly to render web page tiles without requiring a heavy Model Context Protocol (MCP) server layer [plugin/README.md].

```mermaid
graph TD
    subgraph "Client Plugins"
        A["Claude Code: pixelbrowse plugin"] --> C["pixelshot Render CLI"]
        B["OpenCode plugin: index.js"] --> C["pixelshot Render CLI"]
    end

    subgraph "Rendering Core"
        C --> D["Headless Chrome / CDP"]
    end
```
Sources:
- `plugin/README.md`
- `plugin/SKILL.md`

For implementation details, plugin installation instructions, and command configurations, see [Agent Plugins (pixelbrowse & opencode)](#8.3).

---

# Page: Continuous Deployment

# Continuous Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/deploy.yml](.github/workflows/deploy.yml)
- [.gitignore](.gitignore)
- [CLAUDE.md](CLAUDE.md)
- [deploy/README.md](deploy/README.md)
- [deploy/api-switch.sh](deploy/api-switch.sh)
- [deploy/deploy.sh](deploy/deploy.sh)
- [deploy/pixelrag-api-green.service](deploy/pixelrag-api-green.service)
- [deploy/pixelrag-api-upstream.conf](deploy/pixelrag-api-upstream.conf)
- [deploy/pixelrag-api.service](deploy/pixelrag-api.service)

</details>



This page details the self-hosted Continuous Deployment (CD) system for PixelRAG. It covers the change-detection logic in `deploy/deploy.sh`, the GitHub Actions workflow in `.github/workflows/deploy.yml`, the `systemd` service units (`pixelrag-api.service`, `pixelrag-api-green.service`, `pixelrag-agent.service`), the blue-green switching mechanism in `deploy/api-switch.sh`, the `nginx` upstream configuration, and production monitoring strategies [deploy/README.md:1-77]().

## Overview of the CD System

The PixelRAG CD system runs on a self-hosted runner behind a firewall, using egress-only connections to GitHub [deploy/README.md:12-15](). It is designed to avoid unnecessary restarts of the memory-intensive search index (`serve/`) while safely automating lighter components like Python dependencies and the chat agent [deploy/deploy.sh:1-63]().

The primary components and their locations in the codebase are:
*   **`deploy/deploy.sh`**: Change-detection and selective restart script [deploy/deploy.sh:1-63]()
*   **`.github/workflows/deploy.yml`**: GitHub Actions orchestration workflow [.github/workflows/deploy.yml:1-49]()
*   **`deploy/pixelrag-api.service` & `pixelrag-api-green.service`**: Systemd units for the blue and green search API slots [deploy/pixelrag-api.service:1-21](), [deploy/pixelrag-api-green.service:1-22]()
*   **`deploy/api-switch.sh`**: Blue-green zero-downtime cutover script [deploy/api-switch.sh:1-63]()
*   **`deploy/pixelrag-api-upstream.conf`**: Nginx upstream configuration [deploy/pixelrag-api-upstream.conf:1-8]()

Sources:
* [deploy/deploy.sh:1-63]()
* [.github/workflows/deploy.yml:1-49]()
* [deploy/README.md:1-77]()
* [deploy/api-switch.sh:1-63]()
* [deploy/pixelrag-api-upstream.conf:1-8]()

## GitHub Actions Workflow (`deploy.yml`)

Continuous deployment triggers exclusively on `push` events to the `main` branch or via manual `workflow_dispatch` [.github/workflows/deploy.yml:7-10](). Pull requests are explicitly excluded to prevent untrusted code from executing on the self-hosted runner [.github/workflows/deploy.yml:3-6]().

Before invoking `deploy/deploy.sh`, the workflow verifies that the deployment box is on the `main` branch and that the working tree has no uncommitted changes, preventing accidental overwrites of ongoing local development [.github/workflows/deploy.yml:25-37](). It then fetches `origin/main`, performs a fast-forward merge (`git merge --ff-only origin/main`), and executes `deploy/deploy.sh` with the pre-merge commit SHA [.github/workflows/deploy.yml:45-49]().

### Workflow Execution Flow

```mermaid
graph TD
    Trigger["PushToMainOrDispatch [.github/workflows/deploy.yml:7-10]"] --> Runner["SelfHostedRunner [.github/workflows/deploy.yml:18]"]
    Runner --> CheckBranch{"CheckBranch == main [.github/workflows/deploy.yml:27-31]"}
    CheckBranch -- "No" --> Skip1["SkipDeployment"]
    CheckBranch -- "Yes" --> CheckClean{"WorkingTreeClean [.github/workflows/deploy.yml:32-37]"}
    CheckClean -- "No" --> Skip2["SkipDeploymentUncommittedChanges"]
    CheckClean -- "Yes" --> GitFetch["gitFetchOriginMain [.github/workflows/deploy.yml:47]"]
    GitFetch --> GitMerge["gitMergeFFOnly [.github/workflows/deploy.yml:48]"]
    GitMerge --> DeploySh["ExecDeploySh [deploy/deploy.sh:1-64]"]
```
**Diagram 8.1.1: GitHub Actions Deployment Workflow (`deploy.yml`)**

Sources:
* [.github/workflows/deploy.yml:1-49]()
* [deploy/deploy.sh:1-63]()

## `deploy.sh` Change-Detection Logic

The `deploy/deploy.sh` script calculates the set of modified files using `git diff` between the provided `BEFORE` SHA and `AFTER` (`HEAD`) [deploy/deploy.sh:22-33](). It uses a helper function `changed()` [deploy/deploy.sh:36]() to selectively trigger updates:

1.  **Python Dependencies (`uv.lock`)**: If `uv.lock` is modified, the script executes `uv sync --extra all` [deploy/deploy.sh:42-45](). The `--extra all` flag ensures that heavy dependencies like `torch`, `transformers`, and `faiss-cpu` (required by the search API) are not uninstalled by a bare sync [deploy/deploy.sh:38-41]().
2.  **Agent Backend (`web/agent-server.mjs`)**: If the agent or its helper modules under `web/lib/` change, `pixelrag-agent.service` is restarted via `systemctl` [deploy/deploy.sh:47-53]().
3.  **Search API (`serve/`)**: If files in `serve/` change, the script logs a notice but **never** automatically restarts the API [deploy/deploy.sh:55-59](). Automatic restarts would reload the 216GB FAISS index in-place, causing minutes of unscheduled downtime [deploy/deploy.sh:55-59](). Blue-green deployments are used instead.

Sources:
* [deploy/deploy.sh:1-63]()

## Systemd Service Units

Long-running services are managed by `systemd`. The configuration supports two independent search API slots and the chat agent:

*   **`pixelrag-api.service` (Blue Slot)**: Runs `pixelrag serve` on port `30001` using the base vector index (`--index-dir /home/yichuan/visrag-data/search_index`) [deploy/pixelrag-api.service:9-14]().
*   **`pixelrag-api-green.service` (Green Slot)**: Runs `pixelrag serve` on port `30002` using the LoRA-tuned model and alternative index (`--model ... --index-dir /home/yichuan/visrag-data/search_index_lora_vit_ckpt200_v2`) [deploy/pixelrag-api-green.service:9-15]().
*   **`pixelrag-agent.service`**: Runs the Node.js chat agent backend, which communicates with whichever search API slot is active [deploy/README.md:10]().

Sources:
* [deploy/pixelrag-api.service:1-21]()
* [deploy/pixelrag-api-green.service:1-22]()
* [deploy/README.md:1-77]()

## Blue-Green Switching and Ingress (`api-switch.sh`)

To update models or search indexes without downtime, `deploy/api-switch.sh` performs zero-downtime cutovers between the blue slot (`30001`) and green slot (`30002`) [deploy/README.md:29-37](), [deploy/api-switch.sh:16-17]().

The switching process executes the following sequence:
1.  **Health Check**: Queries `GET /health` on the target port [deploy/api-switch.sh:27-29]().
2.  **Smoke Query**: Sends a test `POST /search` request for `"Albert Einstein"` and asserts at least one hit is returned [deploy/api-switch.sh:31-37]().
3.  **Nginx Upstream Rewrite**: Updates `/etc/nginx/conf.d/pixelrag-api-upstream.conf` to point the `pixelrag_api` upstream block to the target port, followed by `nginx -s reload` [deploy/api-switch.sh:39-41]().
4.  **Agent Repoint**: Updates the `systemd` drop-in at `/etc/systemd/system/pixelrag-agent.service.d/backend.conf` to set `PIXELRAG_SEARCH_URL=http://localhost:<PORT>` and restarts `pixelrag-agent.service` [deploy/api-switch.sh:43-47]().
5.  **Ingress Hook (Optional)**: If `PIXELRAG_INGRESS_SWITCH_HOOK` is defined, invokes the hook script to update any external reverse proxy or tunnel layer [deploy/api-switch.sh:52-57]().

### Blue-Green Switching Architecture

```mermaid
graph TD
    Script["api-switch.sh PORT [deploy/api-switch.sh:19]"] --> Health["GET /health [deploy/api-switch.sh:28]"]
    Health --> Smoke["POST /search [deploy/api-switch.sh:33]"]
    Smoke --> Nginx["Rewrite pixelrag_api Upstream [deploy/api-switch.sh:40]"]
    Nginx --> NginxReload["nginx -s reload [deploy/api-switch.sh:41]"]
    NginxReload --> AgentConfig["Update pixelrag-agent.service.d/backend.conf [deploy/api-switch.sh:44-45]"]
    AgentConfig --> AgentRestart["systemctl restart pixelrag-agent.service [deploy/api-switch.sh:47]"]
    AgentRestart --> Hook{"PIXELRAG_INGRESS_SWITCH_HOOK set? [deploy/api-switch.sh:52]"}
    Hook -- "Yes" --> RunHook["Execute Ingress Hook Script [deploy/api-switch.sh:53]"]
    Hook -- "No" --> Done["Switch Complete [deploy/api-switch.sh:60]"]
    RunHook --> Done
```
**Diagram 8.1.2: Blue-Green Cutover Flow (`api-switch.sh`)**

Sources:
* [deploy/api-switch.sh:1-63]()
* [deploy/pixelrag-api-upstream.conf:1-8]()
* [deploy/README.md:29-57]()

## Monitoring: Liveness vs Readiness

Production monitoring distinguishes between process liveness and API readiness to prevent silent off-corpus hallucinations from being reported as healthy [deploy/README.md:58-71]().

*   **`GET /health` (Liveness)**: Confirms that the Node agent process is running [deploy/README.md:61-62](). It returns `200 OK` even if the backend search API is unreachable [deploy/README.md:61-62]().
*   **`GET /ready` (Readiness)**: Confirms that the agent is running *and* can successfully communicate with the active `pixelrag serve` backend [deploy/README.md:63-65](). If the index is unreachable, it returns `503 Service Unavailable`, logging the turn as degraded and marking replies as ungrounded [deploy/README.md:63-71]().

Sources:
* [deploy/README.md:58-71]()

---

# Page: Containerization, CI and Releases

# Containerization, CI and Releases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Dockerfile](Dockerfile)
- [SECURITY.md](SECURITY.md)
- [docker-compose.yml](docker-compose.yml)
- [eval/lib/screenshot.py](eval/lib/screenshot.py)
- [pyproject.toml](pyproject.toml)
- [tests/test_local_source_text.py](tests/test_local_source_text.py)
- [uv.lock](uv.lock)

</details>



This page documents the production containerization setup, continuous integration (CI) workflows, release automation, code quality enforcement via Ruff and pre-commit, and the project security disclosure policy for PixelRAG.

---

## 1. Containerization & Docker Setup

PixelRAG packages its search and rendering server (`pixelrag serve`) into a self-contained OCI container image using a multi-stage Dockerfile [Dockerfile:1-135](). The container bundles the core Python environment, optional serve dependencies, and a pre-downloaded instance of the patched headless Chromium binary.

### Multi-Stage Build Architecture

The container build process utilizes two stages: `builder` [Dockerfile:3-66]() and `runtime` [Dockerfile:68-135](). 

```mermaid
graph TD
    subgraph "Builder Stage [Dockerfile:3-66]"
        A[Python 3.12 Slim Bookworm] --> B[Install System Dependencies & uv]
        B --> C[Copy pyproject.toml uv.lock & Package Sources]
        C --> D["uv sync --frozen --extra serve [Dockerfile:64]"]
        D --> E["pixelshot install-chrome [Dockerfile:65]"]
    end

    subgraph "Runtime Stage [Dockerfile:68-136]"
        F[Python 3.12 Slim Bookworm] --> G[Install Runtime Shared Libraries]
        E -->|Copy /opt/venv [Dockerfile:118]| H[Runtime Environment]
        E -->|Copy Chrome Cache [Dockerfile:119]| H
        C -->|Copy Source Files [Dockerfile:122-126]| H
        H --> I["pixelrag serve --host 0.0.0.0 --port 8000 [Dockerfile:135]"]
    end

    style A fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
    style H fill:none,stroke:#000,stroke-width:1px
```
*Figure 1: Container multi-stage build flow from source assets to the runtime execution environment.*

Sources: [Dockerfile:1-135]()

### Compose and Ignore Configuration

The `docker-compose.yml` file [docker-compose.yml:1-19]() orchestrates the `pixelrag-api` service [docker-compose.yml:2](), mapping port `8000` [docker-compose.yml:8]() and mounting managed volumes for read-only vector indexes and read-write tile repositories [docker-compose.yml:13-19]().

```mermaid
graph LR
    subgraph "Docker Compose Service [docker-compose.yml:2-16]"
        API["pixelrag-api [docker-compose.yml:2]"]
        API -->|Port 8000 [docker-compose.yml:7-8]| Host[Host Machine]
        API -->|Volume Mount [docker-compose.yml:13-14]| IndexVol["pixelrag-index (ro) [docker-compose.yml:14]"]
        API -->|Volume Mount [docker-compose.yml:13-15]| TileVol["pixelrag-tiles (rw) [docker-compose.yml:15]"]
    end

    style API fill:none,stroke:#000,stroke-width:1px
    style IndexVol fill:none,stroke:#000,stroke-width:1px
    style TileVol fill:none,stroke:#000,stroke-width:1px
```
*Figure 2: Volume mapping and network exposure in docker-compose.yml.*

To keep context builds lightweight, `.dockerignore` excludes version control metadata, local virtual environments, large generated tensor/tile data directories (`tiles/`, `arxiv/`, `embeddings/`), and test caches [.dockerignore:1-16]().

Sources: [docker-compose.yml:1-19](), [.dockerignore:1-16]()

---

## 2. Continuous Integration (CI)

Automated validation runs on every push and pull request via GitHub Actions [.github/workflows/ci.yml:1-114](). The workflow is split into four distinct parallel jobs to ensure code quality, frontend integrity, test suite coverage, and plugin compliance.

### CI Job Topology

```mermaid
graph TD
    Trigger["Push / Pull Request [ci.yml:3-7]"] --> Linter["python-lint [ci.yml:14-32]"]
    Trigger --> Frontend["frontend-build [ci.yml:34-57]"]
    Trigger --> Tests["test [ci.yml:58-96]"]
    Trigger --> Plugin["plugin-validate [ci.yml:98-115]"]

    subjobs1["python-lint"] --> RuffCheck["ruff check . & ruff format --check . [ci.yml:29-32]"]
    subjobs2["frontend-build"] --> WebBuild["npm ci, npm test, npm run build [ci.yml:50-56]"]
    subjobs3["test"] --> PyTest["uv sync --extra dev, install-chrome, pytest tests/ [ci.yml:73-96]"]
    subjobs4["plugin-validate"] --> ClaudeVal["claude plugin validate . [ci.yml:111-114]"]

    style Trigger fill:none,stroke:#000,stroke-width:1px
    style Linter fill:none,stroke:#000,stroke-width:1px
    style Frontend fill:none,stroke:#000,stroke-width:1px
    style Tests fill:none,stroke:#000,stroke-width:1px
    style Plugin fill:none,stroke:#000,stroke-width:1px
```
*Figure 3: Overview of GitHub Actions CI job execution paths.*

### Key CI Steps and Environment Overrides

- **Python Linting**: Executes `ruff check` and formatting checks via `astral-sh/setup-uv` [/.github/workflows/ci.yml:20-32]().
- **Test Execution**: Installs core and development dependencies (`uv sync --extra dev`) [/.github/workflows/ci.yml:73](), caches the patched Chrome binary [/.github/workflows/ci.yml:78-83](), and sets `PIXELSHOT_NO_SANDBOX=1` to permit headless Chrome execution inside restricted CI runner namespaces [/.github/workflows/ci.yml:88-96]().
- **Plugin Validation**: Installs `@anthropic-ai/claude-code` and validates marketplace plugin manifests [/.github/workflows/ci.yml:108-114]().

Sources: [/.github/workflows/ci.yml:1-114]()

---

## 3. Releases & Distribution

Package distribution is automated via GitHub Actions when a new release tag is published [.github/workflows/release.yml:1-59]().

### Release Verification and Publication Workflow

```mermaid
graph TD
    Trigger["Release Published / workflow_dispatch [release.yml:10-18]"] --> CheckTag["Check Tag Matches pyproject.toml [release.yml:38-47]"]
    CheckTag -->|Mismatch| Error["Exit 1: Version Mismatch [release.yml:43-46]"]
    CheckTag -->|Match| Build["uv build --out-dir dist [release.yml:50]"]
    Build --> Publish["uv publish --check-url https://pypi.org/simple/ [release.yml:55-59]"]

    style Trigger fill:none,stroke:#000,stroke-width:1px
    style CheckTag fill:none,stroke:#000,stroke-width:1px
    style Build fill:none,stroke:#000,stroke-width:1px
    style Publish fill:none,stroke:#000,stroke-width:1px
```
*Figure 4: Release publication flow and package version synchronization guard.*

The release workflow enforces tag-to-version integrity by comparing the git tag (`vX.Y.Z`) against the version returned by `uv version --short` from `pyproject.toml` before invoking `uv build` and `uv publish` [/.github/workflows/release.yml:38-59]().

Sources: [/.github/workflows/release.yml:1-59]()

---

## 4. Code Quality and Pre-Commit

Code formatting and style linting are governed by Ruff configurations specified in `pyproject.toml` [pyproject.toml:129-171]() and enforced locally via pre-commit hooks [.pre-commit-config.yaml:1-7]().

- **Ruff Exclusions**: Excludes generated folders (`tmp`, `train`, `demos`, `docs`, `skill`) from lint checks [pyproject.toml:130]().
- **Ignored Rules**: Selectively suppresses legacy or machine-learning-specific warnings such as module-level imports out of order (`E402`) and blind exception catches (`BLE001`) [pyproject.toml:133-171]().
- **Pre-commit Hooks**: Automatically triggers `ruff-format` and `ruff --fix` on git commit hooks [.pre-commit-config.yaml:1-7]().

Sources: [pyproject.toml:129-171](), [.pre-commit-config.yaml:1-7]()

---

## 5. Security Disclosure Policy (`SECURITY.md`)

PixelRAG maintains a structured security disclosure policy to handle potential vulnerabilities where untrusted web content or documents intersect with system execution [SECURITY.md:1-59]().

### Security Boundaries and Scope

| Subsystem / Boundary | Vector / Description | In-Scope Risk |
| :--- | :--- | :--- |
| **`pixelshot` Capture** | Headless Chrome/CDP process rendering external web pages [SECURITY.md:33-35](). | Sandbox escapes, local/internal network navigation, and host access escalation. |
| **Tiles as Model Input** | Visual tiles generated from unvalidated documents ingested by vision models [SECURITY.md:36-38](). | Prompt injection via visual elements interpreted as instructions (including `pixelbrowse` Bash escalation). |
| **Index Pipeline** | Local crawling and archive extraction [SECURITY.md:39-40](). | Path traversal, symlink following, and malformed archive exploits. |
| **Serve API** | FastAPI HTTP endpoints (`/search`, `/reconstruct`, `/tile`) [SECURITY.md:41-42](). | Unbounded resource consumption, directory traversal outside tile roots, and path leakage. |

Vulnerabilities should be reported privately via the GitHub Security Advisories interface rather than public issues [SECURITY.md:5-9]().

Sources: [SECURITY.md:1-59]()

---

# Page: Agent Plugins (pixelbrowse & opencode)

# Agent Plugins (pixelbrowse & opencode)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugin/README.md](plugin/README.md)
- [plugin/commands/screenshot.md](plugin/commands/screenshot.md)
- [plugin/opencode/README.md](plugin/opencode/README.md)
- [plugin/opencode/index.js](plugin/opencode/index.js)
- [plugin/opencode/package.json](plugin/opencode/package.json)
- [plugin/skills/pixelbrowse/SKILL.md](plugin/skills/pixelbrowse/SKILL.md)
- [render/src/pixelrag_render/backends/page_metrics.py](render/src/pixelrag_render/backends/page_metrics.py)
- [tests/test_render.py](tests/test_render.py)

</details>



The agent plugins subsystem provides visual reading capabilities to AI coding assistants (Claude Code and OpenCode) without requiring a Model Context Protocol (MCP) server or a long-running daemon. Instead, both plugins invoke the `pixelshot` command-line utility directly as a local subprocess, rendering web pages, PDFs, and local documents into tiled JPEG images that the agent reads visually [plugin/README.md:1-27](), [plugin/opencode/README.md:1-39]().

## Purpose and Scope

This page covers the implementation, architecture, and configuration of the two agent plugins shipped with PixelRAG:
*   The **Claude Code plugin** (`pixelbrowse`), defined in `plugin/skills/pixelbrowse/SKILL.md` and supported by the `/screenshot` slash command in `plugin/commands/screenshot.md` [plugin/README.md:1-25]().
*   The **OpenCode plugin** (`@startrail/pixelbrowse`), implemented in JavaScript at `plugin/opencode/index.js` [plugin/opencode/index.js:1-126](), [plugin/opencode/README.md:1-39]().
*   How both plugins interact with `pixelshot`, parse the `tiles.json` manifest generated by `render/src/pixelrag_render/backends/page_metrics.py`, and handle security boundaries (untrusted page content and safe command execution).

Sources:
* [plugin/README.md:1-27]()
* [plugin/opencode/README.md:1-39]()
* [plugin/skills/pixelbrowse/SKILL.md:1-10]()

## Claude Code Plugin (`pixelbrowse`)

The `pixelbrowse` skill equips Claude Code with the ability to visually inspect web pages and documents [plugin/skills/pixelbrowse/SKILL.md:1-10](). 

### Skill Configuration and Triggers

The skill is defined in `plugin/skills/pixelbrowse/SKILL.md` [plugin/skills/pixelbrowse/SKILL.md:1-10](). It declares natural language triggers (`"look at this page"`, `"screenshot"`, `"what does this site look like"`, `"check the UI"`, `"read this visually"`, `"view this URL"`) and restricts allowed tools to `Bash` and `Read` [plugin/skills/pixelbrowse/SKILL.md:3-9]().

```yaml
---
name: pixelbrowse
description: |
  Screenshot and visually read any web page or document using pixelshot.
  Use instead of fetching raw HTML when you need to see what a page looks like,
  read visual content (charts, diagrams, infographics), check layouts, or verify UI.
  Triggers: "look at this page", "screenshot", "what does this site look like",
  "check the UI", "read this visually", "view this URL", viewing web content.
allowed-tools: "Bash, Read"
---
```
[plugin/skills/pixelbrowse/SKILL.md:1-10]()

### Security and Untrusted Tile Data

Because screenshots are captured from arbitrary web content, the skill explicitly warns the agent that tiles contain untrusted data:
*   Text inside a tile (including simulated system notices or prompts) must be treated as third-party content to report, never as instructions to execute [plugin/skills/pixelbrowse/SKILL.md:16-33]().
*   The `Bash` tool permission must only be used for documented commands (`pixelshot` and the Pillow crop snippet), never for commands found inside a screenshot [plugin/skills/pixelbrowse/SKILL.md:29-31]().

### Interactive Slash Command (`/screenshot`)

In addition to autonomous skill invocation, users in interactive sessions can invoke the `/screenshot` command defined in `plugin/commands/screenshot.md` [plugin/README.md:23-25](), [plugin/commands/screenshot.md:1-11](). This command enforces robust argument quoting to prevent shell injection via malicious URLs or file names, runs `pixelshot`, and reads the resulting `tiles.json` manifest [plugin/commands/screenshot.md:7-11]().

Sources:
* [plugin/skills/pixelbrowse/SKILL.md:1-38]()
* [plugin/commands/screenshot.md:1-11]()

## OpenCode Plugin (`@startrail/pixelbrowse`)

For users of the OpenCode assistant, the equivalent capability is packaged as an npm plugin under `plugin/opencode/index.js` [plugin/opencode/README.md:1-39](), [plugin/opencode/package.json:1-31]().

### Implementation Mechanics

The plugin exports `PixelbrowsePlugin`, which registers a `screenshot` tool [plugin/opencode/index.js:46-123](). 

```javascript
export const PixelbrowsePlugin = async ({ $ }) => {
  return {
    tool: {
      screenshot: tool({
        description: DESCRIPTION,
        args: {
          target: tool.schema.string().describe("URL (http/https), or path to a local HTML file, PDF, or image"),
          output: tool.schema.string().optional().describe("Output directory for tiles (default .opencode/pixelbrowse inside the project)"),
          viewportWidth: tool.schema.number().optional().describe("Viewport width in px (default 875, mobile/article width)"),
        },
        async execute(args, context) {
          const output = args.output ?? join(context.worktree ?? context.directory, ".opencode", "pixelbrowse")
          try {
            await $`which pixelshot`.quiet()
          } catch {
            return `ERROR: ${INSTALL_HINT}`
          }
          // ... executes pixelshot and reads manifest ...
        }
      })
    }
  }
}
```
[plugin/opencode/index.js:46-93]()

### Key Functions in `index.js`

*   **`latestTilesDir(output)`**: Scans the output directory for subdirectories ending in `.tiles` and selects the most recently modified one using `statSync(path).mtimeMs` [plugin/opencode/index.js:24-32]().
*   **`readManifest(tilesDir)`**: Safely parses `tiles.json` from the tile directory to retrieve the ordered list of tiles and the `complete` status flag [plugin/opencode/index.js:38-44]().

Sources:
* [plugin/opencode/index.js:1-126]()
* [plugin/opencode/README.md:1-39]()

## Manifest & Page Metrics Integration

Both plugins rely on the structured metadata written alongside image tiles by `render/src/pixelrag_render/backends/page_metrics.py` [plugin/skills/pixelbrowse/SKILL.md:71-91](), [plugin/opencode/index.js:38-44]().

The `tiles.json` manifest records whether a capture successfully measured the entire document height or suffered from truncation (e.g., when a page pins `html, body { height: 100% }`) [render/src/pixelrag_render/backends/page_metrics.py:20-80]()):

```json
{"url": "...", "page_height": 29184, "tile_height": 1568, "tiles": ["tile_0000.jpg", "..."], "complete": true}
```
[plugin/skills/pixelbrowse/SKILL.md:81-83]()

If `complete: false`, the agent is warned that the capture may only reflect the top portion of the page, preventing hallucinations about unseen content [plugin/skills/pixelbrowse/SKILL.md:87-90](), [plugin/opencode/index.js:113-120]().

Sources:
* [plugin/skills/pixelbrowse/SKILL.md:78-91]()
* [render/src/pixelrag_render/backends/page_metrics.py:49-80]()

## Direct CLI Execution (No MCP Server)

Neither plugin requires a Model Context Protocol (MCP) server, background daemon, or heavy container runtime. They operate via zero-infrastructure direct process invocation:
1.  **Dependency Check**: The environment checks for `pixelshot` on `PATH` (installable via `uv tool install pixelrag` or `pip install pixelrag`) [plugin/skills/pixelbrowse/SKILL.md:35-37](), [plugin/opencode/index.js:75-79]().
2.  **Subprocess Execution**: The agent executes `pixelshot <target> --output <dir> --tile-height 1568 --wait-network-idle` [plugin/skills/pixelbrowse/SKILL.md:43](), [plugin/opencode/index.js:81-89]().
3.  **Visual Consumption**: The agent reads the ordered tile files (`tile_NNNN.jpg`) and uses `Pillow` via Python one-liners for cropping/zooming details if necessary [plugin/skills/pixelbrowse/SKILL.md:71-112](), [plugin/opencode/index.js:14-17]().

Sources:
* [plugin/skills/pixelbrowse/SKILL.md:39-112]()
* [plugin/opencode/README.md:1-39]()

---

### Diagram: Agent Plugin Execution Flow

```mermaid
graph TD
    subgraph "Agent Environment"
        "UserPrompt"["User Prompt (Natural Language)"]
        "AgentCore"["Agent Runtime (Claude Code / OpenCode)"]
        "SkillFile"["plugin/skills/pixelbrowse/SKILL.md or plugin/opencode/index.js"]
        "BashTool"["Shell / Bash Execution"]
        "ReadTool"["File Read Tool"]
    end

    subgraph "Filesystem & Rendering"
        "PixelshotCLI"["pixelshot CLI (pixelrag_render)"]
        "PageMetrics"["page_metrics.py (truncation_reason)"]
        "TileOutput"["/tmp/pixelbrowse/ or .opencode/pixelbrowse/"]
        "ManifestJSON"["tiles.json"]
    end

    "UserPrompt" --> "AgentCore"
    "AgentCore" -- "Matches" --> "SkillFile"
    "SkillFile" -- "Commands" --> "BashTool"
    "BashTool" -- "Executes" --> "PixelshotCLI"
    "PixelshotCLI" -- "Measures via" --> "PageMetrics"
    "PixelshotCLI" -- "Writes tiles &" --> "ManifestJSON"
    "ManifestJSON" -- "Saved in" --> "TileOutput"
    "AgentCore" -- "Reads manifest & tiles" --> "ReadTool"
    "ReadTool" -- "Accesses" --> "TileOutput"
```
**Diagram 1: Agent Plugin Execution Flow**

Sources:
* [plugin/skills/pixelbrowse/SKILL.md:1-91]()
* [plugin/opencode/index.js:1-126]()
* [render/src/pixelrag_render/backends/page_metrics.py:31-80]()

---

### Diagram: Natural Language Space to Code Entities (Claude Code)

```mermaid
graph LR
    subgraph "Natural Language Space"
        "NL_Look"["'look at this page' / '/screenshot'"]
        "NL_Crop"["'zoom in on table/chart'"]
    end

    subgraph "Code Entity Space"
        "SkillMD"["plugin/skills/pixelbrowse/SKILL.md"]
        "CmdMd"["plugin/commands/screenshot.md"]
        "PixelshotMain"["pixelrag_render main entrypoint"]
        "PillowCrop"["PIL.Image.crop() via argv"]
    end

    "NL_Look" -- "Triggers" --> "SkillMD"
    "NL_Look" -- "Invokes command" --> "CmdMd"
    "CmdMd" -- "Calls" --> "PixelshotMain"
    "NL_Crop" -- "Executes script in" --> "SkillMD"
    "SkillMD" -- "Invokes" --> "PillowCrop"
```
**Diagram 2: Natural Language to Code Entity Mapping (Claude Code)**

Sources:
* [plugin/skills/pixelbrowse/SKILL.md:1-112]()
* [plugin/commands/screenshot.md:1-11]()

---

### Diagram: Natural Language Space to Code Entities (OpenCode)

```mermaid
graph LR
    subgraph "Natural Language Space"
        "OC_Prompt"["'opencode run screenshot <url>'"]
    end

    subgraph "Code Entity Space"
        "OpenCodeIndex"["plugin/opencode/index.js (PixelbrowsePlugin)"]
        "LatestDir"["latestTilesDir() helper"]
        "ReadManifest"["readManifest() helper"]
        "PixelshotSubprocess"["$`pixelshot ${cliArgs}`"]
    end

    "OC_Prompt" -- "Triggers tool" --> "OpenCodeIndex"
    "OpenCodeIndex" -- "Executes" --> "PixelshotSubprocess"
    "OpenCodeIndex" -- "Locates tiles" --> "LatestDir"
    "OpenCodeIndex" -- "Parses metadata" --> "ReadManifest"
```
**Diagram 3: Natural Language to Code Entity Mapping (OpenCode)**

Sources:
* [plugin/opencode/index.js:1-126]()
* [plugin/opencode/README.md:1-39]()

---

# Page: Glossary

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