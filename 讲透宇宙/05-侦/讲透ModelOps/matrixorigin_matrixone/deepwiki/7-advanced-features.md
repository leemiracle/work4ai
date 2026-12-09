<!-- source: DeepWiki mcp.deepwiki.com · repo matrixorigin/matrixone · page 7 Advanced Features · fetched 2026-11-28 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/cdc/reader_v2_change_collector.go](pkg/cdc/reader_v2_change_collector.go)
- [pkg/cdc/reader_v2_data_processor.go](pkg/cdc/reader_v2_data_processor.go)
- [pkg/cdc/sinker.go](pkg/cdc/sinker.go)
- [pkg/cdc/sinker_test.go](pkg/cdc/sinker_test.go)
- [pkg/cdc/sinker_v2.go](pkg/cdc/sinker_v2.go)
- [pkg/cdc/sinker_v2_command.go](pkg/cdc/sinker_v2_command.go)
- [pkg/cdc/sinker_v2_command_test.go](pkg/cdc/sinker_v2_command_test.go)
- [pkg/cdc/sinker_v2_executor.go](pkg/cdc/sinker_v2_executor.go)
- [pkg/cdc/sinker_v2_executor_test.go](pkg/cdc/sinker_v2_executor_test.go)
- [pkg/cdc/sinker_v2_test.go](pkg/cdc/sinker_v2_test.go)
- [pkg/cdc/sql_builder.go](pkg/cdc/sql_builder.go)
- [pkg/cdc/sql_builder_clear_errors_test.go](pkg/cdc/sql_builder_clear_errors_test.go)
- [pkg/cdc/table_change_stream.go](pkg/cdc/table_change_stream.go)
- [pkg/cdc/table_change_stream_test.go](pkg/cdc/table_change_stream_test.go)
- [pkg/cdc/table_scanner.go](pkg/cdc/table_scanner.go)
- [pkg/cdc/table_scanner_test.go](pkg/cdc/table_scanner_test.go)
- [pkg/cdc/types.go](pkg/cdc/types.go)
- [pkg/cdc/types_test.go](pkg/cdc/types_test.go)
- [pkg/cdc/util.go](pkg/cdc/util.go)
- [pkg/cdc/util_test.go](pkg/cdc/util_test.go)
- [pkg/cdc/watermark_updater.go](pkg/cdc/watermark_updater.go)
- [pkg/cdc/watermark_updater_test.go](pkg/cdc/watermark_updater_test.go)
- [pkg/frontend/cdc_exector.go](pkg/frontend/cdc_exector.go)
- [pkg/frontend/cdc_start_cleanup_test.go](pkg/frontend/cdc_start_cleanup_test.go)
- [pkg/frontend/cdc_state_machine.go](pkg/frontend/cdc_state_machine.go)
- [pkg/frontend/cdc_state_machine_test.go](pkg/frontend/cdc_state_machine_test.go)
- [pkg/frontend/cdc_test.go](pkg/frontend/cdc_test.go)
- [pkg/sql/plan/apply_indices_hnsw.go](pkg/sql/plan/apply_indices_hnsw.go)
- [pkg/sql/plan/apply_indices_ivfflat.go](pkg/sql/plan/apply_indices_ivfflat.go)
- [pkg/sql/plan/apply_indices_vector.go](pkg/sql/plan/apply_indices_vector.go)
- [pkg/sql/plan/ivfflat_include_modes_test.go](pkg/sql/plan/ivfflat_include_modes_test.go)
- [pkg/vectorindex/ivfflat/getbloomfilter_test.go](pkg/vectorindex/ivfflat/getbloomfilter_test.go)
- [pkg/vectorindex/ivfflat/kmeans/balanced/balanced.go](pkg/vectorindex/ivfflat/kmeans/balanced/balanced.go)
- [pkg/vectorindex/ivfflat/kmeans/balanced/balanced_test.go](pkg/vectorindex/ivfflat/kmeans/balanced/balanced_test.go)
- [pkg/vectorindex/ivfflat/kmeans/device/cpu.go](pkg/vectorindex/ivfflat/kmeans/device/cpu.go)
- [pkg/vectorindex/ivfflat/kmeans/device/gpu.go](pkg/vectorindex/ivfflat/kmeans/device/gpu.go)
- [pkg/vectorindex/ivfflat/plan_reader.go](pkg/vectorindex/ivfflat/plan_reader.go)
- [pkg/vectorindex/ivfflat/plan_reader_test.go](pkg/vectorindex/ivfflat/plan_reader_test.go)
- [pkg/vectorindex/ivfflat/relation_search.go](pkg/vectorindex/ivfflat/relation_search.go)
- [test/distributed/cases/array/array_index_knn.result](test/distributed/cases/array/array_index_knn.result)
- [test/distributed/cases/array/array_index_knn.sql](test/distributed/cases/array/array_index_knn.sql)
- [test/distributed/cases/vector/vector_index.result](test/distributed/cases/vector/vector_index.result)
- [test/distributed/cases/vector/vector_index.sql](test/distributed/cases/vector/vector_index.sql)
- [test/distributed/cases/vector/vector_ivf_retry.result](test/distributed/cases/vector/vector_ivf_retry.result)
- [test/distributed/cases/vector/vector_ivf_retry.sql](test/distributed/cases/vector/vector_ivf_retry.sql)

