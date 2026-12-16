<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/deduplicate-text-datasets · page 3 Installation and Setup · fetched 2026-11-24 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [requirements-tf.txt](requirements-tf.txt)

</details>



This document provides comprehensive instructions for installing and setting up the deduplicate-text-datasets system. It covers installing both the Rust-based deduplication core and the Python utilities needed for dataset handling. For information about how to use the system after installation, see [Usage Guides](#6).

## Overview

The deduplicate-text-datasets system consists of two main components:
1. A Rust-based implementation of the ExactSubstr deduplication technique
2. Python scripts for dataset loading, processing, and integration

This installation guide will walk you through setting up both components and ensuring they work together properly.

```mermaid
flowchart TD
    subgraph "Installation Components"
        A["Rust Environment"] --- B["Python Environment"]
        A --- C["C Compiler (GCC)"]
        B --- D["Python Dependencies"]
        D --- E["TensorFlow Dependencies"]
        D --- F["General Dependencies"]
    end
    
    subgraph "Resulting System"
        G["Compiled Rust\nDeduplication Core"] --- H["Python Scripts"]
        G --- I["SuffixTable Implementation"]
        H --- J["Dataset Handling"]
        H --- K["Deduplication Pipeline"]
    end
    
    A --> G
    B --> H
    C --> G
```

Sources: [README.md:39-53]()

## System Requirements

The system requirements depend on the size of the datasets you plan to process:

| Dataset Size | RAM Requirements | CPU Cores | Disk Space | Notes |
|--------------|------------------|-----------|------------|-------|
| Small (<10GB) | ~16GB | Few cores | ~2x dataset size | Suitable for testing and small projects |
| Medium (10-100GB) | ~200GB | 16+ cores | ~3x dataset size | |
| Large (>100GB) | >600GB | 96+ cores recommended | >1TB | Required for datasets like C4 (~300GB) |

When setting up for large datasets, note that the suffix array construction and duplicate detection processes are designed to maximize parallelization. The system architecture allows for distributed processing across multiple cores.

Sources: [README.md:30-33]()

## Installing Rust Components

### Installing Rust

The core deduplication engine is implemented in Rust. To install Rust:

```bash
curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh
```

Follow the prompts to complete the installation. Once installed, restart your terminal or run `source $HOME/.cargo/env` to update your environment variables.

### Installing C Compiler

The Rust code depends on a C compiler for building certain components. On Ubuntu/Debian systems:

```bash
sudo apt-get install gcc
```

On other systems, ensure you have a compatible C compiler installed.

### Building the Rust Code

After cloning the repository, build the Rust code by running:

```bash
cargo build
```

This compiles the Rust implementation of the deduplication system, creating a binary that will be used by the Python scripts.

```mermaid
flowchart LR
    A["Install Rust"] --> B["Install GCC"]
    B --> C["Clone Repository"]
    C --> D["cargo build"]
    D --> E["Compiled Binary\n(target/debug/dedup_dataset)"]
    
    subgraph "Key Rust Components"
        F["SuffixTable\nsrc/table.rs"] --- G["Commands\nsrc/main.rs"]
    end
    
    E --> F
    E --> G
```

Sources: [README.md:39-45](), [Cargo.toml:1-16]()

## Installing Python Dependencies

Python is used for dataset loading, processing, and for the end-to-end deduplication pipeline.

### Basic Dependencies

Install the basic Python dependencies:

```bash
pip3 install numpy scipy sentencepiece
```

### TensorFlow Dependencies

Many of the scripts work with TensorFlow datasets. Install TensorFlow and related packages:

```bash
pip3 install -r requirements-tf.txt
```

This installs TensorFlow 2.9.0 and tensorflow-datasets 4.9.3, along with other required packages.

```mermaid
classDiagram
    class "Python Environment" {
        +load_dataset.py
        +make_suffix_array.py
        +count_occurrences.py
        +finish_dedup_wiki40b.py
    }
    
    class "Basic Dependencies" {
        +numpy
        +scipy
        +sentencepiece
    }
    
    class "TensorFlow Dependencies" {
        +tensorflow
        +tensorflow-datasets
        +tensorflow-estimator
        +tensorflow-metadata
    }
    
    "Python Environment" --> "Basic Dependencies" : requires
    "Python Environment" --> "TensorFlow Dependencies" : requires
```

Sources: [README.md:46-52](), [requirements-tf.txt:1-6]()

## Verifying Installation

To verify that your installation works correctly, you can run a simple end-to-end test:

1. Load a small dataset:
```bash
python3 scripts/load_dataset.py --data_dir ~/tensorflow_datasets --save_dir data --name wiki40b --split test
```

2. Create a suffix array for the dataset:
```bash
python3 scripts/make_suffix_array.py data/wiki40b.test
```

3. Test a simple query to ensure the suffix array works:
```bash
python3 scripts/count_occurrences.py --suffix data/wiki40b.test --query " on Tuesday"
```

If everything is working correctly, the last command should report the number of occurrences of the phrase " on Tuesday" in the wiki40b test dataset.

Sources: [README.md:68-100]()

## File System Configuration

For processing large datasets, you may need to increase the limit on the number of open files:

```bash
ulimit -Sn 1000000
```

This is recommended before running the `make_suffix_array.py` script on large datasets to prevent "too many open files" errors during parallel processing.

```mermaid
flowchart TD
    A["System Configuration"] --> B["Set ulimit\nfor open files"]
    A --> C["Ensure sufficient\ndisk space"]
    A --> D["Configure memory\nswap if needed"]
    
    subgraph "Affected Components"
        E["make_suffix_array.py"]
        F["self-similar command"]
        G["collect command"]
    end
    
    B --> E
    C --> E
    C --> F
    C --> G
    D --> F
```

Sources: [README.md:88]()

## Managing Memory Usage

For large datasets, memory usage is a critical concern. The system is designed to handle datasets that may not fit entirely in memory by:

1. **Chunking**: The suffix array construction splits large files into manageable chunks
2. **Parallel Processing**: Processing chunks in parallel to maximize throughput
3. **Merging**: Combining partial results efficiently

The system architecture allows for processing datasets of virtually any size, limited only by available disk space.

```mermaid
flowchart LR
    A["Large Dataset"] --> B{"Split into Chunks"}
    B --> C["Chunk 1"]
    B --> D["Chunk 2"]
    B --> E["..."]
    B --> F["Chunk N"]
    
    C --> G["Process Chunk 1"]
    D --> H["Process Chunk 2"]
    E --> I["..."]
    F --> J["Process Chunk N"]
    
    G --> K["Partial Result 1"]
    H --> L["Partial Result 2"]
    I --> M["..."]
    J --> N["Partial Result N"]
    
    K --> O["Merge Results"]
    L --> O
    M --> O
    N --> O
    
    O --> P["Final Result"]
    
    subgraph "Memory-Efficient Processing"
        B
        G
        H
        I
        J
        O
    end
```

Sources: [README.md:286-312]()

## Common Installation Issues and Solutions

| Issue | Solution |
|-------|----------|
| "error: linking with `cc` failed" | Ensure you have gcc installed. Run `sudo apt-get install gcc` on Ubuntu/Debian. |
| "too many open files" | Increase the file limit with `ulimit -Sn 1000000`. |
| "out of memory" | Either reduce the dataset size or use a machine with more RAM. |
| "cargo command not found" | Make sure Rust is installed and added to your PATH. Run `source $HOME/.cargo/env`. |
| TensorFlow import errors | Ensure you've installed the correct version of TensorFlow for your Python environment using `pip3 install -r requirements-tf.txt`. |

Sources: [README.md:88]()

## Next Steps

After successfully installing the system, you can:

1. Begin deduplicating your own datasets using the [Deduplicating a Single File](#6.1) guide
2. Run the full pipeline as described in [Running the Full Pipeline](#6.2)
3. Or work with the Wiki40B dataset as shown in [Working with Wiki40B](#6.3)

Sources: [README.md:250-262]()

---

