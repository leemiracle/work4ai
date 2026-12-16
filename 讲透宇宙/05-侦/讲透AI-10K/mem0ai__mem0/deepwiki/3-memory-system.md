<!-- source: DeepWiki mcp.deepwiki.com · repo mem0ai/mem0 · page 3 Memory System · fetched 2026-11-19 -->

# Memory System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mem0-ts/src/oss/src/memory/index.ts](mem0-ts/src/oss/src/memory/index.ts)
- [mem0-ts/src/oss/src/utils/casing.ts](mem0-ts/src/oss/src/utils/casing.ts)
- [mem0-ts/src/oss/src/vector_stores/redis.ts](mem0-ts/src/oss/src/vector_stores/redis.ts)
- [mem0-ts/src/oss/src/vector_stores/valkey.ts](mem0-ts/src/oss/src/vector_stores/valkey.ts)
- [mem0-ts/src/oss/tests/dimension-autodetect.test.ts](mem0-ts/src/oss/tests/dimension-autodetect.test.ts)
- [mem0-ts/src/oss/tests/memory.add.test.ts](mem0-ts/src/oss/tests/memory.add.test.ts)
- [mem0-ts/src/oss/tests/memory.crud.test.ts](mem0-ts/src/oss/tests/memory.crud.test.ts)
- [mem0-ts/src/oss/tests/memory.init.test.ts](mem0-ts/src/oss/tests/memory.init.test.ts)
- [mem0-ts/src/oss/tests/memory.validation.test.ts](mem0-ts/src/oss/tests/memory.validation.test.ts)
- [mem0-ts/src/oss/tests/redis.filter-expr.test.ts](mem0-ts/src/oss/tests/redis.filter-expr.test.ts)
- [mem0-ts/src/oss/tests/redis.unit.test.ts](mem0-ts/src/oss/tests/redis.unit.test.ts)
- [mem0-ts/src/oss/tests/tsup-externals.test.ts](mem0-ts/src/oss/tests/tsup-externals.test.ts)
- [mem0-ts/src/oss/tests/valkey.test.ts](mem0-ts/src/oss/tests/valkey.test.ts)
- [mem0/memory/main.py](mem0/memory/main.py)
- [mem0/memory/storage.py](mem0/memory/storage.py)
- [tests/memory/test_decay_usage_notice.py](tests/memory/test_decay_usage_notice.py)
- [tests/memory/test_main.py](tests/memory/test_main.py)
- [tests/test_main.py](tests/test_main.py)
- [tests/test_memory.py](tests/test_memory.py)

</details>



The Memory System is the core subsystem responsible for storing, retrieving, and managing memory data in Mem0. It orchestrates the flow between user messages, LLM-based fact extraction, conflict resolution, session scoping, and multi-backend storage including vector stores, entity stores, and audit databases.

This page serves as a high-level parent overview of the memory management architecture. For detailed implementations, refer to the child sections and pages linked below.

**Key Components:**
- `Memory` and `AsyncMemory` classes: Open-source implementation with direct storage and vector backend access [mem0/memory/main.py:214](), [mem0/memory/main.py:1453]()
- `MemoryClient` and `AsyncMemoryClient` classes: Hosted platform API wrappers for managed deployments [mem0/proxy/main.py:21]()
- Storage and Audit Backends: `SQLiteManager` for history logs and messages [mem0/memory/storage.py:11-19](), alongside vector and graph collections.

