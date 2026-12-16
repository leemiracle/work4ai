<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/deduplicate-text-datasets · page 7 Advanced Topics · fetched 2026-11-24 -->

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

