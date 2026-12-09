<!-- source: DeepWiki mcp.deepwiki.com · repo jianfch/stable-ts · page 5 Audio Processing Pipeline · fetched 2026-12-09 -->

# Audio Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [stable_whisper/whisper_word_level/original_whisper.py](stable_whisper/whisper_word_level/original_whisper.py)

</details>



This document covers the audio processing capabilities within the `stable-ts` library. Audio processing is a critical component that handles loading, preprocessing, and enhancing audio files before they are fed into the transcription engine. For information about the transcription engine itself, see [Architecture and Core Components](#2).

## 1. Overview

The audio processing system in `stable-ts` is responsible for:

1. Loading audio from various sources (files, URLs, bytes, tensors)
2. Converting audio to a consistent format for transcription
3. Enhancing audio quality through voice isolation and denoising
4. Identifying speech segments using voice activity detection
5. Providing both synchronous and streaming APIs for audio processing

### Audio Processing Pipeline

```mermaid
flowchart TD
    Input["Audio Input\n(file, URL, bytes, tensor)"] --> LoadAudio["load_audio() / load_source()"]
    LoadAudio --> Streaming{"Streaming?"}
    Streaming -->|"Yes"| AudioLoader["AudioLoader class\nChunked processing"]
    Streaming -->|"No"| PrepAudio["prep_audio()\nEntire file processing"]
    
    PrepAudio --> Denoising{"Apply Denoiser?"}
    AudioLoader --> ChunkProcessing["Process audio chunks"]
    ChunkProcessing --> Denoising
    
    Denoising -->|"Yes"| DenoisingModel["Denoiser Models:\n- Demucs\n- DFNet\n- NoiseReduce"]
    Denoising -->|"No"| VoiceFreq{"Filter Voice Frequencies?"}
    
    DenoisingModel --> VoiceFreq
    VoiceFreq -->|"Yes"| FreqFilter["voice_freq_filter()\n200-5000 Hz"]
    VoiceFreq -->|"No"| Output["Processed Audio\n(torch.Tensor)"]
    
    FreqFilter --> Output
```

Sources: [stable_whisper/audio/__init__.py:74-149]()

## 2. Audio Loading System

The audio loading system handles various audio sources and formats, converting them to the standardized format required by Whisper models: 16kHz mono audio as a PyTorch tensor.

### 2.1 Core Functions

The primary function for loading and processing audio is `prep_audio()`, which handles:

- Loading audio from files, URLs, bytes or tensors
- Applying denoising if requested
- Filtering for voice frequencies if requested
- Returning a standardized torch.Tensor

```python
# Example usage of prep_audio
from stable_whisper.audio import prep_audio

# Basic audio loading
audio = prep_audio("path/to/audio.mp3")

# With denoising
audio = prep_audio("path/to/audio.mp3", denoiser="demucs")

# With voice frequency filtering
audio = prep_audio("path/to/audio.mp3", only_voice_freq=True)
```

Sources: [stable_whisper/audio/__init__.py:74-149]()

### 2.2 AudioLoader Class

The `AudioLoader` class provides a more advanced interface for loading audio, with support for:

- Streaming audio in chunks
- Processing very large files without loading them completely into memory
- Seeking to specific positions in the audio
- Loading only specific sections of audio

```mermaid
classDiagram
    class AudioLoader {
        +source: Union[str, np.ndarray, torch.Tensor, bytes]
        +buffer_size: int
        +sr: int
        +stream: bool
        +denoiser: Optional[str]
        +only_voice_freq: bool
        +next_chunk(seek: int, size: Optional[int]) -> torch.Tensor
        +next_valid_chunk(seek: int, size: Optional[int]) -> Tuple[torch.Tensor, int]
        +get_duration(ndigits: int) -> float
        +terminate()
    }
```

Sources: [stable_whisper/audio/__init__.py:152-638]()

### 2.3 Streaming Flow

When using `AudioLoader` for streaming, the following sequence occurs:

```mermaid
sequenceDiagram
    participant Client
    participant AudioLoader
    participant FFmpeg
    participant Denoiser
    
    Client->>AudioLoader: Create loader(source, options)
    AudioLoader->>FFmpeg: Start subprocess for streaming
    
    loop Until all audio processed
        Client->>AudioLoader: next_chunk(seek)
        AudioLoader->>FFmpeg: Read samples
        FFmpeg-->>AudioLoader: Raw audio bytes
        
        alt Denoising enabled
            AudioLoader->>Denoiser: Process audio
            Denoiser-->>AudioLoader: Denoised audio
        end
        
        alt Voice frequency filtering enabled
            AudioLoader->>AudioLoader: Apply voice_freq_filter
        end
        
        AudioLoader-->>Client: Processed audio chunk
    end
    
    Client->>AudioLoader: terminate()
    AudioLoader->>FFmpeg: Terminate subprocess
    AudioLoader->>AudioLoader: Save processed audio if needed
```

Sources: [stable_whisper/audio/__init__.py:402-430](), [stable_whisper/audio/__init__.py:552-591]()

## 3. Voice Isolation and Denoising

The library supports multiple voice isolation and denoising methods to improve transcription accuracy in noisy environments.

### 3.1 Supported Denoisers

`stable-ts` integrates with three denoising systems:

| Denoiser | Description | Implementation |
|----------|-------------|----------------|
| `demucs` | Facebook's audio source separation model | `demucs_audio()` |
| `dfnet` | Deep Filtering Network | `dfnet_audio()` |
| `noisereduce` | Spectral gating noise reduction | `noisereduce_audio()` |

The denoiser interface is standardized, allowing for easy selection between methods:

```mermaid
flowchart TD
    AudioInput["Audio Input"] --> DenoisingSelection["denoiser parameter"]
    
    DenoisingSelection -->|"denoiser='demucs'"| Demucs["demucs_audio()"]
    DenoisingSelection -->|"denoiser='dfnet'"| DFNet["dfnet_audio()"]
    DenoisingSelection -->|"denoiser='noisereduce'"| NoiseReduce["noisereduce_audio()"]
    
    Demucs & DFNet & NoiseReduce --> ProcessedAudio["Processed Audio"]
```

Sources: [stable_whisper/audio/__init__.py:10-12](), [stable_whisper/audio/__init__.py:19-23]()

### 3.2 Denoising Process

The denoising process occurs within the audio processing pipeline:

1. The appropriate denoiser model is loaded using the corresponding `load_X_model()` function
2. Audio is passed to the denoiser's processing function
3. The denoised audio is returned as a tensor

Denoising can be customized through additional options passed in the `denoiser_options` dictionary parameter.

Sources: [stable_whisper/audio/__init__.py:26-33](), [stable_whisper/audio/__init__.py:286-291]()

## 4. Voice Frequency Filtering

The `voice_freq_filter` function focuses on the frequency range where human speech is most prevalent (approximately 200-5000 Hz). This can improve transcription accuracy by reducing interference from non-speech frequencies.

Key aspects of voice frequency filtering:

- Applied when `only_voice_freq=True` is passed to audio processing functions
- Works independently or in combination with denoisers
- Implemented as a bandpass filter focused on speech frequencies
- Can significantly improve transcription in environments with low-frequency noise (HVAC, motors) or high-frequency noise (hissing)

Sources: [stable_whisper/audio/__init__.py:8](), [stable_whisper/audio/__init__.py:147-148]()

## 5. Integration with Transcription System

The audio processing system interfaces with the transcription engine through a standardized format:

```mermaid
flowchart LR
    subgraph "Audio Processing System"
        AudioLoading["load_audio() / AudioLoader"]
        Denoising["Voice Isolation / Denoising"]
        FrequencyFiltering["Voice Frequency Filtering"]
        
        AudioLoading --> Denoising
        Denoising --> FrequencyFiltering
    end
    
    subgraph "Transcription Engine"
        DecodingTaskStable["DecodingTaskStable class"]
        WhisperModel["Whisper Model Variants"]
        
        DecodingTaskStable --> WhisperModel
    end
    
    FrequencyFiltering -->|"Audio tensor\n(mono, 16kHz)"| DecodingTaskStable
    WhisperModel -->|"WhisperResult"| TranscriptionOutput["Transcription Output"]
```

The processed audio tensor is passed to the decoding system, which uses it for the transcription process. The audio processing system helps ensure optimal audio quality for accurate transcription.

Sources: [stable_whisper/audio/__init__.py:74-149](), [stable_whisper/decode.py:69-110]()

## 6. Usage Examples

### 6.1 Basic Audio Loading

```python
from stable_whisper.audio import prep_audio

# Load from file
audio = prep_audio("path/to/file.mp3")

# Load from URL
audio = prep_audio("https://example.com/audio.wav")

# Load with denoising
audio = prep_audio("path/to/file.mp3", denoiser="demucs")
```

### 6.2 Streaming Audio Processing

```python
from stable_whisper.audio import AudioLoader

# Create a streaming loader
loader = AudioLoader(
    "path/to/long_file.mp3", 
    buffer_size="30s",  # 30-second chunks
    stream=True,
    denoiser="dfnet"
)

# Process in chunks
chunk = loader.next_chunk(0)
while chunk is not None:
    # Process chunk
    # ...
    # Get next chunk
    chunk = loader.next_chunk(len(chunk))

# Clean up
loader.terminate()
```

### 6.3 Selective Section Loading

```python
from stable_whisper.audio import AudioLoader

# Load only specific sections of audio
loader = AudioLoader(
    "path/to/file.mp3",
    load_sections=[(10.5, 45.2), (60.0, 90.0)],  # Only load these time ranges
    denoiser="noisereduce"
)
```

## 7. Performance Considerations

When working with the audio processing system, consider the following performance factors:

| Feature | Performance Impact | When to Use |
|---------|-------------------|-------------|
| Streaming API | Lower memory usage | For very large files |
| Demucs denoiser | High CPU/GPU usage | For significantly noisy audio |
| DFNet denoiser | Medium CPU/GPU usage | For moderate noise removal |
| NoiseReduce | Low CPU usage | For light noise removal |
| Voice frequency filtering | Very low CPU usage | For focusing on speech frequencies |

For optimal performance with long audio files, use the `AudioLoader` class with appropriate `buffer_size` settings to control memory usage.

Sources: [stable_whisper/audio/__init__.py:152-291]()

---

