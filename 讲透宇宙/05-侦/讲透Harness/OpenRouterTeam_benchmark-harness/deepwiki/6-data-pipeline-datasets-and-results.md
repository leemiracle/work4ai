<!-- source: DeepWiki mcp.deepwiki.com · repo OpenRouterTeam/benchmark-harness · page 6 Data Pipeline: Datasets and Results · fetched 2026-11-13 -->

# Data Pipeline: Datasets and Results

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)

</details>



The benchmark harness operates as a structured data pipeline that transforms raw external datasets into standardized performance metrics and granular result logs. This pipeline is anchored by two primary abstractions: the **Dataset** layer for ingestion and the **ResultStore** layer for persistence.

## Pipeline Overview

The data flow begins with the ingestion of raw records (typically from HuggingFace) which are transformed into internal `Sample` objects. After evaluation by the `Solver` and `Scorer`, these samples are aggregated into a `RunResult` and persisted as Parquet files.

### Data Flow Architecture

"Data Pipeline Lifecycle"
```mermaid
graph TD
    subgraph "Ingestion (src/datasets/)"
        HF["HuggingFace API"] --> |"JSON Rows"| HFL["makeHfDatasetLayer"]
        HFL --> |"recordToSample()"| S["Sample Object"]
    end

    subgraph "Execution (src/harness/)"
        S --> RL["runBenchmark Loop"]
        RL --> |"Solver + Scorer"| SR["SampleScore"]
    end

    subgraph "Persistence (src/results/)"
        SR --> RR["RunResult"]
        RR --> PRS["runResultToParquet"]
        PRS --> LFS["Local File System (.parquet)"]
        PRS --> GCS["Google Cloud Storage (Optional)"]
    end

    [src/datasets/huggingface.ts:16-180]()
    [src/harness/run.ts:100-250]()
    [src/results/result-store.ts:20-60]()
```

Sources: [src/datasets/huggingface.ts:16-180](), [src/harness/run.ts:100-250](), [src/results/result-store.ts:20-60]()

## HuggingFace Dataset Loading

The harness primarily relies on HuggingFace for benchmark data. The `makeHfDatasetLayer` function provides a standardized way to stream rows from the HuggingFace `datasets` API.

- **Authentication**: Uses the `HF_TOKEN` environment variable for authorized requests [src/datasets/huggingface.ts:18-20]().
- **Pagination**: Implements `paginateHfRows` to handle large datasets by fetching chunks of rows sequentially [src/datasets/huggingface.ts:125-150]().
- **Transformation**: Each benchmark implementation defines a `recordToSample` function that maps raw HuggingFace JSON objects to the internal `Sample` type used by the harness [src/harness/core.ts:40-55]().

For detailed implementation details on pagination, retry logic, and schema validation, see [HuggingFace Dataset Loading](#6.1).

Sources: [src/datasets/huggingface.ts:18-20](), [src/datasets/huggingface.ts:125-150](), [src/harness/core.ts:40-55]()

## Result Storage and Parquet Output

Once a benchmark run completes, the data is handed off to a `ResultStore`. The harness defaults to writing results locally but supports cloud integration.

- **Parquet Serialization**: Results are stored in the Apache Parquet format using `hyparquet-writer` [package.json:47-47](). This provides a compact, columnar format suitable for analytical queries.
- **Schema Mapping**: The `parquet-schema.ts` file defines the mapping between TypeScript `RunResult` objects and Parquet columns, ensuring consistency across different benchmark types [src/results/parquet-schema.ts:1-100]().
- **Persistence Layers**:
    - **Local**: `makeLocalResultStore` saves files to the `bench-results/` directory [src/results/result-store.ts:50-80]().
    - **Cloud**: Integration points exist for uploading completed Parquet files to Google Cloud Storage (GCS) for centralized tracking [src/results/result-store.ts:85-110]().

For details on the Parquet schema, file naming conventions, and GCS configuration, see [Result Storage and Parquet Output](#6.2).

### Entity Mapping: Code to Logic

"System Entity Mapping"
```mermaid
classDiagram
    class DatasetLayer {
        <<Effect Layer>>
        makeHfDatasetLayer()
        paginateHfRows()
    }
    class ResultStore {
        <<Effect Tag>>
        logSample()
        saveResults()
    }
    class ParquetWriter {
        runResultToParquet()
        ParquetSchema
    }

    DatasetLayer ..> "src/datasets/huggingface.ts"
    ResultStore ..> "src/results/result-store.ts"
    ParquetWriter ..> "src/results/parquet.ts"
```

Sources: [src/results/result-store.ts:1-120](), [src/results/parquet.ts:1-50](), [package.json:46-47]()

---

