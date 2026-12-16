<!-- source: DeepWiki mcp.deepwiki.com · repo SYSTRAN/faster-whisper · page 5 Audio Processing Pipeline · fetched 2026-11-19 -->

# Audio Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [faster_whisper/audio.py](faster_whisper/audio.py)
- [faster_whisper/feature_extractor.py](faster_whisper/feature_extractor.py)
- [faster_whisper/vad.py](faster_whisper/vad.py)
- [tests/data/stereo_diarization.wav](tests/data/stereo_diarization.wav)

</details>



## Purpose and Scope

The Audio Processing Pipeline transforms raw audio files into model-ready features through three sequential stages: audio decoding, voice activity detection (optional), and feature extraction. This page provides an overview of the complete pipeline and how the stages interact.

For detailed documentation of each stage:
- **Audio Decoding**: See page 5.1 for `decode_audio()` function, format support, and resampling
- **Voice Activity Detection**: See page 5.2 for `VadOptions`, `get_speech_timestamps()`, and speech segmentation
- **Feature Extraction**: See page 5.3 for `FeatureExtractor` class, mel spectrogram generation, and STFT processing

## Three-Stage Processing Pipeline

The audio processing pipeline consists of three stages that transform raw audio files into mel spectrograms suitable for the Whisper encoder:

### Pipeline Architecture

**Stage 1: Audio Decoding (decode_audio)**
```mermaid
flowchart LR
    INPUT["Audio File<br/>MP3/WAV/FLAC/etc"] --> decode_audio["decode_audio()<br/>faster_whisper/audio.py"]
    decode_audio --> PyAV["av.open()<br/>PyAV Container"]
    PyAV --> AudioResampler["av.audio.resampler.AudioResampler<br/>format=s16, rate=16000"]
    AudioResampler --> numpy_array["np.ndarray<br/>float32, 16kHz, mono"]
```

**Stage 2: Voice Activity Detection (get_speech_timestamps)**
```mermaid
flowchart LR
    numpy_array["np.ndarray<br/>from decode_audio()"] --> get_speech_timestamps["get_speech_timestamps()<br/>faster_whisper/vad.py"]
    get_speech_timestamps --> SileroVADModel["SileroVADModel<br/>silero_vad_v6.onnx"]
    SileroVADModel --> speech_chunks["List[dict]<br/>{'start': int, 'end': int}"]
    speech_chunks --> collect_chunks["collect_chunks()<br/>merge to max_duration"]
    collect_chunks --> filtered_audio["Filtered Audio Segments<br/>speech only"]
```

**Stage 3: Feature Extraction (FeatureExtractor.__call__)**
```mermaid
flowchart LR
    filtered_audio["Audio Segments<br/>np.ndarray"] --> FeatureExtractor["FeatureExtractor.__call__()<br/>faster_whisper/feature_extractor.py"]
    FeatureExtractor --> stft_method["stft()<br/>n_fft=400, hop_length=160"]
    stft_method --> mel_filters["mel_filters @ magnitudes<br/>80 mel bins"]
    mel_filters --> log_spec["log10 + normalization<br/>[-4, 4] range"]
    log_spec --> mel_spectrogram["Log-Mel Spectrogram<br/>(80, n_frames)"]
```

Sources: [faster_whisper/audio.py:19-76](), [faster_whisper/vad.py:51-217](), [faster_whisper/feature_extractor.py:198-230]()

### Complete Pipeline Data Flow

**Complete Audio Processing Pipeline**
```mermaid
graph TD
    subgraph "Stage 1: decode_audio"
        A["Audio File Input"] --> B["decode_audio()"]
        B --> C["av.open()"]
        C --> D["_ignore_invalid_frames()"]
        D --> E["_group_frames()"]
        E --> F["_resample_frames()"]
        F --> G["np.ndarray<br/>float32, 16kHz"]
    end
    
    subgraph "Stage 2: VAD (Optional)"
        G --> H{"VAD Enabled?"}
        H -->|Yes| I["get_speech_timestamps()"]
        H -->|No| M["Full Audio"]
        I --> J["SileroVADModel"]
        J --> K["Speech Chunks"]
        K --> L["collect_chunks()"]
        L --> M
    end
    
    subgraph "Stage 3: Feature Extraction"
        M --> N["FeatureExtractor()"]
        N --> O["stft()"]
        O --> P["get_mel_filters()"]
        P --> Q["Log-Mel Spectrogram"]
    end
    
    Q --> R["WhisperModel.encode()"]
    R --> S["CTranslate2 Inference"]
```

Sources: [faster_whisper/audio.py](), [faster_whisper/vad.py](), [faster_whisper/feature_extractor.py]()

## Stage 1: Audio Decoding Overview

The `decode_audio()` function in [faster_whisper/audio.py:19-76]() handles audio file decoding using PyAV, which bundles FFmpeg libraries. This stage converts various audio formats (MP3, WAV, FLAC, M4A, OGG, etc.) into standardized numpy arrays.

