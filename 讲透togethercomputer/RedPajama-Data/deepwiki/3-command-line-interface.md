<!-- source: DeepWiki mcp.deepwiki.com · repo togethercomputer/RedPajama-Data · page 3 Command Line Interface · fetched 2026-12-02 -->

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

