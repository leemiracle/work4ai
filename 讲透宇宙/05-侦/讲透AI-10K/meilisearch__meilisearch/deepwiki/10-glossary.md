<!-- source: DeepWiki mcp.deepwiki.com · repo meilisearch/meilisearch · page 10 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [crates/build-info/Cargo.toml](crates/build-info/Cargo.toml)
- [crates/dump/Cargo.toml](crates/dump/Cargo.toml)
- [crates/file-store/Cargo.toml](crates/file-store/Cargo.toml)
- [crates/flatten-serde-json/Cargo.toml](crates/flatten-serde-json/Cargo.toml)
- [crates/index-scheduler/Cargo.toml](crates/index-scheduler/Cargo.toml)
- [crates/index-scheduler/src/error.rs](crates/index-scheduler/src/error.rs)
- [crates/index-scheduler/src/insta_snapshot.rs](crates/index-scheduler/src/insta_snapshot.rs)
- [crates/index-scheduler/src/lib.rs](crates/index-scheduler/src/lib.rs)
- [crates/index-scheduler/src/processing.rs](crates/index-scheduler/src/processing.rs)
- [crates/index-scheduler/src/queue/tasks.rs](crates/index-scheduler/src/queue/tasks.rs)
- [crates/index-scheduler/src/scheduler/mod.rs](crates/index-scheduler/src/scheduler/mod.rs)
- [crates/index-scheduler/src/scheduler/process_snapshot_creation.rs](crates/index-scheduler/src/scheduler/process_snapshot_creation.rs)
- [crates/index-scheduler/src/scheduler/process_upgrade.rs](crates/index-scheduler/src/scheduler/process_upgrade.rs)
- [crates/index-scheduler/src/test_utils.rs](crates/index-scheduler/src/test_utils.rs)
- [crates/index-scheduler/src/upgrade/v1_37.rs](crates/index-scheduler/src/upgrade/v1_37.rs)
- [crates/json-depth-checker/Cargo.toml](crates/json-depth-checker/Cargo.toml)
- [crates/meili-snap/src/lib.rs](crates/meili-snap/src/lib.rs)
- [crates/meilisearch-auth/Cargo.toml](crates/meilisearch-auth/Cargo.toml)
- [crates/meilisearch-types/Cargo.toml](crates/meilisearch-types/Cargo.toml)
- [crates/meilisearch-types/src/error.rs](crates/meilisearch-types/src/error.rs)
- [crates/meilisearch/Cargo.toml](crates/meilisearch/Cargo.toml)
- [crates/meilisearch/src/documents_retrieval/mod.rs](crates/meilisearch/src/documents_retrieval/mod.rs)
- [crates/meilisearch/src/error.rs](crates/meilisearch/src/error.rs)
- [crates/meilisearch/src/lib.rs](crates/meilisearch/src/lib.rs)
- [crates/meilisearch/src/personalization/mod.rs](crates/meilisearch/src/personalization/mod.rs)
- [crates/meilisearch/src/routes/indexes/facet_search.rs](crates/meilisearch/src/routes/indexes/facet_search.rs)
- [crates/meilisearch/src/routes/indexes/search.rs](crates/meilisearch/src/routes/indexes/search.rs)
- [crates/meilisearch/src/routes/multi_search.rs](crates/meilisearch/src/routes/multi_search.rs)
- [crates/meilisearch/src/search/federated/perform.rs](crates/meilisearch/src/search/federated/perform.rs)
- [crates/meilisearch/src/search/federated/types.rs](crates/meilisearch/src/search/federated/types.rs)
- [crates/meilisearch/src/search/mod.rs](crates/meilisearch/src/search/mod.rs)
- [crates/meilisearch/tests/documents/geojson/mod.rs](crates/meilisearch/tests/documents/geojson/mod.rs)
- [crates/meilitool/Cargo.toml](crates/meilitool/Cargo.toml)
- [crates/milli/Cargo.toml](crates/milli/Cargo.toml)
- [crates/milli/src/error.rs](crates/milli/src/error.rs)
- [crates/milli/src/progress.rs](crates/milli/src/progress.rs)
- [crates/milli/src/search/facet/facet_distribution.rs](crates/milli/src/search/facet/facet_distribution.rs)
- [crates/milli/src/search/facet/search.rs](crates/milli/src/search/facet/search.rs)
- [crates/milli/src/update/index_documents/extract/extract_geo_points.rs](crates/milli/src/update/index_documents/extract/extract_geo_points.rs)
- [crates/milli/src/update/new/channel.rs](crates/milli/src/update/new/channel.rs)
- [crates/milli/src/update/new/extract/geo/cellulite.rs](crates/milli/src/update/new/extract/geo/cellulite.rs)
- [crates/milli/src/update/new/indexer/extract.rs](crates/milli/src/update/new/indexer/extract.rs)
- [crates/milli/src/update/new/indexer/mod.rs](crates/milli/src/update/new/indexer/mod.rs)
- [crates/milli/src/update/new/indexer/post_processing/mod.rs](crates/milli/src/update/new/indexer/post_processing/mod.rs)
- [crates/milli/src/update/new/indexer/write.rs](crates/milli/src/update/new/indexer/write.rs)
- [crates/milli/src/update/new/merger.rs](crates/milli/src/update/new/merger.rs)
- [crates/milli/src/update/new/steps.rs](crates/milli/src/update/new/steps.rs)
- [crates/milli/src/update/new/words_prefix_docids.rs](crates/milli/src/update/new/words_prefix_docids.rs)
- [crates/milli/src/update/upgrade/v1_37.rs](crates/milli/src/update/upgrade/v1_37.rs)
- [crates/milli/src/update/upgrade/v1_45.rs](crates/milli/src/update/upgrade/v1_45.rs)
- [crates/milli/src/vector/mod.rs](crates/milli/src/vector/mod.rs)
- [crates/milli/src/vector/store.rs](crates/milli/src/vector/store.rs)
- [crates/openapi-generator/Cargo.toml](crates/openapi-generator/Cargo.toml)
- [crates/tracing-trace/Cargo.toml](crates/tracing-trace/Cargo.toml)
- [crates/xtask/Cargo.toml](crates/xtask/Cargo.toml)

