<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/encodec · page 1 Overview · fetched 2026-12-09 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [encodec/__init__.py](encodec/__init__.py)

</details>



EnCodec is a high-fidelity neural audio codec developed by Meta Research that provides state-of-the-art audio compression through deep learning techniques. This page introduces the EnCodec repository's purpose, key features, architecture, and capabilities.

For installation instructions, see [Installation](#1.1). For licensing information, see [License and Contributing](#1.2).

## What is EnCodec?

EnCodec is a neural audio compression system that achieves high-quality audio at low bitrates, as presented in the paper "High Fidelity Neural Audio Compression." The system uses a neural network architecture combining convolutional and LSTM layers with a novel quantization approach to compress audio with minimal perceptual quality loss.

```mermaid
graph TD
    A["Audio Input"] --> B["EnCodec Neural Audio Codec"]
    B --> C["Encoder Network"]
    C --> D["Residual Vector Quantization (RVQ)"]
    D --> E["Decoder Network"]
    E --> F["Audio Output"]
    G["MS-STFT Discriminator"] --> B
    H["Balancer"] --> B
    I["Optional Language Model"] -.-> D
```

Sources: [README.md:1-15](), [README.md:15-22]()

## Key Features and Capabilities

EnCodec provides two specialized models for different audio types:

1. **24 kHz Causal Model**:
   - Operates on monophonic audio
   - Trained on a variety of audio data
   - Supports compression rates: 1.5, 3, 6, 12, or 24 kbps

2. **48 kHz Non-causal Model**:
   - Operates on stereophonic audio
   - Trained specifically on music data
   - Supports compression rates: 3, 6, 12, or 24 kbps

Both models can utilize a pre-trained language model to further compress the representation by up to 40% without additional quality loss.

The system also features novel components:
- **MS-STFT discriminator** - Located in [encodec/msstftd.py]()
- **Balancer** - Located in [encodec/balancer.py]()

Sources: [README.md:5-15](), [README.md:15]()

## System Architecture and Audio Processing Flow

EnCodec processes audio through a series of steps, with the compression level determining how many codebooks are used in the quantization process:

```mermaid
flowchart LR
    A["Audio Input"] --> B{"Model Selection"}
    B -->|"24kHz Mono"| C["Causal Model"]
    B -->|"48kHz Stereo"| D["Non-causal Model"]
    
    C --> E["Convolutional+LSTM Encoder"]
    D --> E
    
    E --> F["Residual Vector Quantization"]
    
    subgraph "Bandwidth Selection"
        F --> G["1.5 kbps (2 Codebooks)"]
        F --> H["3 kbps (4 Codebooks)"]
        F --> I["6 kbps (8 Codebooks)"]
        F --> J["12 kbps (16 Codebooks)"]
        F --> K["24 kbps (32 Codebooks)"]
    end
    
    F --> L["Convolutional+LSTM Decoder"]
    L --> M["Audio Output"]
    
    N["Optional Language Model"] -.-> F
    
    F --> O["Discrete Codes"]
    O --> P["Storage/Transmission"]
    P --> L
```

The 48 kHz model processes audio in chunks of 1 second with 1% overlap, while the 24 kHz model processes the entire audio stream at once.

Sources: [README.md:5-13](), [README.md:182-188]()

## Usage Interfaces

EnCodec provides three primary interfaces for users:

```mermaid
graph TD
    A["Users"] --> B["EnCodec Interfaces"]
    
    B --> C["Command Line Interface"]
    B --> D["Python API"]
    B --> E["Hugging Face Transformers"]
    
    C --> F["encodec command"]
    D --> G["encodec.compress()"]
    D --> H["encodec.decompress()"]
    E --> I["EncodecModel.from_pretrained()"]
    
    F --> J["EncodecModel"]
    G --> J
    H --> J
    I --> J
    
    J --> K["Core Processing"]
```

Sources: [README.md:100-111](), [README.md:36-43]()

### Command Line Interface

The basic usage patterns are:
- Compression: `encodec [-b BANDWIDTH] [-f] [--hq] [--lm] INPUT [OUTPUT]`
- Decompression: `encodec [-f] [-r] ENCODEC_FILE [OUTPUT_WAV]`
- Combined: `encodec [-r] [-b BANDWIDTH] [-f] [--hq] [--lm] INPUT OUTPUT_WAV`

Sources: [README.md:121-152]()

### Python API

EnCodec can be used programmatically through its Python API:

```python
from encodec import EncodecModel
from encodec.utils import convert_audio
import torchaudio
import torch

# Load model and set bandwidth
model = EncodecModel.encodec_model_24khz()
model.set_target_bandwidth(6.0)  # 6 kbps = 8 codebooks

# Process audio
wav, sr = torchaudio.load("audio_file.wav")
wav = convert_audio(wav, sr, model.sample_rate, model.channels)
wav = wav.unsqueeze(0)

# Extract discrete codes
with torch.no_grad():
    encoded_frames = model.encode(wav)
codes = torch.cat([encoded[0] for encoded in encoded_frames], dim=-1)  # [B, n_q, T]
```

Sources: [README.md:156-183](), [encodec/__init__.py:10-13]()

### Hugging Face Integration

EnCodec has been integrated with the Hugging Face Transformers library, allowing seamless use within that ecosystem:

```python
from transformers import EncodecModel, AutoProcessor
from datasets import load_dataset, Audio

# Load model and processor
model = EncodecModel.from_pretrained("facebook/encodec_24khz")
processor = AutoProcessor.from_pretrained("facebook/encodec_24khz")

# Process audio
audio_sample = audio_dataset[0]["audio"]["array"]
inputs = processor(raw_audio=audio_sample, sampling_rate=processor.sampling_rate, return_tensors="pt")

# Encode and decode
encoder_outputs = model.encode(inputs["input_values"], inputs["padding_mask"])
audio_values = model.decode(encoder_outputs.audio_codes, encoder_outputs.audio_scales, inputs["padding_mask"])[0]
```

Sources: [README.md:36-81]()

## Package Organization

EnCodec is organized into several modules, each responsible for specific functionalities:

```mermaid
graph TD
    A["encodec Package"] --> B["Core Components"]
    A --> C["Utilities"]
    A --> D["Interfaces"]
    
    B --> E["encodec.model - Main model implementation"]
    B --> F["encodec.modules - Neural network components"]
    B --> G["encodec.quantization - RVQ implementation"]
    B --> H["encodec.msstftd - MS-STFT discriminator"]
    B --> I["encodec.balancer - Training stability"]
    
    D --> J["encodec.__init__ - Public API"]
    D --> K["encodec.compress - Compression API"]
    
    C --> L["encodec.utils - Audio processing"]
    C --> M["encodec.distrib - Distributed training"]
```

For more detailed information about components, see [System Architecture](#2), [Models](#2.1), and [Compression Algorithm](#2.2).

Sources: [encodec/__init__.py:8-13](), [README.md:215-216]()

## Model Storage and Management

EnCodec models are automatically downloaded on first use through PyTorch Hub. The models are stored in the default PyTorch Hub directory, which can be customized according to PyTorch's documentation.

Sources: [README.md:113-117]()

For a comprehensive guide on using EnCodec, see [Usage Guide](#3), which includes detailed instructions for the command-line interface, Python API, and Hugging Face integration.

---

