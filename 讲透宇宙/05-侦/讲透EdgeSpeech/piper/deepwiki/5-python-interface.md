<!-- source: DeepWiki mcp.deepwiki.com · repo rhasspy/piper · page 5 Python Interface · fetched 2026-11-25 -->

# Python Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/python_run/.gitignore](src/python_run/.gitignore)
- [src/python_run/MANIFEST.in](src/python_run/MANIFEST.in)
- [src/python_run/piper/__init__.py](src/python_run/piper/__init__.py)
- [src/python_run/piper/__main__.py](src/python_run/piper/__main__.py)
- [src/python_run/piper/config.py](src/python_run/piper/config.py)
- [src/python_run/piper/const.py](src/python_run/piper/const.py)
- [src/python_run/piper/download.py](src/python_run/piper/download.py)
- [src/python_run/piper/file_hash.py](src/python_run/piper/file_hash.py)
- [src/python_run/piper/util.py](src/python_run/piper/util.py)
- [src/python_run/piper/voices.json](src/python_run/piper/voices.json)
- [src/python_run/setup.py](src/python_run/setup.py)

</details>



This document provides a comprehensive guide to the Python interface for Piper, a fast and efficient local neural text-to-speech system. The Python interface allows developers to integrate Piper's TTS capabilities into Python applications with minimal effort. For information about the HTTP API, see [HTTP Server](#5.2).

## Overview

The Python interface to Piper provides a simple yet powerful way to perform text-to-speech synthesis using trained neural voice models. It offers both a programmatic API for integration with Python applications and a command-line interface for direct use.

```mermaid
flowchart LR
    subgraph "Python Interface Components"
        PyAPI["Python API"]
        CLI["Command Line Interface"]
        VoiceManagement["Voice Management"]
    end

    subgraph "Core Components"
        PiperVoice["PiperVoice Class"]
        ModelLoading["Model Loading"]
        TextProcessing["Text Processing"]
        Phonemization["Phonemization"]
        AudioGeneration["Audio Generation"]
    end

    PyAPI --> PiperVoice
    CLI --> PiperVoice
    VoiceManagement --> ModelLoading
    
    PiperVoice --> ModelLoading
    PiperVoice --> TextProcessing
    TextProcessing --> Phonemization
    Phonemization --> AudioGeneration
```

Sources: [src/python_run/piper/voice.py:1-186](), [src/python_run/piper/__main__.py:1-160]()

## Installation

Piper's Python interface can be installed via pip. The package metadata defines standard dependencies and optional extras for GPU support and the web server.

```bash
pip install piper-tts
```

For GPU acceleration (using `onnxruntime-gpu`), you can install with:

```bash
pip install piper-tts[gpu]
```

For HTTP server functionality (using `flask`):

```bash
pip install piper-tts[http]
```

The package supports Python 3.7 through 3.10 and is available on PyPI under the name `piper-tts`.

Sources: [src/python_run/setup.py:20-48]()

## Core Components

### PiperVoice Class

The central component of the Python interface is the `PiperVoice` class, which encapsulates the TTS functionality and provides methods for converting text to speech.

```mermaid
classDiagram
    class PiperVoice {
        +session: onnxruntime.InferenceSession
        +config: PiperConfig
        +load(model_path, config_path, use_cuda) PiperVoice
        +phonemize(text) List[List[str]]
        +phonemes_to_ids(phonemes) List[int]
        +synthesize(text, wav_file, speaker_id, length_scale, noise_scale, noise_w, sentence_silence)
        +synthesize_stream_raw(text, speaker_id, length_scale, noise_scale, noise_w, sentence_silence) Iterable[bytes]
        +synthesize_ids_to_raw(phoneme_ids, speaker_id, length_scale, noise_scale, noise_w) bytes
    }
```

The TTS pipeline in the `PiperVoice` class consists of several steps:

1.  **Text Processing**: Input text is processed and prepared for phonemization.
2.  **Phonemization**: Text is converted to phonemes (language-specific sound units) via `phonemize`.
3.  **Phoneme ID Conversion**: Phonemes are converted to numerical IDs via `phonemes_to_ids` based on the `phoneme_id_map` in `PiperConfig`.
4.  **Inference**: The ONNX model generates raw audio from phoneme IDs using `onnxruntime`.
5.  **Audio Processing**: The raw audio is post-processed (normalized and converted to int16) and returned.

