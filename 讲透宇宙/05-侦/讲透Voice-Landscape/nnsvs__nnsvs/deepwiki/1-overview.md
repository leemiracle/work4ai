<!-- source: DeepWiki mcp.deepwiki.com · repo nnsvs/nnsvs · page 1 Overview · fetched 2026-12-09 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/Makefile](docs/Makefile)
- [docs/changelog.rst](docs/changelog.rst)
- [docs/conf.py](docs/conf.py)
- [docs/devdocs.rst](docs/devdocs.rst)
- [docs/how_to_choose_model.rst](docs/how_to_choose_model.rst)
- [docs/index.rst](docs/index.rst)
- [docs/installation.rst](docs/installation.rst)
- [docs/modules/gen.rst](docs/modules/gen.rst)
- [docs/modules/io.rst](docs/modules/io.rst)
- [docs/modules/svs.rst](docs/modules/svs.rst)
- [docs/overview.rst](docs/overview.rst)
- [docs/papers.rst](docs/papers.rst)
- [docs/recipes.rst](docs/recipes.rst)
- [docs/refs.bib](docs/refs.bib)
- [docs/tips.rst](docs/tips.rst)
- [docs/train_postfilters.rst](docs/train_postfilters.rst)
- [docs/train_usfgan.rst](docs/train_usfgan.rst)
- [docs/train_vocoders.rst](docs/train_vocoders.rst)
- [docs/update_guide.rst](docs/update_guide.rst)
- [nnsvs/version.py](nnsvs/version.py)

</details>



