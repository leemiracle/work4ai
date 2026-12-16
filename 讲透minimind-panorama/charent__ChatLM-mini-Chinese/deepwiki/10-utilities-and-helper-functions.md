<!-- source: DeepWiki mcp.deepwiki.com · repo charent/ChatLM-mini-Chinese · page 10 Utilities and Helper Functions · fetched 2026-11-26 -->

# Utilities and Helper Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [utils/functions.py](utils/functions.py)
- [utils/logger.py](utils/logger.py)

</details>



This document provides detailed information about the utility functions and helper classes used throughout the ChatLM-mini-Chinese system. These utilities provide essential support for core functionalities across model training, data processing, evaluation, and deployment components.

## Overview of Utility Components

The ChatLM-mini-Chinese project includes several utility modules that provide reusable functionality across the system. These utilities are organized into logical groups based on their purpose:

```mermaid
flowchart TB
    Utilities["Utility Components"]
    
    Utilities --> TrainingUtils["Training Utilities"]
    Utilities --> DataUtils["Data Processing Utilities"]
    Utilities --> EvalUtils["Evaluation Metrics"]
    Utilities --> ConfigUtils["Configuration Utilities"]
    Utilities --> SystemUtils["System Utilities"]
    Utilities --> LoggingUtils["Logging Utilities"]
    
    TrainingUtils --> MyTrainerCallback["MyTrainerCallback"]
    
    DataUtils --> DropDatasetDuplicate["DropDatasetDuplicate"]
    DataUtils --> TextProcessing["Text Processing Functions"]
    
    EvalUtils --> F1Metrics["F1/Precision/Recall"]
    EvalUtils --> BleuScore["BLEU Score Implementation"]
    
    ConfigUtils --> T5Config["T5 Configuration Conversion"]
    ConfigUtils --> JsonConfig["JSON Configuration Utilities"]
    
    SystemUtils --> DiskSpace["Disk Space Check"]
    SystemUtils --> FileUtils["File Path Utilities"]
    
    LoggingUtils --> Logger["Custom Logger"]
    
    classDef default font-size:14px;
```

Sources: [utils/functions.py:1-378](), [utils/logger.py:1-104]()

## Training Utilities

### MyTrainerCallback

`MyTrainerCallback` extends Hugging Face's `TrainerCallback` to provide enhanced functionality during training, particularly for optimizing memory usage on systems with limited VRAM.

```mermaid
classDiagram
    class TrainerCallback {
        +on_log()
        +on_epoch_end()
        +...other methods
    }
    
    class MyTrainerCallback {
        +log_cnt: int
        +on_log(args, state, control, **kwargs)
        +on_epoch_end(args, state, control, **kwargs)
    }
    
    TrainerCallback <|-- MyTrainerCallback
    
    note for MyTrainerCallback "Manages CUDA memory\nForces model saving at epoch end"
```

This callback performs two key functions:
1. **Memory Management**: Periodically clears CUDA cache to prevent out-of-memory (OOM) errors on low-VRAM systems
2. **Checkpoint Management**: Forces model saving at the end of each training epoch by setting `control.should_save = True`

Sources: [utils/functions.py:26-43]()

## Data Processing Utilities

### Document Deduplication

The `DropDatasetDuplicate` class provides efficient detection and removal of duplicate or highly similar documents from a dataset using MinHash Locality-Sensitive Hashing (LSH).

```mermaid
classDiagram
    class MinHashLSH {
        +insert()
        +query()
    }
    
    class DropDatasetDuplicate {
        +similar_index_cluster: defaultdict
        +data_lsh: MinHashLSH
        +num_perm: int
        +add_doc(index, doc)
        +get_duplicate_indexs()
    }
    
    DropDatasetDuplicate --> MinHashLSH: uses
    
    note for DropDatasetDuplicate "Detects similar documents\nusing MinHash LSH algorithm"
```

Key features:
- Uses the MinHash LSH algorithm for efficient similarity detection
- Configurable similarity threshold (default: 0.85)
- Removes punctuation and special characters before comparison
- Returns indices of duplicate documents for removal

Usage example:
```python
deduplicator = DropDatasetDuplicate(threshold=0.85)
for i, doc in enumerate(documents):
    deduplicator.add_doc(i, doc)
duplicate_indices = deduplicator.get_duplicate_indexs()
```

Sources: [utils/functions.py:58-101]()

### Text Processing Functions

The utility module provides several text processing functions:

| Function | Purpose | Description |
|----------|---------|-------------|
| `fixed_response()` | Response truncation repair | Finds the last valid ending punctuation mark in a truncated response |
| `fixed_space()` | Space normalization | Removes single spaces while preserving double spaces (reduced to single) |
| `_get_doc_mini_hash()` | Document hashing | Creates a MinHash signature for document similarity comparison |

Additionally, the module defines regular expressions for text processing:
- `NON_CHAR`: Matches non-Chinese, non-English, non-digit, and non-underscore characters
- `END_PUN`: Set of ending punctuation symbols used for response fixing

Sources: [utils/functions.py:23-24](), [utils/functions.py:47-57](), [utils/functions.py:193-223]()

