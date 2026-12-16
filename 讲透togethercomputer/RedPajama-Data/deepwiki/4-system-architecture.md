<!-- source: DeepWiki mcp.deepwiki.com · repo togethercomputer/RedPajama-Data · page 4 System Architecture · fetched 2026-12-02 -->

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

