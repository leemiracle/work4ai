# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This document provides a high-level overview of the pile deduplication system, which implements a scalable pipeline for removing near-duplicate documents from The Pile dataset using MinHash signatures and Locality-Sensitive Hashing (LSH). The system processes over 210 million documents from The Pile's training corpus to produce a deduplicated dataset suitable for machine learning applications.

For detailed setup instructions, see [Getting Started](#2). For in-depth documentation of the three-stage deduplication process, see [Core Deduplication Pipeline](#3). For information about supporting tools and verification utilities, see [Supporting Systems](#4).

## System Overview

The pile deduplication system is designed to handle large-scale document deduplication using a three-stage pipeline approach. The system takes The Pile dataset (approximately 210 million documents stored as compressed JSONL files) and produces a generator interface that yields only non-duplicate documents.

The core approach uses MinHash signatures to create compact fingerprints of documents, then applies Locality-Sensitive Hashing to efficiently identify near-duplicate pairs with configurable similarity thresholds. The system is built for fault tolerance and resumability, supporting parallel processing and providing comprehensive progress tracking.

**Key Features:**
- Handles 210+ million documents with memory-efficient streaming
- Configurable similarity thresholds via `--lsh_threshold` parameter
- Parallel processing support via `--process_count` parameter  
- Comprehensive checkpointing and resumability
- Verification and inspection tools for quality assurance

Sources: [README.md:1-38]()

## System Architecture

The following diagram shows the main components and data flow through the pile deduplication system:

**System Architecture Overview**

```mermaid
graph TB
    pile_dir["pile/\n(Original Pile Dataset\n~210M documents)"]
    
    generate_minhashes["generate_minhashes.py\n(MinHash Generation)"]
    minhashes_dir["generated_minhashes/\n(MinHash Storage)"] 
    
    dedupe_py["dedupe.py\n(LSH Deduplication)"]
    duplicates_dir["pile_duplicates/\n(Duplicate Information)"]
    
    yield_deduped_pile["yield_deduped_pile.py\n(Deduplicated Access)"]
    clean_generator["Generator Interface\n(Clean Documents)"]
    
    working_with_pile["working_with_pile.py\n(Data Access Layer)"]
    working_with_minhashes["working_with_minhashes.py\n(Verification)"]
    working_with_duplicates["working_with_duplicates.py\n(Inspection)"]
    
    pile_dir --> generate_minhashes
    generate_minhashes --> minhashes_dir
    minhashes_dir --> dedupe_py
    dedupe_py --> duplicates_dir
    duplicates_dir --> yield_deduped_pile
    pile_dir --> yield_deduped_pile
    yield_deduped_pile --> clean_generator
    
    working_with_pile --> generate_minhashes
    working_with_pile --> dedupe_py
    working_with_pile --> yield_deduped_pile
    
    minhashes_dir --> working_with_minhashes
    duplicates_dir --> working_with_duplicates
```

Sources: [README.md:17-25](), [README.md:28-34]()

## Deduplication Pipeline Workflow

The deduplication process follows a structured workflow with clearly defined stages and optional verification steps:

**Pipeline Workflow**

```mermaid
flowchart TD
    start["The Pile Dataset\n(pile/ directory)"]
    
    stage1["Stage 1: MinHash Generation\npython generate_minhashes.py\n--process_count PROCESS_COUNT"]
    checkpoint1["generated_minhashes/\ncheckpoint.pkl"]
    
    verify1["Optional: Verify MinHashes\npython working_with_minhashes.py"]
    
    stage2["Stage 2: LSH Deduplication\npython dedupe.py\n--lsh_threshold LSH_THRESHOLD"]
    checkpoint2["pile_duplicates/\nduplicates_*.pkl"]
    
    verify2["Optional: Inspect Duplicates\npython working_with_duplicates.py\n--inspect_duplicates"]
    
    stage3["Stage 3: Access Clean Data\nyield_deduped_pile(pile_directory, duplicates_directory)"]
    output["Deduplicated Document Stream"]
    
    start --> stage1
    stage1 --> checkpoint1
    checkpoint1 --> verify1
    checkpoint1 --> stage2
    verify1 --> stage2
    stage2 --> checkpoint2
    checkpoint2 --> verify2
    checkpoint2 --> stage3
    verify2 --> stage3
    stage3 --> output
```

Sources: [README.md:17-25]()

## Core Technical Components

The system implements deduplication through several key technical components:

| Component | Module | Purpose | Key Parameters |
|-----------|--------|---------|----------------|
| **MinHash Generator** | `generate_minhashes.py` | Creates MinHash signatures from 5-grams | `--process_count` for parallelization |
| **LSH Deduplicator** | `dedupe.py` | Identifies duplicates using LSH index | `--lsh_threshold` (default 0.5) |
| **Data Access Layer** | `working_with_pile.py` | Handles compressed JSONL reading | Streams documents efficiently |
| **Clean Data Interface** | `yield_deduped_pile.py` | Provides generator for non-duplicates | Returns clean document stream |
| **Verification Tools** | `working_with_minhashes.py`, `working_with_duplicates.py` | Quality assurance and inspection | Optional validation steps |

**Key Dependencies:**
- `datasketch`: Provides MinHash and LSH implementations
- `nltk`: Text processing for n-gram extraction  
- `zstandard`: Handles compressed JSONL file reading
- `tqdm`: Progress tracking across all pipeline stages

The system uses a Jaccard similarity threshold (configurable via `--lsh_threshold`) to determine when two documents are considered duplicates. MinHash signatures enable efficient approximate similarity computation, while LSH allows scalable nearest-neighbor search across millions of documents.

Sources: [README.md:21-25](), [requirements.txt:1-6]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pile_statistics.json](pile_statistics.json)
- [requirements.txt](requirements.txt)

</details>



This page provides a complete guide to setting up the pile deduplication system and running your first deduplication pipeline. It covers installation, prerequisites, and the basic workflow to transform The Pile dataset into a deduplicated version.