This page provides an introduction to NNSVS, its purpose, key features, and high-level architecture. For detailed installation instructions, see [Installation and Setup](#1.2). For academic background and research context, see [Academic Context](#1.1). For detailed information about the core architecture and model types, see [Core Architecture](#2).

## Purpose and Scope

NNSVS is a neural network-based singing voice synthesis (SVS) library designed for research and voicebank creation. It provides a complete toolkit for building parametric SVS systems using deep learning, from feature extraction through waveform generation.

**Sources:** [README.md:13](), [docs/index.rst:9]()

## What is NNSVS?

NNSVS is a PyTorch-based framework that implements a multi-stage parametric approach to singing voice synthesis. The system converts musical scores (MusicXML or UTAU UST format) into singing audio through a pipeline of neural network models.

**Key distinguishing features:**

| Feature | Description |
|---------|-------------|
| **Open-source** | Fully open-source implementation allowing custom voicebank creation |
| **Multi-language** | Successfully used for 8+ languages by the VocalSynth community |
| **Research-friendly** | Kaldi/ESPnet-style reproducible recipes with Hydra configuration |
| **Modular pipeline** | Five separately-trainable components for timing, duration, acoustics, post-filtering, and vocoding |

**Primary use cases:**
- Creating custom singing voicebanks from recorded datasets
- Research in parametric singing voice synthesis
- Baseline system development for SVS experiments
- Integration with UTAU-compatible tools (via ENUNU)

**Sources:** [docs/index.rst:16-22](), [README.md:13]()

## System Architecture

The following diagram shows the high-level organization of NNSVS and maps user-facing components to their implementing modules:

```mermaid
graph TB
    subgraph "User Interfaces"
        CLI["CLI Tools<br/><code>nnsvs-train</code><br/><code>nnsvs-generate</code><br/><code>nnsvs-synthesis</code>"]
        Recipes["Recipe Scripts<br/><code>recipes/*/run.sh</code>"]
        API["FastAPI Server<br/><code>nnsvs.bin.neutrino_api_server</code>"]
        Colab["Google Colab<br/>Jupyter Notebooks"]
    end
    
    subgraph "Core Library - nnsvs package"
        Models["Model Architectures<br/><code>nnsvs.model.*</code><br/><code>nnsvs.acoustic_models.*</code>"]
        Training["Training<br/><code>nnsvs.train_util</code><br/><code>nnsvs.bin.train</code><br/><code>nnsvs.bin.train_acoustic</code>"]
        Generation["Generation<br/><code>nnsvs.gen</code><br/><code>nnsvs.svs.SPSVS</code>"]
        DataSource["Feature Extraction<br/><code>nnsvs.data.data_source</code><br/><code>nnsvs.bin.prepare_features</code>"]
    end
    
    subgraph "Configuration"
        Hydra["Hydra Configs<br/><code>conf/train/*.yaml</code><br/><code>conf/train_acoustic/*.yaml</code>"]
    end
    
    subgraph "External Dependencies"
        PyTorch["PyTorch"]
        WORLD["pyworld<br/>WORLD Vocoder"]
        PWG["ParallelWaveGAN<br/>Neural Vocoders"]
        Sinsy["pysinsy<br/>Label Generation"]
    end
    
    CLI --> Training
    CLI --> Generation
    Recipes --> Hydra
    Recipes --> Training
    API --> Generation
    Colab --> Generation
    
    Training --> Models
    Training --> DataSource
    Generation --> Models
    DataSource --> WORLD
    
    Models --> PyTorch
    Generation --> WORLD
    Generation --> PWG
    DataSource --> Sinsy
    
    Hydra --> Training
```

**Sources:** [nnsvs/bin/](), [nnsvs/svs.py](), [docs/index.rst:55-107]()

## SVS Pipeline Components

NNSVS implements a five-stage parametric SVS pipeline. Each stage is modeled by a separately-trained neural network:

```mermaid
graph LR
    Input["Musical Score<br/>MusicXML/UST"] --> Labels["HTS Labels<br/><code>pysinsy.extract_fullcontext</code>"]
    
    Labels --> TL["1. Timelag Model<br/><code>nnsvs.gen.predict_timelag</code><br/>Adjusts note onset timing"]
    TL --> Dur["2. Duration Model<br/><code>nnsvs.gen.predict_duration</code><br/>Predicts phoneme durations"]
    Dur --> Ac["3. Acoustic Model<br/><code>nnsvs.gen.predict_acoustic</code><br/>Predicts MGC/F0/VUV/BAP"]
    Ac --> PF["4. Post-filter (Optional)<br/><code>nnsvs.gen.postprocess_acoustic</code><br/>Enhances spectral features"]
    PF --> Voc["5. Vocoder<br/><code>nnsvs.gen.predict_waveform</code><br/>WORLD/uSFGAN/SiFiGAN"]
    
    Voc --> Wave["Waveform Output"]
```

**Model implementations by component:**

| Component | Base Class | Common Implementations | Configuration Path |
|-----------|-----------|------------------------|-------------------|
| Timelag | `nnsvs.base.BaseModel` | `nnsvs.model.MDNv2`, `nnsvs.model.VariancePredictor` | `conf/train/timelag/model/*.yaml` |
| Duration | `nnsvs.base.BaseModel` | `nnsvs.model.MDNv2`, `nnsvs.model.VariancePredictor` | `conf/train/duration/model/*.yaml` |
| Acoustic | `nnsvs.base.BaseModel` | `nnsvs.acoustic_models.NPSSMultistreamParametricModel`, `nnsvs.acoustic_models.GaussianDiffusion` | `conf/train_acoustic/acoustic/model/*.yaml` |
| Post-filter | `nnsvs.base.BaseModel` | `nnsvs.postfilters.MultistreamPostFilter` | N/A (optional) |
| Vocoder | External | WORLD (`pyworld`), uSFGAN, SiFiGAN | `conf/parallel_wavegan/*.yaml` |

**Sources:** [docs/overview.rst:1-92](), [nnsvs/gen.py](), [nnsvs/base.py]()

## Model Type Hierarchy

All models inherit from `nnsvs.base.BaseModel` which defines the standard training and inference interface:

```mermaid
graph TB
    BaseModel["<code>nnsvs.base.BaseModel</code><br/>PredictionType enum<br/>forward() / inference()"]
    
    BaseModel --> Simple["Simple Models"]
    BaseModel --> Advanced["Advanced Models"]
    BaseModel --> Multistream["Multi-stream Models"]
    BaseModel --> Postfilter["Post-filters"]
    
    Simple --> FFN["<code>nnsvs.model.FFN</code>"]
    Simple --> Conv1d["<code>nnsvs.model.Conv1dResnet</code>"]
    Simple --> LSTM["<code>nnsvs.model.LSTMRNN</code>"]
    Simple --> VP["<code>nnsvs.model.VariancePredictor</code>"]
    
    Advanced --> MDN["<code>nnsvs.model.MDN</code><br/><code>nnsvs.model.MDNv2</code>"]
    Advanced --> Trans["<code>nnsvs.model.TransformerEncoder</code>"]
    Advanced --> Diff["<code>nnsvs.acoustic_models.GaussianDiffusion</code>"]
    
    Multistream --> NPSS["<code>nnsvs.acoustic_models.NPSSMultistreamParametricModel</code>"]
    Multistream --> MelF0["<code>nnsvs.acoustic_models.MultistreamSeparateF0MelModel</code>"]
    
    Postfilter --> Conv2d["<code>nnsvs.postfilters.Conv2dPostFilter</code>"]
    Postfilter --> Multi["<code>nnsvs.postfilters.MultistreamPostFilter</code>"]
```

**PredictionType enum values** (defined in `nnsvs.base.PredictionType`):
- `DETERMINISTIC`: MSE/L1 loss-based training
- `PROBABILISTIC`: MDN-based probabilistic prediction
- `DIFFUSION`: Diffusion model-based generation
- `MULTISTREAM_HYBRID`: Multi-stream with per-stream prediction types

**Sources:** [nnsvs/base.py](), [nnsvs/model.py](), [nnsvs/acoustic_models.py](), [nnsvs/postfilters.py]()

## Data Processing Pipeline

Feature extraction and normalization flow:

```mermaid
graph LR
    Audio["Audio WAV<br/>48kHz"] --> WorldExt["<code>nnsvs.data.data_source.WORLDAcousticSource</code><br/>or<br/><code>MelF0AcousticSource</code>"]
    Score["MusicXML/UST"] --> Sinsy["<code>pysinsy</code>"] --> Labels["HTS Labels"]
    Labels --> LingExt["<code>nnsvs.data.data_source.MusicalLinguisticSource</code>"]
    
    WorldExt --> Features["MGC/F0/VUV/BAP<br/>or Mel-spec"]
    LingExt --> LingFeats["Linguistic Features<br/>Categorical + Numeric"]
    
    Features --> Scaler["<code>nnsvs.bin.fit_scaler</code><br/>MinMaxScaler/StandardScaler"]
    LingFeats --> Scaler
    
    Scaler --> Joblib["<code>*.joblib</code><br/>Training scalers"]
    Joblib --> Npy["<code>*.npy</code><br/>Deployment scalers"]
    
    Joblib --> Training["Model Training<br/><code>nnsvs.bin.train</code><br/><code>nnsvs.bin.train_acoustic</code>"]
```

**Feature types:**

| Feature Set | Extractor Class | Output Dimensions | Usage |
|-------------|----------------|-------------------|-------|
| WORLD parametric | `WORLDAcousticSource` | MGC (60), F0 (1), VUV (1), BAP (5) | Traditional parametric SVS |
| Mel-spectrogram | `MelF0AcousticSource` | Mel (80), F0 (1), VUV (1) | Modern neural SVS |
| Linguistic | `MusicalLinguisticSource` | Context-dependent | All models (input) |

**Sources:** [nnsvs/data/data_source.py](), [nnsvs/bin/prepare_features.py](), [nnsvs/bin/fit_scaler.py]()

## Training Infrastructure

Training is managed by Hydra-based configuration and specialized training scripts:

**Training entry points:**

| Script | Purpose | Config Path |
|--------|---------|-------------|
| `nnsvs.bin.train` | Train timelag/duration models | `conf/train/{timelag,duration}/` |
| `nnsvs.bin.train_acoustic` | Train acoustic models | `conf/train_acoustic/acoustic/` |
| `nnsvs.bin.train_postfilter` | Train GAN-based post-filters | Custom configs |

**Core training utilities** (defined in `nnsvs.train_util`):
- `setup()` / `setup_gan()`: Initialize models, optimizers, dataloaders
- `train_step()`: Forward/backward pass with loss computation
- `eval_model()`: Generate validation samples
- `save_checkpoint()`: Checkpoint management

**Loss computation by prediction type:**

```python
# From nnsvs/train_util.py - loss calculation logic
if prediction_type == PredictionType.DETERMINISTIC:
    # MSE or L1 loss
elif prediction_type == PredictionType.PROBABILISTIC:
    # MDN negative log-likelihood
elif prediction_type == PredictionType.DIFFUSION:
    # Noise reconstruction loss
elif prediction_type == PredictionType.MULTISTREAM_HYBRID:
    # Per-stream losses + pitch regularization
```

**Sources:** [nnsvs/train_util.py](), [nnsvs/bin/train.py](), [nnsvs/bin/train_acoustic.py]()

## Deployment: Packed Models

Trained models are packaged into a standardized directory structure for deployment via `nnsvs.svs.SPSVS`:

**Packed model structure:**
```
packed_model/
├── timelag_model.{pth,yaml}
├── duration_model.{pth,yaml}
├── acoustic_model.{pth,yaml}
├── postfilter_model.{pth,yaml}    # optional
├── vocoder_model.{pth,yaml}        # optional
├── in_*_scaler_{min,scale}.npy
├── out_*_scaler_{mean,scale,var}.npy
├── qst.hed                         # HTS question file
└── config.yaml                     # system config (sample_rate, etc.)
```

**Synthesis interface:**

```python
from nnsvs.svs import SPSVS
from nnmnkwii.io import hts
import pysinsy

# Load packed model
engine = SPSVS("path/to/packed_model")

# Convert score to labels
contexts = pysinsy.extract_fullcontext("score.musicxml")
labels = hts.HTSLabelFile.create_from_contexts(contexts)

# Synthesize
wav, sr = engine.svs(labels, 
                     vocoder_type="world",  # or "usfgan", "sifigan"
                     post_filter_type=None) # or "gv", "nnsvs"
```

**Alternative interfaces:**
- `nnsvs.svs.NEUTRINO`: NEUTRINO-compatible interface for phrase-based synthesis
- `nnsvs.bin.neutrino_api_server`: FastAPI REST server for NEUTRINO compatibility

**Sources:** [nnsvs/svs.py](), [recipes/*/run.sh]() (stage 99), [docs/recipes.rst:318-390]()

## Recipe System

NNSVS provides Kaldi-style recipes for reproducible system development:

**Recipe structure:**
```
recipes/<database_name>/
├── run.sh              # Main entry point with stage-based workflow
├── config.yaml         # Recipe-specific configuration
└── conf/
    ├── train/
    │   ├── timelag/
    │   ├── duration/
    │   └── ...
    └── train_acoustic/
        └── acoustic/
```

**Standard workflow stages:**

| Stage | Script | Purpose |
|-------|--------|---------|
| 0 | Data preparation | Convert scores to HTS labels, split data |
| 1 | `prepare_features` | Extract acoustic/linguistic features |
| 2 | `train` | Train timelag model |
| 3 | `train` | Train duration model |
| 4 | `train_acoustic` | Train acoustic model |
| 5 | `generate` | Generate features for evaluation |
| 6 | `synthesis` | Synthesize waveforms |
| 99 | `pack_model.sh` | Package models for deployment |

**Example usage:**
```bash
# Run full pipeline
CUDA_VISIBLE_DEVICES=0 ./run.sh --stage 0 --stop-stage 99

# Train only acoustic model
CUDA_VISIBLE_DEVICES=0 ./run.sh --stage 4 --stop-stage 4 \
    --acoustic-model acoustic_npss
```

**Sources:** [docs/recipes.rst:1-402](), [recipes/]()

## Pretrained Models

NNSVS includes a registry system for distributing pretrained models:

```python
from nnsvs.pretrained import retrieve_pretrained_model, create_svs_engine

# Auto-download and cache pretrained model
model_dir = retrieve_pretrained_model("r9y9/yoko_latest")
# Models cached to ~/.cache/nnsvs/

# Create synthesis engine from registry
engine = create_svs_engine("r9y9/yoko_latest", device="cuda")
```

The `model_registry` maps model names to download URLs. Models are automatically downloaded on first use.

**Sources:** [nnsvs/pretrained.py]()

## Version and Citation

Current version: `0.1.2-dev`

**Citation:**
```bibtex
@article{yamamoto2022nnsvs,
  title={NNSVS: A Neural Network-Based Singing Voice Synthesis Toolkit},
  author={Yamamoto, Ryuichi and Yoneyama, Reo and Toda, Tomoki},
  journal={arXiv preprint arXiv:2210.15987},
  year={2022}
}
```

**Sources:** [README.md:19-25](), [nnsvs/version.py:1]()

## Related Resources

**Community tools:**
- **ENUNU**: User-friendly UTAU-compatible tool built on NNSVS
- **Simple-ENUNU**: Simplified ENUNU interface
- **Practical guide**: https://nnsvs.carrd.co/
- **Database creation tutorial**: Comprehensive voicebank creation guide

**Documentation:**
- Official docs: https://nnsvs.github.io/nnsvs/
- Demo samples: https://r9y9.github.io/projects/nnsvs/
- Paper: https://arxiv.org/abs/2210.15987

**Sources:** [docs/index.rst:24-33](), [README.md:1-32]()

---

