<!-- source: DeepWiki mcp.deepwiki.com · repo mem0ai/mem0 · page 4 Entity Linking and Graph Memory · fetched 2026-11-19 -->

# Entity Linking and Graph Memory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api-reference.mdx](docs/api-reference.mdx)
- [docs/migration/oss-to-platform.mdx](docs/migration/oss-to-platform.mdx)
- [docs/platform/advanced-memory-operations.mdx](docs/platform/advanced-memory-operations.mdx)
- [docs/platform/features/custom-categories.mdx](docs/platform/features/custom-categories.mdx)
- [docs/platform/features/direct-import.mdx](docs/platform/features/direct-import.mdx)
- [docs/platform/features/feedback-mechanism.mdx](docs/platform/features/feedback-mechanism.mdx)
- [docs/platform/features/graph-memory.mdx](docs/platform/features/graph-memory.mdx)
- [docs/platform/features/group-chat.mdx](docs/platform/features/group-chat.mdx)
- [docs/platform/features/memory-decay.mdx](docs/platform/features/memory-decay.mdx)
- [docs/platform/features/memory-export.mdx](docs/platform/features/memory-export.mdx)
- [mem0/memory/main.py](mem0/memory/main.py)
- [mem0/memory/storage.py](mem0/memory/storage.py)
- [tests/memory/test_decay_usage_notice.py](tests/memory/test_decay_usage_notice.py)
- [tests/memory/test_main.py](tests/memory/test_main.py)
- [tests/test_main.py](tests/test_main.py)
- [tests/test_memory.py](tests/test_memory.py)

</details>



This page provides a high-level overview of Mem0's built-in entity extraction and entity-linking graph layer, which organizes memories into a connected relational structure and enhances semantic retrieval [docs/platform/features/graph-memory.mdx:3-7](). Mem0 utilizes a native, built-in graph architecture that eliminates the need to provision external graph databases [docs/platform/features/graph-memory.mdx:8-9](), while supporting custom vector and metadata backends [mem0/memory/main.py:17-75]().

For detailed technical documentation, refer to the following child pages:
- [Graph Memory Overview](#4.1) — Explain what graph memory is now (built-in entity store collection), when it applies, and how it differs from vector-only retrieval
- [Entity and Relationship Extraction](#4.2) — Document `mem0/utils/entity_extraction.py` and its TypeScript counterpart, spaCy-based entity extraction, batch extraction, and Cypher-safe sanitization helpers
- [Entity Store and Search Boosting](#4.3) — Document the `{collection}_entities` vector collection, `_upsert_entity`/`_link_entities_for_memory`, `linked_memory_ids` chains, and entity-based search boosting

Sources: [docs/platform/features/graph-memory.mdx:3-9](), [mem0/memory/main.py:17-75]()

---

## 4.1 Graph Memory Overview

Graph memory bridges isolated vector embeddings by tracking explicit connections between entities (people, places, organizations, and concepts) mentioned across separate memories [docs/platform/features/graph-memory.mdx:6]() [docs/platform/features/graph-memory.mdx:31](). Unlike vector-only retrieval—which ranks chunks purely on semantic similarity to a query vector—graph memory injects relational context by boosting memories that share common entity nodes [docs/platform/features/graph-memory.mdx:39]().

In the native architecture, graph construction occurs automatically during memory ingestion and leverages an internal entity store collection rather than requiring a dedicated graph database like Neo4j [docs/platform/features/graph-memory.mdx:8-9]().

Title: Natural Language Entity Flow to Code Components
```mermaid
graph TD
    NaturalLanguageText[""NaturalLanguageText: \"I work at Acme Corp with Alice\"""] --> ClientAPI[""MemoryClient.add()""]
    ClientAPI --> MemoryEngine[""Memory Engine mem0/memory/main.py""]
    
    subgraph CodeEntitySpace
        MemoryEngine --> VectorStoreFactory[""VectorStoreFactory.create()""]
        MemoryEngine --> GraphExtractor[""extract_entities() mem0/utils/entity_extraction.py""]
        GraphExtractor --> EntityCollection[""Entity Store Collection {collection}_entities""]
    end
    
    EntityCollection --> GraphNodes[""Connected Memory Graph Nodes""]
```
*Natural Language Entity Flow to Code Components*

Sources: [docs/platform/features/graph-memory.mdx:6-9](), [mem0/memory/main.py:1-76]()

For a deep dive into graph mechanics, multi-hop recall behavior, and architectural differences from legacy external graph stores, see [Graph Memory Overview](#4.1).

---

## 4.2 Entity and Relationship Extraction

Entity and relationship extraction forms the ingestion foundation of graph memory. Mem0 parses incoming message conversations to isolate proper nouns, entities, and relational attributes [docs/platform/features/graph-memory.mdx:31](). 

The extraction utilities are implemented in Python within `mem0/utils/entity_extraction.py` [mem0/memory/main.py:61]() and accompanied by equivalent parsing logic in the TypeScript SDK. These modules provide spaCy-based entity parsing, batch processing routines, and sanitization helpers to ensure safe insertion into relational or graph backends.

Title: Extraction Pipeline Mapping
```mermaid
graph TD
    RawMessages[""RawMessagePayload (Conversations)""] --> ExtractorModule[""extract_entities() mem0/utils/entity_extraction.py""]
    
    subgraph CodeEntitySpace
        ExtractorModule --> SpacyParser[""SpacyEntityParser & LLM Prompting""]
        SpacyParser --> BatchProcessor[""extract_entities_batch() mem0/utils/entity_extraction.py""]
        BatchProcessor --> Sanitizer[""CypherSafeSanitization Helpers""]
    end
    
    Sanitizer --> CleanEntities[""SanitizedEntityNodes & Relations""]
```
*Extraction Pipeline Mapping*

Sources: [mem0/memory/main.py:61](), [mem0/utils/entity_extraction.py]()

For detailed documentation on parser implementations, batch extraction options, and string sanitization rules, see [Entity and Relationship Extraction](#4.2).

---

## 4.3 Entity Store and Search Boosting

Once entities are extracted from conversational memory, they are indexed into specialized storage structures. In the built-in graph memory model, entities are managed via dedicated vector collections (such as `{collection}_entities`) [tests/test_memory.py:42-48](), internal upsert hooks like `_upsert_entity` and `_link_entities_for_memory`, and traversal chains like `linked_memory_ids` [docs/platform/features/graph-memory.mdx:31-39]().

During a search operation, queries are evaluated against both the standard memory embeddings and the entity store collection. Entity matches trigger ranking boosts that are merged with semantic and keyword (BM25) search scores into a unified composite `score` [docs/platform/features/graph-memory.mdx:39]() [mem0/memory/main.py:69-74]().

Sources: [tests/test_memory.py:42-48](), [docs/platform/features/graph-memory.mdx:31-39](), [mem0/memory/main.py:69-74]()

For comprehensive implementation details on entity collections, memory linking chains, and scoring algorithms, see [Entity Store and Search Boosting](#4.3).

---

