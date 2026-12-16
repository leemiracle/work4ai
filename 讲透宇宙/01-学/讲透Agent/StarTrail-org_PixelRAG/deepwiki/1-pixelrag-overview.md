<!-- source: DeepWiki mcp.deepwiki.com · repo StarTrail-org/PixelRAG · page 1 PixelRAG Overview · fetched 2026-11-13 -->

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

