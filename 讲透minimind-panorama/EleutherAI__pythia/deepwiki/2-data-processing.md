<!-- source: DeepWiki mcp.deepwiki.com · repo EleutherAI/pythia · page 2 Data Processing · fetched 2026-11-26 -->

# Data Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [case-studies/README.md](case-studies/README.md)
- [evals/README.md](evals/README.md)
- [utils/batch_viewer.py](utils/batch_viewer.py)
- [utils/checksum_shards.py](utils/checksum_shards.py)
- [utils/scrape.py](utils/scrape.py)
- [utils/shard_hashes.txt](utils/shard_hashes.txt)
- [utils/shard_memmap.py](utils/shard_memmap.py)
- [utils/unshard_memmap.py](utils/unshard_memmap.py)

</details>



This page documents the data processing pipeline used in the Pythia project, focusing on how training data is stored, verified, and manipulated for efficient language model training. The system is designed to handle extremely large datasets like The Pile in a memory-efficient and reproducible manner.

For information about the training methodology used with this data, see [Training Methodology](#1.2). For details about the specific data format structure, see [Data Format and Structure](#2.1).

## Overview

The Pythia data processing system manages pre-tokenized language model training data in a memory-mapped binary format. The system supports sharding (splitting) data into manageable chunks for distribution, unsharding (merging) for training, data integrity validation through checksums, and utilities for inspecting the data.

```mermaid
flowchart TD
    A["The Pile Dataset"] --> B["Tokenization"]
    B --> C["Sharded Files\n.bin/.idx format"]
    
    C --> D["checksum_shards.py\nVerify data integrity"]
    C --> E["unshard_memmap.py\nMerge shards"]
    E --> F["Memory-Mapped Dataset"]
    
    F --> G["batch_viewer.py\nInspect data"]
    F --> H["Training Pipeline"]
    
    I["shard_memmap.py\nCreate shards"] --> C
```

The diagram above illustrates the overall data flow in the Pythia processing pipeline.

Sources: [README.md:213-253](), [utils/batch_viewer.py](), [utils/unshard_memmap.py](), [utils/shard_memmap.py](), [utils/checksum_shards.py]()

## Data Format

Pythia uses a binary memory-mapped format for storing pre-tokenized data, consisting of two primary file types:

1. **`.bin` files** - Binary files containing the actual token IDs
2. **`.idx` files** - Index files storing position information for efficient random access

This format enables efficient access to massive datasets without loading them entirely into memory at once.

The training data for Pythia consists of tokenized sequences of integers, where each integer corresponds to a unique token index in the vocabulary. Documents are concatenated and separated by an `EOD` token, with each training sample or batch consisting of 2049 tokens (model sequence length of 2048 + 1 extra token for targets that are left-shifted by 1 during training).

```mermaid
graph LR
    subgraph "Binary Data Structure"
        A["Token Indices\n(Integers)"] --> B[".bin File\n(Token Data)"]
        C["Position Information"] --> D[".idx File\n(Access Indices)"]
    end
    
    subgraph "In-Memory Representation"
        E["MMapIndexedDataset"] --> F["Memory Mapped Array\n(Direct File Access)"]
        F --> G["Token Sequences\n(2049 tokens per sequence)"]
    end
    
    B --> E
    D --> E
```

Sources: [README.md:254-278](), [utils/batch_viewer.py:40-44]()

## Sharding and Unsharding

Sharding (splitting) and unsharding (merging) operations are crucial for efficiently handling the large datasets used in language model training. These operations allow for easier distribution, storage, and parallel processing of data.

### Sharding Process

The `shard_memmap.py` utility splits a single large `.bin` file into multiple smaller chunks of approximately 4.5GB each.

```mermaid
flowchart TD
    A["Large .bin File\n(Full Dataset)"] --> B["shard_memmap.py"]
    B --> C["Shard 0\n(~4.5GB)"]
    B --> D["Shard 1\n(~4.5GB)"]
    B --> E["Shard 2\n(~4.5GB)"]
    B --> F["..."]
    B --> G["Shard N\n(Remainder)"]
```

The sharding process:
1. Opens the source `.bin` file as a memory-mapped array
2. Calculates the number of shards needed based on a fixed shard size (5 billion bytes)
3. Creates individual shard files with appropriate naming convention
4. Writes chunks of the original array to each shard

Sources: [utils/shard_memmap.py:8-38]()

### Unsharding Process

The `unshard_memmap.py` utility reconstructs a single `.bin` file from multiple shards.

```mermaid
flowchart TD
    A["Shard 0"] --> B["unshard_memmap.py"]
    C["Shard 1"] --> B
    D["Shard 2"] --> B
    E["..."] --> B
    F["Shard N"] --> B
    B --> G["Reconstructed .bin File\n(Full Dataset)"]
```

The unsharding process:
1. Identifies all shard files using a naming pattern
2. Determines the total size of the output file based on shard sizes
3. Creates a new memory-mapped array of the appropriate size
4. Copies data from each shard into the correct position in the new array

Sources: [utils/unshard_memmap.py:8-46](), [README.md:142-148]()

## Data Verification

Data integrity is crucial for reproducible research. The Pythia suite includes tools to verify the integrity of data shards through SHA256 checksums.

### Checksum Verification

The `checksum_shards.py` utility compares the SHA256 hash of each shard against expected values stored in `shard_hashes.txt`.

```mermaid
flowchart TD
    A["Data Shard (.bin)"] --> B["Calculate SHA256"]
    C["shard_hashes.txt\n(Expected Hashes)"] --> D["Load Reference Hashes"]
    B --> E["Compare Hashes"]
    D --> E
    E -->|"Match"| F["Verification Success"]
    E -->|"Mismatch"| G["Verification Failure"]
```

This verification process ensures that:
1. Data shards weren't corrupted during transfer or storage
2. Researchers are working with identical data for reproducibility
3. Training runs can be faithfully replicated

Sources: [utils/checksum_shards.py:1-34](), [utils/shard_hashes.txt](), [README.md:140-141]()

## Data Exploration

The Pythia repository includes tools for inspecting and exploring the training data.

### Batch Viewer

The `batch_viewer.py` utility allows researchers to extract and view specific portions of the training dataloader, which is helpful for analysis and debugging.

```mermaid
flowchart TD
    A["Memory-Mapped Dataset\n(.bin/.idx files)"] --> B["batch_viewer.py"]
    B --> C["Extract Token Indices\n(start_iteration to end_iteration)"]
    C --> D["Save to NumPy Array\n(indicies.npy)"]
    D --> E["Analysis & Inspection"]
```

The batch viewer process:
1. Loads the dataset using `MMapIndexedDataset`
2. Extracts token indices for specified iterations
3. Saves them as a NumPy array for further analysis

Sources: [utils/batch_viewer.py:7-44](), [README.md:254-277]()

## Complete Data Pipeline

The complete data processing pipeline integrates all these components to efficiently handle large-scale language model training data.

```mermaid
flowchart TB
    A["Raw Data\n(The Pile)"] --> B["Tokenization"]
    B --> C["Pre-tokenized Data"]
    
    C --> D["shard_memmap.py\nCreate Shards"]
    D --> E["Sharded Data\n(.bin/.idx files)"]
    
    E --> F["checksum_shards.py\nVerify Integrity"]
    F --> G["Verified Shards"]
    
    G --> H["unshard_memmap.py\nMerge Shards"]
    H --> I["Memory-Mapped Dataset"]
    
    I --> J["batch_viewer.py\nInspect Data"]
    I --> K["Training Pipeline"]
    
    L["Data Analysis"] <-- J
```

Sources: [README.md:142-148](), [README.md:216-276]()

## Working with the Data

### Downloading Pre-processed Data

Pythia provides pre-shuffled versions of both the standard and deduplicated Pile datasets.

```python
# To download standard version
from huggingface_hub import hf_hub_download
hf_hub_download(repo_id="EleutherAI/pile-standard-pythia-preshuffled", 
                repo_type="dataset", 
                cache_dir="path/to/local/folder")

# To download deduped version
from huggingface_hub import hf_hub_download
hf_hub_download(repo_id="EleutherAI/pile-deduped-pythia-preshuffled", 
                repo_type="dataset", 
                cache_dir="path/to/local/folder")
```

After downloading, you need to merge the shards:

```bash
# Merge the shards
python utils/unshard_memmap.py --input_file "path/to/local/folder/document-00000-of-00020.bin" --num_shards 21 --output_dir "path/to/merged/folder/"

# Copy the index file
cp path/to/local/folder/document.idx path/to/merged/folder/document.idx
```

Sources: [README.md:230-253]()

### Exploring the Data

To extract specific portions of the training data:

```bash
python utils/batch_viewer.py \
  --start_iteration 0 \
  --end_iteration 1000 \
  --load_path path/to/merged/folder/document \
  --save_path path/to/save/folder/ \
  --conf_dir utils/dummy_config.yml
```

The extracted indices can then be loaded and analyzed:

```python
import numpy as np
indices = np.load("path/to/save/folder/indicies.npy")
```

Sources: [README.md:258-277]()

## Data Repository Structure

The Pythia repository maintains a structured organization for data processing tools:

| File | Purpose |
|------|---------|
| `utils/shard_memmap.py` | Creates shards from a single large `.bin` file |
| `utils/unshard_memmap.py` | Reconstructs a single `.bin` file from shards |
| `utils/checksum_shards.py` | Verifies data integrity using SHA256 checksums |
| `utils/shard_hashes.txt` | Contains expected SHA256 hashes for all shards |
| `utils/batch_viewer.py` | Extracts specific portions of the data for inspection |

Sources: [README.md:142-148](), [utils/batch_viewer.py](), [utils/unshard_memmap.py](), [utils/shard_memmap.py](), [utils/checksum_shards.py](), [utils/shard_hashes.txt]()

---

