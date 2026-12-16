# Page: Overview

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

# Page: Deduplication Techniques

# Deduplication Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/main.rs](src/main.rs)

</details>



This document explains the two main deduplication approaches implemented in the deduplicate-text-datasets repository: ExactSubstr and NearDup. These techniques identify and remove duplicate content from language model training datasets, which improves model quality, reduces memorization, and increases training efficiency.

For information about the overall system architecture, see [System Architecture](#2). For practical instructions on applying these techniques to your datasets, see [Usage Guides](#6).

## ExactSubstr Deduplication

ExactSubstr is an exact substring matching technique implemented in Rust that identifies and removes duplicated sequences of text within datasets. It uses suffix arrays to efficiently find and eliminate repetitive content.

### How ExactSubstr Works

ExactSubstr uses suffix arrays as its core data structure to locate duplicate substrings in text data. A suffix array is a data structure that contains all suffixes of a string in sorted order, enabling efficient substring searching.

**Suffix Array Construction and Deduplication Process**

```mermaid
flowchart TD
    A["Input Dataset"] --> B["Build Suffix Array"]
    B --> C["Find Self-Similar Sequences"]
    C --> D["Collect Duplicated Ranges"]
    D --> E["Remove Duplicated Content"]
    E --> F["Deduplicated Dataset"]
    
    subgraph "Rust Core Implementation"
        B
        C
        D
    end
    
    subgraph "Python Utilities"
        A
        E
        F
    end
```

The process follows these key steps:

1. **Dataset Preprocessing**: The raw dataset is preprocessed and prepared for suffix array construction
2. **Suffix Array Construction**: A suffix array is built for the entire dataset, enabling efficient string searching
3. **Self-Similar Sequence Detection**: The suffix array is used to identify sequences of a specified minimum length that appear multiple times in the dataset
4. **Duplicate Range Collection**: Overlapping duplicate sequences are merged into contiguous byte ranges
5. **Duplicate Removal**: The identified duplicate ranges are removed from the dataset to produce the deduplicated output

Sources: [src/main.rs:122-136](), [src/main.rs:849-959](), [src/main.rs:1430-1526]()

### Implementation Details

ExactSubstr's implementation centers around the `SuffixTable` data structure and several command-line operations that perform different stages of the deduplication process.

**Key Components of ExactSubstr**

```mermaid
classDiagram
    class SuffixTable {
        +Cow~[u8]~ text
        +Cow~[u64]~ table
        +new(text)
        +contains(query)
        +positions(query)
    }
    
    class Commands {
        +Make
        +MakePart
        +SelfSimilar
        +Collect
        +Merge
    }
    
    class DeduplicationProcess {
        +build_suffix_array()
        +find_duplicates()
        +collect_ranges()
        +remove_duplicates()
    }
    
    SuffixTable <-- Commands: "uses"
    Commands <-- DeduplicationProcess: "orchestrates"
```

The core components include:

1. **SuffixTable**: The fundamental data structure that implements the suffix array algorithm
2. **Commands**: A set of operations including:
   - `Make`: Create a suffix array for a dataset that fits in memory
   - `MakePart`: Create a suffix array for a portion of a dataset
   - `SelfSimilar`: Find duplicated sequences within a dataset
   - `Collect`: Convert duplicate sequences into byte ranges to remove
   - `Merge`: Combine partial suffix arrays for large datasets

3. **Parallelization Strategy**: For large datasets, ExactSubstr:
   - Divides the dataset into manageable chunks
   - Processes chunks in parallel using multiple threads
   - Merges results efficiently to handle datasets of any size

Sources: [src/main.rs:68-167](), [README.md:27-45]()

### Key Parameters

When using ExactSubstr, several parameters can be configured:

| Parameter | Description | Command Line Flag | Purpose |
|-----------|-------------|------------------|---------|
| Length threshold | Minimum length of duplicate sequences | `--length-threshold` | Controls granularity of deduplication |
| Frequency threshold | Minimum occurrences to count as duplicate | `--frequency-threshold` | Filters common but benign phrases |
| Cache directory | Where to store intermediate files | `--cache-dir` | Manages disk space for large datasets |
| Number of threads | Degree of parallelization | `--num-threads` | Optimizes performance for available hardware |

Sources: [src/main.rs:122-136](), [README.md:106-126]()

### Advantages and Limitations

**Advantages:**
- Identifies exact duplicates with 100% precision
- Scales to massive datasets through parallel processing and memory-efficient algorithms
- Can detect duplicates of any specified length threshold

**Limitations:**
- Only identifies exact matches, not paraphrased or semantically similar content
- May produce unnatural text boundaries when removing duplicates
- Requires two passes to effectively eliminate nested duplicates

Sources: [README.md:9-11](), [README.md:238-246]()

## NearDup Deduplication

NearDup is an approximate deduplication technique that identifies and clusters semantically similar documents, rather than focusing on exact substring matches.

### How NearDup Works

Unlike ExactSubstr, the NearDup implementation itself is not provided in the repository. Instead, pre-computed document clusters for several major datasets (C4, RealNews, Wiki-40B, and LM1B) are made available.

**Approximate NearDup Process**

```mermaid
flowchart TD
    A["Document Collection"] --> B["Document Embedding"]
    B --> C["Similarity Calculation"]
    C --> D["Document Clustering"]
    D --> E["Cluster Pruning"]
    E --> F["Deduplicated Corpus"]
    
    subgraph "Document Processing"
        A
        B
    end
    
    subgraph "Similarity Analysis"
        C
        D
    end
    
    subgraph "Deduplication"
        E
        F
    end
```

The process likely involves:
1. **Document Embedding**: Converting documents into numerical vector representations
2. **Similarity Calculation**: Computing pairwise similarity between document vectors
3. **Document Clustering**: Grouping similar documents into clusters
4. **Deduplication**: Retaining only one representative document from each cluster

Sources: [README.md:367-376]()

### Output Format

The NearDup results are provided as CSV files containing:

| Column | Description | Example |
|--------|-------------|---------|
| Document ID | URL or wikidata_id identifying the document | `https://example.com/article` |
| Deletion Flag | Boolean indicating if document was removed | `True` |
| Cluster ID | Group ID for near-duplicate documents | `cluster_12345` |

Documents with the same cluster ID are considered near-duplicates of each other.

Sources: [README.md:369-376]()

### Advantages and Limitations

**Advantages:**
- Identifies semantically similar content, not just exact matches
- Preserves document integrity by removing whole documents
- Better at detecting paraphrased or reformatted content

**Limitations:**
- Less precise than exact matching approaches
- Pre-computed results only available for specific datasets
- Users cannot easily run this approach on their own custom datasets

Sources: [README.md:367-376]()

## Comparing the Two Techniques

The two deduplication approaches serve complementary purposes and can be used separately or together depending on the use case.

| Characteristic | ExactSubstr | NearDup |
|----------------|-------------|---------|
| Match type | Exact substring matches | Semantically similar documents |
| Granularity | Character/token sequences | Entire documents |
| Implementation | Rust code (available in repo) | Pre-computed clusters only |
| Scalability | Highly scalable with parallel processing | N/A (pre-computed) |
| Memory requirements | Can process datasets larger than available RAM | N/A (pre-computed) |
| User control | Configurable parameters | None (fixed clusters) |

### When to Use Each Technique

- **Use ExactSubstr when**:
  - You need to remove exact repeated sequences within and across documents
  - You want to control the granularity of deduplication
  - You have access to sufficient computational resources

- **Use NearDup when**:
  - You want to eliminate semantically similar documents
  - You're working with one of the supported datasets (C4, RealNews, Wiki-40B, LM1B)
  - Document-level deduplication is more appropriate than substring deduplication

- **Use both techniques when**:
  - You want comprehensive deduplication at both document and substring levels
  - Maximum deduplication quality is needed for language model training

Sources: [README.md:9-11](), [README.md:367-376]()

## Impact on Language Model Training

According to the research behind these techniques, deduplicating training data:

- Makes language models less likely to memorize training examples
- Improves training efficiency by reducing redundant examples
- Can maintain or improve model perplexity despite using less training data

For optimal results, running ExactSubstr deduplication twice (to catch newly formed duplicates after the first pass) is recommended.

Sources: [README.md:9-11](), [README.md:238-246]()

---

# Page: System Architecture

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

# Page: Suffix Array Implementation

# Suffix Array Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main.rs](src/main.rs)
- [src/table.rs](src/table.rs)

</details>



This page documents the suffix array data structure implementation at the core of the text deduplication system. A suffix array is a critical component that enables efficient substring searching, which powers the system's ability to identify duplicate content in large text datasets.

For information about the overall deduplication pipeline, see [Pipeline Components](#2.2). For details on how suffix arrays are generated in practice, see [Suffix Array Generation](#5.2).

## What is a Suffix Array?

A suffix array is a sorted array of all suffixes of a text string. Instead of storing the actual suffixes (which would be memory-inefficient), the array stores indices pointing to the start of each suffix in the original text. By sorting these suffixes lexicographically, many string operations become dramatically faster, particularly substring searching.

```mermaid
flowchart LR
    subgraph "Text = banana"
        T0["b"] --- T1["a"] --- T2["n"] --- T3["a"] --- T4["n"] --- T5["a"]
    end

    subgraph "All Suffixes"
        S0["banana"] --- S1["anana"] --- S2["nana"] --- S3["ana"] --- S4["na"] --- S5["a"]
    end

    subgraph "Suffix Array"
        SA0["5"] --- SA1["3"] --- SA2["1"] --- SA3["0"] --- SA4["4"] --- SA5["2"]
    end

    T0 -.- S0
    T1 -.- S1
    T2 -.- S2
    T3 -.- S3
    T4 -.- S4
    T5 -.- S5

    S0 -.- |"sorted"| SA3
    S1 -.- |"sorted"| SA2
    S2 -.- |"sorted"| SA5
    S3 -.- |"sorted"| SA1
    S4 -.- |"sorted"| SA4
    S5 -.- |"sorted"| SA0
```

Sources: [src/main.rs:16-29](), [src/table.rs:41-50]()

## Core Data Structure

The `SuffixTable` struct is the central data structure for suffix arrays in the system:

```mermaid
classDiagram
    class SuffixTable {
        +Cow~[u8]~ text
        +Cow~[u64]~ table
        +new(text)
        +contains(query)
        +positions(query)
        +lcp_lens()
        +table()
        +text()
        +suffix(i)
    }
```

Key properties:
- `text`: The original text as a byte array
- `table`: The sorted array of suffix indices (each pointing to a position in `text`)

The `SuffixTable` provides a memory-efficient representation, as it only needs to store the original text plus an array of integer indices (typically 8 bytes per character).

Sources: [src/table.rs:86-90](), [src/table.rs:92-195]()

## Construction Algorithm

The suffix array is constructed using the SA-IS (Suffix Array Induced Sorting) algorithm, which runs in linear time (O(n)) and uses space proportional to the size of the alphabet (O(kn) where k is the alphabet size).

```mermaid
flowchart TD
    A["Input Text"] --> B["Compute Suffix Types"]
    B --> C["Find LMS Positions"]
    C --> D["Sort LMS Substrings"]
    D --> E["Name LMS Substrings"]
    E --> F{"All Names Unique?"}
    F -->|"Yes"| H["Induce Sort"]
    F -->|"No"| G["Recursively Construct\nSuffix Array of Names"]
    G --> H
    H --> I["Final Suffix Array"]

    subgraph "Legend"
        L1["LMS = Left-Most S-type suffix"]
    end
```

The SA-IS algorithm uses a "reduce and conquer" approach:
1. Classify each character as S-type (smaller) or L-type (larger)
2. Identify special suffixes called "LMS" (Left-Most S-type)
3. Sort these LMS suffixes and use them to recursively solve a smaller problem
4. Use the sorted LMS suffixes to induce the sorting of all suffixes

This approach is significantly faster than naive construction methods, which would require O(n² log n) time.

Sources: [src/table.rs:57-85](), [src/table.rs:391-586]()

## Handling Large Datasets

For datasets that don't fit entirely in memory, the system implements a partitioning and merging strategy:

```mermaid
flowchart TD
    A["Large Dataset"] --> B["Split into Chunks"]
    B --> C["Create Suffix Arrays\nfor Each Chunk"]
    C --> D["Merge Suffix Arrays"]
    D --> E["Complete Suffix Array"]
    
    subgraph "Memory-Efficient Processing"
        F["Stream Table from Disk"]
        G["Process in Linear Scans"]
        H["Avoid Random Access"]
    end
    
    E --- F
    F --- G
    G --- H
```

Key components:
1. **Partitioning**: The `MakePart` command ([src/main.rs:588-621]()) creates suffix arrays for portions of the text
2. **Merging**: The `Merge` command ([src/main.rs:1213-1406]()) combines these partial suffix arrays into a complete one
3. **Streaming**: Operations are designed to stream suffix array data from disk rather than requiring it all to be in memory

Sources: [src/main.rs:30-36](), [src/main.rs:588-621](), [src/main.rs:1213-1406]()

## Key Operations

### Substring Searching

The suffix array enables efficient substring searching through binary search, with O(m log n) time complexity (where m is the query length and n is the text length):

```mermaid
flowchart LR
    A["Binary Search\nFind First Occurrence"] --> B["Binary Search\nFind Last Occurrence"]
    B --> C["Return Count\nor Positions"]
    
    subgraph "Suffix Array"
        SA["Sorted Suffixes"]
    end
    
    A --> SA
    B --> SA
```

The implementation provides two main search methods:
- `contains`: Returns whether a substring exists in the text
- `positions`: Returns all positions where a substring occurs

Sources: [src/table.rs:217-307](), [src/main.rs:293-366](), [src/main.rs:368-440]()

### Searching Implementation

The searching algorithm works as follows:
1. Use binary search to find the first suffix in the sorted array that has the query as a prefix
2. Use another binary search to find the last such suffix
3. The range between these two positions gives all occurrences of the query

This approach is used in the `count_occurrences` and related functions, which are essential for identifying duplicate content.

```
Start: Binary search to find first match
   If none exists, return 0
End: Binary search to find first non-match after start
Return: end - start (number of occurrences)
```

Sources: [src/main.rs:293-366](), [src/main.rs:634-672]()

## Memory Optimization

The implementation includes several memory optimizations:

1. **Variable-width serialization**: The system uses only as many bytes as needed to represent suffix indices when storing to disk:

```mermaid
flowchart LR
    A["Determine Minimum\nBytes Needed"] --> B["Serialize with\nCalculated Width"]
    B --> C["Save to Disk"]
    
    subgraph "Examples"
        D["<4GB Text = 4 bytes/index"]
        E["<64GB Text = 6 bytes/index"]
        F["<16TB Text = 8 bytes/index"]
    end
```

2. **Buffer management**: When processing large files, data is read in chunks to maintain a small memory footprint
3. **In-memory vs. on-disk processing**: The system can switch between in-memory processing (faster) and disk-based processing (more memory efficient) depending on the dataset size

Sources: [src/main.rs:170-199](), [src/main.rs:550-580]()

## Integration with Deduplication Pipeline

The suffix array implementation serves as the foundation for text deduplication:

```mermaid
flowchart TD
    A["Raw Dataset"] --> B["Create Suffix Array"]
    B --> C["Find Self-Similar Regions"]
    C --> D["Collect Duplicate Ranges"]
    D --> E["Remove Duplicates"]
    
    subgraph "Suffix Array Usage"
        F["Binary Search for Matches"]
        G["Identify Common Substrings"]
        H["Track Duplicate Positions"]
    end
    
    C --- F
    F --- G
    G --- H
```

Key integration points:
1. **SelfSimilar command**: Uses the suffix array to find duplicate sequences within a dataset
2. **AcrossSimilar command**: Uses suffix arrays to find duplicates between two datasets
3. **Collect command**: Processes duplicate information to determine which ranges to remove

Sources: [src/main.rs:817-959](), [src/main.rs:985-1158](), [src/main.rs:1430-1526]()

## Performance Characteristics

The suffix array implementation offers the following performance characteristics:

| Operation | Time Complexity | Space Complexity |
|-----------|-----------------|------------------|
| Construction (SA-IS) | O(n) | O(kn) |
| Construction (Naive) | O(n² log n) | O(n) |
| Substring Search | O(m log n) | O(1) |
| Finding All Occurrences | O(m log n + occ) | O(occ) |
| LCP Computation | O(n) | O(n) |

Where:
- n = text length
- m = query length
- k = alphabet size
- occ = number of occurrences

The implementation makes careful tradeoffs between memory usage and processing speed, allowing it to efficiently handle large text datasets that are common in language model training.

Sources: [src/table.rs:53-84](), [src/main.rs:16-47]()

## Technical Notes

The suffix array implementation includes several technical details worth noting:

1. The implementation uses **u64** integers for suffix indices, allowing it to handle texts up to 2^64 bytes (18 exabytes)
2. The SA-IS algorithm implementation is adapted for byte-level operations rather than Unicode characters
3. LCP (Longest Common Prefix) arrays can be computed to analyze the degree of duplication
4. The codebase includes both a linear-time and a quadratic-time LCP computation algorithm

These technical choices ensure the system can efficiently handle the large-scale datasets commonly used in language model training.

Sources: [src/table.rs:16-30](), [src/table.rs:360-378]()

---

# Page: Pipeline Components

# Pipeline Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/deduplicate_single_file.sh](scripts/deduplicate_single_file.sh)
- [scripts/run_pipeline.sh](scripts/run_pipeline.sh)

</details>



This document details the key components of the deduplication pipeline in the deduplicate-text-datasets repository and how they interact with each other. It covers the flow of data through the pipeline from raw dataset loading to final deduplicated output. For information about the suffix array implementation specifically, see [Suffix Array Implementation](#2.1).

## Pipeline Overview

The deduplication pipeline consists of several components that work together to identify and remove duplicated content from text datasets. The pipeline processes data in a sequential manner, with each component building on the output of the previous one.

```mermaid
flowchart TD
    subgraph "Input"
        A["Raw Dataset"]
    end
    
    subgraph "Processing Pipeline"
        B["load_dataset.py"] --> C["make_suffix_array.py"]
        C --> D["self-similar (Rust)"]
        D --> E["collect (Rust)"]
        E --> F["finish_dedup_*.py"]
    end
    
    subgraph "Output"
        G["Deduplicated Dataset"]
    end
    
    A --> B
    F --> G
    
    subgraph "Intermediate Files"
        H["dataset.split"]
        I["dataset.split.size"]
        J["dataset.split.table.bin"]
        K["cache/dups_dataset_*"]
        L["cache/sizes_dataset_*"]
        M["dataset.split.remove.byterange"]
    end
    
    B --> H
    B --> I
    C --> J
    D --> K
    D --> L
    E --> M
    M --> F
```

**Diagram: High-Level Deduplication Pipeline Flow**

Sources: [scripts/run_pipeline.sh:1-18](), [README.md:250-260]()

## Core Components

### 1. Data Loading (load_dataset.py)

This component loads and preprocesses the input dataset, preparing it for deduplication.

**Functionality:**
- Loads datasets (supports TensorFlow datasets)
- Optionally tokenizes data using GPT-2 tokenizer
- Outputs the dataset as a single file with a companion size file

**Outputs:**
- `dataset.split`: The entire dataset concatenated into a single file
- `dataset.split.size`: Byte offsets where each individual training example begins

Sources: [README.md:66-79](), [scripts/run_pipeline.sh:10]()

### 2. Suffix Array Creation (make_suffix_array.py)

This component builds a suffix array for the dataset, which enables efficient substring searching.

**Functionality:**
- For small datasets: Creates a suffix array in a single operation
- For large datasets: Splits the dataset into chunks, creates suffix arrays for each chunk, and merges them

**Output:**
- `dataset.split.table.bin`: The suffix array for the dataset

```mermaid
flowchart LR
    A["dataset.split"] --> B["make_suffix_array.py"]
    B --> C["dataset.split.table.bin"]
    
    subgraph "Large Dataset Processing"
        D["make_part\n(Chunk 1)"] --> G["Partial Suffix Array 1"]
        E["make_part\n(Chunk 2)"] --> H["Partial Suffix Array 2"]
        F["make_part\n(Chunk N)"] --> I["Partial Suffix Array N"]
        
        G --> J["merge"]
        H --> J
        I --> J
        
        J --> K["Complete Suffix Array"]
    end
    
    B -.- D
    B -.- E
    B -.- F
```

**Diagram: Suffix Array Creation Process**

Sources: [README.md:80-88](), [scripts/run_pipeline.sh:12](), [README.md:286-312]()

### 3. Duplicate Detection (self-similar)

This Rust command finds all repeated substrings within the dataset that exceed a specified length threshold.

**Functionality:**
- Uses the suffix array to find repeated substrings
- Identifies sequences of length ≥ threshold that are repeated in the dataset
- Parallelizes the search process using multiple threads

**Outputs:**
- `cache/dups_dataset_*`: Lists of pointers to duplicate sequences
- `cache/sizes_dataset_*`: Sizes of duplicate clusters

Sources: [README.md:109-136](), [scripts/run_pipeline.sh:14]()

### 4. Duplicate Collection (collect)

This Rust command processes the identified duplicates and determines which byte ranges should be removed from the dataset.

**Functionality:**
- Merges overlapping duplicate sequences into contiguous ranges
- Determines which parts of the dataset should be removed
- Outputs byte ranges in the format `start_byte end_byte`

**Output:**
- A list of byte ranges to remove (typically saved as `dataset.split.remove.byterange`)

Sources: [README.md:162-171](), [scripts/run_pipeline.sh:16]()

### 5. Deduplication Output Processing (finish_dedup_*.py)

These scripts take the original dataset and the list of byte ranges to remove, and produce the final deduplicated dataset.

**Functionality:**
- For Wiki40B: `finish_dedup_wiki40b.py` creates a new TensorFlow dataset with duplicates removed
- For single files: `finish_single_file.py` creates a deduplicated version of the file

**Output:**
- The final deduplicated dataset

Sources: [README.md:214-227](), [scripts/deduplicate_single_file.sh:5]()

## Data Flow Between Components

```mermaid
sequenceDiagram
    participant LoadDataset as "load_dataset.py"
    participant MakeSuffixArray as "make_suffix_array.py"
    participant SelfSimilar as "self-similar (Rust)"
    participant Collect as "collect (Rust)"
    participant FinishDedup as "finish_dedup_*.py"
    
    Note over LoadDataset: Loads and processes the raw dataset
    LoadDataset->>MakeSuffixArray: dataset.split, dataset.split.size
    
    Note over MakeSuffixArray: Creates suffix array
    MakeSuffixArray->>SelfSimilar: dataset.split.table.bin
    
    Note over SelfSimilar: Identifies duplicate sequences
    SelfSimilar->>Collect: cache/dups_*, cache/sizes_*
    
    Note over Collect: Determines byte ranges to remove
    Collect->>FinishDedup: dataset.split.remove.byterange
    
    Note over FinishDedup: Removes duplicate content
    FinishDedup->>FinishDedup: Produces deduplicated dataset
```

**Diagram: Data Flow Sequence Between Pipeline Components**

Sources: [README.md:250-260](), [scripts/run_pipeline.sh:1-18]()

## Pipeline Execution Scripts

The repository provides two main scripts for executing the deduplication pipeline:

### 1. run_pipeline.sh

This script runs the entire deduplication pipeline for a dataset, automatically executing all the steps in sequence.

**Steps:**
1. Loads the dataset using `load_dataset.py`
2. Creates a suffix array using `make_suffix_array.py`
3. Finds duplicates using `self-similar`
4. Collects byte ranges to remove using `collect`

**Usage:**
```bash
bash scripts/run_pipeline.sh
```

Sources: [scripts/run_pipeline.sh:1-18](), [README.md:250-260]()

### 2. deduplicate_single_file.sh

This script provides a simplified interface for deduplicating a single file.

**Steps:**
1. Creates a suffix array for the file
2. Finds duplicates using `self-similar`
3. Collects byte ranges to remove using `collect`
4. Creates a deduplicated file using `finish_single_file.py`

**Usage:**
```bash
bash scripts/deduplicate_single_file.sh [source] [destination] [threshold] [num_cores]
```

Sources: [scripts/deduplicate_single_file.sh:1-6](), [README.md:264-270]()

## Advanced Component Options

The pipeline components offer several advanced options for specific use cases:

### 1. Finding Duplicates Between Documents

The `across-similar` Rust command identifies duplicates between two different documents.

**Usage:**
```bash
cargo run across-similar --data-file-1 [dataset1] --data-file-2 [dataset2] --length-threshold [bytes] --cache-dir [dir] --num-threads [N]
```

Sources: [README.md:324-340]()

### 2. Querying the Suffix Array

The `count_occurrences.py` script (which calls the `count-occurrences` Rust command) enables efficient querying of the suffix array.

**Usage:**
```bash
python3 scripts/count_occurrences.py --suffix [dataset] [--query string] [--query_file file]
```

Sources: [README.md:90-102](), [README.md:317-323]()

## Component Technical Details

```mermaid
classDiagram
    class LoadDataset {
        +load_dataset(data_dir, save_dir, name, split)
        +tokenize(text)
    }
    
    class MakeSuffixArray {
        +make_suffix_array(file_path)
        +parallel_make_suffix_array(file_path)
    }
    
    class SelfSimilar {
        +find_duplicates(data_file, length_threshold)
        +store_duplicates(cache_dir)
    }
    
    class Collect {
        +merge_duplicates(data_file, cache_dir)
        +output_byte_ranges()
    }
    
    class FinishDedup {
        +remove_duplicates(dataset, byte_ranges)
        +write_cleaned_dataset()
    }
    
    class SuffixTable {
        +text: bytes
        +table: Array
        +contains(query)
        +positions(query)
    }
    
    SuffixTable <-- MakeSuffixArray: creates
    SuffixTable <-- SelfSimilar: uses
    
    LoadDataset --> MakeSuffixArray: provides data
    MakeSuffixArray --> SelfSimilar: provides suffix array
    SelfSimilar --> Collect: provides duplicates
    Collect --> FinishDedup: provides byte ranges
```

**Diagram: Component Class Relationships**

Sources: [README.md:35-36](), [README.md:286-312]()

## Intermediate Data Formats

The pipeline components exchange data through several intermediate file formats:

| File Extension | Description | Created By | Used By |
|----------------|-------------|------------|---------|
| `.split` | The entire dataset concatenated into a single file | `load_dataset.py` | `make_suffix_array.py`, `self-similar` |
| `.split.size` | Byte offsets where each individual training example begins | `load_dataset.py` | `finish_dedup_*.py` |
| `.table.bin` | The suffix array for the dataset | `make_suffix_array.py` | `self-similar` |
| `dups_*` | Lists of pointers to duplicate sequences | `self-similar` | `collect` |
| `sizes_*` | Sizes of duplicate clusters | `self-similar` | `collect` |
| `.remove.byterange` | List of byte ranges to remove | `collect` | `finish_dedup_*.py` |

Sources: [README.md:77-79](), [README.md:86-87](), [README.md:128-136](), [README.md:169-171]()

## Memory and Performance Considerations

The pipeline is designed to handle large datasets efficiently:

1. **Memory Management:**
   - The suffix array construction can be parallelized for large datasets
   - The pipeline uses disk to store intermediate results to avoid excessive memory usage

2. **Parallelization:**
   - Many commands support a `--num-threads` parameter to utilize multiple CPU cores
   - Large datasets are processed in chunks that can be handled in parallel

3. **Optimization:**
   - The core deduplication algorithms are implemented in Rust for performance
   - The suffix array enables O(log n) search time for substrings

Sources: [README.md:31-36](), [README.md:286-293]()

## Common Usage Patterns

For most use cases, one of the two main scripts is sufficient:

1. **For TensorFlow Datasets:**
   ```bash
   bash scripts/run_pipeline.sh
   python3 scripts/finish_dedup_wiki40b.py --data_dir ~/tensorflow_datasets/ --save_dir /tmp/dedup --name wiki40b --split test --suffixarray_dir data --remove /tmp/wiki40b.test.remove.byterange
   ```

2. **For Single Files:**
   ```bash
   bash scripts/deduplicate_single_file.sh [source] [destination] [threshold] [num_cores]
   ```

Sources: [README.md:250-270]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [requirements-tf.txt](requirements-tf.txt)

</details>



This document provides comprehensive instructions for installing and setting up the deduplicate-text-datasets system. It covers installing both the Rust-based deduplication core and the Python utilities needed for dataset handling. For information about how to use the system after installation, see [Usage Guides](#6).

## Overview

The deduplicate-text-datasets system consists of two main components:
1. A Rust-based implementation of the ExactSubstr deduplication technique
2. Python scripts for dataset loading, processing, and integration

This installation guide will walk you through setting up both components and ensuring they work together properly.

```mermaid
flowchart TD
    subgraph "Installation Components"
        A["Rust Environment"] --- B["Python Environment"]
        A --- C["C Compiler (GCC)"]
        B --- D["Python Dependencies"]
        D --- E["TensorFlow Dependencies"]
        D --- F["General Dependencies"]
    end
    
    subgraph "Resulting System"
        G["Compiled Rust\nDeduplication Core"] --- H["Python Scripts"]
        G --- I["SuffixTable Implementation"]
        H --- J["Dataset Handling"]
        H --- K["Deduplication Pipeline"]
    end
    
    A --> G
    B --> H
    C --> G
```

Sources: [README.md:39-53]()

## System Requirements

The system requirements depend on the size of the datasets you plan to process:

| Dataset Size | RAM Requirements | CPU Cores | Disk Space | Notes |
|--------------|------------------|-----------|------------|-------|
| Small (<10GB) | ~16GB | Few cores | ~2x dataset size | Suitable for testing and small projects |
| Medium (10-100GB) | ~200GB | 16+ cores | ~3x dataset size | |
| Large (>100GB) | >600GB | 96+ cores recommended | >1TB | Required for datasets like C4 (~300GB) |

When setting up for large datasets, note that the suffix array construction and duplicate detection processes are designed to maximize parallelization. The system architecture allows for distributed processing across multiple cores.

Sources: [README.md:30-33]()

## Installing Rust Components

### Installing Rust

The core deduplication engine is implemented in Rust. To install Rust:

```bash
curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh
```

Follow the prompts to complete the installation. Once installed, restart your terminal or run `source $HOME/.cargo/env` to update your environment variables.

### Installing C Compiler

The Rust code depends on a C compiler for building certain components. On Ubuntu/Debian systems:

```bash
sudo apt-get install gcc
```

On other systems, ensure you have a compatible C compiler installed.

### Building the Rust Code

After cloning the repository, build the Rust code by running:

```bash
cargo build
```

This compiles the Rust implementation of the deduplication system, creating a binary that will be used by the Python scripts.

```mermaid
flowchart LR
    A["Install Rust"] --> B["Install GCC"]
    B --> C["Clone Repository"]
    C --> D["cargo build"]
    D --> E["Compiled Binary\n(target/debug/dedup_dataset)"]
    
    subgraph "Key Rust Components"
        F["SuffixTable\nsrc/table.rs"] --- G["Commands\nsrc/main.rs"]
    end
    
    E --> F
    E --> G
```

Sources: [README.md:39-45](), [Cargo.toml:1-16]()

## Installing Python Dependencies

Python is used for dataset loading, processing, and for the end-to-end deduplication pipeline.

### Basic Dependencies

Install the basic Python dependencies:

```bash
pip3 install numpy scipy sentencepiece
```

### TensorFlow Dependencies

Many of the scripts work with TensorFlow datasets. Install TensorFlow and related packages:

```bash
pip3 install -r requirements-tf.txt
```

This installs TensorFlow 2.9.0 and tensorflow-datasets 4.9.3, along with other required packages.

```mermaid
classDiagram
    class "Python Environment" {
        +load_dataset.py
        +make_suffix_array.py
        +count_occurrences.py
        +finish_dedup_wiki40b.py
    }
    
    class "Basic Dependencies" {
        +numpy
        +scipy
        +sentencepiece
    }
    
    class "TensorFlow Dependencies" {
        +tensorflow
        +tensorflow-datasets
        +tensorflow-estimator
        +tensorflow-metadata
    }
    
    "Python Environment" --> "Basic Dependencies" : requires
    "Python Environment" --> "TensorFlow Dependencies" : requires
```

Sources: [README.md:46-52](), [requirements-tf.txt:1-6]()

## Verifying Installation

To verify that your installation works correctly, you can run a simple end-to-end test:

1. Load a small dataset:
```bash
python3 scripts/load_dataset.py --data_dir ~/tensorflow_datasets --save_dir data --name wiki40b --split test
```

2. Create a suffix array for the dataset:
```bash
python3 scripts/make_suffix_array.py data/wiki40b.test
```

3. Test a simple query to ensure the suffix array works:
```bash
python3 scripts/count_occurrences.py --suffix data/wiki40b.test --query " on Tuesday"
```

If everything is working correctly, the last command should report the number of occurrences of the phrase " on Tuesday" in the wiki40b test dataset.

Sources: [README.md:68-100]()

## File System Configuration

For processing large datasets, you may need to increase the limit on the number of open files:

```bash
ulimit -Sn 1000000
```

This is recommended before running the `make_suffix_array.py` script on large datasets to prevent "too many open files" errors during parallel processing.

```mermaid
flowchart TD
    A["System Configuration"] --> B["Set ulimit\nfor open files"]
    A --> C["Ensure sufficient\ndisk space"]
    A --> D["Configure memory\nswap if needed"]
    
    subgraph "Affected Components"
        E["make_suffix_array.py"]
        F["self-similar command"]
        G["collect command"]
    end
    
    B --> E
    C --> E
    C --> F
    C --> G
    D --> F
```

Sources: [README.md:88]()

## Managing Memory Usage

For large datasets, memory usage is a critical concern. The system is designed to handle datasets that may not fit entirely in memory by:

1. **Chunking**: The suffix array construction splits large files into manageable chunks
2. **Parallel Processing**: Processing chunks in parallel to maximize throughput
3. **Merging**: Combining partial results efficiently

The system architecture allows for processing datasets of virtually any size, limited only by available disk space.

```mermaid
flowchart LR
    A["Large Dataset"] --> B{"Split into Chunks"}
    B --> C["Chunk 1"]
    B --> D["Chunk 2"]
    B --> E["..."]
    B --> F["Chunk N"]
    
    C --> G["Process Chunk 1"]
    D --> H["Process Chunk 2"]
    E --> I["..."]
    F --> J["Process Chunk N"]
    
    G --> K["Partial Result 1"]
    H --> L["Partial Result 2"]
    I --> M["..."]
    J --> N["Partial Result N"]
    
    K --> O["Merge Results"]
    L --> O
    M --> O
    N --> O
    
    O --> P["Final Result"]
    
    subgraph "Memory-Efficient Processing"
        B
        G
        H
        I
        J
        O
    end
```

Sources: [README.md:286-312]()

## Common Installation Issues and Solutions

| Issue | Solution |
|-------|----------|
| "error: linking with `cc` failed" | Ensure you have gcc installed. Run `sudo apt-get install gcc` on Ubuntu/Debian. |
| "too many open files" | Increase the file limit with `ulimit -Sn 1000000`. |
| "out of memory" | Either reduce the dataset size or use a machine with more RAM. |
| "cargo command not found" | Make sure Rust is installed and added to your PATH. Run `source $HOME/.cargo/env`. |
| TensorFlow import errors | Ensure you've installed the correct version of TensorFlow for your Python environment using `pip3 install -r requirements-tf.txt`. |

Sources: [README.md:88]()

## Next Steps

After successfully installing the system, you can:

1. Begin deduplicating your own datasets using the [Deduplicating a Single File](#6.1) guide
2. Run the full pipeline as described in [Running the Full Pipeline](#6.2)
3. Or work with the Wiki40B dataset as shown in [Working with Wiki40B](#6.3)

Sources: [README.md:250-262]()

---

# Page: Core Rust Implementation

# Core Rust Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)
- [src/main.rs](src/main.rs)

</details>



The Core Rust Implementation serves as the performance-critical foundation of the deduplicate-text-datasets repository. This document describes the Rust codebase that powers efficient suffix array creation, manipulation, and duplicate detection. For information about the higher-level pipeline and system architecture, see [System Architecture](#2). For Python utilities that interact with this core, see [Python Utilities](#5).

## Overview

The Rust implementation provides a command-line interface for working with suffix arrays, enabling efficient substring searching and duplicate detection in large text datasets. It's designed to handle datasets that might be hundreds of gigabytes in size, with careful attention to memory efficiency and parallelization.

```mermaid
flowchart TD
    subgraph "Core Rust Implementation"
        A["Command Line Interface<br>(main.rs)"] --> B["SuffixTable<br>(table.rs)"]
        A --> C["Command Functions<br>(main.rs)"]
        C --> D["Helper Functions<br>(main.rs)"]
        B --> E["Suffix Array Algorithms"]
        C --> B
    end

    F["Python Scripts"] --> A
    A --> G["Output Files<br>(Suffix Arrays, Duplicate Info)"]
```

Sources: [src/main.rs:15-47](), [src/main.rs:68-168]()

## Key Components

### Command-Line Interface

The Rust implementation exposes functionality through a command-line interface built using the `clap` crate. The CLI provides commands for creating suffix arrays, finding duplicates, counting occurrences, and more.

```mermaid
classDiagram
    class Args {
        +Commands command
    }
    
    class Commands {
        +Make
        +MakePart
        +CountOccurrences
        +CountOccurrencesMulti
        +FindTrainingData
        +SelfSimilar
        +AcrossSimilar
        +Merge
        +Collect
    }
    
    Args --> Commands : contains
```

Sources: [src/main.rs:70-167](), [src/main.rs:1581-1634](), [Cargo.toml:14-15]()

### SuffixTable Implementation

The core data structure is the `SuffixTable`, which implements the suffix array functionality. This is defined in the table.rs file and used throughout the codebase. The suffix array enables efficient substring searching with binary search operations.

```mermaid
flowchart LR
    A["Input Text"] --> B["SuffixTable::new()"]
    B --> C["Suffix Array Construction"]
    C --> D["SuffixTable Object"]
    D --> E["Binary Search Operations"]
    E --> F["Substring Matching"]
```

Sources: [src/main.rs:16-29](), [src/main.rs:566-569]()

## Core Algorithms

### Suffix Array Construction

The system creates suffix arrays using:

1. **Full construction** - Builds a suffix array for an entire file that fits in memory
2. **Partial construction** - Builds suffix arrays for parts of a file, which are later merged
3. **Merging** - Combines partial suffix arrays into a complete one

Size efficiency is achieved by using the minimal number of bytes needed to represent pointers (dynamically determined based on input size).

```mermaid
flowchart TD
    A["Input Text"] --> B{"Fits in Memory?"}
    B -->|"Yes"| C["cmd_make()"]
    B -->|"No"| D["cmd_make_part()"]
    C --> E["Complete Suffix Array"]
    D --> F["Partial Suffix Arrays"]
    F --> G["cmd_merge()"]
    G --> E
```

Sources: [src/main.rs:554-621](), [src/main.rs:1213-1406]()

### Duplicate Detection

There are two main types of duplicate detection:

1. **Self-similarity** (`cmd_self_similar`) - Finds duplicates within a single file
2. **Cross-similarity** (`cmd_across_similar`) - Finds duplicates between two different files

Both approaches use the suffix array to efficiently identify duplicate sequences exceeding a specified length threshold.

| Function | Purpose | Key Parameters |
|----------|---------|----------------|
| `cmd_self_similar` | Finds duplicates within a file | `length_threshold`, `frequency_threshold` |
| `cmd_across_similar` | Finds duplicates between files | `length_threshold` |
| `cmd_collect` | Processes duplicate information | `length_threshold` |

Sources: [src/main.rs:806-958](), [src/main.rs:984-1158](), [src/main.rs:1429-1526]()

### Query Operations

The Rust implementation supports various query operations on the suffix arrays:

1. **Counting occurrences** - Finds how many times a string appears in the dataset
2. **Finding positions** - Locates where specific strings appear
3. **Checking presence** - Determines if strings exist in the dataset

These operations use binary search on the suffix array for efficient lookups.

Sources: [src/main.rs:293-485](), [src/main.rs:634-728]()

## Memory Management and Performance

### Handling Large Datasets

The implementation is designed to work with datasets that might not fit entirely in memory:

```mermaid
flowchart LR
    subgraph "Memory Efficient Processing"
        A["Streaming Table Access"] --> B["TableStream Structure"]
        C["Partial Suffix Arrays"] --> D["Parallel Merging"]
        E["Buffer-based Reading/Writing"] --> F["Minimal Memory Footprint"]
    end
```

Sources: [src/main.rs:30-35](), [src/main.rs:232-236](), [src/main.rs:1215-1236]()

### Parallelization

The system uses the `crossbeam` crate for parallelization, particularly for:

1. **Duplicate detection** - Processing different parts of the suffix array in parallel
2. **Merging** - Combining partial suffix arrays in parallel

Each thread works on a non-overlapping region of the data, allowing for linear scaling with the number of cores (up to practical limits).

Sources: [src/main.rs:936-954](), [src/main.rs:1344-1397](), [Cargo.toml:13]()

## Command Reference

The core Rust implementation provides several commands through its CLI:

| Command | Description | Key Parameters |
|---------|-------------|----------------|
| `Make` | Create a suffix array for an entire file | `data_file` |
| `MakePart` | Create a suffix array for part of a file | `data_file`, `start_byte`, `end_byte` |
| `CountOccurrences` | Count string occurrences | `data_file`, `query_file`, `print_location` |
| `SelfSimilar` | Find duplicates within a file | `data_file`, `length_threshold`, `cache_dir` |
| `AcrossSimilar` | Find duplicates between files | `data_file_1`, `data_file_2`, `length_threshold` |
| `Merge` | Merge partial suffix arrays | `suffix_path`, `output_file` |
| `Collect` | Process duplicate information | `data_file`, `cache_dir`, `length_threshold` |

For a complete reference of all commands and their parameters, see [Commands Reference](#4.1).

Sources: [src/main.rs:77-166]()

## Implementation Details

### Suffix Array Serialization

Suffix arrays can be very large (up to 8 times the size of the original text). To optimize storage, the implementation:

1. Determines the minimum number of bytes needed to represent pointers
2. Serializes the array using the minimum size (instead of always using 8-byte u64s)
3. Uses efficient binary formats for storage

Sources: [src/main.rs:170-198](), [src/main.rs:571-578]()

### Data Streaming

The `TableStream` structure provides efficient disk-based access to suffix arrays that are too large to fit in memory. This allows operations like merging and duplicate detection to work with very large datasets.

```mermaid
flowchart TD
    A["TableStream"] --> B["File Buffer (1MB chunks)"]
    B --> C["Sequential Reading"]
    C --> D["Process Data"]
    D --> E["Release Memory"]
    E --> C
```

Sources: [src/main.rs:232-272]()

## Limitations and Edge Cases

1. The merge algorithm is not linear time in the worst case (can be quadratic for highly repetitive datasets)
2. Duplicate detection counts overlapping duplicates (unlike Python's string counting behavior)
3. Very long duplicate sequences (>50 million bytes) can cause performance degradation

Sources: [src/main.rs:823-824](), [src/main.rs:630-632](), [src/main.rs:1311-1325]()

The Core Rust Implementation provides the performance-critical foundation that makes deduplication of large text datasets feasible. It balances memory efficiency, processing speed, and scalability to handle datasets that would be impractical to process with higher-level languages alone.

---

# Page: Commands Reference

# Commands Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/main.rs](src/main.rs)

</details>



This page provides a comprehensive reference for all the commands available in the deduplicate-text-datasets Rust implementation. These commands form the core functionality of the deduplication system, allowing you to create suffix arrays, query them, and identify duplicated content.

For information about the high-level deduplication pipeline, see [Pipeline Components](#2.2). For installation instructions, see [Installation and Setup](#3).

## Overview of Commands

The deduplicate-text-datasets tool provides a command-line interface with several subcommands that handle different aspects of the deduplication process. All commands are invoked through the Rust executable, typically using `cargo run` followed by the command name and its parameters.

```mermaid
flowchart TD
    subgraph "Command Categories"
        A["Suffix Array Creation"] --- B["Query Operations"]
        B --- C["Deduplication Operations"]
    end
    
    subgraph "Suffix Array Creation"
        A1["Make"] --- A2["MakePart"]
        A2 --- A3["Merge"]
    end
    
    subgraph "Query Operations"
        B1["CountOccurrences"] --- B2["CountOccurrencesMulti"]
        B2 --- B3["FindTrainingData"]
    end
    
    subgraph "Deduplication Operations"
        C1["SelfSimilar"] --- C2["AcrossSimilar"]
        C2 --- C3["Collect"]
    end
    
    A --> A1
    B --> B1
    C --> C1
```

**Command Categories and Their Relationships**

Sources: [src/main.rs:77-167]()

## Command Structure

All commands are defined in the Rust implementation using the Clap library for argument parsing. Each command has a distinct set of parameters that control its behavior.

```mermaid
classDiagram
    class "Commands" {
        Make
        MakePart
        CountOccurrences
        CountOccurrencesMulti
        FindTrainingData
        SelfSimilar
        AcrossSimilar
        Merge
        Collect
    }
    
    class "Make" {
        data_file: String
    }
    
    class "MakePart" {
        data_file: String
        start_byte: usize
        end_byte: usize
    }
    
    class "SelfSimilar" {
        data_file: String
        length_threshold: usize
        frequency_threshold: usize
        only_save_one: bool
        cache_dir: String
        num_threads: i64
    }
    
    class "Collect" {
        data_file: String
        cache_dir: String
        length_threshold: u64
    }
    
    "Commands" -- "Make"
    "Commands" -- "MakePart"
    "Commands" -- "SelfSimilar"
    "Commands" -- "Collect"
```

**Command Structure in Rust Implementation**

Sources: [src/main.rs:70-167]()

## Suffix Array Creation Commands

These commands are used to create and manipulate suffix arrays, which are the foundational data structure for the deduplication process.

### Make

Creates a suffix array for an entire file. This command reads the entire file into memory, constructs the suffix array, and saves it to disk.

**Parameters:**
- `--data-file` or `-d`: Path to the file for which to create a suffix array

**Example:**
```
cargo run make --data-file path/to/dataset
```

**Output:**
- A binary file named `path/to/dataset.table.bin` containing the suffix array

**Notes:**
- This command requires the entire file to fit in memory, along with additional memory for constructing the suffix array
- For very large files, use `MakePart` followed by `Merge` instead

Sources: [src/main.rs:555-580]()

### MakePart

Creates a suffix array for a specified portion of a file. This is useful for processing large files that don't fit entirely in memory.

**Parameters:**
- `--data-file` or `-d`: Path to the file for which to create a partial suffix array
- `--start-byte` or `-s`: Starting byte offset in the file
- `--end-byte` or `-e`: Ending byte offset in the file

**Example:**
```
cargo run make-part --data-file path/to/dataset --start-byte 0 --end-byte 1000000
```

**Output:**
- A binary file named `path/to/dataset.part.0-1000000.table.bin` containing the partial suffix array
- A file named `path/to/dataset.part.0-1000000` containing the corresponding portion of the original data

Sources: [src/main.rs:588-621]()

### Merge

Merges multiple partial suffix arrays into a single complete suffix array. This command is typically used after running `MakePart` on different sections of a large file.

**Parameters:**
- `--suffix-path` or `-s`: Paths to the partial suffix arrays (can be specified multiple times)
- `--output-file` or `-o`: Path where the merged suffix array will be saved
- `--num-threads` or `-n`: Number of threads to use for the merge operation (default: 8)

**Example:**
```
cargo run merge --suffix-path path/to/part1 --suffix-path path/to/part2 --output-file path/to/merged --num-threads 16
```

**Output:**
- A binary file at the specified output path containing the merged suffix array

**Notes:**
- This process is highly parallelizable, so using more threads can significantly improve performance
- The algorithm complexity is generally linear but can become quadratic in extreme cases with very long duplicates

Sources: [src/main.rs:1213-1406]()

## Query Commands

These commands allow you to query the suffix array to find occurrences of specific sequences or analyze the dataset.

### CountOccurrences

Counts how many times a specific string appears in the dataset using the suffix array.

**Parameters:**
- `--data-file` or `-d`: Path to the dataset file
- `--query-file` or `-q`: Path to a file containing the query string
- `--print-location` or `-p`: Whether to print the locations of matches (default: false)
- `--load-disk` or `-l`: Whether to load the data from disk (default: false)

**Example:**
```
cargo run count-occurrences --data-file path/to/dataset --query-file path/to/query --print-location
```

**Output:**
- The number of times the query string appears in the dataset
- Optionally, the byte offsets where matches occur

**Notes:**
- This command is very efficient, typically taking logarithmic time relative to the dataset size
- Unlike some string matching algorithms, this counts overlapping matches (e.g., "aaa" contains 2 occurrences of "aa")

Sources: [src/main.rs:634-672]()

### CountOccurrencesMulti

Similar to `CountOccurrences`, but processes multiple queries from a single file.

**Parameters:**
- `--data-file` or `-d`: Path to the dataset file
- `--query-file` or `-q`: Path to a file containing multiple query strings
- `--load-disk` or `-l`: Whether to load the data from disk (default: false)

**Example:**
```
cargo run count-occurrences-multi --data-file path/to/dataset --query-file path/to/queries
```

**Output:**
- The number of times each query string appears in the dataset

**Notes:**
- The query file should contain a series of length-prefixed strings
- This is more efficient than running `CountOccurrences` multiple times

Sources: [src/main.rs:678-728]()

### FindTrainingData

Searches for specific training data patterns in the dataset.

**Parameters:**
- `--data-file` or `-d`: Path to the dataset file
- `--query-file` or `-q`: Paths to query files (can be specified multiple times)

**Example:**
```
cargo run find-training-data --data-file path/to/dataset --query-file path/to/query1 --query-file path/to/query2
```

**Output:**
- Files containing information about matches between the dataset and query files

**Notes:**
- This command is specialized for analyzing model training data patterns
- It creates output files in the current directory with information about matches

Sources: [src/main.rs:730-805]()

## Deduplication Commands

These commands form the core of the deduplication process, identifying and collecting duplicated content within and across datasets.

### SelfSimilar

Identifies sequences that are duplicated within a single dataset. This is the primary command for finding internal duplicates.

**Parameters:**
- `--data-file` or `-d`: Path to the dataset file
- `--length-threshold` or `-l`: Minimum length of duplicated sequences to identify
- `--frequency-threshold` or `-f`: Minimum number of occurrences for a sequence to be considered (default: 0)
- `--only-save-one` or `-o`: Whether to save only one instance of each duplicate (default: false)
- `--cache-dir` or `-c`: Directory to store intermediate results
- `--num-threads` or `-n`: Number of threads to use (default: 8)

**Example:**
```
cargo run self-similar --data-file path/to/dataset --length-threshold 100 --cache-dir /tmp/cache --num-threads 16
```

**Output:**
- Files in the cache directory containing information about duplicated sequences
- The total number of duplicates found is printed to the console

**Process flow:**

```mermaid
flowchart TD
    A["Input Dataset"] --> B["Build Suffix Array"]
    B --> C["Process in Parallel"]
    C --> D["Thread 1: Process Slice 1"]
    C --> E["Thread 2: Process Slice 2"]
    C --> F["..."]
    C --> G["Thread N: Process Slice N"]
    D --> H["Compare Adjacent Suffixes"]
    E --> H
    F --> H
    G --> H
    H --> I["Identify Matches ≥ length_threshold"]
    I --> J["Write to dups_* Files"]
    I --> K["Write to sizes_* Files"]
    J --> L["Final Count of Duplicates"]
    K --> L
```

**Self-Similar Command Process Flow**

Sources: [src/main.rs:849-960]()

### AcrossSimilar

Identifies sequences that are duplicated between two different datasets.

**Parameters:**
- `--data-file-1`: Path to the first dataset file
- `--data-file-2`: Path to the second dataset file
- `--length-threshold` or `-l`: Minimum length of duplicated sequences to identify
- `--cache-dir` or `-c`: Directory to store intermediate results
- `--num-threads` or `-n`: Number of threads to use (default: 8)

**Example:**
```
cargo run across-similar --data-file-1 path/to/dataset1 --data-file-2 path/to/dataset2 --length-threshold 100 --cache-dir /tmp/cache --num-threads 16
```

**Output:**
- Files in the cache directory containing information about sequences duplicated between the datasets
- The total number of duplicates found is printed to the console

**Process flow:**

```mermaid
flowchart TD
    A["Dataset 1"] --> B["Build Suffix Array 1"]
    C["Dataset 2"] --> D["Build Suffix Array 2"]
    B --> E["Parallel Processing"]
    D --> E
    E --> F["Find Common Sequences"]
    F --> G["Write Dataset 1 → Dataset 2 Duplicates"]
    F --> H["Write Dataset 2 → Dataset 1 Duplicates"]
    G --> I["Count Total Duplicates"]
    H --> I
```

**Across-Similar Command Process Flow**

Sources: [src/main.rs:985-1158]()

### Collect

Processes the output of `SelfSimilar` or `AcrossSimilar` to identify continuous byte ranges that should be removed from the dataset.

**Parameters:**
- `--data-file` or `-d`: Path to the dataset file
- `--cache-dir` or `-c`: Directory containing the intermediate results from `SelfSimilar` or `AcrossSimilar`
- `--length-threshold` or `-l`: Length threshold used in the previous command

**Example:**
```
cargo run collect --data-file path/to/dataset --cache-dir /tmp/cache --length-threshold 100
```

**Output:**
- A list of byte ranges (start and end positions) that should be removed from the dataset
- This output is typically redirected to a file for use in subsequent processing

**Notes:**
- This command merges overlapping duplicate regions to identify continuous stretches of text that should be removed
- The output is used by other scripts (like `finish_dedup_*.py`) to produce the final deduplicated dataset

Sources: [src/main.rs:1430-1526]()

## Command Workflows

The commands are typically used in specific sequences to accomplish different tasks. Here are the most common workflows:

### Single File Deduplication Workflow

```mermaid
flowchart LR
    A["Raw File"] --> B["Make"]
    B --> C["SelfSimilar"]
    C --> D["Collect"]
    D --> E["Remove Duplicated Regions"]
    E --> F["Deduplicated File"]
```

**Single File Deduplication Workflow**

Sources: [src/main.rs:555-580](), [src/main.rs:849-960](), [src/main.rs:1430-1526]()

### Large File Deduplication Workflow

```mermaid
flowchart LR
    A["Large Raw File"] --> B["MakePart (for multiple chunks)"]
    B --> C["Merge"]
    C --> D["SelfSimilar"]
    D --> E["Collect"]
    E --> F["Remove Duplicated Regions"]
    F --> G["Deduplicated File"]
```

**Large File Deduplication Workflow**

Sources: [src/main.rs:588-621](), [src/main.rs:1213-1406](), [src/main.rs:849-960](), [src/main.rs:1430-1526]()

### Cross-Dataset Deduplication Workflow

```mermaid
flowchart LR
    A["Dataset 1"] --> B["Make"]
    C["Dataset 2"] --> D["Make"]
    B --> E["AcrossSimilar"]
    D --> E
    E --> F["Collect"]
    F --> G["Remove Duplicated Regions"]
```

**Cross-Dataset Deduplication Workflow**

Sources: [src/main.rs:555-580](), [src/main.rs:985-1158](), [src/main.rs:1430-1526]()

## Summary

The commands provided by the deduplicate-text-datasets tool form a comprehensive system for identifying and removing duplicated content from text datasets. By using these commands in the appropriate sequences, you can effectively deduplicate datasets of various sizes, from small files to massive corpora like C4 or The Pile.

For information on how to use these commands as part of the complete deduplication pipeline, see [Running the Full Pipeline](#6.2). For details on the implementation of the suffix array and related data structures, see [Suffix Array Implementation](#2.1).

Sources: [src/main.rs:77-167](), [README.md:1-377]()

---

# Page: Python Utilities

# Python Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/count_occurrences.py](scripts/count_occurrences.py)
- [scripts/load_dataset.py](scripts/load_dataset.py)
- [scripts/make_suffix_array.py](scripts/make_suffix_array.py)

</details>



This page documents the Python utilities within the deduplicate-text-datasets repository, which play a crucial role in the text deduplication pipeline. These utilities handle dataset loading, preprocessing, suffix array generation, and result processing. For detailed information about specific aspects, see [Dataset Loading and Preparation](#5.1), [Suffix Array Generation](#5.2), and [Deduplication Output Processing](#5.3).

## Overview of Python Utilities

The Python utilities serve as the bridge between raw datasets and the high-performance Rust components, providing an accessible interface for managing the deduplication workflow. They orchestrate the deduplication process and handle data preparation and post-processing.

```mermaid
flowchart TD
    A["Raw Dataset Files"] --> B["load_dataset.py"]
    B --> C["Preprocessed Dataset"]
    C --> D["make_suffix_array.py"]
    D --> E["Suffix Array Files"]
    
    C --> F["Rust Self-Similar\nCommand"]
    E --> F
    F --> G["Duplication Information"]
    
    G --> H["Rust Collect\nCommand"]
    H --> I["Byte Ranges to Remove"]
    
    C --> J["finish_dedup_*.py"]
    I --> J
    J --> K["Deduplicated Dataset"]
    
    style B fill:white
    style D fill:white
    style F fill:white
    style H fill:white
    style J fill:white
```

Sources: [scripts/load_dataset.py:1-93](), [scripts/make_suffix_array.py:1-114](), [scripts/count_occurrences.py:1-100]()

## Key Python Scripts

The repository includes three primary Python utility scripts that facilitate different stages of the deduplication pipeline:

| Script | Purpose | Key Functionality |
|--------|---------|-------------------|
| `load_dataset.py` | Dataset loading and preprocessing | Loads datasets from TensorFlow Datasets, tokenizes, and formats for deduplication |
| `make_suffix_array.py` | Suffix array creation | Creates suffix arrays for efficient string searching with parallel processing |
| `count_occurrences.py` | Text analysis | Counts occurrences of specific text patterns in datasets |

Sources: [scripts/load_dataset.py:1-93](), [scripts/make_suffix_array.py:1-114](), [scripts/count_occurrences.py:1-100]()

## Dataset Loading and Preprocessing

The `load_dataset.py` script prepares datasets for the deduplication process by:
1. Loading datasets from TensorFlow Datasets
2. Optionally tokenizing text with GPT-2 or T5 tokenizers
3. Adding unique separators between text segments
4. Writing processed data to disk with size metadata

```mermaid
classDiagram
    class load_dataset_script {
        +load_dataset()
        +tokenize_text()
        +add_separators()
        +write_processed_data()
    }
    
    class DataInputs {
        +dataset_name
        +split
        +data_dir
        +save_dir
        +tokenizer_type
    }
    
    class TokenizerOptions {
        +GPT2Tokenizer
        +T5Tokenizer
        +None
    }
    
    class OutputFiles {
        +dataset.split
        +dataset.split.size
    }
    
    DataInputs --> load_dataset_script : configures
    TokenizerOptions --> load_dataset_script : used by
    load_dataset_script --> OutputFiles : produces
```

Key features:
- Multiprocessing support for efficient tokenization
- Configurable separators to mark document boundaries
- Tokenizer selection (GPT-2, T5, or none)
- Generation of size metadata for downstream processing

Sources: [scripts/load_dataset.py:14-93]()

## Suffix Array Generation

The `make_suffix_array.py` script handles the creation of suffix arrays, which are core data structures that enable efficient substring searching:

```mermaid
flowchart TB
    A["Input Dataset File"] --> B{"Determine Parallelism Strategy"}
    B -->|"Large Dataset (>10GB)"| C["100 Jobs\n20 at once"]
    B -->|"Medium Dataset (>1GB)"| D["96 Jobs\n96 at once"]
    B -->|"Small Dataset (>10MB)"| E["4 Jobs\n4 at once"]
    B -->|"Tiny Dataset"| F["1 Job"]
    
    C & D & E & F --> G["Split Dataset into Chunks"]
    G --> H["Run make-part on each Chunk\n(Rust Command)"]
    H --> I["Generate Partial Suffix Arrays"]
    I --> J["Check for Completion\nand Errors"]
    J -->|"Errors"| H
    J -->|"Success"| K["Merge Partial Suffix Arrays\n(Rust Command)"]
    K --> L["Complete Suffix Array"]
    
    style B fill:white
    style G fill:white
    style H fill:white
    style I fill:white
    style J fill:white
    style K fill:white
```

Key features:
- Adaptive parallelization based on dataset size
- Error recovery and verification of generated files
- Integration with Rust `make-part` and `merge` commands
- Efficient handling of datasets larger than memory

Sources: [scripts/make_suffix_array.py:15-113]()

## Occurrence Counting and Analysis

The `count_occurrences.py` script provides utilities for analyzing text patterns within the deduplicated datasets:

```mermaid
classDiagram
    class count_occurrences_script {
        +parse_arguments()
        +tokenize_query()
        +execute_rust_command()
        +display_results()
    }
    
    class InputOptions {
        +suffix_file
        +query_string
        +query_file
        +print_location
        +load_disk
    }
    
    class TokenizerOptions {
        +GPT2Tokenizer
        +T5Tokenizer
        +TikToken
    }
    
    class RustCommand {
        +"count-occurrences"
        +data_file
        +query_file
        +print_location
        +load_disk
    }
    
    InputOptions --> count_occurrences_script : configures
    TokenizerOptions --> count_occurrences_script : used by
    count_occurrences_script --> RustCommand : executes
```

Key features:
- Support for direct string queries or file-based queries
- Optional tokenization to match the dataset tokenization
- Integration with the Rust `count-occurrences` command
- Option to print occurrence locations for detailed analysis

Sources: [scripts/count_occurrences.py:14-100]()

## Integration with Rust Components

The Python utilities are designed to work seamlessly with the Rust implementation, forming a cohesive deduplication pipeline. The integration pattern is illustrated below:

```mermaid
flowchart LR
    subgraph "Python Utilities"
        A["load_dataset.py"] --> B["Preprocessed Dataset"]
        C["make_suffix_array.py"] --> D["Suffix Array"]
        E["count_occurrences.py"] --> F["Query Results"]
    end
    
    subgraph "Rust Commands"
        G["make-part"]
        H["merge"]
        I["count-occurrences"]
        J["self-similar"]
        K["collect"]
    end
    
    B --> J
    C --> G
    C --> H
    E --> I
    G --> D
    H --> D
    D --> J
    D --> I
    J --> K
    
    style A fill:white
    style C fill:white
    style E fill:white
    style G fill:white
    style H fill:white
    style I fill:white
    style J fill:white
    style K fill:white
```

The integration follows these patterns:
1. Python scripts prepare and structure data
2. Rust commands are executed via subprocess calls
3. Python scripts parse and process the results
4. File system is used for data exchange between components

Sources: [scripts/make_suffix_array.py:48-97](), [scripts/count_occurrences.py:90-99]()

## Performance Considerations

The Python utilities incorporate several optimizations for handling large-scale text datasets:

1. **Adaptive Parallelism**: The number of parallel jobs adapts to dataset size:
   - >10GB: 100 total jobs, 20 at once
   - >1GB: 96 total jobs, 96 at once
   - >10MB: 4 total jobs, 4 at once
   - Small datasets: Single job processing

2. **Error Recovery**: Automatic verification and retry mechanism for failed jobs

3. **Memory Efficiency**: Processing data in chunks to avoid memory limitations

4. **Multiprocessing**: Leveraging multiple CPU cores for tokenization and processing

Sources: [scripts/make_suffix_array.py:28-39](), [scripts/load_dataset.py:77-90]()

## Command-Line Interface

All Python utilities provide a command-line interface with various configuration options:

### load_dataset.py

```
python load_dataset.py --data_dir <data_dir> --save_dir <save_dir> --name <dataset_name> --split <split> [--tokenize] [--tokenizer <tokenizer>]
```

### make_suffix_array.py

```
python make_suffix_array.py <input_file>
```

### count_occurrences.py

```
python count_occurrences.py --suffix <suffix_file> [--query <query>] [--query_file <query_file>] [--print_location] [--tokenize] [--tokenizer <tokenizer>]
```

Sources: [scripts/load_dataset.py:22-34](), [scripts/count_occurrences.py:19-27]()

---

# Page: Dataset Loading and Preparation

# Dataset Loading and Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/load_dataset.py](scripts/load_dataset.py)

</details>



This document describes how datasets are loaded and prepared for deduplication in the deduplicate-text-datasets system. Dataset loading is the first step in the deduplication pipeline, where datasets are transformed from their original format into a structure suitable for efficient suffix array construction and duplicate detection.

For information about suffix array generation after dataset preparation, see [Suffix Array Generation](#5.2). For details about processing deduplication output, see [Deduplication Output Processing](#5.3).

## Overview

The dataset loading process transforms input datasets (such as TensorFlow Datasets) into a format optimized for the deduplication pipeline. This involves:

1. Loading the original dataset
2. Optionally tokenizing the text
3. Creating a single concatenated file containing all examples
4. Generating a companion file that tracks the byte offset of each example

This preparation enables the suffix array construction to work efficiently with the entire dataset, while maintaining the ability to map detected duplicates back to the original examples.

```mermaid
flowchart LR
    A["TensorFlow Dataset"] --> B["load_dataset.py"]
    B -->|"Processes dataset"| C["Single Concatenated File\n(dataset.split)"]
    B -->|"Tracks example offsets"| D["Byte Offset File\n(dataset.split.size)"]
    
    C --> E["make_suffix_array.py"]
    D --> F["finish_dedup_*.py"]
    
    E -->|"Creates"| G["Suffix Array\n(dataset.split.table.bin)"]
    G --> H["Deduplication Process"]
    H --> F
    F --> I["Deduplicated Dataset"]
```
*Dataset Preparation in the Deduplication Pipeline*

Sources: [README.md:65-72](), [scripts/load_dataset.py:14-51]()

## Dataset Loading Script

The primary tool for dataset preparation is the `load_dataset.py` script, which transforms datasets from their original format into files ready for deduplication processing.

### Script Options

| Option | Description |
|--------|-------------|
| `--data_dir` | Directory containing the original dataset |
| `--save_dir` | Directory where prepared files will be saved |
| `--name` | Dataset name (e.g., "wiki40b") |
| `--split` | Dataset split to process (e.g., "test", "train") |
| `--tokenize` | Flag to enable tokenization |
| `--tokenizer` | Tokenizer to use (default: "gpt2", alternative: "t5") |
| `--pre_sep` | Bytes to insert before each example (default: `\xff\xff`) |
| `--post_sep` | Bytes to insert after each example (default: empty) |

Sources: [scripts/load_dataset.py:24-33]()

## Data Transformation Process

```mermaid
flowchart TD
    A["Input Dataset"] --> B["TensorFlow Dataset Loading"]
    B --> C["Optional Tokenization"]
    C --> D["Example Concatenation"]
    D --> E["Byte Offset Tracking"]
    
    subgraph "Example Processing"
        C
        D
        E
    end
    
    E --> F["Concatenated File\n(dataset.split)"]
    E --> G["Byte Offset File\n(dataset.split.size)"]
```
*Dataset Transformation Process*

Sources: [scripts/load_dataset.py:48-92]()

### Dataset Loading

The script loads datasets using TensorFlow Datasets (`tfds.load()`), which supports various public and custom datasets. The dataset is loaded in batches to efficiently process large collections.

```python
ds = tfds.load(dataset_name, split=split, shuffle_files=False, 
               batch_size=2**16, data_dir=data_dir)
```

Sources: [scripts/load_dataset.py:49-50]()

### Tokenization (Optional)

The script optionally tokenizes the text, which can reduce dataset size and align the text with the tokenization used by language models. Two tokenizers are supported:

1. **GPT-2 Tokenizer**: Default option, uses the OpenAI GPT-2 tokenization
2. **T5 Tokenizer**: Alternative option, uses Google's T5 tokenization

When tokenization is enabled, the text is converted to token IDs, which are then stored as bytes. This typically reduces the dataset size by approximately 50% while preserving the information needed for deduplication.

Sources: [scripts/load_dataset.py:35-41](), [scripts/load_dataset.py:63-69]()

### Example Concatenation

All examples from the dataset are concatenated into a single file. Before each example, a separator is inserted that includes:

1. A predefined prefix (default: `\xff\xff`)
2. A unique identifier (4-byte integer)
3. An optional suffix (default: empty)

This separator enables tracking where each example begins and ends in the concatenated file.

```mermaid
classDiagram
    class "Concatenated File Structure" {
        +Separator 1
        +Example 1 Content
        +Separator 2
        +Example 2 Content
        +Separator 3
        +Example 3 Content
        +...
    }
    
    class "Separator Format" {
        +Prefix bytes (default: \xff\xff)
        +4-byte unique ID
        +Suffix bytes (optional)
    }
    
    "Concatenated File Structure" *-- "Separator Format"
```
*Structure of the Concatenated Dataset File*

Sources: [scripts/load_dataset.py:54-61](), [scripts/load_dataset.py:85-89]()

### Byte Offset Tracking

As examples are written to the concatenated file, the script tracks the byte offset of each example in an array. This array is stored as a binary file with 64-bit unsigned integers representing the cumulative size after each example.

For a dataset with N examples, the size file contains N+1 values:
- The first value is always 0 (the starting offset)
- The remaining N values are the cumulative byte offsets after each example

Sources: [scripts/load_dataset.py:79-92]()

## Output Files

The dataset loading process produces two primary files:

1. **Concatenated Dataset File** (`{dataset_name}.{split}`)
   - Contains all examples concatenated with separators
   - Used for suffix array construction and duplicate detection

2. **Size File** (`{dataset_name}.{split}.size`)
   - Contains byte offsets for each example
   - Stored as binary data with 64-bit unsigned integers
   - Used to map detected duplicates back to original examples during deduplication output processing

Sources: [scripts/load_dataset.py:75](), [scripts/load_dataset.py:92]()

## Usage Example

To prepare the Wiki40B test set for deduplication:

```bash
python3 scripts/load_dataset.py --data_dir ~/tensorflow_datasets \
                              --save_dir data \
                              --name wiki40b \
                              --split test
```

For a tokenized version of the same dataset:

```bash
python3 scripts/load_dataset.py --data_dir ~/tensorflow_datasets \
                              --save_dir data \
                              --name wiki40b \
                              --split test \
                              --tokenize
```

Sources: [README.md:70-71]()

## Parallel Processing

The dataset loading script uses Python's multiprocessing to parallelize the tokenization step, utilizing all available CPU cores. This significantly speeds up processing for large datasets.

```python
with mp.get_context("fork").Pool(mp.cpu_count()) as p:
    # Process dataset in batches
    text = p.map(tok, text)
```

Sources: [scripts/load_dataset.py:77-84]()

## Memory Considerations

For very large datasets (e.g., C4 at ~300GB), the dataset loading step does not require the entire dataset to fit in memory at once. The script processes the dataset in batches, writing each batch to disk before processing the next one. This makes it possible to prepare even very large datasets on machines with limited RAM.

Sources: [README.md:32]()

## Next Steps

After dataset preparation, the next step in the deduplication pipeline is to create a suffix array from the concatenated file. This is handled by `make_suffix_array.py`, which is covered in [Suffix Array Generation](#5.2).

---

# Page: Suffix Array Generation

# Suffix Array Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/make_suffix_array.py](scripts/make_suffix_array.py)

</details>



## Purpose and Scope

This document explains how suffix arrays are efficiently generated in the deduplicate-text-datasets system, focusing on the parallelization strategies used to handle large datasets. Suffix arrays are a critical component that enables efficient substring searching, which is essential for identifying duplicate content. For information about how these suffix arrays are used in deduplication, see [Deduplication Techniques](#1.1).

## What is a Suffix Array?

A suffix array is a sorted array of all suffixes of a string. In the context of this codebase, it provides an efficient data structure for substring searching, which is essential for identifying duplicated content across large text datasets.

The implementation in this system is based on Andrew Gallant's suffix array implementation, with two key modifications:
1. Use of 64-bit integers instead of 32-bit to support extremely large files
2. Operation on raw byte arrays (`[u8]`) rather than UTF-8 strings to handle tokenized text

Sources: [README.md:35-36]()

## Generation Approaches

The system offers two approaches for generating suffix arrays, depending on the dataset size:

### Single-Threaded Generation

For smaller files that can fit entirely in memory, a simple single-threaded approach is used:

```
cargo run make --data-file [file_path]
```

This creates a suffix array file at `[file_path].table.bin`. While this approach is linear-time, it has memory requirements of O(len(file)) and only uses one CPU core.

### Parallel Generation

For larger datasets, the system employs a parallel approach managed by `make_suffix_array.py`:

```mermaid
flowchart TD
    A["Input File"] --> B["Determine File Size"]
    B --> C["Split Into Chunks"]
    C --> D["Process Chunks in Parallel"]
    D --> E["Verify Partial Arrays"]
    E --> F["Merge Partial Arrays"]
    F --> G["Final Suffix Array"]
    
    subgraph "Rust Commands"
        H["make-part"]
        I["merge"]
    end
    
    D --> H
    F --> I
```

Sources: [scripts/make_suffix_array.py:21-39](), [README.md:288-292]()

## File Size-Based Parallelization Strategy

The system automatically determines the appropriate parallelization parameters based on the input file size:

```mermaid
flowchart TD
    A["Determine File Size"] --> B{">10GB?"}
    B -->|"Yes"| C["100 total jobs, 20 at once"]
    B -->|"No"| D{">1GB?"}
    D -->|"Yes"| E["96 total jobs, 96 at once"]
    D -->|"No"| F{">10MB?"}
    F -->|"Yes"| G["4 total jobs, 4 at once"]
    F -->|"No"| H["1 job"]
```

Sources: [scripts/make_suffix_array.py:28-39]()

## Parallel Suffix Array Generation Process

The system handles large datasets by dividing them into manageable chunks and processing each chunk in parallel:

```mermaid
flowchart LR
    A["Input Dataset"] --> B{"Split into Chunks"}
    B --> C["Chunk 1"]
    B --> D["Chunk 2"]
    B --> E["..."]
    B --> F["Chunk N"]
    
    C --> G["make-part for Chunk 1"]
    D --> H["make-part for Chunk 2"]
    E --> I["..."]
    F --> J["make-part for Chunk N"]
    
    G --> K["Partial Suffix Array 1"]
    H --> L["Partial Suffix Array 2"]
    I --> M["..."]
    J --> N["Partial Suffix Array N"]
    
    K --> O["merge command"]
    L --> O
    M --> O
    N --> O
    
    O --> P["Complete Suffix Array"]
```

Sources: [README.md:276-312](), [scripts/make_suffix_array.py:44-86]()

## Step-by-Step Implementation Details

### 1. Determine Chunk Size and Distribution

The script calculates the appropriate chunk size based on the total file size:

```python
S = data_size // total_jobs
```

Each chunk overlaps slightly with the next chunk by `HACK` bytes (100,000) to ensure no substring is split across chunks.

Sources: [scripts/make_suffix_array.py:23-41]()

### 2. Generate Partial Suffix Arrays

For each chunk, the script launches a `make-part` command:

```
./target/debug/dedup_dataset make-part --data-file [file_path] --start-byte [start] --end-byte [end]
```

These commands run in parallel batches of `jobs_at_once` to maximize CPU utilization without overwhelming the system.

Sources: [scripts/make_suffix_array.py:44-55](), [README.md:296-302]()

### 3. Verify Completion

The system verifies that all partial suffix arrays were created correctly, rerunning any failed jobs:

```python
if not os.path.exists(x) or not os.path.exists(x+".table.bin") or os.path.getsize(x+".table.bin") == 0:
    # Re-run the command
```

Sources: [scripts/make_suffix_array.py:61-86]()

### 4. Merge Partial Arrays

The system merges the partial suffix arrays using the `merge` command:

```
./target/debug/dedup_dataset merge --output-file [output_path] --suffix-path [suffix_paths] --num-threads [num_threads]
```

This creates multiple output files that are then concatenated into the final suffix array file:

```bash
cat tmp/out.table.bin.* > tmp/out.table.bin
mv tmp/out.table.bin [file_path].table.bin
```

Sources: [scripts/make_suffix_array.py:89-103](), [README.md:304-312]()

### 5. Validate Final Array

Finally, the script validates the generated suffix array by checking that its size is a multiple of the input file size:

```python
if os.path.getsize(sys.argv[1]+".table.bin") % os.path.getsize(sys.argv[1]) != 0:
    print("File size is wrong")
    exit(1)
```

Sources: [scripts/make_suffix_array.py:107-113]()

## Technical Implementation Details

```mermaid
classDiagram
    class SuffixTable {
        +Cow~[u8]~ text
        +Cow~[u64]~ table
        +new(text)
        +contains(query)
        +positions(query)
    }
    
    class make_suffix_array {
        +Calculate chunks based on file size
        +Launch make-part processes
        +Verify completion
        +Merge partial arrays
        +Validate final array
    }
    
    class Commands {
        +make()
        +make_part()
        +merge()
    }
    
    make_suffix_array --> Commands : invokes
    Commands --> SuffixTable : creates/manipulates
```

The suffix array is implemented in the `SuffixTable` class in `src/table.rs`, which provides:
1. Storage for the text and suffix array table
2. Methods for checking if a query exists in the text
3. Methods for finding all positions of a query in the text

The complexity of the parallel approach is technically quadratic, but in practice, it doesn't reach this worst-case behavior when the maximum substring length is short relative to the total file length (as is typical when generating suffix arrays for independent training examples).

Sources: [README.md:35-36](), [README.md:292]()

## Integration with the Deduplication Pipeline

The suffix array generation is a critical early step in the overall deduplication pipeline:

```mermaid
flowchart LR
    A["Raw Dataset"] --> B["load_dataset.py"]
    B -->|"Preprocessed Data"| C["make_suffix_array.py"]
    C -->|"Suffix Array"| D["self-similar command"]
    D -->|"Duplicate Regions"| E["collect command"]
    E -->|"Byte Ranges to Remove"| F["finish_dedup_*.py"]
    F --> G["Deduplicated Dataset"]
```

After generating the suffix array, the system can efficiently identify duplicate content using the `self-similar` command, which finds all repeated substrings above a specified length threshold.

Sources: [README.md:109-115]()

## Performance Considerations

For very large datasets like C4 (~300GB), the system requires:
- A machine with many CPU cores (96 cores were used in the paper)
- More than 600GB of RAM
- Over 1TB of hard drive space

For smaller datasets (<10GB), a machine with ~16GB of RAM and a few CPU cores should be sufficient.

Sources: [README.md:32-33]()

---

# Page: Deduplication Output Processing

# Deduplication Output Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/finish_dedup_wiki40b.py](scripts/finish_dedup_wiki40b.py)

</details>



## Purpose and Scope

This document explains how to process the output of the deduplication steps to create a deduplicated dataset. After identifying duplicate regions in text data (covered in [Suffix Array Generation](#5.2)), this stage removes those duplicated regions from the dataset to produce a clean, deduplicated dataset suitable for training language models.

This page focuses specifically on:
- Understanding the byte range removal format
- Processing identified duplicates 
- Creating deduplicated dataset outputs
- The specific implementation for Wiki40B datasets

For information about identifying duplicates, see [Suffix Array Generation](#5.2). For guidance on running the full pipeline, see [Running the Full Pipeline](#6.2).

## Deduplication Pipeline Context

The Deduplication Output Processing stage is the final step in the deduplication pipeline:

```mermaid
flowchart LR
    A["Raw Dataset"] --> B["Dataset Loading\nand Preparation"]
    B --> C["Suffix Array\nGeneration"]
    C --> D["Duplicate\nIdentification"]
    D --> E["Byte Range\nCollection"]
    E --> F["Deduplication Output\nProcessing"]
    F --> G["Deduplicated\nDataset"]
    
    style F fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [README.md:253-260]()

## Byte Range Format

The output of the duplicate collection step is a file containing byte ranges to remove from the dataset. Each line represents a range specified by start and end byte positions.

Example format:
```
out
41887 41999
42347 42479
42507 42715
...
```

In this format:
- The header line "out" indicates the start of byte ranges
- Each subsequent line contains two integers: the start byte (inclusive) and end byte (exclusive)
- These ranges represent duplicated content that should be removed

Sources: [README.md:174-186]()

## Processing Workflow

The deduplication output processing involves:

```mermaid
flowchart TD
    A["Byte Ranges File"] --> B["Load Byte\nRanges"]
    C["Original Dataset"] --> D["Load Dataset"]
    B --> E["Map Byte Ranges\nto Examples"]
    D --> E
    E --> F["Remove Duplicated\nContent"]
    F --> G["Write Deduplicated\nDataset"]
    
    subgraph "finish_dedup_*.py"
        B
        E
        F
        G
    end
```

Sources: [scripts/finish_dedup_wiki40b.py:52-162](), [README.md:219-226]()

## Mapping Byte Ranges to Examples

A critical step is translating global byte ranges to specific examples and their local byte offsets.

```mermaid
classDiagram
    class "ByteRangeRemover" {
        +defaultdict~list~ remove_ex
        +load_ranges(filename)
        +map_to_examples(sizes_file)
        +process_example(example_idx, content)
    }
    
    class "Example" {
        +int idx
        +str content
        +list~tuple~ ranges_to_remove
    }
    
    "ByteRangeRemover" -- "Example" : processes
```

The mapping process works as follows:
1. The byte ranges file contains global byte offsets in the concatenated dataset
2. The `.size` file contains the starting position of each example
3. The system determines which byte ranges apply to which examples
4. For each example, it calculates the local byte offsets to remove

Sources: [scripts/finish_dedup_wiki40b.py:140-161]()

## Implementation for Wiki40B

The `finish_dedup_wiki40b.py` script implements the deduplication output processing for the Wiki40B dataset:

### Key Parameters

| Parameter | Description |
|-----------|-------------|
| `--data_dir` | Directory containing the original TensorFlow dataset |
| `--save_dir` | Directory to save the deduplicated dataset |
| `--suffixarray_dir` | Directory containing suffix array and size files |
| `--name` | Dataset name (e.g., "wiki40b") |
| `--split` | Dataset split (e.g., "test", "train") |
| `--remove` | Path to the byte ranges file |

Sources: [scripts/finish_dedup_wiki40b.py:127-135]()

### Processing Flow

```mermaid
flowchart TD
    A["Load Byte\nRanges File"] --> B["Parse Byte\nRanges"]
    C["Load Example\nOffsets"] --> D["Map Ranges\nto Examples"]
    B --> D
    D --> E["Process Examples\nin Batches"]
    E --> F["Remove Duplicate\nContent"]
    F --> G["Generate New\nTensorFlow Dataset"]
    G --> H["Reorganize Output\nFiles"]
    
    subgraph "finish_dedup_wiki40b.py"
        A["load_byte_ranges()"]
        B["parse_ranges()"]
        C["load_sizes()"]
        D["map_to_examples()"]
        E["process_batches()"]
        F["run()"]
        G["_generate_examples()"]
        H["move_files()"]
    end
```

Sources: [scripts/finish_dedup_wiki40b.py:56-198]()

### Example Processing

For each example in the dataset:
1. Check if it has any ranges to remove
2. If yes, iterate through the ranges in reverse order (to maintain correct offsets)
3. For each range, remove the content between start and end offsets
4. Return the modified example

The core processing logic is in the `run()` function ([scripts/finish_dedup_wiki40b.py:56-72]()):

```python
def run(args):
    this_idx, row = args
    new_row = {...}  # Initialize with original data
    
    if this_idx in remove_ex:
        for start,end in remove_ex[this_idx][::-1]:  # Process in reverse
            row = row[:start] + row[end:]  # Remove the duplicate content

        new_row['text'] = row
    return new_row
```

Sources: [scripts/finish_dedup_wiki40b.py:56-72]()

### TensorFlow Dataset Generation

The script uses TensorFlow Datasets' `GeneratorBasedBuilder` to create a new dataset:

```mermaid
classDiagram
    class "tfds.core.GeneratorBasedBuilder" {
        +_info()
        +_split_generators()
        +_generate_examples()
    }
    
    class "MyDataset" {
        +_info()
        +_split_generators()
        +_generate_examples()
    }
    
    "tfds.core.GeneratorBasedBuilder" <|-- "MyDataset"
```

Key aspects:
1. Defines the dataset schema in `_info()`
2. Sets up split generators in `_split_generators()`
3. Processes examples and yields them in `_generate_examples()`
4. Uses multiprocessing for parallel processing of examples

Sources: [scripts/finish_dedup_wiki40b.py:74-124]()

## Output Dataset Format

The output is a TensorFlow Dataset with the same structure as the input, but with duplicated content removed. For Wiki40B, this involves:

1. Creating a dataset in the TensorFlow Datasets format
2. Organizing files in the correct directory structure
3. Preserving metadata and dataset info

The final directory structure for Wiki40B is:
```
save_dir_dedup/
└── wiki40b/
    └── en/
        └── 1.3.0/
            ├── dataset_info.json
            ├── wiki40b-train.tfrecord-00000-of-00010
            ├── wiki40b-train.tfrecord-00001-of-00010
            └── ...
```

Sources: [scripts/finish_dedup_wiki40b.py:166-188]()

## Verifying Deduplication

To verify the deduplication was successful:
1. Re-run the deduplication pipeline on the deduplicated dataset
2. The number of duplicates found should be dramatically reduced
3. Any remaining duplicates are typically new sequences that became duplicates after removing other content

In the Wiki40B test example from the README, the number of duplicates drops from 3,374,227 to 374 after deduplication.

Sources: [README.md:227-244]()

## Custom Dataset Processing

For datasets other than Wiki40B, you'll need to:

1. Understand your dataset format and structure
2. Create a custom processing script similar to `finish_dedup_wiki40b.py`
3. Adapt the byte range mapping logic to your dataset's organization
4. Implement appropriate output format generation

The key components to implement include:
- Loading and parsing the byte ranges file
- Mapping global byte ranges to specific examples
- Removing the specified content from each example
- Writing out the deduplicated dataset in the desired format

Sources: [README.md:215-218]()

## Using with Single Files

For single file deduplication, the helper script `scripts/deduplicate_single_file.sh` provides a simpler workflow:

```
bash scripts/deduplicate_single_file.sh [path/to/source] [path/to/destination] [dup_length_threshold] [num_cores]
```

This script handles the entire pipeline from suffix array creation to deduplication output processing for a single file.

Sources: [README.md:264-270]()

---

# Page: Usage Guides

# Usage Guides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/deduplicate_single_file.sh](scripts/deduplicate_single_file.sh)
- [scripts/run_pipeline.sh](scripts/run_pipeline.sh)

</details>



This page provides detailed instructions for using the deduplicate-text-datasets system to remove duplicate content from text datasets. These guides cover the most common use cases: deduplicating a single text file, running the complete pipeline on datasets, and specific instructions for the Wiki40B dataset. For information about the system's architecture, see [System Architecture](#2), and for installation instructions, see [Installation and Setup](#3).

## Deduplicating a Single File

The repository provides a simple script for deduplicating a single text file by removing repeated substrings above a specified length threshold.

### Command Syntax

```bash
bash scripts/deduplicate_single_file.sh [path/to/source] [path/to/destination] [dup_length_threshold] [num_cores]
```

### Parameters

| Parameter | Description |
|-----------|-------------|
| `path/to/source` | Path to the input text file to deduplicate |
| `path/to/destination` | Path where the deduplicated output will be saved |
| `dup_length_threshold` | Minimum length (in bytes) of duplicate sequences to remove |
| `num_cores` | Number of CPU cores to use for parallel processing |

### Example

```bash
bash scripts/deduplicate_single_file.sh data/my_dataset.txt data/my_dataset_dedup.txt 100 8
```

This command will remove all repeated sequences of at least 100 bytes from `my_dataset.txt`, using 8 CPU cores, and save the result as `my_dataset_dedup.txt`.

### Single File Deduplication Process

```mermaid
flowchart LR
    A["Input File"] --> B["make_suffix_array.py"]
    B -->|"suffix_array"| C["self-similar"]
    C -->|"duplicate_regions"| D["collect"]
    D -->|"byte_ranges"| E["finish_single_file.py"]
    E --> F["Deduplicated File"]
```

Sources: [scripts/deduplicate_single_file.sh:1-6]()

## Running the Full Deduplication Pipeline

For deduplicating a dataset that may consist of multiple documents or has a specific format, you can use the full deduplication pipeline.

### Basic Usage

```bash
bash scripts/run_pipeline.sh
```

By default, this script is configured to deduplicate the Wiki40B test dataset. To customize it for your needs, modify the variables at the top of the script:

```bash
TFDS_DIR=/tmp/tensorflow_datasets/  # Source directory for TensorFlow datasets
DATA_DIR=/tmp/data/                # Directory for intermediate files
DATASET=wiki40b                    # Dataset name
SPLIT=test                         # Dataset split (e.g., train, test)
THRESHOLD=100                      # Minimum length of duplicates to remove
CACHE=/tmp/cache/                  # Cache directory for intermediate files
```

### Complete Pipeline Flow

```mermaid
flowchart TD
    A["TensorFlow Dataset"] --> B["load_dataset.py"]
    B -->|"dataset.{split}"| C["make_suffix_array.py"]
    C -->|"dataset.{split}.table.bin"| D["self-similar"]
    D -->|"dups_* and sizes_* files"| E["collect"]
    E -->|"{dataset}.{split}.remove.byterange"| F["finish_dedup script"]
    F --> G["Deduplicated Dataset"]
```

The pipeline consists of these sequential steps:
1. **Load and preprocess** the dataset using `load_dataset.py`
2. **Create a suffix array** for efficient string searching with `make_suffix_array.py`
3. **Find duplicate regions** using the Rust `self-similar` command
4. **Collect byte ranges** to remove with the `collect` command
5. **Generate the deduplicated dataset** using an appropriate `finish_dedup_*.py` script

### Example With Custom Parameters

To run the pipeline with custom parameters, you can set the variables before running:

```bash
TFDS_DIR=~/tensorflow_datasets \
DATA_DIR=./data \
DATASET=c4 \
SPLIT=train \
THRESHOLD=50 \
CACHE=./cache \
bash scripts/run_pipeline.sh
```

Sources: [scripts/run_pipeline.sh:1-17](), [README.md:250-260]()

## Working with Wiki40B

The repository includes specific support for deduplicating the Wiki40B dataset. This section describes how to deduplicate Wiki40B and verify the results.

### Complete Wiki40B Deduplication

```bash
# Step 1: Run the deduplication pipeline
bash scripts/run_pipeline.sh

# Step 2: Generate the deduplicated Wiki40B dataset
python3 scripts/finish_dedup_wiki40b.py --data_dir ~/tensorflow_datasets/ \
    --save_dir /tmp/dedup --name wiki40b --split test \
    --suffixarray_dir data --remove /tmp/wiki40b.test.remove.byterange
```

### Wiki40B Deduplication Process

```mermaid
flowchart TD
    A["Wiki40B Dataset"] --> B["run_pipeline.sh"]
    B -->|"/tmp/wiki40b.test.remove.byterange"| C["finish_dedup_wiki40b.py"]
    C --> D["Deduplicated Wiki40B Dataset"]
    
    subgraph "finish_dedup_wiki40b.py internals"
        E["Read original dataset"] --> F["Apply byte range removals"]
        F --> G["Write deduplicated dataset"]
    end
    
    C --> E
```

### Parameters for finish_dedup_wiki40b.py

| Parameter | Description |
|-----------|-------------|
| `--data_dir` | Directory containing the original Wiki40B dataset |
| `--save_dir` | Directory where the deduplicated dataset will be saved |
| `--name` | Dataset name (usually "wiki40b") |
| `--split` | Dataset split (train, test, validation) |
| `--suffixarray_dir` | Directory containing the suffix array |
| `--remove` | File containing the byte ranges to remove (from `collect`) |

### Verifying Deduplication Results

To verify the deduplication was successful, run the pipeline again on the deduplicated dataset:

```bash
python3 scripts/load_dataset.py --data_dir /tmp/dedup --save_dir data_dedup --name wiki40b --split test
python3 scripts/make_suffix_array.py data_dedup/wiki40b.test
cargo run self-similar --data-file data_dedup/wiki40b.test --length-threshold 100 --cache-dir /tmp/cache --num-threads 8
```

If deduplication was successful, you should see significantly fewer duplicates. For example, the output might change from:

```
Duplicates found: 3,374,227
```

To:

```
Duplicates found: 374
```

Sources: [README.md:224-245]()

## Component-Level System Connections

This diagram shows the connections between the key components of the deduplication system and their corresponding code entities:

```mermaid
classDiagram
    class load_dataset_py {
        load_dataset()
        + Outputs: dataset.{split} file
        + Outputs: dataset.{split}.size file
    }
    
    class make_suffix_array_py {
        make_suffix_array()
        + Outputs: dataset.{split}.table.bin
    }
    
    class self_similar_command {
        self-similar
        --
        + Inputs: data-file
        + Inputs: length-threshold
        + Inputs: cache-dir
        + Inputs: num-threads
        + Outputs: dups_* files
        + Outputs: sizes_* files
    }
    
    class collect_command {
        collect
        --
        + Inputs: data-file
        + Inputs: cache-dir
        + Inputs: length-threshold
        + Outputs: byte ranges to remove
    }
    
    class finish_dedup {
        finish_dedup_wiki40b.py
        finish_single_file.py
        --
        + Inputs: original dataset
        + Inputs: byte ranges to remove
        + Outputs: deduplicated dataset
    }
    
    load_dataset_py --> make_suffix_array_py
    make_suffix_array_py --> self_similar_command
    self_similar_command --> collect_command
    collect_command --> finish_dedup
```

Sources: [README.md:79-130](), [scripts/run_pipeline.sh:8-16]()

## Advanced Usage

For users who need more control over the deduplication process, this section details how to run individual components of the pipeline manually.

### Manually Building a Suffix Array

```bash
# Single-threaded (for smaller files)
cargo run make --data-file [file_path]

# Parallel (for larger files)
python3 scripts/make_suffix_array.py [file_path]
```

The parallel approach is recommended for files larger than a few GB.

### Finding Duplicates

```bash
# Find duplicates within a single file
cargo run self-similar --data-file [path] --length-threshold [bytes] \
    --cache-dir [cache_dir] --num-threads [cores]

# Find duplicates between two different files
cargo run across-similar --data-file-1 [dataset1] --data-file-2 [dataset2] \
    --length-threshold [bytes] --cache-dir [cache_dir] --num-threads [cores]
```

### Collecting Duplicates

```bash
cargo run collect --data-file [file_path] --cache-dir [cache_dir] \
    --length-threshold [bytes] > [output_file]
```

### Querying for Specific Sequences

To count occurrences of a particular sequence in your dataset:

```bash
python3 scripts/count_occurrences.py --suffix [path/to/dataset] \
    --query "example sequence"
```

This will show you how many times the specified sequence appears in the dataset. For tokenized datasets, add the `--tokenize` flag.

### Data Structures and File Formats

```mermaid
flowchart TD
    A["dataset.{split}"] --> |"Content file\nRaw text data"| B["make_suffix_array.py"]
    C["dataset.{split}.size"] --> |"Offset file\nDocument boundaries"| B
    B --> D["dataset.{split}.table.bin"]
    D --> |"Suffix array binary"| E["self-similar"]
    E --> F["dups_{dataset}_{range}"]
    E --> G["sizes_{dataset}_{range}"]
    F --> |"Duplicate pointers"| H["collect"]
    G --> |"Cluster sizes"| H
    H --> I["{dataset}.{split}.remove.byterange"]
    I --> |"Byte ranges to remove"| J["finish_dedup_*.py"]
```

Sources: [README.md:131-187](), [README.md:274-323]()

### Tips for Large Datasets

When working with very large datasets (>100GB):

- Use a machine with as many CPU cores as possible
- Ensure you have at least 2x the dataset size in available RAM
- You may need to increase the maximum number of open files: `ulimit -Sn 1000000`
- Consider running the deduplication in multiple passes (the paper authors ran it twice)
- For datasets like C4 (~300GB), a machine with >600GB RAM and >96 cores is recommended
- Storage requirements include >1TB of free disk space for intermediate files

Sources: [README.md:29-33]()

---

# Page: Deduplicating a Single File

# Deduplicating a Single File

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/deduplicate_single_file.sh](scripts/deduplicate_single_file.sh)

</details>



## Purpose and Scope

This document provides instructions for deduplicating a single text file using the deduplicate-text-datasets toolkit. It covers how to identify and remove duplicate subsequences from a standalone file. For information on deduplicating entire datasets or running the full pipeline, see [Running the Full Pipeline](#6.2).

Sources: [README.md:264-270]()

## Overview

The single file deduplication process identifies and removes duplicate subsequences that exceed a specified minimum length. This technique can significantly reduce redundancy in large text files while preserving most of the original content.

```mermaid
flowchart LR
    A["Input Text File"] --> B["Create Suffix Array"]
    B --> C["Identify Duplicates"]
    C --> D["Collect Duplicate Regions"]
    D --> E["Remove Duplicates"]
    E --> F["Deduplicated Text File"]
```

Sources: [README.md:264-270](), [scripts/deduplicate_single_file.sh:1-6]()

## Quick Start

The repository provides a simple shell script that handles the entire deduplication process:

```
bash scripts/deduplicate_single_file.sh [path/to/source] [path/to/destination] [dup_length_threshold] [num_cores]
```

**Parameters:**
- **path/to/source**: The input file to deduplicate
- **path/to/destination**: Where to save the deduplicated file
- **dup_length_threshold**: Minimum length (in bytes) of duplicate sequences to remove
- **num_cores**: Number of CPU cores to use for parallel processing

**Example:**
```
bash scripts/deduplicate_single_file.sh data/my_document.txt data/my_document_deduped.txt 100 8
```
This command will remove all duplicate sequences of 100 bytes or longer from `my_document.txt` using 8 CPU cores.

Sources: [README.md:264-270](), [scripts/deduplicate_single_file.sh:1-6]()

## Deduplication Process in Detail

### Step 1: Creating a Suffix Array

```mermaid
graph TD
    subgraph "make_suffix_array.py"
        A["Input File"] --> B["Split File into Chunks"]
        B --> C["Generate Suffix Arrays for Chunks"]
        C --> D["Merge Suffix Arrays"]
        D --> E["Complete Suffix Array"]
    end
    
    subgraph "Rust Components"
        F["make_part Command"]
        G["merge Command"]
    end
    
    C --> F
    D --> G
    E --> H["Suffix Array File (.table.bin)"]
```

The first step creates a suffix array for the input file, which is a sorted array of all suffixes in the text. This data structure enables efficient substring searching.

The process:
1. The script calls `make_suffix_array.py` with the input file
2. For large files, the script divides the file into manageable chunks
3. It creates suffix arrays for each chunk in parallel
4. It merges these partial suffix arrays into a complete suffix array
5. The result is stored as `[input_file].table.bin`

Sources: [README.md:286-292](), [scripts/deduplicate_single_file.sh:2]()

### Step 2: Finding Self-Similar Sequences

```mermaid
graph TD
    A["Suffix Array"] --> B["self-similar Command"]
    B --> C{"For each suffix"}
    C --> D["Check for duplicate sequences"]
    D --> E["Record duplicates exceeding threshold"]
    E --> F["Cache duplicate positions"]
    
    subgraph "Output Files"
        G["dups_* Files: Duplicate positions"]
        H["sizes_* Files: Cluster sizes"]
    end
    
    F --> G
    F --> H
```

After creating the suffix array, the system identifies all duplicate sequences that exceed the specified length threshold:

1. The `self-similar` command analyzes the suffix array to find repeated subsequences
2. It identifies all sequences of at least the specified length that appear multiple times
3. The positions of these duplicates are stored in cache files
4. Each duplicate is part of a "cluster" representing the same repeated content

Sources: [README.md:109-136](), [scripts/deduplicate_single_file.sh:3]()

### Step 3: Collecting Duplicate Regions

The next step collects the identified duplicates into a comprehensive list of byte ranges to remove:

1. The `collect` command processes the cache files containing duplicate positions
2. It merges overlapping duplicate regions to avoid redundant removal
3. It outputs a list of byte ranges in the format `[start_byte] [end_byte]`
4. This list represents all regions that should be removed from the original file

Sources: [README.md:161-216](), [scripts/deduplicate_single_file.sh:4]()

### Step 4: Creating the Deduplicated File

```mermaid
graph TD
    A["Original File"] --> D["finish_single_file.py"]
    B["Byte Ranges to Remove"] --> D
    D --> E["Remove Duplicate Regions"]
    E --> F["Deduplicated File"]
```

The final step creates the deduplicated file by removing the identified duplicate regions:

1. The `finish_single_file.py` script takes the original file and the list of byte ranges
2. It creates a new file that excludes all the specified byte ranges
3. The result is a deduplicated version of the original file

Sources: [README.md:216-226](), [scripts/deduplicate_single_file.sh:5]()

## Technical Implementation Details

### Suffix Array Structure

The suffix array is the core data structure that enables efficient duplicate detection:

```mermaid
graph TD
    subgraph "SuffixTable in table.rs"
        A["text: Cow&lt;[u8]&gt;"] 
        B["table: Cow&lt;[u64]&gt;"]
        A --- B
    end
    
    subgraph "Functionality"
        C["new(text): Create new suffix array"]
        D["contains(query): Check if substring exists"]
        E["positions(query): Find all occurrences"]
    end
    
    B --> C
    B --> D
    B --> E
```

The `SuffixTable` structure in [src/table.rs]() maintains:
- The full text of the document as a byte array
- A sorted array of indices representing all suffixes

This implementation uses 64-bit integers to support very large documents and treats everything as byte arrays rather than UTF-8 strings.

Sources: [README.md:35]()

### Memory Efficiency Considerations

For large files, the deduplication process is designed to work with limited memory:

- The suffix array construction can be parallelized across multiple cores
- The system can process files in chunks to avoid loading the entire file into memory
- Intermediate results are stored on disk to reduce memory requirements

For optimal performance on large files:
- Use as many CPU cores as available (the `num_cores` parameter)
- Ensure sufficient disk space for temporary files
- For very large files (>10GB), a machine with >16GB RAM is recommended

Sources: [README.md:31-33]()

## Interpreting Results

After deduplication, you may want to verify the effectiveness of the process. Here are some key metrics to check:

1. **File size reduction**: Compare the sizes of the original and deduplicated files
2. **Remaining duplicates**: Re-run the process on the deduplicated file to check if any duplicates remain

Note that running deduplication once may not remove all duplicates because new duplicates can emerge after the first round of removal. For thorough deduplication, you might need to run the process twice.

Sources: [README.md:228-246]()

## Examples and Use Cases

### Small Text File Example

For a small text file (<1GB):
```
bash scripts/deduplicate_single_file.sh small_data.txt small_data_deduped.txt 50 4
```

This configuration uses a relatively small duplicate threshold (50 bytes) and just 4 cores, suitable for a standard desktop computer.

### Large Document Collection

For a large document collection (>10GB):
```
bash scripts/deduplicate_single_file.sh large_collection.txt large_collection_deduped.txt 100 32
```

This uses a larger duplicate threshold (100 bytes) and 32 cores, appropriate for a high-performance server.

Sources: [README.md:31-33](), [README.md:264-270]()

## Limitations and Considerations

- The deduplication process removes entire sequences that are duplicated, which may break the flow of text
- Using a large length threshold preserves more context but may leave shorter duplicates
- Using a small length threshold removes more duplicates but may create more disjointed text
- For very large files, the process can be resource-intensive
- Tokenization can be used to reduce memory requirements (see [Dataset Loading and Preparation](#5.1))

Sources: [README.md:214-217]()

---

# Page: Running the Full Pipeline

# Running the Full Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/run_pipeline.sh](scripts/run_pipeline.sh)

</details>



This document provides a comprehensive guide to running the complete deduplication pipeline on a dataset. The full pipeline involves loading a dataset, creating a suffix array, finding duplicate substrings, collecting duplicates, and generating a deduplicated version of the dataset.

For information about deduplicating a single file, see [Deduplicating a Single File](#6.1). For specific instructions related to the Wiki40B dataset, see [Working with Wiki40B](#6.3).

## Pipeline Overview

The deduplication pipeline consists of several stages that process a dataset to identify and remove duplicate content. The following diagram shows the relationship between pipeline stages and their implementing code entities:

### Pipeline Stages and Code Components

```mermaid
graph TD
    subgraph "Pipeline Stages"
        l1["1. Dataset Loading"]
        l2["2. Suffix Array Creation"]
        l3["3. Duplicate Detection"]
        l4["4. Duplicate Collection"]
        l5["5. Deduplication Finalization"]
    end
    
    subgraph "Code Entities"
        c1["load_dataset.py"]
        c2["make_suffix_array.py"]
        c3["self-similar (Rust)"]
        c4["collect (Rust)"]
        c5["finish_dedup_wiki40b.py"]
    end
    
    l1 -- "implemented by" --> c1
    l2 -- "implemented by" --> c2
    l3 -- "implemented by" --> c3
    l4 -- "implemented by" --> c4
    l5 -- "implemented by" --> c5
```

Sources: [scripts/run_pipeline.sh:1-18](), [README.md:252-260]()

## Data Flow through the Pipeline

The following diagram illustrates how data flows through the deduplication pipeline, showing the intermediate files created at each step:

### Data Flow Diagram

```mermaid
flowchart TD
    subgraph "Input Data"
        i1["Raw Dataset"]
    end
    
    subgraph "Processing Scripts"
        p1["load_dataset.py"]
        p2["make_suffix_array.py"]
        p3["self-similar"]
        p4["collect"]
        p5["finish_dedup_wiki40b.py"]
    end
    
    subgraph "Intermediate Files"
        f1["data/$DATASET.$SPLIT"]
        f2["data/$DATASET.$SPLIT.size"]
        f3["data/$DATASET.$SPLIT.table.bin"]
        f4["cache/dups_$DATASET.$SPLIT_*"]
        f5["cache/sizes_$DATASET.$SPLIT_*"]
        f6["/tmp/$DATASET.$SPLIT.remove.byterange"]
    end
    
    subgraph "Output Data"
        o1["Deduplicated Dataset"]
    end
    
    i1 --> p1
    p1 --> f1
    p1 --> f2
    f1 --> p2
    p2 --> f3
    f1 --> p3
    f3 --> p3
    p3 --> f4
    p3 --> f5
    f4 --> p4
    f5 --> p4
    p4 --> f6
    f1 --> p5
    f6 --> p5
    p5 --> o1
```

Sources: [scripts/run_pipeline.sh:1-18](), [README.md:252-260]()

## Pipeline Steps

### 1. Loading the Dataset

The first step in the pipeline is to load the dataset and prepare it for deduplication. This is done using the `load_dataset.py` script, which loads a dataset from a source directory and saves it in a format suitable for deduplication.

```bash
python3 scripts/load_dataset.py --data_dir $TFDS_DIR --save_dir $DATA_DIR --name $DATASET --split $SPLIT [--tokenize]
```

Parameters:
- `--data_dir`: Directory containing the original dataset.
- `--save_dir`: Directory where the preprocessed dataset will be saved.
- `--name`: Name of the dataset.
- `--split`: Split of the dataset to load (e.g., "train", "test").
- `--tokenize` (optional): If provided, the dataset will be tokenized using the GPT-2 tokenizer, which can reduce its size by about half.

The script creates two files:
- `$DATA_DIR/$DATASET.$SPLIT`: Contains the entire dataset concatenated into a single file.
- `$DATA_DIR/$DATASET.$SPLIT.size`: Contains the byte offset of where each individual training example begins, in sorted order.

Sources: [README.md:66-77]()

### 2. Creating a Suffix Array

The next step is to create a suffix array for the preprocessed dataset. A suffix array is a data structure that enables efficient string searching, which is essential for finding duplicate content. This is done using the `make_suffix_array.py` script.

```bash
python3 scripts/make_suffix_array.py $DATA_DIR$DATASET.$SPLIT
```

This script creates a file `$DATA_DIR$DATASET.$SPLIT.table.bin` containing the suffix array for the dataset. For large datasets, the script uses parallel processing to efficiently build the suffix array by:

1. Splitting the dataset into manageable chunks.
2. Creating partial suffix arrays for each chunk using the `make_part` Rust command.
3. Merging the partial suffix arrays using the `merge` Rust command.

The suffix array implementation is based on the SA-IS algorithm, which provides linear-time construction. The implementation uses 64-bit integers to handle very large datasets (up to 2^64-1 bytes).

Sources: [README.md:79-88](), [README.md:286-293](), [README.md:35-36]()

### 3. Finding Duplicate Substrings

With the suffix array in place, the next step is to find all repeated substrings of a given length within the dataset. This is done using the `self-similar` command from the Rust implementation.

```bash
cargo run self-similar --data-file $DATA_DIR$DATASET.$SPLIT --length-threshold $THRESHOLD --cache-dir $CACHE --num-threads $NUM_THREADS
```

Parameters:
- `--data-file`: Path to the preprocessed dataset file.
- `--length-threshold`: Minimum length (in bytes) of substrings to consider as duplicates.
- `--cache-dir`: Directory where intermediate results will be stored.
- `--num-threads`: Number of threads to use for parallel processing.

This command identifies all sequences of length `$THRESHOLD` that are repeated more than once in the dataset. The results are stored in the cache directory as:
- `dups_$DATASET_$SPLIT_A-B`: Lists of pointers into the dataset that correspond to sequences repeated multiple times.
- `sizes_$DATASET_$SPLIT_A-B`: Sizes of the duplicate clusters.

Each `dups` file contains duplicates corresponding to items A through B in the suffix array, and each `sizes` file indicates the size of each duplicate cluster.

Sources: [README.md:109-135]()

### 4. Collecting Duplicates

The next step is to collect all the identified duplicates and determine which ranges of bytes should be removed from the dataset. This is done using the `collect` command from the Rust implementation.

```bash
cargo run collect --data-name $DATASET.$SPLIT --cache-dir $CACHE > /tmp/$DATASET.$SPLIT.remove.byterange
```

Parameters:
- `--data-name`: Name of the dataset and split, as used in the cache files.
- `--cache-dir`: Directory containing the cache files from the previous step.

This command analyzes the duplicates identified in the previous step and outputs a list of byte ranges that should be removed from the dataset. Each line in the output file specifies a range of bytes `[start_byte end_byte]` that should be removed. The output is redirected to a file that will be used in the next step.

Sources: [README.md:166-186]()

### 5. Finalizing Deduplication

The final step is to create a deduplicated version of the dataset by removing the identified byte ranges. For the Wiki40B dataset, this is done using the `finish_dedup_wiki40b.py` script.

```bash
python3 scripts/finish_dedup_wiki40b.py --data_dir $TFDS_DIR --save_dir $OUTPUT_DIR --name $DATASET --split $SPLIT --suffixarray_dir $DATA_DIR --remove /tmp/$DATASET.$SPLIT.remove.byterange
```

Parameters:
- `--data_dir`: Directory containing the original dataset.
- `--save_dir`: Directory where the deduplicated dataset will be saved.
- `--name`: Name of the dataset.
- `--split`: Split of the dataset to deduplicate.
- `--suffixarray_dir`: Directory containing the preprocessed dataset and suffix array.
- `--remove`: Path to the file containing the byte ranges to remove.

This script creates a new TensorFlow Dataset directory containing the deduplicated version of the dataset. For datasets other than Wiki40B, you would need to create a custom script to perform this step, as the specific format of the output dataset may vary.

Sources: [README.md:221-226]()

## Running the Complete Pipeline

To run the complete pipeline from start to finish, you can use the provided `run_pipeline.sh` script:

```bash
bash scripts/run_pipeline.sh
```

This script sets default values for the pipeline parameters and runs each step in sequence. The default parameters in the script are:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| TFDS_DIR | /tmp/tensorflow_datasets/ | Directory containing the TensorFlow dataset |
| DATA_DIR | /tmp/data/ | Directory where processed data is saved |
| DATASET | wiki40b | Name of the dataset to process |
| SPLIT | test | Split of the dataset to process |
| THRESHOLD | 100 | Minimum length of duplicates to detect |
| CACHE | /tmp/cache/ | Directory for cache files |

After running the script, you need to complete the final step of creating the deduplicated dataset:

```bash
python3 scripts/finish_dedup_wiki40b.py --data_dir ~/tensorflow_datasets/ --save_dir /tmp/dedup --name wiki40b --split test --suffixarray_dir data --remove /tmp/wiki40b.test.remove.byterange
```

Sources: [README.md:252-260](), [scripts/run_pipeline.sh:1-18]()

## Running Multiple Deduplication Passes

For optimal deduplication, it's recommended to run the pipeline twice. After the first pass, some new duplicates may be created as a result of removing the initial duplicates. Running a second pass will identify and remove these newly created duplicates.

### Two-Pass Deduplication Process

```mermaid
flowchart TD
    A["Original Dataset"] --> B["First Deduplication Pass"]
    B --> C["Partially Deduplicated Dataset"]
    C --> D["Second Deduplication Pass"]
    D --> E["Fully Deduplicated Dataset"]
    
    subgraph "First Pass"
        B1["run_pipeline.sh"]
        B2["finish_dedup_wiki40b.py"]
        B1 --> B2
    end
    
    subgraph "Second Pass"
        D1["run_pipeline.sh"]
        D2["finish_dedup_wiki40b.py"]
        D1 --> D2
    end
    
    B --> B1
    B2 --> C
    C --> D1
    D2 --> E
```

To run a second pass, simply rerun the entire pipeline using the deduplicated dataset as input:

```bash
# First pass (as described above)
bash scripts/run_pipeline.sh

# Create the deduplicated dataset
python3 scripts/finish_dedup_wiki40b.py --data_dir ~/tensorflow_datasets/ --save_dir /tmp/dedup --name wiki40b --split test --suffixarray_dir data --remove /tmp/wiki40b.test.remove.byterange

# Second pass
# Configure the pipeline to use the deduplicated dataset as input
TFDS_DIR=/tmp/dedup
DATA_DIR=/tmp/data_dedup
CACHE=/tmp/cache_dedup

bash scripts/run_pipeline.sh

# Create the final deduplicated dataset
python3 scripts/finish_dedup_wiki40b.py --data_dir /tmp/dedup --save_dir /tmp/dedup_final --name wiki40b --split test --suffixarray_dir $DATA_DIR --remove /tmp/$DATASET.$SPLIT.remove.byterange
```

After running two passes, the number of duplicates should be reduced by several orders of magnitude, often to nearly zero for normal datasets or a few hundred for massive datasets.

Sources: [README.md:242-245]()

## Customizing the Pipeline

### Using Different Datasets

The pipeline can be customized to work with different datasets by modifying the parameters in the `run_pipeline.sh` script or by setting the appropriate environment variables:

```bash
TFDS_DIR=/path/to/tensorflow_datasets/
DATA_DIR=/path/to/data/
DATASET=your_dataset
SPLIT=your_split
THRESHOLD=100
CACHE=/path/to/cache/

bash scripts/run_pipeline.sh
```

### Using Different Deduplication Parameters

You can customize the deduplication process by modifying the threshold parameter, which determines the minimum length of substrings to consider as duplicates:

```bash
THRESHOLD=50  # For 50-byte substrings

bash scripts/run_pipeline.sh
```

If you tokenized your dataset (using the `--tokenize` flag with `load_dataset.py`), you should double the threshold value, as token sequences are typically half the length of byte sequences.

### Creating Custom Deduplication Scripts

For datasets other than Wiki40B, you may need to create a custom script to finalize the deduplication, similar to `finish_dedup_wiki40b.py`. This script should:

1. Load the original dataset and the file containing the byte ranges to remove.
2. Remove the specified byte ranges from the dataset.
3. Save the deduplicated dataset in the desired format.

Sources: [README.md:216-220]()

## Performance Considerations

The deduplication pipeline is designed to handle very large datasets efficiently, but it still requires significant computational resources:

| Dataset Size | RAM Requirement | Storage Requirement | CPU Recommendation |
|--------------|-----------------|---------------------|-------------------|
| <10GB | ~16GB | 2x dataset size | Few cores sufficient |
| ~300GB (C4 size) | >600GB | >1TB | As many as possible (96+ ideal) |

The pipeline uses the following strategies to manage memory efficiently:

1. **Chunked Processing**: Large files are split into manageable chunks, and suffix arrays are created for each chunk independently.
2. **Parallel Processing**: Chunks are processed in parallel to utilize available CPU cores efficiently.
3. **Minimal Memory Footprint**: The Rust implementation uses the smallest possible pointer size for the suffix array based on the dataset size (32-bit, 40-bit, or 48-bit pointers).
4. **Disk-Based Storage**: Intermediate results are stored on disk rather than in memory, allowing for processing of datasets much larger than available RAM.

For optimal performance, set the `--num-threads` parameter to the number of available CPU cores in all relevant commands.

Sources: [README.md:31-33](), [README.md:135-137]()

---

# Page: Working with Wiki40B

# Working with Wiki40B

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/finish_dedup_wiki40b.py](scripts/finish_dedup_wiki40b.py)

</details>



This document provides detailed instructions for deduplicating the Wiki40B dataset using the deduplicate-text-datasets repository. It covers the entire process from loading Wiki40B data to generating a deduplicated version ready for language model training. For general information about the deduplication pipeline, see [Running the Full Pipeline](#6.2). For details about deduplicating single files, see [Deduplicating a Single File](#6.1).

## 1. Overview of Wiki40B

Wiki40B is a clean Wikipedia-based dataset containing over 40 billion words across 40+ languages, stored in TensorFlow Datasets format. Each example in Wiki40B contains a Wikipedia article with metadata such as wikidata_id, version_id, and timestamps.

When working with large language model training datasets like Wiki40B, deduplication is crucial for:
- Reducing training time
- Improving model quality
- Minimizing memorization of duplicated content

Sources: [README.md:1-25]()

## 2. Wiki40B Deduplication Pipeline

The Wiki40B deduplication process follows the general pipeline structure but includes specialized handling for Wiki40B's specific format.

```mermaid
flowchart TD
    subgraph "Wiki40B Deduplication Flow"
        A["Wiki40B Dataset (TFDS)"] --> B["load_dataset.py"]
        B -->|"Preprocessed Data"| C["make_suffix_array.py"]
        C -->|"Suffix Array"| D["self-similar"]
        D -->|"Duplicate Regions"| E["collect"]
        E -->|"Byte Ranges to Remove"| F["finish_dedup_wiki40b.py"]
        F --> G["Deduplicated Wiki40B (TFDS)"]
    end

    subgraph "Dataset Format"
        H["Article Text"] --- I["wikidata_id"]
        I --- J["version_id"] 
        J --- K["timestamp"]
        K --- L["url"]
        L --- M["content-length"]
        M --- N["content-type"]
    end
```

Sources: [README.md:243-262](), [scripts/finish_dedup_wiki40b.py:84-95]()

## 3. Loading and Processing Wiki40B Data

The first step is to load Wiki40B data from TensorFlow Datasets and prepare it for suffix array creation.

### 3.1 Loading Wiki40B

Use the `load_dataset.py` script to load Wiki40B from TensorFlow Datasets:

```
python3 scripts/load_dataset.py --data_dir ~/tensorflow_datasets --save_dir data --name wiki40b --split test
```

This command:
1. Loads Wiki40B from the TensorFlow Datasets directory
2. Creates a concatenated text file (`data/wiki40b.test`)
3. Creates a size file with byte offsets (`data/wiki40b.test.size`)

For the full dataset, you can use `--split train` instead of `--split test`.

Sources: [README.md:66-77]()

### 3.2 Creating the Suffix Array

Next, generate a suffix array for the concatenated Wiki40B data:

```
python3 scripts/make_suffix_array.py data/wiki40b.test
```

This creates a suffix array file at `data/wiki40b.test.table.bin` which enables efficient substring searching for duplicate detection.

Sources: [README.md:81-88]()

## 4. Duplicate Detection and Collection

Once the suffix array is created, you can find and collect duplicates within Wiki40B.

### 4.1 Finding Duplicated Content

Run the `self-similar` command to identify all duplicated content:

```
cargo run self-similar --data-file data/wiki40b.test --length-threshold 100 --cache-dir /tmp/cache --num-threads 8
```

This identifies all sequences of length 100 bytes or more that are repeated within the dataset. For tokenized datasets, consider using a threshold of 50 tokens (approximately 100 bytes).

Sources: [README.md:109-126]()

### 4.2 Collecting Duplicate Ranges

After identifying duplicates, collect them into byte ranges to remove:

```
cargo run collect --data-file data/wiki40b.test --cache-dir /tmp/cache --length-threshold 100 > /tmp/wiki40b.test.remove.byterange
```

This generates a file with byte ranges to remove from the original dataset.

Sources: [README.md:167-186]()

## 5. Wiki40B-Specific Deduplication Completion

The final step uses a specialized script for Wiki40B that preserves its specific format and structure.

### 5.1 Processing Structure

```mermaid
flowchart LR
    subgraph "finish_dedup_wiki40b.py"
        A["Original Wiki40B"] --> B["Load Wiki40B\nfrom TFDS"]
        B --> C["Parse Remove\nByte Ranges"]
        C --> D["Process Articles\nin Parallel"]
        D --> E["Remove Duplicated\nContent"]
        E --> F["Generate New\nTFDS Dataset"]
        F --> G["Reorganize Files to\nMatch Wiki40B Structure"]
    end

    subgraph "Wiki40B Record Processing"
        H["Article with Duplicates"] --> I["Identify Byte\nRanges to Remove"]
        I --> J["Remove Duplicate\nContent"]
        J --> K["Preserve Metadata\n(IDs, timestamps, etc)"]
        K --> L["Cleaned Article"]
    end
```

Sources: [scripts/finish_dedup_wiki40b.py:56-72](), [scripts/finish_dedup_wiki40b.py:126-162]()

### 5.2 Running the Wiki40B Deduplication Finalization

To finalize the deduplication process for Wiki40B, run:

```
python3 scripts/finish_dedup_wiki40b.py --data_dir ~/tensorflow_datasets/ --save_dir /tmp/tfds_wiki40b --name wiki40b --split test --suffixarray_dir data --remove /tmp/wiki40b.test.remove.byterange
```

This script:
1. Loads the original Wiki40B dataset
2. Reads the byte ranges to remove
3. Processes each article to remove duplicated content
4. Preserves all metadata (wikidata_id, version_id, etc.)
5. Creates a new TensorFlow Datasets directory with the deduplicated Wiki40B

The output will be in `/tmp/tfds_wiki40b_dedup`, structured to maintain compatibility with TensorFlow Datasets.

Sources: [README.md:221-226](), [scripts/finish_dedup_wiki40b.py:126-199]()

## 6. Full End-to-End Wiki40B Deduplication

For convenience, you can run the entire Wiki40B deduplication pipeline with just two commands:

```
bash scripts/run_pipeline.sh
python3 scripts/finish_dedup_wiki40b.py --data_dir ~/tensorflow_datasets/ --save_dir /tmp/dedup --name wiki40b --split test --suffixarray_dir data --remove /tmp/wiki40b.test.remove.byterange
```

The first command runs the general pipeline, and the second handles Wiki40B-specific post-processing.

Sources: [README.md:254-261]()

## 7. Verifying Deduplication Success

To verify successful deduplication, you can run the pipeline again on the deduplicated output:

```
python3 scripts/load_dataset.py --data_dir /tmp/tfds_wiki40b_dedup --save_dir data_dedup --name wiki40b --split test
python3 scripts/make_suffix_array.py data_dedup/wiki40b.test
cargo run self-similar --data-file data/wiki40b.test --length-threshold 100 --cache-dir /tmp/cache --num-threads 8
```

After successful deduplication, you should see significantly fewer duplicates. For example, the original Wiki40B test set might have over 3 million duplicates, while the deduplicated version might have only a few hundred.

Sources: [README.md:228-244]()

## 8. Working with Wiki40B Internals

### 8.1 Dataset Format and Structure

Wiki40B in TensorFlow Datasets has the following structure:

| Field | Description | Type |
|-------|-------------|------|
| text | Article content | Text |
| version_id | Wikipedia version ID | Text |
| wikidata_id | Wikidata entity ID | Text |
| timestamp | Creation/edit timestamp | Text |
| url | Wikipedia URL | Text |
| content-length | Length metadata | Text |
| content-type | Content type metadata | Text |

The `finish_dedup_wiki40b.py` script ensures all these fields are preserved while only removing duplicate content from the `text` field.

Sources: [scripts/finish_dedup_wiki40b.py:84-95]()

### 8.2 TFDS Directory Structure Generation

```mermaid
flowchart TD
    A["finish_dedup_wiki40b.py"] --> B["Generate Intermediate\nTFDS Format"]
    B --> C["Reorganize Files"]
    C --> D["Move Files to Final\nWiki40B Structure"]
    
    subgraph "Final Directory Structure"
        E["wiki40b_dedup/"] --> F["wiki40b/"]
        F --> G["en/"]
        G --> H["1.3.0/"]
        H --> I["wiki40b-test.tfrecord-*"]
        H --> J["dataset_info.json"]
    end
```

The deduplication process preserves the specific directory structure required by TensorFlow Datasets, ensuring the deduplicated Wiki40B can be loaded with standard TFDS APIs.

Sources: [scripts/finish_dedup_wiki40b.py:166-198]()

## 9. Common Issues and Solutions

### 9.1 Memory Requirements

Wiki40B deduplication requires substantial memory, especially for the full dataset:
- For the test split (~4GB): 16GB RAM is sufficient
- For the train split (~100GB): 200+GB RAM is recommended

### 9.2 New Duplicates After Deduplication

After deduplication, running the pipeline again might reveal a small number of new duplicates. This is normal and occurs because removing content can create new juxtapositions that form duplicates. Running the pipeline a second time can further reduce these.

Sources: [README.md:228-244]()

### 9.3 File Permission Issues

If you encounter "too many open files" errors, increase your file limit with:
```
ulimit -Sn 1000000
```

Sources: [README.md:88]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/count_occurrences.py](scripts/count_occurrences.py)
- [src/main.rs](src/main.rs)

</details>



## Overview

This page covers advanced usage, optimization techniques, and performance considerations for the deduplicate-text-datasets system. These topics are intended for users who are already familiar with the basic functionality and want to leverage more sophisticated features or optimize the deduplication process for large-scale datasets.

The advanced topics covered include:
- Advanced suffix array queries for sophisticated text matching
- Optimization techniques for processing large datasets
- Memory management strategies
- Performance considerations and tuning
- Cross-dataset deduplication approaches

For basic usage and system architecture, see [System Architecture](#2). For installation instructions, see [Installation and Setup](#3).

Sources: [src/main.rs:16-47]()

## Advanced Suffix Array Querying

The suffix array implementation supports sophisticated querying capabilities beyond basic deduplication, including precise substring occurrence counting and cross-dataset similarity analysis.

### Counting Occurrences

The system provides functionality to count occurrences of specific substrings within a dataset:

```mermaid
flowchart LR
    A["Query String"] --> B["count_occurrences.py"]
    B --> C["Optional Tokenization"]
    C --> D["Rust Binary"]
    D --> E["Binary Search in Suffix Array"]
    E --> F["Count Result"]
    
    subgraph "Implementation Details"
        E --> G["Find First Match"]
        G --> H["Find Last Match"]
        H --> I["Return Difference"]
    end
```

To count occurrences of a sequence:

```bash
python scripts/count_occurrences.py --suffix path/to/data_file --query "query string"
```

Advanced options include:
- `--print_location`: Outputs the position of occurrences
- `--tokenize`: Applies tokenization before searching
- `--load_disk`: Uses memory-mapping for large files

Note that this implementation counts overlapping occurrences, unlike standard string search functions in many programming languages.

Sources: [src/main.rs:633-672](), [scripts/count_occurrences.py:1-99]()

### Finding Training Data Patterns

You can use the suffix array to find patterns that exist in training data:

```bash
./target/debug/dedup_dataset find-training-data --data-file path/to/data --query-file path/to/query
```

This performs efficient parallel pattern matching using suffix arrays, enabling the identification of training patterns across large datasets.

Sources: [src/main.rs:730-805]()

## Optimization for Large Datasets

### Chunked Processing Strategy

For datasets too large to fit in memory, the system implements a chunked processing approach:

```mermaid
flowchart TD
    A["Large Dataset"] --> B["Split into Chunks"]
    B --> C["Chunk 1"]
    B --> D["Chunk 2"]
    B --> E["Chunk N"]
    
    C --> F["make_part Command"]
    D --> F
    E --> F
    
    F --> G["Partial Suffix Arrays"]
    G --> H["merge Command"]
    H --> I["Complete Suffix Array"]
    
    subgraph "Parallel Processing"
        F
    end
    
    subgraph "Memory Management"
        J["HACKSIZE Overlap"] --> H
    end
```

The key components of this strategy:

1. **Partial Suffix Array Creation**:
   - Use `make-part` to create suffix arrays for manageable chunks
   - Enables processing of datasets larger than available memory

2. **Merging Strategy**:
   - The `merge` command combines partial suffix arrays
   - Uses overlapping chunks with a defined `HACKSIZE` to ensure proper merging

3. **Parallel Processing**:
   - Both creation and merging can be parallelized across multiple threads
   - Controlled via the `--num-threads` parameter

Sources: [src/main.rs:588-621](), [src/main.rs:1213-1405]()

### Memory-Efficient Techniques

The system employs several techniques to minimize memory usage:

| Technique | Implementation | Purpose |
|-----------|---------------|---------|
| Streaming | Table streams read in 1MB chunks | Allows processing arrays larger than memory |
| Variable width encoding | Dynamically sized pointers based on dataset size | Reduces suffix array size |
| Memory mapping | `filebuffer` for large files | Efficient access to disk-based data |
| Binary heaps for merging | Used in `cmd_merge` and `cmd_collect` | Efficient sorted merging of results |

For extremely large datasets, you can adjust the ratio parameter to reduce memory footprint at the cost of some performance.

Sources: [src/main.rs:232-272](), [src/main.rs:571-572]()

## Cross-Dataset Deduplication

The system supports identifying duplicates between different datasets, which is useful for deduplicating train/test splits or finding contamination:

```mermaid
flowchart LR
    A["Dataset 1"] --> B["Suffix Array 1"]
    C["Dataset 2"] --> D["Suffix Array 2"]
    
    B --> E["across-similar Command"]
    D --> E
    
    E --> F["Duplicate Regions"]
    F --> G["collect Command"]
    G --> H["Ranges to Remove"]
    
    subgraph "Matching Algorithm"
        I["Compare Suffixes"] --> J["Identify Matching Regions"]
        J --> K["Track Duplicates in Both Directions"]
    end
```

To identify duplicates across datasets:

```bash
./target/debug/dedup_dataset across-similar --data-file-1 train.txt --data-file-2 test.txt --length-threshold 50 --cache-dir ./cache --num-threads 8
```

This performs a merge-like operation between the two suffix arrays, identifying sequences that appear in both datasets according to the specified length threshold.

Sources: [src/main.rs:985-1158]()

## Performance Considerations

### Time Complexity Analysis

The system's algorithms have the following complexity characteristics:

| Operation | Time Complexity | Space Complexity | Notes |
|-----------|----------------|-----------------|-------|
| Suffix Array Construction | O(n) | O(n) | Using SA-IS algorithm |
| Query Search | O(m log n) | O(1) | m = query length, n = text length |
| Merge | O(n log k) | O(k) | k = number of chunks |
| Self-Similar | O(n) | O(1) | Streaming approach |
| Across-Similar | O(n + m) | O(1) | n, m = lengths of datasets |

Note: The merge operation can theoretically degrade to O(n²) in pathological cases with extremely repetitive data, but this is rare with natural language datasets.

Sources: [src/main.rs:808-824](), [src/main.rs:1188-1212]()

### Critical Parameters for Performance Tuning

Several parameters significantly impact performance:

```mermaid
graph TD
    subgraph "Performance Parameters"
        A["--num-threads"] --> B["Parallelization Level"]
        C["--length-threshold"] --> D["Duplicate Detection Sensitivity"]
        E["HACKSIZE Constant"] --> F["Chunk Overlap Size"]
        G["Encoding Ratio"] --> H["Memory Usage"]
    end
    
    subgraph "Trade-offs"
        B --> I["More threads = faster processing/more memory"]
        D --> J["Higher threshold = less duplicates/faster processing"]
        F --> K["Larger HACKSIZE = better correctness/more memory"]
        H --> L["Smaller ratio = less space/more I/O"]
    end
```

Key considerations when tuning these parameters:

1. **Thread Count**: 
   - Increase for faster processing on machines with many cores
   - Each thread requires additional memory
   - Diminishing returns beyond certain point (CPU or I/O bound)

2. **Length Threshold**:
   - Higher values focus on longer duplicates
   - Lower values catch more duplicates but increase processing time
   - Typical values: 50-100 for character-level, 15-30 for token-level

3. **Chunk Size**:
   - For `make-part`, balance between memory constraints and I/O operations
   - Larger chunks minimize merge overhead but require more memory

4. **HACKSIZE**:
   - Default value (100,000) works for most cases
   - Increase if your dataset contains extremely long duplicates

Sources: [src/main.rs:1216-1217](), [src/main.rs:611-612]()

## Memory vs Disk Tradeoffs

The system offers multiple approaches for handling suffix arrays, with tradeoffs between memory usage and performance:

| Approach | Implementation | Pros | Cons |
|---------|---------------|------|------|
| In-memory | `load_disk=False` | Fastest performance | Limited by RAM size |
| Memory-mapped | `load_disk=True` | Handles large files, good performance | Still requires 64-bit addressing space |
| Streaming | TableStream implementation | Minimal memory footprint | Slower, sequential access only |

For optimal performance, use:
1. In-memory for datasets under 25% of RAM size
2. Memory-mapped for datasets under total RAM size
3. Streaming approach for datasets larger than RAM

Sources: [src/main.rs:202-224](), [src/main.rs:232-272]()

## Custom Search Capabilities

The suffix array structure enables advanced search capabilities beyond simple deduplication:

### Binary Search Implementations

The system includes multiple binary search implementations optimized for different scenarios:

1. **Memory-Resident Search** (`find_index_memory`, `is_present_memory`):
   - Fastest option when suffix array fits in memory
   - Used for query lookup or presence testing

2. **Disk-Based Search** (`off_disk_position`):
   - Uses binary search with disk access for each comparison
   - Suitable for enormous suffix arrays

3. **Strided Searches** (via `table_load_*` functions):
   - Support variable-width encodings
   - Optimize memory usage based on dataset size

Sources: [src/main.rs:212-224](), [src/main.rs:442-485](), [src/main.rs:487-535]()

### Advanced Match Finding

For specialized search needs, the system includes methods to find partial matches and longest common prefixes:

```bash
# Find how many characters match between query and dataset
./target/debug/dedup_dataset find-training-data --data-file corpus.txt --query-file query.txt
```

This uses the `find_index_memory` function to identify not just exact matches but the length of the longest matching prefix, which is useful for analyzing partial duplication or training data contamination.

Sources: [src/main.rs:487-535]()

## Conclusion

The deduplicate-text-datasets system provides advanced capabilities for efficient text deduplication at scale. By understanding the performance characteristics, memory management strategies, and advanced querying options, you can optimize the system for your specific use case and dataset size.

For most use cases, start with the standard pipeline described in [Running the Full Pipeline](#6.2), and adjust the parameters based on your dataset characteristics and deduplication requirements. For extremely large datasets or specialized deduplication needs, leverage the techniques described in this page to optimize performance and memory usage.

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)

</details>



This page provides comprehensive guidelines for developers who want to contribute to the deduplicate-text-datasets repository. It covers the contribution process, development environment setup, and code structure to help you get started. For information about using the system, see [Usage Guides](#6).

## Table of Contents

- [Contribution Process](#contribution-process)
- [Development Environment Setup](#development-environment-setup)
- [Codebase Structure](#codebase-structure)
- [Testing Guidelines](#testing-guidelines)
- [Code Style and Standards](#code-style-and-standards)

## Contribution Process

The deduplicate-text-datasets project follows standard Google open source project practices. Here's the process for contributing to the project:

### Contributor License Agreement

Before your contributions can be accepted, you must sign a Contributor License Agreement (CLA). This gives Google permission to use and redistribute your contributions as part of the project.

1. Visit https://cla.developers.google.com/ to check your current agreements or sign a new one
2. You generally only need to submit a CLA once, even if it was for a different Google project

### Contribution Workflow

```mermaid
flowchart TD
    A["Fork Repository"] --> B["Clone Fork"]
    B --> C["Create Branch"]
    C --> D["Make Changes"]
    D --> E["Run Tests"]
    E --> F["Commit Changes"]
    F --> G["Push to GitHub"]
    G --> H["Create Pull Request"]
    H --> I["Code Review"]
    I --> J{Review Passed?}
    J -->|No| D
    J -->|Yes| K["Merge to Main"]
```

Sources: [CONTRIBUTING.md:1-28]()

## Development Environment Setup

The project combines Rust and Python components, requiring setup for both development environments.

### Prerequisites

- Rust (latest stable version)
- Python 3.8 or higher
- Cargo (Rust package manager)
- pip (Python package manager)

### Setup Steps

1. Fork and clone the repository
2. Set up the Rust environment:
   ```bash
   cd deduplicate-text-datasets
   cargo build
   ```
3. Set up the Python environment:
   ```bash
   pip install -r requirements.txt
   ```

### Project Structure Overview

```mermaid
graph TD
    subgraph "Project Components"
        A["Rust Core<br/>(src/)"] --- B["Python Scripts<br/>(*.py)"]
        B --- C["Shell Scripts<br/>(*.sh)"]
    end
    
    subgraph "Development Workflow"
        D["Implement/Fix<br/>Feature"] --- E["Run Tests"]
        E --- F["Submit PR"]
    end
    
    A -.- D
    B -.- D
    C -.- D
```

## Codebase Structure

Understanding the codebase structure is essential for making contributions. The project is organized into three main components:

### 1. Rust Core Components

The performance-critical operations are implemented in Rust. The core components include:

- `SuffixTable`: Core data structure for efficient string searching
- Command implementations: Various commands for the deduplication pipeline

### 2. Python Components

Python scripts handle data loading, processing, and orchestration:

```mermaid
graph LR
    subgraph "Python Components"
        A["load_dataset.py<br/>Dataset Loading"] --- B["make_suffix_array.py<br/>Suffix Array Creation"]
        B --- C["finish_dedup_*.py<br/>Output Processing"]
    end
    
    subgraph "Dependencies"
        D["Rust Binary"] -.- A
        D -.- B
        D -.- C
    end
```

### 3. Shell Scripts

Shell scripts tie everything together and provide easy-to-use interfaces:

- `run_pipeline.sh`: Automates the entire deduplication pipeline
- `deduplicate_single_file.sh`: Provides a simpler interface for single-file deduplication

## Testing Guidelines

When contributing to the project, ensure your changes are properly tested.

### Rust Tests

- Unit tests should be included with all new Rust code
- Run Rust tests with `cargo test`
- Integration tests are in the `tests/` directory

### Python Tests

- Python tests use the pytest framework
- Run Python tests with `python -m pytest`
- Ensure code coverage for new features

### End-to-End Testing

For significant changes, test the entire pipeline:

```mermaid
flowchart TD
    A["Input Dataset"] --> B["load_dataset.py"]
    B --> C["make_suffix_array.py"]
    C --> D["self-similar"]
    D --> E["collect"]
    E --> F["finish_dedup_*.py"]
    F --> G["Verification<br/>Compare output with expected results"]
```

## Code Style and Standards

### Rust Code Style

- Follow the Rust style guide
- Use `cargo fmt` to format code
- Use `cargo clippy` for static analysis

### Python Code Style

- Follow PEP 8 for Python code style
- Use a linter like flake8
- Type hints are encouraged for new Python code

### Commit Message Guidelines

- Use clear, descriptive commit messages
- Start with a concise summary line
- Follow with a detailed description if necessary
- Reference issue numbers when applicable

### Pull Request Process

1. Ensure your code passes all tests
2. Update documentation as needed
3. Describe your changes in the pull request
4. Respond to code review feedback
5. Once approved, your PR will be merged

Sources: [CONTRIBUTING.md:1-28](), [LICENSE:1-202]()

## License Information

All contributions to this project must be made under the terms of the Apache License 2.0. By submitting a pull request, you are agreeing to license your contributions under this license.

Sources: [LICENSE:1-202]()