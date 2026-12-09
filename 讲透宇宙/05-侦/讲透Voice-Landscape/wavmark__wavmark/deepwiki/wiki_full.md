# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/wavmark/__init__.py](src/wavmark/__init__.py)

</details>



## Purpose and Scope

This document provides a high-level introduction to WavMark, an AI-based audio watermarking system implemented in Python. It covers the system's core purpose, key features, architectural components, and main API functions. For installation instructions, see [Installation](#2.1). For detailed API documentation, see [API Reference](#3). For in-depth architecture details, see [Core Architecture](#4).

## What is WavMark

WavMark is a neural network-based audio watermarking system that embeds invisible watermarks into audio signals using deep learning techniques. The system can encode 16-bit custom payloads into audio while maintaining high perceptual quality and robustness against common audio processing attacks.

The system uses an invertible neural network architecture that processes audio in the frequency domain via Short-Time Fourier Transform (STFT). Each watermark consists of 32 bits total: a 16-bit fixed pattern for detection and a 16-bit user-defined payload.

**Sources:** [README.md:1-58](), [src/wavmark/__init__.py:23-34]()

## Key Features and Capabilities

| Feature | Specification | Description |
|---------|--------------|-------------|
| **Robustness** | 29x traditional methods | Resistant to 10 attack types including Gaussian noise, MP3 compression, low-pass filtering, speed variation |
| **Imperceptibility** | >38dB SNR, 4.3 PESQ | Watermarks are inaudible to humans |
| **Capacity** | 16 bits per second | Custom payload embedded with 16-bit fixed pattern |
| **Detection Accuracy** | 1/(2^16) false positive rate | Pattern-based detection with 0.000015 probability of false detection |
| **Platform** | PyTorch-based | Full Python implementation for easy extension |

**Sources:** [README.md:4-6](), [README.md:53-58]()

## System Architecture Overview

The following diagram shows the high-level architecture mapping system components to their corresponding code entities:

```mermaid
graph TB
    subgraph "Public API Layer"
        load_model["load_model()"]
        encode_watermark["encode_watermark()"]  
        decode_watermark["decode_watermark()"]
    end
    
    subgraph "Core Model Layer"
        my_model_Model["my_model.Model"]
        hf_hub_download["hf_hub_download()"]
        checkpoint["Model Checkpoint"]
    end
    
    subgraph "Processing Utilities"
        wm_add_util["wm_add_util"]
        wm_decode_util["wm_decode_util"] 
        file_reader["file_reader"]
        metric_util["metric_util"]
    end
    
    subgraph "Neural Network Core"
        STFT_ISTFT["STFT/ISTFT Pipeline"]
        Hinet["Hinet Invertible Network"]
        fix_pattern["fix_pattern[0:16]"]
    end
    
    load_model --> hf_hub_download
    load_model --> my_model_Model
    hf_hub_download --> checkpoint
    checkpoint --> my_model_Model
    
    encode_watermark --> wm_add_util
    encode_watermark --> fix_pattern
    encode_watermark --> metric_util
    wm_add_util --> my_model_Model
    
    decode_watermark --> wm_decode_util
    decode_watermark --> fix_pattern
    wm_decode_util --> my_model_Model
    
    my_model_Model --> STFT_ISTFT
    my_model_Model --> Hinet
```

**Sources:** [src/wavmark/__init__.py:1-53](), [README.md:52-58]()

## Main API Functions

WavMark provides three primary functions that constitute the complete workflow:

```mermaid
flowchart LR
    subgraph "Audio Input"
        audio_file["Audio File (16kHz mono)"]
        payload_bits["16-bit Payload"]
    end
    
    subgraph "WavMark API"
        load_model_func["load_model(path='default')"]
        encode_func["encode_watermark(model, signal, payload)"]
        decode_func["decode_watermark(model, signal)"]
    end
    
    subgraph "Internal Processing"
        fix_pattern_concat["fix_pattern + payload = 32-bit watermark"]
        add_watermark["wm_add_util.add_watermark()"]
        extract_watermark["wm_decode_util.extract_watermark_v3_batch()"]
    end
    
    subgraph "Output"
        watermarked_audio["Watermarked Audio + SNR Info"]
        extracted_payload["Extracted 16-bit Payload"]
    end
    
    load_model_func --> encode_func
    load_model_func --> decode_func
    
    audio_file --> encode_func
    payload_bits --> encode_func
    encode_func --> fix_pattern_concat
    fix_pattern_concat --> add_watermark
    add_watermark --> watermarked_audio
    
    watermarked_audio --> decode_func
    decode_func --> extract_watermark
    extract_watermark --> extracted_payload
```

**Sources:** [src/wavmark/__init__.py:8-52](), [README.md:14-48]()

## Core Components Overview

WavMark consists of several key modules organized in a layered architecture:

### Model Layer
- `my_model.Model`: Main neural network class implementing STFT/ISTFT pipeline with invertible network
- `hf_hub_download()`: Automatic model downloading from Hugging Face Hub
- Default model: `step59000_snr39.99_pesq4.35_BERP_none0.30_mean1.81_std1.81.model.pkl`

### Utility Layer  
- `wm_add_util`: Watermark embedding logic with SNR control (20-38dB range)
- `wm_decode_util`: Watermark extraction using sliding window detection and batch processing
- `file_reader`: Audio file I/O with format conversion to 16kHz mono
- `metric_util`: Quality assessment including SNR calculation

### Configuration
- Fixed pattern: `wm_add_util.fix_pattern[0:16]` for watermark detection
- Model parameters: 16kHz sample rate, 32-bit capacity, 1000-point FFT, 400-sample hop length

**Sources:** [src/wavmark/__init__.py:1-2](), [src/wavmark/__init__.py:10-19](), [src/wavmark/__init__.py:26-46]()

## Usage Pattern

The typical WavMark workflow follows this sequence:

1. **Model Loading**: `load_model()` downloads and initializes the pre-trained neural network
2. **Payload Preparation**: User creates 16-bit numpy array for custom data
3. **Watermark Encoding**: `encode_watermark()` combines payload with fixed pattern and embeds into audio
4. **Quality Verification**: System reports SNR and other metrics
5. **Watermark Decoding**: `decode_watermark()` extracts and validates watermark from audio
6. **Accuracy Assessment**: Bit Error Rate (BER) calculation for quality control

The system supports both high-level API usage for simple applications and low-level PyTorch model access for advanced customization scenarios.

**Sources:** [README.md:14-48](), [README.md:62-92]()

---

# Page: Getting Started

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

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)

</details>



