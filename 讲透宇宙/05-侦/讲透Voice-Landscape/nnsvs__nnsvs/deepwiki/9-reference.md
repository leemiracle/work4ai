<!-- source: DeepWiki mcp.deepwiki.com · repo nnsvs/nnsvs · page 9 Reference · fetched 2026-12-09 -->

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/changelog.rst](docs/changelog.rst)
- [docs/how_to_choose_model.rst](docs/how_to_choose_model.rst)
- [docs/index.rst](docs/index.rst)
- [docs/modules/gen.rst](docs/modules/gen.rst)
- [docs/modules/io.rst](docs/modules/io.rst)
- [docs/modules/svs.rst](docs/modules/svs.rst)
- [docs/overview.rst](docs/overview.rst)
- [docs/recipes.rst](docs/recipes.rst)
- [docs/tips.rst](docs/tips.rst)
- [docs/train_postfilters.rst](docs/train_postfilters.rst)
- [docs/train_usfgan.rst](docs/train_usfgan.rst)
- [docs/train_vocoders.rst](docs/train_vocoders.rst)
- [docs/update_guide.rst](docs/update_guide.rst)
- [nnsvs/base.py](nnsvs/base.py)
- [nnsvs/bin/generate.py](nnsvs/bin/generate.py)
- [nnsvs/bin/synthesis.py](nnsvs/bin/synthesis.py)
- [nnsvs/bin/train.py](nnsvs/bin/train.py)
- [nnsvs/gen.py](nnsvs/gen.py)
- [nnsvs/mdn.py](nnsvs/mdn.py)
- [nnsvs/model.py](nnsvs/model.py)
- [nnsvs/multistream.py](nnsvs/multistream.py)
- [nnsvs/train_util.py](nnsvs/train_util.py)
- [nnsvs/version.py](nnsvs/version.py)
- [tests/test_mdn.py](tests/test_mdn.py)

</details>



