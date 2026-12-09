# Page: Overview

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

# Page: Installation and Dependencies

# Installation and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.coveragerc](.coveragerc)
- [.github/environment-ci.yml](.github/environment-ci.yml)
- [.github/environment-docs.yml](.github/environment-docs.yml)
- [.github/environment-minimal.yml](.github/environment-minimal.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [README.md](README.md)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)

</details>



This document provides comprehensive instructions for installing librosa and managing its dependencies. It covers installation via package managers (pip and conda), building from source, and platform-specific requirements for audio backends. For information about the testing and CI infrastructure, see [Testing and CI Pipeline](#10.2). For package distribution configuration details, see [Package Configuration and Build System](#10.1).

## Purpose and Scope

This page documents the installation process for librosa, including:
- Installation methods via PyPI, conda-forge, and from source
- Required and optional dependency specifications
- Audio backend requirements (soundfile and audioread)
- Platform-specific system dependencies
- Python version compatibility (3.8-3.13)
- Verification procedures

## Installation Methods

### PyPI Installation

The simplest installation method uses pip to install librosa from the Python Package Index:

```bash
python -m pip install librosa
```

This installs the latest stable release with all required dependencies automatically resolved.

**Sources:** [README.md:52-57]()

### Conda Installation

For users with Anaconda or Miniconda, librosa is available through conda-forge:

```bash
conda install -c conda-forge librosa
```

The conda installation method is recommended when working with audio libraries, as it automatically handles platform-specific binary dependencies like `libsndfile` for the `soundfile` backend.

**Sources:** [README.md:59-64]()

### Building from Source

For development or when installing unreleased versions, librosa can be installed from source:

```bash
# Clone repository
git clone https://github.com/librosa/librosa.git
python -m pip install -e librosa

# Or from downloaded archive
unzip librosa.zip
python -m pip install -e librosa
```

The `-e` flag installs in editable mode, allowing modifications to take effect without reinstallation. The legacy `setup.py build` and `setup.py install` commands are still supported but pip-based installation is preferred.

Verification after installation:

```python
import librosa
librosa.show_versions()
```

This prints the software environment including versions of all dependencies.

**Sources:** [README.md:66-101](), [setup.py:1-4]()

### Installation Pathways

```mermaid
graph TB
    User["User"]
    
    PyPI["PyPI Installation<br/>pip install librosa"]
    Conda["Conda Installation<br/>conda install -c conda-forge"]
    Source["Source Installation<br/>pip install -e ."]
    
    LibrosaPackage["librosa Package"]
    
    Verify["Verification<br/>librosa.show_versions()"]
    
    User -->|"python -m pip install"| PyPI
    User -->|"conda install"| Conda
    User -->|"git clone + pip"| Source
    
    PyPI --> LibrosaPackage
    Conda --> LibrosaPackage
    Source --> LibrosaPackage
    
    LibrosaPackage --> Verify
    
    PyPI -.->|"resolves"| CoreDeps["Core Dependencies<br/>numpy, scipy, numba, etc."]
    Conda -.->|"includes"| SystemDeps["System Libraries<br/>libsndfile, ffmpeg"]
    Source -.->|"requires"| ExistingEnv["Existing Python Env"]
```

**Sources:** [README.md:49-101]()

## Core Dependencies

### Required Dependencies

All required dependencies are specified in [setup.cfg:65-81]() and automatically installed when librosa is installed:

| Package | Minimum Version | Purpose |
|---------|----------------|---------|
| `numpy` | 1.22.3 | Array operations and mathematical functions |
| `scipy` | 1.6.0 | Signal processing and scientific computing |
| `numba` | 0.51.0 | Just-in-time compilation for performance optimization |
| `scikit-learn` | 1.1.0 | Machine learning algorithms (clustering, decomposition) |
| `joblib` | 1.0 | Parallel processing utilities |
| `soundfile` | 0.12.1 | Primary audio I/O backend via libsndfile |
| `audioread` | 2.1.9 | Fallback audio I/O for additional format support |
| `soxr` | 0.3.2 | High-quality audio resampling |
| `pooch` | 1.1 | Data file management and example audio retrieval |
| `decorator` | 4.3.0 | Function decorator utilities |
| `typing_extensions` | 4.1.1 | Backported type hints for older Python versions |
| `lazy_loader` | 0.1 | Deferred module imports for faster startup |
| `msgpack` | 1.0 | Serialization for cached data structures |

For Python 3.13+, additional standard library modules are required:
- `standard-aifc`: AIFF/AIFC audio file support
- `standard-sunau`: Sun AU audio file support

These modules were removed from the Python standard library in 3.13 and must be installed separately.

**Sources:** [setup.cfg:65-81]()

### Python Version Support

Librosa supports Python 3.8 through 3.13 as specified in [setup.cfg:82]() and verified by the CI matrix in [.github/workflows/ci.yml:20-68]():

```mermaid
graph LR
    subgraph "Python Version Support"
        Py38["Python 3.8<br/>Minimal deps"]
        Py39["Python 3.9"]
        Py310["Python 3.10"]
        Py311["Python 3.11"]
        Py312["Python 3.12"]
        Py313["Python 3.13<br/>+standard-aifc<br/>+standard-sunau"]
    end
    
    subgraph "Platforms Tested"
        Ubuntu["Ubuntu<br/>x86_64 & ARM64"]
        MacOS["macOS"]
        Windows["Windows"]
    end
    
    Py38 -.->|"tested on"| Ubuntu
    Py39 -.->|"tested on"| Ubuntu
    Py310 -.->|"tested on"| Ubuntu
    Py311 -.->|"tested on"| Ubuntu
    Py312 -.->|"tested on"| Ubuntu
    Py313 -.->|"tested on"| Ubuntu
    Py313 -.->|"tested on"| MacOS
    Py313 -.->|"tested on"| Windows
```

**Sources:** [setup.cfg:55-60, 82](), [.github/workflows/ci.yml:20-68]()

## Optional Dependencies

Librosa defines three optional dependency groups in [setup.cfg:91-116]():

### Display Dependencies

Required for visualization functions in `librosa.display`:

```bash
python -m pip install librosa[display]
```

- `matplotlib` >= 3.5.0

### Testing Dependencies

Required for running the test suite:

```bash
python -m pip install librosa[tests]
```

- `matplotlib` >= 3.5.0
- `pytest`: Test framework
- `pytest-cov`: Coverage reporting
- `pytest-mpl`: Matplotlib plot testing
- `packaging` >= 20.0
- `samplerate`: Alternative resampling backend
- `resampy` >= 0.2.2: Alternative resampling backend
- `types-decorator`: Type stubs for mypy

### Documentation Dependencies

Required for building documentation:

```bash
python -m pip install librosa[docs]
```

- `sphinx` != 1.3.1
- `sphinx_rtd_theme` >= 1.2.0
- `sphinx-multiversion` >= 0.2.3
- `sphinx-gallery` >= 0.7
- `sphinx-copybutton` >= 0.5.2
- `numpydoc`: NumPy-style docstring support
- `sphinxcontrib-svg2pdfconverter`: SVG to PDF conversion
- `sphinxcontrib-googleanalytics` >= 0.4
- `mir_eval` >= 0.5: Music information retrieval evaluation
- `presets`: Configuration preset system
- `ipython` >= 7.0

**Sources:** [setup.cfg:91-116]()

## Dependency Architecture

```mermaid
graph TB
    subgraph "External Dependencies"
        NumPy["numpy>=1.22.3<br/>Array operations"]
        SciPy["scipy>=1.6.0<br/>Signal processing"]
        Numba["numba>=0.51.0<br/>JIT compilation"]
        SKLearn["scikit-learn>=1.1.0<br/>ML algorithms"]
    end
    
    subgraph "Audio I/O Layer"
        Soundfile["soundfile>=0.12.1<br/>Primary backend"]
        Audioread["audioread>=2.1.9<br/>Fallback backend"]
    end
    
    subgraph "Supporting Libraries"
        SOXR["soxr>=0.3.2<br/>Resampling"]
        Joblib["joblib>=1.0<br/>Parallelization"]
        Pooch["pooch>=1.1<br/>Data retrieval"]
        Msgpack["msgpack>=1.0<br/>Serialization"]
        LazyLoader["lazy_loader>=0.1<br/>Import optimization"]
        Decorator["decorator>=4.3.0<br/>API decorators"]
        TypingExt["typing_extensions>=4.1.1<br/>Type hints"]
    end
    
    subgraph "Librosa Core"
        CoreAudio["librosa.core.audio<br/>load, resample"]
        CoreSpectrum["librosa.core.spectrum<br/>stft, istft"]
        Features["librosa.feature<br/>Feature extraction"]
        Effects["librosa.effects<br/>Audio manipulation"]
    end
    
    NumPy --> CoreAudio
    NumPy --> CoreSpectrum
    SciPy --> CoreSpectrum
    Numba --> CoreAudio
    Numba --> CoreSpectrum
    SKLearn --> Features
    
    Soundfile --> CoreAudio
    Audioread --> CoreAudio
    SOXR --> CoreAudio
    Joblib --> Features
    Pooch --> CoreAudio
    
    CoreAudio --> CoreSpectrum
    CoreSpectrum --> Features
    CoreAudio --> Effects
```

**Sources:** [setup.cfg:65-81]()

## Audio Backend Requirements

### Primary Backend: soundfile

The `soundfile` package provides the primary audio I/O functionality through libsndfile. As of version 0.12.1, soundfile supports MP3 files natively. Earlier versions (< 0.11) do not support MP3 and will cause librosa to fall back to audioread.

#### Platform-Specific libsndfile Installation

When installing via pip on Linux, `libsndfile` must be installed separately as a system package:

**Ubuntu/Debian:**
```bash
sudo apt-get install libsndfile1
```

**Fedora/RHEL:**
```bash
sudo yum install libsndfile
```

The conda installation automatically includes libsndfile, eliminating this requirement.

**Sources:** [README.md:113-118]()

### Fallback Backend: audioread

The `audioread` library provides fallback support for audio formats not handled by soundfile, particularly for:
- MP3 files (when using soundfile < 0.11)
- Additional formats via ffmpeg or GStreamer

Audioread requires external programs for decoding:

#### ffmpeg Installation

**Conda:**
```bash
conda install -c conda-forge ffmpeg
```

**Ubuntu/Debian:**
```bash
apt-get install ffmpeg
```

**Fedora/RHEL:**
```bash
yum install ffmpeg
```

**macOS:**
```bash
brew install ffmpeg
```

**Windows:**
Download binaries from https://www.gyan.dev/ffmpeg/builds/

#### GStreamer Installation (Alternative)

**Ubuntu/Debian:**
```bash
apt-get install gstreamer1.0-plugins-base gstreamer1.0-plugins-ugly
```

**Fedora/RHEL:**
```bash
yum install gstreamer1.0-plugins-base gstreamer1.0-plugins-ugly
```

**macOS:**
```bash
brew install gstreamer
```

**Windows:**
Download binaries from https://gstreamer.freedesktop.org/

For GStreamer on Python, install Python bindings:
```bash
python -m pip install pygobject
```

**Sources:** [README.md:120-174]()

### Audio Backend Decision Flow

```mermaid
graph TB
    LoadCall["librosa.load() called"]
    
    CheckSoundfile{"soundfile available<br/>and supports format?"}
    UseSoundfile["Use soundfile<br/>via libsndfile"]
    
    CheckAudioread{"audioread available?"}
    UseAudioread["Use audioread"]
    
    CheckFFmpeg{"ffmpeg/GStreamer<br/>installed?"}
    DecodeFFmpeg["Decode via ffmpeg<br/>or GStreamer"]
    
    LoadFail["Load fails<br/>with error"]
    
    Success["Audio loaded<br/>as numpy array"]
    
    LoadCall --> CheckSoundfile
    CheckSoundfile -->|"Yes"| UseSoundfile
    CheckSoundfile -->|"No"| CheckAudioread
    
    UseSoundfile --> Success
    
    CheckAudioread -->|"Yes"| UseAudioread
    CheckAudioread -->|"No"| LoadFail
    
    UseAudioread --> CheckFFmpeg
    CheckFFmpeg -->|"Yes"| DecodeFFmpeg
    CheckFFmpeg -->|"No"| LoadFail
    
    DecodeFFmpeg --> Success
```

**Sources:** [README.md:109-125]()

## Environment Configuration Files

The repository includes multiple conda environment specifications for different use cases:

### Minimal Dependencies (environment-minimal.yml)

Tests the minimum supported versions on Python 3.8:

```mermaid
graph LR
    MinimalEnv["environment-minimal.yml"]
    
    Py38["Python 3.8"]
    MinVersions["Minimum Versions:<br/>audioread==2.1.9<br/>scipy==1.6.0<br/>numba==0.51.0<br/>numpy==1.22.3<br/>..."]
    
    Testing["pytest + coverage<br/>+ matplotlib 3.5.0"]
    
    MinimalEnv --> Py38
    MinimalEnv --> MinVersions
    MinimalEnv --> Testing
```

This environment is used in CI to ensure backward compatibility with minimum supported versions.

**Sources:** [.github/environment-minimal.yml:1-34](), [.github/workflows/ci.yml:24-28]()

### CI Dependencies (environment-ci.yml)

Specifies dependencies for continuous integration testing across Python 3.9-3.13:

- Uses minimum version constraints (>=) rather than exact pins
- Includes both required and optional testing dependencies
- Includes ffmpeg for audio decoding tests
- Includes multiple resampling backends (soxr, resampy, samplerate)

**Sources:** [.github/environment-ci.yml:1-34](), [.github/workflows/ci.yml:30-68]()

### Documentation Dependencies (environment-docs.yml)

Extends CI dependencies with documentation-specific packages:

- Sphinx and extensions for documentation generation
- sphinx-multiversion for versioned documentation
- sphinx-gallery for example execution
- mir_eval for music information retrieval examples
- Constrains numpy to <1.24.0 for documentation build compatibility

**Sources:** [.github/environment-docs.yml:1-37]()

## Platform-Specific Dependencies

### Linux

Additional system packages may be required:

```bash
# For libsamplerate backend (CI testing)
sudo apt-get install libsamplerate0

# For soundfile (if installing via pip)
sudo apt-get install libsndfile1
```

**Sources:** [.github/workflows/ci.yml:87-98]()

### macOS

Homebrew packages for audio backends:

```bash
# For libsamplerate backend (CI testing)
brew install libsamplerate

# For soundfile (included in conda)
brew install libsndfile
```

**Sources:** [.github/workflows/ci.yml:95-97](), [README.md:156-164]()

### Windows

Windows requires additional considerations:

1. **Temporary directory path length**: CI creates short temp paths to avoid Windows path length limitations:
   ```
   C:\tmp
   ```
   
2. **Binary dependencies**: Audio backends (ffmpeg, GStreamer) must be downloaded as pre-built binaries and added to PATH.

**Sources:** [.github/workflows/ci.yml:75-85](), [README.md:166-174]()

## Dependency Resolution Matrix

The following table summarizes how dependencies are resolved across installation methods:

| Dependency Type | pip (PyPI) | conda (conda-forge) | Source (pip -e) |
|----------------|------------|---------------------|-----------------|
| Python packages | ✓ Automatic | ✓ Automatic | ✓ Automatic |
| libsndfile | ✗ Manual OS install | ✓ Included | ✗ Manual OS install |
| ffmpeg | ✗ Manual OS install | ✓ Optional install | ✗ Manual OS install |
| libsamplerate | ✗ Manual OS install | ✓ Optional install | ✗ Manual OS install |
| Python 3.8-3.13 | ✓ Supported | ✓ Supported | ✓ Supported |

**Sources:** [README.md:49-118](), [setup.cfg:65-82]()

## Verification and Troubleshooting

### Version Information

After installation, verify the environment:

```python
import librosa
librosa.show_versions()
```

This function (callable from v0.10.2+) displays:
- librosa version
- Python version
- NumPy, SciPy, and other dependency versions
- System information

**Sources:** [README.md:76-81]()

### Common Issues

1. **MP3 Loading Fails**: Ensure `soundfile >= 0.12.1` or install ffmpeg/GStreamer for audioread backend
2. **Module Not Found (soundfile)**: Install libsndfile system package on Linux
3. **Import Errors on Python 3.13**: Install `standard-aifc` and `standard-sunau` packages
4. **Slow Import Times**: Verify `lazy_loader` is installed for deferred imports

**Sources:** [README.md:111-125](), [setup.cfg:79-80]()

### CI Test Matrix

The continuous integration system validates installation across:

- **Python versions**: 3.8, 3.9, 3.10, 3.11, 3.12, 3.13
- **Operating systems**: Ubuntu (x86_64, ARM64), macOS, Windows
- **Dependency strategies**: 
  - Minimal versions (Python 3.8)
  - Latest compatible versions (Python 3.9-3.13)
  - Flexible vs. strict channel priority (conda)

**Sources:** [.github/workflows/ci.yml:15-68]()

---

# Page: Key Concepts and Terminology

# Key Concepts and Terminology

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [librosa/core/audio.py](librosa/core/audio.py)
- [librosa/core/constantq.py](librosa/core/constantq.py)
- [librosa/core/pitch.py](librosa/core/pitch.py)
- [librosa/core/spectrum.py](librosa/core/spectrum.py)
- [librosa/filters.py](librosa/filters.py)
- [tests/test_constantq.py](tests/test_constantq.py)
- [tests/test_core.py](tests/test_core.py)
- [tests/test_filters.py](tests/test_filters.py)

</details>



## Purpose and Scope

This document introduces the fundamental concepts and terminology used throughout the librosa library. Understanding these core concepts is essential for effectively using librosa's audio processing capabilities. This page serves as a foundation for the more detailed documentation of specific components covered in later sections. For installation instructions, see [Installation](#1.1), and for the overall system architecture, see [Overview](#1).

## Audio Representation Fundamentals

### Time Series and Sampling Rate

In librosa, audio signals are typically represented as time series data:

- **Time series (y)**: A one-dimensional NumPy array where each value represents the amplitude of the waveform at a specific point in time.
- **Sampling rate (sr)**: The number of samples per second in the time series, measured in Hz (typically 22050 Hz by default in librosa).

```mermaid
graph LR
    AudioFile["Audio File"] --> |"librosa.load"| TimeSeries["Time Series (y)"]
    AudioFile --> |"librosa.load"| SR["Sampling Rate (sr)"]
    TimeSeries --> ProcessingPipeline["Processing Pipeline"]
    SR --> ProcessingPipeline
```

Sources: [docs/glossary.rst:6-13](), [docs/tutorial.rst:104-108]()

### Frames, Windows, and Hops

Audio processing in librosa is often performed on short segments of audio called frames:

- **Frame**: A short slice of a time series used for analysis, typically corresponding to a single column of a spectrogram.
- **Frame length (n_fft)**: The number of samples in an analysis window, typically a power of 2 (e.g., 2048).
- **Window**: A vector used to weight samples within a frame when computing a spectrogram, reducing spectral leakage.
- **Window length (win_length)**: The width of the window function (e.g., Hann window).
- **Hop length**: The number of samples between successive frames (e.g., 512 by default).

```mermaid
graph TD
    subgraph "Frame-Based Processing"
        Audio["Audio Signal (y)"] --> |"Divide into frames"| Frames["Frames"]
        Frames --> |"Apply window function"| WindowedFrames["Windowed Frames"]
        WindowedFrames --> |"Process each frame"| ProcessedFrames["Processed Frames"]
    end
    
    subgraph "Key Parameters"
        FrameLength["Frame Length (n_fft)"]
        WindowLength["Window Length (win_length)"]
        HopLength["Hop Length (hop_length)"]
    end
    
    FrameLength -.-> Frames
    WindowLength -.-> WindowedFrames
    HopLength -.-> Frames
```

Sources: [docs/glossary.rst:16-35](), [docs/tutorial.rst:117-119]()

## Time-Frequency Representations

### Spectrograms

A spectrogram represents the distribution of frequency content in an audio signal over time:

- **Spectrogram (S)**: A matrix where rows represent frequency bins and columns represent time frames.
- **Complex spectrogram (D)**: Output of the Short-Time Fourier Transform (STFT), containing both magnitude and phase information.
- **Magnitude spectrogram**: The absolute values of the complex spectrogram, typically used for feature extraction.

### Short-Time Fourier Transform (STFT)

The STFT is the foundation for many audio processing tasks in librosa:

```mermaid
flowchart LR
    Y["Audio Signal (y)"] --> |"librosa.stft"| D["Complex Spectrogram (D)"]
    D --> |"librosa.magphase"| S["Magnitude Spectrogram (S)"]
    D --> |"librosa.magphase"| P["Phase Spectrogram"]
    D --> |"librosa.istft"| Y2["Reconstructed Audio"]
```

Sources: [docs/glossary.rst:37-41]()

### Filter Banks and Time-Frequency Analysis

Filter banks transform spectrograms into more perceptually relevant representations:

- **Mel filter bank**: Models human auditory perception by applying triangular filters on a mel scale.
- **Chroma filter bank**: Maps spectral energy to the 12 pitch classes of Western music.

```mermaid
flowchart TD
    S["Magnitude Spectrogram"] --> |"librosa.filters.mel"| MelS["Mel Spectrogram"]
    S --> |"librosa.filters.chroma"| ChromaS["Chromagram"]
    
    subgraph "Constant-Q Processing"
        Y["Audio Signal (y)"] --> |"librosa.cqt"| CQT["Constant-Q Transform"]
        Y --> |"librosa.vqt"| VQT["Variable-Q Transform"]
        CQT --> |"librosa.feature.chroma_cqt"| ChromaCQT["Chroma CQT"]
    end
```

Sources: [docs/tutorial.rst:174-176](), [docs/tutorial.rst:238-240]()

## Feature Extraction

Librosa provides various functions for extracting meaningful features from audio signals:

### Spectral Features

- **MFCCs (Mel-Frequency Cepstral Coefficients)**: Compact representation of the spectral envelope, widely used in music and speech processing.
- **Chroma**: Represents the distribution of energy across the 12 pitch classes.
- **Spectral contrast**: Measures the difference between peaks and valleys in the spectrum.
- **Spectral centroid**: Represents the "center of mass" of the spectrum.
- **Spectral bandwidth**: Measures the width of the spectrum around its centroid.
- **Spectral flatness**: Measures how noise-like (versus tone-like) a sound is.

```mermaid
flowchart LR
    subgraph "Input Representations"
        Y["Audio Signal (y)"]
        S["Magnitude Spectrogram"]
        MelS["Mel Spectrogram"]
    end
    
    subgraph "Feature Extraction"
        Y --> |"librosa.feature.zero_crossing_rate"| ZCR["Zero Crossing Rate"]
        S --> |"librosa.feature.spectral_centroid"| Centroid["Spectral Centroid"]
        S --> |"librosa.feature.spectral_bandwidth"| Bandwidth["Spectral Bandwidth"]
        S --> |"librosa.feature.spectral_contrast"| Contrast["Spectral Contrast"]
        S --> |"librosa.feature.spectral_flatness"| Flatness["Spectral Flatness"]
        MelS --> |"librosa.feature.mfcc"| MFCC["MFCC"]
        Y --> |"librosa.feature.chroma_*"| Chroma["Chroma Features"]
    end
```

Sources: [librosa/feature/__init__.py:7-27]()

### Rhythm Features

- **Onset strength**: Measures the strength of note onsets at each frame.
- **Tempogram**: Represents the local autocorrelation of the onset strength envelope.
- **Fourier tempogram**: The short-time Fourier transform of the onset strength envelope.
- **Tempo**: Estimated tempo in beats per minute (BPM).

```mermaid
flowchart TD
    Y["Audio Signal (y)"] --> |"librosa.onset.onset_strength"| OE["Onset Envelope"]
    OE --> |"librosa.feature.tempogram"| TG["Tempogram"]
    OE --> |"librosa.feature.fourier_tempogram"| FTG["Fourier Tempogram"]
    TG --> |"librosa.feature.tempo"| Tempo["Tempo (BPM)"]
    TG --> |"librosa.feature.tempogram_ratio"| TGR["Tempogram Ratio"]
```

Sources: [librosa/feature/rhythm.py:22-656](), [docs/glossary.rst:43-46]()

### Feature Manipulation

- **Delta features**: First-order differences of features across time, capturing temporal dynamics.
- **Stack memory**: Stacks features with their deltas to create a richer representation.
- **Feature synchronization**: Aggregates features between specific time points (e.g., between beats).

```mermaid
flowchart LR
    Features["Feature Matrix"] --> |"librosa.feature.delta"| Delta["Delta Features"]
    Features --> |"librosa.feature.stack_memory"| SM["Stacked Memory"]
    Features --> |"librosa.util.sync"| Sync["Beat-Synchronized Features"]
```

Sources: [librosa/feature/__init__.py:39-47](), [docs/tutorial.rst:217-222]()

## Structural Analysis

### Segmentation and Decomposition

- **Harmonic-Percussive Source Separation (HPSS)**: Separates an audio signal into harmonic (tonal) and percussive (transient) components.

```mermaid
flowchart LR
    Y["Audio Signal (y)"] --> |"librosa.effects.hpss"| Harmonic["Harmonic Component"]
    Y --> |"librosa.effects.hpss"| Percussive["Percussive Component"]
```

Sources: [docs/tutorial.rst:156-157](), [docs/tutorial.rst:191-205]()

## Audio Effects and Transformations

- **Time stretching**: Changes the duration of an audio signal without affecting its pitch.
- **Pitch shifting**: Changes the pitch of an audio signal without affecting its duration.

## Visualization

Librosa provides tools for visualizing audio data and features:

- **Spectrogram visualization**: `librosa.display.specshow` for displaying spectrograms with appropriate axes.
- **Waveform visualization**: For displaying the time-domain signal.

## Common Processing Pipeline

A typical processing workflow in librosa might include:

```mermaid
flowchart TD
    AudioFile["Audio File"] --> |"librosa.load"| AudioData["Audio Data (y, sr)"]
    AudioData --> STFT["STFT (librosa.stft)"]
    STFT --> MagSpec["Magnitude Spectrogram"]
    
    subgraph "Feature Extraction"
        MagSpec --> MelSpec["Mel Spectrogram"]
        MelSpec --> MFCC["MFCCs (librosa.feature.mfcc)"]
        MagSpec --> Chroma["Chroma (librosa.feature.chroma_stft)"]
        AudioData --> Onset["Onset Strength (librosa.onset.onset_strength)"]
        Onset --> Beat["Beat Tracking (librosa.beat.beat_track)"]
        Onset --> Tempo["Tempo Estimation (librosa.feature.tempo)"]
    end
    
    subgraph "Applications"
        MFCC --> Classification["Music Classification"]
        Chroma --> KeyDetection["Key Detection"]
        Beat --> StructuralAnalysis["Structural Analysis"]
        Tempo --> TempoClassification["Tempo Classification"]
    end
```

Sources: [docs/tutorial.rst:68-91](), [docs/tutorial.rst:146-186]()

## Key Data Structures and Parameters

| Concept | Variable Name | Typical Type | Description |
|---------|--------------|--------------|-------------|
| Time series | `y` | numpy.ndarray (1D) | Audio waveform data |
| Sampling rate | `sr` | float | Number of samples per second (e.g., 22050) |
| Hop length | `hop_length` | int | Number of samples between frames (e.g., 512) |
| Frame length | `n_fft` | int | Number of samples per frame (e.g., 2048) |
| Window length | `win_length` | int | Length of the window function (e.g., 1024) |
| Spectrogram | `S` | numpy.ndarray (2D) | Real-valued time-frequency representation |
| Complex spectrogram | `D` | numpy.ndarray (2D) | Complex-valued STFT output |
| Onset envelope | `onset_envelope` | numpy.ndarray (1D) | Strength of onsets over time |
| Beat frames | `beat_frames` | numpy.ndarray (1D) | Frame indices of detected beats |
| Tempo | `tempo` | float | Estimated beats per minute |

Sources: [docs/glossary.rst:1-52]()

## Input/Output Formats

Librosa supports various audio file formats through different backends:

- **soundfile**: Primary backend for audio I/O (WAV, FLAC, OGG, etc.)
- **audioread**: Legacy backend for additional codec support (MP3, etc.)

For advanced usage, including streaming large files, see [Advanced I/O Use Cases](#3).

Sources: [docs/ioformats.rst:8-141]()

---

# Page: Core Audio Processing Pipeline

# Core Audio Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [librosa/core/audio.py](librosa/core/audio.py)
- [librosa/core/pitch.py](librosa/core/pitch.py)
- [librosa/core/spectrum.py](librosa/core/spectrum.py)
- [tests/test_core.py](tests/test_core.py)

</details>



## Purpose and Scope

The Core Audio Processing Pipeline provides the foundational layer for all audio and music analysis in librosa. This page documents the three primary subsystems that enable loading, transforming, and analyzing audio signals at the lowest level:

- **Audio I/O and Signal Manipulation**: Loading audio files, resampling, format conversion, and basic signal operations
- **STFT and Spectral Transforms**: Time-frequency representations via Short-Time Fourier Transform and related operations  
- **Pitch Detection and Analysis**: Fundamental frequency estimation and tuning analysis

For higher-level feature extraction built on these primitives, see [Feature Extraction](#4). For constant-Q and variable-Q transforms, see [Filter Banks and Time-Frequency Analysis](#3).

**Sources:** [librosa/core/audio.py:1-50](), [librosa/core/spectrum.py:1-51](), [librosa/core/pitch.py:1-23]()

## System Architecture

The core audio processing pipeline is organized into three main modules, each providing a distinct set of capabilities that build upon external numerical computing libraries.

```mermaid
graph TB
    subgraph External["External Dependencies"]
        NumPy["numpy<br/>Arrays & Math"]
        SciPy["scipy.signal<br/>Signal Processing"]
        Numba["numba<br/>JIT Compilation"]
        SF["soundfile<br/>Audio I/O"]
        Soxr["soxr<br/>Resampling"]
    end
    
    subgraph Core["librosa.core Module"]
        Audio["audio.py<br/>load(), resample(), to_mono()<br/>stream(), autocorrelate(), lpc()<br/>zero_crossings(), clicks()"]
        Spectrum["spectrum.py<br/>stft(), istft(), magphase()<br/>phase_vocoder(), reassigned_spectrogram()<br/>power_to_db(), griffinlim()"]
        Pitch["pitch.py<br/>piptrack(), yin(), pyin()<br/>estimate_tuning(), pitch_tuning()"]
    end
    
    NumPy --> Audio
    NumPy --> Spectrum
    NumPy --> Pitch
    
    SciPy --> Audio
    SciPy --> Spectrum
    SciPy --> Pitch
    
    Numba --> Audio
    Numba --> Pitch
    
    SF --> Audio
    Soxr --> Audio
    
    Audio --> Spectrum
    Audio --> Pitch
    Spectrum --> Pitch
```

**Sources:** [librosa/core/audio.py:1-50](), [librosa/core/spectrum.py:1-34](), [librosa/core/pitch.py:1-23]()

## Module Organization

Each module in the core pipeline serves a specific role in the audio processing workflow:

| Module | Primary Functions | Key Capabilities |
|--------|------------------|------------------|
| `audio.py` | `load`, `stream`, `resample`, `to_mono` | Audio I/O, format conversion, signal conditioning |
| `spectrum.py` | `stft`, `istft`, `magphase`, `phase_vocoder` | Time-frequency analysis, spectral transformations |
| `pitch.py` | `piptrack`, `yin`, `pyin`, `estimate_tuning` | Pitch estimation, fundamental frequency tracking |

**Sources:** [librosa/core/audio.py:35-50](), [librosa/core/spectrum.py:36-51](), [librosa/core/pitch.py:23]()

## Audio I/O and Signal Manipulation

The `audio` module provides the entry point for all audio processing workflows. The primary function `load()` handles file I/O via `soundfile` (with `audioread` fallback), automatically performing resampling and mono conversion as needed.

### Core Functions

```mermaid
graph LR
    subgraph Input["Audio Input"]
        File["Audio File<br/>WAV, MP3, OGG, etc."]
        Array["NumPy Array<br/>Pre-loaded"]
    end
    
    subgraph IO["librosa.core.audio"]
        Load["load()<br/>File → Array + SR"]
        Stream["stream()<br/>Generator-based<br/>Block Processing"]
        GetSR["get_samplerate()<br/>Query SR"]
        GetDur["get_duration()<br/>Query Duration"]
    end
    
    subgraph Preprocessing["Signal Preprocessing"]
        Resample["resample()<br/>Sample Rate Conversion<br/>Multiple Backends"]
        ToMono["to_mono()<br/>Channel Averaging"]
        Autocorr["autocorrelate()<br/>Bounded Lag"]
        LPC["lpc()<br/>Linear Prediction<br/>Burg Method"]
        ZC["zero_crossings()<br/>Sign Change Detection"]
    end
    
    subgraph Synthesis["Signal Synthesis"]
        Clicks["clicks()<br/>Click Track Generation"]
        Tone["tone()<br/>Pure Tone"]
        Chirp["chirp()<br/>Frequency Sweep"]
    end
    
    File --> Load
    File --> Stream
    File --> GetSR
    File --> GetDur
    
    Array --> Resample
    Load --> Resample
    Load --> ToMono
    
    Resample --> Autocorr
    Resample --> LPC
    Resample --> ZC
```

**Sources:** [librosa/core/audio.py:56-199](), [librosa/core/audio.py:290-475](), [librosa/core/audio.py:514-688]()

### Loading and Streaming

The `load()` function [librosa/core/audio.py:56-199]() orchestrates audio file loading with optional resampling:

1. Attempts to load via `soundfile` [librosa/core/audio.py:175-177]()
2. Falls back to `audioread` if necessary [librosa/core/audio.py:180-186]()
3. Applies mono conversion via `to_mono()` [librosa/core/audio.py:189-190]()
4. Performs resampling via `resample()` [librosa/core/audio.py:193]()

For large files that cannot fit in memory, `stream()` [librosa/core/audio.py:290-475]() provides generator-based block processing with configurable frame parameters.

**Key Design Choice:** The `center` parameter in streaming must be set to `False` to avoid introducing padding artifacts in the middle of the signal [librosa/core/audio.py:335-340]().

**Sources:** [librosa/core/audio.py:56-288](), [librosa/core/audio.py:290-475]()

### Resampling Backends

The `resample()` function [librosa/core/audio.py:514-688]() supports multiple resampling algorithms with different speed/quality tradeoffs:

| Backend | Type | Band-limited | Use Case |
|---------|------|--------------|----------|
| `soxr_hq` | Default | Yes | High quality, general purpose |
| `soxr_vhq`, `soxr_mq`, `soxr_lq` | soxr | Yes | Quality/speed tradeoffs |
| `soxr_qq` | soxr | No | Fast cubic interpolation |
| `kaiser_best`, `kaiser_fast` | resampy | Yes | Alternative high quality |
| `scipy`, `fft` | scipy | Yes | Fourier method |
| `polyphase` | scipy | Yes | Fast, integer rates only |
| `sinc_best`, `sinc_medium`, `sinc_fastest` | samplerate | Yes | Alternative sinc methods |
| `linear`, `zero_order_hold` | samplerate | No | Very fast, non-bandlimited |

**Sources:** [librosa/core/audio.py:514-688]()

For detailed documentation of audio I/O operations, see [Audio I/O and Signal Manipulation](#2.1).

## STFT and Spectral Transforms

The `spectrum` module implements time-frequency transformations that convert audio from the time domain to the frequency domain and back. The Short-Time Fourier Transform (STFT) is the foundation for most spectral analysis.

### STFT/ISTFT Pipeline

```mermaid
graph TB
    subgraph Input["Time Domain"]
        Y["y[n]<br/>Audio Signal<br/>shape=(..., n)"]
    end
    
    subgraph STFT["stft() Implementation"]
        Frame["util.frame()<br/>Sliding Windows<br/>frame_length, hop_length"]
        Window["Window Function<br/>get_window()<br/>Default: hann"]
        Padding["Center Padding<br/>pad_center()<br/>n_fft // 2 on each side"]
        FFT["rfft()<br/>Real FFT<br/>Per-frame DFT"]
    end
    
    subgraph FreqDomain["Frequency Domain"]
        D["D[f, t]<br/>Complex Spectrogram<br/>shape=(..., 1+n_fft//2, n_frames)"]
    end
    
    subgraph Analysis["Spectral Analysis"]
        MagPhase["magphase()<br/>Magnitude & Phase<br/>Separation"]
        Reassign["reassigned_spectrogram()<br/>Time-Frequency<br/>Reassignment"]
        PV["phase_vocoder()<br/>Time Stretching"]
    end
    
    subgraph ISTFT["istft() Implementation"]
        IRFFT["irfft()<br/>Inverse Real FFT"]
        OLA["Overlap-Add<br/>__overlap_add()"]
        Normalize["Window Normalization<br/>window_sumsquare()"]
    end
    
    subgraph Output["Reconstructed Time Domain"]
        YHat["y_hat[n]<br/>Reconstructed Signal"]
    end
    
    Y --> Padding
    Padding --> Frame
    Frame --> Window
    Window --> FFT
    FFT --> D
    
    D --> MagPhase
    D --> Reassign
    D --> PV
    
    D --> IRFFT
    IRFFT --> OLA
    OLA --> Normalize
    Normalize --> YHat
```

**Sources:** [librosa/core/spectrum.py:54-390](), [librosa/core/spectrum.py:393-644]()

### STFT Implementation Details

The `stft()` function [librosa/core/spectrum.py:54-390]() implements a optimized STFT with several key features:

1. **Efficient padding strategy** [librosa/core/spectrum.py:250-325](): When `center=True`, the function detects which frames depend on padding and processes them separately to minimize memory overhead

2. **Block processing** [librosa/core/spectrum.py:379-389](): The STFT is computed in blocks to respect memory limits defined by `util.MAX_MEM_BLOCK`

3. **Pre-allocation support** [librosa/core/spectrum.py:354-366](): An optional `out` parameter allows reusing memory buffers across calls

The inverse STFT `istft()` [librosa/core/spectrum.py:393-644]() reconstructs time-domain signals using overlap-add synthesis:

1. **Windowed IRFFT** [librosa/core/spectrum.py:566-598](): Each frame is inverse-transformed and windowed
2. **Overlap-add** [librosa/core/spectrum.py:629-643](): Frames are summed with overlap using `__overlap_add()` (JIT-compiled via Numba)
3. **Normalization** [librosa/core/spectrum.py:606-624](): Division by window sum-of-squares ensures perfect reconstruction

**Sources:** [librosa/core/spectrum.py:54-644]()

### Advanced Spectral Operations

The module provides several advanced spectral processing functions:

| Function | Purpose | Key Algorithm |
|----------|---------|---------------|
| `reassigned_spectrogram()` | Time-frequency reassignment | Computes instantaneous frequency and time corrections [librosa/core/spectrum.py:990-1293]() |
| `phase_vocoder()` | Time-scale modification | Phase propagation for time stretching [librosa/core/spectrum.py:1338-1503]() |
| `magphase()` | Magnitude/phase separation | Separates `D = S * P` [librosa/core/spectrum.py:1296-1336]() |
| `griffinlim()` | Phase reconstruction | Iterative phase estimation from magnitude [librosa/core/spectrum.py:1811-1978]() |

**Sources:** [librosa/core/spectrum.py:990-1978]()

For detailed documentation of spectral transforms, see [STFT and Spectral Transforms](#2.2).

## Pitch Detection and Analysis

The `pitch` module provides fundamental frequency (F0) estimation using autocorrelation-based methods. These algorithms detect the periodicity in audio signals to estimate pitch.

### Pitch Tracking Methods

```mermaid
graph TB
    subgraph Input["Audio Input"]
        Y["y[n]<br/>Time Series"]
        S["S[f,t]<br/>Spectrogram"]
    end
    
    subgraph Methods["Pitch Detection Methods"]
        Piptrack["piptrack()<br/>Parabolic Interpolation<br/>STFT-based<br/>Multi-pitch per frame"]
        Yin["yin()<br/>YIN Algorithm<br/>Autocorrelation-based<br/>Single pitch per frame"]
        Pyin["pyin()<br/>Probabilistic YIN<br/>+ Viterbi Decoding<br/>Voiced/unvoiced detection"]
    end
    
    subgraph Components["Supporting Functions"]
        CMND["_cumulative_mean_normalized_difference()<br/>YIN Difference Function"]
        ParInt["_parabolic_interpolation()<br/>Sub-bin Refinement"]
        PyinHelper["__pyin_helper()<br/>Observation Probabilities"]
        Viterbi["sequence.viterbi()<br/>HMM Decoding"]
    end
    
    subgraph Output["Pitch Estimates"]
        F0["f0[t]<br/>Fundamental Frequency"]
        Pitches["pitches[f,t]<br/>Multi-pitch Matrix"]
        Voiced["voiced_flag[t]<br/>Voicing Detection"]
    end
    
    subgraph Tuning["Tuning Estimation"]
        EstTune["estimate_tuning()<br/>Uses piptrack()"]
        PitchTune["pitch_tuning()<br/>Histogram-based<br/>Deviation from A440"]
    end
    
    Y --> Yin
    Y --> Pyin
    Y --> Piptrack
    S --> Piptrack
    
    Piptrack --> Pitches
    Piptrack --> EstTune
    
    Yin --> CMND
    CMND --> ParInt
    ParInt --> F0
    
    Pyin --> CMND
    Pyin --> PyinHelper
    PyinHelper --> Viterbi
    Viterbi --> F0
    Viterbi --> Voiced
    
    Pitches --> PitchTune
    PitchTune --> EstTune
```

**Sources:** [librosa/core/pitch.py:26-108](), [librosa/core/pitch.py:180-360](), [librosa/core/pitch.py:476-649](), [librosa/core/pitch.py:652-893]()

### Algorithm Comparison

| Algorithm | Method | Speed | Accuracy | Output |
|-----------|--------|-------|----------|--------|
| `piptrack()` | STFT + parabolic interpolation | Fast | Good for harmonic signals | Multi-pitch per frame |
| `yin()` | Autocorrelation difference function | Medium | Robust for monophonic | Single F0 per frame |
| `pyin()` | YIN + HMM (Viterbi) | Slower | Best for voicing detection | F0 + voicing + confidence |

**Sources:** [librosa/core/pitch.py:180-360](), [librosa/core/pitch.py:476-649](), [librosa/core/pitch.py:652-893]()

### YIN/pYIN Implementation

The YIN algorithm [librosa/core/pitch.py:476-649]() estimates pitch through these steps:

1. **Framing**: Audio is divided into overlapping frames [librosa/core/pitch.py:602]()
2. **Difference function**: `_cumulative_mean_normalized_difference()` [librosa/core/pitch.py:363-413]() computes the normalized autocorrelation-based difference
3. **Trough detection**: Local minima below threshold are identified [librosa/core/pitch.py:617-621]()
4. **Period selection**: The first trough below threshold, or global minimum [librosa/core/pitch.py:630-637]()
5. **Refinement**: Parabolic interpolation for sub-sample precision [librosa/core/pitch.py:641-645]()

The pYIN extension [librosa/core/pitch.py:652-893]() adds probabilistic modeling:

1. **Multiple thresholds**: YIN is run with multiple threshold values [librosa/core/pitch.py:844-846]()
2. **Observation probabilities**: Each threshold produces pitch candidates with probabilities [librosa/core/pitch.py:851-867]()
3. **HMM construction**: A transition matrix models pitch continuity [librosa/core/pitch.py:869-879]()
4. **Viterbi decoding**: The most likely pitch sequence is found [librosa/core/pitch.py:883]()

**Sources:** [librosa/core/pitch.py:476-649](), [librosa/core/pitch.py:652-893](), [librosa/core/pitch.py:363-413]()

For detailed documentation of pitch detection algorithms, see [Pitch Detection and Analysis](#2.3).

## Data Flow Through the Pipeline

The following diagram illustrates a typical workflow from audio file to spectral analysis:

```mermaid
graph LR
    subgraph File["File System"]
        AudioFile["audio.wav<br/>44.1 kHz stereo"]
    end
    
    subgraph Load["load() Pipeline"]
        SF["soundfile.SoundFile<br/>Read frames"]
        ToMono["to_mono()<br/>Average channels"]
        Resample["resample()<br/>44.1 → 22.05 kHz"]
    end
    
    subgraph TimeFreq["STFT Pipeline"]
        Center["Pad signal<br/>n_fft//2 each side"]
        Frame["Frame signal<br/>2048 samples<br/>512 hop"]
        Win["Apply window<br/>Hann"]
        DFT["FFT per frame<br/>1025 bins"]
    end
    
    subgraph Analysis["Analysis"]
        Mag["Magnitude<br/>np.abs(D)"]
        Phase["Phase<br/>np.angle(D)"]
        Pitch["piptrack()<br/>F0 estimation"]
    end
    
    AudioFile --> SF
    SF --> ToMono
    ToMono --> Resample
    Resample --> Center
    Center --> Frame
    Frame --> Win
    Win --> DFT
    DFT --> Mag
    DFT --> Phase
    Mag --> Pitch
```

**Sources:** [librosa/core/audio.py:56-199](), [librosa/core/spectrum.py:54-390]()

## Caching and Performance

The core pipeline functions utilize librosa's caching system to avoid redundant computation:

| Function | Cache Level | Rationale |
|----------|-------------|-----------|
| `to_mono()` | 20 | Channel mixing is deterministic |
| `resample()` | 20 | Resampling is expensive |
| `stft()` | 20 | STFT is the most common operation |
| `istft()` | 30 | ISTFT is less commonly repeated |
| `autocorrelate()` | 20 | Autocorrelation is computationally expensive |
| `piptrack()` | 30 | Pitch tracking is expensive |

**Note:** `load()` is never cached since file contents cannot be verified across calls.

**Sources:** [librosa/core/audio.py:477](), [librosa/core/audio.py:513](), [librosa/core/spectrum.py:54](), [librosa/core/spectrum.py:393](), [librosa/core/audio.py:866](), [librosa/core/pitch.py:180]()

## Numerical Stability Considerations

The core pipeline employs several techniques for numerical stability:

1. **Epsilon values**: `util.tiny()` provides machine-precision floor values to prevent division by zero [librosa/core/audio.py:1034](), [librosa/core/pitch.py:411]()

2. **Window normalization**: ISTFT normalizes by window sum-of-squares, with careful handling of near-zero values [librosa/core/spectrum.py:622-624]()

3. **Magnitude thresholding**: Many functions accept `amin` or `ref` parameters to threshold low-magnitude values [librosa/core/spectrum.py:1502-1600]()

4. **Complex number handling**: `magphase()` uses safe division for zero magnitudes [librosa/core/spectrum.py:1296-1336]()

**Sources:** [librosa/core/spectrum.py:606-624](), [librosa/core/spectrum.py:1502-1600]()

## Multi-Channel Support

All core pipeline functions support multi-channel audio through NumPy broadcasting:

- Audio arrays use shape `(..., n)` where `...` represents arbitrary leading dimensions for channels
- STFT results use shape `(..., 1+n_fft//2, n_frames)`
- Pitch detection methods process each channel independently

**Example shapes:**
- Mono: `(n,)` → STFT: `(1025, t)`
- Stereo: `(2, n)` → STFT: `(2, 1025, t)`
- Multi-mic: `(4, n)` → STFT: `(4, 1025, t)`

**Sources:** [librosa/core/audio.py:86-87](), [librosa/core/spectrum.py:86-87](), [librosa/core/pitch.py:505]()

## External Dependencies

The core pipeline relies on these external libraries:

| Library | Usage | Functions |
|---------|-------|-----------|
| `numpy` | Array operations, math | All functions |
| `scipy.signal` | Signal processing primitives | `resample()`, window functions |
| `scipy.fft` | FFT operations | `stft()`, `istft()`, `autocorrelate()` |
| `soundfile` | Primary audio I/O | `load()`, `stream()` |
| `audioread` | Fallback audio I/O (deprecated) | `load()` fallback |
| `soxr` | High-quality resampling (default) | `resample()` |
| `numba` | JIT compilation for loops | `__overlap_add()`, `_zc_wrapper()`, `__lpc()` |

Optional backends for resampling:
- `resampy`: Kaiser windowed sinc interpolation
- `samplerate`: libsamplerate wrapper

**Sources:** [librosa/core/audio.py:1-33](), [librosa/core/spectrum.py:1-34](), [librosa/core/audio.py:514-688]()

---

# Page: Audio I/O and Signal Manipulation

# Audio I/O and Signal Manipulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [librosa/core/audio.py](librosa/core/audio.py)
- [librosa/core/pitch.py](librosa/core/pitch.py)
- [librosa/core/spectrum.py](librosa/core/spectrum.py)
- [tests/test_core.py](tests/test_core.py)

</details>



This document covers the core audio I/O system and basic signal manipulation functions in librosa. It explains how to load audio files from various sources, resample with multiple backends, perform format conversions, and apply fundamental signal operations like autocorrelation and zero-crossing detection. These functions form the foundation for more advanced audio analysis tasks in librosa.

For spectral transformations like STFT, see page 2.2. For pitch-related processing, see page 2.3.

## Audio Loading System

The audio loading system in librosa provides flexible interfaces for reading various audio formats through multiple backends. The primary function `librosa.load()` handles file loading, format detection, and initial processing like resampling and mono conversion.

### Audio Loading Architecture

```mermaid
flowchart TD
    A["Input Source"] --> B["librosa.load"]
    B --> C{"Input Type?"}
    C -->|"soundfile.SoundFile"| D["Use Directly"]
    C -->|"audioread object"| E["__audioread_load"]
    C -->|"str/pathlib.Path"| F{"Try soundfile"}
    F -->|"Success"| G["__soundfile_load"]
    F -->|"SoundFileRuntimeError"| H["__audioread_load\n(deprecated)"]
    
    D --> I["Raw Audio y, sr_native"]
    E --> I
    G --> I
    H --> I
    
    I --> J{"mono=True?"}
    J -->|"Yes"| K["to_mono(y)"]
    J -->|"No"| L["Keep shape"]
    
    K --> M{"sr specified?"}
    L --> M
    M -->|"Yes"| N["resample(y, sr_native, sr, res_type)"]
    M -->|"No"| O["sr = sr_native"]
    
    N --> P["Return (y, sr)"]
    O --> P
```

Sources: [librosa/core/audio.py:56-198]()

### librosa.load Function
</old_str>

<old_str>
### Backend System

Librosa implements a dual-backend system for audio loading:

| Backend | Status | Supported Formats | Implementation |
|---------|--------|-------------------|----------------|
| **soundfile** | Primary | WAV, FLAC, OGG, libsndfile formats | `__soundfile_load` |
| **audioread** | Fallback (deprecated 0.10.0) | MP3, additional formats | `__audioread_load` |

The loading process:
1. If input is a `soundfile.SoundFile` or `audioread` object, use it directly
2. Otherwise, attempt `soundfile` first
3. On `SoundFileRuntimeError`, fall back to `audioread` (for string/path inputs only)
4. Apply offset/duration trimming
5. Convert to mono if requested
6. Resample if target `sr` specified

Sources: [librosa/core/audio.py:170-198](), [librosa/core/audio.py:201-287](), [tests/test_core.py:63-90]()
</old_str>
<new_str>
The `load` function provides the primary interface for loading audio:

```python
import librosa
y, sr = librosa.load('audio_file.wav')
```

Returns:
- `y`: numpy array [shape=(..., n)] containing audio time series
- `sr`: sampling rate (float or int)

Multi-channel audio is supported; the output shape depends on the `mono` parameter.

### Basic Usage

```python
import librosa
y, sr = librosa.load('audio_file.wav')
```

This returns:
- `y`: a numpy array containing the audio data (default: mono, float32)
- `sr`: the sample rate of the audio (default: resampled to 22050 Hz)

### Loading Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `path` | str, int, etc. | (required) | Path to the audio file or file-like object |
| `sr` | float or None | 22050 | Target sample rate (use `None` to keep original) |
| `mono` | bool | True | Convert to mono |
| `offset` | float | 0.0 | Start reading after this time (seconds) |
| `duration` | float or None | None | Only load up to this much audio (seconds) |
| `dtype` | numpy.dtype | np.float32 | Data type of the output array |
| `res_type` | str | 'soxr_hq' | Resampling algorithm |

### Audio Loading Pipeline

```mermaid
flowchart TD
    A["Audio Source"] --> B["librosa.load"]
    B --> C{"soundfile\navailable?"}
    C -->|"Yes"| D["__soundfile_load"]
    C -->|"No"| E["__audioread_load\n(deprecated)"]
    D --> F["Raw Audio Data"]
    E --> F
    F --> G{"mono=True?"}
    G -->|"Yes"| H["to_mono"]
    G -->|"No"| I["Keep Multichannel"]
    H --> J{"sr specified?"}
    I --> J
    J -->|"Yes"| K["resample"]
    J -->|"No"| L["Keep Original SR"]
    K --> M["Return (y, sr)"]
    L --> M
```

Sources: [librosa/core/audio.py:56-198](), [tests/test_core.py:48-61]()

### Supported Input Types

Librosa's `load` function accepts various input types:
- String file paths: `'path/to/file.wav'`
- Pathlib paths: `pathlib.Path('path/to/file.wav')`
- File descriptors (integers)
- SoundFile objects: `soundfile.SoundFile('file.wav')`
- Audioread objects (deprecated in 0.10.0, will be removed in 1.0)
- File-like objects with a read method

## Format Conversion and Channel Manipulation

### Converting to Mono: to_mono

The `to_mono` function converts multi-channel audio to mono by averaging samples across channels:

```python
y_mono = librosa.to_mono(y)
```

**Implementation:**
- Takes input array of shape `(..., n)`
- Averages across all leading dimensions: `np.mean(y, axis=tuple(range(y.ndim - 1)))`
- Returns 1D array of shape `(n,)`
- Cached at level 20

**Multi-dimensional handling:**
```mermaid
flowchart LR
    A["Input y\nshape=(2, 3, n)"] --> B["to_mono"]
    B --> C["mean over axes 0,1"]
    C --> D["Output\nshape=(n,)"]
    
    E["Input y\nshape=(2, n)"] --> F["to_mono"]
    F --> G["mean over axis 0"]
    G --> H["Output\nshape=(n,)"]
```

Sources: [librosa/core/audio.py:477-510](), [tests/test_core.py:1043-1062]()

## Resampling with Multiple Backends

The `resample` function changes the sample rate of audio using various backend algorithms:

```python
y_resampled = librosa.resample(y, orig_sr=sr, target_sr=target_sr, res_type='soxr_hq')
```

### Resampling Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `y` | np.ndarray | (required) | Audio time series, shape=(..., n, ...) |
| `orig_sr` | float | (required) | Original sampling rate |
| `target_sr` | float | (required) | Target sampling rate |
| `res_type` | str | 'soxr_hq' | Resampling algorithm |
| `fix` | bool | True | Adjust length to exactly `ceil(target_sr * len(y) / orig_sr)` |
| `scale` | bool | False | Scale to maintain energy |
| `axis` | int | -1 | Axis along which to resample |

### Available Resampling Backends

```mermaid
flowchart TD
    A["resample(y, orig_sr, target_sr, res_type)"] --> B{"res_type?"}
    
    B -->|"'soxr_*'"| C["soxr Backend"]
    C --> C1["soxr_vhq: Very High Quality"]
    C --> C2["soxr_hq: High Quality (default)"]
    C --> C3["soxr_mq: Medium Quality"]
    C --> C4["soxr_lq: Low Quality"]
    C --> C5["soxr_qq: Quick Cubic"]
    
    B -->|"'kaiser_*'"| D["resampy Backend"]
    D --> D1["kaiser_best: High Quality"]
    D --> D2["kaiser_fast: Fast"]
    
    B -->|"'scipy'/'fft'"| E["scipy.signal.resample"]
    E --> E1["FFT-based"]
    
    B -->|"'polyphase'"| F["scipy.signal.resample_poly"]
    F --> F1["Requires integer SR"]
    
    B -->|"'sinc_*'/'linear'/'zero_order_hold'"| G["samplerate Backend"]
    G --> G1["sinc_best/medium/fastest"]
    G --> G2["linear: Linear interpolation"]
    G --> G3["zero_order_hold: Sample repetition"]
    
    C1 --> H["Apply np.apply_along_axis"]
    C2 --> H
    C3 --> H
    C4 --> H
    C5 --> H
    D1 --> I["Apply resampy.resample"]
    D2 --> I
    E1 --> J["Direct scipy call"]
    F1 --> K["Compute GCD, apply resample_poly"]
    G1 --> L["Apply np.apply_along_axis"]
    G2 --> L
    G3 --> L
    
    H --> M["y_hat"]
    I --> M
    J --> M
    K --> M
    L --> M
    
    M --> N{"fix=True?"}
    N -->|"Yes"| O["util.fix_length"]
    N -->|"No"| P["Keep as is"]
    
    O --> Q{"scale=True?"}
    P --> Q
    Q -->|"Yes"| R["y_hat /= sqrt(ratio)"]
    Q -->|"No"| S["Return y_hat"]
    R --> S
```

### Backend Comparison

| Backend | Bandlimited | Speed | Quality | Notes |
|---------|-------------|-------|---------|-------|
| **soxr_vhq** | Yes | Slow | Highest | Best quality FFT-based |
| **soxr_hq** | Yes | Medium | High | Default, good balance |
| **soxr_mq** | Yes | Fast | Medium | Faster FFT-based |
| **soxr_lq** | Yes | Very Fast | Lower | Lowest quality FFT |
| **soxr_qq** | No | Fastest | Low | Quick cubic, aliasing possible |
| **kaiser_best** | Yes | Slow | High | resampy high-quality mode |
| **kaiser_fast** | Yes | Medium | Medium | resampy fast mode |
| **fft/scipy** | Yes | Medium | Medium | scipy FFT method |
| **polyphase** | Yes | Fast | Good | Integer SR only, no aliasing |
| **sinc_best** | Yes | Slow | High | samplerate sinc interpolation |
| **sinc_medium** | Yes | Medium | Medium | samplerate medium |
| **sinc_fastest** | Yes | Fast | Lower | samplerate fast |
| **linear** | No | Very Fast | Low | Linear interpolation, aliasing |
| **zero_order_hold** | No | Fastest | Lowest | Sample repetition, aliasing |

**Important Notes:**
- `soxr` is the default backend (installed with librosa)
- `resampy` and `samplerate` must be installed separately
- `polyphase` requires integer-valued sample rates
- Non-bandlimited methods (`soxr_qq`, `linear`, `zero_order_hold`) may introduce aliasing

**Implementation Details:**
- Function is cached at level 20
- Returns early if `orig_sr == target_sr` (no-op)
- Uses `np.apply_along_axis` for vectorization with `soxr` and `samplerate` (they don't support ndim>2)
- Output dtype matches input dtype: `np.asarray(y_hat, dtype=y.dtype)`

Sources: [librosa/core/audio.py:513-687](), [tests/test_core.py:151-282]()

## Audio Metadata Functions

Librosa provides functions to extract metadata from audio files and arrays without full processing.

### get_duration

Computes the duration (in seconds) of audio from three possible sources:

```python
# From loaded audio buffer
duration = librosa.get_duration(y=y, sr=sr)

# Directly from file (no loading)
duration = librosa.get_duration(path='audio_file.wav')

# From spectrogram
duration = librosa.get_duration(S=S, sr=sr, n_fft=n_fft, hop_length=hop_length, center=True)
```

**Priority order:** `path` > `S` > `y`

**Computation methods:**
- From `path`: Uses `soundfile.info().duration` or `audioread` fallback
- From `y`: Returns `len(y) / sr`
- From `S`: Calculates as `n_samples = n_fft + hop_length * (n_frames - 1)`, adjusted for centering

Sources: [librosa/core/audio.py:690-822](), [tests/test_core.py:912-966]()

### get_samplerate

Extracts the sample rate from an audio file without loading audio data:

```python
sr = librosa.get_samplerate('audio_file.wav')
```

**Accepts:**
- String or PathLike path
- Integer file descriptor
- Open `soundfile.SoundFile` object

**Implementation:** Uses `soundfile.info().samplerate` with `audioread` fallback.

Sources: [librosa/core/audio.py:825-863]()

## Basic Signal Operations

Beyond format conversion, librosa provides fundamental signal processing operations that serve as building blocks for more complex analyses.

### Autocorrelation: autocorrelate

Computes bounded-lag auto-correlation of a signal:

```python
y_autocorr = librosa.autocorrelate(y, max_size=None, axis=-1)
```

**Parameters:**
- `y`: Input array to autocorrelate
- `max_size`: Maximum correlation lag (default: `y.shape[axis]`)
- `axis`: Axis along which to autocorrelate (default: -1)

**Implementation:**
1. Pad signal to `next_fast_len(2 * y.shape[axis] - 1)` for efficient FFT
2. Compute power spectrum: `|FFT(y)|^2`
3. Inverse FFT to get autocorrelation
4. Slice to `max_size`

**Algorithm:**
```mermaid
flowchart LR
    A["Input y"] --> B["Determine FFT size\nn_pad = next_fast_len(2*len - 1)"]
    B --> C{"Real or Complex?"}
    C -->|"Real"| D["rfft(y, n=n_pad)"]
    C -->|"Complex"| E["fft(y, n=n_pad)"]
    D --> F["powspec = |FFT|^2"]
    E --> F
    F --> G{"Real or Complex?"}
    G -->|"Real"| H["irfft(powspec)"]
    G -->|"Complex"| I["ifft(powspec)"]
    H --> J["Slice to max_size"]
    I --> J
    J --> K["Return autocorr"]
```

**Use cases:**
- Onset strength auto-correlation for tempo estimation
- Pitch detection (YIN algorithm)
- Periodicity analysis

**Note:** Function is cached at level 20.

Sources: [librosa/core/audio.py:866-942](), [tests/test_core.py:976-1006]()

### Linear Prediction Coefficients: lpc

Estimates linear filter coefficients using Burg's method:

```python
a = librosa.lpc(y, order=16, axis=-1)
```

**Parameters:**
- `y`: Time series to fit, shape=(..., n)
- `order`: Order of the linear filter (must be > 0)
- `axis`: Axis along which to compute coefficients

**Returns:** 
- `a`: LP coefficients of shape (..., order + 1), where `a[0] = 1`

**Algorithm (Burg's method):**
1. Initialize forward and backward prediction errors
2. For each model order i:
   - Compute reflection coefficient from prediction errors
   - Update AR coefficients using Levinson-Durbin recursion
   - Update prediction errors
   - Update denominator for next iteration

**Mathematical basis:**
- Extension of Yule-Walker approach for autocorrelation-based estimation
- More stable than direct autocorrelation methods
- Guarantees minimum-phase filters

**Use cases:**
- Speech synthesis and analysis
- Vocal tract modeling
- Predictive coding
- Formant estimation

Sources: [librosa/core/audio.py:945-1134](), [tests/test_core.py:1012-1037]()

### Zero Crossings: zero_crossings

Detects zero-crossings in a signal:

```python
zc = librosa.zero_crossings(y, threshold=1e-10, ref_magnitude=None, pad=True, zero_pos=True, axis=-1)
```

**Parameters:**
- `y`: Input array
- `threshold`: Clipping threshold for near-zero values
- `ref_magnitude`: Reference for threshold scaling (float or callable)
- `pad`: If True, `y[0]` is considered a valid zero-crossing
- `zero_pos`: If True, 0 is interpreted as positive
- `axis`: Axis along which to compute

**Returns:** Boolean array indicating zero-crossings

**Implementation:**
- Uses Numba `@stencil` and `@guvectorize` for efficient computation
- Compares signs of adjacent samples: `sign(y[i]) != sign(y[i-1])`
- Vectorized across arbitrary array shapes

**Use cases:**
- Zero-crossing rate (ZCR) feature computation
- Voiced/unvoiced speech detection
- Tempo and rhythm analysis

**Note:** Function is cached at level 20.

Sources: [librosa/core/audio.py:1137-1282](), [tests/test_core.py:1064-1082]()

## Signal Generation

Librosa includes utility functions for generating synthetic audio signals, useful for testing and sonification.

### Click Generation: clicks

Constructs a "click track" by placing click sounds at specified times or frames:

```python
y_clicks = librosa.clicks(times=None, frames=None, sr=22050, hop_length=512, 
                          click_freq=1000.0, click_duration=0.1, click=None, length=None)
```

**Parameters:**
- `times`: Click times in seconds (optional)
- `frames`: Click frame indices (optional)
- `sr`: Sampling rate
- `hop_length`: Samples between frames (if using `frames`)
- `click_freq`: Frequency of default click (Hz)
- `click_duration`: Duration of default click (seconds)
- `click`: Custom click sample (optional)
- `length`: Desired output length in samples

**Default click generation:**
```python
# Exponential decay sine wave
click = np.logspace(0, -10, num=int(sr * click_duration), base=2.0)
click *= np.sin(2 * np.pi * click_freq * np.arange(len(click)) / sr)
```

**Use cases:**
- Sonifying beat tracking results
- Marking onset detections
- Rhythmic analysis visualization

Sources: [librosa/core/audio.py:1285-1423]()

### Tone Generation: tone

Generates a pure tone at a specified frequency:

```python
y_tone = librosa.tone(frequency, sr=22050, length=None, duration=None, phi=None)
```

**Parameters:**
- `frequency`: Tone frequency in Hz
- `sr`: Sampling rate
- `length`: Length in samples (mutually exclusive with `duration`)
- `duration`: Duration in seconds
- `phi`: Phase offset

**Generation:**
```python
# y = sin(2π * frequency * t + φ)
```

**Use cases:**
- Testing pitch detection algorithms
- Calibration signals
- Simple synthesis

Sources: [librosa/core/audio.py:1426-1521]()

### Chirp Generation: chirp

Generates a chirp (frequency sweep) signal:

```python
y_chirp = librosa.chirp(fmin, fmax, sr=22050, length=None, duration=None, 
                        linear=False, phi=None)
```

**Parameters:**
- `fmin`: Starting frequency (Hz)
- `fmax`: Ending frequency (Hz)
- `sr`: Sampling rate
- `length`: Length in samples
- `duration`: Duration in seconds
- `linear`: If False, use exponential sweep; if True, linear sweep
- `phi`: Phase offset

**Sweep types:**
- **Exponential** (default): `f(t) = fmin * (fmax/fmin)^t`
- **Linear**: `f(t) = fmin + (fmax - fmin) * t`

**Use cases:**
- Testing time-frequency analysis methods
- System response measurement
- Audio codec evaluation

Sources: [librosa/core/audio.py:1524-1676]()

## Mu-law Compression

Mu-law encoding provides logarithmic quantization for audio signals, commonly used in telecommunications.

### mu_compress

Applies mu-law compression:

```python
y_compressed = librosa.mu_compress(y, mu=255.0, quantize=True)
```

**Parameters:**
- `y`: Input signal (should be in [-1, 1])
- `mu`: Compression parameter (larger = more compression)
- `quantize`: If True, quantize to integer range

**Formula:**
```
y_compressed = sign(y) * log(1 + mu * |y|) / log(1 + mu)
```

**If quantize=True:**
```
y_quantized = floor((y_compressed + 1) * mu / 2)
```

Sources: [librosa/core/audio.py:1679-1737]()

### mu_expand

Applies mu-law expansion (inverse of compression):

```python
y_expanded = librosa.mu_expand(y_compressed, mu=255.0, quantize=True)
```

**Parameters:**
- `y_compressed`: Compressed signal
- `mu`: Compression parameter (must match compression)
- `quantize`: If True, input is quantized integers

**Formula (for quantized input):**
```
y_normalized = 2 * y_compressed / mu - 1
y_expanded = sign(y_normalized) * ((1 + mu)^|y_normalized| - 1) / mu
```

Sources: [librosa/core/audio.py:1740-1792]()

For large audio files that won't fit in memory, `stream` provides a generator-based interface for block-wise processing:

```python
import librosa

sr = librosa.get_samplerate('large_file.wav')
stream = librosa.stream('large_file.wav',
                       block_length=256,
                       frame_length=2048,
                       hop_length=512)

for y_block in stream:
    # Process each block
    # Note: use center=False in analyses
    pass
```

### Stream Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `path` | str, int, SoundFile | Yes | Audio source |
| `block_length` | int | Yes | Number of frames per block |
| `frame_length` | int | Yes | Number of samples per frame |
| `hop_length` | int | Yes | Number of samples between frames |
| `mono` | bool | No (True) | Convert to mono during streaming |
| `offset` | float | No (0.0) | Start time in seconds |
| `duration` | float or None | No (None) | Duration to read in seconds |
| `fill_value` | float or None | No (None) | Padding value for constant-length blocks |

**Block size calculation:**
```
samples_per_block = frame_length + (block_length - 1) * hop_length
```

Sources: [librosa/core/audio.py:290-474]()

## Streaming Audio with librosa.stream

For large audio files, loading the entire file into memory may not be feasible. Librosa provides the `stream` function to process audio files in blocks.

### Streaming Architecture

```mermaid
flowchart TD
    A["Audio File path"] --> B["stream(path, block_length, frame_length, hop_length)"]
    B --> C["Open soundfile.SoundFile"]
    C --> D["Seek to offset"]
    D --> E["sfo.blocks\n(blocksize, overlap, frames)"]
    
    E --> F["Generator yields blocks"]
    F --> G["Block 1: shape=(n_samples,) or (n_channels, n_samples)"]
    F --> H["Block 2"]
    F --> I["..."]
    F --> J["Block N"]
    
    G --> K{"mono=True?"}
    H --> K
    I --> K
    J --> K
    
    K -->|"Yes"| L["to_mono(block.T)"]
    K -->|"No"| M["block.T"]
    
    L --> N["Yield processed block"]
    M --> N
    
    O["Block Structure"] --> P["blocksize = frame_length + (block_length-1) * hop_length"]
    O --> Q["overlap = frame_length - hop_length"]
    O --> R["Adjacent blocks share 'overlap' samples"]
```

**Frame/Block Terminology:**
- **Frame length**: Window size for analysis (e.g., STFT window)
- **Hop length**: Stride between frames
- **Block length**: Number of frames to yield per iteration
- **Block size**: Total samples = `frame_length + (block_length - 1) * hop_length`
- **Overlap**: Samples shared between blocks = `frame_length - hop_length`

### Streaming Constraints

⚠️ **Critical requirements:**
1. **No automatic resampling**: Use `get_samplerate()` first
2. **Use `center=False`**: Avoid padding artifacts in STFT/analyses
3. **Not all algorithms compatible**: Some require full signal (e.g., beat tracking)
4. **Memory vs. efficiency**: Larger `block_length` = more memory, better efficiency

**Example incompatible operations:**
- Global tempo estimation (`beat.tempo`)
- CQT with long kernel lengths
- Full-signal normalization

Sources: [librosa/core/audio.py:290-474](), [librosa/core/audio.py:439-474]()

## Usage Examples

### Loading Audio with Different Parameters

**Load segment of audio:**
```python
# Load 5 seconds starting at 30 seconds
y, sr = librosa.load('long_audio.wav', offset=30.0, duration=5.0)
```

**Preserve native sample rate:**
```python
# No resampling
y, sr = librosa.load('audio.wav', sr=None)
```

**Multi-channel loading:**
```python
# Keep stereo
y, sr = librosa.load('stereo.wav', mono=False)
# y.shape = (2, n_samples)

# Convert to mono
y_mono = librosa.to_mono(y)
# y_mono.shape = (n_samples,)
```

Sources: [tests/test_core.py:48-130]()

### Resampling Operations

**Basic resampling:**
```python
y, sr = librosa.load('audio.wav', sr=None)
y_16k = librosa.resample(y, orig_sr=sr, target_sr=16000)
```

**Choose backend:**
```python
# Fast cubic interpolation (non-bandlimited)
y_fast = librosa.resample(y, orig_sr=sr, target_sr=16000, res_type='soxr_qq')

# High quality sinc interpolation
y_hq = librosa.resample(y, orig_sr=sr, target_sr=16000, res_type='sinc_best')
```

**Energy preservation:**
```python
# Maintain signal energy across resampling
y_scaled = librosa.resample(y, orig_sr=sr, target_sr=16000, scale=True)
```

Sources: [tests/test_core.py:93-274]()

### Signal Operations

**Autocorrelation for periodicity:**
```python
y, sr = librosa.load('audio.wav')
# Full autocorrelation
ac_full = librosa.autocorrelate(y)

# Bounded autocorrelation for tempo (4 seconds)
odf = librosa.onset.onset_strength(y=y, sr=sr, hop_length=512)
ac_tempo = librosa.autocorrelate(odf, max_size=4 * sr // 512)
```

**Zero-crossing rate:**
```python
# Detect zero crossings
zc = librosa.zero_crossings(y, threshold=1e-10)
zcr = np.sum(zc) / len(zc)  # Zero-crossing rate
```

**Linear prediction:**
```python
# Estimate LPC coefficients
a = librosa.lpc(y, order=16)

# Use for prediction/filtering
import scipy.signal
b = np.hstack([[0], -1 * a[1:]])
y_predicted = scipy.signal.lfilter(b, [1], y)
```

Sources: [tests/test_core.py:896-1037]()

### Streaming Large Files

**STFT on streamed blocks:**
```python
sr = librosa.get_samplerate('large_file.wav')
n_fft = 2048
hop_length = 512

stream = librosa.stream('large_file.wav',
                       block_length=128,
                       frame_length=n_fft,
                       hop_length=hop_length)

spectrograms = []
for y_block in stream:
    # Critical: center=False
    S_block = librosa.stft(y_block, n_fft=n_fft, hop_length=hop_length, center=False)
    spectrograms.append(S_block)

S_full = np.concatenate(spectrograms, axis=-1)
```

**Mel spectrogram streaming:**
```python
sr = librosa.get_samplerate('large_file.wav')
stream = librosa.stream('large_file.wav',
                       block_length=256,
                       frame_length=2048,
                       hop_length=2048)

mels = []
for y_block in stream:
    mel_block = librosa.feature.melspectrogram(
        y=y_block, sr=sr, n_fft=2048, hop_length=2048, center=False
    )
    mels.append(mel_block)
```

Sources: [librosa/core/audio.py:402-430]()

### Signal Generation

**Beat sonification:**
```python
y, sr = librosa.load('audio.wav')
tempo, beats = librosa.beat.beat_track(y=y, sr=sr)

# Generate click track
y_clicks = librosa.clicks(frames=beats, sr=sr, length=len(y))

# With custom click
click_freq = 880  # A5
y_clicks_a5 = librosa.clicks(frames=beats, sr=sr, click_freq=click_freq, length=len(y))
```

**Test signal generation:**
```python
# Pure tone
y_tone = librosa.tone(440, sr=22050, duration=1.0)

# Frequency sweep
y_chirp = librosa.chirp(fmin=220, fmax=880, sr=22050, duration=2.0, linear=False)
```

Sources: [librosa/core/audio.py:1333-1363]()

## Practical Examples

### Loading a section of audio

```python
# Load 5 seconds of audio, starting at 30 seconds
y, sr = librosa.load('long_audio.wav', offset=30.0, duration=5.0)
```

Sources: [tests/test_core.py:108-130]()

### Loading audio with original sample rate

```python
# Load audio without resampling
y, sr = librosa.load('audio.wav', sr=None)
print(f"Loaded audio at {sr} Hz")
```

Sources: [tests/test_core.py:52-60]()

### Converting stereo to mono

```python
# Load stereo audio without automatic mono conversion
y, sr = librosa.load('stereo_audio.wav', mono=False)
# y has shape (2, n_samples)

# Convert to mono manually
y_mono = librosa.to_mono(y)
# y_mono has shape (n_samples,)
```

Sources: [librosa/core/audio.py:477-510](), [tests/test_core.py:135-140]()

### Resampling to a different rate

```python
# Load audio at its native sample rate
y, sr = librosa.load('audio.wav', sr=None)

# Resample to 16 kHz
y_16k = librosa.resample(y, orig_sr=sr, target_sr=16000)

# Resample with a different algorithm
y_16k_fast = librosa.resample(y, orig_sr=sr, target_sr=16000, res_type='kaiser_fast')
```

Sources: [librosa/core/audio.py:513-687](), [tests/test_core.py:93-106]()

### Streaming with STFT processing

```python
sr = librosa.get_samplerate('large_file.wav')
n_fft = 2048
hop_length = 512
stream = librosa.stream('large_file.wav',
                       block_length=128,
                       frame_length=n_fft,
                       hop_length=hop_length)

spectrograms = []
for y_block in stream:
    # Process each block - note center=False to avoid padding artifacts
    S_block = librosa.stft(y_block, n_fft=n_fft, hop_length=hop_length, center=False)
    spectrograms.append(S_block)
```

Sources: [docs/ioformats.rst:48-74]()

### Computing features with streaming

```python
sr = librosa.get_samplerate('large_file.wav')
frame_length = 2048
hop_length = 512
stream = librosa.stream('large_file.wav',
                       block_length=256,
                       frame_length=frame_length,
                       hop_length=hop_length)

mfccs = []
for y_block in stream:
    mfcc_block = librosa.feature.mfcc(y=y_block, sr=sr, 
                                     n_fft=frame_length, 
                                     hop_length=hop_length,
                                     center=False)
    mfccs.append(mfcc_block)
```

Sources: [docs/ioformats.rst:75-82]()

---

# Page: STFT and Spectral Transforms

# STFT and Spectral Transforms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [librosa/core/audio.py](librosa/core/audio.py)
- [librosa/core/pitch.py](librosa/core/pitch.py)
- [librosa/core/spectrum.py](librosa/core/spectrum.py)
- [tests/test_core.py](tests/test_core.py)

</details>



## Purpose and Scope

This document explains librosa's Short-Time Fourier Transform (STFT) system and associated spectral transformations. The STFT converts audio signals into time-frequency representations, forming the foundation for most audio analysis in librosa. Beyond basic STFT computation, this module provides advanced transforms including:

- **Inverse STFT (ISTFT)**: Signal reconstruction from time-frequency representations
- **Phase Vocoding**: Time-stretching and frequency modification in the spectral domain
- **Time-Frequency Reassignment**: Enhanced time-frequency localization using spectrogram derivatives
- **Magnitude/Phase Separation**: Independent manipulation of spectral components
- **Spectral Utilities**: Decibel conversions, Griffin-Lim phase reconstruction, PCEN, and perceptual weighting

For filter bank applications of spectrograms (Mel, CQT), see [Filter Banks and Time-Frequency Analysis](#3). For features derived from spectrograms, see [Feature Extraction](#4).

Sources: [librosa/core/spectrum.py:1-51]()

## Core Concepts and Functions

### Short-Time Fourier Transform (STFT)

The Short-Time Fourier Transform converts a time-domain signal into a time-frequency representation by computing discrete Fourier transforms over short, overlapping windows of the signal. In librosa, this is implemented through the `stft` function:

```mermaid
flowchart LR
    A["Audio Signal y"] -->|"stft()"| B["Complex Spectrogram D"]
    B -->|"np.abs()"| C["Magnitude"]
    B -->|"np.angle()"| D["Phase"]
```

The STFT produces a complex-valued matrix `D` where:
- `D[f, t]` represents the complex value at frequency bin `f` and time frame `t`
- `np.abs(D[f, t])` is the magnitude (amplitude) at that time-frequency point
- `np.angle(D[f, t])` is the phase at that time-frequency point

Sources: [librosa/core/spectrum.py:54-390]()

### Key Parameters for STFT

| Parameter | Default | Description |
|-----------|---------|-------------|
| `n_fft` | 2048 | FFT window size - determines frequency resolution |
| `hop_length` | `win_length // 4` | Samples between frames - controls time resolution |
| `win_length` | `n_fft` | Window length (≤ n_fft) - for time-frequency localization |
| `window` | "hann" | Window function - reduces spectral leakage |
| `center` | True | Whether to center frames on corresponding samples |
| `pad_mode` | "constant" | Padding mode when `center=True` |

Sources: [librosa/core/spectrum.py:85-166]()

### STFT Process in Detail

```mermaid
flowchart TD
    Input["Input Audio y"] --> Pad["Pad Signal\n(if center=True)"]
    Pad --> Frame["Frame Signal into\nOverlapping Segments"]
    Frame --> Window["Apply Window Function"]
    Window --> FFT["Apply FFT to\nEach Windowed Frame"]
    FFT --> Output["Complex Spectrogram D"]
    
    subgraph "Core Implementation"
        direction LR
        code1["util.frame()"] -.-> Frame
        code2["get_window()"] -.-> Window
        code3["fft.rfft()"] -.-> FFT
    end
```

The framing operation divides the signal into overlapping segments, with each new segment starting `hop_length` samples after the previous one. The window function (typically Hann) tapers each frame to reduce spectral leakage.

Sources: [librosa/core/spectrum.py:241-248](), [librosa/core/spectrum.py:304-389](), [librosa/util/utils.py:71-234]()

### Inverse STFT (ISTFT)

The Inverse STFT converts a complex-valued spectrogram back to a time-domain signal:

```mermaid
flowchart LR
    D["Complex Spectrogram D"] -->|"istft()"| Y["Reconstructed Audio y"]
    
    subgraph "ISTFT Process"
        IFFT["Inverse FFT"] --> Window["Apply Window"] --> OLA["Overlap-Add"] --> Normalize["Normalize"]
    end
    
    code1["fft.irfft()"] -.-> IFFT
    code2["__overlap_add()"] -.-> OLA
    code3["window_sumsquare()"] -.-> Normalize
```

The ISTFT implementation follows these key steps:
1. Applies inverse FFT to each spectral frame
2. Windows the resulting time-domain frames
3. Combines frames using overlap-add
4. Normalizes by the sum of squared window to ensure perfect reconstruction

Sources: [librosa/core/spectrum.py:394-626]()

### Magnitude and Phase Representation

The `magphase` function separates a complex spectrogram into magnitude and phase components:

```python
S, P = librosa.magphase(D)
```

Where:
- `S`: Non-negative magnitude of the complex spectrogram
- `P`: Phase component as a complex number with unit magnitude
- The original spectrogram can be reconstructed as `D = S * P`

This separation is useful for manipulating either component independently.

Sources: [librosa/core/spectrum.py:809-850](), [tests/test_core.py:809-841]()

## Implementation Details

### Frame Centering

The `center` parameter in `stft` affects how frames align with the input signal:

```mermaid
flowchart LR
    subgraph "center=True (Default)"
        A1["Input Signal"] --> B1["Pad by n_fft//2 on both ends"]
        B1 --> C1["Frame t centered at y[t*hop_length]"]
    end
    
    subgraph "center=False"
        A2["Input Signal"] --> B2["No padding"]
        B2 --> C2["Frame t begins at y[t*hop_length]"]
    end
```

When `center=True`:
- Better for analysis: frames align intuitively with time points
- Signal is padded on both ends by `n_fft//2`
- Required when precise time alignment is needed

When `center=False`:
- Required for streaming analysis (no future samples needed)
- First frame starts at the beginning of the signal
- No padding is applied

Sources: [librosa/core/spectrum.py:136-148](), [librosa/core/spectrum.py:249-336]()

### Memory Optimization

For large inputs, both STFT and ISTFT:
- Process the input in chunks controlled by `MAX_MEM_BLOCK` (256KB)
- Avoid excessive memory allocation with incremental processing
- Support pre-allocation of output arrays via the `out` parameter

```python
# Pre-allocated output example
D = np.zeros((1 + n_fft//2, n_frames), dtype=np.complex64)
librosa.stft(y, n_fft=n_fft, hop_length=hop_length, out=D)
```

Sources: [librosa/core/spectrum.py:379-389](), [librosa/util/utils.py:34](), [tests/test_core.py:348-377]()

### Windowing and Overlap

The choice of window function and amount of overlap affects spectrogram quality:

| Window | Characteristics | Common Use |
|--------|----------------|------------|
| "hann" (default) | Good balance of main/side lobes | General purpose |
| "hamming" | Similar to Hann but doesn't reach zero | Speech analysis |
| "blackmanharris" | Better side lobe suppression | Spectral analysis |

A hop length of `win_length // 4` (75% overlap) is commonly used for analysis, while `win_length // 2` (50% overlap) is common for modification and resynthesis.

Sources: [librosa/core/spectrum.py:123-135](), [tests/test_core.py:297-304]()

## Perfect Reconstruction

With appropriate parameters, ISTFT perfectly reconstructs the original signal:

```python
y_hat = librosa.istft(librosa.stft(y))
np.allclose(y, y_hat)  # Should be True
```

For exact length preservation (especially important with short signals), use the `length` parameter:

```python
S = librosa.stft(y)
y_reconstructed = librosa.istft(S, length=len(y))
```

The reconstruction quality depends on:
- Using the same parameters for STFT and ISTFT
- Sufficient overlap between frames
- Appropriate window function

Sources: [librosa/core/spectrum.py:473-502](), [tests/test_core.py:869-881]()

## Spectrogram Characteristics

The output of `stft` has the following properties:

| Property | Description |
|----------|-------------|
| Shape | `(1 + n_fft//2, n_frames)` |
| Data type | Complex (same precision as input) |
| Frequency bins | Linear from 0 to `sr/2` (Nyquist) |
| Time frames | Spaced by `hop_length/sr` seconds |
| Frame count | ~`ceil(len(y) / hop_length)` |

```mermaid
flowchart TD
    subgraph "Spectrogram Structure D[f,t]"
        direction TB
        F0["f=0 (DC)"] --- F1["f=1"] --- F2["..."] --- F3["f=n_fft//2 (Nyquist)"]
        T0["t=0"] --- T1["t=1"] --- T2["..."] --- T3["t=n_frames-1"]
    end
    
    sr["Sample Rate"] -.-> FreqConv["fft_frequencies()"]
    FreqConv -.-> F0
    FreqConv -.-> F3
    
    hop["hop_length"] -.-> TimeConv["frames_to_time()"]
    TimeConv -.-> T0
    TimeConv -.-> T3
```

Sources: [librosa/core/spectrum.py:177-188](), [librosa/core/spectrum.py:346-352]()

## Practical Usage Examples

### Basic Spectrogram Analysis

```python
# Load audio
y, sr = librosa.load(librosa.ex('trumpet'))

# Compute STFT
D = librosa.stft(y)

# Get magnitude and convert to dB scale
S_db = librosa.amplitude_to_db(np.abs(D), ref=np.max)

# Visualize
librosa.display.specshow(S_db, sr=sr, x_axis='time', y_axis='hz')
```

Sources: [librosa/core/spectrum.py:199-226]()

### Audio Manipulation in the Spectral Domain

```python
# Compute STFT
D = librosa.stft(y)

# Separate magnitude and phase
S, P = librosa.magphase(D)

# Modify magnitude (e.g., simple noise reduction)
S_modified = S.copy()
S_modified[S < threshold] = 0

# Recombine and convert back to time domain
y_modified = librosa.istft(S_modified * P)
```

Sources: [librosa/core/spectrum.py:809-818](), [tests/test_core.py:817-818]()

## Performance Considerations

- **Memory Usage**: STFT of long files can require significant memory
  - For 1 minute of 44.1kHz audio with default parameters: ~1.5GB for complex data
  - Use `dtype=np.complex64` for half precision when appropriate
  
- **Computation Time**: Affected by:
  - Signal length
  - FFT size (`n_fft`)
  - Hop length (smaller means more frames)
  
- **Caching**: Both functions use caching to avoid redundant computation
  - `stft` caches at level 20
  - `istft` caches at level 30

Sources: [librosa/core/spectrum.py:54](), [librosa/core/spectrum.py:394]()

## Phase Vocoding

Phase vocoding enables time-stretching and pitch-shifting by manipulating the phase relationships between STFT frames. The `phase_vocoder` function modifies a complex-valued spectrogram to stretch or compress time while preserving spectral characteristics.

### Phase Vocoder Operation

```mermaid
flowchart LR
    D["Complex STFT D[f,t]"] --> PV["phase_vocoder(D, rate)"]
    PV --> D_stretched["Time-stretched STFT"]
    D_stretched --> ISTFT["istft()"]
    ISTFT --> y_stretched["Stretched Audio"]
    
    subgraph "Phase Adjustment"
        direction TB
        Phase1["Original Phase"] --> Unwrap["Phase Unwrapping"]
        Unwrap --> Scale["Scale by rate"]
        Scale --> Rewrap["Phase Wrapping"]
    end
    
    PV -.-> Phase1
```

The algorithm adjusts phase values to maintain phase coherence across modified time frames:

1. **Phase Unwrapping**: Convert wrapped phases to continuous values
2. **Time Scaling**: Stretch or compress the time axis by interpolation
3. **Phase Correction**: Adjust phase advancement to match the new hop length
4. **Phase Wrapping**: Return phases to [-π, π] range

**Parameters**:
| Parameter | Description |
|-----------|-------------|
| `D` | Complex STFT matrix to stretch |
| `rate` | Time-stretch factor (>1 = slower, <1 = faster) |
| `hop_length` | Original hop length used in STFT |

Sources: [librosa/core/spectrum.py:1489-1647]()

### Time-Stretching Example

```python
# Compute STFT
D = librosa.stft(y, hop_length=512)

# Stretch time by 2x (slower playback)
D_stretched = librosa.phase_vocoder(D, rate=2.0, hop_length=512)

# Reconstruct audio
y_stretched = librosa.istft(D_stretched, hop_length=512)
```

The phase vocoder is used internally by `librosa.effects.time_stretch` for high-quality time modification.

Sources: [librosa/core/spectrum.py:1489-1647]()

## Time-Frequency Reassignment

Standard STFT has fundamental time-frequency uncertainty due to windowing. Time-frequency reassignment improves localization by computing corrected time and frequency estimates for each STFT bin based on spectrogram derivatives.

### Reassignment Principle

The `reassigned_spectrogram` function computes three STFTs using different window functions:

```mermaid
flowchart TD
    y["Audio Signal y"] --> STFT1["STFT with\nOriginal Window"]
    y --> STFT2["STFT with\nTime-Weighted Window"]
    y --> STFT3["STFT with\nWindow Derivative"]
    
    STFT1 --> Sh["S_h: Standard STFT"]
    STFT2 --> Sth["S_th: Time-weighted STFT"]
    STFT3 --> Sdh["S_dh: Derivative STFT"]
    
    Sh --> FreqCalc["Frequency Reassignment:\nω_new = ω - imag(S_dh/S_h)"]
    Sth --> TimeCalc["Time Reassignment:\nt_new = t + real(S_th/S_h)"]
    Sh --> TimeCalc
    Sdh --> FreqCalc
    
    FreqCalc --> Output["freqs[f,t]: Instantaneous frequency"]
    TimeCalc --> Output2["times[f,t]: Reassigned time"]
    Sh --> Output3["mags[f,t]: Magnitude"]
```

The reassignment vectors correct each time-frequency point to its "true" location:

**Frequency Reassignment** (equation 5.20 in Flandrin et al. 2002):
```
ω_reassigned = ω - imag(S_dh / S_h) × (0.5 × sr / π)
```

**Time Reassignment** (equation 5.23):
```
t_reassigned = t + real(S_th / S_h) / sr
```

Sources: [librosa/core/spectrum.py:990-1293](), [librosa/core/spectrum.py:646-806](), [librosa/core/spectrum.py:809-987]()

### Reassignment Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `reassign_frequencies` | True | Compute instantaneous frequencies |
| `reassign_times` | True | Compute reassigned time estimates |
| `ref_power` | 1e-6 | Threshold for valid reassignments |
| `fill_nan` | False | Replace NaN with bin centers |
| `clip` | True | Clip estimates to spectrogram bounds |

Sources: [librosa/core/spectrum.py:1081-1121]()

### Usage Example

```python
# Compute reassigned spectrogram
freqs, times, mags = librosa.reassigned_spectrogram(
    y, sr=sr, n_fft=2048, hop_length=512
)

# freqs[f, t] contains instantaneous frequency at bin f, frame t
# times[f, t] contains reassigned time
# mags[f, t] contains magnitude

# Visualize as scatter plot
import matplotlib.pyplot as plt
mags_db = librosa.amplitude_to_db(mags, ref=np.max)
plt.scatter(times, freqs, c=mags_db, alpha=0.1, s=1)
```

Reassignment provides sharper time-frequency resolution than standard STFT, especially useful for:
- Transient detection and analysis
- Pitch tracking with improved accuracy
- Multi-pitch estimation
- Musical note onset localization

Sources: [librosa/core/spectrum.py:1164-1187](), [tests/test_core.py:423-461]()

## Magnitude and Phase Separation

### The `magphase` Function

The `magphase` function decomposes a complex spectrogram into magnitude and unit-phase components:

```python
S, P = librosa.magphase(D, power=1)
```

Where:
- `S`: Magnitude spectrogram raised to the specified power
- `P`: Unit-magnitude complex exponential containing phase
- Reconstruction: `D = S * P` (when `power=1`)

**Power Parameter**: Controls the magnitude exponent:
- `power=1`: Energy spectrogram (default)
- `power=2`: Power spectrogram

The phase component `P` is normalized to unit magnitude: `|P| = 1`, with phase preserved as `P = exp(1j × angle(D))`.

Sources: [librosa/core/spectrum.py:1296-1358](), [tests/test_core.py:809-857]()

### Handling Edge Cases

The function handles special cases robustly:

| Input Condition | Magnitude `S` | Phase `P` |
|----------------|---------------|-----------|
| Zero values | 0 | `1 + 0j` (arbitrary but consistent) |
| Denormalized floats | Preserved | Computed normally |
| Real-valued input | `abs(D)` | `sign(D)` as complex |

Sources: [librosa/core/spectrum.py:1296-1358](), [tests/test_core.py:821-857]()

## Spectral Utility Functions

### Decibel Conversions

Librosa provides functions to convert between linear and logarithmic (decibel) scales:

```mermaid
flowchart LR
    subgraph "Power Conversions"
        P["Power Spectrum"] -->|"power_to_db()"| PdB["Power (dB)"]
        PdB -->|"db_to_power()"| P
    end
    
    subgraph "Amplitude Conversions"
        A["Amplitude Spectrum"] -->|"amplitude_to_db()"| AdB["Amplitude (dB)"]
        AdB -->|"db_to_amplitude()"| A
    end
    
    Note["Note: amplitude_to_db(x) ≡ power_to_db(x²)"]
```

**`power_to_db(S, ref=1.0, amin=1e-10, top_db=80.0)`**:
- Converts power spectrogram to dB scale: `10 × log10(S / ref)`
- `ref`: Reference power (default 1.0, can be `np.max` for normalization)
- `amin`: Minimum threshold to avoid log(0)
- `top_db`: Maximum dB range (clips values below `max - top_db`)

**`amplitude_to_db(S, ref=1.0, amin=1e-5, top_db=80.0)`**:
- Converts amplitude spectrogram to dB: `20 × log10(S / ref)`
- Equivalent to `power_to_db(S**2)` but more numerically stable

Sources: [librosa/core/spectrum.py:1784-1910](), [tests/test_core.py:1507-1564]()

### Griffin-Lim Phase Reconstruction

The `griffinlim` function estimates phase information from magnitude spectrograms using iterative projection:

```mermaid
flowchart TD
    S["Magnitude Spectrogram S"] --> Init["Initialize Random Phase"]
    Init --> D["Complex Spectrogram D = S × exp(jφ)"]
    
    D --> ISTFT["ISTFT → Audio y"]
    ISTFT --> STFT["STFT → D'"]
    STFT --> Phase["Extract Phase from D'"]
    Phase --> Combine["Combine: D = S × phase(D')"]
    
    Combine --> Check{{"Converged or\nmax iterations?"}}
    Check -->|No| D
    Check -->|Yes| Output["Final Audio"]
    
    subgraph "Iteration Loop"
        ISTFT
        STFT
        Phase
        Combine
    end
```

The algorithm alternates between time and frequency domains:
1. Start with magnitude spectrogram and random (or initial) phase
2. Convert to time domain via ISTFT
3. Convert back to frequency domain via STFT
4. Replace magnitude with original, keep new phase
5. Repeat until convergence

**Parameters**:
| Parameter | Default | Description |
|-----------|---------|-------------|
| `S` | - | Magnitude spectrogram (non-negative) |
| `n_iter` | 32 | Number of iterations |
| `hop_length` | None | STFT hop length |
| `momentum` | 0.99 | Momentum parameter for acceleration |
| `init` | None | Initial phase estimate |
| `random_state` | None | Random seed for reproducibility |

Sources: [librosa/core/spectrum.py:2185-2350]()

### Usage Example

```python
# Get magnitude spectrogram
D = librosa.stft(y)
S = np.abs(D)

# Reconstruct audio from magnitude only
y_reconstructed = librosa.griffinlim(S, hop_length=512, n_iter=32)
```

Griffin-Lim is particularly useful for:
- Converting mel spectrograms back to audio
- Audio synthesis from modified spectrograms
- Feature inversion (see [Feature Inversion](#4.4))

Sources: [librosa/core/spectrum.py:2185-2350]()

### Per-Channel Energy Normalization (PCEN)

PCEN is a robust alternative to log-amplitude compression, designed for audio event detection:

```python
# Apply PCEN to a power spectrogram
S = np.abs(librosa.stft(y))**2
P = librosa.pcen(S, sr=sr, hop_length=512)
```

The PCEN formula:
```
PCEN(t,f) = (S(t,f) / (ε + M(t,f))^α + δ)^r - δ^r
```

Where `M(t,f)` is a time-smoothed estimate of `S(t,f)`:
```
M(t,f) = (1-s) × M(t-1,f) + s × S(t,f)
```

**Parameters**:
| Parameter | Default | Description |
|-----------|---------|-------------|
| `gain` (α) | 0.98 | Gain normalization exponent |
| `bias` (δ) | 2.0 | Bias offset |
| `power` (r) | 0.25 | Output compression exponent |
| `time_constant` | 0.400 | Smoothing time constant (seconds) |
| `eps` (ε) | 1e-6 | Stabilization constant |

PCEN advantages:
- Robust to background noise and gain variations
- Better dynamic range compression than log
- Improves neural network training for audio tasks

Sources: [librosa/core/spectrum.py:2021-2182]()

### Frequency Masking Threshold (FMT)

The `fmt` function computes a psychoacoustic masking threshold based on the Bark scale and spreading function:

```python
# Compute masking threshold
threshold = librosa.fmt(S, n_fmt=None)
```

This estimates the minimum audible level at each time-frequency point, accounting for simultaneous masking effects. Useful for perceptual audio coding and quality assessment.

Sources: [librosa/core/spectrum.py:1913-2018]()

### Perceptual Weighting

The `perceptual_weighting` function applies frequency-dependent weighting based on equal-loudness contours:

```python
# Weight spectrogram by perceptual importance
S_weighted = librosa.perceptual_weighting(
    S, frequencies, kind='A', **kwargs
)
```

Weighting types:
- `'A'`: A-weighting (standard audio measurement)
- `'B'`: B-weighting
- `'C'`: C-weighting
- `'D'`: D-weighting

This adjusts spectrogram values to reflect human perception of loudness at different frequencies.

Sources: [librosa/core/spectrum.py:1650-1781]()

## Advanced STFT Features

### Iterative Inverse Real Tone (IIRT)

The `iirt` function provides an efficient approximation to ISTFT for real-valued signals:

```python
y_approx = librosa.iirt(D, hop_length=512, win_length=None, n_fft=None)
```

IIRT uses a weighted sum of overlapped inverse FFTs without the full overlap-add normalization, making it faster than full ISTFT at the cost of some reconstruction accuracy.

Sources: [librosa/core/spectrum.py:1361-1486]()

## Implementation Details and Performance

### Multi-Channel Support

All STFT functions support multi-channel audio with broadcasting:

```python
# Stereo input: shape (2, n_samples)
y_stereo = np.array([left_channel, right_channel])

# STFT preserves channel dimension: shape (2, n_frequencies, n_frames)
D_stereo = librosa.stft(y_stereo)

# Each channel is processed independently
assert D_stereo.shape[0] == 2
```

Sources: [librosa/core/spectrum.py:86-87](), [tests/test_core.py:220-239]()

### Pre-allocation for Memory Efficiency

Both `stft` and `istft` support output pre-allocation:

```python
# Pre-allocate STFT output
out_stft = np.empty((1 + n_fft//2, n_frames), dtype=np.complex64)
D = librosa.stft(y, n_fft=n_fft, hop_length=hop_length, out=out_stft)

# Pre-allocate ISTFT output
out_istft = np.empty(expected_length, dtype=np.float32)
y_reconstructed = librosa.istft(D, out=out_istft)
```

This avoids memory allocation overhead in performance-critical loops.

Sources: [librosa/core/spectrum.py:168-176](), [librosa/core/spectrum.py:463-467](), [tests/test_core.py:348-415]()

## Related Functions and Next Steps

The STFT system integrates with other librosa modules:

| Module | Functions | Purpose |
|--------|-----------|---------|
| **filters** | `get_window`, `window_sumsquare` | Window function management |
| **feature** | `melspectrogram`, `mfcc`, `chroma_stft` | Features from STFT |
| **effects** | `time_stretch`, `pitch_shift` | Audio effects via phase vocoding |
| **decompose** | `hpss`, `nn_filter` | Source separation on spectrograms |
| **onset** | `onset_strength` | Transient detection from spectrograms |

**Next steps**:
- [Filter Banks and Time-Frequency Analysis](#3) - Mel and CQT transforms
- [Feature Extraction](#4) - Spectral, chroma, and rhythm features
- [Audio Effects and Transformations](#7) - Time/pitch manipulation

Sources: [librosa/core/spectrum.py:1-51]()

## Common Issues and Solutions

| Issue | Cause | Solution |
|-------|-------|----------|
| Edge effects | Signal truncation at boundaries | Use `center=True` (default) |
| Not perfect reconstruction | Parameter mismatch | Ensure same parameters for STFT and ISTFT |
| Memory errors | Large inputs | Process in chunks or use lower `n_fft` |
| Phase artifacts | Phase manipulation | Consider phase vocoder or Griffin-Lim |
| Length mismatch after ISTFT | Frame rounding | Use `length` parameter in ISTFT |

Sources: [librosa/core/spectrum.py:473-502](), [tests/test_core.py:321-326](), [tests/test_core.py:869-881]()

---

# Page: Pitch Detection and Analysis

# Pitch Detection and Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [librosa/core/audio.py](librosa/core/audio.py)
- [librosa/core/pitch.py](librosa/core/pitch.py)
- [librosa/core/spectrum.py](librosa/core/spectrum.py)
- [tests/test_core.py](tests/test_core.py)

</details>



## Purpose and Scope

This page covers pitch estimation algorithms in librosa, including `piptrack`, `yin`, `pyin`, and tuning estimation. These functions extract fundamental frequency (F0) and pitch information from audio signals. Each algorithm has distinct characteristics, trade-offs, and optimal use cases. For information about time-frequency representations like spectrograms, which often serve as inputs to pitch algorithms, see page 2.2.

## Overview of Pitch Detection Functions

Pitch detection in librosa is organized into three main categories:

**Pitch Detection Function Overview**

```mermaid
flowchart TD
    Audio["np.ndarray audio"] --> estimate_tuning["estimate_tuning()"]
    Audio --> piptrack["piptrack()"]
    Audio --> yin["yin()"]
    Audio --> pyin["pyin()"]
    
    Spectrogram["S (magnitude spectrogram)"] --> estimate_tuning
    Spectrogram --> piptrack
    
    estimate_tuning --> |"calls"| piptrack
    estimate_tuning --> |"calls"| pitch_tuning["pitch_tuning()"]
    
    piptrack --> |"returns"| pitches_mags["(pitches, magnitudes)"]
    yin --> |"returns"| f0_array["f0: np.ndarray"]
    pyin --> |"returns"| pyin_output["(f0, voiced_flag, voiced_prob)"]
    
    yin --> |"uses"| cmnd["_cumulative_mean_normalized_difference()"]
    pyin --> |"uses"| cmnd
    yin --> |"uses"| parabolic["_parabolic_interpolation()"]
    pyin --> |"uses"| parabolic
    pyin --> |"uses"| viterbi["sequence.viterbi()"]
```

Sources: [librosa/core/pitch.py:23-1010]()

## Tuning Estimation

Tuning estimation helps determine if an audio signal deviates from standard tuning (A440Hz). This is valuable for music analysis, transcription, and determining if an instrument is properly tuned.

### Key Functions

#### `estimate_tuning`

Estimates the tuning deviation from A440 (in fractions of a bin, where 1.0 = one semitone) from audio or spectrogram input.

**Algorithm Flow**

```mermaid
flowchart LR
    Input["y or S"] --> piptrack["piptrack(y, S, sr, n_fft, ...)"]
    piptrack --> pitch_mag["pitch, mag arrays"]
    pitch_mag --> threshold["mag >= median(mag[pitch>0])"]
    threshold --> filtered["filtered frequencies"]
    filtered --> pitch_tuning["pitch_tuning(frequencies, resolution, bins_per_octave)"]
    pitch_tuning --> hz_to_octs["convert.hz_to_octs()"]
    hz_to_octs --> residual["residual = mod(bins_per_octave * octs, 1.0)"]
    residual --> histogram["np.histogram(residual, bins)"]
    histogram --> peak["np.argmax(counts)"]
    peak --> tuning["tuning ∈ [-0.5, 0.5)"]
```

Sources: [librosa/core/pitch.py:26-107]()

#### `pitch_tuning`

Computes tuning offset from a collection of frequency values using histogram-based peak detection.

**Algorithm**: Converts frequencies to octaves, computes residuals modulo bins_per_octave, adjusts residuals >= 0.5 to negative values, bins the residuals, and returns the bin center with maximum count.

Sources: [librosa/core/pitch.py:110-177]()

## Pitch Tracking

### `piptrack`

`piptrack` performs pitch tracking via parabolic interpolation on STFT magnitudes. It identifies spectral peaks and refines their frequency estimates using parabolic interpolation.

**Algorithm Flow**

```mermaid
flowchart TD
    Input["y or S"] --> _spectrogram["_spectrogram(y, S, n_fft, hop_length, ...)"]
    _spectrogram --> S_abs["S = np.abs(S)"]
    S_abs --> gradient["avg = np.gradient(S, axis=-2)"]
    gradient --> shift_calc["shift = _parabolic_interpolation(S)"]
    shift_calc --> dskew["dskew = 0.5 * avg * shift"]
    
    S_abs --> freq_mask["freq_mask = (fmin <= fft_freqs < fmax)"]
    S_abs --> ref_calc["ref_value = threshold * ref(S, axis=-2)"]
    ref_calc --> localmax["idx = localmax(S * (S > ref_value))"]
    localmax --> freq_mask_apply["idx &= freq_mask"]
    
    freq_mask_apply --> assign_pitch["pitches[idx] = (idx[-2] + shift[idx]) * sr / n_fft"]
    freq_mask_apply --> assign_mag["mags[idx] = S[idx] + dskew[idx]"]
    
    assign_pitch --> output["(pitches, mags)"]
    assign_mag --> output
```

**Key Implementation Details:**
- Uses `_parabolic_interpolation()` which applies a numba-compiled stencil `_pi_stencil()` via `_pi_wrapper()` for sub-bin frequency resolution
- Parabolic fit: Given bins `[x[-1], x[0], x[1]]`, computes shift as `-b/(2a)` where `a = x[1] + x[-1] - 2*x[0]` and `b = (x[1] - x[-1])/2`
- Only local maxima above `threshold * ref(S)` are retained
- Returns two arrays of shape `(..., d, t)` where non-peak bins are zero

**Parameters:**
- `fmin`, `fmax`: Frequency range (Hz)
- `threshold`: Relative threshold for peak detection
- `ref`: Reference function (default `np.max`) or scalar value

Sources: [librosa/core/pitch.py:180-360](), [librosa/core/pitch.py:416-473]()

## Fundamental Frequency (F0) Estimation

### YIN Algorithm (`yin`)

`yin` implements the YIN autocorrelation-based F0 estimator. It computes a normalized difference function over frames and selects the first trough below a threshold.

**YIN Algorithm Flow**

```mermaid
flowchart TD
    Input["y: np.ndarray"] --> padding["pad if center=True"]
    padding --> frame["y_frames = util.frame(y, frame_length, hop_length)"]
    frame --> periods["min_period = floor(sr/fmax), max_period = ceil(sr/fmin)"]
    
    periods --> cmnd["yin_frames = _cumulative_mean_normalized_difference(y_frames, min_period, max_period)"]
    
    cmnd --> detail1["acf = autocorrelate(y_frames, max_size=max_period+1)"]
    detail1 --> detail2["d(k) = 2*(ACF(0) - ACF(k)) - cumsum(y^2)"]
    detail2 --> detail3["yin = d(k) / (cumsum(d) / k)"]
    
    detail3 --> parabolic["parabolic_shifts = _parabolic_interpolation(yin_frames)"]
    
    parabolic --> troughs["is_trough = util.localmin(yin_frames)"]
    troughs --> threshold_check["is_threshold_trough = is_trough & (yin < trough_threshold)"]
    threshold_check --> select["yin_period = argmax(is_threshold_trough) or argmin(yin_frames)"]
    select --> refine["yin_period = min_period + yin_period + parabolic_shifts[yin_period]"]
    refine --> convert["f0 = sr / yin_period"]
    convert --> output["f0: np.ndarray shape=(..., n_frames)"]
```

**Key Algorithm Details:**
- Cumulative mean normalized difference function (CMNDF) is computed via `_cumulative_mean_normalized_difference()` [librosa/core/pitch.py:363-413]()
- First trough below `trough_threshold` is selected; if none exists, global minimum is used
- Sub-sample accuracy via `_parabolic_interpolation()` using numba stencils [librosa/core/pitch.py:441-473]()
- Parameter validation in `__check_yin_params()` ensures `sr/fmin < frame_length - 1` [librosa/core/pitch.py:973-1009]()

**Parameters:**
- `fmin`, `fmax`: Frequency range (Hz), both required
- `frame_length`: Analysis frame size (default 2048)
- `hop_length`: Hop between frames (default `frame_length // 4`)
- `trough_threshold`: Absolute threshold for trough selection (default 0.1)
- `center`: Whether to pad signal (default True)

Sources: [librosa/core/pitch.py:476-649](), [librosa/core/pitch.py:363-413]()

### Probabilistic YIN (`pyin`)

`pyin` extends YIN with probabilistic modeling and Viterbi decoding for robust F0 tracking and voicing detection.

**pYIN Algorithm Flow**

```mermaid
flowchart TD
    Input["y: np.ndarray"] --> frame_setup["Same padding and framing as yin()"]
    frame_setup --> cmnd["yin_frames = _cumulative_mean_normalized_difference(...)"]
    cmnd --> parabolic["parabolic_shifts = _parabolic_interpolation(yin_frames)"]
    
    parabolic --> beta["beta_probs = diff(beta.cdf(thresholds, beta_parameters))"]
    beta --> helper["observation_probs, voiced_prob = __pyin_helper(yin_frames, parabolic_shifts, ...)"]
    
    helper --> troughs["For each frame: find troughs below each threshold"]
    troughs --> trough_prior["trough_prior = boltzmann.pmf(positions, boltzmann_parameter, n_troughs)"]
    trough_prior --> obs_calc["observation_probs = trough_prior.dot(beta_probs)"]
    obs_calc --> bin_map["bin_index = round(12 * n_bins_per_semitone * log2(f0/fmin))"]
    
    bin_map --> transition["transition = kron(transition_loop(2, 1-switch_prob), transition_local(n_pitch_bins, transition_width))"]
    transition --> viterbi["states = sequence.viterbi(observation_probs, transition, p_init)"]
    viterbi --> decode["f0 = freqs[states % n_pitch_bins], voiced_flag = states < n_pitch_bins"]
    decode --> output["(f0, voiced_flag, voiced_prob)"]
```

**Key Algorithm Details:**
- Uses multiple thresholds (default 100) with beta distribution priors
- Boltzmann distribution biases toward smaller periods
- Constructs pitch bins: `n_pitch_bins = floor(12 * n_bins_per_semitone * log2(fmax/fmin)) + 1`
- Transition matrix combines voiced/unvoiced switching with local pitch transitions
- `__pyin_helper()` computes observation probabilities per frame [librosa/core/pitch.py:896-970]()
- Viterbi decoding from `librosa.sequence.viterbi` finds optimal path through pitch states

**Additional Parameters (vs YIN):**
- `n_thresholds`: Number of threshold levels (default 100)
- `beta_parameters`: Beta distribution shape `(alpha, beta)` (default `(2, 18)`)
- `boltzmann_parameter`: Boltzmann distribution parameter (default 2)
- `resolution`: Pitch bin resolution (default 0.1, i.e., 10 cents)
- `max_transition_rate`: Max pitch change in octaves/sec (default 35.92)
- `switch_prob`: Voiced/unvoiced transition probability (default 0.01)
- `no_trough_prob`: Probability mass added to global min when no trough below threshold (default 0.01)
- `fill_na`: Value for unvoiced frames (default `np.nan`)

Sources: [librosa/core/pitch.py:652-893](), [librosa/core/pitch.py:896-970]()

## Implementation Details

### Shared Helper Functions

**Helper Function Dependencies**

```mermaid
flowchart TB
    subgraph Public_API["Public API"]
        estimate_tuning["estimate_tuning()"]
        piptrack["piptrack()"]
        yin["yin()"]
        pyin["pyin()"]
    end
    
    subgraph Helpers["Helper Functions"]
        pitch_tuning["pitch_tuning()"]
        cmnd["_cumulative_mean_normalized_difference()"]
        parabolic["_parabolic_interpolation()"]
        pyin_helper["__pyin_helper()"]
        check_params["__check_yin_params()"]
        pi_stencil["_pi_stencil() (numba.stencil)"]
        pi_wrapper["_pi_wrapper() (numba.guvectorize)"]
    end
    
    subgraph External["External Dependencies"]
        autocorrelate["audio.autocorrelate()"]
        localmin["util.localmin()"]
        viterbi["sequence.viterbi()"]
        transition_local["sequence.transition_local()"]
        transition_loop["sequence.transition_loop()"]
    end
    
    estimate_tuning --> piptrack
    estimate_tuning --> pitch_tuning
    
    piptrack --> parabolic
    yin --> cmnd
    yin --> parabolic
    yin --> check_params
    pyin --> cmnd
    pyin --> parabolic
    pyin --> pyin_helper
    pyin --> check_params
    pyin --> viterbi
    pyin --> transition_local
    pyin --> transition_loop
    
    parabolic --> pi_stencil
    parabolic --> pi_wrapper
    cmnd --> autocorrelate
    yin --> localmin
    pyin_helper --> localmin
```

### Key Algorithmic Components

**1. Parabolic Interpolation (`_parabolic_interpolation`)**

Refines frequency/period estimates to sub-bin precision using a three-point parabolic fit. Implemented with numba stencils for efficiency:
- `_pi_stencil()` [librosa/core/pitch.py:416-427](): Computes shift for each bin using coefficients `a = x[1] + x[-1] - 2*x[0]`, `b = (x[1] - x[-1])/2`, returning `-b/a` if `|b| < |a|`, else 0
- `_pi_wrapper()` [librosa/core/pitch.py:430-438](): Numba guvectorize wrapper for vectorized application
- Edge bins (first and last) are set to zero shift [librosa/core/pitch.py:470-471]()

**2. Cumulative Mean Normalized Difference (`_cumulative_mean_normalized_difference`)**

Core of YIN/pYIN, computes normalized autocorrelation:
1. Autocorrelate frames: `acf_frames = audio.autocorrelate(y_frames, max_size=max_period+1)`
2. Compute difference function: `d(k) = 2 * (ACF(0) - ACF(k)) - cumsum(y^2)[0:k-1]`
3. Normalize: `yin[k] = d(k) / (cumsum(d)[k-1:k] / k_range)`
4. Returns shape `(max_period - min_period + 1, n_frames)`

**3. pYIN Probability Computation (`__pyin_helper`)**

Per-frame processing for pYIN:
- Finds troughs: `is_trough = util.localmin(yin_frame)`
- Evaluates against multiple thresholds: `trough_thresholds = np.less.outer(trough_heights, thresholds[1:])`
- Computes trough prior: `scipy.stats.boltzmann.pmf(positions, boltzmann_parameter, n_troughs)`
- Computes observation probabilities by combining trough priors with beta-distributed threshold priors
- Maps F0 candidates to pitch bins via `bin_index = round(12 * n_bins_per_semitone * log2(f0/fmin))`

**4. Parameter Validation (`__check_yin_params`)**

Validates YIN/pYIN parameters:
- Checks `0 < fmin < fmax <= sr/2`
- Ensures `sr/fmin < frame_length - 1` (at least one period fits)
- Warns if `sr/fmin >= frame_length/2` (less than two periods)

Sources: [librosa/core/pitch.py:363-413](), [librosa/core/pitch.py:416-473](), [librosa/core/pitch.py:896-970](), [librosa/core/pitch.py:973-1009]()

## Usage Examples

### Estimating Tuning

```python
y, sr = librosa.load('piano.wav')
tuning = librosa.estimate_tuning(y=y, sr=sr)
print(f"Tuning deviation: {tuning} semitones")

# With higher resolution (in cents)
tuning_cents = librosa.estimate_tuning(y=y, sr=sr, resolution=0.01)
```

### Tracking Pitches

```python
y, sr = librosa.load('vocal.wav')
pitches, magnitudes = librosa.piptrack(y=y, sr=sr, 
                                      fmin=100, 
                                      fmax=4000)

# Extract the most prominent pitch per frame
pitch_values = []
for i in range(pitches.shape[1]):
    index = magnitudes[:, i].argmax()
    pitch_values.append(pitches[index, i])
```

### Estimating Fundamental Frequency

```python
y, sr = librosa.load('trumpet.wav')
# Using YIN
f0 = librosa.yin(y, fmin=80, fmax=1000, sr=sr)

# Using pYIN for more robust results
f0, voiced_flag, voiced_prob = librosa.pyin(y, 
                                           fmin=80, 
                                           fmax=1000, 
                                           sr=sr)

# Only keep voiced frames
f0_voiced = f0[voiced_flag]
```

## Comparison of F0 Estimation Methods

| Method | Pros | Cons | Best for |
|--------|------|------|----------|
| `piptrack` | Fast, works on polyphonic material | Less accurate for complex sounds | Quick analysis, spectral peaks |
| `yin` | Accurate for monophonic sounds | Can struggle with noisy signals | Clean monophonic recordings |
| `pyin` | Most robust, provides voiced/unvoiced detection | Computationally more expensive | Professional pitch analysis, complex audio |

Sources: [librosa/core/pitch.py:26-1010]()

---

# Page: Filter Banks and Time-Frequency Analysis

# Filter Banks and Time-Frequency Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [librosa/core/constantq.py](librosa/core/constantq.py)
- [librosa/filters.py](librosa/filters.py)
- [tests/test_constantq.py](tests/test_constantq.py)
- [tests/test_filters.py](tests/test_filters.py)

</details>



This page documents librosa's filter bank designs and time-frequency analysis tools, which form the foundation for audio signal processing, spectral feature extraction, and audio visualization capabilities. These components enable analysis of audio signals in ways that are more musically and perceptually meaningful than raw waveforms.

For information on features built on top of these representations, see [Feature Extraction](#4). For visualization of time-frequency representations, see [Visualization](#8).

Sources: [librosa/filters.py](), [librosa/core/spectrum.py](), [librosa/core/constantq.py]()

## Time-Frequency Transforms and Filter Banks Overview

Librosa provides a suite of complementary time-frequency analysis methods and filter bank designs tailored for music and audio analysis.

```mermaid
graph TB
    AudioSignal["Audio Signal"] --> TimeFreq["Time-Frequency Transforms"]
    
    TimeFreq --> STFT["STFT\n(librosa.stft)"]
    TimeFreq --> CQT["CQT\n(librosa.cqt)"]
    TimeFreq --> VQT["VQT\n(librosa.vqt)"]
    
    STFT --> LinearFilterBanks["Linear Filter Banks"]
    LinearFilterBanks --> MelFilterBank["Mel Filter Bank\n(librosa.filters.mel)"]
    LinearFilterBanks --> ChromaFilterBank["Chroma Filter Bank\n(librosa.filters.chroma)"]
    
    CQT --> LogFilterBanks["Log-Frequency Filter Banks"]
    VQT --> LogFilterBanks
    LogFilterBanks --> WaveletFilterBank["Wavelet Filter Bank\n(librosa.filters.wavelet)"]
```

Sources: [librosa/core/spectrum.py:54-390](), [librosa/core/constantq.py:28-189](), [librosa/filters.py:128-764]()

## Filter Banks

Filter banks transform spectral information into feature spaces that emphasize different aspects of sound:

```mermaid
graph LR
    FilterBanks["Filter Banks"] --> PerceptualBanks["Perceptual Filter Banks"]
    FilterBanks --> MusicBanks["Music-Oriented Filter Banks"]
    
    PerceptualBanks --> MelBank["Mel Filter Bank\n(librosa.filters.mel)"]
    MusicBanks --> ChromaBank["Chroma Filter Bank\n(librosa.filters.chroma)"]
    MusicBanks --> SemitoneBank["Semitone Filter Bank\n(librosa.filters.semitone_filterbank)"]
    
    MelBank --> MFCC["MFCC\n(librosa.feature.mfcc)"]
    ChromaBank --> Chromagram["Chromagram\n(librosa.feature.chroma_stft)"]
    SemitoneBank --> PitchAnalysis["Pitch Analysis"]
```

Sources: [librosa/filters.py:128-407](), [librosa/filters.py:485-575]()

### Mel Filter Banks

Mel filter banks model human auditory perception by emphasizing lower frequencies. The implementation transforms FFT bins into perceptually spaced mel-frequency bins.

```python
mel_filterbank = librosa.filters.mel(sr=22050, n_fft=2048, n_mels=128)
```

Key parameters:
- `sr`: Sampling rate
- `n_fft`: FFT size
- `n_mels`: Number of mel bands
- `fmin`, `fmax`: Minimum and maximum frequencies
- `htk`: Whether to use HTK formula or Slaney's formula
- `norm`: Normalization mode

Sources: [librosa/filters.py:128-262]()

### Chroma Filter Banks

Chroma filter banks map spectral content onto pitch classes (chroma), useful for harmony-related tasks like chord recognition.

```python
chroma_filterbank = librosa.filters.chroma(sr=22050, n_fft=2048, n_chroma=12)
```

Key parameters:
- `sr`: Sampling rate
- `n_fft`: FFT size
- `n_chroma`: Number of chroma bins
- `tuning`: Tuning deviation from A440
- `ctroct`, `octwidth`: Control the Gaussian weighting shape
- `base_c`: Whether the filter bank starts from 'C' (True) or 'A' (False)

Sources: [librosa/filters.py:266-407]()

### Wavelet Filter Banks

Wavelet filter banks provide logarithmically-spaced frequency bins used in constant-Q and variable-Q transforms:

```python
freqs = librosa.cqt_frequencies(fmin=librosa.note_to_hz('C1'), n_bins=84)
wavelet_filterbank, lengths = librosa.filters.wavelet(freqs=freqs, sr=22050)
```

Key parameters:
- `freqs`: Center frequencies for each filter
- `sr`: Sampling rate
- `filter_scale`: Resolution of filter windows
- `gamma`: Bandwidth offset for variable-Q transforms

Sources: [librosa/filters.py:682-764]()

### Semitone Filter Banks

Semitone filter banks provide filters with center frequencies aligned to musical semitones for pitch-based analysis:

```python
filter_banks, sample_rates = librosa.filters.semitone_filterbank()
```

Sources: [librosa/filters.py:485-535]()

## Time-Frequency Analysis

### Short-Time Fourier Transform (STFT)

The STFT represents a signal in time-frequency by computing Fourier transforms over short, overlapping windows:

```mermaid
flowchart TB
    y["Audio Signal y"] --> |"Window into frames"| Frames["Frames"]
    Frames --> |"Apply window function"| Windowed["Windowed frames"]
    Windowed --> |"FFT"| D["STFT D"]
    D --> |"Magnitude"| S["Magnitude Spectrogram"]
    D --> |"Phase"| P["Phase Spectrogram"]
```

```python
D = librosa.stft(y, n_fft=2048, hop_length=512, window='hann')
```

Key parameters:
- `y`: Audio time series
- `n_fft`: FFT size
- `hop_length`: Number of samples between frames
- `win_length`: Window length (defaults to `n_fft`)
- `window`: Window function
- `center`: Whether to pad signal at edges

The inverse STFT reconstructs the time-domain signal:

```python
y_reconstructed = librosa.istft(D, hop_length=512, window='hann')
```

Sources: [librosa/core/spectrum.py:54-390]() for STFT and [librosa/core/spectrum.py:394-626]() for ISTFT

### Constant-Q Transform (CQT)

The CQT provides a time-frequency representation with logarithmically-spaced frequency bins, aligning with musical scales:

```python
C = librosa.cqt(y, sr=22050, hop_length=512, fmin=librosa.note_to_hz('C1'), n_bins=84)
```

Key parameters:
- `y`: Audio time series
- `sr`: Sampling rate
- `hop_length`: Number of samples between frames
- `fmin`: Minimum frequency
- `n_bins`: Number of frequency bins
- `bins_per_octave`: Number of bins per octave (default: 12)

The inverse CQT reconstructs the time-domain signal:

```python
y_reconstructed = librosa.icqt(C, sr=22050, hop_length=512)
```

Sources: [librosa/core/constantq.py:28-189]() for CQT and [librosa/core/constantq.py:533-628]() for ICQT

### Variable-Q Transform (VQT)

The VQT is a variant of the CQT where the quality factor varies with frequency:

```python
V = librosa.vqt(y, sr=22050, hop_length=512, fmin=librosa.note_to_hz('C1'), n_bins=84, gamma=None)
```

The `gamma` parameter controls the bandwidth offset, with `gamma=0` reducing to the standard CQT.

Sources: [librosa/core/constantq.py]() 

### Reassigned Spectrogram

Reassigned spectrograms improve time-frequency localization by reassigning energy in each bin to its "true" location in the time-frequency plane:

```python
freqs, times, mags = librosa.reassigned_spectrogram(y, sr=22050, hop_length=512)
```

Sources: [librosa/core/spectrum.py:990-1007](), [librosa/core/spectrum.py:646-806]() (helper functions)

## Implementation Structure

```mermaid
graph TB
    CoreModule["librosa.core"] --> SpectrumModule["librosa.core.spectrum"]
    CoreModule --> ConstantQModule["librosa.core.constantq"]
    
    SpectrumModule --> STFT["stft()"]
    SpectrumModule --> ISTFT["istft()"]
    SpectrumModule --> Reassigned["reassigned_spectrogram()"]
    
    ConstantQModule --> CQT["cqt()"]
    ConstantQModule --> VQT["vqt()"]
    ConstantQModule --> ICQT["icqt()"]
    
    FiltersModule["librosa.filters"] --> MelFilters["mel()"]
    FiltersModule --> ChromaFilters["chroma()"]
    FiltersModule --> WaveletFilters["wavelet()"]
    FiltersModule --> SemitoneFilters["semitone_filterbank()"]
    
    STFT -- "used by" --> MelFilters
    STFT -- "used by" --> ChromaFilters
    CQT -- "uses" --> WaveletFilters
    VQT -- "uses" --> WaveletFilters
```

Sources: [librosa/core/spectrum.py](), [librosa/core/constantq.py](), [librosa/filters.py]()

## Processing Pipeline Examples

### Mel Spectrogram from STFT

```mermaid
flowchart LR
    y["Audio Signal y"] --> STFT["librosa.stft()"]
    STFT --> |"Complex spectrogram D"| MagSquare["np.abs(D)**2"]
    MagSquare --> |"Power spectrogram"| MelFilter["librosa.filters.mel()"]
    MelFilter --> |"Apply filter bank"| MelSpec["Mel spectrogram"]
    MelSpec --> PowerToDb["librosa.power_to_db()"]
    PowerToDb --> |"dB-scaled"| Display["librosa.display.specshow()"]
```

Sources: [librosa/filters.py:128-262](), [librosa/core/spectrum.py:54-390]()

### CQT-based Processing

```mermaid
flowchart LR
    y["Audio Signal y"] --> CQT["librosa.cqt()"]
    CQT --> |"CQT spectrogram C"| MagPhase["librosa.magphase()"]
    MagPhase --> |"Magnitude"| DBScale["librosa.amplitude_to_db()"]
    DBScale --> Display["librosa.display.specshow()"]
    
    CQT --> |"alternate path"| ICQT["librosa.icqt()"]
    ICQT --> |"Reconstructed signal"| y_hat["y_hat"]
```

Sources: [librosa/core/constantq.py:28-189](), [librosa/core/constantq.py:533-628](), [librosa/core/spectrum.py:809-841]()

## Time-Frequency Tradeoffs

Different time-frequency representations offer tradeoffs between time and frequency resolution:

| Transform | Frequency Spacing | Resolution | Common Applications |
|-----------|-------------------|------------|---------------------|
| STFT      | Linear            | Fixed time-frequency resolution | General purpose analysis, broadband signals |
| CQT       | Logarithmic       | Higher frequency resolution at low frequencies | Musical analysis, pitch tracking |
| VQT       | Logarithmic (variable Q) | Balanced time-frequency resolution | Transient analysis in music |
| Reassigned | Data-driven | Enhanced time-frequency precision | Fine structure analysis, F0 tracking |

Sources: [librosa/core/spectrum.py](), [librosa/core/constantq.py](), [tests/test_core.py:416-538]()

## Related Components

- For feature extraction using filter banks, see [Feature Extraction](#4)
- For spectral features computed from STFT and filter banks, see [Spectral Features](#4.1)
- For visualizing time-frequency representations, see [Visualization](#8)

---

# Page: Filter Bank Construction

# Filter Bank Construction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [librosa/core/constantq.py](librosa/core/constantq.py)
- [librosa/filters.py](librosa/filters.py)
- [tests/test_constantq.py](tests/test_constantq.py)
- [tests/test_filters.py](tests/test_filters.py)

</details>



## Purpose and Scope

This page documents the filter bank construction system in librosa, which creates linear transformation matrices that map time-frequency representations onto perceptually or musically meaningful frequency scales. Filter banks bridge the gap between raw spectral representations (STFT, FFT) and higher-level features used in audio analysis.

For information about applying these filter banks in time-frequency transforms, see [Constant-Q and Variable-Q Transforms](#3.2). For spectral feature extraction using these filter banks, see [Spectral Features](#4.1) and [Chroma and Tonal Features](#4.2).

**Sources:** [librosa/filters.py:1-80]()

---

## Overview: Filter Bank Architecture

The filter bank system provides four main types of frequency decomposition, each serving different analysis needs:

```mermaid
graph TB
    subgraph "Input Domain"
        FFT["FFT Bins<br/>(linear frequency)"]
        STFT["STFT Matrix<br/>(complex spectrogram)"]
        CQT["CQT/VQT Bins<br/>(logarithmic frequency)"]
    end
    
    subgraph "Filter Bank Types"
        Mel["mel()<br/>Mel Filter Bank"]
        Chroma["chroma()<br/>Chroma Filter Bank"]
        Wavelet["wavelet()<br/>Wavelet Basis"]
        Semitone["semitone_filterbank()<br/>IIR Semitone Filters"]
    end
    
    subgraph "Output Domain"
        MelSpec["Mel Spectrogram<br/>(perceptual frequency)"]
        ChromaSpec["Chromagram<br/>(pitch classes)"]
        CQTOut["CQT/VQT Output<br/>(musical pitch)"]
        SemitoneOut["Semitone Filterbank<br/>(piano-like decomposition)"]
    end
    
    subgraph "Supporting Functions"
        WinBW["window_bandwidth()"]
        GetWin["get_window()"]
        WavLen["wavelet_lengths()"]
        CQ2Chr["cq_to_chroma()"]
    end
    
    FFT --> Mel
    FFT --> Chroma
    Mel --> MelSpec
    Chroma --> ChromaSpec
    
    Wavelet --> CQTOut
    CQT --> CQ2Chr
    CQ2Chr --> ChromaSpec
    
    Semitone --> SemitoneOut
    
    WinBW --> Wavelet
    WinBW --> Chroma
    GetWin --> Wavelet
    GetWin --> Chroma
    WavLen --> Wavelet
```

**Sources:** [librosa/filters.py:66-80](), [librosa/core/constantq.py:22-25]()

---

## Mel Filter Banks

The `mel()` function constructs triangular filters that map FFT bins onto the mel frequency scale, which approximates human auditory perception where frequency discrimination is roughly logarithmic above 1 kHz.

### Mathematical Foundation

Mel filter banks consist of overlapping triangular filters uniformly spaced on the mel scale:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `sr` | Sampling rate | Required |
| `n_fft` | Number of FFT components | Required |
| `n_mels` | Number of mel bands | 128 |
| `fmin` | Lowest frequency (Hz) | 0.0 |
| `fmax` | Highest frequency (Hz) | `sr/2` |
| `htk` | Use HTK formula vs. Slaney | False |
| `norm` | Normalization mode | `'slaney'` |

```mermaid
graph LR
    subgraph "Construction Process"
        FreqFFT["FFT Frequencies<br/>fft_frequencies()"]
        FreqMel["Mel Frequencies<br/>mel_frequencies()"]
        Ramps["Outer Subtraction<br/>np.subtract.outer()"]
        Triangle["Triangular Filters<br/>max(0, min(lower, upper))"]
        Norm["Normalization<br/>Slaney or L_p norm"]
    end
    
    FreqFFT --> Ramps
    FreqMel --> Ramps
    Ramps --> Triangle
    Triangle --> Norm
    Norm --> Output["Filter Matrix<br/>(n_mels, 1+n_fft/2)"]
```

### Implementation Details

The mel filter construction follows these steps:

1. **Frequency computation** [librosa/filters.py:224-228](): Compute FFT bin frequencies and mel-scale center frequencies
2. **Ramp construction** [librosa/filters.py:230-231](): Create difference matrix between mel and FFT frequencies  
3. **Triangular shaping** [librosa/filters.py:233-239](): Form overlapping triangles using lower/upper slopes
4. **Normalization** [librosa/filters.py:241-249](): Apply Slaney (area) normalization or L_p norm

```mermaid
graph TB
    Input["Input Parameters<br/>sr, n_fft, n_mels, fmin, fmax"]
    
    subgraph "Frequency Setup"
        FFTFreq["fftfreqs = fft_frequencies(sr, n_fft)"]
        MelFreq["mel_f = mel_frequencies(n_mels+2, fmin, fmax, htk)"]
    end
    
    subgraph "Filter Construction"
        Diff["fdiff = np.diff(mel_f)<br/>ramps = np.subtract.outer(mel_f, fftfreqs)"]
        Slopes["For each filter i:<br/>lower = -ramps[i] / fdiff[i]<br/>upper = ramps[i+2] / fdiff[i+1]"]
        Combine["weights[i] = max(0, min(lower, upper))"]
    end
    
    subgraph "Normalization"
        Slaney["If norm=='slaney':<br/>enorm = 2.0 / (mel_f[2:n_mels+2] - mel_f[:n_mels])"]
        LpNorm["Else:<br/>util.normalize(weights, norm=norm)"]
    end
    
    Input --> FFTFreq
    Input --> MelFreq
    FFTFreq --> Diff
    MelFreq --> Diff
    Diff --> Slopes
    Slopes --> Combine
    Combine --> Slaney
    Combine --> LpNorm
    Slaney --> Output["Mel Filter Matrix"]
    LpNorm --> Output
```

The function includes validation [librosa/filters.py:252-260]() to warn if empty filters are detected, which can occur when the frequency resolution is insufficient for the requested number of mel bands.

**Sources:** [librosa/filters.py:128-262](), [tests/test_filters.py:86-108](), [tests/test_filters.py:113-133]()

---

## Chroma Filter Banks

The `chroma()` function creates a filter bank that maps FFT bins onto 12 or more pitch classes, collapsing octave information to produce a representation suitable for harmonic and tonal analysis.

### Design Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `sr` | Sampling rate | Required |
| `n_fft` | Number of FFT bins | Required |
| `n_chroma` | Number of chroma bins | 12 |
| `tuning` | Tuning offset (fractions of bin) | 0.0 |
| `ctroct` | Center octave for Gaussian weighting | 5.0 |
| `octwidth` | Gaussian half-width in octaves | 2 |
| `norm` | Normalization factor | 2 |
| `base_c` | Start at C (True) or A (False) | True |

### Construction Algorithm

```mermaid
graph TB
    subgraph "Frequency to Chroma Bin Mapping"
        Hz["frequencies = linspace(0, sr, n_fft)[1:]"]
        Octs["frqbins = n_chroma * hz_to_octs(frequencies, tuning)"]
        BinWidth["binwidthbins = max(frqbins[1:] - frqbins[:-1], 1.0)"]
    end
    
    subgraph "Gaussian Bump Construction"
        Dist["D = subtract.outer(frqbins, arange(n_chroma))"]
        Wrap["D = remainder(D + n_chroma/2 + 10*n_chroma, n_chroma) - n_chroma/2"]
        Gauss["wts = exp(-0.5 * (2*D / binwidthbins)**2)"]
    end
    
    subgraph "Weighting and Rotation"
        Norm["normalize(wts, norm=norm, axis=0)"]
        OctWeight["If octwidth: wts *= exp(-0.5 * ((frqbins/n_chroma - ctroct)/octwidth)**2)"]
        Roll["If base_c: wts = roll(wts, -3*(n_chroma//12), axis=0)"]
    end
    
    Hz --> Octs
    Octs --> BinWidth
    BinWidth --> Dist
    Dist --> Wrap
    Wrap --> Gauss
    Gauss --> Norm
    Norm --> OctWeight
    OctWeight --> Roll
    Roll --> Output["Chroma Filter Matrix<br/>(n_chroma, 1+n_fft/2)"]
```

The chroma filter implementation [librosa/filters.py:366-407]() consists of:

1. **Frequency binning** [librosa/filters.py:368-379](): Map FFT bins to fractional chroma bins using `hz_to_octs()`
2. **Gaussian bumps** [librosa/filters.py:381-391](): Create Gaussian-shaped filters centered on each pitch class with wrapping modulo `n_chroma`
3. **Octave weighting** [librosa/filters.py:397-401](): Apply optional Gaussian weighting to emphasize a particular octave range
4. **Base rotation** [librosa/filters.py:403-404](): Rotate filter bank to start at C instead of A

### Constant-Q to Chroma Mapping

The `cq_to_chroma()` function [librosa/filters.py:994-1119]() provides an alternative path from CQT bins to chroma:

```mermaid
graph LR
    subgraph "Input"
        CQT["CQT Matrix<br/>(n_bins, n_frames)"]
        Params["bins_per_octave<br/>n_chroma<br/>fmin"]
    end
    
    subgraph "Mapping Matrix Construction"
        Merge["n_merge = bins_per_octave / n_chroma"]
        Identity["eye(n_chroma)"]
        Repeat["repeat(eye, n_merge, axis=1)"]
        Roll["roll(cq_to_ch, -n_merge//2, axis=1)"]
        Tile["tile(cq_to_ch, n_octaves)"]
        Rotate["roll(cq_to_ch, roll_amount, axis=0)"]
    end
    
    subgraph "Optional Smoothing"
        Conv["If window: convolve(cq_to_ch, window, mode='same')"]
    end
    
    CQT --> Identity
    Params --> Merge
    Identity --> Repeat
    Repeat --> Roll
    Roll --> Tile
    Tile --> Rotate
    Rotate --> Conv
    Conv --> Output["Chroma Mapping Matrix<br/>(n_chroma, n_input)"]
```

This approach bins CQT frequencies into chroma bins by:
- Tiling an identity matrix to merge fractional bins [librosa/filters.py:1087-1096]()
- Rolling to align with the correct MIDI note offset [librosa/filters.py:1099-1114]()
- Optional convolution with a smoothing window [librosa/filters.py:1116-1117]()

**Sources:** [librosa/filters.py:266-407](), [librosa/filters.py:994-1119](), [tests/test_filters.py:169-202](), [tests/test_filters.py:411-468]()

---

## Wavelet Filter Banks

The `wavelet()` function constructs complex-valued filters for constant-Q and variable-Q transforms. These filters are windowed complex sinusoids with frequency-dependent lengths, forming the basis for musical pitch analysis.

### Wavelet Filter Design

```mermaid
graph TB
    subgraph "Input Specification"
        Freqs["freqs: np.ndarray<br/>(center frequencies in Hz)"]
        Params["sr, filter_scale, window, gamma, alpha"]
    end
    
    subgraph "Length Calculation"
        Alpha["alpha = _relative_bandwidth(freqs)<br/>or user-provided"]
        Gamma["gamma offset for VQT"]
        Q["Q = filter_scale / alpha"]
        Len["lengths = Q * sr / (freqs + gamma/alpha)"]
        Cutoff["f_cutoff = max(freqs * (1 + 0.5*window_bw/Q) + 0.5*gamma)"]
    end
    
    subgraph "Filter Construction"
        Phasor["sig = phasor(arange(-len/2, len/2) * 2*pi*freq/sr)"]
        Window["sig *= __float_window(window)(len(sig))"]
        Norm["sig = normalize(sig, norm=norm)"]
    end
    
    subgraph "Padding and Stacking"
        MaxLen["max_len = max(lengths)<br/>If pad_fft: max_len = 2^ceil(log2(max_len))"]
        Pad["For each filter:<br/>pad_center(filt, size=max_len)"]
    end
    
    Freqs --> Alpha
    Params --> Alpha
    Alpha --> Q
    Gamma --> Len
    Q --> Len
    Len --> Phasor
    Phasor --> Window
    Window --> Norm
    Norm --> Pad
    MaxLen --> Pad
    Pad --> Output["Filter Bank<br/>(n_bins, max_len)<br/>Complex-valued"]
```

### Key Components

**1. Relative Bandwidth (`_relative_bandwidth`)** [librosa/filters.py:813-843]():
Computes the bandwidth coefficient `alpha` for each frequency based on local octave resolution:
- For edge frequencies: `bpo[0] = 1 / (log2(f[1]) - log2(f[0]))`
- For interior: `bpo[i] = 2 / (log2(f[i+1]) - log2(f[i-1]))`
- Then: `alpha = (2^(2/bpo) - 1) / (2^(2/bpo) + 1)`

**2. Wavelet Lengths (`wavelet_lengths`)** [librosa/filters.py:682-810]():
Determines the time-domain length of each filter based on:

| Variable | Formula | Purpose |
|----------|---------|---------|
| `alpha` | Relative bandwidth coefficient | Controls frequency resolution |
| `gamma` | Bandwidth offset | Variable-Q parameter (0 for CQT) |
| `Q` | `filter_scale / alpha` | Quality factor |
| `lengths` | `Q * sr / (freqs + gamma/alpha)` | Filter duration in samples |
| `f_cutoff` | `max(freqs * (1 + 0.5*window_bw/Q) + 0.5*gamma)` | Maximum frequency reached |

When `gamma=None`, it is computed to match equivalent rectangular bandwidth (ERB): `gamma = 24.7 * alpha / 0.108` [librosa/filters.py:796-797]().

**3. Complex Sinusoid Generation** [librosa/filters.py:965-978]():
Each filter is constructed as:
1. Create complex exponential: `phasor(t * 2π * freq / sr)` where `t ∈ [-len/2, len/2)`
2. Apply window function: multiply by `window(len(sig))`
3. Normalize: apply user-specified norm (typically L1)

**Sources:** [librosa/filters.py:682-810](), [librosa/filters.py:813-843](), [librosa/filters.py:847-991](), [tests/test_filters.py:291-328]()

---

## Semitone Filter Banks

The `semitone_filterbank()` function creates a multi-rate IIR (infinite impulse response) filter bank centered at the 88 fundamental frequencies of a grand piano keyboard, using elliptic band-pass filters.

### Multi-Rate Architecture

```mermaid
graph TB
    subgraph "Frequency Specification"
        MR["mr_frequencies(tuning)<br/>Returns (center_freqs, sample_rates)"]
        Manual["User-provided<br/>center_freqs, sample_rates"]
    end
    
    subgraph "Frequency Bands"
        Low["MIDI 24-59<br/>(C0-B3)<br/>sr = 882 Hz"]
        Mid["MIDI 60-93<br/>(C4-A6)<br/>sr = 4410 Hz"]
        High["MIDI 94-108<br/>(A#6-C8)<br/>sr = 22050 Hz"]
    end
    
    subgraph "IIR Filter Design"
        Design["For each frequency:<br/>scipy.signal.iirdesign()"]
        Params["Q factor = 25<br/>passband_ripple = 1 dB<br/>stopband_attenuation = 50 dB<br/>ftype = 'ellip'"]
        Layout["Output format:<br/>'ba' (numerator/denominator)<br/>'sos' (second-order sections)"]
    end
    
    MR --> Low
    MR --> Mid
    MR --> High
    Manual --> Design
    Low --> Design
    Mid --> Design
    High --> Design
    Params --> Design
    Design --> Layout
    Layout --> Output["filterbank: list of filter coefficients<br/>sample_rates: array"]
```

### Implementation Details

**`mr_frequencies()`** [librosa/filters.py:1363-1414]():
Generates 85 center frequencies (MIDI 24-108) with corresponding sample rates:
- MIDI 24-59: 882 Hz (36 filters)
- MIDI 60-93: 4410 Hz (34 filters)  
- MIDI 94-108: 22050 Hz (15 filters)

The multi-rate approach keeps filter orders manageable while maintaining good frequency resolution across the entire range.

**`_multirate_fb()`** [librosa/filters.py:1242-1360]():
Core construction function that:
1. Computes filter bandwidths: `B = f_center / Q` [librosa/filters.py:1332]()
2. Designs IIR filters using `scipy.signal.iirdesign()` [librosa/filters.py:1348-1356]()
3. Returns filter coefficients in 'ba', 'sos', or 'zpk' format

The band-pass filters have:
- Passband: `[f_center - 0.5*B, f_center + 0.5*B]`
- Stopband: `[f_center - B, f_center + B]`

**Sources:** [librosa/filters.py:1242-1360](), [librosa/filters.py:1363-1414](), [librosa/filters.py:1417-1530](), [tests/test_filters.py:501-535]()

---

## Window Functions

Window functions control the time-frequency trade-off in filter bank design. Librosa provides windowing utilities that support fractional lengths and bandwidth calculations.

### Window Management

```mermaid
graph LR
    subgraph "Window Specification"
        String["String: 'hann', 'hamming', etc."]
        Tuple["Tuple: ('kaiser', beta)"]
        Numeric["Numeric: treated as kaiser beta"]
        Callable["Callable: window(length)"]
        Array["Array: pre-computed window"]
    end
    
    subgraph "get_window()"
        Parse["Parse window spec"]
        SciPy["scipy.signal.get_window()"]
        Call["Call user function"]
        Validate["Validate array length"]
    end
    
    subgraph "Fractional Length Support"
        FloatWin["__float_window(window_spec)"]
        Wrap["Returns wrapper that:<br/>1. Computes window at floor(n)<br/>2. Pads to ceil(n)<br/>3. Zeros out floor(n):ceil(n)"]
    end
    
    String --> Parse
    Tuple --> Parse
    Numeric --> Parse
    Callable --> Call
    Array --> Validate
    Parse --> SciPy
    SciPy --> Output["Window Array"]
    Call --> Output
    Validate --> Output
    
    Output --> FloatWin
    FloatWin --> Wrap
```

### Window Bandwidth

The `window_bandwidth()` function [librosa/filters.py:1122-1169]() computes the equivalent noise bandwidth (ENBW):

```
ENBW = n * sum(window²) / sum(window)²
```

Pre-computed bandwidths are stored in `WINDOW_BANDWIDTHS` dictionary [librosa/filters.py:84-124]() for common windows:

| Window | ENBW |
|--------|------|
| `'boxcar'` / `'rect'` | 1.0 |
| `'hann'` | 1.500 |
| `'hamming'` | 1.363 |
| `'blackman'` | 1.727 |
| `'kaiser'` (β=4) | 2.005 |
| `'flattop'` | 2.776 |

For unlisted windows, ENBW is computed dynamically [librosa/filters.py:1163-1167]().

### Fractional Window Support

The `__float_window()` decorator [librosa/filters.py:410-433]() enables fractional-length windows for wavelet construction:
- Input: fractional length `n` (e.g., 16.75)
- Output: array of length `ceil(n)` with values at indices `>= floor(n)` set to zero
- Ensures smooth filter length transitions

**Sources:** [librosa/filters.py:84-124](), [librosa/filters.py:410-433](), [librosa/filters.py:1122-1169](), [librosa/filters.py:1172-1239](), [tests/test_filters.py:221-253](), [tests/test_filters.py:476-498]()

---

## Integration with Time-Frequency Transforms

Filter banks constructed by this module are used throughout librosa's time-frequency analysis pipeline:

```mermaid
graph TB
    subgraph "Filter Bank Construction"
        MelFB["mel() filter bank"]
        ChromaFB["chroma() filter bank"]
        WaveletFB["wavelet() basis"]
        SemitoneFB["semitone_filterbank()"]
    end
    
    subgraph "Transform Modules"
        CQT["cqt() / vqt()<br/>librosa.core.constantq"]
        PseudoCQT["pseudo_cqt()<br/>Single FFT size"]
        HybridCQT["hybrid_cqt()<br/>Mixed approach"]
    end
    
    subgraph "Feature Extraction"
        MelSpec["melspectrogram()<br/>librosa.feature"]
        MFCC["mfcc()"]
        ChromaSTFT["chroma_stft()"]
        ChromaCQT["chroma_cqt()"]
    end
    
    subgraph "Applications"
        Speech["Speech recognition"]
        MIR["Music information retrieval"]
        Audio["Audio classification"]
    end
    
    WaveletFB --> CQT
    WaveletFB --> PseudoCQT
    WaveletFB --> HybridCQT
    
    MelFB --> MelSpec
    MelSpec --> MFCC
    
    ChromaFB --> ChromaSTFT
    WaveletFB --> ChromaCQT
    
    MelSpec --> Speech
    MFCC --> Speech
    ChromaSTFT --> MIR
    ChromaCQT --> MIR
    CQT --> MIR
    MelSpec --> Audio
```

### Usage in Constant-Q Transform

The CQT implementation [librosa/core/constantq.py]() uses wavelet filters:

1. **Filter construction** [librosa/core/constantq.py:1062-1071](): Call `filters.wavelet()` with target frequencies
2. **FFT transformation** [librosa/core/constantq.py:1083-1084](): Convert time-domain wavelets to frequency domain
3. **Sparsification** [librosa/core/constantq.py:1087](): Apply `util.sparsify_rows()` to reduce memory
4. **STFT multiplication** [librosa/core/constantq.py:1120-1146](): Multiply sparse filter matrix with STFT

The recursive sub-sampling approach:
- Top octave: full sample rate
- Each lower octave: downsample by 2× and halve hop length [librosa/core/constantq.py:1020-1025]()
- Early downsampling [librosa/core/constantq.py:1149-1190](): Pre-downsample when possible to reduce computation

### Usage in Feature Extraction

Mel filter banks are applied to power spectrograms:
```python
# From librosa.feature.melspectrogram
S = np.abs(stft(y, **stft_params))**2
mel_basis = filters.mel(sr=sr, n_fft=n_fft, **kwargs)
return np.einsum('...ft,mf->...mt', S, mel_basis, optimize=True)
```

Chroma filter banks map STFT or CQT to pitch classes:
```python
# From librosa.feature.chroma_stft
S = np.abs(stft(y))**2
chromafb = filters.chroma(sr=sr, n_fft=n_fft, **kwargs)
raw_chroma = np.einsum('...ft,cf->...ct', S, chromafb, optimize=True)
```

**Sources:** [librosa/core/constantq.py:1048-1089](), [librosa/core/constantq.py:1120-1146](), [librosa/core/constantq.py:1149-1190]()

---

## Caching and Performance

All major filter construction functions use the `@cache` decorator with level 10 caching [librosa/filters.py:127](), [librosa/filters.py:265](), [librosa/filters.py:846](), [librosa/filters.py:994]():

```mermaid
graph LR
    subgraph "Cache System"
        Call["Function call with parameters"]
        Hash["Hash parameters to cache key"]
        Check["Check cache"]
        Hit["Cache hit: return stored result"]
        Miss["Cache miss: compute"]
        Store["Store in cache"]
    end
    
    Call --> Hash
    Hash --> Check
    Check --> Hit
    Check --> Miss
    Miss --> Compute["Execute filter construction"]
    Compute --> Store
    Store --> Return["Return result"]
    Hit --> Return
```

The cache system:
- Level 10: Relatively stable, medium priority
- Avoids recomputing identical filter banks across multiple calls
- Particularly important for iterative algorithms (e.g., beat tracking, onset detection)
- Cache key includes all parameters affecting filter shape

**Performance considerations:**

| Filter Type | Typical Cost | Key Parameters |
|-------------|--------------|----------------|
| `mel()` | O(n_mels × n_fft) | Dense matrix construction |
| `chroma()` | O(n_chroma × n_fft) | Gaussian computation per bin |
| `wavelet()` | O(n_bins × max_length) | Complex phasor + window application |
| `wavelet_lengths()` | O(n_bins) | Bandwidth calculation |

The wavelet filter FFT transformation [librosa/core/constantq.py:1048-1089]() is also cached at level 10, providing significant speedup for repeated CQT/VQT calls with identical parameters.

**Sources:** [librosa/filters.py:127](), [librosa/filters.py:265](), [librosa/filters.py:681](), [librosa/filters.py:846](), [librosa/filters.py:994](), [librosa/core/constantq.py:1048]()

---

## Error Handling and Validation

The filter bank construction functions include comprehensive parameter validation:

### Common Validation Patterns

```mermaid
graph TB
    subgraph "Parameter Checks"
        Positive["Check sr, n_fft, n_bins > 0"]
        Nyquist["Check fmax <= sr/2"]
        Order["Check frequency order (ascending)"]
        Scale["Check filter_scale > 0"]
        Gamma["Check gamma >= 0 (if specified)"]
    end
    
    subgraph "Results Validation"
        Empty["Check for empty filters"]
        Overflow["Check f_cutoff <= Nyquist"]
        Length["Check filter lengths valid"]
    end
    
    subgraph "Error Types"
        ParamErr["ParameterError:<br/>Invalid input parameters"]
        Warning["UserWarning:<br/>Potential issues"]
    end
    
    Positive --> ParamErr
    Nyquist --> ParamErr
    Order --> ParamErr
    Scale --> ParamErr
    Gamma --> ParamErr
    
    Empty --> Warning
    Overflow --> ParamErr
    Length --> ParamErr
```

### Examples

**Mel filter validation** [librosa/filters.py:252-260]():
```python
if not np.all((mel_f[:-2] == 0) | (weights.max(axis=1) > 0)):
    warnings.warn("Empty filters detected in mel frequency basis...")
```

**Wavelet length validation** [librosa/filters.py:775-788]():
```python
if filter_scale <= 0:
    raise ParameterError(f"filter_scale={filter_scale} must be positive")
if gamma is not None and gamma < 0:
    raise ParameterError(f"gamma={gamma} must be non-negative")
if np.any(freqs <= 0):
    raise ParameterError("frequencies must be strictly positive")
if len(freqs) > 1 and np.any(freqs[:-1] > freqs[1:]):
    raise ParameterError("Frequency array must be in strictly ascending order")
```

**CQT/VQT Nyquist check** [librosa/core/constantq.py:965-969]():
```python
if filter_cutoff > nyquist:
    raise ParameterError(
        f"Wavelet basis with max frequency={fmax_t} would exceed "
        f"the Nyquist frequency={nyquist}..."
    )
```

**Sources:** [librosa/filters.py:252-260](), [librosa/filters.py:775-788](), [librosa/core/constantq.py:965-969](), [tests/test_filters.py:330-378]()

---

## Testing and Quality Assurance

The filter bank module includes extensive test coverage verifying:

### Numerical Accuracy Tests

- **Matlab compatibility** [tests/test_filters.py:86-108](): Mel and chroma filters match reference implementations
- **Normalization correctness** [tests/test_filters.py:136-146](): L1, L2, L∞ norms verified
- **Window bandwidth** [tests/test_filters.py:380-393](): ENBW matches theoretical values

### Structural Tests

- **Empty filter detection** [tests/test_filters.py:153-167](): Warning triggered for pathological parameters
- **CQ to chroma mapping** [tests/test_filters.py:411-468](): Correct pitch class assignments
- **Fractional window support** [tests/test_filters.py:221-253](): Edge cases handled correctly

### Integration Tests

- **CQT/VQT accuracy** [tests/test_constantq.py](): Filter banks produce expected frequency responses
- **White noise response** [tests/test_constantq.py:495-529](): Filters have uniform response to broadband signals
- **Impulse response** [tests/test_constantq.py:453-481](): Filter energy is constant across frequency bands

**Sources:** [tests/test_filters.py:50-575](), [tests/test_constantq.py:28-784]()

---

# Page: Constant-Q and Variable-Q Transforms

# Constant-Q and Variable-Q Transforms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [librosa/core/constantq.py](librosa/core/constantq.py)
- [librosa/filters.py](librosa/filters.py)
- [tests/test_constantq.py](tests/test_constantq.py)
- [tests/test_filters.py](tests/test_filters.py)

</details>



This document describes librosa's implementation of Constant-Q Transform (CQT) and Variable-Q Transform (VQT), which provide time-frequency representations with logarithmic frequency resolution suitable for musical analysis. These transforms use wavelet-based filter banks with geometric frequency spacing.

For filter bank construction details beyond CQT/VQT, see [Filter Bank Construction](#3.1). For feature extraction using these transforms, see [Chroma and Tonal Features](#4.2). For general spectral transforms, see [STFT and Spectral Transforms](#2.2).

## Purpose and Scope

The CQT and VQT implementations provide:
- **Constant-Q Transform**: Fixed quality factor (Q) across all frequencies, with bandwidth proportional to center frequency
- **Variable-Q Transform**: Generalized version with offset bandwidth controlled by `gamma` parameter
- **Hybrid CQT**: Combines full CQT for low frequencies with efficient pseudo CQT for high frequencies
- **Inverse transforms**: Reconstruction methods including direct inversion (`icqt`) and phase estimation (`griffinlim_cqt`)

Sources: [librosa/core/constantq.py:1-1501]()

## Transform Architecture

```mermaid
graph TB
    subgraph "User-Facing Transforms"
        CQT["cqt()<br/>Basic constant-Q"]
        VQT["vqt()<br/>Variable-Q with gamma"]
        HCQT["hybrid_cqt()<br/>Mixed approach"]
        PCQT["pseudo_cqt()<br/>Single FFT"]
    end
    
    subgraph "Inverse Transforms"
        ICQT["icqt()<br/>Direct inversion"]
        GLCQT["griffinlim_cqt()<br/>Phase estimation"]
    end
    
    subgraph "Filter Bank Construction"
        Wavelet["wavelet()<br/>Build filter basis"]
        WaveletLen["wavelet_lengths()<br/>Compute filter sizes"]
        RelBW["_relative_bandwidth()<br/>Calculate alpha"]
    end
    
    subgraph "Core Processing"
        VQTFilterFFT["__vqt_filter_fft()<br/>FFT domain filters"]
        CQTResponse["__cqt_response()<br/>Apply filters to STFT"]
        EarlyDS["__early_downsample()<br/>Pre-processing optimization"]
        TrimStack["__trim_stack()<br/>Combine octaves"]
    end
    
    subgraph "External Dependencies"
        STFT["stft()<br/>core.spectrum"]
        ISTFT["istft()<br/>core.spectrum"]
        Resample["resample()<br/>core.audio"]
        IntervalFreqs["interval_frequencies()<br/>core.intervals"]
    end
    
    CQT --> VQT
    VQT --> EarlyDS
    VQT --> VQTFilterFFT
    VQT --> CQTResponse
    VQT --> TrimStack
    
    HCQT --> PCQT
    HCQT --> CQT
    
    PCQT --> VQTFilterFFT
    PCQT --> CQTResponse
    
    VQTFilterFFT --> Wavelet
    Wavelet --> WaveletLen
    WaveletLen --> RelBW
    
    CQTResponse --> STFT
    
    ICQT --> VQTFilterFFT
    ICQT --> ISTFT
    ICQT --> Resample
    
    GLCQT --> CQT
    GLCQT --> ICQT
    
    VQT --> IntervalFreqs
    VQT --> Resample
```

**Transform Hierarchy and Dependencies**

Sources: [librosa/core/constantq.py:22-1501](), [librosa/filters.py:846-992]()

## Constant-Q Transform (CQT)

The `cqt()` function is implemented as a special case of VQT with `gamma=0`, ensuring constant quality factor Q across all frequencies. The transform uses recursive sub-sampling described by Schoerkhuber & Klapuri (2010).

### Key Parameters

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `y` | np.ndarray | required | Input audio signal (multi-channel supported) |
| `sr` | float | 22050 | Sampling rate |
| `hop_length` | int | 512 | Samples between successive columns |
| `fmin` | float | C1 (~32.7 Hz) | Minimum frequency |
| `n_bins` | int | 84 | Number of frequency bins |
| `bins_per_octave` | int | 12 | Bins per octave (frequency resolution) |
| `tuning` | float | 0.0 | Tuning offset in fractions of a bin |
| `filter_scale` | float | 1.0 | Time resolution control (<1 = shorter windows) |
| `scale` | bool | True | Normalize by sqrt(filter length) |

**Implementation**: [librosa/core/constantq.py:27-189]()

The actual computation delegates to `vqt()` with `gamma=0`:

```python
return vqt(
    y=y,
    sr=sr,
    hop_length=hop_length,
    fmin=fmin,
    n_bins=n_bins,
    intervals="equal",
    gamma=0,  # Constant-Q condition
    bins_per_octave=bins_per_octave,
    ...
)
```

Sources: [librosa/core/constantq.py:170-189]()

## Variable-Q Transform (VQT)

The `vqt()` function provides a generalized transform where filter bandwidth is determined by:

```
B[k] = alpha[k] * f[k] + gamma
```

where:
- `B[k]` is the bandwidth of filter k
- `f[k]` is the center frequency
- `alpha[k]` is the relative bandwidth coefficient
- `gamma` is a bandwidth offset

### Gamma Parameter Modes

| `gamma` Value | Behavior | Use Case |
|---------------|----------|----------|
| `0` | Constant-Q transform | Traditional CQT |
| `> 0` | Fixed bandwidth offset | Custom resolution |
| `None` | ERB-proportional bandwidth | Perceptual modeling |

When `gamma=None`, the bandwidth is set to match a constant fraction of the Equivalent Rectangular Bandwidth (ERB):

```
gamma[k] = 24.7 * alpha[k] / 0.108
```

This follows the ERB model: `ERB(f) = 24.7 + 0.108 * f` from Glasberg & Moore (1990).

Sources: [librosa/core/constantq.py:760-1046](), [librosa/filters.py:682-810]()

### Recursive Sub-Sampling Process

```mermaid
graph TB
    Input["Input Audio y<br/>at sr Hz"]
    
    subgraph "Octave 0 (Highest)"
        Freq0["Top octave frequencies<br/>freqs[-bpo:]"]
        Filter0["__vqt_filter_fft()<br/>Build filters at sr"]
        Response0["__cqt_response()<br/>Apply via STFT"]
    end
    
    subgraph "Octave 1"
        DS1["Downsample by 2<br/>sr/2, hop/2"]
        Freq1["Next octave down<br/>freqs[-2*bpo:-bpo]"]
        Filter1["__vqt_filter_fft()<br/>Build filters at sr/2"]
        Response1["__cqt_response()<br/>Apply via STFT"]
    end
    
    subgraph "Octave N"
        DSN["Downsample by 2^N<br/>sr/2^N, hop/2^N"]
        FreqN["Lowest octave<br/>freqs[0:bpo]"]
        FilterN["__vqt_filter_fft()<br/>Build filters at sr/2^N"]
        ResponseN["__cqt_response()<br/>Apply via STFT"]
    end
    
    Stack["__trim_stack()<br/>Combine all octaves"]
    Output["VQT output<br/>[n_bins x n_frames]"]
    
    Input --> Freq0
    Freq0 --> Filter0
    Filter0 --> Response0
    
    Input --> DS1
    DS1 --> Freq1
    Freq1 --> Filter1
    Filter1 --> Response1
    
    Input --> DSN
    DSN --> FreqN
    FreqN --> FilterN
    FilterN --> ResponseN
    
    Response0 --> Stack
    Response1 --> Stack
    ResponseN --> Stack
    
    Stack --> Output
```

**Recursive Sub-Sampling Strategy**

The VQT processes one octave at a time from highest to lowest frequency. Each octave uses a downsampled version of the input signal, making filter computation more efficient at lower frequencies.

Sources: [librosa/core/constantq.py:984-1046]()

### Early Downsampling Optimization

Before octave processing begins, the implementation can perform early downsampling if:
1. The Nyquist frequency significantly exceeds the required passband
2. The hop length is divisible by sufficient powers of 2

This optimization is computed by `__early_downsample_count()` and applied by `__early_downsample()`:

**Implementation**: [librosa/core/constantq.py:1149-1190]()

Sources: [librosa/core/constantq.py:980-982]()

## Hybrid and Pseudo CQT

### Hybrid CQT

The `hybrid_cqt()` function automatically selects between full CQT and pseudo CQT based on filter lengths. Filters that fit within `2 * hop_length` after padding use pseudo CQT (magnitude-only, single FFT), while longer filters use full CQT (complex-valued, recursive).

```mermaid
graph LR
    Input["Input Signal"]
    
    subgraph "Filter Length Analysis"
        ComputeLengths["wavelet_lengths()<br/>Compute all filter lengths"]
        CheckFit["Check: 2^ceil(log2(length)) < 2*hop_length"]
    end
    
    subgraph "High Frequencies"
        UsePseudo["Use pseudo_cqt()<br/>Magnitude-only, efficient"]
        PseudoFilters["Filters fit in 2*hop"]
    end
    
    subgraph "Low Frequencies"
        UseFull["Use cqt()<br/>Complex-valued, accurate"]
        FullFilters["Filters need more space"]
    end
    
    Combine["Stack results<br/>__trim_stack()"]
    Output["Hybrid CQT Output"]
    
    Input --> ComputeLengths
    ComputeLengths --> CheckFit
    
    CheckFit -->|"Fits"| PseudoFilters
    CheckFit -->|"Too long"| FullFilters
    
    PseudoFilters --> UsePseudo
    FullFilters --> UseFull
    
    UsePseudo --> Combine
    UseFull --> Combine
    
    Combine --> Output
```

**Hybrid CQT Decision Logic**

Sources: [librosa/core/constantq.py:192-374]()

### Pseudo CQT

The `pseudo_cqt()` uses a single FFT size for all frequencies, computed as the smallest power of 2 that is ≥ max(longest filter, 2 × hop_length). This is more efficient but magnitude-only.

Key differences from full CQT:
- **Single FFT size**: All filters use the same transform length
- **Magnitude-only**: Returns absolute values, not complex
- **No recursive downsampling**: Processes entire signal at once
- **Faster**: Suitable when time resolution is adequate

**Implementation**: [librosa/core/constantq.py:376-531]()

The pseudo CQT normalizes output by:
```python
if scale:
    C /= np.sqrt(n_fft)
else:
    C *= np.sqrt(lengths / n_fft)
```

Sources: [librosa/core/constantq.py:508-529]()

## Filter Bank Construction

### Wavelet Basis Function

The `wavelet()` function in `librosa.filters` constructs time-domain wavelet filters as windowed complex sinusoids:

```mermaid
graph TB
    subgraph "Input Specification"
        Freqs["freqs: np.ndarray<br/>Center frequencies (Hz)"]
        Params["Parameters:<br/>sr, window, filter_scale, gamma, alpha"]
    end
    
    subgraph "Length Calculation"
        CalcLengths["wavelet_lengths()<br/>Q = filter_scale / alpha<br/>lengths = Q * sr / (freqs + gamma/alpha)"]
        RelBW["_relative_bandwidth()<br/>Compute alpha from frequency spacing"]
    end
    
    subgraph "Filter Construction"
        Loop["For each frequency:"]
        Phasor["util.phasor()<br/>Complex exponential"]
        Window["__float_window()<br/>Apply windowing"]
        Normalize["util.normalize()<br/>Normalize by norm parameter"]
    end
    
    subgraph "Post-Processing"
        Pad["util.pad_center()<br/>Zero-pad to power of 2 if pad_fft=True"]
        Stack["Stack into matrix<br/>[n_bins x n_fft]"]
    end
    
    Output["Filter bank F<br/>Lengths array"]
    
    Freqs --> CalcLengths
    Params --> CalcLengths
    Freqs --> RelBW
    RelBW --> CalcLengths
    
    CalcLengths --> Loop
    Loop --> Phasor
    Phasor --> Window
    Window --> Normalize
    
    Normalize --> Pad
    Pad --> Stack
    Stack --> Output
```

**Wavelet Filter Bank Construction Pipeline**

Sources: [librosa/filters.py:846-992]()

### Filter Length Computation

The `wavelet_lengths()` function determines how long each filter should be in the time domain:

| Variable | Formula | Meaning |
|----------|---------|---------|
| `alpha` | `(2^(2/bpo) - 1) / (2^(2/bpo) + 1)` | Relative bandwidth coefficient |
| `Q` | `filter_scale / alpha` | Quality factor |
| `lengths` | `Q * sr / (freqs + gamma/alpha)` | Filter length in samples |
| `f_cutoff` | `max(freqs * (1 + 0.5*BW/Q) + 0.5*gamma)` | Highest frequency content |

The `f_cutoff` value ensures all filter main lobes remain below Nyquist frequency.

Sources: [librosa/filters.py:682-810]()

### Relative Bandwidth Calculation

The helper function `_relative_bandwidth()` computes the `alpha` coefficient from the frequency array by approximating local octave resolution:

```python
bpo[0] = 1 / (logf[1] - logf[0])          # First bin (forward difference)
bpo[-1] = 1 / (logf[-1] - logf[-2])       # Last bin (backward difference)
bpo[1:-1] = 2 / (logf[2:] - logf[:-2])    # Middle bins (centered difference)

alpha = (2.0 ** (2/bpo) - 1) / (2.0 ** (2/bpo) + 1)
```

Sources: [librosa/filters.py:813-843]()

### CQ to Chroma Mapping

The `cq_to_chroma()` function creates a linear transformation matrix to map CQ bins onto chroma (pitch class) bins:

```mermaid
graph LR
    CQT["CQT Matrix<br/>[n_input x n_frames]"]
    Map["cq_to_chroma matrix<br/>[n_chroma x n_input]"]
    Chroma["Chromagram<br/>[n_chroma x n_frames]"]
    
    subgraph "Matrix Construction"
        Tile["Tile identity matrix<br/>by bins_per_octave / n_chroma"]
        Roll["Roll by -merge/2<br/>to center bins"]
        Repeat["Repeat for n_octaves"]
        Rotate["Rotate by MIDI offset<br/>base_c adjusts C vs A"]
        Convolve["Optional: convolve with window"]
    end
    
    Tile --> Roll
    Roll --> Repeat
    Repeat --> Rotate
    Rotate --> Convolve
    Convolve --> Map
    
    Map --> Chroma
    CQT --> Chroma
```

**CQ to Chroma Transformation Pipeline**

Sources: [librosa/filters.py:994-1120]()

## Inverse CQT

The `icqt()` function reconstructs audio from a CQT representation using the pseudo-inverse of the filter bank.

### Reconstruction Process

```mermaid
graph TB
    Input["CQT Matrix C<br/>[n_bins x n_frames]"]
    
    subgraph "Per-Octave Processing"
        Split["Split C by octave<br/>bins_per_octave slices"]
        
        subgraph "Octave k"
            FilterK["Build filter basis<br/>__vqt_filter_fft()"]
            ConjK["Conjugate transpose<br/>inv_basis = fft_basis.conj().T"]
            PowerK["Compute freq power<br/>1 / sum(abs2(inv_basis))"]
            ProjectK["Inverse project:<br/>einsum with C[octave_k]"]
            ISTFTK["istft()<br/>window='ones'"]
            ResampleK["Resample to sr<br/>if downsampled"]
        end
        
        Accumulate["Sum all octaves<br/>y += y_oct"]
    end
    
    FixLength["util.fix_length()<br/>if length specified"]
    Output["Reconstructed audio y"]
    
    Input --> Split
    Split --> FilterK
    FilterK --> ConjK
    ConjK --> PowerK
    PowerK --> ProjectK
    ProjectK --> ISTFTK
    ISTFTK --> ResampleK
    ResampleK --> Accumulate
    
    Accumulate --> FixLength
    FixLength --> Output
```

**Inverse CQT Reconstruction Process**

Each octave is processed independently:
1. Build the filter basis for that octave's sampling rate
2. Compute the pseudo-inverse (conjugate transpose with power normalization)
3. Project the CQT coefficients back to the frequency domain
4. Use ISTFT to convert to time domain
5. Resample to the target sampling rate
6. Accumulate across all octaves

Sources: [librosa/core/constantq.py:533-757]()

### Scaling in Forward and Inverse

The `scale` parameter controls normalization:

| Direction | `scale=True` | `scale=False` |
|-----------|--------------|---------------|
| Forward (`cqt`) | Divide by `sqrt(lengths)` | No scaling |
| Inverse (`icqt`) | Multiply by `sqrt(lengths)` | No scaling |

When `scale=True`, the transform behaves like an orthonormal transform (analogous to `norm='ortho'` in FFT). When `scale=False`, it behaves like an unnormalized transform.

Sources: [librosa/core/constantq.py:522-529](), [librosa/core/constantq.py:720-733]()

## Griffin-Lim for CQT

The `griffinlim_cqt()` function estimates phase from a CQT magnitude spectrogram using iterative projection, adapted from the Griffin-Lim algorithm for STFT.

### Algorithm Overview

```mermaid
graph TB
    Input["Magnitude CQT |C|<br/>[n_bins x n_frames]"]
    
    InitPhase["Initialize phase:<br/>random or ones"]
    
    Loop["For n_iter iterations:"]
    
    subgraph "Iteration"
        ICQT["y = icqt(|C| * exp(i*phase))"]
        CQT["rebuilt = cqt(y)"]
        Momentum["phase_new = rebuilt - momentum/(1+momentum) * rebuilt_prev"]
        Normalize["phase = phase_new / |phase_new|"]
    end
    
    FinalICQT["Final: y = icqt(|C| * exp(i*phase))"]
    Output["Reconstructed audio y"]
    
    Input --> InitPhase
    InitPhase --> Loop
    Loop --> ICQT
    ICQT --> CQT
    CQT --> Momentum
    Momentum --> Normalize
    Normalize --> Loop
    Loop --> FinalICQT
    FinalICQT --> Output
```

**Griffin-Lim CQT Phase Estimation**

### Key Parameters

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `n_iter` | 32 | Number of iterations |
| `momentum` | 0.99 | Fast Griffin-Lim acceleration (0 = classic) |
| `init` | 'random' | Phase initialization ('random' or None) |
| `random_state` | None | RNG seed for reproducibility |

The `momentum` parameter implements the fast Griffin-Lim method from Perraudin et al. (2013). Values near 1 accelerate convergence but values >1 can be unstable.

Sources: [librosa/core/constantq.py:1209-1478]()

## Core Processing Functions

### __vqt_filter_fft

This cached function generates the frequency-domain filter basis:

**Input**: Center frequencies, sampling rate, filter parameters  
**Output**: Sparse matrix of FFT'd filters, FFT size, filter lengths

Process:
1. Call `filters.wavelet()` to build time-domain filters
2. Determine appropriate FFT size (power of 2, ≥ max filter length, ≥ 2*hop_length)
3. Normalize filters by their length relative to FFT size
4. Apply FFT and retain positive frequencies only
5. Sparsify the result using `util.sparsify_rows()`

Sources: [librosa/core/constantq.py:1048-1089]()

### __cqt_response

This function applies the filter bank to an STFT:

```python
def __cqt_response(y, n_fft, hop_length, fft_basis, mode, 
                   window="ones", phase=True, dtype=None):
    # Compute STFT
    D = stft(y, n_fft=n_fft, hop_length=hop_length, 
             window=window, pad_mode=mode, dtype=dtype)
    
    if not phase:
        D = np.abs(D)  # Magnitude-only for pseudo_cqt
    
    # Matrix multiply: fft_basis @ D
    # Handles multi-channel via reshaping
    return fft_basis.dot(D)
```

The function uses a special window (typically `"ones"` for analysis, `"hann"` for pseudo CQT) and can optionally discard phase information.

Sources: [librosa/core/constantq.py:1120-1147]()

### __trim_stack

This function combines CQT responses from multiple octaves:

**Purpose**: Stack octave arrays into a single output array, handling:
- Variable number of frames per octave (due to downsampling)
- Partial last octave (when `n_bins` is not a multiple of `bins_per_octave`)

The function trims all octaves to the shortest frame count and copies data in reverse octave order (high frequencies first).

Sources: [librosa/core/constantq.py:1092-1117]()

## Parameter Effects and Trade-offs

### Filter Scale

The `filter_scale` parameter controls the time-frequency trade-off:

| Value | Effect | Use Case |
|-------|--------|----------|
| < 1 | Shorter filters, better time resolution | Onset detection, rhythmic analysis |
| = 1 | Standard resolution | General music analysis |
| > 1 | Longer filters, better frequency resolution | Pitch tracking, harmonic analysis |

### Bins Per Octave

Higher `bins_per_octave` provides finer frequency resolution:

| Value | Cents per bin | Use Case |
|-------|---------------|----------|
| 12 | 100 cents | Semitone resolution (Western music) |
| 24 | 50 cents | Quarter-tone resolution |
| 36 | 33.3 cents | High-resolution pitch analysis |

### Sparsity

The `sparsity` parameter (default 0.01) discards up to that fraction of energy in each filter, creating sparse filter matrices:

- **Benefit**: Reduces memory and computation
- **Trade-off**: Slight loss of accuracy in low-energy regions
- **Setting to 0**: Disables sparsification for maximum accuracy

Sources: [librosa/core/constantq.py:38-95](), [librosa/util/utils.py:sparsify_rows]()

## Numerical Precision

Both CQT and VQT support complex dtype specification via the `dtype` parameter:

- **np.complex64** (default): Single precision, sufficient for most applications
- **np.complex128**: Double precision, for high-accuracy research

The inverse transforms (`icqt`, `griffinlim_cqt`) support real dtype specification for output audio:

- **np.float32**: Standard precision audio
- **np.float64**: High-precision reconstruction

Sources: [librosa/core/constantq.py:44](), [librosa/core/constantq.py:549]()

## Usage Patterns

### Basic CQT

```python
C = librosa.cqt(y, sr=sr)  # Default: 7 octaves starting at C1, 12 bins/octave
# Output shape: (84, n_frames)
```

### High-Resolution Analysis

```python
C = librosa.cqt(y, sr=sr, 
                bins_per_octave=36,  # 36 bins/octave
                n_bins=7*36,          # 7 octaves
                filter_scale=2)       # Better frequency resolution
```

### Variable-Q with ERB-Proportional Bandwidth

```python
V = librosa.vqt(y, sr=sr, gamma=None)  # Perceptual bandwidth
```

### Reconstruction

```python
# Direct inversion
y_hat = librosa.icqt(C, sr=sr)

# Phase estimation from magnitude
y_hat = librosa.griffinlim_cqt(np.abs(C), sr=sr, n_iter=32)
```

Sources: [librosa/core/constantq.py:135-169](), [librosa/core/constantq.py:897-914]()

## Testing and Validation

The test suite validates:

1. **Shape correctness**: Output dimensions match expected `n_bins` and frame count
2. **Peak detection**: Tonal signals produce peaks at correct frequency bins
3. **Energy consistency**: Impulse responses show constant energy across octaves
4. **White noise statistics**: Magnitude distributions are approximately constant
5. **Inverse accuracy**: Reconstruction error typically <10% RMSE
6. **Hybrid equivalence**: Hybrid CQT matches full CQT to high precision

Sources: [tests/test_constantq.py:1-784](), [tests/test_filters.py:262-378]()

---

# Page: Feature Extraction

# Feature Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [librosa/feature/spectral.py](librosa/feature/spectral.py)
- [librosa/feature/utils.py](librosa/feature/utils.py)
- [tests/test_features.py](tests/test_features.py)

</details>



This document describes the feature extraction system in librosa, which provides functions for computing spectral, chroma, tonal, and rhythm features from audio signals. The feature extraction layer builds on top of the core audio processing pipeline ([2](#2)) and filter banks ([3](#3)) to produce mid-level and high-level audio descriptors.

For detailed information about specific feature types, see:
- Spectral features: [4.1](#4.1)
- Chroma and tonal features: [4.2](#4.2)
- Rhythm and tempo features: [4.3](#4.3)
- Feature inversion methods: [4.4](#4.4)

## System Architecture

The feature extraction system is organized into several modules under `librosa/feature/`:

```mermaid
graph TB
    subgraph "Input Sources"
        AudioY["Audio time series<br/>(y, sr)"]
        SpectrogramS["Pre-computed<br/>spectrogram (S)"]
        CQTC["Pre-computed<br/>CQT/VQT (C, V)"]
    end
    
    subgraph "librosa.feature.spectral"
        SpectralStats["spectral_centroid()<br/>spectral_bandwidth()<br/>spectral_rolloff()<br/>spectral_flatness()"]
        SpectralComplex["spectral_contrast()<br/>poly_features()"]
        Energy["rms()<br/>zero_crossing_rate()"]
        Melspec["melspectrogram()"]
        MFCC["mfcc()"]
        ChromaSTFT["chroma_stft()"]
        ChromaCQT["chroma_cqt()<br/>chroma_cens()"]
        ChromaVQT["chroma_vqt()"]
        Tonnetz["tonnetz()"]
    end
    
    subgraph "librosa.feature.rhythm"
        Tempogram["tempogram()<br/>fourier_tempogram()"]
        Tempo["tempo()"]
        TempogramRatio["tempogram_ratio()"]
    end
    
    subgraph "librosa.feature.utils"
        Delta["delta()"]
        StackMemory["stack_memory()"]
    end
    
    subgraph "librosa.feature.inverse"
        MelInv["mel_to_stft()<br/>mel_to_audio()"]
        MFCCInv["mfcc_to_mel()<br/>mfcc_to_audio()"]
    end
    
    AudioY --> SpectralStats
    AudioY --> SpectralComplex
    AudioY --> Energy
    AudioY --> Melspec
    AudioY --> ChromaSTFT
    AudioY --> ChromaCQT
    AudioY --> ChromaVQT
    AudioY --> Tempogram
    
    SpectrogramS --> SpectralStats
    SpectrogramS --> SpectralComplex
    SpectrogramS --> Energy
    SpectrogramS --> ChromaSTFT
    
    CQTC --> ChromaCQT
    CQTC --> ChromaVQT
    
    Melspec --> MFCC
    ChromaCQT --> Tonnetz
    ChromaSTFT --> Tonnetz
    
    Tempogram --> Tempo
    Tempogram --> TempogramRatio
    
    MFCC --> Delta
    SpectralStats --> Delta
    ChromaSTFT --> StackMemory
    
    MFCC --> MFCCInv
    Melspec --> MelInv
    MFCCInv --> MelInv
```

**Sources:** [librosa/feature/spectral.py:1-2059](), [librosa/feature/utils.py:1-311]()

## Feature Computation Pathways

Features in librosa can be computed from different input representations, allowing flexibility in processing pipelines:

| Input Type | Parameter | Common Use Case | Applicable Functions |
|------------|-----------|-----------------|---------------------|
| Audio time series | `y`, `sr` | Direct feature extraction from raw audio | All feature functions |
| STFT spectrogram | `S` | When STFT is already computed | Most spectral features, `chroma_stft`, `rms` |
| CQT spectrogram | `C` | When CQT is already computed | `chroma_cqt`, `chroma_cens` |
| VQT spectrogram | `V` | When VQT is already computed | `chroma_vqt` |
| Onset envelope | `onset_envelope` | When onset strength is pre-computed | `tempogram`, `fourier_tempogram` |
| Chroma | `chroma` | When chroma is pre-computed | `tonnetz` |

The dual-input design pattern allows efficient computation when transforms are shared across multiple features. For example:

```python
# Compute STFT once, reuse for multiple features
S = np.abs(librosa.stft(y))
centroid = librosa.feature.spectral_centroid(S=S)
rolloff = librosa.feature.spectral_rolloff(S=S)
```

**Sources:** [librosa/feature/spectral.py:45-57](), [librosa/feature/spectral.py:192-207](), [librosa/feature/spectral.py:1132-1147]()

## Feature Categories

### Spectral Features

Functions that characterize the frequency distribution of audio signals. These are computed from magnitude spectrograms and describe properties like spectral shape, energy distribution, and timbral characteristics.

```mermaid
graph LR
    subgraph "Inputs"
        Y["y, sr"]
        S["S (spectrogram)"]
    end
    
    subgraph "Core Functions"
        Centroid["spectral_centroid()"]
        Bandwidth["spectral_bandwidth()"]
        Contrast["spectral_contrast()"]
        Rolloff["spectral_rolloff()"]
        Flatness["spectral_flatness()"]
        Poly["poly_features()"]
    end
    
    subgraph "Energy Features"
        RMS["rms()"]
        ZCR["zero_crossing_rate()"]
    end
    
    subgraph "Output Shape"
        Out1["(..., 1, t)"]
        Out2["(..., n_bands+1, t)"]
        Out3["(..., order+1, t)"]
    end
    
    Y --> Centroid
    Y --> Bandwidth
    Y --> RMS
    Y --> ZCR
    S --> Centroid
    S --> Bandwidth
    S --> Contrast
    S --> Rolloff
    S --> Flatness
    S --> Poly
    S --> RMS
    
    Centroid --> Out1
    Bandwidth --> Out1
    Rolloff --> Out1
    Flatness --> Out1
    RMS --> Out1
    ZCR --> Out1
    Contrast --> Out2
    Poly --> Out3
```

**Sources:** [librosa/feature/spectral.py:44-1129]()

### Mel and Cepstral Features

Perceptually-motivated features based on the mel scale and cepstral analysis:

- **`melspectrogram()`**: Applies mel filter bank to power spectrogram for perceptual frequency representation
- **`mfcc()`**: Computes Mel-Frequency Cepstral Coefficients via DCT of log mel spectrogram, commonly used in speech/music classification

Both functions support multiple DCT types and liftering operations.

**Sources:** [librosa/feature/spectral.py:1759-2059]()

### Chroma Features

Pitch class profiles that collapse octave information, useful for harmonic and tonal analysis:

| Function | Transform | Description |
|----------|-----------|-------------|
| `chroma_stft()` | STFT | STFT-based chromagram with chroma filter bank |
| `chroma_cqt()` | CQT | Constant-Q chromagram with better frequency resolution |
| `chroma_cens()` | CQT | Chroma Energy Normalized Statistics, robust to dynamics |
| `chroma_vqt()` | VQT | Variable-Q chromagram supporting non-equal temperament |

All chroma functions support tuning estimation and normalization.

**Sources:** [librosa/feature/spectral.py:1131-1698]()

### Tonal Features

Higher-level tonal descriptors:

- **`tonnetz()`**: Computes tonal centroid features (6-dimensional) by projecting chroma onto a harmonic network representing perfect fifths, minor thirds, and major thirds. Based on Harte et al. 2006.

**Sources:** [librosa/feature/spectral.py:1700-1757]()

## Feature Manipulation Utilities

The `librosa.feature` module provides utilities for post-processing features:

### Delta Features

**`delta(data, width=9, order=1, axis=-1, mode='interp')`**

Computes local derivatives using Savitzky-Golay filtering [librosa/feature/utils.py:16-126](). This is commonly used to compute delta and delta-delta features for temporal modeling:

```mermaid
graph LR
    MFCC["mfcc<br/>shape: (n_mfcc, t)"]
    Delta1["delta(mfcc, order=1)"]
    Delta2["delta(mfcc, order=2)"]
    
    Out1["MFCC-Δ<br/>shape: (n_mfcc, t)"]
    Out2["MFCC-Δ²<br/>shape: (n_mfcc, t)"]
    
    MFCC --> Delta1
    MFCC --> Delta2
    Delta1 --> Out1
    Delta2 --> Out2
```

Parameters:
- `width`: Number of frames for derivative estimation (must be odd ≥ 3)
- `order`: Derivative order (1 for velocity, 2 for acceleration)
- `axis`: Axis along which to compute deltas
- `mode`: Boundary padding mode (`'interp'`, `'nearest'`, `'mirror'`, `'constant'`, `'wrap'`)

**Sources:** [librosa/feature/utils.py:16-126]()

### Stack Memory

**`stack_memory(data, n_steps=2, delay=1)`**

Creates short-term history embeddings by vertically concatenating delayed copies of the input [librosa/feature/utils.py:128-270](). This is useful for incorporating temporal context:

```
data[:, i] -> [data[:, i], 
               data[:, i - delay], 
               data[:, i - 2*delay], 
               ...]
```

The output has shape `(..., n_steps * d, t)` where `d` is the feature dimension. Positive `delay` embeds from the past; negative `delay` embeds from the future.

**Sources:** [librosa/feature/utils.py:128-270]()

## Implementation Patterns

### Multi-Channel Support

All feature functions support multi-channel audio through NumPy broadcasting. Audio with shape `(..., n)` produces features with shape `(..., d, t)` where `d` is the feature dimension and `t` is the number of frames.

**Sources:** [librosa/feature/spectral.py:45-189]()

### Spectrogram Helper

The internal `_spectrogram()` function [librosa/core/spectrum.py]() provides a unified interface for computing spectrograms from either audio or pre-computed STFT. Most spectral features use this helper:

```python
S, n_fft = _spectrogram(
    y=y, S=S, n_fft=n_fft, hop_length=hop_length,
    win_length=win_length, window=window,
    center=center, pad_mode=pad_mode
)
```

**Sources:** [librosa/feature/spectral.py:157-166]()

### Normalization and Validation

Features typically include parameter validation and numerical stability checks:

- Real-valued input verification: [librosa/feature/spectral.py:168-175]()
- Non-negative energy checks: [librosa/feature/spectral.py:172-175]()
- Column-wise normalization via `util.normalize()`: [librosa/feature/spectral.py:186-189]()
- Small value thresholds via `util.tiny()` for numerical stability

**Sources:** [librosa/feature/spectral.py:168-189]()

### Frequency Axis Handling

Many spectral features accept an optional `freq` parameter that can be:
- `None`: Uses FFT bin center frequencies
- 1D array: Constant frequencies for all frames
- 2D array: Time-varying frequencies from `reassigned_spectrogram()`

This flexibility supports both standard STFT analysis and time-frequency reassignment.

**Sources:** [librosa/feature/spectral.py:177-189]()

### Caching

Feature utilities are decorated with `@cache(level=40)` to enable memoization of expensive computations when the cache is enabled globally [librosa/feature/utils.py:16](), [librosa/feature/utils.py:128]().

**Sources:** [librosa/feature/utils.py:16](), [librosa/feature/utils.py:128]()

---

# Page: Spectral Features

# Spectral Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [librosa/feature/spectral.py](librosa/feature/spectral.py)
- [librosa/feature/utils.py](librosa/feature/utils.py)
- [tests/test_features.py](tests/test_features.py)

</details>



Spectral features are measurements that capture frequency-domain characteristics of audio signals. This page documents the spectral feature extraction capabilities in librosa, providing information about available functions, their parameters, computation methods, and common use cases. For rhythm features such as tempo and onset information, see [Rhythm Features](#4.2).

## 1. Overview of Spectral Features

Spectral features are derived from the frequency-domain representation of audio signals, typically from the Short-Time Fourier Transform (STFT) magnitude spectrogram or other time-frequency representations. These features capture different aspects of the sound's timbral quality, harmonic content, and energy distribution.

```mermaid
flowchart TD
    Audio["Audio Signal"] --> |"STFT / CQT / VQT"| TFRepresentation["Time-Frequency Representation"]
    TFRepresentation --> |"Extract Statistics"| SpectralFeatures

    subgraph "SpectralFeatures"
        Centroid["spectral_centroid\nFrequency 'center of mass'"]
        Bandwidth["spectral_bandwidth\nFrequency spread"]
        Contrast["spectral_contrast\nPeak/valley energy ratio"]
        Rolloff["spectral_rolloff\nFrequency threshold"]
        Flatness["spectral_flatness\nTone vs. noise measure"]
        PolyFeats["poly_features\nSpectrum shape"]
        ZCR["zero_crossing_rate\nTime-domain feature"]
        RMS["rms\nEnergy measure"]
    end

    TFRepresentation --> |"Pitch Mapping"| ChromaFeatures

    subgraph "ChromaFeatures"
        ChromaSTFT["chroma_stft"]
        ChromaCQT["chroma_cqt"] 
        ChromaVQT["chroma_vqt"]
        ChromaCENS["chroma_cens"]
        Tonnetz["tonnetz"]
    end
```

Sources: [librosa/feature/spectral.py:25-41]()

## 2. Common Interface Pattern

All spectral feature functions follow a consistent interface pattern:

```mermaid
flowchart LR
    subgraph "Input Options"
        TimeDomain["Time Domain\ny, sr"]
        FreqDomain["Frequency Domain\nS"]
    end

    subgraph "Feature Function"
        SpectFn["spectral_xxx()"]
    end
    
    subgraph "Parameters"
        TransformParams["Transform Parameters\nn_fft, hop_length, window..."]
        FeatureParams["Feature-specific Parameters"]
    end
    
    TimeDomain --> SpectFn
    FreqDomain --> SpectFn
    TransformParams --> SpectFn
    FeatureParams --> SpectFn
    
    SpectFn --> Feature["Feature Matrix\nshape=(n_features, n_frames)"]
```

Most spectral feature functions accept either:
1. A time-domain signal `y` and sample rate `sr`
2. A pre-computed spectrogram `S`

If both are provided, the spectrogram `S` takes precedence. This design allows efficient computation when extracting multiple features from the same signal.

Sources: [librosa/feature/spectral.py:157-166](), [librosa/feature/spectral.py:306-315]()

## 3. Energy and Intensity Features

### 3.1 Root Mean Square (RMS) Energy

The RMS energy measures the overall energy or loudness of a signal for each frame.

```python
rms = librosa.feature.rms(y=y, sr=sr)
# or from spectrogram
rms = librosa.feature.rms(S=S)
```

The RMS can be computed either directly from the audio samples or from a spectrogram, providing similar but slightly different results due to windowing effects.

Sources: [librosa/feature/spectral.py:801-873]()

### 3.2 Zero Crossing Rate

The zero crossing rate (ZCR) counts how often the signal changes sign, indicating noisiness or percussiveness.

```python
zcr = librosa.feature.zero_crossing_rate(y)
```

Higher ZCR often occurs in percussive sounds, fricative consonants, or noisy signals.

Sources: [librosa/feature/spectral.py:1058-1128]()

## 4. Spectral Shape Features

These features describe the overall shape and distribution of energy in the spectrum.

### 4.1 Spectral Centroid

The spectral centroid indicates the "center of mass" of the spectrum, correlating with the perceived brightness of a sound.

```python
centroid = librosa.feature.spectral_centroid(y=y, sr=sr)
```

For each frame, the centroid is calculated as a weighted average of frequency bins, with magnitudes as weights.

Formula: `centroid[t] = sum_k S[k, t] * freq[k] / (sum_j S[j, t])`

Sources: [librosa/feature/spectral.py:45-189]()

### 4.2 Spectral Bandwidth

Spectral bandwidth measures the width of the spectrum around its centroid, related to the perceived timbre or "texture."

```python
bandwidth = librosa.feature.spectral_bandwidth(y=y, sr=sr)
```

Formula: `(sum_k S[k, t] * (freq[k, t] - centroid[t])**p)**(1/p)`

Sources: [librosa/feature/spectral.py:192-349]()

### 4.3 Spectral Rolloff

The spectral rolloff finds the frequency below which a certain percentage (default 85%) of the spectral energy is contained.

```python
rolloff = librosa.feature.spectral_rolloff(y=y, sr=sr)
```

By adjusting the `roll_percent` parameter close to 1 or 0, it can approximate maximum or minimum frequencies.

Sources: [librosa/feature/spectral.py:533-678]()

### 4.4 Spectral Flatness

Spectral flatness quantifies how noise-like a sound is versus tone-like. Values close to 1 indicate white noise, while values close to 0 suggest tonal sounds.

```python
flatness = librosa.feature.spectral_flatness(y=y, sr=sr)
```

It's calculated as the ratio of the geometric mean to the arithmetic mean of the spectrum.

Sources: [librosa/feature/spectral.py:681-798]()

### 4.5 Spectral Contrast

Spectral contrast examines the difference between peaks and valleys in the spectrum, which helps distinguish between harmonic (tonal) and percussive sounds.

```python
contrast = librosa.feature.spectral_contrast(y=y, sr=sr)
```

Each frame is divided into sub-bands, and contrast is measured by comparing energy in peak regions to valley regions.

Sources: [librosa/feature/spectral.py:352-530]()

### 4.6 Polynomial Features

Polynomial features fit polynomials to the spectrum to capture its overall shape.

```python
poly = librosa.feature.poly_features(y=y, sr=sr, order=1)
```

This is useful for dimensionality reduction and capturing the spectral envelope.

Sources: [librosa/feature/spectral.py:914-1055]()

## 5. Feature Computation Flow

```mermaid
flowchart TD
    Input["Input\ny or S"] --> SpecCheck["_spectrogram()\nValidate/compute spectrogram"]
    SpecCheck --> ValidCheck["Parameter validation"]
    ValidCheck --> FreqCalc["Compute frequency bins\nif needed"]
    FreqCalc --> FeatureCalc["Calculate specific feature"]
    FeatureCalc --> NormalizeOutput["Apply normalization\nif specified"]
    NormalizeOutput --> Output["Return feature matrix"]
```

Most spectral feature functions follow this general flow:
1. Get or compute the spectrogram using the internal `_spectrogram` function
2. Validate parameters and input types
3. Establish frequency bin information if needed
4. Compute the specific feature
5. Apply normalization if requested

Sources: [librosa/feature/spectral.py:157-166](), [librosa/feature/spectral.py:306-315]()

## 6. Chroma Features

Chroma features map spectral energy onto a set of pitch classes (typically the 12 semitones of the chromatic scale), collapsing across octaves.

### 6.1 Chroma Variants

```mermaid
flowchart LR
    Audio["Audio Signal"] --> |"Optional"| TF["Time-Frequency\nRepresentation"]
    
    subgraph "Chroma Extractors"
        direction TB
        STFT["chroma_stft()\nBased on STFT"]
        CQT["chroma_cqt()\nBased on CQT"]
        VQT["chroma_vqt()\nBased on VQT\nSupports non-equal temperament"]
        CENS["chroma_cens()\nChroma Energy Normalized"]
    end
    
    TF --> STFT
    TF --> CQT
    TF --> VQT
    CQT --> CENS
    
    subgraph "Relative Pitch Analysis"
        Tonnetz["tonnetz()\nTonal centroid features"]
    end
    
    STFT --> Tonnetz
    CQT --> Tonnetz
    VQT --> Tonnetz
    CENS --> Tonnetz
```

The library provides several chroma feature variants:

1. **Chroma STFT**: Based on Short-Time Fourier Transform
   ```python
   chroma_stft = librosa.feature.chroma_stft(y=y, sr=sr)
   ```

2. **Chroma CQT**: Based on Constant-Q Transform, better pitch resolution
   ```python
   chroma_cqt = librosa.feature.chroma_cqt(y=y, sr=sr)
   ```

3. **Chroma VQT**: Based on Variable-Q Transform, supports non-equal temperament
   ```python
   chroma_vqt = librosa.feature.chroma_vqt(y=y, sr=sr, intervals='ji5')
   ```

4. **Chroma CENS**: Robust to variations in dynamics, timbre, and articulation
   ```python
   chroma_cens = librosa.feature.chroma_cens(y=y, sr=sr)
   ```

5. **Tonnetz**: Projects chroma features onto a 6-dimensional tonal space
   ```python
   tonnetz = librosa.feature.tonnetz(chroma=chroma_cqt)
   ```

Sources: [librosa/feature/spectral.py:1132-1696]()

## 7. Usage Examples and Best Practices

### 7.1 Feature Extraction Pipeline

```python
# Load audio file
y, sr = librosa.load('audio_file.wav')

# Compute STFT magnitude spectrogram
S = np.abs(librosa.stft(y))

# Extract multiple features from the same spectrogram
centroid = librosa.feature.spectral_centroid(S=S, sr=sr)
bandwidth = librosa.feature.spectral_bandwidth(S=S, sr=sr, centroid=centroid)
contrast = librosa.feature.spectral_contrast(S=S, sr=sr)
flatness = librosa.feature.spectral_flatness(S=S)
```

### 7.2 Feature Visualization

```python
import matplotlib.pyplot as plt

# Plot spectrogram and spectral centroid
plt.figure(figsize=(12, 8))
D = librosa.amplitude_to_db(S, ref=np.max)
plt.subplot(2, 1, 1)
librosa.display.specshow(D, y_axis='log', x_axis='time')
plt.colorbar(format='%+2.0f dB')
plt.title('Spectrogram')

plt.subplot(2, 1, 2)
plt.semilogy(librosa.times_like(centroid), centroid[0])
plt.ylabel('Hz')
plt.title('Spectral Centroid')
plt.tight_layout()
```

### 7.3 Complementary Features

Different spectral features capture complementary aspects of audio. Consider using multiple features together:

- **Tonal vs. Noise Analysis**: Combine `spectral_flatness` with `spectral_contrast`
- **Timbre Description**: Use `spectral_centroid` with `spectral_bandwidth` and `mfcc`
- **Harmonic Analysis**: Combine various `chroma` features with `tonnetz`

## 8. Implementation Details

### 8.1 Feature Function Structure

Most spectral feature functions are implemented with keyword-only arguments for clarity:

```python
def spectral_feature(
    *,                       # Enforce keyword arguments
    y=None,                  # Audio time series
    sr=22050,                # Sample rate  
    S=None,                  # Optional pre-computed spectrogram
    n_fft=2048,              # FFT window size
    hop_length=512,          # Hop length for STFT
    # ... feature-specific parameters
):
    # Get or compute spectrogram
    S, n_fft = _spectrogram(...)
    
    # Validate input
    if not np.isrealobj(S):
        raise ParameterError(...)
    
    # Compute feature
    # ...
    
    # Return feature matrix
    return feature
```

Sources: [librosa/feature/spectral.py:45-53](), [librosa/feature/spectral.py:192-207]()

### 8.2 Delta Features

For temporal modeling, spectral features are often augmented with their first and second derivatives using the `delta` function:

```python
# Compute MFCCs
mfcc = librosa.feature.mfcc(y=y, sr=sr)

# Compute delta features (first derivative)
mfcc_delta = librosa.feature.delta(mfcc)

# Compute delta-delta features (second derivative)
mfcc_delta2 = librosa.feature.delta(mfcc, order=2)

# Stack features for use in machine learning models
features = np.vstack([mfcc, mfcc_delta, mfcc_delta2])
```

Sources: [librosa/feature/utils.py:17-125]()

## 9. Common Pitfalls and Solutions

1. **Input Validation Errors**: Most functions validate that their input spectrogram is real-valued and non-negative. Use magnitude spectrograms (`np.abs(S)`) not complex spectrograms.

2. **Spectrogram Shape Mismatch**: When supplying a pre-computed spectrogram, ensure its shape is compatible with the expected frequency bins.

3. **Memory Issues**: For long audio files, consider processing in chunks or extracting features at a lower temporal resolution by increasing the `hop_length`.

4. **Scale Discrepancy**: Features like `spectral_flatness` may have very different scales than others. Consider normalizing features before using them together.

## 10. Summary

Spectral features provide a powerful set of tools for audio analysis, capturing various aspects of timbre, tonality, and energy distribution. By combining different spectral features, you can build rich representations of audio signals for tasks such as music classification, audio fingerprinting, acoustic scene recognition, and more.

For related topics, see:
- [Rhythm Features](#4.2) for temporal analysis
- [Feature Inversion](#4.3) for reconstructing audio from features
- [Mel, Chroma, and Other Filterbanks](#3.1) for more details on frequency mapping

---

# Page: Chroma and Tonal Features

# Chroma and Tonal Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [librosa/core/constantq.py](librosa/core/constantq.py)
- [librosa/feature/spectral.py](librosa/feature/spectral.py)
- [librosa/feature/utils.py](librosa/feature/utils.py)
- [librosa/filters.py](librosa/filters.py)
- [tests/test_constantq.py](tests/test_constantq.py)
- [tests/test_features.py](tests/test_features.py)
- [tests/test_filters.py](tests/test_filters.py)

</details>



This page documents librosa's chroma and tonal feature extraction system, which represents audio signals in terms of the 12 pitch classes (C, C#, D, ..., B) independent of octave. These features are fundamental for harmonic analysis, chord recognition, and key detection in music information retrieval applications.

For spectral features like centroid and bandwidth, see [4.1](#4.1). For rhythm and tempo features, see [4.3](#4.3).

## Overview

Chroma features collapse the frequency spectrum onto a 12-dimensional representation corresponding to the 12 semitones of the Western musical scale. This octave-invariant representation is useful for tasks where harmonic content matters more than absolute pitch. Librosa provides multiple methods for extracting chroma features, each with different time-frequency tradeoffs, as well as the tonnetz representation for harmonic analysis.

**Key Concepts:**
- **Pitch Class**: One of the 12 semitones in the chromatic scale, independent of octave
- **Chroma Vector**: 12-dimensional vector representing energy distribution across pitch classes
- **Base C vs Base A**: Whether the first chroma bin corresponds to C (default) or A

Sources: [librosa/feature/spectral.py:1-41](), [librosa/filters.py:266-407]()

## Chroma Extraction Methods

### Method Comparison

Librosa provides four primary chroma extraction methods:

| Method | Function | Input Transform | Time Resolution | Frequency Resolution | Use Case |
|--------|----------|----------------|-----------------|---------------------|----------|
| STFT-based | `chroma_stft` | Short-Time Fourier Transform | High | Linear | General-purpose, fast |
| CQT-based | `chroma_cqt` | Constant-Q Transform | Medium | Logarithmic | Musical analysis, pitch precision |
| VQT-based | `chroma_vqt` | Variable-Q Transform | Medium | ERB-scaled | Perceptually-motivated |
| CENS | `chroma_cens` | CQT + smoothing | Low | Logarithmic | Robust to timbre, tempo |

Sources: [librosa/feature/spectral.py:880-1670]()

### Chroma Extraction Pipeline

```mermaid
graph TD
    Audio["Audio Signal<br/>(time domain)"]
    
    subgraph "Transform Stage"
        STFT["STFT<br/>librosa.stft()"]
        CQT["CQT<br/>librosa.cqt()"]
        VQT["VQT<br/>librosa.vqt()"]
    end
    
    subgraph "Filter Banks"
        ChromaFB["Chroma Filter Bank<br/>filters.chroma()"]
        CQ2Chroma["CQ-to-Chroma Matrix<br/>filters.cq_to_chroma()"]
    end
    
    subgraph "Chroma Features"
        ChromaSTFT["chroma_stft<br/>[n_chroma=12, t]"]
        ChromaCQT["chroma_cqt<br/>[n_chroma=12, t]"]
        ChromaVQT["chroma_vqt<br/>[n_chroma=12, t]"]
        ChromaCENS["chroma_cens<br/>[n_chroma=12, t]"]
    end
    
    subgraph "Post-Processing"
        Norm["Normalization<br/>util.normalize()"]
        Quantize["Quantization<br/>CENS only"]
        Smooth["Smoothing<br/>win_len_smooth"]
    end
    
    Audio --> STFT
    Audio --> CQT
    Audio --> VQT
    
    STFT --> ChromaFB
    ChromaFB --> ChromaSTFT
    
    CQT --> CQ2Chroma
    CQ2Chroma --> ChromaCQT
    
    VQT --> CQ2Chroma
    CQ2Chroma --> ChromaVQT
    
    CQT --> ChromaCENS
    ChromaCENS --> Norm
    Norm --> Quantize
    Quantize --> Smooth
```

Sources: [librosa/feature/spectral.py:880-1670](), [librosa/filters.py:266-407](), [librosa/filters.py:994-1119]()

## STFT-Based Chroma (`chroma_stft`)

The STFT-based method applies a chroma filter bank directly to the magnitude spectrogram from a Short-Time Fourier Transform.

**Implementation**: [librosa/feature/spectral.py:880-1035]()

**Key Parameters:**
- `n_chroma` (default=12): Number of chroma bins (typically 12 for Western music)
- `tuning` (default=0.0): Tuning deviation from A440 in fractions of a chroma bin
- `norm` (default=np.inf): Column normalization method
- `threshold` (default=0.0): Pre-normalization energy threshold

**Workflow:**

```mermaid
graph LR
    Y["Audio y<br/>[n_samples]"]
    S["STFT S<br/>[n_fft/2+1, t]"]
    Mag["Magnitude<br/>|S|"]
    Tuning["Estimate Tuning<br/>estimate_tuning()"]
    FB["Chroma Filter<br/>filters.chroma()"]
    Dot["Matrix Multiply<br/>fb.dot(S)"]
    Thresh["Threshold<br/>< threshold → 0"]
    Norm["Normalize<br/>util.normalize()"]
    Chroma["Chroma<br/>[n_chroma, t]"]
    
    Y --> S
    S --> Mag
    Y --> Tuning
    Tuning --> FB
    FB --> Dot
    Mag --> Dot
    Dot --> Thresh
    Thresh --> Norm
    Norm --> Chroma
```

**Example Usage:**
```python
# Basic STFT-based chroma
chroma = librosa.feature.chroma_stft(y=y, sr=sr)

# With custom parameters
chroma = librosa.feature.chroma_stft(
    y=y, sr=sr,
    n_chroma=12,
    tuning=0.0,
    norm=2,  # L2 normalization
    threshold=0.0
)
```

Sources: [librosa/feature/spectral.py:880-1035](), [tests/test_features.py:206-219]()

## CQT-Based Chroma (`chroma_cqt`)

The Constant-Q Transform provides logarithmically-spaced frequency bins that align naturally with musical pitch. This method uses CQT for improved frequency resolution in the musical range.

**Implementation**: [librosa/feature/spectral.py:1038-1200]()

**Key Parameters:**
- `fmin` (default=C1): Minimum frequency for CQT
- `bins_per_octave` (default=12): Number of bins per octave in CQT
- `n_octaves` (default=7): Number of octaves to analyze
- `threshold` (default=0.0): Pre-normalization energy threshold

**Difference from STFT Method:**
- Uses logarithmic frequency spacing (constant-Q) instead of linear
- Better frequency resolution in low frequencies
- Natural alignment with musical pitch
- Requires computation of CQT (more expensive than STFT)

**Workflow:**

```mermaid
graph LR
    Y["Audio y"]
    CQT["CQT<br/>cqt()"]
    CQabs["Magnitude<br/>|CQT|"]
    C2C["CQ-to-Chroma<br/>cq_to_chroma()"]
    Dot["Matrix Multiply"]
    Norm["Normalize"]
    Chroma["Chroma<br/>[n_chroma, t]"]
    
    Y --> CQT
    CQT --> CQabs
    CQabs --> Dot
    C2C --> Dot
    Dot --> Norm
    Norm --> Chroma
```

Sources: [librosa/feature/spectral.py:1038-1200](), [librosa/core/constantq.py:27-189]()

## VQT-Based Chroma (`chroma_vqt`)

The Variable-Q Transform extends CQT with bandwidth adjustments based on the equivalent rectangular bandwidth (ERB) model from psychoacoustics.

**Implementation**: [librosa/feature/spectral.py:1368-1518]()

**Key Parameters:**
- `intervals` (default='equal'): Interval specification for VQT
- `gamma` (default=None): Bandwidth offset for variable-Q
- Same chroma-specific parameters as `chroma_cqt`

**When to Use VQT:**
- Perceptually-motivated frequency resolution
- Analysis of sounds where ERB spacing is important
- Research applications requiring variable-Q analysis

Sources: [librosa/feature/spectral.py:1368-1518](), [librosa/core/constantq.py:759-1160]()

## CENS Features (`chroma_cens`)

CENS (Chroma Energy Normalized Statistics) is a robust variant of chroma features designed to be invariant to timbre and dynamics through quantization and temporal smoothing.

**Implementation**: [librosa/feature/spectral.py:1203-1365]()

**Processing Pipeline:**

```mermaid
graph TD
    Input["CQT Input<br/>C or y"]
    CQT["Compute CQT<br/>if y provided"]
    Norm1["L1 Normalize<br/>per frame"]
    Quant["Quantize<br/>to {0, 1, 2, 3, 4}"]
    Norm2["L2 Normalize<br/>per frame"]
    Smooth["Smooth<br/>win_len_smooth"]
    Downsample["Downsample<br/>optional"]
    CENS["CENS Features<br/>[n_chroma, t]"]
    
    Input --> CQT
    CQT --> Norm1
    Norm1 --> Quant
    Quant --> Norm2
    Norm2 --> Smooth
    Smooth --> Downsample
    Downsample --> CENS
```

**Key Parameters:**
- `win_len_smooth` (default=41): Smoothing window length (must be odd)
- `norm` (default=2): Normalization order for smoothing
- `fmin` / `bins_per_octave` / `n_octaves`: CQT parameters

**Quantization Levels:**

The quantization step maps normalized energy values to discrete levels:
- Level 0: Energy ≤ 0.05
- Level 1: 0.05 < Energy ≤ 0.1
- Level 2: 0.1 < Energy ≤ 0.2
- Level 3: 0.2 < Energy ≤ 0.4
- Level 4: Energy > 0.4

This quantization provides robustness to dynamics and timbre variations.

Sources: [librosa/feature/spectral.py:1203-1365](), [tests/test_features.py:730-773]()

## Filter Bank Construction

### Chroma Filter for STFT

The chroma filter bank maps FFT bins to pitch classes using Gaussian-weighted windows.

**Implementation**: [librosa/filters.py:266-407]()

**Construction Process:**

```mermaid
graph TD
    Params["Parameters<br/>sr, n_fft, n_chroma<br/>tuning, ctroct, octwidth"]
    FFTFreq["FFT Frequencies<br/>0 to sr/2"]
    OctConv["Convert to Octaves<br/>hz_to_octs()"]
    ChromaBins["Chroma Bins<br/>[0, n_chroma)"]
    Gaussian["Gaussian Windows<br/>around each bin"]
    Octweight["Octave Weighting<br/>exp(-0.5*((f-ctroct)/octwidth)²)"]
    Normalize["Column Normalize<br/>util.normalize()"]
    Roll["Roll to Base C<br/>if base_c=True"]
    Filter["Chroma Filter<br/>[n_chroma, n_fft/2+1]"]
    
    Params --> FFTFreq
    FFTFreq --> OctConv
    OctConv --> Gaussian
    ChromaBins --> Gaussian
    Gaussian --> Octweight
    Octweight --> Normalize
    Normalize --> Roll
    Roll --> Filter
```

**Key Parameters:**
- `ctroct` (default=5.0): Center octave for Gaussian weighting
- `octwidth` (default=2): Width of Gaussian weighting in octaves (None for flat weighting)
- `base_c` (default=True): Whether first bin represents C (True) or A (False)
- `tuning` (default=0.0): Tuning offset in fractions of a chroma bin

Sources: [librosa/filters.py:266-407]()

### CQ-to-Chroma Transformation

This matrix converts Constant-Q bins to chroma bins by summing bins across octaves.

**Implementation**: [librosa/filters.py:994-1119]()

**Construction:**

```mermaid
graph LR
    CQBins["CQ Input<br/>[n_bins, t]<br/>bins_per_octave per octave"]
    Identity["Identity Matrix<br/>[n_chroma, n_chroma]"]
    Repeat["Repeat<br/>bins_per_octave/n_chroma times"]
    Roll["Roll by -merge//2"]
    Tile["Tile Octaves<br/>n_octaves times"]
    Trim["Trim to n_bins"]
    BaseRoll["Roll to Base C/A"]
    Convolve["Optional Smoothing<br/>if window provided"]
    Matrix["CQ-to-Chroma<br/>[n_chroma, n_bins]"]
    
    CQBins -.-> Matrix
    Identity --> Repeat
    Repeat --> Roll
    Roll --> Tile
    Tile --> Trim
    Trim --> BaseRoll
    BaseRoll --> Convolve
    Convolve --> Matrix
```

**Usage Pattern:**
```python
# Create transformation matrix
cq_to_chr = librosa.filters.cq_to_chroma(
    n_input=84,  # CQT bins
    bins_per_octave=12,
    n_chroma=12,
    base_c=True
)

# Apply to CQT
chroma = cq_to_chr.dot(cqt_magnitude)
```

Sources: [librosa/filters.py:994-1119](), [tests/test_filters.py:411-468]()

## Tonnetz (Tonal Centroid Features)

The tonnetz representation computes coordinates in a 6-dimensional tonal space based on the harmonic relationships between pitch classes.

**Implementation**: [librosa/feature/spectral.py:1521-1670]()

**Tonal Space Dimensions:**

The six dimensions represent projections onto different harmonic relationships:

1. **Fifth (P5)**: Projection along the circle of fifths
2. **Minor third (m3)**: Projection along minor thirds  
3. **Major third (M3)**: Projection along major thirds

Each dimension has two coordinates (sine and cosine), resulting in 6 total dimensions.

**Mathematical Basis:**

```mermaid
graph TD
    Chroma["Chroma Features<br/>[12, t]"]
    
    subgraph "Harmonic Transformations"
        TF["Transformation Matrix<br/>[6, 12]"]
        Fifth["Perfect Fifth<br/>7 semitones"]
        MinThird["Minor Third<br/>3 semitones"]
        MajThird["Major Third<br/>4 semitones"]
    end
    
    Dot["Matrix Multiply<br/>TF.dot(chroma)"]
    Tonnetz["Tonnetz<br/>[6, t]"]
    
    Chroma --> Dot
    TF --> Dot
    Fifth -.-> TF
    MinThird -.-> TF
    MajThird -.-> TF
    Dot --> Tonnetz
```

**Transformation Matrix:**

The transformation matrix `TF` has shape `[6, 12]` where each row corresponds to:
- Rows 0-1: cos/sin projections for fifth (0°, ±7 semitones)
- Rows 2-3: cos/sin projections for minor third (0°, ±3 semitones)  
- Rows 4-5: cos/sin projections for major third (0°, ±4 semitones)

**Input Flexibility:**

```python
# From audio directly
tonnetz = librosa.feature.tonnetz(y=y, sr=sr)

# From pre-computed chroma
chroma = librosa.feature.chroma_cqt(y=y, sr=sr)
tonnetz = librosa.feature.tonnetz(chroma=chroma)
```

**Use Cases:**
- Chord recognition
- Key detection
- Harmonic similarity measurement
- Music structure analysis

Sources: [librosa/feature/spectral.py:1521-1670](), [tests/test_features.py:467-497]()

## Implementation Architecture

### Feature Extraction Function Organization

```mermaid
graph TD
    subgraph "Feature API (librosa.feature)"
        CSTFT["chroma_stft()<br/>spectral.py:880-1035"]
        CCQT["chroma_cqt()<br/>spectral.py:1038-1200"]
        CVQT["chroma_vqt()<br/>spectral.py:1368-1518"]
        CCENS["chroma_cens()<br/>spectral.py:1203-1365"]
        TNET["tonnetz()<br/>spectral.py:1521-1670"]
    end
    
    subgraph "Core Transforms (librosa.core)"
        STFT["stft()<br/>spectrum.py"]
        CQT["cqt()<br/>constantq.py:27-189"]
        VQT["vqt()<br/>constantq.py:759-1160"]
        Tuning["estimate_tuning()<br/>pitch.py"]
    end
    
    subgraph "Filter Banks (librosa.filters)"
        ChromaFB["chroma()<br/>filters.py:266-407"]
        CQ2C["cq_to_chroma()<br/>filters.py:994-1119"]
    end
    
    subgraph "Utilities (librosa.util)"
        Norm["normalize()<br/>utils.py"]
        ExpandTo["expand_to()<br/>utils.py"]
    end
    
    CSTFT --> STFT
    CSTFT --> Tuning
    CSTFT --> ChromaFB
    CSTFT --> Norm
    
    CCQT --> CQT
    CCQT --> CQ2C
    CCQT --> Norm
    
    CVQT --> VQT
    CVQT --> CQ2C
    CVQT --> Norm
    
    CCENS --> CQT
    CCENS --> CQ2C
    CCENS --> Norm
    
    TNET --> CCQT
    TNET --> Norm
```

Sources: [librosa/feature/spectral.py:1-41](), [librosa/filters.py:1-80]()

### Common Processing Patterns

All chroma extraction methods follow similar patterns:

1. **Input handling**: Accept either audio `y` or pre-computed spectrogram `S`/`C`
2. **Transform computation**: Apply STFT/CQT/VQT if needed
3. **Filter bank application**: Map spectral bins to chroma bins
4. **Normalization**: Apply threshold and normalize columns
5. **Output**: Return `[n_chroma, t]` array

**Shared Parameters Across Methods:**

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `y` | np.ndarray | None | Audio time series |
| `sr` | float | 22050 | Sampling rate |
| `n_chroma` | int | 12 | Number of chroma bins |
| `tuning` | float | 0.0 | Tuning offset (fractions of bin) |
| `norm` | float | np.inf | Normalization order |
| `threshold` | float | 0.0 | Energy threshold before normalization |

Sources: [librosa/feature/spectral.py:880-1670]()

## Parameter Effects and Trade-offs

### Tuning Parameter

The `tuning` parameter adjusts frequency alignment by shifting the center frequencies of chroma bins:

- **Auto-estimation** (`tuning=None`): Calls `estimate_tuning()` to detect pitch deviation
- **Manual setting** (`tuning=±0.5`): Fractions of a chroma bin (0.5 = quarter-tone shift)
- **Effect**: Mistuned audio can cause energy to leak between adjacent chroma bins

```python
# Auto-detect tuning
chroma = librosa.feature.chroma_cqt(y=y, sr=sr, tuning=None)

# Manually specify tuning (e.g., +0.1 semitone)
chroma = librosa.feature.chroma_cqt(y=y, sr=sr, tuning=0.1)
```

### Normalization Strategies

Different normalization orders affect the chroma representation:

| `norm` | Effect | Use Case |
|--------|--------|----------|
| `None` | No normalization | Preserve absolute energy |
| `1` | L1 norm (sum to 1) | Probability-like distribution |
| `2` | L2 norm (unit vector) | Euclidean distance comparison |
| `np.inf` | Max norm (peak = 1) | Emphasize dominant pitch class |

### Resolution Trade-offs

**STFT-based Chroma:**
- ✓ Fast computation
- ✓ High time resolution
- ✗ Linear frequency spacing (poor low-freq resolution)

**CQT-based Chroma:**
- ✓ Logarithmic frequency spacing (musical)
- ✓ Better low-frequency resolution
- ✗ Slower computation
- ✗ Moderate time resolution

**CENS:**
- ✓ Robust to timbre/dynamics
- ✓ Good for matching/retrieval
- ✗ Lower time resolution
- ✗ Loss of fine temporal detail

Sources: [librosa/feature/spectral.py:880-1670](), [librosa/core/pitch.py:1-700]()

## Testing and Validation

The test suite validates chroma features against multiple criteria:

**Synthetic Tests** [tests/test_features.py:206-219]():
- Pure tone signals at known frequencies (261.63 Hz, 440 Hz)
- Verify maximum energy appears in correct chroma bin
- Test with different `n_chroma` values (12, 24, 120)

**CENS Validation** [tests/test_features.py:730-773]():
- Comparison with Chroma Toolbox reference implementation
- Multiple parameter combinations tested
- Validates quantization and smoothing behavior

**Filter Bank Tests** [tests/test_filters.py:169-219]():
- Chroma filter construction with various octave widths
- Base C vs Base A alignment
- Tuning parameter effects

**CQ-to-Chroma Tests** [tests/test_filters.py:411-468]():
- Octave wrapping correctness
- Different frequency ranges (`fmin` values)
- Base pitch alignment

Sources: [tests/test_features.py:1-900](), [tests/test_filters.py:169-575]()

---

# Page: Rhythm and Tempo Features

# Rhythm and Tempo Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [librosa/core/__init__.py](librosa/core/__init__.py)
- [librosa/feature/__init__.py](librosa/feature/__init__.py)
- [librosa/feature/rhythm.py](librosa/feature/rhythm.py)
- [librosa/feature/spectral.py](librosa/feature/spectral.py)
- [librosa/feature/utils.py](librosa/feature/utils.py)
- [tests/test_features.py](tests/test_features.py)

</details>



## Purpose and Scope

This document covers the rhythm and tempo feature extraction functions in `librosa.feature.rhythm`, which provide mid-level representations of tempo and rhythmic periodicity in audio signals. These features extract information about the temporal organization and repetitive patterns in music, enabling applications in tempo estimation, rhythm pattern analysis, and music information retrieval.

The module provides four primary feature extraction functions:
- `tempogram` - local autocorrelation-based tempo representation
- `fourier_tempogram` - Fourier-based tempo representation  
- `tempo` - global tempo estimation in beats per minute (BPM)
- `tempogram_ratio` - spectral rhythm patterns at metrical subdivisions

For higher-level algorithms that use these features for beat tracking and onset detection, see page 5 (Onset and Beat Analysis).

Sources: [librosa/feature/rhythm.py:1-20](), [librosa/feature/__init__.py:29-37]()

## Overview of Rhythm and Tempo Features

The `librosa.feature.rhythm` module extracts tempo-based features from audio signals or pre-computed onset strength envelopes. These features capture periodic structure at multiple time scales, bridging low-level spectral representations and high-level rhythmic analysis.

```mermaid
graph TD
    A["Audio Signal (y, sr)"] --> B["onset.onset_strength()"]
    B --> C["Onset Strength Envelope"]
    C --> D["feature.tempogram()"]
    C --> E["feature.fourier_tempogram()"]
    C --> F["feature.tempo()"]
    D --> G["Autocorrelation Tempogram"]
    E --> H["Fourier Tempogram"]
    F --> I["Tempo Estimate (BPM)"]
    G --> J["feature.tempogram_ratio()"]
    I --> J
    J --> K["Tempogram Ratio Features"]
    
    style C fill:#f9f9f9
    style G fill:#f9f9f9
    style H fill:#f9f9f9
    style I fill:#f9f9f9
    style K fill:#f9f9f9
```

Title: Rhythm Feature Extraction Pipeline

The onset strength envelope serves as the primary input to all rhythm feature functions. It can be computed from audio using `librosa.onset.onset_strength` or provided directly if pre-computed.

Sources: [librosa/feature/rhythm.py:23-34](), [librosa/feature/rhythm.py:179-188](), [librosa/feature/rhythm.py:280-294]()

## Tempogram

The `tempogram` function computes a local autocorrelation-based representation of tempo by analyzing the onset strength envelope in overlapping windows. This approach captures local periodicities that correspond to different tempi over time.

```mermaid
graph TD
    A["onset_envelope\n(from audio or pre-computed)"] --> B["Pad with center=True\n(optional)"]
    B --> C["util.frame()\nCarve into windows"]
    C --> D["Apply window function\n(hann, etc.)"]
    D --> E["autocorrelate()\nCompute autocorrelation"]
    E --> F["util.normalize()\nNormalize by norm parameter"]
    F --> G["Tempogram\n[win_length, n_frames]"]
    
    style G fill:#f9f9f9
```

Title: Tempogram Computation Flow

### Key Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `y` | np.ndarray | None | Audio time series (optional if onset_envelope provided) |
| `sr` | float | 22050 | Sampling rate |
| `onset_envelope` | np.ndarray | None | Pre-computed onset strength envelope |
| `hop_length` | int | 512 | Samples between successive onset measurements |
| `win_length` | int | 384 | Window length for autocorrelation (in frames) |
| `center` | bool | True | Center the autocorrelation windows |
| `window` | str/function | 'hann' | Window specification (passed to `filters.get_window`) |
| `norm` | float/None | np.inf | Normalization mode (None disables) |

### Implementation Details

The tempogram computes local autocorrelation at each frame:

1. **Windowing**: The onset envelope is carved into overlapping frames of length `win_length` using `util.frame`. If `center=True`, the onset envelope is padded to center windows at frame boundaries [librosa/feature/rhythm.py:154-168]().

2. **Autocorrelation**: Each windowed frame is multiplied by the window function and autocorrelated using `autocorrelate` from `librosa.core.audio` [librosa/feature/rhythm.py:164-176]().

3. **Normalization**: The autocorrelation is normalized according to the `norm` parameter using `util.normalize` [librosa/feature/rhythm.py:174-176]().

The resulting tempogram has shape `[win_length, n_frames]` where each column represents the autocorrelation at a specific time, and rows correspond to different lag values (tempo frequencies).

### Multi-channel Support

The function supports multi-dimensional onset envelopes. If the input has shape `[m, n]`, tempograms are computed independently for each of the `m` bands, producing output shape `[m, win_length, n]` [librosa/feature/rhythm.py:49-55]().

Sources: [librosa/feature/rhythm.py:23-176](), [tests/test_features.py:515-573]()

## Fourier Tempogram

The `fourier_tempogram` function computes the Short-Time Fourier Transform (STFT) of the onset strength envelope, providing a complex-valued frequency-domain representation of tempo. Unlike the autocorrelation-based tempogram, this representation preserves phase information and can be inverted back to the time domain.

```mermaid
graph TD
    A["onset_envelope"] --> B["stft()\nn_fft=win_length, hop_length=1"]
    B --> C["Fourier Tempogram\n[win_length//2 + 1, n_frames]"]
    C --> D["Can be inverted via istft()"]
    
    style C fill:#f9f9f9
```

Title: Fourier Tempogram Computation

### Key Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `y` | np.ndarray | None | Audio time series (optional) |
| `sr` | float | 22050 | Sampling rate |
| `onset_envelope` | np.ndarray | None | Pre-computed onset strength envelope |
| `hop_length` | int | 512 | Samples between onset measurements |
| `win_length` | int | 384 | STFT window length (in frames) |
| `center` | bool | True | Center the STFT windows |
| `window` | str/function | 'hann' | Window specification |

### Implementation

The implementation is straightforward: it applies `core.spectrum.stft` to the onset envelope with `n_fft=win_length` and `hop_length=1` [librosa/feature/rhythm.py:275-277](). This produces a complex-valued spectrogram where frequency bins correspond to different tempo frequencies.

The output has shape `[win_length // 2 + 1, n_frames]` and is complex-valued, preserving both magnitude and phase information. This allows the Fourier tempogram to be inverted back to the time domain using `istft` [librosa/feature/rhythm.py:275-277]().

### Relationship to Autocorrelation Tempogram

The Fourier tempogram and autocorrelation tempogram are related by the Fourier transform. The magnitude of the Fourier tempogram squared is equivalent to the Fourier transform of the autocorrelation tempogram (by the Wiener-Khinchin theorem).

Sources: [librosa/feature/rhythm.py:179-277](), [tests/test_features.py:664-728]()

## Tempo Estimation

The `tempo` function estimates the tempo (beats per minute) from an onset strength envelope or pre-computed tempogram. It can estimate either a single global tempo or time-varying local tempo.

```mermaid
graph TD
    A["Input: y, onset_envelope, or tg"] --> B["Compute tempogram if needed\ntempogram()"]
    B --> C["tempo_frequencies()\nConvert lags to BPM"]
    C --> D["Apply prior distribution\n(log-normal or custom)"]
    D --> E["Filter by max_tempo\n(optional)"]
    E --> F["argmax(log1p(tg) + logprior)"]
    F --> G["Extract BPM value"]
    G --> H["Aggregate if requested\n(mean, median, etc.)"]
    H --> I["Tempo Estimate (BPM)"]
    
    style I fill:#f9f9f9
```

Title: Tempo Estimation Process

### Key Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `y` | np.ndarray | None | Audio time series |
| `sr` | float | 22050 | Sampling rate |
| `onset_envelope` | np.ndarray | None | Pre-computed onset strength envelope |
| `tg` | np.ndarray | None | Pre-computed tempogram |
| `hop_length` | int | 512 | Samples between frames |
| `start_bpm` | float | 120 | Initial BPM guess (for default prior) |
| `std_bpm` | float | 1.0 | Standard deviation of tempo distribution |
| `ac_size` | float | 8.0 | Autocorrelation window size (seconds) |
| `max_tempo` | float | 320.0 | Maximum tempo threshold |
| `aggregate` | callable | np.mean | Aggregation function (None for per-frame) |
| `prior` | scipy.stats distribution | None | Custom prior over tempo |

### Prior Distribution

The function applies a prior distribution over tempo to weight the tempogram peaks. By default, it uses a pseudo-log-normal prior centered at `start_bpm` with standard deviation `std_bpm` [librosa/feature/rhythm.py:436-439]():

```python
logprior = -0.5 * ((np.log2(bpms) - np.log2(start_bpm)) / std_bpm) ** 2
```

Alternatively, a custom prior can be provided as a `scipy.stats` continuous distribution. The prior's `logpdf` method is evaluated at each tempo frequency [librosa/feature/rhythm.py:436-439]().

### Global vs. Local Tempo

- **Global tempo** (default): The tempogram is aggregated across time using the `aggregate` function (default `np.mean`), producing a single tempo estimate [librosa/feature/rhythm.py:427-428]().

- **Local tempo**: Setting `aggregate=None` estimates tempo independently at each frame, producing a time-varying tempo curve [librosa/feature/rhythm.py:427-428]().

### Implementation Notes

1. The function first computes or accepts a tempogram with `win_length` determined by `ac_size` parameter [librosa/feature/rhythm.py:413-424]().

2. Tempo frequencies are computed using `core.convert.tempo_frequencies` to map autocorrelation lags to BPM values [librosa/feature/rhythm.py:433]().

3. The prior is applied in log-space for numerical stability, using `log1p(1e6 * tg)` to handle small values [librosa/feature/rhythm.py:450]().

4. An optional `max_tempo` threshold filters out high tempo estimates by setting their log-prior to `-np.inf` [librosa/feature/rhythm.py:442-444]().

This function caches at level 30 to avoid redundant computation [librosa/feature/rhythm.py:280]().

Sources: [librosa/feature/rhythm.py:280-453](), [tests/test_features.py:546-609]()

## Tempogram Ratio

The `tempogram_ratio` function computes spectral rhythm patterns by measuring energy at metrically important multiples of the estimated tempo. This feature summarizes rhythmic content at common metrical subdivisions (eighth notes, triplets, dotted notes, etc.).

```mermaid
graph TD
    A["Input: y or tg"] --> B["Compute tempogram if needed\ntempogram()"]
    B --> C["tempo_frequencies()\nMap to BPM"]
    C --> D["Estimate tempo per-frame\ntempo(aggregate=None)"]
    D --> E["Define metric factors\n[4, 8/3, 3, 2, ..., 1/4]"]
    E --> F["f0_harmonics()\nInterpolate at factor*BPM"]
    F --> G["Tempogram Ratio\n[n_factors, n_frames]"]
    G --> H["Aggregate if requested\n(optional)"]
    
    style G fill:#f9f9f9
```

Title: Tempogram Ratio Computation

### Metric Factors

By default, the function uses 13 multiplicative factors from Prockup et al. (2015) that correspond to common metrical subdivisions [librosa/feature/rhythm.py:642-646]():

| Index | Factor | Subdivision | Description |
|-------|--------|-------------|-------------|
| 0 | 4 | 16th | Sixteenth note |
| 1 | 8/3 | dotted 16th | Dotted sixteenth |
| 2 | 3 | 8th triplet | Eighth triplet |
| 3 | 2 | 8th | Eighth note |
| 4 | 4/3 | dotted 8th | Dotted eighth |
| 5 | 3/2 | quarter triplet | Quarter triplet |
| 6 | 1 | quarter | Quarter note (fundamental) |
| 7 | 2/3 | dotted quarter | Dotted quarter |
| 8 | 3/4 | half triplet | Half triplet |
| 9 | 1/2 | half | Half note |
| 10 | 1/3 | dotted half | Dotted half note |
| 11 | 3/8 | whole triplet | Whole triplet |
| 12 | 1/4 | whole | Whole note |

### Key Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `y` | np.ndarray | None | Audio time series |
| `sr` | float | 22050 | Sampling rate |
| `onset_envelope` | np.ndarray | None | Pre-computed onset strength envelope |
| `tg` | np.ndarray | None | Pre-computed tempogram |
| `bpm` | np.ndarray | None | Pre-computed per-frame tempo estimate |
| `hop_length` | int | 512 | Samples between frames |
| `win_length` | int | 384 | Tempogram window length |
| `start_bpm` | float | 120 | Initial BPM guess |
| `max_tempo` | float | 320.0 | Maximum tempo |
| `freqs` | np.ndarray | None | Tempo frequencies (BPM) |
| `factors` | np.ndarray | None | Custom metric factors |
| `aggregate` | callable | None | Aggregation function |
| `kind` | str | 'linear' | Interpolation mode |
| `fill_value` | float | 0 | Extrapolation fill value |

### Implementation

The function uses the following process:

1. **Compute tempogram**: If not provided, compute using `tempogram()` [librosa/feature/rhythm.py:614-624]().

2. **Estimate tempo**: Compute per-frame tempo using `tempo(aggregate=None)` [librosa/feature/rhythm.py:630-640]().

3. **Extract harmonics**: Use `core.harmonic.f0_harmonics` to interpolate tempogram values at `factor * bpm` for each factor [librosa/feature/rhythm.py:648-650]().

4. **Aggregate**: Optionally aggregate across time using the provided function [librosa/feature/rhythm.py:652-653]().

The resulting feature vector has one dimension per metric factor and captures the distribution of energy across metrical subdivisions. This is useful for rhythm pattern recognition and music similarity tasks.

This function caches at level 40 [librosa/feature/rhythm.py:456]().

Sources: [librosa/feature/rhythm.py:456-655](), [tests/test_features.py:597-647]()

## Integration with Other Modules

The rhythm and tempo features integrate with several other librosa modules:

```mermaid
graph LR
    A["onset.onset_strength()"] --> B["feature.tempogram()"]
    A --> C["feature.fourier_tempogram()"]
    A --> D["feature.tempo()"]
    B --> D
    B --> E["feature.tempogram_ratio()"]
    D --> E
    C --> F["beat.plp()"]
    A --> G["beat.beat_track()"]
    D --> G
    
    subgraph "librosa.feature.rhythm"
        B
        C
        D
        E
    end
    
    subgraph "librosa.onset"
        A
    end
    
    subgraph "librosa.beat"
        F
        G
    end
```

Title: Integration Between Modules

### Dependencies

The rhythm feature functions depend on:

- **librosa.onset.onset_strength**: Computes the onset strength envelope from audio [librosa/feature/rhythm.py:140](), [librosa/feature/rhythm.py:263]()
- **librosa.core.audio.autocorrelate**: Used by `tempogram` for local autocorrelation [librosa/feature/rhythm.py:11]()
- **librosa.core.spectrum.stft**: Used by `fourier_tempogram` [librosa/feature/rhythm.py:12]()
- **librosa.core.convert.tempo_frequencies**: Converts lag indices to BPM [librosa/feature/rhythm.py:13]()
- **librosa.core.harmonic.f0_harmonics**: Used by `tempogram_ratio` to extract harmonic values [librosa/feature/rhythm.py:14]()
- **librosa.filters.get_window**: Provides window functions [librosa/feature/rhythm.py:16]()
- **librosa.util**: Various utility functions (frame, normalize, expand_to) [librosa/feature/rhythm.py:8]()

Sources: [librosa/feature/rhythm.py:1-21]()

## Example Usage Patterns

### Basic Tempo Estimation

```python
import librosa

# Load audio
y, sr = librosa.load('audio.wav')

# Compute onset strength
onset_env = librosa.onset.onset_strength(y=y, sr=sr)

# Estimate global tempo
tempo = librosa.feature.tempo(onset_envelope=onset_env, sr=sr)
```

### Time-Varying Tempo Analysis

```python
# Estimate tempo at each frame
tempo_dynamic = librosa.feature.tempo(
    onset_envelope=onset_env, 
    sr=sr,
    aggregate=None  # Don't aggregate across time
)
```

### Tempogram Computation

```python
# Compute autocorrelation tempogram
tg = librosa.feature.tempogram(
    onset_envelope=onset_env,
    sr=sr,
    hop_length=512,
    win_length=384
)

# Or Fourier tempogram
ftg = librosa.feature.fourier_tempogram(
    onset_envelope=onset_env,
    sr=sr,
    hop_length=512,
    win_length=384
)
```

### Tempogram Ratio Features

```python
# Compute rhythm pattern features
tgr = librosa.feature.tempogram_ratio(
    onset_envelope=onset_env,
    sr=sr,
    hop_length=512
)

# Aggregate across time for a global rhythm signature
tgr_global = librosa.feature.tempogram_ratio(
    onset_envelope=onset_env,
    sr=sr,
    aggregate=np.mean
)
```

Sources: [librosa/feature/rhythm.py:95-138](), [librosa/feature/rhythm.py:236-261](), [librosa/feature/rhythm.py:342-407](), [librosa/feature/rhythm.py:596-611]()

## Parameter Selection Guidelines

### Time Resolution vs. Tempo Resolution Trade-off

The choice of `win_length` creates a trade-off between temporal and tempo resolution:

- **Larger `win_length`**: Better tempo frequency resolution, but poorer time localization. Suitable for music with stable tempo.
- **Smaller `win_length`**: Better time localization for tempo changes, but coarser tempo resolution. Better for music with tempo variations.

The default `win_length=384` corresponds to approximately 8.9 seconds at `sr=22050` and `hop_length=512` [librosa/feature/rhythm.py:61]().

### Hop Length

The `hop_length` parameter (used in onset detection) determines the frame rate of the onset envelope:
- Smaller values provide finer temporal resolution but increase computation
- Larger values reduce computation but may miss rapid tempo changes
- Default 512 provides ~23ms resolution at 22050 Hz

### Window Functions

The `window` parameter controls spectral leakage in tempogram computation:
- `'hann'` (default): Good general-purpose window with smooth transitions
- `np.ones`: Rectangular window, sharp transitions but more spectral leakage

### Normalization

The `norm` parameter in `tempogram` controls how autocorrelation values are normalized:
- `np.inf` (default): Normalize to maximum value in each lag
- `1`: L1 normalization (sum to 1)
- `2`: L2 normalization (energy normalization)
- `None`: No normalization [librosa/feature/rhythm.py:71]()

### Multi-channel Input

All functions support multi-channel input via broadcasting. For `onset_envelope` with shape `[m, n]`, features are computed independently for each of the `m` channels [librosa/feature/rhythm.py:49-55]().

Sources: [librosa/feature/rhythm.py:24-73](), [librosa/feature/rhythm.py:142-145]()

## Summary

Rhythm features in librosa provide powerful tools for analyzing the temporal structure of music. From basic onset detection to sophisticated tempogram representations and pulse tracking, these features enable a wide range of rhythm-related tasks in music information retrieval.

The primary rhythm features include:
- Onset strength envelopes (via `librosa.onset.onset_strength`)
- Fourier tempograms (via `librosa.feature.fourier_tempogram`)
- Tempo estimation (via `librosa.feature.tempo`)
- Predominant Local Pulse (via `librosa.beat.plp`)

These features form the foundation for higher-level rhythm analysis tasks like beat tracking and structural segmentation.

Sources: [librosa/beat.py:1-28](), [librosa/beat.py:267-453]()

---

# Page: Feature Inversion

# Feature Inversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [librosa/core/convert.py](librosa/core/convert.py)
- [librosa/feature/inverse.py](librosa/feature/inverse.py)
- [librosa/util/_nnls.py](librosa/util/_nnls.py)
- [librosa/util/decorators.py](librosa/util/decorators.py)

</details>



Feature inversion in librosa provides mechanisms to convert higher-level audio features back into lower-level representations, ultimately allowing reconstruction of audio signals from features. This system enables tasks such as audio synthesis, feature verification, and audio manipulation through feature modification.

For information about extracting features from audio, see [Spectral Features](#4.1) and [Rhythm Features](#4.2).

## Overview

The feature inversion system provides utilities to reverse the feature extraction process, enabling conversions such as:

- Mel spectrograms → STFT magnitude spectrograms
- Mel spectrograms → Audio signals
- MFCCs (Mel-frequency cepstral coefficients) → Mel spectrograms
- MFCCs → Audio signals

```mermaid
flowchart TD
    subgraph "Feature Inversion Pathways"
        MFCC["MFCC"] --> |"mfcc_to_mel"| MEL["Mel Spectrogram"]
        MEL --> |"mel_to_stft"| STFT["STFT Magnitude"]
        STFT --> |"griffinlim"| AUDIO["Audio Signal"]
        MFCC --> |"mfcc_to_audio"| AUDIO
        MEL --> |"mel_to_audio"| AUDIO
    end
    
    style MFCC fill:white,stroke:black,stroke-width:2px
    style MEL fill:white,stroke:black,stroke-width:2px
    style STFT fill:white,stroke:black,stroke-width:2px
    style AUDIO fill:white,stroke:black,stroke-width:2px
```

Sources: [librosa/feature/inverse.py:1-373]()

## Key Components

### Mel-to-STFT Conversion

The `mel_to_stft` function converts a Mel spectrogram to an STFT magnitude spectrogram by solving a non-negative least squares problem. The idea is to find an STFT magnitude that, when multiplied by the Mel filter bank, best approximates the original Mel spectrogram.

```mermaid
flowchart LR
    subgraph "mel_to_stft"
        M["Mel Spectrogram (M)"] --> SOLVE["NNLS Solver"]
        MEL_BASIS["Mel Filter Bank"] --> SOLVE
        SOLVE --> POWER["Apply 1/power exponent"]
        POWER --> S["STFT Magnitude (S)"]
    end
    
    style M fill:white,stroke:black,stroke-width:2px
    style MEL_BASIS fill:white,stroke:black,stroke-width:2px
    style SOLVE fill:white,stroke:black,stroke-width:2px
    style POWER fill:white,stroke:black,stroke-width:2px
    style S fill:white,stroke:black,stroke-width:2px
```

Sources: [librosa/feature/inverse.py:22-107](), [librosa/util/_nnls.py:86-162]()

### Mel-to-Audio Conversion

The `mel_to_audio` function is a convenience wrapper that combines `mel_to_stft` with the Griffin-Lim algorithm for phase recovery to directly generate audio from a Mel spectrogram.

```python
# Example: Convert a Mel spectrogram to audio
y, sr = librosa.load(librosa.ex('trumpet'))
S = np.abs(librosa.stft(y))
mel_spec = librosa.feature.melspectrogram(S=S, sr=sr)
y_reconstructed = librosa.feature.inverse.mel_to_audio(mel_spec, sr=sr)
```

Sources: [librosa/feature/inverse.py:110-203]()

### MFCC-to-Mel Conversion

The `mfcc_to_mel` function converts MFCCs back to an approximate Mel power spectrogram using the inverse DCT (Discrete Cosine Transform).

```mermaid
flowchart LR
    subgraph "mfcc_to_mel"
        MFCC["MFCCs"] --> LIFTER["Apply Inverse Liftering (optional)"]
        LIFTER --> IDCT["Inverse DCT"]
        IDCT --> LOG_MEL["Log-Mel Spectrogram"]
        LOG_MEL --> DB2POW["db_to_power"]
        DB2POW --> MEL["Mel Power Spectrogram"]
    end
    
    style MFCC fill:white,stroke:black,stroke-width:2px
    style LIFTER fill:white,stroke:black,stroke-width:2px
    style IDCT fill:white,stroke:black,stroke-width:2px
    style LOG_MEL fill:white,stroke:black,stroke-width:2px
    style DB2POW fill:white,stroke:black,stroke-width:2px
    style MEL fill:white,stroke:black,stroke-width:2px
```

Sources: [librosa/feature/inverse.py:206-281]()

### MFCC-to-Audio Conversion

The `mfcc_to_audio` function combines `mfcc_to_mel` with `mel_to_audio` to directly convert MFCCs to audio signals.

```python
# Example: Convert MFCCs to audio
y, sr = librosa.load(librosa.ex('trumpet'))
mfccs = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=13)
y_reconstructed = librosa.feature.inverse.mfcc_to_audio(mfccs, sr=sr)
```

Sources: [librosa/feature/inverse.py:284-373]()

## Non-negative Least Squares Algorithm

A core component of the feature inversion system is the non-negative least squares (NNLS) solver in `librosa.util.nnls`. This function finds a non-negative matrix X that minimizes the sum squared error between `A•X` and `B`.

For Mel-to-STFT conversion, this solves the matrix equation:

```
M ≈ mel_basis • S
```

where `M` is the Mel spectrogram, `mel_basis` is the Mel filter bank, and `S` is the STFT magnitude we want to recover.

The implementation uses L-BFGS-B optimization for efficient computation, with block-wise processing to handle large matrices.

Sources: [librosa/util/_nnls.py:1-162]()

## Applications and Use Cases

### Audio Reconstruction

Feature inversion enables the reconstruction of audio signals from feature representations, which can be useful for:

- Verifying the quality of feature extraction
- Audio compression systems
- Audio synthesis based on manipulated features

### Feature Modification

By converting features back to audio, you can:

1. Apply modifications to features
2. Convert back to audio to hear the effects
3. Iterate on feature design or processing

### Audio Manipulation Pipeline

```mermaid
flowchart LR
    subgraph "Feature-Based Audio Manipulation"
        AUDIO1["Audio Signal"] --> FEAT["Feature Extraction"]
        FEAT --> MOD["Feature Modification"]
        MOD --> INV["Feature Inversion"]
        INV --> AUDIO2["Modified Audio"]
    end
    
    style AUDIO1 fill:white,stroke:black,stroke-width:2px
    style FEAT fill:white,stroke:black,stroke-width:2px
    style MOD fill:white,stroke:black,stroke-width:2px
    style INV fill:white,stroke:black,stroke-width:2px
    style AUDIO2 fill:white,stroke:black,stroke-width:2px
```

Sources: [librosa/feature/inverse.py:1-373]()

## Limitations

Feature inversion is an approximate process and subject to several limitations:

1. **Information Loss**: The feature extraction process discards some information that cannot be perfectly recovered.

2. **Phase Reconstruction**: For Mel-to-audio and MFCC-to-audio conversion, phase information must be estimated using Griffin-Lim, which is an iterative approximation.

3. **Quality vs. Speed Tradeoff**: Higher quality reconstruction typically requires more iterations in Griffin-Lim, which increases computational cost.

4. **Mel Resolution**: The quality of reconstruction depends on the resolution of the original Mel spectrogram (number of Mel bands).

## Example Usage

Here is a complete example of feature inversion usage:

```python
# Load audio
y, sr = librosa.load(librosa.ex('trumpet'))

# Extract features
S = np.abs(librosa.stft(y))
mel_spec = librosa.feature.melspectrogram(S=S, sr=sr)
mfccs = librosa.feature.mfcc(S=librosa.power_to_db(mel_spec), n_mfcc=13)

# Invert features
mel_from_mfcc = librosa.feature.inverse.mfcc_to_mel(mfccs)
stft_from_mel = librosa.feature.inverse.mel_to_stft(mel_spec)
audio_from_mel = librosa.feature.inverse.mel_to_audio(mel_spec, sr=sr)
audio_from_mfcc = librosa.feature.inverse.mfcc_to_audio(mfccs, sr=sr)
```

Sources: [librosa/feature/inverse.py:74-96](), [librosa/feature/inverse.py:125-188](), [librosa/feature/inverse.py:215-281](), [librosa/feature/inverse.py:294-372]()

## Integration with Other Librosa Components

Feature inversion works closely with other librosa systems:

```mermaid
flowchart TD
    subgraph "Librosa Component Integration"
        FEAT_EXT["Feature Extraction\n(librosa.feature)"] <--> FEAT_INV["Feature Inversion\n(librosa.feature.inverse)"]
        FILTERS["Filterbanks\n(librosa.filters)"] --> FEAT_INV
        SPECTRUM["Spectrum Processing\n(librosa.core.spectrum)"] --> FEAT_INV
        FEAT_INV --> DISPLAY["Visualization\n(librosa.display)"]
        UTILS["Utilities\n(librosa.util)"] --> FEAT_INV
    end
    
    style FEAT_EXT fill:white,stroke:black,stroke-width:2px
    style FEAT_INV fill:white,stroke:black,stroke-width:2px
    style FILTERS fill:white,stroke:black,stroke-width:2px
    style SPECTRUM fill:white,stroke:black,stroke-width:2px
    style DISPLAY fill:white,stroke:black,stroke-width:2px
    style UTILS fill:white,stroke:black,stroke-width:2px
```

Sources: [librosa/feature/inverse.py:8-17]()

## API Reference

| Function | Description | Key Parameters |
|----------|-------------|----------------|
| `mel_to_stft` | Convert Mel spectrogram to STFT magnitude | `M` (Mel spectrogram), `sr`, `n_fft`, `power` |
| `mel_to_audio` | Convert Mel spectrogram to audio | `M` (Mel spectrogram), `sr`, `n_fft`, `hop_length`, `n_iter`, `power` |
| `mfcc_to_mel` | Convert MFCCs to Mel spectrogram | `mfcc`, `n_mels`, `dct_type`, `norm`, `lifter` |
| `mfcc_to_audio` | Convert MFCCs to audio | `mfcc`, `n_mels`, `dct_type`, `norm`, `lifter` (plus `mel_to_audio` params) |

Sources: [librosa/feature/inverse.py:19]()

---

# Page: Onset and Beat Analysis

# Onset and Beat Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [librosa/__init__.py](librosa/__init__.py)
- [librosa/beat.py](librosa/beat.py)
- [librosa/effects.py](librosa/effects.py)
- [librosa/onset.py](librosa/onset.py)
- [tests/test_effects.py](tests/test_effects.py)

</details>



The onset and beat analysis system provides algorithms for detecting transient events (onsets) and rhythmic structure (beats) in audio signals. This system consists of two core subsystems: onset detection in `librosa.onset` and beat tracking in `librosa.beat`.

## System Architecture

The onset and beat analysis system processes audio through a pipeline that extracts timing information at multiple levels of abstraction.

**System Architecture Diagram**

```mermaid
graph TB
    subgraph "Input Layer"
        Audio["Audio Signal y"]
        PreComputed["Pre-computed onset_envelope"]
    end
    
    subgraph "librosa.onset"
        onset_strength["onset_strength()"]
        onset_strength_multi["onset_strength_multi()"]
        onset_detect["onset_detect()"]
        onset_backtrack["onset_backtrack()"]
    end
    
    subgraph "librosa.beat"
        beat_track["beat_track()"]
        plp["plp()"]
        tempo_func["tempo()"]
    end
    
    subgraph "Internal DP System"
        __beat_tracker["__beat_tracker()"]
        __beat_track_dp["__beat_track_dp()"]
        __beat_local_score["__beat_local_score()"]
        __normalize_onsets["__normalize_onsets()"]
        __trim_beats["__trim_beats()"]
        __dp_backtrack["__dp_backtrack()"]
    end
    
    subgraph "Output"
        OnsetFrames["Onset frame indices"]
        BeatFrames["Beat frame indices"]
        TempoEstimate["Tempo in BPM"]
        PulseCurve["PLP pulse curve"]
    end
    
    Audio --> onset_strength
    Audio --> onset_strength_multi
    onset_strength --> onset_detect
    onset_strength --> beat_track
    onset_strength --> plp
    PreComputed --> onset_detect
    PreComputed --> beat_track
    PreComputed --> plp
    
    onset_detect --> onset_backtrack
    onset_detect --> OnsetFrames
    onset_backtrack --> OnsetFrames
    
    beat_track --> __beat_tracker
    __beat_tracker --> __normalize_onsets
    __beat_tracker --> __beat_local_score
    __beat_tracker --> __beat_track_dp
    __beat_tracker --> __trim_beats
    __beat_track_dp --> __dp_backtrack
    
    beat_track --> TempoEstimate
    beat_track --> BeatFrames
    plp --> PulseCurve
    beat_track --> tempo_func
```

Sources: [librosa/onset.py:1-26](), [librosa/beat.py:1-28](), [librosa/beat.py:456-699]()

## 5.1 Onset Detection

Onset detection identifies transient events in audio signals by computing an onset strength envelope and applying peak picking. The system supports multi-channel audio and backtracking for precise event localization.

### Onset Strength Envelope Computation

The onset strength envelope measures spectral flux—the degree of change in the frequency domain between successive frames.

**Onset Strength Computation Pipeline**

```mermaid
graph TB
    Input["Audio y or\nSpectrogram S"]
    
    subgraph "onset_strength_multi()"
        Feature["feature()\ndefault: melspectrogram"]
        ToDB["power_to_db()"]
        MaxFilter["scipy.ndimage.maximum_filter1d\nif max_size > 1"]
        Diff["S[..., lag:] - ref[..., :-lag]"]
        Rectify["np.maximum(0.0, onset_env)"]
        Aggregate["util.sync() with aggregate fn\ndefault: np.mean"]
        Pad["Pad by lag + n_fft/2/hop_length\nif center=True"]
        Detrend["scipy.signal.lfilter\nif detrend=True"]
    end
    
    subgraph "onset_strength()"
        ExtractChannel["Extract channel 0 from\nonset_strength_multi result"]
    end
    
    Output["onset_envelope\nshape=(..., m)"]
    
    Input --> Feature
    Feature --> ToDB
    ToDB --> MaxFilter
    MaxFilter --> Diff
    Diff --> Rectify
    Rectify --> Aggregate
    Aggregate --> Pad
    Pad --> Detrend
    Detrend --> ExtractChannel
    ExtractChannel --> Output
```

Sources: [librosa/onset.py:444-641](), [librosa/onset.py:216-366]()

#### Function Signatures

| Function | Purpose | Multi-channel |
|----------|---------|---------------|
| `onset_strength(y, sr, S, lag, max_size, ref, detrend, center, feature, aggregate)` | Compute single-channel onset strength envelope | Yes |
| `onset_strength_multi(y, sr, S, n_fft, hop_length, lag, max_size, ref, detrend, center, feature, aggregate, channels)` | Compute multi-channel onset strength with frequency bands | Yes |

Sources: [librosa/onset.py:216-228](), [librosa/onset.py:445-461]()

#### Algorithm Details

The onset strength at time `t` is computed as:

```
onset_strength[t] = aggregate_f( max(0, S[f, t] - ref[f, t - lag]) )
```

Where:
- `S` is the spectrogram (log-power mel by default)
- `ref` is a reference spectrum (local max filtered version of `S` if `max_size > 1`)
- `lag` controls the time difference for flux computation
- `aggregate` combines values across frequency bins (default: `np.mean`)

The reference spectrum uses `scipy.ndimage.maximum_filter1d` with kernel size `max_size` to suppress vibrato and spurious peaks.

Sources: [librosa/onset.py:230-246](), [librosa/onset.py:592-609]()

### Onset Detection with Peak Picking

`onset_detect()` identifies discrete onset events by applying peak picking to the onset strength envelope.

**Peak Picking Process**

```mermaid
graph TB
    Input["onset_envelope or\ncompute from y"]
    Normalize["Optional normalize to [0,1]\nif normalize=True"]
    CheckEmpty["Check if onset_envelope.any()"]
    
    subgraph "util.peak_pick()"
        PreMax["pre_max window:\n0.03*sr//hop_length"]
        PostMax["post_max window:\n0.00*sr//hop_length+1"]
        PreAvg["pre_avg window:\n0.10*sr//hop_length"]
        PostAvg["post_avg window:\n0.10*sr//hop_length+1"]
        Wait["wait frames:\n0.03*sr//hop_length"]
        Delta["delta threshold:\n0.07"]
        LocalMax["Find local maxima"]
        Threshold["Apply threshold:\nonset[n] > mean + delta"]
    end
    
    Backtrack["Optional onset_backtrack()\nif backtrack=True"]
    Convert["Convert units:\nframes/samples/time"]
    Output["Onset positions\nsparse or dense"]
    
    Input --> Normalize
    Normalize --> CheckEmpty
    CheckEmpty -->|"has onsets"| PreMax
    PreMax --> PostMax
    PostMax --> PreAvg
    PreAvg --> PostAvg
    PostAvg --> Wait
    Wait --> Delta
    Delta --> LocalMax
    LocalMax --> Threshold
    Threshold --> Backtrack
    Backtrack --> Convert
    Convert --> Output
    CheckEmpty -->|"no onsets"| Output
```

Sources: [librosa/onset.py:29-213](), [librosa/onset.py:182-191]()

#### Peak Picking Parameters

The default parameters for `util.peak_pick` are optimized via large-scale hyperparameter search on the CPJKU onset database:

| Parameter | Formula | Purpose |
|-----------|---------|---------|
| `pre_max` | `0.03 * sr // hop_length` | Window size (30ms) for local maximum before peak |
| `post_max` | `0.00 * sr // hop_length + 1` | Window size (0ms) after peak |
| `pre_avg` | `0.10 * sr // hop_length` | Window size (100ms) for local average before peak |
| `post_avg` | `0.10 * sr // hop_length + 1` | Window size (100ms) after peak |
| `wait` | `0.03 * sr // hop_length` | Minimum frames (30ms) between detections |
| `delta` | `0.07` | Threshold offset above local average |

Sources: [librosa/onset.py:182-188]()

#### Output Formats

`onset_detect()` supports two output formats controlled by the `sparse` parameter:

- **Sparse (default)**: Array of frame indices where onsets occur. Supports unit conversion to samples or time via `units` parameter.
- **Dense**: Boolean array of shape `onset_envelope.shape` where `True` indicates an onset. Required for multi-channel input.

Sources: [librosa/onset.py:86-112]()

### Onset Backtracking

`onset_backtrack()` refines onset timing by rolling back detected peaks to the nearest preceding local minimum in an energy function.

**Backtracking Algorithm**

```mermaid
graph TB
    Events["Detected onset events\nframe indices"]
    Energy["Energy function\n(e.g., onset_envelope or RMS)"]
    
    FindMinima["Find local minima:\nenergy[i] <= energy[i-1] AND\nenergy[i] < energy[i+1]"]
    PadZero["Prepend frame 0 to minima"]
    Match["util.match_events(events, minima,\nright=False)"]
    
    Backtracked["Backtracked events\nat energy minima"]
    
    Events --> Match
    Energy --> FindMinima
    FindMinima --> PadZero
    PadZero --> Match
    Match --> Backtracked
```

This is useful for segmentation tasks where the goal is to slice audio at quiet points rather than at transient peaks.

Sources: [librosa/onset.py:369-441](), [librosa/onset.py:430-440]()

### Multi-Channel Support

All onset functions support multi-channel audio where leading dimensions beyond the time axis are preserved:

- `onset_strength()` and `onset_strength_multi()` compute onset envelopes per channel
- `onset_detect()` with `sparse=False` outputs a boolean array per channel
- `onset_backtrack()` operates on 1-D arrays but can be applied per-channel

Sources: [librosa/onset.py:51-52](), [librosa/onset.py:86-93](), [librosa/onset.py:249-250](), [librosa/onset.py:469-471]()

## 5.2 Beat Tracking and Tempo Estimation

Beat tracking identifies a regular rhythmic pulse and estimates tempo in beats per minute (BPM). Librosa provides two methods: a dynamic programming tracker (`beat_track`) and the Predominant Local Pulse method (`plp`).

### Dynamic Programming Beat Tracker

`beat_track()` implements the Ellis (2007) beat tracking algorithm using dynamic programming to find an optimal sequence of beat positions.

**beat_track() Pipeline**

```mermaid
graph TB
    Input["Audio y or\nonset_envelope"]
    
    subgraph "Main beat_track()"
        ComputeOnset["onset.onset_strength()\nwith aggregate=np.median\nif onset_envelope=None"]
        EstimateTempo["tempo() from feature module\nif bpm=None"]
        ExpandBPM["util.expand_to() to match\nonset_envelope dimensions"]
        CallTracker["__beat_tracker()"]
    end
    
    subgraph "__beat_tracker() Internal"
        NormalizeOnsets["__normalize_onsets()\nonsets / std(onsets)"]
        LocalScore["__beat_local_score()\nGaussian-weighted convolution"]
        DynamicProg["__beat_track_dp()\nforward pass with cost function"]
        LastBeat["__last_beat()\nfind optimal tail position"]
        Backtrack["__dp_backtrack()\nrecover beat path"]
        TrimBeats["__trim_beats()\nremove spurious boundary beats"]
    end
    
    ConvertSparse["np.flatnonzero() if sparse=True"]
    ConvertUnits["Convert to samples/time\nif units != 'frames'"]
    
    Output1["tempo: BPM estimate\nfloat or ndarray"]
    Output2["beats: frame indices or\nboolean array"]
    
    Input --> ComputeOnset
    ComputeOnset --> EstimateTempo
    EstimateTempo --> ExpandBPM
    ExpandBPM --> CallTracker
    CallTracker --> NormalizeOnsets
    NormalizeOnsets --> LocalScore
    LocalScore --> DynamicProg
    DynamicProg --> LastBeat
    LastBeat --> Backtrack
    Backtrack --> TrimBeats
    TrimBeats --> ConvertSparse
    ConvertSparse --> ConvertUnits
    ConvertUnits --> Output1
    ConvertUnits --> Output2
```

Sources: [librosa/beat.py:36-264](), [librosa/beat.py:456-507]()

#### Algorithm Stages

**Stage 1: Onset Strength Computation**

If `onset_envelope` is not provided, compute it using `onset.onset_strength()` with `aggregate=np.median` to robustly combine frequency bins.

Sources: [librosa/beat.py:213-219]()

**Stage 2: Tempo Estimation**

If `bpm` is not provided, estimate tempo using autocorrelation-based analysis in the `tempo()` function from `librosa.feature`. Alternatively, a `prior` distribution (scipy.stats distribution) can guide estimation.

Sources: [librosa/beat.py:235-242]()

**Stage 3: Dynamic Programming**

The core algorithm uses forward dynamic programming with a cost function that balances:
1. Alignment with onset peaks (localscore)
2. Consistency with estimated tempo (tightness parameter)

The `__beat_track_dp()` function implements:

```
cumscore[i] = localscore[i] + max_j( cumscore[j] - tightness * (log(i-j) - log(frames_per_beat))^2 )
```

Where `j` ranges over possible previous beat locations within approximately 0.5 to 2 beats prior.

Sources: [librosa/beat.py:558-607]()

**Stage 4: Backtracking**

`__dp_backtrack()` recovers the optimal beat sequence by following backlinks from the best final beat position (selected by `__last_beat()`).

Sources: [librosa/beat.py:647-699]()

**Stage 5: Trimming**

`__trim_beats()` removes spurious beats at signal boundaries where onset strength is weak, using a threshold of 0.5 * RMS of the smoothed beat envelope.

Sources: [librosa/beat.py:609-644]()

#### Parameters

| Parameter | Description | Default | Type |
|-----------|-------------|---------|------|
| `y` | Audio time series | None | `np.ndarray [shape=(..., n)]` |
| `sr` | Sampling rate | 22050 | `float` |
| `onset_envelope` | Pre-computed onset strength | None | `np.ndarray [shape=(..., m)]` |
| `hop_length` | Hop length in samples | 512 | `int` |
| `start_bpm` | Initial tempo guess | 120.0 | `float` |
| `tightness` | Tempo adherence weight | 100 | `float` |
| `trim` | Trim boundary beats | True | `bool` |
| `bpm` | Fixed or time-varying tempo | None | `float` or `np.ndarray` |
| `prior` | Prior distribution over tempo | None | `scipy.stats.rv_continuous` |
| `units` | Output unit format | 'frames' | `str` |
| `sparse` | Return sparse array | True | `bool` |

Sources: [librosa/beat.py:36-111]()

#### Time-Varying Tempo

`beat_track()` supports time-varying tempo via the `bpm` parameter:

- **Static tempo**: Pass a scalar value or array with single element
- **Time-varying tempo**: Pass an array with shape matching `onset_envelope` to provide per-frame tempo estimates

The `__beat_local_score()` and `__beat_track_dp()` functions detect array length and switch between static and dynamic tempo modes.

Sources: [librosa/beat.py:86-95](), [librosa/beat.py:531-555](), [librosa/beat.py:576-589]()

#### Multi-Channel Support

Multi-channel onset envelopes are supported with `sparse=False` (required). The beat tracker processes each channel independently when `bpm` is not provided, returning per-channel tempo estimates.

Sources: [librosa/beat.py:111-125](), [librosa/beat.py:221-224]()

### Predominant Local Pulse (PLP)

`plp()` provides an alternative beat tracking method based on Grosche & Müller (2011) that handles tempo variations more naturally.

**plp() Pipeline**

```mermaid
graph TB
    Input["Audio y or\nonset_envelope"]
    
    ComputeOnset["onset.onset_strength()\nwith aggregate=np.median\nif onset_envelope=None"]
    
    subgraph "Fourier Tempogram Analysis"
        FourierTemp["fourier_tempogram()\nfrom feature module"]
        TempFreqs["fourier_tempo_frequencies()"]
        ClipMin["Set ftgram=0 where\ntempo_frequencies < tempo_min"]
        ClipMax["Set ftgram=0 where\ntempo_frequencies > tempo_max"]
    end
    
    subgraph "Peak Selection"
        LogMag["ftmag = log1p(1e6 * abs(ftgram))"]
        ApplyPrior["ftmag += prior.logpdf()\nif prior provided"]
        KeepPeak["Set ftgram=0 where\nftmag < max(ftmag)"]
        Normalize["ftgram /= abs(ftgram.max())"]
    end
    
    Invert["istft(ftgram, hop_length=1)"]
    Clip["np.clip(pulse, 0, None)"]
    NormalizePulse["util.normalize(pulse)"]
    
    Output["pulse curve\nshape=(..., n)"]
    
    Input --> ComputeOnset
    ComputeOnset --> FourierTemp
    FourierTemp --> TempFreqs
    TempFreqs --> ClipMin
    ClipMin --> ClipMax
    ClipMax --> LogMag
    LogMag --> ApplyPrior
    ApplyPrior --> KeepPeak
    KeepPeak --> Normalize
    Normalize --> Invert
    Invert --> Clip
    Clip --> NormalizePulse
    NormalizePulse --> Output
```

Sources: [librosa/beat.py:267-453]()

#### Algorithm Overview

PLP analyzes the onset envelope in the frequency domain to identify locally stable tempi:

1. **Fourier Tempogram**: Apply `fourier_tempogram()` with window length `win_length` (default 384 frames ≈ 8.9 seconds at sr=22050)
2. **Tempo Constraints**: Zero out tempo frequencies outside `[tempo_min, tempo_max]` range
3. **Prior Application**: Optionally weight by a prior distribution over tempo
4. **Peak Selection**: Retain only tempo components at or near the maximum magnitude at each time frame
5. **Synthesis**: Inverse STFT to synthesize local half-waves that reinforce rhythmically salient points
6. **Rectification**: Clip negative values and normalize

Beat locations are extracted as local maxima in the pulse curve using `util.localmax()`.

Sources: [librosa/beat.py:278-293](), [librosa/beat.py:401-453]()

#### Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `y` | Audio time series | None |
| `sr` | Sampling rate | 22050 |
| `onset_envelope` | Pre-computed onset strength | None |
| `hop_length` | Hop length in samples | 512 |
| `win_length` | Tempogram window length in frames | 384 |
| `tempo_min` | Minimum tempo (BPM) | 30 |
| `tempo_max` | Maximum tempo (BPM) | 300 |
| `prior` | Prior distribution over tempo | None (uniform) |

Sources: [librosa/beat.py:295-323]()

#### Comparison: beat_track vs plp

| Aspect | `beat_track()` | `plp()` |
|--------|----------------|---------|
| Approach | Dynamic programming with global optimization | Local Fourier analysis with synthesis |
| Tempo assumption | Approximately constant (or time-varying if provided) | Locally stable, can vary frame-to-frame |
| Output | Discrete beat frame indices or boolean array | Continuous pulse curve |
| Best for | Music with consistent tempo | Music with tempo variations |
| Parameters | `tightness` controls tempo consistency | `tempo_min`, `tempo_max` control frequency range |
| Streaming | Requires full signal (global optimization) | Suitable for streaming (local analysis) |

Sources: [librosa/beat.py:50-60](), [librosa/beat.py:278-293]()

### Tempo Estimation

The `tempo()` function (located in `librosa.feature.rhythm`) estimates tempo from an onset envelope or audio signal. It was moved from `librosa.beat.tempo` in version 0.10.0.

Sources: [librosa/beat.py:31-33](), [librosa/beat.py:236-242]()

## 5. Predominant Local Pulse (PLP)

The Predominant Local Pulse (PLP) method provides an alternative approach to beat tracking, which can handle music with varying tempo more effectively.

### 5.1 PLP Approach

```mermaid
flowchart TD
    A["Audio Signal or\nOnset Envelope"] --> B["Compute Fourier\nTempogram"]
    B --> C["Apply Tempo\nConstraints"]
    C --> D["Find Peak Tempo\nat Each Frame"]
    D --> E["Synthesize Pulse\nWaves at Local Tempo"]
    E --> F["PLP Curve"]
    F --> G["Find Maxima\nin PLP Curve"]
    G --> H["Beat Positions"]
```

Sources: [librosa/beat.py:267-399]()

### 5.2 Differences Between PLP and Standard Beat Tracking

| Dynamic Programming Beat Tracker | Predominant Local Pulse (PLP) |
|----------------------------------|-------------------------------|
| Assumes relatively constant tempo | Can handle tempo variations |
| Global tempo estimate | Local tempo estimates per frame |
| Uses dynamic programming | Uses Fourier analysis and synthesis |
| Parameters control tempo consistency | Parameters control frequency bounds |

Sources: [librosa/beat.py:36-106](), [librosa/beat.py:267-399]()

### 5.3 PLP Parameters

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `win_length` | Number of frames for tempogram analysis | 384 |
| `tempo_min` | Minimum permissible tempo (BPM) | 30 |
| `tempo_max` | Maximum permissible tempo (BPM) | 300 |
| `prior` | Optional prior distribution over tempo | None |

Sources: [librosa/beat.py:267-323]()

## 6. Practical Usage Examples

### 6.1 Basic Beat Tracking

```python
# Load audio file
y, sr = librosa.load('audio_file.mp3')

# Compute onset envelope
onset_env = librosa.onset.onset_strength(y=y, sr=sr)

# Track beats
tempo, beats = librosa.beat.beat_track(onset_envelope=onset_env, sr=sr)

print(f"Estimated tempo: {tempo:.2f} BPM")
print(f"Beat frames: {beats}")

# Convert beat frames to time (seconds)
beat_times = librosa.frames_to_time(beats, sr=sr)
print(f"Beat times: {beat_times}")
```

### 6.2 Using PLP for Variable Tempo

```python
# Load audio file
y, sr = librosa.load('audio_file.mp3')

# Compute onset envelope
onset_env = librosa.onset.onset_strength(y=y, sr=sr)

# Compute PLP
pulse = librosa.beat.plp(onset_envelope=onset_env, sr=sr)

# Find peaks in the pulse curve (beats)
beat_plp = np.flatnonzero(librosa.util.localmax(pulse))

# Convert to time
beat_times = librosa.frames_to_time(beat_plp, sr=sr)
```

## 7. Integration with Other Librosa Components

Rhythm analysis is frequently used with other components of librosa for music analysis tasks:

```mermaid
flowchart TD
    A["Audio Signal"] --> B["Onset Detection\n(onset.py)"]
    A --> C["Beat Tracking\n(beat.py)"]
    B --> D["Segmentation\n(segment.py)"]
    C --> D
    B --> E["Feature Extraction\n(feature.py)"]
    C --> E
    E --> F["Tempogram\n(feature.py)"]
```

Sources: [librosa/beat.py:1-10](), [librosa/onset.py:1-13](), [librosa/__init__.py:1-216]()

---

# Page: Onset Detection

# Onset Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [librosa/effects.py](librosa/effects.py)
- [librosa/onset.py](librosa/onset.py)
- [tests/test_effects.py](tests/test_effects.py)

</details>



## Purpose and Scope

The onset detection system identifies transient events (onsets) in audio signals by analyzing rapid changes in spectral energy. This page documents the onset detection implementation in librosa, covering onset strength envelope computation, peak detection with optimized parameters, and backtracking for precise event localization.

For information about beat tracking and tempo estimation that builds upon onset detection, see [Beat Tracking and Tempo Estimation](#5.2). For structural analysis using onset information, see [Similarity and Segmentation](#6.1).

Sources: [librosa/onset.py:1-26]()

## System Architecture

The onset detection system consists of four main functions that work together in a processing pipeline:

```mermaid
graph TB
    subgraph "Input Sources"
        Audio["Audio signal y"]
        Precomputed["Pre-computed spectrogram S"]
    end
    
    subgraph "librosa.onset Module"
        OnsetStrengthMulti["onset_strength_multi()<br/>Computes multi-channel ODF"]
        OnsetStrength["onset_strength()<br/>Wrapper for single-channel"]
        OnsetDetect["onset_detect()<br/>Peak picking & conversion"]
        OnsetBacktrack["onset_backtrack()<br/>Refines event timing"]
    end
    
    subgraph "Dependencies"
        Melspec["feature.melspectrogram<br/>Default feature extractor"]
        PeakPick["util.peak_pick<br/>Local maxima detection"]
        MatchEvents["util.match_events<br/>Event alignment"]
        FrameConvert["core.frames_to_samples/time<br/>Unit conversion"]
    end
    
    subgraph "Output Formats"
        Frames["Frame indices"]
        Samples["Sample indices"]
        Time["Time in seconds"]
        Dense["Dense boolean array"]
    end
    
    Audio --> OnsetStrengthMulti
    Precomputed --> OnsetStrengthMulti
    OnsetStrengthMulti --> OnsetStrength
    OnsetStrength --> OnsetDetect
    OnsetDetect --> OnsetBacktrack
    
    Melspec --> OnsetStrengthMulti
    PeakPick --> OnsetDetect
    MatchEvents --> OnsetBacktrack
    FrameConvert --> OnsetDetect
    
    OnsetDetect --> Frames
    OnsetDetect --> Samples
    OnsetDetect --> Time
    OnsetDetect --> Dense
    OnsetBacktrack --> Frames
```

**Key Components:**
- **`onset_strength_multi`**: Core onset detection function computing spectral flux across frequency channels
- **`onset_strength`**: Single-channel wrapper using mean aggregation
- **`onset_detect`**: Peak picker with optimized parameters from large-scale evaluation
- **`onset_backtrack`**: Refinement step aligning onsets to energy minima

Sources: [librosa/onset.py:29-641]()

## Onset Strength Computation

### Spectral Flux Algorithm

The onset detection function (ODF) is based on spectral flux, measuring increases in spectral energy between consecutive frames:

```mermaid
graph LR
    subgraph "Input Processing"
        Y["Audio y"] --> Feature["feature()<br/>Default: melspectrogram"]
        S_pre["Or pre-computed S"] --> PowerDB["core.power_to_db()"]
        Feature --> PowerDB
    end
    
    subgraph "Reference Computation"
        PowerDB --> S["S (log-power dB)"]
        S --> MaxFilter["scipy.ndimage.maximum_filter1d<br/>Frequency-axis filtering<br/>Size: max_size"]
        MaxFilter --> Ref["Reference spectrum ref"]
    end
    
    subgraph "Difference Calculation"
        S --> Diff["S[..., lag:] - ref[..., :-lag]"]
        Ref --> Diff
        Diff --> Rectify["np.maximum(0, diff)<br/>Keep only increases"]
    end
    
    subgraph "Aggregation"
        Rectify --> Sync["util.sync()<br/>Aggregate across channels"]
        Sync --> Pad["Pad & compensate for lag"]
        Pad --> Detrend["Optional: DC removal<br/>scipy.signal.lfilter"]
    end
    
    Detrend --> ODF["Onset strength envelope"]
```

The spectral flux formula at time `t` is:

```
onset_strength[t] = aggregate_f(max(0, S[f, t] - ref[f, t - lag]))
```

where:
- `S[f, t]` is the log-power spectrogram at frequency `f` and time `t`
- `ref[f, t]` is a reference spectrum (local maximum filtered version of `S`)
- `lag` controls the time offset for difference computation (default: 1 frame)
- `aggregate` is typically `np.mean` across frequency bins

Sources: [librosa/onset.py:216-367](), [librosa/onset.py:444-641]()

### Implementation Details

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `lag` | 1 | Time lag for computing spectral differences (frames) |
| `max_size` | 1 | Frequency-axis max filter size (bins). Set to 1 to disable. |
| `detrend` | False | Remove DC component with high-pass filter |
| `center` | True | Align onset function with centered STFT frames |
| `feature` | `melspectrogram` | Function for computing spectral features |
| `aggregate` | `np.mean` | Function to combine frequency bins |

**Max Filtering**: The reference spectrum uses local maximum filtering along the frequency axis to suppress vibrato and emphasize onsets, based on the method by Böck and Widmer (2013).

**Centering Compensation**: When `center=True`, the function compensates for STFT framing by padding `n_fft // (2 * hop_length)` frames at the beginning.

Sources: [librosa/onset.py:444-641]()

## Peak Detection and Event Localization

### Optimized Peak Picking

The `onset_detect` function uses `util.peak_pick` with parameters optimized via large-scale hyper-parameter search on the CPJKU onset database:

```mermaid
graph TB
    subgraph "Input"
        OE["onset_envelope"]
        Normalize["Optional: Normalize to [0,1]"]
        OE --> Normalize
    end
    
    subgraph "librosa.util.peak_pick Parameters"
        PreMax["pre_max = 0.03*sr/hop_length<br/>~30ms before peak"]
        PostMax["post_max = 0.00*sr/hop_length + 1<br/>0ms after peak"]
        PreAvg["pre_avg = 0.10*sr/hop_length<br/>~100ms average before"]
        PostAvg["post_avg = 0.10*sr/hop_length + 1<br/>~100ms average after"]
        Wait["wait = 0.03*sr/hop_length<br/>~30ms minimum spacing"]
        Delta["delta = 0.07<br/>Threshold above mean"]
    end
    
    Normalize --> PeakPick["util.peak_pick()<br/>Local maxima detection"]
    PreMax --> PeakPick
    PostMax --> PeakPick
    PreAvg --> PeakPick
    PostAvg --> PeakPick
    Wait --> PeakPick
    Delta --> PeakPick
    
    PeakPick --> Sparse["sparse=True:<br/>Array of frame indices"]
    PeakPick --> DenseOut["sparse=False:<br/>Boolean array"]
    
    Sparse --> Backtrack["Optional: onset_backtrack()"]
    Sparse --> Convert["Unit conversion:<br/>frames/samples/time"]
```

**Peak Picking Criteria**: A peak at frame `i` is detected if:
1. `onset_envelope[i]` is locally maximal within ±`pre_max`/`post_max` frames
2. `onset_envelope[i]` exceeds local mean by `delta`
3. At least `wait` frames have passed since the last peak

Sources: [librosa/onset.py:29-214](), [librosa/onset.py:182-191]()

### Backtracking for Precise Timing

The `onset_backtrack` function refines onset timing by finding the nearest preceding local minimum in an energy function:

```mermaid
graph LR
    subgraph "Input"
        Events["Detected onset frames"]
        Energy["Energy function<br/>(onset_envelope or RMS)"]
    end
    
    subgraph "Backtracking Algorithm"
        FindMinima["Find local minima:<br/>energy[i] <= energy[i-1]<br/>AND energy[i] < energy[i+1]"]
        Match["util.match_events()<br/>Find nearest minima<br/>before each onset"]
    end
    
    Events --> Match
    Energy --> FindMinima
    FindMinima --> Match
    
    Match --> Refined["Backtracked onset frames"]
```

**Use Case**: Backtracking is particularly useful when using onsets as slice points for audio segmentation, as it aligns events with natural boundaries (energy minima) rather than peak energy points.

**Energy Function**: By default uses the onset envelope, but can accept alternative energy functions like RMS for different alignment behavior.

Sources: [librosa/onset.py:369-441]()

## Multi-Channel Onset Detection

### Channel-Based Processing

The `onset_strength_multi` function supports frequency sub-band analysis by computing onset strength separately across user-defined channels:

```mermaid
graph TB
    subgraph "Frequency Decomposition"
        Spec["Spectrogram S<br/>[..., freq_bins, time]"]
        Channels["channels parameter<br/>List of slices or boundaries"]
    end
    
    subgraph "Per-Channel ODF"
        Ch1["Channel 1:<br/>Low frequencies"]
        Ch2["Channel 2:<br/>Mid frequencies"]
        Ch3["Channel 3:<br/>High frequencies"]
        ChN["Channel N"]
    end
    
    subgraph "Output"
        Multi["onset_envelope<br/>[..., n_channels, time]"]
    end
    
    Spec --> Ch1
    Spec --> Ch2
    Spec --> Ch3
    Spec --> ChN
    Channels --> Ch1
    Channels --> Ch2
    Channels --> Ch3
    Channels --> ChN
    
    Ch1 --> Multi
    Ch2 --> Multi
    Ch3 --> Multi
    ChN --> Multi
```

**Channel Specification**:
- `None` (default): Single channel spanning all frequency bins
- List of boundaries: `[0, 32, 64, 96, 128]` creates 4 sub-bands
- List of slices: `[slice(0, 32), slice(32, 64)]` for explicit ranges

**Aggregation**:
- If `aggregate` is callable (e.g., `np.mean`, `np.median`): Apply aggregation via `util.sync`
- If `aggregate=False`: No aggregation, return full spectral flux matrix

Sources: [librosa/onset.py:444-641]()

### Multi-Channel Audio Support

All onset functions support multi-channel audio input (e.g., stereo). Processing is applied independently per audio channel, producing onset envelopes with shape `[..., time]`:

| Function | Multi-channel Input | Multi-channel Output | Notes |
|----------|---------------------|----------------------|-------|
| `onset_strength_multi` | Yes | `[..., n_freq_channels, time]` | Per audio channel, per frequency band |
| `onset_strength` | Yes | `[..., time]` | Per audio channel |
| `onset_detect` (sparse=True) | No | `[n_onsets]` | Must process channels separately |
| `onset_detect` (sparse=False) | Yes | `[..., time]` | Boolean array per channel |

Sources: [librosa/onset.py:29-641]()

## Integration with Audio Processing Pipeline

### Dependencies and Data Flow

```mermaid
graph TB
    subgraph "External Dependencies"
        NumPy["numpy<br/>Array operations"]
        SciPy["scipy.ndimage.maximum_filter1d<br/>scipy.signal.lfilter"]
    end
    
    subgraph "librosa.core"
        STFT["core.stft"]
        PowerDB["core.power_to_db"]
        FrameConvert["core.frames_to_samples<br/>core.frames_to_time"]
    end
    
    subgraph "librosa.feature"
        Melspec["feature.melspectrogram"]
        RMS["feature.rms"]
    end
    
    subgraph "librosa.util"
        PeakPick["util.peak_pick"]
        Sync["util.sync"]
        MatchEvents["util.match_events"]
        FixFrames["util.fix_frames"]
        Tiny["util.tiny"]
    end
    
    subgraph "librosa.onset"
        OSM["onset_strength_multi"]
        OS["onset_strength"]
        OD["onset_detect"]
        OB["onset_backtrack"]
    end
    
    subgraph "librosa._cache"
        Cache["@cache(level=30)"]
    end
    
    NumPy --> OSM
    SciPy --> OSM
    Melspec --> OSM
    PowerDB --> OSM
    Sync --> OSM
    Cache --> OSM
    
    OSM --> OS
    OS --> OD
    
    PeakPick --> OD
    FrameConvert --> OD
    Tiny --> OD
    
    MatchEvents --> OB
    FixFrames --> OB
    
    RMS -.-> OB
```

Sources: [librosa/onset.py:15-24](), [librosa/onset.py:444]()

### Usage in Effects Module

The effects module uses onset detection indirectly through beat tracking for audio manipulation:

```python
# From effects.remix example
_, beat_frames = librosa.beat.beat_track(y=y, sr=sr, hop_length=512)
beat_samples = librosa.frames_to_samples(beat_frames)
intervals = librosa.util.frame(beat_samples, frame_length=2, hop_length=1).T
y_out = librosa.effects.remix(y, intervals[::-1])
```

Sources: [librosa/effects.py:514-534]()

## Performance Optimization

### Caching Strategy

The `onset_strength_multi` function is decorated with `@cache(level=30)`, enabling memoization of expensive spectrogram computations:

```python
@cache(level=30)
def onset_strength_multi(...):
    # Expensive mel spectrogram computation cached
    if S is None:
        S = np.abs(feature(y=y, sr=sr, n_fft=n_fft, hop_length=hop_length, **kwargs))
        S = core.power_to_db(S)
```

**Cache Level**: Level 30 indicates high-cost operations that benefit significantly from caching across repeated calls with identical parameters.

Sources: [librosa/onset.py:444-445]()

### Computational Efficiency

| Operation | Complexity | Optimization |
|-----------|------------|--------------|
| Mel spectrogram | O(n_fft × n_frames) | Cached at level 30 |
| Maximum filter | O(max_size × freq_bins × time) | SciPy's optimized `maximum_filter1d` |
| Spectral difference | O(freq_bins × time) | Vectorized NumPy operations |
| Peak picking | O(time × window_size) | Optimized in `util.peak_pick` |

Sources: [librosa/onset.py:444-641]()

## Common Usage Patterns

### Basic Onset Detection

```python
# Load audio
y, sr = librosa.load('audio.wav')

# Detect onsets in time
onset_times = librosa.onset.onset_detect(y=y, sr=sr, units='time')

# Or use pre-computed envelope
onset_env = librosa.onset.onset_strength(y=y, sr=sr)
onset_frames = librosa.onset.onset_detect(onset_envelope=onset_env, sr=sr)
```

Sources: [librosa/onset.py:127-152]()

### Custom Feature Extraction

```python
# Use CQT instead of mel spectrogram
C = np.abs(librosa.cqt(y=y, sr=sr))
onset_env = librosa.onset.onset_strength(
    sr=sr, 
    S=librosa.amplitude_to_db(C, ref=np.max)
)

# Use median aggregation instead of mean
onset_env = librosa.onset.onset_strength(
    y=y, sr=sr,
    aggregate=np.median,
    fmax=8000, n_mels=256
)
```

Sources: [librosa/onset.py:323-344]()

### Backtracking for Segmentation

```python
# Detect onsets
onset_frames = librosa.onset.onset_detect(y=y, sr=sr, backtrack=False)

# Backtrack to preceding minima
rms = librosa.feature.rms(S=np.abs(librosa.stft(y=y)))[0]
onset_backtracked = librosa.onset.onset_backtrack(onset_frames, rms)

# Use for slicing
onset_samples = librosa.frames_to_samples(onset_backtracked)
```

Sources: [librosa/onset.py:398-428]()

### Sub-Band Analysis

```python
# Compute onset strength across 4 frequency sub-bands
onset_subbands = librosa.onset.onset_strength_multi(
    y=y, sr=sr,
    channels=[0, 32, 64, 96, 128]  # 4 bands from mel bins
)
# Result shape: (4, n_frames)

# Detect onsets in each sub-band separately
for band_idx in range(4):
    onsets = librosa.onset.onset_detect(
        onset_envelope=onset_subbands[band_idx], 
        sr=sr
    )
```

Sources: [librosa/onset.py:544-564]()

## Parameter Tuning

### Key Parameters

| Parameter | Affects | Tuning Guidance |
|-----------|---------|-----------------|
| `lag` | Temporal sensitivity | Increase for slower onsets, decrease for rapid transients |
| `max_size` | Vibrato suppression | Increase (e.g., 3-5) to reduce pitch fluctuations |
| `delta` | Detection threshold | Increase to reduce false positives, decrease for more sensitivity |
| `pre_avg`, `post_avg` | Adaptive threshold | Adjust window size based on musical tempo |
| `wait` | Minimum onset spacing | Set based on minimum expected note duration |

### Normalization

The `normalize` parameter in `onset_detect` standardizes the onset envelope to `[0, 1]` range before peak picking:

```python
if normalize:
    onset_envelope = onset_envelope - np.min(onset_envelope, keepdims=True, axis=-1)
    onset_envelope /= np.max(onset_envelope, keepdims=True, axis=-1) + util.tiny(onset_envelope)
```

This makes peak picking parameters more consistent across different audio dynamics.

Sources: [librosa/onset.py:162-169]()

## Output Format Options

### Sparse vs Dense Representation

| Format | Parameter | Output Shape | Use Case |
|--------|-----------|--------------|----------|
| Sparse indices | `sparse=True` | `(n_onsets,)` | Default, memory efficient |
| Dense boolean | `sparse=False` | `(..., n_frames)` | Multi-channel, frame-based processing |

### Unit Conversion

```python
# Frame indices (default)
onset_frames = librosa.onset.onset_detect(y=y, sr=sr, units='frames')

# Sample indices
onset_samples = librosa.onset.onset_detect(y=y, sr=sr, units='samples')

# Time in seconds
onset_times = librosa.onset.onset_detect(y=y, sr=sr, units='time')
```

Conversion formulas:
- `samples = frames × hop_length`
- `time = frames × hop_length / sr`

Sources: [librosa/onset.py:203-211]()

## Error Handling

### Parameter Validation

The onset functions validate inputs and raise `ParameterError` for:

- Missing required input: Neither `y` nor `onset_envelope`/`S` provided
- Invalid `units` parameter: Not in `{'frames', 'samples', 'time'}`
- Non-positive `lag` or `max_size` values
- `backtrack=True` with `sparse=False` (unsupported combination)
- `aggregate=False` in `onset_strength` (use `onset_strength_multi` instead)

### Empty Detections

When no onsets are detected (onset envelope is all zeros or non-finite):

```python
if not onset_envelope.any() or not np.all(np.isfinite(onset_envelope)):
    if sparse:
        onsets = np.array([], dtype=int)  # Empty array
    else:
        onsets = np.zeros_like(onset_envelope, dtype=bool)  # All False
```

Sources: [librosa/onset.py:154-180](), [librosa/onset.py:346-349]()

---

# Page: Beat Tracking and Tempo Estimation

# Beat Tracking and Tempo Estimation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [librosa/__init__.py](librosa/__init__.py)
- [librosa/beat.py](librosa/beat.py)

</details>



This page documents the beat tracking and tempo estimation functionality in Librosa, which are used to detect rhythmic structure in audio signals. These capabilities are essential for music information retrieval (MIR) applications including rhythmic analysis, music synchronization, and structural analysis. For detection of individual note onsets, see page 5.1 (Onset Detection).

## Purpose and Functionality

Beat tracking and tempo estimation in Librosa provide complementary approaches to understanding rhythmic structure:

**Beat Tracking** automatically identifies temporal positions of musical beats using:
1. Onset strength measurement
2. Tempo estimation from onset correlations
3. Dynamic programming to locate beat events consistent with estimated tempo

**Tempo Estimation** determines the rate of the musical pulse (beats per minute) through:
1. Analysis of onset strength autocorrelation
2. Fourier tempogram analysis for time-varying tempo
3. Optional prior distributions for constraining tempo ranges

**Diagram: Beat Tracking and Tempo Estimation Pipeline**

```mermaid
flowchart TD
    A["Audio Signal"] --> B["onset.onset_strength()"]
    B --> C["Onset Envelope"]
    
    C --> D["feature.tempo()"]
    C --> E["beat.beat_track()"]
    C --> F["beat.plp()"]
    
    D --> G["Global Tempo (BPM)"]
    E --> H["Beat Positions + Tempo"]
    F --> I["Pulse Curve"]
    
    I --> J["util.localmax()"]
    J --> K["Beat Positions from PLP"]
    
    style B fill:#f9f9f9
    style D fill:#f9f9f9
    style E fill:#f9f9f9
    style F fill:#f9f9f9
```

Sources: [librosa/beat.py:1-33](), [librosa/beat.py:36-264]()

## Tempo Estimation

### Overview

Tempo estimation determines the rate of the musical pulse in beats per minute (BPM). Librosa provides the `tempo()` function (moved from `librosa.beat.tempo` to `librosa.feature.tempo` in version 0.10.0).

**Diagram: Tempo Estimation Methods**

```mermaid
flowchart TD
    A["Onset Envelope"] --> B["Autocorrelation"]
    B --> C["Peak Detection"]
    C --> D["Convert Lag to BPM"]
    D --> E["Apply Prior Distribution"]
    E --> F["Tempo Estimate"]
    
    A --> G["Fourier Tempogram"]
    G --> H["Aggregate Frequency Bins"]
    H --> I["Time-varying Tempo"]
    
    style B fill:#f9f9f9
    style G fill:#f9f9f9
```

The tempo estimation process:
1. Computes autocorrelation of onset strength envelope
2. Identifies peaks corresponding to periodic structure
3. Converts lag indices to tempo in BPM
4. Optionally applies prior distribution to bias estimates
5. Returns single global tempo or time-varying tempo estimates

Sources: [librosa/beat.py:22](), [librosa/feature/rhythm.py:1-150]()

### Function: tempo()

The `tempo()` function estimates global or time-varying tempo from onset strength:

| Parameter | Type | Description |
|-----------|------|-------------|
| `y` | `np.ndarray` or `None` | Audio time series (optional) |
| `sr` | `float` | Sampling rate (default: 22050) |
| `onset_envelope` | `np.ndarray` or `None` | Pre-computed onset strength |
| `hop_length` | `int` | Hop length for STFT (default: 512) |
| `start_bpm` | `float` | Initial tempo guess (default: 120) |
| `std_bpm` | `float` | Standard deviation for Gaussian prior (default: 1.0) |
| `ac_size` | `int` | Autocorrelation window size (default: 8.0 seconds) |
| `max_tempo` | `float` | Maximum allowed tempo (default: 320) |
| `aggregate` | `callable` or `None` | Aggregation function for multi-channel (default: `np.mean`) |
| `prior` | `scipy.stats.rv_continuous` or `None` | Prior distribution over tempo |

**Returns:**
- `tempo`: `np.ndarray` containing estimated tempo(s) in BPM

The function can return:
- Single global tempo estimate (most common)
- Multiple tempo estimates for multi-channel input
- Time-varying tempo when combined with tempogram analysis

Sources: [librosa/beat.py:31-33](), [librosa/feature/rhythm.py:20-150]()

## Beat Tracking Algorithms

Librosa provides two complementary algorithms for beat tracking: the dynamic programming method (`beat_track`) and the predominant local pulse method (`plp`).

### Dynamic Programming Beat Tracker

The `beat_track()` algorithm follows the approach developed by Daniel P.W. Ellis, which uses dynamic programming to find the most probable sequence of beats.

**Diagram: beat_track() Processing Pipeline**

```mermaid
flowchart TD
    A["Input: onset_envelope or y"] --> B["__normalize_onsets()"]
    B --> C["__beat_local_score()"]
    C --> D["__beat_track_dp()"]
    D --> E["__last_beat()"]
    E --> F["__dp_backtrack()"]
    F --> G["__trim_beats()"]
    G --> H["Output: beats"]
    
    I["tempo estimate or bpm param"] --> C
    I --> D
    
    style B fill:#f9f9f9
    style C fill:#f9f9f9
    style D fill:#f9f9f9
    style E fill:#f9f9f9
    style F fill:#f9f9f9
    style G fill:#f9f9f9
```

The algorithm stages:

1. **Onset strength normalization** (`__normalize_onsets`): Normalizes onset envelope by standard deviation
2. **Local score computation** (`__beat_local_score`): Convolves onset envelope with Gaussian window based on tempo
3. **Dynamic programming** (`__beat_track_dp`): Finds optimal beat sequence maximizing:
   - Local onset strength at beat positions
   - Consistency with estimated tempo (controlled by `tightness` parameter)
4. **Backtracking** (`__last_beat`, `__dp_backtrack`): Reconstructs beat path from DP backlinks
5. **Trimming** (`__trim_beats`): Removes leading/trailing beats with weak onset strength

Sources: [librosa/beat.py:456-507](), [librosa/beat.py:511-644]()

### Function: beat_track()

The primary function for beat detection is `beat_track()`, which handles the complete beat tracking pipeline.

**Diagram: beat_track() Parameters and Returns**

```mermaid
graph LR
    subgraph "Inputs"
        A["y: audio array"]
        B["onset_envelope: precomputed"]
        C["bpm: fixed tempo"]
        D["start_bpm: initial guess"]
        E["tightness: regularity"]
        F["prior: tempo distribution"]
    end
    
    subgraph "beat_track()"
        G["Onset Computation"]
        H["Tempo Estimation"]
        I["DP Beat Tracking"]
    end
    
    subgraph "Outputs"
        J["tempo: BPM estimate"]
        K["beats: frame/sample/time"]
    end
    
    A --> G
    B --> G
    C --> H
    D --> H
    F --> H
    E --> I
    G --> I
    H --> I
    I --> J
    I --> K
```

**Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `y` | `np.ndarray` or `None` | `None` | Audio time series (multi-channel supported) |
| `sr` | `float` | `22050` | Sampling rate |
| `onset_envelope` | `np.ndarray` or `None` | `None` | Pre-computed onset strength envelope |
| `hop_length` | `int` | `512` | Samples between successive onset values |
| `start_bpm` | `float` | `120.0` | Initial tempo guess for estimation |
| `tightness` | `float` | `100` | Beat distribution tightness around tempo |
| `trim` | `bool` | `True` | Remove leading/trailing beats with weak onsets |
| `bpm` | `float` or `np.ndarray` or `None` | `None` | Fixed tempo (bypasses estimation) |
| `prior` | `scipy.stats.rv_continuous` or `None` | `None` | Prior distribution over tempo |
| `units` | `str` | `'frames'` | Output units: 'frames', 'samples', or 'time' |
| `sparse` | `bool` | `True` | Return format (indices vs. boolean array) |

**Returns:**

| Return Value | Type | Description |
|--------------|------|-------------|
| `tempo` | `float` or `np.ndarray` | Estimated tempo in BPM (per channel for multi-channel) |
| `beats` | `np.ndarray` | Beat positions in specified units (sparse) or boolean array (dense) |

**Key Parameter Details:**

- **`tightness`**: Higher values (e.g., 400) enforce strict tempo adherence; lower values (e.g., 10) allow more tempo variation
- **`bpm`**: Can be scalar (global tempo), per-channel array, or time-varying array matching onset envelope shape
- **`sparse`**: When `True` (default), returns indices of beat frames; when `False`, returns boolean array (required for multi-channel)
- **`prior`**: Scipy continuous distribution (e.g., `scipy.stats.lognorm`) to bias tempo estimates

Sources: [librosa/beat.py:36-112](), [librosa/beat.py:114-264]()

### Function: plp()

The `plp()` function (Predominant Local Pulse) provides an alternative beat tracking approach based on frequency-domain analysis.

**Diagram: plp() Algorithm Flow**

```mermaid
flowchart TD
    A["onset_envelope"] --> B["fourier_tempogram()"]
    B --> C["Filter by tempo_min/tempo_max"]
    C --> D["Apply prior distribution"]
    D --> E["Discard below peak magnitude"]
    E --> F["Normalize to phase only"]
    F --> G["istft() to reconstruct"]
    G --> H["Clip to positive values"]
    H --> I["Normalize pulse curve"]
    
    J["tempo_frequencies"] --> C
    K["prior.logpdf()"] --> D
    
    style B fill:#f9f9f9
    style G fill:#f9f9f9
```

**PLP Method Characteristics:**

Unlike `beat_track()`:
- Analyzes onset envelope in frequency domain via Fourier tempogram
- Finds locally stable tempo for each frame (time-varying)
- Synthesizes local half-waves coinciding with rhythmic events
- Returns continuous pulse curve (not discrete beat positions)
- Better handles tempo variations and streaming applications
- Does not require entire signal for prediction

**Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `y` | `np.ndarray` or `None` | `None` | Audio time series (multi-channel supported) |
| `sr` | `float` | `22050` | Sampling rate |
| `onset_envelope` | `np.ndarray` or `None` | `None` | Pre-computed onset strength |
| `hop_length` | `int` | `512` | Samples between onset values |
| `win_length` | `int` | `384` | Frames for tempogram analysis (~8.9s at default) |
| `tempo_min` | `float` or `None` | `30` | Minimum permissible tempo (BPM) |
| `tempo_max` | `float` or `None` | `300` | Maximum permissible tempo (BPM) |
| `prior` | `scipy.stats.rv_continuous` or `None` | `None` | Prior distribution over tempo |

**Returns:**
- `pulse`: `np.ndarray` with shape matching input, where local maxima correspond to beat positions

**Extracting Beat Positions from PLP:**

```python
# Get pulse curve
pulse = librosa.beat.plp(onset_envelope=onset_env, sr=sr)

# Extract beats as local maxima
beats_plp = np.flatnonzero(librosa.util.localmax(pulse))
```

Sources: [librosa/beat.py:267-323](), [librosa/beat.py:325-453]()

## Implementation Details

### Dynamic Programming Core

The `__beat_track_dp()` function implements the core dynamic programming algorithm using Numba's `guvectorize` for performance.

**Diagram: Dynamic Programming State Transitions**

```mermaid
flowchart LR
    A["Beat at frame i-2*fpb"] --> B["Beat at frame i-fpb"]
    B --> C["Beat at frame i"]
    
    D["cumscore[loc]"] --> E["Transition Score"]
    E --> F["cumscore[i]"]
    
    G["localscore[i]"] --> F
    H["tightness penalty"] --> E
    
    style D fill:#f9f9f9
    style E fill:#f9f9f9
    style F fill:#f9f9f9
```

**DP Scoring Formula:**

For each frame `i`, the algorithm searches backward to find the best predecessor beat position:

```
score = cumscore[loc] - tightness * (log(i - loc) - log(frames_per_beat))^2
cumscore[i] = localscore[i] + max(score)
```

Where:
- `localscore[i]`: Smoothed onset strength at frame `i`
- `cumscore[loc]`: Cumulative score at predecessor frame `loc`
- `tightness`: Penalty weight for deviations from expected tempo
- `frames_per_beat`: Expected beat interval in frames

The penalty term enforces temporal regularity while allowing flexibility.

Sources: [librosa/beat.py:558-607]()

### Time-Varying Tempo Support

The beat tracker supports both constant and time-varying tempo through conditional logic in `__beat_local_score()` and `__beat_track_dp()`:

**Constant Tempo Mode:**
- Single tempo value (`bpm.shape[-1] == 1`)
- Uses fixed Gaussian window for local score computation
- Efficient convolution-based implementation

**Time-Varying Tempo Mode:**
- Per-frame tempo values (`bpm.shape[-1] == onset_envelope.shape[-1]`)
- Adaptive window size based on local tempo
- Useful for ritardando, accelerando, rubato

**Diagram: Time-Varying Tempo Handling**

```mermaid
flowchart TD
    A["bpm parameter"] --> B{"Shape check"}
    B -->|"scalar or shape=(1,)"| C["Static Tempo"]
    B -->|"shape=(n_frames,)"| D["Time-varying Tempo"]
    
    C --> E["Fixed window convolution"]
    D --> F["Adaptive window per frame"]
    
    E --> G["__beat_local_score()"]
    F --> G
    
    G --> H["localscore array"]
    
    style B fill:#f9f9f9
    style G fill:#f9f9f9
```

Sources: [librosa/beat.py:517-555](), [librosa/beat.py:575-590]()

### Numba Optimization

All core helper functions use Numba's `@guvectorize` decorator for high-performance execution:

| Function | Signature | Purpose |
|----------|-----------|---------|
| `__beat_local_score` | `(t),(n)->(t)` | Compute smoothed onset strength |
| `__beat_track_dp` | `(t),(n),()->(t),(t)` | Run DP algorithm, return backlinks and scores |
| `__trim_beats` | `(t),(t),()->(t)` | Remove weak leading/trailing beats |
| `__last_beat_selector` | `(t),(t),()->()` | Find final beat position |
| `__dp_backtrack` | `(t),()->(t)` | Reconstruct beat path from backlinks |

The `guvectorize` decorator enables:
- Automatic multi-threading across channels
- Type specialization for float32/float64
- Near-C performance for inner loops

Sources: [librosa/beat.py:517-700]()

## Usage Examples

### Basic Tempo Estimation

```python
# Estimate tempo from audio
import librosa
y, sr = librosa.load('audio.wav')
tempo = librosa.feature.tempo(y=y, sr=sr)
print(f"Estimated tempo: {tempo[0]:.2f} BPM")
```

### Basic Beat Tracking

```python
# Track beats with automatic tempo estimation
y, sr = librosa.load('audio.wav')
tempo, beats = librosa.beat.beat_track(y=y, sr=sr)

# Convert to time
beat_times = librosa.frames_to_time(beats, sr=sr)
```

### Using Pre-computed Onset Envelope

```python
# Compute onset envelope once, use for both tempo and beats
y, sr = librosa.load('audio.wav')
onset_env = librosa.onset.onset_strength(y=y, sr=sr, aggregate=np.median)

# Estimate tempo
tempo = librosa.feature.tempo(onset_envelope=onset_env, sr=sr)

# Track beats with known tempo
tempo_val, beats = librosa.beat.beat_track(
    onset_envelope=onset_env, 
    sr=sr,
    bpm=tempo[0]  # Use estimated tempo
)
```

### Using PLP for Variable Tempo

```python
# Better for music with tempo changes
y, sr = librosa.load('audio.wav')
onset_env = librosa.onset.onset_strength(y=y, sr=sr)

# Get pulse curve
pulse = librosa.beat.plp(onset_envelope=onset_env, sr=sr)

# Extract beat positions from local maxima
beats_plp = np.flatnonzero(librosa.util.localmax(pulse))
beat_times = librosa.frames_to_time(beats_plp, sr=sr)
```

### Dense (Boolean Array) Output

```python
# Get beats as boolean array (required for multi-channel)
y, sr = librosa.load('audio.wav')
tempo, beats_dense = librosa.beat.beat_track(y=y, sr=sr, sparse=False)

# beats_dense[i] is True if there's a beat at frame i
beat_frames = np.where(beats_dense)[0]
```

### Custom Tempo Prior

```python
# Use log-normal prior centered at 120 BPM
import scipy.stats

prior = scipy.stats.lognorm(loc=np.log(120), scale=120, s=1)
tempo, beats = librosa.beat.beat_track(
    y=y, sr=sr, 
    prior=prior
)
```

Sources: [librosa/beat.py:148-210](), [librosa/beat.py:343-399]()

## Multi-channel Support

All beat tracking and tempo functions support multi-channel audio through NumPy broadcasting and Numba's `guvectorize`:

**Diagram: Multi-channel Processing Flow**

```mermaid
flowchart TD
    A["Multi-channel Audio"] --> B["onset.onset_strength()"]
    B --> C["Multi-channel Onset Envelope"]
    
    C --> D["feature.tempo()"]
    D --> E["Per-channel Tempo Estimates"]
    
    C --> F["beat.beat_track(sparse=False)"]
    F --> G["Per-channel Beat Arrays"]
    
    C --> H["beat.plp()"]
    H --> I["Per-channel Pulse Curves"]
    
    style B fill:#f9f9f9
    style D fill:#f9f9f9
    style F fill:#f9f9f9
    style H fill:#f9f9f9
```

**Key Requirements:**

| Function | Multi-channel Input | Output Shape |
|----------|-------------------|--------------|
| `tempo()` | Supported | `(..., n_channels)` tempo array |
| `beat_track()` | Requires `sparse=False` | `tempo: (..., n_channels)`, `beats: (..., n_frames)` boolean |
| `plp()` | Supported | `(..., n_frames)` pulse curves |

**Example:**

```python
# Multi-channel beat tracking
y_stereo, sr = librosa.load('audio.wav', mono=False)
onset_env = librosa.onset.onset_strength(y=y_stereo, sr=sr)

# Returns per-channel tempo and beat arrays
tempo, beats = librosa.beat.beat_track(
    onset_envelope=onset_env, 
    sr=sr, 
    sparse=False  # Required for multi-channel
)

# tempo.shape: (2,) for stereo
# beats.shape: (2, n_frames) for stereo
```

The `guvectorize` decorators automatically parallelize across channels, processing each channel independently.

Sources: [librosa/beat.py:221-232](), [librosa/beat.py:517-700]()

## Performance and Accuracy Considerations

### Computational Complexity

| Component | Time Complexity | Space Complexity | Notes |
|-----------|----------------|-----------------|-------|
| `tempo()` | O(n) | O(n) | Autocorrelation-based |
| `beat_track()` DP | O(n * w) | O(n) | w = beat search window |
| `beat_local_score()` | O(n * k) | O(n) | k = convolution window |
| `plp()` | O(n * log(n)) | O(n * w) | FFT-based tempogram |

Where n = number of frames.

### Performance Optimization

**Numba JIT Compilation:**
- First call triggers compilation (slower)
- Subsequent calls use cached compiled code
- Set `cache=True` in decorators for persistent caching

**Memory Efficiency:**
- Use `sparse=True` for beat output (default) - returns indices only
- For very long audio, process in segments with overlap

**Speed Recommendations:**
- Pre-compute onset envelope once for multiple analyses
- Use `plp()` for streaming or online beat tracking
- Disable `trim=True` if leading/trailing beat accuracy not critical

Sources: [librosa/beat.py:456-507](), [librosa/beat.py:517-700]()

### Accuracy Factors

**Beat Tracking Accuracy Depends On:**

1. **Rhythm Clarity**: Clear percussive onsets improve tracking
2. **Tempo Stability**: Constant tempo favors `beat_track()`, varying tempo favors `plp()`
3. **Parameter Tuning**:
   - `tightness`: 100 (default) balances regularity vs. flexibility
   - `start_bpm`: Should be within ±20 BPM of actual tempo
   - `prior`: Use genre-appropriate tempo priors

**Common Failure Modes:**

| Scenario | Issue | Mitigation |
|----------|-------|------------|
| Rubato passages | DP assumes constant tempo | Use `plp()` or time-varying `bpm` |
| Weak onsets | Poor onset detection | Tune onset detection parameters |
| Syncopation | Beats on off-beats | Adjust `tightness`, check onset aggregation |
| Polyrhythms | Multiple periodicities | Use multi-channel with different aggregations |

**Validation Approaches:**

```python
# Visualize beat tracking results
import matplotlib.pyplot as plt
import librosa.display

fig, ax = plt.subplots(nrows=2, sharex=True)
times = librosa.times_like(onset_env, sr=sr)

# Plot spectrogram
M = librosa.feature.melspectrogram(y=y, sr=sr)
librosa.display.specshow(librosa.power_to_db(M), 
                        y_axis='mel', x_axis='time', ax=ax[0])

# Plot onset strength with beats
ax[1].plot(times, onset_env)
ax[1].vlines(times[beats], 0, 1, color='r', alpha=0.5)
```

Sources: [librosa/beat.py:36-264](), [librosa/beat.py:267-453]()

## Integration with Other Components

Beat tracking and tempo estimation integrate with other Librosa components for comprehensive rhythm analysis.

**Diagram: Component Dependencies**

```mermaid
flowchart TD
    subgraph "Input Processing"
        A["core.load()"]
        B["core.resample()"]
    end
    
    subgraph "Onset Analysis"
        C["onset.onset_strength()"]
        D["onset.onset_detect()"]
    end
    
    subgraph "Beat & Tempo Module"
        E["beat.beat_track()"]
        F["beat.plp()"]
        G["feature.tempo()"]
        H["feature.fourier_tempogram()"]
    end
    
    subgraph "Rhythm Features"
        I["feature.tempogram()"]
        J["feature.tempogram_ratio()"]
    end
    
    subgraph "Structural Analysis"
        K["segment.recurrence_matrix()"]
        L["segment.agglomerative()"]
    end
    
    A --> B
    B --> C
    C --> E
    C --> F
    C --> G
    C --> H
    
    H --> F
    E --> I
    G --> I
    I --> J
    
    C --> K
    E --> K
    K --> L
    
    style C fill:#f9f9f9
    style E fill:#f9f9f9
    style F fill:#f9f9f9
    style G fill:#f9f9f9
    style H fill:#f9f9f9
```

**Common Integration Patterns:**

1. **Onset → Tempo → Beats**: Standard pipeline
2. **Beats → Tempogram**: Analyze rhythm patterns
3. **Beats → Segmentation**: Find structural boundaries
4. **PLP → Downbeat Detection**: Refine beat positions

**Related Functions:**

| Module | Function | Relationship |
|--------|----------|--------------|
| `onset` | `onset_strength()` | Provides input to all beat/tempo functions |
| `feature` | `fourier_tempogram()` | Used internally by `plp()` |
| `feature` | `tempogram()` | Analyzes onset periodicity at different lags |
| `segment` | `recurrence_matrix()` | Uses beat-synchronous features |
| `util` | `sync()` | Aggregates features at beat positions |
| `util` | `localmax()` | Extracts beat positions from PLP |

Sources: [librosa/beat.py:18-27](), [librosa/onset.py:1-300](), [librosa/segment.py:1-400]()

## Limitations and Best Practices

1. **Beat tracking may fail** when:
   - Rhythms are highly complex or irregular
   - The audio has poor rhythmic definition
   - There are significant tempo variations (use `plp()` in this case)

2. **Recommended practices**:
   - Pre-process noisy audio before beat tracking
   - Experiment with different values of `start_bpm` and `tightness`
   - For music with changing tempo, use `plp()` instead of `beat_track()`
   - Validate results through visualization or auditory feedback

Sources: [librosa/beat.py:267-320]()

---

# Page: Structural Analysis and Decomposition

# Structural Analysis and Decomposition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [librosa/decompose.py](librosa/decompose.py)
- [librosa/segment.py](librosa/segment.py)
- [tests/test_decompose.py](tests/test_decompose.py)
- [tests/test_met_features.py](tests/test_met_features.py)
- [tests/test_segment.py](tests/test_segment.py)

</details>



This page documents librosa's capabilities for analyzing musical structure through similarity analysis and decomposing audio signals into component parts. These methods enable the identification of repetitive sections, segmentation of audio into meaningful units, and separation of harmonic and percussive content.

**Scope**: This page covers the `librosa.segment` and `librosa.decompose` modules. For beat tracking and onset detection that often precede structural analysis, see [Onset and Beat Analysis](#5). For feature extraction that provides input to these methods, see [Feature Extraction](#4).

## System Overview

The structural analysis and decomposition system consists of two primary modules that work together to analyze and separate audio content:

```mermaid
graph TB
    subgraph "Input Features"
        Chroma["Chroma Features<br/>librosa.feature.chroma_*"]
        MFCC["MFCCs<br/>librosa.feature.mfcc"]
        Spectral["Spectral Features<br/>librosa.feature.spectral_*"]
        STFT["STFT Matrix<br/>librosa.stft"]
    end
    
    subgraph "librosa.segment Module"
        RecMat["recurrence_matrix()<br/>Self-similarity analysis"]
        CrossSim["cross_similarity()<br/>Compare sequences"]
        LagDom["recurrence_to_lag()<br/>lag_to_recurrence()<br/>Time-lag transforms"]
        PathEnh["path_enhance()<br/>Diagonal enhancement"]
        Cluster["agglomerative()<br/>Temporal clustering"]
        SubSeg["subsegment()<br/>Segment subdivision"]
    end
    
    subgraph "librosa.decompose Module"
        HPSS["hpss()<br/>Harmonic-percussive separation"]
        Decomp["decompose()<br/>NMF/matrix factorization"]
        NNFilt["nn_filter()<br/>Nearest-neighbor filtering"]
    end
    
    subgraph "Analysis Outputs"
        Boundaries["Segment Boundaries<br/>Frame indices"]
        Components["Signal Components<br/>H, P, or basis matrices"]
        SimilarityMat["Similarity Matrices<br/>Recurrence/affinity"]
    end
    
    Chroma --> RecMat
    MFCC --> RecMat
    Spectral --> RecMat
    Chroma --> CrossSim
    MFCC --> CrossSim
    
    RecMat --> LagDom
    RecMat --> PathEnh
    RecMat --> NNFilt
    RecMat --> Cluster
    CrossSim --> Cluster
    
    PathEnh --> Cluster
    Cluster --> SubSeg
    
    STFT --> HPSS
    STFT --> Decomp
    Spectral --> Decomp
    
    RecMat --> NNFilt
    
    RecMat --> SimilarityMat
    CrossSim --> SimilarityMat
    Cluster --> Boundaries
    SubSeg --> Boundaries
    HPSS --> Components
    Decomp --> Components
```

**Sources**: [librosa/segment.py:1-57](), [librosa/decompose.py:1-29]()

## Recurrence and Self-Similarity Analysis

The `recurrence_matrix()` function forms the foundation of structural analysis by computing a self-similarity matrix that reveals repetitive patterns in audio.

### Core Functionality

```mermaid
graph LR
    subgraph "Input Processing"
        Data["data<br/>[d, n] feature matrix"]
        Flatten["Flatten leading dims<br/>to [t, -1]"]
    end
    
    subgraph "Nearest Neighbor Search"
        KNN["sklearn.neighbors<br/>NearestNeighbors"]
        KGraph["kneighbors_graph()<br/>Build adjacency"]
    end
    
    subgraph "Post-Processing"
        Diagonal["Remove diagonal<br/>width parameter"]
        Topk["Retain top-k<br/>per frame"]
        Symmetry["Apply sym=True<br/>mutual nearest neighbors"]
    end
    
    subgraph "Output Modes"
        Connectivity["mode='connectivity'<br/>Binary matrix"]
        Distance["mode='distance'<br/>Distance values"]
        Affinity["mode='affinity'<br/>exp(-dist/bandwidth)"]
    end
    
    Data --> Flatten
    Flatten --> KNN
    KNN --> KGraph
    KGraph --> Diagonal
    Diagonal --> Topk
    Topk --> Symmetry
    Symmetry --> Connectivity
    Symmetry --> Distance
    Symmetry --> Affinity
```

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `k` | Number of nearest neighbors | `2 * ceil(sqrt(t - 2*width + 1))` |
| `width` | Diagonal suppression band | `1` |
| `metric` | Distance metric | `'euclidean'` |
| `sym` | Enforce mutual nearest neighbors | `False` |
| `sparse` | Return sparse matrix | `False` |
| `mode` | Output type | `'connectivity'` |
| `bandwidth` | Affinity kernel bandwidth | `'med_k_scalar'` |
| `self` | Include self-loops | `False` |

**Sources**: [librosa/segment.py:383-689](), [tests/test_segment.py:148-191]()

### Bandwidth Estimation Strategies

When `mode='affinity'`, the `bandwidth` parameter controls the affinity kernel. Multiple automatic estimation strategies are supported:

```mermaid
graph TB
    Input["Distance Matrix<br/>from k-NN search"]
    
    subgraph "Bandwidth Modes"
        MedK["'med_k_scalar'<br/>Median of k-th distances<br/>scalar value"]
        MeanK["'mean_k'<br/>Arithmetic mean per pair<br/>(d_i^k + d_j^k) / 2"]
        GMeanK["'gmean_k'<br/>Geometric mean per pair<br/>sqrt(d_i^k * d_j^k)"]
        MeanKAvg["'mean_k_avg'<br/>Mean of avg k distances"]
        GMeanKAvg["'gmean_k_avg'<br/>Geometric mean of avg k distances"]
        MeanKPair["'mean_k_avg_and_pair'<br/>Include pairwise distance"]
        Custom["ndarray or float<br/>User-provided bandwidth"]
    end
    
    Output["Affinity Values<br/>exp(-distance / bandwidth)"]
    
    Input --> MedK
    Input --> MeanK
    Input --> GMeanK
    Input --> MeanKAvg
    Input --> GMeanKAvg
    Input --> MeanKPair
    Input --> Custom
    
    MedK --> Output
    MeanK --> Output
    GMeanK --> Output
    MeanKAvg --> Output
    GMeanKAvg --> Output
    MeanKPair --> Output
    Custom --> Output
```

**Sources**: [librosa/segment.py:459-500](), [librosa/segment.py:1101-1213]()

### Multi-Channel Support

Both `recurrence_matrix()` and `cross_similarity()` support multi-channel inputs by automatically flattening leading dimensions:

```python
# Input: (channels, features, time)
data.shape == (2, 10, 100)

# Automatically reshaped to: (time, channels * features)
# Internal shape: (100, 20)
```

**Sources**: [librosa/segment.py:418-424](), [librosa/segment.py:257-273](), [tests/test_segment.py:301-312]()

## Cross-Similarity Analysis

The `cross_similarity()` function computes similarity between two different sequences, useful for comparing sections or matching query patterns:

```mermaid
graph TB
    subgraph "Input Sequences"
        DataRef["data_ref<br/>[d, n_ref]"]
        Data["data<br/>[d, n]"]
    end
    
    subgraph "Processing"
        Reshape["Reshape to<br/>[n_ref, -1] and [n, -1]"]
        FitKNN["Fit k-NN on data_ref"]
        Query["Query with data"]
        BuildGraph["Build k-NN graph<br/>n_ref x n"]
    end
    
    subgraph "Output Options"
        SparseMat["sparse=True<br/>scipy.sparse.csc_matrix"]
        DenseMat["sparse=False<br/>np.ndarray"]
        FullMat["full=True<br/>Complete distance/affinity"]
    end
    
    DataRef --> Reshape
    Data --> Reshape
    Reshape --> FitKNN
    FitKNN --> Query
    Query --> BuildGraph
    BuildGraph --> SparseMat
    BuildGraph --> DenseMat
    BuildGraph --> FullMat
```

**Key Difference from Recurrence**: `cross_similarity()` produces a non-square matrix `[n_ref, n]` where rows correspond to reference sequence frames and columns to comparison sequence frames.

**Sources**: [librosa/segment.py:90-344](), [tests/test_segment.py:27-44]()

## Time-Lag Domain Analysis

The time-lag domain transformation reveals diagonal structures in recurrence matrices as horizontal patterns, enabling detection of section changes:

### Transformation Pipeline

```mermaid
graph LR
    subgraph "Time-Time Domain"
        Rec["Recurrence Matrix<br/>[n, n]<br/>rec[i,j] = similarity"]
    end
    
    subgraph "Shear Transform"
        ShearOp["util.shear(factor=-1)<br/>Diagonal to horizontal"]
        Pad["Optional zero-padding<br/>pad=True adds n zeros"]
    end
    
    subgraph "Time-Lag Domain"
        Lag["Lag Matrix<br/>[2n, n] or [n, n]<br/>lag[i,j] = rec[i+j, j]"]
    end
    
    subgraph "Inverse Transform"
        UnShear["util.shear(factor=+1)<br/>Horizontal to diagonal"]
        Unpad["Extract [n, n] slice"]
    end
    
    Rec --> ShearOp
    ShearOp --> Pad
    Pad --> Lag
    Lag --> UnShear
    UnShear --> Unpad
    Unpad --> Rec
```

**Purpose**: Diagonal structures in recurrence matrices (repeated sections) become horizontal bands in the lag domain, which can be filtered using standard image processing techniques.

**Sources**: [librosa/segment.py:697-800](), [librosa/segment.py:803-878]()

### Filtering in Time-Lag Space

The `timelag_filter()` decorator automates the conversion pipeline for applying filters:

```python
# Typical usage
from scipy.ndimage import median_filter

diagonal_median = librosa.segment.timelag_filter(median_filter)
rec_filtered = diagonal_median(rec, size=(1, 31), mode='mirror')
```

This is equivalent to:
```python
lag = librosa.segment.recurrence_to_lag(rec)
lag_filtered = median_filter(lag, size=(1, 31), mode='mirror')
rec_filtered = librosa.segment.lag_to_recurrence(lag_filtered)
```

**Sources**: [librosa/segment.py:884-961](), [tests/test_segment.py:456-468]()

## Path Enhancement

The `path_enhance()` function enhances diagonal structures in recurrence matrices using multi-scale filtering:

```mermaid
graph TB
    subgraph "Input"
        R["Recurrence Matrix R"]
    end
    
    subgraph "Multi-Scale Filtering"
        Filters["Generate n_filters<br/>diagonal filters<br/>at different scales"]
        Apply["Apply each filter<br/>via scipy.ndimage"]
        Ratios["Filter ratios from<br/>min_ratio to max_ratio"]
    end
    
    subgraph "Processing Options"
        ZeroMean["zero_mean=True<br/>Subtract mean"]
        Clip["clip=True<br/>Clamp negatives to 0"]
    end
    
    subgraph "Output"
        Enhanced["Enhanced Matrix<br/>Diagonal paths emphasized"]
    end
    
    R --> Filters
    Filters --> Ratios
    Ratios --> Apply
    Apply --> ZeroMean
    ZeroMean --> Clip
    Clip --> Enhanced
```

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `n` | Window size for filter | Required |
| `n_filters` | Number of diagonal filters | `1` |
| `window` | Window function ('hann', 'rect') | `'hann'` |
| `max_ratio` | Maximum filter slope | `1.0` |
| `min_ratio` | Minimum filter slope | `None` |
| `zero_mean` | Subtract mean before filtering | `False` |
| `clip` | Clamp negative values | `False` |

**Sources**: [librosa/segment.py:1217-1433](), [tests/test_segment.py:525-560]()

## Temporal Clustering and Segmentation

### Agglomerative Clustering

The `agglomerative()` function performs constrained hierarchical clustering to detect segment boundaries:

```mermaid
graph TB
    subgraph "Input"
        Data["Feature Matrix<br/>[d, n]"]
        RecMat["Or pre-computed<br/>recurrence matrix"]
    end
    
    subgraph "Clustering Process"
        Compute["Compute recurrence<br/>if not provided"]
        Conn["Build connectivity<br/>constraint graph"]
        SKLearn["sklearn.cluster<br/>AgglomerativeClustering"]
        Merge["Hierarchical merging<br/>with constraints"]
    end
    
    subgraph "Boundary Detection"
        Labels["Cluster labels<br/>per frame"]
        Changes["Detect label changes<br/>np.flatnonzero(diff)"]
        Bound["Boundary indices<br/>frame positions"]
    end
    
    Data --> Compute
    RecMat --> Conn
    Compute --> Conn
    Conn --> SKLearn
    SKLearn --> Merge
    Merge --> Labels
    Labels --> Changes
    Changes --> Bound
```

**Sources**: [librosa/segment.py:1045-1215](), [tests/test_segment.py:577-613]()

### Subsegmentation

The `subsegment()` function subdivides existing segments using constrained clustering:

```mermaid
graph TB
    Input["Input Boundaries<br/>Beat or segment frames"]
    
    subgraph "For Each Interval"
        Extract["Extract data slice<br/>between boundaries"]
        Check["Check n_frames"]
        Cluster["Cluster into<br/>n_segments parts"]
        Fallback["If too few frames<br/>split per-frame"]
    end
    
    Output["Refined Boundaries<br/>Sub-segment positions"]
    
    Input --> Extract
    Extract --> Check
    Check --> Cluster
    Check --> Fallback
    Cluster --> Output
    Fallback --> Output
```

**Use Case**: Given beat boundaries, further subdivide each beat into sub-beats based on feature clustering.

**Sources**: [librosa/segment.py:964-1042](), [tests/test_segment.py:488-515]()

## Matrix Decomposition

The `decompose()` function provides a unified interface for matrix factorization methods, with Non-negative Matrix Factorization (NMF) as the default:

### Decomposition Architecture

```mermaid
graph TB
    subgraph "Input"
        S["Spectrogram S<br/>[n_features, n_samples]"]
        Multi["Multi-channel support<br/>Flattens leading dims"]
    end
    
    subgraph "Transformer Selection"
        Default["transformer=None<br/>Uses sklearn.decomposition.NMF"]
        Custom["Custom transformer<br/>Any sklearn-compatible object"]
    end
    
    subgraph "Decomposition"
        Transpose["Transpose to [n_samples, n_features]<br/>sklearn convention"]
        FitTrans["fit_transform() or transform()<br/>Controlled by fit parameter"]
        Extract["Extract components_ and activations"]
    end
    
    subgraph "Post-Processing"
        Reshape["Reshape components<br/>Restore original dims"]
        Sort["Optional sorting<br/>By peak frequency"]
    end
    
    subgraph "Output"
        Components["components<br/>[n_features, n_components]"]
        Activations["activations<br/>[n_components, n_samples]"]
        Approx["S ≈ components @ activations"]
    end
    
    S --> Multi
    Multi --> Default
    Multi --> Custom
    Default --> Transpose
    Custom --> Transpose
    Transpose --> FitTrans
    FitTrans --> Extract
    Extract --> Reshape
    Reshape --> Sort
    Sort --> Components
    Sort --> Activations
    Components --> Approx
    Activations --> Approx
```

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `n_components` | Number of basis components | `n_features` |
| `transformer` | Decomposition object | `None` (uses NMF) |
| `sort` | Sort by peak frequency | `False` |
| `fit` | Fit or use pre-trained | `True` |
| `**kwargs` | Passed to NMF constructor | - |

**Sources**: [librosa/decompose.py:32-207](), [tests/test_decompose.py:24-100]()

### Using Custom Transformers

Any sklearn-compatible decomposition object can be used:

```python
import sklearn.decomposition

# Dictionary learning
T = sklearn.decomposition.MiniBatchDictionaryLearning(n_components=16)
comps, acts = librosa.decompose.decompose(S, transformer=T)

# PCA (components may be negative)
T = sklearn.decomposition.PCA(n_components=10)
comps, acts = librosa.decompose.decompose(S, transformer=T)
```

**Sources**: [tests/test_decompose.py:33-41](), [tests/test_decompose.py:44-60]()

## Harmonic-Percussive Source Separation (HPSS)

HPSS separates spectrograms into harmonic and percussive components using median filtering:

### Algorithm Overview

```mermaid
graph TB
    subgraph "Input Processing"
        Input["Input S<br/>Real or complex"]
        MagPhase["Extract magnitude<br/>and phase if complex"]
    end
    
    subgraph "Median Filtering"
        HarmFilter["Horizontal median filter<br/>size=(1, kernel_harm)<br/>Enhances horizontal lines"]
        PercFilter["Vertical median filter<br/>size=(kernel_perc, 1)<br/>Enhances vertical lines"]
    end
    
    subgraph "Soft Masking"
        HarmMask["mask_H = softmask()<br/>harm vs perc*margin_harm"]
        PercMask["mask_P = softmask()<br/>perc vs harm*margin_perc"]
        Power["Wiener filter exponent<br/>power parameter"]
    end
    
    subgraph "Output"
        Harmonic["Harmonic: S * mask_H * phase"]
        Percussive["Percussive: S * mask_P * phase"]
        Residual["Residual: S - H - P<br/>if margin > 1"]
    end
    
    Input --> MagPhase
    MagPhase --> HarmFilter
    MagPhase --> PercFilter
    HarmFilter --> HarmMask
    PercFilter --> PercMask
    HarmMask --> Power
    PercMask --> Power
    Power --> Harmonic
    Power --> Percussive
    Harmonic --> Residual
    Percussive --> Residual
```

**Key Principles**:
- **Harmonic content**: Tends to persist horizontally (constant frequency over time)
- **Percussive content**: Tends to be localized vertically (broadband transients)
- **Median filtering**: Enhances these characteristic patterns
- **Soft masking**: Allocates energy proportionally rather than binary assignment

**Sources**: [librosa/decompose.py:210-408]()

### HPSS Parameters

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `kernel_size` | Median filter widths `(harm, perc)` | `31` (both) |
| `power` | Wiener filter exponent | `2.0` |
| `mask` | Return masks instead of components | `False` |
| `margin` | Separation margins `(harm, perc)` | `1.0` (both) |

**Margin Effects**:
- `margin = 1.0`: Hard separation, `H + P = S`
- `margin > 1.0`: Soft separation, `H + P < S`, creates residual `R = S - H - P`
- Larger margins increase separation but lose more energy

**Sources**: [librosa/decompose.py:244-353](), [tests/test_decompose.py:119-143]()

## Nearest-Neighbor Filtering

The `nn_filter()` function denoises spectrograms by aggregating similar frames:

### Filtering Pipeline

```mermaid
graph TB
    subgraph "Input"
        S["Input Data S<br/>[d, n]"]
        RecOpt["Optional recurrence<br/>matrix"]
    end
    
    subgraph "Recurrence Computation"
        ComputeRec["Compute if not provided<br/>recurrence_matrix(S)"]
        Sparse["Force sparse format<br/>scipy.sparse.csc_matrix"]
    end
    
    subgraph "Aggregation"
        Extract["For each frame i<br/>Extract neighbors j from rec[i]"]
        Aggregate["Apply aggregate function<br/>np.mean or np.median"]
        Weighted["If aggregate=np.average<br/>Use rec values as weights"]
    end
    
    subgraph "Output"
        Filtered["S_filtered<br/>Denoised data"]
    end
    
    S --> ComputeRec
    RecOpt --> Sparse
    ComputeRec --> Sparse
    Sparse --> Extract
    Extract --> Aggregate
    Extract --> Weighted
    Aggregate --> Filtered
    Weighted --> Filtered
```

**Aggregation Strategies**:

| Function | Effect | Use Case |
|----------|--------|----------|
| `np.mean` | Average neighbors equally | Default smoothing |
| `np.median` | Robust to outliers | Sparse denoising (REPET-SIM) |
| `np.average` | Weighted by affinity | Non-local means |

**Sources**: [librosa/decompose.py:411-597](), [tests/test_decompose.py:150-245]()

### Non-Local Means Implementation

For non-local means denoising, provide an affinity matrix and use weighted averaging:

```python
# Compute affinity recurrence matrix
rec = librosa.segment.recurrence_matrix(S, mode='affinity', 
                                        metric='cosine', sparse=True)

# Apply weighted averaging
S_nlm = librosa.decompose.nn_filter(S, rec=rec, aggregate=np.average)
```

**Sources**: [tests/test_decompose.py:231-244]()

## Common Workflows

### Structure Analysis Workflow

```mermaid
graph TB
    Audio["Load Audio<br/>librosa.load()"]
    
    subgraph "Feature Extraction"
        Chroma["Compute Chroma<br/>librosa.feature.chroma_cqt()"]
        Stack["Time-delay embedding<br/>librosa.feature.stack_memory()"]
    end
    
    subgraph "Similarity Analysis"
        Rec["Recurrence matrix<br/>segment.recurrence_matrix()"]
        Enhance["Path enhancement<br/>segment.path_enhance()"]
        Lag["Convert to lag domain<br/>segment.recurrence_to_lag()"]
    end
    
    subgraph "Segmentation"
        Cluster["Agglomerative clustering<br/>segment.agglomerative()"]
        Boundaries["Extract boundaries"]
    end
    
    Audio --> Chroma
    Chroma --> Stack
    Stack --> Rec
    Rec --> Enhance
    Enhance --> Lag
    Lag --> Cluster
    Cluster --> Boundaries
```

**Sources**: [tests/test_segment.py:470-486](), [librosa/segment.py:217-256]()

### Source Separation Workflow

```mermaid
graph TB
    Audio["Load Audio<br/>librosa.load()"]
    STFT["Compute STFT<br/>librosa.stft()"]
    
    subgraph "HPSS Separation"
        Separate["Separate components<br/>decompose.hpss()"]
        Harmonic["Harmonic component"]
        Percussive["Percussive component"]
    end
    
    subgraph "Reconstruction"
        ISTFTH["Inverse STFT<br/>librosa.istft(H)"]
        ISTFTP["Inverse STFT<br/>librosa.istft(P)"]
        AudioH["Harmonic audio"]
        AudioP["Percussive audio"]
    end
    
    Audio --> STFT
    STFT --> Separate
    Separate --> Harmonic
    Separate --> Percussive
    Harmonic --> ISTFTH
    Percussive --> ISTFTP
    ISTFTH --> AudioH
    ISTFTP --> AudioP
```

**Sources**: [tests/test_decompose.py:145-148](), [librosa/decompose.py:294-348]()

### Combined Analysis and Decomposition

```mermaid
graph TB
    Audio["Audio Signal"]
    
    subgraph "Decomposition First"
        HPSS1["HPSS separation"]
        HComp["Harmonic component"]
        PComp["Percussive component"]
    end
    
    subgraph "Feature Extraction"
        HChroma["Chroma from harmonic<br/>Tonal analysis"]
        POnset["Onset strength from percussive<br/>Rhythm analysis"]
    end
    
    subgraph "Structure Analysis"
        HSim["Harmonic similarity<br/>Chord/key changes"]
        PSim["Percussive similarity<br/>Rhythmic patterns"]
        Combined["Combined analysis<br/>Multi-faceted structure"]
    end
    
    Audio --> HPSS1
    HPSS1 --> HComp
    HPSS1 --> PComp
    HComp --> HChroma
    PComp --> POnset
    HChroma --> HSim
    POnset --> PSim
    HSim --> Combined
    PSim --> Combined
```

This workflow leverages both decomposition and structural analysis to understand different aspects of musical structure.

**Sources**: [librosa/decompose.py:210-408](), [librosa/segment.py:383-689]()

---

# Page: Similarity and Segmentation

# Segmentation and Decomposition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [librosa/decompose.py](librosa/decompose.py)
- [librosa/segment.py](librosa/segment.py)
- [tests/test_decompose.py](tests/test_decompose.py)
- [tests/test_met_features.py](tests/test_met_features.py)
- [tests/test_segment.py](tests/test_segment.py)

</details>



This page documents the temporal segmentation and spectral decomposition tools in librosa, which are essential for analyzing audio structure and separating audio components. For related topics, see [Feature Extraction](#4) for feature computation and [Rhythm Analysis](#5) for beat tracking and onset detection.

## 1. Overview

The segmentation and decomposition capabilities in librosa enable two primary audio analysis tasks:

1. **Segmentation** - Identifying temporal structure in audio signals, particularly repetitive patterns and section boundaries
2. **Decomposition** - Separating spectrograms into component parts (e.g., harmonic and percussive elements)

These functions form critical building blocks for many music information retrieval (MIR) applications, including music structure analysis, source separation, and audio enhancement.

```mermaid
graph TD
    A["Audio Signal"] --> B["Spectral Representation"]
    B --> C["Segmentation<br/>(librosa.segment)"]
    B --> D["Decomposition<br/>(librosa.decompose)"]
    
    C --> E["Recurrence Analysis"]
    C --> F["Temporal Clustering"]
    
    D --> G["Matrix Factorization"]
    D --> H["Source Separation"]
    D --> I["Filtering"]
    
    E --> J["Structure Analysis"]
    F --> J
    G --> K["Component Analysis"]
    H --> K
    I --> K
```

Sources: [librosa/segment.py:1-57](), [librosa/decompose.py:1-29]()

## 2. Self-Similarity and Recurrence Analysis

Self-similarity analysis is fundamental to identifying repetitive structures and patterns in audio. Librosa provides several functions for creating and manipulating similarity matrices.

### 2.1 Computing Similarity Matrices

```mermaid
flowchart LR
    A["Feature Matrix"] --> B["cross_similarity()"]
    A --> C["recurrence_matrix()"]
    
    B --> D["Cross-Similarity Matrix"]
    C --> E["Recurrence Matrix"]
    
    subgraph "Mode Options"
        F["connectivity<br/>(binary)"]
        G["distance<br/>(distance values)"]
        H["affinity<br/>(similarity values)"]
    end
    
    E --> I["path_enhance()"] --> J["Enhanced Matrix"]
```

Sources: [librosa/segment.py:60-257](), [librosa/segment.py:347-582]()

#### `cross_similarity`

Computes cross-similarity between two sequences, measuring how similar each frame in one sequence is to frames in another sequence.

```python
# Example: Finding similarities between two chromagrams
chroma_ref = librosa.feature.chroma_cqt(y=y_ref, sr=sr)
chroma_comp = librosa.feature.chroma_cqt(y=y_comp, sr=sr)
xsim = librosa.segment.cross_similarity(chroma_comp, chroma_ref)
```

Key parameters:
- `k`: Number of nearest neighbors (default: 2*ceil(sqrt(n_ref)))
- `metric`: Distance metric (e.g., 'euclidean', 'cosine')
- `mode`: Output format ('connectivity', 'distance', or 'affinity')

Sources: [librosa/segment.py:90-256]()

#### `recurrence_matrix`

Computes self-similarity within a single sequence, measuring how each frame relates to every other frame.

```python
# Example: Recurrence matrix for structure analysis
chroma = librosa.feature.chroma_cqt(y=y, sr=sr)
rec = librosa.segment.recurrence_matrix(chroma, k=5, width=3)
```

Key parameters:
- `k`: Number of nearest neighbors
- `width`: Minimum frame separation (helps avoid trivial matches)
- `sym`: Enforce symmetry (mutual nearest neighbors)
- `mode`: Output format ('connectivity', 'distance', or 'affinity')

Sources: [librosa/segment.py:347-582]()

### 2.2 Time-Lag Transformations

Time-lag representations transform recurrence matrices to better reveal diagonal structures, which correspond to repetitions in music.

```mermaid
flowchart LR
    A["Recurrence Matrix<br/>(time × time)"] --> B["recurrence_to_lag()"]
    B --> C["Lag Matrix<br/>(lag × time)"]
    C --> D["lag_to_recurrence()"]
    D --> A
    
    E["Filter Function"] --> F["timelag_filter()"]
    F --> G["Filtered<br/>Recurrence Matrix"]
```

Sources: [librosa/segment.py:697-961]()

#### `recurrence_to_lag` and `lag_to_recurrence`

These functions convert between time-time and time-lag representations:

```python
# Convert recurrence to lag representation
lag_matrix = librosa.segment.recurrence_to_lag(recurrence, pad=True)

# Convert back to recurrence representation
rec_matrix = librosa.segment.lag_to_recurrence(lag_matrix)
```

The time-lag representation makes it easier to identify repeating patterns, as diagonal paths in the recurrence matrix become horizontal structures in the lag matrix.

Sources: [librosa/segment.py:697-858]()

#### `timelag_filter`

Applies a filter in the time-lag domain, useful for enhancing structural features:

```python
# Apply a median filter in time-lag space
from scipy.ndimage import median_filter
diagonal_median = librosa.segment.timelag_filter(median_filter)
rec_filtered = diagonal_median(rec, size=(1, 31), mode='mirror')
```

This function converts to lag space, applies the filter, and converts back.

Sources: [librosa/segment.py:884-961]()

### 2.3 Path Enhancement

The `path_enhance` function strengthens diagonal paths in a similarity matrix, making structural boundaries more evident.

```python
# Enhance diagonal paths in a recurrence matrix
rec_enhanced = librosa.segment.path_enhance(rec, n=5, window='hann')
```

Though not shown in the provided code snippets, tests indicate this function enhances the visibility of diagonal structures.

Sources: [librosa/segment.py:56](), [tests/test_segment.py:518-574]()

## 3. Temporal Segmentation

Temporal segmentation divides audio into structurally coherent sections.

### 3.1 Subsegmentation

The `subsegment` function divides existing segments (like beats or structural boundaries) into smaller segments using feature clustering.

```mermaid
flowchart TD
    A["Feature Matrix"] --> B["subsegment()"]
    C["Initial Segment Boundaries<br/>(e.g., from beat tracking)"] --> B
    B --> D["Refined Segment Boundaries"]
    
    subgraph "Process"
        E["Divide each segment<br/>into n_segments"]
        F["Use agglomerative<br/>clustering within<br/>each segment"]
    end
```

Sources: [librosa/segment.py:965-1031]()

Example usage:

```python
# Divide beats into sub-segments based on feature clustering
cqt = np.abs(librosa.cqt(y, sr=sr))
beats = librosa.beat.beat_track(y=y, sr=sr)[1]
subseg = librosa.segment.subsegment(cqt, beats, n_segments=2)
```

Key parameters:
- `data`: Feature matrix to use for clustering
- `frames`: Existing segment boundaries
- `n_segments`: Number of sub-segments per segment

Sources: [librosa/segment.py:965-1031]()

## 4. Spectrogram Decomposition

Spectrogram decomposition separates audio representations into meaningful components for analysis, source separation, and enhancement.

```mermaid
flowchart TD
    A["Spectrogram"] --> B["decompose()"]
    A --> C["hpss()"]
    A --> D["nn_filter()"]
    
    B --> E["Components<br/>(basis elements)"]
    B --> F["Activations<br/>(time activations)"]
    
    C --> G["Harmonic<br/>Component"]
    C --> H["Percussive<br/>Component"]
    
    D --> I["Filtered<br/>Spectrogram"]
    
    subgraph "Applications"
        J["Source Separation"]
        K["Denoising"]
        L["Feature Learning"]
    end
```

Sources: [librosa/decompose.py:30-597]()

### 4.1 Matrix Decomposition

The `decompose` function factorizes a spectrogram into components (basis elements) and activations:

```python
# Decompose magnitude spectrogram with NMF
S = np.abs(librosa.stft(y))
components, activations = librosa.decompose.decompose(S, n_components=16)
```

Key parameters:
- `n_components`: Number of components to extract
- `transformer`: Decomposition algorithm (default: NMF)
- `sort`: Whether to sort components by frequency

The default algorithm is Non-Negative Matrix Factorization (NMF), but any scikit-learn decomposition object can be used.

Sources: [librosa/decompose.py:32-207]()

### 4.2 Harmonic-Percussive Source Separation

The `hpss` function separates a spectrogram into harmonic (horizontal) and percussive (vertical) components using median filtering:

```python
# Separate harmonic and percussive components
D = librosa.stft(y)
H, P = librosa.decompose.hpss(D)
y_harmonic = librosa.istft(H)
y_percussive = librosa.istft(P)
```

Key parameters:
- `kernel_size`: Size of the median filter (can be tuned separately for harmonic/percussive)
- `power`: Exponent for the Wiener filter
- `margin`: Controls separation quality (higher values create more extreme separation)

Sources: [librosa/decompose.py:210-408]()

### 4.3 Nearest-Neighbor Filtering

The `nn_filter` function filters data by aggregating its nearest neighbors in feature space, useful for denoising:

```python
# Denoise a chromagram with median filtering
chroma = librosa.feature.chroma_cqt(y=y, sr=sr)
chroma_filtered = librosa.decompose.nn_filter(chroma, aggregate=np.median)
```

Key parameters:
- `rec`: Optional pre-computed recurrence matrix
- `aggregate`: Aggregation function (e.g., `np.mean`, `np.median`)

This function is particularly effective for removing noise while preserving important spectral characteristics.

Sources: [librosa/decompose.py:411-597]()

## 5. Example Workflows

### 5.1 Music Structure Analysis

A typical workflow for music structure analysis combines segmentation tools:

```python
# Load and extract features
y, sr = librosa.load(audio_file)
chroma = librosa.feature.chroma_cqt(y=y, sr=sr)

# Enhance features with stacking (for context)
chroma_stack = librosa.feature.stack_memory(chroma, n_steps=10, delay=3)

# Compute recurrence matrix
rec = librosa.segment.recurrence_matrix(chroma_stack, width=3, mode='affinity')

# Enhance paths
rec_enhanced = librosa.segment.path_enhance(rec, n=5)

# Convert to lag representation for boundary detection
lag = librosa.segment.recurrence_to_lag(rec_enhanced)

# Find segment boundaries (implementation varies)
# ...

# Refine boundaries with subsegmentation
boundaries_refined = librosa.segment.subsegment(chroma, boundaries, n_segments=2)
```

Sources: [librosa/segment.py:538-581](), [tests/test_segment.py:470-509]()

### 5.2 Source Separation

A typical source separation workflow using decomposition:

```python
# Load audio
y, sr = librosa.load(audio_file)
D = librosa.stft(y)

# Basic harmonic/percussive separation
H, P = librosa.decompose.hpss(D)

# Further refine harmonic component with NMF
magnitude_H = np.abs(H)
H_components, H_activations = librosa.decompose.decompose(magnitude_H, n_components=8)

# Reconstruct specific components
# (example: first component only)
H_filtered = H_components[:, 0:1].dot(H_activations[0:1, :])

# Convert back to time domain
y_harmonic = librosa.istft(H)
y_percussive = librosa.istft(P)
```

Sources: [librosa/decompose.py:124-167](), [librosa/decompose.py:298-349]()

### 5.3 Spectrogram Denoising

Using nearest-neighbor filtering for denoising:

```python
# Load and compute features
y, sr = librosa.load(audio_file)
chroma = librosa.feature.chroma_cqt(y=y, sr=sr)

# Compute recurrence with affinity mode
rec = librosa.segment.recurrence_matrix(chroma, mode='affinity', k=5)

# Apply nearest-neighbor filtering
chroma_clean = librosa.decompose.nn_filter(chroma, rec=rec, aggregate=np.average)
```

Sources: [librosa/decompose.py:487-527]()

## 6. Performance Considerations

Many functions in both modules support sparse matrices for memory efficiency with large audio files. They also use caching (level 30) to improve performance during repeated operations.

```python
# Using sparse matrices for large files
rec_sparse = librosa.segment.recurrence_matrix(features, sparse=True)
```

For large spectrograms, consider:
1. Using sparse output options when available
2. Setting appropriate `k` values for nearest-neighbor operations
3. Working with downsampled features for initial analysis

Sources: [librosa/segment.py:383](), [librosa/segment.py:90](), [librosa/decompose.py:211]()

---

# Page: Source Separation and Matrix Decomposition

# Source Separation and Matrix Decomposition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [librosa/decompose.py](librosa/decompose.py)
- [librosa/segment.py](librosa/segment.py)
- [tests/test_decompose.py](tests/test_decompose.py)
- [tests/test_met_features.py](tests/test_met_features.py)
- [tests/test_segment.py](tests/test_segment.py)

</details>



## Purpose and Scope

This page documents the source separation and matrix decomposition capabilities in librosa, which enable the separation of audio signals into constituent components and the factorization of spectrograms for analysis. The primary functions covered are non-negative matrix factorization (NMF), harmonic-percussive source separation (HPSS), and nearest-neighbor filtering for de-noising.

For information about similarity-based segmentation and temporal clustering, see [Similarity and Segmentation](#6.1).

**Sources:** [librosa/decompose.py:1-598]()

## System Overview

The decomposition system provides three complementary approaches to audio component analysis:

```mermaid
graph TB
    Input["Input Spectrogram S<br/>(magnitude or complex)"]
    
    subgraph "librosa.decompose"
        Decompose["decompose()<br/>Matrix Factorization"]
        HPSS["hpss()<br/>Harmonic-Percussive Separation"]
        NNFilter["nn_filter()<br/>Nearest-Neighbor Filtering"]
    end
    
    subgraph "External Dependencies"
        NMF["sklearn.decomposition.NMF"]
        MedianFilter["scipy.ndimage.median_filter"]
        RecMatrix["librosa.segment.recurrence_matrix"]
    end
    
    subgraph "Outputs"
        Components["Components & Activations<br/>S ≈ components.dot(activations)"]
        Separated["Harmonic & Percussive<br/>S = H + P (+ R)"]
        Filtered["Filtered Spectrogram<br/>De-noised S"]
    end
    
    Input --> Decompose
    Input --> HPSS
    Input --> NNFilter
    
    NMF --> Decompose
    MedianFilter --> HPSS
    RecMatrix --> NNFilter
    
    Decompose --> Components
    HPSS --> Separated
    NNFilter --> Filtered
```

**Sources:** [librosa/decompose.py:1-598]()

## Matrix Decomposition with NMF

The `decompose()` function performs matrix factorization of spectrograms, primarily using Non-Negative Matrix Factorization (NMF).

### Decomposition Algorithm

```mermaid
graph LR
    S["Input S<br/>[..., n_features, n_samples]"]
    
    Transpose["Transpose & Flatten<br/>S.T → [n_samples, n_features*...]"]
    
    Transformer["Transformer.fit_transform()<br/>(default: sklearn.decomposition.NMF)"]
    
    Components["Components<br/>[..., n_features, n_components]"]
    Activations["Activations<br/>[n_components, n_samples]"]
    
    Sort{"Sort by<br/>peak frequency?"}
    Sorted["Sorted Components<br/>& Activations"]
    
    S --> Transpose
    Transpose --> Transformer
    Transformer --> Components
    Transformer --> Activations
    Components --> Sort
    Activations --> Sort
    Sort -->|Yes| Sorted
    Sort -->|No| Components
    Sort -->|No| Activations
```

**Sources:** [librosa/decompose.py:32-208]()

### Key Parameters and Behavior

| Parameter | Type | Description |
|-----------|------|-------------|
| `S` | `np.ndarray [shape=(..., n_features, n_samples)]` | Input spectrogram; multi-channel supported via automatic flattening |
| `n_components` | `int or None` | Number of components; defaults to `n_features` |
| `transformer` | `object or None` | sklearn-compatible transformer; defaults to `NMF` |
| `sort` | `bool` | Sort components by ascending peak frequency (single-channel only) |
| `fit` | `bool` | Whether to fit transformer to data or use pre-fitted components |

**Sources:** [librosa/decompose.py:32-104]()

### Multi-Channel Support

Multi-channel inputs are automatically reshaped for decomposition:

```mermaid
graph TB
    Input["Stereo Input<br/>[2, n_features, n_samples]"]
    Flatten["Flatten Leading Dims<br/>[2*n_features, n_samples]"]
    Decompose["decompose()"]
    Components["Components<br/>[2, n_features, n_components]"]
    Activations["Activations<br/>[n_components, n_samples]"]
    
    Input --> Flatten
    Flatten --> Decompose
    Decompose --> Components
    Decompose --> Activations
```

The reshaping uses Fortran-order (`order='F'`) to preserve temporal structure across channels.

**Sources:** [librosa/decompose.py:169-202](), [tests/test_decompose.py:69-85]()

### Component Sorting

When `sort=True`, components are ordered by the frequency of their peak energy:

```python
# Internal sorting via util.axis_sort
components, idx = util.axis_sort(components, index=True)
activations = activations[idx]
```

**Limitation:** Sorting is only supported for 2D inputs; multi-channel inputs with `sort=True` raise a `ParameterError`.

**Sources:** [librosa/decompose.py:172-205](), [tests/test_decompose.py:63-65]()

## Harmonic-Percussive Source Separation (HPSS)

HPSS separates spectrograms into harmonic and percussive components using median filtering, based on the observation that harmonic content exhibits horizontal continuity (constant frequency over time) while percussive content exhibits vertical continuity (broadband energy at specific times).

### HPSS Algorithm Flow

```mermaid
graph TB
    Input["Input S<br/>(magnitude or complex)"]
    
    CheckComplex{"Is S<br/>complex?"}
    MagPhase["core.magphase(S)<br/>→ magnitude, phase"]
    UseMag["Use S directly<br/>(magnitude)"]
    
    HarmFilter["Horizontal Median Filter<br/>median_filter(S, (1, win_harm))"]
    PercFilter["Vertical Median Filter<br/>median_filter(S, (win_perc, 1))"]
    
    Softmask["util.softmask()<br/>Wiener filtering with margin"]
    
    MaskH["mask_harm"]
    MaskP["mask_perc"]
    
    ReturnMask{"Return<br/>mask?"}
    
    ApplyMask["S * mask_harm * phase<br/>S * mask_perc * phase"]
    
    Output["(H, P) or (mask_H, mask_P)"]
    
    Input --> CheckComplex
    CheckComplex -->|Yes| MagPhase
    CheckComplex -->|No| UseMag
    MagPhase --> HarmFilter
    UseMag --> HarmFilter
    MagPhase --> PercFilter
    UseMag --> PercFilter
    
    HarmFilter --> Softmask
    PercFilter --> Softmask
    Softmask --> MaskH
    Softmask --> MaskP
    
    MaskH --> ReturnMask
    MaskP --> ReturnMask
    
    ReturnMask -->|Yes| Output
    ReturnMask -->|No| ApplyMask
    ApplyMask --> Output
```

**Sources:** [librosa/decompose.py:210-409]()

### Kernel Size and Filtering

The kernel sizes control the extent of median filtering:

| Configuration | `kernel_size` | Harmonic Filter Shape | Percussive Filter Shape |
|--------------|---------------|----------------------|-------------------------|
| Scalar | `31` | `(1, 31)` | `(31, 1)` |
| Tuple | `(13, 31)` | `(1, 13)` | `(31, 1)` |

```python
# Kernel shapes adapt to spectrogram dimensionality
harm_shape = [1] * S.ndim
harm_shape[-1] = win_harm  # Horizontal filter

perc_shape = [1] * S.ndim
perc_shape[-2] = win_perc  # Vertical filter
```

**Sources:** [librosa/decompose.py:361-393]()

### Margin and Masking

The margin parameter controls how aggressively components are separated:

```mermaid
graph LR
    Margin1["margin = 1.0<br/>S = H + P"]
    MarginGT1["margin > 1.0<br/>S = H + P + R<br/>(with residual)"]
    
    Softmask["util.softmask()<br/>power-weighted Wiener filter"]
    
    Result1["Exact decomposition"]
    ResultGT1["Separated with residual"]
    
    Margin1 --> Softmask
    MarginGT1 --> Softmask
    Softmask --> Result1
    Softmask --> ResultGT1
```

The softmask computation:
```
mask_harm = harm^power / (harm^power + (perc * margin_harm)^power)
mask_perc = perc^power / (perc^power + (harm * margin_perc)^power)
```

**Sources:** [librosa/decompose.py:271-278](), [librosa/decompose.py:395-408]()

### HPSS with Complex Spectrograms

When provided with complex STFT output, HPSS preserves phase information:

```mermaid
graph LR
    ComplexS["Complex STFT<br/>S = |S| * e^(iφ)"]
    MagPhase["core.magphase(S)"]
    Magnitude["|S|"]
    Phase["φ"]
    
    HPSS["HPSS on |S|"]
    
    MaskH["mask_H"]
    MaskP["mask_P"]
    
    ApplyPhase["H = |S| * mask_H * φ<br/>P = |S| * mask_P * φ"]
    
    ComplexOut["Complex (H, P)"]
    
    ComplexS --> MagPhase
    MagPhase --> Magnitude
    MagPhase --> Phase
    Magnitude --> HPSS
    HPSS --> MaskH
    HPSS --> MaskP
    MaskH --> ApplyPhase
    MaskP --> ApplyPhase
    Phase --> ApplyPhase
    ApplyPhase --> ComplexOut
```

**Sources:** [librosa/decompose.py:354-359](), [tests/test_decompose.py:145-147]()

## Nearest-Neighbor Filtering

The `nn_filter()` function performs denoising by replacing each time frame with an aggregate of its nearest neighbors in feature space, as determined by a recurrence matrix.

### NN Filter Architecture

```mermaid
graph TB
    InputS["Input S<br/>[..., n_features, n_samples]"]
    RecProvided{"Recurrence<br/>matrix<br/>provided?"}
    
    ComputeRec["segment.recurrence_matrix()<br/>with kwargs"]
    UseRec["Use provided rec"]
    
    RecMatrix["Recurrence Matrix<br/>[n_samples, n_samples]<br/>(sparse CSC format)"]
    
    Helper["__nn_filter_helper()<br/>(R_data, R_indices, R_indptr, S, aggregate)"]
    
    Aggregate{"Aggregate<br/>function"}
    
    AvgWeighted["np.average()<br/>with rec weights"]
    OtherAgg["Other functions<br/>(median, mean, etc.)"]
    
    Filtered["Filtered S<br/>same shape as input"]
    
    InputS --> RecProvided
    RecProvided -->|No| ComputeRec
    RecProvided -->|Yes| UseRec
    ComputeRec --> RecMatrix
    UseRec --> RecMatrix
    
    RecMatrix --> Helper
    InputS --> Helper
    
    Helper --> Aggregate
    Aggregate -->|np.average| AvgWeighted
    Aggregate -->|other| OtherAgg
    AvgWeighted --> Filtered
    OtherAgg --> Filtered
```

**Sources:** [librosa/decompose.py:411-598]()

### Aggregation Functions

The `aggregate` parameter determines how neighbors are combined:

| Function | Behavior | Use Case |
|----------|----------|----------|
| `np.mean` (default) | Unweighted average of neighbors | Simple denoising |
| `np.median` | Median of neighbors | Sparse denoising (REPET-SIM) |
| `np.average` | Weighted average using rec values | Non-local means |
| Custom function | User-defined aggregation | Application-specific |

**Sources:** [librosa/decompose.py:430-458]()

### Implementation Details

The core filtering loop operates on the sparse recurrence matrix:

```python
for i in range(len(R_ptr) - 1):
    # Get neighbor indices from sparse matrix
    targets = R_indices[R_ptr[i]:R_ptr[i+1]]
    
    if not len(targets):
        s_out[i] = S[i]  # No neighbors, keep original
        continue
    
    neighbors = np.take(S, targets, axis=0)
    
    if aggregate is np.average:
        weights = R_data[R_ptr[i]:R_ptr[i+1]]
        s_out[i] = aggregate(neighbors, axis=0, weights=weights)
    else:
        s_out[i] = aggregate(neighbors, axis=0)
```

This implementation directly accesses the CSC sparse matrix structure (`data`, `indices`, `indptr`) for efficiency.

**Sources:** [librosa/decompose.py:555-597]()

### Non-Local Means vs REPET-SIM

```mermaid
graph LR
    subgraph "Non-Local Means"
        NLM_Rec["Affinity Recurrence Matrix<br/>mode='affinity'"]
        NLM_Agg["aggregate=np.average<br/>(weighted)"]
        NLM_Out["Smooth denoising"]
    end
    
    subgraph "REPET-SIM"
        REPET_Rec["Binary or Distance Recurrence<br/>mode='connectivity'"]
        REPET_Agg["aggregate=np.median"]
        REPET_Out["Sparse denoising"]
    end
    
    NLM_Rec --> NLM_Agg
    NLM_Agg --> NLM_Out
    REPET_Rec --> REPET_Agg
    REPET_Agg --> REPET_Out
```

**Sources:** [librosa/decompose.py:428-432](), [tests/test_decompose.py:231-244]()

### Multi-Channel Support

Multi-channel data is filtered consistently using a shared recurrence matrix:

```mermaid
graph TB
    MultiS["Multi-channel S<br/>[n_channels, n_features, n_samples]"]
    
    RecCompute["Compute recurrence on<br/>flattened channels<br/>(all channels together)"]
    
    RecMatrix["Shared Recurrence Matrix<br/>[n_samples, n_samples]"]
    
    Filter0["nn_filter(S[0], rec)"]
    Filter1["nn_filter(S[1], rec)"]
    
    Result["Filtered multi-channel S<br/>[n_channels, n_features, n_samples]"]
    
    MultiS --> RecCompute
    RecCompute --> RecMatrix
    RecMatrix --> Filter0
    RecMatrix --> Filter1
    MultiS --> Filter0
    MultiS --> Filter1
    Filter0 --> Result
    Filter1 --> Result
```

**Sources:** [tests/test_decompose.py:210-229]()

## Integration with Segmentation System

The decomposition functions integrate with the segmentation module through the recurrence matrix:

```mermaid
graph TB
    subgraph "librosa.segment"
        RecMatrix["recurrence_matrix()<br/>Computes k-NN similarity"]
        CrossSim["cross_similarity()<br/>Between-sequence similarity"]
    end
    
    subgraph "librosa.decompose"
        NNFilter["nn_filter()<br/>Uses rec for aggregation"]
    end
    
    subgraph "Use Cases"
        Denoise["Chromagram denoising"]
        Separate["Feature enhancement"]
        Structure["Structure-aware filtering"]
    end
    
    RecMatrix --> NNFilter
    CrossSim --> NNFilter
    
    NNFilter --> Denoise
    NNFilter --> Separate
    NNFilter --> Structure
```

The recurrence matrix can be computed with various modes:

| Mode | Output | Use with nn_filter |
|------|--------|-------------------|
| `connectivity` | Binary nearest-neighbor graph | Simple averaging |
| `distance` | Distance values | Distance-based weighting |
| `affinity` | Exp(-distance/bandwidth) | Non-local means weighting |

**Sources:** [librosa/decompose.py:447-449](), [librosa/segment.py:383-689]()

## Caching Behavior

All decomposition functions utilize librosa's caching system:

| Function | Cache Level | Rationale |
|----------|-------------|-----------|
| `hpss()` | 30 | Expensive median filtering |
| `nn_filter()` | 30 | Recurrence matrix computation |

The `decompose()` function does not use caching as it relies on external sklearn transformers that manage their own state.

**Sources:** [librosa/decompose.py:210](), [librosa/decompose.py:411]()

## Error Handling

Common parameter validation checks:

```mermaid
graph TB
    Start["Function Call"]
    
    CheckMargin{"margin >= 1.0?<br/>(hpss)"}
    CheckRec{"rec.shape compatible<br/>with S.shape?<br/>(nn_filter)"}
    CheckSort{"sort=True with<br/>ndim > 2?<br/>(decompose)"}
    CheckFit{"fit=False without<br/>transformer?<br/>(decompose)"}
    
    ErrorMargin["ParameterError:<br/>'Margins must be >= 1.0'"]
    ErrorRec["ParameterError:<br/>'Invalid self-similarity matrix shape'"]
    ErrorSort["ParameterError:<br/>'sort=True unsupported for multi-dim'"]
    ErrorFit["ParameterError:<br/>'fit must be True if transformer is None'"]
    
    Success["Proceed with computation"]
    
    Start --> CheckMargin
    Start --> CheckRec
    Start --> CheckSort
    Start --> CheckFit
    
    CheckMargin -->|No| ErrorMargin
    CheckMargin -->|Yes| Success
    CheckRec -->|No| ErrorRec
    CheckRec -->|Yes| Success
    CheckSort -->|Yes| ErrorSort
    CheckSort -->|No| Success
    CheckFit -->|Yes| ErrorFit
    CheckFit -->|No| Success
```

**Sources:** [librosa/decompose.py:376-379](), [librosa/decompose.py:185-186](), [librosa/decompose.py:544-548]()

## Performance Considerations

### Memory Layout

The decomposition functions carefully manage memory layout:

```python
# decompose(): Transpose and flatten with F-order
S = S.T.reshape((S.shape[-1], -1), order='F')

# hpss(): Pre-allocate output arrays to preserve layout
harm = np.empty_like(S)
harm[:] = median_filter(S, size=harm_shape, mode='reflect')
```

This preserves temporal coherence in multi-channel inputs.

**Sources:** [librosa/decompose.py:179](), [librosa/decompose.py:388-393]()

### Sparse Matrix Operations

`nn_filter()` leverages scipy sparse matrices for efficiency:

```python
# Convert to CSC for efficient column access
rec_s = rec_s.tocsr()

# Direct access to sparse structure
for i in range(len(R_ptr) - 1):
    targets = R_indices[R_ptr[i]:R_ptr[i+1]]
    neighbors = np.take(S, targets, axis=0)
```

**Sources:** [librosa/decompose.py:533-543](), [librosa/decompose.py:555-597]()

---

# Page: Audio Effects and Transformations

# Audio Effects and Transformations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [librosa/effects.py](librosa/effects.py)
- [librosa/onset.py](librosa/onset.py)
- [tests/test_effects.py](tests/test_effects.py)

</details>



## Purpose and Scope

This document covers librosa's audio effects and transformation capabilities, which enable direct manipulation of audio signals in the time domain. These functions operate on waveform data to modify temporal, pitch, and timbral characteristics, or to extract specific components from audio mixtures.

The effects system is implemented in the `librosa.effects` module and provides two main categories of functionality:

- **Time and pitch manipulation**: Temporal stretching, pitch shifting, and creative rearrangement (see [7.1](#7.1))
- **Source separation and signal processing**: Harmonic-percussive separation, silence removal, and frequency emphasis filtering (see [7.2](#7.2))

For feature extraction from audio signals, see [Feature Extraction](#4). For onset detection and beat tracking, see [Onset and Beat Analysis](#5).

Sources: [librosa/effects.py:1-34]()

## Module Architecture

The effects module follows a consistent STFT-based processing pipeline where applicable, automating the transformation workflow: input waveform → STFT → spectral manipulation → inverse STFT → output waveform. This ensures correct alignment and length preservation across transformations.

```mermaid
graph TB
    subgraph "Effects Module (librosa.effects)"
        TimeFreq["Time/Frequency Effects<br/>time_stretch, pitch_shift"]
        HPSS["Source Separation<br/>hpss, harmonic, percussive"]
        Creative["Creative Manipulation<br/>remix"]
        SilenceProc["Silence Processing<br/>trim, split"]
        Filtering["Signal Filtering<br/>preemphasis, deemphasis"]
    end
    
    subgraph "Core Dependencies"
        STFT["core.stft<br/>Forward transform"]
        ISTFT["core.istft<br/>Inverse transform"]
        PhaseVocoder["core.phase_vocoder<br/>Phase manipulation"]
        Resample["core.resample<br/>Sample rate conversion"]
        Decompose["decompose.hpss<br/>Spectral separation"]
    end
    
    subgraph "Feature Dependencies"
        RMS["feature.rms<br/>Energy measurement"]
    end
    
    subgraph "Utility Dependencies"
        FrameConvert["core.frames_to_samples<br/>core.frames_to_time"]
        Matching["util.match_events<br/>util.match_intervals"]
        ArrayOps["util.fix_length<br/>util.pad_center"]
    end
    
    TimeFreq --> STFT
    TimeFreq --> PhaseVocoder
    TimeFreq --> Resample
    TimeFreq --> ISTFT
    
    HPSS --> STFT
    HPSS --> Decompose
    HPSS --> ISTFT
    
    SilenceProc --> RMS
    SilenceProc --> FrameConvert
    
    Creative --> Matching
    Creative --> ArrayOps
    
    Filtering -.-> STFT
    Filtering -.-> ISTFT
```

Sources: [librosa/effects.py:1-63](), [librosa/effects.py:338-551]()

## Effects Module Interface

The `librosa.effects` module exports the following public functions:

| Function | Purpose | Input | Output | Primary Use Case |
|----------|---------|-------|--------|------------------|
| `time_stretch` | Change playback speed | Audio, rate | Time-stretched audio | Tempo modification without pitch change |
| `pitch_shift` | Shift pitch by semitones | Audio, sr, n_steps | Pitch-shifted audio | Transpose audio without tempo change |
| `remix` | Reorder time intervals | Audio, intervals | Remixed audio | Beat rearrangement, creative editing |
| `hpss` | Separate harmonic/percussive | Audio | Harmonic + percussive | Source separation |
| `harmonic` | Extract harmonic component | Audio | Harmonic audio | Melody/chord extraction |
| `percussive` | Extract percussive component | Audio | Percussive audio | Rhythm/drum extraction |
| `trim` | Remove leading/trailing silence | Audio | Trimmed audio + indices | Clean audio boundaries |
| `split` | Find non-silent intervals | Audio | Interval boundaries | Segment by silence |
| `preemphasis` | High-frequency boost filter | Audio | Filtered audio | Spectral balancing |
| `deemphasis` | Reverse preemphasis | Audio | Filtered audio | Filter inversion |

Sources: [librosa/effects.py:54-63]()

## Processing Pipeline Pattern

Most effects functions follow a standardized pipeline to ensure output consistency:

```mermaid
graph LR
    Input["Input Waveform<br/>y [shape=(..., n)]"]
    Validate["Parameter<br/>Validation"]
    STFT["STFT<br/>core.stft()"]
    SpectralOp["Spectral<br/>Operation"]
    ISTFT["ISTFT<br/>core.istft()"]
    LengthFix["Length<br/>Adjustment"]
    Output["Output Waveform<br/>y_out [shape=(..., m)]"]
    
    Input --> Validate
    Validate --> STFT
    STFT --> SpectralOp
    SpectralOp --> ISTFT
    ISTFT --> LengthFix
    LengthFix --> Output
    
    Note1["length=y.shape[-1]<br/>Ensures exact length match"]
    ISTFT -.-> Note1
    
    Note2["dtype=y.dtype<br/>Preserves data type"]
    ISTFT -.-> Note2
```

**Key Pattern Elements:**

1. **STFT Parameters Propagation**: Functions accept STFT parameters (`n_fft`, `hop_length`, `win_length`, `window`, `center`, `pad_mode`) and forward them consistently to both `stft` and `istft` calls
2. **Length Preservation**: ISTFT is called with `length=y.shape[-1]` to ensure output matches input duration exactly
3. **Data Type Preservation**: ISTFT receives `dtype=y.dtype` to maintain numerical precision
4. **Multi-channel Support**: All functions support multi-dimensional input where the last axis is time

Sources: [librosa/effects.py:128-163](), [librosa/effects.py:379-395]()

## Time and Pitch Manipulation Overview

Time and pitch manipulation functions enable independent control of temporal and frequency characteristics. See [Time and Pitch Manipulation](#7.1) for detailed documentation.

**Phase Vocoder-Based Processing:**

```mermaid
graph TB
    Y["Audio Signal y"]
    TS["time_stretch(y, rate)"]
    PS["pitch_shift(y, sr, n_steps)"]
    
    subgraph "time_stretch Pipeline"
        TS_STFT["stft(y)"]
        TS_PV["phase_vocoder(stft, rate)"]
        TS_ISTFT["istft(stft_stretch, length=round(n/rate))"]
    end
    
    subgraph "pitch_shift Pipeline"
        PS_TS["time_stretch(y, rate=2^(-n_steps/12))"]
        PS_Resample["resample(y_stretched, orig_sr/rate, sr)"]
        PS_Fix["fix_length(y_shift, size=n)"]
    end
    
    Y --> TS
    TS --> TS_STFT
    TS_STFT --> TS_PV
    TS_PV --> TS_ISTFT
    
    Y --> PS
    PS --> PS_TS
    PS_TS --> PS_Resample
    PS_Resample --> PS_Fix
```

**Key Algorithms:**
- `time_stretch`: Uses phase vocoding to modify duration while preserving pitch ([librosa/effects.py:338-396]())
- `pitch_shift`: Combines time stretching with resampling to transpose pitch while maintaining duration ([librosa/effects.py:399-486]())
- `remix`: Rearranges audio segments with optional zero-crossing alignment ([librosa/effects.py:489-550]())

Sources: [librosa/effects.py:338-550]()

## Source Separation and Signal Processing Overview

Source separation and signal processing functions extract specific components or condition audio signals. See [Source Separation and Signal Processing](#7.2) for detailed documentation.

**HPSS Workflow:**

```mermaid
graph TB
    Input["Audio y"]
    HPSSFunc["hpss(y)"]
    HarmFunc["harmonic(y)"]
    PercFunc["percussive(y)"]
    
    subgraph "Shared HPSS Core"
        STFT["stft(y)"]
        HPSSDec["decompose.hpss(stft)<br/>median filtering"]
        Split["Split Results"]
        ISTFT_H["istft(stft_harm)"]
        ISTFT_P["istft(stft_perc)"]
    end
    
    Input --> HPSSFunc
    Input --> HarmFunc
    Input --> PercFunc
    
    HPSSFunc --> STFT
    HarmFunc --> STFT
    PercFunc --> STFT
    
    STFT --> HPSSDec
    HPSSDec --> Split
    
    Split --> ISTFT_H
    Split --> ISTFT_P
    
    ISTFT_H --> HOut["y_harmonic"]
    ISTFT_P --> POut["y_percussive"]
    
    HPSSFunc --> HOut
    HPSSFunc --> POut
    HarmFunc --> HOut
    PercFunc --> POut
```

**Key Algorithms:**
- **HPSS**: Separates harmonic (tonal) and percussive (transient) components using median filtering in time-frequency domain ([librosa/effects.py:66-163]())
- **Silence Detection**: RMS-based energy analysis to identify silent regions ([librosa/effects.py:553-609]())
- **Filtering**: First-order IIR filters for spectral shaping ([librosa/effects.py:798-1002]())

Sources: [librosa/effects.py:66-336](), [librosa/effects.py:612-765](), [librosa/effects.py:798-1002]()

## Multi-Channel Support

All effects functions support multi-channel audio processing through NumPy broadcasting. The trailing axis is always treated as the time dimension, with leading axes representing channels or other dimensions.

**Multi-Channel Processing Pattern:**

```mermaid
graph LR
    subgraph "Input Shapes"
        Mono["Mono: (n,)"]
        Stereo["Stereo: (2, n)"]
        Multi["Multi: (..., n)"]
    end
    
    subgraph "Effect Function"
        Process["Effect Processing<br/>Operates on all channels"]
    end
    
    subgraph "Output Shapes"
        MonoOut["Mono: (m,)"]
        StereoOut["Stereo: (2, m)"]
        MultiOut["Multi: (..., m)"]
    end
    
    Mono --> Process
    Stereo --> Process
    Multi --> Process
    
    Process --> MonoOut
    Process --> StereoOut
    Process --> MultiOut
```

**Implementation Details:**
- STFT/ISTFT operations preserve leading dimensions automatically through NumPy broadcasting
- Silence detection (trim/split) aggregates energy across channels using user-specified function (default: `np.max`)
- Channel independence: Each channel is processed identically without cross-channel interaction

Sources: [librosa/effects.py:91-92](), [librosa/effects.py:343-344](), [librosa/effects.py:586-607](), [tests/test_effects.py:60-74](), [tests/test_effects.py:161-178]()

## Common Parameters and Conventions

Effects functions share common parameter patterns for consistency:

**STFT Parameters** (used by time_stretch, pitch_shift, hpss, harmonic, percussive):
- `n_fft`: FFT window size (default: 2048)
- `hop_length`: Number of samples between frames (default: `n_fft // 4`)
- `win_length`: Window length (default: `n_fft`)
- `window`: Window function specification (default: `'hann'`)
- `center`: Whether to center frames (default: `True`)
- `pad_mode`: Padding mode for STFT (default: `'constant'`)

**Silence Detection Parameters** (used by trim, split):
- `top_db`: Threshold in decibels below reference (default: 60)
- `ref`: Reference amplitude, callable or float (default: `np.max`)
- `frame_length`: Analysis frame size (default: 2048)
- `hop_length`: Samples between analysis frames (default: 512)
- `aggregate`: Function to combine multi-channel energy (default: `np.max`)

**Data Type Preservation:**
All functions preserve the input data type (`np.float32` or `np.float64`) in the output to maintain numerical consistency.

Sources: [librosa/effects.py:66-104](), [librosa/effects.py:612-650](), [librosa/effects.py:798-804]()

## Error Handling and Validation

The effects module validates parameters before processing:

**Rate Validation** (time_stretch, pitch_shift):
- `rate > 0` required for `time_stretch` ([librosa/effects.py:376-377]())
- `bins_per_octave > 0` required for `pitch_shift` ([librosa/effects.py:469-472]())

**Empty Signal Handling** (trim):
- Returns empty array with `index=[0, 0]` when entire signal is silent ([librosa/effects.py:690-692]())

**Multi-Channel Restrictions** (remix with align_zeros):
- Converts to mono for zero-crossing detection ([librosa/effects.py:539-540]())

Sources: [librosa/effects.py:376-377](), [librosa/effects.py:469-472](), [librosa/effects.py:690-692](), [tests/test_effects.py:248-257]()

## Integration with Other Modules

The effects module integrates with several librosa subsystems:

```mermaid
graph TB
    Effects["librosa.effects"]
    
    Core["librosa.core<br/>stft, istft, phase_vocoder,<br/>resample, to_mono,<br/>zero_crossings,<br/>frames_to_samples"]
    
    Decompose["librosa.decompose<br/>hpss (spectral version)"]
    
    Feature["librosa.feature<br/>rms (energy calculation)"]
    
    Util["librosa.util<br/>fix_length, match_events,<br/>match_intervals"]
    
    Effects --> Core
    Effects --> Decompose
    Effects --> Feature
    Effects --> Util
    
    Note1["Effects wraps decompose.hpss<br/>to operate directly on waveforms"]
    Decompose -.-> Note1
    
    Note2["RMS used for silence detection<br/>in trim and split"]
    Feature -.-> Note2
```

**Dependency Relationships:**
- **Core module**: Provides fundamental transforms (STFT/ISTFT, phase vocoder) and sample/frame conversions
- **Decompose module**: Effects functions wrap spectrogram-based decomposition for waveform output
- **Feature module**: RMS energy measurement for silence detection algorithms
- **Util module**: Array operations and event matching for interval-based processing

Sources: [librosa/effects.py:39-42](), [librosa/effects.py:129-141](), [librosa/effects.py:597](), [librosa/effects.py:546]()

---

# Page: Time and Pitch Manipulation

# Time and Pitch Manipulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [librosa/effects.py](librosa/effects.py)
- [librosa/onset.py](librosa/onset.py)
- [tests/test_effects.py](tests/test_effects.py)

</details>



This page documents the audio manipulation functions in librosa that allow users to modify the temporal and pitch characteristics of audio signals. The primary focus is on time stretching (changing playback speed without affecting pitch) and pitch shifting (changing pitch without affecting duration). These functions serve as fundamental building blocks for various audio transformation tasks.

For information about source separation (harmonic/percussive separation), see [Audio Effects and Transformations](#7) and [Source Separation](#7.2).

## Core Concepts

Time and pitch manipulation are achieved through spectral processing techniques that operate on the time-frequency representation of audio signals. Librosa implements these manipulations using the Short-Time Fourier Transform (STFT) and phase vocoder techniques.

```mermaid
flowchart LR
    subgraph "Input Audio"
        y["Audio Signal y"]
        sr["Sample Rate sr"]
    end

    subgraph "Time-Pitch Transformations"
        time_stretch["time_stretch()"]
        pitch_shift["pitch_shift()"]
        phase_vocoder["phase_vocoder()"]
    end

    subgraph "Output Audio"
        y_transformed["Modified Audio"]
    end

    y --> time_stretch
    y --> pitch_shift
    sr --> pitch_shift
    pitch_shift --> time_stretch
    time_stretch --> phase_vocoder
    phase_vocoder --> y_transformed
```

Sources: [librosa/effects.py:338-396](), [librosa/effects.py:399-487]()

## Time Stretching

The `time_stretch` function allows changing the speed of an audio signal without affecting its pitch. This is particularly useful for tempo adjustment while preserving melodic and harmonic content.

### Implementation

Time stretching is implemented using the phase vocoder technique, which:
1. Computes the Short-Time Fourier Transform (STFT) of the input signal
2. Modifies the phase advancement between frames to achieve the desired stretch
3. Inverts the modified STFT to obtain the time-stretched signal

### Function Signature and Parameters

```python
def time_stretch(y, *, rate, **kwargs):
    """Time-stretch an audio series by a fixed rate."""
```

Key parameters:
- `y`: Audio time series (can be multi-channel)
- `rate`: Stretch factor (rate > 1 speeds up, rate < 1 slows down)
- `**kwargs`: Additional parameters passed to `librosa.stft`

Return value:
- `y_stretch`: Audio time series stretched by the specified rate

Sources: [librosa/effects.py:338-396]()

### Examples and Behavior

The output length of the transformed signal is inversely proportional to the rate parameter. For example:

| Rate | Effect on Signal | Output Length |
|------|------------------|---------------|
| 0.5  | Half speed (slower) | ~2× original length |
| 1.0  | No change | Same as original |
| 2.0  | Double speed (faster) | ~0.5× original length |

Tests show that the duration ratio between the input and output signals closely matches the intended rate:

```mermaid
gantt
    title "Time Stretching Example (visualization of durations)"
    dateFormat s
    axisFormat %S
    
    section "Original Signal"
    Duration (1.0×): 0, 5s
    
    section "Slower (rate=0.5)"
    Duration (2.0×): 0, 10s
    
    section "Faster (rate=2.0)"
    Duration (0.5×): 0, 2.5s
```

Sources: [librosa/effects.py:338-396](), [tests/test_effects.py:47-58]()

## Pitch Shifting

The `pitch_shift` function changes the pitch of an audio signal without affecting its duration. This is useful for key transposition, harmonization, and creative sound design.

### Implementation

Pitch shifting in librosa is implemented through a combination of time stretching and resampling:
1. Time stretch the signal by a factor related to the desired pitch shift
2. Resample the time-stretched signal to restore the original duration
3. The resulting signal has the same duration but a different pitch

### Function Signature and Parameters

```python
def pitch_shift(y, *, sr, n_steps, bins_per_octave=12, res_type='soxr_hq', scale=False, **kwargs):
    """Shift the pitch of a waveform by n_steps steps."""
```

Key parameters:
- `y`: Audio time series (can be multi-channel)
- `sr`: Sampling rate of the input audio
- `n_steps`: Number of steps to shift (positive or negative)
- `bins_per_octave`: Number of steps per octave (default=12 for semitones)
- `res_type`: Resampling algorithm to use
- `scale`: Whether to scale the resampled signal to match input energy
- `**kwargs`: Additional parameters passed to `librosa.stft`

Return value:
- `y_shift`: Pitch-shifted audio time series with same length as input

Sources: [librosa/effects.py:399-487]()

### Pitch Shifting Formula

The relationship between pitch shifting in semitones and the time stretch rate is:

```
rate = 2^(-n_steps/bins_per_octave)
```

For example, to shift up by 4 semitones (with standard 12 bins per octave):
```
rate = 2^(-4/12) ≈ 0.7937
```

This means we first slow down the audio (time stretch with rate < 1), then resample to the original duration, resulting in a higher pitch.

```mermaid
flowchart TD
    input["Input Audio"]
    stretch["Time Stretch<br>rate = 2^(-n_steps/bins_per_octave)"]
    resample["Resample<br>to Original Duration"]
    output["Pitch-Shifted Audio"]
    
    input --> stretch
    stretch --> resample
    resample --> output
    
    subgraph "Example: Shift Up 4 Semitones"
        rate["Calculate rate:<br>2^(-4/12) ≈ 0.7937"]
        stretch_ex["Slow down by playing at 0.7937× speed<br>(makes audio longer)"]
        resample_ex["Resample to original duration<br>(preserves slower frequency content<br>at original duration = higher pitch)"]
    end
```

Sources: [librosa/effects.py:399-487](), [tests/test_effects.py:76-100]()

### Common Pitch Shifting Intervals

| n_steps | Musical Interval | Effect |
|---------|------------------|--------|
| +12 | Octave up | Doubles the frequency |
| +7 | Perfect fifth up | 1.5× the frequency |
| +4 | Major third up | 1.26× the frequency |
| 0 | No change | Original pitch |
| -4 | Major third down | 0.794× the frequency |
| -12 | Octave down | Halves the frequency |

For microtonal adjustments, increase `bins_per_octave`. For example, with `bins_per_octave=24`, `n_steps=1` represents a quarter-tone shift.

Sources: [librosa/effects.py:399-487]()

## Under the Hood: Phase Vocoder

The phase vocoder is the core technique enabling high-quality time stretching. It preserves the spectral characteristics of the signal while modifying its temporal properties.

```mermaid
flowchart LR
    subgraph "Phase Vocoder Pipeline"
        direction TB
        stft["STFT<br>core.stft()"]
        pv["Phase Vocoder<br>core.phase_vocoder()"]
        istft["ISTFT<br>core.istft()"]
    end
    
    y[/"Input Audio y"/] --> stft
    stft --> pv
    pv --> istft
    rate[/"Stretch Rate"/] --> pv
    istft --> y_out[/"Output Audio y_stretch"/]
```

Key implementation details:
1. The stretch factor directly affects how the phases of the complex spectrogram are modified
2. For pitch shifting, the time stretch rate is calculated from the desired pitch shift in steps
3. Both functions support multi-channel audio processing

Sources: [librosa/effects.py:338-396](), [librosa/effects.py:399-487]()

## Code Architecture and Integration

The time and pitch manipulation functions are part of the broader audio effects module in librosa. They build upon the core spectral processing functions and provide high-level interfaces for audio manipulation.

```mermaid
flowchart TD
    subgraph "Effects Module Structure"
        direction LR
        subgraph "Time-Frequency Manipulation"
            time_stretch["time_stretch()"]
            pitch_shift["pitch_shift()"]
        end
        
        subgraph "Source Separation"
            hpss["hpss()"]
            harmonic["harmonic()"]
            percussive["percussive()"]
        end
        
        subgraph "Segmentation"
            trim["trim()"]
            split["split()"]
        end
        
        subgraph "Signal Processing"
            remix["remix()"]
            preemphasis["preemphasis()"]
            deemphasis["deemphasis()"]
        end
    end
    
    core["Core Module<br>(STFT, phase_vocoder)"] --> time_stretch
    core --> pitch_shift
    time_stretch --> pitch_shift
```

Sources: [librosa/effects.py:1-53]()

## Practical Tips and Limitations

### Performance Considerations

- Time stretching and pitch shifting are computationally intensive operations, particularly for long audio signals
- The quality of the transformation depends on the STFT parameters (window size, hop length)
- For extreme stretching or shifting (e.g., rate < 0.25 or rate > 4.0), quality may degrade

### Alternative Approaches

For higher quality transformations, librosa documentation suggests:
- For time stretching: `pyrubberband.pyrb.time_stretch`
- For pitch shifting: `pyrubberband.pyrb.pitch_shift`

These are external implementations using the RubberBand library, which often provides better quality for extreme transformations.

Sources: [librosa/effects.py:362-364](), [librosa/effects.py:450-452]()

## Usage Examples

Here are some common usage patterns:

### Basic Time Stretching

```python
# Double the speed (compress to half duration)
y_fast = librosa.effects.time_stretch(y, rate=2.0)

# Half the speed (extend to double duration)
y_slow = librosa.effects.time_stretch(y, rate=0.5)
```

### Basic Pitch Shifting

```python
# Shift up by a major third (4 semitones)
y_third_up = librosa.effects.pitch_shift(y, sr=sr, n_steps=4)

# Shift down by a perfect fifth (7 semitones)
y_fifth_down = librosa.effects.pitch_shift(y, sr=sr, n_steps=-7)

# Microtonal shift (quarter-tone up)
y_qt_up = librosa.effects.pitch_shift(y, sr=sr, n_steps=1, bins_per_octave=24)
```

Sources: [librosa/effects.py:365-374](), [librosa/effects.py:454-467]()

## Integration with Other Librosa Components

The time and pitch manipulation functions integrate well with other librosa functionality:

1. **Feature Extraction**: Apply feature extraction functions before/after manipulation to analyze changes
2. **Visualization**: Use librosa's display module to visualize the effects of time and pitch manipulation
3. **Rhythm Analysis**: Combine with beat tracking for tempo-synchronized manipulations
4. **Source Separation**: Apply time/pitch manipulation to harmonic or percussive components separately

This flexible integration makes these functions powerful tools in music information retrieval and creative audio processing applications.

Sources: [librosa/effects.py:338-487]()

---

# Page: Source Separation and Signal Processing

# Source Separation and Signal Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [librosa/effects.py](librosa/effects.py)
- [librosa/onset.py](librosa/onset.py)
- [tests/test_effects.py](tests/test_effects.py)

</details>



## Purpose and Scope

This page documents audio-level signal processing effects for source separation and signal conditioning. These functions operate directly on time-domain audio signals and provide convenient wrappers around lower-level spectral operations.

**Covered in this page:**
- Harmonic-Percussive Source Separation (HPSS) wrappers that automate the STFT→decompose→ISTFT pipeline
- Silence detection and removal using energy-based thresholding (`trim`, `split`)
- Pre-emphasis and de-emphasis filtering for spectral shaping

**Related pages:**
- For time-stretching and pitch-shifting, see [Time and Pitch Manipulation](#7.1)
- For low-level HPSS on spectrograms and NMF decomposition, see [Source Separation and Matrix Decomposition](#6.2)
- For onset detection, see [Onset Detection](#5.1)

---

## Harmonic-Percussive Source Separation

Harmonic-Percussive Source Separation (HPSS) decomposes an audio signal into two additive components: harmonic (pitched, sustained sounds) and percussive (transient, rhythmic sounds). The functions in `librosa.effects` provide convenient wrappers that handle the complete audio→audio transformation pipeline.

### HPSS Pipeline Architecture

```mermaid
graph LR
    subgraph "librosa.effects.hpss()"
        Input["Audio Signal y<br/>(time domain)"]
        STFT["core.stft()<br/>Time-Frequency Transform"]
        Decompose["decompose.hpss()<br/>Median Filtering"]
        ISTFT_H["core.istft()<br/>Harmonic STFT"]
        ISTFT_P["core.istft()<br/>Percussive STFT"]
        Output_H["y_harmonic<br/>(time domain)"]
        Output_P["y_percussive<br/>(time domain)"]
    end
    
    Input --> STFT
    STFT --> Decompose
    Decompose --> |"stft_harm"| ISTFT_H
    Decompose --> |"stft_perc"| ISTFT_P
    ISTFT_H --> Output_H
    ISTFT_P --> Output_P
```

**Sources:** [librosa/effects.py:66-163]()

### Core HPSS Functions

The effects module provides three functions for HPSS:

| Function | Purpose | Returns | Use Case |
|----------|---------|---------|----------|
| `hpss(y, ...)` | Full separation | `(y_harmonic, y_percussive)` | When both components are needed |
| `harmonic(y, ...)` | Harmonic only | `y_harmonic` | Isolate pitched/melodic content |
| `percussive(y, ...)` | Percussive only | `y_percussive` | Isolate drums/transients |

All three functions share the same STFT parameters and delegate separation logic to `librosa.decompose.hpss()`.

**Sources:** [librosa/effects.py:66-163](), [librosa/effects.py:166-249](), [librosa/effects.py:252-335]()

### HPSS Parameters

```mermaid
graph TB
    subgraph "STFT Parameters"
        n_fft["n_fft<br/>(default: 2048)"]
        hop_length["hop_length<br/>(default: n_fft/4)"]
        win_length["win_length<br/>(default: n_fft)"]
        window["window<br/>(default: 'hann')"]
        center["center<br/>(default: True)"]
        pad_mode["pad_mode<br/>(default: 'constant')"]
    end
    
    subgraph "Separation Parameters"
        kernel_size["kernel_size<br/>(default: 31)<br/>Median filter size"]
        power["power<br/>(default: 2.0)<br/>Magnitude exponent"]
        mask["mask<br/>(default: False)<br/>Binary vs soft masking"]
        margin["margin<br/>(default: 1.0)<br/>Separation strength"]
    end
    
    subgraph "Effects Module Functions"
        hpss_func["hpss(y, ...)"]
        harmonic_func["harmonic(y, ...)"]
        percussive_func["percussive(y, ...)"]
    end
    
    kernel_size --> hpss_func
    power --> hpss_func
    mask --> hpss_func
    margin --> hpss_func
    n_fft --> hpss_func
    
    hpss_func --> harmonic_func
    hpss_func --> percussive_func
```

**Key parameters:**

- **`kernel_size`**: Can be scalar (same for both axes) or tuple `(n_harm, n_perc)` for independent control
  - Larger harmonic kernel → smoother harmonic extraction
  - Larger percussive kernel → cleaner transient isolation
  
- **`margin`**: Controls separation aggressiveness. Can be scalar or tuple `(margin_harm, margin_perc)`
  - Values > 1.0 → stricter separation (more residual energy discarded)
  - Default 1.0 → balanced separation
  
- **`power`**: Magnitude exponent before median filtering
  - Higher values → sharper separation at the cost of more artifacts

**Sources:** [librosa/effects.py:66-163]()

### Implementation Details

The HPSS wrapper functions ensure output waveforms match input length:

```mermaid
graph TD
    Input["Input audio y<br/>shape=(..., n)"]
    STFT_Op["core.stft(y, ...)<br/>Returns complex spectrogram"]
    HPSS_Op["decompose.hpss(stft, ...)<br/>Returns (stft_harm, stft_perc)"]
    ISTFT_H["core.istft(stft_harm, ..., length=y.shape[-1])<br/>Length-matched reconstruction"]
    ISTFT_P["core.istft(stft_perc, ..., length=y.shape[-1])<br/>Length-matched reconstruction"]
    Output["Harmonic and Percussive<br/>both shape=(..., n)"]
    
    Input --> STFT_Op
    STFT_Op --> HPSS_Op
    HPSS_Op --> ISTFT_H
    HPSS_Op --> ISTFT_P
    ISTFT_H --> Output
    ISTFT_P --> Output
```

The `length` parameter in `istft()` ensures the output has exactly the same number of samples as the input, compensating for any edge effects from windowing and overlap-add reconstruction.

**Sources:** [librosa/effects.py:128-163]()

---

## Silence Detection and Removal

The effects module provides functions for detecting and removing silent regions based on energy thresholding. These operate by computing frame-wise RMS energy and comparing against a threshold in decibels.

### Silence Detection Pipeline

```mermaid
graph TD
    subgraph "_signal_to_frame_nonsilent()"
        Audio["Audio signal y"]
        RMS["feature.rms(y, frame_length, hop_length)<br/>Compute frame energy"]
        DB["core.amplitude_to_db(mse)<br/>Convert to decibels"]
        Aggregate["np.apply_over_axes(aggregate, db)<br/>Combine channels if multi-channel"]
        Threshold["db > -top_db<br/>Boolean mask"]
        NonSilent["non_silent array<br/>shape=(n_frames,)<br/>dtype=bool"]
    end
    
    Audio --> RMS
    RMS --> DB
    DB --> Aggregate
    Aggregate --> Threshold
    Threshold --> NonSilent
    
    subgraph "Consumers"
        Trim["trim(y, ...)<br/>Find first/last non-silent<br/>Return trimmed signal"]
        Split["split(y, ...)<br/>Find all transitions<br/>Return intervals"]
    end
    
    NonSilent --> Trim
    NonSilent --> Split
```

**Sources:** [librosa/effects.py:553-609]()

### Trim Function

The `trim()` function removes leading and trailing silence from an audio signal.

**Function signature:**
```python
trim(y, *, top_db=60, ref=np.max, frame_length=2048, 
     hop_length=512, aggregate=np.max) -> (y_trimmed, index)
```

**Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `y` | `np.ndarray` | required | Audio signal (multi-channel supported) |
| `top_db` | `float` | `60` | Threshold in dB below reference |
| `ref` | `float` or `Callable` | `np.max` | Reference amplitude (peak by default) |
| `frame_length` | `int` | `2048` | Samples per analysis frame |
| `hop_length` | `int` | `512` | Samples between frames |
| `aggregate` | `Callable` | `np.max` | Channel aggregation function |

**Returns:**
- `y_trimmed`: Trimmed audio signal
- `index`: `np.ndarray([start, end])` sample indices of non-silent region

**Algorithm:**

1. Compute frame-wise non-silent indicator using `_signal_to_frame_nonsilent()`
2. Find first and last non-silent frames using `np.flatnonzero()`
3. Convert frame indices to sample indices using `core.frames_to_samples()`
4. Extract and return the corresponding slice of the audio

**Sources:** [librosa/effects.py:612-695]()

### Split Function

The `split()` function identifies all non-silent intervals in an audio signal.

**Function signature:**
```python
split(y, *, top_db=60, ref=np.max, frame_length=2048,
      hop_length=512, aggregate=np.max) -> intervals
```

**Returns:**
- `intervals`: `np.ndarray` of shape `(m, 2)` where `intervals[i] = [start_i, end_i]` are sample indices

**Algorithm:**

```mermaid
graph TD
    NonSilent["non_silent boolean array<br/>from _signal_to_frame_nonsilent()"]
    Diff["np.diff(non_silent.astype(int))<br/>Find transitions"]
    Edges["np.flatnonzero(diff)<br/>Transition frame indices"]
    Boundary["Adjust for first/last frame<br/>if they are non-silent"]
    FrameToSample["core.frames_to_samples(edges, hop_length)<br/>Convert to sample indices"]
    Clip["np.minimum(edges, y.shape[-1])<br/>Clip to signal duration"]
    Reshape["edges.reshape((-1, 2))<br/>Pair start/end boundaries"]
    
    NonSilent --> Diff
    Diff --> Edges
    Edges --> Boundary
    Boundary --> FrameToSample
    FrameToSample --> Clip
    Clip --> Reshape
```

**Sources:** [librosa/effects.py:698-765]()

### Silence Detection Parameters

**`top_db` interpretation:**
- Defines silence as regions `top_db` decibels below `ref`
- Positive values: threshold = `ref - top_db`
- Negative values: threshold = `ref + |top_db|` (only makes sense if `ref` is not `np.max`)

**`ref` options:**
- `np.max` (default): Reference is the peak RMS value in the signal
- Explicit float: Fixed reference level in amplitude units
- Other callable: Custom reference computation

**Important note:** If the entire signal has uniform RMS (e.g., pure silence), no trimming occurs with default `ref=np.max`. Use an explicit `ref` value for silent signals.

**Sources:** [librosa/effects.py:612-695]()

---

## Pre-emphasis and De-emphasis Filtering

Pre-emphasis is a first-order high-pass filter that amplifies high frequencies relative to low frequencies. This is commonly used before computing MFCCs to balance the spectral envelope and improve numerical conditioning.

### Filter Transfer Functions

```mermaid
graph LR
    subgraph "Pre-emphasis"
        X1["x[n]"] 
        Delay1["z^-1<br/>(one sample delay)"]
        Mult1["× coef"]
        Sub["−"]
        Y1["y[n] = x[n] - coef·x[n-1]"]
        
        X1 --> Sub
        X1 --> Delay1
        Delay1 --> Mult1
        Mult1 --> Sub
        Sub --> Y1
    end
    
    subgraph "De-emphasis"
        Y2["y[n]"]
        Delay2["z^-1<br/>(one sample delay)"]
        Mult2["× coef"]
        Add["Σ"]
        X2["x[n] = y[n] + coef·x[n-1]"]
        
        Y2 --> Add
        Add --> X2
        X2 --> Delay2
        Delay2 --> Mult2
        Mult2 --> Add
    end
```

**Sources:** [librosa/effects.py:798-891](), [librosa/effects.py:914-1002]()

### Pre-emphasis Function

**Function signature:**
```python
preemphasis(y, *, coef=0.97, zi=None, return_zf=False) -> y_out [, zf]
```

**Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `y` | `np.ndarray` | required | Audio signal (multi-channel supported) |
| `coef` | `float` | `0.97` | Pre-emphasis coefficient (0 to 1) |
| `zi` | `float` or `np.ndarray` | `None` | Initial filter state |
| `return_zf` | `bool` | `False` | Whether to return final filter state |

**Coefficient values:**
- `coef=0`: No filtering (signal unchanged)
- `coef=1`: First-order difference (complete DC removal)
- `coef=0.97`: Standard MFCC pre-emphasis (HTK default)

**Filter state management:**

The filter maintains state for streaming/block processing:

```mermaid
graph TD
    Block1["Block 1: y[0:1000]<br/>zi=None (auto-init)"]
    Filter1["preemphasis(y[0:1000], return_zf=True)"]
    Output1["y_filt_1, zf_1"]
    
    Block2["Block 2: y[1000:2000]<br/>zi=zf_1 (from previous)"]
    Filter2["preemphasis(y[1000:2000], zi=zf_1, return_zf=True)"]
    Output2["y_filt_2, zf_2"]
    
    Combine["np.concatenate([y_filt_1, y_filt_2])<br/>Equivalent to processing y[0:2000] in one call"]
    
    Block1 --> Filter1
    Filter1 --> Output1
    Output1 --> Block2
    Block2 --> Filter2
    Filter2 --> Output2
    Output1 --> Combine
    Output2 --> Combine
```

**Default initialization:**
When `zi=None`, the filter state is initialized as `zi = 2*y[0] - y[1]` to implement linear extrapolation and minimize edge effects.

**Sources:** [librosa/effects.py:798-891]()

### De-emphasis Function

**Function signature:**
```python
deemphasis(y, *, coef=0.97, zi=None, return_zf=False) -> y_out [, zf]
```

De-emphasis inverts the pre-emphasis operation. If `x = deemphasis(preemphasis(y, coef=c), coef=c)`, then `x ≈ y`.

**Filter equation:**
```
x[n] = y[n] + coef * x[n-1]
```

This is an IIR filter (feedback structure) compared to pre-emphasis which is FIR (feedforward).

**Default initialization:**
When `zi=None`, the initial state is computed as `zi = ((2 - coef) * y[0] - y[1]) / (3 - coef)`, which corresponds to the transformed pre-emphasis initial condition.

**Sources:** [librosa/effects.py:914-1002]()

### Implementation via scipy.signal.lfilter

Both pre-emphasis and de-emphasis use `scipy.signal.lfilter` internally:

```mermaid
graph TD
    Input["Input signal y<br/>Filter coefficients (b, a)<br/>Initial state zi"]
    
    subgraph "Pre-emphasis"
        Coef_B1["b = [1.0, -coef]<br/>(FIR coefficients)"]
        Coef_A1["a = [1.0]<br/>(no feedback)"]
        Filter1["scipy.signal.lfilter(b, a, y, zi=zi)"]
        Output1["y_out, zf"]
    end
    
    subgraph "De-emphasis"
        Coef_B2["b = [1.0, -coef]<br/>(numerator)"]
        Coef_A2["a = [1.0]<br/>(denominator - inverted)"]
        Filter2["scipy.signal.lfilter(a, b, y, zi=zi)<br/>(note: a and b swapped)"]
        Adjust["Subtract linear extrapolation term<br/>if zi was None"]
        Output2["y_out, zf"]
    end
    
    Input --> Coef_B1
    Input --> Coef_A1
    Coef_B1 --> Filter1
    Coef_A1 --> Filter1
    
    Input --> Coef_B2
    Input --> Coef_A2
    Coef_B2 --> Filter2
    Coef_A2 --> Filter2
    Filter2 --> Adjust
    Adjust --> Output2
```

**Sources:** [librosa/effects.py:874-891](), [librosa/effects.py:983-1002]()

---

## Multi-Channel Support

All functions in this module support multi-channel audio processing:

| Function | Multi-channel Behavior | Notes |
|----------|------------------------|-------|
| `hpss()` | Processes each channel independently | Shape `(..., n)` → `(..., n)` |
| `harmonic()` | Processes each channel independently | Shape `(..., n)` → `(..., n)` |
| `percussive()` | Processes each channel independently | Shape `(..., n)` → `(..., n)` |
| `trim()` | Aggregates across channels for detection | Uses `aggregate` function (default: `np.max`) |
| `split()` | Aggregates across channels for detection | Uses `aggregate` function (default: `np.max`) |
| `preemphasis()` | Processes each channel independently | Maintains separate state per channel |
| `deemphasis()` | Processes each channel independently | Maintains separate state per channel |

**Aggregation in silence detection:**

For `trim()` and `split()`, the `aggregate` parameter controls how energy is combined across channels when determining silence. The default `np.max` means a frame is considered non-silent if *any* channel exceeds the threshold.

**Sources:** [librosa/effects.py:66-1002](), [tests/test_effects.py:161-177](), [tests/test_effects.py:259-269]()

---

## Code Entity Reference

```mermaid
graph TB
    subgraph "librosa.effects module"
        HPSS["hpss(y, ...)<br/>[effects.py:66-163]"]
        Harmonic["harmonic(y, ...)<br/>[effects.py:166-249]"]
        Percussive["percussive(y, ...)<br/>[effects.py:252-335]"]
        Trim["trim(y, ...)<br/>[effects.py:612-695]"]
        Split["split(y, ...)<br/>[effects.py:698-765]"]
        Preemph["preemphasis(y, ...)<br/>[effects.py:798-891]"]
        Deemph["deemphasis(y, ...)<br/>[effects.py:914-1002]"]
        Helper["_signal_to_frame_nonsilent(y, ...)<br/>[effects.py:553-609]"]
    end
    
    subgraph "librosa.core dependencies"
        CoreSTFT["core.stft()"]
        CoreISTFT["core.istft()"]
        CoreFrameConv["core.frames_to_samples()"]
        CoreAmpDB["core.amplitude_to_db()"]
        CoreToMono["core.to_mono()"]
    end
    
    subgraph "librosa.decompose dependencies"
        DecomposeHPSS["decompose.hpss()"]
    end
    
    subgraph "librosa.feature dependencies"
        FeatureRMS["feature.rms()"]
    end
    
    subgraph "External dependencies"
        ScipyLFilter["scipy.signal.lfilter()"]
    end
    
    HPSS --> CoreSTFT
    HPSS --> DecomposeHPSS
    HPSS --> CoreISTFT
    
    Harmonic --> CoreSTFT
    Harmonic --> DecomposeHPSS
    Harmonic --> CoreISTFT
    
    Percussive --> CoreSTFT
    Percussive --> DecomposeHPSS
    Percussive --> CoreISTFT
    
    Helper --> FeatureRMS
    Helper --> CoreAmpDB
    
    Trim --> Helper
    Trim --> CoreFrameConv
    
    Split --> Helper
    Split --> CoreFrameConv
    
    Preemph --> ScipyLFilter
    Deemph --> ScipyLFilter
```

**Sources:** [librosa/effects.py:1-1003]()

---

# Page: Visualization

# Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [librosa/display.py](librosa/display.py)
- [tests/test_display.py](tests/test_display.py)

</details>



The visualization module in librosa provides tools for displaying audio data, features, and other analytical results through intuitive visualizations. This module serves as the bridge between librosa's audio processing capabilities and matplotlib's plotting functionality, enabling users to create informative visualizations of audio analysis results.

This document covers the visualization capabilities in librosa, including spectrogram displays, waveform visualization, axis formatting, and utility functions. For information about specific audio feature extraction see [Feature Extraction](#4).

## Core Components

The visualization system in librosa is centered around two main display functions, along with specialized formatters for axis labels and utility functions:

```mermaid
graph TD
    Display["librosa.display"] --> VisFunc["Visualization Functions"]
    Display --> AxisFormat["Axis Formatters"]
    Display --> Misc["Miscellaneous"]
    
    VisFunc --> specshow["specshow()"]
    VisFunc --> waveshow["waveshow()"]
    
    AxisFormat --> TimeAxis["Time Formatters"]
    AxisFormat --> FreqAxis["Frequency Formatters"]
    AxisFormat --> NoteAxis["Note Formatters"]
    AxisFormat --> OtherAxis["Other Formatters"]
    
    TimeAxis --> TimeFormatter["TimeFormatter"]
    
    FreqAxis --> LogHzFormatter["LogHzFormatter"]
    
    NoteAxis --> NoteFormatter["NoteFormatter"]
    NoteAxis --> SvaraFormatter["SvaraFormatter"]
    NoteAxis --> FJSFormatter["FJSFormatter"]
    NoteAxis --> ChromaFormatter["ChromaFormatter"]
    NoteAxis --> ChromaSvaraFormatter["ChromaSvaraFormatter"]
    NoteAxis --> ChromaFJSFormatter["ChromaFJSFormatter"]
    
    OtherAxis --> TonnetzFormatter["TonnetzFormatter"]
    
    Misc --> cmap["cmap()"]
    Misc --> AdaptiveWaveplot["AdaptiveWaveplot"]
```

Sources: [librosa/display.py:1-79]()

## Data Flow for Visualization

Librosa's visualization functions work with various types of audio data, from raw waveforms to complex spectral features:

```mermaid
flowchart LR
    Audio["Audio Signal (y, sr)"] --> A["Time-Domain Processing"]
    Audio --> B["Frequency-Domain Processing"]
    
    A --> A1["Raw Waveform"]
    A --> A2["Temporal Features"]
    
    B --> B1["STFT / CQT / Mel"]
    B --> B2["Spectral Features"]
    
    A1 --> C1["waveshow()"]
    A2 --> C2["specshow()"]
    B1 --> C2
    B2 --> C2
    
    C1 --> D["Matplotlib Figure"]
    C2 --> D
```

Sources: [librosa/display.py:924-1258](), [librosa/display.py:1834-2096]()

## Main Visualization Functions

### specshow

The `specshow` function is the primary tool for visualizing spectrogram-like data. It handles a wide variety of spectral representations including STFTs, mel spectrograms, chromagrams, and other feature matrices.

```python
librosa.display.specshow(data, x_axis=None, y_axis=None, sr=22050, hop_length=512, ...)
```

Key features:
- Flexible axis formatting with time, frequency, note, and other scales
- Automatic colormap selection based on data characteristics
- Rich customization options to control visual appearance
- Seamless integration with matplotlib

#### Axis Types

The `specshow` function supports multiple axis types through the `x_axis` and `y_axis` parameters:

| Category | Axis Types | Description |
|----------|------------|-------------|
| Time | `'time'`, `'h'`, `'m'`, `'s'`, `'ms'`, `'lag'` | Time displays in hours, minutes, seconds, milliseconds, or lag |
| Frequency | `'linear'`, `'log'`, `'hz'`, `'mel'`, `'cqt_hz'` | Frequency displays in linear or logarithmic scales |
| Pitch | `'chroma'`, `'cqt_note'`, `'fft_note'`, `'svara'` | Pitch displays using note names, svara names, or chroma classes |
| Other | `'tempo'`, `'frames'`, `'tonnetz'` | Specialized displays for other features |

Sources: [librosa/display.py:924-1258](), [librosa/display.py:879-913]()

### waveshow

The `waveshow` function visualizes audio waveforms in the time domain, with adaptive resolution based on the zoom level:

```python
librosa.display.waveshow(y, sr=22050, max_points=11025, axis='time', ...)
```

Key features:
- Adaptive display that shows individual samples when zoomed in
- Envelope display when zoomed out to maintain performance
- Support for both mono and stereo audio signals
- Time axis formatting options

Sources: [librosa/display.py:1834-2096]()

## Axis Formatters

Librosa includes specialized formatter classes that control how axis ticks are labeled. These formatters are automatically selected by `specshow` based on the axis type, but can also be used directly with matplotlib.

```mermaid
graph TD
    specshow["specshow()"] --> xaxis["x_axis parameter"]
    specshow --> yaxis["y_axis parameter"]
    
    xaxis --> xt["Time formatters"]
    xaxis --> xf["Frequency formatters"]
    xaxis --> xn["Note formatters"]
    xaxis --> xo["Other formatters"]
    
    yaxis --> yt["Time formatters"]
    yaxis --> yf["Frequency formatters"]
    yaxis --> yn["Note formatters"]
    yaxis --> yo["Other formatters"]
    
    xt --> TimeFormatter["TimeFormatter"]
    yt --> TimeFormatter["TimeFormatter"]
    
    xf --> LogHzFormatter["LogHzFormatter"]
    yf --> LogHzFormatter["LogHzFormatter"]
    
    xn --> ChromaFormatter["ChromaFormatter"]
    yn --> NoteFormatter["NoteFormatter"] 
    yn --> ChromaFormatter["ChromaFormatter"]
    
    xo --> TonnetzFormatter["TonnetzFormatter"]
    yo --> TonnetzFormatter["TonnetzFormatter"]
```

### Time Formatters

The `TimeFormatter` class handles time-based axis labels, automatically adjusting between milliseconds, seconds, minutes, and hours depending on the time scale:

```python
ax.xaxis.set_major_formatter(librosa.display.TimeFormatter(lag=False, unit=None))
```

Sources: [librosa/display.py:83-184]()

### Note and Frequency Formatters

Several formatters exist for musical representations:

- `NoteFormatter`: Formats frequency in musical note notation (e.g., C4, A#5)
- `SvaraFormatter`: Formats frequencies using Hindustani or Carnatic svara names
- `FJSFormatter`: Formats frequencies using Functional Just System notation
- `LogHzFormatter`: Formats logarithmic frequency axes in Hz
- `ChromaFormatter`: Formats pitch class (chroma) axes with note names
- `ChromaSvaraFormatter`: Formats chroma axes with svara names
- `ChromaFJSFormatter`: Formats chroma axes with FJS notation

Sources: [librosa/display.py:187-634]()

## Utility Functions and Classes

### cmap

The `cmap` function automatically selects appropriate matplotlib colormaps based on data characteristics:

```python
cmap = librosa.display.cmap(data, robust=True)
```

- Boolean data: grayscale colormap
- Data with both positive and negative values: diverging colormap
- Data with only positive or only negative values: sequential colormap

Sources: [librosa/display.py:804-861]()

### AdaptiveWaveplot

The `AdaptiveWaveplot` class manages dynamic waveform visualization, automatically switching between sample-based display (when zoomed in) and envelope-based display (when zoomed out):

```python
adaptive_plot = librosa.display.waveshow(y, sr=sr)  # Returns an AdaptiveWaveplot instance
```

This class is automatically created and managed by the `waveshow` function, providing efficient visualization regardless of the zoom level.

Sources: [librosa/display.py:638-802]()

## Example Usage

Below are common usage patterns for librosa's visualization functions:

### Basic Spectrogram Display

```python
import matplotlib.pyplot as plt
import librosa
import librosa.display

# Load audio and compute spectrogram
y, sr = librosa.load('audio_file.wav')
D = librosa.amplitude_to_db(np.abs(librosa.stft(y)), ref=np.max)

# Display spectrogram
plt.figure(figsize=(10, 4))
librosa.display.specshow(D, y_axis='log', x_axis='time', sr=sr)
plt.colorbar(format='%+2.0f dB')
plt.title('Spectrogram')
plt.tight_layout()
```

### Mel Spectrogram with Note Axis

```python
# Compute mel spectrogram
S = librosa.feature.melspectrogram(y=y, sr=sr)
S_dB = librosa.amplitude_to_db(S, ref=np.max)

# Display with specific axis formatting
plt.figure(figsize=(10, 4))
librosa.display.specshow(S_dB, y_axis='mel', x_axis='time', sr=sr)
plt.colorbar(format='%+2.0f dB')
plt.title('Mel Spectrogram')
plt.tight_layout()
```

### Waveform Display

```python
# Basic waveform display
plt.figure(figsize=(10, 3))
librosa.display.waveshow(y, sr=sr)
plt.title('Waveform')
plt.tight_layout()

# Zoomed waveform to see samples
plt.figure(figsize=(10, 3))
ax = plt.axes()
librosa.display.waveshow(y, sr=sr, ax=ax)
ax.set(xlim=[1.0, 1.02])  # Zoom to 20ms section
plt.title('Waveform (Zoomed)')
plt.tight_layout()
```

## Integration with Matplotlib

Librosa's visualization functions integrate seamlessly with matplotlib, allowing for:

- Multiple plots in the same figure using subplots
- Customization of plot appearance using matplotlib parameters
- Integration with interactive matplotlib backends
- Creation of complex visualization layouts

All visualization functions accept an optional `ax` parameter to specify the matplotlib axes for drawing, allowing for precise control over plot placement and composition.

Sources: [librosa/display.py:924-1258](), [librosa/display.py:1834-2096](), [tests/test_display.py:726-761]()

---

# Page: Spectrogram and Feature Visualization

# Spectrogram Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [librosa/display.py](librosa/display.py)
- [tests/test_display.py](tests/test_display.py)

</details>



This page documents the spectrogram visualization capabilities in librosa, focusing on the `specshow` function and related utilities. The visualization system provides flexible tools for displaying spectrograms, chromagrams, and other time-frequency representations with appropriate axis formatting. For waveform visualization, see [Waveform Visualization](#8.2).

## Overview

Librosa's visualization module provides tools to display audio analysis results in a meaningful and informative way. The `specshow` function is the cornerstone of spectrogram visualization, offering extensive customization options for different types of spectral representations.

```mermaid
graph TD
    subgraph "Audio Analysis Pipeline"
        Audio["Audio Input"] --> Transform["Time-Frequency Transform"]
        Transform --> Feature["Feature Extraction"]
        Feature --> Viz["Visualization"]
    end
    
    subgraph "Visualization System"
        specshow["specshow()"] --> Formatting["Axis Formatting"]
        specshow --> ColorMapping["Colormap Selection"]
        specshow --> Coordinates["Coordinate Mapping"]
        
        Formatting --> Formatters["Axis Formatters"]
        Formatters --> TimeF["TimeFormatter"]
        Formatters --> NoteF["NoteFormatter"]
        Formatters --> ChromaF["ChromaFormatter"]
        Formatters --> OtherF["Other Formatters"]
    end

    Transform -.-> specshow
    Feature -.-> specshow
```

Sources: [librosa/display.py:924-1258]()

## Basic Usage

The `specshow` function visualizes a matrix (such as a spectrogram) with appropriate axis formatting for audio data. Here's a common pattern for visualizing a spectrogram:

```python
# Compute STFT
D = librosa.stft(y)
# Convert to dB scale
D_db = librosa.amplitude_to_db(np.abs(D), ref=np.max)
# Display the spectrogram
plt.figure(figsize=(10, 4))
librosa.display.specshow(D_db, y_axis='log', x_axis='time', sr=sr)
plt.colorbar(format='%+2.0f dB')
plt.title('Spectrogram')
```

Sources: [librosa/display.py:924-1258]()

## Axis Types

The `specshow` function supports numerous axis types that are specialized for different audio representations. These are specified through the `x_axis` and `y_axis` parameters.

### Frequency Axis Types

| Axis Type | Description |
|-----------|-------------|
| `linear`, `fft`, `hz` | Linear frequency scale in Hz |
| `log` | Logarithmic frequency scale |
| `mel` | Mel scale frequencies |
| `cqt_hz` | Constant-Q transform frequencies in Hz |
| `cqt_note` | Constant-Q transform with note labeling |
| `fft_note` | FFT bins with note labeling |
| `cqt_svara`, `fft_svara` | Using Indian classical music notation (svara) |
| `vqt_fjs` | Variable-Q transform with Functional Just System notation |

### Time Axis Types

| Axis Type | Description |
|-----------|-------------|
| `time` | Automatic time formatting (s, min:sec, etc.) |
| `h` | Time in hours (H:MM:SS format) |
| `m` | Time in minutes (M:SS format) |
| `s` | Time in seconds |
| `ms` | Time in milliseconds |
| `lag` | Lag time (time past midpoint counts as negative) |
| `lag_h`, `lag_m`, `lag_s`, `lag_ms` | Specific units for lag time |

### Chroma and Other Axis Types

| Axis Type | Description |
|-----------|-------------|
| `chroma` | Pitch class representation |
| `chroma_h`, `chroma_c` | Hindustani or Carnatic svara representation |
| `chroma_fjs` | Functional Just System notation for pitch classes |
| `tonnetz` | Tonnetz representation (harmonic network) |
| `tempo`, `fourier_tempo` | Tempo axis in BPM (beats per minute) |
| `frames` | Frame count axis |

Sources: [librosa/display.py:873-897](), [librosa/display.py:924-1007]()

## Visualization Pipeline

```mermaid
flowchart TD
    data["Input Data Matrix"] --> converter["Convert Complex to Magnitude\n(if needed)"]
    converter --> cmapper["Determine Colormap"]
    cmapper --> coordX["Map X-Coordinates"]
    cmapper --> coordY["Map Y-Coordinates"]
    coordX --> plot["Create pcolormesh Plot"]
    coordY --> plot
    plot --> scaleX["Scale X-Axis"]
    plot --> scaleY["Scale Y-Axis"]
    scaleX --> decorateX["Decorate X-Axis\n(ticks, labels, formatters)"]
    scaleY --> decorateY["Decorate Y-Axis\n(ticks, labels, formatters)"]
    decorateX --> aspect["Set Aspect Ratio\n(if needed)"]
    decorateY --> aspect
    aspect --> output["Return Plot Object"]
```

Sources: [librosa/display.py:924-1258]()

## Axis Formatters

Librosa provides specialized formatter classes that handle the display of axis tick labels. These formatters are automatically selected based on the axis type specified.

```mermaid
classDiagram
    class mplticker.Formatter {
        <<Matplotlib Base Class>>
    }
    
    class TimeFormatter {
        +lag: bool
        +unit: str
        +__call__(x, pos)
    }
    
    class NoteFormatter {
        +octave: bool
        +major: bool
        +key: str
        +unicode: bool
        +__call__(x, pos)
    }
    
    class ChromaFormatter {
        +key: str
        +unicode: bool
        +__call__(x, pos)
    }
    
    class LogHzFormatter {
        +major: bool
        +__call__(x, pos)
    }
    
    class TonnetzFormatter {
        +__call__(x, pos)
    }
    
    mplticker.Formatter <|-- TimeFormatter
    mplticker.Formatter <|-- NoteFormatter
    mplticker.Formatter <|-- ChromaFormatter
    mplticker.Formatter <|-- LogHzFormatter
    mplticker.Formatter <|-- TonnetzFormatter
```

Sources: [librosa/display.py:83-635]()

## Colormap Selection

The `cmap` function automatically selects an appropriate colormap based on the input data:

- For boolean data, it uses a black and white colormap
- For data with both positive and negative values, it uses a diverging colormap
- For non-negative or non-positive data, it uses a sequential colormap

```python
cmap = librosa.display.cmap(data)
```

You can also specify a custom colormap directly in `specshow`:

```python
librosa.display.specshow(data, cmap='viridis')
```

Sources: [librosa/display.py:804-861]()

## Key Parameters

Here's a summary of important parameters for `specshow`:

| Parameter | Description |
|-----------|-------------|
| `data` | 2D array to display (e.g., spectrogram) |
| `x_axis`, `y_axis` | Axis types for formatting (see tables above) |
| `sr` | Sample rate (used for time and frequency scaling) |
| `hop_length` | Hop length (for time axis scaling) |
| `n_fft` | FFT size (for frequency axis scaling) |
| `fmin`, `fmax` | Frequency range limits |
| `bins_per_octave` | Number of bins per octave (for CQT displays) |
| `x_coords`, `y_coords` | Optional explicit coordinate values |
| `cmap` | Colormap specification |
| `ax` | Matplotlib axis to plot on |

Sources: [librosa/display.py:924-1146]()

## Advanced Usage Examples

### Visualizing Different Time-Frequency Representations

```python
# Linear frequency spectrogram
plt.subplot(2, 1, 1)
librosa.display.specshow(D_db, y_axis='linear', x_axis='time', sr=sr)
plt.title('Linear-frequency Spectrogram')

# Log frequency spectrogram
plt.subplot(2, 1, 2)
librosa.display.specshow(D_db, y_axis='log', x_axis='time', sr=sr)
plt.title('Log-frequency Spectrogram')
```

### Displaying Chromagrams

```python
# Compute chromagram
chroma = librosa.feature.chroma_stft(y=y, sr=sr)
# Display chromagram
librosa.display.specshow(chroma, y_axis='chroma', x_axis='time')
plt.title('Chromagram')
```

### Beat-Synchronized Features

```python
# Get tempo and beat frames
tempo, beats = librosa.beat.beat_track(y=y, sr=sr)
# Compute beat-synchronized chromagram
chroma_sync = librosa.util.sync(chroma, beats)
# Display with beat-synchronized time coordinates
beat_times = librosa.frames_to_time(beats, sr=sr)
librosa.display.specshow(chroma_sync, x_coords=beat_times, x_axis='time')
```

Sources: [tests/test_display.py:127-223](), [tests/test_display.py:694-716]()

## Integration with Matplotlib

The `specshow` function returns a matplotlib `QuadMesh` object, which can be further customized using matplotlib's methods:

```python
img = librosa.display.specshow(D_db, x_axis='time', y_axis='log')
plt.colorbar(img, format='%+2.0f dB')
```

You can also provide a pre-existing matplotlib axis:

```python
fig, ax = plt.subplots()
img = librosa.display.specshow(D_db, x_axis='time', y_axis='log', ax=ax)
```

When using multiple subplots with shared axes, the formatting is coordinated:

```python
fig, (ax1, ax2) = plt.subplots(nrows=2, sharex=True)
librosa.display.specshow(D_db, ax=ax1, x_axis='time')
librosa.display.waveshow(y, sr=sr, ax=ax2)
```

Sources: [tests/test_display.py:326-334](), [tests/test_display.py:726-761]()

## Common Visualization Patterns

### Mel Spectrograms

```python
# Compute mel spectrogram
M = librosa.feature.melspectrogram(y=y, sr=sr)
M_db = librosa.power_to_db(M, ref=np.max)
# Display mel spectrogram
librosa.display.specshow(M_db, y_axis='mel', x_axis='time', sr=sr)
plt.title('Mel Spectrogram')
```

### Tempograms

```python
# Compute tempogram
tempogram = librosa.feature.tempogram(y=y, sr=sr)
# Display tempogram
librosa.display.specshow(tempogram, y_axis='tempo', x_axis='time', sr=sr)
plt.title('Tempogram')
```

### Harmonic-Percussive Source Separation

```python
# Separate harmonic and percussive components
y_harmonic, y_percussive = librosa.effects.hpss(y)
# Compute spectrograms
D_harmonic = librosa.amplitude_to_db(np.abs(librosa.stft(y_harmonic)), ref=np.max)
D_percussive = librosa.amplitude_to_db(np.abs(librosa.stft(y_percussive)), ref=np.max)
# Display spectrograms
plt.subplot(2, 1, 1)
librosa.display.specshow(D_harmonic, y_axis='log', sr=sr)
plt.title('Harmonic Component')
plt.subplot(2, 1, 2)
librosa.display.specshow(D_percussive, y_axis='log', sr=sr)
plt.title('Percussive Component')
```

Sources: [tests/test_display.py:171-191](), [tests/test_display.py:274-302]()

## Common Issues and Solutions

### Complex Data Handling

When providing complex data (like raw STFT output), `specshow` automatically converts it to magnitude. You can see a warning message:

```python
with warnings.catch_warnings():
    # This will show a warning about complex data
    librosa.display.specshow(D)  # D is complex output from librosa.stft
```

To avoid the warning, manually convert to magnitude before visualization:

```python
D_mag = np.abs(D)
librosa.display.specshow(D_mag)
```

### Auto Aspect Ratio

By default, when displaying data with compatible axis types, `specshow` sets `aspect='equal'`. To disable this behavior:

```python
librosa.display.specshow(data, x_axis='chroma', y_axis='chroma', auto_aspect=False)
```

Sources: [librosa/display.py:1181-1186](), [tests/test_display.py:902-935]()

## Conclusion

Librosa's `specshow` function provides a comprehensive solution for visualizing audio spectrograms and other time-frequency representations. With its flexible axis formatting and integration with matplotlib, it enables clear and informative visualization of audio analysis results.

For more specific information on waveform visualization, refer to the [Waveform Visualization](#8.2) page.

---

# Page: Waveform Visualization

# Waveform Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [librosa/display.py](librosa/display.py)
- [tests/test_display.py](tests/test_display.py)

</details>



This page documents the waveform visualization capabilities in librosa, focusing on how to display audio waveforms effectively. While [Spectrogram Visualization](#8.1) deals with frequency-time representations, this page covers time-domain amplitude visualizations of audio signals.

## Overview

Librosa provides tools for visualizing audio waveforms through the `waveshow` function and the `AdaptiveWaveplot` class. The system intelligently adapts between detailed sample-based views when zoomed in and efficient envelope-based views when zoomed out, ensuring optimal performance and visual clarity regardless of the displayed time scale.

```mermaid
flowchart TD
    A["Audio Signal (y)"] --> B["waveshow()"]
    B --> C["Visualization"]
    B --> D["AdaptiveWaveplot"]
    D --> E["Sample-based View<br>(when zoomed in)"]
    D --> F["Envelope-based View<br>(when zoomed out)"]
    G["Matplotlib Events"] --> D
```

Sources: [librosa/display.py:638-802]()

## The `waveshow` Function

The `waveshow` function is the primary API for creating waveform visualizations in librosa. It handles both mono and stereo audio signals and automatically creates an adaptive visualization that responds to zoom level changes.

While not directly visible in the provided code snippets, we can infer its functionality from the test cases and the `AdaptiveWaveplot` class it uses. The function takes an audio signal, creates both sample-based and envelope-based visualizations, and returns an `AdaptiveWaveplot` object that manages which visualization is displayed based on the current zoom level.

```mermaid
flowchart LR
    A["Input Parameters"] --> B["waveshow()"]
    A --> |"y = audio signal"| B
    A --> |"sr = sample rate"| B
    A --> |"ax = matplotlib axis"| B
    A --> |"max_points = threshold"| B
    A --> |"transpose = orientation"| B
    B --> C["Create Sample Plot"]
    B --> D["Create Envelope Plot"]
    C --> E["AdaptiveWaveplot"]
    D --> E
    E --> F["Return AdaptiveWaveplot Object"]
```

Sources: [tests/test_display.py:552-672]()

## Adaptive Visualization with `AdaptiveWaveplot`

The `AdaptiveWaveplot` class is the core component responsible for dynamically switching between visualization modes based on the current view. It monitors axis limit changes and decides which visualization to display.

### Class Structure

```mermaid
classDiagram
    class AdaptiveWaveplot {
        +times: array
        +samples: array
        +steps: Line2D
        +envelope: PolyCollection
        +sr: float
        +max_samples: int
        +transpose: bool
        +cid: Optional[int]
        +ax: Optional[Axes]
        +__init__(times, y, steps, envelope, sr, max_samples, transpose)
        +__del__()
        +connect(ax, signal)
        +disconnect(strict)
        +update(ax)
    }
```

Sources: [librosa/display.py:638-802]()

### Constructor Parameters

The `AdaptiveWaveplot` class accepts several parameters:

- `times`: Array of time indices (in seconds) for each sample
- `y`: Array containing the (monophonic) wave samples
- `steps`: The matplotlib artist for sample-based visualization
- `envelope`: The matplotlib artist for envelope-based visualization
- `sr`: The sampling rate of the audio
- `max_samples`: Maximum number of samples to use for sample-based display
- `transpose`: Whether to display the wave vertically instead of horizontally

Sources: [librosa/display.py:681-699]()

### Visualization Modes

The `AdaptiveWaveplot` class manages two visualization modes:

1. **Sample-based visualization**: Shows individual audio samples when zoomed in (≤ `max_samples` visible)
2. **Envelope-based visualization**: Shows the signal envelope when zoomed out (> `max_samples` visible)

```mermaid
flowchart TD
    A["Axis View Changed"] --> B{"Is view width ≤ max_samples?"}
    B -->|"Yes"| C["Show Sample-based View<br>(steps.set_visible(True))"]
    B -->|"No"| D["Show Envelope-based View<br>(envelope.set_visible(True))"]
    C --> E["Hide Envelope View<br>(envelope.set_visible(False))"]
    D --> F["Hide Sample View<br>(steps.set_visible(False))"]
    E --> G["Draw Canvas"]
    F --> G
```

Sources: [librosa/display.py:756-801]()

## Connection to Matplotlib Events

The `AdaptiveWaveplot` class connects to matplotlib axis events to monitor view changes:

```mermaid
sequenceDiagram
    participant User
    participant Axes as "Matplotlib Axes"
    participant AdaptiveWaveplot
    
    User->>Axes: Zoom or pan
    Axes->>AdaptiveWaveplot: "xlim_changed" signal
    AdaptiveWaveplot->>AdaptiveWaveplot: update()
    AdaptiveWaveplot->>AdaptiveWaveplot: Determine visible range
    AdaptiveWaveplot->>AdaptiveWaveplot: Select appropriate view
    AdaptiveWaveplot->>Axes: Update visualization
```

Sources: [librosa/display.py:705-733](), [librosa/display.py:734-755]()

## Implementation Details

### Internal Helper Function

The `__envelope` function (not a public API) computes the max-envelope of non-overlapping frames of an audio signal. This is used for the envelope-based visualization when zoomed out.

```python
def __envelope(x, hop):
    """Compute the max-envelope of non-overlapping frames of x at length hop
    
    x is assumed to be multi-channel, of shape (n_channels, n_samples).
    """
    x_frame = np.abs(util.frame(x, frame_length=hop, hop_length=hop))
    return x_frame.max(axis=1)
```

Sources: [librosa/display.py:864-870]()

### Connection Management

The `AdaptiveWaveplot` class provides methods to connect and disconnect from matplotlib axes:

- `connect(ax, signal)`: Connects the adaptor to an axes object
- `disconnect(strict)`: Disconnects the adaptor's update callback

This allows the visualization to respond to user interactions (zooming/panning) and automatically update the display accordingly.

Sources: [librosa/display.py:705-755]()

## Usage Examples

### Basic Mono Waveform Visualization

```python
import matplotlib.pyplot as plt
import librosa
import librosa.display

# Load audio file
y, sr = librosa.load(librosa.ex('choice'))

# Create figure and axis
fig, ax = plt.subplots()

# Display waveform
librosa.display.waveshow(y, sr=sr, ax=ax)

# Add labels
ax.set(title='Waveform', xlabel='Time (s)', ylabel='Amplitude')
```

Sources: [tests/test_display.py:552-559]()

### Stereo Waveform Visualization

```python
import matplotlib.pyplot as plt
import librosa
import librosa.display
import librosa.util

# Load audio file
y, sr = librosa.load(librosa.ex('choice'))

# Create stereo signal (for demonstration)
ys = librosa.util.stack([y, 2 * y])

# Create figure and axis
fig, ax = plt.subplots()

# Display stereo waveform
librosa.display.waveshow(ys, sr=sr, ax=ax)

# Add labels
ax.set(title='Stereo Waveform', xlabel='Time (s)', ylabel='Amplitude')
```

Sources: [tests/test_display.py:642-648]()

### Vertical Waveform Visualization

```python
import matplotlib.pyplot as plt
import librosa
import librosa.display

# Load audio file
y, sr = librosa.load(librosa.ex('choice'))

# Create figure and axis
fig, ax = plt.subplots()

# Display vertical waveform
librosa.display.waveshow(y, sr=sr, ax=ax, transpose=True)

# Add labels
ax.set(title='Vertical Waveform', xlabel='Amplitude', ylabel='Time (s)')
```

Sources: [tests/test_display.py:569-573]()

## Integration with Other Visualizations

Waveform visualization can be combined with other visualization types, such as spectrograms, to provide a comprehensive view of audio signals.

```mermaid
flowchart TD
    A["Audio Signal (y)"] --> B["waveshow()"]
    A --> C["stft()"]
    C --> D["specshow()"]
    B --> E["Waveform Visualization"]
    D --> F["Spectrogram Visualization"]
    G["Combined Plot<br>(subplots)"] --> E
    G --> F
```

### Combined Waveform and Spectrogram Example

```python
import matplotlib.pyplot as plt
import librosa
import librosa.display
import numpy as np

# Load audio file
y, sr = librosa.load(librosa.ex('choice'))

# Compute STFT
S = librosa.stft(y)
S_db = librosa.amplitude_to_db(np.abs(S), ref=np.max)

# Create figure with two subplots
fig, (ax1, ax2) = plt.subplots(nrows=2, sharex=True, figsize=(10, 8))

# Display waveform on top subplot
librosa.display.waveshow(y, sr=sr, ax=ax1)
ax1.set(title='Waveform', ylabel='Amplitude')
ax1.label_outer()  # Hide x-axis label for top subplot

# Display spectrogram on bottom subplot
librosa.display.specshow(S_db, x_axis='time', y_axis='hz', sr=sr, ax=ax2)
ax2.set(title='Spectrogram', ylabel='Frequency (Hz)')

# Add colorbar
fig.colorbar(ax2.collections[0], ax=ax2, format='%+2.0f dB')
```

Sources: [tests/test_display.py:726-741](), [tests/test_display.py:746-761]()

## Technical Considerations

### Performance Optimization

The adaptive visualization system in `AdaptiveWaveplot` is designed to optimize performance:

- When zoomed out, showing all samples would be inefficient and visually cluttered, so an envelope view is used
- When zoomed in, showing individual samples provides necessary detail without performance issues
- The threshold between these modes is controlled by the `max_samples` parameter (default: 11025, which is half a second at 22050 Hz)

Sources: [librosa/display.py:638-647](), [librosa/display.py:756-801]()

### Dynamic Updates

The visualization updates dynamically as the user interacts with the plot:

- Zooming in beyond the threshold switches to sample-based view
- Zooming out beyond the threshold switches to envelope-based view
- Panning to a new region updates the visible samples/envelope accordingly

This is achieved through matplotlib's callback mechanism, which triggers the `update` method when axis limits change.

Sources: [librosa/display.py:756-801](), [tests/test_display.py:1020-1046]()

## Summary

Librosa's waveform visualization system provides a flexible and efficient way to display audio signals. The `waveshow` function and `AdaptiveWaveplot` class work together to create visualizations that automatically adapt to the current view, ensuring optimal performance and visual clarity at all zoom levels. This system integrates seamlessly with matplotlib and can be combined with other visualization types for comprehensive audio analysis.

Sources: [librosa/display.py:638-802](), [tests/test_display.py:552-672]()

---

# Page: Utilities and Supporting Systems

# Utilities and Supporting Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [librosa/util/__init__.py](librosa/util/__init__.py)
- [librosa/util/utils.py](librosa/util/utils.py)
- [tests/test_util.py](tests/test_util.py)

</details>



## Purpose and Scope

The utilities module (`librosa.util`) provides foundational support functions used throughout librosa. This system encompasses array manipulation, numerical stability controls, validation routines, and performance optimization techniques that enable the higher-level audio processing capabilities.

For audio I/O operations, see [Audio I/O and Signal Manipulation](#2.1). For unit conversion between different audio representations (time, frequency, MIDI, etc.), see [Unit Conversions and Transformations](#9.2). For detailed coverage of array operations, see [Array Operations and Manipulation](#9.1). For performance techniques, see [Performance Optimization](#9.3).

## Architecture Overview

The utility system is organized into several functional categories that serve different cross-cutting concerns:

```mermaid
graph TB
    subgraph "Array Operations"
        Frame["frame()<br/>Sliding window view"]
        PadCenter["pad_center()<br/>Center padding"]
        FixLength["fix_length()<br/>Resize arrays"]
        Stack["stack()<br/>Array concatenation"]
        Sync["sync()<br/>Boundary aggregation"]
        Shear["shear()<br/>Matrix transform"]
    end
    
    subgraph "Numerical Stability"
        Tiny["tiny()<br/>Epsilon values"]
        Normalize["normalize()<br/>Normalization"]
        Softmask["softmask()<br/>Soft masking"]
        BufToFloat["buf_to_float()<br/>Integer conversion"]
    end
    
    subgraph "Peak Detection"
        LocalMax["localmax()<br/>Local maxima"]
        LocalMin["localmin()<br/>Local minima"]
        PeakPick["peak_pick()<br/>Peak selection"]
    end
    
    subgraph "Type Management"
        ValidAudio["valid_audio()<br/>Audio validation"]
        ValidInt["valid_int()<br/>Integer cast"]
        DtypeR2C["dtype_r2c()<br/>Real to complex"]
        DtypeC2R["dtype_c2r()<br/>Complex to real"]
    end
    
    subgraph "Sparse Operations"
        SparsifyRows["sparsify_rows()<br/>Row sparsification"]
    end
    
    subgraph "Performance"
        Cache["@cache decorator<br/>Memoization"]
        NumbaJIT["@numba.guvectorize<br/>JIT compilation"]
    end
    
    Frame --> CoreSpectrum["librosa.core.spectrum"]
    Sync --> BeatTracking["librosa.beat"]
    Normalize --> FeatureExtraction["librosa.feature"]
    PeakPick --> OnsetDetection["librosa.onset"]
    
    Tiny --> AllModules["All modules"]
    ValidAudio --> CoreAudio["librosa.core.audio"]
    
    Cache --> FeatureExtraction
    NumbaJIT --> LocalMax
    NumbaJIT --> LocalMin
    NumbaJIT --> PeakPick
    
    SparsifyRows --> Segment["librosa.segment"]
```

**Sources:** [librosa/util/utils.py:1-2399](), [librosa/util/__init__.py:1-85]()

## Frame-Based Array Processing

The frame-based processing system provides efficient sliding window operations used extensively in time-frequency analysis:

```mermaid
graph LR
    subgraph "Input Signal"
        AudioArray["Audio Array<br/>shape: (n_samples,)"]
    end
    
    subgraph "frame() Function"
        StrideView["as_strided()<br/>Zero-copy view"]
        AxisControl["axis parameter<br/>Control frame dimension"]
        HopControl["hop_length parameter<br/>Frame spacing"]
    end
    
    subgraph "Output Frames"
        Frames2D["Framed Array<br/>shape: (frame_length, n_frames)"]
        FramesAxis0["or (n_frames, frame_length)<br/>depending on axis"]
    end
    
    AudioArray --> StrideView
    StrideView --> AxisControl
    AxisControl --> HopControl
    HopControl --> Frames2D
    HopControl --> FramesAxis0
    
    subgraph "STFT Usage"
        STFTCompute["librosa.stft()<br/>Uses frame internally"]
    end
    
    subgraph "Feature Usage"
        OnsetStrength["librosa.onset.onset_strength()<br/>Frame aggregation"]
    end
    
    Frames2D --> STFTCompute
    Frames2D --> OnsetStrength
```

**Key Implementation Details:**

The `frame()` function at [librosa/util/utils.py:71-234]() uses NumPy's stride tricks to create memory-efficient views without copying data:

- **Zero-copy operation**: Uses `numpy.lib.stride_tricks.as_strided` to create views
- **Multi-dimensional support**: Works with arbitrary dimensionality via `axis` parameter
- **Writeable control**: `writeable` parameter controls whether frames can be modified
- **Validation**: Checks that `x.shape[axis] >= frame_length` and `hop_length >= 1`

The frame axis placement follows this convention:
- `axis < 0`: New frame axis appears before the specified axis
- `axis >= 0`: New frame axis appears after the specified axis

**Sources:** [librosa/util/utils.py:71-234](), [tests/test_util.py:27-116]()

## Array Length and Padding Operations

Length management functions ensure arrays meet specific size requirements:

| Function | Purpose | Key Parameters | Typical Use |
|----------|---------|----------------|-------------|
| `pad_center()` | Center-pad array to target size | `size`, `axis`, `mode` | Window zero-padding |
| `fix_length()` | Trim or pad to exact size | `size`, `axis`, `mode` | Signal length adjustment |
| `fix_frames()` | Clamp frame indices to range | `x_min`, `x_max`, `pad` | Beat/onset frame validation |
| `expand_to()` | Add singleton dimensions | `ndim`, `axes` | Broadcasting preparation |

**Implementation at:**
- [librosa/util/utils.py:376-447]() - `pad_center`
- [librosa/util/utils.py:521-577]() - `fix_length`
- [librosa/util/utils.py:580-666]() - `fix_frames`
- [librosa/util/utils.py:450-518]() - `expand_to`

**Sources:** [librosa/util/utils.py:376-666](), [tests/test_util.py:130-200]()

## Normalization and Numerical Stability

The normalization system provides robust scaling with multiple norm types and threshold handling:

```mermaid
graph TB
    subgraph "normalize() Function"
        Input["Input Array S<br/>any shape"]
        NormType["norm parameter<br/>inf, -inf, 0, p>0, None"]
        AxisParam["axis parameter<br/>normalization axis"]
        Threshold["threshold parameter<br/>small-value handling"]
        Fill["fill parameter<br/>None, False, True"]
    end
    
    subgraph "Norm Computation"
        InfNorm["np.inf: max(abs(S))"]
        NegInfNorm["-np.inf: min(abs(S))"]
        L0Norm["0: count(S != 0)"]
        LpNorm["p: sum(abs(S)^p)^(1/p)"]
    end
    
    subgraph "Threshold Handling"
        SmallIdx["Identify norm < threshold"]
        NoFill["fill=None: leave unchanged"]
        ZeroFill["fill=False: set to zero"]
        UniformFill["fill=True: uniform unit-norm"]
    end
    
    Input --> NormType
    NormType --> InfNorm
    NormType --> NegInfNorm
    NormType --> L0Norm
    NormType --> LpNorm
    
    InfNorm --> Threshold
    NegInfNorm --> Threshold
    L0Norm --> Threshold
    LpNorm --> Threshold
    
    Threshold --> SmallIdx
    SmallIdx --> NoFill
    SmallIdx --> ZeroFill
    SmallIdx --> UniformFill
```

**The `tiny()` function** [librosa/util/utils.py:1796-1860]() computes machine epsilon for numerical stability:

- Returns `np.finfo(dtype).tiny` for floating-point types
- Defaults to `float32` epsilon for integer types
- Used throughout librosa to avoid division by zero and underflow

**Caching**: `normalize()` is cached at level 40 via `@cache(level=40)` decorator [librosa/util/utils.py:791]()

**Sources:** [librosa/util/utils.py:791-1020](), [librosa/util/utils.py:1796-1860](), [tests/test_util.py:202-309]()

## Peak Detection System

The peak detection system uses Numba-accelerated stencil operations for efficient local extrema identification:

```mermaid
graph TB
    subgraph "Local Extrema Detection"
        LocalMaxFunc["localmax(x, axis)<br/>@numba.guvectorize"]
        LocalMinFunc["localmin(x, axis)<br/>@numba.guvectorize"]
        Stencil["Numba stencil operations<br/>_localmax_sten, _localmin_sten"]
    end
    
    subgraph "Peak Picking Algorithm"
        PeakPickFunc["peak_pick(x, ...)<br/>@numba.guvectorize"]
        PreMax["pre_max: window before"]
        PostMax["post_max: window after"]
        PreAvg["pre_avg: mean window before"]
        PostAvg["post_avg: mean window after"]
        Delta["delta: threshold offset"]
        Wait["wait: minimum separation"]
    end
    
    subgraph "Peak Conditions"
        Cond1["1. x[n] = max(x[n-pre_max:n+post_max])"]
        Cond2["2. x[n] >= mean(x[n-pre_avg:n+post_avg]) + delta"]
        Cond3["3. n - previous_n > wait"]
    end
    
    LocalMaxFunc --> Stencil
    LocalMinFunc --> Stencil
    
    PeakPickFunc --> PreMax
    PeakPickFunc --> PostMax
    PeakPickFunc --> PreAvg
    PeakPickFunc --> PostAvg
    PeakPickFunc --> Delta
    PeakPickFunc --> Wait
    
    PreMax --> Cond1
    PostMax --> Cond1
    PreAvg --> Cond2
    PostAvg --> Cond2
    Delta --> Cond2
    Wait --> Cond3
    
    subgraph "Usage Examples"
        OnsetDetect["librosa.onset.onset_detect()<br/>Uses peak_pick"]
        BeatTrack["librosa.beat.beat_track()<br/>Uses peak_pick"]
    end
    
    PeakPickFunc --> OnsetDetect
    PeakPickFunc --> BeatTrack
```

**Numba Implementation Details:**

The local extrema functions use Numba's generalized universal functions:
- `_localmax()` [librosa/util/utils.py:1035-1050](): Vectorized wrapper with signature `(n)->(n)`
- `_localmin()` [librosa/util/utils.py:1052-1066](): Vectorized wrapper with signature `(n)->(n)`
- `__peak_pick()` [librosa/util/utils.py:1193-1232](): Greedy peak selection with multiple signatures

**Stencil Operations** [librosa/util/utils.py:1023-1032]():
```
x[0] > x[-1] & x[0] >= x[1]  # Local maximum condition
x[0] < x[-1] & x[0] <= x[1]  # Local minimum condition
```

**Sources:** [librosa/util/utils.py:1023-1358](), [tests/test_util.py:449-579]()

## Synchronization and Aggregation

The `sync()` function aggregates multi-dimensional data across specified boundaries:

```mermaid
graph LR
    subgraph "Input"
        Data["Feature Matrix<br/>e.g., CQT spectrogram"]
        Boundaries["Boundary Indices<br/>e.g., beat positions"]
    end
    
    subgraph "sync() Processing"
        SliceConv["Convert to slices<br/>index_to_slice()"]
        Aggregate["Aggregate function<br/>default: np.mean"]
        AxisProc["Process along axis"]
    end
    
    subgraph "Output"
        Synced["Synchronized Data<br/>reduced along axis"]
    end
    
    Data --> AxisProc
    Boundaries --> SliceConv
    SliceConv --> AxisProc
    Aggregate --> AxisProc
    AxisProc --> Synced
    
    subgraph "Common Use Cases"
        BeatSync["Beat-synchronous<br/>feature matrices"]
        SegmentSync["Segment-synchronous<br/>aggregation"]
    end
    
    Synced --> BeatSync
    Synced --> SegmentSync
```

**Key Features:**
- **Automatic padding**: `pad=True` ensures coverage from `0` to `data.shape[axis]`
- **Flexible aggregation**: Accepts any reduction function (mean, median, max, etc.)
- **Dual input modes**: Accepts either integer indices or slice objects
- **Multi-dimensional**: Works with arrays of arbitrary dimensionality

**Implementation:** [librosa/util/utils.py:1548-1675]()

**Sources:** [librosa/util/utils.py:1490-1675](), [tests/test_util.py:887-963]()

## Type Management and Validation

The type system ensures data integrity and appropriate dtype handling:

### Data Type Conversion Functions

| Function | Input | Output | Purpose |
|----------|-------|--------|---------|
| `dtype_r2c()` | Real dtype | Complex dtype | float32→complex64, float64→complex128 |
| `dtype_c2r()` | Complex dtype | Real dtype | complex64→float32, complex128→float64 |
| `buf_to_float()` | Integer buffer | Float array | Audio buffer conversion |
| `valid_int()` | Float | Integer | Safe integer casting |

### Validation Functions

| Function | Validates | Error Condition |
|----------|-----------|-----------------|
| `valid_audio()` | Audio array | Non-finite, wrong dtype, wrong ndim |
| `valid_int()` | Integer value | Non-callable cast function |
| `is_positive_int()` | Positive integer | x ≤ 0 or non-integer |
| `valid_intervals()` | Interval array | Wrong shape, negative duration |

**Implementation Locations:**
- Type conversions: [librosa/util/utils.py:1459-1487]() (`buf_to_float`), [librosa/util/_dtype.py]()
- Validation: [librosa/util/utils.py:237-374]()

**Sources:** [librosa/util/utils.py:237-374](), [librosa/util/utils.py:1459-1487](), [tests/test_util.py:708-773](), [tests/test_util.py:1306-1338]()

## Soft Masking and Sparse Operations

### Soft Masking

The `softmask()` function computes numerically stable masks for source separation:

```
M = X^power / (X^power + X_ref^power)
```

**Key parameters:**
- `power`: Controls mask "hardness" (1=linear, ∞=hard/binary mask)
- `split_zeros`: When `True`, assigns 0.5 to positions where both inputs are near-zero
- **Numerical stability**: Rescales by maximum value to avoid overflow/underflow

**Implementation:** [librosa/util/utils.py:1678-1793]()

### Row Sparsification

The `sparsify_rows()` function creates sparse approximations by magnitude quantiles:

- Returns `scipy.sparse.csr_matrix`
- Retains only elements above per-row magnitude threshold
- `quantile` parameter specifies fraction of magnitude to discard
- Cached at level 40

**Implementation:** [librosa/util/utils.py:1360-1456]()

**Sources:** [librosa/util/utils.py:1360-1456](), [librosa/util/utils.py:1678-1793](), [tests/test_util.py:583-636](), [tests/test_util.py:966-1011]()

## Geometric Transformations

### Shear Transformation

The `shear()` function applies time-frequency shearing for analysis:

```mermaid
graph LR
    subgraph "Input Matrix"
        OrigMatrix["Original<br/>Matrix X"]
    end
    
    subgraph "shear(X, factor, axis)"
        Factor["factor: shear amount"]
        Axis["axis: 0 (vertical) or 1 (horizontal)"]
        SparseSupport["Supports dense and sparse"]
    end
    
    subgraph "Applications"
        LogFreq["Log-frequency warping"]
        TimeAlign["Time alignment"]
    end
    
    OrigMatrix --> Factor
    Factor --> Axis
    Axis --> SparseSupport
    SparseSupport --> LogFreq
    SparseSupport --> TimeAlign
```

**Implementation:** [librosa/util/utils.py:2045-2175]()

### Fill Off-Diagonal

The `fill_off_diagonal()` function implements Sakoe-Chiba banding for dynamic time warping:

- Sets cells to specified value outside constraint region
- Constraint region follows main diagonal with specified radius
- Automatically expands radius for non-square matrices to ensure corner connectivity

**Implementation:** [librosa/util/utils.py:1863-1928]()

**Sources:** [librosa/util/utils.py:1863-1928](), [librosa/util/utils.py:2045-2175](), [tests/test_util.py:1031-1078](), [tests/test_util.py:1165-1201]()

## Advanced Array Operations

### Cyclic Gradient

Estimates gradients assuming periodicity (wraps edges):

```python
# Standard gradient has edge effects
np.gradient(periodic_signal)

# Cyclic gradient assumes periodicity
librosa.util.cyclic_gradient(periodic_signal)
```

**Implementation:** [librosa/util/utils.py:1931-2042]()

### Mathematical Utilities

| Function | Purpose | Key Feature |
|----------|---------|-------------|
| `abs2()` | Squared magnitude | Fast computation, type-aware |
| `phasor()` | Unit complex exponential | `exp(1j * angles)`, optional magnitude |
| `count_unique()` | Count unique along axis | Broadcasting support |
| `is_unique()` | Test uniqueness | Boolean array output |

**Implementations:**
- `abs2()`: [librosa/util/utils.py:2356-2399]()
- `phasor()`: [librosa/util/utils.py:2280-2353]()
- `count_unique()`, `is_unique()`: [librosa/util/utils.py:2178-2277]()

**Sources:** [librosa/util/utils.py:1931-2042](), [librosa/util/utils.py:2178-2399](), [tests/test_util.py:1141-1163](), [tests/test_util.py:1391-1466]()

## Stack and Index Operations

### Stack Function

The `stack()` function concatenates arrays with Fortran-order optimization:

```python
# Creates F-contiguous result for axis=0
librosa.util.stack([x1, x2, x3], axis=0)
```

**Features:**
- Enforces shape consistency across all inputs
- Optimizes memory layout for column-major access
- Raises `ParameterError` for empty lists or shape mismatches

**Implementation:** [librosa/util/utils.py:2010-2089]()

### Index-to-Slice Conversion

The `index_to_slice()` function converts boundary indices to slice objects:

```python
idx = [0, 10, 20, 30]
slices = librosa.util.index_to_slice(idx)
# Returns: [slice(0, 10), slice(10, 20), slice(20, 30)]
```

**Used by:** `sync()` function for boundary-based aggregation

**Implementation:** [librosa/util/utils.py:1490-1545]()

**Sources:** [librosa/util/utils.py:1490-1545](), [librosa/util/utils.py:2010-2089](), [tests/test_util.py:851-885](), [tests/test_util.py:1208-1241]()

## Performance Optimization Infrastructure

### Caching System

Functions decorated with `@cache` use memoization to avoid redundant computation:

**Cache Levels in utils:**
- Level 20: `valid_audio()` - Input validation
- Level 40: `normalize()`, `sync()`, `sparsify_rows()` - Expensive operations

**Cache decorator location:** [librosa/_cache.py]() (imported as `from .._cache import cache`)

### Numba JIT Compilation

Performance-critical functions use Numba's `@guvectorize` and `@stencil` decorators:

**Numba-accelerated functions:**
- `localmax()` / `localmin()`: Stencil operations [librosa/util/utils.py:1023-1066]()
- `peak_pick()`: Greedy peak selection [librosa/util/utils.py:1193-1232]()

**Compilation flags:**
- `cache=True`: Caches compiled machine code
- `nopython=True`: Ensures pure JIT compilation

### Sparse Matrix Support

Sparse operations reduce memory footprint for large matrices:

- `sparsify_rows()`: Returns `scipy.sparse.csr_matrix`
- `shear()`: Preserves sparse format (`csc`, `csr`, `lil`, `dok`)
- Used in segmentation and decomposition modules

**Sources:** [librosa/util/utils.py:1-68](), [librosa/_cache.py](), [tests/test_util.py:1-25]()

## Integration with Core Library

The utility system serves as foundational infrastructure for all librosa modules:

```mermaid
graph TB
    subgraph "Core Modules"
        CoreAudio["librosa.core.audio<br/>load, resample"]
        CoreSpectrum["librosa.core.spectrum<br/>stft, istft"]
        CorePitch["librosa.core.pitch<br/>piptrack, yin"]
    end
    
    subgraph "Feature Modules"
        FeatureSpectral["librosa.feature.spectral<br/>mfcc, chroma"]
        FeatureRhythm["librosa.feature.rhythm<br/>tempogram"]
    end
    
    subgraph "Analysis Modules"
        Beat["librosa.beat<br/>beat_track"]
        Onset["librosa.onset<br/>onset_detect"]
        Segment["librosa.segment<br/>recurrence, clustering"]
    end
    
    subgraph "Utility Functions"
        FrameUtil["frame()<br/>Zero-copy windowing"]
        NormalizeUtil["normalize()<br/>Scaling"]
        PeakUtil["peak_pick()<br/>Event detection"]
        SyncUtil["sync()<br/>Aggregation"]
        ValidateUtil["valid_audio()<br/>Validation"]
        TinyUtil["tiny()<br/>Epsilon values"]
    end
    
    CoreAudio --> ValidateUtil
    CoreSpectrum --> FrameUtil
    CoreSpectrum --> TinyUtil
    
    FeatureSpectral --> NormalizeUtil
    FeatureSpectral --> TinyUtil
    FeatureRhythm --> SyncUtil
    
    Onset --> PeakUtil
    Beat --> PeakUtil
    Beat --> SyncUtil
    Segment --> NormalizeUtil
    
    TinyUtil -.-> AllModules["All Modules<br/>(numerical stability)"]
```

**Key Integration Points:**

1. **Frame processing**: STFT computation uses `frame()` for overlapping windows
2. **Peak detection**: Onset and beat tracking use `peak_pick()` for event localization
3. **Synchronization**: Beat-synchronous features use `sync()` for aggregation
4. **Normalization**: Feature extraction uses `normalize()` for consistent scaling
5. **Validation**: Audio loading uses `valid_audio()` to ensure data integrity
6. **Numerical stability**: All modules use `tiny()` to avoid division by zero

**Sources:** [librosa/util/utils.py:1-2399](), [librosa/util/__init__.py:1-85]()

---

# Page: Array Operations and Manipulation

# Array Manipulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [librosa/util/__init__.py](librosa/util/__init__.py)
- [librosa/util/utils.py](librosa/util/utils.py)
- [tests/test_util.py](tests/test_util.py)

</details>



This document covers the array manipulation utilities provided by librosa, which serve as the foundation for audio processing operations. These functions help manage, transform, and organize numerical data arrays that represent audio signals or extracted features.

For file operations utilities, see [File Operations](#9.2). For information about the caching system, see [Caching System](#9.3).

## Overview

Librosa's array manipulation utilities provide essential tools for reshaping, padding, indexing, normalizing, and transforming arrays. These functions are designed to work efficiently with audio data and are optimized for common audio processing tasks. Many operations use NumPy's stride manipulation and Numba JIT compilation for performance.

The module defines `MAX_MEM_BLOCK` (256 KB) as a constraint for STFT block sizes to manage memory usage efficiently during processing.

**Taxonomy of Array Operations in librosa.util**

```mermaid
flowchart TD
    Utils["librosa.util.utils"]
    Utils --> Reshape["Reshaping & Views"]
    Utils --> PadLen["Padding & Length"]
    Utils --> Index["Indexing & Sync"]
    Utils --> Norm["Normalization"]
    Utils --> Sparse["Sparsification"]
    Utils --> Peak["Peak Detection"]
    Utils --> Conv["Type Conversion"]
    
    Reshape --> frame["frame()"]
    Reshape --> expand_to["expand_to()"]
    Reshape --> stack["stack()"]
    
    PadLen --> pad_center["pad_center()"]
    PadLen --> fix_length["fix_length()"]
    PadLen --> fix_frames["fix_frames()"]
    
    Index --> index_to_slice["index_to_slice()"]
    Index --> sync["sync()"]
    
    Norm --> normalize["normalize()"]
    Norm --> softmask["softmask()"]
    Norm --> shear["shear()"]
    Norm --> fill_off_diagonal["fill_off_diagonal()"]
    
    Sparse --> sparsify_rows["sparsify_rows()"]
    
    Peak --> localmax["localmax()<br/>@numba.guvectorize"]
    Peak --> localmin["localmin()<br/>@numba.guvectorize"]
    Peak --> peak_pick["peak_pick()<br/>@numba.guvectorize"]
    Peak --> axis_sort["axis_sort()"]
    
    Conv --> buf_to_float["buf_to_float()"]
    Conv --> tiny["tiny()"]
    Conv --> abs2["abs2()"]
    Conv --> phasor["phasor()"]
    Conv --> dtype_r2c["dtype_r2c()"]
    Conv --> dtype_c2r["dtype_c2r()"]
    Conv --> cyclic_gradient["cyclic_gradient()"]
    Conv --> count_unique["count_unique()"]
    Conv --> is_unique["is_unique()"]
```

Sources: [librosa/util/utils.py:33-68](), [librosa/util/__init__.py:10-31]()

## Array Reshaping and Dimensions

### frame()

The `frame()` function slices a data array into (overlapping) frames using NumPy's stride manipulation via `numpy.lib.stride_tricks.as_strided`. This zero-copy approach is essential for time-series analysis in audio processing, particularly for STFT computation.

**Frame Operation Mechanics**

```mermaid
flowchart TB
    Input["Input: x, frame_length, hop_length, axis"]
    Input --> Check["Validation<br/>x.shape[axis] >= frame_length<br/>hop_length >= 1"]
    Check --> Stride["Compute Output Strides<br/>out_strides = x.strides + (x.strides[axis],)"]
    Stride --> Shape["Compute Output Shape<br/>trimmed_shape[axis] = x.shape[axis] - frame_length + 1<br/>out_shape = trimmed_shape + (frame_length,)"]
    Shape --> AsStrided["as_strided(x, strides, shape, writeable, subok)"]
    AsStrided --> Move["moveaxis(-1, target_axis)"]
    Move --> Downsample["Downsample by hop_length<br/>slices[axis] = slice(0, None, hop_length)"]
    Downsample --> Output["Output: framed view"]
    
    subgraph "Example: x=[0,1,2,3,4,5,6]"
        Ex1["axis=-1, FL=3, HL=2"]
        Ex1 --> Ex1Out["[[0,2,4],<br/>[1,3,5],<br/>[2,4,6]]"]
        
        Ex2["axis=0, FL=3, HL=2"]
        Ex2 --> Ex2Out["[[0,1,2],<br/>[2,3,4],<br/>[4,5,6]]"]
    end
```

**Key Implementation Details:**
- Derived from `numpy.lib.stride_tricks.sliding_window_view` (NumPy 1.20.0)
- Returns a view (not a copy) unless `writeable=True` is specified
- Supports multi-dimensional inputs with arbitrary axis selection
- Frame axis position: before framing axis if `axis < 0`, after if `axis >= 0`

Sources: [librosa/util/utils.py:71-234]()

### expand_to()

The `expand_to()` function expands the dimensions of an input array to match a target dimensionality while preserving specified axes.

```mermaid
flowchart LR
    A["Input Array<br/>[0,1,2]"] --> B["expand_to()"]
    B --> C["ndim=2, axes=0"]
    B --> D["ndim=2, axes=1"]
    
    C --> E["[[0],<br/> [1],<br/> [2]]"]
    D --> F["[[0,1,2]]"]
```

Sources: [librosa/util/utils.py:450-518]()

### stack()

The `stack()` function stacks arrays along a new axis while ensuring memory layout consistency. It's similar to `np.stack` but guarantees that the output array is contiguous.

Sources: [tests/test_util.py:1208-1241]()

## Array Padding and Length Adjustment

### pad_center()

The `pad_center()` function pads an array to a target length by adding equal amounts of padding to both sides. This is particularly useful for zero-padding signals symmetrically.

```mermaid
flowchart LR
    A["Original Array<br/>[1,1,1]"] --> B["pad_center()<br/>size=7"]
    B --> C["[0,0,1,1,1,0,0]"]
```

Sources: [librosa/util/utils.py:376-447]()

### fix_length()

The `fix_length()` function adjusts the length of an array to exactly match a target size by either trimming or padding. Unlike `pad_center()`, padding is always added to the end.

```mermaid
flowchart TD
    A["Input Array<br/>[1,2,3,4,5]"] --> B["fix_length()"]
    
    B --> C["size > length"]
    B --> D["size < length"]
    
    C --> E["Pad<br/>[1,2,3,4,5,0,0]"]
    D --> F["Trim<br/>[1,2,3]"]
```

Sources: [librosa/util/utils.py:521-577]()

### fix_frames()

The `fix_frames()` function ensures a list of frame indices lies within specified bounds by clipping values and optionally padding with boundary values.

Sources: [librosa/util/utils.py:580-666]()

## Array Indexing and Slicing

### index_to_slice()

The `index_to_slice()` function converts an array of indices into a list of slice objects. This is useful for translating boundaries into slice indexing.

```mermaid
flowchart LR
    A["Indices<br/>[20,40,60]"] --> B["index_to_slice()"]
    
    B --> C["Without Padding"]
    B --> D["With Padding<br/>(idx_min=0, idx_max=80)"]
    
    C --> E["[slice(20,40),<br/> slice(40,60)]"]
    D --> F["[slice(0,20),<br/> slice(20,40),<br/> slice(40,60),<br/> slice(60,80)]"]
```

Sources: [librosa/util/utils.py:1490-1546]()

### sync()

The `sync()` function aggregates a multi-dimensional array between specified boundaries. This is commonly used to align feature arrays with rhythmic elements like beats.

```mermaid
flowchart LR
    A["Data Array<br/>[0,1,2,3,4,5,6,7]"] --> SY["sync()"]
    B["Boundaries<br/>[0,2,6,8]"] --> SY
    SY --> C["Aggregated Data<br/>[0.5, 3.5, 6.5]"]
    
    subgraph "Aggregation Process"
        D["Data Segment 1<br/>[0,1]"] --> D1["Mean = 0.5"]
        E["Data Segment 2<br/>[2,3,4,5]"] --> E1["Mean = 3.5"]
        F["Data Segment 3<br/>[6,7]"] --> F1["Mean = 6.5"]
    end
```

Sources: [librosa/util/utils.py:1548-1675]()

## Array Normalization and Transformation

### normalize()

The `normalize()` function normalizes an array along a chosen axis using various norm types. It includes threshold-based handling of small values to avoid numerical instability. The function is cached at level 40.

**Normalization Algorithm Flow**

```mermaid
flowchart TD
    Input["Input: S, norm, axis, threshold, fill"]
    Input --> ValidCheck["Validation<br/>- S must be finite<br/>- threshold > 0<br/>- fill in [None, False, True]"]
    ValidCheck --> Magnitude["mag = np.abs(S).astype(float)"]
    
    Magnitude --> NormType{"norm type"}
    
    NormType -->|"np.inf"| MaxNorm["length = np.max(mag, axis, keepdims=True)"]
    NormType -->|"-np.inf"| MinNorm["length = np.min(mag, axis, keepdims=True)"]
    NormType -->|"0"| CountNorm["length = np.sum(mag > 0, axis, keepdims=True)"]
    NormType -->|"p > 0"| PNorm["length = np.sum(mag**norm, axis, keepdims=True)**(1/norm)"]
    NormType -->|"None"| Return["return S"]
    
    MaxNorm --> Threshold
    MinNorm --> Threshold
    CountNorm --> Threshold
    PNorm --> Threshold
    
    Threshold["small_idx = (length < threshold)"]
    Threshold --> FillType{"fill"}
    
    FillType -->|"None"| NoFill["length[small_idx] = 1.0<br/>Snorm = S / length"]
    FillType -->|"True"| YesFill["length[small_idx] = np.nan<br/>Snorm = S / length<br/>Snorm[np.isnan(Snorm)] = fill_norm"]
    FillType -->|"False"| ZeroFill["length[small_idx] = np.inf<br/>Snorm = S / length"]
    
    NoFill --> Out["Output: Snorm"]
    YesFill --> Out
    ZeroFill --> Out
    
    subgraph "Supported Norms"
        N1["np.inf: max absolute value"]
        N2["-np.inf: min absolute value"]
        N3["0: count of non-zeros"]
        N4["p > 0: L_p norm"]
        N5["None: no normalization"]
    end
```

**Usage Examples:**
- `norm=np.inf`: L∞ norm (max absolute value)
- `norm=1`: L₁ norm (sum of absolute values)
- `norm=2`: L₂ norm (Euclidean norm)
- `norm=0`: L₀ "norm" (count of non-zero elements)
- `threshold`: Minimum norm for normalization (defaults to `tiny(S)`)
- `fill=True`: Replace small-norm slices with uniform values
- `fill=False`: Zero out small-norm slices

Sources: [librosa/util/utils.py:791-1020](), [librosa/util/utils.py:953-996]()

### softmask()

The `softmask()` function computes a numerically stable soft-mask operation for source separation: `M = X^power / (X^power + X_ref^power)`. When `power=np.inf`, it degenerates to a hard (binary) mask. This is a fundamental operation in harmonic-percussive source separation (HPSS).

**Soft Masking Algorithm**

```mermaid
flowchart TB
    Input["Input: X, X_ref, power, split_zeros"]
    Input --> Validate["Validation<br/>X.shape == X_ref.shape<br/>X, X_ref >= 0<br/>power > 0"]
    
    Validate --> DType["Determine dtype<br/>dtype = X.dtype if floating else np.float32"]
    
    DType --> Scale["Z = np.maximum(X, X_ref).astype(dtype)<br/>bad_idx = (Z < tiny(dtype))<br/>Z[bad_idx] = 1"]
    
    Scale --> PowerCheck{"power"}
    
    PowerCheck -->|"np.isfinite"| SoftMask["mask = (X/Z)**power<br/>ref_mask = (X_ref/Z)**power<br/>mask[good_idx] /= mask[good_idx] + ref_mask[good_idx]"]
    PowerCheck -->|"np.inf"| HardMask["mask = X > X_ref"]
    
    SoftMask --> ZeroCheck{"split_zeros"}
    ZeroCheck -->|True| Split["mask[bad_idx] = 0.5"]
    ZeroCheck -->|False| NoSplit["mask[bad_idx] = 0.0"]
    
    HardMask --> Out
    Split --> Out
    NoSplit --> Out
    Out["Output: mask"]
    
    subgraph "Example: power=1"
        E1["X = 2, X_ref = 4"]
        E1 --> E1O["mask = 2/(2+4) = 0.33"]
        
        E2["X = 4, X_ref = 2"]
        E2 --> E2O["mask = 4/(4+2) = 0.67"]
    end
    
    subgraph "Zero Handling"
        Z1["X=0, X_ref=0, split_zeros=True"]
        Z1 --> Z1O["mask = 0.5"]
        
        Z2["X=0, X_ref=0, split_zeros=False"]
        Z2 --> Z2O["mask = 0.0"]
    end
```

**Key Properties:**
- Numerically stable: rescales inputs relative to maximum to avoid overflow
- Handles zero-energy regions with `split_zeros` parameter
- Binary mask when `power=np.inf`: ties favor X_ref (mask=0)
- Used in `librosa.decompose.hpss` for separating harmonic and percussive components

Sources: [librosa/util/utils.py:1678-1793](), [librosa/util/utils.py:1756-1793]()

### sparsify_rows()

The `sparsify_rows()` function creates a row-sparse matrix approximation of the input by zeroing out elements with small magnitudes in each row.

Sources: [librosa/util/utils.py:1360-1457]()

### shear()

The `shear()` function applies a shearing transformation to a matrix, which can be used for time-warping operations in audio processing.

Sources: [tests/test_util.py:1165-1205]()

### fill_off_diagonal()

The `fill_off_diagonal()` function sets all matrix cells outside a diagonal band to a given value, useful for constraining operations like dynamic time warping.

Sources: [librosa/util/utils.py:1863-1928]()

## Array Sorting and Peak Finding

### axis_sort()

The `axis_sort()` function sorts an array along its rows or columns according to a specified criterion function.

Sources: [librosa/util/utils.py:669-788]()

### localmax() and localmin()

These Numba-optimized functions find local maxima and minima in arrays using stencil operations. They are essential for peak detection in onset strength envelopes, spectral features, and other audio analysis tasks.

**Local Extrema Detection with Numba**

```mermaid
flowchart TB
    Input["Input: x, axis"]
    Input --> Swap["x_swapped = x.swapaxes(-1, axis)"]
    Swap --> Alloc["Allocate output array"]
    Alloc --> Stencil["Apply @numba.stencil"]
    
    subgraph "Stencil Operations"
        LMaxSten["@numba.stencil<br/>_localmax_sten(x)<br/>return (x[0] > x[-1]) & (x[0] >= x[1])"]
        LMinSten["@numba.stencil<br/>_localmin_sten(x)<br/>return (x[0] < x[-1]) & (x[0] <= x[1])"]
    end
    
    Stencil --> GUVec["@numba.guvectorize<br/>_localmax(x, y) or _localmin(x, y)<br/>signature: (n)->(n)<br/>cache=True, nopython=True"]
    GUVec --> Edge["Handle edge case<br/>lmax[..., -1] = x[..., -1] > x[..., -2]"]
    Edge --> Output["Output: boolean array"]
    
    subgraph "Example"
        Ex["x = [1, 0, 1, 2, -1, 0, -2, 1]"]
        Ex --> ExMax["localmax(x)<br/>[F, F, F, T, F, T, F, T]"]
        Ex --> ExMin["localmin(x)<br/>[F, T, F, F, T, F, T, F]"]
    end
```

**Key Implementation Details:**
- Uses `@numba.stencil` for vectorized neighbor comparison
- Wrapped with `@numba.guvectorize` for multi-dimensional support
- Supports data types: int16, int32, int64, float32, float64
- First element `x[0]` is never considered a local extremum (strict inequality on left)
- Last element handled separately after stencil application

Sources: [librosa/util/utils.py:1023-1190](), [librosa/util/utils.py:1035-1067]()

### peak_pick()

The `peak_pick()` function implements a sophisticated peak detection algorithm using a three-condition heuristic: local maximality, sufficient prominence above local average, and minimum temporal separation. It is implemented with Numba guvectorize for performance.

**Peak Picking Algorithm**

```mermaid
flowchart TB
    Input["Input: x, pre_max, post_max,<br/>pre_avg, post_avg, delta, wait"]
    Input --> Validate["Parameter Validation<br/>pre_max, pre_avg, delta, wait >= 0<br/>post_max, post_avg > 0"]
    Validate --> Init["Initialize peaks array<br/>Cast parameters to int"]
    
    Init --> NumbaCall["@numba.guvectorize<br/>__peak_pick(x, pre_max, post_max,<br/>pre_avg, post_avg, delta, wait, peaks)"]
    
    NumbaCall --> Frame0["Frame 0: Special case<br/>peaks[0] = (x[0] >= max(x[:post_max]))<br/>& (x[0] >= mean(x[:post_avg]) + delta)"]
    
    Frame0 --> Loop["For n in [1, len(x))"]
    
    Loop --> Cond1{"Condition 1:<br/>x[n] == max(x[n-pre_max:n+post_max])"}
    Cond1 -->|No| Next1[n += 1]
    Cond1 -->|Yes| Cond2{"Condition 2:<br/>x[n] >= mean(x[n-pre_avg:n+post_avg]) + delta"}
    Cond2 -->|No| Next2[n += 1]
    Cond2 -->|Yes| Accept["peaks[n] = True"]
    
    Accept --> Skip["Skip next 'wait' frames<br/>n += wait + 1"]
    Skip --> Loop
    Next1 --> Loop
    Next2 --> Loop
    
    NumbaCall --> Output{"sparse"}
    Output -->|True| Sparse["return np.flatnonzero(peaks)"]
    Output -->|False| Dense["return peaks (boolean array)"]
    
    subgraph "Three Conditions"
        C1["1. Local maximum in window"]
        C2["2. Above average + delta"]
        C3["3. Minimum separation (wait)"]
    end
```

**Based on Research:**
- Implementation follows Boeck et al. (2012) "Evaluating the Online Capabilities of Onset Detection Methods"
- Reference: https://github.com/CPJKU/onset_detection/blob/master/onset_program.py

Sources: [librosa/util/utils.py:1234-1357](), [librosa/util/utils.py:1193-1232]()

## Utility Functions

### buf_to_float()

The `buf_to_float()` function converts an integer buffer to floating-point values, which is useful when loading integer-valued WAV data.

Sources: [librosa/util/utils.py:1459-1487]()

### tiny()

The `tiny()` function computes the smallest "usable" number representable in a given data type, which helps prevent numerical underflow.

Sources: [librosa/util/utils.py:1796-1861]()

### abs2()

The `abs2()` function efficiently computes the squared magnitude of real or complex data.

Sources: [tests/test_util.py:1413-1449]()

### phasor()

The `phasor()` function generates complex exponentials (phasors) from angle values, useful for manipulating phases in audio processing.

Sources: [tests/test_util.py:1451-1466]()

### dtype_r2c() and dtype_c2r()

These functions convert between real and complex data types, ensuring consistent precision.

Sources: [tests/test_util.py:1306-1337]()

### cyclic_gradient()

The `cyclic_gradient()` function estimates the gradient of a function over a uniformly sampled, periodic domain, which is useful for handling circular features like phases.

```mermaid
flowchart LR
    A["Periodic Function<br/>e.g., cos(x)"] --> B["cyclic_gradient()"]
    B --> C["Gradient Function<br/>e.g., -sin(x)"]
    
    subgraph "Periodic Boundary Handling"
        D["Regular Gradient<br/>(edge effects)"] 
        E["Cyclic Gradient<br/>(assumes periodicity)"]
    end
```

Sources: [librosa/util/utils.py:1931-1985]()

### count_unique() and is_unique()

These functions count or check for unique values along a specified axis in an array.

Sources: [tests/test_util.py:1391-1411]()

## Integration with Librosa Modules

The array manipulation utilities are used throughout librosa's processing pipeline. This diagram shows key dependencies:

```mermaid
flowchart TB
    subgraph "librosa.core"
        stft["stft()<br/>uses frame()"]
        resample["resample()<br/>uses fix_length()"]
    end
    
    subgraph "librosa.util"
        frame["frame()"]
        normalize["normalize()"]
        sync["sync()"]
        softmask["softmask()"]
        peak_pick["peak_pick()"]
        pad_center["pad_center()"]
        fix_length["fix_length()"]
        localmax["localmax()"]
        buf_to_float["buf_to_float()"]
    end
    
    subgraph "librosa.feature"
        melspec["melspectrogram<br/>uses normalize()"]
        spectral["spectral_*<br/>uses normalize()"]
    end
    
    subgraph "librosa.onset"
        onset_detect["onset_detect()<br/>uses peak_pick()"]
        onset_strength["onset_strength()<br/>uses localmax()"]
    end
    
    subgraph "librosa.beat"
        beat_track["beat_track()<br/>uses sync()"]
    end
    
    subgraph "librosa.decompose"
        hpss["hpss()<br/>uses softmask()"]
    end
    
    subgraph "librosa.core.audio"
        load["load()<br/>uses buf_to_float()"]
    end
    
    frame --> stft
    fix_length --> resample
    pad_center --> stft
    normalize --> melspec
    normalize --> spectral
    sync --> beat_track
    softmask --> hpss
    peak_pick --> onset_detect
    localmax --> onset_strength
    buf_to_float --> load
```

Sources: [librosa/util/utils.py:36-68](), [librosa/util/__init__.py:10-31]()

## Summary

Librosa's array manipulation utilities provide a comprehensive toolkit for handling audio data arrays efficiently. These functions abstract away many common operations needed in audio processing, allowing users to focus on higher-level analysis tasks rather than low-level array manipulations.

The utilities are broadly categorized into reshaping, padding, indexing, normalization, sorting, and various utility functions. Together, they provide the foundation for librosa's higher-level audio processing capabilities.

---

# Page: Unit Conversions and Transformations

# File Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [librosa/core/convert.py](librosa/core/convert.py)
- [librosa/feature/inverse.py](librosa/feature/inverse.py)
- [librosa/util/_nnls.py](librosa/util/_nnls.py)
- [librosa/util/decorators.py](librosa/util/decorators.py)

</details>



This document describes the file operation utilities in librosa, focusing on functions for locating audio files on disk, accessing bundled audio examples, and handling resource files. These utilities underpin librosa's audio loading capabilities but are not directly related to audio processing. For information about loading and processing audio content, see [Loading and Processing Audio](#2.1).

## Overview

Librosa provides several utility functions for file operations, primarily located in the `librosa.util.files` module. These utilities serve three main purposes:

1. Finding audio files in directories
2. Managing and accessing example audio files
3. Handling resource files and citation information

The following diagram illustrates the high-level organization of file operation utilities:

```mermaid
flowchart TD
    User["User Code"] --> FindFiles["find_files()"]
    User --> ExampleAccess["example()/ex()"]
    User --> ListExamples["list_examples()"]
    User --> ExampleInfo["example_info()"]
    User --> Cite["cite()"]
    
    FindFiles --> FileSystem["File System"]
    
    ExampleAccess --> ExampleRegistry["Example Registry"]
    ListExamples --> ExampleRegistry
    ExampleInfo --> ExampleRegistry
    
    ExampleRegistry --> LocalCache["Local Cache"]
    ExampleRegistry --> RemoteRepo["Remote Repository\n(librosa.org/data/audio)"]
    
    LocalCache <--> RemoteRepo
    
    Cite --> VersionIndex["Version Index"]
```

Sources: [librosa/util/files.py:1-336]()

## Finding Audio Files

The `find_files()` function provides a convenient way to locate audio files in a directory or directory tree. It supports filtering by file extension, controlling recursion depth, and limiting the number of results.

```mermaid
flowchart LR
    subgraph "find_files()"
        Input["Input Parameters:\n- directory\n- ext\n- recurse\n- case_sensitive\n- limit\n- offset"] --> Expand["Expand Directory Path"]
        Expand --> CheckRecurse{"recurse?"}
        CheckRecurse -->|"Yes"| WalkDirs["Walk Directory Tree"]
        CheckRecurse -->|"No"| SingleDir["Check Single Directory"]
        WalkDirs --> Collect["Collect Matching Files"]
        SingleDir --> Collect
        Collect --> Sort["Sort Files"]
        Sort --> ApplyOffset["Apply Offset"]
        ApplyOffset --> ApplyLimit["Apply Limit"]
        ApplyLimit --> Output["Return File List"]
    end
```

### Usage Examples

```python
# Get all audio files in a directory sub-tree
files = librosa.util.find_files('~/Music')

# Look only within a specific directory, not the sub-tree
files = librosa.util.find_files('~/Music', recurse=False)

# Only look for mp3 files
files = librosa.util.find_files('~/Music', ext='mp3')

# Or just mp3 and ogg
files = librosa.util.find_files('~/Music', ext=['mp3', 'ogg'])

# Only get the first 10 files
files = librosa.util.find_files('~/Music', limit=10)

# Or last 10 files
files = librosa.util.find_files('~/Music', offset=-10)
```

By default, `find_files()` looks for common audio extensions: 'aac', 'au', 'flac', 'm4a', 'mp3', 'ogg', and 'wav'.

Sources: [librosa/util/files.py:183-296]()

## Example Audio Management

Librosa provides a set of functions to access example audio recordings for testing and demonstration purposes.

### Example Files System Architecture

```mermaid
flowchart TD
    subgraph "Example Files System"
        User["User Code"] -->|"example('brahms')"| ExampleFunc["example()/ex() function"]
        ExampleFunc -->|"Check cache"| Pooch["__GOODBOY\n(pooch instance)"]
        Pooch --> TrackMap["__TRACKMAP\n(from index.json)"]
        Pooch -->|"If not cached"| Remote["Remote Repository\n(librosa.org/data/audio)"]
        Remote -->|"Download"| LocalCache["Local Cache\n(pooch.os_cache('librosa'))"]
        Pooch -->|"If cached"| LocalCache
        LocalCache -->|"Return file path"| ExampleFunc
        TrackMap -->|"Resolve key to path"| ExampleFunc
    end
```

The example audio system uses:

1. A mapping of friendly names to actual filenames (stored in `index.json`)
2. A registry of file hashes for verification (stored in `registry.txt`)
3. A local cache directory for storing downloaded files
4. A remote repository for retrieving files when not available locally

Sources: [librosa/util/files.py:31-118](), [librosa/util/example_data/index.json:1-2](), [librosa/util/example_data/registry.txt:1-44]()

### Accessing Example Files

The `example()` function (with alias `ex()`) retrieves example recordings by their key:

```python
# Load "Hungarian Dance #5" by Johannes Brahms
y, sr = librosa.load(librosa.example('brahms'))

# Load "Vibe Ace" by Kevin MacLeod in high-quality mode
y, sr = librosa.load(librosa.example('vibeace', hq=True))
```

When first requested, an example is downloaded from the remote repository. Subsequent requests use a locally cached copy.

The default cache location is determined by `pooch.os_cache('librosa')`, but this can be overridden by setting the `LIBROSA_DATA_DIR` environment variable.

Sources: [librosa/util/files.py:64-121]()

### Listing Available Examples

The `list_examples()` function displays a table of all available example recordings:

```python
librosa.util.list_examples()
```

This prints a table with example keys and their descriptions, making it easy to discover what example audio is available.

Sources: [librosa/util/files.py:125-145]()

### Example Metadata and Licensing

For detailed information about an example, including licensing details, use:

```python
librosa.util.example_info('brahms')
```

This displays comprehensive metadata for the specified example recording.

Sources: [librosa/util/files.py:147-180]()

## Resource File Access

Librosa includes a utility for accessing resource files within packages. This is primarily used internally but is an important part of the file operations system:

```mermaid
flowchart LR
    subgraph "Resource File Access"
        Code["Internal Code"] -->|"Access resource"| ResourceFile["_resource_file()"]
        ResourceFile -->|"Python < 3.9"| LegacyPath["resources.path()"]
        ResourceFile -->|"Python >= 3.9"| ModernPath["resources.files().joinpath()"]
        LegacyPath --> YieldPath["Yield path to resource"]
        ModernPath --> YieldPath
    end
```

The `_resource_file()` function provides a context manager for accessing resources in a package, offering a consistent interface across different Python versions:

```python
with _resource_file("librosa.util.example_data", "registry.txt") as reg:
    # Use the file path in 'reg'
    ...
```

Sources: [librosa/util/files.py:38-51](), [librosa/core/intervals.py:15-18]()

## Citation Information

Librosa provides the `cite()` function to generate citation information for the library:

```python
# Get DOI for the current version
doi = librosa.util.cite()

# Get DOI for a specific version
doi = librosa.util.cite("0.10.1")
```

This returns a DOI link that can be used for citing librosa in academic papers. The function retrieves version-specific citation data from a version index file.

Sources: [librosa/util/files.py:299-335]()

## Environment Variables

The following environment variables affect librosa's file operations:

| Environment Variable | Purpose | Default Value |
|---|---|---|
| `LIBROSA_DATA_DIR` | Override the default location for cached example files | `pooch.os_cache("librosa")` |

Sources: [librosa/util/files.py:32]()

---

# Page: Performance Optimization

# Caching System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [librosa/decompose.py](librosa/decompose.py)
- [librosa/segment.py](librosa/segment.py)
- [librosa/util/__init__.py](librosa/util/__init__.py)
- [librosa/util/utils.py](librosa/util/utils.py)
- [tests/test_decompose.py](tests/test_decompose.py)
- [tests/test_met_features.py](tests/test_met_features.py)
- [tests/test_segment.py](tests/test_segment.py)
- [tests/test_util.py](tests/test_util.py)

</details>



This document provides detailed information about librosa's built-in caching system. The caching system offers a mechanism to improve performance by storing the results of computationally expensive functions to disk, allowing for retrieval on subsequent calls with the same parameters.

For information about other utility functions, see [Utilities](#9), [Array Manipulation](#9.1), and [File Operations](#9.2).

## Overview

Librosa's caching system provides a way to store and retrieve the results of expensive computations, potentially saving significant processing time during audio analysis workflows. It is particularly useful for functions that:
- Are computationally intensive
- Are called repeatedly with the same parameters
- Produce deterministic outputs

The caching system is implemented as a decorator that can be applied to functions, transparently handling serialization, storage, and retrieval of function results.

```mermaid
flowchart TB
    subgraph "Client Code"
        function["Function Call with Parameters"]
    end
    
    subgraph "Librosa Caching System"
        CacheManager["CacheManager"]
        Cache["Cache Storage (disk)"]
        CacheManager --> |"store/retrieve"| Cache
    end
    
    function --> |"1. Call"| CacheManager
    CacheManager --> |"2a. Cache hit: Return cached result"| function
    CacheManager --> |"2b. Cache miss: Execute function and cache result"| function
```

Sources: [tests/test_cache.py:1-62]()

## CacheManager Class

The central component of librosa's caching system is the `CacheManager` class, which manages the caching mechanism.

```mermaid
classDiagram
    class CacheManager {
        +__init__(cache_dir, verbose, level)
        +__call__(level)
        +clear()
    }
    
    class "Decorated Function" {
        +__call__(*args, **kwargs)
    }
    
    CacheManager --> "Decorated Function" : decorates
```

### Initialization Parameters

The `CacheManager` accepts the following parameters:
- `cache_dir`: Directory where cached results will be stored. If set to `None`, caching is disabled.
- `verbose`: Controls the amount of information displayed during caching operations (default: 0).
- `level`: Sets the threshold for which functions to cache (default: 10). Functions are only cached if their specified level is less than this threshold.

Sources: [tests/test_cache.py:25-30](), [tests/test_cache.py:42]()

## Configuration

The caching system can be configured using environment variables, allowing for flexible customization without code changes:

| Environment Variable | Description |
|---------------------|-------------|
| `LIBROSA_CACHE_DIR` | Directory where cache files are stored |
| `LIBROSA_CACHE_MMAP` | Controls memory-mapped file access for cached results |
| `LIBROSA_CACHE_COMPRESS` | Whether to compress cached data |
| `LIBROSA_CACHE_VERBOSE` | Verbosity level for cache operations |
| `LIBROSA_CACHE_LEVEL` | Default caching level threshold |

Sources: [tests/test_cache.py:17-22]()

## Usage

### Basic Usage Flow

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant CacheManager as "CacheManager"
    participant Function as "Original Function"
    participant CacheStorage as "Cache Storage"
    
    User->>CacheManager: Create with cache directory
    User->>CacheManager: Apply to function with level
    CacheManager-->>User: Return decorated function
    User->>Function: Call decorated function with args
    
    alt Cache hit
        Function->>CacheStorage: Look up cache key
        CacheStorage-->>Function: Return cached result
        Function-->>User: Return result from cache
    else Cache miss
        Function->>Function: Execute original function
        Function->>CacheStorage: Store result in cache
        Function-->>User: Return computed result
    end
```

### Enabling and Disabling Caching

The caching system can be enabled by providing a valid directory path to the `CacheManager`:

```python
cache = librosa._cache.CacheManager('/path/to/cache', verbose=0, level=10)
decorated_function = cache(level=-10)(my_function)
```

Caching can be disabled by setting the cache directory to `None`:

```python
cache = librosa._cache.CacheManager(None, verbose=0, level=10)
decorated_function = cache(level=-10)(my_function)
# In this case, decorated_function is identical to my_function
```

Sources: [tests/test_cache.py:38-45](), [tests/test_cache.py:48-55]()

### Caching Levels

The caching system uses a level-based mechanism to determine which functions should be cached:

1. Each `CacheManager` instance has a global level threshold
2. When decorating a function, a specific level can be provided
3. A function is cached only if its level is less than the manager's threshold
4. This allows for fine-grained control over which functions get cached

Example:
```python
# Create a cache manager with threshold 10
cache = librosa._cache.CacheManager('/path/to/cache', level=10)

# This function will be cached (level -10 < threshold 10)
cached_func = cache(level=-10)(expensive_function)

# This function will not be cached (level 20 > threshold 10)
not_cached_func = cache(level=20)(another_function)
```

Sources: [tests/test_cache.py:42-43](), [tests/test_cache.py:52]()

### Cache Management

The caching system provides methods to manage the cache:

- `clear()`: Removes all cached results, freeing up disk space

Sources: [tests/test_cache.py:50]()

## Implementation Details

The caching mechanism works by:

1. Creating a unique key based on the function and its arguments
2. Checking if a result exists in the cache for that key
3. If found, deserializing and returning the cached result
4. If not found, executing the function, serializing the result, storing it in the cache, and returning it

When caching is properly configured, repeated calls to the same function with the same parameters will retrieve the result from the cache rather than recomputing it.

```mermaid
flowchart TD
    Start["Function Call"] --> CheckCache["Check Cache"]
    CheckCache --> CacheHit{"Cache Hit?"}
    CacheHit -- "Yes" --> LoadCache["Load Result from Cache"]
    CacheHit -- "No" --> Execute["Execute Function"]
    Execute --> StoreCache["Store Result in Cache"]
    StoreCache --> ReturnComputed["Return Computed Result"]
    LoadCache --> ReturnCached["Return Cached Result"]
    ReturnComputed --> End["End"]
    ReturnCached --> End
```

Sources: [tests/test_cache.py:57-61]()

## Performance Considerations

The caching system offers a trade-off between disk space and computation time:

- **Benefits**: Significant speed improvements for repeated computations, especially for complex audio analyses
- **Costs**: Disk space usage, potential I/O bottlenecks for very large cached results
- **Memory Mapping**: The system may use memory mapping for efficient access to large cached results without loading the entire result into memory

For optimal performance, consider:
1. Setting appropriate cache levels to only cache expensive functions
2. Periodically clearing the cache to free disk space
3. Ensuring the cache directory is on a fast storage device

Sources: [tests/test_cache.py:17-22]()

## Practical Example

While the specific implementation details aren't fully visible in the provided test file, a typical pattern for using the caching system would be:

```python
import librosa
import os

# Set environment variables to configure caching
os.environ['LIBROSA_CACHE_DIR'] = '/tmp/librosa_cache'

# Load and process audio, potentially using cached results
y, sr = librosa.load('audio_file.mp3')
mfcc = librosa.feature.mfcc(y=y, sr=sr)
```

Behind the scenes, librosa's functions would use the caching system to store and retrieve computationally expensive intermediate results.

Sources: [tests/test_cache.py:17-22]()

## Related Components

The caching system interacts with several other librosa components:

1. **Feature Extraction Functions**: Core audio processing functions that benefit from caching
2. **File Operations**: For reading from and writing to the cache storage
3. **Array Manipulation**: For handling numpy arrays which are commonly cached objects

For more information on these components, see [Feature Extraction](#4), [File Operations](#9.2), and [Array Manipulation](#9.1).

---

# Page: Development and Contributing

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/environment-ci.yml](.github/environment-ci.yml)
- [.github/environment-docs.yml](.github/environment-docs.yml)
- [.github/environment-minimal.yml](.github/environment-minimal.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [AUTHORS.md](AUTHORS.md)
- [README.md](README.md)
- [docs/changelog.rst](docs/changelog.rst)
- [docs/conf.py](docs/conf.py)
- [librosa/version.py](librosa/version.py)
- [setup.cfg](setup.cfg)

</details>



This document provides a comprehensive guide for developers who want to contribute to the librosa library. It covers the development infrastructure, contribution workflow, and best practices. The development infrastructure consists of three main components:

- [Package Configuration and Build System](#10.1) - Modern Python packaging with `setup.cfg`, dependency management, and distribution
- [Testing and CI Pipeline](#10.2) - pytest-based testing across multiple Python versions and platforms
- [Documentation System](#10.3) - Sphinx with multi-version support, gallery examples, and API reference generation

## Development Infrastructure Overview

The librosa development infrastructure provides a modern, comprehensive system for package development, testing, and documentation. The diagram below shows the key components and their relationships:

**Development Infrastructure Components**

```mermaid
graph TB
    subgraph "Source Code"
        SRC["librosa/*<br/>Python modules"]
        TESTS["tests/*<br/>Test suite"]
        DOCS["docs/*<br/>Documentation"]
        EXAMPLES["examples/*<br/>Gallery examples"]
    end
    
    subgraph "Package Configuration"
        SETUP_CFG["setup.cfg<br/>metadata, dependencies"]
        SETUP_PY["setup.py<br/>build entry point"]
        VERSION["librosa/version.py<br/>version info"]
    end
    
    subgraph "CI/CD Pipeline"
        CI_WORKFLOW[".github/workflows/ci.yml<br/>test matrix"]
        ENV_MINIMAL[".github/environment-minimal.yml<br/>Python 3.8"]
        ENV_CI[".github/environment-ci.yml<br/>Python 3.9-3.13"]
        ENV_DOCS[".github/environment-docs.yml<br/>doc builds"]
    end
    
    subgraph "Testing Infrastructure"
        PYTEST["pytest<br/>test runner"]
        COVERAGE["coverage.py<br/>code coverage"]
        CODECOV["codecov<br/>reporting"]
    end
    
    subgraph "Documentation Build"
        SPHINX_CONF["docs/conf.py<br/>Sphinx config"]
        SPHINX_MULTI["sphinx-multiversion<br/>version selector"]
        SPHINX_GALLERY["sphinx-gallery<br/>example runner"]
    end
    
    subgraph "Distribution"
        PYPI["PyPI<br/>pip install"]
        CONDA["conda-forge<br/>conda install"]
    end
    
    SRC --> SETUP_CFG
    SETUP_CFG --> SETUP_PY
    VERSION --> SETUP_CFG
    
    CI_WORKFLOW --> ENV_MINIMAL
    CI_WORKFLOW --> ENV_CI
    CI_WORKFLOW --> ENV_DOCS
    
    ENV_MINIMAL --> PYTEST
    ENV_CI --> PYTEST
    
    TESTS --> PYTEST
    PYTEST --> COVERAGE
    COVERAGE --> CODECOV
    
    DOCS --> SPHINX_CONF
    EXAMPLES --> SPHINX_GALLERY
    SPHINX_CONF --> SPHINX_MULTI
    SPHINX_GALLERY --> SPHINX_CONF
    
    SETUP_CFG --> PYPI
    SETUP_CFG --> CONDA
```

Sources: [setup.cfg:29-171](), [docs/conf.py:1-419](), [.github/workflows/ci.yml:1-146](), [librosa/version.py:1-73]()

### Package Configuration

Librosa uses modern Python packaging standards with [setup.cfg:29-171]() as the primary configuration file. The package metadata includes:

| Configuration | Location | Purpose |
|--------------|----------|---------|
| Package metadata | [setup.cfg:29-61]() | Name, version, description, URLs, classifiers |
| Dependencies | [setup.cfg:65-81]() | Core runtime dependencies with version constraints |
| Optional dependencies | [setup.cfg:91-117]() | Grouped extras for `docs`, `tests`, `display` |
| Package data | [setup.cfg:85-90]() | Includes `py.typed` marker and example data |
| Type checking config | [setup.cfg:119-170]() | mypy configuration for type annotations |

The version string is defined in [librosa/version.py:8-9]() and imported dynamically by setup.cfg. See [Package Configuration and Build System](#10.1) for detailed information.

### Testing and CI

The testing infrastructure uses pytest with comprehensive coverage across multiple Python versions (3.8-3.13) and operating systems (Ubuntu, macOS, Windows). The CI pipeline is defined in [.github/workflows/ci.yml:1-146]() and uses three conda environment specifications:

- [.github/environment-minimal.yml:1-34]() - Python 3.8 with minimal dependency versions
- [.github/environment-ci.yml:1-34]() - Python 3.9-3.13 with current dependencies
- [.github/environment-docs.yml:1-37]() - Documentation build environment

Coverage reports are generated by [setup.cfg:10-17]() and uploaded to Codecov via [.github/workflows/ci.yml:136-145](). See [Testing and CI Pipeline](#10.2) for detailed information.

### Documentation System

The documentation system uses Sphinx with multiple extensions configured in [docs/conf.py:63-76]():

- `sphinx.ext.autodoc` - API reference from docstrings
- `sphinx.ext.autosummary` - Function indexing
- `sphinx_gallery.gen_gallery` - Executable example gallery
- `sphinx_multiversion` - Multi-version documentation builds
- `numpydoc` - NumPy-style docstring parsing
- `matplotlib.sphinxext.plot_directive` - Inline plot generation

Gallery examples in [examples/*]() are executed during documentation builds via [docs/conf.py:166-176](). Multi-version builds are controlled by [docs/conf.py:403-414](). See [Documentation System](#10.3) for detailed information.

## Contribution Workflow

The librosa contribution process follows a standard GitHub fork-and-pull-request workflow integrated with the CI/CD pipeline. The diagram below illustrates the complete workflow with specific commands and file references:

**Contribution Workflow with Code Entities**

```mermaid
flowchart TD
    A["Fork<br/>github.com/librosa/librosa"] --> B["Clone with submodules<br/>git clone --recursive"]
    B --> C["Set upstream<br/>git remote add upstream"]
    C --> D["Create conda env<br/>conda env update -f .github/environment-ci.yml"]
    D --> E["Install dev mode<br/>pip install -e .[tests]"]
    E --> F["Create branch<br/>git switch -c feature-branch"]
    F --> G["Edit librosa/* or tests/*"]
    G --> H["Run pytest"]
    H -->|"Pass"| I["Check coverage<br/>pytest --cov"]
    H -->|"Fail"| G
    I --> J["Run type checks<br/>mypy librosa"]
    J --> K["Commit changes<br/>git commit"]
    K --> L["Push to fork<br/>git push origin"]
    L --> M["Create PR on GitHub"]
    M --> N["CI: .github/workflows/ci.yml"]
    N --> O["Tests on multiple platforms"]
    O --> P["codecov/codecov-action@v5"]
    P --> Q["Update docs/changelog.rst"]
    Q --> R["Add self to AUTHORS.md"]
    R --> S["Review and merge to main"]
```

Sources: [README.md:68-96](), [.github/workflows/ci.yml:1-146](), [setup.cfg:10-17]()

## Setting Up the Development Environment

Setting up a development environment involves cloning the repository, configuring dependencies, and installing librosa in editable mode. The development environment uses conda for dependency management as specified in [.github/environment-ci.yml:1-34]().

### Environment Setup Steps

1. **Fork the repository**: Create a fork of https://github.com/librosa/librosa on GitHub.

2. **Clone with submodules**: The repository includes a test data submodule that must be cloned recursively:

   ```bash
   git clone --recursive git@github.com:YourLogin/librosa.git
   cd librosa
   git pull --recurse-submodules
   ```

3. **Configure upstream remote**: Add the main repository as `upstream` to sync with the latest changes:

   ```bash
   git remote add upstream git@github.com:librosa/librosa.git
   ```

4. **Create conda environment**: Use one of the provided environment files based on your needs:

   ```bash
   # Standard development environment (Python 3.9-3.13)
   conda create -n librosa-dev python=3.11
   conda env update -n librosa-dev --file .github/environment-ci.yml
   conda activate librosa-dev
   
   # Minimal environment for Python 3.8 testing
   conda env update -n librosa-dev --file .github/environment-minimal.yml
   
   # Documentation build environment
   conda env update -n librosa-dev --file .github/environment-docs.yml
   ```

5. **Install in editable mode**: Install librosa with optional test dependencies as specified in [setup.cfg:106-114]():

   ```bash
   python -m pip install -e '.[tests]'
   ```

   This installs librosa in editable mode (`-e`), allowing changes to the source code to be immediately available without reinstallation.

### Dependency Groups

The [setup.cfg:91-117]() file defines several optional dependency groups:

| Group | Installation | Purpose |
|-------|-------------|---------|
| `tests` | `pip install -e '.[tests]'` | pytest, coverage, matplotlib, resampy, samplerate |
| `docs` | `pip install -e '.[docs]'` | Sphinx, sphinx-gallery, numpydoc, theme packages |
| `display` | `pip install -e '.[display]'` | matplotlib ≥ 3.5.0 for visualization |

### Verifying Installation

After installation, verify the environment using [librosa/version.py:27-73]():

```python
import librosa
librosa.show_versions()
```

This displays the installed versions of librosa and all dependencies, useful for troubleshooting.

Sources: [README.md:68-101](), [setup.cfg:62-117](), [.github/environment-ci.yml:1-34](), [.github/environment-minimal.yml:1-34](), [.github/environment-docs.yml:1-37](), [librosa/version.py:27-73]()

## Git Workflow for Contributions

After setting up your environment, follow these steps to contribute:

```mermaid
graph TD
    subgraph "Local Development"
        A["Create branch"] --> B["Make changes"]
        B --> C["Run tests"]
        C -->|"Tests pass"| D["Commit changes"]
        C -->|"Tests fail"| B
        D --> E["Push to fork"]
    end
    
    subgraph "GitHub Pull Request"
        E --> F["Create pull request"]
        F --> G["Address review feedback"]
        G --> H["Update changelog.rst"]
        H --> I["Add yourself to AUTHORS.md"]
    end
```

1. **Create a branch**: Never work directly on the `main` branch.
   ```
   git switch -c <NAME-NEW-BRANCH>
   ```

2. **Make your changes**: Implement your feature or bug fix.

3. **Check the status** of your changes:
   ```
   git status
   ```

4. **Add and commit** your changes:
   ```
   git add <PATH-TO-MODIFIED-FILES>
   git commit -m "<COMMIT-MESSAGE>"
   ```

5. **Push to your fork**:
   ```
   git push --set-upstream origin <NAME-NEW-BRANCH>
   ```

6. **Create a pull request**: Go to your fork on GitHub and click 'Pull request'.

7. **Update documentation**: After your pull request is created, update `docs/changelog.rst` with a summary of your contribution. If you're a first-time contributor, add yourself to `AUTHORS.md`.

Sources: [CONTRIBUTING.md:41-106]()

## Code Quality Standards

Librosa maintains high code quality standards enforced through automated testing and style checks. Contributors must ensure their code meets these standards before submitting pull requests.

### Documentation Requirements

All functions must have docstrings following the [NumPy documentation format](https://numpydoc.readthedocs.io/en/latest/format.html). The documentation system is configured in [docs/conf.py:63-76]() with `numpydoc` extension enabled at [docs/conf.py:71]().

Docstring requirements:
- Summary line describing the function
- Parameters section with types and descriptions
- Returns section with type and description
- Examples section with runnable code (validated by doctest)
- References to related functions

### Testing Requirements

Run the test suite with coverage reporting as configured in [setup.cfg:10-17]():

```bash
# Run all tests with coverage
pytest

# Run with coverage report
pytest --cov-report term-missing --cov librosa

# Run specific test file
pytest tests/test_core.py

# Run with visualization test comparison
pytest --mpl tests/test_display.py
```

All new features should include corresponding tests in the `tests/` directory with good coverage. The CI pipeline runs tests across multiple Python versions and platforms as defined in [.github/workflows/ci.yml:20-69]().

### Code Style

Code style is enforced through flake8 configuration in [setup.cfg:19-28]():

```bash
# Install and run flake8
python -m pip install flake8
flake8 librosa
```

Style guidelines:
- Maximum line length: 119 characters ([setup.cfg:2]())
- PEP 8 compliance with exceptions for E203, W503 ([setup.cfg:3]())
- Docstring conventions from pydocstyle ([setup.cfg:5-8]())

### Type Checking

Librosa includes type annotations and uses mypy for type checking. Configuration is in [setup.cfg:119-170](). The package includes a `py.typed` marker at [setup.cfg:88]() for PEP 561 compliance.

```bash
# Run type checking
mypy librosa
```

See [Testing and CI Pipeline](#10.2) for comprehensive testing documentation.

Sources: [setup.cfg:1-171](), [docs/conf.py:63-76](), [.github/workflows/ci.yml:1-146]()

## Contributing to Documentation

Documentation is a critical part of librosa, built using Sphinx with multiple extensions. The documentation system is comprehensively covered in [Documentation System](#10.3).

### Quick Start for Documentation Contributions

1. **Install documentation dependencies** from [setup.cfg:92-105]():
   ```bash
   python -m pip install -e '.[docs]'
   ```

2. **Edit documentation files** in the `docs/` directory. Documentation uses reStructuredText format.

3. **Build HTML documentation**:
   ```bash
   cd docs/
   make html
   ```

4. **View the documentation** by opening `docs/_build/html/index.html` in a web browser.

### Documentation Structure

The documentation system configured in [docs/conf.py:1-419]() includes:

| Component | Configuration | Purpose |
|-----------|--------------|---------|
| API Reference | [docs/conf.py:64-65]() | `autodoc`, `autosummary` for function documentation |
| Examples Gallery | [docs/conf.py:69]() | `sphinx-gallery` executes example scripts |
| Multi-version | [docs/conf.py:73]() | `sphinx-multiversion` builds multiple versions |
| Math Rendering | [docs/conf.py:68]() | `mathjax` for mathematical formulas |
| Cross-references | [docs/conf.py:67]() | `intersphinx` links to other projects |

### Gallery Examples

Example scripts in the `examples/` directory are executed during documentation builds via sphinx-gallery configuration at [docs/conf.py:166-176](). Examples must:
- Be valid Python scripts with `.py` extension
- Include docstring header with title and description
- Run within reasonable time limits
- Reset matplotlib state using the callback at [docs/conf.py:151-162]()

### Multi-version Documentation

Multi-version support is configured at [docs/conf.py:403-414]() with:
- `smv_branch_whitelist` - Builds main branch ([docs/conf.py:403-405]())
- `smv_tag_whitelist` - Builds specific release tags ([docs/conf.py:406-408]())
- `smv_remote_whitelist` - Only builds from origin remote ([docs/conf.py:410]())

Build multi-version docs:
```bash
sphinx-multiversion docs/ build/html/
```

See [Documentation System](#10.3) for complete documentation about the build system.

Sources: [docs/conf.py:1-419](), [setup.cfg:92-105]()

## Filing Bugs and Feature Requests

If you encounter a bug or want to request a feature:

1. **Check existing issues** to make sure it's not already being addressed.

2. **Create a new issue** on the [GitHub issue tracker](https://github.com/librosa/librosa/issues).

3. **Format code snippets and error messages** using appropriate code blocks.

4. **Include system information**:
   ```python
   import platform; print(platform.platform())
   import sys; print("Python", sys.version)
   import numpy; print("NumPy", numpy.__version__)
   import scipy; print("SciPy", scipy.__version__)
   import librosa; print("librosa", librosa.__version__)
   ```

For general questions about using librosa, use the [discussion forum](https://groups.google.com/forum/#!forum/librosa) instead of the issue tracker.

Sources: [CONTRIBUTING.md:107-133](), [docs/troubleshooting.rst:1-9]()

## Troubleshooting Contribution Issues

### Testing in Isolated Environments

When testing librosa in environments with restricted network access (common in packaging workflows), use the `--librosa-isolation` flag:

```
pytest --librosa-isolation
```

This skips any tests that require network access, such as those that fetch example audio files or citation data.

### Numba Caching Issues

If you experience stalling during imports or function execution, it may be due to Numba compilation caching issues:

1. Install librosa as the same user who will be executing code, preferably in a virtual environment.
2. Set the `NUMBA_CACHE_DIR` environment variable to a directory with appropriate write permissions.

Sources: [docs/troubleshooting.rst:54-74](), [docs/troubleshooting.rst:76-91]()

---

# Page: Package Configuration and Build System

# Package Configuration and Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.coveragerc](.coveragerc)
- [.github/environment-ci.yml](.github/environment-ci.yml)
- [.github/environment-docs.yml](.github/environment-docs.yml)
- [.github/environment-minimal.yml](.github/environment-minimal.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [README.md](README.md)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)

</details>



This document explains the package configuration and build system for librosa, focusing on the modern Python packaging approach using `setup.cfg` for declarative metadata and dependency management. The configuration defines how librosa is built, distributed via PyPI and conda-forge, and how dependencies are organized into core and optional groups.

## Modern Packaging Architecture

Librosa uses a modern Python packaging setup that separates configuration from executable code. The build system follows PEP 517/518 standards with a minimal `setup.py` entry point and declarative configuration in `setup.cfg`.

**Package Build Flow**

```mermaid
flowchart LR
    setupcfg["setup.cfg<br/>(declarative metadata)"] --> setuppy["setup.py<br/>(minimal entry point)"]
    setuppy --> setuptools["setuptools build system"]
    setuptools --> wheel["wheel distribution"]
    setuptools --> sdist["source distribution"]
    wheel --> pypi["PyPI Repository"]
    sdist --> pypi
    pypi --> pipinstall["pip install librosa"]
    setupcfg --> condabuild["conda-forge recipe"]
    condabuild --> condapkg["conda package"]
    condapkg --> condainstall["conda install librosa"]
```

Sources: [setup.py:1-5](), [setup.cfg:29-89]()

## Package Metadata Configuration

The `[metadata]` section in `setup.cfg` defines the package's identity and classification information that appears on PyPI and in package indexes.

**Core Metadata Structure**

```mermaid
flowchart TB
    metadata["[metadata] section"]
    metadata --> identity["Identity<br/>name, version, description"]
    metadata --> author["Author Information<br/>author, author_email"]
    metadata --> license["Licensing<br/>license, license_file"]
    metadata --> urls["Project URLs<br/>documentation, source, tracker"]
    metadata --> classifiers["PyPI Classifiers<br/>python versions, topics"]
    
    identity --> pypi["PyPI Package Page"]
    author --> pypi
    license --> pypi
    urls --> pypi
    classifiers --> pypi
```

Sources: [setup.cfg:29-61]()

### Version Management

The package version is retrieved dynamically from the source code:

```ini
version = attr: librosa.version.version
```

This approach keeps the version definition in a single location within the librosa source tree, avoiding duplication and synchronization issues.

Sources: [setup.cfg:31]()

### Project URLs and Metadata

| Metadata Field | Value | Purpose |
|---------------|-------|---------|
| `name` | `librosa` | Package name on PyPI |
| `url` | `https://librosa.org` | Main project website |
| `author` | `Brian McFee, librosa development team` | Primary maintainer |
| `license` | `ISC` | OSI-approved permissive license |
| `project_urls` | Documentation, Download, Source, Tracker, Discussion | Links to project resources |

Sources: [setup.cfg:30-46]()

### Python Version Classifiers

The package declares support for Python 3.8 through 3.13 using PyPI classifiers:

```ini
Programming Language :: Python :: 3.8
Programming Language :: Python :: 3.9
Programming Language :: Python :: 3.10
Programming Language :: Python :: 3.11
Programming Language :: Python :: 3.12
Programming Language :: Python :: 3.13
```

These classifiers help users understand compatibility and enable tooling to select appropriate versions.

Sources: [setup.cfg:55-60]()

## Dependency Specification

The `[options]` section defines the package's runtime dependencies and Python version requirements. Librosa uses pinned minimum versions to ensure compatibility while allowing users to benefit from newer releases.

**Core Dependencies Architecture**

```mermaid
flowchart TB
    subgraph "Audio I/O"
        audioread["audioread >= 2.1.9"]
        soundfile["soundfile >= 0.12.1"]
        soxr["soxr >= 0.3.2"]
    end
    
    subgraph "Numerical Computing"
        numpy["numpy >= 1.22.3"]
        scipy["scipy >= 1.6.0"]
        sklearn["scikit-learn >= 1.1.0"]
    end
    
    subgraph "Performance"
        numba["numba >= 0.51.0"]
        joblib["joblib >= 1.0"]
    end
    
    subgraph "Utilities"
        decorator["decorator >= 4.3.0"]
        pooch["pooch >= 1.1"]
        lazy["lazy_loader >= 0.1"]
        typing["typing_extensions >= 4.1.1"]
        msgpack["msgpack >= 1.0"]
    end
    
    subgraph "Python 3.13+ Compatibility"
        aifc["standard-aifc"]
        sunau["standard-sunau"]
    end
```

Sources: [setup.cfg:65-81]()

### Core Dependencies Table

| Package | Minimum Version | Purpose |
|---------|----------------|---------|
| `audioread` | 2.1.9 | Fallback audio loading via ffmpeg/GStreamer |
| `numba` | 0.51.0 | JIT compilation for performance-critical loops |
| `numpy` | 1.22.3 | Array operations and numerical computing |
| `scipy` | 1.6.0 | Signal processing and scientific computing |
| `scikit-learn` | 1.1.0 | Machine learning algorithms (clustering, NMF) |
| `joblib` | 1.0 | Parallel processing and caching |
| `decorator` | 4.3.0 | Function decorators for API management |
| `soundfile` | 0.12.1 | Primary audio I/O via libsndfile |
| `pooch` | 1.1 | Data file downloading and caching |
| `soxr` | 0.3.2 | High-quality audio resampling |
| `typing_extensions` | 4.1.1 | Type hints for older Python versions |
| `lazy_loader` | 0.1 | Lazy module loading for faster imports |
| `msgpack` | 1.0 | Binary serialization for cache files |

Sources: [setup.cfg:65-78]()

### Python Version Requirements

```ini
python_requires = >=3.8
```

Librosa requires Python 3.8 or later. For Python 3.13+, additional compatibility packages are conditionally installed:

```ini
standard-aifc; python_version >= '3.13'
standard-sunau; python_version >= '3.13'
```

These packages restore the `aifc` and `sunau` modules that were removed from Python 3.13's standard library.

Sources: [setup.cfg:79-82]()

## Optional Dependency Groups

Librosa organizes optional dependencies into functional groups using `[options.extras_require]`. Users can install specific groups based on their needs.

**Optional Dependency Groups**

```mermaid
flowchart TB
    librosa["librosa core package"]
    
    librosa -->|"pip install librosa[docs]"| docs["docs group<br/>sphinx, numpydoc,<br/>sphinx-gallery"]
    librosa -->|"pip install librosa[tests]"| tests["tests group<br/>pytest, pytest-cov,<br/>matplotlib"]
    librosa -->|"pip install librosa[display]"| display["display group<br/>matplotlib"]
    
    docs --> docbuild["Documentation Generation"]
    tests --> testing["Test Execution"]
    display --> visualization["Visualization Functions"]
```

Sources: [setup.cfg:91-117]()

### Documentation Dependencies (`docs`)

The `docs` group includes everything needed to build the Sphinx documentation:

| Package | Purpose |
|---------|---------|
| `numpydoc` | NumPy-style docstring parsing |
| `sphinx >= 5.0` | Documentation generator |
| `sphinx_rtd_theme >= 1.2.0` | ReadTheDocs theme |
| `sphinx-multiversion >= 0.2.3` | Multi-version documentation support |
| `sphinx-gallery >= 0.7` | Example gallery generation |
| `sphinx-copybutton >= 0.5.2` | Copy button for code blocks |
| `sphinxcontrib-svg2pdfconverter` | SVG to PDF conversion for LaTeX |
| `sphinxcontrib-googleanalytics >= 0.4` | Analytics integration |
| `matplotlib >= 3.5.0` | Plotting for examples |
| `mir_eval >= 0.5` | Music information retrieval evaluation |
| `ipython >= 7.0` | Interactive examples |
| `presets` | Configuration presets |

Sources: [setup.cfg:92-105]()

### Testing Dependencies (`tests`)

The `tests` group provides the testing infrastructure:

| Package | Purpose |
|---------|---------|
| `pytest` | Test framework |
| `pytest-cov` | Coverage reporting |
| `pytest-mpl` | Matplotlib image comparison |
| `matplotlib >= 3.5.0` | Visualization testing |
| `packaging >= 20.0` | Version parsing |
| `samplerate` | Alternative resampling backend |
| `resampy >= 0.2.2` | Alternative resampling backend |
| `types-decorator` | Type stubs for decorator package |

Sources: [setup.cfg:106-114]()

### Display Dependencies (`display`)

The minimal `display` group enables visualization functions:

```ini
[options.extras_require]
display =
    matplotlib >= 3.5.0
```

This group is separate to allow users who only need audio processing to avoid installing matplotlib.

Sources: [setup.cfg:115-117]()

## Package Data and File Inclusion

The `[options.package_data]` section specifies non-Python files to include in the distribution:

```ini
[options.package_data]
librosa =
    util/example_data/*
    py.typed
    core/intervals.msgpack
```

**Included Package Data**

```mermaid
flowchart LR
    pkgdata["Package Data Files"]
    pkgdata --> examples["util/example_data/*<br/>Sample audio files"]
    pkgdata --> typed["py.typed<br/>PEP 561 type marker"]
    pkgdata --> intervals["core/intervals.msgpack<br/>Musical interval data"]
```

Sources: [setup.cfg:85-89]()

- `util/example_data/*`: Sample audio files for testing and examples
- `py.typed`: Marker file indicating the package includes type hints (PEP 561)
- `core/intervals.msgpack`: Precomputed musical interval data for performance

## Configuration for Code Quality Tools

The `setup.cfg` file also contains configuration for various development tools used in the project:

### PyTest Configuration

```ini
[tool:pytest]
xfail_strict = true
addopts = --cov-report term-missing --cov librosa --cov-report=xml --mpl --mpl-baseline-path=tests/baseline_images/test_display
```

Enables strict expected failures, coverage reporting with XML output, and matplotlib baseline image testing.

Sources: [setup.cfg:10-17]()

### Code Style Configuration

The project uses multiple linters with specific configurations:

| Tool | Configuration | Purpose |
|------|--------------|---------|
| `pycodestyle` | `max-line-length=119`, ignore `E203,W503` | PEP 8 style checking |
| `pydocstyle` | NumPy convention with modifications | Docstring style validation |
| `flake8` | Error-level checks only (`E9`, `F63`, `F7`, `F82`) | Syntax error detection |
| `mypy` | Strict mode with selective relaxations | Static type checking |

Sources: [setup.cfg:1-28](), [setup.cfg:119-170]()

### Type Checking with MyPy

The mypy configuration enables strict type checking while allowing flexibility for external libraries:

```ini
[mypy]
strict = True
follow_imports = silent
plugins = numpy.typing.mypy_plugin
```

Libraries without type stubs are ignored:

```ini
[mypy-scipy.*]
ignore_missing_imports = True

[mypy-soundfile.*]
ignore_missing_imports = True
```

Sources: [setup.cfg:119-170]()

## Build Process and Entry Point

### Minimal setup.py

The `setup.py` file serves as a minimal entry point for the build system:

```python
from setuptools import setup

if __name__ == '__main__':
    setup()
```

This delegates all configuration to `setup.cfg`, following modern Python packaging best practices. The declarative configuration in `setup.cfg` is preferred over imperative code in `setup.py`.

Sources: [setup.py:1-5]()

### Installation Methods

**Installation via pip from PyPI:**

```bash
python -m pip install librosa
```

**Installation from source:**

```bash
python -m pip install -e .
```

**Installation with optional dependencies:**

```bash
python -m pip install librosa[display]
python -m pip install librosa[tests]
python -m pip install librosa[docs]
```

**Installation via conda:**

```bash
conda install -c conda-forge librosa
```

Sources: [README.md:49-96]()

## Environment Files for CI/CD

The repository includes environment files for reproducible development and CI environments:

**Environment File Organization**

```mermaid
flowchart TB
    minimal["environment-minimal.yml<br/>Python 3.8<br/>Minimum versions"]
    ci["environment-ci.yml<br/>Python 3.9-3.13<br/>Standard testing"]
    docs["environment-docs.yml<br/>Documentation building"]
    
    minimal --> citest["CI Testing Matrix"]
    ci --> citest
    docs --> docbuild["Documentation Build"]
    
    citest --> ubuntu["Ubuntu Testing"]
    citest --> macos["macOS Testing"]
    citest --> windows["Windows Testing"]
```

Sources: [.github/environment-minimal.yml:1-34](), [.github/environment-ci.yml:1-34](), [.github/environment-docs.yml:1-37]()

### environment-minimal.yml

Tests the minimum supported versions of all dependencies on Python 3.8, ensuring backward compatibility:

```yaml
scipy==1.6.0
numba==0.51.0
numpy==1.22.3
```

Sources: [.github/environment-minimal.yml:1-34]()

### environment-ci.yml

Standard testing environment with current dependency versions for Python 3.9-3.13:

```yaml
numpy>=1.22.3
scipy>=1.6.0
scikit-learn>=1.1.0
```

Sources: [.github/environment-ci.yml:1-34]()

### environment-docs.yml

Documentation build environment with additional packages for example execution and documentation generation:

```yaml
sphinx>=5.1.0
sphinx-gallery>=0.10.1
sphinx_rtd_theme>=1.2.0
```

Sources: [.github/environment-docs.yml:1-37]()

## Development Workflow

### Git Workflow

Once your environment is set up, follow these steps for making changes:

1. Create a new branch for your changes:
   ```bash
   git switch -c <NAME-NEW-BRANCH>
   ```

2. Make and test your changes locally

3. Commit your changes:
   ```bash
   git add <PATH-TO-MODIFIED-FILES>
   git commit -m "<COMMIT-MESSAGE>"
   ```

4. Push to your fork:
   ```bash
   git push --set-upstream origin <NAME-NEW-BRANCH>
   ```

5. Create a pull request on GitHub

Sources: [CONTRIBUTING.md:41-67]()

### Testing your Changes

All contributions should be tested to ensure they work correctly and don't break existing functionality. To run the test suite:

```bash
pytest
```

For testing visualization components that rely on image baseline comparison:

```bash
pytest --mpl-generate-path=tmp tests/test_display.py
```

Sources: [CONTRIBUTING.md:80-98](), [setup.cfg:10-17]()

### Code Quality Checks

Before submitting your contribution, ensure your code follows the project's coding standards using flake8:

```bash
python -m pip install flake8
flake8 librosa
```

The project uses several code quality tools configured in the `setup.cfg` file:

- `pycodestyle` for Python code style checking
- `pydocstyle` for docstring style checking
- `flake8` for code linting
- `mypy` for static type checking

Sources: [CONTRIBUTING.md:85-88](), [setup.cfg:1-170]()

## Documentation Development

If your changes include new features or modify existing ones, you should update the documentation. To build the documentation locally:

1. Install documentation dependencies:
   ```bash
   python -m pip install -e '.[docs]'
   ```

2. Build the documentation:
   ```bash
   cd docs
   make html
   ```

3. View the documentation in a web browser by opening `_build/html/index.html`

Remember to update the `docs/changelog.rst` file with a brief summary of your contribution.

Sources: [CONTRIBUTING.md:135-146](), [.github/environment-docs.yml:1-37]()

## Special Testing Considerations

### Isolated Testing

For testing in environments without network access (common in packaging workflows), you can use the `--librosa-isolation` flag to skip tests that require network connectivity:

```bash
pytest --librosa-isolation
```

This is useful for CI/CD pipelines or environments with restricted network access.

```mermaid
flowchart TD
    A["pytest"] --> B{Network Access?}
    B -- Yes --> C["Run All Tests"]
    B -- No --> D["Run with --librosa-isolation"]
    D --> E["Skip Network-Dependent Tests"]
    C --> F["Complete Test Suite"]
    E --> G["Reduced Test Coverage"]
```

Sources: [tests/conftest.py:1-30](), [tests/README.md:1-12](), [docs/troubleshooting.rst:76-90]()

### Testing with Visual Components

For tests involving visualization (using matplotlib):

```bash
pytest --mpl tests/test_display.py
```

To update baseline images for visual tests:

```bash
pytest --mpl-generate-path=tmp tests/test_display.py
```

Then inspect the new images in the `tmp` directory and copy them to `tests/baseline_images/test_display/` if they look correct.

Sources: [CONTRIBUTING.md:90-98](), [setup.cfg:10-17]()

## Troubleshooting Common Issues

### Numba Compilation Issues

If `import librosa` hangs indefinitely during development, it may be due to numba trying to compile functions without proper write permissions. Solutions include:

1. Install librosa in a virtual environment where you have write permissions
2. Set the `NUMBA_CACHE_DIR` environment variable to a writable directory

Sources: [docs/troubleshooting.rst:54-74]()

### Audio Backends

When developing features that involve audio loading, be aware that:

- `libsndfile` (via `soundfile`) is the primary backend for audio loading
- `audioread` is used as a fallback for formats not supported by `soundfile` (e.g., MP3 in older versions)
- For full audio format support, install `ffmpeg` or `GStreamer`

Sources: [README.md:107-175]()

---

# Page: Testing and CI Pipeline

# Testing and CI Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/environment-ci.yml](.github/environment-ci.yml)
- [.github/environment-docs.yml](.github/environment-docs.yml)
- [.github/environment-minimal.yml](.github/environment-minimal.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [README.md](README.md)
- [setup.cfg](setup.cfg)

</details>



## Purpose and Scope

This document describes librosa's comprehensive testing infrastructure and continuous integration (CI) pipeline. It covers the pytest-based testing framework, code coverage reporting, multi-platform CI workflows, type checking with mypy, and quality gates that ensure code quality across Python 3.8-3.13 and multiple operating systems.

For information about package configuration and build systems, see [Package Configuration and Build System](#10.1). For documentation build processes, see [Documentation System](#10.3).

---

## Overview

Librosa maintains a robust testing infrastructure that validates functionality across:
- **Python versions**: 3.8 through 3.13
- **Operating systems**: Ubuntu Linux (x86-64 and ARM64), macOS, Windows
- **Dependency configurations**: Minimal (exact lower bounds) and current (latest compatible)
- **Test types**: Unit tests, integration tests, image comparison tests

The CI pipeline is implemented using GitHub Actions and runs automatically on every push to `main` and on all pull requests. Code coverage is tracked via Codecov, with coverage reports generated for every test run.

Sources: [.github/workflows/ci.yml:1-146](), [README.md:13-15]()

---

## Testing Framework

### pytest Configuration

Librosa uses pytest as its test runner with extensive configuration defined in `setup.cfg`. The pytest configuration includes:

**Configuration Block:**
```ini
[tool:pytest]
xfail_strict = true
addopts = --cov-report term-missing --cov librosa --cov-report=xml --mpl --mpl-baseline-path=tests/baseline_images/test_display
filterwarnings =
    ignore::DeprecationWarning:audioread.*
    ignore::DeprecationWarning:resampy.*
```

Key settings:
- **`xfail_strict = true`**: Tests marked with `xfail` that unexpectedly pass will cause test failures, ensuring expected failures are actually failing
- **Coverage integration**: Automatically generates coverage reports during test execution
- **Image comparison**: Uses `pytest-mpl` plugin to validate visualization outputs against baseline images stored in `tests/baseline_images/test_display`
- **Warning filters**: Suppresses deprecation warnings from external dependencies (`audioread`, `resampy`) that are being phased out

Sources: [setup.cfg:10-17]()

### Code Coverage Reporting

Coverage tracking is configured through pytest's `--cov` options:
- **`--cov librosa`**: Measures coverage of the `librosa` package
- **`--cov-report term-missing`**: Shows line numbers of uncovered code in terminal output
- **`--cov-report=xml`**: Generates XML report for Codecov integration

Coverage reports are uploaded to Codecov after every test run in CI, providing visibility into which code paths are exercised by the test suite.

Sources: [setup.cfg:12](), [.github/workflows/ci.yml:136-145]()

### Image Comparison Testing

For the visualization module ([Display](#8)), librosa uses `pytest-mpl` to validate that generated plots match expected outputs:
- Baseline images are stored in `tests/baseline_images/test_display/`
- The `--mpl` flag enables matplotlib image comparison
- Tests can generate new baseline images or compare against existing ones
- This ensures visual regressions are caught automatically

Sources: [setup.cfg:12](), [.github/environment-ci.yml:25]()

### Type Checking with mypy

Static type checking is configured in `setup.cfg` under the `[mypy]` section:

```ini
[mypy]
check_untyped_defs = True
allow_redefinition = True
follow_imports = silent
strict = True
disallow_untyped_defs = False
disallow_incomplete_defs = False
disallow_untyped_calls = False
```

The configuration:
- Enables strict type checking with selective relaxations for gradual typing adoption
- Uses the NumPy typing plugin: `plugins = numpy.typing.mypy_plugin`
- Ignores missing type stubs for external dependencies (scipy, soundfile, sklearn, matplotlib, numba, etc.)

The type checking runs as part of the test suite and helps catch type-related errors before runtime.

Sources: [setup.cfg:119-170]()

---

## Continuous Integration Pipeline

### GitHub Actions Workflow Structure

```mermaid
graph TB
    Trigger["Trigger Events<br/>(push to main, pull requests)"]
    Concurrency["Concurrency Control<br/>Cancel in-progress runs"]
    
    Trigger --> Concurrency
    Concurrency --> TestJob["test job"]
    
    subgraph "Test Job Steps"
        Checkout["checkout@v4<br/>Clone repository with submodules"]
        WinTmp["Create short temp directory<br/>(Windows only)"]
        OSDeps["Install OS dependencies<br/>libsamplerate on Linux/macOS"]
        Cache["Cache conda packages<br/>actions/cache@v4"]
        SetupConda["setup-miniconda@v3<br/>Install Conda environment"]
        CondaInfo["Display conda info and list"]
        InstallPkg["Install librosa package<br/>pip install -e .[tests]"]
        RunTests["Run pytest"]
        UploadCov["Upload to Codecov<br/>codecov-action@v5"]
    end
    
    TestJob --> Checkout
    Checkout --> WinTmp
    WinTmp --> OSDeps
    OSDeps --> Cache
    Cache --> SetupConda
    SetupConda --> CondaInfo
    CondaInfo --> InstallPkg
    InstallPkg --> RunTests
    RunTests --> UploadCov
```

**CI Workflow: GitHub Actions Pipeline**

The workflow is defined in `.github/workflows/ci.yml` and executes on every push and pull request. It includes concurrency controls to cancel outdated runs when new commits are pushed.

Sources: [.github/workflows/ci.yml:1-14](), [.github/workflows/ci.yml:70-145]()

### Test Matrix Strategy

Librosa tests across a comprehensive matrix of Python versions, operating systems, and dependency configurations:

```mermaid
graph LR
    subgraph "Python 3.8 - Minimal"
        P38["Python 3.8<br/>Ubuntu<br/>environment-minimal.yml<br/>channel-priority: flexible"]
    end
    
    subgraph "Python 3.9-3.12 - Current"
        P39["Python 3.9<br/>Ubuntu<br/>environment-ci.yml<br/>channel-priority: strict"]
        P310["Python 3.10<br/>Ubuntu<br/>environment-ci.yml<br/>channel-priority: strict"]
        P311["Python 3.11<br/>Ubuntu<br/>environment-ci.yml<br/>channel-priority: strict"]
        P312["Python 3.12<br/>Ubuntu<br/>environment-ci.yml<br/>channel-priority: strict"]
    end
    
    subgraph "Python 3.13 - Multi-Platform"
        P313U["Python 3.13<br/>Ubuntu x86-64<br/>environment-ci.yml<br/>channel-priority: strict"]
        P313A["Python 3.13<br/>Ubuntu ARM64<br/>environment-ci.yml<br/>channel-priority: strict"]
        P313M["Python 3.13<br/>macOS<br/>environment-ci.yml<br/>channel-priority: flexible"]
        P313W["Python 3.13<br/>Windows<br/>environment-ci.yml<br/>channel-priority: strict"]
    end
```

**Test Matrix Configuration**

| Python Version | OS | Environment File | Channel Priority | Purpose |
|---|---|---|---|---|
| 3.8 | Ubuntu | environment-minimal.yml | flexible | Test minimum dependency versions |
| 3.9 | Ubuntu | environment-ci.yml | strict | Current dependencies |
| 3.10 | Ubuntu | environment-ci.yml | strict | Current dependencies |
| 3.11 | Ubuntu | environment-ci.yml | strict | Current dependencies |
| 3.12 | Ubuntu | environment-ci.yml | strict | Current dependencies |
| 3.13 | Ubuntu x86-64 | environment-ci.yml | strict | Latest Python, x86 |
| 3.13 | Ubuntu ARM64 | environment-ci.yml | strict | Latest Python, ARM |
| 3.13 | macOS | environment-ci.yml | flexible | Latest Python, macOS |
| 3.13 | Windows | environment-ci.yml | strict | Latest Python, Windows |

The matrix uses `fail-fast: false` to ensure all configurations complete even if one fails, providing comprehensive feedback on platform-specific issues.

Sources: [.github/workflows/ci.yml:20-68]()

### Environment Configuration Files

Librosa maintains three conda environment files for different testing scenarios:

#### environment-minimal.yml
Pins all dependencies to their minimum supported versions:
- `audioread==2.1.9`
- `scipy==1.6.0`
- `scikit-learn==1.1.0`
- `numba==0.51.0`
- `numpy==1.22.3`
- etc.

This ensures librosa functions correctly with the oldest supported dependency versions, validating the lower bounds specified in `setup.cfg`.

Sources: [.github/environment-minimal.yml:1-34]()

#### environment-ci.yml
Specifies minimum version constraints with `>=` operators:
- `audioread>=2.1.9`
- `scipy>=1.6.0`
- `numpy>=1.22.3`
- etc.

This allows conda to resolve to the latest compatible versions, testing against current dependency releases.

Sources: [.github/environment-ci.yml:1-34]()

#### environment-docs.yml
Extended environment for building documentation, including:
- All core dependencies
- Documentation tools: sphinx, numpydoc, sphinx-gallery, sphinx-multiversion
- Visualization tools: matplotlib
- Example dependencies: mir-eval, ffmpeg

Sources: [.github/environment-docs.yml:1-37]()

### Dependency Installation Process

```mermaid
sequenceDiagram
    participant GHA as "GitHub Actions Runner"
    participant Cache as "Conda Package Cache"
    participant Conda as "Miniconda"
    participant System as "System Package Manager"
    participant Pip as "pip"
    
    GHA->>System: Install OS-specific dependencies<br/>(libsamplerate on Linux/macOS)
    GHA->>Cache: Check for cached conda packages<br/>(keyed by OS, arch, Python version, env file hash)
    
    alt Cache Hit
        Cache->>GHA: Restore cached packages
    else Cache Miss
        GHA->>Conda: Download packages
        GHA->>Cache: Store packages for future runs
    end
    
    GHA->>Conda: setup-miniconda@v3<br/>Create environment from yml file
    Conda->>GHA: Environment ready
    
    GHA->>Conda: conda info -a<br/>Display configuration
    GHA->>Conda: conda list<br/>List installed packages
    
    GHA->>Pip: pip install -e .[tests]<br/>Install librosa in editable mode with test extras
    Pip->>GHA: Installation complete
    
    GHA->>GHA: Run pytest
```

**Dependency Installation Flow in CI**

Key steps in the dependency installation process:

1. **OS Dependencies**: Platform-specific libraries installed via system package managers
   - Linux: `apt-get install libsamplerate0`
   - macOS: `brew install libsamplerate`
   
2. **Conda Cache**: Package cache keyed by `${{ runner.os }}-${{ runner.arch }}-${{ matrix.python-version }}-conda-${{ env.CACHE_NUMBER }}-${{ hashFiles(matrix.envfile) }}`
   - Significantly speeds up CI runs by avoiding redundant downloads
   - Cache invalidated when environment files change

3. **Conda Environment Setup**: Uses `conda-incubator/setup-miniconda@v3`
   - Creates environment named `test`
   - Installs packages from specified environment file
   - Configures channel priority (strict or flexible)

4. **Librosa Installation**: `pip install -e .[tests]`
   - Editable install for testing local changes
   - Includes test extras: pytest, pytest-cov, pytest-mpl, resampy, samplerate

Sources: [.github/workflows/ci.yml:87-130]()

### Windows-Specific Workarounds

Windows CI runs include special handling for path length issues:

```yaml
- name: Create short temp directory (Windows only)
  if: runner.os == 'Windows'
  run: mkdir C:\tmp
  shell: cmd

- name: Set environment variables (Windows only)
  if: runner.os == 'Windows'
  run: |
    echo "TMP=C:\tmp" >> $env:GITHUB_ENV
    echo "TEMP=C:\tmp" >> $env:GITHUB_ENV
  shell: pwsh
```

This creates a short temporary directory path (`C:\tmp`) to avoid Windows path length limitations that can cause issues with deep directory structures in test execution.

Sources: [.github/workflows/ci.yml:75-85]()

---

## Quality Gates and Coverage Reporting

### Test Execution

Tests are executed with the simple command:
```bash
pytest
```

All configuration is read from `setup.cfg`, including:
- Coverage measurement
- Image comparison
- Warning filters
- Test discovery paths

Sources: [.github/workflows/ci.yml:132-134]()

### Coverage Upload to Codecov

```mermaid
graph LR
    PyTest["pytest execution<br/>with coverage enabled"]
    XMLReport["coverage.xml<br/>generated"]
    CodecovAction["codecov-action@v5"]
    CodecovAPI["Codecov API"]
    Dashboard["Codecov Dashboard<br/>codecov.io/gh/librosa/librosa"]
    
    PyTest --> XMLReport
    XMLReport --> CodecovAction
    CodecovAction --> CodecovAPI
    CodecovAPI --> Dashboard
    
    Token["CODECOV_TOKEN<br/>(GitHub secret)"]
    Metadata["Metadata:<br/>- OS<br/>- Python version<br/>- flags: unittests"]
    
    Token --> CodecovAction
    Metadata --> CodecovAction
```

**Coverage Upload Flow**

Coverage data is uploaded after each test run:
- **Token**: Uses `CODECOV_TOKEN` secret for authentication
- **Files**: Uploads `./coverage.xml` generated by pytest-cov
- **Flags**: Tagged with `unittests` flag
- **Environment variables**: Records OS and Python version
- **Failure handling**: `fail_ci_if_error: true` causes CI to fail if upload fails

The Codecov badge in README shows current coverage percentage and links to detailed coverage reports.

Sources: [.github/workflows/ci.yml:136-145](), [README.md:14]()

### Quality Gates

The CI pipeline enforces several quality gates:

1. **Test Execution**: All tests must pass across all matrix configurations
2. **Coverage Reporting**: Coverage data must be successfully uploaded
3. **Type Checking**: mypy type checking runs as part of the test suite
4. **Image Comparison**: Visualization tests must match baseline images
5. **Platform Compatibility**: Tests must pass on Linux, macOS, and Windows
6. **Python Version Support**: Tests must pass on Python 3.8-3.13

If any quality gate fails, the pull request cannot be merged until the issue is resolved.

### CI Status Badges

The README displays CI status badges:

```markdown
[![CI](https://github.com/librosa/librosa/actions/workflows/ci.yml/badge.svg)](https://github.com/librosa/librosa/actions/workflows/ci.yml)
[![codecov](https://codecov.io/gh/librosa/librosa/branch/main/graph/badge.svg?token=ULWnUHaIJC)](https://codecov.io/gh/librosa/librosa)
```

These provide at-a-glance visibility into:
- CI workflow status (passing/failing)
- Current code coverage percentage
- Links to detailed test results and coverage reports

Sources: [README.md:13-14]()

---

## Test Dependencies and Extras

### Test Extras Group

The `[tests]` extras group in `setup.cfg` specifies testing-specific dependencies:

```ini
[options.extras_require]
tests =
    matplotlib >= 3.5.0
    packaging >= 20.0
    pytest-mpl
    pytest-cov
    pytest
    samplerate
    resampy >= 0.2.2
    types-decorator
```

These dependencies include:
- **pytest ecosystem**: pytest, pytest-cov, pytest-mpl
- **Audio backends**: samplerate, resampy (for testing alternative resampling backends)
- **Visualization**: matplotlib (required for display module tests)
- **Type hints**: types-decorator (for mypy type checking)
- **Utilities**: packaging (for version comparison in tests)

Installing with `pip install -e .[tests]` ensures all testing dependencies are available.

Sources: [setup.cfg:106-114]()

### Optional Test Dependencies in CI

The CI environments include additional dependencies not in the minimal `[tests]` group:
- **ffmpeg**: For testing audio decoding with audioread backend
- **coverage**: For coverage data collection (in addition to pytest-cov)
- **System libraries**: libsamplerate (Linux/macOS) for the samplerate resampling backend

These ensure comprehensive testing of all optional features and backends.

Sources: [.github/environment-ci.yml:29](), [.github/workflows/ci.yml:90-98]()

---

## Code Quality Tools

### Linting and Style Configuration

While not executed in the main CI workflow, librosa includes configuration for code quality tools:

#### pycodestyle
```ini
[pycodestyle]
max-line-length=119
ignore = E203,W503
```
- Line length limit: 119 characters
- Ignores: E203 (whitespace before ':'), W503 (line break before binary operator)

#### pydocstyle
```ini
[pydocstyle]
ignore = D107,D203,D205,D212,D213,D400,D402,D413,D415,D416,D417
```
- Enforces NumPy docstring convention with specific relaxations

#### flake8
```ini
[flake8]
count = True
statistics = True
show_source = True
select = E9, F63, F7, F82
```
- Focuses on critical errors: syntax errors (E9), undefined names (F82), etc.
- Shows source code for violations with statistics

Sources: [setup.cfg:1-28]()

---

## Summary

Librosa's testing and CI infrastructure provides:

1. **Comprehensive Coverage**: Tests across Python 3.8-3.13, Ubuntu/macOS/Windows, x86-64/ARM64
2. **Dependency Validation**: Minimal environment ensures lower bound compatibility
3. **Quality Assurance**: Code coverage tracking, type checking, image comparison testing
4. **Fast Feedback**: Conda package caching, concurrent job execution, concurrency control
5. **Transparency**: Public CI status badges, detailed coverage reports via Codecov

This infrastructure ensures librosa maintains high code quality and broad compatibility across the Python ecosystem.

Sources: [.github/workflows/ci.yml:1-146](), [setup.cfg:10-170](), [README.md:13-15]()

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AUTHORS.md](AUTHORS.md)
- [docs/changelog.rst](docs/changelog.rst)
- [docs/conf.py](docs/conf.py)
- [librosa/version.py](librosa/version.py)

</details>



## Purpose and Scope

The documentation system for librosa is built on Sphinx and provides comprehensive API reference documentation, executable example galleries, and multi-version documentation hosting. This page covers the Sphinx build configuration, extension ecosystem, automatic API generation from docstrings, example gallery system, and multi-version documentation publishing workflow.

For information about package metadata and distribution, see [Package Configuration and Build System](#10.1). For continuous integration and automated testing, see [Testing and CI Pipeline](#10.2).

---

## Documentation System Architecture

The documentation system integrates multiple Sphinx extensions to provide API reference generation, executable examples, multi-version hosting, and cross-project linking.

```mermaid
graph TB
    subgraph "Source Content"
        Docstrings["Python Docstrings<br/>(numpydoc format)"]
        RST["ReStructuredText Files<br/>docs/*.rst"]
        Examples["Example Scripts<br/>docs/examples/*.py"]
        Changelog["docs/changelog.rst"]
        Static["docs/_static/*<br/>CSS, images"]
    end
    
    subgraph "Sphinx Core (v2.0+)"
        SphinxConf["docs/conf.py<br/>Configuration"]
        SphinxBuild["sphinx-build<br/>Build engine"]
        Master["docs/index.rst<br/>master_doc"]
    end
    
    subgraph "API Generation Extensions"
        Autodoc["sphinx.ext.autodoc<br/>Extract docstrings"]
        Autosummary["sphinx.ext.autosummary<br/>Generate summaries"]
        Numpydoc["numpydoc<br/>NumPy-style docstrings"]
        ViewCode["sphinx.ext.viewcode<br/>Source code links"]
    end
    
    subgraph "Interactive Features"
        Gallery["sphinx_gallery.gen_gallery<br/>Execute examples"]
        PlotDirective["matplotlib.sphinxext.plot_directive<br/>Generate plots"]
        CopyButton["sphinx_copybutton<br/>Copy code blocks"]
        MathJax["sphinx.ext.mathjax<br/>Math rendering"]
    end
    
    subgraph "Multi-Version System"
        SphinxMulti["sphinx_multiversion<br/>Version selector"]
        VersionsPy["librosa/version.py<br/>version, short_version"]
        Templates["docs/_templates/versions.html"]
    end
    
    subgraph "Cross-Linking"
        Intersphinx["sphinx.ext.intersphinx<br/>External docs"]
        IntersphinxMap["intersphinx_mapping<br/>numpy, scipy, etc."]
    end
    
    subgraph "Output Formats"
        HTML["HTML<br/>sphinx_rtd_theme"]
        LaTeX["LaTeX/PDF<br/>xelatex"]
        ManPages["Man Pages"]
    end
    
    Docstrings --> Autodoc
    RST --> SphinxBuild
    Examples --> Gallery
    SphinxConf --> SphinxBuild
    Master --> SphinxBuild
    
    Autodoc --> Autosummary
    Autodoc --> Numpydoc
    Autodoc --> ViewCode
    
    Gallery --> PlotDirective
    Numpydoc --> PlotDirective
    
    VersionsPy --> SphinxMulti
    SphinxMulti --> Templates
    
    Intersphinx --> IntersphinxMap
    
    SphinxBuild --> HTML
    SphinxBuild --> LaTeX
    SphinxBuild --> ManPages
    
    Autosummary --> SphinxBuild
    Numpydoc --> SphinxBuild
    ViewCode --> SphinxBuild
    Gallery --> SphinxBuild
    PlotDirective --> SphinxBuild
    CopyButton --> SphinxBuild
    MathJax --> SphinxBuild
    SphinxMulti --> SphinxBuild
    Intersphinx --> SphinxBuild
    
    Changelog --> SphinxBuild
    Static --> HTML
```

**Sources:** [docs/conf.py:1-419]()

---

## Sphinx Configuration System

The central configuration file `docs/conf.py` orchestrates the entire documentation build process.

### Core Configuration Parameters

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `needs_sphinx` | `"2.0"` | Minimum Sphinx version requirement |
| `source_suffix` | `".rst"` | ReStructuredText source files |
| `master_doc` | `"index"` | Root documentation tree |
| `project` | `"librosa"` | Project name |
| `version` | From `librosa.version.short_version` | Short version (X.Y) |
| `release` | From `librosa.version.version` | Full version (X.Y.Z) |
| `default_role` | `"autolink"` | Auto-link bare references |

The configuration dynamically imports version information from the source code:

[docs/conf.py:50-59]()

**Sources:** [docs/conf.py:38-60](), [docs/conf.py:206-217](), [librosa/version.py:1-10]()

### Extension Configuration

The system loads 15+ Sphinx extensions for different capabilities:

```mermaid
graph LR
    subgraph "API Documentation"
        autodoc["sphinx.ext.autodoc"]
        autosummary["sphinx.ext.autosummary"]
        viewcode["sphinx.ext.viewcode"]
        numpydoc["numpydoc"]
    end
    
    subgraph "Content Generation"
        gallery["sphinx_gallery.gen_gallery"]
        plot["matplotlib.sphinxext.plot_directive"]
        mathjax["sphinx.ext.mathjax"]
    end
    
    subgraph "User Experience"
        copybutton["sphinx_copybutton"]
        rtd_theme["sphinx_rtd_theme"]
    end
    
    subgraph "Publishing"
        multiversion["sphinx_multiversion"]
        intersphinx["sphinx.ext.intersphinx"]
        analytics["sphinxcontrib.googleanalytics"]
    end
    
    subgraph "Build Formats"
        inkscape["sphinxcontrib.inkscapeconverter"]
    end
```

**Sources:** [docs/conf.py:63-76]()

---

## API Documentation Generation

### Autodoc and Autosummary System

The `sphinx.ext.autodoc` extension extracts docstrings from Python source code and converts them to reStructuredText. The `sphinx.ext.autosummary` extension generates summary tables and stub pages:

[docs/conf.py:90]()

Key configuration parameters:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `autosummary_generate` | `True` | Auto-generate stub files |
| `autodoc_member_order` | `"bysource"` | Preserve source file order |
| `autodoc_typehints` | `"none"` | Disable automatic type hints |

**Sources:** [docs/conf.py:90](), [docs/conf.py:400-401]()

### NumPy Docstring Format

The `numpydoc` extension parses NumPy-style docstrings, which include sections for Parameters, Returns, Examples, etc. The system supports executable examples in docstrings through the plot directive:

[docs/conf.py:79-87]()

The `LIBROSA_DOC_DEBUG` environment variable can disable plot generation during development builds for faster iteration.

**Sources:** [docs/conf.py:79-87](), [docs/conf.py:104]()

### Doctest Global Setup

A common environment is configured for all docstring examples:

[docs/conf.py:96-102]()

This ensures consistent behavior across all executable examples in the documentation.

**Sources:** [docs/conf.py:96-102]()

---

## Example Gallery System

The sphinx-gallery extension executes Python scripts in `docs/examples/` and generates a visual gallery with output, including plots and animations.

### Gallery Configuration

```mermaid
graph TB
    ExampleScripts["docs/examples/*.py<br/>Example scripts"]
    
    subgraph "Gallery Processing"
        Parser["Script parser<br/>Extract code blocks"]
        Executor["Script executor<br/>Run in subprocess"]
        Capture["Output capture<br/>stdout, figures"]
        RSTGen["RST generator<br/>Format as document"]
    end
    
    subgraph "Gallery Features"
        Plots["Static plots<br/>PNG, PDF"]
        Animations["matplotlib_animations<br/>HTML5 video"]
        Download["Download links<br/>Python, Jupyter"]
        Backrefs["backreferences_dir<br/>API cross-refs"]
    end
    
    ResetMPL["reset_mpl()<br/>Reset matplotlib state"]
    
    Output["docs/auto_examples/<br/>Generated gallery"]
    
    ExampleScripts --> Parser
    Parser --> Executor
    ResetMPL --> Executor
    Executor --> Capture
    Capture --> RSTGen
    
    RSTGen --> Plots
    RSTGen --> Animations
    RSTGen --> Download
    RSTGen --> Backrefs
    
    Plots --> Output
    Animations --> Output
    Download --> Output
```

Configuration in [docs/conf.py:166-176]():

```python
sphinx_gallery_conf = {
    "examples_dirs": "examples/",
    "gallery_dirs": "auto_examples",
    "backreferences_dir": None,
    "matplotlib_animations": True,
    "reference_url": {"librosa": None},
    "reset_modules": (reset_mpl,),
    "capture_repr": ("_repr_html_",),
}
```

Key features:
- **Execution isolation**: Each example runs in a clean environment
- **Animation support**: HTML5 video for matplotlib animations
- **Download options**: Original `.py` and converted `.ipynb` formats
- **State reset**: The `reset_mpl()` function resets matplotlib configuration between examples

**Sources:** [docs/conf.py:151-176]()

### Plot Directive Configuration

The matplotlib plot directive generates plots from code blocks in docstrings:

[docs/conf.py:115-148]()

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `plot_pre_code` | Import statements + setup | Code run before each plot |
| `plot_include_source` | `True` | Show source code |
| `plot_formats` | `[("png", 100), ("pdf", 100)]` | Output formats and DPI |
| `plot_rcparams` | Font sizes, margins, etc. | Consistent plot styling |

**Sources:** [docs/conf.py:115-148]()

---

## Multi-Version Documentation System

The sphinx-multiversion extension builds documentation for multiple Git branches and tags, creating a version selector dropdown.

### Multi-Version Build Flow

```mermaid
graph TB
    GitRepo["Git Repository<br/>origin remote"]
    
    subgraph "Version Selection"
        BranchWhitelist["smv_branch_whitelist<br/>^main$"]
        TagWhitelist["smv_tag_whitelist<br/>^((0.9.2)|(0.10.2)|(0.11.\\d+))$"]
        RemoteWhitelist["smv_remote_whitelist<br/>^origin$"]
    end
    
    subgraph "Build Process"
        Checkout["Checkout each version"]
        ImportVersion["Import librosa.version"]
        BuildDocs["sphinx-build"]
        VersionsHTML["Generate versions.html"]
    end
    
    subgraph "Output Structure"
        BuildDir["build/html/<br/>Output directory"]
        MainDocs["build/html/main/<br/>Main branch docs"]
        TagDocs["build/html/0.11.0/<br/>Tag-specific docs"]
        VersionSelector["Version dropdown<br/>In sidebar"]
    end
    
    GitRepo --> BranchWhitelist
    GitRepo --> TagWhitelist
    BranchWhitelist --> Checkout
    TagWhitelist --> Checkout
    RemoteWhitelist --> Checkout
    
    Checkout --> ImportVersion
    ImportVersion --> BuildDocs
    BuildDocs --> VersionsHTML
    
    VersionsHTML --> BuildDir
    BuildDocs --> MainDocs
    BuildDocs --> TagDocs
    MainDocs --> VersionSelector
    TagDocs --> VersionSelector
```

Configuration parameters:

[docs/conf.py:403-414]()

| Parameter | Purpose |
|-----------|---------|
| `smv_branch_whitelist` | Regex for branches to build (main) |
| `smv_tag_whitelist` | Regex for tags to build (releases) |
| `smv_released_pattern` | Pattern to identify release builds |
| `smv_remote_whitelist` | Git remote to use (origin) |
| `smv_prefer_remote_refs` | Use remote refs over local |

The version selector appears in the sidebar via a custom template:

[docs/conf.py:199-203]()

**Build command:**
```bash
sphinx-multiversion docs/ build/html/
```

With optional latest version override:
```bash
sphinx-multiversion -D smv_latest_version=$(./scripts/get_latest_release.sh) docs build/html
```

**Sources:** [docs/conf.py:15-17](), [docs/conf.py:199-203](), [docs/conf.py:403-414]()

---

## Cross-Project Linking with Intersphinx

The intersphinx extension enables linking to external documentation for dependencies. When a type hint or parameter references `numpy.ndarray`, Sphinx automatically creates a link to NumPy's documentation.

### Intersphinx Mapping Configuration

[docs/conf.py:180-195]()

Configured external projects:

| Project | Documentation URL |
|---------|-------------------|
| `python` | https://docs.python.org/3 |
| `numpy` | https://numpy.org/doc/stable/ |
| `scipy` | https://docs.scipy.org/doc/scipy/ |
| `matplotlib` | https://matplotlib.org/stable/ |
| `sklearn` | https://scikit-learn.org/stable/ |
| `resampy` | https://resampy.readthedocs.io/en/stable/ |
| `soundfile` | https://python-soundfile.readthedocs.io/en/latest |
| `samplerate` | https://python-samplerate.readthedocs.io/en/latest/ |
| `pyrubberband` | https://pyrubberband.readthedocs.io/en/stable/ |
| `pooch` | https://www.fatiando.org/pooch/latest/ |
| `soxr` | https://python-soxr.readthedocs.io/en/latest/ |
| `mir_eval` | https://mir-eval.readthedocs.io/latest/ |
| `joblib` | https://joblib.readthedocs.io/en/stable/ |
| `IPython` | https://ipython.readthedocs.io/en/stable/ |

This enables automatic linking when docstrings reference types or functions from these libraries.

**Sources:** [docs/conf.py:180-195]()

---

## Output Formats and Themes

The documentation system produces multiple output formats from the same source content.

### HTML Output with Read the Docs Theme

```mermaid
graph LR
    subgraph "HTML Configuration"
        Theme["html_theme='sphinx_rtd_theme'"]
        Logo["html_logo=img/librosa_logo_text.svg"]
        Static["html_static_path=['_static']"]
        CSS["html_css_files=['css/custom.css']"]
    end
    
    subgraph "Theme Options"
        LogoOnly["logo_only: True"]
        NavBG["style_nav_header_background: white"]
    end
    
    subgraph "Additional Features"
        Analytics["googleanalytics_id<br/>UA-171031946-1"]
        Indices["html_domain_indices: True<br/>html_use_index: True"]
    end
    
    Theme --> LogoOnly
    Theme --> NavBG
    Logo --> Theme
    Static --> CSS
    
    Analytics -.-> Theme
    Indices -.-> Theme
```

Configuration:

[docs/conf.py:255-307]()

**Sources:** [docs/conf.py:255-307]()

### LaTeX/PDF Output

LaTeX configuration for PDF generation:

[docs/conf.py:311-343]()

Key settings:
- **Paper size**: letterpaper
- **Font size**: 10pt
- **LaTeX engine**: xelatex
- **Fonts**: Helvetica (sans), Courier (mono), Palatino (serif/math)
- **Logo**: `img/librosa_logo_text.png`

**Build command:**
```bash
make latexpdf
```

**Sources:** [docs/conf.py:311-343]()

### Man Pages and Texinfo

Unix man page generation:

[docs/conf.py:366-368]()

Texinfo format for GNU Info:

[docs/conf.py:379-389]()

**Sources:** [docs/conf.py:362-398]()

---

## Interactive Features

### Copy Button for Code Examples

The sphinx-copybutton extension adds a copy button to all code blocks. It intelligently excludes Python prompts:

[docs/conf.py:110]()

Configuration excludes line numbers and Python prompts (`>>>`) from copying.

**Sources:** [docs/conf.py:108-110]()

### Link Checking

The documentation build includes link validation with special handling for problematic URLs:

[docs/conf.py:417-418]()

Allows unauthorized access (for rate-limited sites) and ignores specific unreliable URLs.

**Sources:** [docs/conf.py:417-418]()

---

## Documentation Build Process

### Standard Build Workflow

```mermaid
graph TB
    Start["Start build"]
    
    subgraph "Environment Setup"
        CheckSphinx["Check Sphinx >= 2.0"]
        ImportVersion["Import librosa.version"]
        LoadConfig["Load docs/conf.py"]
        LoadExtensions["Load extensions"]
    end
    
    subgraph "Content Processing"
        ParseRST["Parse .rst files"]
        ExtractDocstrings["Extract docstrings<br/>(autodoc)"]
        GenerateSummaries["Generate API summaries<br/>(autosummary)"]
        RunExamples["Execute example scripts<br/>(sphinx-gallery)"]
        GeneratePlots["Generate plots<br/>(plot_directive)"]
    end
    
    subgraph "Cross-Linking"
        ResolveInternal["Resolve internal refs"]
        FetchIntersphinx["Fetch intersphinx inventories"]
        ResolveExternal["Resolve external refs"]
    end
    
    subgraph "Output Generation"
        BuildHTML["Generate HTML"]
        ApplyTheme["Apply sphinx_rtd_theme"]
        CopyStatic["Copy static files"]
        BuildPDF["Generate LaTeX/PDF"]
    end
    
    End["build/ directory"]
    
    Start --> CheckSphinx
    CheckSphinx --> ImportVersion
    ImportVersion --> LoadConfig
    LoadConfig --> LoadExtensions
    
    LoadExtensions --> ParseRST
    LoadExtensions --> ExtractDocstrings
    ExtractDocstrings --> GenerateSummaries
    ParseRST --> RunExamples
    RunExamples --> GeneratePlots
    
    GeneratePlots --> ResolveInternal
    GenerateSummaries --> ResolveInternal
    ResolveInternal --> FetchIntersphinx
    FetchIntersphinx --> ResolveExternal
    
    ResolveExternal --> BuildHTML
    BuildHTML --> ApplyTheme
    ApplyTheme --> CopyStatic
    
    ResolveExternal --> BuildPDF
    
    CopyStatic --> End
    BuildPDF --> End
```

### Build Commands

| Command | Purpose |
|---------|---------|
| `sphinx-build docs/ build/html/` | Single-version HTML build |
| `sphinx-multiversion docs/ build/html/` | Multi-version HTML build |
| `make html` | Makefile-based HTML build |
| `make latexpdf` | Generate PDF via LaTeX |
| `make linkcheck` | Validate external links |

**Sources:** [docs/conf.py:1-419]()

### Environment Variables

| Variable | Effect |
|----------|--------|
| `LIBROSA_DOC_DEBUG` | Disables plot generation for faster builds |

[docs/conf.py:79-87]()

**Sources:** [docs/conf.py:79-87]()

---

## Changelog and Release Notes

The changelog follows a structured format documenting each release:

### Changelog Structure

```mermaid
graph TB
    Changelog["docs/changelog.rst"]
    
    subgraph "Release Entry"
        Version["Version Number<br/>e.g., v0.11.0"]
        Date["Release Date<br/>YYYY-MM-DD"]
        
        subgraph "Categories"
            NewFeatures["New Features<br/>Added functionality"]
            BugFixes["Bug Fixes<br/>Corrected issues"]
            Documentation["Documentation<br/>Doc improvements"]
            Maintenance["Maintenance<br/>Deps, CI updates"]
            Deprecations["Deprecations<br/>Planned removals"]
            APIChanges["API Changes<br/>Breaking changes"]
        end
        
        PRLinks["Pull Request Links<br/>.. _#NNNN: github.com/..."]
    end
    
    Changelog --> Version
    Version --> Date
    Date --> NewFeatures
    Date --> BugFixes
    Date --> Documentation
    Date --> Maintenance
    Date --> Deprecations
    Date --> APIChanges
    
    NewFeatures --> PRLinks
    BugFixes --> PRLinks
    Documentation --> PRLinks
    Maintenance --> PRLinks
    Deprecations --> PRLinks
    APIChanges --> PRLinks
```

Each entry includes:
- **Version header**: e.g., `v0.11.0`
- **Date**: Release date in YYYY-MM-DD format
- **Categorized changes**: Grouped by type (features, bugs, docs, etc.)
- **PR references**: Links to GitHub pull requests using reStructuredText link syntax
- **Contributors**: Author credits with `*Name*` formatting

Example structure from [docs/changelog.rst:5-56]():

```
v0.11.0
-------
2025-03-11

Maintenance
    - `#1831`_ Description. *Author*

Bug fixes
    - `#1916`_ Description. *Author*

.. _#1831: https://github.com/librosa/librosa/pull/1831
```

**Sources:** [docs/changelog.rst:1-56]()

---

## Templates and Static Files

### Custom Templates

The documentation uses custom HTML templates for the version selector sidebar:

[docs/conf.py:199-203]()

Templates directory: `docs/_templates/`

### Static Assets

Custom CSS and images are served from the static directory:

[docs/conf.py:301-304]()

Static files include:
- `_static/css/custom.css` - Custom styling
- `img/librosa_logo_text.svg` - HTML logo
- `img/librosa_logo_text.png` - LaTeX logo

**Sources:** [docs/conf.py:199-203](), [docs/conf.py:294](), [docs/conf.py:301-304](), [docs/conf.py:343]()

---

## Version Information Integration

The documentation system imports version information directly from the source code to ensure consistency:

```mermaid
graph LR
    VersionPy["librosa/version.py<br/>short_version, version"]
    ConfPy["docs/conf.py<br/>Import via SourceFileLoader"]
    SphinxVars["Sphinx variables<br/>version, release"]
    HTMLOutput["HTML meta tags<br/>Version selector"]
    PDFOutput["PDF title page<br/>Version string"]
    
    VersionPy -->|SourceFileLoader| ConfPy
    ConfPy --> SphinxVars
    SphinxVars --> HTMLOutput
    SphinxVars --> PDFOutput
```

The import mechanism:

[docs/conf.py:50-59]()

This ensures the documentation version always matches the installed package version.

**Sources:** [docs/conf.py:50-59](), [librosa/version.py:8-9]()

---

## Summary

The librosa documentation system is a sophisticated multi-layered pipeline that:

1. **Extracts API documentation** from NumPy-style docstrings using autodoc and numpydoc
2. **Executes example code** in isolated environments via sphinx-gallery
3. **Generates plots** inline in documentation using matplotlib's plot directive
4. **Provides multi-version hosting** through sphinx-multiversion for browsing historical releases
5. **Cross-links to dependencies** using intersphinx mappings to 14+ external projects
6. **Produces multiple formats** including HTML with Read the Docs theme, PDF via LaTeX, and Unix man pages
7. **Enhances user experience** with copy buttons, version selectors, and Google Analytics
8. **Maintains release history** in a structured changelog with PR cross-references

The system is configured entirely through `docs/conf.py` and integrates seamlessly with the package's version management, CI pipeline, and PyPI/conda-forge distribution channels.

**Sources:** [docs/conf.py:1-419](), [docs/changelog.rst:1-419](), [librosa/version.py:1-73]()