<!-- source: DeepWiki mcp.deepwiki.com · repo modelscope/ClearerVoice-Studio · page 7 Data Management · fetched 2026-12-09 -->

# Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [train/target_speaker_extraction/dataloader/dataset_lip.py](train/target_speaker_extraction/dataloader/dataset_lip.py)
- [train/target_speaker_extraction/evaluate_only.sh](train/target_speaker_extraction/evaluate_only.sh)
- [train/target_speaker_extraction/train.sh](train/target_speaker_extraction/train.sh)
- [train/target_speaker_extraction_online/README.md](train/target_speaker_extraction_online/README.md)
- [train/target_speaker_extraction_online/config/config_LRS3_lip_SkiM-ar_2spk.yaml](train/target_speaker_extraction_online/config/config_LRS3_lip_SkiM-ar_2spk.yaml)
- [train/target_speaker_extraction_online/data/LRS3/mixture_data_list_2mix.csv](train/target_speaker_extraction_online/data/LRS3/mixture_data_list_2mix.csv)
- [train/target_speaker_extraction_online/dataloader/__pycache__/dataloader.cpython-38.pyc](train/target_speaker_extraction_online/dataloader/__pycache__/dataloader.cpython-38.pyc)
- [train/target_speaker_extraction_online/dataloader/__pycache__/dataset_lip.cpython-38.pyc](train/target_speaker_extraction_online/dataloader/__pycache__/dataset_lip.cpython-38.pyc)
- [train/target_speaker_extraction_online/dataloader/__pycache__/utils.cpython-38.pyc](train/target_speaker_extraction_online/dataloader/__pycache__/utils.cpython-38.pyc)
- [train/target_speaker_extraction_online/dataloader/dataloader.py](train/target_speaker_extraction_online/dataloader/dataloader.py)
- [train/target_speaker_extraction_online/dataloader/dataset_lip.py](train/target_speaker_extraction_online/dataloader/dataset_lip.py)
- [train/target_speaker_extraction_online/dataloader/utils.py](train/target_speaker_extraction_online/dataloader/utils.py)
- [train/target_speaker_extraction_online/evaluate_only.sh](train/target_speaker_extraction_online/evaluate_only.sh)
- [train/target_speaker_extraction_online/losses/__pycache__/loss_function.cpython-38.pyc](train/target_speaker_extraction_online/losses/__pycache__/loss_function.cpython-38.pyc)

</details>



This document covers the data management infrastructure in ClearerVoice-Studio, focusing on dataset loading, preprocessing, and the data pipeline architecture used across training and inference workflows. The data management system primarily handles multi-modal audio-visual datasets for target speaker extraction tasks.

