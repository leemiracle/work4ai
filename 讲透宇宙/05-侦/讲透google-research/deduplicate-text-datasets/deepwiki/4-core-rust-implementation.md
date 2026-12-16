<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/deduplicate-text-datasets · page 4 Core Rust Implementation · fetched 2026-11-24 -->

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