## Evaluation Metrics

The utility module implements several evaluation metrics for assessing model performance:

### F1 Score Calculation

The `f1_p_r_compute()` function calculates F1 score, precision, and recall for subject-predicate-object (SPO) triples, with special handling for song and album relationships.

```python
f1, precision, recall = f1_p_r_compute(spo_list_pred, spo_list_true, repair=True)
```

Sources: [utils/functions.py:123-190]()

### BLEU Score Implementation

The system provides a custom BLEU score implementation with the following functions:

| Function | Purpose |
|----------|---------|
| `get_bleu4_score()` | Calculates BLEU-4 score between reference and output texts |
| `extract_Ngram()` | Extracts n-grams from text for BLEU calculation |

The custom implementation allows for both string and list inputs and handles brevity penalty calculation.

Sources: [utils/functions.py:288-351]()

## Configuration Utilities

### T5 Configuration Conversion

The `get_T5_config()` function converts the user-defined `T5ModelConfig` into a Hugging Face `T5Config` object, setting appropriate model parameters:

```python
t5_config = get_T5_config(user_config, vocab_size, decoder_start_token_id, eos_token_id)
```

Key parameters include model dimensions, number of layers, and token IDs.

Sources: [utils/functions.py:104-121]()

### JSON Configuration Handling

Two key functions handle JSON configuration:

1. `json_to_dataclass()`: Converts a JSON file to a Python dataclass for type-safe configuration
2. `save_model_config()`: Saves model configuration dictionary to a JSON file

```mermaid
flowchart LR
    JSON["JSON File"] --> JsonToDataclass["json_to_dataclass()"]
    JsonToDataclass --> DataClass["Python Dataclass"]
    
    ConfigDict["Config Dictionary"] --> SaveModelConfig["save_model_config()"]
    SaveModelConfig --> OutputJSON["Output JSON File"]
```

Sources: [utils/functions.py:249-362]()

## System Utilities

### Filesystem Utilities

The module provides several filesystem utility functions:

| Function | Purpose | Description |
|----------|---------|-------------|
| `get_free_space_of_disk()` | Disk space checking | Returns available space in GB for a specified folder |
| `get_path_of_suffix_files()` | File discovery | Finds all files with a specific suffix in a directory tree |
| `my_average()` | Safe average calculation | Calculates average of a list, returns 0.0 for empty lists |

The `get_free_space_of_disk()` function is cross-platform, supporting both Windows and POSIX systems.

Sources: [utils/functions.py:225-286](), [utils/functions.py:240-246]()

## Logging System

### Custom Logger

The `Logger` class provides a customizable logging solution with support for:
- Console output with color-coded log levels
- File output with configurable paths
- Independent control of console and file logging

```mermaid
classDiagram
    class Logger {
        -stdout_logger: Logger
        -file_logger: Logger
        +__init__(logger_name, level, std_out, save2file, file_name)
        +info(message, std_out, save_to_file)
        +debug(message, std_out, save_to_file)
        +warning(message, std_out, save_to_file)
        +error(message, std_out, save_to_file)
    }
    
    class logging.Logger {
        +setLevel()
        +addHandler()
        +...other methods
    }
    
    Logger --> "2" logging.Logger: contains
    
    note for Logger "Custom logger with both\nconsole and file output"
```

Usage example:
```python
logger = Logger('train', std_out=True, save2file=True)
logger.info('Starting training')  # Console only
logger.info('Model saved', save_to_file=True)  # Both console and file
```

The logger automatically creates the `logs` directory if it doesn't exist and uses timestamp-based filenames by default.

Sources: [utils/logger.py:1-104]()

## Integration with Training Pipeline

The utility functions integrate with the training pipeline at various points:

```mermaid
flowchart TB
    subgraph "Training Pipeline"
        PreProcessing["Data Preprocessing"]
        ModelTraining["Model Training"]
        Evaluation["Model Evaluation"]
        ModelSaving["Model Saving"]
    end
    
    subgraph "Utility Functions"
        DropDatasetDuplicate["DropDatasetDuplicate"]
        TextProcessing["Text Processing"]
        MyTrainerCallback["MyTrainerCallback"]
        MetricFunctions["Evaluation Metrics"]
        ConfigUtils["Configuration Utilities"]
        LoggingSystem["Logger"]
        DiskUtils["Disk/File Utilities"]
    end
    
    PreProcessing --> DropDatasetDuplicate
    PreProcessing --> TextProcessing
    
    ModelTraining --> MyTrainerCallback
    ModelTraining --> LoggingSystem
    
    Evaluation --> MetricFunctions
    
    ModelSaving --> ConfigUtils
    ModelSaving --> DiskUtils
```

Sources: [utils/functions.py:1-378](), [utils/logger.py:1-104]()

## Summary

The utilities and helper functions provide essential support for the core components of the ChatLM-mini-Chinese system. These modular, reusable components handle common tasks such as:

- Memory management during training
- Data deduplication and cleaning
- Model configuration and conversion
- Performance evaluation
- Logging and file management

These utilities are designed to be efficient and work well on systems with limited resources, supporting the project's goal of making language model training and inference accessible on consumer hardware.