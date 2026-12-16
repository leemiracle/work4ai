<!-- source: DeepWiki mcp.deepwiki.com · repo karpathy/llm.c · page 5 Data Processing · fetched 2026-11-26 -->

# Data Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/ci_tests.yml](.github/workflows/ci_tests.yml)
- [dev/data/README.md](dev/data/README.md)
- [dev/data/data_common.py](dev/data/data_common.py)
- [dev/data/fineweb.py](dev/data/fineweb.py)
- [dev/data/hellaswag.py](dev/data/hellaswag.py)
- [dev/data/mmlu.py](dev/data/mmlu.py)
- [dev/data/tinyshakespeare.py](dev/data/tinyshakespeare.py)
- [dev/data/tinystories.py](dev/data/tinystories.py)
- [dev/eval/README.md](dev/eval/README.md)
- [dev/eval/export_hf.py](dev/eval/export_hf.py)
- [dev/eval/run_eval.sh](dev/eval/run_eval.sh)
- [dev/eval/summarize_eval.py](dev/eval/summarize_eval.py)
- [dev/test/Makefile](dev/test/Makefile)
- [llmc/dataloader.h](llmc/dataloader.h)
- [llmc/rand.h](llmc/rand.h)
- [requirements.txt](requirements.txt)
- [train_llama3.py](train_llama3.py)

</details>



This page documents the data processing system in `llm.c`, explaining how data is tokenized, stored, and loaded for training large language models. We'll cover the data formats, processing utilities, dataset-specific scripts, and the `DataLoader` implementation that efficiently handles training and evaluation data.

## Overview

The data processing pipeline in `llm.c` consists of two main stages:

1.  **Preprocessing**: Raw text data is tokenized and stored in a binary format using Python scripts.
2.  **Data loading**: During training, data is loaded efficiently by C/CUDA code with support for batching, distributed training, and shuffling.

```mermaid
flowchart LR
    subgraph "Raw Data Sources"
        TS["TinyStories"]
        TS_sh["TinyShakespeare"]
        FW["FineWeb"]
        Eval["Evaluation Datasets"]
    end
    
    subgraph "Preprocessing Scripts"
        TS_py["tinystories.py"]
        TS_sh_py["tinyshakespeare.py"]
        FW_py["fineweb.py"]
        DC["data_common.py"]
    end
    
    subgraph "Tokenized Data"
        Bin["Binary (.bin) Files"]
    end
    
    subgraph "Training Infrastructure"
        DL["DataLoader"]
        EL["EvalLoader"]
        Train["Training Loop"]
    end
    
    TS --> TS_py
    TS_sh --> TS_sh_py
    FW --> FW_py
    
    TS_py --> Bin
    TS_sh_py --> Bin
    FW_py --> Bin
    
    DC --> TS_py
    DC --> TS_sh_py
    DC --> FW_py
    
    Eval --> DC
    
    Bin --> DL
    Bin --> EL
    
    DL --> Train
    EL --> Train
```

Sources: [llmc/dataloader.h:1-5]() , [dev/data/tinystories.py:1-26]() , [dev/data/tinyshakespeare.py:1-22]() , [dev/data/fineweb.py:1-21]() , [dev/data/data_common.py:1-3]()

## Binary Data Format

The `llm.c` codebase uses a custom binary format for storing tokenized data efficiently. This format allows for fast loading during training and avoids the overhead of parsing text.

### Training Data Format

Each binary file for training data follows this structure:

```mermaid
flowchart LR
    subgraph "Binary File Structure"
        H["Header (256 int32s)"]
        T["Tokens (uint16/uint32)"]
    end
    
    subgraph "Header Contents"
        Magic["Magic Number"]
        Version["Version"]
        NTokens["Number of Tokens"]
        Reserved["Reserved Fields"]
    end
    
    H --> Magic
    H --> Version
    H --> NTokens
    H --> Reserved
```

1.  **Header (1024 bytes)**:
    *   256 `int32` values (4 bytes each). [dev/data/data_common.py:49-49]()
    *   Magic number: `20240520` (GPT-2) or `20240801` (LLaMA-3). [dev/data/data_common.py:28-34]()
    *   Version: `1` (GPT-2) or `7` (LLaMA-3). [dev/data/data_common.py:29-35]()
    *   Number of tokens in the file (at index 2). [dev/data/data_common.py:52-52]()
    *   Remaining fields reserved for future use. [dev/data/data_common.py:49-49]()

2.  **Token data**:
    *   For GPT-2: Sequence of `uint16` values. [dev/data/data_common.py:30-30]()
    *   For LLaMA-3: Sequence of `uint32` values. [dev/data/data_common.py:35-35]()
    *   Special tokens (like `<|endoftext|>`) mark document boundaries. [dev/data/fineweb.py:72-72]()

