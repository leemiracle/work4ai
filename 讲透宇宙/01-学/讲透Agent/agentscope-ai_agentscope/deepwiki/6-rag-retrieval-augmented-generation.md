<!-- source: DeepWiki mcp.deepwiki.com · repo agentscope-ai/agentscope · page 6 RAG (Retrieval-Augmented Generation) · fetched 2026-11-13 -->

# RAG (Retrieval-Augmented Generation)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/rag/README.md](examples/rag/README.md)
- [pyproject.toml](pyproject.toml)
- [src/agentscope/rag/__init__.py](src/agentscope/rag/__init__.py)
- [src/agentscope/rag/_vdb/__init__.py](src/agentscope/rag/_vdb/__init__.py)

</details>



The RAG subsystem in AgentScope provides a modular framework for enhancing agent reasoning with external data. It abstracts the complexities of document processing, vector storage, and retrieval into a unified interface centered around the `KnowledgeBase` class [src/agentscope/rag/__init__.py:28-28]().

The system bridges the gap between unstructured documents (PDFs, Word, Excel, etc.) and the structured vector space required by Large Language Models (LLMs). It integrates with the AgentScope SDK via a middleware layer (`RAGMiddleware`) that allows agents to either automatically receive relevant context (`static` mode) or actively search for information using tools (`agentic` mode) [src/agentscope/middleware/_rag.py:10-22](), [examples/rag/README.md:8-8]().

### RAG System Architecture

The following diagram illustrates the relationship between natural language concepts and their corresponding code entities within the RAG subsystem, bridging the natural language domain to the underlying codebase implementation.

**RAG System Map: Natural Language to Code Space**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        DOCS["UnstructuredDocuments"]
        QUERY["UserQueries"]
        ANS["EnhancedAgentResponse"]
    end

    subgraph "CodeEntitySpace"
        KB["KnowledgeBase (src/agentscope/rag/_knowledge.py)"]
        PIPE["ParserBase & ApproxTokenChunker (src/agentscope/rag/)"]
        VDB["VectorStoreBase (src/agentscope/rag/_vdb/)"]
        MID["RAGMiddleware (src/agentscope/middleware/_rag.py)"]
    end

    DOCS --> PIPE
    PIPE -- "Chunk" --> KB
    KB -- "insert()" --> VDB
    QUERY --> MID
    MID -- "search_knowledge" --> KB
    KB -- "search()" --> VDB
    VDB -- "VectorSearchResult" --> KB
    KB -- "Msg HintBlock" --> ANS
```
Sources: [src/agentscope/rag/__init__.py:1-51](), [src/agentscope/middleware/_rag.py:10-22](), [examples/rag/README.md:1-10]()

---

### Core Components

The RAG subsystem is built on four primary pillars:

| Component | Code Entity | Responsibility |
|:---|:---|:---|
| **Knowledge Base** | `KnowledgeBase` | Orchestrates the pipeline and vector store; provides the main `search` and `insert` API [src/agentscope/rag/__init__.py:28-28](). |
| **Document Pipeline** | `ParserBase`, `ApproxTokenChunker` | Transforms raw files into discrete, embeddable `Chunk` objects [src/agentscope/rag/__init__.py:4-16](). |
| **Vector Store** | `VectorStoreBase` | Handles persistence and similarity search across backends like Qdrant, Milvus, MongoDB, and Elasticsearch [src/agentscope/rag/__init__.py:18-27](). |
| **Middleware** | `RAGMiddleware` | Integrates retrieval into the Agent's ReAct loop, supporting both `static` (auto-injection) and `agentic` (tool-driven) modes [src/agentscope/middleware/_rag.py:10-22](), [examples/rag/README.md:8-8](). |

Sources: [src/agentscope/rag/__init__.py:4-51](), [src/agentscope/middleware/_rag.py:10-22](), [examples/rag/README.md:1-10]()

---

## 6.1 RAG Pipeline: Parsing, Chunking & Indexing

The RAG process begins with the document pipeline, which ingests raw data and prepares it for vector storage. This involves parsing files via specialized parsers (`ParserBase`, `PDFParser`, `TextParser`, etc.) and splitting them into manageable segments using chunkers like `ApproxTokenChunker` [src/agentscope/rag/__init__.py:4-16]().

**Pipeline Architecture: Natural Language to Code Entity Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_FILE["RawDocumentFiles"]
        NL_QUERY["UserQueryAndContext"]
    end

    subgraph "CodeEntitySpace"
        PARSER["ParserBase (PDFParser, TextParser, etc.)"]
        CHUNKER["ApproxTokenChunker"]
        EMBED["EmbeddingBase"]
        VDB["VectorStoreBase (QdrantStore, MongoDBStore, etc.)"]
    end

    NL_FILE --> PARSER
    PARSER -- "Section" --> CHUNKER
    CHUNKER -- "Chunk" --> EMBED
    EMBED -- "VectorRecord" --> VDB
    NL_QUERY --> EMBED
```
Sources: [src/agentscope/rag/__init__.py:4-27](), [src/agentscope/rag/_vdb/__init__.py:4-14]()

For details on parser implementations, token chunking strategies, `VectorRecord`/`Chunk` models, and background indexing workers, see **[RAG Pipeline: Parsing, Chunking & Indexing](#6.1)**.

---

## 6.2 Vector Store Backends

AgentScope supports multiple vector database (VDB) backends through the `VectorStoreBase` interface [src/agentscope/rag/__init__.py:22-22](). This allows developers to switch between local development setups and production-grade distributed databases with minimal code changes. Supported implementations include Qdrant, Milvus Lite, MongoDB, and Elasticsearch [src/agentscope/rag/__init__.py:18-27](), [examples/rag/README.md:16-192]().

For details on collection lifecycles, insert/search/delete operations, metadata filtering, and backend configurations, see **[Vector Store Backends](#6.2)**.

Sources: [src/agentscope/rag/__init__.py:18-27](), [src/agentscope/rag/_vdb/__init__.py:10-14](), [examples/rag/README.md:16-192]()

---

## 6.3 Long-term Memory

Beyond static document retrieval, AgentScope utilizes RAG principles to provide agents with long-term memory capabilities. This allows agents to persist information across different sessions, manage user preferences, and recall historical interactions [pyproject.toml:146-159]().

Primary integrations include:
*   **ReMe Middleware**: Integration with `reme-ai` for memory management [pyproject.toml:155-155]().
*   **Mem0 Middleware**: Integration with `mem0ai` for structured memory extraction and retrieval [pyproject.toml:153-153]().
*   **Agentic Memory**: Filesystem-backed Markdown memory for local agent persistence.

For details on how to configure these memory backends and their integration into agent middleware pipelines, see **[Long-term Memory](#6.3)**.

Sources: [examples/rag/README.md:1-10](), [pyproject.toml:144-159]()

---

## Installation & Examples

The RAG subsystem requires additional dependencies based on the desired parsers and vector stores, managed via optional extras [pyproject.toml:137-159](), [examples/rag/README.md:12-20]().

```bash
# Basic RAG (parsers and default Qdrant)
uv pip install "agentscope[rag]"

# With specific VDB backends
uv pip install "agentscope[vdb-milvus]"
uv pip install "agentscope[vdb-mongodb]"
uv pip install "agentscope[vdb-elasticsearch]"
```

Library-mode walk-throughs of `agentscope.rag` are available under `examples/rag/`, showing manual component wiring (`index_and_search.py`) and agent integration (`integrate_with_agent.py`) [examples/rag/README.md:1-10]().

Sources: [pyproject.toml:137-159](), [examples/rag/README.md:1-195]()

---