This page provides comprehensive installation instructions for WavMark, including system requirements, dependency management, and verification steps. For basic usage examples after installation, see [Quick Start Guide](#2.2). For advanced model configuration and low-level access, see [Model Interface](#3.2).

## System Requirements

WavMark requires Python 3.6 or higher and is compatible with Windows, macOS, and Linux operating systems. The system automatically detects and utilizes CUDA-enabled GPUs when available for accelerated processing.

| Requirement | Specification |
|-------------|---------------|
| Python Version | >= 3.6 |
| Operating System | Windows, macOS, Linux |
| GPU Support | CUDA (optional, auto-detected) |
| Memory | Minimum 4GB RAM recommended |

Sources: [pyproject.toml:13-13]()

## Basic Installation

The simplest way to install WavMark is through pip from the Python Package Index:

```bash
pip install wavmark
```

This command installs WavMark and all required dependencies automatically. The installation process downloads pre-trained models from Hugging Face Hub during first use.

Sources: [README.md:10-12]()

## Dependency Architecture

The following diagram illustrates how WavMark's dependencies integrate with the core system:

### Installation Dependency Flow

```mermaid
graph TB
    subgraph "WavMark Installation"
        WAVMARK["wavmark==0.0.3"]
    end
    
    subgraph "Core Dependencies"
        TORCH["torch"]
        TORCHAUDIO["torchaudio"] 
        HF_HUB["huggingface_hub"]
    end
    
    subgraph "Audio Processing Dependencies"
        LIBROSA["librosa"]
        RESAMPY["resampy"]
    end
    
    subgraph "Utility Dependencies"
        TQDM["tqdm"]
    end
    
    subgraph "System Integration"
        PYTHON["Python >= 3.6"]
        CUDA["CUDA (optional)"]
    end
    
    WAVMARK --> TORCH
    WAVMARK --> TORCHAUDIO
    WAVMARK --> HF_HUB
    WAVMARK --> LIBROSA
    WAVMARK --> RESAMPY
    WAVMARK --> TQDM
    
    TORCH --> PYTHON
    TORCH --> CUDA
    LIBROSA --> PYTHON
    
    HF_HUB -.-> MODEL_DOWNLOAD["Pre-trained Models"]
```

Sources: [pyproject.toml:19-23]()

## Dependency Details

WavMark's functionality is built upon several key dependencies, each serving specific roles in the watermarking pipeline:

| Dependency | Purpose | Usage in WavMark |
|------------|---------|------------------|
| `torch` | Deep learning framework | Neural network models, tensor operations |
| `torchaudio` | Audio processing with PyTorch | Audio tensor manipulations |
| `huggingface_hub` | Model repository access | Download pre-trained models |
| `librosa` | Audio analysis library | Audio file processing, feature extraction |
| `resampy` | Audio resampling | Sample rate conversion to 16kHz |
| `tqdm` | Progress bar display | Encoding/decoding progress indication |

### Model Download Process

```mermaid
sequenceDiagram
    participant USER as "User"
    participant PIP as "pip install"
    participant PYPI as "PyPI"
    participant WAVMARK as "wavmark.__init__"
    participant HF as "Hugging Face Hub"
    
    USER->>PIP: "pip install wavmark"
    PIP->>PYPI: "Download package"
    PYPI-->>PIP: "wavmark package"
    PIP-->>USER: "Installation complete"
    
    USER->>WAVMARK: "load_model()"
    WAVMARK->>HF: "Download pre-trained model"
    HF-->>WAVMARK: "Model checkpoint"
    WAVMARK-->>USER: "Ready to use"
```

Sources: [pyproject.toml:19-23](), [README.md:24-25]()

## Installation Verification

After installation, verify that WavMark is properly installed and functional:

```python
import wavmark
import torch

# Check if WavMark loads successfully
device = torch.device('cuda:0' if torch.cuda.is_available() else 'cpu')
model = wavmark.load_model().to(device)
print("WavMark installation successful!")
print(f"Using device: {device}")
```

This verification process:
1. Imports the `wavmark` module
2. Detects available compute device (CPU/GPU)
3. Downloads and loads the pre-trained model from Hugging Face Hub
4. Confirms successful initialization

Sources: [README.md:24-25]()

## Development Installation

For developers who want to modify WavMark or contribute to the project:

```bash
# Clone the repository
git clone https://github.com/wavmark/wavmark.git
cd wavmark

# Install in development mode
pip install -e .
```

Development installation allows you to:
- Modify source code and see changes immediately
- Access all source files and internal modules
- Run tests and contribute improvements

Sources: [pyproject.toml:26-27]()

## Troubleshooting Common Issues

### GPU Detection Issues

If CUDA is installed but not detected:

```python
import torch
print(f"CUDA available: {torch.cuda.is_available()}")
print(f"CUDA version: {torch.version.cuda}")
```

### Model Download Issues

If model download fails due to network restrictions:
- Ensure internet connectivity to Hugging Face Hub
- Check firewall settings for HTTPS access
- Consider using a VPN if in a restricted network environment

### Memory Issues

For systems with limited RAM:
- Process shorter audio segments
- Use CPU instead of GPU if GPU memory is insufficient
- Close other applications to free system memory

Sources: [README.md:24-25](), [pyproject.toml:19-23]()

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [example.wav](example.wav)
- [src/wavmark/__init__.py](src/wavmark/__init__.py)

</details>



## Purpose and Scope

This guide provides a step-by-step tutorial for encoding and decoding watermarks using the WavMark system. It covers the essential workflow from loading a model to extracting watermarks from audio files. 

For detailed API documentation, see [Main Functions](#3.1). For installation instructions, see [Installation](#2.1). For information about the underlying neural network architecture, see [Neural Network Model](#4.1).

## Basic Workflow

The WavMark system follows a straightforward encode-decode pattern:

```mermaid
flowchart TD
    A[Load Model] --> B[Prepare Audio]
    B --> C[Create Payload]
    C --> D[Encode Watermark]
    D --> E[Save/Process Audio]
    E --> F[Decode Watermark]
    F --> G[Validate Payload]
    
    subgraph "Input Requirements"
        H["16kHz mono audio"]
        I["16-bit binary payload"]
    end
    
    subgraph "Key Functions"
        J["wavmark.load_model()"]
        K["wavmark.encode_watermark()"]
        L["wavmark.decode_watermark()"]
    end
    
    B --> H
    C --> I
    A --> J
    D --> K
    F --> L
```

Sources: [README.md:14-48](), [src/wavmark/__init__.py:8-52]()

## Step-by-Step Tutorial

### Step 1: Load the Model

```python
import torch
import wavmark

device = torch.device('cuda:0' if torch.cuda.is_available() else 'cpu')
model = wavmark.load_model().to(device)
```

The `load_model()` function downloads a pre-trained model from Hugging Face Hub by default. The model is configured with specific parameters: 16kHz sample rate, 32-bit watermark capacity, and optimized STFT parameters.

**Key Parameters:**
- `path="default"`: Downloads from Hugging Face Hub
- `path="/custom/path"`: Load from local checkpoint

Sources: [src/wavmark/__init__.py:8-20](), [README.md:23-25]()

### Step 2: Prepare Audio Input

```python
import soundfile
import numpy as np

# Method 1: Direct soundfile reading (audio must be 16kHz mono)
signal, sample_rate = soundfile.read("example.wav")

# Method 2: Using WavMark's file reader for automatic conversion
from wavmark.utils import file_reader
signal = file_reader.read_as_single_channel("example.wav", aim_sr=16000)
```

Audio requirements:
- **Sample Rate**: 16kHz
- **Channels**: Mono (single-channel)
- **Format**: Any format supported by soundfile

Sources: [README.md:32-36](), [src/wavmark/__init__.py:1]()

### Step 3: Create Payload

```python
# Create 16-bit random payload
payload = np.random.choice([0, 1], size=16)
print("Payload:", payload)

# Or create custom payload
payload = np.array([1, 0, 1, 1, 0, 0, 1, 0, 1, 1, 0, 1, 0, 1, 1, 0])
```

The payload is a 16-bit binary array that represents your custom data. The system automatically combines this with a fixed 16-bit pattern for watermark detection.

**Payload Structure:**
- **Total Watermark**: 32 bits
- **Fixed Pattern**: First 16 bits (for detection)
- **Custom Payload**: Last 16 bits (your data)

Sources: [README.md:27-29](), [src/wavmark/__init__.py:26-29]()

### Step 4: Encode Watermark

```python
watermarked_signal, info = wavmark.encode_watermark(
    model, 
    signal, 
    payload, 
    show_progress=True
)

# Save watermarked audio
soundfile.write("output.wav", watermarked_signal, 16000)

# Check encoding quality
print(f"SNR: {info['snr']:.2f} dB")
```

The `encode_watermark` function embeds the watermark while maintaining audio quality through SNR control.

**Key Parameters:**
- `min_snr=20`: Minimum signal-to-noise ratio
- `max_snr=38`: Maximum signal-to-noise ratio
- `pattern_bit_length=16`: Length of detection pattern
- `show_progress=False`: Display progress bar

Sources: [src/wavmark/__init__.py:23-34](), [README.md:38-41]()

### Step 5: Decode Watermark

```python
payload_decoded, info = wavmark.decode_watermark(
    model, 
    watermarked_signal, 
    show_progress=True
)

# Calculate bit error rate
if payload_decoded is not None:
    BER = (payload != payload_decoded).mean() * 100
    print(f"Decode BER: {BER:.1f}%")
else:
    print("No watermark detected")
```

The decode function uses sliding window detection to find and extract watermarks from the audio.

**Key Parameters:**
- `decode_batch_size=10`: Batch size for processing
- `len_start_bit=16`: Length of pattern to detect
- `show_progress=False`: Display progress bar

Sources: [src/wavmark/__init__.py:37-52](), [README.md:43-47]()

## API Function Flow

```mermaid
sequenceDiagram
    participant User
    participant wavmark as "wavmark.__init__"
    participant model as "my_model.Model"
    participant utils as "wm_add_util/wm_decode_util"
    participant hf as "Hugging Face Hub"
    
    User->>wavmark: "load_model()"
    wavmark->>hf: "hf_hub_download()"
    hf-->>wavmark: "model checkpoint"
    wavmark->>model: "Model(16000, 32, 1000, 400, 8)"
    model-->>wavmark: "initialized model"
    wavmark-->>User: "loaded model"
    
    User->>wavmark: "encode_watermark(model, signal, payload)"
    wavmark->>utils: "wm_add_util.add_watermark()"
    utils->>model: "model.encode()"
    model-->>utils: "watermarked signal"
    utils-->>wavmark: "signal + info"
    wavmark-->>User: "watermarked_signal, info"
    
    User->>wavmark: "decode_watermark(model, signal)"
    wavmark->>utils: "wm_decode_util.extract_watermark_v3_batch()"
    utils->>model: "model.decode()"
    model-->>utils: "decoded bits"
    utils-->>wavmark: "payload + info"
    wavmark-->>User: "payload, info"
```

Sources: [src/wavmark/__init__.py:8-52]()

## Complete Example

```python
import numpy as np
import soundfile
import torch
import wavmark

# 1. Load model
device = torch.device('cuda:0' if torch.cuda.is_available() else 'cpu')
model = wavmark.load_model().to(device)

# 2. Create payload
payload = np.random.choice([0, 1], size=16)
print("Original payload:", payload)

# 3. Read audio
signal, sample_rate = soundfile.read("example.wav")

# 4. Encode watermark
watermarked_signal, encode_info = wavmark.encode_watermark(
    model, signal, payload, show_progress=True
)

# 5. Save watermarked audio
soundfile.write("watermarked.wav", watermarked_signal, 16000)

# 6. Decode watermark
payload_decoded, decode_info = wavmark.decode_watermark(
    model, watermarked_signal, show_progress=True
)

# 7. Validate results
if payload_decoded is not None:
    BER = (payload != payload_decoded).mean() * 100
    print(f"Decoded payload: {payload_decoded}")
    print(f"Bit Error Rate: {BER:.1f}%")
    print(f"SNR: {encode_info['snr']:.2f} dB")
else:
    print("No watermark detected")
```

Sources: [README.md:14-48]()

## Common Parameters

| Parameter | Function | Default | Description |
|-----------|----------|---------|-------------|
| `min_snr` | `encode_watermark` | 20 | Minimum signal-to-noise ratio (dB) |
| `max_snr` | `encode_watermark` | 38 | Maximum signal-to-noise ratio (dB) |
| `pattern_bit_length` | `encode_watermark` | 16 | Length of detection pattern |
| `decode_batch_size` | `decode_watermark` | 10 | Batch size for decoding |
| `len_start_bit` | `decode_watermark` | 16 | Pattern length for detection |
| `show_progress` | Both | False | Display progress bar |

Sources: [src/wavmark/__init__.py:23-52]()

## Audio Requirements

| Requirement | Value | Notes |
|-------------|-------|-------|
| Sample Rate | 16kHz | Automatic conversion available |
| Channels | Mono | Single-channel only |
| Duration | ≥1 second | For reliable watermark embedding |
| Format | Any | Supported by soundfile library |

The system processes audio in 1-second chunks, with each chunk containing a complete 32-bit watermark (16-bit pattern + 16-bit payload).

Sources: [README.md:32-36](), [src/wavmark/__init__.py:15]()

## Error Handling

Common issues and solutions:

- **No watermark detected**: Audio may be too short, corrupted, or not watermarked
- **High BER**: Audio may have been compressed or modified after watermarking
- **CUDA errors**: Ensure GPU has sufficient memory or use CPU with `device='cpu'`
- **Audio format errors**: Use `file_reader.read_as_single_channel()` for automatic conversion

Sources: [src/wavmark/__init__.py:48-52]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/wavmark/__init__.py](src/wavmark/__init__.py)
- [src/wavmark/models/my_model.py](src/wavmark/models/my_model.py)

</details>



This document provides comprehensive documentation for the WavMark public API. It covers the high-level convenience functions for common watermarking tasks as well as the low-level model interface for advanced use cases.

For installation and basic usage examples, see [Getting Started](#2). For detailed architectural information about the underlying neural network components, see [Core Architecture](#4).

## API Overview

WavMark provides two levels of API access:

1. **High-level API** - Simple functions for loading models and performing watermark operations
2. **Low-level Model Interface** - Direct access to the neural network model for advanced users

The high-level API handles preprocessing, quality control, and error management automatically, while the low-level interface provides direct access to the neural network operations.

## API Architecture

```mermaid
graph TB
    subgraph "High-Level API"
        LOAD["load_model()"]
        ENCODE["encode_watermark()"]
        DECODE["decode_watermark()"]
    end
    
    subgraph "Low-Level Model Interface"
        MODEL["Model"]
        MODEL_ENCODE["Model.encode()"]
        MODEL_DECODE["Model.decode()"]
        STFT_METHODS["Model.stft()/istft()"]
    end
    
    subgraph "Utility Modules"
        WM_ADD["wm_add_util"]
        WM_DECODE["wm_decode_util"]
        FILE_READER["file_reader"]
        METRICS["metric_util"]
    end
    
    subgraph "External Dependencies"
        HF_HUB["huggingface_hub"]
        TORCH["torch"]
        NUMPY["numpy"]
    end
    
    LOAD --> HF_HUB
    LOAD --> MODEL
    ENCODE --> WM_ADD
    ENCODE --> METRICS
    DECODE --> WM_DECODE
    
    WM_ADD --> MODEL_ENCODE
    WM_DECODE --> MODEL_DECODE
    
    MODEL --> MODEL_ENCODE
    MODEL --> MODEL_DECODE
    MODEL --> STFT_METHODS
    
    MODEL_ENCODE --> TORCH
    MODEL_DECODE --> TORCH
```

Sources: [src/wavmark/__init__.py:1-53](), [src/wavmark/models/my_model.py:8-58]()

## Function Categories

### Model Management

| Function | Purpose | Details Page |
|----------|---------|--------------|
| `load_model()` | Load pre-trained watermarking model | [Main Functions](#3.1) |

### Watermark Operations

| Function | Purpose | Details Page |
|----------|---------|--------------|
| `encode_watermark()` | Embed watermark into audio signal | [Main Functions](#3.1) |
| `decode_watermark()` | Extract watermark from audio signal | [Main Functions](#3.1) |

### Low-Level Model Interface

| Method | Purpose | Details Page |
|--------|---------|--------------|
| `Model.encode()` | Direct neural network encoding | [Model Interface](#3.2) |
| `Model.decode()` | Direct neural network decoding | [Model Interface](#3.2) |
| `Model.stft()` | Short-time Fourier transform | [Model Interface](#3.2) |
| `Model.istft()` | Inverse short-time Fourier transform | [Model Interface](#3.2) |

## API Call Flow

```mermaid
sequenceDiagram
    participant User
    participant "load_model" as LM
    participant "encode_watermark" as EW
    participant "decode_watermark" as DW
    participant "Model" as M
    participant "wm_add_util" as WAU
    participant "wm_decode_util" as WDU
    
    User->>LM: "load_model('default')"
    LM->>M: "Model(16000, num_bit=32, ...)"
    M-->>LM: model instance
    LM-->>User: loaded model
    
    User->>EW: "encode_watermark(model, signal, payload)"
    EW->>WAU: "add_watermark(watermark, signal, ...)"
    WAU->>M: "model.encode(signal, message)"
    M-->>WAU: watermarked signal
    WAU-->>EW: signal + info
    EW-->>User: watermarked audio + metrics
    
    User->>DW: "decode_watermark(model, signal)"
    DW->>WDU: "extract_watermark_v3_batch(...)"
    WDU->>M: "model.decode(signal_batch)"
    M-->>WDU: decoded bits
    WDU-->>DW: payload + info
    DW-->>User: extracted payload + metrics
```

Sources: [src/wavmark/__init__.py:8-53](), [src/wavmark/models/my_model.py:32-50]()

## Data Types and Conventions

### Audio Data
- **Format**: NumPy arrays with float32 values
- **Sample Rate**: 16 kHz (automatically resampled)
- **Channels**: Mono (automatically converted)
- **Range**: Normalized to [-1, 1]

### Watermark Data
- **Payload**: NumPy array of binary values (0 or 1)
- **Pattern**: Fixed 16-bit identification pattern
- **Total Length**: 32 bits (16-bit pattern + 16-bit payload)

### Return Values
All high-level functions return tuples containing:
1. **Primary Result**: The processed audio or extracted payload
2. **Info Dictionary**: Metrics and metadata about the operation

## Parameter Conventions

### Quality Control Parameters
- `min_snr`: Minimum signal-to-noise ratio (default: 20 dB)
- `max_snr`: Maximum signal-to-noise ratio (default: 38 dB)
- `pattern_bit_length`: Length of fixed pattern (default: 16 bits)

### Performance Parameters
- `decode_batch_size`: Batch size for decoding operations (default: 10)
- `show_progress`: Display progress bars for long operations (default: False)

### Device Handling
All functions automatically detect the device (CPU/GPU) from the loaded model and process data accordingly. No manual device management is required.

Sources: [src/wavmark/__init__.py:23-52]()

## Error Handling

The API uses the following error handling patterns:

- **Invalid Audio**: Automatic format conversion and validation
- **Missing Watermarks**: Returns `None` with diagnostic information
- **Model Loading Errors**: Propagates PyTorch loading exceptions
- **Parameter Validation**: Assertions for critical parameters like watermark length

For detailed information about specific functions and their parameters, see [Main Functions](#3.1) and [Model Interface](#3.2).

---

# Page: Main Functions

# Main Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/wavmark/__init__.py](src/wavmark/__init__.py)

</details>



This page documents the three primary functions that comprise WavMark's public API: `load_model()`, `encode_watermark()`, and `decode_watermark()`. These functions provide the main interface for loading pre-trained models and performing watermark embedding and extraction operations.

For low-level model access and direct PyTorch model interaction, see [Model Interface](#3.2). For details on the underlying watermarking algorithms, see [Watermarking Process](#5).

## Function Overview

The WavMark public API consists of three core functions that handle the complete watermarking workflow:

```mermaid
graph TB
    subgraph "WavMark Public API"
        load_model["load_model()"]
        encode_watermark["encode_watermark()"]
        decode_watermark["decode_watermark()"]
    end
    
    subgraph "External Dependencies"
        hf_hub["huggingface_hub"]
        torch_model["torch.nn.Module"]
    end
    
    subgraph "Internal Utilities"
        wm_add_util["wm_add_util"]
        wm_decode_util["wm_decode_util"]
        metric_util["metric_util"]
        my_model["my_model.Model"]
    end
    
    subgraph "Data Flow"
        audio_input["Audio Signal"]
        payload_input["16-bit Payload"]
        watermarked_output["Watermarked Audio"]
        extracted_output["Extracted Payload"]
    end
    
    load_model --> hf_hub
    load_model --> my_model
    load_model --> torch_model
    
    encode_watermark --> wm_add_util
    encode_watermark --> metric_util
    
    decode_watermark --> wm_decode_util
    
    audio_input --> encode_watermark
    payload_input --> encode_watermark
    encode_watermark --> watermarked_output
    
    watermarked_output --> decode_watermark
    decode_watermark --> extracted_output
```

**Sources:** [src/wavmark/__init__.py:1-53]()

## load_model()

The `load_model()` function initializes and returns a pre-trained WavMark model ready for watermark encoding and decoding operations.

### Function Signature

```python
def load_model(path="default"):
```

### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `path` | `str` | `"default"` | Path to model checkpoint. When `"default"`, downloads from Hugging Face Hub |

### Return Value

Returns a `my_model.Model` instance loaded with pre-trained weights and set to evaluation mode.

### Implementation Details

When `path="default"`, the function downloads a specific pre-trained model from Hugging Face Hub:
- **Repository:** `M4869/WavMark`
- **Filename:** `step59000_snr39.99_pesq4.35_BERP_none0.30_mean1.81_std1.81.model.pkl`

The model is initialized with fixed parameters:
- **Sample Rate:** 16,000 Hz
- **Bit Capacity:** 32 bits
- **FFT Size:** 1,000 samples
- **Hop Length:** 400 samples  
- **Network Layers:** 8 layers

```mermaid
flowchart LR
    subgraph "load_model() Flow"
        check_path["Check path parameter"]
        download_hf["hf_hub_download()"]
        create_model["my_model.Model(16000, 32, 1000, 400, 8)"]
        load_checkpoint["torch.load()"]
        load_state["model.load_state_dict()"]
        set_eval["model.eval()"]
    end
    
    check_path --> download_hf
    download_hf --> create_model
    create_model --> load_checkpoint
    load_checkpoint --> load_state
    load_state --> set_eval
```

**Sources:** [src/wavmark/__init__.py:8-20]()

## encode_watermark()

The `encode_watermark()` function embeds a 16-bit payload into an audio signal using the WavMark neural network model.

### Function Signature

```python
def encode_watermark(model, signal, payload, pattern_bit_length=16, min_snr=20, max_snr=38, show_progress=False):
```

### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model` | `my_model.Model` | Required | Pre-trained WavMark model from `load_model()` |
| `signal` | `numpy.ndarray` | Required | Input audio signal (16kHz mono) |
| `payload` | `numpy.ndarray` | Required | 16-bit payload to embed (binary array) |
| `pattern_bit_length` | `int` | `16` | Length of fixed pattern bits for watermark identification |
| `min_snr` | `float` | `20` | Minimum signal-to-noise ratio in dB |
| `max_snr` | `float` | `38` | Maximum signal-to-noise ratio in dB |
| `show_progress` | `bool` | `False` | Whether to display progress bar |

### Return Values

Returns a tuple `(signal_wmd, info)`:
- **signal_wmd:** `numpy.ndarray` - Watermarked audio signal
- **info:** `dict` - Dictionary containing watermarking metadata including SNR measurements

### Watermark Structure

The function creates a 32-bit watermark by concatenating:
1. **Pattern bits (16 bits):** Fixed identification pattern from `wm_add_util.fix_pattern`
2. **Payload bits (16 bits):** User-provided data

```mermaid
graph LR
    subgraph "Watermark Construction"
        pattern_bits["Fixed Pattern (16 bits)"]
        payload_bits["User Payload (16 bits)"]
        watermark_32["32-bit Watermark"]
    end
    
    subgraph "Processing Pipeline"
        wm_add_util["wm_add_util.add_watermark()"]
        snr_calc["metric_util.signal_noise_ratio()"]
    end
    
    pattern_bits --> watermark_32
    payload_bits --> watermark_32
    watermark_32 --> wm_add_util
    wm_add_util --> snr_calc
```

**Sources:** [src/wavmark/__init__.py:23-34]()

## decode_watermark()

The `decode_watermark()` function extracts and validates watermarks from audio signals, returning the embedded payload if a valid watermark is detected.

### Function Signature

```python
def decode_watermark(model, signal, decode_batch_size=10, len_start_bit=16, show_progress=False):
```

### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model` | `my_model.Model` | Required | Pre-trained WavMark model from `load_model()` |
| `signal` | `numpy.ndarray` | Required | Audio signal containing potential watermarks |
| `decode_batch_size` | `int` | `10` | Batch size for parallel decoding operations |
| `len_start_bit` | `int` | `16` | Length of pattern bits used for watermark validation |
| `show_progress` | `bool` | `False` | Whether to display progress bar |

### Return Values

Returns a tuple `(payload, info)`:
- **payload:** `numpy.ndarray` or `None` - Extracted 16-bit payload, or `None` if no valid watermark found
- **info:** `dict` - Dictionary containing detection metadata and confidence metrics

### Detection Process

The function uses sliding window detection with batch processing:

```mermaid
flowchart TD
    subgraph "decode_watermark() Process"
        input_signal["Input Audio Signal"]
        sliding_window["Sliding Window Detection"]
        batch_decode["wm_decode_util.extract_watermark_v3_batch()"]
        pattern_validate["Validate Against fix_pattern"]
        extract_payload["Extract Payload Bits"]
        return_result["Return Payload or None"]
    end
    
    input_signal --> sliding_window
    sliding_window --> batch_decode
    batch_decode --> pattern_validate
    pattern_validate --> extract_payload
    extract_payload --> return_result
```

The detection validates watermarks by comparing the first 16 bits against `wm_add_util.fix_pattern`. If validation succeeds, the remaining 16 bits are returned as the payload.

**Sources:** [src/wavmark/__init__.py:37-52]()

## Usage Flow

The typical usage pattern follows this sequence:

```mermaid
sequenceDiagram
    participant User
    participant load_model
    participant encode_watermark
    participant decode_watermark
    participant HuggingFace
    participant Model
    
    User->>load_model: load_model("default")
    load_model->>HuggingFace: Download checkpoint
    HuggingFace-->>load_model: Pre-trained weights
    load_model->>Model: Initialize and load weights
    Model-->>load_model: Configured model
    load_model-->>User: Ready model
    
    User->>encode_watermark: encode_watermark(model, audio, payload)
    encode_watermark->>Model: Neural encoding with SNR control
    Model-->>encode_watermark: Watermarked audio
    encode_watermark-->>User: Watermarked audio + info
    
    User->>decode_watermark: decode_watermark(model, watermarked_audio)
    decode_watermark->>Model: Sliding window detection
    Model-->>decode_watermark: Extracted candidates
    decode_watermark-->>User: Payload + confidence info
```

**Sources:** [README.md:14-48](), [src/wavmark/__init__.py:1-53]()

---

# Page: Model Interface

# Model Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/wavmark/models/my_model.py](src/wavmark/models/my_model.py)

</details>



This page documents the low-level model interface for advanced users who need direct access to the PyTorch model's `encode` and `decode` methods. This interface provides fine-grained control over the watermarking process without the preprocessing and validation layers of the high-level API.

For basic watermarking operations using the simplified API, see [Main Functions](#3.1). For the underlying neural network architecture, see [Neural Network Model](#4.1).

## Purpose and Scope

The model interface exposes the core `Model` class from [src/wavmark/models/my_model.py]() for direct PyTorch operations. This allows advanced users to:

- Process audio in custom batch sizes and formats
- Integrate watermarking into larger PyTorch pipelines  
- Implement custom pre/post-processing logic
- Access intermediate representations for research purposes

## Model Class Overview

The core watermarking functionality is implemented in the `Model` class, which inherits from `torch.nn.Module` and can be used like any PyTorch model.

```mermaid
---
title: Model Class Structure
---
classDiagram
    class Model {
        +hinet: Hinet
        +watermark_fc: Linear
        +watermark_fc_back: Linear
        +n_fft: int
        +hop_length: int
        +__init__(num_point, num_bit, n_fft, hop_length, num_layers)
        +encode(signal, message) Tensor
        +decode(signal) Tensor
        +stft(data) Tensor
        +istft(signal_wmd_fft) Tensor
        +enc_dec(signal, watermark, rev) Tuple[Tensor, Tensor]
    }
    
    class Hinet {
        +forward(signal, watermark, rev)
    }
    
    Model *-- Hinet : contains
    Model *-- Linear : watermark_fc
    Model *-- Linear : watermark_fc_back
```

Sources: [src/wavmark/models/my_model.py:8-58]()

## Getting Model Instance

The model instance is obtained through the high-level `load_model()` function, which handles model initialization and checkpoint loading:

```python
import wavmark
import torch

device = torch.device('cuda:0' if torch.cuda.is_available() else 'cpu')
model = wavmark.load_model().to(device)
```

The loaded model is an instance of `Model` initialized with default parameters: `Model(16000, 32, 1000, 400, 8)`.

Sources: [README.md:69-71]()

## Direct Encoding Interface

### encode Method

The `encode` method embeds a watermark message into an audio signal:

| Parameter | Type | Shape | Description |
|-----------|------|-------|-------------|
| `signal` | `torch.Tensor` | `(batch_size, 16000)` | Input audio signal |
| `message` | `torch.Tensor` | `(batch_size, 32)` | Binary watermark message |
| **Returns** | `torch.Tensor` | `(batch_size, 16000)` | Watermarked audio signal |

```mermaid
---
title: Encode Data Flow
---
flowchart TD
    input_signal["signal (B, 16000)"] --> stft1["stft()"]
    input_message["message (B, 32)"] --> fc1["watermark_fc"]
    
    fc1 --> message_expand["message_expand (B, 16000)"]
    message_expand --> stft2["stft()"]
    
    stft1 --> signal_fft["signal_fft (B, 501, 41, 2)"]
    stft2 --> message_fft["message_fft (B, 501, 41, 2)"]
    
    signal_fft --> enc_dec["enc_dec(rev=False)"]
    message_fft --> enc_dec
    
    enc_dec --> signal_wmd_fft["signal_wmd_fft (B, 501, 41, 2)"]
    enc_dec --> msg_remain["msg_remain"]
    
    signal_wmd_fft --> istft["istft()"]
    istft --> output["signal_wmd (B, 16000)"]
```

Sources: [src/wavmark/models/my_model.py:32-42]()

### Example Usage

```python
# Prepare inputs
signal = torch.FloatTensor(audio_data).to(device)[None]  # Add batch dimension
message = torch.FloatTensor(message_bits).to(device)[None]  # 32-bit message

# Encode watermark
with torch.no_grad():
    watermarked_signal = model.encode(signal, message)
    watermarked_audio = watermarked_signal.detach().cpu().numpy().squeeze()
```

Sources: [README.md:78-83]()

## Direct Decoding Interface

### decode Method

The `decode` method extracts a watermark message from watermarked audio:

| Parameter | Type | Shape | Description |
|-----------|------|-------|-------------|
| `signal` | `torch.Tensor` | `(batch_size, 16000)` | Watermarked audio signal |
| **Returns** | `torch.Tensor` | `(batch_size, 32)` | Decoded watermark message (float) |

```mermaid
---
title: Decode Data Flow
---
flowchart TD
    input_signal["signal (B, 16000)"] --> stft1["stft()"]
    stft1 --> signal_fft["signal_fft (B, 501, 41, 2)"]
    
    signal_fft --> watermark_fft["watermark_fft (copy)"]
    
    signal_fft --> enc_dec["enc_dec(rev=True)"]
    watermark_fft --> enc_dec
    
    enc_dec --> signal_restored["signal_restored"]
    enc_dec --> message_fft["message_restored_fft (B, 501, 41, 2)"]
    
    message_fft --> istft["istft()"]
    istft --> message_expand["message_restored_expanded (B, 16000)"]
    
    message_expand --> fc_back["watermark_fc_back"]
    fc_back --> clamp["clamp(-1, 1)"]
    clamp --> output["message_restored_float (B, 32)"]
```

Sources: [src/wavmark/models/my_model.py:44-50]()

### Example Usage

```python
# Prepare input
signal = torch.FloatTensor(watermarked_audio).to(device).unsqueeze(0)

# Decode watermark
with torch.no_grad():
    decoded_message_float = model.decode(signal)
    decoded_message_bits = (decoded_message_float >= 0.5).int().detach().cpu().numpy().squeeze()
```

Sources: [README.md:85-88]()

## Input Requirements and Constraints

### Audio Signal Format

- **Sample Rate**: 16 kHz
- **Duration**: Exactly 1 second (16,000 samples)  
- **Channels**: Single channel (mono)
- **Data Type**: Float32 tensor values typically in range [-1, 1]
- **Batch Dimension**: Required - shape must be `(batch_size, 16000)`

### Message Format

- **Length**: Exactly 32 bits
- **Data Type**: Float32 tensor with values 0.0 or 1.0
- **Batch Dimension**: Required - shape must be `(batch_size, 32)`

### Device Placement

Both model and input tensors must be on the same device (CPU or GPU). The model can be moved using standard PyTorch methods:

```python
model = model.to(device)
signal = signal.to(device)
message = message.to(device)
```

Sources: [README.md:73-91]()

## Internal Processing Pipeline

The model uses a frequency-domain processing approach with STFT/ISTFT transforms:

```mermaid
---
title: Internal Processing Architecture
---
flowchart TD
    subgraph "Time Domain"
        audio_in["Audio Input (16000 samples)"]
        audio_out["Watermarked Audio (16000 samples)"]
    end
    
    subgraph "Frequency Domain Processing"
        stft_forward["stft() - Time to Frequency"]
        stft_inverse["istft() - Frequency to Time"]
        
        subgraph "Neural Watermarking"
            hinet["Hinet (Invertible Network)"]
            permute1["Permute Dimensions"]
            permute2["Permute Back"]
        end
        
        subgraph "Message Processing"
            fc_expand["watermark_fc (32→16000)"]
            fc_contract["watermark_fc_back (16000→32)"]
        end
    end
    
    audio_in --> stft_forward
    stft_forward --> permute1
    permute1 --> hinet
    hinet --> permute2
    permute2 --> stft_inverse
    stft_inverse --> audio_out
    
    fc_expand --> stft_forward
    stft_inverse --> fc_contract
```

### Key Parameters

The model is initialized with these fixed parameters:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `num_point` | 16000 | Audio sample count per segment |
| `num_bit` | 32 | Watermark message length |
| `n_fft` | 1000 | FFT window size |
| `hop_length` | 400 | STFT hop length |
| `num_layers` | 8 | Number of invertible layers |

Sources: [src/wavmark/models/my_model.py:9-15](), [src/wavmark/models/my_model.py:17-30]()

## Performance Considerations

### Memory Usage

Each model inference requires:
- STFT computation: `(batch_size, 501, 41, 2)` complex tensors
- Hinet processing: Additional intermediate activations
- Gradient computation: Disabled with `torch.no_grad()` for inference

### Batch Processing

The model supports batch processing for efficiency:

```python
# Process multiple audio segments at once
signals = torch.stack([signal1, signal2, signal3])  # (3, 16000)
messages = torch.stack([msg1, msg2, msg3])  # (3, 32)

with torch.no_grad():
    watermarked_signals = model.encode(signals, messages)  # (3, 16000)
```

### Device Optimization

For GPU acceleration:
- Use CUDA tensors: `.to('cuda')`
- Enable mixed precision if supported
- Consider tensor memory layout for optimal performance

Sources: [README.md:78-91]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/wavmark/models/hinet.py](src/wavmark/models/hinet.py)
- [src/wavmark/models/my_model.py](src/wavmark/models/my_model.py)

</details>



This document provides a comprehensive overview of WavMark's neural network architecture and core design principles. It covers the overall system design, data flow patterns, and the key architectural decisions that enable robust audio watermarking through invertible neural networks operating in the frequency domain.

For specific implementation details of individual components, see [Neural Network Model](#4.1), [Invertible Networks](#4.2), and [Network Components](#4.3). For the complete watermarking process workflow, see [Watermarking Process](#5).

## System Overview

WavMark's core architecture is built around a sophisticated neural network pipeline that processes audio in the frequency domain using invertible transformations. The system design enables bidirectional operations where the same network architecture can both embed watermarks into audio and extract them with high fidelity.

## Primary Components

### Model Class Architecture

The central component is the `Model` class in [src/wavmark/models/my_model.py:8-58](), which orchestrates the entire watermarking pipeline:

```mermaid
graph TB
    subgraph "Model Class"
        Model["Model(nn.Module)"]
        stft["stft()"]
        istft["istft()"] 
        encode["encode()"]
        decode["decode()"]
        enc_dec["enc_dec()"]
    end
    
    subgraph "Core Components"
        hinet["Hinet"]
        watermark_fc["watermark_fc(Linear)"]
        watermark_fc_back["watermark_fc_back(Linear)"]
    end
    
    subgraph "Processing Flow"
        signal_in["Audio Signal"] 
        signal_fft["Signal FFT"]
        message_in["Watermark Bits"]
        message_fft["Message FFT"] 
        signal_wmd_fft["Watermarked FFT"]
        signal_out["Watermarked Audio"]
    end
    
    Model --> hinet
    Model --> watermark_fc
    Model --> watermark_fc_back
    
    signal_in --> stft
    stft --> signal_fft
    message_in --> watermark_fc
    watermark_fc --> message_fft
    signal_fft --> enc_dec
    message_fft --> enc_dec
    enc_dec --> signal_wmd_fft
    signal_wmd_fft --> istft
    istft --> signal_out
```

**Sources:** [src/wavmark/models/my_model.py:8-58]()

### Invertible Network Architecture

The `Hinet` class implements the core invertible neural network that enables bidirectional watermark operations:

```mermaid
graph LR
    subgraph "Hinet Architecture"
        input_x1["x1 (cover signal)"]
        input_x2["x2 (secret message)"]
        
        subgraph "INV_blocks"
            inv1["INV_block[0]"]
            inv2["INV_block[1]"]
            dots["..."]
            inv16["INV_block[15]"]
        end
        
        output_x1["x1 (watermarked)"]
        output_x2["x2 (processed)"]
    end
    
    input_x1 --> inv1
    input_x2 --> inv1
    inv1 --> inv2
    inv2 --> dots
    dots --> inv16
    inv16 --> output_x1
    inv16 --> output_x2
    
    subgraph "Reverse Mode"
        rev_note["rev=True: Process blocks in reverse order"]
    end
```

**Sources:** [src/wavmark/models/hinet.py:5-21]()

## Data Flow Architecture

The complete data transformation pipeline follows this pattern:

| Stage | Input | Transformation | Output | Purpose |
|-------|--------|---------------|---------|---------|
| 1. Message Expansion | `num_bit` watermark | `watermark_fc` | `num_point` signal | Convert bits to signal space |
| 2. Time→Frequency | Audio signals | `stft()` | Complex spectrograms | Enable frequency domain processing |
| 3. Neural Processing | Signal + Message FFTs | `Hinet.forward()` | Transformed FFTs | Embed/extract watermark |
| 4. Frequency→Time | Watermarked FFT | `istft()` | Audio signal | Return to time domain |
| 5. Message Recovery | Expanded signal | `watermark_fc_back` | `num_bit` watermark | Extract embedded bits |

```mermaid
flowchart TD
    subgraph "Encoding Pipeline"
        signal["signal"] --> stft1["stft()"]
        message["message"] --> watermark_fc1["watermark_fc"]
        
        stft1 --> signal_fft["signal_fft"]
        watermark_fc1 --> message_expanded["message_expanded"]
        message_expanded --> stft2["stft()"]
        stft2 --> message_fft["message_fft"]
        
        signal_fft --> enc_dec1["enc_dec(rev=False)"]
        message_fft --> enc_dec1
        enc_dec1 --> signal_wmd_fft["signal_wmd_fft"]
        signal_wmd_fft --> istft1["istft()"]
        istft1 --> signal_wmd["watermarked_signal"]
    end
    
    subgraph "Decoding Pipeline"
        signal_input["watermarked_signal"] --> stft3["stft()"]
        stft3 --> signal_fft2["signal_fft"]
        signal_fft2 --> enc_dec2["enc_dec(rev=True)"]
        signal_fft2 --> enc_dec2
        enc_dec2 --> message_restored_fft["message_restored_fft"]
        message_restored_fft --> istft2["istft()"]
        istft2 --> message_restored_expanded["message_restored_expanded"]
        message_restored_expanded --> watermark_fc_back1["watermark_fc_back"]
        watermark_fc_back1 --> message_restored["decoded_message"]
    end
```

**Sources:** [src/wavmark/models/my_model.py:32-50]()

## Key Design Principles

### Frequency Domain Processing

The architecture operates primarily in the frequency domain using Short-Time Fourier Transform (STFT) for several critical reasons:

- **Perceptual Masking**: Frequency domain enables leveraging human auditory masking properties
- **Robustness**: Spectral representations are more resilient to common audio distortions
- **Invertibility**: STFT/ISTFT operations preserve perfect reconstruction when properly windowed

The STFT parameters are configurable through the model initialization:

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `n_fft` | 1000 | FFT window size |
| `hop_length` | 400 | Frame advance in samples |
| Window | Hann | Reduces spectral leakage |

**Sources:** [src/wavmark/models/my_model.py:17-30]()

### Invertible Neural Networks

The core watermarking operations are implemented using invertible neural networks (`Hinet`) that satisfy these properties:

- **Bijective Mapping**: Each forward operation has a unique inverse
- **Information Preservation**: No information is lost during transformation
- **Shared Parameters**: Same network weights used for both encoding and decoding

The invertible design is crucial because it enables:
1. Efficient parameter usage (single model for both operations)
2. Theoretical guarantees about information preservation
3. Consistent quality between encoding and decoding operations

**Sources:** [src/wavmark/models/hinet.py:11-20]()

### Modular Architecture

The system follows a clean separation of concerns:

```mermaid
graph TB
    subgraph "Architecture Layers"
        api_layer["API Layer"]
        model_layer["Model Layer"] 
        network_layer["Network Layer"]
        component_layer["Component Layer"]
    end
    
    subgraph "Responsibilities"
        api_resp["User Interface<br/>Model Loading<br/>High-level Operations"]
        model_resp["Signal Processing<br/>STFT/ISTFT<br/>Coordinate Pipeline"]
        network_resp["Invertible Transformations<br/>Feature Learning<br/>Watermark Embedding"]
        component_resp["Basic Building Blocks<br/>Layer Implementations<br/>Utility Functions"]
    end
    
    api_layer --> api_resp
    model_layer --> model_resp
    network_layer --> network_resp
    component_layer --> component_resp
    
    api_layer --> model_layer
    model_layer --> network_layer
    network_layer --> component_layer
```

**Sources:** [src/wavmark/models/my_model.py:8-16](), [src/wavmark/models/hinet.py:5-9]()

This modular design enables independent development, testing, and optimization of each component while maintaining clear interfaces between layers.

---

# Page: Neural Network Model

# Neural Network Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/wavmark/models/my_model.py](src/wavmark/models/my_model.py)

</details>



## Purpose and Scope

The Neural Network Model forms the core of the WavMark watermarking system, implementing a frequency-domain approach to embed and extract watermarks from audio signals. This page covers the main `Model` class, its STFT/ISTFT signal processing pipeline, and the watermark encoding/decoding workflow.

For information about the underlying invertible network architecture, see [Invertible Networks](#4.2). For watermark processing utilities and quality control, see [Watermark Encoding](#5.1) and [Watermark Decoding](#5.2).

## Model Class Architecture

The `Model` class serves as the primary neural network component, inheriting from PyTorch's `nn.Module`. It integrates signal processing, watermark transformation, and invertible neural networks into a unified architecture.

### Class Structure

```mermaid
classDiagram
    class Model {
        +Hinet hinet
        +Linear watermark_fc
        +Linear watermark_fc_back
        +int n_fft
        +int hop_length
        +__init__(num_point, num_bit, n_fft, hop_length, num_layers)
        +stft(data) Tensor
        +istft(signal_wmd_fft) Tensor
        +encode(signal, message) Tensor
        +decode(signal) Tensor
        +enc_dec(signal, watermark, rev) Tuple[Tensor, Tensor]
    }
    
    class Hinet {
        +forward(signal, watermark, rev)
    }
    
    class Linear {
        +forward(input) Tensor
    }
    
    Model --> Hinet : "contains"
    Model --> Linear : "watermark_fc"
    Model --> Linear : "watermark_fc_back"
```

**Sources:** [src/wavmark/models/my_model.py:8-16]()

### Initialization Parameters

| Parameter | Type | Purpose |
|-----------|------|---------|
| `num_point` | int | Number of time-domain samples (typically 16,000 for 1 second at 16kHz) |
| `num_bit` | int | Number of watermark bits (32 bits total) |
| `n_fft` | int | FFT window size (typically 1000) |
| `hop_length` | int | STFT hop length (typically 400) |
| `num_layers` | int | Number of invertible network layers (typically 8) |

**Sources:** [src/wavmark/models/my_model.py:9]()

## Signal Processing Pipeline

The model operates in the frequency domain using Short-Time Fourier Transform (STFT) and its inverse (ISTFT) to process audio signals. This approach enables robust watermark embedding that survives common audio transformations.

### STFT/ISTFT Implementation

```mermaid
flowchart TD
    subgraph "STFT Forward"
        A[Time Domain Signal] --> B["torch.stft()"]
        B --> C["torch.view_as_real()"]
        C --> D["[batch, freq_bins, time_frames, 2]"]
        B2[Hann Window] --> B
    end
    
    subgraph "ISTFT Inverse"
        E["[batch, freq_bins, time_frames, 2]"] --> F["torch.view_as_complex()"]
        F --> G["torch.istft()"]
        G --> H[Time Domain Signal]
        G2[Hann Window] --> G
    end
    
    D --> E
```

The STFT process transforms 1D time-domain signals into 4D frequency-domain tensors with shape `[batch, freq_bins, time_frames, 2]`, where the last dimension represents real and imaginary components.

**Sources:** [src/wavmark/models/my_model.py:17-24](), [src/wavmark/models/my_model.py:26-30]()

## Watermark Processing Layers

The model includes two fully connected layers that transform watermark bits between bit-space and signal-space representations:

### Layer Configuration

```mermaid
graph LR
    subgraph "Encoding Path"
        A["32-bit Watermark"] --> B["watermark_fc"]
        B --> C["16,000 samples"]
        C --> D["STFT"]
        D --> E["Frequency Domain"]
    end
    
    subgraph "Decoding Path"
        F["Frequency Domain"] --> G["ISTFT"]
        G --> H["16,000 samples"]
        H --> I["watermark_fc_back"]
        I --> J["32-bit Watermark"]
    end
```

- `watermark_fc`: Expands 32-bit watermark to 16,000 time-domain samples
- `watermark_fc_back`: Compresses 16,000 samples back to 32-bit watermark

**Sources:** [src/wavmark/models/my_model.py:12-13](), [src/wavmark/models/my_model.py:49]()

## Encode/Decode Workflow

The model implements symmetric encoding and decoding operations through its `encode` and `decode` methods:

### Encoding Process

```mermaid
sequenceDiagram
    participant Input as "Audio Signal"
    participant STFT as "STFT Transform"
    participant FC as "watermark_fc"
    participant Hinet as "Invertible Network"
    participant ISTFT as "ISTFT Transform"
    participant Output as "Watermarked Audio"
    
    Input->>STFT: Time domain signal
    STFT-->>Input: Frequency domain representation
    
    par Watermark Processing
        Note over FC: 32-bit → 16,000 samples
        FC->>STFT: Watermark signal
        STFT-->>FC: Watermark frequency domain
    end
    
    Input->>Hinet: signal_fft, message_fft
    Hinet-->>Input: signal_wmd_fft, msg_remain
    
    Input->>ISTFT: Watermarked frequency domain
    ISTFT-->>Output: Watermarked time domain
```

**Sources:** [src/wavmark/models/my_model.py:32-42]()

### Decoding Process

```mermaid
sequenceDiagram
    participant Input as "Watermarked Audio"
    participant STFT as "STFT Transform"
    participant Hinet as "Invertible Network"
    participant ISTFT as "ISTFT Transform"
    participant FC as "watermark_fc_back"
    participant Output as "Extracted Watermark"
    
    Input->>STFT: Watermarked signal
    STFT-->>Input: Frequency domain
    
    Input->>Hinet: signal_fft, watermark_fft (rev=True)
    Hinet-->>Input: _, message_restored_fft
    
    Input->>ISTFT: Message frequency domain
    ISTFT-->>Input: Message time domain
    
    Input->>FC: 16,000 samples
    FC-->>Output: 32-bit watermark (clamped)
```

**Sources:** [src/wavmark/models/my_model.py:44-50]()

## Integration with Invertible Networks

The model delegates the core watermark embedding/extraction to the `Hinet` invertible network through the `enc_dec` method. This method handles tensor reshaping and coordinate the bidirectional transformation:

### Tensor Reshaping Flow

```mermaid
graph TB
    subgraph "Input Format"
        A["[batch, freq_bins, time_frames, 2]"]
    end
    
    subgraph "Hinet Format"
        B["[batch, 2, time_frames, freq_bins]"]
    end
    
    subgraph "Processing"
        C["Hinet Forward/Reverse"]
    end
    
    subgraph "Output Format"
        D["[batch, freq_bins, time_frames, 2]"]
    end
    
    A --> |"permute(0,3,2,1)"| B
    B --> C
    C --> B
    B --> |"permute(0,3,2,1)"| D
```

The `rev` parameter controls the direction of the invertible transformation:
- `rev=False`: Encoding mode (embed watermark)
- `rev=True`: Decoding mode (extract watermark)

**Sources:** [src/wavmark/models/my_model.py:52-57]()

## Model Usage Examples

### Direct PyTorch Interface

The model can be used directly with PyTorch tensors for low-level control:

```python
# Encoding
signal_tensor = torch.FloatTensor(audio_samples).unsqueeze(0)
message_tensor = torch.FloatTensor(watermark_bits).unsqueeze(0)
watermarked_tensor = model.encode(signal_tensor, message_tensor)

# Decoding  
decoded_tensor = model.decode(watermarked_tensor)
decoded_bits = (decoded_tensor >= 0.5).int()
```

**Sources:** [README.md:78-88]()

### Integration with High-Level API

The model integrates with the high-level `wavmark` API through the `load_model()` function and subsequent `encode_watermark()`/`decode_watermark()` calls.

**Sources:** [README.md:23-44]()

---

# Page: Invertible Networks

# Invertible Networks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/wavmark/models/hinet.py](src/wavmark/models/hinet.py)
- [src/wavmark/models/invblock.py](src/wavmark/models/invblock.py)

</details>



This document covers the invertible neural network architecture that forms the core of WavMark's watermarking system. It focuses specifically on the `Hinet` class and its constituent `INV_block` components that enable bidirectional transformations for both encoding and decoding watermarks.

For information about the broader neural network model that incorporates these invertible networks, see [Neural Network Model](#4.1). For details about the specific network components used within the invertible blocks, see [Network Components](#4.3).

## Architecture Overview

The invertible network architecture consists of two primary classes: `Hinet` which orchestrates multiple invertible blocks, and `INV_block` which implements the core reversible transformations.

### Class Hierarchy and Relationships

```mermaid
graph TB
    subgraph "Invertible Network Architecture"
        Hinet["Hinet<br/>torch.nn.Module"]
        INV_block["INV_block<br/>nn.Module"]
        ResidualDenseBlock["ResidualDenseBlock_out<br/>subnet_constructor"]
        
        Hinet -->|"contains ModuleList[16]"| INV_block
        INV_block -->|"uses 3 instances"| ResidualDenseBlock
        
        subgraph "INV_block Internal"
            r_subnet["r: subnet_constructor<br/>(ρ function)"]
            y_subnet["y: subnet_constructor<br/>(η function)"]  
            f_subnet["f: subnet_constructor<br/>(φ function)"]
        end
        
        INV_block --> r_subnet
        INV_block --> y_subnet
        INV_block --> f_subnet
    end
    
    subgraph "External Interface"
        x1_input["x1: cover signal<br/>(frequency domain)"]
        x2_input["x2: secret watermark<br/>(encoded bits)"]
        rev_param["rev: bool<br/>(forward/reverse mode)"]
    end
    
    x1_input --> Hinet
    x2_input --> Hinet
    rev_param --> Hinet
```

Sources: [src/wavmark/models/hinet.py:5-10](), [src/wavmark/models/invblock.py:6-16]()

## INV_block Implementation

The `INV_block` class implements a single invertible transformation block based on coupling layer architecture. Each block processes two input tensors (`x1` and `x2`) and produces transformed outputs while maintaining invertibility.

### Mathematical Operations

```mermaid
graph LR
    subgraph "Forward Mode (rev=False)"
        x1_f["x1<br/>(cover)"] 
        x2_f["x2<br/>(secret)"]
        
        f_func["f(x2)<br/>φ function"]
        add1["+"]
        y1_f["y1 = x1 + f(x2)"]
        
        r_func["r(y1)<br/>ρ function"] 
        y_func["y(y1)<br/>η function"]
        e_func["e(s1)<br/>exp transform"]
        mult["×"]
        add2["+"]
        y2_f["y2 = e(s1) × x2 + t1"]
        
        x2_f --> f_func
        f_func --> add1
        x1_f --> add1
        add1 --> y1_f
        y1_f --> r_func
        y1_f --> y_func
        r_func --> e_func
        e_func --> mult
        x2_f --> mult
        mult --> add2
        y_func --> add2
        add2 --> y2_f
    end
    
    subgraph "Reverse Mode (rev=True)"
        x1_r["x1"] 
        x2_r["x2"]
        
        r_func_r["r(x1)<br/>ρ function"]
        y_func_r["y(x1)<br/>η function"] 
        e_func_r["e(s1)<br/>exp transform"]
        div["/"]
        sub1["-"]
        y2_r["y2 = (x2 - t1) / e(s1)"]
        
        f_func_r["f(y2)<br/>φ function"]
        sub2["-"]
        y1_r["y1 = x1 - f(y2)"]
        
        x1_r --> r_func_r
        x1_r --> y_func_r
        x2_r --> sub1
        y_func_r --> sub1
        sub1 --> div
        r_func_r --> e_func_r
        e_func_r --> div
        div --> y2_r
        y2_r --> f_func_r
        f_func_r --> sub2
        x1_r --> sub2
        sub2 --> y1_r
    end
```

The invertible block uses three subnet constructors (typically `ResidualDenseBlock_out`) to implement the functions ρ (`r`), η (`y`), and φ (`f`). The exponential function `e(s)` applies clamped sigmoid scaling: `torch.exp(clamp * 2 * (torch.sigmoid(s) - 0.5))`.

Sources: [src/wavmark/models/invblock.py:18-36]()

### Block Configuration

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `channel` | int | 2 | Input/output channel dimensions |
| `subnet_constructor` | class | `ResidualDenseBlock_out` | Neural network architecture for r, y, f functions |
| `clamp` | float | 2.0 | Scaling factor for exponential transformation |

Sources: [src/wavmark/models/invblock.py:7-9]()

## Hinet Network Composition

The `Hinet` class composes multiple `INV_block` instances into a deep invertible network. It manages the sequential application of blocks in forward mode and their reverse application in backward mode.

### Network Structure

```mermaid
graph TB
    subgraph "Hinet Forward Pass (rev=False)"
        input_x1["x1: cover signal"]
        input_x2["x2: secret message"]
        
        block0["INV_block[0]<br/>forward"]
        block1["INV_block[1]<br/>forward"] 
        blockN["INV_block[15]<br/>forward"]
        dots1["..."]
        
        output_y1["y1: watermarked cover"]
        output_y2["y2: transformed secret"]
        
        input_x1 --> block0
        input_x2 --> block0
        block0 --> block1
        block1 --> dots1
        dots1 --> blockN
        blockN --> output_y1
        blockN --> output_y2
    end
    
    subgraph "Hinet Reverse Pass (rev=True)"
        input_y1_r["y1: watermarked signal"]
        input_y2_r["y2: encoded data"]
        
        blockN_r["INV_block[15]<br/>reverse"]
        block1_r["INV_block[1]<br/>reverse"]
        block0_r["INV_block[0]<br/>reverse"]
        dots2["..."]
        
        output_x1_r["x1: recovered cover"]
        output_x2_r["x2: recovered secret"]
        
        input_y1_r --> blockN_r
        input_y2_r --> blockN_r
        blockN_r --> dots2
        dots2 --> block1_r
        block1_r --> block0_r
        block0_r --> output_x1_r
        block0_r --> output_x2_r
    end
```

The network processes blocks sequentially in forward mode (`self.inv_blocks`) and in reverse order during backward mode (`reversed(self.inv_blocks)`). This ensures proper invertibility across the entire network depth.

Sources: [src/wavmark/models/hinet.py:11-20]()

### Default Configuration

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `in_channel` | int | 2 | Channel dimension for processing frequency domain data |
| `num_layers` | int | 16 | Number of invertible blocks in the network |

The default configuration creates 16 `INV_block` instances, each processing 2-channel input representing the real and imaginary components of STFT frequency domain data.

Sources: [src/wavmark/models/hinet.py:7-9]()

## Integration Points

The `Hinet` invertible network integrates with the broader WavMark system through the main `Model` class, where it processes STFT-transformed audio data alongside watermark embeddings. The `rev` parameter controls whether the network operates in encoding mode (embedding watermarks) or decoding mode (extracting watermarks).

The bidirectional capability of the invertible architecture enables the same network weights to be used for both watermark embedding and extraction, which is a key efficiency advantage of the WavMark system design.

Sources: [src/wavmark/models/hinet.py:11-20](), [src/wavmark/models/invblock.py:21-36]()

---

# Page: Network Components

# Network Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/wavmark/models/module_util.py](src/wavmark/models/module_util.py)
- [src/wavmark/models/rrdb_denselayer.py](src/wavmark/models/rrdb_denselayer.py)

</details>



This document describes the fundamental building blocks and utility functions that compose the neural network layers in WavMark. These components provide the basic computational primitives used throughout the invertible neural network architecture.

For information about the higher-level neural network model structure, see [Neural Network Model](#4.1). For details on how these components are assembled into invertible networks, see [Invertible Networks](#4.2).

## Weight Initialization

The WavMark system uses specialized weight initialization strategies to ensure proper gradient flow and training stability across different layer types.

### Initialization Function

The `initialize_weights()` function provides unified weight initialization for different layer types:

```mermaid
graph TD
    subgraph "initialize_weights Function"
        INPUT["net_l: List[nn.Module]"] --> CHECK{"isinstance(net_l, list)"}
        CHECK -->|No| WRAP["net_l = [net_l]"]
        CHECK -->|Yes| ITERATE
        WRAP --> ITERATE["for net in net_l"]
        
        ITERATE --> MODULES["for m in net.modules()"]
        MODULES --> CONV2D{"isinstance(m, nn.Conv2d)"}
        MODULES --> LINEAR{"isinstance(m, nn.Linear)"}
        MODULES --> BATCHNORM{"isinstance(m, nn.BatchNorm2d)"}
        
        CONV2D -->|Yes| CONV_INIT["init.kaiming_normal_(m.weight)<br/>m.weight.data *= scale<br/>m.bias.data.zero_()"]
        LINEAR -->|Yes| LINEAR_INIT["init.kaiming_normal_(m.weight)<br/>m.weight.data *= scale<br/>m.bias.data.zero_()"]
        BATCHNORM -->|Yes| BN_INIT["init.constant_(m.weight, 1)<br/>init.constant_(m.bias.data, 0.0)"]
    end
```

Sources: [src/wavmark/models/module_util.py:7-24]()

### Supported Layer Types

| Layer Type | Initialization Method | Scale Factor | Bias Handling |
|------------|----------------------|--------------|---------------|
| `nn.Conv2d` | Kaiming Normal (fan_in) | Applied to weights | Zero initialization |
| `nn.Linear` | Kaiming Normal (fan_in) | Applied to weights | Zero initialization |
| `nn.BatchNorm2d` | Constant (weight=1) | Not applicable | Zero initialization |

## Residual Blocks

The `ResidualBlock_noBN` class implements residual connections without batch normalization, following the standard residual block pattern.

### ResidualBlock_noBN Architecture

```mermaid
graph LR
    subgraph "ResidualBlock_noBN"
        INPUT["x: Input Tensor"] --> IDENTITY["identity = x"]
        INPUT --> CONV1["conv1: Conv2d(nf, nf, 3, 1, 1)"]
        CONV1 --> RELU["F.relu(inplace=True)"]
        RELU --> CONV2["conv2: Conv2d(nf, nf, 3, 1, 1)"]
        CONV2 --> ADD["identity + out"]
        IDENTITY --> ADD
        ADD --> OUTPUT["Return: Tensor"]
    end
```

Sources: [src/wavmark/models/module_util.py:34-52]()

### Key Features

- **No Batch Normalization**: Simplified residual block without BN layers
- **Default Channels**: 64 feature channels (`nf=64`)
- **Kernel Size**: 3x3 convolutions with padding=1
- **Initialization**: Uses 0.1 scale factor for residual connections

## Dense Layers

The `ResidualDenseBlock_out` class implements dense connections with progressive feature accumulation.

### ResidualDenseBlock_out Architecture

```mermaid
graph TD
    subgraph "ResidualDenseBlock_out"
        INPUT["x: Input (in_channel)"] --> CONV1["conv1: Conv2d(in_channel, 32, 3, 1, 1)"]
        CONV1 --> LRELU1["LeakyReLU"]
        LRELU1 --> X1["x1: 32 channels"]
        
        INPUT --> CAT1["torch.cat((x, x1), 1)"]
        X1 --> CAT1
        CAT1 --> CONV2["conv2: Conv2d(in_channel + 32, 32, 3, 1, 1)"]
        CONV2 --> LRELU2["LeakyReLU"]
        LRELU2 --> X2["x2: 32 channels"]
        
        INPUT --> CAT2["torch.cat((x, x1, x2), 1)"]
        X1 --> CAT2
        X2 --> CAT2
        CAT2 --> CONV3["conv3: Conv2d(in_channel + 64, 32, 3, 1, 1)"]
        CONV3 --> LRELU3["LeakyReLU"]
        LRELU3 --> X3["x3: 32 channels"]
        
        INPUT --> CAT3["torch.cat((x, x1, x2, x3), 1)"]
        X1 --> CAT3
        X2 --> CAT3
        X3 --> CAT3
        CAT3 --> CONV4["conv4: Conv2d(in_channel + 96, 32, 3, 1, 1)"]
        CONV4 --> LRELU4["LeakyReLU"]
        LRELU4 --> X4["x4: 32 channels"]
        
        INPUT --> CAT4["torch.cat((x, x1, x2, x3, x4), 1)"]
        X1 --> CAT4
        X2 --> CAT4
        X3 --> CAT4
        X4 --> CAT4
        CAT4 --> CONV5["conv5: Conv2d(in_channel + 128, out_channel, 3, 1, 1)"]
        CONV5 --> OUTPUT["Return: out_channel"]
    end
```

Sources: [src/wavmark/models/rrdb_denselayer.py:7-25]()

### Dense Connection Pattern

The block follows a specific pattern where each layer receives inputs from all previous layers:

| Layer | Input Channels | Output Channels | Concatenation Pattern |
|-------|---------------|-----------------|----------------------|
| conv1 | `in_channel` | 32 | `x` |
| conv2 | `in_channel + 32` | 32 | `(x, x1)` |
| conv3 | `in_channel + 64` | 32 | `(x, x1, x2)` |
| conv4 | `in_channel + 96` | 32 | `(x, x1, x2, x3)` |
| conv5 | `in_channel + 128` | `out_channel` | `(x, x1, x2, x3, x4)` |

## Layer Construction Utilities

### make_layer Function

The `make_layer()` function provides a convenient way to create sequences of identical blocks:

```mermaid
graph LR
    subgraph "make_layer Function"
        INPUT_BLOCK["block: Callable"] --> LOOP["for _ in range(n_layers)"]
        INPUT_LAYERS["n_layers: int"] --> LOOP
        LOOP --> APPEND["layers.append(block())"]
        APPEND --> SEQUENTIAL["nn.Sequential(*layers)"]
        SEQUENTIAL --> OUTPUT["Return: nn.Sequential"]
    end
```

Sources: [src/wavmark/models/module_util.py:27-31]()

This utility is commonly used to create stacks of identical residual or dense blocks.

## Specialized Utilities

### Flow Warp Function

The `flow_warp()` function provides optical flow-based tensor warping capabilities:

```mermaid
graph TD
    subgraph "flow_warp Function"
        INPUT_X["x: Tensor (N, C, H, W)"] --> ASSERT["assert x.size()[-2:] == flow.size()[1:3]"]
        INPUT_FLOW["flow: Tensor (N, H, W, 2)"] --> PERMUTE["flow.permute(0,2,3,1)"]
        PERMUTE --> ASSERT
        
        ASSERT --> MESHGRID["torch.meshgrid(torch.arange(0, H), torch.arange(0, W))"]
        MESHGRID --> GRID["grid = torch.stack((grid_x, grid_y), 2)"]
        GRID --> VGRID["vgrid = grid + flow"]
        VGRID --> SCALE["Scale grid to [-1,1]"]
        SCALE --> SAMPLE["F.grid_sample(x, vgrid_scaled, mode, padding_mode)"]
        SAMPLE --> OUTPUT["Return: warped tensor"]
    end
```

Sources: [src/wavmark/models/module_util.py:55-78]()

#### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `x` | `Tensor` | Input tensor with shape `(N, C, H, W)` |
| `flow` | `Tensor` | Flow field with shape `(N, H, W, 2)` |
| `interp_mode` | `str` | Interpolation mode: `'nearest'` or `'bilinear'` |
| `padding_mode` | `str` | Padding mode: `'zeros'`, `'border'`, or `'reflection'` |

## Component Integration

These network components integrate into the larger WavMark architecture through a hierarchical composition pattern:

```mermaid
graph TB
    subgraph "Component Hierarchy"
        UTILS["module_util Functions"] --> BLOCKS["ResidualBlock_noBN<br/>ResidualDenseBlock_out"]
        BLOCKS --> LAYERS["make_layer(block, n_layers)"]
        LAYERS --> HINET["Hinet Architecture"]
        HINET --> MODEL["my_model.Model"]
    end
    
    subgraph "Initialization Flow"
        LAYER_CREATION["Layer Creation"] --> WEIGHT_INIT["initialize_weights()"]
        WEIGHT_INIT --> TRAINING_READY["Training Ready"]
    end
```

Sources: [src/wavmark/models/module_util.py:7-78](), [src/wavmark/models/rrdb_denselayer.py:7-25]()

These components provide the fundamental building blocks for constructing the complex invertible neural network architecture that enables WavMark's bidirectional watermarking capabilities.

---

# Page: Watermarking Process

# Watermarking Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/wavmark/utils/wm_add_util.py](src/wavmark/utils/wm_add_util.py)
- [src/wavmark/utils/wm_decode_util.py](src/wavmark/utils/wm_decode_util.py)

</details>



This document provides a comprehensive overview of the watermarking process in WavMark, covering how audio signals are embedded with watermarks and how those watermarks are subsequently extracted. The watermarking process consists of two main phases: encoding (embedding watermarks into audio) and decoding (extracting watermarks from audio).

For detailed information about specific aspects of the watermarking process, see [Watermark Encoding](#5.1), [Watermark Decoding](#5.2), and [Quality Metrics](#5.3). For the underlying neural network architecture that powers this process, see [Core Architecture](#4).

## Overview

WavMark implements a neural network-based audio watermarking system that embeds imperceptible digital signatures into audio signals. The system uses a 32-bit watermark structure consisting of a 16-bit fixed pattern for detection and a 16-bit user payload.

### Watermark Structure

The watermarking process operates on a 32-bit message structure:

| Component | Size | Purpose |
|-----------|------|---------|
| Fixed Pattern | 16 bits | Watermark detection and validation |
| User Payload | 16 bits | User-defined data |

### Processing Pipeline

```mermaid
flowchart TD
    subgraph "Input"
        AudioIn["Audio Signal<br/>(16kHz mono)"]
        PayloadIn["User Payload<br/>(16 bits)"]
    end
    
    subgraph "Watermark Construction"
        FixedPattern["fix_pattern<br/>(96-bit sequence)"]
        Combine["Combine Pattern + Payload<br/>(32-bit watermark)"]
    end
    
    subgraph "Encoding Process"
        ChunkSplit["add_watermark()<br/>Split into chunks"]
        SNRCheck["encode_trunck_with_snr_check()<br/>Quality control"]
        NeuralEncode["encode_trunck()<br/>Neural encoding"]
    end
    
    subgraph "Decoding Process"
        SlidingWindow["extract_watermark_v3_batch()<br/>Sliding window detection"]
        BatchDecode["decode_trunck()<br/>Batch neural decoding"]
        PatternValidation["Pattern validation<br/>BER calculation"]
    end
    
    subgraph "Output"
        WatermarkedAudio["Watermarked Audio"]
        ExtractedPayload["Extracted Payload"]
        QualityMetrics["Quality Metrics<br/>(SNR, BER, similarity)"]
    end
    
    AudioIn --> ChunkSplit
    PayloadIn --> Combine
    FixedPattern --> Combine
    Combine --> SNRCheck
    ChunkSplit --> SNRCheck
    SNRCheck --> NeuralEncode
    NeuralEncode --> WatermarkedAudio
    
    WatermarkedAudio --> SlidingWindow
    SlidingWindow --> BatchDecode
    BatchDecode --> PatternValidation
    PatternValidation --> ExtractedPayload
    PatternValidation --> QualityMetrics
```

**Sources:** [src/wavmark/utils/wm_add_util.py:16-63](), [src/wavmark/utils/wm_decode_util.py:17-72]()

## Watermark Bit Pattern

The system uses a predefined 96-bit sequence as the fixed pattern for watermark detection:

### Fixed Pattern Structure

```mermaid
graph TD
    subgraph "fix_pattern (96 bits)"
        Pattern["[1,1,1,1,0,0,1,0,0,1,1,1,0,1,1,0,...]<br/>Non-periodic sequence<br/>Avoids all-zeros/all-ones"]
    end
    
    subgraph "Watermark Message (32 bits)"
        Start16["Start Pattern<br/>(first 16 bits of fix_pattern)"]
        Payload16["User Payload<br/>(16 bits user data)"]
    end
    
    Pattern --> Start16
    Start16 --> Payload16
```

The fixed pattern is specifically designed to avoid periodic sequences, all-zeros, or all-ones patterns, which would degrade decoding performance.

**Sources:** [src/wavmark/utils/wm_add_util.py:9-13]()

## Encoding Process Flow

The encoding process divides audio into overlapping chunks and embeds watermarks with quality control:

### Chunk-Based Processing

```mermaid
flowchart TD
    subgraph "Audio Segmentation"
        AudioData["Input Audio Data"]
        ChunkSize["chunk_size = num_point + shift_range"]
        Segments["num_segments = len(data) / chunk_size"]
    end
    
    subgraph "Per-Chunk Processing"
        ChunkSplit["current_chunk[0:num_point]<br/>Watermark area"]
        ShiftArea["current_chunk[num_point:]<br/>Shift area (unchanged)"]
        EncodeWithSNR["encode_trunck_with_snr_check()<br/>SNR quality control"]
        Concatenate["Concatenate watermarked + shift areas"]
    end
    
    subgraph "Quality Control Loop"
        InitialEncode["encode_trunck()"]
        SNRMeasure["metric_util.signal_noise_ratio()"]
        SNRDecision{"SNR within<br/>min_snr to max_snr?"}
        IterativeEncode["Re-encode if SNR too high<br/>(max 10 iterations)"]
    end
    
    AudioData --> ChunkSize
    ChunkSize --> Segments
    Segments --> ChunkSplit
    ChunkSplit --> EncodeWithSNR
    EncodeWithSNR --> InitialEncode
    InitialEncode --> SNRMeasure
    SNRMeasure --> SNRDecision
    SNRDecision -->|"SNR too high"| IterativeEncode
    IterativeEncode --> InitialEncode
    SNRDecision -->|"SNR acceptable"| Concatenate
    ChunkSplit --> ShiftArea
    ShiftArea --> Concatenate
```

**Sources:** [src/wavmark/utils/wm_add_util.py:16-84]()

## Decoding Process Flow

The decoding process uses a sliding window approach with batch processing for efficient watermark extraction:

### Sliding Window Detection

```mermaid
flowchart TD
    subgraph "Detection Setup"
        InputAudio["Watermarked Audio"]
        ShiftStep["shift_step = shift_range × num_point × shift_range_p"]
        DetectionPoints["total_detect_points = [0, shift_step, 2×shift_step, ...]"]
    end
    
    subgraph "Batch Processing"
        BatchConstruct["Construct batches<br/>(batch_size = 10)"]
        BatchDecode["model.decode(signal_batch)<br/>Neural decoding"]
        ThresholdApply["(decoded >= 0.5).int()<br/>Binary thresholding"]
    end
    
    subgraph "Pattern Validation"
        PatternExtract["decoded_start_bit = bit_array[0:16]"]
        BERCalculation["ber_start_bit = 1 - mean(start_bit == decoded_start_bit)"]
        ExactMatch{"ber_start_bit == 0<br/>(exact match)?"}
        ResultAccumulate["Accumulate valid results"]
    end
    
    subgraph "Result Aggregation"
        FilterResults["Filter results with sim ≈ 1.0"]
        MeanResult["mean_result = (mean(results) >= 0.5).astype(int)"]
        FinalOutput["Final watermark + confidence info"]
    end
    
    InputAudio --> ShiftStep
    ShiftStep --> DetectionPoints
    DetectionPoints --> BatchConstruct
    BatchConstruct --> BatchDecode
    BatchDecode --> ThresholdApply
    ThresholdApply --> PatternExtract
    PatternExtract --> BERCalculation
    BERCalculation --> ExactMatch
    ExactMatch -->|"Yes"| ResultAccumulate
    ExactMatch -->|"No"| BatchConstruct
    ResultAccumulate --> FilterResults
    FilterResults --> MeanResult
    MeanResult --> FinalOutput
```

**Sources:** [src/wavmark/utils/wm_decode_util.py:17-72]()

## Key Parameters and Configuration

### Encoding Parameters

| Parameter | Purpose | Typical Value |
|-----------|---------|---------------|
| `num_point` | Watermark segment length | 1000-16000 samples |
| `shift_range` | Overlap ratio | 0.1-0.5 (10%-50%) |
| `min_snr` | Minimum acceptable SNR | 20 dB |
| `max_snr` | Maximum acceptable SNR | 38 dB |
| `chunk_size` | Processing chunk size | `num_point + int(num_point * shift_range)` |

### Decoding Parameters

| Parameter | Purpose | Typical Value |
|-----------|---------|---------------|
| `shift_range_p` | Detection step ratio | 0.5 (50% of shift_range) |
| `batch_size` | Batch processing size | 10 segments |
| `start_bit` | Fixed pattern for validation | First 16 bits of `fix_pattern` |

**Sources:** [src/wavmark/utils/wm_add_util.py:16-19](), [src/wavmark/utils/wm_decode_util.py:17-22]()

## Processing Statistics and Monitoring

Both encoding and decoding processes provide detailed statistics for monitoring and quality assessment:

### Encoding Statistics

- `time_cost`: Total processing time
- `encoded_sections`: Number of successfully encoded chunks
- `skip_sections`: Number of chunks skipped due to low SNR

### Decoding Statistics

- `time_cost`: Total detection time
- `results`: List of detection candidates with:
  - `sim`: Similarity score (1 - BER)
  - `num_equal_bits`: Number of matching bits
  - `start_position`: Sample position in audio
  - `start_time_position`: Time position in seconds

**Sources:** [src/wavmark/utils/wm_add_util.py:58-63](), [src/wavmark/utils/wm_decode_util.py:62-72]()

---

# Page: Watermark Encoding

# Watermark Encoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/wavmark/utils/metric_util.py](src/wavmark/utils/metric_util.py)
- [src/wavmark/utils/wm_add_util.py](src/wavmark/utils/wm_add_util.py)

</details>



This document covers the watermark encoding process in WavMark, which embeds digital watermarks into audio signals using neural network-based transformations. The encoding process transforms input audio and payload data into watermarked audio while maintaining perceptual quality through SNR control mechanisms.

For information about the decoding process, see [Watermark Decoding](#5.2). For details about the underlying neural network architecture, see [Neural Network Model](#4.1).

## Watermark Structure

WavMark uses a 32-bit watermark structure composed of two distinct components:

| Component | Size | Purpose | Source |
|-----------|------|---------|--------|
| Fixed Pattern | 16 bits | Watermark detection and validation | `fix_pattern` constant |
| User Payload | 16 bits | Custom data to embed | User input |

The fixed pattern is a carefully designed 96-bit sequence that avoids problematic patterns like all-zeros, all-ones, or periodic sequences that would degrade decoding performance.

```mermaid
graph LR
    subgraph "Watermark Construction"
        PAYLOAD["User Payload<br/>(16 bits)"]
        PATTERN["fix_pattern<br/>(16 bits)"]
        WATERMARK["Complete Watermark<br/>(32 bits)"]
    end
    
    PAYLOAD --> WATERMARK
    PATTERN --> WATERMARK
    
    subgraph "Pattern Definition"
        PATTERN_CONST["fix_pattern = [1,1,1,1,0,0,1,0,...]<br/>96-bit sequence"]
        PATTERN_CONST --> PATTERN
    end
```

**Sources:** [src/wavmark/utils/wm_add_util.py:9-13]()

## Encoding Process Overview

The encoding process transforms audio signals through a multi-stage pipeline that combines chunked processing with neural network-based watermark embedding:

```mermaid
flowchart TD
    subgraph "Input Processing"
        AUDIO_IN["Audio Signal<br/>(numpy array)"]
        PAYLOAD_IN["User Payload<br/>(16-bit integer)"]
        WATERMARK_BITS["bit_arr<br/>(32-bit array)"]
    end
    
    subgraph "add_watermark Function"
        CHUNK_CALC["Calculate chunk_size<br/>num_point + shift_range"]
        SEGMENT_CALC["Calculate num_segments<br/>len(data) / chunk_size"]
        PROCESS_LOOP["Process each segment<br/>with encode_trunck_with_snr_check"]
    end
    
    subgraph "Per-Chunk Processing"
        EXTRACT_CHUNK["Extract current_chunk<br/>from audio data"]
        SPLIT_AREAS["Split into cover_area<br/>and shift_area"]
        ENCODE_CHUNK["encode_trunck_with_snr_check<br/>with SNR validation"]
        RECONSTRUCT["Concatenate watermarked<br/>and shift areas"]
    end
    
    subgraph "Output Assembly"
        COLLECT_CHUNKS["Collect all output_chunks"]
        FINAL_CONCAT["np.concatenate<br/>all chunks"]
        RETURN_INFO["Return reconstructed_array<br/>+ encoding info"]
    end
    
    AUDIO_IN --> CHUNK_CALC
    PAYLOAD_IN --> WATERMARK_BITS
    CHUNK_CALC --> SEGMENT_CALC
    SEGMENT_CALC --> PROCESS_LOOP
    PROCESS_LOOP --> EXTRACT_CHUNK
    EXTRACT_CHUNK --> SPLIT_AREAS
    SPLIT_AREAS --> ENCODE_CHUNK
    ENCODE_CHUNK --> RECONSTRUCT
    RECONSTRUCT --> COLLECT_CHUNKS
    COLLECT_CHUNKS --> FINAL_CONCAT
    FINAL_CONCAT --> RETURN_INFO
```

**Sources:** [src/wavmark/utils/wm_add_util.py:16-63]()

## Chunked Processing Architecture

The encoding system processes audio in overlapping chunks to handle arbitrary-length audio files efficiently:

```mermaid
graph TB
    subgraph "Audio Segmentation"
        AUDIO_LENGTH["Audio Length<br/>(total samples)"]
        CHUNK_SIZE["chunk_size = num_point + shift_range"]
        NUM_SEGMENTS["num_segments = len(data) / chunk_size"]
        REMAINDER["len_remain = remaining samples"]
    end
    
    subgraph "Chunk Structure"
        CHUNK_i["Chunk i"]
        COVER_AREA["current_chunk_cover_area<br/>[0:num_point]"]
        SHIFT_AREA["current_chunk_shift_area<br/>[num_point:]"]
    end
    
    subgraph "Processing Loop"
        LOOP_START["for i in range(num_segments)"]
        EXTRACT["start_point = i * chunk_size<br/>current_chunk = data[start:start+chunk_size]"]
        PROCESS["encode_trunck_with_snr_check<br/>(cover_area, bit_arr)"]
        COMBINE["np.concatenate([watermarked, shift_area])"]
        COLLECT["output_chunks.append(output)"]
    end
    
    AUDIO_LENGTH --> CHUNK_SIZE
    CHUNK_SIZE --> NUM_SEGMENTS
    CHUNK_i --> COVER_AREA
    CHUNK_i --> SHIFT_AREA
    LOOP_START --> EXTRACT
    EXTRACT --> PROCESS
    PROCESS --> COMBINE
    COMBINE --> COLLECT
```

**Sources:** [src/wavmark/utils/wm_add_util.py:19-52]()

## Quality Control and SNR Management

The encoding process implements adaptive SNR control to ensure watermark quality while maintaining audio fidelity:

```mermaid
flowchart TD
    subgraph "encode_trunck_with_snr_check Function"
        INIT["Initialize:<br/>signal_for_encode = signal<br/>encode_times = 0"]
        ENCODE_LOOP["while True:<br/>encode_times += 1"]
        NEURAL_ENCODE["signal_wmd = encode_trunck<br/>(signal_for_encode, wm, device, model)"]
        CALC_SNR["snr = metric_util.signal_noise_ratio<br/>(signal, signal_wmd)"]
    end
    
    subgraph "SNR Decision Logic"
        FIRST_CHECK{"encode_times == 1<br/>and snr < min_snr?"}
        SKIP_SECTION["return signal, 'skip'"]
        QUALITY_CHECK{"snr < max_snr?"}
        RETURN_SUCCESS["return signal_wmd, encode_times"]
        ITERATE_SIGNAL["signal_for_encode = signal_wmd"]
        MAX_ATTEMPTS{"encode_times > 10?"}
        FORCE_RETURN["return signal_wmd, encode_times"]
    end
    
    INIT --> ENCODE_LOOP
    ENCODE_LOOP --> NEURAL_ENCODE
    NEURAL_ENCODE --> CALC_SNR
    CALC_SNR --> FIRST_CHECK
    FIRST_CHECK -->|Yes| SKIP_SECTION
    FIRST_CHECK -->|No| QUALITY_CHECK
    QUALITY_CHECK -->|Yes| RETURN_SUCCESS
    QUALITY_CHECK -->|No| ITERATE_SIGNAL
    ITERATE_SIGNAL --> MAX_ATTEMPTS
    MAX_ATTEMPTS -->|Yes| FORCE_RETURN
    MAX_ATTEMPTS -->|No| ENCODE_LOOP
```

**Sources:** [src/wavmark/utils/wm_add_util.py:66-84]()

## Neural Network Integration

The core encoding operation interfaces with the neural network model through a streamlined tensor processing pipeline:

```mermaid
graph LR
    subgraph "encode_trunck Function"
        INPUT_PREP["Convert to tensors:<br/>signal = torch.FloatTensor(trunck)<br/>message = torch.FloatTensor(wm)"]
        DEVICE_MOVE["Move to device:<br/>.to(device)[None]"]
        MODEL_ENCODE["signal_wmd_tensor = model.encode<br/>(signal, message)"]
        OUTPUT_CONV["signal_wmd = tensor.detach()<br/>.cpu().numpy().squeeze()"]
    end
    
    subgraph "Model Interface"
        MODEL_ENCODE_METHOD["model.encode()<br/>Neural network forward pass"]
        STFT_PROCESS["STFT transformation"]
        HINET_PROCESS["Hinet invertible network"]
        ISTFT_PROCESS["ISTFT reconstruction"]
    end
    
    INPUT_PREP --> DEVICE_MOVE
    DEVICE_MOVE --> MODEL_ENCODE
    MODEL_ENCODE --> OUTPUT_CONV
    MODEL_ENCODE --> MODEL_ENCODE_METHOD
    MODEL_ENCODE_METHOD --> STFT_PROCESS
    STFT_PROCESS --> HINET_PROCESS
    HINET_PROCESS --> ISTFT_PROCESS
```

**Sources:** [src/wavmark/utils/wm_add_util.py:86-92]()

## Encoding Performance Metrics

The encoding process tracks several performance indicators returned in the `info` dictionary:

| Metric | Description | Source |
|--------|-------------|--------|
| `time_cost` | Total encoding time in seconds | `time.time()` difference |
| `encoded_sections` | Number of successfully encoded chunks | Counter in processing loop |
| `skip_sections` | Number of chunks skipped due to low SNR | Counter for skipped chunks |

These metrics provide insight into encoding efficiency and quality control effectiveness.

**Sources:** [src/wavmark/utils/wm_add_util.py:58-62]()

## SNR Calculation

The Signal-to-Noise Ratio calculation compares the original and watermarked audio to quantify the perceptual impact:

```mermaid
graph TD
    subgraph "signal_noise_ratio Function"
        LENGTH_CHECK["to_equal_length<br/>(original, signal_watermarked)"]
        NOISE_CALC["noise_strength = np.sum<br/>((original - signal_watermarked) ** 2)"]
        SIGNAL_CALC["signal_strength = np.sum<br/>(original ** 2)"]
        RATIO_CALC["ratio = signal_strength / noise_strength"]
        DB_CONV["SNR = 10 * np.log10(ratio)"]
    end
    
    subgraph "Edge Case Handling"
        ZERO_CHECK{"noise_strength == 0?"}
        RETURN_INF["return np.inf"]
        MIN_RATIO["ratio = max(1e-10, ratio)"]
    end
    
    LENGTH_CHECK --> NOISE_CALC
    NOISE_CALC --> ZERO_CHECK
    ZERO_CHECK -->|Yes| RETURN_INF
    ZERO_CHECK -->|No| SIGNAL_CALC
    SIGNAL_CALC --> RATIO_CALC
    RATIO_CALC --> MIN_RATIO
    MIN_RATIO --> DB_CONV
```

**Sources:** [src/wavmark/utils/metric_util.py:22-30]()

---

# Page: Watermark Decoding

# Watermark Decoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/wavmark/utils/metric_util.py](src/wavmark/utils/metric_util.py)
- [src/wavmark/utils/wm_decode_util.py](src/wavmark/utils/wm_decode_util.py)

</details>



This document covers the watermark decoding process in WavMark, which extracts embedded watermarks from audio signals using neural network-based detection. The decoding process involves sliding window detection, batch processing, and validation against a fixed pattern to recover the original payload.

For information about the watermark embedding process, see [Watermark Encoding](#5.1). For details on quality assessment metrics used during decoding, see [Quality Metrics](#5.3).

## Process Overview

The watermark decoding process operates by scanning through audio data using a sliding window approach, applying neural network decoding to each window, and validating results against a known pattern. The system uses batch processing to improve efficiency and implements robust validation to ensure accurate payload extraction.

### Decoding Architecture

```mermaid
graph TB
    subgraph "Input"
        AUDIO["Watermarked Audio"]
        PARAMS["Decoding Parameters"]
    end
    
    subgraph "Detection Process"
        SLIDING["Sliding Window Detection"]
        BATCH["Batch Construction"]
        NEURAL["Neural Network Decoding"]
    end
    
    subgraph "Validation"
        PATTERN["Pattern Matching"]
        BER["BER Calculation"]
        FILTER["Result Filtering"]
    end
    
    subgraph "Output"
        PAYLOAD["Extracted Payload"]
        METADATA["Detection Metadata"]
    end
    
    AUDIO --> SLIDING
    PARAMS --> SLIDING
    SLIDING --> BATCH
    BATCH --> NEURAL
    NEURAL --> PATTERN
    PATTERN --> BER
    BER --> FILTER
    FILTER --> PAYLOAD
    FILTER --> METADATA
```

Sources: [src/wavmark/utils/wm_decode_util.py:17-72]()

## Sliding Window Detection

The decoding process uses a sliding window approach to systematically scan through the audio data. The window size is determined by the `num_point` parameter, and the step size is calculated based on the `shift_range` and `shift_range_p` parameters.

### Window Configuration

| Parameter | Purpose | Calculation |
|-----------|---------|-------------|
| `num_point` | Window size in samples | Fixed model parameter |
| `shift_range` | Detection range factor | Model configuration |
| `shift_range_p` | Step size factor | Default 0.5 |
| `shift_step` | Actual step size | `shift_range * num_point * shift_range_p` |

The total number of detection points is calculated as:
```
total_detections = (len(data) - num_point) // shift_step
```

Sources: [src/wavmark/utils/wm_decode_util.py:21-27]()

## Batch Processing

To improve efficiency, the decoding process groups multiple detection windows into batches for simultaneous neural network processing. The batch size is configurable and defaults to 10 windows per batch.

### Batch Decoding Flow

```mermaid
graph LR
    subgraph "extract_watermark_v3_batch"
        SETUP["Setup Detection Points"]
        BATCHING["Construct Batches"]
        DECODE["model.decode()"]
        VALIDATE["Pattern Validation"]
        AGGREGATE["Result Aggregation"]
    end
    
    subgraph "Helper Functions"
        TRUNCK["decode_trunck()"]
    end
    
    SETUP --> BATCHING
    BATCHING --> DECODE
    DECODE --> VALIDATE
    VALIDATE --> AGGREGATE
    DECODE -.-> TRUNCK
```

The batch processing logic:

1. **Batch Construction**: Groups detection points into batches of configurable size
2. **Neural Decoding**: Applies `model.decode()` to each batch simultaneously
3. **Threshold Application**: Converts continuous outputs to binary using 0.5 threshold
4. **Individual Validation**: Validates each result against the start pattern

Sources: [src/wavmark/utils/wm_decode_util.py:29-44]()

## Pattern Validation

Each decoded result undergoes validation against a known start pattern to ensure detection accuracy. The validation process calculates the bit error rate (BER) between the decoded start bits and the expected pattern.

### Validation Process

```mermaid
graph TB
    subgraph "Pattern Validation"
        EXTRACT["Extract Start Bits"]
        COMPARE["Compare with Pattern"]
        BER_CALC["Calculate BER"]
        FILTER["Filter Results"]
    end
    
    subgraph "Quality Metrics"
        EXACT["Exact Match Check"]
        SIM["Similarity Score"]
        EQUAL["Equal Bits Count"]
    end
    
    EXTRACT --> COMPARE
    COMPARE --> BER_CALC
    BER_CALC --> FILTER
    FILTER --> EXACT
    EXACT --> SIM
    SIM --> EQUAL
```

The validation criteria:
- **Exact Match**: Only results with BER = 0 (perfect match) are accepted
- **Similarity Score**: `sim = 1 - ber_start_bit`
- **Equal Bits Count**: Number of matching bits in the start pattern

Sources: [src/wavmark/utils/wm_decode_util.py:46-57]()

## Result Aggregation

When multiple valid detections are found, the system aggregates them to produce a final result. This involves averaging the decoded bits across all valid detections and applying a threshold to produce the final binary output.

### Aggregation Strategy

The aggregation process:

1. **Filter Valid Results**: Select only results with perfect start pattern match
2. **Extract Messages**: Collect all valid decoded messages
3. **Average Bits**: Calculate mean value for each bit position
4. **Apply Threshold**: Convert averages to binary using 0.5 threshold

```python
results_1 = [i["msg"] for i in results if np.isclose(i["sim"], 1.0)]
mean_result = (np.array(results_1).mean(axis=0) >= 0.5).astype(int)
```

Sources: [src/wavmark/utils/wm_decode_util.py:70-72]()

## Quality Assessment

The decoding process incorporates quality assessment metrics to evaluate the reliability of extracted watermarks. These metrics help determine the confidence level of the decoded results.

### Bit Error Rate (BER)

The BER calculation compares decoded watermark bits against expected values using a configurable threshold:

```mermaid
graph LR
    subgraph "calc_ber Function"
        INPUT["Decoded Tensor"]
        THRESHOLD["Apply Threshold >= 0.5"]
        COMPARE["Compare with Expected"]
        BER["Calculate BER"]
    end
    
    INPUT --> THRESHOLD
    THRESHOLD --> COMPARE
    COMPARE --> BER
```

The BER formula:
```
BER = 1 - mean(decoded_binary == expected_binary)
```

Sources: [src/wavmark/utils/metric_util.py:5-9]()

## Performance Considerations

The decoding process includes several performance optimizations:

### Efficiency Features

| Feature | Implementation | Benefit |
|---------|---------------|---------|
| Batch Processing | Process multiple windows simultaneously | Reduces GPU overhead |
| Early Termination | Skip windows with no valid start pattern | Saves computation |
| Progress Tracking | Optional `tqdm` progress bars | User feedback |
| Memory Management | `torch.no_grad()` context | Reduces memory usage |

### Timing Information

The function returns timing information in the `info` dictionary:
- `time_cost`: Total processing time in seconds
- `results`: Detailed results for each valid detection

Sources: [src/wavmark/utils/wm_decode_util.py:19-20](), [src/wavmark/utils/wm_decode_util.py:34-35](), [src/wavmark/utils/wm_decode_util.py:59-65]()

## Single Chunk Decoding

For processing individual audio chunks, the system provides the `decode_trunck` function, which handles single-window decoding without the sliding window approach.

### Chunk Decoding Process

```mermaid
graph LR
    subgraph "decode_trunck Function"
        CHUNK["Audio Chunk"]
        TENSOR["Convert to Tensor"]
        DECODE["model.decode()"]
        THRESHOLD["Apply Threshold"]
        RESULT["Binary Result"]
    end
    
    CHUNK --> TENSOR
    TENSOR --> DECODE
    DECODE --> THRESHOLD
    THRESHOLD --> RESULT
```

The function:
1. Converts input chunk to PyTorch tensor
2. Applies neural network decoding
3. Applies 0.5 threshold to get binary output
4. Returns decoded message as numpy array

Sources: [src/wavmark/utils/wm_decode_util.py:9-14]()

---

# Page: Quality Metrics

# Quality Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/wavmark/utils/metric_util.py](src/wavmark/utils/metric_util.py)

</details>



This document covers the quality assessment metrics used in WavMark to evaluate watermark imperceptibility and detection accuracy. These metrics are essential for ensuring the watermarked audio maintains high quality while providing reliable watermark detection.

For information about the watermark encoding and decoding processes that these metrics evaluate, see [Watermark Encoding](#5.1) and [Watermark Decoding](#5.2).

## Overview

WavMark employs two primary quality metrics to assess watermarking performance:

- **Signal-to-Noise Ratio (SNR)** - Measures the imperceptibility of the watermark by comparing the original and watermarked audio signals
- **Bit Error Rate (BER)** - Measures the accuracy of watermark detection by comparing encoded and decoded watermark bits

These metrics are implemented in the `metric_util` module and integrated throughout the encoding and decoding processes to ensure quality control.

## Signal-to-Noise Ratio (SNR)

### Purpose and Implementation

SNR quantifies how much the watermarking process affects the original audio signal. Higher SNR values indicate better imperceptibility, with WavMark targeting over 38dB SNR for inaudible watermarks.

```mermaid
flowchart TD
    subgraph "SNR Calculation Process"
        ORIG["original_signal"]
        WM["watermarked_signal"]
        LENGTH["to_equal_length()"]
        NOISE["noise_strength = sum((orig - wm)²)"]
        SIGNAL["signal_strength = sum(orig²)"]
        RATIO["ratio = signal_strength / noise_strength"]
        SNR["SNR = 10 * log10(ratio)"]
    end
    
    ORIG --> LENGTH
    WM --> LENGTH
    LENGTH --> NOISE
    LENGTH --> SIGNAL
    NOISE --> RATIO
    SIGNAL --> RATIO
    RATIO --> SNR
```

The SNR calculation follows this mathematical process:

| Step | Formula | Purpose |
|------|---------|---------|
| Signal Power | `signal_strength = Σ(original²)` | Total energy in original signal |
| Noise Power | `noise_strength = Σ((original - watermarked)²)` | Energy of watermark-induced distortion |
| SNR | `SNR = 10 * log10(signal_strength / noise_strength)` | Ratio in decibels |

### Implementation Details

The core SNR calculation is implemented in `signal_noise_ratio()` with these key features:

- **Length Normalization**: [src/wavmark/utils/metric_util.py:12-19]() ensures both signals have equal length before comparison
- **Zero Noise Handling**: [src/wavmark/utils/metric_util.py:25-26]() returns infinity for identical signals
- **Numerical Stability**: [src/wavmark/utils/metric_util.py:29]() prevents division by zero with minimum ratio threshold

For batch processing, `batch_signal_noise_ratio()` calculates SNR across multiple signal pairs and returns the mean value [src/wavmark/utils/metric_util.py:33-40]().

Sources: [src/wavmark/utils/metric_util.py:22-46](), [README.md:5]()

## Bit Error Rate (BER)

### Purpose and Implementation

BER measures watermark detection accuracy by comparing the original watermark bits with the decoded bits. Lower BER values indicate more accurate detection, with 0% BER representing perfect detection.

```mermaid
flowchart TD
    subgraph "BER Calculation Process"
        DECODED["watermark_decoded_tensor"]
        ORIGINAL["watermark_tensor"]
        THRESH["threshold = 0.5"]
        BIN_DEC["decoded_binary = decoded >= threshold"]
        BIN_ORIG["original_binary = original >= threshold"]
        COMPARE["match = (decoded_binary == original_binary)"]
        BER["BER = 1 - mean(match)"]
    end
    
    DECODED --> BIN_DEC
    ORIGINAL --> BIN_ORIG
    THRESH --> BIN_DEC
    THRESH --> BIN_ORIG
    BIN_DEC --> COMPARE
    BIN_ORIG --> COMPARE
    COMPARE --> BER
```

### Calculation Method

The BER calculation process involves:

1. **Binarization**: Convert floating-point predictions to binary using 0.5 threshold
2. **Comparison**: Element-wise comparison between original and decoded bits
3. **Error Rate**: Calculate percentage of mismatched bits

The implementation in `calc_ber()` [src/wavmark/utils/metric_util.py:5-9]() uses PyTorch tensors for efficient computation:

```python
watermark_decoded_binary = watermark_decoded_tensor >= threshold
watermark_binary = watermark_tensor >= threshold
ber_tensor = 1 - (watermark_decoded_binary == watermark_binary).to(torch.float32).mean()
```

Sources: [src/wavmark/utils/metric_util.py:5-9](), [README.md:45-47]()

## Integration with Watermarking Process

### Quality Control Flow

The metrics are integrated into the watermarking pipeline to ensure quality standards:

```mermaid
graph TB
    subgraph "Encoding Quality Control"
        ENC_INPUT["Audio Input + Payload"]
        ENC_PROCESS["Neural Encoding"]
        SNR_CHECK["SNR Calculation"]
        SNR_PASS{"SNR > Target?"}
        ENC_OUTPUT["Watermarked Audio"]
        ENC_ADJUST["Adjust Parameters"]
    end
    
    subgraph "Decoding Quality Control"
        DEC_INPUT["Watermarked Audio"]
        DEC_PROCESS["Neural Decoding"]
        BER_CALC["BER Calculation"]
        BER_VALID{"BER < Threshold?"}
        DEC_OUTPUT["Extracted Payload"]
        DEC_REJECT["Reject Detection"]
    end
    
    ENC_INPUT --> ENC_PROCESS
    ENC_PROCESS --> SNR_CHECK
    SNR_CHECK --> SNR_PASS
    SNR_PASS -->|Yes| ENC_OUTPUT
    SNR_PASS -->|No| ENC_ADJUST
    ENC_ADJUST --> ENC_PROCESS
    
    DEC_INPUT --> DEC_PROCESS
    DEC_PROCESS --> BER_CALC
    BER_CALC --> BER_VALID
    BER_VALID -->|Yes| DEC_OUTPUT
    BER_VALID -->|No| DEC_REJECT
```

### Usage Examples

The metrics appear in typical usage patterns:

| Context | Metric | Usage |
|---------|--------|-------|
| Encoding Validation | SNR | Verify watermark imperceptibility after encoding |
| Decoding Validation | BER | Assess detection accuracy and reliability |
| Batch Processing | Both | Quality assessment across multiple audio files |
| Parameter Tuning | Both | Optimize encoding parameters for quality/robustness trade-off |

Sources: [README.md:38-47](), Data Flow Architecture diagram

## Quality Targets and Thresholds

### Performance Standards

WavMark establishes specific quality targets based on perceptual and technical requirements:

| Metric | Target Value | Significance |
|--------|-------------|-------------|
| SNR | > 38 dB | Ensures inaudible watermarks |
| BER | < 1% | Reliable watermark detection |
| PESQ | > 4.3 | Perceptual quality assessment |

### Implementation Notes

The `metric_util` module provides utility functions supporting these standards:

- **Length Matching**: `to_equal_length()` handles variable-length audio comparisons
- **Resampling**: `resample_to16k()` ensures consistent 16kHz sampling rate for metrics
- **Batch Processing**: Efficient computation across multiple audio samples

The 16kHz resampling function [src/wavmark/utils/metric_util.py:43-46]() supports metric calculation on audio with different sampling rates by downsampling to the standard rate.

Sources: [README.md:5](), [src/wavmark/utils/metric_util.py:43-46]()

---

# Page: Utilities

# Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/wavmark/utils/file_reader.py](src/wavmark/utils/file_reader.py)
- [src/wavmark/utils/my_parser.py](src/wavmark/utils/my_parser.py)

</details>



## Purpose and Scope

This document covers the utility modules in the WavMark codebase that provide supporting functionality for audio processing, file handling, and development tools. These utilities are located in `src/wavmark/utils/` and serve as foundational components for the main watermarking system.

For information about the core watermarking algorithms that use these utilities, see [Watermarking Process](#5). For details about the main API functions, see [API Reference](#3).

## Overview

The utilities module provides two main categories of functionality:

| Category | Module | Primary Purpose |
|----------|--------|----------------|
| Audio Processing | `file_reader.py` | Audio file I/O, format conversion, preprocessing |
| Development Tools | `my_parser.py` | Command-line argument parsing, configuration management |

These utilities handle the low-level operations that support the neural network-based watermarking pipeline, including audio format standardization and development workflow tools.

## Audio Processing Utilities

### File Format Support and Preprocessing

The `file_reader` module provides comprehensive audio file handling capabilities, supporting multiple formats and ensuring consistent preprocessing for the watermarking pipeline.

#### Audio File Reading Pipeline

```mermaid
flowchart TD
    INPUT["Audio File<br/>(MP3/WAV/FLAC)"] --> CHECK["is_wav_file()"]
    CHECK --> LOAD["Audio Loading"]
    
    subgraph LOAD_PROCESS["Loading Process"]
        MP3["MP3 Files"] --> LIBROSA["librosa.load()"]
        WAV["WAV/FLAC Files"] --> SOUNDFILE["soundfile.read()"]
    end
    
    LOAD --> CHANNEL["Channel Processing"]
    
    subgraph CHANNEL_PROCESS["Channel Processing"]
        MULTI["Multi-channel"] --> MONO["Extract First Channel"]
        SINGLE["Single-channel"] --> KEEP["Keep As-is"]
    end
    
    CHANNEL --> RESAMPLE["Sample Rate Check"]
    
    subgraph RESAMPLE_PROCESS["Resampling"]
        ORIG_SR["Original SR"] --> TARGET_SR["Target SR (16kHz)"]
        TARGET_SR --> RESAMPY["resampy.resample()"]
    end
    
    RESAMPLE --> DURATION["Duration Processing"]
    
    subgraph DURATION_PROCESS["Duration Adjustment"]
        SHORT["Too Short"] --> REPEAT["np.repeat()"]
        LONG["Too Long"] --> TRUNCATE["Truncate"]
        EXACT["Exact Length"] --> PASS["Pass Through"]
    end
    
    DURATION --> OUTPUT["Standardized Audio<br/>(16kHz, Mono)"]
```

**Sources:** [src/wavmark/utils/file_reader.py:1-67]()

#### Key Functions and Parameters

The `read_as_single_channel_16k` function serves as the primary entry point for audio preprocessing:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `audio_file` | str | Path to input audio file |
| `def_sr` | int | Target sample rate (default: 16000) |
| `verbose` | bool | Enable processing warnings |
| `aim_second` | int | Target duration in seconds |

**Sources:** [src/wavmark/utils/file_reader.py:13-52]()

### Audio Format Compatibility

The system handles different audio formats through format-specific loading strategies:

```mermaid
graph LR
    subgraph INPUT_FORMATS["Input Formats"]
        MP3["MP3 Files"]
        WAV["WAV Files"] 
        FLAC["FLAC Files"]
    end
    
    subgraph LOADERS["Format Loaders"]
        LIBROSA_LOADER["librosa.load()"]
        SOUNDFILE_LOADER["soundfile.read()"]
    end
    
    subgraph PROCESSORS["Audio Processors"]
        RESAMPY_PROC["resampy.resample()"]
        CHANNEL_PROC["Channel Extraction"]
        DURATION_PROC["Duration Control"]
    end
    
    subgraph OUTPUT["Standardized Output"]
        MONO_16K["16kHz Mono Audio"]
        METADATA["SR, Duration Info"]
    end
    
    MP3 --> LIBROSA_LOADER
    WAV --> SOUNDFILE_LOADER
    FLAC --> SOUNDFILE_LOADER
    
    LIBROSA_LOADER --> RESAMPY_PROC
    SOUNDFILE_LOADER --> RESAMPY_PROC
    
    RESAMPY_PROC --> CHANNEL_PROC
    CHANNEL_PROC --> DURATION_PROC
    DURATION_PROC --> MONO_16K
    DURATION_PROC --> METADATA
```

**Sources:** [src/wavmark/utils/file_reader.py:18-23](), [src/wavmark/utils/file_reader.py:56-66]()

## Development Tools

### Command-Line Argument Parsing

The `my_parser` module provides a flexible wrapper around Python's `argparse` for handling command-line arguments and configuration management.

#### MyParser Class Architecture

```mermaid
classDiagram
    class MyParser {
        +core_parser: ArgumentParser
        +project: str
        +name: str
        +dryrun: bool
        +__init__(epoch, batch_size, worker, seed, max_hour, early_stop, lr, model_save_folder)
        +use_wb(project, name, dryrun)
        +custom(the_dict)
        +parse()
        +show()
        +parse_in_jupyter()
    }
    
    class ArgumentParser {
        +add_argument()
        +parse_args()
    }
    
    MyParser --> ArgumentParser : contains
    
    note for MyParser "Provides training parameters:<br/>seed, worker, epoch, batch_size<br/>max_hour, early_stop, lr<br/>model_save_folder"
```

**Sources:** [src/wavmark/utils/my_parser.py:5-64]()

#### Configuration Management Features

The parser supports multiple configuration modes:

| Method | Purpose | Usage Context |
|--------|---------|---------------|
| `use_wb()` | Weights & Biases integration | Experiment tracking |
| `custom()` | Dynamic argument addition | Flexible configuration |
| `parse_in_jupyter()` | Jupyter notebook support | Interactive development |

**Sources:** [src/wavmark/utils/my_parser.py:22-59]()

### Argument Type Handling

The parser automatically handles different argument types based on Python type inspection:

```mermaid
flowchart TD
    INPUT["Argument Dictionary"] --> TYPE_CHECK["Type Detection"]
    
    subgraph TYPE_HANDLERS["Type Handlers"]
        STR_TYPE["str/None"] --> STR_ARG["type=str"]
        INT_TYPE["int"] --> INT_ARG["type=int"]
        FLOAT_TYPE["float"] --> FLOAT_ARG["type=float"]
        BOOL_TYPE["bool"] --> BOOL_ARG["type=ast.literal_eval"]
    end
    
    TYPE_CHECK --> STR_TYPE
    TYPE_CHECK --> INT_TYPE
    TYPE_CHECK --> FLOAT_TYPE
    TYPE_CHECK --> BOOL_TYPE
    
    STR_ARG --> PARSER["ArgumentParser.add_argument()"]
    INT_ARG --> PARSER
    FLOAT_ARG --> PARSER
    BOOL_ARG --> PARSER
    
    PARSER --> OUTPUT["Configured Parser"]
```

**Sources:** [src/wavmark/utils/my_parser.py:31-44]()

## Utility Integration with Main System

The utilities integrate with the main WavMark system through standardized interfaces:

```mermaid
graph TB
    subgraph MAIN_API["Main API Layer"]
        LOAD_MODEL["load_model()"]
        ENCODE_WM["encode_watermark()"]
        DECODE_WM["decode_watermark()"]
    end
    
    subgraph UTILS["Utility Layer"]
        FILE_READER["file_reader.py"]
        MY_PARSER["my_parser.py"]
    end
    
    subgraph EXTERNAL_DEPS["External Dependencies"]
        LIBROSA["librosa"]
        SOUNDFILE["soundfile"]
        RESAMPY["resampy"]
        ARGPARSE["argparse"]
        AST["ast"]
    end
    
    ENCODE_WM --> FILE_READER
    DECODE_WM --> FILE_READER
    MY_PARSER --> EXTERNAL_DEPS
    
    FILE_READER --> LIBROSA
    FILE_READER --> SOUNDFILE
    FILE_READER --> RESAMPY
    MY_PARSER --> ARGPARSE
    MY_PARSER --> AST
    
    subgraph CORE_FUNCTIONS["Core File Reader Functions"]
        IS_WAV["is_wav_file()"]
        READ_16K["read_as_single_channel_16k()"]
        READ_SINGLE["read_as_single_channel()"]
    end
    
    FILE_READER --> CORE_FUNCTIONS
```

**Sources:** [src/wavmark/utils/file_reader.py:8-66](), [src/wavmark/utils/my_parser.py:1-68]()

---

# Page: Audio Processing

# Audio Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example.wav](example.wav)
- [src/wavmark/utils/file_reader.py](src/wavmark/utils/file_reader.py)

</details>



This document covers the audio file reading, format conversion, and preprocessing utilities in WavMark. The audio processing module handles input audio files of various formats and converts them to the standardized format required by the neural network model.

For information about watermark encoding and decoding processes, see [Watermarking Process](#5). For details about the neural network model that processes the audio, see [Neural Network Model](#4.1).

## Purpose and Scope

The audio processing utilities in WavMark are responsible for:
- Reading audio files in multiple formats (MP3, WAV, FLAC)
- Converting multi-channel audio to mono (single channel)
- Resampling audio to the required 16kHz sample rate
- Preprocessing audio length for specific duration requirements
- Validating audio file formats and handling format-specific loading

## Supported Audio Formats

WavMark supports three primary audio formats through different backend libraries:

| Format | Backend Library | Function Used | Notes |
|--------|-----------------|---------------|-------|
| MP3 | librosa | `librosa.load()` | Automatic format detection |
| WAV | soundfile | `soundfile.read()` | Native soundfile support |
| FLAC | soundfile | `soundfile.read()` | Native soundfile support |

The format detection is handled by file extension parsing in [src/wavmark/utils/file_reader.py:16-23]().

## Core Processing Functions

### Primary Audio Reading Function

The main entry point for audio processing is `read_as_single_channel_16k()`, which provides comprehensive audio preprocessing:

```
read_as_single_channel_16k(audio_file, def_sr=16000, verbose=True, aim_second=None)
```

**Function Flow:**
```mermaid
flowchart TD
    A["read_as_single_channel_16k()"] --> B["File Extension Check"]
    B --> C{"Format Detection"}
    C -->|".mp3"| D["librosa.load()"]
    C -->|".wav/.flac"| E["soundfile.read()"]
    D --> F["Channel Conversion"]
    E --> F
    F --> G["Sample Rate Check"]
    G --> H["resampy.resample()"]
    H --> I["Duration Adjustment"]
    I --> J["Return: data, sr, length"]
    
    style A fill:#f9f9f9
    style D fill:#e3f2fd
    style E fill:#e8f5e8
    style H fill:#fff3e0
```

Sources: [src/wavmark/utils/file_reader.py:13-52]()

### Simplified Audio Reading Function

For cases where the target sample rate is already known, `read_as_single_channel()` provides a streamlined interface:

```
read_as_single_channel(file, aim_sr)
```

This function performs the same core operations but with a simplified parameter interface, as seen in [src/wavmark/utils/file_reader.py:55-66]().

## Audio Processing Pipeline

The complete audio processing pipeline transforms raw audio files into the standardized format required by the WavMark neural network:

```mermaid
graph TB
    subgraph "Input Stage"
        FILE["Audio File<br/>(MP3/WAV/FLAC)"]
        CHECK["is_wav_file()<br/>Format Detection"]
    end
    
    subgraph "Loading Stage"
        MP3_LOAD["librosa.load()<br/>MP3 Processing"]
        WAV_LOAD["soundfile.read()<br/>WAV/FLAC Processing"]
    end
    
    subgraph "Preprocessing Stage"
        CHANNEL["Channel Conversion<br/>Multi → Mono"]
        RESAMPLE["resampy.resample()<br/>Any SR → 16kHz"]
        DURATION["Duration Adjustment<br/>Optional Extension"]
    end
    
    subgraph "Output Stage"
        OUTPUT["Standardized Audio<br/>16kHz Mono"]
        METADATA["Sample Rate<br/>Duration Info"]
    end
    
    FILE --> CHECK
    CHECK --> MP3_LOAD
    CHECK --> WAV_LOAD
    MP3_LOAD --> CHANNEL
    WAV_LOAD --> CHANNEL
    CHANNEL --> RESAMPLE
    RESAMPLE --> DURATION
    DURATION --> OUTPUT
    DURATION --> METADATA
    
    style FILE fill:#f9f9f9
    style OUTPUT fill:#e8f5e8
    style METADATA fill:#e8f5e8
```

Sources: [src/wavmark/utils/file_reader.py:8-52]()

## Format Conversion and Preprocessing

### Multi-Channel to Mono Conversion

WavMark automatically converts multi-channel audio to mono by extracting the first channel:

```
# Channel conversion logic
if len(data.shape) == 2:
    left_channel = data[:, 0]
    data = left_channel
```

This conversion occurs in [src/wavmark/utils/file_reader.py:26-30]() and [src/wavmark/utils/file_reader.py:61-62]().

### Sample Rate Standardization

All audio is resampled to 16kHz using the `resampy` library:

```
if origin_sr != def_sr:
    data = resampy.resample(data, origin_sr, def_sr)
```

The resampling logic is implemented in [src/wavmark/utils/file_reader.py:33-36]() and [src/wavmark/utils/file_reader.py:64-65]().

### Duration Extension

For applications requiring specific audio durations, the system can extend short audio files by repetition:

```mermaid
flowchart LR
    A["Input Audio<br/>N seconds"] --> B["Duration Check<br/>N < aim_second?"]
    B -->|Yes| C["Calculate Repeat Count<br/>int(aim_second/N) + 1"]
    C --> D["np.repeat(signal, count)"]
    D --> E["Truncate to Target<br/>signal[0:sr*aim_second]"]
    E --> F["Extended Audio<br/>aim_second duration"]
    B -->|No| G["Use Original<br/>No modification"]
    
    style A fill:#f9f9f9
    style F fill:#e8f5e8
    style G fill:#e8f5e8
```

Sources: [src/wavmark/utils/file_reader.py:43-50]()

## Technical Implementation Details

### Library Dependencies

The audio processing module depends on several specialized libraries:

| Library | Purpose | Import Statement |
|---------|---------|------------------|
| soundfile | WAV/FLAC file reading | `import soundfile` |
| librosa | MP3 file reading | `import librosa` |
| resampy | High-quality resampling | `import resampy` |
| numpy | Array operations | `import numpy as np` |

Sources: [src/wavmark/utils/file_reader.py:1-5]()

### File Format Detection

Format detection is performed using file extension parsing:

```python
def is_wav_file(filename):
    file_extension = os.path.splitext(filename)[1]
    return file_extension.lower() == ".wav"
```

The `is_wav_file()` function specifically checks for WAV format in [src/wavmark/utils/file_reader.py:8-10]().

### Error Handling

The system includes validation for:
- File existence checking via `assert os.path.exists(audio_file)` in [src/wavmark/utils/file_reader.py:14]()
- Unsupported format detection with exception raising in [src/wavmark/utils/file_reader.py:23]()
- Empty signal validation in [src/wavmark/utils/file_reader.py:45]()

### Performance Considerations

The audio processing pipeline is optimized for the WavMark use case:
- Default sample rate is set to 16kHz for neural network compatibility
- First channel extraction minimizes memory usage for multi-channel files
- Resampling uses high-quality algorithms via `resampy`
- Duration calculations are performed efficiently using integer arithmetic

Sources: [src/wavmark/utils/file_reader.py:13-52]()

---

# Page: Development Tools

# Development Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/wavmark/utils/my_parser.py](src/wavmark/utils/my_parser.py)
- [src/wavmark/utils/path_util.py](src/wavmark/utils/path_util.py)

</details>



This document covers the development utilities and helper functions provided by the WavMark codebase to assist developers in training models, managing file systems, and parsing command-line arguments during development workflows.

These tools are primarily intended for developers working on the WavMark system itself, model training, or extending the codebase. For information about audio processing utilities, see [Audio Processing](#6.1). For core watermarking functionality, see [Watermarking Process](#5).

## Argument Parsing Utilities

The WavMark codebase provides a custom argument parser through the `MyParser` class that simplifies command-line argument handling for machine learning workflows.

### MyParser Class

The `MyParser` class located in [src/wavmark/utils/my_parser.py:5-60]() serves as a wrapper around Python's `argparse.ArgumentParser` with predefined arguments commonly used in machine learning training scripts.

#### Core Training Arguments

The parser includes built-in support for standard ML training parameters:

| Parameter | Default | Type | Purpose |
|-----------|---------|------|---------|
| `seed` | 2526 | int | Random seed for reproducibility |
| `worker` | 0 | int | Number of worker processes |
| `epoch` | 0 | int | Number of training epochs |
| `batch_size` | 0 | int | Training batch size |
| `max_hour` | 100 | int | Maximum training hours |
| `early_stop` | 5 | int | Early stopping patience |
| `lr` | 1e-3 | float | Learning rate |
| `model_save_folder` | None | str | Directory for saving models |

#### Usage Patterns

The parser supports multiple usage patterns for different development scenarios:

```mermaid
graph TD
    subgraph "MyParser Usage Flow"
        INIT[MyParser.__init__]
        CORE[core_parser: argparse.ArgumentParser]
        
        subgraph "Extension Methods"
            WB[use_wb: "Weights & Biases integration"]
            CUSTOM[custom: "Dynamic argument addition"]
        end
        
        subgraph "Parsing Methods"
            PARSE[parse: "Command line parsing"]
            JUPYTER[parse_in_jupyter: "Jupyter notebook parsing"]
            SHOW[show: "Display all arguments"]
        end
    end
    
    INIT --> CORE
    CORE --> WB
    CORE --> CUSTOM
    CORE --> PARSE
    CORE --> JUPYTER
    CORE --> SHOW
    
    WB --> PARSE
    CUSTOM --> PARSE
```

**Weights & Biases Integration**

The `use_wb()` method at [src/wavmark/utils/my_parser.py:22-29]() adds experiment tracking arguments:

- `project`: Weights & Biases project name
- `name`: Experiment name
- `dryrun`: Boolean flag for dry run mode (uses `ast.literal_eval` for parsing)

**Dynamic Argument Addition**

The `custom()` method at [src/wavmark/utils/my_parser.py:31-44]() enables dynamic argument addition based on a dictionary:

- Automatically determines argument types (str, int, float, bool)
- Uses `ast.literal_eval` for boolean parsing
- Raises exceptions for unsupported types

**Environment-Specific Parsing**

Two parsing methods support different execution environments:

- `parse()`: Standard command-line argument parsing
- `parse_in_jupyter()`: Jupyter notebook compatible parsing (empty args list)

Sources: [src/wavmark/utils/my_parser.py:1-69]()

## Path Utilities

The path utility module provides file system management functions essential for development workflows.

### Directory Creation Functions

The [src/wavmark/utils/path_util.py:1-14]() module offers two key functions for ensuring directory structures exist:

```mermaid
graph LR
    subgraph "Path Utility Functions"
        INPUT[File/Directory Path]
        
        subgraph "mk_parent_dir_if_necessary"
            PARENT[pathlib.Path.parent]
            CHECK1[os.path.exists check]
            CREATE1[os.makedirs]
        end
        
        subgraph "mk_dir_if_necessary"
            CHECK2[os.path.exists check]
            CREATE2[os.makedirs]
        end
    end
    
    INPUT --> PARENT
    PARENT --> CHECK1
    CHECK1 --> CREATE1
    
    INPUT --> CHECK2
    CHECK2 --> CREATE2
```

**Parent Directory Creation**

The `mk_parent_dir_if_necessary()` function at [src/wavmark/utils/path_util.py:5-8]():

- Takes a file path as input
- Extracts the parent directory using `pathlib.Path().parent`
- Creates the parent directory structure if it doesn't exist
- Useful for ensuring output files can be written to their intended locations

**Direct Directory Creation**

The `mk_dir_if_necessary()` function at [src/wavmark/utils/path_util.py:11-13]():

- Takes a directory path as input
- Creates the directory if it doesn't exist
- Simpler alternative for direct directory creation

### Implementation Details

Both functions use the standard library modules:

- `pathlib` for path manipulation
- `os.path.exists()` for existence checking
- `os.makedirs()` for directory creation

The functions handle nested directory creation automatically through `os.makedirs()`, which creates intermediate directories as needed.

Sources: [src/wavmark/utils/path_util.py:1-14]()

## Integration with Development Workflow

These development tools integrate into the broader WavMark development ecosystem:

```mermaid
graph TD
    subgraph "Development Tools Integration"
        subgraph "Training Scripts"
            TRAIN[Training Script]
            ARGS[Command Line Arguments]
        end
        
        subgraph "MyParser Integration"
            PARSER[MyParser]
            CONFIG[Configuration]
            WB_TRACK[Weights & Biases Tracking]
        end
        
        subgraph "File System Operations"
            MODEL_SAVE[Model Saving]
            LOG_SAVE[Log Saving]
            PATH_UTIL[path_util functions]
        end
        
        subgraph "Output Management"
            MODELS[Saved Models]
            LOGS[Training Logs]
            RESULTS[Experiment Results]
        end
    end
    
    TRAIN --> PARSER
    ARGS --> PARSER
    PARSER --> CONFIG
    PARSER --> WB_TRACK
    
    CONFIG --> MODEL_SAVE
    CONFIG --> LOG_SAVE
    MODEL_SAVE --> PATH_UTIL
    LOG_SAVE --> PATH_UTIL
    
    PATH_UTIL --> MODELS
    PATH_UTIL --> LOGS
    PATH_UTIL --> RESULTS
```

The development tools support various aspects of the ML development lifecycle:

- **Experiment Configuration**: `MyParser` standardizes argument handling across training scripts
- **Reproducibility**: Built-in seed management ensures consistent results
- **Experiment Tracking**: Weights & Biases integration for monitoring training progress
- **File Management**: Path utilities ensure proper directory structures for outputs
- **Environment Flexibility**: Support for both command-line and Jupyter notebook environments

Sources: [src/wavmark/utils/my_parser.py:1-69](), [src/wavmark/utils/path_util.py:1-14]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [pyproject.toml](pyproject.toml)

</details>



This document provides comprehensive information for developers working with the WavMark codebase, including project structure, build system configuration, dependencies, and contribution guidelines. For information about the technical architecture and system design, see [Core Architecture](#4). For details about the API and usage patterns, see [API Reference](#3).

## Project Structure

The WavMark project follows a standard Python package structure with a modern build system configuration. The project is organized as a single package with modular components for neural network models, utility functions, and public API interfaces.

### Package Organization

```mermaid
graph TD
    subgraph "Repository Root"
        ROOT["/"]
        PYPROJECT["pyproject.toml"]
        LICENSE["LICENSE"]
        README["README.md"]
        WAVMARK_PKG["wavmark/"]
    end
    
    subgraph "wavmark Package"
        INIT["__init__.py"]
        
        subgraph "models/"
            MY_MODEL["my_model.py"]
            HINET["hinet.py"]
            INVBLOCK["invblock.py"]
            RRDB["rrdb_denselayer.py"]
        end
        
        subgraph "utils/"
            WM_ADD["wm_add_util.py"]
            WM_DECODE["wm_decode_util.py"]
            FILE_READER["file_reader.py"]
            METRIC_UTIL["metric_util.py"]
            ARG_PARSER["arg_parser.py"]
            PATH_UTIL["path_util.py"]
        end
    end
    
    ROOT --> PYPROJECT
    ROOT --> LICENSE
    ROOT --> README
    ROOT --> WAVMARK_PKG
    
    WAVMARK_PKG --> INIT
    WAVMARK_PKG --> MY_MODEL
    WAVMARK_PKG --> HINET
    WAVMARK_PKG --> INVBLOCK
    WAVMARK_PKG --> RRDB
    WAVMARK_PKG --> WM_ADD
    WAVMARK_PKG --> WM_DECODE
    WAVMARK_PKG --> FILE_READER
    WAVMARK_PKG --> METRIC_UTIL
    WAVMARK_PKG --> ARG_PARSER
    WAVMARK_PKG --> PATH_UTIL
```

### Module Responsibilities

| Module | Purpose | Key Components |
|--------|---------|----------------|
| `wavmark.__init__.py` | Public API interface | `load_model()`, `encode_watermark()`, `decode_watermark()` |
| `wavmark.my_model` | Core neural network model | `Model` class, STFT/ISTFT pipeline |
| `wavmark.hinet` | Invertible neural network | `Hinet` class, invertible transformations |
| `wavmark.invblock` | Invertible building blocks | `INV_block`, `subnet_constructor` |
| `wavmark.rrdb_denselayer` | Dense layer components | `RRDBLayer`, `DenseLayer` |
| `wavmark.wm_add_util` | Watermark embedding logic | Encoding utilities, SNR control |
| `wavmark.wm_decode_util` | Watermark extraction logic | Decoding utilities, sliding window detection |
| `wavmark.file_reader` | Audio file processing | File I/O, format conversion, preprocessing |
| `wavmark.metric_util` | Quality assessment | SNR calculation, BER measurement |

**Sources:** [pyproject.toml:1-28](), package structure analysis

## Build System Configuration

WavMark uses a modern Python build system based on `pyproject.toml` with Hatchling as the build backend. This configuration provides standardized packaging and dependency management.

### Build System Details

```mermaid
graph LR
    subgraph "Build Configuration"
        PYPROJECT["pyproject.toml"]
        BUILD_SYSTEM["[build-system]"]
        PROJECT_META["[project]"]
        URLS["[project.urls]"]
    end
    
    subgraph "Build Backend"
        HATCHLING["hatchling"]
        BACKEND["hatchling.build"]
    end
    
    subgraph "Package Metadata"
        NAME["wavmark"]
        VERSION["0.0.3"]
        AUTHOR["Guangyu Chen (RUC)"]
        DESCRIPTION["AI-Based Audio Watermarking Tool"]
    end
    
    subgraph "Dependencies"
        CORE_DEPS["torch, torchaudio"]
        AUDIO_DEPS["librosa, resampy"]
        UTIL_DEPS["tqdm, huggingface_hub"]
    end
    
    PYPROJECT --> BUILD_SYSTEM
    PYPROJECT --> PROJECT_META
    PYPROJECT --> URLS
    
    BUILD_SYSTEM --> HATCHLING
    BUILD_SYSTEM --> BACKEND
    
    PROJECT_META --> NAME
    PROJECT_META --> VERSION
    PROJECT_META --> AUTHOR
    PROJECT_META --> DESCRIPTION
    PROJECT_META --> CORE_DEPS
    PROJECT_META --> AUDIO_DEPS
    PROJECT_META --> UTIL_DEPS
```

### Project Metadata

The project configuration defines essential metadata and requirements:

| Field | Value | Purpose |
|-------|-------|---------|
| `name` | `"wavmark"` | Package name for PyPI distribution |
| `version` | `"0.0.3"` | Current release version |
| `description` | `"AI-Based Audio Watermarking Tool"` | Short package description |
| `requires-python` | `">=3.6"` | Minimum Python version requirement |
| `readme` | `"README.md"` | Package documentation file |

**Sources:** [pyproject.toml:5-17]()

## Dependencies

WavMark has carefully selected dependencies that provide essential functionality for audio processing, machine learning, and user interface components.

### Core Dependencies

```mermaid
graph TB
    subgraph "WavMark Dependencies"
        WAVMARK["wavmark"]
        
        subgraph "Deep Learning"
            TORCH["torch"]
            TORCHAUDIO["torchaudio"]
        end
        
        subgraph "Audio Processing"
            LIBROSA["librosa"]
            RESAMPY["resampy"]
        end
        
        subgraph "Infrastructure"
            TQDM["tqdm"]
            HF_HUB["huggingface_hub"]
        end
    end
    
    WAVMARK --> TORCH
    WAVMARK --> TORCHAUDIO
    WAVMARK --> LIBROSA
    WAVMARK --> RESAMPY
    WAVMARK --> TQDM
    WAVMARK --> HF_HUB
```

### Dependency Purposes

| Dependency | Purpose | Usage in WavMark |
|------------|---------|------------------|
| `torch` | Deep learning framework | Neural network model implementation, tensor operations |
| `torchaudio` | Audio processing for PyTorch | Audio tensor manipulation, STFT/ISTFT operations |
| `librosa` | Audio analysis library | Audio file loading, feature extraction, preprocessing |
| `resampy` | Audio resampling | Sample rate conversion to 16kHz standard |
| `tqdm` | Progress bar utility | Progress indication during batch processing |
| `huggingface_hub` | Model hub integration | Pre-trained model download and caching |

**Sources:** [pyproject.toml:19-23]()

## License

WavMark is distributed under the MIT License, which provides broad permissions for use, modification, and distribution while maintaining copyright attribution requirements.

### License Terms

The MIT License grants the following permissions:
- **Use**: Commercial and non-commercial use
- **Modify**: Modify the source code
- **Distribute**: Distribute original and modified versions
- **Private Use**: Use in private projects
- **Sublicense**: Include in larger works under different licenses

### License Requirements

The license requires:
- **Include Copyright**: Copyright notice must be included in all copies
- **Include License**: License text must be included in all copies
- **No Warranty**: Software is provided "as is" without warranty

### License Text Structure

```mermaid
graph TD
    subgraph "MIT License Structure"
        LICENSE_FILE["LICENSE"]
        
        subgraph "Header"
            MIT_TITLE["MIT License"]
            COPYRIGHT["Copyright (c) [year] [fullname]"]
        end
        
        subgraph "Permissions"
            GRANT["Permission is hereby granted..."]
            CONDITIONS["Subject to conditions..."]
        end
        
        subgraph "Conditions"
            NOTICE["Copyright notice included"]
            LICENSE_TEXT["License text included"]
        end
        
        subgraph "Disclaimer"
            AS_IS["PROVIDED 'AS IS'"]
            NO_WARRANTY["WITHOUT WARRANTY"]
            NO_LIABILITY["NO LIABILITY"]
        end
    end
    
    LICENSE_FILE --> MIT_TITLE
    LICENSE_FILE --> COPYRIGHT
    LICENSE_FILE --> GRANT
    LICENSE_FILE --> CONDITIONS
    LICENSE_FILE --> NOTICE
    LICENSE_FILE --> LICENSE_TEXT
    LICENSE_FILE --> AS_IS
    LICENSE_FILE --> NO_WARRANTY
    LICENSE_FILE --> NO_LIABILITY
```

**Sources:** [LICENSE:1-22]()

## Development Workflow

The WavMark project follows standard Python development practices with modern tooling and clear contribution guidelines.

### Development Environment Setup

1. **Python Requirements**: Python 3.6 or higher
2. **Package Installation**: Install in development mode with `pip install -e .`
3. **Dependencies**: All dependencies are automatically installed via `pyproject.toml`

### Project URLs and Resources

| Resource | URL | Purpose |
|----------|-----|---------|
| Homepage | `https://github.com/wavmark/wavmark` | Main project repository |
| Bug Tracker | `https://github.com/wavmark/wavmark/issues` | Issue reporting and tracking |

### Code Organization Principles

The codebase follows these organizational principles:

1. **Separation of Concerns**: Models, utilities, and API are clearly separated
2. **Modular Design**: Each module has a specific responsibility
3. **Public API**: Clean interface through `__init__.py` exports
4. **Dependency Injection**: External dependencies are clearly defined
5. **Documentation**: Comprehensive documentation for all public interfaces

**Sources:** [pyproject.toml:25-27]()

## Contribution Guidelines

### Code Style and Standards

- Follow Python PEP 8 style guidelines
- Use descriptive variable and function names
- Document all public functions and classes
- Maintain compatibility with Python 3.6+

### Testing and Quality Assurance

- Test all new features with sample audio files
- Verify SNR and BER metrics for watermark quality
- Ensure compatibility with major audio formats
- Test model loading and inference performance

### Documentation Requirements

- Update API documentation for new features
- Include usage examples for new functionality
- Document any breaking changes
- Maintain accurate dependency information

**Sources:** Project structure analysis, [pyproject.toml:1-28]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [pyproject.toml](pyproject.toml)

</details>



This document describes the organization of the WavMark codebase, including package structure, build system configuration, dependencies, and development workflow. For information about the core neural network architecture, see [Core Architecture](#4). For API documentation, see [API Reference](#3).

## Package Organization

The WavMark project follows a standard Python package structure with clear separation between core functionality, utilities, and configuration files.

### Directory Structure

```mermaid
graph TD
    subgraph "WavMark Repository"
        ROOT["wavmark/"]
        
        subgraph "Core Package"
            INIT["__init__.py"]
            MODELS_DIR["models/"]
            UTILS_DIR["utils/"]
        end
        
        subgraph "models/ Directory"
            MY_MODEL["my_model.py"]
            HINET["hinet.py"]
            INVBLOCK["invblock.py"]
            RRDB["rrdb_denselayer.py"]
        end
        
        subgraph "utils/ Directory"
            WM_ADD["wm_add_util.py"]
            WM_DECODE["wm_decode_util.py"]
            FILE_READER["file_reader.py"]
            METRIC_UTIL["metric_util.py"]
            ARG_PARSER["arg_parser.py"]
            PATH_UTIL["path_util.py"]
        end
        
        subgraph "Configuration Files"
            PYPROJECT["pyproject.toml"]
            GITIGNORE[".gitignore"]
            README["README.md"]
        end
        
        subgraph "Build Artifacts"
            DIST["dist/"]
            BUILD["build/"]
            EGG_INFO["*.egg-info/"]
        end
    end
    
    ROOT --> INIT
    ROOT --> MODELS_DIR
    ROOT --> UTILS_DIR
    ROOT --> PYPROJECT
    ROOT --> GITIGNORE
    ROOT --> README
    
    MODELS_DIR --> MY_MODEL
    MODELS_DIR --> HINET
    MODELS_DIR --> INVBLOCK
    MODELS_DIR --> RRDB
    
    UTILS_DIR --> WM_ADD
    UTILS_DIR --> WM_DECODE
    UTILS_DIR --> FILE_READER
    UTILS_DIR --> METRIC_UTIL
    UTILS_DIR --> ARG_PARSER
    UTILS_DIR --> PATH_UTIL
    
    ROOT -.-> DIST
    ROOT -.-> BUILD
    ROOT -.-> EGG_INFO
```

Sources: [pyproject.toml:1-28](), [.gitignore:1-149]()

### Module Responsibilities

| Module | Purpose | Key Components |
|--------|---------|----------------|
| `wavmark.__init__.py` | Public API interface | `load_model()`, `encode_watermark()`, `decode_watermark()` |
| `wavmark.models.my_model` | Core neural network | `Model` class, STFT/ISTFT pipeline |
| `wavmark.models.hinet` | Invertible network | `Hinet` class, invertible transformations |
| `wavmark.models.invblock` | Network building blocks | `INV_block`, invertible components |
| `wavmark.models.rrdb_denselayer` | Dense layers | `RRDBDenseLayer`, residual blocks |
| `wavmark.utils.wm_add_util` | Watermark embedding | Encoding logic, SNR control |
| `wavmark.utils.wm_decode_util` | Watermark extraction | Decoding logic, validation |
| `wavmark.utils.file_reader` | Audio I/O | File reading, format conversion |
| `wavmark.utils.metric_util` | Quality metrics | SNR, BER calculations |

Sources: Based on architectural diagrams and package organization

## Build System Configuration

WavMark uses a modern Python build system based on `hatchling` and follows PEP 517/518 standards for packaging.

### Build Configuration

```mermaid
graph LR
    subgraph "Build System"
        PYPROJECT["pyproject.toml"]
        HATCHLING["hatchling"]
        
        subgraph "Build Process"
            SOURCE["Source Code"]
            WHEEL["Wheel (.whl)"]
            SDIST["Source Distribution"]
        end
        
        subgraph "Distribution"
            PYPI["PyPI"]
            HUGGINGFACE["Hugging Face Hub"]
        end
    end
    
    PYPROJECT --> HATCHLING
    HATCHLING --> SOURCE
    SOURCE --> WHEEL
    SOURCE --> SDIST
    WHEEL --> PYPI
    WHEEL --> HUGGINGFACE
```

The build system configuration is defined in `pyproject.toml`:

- **Build Backend**: `hatchling.build` [pyproject.toml:3]()
- **Build Requirements**: `hatchling` [pyproject.toml:2]()
- **Package Metadata**: Name, version, authors, description [pyproject.toml:5-11]()
- **Python Compatibility**: `>=3.6` [pyproject.toml:13]()

Sources: [pyproject.toml:1-28]()

### Package Metadata

| Field | Value | Line Reference |
|-------|-------|----------------|
| Name | `wavmark` | [pyproject.toml:6]() |
| Version | `0.0.3` | [pyproject.toml:7]() |
| Author | Guangyu Chen (RUC) | [pyproject.toml:8-10]() |
| Description | AI-Based Audio Watermarking Tool | [pyproject.toml:11]() |
| License | MIT | [pyproject.toml:16]() |
| Python Version | `>=3.6` | [pyproject.toml:13]() |

Sources: [pyproject.toml:5-18]()

## Dependencies

The project has a focused set of dependencies that support audio processing, neural networks, and model distribution.

### Core Dependencies

```mermaid
graph TB
    subgraph "WavMark Dependencies"
        WAVMARK["wavmark"]
        
        subgraph "Deep Learning"
            TORCH["torch"]
            TORCHAUDIO["torchaudio"]
        end
        
        subgraph "Audio Processing"
            LIBROSA["librosa"]
            RESAMPY["resampy"]
        end
        
        subgraph "Utilities"
            TQDM["tqdm"]
            HF_HUB["huggingface_hub"]
        end
    end
    
    WAVMARK --> TORCH
    WAVMARK --> TORCHAUDIO
    WAVMARK --> LIBROSA
    WAVMARK --> RESAMPY
    WAVMARK --> TQDM
    WAVMARK --> HF_HUB
```

### Dependency Categories

| Category | Dependencies | Purpose |
|----------|-------------|---------|
| **Neural Networks** | `torch`, `torchaudio` | Core deep learning framework and audio-specific functions |
| **Audio Processing** | `librosa`, `resampy` | Audio analysis, feature extraction, and resampling |
| **Model Distribution** | `huggingface_hub` | Pre-trained model downloading and caching |
| **User Interface** | `tqdm` | Progress bars for encoding/decoding operations |

Sources: [pyproject.toml:19-23]()

## Development Configuration

### Version Control

The project uses Git with a comprehensive `.gitignore` file that excludes:

- **Build Artifacts**: `dist/`, `build/`, `*.egg-info/` [.gitignore:22-38]()
- **Python Bytecode**: `__pycache__/`, `*.pyc`, `*.pyo` [.gitignore:12-15]()
- **Development Files**: `.DS_Store`, `.idea/`, `wandb/` [.gitignore:4-9]()
- **Virtual Environments**: `.venv/`, `env/`, `venv/` [.gitignore:118-125]()
- **Testing Artifacts**: `.pytest_cache/`, `.coverage` [.gitignore:50-63]()

Sources: [.gitignore:1-149]()

### Project URLs

The project maintains official links for community engagement:

- **Homepage**: `https://github.com/wavmark/wavmark` [pyproject.toml:26]()
- **Bug Tracker**: `https://github.com/wavmark/wavmark/issues` [pyproject.toml:27]()

Sources: [pyproject.toml:25-27]()

## Development Workflow

### Code Organization Strategy

```mermaid
graph TB
    subgraph "Development Layers"
        subgraph "Public Interface"
            API["__init__.py"]
            MAIN_FUNCTIONS["load_model(), encode_watermark(), decode_watermark()"]
        end
        
        subgraph "Core Implementation"
            MODELS["models/"]
            NEURAL_NET["my_model.Model"]
            INVERTIBLE["hinet.Hinet"]
        end
        
        subgraph "Processing Utilities"
            UTILS["utils/"]
            ENCODING["wm_add_util"]
            DECODING["wm_decode_util"]
            IO["file_reader"]
        end
        
        subgraph "Development Support"
            CONFIG["pyproject.toml"]
            IGNORE[".gitignore"]
            DOCS["README.md"]
        end
    end
    
    API --> MAIN_FUNCTIONS
    MAIN_FUNCTIONS --> MODELS
    MAIN_FUNCTIONS --> UTILS
    MODELS --> NEURAL_NET
    MODELS --> INVERTIBLE
    UTILS --> ENCODING
    UTILS --> DECODING
    UTILS --> IO
```

### Build and Distribution Process

1. **Source Preparation**: Code organization following package structure
2. **Build Configuration**: `pyproject.toml` defines build parameters
3. **Dependency Resolution**: Runtime dependencies specified for installation
4. **Package Creation**: `hatchling` generates wheel and source distributions
5. **Distribution**: Packages uploaded to PyPI and integrated with Hugging Face Hub

Sources: [pyproject.toml:1-28](), [.gitignore:1-149]()

### Integration Points

The project structure supports multiple integration scenarios:

- **Research Usage**: Direct access to model classes in `wavmark.models`
- **Production Usage**: High-level API functions in `wavmark.__init__`
- **Development**: Utility modules in `wavmark.utils` for testing and debugging
- **Model Distribution**: Hugging Face Hub integration for pre-trained models

Sources: [pyproject.toml:19-27]()

---

# Page: License

# License

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



This document covers the licensing terms and usage permissions for the WavMark audio watermarking system. It explains the MIT license terms under which the software is distributed and provides guidance for users and developers regarding permitted uses, requirements, and restrictions.

## License Overview

WavMark is distributed under the MIT License, a permissive open-source license that allows broad usage with minimal restrictions. The license text is contained in the project's root directory.

**License Structure**

```mermaid
graph TB
    subgraph "MIT License Components"
        COPYRIGHT["Copyright Notice<br/>Authors and Year"]
        PERMISSION["Permission Grant<br/>Use, Modify, Distribute"]
        CONDITIONS["Conditions<br/>Include License Text"]
        DISCLAIMER["Warranty Disclaimer<br/>No Liability"]
    end
    
    subgraph "License File"
        LICENSE_FILE["LICENSE<br/>Root Directory"]
    end
    
    LICENSE_FILE --> COPYRIGHT
    LICENSE_FILE --> PERMISSION
    LICENSE_FILE --> CONDITIONS
    LICENSE_FILE --> DISCLAIMER
```

Sources: [LICENSE:1-22]()

## License Terms

The complete license text is located in [LICENSE:1-22](). The MIT License consists of several key components:

| Component | Description | Lines |
|-----------|-------------|-------|
| Copyright Notice | Identifies the copyright holders | [LICENSE:3]() |
| Permission Grant | Lists allowed activities | [LICENSE:5-10]() |
| Conditions | Requirements for use | [LICENSE:10-13]() |
| Disclaimer | Warranty and liability disclaimers | [LICENSE:15-21]() |

**Note**: The current license file contains placeholder text `[year]` and `[fullname]` in the copyright notice at [LICENSE:3](), which should be replaced with actual copyright information.

Sources: [LICENSE:1-22]()

## Permitted Uses

The MIT License grants extensive permissions for using WavMark:

**Allowed Activities**

```mermaid
graph LR
    subgraph "MIT License Permissions"
        USE["Use<br/>Run the software"]
        MODIFY["Modify<br/>Change source code"]
        DISTRIBUTE["Distribute<br/>Share copies"]
        SUBLICENSE["Sublicense<br/>Grant rights to others"]
        SELL["Sell<br/>Commercial use"]
        PRIVATE["Private Use<br/>Internal projects"]
    end
    
    subgraph "Application Areas"
        RESEARCH["Research<br/>Academic studies"]
        COMMERCIAL["Commercial<br/>Products/Services"]
        OPEN_SOURCE["Open Source<br/>Other projects"]
        EDUCATION["Education<br/>Teaching materials"]
    end
    
    USE --> RESEARCH
    USE --> COMMERCIAL
    MODIFY --> OPEN_SOURCE
    DISTRIBUTE --> EDUCATION
    SELL --> COMMERCIAL
    PRIVATE --> RESEARCH
```

These permissions specifically allow:
- Using WavMark in commercial products and services
- Modifying the neural network models and algorithms
- Distributing watermarked audio files
- Incorporating WavMark into proprietary software
- Selling products that include WavMark functionality

Sources: [LICENSE:5-10]()

## Requirements and Conditions

The MIT License imposes minimal requirements:

### Copyright Notice Requirement

The license requires including the copyright notice and license text in all copies or substantial portions of the software. This applies to:

- Source code distributions
- Binary distributions
- Substantial portions of the code incorporated into other projects

### What Must Be Included

```mermaid
graph TB
    subgraph "Required Components"
        NOTICE["Copyright Notice<br/>LICENSE lines 1-3"]
        PERMISSION["Permission Text<br/>LICENSE lines 5-10"]
        CONDITIONS["Conditions Text<br/>LICENSE lines 10-13"]
        DISCLAIMER["Disclaimer Text<br/>LICENSE lines 15-21"]
    end
    
    subgraph "Distribution Types"
        SOURCE["Source Code<br/>Include full LICENSE file"]
        BINARY["Binary/Compiled<br/>Include in documentation"]
        PORTIONS["Code Portions<br/>Include relevant sections"]
    end
    
    NOTICE --> SOURCE
    PERMISSION --> SOURCE
    CONDITIONS --> SOURCE
    DISCLAIMER --> SOURCE
    
    NOTICE --> BINARY
    DISCLAIMER --> BINARY
    
    NOTICE --> PORTIONS
    DISCLAIMER --> PORTIONS
```

Sources: [LICENSE:10-13]()

## Warranty and Liability Disclaimers

The MIT License includes important disclaimers that limit liability:

### No Warranty

The software is provided "AS IS" without warranty of any kind, including:
- **Express warranties**: No explicit guarantees about functionality
- **Implied warranties**: No implied warranties of merchantability or fitness
- **Performance guarantees**: No assurance of specific performance levels

### Liability Limitations

The license disclaims liability for:
- Claims arising from software use
- Damages from software defects
- Losses from business interruption
- Other liabilities in contract or tort

This is particularly relevant for audio watermarking applications where detection accuracy and audio quality are critical.

Sources: [LICENSE:15-21]()

## Practical Implications

### For Users

- **Free to use**: No licensing fees or royalties required
- **No attribution required**: Attribution is appreciated but not legally required
- **Commercial use permitted**: Can be used in commercial products without restrictions
- **Risk assumption**: Users assume all risks associated with software use

### For Developers

- **Contribution flexibility**: Contributors retain rights to their contributions
- **Fork-friendly**: Can create derivative works without upstream approval
- **Integration-friendly**: Can incorporate into projects with different licenses
- **Modification rights**: Can modify algorithms and neural network architectures

### For Redistributors

- **License inclusion**: Must include license text in distributions
- **Original copyright**: Must preserve original copyright notices
- **No additional restrictions**: Cannot add additional restrictions beyond MIT terms

Sources: [LICENSE:1-22]()

## License Compliance

To ensure compliance when using or distributing WavMark:

1. **Keep the LICENSE file**: Maintain the original [LICENSE:1-22]() file in distributions
2. **Update copyright**: Replace placeholder text in [LICENSE:3]() with actual copyright information
3. **Document usage**: Include license information in project documentation
4. **Respect disclaimers**: Understand and accept warranty and liability limitations

The MIT License's permissive nature makes WavMark suitable for a wide range of applications while maintaining minimal compliance overhead.

Sources: [LICENSE:1-22]()