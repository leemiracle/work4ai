# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a comprehensive overview of the PANNs (Large-Scale Pretrained Audio Neural Networks) repository, which implements a complete system for audio pattern recognition using deep learning on the AudioSet dataset. The system enables audio tagging, sound event detection, and transfer learning for audio classification tasks.

For information about specific data preparation steps, see [Dataset Preparation Workflow](#3.1). For model training procedures, see [Training System](#5). For using pre-trained models, see [Inference System](#6).

## Purpose and Capabilities

PANNs is a research codebase that achieves state-of-the-art performance on large-scale audio classification by training convolutional neural networks directly on raw audio waveforms from the AudioSet dataset. The system provides:

- **Audio Tagging**: Classify audio recordings into 527 AudioSet categories with mAP up to 0.439
- **Sound Event Detection**: Frame-wise detection of audio events in continuous recordings  
- **Transfer Learning**: Fine-tune pre-trained models for custom audio classification tasks
- **Multiple Architectures**: CNN, ResNet, MobileNet variants optimized for audio processing

The system processes approximately 5000 hours of audio data with 527 sound classes, significantly outperforming the Google AudioSet baseline (0.317 mAP vs 0.439 mAP).

## System Architecture Overview

The PANNs system consists of four main subsystems working together to provide end-to-end audio pattern recognition capabilities:

### Core System Components

```mermaid
graph TB
    subgraph "Data Pipeline"
        download["scripts/1_download_dataset.sh<br/>YouTube audio retrieval"]
        pack["scripts/2_pack_waveforms_to_hdf5s.sh<br/>HDF5 storage optimization"]
        index["scripts/3_create_training_indexes.sh<br/>Training index generation"]
        train_script["scripts/4_train.sh<br/>Training orchestration"]
    end
    
    subgraph "Model Zoo"
        cnn14["Cnn14<br/>Main architecture<br/>mAP: 0.431"]
        resnet["ResNet22/38/54<br/>Deep residual networks"]
        mobile["MobileNetV1/V2<br/>Lightweight models"]
        wavegram["Wavegram-Logmel-CNN<br/>Best performance<br/>mAP: 0.439"]
        decision["DecisionLevelMax/Avg/Att<br/>SED-optimized models"]
    end
    
    subgraph "Training System"
        main_py["pytorch/main.py<br/>Training orchestrator"]
        config_py["config.py<br/>527 class taxonomy"]
        data_generator["Data generators<br/>Balanced/Alternate sampling"]
    end
    
    subgraph "Inference System"
        inference_py["pytorch/inference.py<br/>Audio tagging + SED"]
        finetune_py["pytorch/finetune_template.py<br/>Transfer learning"]
        pretrained["Pre-trained checkpoints<br/>Zenodo repository"]
    end
    
    download --> pack
    pack --> index
    index --> train_script
    train_script --> main_py
    
    config_py --> main_py
    data_generator --> main_py
    main_py --> cnn14
    main_py --> resnet
    main_py --> mobile
    main_py --> wavegram
    main_py --> decision
    
    cnn14 --> pretrained
    resnet --> pretrained
    mobile --> pretrained
    wavegram --> pretrained
    decision --> pretrained
    
    pretrained --> inference_py
    pretrained --> finetune_py
```

Sources: [README.md:1-247](), [scripts/1_download_dataset.sh](), [scripts/2_pack_waveforms_to_hdf5s.sh](), [scripts/3_create_training_indexes.sh](), [scripts/4_train.sh](), [pytorch/main.py](), [pytorch/inference.py](), [pytorch/finetune_template.py](), [config.py]()

### Data Flow Architecture

The system processes audio data through a carefully designed pipeline that optimizes for both training efficiency and model performance:

```mermaid
flowchart LR
    subgraph "Raw Data"
        youtube["YouTube Videos<br/>AudioSet URLs"]
        metadata["CSV Metadata<br/>class_labels_indices.csv"]
    end
    
    subgraph "Processed Storage"
        hdf5_wave["HDF5 Waveforms<br/>workspace/hdf5s/waveforms/"]
        hdf5_targets["HDF5 Targets<br/>workspace/hdf5s/targets/"]
        indexes["Training Indexes<br/>Sampling metadata"]
    end
    
    subgraph "Training Data Loading"
        AudioSetDataset["AudioSetDataset<br/>HDF5 data loader"]
        TrainSampler["TrainSampler<br/>Random sampling"]
        BalancedTrainSampler["BalancedTrainSampler<br/>Class-balanced sampling"]
        EvaluateSampler["EvaluateSampler<br/>Sequential evaluation"]
    end
    
    subgraph "Model Training"
        pytorch_main["pytorch/main.py train<br/>Training loop"]
        model_architectures["Model Architectures<br/>CNN14, ResNet, etc."]
        checkpoints["Saved Checkpoints<br/>.pth files"]
    end
    
    youtube --> hdf5_wave
    metadata --> hdf5_targets
    hdf5_wave --> indexes
    hdf5_targets --> indexes
    
    indexes --> AudioSetDataset
    AudioSetDataset --> TrainSampler
    AudioSetDataset --> BalancedTrainSampler
    AudioSetDataset --> EvaluateSampler
    
    TrainSampler --> pytorch_main
    BalancedTrainSampler --> pytorch_main
    EvaluateSampler --> pytorch_main
    
    pytorch_main --> model_architectures
    model_architectures --> checkpoints
```

Sources: [README.md:86-141](), [utils/data_generator.py](), [pytorch/main.py]()

## Key Performance Metrics

The PANNs system achieves state-of-the-art performance on AudioSet classification:

| Model Architecture | mAP Score | Use Case |
|-------------------|-----------|----------|
| Cnn14 | 0.431 | General audio tagging |
| Cnn14_16k | 0.438 | 16kHz optimized |
| Wavegram-Logmel-CNN | 0.439 | Best overall performance |
| Cnn14_DecisionLevelMax | 0.385 | Sound event detection |
| Google Baseline | 0.317 | Reference comparison |

The system processes the AudioSet dataset containing:
- **5000+ hours** of audio data
- **527 sound classes** from AudioSet taxonomy
- **~2M audio clips** across training and evaluation sets
- **1.1 TB** total storage for processed waveforms

Sources: [README.md:3](), [README.md:192-196]()

## Available Model Architectures

The repository provides a comprehensive model zoo with architectures optimized for different use cases:

### CNN Family
- `Cnn6`, `Cnn10`, `Cnn14`: Increasing depth CNN architectures
- `Cnn14_no_specaug`, `Cnn14_no_dropout`: Ablation variants
- `Cnn14_16k`, `Cnn14_8k`: Sample rate optimized versions

### ResNet Family  
- `ResNet22`, `ResNet38`, `ResNet54`: Deep residual networks
- `Res1dNet31`: 1D convolution variant for raw waveform processing

### Specialized Architectures
- `MobileNetV1`, `MobileNetV2`: Lightweight mobile-optimized models
- `LeeNet11`, `LeeNet24`: 1D CNN variants
- `Wavegram_Cnn14`, `Wavegram_Logmel_Cnn14`: Multi-representation models

### Decision-Level Models
- `DecisionLevelMax`: Optimized for sound event detection
- `DecisionLevelAvg`: Average pooling variant
- `DecisionLevelAtt`: Attention-based pooling

Sources: [pytorch/models.py](), [README.md:57-74]()

## Usage Patterns

The system supports three primary usage patterns:

1. **Inference with Pre-trained Models**: Use downloaded checkpoints for immediate audio tagging or sound event detection via `pytorch/inference.py`

2. **Training from Scratch**: Complete data pipeline from raw AudioSet through `scripts/1_download_dataset.sh` → `scripts/4_train.sh` → `pytorch/main.py`

3. **Transfer Learning**: Fine-tune pre-trained models for custom tasks using `pytorch/finetune_template.py` with `Transfer_Cnn14` architecture

The modular design allows users to leverage any combination of these patterns based on their specific requirements and computational resources.

Sources: [README.md:11-82](), [README.md:209-227]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE.MIT](LICENSE.MIT)
- [requirements.txt](requirements.txt)

</details>



This page provides installation instructions, basic setup procedures, and initial usage examples for the PANNs (Large-Scale Pretrained Audio Neural Networks) system. It covers the essential steps to get the repository running for both inference with pre-trained models and preparation for custom training workflows.

