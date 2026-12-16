<!-- source: DeepWiki mcp.deepwiki.com · repo alibaba/zvec · page 8 Testing Infrastructure · fetched 2026-11-19 -->

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/c++/core/main.cc](examples/c++/core/main.cc)
- [examples/c++/db/main.cc](examples/c++/db/main.cc)
- [src/db/index/storage/parquet_buffer_pool.cc](src/db/index/storage/parquet_buffer_pool.cc)
- [src/db/index/storage/parquet_buffer_pool.h](src/db/index/storage/parquet_buffer_pool.h)
- [tests/CMakeLists.txt](tests/CMakeLists.txt)
- [tests/db/CMakeLists.txt](tests/db/CMakeLists.txt)
- [tests/db/utf8_acp/CMakeLists.txt](tests/db/utf8_acp/CMakeLists.txt)
- [tests/db/utf8_acp/acp.manifest.in](tests/db/utf8_acp/acp.manifest.in)
- [tests/db/utf8_acp/utf8_acp_test.cc](tests/db/utf8_acp/utf8_acp_test.cc)
- [tests/db/utf8_collection_test.cc](tests/db/utf8_collection_test.cc)

</details>



The `zvec` codebase employs a multi-layered testing strategy to ensure the correctness and robustness of its high-performance vector search algorithms and database engine. The overall test infrastructure spans C++ (`gtest`/`gmock`) for core algorithm and engine internals validation, and Python (`pytest`) for API-level and integration testing. These complementary test domains provide comprehensive coverage from low-level implementation details to end-user interface behaviors.

This page provides a high-level overview of how tests are organized and how they interact with the main components in both C++ and Python spaces. More detailed information is available in the child pages dedicated to each test domain and specialized testing categories.

Sources:
- [tests/CMakeLists.txt:7-16]()
- [tests/db/CMakeLists.txt:36-61]()

---

## Testing Architecture Overview

The entire testing framework is seamlessly integrated into the project’s CMake-based build system via a custom `bazel.cmake` macro layer. This macro facilitates defining test targets leveraging Google Test (`gtest`) and Google Mock (`gmock`) for C++ sources, while Python tests are managed by `pytest`.

C++ tests are organized principally in the `tests/` directory, subdivided into modules corresponding to the underlying engine layers (algorithmic cores, database segments, full-text search components, UTF-8 and ANSI code page handling, and internal utils like `ailego`). The build system automatically discovers all test source files matching `*_test.cc`, building executable `gtest` binaries with the framework and registering them for execution [tests/db/CMakeLists.txt:36-61]().

Python tests reside in the `python/tests/` directory, covering functional workflows on `Collection`, recall evaluations for ANN indices, schema and index parameter validations, embeddings, rerankers, and full-text search features.

Additionally, there is a specialized test suite for crash recovery in `tests/db/crash_recovery/`, including helper binaries for data generation and collection optimization to validate WAL and manifest replay [tests/db/CMakeLists.txt:5]().

Together, these testing domains ensure correctness, performance consistency, and crash safety across the entire stack.

Sources:
- [tests/db/CMakeLists.txt:5]()
- [tests/db/CMakeLists.txt:36-61]()

---

## C++ Unit Tests (`gtest`/`gmock`)

The C++ tests focus on validating the core database and algorithmic layers implemented in C++. They include:

