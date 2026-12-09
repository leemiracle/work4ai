<!-- source: DeepWiki mcp.deepwiki.com · repo nnsvs/nnsvs · page 3 Data Pipeline · fetched 2026-12-09 -->

# Data Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nnsvs/bin/conf/gen_static_features/__init__.py](nnsvs/bin/conf/gen_static_features/__init__.py)
- [nnsvs/bin/conf/gen_static_features/config.yaml](nnsvs/bin/conf/gen_static_features/config.yaml)
- [nnsvs/bin/conf/prepare_features/acoustic/static_deltadelta.yaml](nnsvs/bin/conf/prepare_features/acoustic/static_deltadelta.yaml)
- [nnsvs/bin/conf/prepare_features/acoustic/static_only.yaml](nnsvs/bin/conf/prepare_features/acoustic/static_only.yaml)
- [nnsvs/bin/conf/prepare_features/duration/defaults.yaml](nnsvs/bin/conf/prepare_features/duration/defaults.yaml)
- [nnsvs/bin/conf/prepare_features/timelag/defaults.yaml](nnsvs/bin/conf/prepare_features/timelag/defaults.yaml)
- [nnsvs/bin/conf/prepare_static_features/__init__.py](nnsvs/bin/conf/prepare_static_features/__init__.py)
- [nnsvs/bin/conf/prepare_static_features/acoustic/melf0_48k.yaml](nnsvs/bin/conf/prepare_static_features/acoustic/melf0_48k.yaml)
- [nnsvs/bin/conf/prepare_static_features/acoustic/static_deltadelta.yaml](nnsvs/bin/conf/prepare_static_features/acoustic/static_deltadelta.yaml)
- [nnsvs/bin/conf/prepare_static_features/acoustic/static_only.yaml](nnsvs/bin/conf/prepare_static_features/acoustic/static_only.yaml)
- [nnsvs/bin/conf/prepare_static_features/config.yaml](nnsvs/bin/conf/prepare_static_features/config.yaml)
- [nnsvs/bin/gen_static_features.py](nnsvs/bin/gen_static_features.py)
- [nnsvs/bin/prepare_features.py](nnsvs/bin/prepare_features.py)
- [nnsvs/bin/prepare_static_features.py](nnsvs/bin/prepare_static_features.py)
- [nnsvs/bin/prepare_voc_features.py](nnsvs/bin/prepare_voc_features.py)
- [nnsvs/data/data_source.py](nnsvs/data/data_source.py)
- [nnsvs/util.py](nnsvs/util.py)

</details>



The data pipeline converts raw audio files and musical scores (HTS labels) into normalized feature representations suitable for training neural network models. This includes extracting acoustic and linguistic features, applying normalization, and organizing features into multi-stream representations.