**Child Pages:**
- [Memory Class (Open Source)](#3.1) — Document the `Memory` and `AsyncMemory` classes for self-hosted deployments, initialization, and core methods
- [MemoryClient (Platform)](#3.2) — Document the `MemoryClient` and `AsyncMemoryClient` classes for the hosted platform, authentication, and API interactions
- [Memory Operations](#3.3) — Detailed explanation of add, search, get, get_all, update, delete, delete_all, and history operations with examples
- [Session Scoping and Filters](#3.4) — Explain `user_id`, `agent_id`, `app_id`, `run_id` scoping, identity key stripping, multi-agent isolation, and metadata filtering
- [Asynchronous Operations](#3.5) — Document `AsyncMemory` and `AsyncMemoryClient`, async patterns, and performance considerations
- [Proxy Integration](#3.6) — Explain the Mem0 proxy for LLM completions, memory injection, and `litellm` integration
- [Intelligent Memory Processing](#3.7) — Explain infer mode, the V3 phased additive extraction pipeline, prompts, deduplication, and normalization utilities
- [Retrieval, Scoring and Reranking Pipeline](#3.8) — Document multi-signal retrieval: semantic search, BM25/keyword search, entity boosting, score fusion, memory decay, and temporal reasoning

---

## Core Architecture and Component Overview

The Memory System relies on a modular factory pattern to instantiate underlying components such as LLMs, embedding models, vector stores, and history managers. 

### Diagram: Memory System Component Relationships

```mermaid
graph TB
    Memory["\"Memory (mem0/memory/main.py)\""]
    MemoryConfig["\"MemoryConfig (mem0/configs/base.py)\""]
    
    VectorStoreFactory["\"VectorStoreFactory (mem0/utils/factory.py)\""]
    LlmFactory["\"LlmFactory (mem0/utils/factory.py)\""]
    EmbedderFactory["\"EmbedderFactory (mem0/utils/factory.py)\""]
    RerankerFactory["\"RerankerFactory (mem0/utils/factory.py)\""]
    
    vector_store["\"self.vector_store (VectorStoreBase)\""]
    db["\"self.db (SQLiteManager)\""]
    llm["\"self.llm (BaseLlm)\""]
    embedding_model["\"self.embedding_model (BaseEmbedder)\""]
    reranker["\"self.reranker (BaseReranker)\""]
    
    MemoryConfig --> Memory
    Memory --> VectorStoreFactory
    Memory --> LlmFactory
    Memory --> EmbedderFactory
    Memory --> RerankerFactory
    
    VectorStoreFactory --> vector_store
    LlmFactory --> llm
    EmbedderFactory --> embedding_model
    RerankerFactory --> reranker
    
    Memory --> vector_store
    Memory --> db
    Memory --> llm
    Memory --> embedding_model
    Memory --> reranker
```
Sources: [mem0/memory/main.py:214-276](), [mem0/utils/factory.py:10-140]()

### Diagram: Memory Operation Flow and Lifecycle

```mermaid
graph LR
    UserInput["\"User Message / Input\""] --> AddMethod["\"Memory.add() (mem0/memory/main.py)\""]
    AddMethod --> InternalAdd["\"_add_to_vector_store() (mem0/memory/main.py)\""]
    InternalAdd --> VectorStore["\"VectorStoreBase.insert()\""]
    InternalAdd --> HistoryDb["\"SQLiteManager.add_history() (mem0/memory/storage.py)\""]
```
Sources: [mem0/memory/main.py:214-276](), [mem0/memory/storage.py:11-19]()

---

## Sub-Topics and Child Page Summaries

### 3.1 Memory Class (Open Source)
The `Memory` and `AsyncMemory` classes provide the primary entry points for self-hosted, open-source deployments. They initialize local database managers (`SQLiteManager`), vector stores, and model factories based on a `MemoryConfig` object [mem0/memory/main.py:214](). 

For full details on initialization parameters, state reset methods, and direct storage interactions, see [Memory Class (Open Source)](#3.1).

Sources: [mem0/memory/main.py:214-276](), [tests/test_memory.py:95-121]()

### 3.2 MemoryClient (Platform)
For managed cloud deployments, `MemoryClient` and `AsyncMemoryClient` offload local vector storage and LLM execution to the hosted Mem0 platform API. They handle API key authentication, request formatting, and remote payload handling.

For endpoint specifications and client configuration options, see [MemoryClient (Platform)](#3.2).

Sources: [mem0/proxy/main.py:21-45]()

### 3.3 Memory Operations
Mem0 supports comprehensive CRUD operations across memory stores: `add()`, `search()`, `get()`, `get_all()`, `update()`, `delete()`, `delete_all()`, and `history()` [tests/test_memory.py:24-34](). Each method ensures proper validation and audit logging.

For method signatures, parameter descriptions, and code examples, see [Memory Operations](#3.3).

Sources: [tests/test_memory.py:24-89](), [tests/test_main.py:56-108]()

### 3.4 Session Scoping and Filters
Memory isolation is enforced using session scopes such as `user_id`, `agent_id`, `app_id`, and `run_id` [mem0/memory/main.py:135-141](). Top-level entity parameters are validated via `_validate_and_trim_entity_id()` [mem0/memory/main.py:175-209]() and identity keys are protected against unauthorized modification via metadata [mem0/memory/main.py:143-162]().

For detailed multi-tenant isolation rules and metadata filtering, see [Session Scoping and Filters](#3.4).

Sources: [mem0/memory/main.py:135-209]()

### 3.5 Asynchronous Operations
`AsyncMemory` and `AsyncMemoryClient` provide non-blocking asynchronous APIs for high-throughput applications, leveraging Python's `asyncio` event loop and async database drivers.

For async patterns, concurrency models, and performance considerations, see [Asynchronous Operations](#3.5).

Sources: [mem0/memory/main.py:1453](), [tests/test_memory.py:146-166]()

### 3.6 Proxy Integration
The Mem0 proxy integrates transparently with LLM completion workflows, providing automated memory injection and seamless compatibility with libraries like `litellm`.

For proxy setup instructions and routing architecture, see [Proxy Integration](#3.6).

Sources: [mem0/proxy/main.py:1-50]()

### 3.7 Intelligent Memory Processing
The memory extraction pipeline parses incoming messages in infer mode, executing LLM prompts to extract structured facts, perform deduplication, and determine lifecycle actions [mem0/memory/main.py:465-632]().

For details on the V3 extraction pipeline, prompt templates, and normalization logic, see [Intelligent Memory Processing](#3.7).

Sources: [mem0/memory/main.py:465-632](), [tests/memory/test_main.py:33-105]()

### 3.8 Retrieval, Scoring and Reranking Pipeline
Search operations combine semantic vector similarity with BM25 keyword matching [mem0/memory/main.py:118](), entity boosting [mem0/utils/scoring.py:70](), score fusion [mem0/utils/scoring.py:60](), and temporal memory decay rules.

For scoring algorithms, fallback behaviors, and reranker integration, see [Retrieval, Scoring and Reranking Pipeline](#3.8).

Sources: [mem0/memory/main.py:800-899](), [mem0/utils/scoring.py:60-139]()

---