Sources: [src/python_run/piper/voice.py:19-186](), [src/python_run/piper/config.py:13-53](), [src/python_run/piper/util.py:5-13]()

## Using the Python API

### Loading a Voice Model

To use Piper's TTS functionality, you first need to load a voice model. The `load` method handles initializing the ONNX session and parsing the associated JSON configuration.

```python
from piper import PiperVoice

# Load a voice model
voice = PiperVoice.load(
    model_path="path/to/model.onnx",
    config_path="path/to/model.onnx.json",  # Optional, defaults to model_path + .json
    use_cuda=False  # Set to True for GPU acceleration
)
```

### Synthesizing Speech

Once you have loaded a voice model, you can synthesize speech directly to a WAV file:

```python
import wave

# Open a WAV file for writing
with wave.open("output.wav", "wb") as wav_file:
    # Synthesize speech
    voice.synthesize(
        text="Hello, world!",
        wav_file=wav_file,
        speaker_id=None,  # Optional: Speaker ID for multi-speaker models
        length_scale=None,  # Optional: Controls speech speed (lower = faster)
        noise_scale=None,  # Optional: Controls variability in voice
        noise_w=None,  # Optional: Controls phoneme duration variability
        sentence_silence=0.0  # Optional: Seconds of silence between sentences
    )
```

### Working with Raw Audio Data

If you need direct access to the raw audio data (PCM), you can use the stream API:

```python
# Get raw audio data as byte stream
for audio_bytes in voice.synthesize_stream_raw(
    text="Hello, world!",
    speaker_id=None,
    length_scale=None,
    noise_scale=None,
    noise_w=None,
    sentence_silence=0.0
):
    # Process audio_bytes as needed
    pass
```

Sources: [src/python_run/piper/voice.py:19-186]()

## Data Flow

The following diagram illustrates the data flow when using the Python API for text-to-speech synthesis:

```mermaid
flowchart TD
    Text["Input Text"] --> Phonemize["phonemize()"]
    Phonemize --> PhonemeList["Phoneme List"]
    PhonemeList --> PhonemeIds["phonemes_to_ids()"]
    PhonemeIds --> ModelInput["Phoneme IDs Array"]
    
    subgraph "ONNX Model Inference"
        ModelInput --> ONNXSession["session.run()"]
        SpeakerId["Optional Speaker ID"] --> ONNXSession
        Scales["Synthesis Parameters"] --> ONNXSession
        ONNXSession --> RawAudio["Raw Audio Array"]
    end
    
    RawAudio --> AudioBytes["Audio Bytes"]
    AudioBytes --> WAVFile["WAV File"]
```

Sources: [src/python_run/piper/voice.py:89-186]()

## Voice Management

The Python interface includes functionality for managing voice models, including downloading voices and finding installed voices.

### Voice Structure

Voices in Piper are organized by language, region, name, and quality in a central `voices.json` registry.

```mermaid
flowchart LR
    subgraph "Voice Selection"
        VoiceKey["Voice Key"]
        VoicePath["Voice Path"]
    end

    subgraph "Voice Information"
        VoiceInfo["Voice Info"]
        SpeakerMap["Speaker ID Map"]
        VoiceQuality["Voice Quality"]
        Language["Language Info"]
    end

    subgraph "Voice Files"
        ModelFile["ONNX Model File"]
        ConfigFile["Config JSON File"]
    end

    VoiceKey --> get_voices["get_voices()"]
    get_voices --> VoiceInfo
    VoiceInfo --> ensure_voice_exists["ensure_voice_exists()"]
    ensure_voice_exists --> ModelFile
    VoicePath --> find_voice["find_voice()"]
    find_voice --> ModelFile
    find_voice --> ConfigFile
```

### Downloading Voices

Piper can automatically download voice models from Hugging Face using the `download` module. It verifies file integrity using MD5 hashes.

