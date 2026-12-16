<!-- source: DeepWiki mcp.deepwiki.com · repo EleutherAI/pile_dedupe · page 3 Core Deduplication Pipeline · fetched 2026-11-18 -->

# Core Deduplication Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [dedupe.py](dedupe.py)
- [generate_minhashes.py](generate_minhashes.py)
- [yield_deduped_pile.py](yield_deduped_pile.py)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the three-stage deduplication pipeline that processes The Pile dataset to identify and remove duplicate documents. The pipeline consists of MinHash generation, LSH-based duplicate detection, and deduplicated data access through a generator interface.

For step-by-step instructions on running the pipeline, see [Getting Started](#2). For detailed documentation of individual pipeline stages, see [MinHash Generation](#3.1), [LSH Deduplication](#3.2), and [Accessing Deduplicated Data](#3.3). For information about the supporting infrastructure that enables pipeline operations, see [Supporting Systems](#4).

## Pipeline Overview

The deduplication pipeline transforms The Pile dataset (~210M documents) into a deduplicated version by processing documents through three sequential stages. Each stage produces intermediate output that serves as input to the next stage, with comprehensive checkpointing and error recovery throughout.

### High-Level Pipeline Flow

```mermaid
flowchart TD
    Input["pile/ directory<br/>~210M documents<br/>*.jsonl.zst files"]
    
    Stage1["`**Stage 1: MinHash Generation**
    generate_minhashes.py
    --process_count`"]
    
    Inter1["`generated_minhashes/
    minhashes_*.pkl
    checkpoint.pkl`"]
    
    Stage2["`**Stage 2: LSH Deduplication** 
    dedupe.py
    --lsh_threshold`"]
    
    Inter2["`pile_duplicates/
    duplicates_*.pkl
    lsh.pkl`"]
    
    Stage3["`**Stage 3: Deduplicated Access**
    yield_deduped_pile()
    Generator Interface`"]
    
    Output["Deduplicated Document Stream<br/>(offset, document) tuples"]
    
    Input --> Stage1
    Stage1 --> Inter1
    Inter1 --> Stage2
    Stage2 --> Inter2
    Inter2 --> Stage3
    Stage3 --> Output
    
    Verify["`working_with_minhashes.py
    (Optional Verification)`"]
    Inspect["`working_with_duplicates.py
    (Optional Inspection)`"]
    
    Inter1 -.-> Verify
    Inter2 -.-> Inspect
```

Sources: [README.md:17-24](), [generate_minhashes.py:1-20](), [dedupe.py:1-17](), [yield_deduped_pile.py:1-15]()

## Data Flow Architecture

The pipeline implements a staged architecture where each component operates on specific data formats and interfaces with well-defined input/output contracts.

### Core Component Interactions

```mermaid
graph TB
    subgraph "Input Layer"
        pile_dir["pile/ directory"]
        pile_stats["pile_statistics.json<br/>get_pile_statistics()"]
    end
    
    subgraph "Stage 1: generate_minhashes.py"
        yield_pile["yield_pile()<br/>Document Iterator"]
        extract_ngrams["extract_ngrams()<br/>5-gram Extraction"]
        generate_minhash["generate_minhash()<br/>MinHash → LeanMinHash"]
        process_batch["process_batch()<br/>Multiprocessing Pool"]
        checkpoint_mgmt["Checkpoint Management<br/>checkpoint.pkl"]
    end
    
    subgraph "Intermediate Storage 1"
        minhashes_pkl["minhashes_*.pkl<br/>(offset, LeanMinHash)"]
    end
    
    subgraph "Stage 2: dedupe.py" 
        yield_minhashes["yield_minhashes()<br/>MinHash Iterator"]
        load_create_lsh["load_or_create_lsh()<br/>MinHashLSH Index"]
        lsh_query["lsh.query()<br/>Duplicate Detection"]
        save_duplicate_batch["save_duplicate_batch()<br/>Batch Persistence"]
    end
    
    subgraph "Intermediate Storage 2"
        duplicates_pkl["duplicates_*.pkl<br/>(offset, [duplicates])"]
        duplicates_smol["duplicates_smol_*.pkl<br/>[offsets only]"]
        lsh_pkl["lsh.pkl<br/>MinHashLSH Index"]
    end
    
    subgraph "Stage 3: yield_deduped_pile.py"
        yield_duplicates["yield_duplicates()<br/>Duplicate Offset Iterator"]
        filter_logic["Document Filtering Logic"]
        deduped_generator["yield_deduped_pile()<br/>Final Generator"]
    end
    
    pile_dir --> yield_pile
    pile_stats --> yield_pile
    yield_pile --> extract_ngrams
    extract_ngrams --> generate_minhash
    generate_minhash --> process_batch
    process_batch --> minhashes_pkl
    process_batch --> checkpoint_mgmt
    
    minhashes_pkl --> yield_minhashes
    yield_minhashes --> load_create_lsh
    load_create_lsh --> lsh_query
    lsh_query --> save_duplicate_batch
    save_duplicate_batch --> duplicates_pkl
    save_duplicate_batch --> duplicates_smol
    save_duplicate_batch --> lsh_pkl
    
    duplicates_pkl --> yield_duplicates
    duplicates_smol --> yield_duplicates
    yield_duplicates --> filter_logic
    pile_dir --> filter_logic
    filter_logic --> deduped_generator
```

Sources: [generate_minhashes.py:39-216](), [dedupe.py:37-135](), [yield_deduped_pile.py:27-54]()

## Stage Coordination and Data Contracts

### Inter-Stage Data Formats

Each pipeline stage expects specific input formats and produces standardized outputs that serve as contracts between components:

| Stage | Input Format | Output Format | Key Functions |
|-------|-------------|---------------|---------------|
| MinHash Generation | `pile/*.jsonl.zst` files | `minhashes_*.pkl` containing `(offset, LeanMinHash)` tuples | `yield_pile()`, `generate_minhash()` |
| LSH Deduplication | `minhashes_*.pkl` files | `duplicates_*.pkl` containing `(offset, [duplicate_offsets])` tuples | `yield_minhashes()`, `lsh.query()` |
| Deduplicated Access | `duplicates_*.pkl` + original pile | Generator yielding `(offset, document)` for non-duplicates | `yield_duplicates()`, `yield_deduped_pile()` |

### Batch Processing Strategy

```mermaid
sequenceDiagram
    participant GM as "generate_minhashes.py"
    participant FS1 as "generated_minhashes/"
    participant DD as "dedupe.py" 
    participant FS2 as "pile_duplicates/"
    participant YDP as "yield_deduped_pile.py"
    
    Note over GM: Batch Size: 100K documents
    GM->>FS1: minhashes_0.pkl<br/>(100K minhashes)
    GM->>FS1: minhashes_100000.pkl<br/>(100K minhashes)
    GM->>FS1: checkpoint.pkl<br/>(progress tracking)
    
    Note over DD: Load all minhashes into LSH
    DD->>FS1: Read all minhashes_*.pkl
    DD->>DD: Build MinHashLSH index
    
    Note over DD: Save Frequency: 1M duplicates
    DD->>FS2: duplicates_0000.pkl<br/>(1M duplicate entries)
    DD->>FS2: duplicates_smol_0000.pkl<br/>(offsets only)
    DD->>FS2: lsh.pkl<br/>(LSH index cache)
    
    Note over YDP: Stream processing
    YDP->>FS2: Load duplicate offsets
    YDP->>YDP: Filter pile documents
    YDP->>YDP: Yield non-duplicates
```

Sources: [generate_minhashes.py:168-201](), [dedupe.py:89-116](), [yield_deduped_pile.py:40-54]()

## Configuration Parameters and Thresholds

### Critical Configuration Options

The pipeline behavior is controlled by several key parameters that affect both performance and deduplication quality:

| Parameter | Location | Default | Impact |
|-----------|----------|---------|---------|
| `--process_count` | `generate_minhashes.py` | 4 | Multiprocessing parallelism for MinHash generation |
| `--lsh_threshold` | `dedupe.py` | 0.5 | Jaccard similarity threshold for duplicate detection |
| `num_perm` | MinHash creation | 10 | Number of permutations in MinHash signature |
| `batch_size` | MinHash generation | 100,000 | Documents per processing batch |
| `save_frequency` | Duplicate detection | 1,000,000 | Duplicates per output file |

### Threshold Selection Impact

```mermaid
graph LR
    subgraph "LSH Threshold Effects"
        Low["Lower Threshold<br/>(< 0.5)<br/>More Aggressive<br/>Deduplication"]
        Default["Default Threshold<br/>(0.5)<br/>Balanced<br/>Approach"]
        High["Higher Threshold<br/>(> 0.5)<br/>Conservative<br/>Deduplication"]
    end
    
    Low --> FalsePos["Higher False<br/>Positives"]
    Default --> Balanced["Recommended<br/>Balance"]
    High --> FalseNeg["Higher False<br/>Negatives"]
    
    FalsePos --> MoreRemoved["More Documents<br/>Removed"]
    Balanced --> OptimalRemoval["Optimal Document<br/>Removal"]
    FalseNeg --> FewerRemoved["Fewer Documents<br/>Removed"]
```

Sources: [dedupe.py:15-16](), [dedupe.py:52-53](), [README.md:23]()

## Error Handling and Recovery Mechanisms

### Checkpoint and Transaction Safety

The pipeline implements comprehensive error recovery through atomic transactions and checkpoint systems:

#### MinHash Generation Recovery

```mermaid
stateDiagram-v2
    [*] --> CheckTransaction
    CheckTransaction --> TransactionActive: transaction.lock exists
    CheckTransaction --> CheckCheckpoint: no transaction.lock
    
    TransactionActive --> RestoreCheckpoint: Restore from checkpoint_old.pkl
    RestoreCheckpoint --> CheckCheckpoint
    
    CheckCheckpoint --> ResumeFromCheckpoint: checkpoint.pkl exists
    CheckCheckpoint --> StartFromBeginning: no checkpoint.pkl
    
    ResumeFromCheckpoint --> ProcessBatch
    StartFromBeginning --> ProcessBatch
    
    ProcessBatch --> BeginTransaction: Batch complete
    BeginTransaction --> SaveMinHashes
    SaveMinHashes --> UpdateCheckpoint
    UpdateCheckpoint --> CommitTransaction
    CommitTransaction --> ProcessBatch: More batches
    CommitTransaction --> [*]: Complete
```

#### Completion Tracking

The pipeline uses completion markers to prevent redundant processing:

- `dedupe.done` file indicates LSH deduplication completion [dedupe.py:79-82]()
- Checkpoint files track MinHash generation progress [generate_minhashes.py:144-167]()
- Transaction locks ensure atomic operations [generate_minhashes.py:84-126]()

Sources: [generate_minhashes.py:135-202](), [dedupe.py:75-82]()

## Performance and Scalability Characteristics

### Memory Management Strategy

The pipeline is designed to handle large datasets through streaming and batch processing:

| Component | Memory Strategy | Key Implementation |
|-----------|----------------|-------------------|
| Document Processing | Streaming with generators | `yield_pile()` iterator |
| MinHash Generation | Multiprocess batching | 100K document batches |
| LSH Index | In-memory with persistence | `MinHashLSH` with pickle caching |
| Duplicate Detection | Batch output | 1M duplicates per file |
| Final Access | Streaming generator | `yield_deduped_pile()` |

### Disk Space Monitoring

The system includes proactive disk space management:

```python
def ensure_disk_space():
    usage = shutil.disk_usage(".")
    assert((usage.free / usage.total) > 0.05)
```

This function ensures at least 5% free disk space remains during processing [dedupe.py:41-43]().

Sources: [generate_minhashes.py:168-201](), [dedupe.py:89-116](), [yield_deduped_pile.py:27-54](), [dedupe.py:41-43]()

---

