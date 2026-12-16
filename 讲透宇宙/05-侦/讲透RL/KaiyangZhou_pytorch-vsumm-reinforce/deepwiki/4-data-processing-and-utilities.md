<!-- source: DeepWiki mcp.deepwiki.com · repo KaiyangZhou/pytorch-vsumm-reinforce · page 4 Data Processing and Utilities · fetched 2026-12-07 -->

# Data Processing and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [create_split.py](create_split.py)
- [utils.py](utils.py)

</details>



This document covers the data processing workflows and common utility functions that support the video summarization system. This includes dataset preparation, train/test splitting, file operations, logging, and checkpointing utilities that are used throughout the reinforcement learning pipeline.

For detailed information about dataset preparation workflows, see [Dataset Preparation](#4.1). For comprehensive documentation of shared utility functions, see [Common Utilities](#4.2).

## Data Processing Pipeline Overview

The data processing system transforms raw HDF5 video feature datasets into structured training/testing splits while providing essential utilities for file management, logging, and model checkpointing.

### Data Processing Workflow

```mermaid
flowchart TD
    A["HDF5 Dataset"] --> B["create_split.py"]
    B --> C["split_random()"]
    C --> D["JSON Split Files"]
    D --> E["Training Pipeline"]
    
    F["utils.py"] --> G["File Operations"]
    F --> H["Logging System"] 
    F --> I["Checkpointing"]
    F --> J["Metrics Tracking"]
    
    G --> K["mkdir_if_missing()"]
    G --> L["read_json()"]
    G --> M["write_json()"]
    
    H --> N["Logger class"]
    I --> O["save_checkpoint()"]
    J --> P["AverageMeter class"]
    
    E --> F
    
    subgraph "Dataset Processing"
        B
        C
        D
    end
    
    subgraph "System Utilities"
        F
        G
        H
        I
        J
    end
```

Sources: [create_split.py:1-60](), [utils.py:1-95]()

## Dataset Splitting System

The dataset splitting system handles the conversion of HDF5 video feature datasets into structured JSON split files for training and evaluation.

### Split Generation Architecture

```mermaid
graph TD
    A["argparse.ArgumentParser"] --> B["Command Line Args"]
    B --> C["create() function"]
    C --> D["h5py.File()"]
    D --> E["dataset.keys()"]
    E --> F["split_random()"]
    F --> G["np.random.choice()"]
    G --> H["train_keys, test_keys"]
    H --> I["write_json()"]
    I --> J["splits.json"]
    
    subgraph "Configuration Parameters"
        K["--dataset"]
        L["--save-dir"]
        M["--save-name"] 
        N["--num-splits"]
        O["--train-percent"]
    end
    
    K --> B
    L --> B
    M --> B
    N --> B
    O --> B
    
    subgraph "Split Logic"
        F
        G
        H
    end
```

Sources: [create_split.py:11-17](), [create_split.py:20-32](), [create_split.py:34-60]()

The `create_split.py` script provides the following key components:

| Component | Function | Purpose |
|-----------|----------|---------|
| `split_random()` | [create_split.py:20-32]() | Randomly divides video keys into training and testing sets |
| `create()` | [create_split.py:34-58]() | Main orchestrator that loads HDF5 data and generates multiple splits |
| Command-line interface | [create_split.py:11-17]() | Configurable parameters for dataset path, output location, and split ratios |

### Split Configuration Options

The splitting system supports the following configuration parameters:

- `--dataset`: Path to input HDF5 dataset file (required)
- `--save-dir`: Output directory for JSON split files (default: 'datasets')
- `--save-name`: Base name for output files (default: 'splits')  
- `--num-splits`: Number of random splits to generate (default: 5)
- `--train-percent`: Percentage of data for training (default: 0.8)

Sources: [create_split.py:11-17]()

## Common Utilities System

The utilities module provides essential infrastructure functions used throughout the video summarization system.

### Utility Functions Architecture

```mermaid
graph TD
    A["utils.py"] --> B["File Operations"]
    A --> C["Logging System"]
    A --> D["Model Management"] 
    A --> E["Metrics Tracking"]
    
    B --> F["mkdir_if_missing()"]
    B --> G["read_json()"]  
    B --> H["write_json()"]
    
    C --> I["Logger class"]
    I --> J["sys.stdout"]
    I --> K["file output"]
    
    D --> L["save_checkpoint()"]
    L --> M["torch.save()"]
    
    E --> N["AverageMeter class"]
    N --> O["update()"]
    N --> P["reset()"]
    
    subgraph "Core Utility Classes"
        I
        N
    end
    
    subgraph "File System Functions"
        F
        G
        H
        L
    end
```

Sources: [utils.py:11-17](), [utils.py:19-37](), [utils.py:39-41](), [utils.py:43-78](), [utils.py:80-88]()

### Key Utility Components

| Component | Type | Purpose |
|-----------|------|---------|
| `mkdir_if_missing()` | Function | Creates directories if they don't exist, handles race conditions |
| `AverageMeter` | Class | Tracks running averages and current values for metrics |
| `Logger` | Class | Dual output logging to console and file simultaneously |
| `save_checkpoint()` | Function | Saves PyTorch model state with directory creation |
| `read_json()` / `write_json()` | Functions | JSON file I/O with automatic directory creation |

Sources: [utils.py:11-17](), [utils.py:19-37](), [utils.py:43-78](), [utils.py:39-41](), [utils.py:80-88]()

### Logger Class Implementation

The `Logger` class provides comprehensive logging functionality:

- **Dual Output**: Writes to both console (`sys.stdout`) and file simultaneously
- **Context Management**: Supports `with` statement usage via `__enter__` and `__exit__`
- **Automatic Flushing**: Ensures immediate write-through to disk via `os.fsync()`
- **Safe Cleanup**: Proper file handle management in `__del__` and `close()` methods

Sources: [utils.py:43-78]()

### AverageMeter Class Implementation

The `AverageMeter` class tracks statistical metrics during training:

- **Current Value**: Stores the most recent measurement in `val`
- **Running Average**: Maintains cumulative average in `avg`
- **Accumulation**: Tracks total sum and count for precise average calculation
- **Reset Capability**: Provides `reset()` method to clear all tracked values

Sources: [utils.py:19-37]()

## Integration with Core System

The data processing and utilities integrate with the main training system through several key interfaces:

- **Dataset Loading**: JSON split files created by `create_split.py` are consumed by the main training orchestrator
- **Logging Infrastructure**: The `Logger` class is used throughout the system for training progress tracking
- **Model Persistence**: The `save_checkpoint()` function handles model state saving during training
- **Metrics Tracking**: `AverageMeter` instances track reward values and training statistics

Sources: [create_split.py:53-54](), [utils.py:43-78](), [utils.py:39-41](), [utils.py:19-37]()

---

