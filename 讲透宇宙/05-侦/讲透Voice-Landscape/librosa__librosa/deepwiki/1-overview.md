<!-- source: DeepWiki mcp.deepwiki.com · repo librosa/librosa · page 1 Overview · fetched 2026-12-09 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/environment-ci.yml](.github/environment-ci.yml)
- [.github/environment-docs.yml](.github/environment-docs.yml)
- [.github/environment-minimal.yml](.github/environment-minimal.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [README.md](README.md)
- [librosa/core/audio.py](librosa/core/audio.py)
- [librosa/core/pitch.py](librosa/core/pitch.py)
- [librosa/core/spectrum.py](librosa/core/spectrum.py)
- [setup.cfg](setup.cfg)
- [tests/test_core.py](tests/test_core.py)

</details>



librosa is a Python package for music and audio analysis. It provides the building blocks for creating Music Information Retrieval (MIR) systems and audio analysis applications through a comprehensive suite of functions for audio I/O, spectral processing, feature extraction, and visualization.

Sources: [README.md:1-11](), [setup.cfg:29-38]()

## Core Purpose

librosa is designed to provide standardized, well-tested implementations of common audio and music processing algorithms. The library serves three primary audiences:

1. **Researchers** conducting experiments in audio and music information retrieval
2. **Developers** building audio analysis applications and tools
3. **Musicians and audio engineers** analyzing and manipulating audio content programmatically

The library focuses on seven major functional areas:

1. **Audio I/O**: Loading audio files with format conversion and resampling via `librosa.load()` and `librosa.stream()`
2. **Time-Frequency Transforms**: STFT, inverse STFT, Constant-Q Transform (CQT), and Variable-Q Transform (VQT)
3. **Feature Extraction**: Spectral features (MFCC, mel spectrogram, chroma), rhythmic features, and timbral descriptors
4. **Rhythm Analysis**: Beat tracking, tempo estimation, and onset detection
5. **Structural Analysis**: Segmentation, self-similarity analysis, and decomposition techniques
6. **Audio Effects**: Time-stretching, pitch-shifting, harmonic-percussive source separation
7. **Visualization**: Specialized plotting functions for spectrograms, waveforms, and feature representations

For detailed installation instructions, see [Installation and Dependencies](#1.1). For explanations of core concepts like frames, hop length, and spectrograms, see [Key Concepts and Terminology](#1.2).

Sources: [README.md:1-11](), [librosa/core/audio.py:35-50](), [librosa/core/spectrum.py:36-51]()

## Design Philosophy

librosa is built on several key design principles:

### Modular Architecture
The library is organized into focused submodules, each handling a specific aspect of audio processing. This allows users to import only what they need and understand the library incrementally.

### NumPy-Native Operations
All audio data and features are represented as NumPy arrays, enabling seamless integration with the scientific Python ecosystem (SciPy, scikit-learn, matplotlib). Multi-channel audio is supported throughout via array broadcasting.

### Performance Optimization
Critical inner loops use Numba JIT compilation for near-native performance. The library also employs caching mechanisms to avoid redundant computation of expensive operations like STFT.

### Scientific Rigor
Implementations are based on published research with proper citations. Default parameters are chosen to work well for music signals sampled at 22050 Hz, though all parameters are configurable.

Sources: [librosa/core/spectrum.py:1-51](), [librosa/core/audio.py:1-50]()

## Module Organization

**Diagram: Module Structure with Key Functions**

```mermaid
graph TB
    subgraph "librosa.core"
        load["load()"]
        stream["stream()"]
        stft["stft()"]
        istft["istft()"]
        resample["resample()"]
    end
    
    subgraph "librosa.core (transforms)"
        cqt["cqt()"]
        vqt["vqt()"]
        piptrack["piptrack()"]
        yin["yin()"]
        pyin["pyin()"]
    end
    
    subgraph "librosa.feature"
        melspectrogram["melspectrogram()"]
        mfcc["mfcc()"]
        chroma_stft["chroma_stft()"]
        chroma_cqt["chroma_cqt()"]
        spectral_centroid["spectral_centroid()"]
        zero_crossing_rate["zero_crossing_rate()"]
    end
    
    subgraph "librosa.beat"
        beat_track["beat_track()"]
        tempo["tempo()"]
        plp["plp()"]
    end
    
    subgraph "librosa.onset"
        onset_detect["onset_detect()"]
        onset_strength["onset_strength()"]
    end
    
    subgraph "librosa.effects"
        time_stretch["time_stretch()"]
        pitch_shift["pitch_shift()"]
        hpss["hpss()"]
        trim["trim()"]
    end
    
    subgraph "librosa.display"
        specshow["specshow()"]
        waveshow["waveshow()"]
    end
    
    load --> stft
    stft --> melspectrogram
    stft --> chroma_stft
    stft --> onset_strength
    melspectrogram --> mfcc
    onset_strength --> onset_detect
    onset_strength --> beat_track
    stft --> specshow
```

Sources: [librosa/core/audio.py:35-50](), [librosa/core/spectrum.py:36-51](), [librosa/core/pitch.py:23]()

### Core Modules

| Module | Primary Functions | Description |
|--------|------------------|-------------|
| `librosa.core.audio` | `load()`, `stream()`, `resample()`, `to_mono()` | Audio I/O and basic signal manipulation. Functions are accessible at top-level `librosa.*` |
| `librosa.core.spectrum` | `stft()`, `istft()`, `magphase()`, `phase_vocoder()`, `reassigned_spectrogram()` | Short-time Fourier transform and spectral processing |
| `librosa.core.constantq` | `cqt()`, `icqt()`, `hybrid_cqt()`, `vqt()` | Constant-Q and Variable-Q transforms for musical pitch analysis |
| `librosa.core.pitch` | `piptrack()`, `yin()`, `pyin()`, `estimate_tuning()` | Pitch detection and tuning estimation |
| `librosa.feature` | `melspectrogram()`, `mfcc()`, `chroma_stft()`, `spectral_centroid()` | Feature extraction for spectral, timbral, and tonal analysis |
| `librosa.beat` | `beat_track()`, `tempo()`, `plp()` | Tempo estimation and beat tracking |
| `librosa.onset` | `onset_detect()`, `onset_strength()`, `onset_backtrack()` | Onset detection and transient analysis |
| `librosa.effects` | `time_stretch()`, `pitch_shift()`, `hpss()`, `trim()`, `remix()` | Time-domain audio effects and transformations |
| `librosa.decompose` | `hpss()`, `nn_filter()` | Source separation and matrix decomposition |
| `librosa.segment` | `recurrence_matrix()`, `lag_to_recurrence()`, `agglomerative()` | Structural segmentation and similarity analysis |
| `librosa.display` | `specshow()`, `waveshow()` | Visualization with domain-appropriate axis formatting |
| `librosa.util` | `frame()`, `normalize()`, `pad_center()`, `peak_pick()` | Array utilities and helper functions |
| `librosa.filters` | `mel()`, `chroma()`, `constant_q()` | Filter bank construction |

Sources: [librosa/core/audio.py:35-50](), [librosa/core/spectrum.py:36-51](), [librosa/core/pitch.py:23]()

## Typical Usage Patterns

**Diagram: Common Audio Analysis Workflows**

```mermaid
flowchart TB
    subgraph Input["Input Layer"]
        audiofile["Audio File<br/>(MP3, WAV, FLAC)"]
        array["NumPy Array<br/>(pre-loaded)"]
    end
    
    subgraph IO["I/O Layer"]
        load["librosa.load()<br/>soundfile backend"]
        stream["librosa.stream()<br/>block generator"]
    end
    
    subgraph Transform["Transform Layer"]
        stft["librosa.stft()<br/>n_fft=2048"]
        cqt["librosa.cqt()<br/>bins_per_octave=12"]
        melspec["librosa.feature.melspectrogram()<br/>n_mels=128"]
    end
    
    subgraph Features["Feature Extraction"]
        mfcc["librosa.feature.mfcc()<br/>n_mfcc=13"]
        chroma["librosa.feature.chroma_stft()<br/>n_chroma=12"]
        spectral["librosa.feature.spectral_centroid()"]
        onsetre["librosa.onset.onset_strength()"]
    end
    
    subgraph Analysis["Analysis"]
        onset["librosa.onset.onset_detect()"]
        beat["librosa.beat.beat_track()"]
        tempo_est["librosa.beat.tempo()"]
        segment["librosa.segment.recurrence_matrix()"]
    end
    
    subgraph Viz["Visualization"]
        specshow["librosa.display.specshow()<br/>y_axis='mel', x_axis='time'"]
        waveshow["librosa.display.waveshow()"]
    end
    
    audiofile --> load
    array --> stream
    load --> stft
    load --> cqt
    stft --> melspec
    melspec --> mfcc
    stft --> chroma
    stft --> spectral
    stft --> onsetre
    onsetre --> onset
    onsetre --> beat
    onsetre --> tempo_est
    chroma --> segment
    stft --> specshow
    load --> waveshow
```

Sources: [librosa/core/audio.py:56-199](), [librosa/core/spectrum.py:54-227]()

### Use Case 1: Music Classification
Load audio → Extract MFCCs → Train classifier (with scikit-learn)

### Use Case 2: Beat Tracking
Load audio → Compute onset strength → Detect beats → Align to musical structure

### Use Case 3: Pitch Analysis
Load audio → CQT or piptrack → Extract pitch contours → Analyze melody

### Use Case 4: Audio Effects
Load audio → STFT → Phase vocoder → Time-stretch or pitch-shift → ISTFT

Sources: [librosa/core/audio.py:56-199](), [librosa/core/spectrum.py:54-627]()

## Technical Foundation

### Data Representation
All audio and feature data in librosa are represented as NumPy `ndarray` objects:

- **Audio signals**: 1D arrays `[n_samples]` for mono, or `[n_channels, n_samples]` for multi-channel
- **Spectrograms**: 2D complex arrays `[n_frequency_bins, n_frames]` from `stft()`
- **Features**: 2D float arrays `[n_features, n_frames]` from `feature.*` functions
- **Multi-channel support**: Most functions support leading channel dimensions via broadcasting

Sources: [librosa/core/audio.py:56-67](), [librosa/core/spectrum.py:55-227]()

### Performance Characteristics

librosa employs several optimization strategies:

**Numba JIT Compilation**: Critical loops in `stft()`, `istft()`, pitch tracking, and utility functions use `@jit` or `@guvectorize` decorators for compiled performance.

**Caching System**: Expensive operations cache results using the `@cache` decorator. For example, `stft()` caches at level 20, `istft()` at level 30. Cache behavior is controlled via `LIBROSA_CACHE_DIR` environment variable.

**Sparse Matrices**: Functions like `segment.recurrence_matrix()` use `scipy.sparse` for memory-efficient similarity computation.

**Block Processing**: `stream()` enables processing of large files that don't fit in memory by yielding fixed-size blocks.

Sources: [librosa/core/spectrum.py:54-55](), [librosa/core/spectrum.py:393-394](), [librosa/core/audio.py:290-475]()

### Backend Flexibility

librosa supports multiple backends for critical operations:

| Operation | Backends | Default |
|-----------|----------|---------|
| Resampling | `soxr`, `resampy`, `scipy`, `samplerate` | `soxr_hq` |
| FFT | NumPy, SciPy (via `get_fftlib()`) | Auto-detected |
| Audio I/O | `soundfile`, `audioread` | `soundfile` |

The `res_type` parameter in `resample()` allows choosing different resampling algorithms with speed/quality trade-offs: `soxr_hq` (high quality), `soxr_qq` (fast), `kaiser_best`, `scipy`, `polyphase`, etc.

Sources: [librosa/core/audio.py:514-688](), [setup.cfg:65-81]()

### Multi-Channel Processing

librosa supports multi-channel audio throughout the pipeline:

```python
# Stereo input
y_stereo, sr = librosa.load('audio.wav', mono=False)  # shape: (2, n_samples)

# Multi-channel STFT
D = librosa.stft(y_stereo)  # shape: (2, n_freq_bins, n_frames)

# Channel-wise feature extraction
mfcc = librosa.feature.mfcc(y=y_stereo, sr=sr)  # shape: (2, n_mfcc, n_frames)
```

Broadcasting is used to apply operations across channels automatically.

Sources: [librosa/core/audio.py:56-67](), [librosa/core/spectrum.py:84-227]()

## Installation

librosa is distributed via PyPI and conda-forge:

```bash
# Using pip
pip install librosa

# Using conda
conda install -c conda-forge librosa
```

**Minimum Requirements**: Python 3.8 or later, NumPy 1.22.3 or later.

For detailed installation instructions, dependency management, and handling optional backends (ffmpeg for MP3 support, resampy, samplerate), see [Installation and Dependencies](#1.1).

Sources: [README.md:49-104](), [setup.cfg:62-84]()

## Dependencies and Ecosystem Integration

librosa integrates with the scientific Python ecosystem through several core dependencies:

| Dependency | Version Requirement | Purpose |
|-----------|-------------------|---------|
| `numpy` | ≥ 1.22.3 | Array operations, data structures |
| `scipy` | ≥ 1.6.0 | Signal processing (`scipy.signal`), FFT, filtering |
| `scikit-learn` | ≥ 1.1.0 | Clustering, decomposition (e.g., NMF) |
| `numba` | ≥ 0.51.0 | JIT compilation for performance-critical code |
| `soundfile` | ≥ 0.12.1 | Audio I/O via libsndfile |
| `soxr` | ≥ 0.3.2 | High-quality audio resampling (default) |
| `audioread` | ≥ 2.1.9 | Fallback audio decoding (deprecated) |
| `joblib` | ≥ 1.0 | Caching and parallelization |
| `matplotlib` | ≥ 3.5.0 | Visualization (optional, for `display` module) |

**Optional Dependencies**:
- `resampy` ≥ 0.2.2: Alternative resampling backend
- `samplerate`: SRC-based resampling backend

The library is tested across Python 3.8-3.13 on Linux, macOS, and Windows platforms.

Sources: [setup.cfg:65-81](), [.github/environment-ci.yml:5-34](), [.github/workflows/ci.yml:20-68]()

## Getting Started

A basic example of using librosa to track beats in an audio file:

```python
# Load an audio file
y, sr = librosa.load(librosa.example('nutcracker'))

# Track beats
tempo, beat_frames = librosa.beat.beat_track(y=y, sr=sr)

# Convert frames to time
beat_times = librosa.frames_to_time(beat_frames, sr=sr)

print(f'Estimated tempo: {tempo:.2f} beats per minute')
```

For a more detailed introduction to using librosa, including advanced examples, refer to the official documentation and tutorials.

Sources: [tutorial.rst:67-135]()

## Development and Community

librosa is an open-source project with an active community. It is developed by a team of contributors focusing on audio and music information retrieval applications. For contributing to the project, see [Contributing to librosa](#10).

Sources: [AUTHORS.md:1-125](), [README.md:180-186]()

---

