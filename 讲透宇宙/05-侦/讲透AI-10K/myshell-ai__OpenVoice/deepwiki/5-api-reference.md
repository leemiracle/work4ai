<!-- source: DeepWiki mcp.deepwiki.com · repo myshell-ai/OpenVoice · page 5 API Reference · fetched 2026-11-19 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openvoice/__init__.py](openvoice/__init__.py)
- [openvoice/api.py](openvoice/api.py)

</details>



This page provides a comprehensive reference for the OpenVoice API, detailing the main classes, methods, and parameters available for developers. The API enables programmatic access to OpenVoice's voice cloning capabilities, including tone color conversion, speaker embedding extraction, and text-to-speech generation.

For information on the overall system architecture, see [System Architecture](#3). For usage examples and tutorials, see [Usage Guide](#4).

## API Overview

OpenVoice exposes three main classes through its API:

1. `OpenVoiceBaseClass` - Base class with shared functionality
2. `BaseSpeakerTTS` - Text-to-speech generation with base speaker voices
3. `ToneColorConverter` - Voice conversion between source and target speakers

```mermaid
classDiagram
    OpenVoiceBaseClass <|-- BaseSpeakerTTS
    OpenVoiceBaseClass <|-- ToneColorConverter
    
    class OpenVoiceBaseClass {
        +__init__(config_path, device)
        +load_ckpt(ckpt_path)
        -model
        -hps
        -device
    }
    
    class BaseSpeakerTTS {
        +tts(text, output_path, speaker, language, speed)
        +get_text(text, hps, is_symbol)
        +audio_numpy_concat(segment_data_list, sr, speed)
        +split_sentences_into_pieces(text, language_str)
        -language_marks
    }
    
    class ToneColorConverter {
        +extract_se(ref_wav_list, se_save_path)
        +convert(audio_src_path, src_se, tgt_se, output_path, tau, message)
        +add_watermark(audio, message)
        +detect_watermark(audio, n_repeat)
        -watermark_model
        -version
    }
```

Sources: [openvoice/api.py:14-41](), [openvoice/api.py:42-99](), [openvoice/api.py:101-202]()

## Typical API Workflow

The following diagram illustrates the typical workflow when using the OpenVoice API:

```mermaid
sequenceDiagram
    participant User
    participant TCC as "ToneColorConverter"
    participant BTTS as "BaseSpeakerTTS"
    
    User->>TCC: extract_se(reference_audio)
    TCC-->>User: target_speaker_embedding
    
    User->>BTTS: tts(input_text, speaker='base', language='english')
    BTTS-->>User: base_speaker_audio
    
    User->>TCC: convert(base_speaker_audio, src_se=base_embedding, tgt_se=target_embedding)
    TCC-->>User: voice_cloned_audio
```

Sources: [openvoice/api.py:114-139](), [openvoice/api.py:73-98](), [openvoice/api.py:141-161]()

## OpenVoiceBaseClass

The `OpenVoiceBaseClass` serves as the foundation for both `BaseSpeakerTTS` and `ToneColorConverter`, providing shared initialization and checkpoint loading functionality.

### Initialization

```python
def __init__(self, config_path, device='cuda:0')
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `config_path` | str | Path to the hyperparameter configuration file |
| `device` | str | Device to run the model on (default: 'cuda:0') |

### Methods

#### load_ckpt

```python
def load_ckpt(self, ckpt_path)
```

Loads a model checkpoint from the specified path.

| Parameter | Type | Description |
|-----------|------|-------------|
| `ckpt_path` | str | Path to the checkpoint file |

Sources: [openvoice/api.py:14-41]()

## BaseSpeakerTTS

The `BaseSpeakerTTS` class handles text-to-speech synthesis using base speaker voices. It inherits from `OpenVoiceBaseClass`.

### Language Support

The class supports multiple languages through language marks:

```python
language_marks = {
    "english": "EN",
    "chinese": "ZH",
}
```

In OpenVoice V2, additional languages are supported (Spanish, French, Japanese, Korean).

### Methods

#### tts

```python
def tts(self, text, output_path, speaker, language='English', speed=1.0)
```

Generates speech from text using the specified speaker and language.

| Parameter | Type | Description |
|-----------|------|-------------|
| `text` | str | Input text to synthesize |
| `output_path` | str | Path to save the output audio (None to return audio array) |
| `speaker` | str | Speaker identifier (must be in the model's speaker list) |
| `language` | str | Language of the input text (default: 'English') |
| `speed` | float | Speech speed factor (default: 1.0) |

**Returns**: numpy array of audio samples if `output_path` is None, otherwise saves audio to file

#### split_sentences_into_pieces

```python
def split_sentences_into_pieces(text, language_str)
```

Splits input text into sentences based on the specified language.

| Parameter | Type | Description |
|-----------|------|-------------|
| `text` | str | Input text to split |
| `language_str` | str | Language identifier (e.g., 'EN', 'ZH') |

**Returns**: List of sentence strings

#### get_text

```python
def get_text(text, hps, is_symbol)
```

Converts text to sequence representation for the model.

| Parameter | Type | Description |
|-----------|------|-------------|
| `text` | str | Input text to convert |
| `hps` | object | Hyperparameters object |
| `is_symbol` | bool | Whether the input is already in symbol form |

**Returns**: Tensor of token sequences

#### audio_numpy_concat

```python
def audio_numpy_concat(segment_data_list, sr, speed=1.)
```

Concatenates audio segments with silence between them.

| Parameter | Type | Description |
|-----------|------|-------------|
| `segment_data_list` | list | List of audio segments as numpy arrays |
| `sr` | int | Sampling rate |
| `speed` | float | Speed factor (default: 1.0) |

**Returns**: Concatenated audio as numpy array

Sources: [openvoice/api.py:42-99]()

## ToneColorConverter

The `ToneColorConverter` class handles voice conversion by transferring the voice characteristics from a reference speaker to the base speaker audio. It inherits from `OpenVoiceBaseClass`.

### Initialization

```python
def __init__(self, *args, enable_watermark=True, **kwargs)
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `enable_watermark` | bool | Whether to enable audio watermarking (default: True) |
| Other parameters are passed to `OpenVoiceBaseClass.__init__` |

### Methods

#### extract_se

```python
def extract_se(self, ref_wav_list, se_save_path=None)
```

Extracts speaker embedding from reference audio files.

| Parameter | Type | Description |
|-----------|------|-------------|
| `ref_wav_list` | str or list | Path to reference audio file(s) |
| `se_save_path` | str | Path to save the speaker embedding (default: None) |

**Returns**: Tensor containing speaker embedding

#### convert

```python
def convert(self, audio_src_path, src_se, tgt_se, output_path=None, tau=0.3, message="default")
```

Converts source audio to match target speaker characteristics.

| Parameter | Type | Description |
|-----------|------|-------------|
| `audio_src_path` | str | Path to source audio file |
| `src_se` | tensor | Source speaker embedding |
| `tgt_se` | tensor | Target speaker embedding |
| `output_path` | str | Path to save converted audio (None to return audio array) |
| `tau` | float | Voice conversion intensity parameter (default: 0.3) |
| `message` | str | Watermark message to embed (default: "default") |

**Returns**: Converted audio as numpy array if `output_path` is None, otherwise saves to file

#### add_watermark

```python
def add_watermark(self, audio, message)
```

Adds a watermark to audio.

| Parameter | Type | Description |
|-----------|------|-------------|
| `audio` | numpy.array | Audio samples to watermark |
| `message` | str | Message to embed as watermark |

**Returns**: Watermarked audio as numpy array

#### detect_watermark

```python
def detect_watermark(self, audio, n_repeat)
```

Detects watermark in audio.

| Parameter | Type | Description |
|-----------|------|-------------|
| `audio` | numpy.array | Audio samples to analyze |
| `n_repeat` | int | Number of repetitions to check |

**Returns**: Decoded watermark message string

Sources: [openvoice/api.py:101-202]()

## Voice Cloning Process

The following diagram illustrates the complete voice cloning process using the OpenVoice API:

```mermaid
graph TD
    A["Input Text"] --> B["BaseSpeakerTTS.tts()"]
    C["Reference Audio"] --> D["ToneColorConverter.extract_se()"]
    D --> E["Target Speaker Embedding"]
    B --> F["Base Speaker Audio"]
    F --> G["ToneColorConverter.convert()"]
    E --> G
    G --> H["Voice-Cloned Output Audio"]
    
    subgraph "Speaker Embedding Extraction"
        C
        D
        E
    end
    
    subgraph "Text-to-Speech Generation"
        A
        B
        F
    end
    
    subgraph "Voice Conversion"
        G
        H
    end
```

Sources: [openvoice/api.py:73-98](), [openvoice/api.py:114-139](), [openvoice/api.py:141-161]()

## Speaker Embedding Extraction

Speaker embedding extraction is a critical process in OpenVoice that captures the voice characteristics of a reference speaker. The `extract_se` method in the `ToneColorConverter` class handles this process.

### Process Flow

```mermaid
graph TD
    A["Reference Audio Files"] --> B["Load Audio"]
    B --> C["Convert to Tensor"]
    C --> D["Generate Spectrogram"]
    D --> E["Pass through Reference Encoder"]
    E --> F["Average Embeddings"]
    F --> G["Save/Return Speaker Embedding"]
```

Sources: [openvoice/api.py:114-139]()

### Example Usage

```python
from openvoice.api import ToneColorConverter

# Initialize converter
converter = ToneColorConverter(config_path="path/to/config.json")
converter.load_ckpt("path/to/checkpoint.pth")

# Extract speaker embedding
reference_files = ["reference1.wav", "reference2.wav"]  # Multiple files for better results
speaker_embedding = converter.extract_se(
    ref_wav_list=reference_files,
    se_save_path="speaker_embedding.pth"  # Optional: save embedding to file
)
```

## Cross-Lingual Voice Cloning

One of OpenVoice's key features is cross-lingual voice cloning, which allows generating speech in languages different from the reference audio. This is achieved through the following process:

```mermaid
graph TD
    A["Reference Audio (Any Language)"] --> B["ToneColorConverter.extract_se()"]
    B --> C["Target Speaker Embedding"]
    
    D["Input Text"] --> E["Detect Language"]
    E --> F["Apply Language Mark"]
    F --> G["BaseSpeakerTTS.tts()"]
    G --> H["Base Speaker Audio"]
    
    H --> I["ToneColorConverter.convert()"]
    C --> I
    I --> J["Voice-Cloned Output in Target Language"]
```

Sources: [openvoice/api.py:73-98](), [openvoice/api.py:114-139](), [openvoice/api.py:141-161]()

### Example Usage

```python
from openvoice.api import BaseSpeakerTTS, ToneColorConverter
import torch

# Initialize components
tts = BaseSpeakerTTS(config_path="path/to/tts_config.json")
tts.load_ckpt("path/to/tts_checkpoint.pth")

converter = ToneColorConverter(config_path="path/to/converter_config.json")
converter.load_ckpt("path/to/converter_checkpoint.pth")

# Extract speaker embedding from reference audio (can be in any language)
target_se = converter.extract_se(["reference_speaker.wav"])

# Generate base speech in target language
base_audio_path = "base_speech.wav"
tts.tts(
    text="Hello, this is a test.",
    output_path=base_audio_path,
    speaker="base_speaker",
    language="English"
)

# Load base speaker embedding
base_se = torch.load("path/to/base_speaker_embedding.pth")

# Convert to target voice
converter.convert(
    audio_src_path=base_audio_path,
    src_se=base_se,
    tgt_se=target_se,
    output_path="voice_cloned_output.wav"
)
```

## Audio Processing and Utilities

OpenVoice includes several utility functions for audio processing, such as:

1. `audio_numpy_concat` - Concatenates audio segments with silence
2. `add_watermark` - Adds watermarks to audio
3. `detect_watermark` - Detects watermarks in audio

These functions are used internally by the main API classes but can also be accessed directly for custom processing pipelines.

```python
# Example: Adding a watermark to an existing audio file
import librosa
from openvoice.api import ToneColorConverter

# Load audio
audio, sr = librosa.load("input.wav", sr=16000)

# Initialize converter with watermarking
converter = ToneColorConverter(config_path="path/to/config.json", enable_watermark=True)
converter.load_ckpt("path/to/checkpoint.pth")

# Add watermark
watermarked_audio = converter.add_watermark(audio, "OpenVoice Generated")

# Save watermarked audio
import soundfile as sf
sf.write("watermarked_audio.wav", watermarked_audio, sr)
```

Sources: [openvoice/api.py:162-201]()

---