```python
from piper.download import get_voices, ensure_voice_exists, find_voice

# Get available voices (optionally update from remote)
voices_info = get_voices("path/to/download/dir", update_voices=True)

# Ensure a voice exists (downloads if needed)
ensure_voice_exists(
    "en_US-amy-medium",  # Voice key
    ["path/to/data/dir"],  # Directories to check for existing voices
    "path/to/download/dir",  # Directory to download to
    voices_info  # Voice information dictionary
)

# Find the model and config files on disk
model_path, config_path = find_voice(
    "en_US-amy-medium",
    ["path/to/data/dir"]
)
```

Sources: [src/python_run/piper/download.py:1-140](), [src/python_run/piper/voices.json:1-125](), [src/python_run/piper/file_hash.py:9-18]()

## Command Line Interface

The Python package includes a command-line interface defined in `piper.__main__`:

```bash
# Basic usage
piper --model path/to/model.onnx < input.txt > output.wav

# With additional options
piper --model en_US-amy-medium \
      --output-file output.wav \
      --speaker 0 \
      --length-scale 1.0 \
      --noise-scale 0.667 \
      --noise-w 0.8 \
      --sentence-silence 0.2 \
      --cuda
```

The CLI supports the following key options:

| Option | Description |
|--------|-------------|
| `-m`, `--model` | Path to ONNX model file (required) |
| `-c`, `--config` | Path to model config file (optional) |
| `-f`, `--output-file` | Path to output WAV file (default: stdout) |
| `-d`, `--output-dir` | Path to output directory for multiple files |
| `--output-raw` | Stream raw audio to stdout |
| `-s`, `--speaker` | Speaker ID for multi-speaker models |
| `--length-scale` | Phoneme length scale (lower = faster speech) |
| `--noise-scale` | Generator noise (higher = more expressive) |
| `--noise-w` | Phoneme width noise (higher = more variation) |
| `--sentence-silence` | Seconds of silence after each sentence |
| `--cuda` | Use GPU acceleration |
| `--data-dir` | Directory to check for downloaded models |
| `--download-dir` | Directory to download voices into |
| `--update-voices` | Download latest `voices.json` during startup |

Sources: [src/python_run/piper/__main__.py:17-156]()

## Multi-Speaker and Advanced Features

### Multi-Speaker Models

For models where `num_speakers > 1`, you can specify a `speaker_id` during synthesis. These IDs are mapped in the voice configuration's `speaker_id_map`.

```python
# For a multi-speaker model
voice.synthesize(
    text="Hello, world!",
    wav_file=wav_file,
    speaker_id=2  # Select the third speaker (zero-indexed)
)
```

### Synthesis Parameters

The following parameters in `PiperConfig` can be overridden during the `synthesize` call:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `length_scale` | Phoneme duration | 1.0 |
| `noise_scale` | Generator noise | 0.667 |
| `noise_w` | Phoneme width noise | 0.8 |

Sources: [src/python_run/piper/voice.py:89-186](), [src/python_run/piper/config.py:40-53]()

## Package Structure

The Python package is organized as follows:

```
piper-tts/
├── piper/
│   ├── __init__.py      # Exports PiperVoice
│   ├── __main__.py      # CLI entry point (main)
│   ├── config.py        # PiperConfig dataclass
│   ├── const.py         # Phoneme constants (PAD, BOS, EOS)
│   ├── download.py      # get_voices, ensure_voice_exists
│   ├── file_hash.py     # MD5 integrity checking
│   ├── util.py          # audio_float_to_int16
│   ├── voice.py         # Core PiperVoice class
│   └── voices.json      # Embedded voice registry
└── setup.py             # Package metadata and entry points
```

Sources: [src/python_run/setup.py:1-48](), [src/python_run/piper/__init__.py:1-5](), [src/python_run/piper/const.py:1-6]()

## Summary

The Python interface to Piper provides a straightforward way to integrate high-quality text-to-speech synthesis into Python applications. With just a few lines of code, you can load a voice model and convert text to speech. The interface also provides flexibility for advanced users who need to customize the synthesis parameters or work with raw audio data.

For network-based TTS functionality, refer to the [HTTP Server](#5.2) documentation, which builds on top of this Python interface.

---