Sources: [dev/data/data_common.py:26-61]() , [llmc/dataloader.h:27-27]()

### Evaluation Data Format

For multiple-choice evaluation datasets (like HellaSwag), a different format is used:

```mermaid
flowchart TD
    subgraph "Evaluation File Structure"
        H["Header (256 int32s)"]
        E1["Example 1"]
        E2["Example 2"]
        EN["..."]
    end
    
    subgraph "Example Structure"
        START["START_EXAMPLE (65535)"]
        BYTES["EXAMPLE_BYTES"]
        INDEX["EXAMPLE_INDEX"]
        LABEL["Correct Label (0-3)"]
        NUM_COMPL["Number of Completions (4)"]
        CTX["Context Tokens"]
        COMPL1["Completion 1 Tokens"]
        COMPL2["Completion 2 Tokens"]
        COMPL3["Completion 3 Tokens"]
        COMPL4["Completion 4 Tokens"]
    end
    
    H --> E1
    H --> E2
    H --> EN
    
    E1 --> START
    START --> BYTES
    BYTES --> INDEX
    INDEX --> LABEL
    LABEL --> NUM_COMPL
    NUM_COMPL --> CTX
    CTX --> COMPL1
    COMPL1 --> COMPL2
    COMPL2 --> COMPL3
    COMPL3 --> COMPL4
```

*   The header includes a magic number (`20240522`), version (`1`), and the number of examples. [dev/data/data_common.py:78-80]()
*   Each example contains:
    *   A delimiter (`65535`). [dev/data/data_common.py:89-89]()
    *   The example byte size (for efficient skipping). [dev/data/data_common.py:109-109]()
    *   Example index, correct label, and number of completions. [dev/data/data_common.py:91-95]()
    *   Context tokens followed by tokens for each possible completion. [dev/data/data_common.py:97-105]()

Sources: [dev/data/data_common.py:62-122]()

## Data Loaders

The `llmc/dataloader.h` file defines two primary data loading structures:

### DataLoader

The `DataLoader` struct is responsible for loading token sequences for training. It supports distributed training by calculating offsets based on `process_rank` and `num_processes`. [llmc/dataloader.h:29-59]()

```mermaid
classDiagram
    class DataLoader {
        +int process_rank
        +int num_processes
        +size_t B
        +size_t T
        +size_t num_tokens
        +glob_t glob_result
        +FILE* tokens_file
        +uint16_t* buffer
        +int* inputs
        +int* targets
        +mt19937_state shuffle_rng
        +int* shard_indices
        +int* intra_shard_indices
        +dataloader_init()
        +dataloader_next_batch()
        +dataloader_reset()
        +dataloader_free()
    }
```

Key elements:
*   **Sharding**: Uses `glob` to find all files matching a pattern. [llmc/dataloader.h:160-160]()
*   **Batch loading**: `dataloader_next_batch` reads `B * T` tokens and sets up `inputs` and `targets` (shifted by 1).
*   **Shuffling**: Supports both shard-level shuffling and intra-shard sample shuffling using `mt19937_state`. [llmc/dataloader.h:114-122]()

Sources: [llmc/dataloader.h:29-180]() , [llmc/rand.h:98-104]()

### EvalLoader

The `EvalLoader` class loads evaluation data from multiple-choice datasets:

```mermaid
classDiagram
    class EvalLoader {
        +int process_rank
        +int num_processes
        +size_t B
        +size_t T
        +FILE* eval_file
        +uint16_t* buffer
        +int num_examples
        +int* inputs
        +int* targets
        +char* mask
        +int* label
        +evalloader_init()
        +evalloader_next_batch()
        +evalloader_stat_losses()
        +evalloader_free()
    }
```

Key features:
*   Supports multiple-choice format with context and completions. [llmc/dataloader.h:251-255]()
*   Uses a `mask` to identify completion tokens for loss calculation.
*   Distributes examples across processes for parallel evaluation.

Sources: [llmc/dataloader.h:251-300]()

## Dataset Preprocessing

### TinyStories

Processes the TinyStories dataset of simple stories. [dev/data/tinystories.py:1-26]()

```python
# Key processing steps
def download():
    # Download from HuggingFace and extract tar.gz
    
def process_shard(shard_index, shard_filename, model_desc):
    # Tokenize stories with either GPT-2 or LLaMA-3 tokenizer
    # Adds EOT token to delimit documents
```

Sources: [dev/data/tinystories.py:43-96]()

### TinyShakespeare

