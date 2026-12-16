<!-- source: DeepWiki mcp.deepwiki.com · repo topoteretes/cognee · page 1 Introduction to Cognee · fetched 2026-11-19 -->

# Introduction to Cognee

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.env.template](.env.template)
- [.gitguardian.yml](.gitguardian.yml)
- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/docs/release.md](.github/docs/release.md)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [README_ko.md](README_ko.md)
- [assets/cognee_benefits.png](assets/cognee_benefits.png)
- [assets/community/README.pt.md](assets/community/README.pt.md)
- [assets/community/README.ru.md](assets/community/README.ru.md)
- [assets/community/README.zh.md](assets/community/README.zh.md)
- [cognee-starter-kit/.env.template](cognee-starter-kit/.env.template)
- [cognee/api/v1/recall/query_router.py](cognee/api/v1/recall/query_router.py)
- [cognee/api/v1/recall/recall.py](cognee/api/v1/recall/recall.py)
- [cognee/tasks/summarization/README.md](cognee/tasks/summarization/README.md)
- [cognee/tasks/web_scraper/README.md](cognee/tasks/web_scraper/README.md)
- [cognee/tests/test_remember_session_dataset_creation.py](cognee/tests/test_remember_session_dataset_creation.py)
- [cognee/tests/unit/api/recall/test_recall_search_type_default.py](cognee/tests/unit/api/recall/test_recall_search_type_default.py)
- [cognee/tests/unit/api/v1/recall/test_query_router.py](cognee/tests/unit/api/v1/recall/test_query_router.py)
- [cognee/tests/unit/api/v1/session/test_session_memory_flows.py](cognee/tests/unit/api/v1/session/test_session_memory_flows.py)
- [deployment/setup_ubuntu_instance.sh](deployment/setup_ubuntu_instance.sh)
- [docs/recall-vs-search.md](docs/recall-vs-search.md)
- [examples/README.md](examples/README.md)
- [examples/guides/resolve_conflicts.py](examples/guides/resolve_conflicts.py)

</details>



Cognee is an open-source AI memory platform that provides persistent long-term memory for AI agents, functioning as a semantic layer between raw data and LLM context enrichment [README.md:8](). By transforming unstructured information into structured, queryable knowledge graphs, Cognee replaces traditional RAG (Retrieval-Augmented Generation) with an ECL (Extract, Cognify, Load) pipeline, enabling agents to recall past decisions, maintain context across sessions, and reason effectively over domain-specific data [README.md:42](), [CLAUDE.md:7]().

**Core Value Proposition:**
- **Knowledge Infrastructure**: Unified data ingestion, multi-strategy vector/graph search, and cognitive ontology grounding [README.md:66]().
- **Persistent Memory API**: High-level memory operations (`remember`, `recall`, `improve`, `forget`) backed by the ECL pipeline [CLAUDE.md:135-141]().
- **Multi-Interface Support**: Accessible via Python SDK, CLI, REST API (FastAPI), and Model Context Protocol (MCP) servers [AGENTS.md:21-30]().

