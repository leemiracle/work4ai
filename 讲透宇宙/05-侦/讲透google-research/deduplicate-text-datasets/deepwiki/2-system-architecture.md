<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/deduplicate-text-datasets · page 2 System Architecture · fetched 2026-11-24 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/run_pipeline.sh](scripts/run_pipeline.sh)
- [src/main.rs](src/main.rs)

</details>



This document provides a high-level overview of the architecture of the deduplicate-text-datasets system, explaining the core components and how they interact to enable efficient text deduplication at scale. For information about specific deduplication techniques, see [Deduplication Techniques](#1.1). For detailed explanation of the suffix array implementation, see [Suffix Array Implementation](#2.1).

## Overview

The deduplicate-text-datasets system is designed to efficiently identify and remove duplicate text sequences in large language model training datasets. The architecture balances performance with memory efficiency, enabling deduplication of datasets ranging from a few gigabytes to hundreds of gigabytes in size.

### High-Level Architecture Diagram

```mermaid
graph TD
    subgraph "Core Components"
        A["Rust Core"] --- B["Python Scripts"]
        B --- C["Shell Scripts"]
    end
    
    subgraph "Deduplication Techniques"
        D["ExactSubstr"] --- E["NearDup"]
    end
    
    subgraph "Data Processing"
        F["Data Loading"] --- G["Suffix Array Creation"]
        G --- H["Duplicate Detection"]
        H --- I["Data Cleaning"]
    end
    
    A --- D
    B --- F
    B --- G
    B --- I
    C --- F
    C --- G
    C --- H
    C --- I
```

Sources: [src/main.rs:15-47](), [README.md:1-13]()

## Core Components

The system consists of three main component types:

1. **Rust Core**: Implements performance-critical operations, including suffix array construction and manipulation
2. **Python Scripts**: Handle dataset loading, preprocessing, and integration with machine learning workflows
3. **Shell Scripts**: Orchestrate the complete deduplication pipeline

### Command-Line Interface

The Rust implementation provides a command-line interface through a set of subcommands:

```mermaid
classDiagram
    class Commands {
        +Make
        +MakePart
        +CountOccurrences
        +SelfSimilar
        +AcrossSimilar
        +Merge
        +Collect
    }
    
    class Args {
        +command: Commands
    }
    
    Args --> Commands
```

Each command performs a specific operation in the deduplication pipeline:

| Command | Purpose |
|---------|---------|
| `Make` | Creates a suffix array for an entire file |
| `MakePart` | Creates a suffix array for a portion of a file |
| `CountOccurrences` | Counts occurrences of a specific substring |
| `SelfSimilar` | Finds duplicated substrings within a document |
| `AcrossSimilar` | Finds duplicates between two documents |
| `Merge` | Merges partial suffix arrays |
| `Collect` | Processes duplicate information into byte ranges |

Sources: [src/main.rs:70-167]()

## Deduplication Pipeline

The end-to-end process of deduplicating a dataset follows this flow:

```mermaid
flowchart LR
    A["Raw Dataset"] --> B["load_dataset.py"]
    B -->|"Preprocessed Data"| C["make_suffix_array.py"]
    C -->|"Suffix Array"| D["self-similar"]
    D -->|"Duplicate Regions"| E["collect"]
    E -->|"Byte Ranges to Remove"| F["finish_dedup_*.py"]
    F --> G["Deduplicated Dataset"]
    
    subgraph "Python Components"
        B
        C
        F
    end
    
    subgraph "Rust Components"
        D
        E
    end
```

Sources: [scripts/run_pipeline.sh:1-18](), [README.md:250-260]()

### 1. Data Loading

The `load_dataset.py` script loads a dataset and preprocesses it into a single file, with an optional tokenization step. The output is:
- A main file containing the concatenated dataset
- A size file recording document boundaries

Sources: [README.md:66-77]()

### 2. Suffix Array Creation

The `make_suffix_array.py` script creates a suffix array for the preprocessed dataset. For large datasets, this is done by:
1. Splitting the dataset into manageable chunks
2. Creating partial suffix arrays for each chunk in parallel
3. Merging the partial suffix arrays

Sources: [README.md:79-87](), [README.md:286-310]()

### 3. Duplicate Detection

The `self-similar` command identifies sequences of a given length that are repeated in the dataset:

```bash
cargo run self-similar --data-file <file> --length-threshold <length> --cache-dir <dir> --num-threads <threads>
```

This outputs information about duplicate sequences to the cache directory.

Sources: [README.md:113-122](), [src/main.rs:849-960]()

### 4. Collecting Duplicates

The `collect` command processes the duplicate information to produce byte ranges that should be removed:

```bash
cargo run collect --data-file <file> --cache-dir <dir> --length-threshold <length>
```

This outputs a list of byte ranges (start, end) that should be removed from the dataset.

Sources: [README.md:169-186](), [src/main.rs:1430-1526]()

### 5. Producing Deduplicated Datasets

Dataset-specific scripts (e.g., `finish_dedup_wiki40b.py`) apply the identified byte ranges to produce the final deduplicated dataset.

Sources: [README.md:221-247]()

## Data Structures

The primary data structure is the `SuffixTable`, which enables efficient substring searching:

```mermaid
classDiagram
    class SuffixTable {
        +Cow~[u8]~ text
        +Cow~[u64]~ table
        +new(text): SuffixTable
        +contains(query): bool
        +positions(query): Vec~usize~
        +into_parts(): (Cow~[u8]~, Vec~u64~)
    }
```

The system also uses several supporting data structures:

1. **TableStream**: For streaming suffix arrays from disk
2. **MergeState**: For merging sorted suffix arrays
3. **BinaryHeap**: For efficient merging of sorted lists

Sources: [src/main.rs:232-236](), [src/main.rs:1169-1185]()

## Parallel Processing Strategy

For large datasets that don't fit in memory, the system employs a parallel processing strategy:

```mermaid
graph TD
    A["Large Dataset"] --> B{"Split into Chunks"}
    B --> C["Chunk 1"]
    B --> D["Chunk 2"]
    B --> E["... Chunks ..."]
    B --> F["Chunk N"]
    
    C --> G["make_part"]
    D --> H["make_part"]
    E --> I["make_part"]
    F --> J["make_part"]
    
    G --> K["Partial Suffix Array 1"]
    H --> L["Partial Suffix Array 2"]
    I --> M["Partial Suffix Arrays ..."]
    J --> N["Partial Suffix Array N"]
    
    K --> O["merge"]
    L --> O
    M --> O
    N --> O
    
    O --> P["Complete Suffix Array"]
    
    subgraph "Parallel Processing"
        G
        H
        I
        J
    end
```

This approach allows the system to process datasets much larger than available memory by:
1. Processing data in manageable chunks
2. Utilizing multiple cores for parallel computation
3. Streaming data from disk when necessary

Sources: [src/main.rs:1213-1406](), [README.md:286-293]()

## Memory Management Techniques

The system employs several techniques to manage memory efficiently:

1. **Variable-Width Pointers**: Suffix array pointers are sized based on dataset size (32-bit for small datasets, 64-bit for large ones)
   ```rust
   // Calculate minimum number of bytes needed to address the entire dataset
   let ratio = ((text.len() as f64).log2()/8.0).ceil() as usize;
   ```

2. **Streaming I/O**: Data is streamed from disk using buffered readers
   ```rust
   struct TableStream {
       file: BufReader<File>,
       cache: [u8; 8],
       size_width: usize
   }
   ```

3. **Partial Processing**: Large suffix arrays are built and processed in parts

Sources: [src/main.rs:571-573](), [src/main.rs:232-236](), [src/main.rs:588-621]()

## File Formats and Data Flow

The system uses several file formats for intermediate and final data:

```mermaid
flowchart TD
    A[("Input Dataset")] --> B["load_dataset.py"]
    B --> C[("Preprocessed Dataset")]
    C --> D["make_suffix_array.py"]
    D --> E[("Suffix Array")]
    
    C --> F["self-similar"]
    E --> F
    F --> G[("Duplicate Information")]
    G --> H["collect"]
    H --> I[("Byte Ranges to Remove")]
    
    C --> J["finish_dedup_*.py"]
    I --> J
    J --> K[("Deduplicated Dataset")]
```

| File Type | Format | Purpose |
|-----------|--------|---------|
| Preprocessed Dataset | Raw bytes | Concatenated dataset for processing |
| Suffix Array (.table.bin) | Binary | Sorted array of pointers to suffixes |
| Duplicate Information | Binary | Lists of duplicate position pointers |
| Byte Ranges | Text | Start and end positions of regions to remove |

Sources: [README.md:126-138](), [src/main.rs:574-577]()

## Algorithm Complexity

The computational complexity of the key algorithms is as follows:

| Operation | Time Complexity | Space Complexity |
|-----------|----------------|-----------------|
| Suffix Array Construction | O(n) | O(n) |
| Substring Search | O(m log n) | O(m) |
| Self-Similar Search | O(n) | O(n) |
| Merge Operation | O(n log m) | O(n) |

Where n is the size of the dataset and m is the size of the query or number of parts to merge.

Sources: [src/main.rs:16-29](), [src/main.rs:1213-1216]()

## System Requirements and Scalability

The system's resource requirements scale with dataset size:

| Dataset Size | RAM Requirement | CPU Cores | Disk Space |
|--------------|----------------|-----------|------------|
| < 10GB | ~16GB | A few | ~3x dataset size |
| ~300GB (C4) | > 600GB | Many (96+) | > 1TB |

The system is designed to scale with available resources, with parallelization strategies that can take advantage of many CPU cores.

Sources: [README.md:32-34]()

## Conclusion

The deduplicate-text-datasets system provides a scalable and efficient architecture for deduplicating large text datasets. It combines high-performance Rust implementations with easy-to-use Python interfaces, making it suitable for integration with machine learning workflows.

The system is built around the suffix array data structure, which enables efficient string searching. It implements several strategies for handling large datasets, including parallelization, chunking, and streaming from disk.

For more detailed information about specific components, see the [Pipeline Components](#2.2) wiki page.

---

