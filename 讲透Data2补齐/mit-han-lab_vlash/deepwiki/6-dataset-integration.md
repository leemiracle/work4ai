<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/vlash · page 6 Dataset Integration · fetched 2026-11-22 -->

# Dataset Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vlash/datasets/compat.py](vlash/datasets/compat.py)
- [vlash/train.py](vlash/train.py)

</details>



This page documents how VLASH integrates with LeRobot datasets, including the compatibility layer for legacy formats, the `VLASHDataset` implementation with temporal delay augmentation, and dataset configuration parameters.

For information about training with datasets, see [Training Pipeline Overview](#4.1). For dataset-specific configuration parameters, see [Dataset Configuration](#6.3).

## Overview

VLASH extends the LeRobot dataset infrastructure to support asynchronous policy training. The system provides two main capabilities:

1. **Format Compatibility**: A patching layer that enables loading of both LeRobot v2.1 (JSONL-based) and v3.0 (Parquet-based) datasets without modification
2. **Temporal Augmentation**: The `VLASHDataset` class wraps LeRobot datasets and applies temporal delay augmentation during training

The integration is transparent—VLASH automatically detects dataset versions and applies appropriate handling while preserving the LeRobot API surface.

**Sources**: [vlash/train.py:76-137](), [vlash/datasets/compat.py:1-311]()

## Dataset Format Compatibility Layer

### Version Detection and Patching

VLASH patches the `lerobot.datasets` module on import to support v2.1 datasets alongside v3.0 datasets. The compatibility layer intercepts version checking, metadata loading, and file path resolution.

```mermaid
graph TB
    Import["import vlash.datasets.compat"]
    Apply["apply_patches()"]
    
    subgraph "Patched lerobot.datasets Functions"
        GetVersion["get_safe_version()<br/>Allow v2.x without error"]
        CheckVersion["check_version_compatibility()<br/>Warn instead of raise"]
        LoadEpisodes["load_episodes()<br/>Support jsonl format"]
        LoadStats["load_stats()<br/>Aggregate per-episode stats"]
        LoadTasks["load_tasks()<br/>Support jsonl format"]
    end
    
    subgraph "Patched LeRobotDatasetMetadata Methods"
        GetDataPath["get_data_file_path()<br/>Support {episode_chunk} format"]
        GetVideoPath["get_video_file_path()<br/>Support {episode_index} format"]
    end
    
    Import --> Apply
    Apply --> GetVersion
    Apply --> CheckVersion
    Apply --> LoadEpisodes
    Apply --> LoadStats
    Apply --> LoadTasks
    Apply --> GetDataPath
    Apply --> GetVideoPath
    
    GetVersion -.->|"Returns 'v2.1' tag"| Warn["logging.warning()"]
    CheckVersion -.->|"Major version < current"| Warn
```

**Diagram**: Compatibility layer architecture showing patched functions and methods

**Sources**: [vlash/datasets/compat.py:274-310]()

### Format Differences

The key differences between v2.1 and v3.0 formats are handled transparently:

| Aspect | v2.1 Format | v3.0 Format | Compatibility Handling |
|--------|-------------|-------------|------------------------|
| **Episode Metadata** | `meta/episodes.jsonl` | `episodes/*.parquet` | `patched_load_episodes()` reads JSONL and adds v3.0 fields |
| **Statistics** | `meta/episodes_stats.jsonl` (per-episode) | `meta/stats.json` (global) | `patched_load_stats()` aggregates episodes using parallel variance |
| **Tasks** | `meta/tasks.jsonl` | `meta/tasks.parquet` | `patched_load_tasks()` converts JSONL to DataFrame |
| **Data Paths** | `data/chunk-{episode_chunk}/episode_{episode_index}.parquet` | `data/chunk-{chunk_index}/{file_index:06d}.parquet` | `make_patched_path_method()` supports both formats |
| **Video Paths** | `videos/chunk-{episode_chunk}/{video_key}_episode_{episode_index}.mp4` | `videos/{video_key}/chunk-{chunk_index}/{file_index:06d}.mp4` | Same patched method for video files |

**Sources**: [vlash/datasets/compat.py:91-143](), [vlash/datasets/compat.py:190-223](), [vlash/datasets/compat.py:255-271]()

### Version Checking Flow

```mermaid
sequenceDiagram
    participant User as "make_vlash_dataset()"
    participant Meta as "LeRobotDatasetMetadata"
    participant Patch as "patched_get_safe_version()"
    participant Hub as "HfApi"
    participant Load as "patched_load_episodes()"
    participant FS as "File System"
    
    User->>Meta: __init__(repo_id)
    Meta->>Patch: Get version
    Patch->>Hub: list_repo_refs()
    Hub-->>Patch: Tags: ["v2.1", "v3.0"]
    
    alt Latest is v2.x
        Patch->>Patch: logging.warning("v2.1 compatibility")
        Patch-->>Meta: "v2.1"
    else Latest is v3.x
        Patch-->>Meta: "v3.0"
    end
    
    Meta->>Load: Load episodes
    Load->>FS: Check meta/episodes.jsonl
    
    alt v2.1 format (jsonl exists)
        FS-->>Load: JSONL data
        Load->>Load: Parse and add v3.0 fields
        Load-->>Meta: Dataset with synthetic fields
    else v3.0 format
        FS-->>Load: Parquet data
        Load-->>Meta: Dataset as-is
    end
    
    Meta-->>User: Metadata ready
```

**Diagram**: Sequence showing version detection and episode loading for v2.1 datasets

**Sources**: [vlash/datasets/compat.py:42-88](), [vlash/datasets/compat.py:91-142]()

### Statistics Aggregation for v2.1

For v2.1 datasets with per-episode statistics, the compatibility layer aggregates them into global statistics using the parallel variance algorithm:

```
Total Mean: μ_total = Σ(μ_i × n_i) / N

Total Variance: σ²_total = Σ((σ²_i + δ²_i) × n_i) / N
    where δ_i = μ_i - μ_total
```

This ensures that v2.1 datasets have the same statistical information as v3.0 datasets with pre-computed global stats.

**Sources**: [vlash/datasets/compat.py:145-188](), [vlash/datasets/compat.py:190-222]()

## VLASHDataset Class

### Purpose and Implementation

The `VLASHDataset` class extends LeRobot's dataset interface to add temporal delay augmentation. It wraps a standard LeRobot dataset and intercepts `__getitem__` calls to apply random temporal offsets.

```mermaid
graph LR
    subgraph "Standard LeRobot Flow"
        LR_DS["LeRobotDataset"]
        LR_Get["__getitem__(idx)"]
        LR_Return["Return frames [idx, idx+1, ..., idx+49]"]
        
        LR_DS --> LR_Get
        LR_Get --> LR_Return
    end
    
    subgraph "VLASH Augmented Flow"
        VLASH_DS["VLASHDataset<br/>(wraps LeRobotDataset)"]
        Random["offset = random.randint(0, max_delay_steps)"]
        Shifted["__getitem__(idx + offset)"]
        VLASH_Return["Return frames [idx+offset, ..., idx+49+offset]"]
        
        VLASH_DS --> Random
        Random --> Shifted
        Shifted --> VLASH_Return
    end
    
    User["DataLoader"] --> VLASH_DS
    Shifted -.->|"Calls base dataset"| LR_Get
    
    Note1["Synchronous Training:<br/>max_delay_steps = 0<br/>offset always 0"]
    Note2["Asynchronous Training:<br/>max_delay_steps = 8<br/>offset in [0, 8]"]
```

**Diagram**: VLASHDataset wrapping and temporal augmentation mechanism

**Sources**: [vlash/train.py:76-137]()

### Temporal Delay Augmentation Explained

The temporal delay augmentation teaches policies to handle stale observations, which is critical for asynchronous inference where observations lag behind execution.

**Training Configuration**:
- `max_delay_steps: 0` → Synchronous training (no delays)
- `max_delay_steps: 8` → Asynchronous training (random delays 0-8 steps)

**Augmentation Mechanics** (assuming `chunk_size=50`, `max_delay_steps=8`):

1. **Without Augmentation** (standard LeRobot):
   - Query index: `idx`
   - Returns: actions `[idx, idx+1, ..., idx+49]`
   - Policy learns: "given observation at time `t`, predict actions `[t, t+1, ..., t+49]`"

2. **With Augmentation** (VLASH):
   - Query index: `idx`
   - Random offset: `offset ∈ [0, 8]`
   - Returns: actions `[idx+offset, idx+1+offset, ..., idx+49+offset]`
   - Policy learns: "given observation at time `t`, predict actions starting `offset` steps in the future"

This simulates the temporal lag in asynchronous inference, where observations are captured at time `t` but actions execute at time `t + delay`.

**Sources**: [vlash/train.py:76-97]()

### Dataset Creation Flow

```mermaid
graph TD
    Config["VLASHTrainConfig<br/>dataset.repo_id<br/>max_delay_steps"]
    MakeDS["make_vlash_dataset(cfg)"]
    
    ImageTF["ImageTransforms<br/>(if enabled)"]
    Meta["LeRobotDatasetMetadata<br/>Load camera_keys, stats"]
    DeltaTS["resolve_delta_timestamps()<br/>Policy-specific timestamps"]
    
    CreateVLASH["VLASHDataset(...,<br/>max_delay_steps=cfg.max_delay_steps)"]
    
    ApplyStats["Apply ImageNet stats<br/>(if use_imagenet_stats=True)"]
    
    Return["Return VLASHDataset"]
    
    Config --> MakeDS
    MakeDS --> ImageTF
    MakeDS --> Meta
    MakeDS --> DeltaTS
    
    ImageTF --> CreateVLASH
    Meta --> CreateVLASH
    DeltaTS --> CreateVLASH
    
    CreateVLASH --> ApplyStats
    ApplyStats --> Return
```

**Diagram**: Dataset creation pipeline in `make_vlash_dataset()`

**Sources**: [vlash/train.py:76-137]()

### Integration with Training Pipeline

The `VLASHDataset` is instantiated during training setup and wrapped with a standard PyTorch `DataLoader`:

```mermaid
sequenceDiagram
    participant Train as "train()"
    participant Make as "make_vlash_dataset()"
    participant VLASH as "VLASHDataset"
    participant Sampler as "EpisodeAwareSampler"
    participant DL as "DataLoader"
    participant Loop as "Training Loop"
    
    Train->>Make: Create dataset
    Make->>VLASH: __init__(max_delay_steps=8)
    VLASH-->>Make: Dataset ready
    Make-->>Train: VLASHDataset
    
    Train->>Sampler: Create sampler (if needed)
    Train->>DL: Create DataLoader(dataset, sampler)
    
    Train->>Loop: Start training
    loop Each Step
        Loop->>DL: next(dl_iter)
        DL->>VLASH: __getitem__(idx)
        VLASH->>VLASH: offset = randint(0, max_delay_steps)
        VLASH->>VLASH: Query base dataset at idx+offset
        VLASH-->>DL: Batch with temporal offset
        DL-->>Loop: Augmented batch
        Loop->>Loop: Forward + backward
    end
```

**Diagram**: VLASHDataset usage during training

**Sources**: [vlash/train.py:348-359](), [vlash/train.py:416-446]()

## Dataset Configuration

### Configuration Parameters

Dataset parameters are specified in the training configuration YAML under the `dataset` section:

| Parameter | Type | Description | Example |
|-----------|------|-------------|---------|
| `repo_id` | `str` | Hugging Face dataset repository | `"lerobot/aloha_sim_insertion_human"` |
| `root` | `str` | Local cache directory | `"~/.cache/lerobot"` |
| `revision` | `str` | Git revision/tag to load | `"v2.1"` or `"main"` |
| `episodes` | `list[int]` or `null` | Episode indices to load (null = all) | `[0, 1, 2]` |
| `video_backend` | `str` | Video decoding backend | `"pyav"` or `"torchvision"` |
| `streaming` | `bool` | Enable streaming mode | `false` |
| `use_imagenet_stats` | `bool` | Override stats with ImageNet normalization | `false` |
| `image_transforms.enable` | `bool` | Enable image augmentation | `true` |

**Top-level training parameters** that affect dataset behavior:

| Parameter | Type | Description | Values |
|-----------|------|-------------|--------|
| `max_delay_steps` | `int` | Maximum temporal delay for augmentation | `0` (sync) or `8` (async) |
| `batch_size` | `int` | Batch size per GPU | `8`, `16` |
| `num_workers` | `int` | DataLoader worker processes | `4`, `8` |

**Sources**: Example configs in [examples/train/pi0/async.yaml](), [examples/train/pi05/async_lora.yaml]()

### Dataset Selection Examples

**Example 1: Training on specific episodes with v2.1 dataset**
```yaml
dataset:
  repo_id: "lerobot/aloha_sim_insertion_human"
  revision: "v2.1"
  episodes: [0, 1, 2, 3, 4]  # First 5 episodes only
  video_backend: "pyav"
  
max_delay_steps: 8  # Asynchronous training
```

**Example 2: Training on full v3.0 dataset with ImageNet stats**
```yaml
dataset:
  repo_id: "lerobot/pusht"
  revision: "v3.0"
  episodes: null  # All episodes
  use_imagenet_stats: true
  image_transforms:
    enable: true
    
max_delay_steps: 0  # Synchronous training
```

**Sources**: [vlash/train.py:99-136]()

### ImageNet Statistics Override

When `use_imagenet_stats: true`, VLASH replaces dataset-specific normalization statistics with ImageNet statistics for all camera keys:

```
Mean: [0.485, 0.456, 0.406]
Std:  [0.229, 0.224, 0.225]
```

This can improve transfer learning when using vision encoders pre-trained on ImageNet.

**Sources**: [vlash/train.py:132-136]()

## Dataset Loading Pipeline

### Complete Loading Flow

```mermaid
graph TD
    Start["train(cfg)"]
    
    MainProc{"Is main process?"}
    
    MakeMain["make_vlash_dataset(cfg)<br/>(Main process downloads)"]
    Wait1["accelerator.wait_for_everyone()"]
    MakeOther["make_vlash_dataset(cfg)<br/>(Other processes use cache)"]
    
    Merge["All processes have dataset"]
    
    CreateSampler["Create EpisodeAwareSampler<br/>(if drop_n_last_frames)"]
    CreateDL["Create DataLoader<br/>num_workers, batch_size, sampler"]
    
    Prepare["accelerator.prepare()<br/>Wrap for distributed training"]
    
    Cycle["dl_iter = cycle(dataloader)"]
    
    TrainLoop["Training loop:<br/>batch = next(dl_iter)"]
    
    Start --> MainProc
    MainProc -->|Yes| MakeMain
    MainProc -->|No| Wait1
    MakeMain --> Wait1
    Wait1 --> MakeOther
    MakeOther --> Merge
    
    Merge --> CreateSampler
    CreateSampler --> CreateDL
    CreateDL --> Prepare
    Prepare --> Cycle
    Cycle --> TrainLoop
```

**Diagram**: Complete dataset loading flow in distributed training

**Sources**: [vlash/train.py:348-446]()

### Distributed Training Considerations

In multi-GPU training, VLASH ensures only the main process downloads dataset files to avoid race conditions:

1. **Main process** (rank 0): Downloads dataset from Hub to local cache
2. **Barrier**: `accelerator.wait_for_everyone()` synchronizes all processes
3. **Other processes**: Load dataset from cache (already downloaded)
4. **Prepare**: Accelerator wraps dataloader for distributed sampling

The `cycle()` function wraps the dataloader to provide infinite iteration, restarting from the beginning when the dataset is exhausted.

**Sources**: [vlash/train.py:348-446]()

### Episode-Aware Sampling

For policies with `drop_n_last_frames` (e.g., trajectory prediction models that can't use final frames), VLASH uses `EpisodeAwareSampler` to ensure valid sampling:

```mermaid
graph LR
    Episode["Episode [0...99]"]
    DropFrames["drop_n_last_frames = 5"]
    Valid["Valid indices: [0...94]"]
    Invalid["Invalid indices: [95...99]<br/>(too close to end)"]
    
    Episode --> DropFrames
    DropFrames --> Valid
    DropFrames --> Invalid
    
    Valid -.->|"Can be sampled"| Sampler["EpisodeAwareSampler"]
    Invalid -.->|"Skipped"| Sampler
```

**Diagram**: Episode-aware sampling excludes final frames that would create invalid queries

**Sources**: [vlash/train.py:418-428]()

### Memory and Performance Optimization

The DataLoader is configured for optimal performance:

- **`num_workers`**: Parallel data loading processes (typically 4-8)
- **`pin_memory=True`**: Enables faster GPU transfer for CUDA devices
- **`prefetch_factor=2`**: Pre-loads 2 batches per worker
- **`drop_last=False`**: Uses all data (important for small datasets)

For video decoding, `pyav` backend is typically faster than `torchvision` for MP4 files.

**Sources**: [vlash/train.py:430-439]()

---

## Summary

VLASH's dataset integration provides:

1. **Transparent Compatibility**: Automatic handling of v2.1 and v3.0 LeRobot formats through runtime patching
2. **Temporal Augmentation**: `VLASHDataset` adds random delays to simulate asynchronous observation lag
3. **Flexible Configuration**: Support for episode filtering, format selection, and normalization overrides
4. **Distributed-Ready**: Proper synchronization for multi-GPU training setups

The integration maintains the LeRobot API surface while extending it with VLASH-specific training capabilities. Users can switch between synchronous and asynchronous training modes by changing a single parameter (`max_delay_steps`) without modifying dataset code.

**Sources**: [vlash/train.py:76-446](), [vlash/datasets/compat.py:1-311]()

---

