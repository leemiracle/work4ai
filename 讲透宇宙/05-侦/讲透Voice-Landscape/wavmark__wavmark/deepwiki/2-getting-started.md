<!-- source: DeepWiki mcp.deepwiki.com · repo wavmark/wavmark · page 2 Getting Started · fetched 2026-12-09 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [src/wavmark/__init__.py](src/wavmark/__init__.py)

</details>



This document provides an introduction to WavMark, an AI-based audio watermarking system, and guides you through the initial setup and basic usage. It covers the core concepts, system requirements, and essential workflow needed to start embedding and extracting watermarks from audio files.

For detailed installation instructions and environment setup, see [Installation](#2.1). For step-by-step examples and tutorials, see [Quick Start Guide](#2.2). For comprehensive API documentation, see [API Reference](#3).

## System Overview

WavMark provides a high-level Python API for neural network-based audio watermarking. The system operates on 16kHz mono audio and can embed 16-bit payloads with high imperceptibility and robustness.

### Core API Functions

```mermaid
graph TD
    subgraph "Main API Functions"
        LOAD["load_model()"]
        ENCODE["encode_watermark()"]
        DECODE["decode_watermark()"]
    end
    
    subgraph "Core Components"
        MODEL["my_model.Model"]
        UTILS["wm_add_util"]
        DECODE_UTIL["wm_decode_util"]
        FILE_READER["file_reader"]
    end
    
    subgraph "External Dependencies"
        TORCH["torch"]
        HF_HUB["huggingface_hub"]
        LIBROSA["librosa"]
        SOUNDFILE["soundfile"]
    end
    
    LOAD --> MODEL
    LOAD --> HF_HUB
    ENCODE --> UTILS
    ENCODE --> MODEL
    DECODE --> DECODE_UTIL
    DECODE --> MODEL
    
    MODEL --> TORCH
    UTILS --> TORCH
    DECODE_UTIL --> TORCH
    FILE_READER --> LIBROSA
    FILE_READER --> SOUNDFILE
```

**Sources:** [src/wavmark/__init__.py:8-20](), [src/wavmark/__init__.py:23-34](), [src/wavmark/__init__.py:37-52](), [pyproject.toml:19-23]()

## Basic Workflow

The watermarking process follows a straightforward pattern: load a pre-trained model, encode watermarks into audio, and decode them for verification.

### WavMark Processing Pipeline

```mermaid
flowchart LR
    subgraph "Input"
        AUDIO["Audio File<br/>(16kHz mono)"]
        PAYLOAD["16-bit Payload"]
    end
    
    subgraph "Processing"
        LOAD_MODEL["load_model()"]
        PATTERN["fix_pattern[0:16]"]
        WATERMARK["32-bit Watermark<br/>pattern + payload"]
        ENCODE_WM["encode_watermark()"]
        DECODE_WM["decode_watermark()"]
    end
    
    subgraph "Output"
        WATERMARKED["Watermarked Audio"]
        EXTRACTED["Extracted Payload"]
        METRICS["SNR & BER Metrics"]
    end
    
    LOAD_MODEL --> ENCODE_WM
    LOAD_MODEL --> DECODE_WM
    AUDIO --> ENCODE_WM
    PAYLOAD --> PATTERN
    PATTERN --> WATERMARK
    WATERMARK --> ENCODE_WM
    ENCODE_WM --> WATERMARKED
    WATERMARKED --> DECODE_WM
    DECODE_WM --> EXTRACTED
    ENCODE_WM --> METRICS
    DECODE_WM --> METRICS
```

**Sources:** [README.md:23-48](), [src/wavmark/__init__.py:23-34](), [src/wavmark/__init__.py:37-52]()

## Prerequisites and Dependencies

WavMark requires Python 3.6 or higher and several key dependencies for neural network processing and audio handling:

| Component | Purpose | Package |
|-----------|---------|---------|
| Neural Network | Model execution | `torch`, `torchaudio` |
| Audio Processing | File I/O and manipulation | `librosa`, `soundfile`, `resampy` |
| Model Distribution | Pre-trained model download | `huggingface_hub` |
| User Interface | Progress bars | `tqdm` |

The system automatically downloads a pre-trained model from Hugging Face Hub on first use, specifically the checkpoint `step59000_snr39.99_pesq4.35_BERP_none0.30_mean1.81_std1.81.model.pkl` from repository `M4869/WavMark`.

**Sources:** [pyproject.toml:19-23](), [src/wavmark/__init__.py:9-12]()

## Core Concepts

### Watermark Structure

WavMark uses a 32-bit watermark structure where:
- **First 16 bits**: Fixed pattern for watermark detection (`fix_pattern[0:16]`)
- **Last 16 bits**: Custom payload data

This design provides a detection probability of 1/(2^16) = 0.000015 for false positives, as referenced in [README.md:58]().

### Audio Requirements

The system operates on:
- **Sample rate**: 16kHz
- **Channels**: Mono (single-channel)
- **Processing unit**: 1-second segments (16,000 samples)

Audio files in other formats can be converted using the `file_reader.read_as_single_channel()` utility function.

**Sources:** [README.md:32-36](), [src/wavmark/__init__.py:26-29](), [README.md:53-55]()

## Essential Usage Pattern

The basic workflow involves three main steps:

1. **Model Loading**: Use `load_model()` to initialize the neural network
2. **Encoding**: Use `encode_watermark()` to embed watermarks with SNR control
3. **Decoding**: Use `decode_watermark()` to extract payloads with batch processing

### Device Management

The system automatically detects and utilizes available compute devices:

```python
device = torch.device('cuda:0' if torch.cuda.is_available() else 'cpu')
model = wavmark.load_model().to(device)
```

Device context is automatically managed within the encoding and decoding functions via `next(model.parameters()).device`.

**Sources:** [README.md:24-25](), [src/wavmark/__init__.py:24](), [src/wavmark/__init__.py:38]()

## Quality Control

WavMark incorporates built-in quality assurance through:

- **SNR Control**: Configurable signal-to-noise ratio between 20-38 dB
- **BER Calculation**: Bit error rate measurement for accuracy assessment
- **Batch Processing**: Efficient decoding with configurable batch sizes

The system returns comprehensive metrics including SNR values and extraction confidence scores.

**Sources:** [src/wavmark/__init__.py:23](), [src/wavmark/__init__.py:33](), [README.md:5]()

## Next Steps

To begin using WavMark:

1. **Installation**: Follow the detailed setup instructions in [Installation](#2.1)
2. **Quick Start**: Work through practical examples in [Quick Start Guide](#2.2)
3. **API Reference**: Explore the complete function documentation in [API Reference](#3)
4. **Advanced Usage**: Learn about low-level model access and customization options

The system is designed for both research and production use, with high-level convenience functions and low-level PyTorch model access for advanced customization.

**Sources:** [README.md:62-67](), [README.md:68-92]()

---