</details>



This page provides definitions for codebase-specific terms, jargon, abbreviations, and domain concepts used within the Meilisearch project. It aims to equip onboarding engineers with the necessary understanding of the system's components and their interactions.

## Core Components and Libraries

### milli
`milli` is the core search engine library of Meilisearch [crates/milli/Cargo.toml:2-2](). It handles the low-level indexing, searching, and ranking logic. It is a standalone crate within the Meilisearch workspace [Cargo.toml:13-13]().

Sources:
- [crates/milli/Cargo.toml:2-2]()
- [Cargo.toml:13-13]()

### heed/LMDB
`heed` is a Rust wrapper for LMDB (Lightning Memory-Mapped Database) [crates/milli/Cargo.toml:38-41](). LMDB is a fast, memory-mapped key-value store used by `milli` for persistent storage of index data. `heed` provides a safe and idiomatic Rust interface to LMDB. The `IndexScheduler` also uses LMDB for task management, specifically via an `Env<WithoutTls>` [crates/index-scheduler/src/lib.rs:65-65](), [crates/index-scheduler/src/lib.rs:176-176]().

Sources:
- [crates/milli/Cargo.toml:38-41]()
- [crates/index-scheduler/src/lib.rs:65-65]()
- [crates/index-scheduler/src/lib.rs:176-176]()

### BBQueue
`BBQueue` is a lock-free, SPSC (Single Producer Single Consumer) queue used for efficient inter-thread communication within `milli`'s indexing pipeline [crates/milli/Cargo.toml:107-107](). Specifically, it is used to transfer extracted document data from extractor threads to the writer thread during indexing via the `extractor_writer_bbqueue` function [crates/milli/src/update/new/indexer/mod.rs:94-96]().

Sources:
- [crates/milli/Cargo.toml:107-107]()
- [crates/milli/src/update/new/indexer/mod.rs:94-96]()

### arroy/hannoy
`arroy` and `hannoy` are libraries used for approximate nearest neighbor (ANN) search, specifically for vector search capabilities in Meilisearch [crates/milli/Cargo.toml:94-95](). `arroy` provides the vector store implementation, while `hannoy` is a wrapper that enables integration with the search engine.

Sources:
- [crates/milli/Cargo.toml:94-95]()

