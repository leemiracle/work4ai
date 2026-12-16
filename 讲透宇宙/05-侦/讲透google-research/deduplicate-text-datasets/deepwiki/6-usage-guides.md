<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/deduplicate-text-datasets · page 6 Usage Guides · fetched 2026-11-24 -->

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

