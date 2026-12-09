# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [README.md](README.md)
- [class_labels/VGGSound_class_labels_indices.json](class_labels/VGGSound_class_labels_indices.json)
- [experiment_scripts/train-only-clotho.sh](experiment_scripts/train-only-clotho.sh)
- [pyproject.toml](pyproject.toml)
- [src/laion_clap/evaluate/eval_retrieval_main.py](src/laion_clap/evaluate/eval_retrieval_main.py)
- [src/laion_clap/evaluate/eval_zeroshot_classification.py](src/laion_clap/evaluate/eval_zeroshot_classification.py)
- [src/laion_clap/hook.py](src/laion_clap/hook.py)
- [src/laion_clap/unit_test.py](src/laion_clap/unit_test.py)

</details>



This page introduces the CLAP (Contrastive Language-Audio Pretraining) repository, which provides a framework for learning joint representations of audio and text through contrastive learning. CLAP enables cross-modal understanding between audio and text data, allowing for tasks like zero-shot audio classification, audio-text retrieval, and audio search.

For installation instructions and quick start examples, see [Installation and Quick Start](#1.1). For details on the repository structure, see [Project Structure](#1.2).

## Purpose and Capabilities

CLAP creates a shared embedding space where audio recordings and their textual descriptions are aligned through contrastive learning. This enables extracting latent representations from any audio or text for various applications, including:

- Zero-shot audio classification without training on target datasets
- Cross-modal retrieval (finding audio based on text descriptions and vice versa)
- Audio-audio similarity matching
- Text-based audio search

The model is described in the paper "Large-Scale Contrastive Language-Audio Pretraining with Feature Fusion and Keyword-to-Caption Augmentation", published at IEEE ICASSP 2023.

## System Architecture

```mermaid
graph TD
    subgraph "CLAP_System_Architecture"
        Audio["Audio Input"] --> AudioProcessing["Audio Processing"]
        Text["Text Input"] --> TextProcessing["Text Processing"]
        
        AudioProcessing --> AudioEncoder["AudioEncoder"]
        TextProcessing --> TextEncoder["TextEncoder"]
        
        AudioEncoder --> AudioEmbed["Audio Embedding"]
        TextEncoder --> TextEmbed["Text Embedding"]
        
        AudioEmbed --> EmbeddingSpace["Joint Embedding Space"]
        TextEmbed --> EmbeddingSpace
        
        EmbeddingSpace --> Tasks["Downstream Tasks"]
        Tasks --> ZeroShot["Zero-shot Classification"]
        Tasks --> Retrieval["Cross-modal Retrieval"]
    end
```

CLAP follows a dual-encoder architecture where audio and text inputs are processed through separate encoders and projected into a joint embedding space. The similarity between embeddings is calculated for various downstream tasks.

Sources: [README.md:31-35](), [src/laion_clap/hook.py:1-7]()

## Core Components

The central component of CLAP is the `CLAP_Module` class which serves as the main interface for using the system:

```mermaid
classDiagram
    class CLAP_Module {
        +model
        +model_cfg
        +tokenize
        +enable_fusion
        +__init__(enable_fusion, device, amodel, tmodel)
        +load_ckpt(ckpt, model_id, verbose)
        +get_audio_embedding_from_filelist(x, use_tensor)
        +get_audio_embedding_from_data(x, use_tensor)
        +get_text_embedding(x, tokenizer, use_tensor)
    }
```

The `CLAP_Module` class provides methods for:
- Loading pretrained checkpoints
- Extracting embeddings from audio files
- Extracting embeddings from raw audio data
- Extracting embeddings from text

Sources: [src/laion_clap/hook.py:21-219]()

## Model Variants

CLAP supports several model configurations to accommodate different use cases:

### Audio and Text Encoders

1. **Audio Encoders**:
   - `HTSAT-tiny`: Default smaller audio encoder
   - `HTSAT-base`: Larger audio encoder with better performance
   - `PANN-14`: Alternative audio encoder

2. **Text Encoders**:
   - `roberta`: Default text encoder (RoBERTa)
   - `bert`: Alternative text encoder (BERT)

### Processing Modes

```mermaid
graph TD
    subgraph "CLAP_Processing_Modes"
        AudioInput["Audio Input"] --> LengthCheck{"Length > 10s?"}
        
        LengthCheck -->|"Yes (Non-fusion)"| RandomTrunc["Random Truncation"]
        LengthCheck -->|"Yes (Fusion)"| MultiSegment["Multiple Segments"]
        LengthCheck -->|"No"| Padding["Padding (repeatpad)"]
        
        RandomTrunc --> AudioFeatures["Audio Features"]
        MultiSegment --> FusionMechanism["Feature Fusion"]
        Padding --> AudioFeatures
        
        FusionMechanism --> AudioFeatures
        AudioFeatures --> AudioEmbedding["Audio Embedding"]
    end
```

CLAP offers two main processing modes:

1. **Non-fusion model** (`enable_fusion=False`):
   - Processes fixed-length audio segments (typically 10 seconds)
   - Uses random truncation (`rand_trunc`) for longer audio
   - Default approach for most applications

2. **Fusion model** (`enable_fusion=True`):
   - Handles variable-length audio using a feature fusion mechanism
   - Better for audio files with varying durations

Sources: [src/laion_clap/hook.py:22-59](), [src/laion_clap/hook.py:145-146](), [src/laion_clap/hook.py:183-184]()

## Pretrained Models

CLAP provides multiple pretrained models optimized for different use cases:

| Model Name | Description | Best For |
|------------|-------------|----------|
| 630k-audioset-best.pt | General audio model | Audio less than 10 seconds |
| 630k-audioset-fusion-best.pt | General audio with fusion | Variable-length audio |
| music_audioset_epoch_15_esc_90.14.pt | Music-focused model | Music classification/retrieval |
| music_speech_epoch_15_esc_89.25.pt | Music and speech model | Music and speech tasks |
| music_speech_audioset_epoch_15_esc_89.98.pt | Combined model | General audio understanding |

These models can be loaded using the `load_ckpt()` method, which automatically downloads the appropriate checkpoint if not provided.

Sources: [README.md:112-148](), [src/laion_clap/hook.py:75-119]()

## Basic Usage

Here's a basic example of using CLAP to extract embeddings from audio and text:

```python
import laion_clap
import librosa

# Initialize model (non-fusion variant)
model = laion_clap.CLAP_Module(enable_fusion=False)
model.load_ckpt()  # Load default pre-trained checkpoint

# Get audio embeddings from files
audio_files = ['/path/to/audio1.wav', '/path/to/audio2.wav']
audio_embed = model.get_audio_embedding_from_filelist(audio_files)

# Get audio embeddings from audio data
audio_data, _ = librosa.load('/path/to/audio.wav', sr=48000)  # sample rate should be 48000
audio_data = audio_data.reshape(1, -1)  # Shape: (batch_size, time)
audio_embed = model.get_audio_embedding_from_data(audio_data)

# Get text embeddings
text_data = ["piano music", "dog barking"] 
text_embed = model.get_text_embedding(text_data)
```

Sources: [README.md:47-110](), [src/laion_clap/unit_test.py:22-69]()

## Evaluation Methods

CLAP supports multiple evaluation approaches:

### Zero-shot Classification

```mermaid
graph TD
    subgraph "Zero_Shot_Classification_Flow"
        AudioInput["Audio Input"] --> AudioFeatures["model.get_audio_embedding"]
        ClassNames["Class Names"] --> TextPrompts["Text Prompts (This is a sound of...)"]
        TextPrompts --> TextFeatures["model.get_text_embedding"]
        
        AudioFeatures --> Similarity["Cosine Similarity"]
        TextFeatures --> Similarity
        
        Similarity --> Ranking["Ranking"]
        Ranking --> Metrics["Performance Metrics"]
        Metrics --> MeanRank["mean_rank"]
        Metrics --> RecallAtK["R@k (k=1,5,10)"]
        Metrics --> MAP["mAP@10"]
    end
```

Zero-shot classification uses text prompts like "This is a sound of [class_name]" to classify audio without training on the target dataset. Performance is measured with metrics like mean rank, recall@k, and mAP@10.

### Retrieval Evaluation

The retrieval evaluation measures how well the model retrieves matching audio-text pairs, computing metrics for both audio-to-text and text-to-audio retrieval.

Sources: [src/laion_clap/evaluate/eval_zeroshot_classification.py:28-93](), [README.md:197-250]()

## Supported Datasets

CLAP has been trained and evaluated on multiple audio datasets:

1. **Training Datasets**:
   - LAION-Audio-630K
   - AudioSet
   - Music and speech collections

2. **Evaluation Datasets**:
   - ESC-50 (environmental sounds)
   - Clotho (audio captions)
   - AudioCaps (audio captions)
   - GTZAN (music genres)

The repository includes class label mappings for these datasets to enable zero-shot classification and other tasks.

Sources: [README.md:168-196](), [class_labels/VGGSound_class_labels_indices.json:1-308]()

## Dependencies and Requirements

CLAP is implemented in PyTorch and requires the following key dependencies:

- PyTorch (>=1.11.0)
- Librosa (for audio processing)
- Transformers (for text encoding)
- Torchlibrosa (for audio feature extraction)
- Webdataset (for dataset loading)

A complete list of dependencies can be found in the project's `pyproject.toml` file.

Sources: [pyproject.toml:23-41]()

This overview provides a comprehensive introduction to the CLAP system. For more detailed information about specific components, refer to the other pages in this documentation.

---

# Page: Installation and Quick Start

# Installation and Quick Start

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [experiment_scripts/train-only-clotho.sh](experiment_scripts/train-only-clotho.sh)
- [pyproject.toml](pyproject.toml)
- [src/laion_clap/hook.py](src/laion_clap/hook.py)
- [src/laion_clap/unit_test.py](src/laion_clap/unit_test.py)

</details>



This document provides instructions for installing the CLAP (Contrastive Language-Audio Pretraining) model and demonstrates basic usage to help users get started quickly. For detailed information about the CLAP core module itself, refer to [CLAP Core Module](#2).

## 1. Installation Options

There are two primary ways to install CLAP: via pip (recommended for most users) or from source (for development or customization).

### 1.1 PyPI Installation (Recommended)

The easiest way to install CLAP is through PyPI:

```bash
pip install laion-clap
```

This installs the latest stable version of the package along with all required dependencies.

### 1.2 Installation from Source

For development, customization, or accessing the latest unreleased features, you can install CLAP from source:

```bash
# Create a conda environment
conda create env -n clap python=3.10
conda activate clap

# Clone the repository
git clone https://github.com/LAION-AI/CLAP.git
cd CLAP

# Install PyTorch (version used in development)
pip install torch==1.11.0+cu113 torchvision==0.12.0+cu113 torchaudio==0.11.0+cu113 -f https://download.pytorch.org/whl/torch_stable.html

# Install requirements
pip install -r requirements.txt
```

Sources: [README.md:157-167](), [README.md:38-41](), [pyproject.toml:1-54]()

## 2. CLAP Module

The main interface to the CLAP system is through the `CLAP_Module` class, which provides methods for extracting embeddings from audio and text.

```mermaid
classDiagram
    class "CLAP_Module" {
        +__init__(enable_fusion, device, amodel, tmodel)
        +load_ckpt(ckpt, model_id)
        +get_audio_embedding_from_filelist(x, use_tensor)
        +get_audio_embedding_from_data(x, use_tensor)
        +get_text_embedding(x, tokenizer, use_tensor)
    }
    "CLAP_Module" --> "Audio Encoder"
    "CLAP_Module" --> "Text Encoder"
    "Audio Encoder" --> "HTSAT-tiny/base"
    "Audio Encoder" --> "PANN-14"
    "Text Encoder" --> "RoBERTa"
    "Text Encoder" --> "BERT"
```

### 2.1 Module Initialization

When initializing the CLAP module, you can configure:

- `enable_fusion`: Whether to use the feature fusion mechanism (default: False)
- `device`: Computation device (auto-detected if not specified)
- `amodel`: Audio encoder model (default: 'HTSAT-tiny')
- `tmodel`: Text encoder model (default: 'roberta')

```python
import laion_clap

# Initialize non-fusion model
model = laion_clap.CLAP_Module(enable_fusion=False)

# or initialize fusion model
model = laion_clap.CLAP_Module(enable_fusion=True)

# Explicitly set device and model types
model = laion_clap.CLAP_Module(
    enable_fusion=False,
    device='cuda:0', 
    amodel='HTSAT-tiny',
    tmodel='roberta'
)
```

Sources: [src/laion_clap/hook.py:21-63](), [README.md:62-62]()

### 2.2 Loading Pretrained Checkpoints

After initializing the model, you need to load a pretrained checkpoint:

```python
# Load the default checkpoint (will download if not present)
model.load_ckpt()

# Load a specific checkpoint file
model.load_ckpt(ckpt='path/to/checkpoint.pt')

# Load a specific predefined model by ID
model.load_ckpt(model_id=1)  # 630k+audioset non-fusion model
```

Available Model IDs:
- `0`: 630k non-fusion model
- `1`: 630k+audioset non-fusion model (default for non-fusion)
- `2`: 630k fusion model
- `3`: 630k+audioset fusion model (default for fusion)

For specialized tasks, specialized models are available:
- General audio (<10s): 630k-audioset-best.pt or 630k-best.pt
- Variable-length audio: 630k-audioset-fusion-best.pt or 630k-fusion-best.pt
- Music: music_audioset_epoch_15_esc_90.14.pt
- Music and speech: music_speech_epoch_15_esc_89.25.pt
- Speech, music, and general audio: music_speech_audioset_epoch_15_esc_89.98.pt

For larger models, use:
```python
model = laion_clap.CLAP_Module(enable_fusion=False, amodel='HTSAT-base')
model.load_ckpt('checkpoint_path/checkpoint_name.pt')
```

Sources: [src/laion_clap/hook.py:75-119](), [README.md:112-147]()

## 3. Quick Start Usage

The CLAP module provides three main methods for extracting embeddings:
1. `get_audio_embedding_from_filelist`: Extract embeddings from audio files
2. `get_audio_embedding_from_data`: Extract embeddings from audio data in memory
3. `get_text_embedding`: Extract embeddings from text data

```mermaid
flowchart TD
    subgraph "CLAP Embedding Workflow"
        Init["Initialize CLAP_Module"] --> LoadCkpt["Load Checkpoint"]
        
        LoadCkpt --> AudioFile["Audio File Path List"]
        LoadCkpt --> AudioData["Audio Data Array"]
        LoadCkpt --> TextData["Text List"]
        
        AudioFile --> GetAudioEmbedFile["get_audio_embedding_from_filelist()"]
        AudioData --> GetAudioEmbedData["get_audio_embedding_from_data()"]
        TextData --> GetTextEmbed["get_text_embedding()"]
        
        GetAudioEmbedFile --> AudioEmbeddings["Audio Embeddings"]
        GetAudioEmbedData --> AudioEmbeddings
        GetTextEmbed --> TextEmbeddings["Text Embeddings"]
        
        AudioEmbeddings --> Compare["Compare Embeddings\n(Cosine Similarity)"]
        TextEmbeddings --> Compare
    end
```

### 3.1 Extracting Audio Embeddings from Files

```python
import laion_clap

# Initialize and load model
model = laion_clap.CLAP_Module(enable_fusion=False)
model.load_ckpt()

# Get embeddings from audio files
audio_files = [
    '/path/to/audio1.wav',
    '/path/to/audio2.wav'
]
audio_embed = model.get_audio_embedding_from_filelist(x=audio_files, use_tensor=False)
print(audio_embed.shape)  # (2, embedding_dim)

# Get embeddings as tensors (preserves gradients)
audio_embed_tensor = model.get_audio_embedding_from_filelist(x=audio_files, use_tensor=True)
```

Sources: [README.md:64-72](), [README.md:82-88](), [src/laion_clap/hook.py:121-155](), [src/laion_clap/unit_test.py:26-33](), [src/laion_clap/unit_test.py:42-49]()

### 3.2 Extracting Audio Embeddings from Data

```python
import laion_clap
import librosa
import numpy as np
import torch

# Define quantization functions (for better audio quality)
def int16_to_float32(x):
    return (x / 32767.0).astype(np.float32)

def float32_to_int16(x):
    x = np.clip(x, a_min=-1., a_max=1.)
    return (x * 32767.).astype(np.int16)

# Initialize and load model
model = laion_clap.CLAP_Module(enable_fusion=False)
model.load_ckpt()

# Load audio data with librosa (48kHz sample rate is required)
audio_data, _ = librosa.load('/path/to/audio.wav', sr=48000)
audio_data = audio_data.reshape(1, -1)  # Shape: (1, time_steps)

# Get embeddings from numpy array
audio_embed = model.get_audio_embedding_from_data(x=audio_data, use_tensor=False)
print(audio_embed.shape)  # (1, embedding_dim)

# Get embeddings from torch tensor (preserves gradients)
audio_data_tensor = torch.from_numpy(int16_to_float32(float32_to_int16(audio_data))).float()
audio_embed_tensor = model.get_audio_embedding_from_data(x=audio_data_tensor, use_tensor=True)
```

Sources: [README.md:74-80](), [README.md:90-96](), [src/laion_clap/hook.py:158-192](), [src/laion_clap/unit_test.py:35-40](), [src/laion_clap/unit_test.py:51-57]()

### 3.3 Extracting Text Embeddings

```python
import laion_clap

# Initialize and load model
model = laion_clap.CLAP_Module(enable_fusion=False)
model.load_ckpt()

# Get embeddings from text
text_data = ["I love the contrastive learning", "I love the pretrain model"]
text_embed = model.get_text_embedding(text_data, use_tensor=False)
print(text_embed.shape)  # (2, embedding_dim)

# Get embeddings as tensors (preserves gradients)
text_embed_tensor = model.get_text_embedding(text_data, use_tensor=True)
```

Sources: [README.md:98-108](), [src/laion_clap/hook.py:194-218](), [src/laion_clap/unit_test.py:59-69]()

## 4. Complete Example

Here's a complete example demonstrating how to extract and compare audio and text embeddings:

```python
import laion_clap
import numpy as np
import librosa

# Initialize and load model
model = laion_clap.CLAP_Module(enable_fusion=False)
model.load_ckpt()

# Get audio embeddings from files
audio_files = ['/path/to/dog_barking.wav', '/path/to/piano_music.wav']
audio_embed = model.get_audio_embedding_from_filelist(x=audio_files, use_tensor=False)

# Get text embeddings for comparison
text_data = ["A dog barking loudly", "Piano music playing softly"]
text_embed = model.get_text_embedding(text_data, use_tensor=False)

# Compute similarity scores (dot product)
similarity = audio_embed @ text_embed.T
print(similarity)
```

Expected output would show higher similarity between matching pairs (dog barking audio with dog barking text, etc.)

Sources: [README.md:45-110]()

## 5. Zero-shot Classification Example

CLAP can be used for zero-shot audio classification with no additional training:

```python
import laion_clap
import glob
import json
import torch
import numpy as np

# Initialize and load model
model = laion_clap.CLAP_Module(enable_fusion=False)
model.load_ckpt()

# Load audio files and class labels
audio_files = ['/path/to/audio1.wav', '/path/to/audio2.wav']
classes = ["dog barking", "piano music", "helicopter", "rainfall", "crowd noise"]

# Create text prompts for each class
text_prompts = ["This is a sound of " + cls for cls in classes]

# Get embeddings
audio_embed = model.get_audio_embedding_from_filelist(x=audio_files)
text_embed = model.get_text_embedding(text_prompts)

# Calculate similarities and get top predictions
similarity = audio_embed @ text_embed.T
predictions = np.argmax(similarity, axis=1)

# Map predictions back to class names
predicted_classes = [classes[pred] for pred in predictions]
print(predicted_classes)
```

For a complete ESC-50 dataset evaluation example, refer to the README.

Sources: [README.md:197-250]()

## 6. Dependencies

The following dependencies are required when installing CLAP:

| Category | Dependencies |
|----------|--------------|
| Core | numpy, torch, torchaudio, torchvision |
| Audio Processing | librosa, torchlibrosa, soundfile |
| Text Processing | transformers, ftfy, regex |
| Data Handling | webdataset, pandas, h5py |
| Utilities | wget, tqdm, progressbar |
| Machine Learning | scikit-learn, scipy |

For a complete list, refer to the pyproject.toml file.

Sources: [pyproject.toml:23-41]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [experiment_scripts/esc50_api.py](experiment_scripts/esc50_api.py)
- [experiment_scripts/train-only-clotho.sh](experiment_scripts/train-only-clotho.sh)
- [pyproject.toml](pyproject.toml)
- [src/laion_clap/hook.py](src/laion_clap/hook.py)
- [src/laion_clap/unit_test.py](src/laion_clap/unit_test.py)
- [src/tests/__init__.py](src/tests/__init__.py)
- [src/tests/check_ckpt.py](src/tests/check_ckpt.py)
- [src/tests/check_tars.py](src/tests/check_tars.py)
- [src/tests/data_loader_test.py](src/tests/data_loader_test.py)

</details>



This document provides a comprehensive overview of the LAION-AI/CLAP repository structure, explaining how the main modules are organized and how they relate to each other. For detailed information about installing and running CLAP, see [Installation and Quick Start](#1.1), and for more details about the core CLAP module itself, see [CLAP Core Module](#2).

## Repository Overview

The CLAP (Contrastive Language-Audio Pretraining) repository implements a system for learning joint representations of audio and text through contrastive learning. At a high level, the repository is organized into several key components:

```mermaid
graph TD
    subgraph "Repository Structure"
        Root["CLAP Repository"]
        Source["src/"]
        ExperimentScripts["experiment_scripts/"]
        Tests["src/tests/"]
        Assets["assets/"]
        
        Root --> Source
        Root --> ExperimentScripts
        Root --> Tests
        Root --> Assets
        
        Source --> CLAPModule["laion_clap/"]
        CLAPModule --> Core["clap_module/"]
        CLAPModule --> Training["training/"]
        CLAPModule --> Evaluation["evaluation/"]
        CLAPModule --> Utils["utils/"]
        CLAPModule --> Hook["hook.py"]
    end
```

Sources: [README.md](), [.gitignore](), [pyproject.toml]()

### Key Directories

The repository follows this overall structure:

| Directory | Purpose |
|-----------|---------|
| `src/laion_clap/` | Core Python package containing the main CLAP implementation |
| `src/laion_clap/clap_module/` | Implementation of the core CLAP model including encoders |
| `src/laion_clap/training/` | Training pipeline including data loading and processing |
| `src/laion_clap/evaluation/` | Evaluation methods for different metrics |
| `experiment_scripts/` | Scripts for training, fine-tuning and evaluation |
| `src/tests/` | Test files for verifying functionality |
| `assets/` | Images and other assets for documentation |

Sources: [README.md](), [pyproject.toml](), [src/laion_clap/hook.py]()

## Core Implementation Structure

The central component of the CLAP repository is the `CLAP_Module` class, which provides the main interface for using the model. This diagram shows the architecture of this core component:

```mermaid
graph TD
    subgraph "CLAP Core Implementation"
        Hook["hook.py: CLAP_Module"]
        Factory["clap_module/factory.py"]
        Model["clap_module/model.py"]
        AudioEncoders["Audio Encoders (HTSAT, PANN)"]
        TextEncoders["Text Encoders (RoBERTa, BERT)"]
        
        Hook --> Factory
        Factory --> Model
        Model --> AudioEncoders
        Model --> TextEncoders
        
        Hook -- "get_audio_embedding_from_filelist()" --> AudioProcess["training/data.py: get_audio_features()"]
        Hook -- "get_audio_embedding_from_data()" --> AudioProcess
        Hook -- "get_text_embedding()" --> TextProcess["Text Processing (tokenize)"]
        Hook -- "load_ckpt()" --> Checkpoint["Checkpoint Loading"]
    end
```

Sources: [src/laion_clap/hook.py:21-218]()

The `CLAP_Module` class defined in `hook.py` serves as the main entry point for users. It provides methods for:
- Loading pretrained checkpoints (`load_ckpt()`)
- Extracting audio embeddings from file lists (`get_audio_embedding_from_filelist()`)
- Extracting audio embeddings from data arrays (`get_audio_embedding_from_data()`)
- Extracting text embeddings from text (`get_text_embedding()`)

Sources: [src/laion_clap/hook.py:21-218](), [src/laion_clap/unit_test.py:23-69]()

## Data Flow and Processing

The following diagram illustrates how data flows through the CLAP system during audio and text processing:

```mermaid
graph LR
    subgraph "Data Flow"
        AudioFiles["Audio Files"] --> AudioReader["librosa.load()"]
        AudioReader --> Quantize["Quantization: int16_to_float32/float32_to_int16"]
        Quantize --> AudioFeatures["get_audio_features()"]
        AudioFeatures --> AudioEmbed["model.get_audio_embedding()"]
        
        Text["Text Strings"] --> Tokenizer["RobertaTokenizer"]
        Tokenizer --> TextEmbed["model.get_text_embedding()"]
    end
```

Sources: [src/laion_clap/hook.py:121-218](), [src/laion_clap/unit_test.py:15-69]()

The audio processing involves:
1. Loading audio using `librosa.load()` at 48kHz sample rate
2. Quantizing the audio waveform (converting to int16 and back to float32)
3. Extracting audio features with options for truncating and filling
4. Generating embeddings using the model's audio encoder

Text processing is simpler and involves tokenization using RoBERTa tokenizer before embedding.

Sources: [src/laion_clap/hook.py:121-218](), [src/laion_clap/unit_test.py:15-69]()

## Module Integration and Relationships

This diagram shows how the different modules in the repository interact with each other:

```mermaid
graph TD
    subgraph "Module Integration"
        CLAP_Module["CLAP_Module (hook.py)"] --> ModelCreation["create_model() (factory.py)"]
        ModelCreation --> CLAPModel["CLAP Model (model.py)"]
        
        CLAPModel --> AudioEncoder["Audio Encoder: HTSAT-tiny/base, PANN-14"]
        CLAPModel --> TextEncoder["Text Encoder: RoBERTa, BERT"]
        
        CLAP_Module --> DataProcessing["Data Processing (training/data.py)"]
        DataProcessing --> AudioFeatures["get_audio_features()"]
        
        CLAP_Module --> Tokenization["Tokenization (RobertaTokenizer)"]
    end
```

Sources: [src/laion_clap/hook.py:22-64](), [src/laion_clap/unit_test.py:23-69]()

The integration flow starts with the `CLAP_Module` class creating a model using `create_model()` from the factory module. The model can have different audio encoders (HTSAT-tiny, HTSAT-base, PANN-14) and text encoders (RoBERTa, BERT). The `CLAP_Module` also handles data processing through functions like `get_audio_features()` and tokenization through `RobertaTokenizer`.

Sources: [src/laion_clap/hook.py:22-64](), [src/laion_clap/hook.py:74-120]()

## Configuration and Options

The CLAP system supports various configuration options, particularly for model creation:

```mermaid
graph TB
    subgraph "Configuration Options"
        Init["CLAP_Module.__init__()"] -- "Parameters" --> Configs
        
        Configs --> EnableFusion["enable_fusion: bool"]
        Configs --> Device["device: str"]
        Configs --> AudioModel["amodel: str (HTSAT-tiny, HTSAT-base, PANN-14)"]
        Configs --> TextModel["tmodel: str (roberta, bert)"]
        
        Init -- "Creates" --> Model["CLAP Model"]
        Model -- "with or without" --> FusionType["fusion_type (e.g., 'aff_2d')"]
    end
```

Sources: [src/laion_clap/hook.py:22-64]()

The main configuration options include:
- `enable_fusion`: Whether to use the fusion mechanism for variable-length audio
- `device`: CPU or GPU device to use
- `amodel`: Audio encoder model (HTSAT-tiny, HTSAT-base, PANN-14)
- `tmodel`: Text encoder model (roberta, bert)
- `fusion_type`: Type of fusion to use if fusion is enabled (e.g., 'aff_2d')

Sources: [src/laion_clap/hook.py:22-64](), [README.md:62-122]()

## Experiment Scripts Organization

The repository includes various experiment scripts for training, evaluation, and fine-tuning:

```mermaid
graph TD
    subgraph "Experiment Scripts"
        Scripts["experiment_scripts/"] --> Training["Training Scripts"]
        Scripts --> Evaluation["Evaluation Scripts"]
        Scripts --> Finetuning["Fine-tuning Scripts"]
        
        Training --> TrainClotho["train-only-clotho.sh"]
        
        Evaluation --> ESC50["esc50_api.py: Zero-shot Audio Classification"]
        
        Finetuning --> ESCTuning["ESC-50 Fine-tuning"]
        Finetuning --> FSDTuning["FSD50K Fine-tuning"]
    end
```

Sources: [README.md:176-185](), [experiment_scripts/train-only-clotho.sh:1-28](), [experiment_scripts/esc50_api.py:1-48]()

The experiment scripts provide examples for:
- Training CLAP models on specific datasets (e.g., Clotho)
- Evaluating models using zero-shot classification on datasets like ESC-50
- Fine-tuning pretrained models on downstream tasks

Sources: [experiment_scripts/train-only-clotho.sh:1-28](), [experiment_scripts/esc50_api.py:1-48]()

## Package Distribution

The repository is distributed as a PyPI package `laion_clap`:

```mermaid
graph LR
    subgraph "Package Distribution"
        PyProject["pyproject.toml"] --> PackageConfig["Package Configuration"]
        PackageConfig --> PackageName["Name: laion_clap"]
        PackageConfig --> Version["Version: 1.1.4"]
        PackageConfig --> Authors["Authors: Ke Chen, Yusong Wu, Tianyu Zhang, Yuchen Hui"]
        PackageConfig --> Dependencies["Dependencies: numpy, soundfile, librosa, etc."]
    end
```

Sources: [pyproject.toml:1-54]()

The PyPI package provides an easy way to install and use CLAP. The package includes the core CLAP module, utilities for audio and text processing, and pretrained model loading capabilities.

Sources: [pyproject.toml:1-54](), [README.md:37-45]()

## Testing Infrastructure

The repository includes various test files for verifying functionality:

```mermaid
graph TD
    subgraph "Testing Infrastructure"
        Tests["src/tests/"] --> UnitTests["Unit Tests"]
        Tests --> DataTests["Data Loading Tests"]
        Tests --> CheckpointTests["Checkpoint Tests"]
        
        UnitTests --> APITest["unit_test.py: Tests CLAP API Functions"]
        DataTests --> DataLoaderTest["data_loader_test.py: Tests Data Loading"]
        DataTests --> TarTest["check_tars.py: Tests WebDataset Tars"]
        CheckpointTests --> CkptTest["check_ckpt.py: Tests Model Checkpoints"]
    end
```

Sources: [src/laion_clap/unit_test.py:1-76](), [src/tests/data_loader_test.py:1-61](), [src/tests/check_tars.py:1-121](), [src/tests/check_ckpt.py:1-802]()

The testing infrastructure includes:
- Unit tests for the CLAP API functions
- Tests for data loading from WebDataset
- Tests for checkpoint loading and weight differences
- Tests for specific functionality like tar file handling

Sources: [src/laion_clap/unit_test.py:1-76](), [src/tests/data_loader_test.py:1-61](), [src/tests/check_tars.py:1-121](), [src/tests/check_ckpt.py:1-802]()

## Project Dependencies

The CLAP project relies on several key dependencies:

| Category | Dependencies |
|----------|-------------|
| Audio Processing | librosa, soundfile, torchlibrosa |
| Data Loading | webdataset, h5py |
| Text Processing | transformers, regex, ftfy |
| Machine Learning | torch, numpy, scikit-learn |
| Utilities | tqdm, wandb, wget, progressbar |

Sources: [pyproject.toml:23-42](), [README.md:159-167]()

The dependencies are categorized into audio processing libraries for handling audio files, data loading libraries for efficient dataset management, text processing libraries for tokenization and processing, machine learning frameworks for model implementation, and utility libraries for various helper functions.

Sources: [pyproject.toml:23-42](), [README.md:159-167]()

---

# Page: CLAP Core Module

# CLAP Core Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [experiment_scripts/train-only-clotho.sh](experiment_scripts/train-only-clotho.sh)
- [pyproject.toml](pyproject.toml)
- [src/laion_clap/clap_module/factory.py](src/laion_clap/clap_module/factory.py)
- [src/laion_clap/hook.py](src/laion_clap/hook.py)
- [src/laion_clap/unit_test.py](src/laion_clap/unit_test.py)

</details>



The CLAP Core Module provides the fundamental functionality for extracting embeddings from audio and text using the Contrastive Language-Audio Pretraining (CLAP) model. This module serves as the central component of the CLAP system, enabling applications such as audio classification, audio-text retrieval, and zero-shot classification.

For information about using these embeddings for training, see [Training System](#3). For evaluation methods, see [Evaluation System](#4).

## Architecture Overview

The CLAP Core Module is built around the `CLAP_Module` class which serves as the main interface for initializing models, loading pre-trained weights, and extracting embeddings.

```mermaid
graph TD
    subgraph "CLAP_Module Class Structure"
        CLAP_Module["CLAP_Module"]
        CLAP_Module --> Model["CLAP Model"]
        
        Model --> AudioEncoder["Audio Encoder"]
        Model --> TextEncoder["Text Encoder"]
        
        AudioEncoder --> HTSAT["HTSAT-tiny/base"]
        AudioEncoder --> PANN["PANN-14"]
        
        TextEncoder --> Roberta["RoBERTa"]
        TextEncoder --> BERT["BERT"]
        
        CLAP_Module --> AudioEmbedFile["get_audio_embedding_from_filelist()"]
        CLAP_Module --> AudioEmbedData["get_audio_embedding_from_data()"]
        CLAP_Module --> TextEmbed["get_text_embedding()"]
        CLAP_Module --> LoadCkpt["load_ckpt()"]
    end
```

Sources: [src/laion_clap/hook.py:21-219](), [README.md:62-108]()

## Initialization and Configuration

The `CLAP_Module` class is initialized with several parameters that determine the model configuration:

```mermaid
graph LR
    subgraph "CLAP_Module Initialization"
        Init["CLAP_Module.__init__()"]
        Init --> Fusion["enable_fusion: bool"]
        Init --> Device["device: str"]
        Init --> AModel["amodel: str"]
        Init --> TModel["tmodel: str"]
        
        Fusion --> CreateModel["create_model()"]
        Device --> CreateModel
        AModel --> CreateModel
        TModel --> CreateModel
        
        CreateModel --> ModelObj["CLAP Model Object"]
    end
```

Sources: [src/laion_clap/hook.py:22-63](), [src/laion_clap/clap_module/factory.py:73-142]()

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `enable_fusion` | When true, creates a fusion CLAP model that can handle variable-length audio | `False` |
| `device` | Device to run the model on (automatically detects if not specified) | `None` |
| `amodel` | Audio encoder architecture | `'HTSAT-tiny'` |
| `tmodel` | Text encoder architecture | `'roberta'` |

Example initialization:
```python
import laion_clap

# Basic model
model = laion_clap.CLAP_Module(enable_fusion=False)

# Fusion model with custom encoder
model = laion_clap.CLAP_Module(enable_fusion=True, amodel='HTSAT-base')
```

Sources: [README.md:62-64](), [src/laion_clap/hook.py:22-63](), [src/laion_clap/unit_test.py:23]()

## Loading Pre-trained Models

The `load_ckpt` method loads pre-trained weights into the model. It can either load a specific checkpoint file or download one of the default pre-trained models:

```python
# Load the default pre-trained checkpoint
model.load_ckpt()

# Load a specific checkpoint
model.load_ckpt('path/to/checkpoint.pt')

# Load a specific model by ID
model.load_ckpt(model_id=1)  # 630k+audioset non-fusion model
```

The available model IDs are:

| ID | Model | Description |
|----|-------|-------------|
| 0 | 630k-best.pt | 630k non-fusion model |
| 1 | 630k-audioset-best.pt | 630k+audioset non-fusion model (default for non-fusion) |
| 2 | 630k-fusion-best.pt | 630k fusion model |
| 3 | 630k-audioset-fusion-best.pt | 630k+audioset fusion model (default for fusion) |

Additional specialized models are available for music, speech, and general audio tasks:

- `music_audioset_epoch_15_esc_90.14.pt` - For music tasks
- `music_speech_epoch_15_esc_89.25.pt` - For music and speech tasks
- `music_speech_audioset_epoch_15_esc_89.98.pt` - For speech, music, and general audio

Sources: [src/laion_clap/hook.py:75-119](), [README.md:112-147]()

## Audio Embedding

The CLAP Core Module provides two methods for extracting audio embeddings:

### 1. From Audio Files

The `get_audio_embedding_from_filelist` method extracts embeddings from a list of audio file paths:

```mermaid
graph TD
    subgraph "Audio Embedding from Files"
        Start["get_audio_embedding_from_filelist(x, use_tensor)"]
        Start --> Loop["For each file path"]
        Loop --> Load["librosa.load(file, sr=48000)"]
        Load --> Quantize["Quantize waveform"]
        Quantize --> Features["get_audio_features()"]
        Features --> ModelEmbed["model.get_audio_embedding()"]
        ModelEmbed --> Return["Return embeddings"]
    end
```

```python
# Get embeddings from audio files (returns numpy array)
audio_files = ['/path/to/audio1.wav', '/path/to/audio2.wav']
embeddings = model.get_audio_embedding_from_filelist(audio_files)

# Get embeddings as PyTorch tensor (preserves gradients)
embeddings_tensor = model.get_audio_embedding_from_filelist(audio_files, use_tensor=True)
```

Sources: [src/laion_clap/hook.py:121-155](), [README.md:65-72](), [src/laion_clap/unit_test.py:27-33]()

### 2. From Audio Data

The `get_audio_embedding_from_data` method extracts embeddings from audio waveform data:

```mermaid
graph TD
    subgraph "Audio Embedding from Data"
        Start["get_audio_embedding_from_data(x, use_tensor)"]
        Start --> Check["Is use_tensor=False?"]
        Check -->|Yes| Quantize["Quantize waveform"]
        Check -->|No| SkipQ["Skip quantization to preserve gradients"]
        Quantize --> Features["get_audio_features()"]
        SkipQ --> Features
        Features --> ModelEmbed["model.get_audio_embedding()"]
        ModelEmbed --> Return["Return embeddings"]
    end
```

```python
# Load audio data with librosa
audio_data, _ = librosa.load('/path/to/audio.wav', sr=48000)
audio_data = audio_data.reshape(1, -1)  # Make it (1,T) or (N,T)

# Get embeddings from audio data (returns numpy array)
embeddings = model.get_audio_embedding_from_data(audio_data)

# For preserving gradients with PyTorch tensor input
import torch
audio_tensor = torch.from_numpy(audio_data).float()
embeddings_tensor = model.get_audio_embedding_from_data(audio_tensor, use_tensor=True)
```

Sources: [src/laion_clap/hook.py:158-192](), [README.md:74-96](), [src/laion_clap/unit_test.py:35-57]()

## Text Embedding

The `get_text_embedding` method extracts embeddings from text strings:

```mermaid
graph TD
    subgraph "Text Embedding Process"
        Start["get_text_embedding(x, tokenizer, use_tensor)"]
        Start --> CheckTokenizer["Is tokenizer provided?"]
        CheckTokenizer -->|Yes| CustomTokenize["tokenizer(x)"]
        CheckTokenizer -->|No| DefaultTokenize["self.tokenizer(x)"]
        CustomTokenize --> ModelEmbed["model.get_text_embedding()"]
        DefaultTokenize --> ModelEmbed
        ModelEmbed --> Return["Return embeddings"]
    end
```

```python
# Get text embeddings (returns numpy array)
texts = ["This is a sound of birds", "This is a sound of cars"]
text_embeddings = model.get_text_embedding(texts)

# Get embeddings as PyTorch tensor (preserves gradients)
text_embeddings_tensor = model.get_text_embedding(texts, use_tensor=True)
```

Sources: [src/laion_clap/hook.py:194-218](), [README.md:98-108](), [src/laion_clap/unit_test.py:59-69]()

## Model Variants

CLAP supports several model variants through different configurations:

### Fusion vs. Non-Fusion Models

- **Non-Fusion Models**: Handle fixed-length audio (default)
- **Fusion Models**: Handle variable-length audio through a feature fusion mechanism

### Audio Encoders

- **HTSAT-tiny**: Default, smaller model with lower resource requirements
- **HTSAT-base**: Larger model with better performance
- **PANN-14**: Alternative audio encoder based on PANNs architecture

### Text Encoders

- **RoBERTa**: Default text encoder
- **BERT**: Alternative text encoder

Example of initializing different model variants:

```python
# Default model (HTSAT-tiny + RoBERTa, non-fusion)
model = laion_clap.CLAP_Module()

# Fusion model with HTSAT-base audio encoder
model = laion_clap.CLAP_Module(enable_fusion=True, amodel='HTSAT-base')

# Non-fusion model with BERT text encoder
model = laion_clap.CLAP_Module(enable_fusion=False, tmodel='bert')
```

Sources: [src/laion_clap/hook.py:22-63](), [README.md:112-147]()

## Integration with Other Systems

The CLAP Core Module integrates with other parts of the CLAP system:

```mermaid
graph TD
    subgraph "System Integration"
        Core["CLAP Core Module"]
        Train["Training System"]
        Eval["Evaluation System"]
        Data["Data Processing"]
        
        Core --> Train
        Core --> Eval
        
        Train --> |Uses embeddings for| ContrastiveLoss["Contrastive Loss"]
        Eval --> |Uses embeddings for| ZeroShot["Zero-shot Classification"]
        Eval --> |Uses embeddings for| Retrieval["Audio-Text Retrieval"]
        Eval --> |Uses embeddings for| LinearProbe["Linear Probe Evaluation"]
        
        Data --> |Provides data to| Train
        Data --> |Provides data to| Eval
    end
```

Sources: [README.md:11-14](), [README.md:31-36]()

## Usage Examples

Basic usage example for extracting embeddings:

```python
import laion_clap
import librosa
import torch
import numpy as np

# Initialize model
model = laion_clap.CLAP_Module(enable_fusion=False)
model.load_ckpt()  # download the default pretrained checkpoint

# Get audio embeddings from files
audio_files = ['/path/to/audio1.wav', '/path/to/audio2.wav']
audio_embed = model.get_audio_embedding_from_filelist(audio_files)

# Get text embeddings
texts = ["Sound of a barking dog", "Sound of a car engine"]
text_embed = model.get_text_embedding(texts)

# Compute similarity between audio and text
similarity = audio_embed @ text_embed.T  # Matrix multiplication
```

For additional usage examples, including zero-shot classification, refer to the README file [README.md:197-259]().

Sources: [README.md:47-108](), [src/laion_clap/unit_test.py:23-69]()

## Dependencies

The CLAP Core Module depends on several libraries:

- PyTorch
- librosa (for audio loading and processing)
- transformers (for text tokenization)
- numpy
- torchlibrosa
- webdataset

For a complete list of dependencies, see [pyproject.toml:23-41]().

---

# Page: Audio Embedding

# Audio Embedding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [experiment_scripts/train-only-clotho.sh](experiment_scripts/train-only-clotho.sh)
- [pyproject.toml](pyproject.toml)
- [src/laion_clap/hook.py](src/laion_clap/hook.py)
- [src/laion_clap/training/data.py](src/laion_clap/training/data.py)
- [src/laion_clap/training/train.py](src/laion_clap/training/train.py)
- [src/laion_clap/unit_test.py](src/laion_clap/unit_test.py)

</details>



This document explains how the CLAP (Contrastive Language-Audio Pretraining) system handles audio embedding, including the file-based and data-based interfaces for extracting audio embeddings. Audio embedding is the process of converting audio content into fixed-length vector representations that capture semantic information about the audio. For information about text embedding, see [Text Embedding](#2.2).

## Overview of Audio Embedding in CLAP

Audio embedding is a core functionality of the CLAP system that enables audio content to be represented in the same embedding space as textual descriptions. This allows for cross-modal operations such as audio-text similarity matching, audio retrieval from text queries, and zero-shot audio classification.

```mermaid
flowchart TD
    subgraph "Audio Embedding Process"
        AudioInput["Audio Input"] --> Preprocessing["Audio Preprocessing"]
        Preprocessing --> FeatureExtraction["Feature Extraction"] 
        FeatureExtraction --> EncoderModel["Audio Encoder Model"]
        EncoderModel --> Normalization["L2 Normalization"]
        Normalization --> EmbeddingVector["Audio Embedding Vector"]
    end
```

Sources: [src/laion_clap/hook.py:121-155](), [src/laion_clap/hook.py:158-192]()

## Audio Embedding Interfaces

The CLAP module provides two primary interfaces for generating audio embeddings:

1. **File-based embedding**: Accepts a list of audio file paths and produces embeddings
2. **Data-based embedding**: Accepts raw audio waveform data and produces embeddings

### File-based Audio Embedding

The file-based interface is convenient when you have audio files stored on disk and want to generate embeddings for them.

```mermaid
sequenceDiagram
    participant User
    participant CLAP_Module as "CLAP_Module"
    participant LibrosaMod as "librosa"
    participant FeatureProcessor as "get_audio_features()"
    participant AudioEncoder as "Model Audio Encoder"
    
    User->>CLAP_Module: get_audio_embedding_from_filelist(audio_files)
    loop For each file
        CLAP_Module->>LibrosaMod: librosa.load(file, sr=48000)
        LibrosaMod-->>CLAP_Module: audio_waveform
        CLAP_Module->>CLAP_Module: quantize waveform
        CLAP_Module->>FeatureProcessor: get_audio_features()
        FeatureProcessor->>FeatureProcessor: handle truncation/filling
        FeatureProcessor-->>CLAP_Module: processed audio features
    end
    CLAP_Module->>AudioEncoder: get_audio_embedding(audio_input)
    AudioEncoder-->>CLAP_Module: audio_embeddings
    CLAP_Module-->>User: audio_embeddings
```

Sources: [src/laion_clap/hook.py:121-155]()

The file-based interface is implemented by the `get_audio_embedding_from_filelist` method, which takes the following parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| x | List[str] | List of paths to audio files |
| use_tensor | bool | If True, returns torch.Tensor (preserving gradients). If False, returns numpy array (default) |

Example usage:
```python
# Get embeddings from audio files (returns numpy array)
audio_files = ['/path/to/audio1.wav', '/path/to/audio2.wav']
embeddings = model.get_audio_embedding_from_filelist(audio_files)

# Get embeddings with preserved gradients (returns torch.Tensor)
embeddings_tensor = model.get_audio_embedding_from_filelist(audio_files, use_tensor=True)
```

Sources: [README.md:66-71](), [src/laion_clap/unit_test.py:27-33](), [src/laion_clap/unit_test.py:43-49]()

### Data-based Audio Embedding

The data-based interface allows you to work directly with audio waveform data, which is useful when you have already loaded the audio data into memory or are generating audio programmatically.

```mermaid
sequenceDiagram
    participant User
    participant CLAP_Module as "CLAP_Module"
    participant FeatureProcessor as "get_audio_features()"
    participant AudioEncoder as "Model Audio Encoder"
    
    User->>CLAP_Module: get_audio_embedding_from_data(audio_data)
    loop For each audio sample
        alt use_tensor=False
            CLAP_Module->>CLAP_Module: quantize waveform
        end
        CLAP_Module->>FeatureProcessor: get_audio_features()
        FeatureProcessor->>FeatureProcessor: handle truncation/filling
        FeatureProcessor-->>CLAP_Module: processed audio features
    end
    CLAP_Module->>AudioEncoder: get_audio_embedding(audio_input)
    AudioEncoder-->>CLAP_Module: audio_embeddings
    CLAP_Module-->>User: audio_embeddings
```

Sources: [src/laion_clap/hook.py:158-192]()

The data-based interface is implemented by the `get_audio_embedding_from_data` method with the following parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| x | np.ndarray / torch.Tensor | Audio data with shape (N, T) where N is the batch size and T is the number of samples |
| use_tensor | bool | If True, input should be torch.Tensor and output will be torch.Tensor (preserving gradients). If False, returns numpy array (default) |

Example usage:
```python
# Load audio with librosa
audio_data, _ = librosa.load('/path/to/audio.wav', sr=48000)
audio_data = audio_data.reshape(1, -1)  # Reshape to (1,T)

# Get embeddings (returns numpy array)
embeddings = model.get_audio_embedding_from_data(audio_data)

# For gradient-based operations (returns torch.Tensor)
audio_tensor = torch.from_numpy(audio_data).float()
embeddings_tensor = model.get_audio_embedding_from_data(audio_tensor, use_tensor=True)
```

Sources: [README.md:74-79](), [src/laion_clap/unit_test.py:36-40](), [src/laion_clap/unit_test.py:51-57]()

## Audio Processing Pipeline

The audio embedding process involves several key steps to convert raw audio into meaningful embeddings:

### 1. Audio Loading and Quantization

For file-based embedding, audio files are loaded using librosa with a sampling rate of 48kHz. Both interfaces apply quantization to standardize the audio amplitude range.

```python
# Quantization functions
def int16_to_float32(x):
    return (x / 32767.0).astype(np.float32)

def float32_to_int16(x):
    x = np.clip(x, a_min=-1., a_max=1.)
    return (x * 32767.).astype(np.int16)
```

This quantization process ensures consistent audio representation regardless of the source.

Sources: [src/laion_clap/training/data.py:93-99](), [src/laion_clap/hook.py:141-142](), [src/laion_clap/hook.py:177-179]()

### 2. Feature Processing

The `get_audio_features` function handles audio feature processing with two key operations:

1. **Data Truncation**: For audio longer than the maximum length (480,000 samples or 10 seconds at 48kHz)
   - For non-fusion models: Randomly truncates to the maximum length
   - For fusion models: Creates a multi-scale representation using segments from different parts of the audio

2. **Data Filling**: For audio shorter than the maximum length
   - Various filling strategies including:
     - `repeatpad`: Repeats the audio and then pads with zeros if needed
     - `pad`: Pads with zeros only
     - `repeat`: Repeats the audio (potentially truncating)

```mermaid
flowchart TD
    subgraph "Audio Feature Processing"
        AudioInput["Audio Input"] --> LengthCheck{"Length > Max?"}
        
        LengthCheck -->|Yes| TruncMethod{"Truncation Method"}
        TruncMethod -->|rand_trunc| RandomTrunc["Random Truncation"]
        TruncMethod -->|fusion| FusionProcess["Multi-scale Fusion Features"]
        
        LengthCheck -->|No| FillMethod{"Filling Method"}
        FillMethod -->|repeatpad| RepeatPad["Repeat + Zero Padding"]
        FillMethod -->|pad| ZeroPad["Zero Padding"]
        FillMethod -->|repeat| Repeat["Repeat Audio"]
        
        RandomTrunc --> FeatureDict["Feature Dictionary"]
        FusionProcess --> FeatureDict
        RepeatPad --> FeatureDict
        ZeroPad --> FeatureDict
        Repeat --> FeatureDict
    end
```

Sources: [src/laion_clap/training/data.py:402-506]()

### 3. Mel Spectrogram Generation (for Fusion Models)

For fusion-enabled models, a mel spectrogram is generated to provide a time-frequency representation of the audio:

1. The audio is processed using a mel-filterbank to create a time-frequency representation
2. For longer audios, multiple views of the audio are created:
   - A full-length shrunk view
   - Front segment view
   - Middle segment view
   - Back segment view

This multi-scale approach allows the model to capture both global structure and local details in longer audio.

Sources: [src/laion_clap/training/data.py:421-459](), [src/laion_clap/training/data.py:498-501]()

## Usage Considerations

### Audio Format Requirements

- **Sample Rate**: The CLAP model expects audio at 48kHz sample rate
- **Channels**: Mono audio is expected (single channel)
- **Duration**: While the model can handle variable-length audio, it is optimized for audio up to 10 seconds (480,000 samples at 48kHz)
- **Data Type**: The model works with floating-point audio data in the range [-1.0, 1.0]

### Model Variants

CLAP provides different model variants for audio embedding:

1. **Non-fusion models** (default): Better for shorter audios (less than 10 seconds)
2. **Fusion models**: Better for variable-length audios, capturing both global and local features

```python
# Non-fusion model (for shorter audio)
model = laion_clap.CLAP_Module(enable_fusion=False)

# Fusion model (for variable-length audio)
model = laion_clap.CLAP_Module(enable_fusion=True)
```

Sources: [README.md:62](), [README.md:119-120]()

### Embedding Output

The audio embedding output has the following characteristics:

- **Shape**: (N, D) where N is the batch size and D is the embedding dimension
- **Normalization**: Embeddings are L2-normalized to have unit length
- **Compatibility**: Audio embeddings exist in the same space as text embeddings, enabling cross-modal operations

Sources: [src/laion_clap/hook.py:133](), [src/laion_clap/hook.py:171]()

## Example Workflow

Here's a complete example workflow for extracting audio embeddings:

```python
import numpy as np
import librosa
import torch
import laion_clap

# Initialize CLAP model
model = laion_clap.CLAP_Module(enable_fusion=False)
model.load_ckpt()  # Load default checkpoint

# Method 1: From file list
audio_files = ['/path/to/audio1.wav', '/path/to/audio2.wav']
embeddings = model.get_audio_embedding_from_filelist(audio_files)
print(f"File-based embeddings shape: {embeddings.shape}")

# Method 2: From audio data
audio_data, _ = librosa.load('/path/to/audio1.wav', sr=48000)
audio_data = audio_data.reshape(1, -1)  # Make it (1,T)
embeddings = model.get_audio_embedding_from_data(audio_data)
print(f"Data-based embeddings shape: {embeddings.shape}")

# Using with text embeddings (for similarity)
text_data = ["A dog barking", "Music playing"]
text_embeddings = model.get_text_embedding(text_data)

# Compute similarity
similarity = embeddings @ text_embeddings.T
print(f"Audio-text similarity: {similarity}")
```

Sources: [README.md:47-108](), [src/laion_clap/unit_test.py:23-69]()

## Performance Considerations

- **Batch Processing**: When embedding multiple audio files, using `get_audio_embedding_from_filelist` with a list of files is more efficient than processing files individually
- **GPU Acceleration**: For faster processing, ensure the CLAP model is loaded on a GPU device
- **Memory Usage**: Be mindful of batch size when processing large numbers of audio files, especially with longer audio files
- **Gradient Preservation**: Use `use_tensor=True` only when you need gradients for operations like classifier-guidance or fine-tuning

Sources: [src/laion_clap/hook.py:23-39](), [src/laion_clap/hook.py:153-155](), [src/laion_clap/hook.py:190-192]()

---

# Page: Text Embedding

# Text Embedding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [experiment_scripts/train-only-clotho.sh](experiment_scripts/train-only-clotho.sh)
- [pyproject.toml](pyproject.toml)
- [src/laion_clap/hook.py](src/laion_clap/hook.py)
- [src/laion_clap/training/data.py](src/laion_clap/training/data.py)
- [src/laion_clap/training/train.py](src/laion_clap/training/train.py)
- [src/laion_clap/unit_test.py](src/laion_clap/unit_test.py)

</details>



Text embedding is a core functionality of the CLAP (Contrastive Language-Audio Pretraining) system that converts text inputs into vector representations. These embeddings enable semantic matching between text and audio in a shared latent space, supporting tasks such as audio-text retrieval, zero-shot audio classification, and multimodal learning. For information about audio embedding, see [Audio Embedding](#2.1).

## Overview

The text embedding system in CLAP transforms natural language descriptions into high-dimensional vectors that capture semantic meaning. These embeddings are aligned with audio embeddings through contrastive learning, allowing the model to understand relationships between audio clips and their textual descriptions.

```mermaid
graph TD
    subgraph "Text Embedding Process"
        Input["Text Input"] --> Tokenize["Tokenization"]
        Tokenize --> TextEncoder["Text Encoder"]
        TextEncoder --> Normalize["Normalization"]
        Normalize --> TextEmbed["Text Embedding"]
    end
    
    TextEmbed --> ContrastiveLearning["Contrastive Learning"]
    AudioEmbed["Audio Embedding"] --> ContrastiveLearning
```

Sources: [src/laion_clap/hook.py:194-218](), [README.md:98-108]()

## Tokenization

Before text can be processed by the encoder, it must be tokenized—transformed from raw text into a format suitable for the model. CLAP supports multiple tokenizers, with RoBERTa being the default.

### Supported Tokenizers

CLAP supports four text encoding models, each with its own tokenizer:

1. **RoBERTa (Default)** - A robustly optimized BERT model
2. **BERT** - Bidirectional Encoder Representations from Transformers
3. **BART** - Bidirectional and Auto-Regressive Transformers
4. **Transformer** - Custom tokenizer similar to OpenAI's CLIP

```mermaid
graph LR
    subgraph "Tokenization Process"
        Text["Raw Text"] --> TokenizerFunction["tokenizer()"]
        TokenizerFunction --> Choice{"Model Type"}
        Choice -->|"roberta"| RobertaTokenizer["RoBERTa Tokenizer"]
        Choice -->|"bert"| BertTokenizer["BERT Tokenizer"]
        Choice -->|"bart"| BartTokenizer["BART Tokenizer"]
        Choice -->|"transformer"| CLIPTokenizer["CLIP Tokenizer"]
        
        RobertaTokenizer --> TokenizedOutput["Tokenized Output"]
        BertTokenizer --> TokenizedOutput
        BartTokenizer --> TokenizedOutput
        CLIPTokenizer --> TokenizedOutput
    end
```

Sources: [src/laion_clap/training/data.py:48-85]()

### Tokenization Parameters

All tokenizers in CLAP follow similar processing steps:

- **Padding**: Extends sequences to a fixed length
- **Truncation**: Limits sequences to maximum length (default: 77 tokens)
- **Tensor Conversion**: Outputs PyTorch tensors for model processing

The tokenization function returns a dictionary for transformer-based models (BERT, RoBERTa, BART) with keys like `input_ids`, `attention_mask`, and `token_type_ids`.

```python
# Example tokenization output structure for RoBERTa
{
  'input_ids': tensor([...]),       # Token IDs
  'attention_mask': tensor([...])   # Attention mask (1s for tokens, 0s for padding)
}
```

Sources: [src/laion_clap/training/data.py:48-85](), [src/laion_clap/hook.py:65-73]()

## Text Embedding API

The CLAP module provides a simple interface for generating text embeddings through the `get_text_embedding` method.

```mermaid
graph TD
    subgraph "CLAP_Module.get_text_embedding()"
        Input["Text List Input"] --> CheckTokenizer{"Custom Tokenizer?"}
        CheckTokenizer -->|"Yes"| CustomTokenize["Use Custom Tokenizer"]
        CheckTokenizer -->|"No"| DefaultTokenize["Use Default RoBERTa Tokenizer"]
        
        CustomTokenize --> ForwardPass["Model Forward Pass"]
        DefaultTokenize --> ForwardPass
        
        ForwardPass --> CheckTensor{"Return Tensor?"}
        CheckTensor -->|"Yes"| ReturnTensor["Return PyTorch Tensor"]
        CheckTensor -->|"No"| ConvertNumpy["Convert to NumPy Array"]
        ConvertNumpy --> ReturnNumpy["Return NumPy Array"]
    end
```

Sources: [src/laion_clap/hook.py:194-218]()

### Method Signature

```python
def get_text_embedding(self, x, tokenizer=None, use_tensor=False):
    """
    Parameters:
    -----------
    x: List[str] (N,): text list 
    tokenizer: func: custom tokenizer function (optional)
    use_tensor: boolean: return PyTorch tensor if True (default: False)
    
    Returns:
    --------
    text_embed: numpy.ndarray | torch.Tensor (N,D): text embeddings
    """
```

Sources: [src/laion_clap/hook.py:194-218]()

### Basic Usage

The following example demonstrates how to generate text embeddings from a list of text inputs:

```python
# Initialize CLAP model
model = laion_clap.CLAP_Module(enable_fusion=False)
model.load_ckpt()

# Get text embeddings as NumPy array
text_data = ["I love the contrastive learning", "I love the pretrain model"] 
text_embed = model.get_text_embedding(text_data)
print(text_embed.shape)  # (2, embedding_dim)

# Get text embeddings as PyTorch tensor (preserves gradients)
text_embed = model.get_text_embedding(text_data, use_tensor=True)
```

Sources: [README.md:98-108](), [src/laion_clap/unit_test.py:59-69]()

## Integration with CLAP Architecture

The text embedding subsystem is a key component of the overall CLAP architecture, working in conjunction with the audio embedding system to enable cross-modal retrieval and classification.

```mermaid
graph TD
    subgraph "CLAP Core Architecture"
        TextInput["Text Input"] --> TextTokenizer["RoBERTa/BERT Tokenizer"]
        TextTokenizer --> TextEncoder["Text Encoder"]
        TextEncoder --> TextProjection["Projection Layer"]
        TextProjection --> TextEmbedding["Text Embedding"]
        
        AudioInput["Audio Input"] --> AudioProcessor["Audio Processing"]
        AudioProcessor --> AudioEncoder["Audio Encoder"]
        AudioEncoder --> AudioProjection["Projection Layer"]
        AudioProjection --> AudioEmbedding["Audio Embedding"]
        
        TextEmbedding --> CosineDistance["Cosine Similarity"]
        AudioEmbedding --> CosineDistance
        CosineDistance --> ContrastiveLoss["Contrastive Loss"]
    end
```

Sources: [README.md:32-35]()

### Embedding Dimensions

The text embedding vectors have the same dimensionality as the audio embedding vectors to enable direct comparison through cosine similarity. The default embedding dimension depends on the specific model variant used.

| Text Encoder | Default Dimension | Notes |
|--------------|-------------------|-------|
| RoBERTa      | 768               | Default text encoder |
| BERT         | 768               | Alternative encoder |
| BART         | 768               | Alternative encoder |
| Transformer  | 512               | CLIP-style encoder |

Sources: [README.md:32-35](), [src/laion_clap/hook.py:22-64]()

## Customization

### Custom Tokenizers

CLAP allows using custom tokenizers by passing a tokenizer function to the `get_text_embedding` method:

```python
def custom_tokenizer(text):
    # Custom tokenization logic
    return tokenized_output

# Use custom tokenizer
text_embed = model.get_text_embedding(text_data, tokenizer=custom_tokenizer)
```

The custom tokenizer must produce output compatible with the expected input format of the text encoder.

Sources: [src/laion_clap/hook.py:194-218]()

### Text Augmentation

During training, CLAP supports various text augmentation strategies to improve model robustness and generalization:

```mermaid
graph TD
    subgraph "Text Selection Process in Training"
        RawText["Raw Text"] --> AugmentType{"Augmentation Type"}
        AugmentType -->|"none"| Original["Original Text"]
        AugmentType -->|"all"| CombinedText["Combined Text Variants"]
        AugmentType -->|"augment_only"| AugmentedText["T5 Augmented Text"]
        
        Original --> TokenizationProcess["Tokenization"]
        CombinedText --> TokenizationProcess
        AugmentedText --> TokenizationProcess
    end
```

Sources: [src/laion_clap/training/data.py:509-530]()

## Performance Considerations

When working with large batches of text inputs, consider the following performance aspects:

1. **Tokenization** is typically CPU-bound and can be a bottleneck for large datasets
2. **Text encoding** requires GPU memory proportional to batch size × sequence length
3. **Gradient preservation** (when `use_tensor=True`) increases memory usage but enables gradient-based operations

For inference scenarios, using `use_tensor=False` (default) provides better memory efficiency by detaching gradients and converting to NumPy arrays.

Sources: [src/laion_clap/hook.py:194-218]()

## Example Applications

Text embeddings from CLAP can be used for various applications:

1. **Audio-Text Retrieval**: Find audio clips that match text descriptions
2. **Zero-Shot Classification**: Classify audio based on text class descriptions
3. **Semantic Search**: Find similar text descriptions for audio content
4. **Cross-Modal Generation**: Generate audio based on text prompts

```python
# Zero-shot classification example
audio_embed = model.get_audio_embedding_from_filelist(audio_files)
class_descriptions = ["This is a sound of dog barking", "This is a sound of car horn"]
text_embed = model.get_text_embedding(class_descriptions)

# Calculate similarities
similarities = audio_embed @ text_embed.T
predicted_class = similarities.argmax(axis=1)
```

Sources: [README.md:197-249]()

## Integration with Training Pipeline

During training, text embeddings are generated as part of the contrastive learning process:

```mermaid
graph LR
    subgraph "Text Embedding in Training Pipeline"
        DataLoader["WebDataset Loader"] --> TextPrep["Text Preprocessing"]
        TextPrep --> Tokenization["Tokenization"]
        Tokenization --> TextEncoder["Text Encoder"]
        TextEncoder --> TextEmbed["Text Embedding"]
        
        AudioEmbed["Audio Embedding"] --> SimMatrix["Similarity Matrix"]
        TextEmbed --> SimMatrix
        SimMatrix --> ContrastiveLoss["Contrastive Loss"]
        ContrastiveLoss --> Backprop["Backpropagation"]
        Backprop --> TextEncoder
    end
```

Sources: [src/laion_clap/training/train.py:47-263]()

The similarity between text and audio embeddings is used to compute the contrastive loss, which encourages matching pairs to have similar embeddings while pushing non-matching pairs apart.

---

# Page: Model Variants

# Model Variants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [experiment_scripts/train-only-clotho.sh](experiment_scripts/train-only-clotho.sh)
- [pyproject.toml](pyproject.toml)
- [src/laion_clap/clap_module/factory.py](src/laion_clap/clap_module/factory.py)
- [src/laion_clap/hook.py](src/laion_clap/hook.py)
- [src/laion_clap/unit_test.py](src/laion_clap/unit_test.py)

</details>



This page documents the different variants of CLAP models available in the codebase, including architecture options (fusion vs. non-fusion), audio encoder types, text encoder types, and domain-specific pretrained models. For information about embedding functionality, see [Audio Embedding](#2.1) and [Text Embedding](#2.2).

## 1. Architectural Variants: Fusion vs. Non-Fusion

CLAP supports two main architectural approaches: standard (non-fusion) models and fusion models.

```mermaid
graph TD
    subgraph "CLAP Model Variants"
        classDef branch fill:white,stroke:#333,stroke-width:2px

        subgraph "Non-Fusion Architecture"
            direction LR
            AudioInput["Audio Input"] --> AudioEncoder1["Audio Encoder"]
            TextInput1["Text Input"] --> TextEncoder1["Text Encoder"]
            AudioEncoder1 --> AudioEmbed["Audio Embedding"]
            TextEncoder1 --> TextEmbed["Text Embedding"]
            AudioEmbed --> Similarity1["Cosine Similarity"]
            TextEmbed --> Similarity1
        end

        subgraph "Fusion Architecture"
            direction LR
            AudioInput2["Audio Input"] --> AudioEncoder2["Audio Encoder"]
            TextInput2["Text Input"] --> TextEncoder2["Text Encoder"]
            AudioEncoder2 --> FeatFusion["Feature Fusion Layer"]
            FeatFusion --> AudioEmbed2["Audio Embedding"]
            TextEncoder2 --> TextEmbed2["Text Embedding"]
            AudioEmbed2 --> Similarity2["Cosine Similarity"]
            TextEmbed2 --> Similarity2
        end
    end
```

### Non-Fusion Models
- Standard architecture where audio and text are processed separately
- Fixed-length audio input (truncated or padded to a standard size)
- Suitable for short audio clips (less than 10 seconds)
- Created with `enable_fusion=False` parameter

### Fusion Models
- Incorporates feature fusion mechanisms to handle variable-length audio
- Better at processing longer, variable-length audio inputs
- Uses affine 2D fusion (`fusion_type='aff_2d'`)
- Created with `enable_fusion=True` parameter

**Example code for initializing models:**

```python
# Non-fusion model
model = laion_clap.CLAP_Module(enable_fusion=False)

# Fusion model
model = laion_clap.CLAP_Module(enable_fusion=True)
```

Sources: [src/laion_clap/hook.py:21-62](). [README.md:62-63]().

## 2. Audio Encoder Variants

CLAP supports multiple audio encoder architectures with different model sizes and capabilities.

```mermaid
graph TD
    subgraph "Audio Encoders"
        classDef encoder fill:white,stroke:#333,stroke-width:2px
        
        AudioInput["Audio Input (48kHz)"] --> MelSpec["Mel Spectrogram"]
        
        MelSpec --> HTSATtiny["HTSAT-tiny"]
        MelSpec --> HTSATbase["HTSAT-base"]
        MelSpec --> PANN14["PANN-14"]
        
        HTSATtiny --> EmbeddingA1["Audio Embedding (512d)"]
        HTSATbase --> EmbeddingA2["Audio Embedding (768d)"]
        PANN14 --> EmbeddingA3["Audio Embedding (512d)"]
    end
```

### Available Audio Encoders:

| Audio Encoder | Description | Embedding Dimension | Suitable For |
|---------------|-------------|---------------------|--------------|
| HTSAT-tiny | Hierarchical Token-Semantic Audio Transformer (smaller) | 512 | General audio, resource-constrained applications |
| HTSAT-base | Hierarchical Token-Semantic Audio Transformer (larger) | 768 | Music, speech, higher performance needs |
| PANN-14 | Pre-trained Audio Neural Networks (14 layers) | 512 | General audio classification |

**Example code for specifying audio encoder:**

```python
# Using HTSAT-tiny (default)
model = laion_clap.CLAP_Module(enable_fusion=False)

# Using HTSAT-base for higher performance
model = laion_clap.CLAP_Module(enable_fusion=False, amodel='HTSAT-base')
```

Sources: [src/laion_clap/hook.py:21-62](). [README.md:137-141]().

## 3. Text Encoder Variants

CLAP supports different text encoder architectures for processing textual descriptions.

```mermaid
graph TD
    subgraph "Text Encoders"
        classDef encoder fill:white,stroke:#333,stroke-width:2px
        
        TextInput["Text Input"] --> Tokenizer["Tokenizer"]
        
        Tokenizer --> ROBERTAenc["RoBERTa Encoder"]
        Tokenizer --> BERTenc["BERT Encoder"]
        
        ROBERTAenc --> EmbeddingT1["Text Embedding"]
        BERTenc --> EmbeddingT2["Text Embedding"]
    end
```

### Available Text Encoders:

| Text Encoder | Description | Default Tokenizer | Max Length |
|--------------|-------------|-------------------|------------|
| RoBERTa | Default encoder based on RoBERTa architecture | RobertaTokenizer | 77 tokens |
| BERT | Alternative encoder based on BERT architecture | BertTokenizer | 77 tokens |

The text encoder is specified during model creation using the `tmodel` parameter:

```python
# Using RoBERTa (default)
model = laion_clap.CLAP_Module(enable_fusion=False, tmodel='roberta')

# Using BERT
model = laion_clap.CLAP_Module(enable_fusion=False, tmodel='bert')
```

Sources: [src/laion_clap/hook.py:21-62](). [src/laion_clap/hook.py:64-73]().

## 4. Domain-Specific Pretrained Models

CLAP provides various pretrained model checkpoints optimized for different audio domains.

```mermaid
flowchart LR
    subgraph "Pretrained Models by Domain"
        GeneralAudio["General Audio Models"] --> GenShort["630k-audioset-best.pt\n630k-best.pt"]
        GeneralAudio --> GenLong["630k-audioset-fusion-best.pt\n630k-fusion-best.pt"]
        
        MusicModels["Music-Specific Models"] --> MusicOnly["music_audioset_epoch_15_esc_90.14.pt"]
        
        SpeechModels["Speech Models"] --> MusicSpeech["music_speech_epoch_15_esc_89.25.pt"]
        
        Combined["Combined Domain Models"] --> MusicSpeechAudio["music_speech_audioset_epoch_15_esc_89.98.pt"]
    end
```

### Available Pretrained Models:

| Model Checkpoint | Domain | Architecture | Zero-shot ESC50 | GTZAN |
|------------------|--------|--------------|-----------------|-------|
| 630k-audioset-best.pt | General audio (<10s) | Non-fusion | - | - |
| 630k-best.pt | General audio (<10s) | Non-fusion | - | - |
| 630k-audioset-fusion-best.pt | Variable-length audio | Fusion | - | - |
| 630k-fusion-best.pt | Variable-length audio | Fusion | - | - |
| music_audioset_epoch_15_esc_90.14.pt | Music | HTSAT-base | 90.14% | 71% |
| music_speech_epoch_15_esc_89.25.pt | Music and speech | HTSAT-base | 89.25% | 69% |
| music_speech_audioset_epoch_15_esc_89.98.pt | General audio, music, speech | HTSAT-base | 89.98% | 51% |

**Loading specific pretrained models:**

```python
# Load default model (630k-audioset-best.pt for non-fusion)
model = laion_clap.CLAP_Module(enable_fusion=False)
model.load_ckpt()

# Load specific model by path
model = laion_clap.CLAP_Module(enable_fusion=False, amodel='HTSAT-base')
model.load_ckpt('path/to/music_audioset_epoch_15_esc_90.14.pt')

# Load specific model by ID
model = laion_clap.CLAP_Module(enable_fusion=False)
model.load_ckpt(model_id=0)  # 0=630k, 1=630k+audioset, 2=630k fusion, 3=630k+audioset fusion
```

Sources: [README.md:112-147](). [src/laion_clap/hook.py:75-119]().

## 5. Model Selection Guide

Here's a guide for selecting the appropriate CLAP model variant for different use cases:

| Use Case | Recommended Architecture | Recommended Audio Encoder | Suggested Checkpoint |
|----------|--------------------------|---------------------------|----------------------|
| Short audio clips (< 10s) | Non-fusion | HTSAT-tiny | 630k-audioset-best.pt |
| Variable-length audio | Fusion | HTSAT-tiny | 630k-audioset-fusion-best.pt |
| Music analysis | Non-fusion | HTSAT-base | music_audioset_epoch_15_esc_90.14.pt |
| Speech processing | Non-fusion | HTSAT-base | music_speech_epoch_15_esc_89.25.pt |
| General-purpose audio | Non-fusion | HTSAT-base | music_speech_audioset_epoch_15_esc_89.98.pt |
| Resource-constrained environments | Non-fusion | HTSAT-tiny | 630k-audioset-best.pt |

**Example complete model initialization with optimal settings for music analysis:**

```python
import laion_clap

# Initialize model for music analysis
model = laion_clap.CLAP_Module(
    enable_fusion=False,    # Non-fusion for most music clips
    amodel='HTSAT-base',    # Larger model for better music understanding
    tmodel='roberta',       # Default text encoder
    device='cuda:0'         # Use GPU if available
)

# Load music-specific weights
model.load_ckpt('path/to/music_audioset_epoch_15_esc_90.14.pt')
```

Sources: [README.md:117-147](). [src/laion_clap/unit_test.py:1-76]().

---

# Page: Training System

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/laion_clap/training/__init__.py](src/laion_clap/training/__init__.py)
- [src/laion_clap/training/audioset_textmap.npy](src/laion_clap/training/audioset_textmap.npy)
- [src/laion_clap/training/data.py](src/laion_clap/training/data.py)
- [src/laion_clap/training/distributed.py](src/laion_clap/training/distributed.py)
- [src/laion_clap/training/logger.py](src/laion_clap/training/logger.py)
- [src/laion_clap/training/lp_train.py](src/laion_clap/training/lp_train.py)
- [src/laion_clap/training/params.py](src/laion_clap/training/params.py)
- [src/laion_clap/training/scheduler.py](src/laion_clap/training/scheduler.py)
- [src/laion_clap/training/train.py](src/laion_clap/training/train.py)

</details>



This document details the training system for CLAP (Contrastive Language-Audio Pretraining), covering the data loading pipeline, training loop, optimization strategies, and evaluation components. The training system is responsible for efficiently training models that learn joint representations of audio and text through contrastive learning.

For information about the core CLAP module architecture, see [CLAP Core Module](#2).

## Overview

The CLAP training system enables efficient pretraining on large-scale audio-text paired data. The system is built around the following key components:

1. Data processing pipeline for handling audio-text pairs
2. Contrastive training loop with specialized loss functions
3. Distributed training support across multiple GPUs/nodes
4. Evaluation metrics calculation during training
5. Learning rate scheduling and optimization strategies

```mermaid
flowchart TD
    subgraph "CLAP Training System"
        Data["Data Processing"] --> Training["Training Loop"]
        Training --> Evaluation["Evaluation"]
        
        subgraph "Data Processing"
            WebData["WebDataset Loading"] --> AudioProc["Audio Processing"]
            WebData --> TextProc["Text Processing"]
            AudioProc --> BatchCollate["Batch Collation"]
            TextProc --> BatchCollate
        end
        
        subgraph "Training Loop"
            Forward["Forward Pass"] --> Loss["Contrastive Loss"]
            Loss --> Backward["Backward Pass"]
            Backward --> Optim["Optimizer Step"]
            Optim --> Scheduler["LR Scheduler"]
        end
        
        subgraph "Evaluation"
            Metrics["Retrieval Metrics"] 
            ZeroShot["Zero-Shot Classification"]
        end
    end
```

Sources: [src/laion_clap/training/train.py:47-263](), [src/laion_clap/training/data.py:629-787]()

## Data Processing Pipeline

The data pipeline handles loading, preprocessing and batching of audio-text pairs for training.

```mermaid
flowchart TD
    subgraph "Data Pipeline"
        get_data["get_data()"] --> get_wds["get_wds_dataset()"]
        get_wds --> WDS["WebDataset Pipeline"]
        
        WDS --> ShardList["wds.SimpleShardList(shards)"]
        ShardList --> ShardShuffle["wds.detshuffle(bufsize)"]
        ShardShuffle --> SplitNode["wds.split_by_node/worker"]
        SplitNode --> Decode["wds.decode"]
        Decode --> Batch["wds.batched(batch_size)"]
        
        Batch --> WebLoader["WebLoader (DataLoader)"]
        WebLoader --> preprocess["collate_fn_with_preprocess"]
        
        preprocess --> AudioFeatures["get_audio_features()"]
        preprocess --> TextTokenize["tokenizer()"]
    end
```

### Data Loading

The system primarily uses WebDataset to efficiently load large-scale data from tar files. Key components include:

- `get_data()`: Entry point for creating training and validation dataloaders
- `get_wds_dataset()`: Creates WebDataset loaders with appropriate pipeline stages
- `WebLoader`: Final dataloader that provides batches to the training loop

Source: [src/laion_clap/training/data.py:849-895]()

### Audio Processing

Audio data goes through several processing steps:

```mermaid
flowchart LR
    audio["Raw Audio"] --> check["Check Length"]
    check -->|too long| trunc["Data Truncation"]
    check -->|too short| fill["Data Filling"]
    trunc --> mel["get_mel()"]
    fill --> mel
    mel --> features["Audio Features"]
```

- `get_audio_features()`: Processes raw audio data, handles variable length audio
- Data truncation strategies: `rand_trunc` (random truncation) or `fusion` (feature fusion)
- Data filling strategies: `repeatpad`, `pad`, or `repeat`
- `get_mel()`: Creates mel-spectrograms from audio waveforms

Source: [src/laion_clap/training/data.py:402-506]()

### Text Processing

Text data is processed through:

- `tokenizer()`: Handles tokenization for different text models (BERT, RoBERTa, BART)
- Text augmentation selection via `text_augment_selection` parameter
- Support for different tokenizer models based on the `tmodel` parameter

Source: [src/laion_clap/training/data.py:48-85](), [src/laion_clap/training/data.py:509-530]()

## Training Loop

The core training loop is implemented in `train_one_epoch()` function, which manages the forward pass, loss calculation, and optimization steps.

```mermaid
flowchart TD
    subgraph "Training Loop"
        train_loop["train_one_epoch()"]
        train_loop --> setup["Setup loss, meters, device"]
        setup --> batch["Iterate batches"]
        
        batch --> scheduler["Update LR scheduler"]
        scheduler --> forward["Model forward pass"]
        forward --> loss["Calculate contrastive loss"]
        loss --> backward["Backward pass"]
        backward --> optim["Optimizer step"]
        optim --> clamp["Clamp logit scales"]
        clamp --> log["Log metrics"]
        
        forward --> audio_feat["audio_features"]
        forward --> text_feat["text_features"]
        forward --> mlp_feats["MLP features (optional)"]
        
        audio_feat --> loss
        text_feat --> loss
        mlp_feats --> loss
    end
```

### Contrastive Loss Calculation

The training uses a contrastive loss function (`ClipLoss`) that aligns audio and text embeddings:

- Maps audio and text into a shared embedding space
- Maximizes similarity between paired audio-text examples
- Minimizes similarity between unpaired examples
- Supports local loss or global loss across distributed training
- Optional MLP-based contrastive loss (`clap_mlploss` option)

```python
# Cross-entropy loss calculation (simplified)
loss = (F.cross_entropy(logits_per_audio, labels) + 
        F.cross_entropy(logits_per_text, labels)) / 2
```

Source: [src/laion_clap/training/train.py:99-123]()

### Optimization and Scheduling

The system supports:

- Various optimizers (default: AdamW)
- Cosine learning rate scheduling with warmup
- Mixed precision training with automatic mixed precision (AMP)
- Gradient clipping and logit scale clamping for stability

Source: [src/laion_clap/training/scheduler.py:13-23](), [src/laion_clap/training/train.py:141-153]()

## Distributed Training

The training system supports distributed training across multiple GPUs and nodes:

```mermaid
flowchart TD
    subgraph "Distributed Training"
        init["init_distributed_device()"]
        init --> check_horovod{"Using Horovod?"}
        
        check_horovod -->|Yes| hvd["Initialize Horovod"]
        check_horovod -->|No| check_dist{"Using Distributed?"}
        
        check_dist -->|Yes| check_slurm{"SLURM environment?"}
        check_dist -->|No| single["Single Device"]
        
        check_slurm -->|Yes| slurm["Init from SLURM vars"]
        check_slurm -->|No| torch_dist["Init PyTorch Distributed"]
        
        hvd --> device["Set Device"]
        slurm --> device
        torch_dist --> device
        single --> device
    end
```

Key components:

- `init_distributed_device()`: Sets up the distributed environment
- Support for PyTorch Distributed Data Parallel (DDP)
- Support for Horovod backend
- SLURM-based distributed training
- Functions to determine master process for logging (`is_master()`)

Source: [src/laion_clap/training/distributed.py:63-139]()

## Evaluation During Training

The evaluation system is implemented in the `evaluate()` function, which computes metrics on validation data:

```mermaid
flowchart TD
    subgraph "Evaluation System"
        evaluate["evaluate()"]
        evaluate --> model_eval["Model to eval mode"]
        model_eval --> val_data["Process validation data"]
        
        val_data --> forward["Forward pass"]
        forward --> gather["Gather features"]
        gather --> compute["compute metrics"]
        
        compute --> retrieval["Retrieval Metrics"]
        retrieval --> r_at_k["Recall@k (k=1,5,10)"]
        retrieval --> map["mAP@10"]
        retrieval --> mean_rank["Mean/median rank"]
        
        compute --> log["Log metrics"]
    end
```

Key metrics include:

- Recall@k (k=1,5,10) for audio-to-text and text-to-audio retrieval
- Mean and median rank for retrieval quality
- mAP@10 (mean Average Precision at 10) for ranking quality

Special handling is provided for datasets with multiple text captions per audio (e.g., Clotho, AudioCaps).

Source: [src/laion_clap/training/train.py:266-501](), [src/laion_clap/training/train.py:504-573]()

## Training Parameters

The system supports numerous parameters to control training behavior:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `batch_size` | Batch size per GPU | 64 |
| `lr` | Learning rate | 5.0e-4 |
| `epochs` | Number of training epochs | 32 |
| `warmup` | Warmup steps | 10000 |
| `precision` | Floating point precision | amp |
| `clap_mlploss` | Use MLP-based contrastive loss | False |
| `data_filling` | Strategy for short audio | pad |
| `data_truncating` | Strategy for long audio | rand_trunc |
| `local_loss` | Calculate loss with local features | False |
| `gather_with_grad` | Enable gradient for feature gather | False |
| `freeze_text` | Freeze text encoder parameters | False |
| `val_frequency` | How often to run validation | 1 |

Source: [src/laion_clap/training/params.py:13-567]()

## Linear Probing

The training system also includes linear probing functionality to evaluate learned representations:

```mermaid
flowchart TD
    subgraph "Linear Probe Training"
        lp_train["lp_train_one_epoch()"]
        lp_train --> setup["Setup loss, metrics"]
        setup --> batch["Iterate batches"]
        
        batch --> forward["Model forward pass (frozen)"]
        forward --> probe["Linear classifier"]
        probe --> loss["Classification loss"]
        loss --> backward["Backward pass"]
        backward --> optim["Optimizer step"]
        
        forward --> audio_feat["Audio features (frozen)"]
        audio_feat --> probe
    end
```

Key features:
- Training a linear classifier on top of frozen audio embeddings
- Computing classification metrics (mAP, accuracy)
- Support for mixup augmentation during linear probe training

Source: [src/laion_clap/training/lp_train.py:49-196]()

## Audio-Text Contrastive Learning

The core principle of the CLAP training system is contrastive learning between audio and text modalities:

```mermaid
flowchart LR
    subgraph "Contrastive Learning"
        audio["Audio Input"] --> audio_encoder["Audio Encoder"]
        text["Text Input"] --> text_encoder["Text Encoder"]
        
        audio_encoder --> audio_embedding["Audio Embedding"]
        text_encoder --> text_embedding["Text Embedding"]
        
        audio_embedding --> similarity["Similarity Matrix"]
        text_embedding --> similarity
        
        similarity --> contrastive_loss["Contrastive Loss"]
        
        audio_embedding -.-> |"Pull matched pairs closer"| text_embedding
        audio_embedding -.-> |"Push unmatched pairs apart"| text_embedding_neg["Negative Text Embeddings"]
    end
```

The training process aligns audio and text representations in a shared embedding space, enabling cross-modal retrieval and zero-shot classification capabilities.

Source: [src/laion_clap/training/train.py:99-123]()

---

# Page: Data Processing

# Data Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [class_labels/ESC50_class_labels_indices.json](class_labels/ESC50_class_labels_indices.json)
- [class_labels/FSD50k_class_labels_indices.json](class_labels/FSD50k_class_labels_indices.json)
- [class_labels/UrbanSound8K_class_labels_indices.json](class_labels/UrbanSound8K_class_labels_indices.json)
- [class_labels/audioset_class_labels_indices.json](class_labels/audioset_class_labels_indices.json)
- [class_labels/audioset_fsd50k_class_labels_indices.json](class_labels/audioset_fsd50k_class_labels_indices.json)
- [src/laion_clap/training/data.py](src/laion_clap/training/data.py)
- [src/laion_clap/training/train.py](src/laion_clap/training/train.py)

</details>



## Purpose and Scope

This document explains the data processing system within the CLAP (Contrastive Language-Audio Pretraining) framework. It covers how audio and text data is loaded, preprocessed, augmented, and batched for training and evaluation. The data processing pipeline is responsible for transforming raw audio files and associated text into formats suitable for the CLAP model to learn joint embeddings through contrastive learning.

For information about how these embeddings are used during training with contrastive loss, see [Contrastive Learning](#3.2).

## Overview of the Data Processing System

```mermaid
flowchart TD
    subgraph "Data Processing Pipeline"
        DL["Dataset Loading"] --> AP["Audio Processing"]
        DL --> TP["Text Processing"]
        AP --> BC["Batch Collation"]
        TP --> BC
        BC --> DTR["DataLoader"]
        
        DL -->|"get_data()"| WDS["WebDataset"]
        DL -->|"get_data()"| TDS["Toy Dataset"]
        
        AP -->|"get_audio_features()"| MFCC["Mel Spectrogram"]
        AP -->|"get_audio_features()"| Trunc["Truncating"]
        AP -->|"get_audio_features()"| Fill["Filling"]
        
        TP -->|"tokenizer()"| BERT["BERT"]
        TP -->|"tokenizer()"| RoBERTa["RoBERTa"]
        TP -->|"tokenizer()"| BART["BART"]
        TP -->|"select_text()"| Augment["Text Augmentation"]
    end
```

Sources: [src/laion_clap/training/data.py:848-895]()

## Dataset Loading System

The CLAP data processing pipeline supports two primary dataset types:

1. **WebDataset** - The primary method that efficiently loads data from TAR archives
2. **Toy Dataset** - A simplified dataset for testing and development

The dataset loading process is orchestrated by the `get_data()` function which returns training and validation data loaders.

```mermaid
flowchart TD
    GetData["get_data()"] --> LoadLabels["load_class_label()"]
    GetData --> DatasetType{"dataset_type"}
    
    DatasetType -->|"webdataset"| GetPaths["get_tar_path_from_dataset_name()"]
    DatasetType -->|"toy"| ToyLoad["get_toy_dataset()"]
    
    GetPaths --> TrainPaths["train_data paths"]
    GetPaths --> ValPaths["val_data paths"]
    
    TrainPaths --> GetWDS["get_wds_dataset()"]
    ValPaths --> GetWDS
    
    GetWDS --> DataInfo["DataInfo(dataloader, sampler)"]
    ToyLoad --> DataInfo
```

Sources: [src/laion_clap/training/data.py:848-895]()

### WebDataset Pipeline Construction

For efficient data loading from TAR archives, CLAP uses WebDataset with a customized pipeline. The pipeline handles sharding, shuffling, and parallel processing:

```mermaid
flowchart LR
    subgraph "WebDataset Pipeline"
        Shards["Input Shards"] --> ShardList["wds.SimpleShardList"]
        ShardList --> TrainEval{"is_train?"}
        
        TrainEval -->|"Yes"| DetShuffle["wds.detshuffle()"]
        DetShuffle --> SplitNode["wds.split_by_node"]
        SplitNode --> SplitWorker1["wds.split_by_worker"]
        SplitWorker1 --> TarSamples1["wds.tarfile_to_samples"]
        TarSamples1 --> SampleShuffle["wds.shuffle()"]
        
        TrainEval -->|"No"| SplitWorker2["wds.split_by_worker"]
        SplitWorker2 --> TarSamples2["wds.tarfile_to_samples"]
        
        SampleShuffle --> Decode["wds.decode()"]
        TarSamples2 --> Decode
        
        Decode --> Batched["wds.batched()"]
        Batched --> WebLoader["wds.WebLoader"]
    end
```

Sources: [src/laion_clap/training/data.py:629-787]()

### Dataset Size Calculation

To efficiently manage data, CLAP calculates dataset sizes from metadata or size files:

```mermaid
flowchart TD
    GetSize["get_dataset_size()"] --> Shards{"shards type"}
    
    Shards -->|"list"| RecursList["Recurse for each shard"]
    Shards -->|"string"| SizeFile{"sizefilepath exists?"}
    
    SizeFile -->|"Yes"| LoadJSON["Load sizes.json"]
    SizeFile -->|"No"| CheckLen["Check for __len__ file"]
    
    LoadJSON --> SumSizes["Sum sizes for shards"]
    CheckLen --> ReadLen["Read length from file"]
    
    SumSizes --> ReturnSize["Return total_size, num_shards"]
    ReadLen --> ReturnSize
```

Sources: [src/laion_clap/training/data.py:258-308]()

## Audio Processing Pipeline

Audio processing in CLAP converts raw audio into feature representations suitable for the model:

```mermaid
flowchart TD
    AudioData["Raw Audio Data"] --> Convert["int16_to_float32()"]
    Convert --> Features["get_audio_features()"]
    
    Features --> CheckLength{"Check audio length"}
    
    CheckLength -->|"Too long"| TruncMethod{"data_truncating method"}
    TruncMethod -->|"rand_trunc"| RandTrunc["Random Truncation"]
    TruncMethod -->|"fusion"| Fusion["Multi-view Fusion"]
    
    Fusion --> MelSpec1["get_mel()"]
    MelSpec1 --> SplitChunks["Split to chunks"]
    SplitChunks --> StackViews["Stack 4 views"]
    
    CheckLength -->|"Too short"| FillMethod{"data_filling method"}
    FillMethod -->|"repeatpad"| RepeatPad["Repeat + Zero Pad"]
    FillMethod -->|"pad"| Pad["Zero Padding"]
    FillMethod -->|"repeat"| Repeat["Repeat Audio"]
    
    RandTrunc --> PackSample["Pack into sample dict"]
    StackViews --> PackSample
    RepeatPad --> PackSample
    Pad --> PackSample
    Repeat --> PackSample
```

Sources: [src/laion_clap/training/data.py:363-506]()

### Mel Spectrogram Extraction

The core feature representation used in CLAP is the Mel spectrogram, extracted using `get_mel()`:

```mermaid
flowchart LR
    AudioInput["Audio Waveform"] --> MelTransform["MelSpectrogram Transform"]
    MelTransform --> LogScale["AmplitudeToDB"]
    LogScale --> Transpose["Transpose (T, n_mels)"]
```

Key parameters for Mel spectrogram extraction:

| Parameter | Description | Typical Value |
|-----------|-------------|---------------|
| sample_rate | Audio sample rate | 16000 - 48000 Hz |
| n_fft/window_size | FFT window size | 1024 |
| hop_size | Frame hop length | 320 |
| mel_bins | Number of Mel bands | 64 - 128 |
| fmin | Minimum frequency | 0 Hz |
| fmax | Maximum frequency | 8000 - 24000 Hz |

Sources: [src/laion_clap/training/data.py:363-399]()

### Audio Data Truncating and Filling

CLAP handles audio clips of variable lengths through truncating and filling methods:

1. **Truncating methods** (for audio longer than maximum length):
   - `rand_trunc`: Randomly crops the audio to maximum length
   - `fusion`: Creates 4 views of the audio (shrunk, front, middle, back)

2. **Filling methods** (for audio shorter than maximum length):
   - `repeatpad`: Repeats the audio and pads with zeros
   - `pad`: Pads with zeros
   - `repeat`: Repeats the audio until it reaches maximum length

Sources: [src/laion_clap/training/data.py:400-506]()

## Text Processing Pipeline

Text processing transforms raw text into tokenized representations for the text encoder:

```mermaid
flowchart TD
    RawText["Raw Text JSON"] --> SelectText["select_text()"]
    SelectText --> AugmentType{"text_augment_selection"}
    
    AugmentType -->|"none"| OrigText["Original Text"]
    AugmentType -->|"all"| AllAug["All Augmented Text"]
    AugmentType -->|"augment_only"| T5Aug["T5 Augmented Text"]
    
    OrigText --> TextChoice["Random choice if multiple"]
    AllAug --> TextChoice
    T5Aug --> TextChoice
    
    TextChoice --> Tokenize["tokenizer()"]
    
    Tokenize --> TokenizerType{"tmodel type"}
    TokenizerType -->|"transformer"| CLIPToken["CLIP Tokenizer"]
    TokenizerType -->|"bert"| BERTToken["BERT Tokenizer"]
    TokenizerType -->|"roberta"| RoBERTaToken["RoBERTa Tokenizer"]
    TokenizerType -->|"bart"| BARTToken["BART Tokenizer"]
```

Sources: [src/laion_clap/training/data.py:48-85](), [src/laion_clap/training/data.py:509-530]()

### Tokenization Systems

CLAP supports multiple tokenization systems for text processing:

| Tokenizer | Model | Max Length | Implementation |
|-----------|-------|------------|----------------|
| transformer | CLIP's tokenizer | 77 | `clip_tokenizer()` |
| bert | BERT-base-uncased | 77 | HuggingFace's `BertTokenizer` |
| roberta | RoBERTa-base | 77 | HuggingFace's `RobertaTokenizer` |
| bart | BART-base | 77 | HuggingFace's `BartTokenizer` |

The tokenization process handles padding, truncation, and tensor conversion:

```
text → tokenizer(text, tmodel) → tokenized representation
```

Sources: [src/laion_clap/training/data.py:44-85]()

### Text Augmentation Selection

CLAP supports different text augmentation strategies through the `select_text()` function:

| Strategy | Description |
|----------|-------------|
| none | Uses original text without augmentation |
| all | Uses all available augmented text |
| augment_only | Prefers T5-augmented text when available |

Sources: [src/laion_clap/training/data.py:509-530]()

## Sample Preprocessing and Batch Collation

Individual samples are preprocessed and then collated into batches for efficient training:

```mermaid
flowchart TD
    Batch["Raw Batch"] --> Preprocess["preprocess_single()"]
    Preprocess --> AudioProc["Audio Processing"]
    Preprocess --> TextProc["Text Processing"]
    Preprocess --> ClassLabel["Class Label Processing"]
    
    AudioProc --> ExtractAudio["Extract audio_data"]
    ExtractAudio --> ConvertFormat["int16_to_float32"]
    ConvertFormat --> GetFeatures["get_audio_features()"]
    
    TextProc --> ExtractText["Extract json_dict_raw"]
    ExtractText --> SelectAugment["select_text()"]
    SelectAugment --> TokenizeText["tokenizer()"]
    
    ClassLabel --> CreateZeros["Create zeros array"]
    CreateZeros --> SetLabels["Set 1s for matching tags"]
    SetLabels --> ToTensor["Convert to tensor"]
    
    GetFeatures --> CollateDict["Collate into batch_dict"]
    TokenizeText --> CollateDict
    ToTensor --> CollateDict
```

Sources: [src/laion_clap/training/data.py:533-581](), [src/laion_clap/training/data.py:584-626]()

### Sample Structure

After preprocessing, each sample contains the following key elements:

| Key | Description | Type |
|-----|-------------|------|
| waveform | Audio waveform data | torch.Tensor |
| longer | Flag indicating if original audio was longer than max_len | torch.Tensor |
| mel_fusion | Mel spectrogram data (when using fusion) | torch.Tensor |
| full_text | Original full text description | str or list |
| raw_text | Selected raw text (after augmentation) | str |
| text | Tokenized text | dict or torch.Tensor |
| class_label | One-hot encoded class labels | torch.Tensor |
| audio_name | Audio filename | str |
| text_name | Text filename | str |
| audio_orig_sr | Original audio sample rate | int |

Sources: [src/laion_clap/training/data.py:533-581]()

## Class Label Mapping System

CLAP uses class label mappings to convert between text classes and numerical indices:

```mermaid
flowchart LR
    subgraph "Class Label Mapping System"
        ClassPath["class_label_path"] --> LoadClass["load_class_label()"]
        LoadClass --> ClassDict["class_index_dict"]
        
        JsonRaw["JSON tags"] --> Filter["Filter through class_index_dict"]
        Filter --> Zeros["Initialize zeros array"]
        Zeros --> SetOnes["Set 1s for matching tags"]
        SetOnes --> OneHot["One-hot encoded tensor"]
    end
    
    subgraph "Dataset Label Files"
        FSD["FSD50k_class_labels_indices.json"]
        Urban["UrbanSound8K_class_labels_indices.json"]
        AudioSet["audioset_class_labels_indices.json"]
        ESC["ESC50_class_labels_indices.json"]
    end
    
    ClassPath --> FSD
    ClassPath --> Urban
    ClassPath --> AudioSet
    ClassPath --> ESC
```

Sources: [src/laion_clap/training/data.py:572-575](), [class_labels/FSD50k_class_labels_indices.json](), [class_labels/UrbanSound8K_class_labels_indices.json](), [class_labels/audioset_fsd50k_class_labels_indices.json](), [class_labels/ESC50_class_labels_indices.json](), [class_labels/audioset_class_labels_indices.json]()

## Integration with Training System

The data processing system connects directly with the training pipeline:

```mermaid
flowchart TD
    subgraph "Training Process"
        TrainEpoch["train_one_epoch()"]
        Dataloader["data['train'].dataloader"]
        BatchIteration["for i, batch in enumerate(dataloader)"]
    end
    
    subgraph "Data Processing"
        GetData["get_data()"]
        WDSDataset["get_wds_dataset()"]
        ToyDataset["get_toy_dataset()"]
        Pipeline["WebDataset Pipeline"]
        Collation["collate_fn_with_preprocess()"]
    end
    
    GetData --> WDSDataset
    GetData --> ToyDataset
    WDSDataset --> Pipeline
    Pipeline --> Collation
    
    GetData --> Dataloader
    Dataloader --> BatchIteration
    BatchIteration --> TrainEpoch
```

During training, processed batches are fed to the model in the following format:

```
batch → model(audios, texts, device) → audio_features, text_features
```

Sources: [src/laion_clap/training/data.py:848-895](), [src/laion_clap/training/train.py:47-263]()

## Toy Dataset for Testing

For testing and development, CLAP includes a `ToyDataset` class that creates a simplified dataset:

```mermaid
flowchart TD
    ToyDS["ToyDataset"] --> H5["Load H5 File"]
    ToyDS --> IPC["Load IPC File"]
    
    IPC --> GenQueue["generate_queue()"]
    GenQueue --> ClassSample["Sample from classes"]
    
    H5 --> GetItem["__getitem__()"]
    GetItem --> LoadWav["Load waveform"]
    LoadWav --> GetTarget["Get target"]
    GetTarget --> PromptText["prompt_text()"]
    
    PromptText --> AudioSet["AudioSet mapping"]
    AudioSet --> GenText["Generate text description"]
    
    GenText --> RetDict["Return sample dict"]
    LoadWav --> MelSpec["get_mel()"]
    MelSpec --> RetDict
```

The toy dataset allows testing of the CLAP model with a manageable amount of data, using AudioSet mappings to generate text descriptions from audio class labels.

Sources: [src/laion_clap/training/data.py:112-250]()

## Conclusion

The data processing system in CLAP efficiently handles the loading, preprocessing, and batching of audio and text data for contrastive learning. It supports various dataset formats, audio processing methods, text tokenization approaches, and batch collation techniques to accommodate different training scenarios.

This modular design allows CLAP to work with diverse audio-text datasets while providing consistent feature representations for joint embedding learning.

---

# Page: Contrastive Learning

# Contrastive Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/laion_clap/training/__init__.py](src/laion_clap/training/__init__.py)
- [src/laion_clap/training/audioset_textmap.npy](src/laion_clap/training/audioset_textmap.npy)
- [src/laion_clap/training/data.py](src/laion_clap/training/data.py)
- [src/laion_clap/training/distributed.py](src/laion_clap/training/distributed.py)
- [src/laion_clap/training/logger.py](src/laion_clap/training/logger.py)
- [src/laion_clap/training/lp_train.py](src/laion_clap/training/lp_train.py)
- [src/laion_clap/training/params.py](src/laion_clap/training/params.py)
- [src/laion_clap/training/scheduler.py](src/laion_clap/training/scheduler.py)
- [src/laion_clap/training/train.py](src/laion_clap/training/train.py)

</details>



This document describes the contrastive learning approach implemented in the LAION-AI/CLAP (Contrastive Language-Audio Pretraining) codebase. It explains how audio and text representations are aligned in a shared embedding space through contrastive learning techniques, loss functions, and optimization strategies. For information about data processing aspects, see [Data Processing](#3.1), and for evaluation methods, see [Evaluation System](#4).

## 1. Contrastive Learning Overview

Contrastive learning in CLAP aims to train models that map audio and text into a shared embedding space where semantically similar audio-text pairs are positioned closer together while dissimilar pairs are pushed apart. This is accomplished by maximizing the similarity between matching audio-text pairs and minimizing similarity between non-matching pairs.

```mermaid
graph TD
    subgraph "Contrastive Learning Process"
        Audio["Audio Input"] --> AudioEncoder["Audio Encoder"]
        Text["Text Input"] --> TextEncoder["Text Encoder"]
        
        AudioEncoder --> AudioFeatures["Audio Features"]
        TextEncoder --> TextFeatures["Text Features"]
        
        AudioFeatures --> SimMatrix["Similarity Matrix"]
        TextFeatures --> SimMatrix
        
        SimMatrix --> ContrastiveLoss["Contrastive Loss"]
        ContrastiveLoss --> Backprop["Backpropagation"]
        
        Backprop --> AudioEncoder
        Backprop --> TextEncoder
    end
```

Sources: [src/laion_clap/training/train.py:47-125](). [src/laion_clap/training/train.py:504-573]().

## 2. Contrastive Loss Function

The core of CLAP's training process is the contrastive loss function, which is implemented through the `ClipLoss` class. This loss function encourages the model to maximize the similarity between matching audio-text pairs while minimizing similarity for non-matching pairs.

### 2.1 Loss Implementation

The contrastive loss computation is performed by calculating the cross-entropy loss between the similarity matrix and the ground truth (identity matrix), which assumes that the correct pairing is along the diagonal of the similarity matrix.

```mermaid
flowchart TD
    subgraph "ClipLoss Computation"
        AF["Audio Features"] -->|Matrix Multiply| ATP["Audio-to-Text Projection"]
        TF["Text Features"] -->|Matrix Multiply| TTP["Text-to-Audio Projection"]
        
        ATP --> AL["Audio-to-Text Logits"]
        TTP --> TL["Text-to-Audio Logits"]
        
        AL --> CEL1["Cross Entropy Loss 1"]
        TL --> CEL2["Cross Entropy Loss 2"]
        
        GT["Ground Truth\n(Identity Matrix)"] --> CEL1
        GT --> CEL2
        
        CEL1 --> TCL["Total Contrastive Loss"]
        CEL2 --> TCL
    end
```

The loss calculation in CLAP includes options for:

1. **Local vs. Global Loss**: 
   - Local loss uses only the features within the current batch
   - Global loss gathers features across all devices for distributed training

2. **MLP Loss Option**: When enabled, uses additional projection layers for both audio and text features, resulting in a four-term loss function.

```python
# Basic contrastive loss (without MLP)
total_loss = (F.cross_entropy(logits_per_audio, labels) + 
              F.cross_entropy(logits_per_text, labels)) / 2

# MLP contrastive loss (with MLP projections)
total_loss = (F.cross_entropy(a_logits_per_audio, labels) +
              F.cross_entropy(a_logits_per_text, labels) +
              F.cross_entropy(t_logits_per_audio, labels) +
              F.cross_entropy(t_logits_per_text, labels)) / 4
```

Sources: [src/laion_clap/training/train.py:99-123](). [src/laion_clap/training/train.py:504-573]().

### 2.2 Similarity Calculation and Logit Scaling

The similarity between audio and text features is calculated using a dot product, which is then scaled by a learnable parameter called `logit_scale`. This scaling factor helps stabilize training and is clamped between 0 and ln(100) to prevent numerical instability.

```python
# Calculating scaled similarities 
logits_per_audio = logit_scale_a * audio_features @ text_features.t()
logits_per_text = logits_per_audio.t()
```

The logit scale is clamped after every optimization step:

```python
# Clamping the logit scale
unwrap_model(model).logit_scale_a.clamp_(0, math.log(100))
```

Sources: [src/laion_clap/training/train.py:155-159](). [src/laion_clap/training/train.py:545-547]().

## 3. Training Process

The training process for CLAP involves processing batches of audio-text pairs, calculating features and loss, and updating model parameters. The `train_one_epoch` function coordinates this entire process.

### 3.1 Forward Pass and Feature Extraction

During the forward pass, audio and text inputs are processed by their respective encoders to produce feature vectors. These features are then used to calculate the contrastive loss.

```mermaid
sequenceDiagram
    participant Data as DataLoader
    participant Model as CLAP Model
    participant Loss as ClipLoss
    participant Optim as Optimizer
    
    Data->>Model: audio_batch, text_batch
    Model->>Model: extract audio features
    Model->>Model: extract text features
    Model->>Loss: audio_features, text_features, logit_scales
    Loss->>Loss: calculate similarity matrices
    Loss->>Loss: compute contrastive loss
    Loss->>Optim: backpropagate gradients
    Optim->>Model: update parameters
    Model->>Model: clamp logit scales
```

The model outputs the following components during the forward pass:
- `audio_features`: Normalized audio embeddings
- `text_features`: Normalized text embeddings
- `audio_features_mlp`: Optional MLP-projected audio features
- `text_features_mlp`: Optional MLP-projected text features
- `logit_scale_a`: Learnable temperature parameter for audio-to-text similarity
- `logit_scale_t`: Learnable temperature parameter for text-to-audio similarity (if using MLP loss)

Sources: [src/laion_clap/training/train.py:99-108](). [src/laion_clap/training/train.py:47-64]().

### 3.2 Gradient Calculation and Parameter Updates

After computing the contrastive loss, the gradients are calculated and used to update the model parameters. The codebase supports various optimization techniques:

1. **Automatic Mixed Precision (AMP)**: Optional feature that can be enabled to speed up training
2. **Distributed Training**: Support for both Horovod and PyTorch DDP
3. **Gradient Synchronization**: When using distributed training, gradients can be synchronized across devices

```python
# Example of gradient calculation and parameter update with AMP
if scaler is not None:
    scaler.scale(total_loss).backward()
    scaler.step(optimizer)
    scaler.update()
else:
    total_loss.backward()
    optimizer.step()
```

Sources: [src/laion_clap/training/train.py:124-153](). [src/laion_clap/training/distributed.py:62-139]().

## 4. Optimization Strategies

CLAP employs several optimization strategies to improve training stability and efficiency.

### 4.1 Learning Rate Scheduling

The codebase implements a cosine learning rate schedule with warmup. This schedule gradually increases the learning rate during a warmup phase and then decreases it following a cosine curve.

```python
def cosine_lr(optimizer, base_lr, warmup_length, steps):
    def _lr_adjuster(step):
        if step < warmup_length:
            lr = _warmup_lr(base_lr, warmup_length, step)
        else:
            e = step - warmup_length
            es = steps - warmup_length
            lr = 0.5 * (1 + np.cos(np.pi * e / es)) * base_lr
        assign_learning_rate(optimizer, lr)
        return lr
    return _lr_adjuster
```

Sources: [src/laion_clap/training/scheduler.py:13-23](). [src/laion_clap/training/train.py:80-86]().

### 4.2 Weight Loss Kappa Parameter

The CLAP implementation allows for a weighted contrastive loss through the `kappa` parameter. When `kappa` is non-zero, it adjusts the weight of the contrastive loss components, potentially balancing the contribution of different parts of the loss.

```python
loss = ClipLoss(
    local_loss=args.local_loss,
    gather_with_grad=args.gather_with_grad,
    cache_labels=True,
    rank=args.rank,
    world_size=args.world_size,
    use_horovod=args.horovod,
    mlp_loss=args.clap_mlploss,
    weight_loss_kappa=args.kappa,
)
```

Sources: [src/laion_clap/training/train.py:53-62](). [src/laion_clap/training/params.py:487-490]().

## 5. Evaluation Metrics

During training, CLAP calculates various metrics to assess model performance, particularly on audio-text retrieval tasks.

### 5.1 Retrieval Metrics

The primary evaluation metrics focus on retrieval capabilities:

1. **Mean/Median Rank**: Average/median position of the correct match in the ranked list of possibilities
2. **Recall@K (R@K)**: Percentage of queries where the correct match is in the top K results
3. **Mean Average Precision at 10 (mAP@10)**: Average precision for the top 10 retrieved items

These metrics are calculated for both audio-to-text and text-to-audio retrieval directions.

```python
# Example of retrieval metrics calculation
metrics[f"{name}_mean_rank"] = preds.mean() + 1
metrics[f"{name}_median_rank"] = np.floor(np.median(preds)) + 1
for k in [1, 5, 10]:
    metrics[f"{name}_R@{k}"] = np.mean(preds < k)
metrics[f"{name}_mAP@10"] = np.mean(np.where(preds < 10, 1 / (preds + 1), 0.0))
```

The model's performance is tracked during training, and metrics are logged and can be visualized using TensorBoard or Weights & Biases.

Sources: [src/laion_clap/training/train.py:565-572](). [src/laion_clap/training/train.py:246-258]().

## 6. Configuration Options

CLAP offers several configuration options related to contrastive learning that can be adjusted via command-line arguments:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `--local-loss` | Calculate loss with local features instead of global features | False |
| `--gather-with-grad` | Enable full distributed gradient for feature gather | False |
| `--clap-mlploss` | Use MLP loss for CLAP model | False |
| `--kappa` | Weight parameter in the weighted contrastive loss | 0 |

These options allow for customization of the contrastive learning approach based on the specific requirements of the audio-text alignment task.

Sources: [src/laion_clap/training/params.py:329-345](). [src/laion_clap/training/params.py:487-512]().

## 7. Putting It All Together

The contrastive learning process implemented in CLAP effectively aligns audio and text embeddings by optimizing a contrastive loss function. The training loop coordinates data processing, feature extraction, loss calculation, and parameter updates while tracking various metrics to assess model performance.

The implementation includes support for different model architectures, optimization strategies, and evaluation approaches, making it a versatile framework for audio-text alignment tasks.

```mermaid
graph TD
    subgraph "CLAP Contrastive Learning Architecture"
        Audio["Audio Input"] --> AudioProcessor["Audio Processor"]
        Text["Text Input"] --> TextProcessor["Text Tokenizer"]
        
        AudioProcessor --> AE["Audio Encoder\n(HTSAT/PANN)"]
        TextProcessor --> TE["Text Encoder\n(RoBERTa/BERT)"]
        
        AE --> AF["Audio Features"]
        TE --> TF["Text Features"]
        
        AF --> MLP_A["Optional MLP\nProjection (Audio)"]
        TF --> MLP_T["Optional MLP\nProjection (Text)"]
        
        AF --> SM["Similarity Matrix"]
        TF --> SM
        MLP_A --> SM_MLP["MLP Similarity Matrix"]
        MLP_T --> SM_MLP
        
        SM --> CL["ClipLoss"]
        SM_MLP --> CL
        
        CL --> RM["Retrieval Metrics"]
    end
```

Sources: [src/laion_clap/training/train.py:47-265](). [src/laion_clap/training/train.py:504-573]().

In summary, the contrastive learning approach in CLAP enables effective alignment of audio and text representations by maximizing similarity between matched pairs and minimizing similarity between unmatched pairs. This creates a shared embedding space that can be used for various downstream tasks such as audio-text retrieval and zero-shot classification.

---

# Page: Linear Probing

# Linear Probing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/laion_clap/evaluate/eval_dcase.py](src/laion_clap/evaluate/eval_dcase.py)
- [src/laion_clap/evaluate/eval_linear_probe.py](src/laion_clap/evaluate/eval_linear_probe.py)
- [src/laion_clap/training/__init__.py](src/laion_clap/training/__init__.py)
- [src/laion_clap/training/audioset_textmap.npy](src/laion_clap/training/audioset_textmap.npy)
- [src/laion_clap/training/distributed.py](src/laion_clap/training/distributed.py)
- [src/laion_clap/training/infer_demo.py](src/laion_clap/training/infer_demo.py)
- [src/laion_clap/training/logger.py](src/laion_clap/training/logger.py)
- [src/laion_clap/training/lp_main.py](src/laion_clap/training/lp_main.py)
- [src/laion_clap/training/lp_train.py](src/laion_clap/training/lp_train.py)
- [src/laion_clap/training/main.py](src/laion_clap/training/main.py)
- [src/laion_clap/training/params.py](src/laion_clap/training/params.py)
- [src/laion_clap/training/scheduler.py](src/laion_clap/training/scheduler.py)

</details>



## Purpose and Scope

This document explains linear probing in the CLAP (Contrastive Language-Audio Pretraining) system. Linear probing is an evaluation technique used to assess the quality of learned representations by training a simple classifier on top of frozen feature embeddings. In CLAP, linear probing serves as both an evaluation method during training and a standalone evaluation approach. This document covers the architecture, implementation, training process, and usage of linear probing within the CLAP system.

For information about zero-shot classification evaluation, see [Zero-Shot Classification](#4.1). For information about retrieval evaluation, see [Retrieval Evaluation](#4.2).

## Linear Probe Architecture

Linear probing in CLAP involves taking a pre-trained CLAP model, freezing its parameters, and training a simple linear classifier (or a small MLP) on top of the audio embeddings. This approach tests how well the audio embedding space captures semantic information that can be used for downstream classification tasks.

```mermaid
flowchart TB
    subgraph "LinearProbe Model Architecture"
        CLAP["CLAP_Module"]
        LP["Linear Probe Layer"]
        CLAP -->|"Audio Embeddings (512-dim)"| LP
        LP -->|"Class Predictions"| Output["Class Probabilities"]
    end

    subgraph "Configuration Options"
        MLP["Optional MLP (--lp_mlp)"]
        Freeze["Freeze CLAP (--lp_freeze)"]
        Act["Activation Function (--lp_act)"]
    end

    MLP -.-> LP
    Freeze -.-> CLAP
    Act -.-> LP
```

Sources: [src/laion_clap/training/lp_main.py:414-443](). [src/laion_clap/evaluate/eval_linear_probe.py:287-320]().

The LinearProbe class wraps a pre-trained CLAP model and adds a classification layer on top. Several configuration options control the probe's behavior:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--lp_mlp` | Use MLP instead of linear layer | False |
| `--lp_freeze` | Freeze CLAP model parameters | False |
| `--lp_act` | Activation function | None |
| `--lp_out_ch` | Output channels (classes) | Auto-determined from class labels |
| `--lp_lr` | Learning rate for linear probe | 1e-4 |
| `--lp_loss` | Loss function | "bce" (binary cross-entropy) |
| `--lp_metrics` | Evaluation metrics | "map,mauc,acc" |

The class labels and their mappings are loaded from a specified file path via the `--class_label_path` parameter.

Sources: [src/laion_clap/training/params.py:453-486](). [src/laion_clap/training/lp_main.py:425-434]().

## Linear Probing Process

### Model Creation and Configuration

```mermaid
flowchart TD
    subgraph "Linear Probe Initialization"
        CreateCLAP["Create CLAP model
        with pre-trained weights"]
        CreateLP["Create LinearProbe model
        wrapping CLAP"]
        LoadLabels["Load class labels
        from specified path"]
        ConfigOpt["Configure optimizer
        (different strategies)"]
    end

    CreateCLAP --> CreateLP
    LoadLabels --> CreateLP
    CreateLP --> ConfigOpt

    subgraph "Optimization Strategies"
        Freeze["Freeze strategy:
        All CLAP parameters frozen"]
        Split["Split strategy:
        Different learning rates
        for different components"]
        Standard["Standard strategy:
        Single learning rate"]
    end

    ConfigOpt --> Freeze
    ConfigOpt --> Split 
    ConfigOpt --> Standard
```

Sources: [src/laion_clap/training/lp_main.py:306-359](). [src/laion_clap/evaluate/eval_linear_probe.py:287-359]().

### Training Loop

The linear probe training process follows a standard training loop but with some specialized handling:

1. **Model Freezing Options**: The user can choose to freeze all CLAP parameters or allow some parameters to be updated.
2. **Split Optimization**: Optionally uses different optimizers and learning rates for pre-trained parameters versus newly added parameters.
3. **Text Freezing**: Text encoder parameters can be frozen separately from audio encoder parameters.

```mermaid
flowchart LR
    subgraph "Linear Probe Training Loop"
        Data["Load Audio Data
        + Class Labels"]
        Forward["Forward Pass
        1. Audio → CLAP → Embeddings
        2. Embeddings → LP → Predictions"]
        Loss["Compute Loss
        (BCE/CrossEntropy)"]
        Backward["Backward Pass
        (with parameter freezing)"]
        Update["Update Parameters
        (LP and optionally CLAP)"]
        Evaluate["Evaluate Performance
        (map, accuracy, etc.)"]
    end

    Data --> Forward --> Loss --> Backward --> Update --> Evaluate
    Evaluate --> |"Next Epoch"| Data
```

Sources: [src/laion_clap/training/lp_train.py:49-196](). [src/laion_clap/training/lp_main.py:428-487]().

### Training Function

The `train_one_epoch` function in `lp_train.py` manages a single training epoch:

1. Sets up the training environment (autocast for mixed precision, data sampling)
2. Iterates through data batches
3. Computes predictions and loss
4. Updates model parameters
5. Logs metrics and updates learning rate schedules

A key difference from standard CLAP training is that the input is structured differently. Instead of paired audio-text data, linear probing uses audio and class labels.

Sources: [src/laion_clap/training/lp_train.py:49-196]().

### Parameter Freezing Logic

When `lp_freeze` is enabled, the CLAP parameters are frozen, and only the linear probe layer is trained. This is controlled by the parameter configuration logic:

```mermaid
flowchart TD
    subgraph "Parameter Configuration"
        CheckFreeze{"--lp_freeze enabled?"}
        FreezeAll["Freeze all CLAP parameters"]
        ConfigureParams["Set requires_grad=False
        for CLAP parameters"]
        ConfigureLPOnly["Only linear probe
        parameters trainable"]
        SplitParams["Configure different parameter groups:
        1. CLAP parameters (may be frozen)
        2. Linear probe parameters"]
    end
    
    CheckFreeze -->|"Yes"| FreezeAll --> ConfigureParams --> ConfigureLPOnly
    CheckFreeze -->|"No"| SplitParams
```

Sources: [src/laion_clap/training/lp_main.py:127-283](). [src/laion_clap/evaluate/eval_linear_probe.py:127-290]().

## Evaluation Process

The evaluation process for linear probing:

1. Passes validation data through the model
2. Collects predictions and ground truth labels
3. Computes evaluation metrics (MAP, AUC, accuracy)
4. Updates best metrics and checkpoints

```mermaid
flowchart LR
    subgraph "Linear Probe Evaluation"
        ValData["Load Validation Data"]
        Forward["Forward Pass
        (Audio → CLAP → LP → Predictions)"]
        GatherFeatures["Gather Features
        (for distributed training)"]
        CalcMetrics["Calculate Metrics
        (map, mauc, acc)"]
        LogResults["Log Results"]
        UpdateCheckpoints["Update Best Checkpoints"]
    end

    ValData --> Forward --> GatherFeatures --> CalcMetrics --> LogResults --> UpdateCheckpoints
```

Sources: [src/laion_clap/training/lp_train.py:198-292](). [src/laion_clap/evaluate/eval_linear_probe.py:415-487]().

### Evaluation Metrics

Linear probing uses several evaluation metrics to assess classifier performance:

1. **MAP (Mean Average Precision)**: Evaluates ranking quality across all classes
2. **MAUC (Mean Area Under the Curve)**: Average AUC across all classes
3. **Accuracy**: Standard classification accuracy

These metrics are computed by the `LPMetrics` class, which is instantiated with the metric names specified in `args.lp_metrics`.

Sources: [src/laion_clap/training/lp_train.py:211-259](). [src/laion_clap/training/params.py:476-482]().

## Checkpoint Management

Linear probing includes a sophisticated checkpoint management system that can save:

1. Regular checkpoints at specified intervals
2. The most recent checkpoint
3. Top-performing checkpoints based on specified metrics

```mermaid
flowchart TD
    subgraph "Checkpoint Management"
        Evaluate["Evaluate Model"]
        CheckTopK{"Is Top-K Performance?"}
        UpdateMetrics["Update Top-K Metrics Dictionary"]
        MaintainCkpts["Maintain Checkpoint Files
        (shift existing checkpoints)"]
        SaveTopK["Save New Top-K Checkpoint"]
        SaveRegular["Save Regular Checkpoint 
        (at frequency or final)"]
        SaveLatest["Save Latest Checkpoint"]
    end

    Evaluate --> CheckTopK
    CheckTopK -->|"Yes"| UpdateMetrics --> MaintainCkpts --> SaveTopK
    CheckTopK -->|"No"| SaveRegular
    SaveRegular --> SaveLatest
```

Sources: [src/laion_clap/evaluate/eval_linear_probe.py:42-109](). [src/laion_clap/training/lp_main.py:463-487]().

## Usage Examples

### Basic Linear Probe Evaluation

To evaluate a pre-trained CLAP model with linear probing:

1. Choose a pre-trained model checkpoint
2. Configure the linear probe options
3. Run the evaluation

The `eval_linear_probe.py` script can evaluate multiple checkpoints automatically, ranking their performance:

```
python -m evaluate.eval_linear_probe \
    --pretrained /path/to/checkpoints/ \
    --lp_freeze \
    --epochs 10 \
    --lp_lr 1e-3 \
    --batch-size 64 \
    --lp_metrics map,acc \
    --class_label_path /path/to/class_labels.json
```

Sources: [src/laion_clap/evaluate/eval_linear_probe.py:132-266]().

### Using Linear Probing During Training

Linear probing can also be used during CLAP training to monitor representation quality:

```
python -m training.lp_main \
    --pretrained /path/to/checkpoint.pt \
    --lp_freeze \
    --epochs 5 \
    --val-frequency 1 \
    --datasetnames AudioSet \
    --class_label_path /path/to/audioset_class_labels.json
```

Sources: [src/laion_clap/training/lp_main.py:293-399]().

## Implementation Details

### Linear Probe Loss Functions

The linear probe uses different loss functions depending on the task:

1. **BCE (Binary Cross-Entropy)**: Used for multi-label classification tasks
2. **Cross-Entropy**: Used for single-label classification tasks

The loss function is determined by the `--lp_loss` parameter.

Sources: [src/laion_clap/training/lp_train.py:55](). [src/laion_clap/training/params.py:474]().

### Performance Tracking

The system keeps track of the best performance across metrics and can save top-performing models. The `update_top_k_performance` function handles this logic, maintaining a sorted list of the top-K performing checkpoints.

Sources: [src/laion_clap/evaluate/eval_linear_probe.py:53-109](). [src/laion_clap/training/lp_main.py:463-487]().

## Integration with CLAP Evaluation System

Linear probing is one of three primary evaluation methods in the CLAP system, alongside zero-shot classification and retrieval evaluation. 

```mermaid
flowchart TB
    subgraph "CLAP Evaluation Methods"
        Zero["Zero-Shot Classification
        (No training required)"]
        Retrieval["Retrieval Evaluation
        (Audio-to-Text and Text-to-Audio)"]
        LP["Linear Probing
        (Supervised classification)"]
    end

    CLAP["CLAP Model"] --> Zero
    CLAP --> Retrieval
    CLAP --> LP

    LP -->|"Requires"| ClassLabels["Class Label Mappings"]
    LP -->|"Requires"| TrainData["Training Data"]
```

Sources: [src/laion_clap/evaluate/eval_linear_probe.py:287-320](). [src/laion_clap/training/lp_main.py:306-359]().

Linear probing provides a more thorough evaluation of the learned representations than zero-shot methods, as it directly measures how well these representations can be used for downstream classification tasks. It's particularly useful for comparing different CLAP model architectures and training strategies.

---

# Page: Evaluation System

# Evaluation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [class_labels/VGGSound_class_labels_indices.json](class_labels/VGGSound_class_labels_indices.json)
- [src/laion_clap/evaluate/eval_retrieval_main.py](src/laion_clap/evaluate/eval_retrieval_main.py)
- [src/laion_clap/evaluate/eval_zeroshot_classification.py](src/laion_clap/evaluate/eval_zeroshot_classification.py)

</details>



The Evaluation System in the LAION-AI/CLAP repository provides a standardized framework for assessing the performance of trained CLAP (Contrastive Language-Audio Pretraining) models. This document describes the system's architecture, implementation details, and usage patterns for evaluating CLAP models using various metrics and methodologies.

For information about training CLAP models, see [Training System](#3). For details about the core CLAP module implementation, see [CLAP Core Module](#2).

## System Overview

The Evaluation System offers multiple approaches to assess how well a CLAP model has learned to align audio and text representations:

1. **Zero-Shot Classification**: Evaluates the model's ability to classify audio samples into categories without explicit training on those categories.
2. **Retrieval Evaluation**: Measures the model's performance in retrieving the correct text description for an audio sample (or vice versa).
3. **Linear Probe Evaluation**: Assesses representation quality by training a simple linear classifier on top of frozen audio embeddings.

**Evaluation System Architecture**
```mermaid
graph TD
    subgraph "Evaluation System"
        ModuleFactory["create_model()"] --> ZeroShot["eval_zeroshot_classification()"]
        ModuleFactory --> Retrieval["eval_retrieval_main()"]
        ModuleFactory --> LinearProbe["eval_linear_probe()"]
        
        ClassLabels["Class Label Mappings<br>(JSON files)"] --> ZeroShot
        ClassLabels --> LinearProbe
        
        DataLoader["get_data()"] --> ZeroShot
        DataLoader --> Retrieval
        DataLoader --> LinearProbe
        
        ZeroShot --> ZSMetrics["Zero-shot metrics:<br>R@k, mAP@10, mean/median rank"]
        Retrieval --> RetMetrics["Retrieval metrics:<br>R@k, mAP@10, mean/median rank"]
        LinearProbe --> LPMetrics["Linear probe metrics:<br>Accuracy"]
    end
```

Sources: [src/laion_clap/evaluate/eval_zeroshot_classification.py](), [src/laion_clap/evaluate/eval_retrieval_main.py]()

## Zero-Shot Classification Evaluation

Zero-shot classification evaluates how well the model can classify audio into categories it wasn't explicitly trained on, using text descriptions of these categories.

**Zero-Shot Classification Process**
```mermaid
sequenceDiagram
    participant AD as "Audio Data"
    participant EM as "CLAP Model"
    participant CL as "Class Labels"
    
    Note over AD,CL: Initialization
    AD->>EM: Load audio samples
    CL->>EM: Generate text prompts (e.g. "This is a sound of [class]")
    
    Note over EM: Embedding Extraction
    EM->>EM: Extract audio embeddings
    EM->>EM: Extract text embeddings
    
    Note over EM: Similarity Computation
    EM->>EM: Compute similarities (logit_scale * audio_emb @ text_emb.T)
    
    Note over EM: Evaluation
    EM->>EM: Rank similarities
    EM->>EM: Calculate metrics (R@k, mAP@10, etc.)
```

The implementation in [`eval_zeroshot_classification.py`](src/laion_clap/evaluate/eval_zeroshot_classification.py) performs the following steps:

1. Loads a pre-trained CLAP model using `create_model()`
2. Prepares the evaluation dataset with `get_data()`
3. Extracts audio embeddings from test samples
4. Creates text prompts for each class (e.g., "This is a sound of [class_name]")
5. Extracts text embeddings for these prompts
6. Computes similarity scores between audio and text embeddings
7. Calculates evaluation metrics

Sources: [src/laion_clap/evaluate/eval_zeroshot_classification.py:28-92]()

## Retrieval Evaluation

Retrieval evaluation assesses the model's ability to match audio samples with their correct text descriptions in a bidirectional manner.

**Retrieval Evaluation Process**
```mermaid
sequenceDiagram
    participant AD as "Audio Data"
    participant EM as "CLAP Model"
    participant TD as "Text Descriptions"
    
    Note over AD,TD: Feature Extraction
    AD->>EM: Extract audio features
    TD->>EM: Extract text features
    
    Note over EM: Similarity Computation
    EM->>EM: Normalize features
    EM->>EM: Get logit scale factors
    EM->>EM: Compute audio-to-text similarities
    EM->>EM: Compute text-to-audio similarities
    
    Note over EM: Metric Calculation
    EM->>EM: Calculate Recall@k (k=1,5,10)
    EM->>EM: Calculate mAP@10
    EM->>EM: Calculate mean/median ranks
```

The implementation in [`eval_retrieval_main.py`](src/laion_clap/evaluate/eval_retrieval_main.py) follows a similar approach to zero-shot classification, but focuses on the retrieval capability of the model.

Sources: [src/laion_clap/evaluate/eval_retrieval_main.py]()

## Evaluation Metrics

The Evaluation System calculates several metrics to assess model performance:

| Metric | Description | Implementation |
|--------|-------------|----------------|
| Recall@k | Percentage of queries where the correct match is in the top k results | `metrics[f"{args.datasetnames[0]}_R@{k}"] = np.mean(preds < k)` |
| mAP@10 | Mean Average Precision at 10, considering only the top 10 retrievals | `metrics[f"{args.datasetnames[0]}_mAP@10"] = np.mean(np.where(preds < 10, 1 / (preds + 1), 0.0))` |
| Mean Rank | Average position of the correct match in the ranked list | `metrics[f"{args.datasetnames[0]}_mean_rank"] = preds.mean() + 1` |
| Median Rank | Median position of the correct match in the ranked list | `metrics[f"{args.datasetnames[0]}_median_rank"] = np.floor(np.median(preds)) + 1` |

These metrics provide different perspectives on the model's performance:
- Lower mean/median ranks indicate better performance
- Higher Recall@k and mAP@10 values indicate better performance

Sources: [src/laion_clap/evaluate/eval_zeroshot_classification.py:77-82]()

## Technical Implementation Details

### Class Label Mappings

The Evaluation System relies on class label mappings stored in JSON files, which define the categories for zero-shot classification:

```json
{"people crowd": 0, "playing mandolin": 1, "pumping water": 2, ...}
```

Each mapping associates a text description with a numerical index. These mappings are used to generate text prompts for evaluation.

Sources: [class_labels/VGGSound_class_labels_indices.json]()

### Audio-Text Similarity Computation

The similarity between audio and text embeddings is computed using:

```
logits_per_audio = (logit_scale_a * all_audio_features @ all_text_features.t())
```

Where:
- `logit_scale_a` is a learned scaling factor
- `all_audio_features` are normalized audio embeddings
- `all_text_features` are normalized text embeddings
- `@` represents matrix multiplication

This computation occurs in both zero-shot classification and retrieval evaluation.

Sources: [src/laion_clap/evaluate/eval_zeroshot_classification.py:68]()

### Text Prompt Generation

For zero-shot classification, text prompts are generated using templates:

```python
# For GTZAN dataset
all_texts = [f"This is a {t} song." for t in args.class_index_dict.keys()]

# For other datasets
all_texts = [f"This is a sound of {t}." for t in args.class_index_dict.keys()]
```

These prompts are used to extract text embeddings that represent each class.

Sources: [src/laion_clap/evaluate/eval_zeroshot_classification.py:49-52]()

## Running Evaluations

### Zero-Shot Classification Evaluation

To run zero-shot classification evaluation:

1. Ensure you have a trained CLAP model checkpoint
2. Run the evaluation script:

```bash
python src/laion_clap/evaluate/eval_zeroshot_classification.py \
    --pretrained /path/to/checkpoint.pt \
    --datasetnames ESC50 \
    --dataset_type webdataset \
    --datasetpath /path/to/datasets
```

### Retrieval Evaluation

To run retrieval evaluation:

```bash
python src/laion_clap/evaluate/eval_retrieval_main.py \
    --pretrained /path/to/checkpoint.pt \
    --datasetnames AudioCaps \
    --dataset_type webdataset \
    --datasetpath /path/to/datasets
```

### Integration with Training Pipeline

The evaluation system is designed to be used both:
1. As standalone evaluation scripts for pre-trained models
2. Integrated within the training loop to monitor model performance during training

**Evaluation Integration with Training**
```mermaid
graph LR
    subgraph "Training Loop"
        Train["train_one_epoch()"] --> Checkpoint["Save checkpoint"]
        Checkpoint --> Evaluate["evaluate()"]
        Evaluate --> Metrics["Log metrics"]
        Metrics --> Train
    end
    
    subgraph "Post-Training Evaluation"
        Checkpoint --> StandaloneEval["eval_zeroshot_classification.py<br>eval_retrieval_main.py"]
        StandaloneEval --> DetailedMetrics["Detailed performance analysis"]
    end
```

Sources: [src/laion_clap/evaluate/eval_zeroshot_classification.py:95-261](), [src/laion_clap/evaluate/eval_retrieval_main.py:91-257]()

## Extending the Evaluation System

To add new evaluation datasets:
1. Create appropriate class label mappings in JSON format
2. Ensure the dataset is available in the expected format
3. Pass the dataset name to the evaluation scripts

To add new evaluation metrics:
1. Calculate the new metric in the `evaluate_zeroshot` function
2. Add the metric to the metrics dictionary
3. Update logging to include the new metric

Sources: [src/laion_clap/evaluate/eval_zeroshot_classification.py:28-92]()

---

# Page: Zero-Shot Classification

# Zero-Shot Classification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [class_labels/GTZAN_class_labels.json](class_labels/GTZAN_class_labels.json)
- [experiment_scripts/zeroshot_esc50.sh](experiment_scripts/zeroshot_esc50.sh)
- [src/laion_clap/clap_module/utils.py](src/laion_clap/clap_module/utils.py)
- [src/laion_clap/evaluate/eval_retrieval_main.py](src/laion_clap/evaluate/eval_retrieval_main.py)
- [src/laion_clap/evaluate/eval_zeroshot_classification.py](src/laion_clap/evaluate/eval_zeroshot_classification.py)

</details>



## Purpose and Scope

This document explains the zero-shot classification evaluation methodology in CLAP (Contrastive Language-Audio Pretraining). Zero-shot classification allows the model to categorize audio samples into classes it has never seen during training, by leveraging the joint embedding space between audio and textual descriptions. 

This page focuses specifically on the implementation details, workflow, and metrics used for evaluating CLAP models through zero-shot classification. For information about other evaluation methods like retrieval evaluation or linear probing, see [Retrieval Evaluation](#4.2) and [Linear Probe Evaluation](#4.3).

## What is Zero-Shot Classification?

Zero-shot classification in CLAP tests the model's ability to classify audio into categories without having explicitly trained on those specific categories. This is achieved by:

1. Embedding audio samples into a feature space
2. Creating text prompts for each possible class (e.g., "This is a sound of piano")
3. Embedding these text prompts into the same feature space
4. Measuring similarity between audio and text embeddings
5. Classifying audio based on the most similar text description

This capability allows CLAP to generalize to new audio classification tasks without additional training.

Sources: [src/laion_clap/evaluate/eval_zeroshot_classification.py:27-93]()

## Architecture and Workflow

The zero-shot classification evaluation process follows a structured workflow:

```mermaid
flowchart TD
    subgraph "Zero-Shot Classification"
        A["Audio Samples"] --> B["CLAP Audio Encoder"]
        B --> C["Audio Embeddings"]
        
        D["Class Names"] --> E["Text Prompt Creation"]
        E --> F["CLAP Text Encoder"]
        F --> G["Text Embeddings"]
        
        C --> H["Similarity Computation"]
        G --> H
        
        H --> I["Ranking & Class Prediction"]
        I --> J["Evaluation Metrics"]
    end
```

Sources: [src/laion_clap/evaluate/eval_zeroshot_classification.py:35-82]()

### Implementation Details

The core implementation is in the `evaluate_zeroshot` function, which:

1. Extracts audio features from the evaluation dataset
2. Creates text prompts for each class (e.g., "This is a sound of [class_name]")
3. Extracts text features for these prompts
4. Computes similarity scores between audio and text features
5. Calculates evaluation metrics based on these similarities

```mermaid
sequenceDiagram
    participant Model as "CLAP_Module"
    participant Audio as "Audio Samples"
    participant Text as "Text Prompts"
    participant Metrics as "Evaluation Metrics"
    
    Audio->>Model: Forward pass (audio only)
    Model->>Model: Normalize audio features
    
    Text->>Model: Forward pass (text only)
    Model->>Model: Normalize text features
    
    Model->>Model: Compute logit scales
    Model->>Model: Calculate similarity matrix
    
    Model->>Metrics: Compute mean/median rank
    Model->>Metrics: Compute Recall@k
    Model->>Metrics: Compute mAP@10
```

Sources: [src/laion_clap/evaluate/eval_zeroshot_classification.py:28-93]()

## Prompt Engineering

The text prompts used for zero-shot classification play a crucial role in performance. The implementation uses different prompts depending on the dataset:

- For GTZAN (music dataset): `"This is a [genre] song."`
- For other datasets: `"This is a sound of [class_name]."`

These prompts align with the pre-training approach of CLAP and help bridge the audio-text embedding spaces.

Sources: [src/laion_clap/evaluate/eval_zeroshot_classification.py:49-52]()

## Evaluation Metrics

The zero-shot classification implementation calculates several metrics to evaluate performance:

| Metric | Description |
|--------|-------------|
| Mean Rank | Average position of the correct class in the ranked list of predictions |
| Median Rank | Median position of the correct class in the ranked list |
| Recall@k | Percentage of samples where the correct class is among the top k predictions |
| mAP@10 | Mean Average Precision at 10, measuring retrieval quality |

Lower values for ranks and higher values for recall/mAP indicate better performance.

Sources: [src/laion_clap/evaluate/eval_zeroshot_classification.py:77-82]()

## Running Zero-Shot Evaluation

### Example Script

The repository provides scripts for running zero-shot evaluation on different datasets. Below is an example for the ESC-50 dataset:

```bash
python -m evaluate.eval_zeroshot_classification \
  --dataset-type="webdataset" \
  --precision="fp32" \
  --batch-size=512 \
  --workers=6 \
  --amodel HTSAT-tiny \
  --tmodel roberta \
  --datasetnames "esc50_no_overlap" \
  --class-label-path="../class_labels/ESC50_class_labels_indices_space.json" \
  --pretrained="/path/to/checkpoints"
```

Sources: [experiment_scripts/zeroshot_esc50.sh:1-18]()

### Technical Implementation Flow

The zero-shot classification follows this technical flow:

```mermaid
flowchart TD
    subgraph "eval_zeroshot_classification.py"
        A["main()"] --> B["parse_args()"]
        B --> C["create_model()"]
        C --> D["get_data()"]
        D --> E["load_checkpoint()"]
        E --> F["evaluate_zeroshot()"]
        
        F --> G["model(audios, None, device)"]
        F --> H["model(None, texts, device)"]
        F --> I["compute_similarity()"]
        I --> J["calculate_metrics()"]
    end
```

Sources: [src/laion_clap/evaluate/eval_zeroshot_classification.py:95-261]()

## Implementation Details

### Class Label Mapping

The system requires a mapping from class names to indices, typically provided as a JSON file. For example, the GTZAN dataset includes genre classifications:

```json
{
    "blues": 0,
    "classical": 1,
    "country": 2,
    "disco": 3,
    "hiphop": 4,
    "jazz": 5,
    "metal": 6,
    "pop": 7,
    "reggae": 8,
    "rock": 9
}
```

The class labels are loaded using the `load_class_label` utility function.

Sources: [src/laion_clap/clap_module/utils.py:348-362](), [class_labels/GTZAN_class_labels.json:1-12]()

### Similarity Computation

The similarity between audio and text embeddings is computed using the following steps:

1. Both audio and text embeddings are normalized to unit length
2. A learnable temperature parameter (logit_scale) is applied
3. The dot product between the normalized embeddings is computed
4. The resulting similarity matrix is used for classification

```python
# Similarity computation (simplified from the actual implementation)
audio_features = F.normalize(audio_features, dim=-1)
text_features = F.normalize(text_features, dim=-1)
logits_per_audio = logit_scale * (audio_features @ text_features.t())
```

Sources: [src/laion_clap/evaluate/eval_zeroshot_classification.py:65-68]()

## Performance Considerations

### Determinism

The evaluation uses fixed seeds for reproducibility, but results may still vary slightly between runs due to random audio cropping during preprocessing.

```python
seed = 3407
random.seed(seed)
torch.manual_seed(seed)
torch.cuda.manual_seed(seed)
torch.cuda.manual_seed_all(seed)
np.random.seed(seed)
```

Sources: [src/laion_clap/evaluate/eval_zeroshot_classification.py:110-115]()

### Hardware Acceleration

The implementation leverages CUDA when available and includes optimizations:

```python
cudnn.benchmark = True
cudnn.deterministic = False
device = torch.device('cuda:0' if torch.cuda.is_available() else 'cpu')
```

Sources: [src/laion_clap/evaluate/eval_zeroshot_classification.py:117-118](), [src/laion_clap/evaluate/eval_zeroshot_classification.py:138]()

## Best Practices and Tips

1. **Class Label Selection**: The performance of zero-shot classification depends heavily on the choice of class labels and their text descriptions.

2. **Model Selection**: Different audio encoders (HTSAT, PANN) and text encoders (RoBERTa, BERT) may perform differently on zero-shot tasks.

3. **Prompt Engineering**: Experiment with different prompt templates beyond the default "This is a sound of [class]" to potentially improve performance.

4. **Batch Size**: Use the largest batch size your hardware can support for faster evaluation.

## Conclusion

Zero-shot classification is a powerful capability of CLAP models, allowing them to classify audio into categories not seen during training. This evaluation methodology provides a way to assess how well the model can generalize to new classification tasks without additional fine-tuning.

---

# Page: Retrieval Evaluation

# Retrieval Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [class_labels/VGGSound_class_labels_indices.json](class_labels/VGGSound_class_labels_indices.json)
- [experiment_scripts/eval_retrieval_freesound.sh](experiment_scripts/eval_retrieval_freesound.sh)
- [experiment_scripts/finetune-esc50.sh](experiment_scripts/finetune-esc50.sh)
- [experiment_scripts/finetune-fsd50k.sh](experiment_scripts/finetune-fsd50k.sh)
- [experiment_scripts/htsat-roberta-large-dataset-fusion.sh](experiment_scripts/htsat-roberta-large-dataset-fusion.sh)
- [experiment_scripts/train-htsat-roberta.sh](experiment_scripts/train-htsat-roberta.sh)
- [experiment_scripts/train-pann-roberta.sh](experiment_scripts/train-pann-roberta.sh)

</details>



## Purpose and Scope

This document details the retrieval evaluation component of the CLAP (Contrastive Language-Audio Pretraining) system. Retrieval evaluation assesses how well CLAP models can match audio samples to their corresponding text descriptions and vice versa. This evaluation method is one of the core metrics for measuring the quality of the joint audio-text embedding space produced by CLAP models.

For information about other evaluation methods, see [Zero-Shot Classification](#4.1) and [Linear Probe Evaluation](#4.3).

## Retrieval Evaluation Overview

Retrieval evaluation in CLAP measures the model's ability to perform cross-modal retrieval tasks:
1. **Audio-to-Text Retrieval**: Given an audio sample, retrieve the most relevant text description from a pool of candidates
2. **Text-to-Audio Retrieval**: Given a text description, retrieve the most relevant audio sample from a pool of candidates

These tasks simulate real-world applications where users might search for audio based on text descriptions or generate captions for audio samples.

```mermaid
flowchart TD
    subgraph "Retrieval Evaluation System"
        Model["CLAP Model"] --> AudioEncoder["Audio Encoder"]
        Model --> TextEncoder["Text Encoder"]
        
        AudioEncoder --> AudioEmbeddings["Audio Embeddings"]
        TextEncoder --> TextEmbeddings["Text Embeddings"]
        
        AudioEmbeddings --> SimilarityMatrix["Compute Similarity Matrix"]
        TextEmbeddings --> SimilarityMatrix
        
        SimilarityMatrix --> AudioToText["Audio-to-Text Retrieval"]
        SimilarityMatrix --> TextToAudio["Text-to-Audio Retrieval"]
        
        AudioToText --> Metrics["Calculate Metrics"]
        TextToAudio --> Metrics
        
        Metrics --> Results["Evaluation Results"]
    end
```

Sources: [experiment_scripts/eval_retrieval_freesound.sh]()

## Implementation

The retrieval evaluation system is implemented in the `evaluate.eval_retrieval_main` module. The main function processes a dataset of audio-text pairs, computes embeddings for both modalities, and calculates similarity scores between all audio-text pairs.

```mermaid
sequenceDiagram
    participant DataLoader as "WebDataset Loader"
    participant Model as "CLAP_Module"
    participant Evaluator as "eval_retrieval_main"
    participant Metrics as "Retrieval Metrics"
    
    DataLoader->>DataLoader: Load audio-text pairs
    DataLoader->>Model: Feed audio samples
    Model->>Model: Compute audio embeddings
    DataLoader->>Model: Feed text descriptions
    Model->>Model: Compute text embeddings
    Model->>Evaluator: Return embeddings
    Evaluator->>Evaluator: Compute similarity matrix
    Evaluator->>Metrics: Calculate retrieval metrics
    Metrics->>Evaluator: Return R@1, R@5, R@10, mAP@10
```

Sources: [experiment_scripts/eval_retrieval_freesound.sh]()

## Retrieval Metrics

The primary metrics used in CLAP retrieval evaluation are:

| Metric | Description |
|--------|-------------|
| Recall@k (R@k) | Percentage of queries where the correct match appears in the top k retrieved results |
| mAP@10 | Mean Average Precision calculated over the top 10 retrieved results |

These metrics are calculated for both audio-to-text and text-to-audio retrieval directions. The mAP@10 metric is particularly important as it's often used for model selection, as evidenced by the `--top-k-checkpoint-select-metric="mAP@10"` parameter in training scripts.

Sources: [experiment_scripts/train-htsat-roberta.sh:56-57](), [experiment_scripts/train-pann-roberta.sh:56-57]()

## Running Retrieval Evaluation

Retrieval evaluation can be executed using the `evaluate.eval_retrieval_main` module. A typical evaluation script includes the following key components:

1. **Model Configuration**: Specifies the audio and text encoders (e.g., HTSAT-tiny and RoBERTa)
2. **Dataset Selection**: Specifies which dataset to use for evaluation (e.g., freesound, Clotho)
3. **Batch Size**: Large batch sizes (e.g., 512) are often used to compute comprehensive similarity matrices
4. **Pretrained Checkpoint**: Path to the pretrained CLAP model to evaluate

Here's an example of how the configuration parameters are structured:

```mermaid
graph TD
    subgraph "Retrieval Evaluation Configuration"
        ModelConfig["Model Configuration"]
        DataConfig["Dataset Configuration"]
        TrainingConfig["Training/Eval Configuration"]
        
        ModelConfig --> AudioModel["--amodel HTSAT-tiny"]
        ModelConfig --> TextModel["--tmodel roberta"]
        ModelConfig --> Pretrained["--pretrained /path/to/checkpoint"]
        
        DataConfig --> Dataset["--datasetnames freesound_no_overlap_noesc50"]
        DataConfig --> DatasetInfo["--datasetinfos train"]
        DataConfig --> RemoteData["--remotedata"]
        
        TrainingConfig --> BatchSize["--batch-size 512"]
        TrainingConfig --> Workers["--workers 6"]
        TrainingConfig --> Precision["--precision fp32"]
    end
```

Sources: [experiment_scripts/eval_retrieval_freesound.sh:37-63]()

## Example Script

The repository includes example scripts for running retrieval evaluation. For instance, `eval_retrieval_freesound.sh` is configured to evaluate a CLAP model on the Freesound dataset:

Key parameters in this script include:
- Audio model: HTSAT-tiny
- Text model: RoBERTa
- Batch size: 512
- Dataset: freesound_no_overlap_noesc50
- Evaluation metrics tracked via wandb (Weights & Biases)

Sources: [experiment_scripts/eval_retrieval_freesound.sh]()

## Integration with Training

Retrieval metrics are not only used for standalone evaluation but also during training to select the best-performing model checkpoints. The `--top-k-checkpoint-select-dataset` and `--top-k-checkpoint-select-metric` parameters in training scripts specify which dataset and metric to use for checkpoint selection:

```
--top-k-checkpoint-select-dataset="Clotho-test" 
--top-k-checkpoint-select-metric="mAP@10"
```

This configuration saves the top 3 checkpoints (as specified by `--save-top-performance 3`) based on their mAP@10 performance on the Clotho test set.

Sources: [experiment_scripts/htsat-roberta-large-dataset-fusion.sh:58-59](), [experiment_scripts/train-htsat-roberta.sh:56-57](), [experiment_scripts/train-pann-roberta.sh:56-57]()

## Interpreting Results

Retrieval evaluation results provide insights into how well the CLAP model can bridge the gap between audio and text modalities:

| Metric | Good Performance | Interpretation |
|--------|------------------|----------------|
| R@1    | Higher = better  | Higher values indicate that the model can frequently retrieve the correct match as the top result |
| R@5    | Higher = better  | Higher values indicate that the model includes the correct match in the top 5 results |
| R@10   | Higher = better  | Higher values indicate that the model includes the correct match in the top 10 results |
| mAP@10 | Higher = better  | Higher values indicate better ranking performance across the top 10 retrieved results |

When comparing models, it's important to evaluate on the same test dataset for fair comparison. The mAP@10 metric is particularly useful as it captures both precision and recall aspects of retrieval performance.

## Technical Implementation Details

Internally, the retrieval evaluation process involves:

1. Computing embeddings for all audio and text samples
2. Normalizing embeddings to unit length
3. Computing the cosine similarity matrix between all audio and text embeddings
4. For each audio (or text) query, ranking all text (or audio) candidates by similarity
5. Calculating retrieval metrics based on the positions of ground truth matches in the ranked lists

The similarity matrix computation is typically the most memory-intensive part of the process, which is why large batch sizes are used when GPU memory permits.

---

# Page: Linear Probe Evaluation

# Linear Probe Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [experiment_scripts/eval_retrieval_freesound.sh](experiment_scripts/eval_retrieval_freesound.sh)
- [experiment_scripts/finetune-esc50.sh](experiment_scripts/finetune-esc50.sh)
- [experiment_scripts/finetune-fsd50k.sh](experiment_scripts/finetune-fsd50k.sh)
- [experiment_scripts/htsat-roberta-large-dataset-fusion.sh](experiment_scripts/htsat-roberta-large-dataset-fusion.sh)
- [experiment_scripts/train-htsat-roberta.sh](experiment_scripts/train-htsat-roberta.sh)
- [experiment_scripts/train-pann-roberta.sh](experiment_scripts/train-pann-roberta.sh)
- [src/laion_clap/evaluate/eval_dcase.py](src/laion_clap/evaluate/eval_dcase.py)
- [src/laion_clap/evaluate/eval_linear_probe.py](src/laion_clap/evaluate/eval_linear_probe.py)
- [src/laion_clap/training/infer_demo.py](src/laion_clap/training/infer_demo.py)
- [src/laion_clap/training/lp_main.py](src/laion_clap/training/lp_main.py)
- [src/laion_clap/training/main.py](src/laion_clap/training/main.py)

</details>



## 1. Purpose and Overview

The Linear Probe Evaluation system in CLAP provides a method for assessing the quality of audio representations learned by the model. It works by freezing the pre-trained CLAP model's parameters and training a simple linear classifier (or small MLP) on top of the audio embeddings to predict class labels for audio samples. The performance of this classifier serves as a proxy measure for how well the CLAP model has learned to extract meaningful and discriminative features from audio data.

Linear probing is one of three primary evaluation methods in CLAP, alongside zero-shot classification (see [Zero-Shot Classification](#4.1)) and retrieval evaluation (see [Retrieval Evaluation](#4.2)).

Sources: [src/laion_clap/evaluate/eval_linear_probe.py:1-44](), [experiment_scripts/finetune-esc50.sh:37-70](), [experiment_scripts/finetune-fsd50k.sh:37-70]()

## 2. System Architecture

The linear probe evaluation system consists of two main components: the frozen pre-trained CLAP model and the trainable linear probe layer. The CLAP model extracts audio embeddings, which are then passed to the linear probe for classification.

```mermaid
flowchart LR
    subgraph "Linear Probe Evaluation System"
        direction LR
        Audio("Audio Input") --> CLAP["Frozen CLAP Model"]
        CLAP --> Embeddings["Audio Embeddings (512d)"]
        Embeddings --> LinearProbe["Linear Probe (Trainable)"]
        LinearProbe --> ClassPredictions["Class Predictions"]
        
        subgraph "LinearProbe Options"
            direction TB
            SimpleLinear["Simple Linear Layer"]
            MLP["Multi-Layer Perceptron"]
        end
    end
```

The `LinearProbe` class is a wrapper around the CLAP model that adds a classification head. Depending on the configuration, this head can be either a simple linear layer or a multi-layer perceptron (MLP).

Sources: [src/laion_clap/training/lp_main.py:423-441](), [src/laion_clap/evaluate/eval_linear_probe.py:314-319]()

## 3. Implementation Details

### 3.1. LinearProbe Class

The `LinearProbe` class is the core component that wraps the pre-trained CLAP model and adds a classification head on top of the audio embeddings.

```mermaid
classDiagram
    class LinearProbe {
        +clap_model: CLAP_Module
        +mlp: bool
        +freeze: bool
        +linear_layer: nn.Linear/nn.Sequential
        +act: str
        +in_ch: int
        +out_ch: int
        +forward(audio_input)
        +get_logits(audio_input)
    }
    LinearProbe -- CLAP_Module: contains
```

Key parameters:
- `mlp`: Whether to use a multi-layer perceptron (True) or a simple linear layer (False)
- `freeze`: Whether to freeze the CLAP model parameters
- `in_ch`: Input channel dimension (512 for CLAP embeddings)
- `out_ch`: Output channel dimension (number of classes)
- `act`: Activation function to use in MLP

Sources: [src/laion_clap/evaluate/eval_linear_probe.py:314-319](), [src/laion_clap/training/lp_main.py:423-441]()

### 3.2. Training Process

The linear probe training process follows these steps:

```mermaid
flowchart TD
    Start["Initialize LinearProbe with frozen CLAP model"] --> LoadData["Load dataset (e.g., ESC-50, FSD50K)"]
    LoadData --> ConfigureLoss["Configure loss function (CE/BCE)"]
    ConfigureLoss --> ConfigureOpt["Configure optimizer (Adam)"]
    
    subgraph "Training Loop"
        ConfigureOpt --> ForwardPass["Forward pass through LinearProbe"]
        ForwardPass --> ComputeLoss["Compute loss"]
        ComputeLoss --> BackwardPass["Backward pass (only linear probe params updated)"]
        BackwardPass --> UpdateParams["Update linear probe parameters"]
        UpdateParams --> NextBatch["Next batch"]
        NextBatch --> ForwardPass
    end
    
    NextBatch -- "Epoch complete" --> Evaluate["Evaluate on validation set"]
    Evaluate --> SaveCheckpoint["Save checkpoint if top performance"]
    SaveCheckpoint --> Check["Check if max epochs reached"]
    Check -- "No" --> ForwardPass
    Check -- "Yes" --> End["End training"]
```

The training focuses solely on updating the parameters of the linear probe while keeping the CLAP model frozen. This isolation ensures that we're measuring only the discriminative quality of the learned audio representations.

Sources: [src/laion_clap/training/lp_main.py:570-572](), [src/laion_clap/evaluate/eval_linear_probe.py:437-442]()

## 4. Configuration Options

The linear probe evaluation system offers several configuration options to customize the evaluation process:

### 4.1. Loss Functions

Two main loss functions are supported:
- `ce` (Cross-Entropy): Used for single-label classification tasks (e.g., ESC-50)
- `bce` (Binary Cross-Entropy): Used for multi-label classification tasks (e.g., FSD50K)

Example configuration for ESC-50 (single-label classification):
```
--lp-loss="ce"
--lp-metrics="acc"
```

Example configuration for FSD50K (multi-label classification):
```
--lp-loss="bce"
--lp-metrics="map"
```

Sources: [experiment_scripts/finetune-esc50.sh:61-62](), [experiment_scripts/finetune-fsd50k.sh:61-62]()

### 4.2. Model Architecture

The linear probe can be configured as either a simple linear layer or a multi-layer perceptron:
- Simple linear: `--lp-mlp` flag not set
- MLP: `--lp-mlp` flag set (adds hidden layers with the specified activation function)

Other architecture parameters:
- `--lp-act`: Activation function to use in MLP (e.g., "relu", "gelu")
- `--lp-freeze`: Whether to freeze the CLAP model parameters (typically set to True)

Sources: [experiment_scripts/finetune-esc50.sh:63-64](), [experiment_scripts/finetune-fsd50k.sh:63-64](), [src/laion_clap/evaluate/eval_linear_probe.py:304-312]()

### 4.3. Training Parameters

Key training parameters include:
- `--lp-lr`: Learning rate for the linear probe
- `--batch-size`: Batch size for training
- `--epochs`: Maximum number of training epochs
- `--wd`: Weight decay for regularization
- `--optimizer`: Optimizer to use (typically "adam")

Sources: [experiment_scripts/finetune-esc50.sh:44-47](), [experiment_scripts/finetune-fsd50k.sh:44-47]()

## 5. Evaluating Multiple Checkpoints

One common use case is evaluating multiple CLAP model checkpoints to track training progress or compare different model variants. The `eval_linear_probe.py` script supports this workflow by running the linear probe evaluation on multiple checkpoints in sequence.

```mermaid
flowchart TD
    LoadCheckpoints["Load all checkpoint files"] --> SortCheckpoints["Sort checkpoints by creation time"]
    
    subgraph "For each checkpoint"
        SortCheckpoints --> LoadModel["Load CLAP model from checkpoint"]
        LoadModel --> CreateLinearProbe["Create LinearProbe with frozen model"]
        CreateLinearProbe --> TrainLinearProbe["Train LinearProbe (lp_main function)"]
        TrainLinearProbe --> EvaluateProbe["Evaluate LinearProbe performance"]
        EvaluateProbe --> LogMetrics["Log metrics with checkpoint epoch"]
        LogMetrics --> NextCheckpoint["Move to next checkpoint"]
    end
    
    NextCheckpoint -- "All checkpoints processed" --> CompareResults["Compare results across checkpoints"]
```

The evaluation script tracks the best performance for each checkpoint and can save the top-performing linear probe models. This allows for analyzing how the quality of audio representations evolves during CLAP model training.

Sources: [src/laion_clap/evaluate/eval_linear_probe.py:137-258](), [src/laion_clap/evaluate/eval_linear_probe.py:252-267]()

## 6. Key Metrics

The linear probe evaluation tracks different metrics depending on the task:

### 6.1. Single-Label Classification (e.g., ESC-50)
- Accuracy: Percentage of correctly classified examples

### 6.2. Multi-Label Classification (e.g., FSD50K)
- mAP (mean Average Precision): Standard metric for multi-label classification performance

These metrics provide insight into how well the learned audio representations capture class-discriminative information.

Sources: [experiment_scripts/finetune-esc50.sh:61-62](), [experiment_scripts/finetune-fsd50k.sh:61-62]()

## 7. Checkpoint Management

The system includes mechanisms for managing checkpoints during linear probe training:

```mermaid
flowchart LR
    Evaluate["Evaluate model"] --> CheckTopK["Check if performance in top-k"]
    CheckTopK -- "Yes" --> UpdateRankings["Update top-k rankings"]
    UpdateRankings --> MaintainCkpts["Call maintain_ckpts to reorganize"]
    MaintainCkpts --> SaveNewCkpt["Save new checkpoint with appropriate name"]
    
    CheckTopK -- "No" --> NextEpoch["Continue to next epoch"]
```

The system maintains a list of the top-k performing checkpoints based on the selected metric (accuracy for ESC-50, mAP for FSD50K). When a new checkpoint makes it into the top-k, it updates the rankings and saves the checkpoint with an appropriate name.

Sources: [src/laion_clap/evaluate/eval_linear_probe.py:42-53](), [src/laion_clap/evaluate/eval_linear_probe.py:56-109]()

## 8. Usage Examples

### 8.1. Fine-tuning on ESC-50

To run linear probe evaluation on ESC-50:

```bash
python -m evaluate.eval_linear_probe \
    --batch-size=160 \
    --lr=1e-4 \
    --wd=0.1 \
    --epochs=100 \
    --amodel PANN-14 \
    --tmodel roberta \
    --datasetnames "esc50" \
    --lp-loss="ce" \
    --lp-metrics="acc" \
    --lp-lr=1e-4 \
    --lp-mlp \
    --class-label-path="../class_labels/ESC50_class_labels_indices_space.json" \
    --pretrained="/path/to/clap/checkpoints"
```

Sources: [experiment_scripts/finetune-esc50.sh:37-70]()

### 8.2. Fine-tuning on FSD50K

To run linear probe evaluation on FSD50K:

```bash
python -m evaluate.eval_linear_probe \
    --batch-size=160 \
    --lr=1e-4 \
    --wd=0.1 \
    --epochs=100 \
    --amodel PANN-14 \
    --tmodel roberta \
    --datasetnames "fsd50k_class_label" \
    --lp-loss="bce" \
    --lp-metrics="map" \
    --lp-lr=1e-4 \
    --lp-mlp \
    --class-label-path="../class_labels/FSD50k_class_labels_indices.json" \
    --pretrained="/path/to/clap/checkpoints"
```

Sources: [experiment_scripts/finetune-fsd50k.sh:37-70]()

## 9. Integration with Monitoring Tools

The linear probe evaluation system integrates with monitoring tools like Weights & Biases (wandb) and TensorBoard for tracking experiment results:

```mermaid
flowchart LR
    Train["Train LinearProbe"] --> LogMetrics["Log metrics"]
    LogMetrics --> Wandb["Weights & Biases"]
    LogMetrics --> TensorBoard["TensorBoard"]
    
    subgraph "Tracking Information"
        ValMetrics["Validation metrics (Acc/mAP)"]
        LossCurves["Loss curves"]
        CheckpointComparison["Checkpoint comparison"]
    end
```

These integrations help visualize how representation quality evolves across training epochs and model checkpoints.

Sources: [src/laion_clap/evaluate/eval_linear_probe.py:232-250](), [src/laion_clap/evaluate/eval_linear_probe.py:262-265]()

## 10. Conclusion

Linear probe evaluation is a powerful method for assessing the quality of audio representations learned by the CLAP model. By freezing the pre-trained model and training only a simple classifier on top of its embeddings, we can measure how well the model has learned to extract discriminative features from audio data. This approach provides insights into the model's representation capabilities that complement other evaluation methods like zero-shot classification and retrieval metrics.

---

# Page: Datasets and Labels

# Datasets and Labels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [class_labels/ESC50_class_labels_indices.json](class_labels/ESC50_class_labels_indices.json)
- [class_labels/FSD50k_class_labels_indices.json](class_labels/FSD50k_class_labels_indices.json)
- [class_labels/UrbanSound8K_class_labels_indices.json](class_labels/UrbanSound8K_class_labels_indices.json)
- [class_labels/VGGSound_class_labels_indices.json](class_labels/VGGSound_class_labels_indices.json)
- [class_labels/audioset_class_labels_indices.json](class_labels/audioset_class_labels_indices.json)
- [class_labels/audioset_fsd50k_class_labels_indices.json](class_labels/audioset_fsd50k_class_labels_indices.json)

</details>



This document provides an overview of the audio datasets supported by the CLAP system and their corresponding class label mappings. It covers how datasets are utilized within the system and how labels are structured for different audio classification tasks. For detailed information about specific audio datasets, see [Audio Datasets](#5.1). For in-depth coverage of how class labels are mapped across datasets, see [Label Mappings](#5.2).

## Overview of Datasets and Labels in CLAP

The CLAP (Contrastive Language-Audio Pretraining) system relies on labeled audio datasets for both training and evaluation purposes. These datasets provide the foundation for learning joint representations of audio and text through contrastive learning.

```mermaid
graph TD
    subgraph "Dataset Utilization"
        DS["Datasets"] --> TR["Training"]
        DS --> EV["Evaluation"]
        LM["Label Mappings"] --> ZS["Zero-shot Classification"]
        LM --> LP["Linear Probe Evaluation"]
        LM --> TR
    end
```

Sources: `class_labels/FSD50k_class_labels_indices.json`, `class_labels/ESC50_class_labels_indices.json`, `class_labels/UrbanSound8K_class_labels_indices.json`

## Supported Datasets

CLAP supports several widely used audio datasets, each with its own characteristics and focus areas:

| Dataset | Description | Classes | Format | Primary Use |
|---------|-------------|---------|--------|------------|
| AudioSet | Google's large-scale audio event dataset | 527 | Multi-label | Training & Evaluation |
| FSD50K | Freesound Dataset with ~50K audio clips | 200 | Multi-label | Training & Evaluation |
| ESC-50 | Environmental Sound Classification dataset | 50 | Single-label | Evaluation |
| UrbanSound8K | Urban sound classification dataset | 10 | Single-label | Evaluation |
| VGGSound | Large-scale audio-visual dataset | 309 | Single-label | Training & Evaluation |

Sources: `class_labels/audioset_class_labels_indices.json`, `class_labels/FSD50k_class_labels_indices.json`, `class_labels/ESC50_class_labels_indices.json`, `class_labels/UrbanSound8K_class_labels_indices.json`, `class_labels/VGGSound_class_labels_indices.json`

## Label Mapping System

Each dataset has a standardized JSON mapping file that associates class names with numerical indices. These mappings enable consistent reference to sound categories across different components of the system.

```mermaid
graph TD
    subgraph "Label Mapping System"
        JF["JSON Label Files"] --> CLS["Class Label System"]
        
        JF --> AS["audioset_class_labels_indices.json"]
        JF --> FSD["FSD50k_class_labels_indices.json"]
        JF --> ESC["ESC50_class_labels_indices.json"]
        JF --> URB["UrbanSound8K_class_labels_indices.json"]
        JF --> VGG["VGGSound_class_labels_indices.json"]
        
        CLS --> ZSC["get_classname_for_zeroshot"]
        CLS --> LBL["get_label_mapping"]
        
        ZSC --> EVL["eval_zeroshot_classification"]
        LBL --> LPR["eval_linear_probe"]
    end
```

Sources: `class_labels/audioset_class_labels_indices.json`, `class_labels/FSD50k_class_labels_indices.json`, `class_labels/ESC50_class_labels_indices.json`, `class_labels/UrbanSound8K_class_labels_indices.json`, `class_labels/VGGSound_class_labels_indices.json`

## Label Structure Examples

Each dataset's label mapping follows a consistent JSON structure that maps class names to numerical indices. Here are examples from different datasets:

### ESC-50 (Environmental Sound Classification)
```
{
  "dog": 0,
  "rooster": 1,
  "pig": 2,
  ...
  "hand_saw": 49
}
```

### UrbanSound8K
```
{
  "air conditioner": 0,
  "car horn": 1,
  "children playing": 2,
  ...
  "street music": 9
}
```

Sources: `class_labels/ESC50_class_labels_indices.json`, `class_labels/UrbanSound8K_class_labels_indices.json`

## Dataset Flow in the CLAP System

The following diagram illustrates how datasets and their labels are processed and utilized within the CLAP system:

```mermaid
graph TD
    subgraph "Dataset Processing Pipeline"
        DN["Dataset Names"] --> TP["get_tar_path_from_dataset_name"]
        TP --> WD["WebDataset Loading"]
        
        JM["JSON Label Mappings"] --> TXT["Text Processing"]
        JM --> ZSE["Zero-shot Evaluation"]
        
        WD --> AP["Audio Processing"]
        WD --> TXT
        
        AP --> FT["Feature Extraction"]
        TXT --> TK["Tokenization"]
        
        FT --> CL["CLAP Model"]
        TK --> CL
        
        CL --> EV["Evaluation System"]
        
        EV --> RT["eval_retrieval_main"]
        EV --> ZSE
        EV --> LP["eval_linear_probe"]
    end
```

Sources: `class_labels/FSD50k_class_labels_indices.json`, `class_labels/audioset_class_labels_indices.json`

## Zero-shot Classification with Labels

In zero-shot classification, the system uses the class names from label mappings to generate text embeddings that are compared with audio embeddings to predict the class without having seen examples during training.

```mermaid
graph LR
    subgraph "Zero-shot Classification Flow"
        LF["Label JSON Files"] --> CM["Class Names"]
        AU["Audio Input"] --> AE["Audio Encoder"]
        CM --> TE["Text Encoder"]
        
        AE --> EMB["Audio Embedding"]
        TE --> TMB["Text Embeddings for Classes"]
        
        EMB --> SIM["Similarity Calculation"]
        TMB --> SIM
        
        SIM --> PRD["Class Prediction"]
    end
```

Sources: `class_labels/audioset_fsd50k_class_labels_indices.json`, `class_labels/ESC50_class_labels_indices.json`

## Label Statistics

A comparison of the number of classes in each supported dataset:

| Dataset | Number of Classes | Class Example |
|---------|-------------------|---------------|
| AudioSet | 527 | "Speech", "Music", "Vehicle" |
| AudioSet + FSD50K | 535 | Additional classes like "Human voice", "Respiratory sounds" |
| FSD50K | 200 | "Whispering", "Gunshot", "Wind chime" |
| ESC-50 | 50 | "dog", "rain", "helicopter" |
| UrbanSound8K | 10 | "air conditioner", "car horn", "siren" |
| VGGSound | 309 | "people crowd", "playing mandolin", "airplane flyby" |

Sources: `class_labels/audioset_class_labels_indices.json`, `class_labels/audioset_fsd50k_class_labels_indices.json`, `class_labels/FSD50k_class_labels_indices.json`, `class_labels/ESC50_class_labels_indices.json`, `class_labels/UrbanSound8K_class_labels_indices.json`, `class_labels/VGGSound_class_labels_indices.json`

## Hierarchical Categories in AudioSet

AudioSet has a hierarchical ontology of sound events. For example:

- Animal
  - Domestic animals, pets
    - Dog
      - Bark
      - Yip
      - Howl
    - Cat
      - Purr
      - Meow

The label mappings preserve these relationships through their naming conventions, allowing the system to potentially leverage this hierarchical structure.

Sources: `class_labels/audioset_class_labels_indices.json`

## Dataset Integration with CLAP Training

During training, the CLAP system uses these datasets and their label mappings to create audio-text pairs for contrastive learning. The text descriptions are derived from the class names in the label mappings.

```mermaid
graph TD
    subgraph "Training Data Integration"
        DS["Dataset Selection"] --> LD["Data Loading"]
        LM["Label Mappings"] --> TX["Text Generation"]
        LD --> AP["Audio Processing"]
        TX --> TP["Text Processing"]
        
        AP --> BTH["Batch Creation"]
        TP --> BTH
        
        BTH --> CL["train_one_epoch"]
        CL --> CLM["CLAP Model"]
        CL --> LSF["Contrastive Loss"]
    end
```

Sources: `class_labels/FSD50k_class_labels_indices.json`, `class_labels/audioset_class_labels_indices.json`

This overview provides the foundation for understanding how datasets and labels function within the CLAP system. Detailed information about specific datasets and label mapping techniques can be found in the corresponding sub-pages.

---

# Page: Audio Datasets

# Audio Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [class_labels/ESC50_class_labels_indices.json](class_labels/ESC50_class_labels_indices.json)
- [class_labels/FSD50k_class_labels_indices.json](class_labels/FSD50k_class_labels_indices.json)
- [class_labels/GTZAN_class_labels.json](class_labels/GTZAN_class_labels.json)
- [class_labels/UrbanSound8K_class_labels_indices.json](class_labels/UrbanSound8K_class_labels_indices.json)
- [class_labels/audioset_class_labels_indices.json](class_labels/audioset_class_labels_indices.json)
- [class_labels/audioset_fsd50k_class_labels_indices.json](class_labels/audioset_fsd50k_class_labels_indices.json)
- [experiment_scripts/zeroshot_esc50.sh](experiment_scripts/zeroshot_esc50.sh)
- [src/laion_clap/clap_module/utils.py](src/laion_clap/clap_module/utils.py)

</details>



This page documents the audio datasets supported by the CLAP (Contrastive Language-Audio Pretraining) system, how they are organized, and how they are accessed within the codebase. For information about label mappings across datasets, see [Label Mappings](#5.2).

## Supported Audio Datasets

The CLAP model is trained and evaluated on a variety of audio datasets spanning different domains and use cases. These datasets provide audio samples paired with text descriptions or class labels.

```mermaid
graph TD
    subgraph "Audio Datasets in CLAP"
        GeneralPurpose["General Purpose Audio"] --> AudioSet["AudioSet"]
        GeneralPurpose --> FSD50K["FSD50K"]
        GeneralPurpose --> Clotho["Clotho"]
        
        Environmental["Environmental Sounds"] --> ESC50["ESC50"]
        Environmental --> UrbanSound8K["UrbanSound8K"]
        
        Music["Music Datasets"] --> GTZAN["GTZAN"]
        Music --> WavText5K["WavText5K"]
        Music --> FMA["FMA"]
        Music --> Jamendo["Jamendo"]
        
        SoundEffects["Sound Effects"] --> BBCSoundEffects["BBC Sound Effects"]
        SoundEffects --> FreeSounds["Free Sound Effects"]
        
        Speech["Speech Datasets"] --> AudioCaps["AudioCaps"]
        Speech --> CommonVoice["Common Voice"]
        Speech --> CMUArctic["CMU Arctic"]
        Speech --> RAVDESS["RAVDESS"]
    end
```

Sources: [src/laion_clap/clap_module/utils.py:14-59]()

### Key Datasets

| Dataset | Domain | Size | Classes | Purpose |
|---------|--------|------|---------|---------|
| AudioSet | General audio events | 2M+ clips | 527 classes | Pre-training, classification |
| ESC-50 | Environmental sounds | 2,000 clips | 50 classes | Zero-shot evaluation |
| FSD50K | Sound events | 51K clips | 200 classes | Classification evaluation |
| UrbanSound8K | Urban sounds | 8,732 clips | 10 classes | Classification evaluation |
| GTZAN | Music genre | 1,000 clips | 10 genres | Music classification |
| Clotho | Audio captions | 4,981 clips | N/A | Audio-text retrieval |
| AudioCaps | Audio captions | 46K clips | N/A | Audio-text retrieval |

Sources: [class_labels/ESC50_class_labels_indices.json](), [class_labels/FSD50k_class_labels_indices.json](), [class_labels/UrbanSound8K_class_labels_indices.json](), [class_labels/GTZAN_class_labels.json](), [class_labels/audioset_class_labels_indices.json]()

## Dataset Organization

The CLAP codebase organizes datasets with a consistent structure to facilitate easy access and processing:

```mermaid
graph TD
    subgraph "Dataset Organization"
        DatasetName["Dataset Name"] --> Split["Splits (train/test/valid)"]
        Split --> TarFiles["Tar Files"]
        TarFiles --> WebDataset["WebDataset Format"]
        
        WebDataset --> AudioSamples["Audio Samples (.flac/.wav)"]
        WebDataset --> Metadata["Metadata (.json)"]
        WebDataset --> TextLabels["Text Labels (.txt)"]
    end
```

Sources: [src/laion_clap/clap_module/utils.py:113-151]()

### Dataset Splits

Each dataset is divided into standard splits which typically include:

- `train`: Used for model training
- `test`: Used for final evaluation
- `valid`: Used for validation during training

Some datasets have additional custom splits or cross-validation folds:

```mermaid
flowchart LR
    subgraph "Dataset Split Examples"
        AudioSet["AudioSet"] --> AS_Splits["balanced_train\nunbalanced_train\neval"]
        
        ESC50["ESC-50"] --> ESC_Standard["train\ntest"]
        ESC50 --> ESC_CV["ESC50_1\nESC50_2\nESC50_3\nESC50_4\nESC50_5"]
        
        FSD50K["FSD50K"] --> FSD_Splits["train\ntest\nvalid"]
    end
```

Sources: [src/laion_clap/clap_module/utils.py:14-59]()

## Accessing Datasets

The CLAP system uses WebDataset format for efficient dataset access, with support for both local storage and cloud storage (AWS S3).

### Dataset Path Resolution

```mermaid
flowchart TD
    subgraph "Dataset Access Flow"
        InputDataset["Dataset Names & Types"] --> CheckExistence["Check if dataset exists/split available"]
        CheckExistence --> PathConstruction["Construct dataset paths"]
        PathConstruction --> IsLocal{"Is Local Storage?"}
        
        IsLocal -->|Yes| LocalPath["Local filesystem path"]
        IsLocal -->|No| S3Path["S3 pipe command"]
        
        LocalPath --> WebDataLoader["WebDataset Loader"]
        S3Path --> WebDataLoader
        
        WebDataLoader --> AudioData["Audio Data"]
        WebDataLoader --> TextData["Text Data"]
    end
```

Sources: [src/laion_clap/clap_module/utils.py:103-151]()

The `get_tar_path_from_dataset_name` function is the central point for constructing dataset paths:

```python
get_tar_path_from_dataset_name(
    dataset_names,  # List of dataset names
    dataset_types,  # List of dataset splits (train, test, etc.)
    islocal,        # Boolean flag for local vs S3 storage
    dataset_path,   # Base path for local storage
    proportion=1,   # Sampling proportion (for subset testing)
    full_dataset=None  # Optional override for dataset types
)
```

Sources: [src/laion_clap/clap_module/utils.py:113-151]()

## Example: Zero-Shot Classification with ESC-50

The following is an example of how the ESC-50 dataset is used for zero-shot classification evaluation:

```mermaid
flowchart LR
    subgraph "Zero-Shot Workflow with ESC-50"
        LoadClassLabels["Load ESC-50 class labels"] --> TextEncoding["Encode class labels as text"]
        LoadAudio["Load ESC-50 audio"] --> AudioEncoding["Encode audio with CLAP"]
        
        TextEncoding --> TextEmbeddings["Text Embeddings"]
        AudioEncoding --> AudioEmbeddings["Audio Embeddings"]
        
        TextEmbeddings --> SimilarityMatrix["Compute similarity matrix"]
        AudioEmbeddings --> SimilarityMatrix
        
        SimilarityMatrix --> PredictClass["Predict class with highest similarity"]
        PredictClass --> Accuracy["Calculate accuracy"]
    end
```

Sources: [experiment_scripts/zeroshot_esc50.sh:1-19]()

The evaluation script for ESC-50 demonstrates dataset usage:

```bash
python -m evaluate.eval_zeroshot_classification \
  --dataset-type="webdataset" \
  --datasetnames "esc50_no_overlap" \
  --class-label-path="../class_labels/ESC50_class_labels_indices_space.json"
```

Sources: [experiment_scripts/zeroshot_esc50.sh:1-19]()

## Dataset Details

### General-Purpose Audio Datasets

#### AudioSet

- **Description**: Google's dataset of over 2 million 10-second YouTube clips labeled with 527 audio event classes
- **Splits**: balanced_train, unbalanced_train, eval
- **Classes**: 527 sound event classes organized in an ontology
- **Usage**: Primary pre-training dataset for CLAP

#### FSD50K 

- **Description**: Freesound Dataset with 51K audio clips totaling over 100 hours of audio
- **Splits**: train, test, valid
- **Classes**: 200 classes from the AudioSet ontology
- **Usage**: Training and evaluation for sound event classification

### Environmental Sound Datasets

#### ESC-50

- **Description**: Dataset of 2,000 environmental audio recordings organized in 50 classes
- **Splits**: Standard train/test and 5-fold cross-validation (ESC50_1 through ESC50_5)
- **Classes**: 50 classes in 5 major categories (animals, natural soundscapes, human non-speech, domestic, urban)
- **Usage**: Primary benchmark for zero-shot sound classification

#### UrbanSound8K

- **Description**: Dataset of 8,732 urban sound excerpts with 10 classes
- **Splits**: train, test
- **Classes**: 10 urban sound classes including car horns, drilling, sirens, etc.
- **Usage**: Evaluation of urban sound classification

### Music Datasets

#### GTZAN

- **Description**: Classic dataset for music genre classification with 1,000 audio tracks
- **Splits**: train, test
- **Classes**: 10 music genres (blues, classical, country, disco, hiphop, jazz, metal, pop, reggae, rock)
- **Usage**: Music genre classification evaluation

Sources: [class_labels/GTZAN_class_labels.json:1-12](), [class_labels/audioset_class_labels_indices.json](), [class_labels/ESC50_class_labels_indices.json](), [class_labels/FSD50k_class_labels_indices.json](), [class_labels/UrbanSound8K_class_labels_indices.json]()

## Handling No-Overlap Variants

Several datasets include variants specifically designed to avoid overlap with pre-training data:

- `esc50_no_overlap`: ESC-50 variant with samples that don't overlap with AudioSet pre-training
- `usd8k_no_overlap`: UrbanSound8K variant with samples that don't overlap with pre-training data
- `fsd50k_200_class_label`: FSD50K with a curated set of 200 class labels

Sources: [src/laion_clap/clap_module/utils.py:14-59]()

## Dataset Loading Implementation

The dataset loading mechanism is centered around WebDataset and uses several key functions:

1. `exist(dataset_name, dataset_type)`: Checks if a dataset and split combination exists
2. `get_tar_path_from_dataset_name()`: Constructs paths to dataset tar files
3. `get_tar_path_from_txts()`: Alternative loader for datasets defined in text files

Sources: [src/laion_clap/clap_module/utils.py:103-186]()

## Audio Dataset Class Mapping

CLAP maintains a collection of JSON files that map class names to numeric indices for each dataset. These mappings are used during training and evaluation to convert between text class names and numeric labels.

```mermaid
flowchart TD
    subgraph "Audio Class Label System"
        ClassLabelFiles["JSON Class Label Files"] --> LoadLabels["load_class_label()"]
        
        LoadLabels --> TextPreprocessing["Text Preprocessing"]
        LoadLabels --> ZeroShotEval["Zero-Shot Evaluation"]
        LoadLabels --> LinearProbe["Linear Probe Training"]
        
        TextPreprocessing --> TokenizeLabels["Tokenize Class Names"]
        TokenizeLabels --> TextEncoder["Text Encoder"]
        TextEncoder --> ClassEmbeddings["Class Embeddings"]
    end
```

Sources: [src/laion_clap/clap_module/utils.py:348-368](), [class_labels/ESC50_class_labels_indices.json](), [class_labels/FSD50k_class_labels_indices.json](), [class_labels/UrbanSound8K_class_labels_indices.json](), [class_labels/GTZAN_class_labels.json](), [class_labels/audioset_class_labels_indices.json]()

---

# Page: Label Mappings

# Label Mappings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [class_labels/ESC50_class_labels_indices.json](class_labels/ESC50_class_labels_indices.json)
- [class_labels/FSD50k_class_labels_indices.json](class_labels/FSD50k_class_labels_indices.json)
- [class_labels/UrbanSound8K_class_labels_indices.json](class_labels/UrbanSound8K_class_labels_indices.json)
- [class_labels/VGGSound_class_labels_indices.json](class_labels/VGGSound_class_labels_indices.json)
- [class_labels/audioset_class_labels_indices.json](class_labels/audioset_class_labels_indices.json)
- [class_labels/audioset_fsd50k_class_labels_indices.json](class_labels/audioset_fsd50k_class_labels_indices.json)

</details>



## Purpose and Scope

This document details the label mapping system in CLAP (Contrastive Language-Audio Pretraining), which provides standardized vocabularies for different audio datasets. Label mappings create a bridge between human-readable class names and their numerical representations used by the model. These mappings are crucial for zero-shot classification, linear probing, and other evaluation mechanisms in CLAP. For information about the audio datasets themselves, see [Audio Datasets](#5.1).

## Label Mapping Structure

CLAP uses JSON files to define mappings between class labels and their corresponding numerical indices. Each mapping file follows a consistent structure where the keys are human-readable class names and the values are integer indices.

```json
{
  "class_name_1": 0,
  "class_name_2": 1,
  "class_name_3": 2,
  ...
}
```

All label mapping files are stored in the `class_labels` directory and follow the naming convention `{dataset_name}_class_labels_indices.json`.

Sources: `class_labels/FSD50k_class_labels_indices.json`, `class_labels/UrbanSound8K_class_labels_indices.json`, `class_labels/ESC50_class_labels_indices.json`

## Supported Dataset Mappings

CLAP supports label mappings for several audio datasets, each with its own vocabulary and classification granularity.

### Dataset Mapping Comparison

| Dataset | Number of Classes | Examples of Classes | File |
|---------|-------------------|---------------------|------|
| AudioSet | 527 | "Speech", "Dog barking", "Piano" | `audioset_class_labels_indices.json` |
| FSD50K | 200 | "Whispering", "Gunshot", "Wind chime" | `FSD50k_class_labels_indices.json` |
| ESC-50 | 50 | "dog", "rain", "footsteps" | `ESC50_class_labels_indices.json` |
| UrbanSound8K | 10 | "air conditioner", "car horn", "dog bark" | `UrbanSound8K_class_labels_indices.json` |
| VGGSound | 309 | "people crowd", "airplane flyby", "dog barking" | `VGGSound_class_labels_indices.json` |

There is also a combined AudioSet and FSD50K mapping (`audioset_fsd50k_class_labels_indices.json`) that provides a unified vocabulary for these datasets.

Sources: `class_labels/audioset_class_labels_indices.json`, `class_labels/FSD50k_class_labels_indices.json`, `class_labels/ESC50_class_labels_indices.json`, `class_labels/UrbanSound8K_class_labels_indices.json`, `class_labels/VGGSound_class_labels_indices.json`, `class_labels/audioset_fsd50k_class_labels_indices.json`

## Label Mapping Flow in CLAP

The following diagram illustrates how label mappings are integrated into the CLAP system workflow:

```mermaid
flowchart TB
    subgraph "Natural Language Space"
        ClassLabels["Human-Readable Labels\n(e.g., 'dog barking', 'piano')"]
    end
    
    subgraph "Code Entity Space"
        JsonFiles["JSON Mapping Files\nin class_labels/ directory"]
        Indices["Numerical Indices\n(0, 1, 2, ...)"]
        ZeroShot["Zero-Shot Classification\neval_zeroshot_classification"]
        LinearProbe["Linear Probe Evaluation\neval_linear_probe"]
        TextEncoder["Text Encoder\n(BERT/RoBERTa)"]
    end
    
    ClassLabels --> JsonFiles
    JsonFiles --> Indices
    JsonFiles --> TextEncoder
    TextEncoder --> ZeroShot
    Indices --> ZeroShot
    Indices --> LinearProbe
```

Sources: `class_labels/audioset_class_labels_indices.json`, `class_labels/FSD50k_class_labels_indices.json`

## Usage in Evaluation Systems

Label mappings play a critical role in CLAP's evaluation systems, particularly for zero-shot classification and linear probe evaluation.

### Zero-Shot Classification

In zero-shot classification, CLAP uses the textual descriptions of class labels to create text embeddings that are compared with audio embeddings:

```mermaid
flowchart LR
    subgraph "ZeroShotClassification"
        JsonMappings["Class Label Mappings\n(JSON files)"] --> ClassNames["Class Names\n(e.g., 'dog barking')"]
        ClassNames --> TextPrompts["Text Prompts\n('This is a sound of {class}')"]
        TextPrompts --> TextEncoder["CLAP Text Encoder"]
        TextEncoder --> ClassEmbeddings["Class Text Embeddings"]
        
        AudioInput["Audio Input"] --> AudioEncoder["CLAP Audio Encoder"]
        AudioEncoder --> AudioEmbedding["Audio Embedding"]
        
        AudioEmbedding --> Similarity["Cosine Similarity"]
        ClassEmbeddings --> Similarity
        Similarity --> Prediction["Predicted Class"]
    end
```

Sources: `class_labels/audioset_class_labels_indices.json`, `class_labels/ESC50_class_labels_indices.json`

### Linear Probe Evaluation

For linear probe evaluation, the label mappings provide the ground truth classes for training a linear classifier on top of CLAP's audio embeddings:

```mermaid
flowchart LR
    subgraph "LinearProbeEvaluation"
        AudioData["Audio Training Data"] --> AudioEncoder["CLAP Audio Encoder"]
        AudioEncoder --> FixedAudioEmbedding["Fixed Audio Embeddings"]
        
        JsonMappings["Class Label Mappings\n(JSON files)"] --> GroundTruth["Ground Truth Labels\n(Numerical Indices)"]
        
        FixedAudioEmbedding --> LinearClassifier["Linear Classifier"]
        GroundTruth --> LinearClassifier
        
        TestAudio["Test Audio"] --> AudioEncoder2["CLAP Audio Encoder"]
        AudioEncoder2 --> TestEmbedding["Test Embedding"]
        TestEmbedding --> LinearClassifier
        LinearClassifier --> Prediction["Predicted Class"]
    end
```

Sources: `class_labels/FSD50k_class_labels_indices.json`, `class_labels/UrbanSound8K_class_labels_indices.json`

## Dataset-Specific Considerations

### AudioSet

AudioSet has the most extensive label vocabulary with 527 classes, organized in a hierarchical structure. While the JSON mapping file only contains the flat label-to-index mapping, the original AudioSet ontology has a hierarchy that is not explicitly represented in CLAP's mapping file.

### FSD50K

FSD50K uses a subset of AudioSet classes but with some modifications. The class labels are more focused on environmental sounds and musical instruments.

### ESC-50

ESC-50 (Environmental Sound Classification) has 50 classes organized into 5 major categories, though this categorization is not reflected in the label mapping file.

### UrbanSound8K

UrbanSound8K has the smallest vocabulary with only 10 urban sound classes, making it well-suited for focused urban sound classification tasks.

### VGGSound

VGGSound has 309 classes that cover a wide range of sounds including human actions, animals, vehicles, and musical instruments.

Sources: `class_labels/audioset_class_labels_indices.json`, `class_labels/FSD50k_class_labels_indices.json`, `class_labels/ESC50_class_labels_indices.json`, `class_labels/UrbanSound8K_class_labels_indices.json`, `class_labels/VGGSound_class_labels_indices.json`

## Cross-Dataset Evaluation

When evaluating CLAP on a dataset different from the one it was trained on, label mappings become especially important. The following diagram illustrates how mappings facilitate cross-dataset evaluation:

```mermaid
flowchart TD
    subgraph "Cross-Dataset Evaluation"
        TrainDataset["Training Dataset\n(e.g., AudioSet)"] --> TrainMapping["Training Dataset Mapping"]
        TrainMapping --> TrainModel["Train CLAP Model"]
        
        EvalDataset["Evaluation Dataset\n(e.g., ESC-50)"] --> EvalMapping["Evaluation Dataset Mapping"]
        
        TrainModel --> ZeroShotEval["Zero-Shot Evaluation"]
        EvalMapping --> ZeroShotEval
        
        ZeroShotEval --> ClassPredictions["Class Predictions"]
        EvalDataset --> GroundTruth["Ground Truth Labels"]
        
        ClassPredictions --> Metrics["Evaluation Metrics\n(Accuracy, F1, etc.)"]
        GroundTruth --> Metrics
    end
```

Sources: `class_labels/audioset_class_labels_indices.json`, `class_labels/ESC50_class_labels_indices.json`

## Best Practices

When working with label mappings in CLAP, consider the following best practices:

1. **Consistent Text Formatting**: Ensure class names maintain consistent formatting when used for text embeddings (capitalization, pluralization, etc.)

2. **Augmentation-Aware Mappings**: When using text augmentation techniques, make sure the augmented text maintains semantic consistency with the original class names

3. **Hierarchical Awareness**: For datasets with hierarchical labels (like AudioSet), consider the hierarchy when evaluating model performance, even though the mapping files are flat

4. **Cross-Dataset Alignments**: When evaluating across datasets, be aware of potential semantic overlaps between different datasets' class names

5. **Extending Mappings**: When creating custom datasets, follow the same JSON structure for mapping files for compatibility with CLAP's evaluation systems

## Summary

Label mappings in CLAP provide a crucial bridge between human-readable class descriptions and the numerical representations needed by the model. These mappings support various evaluation methods, particularly zero-shot classification and linear probing. Each supported dataset has its own mapping file with a standardized format, enabling consistent evaluation across different audio classification tasks.

---

# Page: Experiments and Usage

# Experiments and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [class_labels/GTZAN_class_labels.json](class_labels/GTZAN_class_labels.json)
- [experiment_scripts/eval_retrieval_freesound.sh](experiment_scripts/eval_retrieval_freesound.sh)
- [experiment_scripts/finetune-esc50.sh](experiment_scripts/finetune-esc50.sh)
- [experiment_scripts/finetune-fsd50k.sh](experiment_scripts/finetune-fsd50k.sh)
- [experiment_scripts/htsat-roberta-large-dataset-fusion.sh](experiment_scripts/htsat-roberta-large-dataset-fusion.sh)
- [experiment_scripts/train-htsat-roberta.sh](experiment_scripts/train-htsat-roberta.sh)
- [experiment_scripts/train-pann-roberta.sh](experiment_scripts/train-pann-roberta.sh)
- [experiment_scripts/zeroshot_esc50.sh](experiment_scripts/zeroshot_esc50.sh)
- [src/laion_clap/clap_module/utils.py](src/laion_clap/clap_module/utils.py)

</details>



This page documents how to run experiments and leverage the CLAP (Contrastive Language-Audio Pretraining) system for various audio-text applications. It covers experiment scripts, command-line parameters, and best practices for training, evaluating, and using CLAP models. For information about pre-trained models, see [Pre-trained Models](#6.1), and for details about the core CLAP module architecture, see [CLAP Core Module](#2).

## 1. Experiment Types

CLAP supports several types of experiments, categorized into training, evaluation, and finetuning.

```mermaid
flowchart TD
    subgraph "CLAP Experiments"
        Training["Training Experiments"] --> |"Train from scratch"| NewModel["New CLAP Model"]
        Training --> |"Continue training"| Resume["Resume from Checkpoint"]
        
        Evaluation["Evaluation Experiments"] --> ZeroShot["Zero-shot Classification"]
        Evaluation --> Retrieval["Audio-Text Retrieval"]
        Evaluation --> LinearProbe["Linear Probe Evaluation"]
        
        Finetuning["Finetuning Experiments"] --> ESC["ESC-50 Finetuning"]
        Finetuning --> FSD["FSD50K Finetuning"]
        
        NewModel --> Evaluation
        Resume --> Evaluation
        NewModel --> Finetuning
        Resume --> Finetuning
    end
```

Sources: [experiment_scripts/train-htsat-roberta.sh](), [experiment_scripts/zeroshot_esc50.sh](), [experiment_scripts/finetune-esc50.sh](), [experiment_scripts/finetune-fsd50k.sh](), [experiment_scripts/eval_retrieval_freesound.sh]()

### 1.1 Training Experiments

Training experiments create new CLAP models or continue training from existing checkpoints. They typically involve contrastive learning between audio and text encodings.

### 1.2 Evaluation Experiments

Evaluation experiments assess model performance using:

- **Zero-shot classification**: Tests models on classifying audio into textual categories without specific training on the target dataset
- **Retrieval evaluation**: Measures the model's ability to retrieve relevant audio given text queries and vice versa
- **Linear probe evaluation**: Evaluates representation quality by training a linear classifier on frozen embeddings

### 1.3 Finetuning Experiments

Finetuning experiments adapt pre-trained CLAP models to specific datasets or tasks, typically by training a classification head while keeping the base encoders frozen or applying minimal updates.

## 2. Running Experiments

CLAP experiments are executed via shell scripts that call Python modules with appropriate parameters.

```mermaid
flowchart LR
    subgraph "Experiment Execution Flow"
        ShellScript["Shell Script (.sh)"] --> |"calls"| PythonModule["Python Module"]
        PythonModule --> |"loads"| CLAPModel["CLAP Model"]
        PythonModule --> |"processes"| Dataset["Dataset"]
        
        CLAPModel --> |"trained on"| Dataset
        CLAPModel --> |"evaluated on"| Dataset
        
        Dataset --> |"uses"| ClassLabels["Class Label Mappings"]
        
        PythonModule --> |"generates"| Metrics["Performance Metrics"]
        PythonModule --> |"saves"| Checkpoint["Model Checkpoint"]
    end
```

Sources: [experiment_scripts/train-htsat-roberta.sh](), [experiment_scripts/zeroshot_esc50.sh](), [src/laion_clap/clap_module/utils.py:348-362]()

### 2.1 Common Parameters

Most experiment scripts share these key parameters:

| Parameter | Purpose | Example Value |
|-----------|---------|---------------|
| `--amodel` | Audio encoder model | `HTSAT-tiny`, `PANN-14` |
| `--tmodel` | Text encoder model | `roberta`, `bert` |
| `--batch-size` | Batch size for training/evaluation | `96`, `512` |
| `--datasetnames` | Datasets to use | `"Clotho" "audiocaps"` |
| `--datasetinfos` | Dataset splits | `"train" "test"` |
| `--precision` | Numerical precision | `"fp32"` |
| `--pretrained` | Path to pre-trained model | `"/path/to/checkpoints"` |
| `--data-filling` | Audio data filling strategy | `"repeatpad"` |
| `--data-truncating` | Audio data truncating strategy | `"rand_trunc"`, `"fusion"` |
| `--class-label-path` | Path to class labels JSON | `"../class_labels/ESC50_class_labels_indices_space.json"` |

Sources: [experiment_scripts/zeroshot_esc50.sh](), [experiment_scripts/htsat-roberta-large-dataset-fusion.sh](), [experiment_scripts/train-htsat-roberta.sh]()

### 2.2 Dataset Configuration

Datasets are specified using the `--datasetnames` and `--datasetinfos` parameters, which determine which datasets and splits to use.

```mermaid
flowchart TD
    subgraph "Dataset Loading Process"
        DatasetNames["--datasetnames Parameter"] --> DatasetHandler["get_tar_path_from_dataset_name()"]
        DatasetInfos["--datasetinfos Parameter"] --> DatasetHandler
        
        DatasetHandler --> |"resolves to"| TarPaths["TAR File Paths"]
        TarPaths --> |"loads"| WebDataset["WebDataset Loader"]
        
        WebDataset --> |"processes"| AudioData["Audio Data"]
        WebDataset --> |"processes"| TextData["Text Data"]
        
        ClassLabelPath["--class-label-path"] --> |"loads"| ClassLabels["Class Labels"]
    end
```

Sources: [src/laion_clap/clap_module/utils.py:113-151](), [src/laion_clap/clap_module/utils.py:14-59]()

CLAP supports a wide range of datasets, defined in the `dataset_split` dictionary:

```python
dataset_split = {
    "audiocaps": ["train", "valid", "test"],
    "audioset": ["balanced_train", "unbalanced_train", "eval"],
    "esc50": ["train", "test"],
    "FSD50K": ["train", "test", "valid"],
    # and many more
}
```

Sources: [src/laion_clap/clap_module/utils.py:14-59]()

## 3. Experiment Examples

This section provides examples of common experiment types.

### 3.1 Training a CLAP Model

The following example trains a CLAP model with HTSAT-tiny audio encoder and RoBERTa text encoder:

```bash
python -m training.main \
    --batch-size=96 \
    --lr=1e-4 \
    --epochs=45 \
    --workers=6 \
    --amodel HTSAT-tiny \
    --tmodel roberta \
    --datasetnames "Clotho" "audiocaps" \
    --datasetinfos "train" "unbalanced_train" \
    --data-filling "repeatpad" \
    --data-truncating "rand_trunc" \
    --pretrained-audio /path/to/audio_pretrained_model.ckpt
```

This script initializes the audio encoder with pre-trained weights and trains the full model on Clotho and AudioCaps datasets.

Sources: [experiment_scripts/train-htsat-roberta.sh:37-66]()

### 3.2 Zero-shot Classification

Run zero-shot classification on ESC-50 dataset using a pre-trained model:

```bash
python -m evaluate.eval_zeroshot_classification \
    --dataset-type="webdataset" \
    --batch-size=512 \
    --amodel HTSAT-tiny \
    --tmodel roberta \
    --datasetnames "esc50_no_overlap" \
    --datasetinfos "train" \
    --data-filling "repeatpad" \
    --data-truncating "rand_trunc" \
    --freeze-text \
    --class-label-path="../class_labels/ESC50_class_labels_indices_space.json" \
    --pretrained="/path/to/checkpoints"
```

This evaluates the model's ability to classify sounds into ESC-50 categories without specific training on this task.

Sources: [experiment_scripts/zeroshot_esc50.sh:1-19]()

### 3.3 Finetuning on FSD50K

Finetune a pre-trained model on the FSD50K dataset:

```bash
python -m evaluate.eval_linear_probe \
    --batch-size=160 \
    --lr=1e-4 \
    --epochs=100 \
    --amodel PANN-14 \
    --tmodel roberta \
    --datasetnames "fsd50k_class_label" \
    --datasetinfos "train" \
    --freeze-text \
    --lp-loss="bce" \
    --lp-metrics="map" \
    --lp-mlp \
    --class-label-path="../class_labels/FSD50k_class_labels_indices.json" \
    --pretrained="/path/to/checkpoints" \
    --data-filling "repeatpad" \
    --data-truncating "rand_trunc"
```

This finetunes a model for multi-label classification on FSD50K, freezing the text encoder while training the audio encoder and a classification head.

Sources: [experiment_scripts/finetune-fsd50k.sh:37-69]()

### 3.4 Audio-Text Retrieval Evaluation

Evaluate a model's retrieval performance:

```bash
python -m evaluate.eval_retrieval_main \
    --batch-size=512 \
    --amodel HTSAT-tiny \
    --tmodel roberta \
    --datasetnames "freesound_no_overlap_noesc50" \
    --datasetinfos "train" \
    --freeze-text \
    --data-filling "repeatpad" \
    --data-truncating "rand_trunc" \
    --pretrained="/path/to/checkpoints"
```

This evaluates the model's audio-text retrieval capabilities on the Freesound dataset.

Sources: [experiment_scripts/eval_retrieval_freesound.sh:37-63]()

## 4. Model Variants and Configurations

CLAP supports various model configurations through its command-line parameters.

```mermaid
flowchart TD
    subgraph "CLAP Model Configurations"
        AudioEncoders["Audio Encoders"] --> HTSAT["HTSAT-tiny/base"]
        AudioEncoders --> PANN["PANN-14"]
        
        TextEncoders["Text Encoders"] --> RoBERTa["RoBERTa"]
        TextEncoders --> BERT["BERT"]
        
        DataProcessing["Data Processing Options"] --> Filling["Data Filling"]
        DataProcessing --> Truncating["Data Truncating"]
        
        Filling --> RepeatPad["repeatpad"]
        Truncating --> RandTrunc["rand_trunc"]
        Truncating --> Fusion["fusion"]
        
        FusionOptions["Fusion Options"] --> EnableFusion["--enable-fusion"]
        EnableFusion --> FusionType["--fusion-type"]
        FusionType --> AFF2D["aff_2d"]
    end
```

Sources: [experiment_scripts/htsat-roberta-large-dataset-fusion.sh:37-70](), [experiment_scripts/train-pann-roberta.sh:37-66](), [experiment_scripts/train-htsat-roberta.sh:37-66]()

### 4.1 Audio Encoders

- **HTSAT-tiny/base**: Hierarchical Token-Semantic Audio Transformer (smaller or larger variant)
- **PANN-14**: PANNs (Pre-trained Audio Neural Networks) with 14 layers

### 4.2 Text Encoders

- **RoBERTa**: Robustly optimized BERT approach
- **BERT**: Bidirectional Encoder Representations from Transformers

### 4.3 Fusion Options

Some configurations support fusion-based approaches:

```bash
python -m training.main \
    --amodel HTSAT-tiny \
    --tmodel roberta \
    --data-truncating "fusion" \
    --enable-fusion \
    --fusion-type "aff_2d"
```

This enables a fusion mechanism to enhance the connection between audio and text representations.

Sources: [experiment_scripts/htsat-roberta-large-dataset-fusion.sh:67-69]()

## 5. Best Practices

### 5.1 Training

- **Batch Size**: Use 96-160 for training, larger (512) for evaluation
- **Learning Rate**: 1e-4 is a good default value
- **Data Processing**: 
  - Use `"repeatpad"` for data filling
  - Use `"rand_trunc"` for standard training or `"fusion"` for fusion models
- **Model Selection**: 
  - HTSAT-tiny + RoBERTa for balanced performance
  - PANN-14 + RoBERTa for higher accuracy but slower inference

### 5.2 Evaluation

- **Zero-shot Classification**: 
  - Always provide appropriate class label mappings
  - Use `--freeze-text` to prevent updates to text encoder
- **Retrieval Evaluation**:
  - Use larger batch sizes (512) for more reliable results
  - Monitor mAP@10 as the primary metric
- **Linear Probing**:
  - Use `--lp-loss="bce"` for multi-label tasks (FSD50K)
  - Use `--lp-loss="ce"` for single-label tasks (ESC-50)
  - Include `--lp-mlp` for better performance

### 5.3 Working with Custom Datasets

To use a custom dataset:

1. Create a class label JSON file mapping class names to indices
2. Format your dataset following WebDataset standards
3. Add your dataset name and splits to the pipeline
4. Specify the path to your dataset with appropriate parameters

## 6. Conclusion

This guide provides an overview of how to run experiments and use the CLAP system for audio-text understanding tasks. By following the examples and best practices outlined here, you can effectively train, evaluate, and finetune CLAP models for various applications.

For more details on model architectures, see [CLAP Core Module](#2), or for specific information about evaluation methods, see [Evaluation System](#4).

Sources: [experiment_scripts/zeroshot_esc50.sh](), [experiment_scripts/htsat-roberta-large-dataset-fusion.sh](), [experiment_scripts/train-pann-roberta.sh](), [experiment_scripts/train-htsat-roberta.sh](), [experiment_scripts/finetune-fsd50k.sh](), [experiment_scripts/finetune-esc50.sh](), [experiment_scripts/eval_retrieval_freesound.sh](), [src/laion_clap/clap_module/utils.py]()

---

# Page: Pre-trained Models

# Pre-trained Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [experiment_scripts/train-only-clotho.sh](experiment_scripts/train-only-clotho.sh)
- [pyproject.toml](pyproject.toml)
- [src/laion_clap/clap_module/factory.py](src/laion_clap/clap_module/factory.py)
- [src/laion_clap/hook.py](src/laion_clap/hook.py)
- [src/laion_clap/unit_test.py](src/laion_clap/unit_test.py)

</details>



This page documents the available pre-trained CLAP (Contrastive Language-Audio Pretraining) models, their architecture configurations, and how to use them. These models are trained to learn joint representations of audio and text through contrastive learning, enabling cross-modal retrieval and zero-shot classification capabilities. For information about running experiments with these models, see [Running Experiments](#6.2).

## Overview of Available Models

LAION-AI/CLAP provides several pre-trained model checkpoints optimized for different audio domains and use cases. All models are hosted on Hugging Face and can be loaded directly through the CLAP API.

### Model Checkpoint Repository Structure

```mermaid
flowchart TD
    subgraph "HuggingFace Repository"
        HF["lukewys/laion_clap"]
        HF --> General["General Audio Models"]
        HF --> Music["Music-specific Models"]
        HF --> Multi["Multi-domain Models"]
        
        General --> Gen1["630k-audioset-best.pt"]
        General --> Gen2["630k-best.pt"]
        General --> Gen3["630k-audioset-fusion-best.pt"]
        General --> Gen4["630k-fusion-best.pt"]
        
        Music --> Mus1["music_audioset_epoch_15_esc_90.14.pt"]
        
        Multi --> Multi1["music_speech_epoch_15_esc_89.25.pt"]
        Multi --> Multi2["music_speech_audioset_epoch_15_esc_89.98.pt"]
    end
    
    style HF stroke-width:2px
```

Sources: [README.md:112-148]()

### Available Pre-trained Checkpoints

The table below summarizes the available pre-trained models and their recommended use cases:

| Checkpoint Name | Audio Encoder | Fusion | Best For | ESC-50 | GTZAN |
|-----------------|---------------|--------|----------|--------|-------|
| 630k-audioset-best.pt | HTSAT-tiny | No | General audio <10s | - | - |
| 630k-best.pt | HTSAT-tiny | No | General audio <10s | - | - |
| 630k-audioset-fusion-best.pt | HTSAT-tiny | Yes | Variable-length audio | - | - |
| 630k-fusion-best.pt | HTSAT-tiny | Yes | Variable-length audio | - | - |
| music_audioset_epoch_15_esc_90.14.pt | HTSAT-base | No | Music | 90.14% | 71% |
| music_speech_epoch_15_esc_89.25.pt | HTSAT-base | No | Music & Speech | 89.25% | 69% |
| music_speech_audioset_epoch_15_esc_89.98.pt | HTSAT-base | No | General audio, Music & Speech | 89.98% | 51% |

Sources: [README.md:112-148]()

## Model Architecture

The CLAP model consists of parallel audio and text encoders that project their respective inputs into a shared embedding space, where contrastive learning aligns the representations.

### Architecture Overview

```mermaid
flowchart TD
    subgraph "CLAP Model"
        Input1["Audio Input"] --> AE["Audio Encoder"]
        Input2["Text Input"] --> TE["Text Encoder"]
        
        AE --> AP["Audio Projection Layer"]
        TE --> TP["Text Projection Layer"]
        
        AP --> ES["Shared Embedding Space"]
        TP --> ES
        
        ES --> CL["Contrastive Learning"]
    end
    
    subgraph "Audio Encoder Options"
        AE1["HTSAT-tiny"]
        AE2["HTSAT-base"]
        AE3["PANN-14"]
    end
    
    subgraph "Text Encoder Options"
        TE1["RoBERTa"]
        TE2["BERT"]
    end
    
    AE1 & AE2 & AE3 -.- AE
    TE1 & TE2 -.- TE
```

Sources: [src/laion_clap/clap_module/factory.py:73-142](), [README.md:31-35]()

### Fusion vs. Non-Fusion Models

CLAP provides two types of models:

1. **Non-Fusion Models**: Process fixed-length audio segments (typically 10 seconds). For longer audio, a random segment is selected during processing.

2. **Fusion Models**: Handle variable-length audio using a feature fusion mechanism, preserving information from the entire audio file.

```mermaid
flowchart LR
    subgraph "Audio Input Processing"
        A["Audio Input"]
        
        subgraph "Non-Fusion Model (enable_fusion=False)"
            RT["'rand_trunc' Truncation"]
            A --> RT
            RT --> FE1["Fixed-length Encoder Input"]
        end
        
        subgraph "Fusion Model (enable_fusion=True)"
            FU["'fusion' Truncation"]
            A --> FU
            FU --> FE2["Variable-length Encoder Input"]
        end
    end
```

Sources: [src/laion_clap/hook.py:145-148](), [src/laion_clap/hook.py:183-184]()

## Loading Pre-trained Models

The CLAP API provides several ways to load pre-trained models, depending on your requirements.

### Default Model Loading

```mermaid
flowchart TD
    Start["Initialize CLAP_Module"] --> Decision{"enable_fusion?"}
    Decision -->|Yes| LoadF["Load fusion model\n(model_id=3)"]
    Decision -->|No| LoadNF["Load non-fusion model\n(model_id=1)"]
    LoadF & LoadNF --> Check{"Model already\ndownloaded?"}
    Check -->|Yes| Use["Use local checkpoint"]
    Check -->|No| Download["Download from HuggingFace"]
    Download --> Use
    Use --> End["Model Ready"]
```

Sources: [src/laion_clap/hook.py:75-119]()

To load the default pre-trained model:

```python
import laion_clap

# Load default non-fusion model
model = laion_clap.CLAP_Module(enable_fusion=False)
model.load_ckpt()

# Or load default fusion model
model = laion_clap.CLAP_Module(enable_fusion=True)
model.load_ckpt()
```

Sources: [README.md:37-62](), [src/laion_clap/unit_test.py:23-24]()

### Loading Specific Models

To load a specific model by checkpoint path:

```python
import laion_clap

model = laion_clap.CLAP_Module(enable_fusion=False)
model.load_ckpt('path/to/checkpoint.pt')
```

Sources: [README.md:138-140]()

### Loading Larger Models

For the larger HTSAT-base models, specify the audio encoder architecture:

```python
import laion_clap

model = laion_clap.CLAP_Module(enable_fusion=False, amodel='HTSAT-base')
model.load_ckpt('path/to/music_audioset_epoch_15_esc_90.14.pt')
```

Sources: [README.md:138-140]()

## Model Selection Guide

Below is a flowchart to help select the appropriate pre-trained model based on your use case:

```mermaid
flowchart TD
    Start["Select CLAP Model"] --> Q1{"Audio Length?"}
    Q1 -->|"Fixed (<10s)"| Q2{"Domain?"}
    Q1 -->|"Variable (>10s)"| F["Use Fusion Model:\n630k-audioset-fusion-best.pt"]
    
    Q2 -->|"General Audio"| G["Use:\n630k-audioset-best.pt"]
    Q2 -->|"Music"| M["Use:\nmusic_audioset_epoch_15_esc_90.14.pt"]
    Q2 -->|"Speech + Music"| SM["Use:\nmusic_speech_epoch_15_esc_89.25.pt"]
    Q2 -->|"General + Music + Speech"| GMS["Use:\nmusic_speech_audioset_epoch_15_esc_89.98.pt"]
```

Sources: [README.md:118-134]()

## Model Performance

The pre-trained models have been evaluated on various benchmark datasets. Performance metrics include zero-shot classification accuracy on ESC-50 (environmental sound classification) and GTZAN (music genre classification).

### Zero-shot Classification Example

The CLAP models can perform zero-shot classification without any fine-tuning. Below is an example of how to run zero-shot classification on the ESC-50 dataset:

```python
import laion_clap
import torch
import numpy as np

# Load the model
model = laion_clap.CLAP_Module(enable_fusion=False, device='cuda:0')
model.load_ckpt()

# Prepare class texts and audio files
class_texts = ["This is a sound of " + class_name for class_name in class_names]
text_embed = model.get_text_embedding(class_texts)
audio_embed = model.get_audio_embedding_from_filelist(audio_files)

# Zero-shot classification
similarity = torch.tensor(audio_embed) @ torch.tensor(text_embed).t()
predictions = torch.argmax(similarity, dim=1)
```

Sources: [README.md:197-249]()

### Performance Metrics

Expected performance metrics for zero-shot classification on the first fold of ESC-50:

| Model Type | Mean Rank | Median Rank | R@1 | R@5 | R@10 | mAP@10 |
|------------|-----------|-------------|-----|-----|------|--------|
| Non-fusion | 1.1450 | 1.0000 | 0.9275 | 0.9975 | 1.0000 | 0.9556 |
| Fusion | 1.2425 | 1.0000 | 0.9050 | 0.9900 | 0.9925 | 0.9407 |

Sources: [README.md:257-263]()

## Pre-training Datasets

The CLAP models were trained on various datasets, including:

- LAION-Audio-630K: The primary dataset used for pre-training
- AudioSet: A large-scale dataset of annotated audio events
- Music datasets: Various music datasets for music-specific models
- Speech datasets: Various speech datasets for speech-specific models

The training process includes techniques like feature fusion and keyword-to-caption augmentation to enhance model performance.

Sources: [README.md:168-171](), [README.md:130-134]()

## Usage Recommendations

- For general audio classification or retrieval with short audio clips, use the non-fusion model
- For longer audio files, use the fusion model which better handles variable-length inputs
- For music-specific tasks, use the dedicated music model
- For mixed audio domains, select the appropriate multi-domain model

When loading models, ensure the model configuration (fusion vs. non-fusion, audio encoder architecture) matches the checkpoint being loaded.

Sources: [README.md:118-134]()

---

# Page: Running Experiments

# Running Experiments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [class_labels/GTZAN_class_labels.json](class_labels/GTZAN_class_labels.json)
- [experiment_scripts/esc50_api.py](experiment_scripts/esc50_api.py)
- [experiment_scripts/eval_retrieval_freesound.sh](experiment_scripts/eval_retrieval_freesound.sh)
- [experiment_scripts/finetune-esc50.sh](experiment_scripts/finetune-esc50.sh)
- [experiment_scripts/finetune-fsd50k.sh](experiment_scripts/finetune-fsd50k.sh)
- [experiment_scripts/htsat-roberta-large-dataset-fusion.sh](experiment_scripts/htsat-roberta-large-dataset-fusion.sh)
- [experiment_scripts/train-htsat-roberta.sh](experiment_scripts/train-htsat-roberta.sh)
- [experiment_scripts/train-pann-roberta.sh](experiment_scripts/train-pann-roberta.sh)
- [experiment_scripts/zeroshot_esc50.sh](experiment_scripts/zeroshot_esc50.sh)
- [src/laion_clap/clap_module/utils.py](src/laion_clap/clap_module/utils.py)
- [src/tests/__init__.py](src/tests/__init__.py)
- [src/tests/check_ckpt.py](src/tests/check_ckpt.py)
- [src/tests/check_tars.py](src/tests/check_tars.py)
- [src/tests/data_loader_test.py](src/tests/data_loader_test.py)

</details>



This document provides guidance on setting up and running experiments with the CLAP (Contrastive Language-Audio Pretraining) system. It covers the execution of training, evaluation, and fine-tuning tasks using the experiment scripts provided in the repository. For information about pre-trained models, see [Pre-trained Models](#6.1).

## Experiment Overview

The CLAP system supports various types of experiments to train models, evaluate their performance, and fine-tune them on specific datasets. The experiment workflow typically involves selecting an appropriate script, configuring parameters, and executing on either a local machine or a distributed computing environment like SLURM.

```mermaid
flowchart TD
    subgraph "Experiment Workflow"
        dataset[/"Select Dataset(s)"/] --> model["Choose Model Architecture"]
        model --> params["Configure Parameters"]
        params --> env["Select Execution Environment"]
        env --> run["Run Experiment Script"]
        run --> result["Analyze Results"]
    end
```

Sources: [experiment_scripts/zeroshot_esc50.sh:1-20](), [experiment_scripts/train-htsat-roberta.sh:1-67]()

## Types of Experiments

CLAP supports three main types of experiments, each with specific scripts and configurations:

### Training Experiments

Training experiments train CLAP models from scratch or continue training from checkpoints. These typically use a large collection of audio-text paired data.

### Evaluation Experiments

Evaluation experiments assess trained models using various methods:

- **Zero-shot Classification**: Evaluate model performance on classification tasks without task-specific training
- **Retrieval Evaluation**: Measure audio-to-text and text-to-audio retrieval performance
- **Linear Probe Evaluation**: Assess representation quality by training a linear classifier on frozen embeddings

### Fine-tuning Experiments

Fine-tuning experiments adapt pre-trained CLAP models to specific downstream tasks or datasets.

```mermaid
graph LR
    subgraph "Experiment Types"
        Training["Training Scripts"] --> |HTSAT Audio Encoder| HTSAT["train-htsat-roberta.sh"]
        Training --> |PANN Audio Encoder| PANN["train-pann-roberta.sh"]
        Training --> |Fusion Model| Fusion["htsat-roberta-large-dataset-fusion.sh"]
        
        Evaluation["Evaluation Scripts"] --> ZeroShot["zeroshot_esc50.sh"]
        Evaluation --> Retrieval["eval_retrieval_freesound.sh"]
        
        FineTuning["Fine-tuning Scripts"] --> ESC["finetune-esc50.sh"]
        FineTuning --> FSD["finetune-fsd50k.sh"]
    end
```

Sources: [experiment_scripts/train-htsat-roberta.sh:1-67](), [experiment_scripts/train-pann-roberta.sh:1-67](), [experiment_scripts/htsat-roberta-large-dataset-fusion.sh:1-71](), [experiment_scripts/zeroshot_esc50.sh:1-20](), [experiment_scripts/eval_retrieval_freesound.sh:1-63](), [experiment_scripts/finetune-esc50.sh:1-70](), [experiment_scripts/finetune-fsd50k.sh:1-70]()

## Setting Up Experiments

### Data Preparation

Most experiments require access to datasets. The system supports both local and remote (AWS S3) data sources:

```mermaid
flowchart TD
    subgraph "Data Loading Flow"
        datasetNames["Dataset Names"] -->|get_tar_path_from_dataset_name| dataPath["Data Paths"]
        dataPath -->|remote data| webDataset["WebDataset Loading"]
        dataPath -->|local data| localDataset["Local Data Loading"]
        webDataset --> audioProc["Audio Processing"]
        localDataset --> audioProc
        webDataset --> textProc["Text Processing"]
        localDataset --> textProc
        audioProc --> batchCollation["Batch Collation"]
        textProc --> batchCollation
        labelMappings["Class Label Mappings"] --> textProc
    end
```

Sources: [src/laion_clap/clap_module/utils.py:113-151](), [src/tests/data_loader_test.py:27-35]()

### Model Selection

Choose between different audio and text encoder architectures:

| Audio Encoders | Text Encoders |
|----------------|---------------|
| HTSAT-tiny     | RoBERTa       |
| HTSAT-base     | BERT          |
| PANN-14        |               |

When selecting a model, consider:
- HTSAT models provide better performance for general audio understanding
- PANN models excel at acoustic scene classification
- RoBERTa typically outperforms BERT for text encoding in CLAP

### Parameter Configuration

Key parameters to configure in experiment scripts:

| Parameter | Description | Example Values |
|-----------|-------------|---------------|
| `--amodel` | Audio encoder architecture | HTSAT-tiny, PANN-14 |
| `--tmodel` | Text encoder architecture | roberta, bert |
| `--datasetnames` | Dataset names | "Clotho" "audiocaps" "ESC50_1" |
| `--batch-size` | Batch size for training | 96, 160, 512 |
| `--lr` | Learning rate | 1e-4 |
| `--epochs` | Number of training epochs | 45, 100 |
| `--seed` | Random seed for reproducibility | 3407 |
| `--precision` | Computational precision | "fp32", "amp" |
| `--workers` | Number of data loading workers | 4, 6 |
| `--pretrained` | Path to pretrained model checkpoint | "/path/to/checkpoints" |
| `--class-label-path` | Path to class label JSON file | "../class_labels/ESC50_class_labels_indices_space.json" |

Sources: [experiment_scripts/zeroshot_esc50.sh:1-20](), [experiment_scripts/train-htsat-roberta.sh:37-66](), [experiment_scripts/finetune-esc50.sh:37-69]()

## Running Experiments

### Local Execution

For local execution, modify the experiment script by removing SLURM-specific configurations and run with Python:

```bash
# From the repository root
python -m evaluate.eval_zeroshot_classification \
  --dataset-type="webdataset" \
  --precision="fp32" \
  --batch-size=512 \
  --workers=6 \
  --amodel HTSAT-tiny \
  --tmodel roberta \
  --datasetnames "esc50_no_overlap" \
  --seed 3407 \
  --logs ./logs \
  --data-filling "repeatpad" \
  --data-truncating "rand_trunc" \
  --freeze-text \
  --class-label-path="../class_labels/ESC50_class_labels_indices_space.json" \
  --pretrained="/path/to/checkpoints"
```

### SLURM Execution

Many experiment scripts are configured for SLURM job submission. The typical structure includes:

1. SLURM directives (`#SBATCH`) for resource allocation
2. Environment configuration
3. Node and communication setup
4. Main experiment command

To run on a SLURM cluster:

```bash
sbatch experiment_scripts/train-htsat-roberta.sh
```

The script architecture typically follows this pattern:

```mermaid
flowchart TD
    subgraph "SLURM Experiment Script Structure"
        slurmDirectives["SLURM Directives"] --> envSetup["Environment Setup"]
        envSetup --> nodeConfig["Node Configuration"]
        nodeConfig --> executeCmd["Execute Main Command"]
    end
```

Sources: [experiment_scripts/train-htsat-roberta.sh:1-36](), [experiment_scripts/finetune-esc50.sh:1-36]()

## Common Experiment Examples

### Zero-Shot Classification

Evaluates how well a pre-trained CLAP model can classify audio samples into categories without specific training:

```bash
python -m evaluate.eval_zeroshot_classification \
  --dataset-type="webdataset" \
  --precision="fp32" \
  --batch-size=512 \
  --workers=6 \
  --amodel HTSAT-tiny \
  --tmodel roberta \
  --datasetnames "esc50_no_overlap" \
  --remotedata \
  --seed 3407 \
  --logs ./logs \
  --data-filling "repeatpad" \
  --data-truncating "rand_trunc" \
  --freeze-text \
  --class-label-path="../class_labels/ESC50_class_labels_indices_space.json" \
  --pretrained="/path/to/checkpoints"
```

Sources: [experiment_scripts/zeroshot_esc50.sh:1-20](), [experiment_scripts/esc50_api.py:1-48]()

### Training HTSAT-RoBERTa Model

Trains a CLAP model with HTSAT-tiny audio encoder and RoBERTa text encoder:

```bash
python -m training.main \
  --save-frequency 5 \
  --save-top-performance 3 \
  --save-most-recent \
  --dataset-type="webdataset" \
  --precision="fp32" \
  --batch-size=96 \
  --lr=1e-4 \
  --wd=0.0 \
  --epochs=45 \
  --workers=6 \
  --use-bn-sync \
  --amodel HTSAT-tiny \
  --tmodel roberta \
  --warmup 3200 \
  --datasetnames "Clotho" "audiocaps" \
  --datasetinfos "train" "unbalanced_train" \
  --top-k-checkpoint-select-dataset="Clotho-test" \
  --top-k-checkpoint-select-metric="mAP@10" \
  --logs /path/to/logs \
  --seed 3407 \
  --remotedata \
  --optimizer "adam" \
  --data-filling "repeatpad" \
  --data-truncating "rand_trunc" \
  --pretrained-audio /path/to/audio_pretrained_model
```

Sources: [experiment_scripts/train-htsat-roberta.sh:37-66]()

### Fine-tuning on ESC-50

Fine-tunes a pre-trained CLAP model on the ESC-50 dataset:

```bash
python -m evaluate.eval_linear_probe \
  --save-frequency 50 \
  --save-top-performance 3 \
  --dataset-type="webdataset" \
  --precision="fp32" \
  --batch-size=160 \
  --lr=1e-4 \
  --wd=0.1 \
  --epochs=100 \
  --workers=4 \
  --use-bn-sync \
  --freeze-text \
  --amodel PANN-14 \
  --tmodel roberta \
  --datasetnames "esc50" \
  --datasetinfos "train" \
  --seed 3407 \
  --remotedata \
  --logs /path/to/logs \
  --lp-loss="ce" \
  --lp-metrics="acc" \
  --lp-lr=1e-4 \
  --lp-mlp \
  --class-label-path="../class_labels/ESC50_class_labels_indices_space.json" \
  --pretrained="/path/to/checkpoints" \
  --data-filling "repeatpad" \
  --data-truncating "rand_trunc" \
  --optimizer "adam"
```

Sources: [experiment_scripts/finetune-esc50.sh:37-69]()

## Understanding Experiment Script Components

The experiment scripts translate to Python module calls with appropriate arguments. Here's how they map to the system architecture:

```mermaid
graph TD
    subgraph "Experiment Scripts to System Mapping"
        trainScripts["Training Scripts"] --> trainModule["training.main"]
        trainModule --> clap["CLAP_Module"]
        
        evalScripts["Evaluation Scripts"] --> zeroShotModule["evaluate.eval_zeroshot_classification"]
        evalScripts --> retrievalModule["evaluate.eval_retrieval_main"]
        evalScripts --> linearProbeModule["evaluate.eval_linear_probe"]
        
        zeroShotModule --> clap
        retrievalModule --> clap
        linearProbeModule --> clap
        
        dataUtils["utils.get_tar_path_from_dataset_name"] --> trainModule
        dataUtils --> zeroShotModule
        dataUtils --> retrievalModule
        dataUtils --> linearProbeModule
        
        classLabels["Class Label Mappings"] --> zeroShotModule
        classLabels --> linearProbeModule
    end
```

Sources: [experiment_scripts/zeroshot_esc50.sh:1-20](), [experiment_scripts/train-htsat-roberta.sh:37-66](), [experiment_scripts/finetune-esc50.sh:37-69](), [experiment_scripts/eval_retrieval_freesound.sh:37-63]()

## Debugging Experiments

When debugging experiments, you can use the test scripts provided in the `src/tests` directory:

1. **Check Tar Files**: Verifies integrity of WebDataset tar files
   ```bash
   python -m tests.check_tars --tar-path path/to/tars
   ```

2. **Data Loader Test**: Checks if data can be correctly loaded
   ```bash
   python -m tests.data_loader_test
   ```

3. **Checkpoint Verification**: Compares model states between different checkpoints
   ```bash
   python -m tests.check_ckpt
   ```

Sources: [src/tests/check_tars.py:1-121](), [src/tests/data_loader_test.py:1-60](), [src/tests/check_ckpt.py:1-802]()

## Result Analysis

After running experiments, results are stored in the specified logs directory. Key metrics to analyze include:

| Experiment Type | Key Metrics |
|-----------------|-------------|
| Training | Loss, validation mAP@10 |
| Zero-shot Classification | Accuracy, mean rank, R@k |
| Retrieval | Recall@k, mAP@10 |
| Linear Probe | Accuracy (for ESC-50), mAP (for FSD50K) |

```mermaid
flowchart TD
    subgraph "Result Analysis Flow"
        experiment["Run Experiment"] --> logs["Log Files"]
        logs --> checkpoints["Model Checkpoints"]
        logs --> metrics["Performance Metrics"]
        checkpoints --> modelSelection["Select Best Model"]
        metrics --> modelSelection
        modelSelection --> deploy["Deploy Model"]
    end
```

Sources: [experiment_scripts/esc50_api.py:25-48]()

## Class Label Mappings

Many experiments, especially those involving classification, require class label mappings. These are JSON files in the `class_labels` directory that map class names to indices:

```json
{
    "blues": 0,
    "classical": 1,
    "country": 2,
    ...
}
```

The path to the appropriate class label file is specified via the `--class-label-path` parameter.

Sources: [class_labels/GTZAN_class_labels.json:1-12]()

---

# Page: Best Practices

# Best Practices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [experiment_scripts/esc50_api.py](experiment_scripts/esc50_api.py)
- [experiment_scripts/train-only-clotho.sh](experiment_scripts/train-only-clotho.sh)
- [pyproject.toml](pyproject.toml)
- [src/laion_clap/hook.py](src/laion_clap/hook.py)
- [src/laion_clap/training/data.py](src/laion_clap/training/data.py)
- [src/laion_clap/training/train.py](src/laion_clap/training/train.py)
- [src/laion_clap/unit_test.py](src/laion_clap/unit_test.py)
- [src/tests/__init__.py](src/tests/__init__.py)
- [src/tests/check_ckpt.py](src/tests/check_ckpt.py)
- [src/tests/check_tars.py](src/tests/check_tars.py)
- [src/tests/data_loader_test.py](src/tests/data_loader_test.py)

</details>



This page provides guidelines and recommendations for effectively using, training, and evaluating CLAP (Contrastive Language-Audio Pretraining) models. These best practices are derived from the experience of the CLAP development team and aim to help users achieve optimal results with the system.

For installation instructions and quick start guides, please see [Installation and Quick Start](#1.1). For details on the core architecture, refer to [CLAP Core Module](#2).

## 1. Model Selection Guidelines

CLAP offers different model variants to accommodate various use cases. Selecting the appropriate model is crucial for optimal performance.

```mermaid
flowchart TD
    Start["Select CLAP Model"] --> Q1{"Audio Length?"}
    Q1 -->|"Fixed (≤10 sec)"| Q2{"Task Type?"}
    Q1 -->|"Variable"| Q4{"Task Type?"}
    
    Q2 -->|"General Audio"| NonFusion["Non-fusion Model
    HTSAT-tiny/PANN-14"]
    Q2 -->|"Music"| Music["Music Model
    HTSAT-base"]
    Q2 -->|"Speech"| Speech["Speech Model
    HTSAT-base"]
    Q2 -->|"Mixed Content"| Mixed["Music+Speech+AudioSet
    HTSAT-base"]
    
    Q4 -->|"General Audio"| Fusion["Fusion Model
    HTSAT-tiny/PANN-14"]
    Q4 -->|"Music/Speech/Mixed"| Warning["Note: Large models
    don't support fusion yet"]
```

### 1.1 Model Type Selection

| Model Type | Best For | Checkpoint | Performance Notes |
|------------|----------|------------|------------------|
| Non-fusion | Fixed-length audio (≤10 sec) | 630k-audioset-best.pt | More memory efficient |
| Fusion | Variable-length audio | 630k-audioset-fusion-best.pt | Better for longer audio |
| Music-specialized | Music classification/retrieval | music_audioset_epoch_15_esc_90.14.pt | 71% on GTZAN |
| Speech-specialized | Speech content | music_speech_epoch_15_esc_89.25.pt | Good for spoken content |
| General-purpose | Mixed content | music_speech_audioset_epoch_15_esc_89.98.pt | Best for diverse applications |

For specialized models like music or speech, use the HTSAT-base audio encoder:

```python
model = laion_clap.CLAP_Module(enable_fusion=False, amodel='HTSAT-base')
model.load_ckpt('checkpoint_path/checkpoint_name.pt')
```

Sources: [README.md:109-146](). [src/laion_clap/hook.py:21-34]()

### 1.2 Audio Encoder Selection

- **HTSAT-tiny**: Default encoder, good balance between performance and efficiency
- **HTSAT-base**: Larger model with better performance, especially for specialized tasks
- **PANN-14**: Alternative encoder with different characteristics

### 1.3 Text Encoder Selection

- **RoBERTa**: Default text encoder with best performance
- **BERT**: Alternative encoder with different characteristics

Sources: [src/laion_clap/hook.py:21-59]()

## 2. Data Preparation

Proper data preparation is essential for both training and inference with CLAP models.

```mermaid
flowchart TD
    Audio["Audio Input"] --> Resample["Resample to 48kHz"]
    Resample --> Quantize["Quantize Audio
    int16_to_float32(float32_to_int16(audio))"]
    Quantize --> CheckLength{"Length > max_len?"}
    
    CheckLength -->|"Yes"| Truncate["Truncate:
    - rand_trunc: Random crop
    - fusion: Create multi-scale representation"]
    CheckLength -->|"No"| Fill["Fill:
    - repeatpad: Repeat then pad
    - pad: Zero padding
    - repeat: Repeat to fill"]
    
    Truncate --> Features["Extract Audio Features"]
    Fill --> Features
    
    Text["Text Input"] --> TextPrep["Tokenize with
    RoBERTa/BERT
    max_length=77"]
```

### 2.1 Audio Data Preparation

- **Sample rate**: Always use 48kHz sample rate for all audio processing
- **Quantization**: Apply int16-to-float32 quantization for consistent input scaling
- **Length handling**:
  - For non-fusion models: Use random truncation for long audio, repeat-padding for short audio
  - For fusion models: Create multi-scale representations for variable-length audio

```python
# Recommended audio preprocessing
audio_data, _ = librosa.load('audio.wav', sr=48000)  # Always use 48kHz
audio_data = audio_data.reshape(1, -1)  # Make it (1,T) or (N,T)
audio_data = int16_to_float32(float32_to_int16(audio_data))  # Quantize
```

Sources: [README.md:53-60](), [src/laion_clap/training/data.py:93-108](), [src/laion_clap/training/data.py:402-506]()

### 2.2 Text Data Preparation

- Use appropriate tokenizer based on the text encoder (RoBERTa is default)
- Set max_length=77 for consistent text encoding
- For training, consider text augmentation strategies

Sources: [src/laion_clap/training/data.py:48-85](), [src/laion_clap/hook.py:65-73]()

### 2.3 Dataset Format for Training

- Use WebDataset format for efficient training
- Ensure proper tar structure with paired audio and text files
- Include proper metadata in JSON files

Sources: [README.md:168-171](), [src/laion_clap/training/data.py:629-787]()

## 3. Training Best Practices

Effective training requires careful configuration of hyperparameters and infrastructure.

```mermaid
flowchart LR
    Data["WebDataset Format"] --> Loader["Data Loader"]
    Loader --> Batch["Batch Processing"]
    Batch --> Model["CLAP Model"]
    Model --> Loss["Contrastive Loss"]
    Loss --> Backprop["Backward Pass"]
    Backprop --> Optimizer["Optimizer Step"]
    Optimizer --> Scheduler["LR Scheduler"]

    Config["Training Config:
    - batch_size
    - epochs
    - learning_rate
    - warmup_steps
    - optimizer
    - precision"] --> Batch
    Config --> Model
    Config --> Loss
    Config --> Optimizer
    Config --> Scheduler
```

### 3.1 Recommended Hyperparameters

Based on the example training script in [experiment_scripts/train-only-clotho.sh](), the following hyperparameters are recommended:

| Parameter | Recommended Value | Notes |
|-----------|------------------|-------|
| Batch size | 96-160 | Adjust based on GPU memory |
| Learning rate | 1e-4 | For general training |
| Weight decay | 0.0 | Can be tuned based on dataset size |
| Epochs | 30-45 | Monitor validation metrics |
| Workers | 6 | Adjust based on CPU cores |
| Precision | fp32 | Use amp for mixed precision |
| Optimizer | adam | Alternative: AdamW |
| Data filling | repeatpad | Best for general cases |
| Data truncating | rand_trunc | For non-fusion models |
| Warmup steps | 3200 | Adjust based on dataset size |

### 3.2 GPU and Memory Considerations

- For large models (HTSAT-base), reduce batch size to fit in memory
- Use mixed precision training (amp) to reduce memory usage
- For multi-GPU training, use appropriate distributed training settings

### 3.3 Training Stability Tips

- Use gradual warmup (warmup steps) to stabilize early training
- Monitor loss for any anomalies (NaN, sudden spikes)
- Save checkpoints at regular intervals and when top performance is reached
- Use learning rate scheduling for better convergence

Sources: [experiment_scripts/train-only-clotho.sh:1-28](), [src/laion_clap/training/train.py:47-264]()

## 4. Evaluation Best Practices

Proper evaluation is crucial for understanding model performance and selecting the best checkpoints.

```mermaid
flowchart TD
    Model["CLAP Model"] --> ZeroShot["Zero-Shot Classification"]
    Model --> Retrieval["Audio-Text Retrieval"]
    Model --> LinearProbe["Linear Probe"]
    
    ZeroShot --> ZSMetrics["Metrics:
    - Accuracy
    - R@k
    - mAP@10"]
    
    Retrieval --> RetMetrics["Metrics:
    - R@1, R@5, R@10
    - mAP@10
    - Mean/Median Rank"]
    
    LinearProbe --> LPMetrics["Metrics:
    - Classification Accuracy"]
```

### 4.1 Zero-Shot Classification

For zero-shot classification, follow these practices:

1. Format text prompts consistently (e.g., "This is a sound of [class]")
2. Extract text embeddings for all class prompts
3. Extract audio embeddings for test audio
4. Compute similarity and rank results
5. Evaluate using appropriate metrics (accuracy, R@k, mAP@10)

Example zero-shot classification workflow:

```python
# Text prompts for classes
all_texts = ["This is a sound of " + class_name for class_name in class_names]
text_embed = model.get_text_embedding(all_texts)

# Extract audio embeddings
audio_embed = model.get_audio_embedding_from_filelist(audio_files)

# Compute similarity and rankings
similarity = audio_embed @ text_embed.T
rankings = torch.argsort(similarity, descending=True)
```

Sources: [experiment_scripts/esc50_api.py:1-48](), [README.md:197-259]()

### 4.2 Retrieval Evaluation

For audio-text retrieval:

1. Evaluate both audio-to-text and text-to-audio retrieval
2. Compute standard retrieval metrics (R@1, R@5, R@10, mAP@10)
3. Consider the specific dataset characteristics (e.g., multiple captions per audio)

Sources: [src/laion_clap/training/train.py:504-574]()

### 4.3 Linear Probe Evaluation

Linear probe evaluation is useful for assessing representation quality:

1. Freeze the CLAP model
2. Train a linear classifier on extracted embeddings
3. Evaluate classification performance on a held-out test set

Sources: [README.md:148-152]()

## 5. Inference Best Practices

Efficient and effective inference requires proper model configuration and data handling.

```mermaid
flowchart TD
    Input["Input Data"] --> LoadModel["Load CLAP Model"]
    LoadModel --> Config["Configure Model:
    - enable_fusion = True/False
    - amodel = 'HTSAT-tiny/base'
    - device = 'cuda/cpu'"]
    
    Config --> DataType{"Data Type?"}
    DataType -->|"Audio Files"| FilePath["get_audio_embedding_from_filelist()"]
    DataType -->|"Audio Data"| RawData["get_audio_embedding_from_data()"]
    DataType -->|"Text"| TextData["get_text_embedding()"]
    
    FilePath --> Embeddings["Audio/Text Embeddings"]
    RawData --> Embeddings
    TextData --> Embeddings
    
    Embeddings --> Downstream["Downstream Tasks:
    - Classification
    - Retrieval
    - Similarity"]
```

### 5.1 Audio Embedding Extraction

For extracting audio embeddings, follow these guidelines:

1. Always use 48kHz sample rate for audio
2. Apply proper quantization for consistent results
3. Choose the appropriate embedding function:
   - `get_audio_embedding_from_filelist()` for files
   - `get_audio_embedding_from_data()` for loaded audio data
4. Set `use_tensor=True` if you need gradients (e.g., for gradient-based methods)

```python
# From files
audio_files = ['path/to/audio1.wav', 'path/to/audio2.wav']
audio_embed = model.get_audio_embedding_from_filelist(x=audio_files)

# From data
audio_data, _ = librosa.load('audio.wav', sr=48000)
audio_data = audio_data.reshape(1, -1)  # Make it (1,T)
audio_data = int16_to_float32(float32_to_int16(audio_data))
audio_embed = model.get_audio_embedding_from_data(x=audio_data)
```

Sources: [README.md:65-96](), [src/laion_clap/hook.py:121-192](), [src/laion_clap/unit_test.py:26-57]()

### 5.2 Text Embedding Extraction

For extracting text embeddings:

1. Use consistent text prompts for comparable results
2. For classification, use a standard template (e.g., "This is a sound of [class]")
3. Set `use_tensor=True` if you need gradients

```python
# Extract text embeddings
text_prompts = ["Description of audio 1", "Description of audio 2"]
text_embed = model.get_text_embedding(text_prompts)
```

Sources: [README.md:98-108](), [src/laion_clap/hook.py:194-218](), [src/laion_clap/unit_test.py:59-69]()

### 5.3 Optimizing for Inference

- Use appropriate device placement (GPU for faster inference)
- Batch inputs when processing multiple samples
- Consider model quantization for deployment

Sources: [README.md:37-108](), [src/laion_clap/hook.py:22-38]()

## 6. Integration with Downstream Applications

CLAP can be integrated into various downstream applications effectively.

### 6.1 Audio Classification

For audio classification tasks:

1. Extract audio embeddings from your audio samples
2. Extract text embeddings for class descriptions or prompts
3. Compute similarity between audio and text embeddings
4. Assign the class with highest similarity

Sources: [experiment_scripts/esc50_api.py:1-48](), [README.md:197-259]()

### 6.2 Audio-Text Retrieval

For retrieval applications:

1. Build an index of audio or text embeddings
2. Extract query embedding (audio or text)
3. Compute similarity with index
4. Retrieve top-k most similar items

Sources: [src/laion_clap/training/train.py:504-574]()

### 6.3 Transfer Learning

For transfer learning to new domains:

1. Load a pre-trained CLAP model
2. Freeze or partially freeze model parameters
3. Add task-specific layers
4. Fine-tune on domain-specific data

Sources: [README.md:177-196]()

## 7. Common Pitfalls and Solutions

| Pitfall | Solution |
|---------|----------|
| Incorrect sample rate | Always use 48kHz for all audio processing |
| Missing quantization | Apply int16_to_float32(float32_to_int16()) to all audio inputs |
| Wrong model type for task | Use fusion models for variable-length audio, non-fusion for fixed length |
| Poor zero-shot performance | Ensure consistent prompt templates, try different prompt variations |
| Out of memory errors | Reduce batch size, use mixed precision, use smaller model variant |
| Slow inference | Batch inputs, use GPU acceleration, consider model quantization |

Sources: [README.md:53-60](), [src/laion_clap/training/data.py:93-108](), [src/laion_clap/hook.py:22-38]()