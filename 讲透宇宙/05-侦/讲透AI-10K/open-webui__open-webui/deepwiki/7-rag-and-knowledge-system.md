<!-- source: DeepWiki mcp.deepwiki.com · repo open-webui/open-webui · page 7 RAG and Knowledge System · fetched 2026-11-19 -->

# RAG and Knowledge System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/open_webui/config.py](backend/open_webui/config.py)
- [backend/open_webui/main.py](backend/open_webui/main.py)
- [backend/open_webui/retrieval/loaders/datalab_marker.py](backend/open_webui/retrieval/loaders/datalab_marker.py)
- [backend/open_webui/retrieval/loaders/external_document.py](backend/open_webui/retrieval/loaders/external_document.py)
- [backend/open_webui/retrieval/loaders/main.py](backend/open_webui/retrieval/loaders/main.py)
- [backend/open_webui/retrieval/loaders/mineru.py](backend/open_webui/retrieval/loaders/mineru.py)
- [backend/open_webui/retrieval/loaders/mistral.py](backend/open_webui/retrieval/loaders/mistral.py)
- [backend/open_webui/retrieval/utils.py](backend/open_webui/retrieval/utils.py)
- [backend/open_webui/retrieval/web/firecrawl.py](backend/open_webui/retrieval/web/firecrawl.py)
- [backend/open_webui/retrieval/web/main.py](backend/open_webui/retrieval/web/main.py)
- [backend/open_webui/retrieval/web/utils.py](backend/open_webui/retrieval/web/utils.py)
- [backend/open_webui/routers/retrieval.py](backend/open_webui/routers/retrieval.py)
- [backend/open_webui/utils/middleware.py](backend/open_webui/utils/middleware.py)
- [src/lib/apis/retrieval/index.ts](src/lib/apis/retrieval/index.ts)
- [src/lib/components/admin/Settings/Documents.svelte](src/lib/components/admin/Settings/Documents.svelte)

</details>



## Purpose and scope

Open WebUI’s Retrieval Augmented Generation (RAG) subsystem connects document content to model queries: content is loaded and split, embeddings and vector storage support search, and retrieval utilities provide candidate context. This page maps the stages and their code entry points; implementation details belong in the linked child pages. [backend/open_webui/routers/retrieval.py:31-36](), [backend/open_webui/retrieval/utils.py:16-20](), [backend/open_webui/retrieval/utils.py:69-75]()

Sources: [backend/open_webui/routers/retrieval.py:31-36](), [backend/open_webui/retrieval/utils.py:16-20](), [backend/open_webui/retrieval/utils.py:69-75]()

## System overview

The retrieval router imports document loaders, embedding and reranking utilities, vector database clients, and file and knowledge models. `retrieval.utils` supplies shared loader construction and query helpers, while `retrieval.loaders.main` selects among loader implementations. Together, these code areas mark the main boundaries of the RAG subsystem. [backend/open_webui/routers/retrieval.py:64-85](), [backend/open_webui/retrieval/utils.py:83-97](), [backend/open_webui/retrieval/loaders/main.py:20-32]()

Sources: [backend/open_webui/routers/retrieval.py:64-85](), [backend/open_webui/retrieval/utils.py:83-97](), [backend/open_webui/retrieval/loaders/main.py:20-32]()

### Natural language to code entities: configuration and ingestion

The Documents settings UI exposes RAG configuration through functions in `$lib/apis/retrieval`; the backend retrieval subsystem contains loader and vector-client entities. This diagram maps those user-facing concepts to searchable code symbols, without implying a particular call sequence between every component. [src/lib/components/admin/Settings/Documents.svelte:9-23](), [src/lib/apis/retrieval/index.ts:3-19](), [backend/open_webui/routers/retrieval.py:69-85]()

**Diagram: Configuration and ingestion code map**

```mermaid
flowchart LR
    UserConcept["Configure document processing"]
    SettingsUI["Documents.svelte"]
    RetrievalAPI["getRAGConfig"]
    Router["routers/retrieval.py"]
    LoaderFactory["build_loader_from_config"]
    Loader["retrieval/loaders/main.py"]
    VectorFactory["get_vector_db_client"]
    UserConcept --> SettingsUI
    SettingsUI --> RetrievalAPI
    Router --> LoaderFactory
    LoaderFactory --> Loader
    Router --> VectorFactory
```

Sources: [src/lib/components/admin/Settings/Documents.svelte:9-23](), [src/lib/apis/retrieval/index.ts:3-19](), [backend/open_webui/routers/retrieval.py:69-85](), [backend/open_webui/retrieval/utils.py:83-97]()

### Natural language to code entities: query and ranking

The retrieval code includes `BM25Retriever`, vector query helpers, and reranker initialization. The admin Documents settings UI also exposes query settings including `k`, `k_reranker`, and `hybrid`. These symbols locate the code and configuration relevant to search and ranking. [backend/open_webui/retrieval/utils.py:69-75](), [backend/open_webui/routers/retrieval.py:71-82](), [backend/open_webui/routers/retrieval.py:171-186](), [src/lib/components/admin/Settings/Documents.svelte:66-72]()

