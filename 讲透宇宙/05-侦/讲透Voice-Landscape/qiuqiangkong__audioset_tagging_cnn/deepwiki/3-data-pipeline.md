<!-- source: DeepWiki mcp.deepwiki.com · repo qiuqiangkong/audioset_tagging_cnn · page 3 Data Pipeline · fetched 2026-12-09 -->

# Data Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metadata/class_labels_indices.csv](metadata/class_labels_indices.csv)
- [pytorch/evaluate.py](pytorch/evaluate.py)
- [utils/dataset.py](utils/dataset.py)
- [utils/utilities.py](utils/utilities.py)

</details>



This document provides a comprehensive overview of the data preparation and loading pipeline that transforms raw AudioSet data into training-ready datasets. The pipeline handles the complete workflow from YouTube video download through HDF5 storage to efficient data loading during training and evaluation.

For detailed information about the specific preparation steps, see [Dataset Preparation Workflow](#3.1). For information about data loading strategies and sampling methods, see [Data Loading and Sampling](#3.2).

## Overview

The PANNs data pipeline implements a multi-stage process to efficiently handle the large-scale AudioSet dataset containing approximately 5,000 hours of audio across 527 sound classes. The pipeline converts raw YouTube videos into optimized HDF5 files suitable for high-performance training.

```mermaid
flowchart TD
    subgraph "Stage1[Raw Data Sources]"
        YT["YouTube Videos<br/>AudioSet URLs"]
        CSV["CSV Metadata<br/>class_labels_indices.csv<br/>527 classes"]
    end
    
    subgraph "Stage2[Data Preparation Scripts]"
        SPLIT["split_unbalanced_csv_to_partial_csvs()<br/>utils/dataset.py:17-49"]
        DOWNLOAD["download_wavs()<br/>utils/dataset.py:51-123"]
        PACK["pack_waveforms_to_hdf5()<br/>utils/dataset.py:125-191"]
    end
    
    subgraph "Stage3[Processed Storage]"
        WAV["WAV Files<br/>32kHz mono audio<br/>10-second clips"]
        HDF5["HDF5 Datasets<br/>waveform + target arrays"]
    end
    
    subgraph "Stage4[Data Loading]"
        DATASET["AudioSetDataset<br/>HDF5 loader"]
        SAMPLERS["Training Samplers<br/>Balanced/Alternate/Eval"]
    end
    
    YT --> DOWNLOAD
    CSV --> SPLIT
    SPLIT --> DOWNLOAD
    DOWNLOAD --> WAV
    WAV --> PACK
    CSV --> PACK
    PACK --> HDF5
    HDF5 --> DATASET
    DATASET --> SAMPLERS
```

Sources: [utils/dataset.py:17-191](), [metadata/class_labels_indices.csv:1-529]()

## Data Processing Stages

### Metadata Processing

The pipeline begins with AudioSet metadata stored in CSV format containing 527 sound classes defined by Google's AudioSet taxonomy. The `read_metadata()` function parses this structure into training targets.

```mermaid
flowchart LR
    subgraph "CSV_Processing[CSV Metadata Processing]"
        CSV_RAW["class_labels_indices.csv<br/>527 classes<br/>index,mid,display_name"]
        READ_META["read_metadata()<br/>utils/utilities.py:59-92"]
        META_DICT["meta_dict<br/>audio_name: (N,)<br/>target: (N, 527)"]
    end
    
    subgraph "ID_Mapping[ID Mapping System]"
        ID_TO_IX["id_to_ix<br/>config.py mapping"]
        CLASSES_NUM["classes_num = 527<br/>config.py"]
    end
    
    CSV_RAW --> READ_META
    ID_TO_IX --> READ_META
    CLASSES_NUM --> READ_META
    READ_META --> META_DICT
```

Sources: [utils/utilities.py:59-92](), [metadata/class_labels_indices.csv:1-529]()

### Audio Download and Conversion

The `download_wavs()` function handles YouTube video download and audio extraction using `youtube-dl` and `ffmpeg`. Audio is standardized to 32kHz mono format with 10-second clips.

| Parameter | Value | Purpose |
|-----------|-------|---------|
| Sample Rate | 32,000 Hz | Standard audio processing rate |
| Channels | 1 (mono) | Simplified audio representation |
| Duration | 10 seconds | AudioSet standard clip length |
| Format | WAV | Uncompressed audio format |

Sources: [utils/dataset.py:51-123]()

### HDF5 Packaging

The `pack_waveforms_to_hdf5()` function optimizes storage and loading performance by packaging multiple audio clips and their targets into single HDF5 files.

```mermaid
flowchart TD
    subgraph "HDF5_Structure[HDF5 File Structure]"
        HDF5_FILE["waveforms.hdf5"]
        AUDIO_NAME["audio_name<br/>shape: (N,)<br/>dtype: S20"]
        WAVEFORM["waveform<br/>shape: (N, clip_samples)<br/>dtype: int16"]
        TARGET["target<br/>shape: (N, 527)<br/>dtype: bool"]
        SAMPLE_RATE_ATTR["sample_rate<br/>attribute: 32000"]
    end
    
    subgraph "Processing[Audio Processing]"
        LOAD_AUDIO["librosa.core.load()<br/>sr=32000, mono=True"]
        PAD_TRUNC["pad_or_truncate()<br/>utils/utilities.py:104-109"]
        CONVERT["float32_to_int16()<br/>utils/utilities.py:95-98"]
    end
    
    LOAD_AUDIO --> PAD_TRUNC
    PAD_TRUNC --> CONVERT
    CONVERT --> WAVEFORM
    HDF5_FILE --> AUDIO_NAME
    HDF5_FILE --> WAVEFORM
    HDF5_FILE --> TARGET
    HDF5_FILE --> SAMPLE_RATE_ATTR
```

Sources: [utils/dataset.py:125-191](), [utils/utilities.py:95-109]()

## Core Components

### Dataset Utilities Module

The `utils/dataset.py` module provides the primary data preparation functions:

- **`split_unbalanced_csv_to_partial_csvs()`** [utils/dataset.py:17-49]() - Splits large CSV files into 50,000-entry chunks for manageable processing
- **`download_wavs()`** [utils/dataset.py:51-123]() - Downloads YouTube videos and extracts 10-second audio clips
- **`pack_waveforms_to_hdf5()`** [utils/dataset.py:125-191]() - Converts WAV files and metadata into optimized HDF5 format

### Utilities Module

The `utils/utilities.py` module provides supporting functions:

- **`read_metadata()`** [utils/utilities.py:59-92]() - Parses AudioSet CSV files into training targets
- **`pad_or_truncate()`** [utils/utilities.py:104-109]() - Standardizes audio length to `clip_samples`
- **`float32_to_int16()`** [utils/utilities.py:95-98]() - Converts audio to space-efficient integer format

Sources: [utils/dataset.py:1-224](), [utils/utilities.py:1-172]()

## Data Formats and Configuration

### Audio Configuration

The pipeline uses standardized audio parameters defined in the configuration:

```mermaid
graph TB
    subgraph "Audio_Config[Audio Configuration]"
        CLIP_SAMPLES["clip_samples<br/>config.py"]
        SAMPLE_RATE["sample_rate = 32000<br/>config.py"]
        CLASSES_NUM["classes_num = 527<br/>config.py"]
        ID_TO_IX["id_to_ix mapping<br/>config.py"]
    end
    
    subgraph "Data_Processing[Data Processing]"
        PAD_TRUNCATE["pad_or_truncate(x, clip_samples)<br/>utils/utilities.py:104"]
        LOAD_AUDIO["librosa.load(sr=sample_rate)<br/>utils/dataset.py:180"]
        BUILD_TARGETS["Target construction<br/>utils/utilities.py:87-89"]
    end
    
    CLIP_SAMPLES --> PAD_TRUNCATE
    SAMPLE_RATE --> LOAD_AUDIO
    CLASSES_NUM --> BUILD_TARGETS
    ID_TO_IX --> BUILD_TARGETS
```

Sources: [utils/dataset.py:136-139](), [utils/utilities.py:87-89]()

### HDF5 Storage Schema

The HDF5 files use a consistent schema optimized for training performance:

| Dataset | Shape | Data Type | Description |
|---------|-------|-----------|-------------|
| `audio_name` | `(N,)` | `S20` | Audio filename strings |
| `waveform` | `(N, clip_samples)` | `int16` | Audio waveform data |
| `target` | `(N, 527)` | `bool` | Multi-label classification targets |
| `sample_rate` | attribute | `int32` | Audio sample rate metadata |

Sources: [utils/dataset.py:169-172]()

## Error Handling and Logging

The pipeline implements comprehensive logging and error handling throughout the data preparation process:

- **Logging System**: Uses `create_logging()` [utils/utilities.py:34-56]() to generate timestamped logs for each processing stage
- **Missing File Handling**: Gracefully handles missing YouTube videos during download [utils/dataset.py:186-187]()
- **Mini-data Mode**: Supports reduced dataset processing for debugging via `mini_data` parameter [utils/dataset.py:76-77]()

Sources: [utils/utilities.py:34-56](), [utils/dataset.py:76-77](), [utils/dataset.py:186-187]()

---