### charabia
`charabia` is Meilisearch's internal library for text processing, including tokenization, normalization, and language-specific segmentation [crates/milli/Cargo.toml:21-21](). It is a crucial component for handling various languages and ensuring accurate search results through the `TokenizerBuilder` [crates/meilisearch/src/search/mod.rs:38-38]().

Sources:
- [crates/milli/Cargo.toml:21-21]()
- [crates/meilisearch/src/search/mod.rs:38-38]()

### grenad
`grenad` is a library used in `milli` for managing and merging large sorted key-value lists efficiently [crates/milli/Cargo.toml:34-37](). It is particularly useful during the indexing process where intermediate data structures need to be sorted and combined. The `GrenadParameters` struct controls memory usage during these operations [crates/milli/src/update/new/indexer/mod.rs:72-72]().

Sources:
- [crates/milli/Cargo.toml:34-37]()
- [crates/milli/src/update/new/indexer/mod.rs:72-72]()

### roaring bitmaps
`roaring bitmaps` (specifically the `roaring` crate) are used extensively for efficient storage and manipulation of sets of integers, such as `DocumentId`s [crates/milli/Cargo.toml:53-53](). They provide fast set operations (union, intersection, difference) which are fundamental for search filtering and ranking [crates/meilisearch/src/search/federated/perform.rs:29-29]().

Sources:
- [crates/milli/Cargo.toml:53-53]()
- [crates/meilisearch/src/search/federated/perform.rs:29-29]()

### FST (Finite State Transducer)
FSTs (from the `fst` crate) are data structures used for efficient prefix search and dictionary lookups [crates/milli/Cargo.toml:30-30](). They allow for compact storage of terms and fast retrieval of matching words, contributing to Meilisearch's "search-as-you-type" performance [crates/milli/src/update/new/indexer/mod.rs:12-12]().

Sources:
- [crates/milli/Cargo.toml:30-30]()
- [crates/milli/src/update/new/indexer/mod.rs:12-12]()

## Indexing and Task Management

### autobatching
Autobatching is a feature in the `IndexScheduler` that automatically groups multiple incoming tasks into a single batch for more efficient processing [crates/index-scheduler/src/lib.rs:146-148](). This reduces overhead and improves throughput by combining tasks like multiple document additions into a single indexing operation.

Sources:
- [crates/index-scheduler/src/lib.rs:146-148]()

### KindWithContent
`KindWithContent` is an enum that represents the different types of tasks that can be processed by the `IndexScheduler` [crates/index-scheduler/src/lib.rs:81-81](). Each variant encapsulates the specific data and operation associated with a task, such as `DocumentAdditionOrUpdate`, `SettingsUpdate`, or `IndexDeletion`.

Sources:
- [crates/index-scheduler/src/lib.rs:81-81]()

### DocumentChanges
The `DocumentChanges` trait in `milli` defines the interface for providing document updates to the indexer [crates/milli/src/update/new/indexer/mod.rs:9-9](). Implementations handle how documents are ingested and transformed before being persisted via `index` [crates/milli/src/update/new/indexer/mod.rs:68-84]().

Sources:
- [crates/milli/src/update/new/indexer/mod.rs:9-9]()
- [crates/milli/src/update/new/indexer/mod.rs:68-84]()

### SettingsDelta
`SettingsDelta` represents a partial update to an index's settings [crates/milli/src/update/new/indexer/mod.rs:38-38](). Instead of sending the entire settings object, `SettingsDelta` allows for incremental changes, which are then applied to the index during the `index` operation [crates/milli/src/update/new/indexer/mod.rs:20-20]().

Sources:
- [crates/milli/src/update/new/indexer/mod.rs:38-38]()
- [crates/milli/src/update/new/indexer/mod.rs:20-20]()

### IndexScheduler
The `IndexScheduler` is the central component responsible for managing Meilisearch's indexes and scheduling tasks [crates/index-scheduler/src/lib.rs:174-175](). It handles task queuing, persistence in LMDB, and orchestrates the execution of batches [crates/index-scheduler/src/lib.rs:5-9]().

