<!-- source: DeepWiki mcp.deepwiki.com · repo nnsvs/nnsvs · page 5 Synthesis and Generation · fetched 2026-12-09 -->

# Synthesis and Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [neutrino_compat/README.md](neutrino_compat/README.md)
- [neutrino_compat/server.py](neutrino_compat/server.py)
- [nnsvs/base.py](nnsvs/base.py)
- [nnsvs/bin/generate.py](nnsvs/bin/generate.py)
- [nnsvs/bin/synthesis.py](nnsvs/bin/synthesis.py)
- [nnsvs/bin/train.py](nnsvs/bin/train.py)
- [nnsvs/gen.py](nnsvs/gen.py)
- [nnsvs/mdn.py](nnsvs/mdn.py)
- [nnsvs/model.py](nnsvs/model.py)
- [nnsvs/multistream.py](nnsvs/multistream.py)
- [nnsvs/pretrained/__init__.py](nnsvs/pretrained/__init__.py)
- [nnsvs/svs.py](nnsvs/svs.py)
- [nnsvs/train_util.py](nnsvs/train_util.py)
- [tests/test_mdn.py](tests/test_mdn.py)
- [tests/test_svs.py](tests/test_svs.py)

</details>



## Overview

This page documents the synthesis and generation infrastructure in NNSVS, which transforms HTS-style labels into synthesized audio waveforms. The synthesis pipeline combines multiple trained models (timelag, duration, acoustic, post-filter, vocoder) to generate singing voice.

**Scope of this page:**
- Core generation functions in [`nnsvs/gen.py`]()
- High-level SVS interfaces (`SPSVS` and `NEUTRINO` classes)
- Pretrained model system
- FastAPI server for NEUTRINO compatibility

