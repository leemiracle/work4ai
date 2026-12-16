<!-- source: DeepWiki mcp.deepwiki.com · repo alibaba/zvec · page 6 CLI Tools and Benchmarking · fetched 2026-11-19 -->

# CLI Tools and Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/framework/CMakeLists.txt](src/core/framework/CMakeLists.txt)
- [src/core/framework/index_flow.cc](src/core/framework/index_flow.cc)
- [src/core/framework/index_meta.cc](src/core/framework/index_meta.cc)
- [src/core/utility/mmap_file_read_storage.cc](src/core/utility/mmap_file_read_storage.cc)
- [src/include/zvec/core/framework/index_builder.h](src/include/zvec/core/framework/index_builder.h)
- [src/include/zvec/core/framework/index_flow.h](src/include/zvec/core/framework/index_flow.h)
- [src/include/zvec/core/framework/index_meta.h](src/include/zvec/core/framework/index_meta.h)
- [src/include/zvec/core/framework/index_searcher.h](src/include/zvec/core/framework/index_searcher.h)
- [src/include/zvec/core/framework/index_streamer.h](src/include/zvec/core/framework/index_streamer.h)
- [tools/core/local_builder.cc](tools/core/local_builder.cc)
- [tools/core/local_builder_original.cc](tools/core/local_builder_original.cc)

</details>



This section provides a high-level overview of the command-line utilities in the `zvec` project that facilitate offline workflows for vector index construction, recall accuracy evaluation, and performance benchmarking. These CLI tools are designed to operate directly on the core C++ components, enabling developers and researchers to build, evaluate, and benchmark ANN indices outside the database or Python layers.

---

### Toolset Overview

The key CLI tools live under the `tools/core/` directory and implement specialized roles:

| Tool | Purpose | Key Code Entities |
| :-- | :-- | :-- |
| `local_builder` | Offline construction of vector indices from vector files and YAML configurations | `VecsIndexHolder`, `VecsIndexSparseHolder`, `IndexBuilder`, `IndexStreamer`, `IndexDumper` [tools/core/local_builder.cc:15-100]() |
| `recall` | Recall accuracy evaluation, comparing ANN results to ground truth linear search using multi-threading | `Index`, `ThreadPool`, ground-truth generation and caching |
| `bench` | Performance benchmarking tool measuring QPS, latency, and statistical metrics under concurrency | `BenchResult`, concurrent query dispatch, `IndexSearcher` |
| `txt2vecs` (utility) | Utility to convert text vector files (.txt) to binary `.vecs` format | `TxtInputReader`, `IndexMeta` [src/include/zvec/core/framework/index_meta.h:21-27]() |

These tools provide granular control over index lifecycle stages (building, testing, benchmarking) and allow reproducible, offline experimentation.

Sources: [tools/core/local_builder.cc:15-100](), [src/include/zvec/core/framework/index_meta.h:21-27](), [src/core/framework/index_meta.cc:21-35]()

---

### System Architecture: CLI Utilities to Core Code Mapping

Below is a system-level data flow diagram linking user inputs and CLI tools to their corresponding core entities in the `zvec` codebase. It demonstrates how vector input files and configuration are processed through the tools to invoke core index factory, builder, streamer, and searcher components.

