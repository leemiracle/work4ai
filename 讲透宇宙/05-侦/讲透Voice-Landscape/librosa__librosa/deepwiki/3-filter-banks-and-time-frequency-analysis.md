<!-- source: DeepWiki mcp.deepwiki.com · repo librosa/librosa · page 3 Filter Banks and Time-Frequency Analysis · fetched 2026-12-09 -->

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