**Related pages:**
- For training these models, see [Training](#4)
- For model architectures, see [Model Types Overview](#2.2)
- For feature extraction during training, see [Feature Extraction](#3.1)

---

## Generation Pipeline Architecture

The synthesis pipeline consists of sequential prediction steps, each using a specialized model. The diagram below shows the data flow from input labels to final waveform.

```mermaid
graph LR
    subgraph "Input"
        Labels["HTS Labels<br/>(HTSLabelFile)"]
    end
    
    subgraph "gen.py Functions"
        PredTimelag["predict_timelag()<br/>Note onset adjustment"]
        PredDur["predict_duration()<br/>Phoneme lengths"]
        PostDur["postprocess_duration()<br/>Normalize durations"]
        PredAc["predict_acoustic()<br/>Spectral features"]
        PostAc["postprocess_acoustic()<br/>MLPG + filtering"]
        PredWav["predict_waveform()<br/>Vocoding"]
        PostWav["postprocess_waveform()<br/>Normalization"]
    end
    
    subgraph "Intermediate Outputs"
        Lag["timelag<br/>(ndarray)"]
        Dur["durations<br/>(ndarray)"]
        DurLabels["duration_modified_labels<br/>(HTSLabelFile)"]
        AcFeats["acoustic_features<br/>(ndarray)"]
        MultiFeats["multistream_features<br/>(mgc, lf0, vuv, bap)"]
        Wav["waveform<br/>(ndarray)"]
    end
    
    Labels --> PredTimelag
    PredTimelag --> Lag
    Labels --> PredDur
    PredDur --> Dur
    Lag --> PostDur
    Dur --> PostDur
    Labels --> PostDur
    PostDur --> DurLabels
    
    DurLabels --> PredAc
    PredAc --> AcFeats
    AcFeats --> PostAc
    DurLabels --> PostAc
    PostAc --> MultiFeats
    
    MultiFeats --> PredWav
    PredWav --> Wav
    Wav --> PostWav
    PostWav --> Output["Final Waveform"]
    
    style PredTimelag fill:#e1f5ff
    style PredDur fill:#e1f5ff
    style PredAc fill:#e1f5ff
    style PredWav fill:#e1f5ff
```

**Sources:** [nnsvs/gen.py:52-617](), [nnsvs/svs.py:619-740]()

---

## Core Generation Functions

The [`nnsvs/gen.py`]() module provides low-level functions for each prediction step. These functions are used by higher-level interfaces like `SPSVS` and `NEUTRINO`.

### Timelag Prediction

**Function:** `predict_timelag(device, labels, timelag_model, timelag_config, ...)`

Predicts note onset timing adjustments at the note level. The function:
1. Extracts note-level linguistic features using `fe.linguistic_features()`
2. Applies log-F0 conditioning if enabled
3. Normalizes inputs with `timelag_in_scaler`
4. Runs inference (deterministic or probabilistic with MDN)
5. Applies MLPG if the model has dynamic features
6. Clips predictions to allowed ranges
7. Converts frame-based predictions to HTS time units (100ns)

| Parameter | Type | Description |
|-----------|------|-------------|
| `device` | `torch.device` | CPU or CUDA device |
| `labels` | `HTSLabelFile` | Input HTS labels |
| `timelag_model` | `nn.Module` | Trained timelag model |
| `timelag_in_scaler` | Scaler | Input feature normalizer |
| `timelag_out_scaler` | Scaler | Output feature normalizer |
| `allowed_range` | list | Allowed timelag range in frames (default: `[-20, 20]`) |
| `log_f0_conditioning` | bool | Use log-F0 instead of MIDI note |

**Returns:** `ndarray` of shape `(num_notes,)` containing timelag predictions in HTS time units.

**Sources:** [nnsvs/gen.py:52-207]()

---

### Duration Prediction

**Function:** `predict_duration(device, labels, duration_model, duration_config, ...)`

Predicts phoneme-level durations. Similar workflow to timelag prediction:
1. Extracts phoneme-level linguistic features
2. Normalizes and conditions on log-F0
3. Runs model inference
4. Denormalizes and applies MLPG if needed
5. Ensures positive durations (sets values ≤ 0 to 1)
6. Rounds to integer frame counts

For MDN-based models, returns a tuple of `(mean, variance)` for variance scaling in post-processing.

**Returns:** 
- For deterministic models: `ndarray` of shape `(num_phonemes,)` with duration in frames
- For MDN models: tuple of `(mu, sigma_sq)` with shapes `(num_phonemes, 1)`

**Sources:** [nnsvs/gen.py:209-322]()

---

### Duration Post-processing

**Function:** `postprocess_duration(labels, pred_durations, lag, frame_period=5)`

Normalizes predicted phoneme durations based on timelag predictions, following the method in [Hono et al. 2021](https://arxiv.org/abs/2108.02776). The function:

1. Groups phonemes by musical notes
2. For each note, computes adjusted note duration using equation:
   ```
   L_hat = L - (lag[i-1] - lag[i]) / frame_shift
   ```
3. Normalizes phoneme durations within each note:
   - **For MDN models:** Uses variance scaling (equation 16-17 from paper)
   - **For deterministic models:** Uses uniform scaling (equation 12)
4. Constructs new `HTSLabelFile` with adjusted timings

**Variance Scaling (MDN):**
```
rho = (L_hat - sum(mu)) / sum(sigma_sq)
d_norm = mu + rho * sigma_sq
```

**Uniform Scaling (Deterministic):**
```
d_norm = L_hat * d_hat / sum(d_hat)
```

**Sources:** [nnsvs/gen.py:324-417]()

---

### Acoustic Feature Prediction

**Function:** `predict_acoustic(device, labels, acoustic_model, acoustic_config, ...)`

Predicts frame-level acoustic features (spectral parameters) from duration-modified labels.

```mermaid
graph TB
    subgraph "predict_acoustic Workflow"
        Input["Duration-modified<br/>Labels"]
        Extract["fe.linguistic_features()<br/>with frame-level features"]
        LogF0["Apply log-F0<br/>conditioning + shift"]
        Normalize["acoustic_in_scaler.<br/>transform()"]
        Clip["Clip non-pitch<br/>features (optional)"]
        Model["acoustic_model.<br/>inference()"]
        Denorm["acoustic_out_scaler.<br/>inverse_transform()"]
        MLPG["multi_stream_mlpg()<br/>(if dynamic features)"]
        Output["Acoustic Features<br/>(T, D_out)"]
    end
    
    Input --> Extract
    Extract --> LogF0
    LogF0 --> Normalize
    Normalize --> Clip
    Clip --> Model
    Model --> Denorm
    Denorm --> MLPG
    MLPG --> Output
```

**Key parameters:**
- `subphone_features`: Type of subphone feature extraction (`"coarse_coding"`, `"frame_only"`, or `"none"`)
- `f0_shift_in_cent`: F0 shift in cents (applied before inference for pitch adjustment)
- `force_clip_input_features`: Clip normalized features to `[0, 1]` for robustness

**Model Prediction Types:**

| `PredictionType` | Inference Output | Post-processing |
|------------------|------------------|-----------------|
| `DETERMINISTIC` | Features | Optional MLPG |
| `PROBABILISTIC` (MDN) | `(mu, sigma)` | MLPG with variance |
| `MULTISTREAM_HYBRID` | `(mu, sigma)` | Per-stream MLPG |
| `DIFFUSION` | Iterative denoising | N/A |

**Sources:** [nnsvs/gen.py:509-650]()

---

### Acoustic Post-processing

**Function:** `postprocess_acoustic(device, duration_modified_labels, acoustic_features, ...)`

Converts predicted acoustic features into multi-stream format and applies optional post-filtering. This function:

1. **Splits features by stream** (e.g., MGC, F0, VUV, BAP)
2. **Applies MLPG** to streams with dynamic features
3. **Processes F0:**
   - Converts continuous F0 to log-F0
   - Handles relative F0 models (adds note-level F0 back)
   - Applies vibrato modeling if enabled
   - Applies F0 shift and trajectory smoothing
4. **Applies post-filtering:**
   - `"gv"`: Global variance scaling (recommended)
   - `"merlin"`: Merlin-style post-filter
   - `"nnsvs"`: Neural post-filter (if trained)
5. **Handles V/UV:**
   - Applies threshold to determine voiced/unvoiced
   - Optionally fixes V/UV for stable notes
   - Fills silence to rest segments

**Post-filter comparison:**

| Type | Method | Use Case |
|------|--------|----------|
| `"gv"` | Variance scaling to match training data statistics | General purpose (recommended) |
| `"merlin"` | Modulation spectrum enhancement | Legacy compatibility |
| `"nnsvs"` | Learned neural post-filter | When trained (experimental) |
| `"none"` | No post-filtering | Debugging only |

**Returns:** Tuple of multi-stream features. Format depends on `feature_type`:
- **WORLD features:** `(mgc, lf0, vuv, bap)`
- **Mel-spectrogram features:** `(mel, lf0, vuv)`

**Sources:** [nnsvs/gen.py:652-914]()

---

### Waveform Prediction

**Function:** `predict_waveform(device, multistream_features, vocoder, vocoder_config, ...)`

Generates waveform from multi-stream acoustic features using a vocoder.

**Vocoder types:**

```mermaid
graph LR
    MultiFeats["Multi-stream<br/>Features"]
    
    subgraph "Vocoder Selection"
        World["WORLD Vocoder<br/>(pyworld)"]
        PWG["ParallelWaveGAN<br/>(neural)"]
        USFGAN["uSFGAN<br/>(neural)"]
    end
    
    subgraph "Feature Preparation"
        WorldPrep["gen_world_params()<br/>MGC→SP, BAP→AP"]
        NeuralPrep["Normalize + convert<br/>to tensor"]
    end
    
    MultiFeats -->|vocoder_type='world'| WorldPrep
    MultiFeats -->|vocoder_type='pwg'| NeuralPrep
    MultiFeats -->|vocoder_type='usfgan'| NeuralPrep
    
    WorldPrep --> World
    NeuralPrep --> PWG
    NeuralPrep --> USFGAN
    
    World --> Wav["Waveform"]
    PWG --> Wav
    USFGAN --> Wav
```

**Vocoder selection logic:**
1. If `vocoder_type="auto"`:
   - For `feature_type="melf0"`: Requires neural vocoder (PWG/uSFGAN)
   - For `feature_type="world"`: Uses neural if available, else WORLD
2. Otherwise, uses specified vocoder type

**WORLD vocoding:**
- Converts MGC → spectral envelope using `pysptk.mgc2sp()`
- Converts BAP → aperiodicity using `pyworld.decode_aperiodicity()`
- Synthesizes with `pyworld.synthesize()`
- Optional codec simulation with `use_world_codec=True`

**Neural vocoding:**
- Normalizes features with `vocoder_in_scaler`
- For uSFGAN: Uses source-filter model with F0 conditioning
- For PWG: Direct mel-to-waveform generation
- Runs inference in chunks for memory efficiency

**Sources:** [nnsvs/gen.py:916-1112]()

---

### Waveform Post-processing

**Function:** `postprocess_waveform(wav, sample_rate, dtype=np.int16, peak_norm=False, loudness_norm=False, target_loudness=-20)`

Applies final normalization to the waveform:

- **Peak normalization:** Scales to use full dynamic range of `dtype`
- **Loudness normalization:** Uses `pyloudnorm` to normalize to target LUFS
- **Type conversion:** Converts float waveform to specified `dtype` (typically `np.int16`)

**Sources:** [nnsvs/gen.py:1115-1165]()

---

## SPSVS Interface

The `SPSVS` class ([nnsvs/svs.py:61-740]()) provides a high-level interface for singing voice synthesis. It loads all necessary models and scalers, then provides methods for step-by-step or one-shot synthesis.

### Initialization and Model Loading

```mermaid
graph TB
    subgraph "Model Directory Structure"
        ModelDir["model_dir/"]
        Config["config.yaml"]
        QST["qst.hed"]
        
        TLModel["timelag_model.pth<br/>timelag_model.yaml"]
        DurModel["duration_model.pth<br/>duration_model.yaml"]
        AcModel["acoustic_model.pth<br/>acoustic_model.yaml"]
        
        TLScalers["in_timelag_scaler_min.npy<br/>in_timelag_scaler_scale.npy<br/>out_timelag_scaler_*.npy"]
        DurScalers["in_duration_scaler_*.npy<br/>out_duration_scaler_*.npy"]
        AcScalers["in_acoustic_scaler_*.npy<br/>out_acoustic_scaler_*.npy"]
        
        PFModel["postfilter_model.pth (optional)<br/>postfilter_model.yaml"]
        VocModel["vocoder_model.pth (optional)<br/>vocoder_model.yaml"]
    end
    
    subgraph "SPSVS Attributes"
        TLAttr["timelag_model<br/>timelag_config<br/>timelag_in_scaler<br/>timelag_out_scaler"]
        DurAttr["duration_model<br/>duration_config<br/>duration_in_scaler<br/>duration_out_scaler"]
        AcAttr["acoustic_model<br/>acoustic_config<br/>acoustic_in_scaler<br/>acoustic_out_scaler"]
        PFAttr["postfilter_model<br/>postfilter_config"]
        VocAttr["vocoder<br/>vocoder_config"]
    end
    
    ModelDir --> Config
    ModelDir --> QST
    ModelDir --> TLModel
    ModelDir --> DurModel
    ModelDir --> AcModel
    ModelDir --> TLScalers
    ModelDir --> DurScalers
    ModelDir --> AcScalers
    ModelDir --> PFModel
    ModelDir --> VocModel
    
    TLModel --> TLAttr
    TLScalers --> TLAttr
    DurModel --> DurAttr
    DurScalers --> DurAttr
    AcModel --> AcAttr
    AcScalers --> AcAttr
    PFModel --> PFAttr
    VocModel --> VocAttr
```

**Scaler format:** Scalers are stored as `.npy` arrays for fast loading during inference:
- `MinMaxScaler`: `min.npy`, `scale.npy` (computed as `data_min.npy`, `data_max.npy`)
- `StandardScaler`: `mean.npy`, `var.npy`, `scale.npy`

**Sources:** [nnsvs/svs.py:112-242]()

---

### High-level SVS Method

**Method:** `SPSVS.svs(labels, vocoder_type="world", post_filter_type="gv", ...)`

One-shot synthesis from HTS labels to waveform. The method orchestrates all prediction steps:

```python
# Simplified workflow
duration_modified_labels = self.predict_timing(labels)
acoustic_features = self.predict_acoustic(duration_modified_labels, f0_shift_in_cent=0)
multistream_features = self.postprocess_acoustic(
    duration_modified_labels, 
    acoustic_features,
    post_filter_type=post_filter_type
)
wav = self.predict_waveform(multistream_features, vocoder_type=vocoder_type)
wav = self.postprocess_waveform(wav, peak_norm=peak_norm, loudness_norm=loudness_norm)
return wav, self.sample_rate
```

**Key parameters:**

| Parameter | Default | Description |
|-----------|---------|-------------|
| `vocoder_type` | `"world"` | Vocoder type: `"world"`, `"pwg"`, `"usfgan"`, or `"auto"` |
| `post_filter_type` | `"gv"` | Post-filter type: `"gv"`, `"merlin"`, `"nnsvs"`, or `"none"` |
| `trajectory_smoothing` | `True` | Apply trajectory smoothing to acoustic features |
| `trajectory_smoothing_cutoff` | `50` | Cutoff frequency (Hz) for spectral features |
| `trajectory_smoothing_cutoff_f0` | `20` | Cutoff frequency (Hz) for F0 |
| `vuv_threshold` | `0.5` | Threshold for voiced/unvoiced decision |
| `force_fix_vuv` | `False` | Force fix V/UV for stable notes |
| `fill_silence_to_rest` | `False` | Fill silence acoustic features to rest segments |
| `peak_norm` | `False` | Apply peak normalization to waveform |
| `loudness_norm` | `False` | Apply loudness normalization |
| `target_loudness` | `-20` | Target loudness in dB (if `loudness_norm=True`) |
| `segmented_synthesis` | `False` | Use phrase-based segmented synthesis (experimental) |

**Sources:** [nnsvs/svs.py:619-740]()

---

### Individual Prediction Methods

For fine-grained control, `SPSVS` exposes individual methods:

| Method | Returns | Description |
|--------|---------|-------------|
| `predict_timelag(labels)` | `ndarray` | Timelag predictions |
| `predict_duration(labels)` | `ndarray` | Duration predictions |
| `postprocess_duration(labels, pred_durations, lag)` | `HTSLabelFile` | Duration-modified labels |
| `predict_timing(labels)` | `HTSLabelFile` | Combined timelag+duration (calls above 3) |
| `predict_acoustic(duration_modified_labels, f0_shift_in_cent=0)` | `ndarray` | Acoustic features |
| `postprocess_acoustic(duration_modified_labels, acoustic_features, ...)` | `tuple` | Multi-stream features |
| `predict_waveform(multistream_features, vocoder_type="world")` | `ndarray` | Waveform |
| `postprocess_waveform(wav, ...)` | `ndarray` | Normalized waveform |

These methods are thin wrappers around the core functions in `gen.py`, managing model state and scalers.

**Example usage:**
```python
from nnsvs.svs import SPSVS

engine = SPSVS("path/to/model")

# Step-by-step synthesis
timing_labels = engine.predict_timing(labels)
acoustic_features = engine.predict_acoustic(timing_labels)
multistream_features = engine.postprocess_acoustic(timing_labels, acoustic_features)
wav = engine.predict_waveform(multistream_features)
wav = engine.postprocess_waveform(wav)

# Or one-shot
wav, sr = engine.svs(labels)
```

**Sources:** [nnsvs/svs.py:318-617]()

---

## NEUTRINO Compatibility Interface

The `NEUTRINO` class extends `SPSVS` to provide compatibility with the NEUTRINO ecosystem, supporting MusicXML conversion and phrase-based synthesis.

### NEUTRINO vs SPSVS

```mermaid
graph TB
    subgraph "SPSVS (Base)"
        SPSVSInput["HTS Labels<br/>(pre-converted)"]
        SPSVSSynth["Full-song<br/>synthesis"]
        SPSVSOutput["Waveform"]
    end
    
    subgraph "NEUTRINO (Extended)"
        NEUInput["MusicXML/UST"]
        NEUConv["musicxml2label()<br/>MusicXML→Labels"]
        NEULabels["Full Labels +<br/>Mono Labels"]
        NEUPhrase["Phrase-based<br/>synthesis"]
        NEUTiming["predict_timing()<br/>→ Timing Labels"]
        NEUAcoustic["predict_acoustic()<br/>(per phrase)"]
        NEUVocoder["predict_waveform()<br/>(F0, MGC, BAP)"]
        NEUOutput["Waveform<br/>(phrase or full)"]
    end
    
    NEUInput --> NEUConv
    NEUConv --> NEULabels
    NEULabels --> NEUTiming
    NEUTiming --> NEUPhrase
    NEUPhrase --> NEUAcoustic
    NEUAcoustic --> NEUVocoder
    NEUVocoder --> NEUOutput
    
    NEULabels -.->|"inherits from"| SPSVSInput
```

**Key differences:**

| Feature | SPSVS | NEUTRINO |
|---------|-------|----------|
| Input format | HTS labels only | MusicXML/UST + HTS labels |
| Synthesis mode | Full song | Full song or phrase-based |
| Label conversion | External | Built-in (`musicxml2label()`) |
| Timing labels | Internal only | Exposed as mono labels |
| Acoustic output | Multi-stream tuple | Separate F0, MGC, BAP arrays |
| Target use case | Python API | NEUTRINO.exe compatibility |

**Sources:** [nnsvs/svs.py:743-1169]()

---

### MusicXML to Label Conversion

**Static method:** `NEUTRINO.musicxml2label(musicxml_file, timelag_model=None, ...)`

Converts MusicXML scores to HTS labels using `pysinsy`:

```python
full_labels, mono_labels = NEUTRINO.musicxml2label("score.musicxml")
```

**Returns:**
- `full_labels`: `HTSLabelFile` with full-context labels (for prediction)
- `mono_labels`: `HTSLabelFile` with monophone labels (for phrase segmentation)

This method is used by external tools that follow NEUTRINO's workflow.

**Sources:** [nnsvs/svs.py:801-856]()

---

### Phrase-based Synthesis

NEUTRINO supports phrase-level synthesis for compatibility with tools like Tyouseisientool. Phrases are defined by rest segments (pau/sil phonemes).

**Phrase management methods:**

| Method | Returns | Description |
|--------|---------|-------------|
| `get_num_phrases(labels)` | `int` | Count number of phrases (separated by rest) |
| `get_phraselist(full_labels, timing_labels)` | `str` | Generate phrase list file content |
| `predict_acoustic(full_labels, timing_labels, phrase_num=-1)` | `(f0, mgc, bap)` | Predict acoustic for specific phrase or all |

**Phrase-based workflow:**
```python
engine = NEUTRINO("model_dir")

# Convert and get timing
full_labels, mono_labels = engine.musicxml2label("score.xml")
timing_labels = engine.predict_timing(full_labels)

# Get phrase info
num_phrases = engine.get_num_phrases(mono_labels)
phraselist = engine.get_phraselist(full_labels, timing_labels)

# Synthesize phrase by phrase
for phrase_num in range(1, num_phrases + 1):
    f0, mgc, bap = engine.predict_acoustic(full_labels, timing_labels, phrase_num)
    wav = engine.predict_waveform(f0, mgc, bap)
```

**Phrase list format:**
Each line contains: `phrase_start_sec phrase_end_sec phoneme_start phoneme_end`

**Sources:** [nnsvs/svs.py:858-998]()

---

### NEUTRINO Waveform Prediction

**Method:** `NEUTRINO.predict_waveform(f0, mgc, bap, vocoder_type="world", ...)`

Unlike `SPSVS`, NEUTRINO's `predict_waveform` accepts separate acoustic parameter arrays to match NEUTRINO.exe's interface:

```python
# NEUTRINO style (separate arrays)
f0 = np.load("phrase.f0")   # Shape: (T, 1)
mgc = np.load("phrase.mgc") # Shape: (T, 60)
bap = np.load("phrase.bap") # Shape: (T, 5)
wav = engine.predict_waveform(f0, mgc, bap)

# vs SPSVS style (tuple)
multistream = (mgc, lf0, vuv, bap)
wav = engine.predict_waveform(multistream)
```

**Sources:** [nnsvs/svs.py:1000-1089]()

---

## Pretrained Model System

The pretrained model system ([nnsvs/pretrained/__init__.py]()) enables easy distribution and usage of trained models through a registry and caching mechanism.

### Model Registry

The `model_registry` dictionary maps model identifiers to download URLs and target classes:

```python
model_registry = {
    "r9y9/yoko_latest": {
        "url": "https://www.dropbox.com/s/k8mya65yt52m0ps/yoko_latest.tar.gz?dl=1",
        "_target_": "nnsvs.svs:SPSVS",
    },
    # ... more models
}
```

**Registry fields:**
- `url`: Direct download link to `.tar.gz` archive
- `_target_`: Class path for dynamic instantiation (using `hydra.utils.instantiate` pattern)

**Sources:** [nnsvs/pretrained/__init__.py:14-24]()

---

### Model Retrieval and Caching

**Function:** `retrieve_pretrained_model(name) -> str`

Downloads and caches pretrained models to `~/.cache/nnsvs/` (or `$NNSVS_CACHE_DIR`):

```mermaid
graph TB
    Call["retrieve_pretrained_model('r9y9/yoko_latest')"]
    Check["Check cache:<br/>~/.cache/nnsvs/r9y9/yoko_latest/"]
    Exists{Exists and<br/>has .pth files?}
    Return["Return path"]
    Download["Download<br/>from URL"]
    Extract["Extract<br/>.tar.gz"]
    
    Call --> Check
    Check --> Exists
    Exists -->|Yes| Return
    Exists -->|No| Download
    Download --> Extract
    Extract --> Return
```

**Caching behavior:**
- Downloads only if cache directory doesn't exist or is incomplete (missing `.pth` files)
- Uses `tqdm` progress bar for download tracking
- Automatically extracts `.tar.gz` to cache directory
- Removes archive after extraction

**Sources:** [nnsvs/pretrained/__init__.py:81-133]()

---

### Dynamic Engine Creation

**Function:** `create_svs_engine(name, *args, **kwargs) -> BaseSVS`

Creates an SVS engine instance using the registry's `_target_` specification:

```python
from nnsvs.pretrained import create_svs_engine

# Automatically downloads, caches, and instantiates
engine = create_svs_engine("r9y9/yoko_latest", device="cuda", verbose=100)

# Equivalent to:
# model_dir = retrieve_pretrained_model("r9y9/yoko_latest")
# engine = SPSVS(model_dir, device="cuda", verbose=100)
```

This uses dynamic import to instantiate the class specified in `_target_`, allowing different model types (SPSVS, NEUTRINO, or custom classes) to be registered.

**Sources:** [nnsvs/pretrained/__init__.py:27-54]()

---

## FastAPI Server for NEUTRINO Compatibility

The FastAPI server ([neutrino_compat/server.py]()) provides REST API endpoints that wrap NEUTRINO functionality, enabling integration with external tools like Tyouseisientool.

### Server Architecture

```mermaid
graph TB
    subgraph "Client (Tyouseisientool)"
        Client["HTTP Client"]
    end
    
    subgraph "FastAPI Server"
        Routes["FastAPI Routes"]
        ModelCache["_models dict<br/>(model_id → NEUTRINO)"]
    end
    
    subgraph "Endpoints"
        Upload["/score/musicxml/upload<br/>/score/ust/upload<br/>/score/full/upload"]
        RunTiming["/run/timing"]
        RunPhrases["/run/phrases"]
        RunAcoustic["/run/acoustic"]
        RunVocoder["/run/vocoder"]
        Models["/models/list<br/>/models/create"]
    end
    
    subgraph "File System"
        ScoreDir["./score/<br/>  musicxml/<br/>  label/full/<br/>  label/timing/<br/>  ust/"]
        OutputDir["./output/model_id/<br/>  name.f0<br/>  name.mgc<br/>  name.bap<br/>  name.bin"]
        ModelDir["./model/model_id/<br/>  (packed model files)"]
    end
    
    Client --> Routes
    Routes --> Upload
    Routes --> RunTiming
    Routes --> RunPhrases
    Routes --> RunAcoustic
    Routes --> RunVocoder
    Routes --> Models
    
    Upload --> ScoreDir
    RunTiming --> ScoreDir
    RunTiming --> ModelCache
    RunAcoustic --> ModelCache
    RunAcoustic --> OutputDir
    RunVocoder --> OutputDir
    Models --> ModelDir
```

**Sources:** [neutrino_compat/server.py:1-315]()

---

### API Endpoints

#### Score Upload Endpoints

| Endpoint | Method | Parameters | Description |
|----------|--------|------------|-------------|
| `/score/musicxml/upload` | POST | `musicxml: UploadFile` | Upload MusicXML, auto-convert to full/mono labels |
| `/score/ust/upload` | POST | `ust: UploadFile`<br/>`model_id: str` | Upload UST, convert using kana2phonemes.table |
| `/score/full/upload` | POST | `full_lab: UploadFile` | Upload pre-converted full-context labels |
| `/score/timing/upload` | POST | `timing_lab: UploadFile` | Upload timing labels |

**MusicXML upload workflow:**
```python
# Server side (simplified)
@app.post("/score/musicxml/upload")
async def upload_musicxml(musicxml: UploadFile):
    # Save uploaded file
    musicxml_path = MUSICXML_DIR / musicxml.filename
    # Convert using NEUTRINO.musicxml2label()
    full_labels, mono_labels = NEUTRINO.musicxml2label(str(musicxml_path))
    # Save labels
    full_lab_path.write_text(str(full_labels))
    mono_lab_path.write_text(str(mono_labels))
```

**Sources:** [neutrino_compat/server.py:120-172]()

---

#### Synthesis Endpoints

| Endpoint | Method | Parameters | Returns |
|----------|--------|------------|---------|
| `/run/timing` | GET | `name: str`<br/>`model_id: str` | Timing labels (JSON) |
| `/run/phrases` | GET | `name: str`<br/>`model_id: str` | Phrase list + num_phrases (JSON) |
| `/run/acoustic` | GET | `name: str`<br/>`model_id: str`<br/>`phrase_num: int = -1` | Binary feature file (`.bin`) stream |
| `/run/vocoder` | GET | `name: str`<br/>`model_id: str`<br/>`vocoder_type: str = "world"`<br/>`phrase_num: int = -1`<br/>`loudness_norm: bool`<br/>`dtype: str` | Raw waveform (`.raw`) stream |

**Acoustic prediction endpoint workflow:**
```python
@app.get("/run/acoustic")
async def run_acoustic(name: str, model_id: str, phrase_num: int = -1):
    # Load model (cached)
    model = _instantiate_model(model_id)
    
    # Load labels
    full_labels = hts.load(FULL_LAB_DIR / f"{name}.lab")
    timing_labels = hts.load(TIMING_LAB_DIR / f"{name}.lab")
    
    # Predict acoustic features
    f0, mgc, bap = model.predict_acoustic(full_labels, timing_labels, phrase_num)
    
    # Save individual files
    f0.tofile(model_output_dir / f"{name}.f0")
    mgc.tofile(model_output_dir / f"{name}.mgc")
    bap.tofile(model_output_dir / f"{name}.bap")
    
    # Pack and stream binary file
    feats = np.concatenate([f0, mgc, bap], axis=1).astype(np.float64)
    feats.tofile(path)
    return StreamingResponse(iterfile())
```

**File format:** The `.bin` file contains concatenated double-precision features:
- Shape: `(T, 1+60+5)` = `(T, 66)` for typical WORLD features
- Type: `np.float64` (binary)

**Sources:** [neutrino_compat/server.py:174-314]()

---

#### Model Management Endpoints

| Endpoint | Method | Parameters | Description |
|----------|--------|------------|-------------|
| `/models/list` | GET | - | List available model IDs |
| `/models/{model_id}` | GET | `model_id: str` | Get model info and config |
| `/models/create` | POST | `model: UploadFile`<br/>`model_id: str` | Upload and extract model archive |

**Model creation:**
Accepts `.tar.gz` archives, extracts to `./model/model_id/` directory. The server expects packed model format (see [Model Packaging](#6.3)).

**Sources:** [neutrino_compat/server.py:78-117]()

---

### Model Instance Caching

The server maintains a global `_models` dictionary to cache instantiated NEUTRINO objects:

```python
_models = {}

def _instantiate_model(model_id):
    if model_id in _models:
        return _models[model_id]
    model = NEUTRINO(MODEL_DIR / model_id, device="cuda" if torch.cuda.is_available() else "cpu")
    _models[model_id] = model
    return model
```

This avoids reloading models for each request. Models are loaded lazily on first use.

**Sources:** [neutrino_compat/server.py:47-66]()

---

### Integration with Tyouseisientool

The server is designed for use with [Tyouseisientool](https://github.com/sigprogramming/tyouseisientool), a Windows GUI for NEUTRINO-compatible synthesizers.

**Configuration example (from README):**

NEUTRINO command:
```
python-3.8.10-embed-amd64\python.exe bin\NEUTRINO.py %FullLabel% %TimingLabel% %F0% %Mgc% %Bap% %ModelDir% -i %PhraseList% -p %PhraseNum% --use_api --url http://localhost:8002
```

NSF (vocoder) command:
```
python-3.8.10-embed-amd64\python.exe bin\NSF.py %F0% %Mgc% %Bap% %ModelDir% %Wave% --use_api --url http://localhost:8002
```

The `bin/NEUTRINO.py` and `bin/NSF.py` scripts (not shown in files) are thin clients that call the FastAPI endpoints.

**Sources:** [neutrino_compat/README.md:1-57]()

---

## Command-line Synthesis Tools

NNSVS provides two CLI entry points for synthesis:

### nnsvs-synthesis

**Entry point:** [nnsvs/bin/synthesis.py:24-206]()

Batch synthesis script using Hydra configuration. Synthesizes all utterances in a `utt_list` file:

```bash
# Usage
nnsvs-synthesis \
  --config-name=config \
  in_dir=/path/to/labels \
  out_dir=/path/to/output \
  utt_list=/path/to/utt_list.txt
```

**Configuration structure:**
```yaml
timelag:
  model_yaml: path/to/timelag_model.yaml
  checkpoint: path/to/timelag_model.pth
  in_scaler_path: path/to/in_scaler.joblib
  out_scaler_path: path/to/out_scaler.joblib

duration: # similar structure
acoustic: # similar structure
vocoder:
  checkpoint: path/to/vocoder.pth  # optional

synthesis:
  sample_rate: 48000
  frame_period: 5
  feature_type: world
  vocoder_type: world
  post_filter_type: gv
  # ... other synthesis options
```

The script loads models separately (not using packed format) and processes each utterance sequentially.

**Sources:** [nnsvs/bin/synthesis.py:24-206]()

---

### nnsvs-generate

**Entry point:** [nnsvs/bin/generate.py:24-108]()

Lower-level script for applying a single model to features. Used for generating intermediate features (e.g., acoustic features from linguistic features) without full synthesis:

```bash
# Generate acoustic features from linguistic features
nnsvs-generate \
  in_dir=/path/to/linguistic_features \
  out_dir=/path/to/acoustic_features \
  model.model_yaml=acoustic_model.yaml \
  model.checkpoint=acoustic_model.pth \
  out_scaler_path=out_acoustic_scaler.joblib
```

This is typically used in recipe scripts for debugging or feature analysis, not for end-user synthesis.

**Sources:** [nnsvs/bin/generate.py:24-108]()

---

## Usage Examples

### Basic Synthesis with SPSVS

```python
import pysinsy
from nnmnkwii.io import hts
from nnsvs.svs import SPSVS

# Load model
engine = SPSVS("path/to/model_dir")

# Convert MusicXML to labels (using pysinsy)
contexts = pysinsy.extract_fullcontext("score.musicxml")
labels = hts.HTSLabelFile.create_from_contexts(contexts)

# Synthesize with default settings
wav, sr = engine.svs(labels)

# Or with custom settings
wav, sr = engine.svs(
    labels,
    vocoder_type="usfgan",
    post_filter_type="gv",
    trajectory_smoothing=True,
    loudness_norm=True,
    target_loudness=-18
)

# Save
import scipy.io.wavfile as wavfile
wavfile.write("output.wav", sr, wav)
```

---

### Using Pretrained Models

```python
from nnsvs.pretrained import create_svs_engine, get_available_model_ids

# List available models
print(get_available_model_ids())
# ['r9y9/yoko_latest', ...]

# Download and instantiate in one call
engine = create_svs_engine("r9y9/yoko_latest", device="cuda")

# Use as normal
wav, sr = engine.svs(labels)
```

---

### Phrase-based Synthesis with NEUTRINO

```python
from nnsvs.svs import NEUTRINO

engine = NEUTRINO("path/to/model_dir")

# Convert MusicXML
full_labels, mono_labels = engine.musicxml2label("score.musicxml")

# Get timing
timing_labels = engine.predict_timing(full_labels)

# Synthesize phrase by phrase
num_phrases = engine.get_num_phrases(mono_labels)
phrase_wavs = []

for phrase_num in range(1, num_phrases + 1):
    f0, mgc, bap = engine.predict_acoustic(
        full_labels, 
        timing_labels, 
        phrase_num=phrase_num
    )
    wav = engine.predict_waveform(f0, mgc, bap, vocoder_type="world")
    phrase_wavs.append(wav)

# Concatenate phrases
import numpy as np
full_wav = np.concatenate(phrase_wavs)
```

---

### Step-by-Step Synthesis

```python
engine = SPSVS("model_dir")

# 1. Predict timing
lag = engine.predict_timelag(labels)
durations = engine.predict_duration(labels)
timing_labels = engine.postprocess_duration(labels, durations, lag)

# 2. Predict acoustic features
acoustic_features = engine.predict_acoustic(
    timing_labels,
    f0_shift_in_cent=100  # Transpose up 1 semitone
)

# 3. Post-process acoustic features
multistream_features = engine.postprocess_acoustic(
    timing_labels,
    acoustic_features,
    post_filter_type="gv",
    trajectory_smoothing=True,
    vuv_threshold=0.3
)

# 4. Generate waveform
wav = engine.predict_waveform(multistream_features, vocoder_type="world")
wav = engine.postprocess_waveform(wav, loudness_norm=True)
```

**Sources:** [tests/test_svs.py:11-104]()

---