</details>



MatrixOne extends traditional relational database capabilities with a suite of advanced features designed for modern data workloads. These include high-performance vector search for AI applications, sophisticated full-text search, real-time data synchronization via CDC, and deep integration with open table formats like Apache Iceberg.

### Feature Overview

The following table summarizes the advanced capabilities provided by MatrixOne:

| Feature | Primary Use Case | Key Code Components |
|:---|:---|:---|
| **Vector Search** | AI/ML, Recommendation, RAG | `ivfflat`, `hnsw`, `apply_indices_vector.go` |
| **Full-Text Search** | Log analysis, Positional search | `fulltext`, `WAND` engine |
| **CDC** | Real-time replication, ETL | `pkg/cdc`, `Sinker`, `WatermarkUpdater` |
| **Iceberg Integration** | Data Lakehouse, Open storage | `IcebergCatalog`, `objectio` |
| **AI/ML Integration** | Model inference, NLP | `onnx_run`, `datalink` |
| **Pub/Sub** | Cross-account data sharing | `Publication`, `Subscription` |

---

### Vector Index and Search
MatrixOne provides native support for vector data types and high-performance Approximate Nearest Neighbor (ANN) search. It supports multiple indexing algorithms including IVFFLAT and HNSW, with an adaptive planning mechanism that chooses between "pre-filter" and "post-filter" strategies based on statistics [pkg/sql/plan/apply_indices_ivfflat.go:122-168]().

The system integrates with GPU acceleration via `cuVS` for compute-intensive clustering tasks [pkg/vectorindex/ivfflat/kmeans/device/gpu.go]().

*   **Key Concepts**: L2 Distance, Cosine Similarity, Inner Product, IVFFLAT/HNSW indices.
*   **Adaptive Nprobe**: Dynamically adjusts search parameters based on query selectivity [pkg/sql/plan/apply_indices_ivfflat.go:170-189]().

