<!-- source: DeepWiki mcp.deepwiki.com · repo ZFTurbo/Music-Source-Separation-Training · page 7 Dataset System · fetched 2026-12-09 -->

# Dataset System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/changes.md](docs/changes.md)
- [docs/dataset_types.md](docs/dataset_types.md)
- [utils/audio_utils.py](utils/audio_utils.py)
- [utils/dataset.py](utils/dataset.py)
- [utils/losses.py](utils/losses.py)

</details>



The Dataset System handles loading, preprocessing, and augmenting audio data for training music source separation models. This system provides flexible support for diverse dataset organizations through 7 different dataset types, efficient metadata caching, chunk-based loading strategies, and an extensive augmentation pipeline.

## System Overview

The dataset system is organized around three main components:

1. **Data Loading Infrastructure** - The `MSSDataset` class and `prepare_data` function handle dataset initialization, metadata collection, and batch creation
2. **Dataset Type Handlers** - Seven different loading strategies accommodate various data organization schemes
3. **Processing Pipeline** - Audio loading, normalization, augmentation, and batch assembly

### High-Level Data Flow

```mermaid
flowchart TB
    Entry["prepare_data()"] --> InitCheck{"DDP<br>Initialized?"}
    InitCheck -->|"Yes"| DDPDataset["MSSDataset with<br>DistributedSampler"]
    InitCheck -->|"No"| RegularDataset["MSSDataset with<br>regular DataLoader"]
    
    DDPDataset --> MSSInit["MSSDataset.__init__()"]
    RegularDataset --> MSSInit
    
    MSSInit --> MetaLoad["get_metadata()"]
    MetaLoad --> MetaCache["metadata_<type>.pkl"]
    
    MetaLoad --> TypeCheck{"Dataset<br>Type?"}
    TypeCheck -->|"5,4,6 with chunks"| ChunkInit["_initialize_chunks_metadata()"]
    TypeCheck -->|"7"| ClassBalance["_build_class_to_tracks()"]
    TypeCheck -->|"1,2,3"| Ready
    
    ChunkInit --> ChunkCache["metadata_<type>_chunks.pkl"]
    ClassBalance --> ClassCache["class_to_tracks_cache.json"]
    
    ChunkCache --> Ready["Dataset Ready"]
    ClassCache --> Ready
    MetaCache --> Ready
    
    Ready --> GetItem["__getitem__(index)"]
    GetItem --> LoadAudio["Load audio chunks"]
    LoadAudio --> Augment["Apply augmentations"]
    Augment --> BatchOut["Return (stems, mix)"]
```

Sources: [utils/dataset.py:30-97](), [utils/dataset.py:179-226](), [utils/dataset.py:687-819]()

## Dataset Types

The system supports 7 dataset organization types, each optimized for different data layouts and training strategies:

| Type | Name | Description | Use Case |
|------|------|-------------|----------|
| 1 | MUSDB | Song folders containing stem files | Standard MUSDB18 structure |
| 2 | Stems | Instrument folders with audio files | Custom stem collections |
| 3 | CSV | Metadata-driven file list | Distributed file locations |
| 4 | Aligned | Aligned loading from song folders | Position-synchronized training |
| 5 | Precomputed | Pre-chunked with 50% overlap | Fast iteration with chunk filtering |
| 6 | Explicit Mixture | Aligned with mixture.wav files | Teacher-student / distillation training |
| 7 | Class-Balanced | Balanced sampling of rare instruments | Multi-instrument datasets with imbalance |