Title: CLI Utilities to Core Entities Data Flow
```mermaid
flowchart TD
    subgraph "Natural Language Space"
        YAML["YAML Config Files"]
        TXT["Text Vector Files (.txt)"]
        VECS["Binary Vector Files (.vecs)"]
    end

    subgraph "CLI Tools (tools/core/)"
        TXT2VECS["txt2vecs.cc"]
        LOCAL_BUILDER["local_builder.cc"]
        RECALL_TOOL["recall_original"]
        BENCH_TOOL["bench_original"]
    end

    subgraph "Code Entity Space"
        INDEX_FACTORY["IndexFactory"]
        INDEX_BUILDER["IndexBuilder"]
        INDEX_STREAMER["IndexStreamer"]
        INDEX_DUMPER["IndexDumper"]
        INDEX_META["IndexMeta"]
        INDEX_UNPACKER["IndexUnpacker"]
        THREAD_POOL["ailego::ThreadPool"]
    end

    TXT --> TXT2VECS
    TXT2VECS --> VECS
    YAML --> LOCAL_BUILDER
    YAML --> RECALL_TOOL
    YAML --> BENCH_TOOL
    VECS --> LOCAL_BUILDER

    LOCAL_BUILDER --> INDEX_FACTORY
    INDEX_FACTORY --> INDEX_BUILDER
    INDEX_BUILDER --> INDEX_STREAMER
    INDEX_STREAMER --> INDEX_DUMPER
    INDEX_DUMPER --> INDEX_META

    RECALL_TOOL --> THREAD_POOL
    RECALL_TOOL --> INDEX_STREAMER

    BENCH_TOOL --> THREAD_POOL
    BENCH_TOOL --> INDEX_STREAMER

    INDEX_META --> INDEX_UNPACKER
```

This structure enforces modularity: each CLI tool focuses on a distinct capability while sharing core index handling classes for consistency and reusability.

Sources: [tools/core/local_builder.cc:15-100](), [tools/core/local_builder_original.cc:15-100](), [src/include/zvec/core/framework/index_meta.h:21-27](), [src/core/framework/index_meta.cc:21-35]()

---

### 6.1 local_builder: Offline Index Construction

The `local_builder` tool is the cornerstone utility for batch offline building of vector indices. It accepts raw vector data in `.vecs` binary format and a YAML configuration file specifying index types, parameters, and pipeline options. The `local_builder` executable is found at `tools/core/local_builder.cc` and `tools/core/local_builder_original.cc`.

**Key Features:**

-   **Pipeline Stages:**
    -   **Data Loading:** Using `VecsIndexHolder` (dense data) or `VecsIndexSparseHolder` (sparse data) to ingest vector files [tools/core/local_builder.cc:69-70]().
    -   **Parameter Parsing:** YAML config parsed recursively into `ailego::Params` for flexible settings [tools/core/local_builder.cc:89-122]().
    -   **Index Conversion:** Optional `IndexConverter` wrappers prepare vectors for index tooling.
    -   **Training:** For certain index types like IVF, RaBitQ, etc., training algorithms build cluster centroids or quantizers.
    -   **Building and Streaming:** Employ `IndexBuilder` to train and build followed by `IndexStreamer` for streaming index construction in memory [src/include/zvec/core/framework/index_builder.h:51-70](), [src/include/zvec/core/framework/index_streamer.h:31-70]().
    -   **Dumping:** Persist the built index to disk via `IndexDumper` with a `FileDumper` backend.

-   **Cosine Metric Handling:**
    Normalizes vectors in memory to enable cosine similarity search preserving angular distances.

-   **RaBitQ Support:**
    When enabled, `RabitqConverter` is initialized from configuration, trained on the vectors, and its reformer applied to the index streaming phase for compressed representation [tools/core/local_builder.cc:125-169]().

-   **Signal Handling:**
    Supports graceful interrupt handling to safely stop building on user signal (Ctrl+C) [tools/core/local_builder.cc:72-83]().

This tool enables comprehensive offline construction of dense and sparse vector indices configured by flexible YAML files.

