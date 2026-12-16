<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/deduplicate-text-datasets · page 1 Overview · fetched 2026-11-24 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/main.rs](src/main.rs)

</details>



This page provides an introduction to the `deduplicate-text-datasets` repository, which implements methods for removing duplicate content from large text datasets used for training language models. 

The repository contains a comprehensive toolkit for identifying and removing duplicated text sequences, which improves language model training efficiency and quality. For specific implementation details of deduplication techniques, see [Deduplication Techniques](#1.1). For information on system architecture, see [System Architecture](#2).

## What is Text Deduplication?

Text deduplication is the process of identifying and removing repeated content from datasets. When large text corpora are scraped from the internet, they often contain many instances of the same text sequences. These duplicates can cause several problems:

1. Inefficient training (models see the same content multiple times)
2. Potential memorization of repeated content
3. Biased model behavior toward frequently repeated text

The deduplication toolkit in this repository addresses these problems using two primary approaches:

- **ExactSubstr**: Finds and removes exact substring matches using suffix arrays
- **NearDup**: Identifies and clusters near-duplicate documents

Sources: [README.md:9-11](), [README.md:19-25]()

## System Overview

The deduplication system consists of a Rust core for performance-critical operations combined with Python utilities for data processing and orchestration.

### High-Level Architecture

```mermaid
flowchart TD
    subgraph "Deduplication System"
        RustCore["Rust Core (SuffixTable)"]
        PythonUtils["Python Utilities"]
        ShellScripts["Shell Scripts"]
        
        RustCore --> PythonUtils
        RustCore --> ShellScripts
        PythonUtils --> ShellScripts
    end
    
    subgraph "Deduplication Methods"
        ExactSubstr["ExactSubstr (Rust)"]
        NearDup["NearDup (Clusters)"]
        
        RustCore --> ExactSubstr
    end
    
    subgraph "Data Flow"
        RawData["Raw Dataset"]
        Preprocessed["Preprocessed Data"]
        SuffixArray["Suffix Array"]
        Duplicates["Duplicate Regions"]
        Deduplicated["Deduplicated Dataset"]
        
        RawData --> Preprocessed
        Preprocessed --> SuffixArray
        SuffixArray --> Duplicates
        Duplicates --> Deduplicated
        
        PythonUtils --> Preprocessed
        RustCore --> SuffixArray
        RustCore --> Duplicates
        PythonUtils --> Deduplicated
    end
```

Sources: [README.md:27-37](), [src/main.rs:16-47]()

### Core Components

The deduplication system consists of the following key components:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| Suffix Table | Efficient substring searching | Rust (`SuffixTable` in `table.rs`) |
| Rust Commands | Core deduplication operations | Rust (in `main.rs`) |
| Python Scripts | Dataset loading and processing | Python scripts in `scripts/` |
| Shell Scripts | End-to-end pipeline orchestration | Shell scripts in `scripts/` |

Sources: [src/main.rs:68-167](), [README.md:30-37]()

## Deduplication Pipeline

The end-to-end deduplication process follows these steps:

```mermaid
flowchart LR
    A["load_dataset.py"] --> B["make_suffix_array.py"]
    B --> C["self-similar"]
    C --> D["collect"]
    D --> E["finish_dedup_*.py"]
    
    subgraph "Python Components"
        A["load_dataset.py<br>Preprocess Data"]
        B["make_suffix_array.py<br>Create Suffix Array"]
        E["finish_dedup_*.py<br>Generate Final Dataset"]
    end
    
    subgraph "Rust Components"
        C["self-similar<br>Find Duplicates"]
        D["collect<br>Merge Duplicates"]
    end
```

Sources: [README.md:105-121](), [README.md:161-172]()

## Key Data Structures

The primary data structure in the system is the `SuffixTable`, which enables efficient string searching:

```mermaid
classDiagram
    class "SuffixTable" {
        +text: Cow~[u8]~
        +table: Cow~[u64]~
        +new(text)
        +contains(query)
        +positions(query)
    }
    
    class "Commands" {
        +Make
        +MakePart
        +CountOccurrences
        +SelfSimilar
        +AcrossSimilar
        +Merge
        +Collect
    }
    
    "Commands" --> "SuffixTable" : operates on
```

The suffix array is the fundamental data structure that enables efficient substring matching. It contains all suffixes of the input text in sorted order, allowing for logarithmic-time substring searching.

Sources: [src/main.rs:16-29](), [src/main.rs:77-166]()

## Handling Large Datasets

The system is designed to process datasets that exceed available memory by:

1. Splitting large datasets into manageable chunks
2. Processing chunks in parallel
3. Merging results efficiently

```mermaid
flowchart TD
    A["Large Dataset"] --> B{"Split into Chunks"}
    B --> C["Chunk 1"]
    B --> D["Chunk 2"]
    B --> E["..."]
    B --> F["Chunk N"]
    
    C --> G["make_part<br>Create Partial Suffix Array"]
    D --> H["make_part<br>Create Partial Suffix Array"]
    E --> I["make_part<br>Create Partial Suffix Array"]
    F --> J["make_part<br>Create Partial Suffix Array"]
    
    G --> K["merge<br>Combine Suffix Arrays"]
    H --> K
    I --> K
    J --> K
    
    K --> L["complete<br>Suffix Array"]
```

Sources: [src/main.rs:30-35](), [src/main.rs:579-620](), [src/main.rs:1212-1406]()

## Command Line Interface

The repository provides a command-line interface through the Rust binary with the following main commands:

1. **Make**: Create a suffix array for a dataset
2. **SelfSimilar**: Find repeated sequences within a dataset
3. **AcrossSimilar**: Find duplicate sequences between two datasets
4. **Collect**: Merge duplicate regions into byte ranges to remove

The Python and shell scripts provide higher-level interfaces to these commands for common use cases.

Sources: [src/main.rs:77-167](), [README.md:251-272]()

## Use Cases

The deduplication system supports several key use cases:

1. **Single File Deduplication**: Remove duplicates from a single text file
2. **Dataset Deduplication**: Remove duplicates from a structured dataset (e.g., TensorFlow datasets)
3. **Cross-Dataset Duplicate Detection**: Find text overlap between different datasets
4. **Duplicate Analysis**: Count and analyze duplicate content in datasets

The repository includes shell scripts for common use cases like dataset deduplication and single file deduplication.

Sources: [README.md:251-272](), [README.md:104-220]()

## Performance Considerations

The system is designed for performance with these characteristics:

1. Memory-efficient representation of large datasets
2. Parallel processing for compute-intensive operations
3. Streaming algorithms for processing data that exceeds memory
4. Efficient data structures (suffix arrays) for substring matching

For extremely large datasets (e.g., C4 at ~300GB), the documentation recommends a machine with many CPU cores (96 used in the paper), >600GB RAM, and >1TB disk space.

Sources: [README.md:31-34](), [src/main.rs:807-825]()

---

