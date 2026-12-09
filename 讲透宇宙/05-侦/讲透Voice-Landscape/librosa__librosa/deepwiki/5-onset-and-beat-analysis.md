<!-- source: DeepWiki mcp.deepwiki.com · repo librosa/librosa · page 5 Onset and Beat Analysis · fetched 2026-12-09 -->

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