For information about training models with these features, see [Training](#4). For information about synthesizing audio from features, see [Synthesis and Generation](#5).

## Overview

The data pipeline consists of four main stages:

1. **Feature Extraction**: Converting audio waveforms and HTS labels into numerical features
2. **Normalization**: Scaling features to improve training stability
3. **Multi-stream Organization**: Structuring features into separate streams (e.g., MGC, F0, BAP)
4. **Static Feature Extraction**: Converting dynamic features to static-only representations for vocoders

```mermaid
graph TB
    RawAudio["Raw Audio Files<br/>.wav"]
    HTSLabels["HTS Labels<br/>.lab"]
    
    ExtractLing["MusicalLinguisticSource<br/>collect_features()"]
    ExtractAcoustic["WORLDAcousticSource or<br/>MelF0AcousticSource<br/>collect_features()"]
    
    PrepScript["prepare_features.py<br/>_prepare_*_feature()"]
    
    LingFeats["Linguistic Features<br/>in_timelag/, in_duration/<br/>in_acoustic/"]
    AcoustFeats["Acoustic Features<br/>out_acoustic/<br/>-feats.npy, -wave.npy"]
    
    FitScalers["fit_scaler.py<br/>StandardScaler/MinMaxScaler"]
    Scalers["Scaler Files<br/>.joblib"]
    
    Normalized["Normalized Features<br/>Used in training"]
    
    StaticExtract["prepare_static_features.py<br/>get_static_features()"]
    VocFeats["Vocoder Features<br/>Static-only"]
    
    HTSLabels --> ExtractLing
    RawAudio --> ExtractAcoustic
    HTSLabels --> ExtractAcoustic
    
    ExtractLing --> PrepScript
    ExtractAcoustic --> PrepScript
    
    PrepScript --> LingFeats
    PrepScript --> AcoustFeats
    
    AcoustFeats --> FitScalers
    FitScalers --> Scalers
    
    Scalers --> Normalized
    AcoustFeats --> StaticExtract
    StaticExtract --> VocFeats
```

**Sources**: [nnsvs/data/data_source.py](), [nnsvs/bin/prepare_features.py](), [nnsvs/bin/prepare_static_features.py]()

## FileDataSource Architecture

All feature extraction classes inherit from `nnmnkwii.datasets.FileDataSource`, which provides a consistent interface for loading data from files. The base class defines two abstract methods: `collect_files()` and `collect_features()`.

```mermaid
graph TB
    FileDataSource["FileDataSource<br/>(nnmnkwii base class)"]
    
    MusicalLing["MusicalLinguisticSource<br/>HTS labels → linguistic features"]
    TimeLag["TimeLagFeatureSource<br/>Score/align labels → time-lag"]
    Duration["DurationFeatureSource<br/>Labels → phoneme durations"]
    WorldAcoustic["WORLDAcousticSource<br/>Audio + labels → WORLD features"]
    MelF0Acoustic["MelF0AcousticSource<br/>Audio + labels → mel-spectrogram"]
    
    FileDataSource --> MusicalLing
    FileDataSource --> TimeLag
    FileDataSource --> Duration
    FileDataSource --> WorldAcoustic
    FileDataSource --> MelF0Acoustic
```

**Sources**: [nnsvs/data/data_source.py:8](), [nnsvs/data/data_source.py:67-110](), [nnsvs/data/data_source.py:112-132](), [nnsvs/data/data_source.py:134-146](), [nnsvs/data/data_source.py:148-548](), [nnsvs/data/data_source.py:550-820]()

### MusicalLinguisticSource

Extracts linguistic features from HTS full-context labels using question files. These features represent phonetic, linguistic, and musical context.

| Parameter | Description | Default |
|-----------|-------------|---------|
| `question_path` | Path to HED question file for feature extraction | Required |
| `add_frame_features` | Whether to add frame-level features | `False` |
| `subphone_features` | Subphone feature type (e.g., `"coarse_coding"`) | `None` |
| `log_f0_conditioning` | Convert pitch indices to log F0 | `True` |
| `frame_period` | Frame shift in milliseconds | `5` |

The class uses `nnmnkwii.frontend.merlin.linguistic_features()` to convert HTS labels into numerical vectors. If `log_f0_conditioning=True`, MIDI note numbers are converted to Hz and then log Hz for better conditioning.

**Sources**: [nnsvs/data/data_source.py:67-110]()

### WORLDAcousticSource

Extracts WORLD vocoder features (MGC, F0, VUV, BAP) from audio files. This is the traditional parametric representation for singing voice synthesis.

```mermaid
graph LR
    Audio["Audio .wav"]
    Labels["HTS Labels"]
    
    F0Extract["F0 Extraction<br/>harvest/dio/parselmouth"]
    SpectralAnalysis["WORLD Analysis<br/>cheaptrick() + d4c()"]
    
    MGC["MGC<br/>sp2mc() or code_spectral_envelope()"]
    F0Process["F0 Processing<br/>log, interpolate, smooth"]
    BAP["BAP<br/>code_aperiodicity()"]
    
    VibratoOpt["Optional Vibrato<br/>extract_vibrato_parameters()"]
    DynamicOpt["Optional Delta Features<br/>apply_delta_windows()"]
    
    Features["Output Features<br/>[mgc, lf0, vuv, bap, ...]"]
    
    Audio --> F0Extract
    Audio --> SpectralAnalysis
    Labels --> F0Extract
    
    F0Extract --> F0Process
    SpectralAnalysis --> MGC
    SpectralAnalysis --> BAP
    
    MGC --> DynamicOpt
    F0Process --> VibratoOpt
    F0Process --> DynamicOpt
    BAP --> DynamicOpt
    VibratoOpt --> DynamicOpt
    
    DynamicOpt --> Features
```

Key features of `WORLDAcousticSource`:

- **F0 Extraction**: Supports `harvest`, `dio`, or `parselmouth` extractors ([data_source.py:264-300]())
- **Adaptive F0 Range**: Automatically calculates min/max F0 from musical score with safety margins ([data_source.py:236-243]())
- **V/UV Correction**: Can correct voiced/unvoiced flags based on musical score ([data_source.py:310-318]())
- **Trajectory Smoothing**: Optional low-pass filtering of parameter trajectories ([data_source.py:447-456]())
- **Vibrato Modeling**: Three modes - `none`, `diff`, or `sine` ([data_source.py:370-412]())
- **Relative F0**: Can output F0 relative to musical score ([data_source.py:467-490]())
- **Dynamic Features**: Can compute delta and delta-delta coefficients ([data_source.py:492-499]())

**Output streams** (depending on configuration):
- `[mgc, lf0, vuv, bap]` - basic 4-stream (most common)
- `[mgc, lf0, vuv, bap, vib]` - with diff-based vibrato
- `[mgc, lf0, vuv, bap, vib, vib_flags]` - with sine-based vibrato

The method also returns raw waveforms aligned to the feature frames and post-filter features (using log-spectrogram instead of MGC).

**Sources**: [nnsvs/data/data_source.py:148-548]()

### MelF0AcousticSource

Extracts mel-spectrogram features instead of WORLD-based parametric features. This is used for neural vocoder-based systems.

Key differences from `WORLDAcousticSource`:

- Uses `logmelfilterbank()` from ParallelWaveGAN for mel-spectrogram extraction ([data_source.py:768-779]())
- No MGC or BAP extraction
- Simpler output: `[mel, lf0, vuv]` (3 streams)
- Same F0 extraction and processing pipeline as WORLD variant

**Configuration parameters**:
- `fft_size`: FFT size for STFT (default: `1024` for 48kHz)
- `hop_size`: Hop size in samples (default: `240` for 5ms at 48kHz)
- `win_length`: Window length in samples (default: `960`)
- `num_mels`: Number of mel-frequency bins (default: `80`)
- `fmin`/`fmax`: Mel-filter frequency range

**Sources**: [nnsvs/data/data_source.py:550-820]()

## Feature Preparation Script

The `prepare_features.py` script orchestrates feature extraction for all three model types (timelag, duration, acoustic) using Hydra configuration.

```mermaid
graph TB
    Config["Hydra Config<br/>conf/prepare_features/config.yaml"]
    
    subgraph "Timelag Features"
        TLIn["MusicalLinguisticSource<br/>phone_score labels"]
        TLOut["TimeLagFeatureSource<br/>score vs align difference"]
        TLSave["Save to in_timelag/<br/>out_timelag/"]
    end
    
    subgraph "Duration Features"
        DurIn["MusicalLinguisticSource<br/>phone_align labels"]
        DurOut["DurationFeatureSource<br/>durations from labels"]
        DurSave["Save to in_duration/<br/>out_duration/"]
    end
    
    subgraph "Acoustic Features"
        AcIn["MusicalLinguisticSource<br/>frame-level features"]
        AcOut["WORLDAcousticSource or<br/>MelF0AcousticSource"]
        AcSave["Save to in_acoustic/<br/>out_acoustic/<br/>out_postfilter/"]
    end
    
    Pool["ProcessPoolExecutor<br/>Parallel processing"]
    
    Config --> TLIn
    Config --> DurIn
    Config --> AcIn
    
    TLIn --> TLOut
    DurIn --> DurOut
    AcIn --> AcOut
    
    TLOut --> Pool
    DurOut --> Pool
    AcOut --> Pool
    
    Pool --> TLSave
    Pool --> DurSave
    Pool --> AcSave
```

The script processes each utterance in parallel using `ProcessPoolExecutor` ([prepare_features.py:241-293]()). For each model type, it:

1. Instantiates the appropriate `FileDataSource` subclasses
2. Wraps them in `FileSourceDataset` from nnmnkwii
3. Calls feature extraction for each utterance ID
4. Saves features as `.npy` files with naming convention `{utt_id}-feats.npy`

**Acoustic feature outputs**:
- `{utt_id}-feats.npy` - Acoustic features (MGC/mel + F0 + BAP + optional vibrato)
- `{utt_id}-wave.npy` - Aligned waveform for vocoder training
- `{utt_id}-feats.npy` in `out_postfilter/` - Post-filter target features (log-spectrogram)

**Sources**: [nnsvs/bin/prepare_features.py]()

## Normalization and Scaling

Feature normalization is critical for training stability. NNSVS uses two scaler types with different purposes:

| Scaler Type | Used For | Transform | Storage Format |
|-------------|----------|-----------|----------------|
| `MinMaxScaler` | Input features (linguistic) | `x' = scale * x + min` | `.joblib` for training |
| `StandardScaler` | Output features (acoustic) | `x' = (x - mean) / scale` | `.joblib` for training |
| - | - | - | `.npy` arrays for deployment |

```mermaid
graph TB
    TrainFeats["Training Features<br/>.npy files"]
    
    FitScaler["fit_scaler.py<br/>Compute statistics"]
    
    InputScaler["MinMaxScaler<br/>in_*_scaler.joblib"]
    OutputScaler["StandardScaler<br/>out_*_scaler.joblib"]
    
    Training["Model Training<br/>Apply transform()"]
    
    Convert["Pack Model<br/>Convert to .npy"]
    
    DeployScaler["Deployment Scalers<br/>*_scaler_mean.npy<br/>*_scaler_scale.npy<br/>*_scaler_var.npy"]
    
    TrainFeats --> FitScaler
    FitScaler --> InputScaler
    FitScaler --> OutputScaler
    
    InputScaler --> Training
    OutputScaler --> Training
    
    InputScaler --> Convert
    OutputScaler --> Convert
    
    Convert --> DeployScaler
```

### StandardScaler

The `StandardScaler` class ([util.py:272-293]()) implements z-score normalization:

```
transform: x' = (x - mean) / scale
inverse_transform: x = x' * scale + mean
```

Where `scale` is typically the standard deviation. The scaler stores three arrays:
- `mean_`: Per-feature means
- `var_`: Per-feature variances
- `scale_`: Per-feature scales (often `sqrt(var)`)

**Sources**: [nnsvs/util.py:272-293]()

### MinMaxScaler

The `MinMaxScaler` class ([util.py:295-319]()) implements min-max normalization:

```
transform: x' = scale * x + min
inverse_transform: x = (x' - min) / scale
```

This maps features to a specified range (default `[0, 1]`). The scaler stores:
- `min_`: Minimum value in the target range
- `scale_`: Scaling factor
- `data_min_`/`data_max_`: Original data range (optional)

**Sources**: [nnsvs/util.py:295-319]()

### Scaler Conversion for Deployment

During model packaging, joblib scalers are converted to numpy arrays for efficiency. The `extract_static_scaler()` function ([util.py:321-354]()) extracts static-only scaler parameters when features include dynamic coefficients.

For deployment, three `.npy` files are saved per scaler:
- `*_scaler_mean.npy`
- `*_scaler_scale.npy`
- `*_scaler_var.npy`

**Sources**: [nnsvs/util.py:321-354]()

## Multi-stream Features

Acoustic features are organized into multiple streams representing different aspects of the voice:

**WORLD-based streams**:
1. **MGC** (Mel-Generalized Cepstrum): Spectral envelope, typically 60 dimensions
2. **lF0** (Log F0): Fundamental frequency (continuous)
3. **VUV** (Voiced/Unvoiced): Binary voicing flag
4. **BAP** (Band Aperiodicity): Aperiodicity measure
5. **Vibrato** (optional): Vibrato parameters or differential F0
6. **Vibrato flags** (optional): Binary vibrato presence indicators

**Mel-spectrogram streams**:
1. **Mel**: Mel-spectrogram (typically 80 dimensions)
2. **lF0**: Log F0
3. **VUV**: Voiced/unvoiced

### Dynamic Features

When `num_windows=3`, delta (Δ) and delta-delta (ΔΔ) features are computed for selected streams using `apply_delta_windows()` ([data_source.py:492-499]()). This triples the dimensionality of those streams.

The `dynamic_features_flags` configuration controls which streams get dynamic features:
```yaml
# [mgc, lf0, vuv, bap]
dynamic_features_flags: [True, True, False, True]
```

Typical configurations:
- VUV is never given dynamic features (it's binary)
- Vibrato flags are never given dynamic features
- MGC, lF0, and BAP commonly use dynamic features for better trajectory modeling

**Sources**: [nnsvs/data/data_source.py:492-499](), [nnsvs/bin/conf/prepare_features/acoustic/static_deltadelta.yaml:44]()

### MLPG (Maximum Likelihood Parameter Generation)

When features include dynamic coefficients, Maximum Likelihood Parameter Generation (MLPG) is used during synthesis to convert static+dynamic predictions back to smooth static trajectories.

```mermaid
graph LR
    Predicted["Predicted Features<br/>[static, Δ, ΔΔ]"]
    
    Variance["Variance Information<br/>from scaler.var_"]
    
    Windows["Delta Windows<br/>get_windows()"]
    
    MLPG["multi_stream_mlpg()<br/>Solve for smooth static"]
    
    Static["Static Features<br/>Smooth trajectories"]
    
    Predicted --> MLPG
    Variance --> MLPG
    Windows --> MLPG
    
    MLPG --> Static
```

The `multi_stream_mlpg()` function ([nnsvs/multistream.py]()) applies MLPG per-stream:
1. Splits features into individual streams
2. For each stream with dynamic features:
   - Applies MLPG using predicted means, variances, and delta windows
   - Solves for the maximum likelihood static trajectory
3. For streams without dynamic features, passes through unchanged
4. Concatenates results

**Sources**: [nnsvs/multistream.py](), [nnsvs/bin/gen_static_features.py:50-56](), [nnsvs/bin/gen_static_features.py:97-103]()

### Static Feature Extraction

The `prepare_static_features.py` script ([nnsvs/bin/prepare_static_features.py]()) extracts static-only features from static+dynamic features. This is necessary for:

1. **Vocoder training**: Neural vocoders typically require static features only
2. **Post-processing**: Some post-filters expect static features
3. **Analysis**: Static features are easier to visualize and analyze

The script uses `get_static_features()` to extract static coefficients from each stream, then optionally converts MGC to log-spectrogram using `pyworld.decode_spectral_envelope()` ([prepare_static_features.py:42-50]()).

**Vocoder feature preparation** (`prepare_voc_features.py`) further processes static features:
- Extracts first 4 streams: `[mgc, lf0, vuv, bap]` or first 3: `[mel, lf0, vuv]`
- Creates symlinks to waveform files for ParallelWaveGAN training
- Saves as `{utt_id}-feats.npy` in vocoder input directory

**Sources**: [nnsvs/bin/prepare_static_features.py](), [nnsvs/bin/prepare_voc_features.py](), [nnsvs/multistream.py]()

## Configuration Examples

### WORLD Features with Dynamic Coefficients

```yaml
feature_type: world
num_windows: 3
dynamic_features_flags: [True, True, False, True]
mgc_order: 59
sample_rate: 48000
frame_period: 5
f0_extractor: harvest
vibrato_mode: none
relative_f0: false
```

This produces features with shape: `[(60*3) + (1*3) + 1 + (bap_dim*3)]` per frame.

**Sources**: [nnsvs/bin/conf/prepare_features/acoustic/static_deltadelta.yaml]()

### Mel-spectrogram Features (Static Only)

```yaml
feature_type: melf0
num_windows: 1
dynamic_features_flags: [False, False, False, False]
num_mels: 80
fft_size: 1024
hop_size: 240
win_length: 960
sample_rate: 48000
```

This produces features with shape: `80 + 1 + 1 = 82` per frame.

**Sources**: [nnsvs/bin/conf/prepare_static_features/acoustic/melf0_48k.yaml]()

### WORLD Features with Vibrato Modeling

```yaml
feature_type: world
vibrato_mode: diff  # or "sine"
num_windows: 3
dynamic_features_flags: [True, True, False, True, True, False]
```

With `vibrato_mode: diff`, one additional stream is added for differential F0. With `vibrato_mode: sine`, two streams are added (vibrato parameters + vibrato flags).

**Sources**: [nnsvs/bin/conf/prepare_features/acoustic/static_deltadelta.yaml:51-63]()

---

