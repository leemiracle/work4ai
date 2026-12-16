<!-- source: DeepWiki mcp.deepwiki.com · repo EverMind-AI/EverOS · page 10 Knowledge Base · fetched 2026-11-13 -->

# Knowledge Base

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/rules/module-docstring.md](.claude/rules/module-docstring.md)
- [QUICKSTART.md](QUICKSTART.md)
- [docs/how-memory-works.md](docs/how-memory-works.md)
- [docs/knowledge.md](docs/knowledge.md)
- [docs/reflection.md](docs/reflection.md)

</details>



The Knowledge Base subsystem, introduced in **EverOS 1.1.0**, transforms unstructured files (PDF, HTML, DOCX, Markdown) into a structured, searchable topic library [docs/knowledge.md:1-6](). Unlike the ephemeral nature of conversation buffers, the Knowledge Base provides a durable repository for reference material, organized into a strict three-tier hierarchy and indexed via a hybrid search pipeline [docs/knowledge.md:29-37]().

## Overview

The subsystem is exposed via the `/api/v2/knowledge/*` endpoint group (with `/api/v1` retained as a legacy alias) [QUICKSTART.md:147-148](). It leverages the `everalgo-knowledge` algorithm package for LLM-based topic extraction and the `everalgo-parser` extra for multimodal document ingestion [docs/knowledge.md:4-6]().

### Three-Tier Hierarchy
Knowledge is organized into three levels of granularity, mapping Natural Language concepts to Code Entities [docs/knowledge.md:29-37]():

1.  **L0: Category** — High-level taxonomy buckets (e.g., "Technology", "Finance") defined in the `.taxonomy.md` file [docs/knowledge.md:34-34]().
2.  **L1: Document** — The unit of upload; one file corresponds to one document directory containing an `index.md` [docs/knowledge.md:35-35]().
3.  **L2: Topic** — LLM-extracted sections of a document, represented as individual `.md` files with their own content and summaries [docs/knowledge.md:36-36]().

### System Entity Mapping
The following diagram bridges the conceptual knowledge hierarchy with the underlying code identifiers and storage artifacts.

**Knowledge Entity to Code Space Mapping**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL_Cat["Category (e.g. Science)"]
        NL_Doc["Document (e.g. Research Paper)"]
        NL_Top["Topic (e.g. Methodology)"]
    end

    subgraph "Code_Entity_Space"
        CE_Tax[".taxonomy.md"]
        CE_Doc["POST /api/v2/knowledge/documents"]
        CE_Top["GET /api/v2/knowledge/topics/{id}"]
        
        NL_Cat -.-> CE_Tax
        NL_Doc -.-> CE_Doc
        NL_Top -.-> CE_Top
    end

    subgraph "Persistence_Layer"
        P_Dir["~/.everos/<app>/<project>/knowledge/<Category>/"]
        P_Idx["<Document_ID>/index.md (L1 Metadata)"]
        P_File["<Document_ID>/<Topic_N>.md (L2 Content)"]
        P_Lance["lancedb/<app>_<project>_knowledge_topic.lance"]

        CE_Tax --> P_Dir
        CE_Doc --> P_Idx
        CE_Top --> P_File
        CE_Top --> P_Lance
    end
```
Sources: [docs/knowledge.md:29-37](), [docs/knowledge.md:48-71](), [docs/how-memory-works.md:72-82](), [docs/knowledge.md:40-46](), [docs/knowledge.md:55-57]()

---

## Document Management

EverOS supports a full CRUD lifecycle for knowledge documents. When a document is uploaded via `POST /api/v2/knowledge/documents` [docs/knowledge.md:15-20](), the system performs the following:
*   **Validation**: Filenames are validated for NUL bytes and length (>255 bytes fail fast with 400); uploads are limited by `max_upload_bytes` (default 50 MiB) [docs/knowledge.md:225-230]().
*   **Path Hardening**: The system uses a shared `sanitize_dirname` helper to prevent path-traversal attacks (CWE-22) and handles NFC normalization for decomposed characters [docs/how-memory-works.md:97-101]().
*   **Parsing**: Uses the `everalgo-parser` multimodal layer to convert binaries (PDF, DOCX, HTML) to text [docs/multimodal.md:31-48](). Note that HTML is cleaned for LLM extraction via `clean_html_for_llm`.
*   **Extraction**: Invokes the extraction pipeline to generate a document summary and segment the content into a tree of topics [docs/knowledge.md:4-6]().
*   **Preservation**: Stores the original file in an `_original/` subdirectory within the document's path [docs/knowledge.md:63-64]().

For details on the extraction pipeline and lifecycle operations, see [Knowledge Document Management](#10.1).

---

## Storage and Retrieval

The Knowledge Base follows the EverOS "Markdown as Source of Truth" philosophy. While Markdown files store the content, SQLite and LanceDB provide the performance layer for management and search [docs/knowledge.md:76-86]().

### Hybrid Search Pipeline
The search engine utilizes a sophisticated pipeline to ensure high-precision retrieval:
1.  **Recall**: Dual-column BM25 and Vector ANN search on the `knowledge_topic` table via the `KnowledgeTopicRecaller` [docs/knowledge.md:83-83]().
2.  **Fusion**: Reciprocal Rank Fusion (RRF) combines results [docs/knowledge.md:25-27]().
3.  **Boost**: Category-based scoring adjustments to prioritize relevant taxonomy buckets.
4.  **Rerank**: Cross-encoder reranking of top candidates via the configured `RerankProvider` [docs/knowledge.md:25-27]().

**Search Execution Flow**
```mermaid
graph LR
    Req["POST /api/v2/knowledge/search"] --> KS["knowledge.search_knowledge()"]
    KS --> KTR["KnowledgeTopicRecaller"]
    
    subgraph "Recall_Phase"
        BM25["LanceDB FTS (BM25)"]
        Vec["LanceDB Vector ANN"]
        KTR --> BM25
        KTR --> Vec
    end
    
    BM25 --> RRF["Reciprocal Rank Fusion"]
    Vec --> RRF
    
    RRF --> Boost["Category Boost Logic"]
    Boost --> Rerank["RerankProvider"]
    Rerank --> Resp["Final Ranked Topics"]
```
Sources: [docs/knowledge.md:23-27](), [docs/knowledge.md:73-86](), [docs/knowledge.md:23-27](), [docs/knowledge.md:23-27]()

### Degradation Guidance
The system adheres to a tiered capability model. If embedding or reranking providers are unavailable, the system reports `available=False` rather than aborting. Search requests requiring missing capabilities will return a `422 CAPABILITY_UNAVAILABLE` error with guidance on using `method=keyword` [QUICKSTART.md:126-135]().

For details on the directory structure and search implementation, see [Knowledge Storage Layout and Search](#10.2).

---

## Configuration

Knowledge Base behavior is tuned via the `[knowledge]` section in `everos.toml` or environment variables.

| Setting | Default | Description |
| :--- | :--- | :--- |
| `max_upload_bytes` | 50 MiB | Maximum allowed size for document uploads. |
| `search.recall_n` | 200 | Size of the initial candidate pool from LanceDB. |
| `search.rerank_n` | 50 | Number of candidates passed to the reranker. |
| `search.top_k_cap` | 100 | Maximum results returned to the user. |

Sources: [docs/knowledge.md:198-200]()

---

