# Page: Overview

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

# Page: Artifact Preparation Pipeline

# Artifact Preparation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/artifacts/downloaders/ccnet_downloader.py](app/src/artifacts/downloaders/ccnet_downloader.py)
- [app/src/prep_artifacts.py](app/src/prep_artifacts.py)

</details>



## Introduction

The Artifact Preparation Pipeline is the foundational data processing workflow in the RedPajama-Data system. This pipeline is responsible for downloading, processing, and preparing various datasets from different sources, transforming them into a uniform format suitable for language model training. The pipeline handles data from multiple sources including Common Crawl (CCNet), Wikipedia, OpenWebText, and Books, and processes them with language-specific adaptations.

For information about the individual downloaders, see [Data Downloaders](#2.1). For details on hash distribution computation and FastText training, see [Hash Distribution Computation](#2.2) and [FastText Training](#2.3) respectively.

Sources: [app/src/prep_artifacts.py:1-203]()

## Pipeline Architecture

The Artifact Preparation Pipeline consists of three main stages:

1. **Data Acquisition**: Specialized downloaders acquire data from various sources
2. **Hash Distribution Computation**: Statistical properties of the downloaded datasets are analyzed
3. **FastText Training**: Language-specific classifiers are trained for data filtering

### Pipeline Flow Diagram

```mermaid
flowchart TD
    A["prep_artifacts.py main()"] --> B["Configure Environment"]
    B --> C["Download Datasets"]
    C --> D["Compute Hash Distributions"]
    D --> E["Train FastText Classifier"]

    subgraph "Download Datasets"
        C1["CCNetDownloader.run()"]
        C2["WikipediaDownloader.run()"]
        C3["OpenWebTextDownloader.run()"]
        C4["BooksDownloader.run()"]
    end

    C --> C1
    C --> C2
    C --> C3
    C --> C4
    
    C1 & C2 & C3 & C4 --> D

    subgraph "Hash Distribution"
        D1["HashDist.run() for each dataset"]
    end
    
    D --> D1

    subgraph "FastText Training"
        E1["For English: Use Wikipedia + Books + OpenWebText"]
        E2["For Other Languages: Use Wikipedia only"]
    end
    
    E --> E1
    E --> E2
```

Sources: [app/src/prep_artifacts.py:83-184]()

## Core Components

The pipeline is implemented through several specialized components that work together to process the data:

### Downloaders

The pipeline utilizes four specialized downloader classes to acquire data from different sources:

| Downloader Class | Dataset | Description |
|-----------------|----------|-------------|
| `CCNetDownloader` | Common Crawl | Downloads and processes web data from Common Crawl snapshots |
| `WikipediaDownloader` | Wikipedia | Retrieves Wikipedia content for the specified language |
| `OpenWebTextDownloader` | OpenWebText | Retrieves web text content (primarily for English) |
| `BooksDownloader` | Books | Retrieves book content with paragraph sampling |

Each downloader implements a common interface with a `run()` method and a `filepath` property that provides the path to the processed output file.

Sources: [app/src/prep_artifacts.py:7-12](), [app/src/prep_artifacts.py:112-143]()

### Hash Distribution Computation

After downloading the datasets, the pipeline computes hash distributions for each dataset. This process:

1. Analyzes statistical properties of the text data
2. Generates features used in downstream processes
3. Creates distributions with the specified number of buckets

The hash distribution computation is performed by the `HashDist` class and is applied to each successfully downloaded dataset.

Sources: [app/src/prep_artifacts.py:146-161]()

### FastText Training

The final stage of the pipeline trains FastText classifiers for language-specific data filtering. The pipeline uses different training strategies based on the target language:

- For English: Wikipedia + Books + OpenWebText data is used as the target
- For non-English languages: Only Wikipedia data is used as the target

The classifier training is implemented in the `FastTextTrainer` class.

Sources: [app/src/prep_artifacts.py:163-182]()

## Execution Flow

### Component Interaction Diagram

```mermaid
classDiagram
    class prep_artifacts {
        +parse_arguments()
        +main()
    }
    
    class CCNetDownloader {
        +dataset_name = "ccnet"
        +filepath
        +run(logger)
        -_load_snapshot()
        -_writer_worker()
    }
    
    class WikipediaDownloader {
        +dataset_name = "wikipedia"
        +filepath
        +run(logger)
    }
    
    class OpenWebTextDownloader {
        +dataset_name = "openwebtext"
        +filepath
        +run(logger)
    }
    
    class BooksDownloader {
        +dataset_name = "books"
        +filepath
        +run(logger)
    }
    
    class HashDist {
        +run(lang, datafile, dataset)
    }
    
    class FastTextTrainer {
        +run(logger)
    }
    
    prep_artifacts --> CCNetDownloader: creates
    prep_artifacts --> WikipediaDownloader: creates
    prep_artifacts --> OpenWebTextDownloader: creates
    prep_artifacts --> BooksDownloader: creates
    prep_artifacts --> HashDist: creates
    prep_artifacts --> FastTextTrainer: creates
    
    HashDist --> CCNetDownloader: uses filepath
    HashDist --> WikipediaDownloader: uses filepath
    HashDist --> OpenWebTextDownloader: uses filepath
    HashDist --> BooksDownloader: uses filepath
    
    FastTextTrainer --> CCNetDownloader: uses data
    FastTextTrainer --> WikipediaDownloader: uses data
    FastTextTrainer --> OpenWebTextDownloader: uses data for English
    FastTextTrainer --> BooksDownloader: uses data for English
```

Sources: [app/src/prep_artifacts.py:83-184]()

## Detailed Pipeline Steps

The pipeline executes in the following sequence:

1. **Environment Configuration**:
   - Argument parsing and validation
   - Setting up output directories
   - Configuring logging
   - Determining available system resources

2. **CCNet Dataset Download**:
   - Initialize the CCNetDownloader with language and resource parameters
   - Execute parallel processing of Common Crawl snapshots
   - Write processed data to JSONL format

3. **Wikipedia Dataset Download**:
   - Download and process Wikipedia content for the specified language
   - Sample data according to configuration parameters

4. **OpenWebText Dataset Download**:
   - Download and process OpenWebText content (if available for the language)
   - Sample data according to configuration parameters

5. **Books Dataset Download**:
   - Download and process book content
   - Apply paragraph sampling and book sampling limits

6. **Hash Distribution Computation**:
   - Compute hash distributions for each successfully downloaded dataset
   - Process with specified number of samples and buckets

7. **FastText Classifier Training**:
   - Select target data based on language
   - Train the FastText classifier with the specified number of samples per class

Sources: [app/src/prep_artifacts.py:83-184]()

## CCNet Downloader Deep Dive

The CCNetDownloader is one of the most sophisticated components of the pipeline, implementing parallel processing to handle the large-scale Common Crawl data efficiently.

### CCNet Processing Architecture

```mermaid
flowchart TD
    A["CCNetDownloader.run()"] --> B["Read Input Listings"]
    B --> C["Filter Files by Language"]
    C --> D["Partition by Snapshot ID"]
    D --> E["Create Writer Process"]
    E --> F["Process Snapshots in Parallel"]
    
    subgraph "Snapshot Processing"
        F1["_load_snapshot()"]
        F2["Partition into Head/Middle/Tail"]
        F3["10% from Head Files"]
        F4["20% from Middle Files"]
        F5["70% from Tail Files"]
        F6["Queue Data for Writer"]
    end
    
    F --> F1
    F1 --> F2
    F2 --> F3 & F4 & F5
    F3 & F4 & F5 --> F6
    
    F6 --> G["_writer_worker()"]
    G --> H["Write to JSONL"]
    H --> I["Shuffle Output File"]
```

The CCNetDownloader implements a sophisticated parallel processing architecture:

1. **Input Partitioning**: Files are partitioned by snapshot ID to ensure a balanced sample across time periods
2. **Balanced Sampling**: Data is strategically sampled from three quality tiers:
   - 10% from high-quality "head" files
   - 20% from medium-quality "middle" files
   - 70% from long-tail files
3. **Parallel Processing**: Multiple worker processes handle different snapshots concurrently
4. **Efficient I/O**: A dedicated writer process handles data output to minimize I/O bottlenecks

Sources: [app/src/artifacts/downloaders/ccnet_downloader.py:1-221]()

## Configuration Parameters

The Artifact Preparation Pipeline accepts various configuration parameters to customize its behavior:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `artifacts_dir` | Directory where pipeline artifacts are stored | None |
| `cc_input` | Path to CC-Net output listings file | None |
| `cc_input_base_uri` | Base URL prefix for accessing files | None |
| `cache_dir` | Hugging Face cache directory | None |
| `overwrite` | Flag to overwrite existing files | False |
| `lang` | Target language code | None |
| `max_workers` | Maximum number of worker processes | CPU count - 2 |
| `dsir_num_samples` | Number of samples for hash distribution | None |
| `dsir_feature_dim` | Number of buckets for hash distribution | None |
| `classifiers_num_samples` | Number of samples for classifier training | None |
| `endpoint_url` | S3 endpoint URL if using S3 storage | None |
| `max_samples_per_book` | Maximum samples to use per book | None |
| `max_paragraphs_per_book_sample` | Maximum paragraphs per book sample | None |

Sources: [app/src/prep_artifacts.py:18-80]()

## Language-Specific Processing

The pipeline adapts its processing strategy based on the target language:

### English Processing Flow

```mermaid
flowchart LR
    A["Language: English"] --> B["Download All Datasets"]
    B --> C["Compute Hash Distributions"]
    C --> D["Train FastText Classifier"]
    D --> E["Use Wikipedia + Books + OpenWebText as Target"]
    E --> F["Build 'palm' Classifier"]
```

### Non-English Processing Flow

```mermaid
flowchart LR
    A["Language: Non-English"] --> B["Download Available Datasets"]
    B --> C["Compute Hash Distributions"]
    C --> D["Train FastText Classifier"]
    D --> E["Use Wikipedia as Target"]
    E --> F["Build 'wikipedia' Classifier"]
```

Sources: [app/src/prep_artifacts.py:163-182]()

## Output Artifacts

The pipeline produces several key artifacts:

1. **Processed Datasets**: JSONL files containing the processed data from each source
2. **Hash Distribution Files**: Statistical distributions for each dataset
3. **FastText Model**: A trained classifier for filtering data

These artifacts are stored in the specified `artifacts_dir` with a language-specific subdirectory structure.

Sources: [app/src/prep_artifacts.py:99-100](), [app/src/prep_artifacts.py:148-152](), [app/src/prep_artifacts.py:174-180]()

---

# Page: Data Downloaders

# Data Downloaders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/artifacts/downloaders/ccnet_downloader.py](app/src/artifacts/downloaders/ccnet_downloader.py)
- [app/src/prep_artifacts.py](app/src/prep_artifacts.py)

</details>



## Purpose and Overview

This document describes the Data Downloaders component of the RedPajama-Data system. Data Downloaders are responsible for acquiring data from various sources to create datasets used for language model training. These components form a critical part of the Artifact Preparation Pipeline, retrieving content that will later be processed, transformed, and used to train language models.

For detailed information about the specific downloader implementations, see [CCNet Downloader](#2.1.1) and [Other Downloaders](#2.1.2).

```mermaid
flowchart TD
    A["Data Downloaders"] --> B["CCNetDownloader"]
    A --> C["WikipediaDownloader"]
    A --> D["OpenWebTextDownloader"]
    A --> E["BooksDownloader"]
    
    B --> F["Common Crawl Data"]
    C --> G["Wikipedia Data"]
    D --> H["OpenWebText Data"]
    E --> I["Books Data"]
    
    subgraph "Common Interface"
        K["run(logger)"]
        L["filepath property"]
        M["dataset_name attribute"]
    end
    
    B -.implements.-> "Common Interface"
    C -.implements.-> "Common Interface"
    D -.implements.-> "Common Interface"
    E -.implements.-> "Common Interface"
```

Sources: [app/src/prep_artifacts.py:7-12](), [app/src/prep_artifacts.py:112-143](), [app/src/artifacts/downloaders/ccnet_downloader.py:16-22]()

## Downloader Common Interface

All downloader classes in the RedPajama-Data system implement a consistent interface, which enables uniform integration into the artifact preparation pipeline. This interface consists of:

| Interface Element | Purpose |
|-------------------|---------|
| `dataset_name` | Identifies the source of the data (e.g., "ccnet" for Common Crawl) |
| `run(logger)` | Method that performs the actual downloading and processing |
| `filepath` | Property that returns the path to the downloaded/processed data |

This consistent API allows the main preparation script to interact with all downloaders in a uniform manner, despite differences in their underlying implementation details.

Sources: [app/src/prep_artifacts.py:155-157](), [app/src/artifacts/downloaders/ccnet_downloader.py:56-57](), [app/src/artifacts/downloaders/ccnet_downloader.py:71-136]()

## Downloader Classes

RedPajama-Data includes four main downloader classes, each specializing in retrieving data from a specific source:

### CCNetDownloader

Designed for downloading and processing Common Crawl data. This downloader implements sophisticated parallel processing to handle the large volume of Common Crawl data efficiently.

Key features:
- Partitions data by snapshot ID to maintain temporal balance
- Implements balanced sampling with 10% from head files, 20% from middle files, and 70% from tail files
- Uses parallel processing with dedicated reader and writer processes
- Applies language-specific filtering of input files

### WikipediaDownloader

Retrieves and processes Wikipedia content for the specified language.

### OpenWebTextDownloader

Retrieves and processes web content from the OpenWebText dataset.

### BooksDownloader

Retrieves and processes book content, with controls for the maximum number of samples per book and maximum paragraphs per sample.

Sources: [app/src/prep_artifacts.py:112-143](), [app/src/artifacts/downloaders/ccnet_downloader.py:16-22]()

## Integration in Artifact Preparation Pipeline

The data downloaders are orchestrated by the main preparation script (`prep_artifacts.py`), which instantiates each downloader, calls its `run()` method, and then uses the downloaded data for subsequent processing steps.

```mermaid
sequenceDiagram
    participant PP as "prep_artifacts.py"
    participant CC as "CCNetDownloader"
    participant WP as "WikipediaDownloader"
    participant OWT as "OpenWebTextDownloader"
    participant BK as "BooksDownloader"
    participant HD as "HashDist"
    participant FT as "FastTextTrainer"
    
    PP->>CC: instantiate(lang, artifacts_dir, ...)
    PP->>CC: run(logger)
    CC-->>PP: filepath
    
    PP->>WP: instantiate(lang, out_dir, ...)
    PP->>WP: run(logger)
    WP-->>PP: filepath
    
    PP->>OWT: instantiate(lang, out_dir, ...)
    PP->>OWT: run(logger)
    OWT-->>PP: filepath
    
    PP->>BK: instantiate(lang, out_dir, ...)
    PP->>BK: run(logger)
    BK-->>PP: filepath
    
    PP->>HD: instantiate(artifacts_dir, ...)
    PP->>HD: run(lang, datafile, dataset) for each downloader
    
    Note over PP,FT: For English, target_data includes Wikipedia, Books, OpenWebText
    Note over PP,FT: For other languages, target_data includes only Wikipedia
    
    PP->>FT: instantiate(artifacts_dir, target_data, ...)
    PP->>FT: run(logger)
```

Sources: [app/src/prep_artifacts.py:112-143](), [app/src/prep_artifacts.py:155-162](), [app/src/prep_artifacts.py:163-182]()

## CCNetDownloader Processing Flow

The CCNetDownloader implements a sophisticated data processing flow to efficiently handle the large volume of Common Crawl data.

```mermaid
flowchart TD
    A["CCNetDownloader.run()"] --> B["Load input listings"]
    B --> C["Filter files by language"]
    C --> D["Partition by snapshot ID"]
    D --> E["Create writer process"]
    E --> F["Process snapshots in parallel"]
    
    subgraph "Balanced Sampling"
        G["Process head files (10%)"]
        H["Process middle files (20%)"]
        I["Process tail files (70%)"]
    end
    
    F --> G
    F --> H
    F --> I
    
    G --> J["Queue data"]
    H --> J
    I --> J
    
    J --> K["_writer_worker process"]
    K --> L["Write to JSONL file"]
    L --> M["Shuffle output file"]
```

Sources: [app/src/artifacts/downloaders/ccnet_downloader.py:71-136](), [app/src/artifacts/downloaders/ccnet_downloader.py:139-196](), [app/src/artifacts/downloaders/ccnet_downloader.py:197-220]()

## Downloader Class Structure

```mermaid
classDiagram
    class CCNetDownloader {
        +dataset_name = "ccnet"
        +__init__(lang, artifacts_dir, cc_input, ...)
        +filepath
        +run(logger)
        -_load_snapshot()
        -_writer_worker()
    }
    
    class WikipediaDownloader {
        +dataset_name
        +__init__(lang, out_dir, ...)
        +filepath
        +run(logger)
    }
    
    class OpenWebTextDownloader {
        +dataset_name
        +__init__(lang, out_dir, ...)
        +filepath
        +run(logger)
    }
    
    class BooksDownloader {
        +dataset_name
        +__init__(lang, out_dir, ...)
        +filepath
        +run(logger)
    }
```

Sources: [app/src/prep_artifacts.py:7-12](), [app/src/artifacts/downloaders/ccnet_downloader.py:16-56]()

## Language-Specific Processing

The data downloading and processing is language-specific, with different approaches for English versus other languages. For English, the system combines Wikipedia, Books, and OpenWebText data as target data for the FastText classifier training. For other languages, only Wikipedia data is used as target data.

| Language | Target Data for FastText Training |
|----------|-----------------------------------|
| English  | Wikipedia + Books + OpenWebText   |
| Others   | Wikipedia only                    |

Sources: [app/src/prep_artifacts.py:163-172]()

## Configuration Parameters

The downloaders accept various configuration parameters to control their behavior:

| Parameter | Description |
|-----------|-------------|
| `lang` | Target language for downloading/processing |
| `num_samples` / `max_samples` | Maximum number of samples to download/process |
| `max_workers` | Number of parallel workers for processing |
| `overwrite` | Whether to overwrite existing files |
| `cache_dir` | Directory for caching downloaded content |
| `max_samples_per_book` | For BooksDownloader: maximum samples per book |
| `max_paragraphs_per_book_sample` | For BooksDownloader: maximum paragraphs per sample |

Sources: [app/src/prep_artifacts.py:18-80](), [app/src/prep_artifacts.py:112-143]()

---

# Page: CCNet Downloader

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

# Page: Other Downloaders

# Other Downloaders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/artifacts/downloaders/ccnet_downloader.py](app/src/artifacts/downloaders/ccnet_downloader.py)
- [app/src/prep_artifacts.py](app/src/prep_artifacts.py)

</details>



This document describes the three "secondary" downloaders in the RedPajama-Data artifact preparation pipeline: WikipediaDownloader, OpenWebTextDownloader, and BooksDownloader. These components work alongside the CCNetDownloader (documented in [CCNet Downloader](#2.1.1)) to collect and process data from various sources.

## Overview

Unlike the complex CCNetDownloader, these downloaders follow a simpler architecture but share a common interface pattern. They are responsible for downloading, processing, and preparing data from Wikipedia, OpenWebText, and Books sources in a format suitable for further processing in the pipeline.

```mermaid
classDiagram
    class Downloader {
        +String dataset_name
        +run(logger)
        +filepath
    }
    
    class WikipediaDownloader {
        +String dataset_name = "wikipedia"
        +run(logger)
        +filepath
    }
    
    class OpenWebTextDownloader {
        +String dataset_name = "openwebtext"
        +run(logger)
        +filepath
    }
    
    class BooksDownloader {
        +String dataset_name = "books"
        +run(logger)
        +filepath
    }
    
    Downloader <|-- WikipediaDownloader
    Downloader <|-- OpenWebTextDownloader
    Downloader <|-- BooksDownloader
```

Sources: [app/src/prep_artifacts.py:7-12](), [app/src/prep_artifacts.py:119-143]()

## Common Interface

All downloaders in the RedPajama-Data system follow a consistent interface pattern with these key elements:

1. A `dataset_name` attribute that identifies the source
2. A `run(logger)` method that performs the download and processing
3. A `filepath` property that returns the path to the output file

This uniform interface allows the main preparation script to handle each downloader in a consistent manner, as seen when computing hash distributions.

```mermaid
flowchart TD
    subgraph "Main Preparation Pipeline"
        A["prep_artifacts.py"]
        HD["HashDist"]
        FT["FastTextTrainer"]
    end
    
    subgraph "Downloaders"
        WD["WikipediaDownloader"]
        OWT["OpenWebTextDownloader"]
        BD["BooksDownloader"]
    end
    
    A --> |"creates and runs"|WD
    A --> |"creates and runs"|OWT
    A --> |"creates and runs"|BD
    
    WD --> |"filepath"|HD
    OWT --> |"filepath"|HD
    BD --> |"filepath"|HD
    
    WD --> |"filepath"|FT
    OWT --> |"filepath (en only)"|FT
    BD --> |"filepath (en only)"|FT
```

Sources: [app/src/prep_artifacts.py:154-161]()

## Downloader Implementations

### Wikipedia Downloader

The WikipediaDownloader is initialized with language-specific parameters and downloads Wikipedia data. It's used for all languages in the pipeline.

**Parameters:**
- `lang`: Target language code
- `out_dir`: Directory where the output file will be written
- `overwrite`: Whether to overwrite existing files
- `cache_dir`: HuggingFace cache directory
- `max_samples`: Maximum number of samples to download

**Usage:**
```python
wikipedia = WikipediaDownloader(
    lang=lang, out_dir=datasets_dir,
    overwrite=overwrite, cache_dir=cache_dir,
    max_samples=num_samples
)
wikipedia.run(logger=logger)
```

Sources: [app/src/prep_artifacts.py:119-125]()

### OpenWebText Downloader

The OpenWebTextDownloader retrieves data from the OpenWebText corpus, which consists of web content from outbound Reddit links.

**Parameters:**
- `lang`: Target language code
- `out_dir`: Directory where the output file will be written
- `overwrite`: Whether to overwrite existing files
- `cache_dir`: HuggingFace cache directory
- `max_samples`: Maximum number of samples to download

**Usage:**
```python
openwebtext = OpenWebTextDownloader(
    lang=lang, out_dir=datasets_dir,
    overwrite=overwrite, cache_dir=cache_dir,
    max_samples=num_samples
)
openwebtext.run(logger=logger)
```

Sources: [app/src/prep_artifacts.py:127-133]()

### Books Downloader

The BooksDownloader has additional parameters related to book sampling, reflecting the unique structure of book data where text needs to be sampled at multiple levels.

**Parameters:**
- `lang`: Target language code
- `out_dir`: Directory where the output file will be written
- `overwrite`: Whether to overwrite existing files
- `cache_dir`: HuggingFace cache directory
- `max_samples`: Maximum number of samples to download
- `max_paragraphs_per_sample`: Maximum number of paragraphs per book sample
- `max_samples_per_book`: Maximum number of samples to take from each book

**Usage:**
```python
books = BooksDownloader(
    lang=lang, out_dir=datasets_dir,
    overwrite=overwrite, cache_dir=cache_dir,
    max_samples=num_samples,
    max_paragraphs_per_sample=max_paragraphs_per_book_sample,
    max_samples_per_book=max_samples_per_book,
)
books.run(logger=logger)
```

Sources: [app/src/prep_artifacts.py:135-143]()

## Integration with the Pipeline

### Data Output Format

All downloaders produce output files in JSONL format (JSON Lines), with each line containing a JSON object representing a text sample. These files are saved in the specified datasets directory under language-specific subdirectories.

### Usage in Hash Distribution Computation

The outputs from all downloaders are used to compute hash distributions, which provide statistical features of the datasets:

```python
# compute hash distribution for each dataset
for obj in [wikipedia, openwebtext, books, ccnet]:
    fp = obj.filepath
    if fp is None:
        continue
    hash_dist.run(lang=lang, datafile=fp, dataset=obj.dataset_name)
```

Sources: [app/src/prep_artifacts.py:154-161]()

### Usage in FastText Training

For English language processing, the outputs of all three downloaders (Wikipedia, Books, OpenWebText) are used as target data for FastText classifier training:

```python
if lang == "en":
    # compute fasttext palm classifier
    target_name = "palm"
    target_data = [
        wikipedia.filepath, books.filepath, openwebtext.filepath
    ]
else:
    # for non english languages, we use wikipedia as target
    target_name = f"wikipedia"
    target_data = [wikipedia.filepath]
```

For non-English languages, only the Wikipedia data is used as target data.

Sources: [app/src/prep_artifacts.py:163-172]()

## Language-Specific Processing

```mermaid
flowchart TD
    DD["Data Downloaders"] --> WD["WikipediaDownloader"]
    DD --> OD["OpenWebTextDownloader"]
    DD --> BD["BooksDownloader"]
    
    subgraph "Language Decision"
        LC{"Language == en?"}
        LC -->|"Yes"| EFT["Use all three sources for FastText"]
        LC -->|"No"| NFT["Use only Wikipedia for FastText"]
    end
    
    WD --> LC
    OD --> LC
    BD --> LC
```

The system adapts its processing based on the target language:

1. **For English (`lang == "en"`):**
   - All three downloaders (Wikipedia, Books, OpenWebText) are used for FastText classifier training
   - The target name is set to "palm"

2. **For non-English languages:**
   - Only Wikipedia data is used for FastText classifier training
   - The target name is set to "wikipedia"

This language-specific approach likely reflects the availability and quality of data for different languages, with English having more diverse high-quality sources.

Sources: [app/src/prep_artifacts.py:163-172]()

## Performance Considerations

Unlike the CCNetDownloader, which implements sophisticated parallel processing, these downloaders appear to follow a simpler sequential approach to data retrieval and processing. The CCNetDownloader's complexity is warranted by the much larger volume and distributed nature of Common Crawl data.

All downloaders, however, support a `max_samples` parameter that limits the amount of data processed, making it possible to run the pipeline with reduced computational resources when needed.

Sources: [app/src/prep_artifacts.py:119-143]()

---

# Page: Hash Distribution Computation

# Hash Distribution Computation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/artifacts/downloaders/ccnet_downloader.py](app/src/artifacts/downloaders/ccnet_downloader.py)
- [app/src/prep_artifacts.py](app/src/prep_artifacts.py)

</details>



## Purpose and Scope

The Hash Distribution Computation component is a critical part of the RedPajama-Data artifact preparation pipeline. It processes downloaded text datasets to generate statistical distributions of text hashes, which are used to characterize datasets and assist in training language-specific text classifiers. This document explains how hash distributions are computed and their role within the larger data preparation workflow.

For information about data downloaders that provide input to this component, see [Data Downloaders](#2.1). For details on how these hash distributions are subsequently used, see [FastText Training](#2.3).

## Overview

Hash distribution computation provides a statistical fingerprint of text data by hashing text fragments and counting their frequency distribution across predefined buckets. This technique helps identify dataset characteristics and can be used for:

1. Dataset comparison and similarity analysis
2. Identifying content duplication across sources
3. Providing features for downstream classification tasks
4. Ensuring balanced representation in training data

```mermaid
flowchart TD
    subgraph "Hash Distribution Computation"
        A["HashDist.run()"] --> B["Process Text"]
        B --> C["Compute Hash Values"]
        C --> D["Distribute into Buckets"]
        D --> E["Generate Distribution"]
    end

    subgraph "Inputs from Downloaders"
        I1["CCNet Data"] --> A
        I2["Wikipedia Data"] --> A
        I3["OpenWebText Data"] --> A
        I4["Books Data"] --> A
    end

    E --> F["FastText Training"]
```

Sources: [app/src/prep_artifacts.py:146-161]()

## HashDist Implementation

The `HashDist` class handles computation of hash distributions from text data sources. It processes each dataset independently to create statistical profiles that characterize the content.

### Initialization and Parameters

The `HashDist` class is initialized with several important parameters:

```mermaid
classDiagram
    class HashDist {
        +__init__(artifacts_dir, num_samples, buckets, max_workers, logger)
        +run(lang, datafile, dataset)
    }
```

Key parameters include:
- `artifacts_dir`: Base directory where computed hash distributions will be stored
- `num_samples`: Number of text samples to process for distribution computation
- `buckets`: Number of buckets (feature dimension) for the hash distribution
- `max_workers`: Maximum number of parallel workers for processing
- `logger`: Logger instance for output and error reporting

Sources: [app/src/prep_artifacts.py:146-152]()

### Processing Workflow

The `run` method applies hash distribution computation to individual datasets:

```mermaid
flowchart LR
    A["HashDist.run()"] --> B["Read Dataset File"]
    B --> C["Sample Text Records"]
    C --> D["Compute Hashes"]
    D --> E["Count Hash Occurrences"]
    E --> F["Distribute into Buckets"]
    F --> G["Save Distribution"]
```

For each dataset, the process likely involves:
1. Reading text from the specified datafile
2. Sampling a subset of records (defined by `num_samples`)
3. Computing hash values for text elements
4. Distributing these values across predefined buckets
5. Generating a statistical distribution profile
6. Saving this profile for use in subsequent pipeline stages

Sources: [app/src/prep_artifacts.py:155-161]()

## Integration with Artifact Preparation Pipeline

The hash distribution computation is a key step in the artifact preparation workflow, positioned between data downloading and FastText classifier training.

```mermaid
flowchart TD
    subgraph "Artifact Preparation Pipeline"
        A["Download Datasets"] --> B["Compute Hash Distributions"]
        B --> C["Train FastText Classifier"]
    end

    subgraph "HashDist Processing"
        D["Create HashDist Instance"]
        D --> E["Process Wikipedia Data"]
        E --> F["Process OpenWebText Data"]
        F --> G["Process Books Data"]
        G --> H["Process CCNet Data"]
    end

    A -.-> D
    H -.-> C
```

The pipeline processes each dataset sequentially:

1. A `HashDist` instance is created with configuration parameters
2. The `run` method is called on each dataset file:
   - Wikipedia (`wikipedia.jsonl`)
   - OpenWebText (`openwebtext.jsonl`)
   - Books (`books.jsonl`)
   - CCNet (`ccnet.jsonl`)
3. These hash distributions are later used in FastText training

Sources: [app/src/prep_artifacts.py:146-161]()

## Code Implementation Details

In the `prep_artifacts.py` script, hash distribution computation occurs after all datasets have been downloaded:

```python
# compute hash distributions
hash_dist = HashDist(
    artifacts_dir=artifacts_dir,
    num_samples=num_samples,
    buckets=dsir_feature_dim,
    max_workers=max_workers,
    logger=logger
)

# compute hash distribution for each dataset
for obj in [wikipedia, openwebtext, books, ccnet]:
    fp = obj.filepath
    
    if fp is None:
        continue
        
    hash_dist.run(lang=lang, datafile=fp, dataset=obj.dataset_name)
```

The `HashDist` object is created once and then applied to each dataset that was successfully downloaded. Note that datasets that weren't downloaded (resulting in `filepath` being `None`) are skipped.

Sources: [app/src/prep_artifacts.py:146-161]()

## Data Flow and Interaction

The following diagram illustrates how data flows from downloaders through the hash distribution computation and ultimately to FastText training:

```mermaid
flowchart LR
    subgraph "Downloaders"
        D1["CCNetDownloader"]
        D2["WikipediaDownloader"]
        D3["OpenWebTextDownloader"]
        D4["BooksDownloader"]
    end

    subgraph "Hash Distribution"
        HD["HashDist"]
        HD1["Process Wikipedia"]
        HD2["Process OpenWebText"]
        HD3["Process Books"]
        HD4["Process CCNet"]
    end

    subgraph "FastText Training"
        FT["FastTextTrainer"]
    end

    D1 -->|"ccnet.jsonl"| HD4
    D2 -->|"wikipedia.jsonl"| HD1
    D3 -->|"openwebtext.jsonl"| HD2
    D4 -->|"books.jsonl"| HD3
    
    HD1 --> |"wikipedia hash dist"| FT
    HD2 --> |"openwebtext hash dist"| FT
    HD3 --> |"books hash dist"| FT
    HD4 --> |"ccnet hash dist"| FT
```

Sources: [app/src/prep_artifacts.py:155-161](), [app/src/prep_artifacts.py:174-181]()

## Configuration Parameters

The hash distribution computation is configured via command line arguments in the artifact preparation script:

| Parameter | CLI Argument | Description |
|-----------|--------------|-------------|
| Number of samples | `--dsir_num_samples` | Controls how many text samples are processed for distribution computation |
| Feature dimension | `--dsir_feature_dim` | Number of buckets used in hash distribution |
| Maximum workers | `--max_workers` | Controls parallelization of hash distribution computation |

Example command (conceptual):
```
python prep_artifacts.py --dsir_num_samples=100000 --dsir_feature_dim=1024 --max_workers=16
```

Sources: [app/src/prep_artifacts.py:54-60](), [app/src/prep_artifacts.py:146-152]()

## Language-Specific Processing

The hash distribution computation is performed separately for each supported language. The language is specified via the `--lang` parameter and passed to the `HashDist.run()` method for each dataset.

This language-specific approach ensures that:
1. Hash distributions accurately reflect the characteristics of each language
2. Later stages (like FastText training) can build language-specific models
3. Downstream applications can leverage language-appropriate features

Sources: [app/src/prep_artifacts.py:161]()

## Summary

The Hash Distribution Computation system:
1. Takes downloaded text data from multiple sources
2. Computes statistical hash distributions for each dataset
3. Provides these distributions as inputs to the FastText training process
4. Operates on a per-language basis with configurable sampling and feature dimensions

This component plays a crucial role in characterizing dataset content and preparing it for effective language model training by providing statistical fingerprints of various text sources.

---

# Page: FastText Training

# FastText Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/artifacts/downloaders/ccnet_downloader.py](app/src/artifacts/downloaders/ccnet_downloader.py)
- [app/src/prep_artifacts.py](app/src/prep_artifacts.py)

</details>



This document describes the FastText classifier training process within the RedPajama-Data system, which represents the final step in the Artifact Preparation Pipeline. FastText training is crucial for quality filtering in the dataset preparation process, especially for distinguishing high-quality content from lower-quality web text.

For information about the previous steps in the pipeline, including data downloading and hash distribution computation, see [Hash Distribution Computation](#2.2) and [Data Downloaders](#2.1).

## Overview and Purpose

The FastText training component creates language-specific text classifiers that help filter and select high-quality content for language model training. The system uses different training strategies depending on the target language, with special handling for English versus non-English languages.

```mermaid
flowchart TD
    A["FastText Training Process"] --> B["Language Detection"]
    B --> C{"Language == 'en'?"}
    C -->|"Yes"| D["Create PALM Classifier"]
    C -->|"No"| E["Create Wikipedia Classifier"]
    
    D --> F["Use Wikipedia + Books + OpenWebText as target data"]
    E --> G["Use Wikipedia only as target data"]
    
    F --> H["Train FastText Model"]
    G --> H
    
    I["CCNet data"] --> H
    
    H --> J["Output: Trained FastText Classifier"]
```

Sources: [app/src/prep_artifacts.py:163-182]()

## Training Strategy by Language

The FastText training approach differs based on the language being processed:

| Language | Classifier Name | Target Data Sources |
|----------|----------------|----------------------|
| English ("en") | "palm" | Wikipedia + Books + OpenWebText |
| Non-English | "wikipedia" | Wikipedia only |

For all languages, CCNet data is used as the contrasting dataset against which the target data is compared.

Sources: [app/src/prep_artifacts.py:163-173]()

## FastTextTrainer Initialization

The `FastTextTrainer` is instantiated with several key parameters that control the training process:

```mermaid
classDiagram
    class FastTextTrainer {
        +artifacts_dir: str
        +ccnet_data: Path
        +target_data: List[Path]
        +target_name: str
        +samples_per_class: int
        +lang: str
        +run(logger)
    }
```

The trainer is initialized with the following parameters:
- `artifacts_dir`: Directory where artifacts are stored
- `ccnet_data`: Path to the CCNet data (used as negative examples)
- `target_data`: List of paths to target data sources (varies by language)
- `target_name`: Name of the classifier ("palm" for English, "wikipedia" for others)
- `samples_per_class`: Number of samples to use for classification training
- `lang`: The target language

Sources: [app/src/prep_artifacts.py:174-182]()

## Integration with the Artifact Preparation Pipeline

The FastText training represents the final stage in the artifact preparation pipeline. It relies on datasets downloaded and processed in previous steps:

```mermaid
flowchart LR
    A["Dataset Downloaders"] --> B["Downloaded Datasets"]
    B --> C["Hash Distribution Computation"]
    B --> D["FastText Training"]
    
    subgraph "Downloaders"
        A1["CCNetDownloader"]
        A2["WikipediaDownloader"]
        A3["OpenWebTextDownloader"]
        A4["BooksDownloader"]
    end
    
    A --> A1 & A2 & A3 & A4
    
    A1 --> B1["CCNet Data"]
    A2 --> B2["Wikipedia Data"]
    A3 --> B3["OpenWebText Data"]
    A4 --> B4["Books Data"]
    
    B1 & B2 & B3 & B4 --> B
    
    C --> D
    
    D --> E["Trained FastText Classifier"]
```

The trainer is invoked after all datasets are downloaded and processed, and after hash distributions have been computed. 

Sources: [app/src/prep_artifacts.py:107-182]()

## Data Flow in FastText Training

The FastText training component processes data from multiple sources to create a binary classifier:

```mermaid
flowchart TD
    A1["CCNet Data"] --> A["Negative Examples"]
    B1["Target Data<br>(Language-dependent)"] --> B["Positive Examples"]
    
    A --> C["FastTextTrainer.run()"]
    B --> C
    
    C --> D["Sample Balancing"]
    D --> E["Feature Extraction"]
    E --> F["Model Training"]
    F --> G["Model Evaluation"]
    G --> H["Trained FastText Model"]
```

The FastText model is trained to distinguish between high-quality content (from Wikipedia, Books, and/or OpenWebText) and web content (from CCNet). This allows the model to be used later for filtering web content to identify high-quality documents.

Sources: [app/src/prep_artifacts.py:163-182]()

## Language-Specific Data Selection

A key aspect of the FastText training process is the language-dependent selection of target data:

```mermaid
flowchart TD
    A["Language Input"] --> B{"lang == 'en'?"}
    
    B -->|"Yes"| C["target_name = 'palm'"]
    B -->|"No"| D["target_name = 'wikipedia'"]
    
    C --> E["target_data = [wikipedia, books, openwebtext]"]
    D --> F["target_data = [wikipedia]"]
    
    E --> G["FastTextTrainer"]
    F --> G
    
    H["ccnet_data"] --> G
    
    G --> I["Language-specific FastText Model"]
```

This approach recognizes the different data availability and quality across languages. For English, which has abundant high-quality data across multiple sources, the system builds a more comprehensive classifier. For other languages, Wikipedia serves as the primary high-quality reference.

Sources: [app/src/prep_artifacts.py:163-173]()

## Command-Line Interface Integration

The FastText training component is integrated into the main artifact preparation command-line interface, which handles parameters like:

- `--classifiers_num_samples`: Number of samples to use for classifier training
- `--lang`: Target language for processing
- `--artifacts_dir`: Directory where artifacts are stored

These parameters allow users to control the FastText training process as part of the overall artifact preparation pipeline.

Sources: [app/src/prep_artifacts.py:18-80]()

## Parallel Processing Considerations

The FastText trainer inherits the parallel processing capabilities of the overall system:

```mermaid
flowchart TD
    A["main()"] --> B["Parse Arguments"]
    B --> C["Configure max_workers"]
    C --> D["Run Downloaders"]
    D --> E["Compute Hash Distributions"]
    E --> F["Run FastTextTrainer"]
    
    subgraph "Parallel Processing"
        C1["max_workers = min(specified, CPU_count-2)"]
        C1 --> C2["Applied to all pipeline components"]
    end
    
    C --> C1
```

The system ensures efficient resource utilization by configuring the number of workers based on available CPU cores, which affects all pipeline components including the FastText training process.

Sources: [app/src/prep_artifacts.py:83-96]()

## Conclusion

The FastText training component represents a critical step in the RedPajama-Data preparation pipeline. By creating language-specific classifiers that can distinguish high-quality content from general web text, it enables effective filtering of training data for large language models. The component's design accommodates the varying data availability across languages and integrates with the parallel processing capabilities of the overall system.

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/artifacts/downloaders/ccnet_downloader.py](app/src/artifacts/downloaders/ccnet_downloader.py)
- [app/src/prep_artifacts.py](app/src/prep_artifacts.py)

</details>



This document details the command-line interface for the RedPajama-Data repository, focusing on how to execute the artifact preparation pipeline through command-line arguments. For information about the overall architecture and components, see [System Architecture](#4).

## Overview

The RedPajama-Data command-line interface primarily revolves around the `prep_artifacts.py` script, which serves as the main entry point for the artifact preparation pipeline. This script allows users to configure various aspects of the data preparation process including input sources, output destinations, processing parameters, and sampling configurations.

```mermaid
flowchart TD
    subgraph "Command Line Interface"
        A["prep_artifacts.py"]
        B["parse_arguments()"]
        C["main()"]
    end
    
    A --> B
    B --> C
    
    C --> D["Configure Resources"]
    D --> E["Download Datasets"]
    E --> F["Compute Hash Distributions"]
    F --> G["Train FastText Models"]
```

Sources: [app/src/prep_artifacts.py:1-203]()

## Command Line Arguments

The command-line interface provides numerous arguments that control different aspects of the artifact preparation pipeline. Below is a comprehensive list of available arguments, organized by category:

### Input and Output Arguments

| Argument | Description | Default |
|----------|-------------|---------|
| `--artifacts_dir` | Directory where artifacts of the pipeline are stored | None |
| `--cc_input` | Path to cc_net output listings file | None |
| `--cc_input_base_uri` | Base URL prefix for files in input (s3:// or file://) | None |
| `--cache_dir` | Huggingface cache directory | None |
| `--overwrite` | Flag to overwrite existing files | False |

### Processing Configuration

| Argument | Description | Default |
|----------|-------------|---------|
| `--lang` | Target language code (e.g., "en" for English) | None |
| `--max_workers` | Maximum number of worker processes | CPU count - 2 |
| `--endpoint_url` | S3 endpoint URL where the bucket is exposed | None |

### Sampling Parameters

| Argument | Description | Default |
|----------|-------------|---------|
| `--dsir_num_samples` | Number of samples to use for hash distribution computation | None |
| `--dsir_feature_dim` | Number of buckets (feature dimension) for hash distribution | None |
| `--classifiers_num_samples` | Number of samples to use for training classifiers | None |
| `--max_samples_per_book` | Maximum number of samples to extract from each book | None |
| `--max_paragraphs_per_book_sample` | Maximum paragraphs to include in each book sample | None |

Sources: [app/src/prep_artifacts.py:18-80]()

## Argument Flow Through System

The following diagram illustrates how command-line arguments flow through the system and affect different components:

```mermaid
flowchart LR
    subgraph "Command Arguments"
        artifacts_dir["--artifacts_dir"]
        cc_input["--cc_input"]
        cc_input_base_uri["--cc_input_base_uri"]
        lang["--lang"]
        max_workers["--max_workers"]
        endpoint_url["--endpoint_url"]
        dsir_params["--dsir_* params"]
        classifier_params["--classifiers_* params"]
        book_params["--max_* book params"]
    end
    
    subgraph "Downloaders"
        CCNet["CCNetDownloader"]
        Wikipedia["WikipediaDownloader"]
        OpenWebText["OpenWebTextDownloader"]
        Books["BooksDownloader"]
    end
    
    subgraph "Processors"
        HashDist["HashDist"]
        FastText["FastTextTrainer"]
    end
    
    artifacts_dir --> CCNet
    artifacts_dir --> HashDist
    artifacts_dir --> FastText
    
    cc_input --> CCNet
    cc_input_base_uri --> CCNet
    endpoint_url --> CCNet
    
    lang --> CCNet
    lang --> Wikipedia
    lang --> OpenWebText
    lang --> Books
    lang --> HashDist
    lang --> FastText
    
    max_workers --> CCNet
    max_workers --> HashDist
    
    dsir_params --> HashDist
    classifier_params --> FastText
    book_params --> Books
```

Sources: [app/src/prep_artifacts.py:83-184](), [app/src/artifacts/downloaders/ccnet_downloader.py:16-142]()

## Component-Specific Arguments

Each downloader component uses specific subsets of the command-line arguments. The mapping between arguments and components is shown below:

```mermaid
classDiagram
    class prep_artifacts_CLI {
        +parse_arguments()
        +main()
    }
    
    class CCNetDownloader {
        +artifacts_dir
        +cc_input
        +cc_input_base_uri
        +lang
        +num_samples
        +max_workers
        +endpoint_url
    }
    
    class WikipediaDownloader {
        +lang
        +out_dir (from artifacts_dir)
        +overwrite
        +cache_dir
        +max_samples
    }
    
    class OpenWebTextDownloader {
        +lang
        +out_dir (from artifacts_dir)
        +overwrite
        +cache_dir
        +max_samples
    }
    
    class BooksDownloader {
        +lang
        +out_dir (from artifacts_dir)
        +overwrite
        +cache_dir
        +max_samples
        +max_paragraphs_per_sample
        +max_samples_per_book
    }
    
    class HashDist {
        +artifacts_dir
        +num_samples
        +buckets (from dsir_feature_dim)
        +max_workers
    }
    
    class FastTextTrainer {
        +artifacts_dir
        +ccnet_data
        +target_data
        +target_name
        +samples_per_class
        +lang
    }
    
    prep_artifacts_CLI --> CCNetDownloader: passes args
    prep_artifacts_CLI --> WikipediaDownloader: passes args
    prep_artifacts_CLI --> OpenWebTextDownloader: passes args
    prep_artifacts_CLI --> BooksDownloader: passes args
    prep_artifacts_CLI --> HashDist: passes args
    prep_artifacts_CLI --> FastTextTrainer: passes args
```

Sources: [app/src/prep_artifacts.py:112-182](), [app/src/artifacts/downloaders/ccnet_downloader.py:26-51]()

## Execution Flow

When running the command-line interface, the following sequence of operations is executed:

1. Parse command-line arguments
2. Configure logging
3. Download datasets:
   - CCNet data
   - Wikipedia data
   - OpenWebText data
   - Books data
4. Compute hash distributions for each dataset
5. Train FastText classifier:
   - For English: using Wikipedia, Books, and OpenWebText
   - For other languages: using only Wikipedia

```mermaid
sequenceDiagram
    participant User
    participant CLI as "Command Line Interface"
    participant CCNet as "CCNetDownloader"
    participant Wiki as "WikipediaDownloader"
    participant OWT as "OpenWebTextDownloader"
    participant Books as "BooksDownloader"
    participant Hash as "HashDist"
    participant FT as "FastTextTrainer"
    
    User->>CLI: Execute with arguments
    CLI->>CLI: Parse arguments
    CLI->>CLI: Configure logger
    
    CLI->>CCNet: Initialize with args
    CLI->>CCNet: run(logger)
    CCNet-->>CLI: Return filepath
    
    CLI->>Wiki: Initialize with args
    CLI->>Wiki: run(logger)
    Wiki-->>CLI: Return filepath
    
    CLI->>OWT: Initialize with args
    CLI->>OWT: run(logger)
    OWT-->>CLI: Return filepath
    
    CLI->>Books: Initialize with args
    CLI->>Books: run(logger)
    Books-->>CLI: Return filepath
    
    CLI->>Hash: Initialize with args
    
    loop For each dataset
        CLI->>Hash: run(lang, datafile, dataset_name)
    end
    
    CLI->>FT: Initialize with args
    CLI->>FT: run(logger)
    
    CLI-->>User: Finish preparation
```

Sources: [app/src/prep_artifacts.py:83-184]()

## Common Usage Examples

### Basic Usage for English Language

```bash
python app/src/prep_artifacts.py \
  --artifacts_dir /path/to/artifacts \
  --cc_input /path/to/ccnet_listings.txt \
  --cc_input_base_uri file:///path/to/ccnet/data \
  --lang en \
  --dsir_num_samples 10000 \
  --dsir_feature_dim 1000 \
  --classifiers_num_samples 10000
```

### Using S3 for CCNet Data

```bash
python app/src/prep_artifacts.py \
  --artifacts_dir /path/to/artifacts \
  --cc_input /path/to/ccnet_listings.txt \
  --cc_input_base_uri s3://bucket-name/path/to/ccnet \
  --endpoint_url https://s3-endpoint.example.com \
  --lang en \
  --dsir_num_samples 10000 \
  --dsir_feature_dim 1000 \
  --classifiers_num_samples 10000
```

### Controlling Parallelism and Book Sampling

```bash
python app/src/prep_artifacts.py \
  --artifacts_dir /path/to/artifacts \
  --cc_input /path/to/ccnet_listings.txt \
  --cc_input_base_uri file:///path/to/ccnet/data \
  --lang en \
  --max_workers 16 \
  --max_samples_per_book 5 \
  --max_paragraphs_per_book_sample 20 \
  --dsir_num_samples 10000 \
  --dsir_feature_dim 1000 \
  --classifiers_num_samples 10000
```

Sources: [app/src/prep_artifacts.py:187-202]()

## Environment Variables

The system also uses some environment variables that can affect the operation of the command-line interface:

- `PYTHONHASHSEED`: Used to ensure reproducible hash functions for data processing
- `AWS_ACCESS_KEY_ID` and `AWS_SECRET_ACCESS_KEY`: Used for S3 authentication when accessing S3 buckets

Sources: [app/src/prep_artifacts.py:109](), [app/src/artifacts/downloaders/ccnet_downloader.py:155-160]()

## Output Structure

After running the artifact preparation pipeline, the following directory structure is created under the specified `artifacts_dir`:

```
artifacts_dir/
├── datasets/
│   └── {lang}/
│       ├── ccnet/
│       │   └── ccnet.jsonl
│       ├── wikipedia/
│       │   └── wikipedia.jsonl
│       ├── openwebtext/
│       │   └── openwebtext.jsonl
│       └── books/
│           └── books.jsonl
├── hash_dist/
│   └── {lang}/
│       ├── ccnet.npz
│       ├── wikipedia.npz
│       ├── openwebtext.npz
│       └── books.npz
└── logs/
    └── {lang}_artifacts@{timestamp}.log
```

Sources: [app/src/prep_artifacts.py:98-104](), [app/src/prep_artifacts.py:48-52]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/artifacts/downloaders/ccnet_downloader.py](app/src/artifacts/downloaders/ccnet_downloader.py)
- [app/src/prep_artifacts.py](app/src/prep_artifacts.py)

</details>



This document provides a detailed explanation of the RedPajama-Data system architecture, including how components interact, how data flows through the system, and the design patterns implemented to handle large-scale data processing efficiently. This page focuses on the overall system structure and interactions between major components.

For information about the Artifact Preparation Pipeline specifically, see [Artifact Preparation Pipeline](#2). For details on Command Line Interface usage, see [Command Line Interface](#3).

## High-Level Architecture Overview

The RedPajama-Data system is designed to prepare large-scale datasets for language model training. The system architecture follows a modular approach with specialized components for different aspects of data processing.

```mermaid
flowchart TD
    subgraph "RedPajama-Data System"
        A["prep_artifacts.py"] --> |"orchestrates"| B["Data Acquisition"]
        A --> |"coordinates"| C["Data Processing"]
        A --> |"manages"| D["Model Training"]
        
        B --> B1["CCNetDownloader"]
        B --> B2["WikipediaDownloader"]
        B --> B3["OpenWebTextDownloader"]
        B --> B4["BooksDownloader"]
        
        C --> C1["HashDist"]
        
        D --> D1["FastTextTrainer"]
        
        C1 --> D1
        B1 --> C1
        B2 --> C1
        B3 --> C1
        B4 --> C1
    end
```

The system is structured around a central orchestration script that coordinates the operation of specialized downloader components, processing utilities, and model training modules.

Sources: [app/src/prep_artifacts.py:83-184]()

## Component Interaction Model

The RedPajama-Data system uses a modular design pattern where specialized components implement consistent interfaces, allowing the main script to interact with them uniformly.

```mermaid
classDiagram
    class "prep_artifacts.main()" {
        +Orchestrates download and processing workflows
        +Manages multiprocessing resources
        +Coordinates language-specific processing
    }
    
    class "Downloader Interface" {
        +dataset_name: str
        +run(logger)
        +filepath: Path
    }
    
    class "CCNetDownloader" {
        +dataset_name = "ccnet"
        +run(logger)
        +filepath: Path
        -_load_snapshot()
        -_writer_worker()
    }
    
    class "WikipediaDownloader" {
        +dataset_name = "wikipedia"
        +run(logger)
        +filepath: Path
    }
    
    class "OpenWebTextDownloader" {
        +dataset_name = "openwebtext"
        +run(logger)
        +filepath: Path
    }
    
    class "BooksDownloader" {
        +dataset_name = "books"
        +run(logger)
        +filepath: Path
    }
    
    class "HashDist" {
        +run(lang, datafile, dataset)
    }
    
    class "FastTextTrainer" {
        +run(logger)
    }
    
    "Downloader Interface" <|.. "CCNetDownloader"
    "Downloader Interface" <|.. "WikipediaDownloader"
    "Downloader Interface" <|.. "OpenWebTextDownloader"
    "Downloader Interface" <|.. "BooksDownloader"
    
    "prep_artifacts.main()" --> "CCNetDownloader": creates
    "prep_artifacts.main()" --> "WikipediaDownloader": creates
    "prep_artifacts.main()" --> "OpenWebTextDownloader": creates
    "prep_artifacts.main()" --> "BooksDownloader": creates
    "prep_artifacts.main()" --> "HashDist": creates
    "prep_artifacts.main()" --> "FastTextTrainer": creates
```

The diagram illustrates how the main orchestration function interacts with the various components. Each downloader implements a common interface with `run()` and `filepath` methods, allowing the main script to treat them consistently despite their different underlying implementations.

Sources: [app/src/prep_artifacts.py:83-184](), [app/src/artifacts/downloaders/ccnet_downloader.py:16-22](), [app/src/artifacts/downloaders/ccnet_downloader.py:55-57]()

## Data Flow Architecture

The RedPajama-Data system processes data through a series of stages, from source acquisition to final output. The following diagram illustrates how data flows through the system:

```mermaid
flowchart LR
    subgraph "Input Sources"
        CC[("Common Crawl\nData")]
        Wiki[("Wikipedia\nDumps")]
        OWT[("OpenWebText\nCorpus")]
        Books[("Books\nCorpus")]
    end
    
    subgraph "Downloaders"
        CCD["CCNetDownloader.run()"]
        WikiD["WikipediaDownloader.run()"]
        OWTD["OpenWebTextDownloader.run()"]
        BooksD["BooksDownloader.run()"]
    end
    
    subgraph "Processors"
        HD["HashDist.run()"]
        FT["FastTextTrainer.run()"]
    end
    
    subgraph "Outputs"
        JSONL["Dataset JSONL Files"]
        HASH["Hash Distribution Files"]
        MODEL["FastText Classifier Models"]
    end
    
    CC --> CCD
    Wiki --> WikiD
    OWT --> OWTD
    Books --> BooksD
    
    CCD --> |"ccnet.jsonl"| JSONL
    WikiD --> |"wikipedia.jsonl"| JSONL
    OWTD --> |"openwebtext.jsonl"| JSONL
    BooksD --> |"books.jsonl"| JSONL
    
    JSONL --> HD
    HD --> HASH
    
    JSONL --> FT
    FT --> MODEL
```

This data flow architecture demonstrates how raw data from various sources is processed through specialized downloaders, then combined for downstream processing tasks like hash distribution computation and FastText classifier training.

Sources: [app/src/prep_artifacts.py:107-181]()

## Parallel Processing Architecture

The RedPajama-Data system employs sophisticated parallel processing to handle large-scale data efficiently. It uses Python's multiprocessing module to distribute work across multiple CPU cores.

```mermaid
flowchart TD
    subgraph "CCNetDownloader.run()"
        MP["multiprocessing.Manager()"]
        Queue["mp.Queue(maxsize=128*n_workers)"]
        Writer["writer_proc (mp.Process)"]
        Pool["Pool(processes=n_workers)"]
        
        MP --> Queue
        Queue --> Writer
        
        subgraph "Parallel Tasks"
            direction LR
            T1["_load_snapshot(snapshot_1)"]
            T2["_load_snapshot(snapshot_2)"]
            T3["_load_snapshot(snapshot_n)"]
        end
        
        Pool --> T1
        Pool --> T2
        Pool --> T3
        
        T1 --> |"data"| Queue
        T2 --> |"data"| Queue
        T3 --> |"data"| Queue
        
        Writer --> |"writes to"| Output["ccnet.jsonl"]
    end
```

The diagram shows the parallel processing architecture implemented in the CCNetDownloader component. It creates a pool of worker processes to load data from different snapshots concurrently, while a dedicated writer process consumes from a shared queue and writes the data to disk.

Sources: [app/src/artifacts/downloaders/ccnet_downloader.py:101-136](), [app/src/artifacts/downloaders/ccnet_downloader.py:197-220]()

## Process Management and Resource Allocation

The system implements intelligent resource management to ensure efficient utilization of computational resources without overwhelming the host system.

```mermaid
flowchart LR
    subgraph "Resource Allocation"
        direction TB
        Args["max_workers argument"] --> |"if provided"| UserSpec["User-specified workers"]
        Args --> |"if not provided"| AutoCPU["auto: cpu_count() - 2"]
        
        UserSpec --> Limit["min(max_workers, cpu_count() - 2)"]
        AutoCPU --> |"already limited"| FinalWorkers["Final worker count"]
        Limit --> FinalWorkers
    end
    
    FinalWorkers --> MP["Used in multiprocessing.Pool()"]
    FinalWorkers --> CCNet["CCNetDownloader._parallel_readers"]
    FinalWorkers --> HashDist["HashDist.max_workers"]
```

The diagram illustrates how the system determines the number of worker processes to use. It intelligently defaults to using all available CPU cores minus two (to leave resources for the operating system), but allows user override while still enforcing reasonable limits.

Sources: [app/src/prep_artifacts.py:90-93](), [app/src/artifacts/downloaders/ccnet_downloader.py:42-45]()

## Data Sampling and Distribution Strategy

The system implements a sophisticated data sampling strategy, particularly for Common Crawl data, to ensure balanced representation across different quality tiers and time periods.

```mermaid
flowchart TD
    subgraph "CCNetDownloader._load_snapshot()"
        Input["Input URIs"] --> Split["Split by Quality Tier"]
        
        Split --> Head["Head URIs (highest quality)"]
        Split --> Middle["Middle URIs (medium quality)"]
        Split --> Tail["Tail URIs (lowest quality)"]
        
        Head --> |"10% of samples"| SH["Sample from Head"]
        Middle --> |"20% of samples"| SM["Sample from Middle"]
        Tail --> |"70% of samples"| ST["Sample from Tail"]
        
        SH --> Queue["data_queue"]
        SM --> Queue
        ST --> Queue
    end
```

The CCNetDownloader implements a sophisticated balancing strategy that categorizes Common Crawl data into quality tiers (head, middle, and tail) and samples from each tier proportionally to ensure a representative dataset.

Sources: [app/src/artifacts/downloaders/ccnet_downloader.py:139-195]()

## Language-Specific Processing Logic

The system adapts its processing approach based on the target language, with special handling for English versus other languages.

```mermaid
flowchart TB
    subgraph "Language-Specific Processing"
        Lang["lang parameter"] --> Cond{"lang == 'en'?"}
        
        Cond --> |"Yes"| English["English Processing"]
        Cond --> |"No"| Other["Other Language Processing"]
        
        English --> |"target_name = 'palm'"| TargetEN["Target: palm"]
        English --> |"target_data = [wikipedia, books, openwebtext]"| DataEN["Use multiple data sources"]
        
        Other --> |"target_name = 'wikipedia'"| TargetOther["Target: wikipedia"]
        Other --> |"target_data = [wikipedia]"| DataOther["Use only Wikipedia"]
    end
    
    TargetEN --> FT["FastTextTrainer"]
    DataEN --> FT
    TargetOther --> FT
    DataOther --> FT
```

The system uses different training configurations based on the language. For English, it creates a "palm" classifier using data from Wikipedia, books, and OpenWebText. For other languages, it creates a "wikipedia" classifier using only Wikipedia data.

Sources: [app/src/prep_artifacts.py:163-172]()

## Key System Components

The RedPajama-Data system is composed of the following key components:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `prep_artifacts.py` | Main orchestration script | Coordinates all processing activities |
| `CCNetDownloader` | Processes Common Crawl data | Implements parallel processing with balanced sampling |
| `WikipediaDownloader` | Processes Wikipedia dumps | Extracts articles from Wikipedia XML dumps |
| `OpenWebTextDownloader` | Processes OpenWebText corpus | Handles web text extraction |
| `BooksDownloader` | Processes book corpus | Manages book text with paragraph sampling |
| `HashDist` | Computes hash distributions | Used for dataset fingerprinting |
| `FastTextTrainer` | Trains text classifiers | Creates language-specific classifiers |

The system uses a modular architecture where each component has a specific, well-defined role in the overall data preparation pipeline.

Sources: [app/src/prep_artifacts.py:7-14](), [app/src/prep_artifacts.py:107-181]()

## Component Configuration and Customization

The system is designed to be highly configurable through command-line arguments, allowing users to customize various aspects of data processing.

```mermaid
flowchart TD
    subgraph "Configuration Flow"
        CMD["Command Line Arguments"] --> Parser["parse_arguments()"]
        Parser --> Args["Parsed Arguments"]
        Args --> Main["main() function"]
        
        Main --> |"configures"| Downloaders["Downloader Components"]
        Main --> |"configures"| HashDist["Hash Distribution"]
        Main --> |"configures"| FastText["FastText Training"]
    end
```

The system uses a centralized argument parsing mechanism to configure all aspects of processing, from the number of worker processes to the sampling parameters for different data sources.

Sources: [app/src/prep_artifacts.py:18-80](), [app/src/prep_artifacts.py:187-202]()

---

# Page: Parallel Processing Model

# Parallel Processing Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/artifacts/downloaders/ccnet_downloader.py](app/src/artifacts/downloaders/ccnet_downloader.py)
- [app/src/prep_artifacts.py](app/src/prep_artifacts.py)

</details>



## Purpose and Scope

This document describes the parallel processing architecture implemented in RedPajama-Data to efficiently handle large-scale datasets. The system employs various parallel processing techniques to optimize data downloading, transformation, and analysis operations across multiple processing cores. For information about language-specific processing adaptations, see [Language-Specific Processing](#4.2).

Sources: [app/src/prep_artifacts.py:90-93](), [app/src/artifacts/downloaders/ccnet_downloader.py:7-8]()

## Worker Allocation Strategy

RedPajama-Data dynamically allocates processing resources based on the available system capabilities while ensuring system stability.

```mermaid
flowchart TD
    A["System CPU Detection"] --> B["Default: CPU Count - 2"]
    C["User-specified max_workers"] --> D["min(max_workers, CPU Count - 2)"]
    B --> E["Worker Allocation"]
    D --> E
    E --> F["CCNetDownloader Workers"]
    E --> G["HashDist Workers"]
```

The system determines the appropriate number of parallel workers through the following logic:
- If `max_workers` is not specified, it defaults to the system's CPU count minus 2 (reserving resources for system operations)
- If `max_workers` is specified, it uses the minimum of that value and CPU count minus 2
- This worker allocation is passed to components that support parallel processing, primarily the CCNetDownloader and HashDist components

Sources: [app/src/prep_artifacts.py:90-93](), [app/src/artifacts/downloaders/ccnet_downloader.py:42-45]()

## Producer-Consumer Architecture

The CCNetDownloader implements a producer-consumer architecture to efficiently process large volumes of data while maintaining memory efficiency.

```mermaid
flowchart LR
    subgraph "Producer Processes"
        P1["Snapshot Processor 1"]
        P2["Snapshot Processor 2"]
        P3["Snapshot Processor N"]
    end
    
    subgraph "Memory-Bounded Queue"
        Q["data_queue (maxsize=128×workers)"]
    end
    
    subgraph "Consumer Process"
        W["Writer Worker Process"]
    end
    
    P1 --> Q
    P2 --> Q
    P3 --> Q
    
    Q --> W
    W --> O["Output JSONL File"]
```

Key components of this architecture:
1. **Process Pool**: Creates multiple producer processes to load and process data snapshots concurrently
2. **Bounded Queue**: Uses a multiprocessing Queue with limited capacity (128 × number of workers) to prevent memory overflow
3. **Dedicated Writer Process**: A separate consumer process handles writing data to disk, preventing I/O bottlenecks

This design pattern prevents disk I/O operations from becoming a bottleneck while also ensuring that memory usage remains controlled despite processing large datasets in parallel.

Sources: [app/src/artifacts/downloaders/ccnet_downloader.py:102-109](), [app/src/artifacts/downloaders/ccnet_downloader.py:114-121](), [app/src/artifacts/downloaders/ccnet_downloader.py:197-220]()

## Data Partitioning for Balanced Processing

The CCNetDownloader implements a sophisticated data partitioning strategy to balance processing across snapshots and data quality tiers.

```mermaid
flowchart TD
    A["Input Listings"] --> B["Filter by Language"]
    B --> C["Partition by Snapshot ID"]
    
    C --> D["Process Snapshots in Parallel"]
    
    subgraph "Per-Snapshot Processing"
        E["Snapshot Data"] --> F["Partition into Quality Tiers"]
        F --> G1["Head (10% of samples)"]
        F --> G2["Middle (20% of samples)"]
        F --> G3["Tail (70% of samples)"]
        G1 --> H["Process Files Sequentially"]
        G2 --> H
        G3 --> H
        H --> I["Send to Data Queue"]
    end
    
    D --> |"For each snapshot"|E
```

The system partitions data in two dimensions:
1. **Temporal Partitioning**: Input files are grouped by snapshot ID (usually a date like "2022-05") to ensure chronological balance
2. **Quality Partitioning**: Within each snapshot, files are further divided into:
   - Head files (10% of allocated samples)
   - Middle files (20% of allocated samples)
   - Tail files (70% of allocated samples)

This approach ensures that the resulting dataset is balanced both temporally (across different time periods) and qualitatively (across different quality tiers of data).

Sources: [app/src/artifacts/downloaders/ccnet_downloader.py:88-99](), [app/src/artifacts/downloaders/ccnet_downloader.py:139-153](), [app/src/artifacts/downloaders/ccnet_downloader.py:171-195]()

## Parallel Processing Implementation Details

### Pool-Based Parallel Execution

The CCNetDownloader uses Python's `multiprocessing.Pool` class to process multiple snapshots concurrently:

```mermaid
classDiagram
    class Pool {
        +starmap(func, iterables)
    }
    
    class CCNetDownloader {
        -_load_snapshot(snapshot_id, input_uris, num_samples, data_queue)
        -_writer_worker(data_queue)
        +run(logger)
    }
    
    CCNetDownloader --> Pool : uses
    
    note for CCNetDownloader "_load_snapshot processes\none snapshot's data"
    note for Pool "Creates worker processes\nto execute function"
```

The `starmap` method of the `Pool` class executes the `_load_snapshot` function across multiple processes, with each process handling a different snapshot. This allows the system to process multiple data snapshots concurrently.

Sources: [app/src/artifacts/downloaders/ccnet_downloader.py:114-121](), [app/src/artifacts/downloaders/ccnet_downloader.py:139-195]()

### Writer Process Implementation

The writer process is implemented as a separate process that consumes data from a queue and writes it to disk:

```python
writer_proc = mp.Process(
    target=self._writer_worker, args=(data_queue,)
)
writer_proc.start()
```

The writer worker function:
1. Pulls data from the queue until it receives a termination signal (None)
2. Writes data to disk, flushing periodically to ensure data consistency
3. Provides progress feedback using tqdm

This approach prevents disk I/O from blocking data processing operations.

Sources: [app/src/artifacts/downloaders/ccnet_downloader.py:106-109](), [app/src/artifacts/downloaders/ccnet_downloader.py:197-220]()

## Parallel Processing in Other Components

### HashDist Parallel Processing

The HashDist component also leverages parallel processing for computing hash distributions:

```mermaid
flowchart LR
    HD["HashDist Class"] --> MWP["max_workers Parameter"]
    MWP --> PP["Parallel Processing Implementation"]
    PP --> HDCF["Hash Distribution Computation for Multiple Files"]
```

The HashDist component receives the same `max_workers` parameter as the CCNetDownloader, allowing it to perform hash distribution computations in parallel.

Sources: [app/src/prep_artifacts.py:146-151]()

## Synchronization and Resource Management

The RedPajama-Data system implements several mechanisms to manage resources and synchronize parallel operations:

1. **Queue-Based Communication**: Uses multiprocessing queues with size limits to prevent memory overflow
2. **Process Joining**: Ensures all processes complete their work before moving to the next stage
3. **Manager Shutdown**: Properly shuts down the multiprocessing manager to release resources

```python
# send kill signal to writer
data_queue.put_nowait(None)
writer_proc.join()
manager.shutdown()
```

This careful resource management ensures that the system can process large datasets efficiently without running into resource limitations.

Sources: [app/src/artifacts/downloaders/ccnet_downloader.py:135-137]()

## Parallel Processing Performance Considerations

The parallel processing model in RedPajama-Data balances several performance considerations:

| Consideration | Implementation | Benefit |
|---------------|----------------|---------|
| CPU Utilization | Dynamic worker allocation | Maximizes processing speed while maintaining system stability |
| Memory Usage | Bounded queues | Prevents memory overflow during parallel processing |
| I/O Bottlenecks | Dedicated writer process | Separates computation from I/O operations |
| Data Balance | Multi-dimensional partitioning | Ensures representative sampling across time periods and quality tiers |
| Resource Cleanup | Explicit process management | Prevents resource leaks and ensures clean shutdown |

These considerations ensure that the system can efficiently process large-scale datasets while maintaining system stability and data quality.

Sources: [app/src/prep_artifacts.py:90-93](), [app/src/artifacts/downloaders/ccnet_downloader.py:102-109](), [app/src/artifacts/downloaders/ccnet_downloader.py:135-137]()

---

# Page: Language-Specific Processing

# Language-Specific Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/artifacts/downloaders/ccnet_downloader.py](app/src/artifacts/downloaders/ccnet_downloader.py)
- [app/src/prep_artifacts.py](app/src/prep_artifacts.py)

</details>



This document describes how the RedPajama-Data system adapts its processing pipeline based on the target language being processed. Language-specific processing affects data selection, directory organization, file filtering, and classifier training approaches throughout the system.

## Overview

RedPajama-Data supports multilingual data processing with language-specific adaptations at several key points in the pipeline. The language is specified via the `lang` parameter and influences directory structure, data filtering, and model training strategies.

```mermaid
flowchart TD
    A["Language Parameter (--lang)"] --> B["Directory Structure"]
    A --> C["CCNet File Filtering"]
    A --> D["Classifier Training Strategy"]
    A --> E["Log File Naming"]
    
    D -->|"lang == 'en'"| D1["Use Wikipedia + Books + OpenWebText"]
    D -->|"lang != 'en'"| D2["Use Wikipedia only"]
    
    B --> F["artifacts/datasets/{lang}/"]
```

Sources: [app/src/prep_artifacts.py:46-48](), [app/src/prep_artifacts.py:163-172]()

## Language Parameter Usage

The `lang` parameter is central to language-specific processing and is passed throughout the system. It is specified as a command-line argument and determines:

1. Output directory structure
2. Filtering criteria for source files
3. Dataset composition for classifier training
4. Log file naming

```mermaid
classDiagram
    class prep_artifacts {
        +parse_arguments()
        +main(artifacts_dir, lang, ...)
    }
    
    class CCNetDownloader {
        -_lang: str
        +__ccnet_file_filter(fp: str)
        +run(logger)
    }
    
    class FastTextTrainer {
        -lang: str
        +run(logger)
    }
    
    class WikipediaDownloader {
        -lang: str
        +run(logger)
    }
    
    prep_artifacts --> CCNetDownloader: creates with lang
    prep_artifacts --> WikipediaDownloader: creates with lang
    prep_artifacts --> FastTextTrainer: creates with lang
```

Sources: [app/src/prep_artifacts.py:18-80](), [app/src/prep_artifacts.py:112-116](), [app/src/prep_artifacts.py:120-143]()

## Directory Structure and File Organization

The system organizes outputs in a language-specific directory structure. For every language, a dedicated directory is created under the artifacts directory:

```
artifacts/
└── datasets/
    └── {lang}/
        ├── ccnet/
        │   └── ccnet.jsonl
        ├── wikipedia/
        │   └── wikipedia.jsonl
        ├── openwebtext/
        │   └── openwebtext.jsonl
        └── books/
            └── books.jsonl
```

Log files are also named according to the language being processed:

```
artifacts/
└── logs/
    └── {lang}_artifacts@{timestamp}.log
```

Sources: [app/src/prep_artifacts.py:99-103](), [app/src/ccnet_downloader.py:48-50]()

## Language-Specific File Filtering

The CCNetDownloader implements language-specific filtering to ensure only files for the target language are processed. It filters files by checking if they start with the language code followed by an underscore.

```python
# CCNetDownloader.__ccnet_file_filter
if not Path(fp).name.startswith(f"{self._lang}_"):
    return False
```

This filtering ensures that only documents in the target language are included in the dataset, which is crucial for creating language-specific training data.

Sources: [app/src/ccnet_downloader.py:59-69]()

## Classifier Training Strategies

The system uses different strategies for training FastText classifiers depending on the language:

### English-Specific Strategy

For English (`lang == "en"`), the system uses a combination of three datasets:
- Wikipedia
- Books
- OpenWebText

This combined dataset is named "palm" and is used as the target data for classifier training.

### Non-English Strategy

For all other languages, the system uses only Wikipedia data as the target dataset for classifier training. The target name is set to "wikipedia" instead of "palm".

```mermaid
flowchart TD
    A["Language Check"] -->|"lang == 'en'"| B["English Strategy"]
    A -->|"lang != 'en'"| C["Non-English Strategy"]
    
    B --> D["Target Name: 'palm'"]
    B --> E["Target Data: Wikipedia + Books + OpenWebText"]
    
    C --> F["Target Name: 'wikipedia'"]
    C --> G["Target Data: Wikipedia only"]
    
    D --> H["FastTextTrainer"]
    E --> H
    F --> H
    G --> H
```

Sources: [app/src/prep_artifacts.py:163-182]()

## Data Flow Through System

The following diagram illustrates how data flows through the system with language-specific adaptations:

```mermaid
flowchart LR
    subgraph "Input"
        L["Language Parameter (--lang)"]
    end
    
    subgraph "Downloaders"
        D1["CCNetDownloader"]
        D2["WikipediaDownloader"]
        D3["OpenWebTextDownloader"]
        D4["BooksDownloader"]
    end
    
    subgraph "Language-Specific Processing"
        LD["Language Detection"]
        LF["Language Filtering"]
        LP["Language-specific Paths"]
    end
    
    subgraph "Classifier Training"
        CT1["English: palm classifier"]
        CT2["Non-English: wikipedia classifier"]
    end
    
    L --> D1
    L --> D2
    L --> D3
    L --> D4
    
    D1 --> LF
    D1 --> LP
    D2 --> LP
    D3 --> LP
    D4 --> LP
    
    LP --> CT1
    LP --> CT2
    
    L -->|"lang == 'en'"| CT1
    L -->|"lang != 'en'"| CT2
```

Sources: [app/src/prep_artifacts.py:111-182]()

## Implementation Details

### Language Parameter Handling

The language parameter (`lang`) is passed from the command line through `parse_arguments()` to the `main()` function:

```python
def main(artifacts_dir: str, cc_input: str, cc_input_base_uri: str,
         cache_dir: str, overwrite: bool, lang: str,
         # other parameters...
         ):
    # ...
    datasets_dir = Path(artifacts_dir) / "datasets" / f"{lang}"
    # ...
    logfile = Path(artifacts_dir) / f"logs/{lang}_artifacts@{timestamp}.log"
    # ...
    logger.info(f"Start preparing artifacts for {lang}")
```

Sources: [app/src/prep_artifacts.py:83-107]()

### CCNet Downloader Language Filtering

The CCNetDownloader uses the language parameter to filter source files:

```python
def __ccnet_file_filter(self, fp: str) -> bool:
    """ function to filter commoncrawl input files. """
    # we only keep files in the target language
    if not Path(fp).name.startswith(f"{self._lang}_"):
        return False
    # check extension
    if not fp.endswith(self.cc_ext):
        return False
    return True
```

Sources: [app/src/ccnet_downloader.py:59-69]()

### FastText Classifier Language Strategy

The system decides which datasets to use for FastText classifier training based on the language:

```python
if lang == "en":
    # compute fasttext palm classifier
    target_name = "palm"
    target_data = [
        wikipedia.filepath, books.filepath, openwebtext.filepath
    ]
else:
    # for non english languages, we use wikipedia as target
    target_name = f"wikipedia"
    target_data = [wikipedia.filepath]
```

Sources: [app/src/prep_artifacts.py:163-172]()

## Summary

Language-specific processing in RedPajama-Data ensures that:

1. Data is organized in language-specific directories
2. Only language-relevant files are processed
3. Language-appropriate datasets are used for classifier training
4. Models are trained with language-specific considerations

This approach allows the system to efficiently handle multiple languages while adapting its pipeline to the specific characteristics and available data for each language.