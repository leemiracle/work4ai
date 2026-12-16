<!-- source: DeepWiki mcp.deepwiki.com · repo karpathy/autoresearch · page 9 Reference · fetched 2026-11-19 -->

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [prepare.py](prepare.py)
- [train.py](train.py)

</details>



This page provides quick-reference documentation for files, commands, and parameters in the autoresearch system. Use this page for fast lookup of code entities, command syntax, and configuration values.

---

## 9.1. File Reference

### Repository Files

**File System Organization**

```mermaid
graph TB
    subgraph repo["Repository Root"]
        prepare["prepare.py<br/>IMMUTABLE<br/>download_data(), train_tokenizer(),<br/>make_dataloader(), evaluate_bpb()"]
        train["train.py<br/>MUTABLE<br/>GPT, MuonAdamW, training_loop()"]
        program["program.md<br/>HUMAN-EDITABLE<br/>Agent instructions"]
        pyproject["pyproject.toml<br/>CONFIG<br/>Dependencies"]
        results["results.tsv<br/>GENERATED<br/>commit|val_bpb|memory_gb|status|desc"]
        analysis["analysis.ipynb<br/>TOOL<br/>Visualization"]
        runlog["run.log<br/>GENERATED<br/>Per-run output"]
        gitignore[".gitignore<br/>CONFIG<br/>Excludes cache/artifacts"]
    end
    
    subgraph cache["~/.cache/autoresearch/"]
        datadir["data/<br/>shard_*.parquet<br/>6543 shards"]
        tokpkl["tokenizer.pkl<br/>tiktoken.Encoding"]
        tokbytes["token_bytes.pt<br/>torch.Tensor"]
    end
    
    prepare -.->|"creates"| datadir
    prepare -.->|"creates"| tokpkl
    prepare -.->|"creates"| tokbytes
    train -->|"imports from"| prepare
    train -->|"reads"| datadir
    train -->|"reads"| tokpkl
    train -->|"reads"| tokbytes
    train -->|"writes"| runlog
    runlog -.->|"parsed into"| results
    results -.->|"read by"| analysis
```

Sources: [README.md:11-15](), [README.md:52-59]()

### Core Files

| File | Modification Policy | Purpose | Key Code Entities |
|------|---------------------|---------|-------------------|
| `prepare.py` | **IMMUTABLE** (never modify) | Data preparation and evaluation infrastructure | `download_data()`, `train_tokenizer()`, `make_dataloader()`, `evaluate_bpb()`, `Tokenizer` |
| `train.py` | **MUTABLE** (agent modifies) | Model architecture, optimizer, training loop | `GPT`, `CausalSelfAttention`, `MLP`, `MuonAdamW`, `GPTConfig` |
| `program.md` | **HUMAN-EDITABLE** | Research objectives and agent instructions | Agent protocol, decision rules |
| `pyproject.toml` | **CONFIG** | Python dependencies | `torch`, `tiktoken`, `rustbpe`, `pyarrow` |
| `results.tsv` | **GENERATED** | Tab-separated experiment log | Columns: `commit`, `val_bpb`, `memory_gb`, `status`, `description` |
| `analysis.ipynb` | **TOOL** | Post-experiment visualization | Plotting code, statistics computation |
| `run.log` | **GENERATED** | Per-experiment console output | Training logs, metrics, errors |

Sources: [README.md:11-16](), [README.md:52-59]()

### Cache Directory Structure

**Cache Directory Layout**

```mermaid
graph TB
    cache["~/.cache/autoresearch/<br/>CACHE_DIR"]
    
    cache --> data["data/<br/>DATA_DIR"]
    cache --> tokenizer["tokenizer/<br/>TOKENIZER_DIR"]
    
    data --> shard0["shard_00000.parquet"]
    data --> shardN["..."]
    data --> shard6542["shard_06542.parquet<br/>VAL_SHARD"]
    
    tokenizer --> tokpkl["tokenizer.pkl<br/>tiktoken.Encoding object"]
    tokenizer --> tokbytes["token_bytes.pt<br/>torch.Tensor"]
```

| Path | Variable Name | Content | Created By |
|------|---------------|---------|------------|
| `~/.cache/autoresearch/` | `CACHE_DIR` | Cache root directory | [prepare.py:38]() |
| `~/.cache/autoresearch/data/` | `DATA_DIR` | Parquet data shards | [prepare.py:39]() |
| `~/.cache/autoresearch/tokenizer/` | `TOKENIZER_DIR` | Tokenizer artifacts | [prepare.py:40]() |
| `.../data/shard_06542.parquet` | `VAL_SHARD` | Validation data (last shard) | [prepare.py:43-44]() |
| `.../tokenizer/tokenizer.pkl` | — | Trained BPE tokenizer | [prepare.py:143]() |
| `.../tokenizer/token_bytes.pt` | — | UTF-8 byte length lookup table | [prepare.py:144]() |