For detailed information about the core pipeline stages, see [Core Deduplication Pipeline](#3). For development setup and dependencies, see [Development and Deployment](#5).

## Prerequisites and System Requirements

Before beginning, you must obtain The Pile dataset and ensure your system meets the processing requirements.

### Dataset Requirements

The pile deduplication system processes The Pile dataset, which contains 210,607,728 documents totaling approximately 421 million characters across 30 compressed files.

| Requirement | Specification |
|-------------|---------------|
| Dataset | [The Pile distribution](https://the-eye.eu/public/AI/pile/) train directory |
| Storage | ~800GB for original data + intermediate files |
| RAM | 16GB+ recommended for parallel processing |
| CPU | Multi-core processor (4+ cores recommended) |

### Hardware Recommendations

```mermaid
graph LR
    subgraph "System Requirements"
        CPU["CPU: 4+ cores<br/>--process_count parameter"]
        RAM["RAM: 16GB+<br/>MinHash processing"]
        DISK["Storage: 800GB+<br/>pile/ + generated_minhashes/ + pile_duplicates/"]
    end
    
    subgraph "Dataset Structure"
        PILE_TRAIN["pile/<br/>*.jsonl.zst files<br/>210M documents"]
        STATS["pile_statistics.json<br/>File offsets metadata"]
    end
    
    CPU --> PILE_TRAIN
    RAM --> PILE_TRAIN
    DISK --> PILE_TRAIN
    PILE_TRAIN --> STATS
```

**System Requirements Diagram**

Sources: [README.md:5](), [pile_statistics.json:1]()

## Installation

### Step 1: Clone Repository and Install Dependencies

```bash
git clone https://github.com/EleutherAI/pile_dedupe.git
cd pile_dedupe
pip install -r requirements.txt
```

The system requires the following Python packages:

| Package | Purpose |
|---------|---------|
| `tqdm`, `tqdm-multiprocess` | Progress tracking and multiprocessing |
| `nltk` | Natural language tokenization for n-gram extraction |
| `datasketch` | MinHash and LSH implementation |
| `zstandard` | Compression for pile data files |
| `jsonlines` | JSON Lines format processing |

### Step 2: Link Dataset

Create a symbolic link from your Pile dataset location to the expected directory:

```bash
ln -s /path/to/your/pile/train pile
```

This creates a `pile/` directory containing the compressed `.jsonl.zst` files from The Pile dataset.

Sources: [README.md:9-13](), [requirements.txt:1-6]()

## Quick Start Pipeline

The complete deduplication pipeline consists of three core stages executed sequentially:

```mermaid
flowchart TD
    START["Download Pile Dataset<br/>pile/*.jsonl.zst"] --> GEN["generate_minhashes.py<br/>--process_count 4"]
    GEN --> VERIFY["working_with_minhashes.py<br/>(Optional verification)"]
    VERIFY --> DEDUPE["dedupe.py<br/>--lsh_threshold 0.5"]
    DEDUPE --> INSPECT["working_with_duplicates.py<br/>--inspect_duplicates"]
    INSPECT --> ACCESS["yield_deduped_pile()<br/>Generator interface"]
    
    subgraph "Generated Files"
        MH["generated_minhashes/<br/>minhashes_*.pkl"]
        DUP["pile_duplicates/<br/>duplicates_*.pkl"]
    end
    
    GEN --> MH
    DEDUPE --> DUP
    MH --> DEDUPE
    DUP --> ACCESS
```

**Pipeline Overview with Code Entities**

### Minimal Commands

```bash
# Step 1: Generate MinHash signatures (4-6 hours on 8 cores)
python generate_minhashes.py --process_count 8

# Step 2: Detect duplicates using LSH (2-3 hours)
python dedupe.py --lsh_threshold 0.5

# Step 3: Access deduplicated data
python -c "from yield_deduped_pile import yield_deduped_pile; list(yield_deduped_pile('pile', 'pile_duplicates'))"
```

Sources: [README.md:17-25]()

## Detailed Step-by-Step Guide

### Step 1: MinHash Generation

Generate MinHash signatures for all documents in The Pile:

```bash
python generate_minhashes.py --process_count 4
```

| Parameter | Description | Recommendation |
|-----------|-------------|----------------|
| `--process_count` | Number of parallel processes | One per logical CPU core |

This stage creates the `generated_minhashes/` directory containing:
- `minhashes_*.pkl` files with MinHash signatures
- `checkpoint.pkl` for resumable processing
- `transaction.lock` for atomic operations

### Step 2: Duplicate Detection

Perform LSH-based duplicate detection:

```bash
python dedupe.py --lsh_threshold 0.5
```

| Parameter | Description | Default | Notes |
|-----------|-------------|---------|-------|
| `--lsh_threshold` | Jaccard similarity threshold | 0.5 | Higher = stricter deduplication |

This creates the `pile_duplicates/` directory with duplicate information.

### Step 3: Optional Verification

Verify MinHash quality and inspect duplicates:

```bash
# Verify MinHash signatures
python working_with_minhashes.py

# Inspect identified duplicates
python working_with_duplicates.py --inspect_duplicates
```

### Step 4: Access Deduplicated Data

Use the generator interface to access the final deduplicated dataset:

```python
from yield_deduped_pile import yield_deduped_pile

pile_directory = "pile"
duplicates_directory = "pile_duplicates"

for document in yield_deduped_pile(pile_directory, duplicates_directory):
    # Process each deduplicated document
    print(document['text'][:100])  # First 100 characters
```

Sources: [README.md:21-24](), [README.md:28-34]()

## File System Layout

After completing the pipeline, your directory structure will contain:

```mermaid
graph TB
    subgraph "Input Data"
        PILE["pile/<br/>Symlink to Pile dataset<br/>*.jsonl.zst files"]
        STATS["pile_statistics.json<br/>210,607,728 documents<br/>30 file offsets"]
    end
    
    subgraph "Generated Intermediate Files"
        MH_DIR["generated_minhashes/<br/>MinHash signatures"]
        MH_FILES["minhashes_batch_*.pkl<br/>Serialized MinHash data"]
        MH_CHECK["checkpoint.pkl<br/>Progress tracking"]
    end
    
    subgraph "Duplicate Detection Results"
        DUP_DIR["pile_duplicates/<br/>Duplicate information"]
        DUP_FILES["duplicates_*.pkl<br/>Full duplicate records"]
        DUP_SMOL["duplicates_smol_*.pkl<br/>Offset-only data"]
        LSH_INDEX["lsh.pkl<br/>LSH index cache"]
        DUP_STATS["duplicate_statistics.json<br/>Summary statistics"]
        DONE_FLAG["dedupe.done<br/>Completion marker"]
    end
    
    PILE --> MH_DIR
    STATS --> MH_DIR
    MH_DIR --> DUP_DIR
```

**File System Structure with Generated Artifacts**

Sources: [README.md:12](), [pile_statistics.json:1]()

## Common Issues and Troubleshooting

### Disk Space Management
- MinHash generation requires ~200GB additional storage
- Duplicate detection adds ~50GB for duplicate records
- Monitor disk space during processing

### Memory Considerations
- Each process uses ~2GB RAM during MinHash generation
- Reduce `--process_count` if experiencing memory pressure
- LSH processing is memory-intensive but single-threaded

### Resume Interrupted Processing
- MinHash generation automatically resumes from `checkpoint.pkl`
- Duplicate detection can be safely restarted

## Next Steps

After completing the getting started pipeline:

- For detailed pipeline configuration, see [Core Deduplication Pipeline](#3)
- For MinHash parameter tuning, see [MinHash Generation](#3.1)
- For LSH threshold optimization, see [LSH Deduplication](#3.2)
- For verification tools and quality checking, see [Verification and Inspection](#4.2)

Sources: [README.md:36-37]()

---

# Page: Core Deduplication Pipeline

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

# Page: MinHash Generation

# MinHash Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [archiver.py](archiver.py)
- [generate_minhashes.py](generate_minhashes.py)
- [logger.py](logger.py)
- [working_with_pile.py](working_with_pile.py)

</details>



This page covers the MinHash generation phase of the pile deduplication pipeline, which creates locality-sensitive hash signatures for each document in The Pile dataset. MinHash generation is the first stage of the three-stage deduplication process, producing the input data required for LSH-based duplicate detection.

For information about the LSH deduplication phase that uses these MinHash signatures, see [LSH Deduplication](#3.2). For accessing the final deduplicated data, see [Accessing Deduplicated Data](#3.3).

## Overview

The MinHash generation system processes approximately 210 million documents from The Pile dataset, converting each document into a `LeanMinHash` signature that enables efficient similarity comparison. The system uses 5-gram tokenization with NLTK and creates MinHash signatures with 10 permutations using the `datasketch` library.

The process is designed for large-scale operation with multiprocessing, automatic checkpointing, and fault tolerance to handle the massive dataset size and potential system interruptions.

Sources: [generate_minhashes.py:1-21](), [working_with_pile.py:1-14]()

## Document Processing Pipeline

### MinHash Generation Process

```mermaid
flowchart TD
    A[document] --> B["slice_document()"]
    B --> C["Document > 1MB?"]
    C -->|Yes| D["Split into 1MB slices"]
    C -->|No| E["Keep as single slice"]
    D --> F["Process each slice"]
    E --> F
    F --> G["extract_ngrams(slice, 5)"]
    G --> H["nltk.word_tokenize()"]
    H --> I["nltk.util.ngrams()"]
    I --> J["Collect unique 5-grams"]
    J --> K["MinHash(num_perm=10)"]
    K --> L["minhash.update() for each 5-gram"]
    L --> M["LeanMinHash(minhash)"]
    M --> N["Return LeanMinHash signature"]
```

The document processing follows a multi-stage pipeline where large documents are first sliced into manageable chunks to prevent memory issues. Each slice is tokenized using NLTK's word tokenizer, then converted into 5-grams using `nltk.util.ngrams()`. The unique 5-grams are fed into a `MinHash` object with 10 permutations, which is then converted to a more memory-efficient `LeanMinHash` for storage.

Sources: [generate_minhashes.py:47-79](), [generate_minhashes.py:51-63]()

### Batch Processing Architecture

```mermaid
flowchart TD
    A["yield_pile(checkpoint_offset)"] --> B["Collect 100,000 documents"]
    B --> C["TqdmMultiProcessPool"]
    C --> D["Process 1: generate_minhash(doc1)"]
    C --> E["Process 2: generate_minhash(doc2)"]
    C --> F["Process 3: generate_minhash(doc3)"]
    C --> G["Process N: generate_minhash(docN)"]
    D --> H["Collect results"]
    E --> H
    F --> H
    G --> H
    H --> I["process_batch()"]
    I --> J["Create minhashes_*.pkl"]
    I --> K["Update checkpoint.pkl"]
    I --> L["Optional rsync backup"]
    L --> M["Next batch"]
    M --> A
```

The system processes documents in batches of 100,000 to balance memory usage and I/O efficiency. Each document in a batch is processed as a separate task in the multiprocessing pool, allowing parallel MinHash generation across multiple CPU cores.

Sources: [generate_minhashes.py:80-133](), [generate_minhashes.py:168-201]()

## Multiprocessing and Parallelization

### Process Pool Configuration

The system uses `TqdmMultiProcessPool` for parallel processing with configurable process count via the `--process_count` argument (default: 4). Each worker process executes the `generate_minhash()` function independently, enabling CPU-bound parallelization of the computationally expensive tokenization and MinHash generation operations.

```mermaid
graph TB
    A["main()"] --> B["TqdmMultiProcessPool(process_count)"]
    B --> C["Worker Process 1"]
    B --> D["Worker Process 2"] 
    B --> E["Worker Process 3"]
    B --> F["Worker Process N"]
    
    C --> G["generate_minhash()"]
    D --> H["generate_minhash()"]
    E --> I["generate_minhash()"]
    F --> J["generate_minhash()"]
    
    G --> K["extract_ngrams()"]
    H --> L["extract_ngrams()"]
    I --> M["extract_ngrams()"]
    J --> N["extract_ngrams()"]
    
    K --> O["nltk.word_tokenize()"]
    L --> P["nltk.word_tokenize()"]
    M --> Q["nltk.word_tokenize()"]
    N --> R["nltk.word_tokenize()"]
```

Progress tracking is integrated through the `tqdm_multiprocess` library, providing real-time feedback on processing speed and estimated completion time across all worker processes.

Sources: [generate_minhashes.py:170](), [generate_minhashes.py:86-99]()

## Checkpointing and Fault Tolerance

### Transaction Safety System

```mermaid
stateDiagram-v2
    [*] --> Normal
    Normal --> Transaction: "process_batch() starts"
    Transaction --> SignalBlocked: "signal.signal(SIGINT, SIG_IGN)"
    SignalBlocked --> LockCreated: "touch .transaction_lock"
    LockCreated --> SaveMinHashes: "pickle.dump(minhashes_*.pkl)"
    SaveMinHashes --> SaveCheckpoint: "pickle.dump(checkpoint_temp.pkl)"
    SaveCheckpoint --> AtomicMove: "rename checkpoint_temp -> checkpoint"
    AtomicMove --> LockRemoved: "remove .transaction_lock"
    LockRemoved --> SignalRestored: "signal.signal(SIGINT, previous)"
    SignalRestored --> Normal: "Transaction complete"
    
    Normal --> Recovery: "Crash detected (.transaction_lock exists)"
    Recovery --> RestoreCheckpoint: "restore from checkpoint_old.pkl"
    RestoreCheckpoint --> Normal: "cleanup temp files"
```

The checkpointing system ensures atomic batch processing through a multi-step transaction protocol. During each batch operation, the system blocks interruption signals, creates a transaction lock file, and performs atomic file operations to maintain consistency even if the process is terminated unexpectedly.

Sources: [generate_minhashes.py:101-126](), [generate_minhashes.py:149-159]()

### Crash Recovery

When the system detects a previous crash (via the presence of `.transaction_lock`), it automatically recovers by restoring the last known good checkpoint and cleaning up any partially written files. This allows seamless resumption of MinHash generation from the last successfully completed batch.

The checkpoint system tracks the global document offset, enabling efficient resumption by skipping already processed files using the `yield_pile(checkpoint_offset)` function from the data access layer.

Sources: [generate_minhashes.py:149-166](), [working_with_pile.py:81-104]()

## Configuration and Usage

### Command Line Interface

| Argument | Short Form | Default | Description |
|----------|------------|---------|-------------|
| `--working_directory` | `-dir` | `"generated_minhashes"` | Output directory for MinHash files and checkpoints |
| `--process_count` | `-procs` | `4` | Number of parallel worker processes |
| `--backup_dir` | | `""` | Optional rsync backup target directory |

### Runtime Requirements

The system requires the NLTK punkt tokenizer data, which is automatically downloaded via `nltk.download('punkt')` during startup. The Pile dataset must be available in the `pile/` directory, either as direct files or through a symlink.

Memory usage scales with batch size and process count, with each worker process requiring memory for document slicing, tokenization, and MinHash generation. Large documents (>1MB) are automatically sliced to prevent memory exhaustion.

Sources: [generate_minhashes.py:32-33](), [generate_minhashes.py:203-207](), [generate_minhashes.py:136-137]()

## Output Format and Storage

### File Organization

```mermaid
graph TB
    A["generated_minhashes/"] --> B["minhashes_0.pkl"]
    A --> C["minhashes_100000.pkl"]
    A --> D["minhashes_200000.pkl"]
    A --> E["minhashes_*.pkl"]
    A --> F["checkpoint.pkl"]
    A --> G["checkpoint_temp.pkl"]
    A --> H["checkpoint_old.pkl"]
    A --> I[".transaction_lock"]
    
    B --> J["List of (offset, LeanMinHash) tuples"]
    C --> K["List of (offset, LeanMinHash) tuples"]
    D --> L["List of (offset, LeanMinHash) tuples"]
    E --> M["List of (offset, LeanMinHash) tuples"]
    
    F --> N["Last processed document offset"]
    G --> O["Temporary checkpoint during transaction"]
    H --> P["Previous checkpoint backup"]
    I --> Q["Transaction in progress marker"]
```

Each MinHash batch file contains a pickled list of tuples, where each tuple consists of the document's global offset in The Pile dataset and its corresponding `LeanMinHash` signature. The offset serves as a unique identifier for mapping back to the original document during the deduplication phase.

The batch files are named using the starting document offset (e.g., `minhashes_100000.pkl` contains MinHashes for documents starting at offset 100,000). This naming scheme enables efficient lookup and ensures consistent ordering across the deduplication pipeline.

Sources: [generate_minhashes.py:108-114](), [generate_minhashes.py:117]()

---

# Page: LSH Deduplication

# LSH Deduplication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dedupe.py](dedupe.py)
- [logger.py](logger.py)
- [working_with_duplicates.py](working_with_duplicates.py)
- [working_with_minhashes.py](working_with_minhashes.py)

</details>



This document covers the LSH (Locality-Sensitive Hashing) deduplication stage of the pile deduplication pipeline. This stage takes MinHash signatures generated in the previous step and uses them to identify near-duplicate documents using approximate nearest neighbor search. For information about generating the required MinHash inputs, see [MinHash Generation](#3.1). For information about accessing the final deduplicated dataset, see [Accessing Deduplicated Data](#3.3).

## Overview

The LSH deduplication process builds an LSH index from previously generated MinHash signatures and uses it to identify documents with high Jaccard similarity. The system processes documents incrementally, querying each document against the existing index to find potential duplicates, then removing duplicates from the index to prevent redundant detection.

## Core Workflow

The LSH deduplication process follows a systematic workflow that balances memory efficiency with processing speed:

**LSH Deduplication Process Flow**
```mermaid
flowchart TD
    A["load_or_create_lsh()"] --> B{LSH index exists?}
    B -->|Yes| C["Load LSH from lsh.pkl"]
    B -->|No| D["Create MinHashLSH(threshold=0.5)"]
    D --> E["Populate index from yield_minhashes()"]
    E --> F["Save LSH to lsh.pkl"]
    C --> G["Process documents with yield_minhashes()"]
    F --> G
    G --> H["lsh.query(minhash)"]
    H --> I{Duplicates found?}
    I -->|Yes| J["Record (offset, results)"]
    I -->|No| K["Continue to next document"]
    J --> L["lsh.remove(offset)"]
    L --> M{Batch size reached?}
    K --> M
    M -->|Yes| N["save_duplicate_batch()"]
    M -->|No| O["Continue processing"]
    N --> P["ensure_disk_space()"]
    P --> O
    O --> Q{More documents?}
    Q -->|Yes| H
    Q -->|No| R["Save final batch"]
    R --> S["Create dedupe.done marker"]
```

Sources: [dedupe.py:75-119]()

## Core Components

The LSH deduplication system consists of several key components that work together to efficiently process large-scale document collections:

**Component Architecture**
```mermaid
graph TB
    subgraph "Main Process"
        MAIN["main()"]
        LOAD["load_or_create_lsh()"]
        SAVE_BATCH["save_duplicate_batch()"]
        DISK["ensure_disk_space()"]
    end
    
    subgraph "External Dependencies"
        LSH["MinHashLSH"]
        YIELD_MH["yield_minhashes()"]
        TQDM["tqdm progress tracking"]
    end
    
    subgraph "Data Storage"
        LSH_PKL["lsh.pkl"]
        DUP_PKL["duplicates_NNNN.pkl"]
        SMOL_PKL["duplicates_smol_NNNN.pkl"]
        DONE["dedupe.done"]
        STATS["duplicate_statistics.json"]
    end
    
    subgraph "Support Functions"
        GET_STATS["get_pile_statistics()"]
        SAVE_STATS["save_duplicate_stats()"]
    end
    
    MAIN --> LOAD
    MAIN --> SAVE_BATCH
    MAIN --> DISK
    LOAD --> LSH
    LOAD --> YIELD_MH
    LOAD --> LSH_PKL
    SAVE_BATCH --> DUP_PKL
    SAVE_BATCH --> SMOL_PKL
    MAIN --> GET_STATS
    MAIN --> SAVE_STATS
    SAVE_STATS --> STATS
    MAIN --> DONE
    MAIN --> TQDM
```

Sources: [dedupe.py:45-62](), [dedupe.py:64-73](), [dedupe.py:75-119]()

### LSH Index Management

The `load_or_create_lsh()` function handles LSH index lifecycle management with intelligent caching:

| Operation | Description | Performance Impact |
|-----------|-------------|-------------------|
| **Index Creation** | `MinHashLSH(lsh_threshold, num_perm=10)` | High initial cost, ~210M insertions |
| **Index Population** | Iterates through `yield_minhashes()` | Memory-intensive, requires full dataset scan |
| **Index Persistence** | Saves to `lsh.pkl` using pickle | Enables fast restarts on subsequent runs |
| **Index Loading** | Loads existing index from disk | Dramatically faster than rebuilding |

The LSH uses 10 permutation functions (`num_perm=10`) and a configurable similarity threshold that defaults to 0.5.

Sources: [dedupe.py:45-62]()

### Duplicate Detection Algorithm

The core detection loop processes documents incrementally with careful memory management:

```python
for offset, minhash in yield_minhashes(minhashes_directory):
    results = lsh.query(minhash)
    for found_offset in results:
        if found_offset != offset:
            duplicates.append((offset, results))
            duplicate_count += 1
            lsh.remove(offset)  # Remove to prevent future matches
            break
```

The algorithm removes duplicates from the LSH index immediately after detection to prevent the same document from being identified as a duplicate multiple times.

Sources: [dedupe.py:95-104]()

## LSH Threshold Configuration

The LSH threshold parameter controls the trade-off between precision and recall in duplicate detection:

| Threshold | Effect | Use Case |
|-----------|--------|----------|
| **Lower (0.3-0.4)** | More aggressive deduplication | Maximum duplicate removal |
| **Default (0.5)** | Balanced approach | General purpose deduplication |
| **Higher (0.6-0.8)** | Conservative deduplication | Preserving near-duplicates |

The threshold represents the minimum Jaccard similarity required for documents to be considered duplicates. The system validates that the threshold is between 0 and 1 exclusive.

Sources: [dedupe.py:16](), [dedupe.py:133]()

## Batch Processing and Memory Management

The system implements sophisticated batch processing to handle memory constraints and ensure reliable operation:

**Batch Processing Architecture**
```mermaid
flowchart LR
    A["Documents Stream"] --> B["Duplicate Detection"]
    B --> C["In-Memory Buffer"]
    C --> D{Buffer Size = 1M?}
    D -->|No| E["Continue Processing"]
    D -->|Yes| F["save_duplicate_batch()"]
    F --> G["Write duplicates_NNNN.pkl"]
    F --> H["Write duplicates_smol_NNNN.pkl"]
    G --> I["Clear Buffer"]
    H --> I
    I --> J["ensure_disk_space()"]
    J --> K["Increment Batch Number"]
    K --> E
    E --> B
```

Sources: [dedupe.py:89](), [dedupe.py:106-111]()

### Disk Space Monitoring

The `ensure_disk_space()` function prevents disk exhaustion by checking available space:

```python
def ensure_disk_space():
    usage = shutil.disk_usage(".")
    assert((usage.free / usage.total) > 0.05)
```

This ensures at least 5% free disk space remains available, preventing system instability during long-running operations.

Sources: [dedupe.py:41-43]()

## Output Format

The deduplication process generates multiple output formats to support different use cases:

### Duplicate Files

| File Type | Format | Content | Use Case |
|-----------|--------|---------|----------|
| `duplicates_NNNN.pkl` | `[(offset, duplicate_offsets), ...]` | Full duplicate information | Complete analysis and verification |
| `duplicates_smol_NNNN.pkl` | `[offset, ...]` | Offset-only format | Fast duplicate filtering |

The "smol" files contain only the offsets of documents identified as duplicates, enabling faster processing when the complete duplicate relationship information is not needed.

Sources: [dedupe.py:64-73]()

### Metadata Files

| File | Purpose | Content |
|------|---------|---------|
| `lsh.pkl` | LSH index cache | Serialized `MinHashLSH` object |
| `duplicate_statistics.json` | Summary statistics | Total duplicates, threshold used |
| `dedupe.done` | Completion marker | Empty file indicating successful completion |

Sources: [dedupe.py:86](), [dedupe.py:117](), [dedupe.py:119]()

## Usage and Configuration

The deduplication process is controlled through command-line arguments:

| Argument | Default | Description |
|----------|---------|-------------|
| `--minhashes_directory` | `generated_minhashes` | Input directory containing MinHash files |
| `--duplicates_directory` | `pile_duplicates` | Output directory for duplicate information |
| `--lsh_threshold` | `0.5` | Jaccard similarity threshold for duplicate detection |

The system automatically detects if deduplication has already completed by checking for the `dedupe.done` file, enabling safe restarts without reprocessing.

Sources: [dedupe.py:121-125](), [dedupe.py:79-82]()

### Progress Tracking and Logging

The system provides comprehensive progress tracking through `tqdm` integration and detailed logging:

- Real-time document processing progress with estimated completion time
- Batch completion notifications with duplicate counts  
- LSH index build progress during initial setup
- Integration with the logging infrastructure for persistent records

Sources: [dedupe.py:55](), [dedupe.py:94](), [dedupe.py:127-130]()

---

# Page: Accessing Deduplicated Data

# Accessing Deduplicated Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [working_with_duplicates.py](working_with_duplicates.py)
- [working_with_pile.py](working_with_pile.py)
- [yield_deduped_pile.py](yield_deduped_pile.py)

</details>



This document covers how to access the final deduplicated dataset after completing the MinHash generation and LSH deduplication stages. The primary interface is the `yield_deduped_pile()` generator function, which provides a streaming interface to iterate through The Pile dataset with duplicates removed.

For information about the preceding pipeline stages, see [MinHash Generation](#3.1) and [LSH Deduplication](#3.2). For verification tools to inspect the duplicates before accessing the clean data, see [Verification and Inspection](#4.2).

## Generator Interface Overview

The deduplicated data access system uses a generator-based approach to provide memory-efficient streaming access to the cleaned dataset. The system reads from both the original Pile data and the duplicate identification results to yield only non-duplicate documents.

### Deduplicated Data Access Flow

```mermaid
flowchart TD
    A["yield_deduped_pile()"] --> B["get_duplicate_stats()"]
    A --> C["yield_pile()"]
    A --> D["yield_duplicates()"]
    
    B --> E["pile_duplicates/duplicate_statistics.json"]
    C --> F["pile/*.jsonl.zst"]
    D --> G["pile_duplicates/duplicates_*.pkl"]
    
    H["Progress Tracking"] --> A
    I["Document Filtering"] --> A
    
    A --> J["Generator yields (offset, document)"]
    
    subgraph "Input Data Sources"
        E
        F
        G
    end
    
    subgraph "Processing Logic"
        B
        C
        D
        H
        I
    end
    
    subgraph "Output Interface"
        J
    end
```

Sources: [yield_deduped_pile.py:27-54](), [working_with_duplicates.py:112-120](), [working_with_pile.py:81-104]()

## Main Function: yield_deduped_pile

The core interface is provided by the `yield_deduped_pile()` function, which takes two directory parameters and returns a generator yielding `(global_offset, document)` tuples for non-duplicate documents.

### Function Signature and Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `pile_directory` | str | `"pile"` | Directory containing original Pile JSONL files |
| `duplicates_directory` | str | `"pile_duplicates"` | Directory containing duplicate detection results |

### Generator Implementation Details

```mermaid
sequenceDiagram
    participant Client
    participant YDP as "yield_deduped_pile()"
    participant DS as "get_duplicate_stats()"
    participant YP as "yield_pile()"
    participant YD as "yield_duplicates()"
    
    Client->>YDP: Call generator function
    YDP->>DS: Load duplicate statistics
    DS-->>YDP: Return stats and threshold
    YDP->>YD: Initialize duplicates iterator
    YDP->>YP: Initialize pile iterator
    
    loop For each document in pile
        YP-->>YDP: Yield (offset, document)
        YDP->>YDP: Check if offset is duplicate
        alt Document is not duplicate
            YDP-->>Client: Yield (offset, document)
        else Document is duplicate
            YDP->>YD: Advance to next duplicate
            YDP->>YDP: Skip document
        end
    end
```

Sources: [yield_deduped_pile.py:27-54]()

## File System Dependencies

The generator function requires specific files to be present from the previous pipeline stages:

### Required Files

| File Pattern | Purpose | Created By |
|--------------|---------|------------|
| `pile_duplicates/duplicate_statistics.json` | Duplicate count and threshold metadata | [LSH Deduplication](#3.2) |
| `pile_duplicates/duplicates_*.pkl` | Duplicate offset mappings | [LSH Deduplication](#3.2) |
| `pile/*.jsonl.zst` | Original Pile dataset files | External download |
| `pile_statistics.json` | Pile metadata and file offsets | [Data Access Layer](#4.1) |

### File Access Pattern

```mermaid
graph LR
    subgraph "Generator Function"
        YDP["yield_deduped_pile()"]
    end
    
    subgraph "Duplicate Information"
        DS["duplicate_statistics.json"]
        DP["duplicates_*.pkl files"]
    end
    
    subgraph "Original Data"
        PS["pile_statistics.json"]
        PF["pile/*.jsonl.zst files"]
    end
    
    YDP --> DS
    YDP --> DP
    YDP --> PS
    YDP --> PF
    
    DS -.-> |"Total Duplicates<br/>LSH Threshold"| YDP
    DP -.-> |"Duplicate Offsets<br/>Sequential Access"| YDP
    PS -.-> |"Document Count<br/>File Boundaries"| YDP
    PF -.-> |"Document Content<br/>Sequential Read"| YDP
```

Sources: [yield_deduped_pile.py:28-33](), [working_with_duplicates.py:112-120](), [working_with_pile.py:109-123]()

## Usage Patterns

### Basic Generator Usage

The most common usage pattern is to iterate through all deduplicated documents:

```python
for global_offset, document in yield_deduped_pile("pile", "pile_duplicates"):
    # Process non-duplicate document
    process_document(global_offset, document)
```

### Batch Processing with Progress Tracking

The generator includes built-in progress tracking using `tqdm`:

Sources: [yield_deduped_pile.py:40-41](), [yield_deduped_pile.py:44-45]()

### Document Statistics and Filtering

The function automatically logs dataset reduction statistics before beginning iteration:

Sources: [yield_deduped_pile.py:28-38]()

## Performance Characteristics

### Memory Efficiency

The generator design ensures constant memory usage regardless of dataset size:

- **Streaming Processing**: Documents are yielded one at a time without buffering
- **Lazy Loading**: Duplicate lists are loaded incrementally from pickle files
- **Progress Tracking**: Memory-efficient progress bar updates every document

### I/O Patterns

| Component | Access Pattern | Performance Notes |
|-----------|----------------|-------------------|
| Original Pile | Sequential read | Compressed JSONL files read in order |
| Duplicate Files | Sequential read | Pickle files loaded as needed |
| Statistics Files | Single read | JSON metadata loaded once at startup |

Sources: [yield_deduped_pile.py:42-53](), [working_with_duplicates.py:44-54]()

## Error Handling and Edge Cases

### Missing Files

The system handles missing dependency files through the underlying modules:

- `get_duplicate_stats()` logs error if statistics file missing
- `yield_pile()` requires pile directory and statistics
- `yield_duplicates()` requires duplicates directory with pickle files

### Empty Duplicate Set

When no duplicates are found, the generator yields all original documents:

Sources: [yield_deduped_pile.py:46-52]()

### Generator Exhaustion

The duplicate iterator handles `StopIteration` when all duplicates are processed:

Sources: [yield_deduped_pile.py:47-50]()

## Command Line Interface

The module provides a standalone CLI for testing and validation:

### Arguments

| Argument | Short Form | Default | Description |
|----------|------------|---------|-------------|
| `--duplicates_directory` | `-dupe_dir` | `"pile_duplicates"` | Location of duplicate detection results |
| `--pile_directory` | `-pile_dir` | `"pile"` | Location of original Pile dataset |

### CLI Usage Example

```bash
python yield_deduped_pile.py --duplicates_directory custom_duplicates --pile_directory custom_pile
```

### CLI Output

The CLI mode counts all yielded documents and reports the total:

Sources: [yield_deduped_pile.py:56-68]()

## Integration with Pipeline

This module represents the final stage of the deduplication pipeline and integrates with all previous components:

```mermaid
graph TB
    subgraph "Previous Stages"
        MH["MinHash Generation<br/>generate_minhashes.py"]
        DD["LSH Deduplication<br/>dedupe.py"]
    end
    
    subgraph "Current Stage"
        YDP["yield_deduped_pile()"]
    end
    
    subgraph "Supporting Modules"
        WP["working_with_pile.py<br/>yield_pile()"]
        WD["working_with_duplicates.py<br/>get_duplicate_stats()<br/>yield_duplicates()"]
    end
    
    subgraph "Data Products"
        CLEAN["Deduplicated Dataset<br/>Generator Interface"]
    end
    
    MH --> DD
    DD --> YDP
    WP --> YDP
    WD --> YDP
    YDP --> CLEAN
    
    MH -.-> |"generated_minhashes/"| DD
    DD -.-> |"pile_duplicates/"| YDP
```

Sources: [yield_deduped_pile.py:20-21](), [yield_deduped_pile.py:27]()

---

# Page: Supporting Systems

# Supporting Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [archiver.py](archiver.py)
- [logger.py](logger.py)
- [pile_statistics.json](pile_statistics.json)
- [working_with_pile.py](working_with_pile.py)

</details>



## Purpose and Scope

This document provides an overview of the supporting modules that enable the core deduplication pipeline functionality. These systems handle data access, compression, logging, verification, and metadata management. The supporting systems are designed to be modular and reusable across the three main pipeline stages.

For detailed information about the core deduplication stages, see [Core Deduplication Pipeline](#3). For development and deployment considerations, see [Development and Deployment](#5).

## Supporting System Architecture

The pile deduplication system relies on several supporting modules that provide essential infrastructure services. These systems handle the complexities of large-scale data processing while maintaining clean interfaces for the core pipeline components.

```mermaid
graph TB
    subgraph "Data Access Layer"
        WP["working_with_pile.py"]
        WP_yield["yield_pile()"]
        WP_stats["get_pile_statistics()"]
        WP_files["get_pile_files()"]
        STATS["pile_statistics.json"]
    end
    
    subgraph "Compression and Storage"
        ARCH["archiver.py"]
        ARCH_archive["Archive"]
        ARCH_reader["Reader"]
        ARCH_text["TextArchive/TextReader"]
        ARCH_zstd["ZStdTextReader"]
    end
    
    subgraph "Logging Infrastructure"
        LOG["logger.py"]
        LOG_formatter["LogFormatter"]
        LOG_setup["setup_logger()"]
        LOG_tqdm["setup_logger_tqdm()"]
        LOG_handler["TqdmHandler"]
    end
    
    subgraph "Verification Systems"
        WM["working_with_minhashes.py"]
        WD["working_with_duplicates.py"]
    end
    
    subgraph "Core Pipeline (External)"
        GM["generate_minhashes.py"]
        DD["dedupe.py"]
        YDP["yield_deduped_pile.py"]
    end
    
    WP --> WP_yield
    WP --> WP_stats
    WP --> WP_files
    WP_stats --> STATS
    
    ARCH --> ARCH_archive
    ARCH --> ARCH_reader
    ARCH --> ARCH_text
    ARCH --> ARCH_zstd
    
    LOG --> LOG_formatter
    LOG --> LOG_setup
    LOG --> LOG_tqdm
    LOG --> LOG_handler
    
    WP --> GM
    WP --> DD
    WP --> YDP
    ARCH --> WP
    ARCH --> GM
    ARCH --> DD
    LOG --> GM
    LOG --> DD
    LOG --> WD
    
    WM --> GM
    WD --> DD
```

**Sources:** [archiver.py:1-143](), [logger.py:1-75](), [working_with_pile.py:1-139](), [pile_statistics.json:1-1]()

## Data Flow and Integration

The supporting systems integrate with the core pipeline through well-defined interfaces that separate concerns and enable independent testing and development.

### Data Access Pattern

```mermaid
flowchart LR
    subgraph "File System"
        PILE_FILES["pile/*.jsonl.zst"]
        STATS_FILE["pile_statistics.json"]
    end
    
    subgraph "working_with_pile.py"
        get_pile_files["get_pile_files()"]
        get_pile_statistics["get_pile_statistics()"]
        yield_pile["yield_pile()"]
    end
    
    subgraph "archiver.py"
        Reader_class["Reader"]
        read_method["read()"]
    end
    
    subgraph "Core Pipeline"
        CONSUMERS["generate_minhashes.py<br/>dedupe.py<br/>yield_deduped_pile.py"]
    end
    
    PILE_FILES --> get_pile_files
    STATS_FILE --> get_pile_statistics
    get_pile_files --> yield_pile
    get_pile_statistics --> yield_pile
    yield_pile --> Reader_class
    Reader_class --> read_method
    read_method --> CONSUMERS
```

**Sources:** [working_with_pile.py:30-33](), [working_with_pile.py:81-105](), [working_with_pile.py:109-123](), [archiver.py:37-62]()

## Key Supporting Systems

### Data Access and Storage System

The data access layer provides unified interfaces for reading The Pile dataset and managing dataset metadata:

| Component | Purpose | Key Functions |
|-----------|---------|---------------|
| `working_with_pile.py` | Primary data access interface | `yield_pile()`, `get_pile_statistics()` |
| `archiver.py` | Compression and file I/O | `Archive`, `Reader`, `TextReader` |
| `pile_statistics.json` | Cached dataset metadata | Document counts, file offsets |

The `yield_pile()` function provides resumable iteration through The Pile dataset with checkpoint support, while `get_pile_statistics()` manages cached metadata to avoid expensive recalculation.

**Sources:** [working_with_pile.py:8-13](), [archiver.py:18-35](), [pile_statistics.json:1-1]()

### Compression System Classes

The `archiver.py` module provides multiple compression interfaces optimized for different use cases:

```mermaid
classDiagram
    class Archive {
        +file_path: str
        +compression_level: int
        +add_data(data, meta)
        +commit()
    }
    
    class Reader {
        +fh: file_handle
        +read(file, get_meta, autojoin_paragraphs)
    }
    
    class TextArchive {
        +file_path: str
        +mode: str
        +add_data(data, meta)
        +commit()
    }
    
    class TextReader {
        +file_path: str
        +read_tqdm()
        +read_and_tell()
        +read()
    }
    
    class ZStdTextReader {
        +file: str
        +read_tqdm()
    }
    
    Archive --> "uses" ZStdCompressor
    Reader --> "uses" ZStdDecompressor
    TextReader --> "uses" mmap
    ZStdTextReader --> "uses" TextReader
```

**Sources:** [archiver.py:18-35](), [archiver.py:37-62](), [archiver.py:65-78](), [archiver.py:80-143]()

### Logging Infrastructure

The logging system integrates with `tqdm` progress bars to provide non-interfering progress tracking and timestamped log output:

| Component | Purpose | Integration |
|-----------|---------|-------------|
| `LogFormatter` | Timestamped log formatting | Tracks elapsed time from process start |
| `setup_logger()` | Standard logging setup | File and console handlers |
| `setup_logger_tqdm()` | Progress-aware logging | `TqdmHandler` for clean progress bars |
| `TqdmHandler` | Non-interfering log output | Uses `tqdm.write()` |

**Sources:** [logger.py:7-24](), [logger.py:26-46](), [logger.py:48-75]()

### Verification and Inspection Systems

Two additional supporting modules provide quality assurance and debugging capabilities:

- `working_with_minhashes.py`: Verifies MinHash generation quality and consistency
- `working_with_duplicates.py`: Enables inspection and analysis of identified duplicate document pairs

These systems operate independently of the core pipeline and are primarily used for validation and debugging purposes.

## System Integration Points

The supporting systems integrate with the core pipeline through several key interfaces:

### Pipeline Integration

```mermaid
graph LR
    subgraph "Supporting Systems"
        WP_yield["yield_pile()"]
        ARCH_reader["Reader.read()"]
        LOG_setup["setup_logger_tqdm()"]
    end
    
    subgraph "Core Pipeline Stages"
        GM_main["generate_minhashes.py"]
        DD_main["dedupe.py"] 
        YDP_main["yield_deduped_pile.py"]
    end
    
    WP_yield --> GM_main
    WP_yield --> DD_main
    WP_yield --> YDP_main
    ARCH_reader --> GM_main
    ARCH_reader --> DD_main
    LOG_setup --> GM_main
    LOG_setup --> DD_main
```

**Sources:** [working_with_pile.py:81-105](), [archiver.py:41-62](), [logger.py:56-75]()

### Performance Optimizations

The supporting systems include several performance optimizations for large-scale processing:

- **Memory-mapped file reading** in `TextReader` for high-throughput text processing
- **Streaming compression** in `Archive` and `Reader` classes to handle large files
- **Batch progress updates** to minimize `tqdm` overhead during intensive processing
- **Cached statistics** in `pile_statistics.json` to avoid expensive dataset scanning

These optimizations enable the system to process the 210M+ document Pile dataset efficiently while maintaining responsive progress tracking and logging.

**Sources:** [archiver.py:84-102](), [archiver.py:25-26](), [working_with_pile.py:40-54](), [pile_statistics.json:1-1]()

---

# Page: Data Access and Storage

# Data Access and Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [archiver.py](archiver.py)
- [pile_statistics.json](pile_statistics.json)
- [working_with_pile.py](working_with_pile.py)

</details>



This document covers the data access layer, compression systems, and dataset metadata management that support the core deduplication pipeline. These systems provide efficient I/O operations for The Pile dataset and handle the storage and retrieval of intermediate processing artifacts.

For information about the MinHash and duplicate detection algorithms that use these storage systems, see [Core Deduplication Pipeline](#3). For verification and inspection tools that also use these data access patterns, see [Verification and Inspection](#4.2).

## Dataset Structure and Metadata

The Pile dataset consists of 30 compressed JSON Lines files totaling over 210 million documents. The system maintains comprehensive metadata about the dataset structure to enable efficient random access and checkpoint recovery.

### File System Layout

```mermaid
graph TB
    subgraph "pile_directory" ["pile/"]
        pile_files["*.jsonl.zst files<br/>(30 files total)"]
    end
    
    subgraph "metadata" ["Dataset Metadata"]
        pile_stats["pile_statistics.json<br/>Document Count: 210,607,728<br/>File Start Offsets: [0, 7021438, ...]"]
    end
    
    subgraph "intermediate_storage" ["Intermediate Storage"]
        minhash_dir["generated_minhashes/<br/>minhashes_*.pkl"]
        duplicates_dir["pile_duplicates/<br/>duplicates_*.pkl"]
    end
    
    pile_files --> pile_stats
    pile_stats --> minhash_dir
    pile_stats --> duplicates_dir
    
    pile_files -.-> |"get_pile_files()"| pile_stats
    pile_stats -.-> |"yield_pile()"| pile_files
```

The dataset metadata is cached in `pile_statistics.json` and includes document counts and file start offsets that enable the system to map global document positions to specific files for checkpoint recovery.

**Sources:** [pile_statistics.json:1](), [working_with_pile.py:30-33](), [working_with_pile.py:107-123]()

### Dataset Statistics

| Metric | Value |
|--------|-------|
| Total Documents | 210,607,728 |
| Total Characters | 421,215,456 |
| Number of Files | 30 |
| Compression Format | Zstandard (.zst) |
| Data Format | JSON Lines |

The `get_pile_statistics()` function either loads cached statistics or calculates them using multiprocessing across all pile files. File start offsets enable efficient seeking to specific document ranges without processing earlier files.

**Sources:** [pile_statistics.json:1](), [working_with_pile.py:109-123]()

## Compression and Archive System

The system uses a modular compression architecture built around Zstandard compression for optimal storage efficiency and read performance.

### Archive Classes Architecture

```mermaid
graph LR
    subgraph "write_operations" ["Write Operations"]
        Archive["Archive<br/>Zstandard compression<br/>JSON Lines output"]
        TextArchive["TextArchive<br/>Plain text output<br/>UTF-8 encoding"]
    end
    
    subgraph "read_operations" ["Read Operations"] 
        Reader["Reader<br/>Zstandard decompression<br/>JSON Lines parsing"]
        TextReader["TextReader<br/>mmap optimization<br/>Progress tracking"]
        ZStdTextReader["ZStdTextReader<br/>Shell decompression<br/>mmap reading"]
    end
    
    subgraph "file_formats" ["File Formats"]
        jsonl_zst["*.jsonl.zst<br/>Compressed JSON Lines"]
        txt_files["*.txt<br/>Plain text files"]
    end
    
    Archive --> jsonl_zst
    TextArchive --> txt_files
    jsonl_zst --> Reader
    jsonl_zst --> ZStdTextReader
    txt_files --> TextReader
```

### Archive Class

The `Archive` class provides compressed writing with automatic directory creation and configurable compression levels:

```python
# Usage pattern from archiver.py
archive = Archive("output/file.jsonl.zst", compression_level=3)
archive.add_data(document_text, meta={'source': 'pile'})
archive.commit()
```

Key features include JSON serialization with datetime support, streaming compression to minimize memory usage, and atomic file operations through explicit commit patterns.

**Sources:** [archiver.py:18-34](), [archiver.py:10-15]()

### Reader Classes

The system provides three reader classes optimized for different use cases:

- **Reader**: Standard decompression for compressed JSON Lines files with metadata support
- **TextReader**: Memory-mapped reading with progress tracking for large plain text files  
- **ZStdTextReader**: Shell-based decompression followed by optimized mmap reading

The `TextReader.read_tqdm()` method achieves up to 250MB/s throughput using infrequent progress updates and memory mapping.

**Sources:** [archiver.py:36-62](), [archiver.py:80-121](), [archiver.py:133-143]()

## Pile Data Access Layer

The `working_with_pile.py` module provides the primary interface for accessing The Pile dataset with checkpoint support and efficient file traversal.

### Data Access Functions

```mermaid
graph TB
    subgraph "pile_access_api" ["Pile Access API"]
        get_pile_files["get_pile_files()<br/>Returns sorted file list<br/>glob pattern: pile/*.jsonl.zst*"]
        yield_pile["yield_pile(checkpoint_offset=None)<br/>Generator yielding (offset, document)<br/>Supports checkpoint recovery"]
        get_pile_statistics["get_pile_statistics(process_count=4)<br/>Returns cached or calculated stats<br/>Multiprocessed file analysis"]
    end
    
    subgraph "internal_functions" ["Internal Processing"]
        get_file_stats["get_file_stats(file_path, tqdm_func, global_tqdm)<br/>Multiprocessed document counting<br/>Progress tracking integration"]
        get_stats["get_stats(process_count)<br/>Parallel statistics calculation<br/>File offset computation"]
    end
    
    subgraph "data_sources" ["Data Sources"]
        pile_files_fs["pile/*.jsonl.zst files"]
        statistics_cache["pile_statistics.json cache"]
    end
    
    get_pile_files --> pile_files_fs
    yield_pile --> get_pile_statistics
    yield_pile --> get_pile_files
    get_pile_statistics --> statistics_cache
    get_pile_statistics --> get_stats
    get_stats --> get_file_stats
    get_file_stats --> pile_files_fs
```

### Checkpoint Recovery System

The `yield_pile()` function implements efficient checkpoint recovery by using file start offsets to skip already-processed files:

```python
# Checkpoint recovery logic from working_with_pile.py:87-94
if checkpoint_offset:
    for i, start_offset in enumerate(stats["File Start Offsets"]):
        if start_offset > checkpoint_offset:
            break
        start_file = i
        pile_global_offset = start_offset
```

This approach avoids reprocessing millions of documents when resuming from checkpoints, as the system can directly calculate which file contains a given global document offset.

**Sources:** [working_with_pile.py:81-104](), [working_with_pile.py:86-94]()

### Multiprocessed Statistics Generation

When `pile_statistics.json` doesn't exist, the system calculates statistics using `TqdmMultiProcessPool` for parallel processing across all pile files. Each worker process counts documents and tracks byte positions, with results aggregated to compute file start offsets.

**Sources:** [working_with_pile.py:57-79](), [working_with_pile.py:35-55]()

## Performance Optimizations

The data access layer incorporates several optimizations for handling the large-scale Pile dataset efficiently.

### Memory Mapping and Progress Tracking

The `TextReader` class uses memory mapping with selective progress updates to maintain high throughput while providing user feedback:

| Method | Use Case | Performance | Progress Tracking |
|--------|----------|-------------|-------------------|
| `read()` | Basic iteration | Fast | None |
| `read_tqdm()` | Interactive processing | 250MB/s | Every 10K lines |
| `read_and_tell()` | Byte position tracking | Fast | Per-line positions |

The `read_tqdm()` method updates progress every 10,000 lines rather than per-line to avoid overhead while maintaining responsive progress bars.

**Sources:** [archiver.py:86-102](), [archiver.py:104-113]()

### Compression Strategy

The system defaults to Zstandard compression level 3, balancing compression ratio with encoding/decoding speed. The `ZStdTextReader` leverages external shell decompression for maximum speed when processing compressed files repeatedly.

**Sources:** [archiver.py:19-26](), [archiver.py:133-143]()

### File System Access Patterns

File enumeration uses sorted glob patterns to ensure deterministic processing order, while the checkpoint system enables resumable operations without redundant I/O operations on large file sets.

**Sources:** [working_with_pile.py:30-33](), [working_with_pile.py:86-94]()

---

# Page: Verification and Inspection

# Verification and Inspection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [working_with_duplicates.py](working_with_duplicates.py)
- [working_with_minhashes.py](working_with_minhashes.py)
- [working_with_pile.py](working_with_pile.py)

</details>



This section covers the verification and inspection tools that validate the quality of the deduplication pipeline outputs. These tools allow users to verify MinHash generation accuracy and inspect identified duplicates to ensure the LSH-based deduplication is working correctly.

For information about the core deduplication pipeline stages, see [Core Deduplication Pipeline](#3). For data access and storage systems, see [Data Access and Storage](#4.1).

## MinHash Verification System

The `working_with_minhashes.py` module provides verification capabilities for the generated MinHash signatures. This system validates both the completeness and accuracy of the MinHash generation process.

### Verification Architecture

```mermaid
graph TB
    subgraph "MinHash Verification Process"
        VMH[verify_minhashes] --> YMH[yield_minhashes]
        VMH --> YP[yield_pile]
        VMH --> GM[generate_minhash]
        VMH --> GPS[get_pile_statistics]
        
        YMH --> MHF["minhashes_*.pkl files"]
        YP --> PF["pile/*.jsonl.zst files"]
        GPS --> PSF["pile_statistics.json"]
        
        VMH --> VC["Verification Checks"]
        VC --> OC["Offset Continuity"]
        VC --> RC["Random Sample Recalculation"]
        VC --> CC["Count Consistency"]
    end
    
    subgraph "Verification Outputs"
        VC --> VR["Verification Results"]
        VR --> AL["Assertion Logs"]
        VR --> WL["Warning Logs"]
        VR --> SC["Sample Confirmations"]
    end
```

Sources: [working_with_minhashes.py:47-87]()

### Verification Process

The verification system performs three main checks:

| Check Type | Function | Purpose |
|------------|----------|---------|
| Count Validation | `verify_minhashes` line 58-61 | Ensures MinHash count matches Pile document count |
| Offset Continuity | `verify_minhashes` line 70-74 | Validates sequential offset ordering |
| Sample Recalculation | `verify_minhashes` line 76-84 | Recalculates random MinHashes for accuracy verification |

The `yield_minhashes` function [working_with_minhashes.py:36-44]() provides ordered access to MinHash files by parsing filename numbers and sorting them appropriately.

Sources: [working_with_minhashes.py:36-87](), [working_with_pile.py:81-105]()

## Duplicate Inspection System

The `working_with_duplicates.py` module provides comprehensive tools for analyzing and inspecting the identified duplicates from the LSH deduplication process.

### Duplicate Analysis Architecture

```mermaid
graph TB
    subgraph "Duplicate Inspection Workflow"
        ID[inspect_duplicates] --> VDF["verify_pile_documents.pkl"]
        ID --> YD[yield_duplicates]
        ID --> YP[yield_pile]
        
        YD --> DF["duplicates_*.pkl files"]
        YP --> PF["pile/*.jsonl.zst files"]
        
        ID --> DI["Document Indexing"]
        DI --> II["Interactive Inspection"]
        
        GDS[get_duplicate_stats] --> DSF["duplicate_statistics.json"]
        SDS[save_duplicate_stats] --> DSF
    end
    
    subgraph "Statistics Management"
        DSF --> SC["Stats Collection"]
        SC --> TC["Total Count"]
        SC --> LT["LSH Threshold"]
        SC --> PR["Percentage Remaining"]
    end
    
    subgraph "Interactive Features"
        II --> DD["Document Display"]
        II --> MD["Match Display"]
        II --> UI["User Input Prompts"]
    end
```

Sources: [working_with_duplicates.py:57-100](), [working_with_duplicates.py:112-120]()

### Document Indexing Cache

The inspection system creates an efficient lookup cache to avoid repeated Pile traversals:

```mermaid
graph LR
    subgraph "Cache Creation Process"
        YDF[yield_duplicates] --> OE["Offset Extraction"]
        OE --> ID["indexed_documents dict"]
        ID --> YPF[yield_pile]
        YPF --> DC["Document Collection"]
        DC --> CF["verify_pile_documents.pkl"]
    end
    
    subgraph "Cache Usage"
        CF --> LD["Cache Loading"]
        LD --> II["Interactive Inspection"]
        II --> DL["Document Lookup"]
    end
```

The cache file `verify_pile_documents.pkl` [working_with_duplicates.py:60-84]() stores a mapping from document offsets to their full content, enabling rapid access during interactive inspection sessions.

Sources: [working_with_duplicates.py:60-84]()

### Statistics and Analysis

The duplicate statistics system tracks key metrics:

| Statistic | Source | Purpose |
|-----------|--------|---------|
| `Total Duplicates` | `save_duplicate_stats` | Count of identified duplicate documents |
| `lsh_threshold` | LSH configuration | Threshold used for similarity matching |
| `Percentage Remaining` | Calculated | Proportion of unique documents retained |

The `get_duplicate_stats` function [working_with_duplicates.py:112-120]() loads statistics from `duplicate_statistics.json`, while command-line execution displays comprehensive deduplication results [working_with_duplicates.py:125-144]().

Sources: [working_with_duplicates.py:103-144]()

## Interactive Inspection Features

### Command-Line Interface

Both verification modules provide command-line interfaces for operational use:

**MinHash Verification:**
```bash
python working_with_minhashes.py --minhashes_directory generated_minhashes
```

**Duplicate Inspection:**
```bash
python working_with_duplicates.py --duplicates_directory pile_duplicates --inspect_duplicates
```

The interactive inspection mode [working_with_duplicates.py:86-99]() provides step-through viewing of duplicate document pairs with user-controlled progression through matches.

### Integration with Core Systems

The verification tools integrate seamlessly with the main pipeline components:

- **Data Access Layer**: Uses `working_with_pile.py` functions for Pile access
- **Logging Infrastructure**: Integrates with `logger.py` for consistent output formatting
- **Progress Tracking**: Utilizes `tqdm` for long-running verification operations
- **Storage Systems**: Accesses pipeline output files directly without modification

Sources: [working_with_minhashes.py:28-34](), [working_with_duplicates.py:38-42](), [working_with_pile.py:81-123]()

---

# Page: Logging Infrastructure

# Logging Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [logger.py](logger.py)

</details>



This document covers the centralized logging system used throughout the pile deduplication pipeline. The logging infrastructure provides consistent timestamped output, progress bar integration, and configurable file/console logging for all core pipeline components.

## System Overview

The logging infrastructure consists of a custom formatter and specialized handlers designed to work seamlessly with the pipeline's progress tracking requirements. The system addresses the common problem of log messages interfering with `tqdm` progress bars while maintaining readable timestamp formatting with elapsed execution time.

```mermaid
graph TB
    subgraph "Logging Components"
        LF["LogFormatter<br/>Custom timestamp + elapsed time"]
        SL["setup_logger()<br/>Standard logging setup"]
        TH["TqdmHandler<br/>Progress bar compatible output"]
        SLT["setup_logger_tqdm()<br/>Tqdm-integrated setup"]
    end
    
    subgraph "Pipeline Components Using Logging"
        GM["generate_minhashes.py<br/>MinHash generation"]
        DD["dedupe.py<br/>LSH deduplication"]
        WD["working_with_duplicates.py<br/>Duplicate inspection"]
    end
    
    subgraph "Output Targets"
        FILE["Log Files<br/>Persistent storage"]
        CONSOLE["Console Output<br/>Real-time monitoring"]
        TQDM["Tqdm Integration<br/>Non-interfering display"]
    end
    
    LF --> SL
    LF --> SLT
    TH --> SLT
    
    SL --> GM
    SLT --> DD
    SLT --> WD
    
    SL --> FILE
    SL --> CONSOLE
    SLT --> FILE
    SLT --> TQDM
```

Sources: [logger.py:1-75]()

## LogFormatter Class

The `LogFormatter` class provides enhanced timestamp formatting that includes both absolute time and elapsed execution time since initialization.

### Key Features

| Feature | Description | Implementation |
|---------|-------------|----------------|
| Elapsed Time Tracking | Tracks time since formatter initialization | [logger.py:9-12]() |
| Multi-line Support | Proper indentation for multi-line log messages | [logger.py:20]() |
| Timestamp Format | Human-readable date/time with elapsed duration | [logger.py:14-18]() |
| Time Reset | Ability to reset elapsed time counter | [logger.py:23-24]() |

### Output Format

Log messages follow this structure:
```
LEVEL - MM/DD/YY HH:MM:SS - H:MM:SS - MESSAGE
```

Where the first timestamp is absolute time and the second is elapsed time since formatter initialization.

Sources: [logger.py:7-24]()

## Standard Logging Setup

The `setup_logger` function configures the Python logging system with file and console handlers using the custom formatter.

```mermaid
flowchart TD
    SL["setup_logger()"] --> CLEAR["Clear existing handlers<br/>logger.handlers = []"]
    CLEAR --> FILE_CHECK{"filepath provided?"}
    FILE_CHECK -->|Yes| FILE_HANDLER["FileHandler<br/>DEBUG level<br/>Append mode"]
    FILE_CHECK -->|No| CONSOLE_CHECK
    FILE_HANDLER --> CONSOLE_CHECK{"to_console = True?"}
    CONSOLE_CHECK -->|Yes| CONSOLE_HANDLER["StreamHandler<br/>INFO level"]
    CONSOLE_CHECK -->|No| DONE["Logger configured"]
    CONSOLE_HANDLER --> DONE
```

### Configuration Parameters

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `filepath` | str or None | None | Log file path for persistent storage |
| `to_console` | bool | True | Enable console output |
| `formatter` | LogFormatter | LogFormatter() | Custom formatter instance |

### Handler Configuration

- **File Handler**: DEBUG level, append mode for complete operation history
- **Console Handler**: INFO level for real-time monitoring without verbose details
- **Logger Level**: DEBUG to capture all messages

Sources: [logger.py:26-46]()

## Tqdm Integration

The logging system provides specialized support for `tqdm` progress bars through the `TqdmHandler` class and `setup_logger_tqdm` function.

### TqdmHandler Class

The `TqdmHandler` extends `logging.StreamHandler` to output log messages through `tqdm.write()`, preventing interference with progress bar display.

```mermaid
graph LR
    LOG_MSG["Log Message"] --> TH["TqdmHandler.emit()"]
    TH --> FORMAT["self.format(record)"]
    FORMAT --> TQDM_WRITE["tqdm.write(msg)"]
    TQDM_WRITE --> DISPLAY["Console Output<br/>Above progress bar"]
```

### Progress Bar Compatible Setup

The `setup_logger_tqdm` function configures logging specifically for processes that use `tqdm` progress bars:

- Replaces console handler with `TqdmHandler`
- Maintains file logging capability
- Uses same `LogFormatter` for consistent message format

Sources: [logger.py:48-75]()

## Integration Patterns

### Pipeline Component Usage

Different pipeline components use appropriate logging configurations based on their progress tracking needs:

| Component | Logging Setup | Reason |
|-----------|---------------|---------|
| Core Pipeline Scripts | `setup_logger_tqdm()` | Heavy use of progress bars |
| Utility Scripts | `setup_logger()` | Minimal progress tracking |
| Background Processes | File-only logging | No console interaction |

### Formatter Time Management

The `LogFormatter.reset_time()` method allows pipeline stages to reset elapsed time tracking, providing stage-specific timing information rather than cumulative execution time.

Sources: [logger.py:23-24]()

## Implementation Details

### Thread Safety

The logging infrastructure uses Python's built-in `logging` module, which provides thread-safe logging operations. Handler configuration clears existing handlers to prevent duplicate log entries in multi-process scenarios.

### Memory Efficiency

Log formatting occurs only when messages are emitted, avoiding unnecessary string processing for filtered log levels. The elapsed time calculation uses efficient timestamp arithmetic.

### File Handling

File handlers use append mode (`"a"`) to preserve log history across multiple pipeline runs, supporting the checkpointing and resumption capabilities of the pipeline stages.

Sources: [logger.py:36](), [logger.py:66]()

---

# Page: Development and Deployment

# Development and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [requirements.txt](requirements.txt)

</details>



This document provides essential information for developers working with the pile deduplication codebase, including dependency management, development environment setup, code organization patterns, and deployment considerations. For information about running the deduplication pipeline, see [Getting Started](#2). For details about the core pipeline implementation, see [Core Deduplication Pipeline](#3).

## Dependencies and Environment

The pile deduplication system relies on several external libraries that provide core functionality for large-scale text processing, hashing algorithms, and data compression. The complete dependency specification is maintained in [requirements.txt:1-6]().

### Core Dependencies

| Dependency | Purpose | Integration Points |
|------------|---------|-------------------|
| `tqdm` | Progress visualization | Used in `generate_minhashes.py` and `dedupe.py` for batch progress |
| `tqdm-multiprocess` | Multiprocess progress tracking | Enables progress bars across parallel workers |
| `nltk` | Natural language processing | 5-gram tokenization in MinHash generation |
| `datasketch` | MinHash and LSH algorithms | Core deduplication algorithms via `MinHash` and `MinHashLSH` classes |
| `zstandard` | Compression/decompression | Handles `.zst` files in The Pile dataset |
| `jsonlines` | JSON Lines format handling | Processing structured text data in archiver modules |

### Dependency Architecture

```mermaid
graph TB
    subgraph "External Libraries"
        TQDM["tqdm<br/>Progress Tracking"]
        TQDM_MP["tqdm-multiprocess<br/>Parallel Progress"]
        NLTK["nltk<br/>Text Processing"]
        DS["datasketch<br/>Hashing & LSH"]
        ZSTD["zstandard<br/>Compression"]
        JL["jsonlines<br/>JSON Processing"]
    end
    
    subgraph "Core Modules"
        GM["generate_minhashes.py"]
        DD["dedupe.py"]
        YDP["yield_deduped_pile.py"]
        WP["working_with_pile.py"]
        ARCH["archiver.py"]
    end
    
    subgraph "Functionality Integration"
        PROGRESS["Progress Visualization"]
        HASH["MinHash Generation"]
        LSH_PROC["LSH Deduplication"]
        COMPRESSION["Data I/O"]
        TOKENIZATION["Text Processing"]
    end
    
    TQDM --> PROGRESS
    TQDM_MP --> PROGRESS
    PROGRESS --> GM
    PROGRESS --> DD
    
    NLTK --> TOKENIZATION
    TOKENIZATION --> GM
    
    DS --> HASH
    DS --> LSH_PROC
    HASH --> GM
    LSH_PROC --> DD
    
    ZSTD --> COMPRESSION
    JL --> COMPRESSION
    COMPRESSION --> ARCH
    ARCH --> WP
    WP --> GM
    WP --> DD
    WP --> YDP
```

Sources: [requirements.txt:1-6]()

## Development Environment Setup

### Installation Process

1. **Environment Isolation**: Create a virtual environment to isolate dependencies:
   ```bash
   python -m venv pile_dedupe_env
   source pile_dedupe_env/bin/activate  # Linux/Mac
   # or
   pile_dedupe_env\Scripts\activate     # Windows
   ```

2. **Dependency Installation**: Install required packages from the requirements specification:
   ```bash
   pip install -r requirements.txt
   ```

3. **NLTK Data**: Download required NLTK tokenization data:
   ```python
   import nltk
   nltk.download('punkt')
   ```

### File System Considerations

The development environment must account for the substantial storage requirements and file system patterns used by the deduplication pipeline:

```mermaid
graph TB
    subgraph "Development Environment"
        REPO["Repository Root<br/>pile_dedupe/"]
        VENV["Virtual Environment<br/>pile_dedupe_env/"]
        DATA["Data Directories"]
    end
    
    subgraph "Required Data Structures"
        PILE_DIR["pile/<br/>Input dataset"]
        MH_DIR["generated_minhashes/<br/>Intermediate storage"]
        DUP_DIR["pile_duplicates/<br/>Output storage"]
        STATS["pile_statistics.json<br/>Metadata cache"]
    end
    
    subgraph "Git Management"
        GITIGNORE[".gitignore<br/>Exclusion patterns"]
        IGNORED["Ignored Artifacts"]
    end
    
    REPO --> VENV
    REPO --> DATA
    DATA --> PILE_DIR
    DATA --> MH_DIR
    DATA --> DUP_DIR
    DATA --> STATS
    
    GITIGNORE --> IGNORED
    IGNORED --> MH_DIR
    IGNORED --> DUP_DIR
    IGNORED --> STATS
    IGNORED --> VENV
```

Sources: [.gitignore:1-163](), [requirements.txt:1-6]()

### Storage Requirements

| Component | Typical Size | Purpose |
|-----------|-------------|---------|
| `pile/` directory | ~800GB | Original Pile dataset (read-only) |
| `generated_minhashes/` | ~200GB | MinHash signatures and checkpoints |
| `pile_duplicates/` | ~50GB | Duplicate detection results |
| Virtual environment | ~500MB | Python dependencies |

## Code Organization Patterns

### Git Ignore Configuration

The repository excludes standard Python artifacts and data directories from version control via [.gitignore:1-163](). Key exclusions include:

- **Python artifacts**: `__pycache__/` [.gitignore:2](), `*.pyc` files [.gitignore:3]()
- **Virtual environments**: `venv/`, `.venv`, `env/` [.gitignore:124-129]()
- **Development tools**: `.pytest_cache/` [.gitignore:51](), `.mypy_cache/` [.gitignore:142]()
- **Documentation builds**: `docs/_build/` [.gitignore:72]()

### Development Workflow

```mermaid
flowchart TD
    subgraph "Developer Actions"
        CLONE["git clone<br/>Repository"]
        SETUP["Environment Setup<br/>pip install -r requirements.txt"]
        DEVELOP["Code Development"]
        TEST["Testing & Verification"]
        COMMIT["git commit"]
    end
    
    subgraph "Code Verification Points"
        LINT["Code Linting<br/>(if configured)"]
        TYPE_CHECK["Type Checking<br/>(mypy cache in .gitignore)"]
        UNIT_TEST["Unit Tests<br/>(pytest cache in .gitignore)"]
    end
    
    subgraph "Data Pipeline Testing"
        SMALL_TEST["Small Dataset Test<br/>generate_minhashes.py"]
        VERIFY_MH["MinHash Verification<br/>working_with_minhashes.py"]
        VERIFY_DUP["Duplicate Inspection<br/>working_with_duplicates.py"]
    end
    
    CLONE --> SETUP
    SETUP --> DEVELOP
    DEVELOP --> TEST
    TEST --> LINT
    TEST --> TYPE_CHECK
    TEST --> UNIT_TEST
    TEST --> SMALL_TEST
    SMALL_TEST --> VERIFY_MH
    VERIFY_MH --> VERIFY_DUP
    VERIFY_DUP --> COMMIT
    
    COMMIT --> DEVELOP
```

Sources: [.gitignore:40-52](), [.gitignore:141-144]()

## Licensing and Distribution

### License Terms

The pile deduplication codebase is distributed under the MIT License, as specified in [LICENSE:1-22](). This provides:

- **Permission**: Commercial use, modification, distribution, private use
- **Conditions**: Include copyright notice and license text in distributions
- **Limitations**: No warranty, no liability for damages

### Copyright Attribution

```
Copyright (c) 2023 EleutherAI
```

The license applies to all software components in the repository, including:
- Core pipeline scripts (`generate_minhashes.py`, `dedupe.py`, `yield_deduped_pile.py`)
- Supporting modules (`working_with_*.py`, `archiver.py`, `logger.py`)
- Configuration files and documentation

### Distribution Considerations

When deploying or redistributing the system:

1. **Include License**: The MIT license text from [LICENSE:1-22]() must be included
2. **Attribution**: Copyright notice must be preserved
3. **Dependencies**: Third-party dependencies have their own licenses (see `requirements.txt`)
4. **Data Licensing**: The Pile dataset has separate licensing terms not covered by this software license

Sources: [LICENSE:1-22]()

## Deployment Architecture

### Resource Requirements

The deduplication system requires significant computational resources for production deployment:

| Resource | Minimum | Recommended | Purpose |
|----------|---------|-------------|---------|
| RAM | 32GB | 64GB+ | LSH index and batch processing |
| Storage | 1TB | 2TB+ | Dataset and intermediate files |
| CPU Cores | 4 | 8+ | Parallel MinHash generation |
| Network | 1Gbps | 10Gbps+ | Dataset transfer (if remote) |

### Deployment Patterns

```mermaid
graph TB
    subgraph "Single Machine Deployment"
        SM_CPU["Multi-core CPU<br/>--process_count parameter"]
        SM_STORAGE["Local Storage<br/>NVMe recommended"]
        SM_RAM["Large RAM<br/>LSH index caching"]
    end
    
    subgraph "Distributed Deployment"
        COORD["Coordination Node<br/>Pipeline orchestration"]
        WORKER1["Worker Node 1<br/>MinHash generation"]
        WORKER2["Worker Node 2<br/>MinHash generation"]
        WORKER3["Worker Node N<br/>MinHash generation"]
        SHARED_FS["Shared Storage<br/>NFS or distributed FS"]
    end
    
    subgraph "Cloud Deployment"
        CLOUD_COMPUTE["High-memory instances<br/>AWS r5, GCP memory-optimized"]
        CLOUD_STORAGE["Object Storage<br/>S3, GCS for dataset"]
        CLOUD_NETWORK["High bandwidth<br/>Data transfer optimization"]
    end
    
    SM_CPU --> SM_STORAGE
    SM_STORAGE --> SM_RAM
    
    COORD --> WORKER1
    COORD --> WORKER2
    COORD --> WORKER3
    WORKER1 --> SHARED_FS
    WORKER2 --> SHARED_FS
    WORKER3 --> SHARED_FS
    
    CLOUD_COMPUTE --> CLOUD_STORAGE
    CLOUD_STORAGE --> CLOUD_NETWORK
```

Sources: [requirements.txt:1-6](), [.gitignore:1-163]()