For deep dives on YAML schema and pipeline internals, see [local_builder: Offline Index Construction](#6.1).

Sources: [tools/core/local_builder.cc:20-180](), [tools/core/local_builder_original.cc:60-170](), [src/include/zvec/core/framework/index_builder.h:51-70](), [src/include/zvec/core/framework/index_streamer.h:31-70]()

---

### 6.2 recall and bench: Evaluation Tools

The suite of evaluation tools includes two complementary programs—`recall` and `bench`—to assess ANN index quality and performance. These tools are typically invoked via `recall_original` and `bench_original` executables.

#### Recall Accuracy Tool (`recall`)

-   **Functionality:**
    Measures recall accuracy of ANN queries against exact linear-scan ground-truth neighbors.

-   **Ground Truth Handling:**
    -   Can generate ground truth internally via linear search.
    -   Supports loading external ground truth files with CRC-validated caching for performance.

-   **Multi-threaded Execution:**
    Uses `ailego::ThreadPool` to execute queries concurrently, improving throughput on large query batches.

-   **Comparison Modes:**
    Supports result comparison by neighbor IDs (`g_compare_by_id`) rather than ordering to avoid bias.

-   **Query Input:**
    Parses queries and optional tags/filters from text files using `TxtInputReader`, supporting dense and sparse query formats.

#### Performance Benchmarking Tool (`bench`)

-   **Functionality:**
    Measures QPS (queries per second) and latency statistics of ANN indices under configurable concurrency and batching.

-   **Statistics and Reporting:**
    Aggregates benchmark results into `BenchResult` structures including timing and throughput metrics.

-   **Filtering Support:**
    Can benchmark search latencies with attribute filters applied using `IndexFilter` and cache results with `FilterResultCache` for consistency.

-   **Query Input:**
    Like `recall`, loads queries from files with `TxtInputReader`.

See [recall and bench: Evaluation Tools](#6.2) for detailed usage, algorithmic considerations, and implementation.

Sources: [tools/core/local_builder.cc:15-100]()

---

### Summary Diagram: Bridging Natural Language Concepts to Code Entities for local_builder and recall/bench

This diagram illustrates the translation from user-facing concepts (input files, CLI tools) to the core C++ code entities managing vector data and ANN processing.

Title: Natural Language to Code Entity Mapping
```mermaid
flowchart LR
subgraph "Natural Language Space"
        UserConfig["YAML Configuration Files"]
        UserVectors["Vector Data Files (.vecs, .txt)"]
        QueryVectors["Query Vector Files"]
    end

    subgraph "CLI Executables"
        LB["local_builder"]
        RC["recall_original"]
        BN["bench_original"]
    end

    subgraph "Code Entity Space"
        VecsHolder["VecsIndexHolder / VecsIndexSparseHolder"]
        IndexFactory["IndexFactory"]
        Builder["IndexBuilder"]
        Streamer["IndexStreamer"]
        Dumper["IndexDumper"]
        ThreadPool["ailego::ThreadPool"]
        IndexSearcher["IndexSearcher"]
    end

    UserConfig --> LB
    UserVectors --> LB
    LB --> VecsHolder
    LB --> IndexFactory
    IndexFactory --> Builder
    Builder --> Streamer
    Streamer --> Dumper

    QueryVectors --> RC
    QueryVectors --> BN
    RC --> ThreadPool
    BN --> ThreadPool

    RC --> IndexSearcher
    BN --> IndexSearcher
```

This mapping exposes how vector data and YAML configurations flow through CLI layers and are handled by shared core components to achieve indexing, querying, recall evaluation, and benchmarking.

Sources: [tools/core/local_builder.cc:15-100](), [src/include/zvec/core/framework/index_builder.h:51-70](), [src/include/zvec/core/framework/index_searcher.h:34-67]()

---

### Conclusion

The CLI command-line tools in the `zvec` project constitute a low-level but powerful toolbox for managing offline index workflows and accuracy/performance evaluation. They bridge user input formats and high-level configurations with the core vector indexing engine, supporting dense and sparse vectors, advanced quantization (RaBitQ), and parallel recall/benchmarking workloads.

For in-depth details, examples, and full configurations, users should consult the dedicated child pages:

-   [local_builder: Offline Index Construction](#6.1)
-   [recall and bench: Evaluation Tools](#6.2)

Sources: [tools/core/local_builder.cc:1-200](), [tools/core/local_builder_original.cc:10-170]()

---

