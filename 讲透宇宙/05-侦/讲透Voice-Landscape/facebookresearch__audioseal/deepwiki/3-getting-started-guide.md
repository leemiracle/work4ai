<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/audioseal · page 3 Getting Started Guide · fetched 2026-12-09 -->

# Getting Started Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/Getting_started.ipynb](examples/Getting_started.ipynb)
- [examples/colab.ipynb](examples/colab.ipynb)

</details>



This guide provides a practical introduction to using AudioSeal for audio watermarking and detection. It covers installation, basic usage patterns, and essential concepts needed to embed and detect watermarks in audio files.

For information about the underlying architecture and model components, see [Core Architecture](#2). For advanced topics like training custom models, see [Advanced Topics](#4).

## Prerequisites and Installation

AudioSeal requires Python 3.8 or higher and PyTorch 1.13.0 or higher. The system is designed to work with 16kHz audio signals and uses pre-trained models hosted on HuggingFace Hub.

### Installation Methods

**From PyPI (Recommended):**
```bash
pip install audioseal
```

**From Source:**
```bash
git clone https://github.com/facebookresearch/audioseal
cd audioseal
pip install -e .
```

### Required Dependencies

The core dependencies include PyTorch, Omegaconf, Julius (audio processing), and NumPy. These are automatically installed with the package.

Sources: [README.md:40-60]()

## Core Concepts and Workflow

AudioSeal implements a two-component system for proactive audio watermarking. The workflow involves separate models for watermark generation and detection.

### System Architecture Overview

```mermaid
graph TB
    subgraph "Input Processing"
        AUDIO["`Audio Input
        16kHz waveform`"]
        BATCH["`Batch Formatting
        (batch, channels, samples)`"]
    end
    
    subgraph "AudioSeal API"
        API["`AudioSeal
        Main entry point`"]
        LOAD_GEN["`load_generator()
        Factory method`"]
        LOAD_DET["`load_detector()
        Factory method`"]
    end
    
    subgraph "Generator Pipeline"
        GEN_MODEL["`AudioSealWM
        Watermark generator`"]
        GET_WM["`get_watermark()
        Embed watermark`"]
        WM_SIGNAL["`Watermark Signal
        Same shape as input`"]
    end
    
    subgraph "Detector Pipeline" 
        DET_MODEL["`AudioSealDetector
        Watermark detector`"]
        DETECT_WM["`detect_watermark()
        High-level detection`"]
        FORWARD["`forward()
        Low-level detection`"]
    end
    
    subgraph "Output"
        WM_AUDIO["`Watermarked Audio
        Original + watermark`"]
        RESULT["`Detection Result
        Probability + message`"]
    end
    
    AUDIO --> BATCH
    BATCH --> API
    API --> LOAD_GEN
    API --> LOAD_DET
    
    LOAD_GEN --> GEN_MODEL
    GEN_MODEL --> GET_WM
    GET_WM --> WM_SIGNAL
    BATCH --> GET_WM
    WM_SIGNAL --> WM_AUDIO
    
    LOAD_DET --> DET_MODEL
    DET_MODEL --> DETECT_WM
    DET_MODEL --> FORWARD
    WM_AUDIO --> DETECT_WM
    DETECT_WM --> RESULT
```

Sources: [README.md:73-119](), [examples/colab.ipynb:242-266]()

### Model Loading and Configuration

```mermaid
graph LR
    subgraph "Model Cards"
        WM_CARD["`audioseal_wm_16bits.yaml
        Generator config`"]
        DET_CARD["`audioseal_detector_16bits.yaml
        Detector config`"]
    end
    
    subgraph "HuggingFace Hub"
        HF_REPO["`facebook/audioseal
        Pre-trained weights`"]
    end
    
    subgraph "Loaded Models"
        WM_INSTANCE["`AudioSealWM
        Generator instance`"]
        DET_INSTANCE["`AudioSealDetector
        Detector instance`"]
    end
    
    WM_CARD --> WM_INSTANCE
    DET_CARD --> DET_INSTANCE
    HF_REPO --> WM_INSTANCE
    HF_REPO --> DET_INSTANCE
```

Sources: [README.md:62-71]()

## Quick Start Example

The following example demonstrates the complete watermarking and detection workflow using AudioSeal's high-level API.

### Basic Watermarking

```python
from audioseal import AudioSeal

# Load the watermark generator
model = AudioSeal.load_generator("audioseal_wm_16bits")

# Prepare audio tensor (batch, channels, samples) at 16kHz
wav, sr = ..., 16000  # Your audio data here

# Generate watermark signal
watermark = model.get_watermark(wav, sr)

# Create watermarked audio
watermarked_audio = wav + watermark
```

### Basic Detection

```python
# Load the watermark detector  
detector = AudioSeal.load_detector("audioseal_detector_16bits")

# Detect watermarks (high-level API)
result, message = detector.detect_watermark(watermarked_audio, sr)

print(f"Watermark probability: {result}")  # Float between 0-1
print(f"Decoded message: {message}")       # 16-bit binary tensor
```

Sources: [README.md:77-119](), [examples/colab.ipynb:246-266]()

## Working with Audio Data

AudioSeal expects specific audio data formats and handles common preprocessing requirements.

### Audio Format Requirements

| Parameter | Requirement | Notes |
|-----------|-------------|-------|
| Sample Rate | 16,000 Hz | Models are trained for 16kHz audio |
| Tensor Shape | `(batch, channels, samples)` | Batch dimension required |
| Data Type | `torch.float32` | Normalized waveform values |
| Channels | 1 (mono) | Multi-channel support varies by model |

### Tensor Preparation

```python
import torch

# Single audio file - add batch dimension
audio = audio.unsqueeze(0).unsqueeze(0)  # Shape: (1, 1, samples)

# Multiple audio files
batch_audio = torch.stack([audio1, audio2, audio3])  # Shape: (3, 1, samples)
```

### Common Data Issues

**Batch Dimension Error:** The error `ValueError: not enough values to unpack (expected 3, got 2)` indicates missing batch dimension. Always ensure your audio tensor has shape `(batch, channels, samples)`.

**Sample Rate Mismatch:** Audio must be resampled to 16kHz before processing. Use `torchaudio.transforms.Resample` or similar tools.

Sources: [README.md:87-89](), [README.md:132-133](), [examples/colab.ipynb:254-255]()

## Understanding Model Outputs

AudioSeal provides both high-level and low-level interfaces for detection, each returning different output formats.

### High-Level Detection API

The `detect_watermark()` method returns a tuple `(probability, message)`:

```python
result, message = detector.detect_watermark(audio, sample_rate=16000, message_threshold=0.5)
```

| Output | Type | Description |
|--------|------|-------------|
| `result` | `float` | Overall watermark probability (0.0 to 1.0) |
| `message` | `torch.Tensor` | Decoded 16-bit message as binary values |

### Low-Level Detection API

The `forward()` method provides frame-by-frame analysis:

```python
pred_prob, message_prob = detector(audio, sample_rate=16000)
```

| Output | Shape | Description |
|--------|-------|-------------|
| `pred_prob` | `(batch, 2, frames)` | Per-frame probabilities: `[:, 0, :]` negative, `[:, 1, :]` positive |
| `message_prob` | `(batch, 16)` | Probability for each message bit to be 1 |

### Message Handling

AudioSeal supports optional 16-bit secret messages embedded in watermarks:

```python
# Generate with secret message
secret_message = torch.randint(0, 2, (batch_size, 16), dtype=torch.int32)
watermark = model.get_watermark(audio, sample_rate=16000, message=secret_message)

# Detection with message threshold
result, decoded_message = detector.detect_watermark(
    watermarked_audio, 
    sample_rate=16000, 
    message_threshold=0.5
)
```

The `message_threshold` parameter (default 0.5) converts probabilistic message bits to binary format.

Sources: [README.md:102-118](), [examples/colab.ipynb:305-309](), [examples/colab.ipynb:348-353]()

## Advanced Usage Patterns

### Watermark Strength Control

The generator supports adjustable watermark strength through the `alpha` parameter:

```python
# Direct model call with strength control
watermarked_audio = model(audio, sample_rate=16000, alpha=1.0)
```

Higher `alpha` values increase watermark strength but may affect audio quality.

### Batch Processing

Both models support efficient batch processing:

```python
# Process multiple audio files simultaneously
batch_audio = torch.stack([audio1, audio2, audio3])  # Shape: (3, 1, samples)
batch_watermarks = model.get_watermark(batch_audio, sample_rate=16000)
```

### Frame-Level Analysis

For detailed temporal analysis, use the low-level detector API:

```python
pred_prob, message_prob = detector(watermarked_audio, sample_rate=16000)

# Check watermark presence per frame
watermarked_frames = pred_prob[:, 1, :] > 0.5
print(f"Watermarked frame ratio: {watermarked_frames.float().mean()}")
```

Sources: [examples/colab.ipynb:260-265](), [examples/colab.ipynb:348-374]()

## Next Steps

After completing this guide, explore these areas for deeper AudioSeal usage:

- **Basic Usage Examples** ([#3.1](#3.1)): Detailed code examples and common usage patterns
- **API Reference** ([#3.2](#3.2)): Complete documentation of all public methods and classes  
- **Robustness Testing** ([#4.2](#4.2)): Evaluate watermark robustness against audio attacks
- **Training New Models** ([#4.1](#4.1)): Create custom watermarking models for specific use cases

For troubleshooting common issues, refer to the troubleshooting section in the main README.

Sources: [README.md:121-141]()

---

