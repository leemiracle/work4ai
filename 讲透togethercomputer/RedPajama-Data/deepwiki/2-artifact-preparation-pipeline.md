<!-- source: DeepWiki mcp.deepwiki.com · repo togethercomputer/RedPajama-Data · page 2 Artifact Preparation Pipeline · fetched 2026-12-02 -->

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

