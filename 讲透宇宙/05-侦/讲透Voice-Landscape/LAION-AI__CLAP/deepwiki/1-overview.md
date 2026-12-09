<!-- source: DeepWiki mcp.deepwiki.com · repo LAION-AI/CLAP · page 1 Overview · fetched 2026-12-09 -->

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

