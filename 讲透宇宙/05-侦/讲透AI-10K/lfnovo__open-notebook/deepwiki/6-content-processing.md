<!-- source: DeepWiki mcp.deepwiki.com · repo lfnovo/open-notebook · page 6 Content Processing · fetched 2026-11-19 -->

# Content Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [open_notebook/domain/content_settings.py](open_notebook/domain/content_settings.py)
- [open_notebook/domain/provider_config.py](open_notebook/domain/provider_config.py)
- [open_notebook/graphs/source.py](open_notebook/graphs/source.py)
- [open_notebook/utils/chunking.py](open_notebook/utils/chunking.py)
- [open_notebook/utils/embedding.py](open_notebook/utils/embedding.py)
- [tests/test_chunking.py](tests/test_chunking.py)
- [tests/test_content_core_errors.py](tests/test_content_core_errors.py)
- [tests/test_content_core_integration.py](tests/test_content_core_integration.py)
- [tests/test_embedding.py](tests/test_embedding.py)
- [tests/test_graphs.py](tests/test_graphs.py)

</details>



## Purpose and Scope

Content Processing in Open Notebook manages the complete lifecycle of ingesting raw data, extracting structured text, chunking, embedding, running AI transformations, and enabling multi-modal search. This page serves as a high-level parent guide linking to specialized child subsystems.

For detailed technical documentation, refer to the child pages:
- For source creation, file uploads, and job queue management, see [Source Management](#6.1).
- For text splitting strategies and context assembly, see [Text Chunking & Context Building](#6.2).
- For vector generation, batching, and embedding commands, see [Vectorization & Embeddings](#6.3).
- For AI-driven insight extraction, see [Transformations & Insights](#6.4).
- For text and semantic search APIs, see [Search & Retrieval](#6.5).

---

## 1. Source Ingestion & Management

The system ingests content from three primary modalities (`link`, `upload`, `text`) [open_notebook/graphs/source.py:46-57](). Ingestion is orchestrated either synchronously within the API request lifecycle or asynchronously via background workers using `surreal_commands` [open_notebook/graphs/source.py:160-168](). Content settings like `ContentSettings` define default processing engines such as `content_core` extractors [open_notebook/domain/content_settings.py:8-15]().

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UserAction[""User Uploads File Or URL"" ]
    end
    subgraph "CodeEntitySpace"
        Router[""api/routers/sources.py"" ]
        Graph[""open_notebook/graphs/source.py:content_process"" ]
        Core[""content_core.extract_content"" ]
        ModelMgr[""open_notebook/ai/models.ModelManager"" ]
    end
    UserAction --> Router
    Router --> Graph
    Graph --> ModelMgr
    Graph --> Core
```
Sources:
- [open_notebook/graphs/source.py:160-168]()
- [open_notebook/domain/content_settings.py:8-15]()

For comprehensive details on source tracking, retries, and file handling, see [Source Management](#6.1).

---

## 2. Text Chunking & Context Building

Extracted text is split into semantic chunks prior to vectorization using content-type-aware splitters [open_notebook/utils/chunking.py:127-133](). Configuration is governed by environment variables such as `OPEN_NOTEBOOK_CHUNK_SIZE`, `OPEN_NOTEBOOK_CHUNK_OVERLAP`, and `OPEN_NOTEBOOK_MIN_CHUNK_SIZE` [open_notebook/utils/chunking.py:33-112]().

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        RawText[""Raw Extracted Document"" ]
    end
    subgraph "CodeEntitySpace"
        Detector[""open_notebook/utils/chunking.py:detect_content_type"" ]
        Splitter[""open_notebook/utils/chunking.py:chunk_text"" ]
        TokenUtils[""open_notebook/utils/token_utils.token_count"" ]
    end
    RawText --> Detector
    Detector --> Splitter
    Splitter --> TokenUtils
```
Sources:
- [open_notebook/utils/chunking.py:33-133]()
- [open_notebook/utils/token_utils.py:1-25]()

For details on chunking heuristics and context construction, see [Text Chunking & Context Building](#6.2).

---

## 3. Vectorization & Embeddings

Once text is chunked, vectors are generated in batches via `generate_embeddings()` using the active embedding model configured in `ModelManager` [open_notebook/utils/embedding.py:106-138](). Large texts or multi-chunk documents are synthesized using `mean_pool_embeddings()` [open_notebook/utils/embedding.py:50-104]().

Sources:
- [open_notebook/utils/embedding.py:50-138]()

For implementation specifics on batch limits, retry logic, and rebuild tools, see [Vectorization & Embeddings](#6.3).

---

## 4. Transformations & Insights

Post-ingestion and vectorization, the pipeline can apply declarative AI transformations via LangGraph workflows (`transform_graph`) [open_notebook/graphs/source.py:19-27](). Outputs are stored as structured insights linked to the source entity.

Sources:
- [open_notebook/graphs/source.py:19-27]()
- [tests/test_graphs.py:106-185]()

For transformation schema definitions and execution patterns, see [Transformations & Insights](#6.4).

---

## 5. Search & Retrieval

Stored chunks, insights, and notes form the basis of the retrieval system, which supports full-text SurrealDB keyword queries alongside cosine similarity vector searches.

Sources:
- [open_notebook/database/migrations/10.surrealql:5-9]()

For query construction, notebook scoping, and ranking logic, see [Search & Retrieval](#6.5).

---

