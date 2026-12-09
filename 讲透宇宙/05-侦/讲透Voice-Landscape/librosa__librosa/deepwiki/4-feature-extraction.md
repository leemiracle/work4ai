<!-- source: DeepWiki mcp.deepwiki.com · repo librosa/librosa · page 4 Feature Extraction · fetched 2026-12-09 -->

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

