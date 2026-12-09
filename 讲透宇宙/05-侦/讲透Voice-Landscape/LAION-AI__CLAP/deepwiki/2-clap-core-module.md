<!-- source: DeepWiki mcp.deepwiki.com · repo LAION-AI/CLAP · page 2 CLAP Core Module · fetched 2026-12-09 -->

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

