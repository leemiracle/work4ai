<!-- source: DeepWiki mcp.deepwiki.com · repo coqui-ai/TTS · page 1 Introduction · fetched 2026-11-19 -->

# Introduction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [TTS/.models.json](TTS/.models.json)
- [TTS/VERSION](TTS/VERSION)
- [TTS/__init__.py](TTS/__init__.py)
- [TTS/api.py](TTS/api.py)
- [TTS/bin/synthesize.py](TTS/bin/synthesize.py)
- [TTS/tts/utils/synthesis.py](TTS/tts/utils/synthesis.py)
- [TTS/utils/manage.py](TTS/utils/manage.py)
- [TTS/utils/synthesizer.py](TTS/utils/synthesizer.py)
- [docs/source/inference.md](docs/source/inference.md)
- [docs/source/tts_datasets.md](docs/source/tts_datasets.md)

</details>



Coqui TTS is a comprehensive text-to-speech (TTS) library that enables the conversion of text to natural-sounding speech using deep learning models. It provides both pre-trained models covering 1100+ languages and tools for training and fine-tuning custom models. This document provides an overview of the system architecture, core components, and usage patterns.

For installation instructions, see [Installation and Setup](#2).
For details on using the synthesized models for inference, see [Inference](#6).

## System Architecture

Coqui TTS is structured around several key components that work together to provide a flexible and powerful TTS framework:

```mermaid
graph TD
    subgraph "User Interfaces"
        CLI["Command Line Interface (bin/synthesize.py)"]
        PythonAPI["Python API (api.py)"]
        Server["Web Server (tts-server)"]
    end
    
    subgraph "Core Components"
        TTS_API["TTS class (api.py)"]
        ModelManager["ModelManager (utils/manage.py)"]
        Synthesizer["Synthesizer (utils/synthesizer.py)"]
        Synthesis["synthesis() (tts/utils/synthesis.py)"]
    end
    
    subgraph "Models and Processing"
        TTSModels["TTS Models (BaseTTS)"]
        TextProc["Text Processing"]
        Vocoder["Vocoder Models"]
        AudioProc["Audio Processing"]
    end
    
    CLI --> Synthesizer
    PythonAPI --> TTS_API
    Server --> TTS_API
    
    TTS_API --> ModelManager
    TTS_API --> Synthesizer
    
    ModelManager --> |"Downloads & Loads"| TTSModels
    ModelManager --> |"Downloads & Loads"| Vocoder
    
    Synthesizer --> TextProc
    Synthesizer --> |"Uses"| Synthesis
    Synthesis --> |"Runs"| TTSModels
    TTSModels --> |"May use"| Vocoder
    Vocoder --> AudioProc
```

Sources: [README.md](README.md), [TTS/api.py](TTS/api.py), [TTS/utils/manage.py](TTS/utils/manage.py), [TTS/utils/synthesizer.py](TTS/utils/synthesizer.py), [TTS/bin/synthesize.py](TTS/bin/synthesize.py)

## Core Components

### TTS API (`TTS` class)

The `TTS` class in [TTS/api.py](TTS/api.py) provides a high-level interface for using Coqui TTS:

```python
# Initialize with a model name
tts = TTS("tts_models/en/ljspeech/tacotron2-DDC")

# Convert text to speech
wav = tts.tts("Hello world!")

# Save to file
tts.tts_to_file(text="Hello world!", file_path="output.wav")
```

The API handles model loading, text processing, and inference, making it easy for users to generate speech without dealing with the underlying complexity.

### Model Manager

The `ModelManager` class in [TTS/utils/manage.py](TTS/utils/manage.py) is responsible for:
- Listing available pre-trained models
- Downloading models from remote sources 
- Loading model files and configurations
- Managing model metadata stored in `.models.json`

```python
manager = ModelManager()
manager.list_models()  # Lists all available models
model_path, config_path, vocoder_path, vocoder_config_path, _ = manager.download_model("tts_models/en/ljspeech/tacotron2-DDC")
```

The Model Manager maintains a catalog of available models in `.models.json`, which contains details about each model, including its architecture, language, dataset, and download URL.

### Synthesizer

The `Synthesizer` class in [TTS/utils/synthesizer.py](TTS/utils/synthesizer.py) orchestrates the text-to-speech process:

```python
synthesizer = Synthesizer(
    tts_checkpoint=model_path,
    tts_config_path=config_path,
    vocoder_checkpoint=vocoder_path,
    vocoder_config=vocoder_config_path,
    use_cuda=use_cuda
)
wav = synthesizer.tts(text="Hello world!")
```

Key responsibilities include:
- Loading and managing TTS models and vocoders
- Processing input text (including sentence segmentation)
- Running inference with the models to generate speech
- Post-processing audio outputs

Sources: [TTS/utils/synthesizer.py](TTS/utils/synthesizer.py), [TTS/tts/utils/synthesis.py](TTS/tts/utils/synthesis.py)

## Model Hierarchy

Coqui TTS supports a wide range of model architectures that all inherit from a common base class:

```mermaid
classDiagram
    BaseTTS <|-- BaseTacotron
    BaseTTS <|-- GlowTTS
    BaseTTS <|-- VITS
    BaseTTS <|-- AlignTTS
    BaseTTS <|-- Xtts
    BaseTacotron <|-- Tacotron
    BaseTacotron <|-- Tacotron2
    
    class BaseTTS {
        +forward()
        +inference()
        +train_step()
        +eval_step()
        +load_checkpoint()
    }
    
    class VITS {
        +text_encoder
        +posterior_encoder
        +flow
        +duration_predictor
        +waveform_decoder
    }
    
    class Xtts {
        +gpt
        +hifigan_decoder
        +get_conditioning_latents()
        +inference()
        +inference_stream()
    }
    
    class GlowTTS {
        +encoder
        +decoder
        +duration_predictor
    }
    
    class BaseTacotron {
        +encoder
        +decoder
        +postnet
    }
```

These models can be categorized into two main groups:
1. **Spectrogram models** (Tacotron, GlowTTS, etc.) - Generate mel-spectrograms and require a separate vocoder
2. **End-to-end models** (VITS, XTTS, etc.) - Generate audio directly without a separate vocoder

Sources: [README.md:86-118](README.md:86-118)

## Inference Pipeline

The data flow during text-to-speech synthesis:

```mermaid
graph LR
    subgraph "Text Processing"
        Text["Text Input"] --> TextProcessor["Text Processor"]
        TextProcessor --> |"Token IDs"| TokenIDs["Token IDs"]
        
        Speaker["Speaker Input"] --> SpeakerProcessor["Speaker Processing"]
        SpeakerProcessor --> |"Speaker Embedding"| SpeakerEmbedding["Speaker Embedding"]
        
        TokenIDs --> ModelForward["Model Forward Pass"]
        SpeakerEmbedding --> ModelForward
        
        ModelForward --> MelSpectrogram["Mel-Spectrogram"]
        MelSpectrogram --> Vocoder["Vocoder"]
        Vocoder --> Audio["Audio Output"]
    end
```

The process involves:
1. Processing text input into token IDs
2. For multi-speaker models, processing speaker information (ID or embedding)
3. Running the TTS model to generate mel-spectrograms or direct audio
4. If needed, using a vocoder to convert spectrograms to audio
5. Post-processing the audio (e.g., removing silence)

Sources: [TTS/utils/synthesizer.py:257-505](TTS/utils/synthesizer.py:257-505), [TTS/tts/utils/synthesis.py:116-252](TTS/tts/utils/synthesis.py:116-252)

## Usage Interfaces

Coqui TTS provides three main interfaces for using the models:

### Command Line Interface

The CLI provides a simple way to synthesize speech from the terminal:

```bash
tts --text "Hello world!" --model_name "tts_models/en/ljspeech/tacotron2-DDC" --out_path output.wav
```

Key parameters:
- `--text` - Input text to synthesize
- `--model_name` - Name of the pre-trained model
- `--vocoder_name` - Optional vocoder model name
- `--speaker_idx` - Speaker ID for multi-speaker models
- `--speaker_wav` - Reference audio for voice cloning

Sources: [TTS/bin/synthesize.py](TTS/bin/synthesize.py)

### Python API

The Python API allows programmatic access to TTS functionality:

```python
from TTS.api import TTS

# Initialize with a model name
tts = TTS("tts_models/en/ljspeech/tacotron2-DDC")

# Synthesize speech
wav = tts.tts("Hello world!")

# Save to file
tts.tts_to_file(text="Hello world!", file_path="output.wav")

# Multi-speaker synthesis
tts = TTS("tts_models/en/vctk/vits")
wav = tts.tts("Hello world!", speaker=tts.speakers[0])

# Voice cloning
tts = TTS("tts_models/multilingual/multi-dataset/xtts_v2")
wav = tts.tts("Hello world!", speaker_wav="path/to/speaker.wav", language="en")
```

Sources: [TTS/api.py](TTS/api.py), [docs/source/inference.md:112-192](docs/source/inference.md:112-192)

### Web Server

The `tts-server` command launches a web interface for interactive experimentation:

```bash
tts-server --model_name "tts_models/en/ljspeech/tacotron2-DDC"
```

This provides a web interface at http://localhost:5002 where users can:
- Select different models
- Enter text to synthesize
- Choose speakers for multi-speaker models
- Upload reference audio for voice cloning
- Listen to generated speech

Sources: [docs/source/inference.md:82-110](docs/source/inference.md:82-110)

## Supported Models and Languages

Coqui TTS includes a wide range of pre-trained models:

| Model Type | Description | Examples |
|------------|-------------|----------|
| Spectrogram Models | Generate mel-spectrograms | Tacotron2, GlowTTS, FastPitch |
| End-to-End Models | Generate audio directly | VITS, XTTS, YourTTS |
| Voice Conversion | Transform voice characteristics | FreeVC |
| Vocoders | Convert spectrograms to audio | HiFiGAN, MelGAN, WaveRNN |

The system supports over 1100 languages through various models, with particularly strong support for:
- English (multiple datasets including LJSpeech, VCTK)
- German, French, Spanish, Italian, Dutch, etc.
- Multilingual models like XTTS and YourTTS

Sources: [README.md:97-140](README.md:97-140), [TTS/.models.json](TTS/.models.json)

## Next Steps

For more detailed information about Coqui TTS, please refer to the following pages:
- [Installation and Setup](#2)
- [Core Architecture](#3)
- [Model Architectures](#4)
- [Training System](#5)
- [Inference](#6)

Sources: [README.md](README.md), [TTS/api.py](TTS/api.py), [TTS/utils/synthesizer.py](TTS/utils/synthesizer.py)

---