This section provides quick reference materials for NNSVS developers and users. It covers CLI commands, configuration options, and version history. For detailed explanations of system architecture, see [Core Architecture](#2). For training workflows, see [Training](#4). For synthesis and generation, see [Synthesis and Generation](#5).

## Purpose and Scope

This reference documentation provides:
- Quick lookup tables for core classes, functions, and modules
- CLI command reference with entry points
- Configuration parameter reference
- Common enums and constants
- Version history and upgrade guides

## Core Modules and Classes

### Model Base Classes and Types

```mermaid
graph TB
    subgraph "Base Classes"
        BaseModel["BaseModel<br/>nnsvs.base.BaseModel"]
        PredictionType["PredictionType<br/>enum.Enum"]
    end
    
    subgraph "Prediction Types"
        DETERMINISTIC["DETERMINISTIC<br/>Non-MDN models"]
        PROBABILISTIC["PROBABILISTIC<br/>MDN-based models"]
        MULTISTREAM["MULTISTREAM_HYBRID<br/>Multi-stream models"]
        DIFFUSION["DIFFUSION<br/>Diffusion models"]
    end
    
    subgraph "Core Models"
        FFN["FFN<br/>Feed-forward network"]
        LSTMRNN["LSTMRNN<br/>LSTM-based RNN"]
        Conv1dResnet["Conv1dResnet<br/>Conv1d + ResNet"]
        MDN["MDN/MDNv2<br/>Mixture Density Network"]
        VariancePredictor["VariancePredictor<br/>FastSpeech-style"]
        TransformerEncoder["TransformerEncoder<br/>Self-attention based"]
    end
    
    PredictionType --> DETERMINISTIC
    PredictionType --> PROBABILISTIC
    PredictionType --> MULTISTREAM
    PredictionType --> DIFFUSION
    
    BaseModel --> FFN
    BaseModel --> LSTMRNN
    BaseModel --> Conv1dResnet
    BaseModel --> MDN
    BaseModel --> VariancePredictor
    BaseModel --> TransformerEncoder
    
    FFN -.->|uses| DETERMINISTIC
    LSTMRNN -.->|uses| DETERMINISTIC
    Conv1dResnet -.->|can use| PROBABILISTIC
    MDN -.->|uses| PROBABILISTIC
    VariancePredictor -.->|can use| PROBABILISTIC
```

**Sources:** [nnsvs/base.py:1-158](), [nnsvs/model.py:1-1673]()

### Key Model Classes Reference

| Class | Module | Typical Use | Prediction Type |
|-------|--------|-------------|-----------------|
| `FFN` | `nnsvs.model` | Simple baseline model | `DETERMINISTIC` |
| `LSTMRNN` | `nnsvs.model` | Recurrent model | `DETERMINISTIC` |
| `Conv1dResnet` | `nnsvs.model` | Timelag/Duration/Acoustic | `DETERMINISTIC` or `PROBABILISTIC` |
| `MDN` | `nnsvs.model` | Deprecated, use MDNv2 | `PROBABILISTIC` |
| `MDNv2` | `nnsvs.model` | Timelag/Duration with MDN | `PROBABILISTIC` |
| `VariancePredictor` | `nnsvs.model` | Timelag/Duration (recommended) | `DETERMINISTIC` or `PROBABILISTIC` |
| `TransformerEncoder` | `nnsvs.model` | Attention-based models | `DETERMINISTIC` |
| `NPSSMultistreamParametricModel` | `nnsvs.acoustic_models` | Multi-stream acoustic model | `MULTISTREAM_HYBRID` |
| `GaussianDiffusion` | `nnsvs.acoustic_models` | Diffusion acoustic model | `DIFFUSION` |

**Sources:** [nnsvs/model.py:16-31](), [nnsvs/base.py:6-72]()

### Generation Pipeline Functions

```mermaid
graph LR
    subgraph "Prediction Functions"
        predict_timelag["predict_timelag()<br/>nnsvs.gen"]
        predict_duration["predict_duration()<br/>nnsvs.gen"]
        predict_timing["predict_timing()<br/>nnsvs.gen"]
        predict_acoustic["predict_acoustic()<br/>nnsvs.gen"]
        predict_waveform["predict_waveform()<br/>nnsvs.gen"]
    end
    
    subgraph "Post-processing Functions"
        postprocess_duration["postprocess_duration()<br/>nnsvs.gen"]
        postprocess_acoustic["postprocess_acoustic()<br/>nnsvs.gen"]
        postprocess_waveform["postprocess_waveform()<br/>nnsvs.gen"]
    end
    
    subgraph "Inputs"
        Labels["HTS Labels"]
        Models["Trained Models"]
        Scalers["Feature Scalers"]
    end
    
    subgraph "Outputs"
        ModifiedLabels["Duration-modified Labels"]
        AcousticFeats["Acoustic Features"]
        Waveform["Synthesized Audio"]
    end
    
    Labels --> predict_timelag
    Labels --> predict_duration
    predict_timelag --> postprocess_duration
    predict_duration --> postprocess_duration
    postprocess_duration --> ModifiedLabels
    
    ModifiedLabels --> predict_acoustic
    predict_acoustic --> postprocess_acoustic
    postprocess_acoustic --> AcousticFeats
    
    AcousticFeats --> predict_waveform
    predict_waveform --> postprocess_waveform
    postprocess_waveform --> Waveform
    
    Models --> predict_timelag
    Models --> predict_duration
    Models --> predict_acoustic
    Scalers --> predict_timelag
    Scalers --> predict_duration
    Scalers --> predict_acoustic
```

**Sources:** [nnsvs/gen.py:52-641]()

### Training Infrastructure Functions

| Function | Module | Purpose |
|----------|--------|---------|
| `setup()` | `nnsvs.train_util` | Setup for standard model training |
| `setup_gan()` | `nnsvs.train_util` | Setup for GAN-based training |
| `get_data_loaders()` | `nnsvs.train_util` | Create train/dev data loaders |
| `save_checkpoint()` | `nnsvs.train_util` | Save model checkpoint |
| `batch_by_size()` | `nnsvs.train_util` | Dynamic batch size creation |
| `train_step()` | `nnsvs.bin.train` | Single training iteration |
| `mdn_loss()` | `nnsvs.mdn` | MDN negative log-likelihood loss |

**Sources:** [nnsvs/train_util.py:656-786](), [nnsvs/train_util.py:788-912](), [nnsvs/bin/train.py:46-136](), [nnsvs/mdn.py:78-154]()

## CLI Entry Points

```mermaid
graph TB
    subgraph "Training Commands"
        train["nnsvs-train<br/>Train timelag/duration models"]
        train_acoustic["nnsvs-train-acoustic<br/>Train acoustic models"]
        train_postfilter["nnsvs-train-postfilter<br/>Train GAN post-filters"]
    end
    
    subgraph "Generation Commands"
        generate["nnsvs-generate<br/>Generate features from labels"]
        synthesis["nnsvs-synthesis<br/>End-to-end synthesis"]
    end
    
    subgraph "Utility Commands"
        prepare_features["nnsvs-prepare-features<br/>Extract features from audio"]
        fit_scaler["nnsvs-fit-scaler<br/>Compute normalization stats"]
    end
    
    subgraph "Config Files"
        hydra_config["Hydra YAML configs<br/>conf/train/*"]
    end
    
    hydra_config --> train
    hydra_config --> train_acoustic
    hydra_config --> train_postfilter
    
    train --> generate
    train_acoustic --> generate
    generate --> synthesis
```

**Sources:** [nnsvs/bin/train.py:263-342](), [nnsvs/bin/synthesis.py:24-206](), [nnsvs/bin/generate.py:24-108]()

### CLI Command Reference Table

| Command | Entry Point File | Primary Function | Configuration Path |
|---------|-----------------|------------------|-------------------|
| `nnsvs-train` | `nnsvs/bin/train.py` | Train timelag/duration models | `conf/train/` |
| `nnsvs-train-acoustic` | `nnsvs/bin/train_acoustic.py` | Train acoustic models | `conf/train_acoustic/` |
| `nnsvs-train-postfilter` | `nnsvs/bin/train_postfilter.py` | Train GAN post-filters | `conf/train_postfilter/` |
| `nnsvs-generate` | `nnsvs/bin/generate.py` | Generate features from inputs | `conf/generate/` |
| `nnsvs-synthesis` | `nnsvs/bin/synthesis.py` | Full synthesis pipeline | `conf/synthesis/` |
| `nnsvs-prepare-features` | `nnsvs/bin/prepare_features.py` | Extract acoustic features | N/A |
| `nnsvs-fit-scaler` | `nnsvs/bin/fit_scaler.py` | Compute feature statistics | N/A |

**Sources:** [nnsvs/bin/train.py:1-343](), [nnsvs/bin/synthesis.py:1-207](), [nnsvs/bin/generate.py:1-109]()

## Configuration Structure

### Hydra Configuration Hierarchy

```mermaid
graph TB
    subgraph "Top-Level Config"
        config_yaml["config.yaml<br/>Main recipe config"]
    end
    
    subgraph "Model Configs"
        model_timelag["conf/train/timelag/model/<br/>timelag_mdn.yaml"]
        model_duration["conf/train/duration/model/<br/>duration_mdn.yaml"]
        model_acoustic["conf/train_acoustic/acoustic/model/<br/>acoustic_*.yaml"]
    end
    
    subgraph "Training Configs"
        train_timelag["conf/train/timelag/train/<br/>Training hyperparams"]
        train_duration["conf/train/duration/train/<br/>Training hyperparams"]
        train_acoustic["conf/train_acoustic/acoustic/train/<br/>Training hyperparams"]
    end
    
    subgraph "Data Configs"
        data_timelag["conf/train/timelag/data/<br/>Data loading config"]
        data_duration["conf/train/duration/data/<br/>Data loading config"]
        data_acoustic["conf/train_acoustic/acoustic/data/<br/>Data loading config"]
    end
    
    config_yaml --> model_timelag
    config_yaml --> model_duration
    config_yaml --> model_acoustic
    
    config_yaml --> train_timelag
    config_yaml --> train_duration
    config_yaml --> train_acoustic
    
    config_yaml --> data_timelag
    config_yaml --> data_duration
    config_yaml --> data_acoustic
```

**Sources:** [docs/recipes.rst:16-55]()

### Key Configuration Parameters

| Category | Parameter | Type | Description |
|----------|-----------|------|-------------|
| **Model** | `_target_` | str | Hydra target class (e.g., `nnsvs.model.MDNv2`) |
| **Model** | `in_dim` | int | Input feature dimension |
| **Model** | `out_dim` | int | Output feature dimension |
| **Model** | `hidden_dim` | int | Hidden layer dimension |
| **Model** | `num_layers` | int | Number of layers |
| **Training** | `nepochs` | int | Number of training epochs |
| **Training** | `batch_size` | int | Fixed batch size |
| **Training** | `batch_max_frames` | int | Dynamic batch size (max frames) |
| **Training** | `optimizer.name` | str | Optimizer class (e.g., `Adam`) |
| **Training** | `lr_scheduler.name` | str | LR scheduler (e.g., `ExponentialLR`) |
| **Training** | `use_amp` | bool | Use mixed precision training |
| **Data** | `in_dir` | str | Input feature directory |
| **Data** | `out_dir` | str | Output feature directory |
| **Data** | `in_scaler_path` | str | Input scaler joblib file |
| **Data** | `out_scaler_path` | str | Output scaler joblib file |
| **Data** | `filter_long_segments` | bool | Filter long utterances |
| **Data** | `filter_num_frames` | int | Max frames threshold |

**Sources:** [nnsvs/train_util.py:656-785](), [docs/update_guide.rst:76-145]()

## Multi-stream Feature Organization

### Stream Indices and Sizes

```mermaid
graph LR
    subgraph "Multi-stream Features"
        mgc["MGC Stream<br/>Mel-generalized cepstrum<br/>stream_sizes[0]"]
        lf0["LF0 Stream<br/>Log-F0<br/>stream_sizes[1]"]
        vuv["VUV Stream<br/>Voiced/Unvoiced<br/>stream_sizes[2]"]
        bap["BAP Stream<br/>Band aperiodicity<br/>stream_sizes[3]"]
    end
    
    subgraph "Common Configurations"
        world_static["WORLD Static<br/>[60, 1, 1, 5]"]
        world_dynamic["WORLD Dynamic<br/>[180, 3, 1, 15]"]
        mel_static["Mel Static<br/>[80, 1, 1]"]
    end
    
    mgc --> world_static
    lf0 --> world_static
    vuv --> world_static
    bap --> world_static
    
    mgc --> world_dynamic
    lf0 --> world_dynamic
    vuv --> world_dynamic
    bap --> world_dynamic
    
    mgc --> mel_static
    lf0 --> mel_static
    vuv --> mel_static
```

**Sources:** [nnsvs/multistream.py:29-68](), [nnsvs/multistream.py:70-91]()

### Multi-stream Utility Functions

| Function | Module | Purpose |
|----------|--------|---------|
| `split_streams()` | `nnsvs.multistream` | Split concatenated features into streams |
| `select_streams()` | `nnsvs.multistream` | Select specific streams from features |
| `get_static_stream_sizes()` | `nnsvs.multistream` | Get stream sizes without dynamic features |
| `get_static_features()` | `nnsvs.multistream` | Extract static features from static+dynamic |
| `multi_stream_mlpg()` | `nnsvs.multistream` | Apply MLPG to multi-stream features |
| `get_windows()` | `nnsvs.multistream` | Get delta windows for MLPG |

**Sources:** [nnsvs/multistream.py:1-225]()

## MDN (Mixture Density Network) Components

### MDN Classes and Functions

```mermaid
graph TB
    subgraph "MDN Layer"
        MDNLayer["MDNLayer<br/>nnsvs.mdn.MDNLayer"]
        log_pi["log_pi output<br/>Mixture weights"]
        log_sigma["log_sigma output<br/>Standard deviations"]
        mu["mu output<br/>Means"]
    end
    
    subgraph "Loss Functions"
        mdn_loss["mdn_loss()<br/>Negative log-likelihood"]
    end
    
    subgraph "Inference Functions"
        get_most_probable["mdn_get_most_probable_sigma_and_mu()<br/>Most likely component"]
        get_sample["mdn_get_sample()<br/>Random sample"]
    end
    
    MDNLayer --> log_pi
    MDNLayer --> log_sigma
    MDNLayer --> mu
    
    log_pi --> mdn_loss
    log_sigma --> mdn_loss
    mu --> mdn_loss
    
    log_pi --> get_most_probable
    log_sigma --> get_most_probable
    mu --> get_most_probable
    
    log_pi --> get_sample
    log_sigma --> get_sample
    mu --> get_sample
```

**Sources:** [nnsvs/mdn.py:6-243]()

### MDN Parameter Table

| Parameter | Shape | Description |
|-----------|-------|-------------|
| `log_pi` | `(B, T, G)` or `(B, T, G, D_out)` | Log mixture weights |
| `log_sigma` | `(B, T, G, D_out)` | Log standard deviations |
| `mu` | `(B, T, G, D_out)` | Means of Gaussians |

Where:
- `B` = batch size
- `T` = sequence length
- `G` = number of Gaussian components (`num_gaussians`)
- `D_out` = output dimension

**Sources:** [nnsvs/mdn.py:32-76](), [nnsvs/mdn.py:78-154]()

## Feature Scalers

### Scaler Types and Usage

| Scaler Type | Class | Use Case | Storage Format |
|-------------|-------|----------|----------------|
| `MinMaxScaler` | `nnsvs.util.MinMaxScaler` | Input features (linguistic) | `.joblib` |
| `StandardScaler` | `nnsvs.util.StandardScaler` | Output features (acoustic) | `.joblib` |
| `PyTorchStandardScaler` | `nnsvs.util.PyTorchStandardScaler` | GPU-based normalization | In-memory |

**Scaler file naming convention:**
- Training: `{in,out}_{timelag,duration,acoustic}_scaler.joblib`
- Deployment: `{in,out}_{timelag,duration,acoustic}_scaler_{mean,scale,var}.npy`

**Sources:** [nnsvs/train_util.py:758-773](), [nnsvs/train_util.py:894-911]()

## Data Loading and Batching

### Dataset and Collate Functions

| Component | File | Description |
|-----------|------|-------------|
| `Dataset` | `nnsvs.train_util.Dataset` | Numpy file dataset with caching |
| `batch_by_size()` | `nnsvs.train_util.batch_by_size` | Dynamic batch size by frame count |
| `collate_fn_default()` | `nnsvs.train_util.collate_fn_default` | Standard padding collate |
| `collate_fn_random_segments()` | `nnsvs.train_util.collate_fn_random_segments` | Random segment extraction |

**Sources:** [nnsvs/train_util.py:222-283](), [nnsvs/train_util.py:162-219](), [nnsvs/train_util.py:303-356](), [nnsvs/train_util.py:358-396]()

## Common Enums and Constants

### PredictionType Enum Values

| Value | Integer | Use Case |
|-------|---------|----------|
| `DETERMINISTIC` | 1 | Non-MDN single-stream models |
| `PROBABILISTIC` | 2 | MDN-based models |
| `MULTISTREAM_HYBRID` | 3 | Multi-stream models with mixed types |
| `DIFFUSION` | 4 | Diffusion-based models |

**Sources:** [nnsvs/base.py:6-72]()

### Frame Period and Shift

Standard frame configuration:
- **Frame period**: 5 ms (default)
- **HTS frame shift**: `int(frame_period * 1e4)` = 50000 (in 100ns units)
- **Sample rate**: 48000 Hz (recommended), 24000 Hz (alternative)

**Sources:** [nnsvs/gen.py:88-99](), [nnsvs/gen.py:242-243]()

## Checkpoint File Structure

### Model Checkpoint Contents

```python
# Standard checkpoint structure
checkpoint = {
    "state_dict": model.state_dict(),          # Model parameters
    "optimizer_state": optimizer.state_dict(),  # Optimizer state
    "lr_scheduler_state": lr_scheduler.state_dict()  # LR scheduler state
}
```

### Checkpoint File Naming

| File | Purpose |
|------|---------|
| `best_loss.pth` | Checkpoint with best validation loss |
| `latest.pth` | Most recent checkpoint |
| `epoch{N:04d}.pth` | Checkpoint at specific epoch |
| `best_loss_D.pth` | Discriminator checkpoint (GAN training) |

**Sources:** [nnsvs/train_util.py:559-605]()

## Version Information

Current version: `0.1.2-dev`

For version history, breaking changes, and upgrade guides, see [Version History](#9.3).

**Sources:** [nnsvs/version.py:1-2](), [docs/changelog.rst:1-138](), [docs/update_guide.rst:1-139]()

---

