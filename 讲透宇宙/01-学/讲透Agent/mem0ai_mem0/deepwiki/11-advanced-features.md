<!-- source: DeepWiki mcp.deepwiki.com · repo mem0ai/mem0 · page 11 Advanced Features · fetched 2026-11-13 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mem0/configs/base.py](mem0/configs/base.py)
- [mem0/configs/prompts.py](mem0/configs/prompts.py)
- [mem0/configs/vector_stores/azure_ai_search.py](mem0/configs/vector_stores/azure_ai_search.py)
- [mem0/configs/vector_stores/baidu.py](mem0/configs/vector_stores/baidu.py)
- [mem0/configs/vector_stores/databricks.py](mem0/configs/vector_stores/databricks.py)
- [mem0/configs/vector_stores/faiss.py](mem0/configs/vector_stores/faiss.py)
- [mem0/configs/vector_stores/langchain.py](mem0/configs/vector_stores/langchain.py)
- [mem0/configs/vector_stores/redis.py](mem0/configs/vector_stores/redis.py)
- [mem0/configs/vector_stores/weaviate.py](mem0/configs/vector_stores/weaviate.py)
- [mem0/llms/openai_structured.py](mem0/llms/openai_structured.py)
- [mem0/memory/setup.py](mem0/memory/setup.py)
- [mem0/memory/telemetry.py](mem0/memory/telemetry.py)
- [mem0/vector_stores/base.py](mem0/vector_stores/base.py)
- [mem0/vector_stores/faiss.py](mem0/vector_stores/faiss.py)
- [tests/configs/test_prompts.py](tests/configs/test_prompts.py)
- [tests/llms/test_openai_structured.py](tests/llms/test_openai_structured.py)
- [tests/test_telemetry.py](tests/test_telemetry.py)
- [tests/vector_stores/test_faiss.py](tests/vector_stores/test_faiss.py)

</details>



This page documents advanced capabilities and optimization techniques in Mem0, including custom prompts, telemetry collection, OSS notices, advanced metadata filtering, batch operations, and memory decay. These features enable domain-specific customization, performance tuning, and complex filtering patterns for production deployments.

