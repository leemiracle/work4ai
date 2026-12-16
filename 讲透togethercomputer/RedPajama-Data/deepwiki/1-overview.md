<!-- source: DeepWiki mcp.deepwiki.com · repo togethercomputer/RedPajama-Data · page 1 Overview · fetched 2026-12-02 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/artifacts/downloaders/ccnet_downloader.py](app/src/artifacts/downloaders/ccnet_downloader.py)
- [app/src/prep_artifacts.py](app/src/prep_artifacts.py)

</details>



RedPajama-Data is a codebase for preparing and processing large-scale datasets used for training language models. It provides a systematic approach to download, process, and transform data from various sources including Common Crawl, Wikipedia, OpenWebText, and Books into formats suitable for language model training. For detailed information about the main workflow, see [Artifact Preparation Pipeline](#2).

## System Purpose and Scope

The system is designed to:

1. Download and process data from multiple sources
2. Compute hash distributions of the processed data
3. Train FastText classifiers for language identification and quality filtering
4. Support processing for multiple languages with language-specific workflows

Sources: [app/src/prep_artifacts.py:83-184]()

## High-Level Architecture

```mermaid
flowchart TD
    A["prep_artifacts.py"]
    B["Downloaders"]
    C["HashDist"]
    D["FastTextTrainer"]
    
    A --> B
    A --> C
    A --> D
    
    B --> B1["CCNetDownloader"]
    B --> B2["WikipediaDownloader"]
    B --> B3["OpenWebTextDownloader"]
    B --> B4["BooksDownloader"]
    
    B1 --> C
    B2 --> C
    B3 --> C
    B4 --> C
    
    C --> D
    B1 --> D
    B2 --> D
    B3 --> D
    B4 --> D
```

Sources: [app/src/prep_artifacts.py:7-14](), [app/src/prep_artifacts.py:111-182]()

## Main Workflow

The primary workflow is implemented in the `main` function of `prep_artifacts.py`, which orchestrates the following steps:

1. Configure logging and prepare output directories
2. Download data from various sources using specialized downloaders
3. Compute hash distributions for each dataset
4. Train FastText classifiers (with different strategies for English vs. non-English languages)

```mermaid
sequenceDiagram
    participant main as "main()"
    participant ccnet as "CCNetDownloader"
    participant wiki as "WikipediaDownloader"
    participant owt as "OpenWebTextDownloader"
    participant books as "BooksDownloader"
    participant hash as "HashDist"
    participant ft as "FastTextTrainer"
    
    main->>main: Configure logger
    main->>main: Prepare output directories
    main->>ccnet: Initialize(lang, artifacts_dir, cc_input, ...)
    main->>ccnet: run(logger)
    ccnet-->>main: Return filepath
    
    main->>wiki: Initialize(lang, out_dir, ...)
    main->>wiki: run(logger)
    wiki-->>main: Return filepath
    
    main->>owt: Initialize(lang, out_dir, ...)
    main->>owt: run(logger)
    owt-->>main: Return filepath
    
    main->>books: Initialize(lang, out_dir, ...)
    main->>books: run(logger)
    books-->>main: Return filepath
    
    main->>hash: Initialize(artifacts_dir, num_samples, ...)
    
    main->>hash: run(lang, ccnet.filepath, "ccnet")
    main->>hash: run(lang, wiki.filepath, "wikipedia")
    main->>hash: run(lang, owt.filepath, "openwebtext")
    main->>hash: run(lang, books.filepath, "books")
    
    Note over main: Language-specific training strategy
    alt lang == "en"
        main->>ft: Initialize with wiki, books, and OWT as target
    else
        main->>ft: Initialize with only wiki as target
    end
    
    main->>ft: run(logger)
```

Sources: [app/src/prep_artifacts.py:83-184]()

## Data Downloaders

The system uses specialized downloaders for each data source, all implementing a common interface with `run()` and `filepath` methods:

| Downloader | Dataset | Description |
|------------|---------|-------------|
| CCNetDownloader | Common Crawl | Processes Common Crawl data with balanced sampling across head (10%), middle (20%), and tail (70%) data |
| WikipediaDownloader | Wikipedia | Downloads and processes Wikipedia content |
| OpenWebTextDownloader | OpenWebText | Downloads and processes web text content |
| BooksDownloader | Books | Downloads and processes book content with paragraph sampling |

Each downloader processes data into JSONL format for further processing by the pipeline.

Sources: [app/src/prep_artifacts.py:111-143](), [app/src/artifacts/downloaders/ccnet_downloader.py:16-22]()

## CCNet Data Processing

The CCNetDownloader implements sophisticated parallel processing for Common Crawl data:

```mermaid
flowchart TD
    A["CCNetDownloader.run()"]
    B["Read input listings"]
    C["Partition by snapshot ID"]
    D["Start writer process"]
    E["Process snapshots in parallel"]
    F["_load_snapshot()"]
    G["_writer_worker()"]
    H["Write to JSONL"]
    I["Shuffle output"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> |"data_queue"|G
    G --> H
    H --> I
    
    subgraph "Snapshot Processing"
        F1["Load head files (10%)"]
        F2["Load middle files (20%)"]
        F3["Load tail files (70%)"]
        
        F --> F1
        F --> F2
        F --> F3
    end
```

Sources: [app/src/artifacts/downloaders/ccnet_downloader.py:71-133](), [app/src/artifacts/downloaders/ccnet_downloader.py:139-195]()

## Language-Specific Processing

RedPajama-Data implements different processing strategies based on language:

```mermaid
flowchart TD
    A["Language Detection"]
    B["English Processing"]
    C["Non-English Processing"]
    
    A -->|"lang == 'en'"|B
    A -->|"lang != 'en'"|C
    
    B --> B1["Use Wikipedia + Books + OpenWebText as target data"]
    C --> C1["Use only Wikipedia as target data"]
    
    B1 --> D["Train FastText classifier"]
    C1 --> D
```

This distinction affects how the FastText classifier is trained, with English using a broader set of sources as target data.

Sources: [app/src/prep_artifacts.py:163-172]()

## Command-Line Interface

The system provides a command-line interface through `prep_artifacts.py`, allowing users to configure:

- Input/output directories
- Language to process
- Parallel processing parameters
- Sampling parameters for datasets
- Feature dimensions for hash distributions

For detailed information about the available command-line arguments, see [Command Line Interface](#3).

Sources: [app/src/prep_artifacts.py:18-80]()

## Data Flow

The following diagram illustrates how data flows through the RedPajama-Data system:

```mermaid
flowchart LR
    CCNet[("Common Crawl")]
    Wiki[("Wikipedia")]
    OWT[("OpenWebText")]
    Books[("Books")]
    
    CCNet --> CCD["CCNetDownloader"]
    Wiki --> WikiD["WikipediaDownloader"]
    OWT --> OWTD["OpenWebTextDownloader"]
    Books --> BooksD["BooksDownloader"]
    
    CCD --> |"ccnet.jsonl"|HD["HashDist"]
    WikiD --> |"wikipedia.jsonl"|HD
    OWTD --> |"openwebtext.jsonl"|HD
    BooksD --> |"books.jsonl"|HD
    
    CCD --> |"target_data (non-EN)"|FT["FastTextTrainer"]
    WikiD --> |"target_data"|FT
    OWTD --> |"target_data (EN only)"|FT
    BooksD --> |"target_data (EN only)"|FT
    
    HD --> |"hash distributions"|FT
    
    FT --> |"FastText Model"|Output[("Trained Classifier")]
```

Sources: [app/src/prep_artifacts.py:111-182]()

## Technical Requirements

The system is designed to efficiently process large-scale datasets and requires:

- Python multiprocessing support (extensive use in CCNetDownloader)
- Sufficient disk space for downloaded and processed datasets
- CPU resources for parallel processing (defaults to CPU count - 2 workers)
- Environment variables like PYTHONHASHSEED for reproducibility

For detailed information about the parallel processing model, see [Parallel Processing Model](#4.1).

Sources: [app/src/prep_artifacts.py:90-93](), [app/src/artifacts/downloaders/ccnet_downloader.py:42-45]()

---

