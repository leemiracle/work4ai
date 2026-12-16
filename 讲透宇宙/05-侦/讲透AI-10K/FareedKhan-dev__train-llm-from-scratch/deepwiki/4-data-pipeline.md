<!-- source: DeepWiki mcp.deepwiki.com · repo FareedKhan-dev/train-llm-from-scratch · page 4 Data Pipeline · fetched 2026-11-19 -->

# Data Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data_loader/__init__.py](data_loader/__init__.py)
- [data_loader/data_loader.py](data_loader/data_loader.py)
- [scripts/data_download.py](scripts/data_download.py)
- [scripts/data_preprocess.py](scripts/data_preprocess.py)

</details>



The Data Pipeline is the foundation of the language model training process in the `train-llm-from-scratch` repository. It handles the workflow from acquiring raw data to delivering properly formatted token batches to the training loop. This page covers the complete data processing workflow from raw text acquisition to batch generation.

For information about how these batches are used during training, see [Training System](#3).

## Overview

The Data Pipeline consists of three main components:

1.  **Data Download**: Acquires raw text data from the PILE dataset.
2.  **Data Preprocessing**: Tokenizes text into token IDs and stores in HDF5 format.
3.  **Data Loading**: Provides batched token sequences during training, including specialized iterators for post-training.

For details on the acquisition and preprocessing scripts, see [Data Acquisition and Preprocessing](#4.1). For details on the iterators used during training, see [Data Loading](#4.2).

## Data Pipeline Architecture

```mermaid
flowchart LR
    subgraph "Data Pipeline Flow"
        A["download_dataset() <br> in scripts/data_download.py"] --> |"PILE .jsonl.zst files"| B["process_files() <br> in scripts/data_preprocess.py"]
        B --> |"HDF5 token dataset"| C["get_batch_iterator() <br> in data_loader/data_loader.py"]
    end
    
    C --> |"xb, yb tensor batches"| D["Training Loop"]
```

Sources:
- [scripts/data_download.py:29-57]()
- [scripts/data_preprocess.py:10-80]()
- [data_loader/data_loader.py:6-63]()

## Data Download

The first stage of the pipeline handles downloading raw data from the PILE dataset, which is hosted on Hugging Face.

### Download Process

```mermaid
flowchart TD
    A["Start"] --> B{"Check if files already exist"}
    B -->|"No"| C["download_file()"]
    B -->|"Yes"| D["Skip download"]
    C --> |"Save using tqdm progress bar"| E[".jsonl.zst files in data/train and data/val"]
    D --> F["End"]
    E --> F
```

The `download_dataset` function [scripts/data_download.py:29-57]() manages the retrieval of the PILE dataset:

1.  Downloads validation data from `VAL_URL` [scripts/data_download.py:9]().
2.  Downloads training data files from `TRAIN_URLS` [scripts/data_download.py:10]() (up to 65 files).
3.  Stores files in user-specified directories using `requests` streaming [scripts/data_download.py:22]().
4.  Skips files that have already been downloaded to save bandwidth.
5.  Shows download progress with `tqdm`.

For more details, see [Data Acquisition and Preprocessing](#4.1).

Sources:
- [scripts/data_download.py:8-11]()
- [scripts/data_download.py:12-28]()
- [scripts/data_download.py:29-57]()
- [scripts/data_download.py:62-78]()

## Data Preprocessing

The second stage converts the downloaded raw text data into tokenized format suitable for training.

### Preprocessing Workflow

```mermaid
flowchart TD
    A["Input .jsonl.zst files"] --> B["zstd.open()"]
    B --> C["json.loads()"]
    C --> D["Extract 'text' field"]
    D --> E["tiktoken.encode()"]
    E --> F["Append <|endoftext|> token"]
    F --> G["Store in HDF5 'tokens' dataset"]
```

The `process_files` function [scripts/data_preprocess.py:10-80]() implements the preprocessing logic:

1.  Opens compressed JSONL files using `zstandard` [scripts/data_preprocess.py:46]().
2.  Parses each line as a JSON object [scripts/data_preprocess.py:51]().
3.  Extracts text from the `text` field and tokenizes using `tiktoken` (default: `r50k_base`) [scripts/data_preprocess.py:29-56]().
4.  Appends an `<|endoftext|>` token to each sequence [scripts/data_preprocess.py:56]().
5.  Stores token IDs in an HDF5 `tokens` dataset [scripts/data_preprocess.py:34]() for efficient random access during training.

For more details, see [Data Acquisition and Preprocessing](#4.1).

Sources:
- [scripts/data_preprocess.py:10-79]()
- [scripts/data_preprocess.py:81-116]()

## Data Loading

The final stage of the pipeline provides batches of tokens to the training loop using the `get_batch_iterator` function [data_loader/data_loader.py:6-63]().

### Data Loading Process

```mermaid
flowchart TD
    A["HDF5 file with 'tokens' dataset"] --> B["h5py.File()"]
    B --> C["Calculate n_examples"]
    C --> D["Shuffle example indices"]
    D --> E["Select batch indices"]
    E --> F["Extract token sequences"]
    F --> G["Split into xb and yb tensors"]
    G --> H["Yield batch to training loop"]
    H --> I{"End of examples?"}
    I -->|"Yes"| J["Shuffle and reset"]
    I -->|"No"| E
    J --> K["Increment epoch counter"]
    K --> E
```

The data loading component:

1.  Opens the HDF5 file containing tokenized data [data_loader/data_loader.py:20]().
2.  Calculates the number of possible sequences based on `context_length` [data_loader/data_loader.py:29]().
3.  Shuffles indices for randomized access [data_loader/data_loader.py:33]().
4.  Extracts sequences of length `context_length + 1` [data_loader/data_loader.py:52]().
5.  Splits into input sequences (`xb`) and target sequences (`yb`) [data_loader/data_loader.py:55-56]().
6.  Yields batches as PyTorch tensors.
7.  Tracks and reports epoch completions [data_loader/data_loader.py:45]().

For details on SFT, Preference, and RL-prompt iterators, see [Data Loading](#4.2).

### Batch Formation

```mermaid
flowchart LR
    subgraph "Original Token Sequence"
        A["Token 0"] --> B["Token 1"] --> C["Token 2"] --> D["..."] --> E["Token N"]
    end
    
    subgraph "Input Sequence (xb)"
        A2["Token 0"] --> B2["Token 1"] --> C2["Token 2"] --> D2["..."] --> E2["Token context_length-1"]
    end
    
    subgraph "Target Sequence (yb)"
        B3["Token 1"] --> C3["Token 2"] --> D3["..."] --> E3["Token context_length-1"] --> F3["Token context_length"]
    end
```

Sources:
- [data_loader/data_loader.py:6-62]()
- [data_loader/__init__.py:1]()

## Data Format Transformations

The following diagram illustrates how data is transformed throughout the pipeline, bridging the natural language space to code entities:

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        A1["Raw Text in JSONL"]
    end
    
    subgraph "Code Entity Space"
        B1["tiktoken.get_encoding('r50k_base')"]
        C1["h5py.File('tokens')"]
        D1["torch.Tensor (xb, yb)"]
    end
    
    A1 -->|"scripts/data_preprocess.py"| B1
    B1 -->|"scripts/data_preprocess.py"| C1
    C1 -->|"data_loader/data_loader.py"| D1
```

Sources:
- [scripts/data_preprocess.py:29-64]()
- [data_loader/data_loader.py:52-56]()

## Usage Examples

### Downloading the Dataset

```bash
python scripts/data_download.py --train_max 5 --train_dir data/train --val_dir data/val
```

### Preprocessing the Dataset

```bash
python scripts/data_preprocess.py --train_dir data/train --val_dir data/val \
  --out_train_file data/train/pile_train.h5 --out_val_file data/val/pile_dev.h5 \
  --tokenizer_name r50k_base --max_data 1000
```

### Integrating with Training Loop

```python
from data_loader.data_loader import get_batch_iterator

train_iter = get_batch_iterator(
    data_path="data/train/pile_train.h5",
    batch_size=32,
    context_length=1024,
    device="cuda"
)

# In training loop
for xb, yb in train_iter:
    # xb: input sequences [32, 1024]
    # yb: target sequences [32, 1024]
    ...
```

Sources:
- [scripts/data_download.py:58-78]()
- [scripts/data_preprocess.py:81-116]()
- [data_loader/data_loader.py:64-78]()

---

