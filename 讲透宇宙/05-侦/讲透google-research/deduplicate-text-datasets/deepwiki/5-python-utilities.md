<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/deduplicate-text-datasets · page 5 Python Utilities · fetched 2026-11-24 -->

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