For detailed specifications of each dataset type, see [Dataset Types](#7.1).

Sources: [docs/dataset_types.md:1-153](), [utils/dataset.py:206-226]()

## MSSDataset Class

The `MSSDataset` class is the core PyTorch Dataset implementation that orchestrates all data loading operations. It dispatches to different loading methods based on the configured dataset type.

### MSSDataset Class Structure

```mermaid
classDiagram
    class MSSDataset {
        -config: ConfigDict
        -data_path: str | list
        -dataset_type: int
        -metadata: dict | list
        -chunk_size: int
        -min_mean_abs: float
        -aug: bool
        +__init__(config, data_path, metadata_path, dataset_type, batch_size, verbose)
        +__len__()
        +__getitem__(index)
        +get_metadata()
        +read_from_metadata_cache(track_paths, instr)
        +load_source(metadata, instr)
        +load_random_mix()
        +load_aligned_data()
        +load_class_balanced_aligned()
        +_load_chunk_by_offset(track_path, offset)
        +_initialize_chunks_metadata()
        +_build_class_to_tracks()
        +augm_data(source, instr)
    }
    
    class DataLoader {
        +batch_size
        +num_workers
        +pin_memory
    }
    
    class DistributedSampler {
        +num_replicas
        +rank
        +shuffle
    }
    
    MSSDataset --> DataLoader: "wrapped by"
    MSSDataset --> DistributedSampler: "used in DDP"
    MSSDataset --> load_chunk: "uses"
    MSSDataset --> process_chunk_worker: "multiprocessing"
```

Sources: [utils/dataset.py:178-469]()

### Initialization Parameters

The `MSSDataset.__init__` method accepts:

| Parameter | Type | Description |
|-----------|------|-------------|
| `config` | ConfigDict/OmegaConf | Full configuration including audio, training, and augmentation settings |
| `data_path` | str or list[str] | Path(s) to dataset root directory |
| `metadata_path` | str | Path to metadata cache file (e.g., `metadata_1.pkl`) |
| `dataset_type` | int | Dataset type (1-7) |
| `batch_size` | int | Batch size (optional, defaults to config value) |
| `verbose` | bool | Enable progress output |

The initialization process:
1. Stores configuration parameters
2. Checks for augmentation settings in config
3. Calls `get_metadata()` to load or build metadata cache
4. For types 5, 4 (with chunks), and 6: initializes chunk precomputation via `_initialize_chunks_metadata()`
5. For type 7: builds class-to-tracks mapping via `_build_class_to_tracks()`

Sources: [utils/dataset.py:179-226]()

## Data Loading Pipeline

The data loading pipeline is invoked via `__getitem__` and dispatches to different loading methods based on dataset type:

### __getitem__ Dispatch Logic

```mermaid
flowchart TB
    GetItem["__getitem__(index)"] --> TypeSwitch{"dataset_type?"}
    
    TypeSwitch -->|"7"| Type7["load_class_balanced_aligned()"]
    TypeSwitch -->|"5"| Type5["chunks_metadata[index]<br>_load_chunk_by_offset()"]
    TypeSwitch -->|"1, 2, 3"| Type123["load_random_mix()"]
    TypeSwitch -->|"4 or 6"| Type46Check{"do_chunks?"}
    
    Type46Check -->|"Yes"| Type46Chunk["Random from chunks_metadata<br>_load_chunk_by_offset()"]
    Type46Check -->|"No"| Type46Align["load_aligned_data()"]
    
    Type7 --> LoadComplete["Audio loaded"]
    Type5 --> LoadComplete
    Type123 --> LoadComplete
    Type46Chunk --> LoadComplete
    Type46Align --> LoadComplete
    
    LoadComplete --> AugCheck{"aug enabled?"}
    AugCheck -->|"Yes"| Loudness["Apply loudness scaling<br>per-stem random uniform"]
    AugCheck -->|"No"| MixCalc
    
    Loudness --> MixCalc{"Type 6 or 7?"}
    MixCalc -->|"Yes"| MixPre["mix already loaded"]
    MixCalc -->|"No"| MixSum["mix = res.sum(0)"]
    
    MixPre --> MP3Check{"mp3_compression_<br>on_mixture?"}
    MixSum --> MP3Check
    
    MP3Check -->|"Yes"| MP3["Apply AU.Mp3Compression"]
    MP3Check -->|"No"| TargetCheck
    
    MP3 --> TargetCheck{"target_instrument<br>specified?"}
    TargetCheck -->|"Yes"| ReturnSingle["Return (res[index], mix)"]
    TargetCheck -->|"No"| ReturnAll["Return (res, mix)"]
```

Sources: [utils/dataset.py:233-289]()

## Metadata and Caching System

The dataset system implements sophisticated caching to avoid repeated file I/O operations during training.

### Metadata Collection Process

The `get_metadata()` method collects track paths and lengths, using multiprocessing for parallel file scanning:

```mermaid
flowchart TB
    Start["get_metadata()"] --> TypeCheck{"dataset_type?"}
    
    TypeCheck -->|"1,4,5,6,7"| ScanFolders["Scan data_path for<br>song folders"]
    TypeCheck -->|"2"| ScanStems["Scan data_path/<instrument><br>for audio files"]
    TypeCheck -->|"3"| ReadCSV["Read CSV file(s)<br>with instrum,path columns"]
    
    ScanFolders --> CacheCheck1["read_from_metadata_cache()"]
    ScanStems --> CacheCheck2["read_from_metadata_cache()"]
    ReadCSV --> CacheCheck3["read_from_metadata_cache()"]
    
    CacheCheck1 --> NewTracks1["Remaining uncached tracks"]
    CacheCheck2 --> NewTracks2["Remaining uncached tracks"]
    CacheCheck3 --> NewTracks3["Remaining uncached tracks"]
    
    NewTracks1 --> MPCheck{"read_metadata_procs<br>> 1?"}
    NewTracks2 --> MPCheck
    NewTracks3 --> MPCheck
    
    MPCheck -->|"Yes"| Parallel["ThreadPoolExecutor/<br>multiprocessing.Pool"]
    MPCheck -->|"No"| Sequential["Sequential loop"]
    
    Parallel --> GetLength["get_track_set_length() or<br>get_track_length()"]
    Sequential --> GetLength
    
    GetLength --> Combine["Combine with cached metadata"]
    Combine --> Save["pickle.dump to<br>metadata_<type>.pkl"]
    Save --> Return["Return metadata"]
```

Sources: [utils/dataset.py:687-819](), [utils/dataset.py:119-147]()

### Chunk Precomputation

For dataset types 4, 5, and 6, the system can precompute valid chunks with configurable loudness filtering:

**Type 5 (Precomputed Chunks):** All tracks are split into overlapping chunks with 50% overlap. The system processes tracks in parallel using `multiprocessing.Pool` with `process_chunk_worker`, filtering out chunks below the `min_mean_abs` threshold.

**Type 4/6 with `precompute_chunks=True`:** A fixed number of random chunks are sampled and validated. This creates a deterministic training set of known-good chunks.

The chunk metadata is cached to `metadata_<type>_chunks.pkl` with configuration validation to ensure cache invalidation when chunk_size, min_mean_abs, or instruments change.

Sources: [utils/dataset.py:471-660]()

### Audio Chunk Loading

The `load_chunk()` function handles reading audio segments:

```python
# Loads a chunk from an audio file at a random or specified offset
def load_chunk(path, length, chunk_size, offset=None):
    if chunk_size <= length:
        if offset is None:
            offset = np.random.randint(length - chunk_size + 1)
        x = sf.read(path, dtype='float32', start=offset, frames=chunk_size)[0]
    else:
        # Zero-pad if file is shorter than chunk_size
        x = sf.read(path, dtype='float32')[0]
        pad = np.zeros((chunk_size - length, x.shape[-1]) if len(x.shape) > 1 else (chunk_size - length,))
        x = np.concatenate([x, pad], axis=0)
    # Convert mono to stereo format
    if len(x.shape) == 1:
        x = np.expand_dims(x, axis=1)
    return x.T  # Return as (channels, time)
```

Sources: [utils/dataset.py:100-116]()

### Loading Strategies by Type

Different dataset types use different loading strategies:

| Type | Method | Description |
|------|--------|-------------|
| 1, 2, 3 | `load_random_mix()` | Random chunks from random tracks per instrument |
| 4 | `load_aligned_data()` | All instruments from same song position |
| 5 | `_load_chunk_by_offset()` | Direct chunk access by precomputed offset |
| 6 | `load_aligned_data()` | Aligned loading with explicit mixture.wav |
| 7 | `load_class_balanced_aligned()` | Class-balanced sampling with aligned loading |

Sources: [utils/dataset.py:233-289](), [utils/dataset.py:855-879](), [utils/dataset.py:882-907](), [utils/dataset.py:389-468]()

## Data Augmentation Overview

The dataset system integrates an extensive augmentation pipeline to increase training data variety. Augmentations are controlled via the `augmentations` section in the configuration file and are applied during `__getitem__`.

### Augmentation Integration Points

Augmentations are applied at two stages:

1. **Per-stem augmentation** - During individual stem loading (in `load_source()` or after loading aligned data)
2. **Batch-level augmentation** - After all stems are loaded (loudness scaling, mixup, MP3 compression on mixture)

The system provides:
- Global augmentations applied to all instruments
- Instrument-specific augmentations configured per stem type
- Mixup augmentation that combines multiple instances of the same instrument
- MP3 compression on the final mixture

For detailed documentation of all available augmentations and their parameters, see [Data Augmentation](#7.2).

Sources: [utils/dataset.py:252-289](), [utils/dataset.py:850-879]()

## Batch Assembly

The final step in dataset handling is assembling batches for training:

1. Audio stems are loaded (either randomly or aligned)
2. Augmentations are applied to individual stems
3. Optional loudness adjustments are applied to each stem
4. The mix is created by summing all stems
5. Optional MP3 compression can be applied to the mixture
6. The batch is returned as a tuple of (stems, mix)

Sources: [dataset.py:627-669]()

## Configuration

Dataset handling is highly configurable through the configuration file. Key configuration parameters include:

| Parameter | Description |
|-----------|-------------|
| `dataset_type` | Type of dataset structure (1-4) |
| `audio.chunk_size` | Size of audio chunks to load |
| `audio.min_mean_abs` | Threshold for skipping silent chunks |
| `training.batch_size` | Batch size for training |
| `training.instruments` | List of instruments to separate |
| `augmentations.enable` | Enable/disable augmentations |
| Various augmentation parameters | Control specific augmentation behaviors |

Sources: [dataset.py:74-113]()

This flexible configuration system allows researchers to experiment with different dataset structures, augmentation strategies, and training approaches without modifying the code.

---

