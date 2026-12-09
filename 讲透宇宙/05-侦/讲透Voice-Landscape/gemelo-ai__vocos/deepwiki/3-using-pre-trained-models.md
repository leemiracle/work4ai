<!-- source: DeepWiki mcp.deepwiki.com · repo gemelo-ai/vocos · page 3 Using Pre-trained Models · fetched 2026-12-09 -->

# Using Pre-trained Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [notebooks/Bark+Vocos.ipynb](notebooks/Bark+Vocos.ipynb)
- [vocos/pretrained.py](vocos/pretrained.py)

</details>



This page provides a comprehensive guide for loading and utilizing pre-trained Vocos models for high-quality audio synthesis. Vocos offers streamlined inference capabilities for converting acoustic features (such as mel-spectrograms or EnCodec tokens) to waveforms using pre-trained neural vocoder models.

For information about training your own models, see [Training Pipeline](#4).

## Overview of Pre-trained Models

Vocos provides official pre-trained models that are hosted on Hugging Face Hub:

| Model Name | Dataset | Training Iterations | Parameters | Purpose |
|------------|---------|---------------------|------------|---------|
| [charactr/vocos-mel-24khz](https://huggingface.co/charactr/vocos-mel-24khz) | LibriTTS | 1M | 13.5M | Mel-spectrogram to audio conversion |
| [charactr/vocos-encodec-24khz](https://huggingface.co/charactr/vocos-encodec-24khz) | DNS Challenge | 2M | 7.9M | EnCodec tokens to audio conversion |

These models are designed for 24 kHz audio synthesis with different input feature types.

Sources: [README.md:83-88]()

## Installation

Before using pre-trained models, you need to install Vocos:

```bash
# For inference only
pip install vocos

# For training and inference
pip install vocos[train]
```

Sources: [README.md:11-23]()

## Loading Pre-trained Models

The `Vocos` class provides the `from_pretrained` method that downloads and initializes models from Hugging Face Hub.

```python
from vocos import Vocos
import torch

# Load a pre-trained model
vocos = Vocos.from_pretrained("charactr/vocos-mel-24khz")

# If using GPU
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
vocos = vocos.to(device)
```

Behind the scenes, `from_pretrained` downloads the model configuration and weights, then constructs the appropriate feature extractor, backbone, and head components based on the downloaded configuration.

### Pre-trained Model Loading Process

```mermaid
flowchart TB
    subgraph "Vocos.from_pretrained()"
        Start["from_pretrained() Call"] --> DownloadConfig["Download config.yaml"]
        DownloadConfig --> DownloadModel["Download pytorch_model.bin"]
        DownloadModel --> CreateModel["Create model from config"]
        CreateModel --> LoadWeights["Load weights into model"]
        LoadWeights --> SetEval["Set model to eval mode"]
        SetEval --> ReturnModel["Return Vocos instance"]
    end
    
    ReturnModel --> Ready["Ready for inference"]
```

Sources: [vocos/pretrained.py:62-79]()

## Using Mel-Spectrogram Models

For converting mel-spectrograms to audio waveforms:

### Basic Inference

```python
import torch
from vocos import Vocos

# Load the mel-spectrogram model
vocos = Vocos.from_pretrained("charactr/vocos-mel-24khz")

# Create a random mel-spectrogram (replace with your actual mel-spectrogram)
# Shape: [batch_size, channels, time_steps]
mel = torch.randn(1, 100, 256)  # B, C, T

# Convert to audio
audio = vocos.decode(mel)
```

### Copy-Synthesis from Audio File

Copy-synthesis involves extracting features from existing audio and reconstructing it:

```python
import torchaudio

# Load audio file
y, sr = torchaudio.load("your_audio_file.wav")
if y.size(0) > 1:  # mix to mono if stereo
    y = y.mean(dim=0, keepdim=True)

# Resample to 24kHz (required for the pre-trained models)
y = torchaudio.functional.resample(y, orig_freq=sr, new_freq=24000)

# Copy-synthesis (extract features and reconstruct)
y_hat = vocos(y)
```

### Mel-Spectrogram Workflow

```mermaid
flowchart LR
    subgraph "Mel to Audio Workflow"
        MelInput["Mel-spectrogram<br>Input"] --> VocosModel["Vocos.from_pretrained<br>'charactr/vocos-mel-24khz'"]
        VocosModel --> DecodeMel["vocos.decode()"]
        DecodeMel --> AudioOutput["Audio Waveform"]
    end
    
    subgraph "Copy Synthesis"
        AudioInput["Original Audio"] --> Extract["Feature Extraction<br>vocos()"]
        Extract --> AudioOutput
    end
```

Sources: [README.md:27-50](), [vocos/pretrained.py:99-114]()

## Using EnCodec Models

The EnCodec-based models are designed to convert discrete audio tokens (as used in models like EnCodec, SoundStream, or Bark) to high-quality audio.

### Basic Inference

```python
from vocos import Vocos
import torch

# Load the EnCodec model
vocos = Vocos.from_pretrained("charactr/vocos-encodec-24khz")

# Create random audio tokens (replace with your actual tokens)
# Shape: [num_codebooks, time_steps] or [num_codebooks, batch_size, time_steps]
audio_tokens = torch.randint(low=0, high=1024, size=(8, 200))

# Convert tokens to features
features = vocos.codes_to_features(audio_tokens)

# Specify bandwidth (0: 1.5kbps, 1: 3.0kbps, 2: 6.0kbps, 3: 12.0kbps)
bandwidth_id = torch.tensor([2])  # 6 kbps

# Convert to audio
audio = vocos.decode(features, bandwidth_id=bandwidth_id)
```

### Copy-Synthesis with EnCodec

```python
import torchaudio

# Load audio file
y, sr = torchaudio.load("your_audio_file.wav")
if y.size(0) > 1:  # mix to mono if stereo
    y = y.mean(dim=0, keepdim=True)

# Resample to 24kHz
y = torchaudio.functional.resample(y, orig_freq=sr, new_freq=24000)

# Copy-synthesis with bandwidth control
bandwidth_id = torch.tensor([2])  # 6 kbps
y_hat = vocos(y, bandwidth_id=bandwidth_id)
```

### EnCodec Workflow

```mermaid
flowchart LR
    subgraph "EnCodec Tokens to Audio Workflow"
        TokensInput["EnCodec<br>Tokens"] --> CodesToFeatures["vocos.codes_to_features()"]
        CodesToFeatures --> Features["Feature<br>Embeddings"]
        Features --> DecodeFeatures["vocos.decode()"]
        BandwidthID["bandwidth_id<br>Parameter"] --> DecodeFeatures
        DecodeFeatures --> AudioOutput["Audio Waveform"]
    end
    
    subgraph "Bandwidth Options"
        BW0["0: 1.5 kbps"] -.-> BandwidthID
        BW1["1: 3.0 kbps"] -.-> BandwidthID
        BW2["2: 6.0 kbps"] -.-> BandwidthID
        BW3["3: 12.0 kbps"] -.-> BandwidthID
    end
```

Sources: [README.md:52-77](), [vocos/pretrained.py:117-143]()

## Integration with Bark Text-to-Audio Model

Vocos can be integrated with the Bark text-to-audio model to improve the quality of generated audio. This allows you to:

1. Generate EnCodec tokens from text using Bark
2. Decode these tokens using Vocos instead of the default EnCodec decoder

### Integration Workflow

```mermaid
sequenceDiagram
    participant Text as "Text Prompt"
    participant Bark as "Bark Model"
    participant EnCodec as "EnCodec Decoder"
    participant Vocos as "Vocos Decoder"
    participant Audio as "Audio Output"
    
    Text->>Bark: text_to_semantic()
    Bark->>Bark: semantic_to_audio_tokens()
    
    Bark-->>EnCodec: audio_tokens
    EnCodec->>Audio: codec_decode()
    
    Bark-->>Vocos: audio_tokens
    Vocos->>Vocos: codes_to_features()
    Vocos->>Vocos: decode(features, bandwidth_id)
    Vocos->>Audio: Higher quality output
```

### Bark Integration Example

To integrate Bark with Vocos:

1. Install both libraries
   ```python
   !pip install git+https://github.com/suno-ai/bark.git
   !pip install vocos
   ```

2. Load both models
   ```python
   from bark import preload_models
   from vocos import Vocos
   import torch
   
   # Load Bark
   preload_models()
   
   # Load Vocos
   device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
   vocos = Vocos.from_pretrained("charactr/vocos-encodec-24khz").to(device)
   ```

3. Generate tokens with Bark and decode with Vocos
   ```python
   # Generate tokens with Bark
   from bark import text_to_semantic
   
   text_prompt = "Your text here"
   semantic_tokens = text_to_semantic(text_prompt, history_prompt=None)
   audio_tokens = semantic_to_audio_tokens(semantic_tokens, history_prompt=None)
   
   # Convert to torch tensor and move to device
   audio_tokens_torch = torch.from_numpy(audio_tokens).to(device)
   
   # Decode with Vocos
   features = vocos.codes_to_features(audio_tokens_torch)
   vocos_output = vocos.decode(features, bandwidth_id=torch.tensor([2], device=device))
   ```

4. Compare with EnCodec output
   ```python
   from bark.generation import codec_decode
   
   # Decode with EnCodec
   encodec_output = codec_decode(audio_tokens)
   ```

For a complete example, refer to the Bark+Vocos notebook in the repository.

Sources: [notebooks/Bark+Vocos.ipynb:20-256]()

## Technical Details of Inference Flow

The following diagram shows the internal architecture of Vocos during inference, illustrating how data flows through the model components:

```mermaid
flowchart TB
    subgraph "Vocos Architecture"
        Input["Input Features<br>(Mel or EnCodec)"] --> FeatureExtract["Feature Extractor<br>(MelSpectrogramFeatures or EncodecFeatures)"]
        FeatureExtract --> Backbone["Backbone Network<br>(VocosBackbone or VocosResNetBackbone)"]
        Backbone --> Head["Fourier Head<br>(ISTFTHead, IMDCTHead, etc.)"]
        Head --> Audio["Audio Waveform"]
    end
    
    subgraph "Key Methods"
        Forward["forward()<br>Copy-synthesis"] --> FeatureExtract
        Decode["decode()<br>Direct feature to audio"] --> Backbone
        CodesToFeatures["codes_to_features()<br>EnCodec tokens to features"] --> Input
    end
    
    subgraph "Conditional Parameters"
        BandwidthID["bandwidth_id<br>(For EnCodec models)"] --> Backbone
    end
```

### Key Components and Methods

1. **Feature Extractors**: Process input features (mel-spectrograms or EnCodec tokens)
2. **Backbone**: Neural network that transforms features into spectral coefficients
3. **Fourier Heads**: Convert spectral coefficients to audio waveforms using inverse Fourier transforms
4. **Key Methods**:
   - `forward()`: Performs copy-synthesis from audio input
   - `decode()`: Converts features directly to audio
   - `codes_to_features()`: Converts EnCodec tokens to feature embeddings

Sources: [vocos/pretrained.py:33-143]()

## Best Practices

1. **Input Format**:
   - Ensure audio input is mono and resampled to 24kHz
   - For mel-spectrograms, use the shape [batch_size, channels, time_steps]
   - For EnCodec tokens, use shape [num_codebooks, time_steps] or [num_codebooks, batch_size, time_steps]

2. **Bandwidth Selection**:
   - For EnCodec models, select the appropriate bandwidth_id:
     - 0: 1.5 kbps (lowest quality)
     - 1: 3.0 kbps
     - 2: 6.0 kbps (recommended for most use cases)
     - 3: 12.0 kbps (highest quality)

3. **Device Management**:
   - Move the model and inputs to the same device (CPU or GPU)
   - For GPU acceleration: `vocos = vocos.to("cuda")`

4. **Batch Processing**:
   - Models support batch processing for efficiency
   - Process multiple inputs simultaneously by using batched tensors

Sources: [README.md:27-77](), [notebooks/Bark+Vocos.ipynb:102-234]()

---

