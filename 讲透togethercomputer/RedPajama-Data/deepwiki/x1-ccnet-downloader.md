<!-- source: DeepWiki mcp.deepwiki.com · repo togethercomputer/RedPajama-Data · extra page CCNet Downloader · fetched 2026-12-02 -->

# CCNet Downloader

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/artifacts/downloaders/ccnet_downloader.py](app/src/artifacts/downloaders/ccnet_downloader.py)
- [app/src/prep_artifacts.py](app/src/prep_artifacts.py)

</details>



## Purpose and Scope

The CCNet Downloader is a specialized component within the RedPajama-Data Artifact Preparation Pipeline designed to efficiently download and process data from the Common Crawl corpus. It handles filtering, sampling, and transforming CCNet data into a format suitable for language model training. This document details the architecture, implementation, and functionality of the CCNetDownloader class.

For information about other data downloaders in the pipeline, see [Other Downloaders](#2.1.2).

Sources: [app/src/artifacts/downloaders/ccnet_downloader.py:16-22]()

## System Architecture

The CCNet Downloader implements a parallel processing architecture to efficiently handle large volumes of Common Crawl data.

```mermaid
flowchart TD
    subgraph "CCNetDownloader"
        A["run(logger)"] --> B["Read Input Listings"]
        B --> C["Partition by Snapshot ID"]
        C --> D["Initialize Writer Process"]
        D --> E["Process Snapshots in Parallel"]
        
        E --> |"multiprocessing.Queue"| F["_writer_worker()"]
        F --> G["Write to JSONL"]
        G --> H["Shuffle Output File"]
    end
    
    subgraph "Input Data Structure"
        I1["CC Listings File"] --> I2["Filter by Language"]
        I2 --> I3["Group by Snapshot"]
    end

    subgraph "Per-Snapshot Processing"
        P1["_load_snapshot()"] --> P2["Divide into Head/Middle/Tail"]
        P2 --> P3["Sample with 10/20/70% Distribution"]
        P3 --> |"Queue Records"| E
    end
    
    I3 --> C
```

Sources: [app/src/artifacts/downloaders/ccnet_downloader.py:71-132](), [app/src/artifacts/downloaders/ccnet_downloader.py:139-195]()

## Core Components

### CCNetDownloader Class

The `CCNetDownloader` class is the main implementation for processing Common Crawl data. Key attributes include:

| Attribute | Type | Purpose |
|-----------|------|---------|
| `dataset_name` | string | Identifier "ccnet" for the dataset |
| `cc_ext` | string | Expected file extension (".json.gz") |
| `_lang` | string | Target language code |
| `_num_samples` | integer | Number of samples to extract |
| `_parallel_readers` | integer | Number of worker processes |
| `_output_fp` | Path | Output file path for the processed data |

Sources: [app/src/artifacts/downloaders/ccnet_downloader.py:16-57]()

### Initialization Parameters

```mermaid
classDiagram
    class CCNetDownloader {
        +dataset_name: str
        +cc_ext: str
        -_lang: str
        -_num_samples: int
        -_cc_input: str
        -_cc_input_base_uri: str
        -_endpoint_url: str
        -_parallel_readers: int
        -_output_fp: Path
        +filepath()
        +run(logger)
        -_load_snapshot(snapshot_id, input_uris, num_samples, data_queue)
        -_writer_worker(data_queue)
        -__ccnet_file_filter(fp)
    }
```

Sources: [app/src/artifacts/downloaders/ccnet_downloader.py:26-51]()

## Data Processing Flow

### Input Data Filtering and Partitioning

1. The downloader first reads a listings file containing paths to CC data files
2. Files are filtered based on language and file extension
3. Input files are partitioned by snapshot ID (time period) to ensure balanced sampling across time periods

```mermaid
flowchart LR
    A["CC Listings File"] --> B["Filter by Language/Extension"]
    B --> C["Group by Snapshot ID"]
    C --> D["Balance Samples per Snapshot"]
```

Sources: [app/src/artifacts/downloaders/ccnet_downloader.py:59-95]()

### Balanced Sampling Strategy

The downloader implements a sophisticated stratified sampling approach:

1. Files within each snapshot are categorized into three quality tiers:
   - **Head**: High-quality content (10% of samples)
   - **Middle**: Medium-quality content (20% of samples)
   - **Tail**: Lower-quality content (70% of samples)

2. This distribution ensures the dataset contains an appropriate mix of content quality levels for language model training

Sources: [app/src/artifacts/downloaders/ccnet_downloader.py:139-153]()

### Parallel Processing Model

The downloader employs multiprocessing to efficiently handle large datasets:

```mermaid
flowchart TD
    subgraph "Main Process"
        A["run()"] --> B["Create Queue"]
        B --> C["Start Writer Process"]
        C --> D["Create Process Pool"]
        D --> E["Process Snapshots in Parallel"]
    end
    
    subgraph "Worker Processes"
        W1["_load_snapshot(1)"]
        W2["_load_snapshot(2)"]
        W3["_load_snapshot(N)"]
    end
    
    subgraph "Writer Process"
        WP["_writer_worker()"] --> WP1["Write to JSONL"]
        WP1 --> WP2["Periodic Flush"]
    end
    
    E --> W1 & W2 & W3
    W1 & W2 & W3 -->|"Queue Data"| WP
```

The system uses:
- A multiprocessing Queue for inter-process communication
- A dedicated writer process to handle file I/O
- A process pool to parallelize snapshot processing
- Balanced workload distribution across snapshots

Sources: [app/src/artifacts/downloaders/ccnet_downloader.py:96-138](), [app/src/artifacts/downloaders/ccnet_downloader.py:197-220]()

## Data Storage and Retrieval

The downloader supports both local file access and S3 storage:

1. For S3 storage:
   - Uses the `s3_client` from `utilities.io.s3.init_client`
   - Supports custom endpoint configuration
   - Uses AWS credentials from environment variables

2. For local files:
   - Uses direct file path access
   - Prefixed with "file://" in the URI

Sources: [app/src/artifacts/downloaders/ccnet_downloader.py:154-166]()

## Output Format and Processing

1. Records are serialized to a JSONL file with the following schema:
   - `text`: The content text
   - `lang`: The language code
   - `source`: The source URI

2. The output file is shuffled after all data is written to ensure random order of samples

Sources: [app/src/artifacts/downloaders/ccnet_downloader.py:197-220](), [app/src/artifacts/downloaders/ccnet_downloader.py:130-132]()

## Integration with Artifact Preparation Pipeline

The CCNetDownloader is a key component in the larger data preparation workflow:

```mermaid
flowchart TD
    A["prep_artifacts.py:main()"] --> B["Initialize CCNetDownloader"]
    B --> C["CCNetDownloader.run()"]
    C --> D["Process Other Datasets"]
    D --> E["Compute Hash Distributions"]
    E --> F["Train FastText Classifier"]
    
    subgraph "CCNetDownloader Processing"
        C1["Read Input Listings"] --> C2["Parallel Processing"]
        C2 --> C3["Write JSONL Output"]
    end
    
    C --> C1
```

After processing:
1. The CCNet data file path is used for hash distribution computation
2. For English language processing, CCNet data is used as input for FastText classifier training
3. For non-English languages, CCNet data is compared against Wikipedia data for the language

Sources: [app/src/prep_artifacts.py:112-117](), [app/src/prep_artifacts.py:154-161](), [app/src/prep_artifacts.py:174-182]()

## Command Line Usage

The CCNetDownloader is typically invoked through the artifact preparation pipeline:

```bash
python prep_artifacts.py --artifacts_dir /path/to/artifacts \
    --cc_input /path/to/cc_listing_file \
    --cc_input_base_uri s3://bucket-name/ \
    --lang en \
    --max_workers 16 \
    --dsir_num_samples 1000000 \
    --endpoint_url https://s3-endpoint.example.com
```

Key parameters:
- `artifacts_dir`: Base directory for output artifacts
- `cc_input`: Path to CC listings file
- `cc_input_base_uri`: Base URI for accessing files (s3:// or file://)
- `lang`: Target language code
- `max_workers`: Maximum number of parallel workers
- `dsir_num_samples`: Number of samples to extract

Sources: [app/src/prep_artifacts.py:18-80](), [app/src/prep_artifacts.py:112-116]()

---