- **Algorithm Tests**: Validation of core ANN index algorithms including Flat, HNSW (dense and sparse), IVF and IVF variants, Vamana, DiskANN, and RaBitQ quantizers. These tests verify streaming builders, searchers, and index lifecycle functionality. The `tests/db/CMakeLists.txt` file explicitly links various core KNN libraries to the test executables, such as `core_knn_flat`, `core_knn_hnsw`, `core_knn_ivf`, `core_knn_diskann`, and their RaBitQ and sparse variants [tests/db/CMakeLists.txt:42-49]().
- **Metric and Quantizer Validations**: Unit tests for metric computations (Euclidean, InnerProduct, Cosine) and quantization schemes including int8/int4/PQ pipelines ensure mathematical precision. The `core_metric` and `core_quantizer` libraries are linked to the C++ tests [tests/db/CMakeLists.txt:50-53]().
- **Database Segment and Collection Tests**: Covers segment lifecycle management, DML (insert, update, delete) validations, WAL durability, manifest handling, and forward stores. Includes tests of the SQL engine components and Full-Text Search subsystem integration. For example, `tests/db/utf8_collection_test.cc` tests `Collection::CreateAndOpen`, `Collection::flush`, `Collection::stats`, and `Collection::destroy` [tests/db/utf8_collection_test.cc:68-140]().
- **UTF-8 and ANSI Code Page Tests**: Targeting filesystem and path correctness across Unicode and various Windows ANSI code pages on file/directory operations to ensure cross-platform stability. The `tests/db/utf8_acp/` directory contains tests that build separate executables for different Windows ANSI code pages to verify path handling [tests/db/utf8_acp/CMakeLists.txt:37-65](). `Utf8CollectionTest` verifies collection creation, insertion, flushing, and reopening in UTF-8 paths [tests/db/utf8_collection_test.cc:68-101]().
- **ailego Util Tests**: Tests for the internal concurrency, buffer management, and SIMD acceleration utilities.

The C++ tests use mocking via `gmock` extensively, for example to isolate SQL engine query planning from storage implementations, as well as for testing index interfaces.

