<!-- source: DeepWiki mcp.deepwiki.com · repo meilisearch/meilisearch · page 3 Indexing System · fetched 2026-11-19 -->

# Indexing System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/milli/src/index.rs](crates/milli/src/index.rs)
- [crates/milli/src/search/new/vector_sort.rs](crates/milli/src/search/new/vector_sort.rs)
- [crates/milli/src/search/similar.rs](crates/milli/src/search/similar.rs)
- [crates/milli/src/update/index_documents/extract/extract_geo_points.rs](crates/milli/src/update/index_documents/extract/extract_geo_points.rs)
- [crates/milli/src/update/index_documents/mod.rs](crates/milli/src/update/index_documents/mod.rs)
- [crates/milli/src/update/index_documents/transform.rs](crates/milli/src/update/index_documents/transform.rs)
- [crates/milli/src/update/index_documents/typed_chunk.rs](crates/milli/src/update/index_documents/typed_chunk.rs)
- [crates/milli/src/update/new/channel.rs](crates/milli/src/update/new/channel.rs)
- [crates/milli/src/update/new/extract/geo/cellulite.rs](crates/milli/src/update/new/extract/geo/cellulite.rs)
- [crates/milli/src/update/new/indexer/extract.rs](crates/milli/src/update/new/indexer/extract.rs)
- [crates/milli/src/update/new/indexer/mod.rs](crates/milli/src/update/new/indexer/mod.rs)
- [crates/milli/src/update/new/indexer/post_processing/mod.rs](crates/milli/src/update/new/indexer/post_processing/mod.rs)
- [crates/milli/src/update/new/indexer/write.rs](crates/milli/src/update/new/indexer/write.rs)
- [crates/milli/src/update/new/merger.rs](crates/milli/src/update/new/merger.rs)
- [crates/milli/src/update/new/steps.rs](crates/milli/src/update/new/steps.rs)
- [crates/milli/src/update/new/words_prefix_docids.rs](crates/milli/src/update/new/words_prefix_docids.rs)
- [crates/milli/src/update/settings.rs](crates/milli/src/update/settings.rs)

</details>



The indexing system in Meilisearch is responsible for processing raw documents and transforming them into an optimized format for fast search and retrieval. This involves several stages, from initial ingestion and parsing to parallel extraction of various data types and their eventual persistence in the database. The system is designed for efficiency, leveraging multi-threading and specialized data structures to handle large volumes of data.

The core of the indexing process is orchestrated within the `milli` crate, specifically in the `milli::update::new::indexer` module [crates/milli/src/update/new/indexer/mod.rs:1-60](). It takes `DocumentChanges` [crates/milli/src/update/new/indexer/document_changes.rs:33-59]() as input, which represent the modifications to be applied to the index, and processes them through a series of parallel extraction and merging steps before writing the final data to the LMDB database.

## Document Processing Pipeline

The document processing pipeline begins with the ingestion of raw document data. This data is then parsed, and a primary key is either extracted from the document or inferred. The `DocumentChanges` trait [crates/milli/src/update/new/indexer/document_changes.rs:33-59]() defines the interface for handling document modifications, including additions, updates, and deletions.

The `IndexOperations` struct [crates/milli/src/update/new/indexer/document_operation.rs:40-43]() in `milli` aggregates these changes, allowing for batch processing of multiple document operations. Each operation, such as `replace_documents` or `update_documents` [crates/milli/src/update/new/indexer/document_operation.rs:53-76](), takes a memory-mapped file (`Mmap`) containing the document payload. The system then determines the primary key for each document, either by retrieving an existing one or guessing it from the document content [crates/milli/src/update/new/indexer/document_operation.rs:106-145]().

