<!-- source: DeepWiki mcp.deepwiki.com · repo NevaMind-AI/memU · page 11 Glossary · fetched 2026-11-13 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/memu/app/__init__.py](src/memu/app/__init__.py)
- [src/memu/app/memorize.py](src/memu/app/memorize.py)
- [src/memu/app/retrieve.py](src/memu/app/retrieve.py)
- [src/memu/app/service.py](src/memu/app/service.py)
- [src/memu/app/settings.py](src/memu/app/settings.py)
- [src/memu/database/inmemory/__init__.py](src/memu/database/inmemory/__init__.py)
- [src/memu/database/inmemory/repositories/memory_item_repo.py](src/memu/database/inmemory/repositories/memory_item_repo.py)
- [src/memu/database/models.py](src/memu/database/models.py)
- [src/memu/database/postgres/__init__.py](src/memu/database/postgres/__init__.py)
- [src/memu/database/postgres/repositories/memory_item_repo.py](src/memu/database/postgres/repositories/memory_item_repo.py)
- [src/memu/database/repositories/memory_item.py](src/memu/database/repositories/memory_item.py)
- [src/memu/database/sqlite/repositories/memory_item_repo.py](src/memu/database/sqlite/repositories/memory_item_repo.py)
- [src/memu/llm/openai_sdk.py](src/memu/llm/openai_sdk.py)
- [src/memu/llm/wrapper.py](src/memu/llm/wrapper.py)
- [src/memu/prompts/memory_type/__init__.py](src/memu/prompts/memory_type/__init__.py)
- [src/memu/prompts/memory_type/tool.py](src/memu/prompts/memory_type/tool.py)
- [src/memu/utils/tool.py](src/memu/utils/tool.py)
- [src/memu/workflow/__init__.py](src/memu/workflow/__init__.py)
- [src/memu/workflow/interceptor.py](src/memu/workflow/interceptor.py)
- [src/memu/workflow/runner.py](src/memu/workflow/runner.py)
- [src/memu/workflow/step.py](src/memu/workflow/step.py)
- [tests/test_inmemory.py](tests/test_inmemory.py)
- [tests/test_tool_memory.py](tests/test_tool_memory.py)
- [uv.lock](uv.lock)

</details>



This glossary defines codebase-specific terms, jargon, and abbreviations used throughout the memU framework. It serves as a technical reference for onboarding engineers to understand the implementation details and data flow of the system.

## Core Memory Entities

### Resource
The raw input unit of the memory system. A `Resource` represents an external data source (conversation log, document, image, or video) that has been ingested into the system.
*   **Implementation**: Defined as a Pydantic model in [src/memu/database/models.py:68-74]().
*   **Data Flow**: Ingested during the `ingest_resource` step of the memorize pipeline [src/memu/app/memorize.py:99-106](). It includes a `local_path` where the file is stored and an optional `embedding` for semantic search.

### MemoryItem
The fundamental unit of extracted "fact" or "insight". Unlike a Resource, which is raw data, a `MemoryItem` is a structured summary of a specific piece of information.
*   **Implementation**: Defined in [src/memu/database/models.py:76-82]().
*   **Salience**: Items can track their own importance via `reinforcement_count` and `last_reinforced_at` stored in the `extra` field [src/memu/database/models.py:84-87]().
*   **Types**: Items are categorized by `MemoryType` (profile, event, knowledge, behavior, skill, tool) [src/memu/database/models.py:12-12]().

### MemoryCategory
A high-level organizational unit (similar to a folder in a file system) that groups related `MemoryItems`.
*   **Implementation**: Defined in [src/memu/database/models.py:96-101]().
*   **Dynamic Summary**: Categories maintain a `summary` that is periodically updated by the LLM to reflect the collective knowledge of its associated items [src/memu/app/memorize.py:149-156]().

### CategoryItem
A join table/relation entity that links a `MemoryItem` to a `MemoryCategory`.
*   **Implementation**: Defined in [src/memu/database/models.py:103-106]().

---

## Architectural Concepts

### Memory as File System
An abstraction where the memory hierarchy is treated like a directory structure to improve developer intuition.
*   **Categories** $\approx$ Folders
*   **MemoryItems** $\approx$ Files
*   **Resources** $\approx$ Mount points
*   **Cross-references** $\approx$ Symlinks (implemented via `ref_id` in the `extra` field) [src/memu/database/models.py:89-89]().