**Diagram: Search and ranking code map**

```mermaid
flowchart LR
    UserConcept["Find relevant knowledge"]
    QuerySettings["Documents.svelte querySettings"]
    RetrievalUtils["retrieval/utils.py"]
    VectorQuery["query_collection_with_hybrid_search"]
    BM25["BM25Retriever"]
    Reranker["get_rf"]
    UserConcept --> QuerySettings
    RetrievalUtils --> VectorQuery
    RetrievalUtils --> BM25
    VectorQuery --> Reranker
    BM25 --> Reranker
```

Sources: [src/lib/components/admin/Settings/Documents.svelte:66-72](), [backend/open_webui/retrieval/utils.py:69-75](), [backend/open_webui/routers/retrieval.py:71-82](), [backend/open_webui/routers/retrieval.py:171-186]()

## Pipeline stages

| Stage | Role in the system | Details |
|---|---|---|
| Ingestion and knowledge files | The retrieval router imports file and knowledge models alongside the vector client and loader utilities. | [Document Ingestion Pipeline](#7.1) [backend/open_webui/routers/retrieval.py:64-85]() |
| Content extraction | `build_loader_from_config` constructs the shared `Loader`; `loaders.main` imports multiple loader implementations. | [Content Extraction Engines](#7.2) [backend/open_webui/retrieval/utils.py:93-97](), [backend/open_webui/retrieval/loaders/main.py:20-32]() |
| Chunking | The retrieval router imports Markdown-header, recursive-character, and token text splitters. | [Text Splitting and Chunking](#7.3) [backend/open_webui/routers/retrieval.py:31-36]() |
| Embeddings | `get_ef` includes a Sentence Transformers path; the Documents UI supports configuration for Ollama, OpenAI, and Azure OpenAI. | [Embedding Generation](#7.4) [backend/open_webui/routers/retrieval.py:148-168](), [src/lib/components/admin/Settings/Documents.svelte:134-150]() |
| Vector storage | The retrieval router imports `get_vector_db_client` and `ASYNC_VECTOR_DB_CLIENT`. | [Vector Database Integration](#7.5) [backend/open_webui/routers/retrieval.py:84-85]() |
| Retrieval and reranking | Retrieval utilities define `BM25Retriever` and import vector query helpers; the router exposes reranker initialization. | [Retrieval and Reranking](#7.6) [backend/open_webui/retrieval/utils.py:69-75](), [backend/open_webui/routers/retrieval.py:171-186]() |

Sources: [backend/open_webui/routers/retrieval.py:31-36](), [backend/open_webui/routers/retrieval.py:64-85](), [backend/open_webui/routers/retrieval.py:148-168](), [backend/open_webui/routers/retrieval.py:171-186](), [backend/open_webui/retrieval/utils.py:69-97](), [src/lib/components/admin/Settings/Documents.svelte:134-150]()

## Configuration surfaces

The frontend retrieval API includes configuration and query-settings endpoints, plus embedding and reranking configuration functions. The Documents settings component uses these APIs and includes controls for chunking, embedding, query, and extraction settings. For the configuration details of each stage, see the relevant child pages. [src/lib/apis/retrieval/index.ts:3-19](), [src/lib/apis/retrieval/index.ts:30-33](), [src/lib/apis/retrieval/index.ts:67-95](), [src/lib/apis/retrieval/index.ts:97-158](), [src/lib/apis/retrieval/index.ts:160-239](), [src/lib/apis/retrieval/index.ts:241-300](), [src/lib/components/admin/Settings/Documents.svelte:40-75]()

Sources: [src/lib/apis/retrieval/index.ts:3-19](), [src/lib/apis/retrieval/index.ts:30-33](), [src/lib/apis/retrieval/index.ts:67-95](), [src/lib/apis/retrieval/index.ts:97-158](), [src/lib/apis/retrieval/index.ts:160-239](), [src/lib/apis/retrieval/index.ts:241-300](), [src/lib/components/admin/Settings/Documents.svelte:40-75]()

## Related system areas

Web search is represented alongside retrieval in `routers/retrieval.py`, which imports provider-specific search functions and shared web-loading utilities. For its broader request and chat integration, see [Web Search Integration](#6.5). [backend/open_webui/routers/retrieval.py:87-123](), [backend/open_webui/routers/retrieval.py:119-124]()

Sources: [backend/open_webui/routers/retrieval.py:87-124]()

## Child pages

- [Document Ingestion Pipeline](#7.1) — Upload, extraction-to-index flow, and knowledge file management.
- [Content Extraction Engines](#7.2) — Supported extraction engines and their configuration.
- [Text Splitting and Chunking](#7.3) — Chunking strategies and settings.
- [Embedding Generation](#7.4) — Embedding backends and configuration.
- [Vector Database Integration](#7.5) — Vector storage abstraction and backends.
- [Retrieval and Reranking](#7.6) — Search, ranking, and knowledge filesystem commands.

Sources: [backend/open_webui/routers/retrieval.py:31-36](), [backend/open_webui/routers/retrieval.py:64-85](), [backend/open_webui/retrieval/utils.py:69-97]()

---

