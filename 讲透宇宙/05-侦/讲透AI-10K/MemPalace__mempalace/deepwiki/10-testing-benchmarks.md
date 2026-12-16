<!-- source: DeepWiki mcp.deepwiki.com · repo MemPalace/mempalace · page 10 Testing & Benchmarks · fetched 2026-11-19 -->

# Testing & Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/benchmarks/conftest.py](tests/benchmarks/conftest.py)
- [tests/benchmarks/data_generator.py](tests/benchmarks/data_generator.py)
- [tests/benchmarks/report.py](tests/benchmarks/report.py)
- [tests/benchmarks/test_chromadb_stress.py](tests/benchmarks/test_chromadb_stress.py)
- [tests/benchmarks/test_ingest_bench.py](tests/benchmarks/test_ingest_bench.py)
- [tests/benchmarks/test_knowledge_graph_bench.py](tests/benchmarks/test_knowledge_graph_bench.py)
- [tests/benchmarks/test_layers_bench.py](tests/benchmarks/test_layers_bench.py)
- [tests/benchmarks/test_mcp_bench.py](tests/benchmarks/test_mcp_bench.py)
- [tests/benchmarks/test_memory_profile.py](tests/benchmarks/test_memory_profile.py)
- [tests/benchmarks/test_palace_boost.py](tests/benchmarks/test_palace_boost.py)
- [tests/benchmarks/test_recall_threshold.py](tests/benchmarks/test_recall_threshold.py)
- [tests/benchmarks/test_search_bench.py](tests/benchmarks/test_search_bench.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_dialect.py](tests/test_dialect.py)
- [tests/test_searcher.py](tests/test_searcher.py)

</details>



The MemPalace test suite ensures the reliability of memory ingestion, retrieval, and the integrity of the dual-storage backend (ChromaDB and SQLite). It encompasses unit tests for core logic, integration tests for the MCP server and CLI, in-repo performance gates (`tests/benchmarks/`) [tests/benchmarks/data_generator.py:1-15](), and a specialized model evaluation framework.

For details on infrastructure and fixtures, see [Unit & Integration Tests](#10.1). For benchmark suites and recall evaluation, see [Benchmarks & Recall Evaluation](#10.2). For model evaluation, see [Model Evaluation Framework](#10.3).

---

### Testing Strategy & Infrastructure Overview

MemPalace employs a multi-layered testing strategy that prioritizes environment isolation and deterministic behavior. To prevent tests from corrupting a developer's local palace, the suite uses a global redirection of `HOME` and `USERPROFILE` environment variables to temporary directories during the test session [tests/conftest.py:20-31](). This redirection occurs at module load time to capture initializations in the `mcp_server` and `KnowledgeGraph` [tests/conftest.py:7-11]().

To maintain test speed and stability, the suite uses a deterministic `_StableTestEmbeddingFunction` for standard unit tests, bypassing the native ONNX embedding path unless specifically testing embedding models [tests/conftest.py:48-96](), [tests/conftest.py:117-148]().

#### System Testing Architecture
The following diagram illustrates how the test infrastructure bridges natural language configuration space to code entities during test execution.

**Test Isolation & Data Flow**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["TestEnvironmentIsolation"] --> B["TempHomeDirectory"]
    end

    subgraph "CodeEntitySpace"
        B -- "Initializes" --> C["mempalace.config.MempalaceConfig"]
        C --> D["mempalace.knowledge_graph.KnowledgeGraph"]
        C --> E["mempalace.backends.chroma.ChromaBackend"]
        E --> F["chromadb.PersistentClient"]
    end

    subgraph "TestFixtures"
        G["_StableTestEmbeddingFunction"] -- "Mocks" --> E
        H["_reset_loaded_mcp_writer_state"] -- "Cleans" --> D
    end
```
Sources: [tests/conftest.py:1-193]()

---

### Unit & Integration Tests

The core test suite is located in the `tests/` directory and mirrors the package structure. It utilizes `pytest` and relies heavily on shared fixtures to provide pre-populated data structures.

*   **Backend Conformance**: Tests in `tests/test_searcher.py` and backend test suites verify that storage queries correctly construct `where` filters and handle exact vs fallback search paths [tests/test_searcher.py:28-68]().
*   **Dialect & Compression**: Tests in `tests/test_dialect.py` verify the AAAK compression logic, ensuring entity detection, emotion extraction, and zettel encoding function correctly [tests/test_dialect.py:11-38]().
*   **MCP Server Isolation**: The cleanup fixtures ensure that process-global MCP writer states and database connections are released between tests [tests/conftest.py:151-193]().

For detailed coverage of conftest fixtures, HOME isolation, MCP cache reset, backend conformance helpers, and surrogate hardening tests, see [Unit & Integration Tests](#10.1).

Sources: [tests/conftest.py:1-193](), [tests/test_searcher.py:28-68](), [tests/test_dialect.py:11-38]()

---

### Benchmarks & Performance Gates

The `tests/benchmarks/` suite provides in-repo performance and regression gates. It uses `PalaceDataGenerator` to construct deterministic projects and measures query latency, recall@k, ingestion throughput, and memory profile scaling [tests/benchmarks/data_generator.py:234-248](), [tests/benchmarks/report.py:34-45]().

| Benchmark Module | Target Subsystem | Key Metrics Tracked |
| :--- | :--- | :--- |
| `test_search_bench.py` | Searcher & Retrieval | `avg_latency_ms`, `p50_ms`, `p95_ms`, `recall_at_k` [tests/benchmarks/test_search_bench.py:18-100]() |
| `test_memory_profile.py` | RSS & Heap Allocations | `rss_start_mb`, `rss_growth_mb`, `top_10_growth_kb` [tests/benchmarks/test_memory_profile.py:35-181]() |
| `test_ingest_bench.py` | Miner & Chunking | `files_per_sec`, `drawers_per_sec`, `peak_rss_mb` [tests/benchmarks/test_ingest_bench.py:36-132]() |
| `test_knowledge_graph_bench.py` | Temporal KG SQLite | `triples_per_sec`, `avg_ms_with_rels` [tests/benchmarks/test_knowledge_graph_bench.py:18-81]() |

**Benchmark & Performance Architecture**
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        A["BenchmarkConfiguration"] --> B["ScaleLevels"]
    end

    subgraph "CodeEntitySpace"
        B --> C["tests.benchmarks.data_generator.PalaceDataGenerator"]
        C -- "Populates" --> D["mempalace.searcher.search_memories"]
        C -- "Populates" --> E["mempalace.knowledge_graph.KnowledgeGraph"]
        D --> F["tests.benchmarks.report.record_metric"]
        E --> F
    end

    subgraph "RegressionGates"
        F -- "Writes JSON" --> G["mempalace_bench_results.json"]
        G -- "Checked By" --> H["tests.benchmarks.report.check_regression"]
    end
```
Sources: [tests/benchmarks/data_generator.py:234-248](), [tests/benchmarks/report.py:16-117](), [tests/benchmarks/test_search_bench.py:18-56]()

For details on LongMemEval, LoCoMo, ConvoMem, and data generator parameters, see [Benchmarks & Recall Evaluation](#10.2). For model evaluation candidates and runner tasks, see [Model Evaluation Framework](#10.3).

Sources: [tests/benchmarks/data_generator.py:1-568](), [tests/benchmarks/report.py:1-117](), [tests/benchmarks/test_search_bench.py:1-178]()

---

