<!-- source: DeepWiki mcp.deepwiki.com · repo librosa/librosa · page 7 Audio Effects and Transformations · fetched 2026-12-09 -->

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