For details, see [Vector Index and Search](#7.1).

---

### Full-Text Search
The full-text search (FTS) system supports two distinct engines. The classic engine (v1) provides standard keyword search, while the newer positional engine (v2) utilizes the WAND (Weak AND) algorithm for efficient top-k retrieval and BM25 scoring.

*   **Tokenization**: Supports `Jieba` for Chinese and `simple` tokenizers for standard text.
*   **Maintenance**: Asynchronous index maintenance ensures query performance is not impacted by heavy ingestion.

For details, see [Full-Text Search](#7.2).

---

### Change Data Capture (CDC)
MatrixOne CDC enables real-time data replication to external MySQL-compatible targets. It uses a pull-based architecture where `ChangeReader` components monitor table changes via logtails and stream them to a `Sinker` [pkg/cdc/types.go:149-180]().

#### CDC Architecture: NL to Code Entity Space
The diagram below shows how the CDC high-level concepts map to the `pkg/cdc` implementation.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Task["Replication Task"]
        State["Watermark/Progress"]
        Target["Downstream Sink"]
    end

    subgraph "Code Entity Space"
        CDCTaskExecutor["CDCTaskExecutor (pkg/frontend/cdc_exector.go)"]
        WatermarkUpdater["WatermarkUpdater (pkg/cdc/watermark_updater.go)"]
        Sinker["Sinker (pkg/cdc/sinker.go)"]
        MysqlSinker["CreateMysqlSinker2 (pkg/cdc/sinker_v2.go)"]
    end

    Task -.-> CDCTaskExecutor
    State -.-> WatermarkUpdater
    Target -.-> Sinker
    Sinker --> MysqlSinker
```
Sources: [pkg/cdc/types.go:52-60](), [pkg/cdc/sinker.go:26-58](), [pkg/frontend/cdc_exector.go:97-133]()

For details, see [Change Data Capture (CDC)](#7.3).

---

### Iceberg Table Integration
MatrixOne integrates with Apache Iceberg to provide Lakehouse capabilities. This allows MatrixOne to act as a compute engine over open storage formats, supporting metadata handling, DML operations, and catalog management for Iceberg tables.

*   **Catalog Management**: Supports multiple catalog types for Iceberg metadata resolution.
*   **Unified Storage**: Leverages the `FileService` abstraction to read Iceberg data files stored on S3 or local disk.

For details, see [Iceberg Table Integration](#7.4).

---

### AI/ML Integration
Beyond vector search, MatrixOne provides built-in functions for AI/ML workflows. This includes the `onnx_run` function for in-database model inference and `datalink` abstractions for processing unstructured documents like PDF and DOCX.

*   **Model Inference**: Execute ONNX models directly within SQL queries.
*   **Document Processing**: Extract text and metadata from files for vectorization and RAG (Retrieval-Augmented Generation) pipelines.

For details, see [AI/ML Integration](#7.5).

---

### Publication and Subscription
The Pub/Sub system enables secure, cross-account data sharing within a MatrixOne cluster. An account can "publish" specific databases or tables, which other accounts can then "subscribe" to, creating a virtual link to the data without physical duplication.

#### Pub/Sub Resolution: NL to Code Entity Space
The following diagram illustrates how the SQL-level Pub/Sub actions interact with the internal engine.

```mermaid
graph LR
    subgraph "Natural Language Space"
        Pub["Create Publication"]
        Sub["Create Subscription"]
        Query["Query Subscribed Table"]
    end

    subgraph "Code Entity Space"
        Plan["QueryBuilder (pkg/sql/plan/build.go)"]
        Disttae["Disttae Engine (pkg/vm/engine/disttae)"]
        Catalog["mo_catalog.mo_pubs"]
    end

    Pub --> Catalog
    Sub --> Catalog
    Query --> Plan
    Plan --> Disttae
    Disttae --"Resolves Sub"--> Catalog
```
Sources: [pkg/cdc/types.go:85-91](), [pkg/sql/plan/apply_indices_vector.go:41-58]()

For details, see [Publication and Subscription](#7.6).

---
**Sources:**
- [pkg/cdc/sinker.go:1-144]()
- [pkg/cdc/types.go:1-235]()
- [pkg/cdc/watermark_updater.go:15-139]()
- [pkg/frontend/cdc_exector.go:67-133]()
- [pkg/sql/plan/apply_indices_ivfflat.go:65-168]()
- [pkg/sql/plan/apply_indices_vector.go:41-172]()

---