### Key Components

| Component | Location | Purpose |
|-----------|----------|---------|
| `decode_audio()` | [faster_whisper/audio.py:19-76]() | Main decoding function |
| `av.open()` | PyAV library | Opens audio containers |
| `AudioResampler` | PyAV library | Resamples to 16kHz |
| `_ignore_invalid_frames()` | [faster_whisper/audio.py:79-88]() | Error handling for corrupted frames |
| `_group_frames()` | [faster_whisper/audio.py:91-102]() | Batches frames using AudioFifo |
| `_resample_frames()` | [faster_whisper/audio.py:105-108]() | Applies resampling |

### Audio Standardization

All audio is converted to a standardized format:

| Property | Value | Reason |
|----------|-------|--------|
| Sample Rate | 16,000 Hz | Whisper model requirement |
| Data Type | `float32` | Numpy processing standard |
| Channels | Mono (default) | Model input format |
| Value Range | [-1.0, 1.0] | Normalized audio levels |

The conversion from 16-bit integer to float32 is performed via: `audio.astype(np.float32) / 32768.0` at [faster_whisper/audio.py:69]()

**For detailed documentation of audio decoding implementation, see page 5.1.**

Sources: [faster_whisper/audio.py:19-76]()

## Stage 2: Voice Activity Detection Overview

The VAD stage uses the Silero VAD v6 model to identify speech segments and remove silence, reducing processing time by up to 50%. This stage is optional but enabled by default in `BatchedInferencePipeline`.

### Key Components

| Component | Location | Purpose |
|-----------|----------|---------|
| `get_speech_timestamps()` | [faster_whisper/vad.py:51-217]() | Detects speech segments |
| `VadOptions` | [faster_whisper/vad.py:14-49]() | Configuration dataclass |
| `SileroVADModel` | [faster_whisper/vad.py:329-385]() | ONNX-based VAD model |
| `get_vad_model()` | [faster_whisper/vad.py:322-326]() | Cached model loader |
| `collect_chunks()` | [faster_whisper/vad.py:220-277]() | Merges chunks to max_duration |
| `SpeechTimestampsMap` | [faster_whisper/vad.py:280-319]() | Maps filtered to original timestamps |

### VAD Configuration

The `VadOptions` dataclass controls speech detection behavior:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `threshold` | 0.5 | Speech probability threshold |
| `neg_threshold` | `threshold - 0.15` | Silence threshold |
| `min_speech_duration_ms` | 0 | Minimum speech chunk length |
| `max_speech_duration_s` | `inf` | Maximum speech chunk length |
| `min_silence_duration_ms` | 2000 | Minimum silence to split segments |
| `speech_pad_ms` | 400 | Padding around speech segments |

**For detailed VAD implementation and configuration, see page 5.2.**

Sources: [faster_whisper/vad.py:14-49](), [faster_whisper/vad.py:51-217]()

## Stage 3: Feature Extraction Overview

The `FeatureExtractor` class generates log-mel spectrograms from audio arrays using Short-Time Fourier Transform (STFT) and mel filter banks. These spectrograms are the direct input to the Whisper encoder.

### Key Components

| Component | Location | Purpose |
|-----------|----------|---------|
| `FeatureExtractor` | [faster_whisper/feature_extractor.py:4-231]() | Main feature extraction class |
| `FeatureExtractor.__call__()` | [faster_whisper/feature_extractor.py:198-230]() | Computes log-mel spectrogram |
| `stft()` | [faster_whisper/feature_extractor.py:67-196]() | Short-Time Fourier Transform |
| `get_mel_filters()` | [faster_whisper/feature_extractor.py:24-65]() | Generates mel filter bank |

### Feature Extraction Parameters

The `FeatureExtractor` is initialized with parameters that match Whisper's requirements:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `feature_size` | 80 | Number of mel frequency bins |
| `sampling_rate` | 16000 | Input audio sample rate |
| `hop_length` | 160 | STFT hop length (10ms) |
| `chunk_length` | 30 | Audio chunk duration in seconds |
| `n_fft` | 400 | FFT window size |

### Output Format

The feature extractor produces log-mel spectrograms with shape `(80, n_frames)`:
- **80 mel bins**: Frequency dimension
- **n_frames**: Time dimension (depends on audio length)
- **Value range**: Normalized to approximately [-4, 4]

The normalization is performed at [faster_whisper/feature_extractor.py:226-228]():
```
log_spec = log10(clip(mel_spec, min=1e-10))
log_spec = max(log_spec, log_spec.max() - 8.0)
log_spec = (log_spec + 4.0) / 4.0
```

**For detailed feature extraction implementation, see page 5.3.**

Sources: [faster_whisper/feature_extractor.py:4-231]()

## Pipeline Integration and Usage

The audio processing pipeline is invoked by both `WhisperModel` and `BatchedInferencePipeline` during transcription:

### Integration in WhisperModel

**WhisperModel Transcription Flow with Audio Processing**
```mermaid
flowchart TD
    A["WhisperModel.transcribe()"] --> B["decode_audio()<br/>if audio is file path"]
    B --> C{"VAD enabled?"}
    C -->|Yes| D["get_speech_timestamps()"]
    C -->|No| E["Full audio array"]
    D --> F["SpeechTimestampsMap"]
    F --> G["FeatureExtractor()"]
    E --> G
    G --> H["self.encode()<br/>CTranslate2"]
    H --> I["self.generate_segments()"]
```

Sources: [faster_whisper/transcribe.py]()

### Integration in BatchedInferencePipeline

**BatchedInferencePipeline Processing Flow**
```mermaid
flowchart TD
    A["BatchedInferencePipeline.transcribe()"] --> B["decode_audio()"]
    B --> C["get_speech_timestamps()<br/>VAD always enabled"]
    C --> D["collect_chunks()<br/>max_duration"]
    D --> E["For each chunk"]
    E --> F["FeatureExtractor()"]
    F --> G["Batch features"]
    G --> H["model.generate()<br/>Parallel inference"]
```

Sources: [faster_whisper/transcribe.py]()

### Usage Patterns

**Pattern 1: File Path Input**
```python
# Automatic audio decoding from file path
model = WhisperModel("base")
segments, info = model.transcribe("audio.mp3")
```

**Pattern 2: Pre-decoded Audio**
```python
# Manual audio decoding with custom parameters
audio = decode_audio("audio.mp3", sampling_rate=16000)
segments, info = model.transcribe(audio)
```

**Pattern 3: With VAD Filtering**
```python
# Enable VAD to skip silence
from faster_whisper.vad import VadOptions
segments, info = model.transcribe(
    "audio.mp3",
    vad_filter=True,
    vad_parameters=VadOptions(threshold=0.5)
)
```

**Pattern 4: Stereo Split for Diarization**
```python
# Separate left/right channels
left, right = decode_audio("stereo.wav", split_stereo=True)
```

Sources: [faster_whisper/audio.py:19-76](), [faster_whisper/vad.py:14-49]()

## Performance Characteristics

The audio processing pipeline has different performance profiles for each stage:

### Stage Performance

| Stage | Processing Time | Bottleneck | Optimization |
|-------|----------------|------------|--------------|
| Audio Decoding | ~0.1-0.5s per file | I/O and FFmpeg decoding | Use pre-decoded audio for repeated processing |
| VAD (optional) | ~0.05-0.2s per minute | ONNX inference (CPU only) | Adjust `threshold` to balance accuracy vs speed |
| Feature Extraction | ~0.01-0.05s per minute | STFT computation | Minimal overhead, pure numpy operations |

### Memory Usage

| Component | Memory Footprint |
|-----------|------------------|
| Audio array (1 min) | ~1.9 MB (16kHz float32 mono) |
| VAD model | ~2 MB (loaded once, cached) |
| Mel spectrogram (1 min) | ~0.5 MB (80 x 3000 float32) |

### VAD Impact

When VAD is enabled, the pipeline processes only speech segments:

- **Typical speech ratio**: 50-70% of total audio
- **Processing time reduction**: 30-50%
- **Accuracy impact**: Minimal (may miss whispered or low-volume speech)

Sources: [faster_whisper/vad.py](), [faster_whisper/audio.py](), [faster_whisper/feature_extractor.py]()

## Utility Functions

The audio processing module includes utility functions for array manipulation:

### pad_or_trim Function

The `pad_or_trim()` function ensures mel feature arrays match the encoder's expected dimensions:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `array` | `numpy.ndarray` | Required | Input array to modify |
| `length` | `int` | `3000` | Target length (30 seconds at 10ms hop) |
| `axis` | `int` | `-1` | Axis to pad/trim |

This function is used at [faster_whisper/audio.py:111-123]() to handle audio segments that are shorter or longer than 30 seconds.

Sources: [faster_whisper/audio.py:111-123]()

## Integration with Transcription Pipeline

The audio processing output integrates with other system components:

### Downstream Components

```mermaid
flowchart LR
    decode_audio["decode_audio()<br/>Audio Processing"] --> FeatureExtractor["FeatureExtractor<br/>Mel Spectrograms"]
    decode_audio --> VAD["Voice Activity Detection<br/>Speech Segmentation"]
    FeatureExtractor --> WhisperModel["WhisperModel<br/>Transcription"]
    VAD --> WhisperModel
    FeatureExtractor --> BatchedInferencePipeline["BatchedInferencePipeline<br/>Batch Processing"]
    VAD --> BatchedInferencePipeline
```

The processed audio arrays serve as input for:
- Mel spectrogram generation in the feature extraction pipeline
- Voice activity detection for speech segmentation
- Direct input to transcription models for inference

Sources: [faster_whisper/audio.py:1-124]()

---

