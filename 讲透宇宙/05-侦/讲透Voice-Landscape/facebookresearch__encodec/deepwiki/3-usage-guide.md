<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/encodec · page 3 Usage Guide · fetched 2026-12-09 -->

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [encodec/__init__.py](encodec/__init__.py)
- [encodec/__main__.py](encodec/__main__.py)

</details>



This guide provides an overview of the different ways to use the EnCodec neural audio codec. You'll learn how to compress and decompress audio using the command-line interface, Python API, and Hugging Face Transformers integration. For installation instructions, please see [Installation](#1.1).

## Usage Options Overview

EnCodec provides three primary interfaces for audio compression and decompression:

```mermaid
flowchart TD
    A["EnCodec System"]
    
    A --> B["Command Line Interface<br>(encodec command)"]
    A --> C["Python API<br>(encodec package)"]
    A --> D["Hugging Face Transformers<br>(EncodecModel)"]
    
    B --> B1["Compression<br>Audio → .ecdc"]
    B --> B2["Decompression<br>.ecdc → Audio"]
    B --> B3["One-step Cycle<br>Audio → Audio"]
    
    C --> C1["compress() function"]
    C --> C2["decompress() function"]
    C --> C3["EncodecModel class"]
    
    D --> D1["model.encode()"]
    D --> D2["model.decode()"]
    D --> D3["Discrete code extraction"]
```

Sources: [README.md:100-153](), [encodec/__init__.py:10-13]()

## Command-Line Interface

The command-line interface allows you to compress and decompress audio files directly from your terminal. The `encodec` command can be used in three primary modes:

### Compression
```
encodec [-b BANDWIDTH] [-f] [--hq] [--lm] INPUT_FILE [OUTPUT_FILE]
```

This converts audio files to EnCodec's compressed format (`.ecdc`). If OUTPUT_FILE is omitted, it defaults to INPUT_FILE with the `.ecdc` extension.

### Decompression
```
encodec [-f] [-r] ENCODEC_FILE [OUTPUT_WAV_FILE]
```

This converts compressed `.ecdc` files back to WAV format. If OUTPUT_WAV_FILE is omitted, it defaults to the input file name with `.wav` extension.

### Compression + Decompression
```
encodec [-r] [-b BANDWIDTH] [-f] [--hq] [--lm] INPUT_FILE OUTPUT_WAV_FILE
```

When OUTPUT_WAV_FILE has the `.wav` extension, EnCodec performs both compression and decompression in a single step without storing the intermediate `.ecdc` file.

#### Key Command-Line Options

| Option | Description |
|--------|-------------|
| `-b`, `--bandwidth` | Target bandwidth in kbps (1.5, 3, 6, 12, or 24) |
| `-q`, `--hq` | Use the 48kHz stereophonic model (default is 24kHz monophonic) |
| `-l`, `--lm` | Use language model for further compression |
| `-f`, `--force` | Overwrite output file if it exists |
| `-r`, `--rescale` | Automatically rescale output to avoid clipping |

