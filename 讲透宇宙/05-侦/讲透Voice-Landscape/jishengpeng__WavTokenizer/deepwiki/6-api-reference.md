<!-- source: DeepWiki mcp.deepwiki.com · repo jishengpeng/WavTokenizer · page 6 API Reference · fetched 2026-12-09 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [decoder/__init__.py](decoder/__init__.py)
- [decoder/__pycache__/__init__.cpython-310.pyc](decoder/__pycache__/__init__.cpython-310.pyc)
- [decoder/__pycache__/__init__.cpython-38.pyc](decoder/__pycache__/__init__.cpython-38.pyc)

</details>



This page provides comprehensive documentation for the WavTokenizer API, detailing all public classes, methods, and interfaces available for users. For system architecture overview, see [System Architecture](#2), and for usage examples, see [Usage Guide](#3).

## 1. WavTokenizer Class Overview

The `WavTokenizer` class is the primary interface for interacting with the WavTokenizer system, enabling audio encoding into discrete tokens and decoding tokens back to audio.

```mermaid
classDiagram
    class WavTokenizer {
        +from_pretrained0802(config_path, model_path) static
        +encode_infer(wav, bandwidth_id)
        +decode(features, bandwidth_id)
        +codes_to_features(audio_tokens)
    }
    
    class FeatureExtractor {
        +forward(audio)
    }
    
    class Backbone {
        +forward(features)
    }
    
    class Head {
        +forward(processed_features)
    }
    
    WavTokenizer --> FeatureExtractor : "uses"
    WavTokenizer --> Backbone : "uses"
    WavTokenizer --> Head : "uses"
```

Sources: [decoder/__init__.py](), [README.md:56-76]()

## 2. Core Methods

### 2.1 Loading a Model

```python
@staticmethod
def from_pretrained0802(config_path, model_path)
```

Loads a pretrained WavTokenizer model from disk.

**Parameters:**
- `config_path` (str): Path to the model configuration YAML file
- `model_path` (str): Path to the model checkpoint file (.ckpt)

**Returns:**
- An initialized `WavTokenizer` object

**Example:**
```python
wavtokenizer = WavTokenizer.from_pretrained0802(config_path, model_path)
```

Sources: [README.md:66]()

### 2.2 Encoding Audio

```python
def encode_infer(wav, bandwidth_id)
```

Encodes raw audio into features and discrete tokens.

**Parameters:**
- `wav` (torch.Tensor): Audio waveform tensor of shape `[1, T]` where T is the number of samples
- `bandwidth_id` (torch.Tensor): Tensor specifying the bandwidth configuration (usually `torch.tensor([0])`)

**Returns:**
- `features` (torch.Tensor): Encoded audio features
- `discrete_code` (torch.Tensor): Discrete tokens representing the audio

**Example:**
```python
features, discrete_code = wavtokenizer.encode_infer(wav, bandwidth_id=torch.tensor([0]))
```

Sources: [README.md:74]()

### 2.3 Decoding to Audio

```python
def decode(features, bandwidth_id)
```

Converts encoded features back to audio waveform.

**Parameters:**
- `features` (torch.Tensor): Encoded audio features from encoder or converted from tokens
- `bandwidth_id` (torch.Tensor): Tensor specifying the bandwidth configuration (usually `torch.tensor([0])`)

**Returns:**
- `audio_out` (torch.Tensor): Reconstructed audio waveform

**Example:**
```python
audio_out = wavtokenizer.decode(features, bandwidth_id=torch.tensor([0]))
```

Sources: [README.md:75]()

### 2.4 Converting Tokens to Features

```python
def codes_to_features(audio_tokens)
```

Converts discrete tokens back to features that can be decoded.

**Parameters:**
- `audio_tokens` (torch.Tensor): Discrete tokens of shape `[n_q, 1, t]` or `[n_q, t]` where:
  - `n_q` is the number of quantizers
  - `t` is the sequence length

**Returns:**
- `features` (torch.Tensor): Feature representation that can be passed to the `decode` method

**Example:**
```python
features = wavtokenizer.codes_to_features(audio_tokens)
```

Sources: [README.md:109]()

## 3. Data Formats and Requirements

### 3.1 Audio Input Format

- **Sample rate**: 24kHz (if different, use `convert_audio` helper function)
- **Channels**: Mono (single channel)
- **Type**: torch.Tensor with shape `[1, T]` where T is the number of samples
- **Device**: Same device as the model (CPU or CUDA)

### 3.2 Discrete Code Output Format

- **Shape**: `[n_q, t]` or `[n_q, 1, t]`
- **Type**: Integer tensor (torch.LongTensor)
- **Components**:
  - `n_q`: Number of quantizers
  - `t`: Sequence length (proportional to audio length)
  - For 40 tokens/s rate: t = audio_length_in_seconds * 40
  - For 75 tokens/s rate: t = audio_length_in_seconds * 75

### 3.3 Feature Format

Internal representation used between encoding and decoding stages.

```mermaid
flowchart LR
    A["Raw Audio"] -->|"encode_infer()"| B["Features"]
    A -->|"encode_infer()"| C["Discrete Codes"]
    C -->|"codes_to_features()"| B
    B -->|"decode()"| D["Reconstructed Audio"]
```

Sources: [README.md:52-112]()

## 4. Model Variants

WavTokenizer offers various model configurations optimized for different use cases:

| Model Name | Token Rate | Domain | Configuration Parameter |
|------------|------------|--------|-------------------------|
| WavTokenizer-small-600-24k-4096 | 40 tokens/s | Speech | `config_path` points to specific config |
| WavTokenizer-small-320-24k-4096 | 75 tokens/s | Speech | `config_path` points to specific config |
| WavTokenizer-medium-320-24k-4096 | 75 tokens/s | Speech, Audio, Music | `config_path` points to specific config |
| WavTokenizer-large-600-24k-4096 | 40 tokens/s | Speech, Audio, Music | `config_path` points to specific config |
| WavTokenizer-large-320-24k-4096 | 75 tokens/s | Speech, Audio, Music | `config_path` points to specific config |

Sources: [README.md:114-123]()

## 5. Complete API Usage Flow

The following diagram illustrates the complete API usage flow for the three main use cases of WavTokenizer:

```mermaid
flowchart TD
    subgraph "Model Loading"
        A1["config_path"] --> A2["from_pretrained0802()"]
        A3["model_path"] --> A2
        A2 --> A4["wavtokenizer instance"]
    end
    
    subgraph "Use Case 1: Audio Reconstruction"
        B1["Raw Audio"] --> B2["encode_infer()"]
        B2 --> B3["features"]
        B3 --> B4["decode()"]
        B4 --> B5["Reconstructed Audio"]
    end
    
    subgraph "Use Case 2: Generate Discrete Codes"
        C1["Raw Audio"] --> C2["encode_infer()"]
        C2 --> C3["discrete_code"]
    end
    
    subgraph "Use Case 3: Reconstruct from Codes"
        D1["audio_tokens"] --> D2["codes_to_features()"]
        D2 --> D3["features"]
        D3 --> D4["decode()"]
        D4 --> D5["Reconstructed Audio"]
    end
    
    A4 --> B2
    A4 --> C2
    A4 --> D2
    A4 --> D4
```

Sources: [README.md:48-112]()

## 6. Utility Functions

### 6.1 Audio Conversion

```python
from encoder.utils import convert_audio

wav = convert_audio(wav, original_sr, target_sr=24000, target_channels=1)
```

**Parameters:**
- `wav` (torch.Tensor): Input audio
- `original_sr` (int): Original sample rate
- `target_sr` (int): Target sample rate (default: 24000)
- `target_channels` (int): Target number of channels (default: 1)

**Returns:**
- `wav` (torch.Tensor): Converted audio tensor

Sources: [README.md:71]()

## 7. Error Handling

Common errors and their solutions:

| Error | Possible Cause | Solution |
|-------|----------------|----------|
| Shape mismatch | Incorrect audio format | Ensure audio is mono, 24kHz, and correct tensor shape |
| Device mismatch | Model and data on different devices | Move both to same device (CPU or GPU) |
| Bandwidth ID error | Incorrect bandwidth_id value | Use torch.tensor([0]) as default |
| Out of memory | Audio too long | Process in smaller segments |

## 8. Bandwidth ID

The `bandwidth_id` parameter configures the quality level during encoding and decoding. Default is `torch.tensor([0])` for highest quality.

```python
bandwidth_id = torch.tensor([0])  # Default/highest quality
```

Sources: [README.md:72]()

## 9. Multi-Domain Support

The WavTokenizer API is designed to work across multiple audio domains:

```mermaid
flowchart LR
    A["WavTokenizer API"] --> B["Speech Domain"]
    A --> C["Music Domain"]
    A --> D["General Audio Domain"]
    
    subgraph "Model Selection"
        E["Small Models"] --> B
        F["Medium Models"] --> B & C & D
        G["Large Models"] --> B & C & D
    end
```

Sources: [README.md:114-123]()