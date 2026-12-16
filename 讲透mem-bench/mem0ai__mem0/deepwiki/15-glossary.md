<!-- source: DeepWiki mcp.deepwiki.com · repo mem0ai/mem0 · page 15 Glossary · fetched 2026-11-18 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/core-concepts/how-it-works.mdx](docs/core-concepts/how-it-works.mdx)
- [docs/integrations/camel-ai.mdx](docs/integrations/camel-ai.mdx)
- [docs/llms.txt](docs/llms.txt)
- [docs/platform/overview.mdx](docs/platform/overview.mdx)
- [docs/platform/platform-vs-oss.mdx](docs/platform/platform-vs-oss.mdx)
- [docs/templates/feature_guide_template.mdx](docs/templates/feature_guide_template.mdx)
- [docs/templates/parameters_reference_template.mdx](docs/templates/parameters_reference_template.mdx)
- [docs/vibecoding.mdx](docs/vibecoding.mdx)
- [mem0/memory/main.py](mem0/memory/main.py)
- [mem0/memory/storage.py](mem0/memory/storage.py)
- [tests/memory/test_decay_usage_notice.py](tests/memory/test_decay_usage_notice.py)
- [tests/memory/test_main.py](tests/memory/test_main.py)
- [tests/test_main.py](tests/test_main.py)
- [tests/test_memory.py](tests/test_memory.py)

</details>



This wiki page provides full technical definitions, domain concepts, jargon, abbreviations, and code pointers for terms used throughout the Mem0 codebase.

## Purpose and Scope
The glossary serves as the canonical reference for developers, AI assistants, and contributors working with the Mem0 repository (`https://github.com/mem0ai/mem0`). It bridges natural language domain terminology with internal class definitions, factory functions, storage managers, and processing pipelines.

---

## Core Memory & Identity Concepts

### Memory Layer
The primary abstraction of Mem0, acting as a persistent long-term storage and retrieval system for AI agents. It bridges the gap between transient context windows and permanent user preferences.
*   **Implementation**: Managed via the `Memory` class [mem0/memory/main.py:27]() for Open Source or `MemoryClient` for the Platform [README.md:73]().

### Entity Scoping and Identity Keys
The mechanism by which memories are isolated and retrieved based on ownership. Mem0 uses a hierarchical filtering system to ensure agents only access relevant context.
*   **Key Identifiers**: `user_id`, `agent_id`, and `run_id`. These are passed via filters [mem0/memory/main.py:135-141]().
*   **Identity Stripping**: To prevent security bypasses or privilege escalation, identity keys (`_IDENTITY_KEYS`) are stripped from caller-supplied metadata during creation and updates [mem0/memory/main.py:138-162]().
*   **Validation**: IDs are coerced to strings, trimmed, and validated via `_validate_and_trim_entity_id()` to prevent identifier collision [mem0/memory/main.py:175-202]().

### Infer Mode
A processing mode (`infer=True`) where the LLM evaluates input conversation turns to dynamically extract structured facts or memory updates rather than storing raw verbatim messages [tests/memory/test_main.py:60]().

### ADD-only Extraction
The v3 extraction strategy focused on accumulating facts and resolving conflicts during retrieval rather than performing complex in-place updates or deletions during writes. Memories accumulate immutably [README.md:68]().

Sources: [mem0/memory/main.py:27](), [mem0/memory/main.py:135-202](), [README.md:68](), [tests/memory/test_main.py:60]()

---

## Retrieval & Processing Subsystems

### Hybrid Retrieval
A retrieval strategy that combines multiple scoring signals to improve accuracy. This includes semantic vector search, BM25 keyword matching, and entity graph/boosting [README.md:71]().
*   **Scoring & Fusion**: Fused using weights like `ENTITY_BOOST_WEIGHT` [mem0/memory/main.py:70]() through the `score_and_rank` function [mem0/memory/main.py:73]().

### BM25 (Best Matching 25)
A ranking function used to estimate the relevance of documents to a search query based on term frequency.
*   **Preprocessing**: Queries are lemmatized via `lemmatize_for_bm25` [mem0/memory/main.py:68]() before being sent to the vector store's keyword search interface.
*   **Normalization**: Managed via `get_bm25_params` and `normalize_bm25` [mem0/memory/main.py:71-72]().

### Entity Store and Collection
A dedicated vector collection (e.g., `{collection}_entities`) used to store extracted named entities and establish relationship chains for boosted entity-based retrieval [tests/test_memory.py:10](), [tests/test_memory.py:42-47]().

### Memory Decay and Temporal Reasoning
Time-aware retrieval mechanisms that score dated memories based on temporal relevance for queries concerning current state, past events, or upcoming plans [README.md:72](). Supports expiration via `expiration_date` payload fields [tests/test_main.py:75]().