Processes the TinyShakespeare dataset, a collection of Shakespeare's works. [dev/data/tinyshakespeare.py:1-22]()

```python
def tokenize(model_desc):
    # Split text into sections by "\n\n"
    # Tokenize and save first 32,768 tokens as val split
```

Sources: [dev/data/tinyshakespeare.py:47-77]()

### FineWeb

Processes the FineWeb dataset, a high-quality web corpus. [dev/data/fineweb.py:1-21]()

*   Supports `edu` (FineWeb-EDU) and `classic` types. [dev/data/fineweb.py:47-53]()
*   Uses `multiprocessing.Pool` for parallel tokenization. [dev/data/fineweb.py:97-98]()
*   Tokenizes with `tiktoken` (GPT-2) or `AutoTokenizer` (LLaMA-3). [dev/data/fineweb.py:67-89]()

Sources: [dev/data/fineweb.py:37-144]()

## Data Usage in Training

The data loaders feed data into the training loops:

```mermaid
sequenceDiagram
    participant TP as Training Process
    participant DL as DataLoader
    participant Model as Model

    TP->>DL: dataloader_init(pattern, B, T, rank, size, shuffle)
    TP->>DL: dataloader_next_batch()
    DL->>DL: fseek to local_batch_offset_bytes
    DL->>DL: fread tokens into buffer
    DL->>TP: Return inputs/targets pointers
    TP->>Model: Forward pass(inputs)
    TP->>Model: Loss(targets)
    TP->>DL: Request next batch
```

Key interactions:
1.  `dataloader_init` sets up file pointers and calculates shard counts. [llmc/dataloader.h:142-168]()
2.  `dataloader_next_batch` handles shard transitions via `dataloader_advance_`. [llmc/dataloader.h:125-140]()
3.  Each process reads its slice of the batch based on `local_batch_offset_bytes`. [llmc/dataloader.h:157-157]()

Sources: [llmc/dataloader.h:61-180]()

## Distributed Training Support

The data loaders support distributed training with multiple processes:

```mermaid
flowchart TD
    subgraph "Shard Distribution"
        S1["Shard 1"]
        S2["Shard 2"]
    end
    
    subgraph "Process 0"
        P0["DataLoader rank 0"]
        B0["Local Batch Offset: 0"]
    end
    
    subgraph "Process 1"
        P1["DataLoader rank 1"]
        B1["Local Batch Offset: B*T*2 bytes"]
    end
    
    S1 --> P0
    S1 --> P1
    P0 --> B0
    P1 --> B1
```

Each process calculates `total_batch_size_bytes` as `(num_processes * B * T) * sizeof(uint16_t)`. [llmc/dataloader.h:156-156]() This ensures that the global batch is distributed without overlap across all workers.

Sources: [llmc/dataloader.h:142-158]()

## File Format Tables

### Training Data File Headers

| Offset | Size | Description | GPT-2 Value | LLaMA-3 Value |
| :--- | :--- | :--- | :--- | :--- |
| 0 | 4 | Magic number | `20240520` | `20240801` |
| 4 | 4 | Version | `1` | `7` |
| 8 | 4 | Token count | (varies) | (varies) |
| 12 | 1012 | Reserved | 0 | 0 |

Sources: [dev/data/data_common.py:26-37]() , [dev/data/data_common.py:49-53]()

### Evaluation Data File Headers

| Offset | Size | Description | Value |
| :--- | :--- | :--- | :--- |
| 0 | 4 | Magic number | `20240522` |
| 4 | 4 | Version | `1` |
| 8 | 4 | Example count | (varies) |
| 12 | 4 | Max example bytes | (varies) |

Sources: [dev/data/data_common.py:77-81]()

## Tokenization Utilities

Both GPT-2 and LLaMA-3 tokenizers are supported via `data_common.py`:

*   **GPT-2**: Uses `tiktoken` with `uint16` tokens. [dev/data/data_common.py:30-30]()
*   **LLaMA-3**: Uses `transformers` with `uint32` tokens. [dev/data/data_common.py:35-35]()

Common utility `write_datafile` handles the header construction and binary writing. [dev/data/data_common.py:39-61]()

## Random Utilities

The `llmc/rand.h` file provides a Mersenne Twister implementation (`mt19937_state`) that is numerically identical to PyTorch. [llmc/rand.h:1-2]()

*   `manual_seed`: Initializes the MT state. [llmc/rand.h:106-116]()
*   `randint32`: Generates 32-bit random integers. [llmc/rand.h:134-146]()
*   `normal_`: Fills a buffer with Gaussian distributed numbers using the Box-Muller transform. [llmc/rand.h:167-195]()

Sources: [llmc/rand.h:1-240]()

---

