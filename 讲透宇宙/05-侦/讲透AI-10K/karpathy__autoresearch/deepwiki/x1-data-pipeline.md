<!-- source: DeepWiki mcp.deepwiki.com · repo karpathy/autoresearch · extra page Data Pipeline · fetched 2026-11-19 -->

# Data Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [prepare.py](prepare.py)

</details>



## Purpose and Scope

This page documents the data pipeline in `prepare.py`, covering how the autoresearch system downloads, organizes, and loads training data at runtime. Specifically, this includes: dataset structure and storage, download mechanisms, train/validation split, and the BOS-aligned best-fit packing dataloader implementation.

The pipeline is designed to be immutable; while the agent modifies `train.py`, `prepare.py` remains a fixed infrastructure layer to ensure that all experiments are evaluated on the same data distribution and sequence length [prepare.py:27-32]().

## Dataset Overview

The autoresearch system uses the `climbmix-400b-shuffle` dataset from Hugging Face, a large-scale pretraining corpus stored as parquet shards.

### Dataset Configuration

| Parameter | Value | Location |
|-----------|-------|----------|
| Dataset Name | `climbmix-400b-shuffle` | [prepare.py:41]() |
| Base URL | `https://huggingface.co/datasets/karpathy/climbmix-400b-shuffle/resolve/main` | [prepare.py:41]() |
| Total Shards | 6543 (indices 0-6542) | [prepare.py:42]() |
| Shard Format | Parquet (`.parquet`) | [prepare.py:59]() |
| Cache Location | `~/.cache/autoresearch/data/` | [prepare.py:38-39]() |
| Training Shards | 0-6541 (all except last) | [prepare.py:94-95]() |
| Validation Shard | 6542 (pinned last shard) | [prepare.py:43-44]() |

The train/validation split is deterministic: the last shard (`shard_06542.parquet`) is reserved for validation [prepare.py:43-44](). This ensures consistent evaluation across all experiments.

**Sources:** [prepare.py:38-44](), [prepare.py:91-98]()

---

## Cache Directory Structure

All downloaded data and generated tokenizer artifacts are stored in a persistent cache directory to avoid redundant downloads and compute across experiments.

### Directory Layout

```
~/.cache/autoresearch/
├── data/
│   ├── shard_00000.parquet
│   ├── shard_00001.parquet
│   ├── ...
│   ├── shard_06541.parquet
│   └── shard_06542.parquet    # VAL_SHARD
└── tokenizer/
    ├── tokenizer.pkl          # tiktoken Encoding
    └── token_bytes.pt         # torch.Tensor for BPB calc
```

The `CACHE_DIR` constant defines the root cache location [prepare.py:38](). The `DATA_DIR` contains the raw parquet shards [prepare.py:39](), while `TOKENIZER_DIR` holds the BPE model and the token byte-length lookup table [prepare.py:40]().

**Diagram: Cache Directory Structure**

```mermaid
graph TB
    CACHE["~/.cache/autoresearch/<br/>(CACHE_DIR)"]
    DATA["data/<br/>(DATA_DIR)"]
    TOK["tokenizer/<br/>(TOKENIZER_DIR)"]
    
    CACHE --> DATA
    CACHE --> TOK
    
    DATA --> S0["shard_00000.parquet"]
    DATA --> S1["shard_00001.parquet"]
    DATA --> SDOTS["..."]
    DATA --> S6541["shard_06541.parquet<br/>(Train)"]
    DATA --> S6542["shard_06542.parquet<br/>(VAL_SHARD)"]
    
    TOK --> TPKL["tokenizer.pkl"]
    TOK --> TBYTES["token_bytes.pt"]
    
    subgraph "Training Shards"
        S0
        S1
        SDOTS
        S6541
    end
    
    subgraph "Pinned Validation"
        S6542
    end
```

**Sources:** [prepare.py:38-44](), [prepare.py:143-144]()

---

## Download Mechanism

The data pipeline downloads parquet shards with parallel execution and automatic retry logic via `download_data`.

### Download Functions

#### `download_single_shard(index)`
Downloads a single parquet shard with retry logic [prepare.py:57-88]().
- **Idempotent**: Skips download if file already exists [prepare.py:61-62]().
- **Retry logic**: Up to 5 attempts with exponential backoff (`2 ** attempt`) [prepare.py:65-87]().
- **Atomic writes**: Streams to a `.tmp` file and renames on success to prevent corrupted partial files [prepare.py:70-75]().

#### `download_data(num_shards, download_workers=8)`
Orchestrates parallel downloads of multiple shards using `multiprocessing.Pool` [prepare.py:91-113](). It ensures the pinned `VAL_SHARD` is always included in the download list [prepare.py:96-97]().

**Diagram: Download Process Flow**

```mermaid
sequenceDiagram
    participant Main as "prepare.py main"
    participant DD as "download_data()"
    participant Pool as "multiprocessing.Pool"
    participant DSS as "download_single_shard()"
    participant HF as "Hugging Face"
    participant FS as "File System"
    
    Main->>DD: "download_data(num_shards)"
    
    DD->>FS: "Check existing shards"
    FS-->>DD: "N existing"
    
    alt All shards exist
        DD-->>Main: "Return"
    else Need downloads
        DD->>Pool: "Spawn workers (default 8)"
        
        par Parallel Downloads
            Pool->>DSS: "download_single_shard(idx)"
        end
        
        DSS->>FS: "Check if shard exists"
        alt Shard exists
            DSS-->>Pool: "True"
        else Need download
            loop Retry up to 5 times
                DSS->>HF: "GET parquet stream"
                HF-->>DSS: "Chunks"
                DSS->>FS: "Write to .tmp"
                alt Success
                    DSS->>FS: "Rename .tmp to .parquet"
                    DSS-->>Pool: "True"
                else Failure
                    DSS->>FS: "Cleanup .tmp"
                    DSS->>DSS: "Backoff sleep"
                end
            end
        end
        
        Pool-->>DD: "Results list"
        DD-->>Main: "Report ok/total"
    end
```