For basic memory operations, see [Memory Operations](#3.3). For provider configuration, see [Configuration System](#2.3). For deployment models, see [Deployment Models](#1.3).

---

## 11.1 Custom Prompts and Instructions

The `Memory` class uses LLM-based prompts for fact extraction, updates, and conflict resolution. Custom prompts and instructions override default behavior to improve domain-specific accuracy, allowing developers to supply additive extraction prompts, custom fact extraction/update prompts, project custom instructions, and agent-specific guidelines.

Configuration is managed through `MemoryConfig` via fields like `custom_instructions` [mem0/configs/base.py:54-57](), while system-level templates such as `USER_MEMORY_EXTRACTION_PROMPT` are defined in [mem0/configs/prompts.py:63-111](). This ensures that memory extraction aligns with specific application taxonomies or constraints.

### Prompt Selection Architecture

```mermaid
graph TD
    subgraph "Code Entity Space: mem0/memory/main.py"
        A["Memory.add"] --> B["_add_to_vector_store"]
        B --> C["_extract_memories"]
    end

    subgraph "Natural Language Space: Prompt Routing"
        D["custom_instructions (MemoryConfig)"]
        E["USER_MEMORY_EXTRACTION_PROMPT"]
        F["Project / Agent Custom Instructions"]
    end

    C -->|Check Config| D
    C -->|Default Fallback| E
    D -.->|Guides Extraction| F
```
Sources: [mem0/configs/base.py:54-57](), [mem0/configs/prompts.py:63-111]()

For details, see [Custom Prompts and Instructions](#11.1).

---

## 11.2 Telemetry and Analytics

Mem0 captures anonymous usage telemetry to help improve the library using `PostHog` integration [mem0/memory/telemetry.py:9-16](). The telemetry system operates across Python, TypeScript, and the CLI, utilizing configurable sampling rates and persistent user identification via `get_or_create_user_id` [mem0/memory/setup.py:134-166]().

Telemetry events are managed by `AnonymousTelemetry` [mem0/memory/telemetry.py:76-144](), which respects the `MEM0_TELEMETRY` environment variable for opt-out controls [mem0/memory/telemetry.py:14-23]() and samples high-frequency operations using `_sampling_before_send` while ensuring critical lifecycle events always fire [mem0/memory/telemetry.py:35-74]().

### Telemetry Processing Flow

```mermaid
sequenceDiagram
    participant M as "Memory"
    participant T as "AnonymousTelemetry"
    participant S as "get_or_create_user_id"
    participant PH as "Posthog"

    M->>T: "capture_event('mem0.add', properties)"
    T->>S: "get_or_create_user_id(vector_store)"
    S-->>T: "returns distinct_id"
    T->>T: "_sampling_before_send(msg)"
    Note over T: "Checks random.random() vs sample_rate"
    T->>PH: "capture(distinct_id, event, properties)"
```
Sources: [mem0/memory/telemetry.py:9-23](), [mem0/memory/telemetry.py:35-144](), [mem0/memory/setup.py:134-166]()

For details, see [Telemetry and Analytics](#11.2).

---

## 11.3 OSS Notices System

The OSS notices system provides terminal and runtime notifications for self-hosted deployments. Implemented via `mem0/memory/notices.py` and its TypeScript counterpart, the system handles first-run notices, scale thresholds, slow-query warnings, and feature-usage notices based on a static rollout configuration.

These notices inform users about platform scaling options, optimization tips, and usage milestones without interrupting core pipeline execution.

### Notices Architecture

```mermaid
graph TD
    subgraph "Code Entity Space: mem0/memory/notices.py"
        N["NoticesManager"] -->|Checks State| S["Static Rollout Config"]
        N -->|Triggers| T["First-Run Notice"]
        N -->|Triggers| W["Slow-Query / Scale Threshold Notice"]
    end

    subgraph "Natural Language Space: Notification Lifecycle"
        L["User Terminal Output"]
        M["Telemetry Integration"]
    end

    T --> L
    W --> L
    N -.->|Logs Display Event| M
```
Sources: [mem0/memory/notices.py:1-40]()

For details, see [OSS Notices System](#11.3).

---

## 11.4 Advanced Filtering

Mem0 provides comprehensive query filtering capabilities to scope memory retrieval by metadata and relational keys. Filtering supports comparison operators, list operators, string matching, and logical operators (`AND`, `OR`) across diverse vector store backends conforming to `VectorStoreBase` [mem0/vector_stores/base.py:4-26]().

Advanced filtering enables precise multi-tenant isolation, combining identifiers like `user_id`, `agent_id`, `app_id`, and `run_id` with arbitrary metadata attributes [mem0/vector_stores/base.py:16-26]().

### Filtering Pipeline

```mermaid
graph TD
    subgraph "Code Entity Space: VectorStoreBase"
        V["VectorStoreBase.search"] -->|Applies Filters| F["Metadata Filter Parser"]
        F -->|Constructs Query| Q["Backend Vector DB Query"]
    end

    subgraph "Natural Language Space: Query Operators"
        O["Logical Operators (AND, OR)"]
        C["Comparison Operators (gte, lte, eq)"]
    end

    O --> F
    C --> F
```
Sources: [mem0/vector_stores/base.py:4-26]()

For details, see [Advanced Filtering](#11.4).

---

## 11.5 Batch, Decay and Expiration

For scale and temporal relevance, Mem0 supports batch data operations, memory decay ranking, expiration date handling, and temporal reasoning features via interfaces like `search_batch` [mem0/vector_stores/base.py:85-100]().

- **Batch Operations**: Bulk updates and deletions (`batch_update`, `batch_delete`, `delete_all`) optimize multi-record maintenance [mem0/vector_stores/base.py:85-100]().
- **Memory Decay**: Search-time soft ranking bias that boosts recently accessed memories and gently dampens stale ones [mem0/vector_stores/base.py:16-26]().
- **Expiration and Temporal Features**: Handles expiration dates and timestamp tracking to manage memory lifecycles automatically [mem0/configs/base.py:16-27]().

### Batch and Decay Processing

```mermaid
sequenceDiagram
    participant C as "Client SDK"
    participant M as "Memory / Platform API"
    participant V as "VectorStoreBase"

    C->>M: "batch_update or search_batch with decay"
    M->>V: "Execute bulk mutation or fetch expanded candidate pool"
    V-->>M: "Return records / raw scores"
    Note over M: "Apply decay scaling factor"
    M-->>C: "Return re-ranked or mutated results"
```
Sources: [mem0/configs/base.py:16-27](), [mem0/vector_stores/base.py:85-100]()

For details, see [Batch, Decay and Expiration](#11.5).

---

## Summary

Advanced features in Mem0 provide fine-grained control for production deployments:
- **Customization**: Tailor extraction using `custom_instructions` [mem0/configs/base.py:54-57]() and custom prompts [mem0/configs/prompts.py:63-111]().
- **Analytics & Notices**: Monitor usage via `AnonymousTelemetry` [mem0/memory/telemetry.py:76-144]() and keep informed via the OSS notices system.
- **Filtering & Scale**: Execute complex queries using advanced metadata filters and logical operators through `VectorStoreBase` [mem0/vector_stores/base.py:4-26]().
- **Temporal Control**: Optimize search relevance with memory decay and manage bulk records via batch operations [mem0/vector_stores/base.py:85-100]().

---