#### IndexScheduler Architecture
```mermaid
graph TD
    A["actix-web API"] --> B["IndexScheduler::register"]
    B -- "Register Task" --> C["Queue (LMDB)"]
    C -- "Batching Logic" --> D["Scheduler Loop"]
    D -- "KindWithContent" --> E["milli::update::index"]
    E -- "Write to DB" --> F["Index Data (LMDB)"]
    D -- "Update Task Status" --> C
    D -- "Webhooks" --> G["Webhook Service"]

    subgraph "index-scheduler crate"
        B
        C
        D
    end

    subgraph "milli crate"
        E
        F
    end
```
Sources:
- [crates/index-scheduler/src/lib.rs:174-175]()
- [crates/index-scheduler/src/lib.rs:5-22]()
- [crates/milli/src/update/new/indexer/mod.rs:68-84]()

## Features and Functionality

### RoFeatures
`RoFeatures` (Read-Only Features) is a struct that provides information about the currently enabled experimental features in Meilisearch, such as vector search or hybrid search [crates/index-scheduler/src/lib.rs:56-56](). It allows different parts of the codebase to conditionally enable or disable functionality [crates/meilisearch/src/search/mod.rs:16-16]().

Sources:
- [crates/index-scheduler/src/lib.rs:56-56]()
- [crates/meilisearch/src/search/mod.rs:16-16]()

### meilitool
`meilitool` is a command-line utility crate within the Meilisearch workspace [Cargo.toml:5-5](). It provides tools for interacting with Meilisearch databases, managing dumps, and performing low-level administrative tasks outside of the HTTP server.

Sources:
- [Cargo.toml:5-5]()

### dump/snapshot
A **dump** is a complete export of a Meilisearch instance's data into a portable format (e.g., a tarball) [crates/index-scheduler/src/lib.rs:128-129](). It is used for backup or migration. A **snapshot** is a point-in-time copy of the database, primarily used for disaster recovery [crates/index-scheduler/src/lib.rs:126-127]().

Sources:
- [crates/index-scheduler/src/lib.rs:126-129]()

### tenant tokens
Tenant tokens are security tokens that allow multi-tenancy by embedding search rules within a JWT [README.md:60-61](). They enable personalized search results and data access control for different users or tenants without creating multiple API keys.

Sources:
- [README.md:60-61]()

### filterable attributes rules
Filterable attributes are index settings that define which document attributes can be used for filtering search results [README.md:54-55](). The rules govern how the engine builds the internal data structures (like roaring bitmaps) to support these filters.

Sources:
- [README.md:54-55]()

### embedders
Embedders are components responsible for converting text or other data into vector embeddings [crates/meilisearch/src/search/mod.rs:29-29](). Meilisearch supports various embedder implementations (e.g., OpenAI, HuggingFace, Ollama) via the `RuntimeEmbedder` trait [crates/index-scheduler/src/lib.rs:71-73]().

Sources:
- [crates/meilisearch/src/search/mod.rs:29-29]()
- [crates/index-scheduler/src/lib.rs:71-73]()

### hybrid search
Hybrid search combines traditional keyword-based search (full-text search) with vector-based semantic search [README.md:52-52](). It uses a `SemanticRatio` to balance the influence of keyword and vector scores [crates/meilisearch/src/search/mod.rs:71-71]().

Sources:
- [README.md:52-52]()
- [crates/meilisearch/src/search/mod.rs:71-71]()

### federation
Federation in Meilisearch refers to the ability to perform searches across multiple indexes, potentially distributed across different instances [crates/meilisearch/src/search/federated/perform.rs:60-71](). The `perform_federated_search` function coordinates local index searches and remote proxy searches [crates/meilisearch/src/search/federated/perform.rs:169-173]().

#### Federated Search Data Flow
```mermaid
graph TD
    A["SearchQueryWithIndex"] --> B["perform_federated_search"]
    B -- "Local Query" --> C["PartitionedQueries"]
    B -- "Remote Query" --> D["proxy_search"]
    C -- "milli::Index::search" --> E["Local Result"]
    D -- "HTTP Client" --> F["Remote Instance Result"]
    E --> G["merge_positioned_hits_into_page"]
    F --> G
    G --> H["FederatedSearchResult"]

    subgraph "meilisearch crate (federated mod)"
        B
        C
        G
    end
```
Sources:
- [crates/meilisearch/src/search/federated/perform.rs:60-71]()
- [crates/meilisearch/src/search/federated/perform.rs:169-173]()
- [crates/meilisearch/src/search/federated/perform.rs:21-25]()