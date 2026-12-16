<!-- source: DeepWiki mcp.deepwiki.com · repo EleutherAI/pile_dedupe · page 2 Getting Started · fetched 2026-11-18 -->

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

