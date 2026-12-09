<!-- source: DeepWiki mcp.deepwiki.com · repo ZhangXInFD/SpeechTokenizer · page 4 Data Processing · fetched 2026-12-09 -->

# Data Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/hubert_rep_extract.py](scripts/hubert_rep_extract.py)
- [scripts/hubert_rep_extract.sh](scripts/hubert_rep_extract.sh)

</details>



This document covers the data processing pipeline for SpeechTokenizer, which prepares raw audio data for training by extracting semantic representations and organizing datasets. The primary focus is on preprocessing audio files to create the semantic teacher signals needed for the distillation-based training approach.

For information about the runtime data loading during training, see [Data Loading](#3.5). For details about the training configuration that controls data processing parameters, see [Configuration](#5).

## Overview

The SpeechTokenizer data processing pipeline converts raw audio files into structured training data by extracting semantic representations using a pre-trained HuBERT model. This preprocessing step is essential because SpeechTokenizer uses semantic distillation to learn meaningful speech tokenization.

The pipeline consists of three main stages:
1. **Semantic Extraction**: Extract HuBERT representations from raw audio files
2. **File Organization**: Save representations and create file mappings 
3. **Dataset Splitting**: Generate training and validation file lists

```mermaid
graph TB
    subgraph "Input Data"
        RAW["Raw Audio Files<br/>(.flac, .wav, etc.)"]
        CONFIG["Configuration File<br/>(spt_base_cfg.json)"]
    end
    
    subgraph "Extraction Process"
        SCRIPT["hubert_rep_extract.sh<br/>Orchestration Script"]
        EXTRACT["hubert_rep_extract.py<br/>Processing Logic"]
        HUBERT_MODEL["HubertModel<br/>(from transformers)"]
        FEATURE_EXT["Wav2Vec2FeatureExtractor<br/>(preprocessing)"]
    end
    
    subgraph "Output Data"
        REP_FILES["Semantic Representations<br/>(.hubert.npy files)"]
        TRAIN_LIST["train_files<br/>(audio_path + semantic_path)"]
        VALID_LIST["valid_files<br/>(audio_path + semantic_path)"]
    end
    
    RAW --> SCRIPT
    CONFIG --> SCRIPT
    SCRIPT --> EXTRACT
    EXTRACT --> HUBERT_MODEL
    EXTRACT --> FEATURE_EXT
    FEATURE_EXT --> REP_FILES
    HUBERT_MODEL --> REP_FILES
    REP_FILES --> TRAIN_LIST
    REP_FILES --> VALID_LIST
```

Sources: [README.md:114-121](), [scripts/hubert_rep_extract.py:1-69](), [scripts/hubert_rep_extract.sh:1-16]()

## Semantic Representation Extraction

The core of the data processing pipeline is extracting semantic representations using a pre-trained HuBERT model. This process transforms raw audio waveforms into dense feature vectors that capture semantic content.

### Extraction Process

The `hubert_rep_extract.py` script implements the extraction logic:

```mermaid
graph TB
    subgraph "Audio Processing"
        AUDIO_FILE["Audio File<br/>(input)"]
        LOAD["torchaudio.load()<br/>Load audio"]
        RESAMPLE["torchaudio.functional.resample()<br/>Match sample_rate"]
        PAD["torch.nn.functional.pad()<br/>Minimum segment_size"]
    end
    
    subgraph "Feature Extraction"
        FEATURE_EXT["feature_extractor()<br/>Wav2Vec2FeatureExtractor"]
        INPUT_VALUES["input_values<br/>(preprocessed audio)"]
    end
    
    subgraph "Model Inference"
        HUBERT["model(input_values)<br/>HubertModel.forward()"]
        HIDDEN_STATES["output.hidden_states<br/>(all layer outputs)"]
        TARGET_LAYER["target_layer selection<br/>('avg' or specific layer)"]
        REP["rep<br/>(final representation)"]
    end
    
    subgraph "Output"
        SAVE["np.save()<br/>Save as .hubert.npy"]
        FILE_LIST["Append to train/valid lists<br/>(audio_path + rep_path)"]
    end
    
    AUDIO_FILE --> LOAD
    LOAD --> RESAMPLE
    RESAMPLE --> PAD
    PAD --> FEATURE_EXT
    FEATURE_EXT --> INPUT_VALUES
    INPUT_VALUES --> HUBERT
    HUBERT --> HIDDEN_STATES
    HIDDEN_STATES --> TARGET_LAYER
    TARGET_LAYER --> REP
    REP --> SAVE
    REP --> FILE_LIST
```

Sources: [scripts/hubert_rep_extract.py:27-65]()

### Key Processing Steps

| Step | Implementation | Purpose |
|------|----------------|---------|
| **Audio Loading** | `torchaudio.load()` [scripts/hubert_rep_extract.py:44]() | Load audio file as tensor |
| **Sample Rate Conversion** | `torchaudio.functional.resample()` [scripts/hubert_rep_extract.py:45-46]() | Ensure consistent sample rate |
| **Padding** | `torch.nn.functional.pad()` [scripts/hubert_rep_extract.py:47-48]() | Meet minimum segment size requirements |
| **Feature Extraction** | `feature_extractor()` [scripts/hubert_rep_extract.py:49]() | Preprocess for HuBERT model |
| **Model Inference** | `model()` [scripts/hubert_rep_extract.py:50]() | Extract hidden representations |
| **Layer Selection** | `target_layer` logic [scripts/hubert_rep_extract.py:51-54]() | Choose specific layer or average |
| **File Saving** | `np.save()` [scripts/hubert_rep_extract.py:59]() | Save as NumPy array |

Sources: [scripts/hubert_rep_extract.py:44-59]()

### Layer Selection Strategy

The extraction supports two layer selection strategies controlled by the `semantic_model_layer` configuration parameter:

- **Average Representation** (`'avg'`): Averages hidden states across all HuBERT layers using `torch.mean(torch.stack(output.hidden_states), axis=0)` [scripts/hubert_rep_extract.py:52]()
- **Specific Layer**: Uses a specific layer index to extract `output.hidden_states[target_layer]` [scripts/hubert_rep_extract.py:54]()

Sources: [scripts/hubert_rep_extract.py:51-54]()

## File Organization and Dataset Splitting

The processing script automatically organizes output files and creates dataset splits for training and validation.

### File Structure

The script creates a parallel directory structure where each audio file has a corresponding semantic representation file:

```
Original:  /path/to/audio/speaker/file.flac
Generated: /path/to/representations/speaker/file.hubert.npy
```

The replacement logic is implemented as: `audio_file.replace(args.audio_dir, args.rep_dir).split('.')[0] + '.hubert.npy'` [scripts/hubert_rep_extract.py:55]()

### Dataset Splitting

The script automatically splits the dataset into training and validation sets:

| Parameter | Type | Description |
|-----------|------|-------------|
| `split_seed` | `int` | Random seed for reproducible splitting [scripts/hubert_rep_extract.py:39]() |
| `valid_set_size` | `float` or `int` | Validation set size (proportion if <1, absolute count if ≥1) [scripts/hubert_rep_extract.py:32-35]() |

The splitting logic:
1. Shuffle file list with `random.shuffle(file_list)` [scripts/hubert_rep_extract.py:40]()
2. First `valid_set_size` files go to validation set [scripts/hubert_rep_extract.py:60-62]()
3. Remaining files go to training set [scripts/hubert_rep_extract.py:63-65]()

Sources: [scripts/hubert_rep_extract.py:32-65]()

## Configuration Parameters

The data processing pipeline is controlled by several configuration parameters defined in the JSON config file:

| Parameter | Purpose | Example |
|-----------|---------|---------|
| `semantic_model_path` | HuBERT model identifier | `"microsoft/hubert-base-ls960"` |
| `semantic_model_layer` | Target layer for extraction | `"avg"` or layer index |
| `sample_rate` | Target audio sample rate | `16000` |
| `segment_size` | Minimum audio length | `16000` (1 second at 16kHz) |
| `train_files` | Training file list path | `"data/train_files.txt"` |
| `valid_files` | Validation file list path | `"data/valid_files.txt"` |

Sources: [scripts/hubert_rep_extract.py:26-38](), [README.md:115-116]()

## Script Usage

The data processing pipeline is executed using the provided shell script:

```bash
bash scripts/hubert_rep_extract.sh
```

The shell script [scripts/hubert_rep_extract.sh]() defines the following parameters:

| Variable | Default Value | Description |
|----------|---------------|-------------|
| `CONFIG` | `"config/spt_base_cfg.json"` | Configuration file path |
| `AUDIO_DIR` | LibriSpeech path | Root directory containing audio files |
| `REP_DIR` | Representation path | Output directory for semantic files |
| `EXTS` | `"flac"` | Audio file extensions to process |
| `SPLIT_SEED` | `0` | Random seed for dataset splitting |
| `VALID_SET_SIZE` | `1500` | Number of validation samples |

Sources: [scripts/hubert_rep_extract.sh:1-16](), [README.md:114-121]()

## Integration with Training System

The output of the data processing pipeline directly feeds into the training system through the file lists created:

- **Training Files**: `train_files` parameter in configuration points to the generated training file list
- **Validation Files**: `valid_files` parameter in configuration points to the generated validation file list
- **File Format**: Each line contains `<audio_file_path>\t<semantic_file_path>` [scripts/hubert_rep_extract.py:62](), [scripts/hubert_rep_extract.py:65]()

These file lists are consumed by the `audioDataset` class during training to load paired audio and semantic data. For details on how this data is loaded during training, see [Data Loading](#3.5).

Sources: [scripts/hubert_rep_extract.py:60-65](), [README.md:152-153]()

---