For comprehensive model architecture documentation, see [Model Architectures](#4). For detailed training procedures, see [Training System](#5). For advanced inference capabilities and fine-tuning, see [Inference System](#6).

## Prerequisites and Installation

The PANNs system requires Python with specific audio processing libraries and PyTorch for neural network operations. The system has been tested with the dependency versions specified in the requirements file.

### System Requirements

| Component | Requirement |
|-----------|-------------|
| Python | 3.6+ |
| Storage | 50GB+ for full AudioSet dataset |
| Memory | 8GB+ RAM recommended |
| GPU | CUDA-compatible GPU recommended for training |

### Dependency Installation

Install the required Python packages using the provided requirements specification:

```bash
pip install -r requirements.txt
```

The core dependencies include:

| Package | Version | Purpose |
|---------|---------|---------|
| `torch` | 1.0.1.post2 | Neural network framework |
| `torchlibrosa` | 0.0.4 | Audio preprocessing |
| `librosa` | 0.6.3 | Audio analysis |
| `soundfile` | 0.10.3.post1 | Audio I/O |
| `matplotlib` | 3.0.3 | Visualization |

**Sources:** [requirements.txt:1-5]()

## Setup Workflow

The system follows a structured setup process that prepares the environment, downloads necessary resources, and configures the data pipeline for either inference or training workflows.

### Setup Process Overview

```mermaid
flowchart TD
    START["Repository Clone"] --> DEPS["Install Dependencies<br/>pip install -r requirements.txt"]
    DEPS --> CHOICE{"Usage Goal?"}
    
    CHOICE --> INFERENCE["Inference Only"]
    CHOICE --> TRAINING["Training/Research"]
    
    INFERENCE --> PRETRAINED["Download Pre-trained Models<br/>inference.py handles this"]
    PRETRAINED --> INFER_READY["Ready for Audio Tagging"]
    
    TRAINING --> DATA_PREP["Data Preparation<br/>1_download → 2_pack → 3_index"]
    DATA_PREP --> TRAIN_READY["Ready for Training"]
    
    INFER_READY --> EXAMPLES["Run Example Scripts<br/>0_inference.sh"]
    TRAIN_READY --> TRAIN_EXAMPLES["Run Training Scripts<br/>4_train.sh"]
```

**Sources:** [requirements.txt:1-5]()

## Quick Start for Inference

For users who want to immediately use pre-trained models for audio classification, the inference system provides the fastest path to results.

### Basic Inference Workflow

```mermaid
flowchart LR
    AUDIO["Audio File<br/>.wav format"] --> SCRIPT["0_inference.sh<br/>Orchestration script"]
    SCRIPT --> INFERENCE["pytorch/inference.py<br/>Main inference engine"]
    
    INFERENCE --> MODELS["Pre-trained Models<br/>Cnn14, ResNet variants"]
    INFERENCE --> CONFIG["config.py<br/>527 AudioSet classes"]
    
    MODELS --> PREDICTIONS["Audio Tags<br/>+ Confidence scores"]
    CONFIG --> PREDICTIONS
    
    PREDICTIONS --> SED["Sound Event Detection<br/>Frame-wise predictions"]
    PREDICTIONS --> TAGS["Audio Tagging<br/>Clip-level predictions"]
```

### Running Your First Inference

1. **Prepare audio file**: Ensure your audio file is in WAV format
2. **Execute inference script**: Use the provided orchestration script
3. **Review results**: Examine both audio tagging and sound event detection outputs

The inference system automatically downloads required pre-trained models on first run and handles audio preprocessing internally.

**Sources:** [.gitignore:1-11]()

## File Structure for Getting Started

Understanding the key entry points and generated files helps navigate the system effectively:

| File Pattern | Purpose | Status |
|--------------|---------|---------|
| `*.sh` scripts | Orchestration commands | Version controlled |
| `pytorch/*.py` | Core implementation | Version controlled |
| `*.hdf5` | Processed datasets | Generated, ignored |
| `*.pth` | Model checkpoints | Generated, ignored |
| `*.wav` | Audio files | Generated, ignored |
| `_logs/` | Training logs | Generated, ignored |

### Key Entry Points

| Script | Purpose | Next Steps |
|--------|---------|------------|
| `0_inference.sh` | Quick inference demo | See [Quick Start Examples](#2.1) |
| `1_download_dataset.sh` | Data preparation start | See [Dataset Preparation Workflow](#3.1) |
| `4_train.sh` | Training pipeline | See [Training System](#5) |

**Sources:** [.gitignore:1-11]()

## License and Usage

The repository is distributed under the MIT License, allowing free use, modification, and distribution for both academic and commercial purposes. Users should retain the copyright notice in derivative works.

**Sources:** [LICENSE.MIT:1-22]()

## Next Steps

After completing the basic setup:

1. **For immediate usage**: Proceed to [Quick Start Examples](#2.1) for hands-on inference demonstrations
2. **For custom datasets**: Begin with [Dataset Preparation Workflow](#3.1) to prepare your own audio data
3. **For model training**: Review [Training System](#5) for comprehensive training configuration
4. **For model customization**: Explore [Model Architectures](#4) to understand available neural network options
5. **For performance analysis**: Reference [Evaluation and Analysis](#7) for metrics and visualization tools

The modular design allows users to engage with specific components based on their research or application requirements.

---

# Page: Quick Start Examples

# Quick Start Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [resources/R9_ZSCveAHg_7s.mp3](resources/R9_ZSCveAHg_7s.mp3)
- [resources/mAP_table.png](resources/mAP_table.png)
- [resources/sed_R9_ZSCveAHg_7s.png](resources/sed_R9_ZSCveAHg_7s.png)
- [scripts/0_inference.sh](scripts/0_inference.sh)
- [scripts/1_download_dataset.sh](scripts/1_download_dataset.sh)
- [scripts/2_pack_waveforms_to_hdf5s.sh](scripts/2_pack_waveforms_to_hdf5s.sh)
- [scripts/3_create_training_indexes.sh](scripts/3_create_training_indexes.sh)
- [scripts/4_train.sh](scripts/4_train.sh)

</details>



This page demonstrates how to perform basic audio inference using pre-trained PANNs models. It covers the essential commands and workflows for audio tagging and sound event detection without requiring dataset preparation or model training.

For comprehensive dataset preparation workflows, see [Dataset Preparation Workflow](#3.1). For training your own models, see [Training System](#5). For detailed inference options and fine-tuning, see [Inference System](#6).

## Overview

The quick start examples provide two main inference capabilities using pre-trained models that are automatically downloaded:

- **Audio Tagging**: Classify entire audio clips into AudioSet's 527 sound categories
- **Sound Event Detection**: Detect when sound events occur within audio clips over time

Both examples use the same sample audio file and demonstrate the core inference pipeline without requiring any data preparation.

```mermaid
flowchart TD
    subgraph "Quick Start Workflow"
        SCRIPT["0_inference.sh<br/>Main quick start script"]
        SAMPLE["R9_ZSCveAHg_7s.wav<br/>Sample audio file"]
        
        subgraph "Audio Tagging Pipeline"
            DL1["wget Cnn14_mAP=0.431.pth<br/>Download checkpoint"]
            INF1["pytorch/inference.py audio_tagging<br/>Run inference"]
            OUT1["Audio classification results<br/>527 class probabilities"]
        end
        
        subgraph "Sound Event Detection Pipeline" 
            DL2["wget Cnn14_DecisionLevelMax_mAP=0.385.pth<br/>Download SED checkpoint"]
            INF2["pytorch/inference.py sound_event_detection<br/>Run frame-wise inference"]
            OUT2["Temporal detection results<br/>Frame-wise predictions"]
        end
    end
    
    SCRIPT --> DL1
    SCRIPT --> DL2
    SAMPLE --> INF1
    SAMPLE --> INF2
    DL1 --> INF1
    DL2 --> INF2
    INF1 --> OUT1
    INF2 --> OUT2
```

**Sources:** [scripts/0_inference.sh:1-30]()

## Audio Tagging Example

Audio tagging classifies an entire audio clip into one or more of AudioSet's 527 categories. The example uses the `Cnn14` model architecture with a pre-trained checkpoint achieving 0.431 mAP.

### Command Structure

The audio tagging inference follows this pattern:

```bash
# Download pre-trained model
wget -O "Cnn14_mAP=0.431.pth" "https://zenodo.org/record/3987831/files/Cnn14_mAP%3D0.431.pth?download=1"

# Run inference
python3 pytorch/inference.py audio_tagging \
    --model_type="Cnn14" \
    --checkpoint_path="Cnn14_mAP=0.431.pth" \
    --audio_path="resources/R9_ZSCveAHg_7s.wav" \
    --cuda
```

### Key Parameters

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `model_type` | `Cnn14` | Specifies the CNN14 architecture |
| `checkpoint_path` | `Cnn14_mAP=0.431.pth` | Pre-trained model weights |
| `audio_path` | `resources/R9_ZSCveAHg_7s.wav` | Input audio file |
| `--cuda` | Flag | Enable GPU acceleration |

**Sources:** [scripts/0_inference.sh:4-15]()

## Sound Event Detection Example

Sound event detection provides temporal localization of sound events within audio clips. It uses the `Cnn14_DecisionLevelMax` model variant optimized for frame-wise predictions.

### Command Structure

```bash
# Download SED-optimized model  
wget -O "Cnn14_DecisionLevelMax_mAP=0.385.pth" "https://zenodo.org/record/3987831/files/Cnn14_DecisionLevelMax_mAP%3D0.385.pth?download=1"

# Run sound event detection
python3 pytorch/inference.py sound_event_detection \
    --model_type="Cnn14_DecisionLevelMax" \
    --checkpoint_path="Cnn14_DecisionLevelMax_mAP=0.385.pth" \
    --audio_path="resources/R9_ZSCveAHg_7s.wav" \
    --cuda
```

### Model Differences

| Aspect | Audio Tagging | Sound Event Detection |
|--------|---------------|---------------------|
| Model | `Cnn14` | `Cnn14_DecisionLevelMax` |
| Output | Single prediction per clip | Frame-wise predictions |
| mAP Score | 0.431 | 0.385 |
| Use Case | Clip classification | Temporal localization |

**Sources:** [scripts/0_inference.sh:18-29]()

## Code Entity Mapping

```mermaid
graph TB
    subgraph "Script Layer"
        SCRIPT["0_inference.sh"]
        SAMPLE_FILE["R9_ZSCveAHg_7s.wav"]
    end
    
    subgraph "Python Inference Engine"
        INF_PY["pytorch/inference.py"]
        AUDIO_TAG["audio_tagging function"]
        SED_FUNC["sound_event_detection function"]
    end
    
    subgraph "Model Checkpoints"
        CNN14_CKPT["Cnn14_mAP=0.431.pth"]
        SED_CKPT["Cnn14_DecisionLevelMax_mAP=0.385.pth"]
    end
    
    subgraph "Model Types"
        CNN14["model_type='Cnn14'"]
        CNN14_DLM["model_type='Cnn14_DecisionLevelMax'"]
    end
    
    SCRIPT --> INF_PY
    SCRIPT --> SAMPLE_FILE
    INF_PY --> AUDIO_TAG
    INF_PY --> SED_FUNC
    CNN14_CKPT --> CNN14
    SED_CKPT --> CNN14_DLM
    AUDIO_TAG --> CNN14
    SED_FUNC --> CNN14_DLM
```

**Sources:** [scripts/0_inference.sh:1-30]()

## Sample Audio File

The quick start examples use a 7-second audio sample located at `resources/R9_ZSCveAHg_7s.wav`. This file serves as the default input for both audio tagging and sound event detection demonstrations.

### File Properties

- **Format**: WAV audio
- **Duration**: 7 seconds (as indicated by filename)
- **Usage**: Common input for both inference modes
- **Location**: `resources/` directory

**Sources:** [scripts/0_inference.sh:14,28](), [resources/R9_ZSCveAHg_7s.mp3:1-416]()

## Execution Flow

```mermaid
sequenceDiagram
    participant User
    participant Script as "0_inference.sh"
    participant Wget as "wget"
    participant Python as "pytorch/inference.py"
    participant Model as "Pre-trained Model"
    
    User->>Script: Execute ./0_inference.sh
    
    Note over Script: Audio Tagging Phase
    Script->>Wget: Download Cnn14_mAP=0.431.pth
    Wget-->>Script: Model checkpoint ready
    Script->>Python: audio_tagging with Cnn14
    Python->>Model: Load checkpoint
    Model-->>Python: Model ready
    Python-->>Script: Classification results
    
    Note over Script: Sound Event Detection Phase  
    Script->>Wget: Download Cnn14_DecisionLevelMax_mAP=0.385.pth
    Wget-->>Script: SED checkpoint ready
    Script->>Python: sound_event_detection with Cnn14_DecisionLevelMax
    Python->>Model: Load SED checkpoint
    Model-->>Python: SED model ready
    Python-->>Script: Frame-wise detection results
    
    Script-->>User: Both inference results
```

**Sources:** [scripts/0_inference.sh:1-30]()

## Next Steps

After running the quick start examples:

1. **Explore Model Architectures**: See [Model Architectures](#4) for details on CNN14 and other available models
2. **Custom Audio Files**: Replace the sample audio path with your own audio files
3. **Understand Inference Options**: See [Inference System](#6) for advanced inference capabilities and fine-tuning
4. **Train Custom Models**: See [Training System](#5) to train models on your own data
5. **Data Pipeline**: See [Dataset Preparation Workflow](#3.1) for preparing AudioSet or custom datasets

**Sources:** [scripts/0_inference.sh:1-30]()

---

# Page: Data Pipeline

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

# Page: Dataset Preparation Workflow

# Dataset Preparation Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/0_inference.sh](scripts/0_inference.sh)
- [scripts/1_download_dataset.sh](scripts/1_download_dataset.sh)
- [scripts/2_pack_waveforms_to_hdf5s.sh](scripts/2_pack_waveforms_to_hdf5s.sh)
- [scripts/3_create_training_indexes.sh](scripts/3_create_training_indexes.sh)
- [scripts/4_train.sh](scripts/4_train.sh)

</details>



## Purpose and Scope

This document describes the complete four-stage dataset preparation workflow for AudioSet data in the PANNs system. The workflow transforms raw YouTube audio segments and metadata into training-ready HDF5 datasets optimized for large-scale audio neural network training.

The preparation process consists of four sequential stages executed via shell scripts: download, pack, index, and train. Each stage produces specific data artifacts required by subsequent stages. For information about data loading and sampling strategies used during training, see [Data Loading and Sampling](#3.2). For training system configuration, see [Training System](#5).

## Workflow Overview

The dataset preparation follows a linear pipeline where each stage depends on outputs from the previous stage:

```mermaid
flowchart TD
    subgraph "Stage 1: Download"
        SCRIPT1["1_download_dataset.sh"]
        META_CSV["AudioSet Metadata CSVs"]
        WAV_FILES["Downloaded WAV Files"]
        PARTIAL_CSV["Partial CSV Files (41 parts)"]
    end
    
    subgraph "Stage 2: Pack"
        SCRIPT2["2_pack_waveforms_to_hdf5s.sh"]
        HDF5_EVAL["eval.h5"]
        HDF5_BAL["balanced_train.h5"]
        HDF5_UNBAL["unbalanced_train_partXX.h5 (41 files)"]
    end
    
    subgraph "Stage 3: Index"
        SCRIPT3["3_create_training_indexes.sh"]
        IDX_EVAL["eval.h5 (indexes)"]
        IDX_BAL["balanced_train.h5 (indexes)"]
        IDX_UNBAL["unbalanced_train_partXX.h5 (indexes)"]
        IDX_FULL["full_train.h5 (combined indexes)"]
        BLACKLIST["Blacklist (optional)"]
    end
    
    subgraph "Stage 4: Train"
        SCRIPT4["4_train.sh"]
        TRAINING["Training Process"]
    end
    
    SCRIPT1 --> META_CSV
    SCRIPT1 --> WAV_FILES
    SCRIPT1 --> PARTIAL_CSV
    
    META_CSV --> SCRIPT2
    WAV_FILES --> SCRIPT2
    PARTIAL_CSV --> SCRIPT2
    
    SCRIPT2 --> HDF5_EVAL
    SCRIPT2 --> HDF5_BAL
    SCRIPT2 --> HDF5_UNBAL
    
    HDF5_EVAL --> SCRIPT3
    HDF5_BAL --> SCRIPT3
    HDF5_UNBAL --> SCRIPT3
    
    SCRIPT3 --> IDX_EVAL
    SCRIPT3 --> IDX_BAL
    SCRIPT3 --> IDX_UNBAL
    SCRIPT3 --> IDX_FULL
    SCRIPT3 --> BLACKLIST
    
    IDX_FULL --> SCRIPT4
    BLACKLIST --> SCRIPT4
    SCRIPT4 --> TRAINING
```

Sources: [scripts/1_download_dataset.sh:1-46](), [scripts/2_pack_waveforms_to_hdf5s.sh:1-26](), [scripts/3_create_training_indexes.sh:1-29](), [scripts/4_train.sh:1-27]()

## Stage 1: Dataset Download

### Metadata Download

The download stage begins by retrieving AudioSet metadata and class taxonomy information:

| File | Purpose | Source URL |
|------|---------|------------|
| `eval_segments.csv` | Evaluation set segment metadata | `http://storage.googleapis.com/us_audioset/youtube_corpus/v1/csv/eval_segments.csv` |
| `balanced_train_segments.csv` | Balanced training set metadata | `http://storage.googleapis.com/us_audioset/youtube_corpus/v1/csv/balanced_train_segments.csv` |
| `unbalanced_train_segments.csv` | Unbalanced training set metadata (2M+ segments) | `http://storage.googleapis.com/us_audioset/youtube_corpus/v1/csv/unbalanced_train_segments.csv` |
| `class_labels_indices.csv` | AudioSet 527-class taxonomy | `http://storage.googleapis.com/us_audioset/youtube_corpus/v1/csv/class_labels_indices.csv` |
| `qa_true_counts.csv` | Quality assurance counts | `http://storage.googleapis.com/us_audioset/youtube_corpus/v1/qa/qa_true_counts.csv` |

### CSV File Partitioning

Due to the large size of `unbalanced_train_segments.csv` (over 2 million segments), the script splits it into 41 manageable partial files using the `split_unbalanced_csv_to_partial_csvs` function:

```mermaid
flowchart LR
    LARGE_CSV["unbalanced_train_segments.csv<br/>(2,041,789 segments)"]
    SPLIT_FUNC["utils/dataset.py<br/>split_unbalanced_csv_to_partial_csvs"]
    PARTIAL_DIR["unbalanced_partial_csvs/"]
    
    subgraph "41 Partial Files"
        PART00["unbalanced_train_segments_part00.csv"]
        PART01["unbalanced_train_segments_part01.csv"]
        DOTS["..."]
        PART40["unbalanced_train_segments_part40.csv"]
    end
    
    LARGE_CSV --> SPLIT_FUNC
    SPLIT_FUNC --> PARTIAL_DIR
    PARTIAL_DIR --> PART00
    PARTIAL_DIR --> PART01
    PARTIAL_DIR --> DOTS
    PARTIAL_DIR --> PART40
```

### Audio File Download

The script downloads WAV files for each segment using the `download_wavs` function from `utils/dataset.py`. The downloads are organized into separate directories:

- **Evaluation**: `$DATASET_DIR/audios/eval_segments`
- **Balanced Training**: `$DATASET_DIR/audios/balanced_train_segments` 
- **Unbalanced Training**: `$DATASET_DIR/audios/unbalanced_train_segments/unbalanced_train_segments_partXX`

The unbalanced download loop processes all 41 partial CSV files sequentially, though users can parallelize by running commands in separate terminals.

Sources: [scripts/1_download_dataset.sh:4-18](), [scripts/1_download_dataset.sh:20-26](), [scripts/1_download_dataset.sh:28-46]()

## Stage 2: Waveform Packing

The packing stage converts downloaded WAV files into optimized HDF5 format using the `pack_waveforms_to_hdf5` function. This transformation provides several benefits:

- **Performance**: Faster I/O during training through reduced file system overhead
- **Compression**: Efficient storage of audio data
- **Consistency**: Standardized sample rate (32 kHz) and format (mono)

### HDF5 File Structure

```mermaid
flowchart TD
    subgraph "Input: WAV Files"
        WAV_EVAL["eval_segments/*.wav"]
        WAV_BAL["balanced_train_segments/*.wav"]
        WAV_UNBAL["unbalanced_train_segments_partXX/*.wav"]
    end
    
    subgraph "Processing"
        PACK_FUNC["utils/dataset.py<br/>pack_waveforms_to_hdf5"]
    end
    
    subgraph "Output: HDF5 Files"
        HDF5_EVAL_OUT["hdf5s/waveforms/eval.h5"]
        HDF5_BAL_OUT["hdf5s/waveforms/balanced_train.h5"]
        HDF5_UNBAL_OUT["hdf5s/waveforms/unbalanced_train/<br/>unbalanced_train_partXX.h5 (41 files)"]
    end
    
    WAV_EVAL --> PACK_FUNC
    WAV_BAL --> PACK_FUNC
    WAV_UNBAL --> PACK_FUNC
    
    PACK_FUNC --> HDF5_EVAL_OUT
    PACK_FUNC --> HDF5_BAL_OUT
    PACK_FUNC --> HDF5_UNBAL_OUT
```

The script maintains the 41-file partitioning structure for unbalanced data to enable parallel processing and manageable memory usage during training.

Sources: [scripts/2_pack_waveforms_to_hdf5s.sh:5-9](), [scripts/2_pack_waveforms_to_hdf5s.sh:11-15](), [scripts/2_pack_waveforms_to_hdf5s.sh:17-26]()

## Stage 3: Training Index Creation

The indexing stage creates efficient lookup tables for training data access using the `create_indexes` function from `utils/create_indexes.py`. These index files enable fast random sampling during training without loading entire HDF5 waveform files.

### Index Generation Process

```mermaid
flowchart TD
    subgraph "Waveform HDF5s"
        WAVE_EVAL["waveforms/eval.h5"]
        WAVE_BAL["waveforms/balanced_train.h5"]
        WAVE_UNBAL["waveforms/unbalanced_train/<br/>unbalanced_train_partXX.h5"]
    end
    
    subgraph "Index Creation"
        CREATE_FUNC["utils/create_indexes.py<br/>create_indexes"]
        COMBINE_FUNC["utils/create_indexes.py<br/>combine_full_indexes"]
    end
    
    subgraph "Index HDF5s"
        IDX_EVAL_OUT["indexes/eval.h5"]
        IDX_BAL_OUT["indexes/balanced_train.h5"]
        IDX_UNBAL_OUT["indexes/unbalanced_train/<br/>unbalanced_train_partXX.h5"]
        IDX_FULL_OUT["indexes/full_train.h5"]
    end
    
    subgraph "Optional Components"
        BLACKLIST_FUNC["utils/create_black_list.py<br/>dcase2017task4"]
        BLACKLIST_OUT["Blacklist for DCASE 2017 Task 4"]
    end
    
    WAVE_EVAL --> CREATE_FUNC
    WAVE_BAL --> CREATE_FUNC
    WAVE_UNBAL --> CREATE_FUNC
    
    CREATE_FUNC --> IDX_EVAL_OUT
    CREATE_FUNC --> IDX_BAL_OUT
    CREATE_FUNC --> IDX_UNBAL_OUT
    
    IDX_BAL_OUT --> COMBINE_FUNC
    IDX_UNBAL_OUT --> COMBINE_FUNC
    COMBINE_FUNC --> IDX_FULL_OUT
    
    CREATE_FUNC --> BLACKLIST_FUNC
    BLACKLIST_FUNC --> BLACKLIST_OUT
```

### Full Training Index Combination

The script combines balanced and unbalanced training indexes into a single `full_train.h5` file using the `combine_full_indexes` function. This unified index enables training on the complete AudioSet dataset (~2.1M segments) while maintaining efficient data access patterns.

### Optional Blacklist Generation

The workflow includes optional blacklist creation for DCASE 2017 Task 4 compliance, which excludes specific audio segments from training to prevent evaluation set contamination.

Sources: [scripts/3_create_training_indexes.sh:4-7](), [scripts/3_create_training_indexes.sh:9-12](), [scripts/3_create_training_indexes.sh:14-20](), [scripts/3_create_training_indexes.sh:22-25](), [scripts/3_create_training_indexes.sh:27-29]()

## Stage 4: Training Initiation

The final stage launches the training process using the prepared datasets. The training script `4_train.sh` configures the system and invokes `pytorch/main.py` with specific parameters:

### Training Configuration

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `--data_type` | `'full_train'` | Use combined balanced + unbalanced data |
| `--window_size` | `1024` | STFT window size for spectrograms |
| `--hop_size` | `320` | STFT hop size |
| `--mel_bins` | `64` | Number of mel frequency bins |
| `--model_type` | `'Cnn14'` | Neural network architecture |
| `--loss_type` | `'clip_bce'` | Binary cross-entropy loss with clipping |
| `--balanced` | `'balanced'` | Use balanced sampling strategy |
| `--augmentation` | `'mixup'` | Enable mixup data augmentation |

### Post-Training Analysis

The script includes automatic statistics plotting via `utils/plot_statistics.py` to visualize training progress and model performance metrics.

Sources: [scripts/4_train.sh:4-20](), [scripts/4_train.sh:22-26]()

## Directory Structure

The complete workflow produces the following directory structure:

```
datasets/audioset201906/
├── metadata/
│   ├── eval_segments.csv
│   ├── balanced_train_segments.csv
│   ├── unbalanced_train_segments.csv
│   ├── class_labels_indices.csv
│   ├── qa_true_counts.csv
│   └── unbalanced_partial_csvs/
│       ├── unbalanced_train_segments_part00.csv
│       └── ... (41 files total)
└── audios/
    ├── eval_segments/
    ├── balanced_train_segments/
    └── unbalanced_train_segments/
        ├── unbalanced_train_segments_part00/
        └── ... (41 directories total)

workspaces/audioset_tagging/
└── hdf5s/
    ├── waveforms/
    │   ├── eval.h5
    │   ├── balanced_train.h5
    │   └── unbalanced_train/
    │       ├── unbalanced_train_part00.h5
    │       └── ... (41 files total)
    └── indexes/
        ├── eval.h5
        ├── balanced_train.h5
        ├── full_train.h5
        └── unbalanced_train/
            ├── unbalanced_train_part00.h5
            └── ... (41 files total)
```

Sources: [scripts/1_download_dataset.sh:2](), [scripts/2_pack_waveforms_to_hdf5s.sh:2-3](), [scripts/3_create_training_indexes.sh:2]()

---

# Page: Data Loading and Sampling

# Data Loading and Sampling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [utils/data_generator.py](utils/data_generator.py)

</details>



## Purpose and Scope

This document covers the data generation system that transforms prepared HDF5 datasets into training and evaluation batches. The system provides multiple sampling strategies to handle the class imbalance inherent in AudioSet data and supports efficient loading of audio waveforms and targets during model training.

For information about the initial data preparation workflow (download, pack, index), see [Dataset Preparation Workflow](#3.1). For training system configuration and execution, see [Training System](#5).

## System Architecture

The data loading system operates between the prepared HDF5 data files and the PyTorch training loop, implementing various sampling strategies to handle AudioSet's multi-label, imbalanced dataset characteristics.

```mermaid
flowchart TD
    subgraph "Input Data"
        HDF5_WAVE["hdf5_waveforms/*.h5<br/>Audio samples + targets"]
        HDF5_IDX["hdf5_indexes/*.h5<br/>Training metadata"]
        BLACKLIST["blacklist/*.csv<br/>Excluded samples"]
    end
    
    subgraph "Core Loading Components"
        DATASET["AudioSetDataset<br/>Individual sample loader"]
        BASE["Base<br/>Common sampler functionality"]
    end
    
    subgraph "Sampling Strategies"
        TRAIN["TrainSampler<br/>Random sampling"]
        BALANCED["BalancedTrainSampler<br/>Class-balanced sampling"]
        ALTERNATE["AlternateTrainSampler<br/>Mixed strategy"]
        EVALUATE["EvaluateSampler<br/>Sequential evaluation"]
    end
    
    subgraph "Batch Processing"
        COLLATE["collate_fn<br/>Batch formation"]
        BATCHES["Training Batches<br/>Ready for models"]
    end
    
    HDF5_WAVE --> DATASET
    HDF5_IDX --> BASE
    BLACKLIST --> BASE
    BASE --> TRAIN
    BASE --> BALANCED
    BASE --> ALTERNATE
    HDF5_IDX --> EVALUATE
    
    DATASET --> COLLATE
    TRAIN --> COLLATE
    BALANCED --> COLLATE
    ALTERNATE --> COLLATE
    EVALUATE --> COLLATE
    COLLATE --> BATCHES
    
    style DATASET fill:#e8f5e8
    style BATCHES fill:#e3f2fd
```

Sources: [utils/data_generator.py:1-422]()

## AudioSetDataset: Individual Sample Loading

The `AudioSetDataset` class handles loading individual audio samples from HDF5 files and provides resampling capabilities for different model requirements.

### Core Functionality

| Function | Purpose | Input | Output |
|----------|---------|-------|---------|
| `__getitem__` | Load single audio sample | HDF5 path + index | Audio waveform + target |
| `resample` | Convert sample rate | Waveform array | Resampled waveform |

The dataset supports three sample rates through simple downsampling:
- 32 kHz (original): No modification
- 16 kHz: Every 2nd sample (`waveform[0::2]`)
- 8 kHz: Every 4th sample (`waveform[0::4]`)

```mermaid
flowchart LR
    subgraph "Sample Loading Process"
        META["meta = {<br/>'hdf5_path': str,<br/>'index_in_hdf5': int}"]
        HDF5_READ["h5py.File.read()<br/>Extract audio_name, waveform, target"]
        CONVERT["int16_to_float32()<br/>Audio format conversion"]
        RESAMPLE["resample()<br/>Sample rate adjustment"]
        OUTPUT["data_dict = {<br/>'audio_name': str,<br/>'waveform': array,<br/>'target': array}"]
    end
    
    META --> HDF5_READ
    HDF5_READ --> CONVERT
    CONVERT --> RESAMPLE
    RESAMPLE --> OUTPUT
```

Sources: [utils/data_generator.py:21-73]()

## Sampling Strategies

The system implements four distinct sampling strategies to handle different training scenarios and dataset characteristics.

### Base Sampler Infrastructure

The `Base` class provides common functionality for all samplers including blacklist filtering and metadata loading.

```mermaid
flowchart TD
    subgraph "Base Class Initialization"
        PARAMS["Parameters:<br/>indexes_hdf5_path<br/>batch_size<br/>black_list_csv<br/>random_seed"]
        BLACKLIST_LOAD["read_black_list()<br/>Load excluded samples"]
        HDF5_LOAD["Load from indexes HDF5:<br/>audio_names, hdf5_paths<br/>indexes_in_hdf5, targets"]
        STATE["Initialize:<br/>audios_num, classes_num<br/>random_state"]
    end
    
    PARAMS --> BLACKLIST_LOAD
    PARAMS --> HDF5_LOAD
    BLACKLIST_LOAD --> STATE
    HDF5_LOAD --> STATE
```

Sources: [utils/data_generator.py:75-108]()

### TrainSampler: Random Sampling

`TrainSampler` implements straightforward random sampling with automatic reshuffling when an epoch completes.

**Key Features:**
- Maintains shuffled index array
- Automatic epoch detection and reshuffling
- Blacklist filtering during batch generation
- State persistence for training resumption

**Algorithm:**
1. Initialize with shuffled indexes
2. Sample sequentially from shuffled array
3. Skip blacklisted samples
4. Reshuffle and reset pointer when epoch ends

Sources: [utils/data_generator.py:110-173]()

### BalancedTrainSampler: Class-Balanced Sampling

`BalancedTrainSampler` ensures equal representation across sound classes by maintaining separate sample queues for each class.

```mermaid
flowchart TD
    subgraph "Balanced Sampling Architecture"
        INIT["Initialize per-class indexes:<br/>indexes_per_class[527]"]
        QUEUE["Class selection queue:<br/>Shuffled class IDs"]
        POINTERS["Class pointers:<br/>pointers_of_classes[527]"]
        SAMPLE["Sample from selected class<br/>Advance class pointer"]
        RESHUFFLE["Reset pointer + reshuffle<br/>when class epoch ends"]
    end
    
    INIT --> QUEUE
    QUEUE --> POINTERS
    POINTERS --> SAMPLE
    SAMPLE --> RESHUFFLE
    RESHUFFLE --> SAMPLE
```

**Implementation Details:**
- Maintains `indexes_per_class` arrays for 527 AudioSet classes
- Uses expandable queue system for class selection
- Independent epoch tracking per class via `pointers_of_classes`
- Automatic reshuffling when individual class epochs complete

Sources: [utils/data_generator.py:175-264]()

### AlternateTrainSampler: Mixed Strategy

`AlternateTrainSampler` combines random and balanced sampling by alternating between `TrainSampler` and `BalancedTrainSampler` on consecutive batches.

**Alternation Pattern:**
- Even batch numbers: Use `TrainSampler` (random sampling)
- Odd batch numbers: Use `BalancedTrainSampler` (class-balanced)
- Maintains independent state for both internal samplers

Sources: [utils/data_generator.py:266-358]()

### EvaluateSampler: Sequential Evaluation

`EvaluateSampler` provides deterministic, sequential sampling for consistent evaluation results.

**Characteristics:**
- No shuffling or randomization
- Sequential batch creation from start to end
- No blacklist filtering (evaluates all data)
- Includes target labels in batch metadata for evaluation

Sources: [utils/data_generator.py:360-405]()

## Batch Collation and Integration

### Collation Function

The `collate_fn` function transforms lists of individual sample dictionaries into batched numpy arrays suitable for model input.

```mermaid
flowchart LR
    subgraph "Batch Collation Process"
        INPUT["List of data_dict:<br/>[{'audio_name': str, 'waveform': array, 'target': array}, ...]"]
        STACK["np.array() stacking:<br/>Combine same keys across samples"]
        OUTPUT["Batched dict:<br/>{'audio_name': (batch_size,), 'waveform': (batch_size, samples), 'target': (batch_size, classes)}"]
    end
    
    INPUT --> STACK
    STACK --> OUTPUT
```

**Input:** List of individual sample dictionaries
**Output:** Dictionary with batched numpy arrays for each key

Sources: [utils/data_generator.py:407-422]()

## Sampling Strategy Comparison

| Sampler | Use Case | Characteristics | State Management |
|---------|----------|-----------------|------------------|
| `TrainSampler` | Standard training | Random sampling, epoch-based reshuffling | Index array + pointer |
| `BalancedTrainSampler` | Class imbalance handling | Equal class representation | Per-class indexes + pointers |
| `AlternateTrainSampler` | Best of both worlds | Mixed random/balanced strategy | Dual sampler states |
| `EvaluateSampler` | Model evaluation | Sequential, deterministic order | Simple pointer tracking |

## Integration with Training Pipeline

The data loading system integrates with the PyTorch training loop through the following flow:

1. **Initialization:** Samplers load metadata from HDF5 index files
2. **Batch Generation:** Samplers yield batch metadata (HDF5 paths + indexes)
3. **Sample Loading:** `AudioSetDataset` loads actual audio data using metadata
4. **Collation:** `collate_fn` combines samples into training batches
5. **Model Input:** Batched arrays fed to neural network models

The system supports training resumption through sampler state persistence via `state_dict()` and `load_state_dict()` methods.

Sources: [utils/data_generator.py:1-422]()

---

# Page: Model Architectures

# Model Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pytorch/models.py](pytorch/models.py)

</details>



This document provides a comprehensive overview of the neural network architectures available in the PANNs repository. These models are designed for large-scale audio pattern recognition tasks, particularly multi-label audio classification on the AudioSet dataset with 527 sound classes.

For information about training these models, see [Training System](#5). For details about using pre-trained models for inference, see [Inference System](#6).

## Architecture Overview

The repository provides a diverse collection of neural network architectures optimized for audio classification. All models share a common design pattern: they process raw audio waveforms, extract acoustic features, and output multi-label predictions for 527 AudioSet classes.

```mermaid
graph TD
    subgraph "Input Processing"
        A["Raw Audio Waveform<br/>(batch_size, data_length)"]
        B["Spectrogram Extractor<br/>torchlibrosa.stft.Spectrogram"]
        C["LogMel Extractor<br/>torchlibrosa.stft.LogmelFilterBank"]
        D["SpecAugmentation<br/>torchlibrosa.augmentation"]
    end
    
    subgraph "Feature Processing Paths"
        E["2D CNN Path<br/>Log-mel spectrograms"]
        F["1D CNN Path<br/>Raw waveforms"]
        G["Hybrid Path<br/>Wavegram + Log-mel"]
    end
    
    subgraph "Architecture Families"
        H["CNN Family<br/>Cnn6, Cnn10, Cnn14"]
        I["ResNet Family<br/>ResNet22, ResNet38, ResNet54"]
        J["Mobile Family<br/>MobileNetV1, MobileNetV2"]
        K["1D CNN Family<br/>LeeNet, DaiNet, Res1dNet"]
        L["Wavegram Family<br/>Wavegram_Cnn14"]
    end
    
    subgraph "Output Processing"
        M["Global Pooling<br/>Max + Average"]
        N["Fully Connected Layers<br/>fc1, fc_audioset"]
        O["Multi-label Output<br/>(batch_size, 527)"]
    end
    
    A --> B
    B --> C
    C --> D
    
    D --> E
    A --> F
    A --> G
    
    E --> H
    E --> I
    E --> J
    F --> K
    G --> L
    
    H --> M
    I --> M
    J --> M
    K --> M
    L --> M
    
    M --> N
    N --> O
```

**Sources:** [pytorch/models.py:1-3317]()

## Building Blocks

### Core Convolutional Blocks

The architecture implementations are built using standardized building blocks that ensure consistent initialization and activation patterns.

```mermaid
graph TD
    subgraph "ConvBlock Components"
        A["conv1<br/>nn.Conv2d(3x3)"]
        B["conv2<br/>nn.Conv2d(3x3)"]
        C["bn1<br/>nn.BatchNorm2d"]
        D["bn2<br/>nn.BatchNorm2d"]
        E["ReLU Activation"]
        F["Pooling Layer<br/>avg/max/avg+max"]
    end
    
    subgraph "Specialized Blocks"
        G["ConvBlock5x5<br/>5x5 convolutions"]
        H["AttBlock<br/>Attention mechanism"]
        I["InvertedResidual<br/>MobileNet block"]
    end
    
    subgraph "ResNet Blocks"
        J["_ResnetBasicBlock<br/>Residual connections"]
        K["_ResnetBottleneck<br/>1x1-3x3-1x1 pattern"]
    end
    
    A --> C
    C --> E
    E --> B
    B --> D
    D --> E
    E --> F
```

| Block Type | Key Features | Usage |
|------------|-------------|-------|
| `ConvBlock` | Two 3x3 convolutions, BatchNorm, flexible pooling | CNN family backbones |
| `ConvBlock5x5` | Single 5x5 convolution | Cnn6 architecture |
| `AttBlock` | Attention-based aggregation | Decision-level models |
| `_ResnetBasicBlock` | Skip connections, dropout | ResNet family |
| `_ResnetBottleneck` | Bottleneck design, 4x expansion | Deeper ResNets |

**Sources:** [pytorch/models.py:25-137]()

## CNN Architecture Family

### Core CNN Models

The CNN family represents the primary architecture line, with `Cnn14` being the flagship model achieving state-of-the-art performance.

```mermaid
graph TD
    subgraph "CNN Architecture Progression"
        A["Cnn6<br/>4 ConvBlock5x5 layers<br/>512-dim embedding"]
        B["Cnn10<br/>4 ConvBlock layers<br/>512-dim embedding"]
        C["Cnn14<br/>6 ConvBlock layers<br/>2048-dim embedding<br/>Main architecture"]
    end
    
    subgraph "Cnn14 Variants"
        D["Cnn14_no_specaug<br/>Disable SpecAugmentation"]
        E["Cnn14_no_dropout<br/>Disable dropout layers"]
        F["Cnn14_emb512<br/>512-dim embedding"]
        G["Cnn14_emb128<br/>128-dim embedding"]
        H["Cnn14_emb32<br/>32-dim embedding"]
    end
    
    subgraph "Sample Rate Variants"
        I["Cnn14_16k<br/>16kHz audio<br/>512 window, 160 hop<br/>64 mel bins"]
        J["Cnn14_8k<br/>8kHz audio<br/>256 window, 80 hop<br/>64 mel bins"]
    end
    
    subgraph "Feature Variants"
        K["Cnn14_mel32<br/>32 mel bins"]
        L["Cnn14_mel128<br/>128 mel bins"]
        M["Cnn14_mixup_time_domain<br/>Time-domain mixup"]
    end
    
    A --> B
    B --> C
    C --> D
    C --> E
    C --> F
    C --> G
    C --> H
    C --> I
    C --> J
    C --> K
    C --> L
    C --> M
```

### Cnn14 Architecture Details

The `Cnn14` model follows a systematic design with progressively increasing channel dimensions and spatial downsampling:

| Layer | Input Channels | Output Channels | Pool Size | Output Shape |
|-------|---------------|-----------------|-----------|--------------|
| `conv_block1` | 1 | 64 | (2,2) | (batch, 64, T/2, 32) |
| `conv_block2` | 64 | 128 | (2,2) | (batch, 128, T/4, 16) |
| `conv_block3` | 128 | 256 | (2,2) | (batch, 256, T/8, 8) |
| `conv_block4` | 256 | 512 | (2,2) | (batch, 512, T/16, 4) |
| `conv_block5` | 512 | 1024 | (2,2) | (batch, 1024, T/32, 2) |
| `conv_block6` | 1024 | 2048 | (1,1) | (batch, 2048, T/32, 2) |

**Sources:** [pytorch/models.py:139-227](), [pytorch/models.py:399-566]()

## ResNet Architecture Family

### ResNet Model Hierarchy

The ResNet family adapts computer vision ResNet principles for audio spectrograms, providing deeper architectures with skip connections.

```mermaid
graph TD
    subgraph "ResNet Components"
        A["_ResnetBasicBlock<br/>3x3-3x3 convolutions<br/>Skip connections"]
        B["_ResnetBottleneck<br/>1x1-3x3-1x1 pattern<br/>4x channel expansion"]
        C["_ResNet<br/>Base ResNet implementation<br/>Layer construction"]
    end
    
    subgraph "ResNet Models"
        D["ResNet22<br/>layers=[2,2,2,2]<br/>BasicBlock"]
        E["ResNet38<br/>layers=[3,4,6,3]<br/>BasicBlock"]
        F["ResNet54<br/>layers=[3,4,6,3]<br/>Bottleneck"]
    end
    
    subgraph "Processing Flow"
        G["ConvBlock1<br/>Initial feature extraction"]
        H["ResNet Backbone<br/>Skip connections"]
        I["ConvBlock After<br/>Final processing"]
        J["Global Pooling<br/>Temporal aggregation"]
    end
    
    A --> D
    A --> E
    B --> F
    
    D --> G
    E --> G
    F --> G
    
    G --> H
    H --> I
    I --> J
```

**Sources:** [pytorch/models.py:569-856](), [pytorch/models.py:858-1030]()

## Mobile Architecture Family

### MobileNet Implementations

The mobile architectures provide efficient inference options using depthwise separable convolutions and inverted residuals.

```mermaid
graph TD
    subgraph "MobileNetV1 Structure"
        A["conv_bn<br/>Standard 3x3 conv"]
        B["conv_dw<br/>Depthwise + Pointwise"]
        C["Sequential Blocks<br/>13 depthwise layers"]
    end
    
    subgraph "MobileNetV2 Structure"
        D["InvertedResidual<br/>Expand-Depthwise-Project"]
        E["Residual Connections<br/>Skip connections"]
        F["Bottleneck Design<br/>Channel reduction"]
    end
    
    subgraph "Configuration"
        G["MobileNetV1<br/>1024 output channels<br/>Lightweight design"]
        H["MobileNetV2<br/>1280 output channels<br/>Inverted residuals"]
    end
    
    A --> B
    B --> C
    C --> G
    
    D --> E
    E --> F
    F --> H
```

| Model | Parameters | Key Innovation | Output Channels |
|-------|------------|----------------|-----------------|
| `MobileNetV1` | Lightweight | Depthwise separable convolutions | 1024 |
| `MobileNetV2` | Efficient | Inverted residuals with linear bottlenecks | 1280 |

**Sources:** [pytorch/models.py:1305-1602]()

## 1D CNN Architecture Family

### Raw Waveform Processing

The 1D CNN family operates directly on raw audio waveforms, bypassing traditional spectrogram computation.

```mermaid
graph TD
    subgraph "LeeNet Family"
        A["LeeNet11<br/>9 conv layers<br/>256-dim output"]
        B["LeeNet24<br/>18 conv layers<br/>1024-dim output"]
        C["LeeNetConvBlock<br/>1D convolutions<br/>Max pooling"]
    end
    
    subgraph "DaiNet Architecture"
        D["DaiNet19<br/>ResNet-style blocks<br/>1D residual connections"]
        E["DaiNetResBlock<br/>4-layer residual<br/>Skip connections"]
    end
    
    subgraph "Res1dNet Family"
        F["Res1dNet31<br/>layers=[2,2,2,2,2,2,2]<br/>Dilated convolutions"]
        G["Res1dNet51<br/>layers=[2,3,4,6,4,3,2]<br/>Deeper architecture"]
        H["_ResnetBasicBlockWav1d<br/>1D residual blocks<br/>Dilation pattern"]
    end
    
    A --> C
    B --> C
    D --> E
    F --> H
    G --> H
```

### 1D Processing Pipeline

```mermaid
graph LR
    A["Raw Audio<br/>(batch, length)"] --> B["Add Channel Dim<br/>(batch, 1, length)"]
    B --> C["1D Convolutions<br/>Feature extraction"]
    C --> D["Pooling Operations<br/>Temporal downsampling"]
    D --> E["Global Aggregation<br/>Max + Mean pooling"]
    E --> F["Classification Head<br/>527 classes"]
```

**Sources:** [pytorch/models.py:1605-2131]()

## Wavegram Architecture Family

### Hybrid Feature Processing

The Wavegram family combines raw waveform processing with traditional spectrogram features, achieving the best performance in the repository.

```mermaid
graph TD
    subgraph "Wavegram Processing Path"
        A["Raw Audio Input<br/>(batch, length)"]
        B["pre_conv0<br/>1D conv, stride=5"]
        C["ConvPreWavBlock<br/>3 layers, dilated conv"]
        D["Reshape to 2D<br/>(batch, 4, 32, time)"]
        E["pre_block4<br/>2D processing"]
    end
    
    subgraph "Spectrogram Path"
        F["Spectrogram Extractor<br/>STFT computation"]
        G["LogMel Extractor<br/>Mel filterbank"]
        H["conv_block1<br/>Initial 2D conv"]
    end
    
    subgraph "Feature Fusion"
        I["Concatenation<br/>Channel dimension"]
        J["Shared CNN Backbone<br/>conv_block2-6"]
        K["Global Pooling<br/>Classification head"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    
    A --> F
    F --> G
    G --> H
    
    E --> I
    H --> I
    I --> J
    J --> K
```

### Wavegram Model Variants

| Model | Wavegram Channels | Mel Bins | Key Features |
|-------|------------------|----------|--------------|
| `Wavegram_Cnn14` | 64 → 128 | None | Pure wavegram features |
| `Wavegram_Logmel_Cnn14` | 64 → 128 | 64 | Wavegram + log-mel fusion |
| `Wavegram_Logmel128_Cnn14` | 64 → 256 | 128 | Higher resolution features |

**Sources:** [pytorch/models.py:2226-2539]()

## Decision-Level Architecture Family

### Sound Event Detection Models

The decision-level models are specifically designed for sound event detection (SED) tasks, providing frame-wise predictions in addition to clip-level classifications.

```mermaid
graph TD
    subgraph "Shared Backbone"
        A["Cnn14 Feature Extractor<br/>6 ConvBlock layers"]
        B["Feature Maps<br/>(batch, 2048, time/32)"]
    end
    
    subgraph "Temporal Processing"
        C["1D Pooling<br/>kernel_size=3, stride=1"]
        D["FC Layer<br/>2048 → 2048"]
        E["Segmentwise Predictions<br/>(batch, time/32, 527)"]
    end
    
    subgraph "Aggregation Strategies"
        F["DecisionLevelMax<br/>torch.max(dim=1)"]
        G["DecisionLevelAvg<br/>torch.mean(dim=1)"]
        H["DecisionLevelAtt<br/>AttBlock aggregation"]
    end
    
    subgraph "Output Processing"
        I["Framewise Output<br/>Interpolated to original length"]
        J["Clipwise Output<br/>Aggregated prediction"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    
    E --> F
    E --> G
    E --> H
    
    F --> I
    G --> I
    H --> I
    
    F --> J
    G --> J
    H --> J
```

| Model | Aggregation Method | Use Case |
|-------|-------------------|----------|
| `Cnn14_DecisionLevelMax` | Maximum over time | Event detection |
| `Cnn14_DecisionLevelAvg` | Average over time | Balanced prediction |
| `Cnn14_DecisionLevelAtt` | Attention-weighted | Adaptive aggregation |

**Sources:** [pytorch/models.py:3012-3316]()

## Common Design Patterns

### Feature Extraction Pipeline

All models follow a consistent feature extraction pattern, allowing for easy comparison and experimentation:

```mermaid
graph LR
    A["Raw Audio<br/>32kHz mono"] --> B["Feature Extraction<br/>STFT + LogMel"]
    B --> C["Data Augmentation<br/>SpecAugmentation"]
    C --> D["Mixup Augmentation<br/>Training only"]
    D --> E["CNN Processing<br/>Architecture-specific"]
    E --> F["Global Aggregation<br/>Max + Mean pooling"]
    F --> G["Classification Head<br/>527 AudioSet classes"]
```

### Initialization and Training

All models use consistent initialization schemes and training patterns:

- **Weight Initialization**: Xavier uniform for convolutions, constant for batch norm
- **Dropout**: 0.2 for feature layers, 0.5 for classifier
- **Activation**: ReLU for hidden layers, Sigmoid for output
- **Output Format**: Dictionary with `clipwise_output` and `embedding` keys

**Sources:** [pytorch/models.py:10-23](), [pytorch/models.py:139-227]()

---

# Page: Training System

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pytorch/main.py](pytorch/main.py)

</details>



## Purpose and Scope

The Training System is the core orchestration engine responsible for training AudioSet tagging models from scratch or resuming from checkpoints. This system manages the complete training pipeline including model instantiation, data loading, optimizer configuration, training loop execution, periodic evaluation, and checkpoint management. The primary entry point is the `train` function in [pytorch/main.py:32-313]().

For information about data preparation and loading strategies, see [Data Pipeline](#3). For details about model architectures, see [Model Architectures](#4). For evaluation metrics and analysis, see [Evaluation and Analysis](#7).

## Training Pipeline Overview

The training system follows a structured pipeline that orchestrates all components required for model training:

```mermaid
flowchart TD
    subgraph "Initialization Phase"
        A["ArgumentParser"] --> B["Configuration Setup"]
        B --> C["Path Resolution"]
        C --> D["Logging Setup"]
    end
    
    subgraph "Model & Data Setup"
        E["Model Instantiation"] --> F["Parameter Counting"]
        G["AudioSetDataset Creation"] --> H["Sampler Selection"]
        H --> I["DataLoader Creation"]
        F --> J["Optimizer Setup"]
        I --> J
    end
    
    subgraph "Training Execution"
        K["Resume Check"] --> L["Training Loop"]
        L --> M["Batch Processing"]
        M --> N["Forward Pass"]
        N --> O["Loss Calculation"] 
        O --> P["Backward Pass"]
        P --> Q["Parameter Update"]
    end
    
    subgraph "Monitoring & Persistence"
        R["Periodic Evaluation"] --> S["Statistics Logging"]
        T["Checkpoint Saving"] --> U["Early Stopping Check"]
    end
    
    D --> E
    D --> G
    J --> K
    Q --> R
    Q --> T
    L --> M
    S --> L
    U --> L
    
    style L fill:#f9f,stroke:#333,stroke-width:2px
```

**Training Pipeline Flow Diagram**

Sources: [pytorch/main.py:32-313]()

## Configuration and Parameters

The training system accepts comprehensive configuration through command-line arguments that control all aspects of the training process:

| Parameter Category | Key Parameters | Default Values | Purpose |
|-------------------|---------------|----------------|---------|
| **Data Configuration** | `data_type` | `'full_train'` | Training dataset selection |
| | `sample_rate` | `32000` | Audio sample rate |
| | `window_size` | `1024` | STFT window size |
| | `hop_size` | `320` | STFT hop size |
| | `mel_bins` | `64` | Mel spectrogram bins |
| **Model Configuration** | `model_type` | Required | Model architecture selection |
| | `loss_type` | `'clip_bce'` | Loss function type |
| **Training Strategy** | `balanced` | `'balanced'` | Sampling strategy |
| | `augmentation` | `'mixup'` | Data augmentation method |
| | `batch_size` | `32` | Training batch size |
| | `learning_rate` | `1e-3` | Optimizer learning rate |
| **Execution Control** | `resume_iteration` | `0` | Resume from checkpoint |
| | `early_stop` | `1000000` | Maximum iterations |

The system generates structured paths for checkpoints, statistics, and logs based on these parameters [pytorch/main.py:91-114]().

Sources: [pytorch/main.py:317-340](), [pytorch/main.py:54-77]()

## Model Instantiation and Setup

The training system dynamically instantiates models using Python's `eval` function to resolve model class names:

```mermaid
flowchart LR
    subgraph "Model Resolution"
        A["model_type argument"] --> B["eval(model_type)"]
        B --> C["Model Class"]
    end
    
    subgraph "Model Creation"
        C --> D["Model(sample_rate, window_size, ...)"]
        D --> E["Parameter Counting"]
        E --> F["DataParallel Wrapping"]
        F --> G["Device Placement"]
    end
    
    subgraph "Available Models"
        H["Cnn14"]
        I["ResNet22/38/54"]
        J["MobileNetV1/V2"]
        K["Wavegram_Cnn14"]
        L["Cnn14_DecisionLevelMax"]
    end
    
    C -.-> H
    C -.-> I
    C -.-> J
    C -.-> K
    C -.-> L
```

**Model Instantiation Process**

The system imports all available model architectures and uses dynamic instantiation [pytorch/main.py:17-22]() with automatic parameter counting [pytorch/main.py:131-134]() and GPU parallelization [pytorch/main.py:209-213]().

Sources: [pytorch/main.py:126-134](), [pytorch/main.py:17-22](), [pytorch/main.py:209-213]()

## Data Loading Configuration

The training system implements sophisticated data loading with multiple sampling strategies:

```mermaid
flowchart TD
    subgraph "Dataset Setup"
        A["AudioSetDataset"] --> B["HDF5 Backend"]
    end
    
    subgraph "Sampler Selection"
        C["balanced parameter"] --> D{"Sampling Strategy"}
        D -->|"none"| E["TrainSampler"]
        D -->|"balanced"| F["BalancedTrainSampler"]  
        D -->|"alternate"| G["AlternateTrainSampler"]
    end
    
    subgraph "DataLoader Creation"
        H["train_loader"] --> I["8 workers"]
        J["eval_bal_loader"] --> I
        K["eval_test_loader"] --> I
        L["collate_fn"] --> I
        M["pin_memory=True"] --> I
    end
    
    A --> H
    E --> H
    F --> H
    G --> H
    A --> J
    A --> K
    
    style F fill:#e1f5fe
```

**Data Loading Architecture**

The system automatically adjusts batch sizes for mixup augmentation [pytorch/main.py:149-151]() and creates separate data loaders for training and evaluation [pytorch/main.py:161-171]().

Sources: [pytorch/main.py:138-171](), [pytorch/main.py:141-151]()

## Training Loop Structure

The core training loop implements a sophisticated workflow with periodic evaluation and checkpointing:

```mermaid
flowchart TD
    subgraph "Training Loop Core"
        A["for batch_data_dict in train_loader"] --> B{"iteration % 2000 == 0?"}
        B -->|Yes| C["Evaluation Phase"]
        B -->|No| D["Training Phase"]
        
        C --> E["evaluator.evaluate(eval_bal_loader)"]
        E --> F["evaluator.evaluate(eval_test_loader)"]
        F --> G["statistics_container.append()"]
        G --> H["Log mAP Results"]
        
        D --> I{"iteration % 100000 == 0?"}
        I -->|Yes| J["Save Checkpoint"]
        I -->|No| K["Process Batch"]
        
        K --> L{"'mixup' in augmentation?"}
        L -->|Yes| M["Apply Mixup Lambda"]
        L -->|No| N["Standard Forward"]
        
        M --> O["model(waveform, mixup_lambda)"]
        N --> P["model(waveform, None)"]
        
        O --> Q["Calculate Loss"]
        P --> Q
        Q --> R["loss.backward()"]
        R --> S["optimizer.step()"]
        S --> T["optimizer.zero_grad()"]
        
        T --> U{"iteration == early_stop?"}
        U -->|Yes| V["Break Loop"]
        U -->|No| W["iteration += 1"]
        
        H --> W
        J --> W
        W --> A
    end
```

**Training Loop Control Flow**

The loop implements automatic evaluation every 2000 iterations [pytorch/main.py:226](), checkpoint saving every 100000 iterations [pytorch/main.py:254](), and supports early stopping [pytorch/main.py:309-310]().

Sources: [pytorch/main.py:217-313](), [pytorch/main.py:226-251](), [pytorch/main.py:254-264]()

## Evaluation During Training

The training system performs comprehensive evaluation during training using dual evaluation sets:

| Evaluation Set | Purpose | Frequency | Metrics |
|----------------|---------|-----------|---------|
| **Balanced Train** | Validation on balanced subset | Every 2000 iterations | mAP, per-class AP |
| **Test Set** | Validation on test data | Every 2000 iterations | mAP, per-class AP |

The evaluation process uses the `Evaluator` class [pytorch/main.py:177]() and stores results in `StatisticsContainer` [pytorch/main.py:180]() for persistence and analysis [pytorch/main.py:238-240]().

Sources: [pytorch/main.py:229-240](), [pytorch/main.py:177-180]()

## Checkpointing and Resume

The system implements robust checkpointing with automatic resume capabilities:

```mermaid
flowchart LR
    subgraph "Checkpoint Creation"
        A["iteration % 100000 == 0"] --> B["Build checkpoint dict"]
        B --> C["model.module.state_dict()"]
        C --> D["train_sampler.state_dict()"]
        D --> E["torch.save()"]
    end
    
    subgraph "Resume Process"
        F["resume_iteration > 0"] --> G["Load checkpoint"]
        G --> H["model.load_state_dict()"]
        H --> I["train_sampler.load_state_dict()"]
        I --> J["statistics_container.load_state_dict()"]
    end
    
    subgraph "Checkpoint Contents"
        K["iteration number"]
        L["model weights"]
        M["sampler state"]
    end
    
    B --> K
    C --> L
    D --> M
```

**Checkpoint Management Flow**

The checkpoint system preserves complete training state including model weights, sampler position, and iteration count [pytorch/main.py:255-264](), enabling seamless training resumption [pytorch/main.py:189-203]().

Sources: [pytorch/main.py:254-264](), [pytorch/main.py:189-206]()

## Augmentation Strategies

The training system supports mixup augmentation as the primary data augmentation technique:

```mermaid
flowchart TD
    subgraph "Mixup Configuration"
        A["augmentation == 'mixup'"] --> B["batch_size *= 2"]
        B --> C["Mixup(mixup_alpha=1.0)"]
    end
    
    subgraph "Mixup Application"
        D["mixup_augmenter.get_lambda()"] --> E["batch_data_dict['mixup_lambda']"]
        E --> F["model(waveform, mixup_lambda)"]
        F --> G["do_mixup(target, mixup_lambda)"]
    end
    
    subgraph "Loss Calculation"
        G --> H["Mixed targets"]
        F --> I["Mixed outputs"]
        H --> J["loss_func(output, target)"]
        I --> J
    end
    
    C --> D
```

**Mixup Augmentation Pipeline**

Mixup doubles the batch size during data loading [pytorch/main.py:150]() and applies lambda mixing to both inputs and targets [pytorch/main.py:267-284]().

Sources: [pytorch/main.py:173-174](), [pytorch/main.py:267-284](), [pytorch/main.py:278-291]()

## Loss Functions and Optimization

The training system uses a modular loss function architecture with Adam optimization:

| Component | Implementation | Configuration |
|-----------|---------------|---------------|
| **Loss Function** | `get_loss_func(loss_type)` | Currently supports `'clip_bce'` |
| **Optimizer** | `optim.Adam` | lr=1e-3, betas=(0.9, 0.999), amsgrad=True |
| **Loss Calculation** | `loss_func(batch_output_dict, batch_target_dict)` | Applied to mixed or standard targets |

The optimizer uses Adam with aggressive parameters and AMSGrad for stable convergence [pytorch/main.py:183-184](), while the loss function handles both standard and mixup scenarios [pytorch/main.py:294-295]().

Sources: [pytorch/main.py:77](), [pytorch/main.py:183-184](), [pytorch/main.py:294-295]()

---

# Page: Configuration and Loss Functions

# Configuration and Loss Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pytorch/losses.py](pytorch/losses.py)
- [utils/config.py](utils/config.py)
- [utils/create_black_list.py](utils/create_black_list.py)

</details>



This document covers the configuration system and loss functions used in the PANNs training pipeline. It details how the system manages AudioSet's 527-class taxonomy, audio processing parameters, and the available loss functions for model training. For information about data filtering and blacklist mechanisms, see [Blacklist and Data Filtering](#5.2).

## Configuration System Overview

The configuration system centralizes key parameters for audio processing and class management through the `config.py` module. This includes audio sampling parameters, class taxonomy loading, and sample distribution statistics.

### Configuration System Architecture

```mermaid
flowchart TD
    CSV["class_labels_indices.csv<br/>AudioSet taxonomy"]
    CONFIG["config.py<br/>Configuration module"]
    
    subgraph "Audio Parameters"
        SAMPLE_RATE["sample_rate = 32000"]
        CLIP_SAMPLES["clip_samples = 320000<br/>(10 seconds)"]
    end
    
    subgraph "Class Mappings"
        LABELS["labels[]<br/>Human-readable names"]
        IDS["ids[]<br/>AudioSet IDs (/m/068hy)"]
        LB_TO_IX["lb_to_ix{}<br/>Label to index"]
        IX_TO_LB["ix_to_lb{}<br/>Index to label"]
        ID_TO_IX["id_to_ix{}<br/>ID to index"]
        IX_TO_ID["ix_to_id{}<br/>Index to ID"]
    end
    
    subgraph "Statistics"
        CLASSES_NUM["classes_num = 527"]
        SAMPLES_PER_CLASS["full_samples_per_class[]<br/>Sample counts per class"]
    end
    
    CSV --> CONFIG
    CONFIG --> SAMPLE_RATE
    CONFIG --> CLIP_SAMPLES
    CONFIG --> LABELS
    CONFIG --> IDS
    CONFIG --> LB_TO_IX
    CONFIG --> IX_TO_LB
    CONFIG --> ID_TO_IX
    CONFIG --> IX_TO_ID
    CONFIG --> CLASSES_NUM
    CONFIG --> SAMPLES_PER_CLASS
```

Sources: [utils/config.py:1-95]()

### Audio Processing Parameters

The system defines standard audio processing parameters used throughout the pipeline:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `sample_rate` | 32000 | Standard sampling rate in Hz |
| `clip_samples` | 320000 | Total samples per 10-second audio clip |

These parameters ensure consistent audio processing across data preparation, training, and inference stages.

Sources: [utils/config.py:4-5]()

## AudioSet Class Taxonomy

The configuration system manages AudioSet's 527-class taxonomy through a comprehensive mapping system that supports both human-readable labels and AudioSet's unique identifiers.

### Class Loading and Mapping System

```mermaid
flowchart LR
    subgraph "CSV Structure"
        INDEX["Index (0-526)"]
        AUDIOID["AudioSet ID<br/>(/m/068hy)"]
        LABEL["Human Label<br/>(Accelerating)"]
    end
    
    subgraph "Mapping Dictionaries"
        LB_IX["lb_to_ix<br/>Label → Index"]
        IX_LB["ix_to_lb<br/>Index → Label"]
        ID_IX["id_to_ix<br/>AudioSet ID → Index"]
        IX_ID["ix_to_id<br/>Index → AudioSet ID"]
    end
    
    INDEX --> LB_IX
    INDEX --> IX_LB
    AUDIOID --> ID_IX
    AUDIOID --> IX_ID
    LABEL --> LB_IX
    LABEL --> IX_LB
```

The taxonomy loading process [utils/config.py:8-26]() creates bidirectional mappings between:
- Human-readable labels and numerical indices
- AudioSet unique IDs and numerical indices

This enables flexible class reference throughout the system using either human-readable names or AudioSet's standard identifiers.

Sources: [utils/config.py:7-26]()

### Sample Distribution Statistics

The configuration includes `full_samples_per_class`, a 527-element array containing the number of training samples available for each class. This data supports:

- **Balanced sampling strategies** during training
- **Class weight calculation** for loss functions
- **Dataset analysis** and visualization

The distribution shows significant class imbalance, with some classes having over 900,000 samples while others have fewer than 100 samples.

Sources: [utils/config.py:28-94]()

## Loss Functions

The loss function system provides neural network training objectives optimized for multi-label audio classification tasks.

### Available Loss Functions

```mermaid
flowchart TD
    subgraph "Loss Functions Module"
        CLIP_BCE["clip_bce()<br/>Binary Cross Entropy"]
        GET_LOSS["get_loss_func()<br/>Loss function factory"]
    end
    
    subgraph "Input/Output Structure"
        OUTPUT_DICT["output_dict<br/>{'clipwise_output': tensor}"]
        TARGET_DICT["target_dict<br/>{'target': tensor}"]
        BCE_LOSS["F.binary_cross_entropy()"]
    end
    
    subgraph "Training Integration"
        LOSS_TYPE["loss_type='clip_bce'"]
        MAIN_TRAINING["pytorch/main.py<br/>Training loop"]
    end
    
    OUTPUT_DICT --> CLIP_BCE
    TARGET_DICT --> CLIP_BCE
    CLIP_BCE --> BCE_LOSS
    
    LOSS_TYPE --> GET_LOSS
    GET_LOSS --> CLIP_BCE
    CLIP_BCE --> MAIN_TRAINING
```

#### Binary Cross Entropy (clip_bce)

The primary loss function `clip_bce` implements binary cross entropy for multi-label classification:

```python
def clip_bce(output_dict, target_dict):
    return F.binary_cross_entropy(
        output_dict['clipwise_output'], target_dict['target'])
```

This function:
- Operates on clip-wise predictions (`clipwise_output`)
- Handles multi-label targets where each audio clip can belong to multiple classes
- Uses PyTorch's optimized binary cross entropy implementation

Sources: [pytorch/losses.py:5-9]()

#### Loss Function Factory

The `get_loss_func()` function provides a factory pattern for loss function selection:

```python
def get_loss_func(loss_type):
    if loss_type == 'clip_bce':
        return clip_bce
```

This enables:
- **Runtime loss function selection** based on configuration
- **Easy extension** with additional loss functions
- **Consistent interface** for training pipeline integration

Sources: [pytorch/losses.py:12-14]()

## Integration with Training Pipeline

The configuration and loss systems integrate seamlessly with the training pipeline through standardized interfaces and shared parameter spaces.

### Training Pipeline Integration

```mermaid
flowchart TD
    subgraph "Configuration Layer"
        CONFIG_PY["config.py"]
        CLASSES_NUM_VAR["classes_num"]
        MAPPINGS["Label mappings"]
    end
    
    subgraph "Model Architecture"
        MODEL_INIT["Model initialization"]
        OUTPUT_CLASSES["Output layer (527 classes)"]
    end
    
    subgraph "Loss Computation"
        LOSS_MODULE["losses.py"]
        CLIP_BCE_FUNC["clip_bce()"]
        TRAINING_LOOP["Training iteration"]
    end
    
    subgraph "Data Pipeline"
        DATASET["AudioSetDataset"]
        TARGET_LOADING["Target tensor creation"]
    end
    
    CONFIG_PY --> CLASSES_NUM_VAR
    CLASSES_NUM_VAR --> MODEL_INIT
    MODEL_INIT --> OUTPUT_CLASSES
    
    MAPPINGS --> TARGET_LOADING
    TARGET_LOADING --> DATASET
    
    OUTPUT_CLASSES --> TRAINING_LOOP
    LOSS_MODULE --> CLIP_BCE_FUNC
    CLIP_BCE_FUNC --> TRAINING_LOOP
    DATASET --> TRAINING_LOOP
```

The integration ensures:
- **Consistent class numbering** across all system components
- **Proper target tensor formatting** for loss computation
- **Standardized prediction interfaces** between models and evaluation

Sources: [utils/config.py:20](), [pytorch/losses.py:5-14]()

---

# Page: Blacklist and Data Filtering

# Blacklist and Data Filtering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metadata/black_list/groundtruth_weak_label_evaluation_set.csv](metadata/black_list/groundtruth_weak_label_evaluation_set.csv)
- [metadata/black_list/groundtruth_weak_label_testing_set.csv](metadata/black_list/groundtruth_weak_label_testing_set.csv)

</details>



This document describes the blacklist system used to prevent data contamination during training by excluding specific audio clips that appear in evaluation datasets. The blacklist ensures that audio samples used for model evaluation are not inadvertently included in the training data, maintaining proper train/test separation.

For information about the overall training configuration and loss functions, see [Configuration and Loss Functions](#5.1).

## Purpose and Data Contamination Prevention

The blacklist system addresses a critical data integrity issue in audio classification: preventing overlap between training and evaluation datasets. When using large-scale datasets like AudioSet alongside standardized evaluation benchmarks, there is a risk that identical audio clips may appear in both training and testing sets, leading to inflated performance metrics and invalid evaluation results.

The PANNs system implements blacklisting to exclude specific audio clips that are part of the DCASE 2017 evaluation protocol, ensuring that models trained on AudioSet data can be fairly evaluated on these standardized benchmarks.

```mermaid
graph TB
    AS["AudioSet Training Data"] --> BF["Blacklist Filter"]
    BL1["groundtruth_weak_label_testing_set.csv"] --> BF
    BL2["groundtruth_weak_label_evaluation_set.csv"] --> BF
    BF --> TD["Filtered Training Data"]
    
    TD --> TM["Model Training"]
    DCASE["DCASE 2017 Evaluation"] --> EM["Model Evaluation"]
    
    BL1 --> DCASE
    BL2 --> DCASE
    
    TM --> EM
```
**Diagram: Blacklist Data Contamination Prevention Flow**

Sources: `metadata/black_list/groundtruth_weak_label_testing_set.csv`, `metadata/black_list/groundtruth_weak_label_evaluation_set.csv`

## Blacklist File Structure

The blacklist system uses two CSV files containing ground truth annotations for DCASE 2017 evaluation datasets:

| File | Purpose | Clip Count |
|------|---------|------------|
| `groundtruth_weak_label_testing_set.csv` | Testing set exclusions | ~607 clips |
| `groundtruth_weak_label_evaluation_set.csv` | Evaluation set exclusions | ~1351 clips |

Each blacklist file follows a consistent format with columns for audio clip identification and class labels:

```
filename,start_time,end_time,class_label
-5QrBL6MzLg_60.000_70.000.wav,60.000,70.000,Train horn
-E0shPRxAbo_30.000_40.000.wav,30.000,40.000,Train horn
```

The filename format follows the AudioSet convention: `{youtube_id}_{start_time}_{end_time}.wav`, enabling direct matching with AudioSet audio clips.

Sources: `metadata/black_list/groundtruth_weak_label_testing_set.csv:1-5`, `metadata/black_list/groundtruth_weak_label_evaluation_set.csv:1-5`

## Audio Clip Identification System

The blacklist system uses YouTube video IDs combined with temporal boundaries to uniquely identify audio clips for exclusion. This approach leverages the fact that both AudioSet and DCASE 2017 datasets derive from YouTube videos with precise timestamp annotations.

```mermaid
graph LR
    YT["YouTube Video"] --> ID["Video ID"]
    YT --> TS["Start/End Timestamps"]
    
    ID --> FN["Filename Generation"]
    TS --> FN
    
    FN --> AC["Audio Clip Identifier"]
    AC --> BM["Blacklist Matching"]
    
    AS["AudioSet Clip"] --> BM
    BL["Blacklist Entry"] --> BM
    
    BM --> EX["Exclude from Training"]
    BM --> IN["Include in Training"]
```
**Diagram: Audio Clip Identification and Matching Process**

The matching process operates on three components:
- **YouTube ID**: Unique video identifier (e.g., `-5QrBL6MzLg`)
- **Start Time**: Segment start in seconds (e.g., `60.000`)
- **End Time**: Segment end in seconds (e.g., `70.000`)

Sources: `metadata/black_list/groundtruth_weak_label_testing_set.csv:1-10`, `metadata/black_list/groundtruth_weak_label_evaluation_set.csv:1-10`

## Class Coverage and Distribution

The blacklist covers 17 distinct audio classes that are part of the DCASE 2017 evaluation protocol. These classes represent common environmental and transportation sounds that frequently appear in both AudioSet and evaluation benchmarks.

### Primary Class Categories

| Category | Classes | Example Count (Testing) |
|----------|---------|------------------------|
| **Vehicle Horns** | Train horn, Air horn/truck horn | ~90 clips |
| **Emergency Vehicles** | Ambulance, Fire truck, Police car sirens | ~240 clips |
| **Alarms** | Car alarm, Civil defense siren, Reversing beeps | ~210 clips |
| **Transportation** | Car, Bus, Truck, Train, Motorcycle | ~450 clips |
| **Human/Other** | Screaming, Bicycle, Skateboard | ~150 clips |

### Class Distribution Pattern

```mermaid
graph TD
    BL["Blacklist Classes"] --> VH["Vehicle Horns"]
    BL --> EV["Emergency Vehicles"]  
    BL --> AL["Alarms & Signals"]
    BL --> TR["Transportation"]
    BL --> OT["Other Sounds"]
    
    VH --> TH["Train horn"]
    VH --> AH["Air horn, truck horn"]
    
    EV --> AS["Ambulance (siren)"]
    EV --> FS["Fire engine, fire truck (siren)"]
    EV --> PS["Police car (siren)"]
    
    AL --> CA["Car alarm"]
    AL --> CD["Civil defense siren"]
    AL --> RB["Reversing beeps"]
    
    TR --> CR["Car"]
    TR --> CP["Car passing by"]
    TR --> BS["Bus"]
    TR --> TK["Truck"]
    TR --> MC["Motorcycle"]
    TR --> TN["Train"]
    
    OT --> SC["Screaming"]
    OT --> BC["Bicycle"]
    OT --> SK["Skateboard"]
```
**Diagram: Blacklist Class Taxonomy and Hierarchy**

Sources: `metadata/black_list/groundtruth_weak_label_testing_set.csv`, `metadata/black_list/groundtruth_weak_label_evaluation_set.csv`

## Integration with Training Pipeline

The blacklist system integrates with the data preparation workflow to filter out contaminated clips before training begins. This filtering occurs during the dataset preparation stage, ensuring that blacklisted clips never enter the training data pipeline.

```mermaid
graph TB
    subgraph "Data Preparation Phase"
        AS["AudioSet Raw Data"] --> DP["Data Preparation Scripts"]
        BL["Blacklist Files"] --> DP
        DP --> CF["Contamination Filter"]
        CF --> HD["HDF5 Training Data"]
    end
    
    subgraph "Training Phase"
        HD --> DL["Data Loader"]
        DL --> TM["Model Training"]
    end
    
    subgraph "Evaluation Phase"
        DCASE["DCASE 2017 Data"] --> EV["Model Evaluation"]
        TM --> EV
    end
```
**Diagram: Blacklist Integration in Training Pipeline**

The filtering process ensures that:
- No blacklisted clips appear in training HDF5 files
- Model evaluation on DCASE 2017 data remains uncontaminated
- Performance metrics accurately reflect model generalization

Sources: `metadata/black_list/groundtruth_weak_label_testing_set.csv`, `metadata/black_list/groundtruth_weak_label_evaluation_set.csv`

## DCASE 2017 Evaluation Protocol

The blacklist implements the DCASE 2017 Challenge evaluation protocol for Task 4 (Large-scale weakly supervised sound event detection). This protocol requires strict separation between training and evaluation data to ensure fair comparison across different systems.

The DCASE 2017 evaluation sets contain manually verified ground truth annotations for specific audio segments, making them valuable benchmarks for audio classification performance. By excluding these clips from training, the blacklist ensures that:

- Model performance reflects true generalization capability
- Evaluation results are comparable across different research groups
- The integrity of the DCASE evaluation protocol is maintained

Sources: `metadata/black_list/groundtruth_weak_label_testing_set.csv`, `metadata/black_list/groundtruth_weak_label_evaluation_set.csv`

---

# Page: Inference System

# Inference System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pytorch/finetune_template.py](pytorch/finetune_template.py)
- [pytorch/inference.py](pytorch/inference.py)

</details>



This document covers the PANNs inference system, which enables audio pattern recognition using pre-trained models. The system provides two primary inference modes: audio tagging for overall clip classification and sound event detection for temporal localization of events within audio.

For information about training models, see [Training System](#5). For details about model architectures, see [Model Architectures](#4).

## System Overview

The inference system is built around the `pytorch/inference.py` module, which provides standalone inference capabilities using pre-trained PANNs models. The system supports both CPU and GPU inference with automatic device management and model parallelization.

```mermaid
flowchart TD
    subgraph "Input Processing"
        A["Audio File"] --> B["librosa.load()"]
        B --> C["Waveform Tensor"]
        C --> D["move_data_to_device()"]
    end
    
    subgraph "Model Loading"
        E["Pre-trained Checkpoint"] --> F["Model Instantiation"]
        G["Model Type"] --> F
        F --> H["model.load_state_dict()"]
        H --> I["DataParallel Wrapper"]
    end
    
    subgraph "Inference Modes"
        J["audio_tagging()"] --> K["Clipwise Output"]
        L["sound_event_detection()"] --> M["Framewise Output"]
    end
    
    D --> J
    D --> L
    I --> J
    I --> L
    
    K --> N["Top-K Predictions"]
    M --> O["SED Visualization"]
    M --> P["Frame-wise Probabilities"]
```

**Sources:** [pytorch/inference.py:1-207]()

## Audio Tagging Inference

The `audio_tagging()` function performs clip-level audio classification, producing a single prediction vector representing the overall content of the audio file.

### Core Processing Pipeline

The audio tagging workflow follows these steps:

```mermaid
sequenceDiagram
    participant CLI as "Command Line"
    participant AT as "audio_tagging()"
    participant Model as "Pre-trained Model"
    participant Device as "GPU/CPU"
    
    CLI->>AT: "audio_path, model_type, checkpoint_path"
    AT->>Model: "Model instantiation with eval(model_type)"
    AT->>Model: "load_state_dict(checkpoint['model'])"
    AT->>Device: "model.to(device) + DataParallel"
    AT->>AT: "librosa.load(audio_path, sr=sample_rate)"
    AT->>Device: "move_data_to_device(waveform)"
    AT->>Model: "model(waveform, None)"
    Model->>AT: "batch_output_dict['clipwise_output']"
    AT->>CLI: "Top 10 predictions with confidence scores"
```

### Output Format

The function returns a `clipwise_output` array of shape `(classes_num,)` containing confidence scores for all 527 AudioSet classes. The top 10 predictions are printed with their corresponding class labels and confidence values.

**Sources:** [pytorch/inference.py:16-78]()

## Sound Event Detection Inference

The `sound_event_detection()` function performs temporal localization of sound events, producing frame-wise predictions that show when different sound classes occur throughout the audio.

### Temporal Analysis

```mermaid
flowchart LR
    subgraph "Input Audio"
        A["Waveform"] --> B["STFT Analysis"]
    end
    
    subgraph "Model Processing"
        C["Model Forward Pass"] --> D["framewise_output"]
        D --> E["(time_steps, classes_num)"]
    end
    
    subgraph "Visualization Generation"
        F["Log Spectrogram"] --> G["Top-K Selection"]
        E --> G
        G --> H["matplotlib Visualization"]
        H --> I["results/{filename}.png"]
    end
    
    B --> C
    B --> F
```

### Visualization Output

The system generates a two-panel visualization saved to `results/{filename}.png`:
- **Upper panel**: Log spectrogram showing frequency content over time
- **Lower panel**: Frame-wise detection probabilities for the top-k most active classes

The time axis is calibrated using `frames_per_second = sample_rate // hop_size` to provide accurate temporal resolution.

**Sources:** [pytorch/inference.py:81-166]()

## Transfer Learning Framework

The `finetune_template.py` module provides infrastructure for adapting pre-trained models to new classification tasks through the `Transfer_Cnn14` class.

### Transfer Learning Architecture

```mermaid
graph TD
    subgraph "Transfer_Cnn14 Architecture"
        A["Pre-trained Cnn14 Base"] --> B["Embedding Layer (2048)"]
        B --> C["fc_transfer Linear Layer"]
        C --> D["New Task Classes"]
        
        E["freeze_base Parameter"] --> F["Parameter Freezing Control"]
        F --> A
    end
    
    subgraph "Training Modes"
        G["Frozen Base"] --> H["Only train fc_transfer"]
        I["Unfrozen Base"] --> J["Fine-tune entire model"]
    end
    
    F --> G
    F --> I
```

### Model Adaptation Process

The transfer learning process involves several key components:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `base` | Pre-trained Cnn14 model | `Cnn14(sample_rate, window_size, hop_size, mel_bins, fmin, fmax, 527)` |
| `fc_transfer` | Task-specific classifier | `nn.Linear(2048, classes_num, bias=True)` |
| `freeze_base` | Parameter control | Conditionally sets `param.requires_grad = False` |
| `load_from_pretrain()` | Checkpoint loading | `self.base.load_state_dict(checkpoint['model'])` |

**Sources:** [pytorch/finetune_template.py:25-62]()

## Device Management and Parallelization

The inference system includes sophisticated device management for both CPU and GPU execution:

### Device Detection and Model Deployment

```mermaid
flowchart TD
    A["args.cuda flag"] --> B{"torch.cuda.is_available()"}
    B -->|True| C["device = torch.device('cuda')"]
    B -->|False| D["device = torch.device('cpu')"]
    
    C --> E["model.to(device)"]
    E --> F["torch.nn.DataParallel(model)"]
    F --> G["Multi-GPU Parallel Inference"]
    
    D --> H["CPU-only Inference"]
    
    I["torch.cuda.device_count()"] --> J["GPU count logging"]
```

The system automatically handles:
- **Device selection**: Based on CUDA availability and user preference
- **Model parallelization**: Automatic DataParallel wrapping for multi-GPU systems
- **Memory management**: Proper tensor device placement with `move_data_to_device()`

**Sources:** [pytorch/inference.py:30-51](), [pytorch/inference.py:95-120]()

## Command-Line Interface

The inference system provides a structured command-line interface with two main subcommands:

### Audio Tagging Command Structure

```bash
python inference.py audio_tagging \
    --model_type "Cnn14" \
    --checkpoint_path "path/to/model.pth" \
    --audio_path "path/to/audio.wav" \
    --cuda
```

### Sound Event Detection Command Structure

```bash
python inference.py sound_event_detection \
    --model_type "Cnn14" \
    --checkpoint_path "path/to/model.pth" \
    --audio_path "path/to/audio.wav" \
    --cuda
```

### Parameter Configuration

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `sample_rate` | 32000 | Audio sampling rate |
| `window_size` | 1024 | STFT window size |
| `hop_size` | 320 | STFT hop length |
| `mel_bins` | 64 | Mel-frequency bins |
| `fmin` | 50 | Minimum frequency |
| `fmax` | 14000 | Maximum frequency |

**Sources:** [pytorch/inference.py:169-204]()

## Model Output Dictionary Structure

Both inference modes return structured output dictionaries containing different prediction types:

### Common Output Components

```mermaid
graph LR
    subgraph "batch_output_dict Structure"
        A["clipwise_output"] --> B["(batch_size, classes_num)"]
        C["framewise_output"] --> D["(batch_size, time_steps, classes_num)"]
        E["embedding"] --> F["(batch_size, embedding_dim)"]
    end
    
    subgraph "Audio Tagging Uses"
        B --> G["Overall clip classification"]
        F --> H["Feature representation"]
    end
    
    subgraph "SED Uses"
        D --> I["Temporal event detection"]
        B --> J["Clip-level aggregation"]
    end
```

The system extracts predictions using:
- `batch_output_dict['clipwise_output'].data.cpu().numpy()[0]` for audio tagging
- `batch_output_dict['framewise_output'].data.cpu().numpy()[0]` for sound event detection
- Optional `batch_output_dict['embedding']` for feature extraction

**Sources:** [pytorch/inference.py:58-76](), [pytorch/inference.py:127-142]()

---

# Page: Evaluation and Analysis

# Evaluation and Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [utils/plot_statistics.py](utils/plot_statistics.py)

</details>



This page documents the evaluation and analysis infrastructure used to measure model performance, generate training visualizations, and create publication-ready figures for the PANNs system. The evaluation system provides comprehensive tools for analyzing model convergence, comparing architectures, and understanding class-wise performance across the 527 AudioSet classes.

For information about the training system that generates the metrics analyzed here, see [Training System](#5). For details about model architectures being evaluated, see [Model Architectures](#4).

## Evaluation Architecture Overview

The evaluation system centers around the `plot_statistics.py` utility, which loads training statistics and generates various types of analysis plots and performance reports.

```mermaid
graph TB
    subgraph "Training Output"
        STATS["statistics.pkl<br/>Training metrics"]
        CHECKPTS["Model Checkpoints<br/>Saved weights"]
    end
    
    subgraph "Evaluation Engine"
        PLOT_STATS["plot_statistics.py<br/>Main evaluation script"]
        LOAD_METRICS["_load_metrics()<br/>Statistics loader"]
        EVALUATOR["Evaluator class<br/>mAP/AUC computation"]
    end
    
    subgraph "Analysis Types"
        TRAIN_CURVES["Training Curves<br/>plot() function"]
        ARCH_COMPARE["Architecture Comparison<br/>plot_for_paper()"]
        CLASS_ANALYSIS["Class-wise Analysis<br/>plot_class_iteration()"]
        FLOPS_ANALYSIS["Efficiency Analysis<br/>plot_flops()"]
    end
    
    subgraph "Output Formats"
        PDF_PLOTS["PDF Figures<br/>results/*.pdf"]
        PAPER_FIGS["Publication Figures<br/>paper_*.pdf"]
        STATS_SUMMARY["Statistics Summary<br/>stats_for_paper.pkl"]
    end
    
    STATS --> LOAD_METRICS
    CHECKPTS --> EVALUATOR
    LOAD_METRICS --> PLOT_STATS
    EVALUATOR --> PLOT_STATS
    
    PLOT_STATS --> TRAIN_CURVES
    PLOT_STATS --> ARCH_COMPARE
    PLOT_STATS --> CLASS_ANALYSIS
    PLOT_STATS --> FLOPS_ANALYSIS
    
    TRAIN_CURVES --> PDF_PLOTS
    ARCH_COMPARE --> PAPER_FIGS
    CLASS_ANALYSIS --> PDF_PLOTS
    FLOPS_ANALYSIS --> STATS_SUMMARY
```

Sources: [utils/plot_statistics.py:1-2034]()

## Core Metrics and Statistics Loading

The evaluation system works with statistics files generated during training, containing performance metrics computed at regular intervals.

### Statistics File Structure

Training statistics are stored in pickle files with the following structure:

| Metric Type | Description | Data Structure |
|-------------|-------------|----------------|
| `average_precision` | Per-class Average Precision | Array (iterations, 527 classes) |
| `auc` | Per-class Area Under Curve | Array (iterations, 527 classes) |
| `bal` | Balanced validation metrics | List of metric dictionaries |
| `test` | Test set evaluation metrics | List of metric dictionaries |

### Metrics Loading Functions

The system provides several functions for loading and processing statistics:

```mermaid
graph LR
    subgraph "Statistics Loading Pipeline"
        STATS_PATH["Statistics Path<br/>workspace/statistics/"]
        LOAD_MAIN["_load_metrics()<br/>Main loader"]
        LOAD_CLASS["_load_metrics_classwise()<br/>Class-wise loader"]
        LOAD_OLD["_load_old_metrics()<br/>Legacy format loader"]
    end
    
    subgraph "Metric Computation"
        MAP_CALC["mAP Calculation<br/>np.mean(average_precision)"]
        AUC_CALC["mAUC Calculation<br/>np.mean(auc)"]
        DPRIME_CALC["D-prime Calculation<br/>d_prime(mAUC)"]
    end
    
    STATS_PATH --> LOAD_MAIN
    STATS_PATH --> LOAD_CLASS
    STATS_PATH --> LOAD_OLD
    
    LOAD_MAIN --> MAP_CALC
    LOAD_CLASS --> AUC_CALC
    LOAD_OLD --> DPRIME_CALC
```

Sources: [utils/plot_statistics.py:17-139](), [utils/plot_statistics.py:76-94](), [utils/plot_statistics.py:1490-1508]()

## Training Curve Visualization

The `plot()` function generates training curves for various experimental configurations, supporting multiple comparison scenarios.

### Supported Comparison Types

| Selection | Purpose | Models Compared |
|-----------|---------|-----------------|
| `1_cnn13` | CNN architecture variants | Cnn13, Cnn13_no_dropout, Cnn13_no_specaug |
| `1_resnet` | ResNet architecture family | ResNet18, ResNet34, ResNet50 |
| `1_mobilenet` | MobileNet variants | MobileNetV1, MobileNetV2 |
| `1_waveform` | Raw waveform models | Cnn1d_LeeNet, Cnn1d_ResNet34, Cnn1d_DaiNet |
| `1_decision_level` | Pooling strategies | DecisionLevelMax, DecisionLevelAvg, DecisionLevelAtt |
| `1_aug` | Data augmentation effects | Various balanced/mixup combinations |

### Training Curve Generation Process

```mermaid
flowchart TD
    subgraph "Configuration Selection"
        SELECT["Select comparison type<br/>(args.select)"]
        PARAMS["Model parameters<br/>sample_rate, mel_bins, etc."]
    end
    
    subgraph "Data Loading"
        METRICS["Load metrics for each model<br/>_load_metrics()"]
        BAL_MAP["Extract balanced mAP<br/>statistics_dict['bal']"]
        TEST_MAP["Extract test mAP<br/>statistics_dict['test']"]
    end
    
    subgraph "Plot Generation"
        SETUP["Setup matplotlib figure<br/>figsize=(15, 8)"]
        PLOT_BAL["Plot balanced curves<br/>alpha=0.3"]
        PLOT_TEST["Plot test curves<br/>alpha=1.0"]
        LEGEND["Add legend and labels"]
    end
    
    SELECT --> PARAMS
    PARAMS --> METRICS
    METRICS --> BAL_MAP
    METRICS --> TEST_MAP
    
    BAL_MAP --> SETUP
    TEST_MAP --> SETUP
    SETUP --> PLOT_BAL
    PLOT_BAL --> PLOT_TEST
    PLOT_TEST --> LEGEND
```

Sources: [utils/plot_statistics.py:96-703](), [utils/plot_statistics.py:120-139]()

## Publication-Quality Figure Generation

The system includes specialized functions for creating publication-ready figures with consistent formatting and layout.

### Paper Figure Types

The `plot_for_paper()` and `plot_for_paper2()` functions generate figures suitable for research publications:

```mermaid
graph TB
    subgraph "Publication Figure Types"
        ARCH_COMP["Architecture Comparison<br/>CNN14 vs MobileNet vs Wavegram"]
        TRAIN_COMP["Training Strategy Comparison<br/>Balanced vs unbalanced, mixup effects"]
        EMB_COMP["Embedding Size Comparison<br/>32, 128, 2048 dimensions"]
        DATA_COMP["Training Data Comparison<br/>Full vs partial datasets"]
        SR_COMP["Sample Rate Comparison<br/>8kHz, 16kHz, 32kHz"]
        MEL_COMP["Mel Bins Comparison<br/>32, 64, 128 mel bins"]
    end
    
    subgraph "Figure Layout"
        GRID["2x3 Subplot Grid<br/>6 comparison panels"]
        CONSISTENT["Consistent Formatting<br/>Same axes, labels, styles"]
        COMPACT["Compact Layout<br/>figsize=(6, 4) or (14, 7)"]
    end
    
    ARCH_COMP --> GRID
    TRAIN_COMP --> GRID
    EMB_COMP --> GRID
    DATA_COMP --> CONSISTENT
    SR_COMP --> CONSISTENT
    MEL_COMP --> COMPACT
```

Sources: [utils/plot_statistics.py:705-962](), [utils/plot_statistics.py:965-1257]()

## Class-wise Performance Analysis

The evaluation system provides detailed analysis of per-class performance across the 527 AudioSet classes.

### Class Performance Visualization

The `plot_class_iteration()` function creates detailed class-wise performance plots:

```mermaid
flowchart LR
    subgraph "Class Analysis Pipeline"
        LOAD_STATS["Load training statistics<br/>statistics_dict"]
        EXTRACT_MAP["Extract mAP matrix<br/>(iterations, classes)"]
        SORT_CLASSES["Sort by sample count<br/>config.full_samples_per_class"]
    end
    
    subgraph "Visualization Layout"
        PANELS["Three panels<br/>High/Medium/Low frequency"]
        RANGES["Class ranges<br/>0-10, 250-260, 517-527"]
        LABELS["Crop long labels<br/>crop_label() function"]
    end
    
    subgraph "Plot Elements"
        CURVES["Performance curves<br/>AP over iterations"]
        SAMPLE_COUNT["Sample counts<br/>In legend"]
        GRID["Grid layout<br/>3 subplots"]
    end
    
    LOAD_STATS --> EXTRACT_MAP
    EXTRACT_MAP --> SORT_CLASSES
    SORT_CLASSES --> PANELS
    
    PANELS --> RANGES
    RANGES --> LABELS
    LABELS --> CURVES
    CURVES --> SAMPLE_COUNT
    SAMPLE_COUNT --> GRID
```

Sources: [utils/plot_statistics.py:1432-1488](), [utils/plot_statistics.py:1410-1422]()

## Comprehensive Performance Reporting

The system generates comprehensive performance reports that summarize model capabilities across multiple dimensions.

### Performance Metrics Summary

The `table_values()` function extracts specific performance values for different model configurations:

| Model Type | Function Call | Metrics Extracted |
|------------|---------------|-------------------|
| CNN14 | `_load_metrics('Cnn14', ...)` | mAP, mAUC, d-prime |
| MobileNetV1 | `_load_metrics('MobileNetV1', ...)` | At optimal iteration |
| ResNet variants | `_load_metrics('ResNet34', ...)` | Comparative performance |
| Waveform models | `_load_metrics('Cnn1d_*', ...)` | Raw audio processing |

### Statistics Aggregation

The `summary_stats()` function creates comprehensive statistics summaries:

```mermaid
graph TB
    subgraph "Data Sources"
        OFFICIAL["Official AudioSet<br/>bal_num, unbal_num, eval_num"]
        DOWNLOADED["Downloaded samples<br/>config.full_samples_per_class"]
        QUALITY["Label quality<br/>get_label_quality()"]
    end
    
    subgraph "Performance Data"
        OLD_METRICS["Legacy metrics<br/>_load_old_metrics()"]
        NEW_METRICS["Current metrics<br/>CNN14, MobileNet results"]
        AVG_PROBS["Averaged probabilities<br/>Multiple iterations"]
    end
    
    subgraph "Output Summary"
        STATS_PKL["stats_for_paper.pkl<br/>Comprehensive statistics"]
        SORTED_IDX["Sorted class indices<br/>Performance ranking"]
        CORRELATIONS["Spearman correlations<br/>Quality vs performance"]
    end
    
    OFFICIAL --> STATS_PKL
    DOWNLOADED --> STATS_PKL
    QUALITY --> STATS_PKL
    
    OLD_METRICS --> STATS_PKL
    NEW_METRICS --> SORTED_IDX
    AVG_PROBS --> CORRELATIONS
```

Sources: [utils/plot_statistics.py:1614-1676](), [utils/plot_statistics.py:1593-1611]()

## Computational Efficiency Analysis

The evaluation system includes tools for analyzing the computational efficiency of different model architectures.

### FLOPs vs Performance Analysis

The `plot_flops()` function generates scatter plots showing the trade-off between computational cost and performance:

```mermaid
graph LR
    subgraph "Model Efficiency Data"
        MODELS["Model Types<br/>15 architectures"]
        FLOPS["FLOPs Count<br/>Million multiply-adds"]
        MAP_SCORES["mAP Scores<br/>Performance metrics"]
    end
    
    subgraph "Analysis Features"
        SCATTER["Scatter plot<br/>FLOPs vs mAP"]
        ANNOTATIONS["Model annotations<br/>With positioning shifts"]
        TRENDS["Trend lines<br/>Architecture families"]
    end
    
    subgraph "Architecture Families"
        CNN_FAMILY["CNN6, CNN10, CNN14<br/>Connected trend line"]
        RESNET_FAMILY["ResNet22, 38, 54<br/>Connected trend line"]
        MOBILE_FAMILY["MobileNetV1, V2<br/>Connected trend line"]
    end
    
    MODELS --> SCATTER
    FLOPS --> SCATTER
    MAP_SCORES --> ANNOTATIONS
    
    SCATTER --> TRENDS
    ANNOTATIONS --> CNN_FAMILY
    TRENDS --> RESNET_FAMILY
    CNN_FAMILY --> MOBILE_FAMILY
```

Sources: [utils/plot_statistics.py:1852-1897](), [utils/plot_statistics.py:1864-1870]()

## Statistical Correlation Analysis

The system provides tools for analyzing correlations between different factors and model performance.

### Spearman Correlation Analysis

The `spearman()` function computes correlations between training data characteristics and performance:

| Correlation Type | Description | Statistical Test |
|------------------|-------------|-----------------|
| Training samples | Sample count vs mAP | `scipy.stats.spearmanr()` |
| Label quality | Quality rating vs mAP | Spearman rank correlation |
| Class frequency | Occurrence vs performance | Rank-based analysis |

### Performance vs Data Quality

```mermaid
flowchart TD
    subgraph "Input Variables"
        SAMPLES["Training Samples<br/>Per-class count"]
        QUALITY["Label Quality<br/>Manual annotation scores"]
        PERFORMANCE["Model Performance<br/>Class-wise mAP"]
    end
    
    subgraph "Correlation Analysis"
        RANK["Rank Transformation<br/>Spearman correlation"]
        SAMPLES_CORR["Samples-Performance<br/>Correlation coefficient"]
        QUALITY_CORR["Quality-Performance<br/>Correlation coefficient"]
    end
    
    subgraph "Results"
        SAMPLES_IMPACT["Training data impact<br/>Quantified relationship"]
        QUALITY_IMPACT["Label quality impact<br/>Quantified relationship"]
        INSIGHTS["Performance insights<br/>Data-driven conclusions"]
    end
    
    SAMPLES --> RANK
    QUALITY --> RANK
    PERFORMANCE --> RANK
    
    RANK --> SAMPLES_CORR
    RANK --> QUALITY_CORR
    
    SAMPLES_CORR --> SAMPLES_IMPACT
    QUALITY_CORR --> QUALITY_IMPACT
    SAMPLES_IMPACT --> INSIGHTS
    QUALITY_IMPACT --> INSIGHTS
```

Sources: [utils/plot_statistics.py:1900-1921](), [utils/plot_statistics.py:1911-1918]()

## Usage Examples

The evaluation system is typically used through command-line interfaces with different modes:

### Basic Training Curve Plotting
```bash
python utils/plot_statistics.py plot \
    --dataset_dir /path/to/dataset \
    --workspace /path/to/workspace \
    --select 1_cnn13
```

### Publication Figure Generation
```bash
python utils/plot_statistics.py plot_for_paper \
    --dataset_dir /path/to/dataset \
    --workspace /path/to/workspace \
    --select 2_all
```

### Performance Statistics Extraction
```bash
python utils/plot_statistics.py summary_stats \
    --workspace /path/to/workspace
```

The evaluation system supports over 10 different analysis modes, each designed for specific research and development needs.

Sources: [utils/plot_statistics.py:1963-2034]()

---

# Page: Performance Visualization

# Performance Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [resources/classwise_iteration_map.pdf](resources/classwise_iteration_map.pdf)
- [resources/complexity_mAP.pdf](resources/complexity_mAP.pdf)
- [resources/long_fig.pdf](resources/long_fig.pdf)
- [resources/six_figures.pdf](resources/six_figures.pdf)
- [resources/six_figures.png](resources/six_figures.png)

</details>



This document covers the performance visualization system in PANNs, including the generation of performance plots, statistical analysis figures, and research publication materials. The visualization tools support model evaluation, performance tracking during training, and the creation of figures for scientific publications.

For information about the underlying evaluation metrics and performance calculation, see [Evaluation and Analysis](#7). For training system configuration and monitoring, see [Training System](#5).

## Overview

The performance visualization system provides comprehensive tools for analyzing and presenting model performance data. It generates various types of plots including learning curves, performance comparisons, complexity analysis, and class-wise performance breakdowns.

```mermaid
graph TB
    subgraph "Data Collection"
        EVAL["Evaluator"] --> STATS["StatisticsContainer"]
        TRAIN["Training Loop"] --> STATS
        METRICS["Performance Metrics"] --> STATS
    end
    
    subgraph "Visualization Generation"
        STATS --> PLOT_GEN["Plot Generation"]
        PLOT_GEN --> PERF_PLOTS["Performance Plots"]
        PLOT_GEN --> COMP_PLOTS["Complexity Analysis"]
        PLOT_GEN --> CLASS_PLOTS["Class-wise Analysis"]
    end
    
    subgraph "Output Formats"
        PERF_PLOTS --> PDF_OUT["PDF Figures"]
        COMP_PLOTS --> PDF_OUT
        CLASS_PLOTS --> PDF_OUT
        PDF_OUT --> RESEARCH["Research Publications"]
    end
    
    subgraph "Analysis Types"
        LEARNING["Learning Curves"]
        MAP_CURVES["mAP Progression"]
        COMPLEXITY["Model Complexity vs Performance"]
        CLASSWISE["Per-Class Performance"]
    end
```

Sources: [resources/complexity_mAP.pdf](), [resources/long_fig.pdf](), [resources/classwise_iteration_map.pdf]()

## Statistics Collection Pipeline

The visualization system relies on a structured statistics collection pipeline that captures performance metrics during training and evaluation phases.

```mermaid
graph LR
    subgraph "Training Phase"
        MAIN["pytorch/main.py"] --> TRAIN_LOOP["Training Loop"]
        TRAIN_LOOP --> BATCH_EVAL["Batch Evaluation"]
        BATCH_EVAL --> STATS_UPDATE["Statistics Update"]
    end
    
    subgraph "Evaluation Phase"
        EVAL_LOOP["Evaluation Loop"] --> EVALUATOR["Evaluator Class"]
        EVALUATOR --> MAP_CALC["mAP Calculation"]
        EVALUATOR --> AUC_CALC["AUC Calculation"]
        MAP_CALC --> METRICS_STORE["Metrics Storage"]
        AUC_CALC --> METRICS_STORE
    end
    
    subgraph "Statistics Management"
        STATS_UPDATE --> CONTAINER["StatisticsContainer"]
        METRICS_STORE --> CONTAINER
        CONTAINER --> PLOT_DATA["Plot Data Arrays"]
        CONTAINER --> SERIALIZATION["Checkpoint Serialization"]
    end
```

Sources: [pytorch/main.py](), [pytorch/evaluate.py](), [pytorch/models.py]()

## Performance Plot Types

The system generates several categories of performance visualizations, each serving different analytical purposes.

### Learning Curves and Training Progression

```mermaid
graph TB
    subgraph "Training Metrics"
        LOSS_TRACK["Loss Tracking"]
        MAP_TRACK["mAP Tracking"]
        ITER_TRACK["Iteration Tracking"]
    end
    
    subgraph "Plot Generation"
        LOSS_TRACK --> LOSS_CURVE["Training Loss Curve"]
        MAP_TRACK --> MAP_CURVE["mAP Progression Curve"]
        ITER_TRACK --> CONVERGENCE["Convergence Analysis"]
    end
    
    subgraph "Analysis Features"
        VALIDATION["Validation Performance"]
        OVERFITTING["Overfitting Detection"]
        PLATEAU["Performance Plateaus"]
    end
    
    LOSS_CURVE --> VALIDATION
    MAP_CURVE --> OVERFITTING
    CONVERGENCE --> PLATEAU
```

### Model Complexity Analysis

The complexity analysis visualizations compare model performance against computational requirements, helping researchers understand efficiency trade-offs.

```mermaid
graph LR
    subgraph "Complexity Metrics"
        PARAMS["Parameter Count"]
        FLOPS["FLOPs Calculation"]
        MEMORY["Memory Usage"]
        INFERENCE_TIME["Inference Time"]
    end
    
    subgraph "Performance Metrics"
        MAP_SCORE["mAP Score"]
        AUC_SCORE["AUC Score"]
        CLASS_ACC["Class Accuracy"]
    end
    
    subgraph "Visualization Output"
        PARAMS --> SCATTER["Parameter vs Performance Scatter"]
        FLOPS --> EFFICIENCY["Efficiency Frontier Plot"]
        MAP_SCORE --> SCATTER
        AUC_SCORE --> EFFICIENCY
        MEMORY --> RESOURCE["Resource Usage Analysis"]
        INFERENCE_TIME --> RESOURCE
    end
```

Sources: [resources/complexity_mAP.pdf]()

### Class-wise Performance Visualization

```mermaid
graph TB
    subgraph "Class Analysis Input"
        CLASS_LABELS["527 AudioSet Classes"]
        CLASS_MAP["class_labels_indices.csv"]
        PER_CLASS_METRICS["Per-Class mAP/AUC"]
    end
    
    subgraph "Visualization Types"
        HEATMAP["Performance Heatmap"]
        ITERATION_MAP["Class Performance vs Iterations"]
        HIERARCHY["Taxonomic Performance"]
        CONFUSION["Confusion Analysis"]
    end
    
    subgraph "Analysis Dimensions"
        TEMPORAL["Temporal Progression"]
        CATEGORICAL["Category Grouping"]
        STATISTICAL["Statistical Distribution"]
    end
    
    CLASS_LABELS --> HEATMAP
    PER_CLASS_METRICS --> ITERATION_MAP
    CLASS_MAP --> HIERARCHY
    ITERATION_MAP --> TEMPORAL
    HEATMAP --> CATEGORICAL
    CONFUSION --> STATISTICAL
```

Sources: [resources/classwise_iteration_map.pdf](), [config.py]()

## Research Publication Figures

The visualization system generates high-quality figures suitable for research publications, with standardized formatting and comprehensive analysis presentations.

| Figure Type | Description | Output Format | Typical Usage |
|-------------|-------------|---------------|---------------|
| Performance Comparison | Multi-model mAP comparison | PDF | Main results table |
| Learning Curves | Training progression plots | PDF | Training analysis |
| Complexity Analysis | Efficiency frontier plots | PDF | Model comparison |
| Class-wise Analysis | Per-class performance breakdown | PDF | Detailed analysis |
| Architecture Diagrams | Model structure visualization | PDF | Method description |

### Figure Generation Pipeline

```mermaid
graph LR
    subgraph "Data Sources"
        CHECKPOINTS["Model Checkpoints"]
        LOGS["Training Logs"]
        EVAL_RESULTS["Evaluation Results"]
    end
    
    subgraph "Processing"
        DATA_LOADER["Statistics Loader"]
        PLOT_GENERATOR["matplotlib/seaborn"]
        STYLE_CONFIG["Publication Style"]
    end
    
    subgraph "Output Generation"
        RAW_PLOTS["Raw Plot Data"]
        STYLED_FIGS["Styled Figures"]
        PDF_EXPORT["PDF Export"]
    end
    
    CHECKPOINTS --> DATA_LOADER
    LOGS --> DATA_LOADER
    EVAL_RESULTS --> DATA_LOADER
    DATA_LOADER --> PLOT_GENERATOR
    STYLE_CONFIG --> PLOT_GENERATOR
    PLOT_GENERATOR --> RAW_PLOTS
    RAW_PLOTS --> STYLED_FIGS
    STYLED_FIGS --> PDF_EXPORT
```

### Long-form Analysis Figures

The system supports comprehensive multi-panel figures that combine multiple analysis dimensions into cohesive research presentations.

```mermaid
graph TB
    subgraph "Multi-Panel Layout"
        PANEL_A["Panel A: Overall Performance"]
        PANEL_B["Panel B: Complexity Analysis"]
        PANEL_C["Panel C: Class-wise Breakdown"]
        PANEL_D["Panel D: Temporal Analysis"]
    end
    
    subgraph "Figure Assembly"
        LAYOUT_MANAGER["Figure Layout Manager"]
        SUBPLOT_COORD["Subplot Coordination"]
        LABEL_SYSTEM["Consistent Labeling"]
        LEGEND_MGR["Legend Management"]
    end
    
    PANEL_A --> LAYOUT_MANAGER
    PANEL_B --> LAYOUT_MANAGER
    PANEL_C --> LAYOUT_MANAGER
    PANEL_D --> LAYOUT_MANAGER
    LAYOUT_MANAGER --> SUBPLOT_COORD
    SUBPLOT_COORD --> LABEL_SYSTEM
    LABEL_SYSTEM --> LEGEND_MGR
```

Sources: [resources/long_fig.pdf]()

## Implementation Details

The visualization system integrates with the core evaluation pipeline through well-defined interfaces:

- **Statistics Collection**: Metrics are collected via the `Evaluator` class during training and validation
- **Data Storage**: Performance data is stored in `StatisticsContainer` objects with checkpoint serialization
- **Plot Generation**: Visualization scripts use matplotlib/seaborn for figure generation
- **Output Management**: PDF figures are generated with publication-ready formatting

The system supports both real-time monitoring during training and post-hoc analysis of completed experiments, enabling comprehensive performance analysis workflows.

Sources: [pytorch/main.py](), [pytorch/evaluate.py](), [resources/complexity_mAP.pdf](), [resources/long_fig.pdf](), [resources/classwise_iteration_map.pdf]()

---

# Page: Utilities and Support

# Utilities and Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pytorch/pytorch_utils.py](pytorch/pytorch_utils.py)

</details>



This page documents the utility functions, helper modules, and supporting infrastructure that enable the core functionality of the PANNs system. These utilities provide essential services for device management, model analysis, data processing, and tensor operations that are used throughout the training and inference pipelines.

For information about the main training system that uses these utilities, see [Training System](#5). For details about the inference system that leverages these utilities, see [Inference System](#6).

## System Integration Overview

The utilities form a foundational layer that supports all major system components. The following diagram illustrates how utility functions integrate with the core PANNs workflows:

```mermaid
graph TB
    subgraph "Core Workflows"
        MAIN["pytorch/main.py<br/>Training orchestrator"]
        INFERENCE["pytorch/inference.py<br/>Inference engine"]
        MODELS["Model architectures<br/>CNN14, ResNet, etc."]
    end
    
    subgraph "PyTorch Utilities"
        PYTORCH_UTILS["pytorch_utils.py"]
        MOVE_DATA["move_data_to_device()"]
        FORWARD["forward()"]
        COUNT_PARAMS["count_parameters()"]
        COUNT_FLOPS["count_flops()"]
    end
    
    subgraph "Data Processing"
        DO_MIXUP["do_mixup()"]
        INTERPOLATE["interpolate()"]
        PAD_FRAME["pad_framewise_output()"]
        APPEND_DICT["append_to_dict()"]
    end
    
    MAIN --> MOVE_DATA
    MAIN --> DO_MIXUP
    INFERENCE --> FORWARD
    INFERENCE --> MOVE_DATA
    MODELS --> COUNT_PARAMS
    MODELS --> COUNT_FLOPS
    FORWARD --> PAD_FRAME
    FORWARD --> INTERPOLATE
    FORWARD --> APPEND_DICT
    
    PYTORCH_UTILS --> MOVE_DATA
    PYTORCH_UTILS --> FORWARD
    PYTORCH_UTILS --> COUNT_PARAMS
    PYTORCH_UTILS --> COUNT_FLOPS
    PYTORCH_UTILS --> DO_MIXUP
    PYTORCH_UTILS --> INTERPOLATE
    PYTORCH_UTILS --> PAD_FRAME
    PYTORCH_UTILS --> APPEND_DICT
```

Sources: [pytorch/pytorch_utils.py:1-251]()

## Device Management and Data Movement

The system provides robust device management capabilities for handling GPU/CPU operations across the training and inference workflows.

### Core Device Functions

| Function | Purpose | Input Types | Output |
|----------|---------|-------------|--------|
| `move_data_to_device()` | Transfer tensors to target device | numpy arrays, torch tensors | torch tensors on device |

The `move_data_to_device()` function handles automatic type conversion and device placement:

```mermaid
flowchart LR
    subgraph "Input Data Types"
        FLOAT["Float arrays<br/>waveforms, targets"]
        INT["Integer arrays<br/>indices, labels"]
        OTHER["Other types<br/>strings, metadata"]
    end
    
    subgraph "move_data_to_device()"
        CHECK_TYPE["Check dtype"]
        CONVERT_FLOAT["torch.Tensor()"]
        CONVERT_INT["torch.LongTensor()"]
        TO_DEVICE[".to(device)"]
    end
    
    subgraph "Output"
        GPU_TENSOR["Tensor on device<br/>ready for model"]
        UNCHANGED["Unchanged<br/>non-numeric data"]
    end
    
    FLOAT --> CHECK_TYPE
    INT --> CHECK_TYPE
    OTHER --> CHECK_TYPE
    
    CHECK_TYPE --> CONVERT_FLOAT
    CHECK_TYPE --> CONVERT_INT
    CHECK_TYPE --> UNCHANGED
    
    CONVERT_FLOAT --> TO_DEVICE
    CONVERT_INT --> TO_DEVICE
    TO_DEVICE --> GPU_TENSOR
```

Sources: [pytorch/pytorch_utils.py:7-16]()

## Model Forward Pass Infrastructure

The `forward()` function provides a standardized interface for running inference across different model architectures and data generators.

### Forward Pass Architecture

```mermaid
graph TD
    subgraph "Input Components"
        MODEL["model<br/>CNN14, ResNet, etc."]
        GENERATOR["generator<br/>DataLoader batches"]
        OPTIONS["Options<br/>return_input, return_target"]
    end
    
    subgraph "forward() Processing"
        DEVICE_DETECT["device = next(model.parameters()).device"]
        BATCH_LOOP["Mini-batch processing loop"]
        MOVE_TO_DEVICE["move_data_to_device(batch_waveform)"]
        MODEL_EVAL["model.eval() + torch.no_grad()"]
        MODEL_FORWARD["batch_output = model(batch_waveform)"]
        COLLECT_OUTPUTS["append_to_dict() for each output"]
    end
    
    subgraph "Output Dictionary"
        AUDIO_NAMES["audio_name: (audios_num,)"]
        CLIPWISE["clipwise_output: (audios_num, classes_num)"]
        SEGMENTWISE["segmentwise_output: (audios_num, segments_num, classes_num)"]
        FRAMEWISE["framewise_output: (audios_num, frames_num, classes_num)"]
        OPTIONAL["Optional: waveform, target"]
    end
    
    MODEL --> DEVICE_DETECT
    GENERATOR --> BATCH_LOOP
    OPTIONS --> COLLECT_OUTPUTS
    
    DEVICE_DETECT --> BATCH_LOOP
    BATCH_LOOP --> MOVE_TO_DEVICE
    MOVE_TO_DEVICE --> MODEL_EVAL
    MODEL_EVAL --> MODEL_FORWARD
    MODEL_FORWARD --> COLLECT_OUTPUTS
    
    COLLECT_OUTPUTS --> AUDIO_NAMES
    COLLECT_OUTPUTS --> CLIPWISE
    COLLECT_OUTPUTS --> SEGMENTWISE
    COLLECT_OUTPUTS --> FRAMEWISE
    COLLECT_OUTPUTS --> OPTIONAL
```

Sources: [pytorch/pytorch_utils.py:41-100]()

## Model Analysis and Profiling Tools

The system includes comprehensive tools for analyzing model complexity and computational requirements.

### Parameter and FLOP Counting

| Function | Purpose | Returns | Use Case |
|----------|---------|---------|----------|
| `count_parameters()` | Count trainable parameters | int | Model size comparison |
| `count_flops()` | Estimate FLOPs for audio input | int | Computational cost analysis |

The FLOP counting system uses PyTorch hooks to measure operations across different layer types:

```mermaid
graph LR
    subgraph "Layer Type Hooks"
        CONV2D_HOOK["conv2d_hook<br/>2D convolutions"]
        CONV1D_HOOK["conv1d_hook<br/>1D convolutions"]
        LINEAR_HOOK["linear_hook<br/>Fully connected"]
        BN_HOOK["bn_hook<br/>Batch normalization"]
        RELU_HOOK["relu_hook<br/>ReLU activations"]
        POOL_HOOKS["pooling2d_hook<br/>pooling1d_hook<br/>Pooling operations"]
    end
    
    subgraph "FLOP Calculation"
        REGISTER_HOOKS["Register hooks on model"]
        FORWARD_PASS["Forward pass with dummy input"]
        COLLECT_FLOPS["Collect FLOPs from all hooks"]
        TOTAL["total_flops = sum(all_lists)"]
    end
    
    subgraph "FLOP Lists"
        LIST_CONV2D["list_conv2d"]
        LIST_CONV1D["list_conv1d"]
        LIST_LINEAR["list_linear"]
        LIST_BN["list_bn"]
        LIST_RELU["list_relu"]
        LIST_POOLING["list_pooling2d + list_pooling1d"]
    end
    
    CONV2D_HOOK --> LIST_CONV2D
    CONV1D_HOOK --> LIST_CONV1D
    LINEAR_HOOK --> LIST_LINEAR
    BN_HOOK --> LIST_BN
    RELU_HOOK --> LIST_RELU
    POOL_HOOKS --> LIST_POOLING
    
    REGISTER_HOOKS --> FORWARD_PASS
    FORWARD_PASS --> COLLECT_FLOPS
    
    LIST_CONV2D --> TOTAL
    LIST_CONV1D --> TOTAL
    LIST_LINEAR --> TOTAL
    LIST_BN --> TOTAL
    LIST_RELU --> TOTAL
    LIST_POOLING --> TOTAL
```

Sources: [pytorch/pytorch_utils.py:140-251]()

## Data Processing Utilities

The utilities provide specialized functions for data augmentation and tensor manipulation required by the audio processing pipeline.

### Data Augmentation Support

The `do_mixup()` function implements the mixup data augmentation technique:

```mermaid
flowchart TD
    subgraph "Mixup Input"
        BATCH_X2["x: (batch_size * 2, ...)<br/>Paired samples"]
        LAMBDA["mixup_lambda: (batch_size * 2,)<br/>Mixing coefficients"]
    end
    
    subgraph "Mixup Process"
        SPLIT_EVEN["x[0::2] - Even indices<br/>(0, 2, 4, ...)"]
        SPLIT_ODD["x[1::2] - Odd indices<br/>(1, 3, 5, ...)"]
        LAMBDA_EVEN["mixup_lambda[0::2]"]
        LAMBDA_ODD["mixup_lambda[1::2]"]
        WEIGHTED_SUM["Weighted combination<br/>even * λ_even + odd * λ_odd"]
    end
    
    subgraph "Output"
        MIXED["out: (batch_size, ...)<br/>Mixed samples"]
    end
    
    BATCH_X2 --> SPLIT_EVEN
    BATCH_X2 --> SPLIT_ODD
    LAMBDA --> LAMBDA_EVEN
    LAMBDA --> LAMBDA_ODD
    
    SPLIT_EVEN --> WEIGHTED_SUM
    SPLIT_ODD --> WEIGHTED_SUM
    LAMBDA_EVEN --> WEIGHTED_SUM
    LAMBDA_ODD --> WEIGHTED_SUM
    
    WEIGHTED_SUM --> MIXED
```

Sources: [pytorch/pytorch_utils.py:18-31]()

### Temporal Processing Functions

| Function | Purpose | Input Shape | Output Shape |
|----------|---------|-------------|--------------|
| `interpolate()` | Upsample time dimension | `(batch, time, classes)` | `(batch, time*ratio, classes)` |
| `pad_framewise_output()` | Pad to target length | `(batch, frames, classes)` | `(batch, target_frames, classes)` |

These functions handle temporal resolution adjustments required for different model architectures and output formats.

Sources: [pytorch/pytorch_utils.py:103-137]()

## Utility Function Integration Map

The following diagram shows how specific utility functions map to their usage contexts within the PANNs codebase:

```mermaid
graph TB
    subgraph "Training Context"
        MAIN_TRAIN["pytorch/main.py train"]
        MIXUP_AUG["Data augmentation<br/>do_mixup()"]
        DEVICE_MGT["Device management<br/>move_data_to_device()"]
    end
    
    subgraph "Inference Context"
        INFERENCE_PY["pytorch/inference.py"]
        FORWARD_FUNC["Batch inference<br/>forward()"]
        PAD_FUNC["Output adjustment<br/>pad_framewise_output()"]
        INTERP_FUNC["Resolution compensation<br/>interpolate()"]
    end
    
    subgraph "Analysis Context"
        MODEL_ANALYSIS["Model comparison"]
        PARAM_COUNT["count_parameters()"]
        FLOP_COUNT["count_flops()"]
    end
    
    subgraph "Supporting Functions"
        APPEND_DICT_FUNC["append_to_dict()"]
        DICT_MANAGEMENT["Output collection"]
    end
    
    MAIN_TRAIN --> MIXUP_AUG
    MAIN_TRAIN --> DEVICE_MGT
    INFERENCE_PY --> FORWARD_FUNC
    FORWARD_FUNC --> PAD_FUNC
    FORWARD_FUNC --> INTERP_FUNC
    FORWARD_FUNC --> APPEND_DICT_FUNC
    APPEND_DICT_FUNC --> DICT_MANAGEMENT
    MODEL_ANALYSIS --> PARAM_COUNT
    MODEL_ANALYSIS --> FLOP_COUNT
```

Sources: [pytorch/pytorch_utils.py:1-251]()