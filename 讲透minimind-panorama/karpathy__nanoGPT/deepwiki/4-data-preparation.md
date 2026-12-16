<!-- source: DeepWiki mcp.deepwiki.com · repo karpathy/nanoGPT · page 4 Data Preparation · fetched 2026-11-26 -->

# Data Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/openwebtext/prepare.py](data/openwebtext/prepare.py)
- [data/shakespeare/prepare.py](data/shakespeare/prepare.py)
- [data/shakespeare_char/prepare.py](data/shakespeare_char/prepare.py)

</details>



## Purpose and Scope

This document explains how raw text data is prepared for training language models in nanoGPT. It covers the data preparation pipeline, the format of processed data, and the specific preparation scripts included in the repository. For information about how this data is used during training, see [Training System](#3).

## Overview

Data preparation in nanoGPT transforms raw text into tokenized binary files that can be efficiently loaded during model training. The repository includes preparation scripts for several datasets, each following a similar pattern but with dataset-specific adaptations.

```mermaid
flowchart TD
    subgraph "Data Preparation Pipeline"
        A["Raw Text Data"] --> B["Tokenization"]
        B --> C["Train/Validation Split"]
        C --> D["Binary File Creation"]
        D --> E["train.bin"]
        D --> F["val.bin"]
        B -- "Character-level only" --> H["Create char-to-id mapping"]
        H --> I["Store metadata (meta.pkl)"]
    end
    
    subgraph "Training Usage"
        E --> G["Training Process (train.py)"]
        F --> G
        I -.-> G
    end
```

Sources: [data/openwebtext/prepare.py](). [data/shakespeare_char/prepare.py](). [data/shakespeare/prepare.py]()

## Data Format and Storage

All datasets are prepared and stored as arrays of integer token IDs in binary files:

- Training data is stored in `train.bin` files
- Validation data is stored in `val.bin` files
- The data type is typically `np.uint16` since the maximum token ID in GPT-2's vocabulary is less than 2^16

During training, these binary files are memory-mapped for efficient access, allowing the system to train on datasets that might not fit entirely in memory.

| Dataset | Training Tokens | Validation Tokens | Training File Size | Format |
|---------|----------------|-------------------|-------------------|--------|
| OpenWebText | ~9B | ~4M | ~17GB | GPT-2 BPE tokens |
| Shakespeare (char) | ~1M | ~111K | Small | Character-level |
| Shakespeare (word) | ~302K | ~36K | Small | GPT-2 BPE tokens |

Sources: [data/openwebtext/prepare.py:76-78](). [data/shakespeare_char/prepare.py:63-68](). [data/shakespeare/prepare.py:32-33]()

## Dataset-Specific Preparation

### OpenWebText Dataset

The OpenWebText dataset is a large corpus of text from the web, similar to the dataset used to train the original GPT-2 model.

```mermaid
flowchart TD
    A["load_dataset('openwebtext')"] --> B["train_test_split(test_size=0.0005)"]
    B --> C1["split_dataset['train']"]
    B --> C2["split_dataset['val']"]
    
    C1 & C2 --> D["process() function"]
    
    subgraph "process()"
        P1["enc.encode_ordinary(text)"] --> P2["append(enc.eot_token)"]
    end
    
    D --> E["tokenized.map()"]
    
    E --> F1["np.memmap('train.bin')"]
    E --> F2["np.memmap('val.bin')"]
    
    subgraph "Binary File Creation"
        M1["Create memmap"] --> M2["Batch with shard()"]
        M2 --> M3["Write concatenated IDs"]
    end
```

The preparation process:
1. Loads the dataset using HuggingFace datasets library
2. Creates a small validation split (0.05% of the data)
3. Tokenizes the text using the GPT-2 BPE tokenizer via tiktoken
4. Appends an end-of-text token to each document
5. Concatenates all tokens and saves them as memory-mapped binary files

Sources: [data/openwebtext/prepare.py:21-74]()

### Shakespeare Character-level Dataset

This preparation treats each character as a token:

```mermaid
flowchart TD
    A["Download tiny Shakespeare"] --> B["Read input.txt"]
    B --> C["Extract unique characters"]
    C --> D["Create stoi/itos mappings"]
    
    D --> E["encode() function"]
    E --> F["Split data (90% train, 10% val)"]
    
    F --> G1["train_ids.tofile('train.bin')"]
    F --> G2["val_ids.tofile('val.bin')"]
    
    D --> H["Save meta.pkl (vocab_size, stoi, itos)"]
    
    subgraph "encode()"
        I["[stoi[c] for c in s]"]
    end
```

Key characteristics:
- Vocabulary size: 65 (unique characters)
- Simple integer mapping for each character
- Metadata (character-to-ID mapping) saved in `meta.pkl` for encoding/decoding
- 90/10 train/validation split

Sources: [data/shakespeare_char/prepare.py:1-68]()

### Shakespeare Token-level Dataset

This preparation uses the standard GPT-2 BPE tokenizer:

```mermaid
flowchart TD
    A["Download tiny Shakespeare"] --> B["Read input.txt"]
    B --> C["Split data (90% train, 10% val)"]
    
    C --> D1["Train text"]
    C --> D2["Validation text"]
    
    D1 & D2 --> E["tiktoken.get_encoding('gpt2')"]
    
    E --> F1["enc.encode_ordinary(train_data)"]
    E --> F2["enc.encode_ordinary(val_data)"]
    
    F1 --> G1["train_ids.tofile('train.bin')"]
    F2 --> G2["val_ids.tofile('val.bin')"]
```

The process:
1. Downloads the tiny Shakespeare dataset
2. Splits data into training (90%) and validation (10%)
3. Tokenizes using tiktoken's GPT-2 encoding
4. Saves the encoded data as binary files

Sources: [data/shakespeare/prepare.py:1-33]()

## Data Usage in Training

The prepared binary data files are used by the training script (`train.py`), which:

```mermaid
flowchart LR
    A["train.bin/val.bin"] --> B["np.memmap (mode='r')"]
    B --> C["get_batch() function"]
    
    subgraph "get_batch()"
        D1["Random starting indices"] --> D2["Extract token sequences"]
        D2 --> D3["Create input/target tensors"]
    end
    
    C --> E["model.forward(idx, targets)"]
    E --> F["Loss calculation"]
    F --> G["Backward pass & optimization"]
```

The memory-mapped approach allows for efficient random access to the token sequences during batch creation, without requiring the entire dataset to be loaded into memory.

## Custom Dataset Preparation

To prepare a custom dataset for nanoGPT, follow these general steps:

1. Load or download your text data
2. Choose a tokenization method:
   - GPT-2 BPE tokenization (recommended for most cases)
   - Character-level tokenization (for smaller datasets or specific applications)
3. Tokenize the text and convert to integer IDs
4. Split into training and validation sets
5. Save as binary files using numpy's `tofile()` or memory-mapped arrays

The binary format allows nanoGPT's training process to efficiently load and process the data, regardless of dataset size.

---