For information about model training workflows, see [Training Platform](#4). For details about specific model architectures, see [Model Architectures](#6).

## Overview

The ClearerVoice-Studio data management system is designed around multi-modal speech processing tasks, with primary support for audio-visual target speaker extraction. The system handles:

- Audio data loading and preprocessing with configurable sample rates
- Visual data (lip/face video) extraction and normalization  
- Multi-speaker mixture generation for training
- Distributed data loading for multi-GPU training
- Flexible configuration management for dataset paths and parameters

## Dataset Architecture

The core data management is built around a modular dataset architecture that supports different modalities and training scenarios.

```mermaid
graph TB
    subgraph "Dataset Classes"
        DL["dataloader_wrapper()"]
        DSL["dataset_lip"]
        CC["custom_collate_fn()"]
    end
    
    subgraph "Data Loading Infrastructure"
        DS["DistributedSampler"]
        TDL["torch.utils.data.DataLoader"]
        DDL["get_dataloader_lip()"]
    end
    
    subgraph "Data Processing"
        AR["_audioread()"]
        VL["_load_raw_video()"]
        MIX["Audio Mixing Logic"]
        NORM["Normalization"]
    end
    
    subgraph "External Data Sources"
        CSV["mixture_data_list_2mix.csv"]
        AUDIO["Audio Files (.wav)"]
        VIDEO["Video Files (.mp4)"]
    end
    
    DL --> DSL
    DSL --> DDL
    DDL --> DS
    DDL --> TDL
    TDL --> CC
    
    DSL --> AR
    DSL --> VL
    DSL --> MIX
    DSL --> NORM
    
    CSV --> DSL
    AUDIO --> AR
    VIDEO --> VL
```

Sources: [train/target_speaker_extraction/dataloader/dataset_lip.py:39-223](), [train/target_speaker_extraction_online/dataloader/dataloader.py:3-8](), [train/target_speaker_extraction_online/dataloader/utils.py:9-54]()

### Core Dataset Components

The primary dataset implementation is the `dataset_lip` class, which handles audio-visual data for target speaker extraction:

| Component | File Location | Purpose |
|-----------|---------------|---------|
| `dataset_lip` | [train/target_speaker_extraction/dataloader/dataset_lip.py:39]() | Main dataset class for audio-visual data |
| `get_dataloader_lip()` | [train/target_speaker_extraction/dataloader/dataset_lip.py:13]() | Factory function for creating data loaders |
| `DistributedSampler` | [train/target_speaker_extraction_online/dataloader/utils.py:9]() | Custom sampler for distributed training |
| `dataloader_wrapper()` | [train/target_speaker_extraction_online/dataloader/dataloader.py:3]() | Router for different dataset types |

## Audio Data Processing

The audio data processing pipeline handles loading, resampling, and mixing of speech signals for training multi-speaker extraction models.

```mermaid
graph LR
    subgraph "Audio Loading Pipeline"
        WAV["Audio Files<br/>(.wav format)"]
        AR["_audioread()"]
        RS["librosa.resample()"]
        PAD["Zero Padding"]
        MIX["Multi-speaker<br/>Mixing"]
        NORM["Amplitude<br/>Normalization"]
        TENSOR["torch.tensor()"]
    end
    
    WAV --> AR
    AR --> RS
    RS --> PAD
    PAD --> MIX
    MIX --> NORM
    NORM --> TENSOR
    
    subgraph "Configuration"
        SR["audio_sr: 16000"]
        ML["max_length: 6s"]
        SNR["SNR ratios"]
    end
    
    SR --> RS
    ML --> PAD
    SNR --> MIX
```

Sources: [train/target_speaker_extraction/dataloader/dataset_lip.py:94-107](), [train/target_speaker_extraction/dataloader/dataset_lip.py:146-177]()

### Audio Processing Methods

The `dataset_lip` class implements several key methods for audio handling:

- **`_audioread()`** [train/target_speaker_extraction/dataloader/dataset_lip.py:94](): Loads audio files using `soundfile`, handles resampling with `librosa.resample()`, and applies zero-padding for length normalization
- **Audio mixing logic** [train/target_speaker_extraction/dataloader/dataset_lip.py:146-177](): Creates multi-speaker mixtures with configurable SNR ratios, supports 2-speaker and 3-speaker scenarios
- **Normalization** [train/target_speaker_extraction/dataloader/dataset_lip.py:195-205](): Applies amplitude normalization to prevent clipping

## Visual Data Processing

Visual data processing extracts and preprocesses video frames for lip-reading and face-based target speaker extraction.

```mermaid
graph LR
    subgraph "Visual Processing Pipeline"
        MP4["Video Files<br/>(.mp4 format)"]
        CAP["cv.VideoCapture()"]
        BGR["cv.COLOR_BGR2RGB"]
        RES["cv.resize()"]
        NORM["Normalization<br/>(mean=0.4161, std=0.1688)"]
        PAD["Frame Padding"]
        ARRAY["numpy.asarray()"]
    end
    
    MP4 --> CAP
    CAP --> BGR
    BGR --> RES
    RES --> NORM
    NORM --> PAD
    PAD --> ARRAY
    
    subgraph "Configuration"
        SIZE["image_size: 128"]
        FPS["ref_sr: 25"]
        LEN["max_length"]
    end
    
    SIZE --> RES
    FPS --> CAP
    LEN --> PAD
```

Sources: [train/target_speaker_extraction_online/dataloader/dataset_lip.py:68-94](), [train/target_speaker_extraction/dataloader/dataset_lip.py:68-91]()

### Visual Processing Implementation

The `_load_raw_video()` method handles video preprocessing:

- **Frame extraction**: Uses OpenCV's `VideoCapture` to read video frames sequentially
- **Color space conversion**: Converts from BGR to RGB color space [train/target_speaker_extraction_online/dataloader/dataset_lip.py:77]()
- **Resizing**: Resizes frames to configurable dimensions (typically 128x128) [train/target_speaker_extraction_online/dataloader/dataset_lip.py:78]()
- **Normalization**: Applies standard normalization with fixed mean (0.4161) and std (0.1688) values [train/target_speaker_extraction_online/dataloader/dataset_lip.py:89]()

## Data Loading and Batching

The data loading system supports both single-GPU and distributed multi-GPU training scenarios with custom batching logic.

```mermaid
graph TB
    subgraph "Data Loading Architecture"
        ARGS["Training Arguments"]
        WRAPPER["dataloader_wrapper()"]
        FACTORY["get_dataloader_lip()"]
        DATASET["dataset_lip instance"]
        SAMPLER["DistributedSampler"]
        LOADER["torch.utils.data.DataLoader"]
        COLLATE["custom_collate_fn()"]
    end
    
    subgraph "Batch Processing"
        MINIBATCH["Minibatch Creation"]
        SORT["Sort by Duration"]
        TRUNCATE["Truncate to Shortest"]
        RANDOM["Random Start Point"]
        MIX["Audio Mixing"]
        CONVERT["Tensor Conversion"]
    end
    
    ARGS --> WRAPPER
    WRAPPER --> FACTORY
    FACTORY --> DATASET
    FACTORY --> SAMPLER
    FACTORY --> LOADER
    LOADER --> COLLATE
    
    DATASET --> MINIBATCH
    MINIBATCH --> SORT
    SORT --> TRUNCATE
    TRUNCATE --> RANDOM
    RANDOM --> MIX
    MIX --> CONVERT
```

Sources: [train/target_speaker_extraction/dataloader/dataset_lip.py:13-30](), [train/target_speaker_extraction/dataloader/dataset_lip.py:32-37](), [train/target_speaker_extraction/dataloader/dataset_lip.py:58-64]()

### Batching Strategy

The dataset implements a sophisticated batching strategy:

1. **Minibatch creation** [train/target_speaker_extraction/dataloader/dataset_lip.py:58-64](): Groups samples by batch size and sorts by duration
2. **Length-based truncation** [train/target_speaker_extraction/dataloader/dataset_lip.py:113-118](): All samples in a batch are truncated to the shortest utterance length
3. **Random temporal crops** [train/target_speaker_extraction/dataloader/dataset_lip.py:181-195](): Applies random start points for data augmentation when samples exceed maximum length

## Distributed Data Handling

The system includes custom distributed sampling for multi-GPU training environments.

### DistributedSampler Implementation

The `DistributedSampler` class [train/target_speaker_extraction_online/dataloader/utils.py:9-54]() provides:

- **Deterministic shuffling**: Based on epoch and seed for reproducible training
- **Even data distribution**: Ensures equal data distribution across GPUs
- **Custom indexing logic**: Specialized indexing for the minibatch-based dataset structure [train/target_speaker_extraction_online/dataloader/utils.py:34-37]()

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `num_replicas` | Number of distributed processes | `dist.get_world_size()` |
| `rank` | Process rank | `dist.get_rank()` |
| `shuffle` | Enable deterministic shuffling | `True` |
| `seed` | Random seed for shuffling | `0` |

Sources: [train/target_speaker_extraction_online/dataloader/utils.py:10-26]()

## Configuration Management

Dataset configuration is managed through YAML files that specify paths, parameters, and processing options.

```mermaid
graph LR
    subgraph "Configuration Structure"
        YAML["config.yaml"]
        DATASET["Dataset Settings"]
        PATHS["Data Paths"]
        PROC["Processing Params"]
        LOADER["Dataloader Settings"]
    end
    
    subgraph "Dataset Configuration"
        SPEAKERS["speaker_no: 2/3"]
        CSV_PATH["mix_lst_path"]
        AUDIO_DIR["audio_direc"]
        VIS_DIR["reference_direc"]
    end
    
    subgraph "Processing Configuration"
        AUDIO_SR["audio_sr: 16000"]
        REF_SR["ref_sr: 25"]
        MAX_LEN["max_length: 6"]
        IMG_SIZE["image_size: 128"]
    end
    
    YAML --> DATASET
    YAML --> PATHS
    YAML --> PROC
    YAML --> LOADER
    
    DATASET --> SPEAKERS
    PATHS --> CSV_PATH
    PATHS --> AUDIO_DIR
    PATHS --> VIS_DIR
    
    PROC --> AUDIO_SR
    PROC --> REF_SR
    PROC --> MAX_LEN
    PROC --> IMG_SIZE
```

Sources: [train/target_speaker_extraction_online/config/config_LRS3_lip_SkiM-ar_2spk.yaml:7-20]()

### Key Configuration Parameters

| Category | Parameter | Purpose | Example Value |
|----------|-----------|---------|---------------|
| Dataset | `speaker_no` | Number of speakers in mixtures | `2` or `3` |
| Dataset | `mix_lst_path` | Path to mixture list CSV | `./data/LRS3/mixture_data_list_2mix.csv` |
| Paths | `audio_direc` | Directory containing audio files | `/path/to/audio_clean/` |
| Paths | `reference_direc` | Directory containing video files | `/path/to/orig/` |
| Audio | `audio_sr` | Audio sampling rate | `16000` |
| Visual | `ref_sr` | Visual frame rate | `25` |
| Processing | `max_length` | Maximum utterance length (seconds) | `6` |

## Data Formats and File Organization

The system expects a specific file organization structure for training data.

### File Structure

```
dataset_root/
├── audio_clean/
│   └── speaker_id/
│       └── session_id/
│           └── utterance_id.wav
├── orig/
│   └── speaker_id/
│       └── session_id/
│           └── utterance_id.mp4
└── mixture_data_list_2mix.csv
```

Sources: [train/target_speaker_extraction/dataloader/dataset_lip.py:125-129](), [train/target_speaker_extraction_online/data/LRS3/mixture_data_list_2mix.csv:1-10]()

### Mixture List Format

The CSV file format for mixture specifications [train/target_speaker_extraction_online/data/LRS3/mixture_data_list_2mix.csv]():

```
partition,partition,speaker1_id,session1_id,utterance1_id,snr1,speaker2_id,session2_id,utterance2_id,snr2,duration
test,test,GMynksvCcUI,00008,0,test,GSf6nijSSdA,00004,4.890266841201079,2.752
```

Each row specifies:
- Data partition (train/test/val)
- Speaker and utterance identifiers for each source
- SNR values for mixing
- Utterance duration for batching

Sources: [train/target_speaker_extraction_online/data/LRS3/mixture_data_list_2mix.csv:1-5]()

---