For details, see [Document Processing Pipeline](#3.1).

Sources:
- [crates/milli/src/update/new/indexer/mod.rs:48-60]()
- [crates/milli/src/update/new/indexer/document_changes.rs:33-59]()
- [crates/milli/src/update/new/indexer/document_operation.rs:40-145]()

## Parallel Extraction Architecture

Meilisearch employs a multi-threaded architecture for document extraction to maximize throughput. The `index` function [crates/milli/src/update/new/indexer/mod.rs:68-82]() is the entry point for this process, utilizing a `ThreadPoolNoAbort` for parallel execution.

The communication between extractor threads and the writer thread is managed by `BBQueue` lock-free channels [crates/milli/src/update/new/channel.rs:54-95](). The `extractor_writer_bbqueue` function sets up these channels, distributing buffer capacity among threads. Extractor implementations, such as `DocumentsExtractor`, `FacetedDocidsExtractor`, and `WordDocidsExtractors`, are responsible for processing different aspects of the document (e.g., raw document data, faceted attributes, searchable words) [crates/milli/src/update/new/indexer/extract.rs:59-138]().

Each extractor operates on `DocumentChange` items within its own `IndexingContext` [crates/milli/src/update/new/indexer/document_changes.rs:61-74](), leveraging thread-local allocators (`Bump`) and caches to minimize contention and memory allocations. The extracted data is then sent to the writer thread via the `ExtractorBbqueueSender` [crates/milli/src/update/new/channel.rs:97-114]().

The writer thread, represented by `WriterBbqueueReceiver` [crates/milli/src/update/new/channel.rs:116-132](), continuously receives `ReceiverAction` messages [crates/milli/src/update/new/channel.rs:135-143]() from the extractors. These actions can include `WakeUp` signals or `LargeEntry` messages for data that exceeds the BBQueue's capacity and is memory-mapped to disk [crates/milli/src/update/new/channel.rs:145-159](). The `write_to_db` function [crates/milli/src/update/new/indexer/write.rs:22-98]() processes these actions, persisting the extracted data into the LMDB databases.

For details, see [Parallel Extraction Architecture](#3.2).

### Indexing System Data Flow
```mermaid
graph TD
    subgraph "Milli Crate (milli)"
        subgraph "Indexer Initialization"
            E["indexer::index()"]
            E -- "IndexingContext, ThreadPoolNoAbort" --> F["extractor_writer_bbqueue()"]
            F -- "ExtractorBbqueueSender" --> G["Extractor Threads"]
            F -- "WriterBbqueueReceiver" --> H["Writer Thread"]
        end

        subgraph "Extractor Threads"
            G -- "extract_all()" --> I["DocumentsExtractor"]
            G --> J["FacetedDocidsExtractor"]
            G --> K["WordDocidsExtractors"]
            I -- "Document Data" --> M["ExtractorBbqueueSender::documents()"]
            J -- "Facet Data" --> N["ExtractorBbqueueSender::field_id_docid_facet_sender()"]
            K -- "Word Data" --> O["ExtractorBbqueueSender::docids()"]
            M --> Q["BBQueue Channels"]
            N --> Q
            O --> Q
        end

        subgraph "Writer Thread"
            H --> R["write_to_db()"]
            Q --> R
            R -- "Persist" --> S["Index::main"]
            R -- "Persist" --> T["Index::word_docids"]
            R -- "Persist" --> U["Index::documents"]
            R -- "Build Vectors" --> X["build_vectors()"]
            X -- "Persist" --> Y["VectorStore::build_and_quantize()"]
        end
    end
```
Sources:
- [crates/milli/src/update/new/indexer/mod.rs:68-148]()
- [crates/milli/src/update/new/indexer/extract.rs:34-88]()
- [crates/milli/src/update/new/indexer/write.rs:22-98]()
- [crates/milli/src/update/new/channel.rs:54-132]()

### Extractor Implementations
```mermaid
graph TD
    subgraph "Document Processing Pipeline"
        A["DocumentChanges"] --> B["IndexingContext"]
        B --> C["extract()"]
    end

    subgraph "Extractor Implementations"
        C --> D["DocumentsExtractor"]
        C --> E["FacetedDocidsExtractor"]
        C --> F["WordDocidsExtractors"]
        C --> H["EmbeddingExtractor"]
        C --> I["GeoJsonExtractor"]
    end

    subgraph "Communication"
        D --> P["ExtractorBbqueueSender"]
        E --> P
        F --> P
        H --> P
        I --> P
        P --> Q["BBQueue Buffers"]
    end
```
Sources:
- [crates/milli/src/update/new/indexer/extract.rs:59-138]()
- [crates/milli/src/update/new/channel.rs:97-114]()
- [crates/milli/src/update/new/indexer/document_changes.rs:61-74]()

## Settings and Reindexing

The indexing system also handles changes to index settings, which can trigger reindexing operations. Settings are managed through the `SettingsDelta` struct [crates/milli/src/update/settings.rs:38](), which represents modifications to the index configuration.

When settings that affect document processing (e.g., `searchableAttributes`, `filterableAttributes`, `embedders`) are changed, the system may need to re-extract and reindex documents to apply these new configurations. The `settings_change_extract` function [crates/milli/src/update/new/indexer/mod.rs:20]() is responsible for determining which documents are affected by a settings change and initiating the necessary reindexing. Post-processing steps such as `compute_word_fst` and `compute_prefix_database` [crates/milli/src/update/new/indexer/post_processing/mod.rs:37-61]() are then run to update internal search structures like the FST.

For details, see [Settings and Reindexing](#3.3).

Sources:
- [crates/milli/src/update/settings.rs:167-203]()
- [crates/milli/src/update/new/indexer/post_processing/mod.rs:37-110]()
- [crates/milli/src/update/new/indexer/mod.rs:20-22]()

---