Sources: [README.md:71-72](), [mem0/memory/main.py:68-74](), [tests/test_memory.py:10-47]()

---

## Architecture & Component Jargon

### Factory Pattern
Mem0 uses factory classes to dynamically instantiate providers (LLMs, Embedders, Vector Stores, Rerankers) based on configuration, avoiding hard-coded dependencies [mem0/memory/main.py:62-67]().
*   **LlmFactory**: Creates LLM providers [mem0/memory/main.py:64]().
*   **EmbedderFactory**: Creates embedding models [mem0/memory/main.py:63]().
*   **VectorStoreFactory**: Instantiates database backends [mem0/memory/main.py:66]().
*   **RerankerFactory**: Instantiates cross-encoder or API rerankers [mem0/memory/main.py:65]().

### Notices System
An internal diagnostic module (`mem0/memory/notices.py`) that evaluates scale thresholds, slow queries, and feature usage (such as decay or temporal filtering) to emit operational notices or warnings [mem0/memory/main.py:28-50]().

### Dream Consolidation
A platform-level background optimization and consolidation process that compresses, deduplicates, and structures long-term memory banks across sessions [README.md:73]().

Sources: [mem0/memory/main.py:28-67](), [README.md:73]()

---

## System Data Flow

### Input Processing Flow (Natural Language to Code Entity Space)

Title: "Input Processing Flow"
```mermaid
graph TD
    User[""UserText: I prefer dark mode""] -->|Memory.add| M[""Memory: mem0.memory.main.Memory""]
    M -->|parse_messages| Utils[""mem0.memory.utils""]
    M -->|extract_entities| EE[""mem0.utils.entity_extraction.extract_entities""]
    M -->|_add_to_vector_store| VS[""VectorStoreBase: mem0.vector_stores.base.VectorStoreBase""]
    VS -->|insert| Qdrant[""Qdrant: mem0.vector_stores.qdrant.Qdrant""]
    M -->|add_history| SQL[""SQLiteManager: mem0.memory.storage.SQLiteManager""]
```
Sources: [mem0/memory/main.py:27-75](), [mem0/memory/storage.py:11]()

### Retrieval Pipeline (Search Query to Code Entity Space)

Title: "Retrieval Pipeline"
```mermaid
graph LR
    Query[""SearchQuery: What are my settings?""] --> SF[""Memory.search""]
    SF --> EF[""EmbedderFactory.create""]
    SF --> VSF[""VectorStoreFactory.create""]
    VSF --> Search[""VectorStoreBase.search""]
    Search --> BM[""normalize_bm25: mem0.utils.scoring.normalize_bm25""]
    BM --> SR[""score_and_rank: mem0.utils.scoring.score_and_rank""]
    SR --> Final[""List[Dict]: Final Scored Memories""]
```
Sources: [mem0/memory/main.py:62-74]()

---

## Abbreviations & Terms

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **OSS** | Open Source Software version (self-hosted). | [mem0/memory/main.py:27]() |
| **Platform** | The hosted Mem0 service (managed). | [README.md:73]() |
| **MCP** | Model Context Protocol; used for AI agent tool and hook integrations. | [docs/llms.txt:29]() |
| **LLM** | Large Language Model; the reasoning engine for extraction and generation. | [mem0/memory/main.py:64]() |
| **Embedder** | Model that converts text chunks into numerical vectors. | [mem0/memory/main.py:63]() |
| **Vector Store** | Database optimized for high-dimensional vector similarity indexing. | [mem0/memory/main.py:66]() |
| **Telemetry** | Anonymous usage tracking system. | [mem0/memory/telemetry.py:53]() |

Sources: [mem0/memory/main.py:27](), [mem0/memory/telemetry.py:53](), [docs/llms.txt:29]()

---

## Deployment Models

### Self-Hosted (OSS)
Developers run the `mem0ai` package locally or via Docker Compose. It requires manual configuration of LLMs and storage backends.
*   **Key Classes**: `Memory` [mem0/memory/main.py:27](), `SQLiteManager` [mem0/memory/storage.py:11]().
*   **Storage**: Typically uses local vector backends like Qdrant, Chroma, or local SQLite instances [mem0/memory/setup.py:51-52]().

### Platform (Cloud)
A zero-ops hosted version accessible via API keys that handles server-side extraction scaling, analytics, webhooks, and dream consolidation.
*   **Key Classes**: `Memory` abstraction for managed cloud workflows.
*   **Authentication**: Uses API authorization headers managed by the client SDKs.

Sources: [mem0/memory/main.py:27](), [mem0/memory/storage.py:11](), [mem0/memory/setup.py:51-52]()