**Sources:** [prepare.py:57-113]()

---

## Data Loading at Runtime

During training and evaluation, `prepare.py` provides an infinite iterator over document batches.

### `_document_batches(split, tokenizer_batch_size=128)`
This is an infinite generator that yields batches of raw text strings [prepare.py:243-258]().
- **Split Logic**: If `split="train"`, it excludes the `VAL_FILENAME` [prepare.py:246](). If `split="val"`, it uses *only* the `VAL_FILENAME` [prepare.py:247]().
- **Iteration**: It reads shards sequentially using `pyarrow.parquet.ParquetFile`, then row groups within shards [prepare.py:249-253]().
- **Epoch Tracking**: Increments an `epoch` counter every time it finishes iterating through the assigned shard list [prepare.py:248, 258]().

**Sources:** [prepare.py:243-258]()

---

## BOS-Aligned Best-Fit Packing Dataloader

The `make_dataloader()` function implements a packing algorithm that achieves 100% token utilization (no padding) while ensuring every sequence starts with a BOS token.

### Design Philosophy
The dataloader enforces three invariants:
1. **BOS-aligned**: Every row in the batch starts with the `<|reserved_0|>` (BOS) token [prepare.py:51, 278]().
2. **Best-fit packing**: To minimize document cropping, the loader tries to fit whole documents into the remaining space of a sequence [prepare.py:302-308]().
3. **100% utilization**: If no document fits, it crops the shortest available document to fill the sequence exactly [prepare.py:310-316]().

### Packing Algorithm Implementation
The loader maintains a `doc_buffer` of tokenized documents [prepare.py:269]().

1. **Refill**: When the buffer drops below `buffer_size` (default 1000), it fetches more text batches via `_document_batches`, tokenizes them using the `tiktoken` encoding, and prepends the `BOS_TOKEN` [prepare.py:271-278]().
2. **Packing Loop**: For each row in the batch:
   - It calculates `remaining` space [prepare.py:300]().
   - It performs a linear search for the largest document in the buffer that fits in `remaining` [prepare.py:302-305]().
   - If found, that document is popped and appended to the row [prepare.py:306-308]().
   - If no document fits, it pops the shortest document and crops it to fit exactly [prepare.py:310-316]().
3. **Target Generation**: Targets are simply the inputs shifted by one [prepare.py:320]().

**Diagram: Best-Fit Packing Logic**

```mermaid
flowchart TD
    Start["make_dataloader loop"]
    CheckBuf{"doc_buffer < buffer_size?"}
    Refill["Fetch text batch<br/>Tokenize<br/>Prepend BOS"]
    
    SubRow["For each row in B"]
    CalcRem["remaining = T + 1 - pos"]
    Search["Search doc_buffer for<br/>max(len) <= remaining"]
    
    Found{"Found?"}
    Pack["Append whole doc<br/>pos += len(doc)"]
    Crop["Pop shortest doc<br/>Append first 'remaining' tokens<br/>pos += remaining"]
    
    NextRow{"pos == T + 1?"}
    Yield["Copy to pinned memory<br/>Transfer to GPU<br/>Yield (X, Y, epoch)"]

    Start --> CheckBuf
    CheckBuf -- "Yes" --> Refill
    CheckBuf -- "No" --> SubRow
    Refill --> SubRow
    SubRow --> CalcRem
    CalcRem --> Search
    Search --> Found
    Found -- "Yes" --> Pack
    Found -- "No" --> Crop
    Pack --> NextRow
    Crop --> NextRow
    NextRow -- "No" --> CalcRem
    NextRow -- "Yes" --> Yield
    Yield --> Start
```

**Sources:** [prepare.py:260-321]()

---

## Memory Layout and Pinned Transfers

To maximize training throughput, the dataloader uses pre-allocated pinned memory buffers for asynchronous CPU-to-GPU transfers.

- **`cpu_buffer`**: A pinned `torch.Tensor` of size `2 * B * T` created with `pin_memory=True` [prepare.py:281]().
- **`gpu_buffer`**: A CUDA `torch.Tensor` of the same size [prepare.py:282]().
- **Views**: `cpu_inputs` and `cpu_targets` are views into the pinned buffer [prepare.py:284-285]().

When a batch is ready, it is copied into the pinned CPU buffer and then transferred to the GPU using `non_blocking=True` [prepare.py:319-321](). This allows the CPU to begin packing the next batch while the GPU processes the current one.

**Sources:** [prepare.py:280-321]()

---

## Summary of Constants

| Constant | Value | Description |
|----------|-------|-------------|
| `MAX_SEQ_LEN` | 2048 | The context length `T` used by the dataloader [prepare.py:30](). |
| `BOS_TOKEN` | `<|reserved_0|>` | Prepended to every document in the packing buffer [prepare.py:51, 278](). |
| `VOCAB_SIZE` | 8192 | Total size of the vocabulary including special tokens [prepare.py:45](). |
| `EVAL_TOKENS` | 20,971,520 | Fixed number of tokens used for `val_bpb` calculation [prepare.py:32](). |

**Sources:** [prepare.py:30-51]()

---

