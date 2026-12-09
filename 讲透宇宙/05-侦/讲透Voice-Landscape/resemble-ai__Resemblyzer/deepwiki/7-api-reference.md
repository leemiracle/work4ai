<!-- source: DeepWiki mcp.deepwiki.com · repo resemble-ai/Resemblyzer · page 7 API Reference · fetched 2026-12-09 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [resemblyzer/__init__.py](resemblyzer/__init__.py)
- [resemblyzer/audio.py](resemblyzer/audio.py)
- [resemblyzer/voice_encoder.py](resemblyzer/voice_encoder.py)

</details>



This page provides a comprehensive reference for all public APIs in the Resemblyzer library. For an overview of the library and its purpose, see [Overview](#1). For installation instructions, see [Installation & Setup](#2).

## Core Classes and Functions

```mermaid
classDiagram
    class "VoiceEncoder" {
        +__init__(device, verbose, weights_fpath)
        +forward(mels)
        +compute_partial_slices(n_samples, rate, min_coverage)
        +embed_utterance(wav, return_partials, rate, min_coverage)
        +embed_speaker(wavs)
    }
    
    class "Audio Functions" {
        +preprocess_wav(fpath_or_wav, source_sr)
        +wav_to_mel_spectrogram(wav)
        +trim_long_silences(wav)
        +normalize_volume(wav, target_dBFS, increase_only, decrease_only)
    }
    
    "VoiceEncoder" --> "Audio Functions" : uses
```

Sources: [resemblyzer/voice_encoder.py](), [resemblyzer/audio.py]()

## VoiceEncoder

The central class for generating voice embeddings from audio input.

### Constructor

```python
VoiceEncoder(device=None, verbose=True, weights_fpath=None)
```

**Parameters:**
- `device`: Union[str, torch.device] - The device to run the model on. If None, uses CUDA if available, otherwise CPU.
- `verbose`: bool - Whether to print loading information.
- `weights_fpath`: Union[Path, str] - Path to a custom model file. If None, uses the built-in "pretrained.pt" model.

Sources: [resemblyzer/voice_encoder.py:12-49]()

### Methods

#### forward

```python
forward(mels: torch.FloatTensor)
```

Computes embeddings for a batch of mel spectrograms.

**Parameters:**
- `mels`: torch.FloatTensor - A batch of mel spectrograms of shape (batch_size, n_frames, n_channels)

**Returns:**
- torch.FloatTensor - Embeddings of shape (batch_size, embedding_size), L2-normalized to the range [0, 1]

Sources: [resemblyzer/voice_encoder.py:51-64]()

#### compute_partial_slices

```python
compute_partial_slices(n_samples: int, rate, min_coverage)
```

Static method that computes where to split an utterance into partial segments.

**Parameters:**
- `n_samples`: int - Number of samples in the waveform
- `rate`: float - How many partial utterances per second (default: 1.3)
- `min_coverage`: float - Minimum coverage threshold for including the last partial utterance (default: 0.75)

**Returns:**
- Tuple - Waveform slices and mel spectrogram slices as lists of array slices

Sources: [resemblyzer/voice_encoder.py:67-117]()

#### embed_utterance

```python
embed_utterance(wav: np.ndarray, return_partials=False, rate=1.3, min_coverage=0.75)
```

Computes an embedding for a single utterance by averaging embeddings of partial utterances.

**Parameters:**
- `wav`: np.ndarray - Preprocessed utterance waveform
- `return_partials`: bool - Whether to return partial embeddings
- `rate`: float - How many partial utterances per second
- `min_coverage`: float - Minimum coverage threshold

**Returns:**
- np.ndarray - The utterance embedding of shape (model_embedding_size,)
- If `return_partials=True`: also returns partial embeddings and wav slices

Sources: [resemblyzer/voice_encoder.py:119-164]()

#### embed_speaker

```python
embed_speaker(wavs: List[np.ndarray], **kwargs)
```

Computes the embedding for a collection of wavs from the same speaker.

**Parameters:**
- `wavs`: List[np.ndarray] - List of preprocessed waveforms
- `**kwargs`: Additional arguments for embed_utterance()

**Returns:**
- np.ndarray - The speaker embedding of shape (model_embedding_size,)

Sources: [resemblyzer/voice_encoder.py:166-177]()

## Audio Processing Functions

```mermaid
flowchart TD
    subgraph "Audio Processing Pipeline"
        A["Raw Audio"] --> B["preprocess_wav()"]
        B --> C["normalize_volume()"]
        B --> D["trim_long_silences()"]
        C --> E["Preprocessed Waveform"]
        D --> E
        E --> F["wav_to_mel_spectrogram()"]
        F --> G["Mel Spectrogram"]
        G --> H["VoiceEncoder.forward()"]
        H --> I["Voice Embedding"]
    end
```

Sources: [resemblyzer/audio.py](), [resemblyzer/voice_encoder.py]()

### preprocess_wav

```python
preprocess_wav(fpath_or_wav: Union[str, Path, np.ndarray], source_sr: Optional[int]=None)
```

Applies preprocessing operations to a waveform either on disk or in memory.

**Parameters:**
- `fpath_or_wav`: Union[str, Path, np.ndarray] - Either a filepath to an audio file or the waveform as a numpy array
- `source_sr`: Optional[int] - If passing a waveform, the original sampling rate

**Returns:**
- np.ndarray - Preprocessed waveform resampled to match library hyperparameters

Sources: [resemblyzer/audio.py:13-39]()

### wav_to_mel_spectrogram

```python
wav_to_mel_spectrogram(wav)
```

Derives a mel spectrogram from a preprocessed audio waveform.

**Parameters:**
- `wav`: np.ndarray - Preprocessed audio waveform

**Returns:**
- np.ndarray - Mel spectrogram of shape (n_frames, n_mels)

Sources: [resemblyzer/audio.py:42-54]()

### trim_long_silences

```python
trim_long_silences(wav)
```

Ensures segments without voice remain no longer than a threshold.

**Parameters:**
- `wav`: np.ndarray - Raw waveform as a numpy array of floats

**Returns:**
- np.ndarray - Same waveform with silences trimmed away

Sources: [resemblyzer/audio.py:57-97]()

### normalize_volume

```python
normalize_volume(wav, target_dBFS, increase_only=False, decrease_only=False)
```

Normalizes the volume of an audio waveform.

**Parameters:**
- `wav`: np.ndarray - Audio waveform
- `target_dBFS`: float - Target dB Full Scale level
- `increase_only`: bool - Only increase volume if needed
- `decrease_only`: bool - Only decrease volume if needed

**Returns:**
- np.ndarray - Volume-normalized waveform

Sources: [resemblyzer/audio.py:100-108]()

## Voice Embedding Process

```mermaid
sequenceDiagram
    participant "Client Code" as C
    participant "AudioProcessing" as A
    participant "VoiceEncoder" as V
    
    C->>A: preprocess_wav(audio_file)
    A->>A: normalize_volume()
    A->>A: trim_long_silences()
    A->>C: preprocessed_wav
    
    C->>V: create VoiceEncoder()
    V->>V: load pretrained model
    
    C->>V: embed_utterance(preprocessed_wav)
    V->>V: compute_partial_slices()
    V->>A: wav_to_mel_spectrogram()
    A->>V: mel spectrogram
    V->>V: forward(mels)
    V->>C: embedding
```

Sources: [resemblyzer/voice_encoder.py](), [resemblyzer/audio.py]()

## Import Structure

```mermaid
graph LR
    subgraph "Public API"
        A["resemblyzer.__init__"]
        B["VoiceEncoder"]
        C["preprocess_wav"]
        D["wav_to_mel_spectrogram"]
        E["trim_long_silences"]
        F["normalize_volume"]
        G["sampling_rate"]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    A --> F
    A --> G
```

Sources: [resemblyzer/__init__.py:1-6]()

## Usage Examples

### Basic Usage

To generate an embedding for a voice:

```python
from resemblyzer import VoiceEncoder, preprocess_wav
from pathlib import Path

# Preprocess the wav file
wav_path = Path("path/to/audio.wav")
wav = preprocess_wav(wav_path)

# Create the encoder
encoder = VoiceEncoder()

# Generate the embedding
embedding = encoder.embed_utterance(wav)
print(embedding)  # 256-dimensional embedding vector
```

Sources: [README.md:46-58]()

### Speaker Verification

To compare two voices for verification:

```python
from resemblyzer import VoiceEncoder, preprocess_wav
import numpy as np

# Preprocess both wav files
wav1 = preprocess_wav("speaker1_sample.wav")
wav2 = preprocess_wav("unknown_sample.wav")

# Create the encoder
encoder = VoiceEncoder()

# Generate embeddings
embed1 = encoder.embed_utterance(wav1)
embed2 = encoder.embed_utterance(wav2)

# Compute similarity (cosine similarity)
similarity = np.dot(embed1, embed2)
print(f"Similarity score: {similarity:.3f}")

# Verify speaker (example threshold)
threshold = 0.75
is_same_speaker = similarity > threshold
print(f"Same speaker: {is_same_speaker}")
```

Sources: [README.md:29-34]()

## Key Hyperparameters

The following table lists the key hyperparameters used in the library:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `sampling_rate` | Audio sampling rate | 16000 Hz |
| `mel_window_length` | Window length for mel spectrogram | 25 ms |
| `mel_window_step` | Window step for mel spectrogram | 10 ms |
| `mel_n_channels` | Number of mel channels | 40 |
| `model_hidden_size` | LSTM hidden size | 256 |
| `model_embedding_size` | Dimension of output embeddings | 256 |
| `model_num_layers` | Number of LSTM layers | 3 |
| `vad_window_length` | Window length for voice activity detection | 30 ms |
| `vad_moving_average_width` | Moving average width for VAD | 8 |
| `vad_max_silence_length` | Maximum silence length in VAD | 6 |
| `audio_norm_target_dBFS` | Target dB Full Scale for normalization | -30 |

Sources: [resemblyzer/hparams.py]() (inferred from usage)

---

