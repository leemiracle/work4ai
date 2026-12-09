<!-- source: DeepWiki mcp.deepwiki.com · repo gemelo-ai/vocos · page 6 API Reference · fetched 2026-12-09 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [notebooks/Bark+Vocos.ipynb](notebooks/Bark+Vocos.ipynb)
- [vocos/__init__.py](vocos/__init__.py)
- [vocos/pretrained.py](vocos/pretrained.py)

</details>



This document provides a comprehensive reference for the Vocos API, focusing on the core classes and methods that enable audio waveform generation from acoustic features. For conceptual information about how Vocos works internally, see the [Core Architecture](#2) page.

## Overview of Vocos API

```mermaid
classDiagram
    class "Vocos" {
        +feature_extractor: FeatureExtractor
        +backbone: Backbone
        +head: FourierHead
        +__init__(feature_extractor, backbone, head)
        +from_pretrained(repo_id, revision) Vocos
        +from_hparams(config_path) Vocos
        +forward(audio_input, **kwargs) Tensor
        +decode(features_input, **kwargs) Tensor
        +codes_to_features(codes) Tensor
    }
    
    class "FeatureExtractor" {
        <<abstract>>
        +forward(audio_input, **kwargs) Tensor
    }
    
    class "Backbone" {
        <<abstract>>
        +forward(features, **kwargs) Tensor
    }
    
    class "FourierHead" {
        <<abstract>>
        +forward(backbone_output) Tensor
    }
    
    class "MelSpectrogramFeatures" {
        +forward(audio_input) Tensor
    }
    
    class "EncodecFeatures" {
        +encodec: EncodecModel
        +codebook_weights: Tensor
        +forward(audio_input, bandwidth_id) Tensor
    }
    
    "Vocos" o-- "FeatureExtractor"
    "Vocos" o-- "Backbone"
    "Vocos" o-- "FourierHead"
    
    "FeatureExtractor" <|-- "MelSpectrogramFeatures"
    "FeatureExtractor" <|-- "EncodecFeatures"
```

Sources: [vocos/pretrained.py:33-143]()

## Main Vocos Class

### `Vocos`

The primary entry point for using Vocos. This class wraps three key components (feature extractor, backbone, and head) into a unified interface for audio synthesis.

```mermaid
graph TD
    subgraph "Vocos API Flow"
        Input["Input"] -->|"1. Extract Features"| Features["Features"]
        Features -->|"2. Process with Backbone"| ProcessedFeatures["Processed Features"]
        ProcessedFeatures -->|"3. Generate with Head"| Audio["Audio Output"]
    end
    
    subgraph "Input Types"
        AudioWaveform["Audio Waveform"] -->|"vocos(y)"| Input
        MelSpectrogram["Mel-Spectrogram"] -->|"vocos.decode(mel)"| Features
        EncodecTokens["EnCodec Tokens"] -->|"vocos.codes_to_features(codes)"| Features
    end
```

Sources: [vocos/pretrained.py:33-143]()

### Constructor

```python
def __init__(self, feature_extractor: FeatureExtractor, backbone: Backbone, head: FourierHead)
```

**Parameters:**
- `feature_extractor`: Instance of a `FeatureExtractor` subclass 
- `backbone`: Instance of a `Backbone` subclass
- `head`: Instance of a `FourierHead` subclass

Sources: [vocos/pretrained.py:41-45]()

### Class Methods

#### `from_pretrained`

```python
@classmethod
def from_pretrained(cls, repo_id: str, revision: Optional[str] = None) -> Vocos
```

Creates a new Vocos model instance from a pretrained model stored in the Hugging Face model hub.

**Parameters:**
- `repo_id`: The repository ID (e.g., "charactr/vocos-mel-24khz")
- `revision`: Optional revision to load from the repository

**Returns:**
- A new `Vocos` instance with loaded weights

**Example:**
```python
vocos = Vocos.from_pretrained("charactr/vocos-mel-24khz")
```

Sources: [vocos/pretrained.py:62-79](), [README.md:34-38]()

#### `from_hparams`

```python
@classmethod
def from_hparams(cls, config_path: str) -> Vocos
```

Creates a model instance from hyperparameters in a YAML configuration file.

**Parameters:**
- `config_path`: Path to a YAML configuration file

**Returns:**
- A new `Vocos` instance configured per specifications

Sources: [vocos/pretrained.py:49-60]()

### Instance Methods

#### `forward`

```python
@torch.inference_mode()
def forward(self, audio_input: torch.Tensor, **kwargs: Any) -> torch.Tensor
```

Runs copy-synthesis from audio waveform. Extracts features from the input, then reconstructs the audio.

**Parameters:**
- `audio_input`: Tensor of shape (B, T), where B is batch size and T is waveform length
- `**kwargs`: Additional arguments passed to components (e.g., `bandwidth_id`)

**Returns:**
- Audio output tensor of shape (B, T)

**Example:**
```python
# Copy-synthesis with mel-spectrogram vocoder
y_hat = vocos(y)

# With EnCodec vocoder
bandwidth_id = torch.tensor([2])  # 6 kbps
y_hat = vocos(y, bandwidth_id=bandwidth_id)
```

Sources: [vocos/pretrained.py:81-97](), [README.md:43-49](), [README.md:70-76]()

#### `decode`

```python
@torch.inference_mode()
def decode(self, features_input: torch.Tensor, **kwargs: Any) -> torch.Tensor
```

Decodes audio waveform from pre-calculated features.

**Parameters:**
- `features_input`: Tensor of shape (B, C, L), where B is batch size, C is feature dimension, L is sequence length
- `**kwargs`: Additional arguments (e.g., `bandwidth_id` for EnCodec-based models)

**Returns:**
- Audio output tensor of shape (B, T)

**Example:**
```python
# For mel-spectrogram
mel = torch.randn(1, 100, 256)  # B, C, T
audio = vocos.decode(mel)

# For EnCodec
audio = vocos.decode(features, bandwidth_id=torch.tensor([2]))
```

Sources: [vocos/pretrained.py:99-114](), [README.md:36-38](), [README.md:63-64]()

#### `codes_to_features`

```python
@torch.inference_mode()
def codes_to_features(self, codes: torch.Tensor) -> torch.Tensor
```

Transforms EnCodec tokens into feature embeddings using the feature extractor's codebook weights.

**Parameters:**
- `codes`: Tensor of shape (K, L) or (K, B, L), where K is number of codebooks, B is batch size, L is sequence length

**Returns:**
- Features tensor of shape (B, C, L)

**Example:**
```python
audio_tokens = torch.randint(low=0, high=1024, size=(8, 200))  # 8 codebooks, 200 frames
features = vocos.codes_to_features(audio_tokens)
```

Sources: [vocos/pretrained.py:116-143](), [README.md:60-62](), [notebooks/Bark+Vocos.ipynb:229-231]()

## Usage Examples

### Mel-Spectrogram to Audio

```python
import torch
from vocos import Vocos

vocos = Vocos.from_pretrained("charactr/vocos-mel-24khz")

mel = torch.randn(1, 100, 256)  # B, C, T
audio = vocos.decode(mel)
```

Sources: [README.md:29-38]()

### EnCodec Tokens to Audio

```python
vocos = Vocos.from_pretrained("charactr/vocos-encodec-24khz")

audio_tokens = torch.randint(low=0, high=1024, size=(8, 200))  # 8 codebooks, 200 frames
features = vocos.codes_to_features(audio_tokens)
bandwidth_id = torch.tensor([2])  # 6 kbps

audio = vocos.decode(features, bandwidth_id=bandwidth_id)
```

Sources: [README.md:54-64]()

### Copy-Synthesis from Audio File

```python
import torchaudio

y, sr = torchaudio.load(YOUR_AUDIO_FILE)
if y.size(0) > 1:  # mix to mono
    y = y.mean(dim=0, keepdim=True)
y = torchaudio.functional.resample(y, orig_freq=sr, new_freq=24000)

# Using the forward method (copy-synthesis)
y_hat = vocos(y)  # for mel-spectrogram model
# or
y_hat = vocos(y, bandwidth_id=bandwidth_id)  # for EnCodec model
```

Sources: [README.md:42-49](), [README.md:69-76]()

### Integration with Bark Text-to-Audio Model

```mermaid
graph TB
    subgraph "Bark Text-to-Audio"
        TextPrompt["Text Prompt"] -->|"text_to_semantic()"|SemanticTokens["Semantic Tokens"]
        SemanticTokens -->|"semantic_to_audio_tokens()"|AudioTokens["Audio Tokens (EnCodec)"]
    end
    
    subgraph "Audio Decoding"
        AudioTokens -->|"vocos.codes_to_features()"|Features["Feature Embeddings"]
        Features -->|"vocos.decode(features, bandwidth_id)"|VocosAudio["Vocos Audio"]
        
        AudioTokens -->|"codec_decode()"|EncodecAudio["EnCodec Audio"]
    end
```

Example code for Bark integration:

```python
from bark import text_to_semantic
import torch

# Load Vocos model
vocos = Vocos.from_pretrained("charactr/vocos-encodec-24khz").to(device)

# Generate tokens with Bark
text_prompt = "..."
semantic_tokens = text_to_semantic(text_prompt)
audio_tokens = semantic_to_audio_tokens(semantic_tokens)

# Convert to audio with Vocos
audio_tokens_torch = torch.from_numpy(audio_tokens).to(device)
features = vocos.codes_to_features(audio_tokens_torch)
bandwidth_id = torch.tensor([2], device=device)  # 6 kbps
vocos_output = vocos.decode(features, bandwidth_id=bandwidth_id)
```

Sources: [notebooks/Bark+Vocos.ipynb:134-159](), [notebooks/Bark+Vocos.ipynb:229-234]()

## Supported Models

| Model Name | Dataset | Training Iterations | Parameters |
|------------|---------|---------------------|------------|
| [charactr/vocos-mel-24khz](https://huggingface.co/charactr/vocos-mel-24khz) | LibriTTS | 1M | 13.5M |
| [charactr/vocos-encodec-24khz](https://huggingface.co/charactr/vocos-encodec-24khz) | DNS Challenge | 2M | 7.9M |

Sources: [README.md:84-88]()

## Module Import

The main `Vocos` class is accessible through:

```python
from vocos import Vocos
```

Sources: [vocos/__init__.py:1]()

## Installation

```bash
# For inference only
pip install vocos

# For training capabilities
pip install vocos[train]
```

Sources: [README.md:11-23]()

For information about the core architecture components (feature extractors, backbones, and heads), see the [Core Architecture](#2) page.

For details on training your own models, see the [Training Pipeline](#4) page.