For detailed information and source references, see the child page: [C++ Unit Tests](#8.1).

Sources:
- [tests/db/CMakeLists.txt:42-53]()
- [tests/db/utf8_collection_test.cc:68-140]()
- [tests/db/utf8_acp/CMakeLists.txt:37-65]()

---

## Python Tests (`pytest`)

Python tests focus on the integration layer and user-facing API workflows via `pytest`. Key aspects include:

- **Collection Lifecycle and DML Operations**: Tests cover collection creation, open/close scenarios, insert/update/delete operations, flush and data persistence, and fetch semantics.
- **Recall Accuracy and Benchmarking**: Specialized tests calculate ground-truth nearest neighbors using brute-force distance algorithms and verify approximate index recall against these.
- **Schema and Index Parameter Validation**: Extensive tests verify the correctness of schema definitions, index creation, drop, and completeness statistics.
- **Embedding and Reranker Integration**: Validates dense and sparse embedding functions, third-party embedding services, and reranker implementations integrated via Python extension layers.
- **Full-Text Search and Group-By Queries**: Tests exercise complex query types combining vector similarity with text filtering and aggregation semantics.
- **DiskANN, Vamana, RaBitQ Support in Python**: Ensures bindings and usage patterns perform correctly in Python, including multi-threading and GIL release scenarios.
- **Fixtures and Test Helpers**: Provides reusable schema templates and collection fixtures for standardized setup and teardown.

These tests facilitate validation from the API perspective, enabling end-to-end verification of storage and query functionalities.

For detailed information and source references, see the child page: [Python Tests](#8.2).

Sources:
- [examples/c++/db/main.cc:168-180]()

---

## Crash Recovery Testing

Crash recovery tests are a specialized suite focusing on transactional durability and data integrity post-crash. These tests reside under `tests/db/crash_recovery/` and contain:

- Helper binaries such as `data_generator` and `collection_optimizer` which generate large data sets and execute segment optimization workflows.
- Sequences of writes and optimizations simulating crashes and validating WAL and manifest replay correctness.
- Utilities for validating the consistent recovery of IDMaps and DeleteStores.
  
Crash recovery tests ensure that the Write-Ahead Log (WAL) and manifests provide reliable, atomic recovery guarantees as specified by the engine design.

See the child page for details: [Crash Recovery Testing](#8.3).

Sources:
- [tests/db/CMakeLists.txt:5]()

---

## Testing Entity Relationship Diagram

The following diagram illustrates how the testing layers interact conceptually with the main system components, bridging natural language test concepts to concrete code entities like `CollectionImpl` and `IndexStreamer`.

"Testing Tool to Code Entity Mapping"
```mermaid
graph TD
    subgraph PythonSpace["Python Space (pytest)"]
        pytest["pytest"] --> python_tests["python/tests/"]
        python_tests --> Collection["zvec.Collection"]
        python_tests --> Doc["zvec.Doc"]
    end

    subgraph CppSpace["C++ Space (gtest/gmock)"]
        cc_test["cc_test (bazel.cmake)"] --> tests_core["tests/core/"]
        cc_test --> tests_db["tests/db/"]
        cc_test --> tests_ailego["tests/ailego/"]
        
        tests_core --> IndexStreamer["core::IndexStreamer"]
        tests_db --> CollectionImpl["db::CollectionImpl"]
        tests_db --> SegmentImpl["db::SegmentImpl"]
        tests_ailego --> ParquetBufferPool["db::ParquetBufferPool"]
    end

    Collection -- "pybind11 bindings" --> CollectionImpl
    python_tests -- "DML validation" --> Doc
    IndexStreamer -- "IndexFactory" --> SegmentImpl
    cc_test -- "bazel.cmake integration" --> tests_db
```
Sources:
- [tests/CMakeLists.txt:7-9]()
- [tests/db/CMakeLists.txt:38]()
- [src/db/index/storage/parquet_buffer_pool.h:114]()
- [src/db/index/storage/parquet_buffer_pool.cc:132]()
- [examples/c++/db/main.cc:5]()
- [examples/c++/core/main.cc:4]()

---

## Data Lifecycle in Testing

To understand typical testing workflows from schema definition to data persistence, indexing, and verification, see this sequence diagram bridging test execution flow to database operations:

"Data Lifecycle and Verification Sequence"
```mermaid
sequenceDiagram
    participant T as "Test Suite (Python/C++)"
    participant S as "zvec::CollectionSchema"
    participant C as "zvec::Collection"
    participant Seg as "zvec::SegmentImpl"
    participant FTS as "zvec::fts::FtsColumnIndexer"

    Note over T,S: "Test Setup"
    T->>S: "TestHelper::CreateNormalSchema()"
    T->>C: "Collection::CreateAndOpen(path, schema)"
    Note right of C: "e.g., Collection::CreateAndOpen(kUtf8Dir, *schema, opts)"

    Note over T,Seg: "Data Ingestion"
    T->>C: "insert documents"
    C->>Seg: "segment->Insert(doc)"
    Note right of Seg: "WAL Logging & IDMap update"
    Note right of C: "e.g., TestHelper::CollectionInsertDoc(col, 0, kDocCount)"

    Note over T,FTS: "Index Creation"
    T->>C: "create_index(column, params)"
    C->>Seg: "segment->create_fts_index()"

    Note over T,C: "Persistence & Verification"
    T->>C: "flush()"
    T->>C: "stats()"
    C-->>T: "document count & stats"
    Note right of C: "e.g., col->flush()"
    Note right of C: "e.g., col->stats()"
```
Sources:
- [tests/db/utf8_collection_test.cc:68-90]()
- [examples/c++/db/main.cc:168]()

---

## Summary and Navigation

The testing infrastructure covers a comprehensive range from unit tests of core C++ components to integration and functional tests in Python, supplemented by durability and crash recovery tests.

For deeper insights, please consult the detailed child pages:

- [C++ Unit Tests](#8.1) — Detailed documentation of C++ `gtest` suites for algorithms (HNSW, IVF, Flat, Vamana, DiskANN), metrics, database segments, and utilities.
- [Python Tests](#8.2) — Detailed documentation of Python `pytest` suites covering Collection API validation, embeddings, recall accuracy, and database features.
- [Crash Recovery Testing](#8.3) — Detailed coverage of recovery tests simulating crashes and validating Write-Ahead Log correctness.

---

# Child Pages

- [C++ Unit Tests](#8.1)
- [Python Tests](#8.2)
- [Crash Recovery Testing](#8.3)

---

Sources:  
- [tests/CMakeLists.txt:1-16]()  
- [tests/db/CMakeLists.txt:1-61]()  
- [tests/db/utf8_collection_test.cc:1-140]()  
- [tests/db/utf8_acp/utf8_acp_test.cc:1-203]()  
- [tests/db/utf8_acp/CMakeLists.txt:1-65]()  
- [src/db/index/storage/parquet_buffer_pool.h:1-148]()  
- [src/db/index/storage/parquet_buffer_pool.cc:1-152]()
- [examples/c++/db/main.cc:1-264]()
- [examples/c++/core/main.cc:1-88]()

---