For more detailed information, see [Command Line Interface](#3.1).

Sources: [README.md:100-153](), [encodec/__main__.py:18-53]()

## Python API

The Python API provides programmatic access to EnCodec's functionality through the following key components:

```mermaid
classDiagram
    class "EncodecModel" {
        +encodec_model_24khz()
        +encodec_model_48khz()
        +encode(wav)
        +decode(codes)
        +set_target_bandwidth(bandwidth)
    }
    
    class "API Functions" {
        +compress(model, wav, use_lm=False)
        +decompress(data)
    }
    
    class "User Code" {
        +load_audio()
        +process_audio()
    }
    
    "User Code" --> "EncodecModel" : instantiates
    "User Code" --> "API Functions" : calls
    "API Functions" --> "EncodecModel" : uses
```

### Basic Compression and Decompression

The simplest way to use EnCodec programmatically is through the `compress` and `decompress` functions:

```python
from encodec import compress, decompress
import torchaudio
from encodec.model import EncodecModel

# Load a model
model = EncodecModel.encodec_model_24khz()
model.set_target_bandwidth(6.0)  # 6kbps target

# Load audio
wav, sr = torchaudio.load("input.wav")
# Convert to the format expected by the model
from encodec.utils import convert_audio
wav = convert_audio(wav, sr, model.sample_rate, model.channels)

# Compress
compressed_data = compress(model, wav)

# Decompress
decoded_audio, sample_rate = decompress(compressed_data)
```

For more detailed information, see [Python API](#3.2).

Sources: [README.md:154-183](), [encodec/__init__.py:10-13]()

## Extracting Discrete Representations

A key feature of EnCodec is the ability to extract discrete codes from audio, which is particularly useful for machine learning tasks:

```python
from encodec import EncodecModel
from encodec.utils import convert_audio
import torchaudio
import torch

# Load model
model = EncodecModel.encodec_model_24khz()
model.set_target_bandwidth(6.0)  # Sets n_q = 8 codebooks for 6kbps

# Load and pre-process audio
wav, sr = torchaudio.load("input.wav")
wav = convert_audio(wav, sr, model.sample_rate, model.channels)
wav = wav.unsqueeze(0)

# Extract discrete codes
with torch.no_grad():
    encoded_frames = model.encode(wav)
codes = torch.cat([encoded[0] for encoded in encoded_frames], dim=-1)  # [B, n_q, T]
```

Note: The 48kHz model processes audio by 1-second chunks with 1% overlap and renormalizes to unit scale. For this model, `model.encode(wav)` returns a list of tuples `(codes, scale)` for each frame.

Sources: [README.md:154-188]()

## Hugging Face Transformers Integration

EnCodec is integrated with the Hugging Face Transformers library, providing access to pretrained models and enabling easy integration with other Hugging Face tools:

```python
from datasets import load_dataset, Audio
from transformers import EncodecModel, AutoProcessor

# Load model and processor
model = EncodecModel.from_pretrained("facebook/encodec_24khz")
processor = AutoProcessor.from_pretrained("facebook/encodec_24khz")

# Load audio data
dataset = load_dataset("your_audio_dataset")
dataset = dataset.cast_column("audio", Audio(sampling_rate=processor.sampling_rate))
audio_sample = dataset[0]["audio"]["array"]

# Pre-process input
inputs = processor(raw_audio=audio_sample, sampling_rate=processor.sampling_rate, return_tensors="pt")

# Encode and decode
encoder_outputs = model.encode(inputs["input_values"], inputs["padding_mask"])
audio_values = model.decode(encoder_outputs.audio_codes, encoder_outputs.audio_scales, inputs["padding_mask"])[0]

# Alternative: use forward pass
audio_values = model(inputs["input_values"], inputs["padding_mask"]).audio_values

# Extract discrete codebook representation for language modeling tasks
audio_codes = model(inputs["input_values"], inputs["padding_mask"]).audio_codes
```

For more detailed information, see [Hugging Face Integration](#3.3).

Sources: [README.md:36-81]()

## Model Capabilities and Limitations

```mermaid
graph TD
    subgraph "24kHz Causal Model"
        A1["mono audio"]
        B1["Bandwidths: 1.5, 3, 6, 12, 24 kbps"]
        C1["Codebooks: 2, 4, 8, 16, 32"]
    end
    
    subgraph "48kHz Non-causal Model"
        A2["stereo audio"]
        B2["Bandwidths: 3, 6, 12, 24 kbps"]
        C2["Codebooks: 2, 4, 8, 16"]
        D2["1s chunks with 1% overlap"]
    end
    
    E["Language Model Integration"]
    E --> F["Additional 40% compression"]
    E --> G["Same audio quality"]
    E --> H["Slower processing"]
```

### Bandwidth Selection

EnCodec provides multiple bandwidth options that trade off between compression ratio and audio quality:

| Model | Bandwidth Options | Codebooks Used |
|-------|-------------------|----------------|
| 24 kHz (mono) | 1.5, 3, 6, 12, 24 kbps | 2, 4, 8, 16, 32 |
| 48 kHz (stereo) | 3, 6, 12, 24 kbps | 2, 4, 8, 16 |

The number of codebooks (n_q) used is determined by the selected bandwidth. Higher bandwidth uses more codebooks and provides better audio quality.

### Memory Usage Considerations

When processing long audio files, be aware that EnCodec processes the entire file at once, which can lead to high memory usage. The implementation does not currently support streaming or chunking of long files (except for the 48kHz model which processes in 1-second chunks).

Sources: [README.md:5-15](), [README.md:204-211]()

## Technical Implementation Details

The EnCodec system is implemented across several key files:

- `encodec/__init__.py`: Exposes the main API (`EncodecModel`, `compress`, `decompress`)
- `encodec/__main__.py`: Implements the command-line interface
- `encodec/model.py`: Contains the `EncodecModel` class definition
- `encodec/compress.py`: Contains the compression and decompression algorithms

The primary workflow involves:
1. Loading or converting audio to the format expected by the model
2. Encoding the audio through the neural codec
3. Optional: applying language model for further compression
4. Decoding the compressed representation back to audio

Sources: [encodec/__init__.py:10-13](), [encodec/__main__.py:1-123]()

---