### Scoped Models
A pattern used to inject user-specific fields (like `user_id` or `org_id`) into core memory entities without hardcoding them into the base classes.
*   **Mechanism**: The `merge_scope_model` function dynamically creates new classes at runtime that inherit from both a `UserConfig` model and a `BaseRecord` [src/memu/database/models.py:108-121]().
*   **Usage**: Initialized in `MemoryService` via `build_scoped_models` [src/memu/app/service.py:77-80]().

### Salience-Aware Ranking
A retrieval strategy that ranks memories based on a combination of semantic similarity, frequency of reinforcement, and temporal recency.
*   **Formula**: Implemented in `cosine_topk_salience` [src/memu/database/inmemory/repositories/memory_item_repo.py:180-192]().
*   **Configuration**: Controlled by `RetrieveItemConfig` with `ranking="salience"` [src/memu/app/settings.py:160-163]().

---

## Pipeline & Execution

### WorkflowStep
A discrete unit of work within a memory pipeline. Each step defines its requirements, what it produces, and the capabilities it needs (e.g., `llm`, `vector`, `io`).
*   **Implementation**: [src/memu/workflow/step.py]().
*   **Registration**: Steps are assembled into pipelines within `MemorizeMixin` [src/memu/app/memorize.py:97-166]() and `RetrieveMixin` [src/memu/app/retrieve.py:106-194]().

### LLM Interceptor
A middleware-like system that allows developers to hook into LLM calls (before, after, or on error) for logging, cost tracking, or data modification.
*   **Registry**: `LLMInterceptorRegistry` manages these hooks [src/memu/llm/wrapper.py:128-135]().
*   **Context**: Each call provides an `LLMCallContext` containing metadata like `operation` and `step_id` [src/memu/llm/wrapper.py:18-26]().

---

## System Mapping Diagrams

### Memory Processing Data Flow
This diagram maps the natural language "Memorize" process to the internal code entities and steps.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["'User said they like coffee'"]
    end

    subgraph "Code Entity Space (MemoryService)"
        MS["MemoryService.memorize()"]
        Ingest["_memorize_ingest_resource"]
        Extract["_memorize_extract_items"]
        Persist["_memorize_persist_and_index"]
    end

    subgraph "Storage Layer (Models)"
        Res["Resource Model"]
        Item["MemoryItem Model"]
        Cat["MemoryCategory Model"]
    end

    Input --> MS
    MS --> Ingest
    Ingest --> Res
    MS --> Extract
    Extract --> Item
    MS --> Persist
    Persist --> Cat
    Item -.->|linked by CategoryItem| Cat
```
**Sources**: [src/memu/app/service.py:49-50](), [src/memu/app/memorize.py:65-95](), [src/memu/database/models.py:68-106]()

### Retrieval Logic Mapping
This diagram shows how a user query is transformed through the RAG pipeline into retrieved code entities.

```mermaid
graph LR
    subgraph "Query Space"
        Q["User Query"]
        RQ["Rewritten Query"]
    end

    subgraph "Retrieval Pipeline (RetrieveMixin)"
        RI["_rag_route_intention"]
        RC["_rag_route_category"]
        RIH["_rag_recall_items"]
    end

    subgraph "Database Space (Repositories)"
        VSC["vector_search_categories"]
        VSI["vector_search_items"]
    end

    Q --> RI
    RI --> RQ
    RQ --> RC
    RC --> VSC
    VSC --> RIH
    RIH --> VSI
    VSI --> Result["List[MemoryItem]"]
```
**Sources**: [src/memu/app/retrieve.py:42-86](), [src/memu/app/retrieve.py:106-163](), [src/memu/database/repositories/memory_item.py:50-52]()

---

## Abbreviations & Jargon

| Term | Full Name | Definition | Code Pointer |
| :--- | :--- | :--- | :--- |
| **RAG** | Retrieval-Augmented Generation | The standard fast retrieval method using vector search. | [src/memu/app/retrieve.py:106]() |
| **VLM** | Vision Language Model | LLM backend capable of processing image/video resources. | [src/memu/app/settings.py:98]() |
| **STT** | Speech-to-Text | Component used for audio resource ingestion. | [src/memu/app/settings.py:99]() |
| **Salience** | Salience | A score combining semantic similarity, frequency, and recency. | [src/memu/database/inmemory/vector.py]() |
| **Dedupe** | Deduplication | Process of merging similar facts into a single reinforced item. | [src/memu/app/memorize.py:131-138]() |
| **Content Hash** | Content Hash | A 16-char hex string used to identify unique memory content. | [src/memu/database/models.py:15-32]() |

**Sources**: [src/memu/app/settings.py:92-100](), [src/memu/database/models.py:15-32](), [src/memu/app/retrieve.py:106-163]()