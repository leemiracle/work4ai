<!-- source: DeepWiki mcp.deepwiki.com · repo librosa/librosa · page 2 Core Audio Processing Pipeline · fetched 2026-12-09 -->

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