For installation and environment setup, see [Installation & Setup](#1.1). For hands-on code examples, see [Quick Start Guide](#1.2). For architecture details, see [System Architecture Overview](#1.3).

Sources: [README.md:8-42](), [CLAUDE.md:7-8](), [AGENTS.md:21-30]()

---

## Core Memory Operations and the ECL Pipeline

Cognee centers its data processing on the **ECL (Extract, Cognify, Load)** pipeline concept, exposing a streamlined memory API at the package root (`cognee/__init__.py`) [CLAUDE.md:7](). 

The following diagram bridges high-level memory operations in natural language space to their underlying code entity spaces:

```mermaid
graph LR
    NL_REMEMBER[""User Natural Language: Remember user preferences""] --> CODE_REMEMBER[""cognee.remember()<br/>cognee/api/v1/remember""]
    NL_RECALL[""User Natural Language: What are user preferences?""] --> CODE_RECALL[""cognee.recall()<br/>cognee/api/v1/recall""]
    NL_IMPROVE[""User Natural Language: Improve graph with session feedback""] --> CODE_IMPROVE[""cognee.improve()<br/>cognee/api/v1/improve""]
    NL_FORGET[""User Natural Language: Forget dataset""] --> CODE_FORGET[""cognee.forget()<br/>cognee/api/v1/delete""]
    
    CODE_REMEMBER --> PIPELINE[""ECL Pipeline<br/>cognee.modules.pipelines""]
    CODE_RECALL --> RETRIEVAL[""Multi-Strategy Search<br/>cognee.api.v1.search""]
    CODE_IMPROVE --> MEMIFY[""Graph Enrichment<br/>cognee.modules.improve""]
    CODE_FORGET --> DELETION[""Storage Cleanup<br/>cognee.api.v1.delete""]
```
**Diagram: Natural Language Memory Commands to Code Entities**
Sources: [CLAUDE.md:135-141](), [AGENTS.md:21-27]()

The following diagram bridges low-level data processing operations from natural language requests to their underlying engine tasks:

```mermaid
graph LR
    NL_ADD[""User Natural Language: Ingest project documentation""] --> CODE_ADD[""cognee.add()<br/>cognee/api/v1/add""]
    NL_COGIFY[""User Natural Language: Extract knowledge graph""] --> CODE_COGIFY[""cognee.cognify()<br/>cognee/api/v1/cognify""]
    NL_SEARCH[""User Natural Language: Search knowledge graph""] --> CODE_SEARCH[""cognee.search()<br/>cognee/api/v1/search""]
    
    CODE_ADD --> INGEST_TASK[""Data Loader<br/>cognee.tasks.ingestion""]
    CODE_COGIFY --> EXTRACT_TASK[""Entity Extraction<br/>cognee.tasks.graph""]
    CODE_SEARCH --> RETRIEVER[""Retrieval Engine<br/>cognee.modules.search""]
```
**Diagram: Natural Language Ingestion and Search to Low-Level Pipeline Tasks**
Sources: [CLAUDE.md:124-128](), [AGENTS.md:21-27]()

### Primary Memory API
- **`remember()`**: Stores data permanently in the knowledge graph via `add()`, `cognify()`, and `improve()`, or writes to fast session caches if a `session_id` is supplied [CLAUDE.md:139]().
- **`recall()`**: Queries memory with auto-routing to select optimal retrieval strategies [docs/recall-vs-search.md:10-15]().
- **`improve()`**: Refines and enriches knowledge graphs using feedback weights and session distillations [CLAUDE.md:140]().
- **`forget()`**: Removes data and datasets from managed relational, vector, and graph storage [CLAUDE.md:141]().

Sources: [CLAUDE.md:135-141](), [docs/recall-vs-search.md:10-27]()

---

## System Architecture Overview

Cognee's architecture is organized into distinct layers: an Interface Layer supporting multiple entry points, an Application Layer managing the ECL pipelines and engines, and a Storage Layer utilizing a triple-database design (relational, vector, graph) [AGENTS.md:21-27]().

```mermaid
graph TB
    subgraph InterfaceLayer[""Interface Layer""]
        SDK[""Python SDK: cognee.__init__""]
        CLI[""CLI Interface: cognee-cli""]
        REST[""REST Server: cognee.api.client""]
    end
    
    subgraph ApplicationLayer[""Application Layer""]
        Pipeline[""Pipeline System: cognee.modules.pipelines""]
    end
    
    subgraph StorageLayer[""Storage Layer""]
        RelDB[""Relational DB: SQLAlchemyAdapter""]
        VecDB[""Vector DB: VectorDBInterface""]
        GraphDB[""Graph DB: GraphDBInterface""]
        
        SQLite[""SQLite / PostgreSQL""]
        Lance[""LanceDB / PGVector""]
        Ladybug[""Ladybug / Kuzu / Neo4j""]
    end
    
    subgraph AIServices[""AI Services Layer""]
        LLM[""LLM Gateway: litellm""]
        Embed[""Embedding Engine: EmbeddingEngine""]
    end
    
    SDK --> Pipeline
    CLI --> Pipeline
    REST --> Pipeline
    
    Pipeline --> RelDB
    Pipeline --> VecDB
    Pipeline --> GraphDB
    
    RelDB --> SQLite
    VecDB --> Lance
    GraphDB --> Ladybug
    
    Pipeline --> LLM
    Pipeline --> Embed
```
**Diagram: Architecture Mapping from System Components to Code Modules**
Sources: [.env.template:43-52](), [AGENTS.md:21-27]()

### High-Level Architectural Sub-Topics
- **Installation & Setup**: Covers package installation (`uv pip install cognee` or `pip install cognee`), database extras (`postgres`, `neo4j`, `ollama`), and environment configuration. For details, see [Installation & Setup](#1.1).
- **Quick Start Guide**: Provides concrete examples walking through `remember()`, `recall()`, `improve()`, and `forget()`, alongside low-level `add()`, `cognify()`, and `search()` workflows. For details, see [Quick Start Guide](#1.2).
- **System Architecture Overview**: Details the triple-database design (relational metadata, vector embeddings, graph topologies), adapters, and background task execution. For details, see [System Architecture Overview](#1.3).

Sources: [README.md:80-136](), [CLAUDE.md:27-72](), [AGENTS.md:21-37]()

---