Sources: [prepare.py:38-45](), [prepare.py:141-188]()

---

## 9.2. Command Reference

### Setup Commands (One-Time)

| Command | Purpose | Duration | Output |
|---------|---------|----------|--------|
| `curl -LsSf https://astral.sh/uv/install.sh \| sh` | Install `uv` manager | ~10 sec | `uv` binary |
| `uv sync` | Install dependencies | ~1-2 min | `.venv/` populated |
| `uv run prepare.py` | Full data/tokenizer prep | ~2-5 min | Cache populated |
| `uv run prepare.py --num-shards 8` | Partial data download | ~1 min | Testing cache |

Sources: [README.md:25-34](), [prepare.py:5-10]()

### Experiment Commands

| Command | Purpose | Duration | Output |
|---------|---------|----------|--------|
| `uv run train.py` | Run single experiment | ~5-6 min | `run.log` |
| `git commit -m "desc"` | Log experiment change | Instant | New Git commit |
| `git reset HEAD~1` | Discard failed experiment | Instant | Reverts `train.py` |

Sources: [README.md:36-37](), [README.md:63-64]()

---

## 9.3. Constants and Parameters

### Infrastructure Constants (prepare.py)

**Fixed System Parameters**

```mermaid
graph TB
    subgraph prepare["prepare.py Constants"]
        MAX_SEQ_LEN["MAX_SEQ_LEN = 2048"]
        TIME_BUDGET["TIME_BUDGET = 300"]
        EVAL_TOKENS["EVAL_TOKENS = 40 * 524288"]
        VOCAB_SIZE["VOCAB_SIZE = 8192"]
    end
    
    subgraph functions["prepare.py Functions"]
        dataloader["make_dataloader()"]
        evaluate["evaluate_bpb()"]
    end
    
    MAX_SEQ_LEN --> dataloader
    MAX_SEQ_LEN --> evaluate
    EVAL_TOKENS --> evaluate
    VOCAB_SIZE --> evaluate
```

| Constant | Value | Purpose | Location |
|----------|-------|---------|----------|
| `MAX_SEQ_LEN` | 2048 | Context length | [prepare.py:30]() |
| `TIME_BUDGET` | 300 | 5-minute limit (seconds) | [prepare.py:31]() |
| `EVAL_TOKENS` | 20,971,520 | Validation token count | [prepare.py:32]() |
| `VOCAB_SIZE` | 8192 | BPE vocabulary size | [prepare.py:45]() |
| `SPLIT_PATTERN`| GPT-4 style | BPE regex pattern | [prepare.py:48]() |

Sources: [prepare.py:30-51]()

### Model Hyperparameters (train.py)

**Agent-Modifiable Parameters**

```mermaid
graph TB
    subgraph config["GPTConfig (train.py)"]
        n_layer["n_layer = 12"]
        n_head["n_head = 6"]
        n_embd["n_embd = 768"]
        window["window_pattern = 'SSSL'"]
    end
    
    subgraph loop["Training Loop"]
        TOTAL_BATCH["TOTAL_BATCH_SIZE = 2**19"]
        DEVICE_BATCH["DEVICE_BATCH_SIZE = 16"]
    end
```

| Parameter | Default | Purpose | Location |
|-----------|---------|---------|----------|
| `n_layer` | 12 | Number of transformer blocks | [train.py:36]() |
| `n_head` | 6 | Number of attention heads | [train.py:37]() |
| `n_embd` | 768 | Embedding dimension | [train.py:39]() |
| `window_pattern`| `"SSSL"` | Sliding window attention pattern | [train.py:40]() |
| `TOTAL_BATCH_SIZE` | 524,288 | Target tokens per update | [train.py:270]() |
| `DEVICE_BATCH_SIZE`| 16 | Per-step batch size | [train.py:271]() |

Sources: [train.py:32-41](), [train.py:270-271]()

---

## Key Function Signatures

### prepare.py Exports

| Function | Signature | Purpose |
|----------|-----------|---------|
| `make_dataloader` | `(tokenizer, B, T, split)` | Yields (x, y, epoch) |
| `evaluate_bpb` | `(model, tokenizer, batch_size)` | Computes validation BPB |
| `Tokenizer` | `class` | BPE encoding/decoding |

Sources: [prepare.py:260-349]()

### train.py Components

| Class/Function | Purpose | Location |
|----------------|---------|----------|
| `GPT` | Core transformer model | [train.py:124]() |
| `CausalSelfAttention` | Attention with optional Value Embedding | [train.py:61]() |
| `MuonAdamW` | Hybrid matrix/vector optimizer | [train.py:214]() |
| `has_ve` | Value Embedding layer logic | [train.py:47]() |

Sources: [train.py:47-214]()

---

