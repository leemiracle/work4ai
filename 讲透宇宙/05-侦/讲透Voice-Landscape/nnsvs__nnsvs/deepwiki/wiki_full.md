# Page: Overview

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

# Page: Academic Context

# Academic Context

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/Makefile](docs/Makefile)
- [docs/conf.py](docs/conf.py)
- [docs/devdocs.rst](docs/devdocs.rst)
- [docs/installation.rst](docs/installation.rst)
- [docs/papers.rst](docs/papers.rst)
- [docs/refs.bib](docs/refs.bib)

</details>



## Purpose and Scope

This page explains the research foundations and academic context of NNSVS. It covers the progression from statistical parametric singing voice synthesis (SVS) to modern neural network-based approaches, the key research problems addressed by NNSVS, and how specific academic contributions are implemented in the codebase. For practical installation and usage instructions, see [Installation and Setup](#1.2). For details on specific model architectures, see [Model Types Overview](#2.2).

---

## Research Paradigms in Singing Voice Synthesis

NNSVS implements concepts from two main research paradigms in singing voice synthesis: **parametric SVS** and **end-to-end SVS**. The toolkit primarily follows the parametric approach while incorporating modern neural network techniques and selected components from end-to-end research.

```mermaid
graph TB
    subgraph "Statistical Parametric SVS"
        HMM["HMM-based SVS<br/>Sinsy (2006-2010)"]
        DNN_Param["DNN-based Parametric<br/>Sinsy (2018-2021)<br/>Blaauw & Bonada (2017)"]
        Modern_Param["Modern Parametric<br/>NNSVS approach"]
    end
    
    subgraph "End-to-End SVS"
        E2E_Early["Early E2E<br/>XiaoiceSing (2020)<br/>HiFiSinger (2020)"]
        E2E_Recent["Recent E2E<br/>DiffSinger (2021)<br/>VISinger (2022)"]
        Components["Component Adoption<br/>in NNSVS"]
    end
    
    HMM --> DNN_Param
    DNN_Param --> Modern_Param
    E2E_Early --> E2E_Recent
    E2E_Recent --> Components
    
    Modern_Param --> NNSVS["NNSVS Toolkit<br/>Hybrid Approach"]
    Components --> NNSVS
    
    NNSVS --> Pipeline["Multi-stage Pipeline<br/>Timelag → Duration → Acoustic"]
    NNSVS --> Models["Flexible Model Zoo<br/>MDN, Transformer, Diffusion"]
```

**Parametric SVS** decomposes the synthesis problem into multiple stages: linguistic processing, duration prediction, acoustic feature prediction, and waveform generation. This approach, pioneered by HMM-based systems and modernized with DNNs, provides interpretability and modular control over each component.

**End-to-End SVS** directly generates waveforms or spectrograms from musical scores using single large models, trading interpretability for potentially higher quality and simpler training pipelines.

NNSVS adopts the parametric framework while incorporating advanced neural architectures (transformers, diffusion models) and techniques (adversarial post-filtering) from recent end-to-end research.

Sources: [docs/papers.rst:4-23](), [docs/refs.bib:1-130](), [README.md:19-26]()

---

## NNSVS Research Positioning

The NNSVS toolkit is documented in "NNSVS: A Neural Network-Based Singing Voice Synthesis Toolkit" (Yamamoto et al., 2022). It positions itself as a flexible research platform that:

| Research Goal | NNSVS Implementation |
|---------------|---------------------|
| Reproducible SVS research | Kaldi/ESPnet-style recipe system with versioned configs |
| Architecture experimentation | Modular `BaseModel` hierarchy supporting multiple prediction types |
| Parametric vs E2E comparison | Both traditional (WORLD) and neural (mel-spectrogram) acoustic features |
| Component-level investigation | Separate models for timelag, duration, acoustic, post-filter, vocoder |
| Transfer learning | Pretrained model registry with `create_svs_engine` |

The toolkit's design allows researchers to isolate and study individual components (e.g., comparing F0 prediction methods) while maintaining a complete working system for end-to-end evaluation.

Sources: [README.md:17-26]()

---

## Key Research Areas and Code Implementation

### Acoustic Feature Representations

NNSVS supports two main acoustic feature paradigms from SVS/TTS research:

```mermaid
graph LR
    subgraph "WORLD-based Parametric"
        WORLD_Papers["WORLD Vocoder<br/>Morise et al. (2016, 2017)"]
        MGC["Mel-generalized Cepstrum<br/>MGC features"]
        F0["Fundamental Frequency<br/>Continuous F0 + VUV"]
        BAP["Band Aperiodicity<br/>Noise characteristics"]
        
        WORLD_Papers --> WORLDSource["WORLDAcousticSource<br/>nnsvs/data/data_source.py"]
        MGC --> WORLDSource
        F0 --> WORLDSource
        BAP --> WORLDSource
    end
    
    subgraph "Mel-spectrogram Based"
        Mel_Papers["Mel-spectrogram<br/>Tacotron 2 (2018)<br/>FastSpeech 2 (2020)"]
        MelSpec["80-dim Mel-spectrogram"]
        F0_Mel["F0 + VUV"]
        
        Mel_Papers --> MelSource["MelF0AcousticSource<br/>nnsvs/data/data_source.py"]
        MelSpec --> MelSource
        F0_Mel --> MelSource
    end
    
    WORLDSource --> MultiStream["Multi-stream Models<br/>nnsvs/acoustic_models.py"]
    MelSource --> MultiStream
```

The `WORLDAcousticSource` class implements the traditional parametric approach using the WORLD vocoder, which extracts interpretable spectral (MGC), pitch (F0/VUV), and aperiodicity (BAP) features. This follows the statistical parametric speech synthesis framework described by Zen et al. (2009).

The `MelF0AcousticSource` class implements the mel-spectrogram approach popularized by neural TTS systems, enabling compatibility with modern neural vocoders while maintaining explicit F0 modeling for singing-specific pitch control.

Sources: [docs/refs.bib:158-167](), [docs/refs.bib:245-252](), [docs/refs.bib:147-156](), [docs/refs.bib:215-220](), [docs/refs.bib:278-284]()

### Duration and Timing Modeling

```mermaid
graph TB
    subgraph "Research Foundations"
        HTS["HTS Framework<br/>Statistical duration modeling"]
        FastSpeech["FastSpeech 2<br/>Variance adaptor"]
        Sinsy["Sinsy<br/>Musical timing constraints"]
    end
    
    subgraph "NNSVS Implementation"
        Timelag["Timelag Prediction<br/>Note onset adjustment"]
        Duration["Phoneme Duration<br/>Frame-level timing"]
        
        TimelagModels["Timelag Models:<br/>- MDN<br/>- VariancePredictor<br/>- Conv1dResnet"]
        DurationModels["Duration Models:<br/>- MDN<br/>- VariancePredictor<br/>- LSTMRNN"]
    end
    
    HTS --> Duration
    FastSpeech --> TimelagModels
    FastSpeech --> DurationModels
    Sinsy --> Timelag
    
    Timelag --> TimelagModels
    Duration --> DurationModels
    
    TimelagModels --> TrainScript["train.py<br/>prediction_type=DETERMINISTIC/PROBABILISTIC"]
    DurationModels --> TrainScript
```

NNSVS distinguishes between **timelag** (note-level timing adjustment) and **duration** (phoneme-level length prediction), both informed by musical context from HTS-style labels. This two-stage approach provides finer control than single-stage duration models.

The `VariancePredictor` architecture is adapted from FastSpeech 2's variance adaptor, while MDN (Mixture Density Network) layers enable probabilistic predictions following Zen & Senior (2014).

Sources: [docs/refs.bib:215-220](), [docs/refs.bib:254-261](), [docs/refs.bib:1-15]()

### F0 Modeling and Vibrato

F0 (fundamental frequency) modeling is critical for singing voice synthesis due to vibrato, pitch transitions, and expressive control:

```mermaid
graph TB
    subgraph "Academic Approaches"
        AutoF0["Autoregressive F0<br/>Wang et al. (2018)"]
        Vibrato_HMM["HMM-based Vibrato<br/>Yamada et al. (2009)"]
        Vibrato_Features["Vibrato Features<br/>Nakano et al. (2006)"]
    end
    
    subgraph "NNSVS F0 Implementation"
        ResF0["Residual F0 Models<br/>nnsvs/acoustic_models.py"]
        ResF0Conv["ResF0Conv1dResnet"]
        ResF0Var["ResF0VariancePredictor"]
        ResF0Trans["ResF0TransformerEncoder"]
        
        VibratoModel["Vibrato Modeling<br/>nnsvs/data/data_source.py"]
        SineMode["sine mode:<br/>amp/freq/phase params"]
        DiffMode["diff mode:<br/>vibrato as residual"]
    end
    
    AutoF0 --> ResF0
    Vibrato_HMM --> VibratoModel
    Vibrato_Features --> VibratoModel
    
    ResF0 --> ResF0Conv
    ResF0 --> ResF0Var
    ResF0 --> ResF0Trans
    
    VibratoModel --> SineMode
    VibratoModel --> DiffMode
    
    ResF0Conv --> PitchReg["Pitch Regularization<br/>L1/L2 loss on F0 stream"]
    VibratoModel --> AcousticFeats["Integrated into<br/>acoustic features"]
```

**Residual F0 models** predict F0 as a residual from a baseline (e.g., note pitch), following autoregressive approaches from TTS research. The `ResF0*` model variants in [nnsvs/acoustic_models.py]() provide different architectural choices.

**Vibrato modeling** extracts or models vibrato parameters, either as sine wave parameters (`sine` mode) or as differential features (`diff` mode), based on HMM-based singing research.

Sources: [docs/refs.bib:44-53](), [docs/refs.bib:27-35](), [docs/refs.bib:37-43]()

### Post-filtering and Quality Enhancement

```mermaid
graph TB
    subgraph "Post-filter Research"
        GV["Global Variance<br/>Silen et al. (2012)"]
        ModSpec["Modulation Spectrum<br/>Takamichi et al. (2016)"]
        GAN_PF["GAN-based Post-filter<br/>Kaneko et al. (2017)"]
    end
    
    subgraph "NNSVS Post-filters"
        GV_Impl["GV Post-filtering<br/>nnsvs/postfilters.py"]
        
        Neural_PF["Neural Post-filters"]
        Conv2dPF["Conv2dPostFilter<br/>+ noise injection"]
        MultiPF["MultistreamPostFilter"]
        
        Discriminator["Conv2dD<br/>Multi-scale discriminator"]
    end
    
    subgraph "Training"
        GAN_Train["train_postfilter.py<br/>Adversarial training"]
        GenLoss["Generator Loss:<br/>MSE + Adversarial + FM"]
        DiscLoss["Discriminator Loss:<br/>Real vs Fake"]
    end
    
    GV --> GV_Impl
    ModSpec --> Neural_PF
    GAN_PF --> Conv2dPF
    GAN_PF --> Discriminator
    
    Conv2dPF --> GAN_Train
    MultiPF --> GAN_Train
    Discriminator --> GAN_Train
    
    GAN_Train --> GenLoss
    GAN_Train --> DiscLoss
```

Post-filters address the over-smoothing problem in statistical parametric synthesis. NNSVS implements:

1. **Global Variance (GV) post-filtering**: Traditional approach that adjusts feature variance to match training data statistics
2. **GAN-based neural post-filters**: Adversarially trained models that enhance spectral details, following Kaneko et al. (2017)

The `train_postfilter.py` script implements adversarial training with generator loss combining reconstruction (MSE), adversarial, and feature matching terms.

Sources: [docs/refs.bib:140-145](), [docs/refs.bib:169-178](), [docs/refs.bib:66-80]()

### Vocoding and Waveform Generation

```mermaid
graph TB
    subgraph "Vocoder Research"
        WORLD_V["WORLD<br/>Morise et al. (2016)"]
        NSF["Neural Source-Filter<br/>Wang et al. (2019)"]
        PWG["ParallelWaveGAN<br/>Multi-scale discriminators"]
        MelGAN_R["MelGAN<br/>Kumar et al. (2019)"]
    end
    
    subgraph "NNSVS Vocoder Integration"
        WORLD_Code["WORLD Vocoder<br/>nnsvs/vocoders.py"]
        
        Neural_V["Neural Vocoders"]
        uSFGAN["uSFGAN<br/>Unified Source-Filter GAN"]
        SiFiGAN["SiFiGAN<br/>Source-Filter GAN"]
        PWG_Int["ParallelWaveGAN"]
        
        Synthesis["synthesis.py<br/>predict_waveform()"]
    end
    
    WORLD_V --> WORLD_Code
    NSF --> uSFGAN
    NSF --> SiFiGAN
    PWG --> PWG_Int
    MelGAN_R --> PWG_Int
    
    WORLD_Code --> Synthesis
    uSFGAN --> Synthesis
    SiFiGAN --> Synthesis
    PWG_Int --> Synthesis
```

NNSVS supports both traditional and neural vocoding:

- **WORLD vocoder**: Signal processing-based vocoder for parametric features (MGC/F0/BAP)
- **uSFGAN**: Neural source-filter vocoder adapted from Chomeyama's implementation
- **SiFiGAN**: Neural source-filter vocoder with improved source modeling
- **ParallelWaveGAN**: General-purpose neural vocoder supporting multiple architectures

The integration is handled through the `predict_waveform()` function in `synthesis.py`, which selects the appropriate vocoder based on acoustic features and configuration.

Sources: [docs/refs.bib:158-167](), [docs/refs.bib:188-196](), [docs/refs.bib:207-213](), [README.md:30-31]()

### Probabilistic and Diffusion Models

```mermaid
graph TB
    subgraph "Probabilistic Modeling"
        MDN_Paper["Mixture Density Networks<br/>Zen & Senior (2014)"]
        Diff_Paper["DiffSinger<br/>Liu et al. (2021)"]
    end
    
    subgraph "NNSVS Implementation"
        MDN["MDNLayer<br/>nnsvs/mdn.py"]
        MDNLoss["mdn_loss()<br/>Negative log-likelihood"]
        
        Diffusion["GaussianDiffusion<br/>nnsvs/diffusion.py"]
        DiffNet["DiffNet<br/>Denoising model"]
        DiffLoss["Noise reconstruction loss"]
    end
    
    subgraph "Model Types"
        PredType["PredictionType enum<br/>nnsvs/base.py"]
        PROB["PROBABILISTIC<br/>Uses MDN"]
        DIFF["DIFFUSION<br/>Uses GaussianDiffusion"]
    end
    
    MDN_Paper --> MDN
    MDN_Paper --> MDNLoss
    Diff_Paper --> Diffusion
    Diff_Paper --> DiffNet
    
    MDN --> PROB
    Diffusion --> DIFF
    MDNLoss --> PROB
    DiffLoss --> DIFF
    
    PROB --> PredType
    DIFF --> PredType
```

NNSVS implements probabilistic models through two mechanisms:

1. **Mixture Density Networks (MDN)**: Models output distributions as mixtures of Gaussians, enabling sampling and uncertainty quantification. The `MDNLayer` and `mdn_loss` follow Zen & Senior (2014).

2. **Diffusion Models**: Iterative denoising approach adapted from DiffSinger, implemented in `GaussianDiffusion` class with `DiffNet` as the denoising network.

The `PredictionType` enum in `BaseModel` unifies these under a common interface, with specialized loss computation in training loops.

Sources: [docs/refs.bib:254-261](), [docs/refs.bib:263-269](), [README.md:31]()

---

## Research Code Adaptations

NNSVS explicitly acknowledges and integrates code from external research projects:

| Source Project | Component | NNSVS Location | Purpose |
|----------------|-----------|----------------|---------|
| DiffSinger | Diffusion implementation | `nnsvs/diffusion.py` | Acoustic modeling with denoising diffusion |
| HN-UnifiedSourceFilterGAN | uSFGAN inference | `nnsvs/vocoders.py` | Neural vocoding with source-filter decomposition |

These adaptations enable NNSVS to leverage state-of-the-art techniques while maintaining compatibility with the parametric SVS framework.

Sources: [README.md:28-31]()

---

## Summary: Academic Foundations to Code Mapping

```mermaid
graph TB
    subgraph "Research Literature"
        ParamSVS["Parametric SVS:<br/>Sinsy, Blaauw, etc."]
        E2E["End-to-end SVS:<br/>DiffSinger, VISinger"]
        TTS["TTS Research:<br/>FastSpeech, Tacotron"]
        Vocoders["Vocoders:<br/>WORLD, NSF, PWG"]
        Prob["Probabilistic:<br/>MDN, Diffusion"]
    end
    
    subgraph "Core Modules"
        BaseModel["base.py<br/>PredictionType enum"]
        AcousticModels["acoustic_models.py<br/>Multi-stream, Diffusion"]
        DataSource["data_source.py<br/>Feature extraction"]
        TrainUtil["train_util.py<br/>Loss computation"]
        Gen["gen.py, synthesis.py<br/>Inference pipeline"]
    end
    
    ParamSVS --> DataSource
    ParamSVS --> BaseModel
    E2E --> AcousticModels
    TTS --> AcousticModels
    Vocoders --> Gen
    Prob --> BaseModel
    Prob --> TrainUtil
    
    DataSource --> Features["WORLD/Mel features"]
    BaseModel --> Types["DETERMINISTIC/PROBABILISTIC/<br/>MULTISTREAM_HYBRID/DIFFUSION"]
    AcousticModels --> Models["ResF0, NPSS, GaussianDiffusion"]
    TrainUtil --> Losses["MSE, MDN, Diffusion losses"]
    Gen --> Pipeline["Timelag → Duration →<br/>Acoustic → Vocoder"]
```

NNSVS serves as a research platform that implements and extends concepts from two decades of singing voice synthesis research, from HMM-based statistical methods to modern neural approaches. The toolkit's modular design allows researchers to mix and match components—using traditional WORLD features with transformer models, or mel-spectrograms with probabilistic prediction—while maintaining a consistent interface and reproducible recipe system.

Sources: [docs/papers.rst:1-77](), [docs/refs.bib:1-285](), [README.md:1-32]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [README.md](README.md)
- [docs/Makefile](docs/Makefile)
- [docs/conf.py](docs/conf.py)
- [docs/devdocs.rst](docs/devdocs.rst)
- [docs/installation.rst](docs/installation.rst)
- [docs/papers.rst](docs/papers.rst)
- [docs/refs.bib](docs/refs.bib)
- [setup.py](setup.py)
- [tests/test_recipes.sh](tests/test_recipes.sh)

</details>



This page provides comprehensive installation instructions for NNSVS across different platforms and use cases. It covers system requirements, dependency management, and installation verification.

For information about training models using the recipe system, see [Recipe System](#6). For development guidelines and contributing to NNSVS, see [Development Setup](#8.1).

---

## Installation Modes

NNSVS supports three primary installation modes depending on your use case:

| Mode | Use Case | Installation Method | Additional Packages |
|------|----------|---------------------|---------------------|
| **Inference Only** | Using pretrained models for synthesis | `pip install nnsvs` | Core dependencies only |
| **Development** | Training models, contributing code | `pip install -e ".[dev,lint,test]"` | MLflow, Optuna, Praat, pytest, pysen |
| **Documentation** | Building documentation | `pip install -e ".[dev,lint,test,docs]"` | Sphinx, nbsphinx, Jupyter |

The installation mode determines which dependencies are installed and whether the package is installed in editable mode for active development.

Sources: [setup.py:40-76](), [docs/installation.rst:43-60](), [docs/devdocs.rst:6-14]()

---

## System Requirements

### Supported Platforms

NNSVS is tested on multiple platforms via GitHub Actions continuous integration:

```mermaid
graph TB
    subgraph "Supported Platforms"
        Linux["Linux (Ubuntu 20.04)<br/>Python 3.7, 3.8, 3.9, 3.10, 3.11"]
        macOS["macOS (latest)<br/>Python 3.9"]
        Windows["Windows (latest)<br/>Python 3.9"]
    end
    
    subgraph "Additional Requirements"
        Compiler["C/C++ Compiler<br/>GCC, Clang, MSVC, MinGW"]
        Python["Python ≥ 3.7"]
        CUDA["CUDA (optional)<br/>For GPU acceleration"]
        SystemLibs["System Libraries<br/>libsamplerate, libsndfile"]
    end
    
    Linux --> Compiler
    macOS --> Compiler
    Windows --> Compiler
    
    Linux --> Python
    macOS --> Python
    Windows --> Python
    
    Linux --> SystemLibs
    macOS --> SystemLibs
    
    Linux -.->|recommended| CUDA
    Windows -.->|recommended| CUDA
```

**Platform-specific CI configuration:**
- Ubuntu: Python 3.7-3.11 tested ([.github/workflows/ci.yml:19-28]())
- macOS: Python 3.9 tested ([.github/workflows/ci.yml:29-30]())
- Windows: Python 3.9 tested ([.github/workflows/ci.yml:31-32]())

Sources: [.github/workflows/ci.yml:15-32](), [docs/installation.rst:4-12]()

### Hardware Requirements

| Component | Minimum | Recommended | Notes |
|-----------|---------|-------------|-------|
| **CPU** | Multi-core x86_64 | - | Required for compilation |
| **RAM** | 8 GB | 16+ GB | Depends on batch size |
| **GPU** | None (CPU-only) | NVIDIA GPU with CUDA | Required for efficient training |
| **Storage** | 5 GB | 50+ GB | Depends on dataset size |

**GPU Considerations:**
- CUDA-capable NVIDIA GPU strongly recommended for training ([docs/installation.rst:22-30]())
- Mixed precision training available on recent GPUs (Volta, Turing, Ampere architectures)
- Single GPU sufficient for typical SVS models
- Google Colab provides free GPU access for users without local GPUs

Sources: [docs/installation.rst:22-30]()

---

## Dependency Structure

NNSVS has a hierarchical dependency structure with core requirements and optional extras:

```mermaid
graph TB
    subgraph "Core Dependencies"
        numpy["numpy"]
        scipy["scipy"]
        cython["cython"]
        torch["torch ≥ 1.6.0"]
        torchaudio["torchaudio"]
        hydra["hydra-core ≥ 1.1.0"]
        hydra_colorlog["hydra_colorlog ≥ 1.1.0"]
        librosa["librosa ≥ 0.7.0"]
        pysptk["pysptk"]
        pyworld["pyworld"]
        tensorboard["tensorboard"]
        nnmnkwii["nnmnkwii"]
        pysinsy["pysinsy"]
        pyloudnorm["pyloudnorm"]
    end
    
    subgraph "dev Extras"
        matplotlib["matplotlib < 3.6.0"]
        seaborn["seaborn"]
        mlflow["mlflow"]
        optuna["optuna"]
        hydra_optuna["hydra-optuna-sweeper"]
        protobuf["protobuf ≤ 3.20.1"]
        parselmouth["praat-parselmouth"]
    end
    
    subgraph "test Extras"
        pytest["pytest"]
    end
    
    subgraph "lint Extras"
        pysen["pysen"]
        mypy["mypy ≤ 0.910"]
        black["black ≥ 19.19b0, ≤ 20.8"]
        flake8["flake8 ≥ 3.7, < 4"]
        isort["isort ≥ 4.3, < 5.2.0"]
    end
    
    subgraph "docs Extras"
        sphinx["sphinx"]
        sphinx_rtd["sphinx_rtd_theme"]
        nbsphinx["nbsphinx ≥ 0.8.6"]
        jupyter["jupyter"]
    end
    
    subgraph "External Vocoders"
        pwg["ParallelWaveGAN<br/>nnsvs fork"]
        usfgan["HN-UnifiedSourceFilterGAN<br/>nnsvs fork"]
        sifigan["SiFiGAN<br/>nnsvs fork"]
    end
```

**Core dependencies** are installed with any installation method. **Extras** are installed by specifying them in brackets: `pip install nnsvs[dev,test,lint]`

**External vocoder libraries** are installed separately via Git for advanced synthesis capabilities ([.github/workflows/ci.yml:58-63]()).

Sources: [setup.py:24-76](), [.github/workflows/ci.yml:51-63]()

---

## Installation Instructions

### Inference Only

For users who want to use pretrained models without training:

```bash
pip install nnsvs
```

This installs the core library with all required dependencies for running synthesis with pretrained models. The PyPI package is maintained and versioned according to [setup.py:15-17]().

**Verification:**

```python
import nnsvs
print(nnsvs.__version__)  # Check version
```

Sources: [setup.py:15-39](), [docs/installation.rst:53-60]()

### Development Installation

For training models, contributing code, or using the recipe system:

```bash
# Clone the repository
git clone https://github.com/nnsvs/nnsvs.git
cd nnsvs

# Install in editable mode with development extras
pip install -e ".[dev,lint,test]"
```

**Editable mode** (`-e` flag) allows local code changes to take effect immediately without reinstallation ([docs/devdocs.rst:9-15]()).

**Installing neural vocoder support:**

```bash
# ParallelWaveGAN with NSF implementations
pip install git+https://github.com/nnsvs/ParallelWaveGAN@nnsvs --no-build-isolation

# hn-uSFGAN
pip install git+https://github.com/nnsvs/HN-UnifiedSourceFilterGAN@nnsvs --no-build-isolation

# SiFi-GAN
pip install git+https://github.com/nnsvs/SiFiGAN@nnsvs --no-build-isolation
```

These are NNSVS-specific forks with integration patches ([.github/workflows/ci.yml:58-63]()).

Sources: [docs/installation.rst:43-51](), [docs/devdocs.rst:6-15](), [.github/workflows/ci.yml:58-63]()

### Platform-Specific Setup

#### Linux (Ubuntu/Debian)

```bash
# Install system dependencies
sudo apt-get install -y libsamplerate0 libsndfile1

# Install Python dependencies
python -m pip install --upgrade pip
pip install -U numpy wheel
pip install -r requirements.txt
pip install -e ".[dev,lint,test]"
```

Sources: [.github/workflows/ci.yml:42-56]()

#### macOS

```bash
# Install system dependencies via Homebrew
brew install libsamplerate

# Install Python dependencies
python -m pip install --upgrade pip
pip install -U numpy wheel
pip install -r requirements.txt
pip install -e ".[dev,lint,test]"
```

Sources: [.github/workflows/ci.yml:42-56]()

#### Windows

**Prerequisites:**
- Install Visual Studio with C++ compiler support ([docs/installation.rst:15-20]())
- Ensure Python 3.7+ is installed

```bash
# Install Python dependencies
python -m pip install --upgrade pip
pip install -U numpy wheel
pip install -r requirements.txt
pip install -e ".[dev,lint,test]"
```

**Note:** System libraries (libsamplerate, libsndfile) are handled differently on Windows. PyPI wheels usually include necessary binaries.

Sources: [.github/workflows/ci.yml:42-56](), [docs/installation.rst:15-20]()

### Google Colab

For users without local GPU access, Google Colab provides a free environment:

```python
%%capture
try:
    import nnsvs
except ImportError:
    !pip install git+https://github.com/nnsvs/nnsvs
```

This cell checks if NNSVS is already installed and installs it from the GitHub repository if not. The `%%capture` magic suppresses installation output for cleaner notebook presentation.

**Colab advantages:**
- Free GPU access (subject to usage limits)
- No local installation required
- Pre-installed scientific Python stack

Sources: [docs/installation.rst:63-74]()

---

## Command-Line Interface

After installation, NNSVS provides several CLI entry points for data preparation, training, and synthesis:

```mermaid
graph LR
    subgraph "Data Preparation"
        prepare_features["nnsvs-prepare-features<br/>Extract acoustic features"]
        prepare_static["nnsvs-prepare-static-features<br/>Extract static features"]
        prepare_voc["nnsvs-prepare-voc-features<br/>Prepare vocoder features"]
        fit_scaler["nnsvs-fit-scaler<br/>Fit normalization scalers"]
        preprocess["nnsvs-preprocess-normalize<br/>Normalize features"]
    end
    
    subgraph "Training"
        train["nnsvs-train<br/>Train timelag/duration models"]
        train_acoustic["nnsvs-train-acoustic<br/>Train acoustic models"]
        train_postfilter["nnsvs-train-postfilter<br/>Train GAN post-filters"]
    end
    
    subgraph "Synthesis"
        generate["nnsvs-generate<br/>Generate acoustic features"]
        gen_static["nnsvs-gen-static-features<br/>Generate static features"]
        synthesis["nnsvs-synthesis<br/>Synthesize waveforms"]
    end
    
    prepare_features --> fit_scaler
    fit_scaler --> preprocess
    preprocess --> train
    preprocess --> train_acoustic
    train_acoustic --> train_postfilter
    
    train --> generate
    train_acoustic --> generate
    generate --> synthesis
```

**Entry point definitions** are configured in [setup.py:77-91]():

| Command | Module Path | Purpose |
|---------|-------------|---------|
| `nnsvs-prepare-features` | `nnsvs.bin.prepare_features:entry` | Extract features from audio and labels |
| `nnsvs-prepare-static-features` | `nnsvs.bin.prepare_static_features:entry` | Extract static-only features for vocoders |
| `nnsvs-prepare-voc-features` | `nnsvs.bin.prepare_voc_features:entry` | Prepare features for vocoder training |
| `nnsvs-fit-scaler` | `nnsvs.bin.fit_scaler:entry` | Fit StandardScaler/MinMaxScaler |
| `nnsvs-preprocess-normalize` | `nnsvs.bin.preprocess_normalize:entry` | Apply scalers to features |
| `nnsvs-train` | `nnsvs.bin.train:entry` | Train timelag/duration models |
| `nnsvs-train-acoustic` | `nnsvs.bin.train_acoustic:entry` | Train acoustic models |
| `nnsvs-train-postfilter` | `nnsvs.bin.train_postfilter:entry` | Train GAN-based post-filters |
| `nnsvs-generate` | `nnsvs.bin.generate:entry` | Generate predictions from models |
| `nnsvs-gen-static-features` | `nnsvs.bin.gen_static_features:entry` | Generate static features only |
| `nnsvs-synthesis` | `nnsvs.bin.synthesis:entry` | Synthesize waveforms from features |

These commands are primarily used within recipe scripts but can be invoked directly for custom workflows.

Sources: [setup.py:77-91]()

---

## Installation Verification

### Basic Verification

After installation, verify the setup:

```python
# Check NNSVS installation
import nnsvs
print(f"NNSVS version: {nnsvs.__version__}")

# Check PyTorch installation
import torch
print(f"PyTorch version: {torch.__version__}")
print(f"CUDA available: {torch.cuda.is_available()}")
if torch.cuda.is_available():
    print(f"CUDA version: {torch.version.cuda}")
    print(f"GPU: {torch.cuda.get_device_name(0)}")

# Check core dependencies
import librosa
import pyworld
import pysptk
print("Core audio libraries imported successfully")
```

### CLI Verification

```bash
# Check CLI tools are available
nnsvs-train --help
nnsvs-generate --help
nnsvs-synthesis --help
```

If these commands are not found, ensure the installation directory is in your `PATH`.

### Recipe Testing

The repository includes automated recipe tests that verify the complete pipeline:

```bash
# Run all recipe tests (Linux only)
./tests/test_recipes.sh
```

The test script executes:
- Feature extraction and normalization (Stage -1 to 3)
- Timelag, duration, and acoustic model training (Stage 4)
- Post-filter training (Stage 7-8)
- Neural vocoder training (Stage 9-13)
- Model packaging (Stage 99)
- Synthesis with different configurations

This comprehensive test covers both WORLD and mel-spectrogram feature types with multiple model architectures ([tests/test_recipes.sh:1-205]()).

Sources: [tests/test_recipes.sh:1-10](), [.github/workflows/ci.yml:78-85]()

---

## Troubleshooting

### Common Installation Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| `gcc: command not found` | Missing C compiler | Install GCC (Linux/macOS) or Visual Studio (Windows) |
| `error: Microsoft Visual C++ 14.0 is required` | Missing MSVC | Install Visual Studio with C++ support |
| `ImportError: libsamplerate.so.0` | Missing system library | Install libsamplerate: `apt install libsamplerate0` |
| `ImportError: libsndfile.so.1` | Missing system library | Install libsndfile: `apt install libsndfile1` |
| `RuntimeError: CUDA out of memory` | Insufficient GPU memory | Reduce batch size in config |
| Matplotlib version conflict | Version incompatibility | Use matplotlib < 3.6.0 ([setup.py:42-43]()) |

### Dependency Conflicts

If you encounter protobuf version conflicts with TensorBoard:

```bash
pip install "protobuf<=3.20.1"
```

This constraint is specified in [setup.py:48]() to avoid compatibility issues.

### Testing Installation

Run the pytest suite to verify correct installation:

```bash
# Install test dependencies if not already installed
pip install pytest pytest-cov

# Run tests
pytest -v -s

# With coverage report
pytest --cov=./ --cov-report=xml
```

All tests should pass on a correctly installed system ([.github/workflows/ci.yml:69-72]()).

Sources: [setup.py:42-48](), [.github/workflows/ci.yml:69-76]()

---

## Next Steps

After successful installation:

1. **For inference:** See [SPSVS Interface](#5.2) and [Pretrained Models](#5.5) for using pretrained models
2. **For training:** See [Recipe System](#6) for the complete training workflow
3. **For development:** See [Development Setup](#8.1) for contribution guidelines

The installation provides the foundation for all NNSVS functionality, from data processing through training to deployment.

---

# Page: Core Architecture

# Core Architecture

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



This page describes the overall architecture of NNSVS, including the core components, the singing voice synthesis (SVS) pipeline, and how models are structured and executed. For detailed information about specific model types, see the child pages: [BaseModel System](#2.1), [Model Types Overview](#2.2), [Timelag and Duration Models](#2.3), [Acoustic Models](#2.4), [Post-filters](#2.5), and [Vocoders](#2.6). For the data processing pipeline, see [Data Pipeline](#3). For training procedures, see [Training](#4).

## System Overview

NNSVS is organized into several layers: user interfaces (CLI tools, recipes, API servers), the core library, and external dependencies. The core library provides model architectures, training infrastructure, generation/synthesis functions, and feature extraction utilities.

```mermaid
graph TB
    subgraph "User Interfaces"
        CLI["CLI Entry Points<br/>nnsvs.bin.train<br/>nnsvs.bin.synthesis<br/>nnsvs.bin.generate"]
        Recipes["Recipe Scripts<br/>run.sh workflows<br/>config.yaml"]
    end
    
    subgraph "Core Library - nnsvs"
        Base["nnsvs.base<br/>BaseModel<br/>PredictionType"]
        Models["nnsvs.model<br/>FFN, LSTMRNN, Conv1dResnet<br/>MDN, VariancePredictor, etc."]
        Acoustic["nnsvs.acoustic_models<br/>Multi-stream models<br/>Diffusion models"]
        Train["nnsvs.train_util<br/>setup(), train_step()<br/>save_checkpoint()"]
        Gen["nnsvs.gen<br/>predict_timelag()<br/>predict_duration()<br/>predict_acoustic()"]
    end
    
    subgraph "Pipeline Models"
        TL["Timelag Model<br/>Note onset adjustment"]
        Dur["Duration Model<br/>Phoneme durations"]
        Aco["Acoustic Model<br/>Spectral features"]
        PF["Post-filter<br/>Optional enhancement"]
        Voc["Vocoder<br/>Waveform generation"]
    end
    
    CLI --> Train
    CLI --> Gen
    Recipes --> CLI
    
    Base --> Models
    Base --> Acoustic
    Models --> TL
    Models --> Dur
    Acoustic --> Aco
    Acoustic --> PF
    
    Train --> Models
    Gen --> TL
    Gen --> Dur
    Gen --> Aco
    Gen --> PF
    Gen --> Voc
    
    style Base fill:#f9f9f9
    style Train fill:#f9f9f9
    style Gen fill:#f9f9f9
```

**Sources:** [nnsvs/base.py:1-158](), [nnsvs/model.py:1-1700](), [nnsvs/train_util.py:1-1800](), [nnsvs/gen.py:1-1000](), [nnsvs/bin/train.py:1-343](), [nnsvs/bin/synthesis.py:1-207]()

## The SVS Pipeline

NNSVS implements a sequential pipeline where each model processes the output of the previous stage. Musical scores (represented as HTS-style labels) are progressively transformed into synthesized singing voice.

```mermaid
graph LR
    Input["HTS Labels<br/>Musical Score"] --> Timelag["predict_timelag()<br/>nnsvs.gen:52-206"]
    Timelag --> Duration["predict_duration()<br/>nnsvs.gen:210-321"]
    Duration --> PostDur["postprocess_duration()<br/>nnsvs.gen:324-416"]
    PostDur --> Acoustic["predict_acoustic()<br/>nnsvs.gen:510-640"]
    Acoustic --> PostAcoustic["postprocess_acoustic()<br/>nnsvs.gen:644-850"]
    PostAcoustic --> Waveform["predict_waveform()<br/>nnsvs.gen:900-1050"]
    Waveform --> Output["Synthesized Audio<br/>WAV file"]
    
    style Timelag fill:#f9f9f9
    style Duration fill:#f9f9f9
    style Acoustic fill:#f9f9f9
    style Waveform fill:#f9f9f9
```

**Pipeline Functions:**

| Function | Purpose | Input | Output |
|----------|---------|-------|--------|
| `predict_timelag()` | Adjust note onsets | HTS labels | Time-lag per note (frames) |
| `predict_duration()` | Predict phoneme lengths | HTS labels | Duration per phoneme (frames) |
| `postprocess_duration()` | Normalize durations | Durations + time-lag | Duration-modified labels |
| `predict_acoustic()` | Generate acoustic features | Duration-modified labels | MGC/F0/VUV/BAP features |
| `postprocess_acoustic()` | Apply post-filter, MLPG | Predicted features | Multi-stream features |
| `predict_waveform()` | Synthesize waveform | Acoustic features | Audio samples |

**Sources:** [nnsvs/gen.py:52-206](), [nnsvs/gen.py:210-321](), [nnsvs/gen.py:324-416](), [nnsvs/gen.py:510-640](), [nnsvs/gen.py:644-850](), [nnsvs/bin/synthesis.py:100-198]()

## Model Architecture Foundation

All models in NNSVS inherit from `BaseModel` and specify their prediction behavior through the `PredictionType` enum. This design enables a unified interface for diverse model architectures.

```mermaid
graph TB
    BaseModel["BaseModel<br/>nnsvs.base:74-158"]
    PredictionType["PredictionType Enum<br/>nnsvs.base:6-72"]
    
    BaseModel --> forward["forward(x, lengths, y)<br/>Required method"]
    BaseModel --> inference["inference(x, lengths)<br/>Optional override"]
    BaseModel --> prediction_type["prediction_type()<br/>Returns PredictionType"]
    BaseModel --> preprocess_target["preprocess_target(y)<br/>For shallow AR"]
    
    PredictionType --> DET["DETERMINISTIC<br/>Direct prediction"]
    PredictionType --> PROB["PROBABILISTIC<br/>MDN-based"]
    PredictionType --> MULTI["MULTISTREAM_HYBRID<br/>Multi-stream models"]
    PredictionType --> DIFF["DIFFUSION<br/>Diffusion models"]
    
    Implementations["Model Implementations"]
    FFN["FFN<br/>nnsvs.model:287-341"]
    LSTMRNN["LSTMRNN<br/>nnsvs.model:344-400"]
    Conv1dResnet["Conv1dResnet<br/>nnsvs.model:56-201"]
    MDN["MDN/MDNv2<br/>nnsvs.model:541-701"]
    VariancePredictor["VariancePredictor<br/>nnsvs.model:926-1073"]
    
    BaseModel --> Implementations
    Implementations --> FFN
    Implementations --> LSTMRNN
    Implementations --> Conv1dResnet
    Implementations --> MDN
    Implementations --> VariancePredictor
    
    style BaseModel fill:#f9f9f9
    style PredictionType fill:#f9f9f9
```

**Key Methods:**

- `forward(x, lengths, y)`: Training-time forward pass, returns raw outputs
- `inference(x, lengths)`: Inference-time processing, may return deterministic predictions from probabilistic models
- `prediction_type()`: Returns one of `PredictionType.{DETERMINISTIC, PROBABILISTIC, MULTISTREAM_HYBRID, DIFFUSION}`
- `preprocess_target(y)`: Optional preprocessing for shallow autoregressive models

**Sources:** [nnsvs/base.py:6-72](), [nnsvs/base.py:74-158](), [nnsvs/model.py:287-341](), [nnsvs/model.py:344-400](), [nnsvs/model.py:56-201]()

## Training Infrastructure

Training is orchestrated through `setup()` and `train_step()` functions in `nnsvs.train_util`. Loss computation adapts to the model's `prediction_type()`.

```mermaid
graph TB
    Setup["setup(config, device, collate_fn)<br/>nnsvs.train_util:656-785"]
    
    Setup --> Model["Instantiate Model<br/>hydra.utils.instantiate()"]
    Setup --> Optimizer["Create Optimizer<br/>torch.optim.Adam"]
    Setup --> Scheduler["Create LR Scheduler<br/>torch.optim.lr_scheduler"]
    Setup --> DataLoaders["Create DataLoaders<br/>get_data_loaders()"]
    Setup --> Scalers["Load Scalers<br/>joblib.load()"]
    
    TrainStep["train_step(model, optimizer, ...)<br/>nnsvs.bin.train:46-135"]
    
    TrainStep --> Forward["model(in_feats, lengths)"]
    Forward --> CheckType{"prediction_type()"}
    
    CheckType -->|PROBABILISTIC| MDNLoss["mdn_loss(pi, sigma, mu, target)<br/>nnsvs.mdn:78-154"]
    CheckType -->|DETERMINISTIC| MSELoss["MSELoss or L1Loss<br/>torch.nn"]
    CheckType -->|MULTISTREAM_HYBRID| StreamLoss["Stream-wise loss<br/>Weighted sum"]
    
    MDNLoss --> Backward["loss.backward()"]
    MSELoss --> Backward
    StreamLoss --> Backward
    Backward --> OptStep["optimizer.step()"]
    
    style Setup fill:#f9f9f9
    style TrainStep fill:#f9f9f9
```

**Training Flow:**

1. **Setup Phase** ([nnsvs/train_util.py:656-785]()): Initialize models, optimizers, data loaders, scalers
2. **Training Loop** ([nnsvs/bin/train.py:138-260]()): Iterate over epochs and batches
3. **Train Step** ([nnsvs/bin/train.py:46-135]()): Forward pass, compute loss based on `prediction_type()`, backward pass
4. **Loss Computation**:
   - **Deterministic**: MSE or L1 loss between predictions and targets
   - **Probabilistic**: Negative log-likelihood via `mdn_loss()` ([nnsvs/mdn.py:78-154]())
   - **Multi-stream**: Weighted sum of per-stream losses
5. **Checkpoint Saving** ([nnsvs/train_util.py:559-605]()): Save best model and periodic checkpoints

**Sources:** [nnsvs/train_util.py:656-785](), [nnsvs/bin/train.py:46-135](), [nnsvs/bin/train.py:138-260](), [nnsvs/mdn.py:78-154](), [nnsvs/train_util.py:559-605]()

## Data Flow Through the System

Features flow from raw data through normalization, model processing, and denormalization. The system uses joblib scalers for training and converts them to numpy arrays for deployment.

```mermaid
graph LR
    subgraph "Feature Extraction"
        Raw["Raw Data<br/>WAV + HTS Labels"]
        Extract["data_source.py<br/>Feature extraction"]
        Features["Numpy Arrays<br/>*.npy files"]
    end
    
    subgraph "Normalization"
        Features --> FitScaler["fit_scaler.py<br/>Compute statistics"]
        FitScaler --> Joblib["*.joblib<br/>Scaler objects"]
        Joblib --> Normalize["Transform features<br/>MinMaxScaler/StandardScaler"]
    end
    
    subgraph "Training"
        Normalize --> DataLoader["Dataset + DataLoader<br/>nnsvs.train_util:222-283"]
        DataLoader --> Model["Model forward()"]
        Model --> Loss["Loss computation"]
    end
    
    subgraph "Inference"
        InLabels["Input Labels"] --> InNorm["Normalize input<br/>scaler.transform()"]
        InNorm --> InfModel["Model inference()"]
        InfModel --> OutDenorm["Denormalize output<br/>scaler.inverse_transform()"]
        OutDenorm --> MLPG["Optional MLPG<br/>multi_stream_mlpg()"]
        MLPG --> Output["Acoustic Features"]
    end
    
    style DataLoader fill:#f9f9f9
    style Model fill:#f9f9f9
    style InfModel fill:#f9f9f9
```

**Scaler Types:**

| Model Type | Input Scaler | Output Scaler |
|------------|--------------|---------------|
| Timelag | `MinMaxScaler` | `StandardScaler` |
| Duration | `MinMaxScaler` | `StandardScaler` |
| Acoustic | `MinMaxScaler` | `StandardScaler` |

**Post-processing:**

- **MLPG (Maximum Likelihood Parameter Generation)**: Applied when models predict dynamic features (delta/delta-delta). Converts `(static, delta, delta-delta)` → `static` using `multi_stream_mlpg()` ([nnsvs/multistream.py:166-224]())
- **Denormalization**: Inverse transform using stored statistics from training data
- **Stream Splitting**: For multi-stream models, features are split into separate streams (e.g., MGC, F0, VUV, BAP) using `split_streams()` ([nnsvs/multistream.py:70-91]())

**Sources:** [nnsvs/train_util.py:222-283](), [nnsvs/multistream.py:166-224](), [nnsvs/multistream.py:70-91](), [nnsvs/gen.py:510-640]()

## Configuration System

NNSVS uses Hydra for hierarchical YAML-based configuration. Each model has separate configs for the model architecture, training parameters, and data parameters.

```mermaid
graph TB
    ConfigRoot["config.yaml<br/>Recipe-level config"]
    
    subgraph "Model Configs"
        ModelYAML["model.yaml<br/>Architecture definition"]
        ModelYAML --> Target["_target_: nnsvs.model.FFN"]
        ModelYAML --> Params["in_dim: 300<br/>hidden_dim: 256<br/>out_dim: 200"]
    end
    
    subgraph "Training Configs"
        TrainYAML["train.yaml<br/>Training parameters"]
        TrainYAML --> Epochs["nepochs: 100"]
        TrainYAML --> Optim["optimizer:<br/>  name: Adam<br/>  params:<br/>    lr: 0.001"]
    end
    
    subgraph "Data Configs"
        DataYAML["data.yaml<br/>Data parameters"]
        DataYAML --> Paths["in_dir: dump/.../in_*<br/>out_dir: dump/.../out_*"]
        DataYAML --> Batch["batch_size: 8<br/>batch_max_frames: 5000"]
    end
    
    ConfigRoot --> ModelYAML
    ConfigRoot --> TrainYAML
    ConfigRoot --> DataYAML
    
    Instantiate["hydra.utils.instantiate(config.model.netG)"]
    ModelYAML --> Instantiate
    Instantiate --> ModelInstance["Model Instance<br/>e.g., FFN(300, 256, 200)"]
    
    style ConfigRoot fill:#f9f9f9
    style Instantiate fill:#f9f9f9
```

**Configuration Hierarchy:**

- `config.yaml`: Top-level recipe configuration
- `conf/train/{timelag,duration,acoustic}/model/*.yaml`: Model architecture definitions
- `conf/train/{timelag,duration,acoustic}/train/*.yaml`: Training hyperparameters
- `conf/train/{timelag,duration,acoustic}/data/*.yaml`: Data loading parameters

**Dynamic Instantiation:**

Models are instantiated dynamically using Hydra's `instantiate()` function with the `_target_` specification:

```yaml
_target_: nnsvs.model.VariancePredictor
in_dim: 300
out_dim: 1
hidden_dim: 256
num_layers: 5
use_mdn: true
```

**Sources:** [nnsvs/train_util.py:656-785](), [nnsvs/bin/train.py:263-342](), [docs/recipes.rst:1-400]()

## Model Execution Modes

Models operate differently during training and inference. The distinction is critical for probabilistic and multi-stream models.

```mermaid
graph TB
    subgraph "Training Mode"
        TrainInput["Input: (x, lengths, y)"]
        TrainForward["model.forward(x, lengths, y)"]
        TrainInput --> TrainForward
        
        TrainForward --> TrainCheck{"prediction_type()"}
        TrainCheck -->|DETERMINISTIC| TrainDet["Output: predictions"]
        TrainCheck -->|PROBABILISTIC| TrainProb["Output: (pi, sigma, mu)"]
        TrainCheck -->|MULTISTREAM_HYBRID| TrainMulti["Output: (stream1, stream2, ...)"]
        
        TrainDet --> TrainLoss["Compute MSE/L1 Loss"]
        TrainProb --> TrainLoss2["Compute MDN Loss"]
        TrainMulti --> TrainLoss3["Compute Stream-wise Loss"]
    end
    
    subgraph "Inference Mode"
        InfInput["Input: (x, lengths)"]
        InfInference["model.inference(x, lengths)"]
        InfInput --> InfInference
        
        InfInference --> InfCheck{"prediction_type()"}
        InfCheck -->|DETERMINISTIC| InfDet["Output: predictions"]
        InfCheck -->|PROBABILISTIC| InfProb["mdn_get_most_probable_sigma_and_mu()<br/>Output: (mu, sigma)"]
        InfCheck -->|MULTISTREAM_HYBRID| InfMulti["Output: concatenated features"]
        
        InfDet --> Denorm["Denormalize"]
        InfProb --> Denorm
        InfMulti --> Denorm
        Denorm --> MLPG["Optional MLPG"]
    end
    
    style TrainForward fill:#f9f9f9
    style InfInference fill:#f9f9f9
```

**Mode Differences:**

| Aspect | Training | Inference |
|--------|----------|-----------|
| Method | `forward(x, lengths, y)` | `inference(x, lengths)` |
| Target | Required (`y`) | Not used |
| Probabilistic Output | `(log_pi, log_sigma, mu)` | `(mu, sigma)` from most probable Gaussian |
| Multi-stream Output | Separate streams | Concatenated features |
| Gradient | Enabled | Disabled (`@torch.no_grad()`) |

**Inference Methods:**

- **Deterministic**: Returns predictions directly ([nnsvs/model.py:183-200]())
- **Probabilistic**: Extracts most probable parameters via `mdn_get_most_probable_sigma_and_mu()` ([nnsvs/mdn.py:167-212]())
- **Multi-stream**: Returns concatenated features after stream-specific processing

**Sources:** [nnsvs/base.py:81-109](), [nnsvs/model.py:183-200](), [nnsvs/mdn.py:167-212](), [nnsvs/gen.py:146-200]()

---

# Page: BaseModel System

# BaseModel System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nnsvs/base.py](nnsvs/base.py)
- [nnsvs/bin/generate.py](nnsvs/bin/generate.py)
- [nnsvs/bin/synthesis.py](nnsvs/bin/synthesis.py)
- [nnsvs/bin/train.py](nnsvs/bin/train.py)
- [nnsvs/gen.py](nnsvs/gen.py)
- [nnsvs/mdn.py](nnsvs/mdn.py)
- [nnsvs/model.py](nnsvs/model.py)
- [nnsvs/multistream.py](nnsvs/multistream.py)
- [nnsvs/train_util.py](nnsvs/train_util.py)
- [tests/test_mdn.py](tests/test_mdn.py)

</details>



## Purpose and Scope

The BaseModel System defines the unified interface that all neural network models in NNSVS must implement. It consists of the `BaseModel` abstract class and the `PredictionType` enum, which together establish a consistent contract for model training and inference across diverse architectures.

This page documents the core model interface. For specific model architectures (FFN, Conv1dResnet, Transformer, etc.), see [Model Types Overview](#2.2). For multi-stream acoustic models, see [Acoustic Models](#2.4). For training infrastructure that uses these models, see [Training Infrastructure](#4.1).

**Sources:** [nnsvs/base.py:1-158]()

---

## Overview

```mermaid
graph TB
    subgraph "Base Interface"
        BaseModel["BaseModel<br/>(nn.Module)"]
        PredictionType["PredictionType<br/>(Enum)"]
    end
    
    subgraph "Prediction Types"
        DETERMINISTIC["DETERMINISTIC<br/>Single output tensor"]
        PROBABILISTIC["PROBABILISTIC<br/>MDN parameters"]
        MULTISTREAM["MULTISTREAM_HYBRID<br/>Per-stream outputs"]
        DIFFUSION["DIFFUSION<br/>Noise prediction"]
    end
    
    subgraph "Core Methods"
        forward["forward(x, lengths, y)<br/>Required"]
        inference["inference(x, lengths)<br/>Optional"]
        prediction_type_method["prediction_type()<br/>Returns PredictionType"]
        preprocess["preprocess_target(y)<br/>Optional"]
    end
    
    subgraph "Model Implementations"
        FFN["FFN"]
        Conv1dResnet["Conv1dResnet"]
        LSTMRNN["LSTMRNN"]
        MDN["MDN/MDNv2"]
        VariancePredictor["VariancePredictor"]
        TransformerEncoder["TransformerEncoder"]
        Multistream["NPSSMultistreamParametricModel"]
        GaussianDiffusion["GaussianDiffusion"]
    end
    
    BaseModel --> forward
    BaseModel --> inference
    BaseModel --> prediction_type_method
    BaseModel --> preprocess
    
    prediction_type_method --> PredictionType
    PredictionType --> DETERMINISTIC
    PredictionType --> PROBABILISTIC
    PredictionType --> MULTISTREAM
    PredictionType --> DIFFUSION
    
    BaseModel --> FFN
    BaseModel --> Conv1dResnet
    BaseModel --> LSTMRNN
    BaseModel --> MDN
    BaseModel --> VariancePredictor
    BaseModel --> TransformerEncoder
    BaseModel --> Multistream
    BaseModel --> GaussianDiffusion
    
    FFN -.->|returns| DETERMINISTIC
    Conv1dResnet -.->|can return| DETERMINISTIC
    Conv1dResnet -.->|or| PROBABILISTIC
    MDN -.->|returns| PROBABILISTIC
    Multistream -.->|returns| MULTISTREAM
    GaussianDiffusion -.->|returns| DIFFUSION
```

**Diagram: BaseModel System Architecture**

The `BaseModel` class provides a common interface for all models, while `PredictionType` determines how outputs are structured and how loss is computed.

**Sources:** [nnsvs/base.py:1-158](), [nnsvs/model.py:1-1658]()

---

## PredictionType Enum

The `PredictionType` enum categorizes models by their output structure, which determines loss computation during training and post-processing during inference.

| Type | Value | Description | Use Case |
|------|-------|-------------|----------|
| `DETERMINISTIC` | 1 | Single output tensor | Standard regression models (FFN, LSTM, Conv1dResnet without MDN) |
| `PROBABILISTIC` | 2 | MDN parameters (log_pi, log_sigma, mu) | Models with mixture density networks (MDN, RMDN) |
| `MULTISTREAM_HYBRID` | 3 | Multiple output streams, each deterministic or probabilistic | Multi-stream acoustic models (NPSS, MultistreamSeparateF0) |
| `DIFFUSION` | 4 | Noise and reconstruction | Diffusion-based models (GaussianDiffusion) |

**Sources:** [nnsvs/base.py:6-72]()

### DETERMINISTIC

Models that output a single tensor directly predict target features. Training uses MSE or L1 loss.

```python
# Training
y_pred = model(x, lengths)  # shape: (B, T, D_out)
loss = criterion(y_pred, y_target)

# Inference
y = model.inference(x, lengths)  # shape: (B, T, D_out)
```

**Sources:** [nnsvs/base.py:9-22](), [nnsvs/bin/train.py:99-117]()

### PROBABILISTIC

Models that output mixture density network parameters (log mixture weights, log standard deviations, means). Training uses negative log-likelihood loss.

```python
# Training
log_pi, log_sigma, mu = model(x, lengths)
# log_pi: (B, T, G) or (B, T, G, D_out)
# log_sigma, mu: (B, T, G, D_out)
loss = mdn_loss(log_pi, log_sigma, mu, y_target)

# Inference
mu, sigma = model.inference(x, lengths)  # Most probable component
# shape: (B, T, D_out)
```

**Sources:** [nnsvs/base.py:24-37](), [nnsvs/mdn.py:78-154](), [nnsvs/bin/train.py:91-98]()

### MULTISTREAM_HYBRID

Models that output multiple feature streams (e.g., MGC, F0, VUV, BAP), where each stream can be deterministic or probabilistic. During inference, streams are concatenated.

```python
# Training
streams = model(x, lengths)  # e.g., (mgc, lf0, vuv, bap)
# Each stream: (B, T, D_stream)

# Inference
y = model.inference(x, lengths)  # Concatenated streams
# shape: (B, T, sum(D_streams))
```

**Sources:** [nnsvs/base.py:39-55]()

### DIFFUSION

Models based on denoising diffusion. Training predicts noise; inference iteratively denoises.

```python
# Training
noise, x_recon = model(x, lengths)

# Inference
y = model.inference(x, lengths)  # Iterative denoising
```

**Sources:** [nnsvs/base.py:57-71]()

---

## BaseModel Class

The `BaseModel` class is an abstract base class (inheriting from `torch.nn.Module`) that defines the interface all NNSVS models must implement.

### Required Method: forward()

The `forward()` method performs the forward pass during training.

```python
def forward(self, x, lengths=None, y=None):
    """Forward pass
    
    Args:
        x (tensor): Input features (B, T, D_in)
        lengths (tensor): Sequence lengths (B,)
        y (tensor): Optional target features for autoregressive models
        
    Returns:
        tensor or tuple: Model outputs (structure depends on prediction_type)
    """
```

**Arguments:**
- `x`: Input features with shape `(B, T, D_in)` where B=batch size, T=time steps, D_in=input dimension
- `lengths`: Tensor of sequence lengths for each batch element, used for packing sequences
- `y`: Optional target features, primarily used by autoregressive models

**Returns:**
- For `DETERMINISTIC`: tensor of shape `(B, T, D_out)`
- For `PROBABILISTIC`: tuple of `(log_pi, log_sigma, mu)`
- For `MULTISTREAM_HYBRID`: tuple of stream tensors
- For `DIFFUSION`: tuple of `(noise, x_recon)`

**Sources:** [nnsvs/base.py:81-92]()

### Optional Method: inference()

The `inference()` method performs inference/generation. Default implementation calls `forward()`, but models can override for custom behavior (e.g., MDN most-probable selection, autoregressive sampling).

```python
def inference(self, x, lengths=None):
    """Inference method
    
    Args:
        x (tensor): Input features (B, T, D_in)
        lengths (tensor): Sequence lengths (B,)
        
    Returns:
        tensor or tuple: Generated features
    """
    return self(x, lengths)  # Default: call forward()
```

**MDN Example Override:**
```python
# Conv1dResnet with MDN
def inference(self, x, lengths=None):
    if self.use_mdn:
        log_pi, log_sigma, mu = self(x, lengths)
        sigma, mu = mdn_get_most_probable_sigma_and_mu(log_pi, log_sigma, mu)
        return mu, sigma  # Return most probable component
    else:
        return self(x, lengths)
```

**Sources:** [nnsvs/base.py:94-109](), [nnsvs/model.py:183-201]()

### Optional Method: preprocess_target()

The `preprocess_target()` method preprocesses target features at training time. This is primarily used by shallow AR models that apply FIR filters to targets.

```python
def preprocess_target(self, y):
    """Preprocess target signals at training time
    
    Args:
        y (tensor): Target features (B, T, D_out)
        
    Returns:
        tensor: Preprocessed targets (B, T, D_out)
    """
    return y  # Default: no preprocessing
```

**Shallow AR Example:**
```python
# Conv1dResnetSAR
def preprocess_target(self, y):
    # Split into streams and apply analysis filters
    ys = split_streams(y, self.stream_sizes)
    for idx, yi in enumerate(ys):
        ys[idx] = self.analysis_filts[idx](yi.transpose(1, 2)).transpose(1, 2)
    return torch.cat(ys, -1)
```

**Sources:** [nnsvs/base.py:111-126](), [nnsvs/model.py:275-280]()

### Required Method: prediction_type()

The `prediction_type()` method returns the model's `PredictionType`, which determines loss computation and inference behavior.

```python
def prediction_type(self):
    """Prediction type
    
    Returns:
        PredictionType: DETERMINISTIC, PROBABILISTIC, MULTISTREAM_HYBRID, or DIFFUSION
    """
    return PredictionType.DETERMINISTIC  # Default
```

**Implementation Examples:**

| Model Class | Prediction Type | Condition |
|-------------|----------------|-----------|
| `FFN` | `DETERMINISTIC` | Always |
| `Conv1dResnet` | `PROBABILISTIC` or `DETERMINISTIC` | If `use_mdn=True`, else `DETERMINISTIC` |
| `MDN`, `MDNv2` | `PROBABILISTIC` | Always |
| `RMDN` | `PROBABILISTIC` | Always |
| `NPSSMultistreamParametricModel` | `MULTISTREAM_HYBRID` | Always |
| `GaussianDiffusion` | `DIFFUSION` | Always |

**Sources:** [nnsvs/base.py:128-136](), [nnsvs/model.py:142-147](), [nnsvs/model.py:501-502]()

### Optional Method: is_autoregressive()

Indicates whether the model is autoregressive. Used for documentation purposes; autoregressive models should implement custom `inference()` logic.

```python
def is_autoregressive(self):
    """Is autoregressive or not
    
    Returns:
        bool: True if autoregressive, False otherwise (default)
    """
    return False  # Default
```

**Sources:** [nnsvs/base.py:138-147]()

### Optional Method: has_residual_lf0_prediction()

Indicates whether an acoustic model uses residual log-F0 prediction. Used for multi-stream acoustic models with separate F0 modeling.

```python
def has_residual_lf0_prediction(self):
    """Whether the model has residual log-F0 prediction
    
    Returns:
        bool: True if using residual F0, False otherwise (default)
    """
    return False  # Default
```

**Sources:** [nnsvs/base.py:149-157]()

---

## Training Integration

The training system adapts loss computation based on `prediction_type()`. The `train_step()` function queries the prediction type and applies the appropriate loss function.

```mermaid
graph TB
    input["Input: x, y, lengths"]
    get_type["model.prediction_type()"]
    preprocess["model.preprocess_target(y)"]
    forward["pred = model(x, lengths)"]
    
    check_type{"prediction_type?"}
    
    deterministic["MSE/L1 Loss<br/>criterion(pred, y)"]
    probabilistic["MDN Loss<br/>mdn_loss(log_pi, log_sigma, mu, y)"]
    
    backward["loss.backward()"]
    optimizer["optimizer.step()"]
    
    input --> get_type
    get_type --> preprocess
    preprocess --> forward
    forward --> check_type
    
    check_type -->|DETERMINISTIC| deterministic
    check_type -->|PROBABILISTIC| probabilistic
    
    deterministic --> backward
    probabilistic --> backward
    backward --> optimizer
```

**Diagram: Training Flow with Prediction Type Branching**

**Sources:** [nnsvs/bin/train.py:46-135]()

### Loss Computation by Type

**DETERMINISTIC Loss:**

```python
# train_step() in train.py
criterion = nn.MSELoss(reduction="none")  # or L1Loss
loss = criterion(pred_out_feats.masked_select(mask), 
                 out_feats.masked_select(mask)).mean()
```

**PROBABILISTIC Loss:**

```python
# train_step() in train.py
pi, sigma, mu = pred_out_feats
loss = mdn_loss(pi, sigma, mu, out_feats, reduce=False)
loss = loss.masked_select(mask_).mean()
```

**Sources:** [nnsvs/bin/train.py:63-118](), [nnsvs/mdn.py:78-154]()

### Complete Training Step

```mermaid
sequenceDiagram
    participant T as train_step()
    participant M as Model
    participant L as Loss Function
    participant O as Optimizer
    
    T->>M: prediction_type()
    M-->>T: PredictionType
    
    T->>M: preprocess_target(y)
    M-->>T: y_preprocessed
    
    T->>M: forward(x, lengths)
    M-->>T: predictions
    
    alt DETERMINISTIC
        T->>L: criterion(pred, y)
        L-->>T: mse_loss
    else PROBABILISTIC
        T->>L: mdn_loss(pi, sigma, mu, y)
        L-->>T: nll_loss
    end
    
    T->>T: Apply mask
    T->>T: loss.backward()
    T->>O: optimizer.step()
```

**Diagram: Training Step Sequence**

**Sources:** [nnsvs/bin/train.py:46-135]()

---

## Inference Integration

During inference, the generation pipeline queries `prediction_type()` to determine post-processing requirements. MDN models require extracting the most probable component, while deterministic models use outputs directly.

```mermaid
graph TB
    input["Input: linguistic features"]
    inference["pred = model.inference(x, lengths)"]
    check_type{"prediction_type?"}
    
    deterministic_path["Use pred directly"]
    probabilistic_path["pred = (mu, sigma)<br/>from most probable component"]
    
    check_dynamic{"has_dynamic_features?"}
    
    mlpg["Apply MLPG<br/>multi_stream_mlpg()"]
    denorm["Apply denormalization<br/>scaler.inverse_transform()"]
    
    output["Output features"]
    
    input --> inference
    inference --> check_type
    
    check_type -->|DETERMINISTIC| deterministic_path
    check_type -->|PROBABILISTIC| probabilistic_path
    
    deterministic_path --> denorm
    probabilistic_path --> denorm
    
    denorm --> check_dynamic
    check_dynamic -->|Yes| mlpg
    check_dynamic -->|No| output
    mlpg --> output
```

**Diagram: Inference Flow with Prediction Type Handling**

**Sources:** [nnsvs/gen.py:52-206](), [nnsvs/bin/generate.py:48-97]()

### Prediction Type Handling in Generation

**Timelag Prediction:**

```python
# predict_timelag() in gen.py
if timelag_model.prediction_type() == PredictionType.PROBABILISTIC:
    max_mu, max_sigma = timelag_model.inference(x, [x.shape[1]])
    if np.any(timelag_config.has_dynamic_features):
        # Apply MLPG with predicted variance
        pred_timelag = multi_stream_mlpg(
            max_mu, max_sigma_sq, windows, 
            stream_sizes, has_dynamic_features
        )
    else:
        pred_timelag = timelag_out_scaler.inverse_transform(max_mu)
else:
    pred_timelag = timelag_model.inference(x, [x.shape[1]])
    pred_timelag = timelag_out_scaler.inverse_transform(pred_timelag)
    if np.any(timelag_config.has_dynamic_features):
        # Apply MLPG with scaler variance
        pred_timelag = multi_stream_mlpg(
            pred_timelag, scaler.var_, windows,
            stream_sizes, has_dynamic_features
        )
```

**Sources:** [nnsvs/gen.py:146-187]()

**Duration Prediction:**

```python
# predict_duration() in gen.py
if duration_model.prediction_type() == PredictionType.PROBABILISTIC:
    max_mu, max_sigma = duration_model.inference(x, [x.shape[1]])
    # Return mean and variance for variance scaling in postprocess_duration
    return max_mu, max_sigma_sq
else:
    pred_durations = duration_model.inference(x, [x.shape[1]])
    pred_durations = duration_out_scaler.inverse_transform(pred_durations)
    # Apply MLPG if needed
    return pred_durations
```

**Sources:** [nnsvs/gen.py:284-321]()

**Acoustic Feature Prediction:**

```python
# predict_acoustic() in gen.py
if acoustic_model.prediction_type() in [
    PredictionType.PROBABILISTIC, 
    PredictionType.MULTISTREAM_HYBRID
]:
    max_mu, max_sigma = acoustic_model.inference(x, [x.shape[1]])
    if np.any(acoustic_config.has_dynamic_features):
        pred_acoustic = multi_stream_mlpg(
            max_mu, max_sigma_sq, windows,
            stream_sizes, has_dynamic_features
        )
    else:
        pred_acoustic = acoustic_out_scaler.inverse_transform(max_mu)
else:
    pred_acoustic = acoustic_model.inference(x, [x.shape[1]])
    pred_acoustic = acoustic_out_scaler.inverse_transform(pred_acoustic)
    if np.any(acoustic_config.has_dynamic_features):
        pred_acoustic = multi_stream_mlpg(
            pred_acoustic, scaler.var_, windows,
            stream_sizes, has_dynamic_features
        )
```

**Sources:** [nnsvs/gen.py:593-638]()

---

## Model Instantiation via Hydra

Models are instantiated dynamically using Hydra's `instantiate()` function, which reads configuration files specifying the model class and parameters.

```python
# Model instantiation in train.py
model = hydra.utils.instantiate(config.model.netG).to(device)
```

**Example Configuration (YAML):**

```yaml
# config.yaml
model:
  netG:
    _target_: nnsvs.model.Conv1dResnet
    in_dim: 300
    hidden_dim: 512
    out_dim: 199
    num_layers: 4
    use_mdn: false
```

The `_target_` field specifies the fully-qualified class name. Hydra resolves this to the class constructor and passes remaining fields as keyword arguments.

**Sources:** [nnsvs/train_util.py:704-710](), [nnsvs/bin/train.py:279-290]()

---

## Implementation Pattern

Models follow a consistent implementation pattern when extending `BaseModel`:

```mermaid
graph TB
    subgraph "Model Implementation Pattern"
        init["__init__()<br/>Define layers, params"]
        prediction_type["prediction_type()<br/>Return enum value"]
        forward["forward(x, lengths, y)<br/>Core computation"]
        inference["inference(x, lengths)<br/>Optional override"]
        preprocess["preprocess_target(y)<br/>Optional override"]
    end
    
    subgraph "Example: Conv1dResnet with MDN"
        init_ex["self.model = Sequential(...)<br/>self.mdn_layer = MDNLayer()"]
        type_ex["return PROBABILISTIC if use_mdn<br/>else DETERMINISTIC"]
        forward_ex["out = self.model(x)<br/>return self.mdn_layer(out)"]
        inference_ex["Get most probable mu, sigma<br/>from MDN output"]
    end
    
    init -.->|implements| init_ex
    prediction_type -.->|implements| type_ex
    forward -.->|implements| forward_ex
    inference -.->|implements| inference_ex
```

**Diagram: Model Implementation Pattern**

**Example: Conv1dResnet with Optional MDN**

```python
class Conv1dResnet(BaseModel):
    def __init__(self, in_dim, hidden_dim, out_dim, use_mdn=False, 
                 num_gaussians=8, ...):
        super().__init__()
        self.use_mdn = use_mdn
        
        # Build convolutional layers
        self.model = nn.Sequential(...)
        
        # Add MDN layer if requested
        if self.use_mdn:
            self.mdn_layer = MDNLayer(hidden_dim, out_dim, num_gaussians)
    
    def prediction_type(self):
        return (PredictionType.PROBABILISTIC if self.use_mdn 
                else PredictionType.DETERMINISTIC)
    
    def forward(self, x, lengths=None, y=None):
        out = self.model(x.transpose(1, 2)).transpose(1, 2)
        if self.use_mdn:
            return self.mdn_layer(out)  # Returns (log_pi, log_sigma, mu)
        else:
            return out  # Returns tensor
    
    def inference(self, x, lengths=None):
        if self.use_mdn:
            log_pi, log_sigma, mu = self(x, lengths)
            sigma, mu = mdn_get_most_probable_sigma_and_mu(log_pi, log_sigma, mu)
            return mu, sigma
        else:
            return self(x, lengths)
```

**Sources:** [nnsvs/model.py:56-201]()

---

## Model Registry

All model implementations are registered in `nnsvs/model.py` via the `__all__` list, making them available for import and Hydra instantiation:

```python
__all__ = [
    "ExtractFromInput",
    "FFN",
    "LSTMRNN",
    "LSTMRNNSAR",
    "MDN",
    "MDNv2",
    "RMDN",
    "Conv1dResnet",
    "Conv1dResnetMDN",
    "Conv1dResnetSAR",
    "FFConvLSTM",
    "LSTMEncoder",
    "VariancePredictor",
    "TransformerEncoder",
]
```

Models from other modules (e.g., `nnsvs.acoustic_models`, `nnsvs.diffusion`) are also available through their respective module exports.

**Sources:** [nnsvs/model.py:16-31]()

---

## Key Design Principles

### 1. Prediction Type as Contract

The `prediction_type()` method establishes a contract between models and the training/inference infrastructure. This allows the system to handle diverse architectures uniformly without hard-coding model-specific logic.

### 2. Separation of Training and Inference

The distinction between `forward()` and `inference()` allows models to:
- Use teacher forcing during training
- Apply sampling strategies during inference
- Extract most-probable predictions from probabilistic outputs
- Implement autoregressive generation

### 3. Optional Overrides

Methods like `preprocess_target()`, `inference()`, and auxiliary methods (`is_autoregressive()`, `has_residual_lf0_prediction()`) are optional, providing sensible defaults while allowing customization when needed.

### 4. Hydra Integration

Dynamic instantiation via Hydra configuration enables:
- Easy experimentation with different architectures
- Reproducible model configurations
- No code changes required to switch models

**Sources:** [nnsvs/base.py:1-158](), [nnsvs/train_util.py:704-710]()

---

## Summary

The BaseModel System provides a unified interface for all NNSVS models through:

| Component | Purpose |
|-----------|---------|
| `BaseModel` class | Abstract base defining required/optional methods |
| `PredictionType` enum | Categorizes output structure and determines loss/inference behavior |
| `forward()` method | Training-time computation |
| `inference()` method | Inference-time computation with optional custom logic |
| `prediction_type()` method | Declares model's output type |
| Dynamic instantiation | Hydra-based configuration-driven model creation |

This architecture enables the training and generation pipelines to handle deterministic, probabilistic, multi-stream, and diffusion-based models uniformly, while allowing each model type to implement custom behavior where needed.

**Sources:** [nnsvs/base.py:1-158](), [nnsvs/model.py:1-1658](), [nnsvs/train_util.py:656-785](), [nnsvs/gen.py:1-1090]()

---

# Page: Model Types Overview

# Model Types Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nnsvs/base.py](nnsvs/base.py)
- [nnsvs/bin/generate.py](nnsvs/bin/generate.py)
- [nnsvs/bin/synthesis.py](nnsvs/bin/synthesis.py)
- [nnsvs/bin/train.py](nnsvs/bin/train.py)
- [nnsvs/gen.py](nnsvs/gen.py)
- [nnsvs/mdn.py](nnsvs/mdn.py)
- [nnsvs/model.py](nnsvs/model.py)
- [nnsvs/multistream.py](nnsvs/multistream.py)
- [nnsvs/train_util.py](nnsvs/train_util.py)
- [tests/test_mdn.py](tests/test_mdn.py)

</details>



## Purpose and Scope

This page surveys the different model architecture types available in NNSVS. It covers the base neural network architectures that can be used for any prediction task in the SVS pipeline (timelag, duration, or acoustic modeling). For detailed information about specific pipeline models, see [Timelag and Duration Models](#2.3), [Acoustic Models](#2.4), [Post-filters](#2.5), and [Vocoders](#2.6). For information about the base class hierarchy and prediction type system, see [BaseModel System](#2.1).

NNSVS provides a library of reusable model architectures that inherit from `BaseModel` and can be configured via Hydra for different tasks. The models range from simple feed-forward networks to advanced architectures with mixture density networks, transformers, and shallow autoregressive structures.

---

## Model Architecture Taxonomy

The following diagram shows the complete taxonomy of model types available in NNSVS, organized by their complexity and prediction capabilities:

**Model Architecture Hierarchy**

```mermaid
graph TB
    BaseModel["BaseModel<br/>(base.py)"]
    
    subgraph Simple["Simple Deterministic Models"]
        FFN["FFN<br/>Feed-forward network"]
        Conv1dResnet["Conv1dResnet<br/>Conv1d + Resnet blocks"]
        LSTMRNN["LSTMRNN<br/>Bidirectional LSTM"]
        ExtractFromInput["ExtractFromInput<br/>Feature selector"]
    end
    
    subgraph Probabilistic["Probabilistic Models with MDN"]
        MDN["MDN<br/>FFN + MDNLayer"]
        MDNv2["MDNv2<br/>MDN + Dropout"]
        RMDN["RMDN<br/>LSTM + MDNLayer"]
        Conv1dResnetMDN["Conv1dResnetMDN<br/>Conv1dResnet + MDNLayer"]
    end
    
    subgraph Advanced["Advanced Architectures"]
        VariancePredictor["VariancePredictor<br/>Conv1d stacks + LayerNorm"]
        TransformerEncoder["TransformerEncoder<br/>Self-attention"]
        LSTMEncoder["LSTMEncoder<br/>LSTM + embedding"]
    end
    
    subgraph ShallowAR["Shallow AR Models"]
        Conv1dResnetSAR["Conv1dResnetSAR<br/>+ TrTimeInvFIRFilter"]
        LSTMRNNSAR["LSTMRNNSAR<br/>+ TrTimeInvFIRFilter"]
    end
    
    subgraph Hybrid["Hybrid Models"]
        FFConvLSTM["FFConvLSTM<br/>FFN + Conv1d + LSTM"]
    end
    
    BaseModel --> FFN
    BaseModel --> Conv1dResnet
    BaseModel --> LSTMRNN
    BaseModel --> ExtractFromInput
    BaseModel --> MDN
    BaseModel --> MDNv2
    BaseModel --> RMDN
    BaseModel --> Conv1dResnetMDN
    BaseModel --> VariancePredictor
    BaseModel --> TransformerEncoder
    BaseModel --> LSTMEncoder
    BaseModel --> FFConvLSTM
    
    Conv1dResnet --> Conv1dResnetSAR
    LSTMRNN --> LSTMRNNSAR
```

**Sources:** [nnsvs/model.py:16-31](), [nnsvs/base.py:74-158]()

---

## Prediction Type Classification

All models in NNSVS implement the `prediction_type()` method which returns one of four values from the `PredictionType` enum. This classification determines how the model's outputs are interpreted during training and inference:

**Prediction Types and Associated Models**

| Prediction Type | Description | Example Models | Use Case |
|----------------|-------------|----------------|----------|
| `DETERMINISTIC` | Single-valued output | `FFN`, `Conv1dResnet`, `LSTMRNN`, `VariancePredictor` | Standard regression tasks |
| `PROBABILISTIC` | MDN outputs (π, σ, μ) | `MDN`, `MDNv2`, `RMDN`, `Conv1dResnetMDN` | Capturing output uncertainty |
| `MULTISTREAM_HYBRID` | Mixed deterministic/probabilistic streams | Multi-stream acoustic models | Acoustic feature prediction |
| `DIFFUSION` | Diffusion model outputs | `GaussianDiffusion` + `DiffNet` | High-quality acoustic generation |

**Prediction Type Usage in Training and Inference**

```mermaid
graph LR
    subgraph Training["Training Phase"]
        Input["Input Features<br/>(B, T, D_in)"]
        ModelForward["model.forward(x, lengths)"]
        
        DetOutput["Deterministic:<br/>y (B, T, D_out)"]
        ProbOutput["Probabilistic:<br/>(π, σ, μ)"]
        
        DetLoss["MSE/L1 Loss"]
        ProbLoss["mdn_loss()"]
    end
    
    subgraph Inference["Inference Phase"]
        InfInput["Input Features"]
        ModelInference["model.inference(x, lengths)"]
        
        DetInfOutput["Deterministic:<br/>y"]
        ProbInfOutput["Probabilistic:<br/>(μ, σ)<br/>most probable"]
    end
    
    Input --> ModelForward
    ModelForward --> DetOutput
    ModelForward --> ProbOutput
    
    DetOutput --> DetLoss
    ProbOutput --> ProbLoss
    
    InfInput --> ModelInference
    ModelInference --> DetInfOutput
    ModelInference --> ProbInfOutput
```

**Sources:** [nnsvs/base.py:6-72](), [nnsvs/bin/train.py:70-125](), [nnsvs/mdn.py:78-154]()

---

## Simple Deterministic Models

### FFN (Feed-Forward Network)

The `FFN` class implements a simple multi-layer perceptron with ReLU activations and optional dropout. It is the simplest model architecture available.

**Architecture:**
- Input → Linear(hidden_dim) → ReLU → [Hidden Layers] → Linear(out_dim) → Output
- Optional sigmoid activation on output

**Configuration parameters:**
- `in_dim`: Input feature dimension
- `hidden_dim`: Hidden layer dimension
- `out_dim`: Output feature dimension
- `num_layers`: Number of hidden layers (default: 2)
- `dropout`: Dropout rate (default: 0.0)
- `last_sigmoid`: Apply sigmoid to output (default: False)

**Typical usage:** Timelag prediction, duration prediction, simple acoustic models

**Sources:** [nnsvs/model.py:287-341]()

---

### Conv1dResnet

The `Conv1dResnet` class implements a 1D convolutional network with residual blocks, inspired by the MelGAN architecture. It uses weight normalization and reflection padding.

**Architecture:**
- Input → ReflectionPad1d → WNConv1d(kernel=7) → [ResnetBlocks with dilation] → Conv1d → Output
- Residual blocks use exponentially increasing dilation: 2^0, 2^1, 2^2, ...

**Configuration parameters:**
- `in_dim`, `hidden_dim`, `out_dim`: Feature dimensions
- `num_layers`: Number of residual blocks (default: 4)
- `use_mdn`: Add MDN layer on top (default: False)
- `num_gaussians`: Number of Gaussians if MDN is used (default: 8)
- `embed_dim`: Optional phoneme embedding dimension

**Phoneme embedding support:** If `embed_dim` is specified, the model extracts phoneme one-hot vectors from input features and embeds them before processing.

**Typical usage:** Duration and acoustic modeling with good temporal modeling capability

**Sources:** [nnsvs/model.py:56-201]()

---

### LSTMRNN

The `LSTMRNN` class implements a bidirectional LSTM-based recurrent neural network.

**Architecture:**
- Input → BiLSTM → Linear(out_dim) → Output
- Supports packed sequences for efficient batch processing

**Configuration parameters:**
- `in_dim`, `hidden_dim`, `out_dim`: Feature dimensions
- `num_layers`: Number of LSTM layers (default: 1)
- `bidirectional`: Use bidirectional LSTM (default: True)
- `dropout`: LSTM dropout (default: 0.0)

**Typical usage:** Timelag and duration prediction where temporal context is important

**Sources:** [nnsvs/model.py:344-400]()

---

## Probabilistic Models with MDN

Mixture Density Networks (MDN) allow models to output probability distributions instead of single values, enabling them to capture multi-modal outputs and uncertainty.

### MDN Layer Architecture

The `MDNLayer` class outputs parameters for a mixture of Gaussians:
- **π (pi)**: Mixture weights (log probabilities)
- **σ (sigma)**: Standard deviations (log scale)
- **μ (mu)**: Means

**MDN Output Shapes:**

```mermaid
graph LR
    Input["Input<br/>(B, T, D_in)"]
    MDNLayer["MDNLayer"]
    
    LogPi["log π<br/>(B, T, G) or (B, T, G, D_out)"]
    LogSigma["log σ<br/>(B, T, G, D_out)"]
    Mu["μ<br/>(B, T, G, D_out)"]
    
    Input --> MDNLayer
    MDNLayer --> LogPi
    MDNLayer --> LogSigma
    MDNLayer --> Mu
    
    subgraph Legend
        G_["G = num_gaussians"]
        D_["D_out = output dimension"]
    end
```

**dim_wise parameter:** 
- If `dim_wise=False`: Single mixture weights for all dimensions (shape: `B, T, G`)
- If `dim_wise=True`: Separate mixture weights per dimension (shape: `B, T, G, D_out`)

**Sources:** [nnsvs/mdn.py:6-76]()

---

### MDN and MDNv2

Simple feed-forward networks with MDN output layers.

**MDN architecture:**
- Input → Linear(hidden_dim) → ReLU → [Hidden Layers] → MDNLayer → (π, σ, μ)

**MDNv2 improvements:**
- Adds dropout after each hidden layer for better regularization
- Recommended over MDN for new models

**Configuration:**
- `num_gaussians`: Number of mixture components (default: 8)
- `dim_wise`: Model each dimension independently (default: False)
- `dropout`: Dropout rate for MDNv2 (default: 0.5)

**Typical usage:** Duration prediction with variance estimation

**Sources:** [nnsvs/model.py:541-702]()

---

### RMDN (Recurrent MDN)

Combines bidirectional LSTM with MDN layer.

**Architecture:**
- Input → Linear → ReLU → BiLSTM → MDNLayer → (π, σ, μ)

**Typical usage:** Timelag prediction with uncertainty quantification

**Sources:** [nnsvs/model.py:454-539]()

---

### Conv1dResnetMDN

Combines `Conv1dResnet` with MDN output layer.

**Architecture:**
- Input → Conv1dResnet(out=hidden_dim) → ReLU → MDNLayer → (π, σ, μ)

**Note:** The `Conv1dResnet` class also supports MDN via the `use_mdn` parameter, which is the preferred approach. The `Conv1dResnetMDN` class exists for backward compatibility.

**Sources:** [nnsvs/model.py:704-772]()

---

## Advanced Architectures

### VariancePredictor

The `VariancePredictor` implements the duration/pitch predictor from FastSpeech, using stacks of 1D convolutions with layer normalization.

**Architecture:**
- Input → [Conv1d → ReLU → LayerNorm → Dropout] × num_layers → Linear/MDNLayer → Output
- Layer normalization applied over the channel dimension

**Key features:**
- Designed for duration and pitch prediction tasks
- Supports optional MDN output
- Supports phoneme embedding
- Supports input feature masking via `mask_indices` parameter

**Configuration:**
- `num_layers`: Number of conv layers (default: 5)
- `hidden_dim`: Hidden dimension (default: 256)
- `kernel_size`: Conv kernel size (default: 5)
- `mask_indices`: Indices of features to mask (e.g., for pitch prediction without pitch conditioning)

**Typical usage:** Duration prediction, F0 prediction in multi-stream models

**Sources:** [nnsvs/model.py:926-1074]()

---

### TransformerEncoder

The `TransformerEncoder` wraps NNSVS's internal Transformer implementation with attention mechanisms.

**Architecture:**
- Input → [Self-Attention + FFN] × num_layers → Output
- Supports phoneme embedding
- Relative positional encoding or absolute positional encoding

**Configuration:**
- `attention_dim`: Attention dimension
- `num_heads`: Number of attention heads
- `num_layers`: Number of transformer layers
- `use_mdn`: Add MDN layer on top (default: False)

**Typical usage:** Acoustic modeling with long-range dependencies

**Sources:** [nnsvs/model.py:1156-1276]()

---

### LSTMEncoder

A simple LSTM encoder with optional phoneme embedding, designed as a building block for more complex models.

**Architecture:**
- Input → [Phoneme Embedding] → BiLSTM → Linear → Output

**Typical usage:** Encoder component in multi-stream acoustic models

**Sources:** [nnsvs/model.py:1076-1154]()

---

## Shallow Autoregressive Models

Shallow AR models add autoregressive structure through time-invariant FIR filters applied to the output streams. During training, target features are filtered, and during inference, the predicted features are passed through inverse filters.

### Conv1dResnetSAR and LSTMRNNSAR

These models extend `Conv1dResnet` and `LSTMRNN` with shallow AR structure.

**Key differences from base models:**
1. Implement `preprocess_target(y)` to apply analysis filters during training
2. Implement custom `inference()` to apply synthesis filters
3. Require `stream_sizes` and `ar_orders` configuration

**Configuration:**
- `stream_sizes`: Dimensions of each output stream (e.g., `[180, 3, 1, 15]` for MGC, lf0, VUV, BAP)
- `ar_orders`: FIR filter orders for each stream (e.g., `[20, 200, 20, 20]`)

**FIR Filter Structure:**

```mermaid
graph TB
    subgraph Training["Training Phase"]
        TargetY["Target y<br/>(B, T, D_out)"]
        SplitStreams1["split_streams()"]
        Stream1["MGC stream"]
        Stream2["lf0 stream"]
        Stream3["VUV stream"]
        Stream4["BAP stream"]
        
        Filter1["TrTimeInvFIRFilter<br/>K=20"]
        Filter2["TrTimeInvFIRFilter<br/>K=200"]
        Filter3["TrTimeInvFIRFilter<br/>K=20"]
        Filter4["TrTimeInvFIRFilter<br/>K=20"]
        
        Concat1["Concatenate"]
        FilteredY["Filtered y"]
        
        TargetY --> SplitStreams1
        SplitStreams1 --> Stream1
        SplitStreams1 --> Stream2
        SplitStreams1 --> Stream3
        SplitStreams1 --> Stream4
        
        Stream1 --> Filter1
        Stream2 --> Filter2
        Stream3 --> Filter3
        Stream4 --> Filter4
        
        Filter1 --> Concat1
        Filter2 --> Concat1
        Filter3 --> Concat1
        Filter4 --> Concat1
        
        Concat1 --> FilteredY
    end
    
    subgraph Inference["Inference Phase"]
        PredY["Predicted y<br/>(residuals)"]
        SplitStreams2["split_streams()"]
        
        InvFilter1["Inverse IIR"]
        InvFilter2["Inverse IIR"]
        InvFilter3["Inverse IIR"]
        InvFilter4["Inverse IIR"]
        
        Concat2["Concatenate"]
        SynthY["Synthesized y"]
        
        PredY --> SplitStreams2
        SplitStreams2 --> InvFilter1
        SplitStreams2 --> InvFilter2
        SplitStreams2 --> InvFilter3
        SplitStreams2 --> InvFilter4
        
        InvFilter1 --> Concat2
        InvFilter2 --> Concat2
        InvFilter3 --> Concat2
        InvFilter4 --> Concat2
        
        Concat2 --> SynthY
    end
```

**Typical usage:** Acoustic modeling with explicit temporal structure modeling

**Sources:** [nnsvs/model.py:229-285](), [nnsvs/model.py:402-452](), [nnsvs/model.py:203-227]()

---

## Hybrid Models

### FFConvLSTM

The `FFConvLSTM` combines three types of layers: feed-forward, convolutional, and recurrent. This architecture was proposed for Sinsy and provides a good balance of local and global temporal modeling.

**Architecture:**
- Input → [Phoneme Embedding] → FFN(3 layers) → Conv1d(3 layers with BatchNorm) → BiLSTM → Linear/MDNLayer → Output

**Layer details:**
- FFN: 3 hidden layers with ReLU activation
- Conv1d: 3 layers with kernel_size=7, BatchNorm, and ReLU
- BiLSTM: Bidirectional LSTM with configurable layers

**Configuration:**
- `ff_hidden_dim`: FFN hidden dimension (default: 2048)
- `conv_hidden_dim`: Conv hidden dimension (default: 1024)
- `lstm_hidden_dim`: LSTM hidden dimension (default: 256)
- `num_lstm_layers`: Number of LSTM layers (default: 2)
- `use_mdn`: Add MDN layer (default: False)

**Typical usage:** Acoustic modeling with strong expressive power

**Sources:** [nnsvs/model.py:774-924]()

---

## Model Selection Guide

The following table provides guidance on selecting appropriate models for different tasks:

| Task | Recommended Models | Rationale |
|------|-------------------|-----------|
| **Timelag** | `MDNv2`, `RMDN` | Capture uncertainty in note onset alignment |
| **Duration** | `VariancePredictor`, `MDNv2` | FastSpeech-style works well; MDN captures variance |
| **Acoustic (simple)** | `Conv1dResnet`, `FFConvLSTM` | Good temporal modeling with reasonable complexity |
| **Acoustic (advanced)** | Multi-stream models, `TransformerEncoder` | See [Acoustic Models](#2.4) for details |
| **Quick baseline** | `FFN` | Fast to train, good for initial experiments |
| **High variance data** | Any model with `use_mdn=True` | MDN captures multi-modal distributions |

**Considerations:**

1. **Deterministic vs Probabilistic:**
   - Use deterministic models when output is well-defined (e.g., spectral features given known duration)
   - Use MDN models when inherent ambiguity exists (e.g., duration from phoneme labels)

2. **Model Complexity:**
   - Start with simpler models (`FFN`, `Conv1dResnet`) for baseline
   - Scale up to `TransformerEncoder` or `FFConvLSTM` if more capacity is needed

3. **Temporal Modeling:**
   - Use `Conv1dResnet` or `LSTMRNN` for local temporal patterns
   - Use `TransformerEncoder` for long-range dependencies
   - Use shallow AR models for explicit autoregressive structure

4. **Phoneme Embedding:**
   - Models with `embed_dim` parameter learn phoneme embeddings instead of using one-hot vectors
   - Can reduce input dimension and improve generalization

**Sources:** [nnsvs/model.py:1-1673](), [nnsvs/bin/train.py:1-343]()

---

## Model Instantiation Pattern

All models are instantiated via Hydra's `instantiate()` function using the `_target_` specification in YAML configuration files:

```yaml
# Example: Conv1dResnet with MDN
netG:
  _target_: nnsvs.model.Conv1dResnet
  in_dim: ${data.in_dim}
  hidden_dim: 256
  out_dim: ${data.out_dim}
  num_layers: 4
  use_mdn: true
  num_gaussians: 8
  dim_wise: false
```

The training loop in `train_util.py` handles models transparently based on their `prediction_type()`:

**Training dispatch by prediction type:**

```mermaid
graph TD
    Forward["model(x, lengths)"]
    GetPredType["model.prediction_type()"]
    
    IsDet{"DETERMINISTIC?"}
    IsProb{"PROBABILISTIC?"}
    
    DetOutput["y: (B, T, D_out)"]
    ProbOutput["(π, σ, μ)"]
    
    MSELoss["MSE/L1 Loss"]
    MDNLoss["mdn_loss()"]
    
    Forward --> GetPredType
    GetPredType --> IsDet
    IsDet -->|Yes| DetOutput
    IsDet -->|No| IsProb
    IsProb -->|Yes| ProbOutput
    
    DetOutput --> MSELoss
    ProbOutput --> MDNLoss
```

**Sources:** [nnsvs/train_util.py:656-785](), [nnsvs/bin/train.py:46-135]()

---

# Page: Timelag and Duration Models

# Timelag and Duration Models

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



This page documents the timelag and duration prediction models in NNSVS, which form the timing prediction stage of the singing voice synthesis pipeline. These models predict when notes should start (timelag) and how long each phoneme should last (duration) based on the musical score.

For information about acoustic feature prediction, see [Acoustic Models](#2.4). For the base model interface that all models implement, see [BaseModel System](#2.1).

## Purpose and Scope

Timelag and duration models address the fundamental timing problem in singing voice synthesis: musical scores specify note timings and phoneme identities, but actual singing deviates from the score in predictable ways. The timelag model predicts note onset adjustments, while the duration model predicts phoneme-level durations. Together with post-processing, they produce duration-modified HTS labels that reflect realistic singing timing.

## Role in the SVS Pipeline

```mermaid
graph LR
    InputLabels["HTS Labels<br/>(musical score)"]
    TimelagModel["Timelag Model<br/>predict_timelag()"]
    DurationModel["Duration Model<br/>predict_duration()"]
    PostProcess["Post-processing<br/>postprocess_duration()"]
    OutputLabels["Duration-Modified<br/>HTS Labels"]
    AcousticModel["Acoustic Model"]
    
    InputLabels --> TimelagModel
    InputLabels --> DurationModel
    TimelagModel --> PostProcess
    DurationModel --> PostProcess
    PostProcess --> OutputLabels
    OutputLabels --> AcousticModel
```

**Pipeline Position**: Timelag and duration models form Stage 1 of the synthesis pipeline

The timelag and duration models execute before the acoustic model, modifying the input label file to reflect realistic timing. The acoustic model then uses these duration-modified labels to generate spectral features.

**Sources**: [nnsvs/gen.py:52-506](), [docs/overview.rst:1-104]()

## Timelag Model Concept

```mermaid
graph TB
    subgraph "Musical Score Timing"
        ScoreNote["Note in Score<br/>Start: 1.000s"]
    end
    
    subgraph "Actual Singing Timing"
        ActualNote["Sung Note<br/>Start: 1.023s"]
    end
    
    subgraph "Timelag Model"
        Prediction["Predicted Timelag<br/>+23ms (positive lag)"]
    end
    
    ScoreNote -.->|"differs from"| ActualNote
    Prediction -->|"predicts offset"| ActualNote
```

**Timelag Definition**: A timelag represents the note onset difference between the musical score and actual singing voice

A positive timelag means the sung note starts after the score timing. A negative timelag means it starts before. Timelags are predicted in frame units (typically 5ms frames) and then converted to HTS time units (100 nanoseconds).

**Sources**: [nnsvs/gen.py:52-206](), [docs/overview.rst:12-23]()

## Duration Model Concept

The duration model predicts phoneme-level durations that respect both linguistic constraints and musical timing. Unlike timelag which operates at note-level, duration operates at phoneme-level.

| Model | Input Level | Output Level | Output Units |
|-------|-------------|--------------|--------------|
| Timelag | Note | Note | Frames (offset) |
| Duration | Phoneme | Phoneme | Frames (absolute) |

The duration model's raw predictions are normalized using variance scaling to match the note-level duration constraints derived from the timelag predictions.

**Sources**: [nnsvs/gen.py:209-321](), [nnsvs/gen.py:324-416]()

## Model Architectures

### Available Architectures

NNSVS provides multiple architecture options for timelag and duration models:

```mermaid
graph TB
    BaseModel["BaseModel<br/>prediction_type()"]
    
    Deterministic["Deterministic Models"]
    Probabilistic["Probabilistic Models<br/>(MDN-based)"]
    
    FFN["FFN<br/>Feed-forward network"]
    Conv1d["Conv1dResnet<br/>Convolutional + ResNet"]
    LSTM["LSTMRNN<br/>Bidirectional LSTM"]
    VarPred["VariancePredictor<br/>Conv1d + LayerNorm"]
    
    MDNv1["MDN<br/>FFN + MDN layer"]
    MDNv2["MDNv2<br/>FFN + Dropout + MDN"]
    RMDN["RMDN<br/>LSTM + MDN"]
    ConvMDN["Conv1dResnet<br/>use_mdn=True"]
    VarPredMDN["VariancePredictor<br/>use_mdn=True"]
    
    BaseModel --> Deterministic
    BaseModel --> Probabilistic
    
    Deterministic --> FFN
    Deterministic --> Conv1d
    Deterministic --> LSTM
    Deterministic --> VarPred
    
    Probabilistic --> MDNv1
    Probabilistic --> MDNv2
    Probabilistic --> RMDN
    Probabilistic --> ConvMDN
    Probabilistic --> VarPredMDN
```

**Architecture Categories**: Models are divided into deterministic (single-value prediction) and probabilistic (distribution prediction using MDN)

**Sources**: [nnsvs/model.py:1-1674](), [nnsvs/base.py:6-72]()

### Recommended Architectures

Based on empirical results documented in the codebase:

| Model Type | Recommended Architecture | Configuration |
|------------|-------------------------|---------------|
| Timelag | `VariancePredictor` | `use_mdn=True, num_layers=5, hidden_dim=256` |
| Duration | `VariancePredictor` | `use_mdn=True, num_layers=5, hidden_dim=256` |
| Alternative | `MDNv2` | `num_layers=3, hidden_dim=256, dropout=0.5` |

The `VariancePredictor` architecture is inspired by FastSpeech and uses stacked convolutional layers with layer normalization. It works better than `MDNv2` for the Namine Ritsu database.

**Sources**: [docs/how_to_choose_model.rst:9-26](), [nnsvs/model.py:926-1074]()

### MDN Layer Architecture

```mermaid
graph LR
    Input["Input Features<br/>(B, T, in_dim)"]
    LogPi["log_pi layer<br/>Linear(in_dim, G) or (G*D)"]
    LogSigma["log_sigma layer<br/>Linear(in_dim, G*D)"]
    Mu["mu layer<br/>Linear(in_dim, G*D)"]
    
    Output["MDN Parameters<br/>log_pi, log_sigma, mu"]
    
    Input --> LogPi
    Input --> LogSigma
    Input --> Mu
    
    LogPi --> Output
    LogSigma --> Output
    Mu --> Output
```

**MDN Parameters**: `G` = num_gaussians, `D` = out_dim, `B` = batch size, `T` = time steps

The MDN layer outputs parameters for a Mixture of Gaussians distribution. During training, these parameters are used with `mdn_loss`. During inference, `mdn_get_most_probable_sigma_and_mu` selects the most likely Gaussian component.

**Sources**: [nnsvs/mdn.py:6-76](), [nnsvs/mdn.py:78-154](), [nnsvs/mdn.py:167-212]()

## Input and Output Features

### Feature Extraction Pipeline

```mermaid
graph TB
    HTSLabels["HTS Label File<br/>Full-context labels"]
    BinaryDict["binary_dict<br/>Question file"]
    NumericDict["numeric_dict<br/>Question file"]
    
    LingFeats["Linguistic Features<br/>fe.linguistic_features()"]
    F0Cond["F0 Conditioning<br/>MIDI to log-Hz"]
    
    InScaler["Input Scaler<br/>MinMaxScaler"]
    NormFeats["Normalized Features<br/>Input to model"]
    
    HTSLabels --> LingFeats
    BinaryDict --> LingFeats
    NumericDict --> LingFeats
    
    LingFeats --> F0Cond
    F0Cond --> InScaler
    InScaler --> NormFeats
```

**Feature Extraction**: Uses nnmnkwii.frontend.merlin to convert HTS labels to numerical features

**Sources**: [nnsvs/gen.py:106-141](), [nnsvs/gen.py:247-279]()

### Timelag Features

**Input Features** (extracted at note-level):
- Musical/linguistic context from HTS labels
- Phoneme identity (one-hot or embedded)
- Note pitch (converted to log-F0 if `log_f0_conditioning=True`)
- Position information
- Normalized using `MinMaxScaler`

**Output Features**:
- Single dimension: timelag in frames (can include dynamic features if configured)
- Normalized using `StandardScaler`
- Clipped to allowed range during inference: `[-20, 20]` for notes, `[-40, 40]` for rests

**Sources**: [nnsvs/gen.py:106-141]()

### Duration Features

**Input Features** (extracted at phoneme-level):
- Musical/linguistic context from HTS labels
- Similar to timelag but at phoneme resolution
- Normalized using `MinMaxScaler`

**Output Features**:
- Single dimension: phoneme duration in frames
- Normalized using `StandardScaler`
- Enforced to be positive: `pred_durations[pred_durations <= 0] = 1`

**Sources**: [nnsvs/gen.py:247-321]()

## Training Process

### Training Configuration

Training for timelag and duration models is handled by `nnsvs.bin.train.py`:

```mermaid
graph TB
    Config["Hydra Config<br/>conf/train/timelag or duration"]
    
    ModelConfig["Model Config<br/>model/timelag_mdn.yaml"]
    DataConfig["Data Config<br/>data/myconfig.yaml"]
    TrainConfig["Train Config<br/>train/myconfig.yaml"]
    
    Setup["setup()<br/>nnsvs.train_util"]
    TrainLoop["train_loop()"]
    
    Model["Instantiated Model"]
    DataLoaders["DataLoaders"]
    Optimizer["Optimizer<br/>(Adam, etc)"]
    Scheduler["LR Scheduler"]
    
    Config --> ModelConfig
    Config --> DataConfig
    Config --> TrainConfig
    
    ModelConfig --> Setup
    DataConfig --> Setup
    TrainConfig --> Setup
    
    Setup --> Model
    Setup --> DataLoaders
    Setup --> Optimizer
    Setup --> Scheduler
    
    Model --> TrainLoop
    DataLoaders --> TrainLoop
    Optimizer --> TrainLoop
    Scheduler --> TrainLoop
```

**Training Entry Point**: `nnsvs-train` CLI command or `nnsvs.bin.train.my_app()`

**Sources**: [nnsvs/bin/train.py:263-342](), [nnsvs/train_util.py:656-785]()

### Loss Functions

The loss function depends on the model's prediction type:

| Prediction Type | Loss Function | Implementation |
|----------------|---------------|----------------|
| `DETERMINISTIC` | MSE or L1 Loss | `nn.MSELoss()` or `nn.L1Loss()` |
| `PROBABILISTIC` | MDN Loss | `mdn_loss(pi, sigma, mu, target)` |

```mermaid
graph TB
    Forward["model(x, lengths)"]
    
    PredType{"prediction_type()"}
    
    DetPath["Deterministic<br/>pred_out_feats"]
    ProbPath["Probabilistic<br/>(log_pi, log_sigma, mu)"]
    
    MSELoss["MSE/L1 Loss<br/>criterion(pred, target)"]
    MDNLoss["MDN Loss<br/>mdn_loss(pi, sigma, mu, target)"]
    
    Backward["loss.backward()"]
    
    Forward --> PredType
    PredType -->|"DETERMINISTIC"| DetPath
    PredType -->|"PROBABILISTIC"| ProbPath
    
    DetPath --> MSELoss
    ProbPath --> MDNLoss
    
    MSELoss --> Backward
    MDNLoss --> Backward
```

**MDN Loss**: Negative log-likelihood of target given Mixture of Gaussians parameters

**Sources**: [nnsvs/bin/train.py:46-136](), [nnsvs/mdn.py:78-154]()

### Training Loop Structure

The training loop in `train_loop()` performs the following steps per epoch:

1. **Training Phase**: Iterate over training batches
   - Sort by length (required for PackedSequence in LSTM models)
   - Forward pass with model
   - Compute loss (deterministic or MDN)
   - Backward pass and optimizer step
   - Log metrics to TensorBoard/MLflow

2. **Validation Phase**: Iterate over dev batches
   - No gradient computation
   - Compute validation loss and distortions
   - Save best checkpoint if loss improved

3. **Scheduler Step**: Update learning rate

**Sources**: [nnsvs/bin/train.py:138-260]()

## Inference Pipeline

### Timelag Prediction

```mermaid
graph TB
    Labels["HTS Labels<br/>(original timing)"]
    NoteLevel["Extract Note-level<br/>get_note_indices()"]
    Features["Musical Features<br/>fe.linguistic_features()"]
    F0Adjust["F0 Conditioning<br/>MIDI → log-Hz"]
    Normalize["Normalize<br/>timelag_in_scaler"]
    
    ModelInf["Model Inference"]
    DetInf["Deterministic<br/>model.inference(x)"]
    MDNInf["MDN<br/>mdn_get_most_probable_sigma_and_mu()"]
    
    Denorm["Denormalize<br/>timelag_out_scaler"]
    MLPG["MLPG (if dynamic)<br/>multi_stream_mlpg()"]
    Round["Round to integer frames"]
    Clip["Clip to allowed range"]
    Convert["Convert frames → HTS units"]
    
    Output["Predicted Timelags<br/>(100ns units)"]
    
    Labels --> NoteLevel
    NoteLevel --> Features
    Features --> F0Adjust
    F0Adjust --> Normalize
    Normalize --> ModelInf
    
    ModelInf --> DetInf
    ModelInf --> MDNInf
    
    DetInf --> Denorm
    MDNInf --> Denorm
    
    Denorm --> MLPG
    MLPG --> Round
    Round --> Clip
    Clip --> Convert
    Convert --> Output
```

**Key Functions**: `predict_timelag()` in [nnsvs/gen.py:52-206]()

**Note-level Processing**: Timelag operates on notes, not phonemes, so `get_note_indices()` extracts note boundaries from the full HTS label file.

**Sources**: [nnsvs/gen.py:52-206](), [nnsvs/io/hts.py]()

### Duration Prediction

```mermaid
graph TB
    Labels["HTS Labels<br/>(original timing)"]
    Features["Phoneme-level Features<br/>fe.linguistic_features()"]
    F0Adjust["F0 Conditioning"]
    Normalize["Normalize<br/>duration_in_scaler"]
    
    ModelInf["Model Inference"]
    DetInf["Deterministic<br/>model.inference(x)"]
    MDNInf["MDN<br/>Returns (mu, sigma_sq)"]
    
    Denorm["Denormalize"]
    MLPG["MLPG (if dynamic)"]
    Enforce["Enforce positive<br/>durations[durations ≤ 0] = 1"]
    Round["Round to integers"]
    
    Output["Predicted Durations<br/>(frames)"]
    
    Labels --> Features
    Features --> F0Adjust
    F0Adjust --> Normalize
    Normalize --> ModelInf
    
    ModelInf --> DetInf
    ModelInf --> MDNInf
    
    DetInf --> Denorm
    MDNInf --> Denorm
    
    Denorm --> MLPG
    MLPG --> Enforce
    Enforce --> Round
    Round --> Output
```

**Key Functions**: `predict_duration()` in [nnsvs/gen.py:209-321]()

**MDN Duration Output**: For MDN models, returns `(max_mu, max_sigma_sq)` tuple, which is used in variance scaling during post-processing.

**Sources**: [nnsvs/gen.py:209-321]()

### Unified Timing Prediction

The `predict_timing()` function combines timelag and duration prediction with post-processing:

```mermaid
graph TB
    Input["HTS Labels"]
    
    Timelag["predict_timelag()<br/>Note-level offsets"]
    Duration["predict_duration()<br/>Phoneme-level durations"]
    
    PostProc["postprocess_duration()<br/>Variance scaling"]
    
    Output["Duration-Modified Labels<br/>Ready for acoustic model"]
    
    Input --> Timelag
    Input --> Duration
    
    Timelag --> PostProc
    Duration --> PostProc
    
    PostProc --> Output
```

**Single-call Interface**: `predict_timing()` provides a convenient single-call interface combining all timing prediction steps.

**Sources**: [nnsvs/gen.py:419-506]()

## Post-processing: Duration Normalization

### Variance Scaling Algorithm

The `postprocess_duration()` function performs sophisticated duration normalization that accounts for both timelag constraints and duration model predictions:

```mermaid
graph TB
    Inputs["Inputs:<br/>labels, durations, timelag"]
    
    Loop["For each note"]
    ComputeL["Compute L<br/>(original note duration)"]
    ComputeLHat["Compute L_hat<br/>L - (lag[i-1] - lag[i])"]
    
    CheckMDN{"MDN model?"}
    
    VarianceScale["Variance Scaling<br/>d_norm = μ + ρ·σ²<br/>where ρ = (L_hat - Σμ) / Σσ²"]
    UniformScale["Uniform Scaling<br/>d_norm = L_hat · d / Σd"]
    
    CheckNeg{"d_norm ≤ 0?"}
    Fallback["Fallback to<br/>uniform scaling"]
    
    Round["Round and enforce<br/>d_norm ≥ 1"]
    SetDur["Set phoneme durations<br/>in output labels"]
    
    Inputs --> Loop
    Loop --> ComputeL
    ComputeL --> ComputeLHat
    ComputeLHat --> CheckMDN
    
    CheckMDN -->|"Yes (μ, σ²)"| VarianceScale
    CheckMDN -->|"No"| UniformScale
    
    VarianceScale --> CheckNeg
    CheckNeg -->|"Yes"| Fallback
    CheckNeg -->|"No"| Round
    
    UniformScale --> Round
    Fallback --> Round
    Round --> SetDur
```

**Variance Scaling Formula** (for MDN models):
- `ρ = (L_hat - Σμ) / Σσ²` (equation 17 from the paper)
- `d_norm = μ + ρ · σ²` (equation 16 from the paper)

This scales phoneme durations based on their predicted variance, allowing more flexible durations for phonemes with higher uncertainty.

**Sources**: [nnsvs/gen.py:324-416]()

### Note Duration Adjustment

The note-level duration is adjusted based on timelag predictions:

**Equation**: `L_hat = L - (lag[i-1] - lag[i]) / frame_shift`

Where:
- `L` = original note duration from score
- `lag[i-1]` = timelag at current note
- `lag[i]` = timelag at next note (0 for last note)
- `frame_shift` = HTS frame shift (e.g., 50000 for 5ms frames)

This ensures that phoneme durations within each note sum to the adjusted note duration that accounts for timelag offsets.

**Sources**: [nnsvs/gen.py:351-360]()

## Integration with Synthesis Pipeline

### Stage-by-Stage Execution

In recipe workflows, timelag and duration models are executed as follows:

| Stage | Script | Function | Output |
|-------|--------|----------|--------|
| 2 | `nnsvs-train` | Train timelag model | `exp/{spk}/timelag_{model}/` |
| 3 | `nnsvs-train` | Train duration model | `exp/{spk}/duration_{model}/` |
| 5 | `nnsvs-synthesis` | `predict_timing()` | Duration-modified labels |
| 5 | `nnsvs-synthesis` | `predict_acoustic()` | Uses modified labels |

**Sources**: [docs/recipes.rst:185-253](), [nnsvs/bin/synthesis.py:1-207]()

### SPSVS Interface

The SPSVS class provides a high-level interface for using timelag and duration models:

```python
# From SPSVS.svs() method
duration_modified_labels = predict_timing(
    device=device,
    labels=labels,
    binary_dict=binary_dict,
    numeric_dict=numeric_dict,
    timelag_model=self.timelag_model,
    timelag_config=self.timelag_config,
    timelag_in_scaler=self.timelag_in_scaler,
    timelag_out_scaler=self.timelag_out_scaler,
    duration_model=self.duration_model,
    duration_config=self.duration_config,
    duration_in_scaler=self.duration_in_scaler,
    duration_out_scaler=self.duration_out_scaler,
    # ... additional parameters
)
```

The SPSVS class loads all necessary models and scalers from a packed model directory and provides the `svs()` method for complete synthesis.

**Sources**: [nnsvs/svs.py]()

## Configuration Reference

### Model Configuration Structure

Model configurations are stored as YAML files following Hydra's instantiation pattern:

```yaml
# Example: conf/train/timelag/model/timelag_mdn.yaml
netG:
  _target_: nnsvs.model.MDNv2
  in_dim: 300          # Set by training script
  out_dim: 1           # Timelag: 1, Duration: 1
  hidden_dim: 256
  num_layers: 3
  dropout: 0.5
  num_gaussians: 8
  dim_wise: False
```

**Required Parameters**:
- `_target_`: Fully qualified class name
- `in_dim`: Input feature dimension (determined by question file)
- `out_dim`: Output feature dimension (1 for timelag/duration)
- Architecture-specific parameters (e.g., `hidden_dim`, `num_layers`)

**Sources**: Recipe configuration files in `recipes/*/conf/train/`

### Data Configuration

```yaml
# Example: conf/train/timelag/data/myconfig.yaml
batch_size: 8
batch_max_frames: 10000  # Dynamic batching
filter_long_segments: true
filter_num_frames: 6000
pin_memory: true
num_workers: 2

train_no_dev:
  in_dir: dump/{spk}/norm/train_no_dev/in_timelag
  out_dir: dump/{spk}/norm/train_no_dev/out_timelag

dev:
  in_dir: dump/{spk}/norm/dev/in_timelag
  out_dir: dump/{spk}/norm/dev/out_timelag
```

**Dynamic Batching**: `batch_max_frames` enables automatic batch size adjustment to fit GPU memory efficiently.

**Sources**: [nnsvs/train_util.py:399-520](), [docs/update_guide.rst:37-46]()

### Training Configuration

```yaml
# Example: conf/train/timelag/train/myconfig.yaml
nepochs: 50
feats_criterion: mse  # or l1
stream_wise_loss: false
checkpoint_epoch_interval: 10
use_amp: false        # Mixed precision training
max_train_steps: -1   # -1 = use nepochs

optim:
  optimizer:
    name: Adam
    params:
      lr: 0.001
  lr_scheduler:
    name: StepLR
    params:
      step_size: 50
      gamma: 0.5
```

**Training Duration**: For timelag/duration models, 50 epochs is typically sufficient. MDN-based models may benefit from more epochs (100-200).

**Sources**: [docs/tips.rst:69-73](), [docs/update_guide.rst:109-115]()

---

# Page: Acoustic Models

# Acoustic Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nnsvs/acoustic_models/__init__.py](nnsvs/acoustic_models/__init__.py)
- [nnsvs/acoustic_models/multistream.py](nnsvs/acoustic_models/multistream.py)
- [nnsvs/acoustic_models/sinsy.py](nnsvs/acoustic_models/sinsy.py)
- [nnsvs/acoustic_models/tacotron_f0.py](nnsvs/acoustic_models/tacotron_f0.py)
- [nnsvs/acoustic_models/util.py](nnsvs/acoustic_models/util.py)
- [nnsvs/base.py](nnsvs/base.py)
- [nnsvs/bin/generate.py](nnsvs/bin/generate.py)
- [nnsvs/bin/synthesis.py](nnsvs/bin/synthesis.py)
- [nnsvs/bin/train.py](nnsvs/bin/train.py)
- [nnsvs/bin/train_acoustic.py](nnsvs/bin/train_acoustic.py)
- [nnsvs/diffsinger/denoiser.py](nnsvs/diffsinger/denoiser.py)
- [nnsvs/diffsinger/diffusion.py](nnsvs/diffsinger/diffusion.py)
- [nnsvs/gen.py](nnsvs/gen.py)
- [nnsvs/layers/__init__.py](nnsvs/layers/__init__.py)
- [nnsvs/layers/conv.py](nnsvs/layers/conv.py)
- [nnsvs/mdn.py](nnsvs/mdn.py)
- [nnsvs/model.py](nnsvs/model.py)
- [nnsvs/multistream.py](nnsvs/multistream.py)
- [nnsvs/train_util.py](nnsvs/train_util.py)
- [tests/test_acoustic_models.py](tests/test_acoustic_models.py)
- [tests/test_diffusion.py](tests/test_diffusion.py)
- [tests/test_mdn.py](tests/test_mdn.py)
- [tests/test_model.py](tests/test_model.py)
- [tests/test_model_configs.py](tests/test_model_configs.py)
- [tests/util.py](tests/util.py)

</details>



## Purpose and Scope

This document describes acoustic models in NNSVS, which predict acoustic features (spectral parameters, F0, voicing, etc.) from musical and linguistic context. Acoustic models are the core of the synthesis pipeline, producing the features that are subsequently vocoded into audio waveforms.

For information about timelag and duration models, see [Timelag and Duration Models](#2.3). For post-filter models that refine acoustic features, see [Post-filters](#2.5). For the complete synthesis pipeline, see [Generation Pipeline](#5.1).

---

## Overview

Acoustic models in NNSVS map linguistic/musical features to acoustic features. The system supports three main categories:

1. **Single-stream models**: Predict all acoustic features as a single concatenated vector
2. **Multi-stream models**: Predict different acoustic feature streams (MGC, F0, VUV, BAP or mel-spectrogram) with conditional dependencies
3. **Diffusion models**: Use denoising diffusion probabilistic models for acoustic feature generation

All acoustic models inherit from `BaseModel` and implement the standard forward/inference interface defined in [nnsvs/base.py:74-158]().

**Model Type Distribution**

```mermaid
graph TB
    BaseModel["BaseModel<br/>(base.py)"]
    
    subgraph "Single-Stream"
        FFN["FFN"]
        LSTM["LSTMRNN"]
        Conv1d["Conv1dResnet"]
        VP["VariancePredictor"]
        Trans["TransformerEncoder"]
    end
    
    subgraph "Multi-Stream Parametric"
        MS1["MultistreamSeparateF0<br/>ParametricModel"]
        NPSS["NPSSMultistream<br/>ParametricModel"]
        NPSSMDN["NPSSMDNMultistream<br/>ParametricModel"]
    end
    
    subgraph "Multi-Stream Mel"
        MSMel["MultistreamSeparateF0<br/>MelModel"]
        MDNMel["MDNMultistreamSeparateF0<br/>MelModel"]
    end
    
    subgraph "Diffusion"
        GD["GaussianDiffusion"]
        DN["DiffNet (denoiser)"]
    end
    
    BaseModel --> FFN
    BaseModel --> LSTM
    BaseModel --> Conv1d
    BaseModel --> VP
    BaseModel --> Trans
    BaseModel --> MS1
    BaseModel --> NPSS
    BaseModel --> NPSSMDN
    BaseModel --> MSMel
    BaseModel --> MDNMel
    BaseModel --> GD
    
    GD --> DN
    
    style BaseModel fill:#f9f9f9
```

Sources: [nnsvs/model.py:1-1700](), [nnsvs/acoustic_models/multistream.py:1-600](), [nnsvs/diffsinger/diffusion.py:54-270]()

---

## Prediction Types

Acoustic models in NNSVS use the `PredictionType` enum to indicate their output characteristics. This affects loss computation and inference behavior.

**PredictionType Enum**

| Type | Description | Training Output | Inference Output | Loss Function |
|------|-------------|-----------------|------------------|---------------|
| `DETERMINISTIC` | Single-valued prediction | `(B, T, D_out)` | `(B, T, D_out)` | MSE or L1 |
| `PROBABILISTIC` | MDN-based prediction | `(log_pi, log_sigma, mu)` | `(mu, sigma)` | MDN loss (negative log-likelihood) |
| `MULTISTREAM_HYBRID` | Per-stream predictions (mixed MDN/deterministic) | List of stream outputs | `(B, T, D_out)` concatenated | Per-stream losses |
| `DIFFUSION` | Diffusion model | `(noise, x_recon)` | `(B, T, D_out)` | Noise reconstruction loss |

```mermaid
graph LR
    subgraph "Training"
        Input["x: (B,T,D_in)"]
        Target["y: (B,T,D_out)"]
    end
    
    subgraph "Model Forward"
        Det["DETERMINISTIC<br/>forward(x)"]
        Prob["PROBABILISTIC<br/>forward(x)"]
        Hybrid["MULTISTREAM_HYBRID<br/>forward(x,y)"]
        Diff["DIFFUSION<br/>forward(x,y)"]
    end
    
    subgraph "Training Output"
        DetOut["y_pred: (B,T,D)"]
        ProbOut["(pi,sigma,mu)"]
        HybridOut["[stream1,stream2,...]"]
        DiffOut["(noise,x_recon)"]
    end
    
    subgraph "Loss Computation"
        DetLoss["MSELoss or L1Loss"]
        ProbLoss["mdn_loss"]
        HybridLoss["Per-stream losses"]
        DiffLoss["MSE(noise,x_recon)"]
    end
    
    Input --> Det
    Input --> Prob
    Input --> Hybrid
    Input --> Diff
    Target --> Hybrid
    Target --> Diff
    
    Det --> DetOut
    Prob --> ProbOut
    Hybrid --> HybridOut
    Diff --> DiffOut
    
    DetOut --> DetLoss
    ProbOut --> ProbLoss
    HybridOut --> HybridLoss
    DiffOut --> DiffLoss
```

Sources: [nnsvs/base.py:6-72](), [nnsvs/bin/train_acoustic.py:33-200]()

---

## Single-Stream Models

Single-stream models predict all acoustic features as a single concatenated output vector. These are the simplest model architectures and are suitable for both timelag/duration and acoustic modeling.

### Available Architectures

**Feed-Forward Network (FFN)**

The simplest architecture with stacked linear layers and ReLU activations. Defined in [nnsvs/model.py:287-341]().

```python
# Configuration
FFN(
    in_dim=300,      # Linguistic features
    hidden_dim=512,  # Hidden layer size
    out_dim=199,     # MGC(180) + LF0(3) + VUV(1) + BAP(15)
    num_layers=3,
    dropout=0.5
)
```

**Conv1dResnet**

Combines 1D convolution with residual blocks, inspired by MelGAN. Defined in [nnsvs/model.py:56-201]().

- Supports optional MDN output layer via `use_mdn=True`
- Supports optional phoneme embedding via `embed_dim` parameter
- Uses reflection padding and weight normalization

**LSTMRNN**

Bidirectional LSTM with configurable depth. Defined in [nnsvs/model.py:344-400]().

```python
LSTMRNN(
    in_dim=300,
    hidden_dim=256,
    out_dim=199,
    num_layers=2,
    bidirectional=True,
    dropout=0.1
)
```

**VariancePredictor**

Stack of Conv1d layers with LayerNorm, from FastSpeech. Defined in [nnsvs/model.py:926-1074]().

- Particularly effective for F0 and duration prediction
- Supports optional MDN output
- Supports input feature masking via `mask_indices`

**TransformerEncoder**

Self-attention based encoder. Defined in [nnsvs/model.py:1158-1233]().

- Uses multi-head attention
- Supports positional encoding
- More parameter-efficient than LSTM for long sequences

Sources: [nnsvs/model.py:16-31](), [tests/test_model.py:1-200]()

---

## Multi-Stream Models

Multi-stream models predict different acoustic feature streams separately with explicit conditional dependencies. This design is motivated by the acoustic production process where F0 influences spectral and aperiodic components.

### Conditional Dependency Patterns

**MultistreamSeparateF0ParametricModel**

For WORLD parametric features: `[MGC, LF0, VUV, BAP]`

Conditional dependency (defined in [nnsvs/acoustic_models/multistream.py:16-172]()):
```
p(MGC, LF0, VUV, BAP | C) = p(LF0|C) × p(MGC|LF0,C) × p(BAP|LF0,C) × p(VUV|LF0,C)
```

Architecture components:
- `encoder`: Optional shared encoder (e.g., LSTM)
- `lf0_model`: Predicts continuous log-F0
- `mgc_model`: Predicts mel-cepstral coefficients conditioned on LF0
- `bap_model`: Predicts band aperiodicity conditioned on LF0
- `vuv_model`: Predicts voice/unvoiced conditioned on LF0

**NPSSMultistreamParametricModel**

NPSS-inspired architecture (defined in [nnsvs/acoustic_models/multistream.py:174-384]()):
```
p(MGC, LF0, VUV, BAP | C) = p(LF0|C) × p(MGC|LF0,C) × p(BAP|LF0,C) × p(VUV|LF0,BAP,C)
```

Key difference: VUV prediction can optionally condition on MGC and/or BAP features via:
- `vuv_model_mgc_conditioning`
- `vuv_model_bap_conditioning`
- `vuv_model_bap0_conditioning` (use only 0-th BAP coefficient)
- `vuv_model_lf0_conditioning`

**Multi-Stream Architecture Flow**

```mermaid
graph TB
    Input["Linguistic Features<br/>(B,T,D_in)"]
    
    subgraph "Encoder (Optional)"
        Enc["Shared Encoder<br/>e.g., LSTMEncoder"]
    end
    
    subgraph "F0 Prediction"
        LF0["lf0_model<br/>(residual F0)"]
        LF0Out["LF0: (B,T,1)"]
    end
    
    subgraph "Spectral Stream"
        MGCIn["concat[encoder_out, lf0]"]
        MGC["mgc_model"]
        MGCOut["MGC: (B,T,60)"]
    end
    
    subgraph "Aperiodic Stream"
        BAPIn["concat[encoder_out, lf0]"]
        BAP["bap_model"]
        BAPOut["BAP: (B,T,5)"]
    end
    
    subgraph "Voicing Stream"
        VUVIn["concat[encoder_out, lf0, bap]"]
        VUV["vuv_model"]
        VUVOut["VUV: (B,T,1)"]
    end
    
    Output["Concatenate<br/>[MGC,LF0,VUV,BAP]<br/>(B,T,67)"]
    
    Input --> Enc
    Input --> LF0
    LF0 --> LF0Out
    
    Enc --> MGCIn
    LF0Out --> MGCIn
    MGCIn --> MGC
    MGC --> MGCOut
    
    Enc --> BAPIn
    LF0Out --> BAPIn
    BAPIn --> BAP
    BAP --> BAPOut
    
    Enc --> VUVIn
    LF0Out --> VUVIn
    BAPOut --> VUVIn
    VUVIn --> VUV
    VUV --> VUVOut
    
    MGCOut --> Output
    LF0Out --> Output
    VUVOut --> Output
    BAPOut --> Output
```

Sources: [nnsvs/acoustic_models/multistream.py:1-600](), [tests/test_acoustic_models.py:223-366]()

### MDN-based Multi-Stream Models

**NPSSMDNMultistreamParametricModel**

Combines multi-stream architecture with mixture density networks for probabilistic prediction. Defined in [nnsvs/acoustic_models/multistream.py:386-580]().

Each stream can independently be:
- **Deterministic**: Standard neural network output
- **Probabilistic (MDN)**: Output mixture parameters `(log_pi, log_sigma, mu)`
- **Diffusion**: Denoising diffusion model (experimental)

Example configuration:
```python
NPSSMDNMultistreamParametricModel(
    in_dim=300,
    out_dim=67,
    stream_sizes=[60, 1, 1, 5],  # MGC, LF0, VUV, BAP
    lf0_model=ResF0VariancePredictor(...),
    mgc_model=MDN(in_dim=301, out_dim=60, num_gaussians=8, dim_wise=True),
    bap_model=MDN(in_dim=301, out_dim=5, num_gaussians=8, dim_wise=True),
    vuv_model=FFN(in_dim=306, out_dim=1)  # Deterministic
)
```

During training, each stream's loss is computed according to its prediction type. During inference, MDN streams return the most probable mixture component.

Sources: [nnsvs/acoustic_models/multistream.py:386-580](), [tests/test_acoustic_models.py:229-298]()

### Mel-Spectrogram Models

**MultistreamSeparateF0MelModel** and **MDNMultistreamSeparateF0MelModel**

Similar architecture for mel-spectrogram features: `[Mel, LF0, VUV]`. Defined in [nnsvs/acoustic_models/multistream.py:582-900]().

Stream sizes typically: `[80, 1, 1]` for 80-dimensional mel-spectrogram.

Conditional dependency:
```
p(Mel, LF0, VUV | C) = p(LF0|C) × p(Mel|LF0,C) × p(VUV|LF0,Mel,C)
```

Configuration options:
- `vuv_model_lf0_conditioning`: Condition VUV on LF0
- `vuv_model_mel_conditioning`: Condition VUV on mel-spectrogram

Sources: [nnsvs/acoustic_models/multistream.py:582-900](), [tests/test_acoustic_models.py:128-180]()

---

## Residual F0 Prediction

Residual F0 prediction improves pitch accuracy by modeling the difference between score F0 and sung F0, rather than predicting absolute F0. This technique is described in the Sinsy paper.

### Mechanism

The residual F0 approach:

1. Extract normalized log-F0 from input musical score: `lf0_score`
2. Predict a residual term: `lf0_residual`
3. Combine in denormalized space: `lf0_pred = lf0_score + lf0_residual`
4. Apply `tanh` constraint to prevent unbounded residuals

**Residual F0 Prediction Flow**

```mermaid
graph LR
    Input["Input Features"]
    ScoreLF0["Extract lf0_score<br/>from input"]
    
    subgraph "Model Prediction"
        Model["ResF0 Model"]
        Residual["lf0_residual<br/>(constrained by tanh)"]
    end
    
    subgraph "Denormalized Domain"
        Denorm1["Denormalize lf0_score"]
        Denorm2["lf0_score_denorm<br/>+ lf0_residual"]
        Combine["lf0_pred_denorm"]
    end
    
    subgraph "Normalized Output"
        Norm["Normalize<br/>lf0_pred"]
        Output["Predicted LF0"]
    end
    
    Input --> ScoreLF0
    Input --> Model
    Model --> Residual
    
    ScoreLF0 --> Denorm1
    Denorm1 --> Denorm2
    Residual --> Denorm2
    Denorm2 --> Combine
    Combine --> Norm
    Norm --> Output
```

Implementation is in [nnsvs/acoustic_models/util.py:8-58](). The constraint equation:

```python
max_lf0_ratio = residual_f0_max_cent * np.log(2) / 1200
lf0_residual = max_lf0_ratio * torch.tanh(lf0_residual)
```

where `residual_f0_max_cent` (default 600) limits the residual to ±600 cents (±6 semitones).

### Residual F0 Model Variants

All residual F0 models are defined in [nnsvs/acoustic_models/__init__.py:53-400]().

**ResF0Conv1dResnet**

Conv1d + Resnet backbone with residual F0 prediction. Supports:
- Optional MDN via `use_mdn=True`
- Optional phoneme embedding via `embed_dim`

**ResF0VariancePredictor**

VariancePredictor (FastSpeech-style) with residual F0 prediction.

**ResF0TransformerEncoder**

Transformer encoder with residual F0 prediction.

**ResSkipF0FFConvLSTM**

Full Sinsy acoustic model architecture (FFN + Conv + LSTM) with:
- Residual F0 prediction
- Skip connections
- Optional MDN output

Defined in [nnsvs/acoustic_models/sinsy.py:14-280]().

### Pitch Regularization

During training, residual F0 models can use L1 regularization on `lf0_residual` to encourage smaller residuals:

```python
loss_pitch = (pitch_reg_weight * lf0_residual.abs()).mean()
loss_total = loss_feats + loss_pitch
```

This is configured via `pitch_reg_weight` in training config. See [nnsvs/bin/train_acoustic.py:175-195]().

Sources: [nnsvs/acoustic_models/util.py:8-58](), [nnsvs/acoustic_models/__init__.py:53-400](), [nnsvs/bin/train_acoustic.py:175-195]()

---

## Diffusion-Based Acoustic Models

NNSVS supports denoising diffusion probabilistic models (DDPMs) for acoustic feature generation, inspired by DiffSinger.

### GaussianDiffusion Architecture

The `GaussianDiffusion` class ([nnsvs/diffsinger/diffusion.py:54-270]()) wraps a denoiser network and implements the diffusion process.

**Key Components**

| Component | Description | Parameters |
|-----------|-------------|------------|
| `encoder` | Optional encoder for conditioning features | e.g., `LSTMEncoder` |
| `denoise_fn` | Denoiser network (usually `DiffNet`) | Takes `(x_t, t, cond)` |
| `K_step` | Number of diffusion timesteps | Default: 100 |
| `schedule_type` | Beta schedule | `"linear"` or `"cosine"` |
| `norm_scale` | Normalization scale for input features | Default: 10 |

**Training Process**

```mermaid
graph TB
    subgraph "Training Forward"
        X0["x_0: target features<br/>(normalized to [-1,1])"]
        T["t: random timestep<br/>uniform[0,K_step]"]
        Noise["epsilon ~ N(0,I)"]
        
        AddNoise["x_t = sqrt(alpha_t)*x_0<br/>+ sqrt(1-alpha_t)*epsilon"]
        
        Cond["cond = encoder(input)"]
        Denoise["denoise_fn(x_t, t, cond)"]
        PredNoise["epsilon_pred"]
        
        Loss["MSE(epsilon, epsilon_pred)"]
    end
    
    X0 --> AddNoise
    Noise --> AddNoise
    T --> AddNoise
    AddNoise --> Denoise
    Cond --> Denoise
    T --> Denoise
    Denoise --> PredNoise
    
    Noise --> Loss
    PredNoise --> Loss
```

**Inference Process**

At inference, the model performs iterative denoising starting from Gaussian noise:

```python
# Start from noise
x_t = torch.randn(B, T, D_out)

# Iteratively denoise
for t in reversed(range(K_step)):
    epsilon_pred = denoise_fn(x_t, t, cond)
    x_t = p_sample(x_t, t, cond)  # Compute x_{t-1}

# Final output
x_0 = x_t
```

Two sampling strategies are supported:
- **DDPM sampling**: Standard denoising with noise injection (default)
- **PLMS sampling**: Pseudo numerical methods for faster inference

Sources: [nnsvs/diffsinger/diffusion.py:54-270](), [tests/test_diffusion.py:1-100]()

### DiffNet Denoiser

The denoiser network is a residual convolutional architecture defined in [nnsvs/diffsinger/denoiser.py:1-180]().

Architecture:
- Sinusoidal timestep embedding
- Residual blocks with dilated convolutions
- Conditioning via linear projection from encoder outputs
- Multiple dilation cycles (e.g., [1, 2, 4, 8] repeated)

```python
DiffNet(
    in_dim=80,              # Mel-spectrogram dimension
    encoder_hidden=256,     # Encoder output dimension
    residual_channels=256,  # Hidden dimension
    dilation_cycle_length=4 # [1,2,4,8] dilation pattern
)
```

Sources: [nnsvs/diffsinger/denoiser.py:1-180](), [nnsvs/diffsinger/fs2.py:1-200]()

---

## Training Acoustic Models

Training acoustic models uses the script [nnsvs/bin/train_acoustic.py:1-400](). The training loop handles all prediction types with appropriate loss functions.

### Training Configuration

Hydra configuration structure (in `conf/train_acoustic/`):

```yaml
model:
  netG:
    _target_: nnsvs.acoustic_models.NPSSMDNMultistreamParametricModel
    in_dim: 300
    out_dim: 67
    stream_sizes: [60, 1, 1, 5]
    # ... model-specific params
  stream_sizes: [60, 1, 1, 5]
  stream_weights: [1.0, 1.0, 1.0, 1.0]  # Optional stream-wise weighting

train:
  feats_criterion: mse  # or "l1"/"mae"
  stream_wise_loss: true
  pitch_reg_weight: 1.0
  pitch_reg_dyn_ws: 1.0
  nepochs: 100
```

### Loss Computation by Prediction Type

The training step ([nnsvs/bin/train_acoustic.py:33-200]()) computes losses differently based on `prediction_type()`:

**DETERMINISTIC**

```python
loss = criterion(pred_out_feats, out_feats)
```

**PROBABILISTIC**

```python
pi, sigma, mu = model(x, lengths, y)
loss = mdn_loss(pi, sigma, mu, y)
```

**MULTISTREAM_HYBRID**

```python
streams = split_streams(y, stream_sizes)
pred_streams = model(x, lengths, y)

loss = 0
for pred_stream, stream, weight in zip(pred_streams, streams, weights):
    if is_mdn(pred_stream):
        loss += weight * mdn_loss(*pred_stream, stream)
    elif is_diffusion(pred_stream):
        noise, x_recon = pred_stream
        loss += weight * mse_loss(noise, x_recon)
    else:
        loss += weight * mse_loss(pred_stream, stream)
```

**DIFFUSION**

```python
noise, x_recon = model(x, lengths, y)
loss = mse_loss(noise, x_recon)
```

### Stream-Wise Loss Weighting

When `stream_wise_loss=true`, losses are weighted by stream size or explicit `stream_weights`:

```python
if stream_weights is not None:
    weights = torch.tensor(stream_weights)
else:
    weights = torch.tensor(stream_sizes) / sum(stream_sizes)
```

This ensures balanced training when stream dimensions vary significantly (e.g., MGC: 60 dims vs VUV: 1 dim).

Sources: [nnsvs/bin/train_acoustic.py:1-400](), [nnsvs/train_util.py:607-615]()

---

## Inference and Generation

At synthesis time, acoustic models are loaded and used to predict features from duration-modified labels.

### Generation Flow

```mermaid
graph TB
    Labels["Duration-Modified Labels<br/>(HTSLabelFile)"]
    
    subgraph "Feature Extraction"
        Ling["fe.linguistic_features()<br/>(nnmnkwii)"]
        LingOut["Linguistic Features<br/>(T, D_in)"]
    end
    
    subgraph "Normalization"
        Scale["acoustic_in_scaler.transform()"]
        ScaleOut["Normalized Features"]
    end
    
    subgraph "Model Inference"
        Model["acoustic_model.inference(x)"]
        PredType{"prediction_type()"}
        
        DetPath["DETERMINISTIC<br/>y_pred"]
        ProbPath["PROBABILISTIC<br/>mdn_get_most_probable_mu"]
        HybridPath["MULTISTREAM_HYBRID<br/>concatenate streams"]
        DiffPath["DIFFUSION<br/>iterative sampling"]
    end
    
    subgraph "Denormalization"
        Descale["acoustic_out_scaler<br/>.inverse_transform()"]
        DescaleOut["Denormalized Features"]
    end
    
    subgraph "MLPG (if dynamic features)"
        MLPG["multi_stream_mlpg()"]
        MLPGOut["Static Features"]
    end
    
    Output["Acoustic Features<br/>(T, static_dim)"]
    
    Labels --> Ling
    Ling --> LingOut
    LingOut --> Scale
    Scale --> ScaleOut
    ScaleOut --> Model
    
    Model --> PredType
    PredType -->|det| DetPath
    PredType -->|prob| ProbPath
    PredType -->|hybrid| HybridPath
    PredType -->|diff| DiffPath
    
    DetPath --> Descale
    ProbPath --> Descale
    HybridPath --> Descale
    DiffPath --> Descale
    
    Descale --> DescaleOut
    DescaleOut --> MLPG
    MLPG --> MLPGOut
    MLPGOut --> Output
```

The main prediction function is `predict_acoustic()` in [nnsvs/gen.py:509-641]().

### Key Steps

1. **Extract linguistic features** ([nnsvs/gen.py:555-562]()):
   ```python
   linguistic_features = fe.linguistic_features(
       labels, binary_dict, numeric_dict,
       add_frame_features=True,
       subphone_features="coarse_coding"
   )
   ```

2. **Apply log-F0 conditioning** ([nnsvs/gen.py:564-572]()):
   ```python
   for idx in pitch_indices:
       linguistic_features[:, idx] = interp1d(
           _midi_to_hz(linguistic_features, idx, log_f0_conditioning=True)
       )
   ```

3. **Normalize** ([nnsvs/gen.py:575-587]()):
   ```python
   linguistic_features = acoustic_in_scaler.transform(linguistic_features)
   ```

4. **Model inference** ([nnsvs/gen.py:590-623]()):
   - For PROBABILISTIC or MULTISTREAM_HYBRID: extract most probable mean and variance
   - Apply denormalization with variance information
   - For deterministic: direct inverse transform

5. **MLPG if needed** ([nnsvs/gen.py:611-617](), [nnsvs/gen.py:632-638]()):
   ```python
   if np.any(acoustic_config.has_dynamic_features):
       pred_acoustic = multi_stream_mlpg(
           max_mu, max_sigma_sq,
           get_windows(num_windows),
           stream_sizes, has_dynamic_features
       )
   ```

### Post-Processing

After acoustic prediction, features are post-processed by `postprocess_acoustic()` ([nnsvs/gen.py:643-950]()):

1. **Split into streams**: `[MGC, LF0, VUV, BAP]` or `[Mel, LF0, VUV]`
2. **Trajectory smoothing**: Optional low-pass filtering for smooth contours
3. **Vibrato enhancement**: Scale vibrato parameters
4. **GV post-filtering**: Variance scaling to match training data statistics
5. **Neural post-filter**: Optional learned post-filter model (see [Post-filters](#2.5))

Sources: [nnsvs/gen.py:509-641](), [nnsvs/gen.py:643-950](), [nnsvs/bin/synthesis.py:129-170]()

---

## Model Selection Guidelines

**Choosing a Model Architecture**

| Use Case | Recommended Model | Notes |
|----------|-------------------|-------|
| Quick baseline | `Conv1dResnet` | Simple, fast, good results |
| Duration/timelag | `VariancePredictor` or `MDN` | Proven effective for these tasks |
| Parametric features (WORLD) | `NPSSMultistreamParametricModel` | Explicit conditional dependencies |
| Mel-spectrogram | `MultistreamSeparateF0MelModel` | End-to-end with neural vocoder |
| High quality, computational budget | `NPSSMDNMultistreamParametricModel` | MDN for better variance |
| State-of-the-art quality | `GaussianDiffusion` with `DiffNet` | Highest quality, slower inference |
| Pitch accuracy critical | Any `ResF0*` variant | Residual F0 prediction |

**Training Considerations**

- Use `stream_wise_loss=true` for multi-stream models to balance losses
- Enable pitch regularization (`pitch_reg_weight > 0`) for ResF0 models
- Use MDN (`num_gaussians=4-8`) when variance modeling is important
- Consider dynamic features (`has_dynamic_features=[True,...]`) for smoother trajectories with MLPG

Sources: [tests/test_model_configs.py:1-187](), [nnsvs/bin/train_acoustic.py:1-400]()

---

# Page: Post-filters

# Post-filters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nnsvs/bin/conf/train/data/defaults.yaml](nnsvs/bin/conf/train/data/defaults.yaml)
- [nnsvs/bin/conf/train/train/defaults.yaml](nnsvs/bin/conf/train/train/defaults.yaml)
- [nnsvs/bin/conf/train_acoustic/data/defaults.yaml](nnsvs/bin/conf/train_acoustic/data/defaults.yaml)
- [nnsvs/bin/conf/train_postfilter/data/defaults.yaml](nnsvs/bin/conf/train_postfilter/data/defaults.yaml)
- [nnsvs/bin/conf/train_postfilter/model/defaults.yaml](nnsvs/bin/conf/train_postfilter/model/defaults.yaml)
- [nnsvs/bin/conf/train_postfilter/train/defaults.yaml](nnsvs/bin/conf/train_postfilter/train/defaults.yaml)
- [nnsvs/bin/train_postfilter.py](nnsvs/bin/train_postfilter.py)
- [nnsvs/discriminators.py](nnsvs/discriminators.py)
- [nnsvs/postfilters.py](nnsvs/postfilters.py)
- [tests/test_postfilters.py](tests/test_postfilters.py)

</details>



Post-filters are optional components in the NNSVS synthesis pipeline that refine acoustic features predicted by acoustic models to improve output quality. They can be simple statistical methods (Global Variance post-filtering) or trainable neural networks (GAN-based post-filters). Post-filters operate on already-generated acoustic features and are trained after acoustic model training (Stage 7-8 in the recipe workflow).

For information about acoustic models that generate the features post-filters refine, see [Acoustic Models](#2.4). For information about the complete synthesis pipeline, see [Generation Pipeline](#5.1).

---

## Purpose and Role in the Pipeline

Post-filters address the **over-smoothing problem** commonly observed in statistical parametric speech synthesis. Neural acoustic models tend to predict features with reduced variance compared to natural speech, resulting in muffled or less expressive output. Post-filters enhance the predicted features by:

1. **Restoring spectral detail** - Adding back high-frequency components lost during prediction
2. **Adjusting global variance** - Matching the variance distribution of natural speech
3. **Refining temporal dynamics** - Sharpening transitions and articulation

```mermaid
graph LR
    AcousticModel["Acoustic Model<br/>(Stage 4)"]
    PredictedFeats["Predicted Features<br/>(over-smoothed)"]
    PostFilter["Post-filter<br/>(Stage 7-8)"]
    RefinedFeats["Refined Features<br/>(enhanced variance)"]
    Vocoder["Vocoder"]
    Waveform["Audio Waveform"]
    
    AcousticModel --> PredictedFeats
    PredictedFeats --> PostFilter
    PostFilter --> RefinedFeats
    RefinedFeats --> Vocoder
    Vocoder --> Waveform
    
    PredictedFeats -.->|"Optional:<br/>skip post-filter"| Vocoder
```

**Pipeline Position**: Post-filters in the SVS Pipeline

**Sources**: Diagram 2 from system architecture, [nnsvs/postfilters.py:1-530]()

---

## Post-filter Types

### Global Variance (GV) Post-filtering

Global Variance post-filtering is a classical statistical method proposed by Silén et al. (2012) that scales features to match the global variance observed in training data.

**Implementation**: The `variance_scaling()` function [nnsvs/postfilters.py:9-46]() applies variance scaling:

```python
def variance_scaling(gv, feats, offset=2, note_frame_indices=None):
    """
    Args:
        gv: Global variance computed over training data
        feats: Input features to be scaled
        offset: Dimension offset (skip first N dimensions, e.g., 0-th and 1st MGC)
        note_frame_indices: Optional indices to restrict scaling to note frames only
    
    Returns:
        Scaled features with adjusted variance
    """
```

**Algorithm**:
1. Compute utterance-level variance `utt_gv` and mean `utt_mu` from input features
2. For dimensions beyond `offset`, scale features: `scaled = sqrt(gv / utt_gv) * (feats - utt_mu) + utt_mu`
3. Optionally apply scaling only to note frames (excluding silence/breath)

**Key Parameters**:
- `offset=2`: Typically skip 0-th and 1st MGC coefficients (energy and DC component) to avoid over-modulation
- `note_frame_indices`: Restricts scaling to voiced regions

**Sources**: [nnsvs/postfilters.py:9-46]()

---

### Conv2dPostFilter - Neural Post-filter

`Conv2dPostFilter` is a trainable neural post-filter based on 2D convolutions, following the GAN-based approach from Kaneko et al. (2017).

```mermaid
graph TB
    Input["Input Features<br/>(B, T, C)"]
    Reshape1["Reshape to<br/>(B, 1, T, C)"]
    NoiseGen["Noise Generation<br/>frame_wise or bin_wise"]
    Smoothing["MovingAverage1d<br/>(inference only)"]
    
    Conv1["Conv2d Layer 1<br/>2→C channels<br/>+ ReLU"]
    Conv2["Conv2d Layer 2<br/>(C+1)→2C channels<br/>+ ReLU"]
    Conv3["Conv2d Layer 3<br/>(2C+1)→C channels<br/>+ ReLU"]
    Conv4["Conv2d Layer 4<br/>(C+1)→1 channel<br/>residual"]
    
    Add["Add residual<br/>to input"]
    Reshape2["Reshape to<br/>(B, T, C)"]
    Output["Output Features"]
    
    Input --> Reshape1
    NoiseGen --> Smoothing
    Smoothing --> Conv1
    Reshape1 --> Conv1
    
    Conv1 --> Conv2
    Reshape1 --> Conv2
    Conv2 --> Conv3
    Reshape1 --> Conv3
    Conv3 --> Conv4
    Reshape1 --> Conv4
    
    Conv4 --> Add
    Reshape1 --> Add
    Add --> Reshape2
    Reshape2 --> Output
```

**Architecture**: Conv2dPostFilter Forward Pass

**Sources**: [nnsvs/postfilters.py:75-198]()

---

#### Architecture Components

**1. Noise Injection** [nnsvs/postfilters.py:160-182]()

Two noise types are supported:

| Noise Type | Shape | Purpose | FC Layer |
|------------|-------|---------|----------|
| `frame_wise` | (B, 1, T, 1) → (B, 1, T, C) | Temporal variation across time | Yes - `fc: Linear(1, in_dim)` |
| `bin_wise` | (B, 1, T, C) | Frequency-specific variation | No |

**2. Smoothing Filter** [nnsvs/postfilters.py:164-168]()

At inference time, a `MovingAverage1d` filter can be applied to the noise to reduce artifacts:
- Implemented as fixed-weight `Conv1d` with `groups=in_channels`
- Weight initialized to `1/kernel_size` (uniform averaging)
- `requires_grad=False` - not trainable
- Controlled by `smoothing_width` parameter

**3. Convolutional Layers** [nnsvs/postfilters.py:111-135]()

Four Conv2d layers with skip connections:
- Each layer concatenates current features with input features
- Uses configurable `kernel_size` (typically `(5, 5)` or `(3, 3)`)
- Padding maintains spatial dimensions
- Final layer outputs single-channel residual
- Residual is added to input (residual connection)

**Key Parameters**:

```yaml
Conv2dPostFilter:
  in_dim: 58                    # Feature dimension (e.g., MGC dimension minus offset)
  channels: 128                 # Hidden channel count
  kernel_size: [5, 5]           # (time, freq) kernel size
  noise_type: "frame_wise"      # or "bin_wise"
  noise_scale: 1.0              # Noise magnitude
  smoothing_width: 100          # Moving average width at inference (-1 to disable)
  padding_mode: "zeros"         # or "reflect"
```

**Sources**: [nnsvs/postfilters.py:75-198](), [nnsvs/postfilters.py:49-73]()

---

### MultistreamPostFilter

`MultistreamPostFilter` applies separate post-filtering to different acoustic feature streams (MGC, BAP, log-F0). This enables stream-specific processing with different architectures or hyperparameters.

```mermaid
graph TB
    Input["Input Features<br/>(B, T, sum(stream_sizes))"]
    SplitStreams["split_streams()<br/>Split by stream_sizes"]
    
    MGC["MGC Stream"]
    LF0["Log-F0 Stream"]
    VUV["V/UV Stream"]
    BAP["BAP Stream"]
    VIB["Vibrato<br/>(optional)"]
    
    MGCOffset["Skip mgc_offset dims<br/>(e.g., 0-1st MGC)"]
    MGCPostFilter["mgc_postfilter<br/>Conv2dPostFilter"]
    
    BAPOffset["Skip bap_offset dims"]
    BAPPostFilter["bap_postfilter<br/>Conv2dPostFilter"]
    
    LF0PostFilter["lf0_postfilter<br/>(optional, usually null)"]
    
    Concat["Concatenate<br/>all streams"]
    Output["Output Features"]
    
    Input --> SplitStreams
    SplitStreams --> MGC
    SplitStreams --> LF0
    SplitStreams --> VUV
    SplitStreams --> BAP
    SplitStreams --> VIB
    
    MGC --> MGCOffset
    MGCOffset --> MGCPostFilter
    MGCPostFilter --> Concat
    
    LF0 --> LF0PostFilter
    LF0PostFilter --> Concat
    
    BAP --> BAPOffset
    BAPOffset --> BAPPostFilter
    BAPPostFilter --> Concat
    
    VUV --> Concat
    VIB --> Concat
    
    Concat --> Output
```

**Architecture**: MultistreamPostFilter Processing

**Sources**: [nnsvs/postfilters.py:200-307]()

---

#### Stream Configuration

**Typical Stream Layout** (WORLD features):

| Stream Index | Stream Name | Typical Size | Post-filter Applied | Offset |
|--------------|-------------|--------------|---------------------|--------|
| 0 | MGC | 60 | Yes | 2 (skip 0-1st coefficients) |
| 1 | Log-F0 | 1 | Optional (usually null) | - |
| 2 | V/UV | 1 | No | - |
| 3 | BAP | 5 | Yes | 0 |
| 4 | Vibrato params | 2 | No | - |
| 5 | Vibrato flags | 1 | No | - |

**Stream Processing** [nnsvs/postfilters.py:244-302]():

1. **Split**: Use `split_streams()` to divide input into individual streams
2. **Filter**: Apply stream-specific post-filters (can be `None` to skip)
3. **Offset handling**: 
   - `mgc_offset=2`: Keep first 2 MGC dims unchanged, filter the rest
   - `bap_offset=0`: Filter all BAP dimensions
4. **Concatenate**: Merge processed streams back together in original order

**Inference Mode** [nnsvs/postfilters.py:258-294]():
- When `is_inference=True`, calls `postfilter.inference()` instead of `forward()`
- Enables smoothing and other inference-specific behavior

**Sources**: [nnsvs/postfilters.py:200-307](), [nnsvs/multistream.py]()

---

### MelF0MultistreamPostFilter

Similar to `MultistreamPostFilter` but designed for mel-spectrogram acoustic models rather than WORLD parametric features.

**Stream Layout**:

| Stream Index | Stream Name | Post-filter | Offset |
|--------------|-------------|-------------|--------|
| 0 | Mel-spectrogram | mel_postfilter | mel_offset (usually 0) |
| 1 | Log-F0 | lf0_postfilter | - |
| 2 | V/UV | None | - |

**Implementation**: [nnsvs/postfilters.py:309-368]() follows the same pattern as `MultistreamPostFilter` but with only 3 streams.

**Sources**: [nnsvs/postfilters.py:309-368]()

---

## GAN-based Training

Post-filters can be trained using Generative Adversarial Networks (GANs) to improve perceptual quality beyond simple MSE optimization.

### Training Architecture

```mermaid
graph TB
    subgraph "Generator (netG)"
        G_Input["Predicted Features<br/>from Acoustic Model"]
        PostFilter["Post-filter<br/>(e.g., MultistreamPostFilter)"]
        G_Output["Refined Features"]
        
        G_Input --> PostFilter
        PostFilter --> G_Output
    end
    
    subgraph "Discriminator (netD)"
        D_Input["Features<br/>(real or fake)"]
        Conv2dD["Conv2dD<br/>Multi-layer Conv2d"]
        D_Output["Realness Score<br/>+ Feature Maps"]
        
        D_Input --> Conv2dD
        Conv2dD --> D_Output
    end
    
    RealFeats["Real Features<br/>(ground truth)"]
    
    G_Output -->|"Fake"| D_Input
    RealFeats -->|"Real"| D_Input
    
    D_Output -.->|"Adversarial Loss"| PostFilter
    D_Output -.->|"Feature Matching"| PostFilter
    G_Output -.->|"MSE Loss"| PostFilter
```

**GAN Training Setup**: Generator and Discriminator

**Sources**: [nnsvs/bin/train_postfilter.py:28-249](), [nnsvs/discriminators.py:14-135]()

---

### Discriminator Architecture

The `Conv2dD` discriminator [nnsvs/discriminators.py:14-135]() uses a multi-scale convolutional architecture:

**Layer Structure**:

| Layer | Input Channels | Output Channels | Kernel Size | Stride | Activation |
|-------|----------------|-----------------|-------------|---------|------------|
| conv1 | 1 | C | (5, 3) | (1, 1) | LeakyReLU(0.2) |
| conv2 | C | 2C | (5, 3) | (2, 1) | LeakyReLU(0.2) |
| conv3 | 2C | 4C | (5, 3) | (2, 1) | LeakyReLU(0.2) |
| conv4 | 4C | 2C | (5, 3) | (2, 1) | LeakyReLU(0.2) |
| last_conv | 2C | 1 | (5, 3) | (1, 1) | Optional Sigmoid |

**Output**: Returns `[outs]` where `outs` is a list of tensors:
- `outs[0:4]`: Intermediate feature maps from each layer
- `outs[4]`: Final discriminator output (realness score)

The intermediate feature maps are used for **feature matching loss**.

**Sources**: [nnsvs/discriminators.py:14-135]()

---

### Loss Functions

The training procedure [nnsvs/bin/train_postfilter.py:28-249]() combines multiple loss components:

#### 1. MSE Loss (Reconstruction)

```python
loss_feats = nn.MSELoss()(pred_out_feats, out_feats)
```

Ensures refined features remain close to ground truth. Weight controlled by `mse_weight` (often set to 0 in pure GAN training).

#### 2. Adversarial Loss

Three GAN types supported [nnsvs/bin/train_postfilter.py:103-113]():

| GAN Type | Generator Loss | Discriminator Loss (Real) | Discriminator Loss (Fake) |
|----------|----------------|---------------------------|---------------------------|
| `lsgan` | `(D_fake - 1)^2` | `(D_real - 1)^2` | `D_fake^2` |
| `vanilla-gan` | `-log(D_fake)` | `-log(D_real)` | `-log(1 - D_fake)` |
| `hinge` | `-D_fake` | `relu(1 - D_real)` | `relu(1 + D_fake)` |

**Generator adversarial loss** [nnsvs/bin/train_postfilter.py:168-199]():
- Encourages discriminator to classify refined features as real
- Computed separately for each discriminator scale
- Weight controlled by `adv_weight`

**Discriminator loss** [nnsvs/bin/train_postfilter.py:96-140]():
- Distinguishes real (ground truth) from fake (refined) features
- Updated with detached fake features to prevent generator gradients

#### 3. Feature Matching Loss

```python
loss_fm = sum(F.l1_loss(fake_fmap, real_fmap.detach()) 
              for fake_fmap, real_fmap in zip(D_fake[:-1], D_real[:-1]))
```

Matches intermediate feature maps between real and fake samples [nnsvs/bin/train_postfilter.py:202-206](). Helps stabilize training and improve perceptual quality. Weight controlled by `fm_weight`.

#### Combined Generator Loss

```python
loss_G = mse_weight * loss_feats + adv_weight * loss_adv + fm_weight * loss_fm
```

**Typical Weights** (from [nnsvs/bin/conf/train_postfilter/train/defaults.yaml:22-28]()):
- `mse_weight: 0.0` - Pure adversarial training
- `adv_weight: 1.0` - Primary training signal
- `fm_weight: 10.0` - Strong feature matching

**Sources**: [nnsvs/bin/train_postfilter.py:96-208](), [nnsvs/bin/conf/train_postfilter/train/defaults.yaml:19-34]()

---

### Training Procedure

The `train_step()` function [nnsvs/bin/train_postfilter.py:28-249]() implements the alternating GAN update:

```mermaid
graph TB
    Start["Start Training Step"]
    Forward["Generate Features<br/>pred = netG(in_feats)"]
    
    subgraph "Discriminator Update"
        D_Real["D(real_feats)"]
        D_Fake_Det["D(pred.detach())"]
        D_Loss["loss_D = loss_real + loss_fake"]
        D_Backward["Backward & Update optD"]
    end
    
    subgraph "Generator Update"
        D_Fake["D(pred)"]
        G_Loss["loss_G = MSE + Adversarial + FM"]
        G_Backward["Backward & Update optG"]
    end
    
    GradScaler["grad_scaler.update()<br/>(if using AMP)"]
    Metrics["Compute Distortions<br/>+ Log Metrics"]
    End["Return loss, log_metrics"]
    
    Start --> Forward
    Forward --> D_Real
    D_Real --> D_Fake_Det
    D_Fake_Det --> D_Loss
    D_Loss --> D_Backward
    
    D_Backward --> D_Fake
    D_Fake --> G_Loss
    G_Loss --> G_Backward
    
    G_Backward --> GradScaler
    GradScaler --> Metrics
    Metrics --> End
```

**Training Step Flow**

**Sources**: [nnsvs/bin/train_postfilter.py:28-249]()

---

#### Key Implementation Details

**1. Stream Selection for Discriminator** [nnsvs/bin/train_postfilter.py:69-83]():

```python
real_netD_in_feats = select_streams(out_feats, stream_sizes, adv_streams)
fake_netD_in_feats = select_streams(pred_out_feats, stream_sizes, adv_streams)
```

- `adv_streams` controls which streams are fed to discriminator (e.g., `[true, false, false, true, false, false]` for MGC+BAP only)
- Enables focusing adversarial training on perceptually important streams

**2. MGC Masking** [nnsvs/bin/train_postfilter.py:79-83]():

```python
if mask_nth_mgc_for_adv_loss > 0:
    real_netD_in_feats = real_netD_in_feats[:, :, mask_nth_mgc_for_adv_loss:]
    fake_netD_in_feats = fake_netD_in_feats[:, :, mask_nth_mgc_for_adv_loss:]
```

Optionally masks 0-th to N-th MGC coefficients for adversarial loss. Low-order MGC coefficients (especially 0-th) with adversarial training can negatively affect speech quality (reference: Saito et al., 2017).

**3. V/UV Masking** [nnsvs/bin/train_postfilter.py:54-63]():

```python
if vuv_mask:
    is_v = torch.logical_and(out_feats[:, :, vuv_idx] > 0, in_feats[:, :, vuv_idx] > 0)
    vuv = is_v
```

Optionally applies adversarial loss only to voiced frames. Controlled by `vuv_mask` config parameter.

**4. Mixed Precision Training** [nnsvs/bin/train_postfilter.py:66-67](), [nnsvs/bin/train_postfilter.py:144-151]():

```python
with autocast(enabled=grad_scaler is not None):
    pred_out_feats = netG(in_feats, lengths)

if grad_scaler is not None:
    grad_scaler.scale(loss_d).backward()
    grad_scaler.unscale_(optD)
    grad_scaler.step(optD)
```

Uses `torch.cuda.amp` for faster training with reduced memory usage. Controlled by `use_amp` in training config.

**5. Gradient Clipping** [nnsvs/bin/train_postfilter.py:147-149]():

```python
grad_norm_d = torch.nn.utils.clip_grad_norm_(netD.parameters(), clip_norm)
```

Clips gradients to `clip_norm=1.0` for stability (configurable in optimizer config).

**Sources**: [nnsvs/bin/train_postfilter.py:28-249]()

---

## Configuration

### Model Configuration

Example from [nnsvs/bin/conf/train_postfilter/model/defaults.yaml:1-40]():

```yaml
# Stream sizes: (mgc, lf0, vuv, bap, vib, vib_flags)
stream_sizes: [60, 1, 1, 5, 2, 1]
has_dynamic_features: [false, false, false, false, false, false]

netG:
  _target_: nnsvs.postfilters.MultistreamPostFilter
  stream_sizes: null  # Auto-set from model.stream_sizes
  
  mgc_postfilter:
    _target_: nnsvs.postfilters.Conv2dPostFilter
    in_dim: 58         # 60 - 2 (offset)
    channels: 2
    kernel_size: [1, 1]
    noise_type: "frame_wise"
    noise_scale: 1.0
    smoothing_width: 100
  mgc_offset: 2        # Skip 0-1st MGC
  
  bap_postfilter:
    _target_: nnsvs.postfilters.Conv2dPostFilter
    in_dim: 5
    channels: 2
    kernel_size: [1, 1]
    noise_type: "bin_wise"
    noise_scale: 1.0
    smoothing_width: 5
  bap_offset: 0
  
  lf0_postfilter: null  # No post-filtering for F0

netD:
  _target_: nnsvs.discriminators.Conv2dD
  in_dim: null         # Auto-computed from adv_streams
  channels: 2
  last_sigmoid: false
```

**Key Points**:
- `stream_sizes` must match acoustic model output
- `in_dim` for sub-postfilters = stream_size - offset
- `netD.in_dim` auto-computed based on `adv_streams` configuration

**Sources**: [nnsvs/bin/conf/train_postfilter/model/defaults.yaml:1-40]()

---

### Training Configuration

Example from [nnsvs/bin/conf/train_postfilter/train/defaults.yaml:1-80]():

```yaml
out_dir: exp
nepochs: 100
checkpoint_epoch_interval: 20

# GAN configuration
gan_type: lsgan                 # lsgan | vanilla-gan | hinge
mse_weight: 0.0                 # Often 0 for pure adversarial training
adv_weight: 1.0
fm_weight: 10.0                 # Feature matching weight

# Stream-specific adversarial training
# [mgc, lf0, vuv, bap, vib, vib_flags]
adv_streams: [true, false, false, true, false, false]

# MGC masking for adversarial loss
mask_nth_mgc_for_adv_loss: 0   # 0 = no masking; 2 = mask 0-1st MGC

# Voiced/unvoiced masking
vuv_mask: false                # Apply adversarial loss only to voiced frames

# Optimization (separate for G and D)
optim:
  netG:
    optimizer:
      name: Adam
      params:
        lr: 0.0001
        betas: [0.5, 0.9]
    lr_scheduler:
      name: StepLR
      params:
        step_size: 20
        gamma: 0.5
    clip_norm: 1.0
  
  netD:
    optimizer:
      name: Adam
      params:
        lr: 0.0001
        betas: [0.5, 0.9]
    lr_scheduler:
      name: StepLR
      params:
        step_size: 20
        gamma: 0.5
    clip_norm: 1.0

use_amp: false                 # Mixed precision training
```

**Important Parameters**:

| Parameter | Purpose | Typical Value |
|-----------|---------|---------------|
| `gan_type` | GAN loss formulation | `lsgan` (most stable) |
| `adv_streams` | Streams for discriminator | `[true, false, false, true, false, false]` (MGC+BAP) |
| `fm_weight` | Feature matching weight | `10.0` (high for stability) |
| `mask_nth_mgc_for_adv_loss` | Skip low-order MGC in adversarial loss | `0` or `2` |

**Sources**: [nnsvs/bin/conf/train_postfilter/train/defaults.yaml:1-80]()

---

### Data Configuration

Example from [nnsvs/bin/conf/train_postfilter/data/defaults.yaml:1-37]():

```yaml
train_no_dev:
  in_dir:              # Acoustic model predictions
  out_dir:             # Ground truth features

dev:
  in_dir:
  out_dir:

batch_size: 2          # Smaller than acoustic training
num_workers: 2
allow_cache: true

# Random segment sampling to fit in GPU memory
max_time_frames: -1    # e.g., 256 or 512 for large models

sample_rate: 48000
use_world_codec: true

# Pre-computed scalers from acoustic model training
in_scaler_path: null
out_scaler_path: null
```

**Input/Output Directories**:
- `in_dir`: Contains predicted features from acoustic model (input to post-filter)
- `out_dir`: Contains ground truth acoustic features (target for post-filter)

**Differences from Standard Training**:
- Smaller `batch_size` due to memory-intensive GAN training
- `max_time_frames` often used to sample random segments
- Requires both input predictions and output ground truth

**Sources**: [nnsvs/bin/conf/train_postfilter/data/defaults.yaml:1-37]()

---

## Training Script Usage

The post-filter training entry point is `train_postfilter.py` [nnsvs/bin/train_postfilter.py:433-538]().

**Command-line example**:

```bash
nnsvs-train-postfilter \
    model=my_postfilter_config \
    train=my_train_config \
    data=my_data_config \
    train.nepochs=100 \
    train.gan_type=lsgan
```

**Hydra Configuration Resolution** [nnsvs/bin/train_postfilter.py:433-444]():

1. Auto-compute `netD.in_dim` from `stream_sizes` and `adv_streams`
2. Auto-set `netG.stream_sizes` from `model.stream_sizes`
3. Set up collate function based on `max_time_frames`

**Setup Process** [nnsvs/bin/train_postfilter.py:459-469]():

```python
(netG, optG, schedulerG), (netD, optD, schedulerD), grad_scaler, 
data_loaders, samplers, writer, logger, _, out_scaler = setup_gan(config, device, collate_fn)
```

Uses `setup_gan()` from `train_util.py` which:
- Instantiates generator (post-filter) and discriminator models
- Creates separate optimizers and schedulers for each
- Sets up data loaders with optional DDP samplers
- Initializes TensorBoard writer and logger
- Loads scalers for feature normalization

**Training Loop** [nnsvs/bin/train_postfilter.py:252-430]():
- Alternates between discriminator and generator updates
- Evaluates on dev set each epoch
- Saves checkpoints for both netG and netD
- Logs metrics to TensorBoard and optionally MLflow

**Sources**: [nnsvs/bin/train_postfilter.py:433-538](), [nnsvs/bin/train_postfilter.py:252-430]()

---

## Integration with Synthesis Pipeline

Post-filters are optional components in the synthesis pipeline. They can be applied during inference through multiple interfaces.

### SPSVS Integration

The `SPSVS` class supports post-filter application via the `postprocess_acoustic()` method. Configuration options:

**Using GV Post-filtering**:

```python
spsvs = SPSVS(packed_model_path)
acoustic_features = spsvs.predict_acoustic(labels, f0_shift=0)
refined_features = spsvs.postprocess_acoustic(acoustic_features, postfilter_type="gv")
```

**Using Neural Post-filter**:

```python
# Post-filter model must be included in packed model
refined_features = spsvs.postprocess_acoustic(acoustic_features, postfilter_type="nn")
```

**Post-filter Types**:
- `None`: No post-filtering (default)
- `"gv"`: Global variance post-filtering
- `"nn"`: Neural post-filter (if included in packed model)

### Generation Script Integration

The `gen.py` script can apply post-filtering during waveform generation. Post-filter configuration is read from the packed model's `config.yaml`.

**Packed Model Structure**:

```
packed_model/
├── acoustic_model.pth
├── acoustic_model.yaml
├── postfilter_model.pth        # Optional
├── postfilter_model.yaml       # Optional
├── config.yaml                 # Contains postfilter settings
└── ...
```

**Sources**: [Diagram 6 from system architecture](#), Page [2.6](#2.6) on Vocoders, Page [5.2](#5.2) on SPSVS Interface

---

## Testing

Post-filter tests are in [tests/test_postfilters.py:1-81]():

**Test Coverage**:

1. **Conv2dPostFilter** [tests/test_postfilters.py:23-35]():
   - Tests both `noise_type` options: `"bin_wise"` and `"frame_wise"`
   - Verifies forward pass and inference mode produce correct shapes
   - Tests smoothing functionality

2. **MultistreamPostFilter** [tests/test_postfilters.py:38-62]():
   - Tests various `mgc_offset` and `bap_offset` configurations
   - Validates stream splitting and recombination
   - Ensures offset dimensions are handled correctly

3. **MovingAverage1d** [tests/test_postfilters.py:65-81]():
   - Tests smoothing filter with different kernel sizes
   - Verifies channel-independent processing
   - Confirms non-trainable behavior

**Running Tests**:

```bash
pytest tests/test_postfilters.py -v
```

**Sources**: [tests/test_postfilters.py:1-81]()

---

## Summary Table

| Component | File | Purpose |
|-----------|------|---------|
| `variance_scaling()` | [nnsvs/postfilters.py:9-46]() | Classical GV post-filtering algorithm |
| `Conv2dPostFilter` | [nnsvs/postfilters.py:75-198]() | Neural post-filter with noise injection |
| `MultistreamPostFilter` | [nnsvs/postfilters.py:200-307]() | Multi-stream post-filter wrapper for WORLD features |
| `MelF0MultistreamPostFilter` | [nnsvs/postfilters.py:309-368]() | Multi-stream post-filter for mel-spectrogram features |
| `Conv2dD` | [nnsvs/discriminators.py:14-135]() | Discriminator for GAN training |
| `train_postfilter.py` | [nnsvs/bin/train_postfilter.py:1-539]() | GAN-based post-filter training script |
| Model config | [nnsvs/bin/conf/train_postfilter/model/defaults.yaml:1-40]() | Generator and discriminator architecture |
| Train config | [nnsvs/bin/conf/train_postfilter/train/defaults.yaml:1-80]() | GAN training hyperparameters |
| Data config | [nnsvs/bin/conf/train_postfilter/data/defaults.yaml:1-37]() | Data loading for post-filter training |

**Sources**: All files listed in table

---

# Page: Vocoders

# Vocoders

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
- [neutrino_compat/README.md](neutrino_compat/README.md)
- [neutrino_compat/server.py](neutrino_compat/server.py)
- [nnsvs/bin/conf/gen_static_features/__init__.py](nnsvs/bin/conf/gen_static_features/__init__.py)
- [nnsvs/bin/conf/gen_static_features/config.yaml](nnsvs/bin/conf/gen_static_features/config.yaml)
- [nnsvs/bin/conf/prepare_static_features/__init__.py](nnsvs/bin/conf/prepare_static_features/__init__.py)
- [nnsvs/bin/conf/prepare_static_features/acoustic/melf0_48k.yaml](nnsvs/bin/conf/prepare_static_features/acoustic/melf0_48k.yaml)
- [nnsvs/bin/conf/prepare_static_features/acoustic/static_deltadelta.yaml](nnsvs/bin/conf/prepare_static_features/acoustic/static_deltadelta.yaml)
- [nnsvs/bin/conf/prepare_static_features/acoustic/static_only.yaml](nnsvs/bin/conf/prepare_static_features/acoustic/static_only.yaml)
- [nnsvs/bin/conf/prepare_static_features/config.yaml](nnsvs/bin/conf/prepare_static_features/config.yaml)
- [nnsvs/bin/gen_static_features.py](nnsvs/bin/gen_static_features.py)
- [nnsvs/bin/prepare_static_features.py](nnsvs/bin/prepare_static_features.py)
- [nnsvs/bin/prepare_voc_features.py](nnsvs/bin/prepare_voc_features.py)
- [nnsvs/pretrained/__init__.py](nnsvs/pretrained/__init__.py)
- [nnsvs/svs.py](nnsvs/svs.py)
- [nnsvs/util.py](nnsvs/util.py)
- [nnsvs/version.py](nnsvs/version.py)
- [tests/test_svs.py](tests/test_svs.py)

</details>



## Purpose and Scope

This page documents the vocoder integration in NNSVS, which is the final component in the singing voice synthesis pipeline that converts acoustic features into waveforms. NNSVS supports both traditional signal processing vocoders (WORLD) and neural vocoders (uSFGAN, SiFiGAN, ParallelWaveGAN). 

For information about acoustic feature prediction that produces the input to vocoders, see [Acoustic Models](#2.4). For information about post-filters that enhance acoustic features before vocoding, see [Post-filters](#2.5).

## Overview

Vocoders in NNSVS transform static acoustic features into audio waveforms. The system supports multiple vocoder types with different trade-offs between quality, speed, and robustness:

- **WORLD**: Traditional signal processing vocoder requiring no training
- **uSFGAN/SiFiGAN**: Neural source-filter vocoders optimized for singing
- **ParallelWaveGAN (PWG)**: General-purpose neural vocoder

```mermaid
graph TB
    subgraph "Acoustic Features"
        WORLD_Feats["WORLD Features<br/>MGC, LF0, VUV, BAP"]
        Mel_Feats["Mel Features<br/>Mel-spec, LF0, VUV"]
    end
    
    subgraph "Vocoder Types"
        WORLD_Voc["WORLD Vocoder<br/>pyworld library<br/>No training required"]
        USFGAN["uSFGAN/SiFiGAN<br/>USFGANWrapper<br/>Neural source-filter"]
        PWG["ParallelWaveGAN<br/>load_model from PWG<br/>Neural vocoder"]
    end
    
    subgraph "Outputs"
        Wave["Waveform<br/>np.ndarray"]
    end
    
    WORLD_Feats --> WORLD_Voc
    WORLD_Feats --> USFGAN
    Mel_Feats --> PWG
    Mel_Feats --> USFGAN
    
    WORLD_Voc --> Wave
    USFGAN --> Wave
    PWG --> Wave
```

**Diagram: Vocoder Types and Feature Compatibility**

Sources: [nnsvs/svs.py:528-583](), [nnsvs/util.py:356-438]()

## Vocoder Type Selection

The vocoder type can be selected during inference through the `vocoder_type` parameter in the `predict_waveform` and `svs` methods:

| Vocoder Type | Feature Requirements | Quality | Speed | Training Required |
|--------------|---------------------|---------|-------|-------------------|
| `world` | MGC, LF0, VUV, BAP | Good | Fast | No |
| `usfgan` | MGC/Mel, LF0, VUV, BAP (optional) | Best | Medium | Yes |
| `pwg` | Mel, LF0, VUV | Good | Medium | Yes |
| `auto` | Depends on feature_type | Varies | Varies | Conditional |

The `auto` option automatically selects the appropriate vocoder based on the loaded model configuration and available vocoders.

Sources: [nnsvs/svs.py:528-583](), [nnsvs/svs.py:641-647]()

## WORLD Vocoder

WORLD is a signal processing vocoder that requires no training and provides robust pitch manipulation. It uses the `pyworld` library for synthesis.

### WORLD Feature Streams

```mermaid
graph LR
    subgraph "WORLD Acoustic Features"
        MGC["MGC<br/>Mel-generalized cepstrum<br/>(mgc_order+1) dims"]
        LF0["LF0<br/>Log F0<br/>1 dim"]
        VUV["VUV<br/>Voiced/unvoiced flag<br/>1 dim"]
        BAP["BAP<br/>Band aperiodicity<br/>get_num_aperiodicities dims"]
    end
    
    subgraph "WORLD Synthesis"
        Synth["pyworld.synthesize<br/>frame_period<br/>sample_rate"]
    end
    
    MGC --> Synth
    LF0 --> Synth
    VUV --> Synth
    BAP --> Synth
    
    Synth --> WAV["Waveform"]
```

**Diagram: WORLD Vocoder Data Flow**

### Stream Size Calculation

The `get_world_stream_info` function computes the dimensions for each WORLD feature stream:

```python
# Example stream sizes for 48kHz, mgc_order=59, num_windows=3
stream_sizes = [
    (mgc_order + 1) * num_windows,  # MGC: 180 dims
    num_windows,                     # LF0: 3 dims  
    1,                               # VUV: 1 dim
    pyworld.get_num_aperiodicities(sr) * num_windows  # BAP: varies by SR
]
```

Sources: [nnsvs/util.py:70-110]()

### WORLD Codec Option

When `use_world_codec=True` in the configuration, acoustic features are processed through WORLD's analysis-synthesis pipeline for consistency with NEUTRINO compatibility:

Sources: [nnsvs/svs.py:573](), [nnsvs/svs.py:768-774]()

## Neural Vocoders

Neural vocoders provide higher quality synthesis by learning the acoustic-to-waveform mapping from data. NNSVS integrates with the ParallelWaveGAN framework for neural vocoder support.

### uSFGAN Integration

uSFGAN (Unified Source-Filter GAN) is wrapped in the `USFGANWrapper` class for compatibility with NNSVS:

```mermaid
graph TB
    subgraph "uSFGAN Loading"
        Checkpoint["vocoder_model.pth<br/>Checkpoint file"]
        Config["vocoder_model.yaml<br/>generator + discriminator"]
        Scaler["in_vocoder_scaler_*.npy<br/>Normalization stats"]
    end
    
    subgraph "Instantiation"
        InstGen["instantiate generator<br/>from config"]
        LoadState["load_state_dict<br/>from checkpoint"]
        RemoveWN["remove_weight_norm"]
        Wrapper["USFGANWrapper<br/>config + model"]
    end
    
    subgraph "Feature Processing"
        ExtractMGCBAP["Extract MGC + BAP<br/>for WORLD features"]
        ExtractMel["Extract Mel<br/>for mel features"]
    end
    
    Checkpoint --> LoadState
    Config --> InstGen
    InstGen --> LoadState
    LoadState --> RemoveWN
    RemoveWN --> Wrapper
    Config --> Wrapper
    
    Scaler --> ExtractMGCBAP
    Scaler --> ExtractMel
```

**Diagram: uSFGAN Loading Process**

Sources: [nnsvs/util.py:385-426]()

### Feature Extraction for Neural Vocoders

Neural vocoders require static features only. The `prepare_voc_features.py` script extracts static features from multi-stream acoustic features:

```mermaid
graph LR
    subgraph "Input"
        DynFeats["Dynamic Features<br/>static + delta + delta-delta"]
    end
    
    subgraph "Processing"
        MLPG["get_static_features<br/>Extract static only"]
        Split["Split streams"]
    end
    
    subgraph "Output Formats"
        WORLD_Out["WORLD: MGC, LF0, VUV, BAP"]
        Mel_Out["Mel: Mel-spec, LF0, VUV"]
    end
    
    DynFeats --> MLPG
    MLPG --> Split
    Split --> WORLD_Out
    Split --> Mel_Out
```

**Diagram: Vocoder Feature Preparation**

Sources: [nnsvs/bin/prepare_voc_features.py:17-55](), [nnsvs/bin/gen_static_features.py:108-233]()

## Vocoder Loading

The `load_vocoder` function handles loading of pre-trained neural vocoders from checkpoints:

```mermaid
graph TB
    CheckPath["Check model path"]
    CheckPath --> DetectConfig{"Config file exists?"}
    
    DetectConfig -->|vocoder_model.yaml| PackedModel["Packed Model"]
    DetectConfig -->|config.yml| PWGCheckpoint["PWG Checkpoint"]
    DetectConfig -->|config.yaml| USFGANCheckpoint["uSFGAN Checkpoint"]
    
    PackedModel --> LoadConfig["Load OmegaConf config"]
    PWGCheckpoint --> LoadConfig
    USFGANCheckpoint --> LoadConfig
    
    LoadConfig --> CheckType{"generator + discriminator?"}
    
    CheckType -->|Yes| LoadUSFGAN["Load uSFGAN<br/>instantiate generator<br/>USFGANWrapper"]
    CheckType -->|No| LoadPWG["Load PWG<br/>load_model from PWG"]
    
    LoadUSFGAN --> LoadScaler["Load vocoder scaler<br/>Extract MGC+BAP or Mel"]
    LoadPWG --> LoadScaler
    
    LoadScaler --> Return["Return vocoder, scaler, config"]
```

**Diagram: load_vocoder Function Flow**

### Scaler Extraction for uSFGAN

uSFGAN requires different feature subsets depending on configuration:

- **WORLD features** (`aux_feats: ["mcep", "codeap"]`): Extract MGC and BAP streams
- **Mel features**: Extract mel-spectrogram stream only

Sources: [nnsvs/util.py:356-438]()

## Vocoder Inference

The `SPSVS.predict_waveform` method orchestrates vocoder inference:

```mermaid
graph TB
    Input["multistream_features<br/>(mgc, lf0, vuv, bap) or (mel, lf0, vuv)"]
    
    CheckType{"vocoder_type?"}
    Input --> CheckType
    
    CheckType -->|world| WORLD_Path["WORLD synthesis<br/>pyworld.synthesize"]
    CheckType -->|usfgan| Neural_Path["Neural synthesis"]
    CheckType -->|pwg| Neural_Path
    CheckType -->|auto| AutoSelect["Auto-select based on<br/>feature_type and vocoder"]
    
    AutoSelect --> CheckFeatureType{"feature_type?"}
    CheckFeatureType -->|world| CheckVocExists{"vocoder exists?"}
    CheckFeatureType -->|melf0| UseNeural["Use neural vocoder"]
    
    CheckVocExists -->|No| WORLD_Path
    CheckVocExists -->|Yes| Neural_Path
    
    Neural_Path --> Normalize["Normalize features<br/>vocoder_in_scaler.transform"]
    Normalize --> Inference["model.inference<br/>or forward"]
    Inference --> Denorm["Denormalize waveform"]
    
    WORLD_Path --> GenWORLD["gen_world_params<br/>Convert features"]
    GenWORLD --> Synthesize["pyworld.synthesize"]
    
    Denorm --> Output["Waveform np.ndarray"]
    Synthesize --> Output
```

**Diagram: predict_waveform Execution Flow**

Sources: [nnsvs/svs.py:528-583]()

### VUV Thresholding

The `vuv_threshold` parameter controls the voiced/unvoiced decision boundary. Frames with VUV probability below this threshold are treated as unvoiced (F0 set to 0).

Sources: [nnsvs/svs.py:532](), [nnsvs/svs.py:576]()

## Packed Model Vocoder Configuration

In the packed model format, vocoder components are stored with specific naming conventions:

| File | Purpose |
|------|---------|
| `vocoder_model.pth` | Neural vocoder checkpoint |
| `vocoder_model.yaml` | Vocoder architecture configuration |
| `in_vocoder_scaler_mean.npy` | Input feature normalization mean |
| `in_vocoder_scaler_scale.npy` | Input feature normalization scale |
| `in_vocoder_scaler_var.npy` | Input feature normalization variance |

These files are loaded during `SPSVS.__init__`:

Sources: [nnsvs/svs.py:230-241]()

## Training Neural Vocoders

Neural vocoders are trained using the ParallelWaveGAN framework. The workflow involves:

### Stage 9: Feature Preparation

Extract static features suitable for vocoder training:

```python
# Executed by nnsvs/bin/prepare_voc_features.py
# Converts acoustic features to vocoder input format
# Output: dump/{spk}/norm/{split}/in_vocoder/
```

Sources: [nnsvs/bin/prepare_voc_features.py:58-102](), [docs/train_vocoders.rst:81-157]()

### Stage 10: Vocoder Training

Train using ParallelWaveGAN's training scripts with NNSVS-compatible configurations:

```bash
# Recipe stage that invokes PWG training
# Uses configs from conf/parallel_wavegan/
# Outputs to exp/{spk}/{vocoder_model}/
```

The training requires:
- Static acoustic features from Stage 9
- Aligned waveforms
- F0 statistics (`out_lf0_mean`, `out_lf0_scale`) for NSF models

Sources: [docs/train_vocoders.rst:160-198]()

### Stage 11: Synthesis Evaluation

Generate waveforms using the trained vocoder for evaluation:

Sources: [docs/train_vocoders.rst:187-198]()

## NEUTRINO Compatibility

The `NEUTRINO` class provides vocoder functionality compatible with the NEUTRINO ecosystem:

```mermaid
graph LR
    subgraph "NEUTRINO.predict_waveform"
        Input["f0, mgc, bap<br/>NEUTRINO format"]
        Convert["Convert to NNSVS format<br/>vuv = f0 > 0<br/>lf0 = log(f0)"]
        MultiStream["multistream_features<br/>(mgc, lf0, vuv, bap)"]
        Super["super.predict_waveform<br/>Call SPSVS method"]
    end
    
    Input --> Convert
    Convert --> MultiStream
    MultiStream --> Super
    Super --> Output["Waveform"]
```

**Diagram: NEUTRINO Vocoder Compatibility**

The FastAPI server exposes vocoder functionality via the `/run/vocoder` endpoint:

Sources: [nnsvs/svs.py:918-966](), [neutrino_compat/server.py:264-314]()

## Vocoder Configuration Parameters

Key configuration parameters that affect vocoder behavior:

### Global Configuration (`config.yaml`)

```yaml
sample_rate: 48000           # Audio sampling rate
frame_period: 5              # Frame shift in milliseconds
feature_type: world          # "world" or "melf0"
use_world_codec: false       # Apply WORLD analysis-synthesis
```

### Acoustic Configuration

```yaml
mgc_order: 59                # MGC coefficient order
num_windows: 3               # For dynamic features (not used in vocoder)
vibrato_mode: none           # Vibrato modeling mode
use_mcep_aperiodicity: false # Use MCEP-based BAP parameterization
```

Sources: [nnsvs/svs.py:123-127](), [nnsvs/bin/conf/prepare_static_features/acoustic/static_only.yaml:1-89]()

## Example Usage

### Using WORLD Vocoder

```python
from nnsvs.svs import SPSVS

engine = SPSVS(model_dir)
wav, sr = engine.svs(labels, vocoder_type="world")
```

### Using Neural Vocoder

```python
# Auto-select neural vocoder if available
wav, sr = engine.svs(labels, vocoder_type="auto")

# Explicitly use uSFGAN
wav, sr = engine.svs(labels, vocoder_type="usfgan")
```

### Phrase-based Synthesis with Vocoder Selection

```python
from nnsvs.svs import NEUTRINO

engine = NEUTRINO(model_dir)
f0, mgc, bap = engine.predict_acoustic(full_labels, timing_labels)
wav = engine.predict_waveform(f0, mgc, bap, vocoder_type="world")
```

Sources: [nnsvs/svs.py:103-109](), [tests/test_svs.py:11-27](), [tests/test_svs.py:61-83]()

## Advanced Features

### USFGANWrapper

The `USFGANWrapper` class provides a unified interface for uSFGAN models:

- Handles different auxiliary feature configurations
- Manages source excitation generation
- Provides inference method compatible with NNSVS pipeline

Sources: [nnsvs/util.py:385-395](), [nnsvs/usfgan.py]() (referenced but not provided)

### Multi-Database Vocoders

Universal vocoders can be trained on multiple singing databases by:
1. Running feature preparation for each database
2. Combining features from all databases
3. Training a single vocoder on the combined dataset

This approach improves generalization to unseen singers.

Sources: [docs/train_vocoders.rst:244-263]()

### Waveform Post-processing

The `postprocess_waveform` function applies optional normalization:

- **Peak normalization**: Scale waveform to maximum amplitude
- **Loudness normalization**: Match target loudness in dB (requires `pyloudnorm`)
- **Data type conversion**: Convert to int16 or other formats

Sources: [nnsvs/svs.py:585-617](), [nnsvs/gen.py]() (referenced)

---

# Page: Data Pipeline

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

# Page: Feature Extraction

# Feature Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nnsvs/bin/conf/prepare_features/acoustic/static_deltadelta.yaml](nnsvs/bin/conf/prepare_features/acoustic/static_deltadelta.yaml)
- [nnsvs/bin/conf/prepare_features/acoustic/static_only.yaml](nnsvs/bin/conf/prepare_features/acoustic/static_only.yaml)
- [nnsvs/bin/conf/prepare_features/duration/defaults.yaml](nnsvs/bin/conf/prepare_features/duration/defaults.yaml)
- [nnsvs/bin/conf/prepare_features/timelag/defaults.yaml](nnsvs/bin/conf/prepare_features/timelag/defaults.yaml)
- [nnsvs/bin/prepare_features.py](nnsvs/bin/prepare_features.py)
- [nnsvs/data/data_source.py](nnsvs/data/data_source.py)

</details>



This page documents the feature extraction subsystem in NNSVS, which converts raw audio files and HTS label files into numerical feature representations suitable for model training. Feature extraction is the first stage of the data pipeline and produces the input/output pairs used to train timelag, duration, and acoustic models.

For information about feature types and their organization into multi-stream formats, see [Feature Types](#3.2). For normalization and scaling of extracted features, see [Normalization and Scaling](#3.3).

## Overview

The feature extraction system follows the `FileDataSource` interface from the nnmnkwii library and provides three main implementations:

| Class | Purpose | Input | Output |
|-------|---------|-------|--------|
| `MusicalLinguisticSource` | Extract linguistic context | HTS labels | Linguistic features (phoneme identity, position, pitch, etc.) |
| `WORLDAcousticSource` | Extract parametric features | Audio + labels | MGC, F0, VUV, BAP (optionally with vibrato parameters) |
| `MelF0AcousticSource` | Extract neural vocoder features | Audio + labels | Mel-spectrogram, F0, VUV |

All three classes inherit from `nnmnkwii.datasets.FileDataSource` and implement the `collect_files()` and `collect_features()` methods to provide a consistent interface for batch feature extraction.

**Sources:** [nnsvs/data/data_source.py:67-110](), [nnsvs/data/data_source.py:148-548](), [nnsvs/data/data_source.py:550-820]()

## Feature Extraction Architecture

```mermaid
graph TB
    subgraph "Input Data"
        WAV["Audio Files<br/>.wav"]
        LAB["HTS Labels<br/>.lab"]
        QST["Question File<br/>.hed"]
    end
    
    subgraph "FileDataSource Implementations"
        MLS["MusicalLinguisticSource"]
        WAS["WORLDAcousticSource"]
        MAS["MelF0AcousticSource"]
        TLS["TimeLagFeatureSource"]
        DFS["DurationFeatureSource"]
    end
    
    subgraph "Feature Outputs"
        LingFeats["Linguistic Features<br/>phoneme, position, pitch"]
        WorldFeats["WORLD Features<br/>mgc, lf0, vuv, bap"]
        MelFeats["Mel Features<br/>logmel, lf0, vuv"]
        TLFeats["Timelag Features<br/>onset deviation"]
        DurFeats["Duration Features<br/>phoneme duration"]
    end
    
    subgraph "Preparation Script"
        PrepFeat["prepare_features.py"]
        FileDS["FileSourceDataset"]
    end
    
    LAB --> MLS
    LAB --> WAS
    LAB --> MAS
    LAB --> TLS
    LAB --> DFS
    
    WAV --> WAS
    WAV --> MAS
    
    QST --> MLS
    QST --> WAS
    QST --> MAS
    
    MLS --> LingFeats
    WAS --> WorldFeats
    MAS --> MelFeats
    TLS --> TLFeats
    DFS --> DurFeats
    
    MLS --> FileDS
    WAS --> FileDS
    MAS --> FileDS
    TLS --> FileDS
    DFS --> FileDS
    
    FileDS --> PrepFeat
    
    PrepFeat --> NPY["Feature Files<br/>-feats.npy"]
```

**Sources:** [nnsvs/data/data_source.py:1-820](), [nnsvs/bin/prepare_features.py:1-302]()

## MusicalLinguisticSource

The `MusicalLinguisticSource` class extracts linguistic features from HTS label files using question-answer sets. These features encode phonetic, prosodic, and musical context information.

### Configuration Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `utt_list` | str | Required | Path to utterance list file |
| `data_root` | str | Required | Directory containing .lab files |
| `question_path` | str | Required | Path to HTS question file (.hed) |
| `add_frame_features` | bool | `False` | Include frame-level features (required for acoustic models) |
| `subphone_features` | str | `None` | Subphone feature type (`"coarse_coding"` for acoustic models) |
| `log_f0_conditioning` | bool | `True` | Convert MIDI pitch to continuous log-F0 |
| `frame_period` | float | 5 | Frame shift in milliseconds |

### Processing Flow

```mermaid
graph LR
    LAB["HTS Label File"] --> LoadLabel["hts.load()"]
    QST["Question File"] --> LoadQST["hts.load_question_set()"]
    
    LoadLabel --> LingFeat["fe.linguistic_features()"]
    LoadQST --> LingFeat
    
    LingFeat --> Features["Binary + Numeric Features"]
    
    Features --> PitchConv["Convert MIDI to log-F0<br/>_midi_to_hz()"]
    PitchConv --> Interp["interp1d() smoothing"]
    Interp --> Output["Linguistic Features<br/>np.float32"]
```

The question file defines binary and numeric questions about linguistic context. For example:
- Binary: "Is the current phoneme a vowel?"
- Numeric: "What is the pitch in MIDI note number?"

When `log_f0_conditioning=True`, pitch values are converted from MIDI notes to continuous log-F0 values and interpolated to fill unvoiced regions. This provides smoother conditioning for acoustic models.

**Sources:** [nnsvs/data/data_source.py:67-110](), [nnsvs/data/data_source.py:38-44]()

## WORLDAcousticSource

The `WORLDAcousticSource` class extracts parametric acoustic features using the WORLD vocoder. This is the traditional approach for parametric singing voice synthesis.

### Configuration Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `f0_extractor` | str | `"harvest"` | F0 extraction algorithm: `"harvest"`, `"dio"`, or `"parselmouth"` |
| `f0_floor` / `f0_ceil` | float | 150 / 700 | F0 range in Hz (or auto-calculated from score) |
| `frame_period` | float | 5 | Frame shift in milliseconds |
| `mgc_order` | int | 59 | Order of mel-generalized cepstrum |
| `num_windows` | int | 3 | Number of delta windows (1=static only, 3=static+Δ+ΔΔ) |
| `relative_f0` | bool | `True` | Use relative F0 (deviation from score) |
| `vibrato_mode` | str | `"none"` | Vibrato modeling: `"none"`, `"diff"`, or `"sine"` |
| `trajectory_smoothing` | bool | `False` | Apply low-pass filtering to trajectories |
| `correct_vuv` | bool | `False` | Correct V/UV based on musical score |
| `correct_f0` | bool | `False` | Apply pitch correction based on score |

### Feature Extraction Pipeline

```mermaid
graph TB
    Audio["Audio Waveform"] --> Resample["librosa.resample()<br/>if needed"]
    Labels["HTS Labels"] --> ScoreF0["Extract score F0<br/>_midi_to_hz()"]
    
    Resample --> F0Extract["F0 Extraction"]
    
    subgraph "F0 Extraction Methods"
        Harvest["pyworld.harvest()"]
        DIO["pyworld.dio() + stonemask()"]
        Parse["parselmouth autocorrelation"]
    end
    
    F0Extract --> Harvest
    F0Extract --> DIO
    F0Extract --> Parse
    
    Harvest --> F0["F0 contour"]
    DIO --> F0
    Parse --> F0
    
    ScoreF0 --> VUVCorrect["Correct V/UV<br/>if correct_vuv=True"]
    F0 --> VUVCorrect
    
    VUVCorrect --> F0Correct["Apply pitch correction<br/>if correct_f0=True"]
    F0Correct --> ContinuousF0["interp1d()<br/>F0 -> Continuous F0"]
    
    ContinuousF0 --> F0Smooth["extract_smoothed_continuous_f0()<br/>if trajectory_smoothing_f0=True"]
    
    Resample --> WORLD["WORLD Analysis"]
    F0 --> WORLD
    
    WORLD --> Spectral["pyworld.cheaptrick()<br/>Spectral Envelope"]
    WORLD --> Aper["pyworld.d4c()<br/>Aperiodicity"]
    
    Spectral --> MGC["pysptk.sp2mc() or<br/>pyworld.code_spectral_envelope()<br/>Mel-cepstrum"]
    Aper --> BAP["pyworld.code_aperiodicity()<br/>Band Aperiodicity"]
    
    F0Smooth --> LF0["Log F0"]
    F0 --> VUV["V/UV Flag"]
    
    subgraph "Optional Vibrato"
        VibratoSine["Sine Model<br/>extract_vibrato_parameters()"]
        VibratoDiff["Diff Model<br/>F0 - smoothed F0"]
    end
    
    F0 --> VibratoSine
    F0 --> VibratoDiff
    
    MGC --> Trajectory["Trajectory Smoothing<br/>lowpass_filter()<br/>if enabled"]
    BAP --> Trajectory
    
    Trajectory --> RelF0["Relative F0<br/>lf0 - lf0_score<br/>if relative_f0=True"]
    LF0 --> RelF0
    ScoreF0 --> RelF0
    
    RelF0 --> Delta["apply_delta_windows()<br/>Add Δ and ΔΔ<br/>if num_windows > 1"]
    
    Delta --> Concat["np.hstack()<br/>[mgc, lf0, vuv, bap, vib*]"]
    VUV --> Concat
    VibratoSine --> Concat
    VibratoDiff --> Concat
    
    Concat --> Features["Acoustic Features"]
    Concat --> PFFeatures["Post-filter Features<br/>(uses log-spectrum)"]
    
    Resample --> Wave["Aligned Waveform"]
```

### Feature Streams

The output consists of multiple concatenated streams:

**Standard mode (`vibrato_mode="none"`):**
- MGC: Mel-generalized cepstrum (60 dims for order=59)
- LF0: Log fundamental frequency (1 dim, or 3 dims with delta features)
- VUV: Voiced/unvoiced flag (1 dim)
- BAP: Band aperiodicity (varies by sampling rate)

**Diff vibrato mode (`vibrato_mode="diff"`):**
- Adds: VIB: Differential F0 (1 dim, or 3 dims with delta features)

**Sine vibrato mode (`vibrato_mode="sine"`):**
- Adds: VIB: Vibrato amplitude and frequency (2 dims, or 6 dims with delta features)
- Adds: VIB_FLAGS: Vibrato likelihood flags (1 dim)

When `relative_f0=True`, the F0 feature represents deviation from the musical score in log-space, clipped to the range [log(0.5), log(2.0)]. This helps the model focus on expressive variations rather than reproducing the score.

**Sources:** [nnsvs/data/data_source.py:148-548](), [nnsvs/data/data_source.py:290-300](), [nnsvs/data/data_source.py:369-412](), [nnsvs/data/data_source.py:467-517]()

## MelF0AcousticSource

The `MelF0AcousticSource` class extracts mel-spectrogram features for use with neural vocoders. This is a simpler alternative to WORLD features that works well with modern neural vocoder architectures.

### Configuration Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `f0_extractor` | str | `"harvest"` | F0 extraction algorithm |
| `f0_floor` / `f0_ceil` | float | 150 / 700 | F0 range in Hz |
| `frame_period` | float | 5 | Frame shift in milliseconds |
| `sample_rate` | int | 48000 | Audio sampling rate |
| `fft_size` | int | 512 | FFT size for STFT |
| `hop_size` | int | 120 | Hop size for STFT (should match frame_period) |
| `win_length` | int | 480 | Window length for STFT |
| `num_mels` | int | 80 | Number of mel filter banks |
| `fmin` / `fmax` | float | 30 / sr/2 | Mel filter bank frequency range |

### Processing Flow

```mermaid
graph TB
    Audio["Audio Waveform"] --> Resample["librosa.resample()"]
    Labels["HTS Labels"] --> ScoreF0["Extract score F0"]
    
    Resample --> F0["F0 Extraction<br/>Same as WORLD"]
    Resample --> Mel["logmelfilterbank()<br/>from parallel_wavegan"]
    
    ScoreF0 --> F0Correct["V/UV and F0 correction<br/>if enabled"]
    F0 --> F0Correct
    
    F0Correct --> LF0["Log F0<br/>interp1d() + smoothing"]
    F0 --> VUV["V/UV Flag"]
    
    Mel --> LogMel["Log Mel-spectrogram<br/>(num_mels dims)"]
    
    LogMel --> Concat["np.hstack()<br/>[logmel, lf0, vuv]"]
    LF0 --> Concat
    VUV --> Concat
    
    Concat --> Features["Mel-F0 Features"]
    
    Resample --> Wave["Aligned Waveform"]
```

Unlike `WORLDAcousticSource`, this class does not support:
- Dynamic (delta) features
- Vibrato modeling
- Relative F0 mode
- Trajectory smoothing (except for F0)

The mel-spectrogram is computed using the `logmelfilterbank` function from ParallelWaveGAN, which applies a mel-scale filter bank to the STFT and returns log-magnitude values.

**Sources:** [nnsvs/data/data_source.py:550-820](), [nnsvs/data/data_source.py:767-779]()

## Auxiliary Feature Sources

### TimeLagFeatureSource

Extracts timelag features by computing the difference between score timing and actual (aligned) timing:

```python
timelag = np.asarray(label_align.start_times) - np.asarray(label_score.start_times)
timelag = timelag.astype(np.float32) / 50000  # Convert 100ns units to frames
```

**Sources:** [nnsvs/data/data_source.py:112-132]()

### DurationFeatureSource

Extracts phoneme durations from aligned labels using nnmnkwii's `fe.duration_features()`:

```python
labels = hts.load(path)
features = fe.duration_features(labels)
```

**Sources:** [nnsvs/data/data_source.py:134-146]()

## Feature Preparation Pipeline

The `prepare_features.py` script orchestrates the feature extraction process for all models in the SVS pipeline.

```mermaid
graph TB
    Config["Hydra Config<br/>prepare_features/config.yaml"] --> Script["prepare_features.py"]
    UttList["Utterance List"] --> Script
    
    Script --> TLSetup["Setup Timelag<br/>MusicalLinguisticSource +<br/>TimeLagFeatureSource"]
    Script --> DurSetup["Setup Duration<br/>MusicalLinguisticSource +<br/>DurationFeatureSource"]
    Script --> AcSetup["Setup Acoustic<br/>MusicalLinguisticSource +<br/>WORLD/MelF0AcousticSource"]
    
    TLSetup --> TLFS["FileSourceDataset<br/>(in_timelag)"]
    TLSetup --> TLFS2["FileSourceDataset<br/>(out_timelag)"]
    
    DurSetup --> DurFS["FileSourceDataset<br/>(in_duration)"]
    DurSetup --> DurFS2["FileSourceDataset<br/>(out_duration)"]
    
    AcSetup --> AcFS["FileSourceDataset<br/>(in_acoustic)"]
    AcSetup --> AcFS2["FileSourceDataset<br/>(out_acoustic)"]
    
    TLFS --> TLPool["ProcessPoolExecutor<br/>_prepare_timelag_feature()"]
    TLFS2 --> TLPool
    
    DurFS --> DurPool["ProcessPoolExecutor<br/>_prepare_duration_feature()"]
    DurFS2 --> DurPool
    
    AcFS --> AcPool["ProcessPoolExecutor<br/>_prepare_acoustic_feature()"]
    AcFS2 --> AcPool
    
    TLPool --> TLOut["dump_dir/in_timelag/<br/>*-feats.npy"]
    TLPool --> TLOut2["dump_dir/out_timelag/<br/>*-feats.npy"]
    
    DurPool --> DurOut["dump_dir/in_duration/<br/>*-feats.npy"]
    DurPool --> DurOut2["dump_dir/out_duration/<br/>*-feats.npy"]
    
    AcPool --> AcOut["dump_dir/in_acoustic/<br/>*-feats.npy"]
    AcPool --> AcOut2["dump_dir/out_acoustic/<br/>*-feats.npy"]
    AcPool --> WaveOut["dump_dir/out_acoustic/<br/>*-wave.npy"]
    AcPool --> PFOut["dump_dir/out_postfilter/<br/>*-feats.npy"]
```

### Output Directory Structure

```
dump_dir/
├── in_timelag/          # Linguistic features for timelag
│   └── *-feats.npy
├── out_timelag/         # Timelag targets
│   └── *-feats.npy
├── in_duration/         # Linguistic features for duration
│   └── *-feats.npy
├── out_duration/        # Duration targets
│   └── *-feats.npy
├── in_acoustic/         # Linguistic features for acoustic
│   └── *-feats.npy
├── out_acoustic/        # Acoustic features
│   ├── *-feats.npy
│   └── *-wave.npy      # Aligned waveforms for vocoder training
└── out_postfilter/      # Post-filter features (log-spectrum based)
    └── *-feats.npy
```

### Parallel Processing

The script uses `ProcessPoolExecutor` to extract features in parallel:

```python
with ProcessPoolExecutor(max_workers=config.max_workers) as executor:
    futures = [
        executor.submit(_prepare_acoustic_feature, ..., idx)
        for idx in range(len(in_acoustic))
    ]
    for future in tqdm(futures):
        future.result()
```

This significantly speeds up feature extraction for large datasets, as audio processing (especially WORLD analysis) is CPU-intensive.

**Sources:** [nnsvs/bin/prepare_features.py:1-302](), [nnsvs/bin/prepare_features.py:80-294](), [nnsvs/bin/prepare_features.py:241-293]()

## Configuration System

Feature extraction is configured using Hydra YAML files. The main configuration file specifies settings for each model type:

### Example Configuration Structure

```yaml
# config.yaml
utt_list: data/list/train.list
out_dir: dump
question_path: data/questions/questions-jp.hed
log_f0_conditioning: true
max_workers: 8

timelag:
  enabled: true
  question_path: null  # Use global question_path
  label_phone_score_dir: data/timelag/label_phone_score
  label_phone_align_dir: data/timelag/label_phone_align

duration:
  enabled: true
  question_path: null
  label_dir: data/duration/label_phone_align

acoustic:
  enabled: true
  question_path: null
  wav_dir: data/acoustic/wav
  label_dir: data/acoustic/label_phone_align
  feature_type: world  # or "melf0"
  f0_extractor: harvest
  frame_period: 5
  mgc_order: 59
  num_windows: 3
  relative_f0: true
  vibrato_mode: none
  ...
```

### Common Configuration Patterns

**Static-only features** (`num_windows: 1`):
- Used for diffusion models or when MLPG is not needed
- Smaller feature dimensionality
- Example: [nnsvs/bin/conf/prepare_features/acoustic/static_only.yaml]()

**Static + delta + delta-delta** (`num_windows: 3`):
- Used for traditional parametric models with MLPG
- Larger feature dimensionality
- Enables smooth trajectory generation
- Example: [nnsvs/bin/conf/prepare_features/acoustic/static_deltadelta.yaml]()

**Sources:** [nnsvs/bin/conf/prepare_features/acoustic/static_only.yaml:1-89](), [nnsvs/bin/conf/prepare_features/acoustic/static_deltadelta.yaml:1-89](), [nnsvs/bin/prepare_features.py:80-210]()

## F0 Extraction Details

### F0 Extractor Comparison

| Extractor | Algorithm | Pros | Cons |
|-----------|-----------|------|------|
| `harvest` | Instantaneous frequency-based | Robust, fewer octave errors | Slower, tends to smooth F0 |
| `dio` | Band-aperiodicity-based + StoneMask | Faster | More octave errors, requires StoneMask refinement |
| `parselmouth` | Autocorrelation (Praat) | Very accurate V/UV detection | Requires parselmouth library |

### Automatic F0 Range Calculation

When `f0_floor` and `f0_ceil` are not specified, the range is calculated from the musical score with safety margins:

```python
notes = l_features[:, pitch_idx]
notes = notes[notes > 0]

# Allow 600 cents lower and 200 cents upper
min_f0 = max(63.5, librosa.midi_to_hz(min(notes) - 6))
max_f0 = librosa.midi_to_hz(max(notes) + 2)
```

This accommodates preparation, overshoot, and vibrato while maintaining reasonable bounds.

**Sources:** [nnsvs/data/data_source.py:231-253](), [nnsvs/data/data_source.py:264-300]()

## Vibrato Modeling

### Diff Mode (`vibrato_mode="diff"`)

Extracts vibrato as the difference between raw F0 and low-pass filtered F0:

```python
f0_smooth = extract_smoothed_f0(f0, sr_f0, cutoff=3)  # 3 Hz cutoff
vib = (f0 - f0_smooth)[:, np.newaxis]
```

This captures vibrato (typically 3-8 Hz) as a single differential feature.

### Sine Mode (`vibrato_mode="sine"`)

Extracts explicit vibrato parameters (amplitude and frequency):

1. Extract smoothed F0
2. Convert to cent scale
3. Compute vibrato likelihood using STFT
4. Extract amplitude and frequency parameters
5. Flag vibrato regions

**Sources:** [nnsvs/data/data_source.py:402-412](), [nnsvs/data/data_source.py:370-401]()

## Waveform Alignment

Both acoustic feature extractors ensure precise alignment between features and waveforms:

```python
# Compute required waveform length
frame_shift_int = int(fs * frame_period / 1000)
T = int(features.shape[0] * frame_shift_int)

# Pad or truncate waveform
if len(wave) < T:
    wave = np.pad(wave, (0, T - len(wave)))
wave = wave[:T]
```

This is critical for neural vocoder training, which requires exact integer-valued upsampling ratios.

**Sources:** [nnsvs/data/data_source.py:523-545](), [nnsvs/data/data_source.py:795-817]()

---

# Page: Feature Types

# Feature Types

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



## Purpose and Scope

This page documents the different acoustic feature representations used in NNSVS for training acoustic models. NNSVS supports two primary feature types: **WORLD-based parametric features** and **mel-spectrogram features**. Understanding these feature types is essential for configuring the data preparation pipeline and selecting appropriate model architectures.

For information about how these features are extracted from audio files, see [Feature Extraction](#3.1). For details on normalizing these features for training, see [Normalization and Scaling](#3.3). For understanding how features are organized into multiple streams, see [Multi-stream Features](#3.4).

---

## Overview of Feature Types

NNSVS supports two distinct feature representations, each with different characteristics suited for different modeling approaches:

| Aspect | WORLD Features | Mel-Spectrogram Features |
|--------|---------------|-------------------------|
| **Feature Type** | Parametric vocoder features | Neural vocoder features |
| **Primary Use** | Traditional parametric synthesis + neural vocoders | End-to-end neural synthesis |
| **Spectral Representation** | MGC (Mel-Generalized Cepstrum) | Log Mel-spectrogram |
| **Typical Dimension** | 60 (MGC) + 1 (F0) + 1 (VUV) + 5 (BAP) = 67 | 80 (Mel) + 1 (F0) + 1 (VUV) = 82 |
| **Vocoder Compatibility** | WORLD, uSFGAN, ParallelWaveGAN | SiFiGAN, uSFGAN, ParallelWaveGAN |
| **Configuration Key** | `feature_type: world` | `feature_type: melf0` |
| **Data Source Class** | `WORLDAcousticSource` | `MelF0AcousticSource` |

The choice of feature type affects both the data preparation pipeline and the acoustic model architecture. WORLD features are more compact and interpretable but require parametric vocoding or conversion to spectrograms. Mel-spectrogram features are higher-dimensional but directly compatible with neural vocoders.

**Feature Type Selection in Configuration:**

```mermaid
graph LR
    Config["feature_type config"]
    World["WORLDAcousticSource"]
    Melf0["MelF0AcousticSource"]
    WorldFeats["MGC + F0 + VUV + BAP"]
    MelFeats["Mel + F0 + VUV"]
    
    Config -->|"feature_type: world"| World
    Config -->|"feature_type: melf0"| Melf0
    World --> WorldFeats
    Melf0 --> MelFeats
```

Sources: [nnsvs/bin/prepare_features.py:154-210](), [nnsvs/data/data_source.py:148-819]()

---

## WORLD-based Parametric Features

WORLD features are based on the WORLD vocoder, a high-quality parametric speech synthesis system. These features decompose the speech signal into interpretable components that can be independently modeled and manipulated.

### Feature Streams

WORLD features consist of **four mandatory streams** and up to **two optional vibrato streams**:

```mermaid
graph TB
    subgraph "Mandatory Streams"
        MGC["MGC<br/>Spectral Envelope<br/>(60 dims default)"]
        LF0["LF0<br/>Log F0<br/>(1 dim)"]
        VUV["VUV<br/>Voiced/Unvoiced<br/>(1 dim)"]
        BAP["BAP<br/>Band Aperiodicity<br/>(5 dims @ 48kHz)"]
    end
    
    subgraph "Optional Vibrato Streams"
        VibDiff["Vib (diff mode)<br/>Differential F0<br/>(1 dim)"]
        VibSine["Vib (sine mode)<br/>Amplitude + Frequency<br/>(2 dims)"]
        VibFlags["Vib Flags<br/>Binary indicator<br/>(1 dim)"]
    end
    
    MGC --> Concat["Feature Concatenation"]
    LF0 --> Concat
    VUV --> Concat
    BAP --> Concat
    VibDiff -.->|vibrato_mode: diff| Concat
    VibSine -.->|vibrato_mode: sine| Concat
    VibFlags -.->|vibrato_mode: sine| Concat
```

Sources: [nnsvs/data/data_source.py:501-516](), [nnsvs/util.py:70-110]()

### Spectral Envelope (MGC)

**Mel-Generalized Cepstrum (MGC)** represents the spectral envelope of the voice, capturing the vocal tract resonances and overall spectral shape.

**Key Characteristics:**
- **Default Order**: 59 (configurable via `mgc_order` parameter)
- **Dimension**: `mgc_order + 1` (e.g., 60 coefficients for order 59)
- **Extraction Method**: Choice between WORLD codec or SPTK mel-cepstral analysis
- **Dynamic Features**: Typically includes delta and delta-delta coefficients (3x multiplier)

**Extraction Process:**

```mermaid
graph LR
    Audio["Raw Audio<br/>Waveform"]
    WORLD["pyworld.cheaptrick<br/>Spectral Analysis"]
    SP["Spectrogram<br/>(T x FFT/2+1)"]
    Encode1["pyworld.code_spectral_envelope<br/>(use_world_codec: true)"]
    Encode2["pysptk.sp2mc<br/>(use_world_codec: false)"]
    MGC["MGC Coefficients<br/>(T x 60)"]
    
    Audio --> WORLD
    WORLD --> SP
    SP --> Encode1
    SP --> Encode2
    Encode1 --> MGC
    Encode2 --> MGC
```

**Configuration Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `mgc_order` | int | 59 | Order of MGC coefficients (dimension = order + 1) |
| `use_world_codec` | bool | true | Use WORLD's spectral envelope coding |
| `trajectory_smoothing` | bool | false | Apply low-pass filtering to MGC trajectory |
| `trajectory_smoothing_cutoff` | float | 50 | Cutoff frequency for smoothing (Hz) |

Sources: [nnsvs/data/data_source.py:414-422](), [nnsvs/data/data_source.py:447-456]()

### Fundamental Frequency (F0/LF0)

**Fundamental Frequency** represents the pitch of the voice. NNSVS uses log-scale F0 (LF0) for better numerical stability.

**Key Characteristics:**
- **Dimension**: 1 (scalar per frame)
- **Representation**: Log-scale Hz or relative log F0
- **Extraction**: Supports three extractors: HARVEST, DIO, Parselmouth
- **Continuity**: Interpolated to continuous values, even in unvoiced regions

**F0 Extraction Methods:**

```mermaid
graph TB
    Audio["Audio Waveform"]
    Score["Musical Score<br/>(HTS Labels)"]
    
    Audio --> Harvest["pyworld.harvest<br/>(f0_extractor: harvest)"]
    Audio --> DIO["pyworld.dio + stonemask<br/>(f0_extractor: dio)"]
    Audio --> Parse["parselmouth<br/>(f0_extractor: parselmouth)"]
    
    Harvest --> F0Raw["Raw F0<br/>(with 0 for unvoiced)"]
    DIO --> F0Raw
    Parse --> F0Raw
    
    Score --> F0Range["Dynamic F0 Range<br/>min: midi-6, max: midi+2"]
    F0Range --> Harvest
    F0Range --> DIO
    F0Range --> Parse
    
    F0Raw --> Correction["Optional Corrections<br/>correct_vuv, correct_f0"]
    Correction --> Interp["Interpolation<br/>interp1d (slinear)"]
    Interp --> Smooth["Optional Smoothing<br/>Low-pass filter @ 20Hz"]
    Smooth --> LF0["Continuous LF0<br/>(log-scale)"]
    
    Score --> Relative{"relative_f0: true?"}
    LF0 --> Relative
    Relative -->|Yes| DiffLF0["diff_lf0 = lf0 - lf0_score<br/>Clipped to log(0.5), log(2.0)"]
    Relative -->|No| AbsLF0["Absolute LF0"]
```

**Relative vs. Absolute F0:**
- **Absolute F0** (`relative_f0: false`): Raw log F0 values in Hz
- **Relative F0** (`relative_f0: true`): Deviation from score-based F0, clipped to ±1 octave
  - More robust to pitch estimation errors
  - Allows model to focus on expressive deviations

**Configuration Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `f0_extractor` | str | "harvest" | F0 extractor: "harvest", "dio", or "parselmouth" |
| `f0_floor` | float/null | 71 | Minimum F0 for extraction (Hz), auto-computed if null |
| `f0_ceil` | float/null | null | Maximum F0 for extraction (Hz), auto-computed if null |
| `relative_f0` | bool | false | Use F0 relative to musical score |
| `correct_vuv` | bool | false | Mask unvoiced regions based on musical score |
| `correct_f0` | bool | false | Apply pitch correction toward score F0 |
| `trajectory_smoothing_f0` | bool | true | Smooth continuous F0 trajectory |
| `trajectory_smoothing_cutoff_f0` | float | 20 | Cutoff frequency for F0 smoothing (Hz) |

Sources: [nnsvs/data/data_source.py:264-300](), [nnsvs/data/data_source.py:329-368](), [nnsvs/data/data_source.py:467-489]()

### Voiced/Unvoiced Flag (VUV)

**Voiced/Unvoiced (VUV)** is a binary indicator distinguishing voiced speech (with periodic excitation) from unvoiced speech (noise-like).

**Key Characteristics:**
- **Dimension**: 1 (binary: 0 or 1)
- **Determination**: Derived from F0 extraction or aperiodicity analysis
- **No Dynamic Features**: VUV is always static (no delta/delta-delta)

**VUV Determination Logic:**

```mermaid
graph TB
    F0Extractor{"F0 Extractor Type"}
    Harvest["HARVEST extractor"]
    Others["DIO or Parselmouth"]
    
    Aperiodicity["Aperiodicity Analysis<br/>(pyworld.d4c)"]
    F0Zero["F0 != 0 check"]
    
    F0Extractor -->|"harvest"| Harvest
    F0Extractor -->|"dio/parselmouth"| Others
    
    Harvest --> Aperiodicity
    Aperiodicity --> VUVHarvest["VUV = (aperiodicity[:, 0] < 0.5)"]
    
    Others --> F0Zero
    F0Zero --> VUVOthers["VUV = (lf0 != 0)"]
    
    VUVHarvest --> Optional{"correct_vuv: true?"}
    VUVOthers --> Optional
    
    Optional -->|Yes| ScoreMask["Mask based on<br/>musical score regions"]
    Optional -->|No| FinalVUV["Final VUV<br/>(T x 1)"]
    ScoreMask --> FinalVUV
```

Sources: [nnsvs/data/data_source.py:338-345](), [nnsvs/data/data_source.py:310-317]()

### Band Aperiodicity (BAP)

**Band Aperiodicity (BAP)** represents the noise component of the voice signal, controlling breathiness and aspiration.

**Key Characteristics:**
- **Dimension**: Frequency-dependent (5 bands @ 48kHz, 1 band @ 16kHz)
- **Calculation**: `pyworld.get_num_aperiodicities(sample_rate)`
- **Extraction**: D4C algorithm from WORLD vocoder
- **Dynamic Features**: Typically includes delta and delta-delta

**Aperiodicity Processing Pipeline:**

```mermaid
graph LR
    Audio["Audio + F0"]
    D4C["pyworld.d4c<br/>Aperiodicity Extraction"]
    AP["Raw Aperiodicity<br/>(T x freq_bands)"]
    Interp["Interpolate Unvoiced<br/>(interp_unvoiced_aperiodicity)"]
    Encode1["pyworld.code_aperiodicity<br/>(use_mcep_aperiodicity: false)"]
    Encode2["pysptk.sp2mc<br/>(use_mcep_aperiodicity: true)"]
    BAP["BAP Coefficients"]
    
    Audio --> D4C
    D4C --> AP
    AP --> Interp
    Interp --> Encode1
    Interp --> Encode2
    Encode1 --> BAP
    Encode2 --> BAP
```

**Configuration Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `d4c_threshold` | float | 0.85 | Threshold for D4C aperiodicity extraction |
| `interp_unvoiced_aperiodicity` | bool | true | Interpolate aperiodicity in unvoiced regions |
| `use_mcep_aperiodicity` | bool | false | Use MCEP representation instead of coded bands |
| `mcep_aperiodicity_order` | int | 24 | Order of MCEP aperiodicity (if enabled) |

Sources: [nnsvs/data/data_source.py:320-444](), [nnsvs/util.py:89-96]()

### Vibrato Parameters (Optional)

NNSVS supports explicit vibrato modeling to capture periodic pitch modulations characteristic of singing voice. Three modes are available:

**Vibrato Modes:**

| Mode | Streams Added | Dimensions | Description |
|------|--------------|-----------|-------------|
| `none` | None | 0 | No vibrato modeling (default) |
| `diff` | Vib | 1 | Differential F0 (high-pass filtered) |
| `sine` | Vib + Vib Flags | 2 + 1 | Amplitude and frequency parameters + binary flag |

**Sine-based Vibrato Modeling:**

```mermaid
graph TB
    F0["Extracted F0"]
    Smooth["Low-pass Filter<br/>Cutoff: 8 Hz"]
    F0Smooth["Smoothed F0<br/>(removes vibrato)"]
    Cent["Convert to Cents"]
    STFT["STFT Analysis<br/>win=64, fft=256"]
    Likelihood["Vibrato Likelihood<br/>Spectral peak detection"]
    Extract["extract_vibrato_parameters<br/>threshold: 0.12"]
    
    Params["Vibrato Parameters<br/>Amplitude (m_a)<br/>Frequency (m_f)"]
    Flags["Vibrato Flags<br/>Binary indicator"]
    
    F0 --> Smooth
    Smooth --> F0Smooth
    F0Smooth --> Cent
    Cent --> STFT
    STFT --> Likelihood
    Likelihood --> Extract
    Extract --> Params
    Extract --> Flags
    
    Params --> Interp["Interpolation<br/>(fill non-vibrato frames)"]
    Interp --> Final["Vib Stream<br/>(T x 2)"]
    Flags --> Final2["Vib Flags Stream<br/>(T x 1)"]
```

**Diff-based Vibrato Modeling:**

Simpler approach that models vibrato as the difference between raw F0 and low-pass filtered F0:

```
vib = f0 - lowpass_filter(f0, cutoff=3 Hz)
```

Sources: [nnsvs/data/data_source.py:369-412](), [nnsvs/pitch.py]()

---

## Mel-Spectrogram Features

Mel-spectrogram features provide a dense, neural-vocoder-friendly representation that captures fine-grained spectral details.

### Feature Streams

Mel-spectrogram features consist of **three streams**:

```mermaid
graph LR
    Audio["Audio Waveform"]
    STFT["STFT<br/>fft_size, hop_size, win_length"]
    Mel["Mel Filterbank<br/>num_mels filters"]
    Log["Log Compression"]
    LogMel["Log Mel-spectrogram<br/>(T x 80)"]
    
    F0Ext["F0 Extraction<br/>(same as WORLD)"]
    LF0["LF0<br/>(T x 1)"]
    VUV["VUV<br/>(T x 1)"]
    
    Concat["Concatenation"]
    
    Audio --> STFT
    STFT --> Mel
    Mel --> Log
    Log --> LogMel
    
    Audio --> F0Ext
    F0Ext --> LF0
    F0Ext --> VUV
    
    LogMel --> Concat
    LF0 --> Concat
    VUV --> Concat
    
    Concat --> Features["Mel + LF0 + VUV<br/>(T x 82)"]
```

### Configuration Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `num_mels` | int | 80 | Number of mel filterbanks |
| `fft_size` | int | 1024 @ 48kHz | FFT size for STFT |
| `hop_size` | int | 240 @ 48kHz | Hop size (frame shift) in samples |
| `win_length` | int | 960 @ 48kHz | Window length in samples |
| `fmin` | float | 30 | Minimum frequency for mel scale (Hz) |
| `fmax` | float | sample_rate/2 | Maximum frequency for mel scale (Hz) |
| `eps` | float | 1e-10 | Small constant for numerical stability |

**Frame Period Relationship:**
```
frame_period (ms) = hop_size / sample_rate * 1000
Example: 240 / 48000 * 1000 = 5 ms
```

### Extraction Implementation

Mel-spectrogram extraction uses the `logmelfilterbank` function from ParallelWaveGAN:

```mermaid
graph TB
    Wave["Waveform<br/>(resampled to sample_rate)"]
    Noise["Optional Noise Addition<br/>(if upsampling)"]
    STFT["STFT with Hann Window"]
    Power["Power Spectrum"]
    MelBasis["Mel Filterbank Matrix<br/>(num_mels x fft_size/2+1)"]
    MatMul["Matrix Multiplication"]
    LogClip["Log + Clipping<br/>log(max(x, eps))"]
    LogMel["Log Mel-spectrogram"]
    
    Wave --> Noise
    Noise --> STFT
    STFT --> Power
    MelBasis --> MatMul
    Power --> MatMul
    MatMul --> LogClip
    LogClip --> LogMel
```

**Note on Upsampling:** When resampling audio to a higher sample rate, a small amount of white noise (1e-7) is added to compensate for missing frequency bands [nnsvs/data/data_source.py:658-660]().

Sources: [nnsvs/data/data_source.py:767-779](), [nnsvs/data/data_source.py:550-819]()

---

## Dynamic Features (Delta and Delta-Delta)

Dynamic features capture temporal dynamics by computing first-order (delta) and second-order (delta-delta) differences. These features help models learn smooth trajectories and temporal dependencies.

### Window Configuration

The number of windows determines feature dimensionality:
- **`num_windows: 1`**: Static features only
- **`num_windows: 3`**: Static + Delta + Delta-Delta (3x multiplier)

### Stream-wise Dynamic Features

Dynamic features can be enabled/disabled per stream via `dynamic_features_flags`:

```mermaid
graph TB
    subgraph "Configuration: dynamic_features_flags"
        MGCFlag["MGC: True"]
        LF0Flag["LF0: True"]
        VUVFlag["VUV: False (always)"]
        BAPFlag["BAP: True"]
    end
    
    subgraph "Feature Processing"
        MGCStatic["MGC (60 dims)"]
        LF0Static["LF0 (1 dim)"]
        VUVStatic["VUV (1 dim)"]
        BAPStatic["BAP (5 dims)"]
        
        MGCDynamic["MGC + Δ + ΔΔ<br/>(180 dims)"]
        LF0Dynamic["LF0 + Δ + ΔΔ<br/>(3 dims)"]
        BAPDynamic["BAP + Δ + ΔΔ<br/>(15 dims)"]
    end
    
    MGCFlag -->|True| MGCStatic
    MGCStatic --> MGCDynamic
    
    LF0Flag -->|True| LF0Static
    LF0Static --> LF0Dynamic
    
    VUVFlag -->|False| VUVStatic
    
    BAPFlag -->|True| BAPStatic
    BAPStatic --> BAPDynamic
    
    MGCDynamic --> Concat["Concatenation<br/>(180 + 3 + 1 + 15 = 199 dims)"]
    LF0Dynamic --> Concat
    VUVStatic --> Concat
    BAPDynamic --> Concat
```

### Delta Window Computation

Delta features are computed using regression windows defined in [nnsvs/multistream.py]():

**Window Coefficients:**
- **Static window**: `[1.0]` (identity)
- **Delta window**: `[-0.5, 0.0, 0.5]` (first derivative approximation)
- **Delta-Delta window**: `[1.0, -2.0, 1.0]` (second derivative approximation)

**Application Example:**
```python
# For a stream with static features (T x D)
static_features = ...  # shape: (T, D)
windows = get_windows(num_windows=3)  # [(1,), (-0.5, 0, 0.5), (1, -2, 1)]

# Apply delta windows
dynamic_features = apply_delta_windows(static_features, windows)
# Result shape: (T, D * 3) = [static | delta | delta-delta]
```

Sources: [nnsvs/data/data_source.py:492-499](), [nnsvs/multistream.py]()

---

## Stream Organization and Dimensionality

Features are organized as concatenated streams. The total dimensionality depends on configuration parameters.

### WORLD Feature Dimensionality Calculation

```mermaid
graph TB
    Config["Configuration Parameters"]
    
    MGC["MGC Stream<br/>(mgc_order + 1) × num_windows"]
    LF0["LF0 Stream<br/>1 × num_windows"]
    VUV["VUV Stream<br/>1 (no dynamics)"]
    BAP["BAP Stream<br/>get_num_aperiodicities(sr) × num_windows"]
    Vib["Optional Vibrato Streams"]
    
    Config --> MGC
    Config --> LF0
    Config --> VUV
    Config --> BAP
    Config --> Vib
    
    MGC --> Calc["Total Dimension<br/>Calculation"]
    LF0 --> Calc
    VUV --> Calc
    BAP --> Calc
    Vib --> Calc
    
    Calc --> Example1["Example 1 (static only):<br/>60 + 1 + 1 + 5 = 67 dims"]
    Calc --> Example2["Example 2 (with dynamics):<br/>180 + 3 + 1 + 15 = 199 dims"]
    Calc --> Example3["Example 3 (diff vibrato + dynamics):<br/>180 + 3 + 1 + 15 + 3 = 202 dims"]
```

### Dimension Calculation Helper

The `get_world_stream_info` function computes stream sizes:

**Function Signature:**
```python
def get_world_stream_info(
    sr: int,                      # Sampling rate
    mgc_order: int,               # MGC order (dimension = order + 1)
    num_windows: int = 3,         # Number of windows (1 or 3)
    vibrato_mode: str = "none",   # "none", "diff", or "sine"
    use_mcep_aperiodicity: bool = False,
    mcep_aperiodicity_order: int = 24,
) -> list:
    # Returns list of stream sizes
```

**Example Output:**
```python
# Configuration: 48kHz, mgc_order=59, num_windows=3, vibrato_mode="none"
stream_sizes = get_world_stream_info(48000, 59, 3, "none")
# Result: [180, 3, 1, 15]
#         [MGC, LF0, VUV, BAP]
```

Sources: [nnsvs/util.py:70-110]()

### Mel-Spectrogram Feature Dimensionality

Mel-spectrogram features are simpler with fixed stream organization:

```python
stream_sizes = [num_mels, 1, 1]  # [Mel, LF0, VUV]
# Example: [80, 1, 1] for 80 mel bins
```

**Note:** Mel-spectrogram features do **not** typically use dynamic features, as the high-dimensional mel representation already captures temporal detail.

---

## Configuration Examples

### Example 1: Static-Only WORLD Features

Minimal configuration for compact feature representation without temporal derivatives:

```yaml
# nnsvs/bin/conf/prepare_features/acoustic/static_only.yaml
feature_type: world
mgc_order: 59
num_windows: 1  # Static only
dynamic_features_flags: [False, False, False, False]  # No deltas
relative_f0: false
vibrato_mode: none
sample_rate: 48000
frame_period: 5  # ms

# Resulting dimensions: 60 + 1 + 1 + 5 = 67 dims
```

**Use Case:** Training simple models, faster processing, lower memory usage.

Sources: [nnsvs/bin/conf/prepare_features/acoustic/static_only.yaml]()

### Example 2: WORLD Features with Dynamic Features

Full parametric representation with temporal dynamics:

```yaml
# nnsvs/bin/conf/prepare_features/acoustic/static_deltadelta.yaml
feature_type: world
mgc_order: 59
num_windows: 3  # Static + Delta + Delta-Delta
dynamic_features_flags: [True, True, False, True]  # VUV never has dynamics
relative_f0: false
vibrato_mode: none
sample_rate: 48000
frame_period: 5

# Resulting dimensions: 180 + 3 + 1 + 15 = 199 dims
```

**Use Case:** Standard parametric modeling, enables MLPG for smooth synthesis.

Sources: [nnsvs/bin/conf/prepare_features/acoustic/static_deltadelta.yaml]()

### Example 3: WORLD Features with Sine Vibrato

Explicit vibrato modeling with amplitude and frequency parameters:

```yaml
feature_type: world
mgc_order: 59
num_windows: 3
dynamic_features_flags: [True, True, False, True, True, False]
relative_f0: false
vibrato_mode: sine  # Adds 2 vibrato params + 1 flag
sample_rate: 48000

# Resulting dimensions: 180 + 3 + 1 + 15 + (2*3) + 1 = 206 dims
# Note: vibrato params get dynamics (2 params × 3 windows = 6 dims)
```

**Use Case:** Research on vibrato modeling, controllable synthesis.

Sources: [nnsvs/data/data_source.py:370-401]()

### Example 4: Mel-Spectrogram Features (48kHz)

Neural vocoder-compatible representation:

```yaml
# nnsvs/bin/conf/prepare_static_features/acoustic/melf0_48k.yaml
feature_type: melf0
num_mels: 80
fft_size: 1024
hop_size: 240
win_length: 960
fmin: 30
fmax: 24000  # sample_rate / 2
sample_rate: 48000
frame_period: 5  # Derived from hop_size

# Resulting dimensions: 80 + 1 + 1 = 82 dims (static only)
```

**Use Case:** End-to-end neural synthesis with neural vocoders (SiFiGAN, etc.).

Sources: [nnsvs/bin/conf/prepare_static_features/acoustic/melf0_48k.yaml]()

### Example 5: WORLD Features with Trajectory Smoothing

Post-processing for smoother parameter trajectories:

```yaml
feature_type: world
mgc_order: 59
trajectory_smoothing: true
trajectory_smoothing_cutoff: 50  # Hz for MGC/BAP
trajectory_smoothing_f0: true
trajectory_smoothing_cutoff_f0: 20  # Hz for F0
sample_rate: 48000

# Smoothing helps reduce artifacts from forced alignment
```

**Use Case:** Improving feature quality when forced alignment is imperfect.

Sources: [nnsvs/data/data_source.py:447-456](), [nnsvs/data/data_source.py:351-354]()

---

## Feature Type Selection Guidelines

**When to use WORLD Features:**
- Interpretable, controllable synthesis
- Lower computational cost during training
- Compatibility with traditional MLPG-based models
- Need for explicit vibrato or F0 manipulation
- Debugging and analysis of synthesis quality

**When to use Mel-Spectrogram Features:**
- End-to-end neural approaches
- Target is neural vocoder (SiFiGAN, uSFGAN)
- Fine-grained spectral detail required
- Research on attention-based or diffusion models

**Stream Size Reference Table:**

| Configuration | MGC/Mel | LF0 | VUV | BAP | Vib | Vib Flags | Total |
|--------------|---------|-----|-----|-----|-----|-----------|-------|
| WORLD static | 60 | 1 | 1 | 5 | - | - | **67** |
| WORLD dynamic | 180 | 3 | 1 | 15 | - | - | **199** |
| WORLD + diff vib (dynamic) | 180 | 3 | 1 | 15 | 3 | - | **202** |
| WORLD + sine vib (dynamic) | 180 | 3 | 1 | 15 | 6 | 1 | **206** |
| Mel-spec (80 bins) | 80 | 1 | 1 | - | - | - | **82** |

Sources: [nnsvs/util.py:70-110](), [nnsvs/bin/prepare_voc_features.py:72-84]()

---

# Page: Normalization and Scaling

# Normalization and Scaling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nnsvs/bin/conf/gen_static_features/__init__.py](nnsvs/bin/conf/gen_static_features/__init__.py)
- [nnsvs/bin/conf/gen_static_features/config.yaml](nnsvs/bin/conf/gen_static_features/config.yaml)
- [nnsvs/bin/conf/prepare_static_features/__init__.py](nnsvs/bin/conf/prepare_static_features/__init__.py)
- [nnsvs/bin/conf/prepare_static_features/acoustic/melf0_48k.yaml](nnsvs/bin/conf/prepare_static_features/acoustic/melf0_48k.yaml)
- [nnsvs/bin/conf/prepare_static_features/acoustic/static_deltadelta.yaml](nnsvs/bin/conf/prepare_static_features/acoustic/static_deltadelta.yaml)
- [nnsvs/bin/conf/prepare_static_features/acoustic/static_only.yaml](nnsvs/bin/conf/prepare_static_features/acoustic/static_only.yaml)
- [nnsvs/bin/conf/prepare_static_features/config.yaml](nnsvs/bin/conf/prepare_static_features/config.yaml)
- [nnsvs/bin/gen_static_features.py](nnsvs/bin/gen_static_features.py)
- [nnsvs/bin/prepare_static_features.py](nnsvs/bin/prepare_static_features.py)
- [nnsvs/bin/prepare_voc_features.py](nnsvs/bin/prepare_voc_features.py)
- [nnsvs/util.py](nnsvs/util.py)
- [recipes/_common/clean_checkpoint_state.py](recipes/_common/clean_checkpoint_state.py)
- [recipes/_common/scaler_joblib2npy_voc.py](recipes/_common/scaler_joblib2npy_voc.py)
- [recipes/_common/spsvs/anasyn.sh](recipes/_common/spsvs/anasyn.sh)
- [recipes/_common/spsvs/extract_static_scaler.py](recipes/_common/spsvs/extract_static_scaler.py)
- [recipes/_common/spsvs/feature_generation.sh](recipes/_common/spsvs/feature_generation.sh)
- [recipes/_common/spsvs/feature_generation2.sh](recipes/_common/spsvs/feature_generation2.sh)
- [recipes/_common/spsvs/multidb_feature_generation.sh](recipes/_common/spsvs/multidb_feature_generation.sh)
- [recipes/_common/spsvs/pack_model.sh](recipes/_common/spsvs/pack_model.sh)
- [recipes/_common/spsvs/prepare_postfilter.sh](recipes/_common/spsvs/prepare_postfilter.sh)
- [recipes/_common/spsvs/prepare_voc_features.sh](recipes/_common/spsvs/prepare_voc_features.sh)
- [recipes/_common/spsvs/run_common_steps_dev.sh](recipes/_common/spsvs/run_common_steps_dev.sh)
- [recipes/_common/spsvs/scaler_joblib2npy_voc.py](recipes/_common/spsvs/scaler_joblib2npy_voc.py)
- [recipes/_common/spsvs/synthesis.sh](recipes/_common/spsvs/synthesis.sh)
- [recipes/_common/spsvs/train_postfilter.sh](recipes/_common/spsvs/train_postfilter.sh)

</details>



This page documents the feature normalization and scaling system in NNSVS, which standardizes input and output features for training and inference. For information about feature extraction itself, see [Feature Extraction](#3.1). For multi-stream feature organization, see [Multi-stream Features](#3.4).

## Overview

Feature normalization is critical for neural network training stability and performance. NNSVS applies different scaling strategies to different feature types:

- **Input features** (linguistic/musical context): `MinMaxScaler` normalizes to [0, 1] range
- **Output features** (acoustic parameters): `StandardScaler` standardizes to zero mean and unit variance
- **Training phase**: Scalers stored as `.joblib` files (Python serialization)
- **Deployment phase**: Scalers converted to `.npy` arrays (numpy format) for faster loading

The normalization workflow spans three stages: fitting scalers on training data, applying normalization during preprocessing, and converting scalers for deployment.

Sources: [recipes/_common/spsvs/feature_generation.sh:32-71](), [nnsvs/util.py:272-319]()

---

## Scaler Classes

### StandardScaler

`StandardScaler` performs z-score normalization: `(x - mean) / scale`, where `scale = sqrt(variance)`.

```mermaid
graph TB
    Input["Input Features<br/>(T, D)"]
    Mean["mean_<br/>(1, D)"]
    Scale["scale_<br/>(1, D)"]
    Var["var_<br/>(1, D)"]
    
    Transform["transform()<br/>(x - mean_) / scale_"]
    InvTransform["inverse_transform()<br/>x * scale_ + mean_"]
    
    NormFeats["Normalized Features<br/>(T, D)"]
    OrigFeats["Original Features<br/>(T, D)"]
    
    Input --> Transform
    Mean --> Transform
    Scale --> Transform
    Transform --> NormFeats
    
    NormFeats --> InvTransform
    Mean --> InvTransform
    Scale --> InvTransform
    InvTransform --> OrigFeats
    
    Var -.-> |"stored but<br/>not used in<br/>transform"| Scale
```
**Figure 1: StandardScaler Architecture**

| Attribute | Type | Description |
|-----------|------|-------------|
| `mean_` | `np.ndarray` (1, D) | Mean of training features |
| `var_` | `np.ndarray` (1, D) | Variance of training features |
| `scale_` | `np.ndarray` (1, D) | Standard deviation (sqrt of variance) |

Sources: [nnsvs/util.py:272-293]()

### MinMaxScaler

`MinMaxScaler` performs min-max normalization to a specified range (default [0, 1]): `scale * x + min_`.

```mermaid
graph TB
    Input["Input Features<br/>(T, D)"]
    Min["min_<br/>(1, D)"]
    Scale["scale_<br/>(1, D)"]
    DataMin["data_min_<br/>(1, D)"]
    DataMax["data_max_<br/>(1, D)"]
    Range["feature_range<br/>(min, max)"]
    
    Transform["transform()<br/>scale_ * x + min_"]
    InvTransform["inverse_transform()<br/>(x - min_) / scale_"]
    
    NormFeats["Normalized Features<br/>(T, D)"]
    OrigFeats["Original Features<br/>(T, D)"]
    
    Input --> Transform
    Min --> Transform
    Scale --> Transform
    Transform --> NormFeats
    
    NormFeats --> InvTransform
    Min --> InvTransform
    Scale --> InvTransform
    InvTransform --> OrigFeats
    
    DataMin -.-> |"optional<br/>metadata"| Scale
    DataMax -.-> |"optional<br/>metadata"| Scale
    Range -.-> |"optional<br/>metadata"| Min
```
**Figure 2: MinMaxScaler Architecture**

| Attribute | Type | Description |
|-----------|------|-------------|
| `min_` | `np.ndarray` (1, D) | Minimum value after scaling |
| `scale_` | `np.ndarray` (1, D) | Scale factor applied to input |
| `data_min_` | `np.ndarray` (1, D) | Minimum of training features (optional) |
| `data_max_` | `np.ndarray` (1, D) | Maximum of training features (optional) |
| `feature_range` | tuple | Target range, e.g., (0, 1) |

Sources: [nnsvs/util.py:295-319]()

### PyTorchStandardScaler

PyTorch module version of `StandardScaler` with parameters stored as `nn.Parameter` for GPU compatibility.

| Method | Description |
|--------|-------------|
| `transform(x)` | Apply normalization: `(x - mean_) / scale_` |
| `inverse_transform(x)` | Reverse normalization: `x * scale_ + mean_` |

Sources: [nnsvs/util.py:252-270]()

---

## Training Workflow

### Stage 1: Fitting Scalers

Scalers are fitted on the training set features before model training begins.

```mermaid
graph LR
    TrainFeats["Training Features<br/>dump_org_dir/train/in_acoustic/*.npy<br/>dump_org_dir/train/out_acoustic/*.npy"]
    FindFiles["find command<br/>List all *feats.npy"]
    FitScaler["nnsvs-fit-scaler<br/>fit_scaler.py"]
    Joblib["Scaler Output<br/>dump_norm_dir/in_acoustic_scaler.joblib<br/>dump_norm_dir/out_acoustic_scaler.joblib"]
    
    TrainFeats --> FindFiles
    FindFiles --> FitScaler
    FitScaler --> Joblib
```
**Figure 3: Scaler Fitting Pipeline**

**Scaler Selection by Feature Type:**

| Feature Type | Scaler Class | Rationale |
|--------------|--------------|-----------|
| `in_timelag` | `MinMaxScaler` | Linguistic features have bounded ranges |
| `in_duration` | `MinMaxScaler` | Linguistic features have bounded ranges |
| `in_acoustic` | `MinMaxScaler` | Linguistic features have bounded ranges |
| `out_timelag` | `StandardScaler` | Time offsets can be positive/negative |
| `out_duration` | `StandardScaler` | Duration values benefit from zero-centering |
| `out_acoustic` | `StandardScaler` | Acoustic parameters (mgc, F0, etc.) |
| `out_postfilter` | `StandardScaler` | Residual corrections |

Sources: [recipes/_common/spsvs/feature_generation.sh:32-57]()

### Stage 2: Applying Normalization

After fitting, scalers normalize all datasets (train, dev, test).

```mermaid
graph TB
    subgraph "For each dataset"
        OrgFeats["Original Features<br/>dump_org_dir/\$s/in_acoustic/*.npy"]
        Scaler["Scaler<br/>dump_org_dir/in_acoustic_scaler.joblib"]
        Normalize["nnsvs-preprocess-normalize<br/>preprocess_normalize.py"]
        NormFeats["Normalized Features<br/>dump_norm_dir/\$s/in_acoustic/*.npy"]
        
        OrgFeats --> Normalize
        Scaler --> Normalize
        Normalize --> NormFeats
    end
    
    Train["train set"] --> OrgFeats
    Dev["dev set"] --> OrgFeats
    Test["test set"] --> OrgFeats
```
**Figure 4: Normalization Application**

The normalization command for each feature type:

```bash
nnsvs-preprocess-normalize \
    in_dir=$dump_org_dir/$s/${inout}_${typ}/ \
    scaler_path=$dump_org_dir/${inout}_${typ}_scaler.joblib \
    out_dir=$dump_norm_dir/$s/${inout}_${typ}/
```

Sources: [recipes/_common/spsvs/feature_generation.sh:59-71]()

---

## Static Scaler Extraction

For features with dynamic components (delta and delta-delta), NNSVS extracts a separate "static scaler" containing only the static feature dimensions. This is required for:

1. **Vocoder training**: Vocoders only use static features
2. **Post-filter preparation**: Post-filters operate on static features
3. **GV post-filtering**: Variance scaling requires static feature statistics

```mermaid
graph TB
    DynScaler["Dynamic Scaler<br/>out_acoustic_scaler.joblib<br/>(mean, var, scale)<br/>Dims: [mgc×3, lf0×3, vuv×1, bap×3]"]
    ModelConfig["Model Config<br/>model.yaml<br/>- stream_sizes<br/>- num_windows<br/>- has_dynamic_features"]
    Extract["extract_static_scaler()<br/>util.py:321-354"]
    StaticScaler["Static Scaler<br/>out_acoustic_static_scaler.joblib<br/>(mean, var, scale)<br/>Dims: [mgc×1, lf0×1, vuv×1, bap×1]"]
    
    DynScaler --> Extract
    ModelConfig --> Extract
    Extract --> StaticScaler
    
    GetStatic["get_static_features()<br/>Extract static dims from<br/>each stream"]
    
    Extract --> GetStatic
```
**Figure 5: Static Scaler Extraction Process**

**Extraction Logic:**

For each scaler attribute (`mean_`, `var_`, `scale_`):
1. Reshape to (1, 1, D) to add batch/time dimensions
2. Apply `get_static_features()` with stream configuration
3. Concatenate static streams back to (1, D)
4. Create new `StandardScaler` with static-only parameters

Sources: [nnsvs/util.py:321-354](), [recipes/_common/spsvs/extract_static_scaler.py:1-53]()

### Vocoder Scaler Conversion

For neural vocoder training, acoustic scalers are converted to vocoder input scalers by extracting relevant streams.

```mermaid
graph TB
    AcousticScaler["out_acoustic_scaler.joblib<br/>Streams: [mgc, lf0, vuv, bap]<br/>or [mel, lf0, vuv]"]
    Config["Configuration<br/>- sample_rate<br/>- mgc_order<br/>- feature_type<br/>- vibrato_mode"]
    Script["scaler_joblib2npy_voc.py"]
    
    GetStatic["get_static_features()<br/>Extract static components"]
    
    WORLD["WORLD Features<br/>→ [mgc, lf0, vuv, bap]"]
    MelF0["Mel Features<br/>→ [mel, lf0, vuv]"]
    
    VocScaler["in_vocoder_scaler_*.npy<br/>- in_vocoder_scaler_mean.npy<br/>- in_vocoder_scaler_scale.npy<br/>- in_vocoder_scaler_var.npy"]
    
    AcousticScaler --> Script
    Config --> Script
    Script --> GetStatic
    GetStatic --> WORLD
    GetStatic --> MelF0
    WORLD --> VocScaler
    MelF0 --> VocScaler
```
**Figure 6: Vocoder Scaler Conversion**

**Stream Extraction Logic:**

```
For WORLD features (4 streams):
  - Extract [mgc, lf0, vuv, bap]
  - Concatenate to single vector

For Mel-F0 features (3 streams):
  - Extract [mel, lf0, vuv]
  - Concatenate to single vector
```

Sources: [recipes/_common/scaler_joblib2npy_voc.py:1-118](), [recipes/_common/spsvs/prepare_voc_features.sh:65-70]()

---

## Deployment Conversion (Joblib to NPY)

For deployment in packed models, scalers are converted from `.joblib` (Python pickle) to `.npy` (NumPy array) format for:

- **Faster loading**: No unpickling overhead
- **Language independence**: NumPy format is widely supported
- **Smaller file size**: Raw arrays without Python object metadata

```mermaid
graph TB
    subgraph "Training Format (.joblib)"
        JoblibTL["in_timelag_scaler.joblib"]
        JoblibDur["in_duration_scaler.joblib"]
        JoblibAc["in_acoustic_scaler.joblib"]
        JoblibOut["out_*_scaler.joblib"]
    end
    
    subgraph "Conversion Script"
        Script["scaler_joblib2npy.py<br/>pack_model.sh:13-17"]
        Load["joblib.load()"]
        Extract["Extract mean_, scale_, var_<br/>or min_, scale_"]
        Save["np.save()"]
    end
    
    subgraph "Deployment Format (.npy)"
        NPYMean["in_timelag_scaler_mean.npy<br/>in_duration_scaler_mean.npy<br/>in_acoustic_scaler_mean.npy<br/>..."]
        NPYScale["in_timelag_scaler_scale.npy<br/>in_duration_scaler_scale.npy<br/>..."]
        NPYMin["in_timelag_scaler_min.npy<br/>... (MinMaxScaler only)"]
    end
    
    JoblibTL --> Script
    JoblibDur --> Script
    JoblibAc --> Script
    JoblibOut --> Script
    
    Script --> Load
    Load --> Extract
    Extract --> Save
    
    Save --> NPYMean
    Save --> NPYScale
    Save --> NPYMin
```
**Figure 7: Scaler Conversion for Deployment**

**Conversion Mapping:**

| Joblib Scaler Type | Output Files | Attributes |
|--------------------|--------------|------------|
| `StandardScaler` | `*_mean.npy`, `*_scale.npy`, `*_var.npy` | `mean_`, `scale_`, `var_` |
| `MinMaxScaler` | `*_min.npy`, `*_scale.npy` | `min_`, `scale_` |

Sources: [recipes/_common/spsvs/pack_model.sh:13-17]()

---

## File Organization and Naming Conventions

### Directory Structure

```
dump_org_dir/           # Original (unnormalized) features
├── train/
│   ├── in_timelag/
│   ├── out_timelag/
│   ├── in_duration/
│   ├── out_duration/
│   ├── in_acoustic/
│   └── out_acoustic/
└── dev/
    └── ...

dump_norm_dir/          # Normalized features + scalers
├── train/
│   ├── in_timelag/
│   ├── out_timelag/
│   └── ...
├── in_timelag_scaler.joblib
├── out_timelag_scaler.joblib
├── in_duration_scaler.joblib
├── out_duration_scaler.joblib
├── in_acoustic_scaler.joblib
├── out_acoustic_scaler.joblib
├── out_acoustic_static_scaler.joblib
├── in_vocoder_scaler_mean.npy
├── in_vocoder_scaler_scale.npy
└── in_vocoder_scaler_var.npy

packed_models/          # Deployment-ready model package
└── model_name/
    ├── in_timelag_scaler_mean.npy
    ├── in_timelag_scaler_min.npy
    ├── in_timelag_scaler_scale.npy
    ├── out_timelag_scaler_mean.npy
    ├── out_timelag_scaler_scale.npy
    ├── out_timelag_scaler_var.npy
    └── ... (all other scalers)
```

### Naming Convention

Scaler files follow the pattern: `{direction}_{model_type}_scaler{_attribute}.{extension}`

| Component | Values | Example |
|-----------|--------|---------|
| `direction` | `in`, `out` | `in` for model input, `out` for model output |
| `model_type` | `timelag`, `duration`, `acoustic`, `postfilter`, `vocoder` | Feature type |
| `attribute` | `mean`, `scale`, `var`, `min` | Scaler parameter |
| `extension` | `.joblib`, `.npy` | Training vs. deployment |

**Examples:**
- `in_acoustic_scaler.joblib` - Training format for acoustic model input
- `out_acoustic_scaler_mean.npy` - Deployment format for acoustic model output mean
- `in_vocoder_scaler_scale.npy` - Deployment format for vocoder input scale

Sources: [recipes/_common/spsvs/feature_generation.sh:32-71](), [recipes/_common/spsvs/pack_model.sh:13-17]()

---

## Usage in Generation Pipeline

During inference, scalers are loaded and applied at each stage:

```mermaid
graph LR
    Input["Raw Input<br/>Linguistic Features"]
    
    InScale["Input Scaler<br/>in_*_scaler_*.npy<br/>normalize()"]
    
    Model["Neural Network<br/>timelag/duration/acoustic"]
    
    OutScale["Output Scaler<br/>out_*_scaler_*.npy<br/>denormalize()"]
    
    Output["Raw Output<br/>Time-lag/Duration/Acoustic"]
    
    Input --> InScale
    InScale --> Model
    Model --> OutScale
    OutScale --> Output
```
**Figure 8: Scaler Application During Inference**

Scalers are loaded from `.npy` files and instantiated as `StandardScaler` or `MinMaxScaler` objects:

```python
# Load from .npy files
mean = np.load("in_acoustic_scaler_mean.npy")
scale = np.load("in_acoustic_scaler_scale.npy")
var = np.load("in_acoustic_scaler_var.npy")  # For StandardScaler

# Create scaler instance
scaler = StandardScaler(mean, var, scale)

# Apply normalization
normalized = scaler.transform(features)

# Apply denormalization
original = scaler.inverse_transform(normalized)
```

Sources: [nnsvs/util.py:272-293](), [nnsvs/bin/gen_static_features.py:133-156]()

---

## Special Cases

### External Scaler Support

NNSVS supports using pre-fitted scalers from another model (transfer learning):

```bash
nnsvs-fit-scaler \
    list_path=train_list.txt \
    scaler._target_=sklearn.preprocessing.StandardScaler \
    out_path=out_acoustic_scaler.joblib \
    external_scaler=/path/to/base_model/out_acoustic_scaler.joblib
```

When `external_scaler` is provided, the new scaler uses statistics from the external scaler instead of computing from the current dataset.

Sources: [recipes/_common/spsvs/feature_generation.sh:44-48]()

### GV Post-filter Normalization

Global Variance (GV) post-filtering uses static scaler variance for variance scaling:

```python
# Extract static scaler variance
static_scaler = extract_static_scaler(out_scaler, model_config)

# Apply variance scaling to mgc
mgc = variance_scaling(
    static_scaler.var_.reshape(-1)[:mgc_end_dim],
    mgc,
    offset=mgc_offset
)
```

Sources: [nnsvs/bin/gen_static_features.py:156-202]()

### Multi-stream MLPG Integration

For models predicting dynamic features, scalers provide variance information for MLPG:

```python
# Denormalize predictions
max_mu = out_scaler.inverse_transform(max_mu.squeeze(0).cpu().data.numpy())

# Compute variance in original space
max_sigma_sq = max_sigma.squeeze(0).cpu().data.numpy() ** 2 * out_scaler.var_

# Apply MLPG with denormalized variance
out_feats = multi_stream_mlpg(
    max_mu,
    max_sigma_sq,
    get_windows(model_config.num_windows),
    model_config.stream_sizes,
    model_config.has_dynamic_features
)
```

The variance (`out_scaler.var_`) is used to transform the predicted sigma from normalized space back to original space before MLPG.

Sources: [nnsvs/bin/gen_static_features.py:42-56]()

---

# Page: Multi-stream Features

# Multi-stream Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nnsvs/base.py](nnsvs/base.py)
- [nnsvs/bin/conf/gen_static_features/__init__.py](nnsvs/bin/conf/gen_static_features/__init__.py)
- [nnsvs/bin/conf/gen_static_features/config.yaml](nnsvs/bin/conf/gen_static_features/config.yaml)
- [nnsvs/bin/conf/prepare_static_features/__init__.py](nnsvs/bin/conf/prepare_static_features/__init__.py)
- [nnsvs/bin/conf/prepare_static_features/acoustic/melf0_48k.yaml](nnsvs/bin/conf/prepare_static_features/acoustic/melf0_48k.yaml)
- [nnsvs/bin/conf/prepare_static_features/acoustic/static_deltadelta.yaml](nnsvs/bin/conf/prepare_static_features/acoustic/static_deltadelta.yaml)
- [nnsvs/bin/conf/prepare_static_features/acoustic/static_only.yaml](nnsvs/bin/conf/prepare_static_features/acoustic/static_only.yaml)
- [nnsvs/bin/conf/prepare_static_features/config.yaml](nnsvs/bin/conf/prepare_static_features/config.yaml)
- [nnsvs/bin/gen_static_features.py](nnsvs/bin/gen_static_features.py)
- [nnsvs/bin/generate.py](nnsvs/bin/generate.py)
- [nnsvs/bin/prepare_static_features.py](nnsvs/bin/prepare_static_features.py)
- [nnsvs/bin/prepare_voc_features.py](nnsvs/bin/prepare_voc_features.py)
- [nnsvs/bin/synthesis.py](nnsvs/bin/synthesis.py)
- [nnsvs/bin/train.py](nnsvs/bin/train.py)
- [nnsvs/gen.py](nnsvs/gen.py)
- [nnsvs/mdn.py](nnsvs/mdn.py)
- [nnsvs/model.py](nnsvs/model.py)
- [nnsvs/multistream.py](nnsvs/multistream.py)
- [nnsvs/train_util.py](nnsvs/train_util.py)
- [nnsvs/util.py](nnsvs/util.py)
- [tests/test_mdn.py](tests/test_mdn.py)

</details>



This page documents the organization, processing, and usage of multi-stream acoustic features in NNSVS. Multi-stream features refer to the structured representation of acoustic parameters as separate "streams" (e.g., spectral envelope, F0, aperiodicity) that can be processed independently or jointly.

For information about the extraction of these features from audio, see [Feature Extraction](#3.1). For details on the types of acoustic features (WORLD vs mel-spectrogram), see [Feature Types](#3.2). For information about acoustic model architectures that predict these features, see [Acoustic Models](#2.4).

## Stream Organization

Acoustic features in NNSVS are organized into multiple streams, where each stream represents a distinct acoustic property. The concatenated features are split into these streams for processing.

### Common Stream Configurations

**WORLD-based Features (4 streams)**

| Stream Index | Feature | Typical Dimension | Description |
|--------------|---------|-------------------|-------------|
| 0 | MGC | 60 (59th order) | Mel-generalized cepstral coefficients (spectral envelope) |
| 1 | lf0 | 1 | Continuous log-fundamental frequency |
| 2 | V/UV | 1 | Voiced/unvoiced binary flag |
| 3 | BAP | 5 (48kHz) | Band aperiodicity parameters |

**Mel-spectrogram Features (3 streams)**

| Stream Index | Feature | Typical Dimension | Description |
|--------------|---------|-------------------|-------------|
| 0 | Mel | 80 | Mel-spectrogram features |
| 1 | lf0 | 1 | Continuous log-fundamental frequency |
| 2 | V/UV | 1 | Voiced/unvoiced binary flag |

The stream configuration is typically specified in model configuration files via `stream_sizes` and `has_dynamic_features` parameters.

**Multi-stream Organization Diagram**

```mermaid
graph TB
    subgraph "Concatenated Features (T x D)"
        ConcatFeats["Acoustic Features<br/>(T x 199)"]
    end
    
    subgraph "Stream Splitting"
        SplitFunc["split_streams()"]
        StreamSizes["stream_sizes = [180, 3, 1, 15]"]
    end
    
    subgraph "Individual Streams"
        MGC["Stream 0: MGC<br/>(T x 180)<br/>static + Δ + ΔΔ"]
        LF0["Stream 1: lf0<br/>(T x 3)<br/>static + Δ + ΔΔ"]
        VUV["Stream 2: V/UV<br/>(T x 1)<br/>static only"]
        BAP["Stream 3: BAP<br/>(T x 15)<br/>static + Δ + ΔΔ"]
    end
    
    ConcatFeats --> SplitFunc
    StreamSizes --> SplitFunc
    SplitFunc --> MGC
    SplitFunc --> LF0
    SplitFunc --> VUV
    SplitFunc --> BAP
```

Sources: [nnsvs/multistream.py:70-91](), [nnsvs/util.py:70-110]()

## Static vs Dynamic Features

Many streams can include **dynamic features** (delta and delta-delta coefficients) in addition to static features. This provides temporal context during training and enables smoother parameter trajectories through Maximum Likelihood Parameter Generation (MLPG).

### Window Configuration

The number of feature windows determines the feature representation:

- `num_windows = 1`: Static features only (dimension = D)
- `num_windows = 2`: Static + Delta (dimension = 2D)
- `num_windows = 3`: Static + Delta + Delta-Delta (dimension = 3D)

Delta windows are defined in [nnsvs/multistream.py:8-26]():

```python
def get_windows(num_window=1):
    windows = [(0, 0, np.array([1.0]))]           # Static
    if num_window >= 2:
        windows.append((1, 1, np.array([-0.5, 0.0, 0.5])))  # Delta
    if num_window >= 3:
        windows.append((1, 1, np.array([1.0, -2.0, 1.0])))  # Delta-Delta
    return windows
```

### has_dynamic_features Flag

Each stream can independently specify whether it includes dynamic features via the `has_dynamic_features` configuration:

```yaml
# Example: WORLD features with dynamic features
stream_sizes: [180, 3, 1, 15]  # [mgc*3, lf0*3, vuv*1, bap*3]
has_dynamic_features: [True, True, False, True]  # V/UV has no dynamics
num_windows: 3
```

This configuration means:
- MGC: 60 static + 60 delta + 60 delta-delta = 180 dimensions
- lf0: 1 static + 1 delta + 1 delta-delta = 3 dimensions
- V/UV: 1 static only = 1 dimension
- BAP: 5 static + 5 delta + 5 delta-delta = 15 dimensions

Sources: [nnsvs/multistream.py:8-26](), [nnsvs/bin/conf/prepare_static_features/acoustic/static_deltadelta.yaml:40-44]()

## Stream Utility Functions

The `nnsvs.multistream` module provides utilities for manipulating multi-stream features.

### split_streams()

Splits concatenated features into individual streams based on `stream_sizes`.

```python
def split_streams(inputs, stream_sizes=None):
    """Split streams from multi-stream features
    
    Args:
        inputs: (B, T, D) or (T, D) array
        stream_sizes: list of stream dimensions
        
    Returns:
        list of stream tensors/arrays
    """
```

**Usage Example:**
```python
# inputs shape: (B, T, 199) with stream_sizes=[180, 3, 1, 15]
streams = split_streams(inputs, stream_sizes=[180, 3, 1, 15])
# streams[0]: (B, T, 180) - MGC with dynamics
# streams[1]: (B, T, 3) - lf0 with dynamics
# streams[2]: (B, T, 1) - V/UV
# streams[3]: (B, T, 15) - BAP with dynamics
```

Sources: [nnsvs/multistream.py:70-91]()

### select_streams()

Selectively extracts and optionally concatenates specific streams.

```python
def select_streams(inputs, stream_sizes=None, streams=None, concat=True):
    """Select streams from multi-stream features
    
    Args:
        inputs: input features
        stream_sizes: list of stream dimensions
        streams: boolean list indicating which streams to select
        concat: whether to concatenate selected streams
        
    Returns:
        selected streams (concatenated or as list)
    """
```

This is useful for training models on subsets of streams or filtering during data loading.

Sources: [nnsvs/multistream.py:29-68]()

### get_static_features()

Extracts only the static components from features that include dynamics.

```python
def get_static_features(inputs, num_windows, stream_sizes=None, 
                       has_dynamic_features=None, streams=None):
    """Get static features from static+dynamic features
    
    Args:
        inputs: (B, T, D) features with potential dynamics
        num_windows: number of windows (1, 2, or 3)
        stream_sizes: dimension of each stream (with dynamics)
        has_dynamic_features: flags for each stream
        
    Returns:
        list of static-only features for each stream
    """
```

For streams with `has_dynamic_features=True` and `num_windows=3`, this extracts the first `D/3` dimensions.

Sources: [nnsvs/multistream.py:116-163]()

### get_static_stream_sizes()

Computes the dimensions of static-only features for each stream.

```python
def get_static_stream_sizes(stream_sizes, has_dynamic_features, num_windows):
    """Get stream sizes for static features
    
    Args:
        stream_sizes: full stream sizes (with dynamics)
        has_dynamic_features: boolean array per stream
        num_windows: number of windows
        
    Returns:
        numpy array of static stream sizes
    """
```

**Example:**
```python
# Input: stream_sizes=[180, 3, 1, 15], has_dynamic_features=[T, T, F, T], num_windows=3
static_sizes = get_static_stream_sizes([180, 3, 1, 15], [True, True, False, True], 3)
# Output: [60, 1, 1, 5] - static dimensions only
```

Sources: [nnsvs/multistream.py:94-113]()

## Maximum Likelihood Parameter Generation (MLPG)

MLPG is a critical post-processing step that converts predicted static+dynamic features into smooth static trajectories. This addresses the **over-smoothing problem** where independently predicted delta features may be inconsistent with the predicted static features.

### MLPG Algorithm

**MLPG Process Flow**

```mermaid
graph LR
    subgraph "Model Output"
        PredMu["Predicted Mean μ<br/>(static + Δ + ΔΔ)"]
        PredVar["Predicted Variance σ²<br/>(static + Δ + ΔΔ)"]
    end
    
    subgraph "Denormalization"
        Denorm["Apply inverse transform<br/>using out_scaler"]
    end
    
    subgraph "MLPG Processing"
        Windows["Delta Windows<br/>W₀, W₁, W₂"]
        MLPG["multi_stream_mlpg()<br/>Maximum Likelihood<br/>Parameter Generation"]
    end
    
    subgraph "Output"
        StaticOut["Smooth Static Features<br/>(static only)"]
    end
    
    PredMu --> Denorm
    PredVar --> Denorm
    Denorm --> MLPG
    Windows --> MLPG
    MLPG --> StaticOut
```

Sources: [nnsvs/multistream.py:166-224](), [nnsvs/gen.py:609-638]()

### multi_stream_mlpg()

The core MLPG function processes each stream independently based on its `has_dynamic_features` flag.

```python
def multi_stream_mlpg(inputs, variances, windows, 
                     stream_sizes=None, has_dynamic_features=None, streams=None):
    """Split streams and apply MLPG if stream has dynamic features
    
    Args:
        inputs: (T, D) predicted features with dynamics
        variances: (T, D) or (D,) variance of features
        windows: delta windows from get_windows()
        stream_sizes: dimension of each stream
        has_dynamic_features: flags indicating which streams have dynamics
        
    Returns:
        (T, static_D) concatenated static features
    """
```

**Processing per stream:**

1. **If `has_dynamic_features=True`**: Apply MLPG using `nnmnkwii.paramgen.mlpg()` to generate smooth static trajectory
2. **If `has_dynamic_features=False`**: Return features as-is (already static)

The MLPG algorithm solves:

```
c* = argmax_c p(c | o, σ²)
```

where:
- `c*` is the optimal static feature sequence
- `o` is the observed (predicted) static+dynamic features
- `σ²` is the variance

This is solved via maximum likelihood using the delta windows as constraints.

Sources: [nnsvs/multistream.py:166-224]()

### Usage in Generation

MLPG is applied during acoustic feature prediction for probabilistic and deterministic models:

**Probabilistic Models (MDN-based):**

```python
# From nnsvs/gen.py:593-617
if acoustic_model.prediction_type() == PredictionType.PROBABILISTIC:
    max_mu, max_sigma = acoustic_model.inference(x, [x.shape[1]])
    
    if np.any(acoustic_config.has_dynamic_features):
        # Denormalize
        max_sigma_sq = max_sigma.squeeze(0).cpu().numpy() ** 2 * acoustic_out_scaler.var_
        max_mu = acoustic_out_scaler.inverse_transform(max_mu.squeeze(0).cpu().numpy())
        
        # Apply MLPG
        pred_acoustic = multi_stream_mlpg(
            max_mu, max_sigma_sq,
            get_windows(acoustic_config.num_windows),
            acoustic_config.stream_sizes,
            acoustic_config.has_dynamic_features
        )
```

**Deterministic Models:**

```python
# From nnsvs/gen.py:624-638
else:
    pred_acoustic = acoustic_model.inference(x, [x.shape[1]]).squeeze(0).cpu().numpy()
    pred_acoustic = acoustic_out_scaler.inverse_transform(pred_acoustic)
    
    if np.any(acoustic_config.has_dynamic_features):
        pred_acoustic = multi_stream_mlpg(
            pred_acoustic, acoustic_out_scaler.var_,
            get_windows(acoustic_config.num_windows),
            acoustic_config.stream_sizes,
            acoustic_config.has_dynamic_features
        )
```

Sources: [nnsvs/gen.py:593-638](), [nnsvs/bin/generate.py:52-96]()

## Usage in Training

### Stream-wise Loss Computation

Training can compute losses independently for each stream with optional weighting, specified via `stream_wise_loss` configuration.

**Training Loss Computation Diagram**

```mermaid
graph TB
    subgraph "Model Forward Pass"
        Input["Input Features<br/>(B, T, D_in)"]
        Model["Acoustic Model"]
        Output["Predicted Output<br/>(B, T, D_out)"]
    end
    
    subgraph "Stream-wise Loss"
        SplitPred["split_streams(pred, stream_sizes)"]
        SplitGT["split_streams(target, stream_sizes)"]
        
        Loss0["Loss Stream 0<br/>(MGC)<br/>weight: w₀"]
        Loss1["Loss Stream 1<br/>(lf0)<br/>weight: w₁"]
        Loss2["Loss Stream 2<br/>(V/UV)<br/>weight: w₂"]
        Loss3["Loss Stream 3<br/>(BAP)<br/>weight: w₃"]
        
        WeightedSum["Weighted Sum<br/>L = Σ wᵢ × Lᵢ"]
    end
    
    Input --> Model
    Model --> Output
    Output --> SplitPred
    SplitPred --> Loss0
    SplitPred --> Loss1
    SplitPred --> Loss2
    SplitPred --> Loss3
    
    SplitGT --> Loss0
    SplitGT --> Loss1
    SplitGT --> Loss2
    SplitGT --> Loss3
    
    Loss0 --> WeightedSum
    Loss1 --> WeightedSum
    Loss2 --> WeightedSum
    Loss3 --> WeightedSum
```

Sources: [nnsvs/bin/train.py:100-117]()

### Implementation in train_step()

The training loop in [nnsvs/bin/train.py:46-135]() implements stream-wise loss:

```python
if stream_wise_loss:
    w = get_stream_weight(stream_weights, stream_sizes).to(device)
    streams = split_streams(out_feats, stream_sizes)
    pred_streams = split_streams(pred_out_feats, stream_sizes)
    loss = 0
    for pred_stream, stream, sw in zip(pred_streams, streams, w):
        loss += sw * criterion(
            pred_stream.masked_select(mask), 
            stream.masked_select(mask)
        ).mean()
```

### Stream Weight Calculation

If `stream_weights` is not explicitly provided, weights are computed proportionally to stream sizes:

```python
# From nnsvs/train_util.py:607-614
def get_stream_weight(stream_weights, stream_sizes):
    if stream_weights is not None:
        return torch.tensor(stream_weights)
    
    S = sum(stream_sizes)
    w = torch.tensor(stream_sizes).float() / S
    return w
```

This ensures larger streams (e.g., MGC with 180 dims) don't dominate the loss over smaller streams (e.g., lf0 with 3 dims).

Sources: [nnsvs/train_util.py:607-614](), [nnsvs/bin/train.py:100-117]()

### Collate Function Stream Selection

During data loading, the `collate_fn_default` can select specific streams for training:

```python
# From nnsvs/train_util.py:303-356
def collate_fn_default(batch, reduction_factor=1, stream_sizes=None, streams=None):
    # ... padding logic ...
    
    if stream_sizes is not None:
        assert streams is not None
        y_batch = torch.stack([
            torch.from_numpy(
                pad_2d(
                    ensure_divisible_by(
                        select_streams(x[1], stream_sizes, streams),
                        reduction_factor
                    ),
                    max_len
                )
            )
            for x in batch
        ])
```

This allows training on subsets of streams (e.g., training a post-filter only on MGC and BAP).

Sources: [nnsvs/train_util.py:303-356]()

## Usage in Inference and Synthesis

### Acoustic Feature Generation Pipeline

The complete flow from model prediction to vocoder-ready features involves several multi-stream operations:

**Synthesis Multi-stream Processing Flow**

```mermaid
graph TB
    subgraph "Acoustic Prediction"
        Labels["Duration-modified<br/>HTS Labels"]
        PredictAcoustic["predict_acoustic()<br/>Model inference"]
        RawFeats["Raw Features<br/>(static + dynamics)"]
    end
    
    subgraph "Post-processing"
        PostprocessAcoustic["postprocess_acoustic()<br/>Stream splitting + MLPG"]
        StaticFeats["Static Features"]
        SplitStreams["split_streams()"]
    end
    
    subgraph "Individual Streams"
        MGC["MGC<br/>(60 dims)"]
        LF0["lf0<br/>(1 dim)"]
        VUV["V/UV<br/>(1 dim)"]
        BAP["BAP<br/>(5 dims)"]
    end
    
    subgraph "Vocoder Preparation"
        PostFilter["Optional:<br/>GV post-filter"]
        Trajectory["Trajectory<br/>Smoothing"]
        VocoderFeats["Features for<br/>Vocoder"]
    end
    
    Labels --> PredictAcoustic
    PredictAcoustic --> RawFeats
    RawFeats --> PostprocessAcoustic
    PostprocessAcoustic --> StaticFeats
    StaticFeats --> SplitStreams
    
    SplitStreams --> MGC
    SplitStreams --> LF0
    SplitStreams --> VUV
    SplitStreams --> BAP
    
    MGC --> PostFilter
    LF0 --> Trajectory
    VUV --> VocoderFeats
    BAP --> PostFilter
    
    PostFilter --> VocoderFeats
    Trajectory --> VocoderFeats
```

Sources: [nnsvs/gen.py:509-640](), [nnsvs/bin/synthesis.py:129-171]()

### Static Feature Extraction for Vocoders

Neural vocoders require static-only features. The `prepare_voc_features.py` script extracts static features from acoustic model outputs:

```python
# From nnsvs/bin/prepare_voc_features.py:17-56
def _prepare_voc_features(in_dir, out_dir, utt_id, num_windows, 
                         stream_sizes, has_dynamic_features):
    feats = np.load(join(in_dir, utt_id + "-feats.npy"))
    
    # Extract static features
    streams = get_static_features(
        feats.reshape(1, -1, feats.shape[-1]),
        num_windows, stream_sizes, has_dynamic_features
    )
    
    # Remove batch axis
    streams = list(map(lambda x: x.squeeze(0), streams))
    
    if len(streams) >= 4:
        mgc, lf0, vuv, bap = streams[0], streams[1], streams[2], streams[3]
        voc_feats = np.hstack((mgc, lf0, vuv, bap)).astype(np.float32)
    elif len(streams) == 3:
        mel, lf0, vuv = streams[0], streams[1], streams[2]
        voc_feats = np.hstack((mel, lf0, vuv)).astype(np.float32)
```

This ensures the vocoder receives features in the expected format (static-only, concatenated streams).

Sources: [nnsvs/bin/prepare_voc_features.py:17-56]()

### Extract Static Scaler

For GV post-filtering and other post-processing, a static-only version of the output scaler is needed:

```python
# From nnsvs/util.py:321-353
def extract_static_scaler(out_scaler, model_config):
    """Extract scaler for static features"""
    mean_ = get_static_features(
        out_scaler.mean_.reshape(1, 1, -1),
        model_config.num_windows,
        model_config.stream_sizes,
        model_config.has_dynamic_features
    )
    mean_ = np.concatenate(mean_, -1).reshape(1, -1)
    
    # Similar for var_ and scale_
    # ...
    
    static_scaler = StandardScaler(mean_, var_, scale_)
    return static_scaler
```

This is used in [nnsvs/bin/synthesis.py:72-74]() and [nnsvs/bin/gen_static_features.py:135-156]().

Sources: [nnsvs/util.py:321-353](), [nnsvs/bin/synthesis.py:72-74]()

## Configuration Examples

### WORLD Features with Dynamics

```yaml
# From acoustic model config
stream_sizes: [180, 3, 1, 15]  # mgc*3, lf0*3, vuv, bap*3
has_dynamic_features: [True, True, False, True]
num_windows: 3
```

This configuration results in:
- Total output dimension: 180 + 3 + 1 + 15 = 199
- Static-only dimension: 60 + 1 + 1 + 5 = 67

Sources: [nnsvs/bin/conf/prepare_static_features/acoustic/static_deltadelta.yaml:40-44]()

### Mel-spectrogram Features (Static Only)

```yaml
stream_sizes: [80, 1, 1]  # mel, lf0, vuv (all static)
has_dynamic_features: [False, False, False]
num_windows: 1
```

This configuration results in:
- Total output dimension: 80 + 1 + 1 = 82
- Static-only dimension: 82 (same, no dynamics)

Sources: [nnsvs/bin/conf/prepare_static_features/acoustic/static_only.yaml:40-44]()

### Custom Stream Weights for Training

```yaml
# In model config
stream_sizes: [180, 3, 1, 15]
stream_weights: [0.5, 0.3, 0.1, 0.1]  # Custom weights emphasizing MGC and lf0
```

If not specified, weights default to proportional: `[180/199, 3/199, 1/199, 15/199]`.

Sources: [nnsvs/train_util.py:607-614]()

---

# Page: Training

# Training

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



## Purpose and Scope

This page documents the training infrastructure in NNSVS, covering the complete workflow from data loading to model checkpointing. It explains how models are trained, how losses are computed for different prediction types, and how the configuration system works.

For information about:
- Model architectures and their implementations, see [Core Architecture](#2)
- Data preprocessing and feature extraction, see [Data Pipeline](#3)
- Using trained models for synthesis, see [Synthesis and Generation](#5)
- Running complete training workflows, see [Recipe System](#6)

## Training Workflow

```mermaid
graph TB
    subgraph "Configuration"
        HydraConfig["Hydra Config<br/>config.yaml"]
        ModelConfig["Model Config<br/>model/*.yaml"]
        DataConfig["Data Config<br/>data/*.yaml"]
        TrainConfig["Train Config<br/>train/*.yaml"]
    end
    
    subgraph "Setup Phase"
        LoadConfig["Load Configuration<br/>setup()"]
        InitModel["Instantiate Model<br/>hydra.utils.instantiate()"]
        InitOptim["Initialize Optimizer<br/>optim.Adam, etc."]
        InitScheduler["Initialize LR Scheduler<br/>ExponentialLR, etc."]
        LoadScalers["Load Scalers<br/>joblib.load()"]
    end
    
    subgraph "Data Loading"
        Dataset["Dataset<br/>train_util.Dataset"]
        BatchSampler["Batch Sampler<br/>batch_by_size()"]
        DataLoader["DataLoader<br/>collate_fn"]
        Batches["Batches<br/>(x, y, lengths)"]
    end
    
    subgraph "Training Loop"
        Epoch["For Each Epoch"]
        TrainPhase["Training Phase"]
        DevPhase["Dev Phase"]
        Forward["Forward Pass<br/>model(x, lengths)"]
        ComputeLoss["Compute Loss<br/>by PredictionType"]
        Backward["Backward Pass<br/>loss.backward()"]
        OptimStep["Optimizer Step<br/>optimizer.step()"]
        SchedulerStep["Scheduler Step<br/>lr_scheduler.step()"]
    end
    
    subgraph "Monitoring"
        TensorBoard["TensorBoard<br/>SummaryWriter"]
        MLflow["MLflow<br/>mlflow.log_metric()"]
        Metrics["Compute Metrics<br/>RMSE, MCD"]
    end
    
    subgraph "Checkpointing"
        SaveBest["Save Best Model<br/>best_loss.pth"]
        SaveInterval["Save Interval<br/>epoch*.pth"]
        SaveLatest["Save Latest<br/>latest.pth"]
    end
    
    HydraConfig --> LoadConfig
    ModelConfig --> LoadConfig
    DataConfig --> LoadConfig
    TrainConfig --> LoadConfig
    
    LoadConfig --> InitModel
    LoadConfig --> InitOptim
    LoadConfig --> InitScheduler
    LoadConfig --> LoadScalers
    
    LoadConfig --> Dataset
    Dataset --> BatchSampler
    BatchSampler --> DataLoader
    DataLoader --> Batches
    
    InitModel --> Epoch
    InitOptim --> Epoch
    InitScheduler --> Epoch
    Batches --> Epoch
    
    Epoch --> TrainPhase
    Epoch --> DevPhase
    TrainPhase --> Forward
    DevPhase --> Forward
    Forward --> ComputeLoss
    ComputeLoss --> Backward
    Backward --> OptimStep
    OptimStep --> Metrics
    
    Metrics --> TensorBoard
    Metrics --> MLflow
    
    Epoch --> SchedulerStep
    DevPhase --> SaveBest
    Epoch --> SaveInterval
    Epoch --> SaveLatest
```

**Sources:** [nnsvs/train_util.py:656-785](), [nnsvs/bin/train.py:138-260]()

## Configuration with Hydra

NNSVS uses [Hydra](https://hydra.cc/) for hierarchical configuration management. Configurations are organized into separate YAML files for modularity and composability.

### Configuration Structure

```mermaid
graph TB
    ConfigYAML["config.yaml<br/>Recipe-level config"]
    
    subgraph "Model Configs"
        TimelagModel["timelag/model/<br/>timelag_mdn.yaml"]
        DurationModel["duration/model/<br/>duration_mdn.yaml"]
        AcousticModel["acoustic/model/<br/>acoustic_resf0.yaml"]
    end
    
    subgraph "Data Configs"
        TimelagData["timelag/data/<br/>myconfig.yaml"]
        DurationData["duration/data/<br/>myconfig.yaml"]
        AcousticData["acoustic/data/<br/>myconfig.yaml"]
    end
    
    subgraph "Train Configs"
        TimelagTrain["timelag/train/<br/>myconfig.yaml"]
        DurationTrain["duration/train/<br/>myconfig.yaml"]
        AcousticTrain["acoustic/train/<br/>myconfig.yaml"]
    end
    
    ConfigYAML --> TimelagModel
    ConfigYAML --> DurationModel
    ConfigYAML --> AcousticModel
    
    ConfigYAML --> TimelagData
    ConfigYAML --> DurationData
    ConfigYAML --> AcousticData
    
    ConfigYAML --> TimelagTrain
    ConfigYAML --> DurationTrain
    ConfigYAML --> AcousticTrain
```

### Key Configuration Parameters

| Parameter | Location | Description |
|-----------|----------|-------------|
| `_target_` | model/*.yaml | Fully qualified class name for instantiation |
| `nepochs` | train/*.yaml | Number of training epochs |
| `max_train_steps` | train/*.yaml | Maximum training steps (-1 for epoch-based) |
| `batch_size` | data/*.yaml | Fixed batch size (if batch_max_frames = 0) |
| `batch_max_frames` | data/*.yaml | Dynamic batch size by max frames |
| `feats_criterion` | train/*.yaml | Loss function: "mse" or "l1" |
| `use_amp` | train/*.yaml | Enable mixed precision training |
| `checkpoint_epoch_interval` | train/*.yaml | Interval for saving checkpoints |

### Model Instantiation

Models are instantiated using Hydra's `instantiate` function based on the `_target_` specification:

```yaml
# Example model config
netG:
  _target_: nnsvs.model.MDNv2
  in_dim: 300
  hidden_dim: 256
  out_dim: 3
  num_layers: 3
  dropout: 0.5
  num_gaussians: 8
  dim_wise: True
```

This configuration is loaded and the model is created via:
```python
model = hydra.utils.instantiate(config.model.netG)
```

**Sources:** [nnsvs/train_util.py:704](), [nnsvs/bin/train.py:263-264]()

## Data Loading and Batching

### Dataset Class

The `Dataset` class handles loading of input-output feature pairs from disk with optional caching:

```mermaid
graph LR
    Files["Feature Files<br/>*-feats.npy"]
    Dataset["Dataset<br/>__getitem__()"]
    Cache["In-Memory Cache<br/>Manager.list()"]
    Batch["Batched Data<br/>(x, y, lengths)"]
    
    Files --> Dataset
    Dataset --> Cache
    Cache --> Dataset
    Dataset --> Batch
```

**Key Features:**
- Lazy loading from `.npy` files
- Optional multiprocessing-safe caching via `Manager`
- Length-based sorting for efficient packing
- Filtering of long sequences to avoid OOM

**Sources:** [nnsvs/train_util.py:222-283]()

### Dynamic Batching

NNSVS supports dynamic batching via `batch_by_size()` to maximize GPU utilization while avoiding memory overflow:

```mermaid
graph TB
    Indices["Sorted Indices<br/>by sequence length"]
    NumTokens["num_tokens_fn<br/>Get sequence length"]
    BatchBySize["batch_by_size()"]
    Batches["Variable-size Batches<br/>Max tokens constraint"]
    
    Indices --> BatchBySize
    NumTokens --> BatchBySize
    BatchBySize --> Batches
    
    MaxTokens["max_tokens<br/>Max frames per batch"]
    MaxSentences["max_sentences<br/>Max sequences per batch"]
    
    MaxTokens --> BatchBySize
    MaxSentences --> BatchBySize
```

**Algorithm:**
1. Sort sequences by length
2. Group sequences until `max_tokens` or `max_sentences` is reached
3. Ensure batch size is multiple of `required_batch_size_multiple` (for DDP)

**Sources:** [nnsvs/train_util.py:162-219]()

### Collate Functions

| Function | Purpose | Features |
|----------|---------|----------|
| `collate_fn_default` | Standard padding | Pads to max length in batch |
| `collate_fn_random_segments` | Fixed-length segments | Random cropping for memory efficiency |

**Sources:** [nnsvs/train_util.py:303-396]()

## Training Loop and Loss Computation

### Main Training Loop

The training loop is implemented in `train_loop()` and follows this structure:

```mermaid
graph TB
    StartEpoch["Start Epoch Loop"]
    PhaseLoop["For phase in train/dev"]
    SetEpoch["Set Sampler Epoch<br/>(for DDP)"]
    BatchLoop["For batch in DataLoader"]
    
    SortLengths["Sort by lengths<br/>(for PackedSequence)"]
    ToDevice["Move to device"]
    TrainStep["train_step()"]
    
    LogMetrics["Log metrics<br/>TensorBoard/MLflow"]
    SaveBest["Save if best dev loss"]
    SaveInterval["Save at interval"]
    LRStep["lr_scheduler.step()"]
    
    StartEpoch --> PhaseLoop
    PhaseLoop --> SetEpoch
    SetEpoch --> BatchLoop
    BatchLoop --> SortLengths
    SortLengths --> ToDevice
    ToDevice --> TrainStep
    TrainStep --> LogMetrics
    
    PhaseLoop --> SaveBest
    PhaseLoop --> LRStep
    StartEpoch --> SaveInterval
```

**Sources:** [nnsvs/bin/train.py:138-260]()

### Loss Computation by Prediction Type

Different model types require different loss functions, determined by `model.prediction_type()`:

```mermaid
graph TB
    PredType{PredictionType}
    
    Deterministic["DETERMINISTIC<br/>MSE or L1 Loss"]
    Probabilistic["PROBABILISTIC<br/>MDN Loss"]
    Multistream["MULTISTREAM_HYBRID<br/>Per-stream Losses"]
    Diffusion["DIFFUSION<br/>Noise Reconstruction"]
    
    PredType -->|"==DETERMINISTIC"| Deterministic
    PredType -->|"==PROBABILISTIC"| Probabilistic
    PredType -->|"==MULTISTREAM_HYBRID"| Multistream
    PredType -->|"==DIFFUSION"| Diffusion
    
    Deterministic --> MSE["MSELoss or L1Loss"]
    Probabilistic --> MDNLoss["mdn_loss()<br/>Negative log-likelihood"]
    Multistream --> StreamWise["Stream-wise losses<br/>with weights"]
    
    MSE --> Mask["Apply mask<br/>for padding"]
    MDNLoss --> Mask
    StreamWise --> Mask
    
    Mask --> FinalLoss["Final Loss"]
```

#### Deterministic Loss

For deterministic models (FFN, LSTM, etc.):

```python
# MSE or L1 loss
criterion = nn.MSELoss(reduction='none') if feats_criterion == 'mse' else nn.L1Loss(reduction='none')
loss = criterion(pred_out_feats.masked_select(mask), out_feats.masked_select(mask)).mean()
```

**Sources:** [nnsvs/bin/train.py:63-68](), [nnsvs/bin/train.py:114-117]()

#### Probabilistic Loss (MDN)

For MDN-based models:

```python
# MDN outputs: (log_pi, log_sigma, mu)
pi, sigma, mu = pred_out_feats
loss = mdn_loss(pi, sigma, mu, out_feats, reduce=False)
loss = loss.masked_select(mask).mean()
```

The `mdn_loss` computes negative log-likelihood:

$$\mathcal{L} = -\log \sum_{k=1}^{K} \pi_k \mathcal{N}(y | \mu_k, \sigma_k^2)$$

**Sources:** [nnsvs/bin/train.py:91-98](), [nnsvs/mdn.py:78-154]()

#### Stream-wise Loss

For multi-stream models with `stream_wise_loss=True`:

```python
# Split features into streams
streams = split_streams(out_feats, stream_sizes)
pred_streams = split_streams(pred_out_feats, stream_sizes)

# Weighted sum of per-stream losses
loss = 0
for pred_stream, stream, weight in zip(pred_streams, streams, stream_weights):
    loss += weight * criterion(pred_stream.masked_select(mask), stream.masked_select(mask)).mean()
```

**Sources:** [nnsvs/bin/train.py:100-112]()

## Optimization

### Optimizers and Schedulers

NNSVS supports any PyTorch optimizer and learning rate scheduler via configuration:

```yaml
# Example optimizer config
optim:
  optimizer:
    name: Adam
    params:
      lr: 0.001
      betas: [0.9, 0.999]
      weight_decay: 0.0
  lr_scheduler:
    name: ExponentialLR
    params:
      gamma: 0.999
```

Instantiation is handled by `_instantiate_optim()`:

**Sources:** [nnsvs/train_util.py:617-626]()

### Gradient Clipping

Gradient clipping is applied for training stability (when using GAN-based models):

```python
# In train_postfilter.py
grad_norm = torch.nn.utils.clip_grad_norm_(netG.parameters(), clip_norm=1.0)
```

**Sources:** Referenced in training documentation, implemented in GAN training scripts

### Mixed Precision Training

When `use_amp=True`, training uses automatic mixed precision (AMP) via `GradScaler`:

```mermaid
graph LR
    Forward["Forward Pass<br/>with autocast()"]
    ComputeLoss["Compute Loss<br/>with autocast()"]
    ScaleLoss["grad_scaler.scale(loss)"]
    Backward["Backward Pass"]
    UnscaleGrad["grad_scaler.step(optimizer)"]
    UpdateScale["grad_scaler.update()"]
    
    Forward --> ComputeLoss
    ComputeLoss --> ScaleLoss
    ScaleLoss --> Backward
    Backward --> UnscaleGrad
    UnscaleGrad --> UpdateScale
```

**Benefits:**
- Reduced memory usage (~50%)
- Faster training on supported GPUs (Volta, Turing, Ampere)
- Maintained numerical stability via loss scaling

**Sources:** [nnsvs/train_util.py:697-701](), [nnsvs/bin/train.py:84-117]()

## Setup Functions

Two main setup functions prepare the training environment:

| Function | Purpose | Models |
|----------|---------|--------|
| `setup()` | Standard model training | Timelag, Duration, Acoustic |
| `setup_gan()` | GAN-based training | Post-filters (Generator + Discriminator) |

### Setup Process

```mermaid
graph TB
    Config["Configuration"]
    
    Logger["Initialize Logger<br/>getLogger()"]
    Seed["Set Random Seed<br/>init_seed()"]
    Device["Set Device<br/>CPU/CUDA"]
    
    InstModel["Instantiate Model<br/>hydra.utils.instantiate()"]
    InstOptim["Create Optimizer"]
    InstSched["Create LR Scheduler"]
    
    LoadData["Get Data Loaders<br/>get_data_loaders()"]
    LoadScalers["Load Scalers<br/>joblib.load()"]
    
    Resume["Resume from Checkpoint<br/>_resume()"]
    
    InitWriter["Initialize Writer<br/>TensorBoard or MLflow"]
    
    Config --> Logger
    Config --> Seed
    Config --> Device
    Config --> InstModel
    Config --> InstOptim
    Config --> InstSched
    Config --> LoadData
    Config --> LoadScalers
    Config --> Resume
    Config --> InitWriter
```

**Sources:** [nnsvs/train_util.py:656-785](), [nnsvs/train_util.py:788-912]()

## Monitoring and Logging

### TensorBoard Integration

When `config.mlflow.enabled=False`, training uses TensorBoard for monitoring:

```python
writer = SummaryWriter(log_dir)
writer.add_scalar('Loss/train', loss, step)
writer.add_scalar('RMSE/dev', rmse, epoch)
```

**Logged Metrics:**
- Training/dev loss per step and epoch
- Objective metrics (RMSE, MCD) per epoch
- Spectrograms (for acoustic models)
- Audio samples (for acoustic models)
- F0 and aperiodicity visualizations

**Sources:** [nnsvs/train_util.py:754](), [nnsvs/bin/train.py:206-236]()

### MLflow Integration

When `config.mlflow.enabled=True`, MLflow replaces TensorBoard:

```python
mlflow.set_experiment(config.mlflow.experiment)
mlflow.log_params(config)
mlflow.log_metric('train_loss', loss, step=epoch)
mlflow.log_artifacts(out_dir)
```

**Sources:** [nnsvs/train_util.py:745-750](), [nnsvs/bin/train.py:298-316]()

### Checkpoint Management

Checkpoints are saved with the following strategy:

| Checkpoint | Condition | Filename |
|------------|-----------|----------|
| Best model | Dev loss < best_dev_loss | `best_loss.pth` |
| Interval | epoch % checkpoint_epoch_interval == 0 | `epoch{:04d}.pth` |
| Latest | Every epoch | `latest.pth` |

Each checkpoint contains:
- `state_dict`: Model parameters
- `optimizer_state`: Optimizer state
- `lr_scheduler_state`: LR scheduler state

**Sources:** [nnsvs/train_util.py:559-605]()

## Model-Specific Training Scripts

NNSVS provides specialized training scripts for different model types:

```mermaid
graph TB
    TrainPy["train.py<br/>Standard Models"]
    TrainAcoustic["train_acoustic.py<br/>Acoustic Models"]
    TrainPostfilter["train_postfilter.py<br/>GAN Post-filters"]
    
    subgraph "train.py supports"
        Timelag["Timelag Models<br/>MDN, VariancePredictor"]
        Duration["Duration Models<br/>MDN, VariancePredictor"]
    end
    
    subgraph "train_acoustic.py supports"
        SingleStream["Single-stream<br/>Conv1dResnet, LSTM"]
        MultiStream["Multi-stream<br/>NPSS, ResF0 models"]
        DiffusionModel["Diffusion<br/>GaussianDiffusion"]
    end
    
    subgraph "train_postfilter.py supports"
        GenDisc["Generator-Discriminator<br/>Conv2dPostFilter + Conv2dD"]
    end
    
    TrainPy --> Timelag
    TrainPy --> Duration
    TrainAcoustic --> SingleStream
    TrainAcoustic --> MultiStream
    TrainAcoustic --> DiffusionModel
    TrainPostfilter --> GenDisc
```

### Key Differences

| Script | Loss Computation | Special Features |
|--------|------------------|------------------|
| `train.py` | Single loss function | Simple, used for timelag/duration |
| `train_acoustic.py` | Supports pitch regularization | Multi-stream support, residual F0 |
| `train_postfilter.py` | Generator + Discriminator + FM losses | Adversarial training, feature matching |

**Sources:** [nnsvs/bin/train.py:1-343](), Train acoustic and postfilter scripts mentioned in documentation

## Resume Training

Training can be resumed from a checkpoint:

```yaml
# In train config
resume:
  checkpoint: /path/to/checkpoint.pth
  load_optimizer: true
```

The `_resume()` function:
1. Loads model state dict
2. Optionally loads optimizer and scheduler states
3. Handles shape mismatches (for fine-tuning)
4. Logs skipped parameters

**Sources:** [nnsvs/train_util.py:629-654]()

## Distributed Training

NNSVS supports distributed data parallel (DDP) training:

```yaml
# Enable DDP
train:
  use_ddp: true
```

When enabled:
1. Initializes process group with `dist.init_process_group('nccl')`
2. Wraps model with `DistributedDataParallel`
3. Uses `DistributedSampler` for data loading
4. Splits batches across ranks in dynamic batching

**Sources:** [nnsvs/bin/train.py:272-277](), [nnsvs/train_util.py:463-482]()

---

# Page: Training Infrastructure

# Training Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nnsvs/base.py](nnsvs/base.py)
- [nnsvs/bin/generate.py](nnsvs/bin/generate.py)
- [nnsvs/bin/synthesis.py](nnsvs/bin/synthesis.py)
- [nnsvs/bin/train.py](nnsvs/bin/train.py)
- [nnsvs/gen.py](nnsvs/gen.py)
- [nnsvs/mdn.py](nnsvs/mdn.py)
- [nnsvs/model.py](nnsvs/model.py)
- [nnsvs/multistream.py](nnsvs/multistream.py)
- [nnsvs/train_util.py](nnsvs/train_util.py)
- [tests/test_mdn.py](tests/test_mdn.py)

</details>



This page documents the training infrastructure in NNSVS, which provides the core functionality for training all model types including timelag, duration, acoustic, and post-filter models. The infrastructure handles model initialization, data loading, optimization, and checkpoint management.

For information about loss functions used during training, see [4.2](#4.2). For details on configuration with Hydra, see [4.3](#4.3). For model-specific training workflows, see [4.4](#4.4) and [4.5](#4.5).

## Overview

The training infrastructure is primarily implemented in [nnsvs/train_util.py](). The main entry points for training are:
- [nnsvs/bin/train.py]() - Standard model training (timelag, duration, acoustic)
- [nnsvs/bin/train_acoustic.py]() - Acoustic model training with additional features
- [nnsvs/bin/train_postfilter.py]() - GAN-based post-filter training

The infrastructure supports:
- Dynamic and fixed batch sizing
- Distributed data parallel (DDP) training
- Mixed precision training with AMP
- MLflow and TensorBoard logging
- Gradient clipping and scaling
- Checkpoint resumption

**Training Flow**

```mermaid
graph TB
    ConfigLoad["Load Hydra Config<br/>config.yaml"]
    Setup["setup() or setup_gan()<br/>[train_util.py:656-912]"]
    DataLoaders["get_data_loaders()<br/>[train_util.py:399-520]"]
    TrainLoop["train_loop()<br/>[train.py:138-260]"]
    TrainStep["train_step()<br/>[train.py:46-135]"]
    SaveCkpt["save_checkpoint()<br/>[train_util.py:559-605]"]
    
    ConfigLoad --> Setup
    Setup --> DataLoaders
    Setup --> Model["Instantiate Model<br/>hydra.utils.instantiate()"]
    Setup --> Optimizer["Create Optimizer<br/>torch.optim.*"]
    Setup --> Scheduler["Create LR Scheduler<br/>torch.optim.lr_scheduler.*"]
    Setup --> Scalers["Load Scalers<br/>joblib.load()"]
    
    DataLoaders --> TrainLoop
    Model --> TrainLoop
    Optimizer --> TrainLoop
    Scheduler --> TrainLoop
    Scalers --> TrainLoop
    
    TrainLoop --> TrainStep
    TrainStep --> |"Forward Pass"| Loss["Compute Loss"]
    Loss --> |"Backward Pass"| GradUpdate["Update Gradients"]
    GradUpdate --> TrainStep
    
    TrainLoop --> SaveCkpt
    TrainLoop --> |"Each Epoch"| Scheduler
    
    SaveCkpt --> BestModel["best_loss.pth"]
    SaveCkpt --> LatestModel["latest.pth"]
    SaveCkpt --> EpochModel["epoch####.pth"]
```

Sources: [nnsvs/train_util.py:656-912](), [nnsvs/bin/train.py:46-260]()

## Setup and Initialization

The `setup()` and `setup_gan()` functions in [nnsvs/train_util.py]() handle all initialization tasks. These functions return all components needed for training.

### Standard Setup Function

The `setup()` function [nnsvs/train_util.py:656-785]() initializes components for standard model training:

**Initialization Steps:**

| Step | Component | Description |
|------|-----------|-------------|
| 1 | Logger | Initialize logger based on verbosity level and DDP rank |
| 2 | Random Seed | Set random seed via `init_seed()` for reproducibility |
| 3 | cuDNN Config | Set `cudnn.benchmark` and `cudnn.deterministic` |
| 4 | Anomaly Detection | Optionally enable `torch.autograd.set_detect_anomaly()` |
| 5 | Mixed Precision | Optionally create `GradScaler()` for AMP |
| 6 | Model | Instantiate model via Hydra and move to device |
| 7 | DDP Wrapping | Wrap model in `DistributedDataParallel` if DDP is enabled |
| 8 | Optimizer | Create optimizer (e.g., `Adam`) from config |
| 9 | LR Scheduler | Create learning rate scheduler from config |
| 10 | Data Loaders | Call `get_data_loaders()` to create train/dev loaders |
| 11 | Epoch Calculation | Call `set_epochs_based_on_max_steps_()` |
| 12 | Resume | Load checkpoint if specified in config |
| 13 | Data Parallel | Optionally wrap in `DataParallel` |
| 14 | Logging Setup | Initialize TensorBoard or MLflow |
| 15 | Scalers | Load input/output scalers from joblib files |

**Return Values:**

```python
return (
    model,          # nn.Module or DDP-wrapped model
    optimizer,      # torch.optim.Optimizer
    lr_scheduler,   # torch.optim.lr_scheduler._LRScheduler
    grad_scaler,    # GradScaler or None
    data_loaders,   # dict with 'train_no_dev' and 'dev' keys
    samplers,       # dict of DistributedSampler or None
    writer,         # SummaryWriter or None
    logger,         # Logger instance
    in_scaler,      # MinMaxScaler or None
    out_scaler,     # StandardScaler or None
)
```

Sources: [nnsvs/train_util.py:656-785]()

### GAN Setup Function

The `setup_gan()` function [nnsvs/train_util.py:788-912]() handles initialization for GAN-based training (post-filters):

**Key Differences from Standard Setup:**

- Creates two models: `netG` (generator) and `netD` (discriminator)
- Creates separate optimizers and schedulers for each network
- Supports separate resume configurations for G and D
- Returns tuple of tuples: `(netG, optG, schedulerG)` and `(netD, optD, schedulerD)`

**Generator and Discriminator Instantiation:**

```python
# Generator
netG = hydra.utils.instantiate(config.model.netG).to(device)
optG, schedulerG = _instantiate_optim(config.train.optim.netG, netG)

# Discriminator
netD = hydra.utils.instantiate(config.model.netD).to(device)
optD, schedulerD = _instantiate_optim(config.train.optim.netD, netD)
```

Sources: [nnsvs/train_util.py:788-912](), [nnsvs/train_util.py:617-626]()

## Data Loading Infrastructure

The data loading system handles loading numpy feature files, creating batches, and supporting both fixed and dynamic batch sizing.

### Dataset Class

The `Dataset` class [nnsvs/train_util.py:222-283]() is a PyTorch `Dataset` that loads input/output feature pairs from numpy files:

**Key Features:**

- Lazy loading of `.npy` files
- Optional in-memory caching via `multiprocessing.Manager`
- Tracks sequence lengths for batching
- Supports shuffling and sorting by length

**Data Structure:**

```python
class Dataset(data_utils.Dataset):
    def __init__(self, in_paths, out_paths, lengths, shuffle=False, allow_cache=True):
        self.in_paths = in_paths       # List of input .npy file paths
        self.out_paths = out_paths     # List of output .npy file paths
        self.lengths = lengths         # List of sequence lengths
        self.caches = manager.list()   # Shared cache for loaded data
```

Sources: [nnsvs/train_util.py:222-283]()

### Dynamic Batch Sizing

The `batch_by_size()` function [nnsvs/train_util.py:162-220]() creates batches with variable sequence counts but constrained total frames:

**Algorithm:**

1. Sort indices by sequence length
2. Greedily add sequences to batch until `max_tokens` is exceeded
3. Ensure batch size is multiple of `required_batch_size_multiple` (for DDP)
4. Return list of batches (each batch is a list of indices)

**Configuration:**

```yaml
data:
  batch_max_frames: 5000  # Maximum frames per batch
  batch_size: 8           # Fixed batch size (if batch_max_frames <= 0)
```

**Usage Example:**

```python
batches = batch_by_size(
    indices=dataset.ordered_indices(),
    num_tokens_fn=dataset.num_tokens,
    max_tokens=5000,
    required_batch_size_multiple=world_size  # For DDP
)
```

Sources: [nnsvs/train_util.py:162-220]()

### Collate Functions

Two collate functions are provided for different training scenarios:

#### collate_fn_default

[nnsvs/train_util.py:303-356]() creates padded batches from variable-length sequences:

**Operations:**

1. Ensure sequences are divisible by `reduction_factor`
2. Pad sequences to `max_len` using `pad_2d()`
3. Optionally select specific streams via `select_streams()`
4. Stack into batches and return `(x_batch, y_batch, lengths)`

#### collate_fn_random_segments

[nnsvs/train_util.py:358-396]() extracts random fixed-length segments for efficient GPU utilization:

**Operations:**

1. Randomly sample start position for each sequence
2. Extract segment of length `max_time_frames`
3. No padding required (all sequences have same length)
4. Used when `config.data.max_time_frames > 0`

Sources: [nnsvs/train_util.py:303-396]()

### Data Loader Creation

The `get_data_loaders()` function [nnsvs/train_util.py:399-520]() creates train and dev data loaders:

**Data Loader Components**

```mermaid
graph LR
    FilterFiles["get_filtered_files()<br/>[train_util.py:102-149]"]
    CreateDataset["Dataset()<br/>[train_util.py:222-283]"]
    BatchBySize["batch_by_size()<br/>[train_util.py:162-220]"]
    ShuffleSampler["ShuffleBatchSampler<br/>[train_util.py:50-69]"]
    DDPSampler["DistributedSampler"]
    DataLoader["torch.utils.data.DataLoader"]
    
    FilterFiles --> |"in_files, lengths"| CreateDataset
    CreateDataset --> |"Dynamic batching"| BatchBySize
    CreateDataset --> |"Fixed batching"| DDPSampler
    BatchBySize --> ShuffleSampler
    ShuffleSampler --> DataLoader
    DDPSampler --> DataLoader
```

**Dynamic Batching Path:**

```python
if config.data.batch_max_frames > 0:
    batches = batch_by_size(
        indices=dataset.ordered_indices(),
        num_tokens_fn=dataset.num_tokens,
        max_tokens=config.data.batch_max_frames,
        required_batch_size_multiple=world_size
    )
    data_loader = DataLoader(
        dataset,
        batch_sampler=ShuffleBatchSampler(batches, shuffle=True)
    )
```

**Fixed Batching Path:**

```python
else:
    sampler = DistributedSampler(dataset) if DDP else None
    data_loader = DataLoader(
        dataset,
        batch_size=config.data.batch_size,
        sampler=sampler,
        shuffle=(not DDP)
    )
```

Sources: [nnsvs/train_util.py:399-520]()

## Training Step

The `train_step()` function [nnsvs/bin/train.py:46-135]() performs a single training or validation step.

**Training Step Flow**

```mermaid
graph TB
    Input["Input: in_feats, out_feats, lengths"]
    PrepTarget["preprocess_target()<br/>Apply FIR filter for SAR models"]
    Forward["model(in_feats, lengths)<br/>Forward pass with optional AMP"]
    Mask["make_non_pad_mask(lengths)<br/>Create padding mask"]
    
    PredType{"prediction_type()"}
    
    MDNLoss["mdn_loss(pi, sigma, mu, target)<br/>Negative log-likelihood"]
    DetLoss["MSELoss or L1Loss<br/>With stream weighting"]
    
    StreamWise{"stream_wise_loss?"}
    SplitStreams["split_streams()<br/>Separate feature streams"]
    StreamWeight["get_stream_weight()<br/>Weight each stream"]
    
    ApplyMask["loss.masked_select(mask).mean()"]
    Backward["loss.backward()"]
    GradScale["GradScaler.scale(loss).backward()<br/>GradScaler.step(optimizer)"]
    Distortions["compute_distortions()<br/>RMSE on denormalized features"]
    
    Input --> PrepTarget
    PrepTarget --> Forward
    Forward --> Mask
    Forward --> PredType
    
    PredType --> |"PROBABILISTIC"| MDNLoss
    PredType --> |"DETERMINISTIC"| StreamWise
    
    StreamWise --> |"True"| SplitStreams
    StreamWise --> |"False"| DetLoss
    SplitStreams --> StreamWeight
    StreamWeight --> DetLoss
    
    MDNLoss --> ApplyMask
    DetLoss --> ApplyMask
    
    ApplyMask --> |"use_amp=False"| Backward
    ApplyMask --> |"use_amp=True"| GradScale
    
    Backward --> Distortions
    GradScale --> Distortions
    
    Distortions --> Return["Return: loss, distortions"]
```

**Loss Computation by Prediction Type:**

| Prediction Type | Loss Function | Implementation |
|-----------------|---------------|----------------|
| `DETERMINISTIC` | MSE or L1 | `nn.MSELoss()` or `nn.L1Loss()` |
| `PROBABILISTIC` | MDN Loss | `mdn_loss()` [nnsvs/mdn.py:78-154]() |

**Stream-wise Loss:**

When `config.train.stream_wise_loss=True`, losses are computed separately for each stream and weighted:

```python
w = get_stream_weight(stream_weights, stream_sizes)
streams = split_streams(out_feats, stream_sizes)
pred_streams = split_streams(pred_out_feats, stream_sizes)
loss = sum(sw * criterion(pred, target) for pred, target, sw in zip(...))
```

**Gradient Scaling for Mixed Precision:**

```python
if grad_scaler is not None:
    grad_scaler.scale(loss).backward()
    grad_scaler.step(optimizer)
    grad_scaler.update()
else:
    loss.backward()
    optimizer.step()
```

Sources: [nnsvs/bin/train.py:46-135](), [nnsvs/train_util.py:607-614](), [nnsvs/multistream.py:70-91]()

## Training Loop

The `train_loop()` function [nnsvs/bin/train.py:138-260]() orchestrates the complete training process across epochs.

**Training Loop Structure**

```mermaid
graph TB
    Init["Initialize:<br/>best_dev_loss = inf<br/>train_iter = 1"]
    EpochLoop["for epoch in range(nepochs)"]
    PhaseLoop["for phase in ['train_no_dev', 'dev']"]
    SetEpoch["sampler.set_epoch(epoch)<br/>For DDP shuffling"]
    BatchLoop["for batch in data_loader"]
    
    TrainStep["train_step()<br/>Returns loss, metrics"]
    UpdateIter["train_iter += 1<br/>Log to TensorBoard/MLflow"]
    
    ComputeAvg["ave_loss = running_loss / num_batches"]
    LogEpoch["Log to TensorBoard/MLflow"]
    CheckBest{"ave_loss < best_dev_loss?"}
    SaveBest["save_checkpoint(is_best=True)<br/>Saves to best_loss.pth"]
    
    SchedulerStep["lr_scheduler.step()"]
    CheckInterval{"epoch % checkpoint_epoch_interval == 0?"}
    SaveInterval["save_checkpoint(is_best=False)<br/>Saves to epoch####.pth"]
    
    Init --> EpochLoop
    EpochLoop --> PhaseLoop
    PhaseLoop --> SetEpoch
    SetEpoch --> BatchLoop
    BatchLoop --> TrainStep
    TrainStep --> UpdateIter
    UpdateIter --> BatchLoop
    
    BatchLoop --> ComputeAvg
    ComputeAvg --> LogEpoch
    LogEpoch --> CheckBest
    CheckBest --> |"Yes (dev phase)"| SaveBest
    CheckBest --> |"No"| PhaseLoop
    SaveBest --> PhaseLoop
    
    PhaseLoop --> SchedulerStep
    SchedulerStep --> CheckInterval
    CheckInterval --> |"Yes"| SaveInterval
    CheckInterval --> |"No"| EpochLoop
    SaveInterval --> EpochLoop
```

**Epoch and Step Configuration:**

The function `set_epochs_based_on_max_steps_()` [nnsvs/train_util.py:523-557]() reconciles epoch-based and step-based training:

```python
if max_train_steps < 0:
    # Set steps based on epochs
    max_train_steps = nepochs * steps_per_epoch
else:
    # Set epochs based on steps
    nepochs = ceil(max_train_steps / steps_per_epoch)
```

**Logging:**

- **Step-level logging**: Loss and metrics logged every training step to TensorBoard/MLflow
- **Epoch-level logging**: Average loss and metrics logged at end of each epoch
- **Best model tracking**: Best validation loss tracked and checkpoint saved

Sources: [nnsvs/bin/train.py:138-260](), [nnsvs/train_util.py:523-557]()

## Checkpoint Management

Checkpoints are saved using `save_checkpoint()` [nnsvs/train_util.py:559-605]() and can be resumed via the config.

### Checkpoint Saving

**Checkpoint Contents:**

```python
{
    'state_dict': model.state_dict(),
    'optimizer_state': optimizer.state_dict(),
    'lr_scheduler_state': lr_scheduler.state_dict()
}
```

**Checkpoint Types:**

| Type | Filename | When Saved |
|------|----------|------------|
| Best | `best_loss.pth` | When dev loss improves |
| Latest | `latest.pth` | Copy of most recent epoch checkpoint |
| Interval | `epoch####.pth` | Every `checkpoint_epoch_interval` epochs |
| Final | `epoch####.pth` | At end of training |

**DDP Consideration:**

Only rank 0 process saves checkpoints to avoid conflicts:

```python
if dist.is_initialized() and dist.get_rank() != 0:
    return  # Skip saving on non-zero ranks
```

Sources: [nnsvs/train_util.py:559-605]()

### Checkpoint Resumption

The `_resume()` function [nnsvs/train_util.py:629-654]() loads a checkpoint:

**Resume Process:**

1. Load checkpoint from path specified in `config.train.resume.checkpoint`
2. Filter state dict to only include compatible keys (same shape)
3. Load model state dict
4. Optionally load optimizer and scheduler states if `config.train.resume.load_optimizer=True`

**Configuration:**

```yaml
train:
  resume:
    checkpoint: path/to/checkpoint.pth
    load_optimizer: true  # Resume optimizer state
```

**Partial Loading:**

The function supports partial loading by checking tensor shapes:

```python
valid_state_dict = {
    k: v for k, v in state_dict.items()
    if (k in model_dict) and (v.shape == model_dict[k].shape)
}
```

Sources: [nnsvs/train_util.py:629-654]()

## Distributed Training Support

The infrastructure supports distributed data parallel (DDP) training for multi-GPU setups.

### DDP Initialization

**In Training Script:**

```python
if config.train.use_ddp:
    dist.init_process_group("nccl")
    rank = dist.get_rank()
    device_id = rank % torch.cuda.device_count()
    torch.cuda.set_device(device_id)
```

**In Setup Function:**

```python
if dist.is_initialized():
    device_id = rank % torch.cuda.device_count()
    model = DDP(model, device_ids=[device_id])
```

### DDP-aware Components

**Data Loading:**

- `DistributedSampler` ensures each rank gets different data
- `required_batch_size_multiple=world_size` for dynamic batching
- Manual batch splitting for dynamic batching [nnsvs/train_util.py:476-482]()

**Logging:**

- Only rank 0 creates logger and TensorBoard writer
- Non-zero ranks redirect stdout to `/dev/null`

**Checkpoint Saving:**

- Only rank 0 saves checkpoints

Sources: [nnsvs/bin/train.py:272-276](), [nnsvs/train_util.py:668-674](), [nnsvs/train_util.py:712-715]()

## Utility Functions

### Trainable Parameter Counting

The `num_trainable_params()` function [nnsvs/train_util.py:89-99]() counts trainable parameters:

```python
parameters = filter(lambda p: p.requires_grad, model.parameters())
return sum([np.prod(p.size()) for p in parameters])
```

### File Filtering

The `get_filtered_files()` function [nnsvs/train_util.py:102-149]() filters training data by length:

**Filtering Criteria:**

```yaml
data:
  filter_long_segments: true
  filter_num_frames: 6000      # Maximum frames
  filter_min_num_frames: 0     # Minimum frames
```

**Statistics Logged:**

- Dataset size before/after filtering
- Min/max/mean/std/median lengths

### MLflow Integration

When MLflow is enabled, the `log_params_from_omegaconf_dict()` function [nnsvs/train_util.py:72-86]() recursively logs all config parameters:

```python
mlflow.set_tracking_uri("file://" + get_original_cwd() + "/mlruns")
mlflow.set_experiment(config.mlflow.experiment)
with mlflow.start_run() as run:
    log_params_from_omegaconf_dict(config)
    # Training happens here
    mlflow.log_artifacts(out_dir)
```

Sources: [nnsvs/train_util.py:72-99](), [nnsvs/train_util.py:102-149](), [nnsvs/train_util.py:744-758]()

---

# Page: Loss Functions

# Loss Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nnsvs/acoustic_models/__init__.py](nnsvs/acoustic_models/__init__.py)
- [nnsvs/acoustic_models/multistream.py](nnsvs/acoustic_models/multistream.py)
- [nnsvs/acoustic_models/sinsy.py](nnsvs/acoustic_models/sinsy.py)
- [nnsvs/acoustic_models/tacotron_f0.py](nnsvs/acoustic_models/tacotron_f0.py)
- [nnsvs/acoustic_models/util.py](nnsvs/acoustic_models/util.py)
- [nnsvs/base.py](nnsvs/base.py)
- [nnsvs/bin/generate.py](nnsvs/bin/generate.py)
- [nnsvs/bin/synthesis.py](nnsvs/bin/synthesis.py)
- [nnsvs/bin/train.py](nnsvs/bin/train.py)
- [nnsvs/bin/train_acoustic.py](nnsvs/bin/train_acoustic.py)
- [nnsvs/diffsinger/denoiser.py](nnsvs/diffsinger/denoiser.py)
- [nnsvs/diffsinger/diffusion.py](nnsvs/diffsinger/diffusion.py)
- [nnsvs/gen.py](nnsvs/gen.py)
- [nnsvs/layers/__init__.py](nnsvs/layers/__init__.py)
- [nnsvs/layers/conv.py](nnsvs/layers/conv.py)
- [nnsvs/mdn.py](nnsvs/mdn.py)
- [nnsvs/model.py](nnsvs/model.py)
- [nnsvs/multistream.py](nnsvs/multistream.py)
- [nnsvs/train_util.py](nnsvs/train_util.py)
- [tests/test_acoustic_models.py](tests/test_acoustic_models.py)
- [tests/test_diffusion.py](tests/test_diffusion.py)
- [tests/test_mdn.py](tests/test_mdn.py)
- [tests/test_model.py](tests/test_model.py)
- [tests/test_model_configs.py](tests/test_model_configs.py)
- [tests/util.py](tests/util.py)

</details>



This page documents the loss functions used for training models in NNSVS. Loss computation varies based on the model's prediction type, feature stream configuration, and specialized training objectives like pitch regularization. For information about the training loop infrastructure that executes these loss computations, see [Training Infrastructure](#4.1). For model-specific details, see [Model Types Overview](#2.2).

## Overview

NNSVS implements multiple loss functions corresponding to different prediction types defined by the `PredictionType` enum. The choice of loss function depends on the model architecture and is automatically determined during training based on the model's `prediction_type()` method.

**Prediction Type to Loss Function Mapping**

| Prediction Type | Loss Function | Primary Use Cases |
|----------------|---------------|-------------------|
| DETERMINISTIC | MSE or L1 | Standard feedforward models, duration, timelag |
| PROBABILISTIC | MDN negative log-likelihood | MDN-based models for acoustic features |
| MULTISTREAM_HYBRID | Per-stream losses (MDN/MSE/L1) | Multi-stream acoustic models with mixed prediction types |
| DIFFUSION | Noise reconstruction (MSE/L1) | Diffusion-based acoustic models |

**Diagram: Loss Function Selection Flow**

```mermaid
graph TD
    Model["Model Instance"]
    PredType["model.prediction_type()"]
    Model --> PredType
    
    PredType -->|DETERMINISTIC| DetLoss["MSE or L1 Loss<br/>nn.MSELoss / nn.L1Loss"]
    PredType -->|PROBABILISTIC| MDNLoss["MDN Loss<br/>mdn_loss()"]
    PredType -->|MULTISTREAM_HYBRID| HybridLoss["Per-Stream Losses<br/>Split and compute individually"]
    PredType -->|DIFFUSION| DiffLoss["Noise Reconstruction<br/>MSE/L1 on noise vs x_recon"]
    
    DetLoss --> Backward["loss.backward()"]
    MDNLoss --> Backward
    HybridLoss --> Backward
    DiffLoss --> Backward
```

Sources: [nnsvs/base.py:6-72](), [nnsvs/bin/train.py:60-117](), [nnsvs/bin/train_acoustic.py:55-170]()

## Deterministic Loss (MSE and L1)

For models with `PredictionType.DETERMINISTIC`, standard regression losses are used. The criterion is selected via the `feats_criterion` configuration parameter.

**Loss Formulation**

For MSE loss:
```
loss = mean((y_pred - y_true)² * mask)
```

For L1 loss:
```
loss = mean(|y_pred - y_true| * mask)
```

Where `mask` is a binary mask to exclude padding frames from loss computation.

**Implementation in Training**

The loss computation in `train_step` creates a criterion based on configuration, applies it to masked predictions, and computes the mean:

```python
# Criterion selection
if feats_criterion in ["l2", "mse"]:
    criterion = nn.MSELoss(reduction="none")
elif feats_criterion in ["l1", "mae"]:
    criterion = nn.L1Loss(reduction="none")

# Mask application
mask = make_non_pad_mask(lengths).unsqueeze(-1)
loss = criterion(
    pred_out_feats.masked_select(mask), 
    out_feats.masked_select(mask)
).mean()
```

**Models Using Deterministic Loss**

- `FFN` - Feed-forward networks [nnsvs/model.py:287-342]()
- `LSTMRNN` - LSTM-based RNNs [nnsvs/model.py:344-400]()
- `Conv1dResnet` (without MDN) [nnsvs/model.py:56-201]()
- `VariancePredictor` (without MDN) [nnsvs/model.py:926-1074]()
- `TransformerEncoder` [nnsvs/model.py:1159-1332]()

Sources: [nnsvs/bin/train.py:63-68](), [nnsvs/bin/train.py:113-117](), [nnsvs/bin/train_acoustic.py:55-60]()

## Probabilistic Loss (MDN)

Models with `PredictionType.PROBABILISTIC` use Mixture Density Network (MDN) loss, which is the negative log-likelihood of a Gaussian mixture model.

**Loss Formulation**

The MDN loss computes the negative log-likelihood of the target given the mixture parameters:

```
loss = -log(Σ π_i * N(y | μ_i, σ_i))
```

Where:
- `π_i` - mixture weights (log_pi)
- `μ_i` - means of Gaussian components (mu)
- `σ_i` - standard deviations (log_sigma)
- `N(y | μ, σ)` - Gaussian probability density

**MDN Loss Function Implementation**

The `mdn_loss` function in [nnsvs/mdn.py:78-154]() implements the loss computation:

```python
def mdn_loss(log_pi, log_sigma, mu, target, 
             log_pi_min=-7.0, log_sigma_min=-7.0, reduce=True):
    # Numerical stability clipping
    log_sigma = torch.clamp(log_sigma, min=log_sigma_min)
    log_pi = torch.clamp(log_pi, min=log_pi_min)
    
    # Expand target to match mixture dimensions
    target = target.unsqueeze(2).expand_as(log_sigma)
    
    # Center and clip for numerical stability
    centered_target = target - mu
    scale = torch.exp(log_sigma)
    edge = 5 * scale
    centered_target = torch.clamp(centered_target, -edge, edge)
    
    # Compute log probability
    dist = torch.distributions.Normal(loc=0, scale=scale)
    log_prob = dist.log_prob(centered_target)
    
    # Sum over dimensions and add mixture weights
    if dim_wise:
        loss = log_prob + log_pi
    else:
        loss = torch.sum(log_prob, dim=3) + log_pi
    
    # Negative log-likelihood
    loss = -torch.logsumexp(loss, dim=2)
    
    return torch.mean(loss, dim=1) if reduce else loss
```

**Numerical Stability Features**

1. **Log-space computation**: Uses `logsumexp` to avoid numerical underflow
2. **Clamping**: Clips `log_sigma` and `log_pi` to prevent extreme values
3. **Centered target clipping**: Limits centered targets to ±5 standard deviations
4. **Diagonal covariance assumption**: Each dimension is modeled independently

**Training with MDN Loss**

```python
# Forward pass returns mixture parameters
pi, sigma, mu = model(in_feats, lengths)

# Apply mask
mask_ = mask if len(pi.shape) == 4 else mask.squeeze(-1)

# Compute MDN loss
loss = mdn_loss(pi, sigma, mu, out_feats, reduce=False)
loss = loss.masked_select(mask_).mean()
```

**Models Using MDN Loss**

- `MDN` and `MDNv2` - MDN with FFN [nnsvs/model.py:541-702]()
- `RMDN` - MDN with RNN [nnsvs/model.py:454-539]()
- `Conv1dResnet` with `use_mdn=True` [nnsvs/model.py:130-139]()
- `VariancePredictor` with `use_mdn=True` [nnsvs/model.py:1002-1006]()

Sources: [nnsvs/mdn.py:78-154](), [nnsvs/bin/train.py:91-98](), [nnsvs/bin/train_acoustic.py:134-142]()

## Multi-stream Hybrid Loss

For acoustic models with `PredictionType.MULTISTREAM_HYBRID`, different feature streams can use different prediction types (deterministic, probabilistic, or diffusion). The total loss is the sum of per-stream losses.

**Stream Organization**

Multi-stream models split features into separate streams. For parametric models using WORLD vocoder:
- Stream 0: MGC (mel-generalized cepstral coefficients)
- Stream 1: LF0 (log fundamental frequency)
- Stream 2: VUV (voiced/unvoiced flag)
- Stream 3: BAP (band aperiodicity)

For mel-spectrogram models:
- Stream 0: Mel-spectrogram
- Stream 1: LF0
- Stream 2: VUV

**Hybrid Loss Computation**

```python
if prediction_type == PredictionType.MULTISTREAM_HYBRID:
    loss_feats = 0
    streams = split_streams(out_feats, model_config.stream_sizes)
    
    for pred_stream, stream, sw in zip(pred_out_feats, streams, weights):
        # DDPM/Diffusion stream
        if isinstance(pred_stream, tuple) and len(pred_stream) == 2:
            noise, x_recon = pred_stream
            loss_feats_ = criterion(
                noise.masked_select(mask), x_recon.masked_select(mask)
            )
        # MDN stream
        elif isinstance(pred_stream, tuple) and len(pred_stream) == 3:
            pi, sigma, mu = pred_stream
            loss_feats_ = mdn_loss(pi, sigma, mu, stream, reduce=False)
        # Deterministic stream
        else:
            loss_feats_ = criterion(
                pred_stream.masked_select(mask), stream.masked_select(mask)
            )
        
        if stream_wise_loss:
            loss_feats += sw * loss_feats_.mean()
        else:
            loss_feats += loss_feats_.sum()
```

**Diagram: Multi-stream Loss Computation**

```mermaid
graph TD
    Input["Input Features"]
    Model["Multi-stream Model<br/>NPSSMDNMultistreamParametricModel"]
    Input --> Model
    
    Model --> MGC_pred["MGC Prediction<br/>(MDN output)"]
    Model --> LF0_pred["LF0 Prediction<br/>(Deterministic)"]
    Model --> VUV_pred["VUV Prediction<br/>(Deterministic)"]
    Model --> BAP_pred["BAP Prediction<br/>(MDN output)"]
    
    Target["Target Features"]
    Target --> MGC_tgt["MGC Target"]
    Target --> LF0_tgt["LF0 Target"]
    Target --> VUV_tgt["VUV Target"]
    Target --> BAP_tgt["BAP Target"]
    
    MGC_pred --> MGC_loss["MDN Loss<br/>mdn_loss()"]
    MGC_tgt --> MGC_loss
    
    LF0_pred --> LF0_loss["MSE/L1 Loss"]
    LF0_tgt --> LF0_loss
    
    VUV_pred --> VUV_loss["MSE/L1 Loss"]
    VUV_tgt --> VUV_loss
    
    BAP_pred --> BAP_loss["MDN Loss<br/>mdn_loss()"]
    BAP_tgt --> BAP_loss
    
    MGC_loss --> Sum["Weighted Sum"]
    LF0_loss --> Sum
    VUV_loss --> Sum
    BAP_loss --> Sum
    
    Sum --> TotalLoss["Total Loss"]
```

**Models Using Multi-stream Hybrid Loss**

- `NPSSMDNMultistreamParametricModel` [nnsvs/acoustic_models/multistream.py:386-553]()
- `MDNMultistreamSeparateF0MelModel` [nnsvs/acoustic_models/multistream.py:743-936]()

Sources: [nnsvs/bin/train_acoustic.py:81-133](), [nnsvs/multistream.py:70-91]()

## Stream-wise Loss Weighting

When training multi-stream models, it's often beneficial to weight different streams differently based on their importance or size. NNSVS supports two weighting strategies.

**Weighting Strategies**

1. **Proportional weighting** (default): Weight proportional to stream size
   ```
   w_i = stream_size_i / Σ(stream_sizes)
   ```

2. **Manual weighting**: Explicitly specified weights via `stream_weights` configuration

**Implementation**

```python
def get_stream_weight(stream_weights, stream_sizes):
    if stream_weights is not None:
        assert len(stream_weights) == len(stream_sizes)
        return torch.tensor(stream_weights)
    
    # Default: proportional to stream size
    S = sum(stream_sizes)
    w = torch.tensor(stream_sizes).float() / S
    return w
```

**Usage in Training**

```python
if stream_wise_loss:
    weights = get_stream_weight(stream_weights, model_config.stream_sizes)
    for pred_stream, stream, sw in zip(pred_streams, streams, weights):
        loss_feats += sw * loss_stream.mean()
else:
    # Equal weighting - sum all losses and divide by total elements
    loss_feats = loss_feats.sum() / N
```

**Configuration Example**

```yaml
train:
  stream_wise_loss: true
  
model:
  stream_sizes: [60, 1, 1, 5]  # MGC, LF0, VUV, BAP
  stream_weights: [0.5, 0.2, 0.1, 0.2]  # Manual weights (optional)
```

Sources: [nnsvs/train_util.py:607-614](), [nnsvs/bin/train_acoustic.py:85-91]()

## Pitch Regularization Loss

Acoustic models with residual F0 prediction add a pitch regularization term to constrain the residual F0 values and improve pitch stability.

**Motivation**

Residual F0 prediction models (like those using `ResF0Conv1dResnet`) predict the difference between the input F0 (from the musical score) and the target F0 (from the singing voice). Without regularization, the residual can become unbounded, leading to artifacts.

**Regularization Loss**

The pitch regularization loss is the L1 norm of the residual F0:

```
L_pitch = λ * mean(|lf0_residual| * pitch_reg_dyn_ws * mask)
```

Where:
- `λ` - `pitch_reg_weight` configuration parameter
- `pitch_reg_dyn_ws` - optional dynamic weighting based on note boundaries

**Implementation**

```python
if pitch_reg_weight > 0.0 and lf0_residual is not None:
    loss_pitch = (
        (pitch_reg_dyn_ws * lf0_residual.abs())
        .masked_select(mask)
        .mean()
    )
    loss = loss_feats + pitch_reg_weight * loss_pitch
```

**Dynamic Weighting**

The `compute_batch_pitch_regularization_weight` function can assign higher weights to note boundaries to encourage smooth transitions:

```python
def compute_batch_pitch_regularization_weight(
    lengths, mask, in_feats, pitch_reg_dyn_ws_factor=1.0
):
    # Higher weight at note boundaries
    is_inference = False
    batch_ws = []
    for length, is_inference_, in_feats_ in zip(lengths, mask, in_feats):
        if not is_inference_:
            in_feats_np = in_feats_[:length].cpu().numpy()
            seg_idx = note_segments(in_feats_np)
            ws = np.ones(length)
            # Increase weight at note boundaries
            for s, e in seg_idx:
                ws[s:e] *= pitch_reg_dyn_ws_factor
            batch_ws.append(torch.from_numpy(ws).float())
    
    return torch.stack(batch_ws).unsqueeze(-1).to(device)
```

**Configuration**

```yaml
train:
  pitch_reg_weight: 1.0  # Regularization coefficient
  pitch_reg_dyn_ws_factor: 1.5  # Dynamic weighting factor (optional)
```

**Diagram: Total Loss with Pitch Regularization**

```mermaid
graph LR
    Model["ResF0 Model"]
    Model --> Features["Predicted Features"]
    Model --> Residual["LF0 Residual"]
    
    Features --> FeatsLoss["Feature Loss<br/>(MSE/MDN/etc)"]
    Residual --> PitchLoss["Pitch Reg Loss<br/>L1(lf0_residual)"]
    
    FeatsLoss --> Total["Total Loss<br/>loss_feats + λ * loss_pitch"]
    PitchLoss --> Total
```

Sources: [nnsvs/bin/train_acoustic.py:175-187](), [nnsvs/train_util.py:1191-1232](), [nnsvs/acoustic_models/util.py:8-57]()

## Diffusion Loss

For models with `PredictionType.DIFFUSION`, the loss is computed as the reconstruction error between the predicted noise and the added noise.

**Diffusion Training Process**

During training, a diffusion model:
1. Takes clean features `x_0`
2. Adds noise at timestep `t` to get `x_t`
3. Predicts the added noise
4. Computes MSE/L1 loss between predicted and actual noise

**Loss Computation**

```python
# Forward pass returns (noise, x_recon) tuple
noise, x_recon = model(in_feats, lengths, out_feats)

# Compute reconstruction loss
loss = criterion(
    noise.masked_select(mask), 
    x_recon.masked_select(mask)
).mean()
```

**GaussianDiffusion Forward Method**

The diffusion model's forward pass in [nnsvs/diffsinger/diffusion.py:247-262]() adds noise and computes the denoising objective:

```python
def forward(self, x, lengths, cond):
    # Sample random timesteps
    t = torch.randint(0, self.K_step, (b,), device=x.device).long()
    
    # Normalize to [-1, 1]
    x = self._norm(x, self.norm_scale)
    
    # Sample noise
    noise = torch.randn_like(x)
    
    # Add noise: x_t = sqrt(α_t) * x_0 + sqrt(1 - α_t) * noise
    x_noisy = (
        extract(self.sqrt_alphas_cumprod, t, x.shape) * x +
        extract(self.sqrt_one_minus_alphas_cumprod, t, x.shape) * noise
    )
    
    # Predict noise
    x_recon = self.denoise_fn(x_noisy, t, cond=cond)
    
    return noise, x_recon
```

**Models Using Diffusion Loss**

- `GaussianDiffusion` with `DiffNet` denoiser [nnsvs/diffsinger/diffusion.py:54-297]()

Sources: [nnsvs/bin/train_acoustic.py:95-104](), [nnsvs/diffsinger/diffusion.py:247-262]()

## GAN Losses for Post-filters

GAN-based post-filter training uses additional adversarial and feature matching losses. For details on GAN training infrastructure, see [GAN-based Post-filter Training](#4.5).

**Generator Loss Components**

The generator (post-filter) loss combines three terms:

```
L_G = λ_feats * L_feats + λ_adv * L_adv + λ_fm * L_fm
```

Where:
- `L_feats` - Feature reconstruction loss (MSE)
- `L_adv` - Adversarial loss (discriminator fooling)
- `L_fm` - Feature matching loss (intermediate discriminator features)

**Discriminator Loss**

The discriminator loss is standard GAN loss:

```
L_D = mean(max(0, 1 - D(real))) + mean(max(0, 1 + D(fake)))
```

**Implementation**

```python
# Generator step
fake_feats = netG(real_feats, lengths)
fake_scores = netD(fake_feats, lengths)
real_scores = netD(real_feats.detach(), lengths)

# Adversarial loss
adv_loss = -fake_scores.mean()

# Feature matching loss
fm_loss = 0
for fake_fmap, real_fmap in zip(fake_scores.fmaps, real_scores.fmaps):
    fm_loss += F.l1_loss(fake_fmap, real_fmap.detach())

# Total generator loss
gen_loss = feats_loss + adv_weight * adv_loss + fm_weight * fm_loss
```

Sources: [nnsvs/bin/train_postfilter.py:52-145]()

## Loss Computation in Training Loop

**Standard Model Training**

The training loop in [nnsvs/bin/train.py:138-261]() calls `train_step` which:
1. Determines prediction type via `model.prediction_type()`
2. Selects appropriate loss function
3. Applies mask to exclude padding
4. Computes and returns loss

**Acoustic Model Training**

The acoustic model training in [nnsvs/bin/train_acoustic.py:212-320]() additionally:
1. Handles multi-stream models
2. Computes pitch regularization if applicable
3. Supports stream-wise loss weighting
4. Evaluates and logs distortion metrics

**Training Step Flow**

```mermaid
graph TD
    Start["train_step()"]
    Start --> GetPredType["Determine PredictionType"]
    
    GetPredType --> Forward["model(x, lengths, y)"]
    Forward --> CheckResF0{"Has residual F0?"}
    
    CheckResF0 -->|Yes| SplitOut["out, lf0_residual = outs"]
    CheckResF0 -->|No| NoSplit["out = outs"]
    
    SplitOut --> CreateMask["Create padding mask"]
    NoSplit --> CreateMask
    
    CreateMask --> CheckType{"prediction_type()"}
    
    CheckType -->|DETERMINISTIC| DetLoss2["Compute MSE/L1"]
    CheckType -->|PROBABILISTIC| MdnLoss2["Compute MDN loss"]
    CheckType -->|MULTISTREAM_HYBRID| MultiLoss["Compute per-stream losses"]
    CheckType -->|DIFFUSION| DiffLoss2["Compute noise loss"]
    
    DetLoss2 --> CheckPitchReg{"pitch_reg_weight > 0?"}
    MdnLoss2 --> CheckPitchReg
    MultiLoss --> CheckPitchReg
    DiffLoss2 --> CheckPitchReg
    
    CheckPitchReg -->|Yes| AddPitchReg["loss += λ * L_pitch"]
    CheckPitchReg -->|No| SkipPitchReg["loss = loss_feats"]
    
    AddPitchReg --> Backward{"train mode?"}
    SkipPitchReg --> Backward
    
    Backward -->|Yes| DoBackward["loss.backward()<br/>optimizer.step()"]
    Backward -->|No| Return["return loss, metrics"]
    
    DoBackward --> Return
```

Sources: [nnsvs/bin/train.py:46-136](), [nnsvs/bin/train_acoustic.py:33-203]()

## Summary Table

| Loss Type | Function/Method | Location | Used By |
|-----------|----------------|----------|---------|
| MSE | `nn.MSELoss` | PyTorch | DETERMINISTIC models |
| L1 | `nn.L1Loss` | PyTorch | DETERMINISTIC models |
| MDN | `mdn_loss()` | [nnsvs/mdn.py:78-154]() | PROBABILISTIC models |
| Multi-stream Hybrid | Per-stream loss sum | [nnsvs/bin/train_acoustic.py:81-133]() | MULTISTREAM_HYBRID models |
| Diffusion | MSE/L1 on noise | [nnsvs/bin/train_acoustic.py:95-104]() | DIFFUSION models |
| Pitch Regularization | L1 on residual F0 | [nnsvs/bin/train_acoustic.py:175-187]() | ResF0 acoustic models |
| GAN Adversarial | Hinge loss | [nnsvs/bin/train_postfilter.py:110-119]() | Post-filter discriminator |
| GAN Feature Matching | L1 on feature maps | [nnsvs/bin/train_postfilter.py:121-126]() | Post-filter generator |

Sources: [nnsvs/mdn.py:78-154](), [nnsvs/bin/train.py:46-136](), [nnsvs/bin/train_acoustic.py:33-203](), [nnsvs/bin/train_postfilter.py:52-145]()

---

# Page: Configuration with Hydra

# Configuration with Hydra

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nnsvs/base.py](nnsvs/base.py)
- [nnsvs/bin/conf/train/data/defaults.yaml](nnsvs/bin/conf/train/data/defaults.yaml)
- [nnsvs/bin/conf/train/train/defaults.yaml](nnsvs/bin/conf/train/train/defaults.yaml)
- [nnsvs/bin/conf/train_acoustic/data/defaults.yaml](nnsvs/bin/conf/train_acoustic/data/defaults.yaml)
- [nnsvs/bin/conf/train_postfilter/data/defaults.yaml](nnsvs/bin/conf/train_postfilter/data/defaults.yaml)
- [nnsvs/bin/conf/train_postfilter/train/defaults.yaml](nnsvs/bin/conf/train_postfilter/train/defaults.yaml)
- [nnsvs/bin/generate.py](nnsvs/bin/generate.py)
- [nnsvs/bin/synthesis.py](nnsvs/bin/synthesis.py)
- [nnsvs/bin/train.py](nnsvs/bin/train.py)
- [nnsvs/bin/train_postfilter.py](nnsvs/bin/train_postfilter.py)
- [nnsvs/gen.py](nnsvs/gen.py)
- [nnsvs/mdn.py](nnsvs/mdn.py)
- [nnsvs/model.py](nnsvs/model.py)
- [nnsvs/multistream.py](nnsvs/multistream.py)
- [nnsvs/train_util.py](nnsvs/train_util.py)
- [tests/test_mdn.py](tests/test_mdn.py)

</details>



This page documents the Hydra configuration system used throughout NNSVS for managing training, synthesis, and generation parameters. For information about the actual training workflow, see [Standard Model Training](#4.4) and [GAN-based Post-filter Training](#4.5). For details on how configurations are used during synthesis, see [Generation Pipeline](#5.1).

## Overview

NNSVS uses [Hydra](https://hydra.cc/), a Python framework for hierarchical configuration management, to organize training and inference parameters. Hydra enables:

- **Hierarchical YAML configs**: Composable configuration files organized by purpose (model, data, training)
- **Command-line overrides**: Modify any parameter without editing files
- **Dynamic instantiation**: Create model instances directly from configuration using `hydra.utils.instantiate()`
- **Experiment management**: Automatic output directory management and run tracking
- **Type safety**: Configuration validation via OmegaConf

All training scripts ([nnsvs/bin/train.py:263](), [nnsvs/bin/train_postfilter.py:433](), [nnsvs/bin/train_acoustic.py]()) and synthesis scripts ([nnsvs/bin/synthesis.py:24](), [nnsvs/bin/generate.py:24]()) use the `@hydra.main` decorator to enable configuration management.

**Sources:** [nnsvs/train_util.py:1-46](), [nnsvs/bin/train.py:1-10]()

## Configuration File Hierarchy

### Directory Structure

Configuration files follow a hierarchical structure under `nnsvs/bin/conf/`:

```
nnsvs/bin/conf/
├── train/                    # Standard model training
│   ├── config.yaml           # Main config file
│   ├── data/
│   │   └── defaults.yaml     # Data loading parameters
│   ├── train/
│   │   └── defaults.yaml     # Training loop parameters
│   └── model/
│       ├── timelag/          # Timelag model configs
│       ├── duration/         # Duration model configs
│       └── acoustic/         # Acoustic model configs
├── train_postfilter/         # GAN-based post-filter training
│   ├── config.yaml
│   ├── data/defaults.yaml
│   ├── train/defaults.yaml
│   └── model/
├── train_acoustic/           # Acoustic model training
│   └── ...
├── synthesis/                # Waveform synthesis
│   └── config.yaml
└── generate/                 # Feature generation
    └── config.yaml
```

The `@hydra.main` decorator specifies which config directory and file to load:

```python
@hydra.main(config_path="conf/train", config_name="config")
def my_app(config: DictConfig) -> None:
    ...
```

**Sources:** [nnsvs/bin/train.py:263](), [nnsvs/bin/train_postfilter.py:433]()

### Configuration File Organization

```mermaid
graph TB
    subgraph "Config Path: conf/train"
        ConfigYAML["config.yaml<br/>Main entry point"]
        
        subgraph "Config Groups"
            DataDefaults["data/defaults.yaml<br/>Dataset paths, batch size"]
            TrainDefaults["train/defaults.yaml<br/>Epochs, optimizer, LR"]
            ModelConfigs["model/[type]/[variant].yaml<br/>Network architecture"]
        end
    end
    
    subgraph "Loaded Configuration Object"
        DictConfig["DictConfig<br/>config.data<br/>config.train<br/>config.model"]
    end
    
    subgraph "Usage in Code"
        Setup["setup(config, device)<br/>train_util.py:656"]
        GetDataLoaders["get_data_loaders(config.data)<br/>train_util.py:399"]
        Instantiate["hydra.utils.instantiate<br/>(config.model.netG)"]
        Optimizer["optim.Adam(**config.train.optim)"]
    end
    
    ConfigYAML --> DataDefaults
    ConfigYAML --> TrainDefaults
    ConfigYAML --> ModelConfigs
    
    DataDefaults --> DictConfig
    TrainDefaults --> DictConfig
    ModelConfigs --> DictConfig
    
    DictConfig --> Setup
    Setup --> GetDataLoaders
    Setup --> Instantiate
    Setup --> Optimizer
```

**Sources:** [nnsvs/train_util.py:656-785](), [nnsvs/bin/train.py:263-294]()

## Core Configuration Parameters

### Data Configuration

The data configuration group controls dataset loading and batching. Key parameters are defined in [nnsvs/bin/conf/train/data/defaults.yaml:1-36]():

| Parameter | Type | Description |
|-----------|------|-------------|
| `train_no_dev.in_dir` | str | Path to training input features |
| `train_no_dev.out_dir` | str | Path to training output features |
| `dev.in_dir` | str | Path to validation input features |
| `dev.out_dir` | str | Path to validation output features |
| `batch_size` | int | Fixed batch size (default: 8) |
| `batch_max_frames` | int | Dynamic batching by max frames (default: -1) |
| `num_workers` | int | DataLoader worker processes |
| `filter_long_segments` | bool | Filter sequences exceeding `filter_num_frames` |
| `filter_num_frames` | int | Maximum frames per sequence (default: 6000) |
| `max_time_frames` | int | Random segment length for training (default: -1) |
| `in_scaler_path` | str | Path to input feature scaler (.joblib) |
| `out_scaler_path` | str | Path to output feature scaler (.joblib) |

Dynamic batching is implemented in [nnsvs/train_util.py:162-219]() via `batch_by_size()`, which creates variable-size batches based on total frame count rather than utterance count.

**Sources:** [nnsvs/bin/conf/train/data/defaults.yaml:1-36](), [nnsvs/train_util.py:399-520]()

### Training Configuration

Training parameters control the optimization loop, defined in [nnsvs/bin/conf/train/train/defaults.yaml:1-43]():

| Parameter | Type | Description |
|-----------|------|-------------|
| `out_dir` | str | Output directory for checkpoints |
| `log_dir` | str | TensorBoard log directory |
| `nepochs` | int | Number of training epochs (default: 50) |
| `max_train_steps` | int | Alternative to nepochs, -1 to use nepochs |
| `checkpoint_epoch_interval` | int | Save checkpoint every N epochs |
| `feats_criterion` | str | Loss function: "mse" or "mae" |
| `stream_wise_loss` | bool | Apply loss per stream with weighting |
| `use_amp` | bool | Use automatic mixed precision (AMP) |
| `use_ddp` | bool | Use distributed data parallel |
| `use_detect_anomaly` | bool | Enable PyTorch anomaly detection |

The optimizer and scheduler are configured under `optim`:

```yaml
optim:
  optimizer:
    name: Adam
    params:
      lr: 0.001
      betas: [0.9, 0.999]
      weight_decay: 0.0
  lr_scheduler:
    name: StepLR
    params:
      step_size: 20
      gamma: 0.5
```

These are instantiated in [nnsvs/train_util.py:617-626]():

```python
optimizer_class = getattr(optim, config.train.optim.optimizer.name)
optimizer = optimizer_class(model.parameters(), **config.train.optim.optimizer.params)

lr_scheduler_class = getattr(optim.lr_scheduler, config.train.optim.lr_scheduler.name)
lr_scheduler = lr_scheduler_class(optimizer, **config.train.optim.lr_scheduler.params)
```

**Sources:** [nnsvs/bin/conf/train/train/defaults.yaml:1-43](), [nnsvs/train_util.py:617-729]()

### GAN Training Configuration

Post-filter training with GANs uses additional parameters in [nnsvs/bin/conf/train_postfilter/train/defaults.yaml:1-80]():

| Parameter | Type | Description |
|-----------|------|-------------|
| `gan_type` | str | GAN loss type: "lsgan", "vanilla-gan", "hinge" |
| `mse_weight` | float | Weight for MSE reconstruction loss |
| `adv_weight` | float | Weight for adversarial loss |
| `fm_weight` | float | Weight for feature matching loss |
| `adv_streams` | list[bool] | Which streams to use in discriminator |
| `mask_nth_mgc_for_adv_loss` | int | Mask first N MGC coefficients |
| `vuv_mask` | bool | Mask unvoiced frames in adversarial loss |
| `pretrained_vocoder_checkpoint` | str | Path to vocoder for evaluation |

The training loop handles both generator and discriminator with separate optimizers under `optim.netG` and `optim.netD`, each with their own `clip_norm` parameter for gradient clipping.

**Sources:** [nnsvs/bin/conf/train_postfilter/train/defaults.yaml:1-80](), [nnsvs/bin/train_postfilter.py:28-249]()

## Model Instantiation with `_target_`

### Dynamic Class Instantiation

Hydra's `instantiate()` function creates model instances directly from configuration using the special `_target_` key, which specifies the fully-qualified class name:

```yaml
# Example model config
model:
  netG:
    _target_: nnsvs.acoustic_models.NPSSMultistreamParametricModel
    in_dim: 300
    out_dim: 199
    stream_sizes: [180, 3, 1, 15]
    reduction_factor: 1
```

This is instantiated in code via [nnsvs/train_util.py:704]():

```python
model = hydra.utils.instantiate(config.model.netG).to(device)
```

Hydra internally performs:
1. Import the class specified in `_target_`
2. Pass all other keys as constructor keyword arguments
3. Return the instantiated object

**Sources:** [nnsvs/train_util.py:703-710](), [nnsvs/bin/train.py:36-42]()

### Model Configuration Flow

```mermaid
graph LR
    subgraph "YAML Config"
        ModelYAML["model:<br/>  netG:<br/>    _target_: nnsvs.model.MDN<br/>    in_dim: 300<br/>    hidden_dim: 512<br/>    out_dim: 63"]
    end
    
    subgraph "Hydra Processing"
        LoadConfig["OmegaConf.load()"]
        Instantiate["hydra.utils.instantiate<br/>(config.model.netG)"]
    end
    
    subgraph "Python Objects"
        ImportClass["Import class:<br/>nnsvs.model.MDN"]
        CallConstructor["MDN(in_dim=300,<br/>hidden_dim=512,<br/>out_dim=63)"]
        ModelInstance["MDN instance"]
    end
    
    subgraph "Training Usage"
        ToDevice[".to(device)"]
        Forward["model(x, lengths)"]
    end
    
    ModelYAML --> LoadConfig
    LoadConfig --> Instantiate
    Instantiate --> ImportClass
    ImportClass --> CallConstructor
    CallConstructor --> ModelInstance
    ModelInstance --> ToDevice
    ToDevice --> Forward
```

**Sources:** [nnsvs/train_util.py:703-715](), [nnsvs/bin/synthesis.py:35-42]()

### Common Model Targets

The following `_target_` values are commonly used:

| Model Type | Target Class | Usage |
|------------|--------------|-------|
| Timelag | `nnsvs.model.MDN` | Probabilistic timelag prediction |
| Timelag | `nnsvs.model.VariancePredictor` | Deterministic timelag prediction |
| Duration | `nnsvs.model.MDN` | Probabilistic duration prediction |
| Duration | `nnsvs.model.VariancePredictor` | Deterministic duration prediction |
| Acoustic | `nnsvs.acoustic_models.NPSSMultistreamParametricModel` | Multi-stream WORLD features |
| Acoustic | `nnsvs.acoustic_models.MultistreamSeparateF0MelModel` | Multi-stream mel-spectrogram |
| Acoustic | `nnsvs.acoustic_models.GaussianDiffusion` | Diffusion-based acoustic model |
| Post-filter | `nnsvs.postfilters.Conv2dPostFilter` | Convolutional post-filter |
| Discriminator | `nnsvs.gan.Discriminator` | Multi-scale discriminator |

**Sources:** [nnsvs/model.py:16-31](), [nnsvs/acoustic_models.py]()

## Command-Line Configuration Overrides

### Override Syntax

Hydra supports command-line parameter overrides using dot notation:

```bash
# Override single parameter
nnsvs-train train.nepochs=100

# Override nested parameter
nnsvs-train train.optim.optimizer.params.lr=0.0001

# Override multiple parameters
nnsvs-train train.nepochs=100 data.batch_size=16 model.netG.hidden_dim=256

# Override with complex types
nnsvs-train model.stream_sizes=[180,3,1,15]
```

These overrides are parsed by Hydra and merged into the config object before being passed to the application function.

**Sources:** [nnsvs/bin/train.py:263-342]()

### Changing Configuration Groups

Select different configuration files within a group using `+` or `~` syntax:

```bash
# Use a different model configuration
nnsvs-train model=acoustic/npss

# Use a different optimizer
nnsvs-train train=optimizer/radam

# Add a new config group
nnsvs-train +experiment=baseline
```

**Sources:** Hydra documentation, [nnsvs/bin/train.py:263]()

### Resume Training Example

Resuming from a checkpoint uses configuration overrides:

```bash
nnsvs-train \
  train.resume.checkpoint=exp/latest.pth \
  train.resume.load_optimizer=true \
  train.nepochs=100
```

The resume logic is handled in [nnsvs/train_util.py:629-653]():

```python
def _resume(logger, resume_config, model, optimizer, lr_scheduler):
    if resume_config.checkpoint is not None and len(resume_config.checkpoint) > 0:
        checkpoint = torch.load(to_absolute_path(resume_config.checkpoint))
        model.load_state_dict(checkpoint["state_dict"])
        if resume_config.load_optimizer:
            optimizer.load_state_dict(checkpoint["optimizer_state"])
            lr_scheduler.load_state_dict(checkpoint["lr_scheduler_state"])
```

**Sources:** [nnsvs/train_util.py:629-653](), [nnsvs/bin/conf/train/train/defaults.yaml:36-38]()

## Integration with Training Infrastructure

### Setup Function

The `setup()` function in [nnsvs/train_util.py:656-785]() is the central configuration processing point:

```mermaid
graph TB
    ConfigObj["DictConfig object<br/>from @hydra.main"]
    
    subgraph "setup() Function"
        LogConfig["Log config:<br/>OmegaConf.to_yaml(config)"]
        InitSeed["Initialize seed:<br/>init_seed(config.seed)"]
        InstantiateModel["Instantiate model:<br/>hydra.utils.instantiate<br/>(config.model.netG)"]
        CreateOptim["Create optimizer:<br/>getattr(optim, config.train.optim)"]
        CreateScheduler["Create LR scheduler"]
        LoadScalers["Load scalers:<br/>joblib.load(config.data.*_scaler_path)"]
        GetDataLoaders["Create data loaders:<br/>get_data_loaders(config.data)"]
        SetupMLflow["Setup MLflow tracking"]
        SetupTensorBoard["Setup TensorBoard writer"]
        Resume["Resume from checkpoint"]
    end
    
    Returns["Return:<br/>(model, optimizer, lr_scheduler,<br/>grad_scaler, data_loaders,<br/>samplers, writer, logger,<br/>in_scaler, out_scaler)"]
    
    ConfigObj --> LogConfig
    LogConfig --> InitSeed
    InitSeed --> InstantiateModel
    InstantiateModel --> CreateOptim
    CreateOptim --> CreateScheduler
    CreateScheduler --> LoadScalers
    LoadScalers --> GetDataLoaders
    GetDataLoaders --> SetupMLflow
    SetupMLflow --> SetupTensorBoard
    SetupTensorBoard --> Resume
    Resume --> Returns
```

**Sources:** [nnsvs/train_util.py:656-785]()

### Configuration Logging

The configuration is logged at the start of training via [nnsvs/train_util.py:676]():

```python
logger.info(OmegaConf.to_yaml(config))
```

For MLflow integration, all config parameters are logged as params in [nnsvs/train_util.py:72-86]():

```python
def log_params_from_omegaconf_dict(params):
    for param_name, element in params.items():
        _explore_recursive(param_name, element)

def _explore_recursive(parent_name, element):
    if isinstance(element, DictConfig):
        for k, v in element.items():
            if isinstance(v, DictConfig) or isinstance(v, ListConfig):
                _explore_recursive(f"{parent_name}.{k}", v)
            else:
                mlflow.log_param(f"{parent_name}.{k}", v)
```

This is called in [nnsvs/bin/train.py:302]():

```python
log_params_from_omegaconf_dict(config)
```

**Sources:** [nnsvs/train_util.py:72-86](), [nnsvs/bin/train.py:297-316]()

## Synthesis and Generation Configurations

### Synthesis Configuration Structure

The synthesis script uses a separate config structure in `conf/synthesis/`:

```yaml
# Key synthesis parameters
synthesis:
  sample_rate: 48000
  frame_period: 5
  feature_type: world  # or "mel"
  vocoder_type: world  # "world", "usfgan", "sifigan"
  qst: path/to/questions.hed
  
  # Post-processing
  post_filter_type: gv
  trajectory_smoothing: true
  trajectory_smoothing_cutoff: 50
  vuv_threshold: 0.5
  
  # F0 manipulation
  log_f0_conditioning: true
  pre_f0_shift_in_cent: 0
  post_f0_shift_in_cent: 0
  
# Model paths
timelag:
  model_yaml: path/to/timelag_model.yaml
  checkpoint: path/to/timelag.pth
  in_scaler_path: path/to/in_timelag_scaler.joblib
  out_scaler_path: path/to/out_timelag_scaler.joblib

duration:
  model_yaml: path/to/duration_model.yaml
  checkpoint: path/to/duration.pth
  in_scaler_path: path/to/in_duration_scaler.joblib
  out_scaler_path: path/to/out_duration_scaler.joblib

acoustic:
  model_yaml: path/to/acoustic_model.yaml
  checkpoint: path/to/acoustic.pth
  in_scaler_path: path/to/in_acoustic_scaler.joblib
  out_scaler_path: path/to/out_acoustic_scaler.joblib
```

Each model's `model_yaml` is loaded and used to instantiate the model in [nnsvs/bin/synthesis.py:36-69]():

```python
timelag_config = OmegaConf.load(to_absolute_path(config.timelag.model_yaml))
timelag_model = hydra.utils.instantiate(timelag_config.netG).to(device)
checkpoint = torch.load(to_absolute_path(config.timelag.checkpoint))
timelag_model.load_state_dict(checkpoint["state_dict"])
```

**Sources:** [nnsvs/bin/synthesis.py:24-98](), [nnsvs/gen.py:52-641]()

## Configuration Best Practices

### Absolute Path Handling

Hydra changes the working directory to an output directory by default. Use `to_absolute_path()` for file paths:

```python
from hydra.utils import to_absolute_path

in_scaler = joblib.load(to_absolute_path(config.data.in_scaler_path))
```

This is used extensively in [nnsvs/train_util.py:760-772]() and [nnsvs/bin/synthesis.py:36-96]().

**Sources:** [nnsvs/train_util.py:22](), [nnsvs/bin/synthesis.py:8]()

### Type Validation

Access configuration values as attributes with type validation:

```python
# config is a DictConfig object
nepochs = config.train.nepochs  # Validated access
lr = config.train.optim.optimizer.params.lr
```

OmegaConf provides runtime type checking and helpful error messages for missing keys.

**Sources:** [nnsvs/train_util.py:676](), [omegaconf documentation]

### Conditional Configuration

Check for optional parameters before use:

```python
if "use_amp" in config.train and config.train.use_amp:
    grad_scaler = GradScaler()
else:
    grad_scaler = None
```

This pattern appears in [nnsvs/train_util.py:697-701]() and [nnsvs/bin/train.py:156-162]().

**Sources:** [nnsvs/train_util.py:697-701](), [nnsvs/train_util.py:759-772]()

### Multi-Stage Configuration

For multi-stage pipelines (timelag → duration → acoustic → vocoder), each stage has its own model config that is loaded independently:

```python
# Each model has its own config file
timelag_config = OmegaConf.load(config.timelag.model_yaml)
duration_config = OmegaConf.load(config.duration.model_yaml)
acoustic_config = OmegaConf.load(config.acoustic.model_yaml)
```

This allows each model to have different architectures, hyperparameters, and feature configurations while being orchestrated by a single synthesis config.

**Sources:** [nnsvs/bin/synthesis.py:36-74]()

---

# Page: Standard Model Training

# Standard Model Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nnsvs/acoustic_models/__init__.py](nnsvs/acoustic_models/__init__.py)
- [nnsvs/acoustic_models/multistream.py](nnsvs/acoustic_models/multistream.py)
- [nnsvs/acoustic_models/sinsy.py](nnsvs/acoustic_models/sinsy.py)
- [nnsvs/acoustic_models/tacotron_f0.py](nnsvs/acoustic_models/tacotron_f0.py)
- [nnsvs/acoustic_models/util.py](nnsvs/acoustic_models/util.py)
- [nnsvs/base.py](nnsvs/base.py)
- [nnsvs/bin/generate.py](nnsvs/bin/generate.py)
- [nnsvs/bin/synthesis.py](nnsvs/bin/synthesis.py)
- [nnsvs/bin/train.py](nnsvs/bin/train.py)
- [nnsvs/bin/train_acoustic.py](nnsvs/bin/train_acoustic.py)
- [nnsvs/diffsinger/denoiser.py](nnsvs/diffsinger/denoiser.py)
- [nnsvs/diffsinger/diffusion.py](nnsvs/diffsinger/diffusion.py)
- [nnsvs/gen.py](nnsvs/gen.py)
- [nnsvs/layers/__init__.py](nnsvs/layers/__init__.py)
- [nnsvs/layers/conv.py](nnsvs/layers/conv.py)
- [nnsvs/mdn.py](nnsvs/mdn.py)
- [nnsvs/model.py](nnsvs/model.py)
- [nnsvs/multistream.py](nnsvs/multistream.py)
- [nnsvs/train_util.py](nnsvs/train_util.py)
- [tests/test_acoustic_models.py](tests/test_acoustic_models.py)
- [tests/test_diffusion.py](tests/test_diffusion.py)
- [tests/test_mdn.py](tests/test_mdn.py)
- [tests/test_model.py](tests/test_model.py)
- [tests/test_model_configs.py](tests/test_model_configs.py)
- [tests/util.py](tests/util.py)

</details>



This page documents the standard training workflow for timelag, duration, and acoustic models in NNSVS. These models predict phoneme timing and spectral features from linguistic/musical input. For GAN-based post-filter training, see [GAN-based Post-filter Training](#4.5). For general training infrastructure and utilities, see [Training Infrastructure](#4.1).

---

## Overview

NNSVS provides two main training entry points for standard (non-GAN) models:

| Entry Point | Models Trained | Prediction Types Supported |
|-------------|---------------|---------------------------|
| `nnsvs-train` ([nnsvs/bin/train.py]()) | Timelag, Duration | DETERMINISTIC, PROBABILISTIC |
| `nnsvs-train-acoustic` ([nnsvs/bin/train_acoustic.py]()) | Acoustic | DETERMINISTIC, PROBABILISTIC, MULTISTREAM_HYBRID, DIFFUSION |

Both scripts follow a similar architecture but `train_acoustic.py` includes additional features for acoustic modeling such as pitch regularization, multi-stream handling, and residual F0 prediction.

**Sources:** [nnsvs/bin/train.py:1-343](), [nnsvs/bin/train_acoustic.py:1-399]()

---

## Training Pipeline Architecture

```mermaid
graph TB
    subgraph "Hydra Configuration"
        ConfigYAML["config.yaml<br/>model/train/data"]
        ModelYAML["model/*.yaml<br/>netG specification"]
        DataYAML["data.yaml<br/>paths/batch_size"]
    end
    
    subgraph "Setup Phase - setup()"
        LoadConfig["Load Hydra Config"]
        InitModel["Instantiate Model<br/>hydra.utils.instantiate"]
        InitOptim["Create Optimizer<br/>optim.Adam, etc."]
        InitScheduler["Create LR Scheduler<br/>ExponentialLR, etc."]
        CreateLoaders["Create DataLoaders<br/>get_data_loaders()"]
        LoadScalers["Load Scalers<br/>in_scaler/out_scaler"]
        Resume["Resume from Checkpoint<br/>if specified"]
    end
    
    subgraph "Training Loop - train_loop()"
        Epoch["For each epoch"]
        Phase["For each phase<br/>train_no_dev/dev"]
        Batch["For each batch"]
        TrainStep["train_step()<br/>forward + backward"]
        LRStep["lr_scheduler.step()"]
        SaveCkpt["save_checkpoint()<br/>best + interval"]
    end
    
    subgraph "Train Step - train_step()"
        Forward["model(x, lengths, y)"]
        ComputeLoss["Compute Loss<br/>by prediction_type()"]
        Backward["loss.backward()"]
        OptimStep["optimizer.step()"]
        Metrics["Compute Distortions<br/>RMSE, etc."]
    end
    
    ConfigYAML --> LoadConfig
    ModelYAML --> LoadConfig
    DataYAML --> LoadConfig
    
    LoadConfig --> InitModel
    InitModel --> InitOptim
    InitOptim --> InitScheduler
    InitScheduler --> CreateLoaders
    CreateLoaders --> LoadScalers
    LoadScalers --> Resume
    
    Resume --> Epoch
    Epoch --> Phase
    Phase --> Batch
    Batch --> TrainStep
    TrainStep --> Forward
    Forward --> ComputeLoss
    ComputeLoss --> Backward
    Backward --> OptimStep
    OptimStep --> Metrics
    Metrics --> Batch
    Batch --> LRStep
    LRStep --> SaveCkpt
    SaveCkpt --> Epoch
```

**Sources:** [nnsvs/bin/train.py:138-261](), [nnsvs/train_util.py:656-785]()

---

## Setup Phase

The `setup()` function in [nnsvs/train_util.py:656-785]() initializes all training components:

### Model Instantiation

Models are instantiated using Hydra's `instantiate()` function, which reads the `_target_` field in configuration files to determine the model class:

```python
model = hydra.utils.instantiate(config.model.netG).to(device)
```

All models inherit from `BaseModel` ([nnsvs/base.py:74-158]()) and must implement:
- `forward(x, lengths, y)` - training forward pass
- `inference(x, lengths)` - inference (may differ from forward for MDN/autoregressive models)
- `prediction_type()` - returns `PredictionType` enum value

### Optimizer and Scheduler Initialization

```python
optimizer_class = getattr(optim, config.train.optim.optimizer.name)
optimizer = optimizer_class(model.parameters(), **config.train.optim.optimizer.params)

lr_scheduler_class = getattr(optim.lr_scheduler, config.train.optim.lr_scheduler.name)
lr_scheduler = lr_scheduler_class(optimizer, **config.train.optim.lr_scheduler.params)
```

Common configurations:
- Optimizer: Adam with learning rate 0.001
- Scheduler: ExponentialLR with gamma 0.999

### Data Loaders

The `get_data_loaders()` function ([nnsvs/train_util.py:399-520]()) creates PyTorch `DataLoader` instances for training and validation:

- **Dynamic Batching**: If `batch_max_frames > 0`, batches are created using `batch_by_size()` ([nnsvs/train_util.py:162-219]()) to maximize GPU utilization
- **Fixed Batching**: Otherwise uses standard `batch_size` parameter
- **Distributed Training**: Automatically creates `DistributedSampler` when `dist.is_initialized()`

### Scaler Loading

Input and output feature scalers are loaded from joblib files:

```python
in_scaler = joblib.load(config.data.in_scaler_path)  # MinMaxScaler
out_scaler = joblib.load(config.data.out_scaler_path)  # StandardScaler
```

These are converted to PyTorch-compatible versions for efficient GPU computation during training.

**Sources:** [nnsvs/train_util.py:656-785](), [nnsvs/train_util.py:399-520](), [nnsvs/train_util.py:162-219]()

---

## Training Loop

The `train_loop()` function orchestrates the training process:

```mermaid
graph TB
    Start["Start Training"]
    
    subgraph "Epoch Loop"
        EpochStart["For epoch in 1..nepochs"]
        
        subgraph "Phase Loop"
            PhaseStart["For phase in<br/>[train_no_dev, dev]"]
            SetEpoch["Set epoch for sampler<br/>if distributed"]
            
            subgraph "Batch Loop"
                BatchStart["For batch in dataloader"]
                SortLength["Sort by length<br/>for PackedSequence"]
                CallTrainStep["train_step()<br/>train=True/False"]
                LogMetrics["Log metrics<br/>to TensorBoard/MLflow"]
                IncrIter["train_iter += 1<br/>if training"]
            end
            
            ComputeAvg["Compute average loss"]
            LogEpoch["Log to TensorBoard/MLflow"]
            CheckBest["Check if best dev loss"]
            SaveBest["save_checkpoint(is_best=True)"]
        end
        
        LRStep["lr_scheduler.step()"]
        CheckInterval["Check checkpoint interval"]
        SaveInterval["save_checkpoint(is_best=False)"]
    end
    
    SaveFinal["Save final checkpoint"]
    End["Return dev loss"]
    
    Start --> EpochStart
    EpochStart --> PhaseStart
    PhaseStart --> SetEpoch
    SetEpoch --> BatchStart
    BatchStart --> SortLength
    SortLength --> CallTrainStep
    CallTrainStep --> LogMetrics
    LogMetrics --> IncrIter
    IncrIter --> BatchStart
    BatchStart --> ComputeAvg
    ComputeAvg --> LogEpoch
    LogEpoch --> CheckBest
    CheckBest -->|"dev & loss < best"| SaveBest
    CheckBest --> PhaseStart
    SaveBest --> PhaseStart
    PhaseStart --> LRStep
    LRStep --> CheckInterval
    CheckInterval -->|"epoch % interval == 0"| SaveInterval
    CheckInterval --> EpochStart
    SaveInterval --> EpochStart
    EpochStart --> SaveFinal
    SaveFinal --> End
```

### Key Features

**Two-Phase Training**: Each epoch processes both training (`train_no_dev`) and validation (`dev`) data. Models are set to train mode during training and eval mode during validation.

**Batch Sorting**: Batches are sorted by length in descending order ([nnsvs/bin/train.py:185-189]()) to support PyTorch's `PackedSequence` for variable-length sequences in RNN-based models.

**Distributed Training Support**: When using DistributedDataParallel (DDP), the sampler epoch is set ([nnsvs/bin/train.py:177-178]()) to ensure different data shuffling across epochs.

**Sources:** [nnsvs/bin/train.py:138-261]()

---

## Train Step Implementation

The `train_step()` function handles the forward pass, loss computation, and optimization for a single batch.

### Standard Model Train Step (train.py)

```mermaid
graph TB
    Input["Input: in_feats, out_feats,<br/>lengths, model, optimizer"]
    
    SetMode["Set model.train()<br/>or model.eval()"]
    ZeroGrad["optimizer.zero_grad()"]
    
    Preprocess["model.preprocess_target(out_feats)<br/>(FIR filter for SAR models)"]
    
    Forward["pred_out_feats = model(in_feats, lengths)"]
    
    CheckType["Check model.prediction_type()"]
    
    subgraph "PROBABILISTIC"
        MDNLoss["pi, sigma, mu = pred_out_feats<br/>loss = mdn_loss(pi, sigma, mu, out_feats)"]
        MDNInfer["mu, sigma = mdn_get_most_probable_sigma_and_mu()"]
    end
    
    subgraph "DETERMINISTIC"
        CheckStreamWise{"stream_wise_loss?"}
        StreamLoss["Split streams<br/>Weighted MSE/L1 per stream"]
        GlobalLoss["MSE/L1 on all features"]
    end
    
    Mask["Apply mask<br/>make_non_pad_mask(lengths)"]
    
    Distortions["Compute distortions<br/>RMSE on denormalized features"]
    
    CheckTrain{"train?"}
    Backward["loss.backward()"]
    OptimStep["optimizer.step()"]
    
    Return["Return loss, distortions"]
    
    Input --> SetMode
    SetMode --> ZeroGrad
    ZeroGrad --> Preprocess
    Preprocess --> Forward
    Forward --> CheckType
    
    CheckType -->|PROBABILISTIC| MDNLoss
    CheckType -->|DETERMINISTIC| CheckStreamWise
    
    MDNLoss --> Mask
    MDNInfer --> Distortions
    
    CheckStreamWise -->|Yes| StreamLoss
    CheckStreamWise -->|No| GlobalLoss
    StreamLoss --> Mask
    GlobalLoss --> Mask
    
    Mask --> Distortions
    Distortions --> CheckTrain
    CheckTrain -->|Yes| Backward
    Backward --> OptimStep
    OptimStep --> Return
    CheckTrain -->|No| Return
```

**Key Components:**

1. **Prediction Type Handling** ([nnsvs/bin/train.py:70-117]()):
   - **PROBABILISTIC**: Models output MDN parameters (π, σ, μ). Loss is negative log-likelihood via `mdn_loss()` ([nnsvs/mdn.py:78-154]())
   - **DETERMINISTIC**: Models output features directly. Loss is MSE or L1 via `nn.MSELoss` or `nn.L1Loss`

2. **Stream-Wise Loss** ([nnsvs/bin/train.py:100-112]()):
   - When `stream_wise_loss=True`, features are split into streams (e.g., MGC, LF0, VUV, BAP)
   - Each stream gets its own loss weight based on `stream_weights` or proportional to stream size
   - Computed via `get_stream_weight()` ([nnsvs/train_util.py:607-614]())

3. **Masking** ([nnsvs/bin/train.py:88]()):
   - Padded time steps are excluded from loss computation using `make_non_pad_mask(lengths)`
   - Essential for variable-length sequences

4. **Mixed Precision Training** ([nnsvs/bin/train.py:84-117]()):
   - When `grad_scaler` is provided, uses `autocast()` for forward pass and loss computation
   - Applies gradient scaling before backward pass

**Sources:** [nnsvs/bin/train.py:46-136](), [nnsvs/mdn.py:78-154](), [nnsvs/train_util.py:607-614]()

### Acoustic Model Train Step (train_acoustic.py)

The acoustic model train step extends the standard implementation with additional features:

```mermaid
graph TB
    Input["Input: in_feats, out_feats,<br/>lengths, model, optimizer"]
    
    Forward["outs = model(in_feats, lengths, out_feats)"]
    
    CheckResF0{"model.has_residual_lf0_prediction()"}
    
    ParseOuts["pred_out_feats, lf0_residual = outs"]
    ParseNoRes["pred_out_feats = outs<br/>lf0_residual = None"]
    
    CheckType["Check model.prediction_type()"]
    
    subgraph "MULTISTREAM_HYBRID"
        SplitStreams["Split into streams<br/>(mgc, lf0, vuv, bap)"]
        
        subgraph "Per Stream"
            CheckStreamType{"Stream type?"}
            DiffusionLoss["DIFFUSION:<br/>noise, x_recon = stream<br/>MSE(noise, x_recon)"]
            MDNStreamLoss["MDN:<br/>pi, sigma, mu = stream<br/>mdn_loss(...)"]
            DetermStreamLoss["DETERMINISTIC:<br/>MSE/L1 loss"]
        end
        
        WeightedSum["Weighted sum<br/>if stream_wise_loss"]
    end
    
    subgraph "Pitch Regularization"
        CheckPitchReg{"pitch_reg_weight > 0<br/>and lf0_residual?"}
        DynWeight["Compute dynamic weights<br/>per note segment"]
        PitchLoss["L1 loss on lf0_residual<br/>weighted by dynamics"]
    end
    
    CombineLoss["loss = loss_feats +<br/>pitch_reg_weight * loss_pitch"]
    
    Backward["loss.backward() +<br/>optimizer.step()"]
    
    Input --> Forward
    Forward --> CheckResF0
    CheckResF0 -->|Yes| ParseOuts
    CheckResF0 -->|No| ParseNoRes
    
    ParseOuts --> CheckType
    ParseNoRes --> CheckType
    
    CheckType -->|MULTISTREAM_HYBRID| SplitStreams
    SplitStreams --> CheckStreamType
    CheckStreamType --> DiffusionLoss
    CheckStreamType --> MDNStreamLoss
    CheckStreamType --> DetermStreamLoss
    
    DiffusionLoss --> WeightedSum
    MDNStreamLoss --> WeightedSum
    DetermStreamLoss --> WeightedSum
    
    WeightedSum --> CheckPitchReg
    
    CheckPitchReg -->|Yes| DynWeight
    DynWeight --> PitchLoss
    PitchLoss --> CombineLoss
    CheckPitchReg -->|No| CombineLoss
    
    CombineLoss --> Backward
```

**Key Features:**

1. **Multi-Stream Hybrid Handling** ([nnsvs/bin/train_acoustic.py:81-133]()):
   - Handles models that output multiple streams where each stream can be DETERMINISTIC, PROBABILISTIC (MDN), or DIFFUSION
   - Each stream is processed independently with its appropriate loss function
   - Examples: `NPSSMDNMultistreamParametricModel`, `MultistreamSeparateF0MelModel`

2. **Pitch Regularization** ([nnsvs/bin/train_acoustic.py:173-203]()):
   - For models with residual F0 prediction (e.g., `ResF0Conv1dResnet`)
   - Adds L1 loss on `lf0_residual` to encourage smooth pitch contours
   - Dynamic weighting via `compute_batch_pitch_regularization_weight()` ([nnsvs/train_util.py:1068-1103]())
   - Weights are higher during note transitions (dynamics) and lower on sustained notes

3. **Diffusion Model Support** ([nnsvs/bin/train_acoustic.py:95-104]()):
   - For streams using diffusion models (e.g., `GaussianDiffusion`)
   - Model outputs `(noise, x_recon)` tuple
   - Loss is MSE between predicted noise and reconstruction

**Sources:** [nnsvs/bin/train_acoustic.py:33-203](), [nnsvs/train_util.py:1068-1103]()

---

## Loss Function Details by Prediction Type

### DETERMINISTIC Loss

```python
criterion = nn.MSELoss(reduction="none")  # or nn.L1Loss
loss = criterion(pred_out_feats.masked_select(mask), 
                out_feats.masked_select(mask)).mean()
```

Used for standard regression models (FFN, Conv1dResnet, LSTMRNN, VariancePredictor).

**Sources:** [nnsvs/bin/train.py:63-68]()

### PROBABILISTIC Loss (MDN)

```python
pi, sigma, mu = model(x, lengths)  # (B, T, G, D) where G = num_gaussians
loss = mdn_loss(pi, sigma, mu, target)
```

The `mdn_loss()` function ([nnsvs/mdn.py:78-154]()) computes negative log-likelihood:

$$\mathcal{L} = -\log \sum_{k=1}^{K} \pi_k \mathcal{N}(y | \mu_k, \sigma_k^2)$$

Where:
- K = number of Gaussian components
- π = mixture weights (softmax normalized)
- μ = means for each Gaussian
- σ = standard deviations for each Gaussian

**Inference:** Uses `mdn_get_most_probable_sigma_and_mu()` ([nnsvs/mdn.py:167-212]()) to select the Gaussian with highest mixture weight.

**Sources:** [nnsvs/mdn.py:78-154](), [nnsvs/mdn.py:167-212]()

### MULTISTREAM_HYBRID Loss

For multi-stream acoustic models, each stream may have different prediction types:

```python
streams = split_streams(out_feats, model_config.stream_sizes)
loss = 0
for pred_stream, stream, weight in zip(pred_streams, streams, weights):
    if isinstance(pred_stream, tuple) and len(pred_stream) == 2:
        # Diffusion: (noise, x_recon)
        noise, x_recon = pred_stream
        loss += weight * MSE(noise, x_recon)
    elif isinstance(pred_stream, tuple) and len(pred_stream) == 3:
        # MDN: (pi, sigma, mu)
        pi, sigma, mu = pred_stream
        loss += weight * mdn_loss(pi, sigma, mu, stream)
    else:
        # Deterministic
        loss += weight * MSE(pred_stream, stream)
```

**Sources:** [nnsvs/bin/train_acoustic.py:81-133]()

### DIFFUSION Loss

For diffusion-based models ([nnsvs/diffsinger/diffusion.py:54-274]()):

```python
noise, x_recon = model(x, lengths, y)
loss = MSE(noise.masked_select(mask), x_recon.masked_select(mask))
```

The model learns to predict noise added at different diffusion timesteps during training. At inference, it iteratively denoises from random noise.

**Sources:** [nnsvs/diffsinger/diffusion.py:54-274]()

---

## Running Training

### Command Line Usage

**Timelag/Duration Training:**
```bash
nnsvs-train model.netG._target_=nnsvs.model.MDN \
    model.netG.in_dim=300 \
    model.netG.out_dim=1 \
    model.netG.hidden_dim=64 \
    model.netG.num_layers=2 \
    data.train_no_dev.in_dir=data/timelag/train_no_dev/in_timelag \
    data.train_no_dev.out_dir=data/timelag/train_no_dev/out_timelag \
    data.dev.in_dir=data/timelag/dev/in_timelag \
    data.dev.out_dir=data/timelag/dev/out_timelag \
    train.out_dir=exp/timelag
```

**Acoustic Training:**
```bash
nnsvs-train-acoustic \
    model.netG._target_=nnsvs.acoustic_models.NPSSMDNMultistreamParametricModel \
    model.netG.in_dim=300 \
    model.netG.out_dim=67 \
    model.stream_sizes=[60,1,1,5] \
    data.train_no_dev.in_dir=data/acoustic/train_no_dev/in_acoustic \
    data.train_no_dev.out_dir=data/acoustic/train_no_dev/out_acoustic \
    train.out_dir=exp/acoustic
```

### Configuration Files

Training configurations use Hydra's hierarchical config system. Base config:

```
nnsvs/bin/conf/train/
├── config.yaml              # Main config
├── model/
│   ├── mdn.yaml            # MDN model config
│   ├── conv1d_resnet.yaml  # Conv1dResnet config
│   └── ...
├── train/
│   └── default.yaml        # Training hyperparameters
└── data/
    └── default.yaml        # Data loading config
```

Example `config.yaml`:
```yaml
defaults:
  - model: mdn
  - train: default
  - data: default

seed: 1234
verbose: 100
mlflow:
  enabled: false
```

### Distributed Training

NNSVS supports distributed data parallel (DDP) training:

```bash
# Multi-GPU training on single node
torchrun --nproc_per_node=4 \
    $(which nnsvs-train-acoustic) \
    train.use_ddp=true \
    [other args...]
```

The `setup()` function automatically detects distributed training via `dist.is_initialized()` and wraps models in `DistributedDataParallel` ([nnsvs/train_util.py:712-715]()).

**Sources:** [nnsvs/bin/train.py:263-342](), [nnsvs/bin/train_acoustic.py:301-399](), [nnsvs/train_util.py:712-715]()

---

## Checkpoint Management

### Saving Checkpoints

The `save_checkpoint()` function ([nnsvs/train_util.py:559-605]()) saves:
- Model state dict
- Optimizer state dict  
- LR scheduler state dict

**Two types of checkpoints:**

| Type | Filename | When Saved |
|------|----------|------------|
| Best | `best_loss.pth` | When validation loss improves |
| Interval | `epoch{:04d}.pth` | Every N epochs (configurable) |
| Latest | `latest.pth` | Copy of most recent interval checkpoint |

### Resuming Training

```yaml
train:
  resume:
    checkpoint: exp/model/epoch0100.pth
    load_optimizer: true  # Also load optimizer state
```

The resume logic ([nnsvs/train_util.py:629-654]()):
1. Loads checkpoint state dict
2. Validates tensor shapes match current model
3. Skips mismatched parameters with warning
4. Optionally loads optimizer and scheduler states

**Sources:** [nnsvs/train_util.py:559-605](), [nnsvs/train_util.py:629-654]()

---

## Monitoring Training Progress

### TensorBoard Logging

When MLflow is disabled, metrics are logged to TensorBoard:

```python
writer.add_scalar(f"Loss/{phase}", ave_loss, epoch)
writer.add_scalar(f"{metric}_Epoch/{phase}", ave_metric, epoch)
```

Logged metrics:
- `Loss/train_no_dev`, `Loss/dev` - Training and validation loss
- `ObjEval_RMSE/train_no_dev`, `ObjEval_RMSE/dev` - Root mean squared error
- Per-step metrics for training phase only

### MLflow Tracking

When `mlflow.enabled=true`:

```python
mlflow.log_metric(f"{phase}_loss", ave_loss, step=epoch)
mlflow.log_metric(f"{phase}_{metric}", ave_metric, step=epoch)
mlflow.log_artifacts(out_dir)
```

All Hydra config parameters are also logged via `log_params_from_omegaconf_dict()` ([nnsvs/train_util.py:72-86]()).

**Sources:** [nnsvs/bin/train.py:219-236](), [nnsvs/train_util.py:72-86]()

---

## Training Flow Summary

```mermaid
graph LR
    ConfigFiles["Hydra Config Files<br/>model/train/data"]
    
    Setup["setup()<br/>Initialize components"]
    
    subgraph "Training Loop"
        TrainPhase["train_no_dev phase<br/>model.train()"]
        DevPhase["dev phase<br/>model.eval()"]
        UpdateLR["lr_scheduler.step()"]
    end
    
    subgraph "Each Batch"
        LoadBatch["DataLoader yields batch"]
        TrainStep["train_step()"]
        LogStep["Log to TensorBoard/MLflow"]
    end
    
    Checkpoints["Save Checkpoints<br/>best_loss.pth<br/>epoch*.pth"]
    
    ConfigFiles --> Setup
    Setup --> TrainPhase
    TrainPhase --> LoadBatch
    LoadBatch --> TrainStep
    TrainStep --> LogStep
    LogStep --> LoadBatch
    LoadBatch --> DevPhase
    DevPhase --> LoadBatch
    LoadBatch --> UpdateLR
    UpdateLR --> Checkpoints
    Checkpoints --> TrainPhase
```

**Sources:** [nnsvs/bin/train.py:1-343](), [nnsvs/bin/train_acoustic.py:1-399]()

---

# Page: GAN-based Post-filter Training

# GAN-based Post-filter Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nnsvs/bin/conf/train/data/defaults.yaml](nnsvs/bin/conf/train/data/defaults.yaml)
- [nnsvs/bin/conf/train/train/defaults.yaml](nnsvs/bin/conf/train/train/defaults.yaml)
- [nnsvs/bin/conf/train_acoustic/data/defaults.yaml](nnsvs/bin/conf/train_acoustic/data/defaults.yaml)
- [nnsvs/bin/conf/train_postfilter/data/defaults.yaml](nnsvs/bin/conf/train_postfilter/data/defaults.yaml)
- [nnsvs/bin/conf/train_postfilter/model/defaults.yaml](nnsvs/bin/conf/train_postfilter/model/defaults.yaml)
- [nnsvs/bin/conf/train_postfilter/train/defaults.yaml](nnsvs/bin/conf/train_postfilter/train/defaults.yaml)
- [nnsvs/bin/train_postfilter.py](nnsvs/bin/train_postfilter.py)
- [nnsvs/discriminators.py](nnsvs/discriminators.py)
- [nnsvs/postfilters.py](nnsvs/postfilters.py)
- [tests/test_postfilters.py](tests/test_postfilters.py)

</details>



## Purpose and Scope

This page documents the GAN-based post-filter training system in NNSVS, which refines acoustic features predicted by acoustic models to improve synthesis quality. The training uses adversarial learning with a generator (post-filter) and discriminator to enhance naturalness and reduce over-smoothing artifacts.

For information about standard acoustic model training, see [Standard Model Training](#4.4). For post-filter model architectures themselves, see [Post-filters](#2.5). For vocoder training, see [Vocoders](#2.6).

---

## Overview

GAN-based post-filters address the over-smoothing problem common in regression-based acoustic models. The system trains two networks simultaneously:

- **Generator (netG)**: The post-filter that refines predicted acoustic features
- **Discriminator (netD)**: Distinguishes between real (ground truth) and refined (post-filtered) features

The training procedure minimizes a combination of reconstruction loss (MSE), adversarial loss, and optional feature matching loss to produce more natural-sounding acoustic features.

```mermaid
graph TB
    subgraph "Input"
        PredFeats["Predicted Acoustic Features<br/>(from acoustic model)"]
        GTFeats["Ground Truth Features<br/>(from training data)"]
    end
    
    subgraph "Generator (netG)"
        PostFilter["Post-filter Model<br/>Conv2dPostFilter or<br/>MultistreamPostFilter"]
        NoiseInjection["Noise Injection<br/>frame_wise or bin_wise"]
    end
    
    subgraph "Discriminator (netD)"
        Disc["Conv2dD<br/>Multi-scale discriminator"]
    end
    
    subgraph "Loss Computation"
        MSELoss["MSE Loss<br/>Reconstruction"]
        AdvLoss["Adversarial Loss<br/>Generator vs Discriminator"]
        FMLoss["Feature Matching Loss<br/>Intermediate feature alignment"]
    end
    
    PredFeats --> PostFilter
    NoiseInjection --> PostFilter
    PostFilter --> RefinedFeats["Refined Features"]
    
    RefinedFeats --> Disc
    GTFeats --> Disc
    
    RefinedFeats --> MSELoss
    GTFeats --> MSELoss
    
    Disc --> AdvLoss
    Disc --> FMLoss
    
    MSELoss --> TotalLoss["Total Generator Loss<br/>mse_weight * MSE +<br/>adv_weight * Adv +<br/>fm_weight * FM"]
    AdvLoss --> TotalLoss
    FMLoss --> TotalLoss
    
    style PostFilter fill:#f9f9f9
    style Disc fill:#f9f9f9
    style TotalLoss fill:#f9f9f9
```

**Sources:** [nnsvs/bin/train_postfilter.py:28-249](), [nnsvs/postfilters.py:75-198](), [nnsvs/discriminators.py:14-134]()

---

## Model Architecture

### Generator: Post-filter Models

The generator refines acoustic features using convolutional architectures with noise injection. NNSVS provides two main post-filter types:

| Model Class | Purpose | Input Shape | Key Features |
|-------------|---------|-------------|--------------|
| `Conv2dPostFilter` | Single-stream post-filtering | (B, T, C) | 2D convolutions, noise injection, residual connection |
| `MultistreamPostFilter` | Multi-stream post-filtering | (B, T, C) | Separate filters for MGC/BAP/LF0 streams |
| `MelF0MultistreamPostFilter` | Mel-spectrogram post-filtering | (B, T, C) | Separate filters for mel and F0 |

#### Conv2dPostFilter Architecture

```mermaid
graph LR
    Input["Input Features<br/>(B, T, C)"] --> Reshape1["Unsqueeze<br/>(B, 1, T, C)"]
    Noise["Random Noise<br/>z ~ N(0, σ²)"] --> NoiseProc["Noise Processing<br/>MovingAverage1d (inference)<br/>FC layer (frame_wise)"]
    
    Reshape1 --> Conv1["Conv2d Layer 1<br/>2 → C channels"]
    NoiseProc --> Conv1
    
    Conv1 --> Conv2["Conv2d Layer 2<br/>C+1 → 2C channels"]
    Reshape1 --> Conv2
    
    Conv2 --> Conv3["Conv2d Layer 3<br/>2C+1 → C channels"]
    Reshape1 --> Conv3
    
    Conv3 --> Conv4["Conv2d Layer 4<br/>C+1 → 1 channel"]
    Reshape1 --> Conv4
    
    Conv4 --> Residual["Residual Connection<br/>out = input + residual"]
    Reshape1 --> Residual
    
    Residual --> Output["Output Features<br/>(B, T, C)"]
    
    style Conv1 fill:#f9f9f9
    style Conv2 fill:#f9f9f9
    style Conv3 fill:#f9f9f9
    style Conv4 fill:#f9f9f9
```

The architecture uses skip connections at each layer by concatenating the original input with intermediate features. This design is based on the GAN-based post-filter proposed in Kaneko et al. (2017).

**Sources:** [nnsvs/postfilters.py:75-198]()

#### Noise Injection Mechanism

Post-filters inject random noise during both training and inference to enhance variability:

- **`bin_wise`**: Independent noise per time-frequency bin (shape: B × T × C)
- **`frame_wise`**: Single noise value per frame, expanded via linear layer (shape: B × T × 1)

At inference time, the noise is optionally smoothed with a moving average filter controlled by `smoothing_width`:

**Sources:** [nnsvs/postfilters.py:160-182]()

#### MultistreamPostFilter

For multi-stream acoustic features (MGC, log-F0, V/UV, BAP), `MultistreamPostFilter` applies independent post-filters to selected streams:

```mermaid
graph TB
    Input["Multi-stream Input<br/>(B, T, total_dim)"] --> Split["split_streams()<br/>Split by stream_sizes"]
    
    Split --> MGC["MGC Stream"]
    Split --> LF0["LF0 Stream"]
    Split --> VUV["VUV Stream"]
    Split --> BAP["BAP Stream"]
    
    MGC --> MGCOffset["Skip mgc_offset dims<br/>(typically 2)"]
    MGCOffset --> MGCFilter["mgc_postfilter<br/>Conv2dPostFilter"]
    MGCFilter --> MGCConcat["Concatenate with<br/>skipped dims"]
    
    BAP --> BAPOffset["Skip bap_offset dims<br/>(typically 0)"]
    BAPOffset --> BAPFilter["bap_postfilter<br/>Conv2dPostFilter"]
    BAPFilter --> BAPConcat["Concatenate with<br/>skipped dims"]
    
    LF0 --> LF0Filter["lf0_postfilter<br/>(optional)"]
    
    VUV --> VUVPass["Pass through<br/>(no filtering)"]
    
    MGCConcat --> Concat["Concatenate streams"]
    BAPConcat --> Concat
    LF0Filter --> Concat
    VUVPass --> Concat
    
    Concat --> Output["Multi-stream Output<br/>(B, T, total_dim)"]
    
    style MGCFilter fill:#f9f9f9
    style BAPFilter fill:#f9f9f9
    style LF0Filter fill:#f9f9f9
```

The `mgc_offset` and `bap_offset` parameters preserve initial dimensions (e.g., 0-th and 1-st MGC coefficients) which are critical for spectral envelope representation.

**Sources:** [nnsvs/postfilters.py:200-307]()

### Discriminator: Conv2dD

The discriminator uses a multi-scale convolutional architecture to distinguish real from fake features:

```mermaid
graph TB
    Input["Input Features<br/>(B, T, C)"] --> Reshape["Reshape<br/>(B, 1, T, C)"]
    
    Reshape --> Conv1["Conv2d Block 1<br/>1 → C channels<br/>stride=(1,1)"]
    Conv1 --> LReLU1["LeakyReLU(0.2)"]
    
    LReLU1 --> Conv2["Conv2d Block 2<br/>C → 2C channels<br/>stride=(2,1)"]
    Conv2 --> LReLU2["LeakyReLU(0.2)"]
    
    LReLU2 --> Conv3["Conv2d Block 3<br/>2C → 4C channels<br/>stride=(2,1)"]
    Conv3 --> LReLU3["LeakyReLU(0.2)"]
    
    LReLU3 --> Conv4["Conv2d Block 4<br/>4C → 2C channels<br/>stride=(2,1)"]
    Conv4 --> LReLU4["LeakyReLU(0.2)"]
    
    LReLU4 --> LastConv["Final Conv2d<br/>2C → 1 channel<br/>stride=(1,1)"]
    
    LastConv --> Output["Discriminator Output<br/>(B, T/8, C')"]
    
    LReLU1 -.->|"Feature Map 1"| FMList["Feature Maps<br/>for Feature Matching"]
    LReLU2 -.->|"Feature Map 2"| FMList
    LReLU3 -.->|"Feature Map 3"| FMList
    LReLU4 -.->|"Feature Map 4"| FMList
    Output -.->|"Final Output"| FMList
    
    style Conv1 fill:#f9f9f9
    style Conv2 fill:#f9f9f9
    style Conv3 fill:#f9f9f9
    style Conv4 fill:#f9f9f9
    style LastConv fill:#f9f9f9
```

The discriminator returns a list of intermediate feature maps used for feature matching loss. Time dimension downsampling (stride=(2,1)) reduces computational cost while preserving spectral resolution.

**Sources:** [nnsvs/discriminators.py:14-134]()

---

## Training Infrastructure

### Entry Point: train_postfilter.py

The `train_postfilter.py` script provides the main entry point for GAN-based post-filter training:

```mermaid
graph TB
    Entry["my_app()<br/>Hydra entry point"] --> ConfigSetup["Configuration Setup<br/>- Auto-set netD.in_dim<br/>- Set stream_sizes<br/>- Select collate_fn"]
    
    ConfigSetup --> DDPInit["Optional DDP Initialization<br/>dist.init_process_group('nccl')"]
    
    DDPInit --> Setup["setup_gan()<br/>Initialize models, optimizers,<br/>data loaders, scalers"]
    
    Setup --> VocoderLoad["Optional Vocoder Loading<br/>load_vocoder()<br/>for evaluation"]
    
    VocoderLoad --> MLflowCheck{"MLflow<br/>Enabled?"}
    
    MLflowCheck -->|Yes| MLflowRun["mlflow.start_run()<br/>log_params_from_omegaconf_dict()"]
    MLflowCheck -->|No| DirectTrain["Direct Training"]
    
    MLflowRun --> TrainLoop["train_loop()"]
    DirectTrain --> TrainLoop
    
    TrainLoop --> SaveConfigs["save_configs()<br/>Save YAML configurations"]
    
    style Setup fill:#f9f9f9
    style TrainLoop fill:#f9f9f9
```

**Sources:** [nnsvs/bin/train_postfilter.py:433-538]()

### Training Step

The `train_step` function implements the core GAN training logic with alternating generator and discriminator updates:

```mermaid
graph TB
    Start["train_step()"] --> Forward["Forward Pass<br/>pred_out_feats = netG(in_feats)"]
    
    Forward --> StreamSelect["Stream Selection<br/>select_streams() based on adv_streams"]
    
    StreamSelect --> MaskMGC["Optional MGC Masking<br/>mask_nth_mgc_for_adv_loss"]
    
    MaskMGC --> DiscReal["Discriminator on Real<br/>D_real = netD(real_features)"]
    
    DiscReal --> DiscFakeDet["Discriminator on Fake (detached)<br/>D_fake_det = netD(fake_features.detach())"]
    
    DiscFakeDet --> LossD["Discriminator Loss<br/>loss_d = loss_real + loss_fake<br/>(LSGAN/vanilla-GAN/hinge)"]
    
    LossD --> UpdateD{"Training<br/>Mode?"}
    UpdateD -->|Yes| OptimD["Update Discriminator<br/>- optD.zero_grad()<br/>- loss_d.backward()<br/>- clip_grad_norm_()<br/>- optD.step()"]
    
    OptimD --> MSELoss["MSE Loss<br/>loss_feats = MSE(pred, target)"]
    UpdateD -->|No| MSELoss
    
    MSELoss --> DiscFake["Discriminator on Fake<br/>D_fake = netD(fake_features)"]
    
    DiscFake --> AdvLoss["Adversarial Loss<br/>loss_adv (from D_fake)"]
    
    AdvLoss --> FMLoss["Feature Matching Loss<br/>L1 loss on intermediate features"]
    
    FMLoss --> TotalLoss["Total Generator Loss<br/>mse_weight * loss_feats +<br/>adv_weight * loss_adv +<br/>fm_weight * loss_fm"]
    
    TotalLoss --> UpdateG{"Training<br/>Mode?"}
    UpdateG -->|Yes| OptimG["Update Generator<br/>- optG.zero_grad()<br/>- loss.backward()<br/>- clip_grad_norm_()<br/>- optG.step()"]
    
    OptimG --> Metrics["Compute Metrics<br/>compute_distortions()"]
    UpdateG -->|No| Metrics
    
    Metrics --> Return["Return loss, log_metrics"]
    
    style Forward fill:#f9f9f9
    style LossD fill:#f9f9f9
    style TotalLoss fill:#f9f9f9
```

**Sources:** [nnsvs/bin/train_postfilter.py:28-249]()

### Loss Functions

The training uses three loss components:

| Loss Type | Purpose | Weight Parameter | Formula |
|-----------|---------|------------------|---------|
| **MSE Loss** | Reconstruction accuracy | `mse_weight` | `MSE(pred_features, gt_features)` |
| **Adversarial Loss** | Fool discriminator | `adv_weight` | LSGAN: `(1 - D(fake))²`<br/>Vanilla: `-log(D(fake))`<br/>Hinge: `-D(fake)` |
| **Feature Matching Loss** | Match intermediate representations | `fm_weight` | `L1(D_fake_features, D_real_features)` |

#### GAN Types Supported

The system supports three GAN training objectives (controlled by `gan_type`):

**LSGAN (Least Squares GAN)**:
- Discriminator: `loss_real = (D_real - 1)²`, `loss_fake = D_fake²`
- Generator: `loss_adv = (1 - D_fake)²`

**Vanilla GAN**:
- Discriminator: `loss_real = -log(D_real)`, `loss_fake = -log(1 - D_fake)`
- Generator: `loss_adv = -log(D_fake)`

**Hinge Loss**:
- Discriminator: `loss_real = ReLU(1 - D_real)`, `loss_fake = ReLU(1 + D_fake)`
- Generator: `loss_adv = -D_fake`

**Sources:** [nnsvs/bin/train_postfilter.py:102-208]()

#### Feature Matching Loss

Feature matching aligns intermediate discriminator representations between real and fake features:

```
loss_fm = Σ L1(D_fake_layer_i, D_real_layer_i.detach())
```

This encourages the generator to match perceptual characteristics beyond the final discriminator output.

**Sources:** [nnsvs/bin/train_postfilter.py:201-207]()

### Automatic Mixed Precision

Training supports automatic mixed precision (AMP) via `torch.cuda.amp.GradScaler`:

```mermaid
graph LR
    Forward["Forward Pass<br/>with autocast()"] --> Loss["Loss Computation<br/>with autocast()"]
    
    Loss --> Scale["grad_scaler.scale(loss)"]
    Scale --> Backward["Backward Pass"]
    Backward --> Unscale["grad_scaler.unscale_(opt)"]
    Unscale --> ClipGrad["clip_grad_norm_()"]
    ClipGrad --> Step["grad_scaler.step(opt)"]
    Step --> Update["grad_scaler.update()"]
    
    style Forward fill:#f9f9f9
    style Loss fill:#f9f9f9
```

**Sources:** [nnsvs/bin/train_postfilter.py:66-230]()

---

## Configuration System

Post-filter training uses Hydra for hierarchical configuration management. The configuration is split across multiple files:

### Configuration Structure

```mermaid
graph TB
    Config["conf/train_postfilter/config.yaml<br/>(main config)"] --> ModelConfig["model/defaults.yaml"]
    Config --> TrainConfig["train/defaults.yaml"]
    Config --> DataConfig["data/defaults.yaml"]
    Config --> MLflowConfig["mlflow/defaults.yaml"]
    
    ModelConfig --> NetG["netG (Generator)<br/>_target_: nnsvs.postfilters.*"]
    ModelConfig --> NetD["netD (Discriminator)<br/>_target_: nnsvs.discriminators.Conv2dD"]
    ModelConfig --> Streams["stream_sizes<br/>has_dynamic_features<br/>stream_weights"]
    
    TrainConfig --> OptimG["optim.netG<br/>optimizer, lr_scheduler, clip_norm"]
    TrainConfig --> OptimD["optim.netD<br/>optimizer, lr_scheduler, clip_norm"]
    TrainConfig --> Losses["Loss weights<br/>mse_weight, adv_weight, fm_weight"]
    TrainConfig --> GANConfig["GAN configuration<br/>gan_type, adv_streams, vuv_mask"]
    
    DataConfig --> Paths["Data paths<br/>train_no_dev, dev"]
    DataConfig --> Loader["Data loader<br/>batch_size, num_workers"]
    DataConfig --> Sampling["Sampling<br/>max_time_frames"]
    
    style ModelConfig fill:#f9f9f9
    style TrainConfig fill:#f9f9f9
    style DataConfig fill:#f9f9f9
```

**Sources:** [nnsvs/bin/conf/train_postfilter/model/defaults.yaml](), [nnsvs/bin/conf/train_postfilter/train/defaults.yaml](), [nnsvs/bin/conf/train_postfilter/data/defaults.yaml]()

### Key Configuration Parameters

#### Model Configuration

```yaml
# Stream configuration (mgc, lf0, vuv, bap, vib, vib_flags)
stream_sizes: [60, 1, 1, 5, 2, 1]
has_dynamic_features: [false, false, false, false, false, false]

# Generator (Post-filter)
netG:
  _target_: nnsvs.postfilters.MultistreamPostFilter
  mgc_postfilter:
    _target_: nnsvs.postfilters.Conv2dPostFilter
    in_dim: 58  # 60 - mgc_offset (2)
    channels: 2
    kernel_size: [1, 1]
    noise_type: "frame_wise"
    noise_scale: 1.0
    smoothing_width: 100
  mgc_offset: 2
  bap_postfilter:
    _target_: nnsvs.postfilters.Conv2dPostFilter
    in_dim: 5
    channels: 2
    kernel_size: [1, 1]
    noise_type: "bin_wise"
    noise_scale: 1.0
    smoothing_width: 5

# Discriminator
netD:
  _target_: nnsvs.discriminators.Conv2dD
  in_dim: null  # Auto-computed
  channels: 2
```

**Sources:** [nnsvs/bin/conf/train_postfilter/model/defaults.yaml:1-40]()

#### Training Configuration

```yaml
# Training parameters
nepochs: 100
checkpoint_epoch_interval: 20

# GAN configuration
gan_type: lsgan  # lsgan, vanilla-gan, or hinge
mse_weight: 0.0
adv_weight: 1.0
fm_weight: 10.0

# Stream selection for adversarial loss
# [mgc, lf0, vuv, bap, vib, vib_flags]
adv_streams: [true, false, false, true, false, false]

# MGC masking for adversarial loss
mask_nth_mgc_for_adv_loss: 0
vuv_mask: false  # Mask unvoiced frames

# Optimizers (separate for G and D)
optim:
  netG:
    optimizer:
      name: Adam
      params:
        lr: 0.0001
        betas: [0.5, 0.9]
    lr_scheduler:
      name: StepLR
      params:
        step_size: 20
        gamma: 0.5
    clip_norm: 1.0
  netD:
    optimizer:
      name: Adam
      params:
        lr: 0.0001
        betas: [0.5, 0.9]
    lr_scheduler:
      name: StepLR
      params:
        step_size: 20
        gamma: 0.5
    clip_norm: 1.0
```

**Sources:** [nnsvs/bin/conf/train_postfilter/train/defaults.yaml:1-80]()

### Stream Selection for Adversarial Training

The `adv_streams` parameter controls which feature streams participate in adversarial training:

| Stream | Index | Typical Setting | Rationale |
|--------|-------|-----------------|-----------|
| MGC | 0 | `true` | Spectral envelope benefits from adversarial training |
| log-F0 | 1 | `false` | F0 is deterministic, doesn't benefit from GAN |
| V/UV | 2 | `false` | Binary decision, not suitable for GAN |
| BAP | 3 | `true` | Aperiodicity benefits from adversarial training |
| Vibrato | 4-5 | `false` | Optional features, typically excluded |

The discriminator's input dimension is automatically computed based on these selections:

**Sources:** [nnsvs/bin/train_postfilter.py:436-441]()

---

## Training Loop and Workflow

### Main Training Loop

The `train_loop` function orchestrates the complete training process:

```mermaid
graph TB
    Start["train_loop()"] --> Epoch["For each epoch"]
    
    Epoch --> Phase["For each phase<br/>(train_no_dev, dev)"]
    
    Phase --> DDPEpoch["DDP: Set sampler epoch<br/>(if distributed)"]
    
    DDPEpoch --> Batch["For each batch"]
    
    Batch --> Sort["Sort by length<br/>(for PackedSequence)"]
    
    Sort --> Eval{"Eval phase &<br/>not evaluated?"}
    Eval -->|Yes| EvalModel["eval_model()<br/>Generate samples, compute MCD"]
    Eval -->|No| TrainStep["train_step()<br/>GAN training"]
    EvalModel --> TrainStep
    
    TrainStep --> LogStep{"Training<br/>phase?"}
    LogStep -->|Yes| TensorBoard["Log to TensorBoard<br/>(step-level metrics)"]
    LogStep -->|No| Accumulate["Accumulate metrics"]
    TensorBoard --> Accumulate
    
    Accumulate --> NextBatch{"More<br/>batches?"}
    NextBatch -->|Yes| Batch
    NextBatch -->|No| EpochLog["Log epoch metrics<br/>TensorBoard & MLflow"]
    
    EpochLog --> BestCheck{"Dev phase &<br/>best loss?"}
    BestCheck -->|Yes| SaveBest["save_checkpoint()<br/>Both netG and netD<br/>is_best=True"]
    BestCheck -->|No| SchedulerStep["Scheduler step<br/>schedulerG.step()<br/>schedulerD.step()"]
    SaveBest --> SchedulerStep
    
    SchedulerStep --> IntervalCheck{"Checkpoint<br/>interval?"}
    IntervalCheck -->|Yes| SaveInterval["save_checkpoint()<br/>Both netG and netD<br/>is_best=False"]
    IntervalCheck -->|No| NextEpoch{"More<br/>epochs?"}
    SaveInterval --> NextEpoch
    
    NextEpoch -->|Yes| Epoch
    NextEpoch -->|No| FinalSave["Save final checkpoints<br/>Log best dev loss"]
    
    FinalSave --> End["Return last_dev_loss"]
    
    style TrainStep fill:#f9f9f9
    style SaveBest fill:#f9f9f9
    style EvalModel fill:#f9f9f9
```

**Sources:** [nnsvs/bin/train_postfilter.py:252-430]()

### Checkpoint Management

The training saves two types of checkpoints:

1. **Best checkpoint** (`checkpoint_best.pth`, `checkpoint_best_D.pth`): Saved when dev loss improves
2. **Interval checkpoint** (`checkpoint_epoch{N}.pth`, `checkpoint_epoch{N}_D.pth`): Saved at regular intervals

Both generator and discriminator are saved separately with postfix `_D` for discriminator files.

**Sources:** [nnsvs/bin/train_postfilter.py:376-424]()

---

## Data Pipeline

### Data Configuration

The data pipeline for post-filter training differs from standard acoustic model training:

```yaml
# Data configuration
train_no_dev:
  in_dir: path/to/predicted/features  # From acoustic model
  out_dir: path/to/ground/truth/features

dev:
  in_dir: path/to/predicted/features
  out_dir: path/to/ground/truth/features

# Data loading
batch_size: 2  # Smaller due to memory constraints
num_workers: 2
allow_cache: true

# Random segment sampling
max_time_frames: -1  # Set to 256-512 to avoid OOM

# Feature parameters
sample_rate: 48000
use_world_codec: true
```

The `in_dir` contains features predicted by the acoustic model, while `out_dir` contains ground truth features extracted from training audio.

**Sources:** [nnsvs/bin/conf/train_postfilter/data/defaults.yaml:1-37]()

### Random Segment Sampling

When `max_time_frames > 0`, the data loader randomly samples segments from each utterance:

```mermaid
graph LR
    Utterance["Full Utterance<br/>(T_total frames)"] --> Sample["Random Sampling<br/>collate_fn_random_segments()"]
    
    Sample --> Segment["Sampled Segment<br/>(max_time_frames)"]
    
    Segment --> Batch["Mini-batch<br/>(B × max_time_frames × C)"]
    
    style Sample fill:#f9f9f9
```

This reduces memory usage and allows larger batch sizes during training.

**Sources:** [nnsvs/bin/train_postfilter.py:445-450]()

---

## Evaluation and Monitoring

### Evaluation During Training

The `eval_model` function generates sample outputs during validation:

```mermaid
graph TB
    Start["eval_model()"] --> Inference["netG.inference()<br/>Generate post-filtered features"]
    
    Inference --> Denorm["Denormalize<br/>out_scaler.inverse_transform()"]
    
    Denorm --> VocoderCheck{"Vocoder<br/>available?"}
    
    VocoderCheck -->|Yes| VocSynth["Synthesize waveforms<br/>vocoder.inference()"]
    VocoderCheck -->|No| WorldCheck{"use_world_codec?"}
    
    VocSynth --> LogAudio["Log audio to TensorBoard<br/>writer.add_audio()"]
    
    WorldCheck -->|Yes| WorldSynth["WORLD synthesis<br/>pyworld.synthesize()"]
    WorldCheck -->|No| Skip["Skip audio synthesis"]
    
    WorldSynth --> LogAudio
    
    LogAudio --> Distortions["Compute distortions<br/>compute_distortions()<br/>(MCD, F0 RMSE, etc.)"]
    
    Distortions --> LogMetrics["Log to TensorBoard"]
    
    style Inference fill:#f9f9f9
    style Distortions fill:#f9f9f9
```

**Sources:** [nnsvs/bin/train_postfilter.py:306-323]()

### Metrics Logged

| Metric | Description | Source |
|--------|-------------|--------|
| `Loss` | Total generator loss | `train_step()` |
| `Loss_Feats` | MSE reconstruction loss | `train_step()` |
| `Loss_Adv_Total` | Total adversarial loss | `train_step()` |
| `Loss_Feature_Matching` | Feature matching loss | `train_step()` |
| `Loss_Real_Total` | Discriminator loss on real | `train_step()` |
| `Loss_Fake_Total` | Discriminator loss on fake | `train_step()` |
| `Loss_D` | Total discriminator loss | `train_step()` |
| `GradNorm_G` | Generator gradient norm | `train_step()` |
| `GradNorm_D` | Discriminator gradient norm | `train_step()` |
| `MCD` | Mel-cepstral distortion | `compute_distortions()` |
| `F0_RMSE` | F0 root mean square error | `compute_distortions()` |

**Sources:** [nnsvs/bin/train_postfilter.py:232-248]()

---

## Common Configurations

### Typical Post-filter Training Configuration

For standard WORLD-based acoustic features:

```yaml
model:
  stream_sizes: [60, 1, 1, 5]  # mgc, lf0, vuv, bap
  netG:
    _target_: nnsvs.postfilters.MultistreamPostFilter
    mgc_postfilter:
      in_dim: 58
      channels: 16
      kernel_size: [5, 5]
      noise_type: "frame_wise"
      smoothing_width: 100
    mgc_offset: 2
    bap_postfilter:
      in_dim: 5
      channels: 8
      kernel_size: [5, 5]
      noise_type: "bin_wise"
      smoothing_width: 5

train:
  nepochs: 100
  gan_type: lsgan
  mse_weight: 0.0
  adv_weight: 1.0
  fm_weight: 10.0
  adv_streams: [true, false, false, true]
```

### Mel-spectrogram Post-filtering

For mel-spectrogram features:

```yaml
model:
  stream_sizes: [80, 1, 1]  # mel, lf0, vuv
  netG:
    _target_: nnsvs.postfilters.MelF0MultistreamPostFilter
    mel_postfilter:
      in_dim: 80
      channels: 32
      kernel_size: [5, 5]
    lf0_postfilter: null
```

**Sources:** [nnsvs/bin/conf/train_postfilter/model/defaults.yaml]()

---

## Best Practices

### Recommended Settings

| Parameter | Recommended Value | Notes |
|-----------|-------------------|-------|
| `mse_weight` | 0.0 | Pure adversarial training often works best |
| `adv_weight` | 1.0 | Standard adversarial weight |
| `fm_weight` | 10.0 | Higher weight stabilizes training |
| `gan_type` | `lsgan` | Most stable, good default |
| `mask_nth_mgc_for_adv_loss` | 0 | Avoid masking unless quality issues |
| `smoothing_width` (MGC) | 100 | Higher smoothing for spectral features |
| `smoothing_width` (BAP) | 5 | Lower smoothing for aperiodicity |
| `noise_type` (MGC) | `frame_wise` | More stable for spectral features |
| `noise_type` (BAP) | `bin_wise` | More flexible for aperiodicity |

### Training Tips

1. **Start with MSE pre-training**: Train with `mse_weight=1.0, adv_weight=0.0` for a few epochs, then switch to adversarial training
2. **Monitor discriminator**: If `Loss_D` becomes very small, discriminator is too strong (reduce `adv_weight` or `lr` for netD)
3. **Feature matching is crucial**: `fm_weight=10.0` helps prevent mode collapse
4. **Stream selection**: Only use adversarial training on streams that benefit (typically MGC and BAP, not F0 or V/UV)
5. **Memory management**: Use `max_time_frames` (256-512) for large-scale training
6. **Evaluation**: Always load a vocoder checkpoint for audio evaluation during training

**Sources:** [nnsvs/bin/conf/train_postfilter/train/defaults.yaml]()

---

## Integration with Pipeline

Post-filter training fits into the overall NNSVS pipeline:

```mermaid
graph LR
    Stage4["Stage 4<br/>Train Acoustic Model"] --> Generate["Generate predictions<br/>on training data"]
    
    Generate --> Stage7["Stage 7<br/>Prepare post-filter data<br/>(predicted vs ground truth)"]
    
    Stage7 --> Stage8["Stage 8<br/>Train Post-filter<br/>train_postfilter.py"]
    
    Stage8 --> Checkpoint["checkpoint_best.pth"]
    
    Checkpoint --> Stage99["Stage 99<br/>Pack Model<br/>pack_model.sh"]
    
    Stage99 --> Deployment["Deployment<br/>SPSVS/NEUTRINO"]
    
    style Stage8 fill:#f9f9f9
```

The post-filter is optional but significantly improves synthesis quality by reducing over-smoothing artifacts.

**Sources:** See [Recipe System](#6) for complete pipeline details.

---

# Page: Monitoring and Logging

# Monitoring and Logging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nnsvs/base.py](nnsvs/base.py)
- [nnsvs/bin/generate.py](nnsvs/bin/generate.py)
- [nnsvs/bin/synthesis.py](nnsvs/bin/synthesis.py)
- [nnsvs/bin/train.py](nnsvs/bin/train.py)
- [nnsvs/gen.py](nnsvs/gen.py)
- [nnsvs/mdn.py](nnsvs/mdn.py)
- [nnsvs/model.py](nnsvs/model.py)
- [nnsvs/multistream.py](nnsvs/multistream.py)
- [nnsvs/train_util.py](nnsvs/train_util.py)
- [tests/test_mdn.py](tests/test_mdn.py)

</details>



This page documents the monitoring and logging infrastructure used during model training in NNSVS. It covers TensorBoard and MLflow integration for experiment tracking, checkpoint management strategies, evaluation metrics computation, and the overall monitoring workflow.

For information about the training loop itself and loss functions, see [Training Infrastructure](#4.1) and [Loss Functions](#4.2). For configuration options, see [Configuration with Hydra](#4.3).

---

## Overview of Monitoring Infrastructure

NNSVS provides two primary monitoring backends: **TensorBoard** (default) and **MLflow** (optional). Both systems track training progress, log metrics, and enable experiment comparison. The monitoring system integrates with the training loop to record step-wise and epoch-wise statistics.

**Key Components:**

| Component | File Location | Purpose |
|-----------|---------------|---------|
| TensorBoard Writer | [nnsvs/train_util.py:754]() | Writes scalar metrics and audio samples |
| MLflow Logger | [nnsvs/train_util.py:72-87]() | Logs parameters, metrics, and artifacts |
| Checkpoint Manager | [nnsvs/train_util.py:559-605]() | Saves model states at intervals |
| Metrics Computation | [nnsvs/bin/train.py:29-43]() | Computes distortion metrics (RMSE) |
| Loss Computation | [nnsvs/bin/train.py:46-136]() | Handles different loss types |

Sources: [nnsvs/train_util.py](), [nnsvs/bin/train.py]()

---

## Monitoring System Architecture

```mermaid
graph TB
    subgraph "Configuration"
        HydraConfig["Hydra Config<br/>config.train, config.mlflow"]
        LogDir["config.train.log_dir"]
        MLflowEnabled["config.mlflow.enabled"]
    end
    
    subgraph "Monitoring Backends"
        TensorBoard["TensorBoard<br/>SummaryWriter"]
        MLflow["MLflow<br/>mlflow.log_metric()"]
    end
    
    subgraph "Training Loop"
        TrainStep["train_step()<br/>Forward + Backward"]
        ComputeMetrics["compute_distortions()<br/>RMSE calculation"]
        RunningStats["Running Loss<br/>Running Metrics"]
    end
    
    subgraph "Logging Points"
        StepLog["Step-wise Logging<br/>Every iteration"]
        EpochLog["Epoch-wise Logging<br/>End of epoch"]
        CheckpointSave["save_checkpoint()<br/>Best + Interval"]
    end
    
    subgraph "Outputs"
        TBEvents["events.out.tfevents.*<br/>in log_dir/"]
        MLflowRuns["mlruns/<br/>experiment_id/run_id/"]
        Checkpoints["*.pth files<br/>best_loss.pth, latest.pth"]
    end
    
    HydraConfig --> LogDir
    HydraConfig --> MLflowEnabled
    
    MLflowEnabled -->|enabled| MLflow
    MLflowEnabled -->|disabled| TensorBoard
    LogDir --> TensorBoard
    
    TrainStep --> ComputeMetrics
    ComputeMetrics --> RunningStats
    RunningStats --> StepLog
    RunningStats --> EpochLog
    EpochLog --> CheckpointSave
    
    StepLog --> TensorBoard
    StepLog --> MLflow
    EpochLog --> TensorBoard
    EpochLog --> MLflow
    
    TensorBoard --> TBEvents
    MLflow --> MLflowRuns
    CheckpointSave --> Checkpoints
```

**Sources:** [nnsvs/train_util.py:656-785](), [nnsvs/bin/train.py:138-260]()

---

## TensorBoard Integration

TensorBoard is the default monitoring backend. It visualizes training progress through scalar plots, histograms, and optional audio samples.

### Initialization

The `SummaryWriter` is created in the `setup()` function:

```python
# In nnsvs/train_util.py:754
writer = SummaryWriter(to_absolute_path(config.train.log_dir))
```

If MLflow is enabled, TensorBoard is disabled:

```python
# nnsvs/train_util.py:745-750
if config.mlflow.enabled:
    writer = None
    logger.info("Using mlflow instead of tensorboard")
else:
    writer = SummaryWriter(to_absolute_path(config.train.log_dir))
```

### Logged Metrics

| Metric Type | Scope | Example Keys | Code Location |
|-------------|-------|--------------|---------------|
| Step-wise Loss | Per-batch | `Loss_Step/train_no_dev` | [nnsvs/bin/train.py:206-209]() |
| Step-wise Metrics | Per-batch | `ObjEval_RMSE_Step/train_no_dev` | [nnsvs/bin/train.py:207-208]() |
| Epoch-wise Loss | Per-epoch | `Loss_Epoch/train_no_dev`, `Loss_Epoch/dev` | [nnsvs/bin/train.py:220-227]() |
| Epoch-wise Metrics | Per-epoch | `ObjEval_RMSE_Epoch/dev` | [nnsvs/bin/train.py:231-236]() |

### Viewing TensorBoard Logs

```bash
tensorboard --logdir=/path/to/log_dir
```

TensorBoard events are written to files matching `events.out.tfevents.*` in the configured log directory.

**Sources:** [nnsvs/train_util.py:745-756](), [nnsvs/bin/train.py:206-236]()

---

## MLflow Integration

MLflow provides comprehensive experiment tracking with parameter logging, metric tracking, and artifact management. It is particularly useful for hyperparameter search with Optuna.

### Configuration

Enable MLflow in your training configuration:

```yaml
mlflow:
  enabled: true
  experiment: "my_experiment_name"
```

### Initialization

MLflow is initialized in `setup()`:

```python
# nnsvs/train_util.py:746-747
mlflow.set_tracking_uri("file://" + get_original_cwd() + "/mlruns")
mlflow.set_experiment(config.mlflow.experiment)
```

### Parameter Logging

All Hydra configuration parameters are logged recursively:

```python
# nnsvs/train_util.py:72-86
def log_params_from_omegaconf_dict(params):
    for param_name, element in params.items():
        _explore_recursive(param_name, element)
```

This logs every configuration value as `parent.child.param_name`.

### Metric Logging

Metrics are logged at two levels:

**Step-wise (during training):**
```python
# Step-wise metrics are not logged to MLflow to avoid overhead
```

**Epoch-wise:**
```python
# nnsvs/bin/train.py:222-229
mlflow.log_metric(f"{phase}_loss", ave_loss, step=epoch)
mlflow.log_metric(f"{phase}_{k}", ave_v, step=epoch)
```

### Artifact Logging

At the end of training, all outputs are logged:

```python
# nnsvs/bin/train.py:258
mlflow.log_artifacts(out_dir)
```

This includes checkpoints, configuration files, and any generated outputs.

### Run Organization

MLflow organizes runs hierarchically:

```
mlruns/
└── <experiment_id>/
    └── <run_id>/
        ├── meta.yaml         # Run metadata
        ├── metrics/          # Metric files
        ├── params/           # Parameter files
        └── artifacts/        # Saved checkpoints, configs
```

**Sources:** [nnsvs/train_util.py:72-87](), [nnsvs/train_util.py:745-750](), [nnsvs/bin/train.py:297-316]()

---

## Checkpoint Management

The checkpoint system saves model states for recovery and deployment. It supports best-model tracking and periodic snapshots.

### Checkpoint Structure

Checkpoints are saved using `torch.save()` with the following structure:

```python
{
    "state_dict": model.state_dict(),           # Model parameters
    "optimizer_state": optimizer.state_dict(),  # Optimizer state
    "lr_scheduler_state": lr_scheduler.state_dict()  # LR scheduler state
}
```

### Save Strategy

| Checkpoint Type | Filename | When Saved | Code Location |
|-----------------|----------|------------|---------------|
| Best (validation loss) | `best_loss.pth` | When dev loss improves | [nnsvs/bin/train.py:242-244]() |
| Latest | `latest.pth` | Every checkpoint interval | [nnsvs/train_util.py:604]() |
| Periodic | `epoch####.pth` | Every N epochs | [nnsvs/bin/train.py:247-250]() |

### Save Function

```python
# nnsvs/train_util.py:559-605
def save_checkpoint(
    logger, out_dir, model, optimizer, lr_scheduler, epoch,
    is_best=False, postfix=""
):
    """Save a checkpoint.
    
    Args:
        is_best: Whether this is the best model so far
        postfix: Optional suffix for filename
    """
```

### Distributed Training

In distributed training, only rank 0 saves checkpoints:

```python
# nnsvs/train_util.py:582-583
if dist.is_initialized() and dist.get_rank() != 0:
    return
```

### Loading Checkpoints

Checkpoints are loaded in the `_resume()` function:

```python
# nnsvs/train_util.py:629-654
def _resume(logger, resume_config, model, optimizer, lr_scheduler):
    checkpoint = torch.load(resume_config.checkpoint)
    model.load_state_dict(checkpoint["state_dict"])
    if resume_config.load_optimizer:
        optimizer.load_state_dict(checkpoint["optimizer_state"])
        lr_scheduler.load_state_dict(checkpoint["lr_scheduler_state"])
```

**Sources:** [nnsvs/train_util.py:559-605](), [nnsvs/train_util.py:629-654](), [nnsvs/bin/train.py:240-254]()

---

## Evaluation Metrics

Evaluation metrics quantify model performance on validation data. They are computed on **denormalized** features to reflect real-world error.

### Distortion Metrics

The primary metric is **RMSE** (Root Mean Squared Error):

```python
# nnsvs/bin/train.py:29-43
@torch.no_grad()
def compute_distortions(pred_out_feats, out_feats, lengths, out_scaler):
    # Denormalize both predicted and target features
    out_feats = out_scaler.inverse_transform(out_feats)
    pred_out_feats = out_scaler.inverse_transform(pred_out_feats)
    
    dist = {}
    dist["ObjEval_RMSE"] = np.sqrt(
        metrics.mean_squared_error(
            out_feats, pred_out_feats, lengths=lengths
        )
    )
    return dist
```

### Metric Computation Flow

```mermaid
graph LR
    PredFeats["Predicted Features<br/>(normalized)"]
    TargetFeats["Target Features<br/>(normalized)"]
    OutScaler["Output Scaler<br/>out_scaler"]
    
    PredFeats --> Denorm1["inverse_transform()"]
    TargetFeats --> Denorm2["inverse_transform()"]
    OutScaler --> Denorm1
    OutScaler --> Denorm2
    
    Denorm1 --> MSE["metrics.mean_squared_error()<br/>with lengths masking"]
    Denorm2 --> MSE
    
    MSE --> SQRT["np.sqrt()"]
    SQRT --> RMSE["ObjEval_RMSE"]
    
    RMSE --> Logger["Log to TensorBoard/MLflow"]
```

**Sources:** [nnsvs/bin/train.py:29-43](), [nnsvs/bin/train.py:124]()

### Length-Aware Masking

Metrics use length information to exclude padding:

```python
# From nnmnkwii.metrics.mean_squared_error
# Only considers frames up to the actual length of each sequence
metrics.mean_squared_error(out_feats, pred_out_feats, lengths=lengths)
```

### Metric Availability

| Model Type | RMSE Available | Notes |
|------------|----------------|-------|
| Deterministic | ✓ | Direct comparison |
| Probabilistic (MDN) | ✓ | Uses most probable mean |
| Diffusion | Limited | Computed during inference only |

**Sources:** [nnsvs/bin/train.py:29-43](), [nnsvs/bin/train.py:119-124]()

---

## Loss Monitoring

Loss computation varies by model type and configuration. The training system supports multiple loss functions and weighting schemes.

### Loss Types by Model

| Model Type | Loss Function | Code Location |
|------------|---------------|---------------|
| Deterministic | MSE or L1 | [nnsvs/bin/train.py:63-68]() |
| Probabilistic (MDN) | Negative Log-Likelihood | [nnsvs/bin/train.py:91-98]() |
| Multi-stream | Weighted stream-wise loss | [nnsvs/bin/train.py:100-112]() |

### Loss Criterion Configuration

```yaml
train:
  feats_criterion: "mse"  # or "l1", "mae"
  stream_wise_loss: false  # Enable for multi-stream
```

### Loss Computation

```mermaid
graph TB
    Input["Input Features<br/>in_feats"]
    Target["Target Features<br/>out_feats"]
    Model["Model Forward Pass"]
    PredType["model.prediction_type()"]
    
    Input --> Model
    Model --> Output["pred_out_feats"]
    
    Output --> PredType
    Target --> PredType
    
    PredType -->|DETERMINISTIC| MSELoss["MSE/L1 Loss<br/>criterion()"]
    PredType -->|PROBABILISTIC| MDNLoss["mdn_loss()<br/>Negative log-likelihood"]
    
    MSELoss --> Mask["Apply Mask<br/>make_non_pad_mask()"]
    MDNLoss --> Mask
    
    Mask --> MaskedMean["masked_select().mean()"]
    
    MaskedMean --> FinalLoss["Loss"]
    
    FinalLoss --> Backward["loss.backward()"]
    FinalLoss --> Log["Log to Monitor"]
```

**Sources:** [nnsvs/bin/train.py:46-136]()

### Stream-wise Loss Weighting

For multi-stream models, losses can be weighted per stream:

```python
# nnsvs/bin/train.py:100-112
if stream_wise_loss:
    w = get_stream_weight(stream_weights, stream_sizes)
    streams = split_streams(out_feats, stream_sizes)
    pred_streams = split_streams(pred_out_feats, stream_sizes)
    loss = 0
    for pred_stream, stream, sw in zip(pred_streams, streams, w):
        loss += sw * criterion(pred_stream, stream).mean()
```

Stream weights default to proportional sizes or can be explicitly configured:

```yaml
model:
  stream_weights: [0.5, 0.3, 0.1, 0.1]  # Optional explicit weights
  stream_sizes: [180, 3, 1, 15]
```

### Masked Loss for Variable Lengths

All losses are masked to ignore padding:

```python
# nnsvs/bin/train.py:88
mask = make_non_pad_mask(lengths).unsqueeze(-1)
loss = loss.masked_select(mask).mean()
```

**Sources:** [nnsvs/bin/train.py:46-136](), [nnsvs/train_util.py:607-614]()

---

## Complete Monitoring Workflow

```mermaid
graph TB
    subgraph "Setup Phase"
        Config["Hydra Config"]
        SetupFn["setup() or setup_gan()"]
        
        Config --> SetupFn
        SetupFn --> InitWriter["Initialize Writer<br/>TensorBoard or MLflow"]
        SetupFn --> InitModel["Initialize Model"]
        SetupFn --> InitOptim["Initialize Optimizer"]
    end
    
    subgraph "Training Loop - Per Batch"
        ForwardPass["model(in_feats, lengths)"]
        ComputeLoss["Compute Loss<br/>MSE/L1/MDN"]
        Backward["loss.backward()"]
        OptimStep["optimizer.step()"]
        
        ForwardPass --> ComputeLoss
        ComputeLoss --> Backward
        Backward --> OptimStep
        
        OptimStep --> StepMetrics["compute_distortions()<br/>RMSE"]
        StepMetrics --> LogStep["Log Step Metrics<br/>writer.add_scalar()"]
        
        ComputeLoss --> AccumLoss["Accumulate<br/>running_loss"]
        StepMetrics --> AccumMetrics["Accumulate<br/>running_metrics"]
    end
    
    subgraph "Training Loop - Per Epoch"
        EpochEnd["End of Epoch"]
        AvgLoss["Average Loss<br/>running_loss / N"]
        AvgMetrics["Average Metrics<br/>running_metrics / N"]
        
        AccumLoss --> EpochEnd
        AccumMetrics --> EpochEnd
        
        EpochEnd --> AvgLoss
        EpochEnd --> AvgMetrics
        
        AvgLoss --> LogEpoch["Log Epoch Metrics<br/>writer.add_scalar()"]
        AvgMetrics --> LogEpoch
        
        LogEpoch --> CheckBest["Check if Best Dev Loss"]
        CheckBest -->|Yes| SaveBest["save_checkpoint()<br/>best_loss.pth"]
        CheckBest -->|No| Continue["Continue"]
        
        EpochEnd --> CheckInterval["Check Epoch Interval"]
        CheckInterval -->|Match| SavePeriodic["save_checkpoint()<br/>epoch####.pth"]
    end
    
    subgraph "End of Training"
        TrainEnd["Training Complete"]
        SaveFinal["save_checkpoint()<br/>final epoch"]
        
        TrainEnd --> SaveFinal
        SaveFinal --> LogArtifacts["mlflow.log_artifacts()<br/>(if MLflow enabled)"]
    end
    
    InitWriter --> ForwardPass
    InitModel --> ForwardPass
    InitOptim --> OptimStep
```

**Sources:** [nnsvs/bin/train.py:138-260](), [nnsvs/train_util.py:656-785]()

---

## Monitoring Best Practices

### Configuration Recommendations

| Scenario | TensorBoard | MLflow | Notes |
|----------|-------------|--------|-------|
| Single experiment | ✓ | | Simplest setup |
| Hyperparameter search | | ✓ | Better for comparing many runs |
| Development/debugging | ✓ | | Faster startup |
| Production training | | ✓ | Better artifact management |

### Checkpoint Strategy

```yaml
train:
  checkpoint_epoch_interval: 10  # Save every 10 epochs
  nepochs: 100
```

- **Small datasets:** Save more frequently (every 5-10 epochs)
- **Large datasets:** Save less frequently (every 25-50 epochs)
- Best checkpoint is always saved regardless of interval

### Log Directory Organization

Recommended structure:
```
exp/
├── model_type/
│   ├── dataset_name/
│   │   ├── run_001/
│   │   │   ├── checkpoints/
│   │   │   └── tensorboard_logs/
│   │   └── run_002/
```

### Metric Interpretation

- **RMSE decreasing:** Model is learning
- **Train/dev gap widening:** Potential overfitting
- **RMSE plateau:** May need LR adjustment or early stopping
- **RMSE for MDN models:** Computed using most probable mean, may underestimate uncertainty

**Sources:** [nnsvs/bin/train.py](), [nnsvs/train_util.py]()

---

## GAN Training Monitoring

GAN-based post-filter training has additional monitoring requirements (see [GAN-based Post-filter Training](#4.5) for details):

```python
# nnsvs/bin/train_postfilter.py includes:
# - Generator loss (MSE + Adversarial + Feature Matching)
# - Discriminator loss (Real vs Fake)
# - Multiple checkpoint saves (netG, netD)
```

The monitoring workflow is similar but tracks separate generator and discriminator metrics.

**Sources:** [nnsvs/train_util.py:788-912]()

---

# Page: Synthesis and Generation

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

# Page: Generation Pipeline

# Generation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nnsvs/base.py](nnsvs/base.py)
- [nnsvs/bin/conf/gen_static_features/__init__.py](nnsvs/bin/conf/gen_static_features/__init__.py)
- [nnsvs/bin/conf/gen_static_features/config.yaml](nnsvs/bin/conf/gen_static_features/config.yaml)
- [nnsvs/bin/conf/prepare_static_features/__init__.py](nnsvs/bin/conf/prepare_static_features/__init__.py)
- [nnsvs/bin/conf/prepare_static_features/acoustic/melf0_48k.yaml](nnsvs/bin/conf/prepare_static_features/acoustic/melf0_48k.yaml)
- [nnsvs/bin/conf/prepare_static_features/acoustic/static_deltadelta.yaml](nnsvs/bin/conf/prepare_static_features/acoustic/static_deltadelta.yaml)
- [nnsvs/bin/conf/prepare_static_features/acoustic/static_only.yaml](nnsvs/bin/conf/prepare_static_features/acoustic/static_only.yaml)
- [nnsvs/bin/conf/prepare_static_features/config.yaml](nnsvs/bin/conf/prepare_static_features/config.yaml)
- [nnsvs/bin/gen_static_features.py](nnsvs/bin/gen_static_features.py)
- [nnsvs/bin/generate.py](nnsvs/bin/generate.py)
- [nnsvs/bin/prepare_static_features.py](nnsvs/bin/prepare_static_features.py)
- [nnsvs/bin/prepare_voc_features.py](nnsvs/bin/prepare_voc_features.py)
- [nnsvs/bin/synthesis.py](nnsvs/bin/synthesis.py)
- [nnsvs/bin/train.py](nnsvs/bin/train.py)
- [nnsvs/gen.py](nnsvs/gen.py)
- [nnsvs/mdn.py](nnsvs/mdn.py)
- [nnsvs/model.py](nnsvs/model.py)
- [nnsvs/multistream.py](nnsvs/multistream.py)
- [nnsvs/train_util.py](nnsvs/train_util.py)
- [nnsvs/util.py](nnsvs/util.py)
- [tests/test_mdn.py](tests/test_mdn.py)

</details>



This page documents the core generation pipeline functions in [nnsvs/gen.py]() that transform HTS labels into synthesized audio. These functions form the building blocks of the NNSVS synthesis system, performing inference with trained models and post-processing outputs.

For higher-level synthesis interfaces, see [SPSVS Interface](#5.2) and [NEUTRINO Compatibility](#5.3). For the command-line synthesis tool, see [CLI Commands](#9.1).

---

## Overview

The generation pipeline consists of four sequential stages, each with prediction and post-processing steps:

```mermaid
graph LR
    Labels["HTS Labels<br/>(full-context)"]
    
    subgraph "Stage 1: Timing"
        TL["predict_timelag()"]
        DUR["predict_duration()"]
        POST_DUR["postprocess_duration()"]
    end
    
    subgraph "Stage 2: Acoustic Features"
        AC["predict_acoustic()"]
        POST_AC["postprocess_acoustic()"]
    end
    
    subgraph "Stage 3: Waveform"
        WAV["predict_waveform()"]
        POST_WAV["postprocess_waveform()"]
    end
    
    Labels --> TL
    TL --> DUR
    DUR --> POST_DUR
    POST_DUR --> ModLabels["Duration-modified<br/>Labels"]
    ModLabels --> AC
    AC --> POST_AC
    POST_AC --> Features["Multi-stream<br/>Features"]
    Features --> WAV
    WAV --> POST_WAV
    POST_WAV --> Audio["Audio Waveform"]
    
    style TL fill:#f9f9f9
    style DUR fill:#f9f9f9
    style AC fill:#f9f9f9
    style WAV fill:#f9f9f9
```

**Sources:** [nnsvs/gen.py:1-1099](), [nnsvs/bin/synthesis.py:1-207]()

---

## Pipeline Stages

### Stage 1: Timing Prediction

Timing prediction determines when each phoneme starts and how long it lasts. This involves three steps executed by `predict_timing()` [nnsvs/gen.py:420-506]():

**1.1 Time-lag Prediction**

The `predict_timelag()` function [nnsvs/gen.py:52-206]() predicts note onset adjustments:

```mermaid
graph TB
    Input["HTS Labels"]
    
    subgraph "predict_timelag()"
        Extract["Extract note-level labels<br/>get_note_indices()"]
        Ling["Extract linguistic features<br/>fe.linguistic_features()"]
        F0Cond["Log-F0 conditioning<br/>_midi_to_hz() + interp1d()"]
        Norm["Normalize input<br/>timelag_in_scaler"]
        Model["Run timelag model<br/>model.inference()"]
        MLPG1["Apply MLPG if needed<br/>multi_stream_mlpg()"]
        Denorm["Denormalize<br/>timelag_out_scaler"]
        Round["Round to frames"]
        Clip["Clip to allowed range"]
    end
    
    Output["Time-lag array<br/>(100ns units)"]
    
    Input --> Extract
    Extract --> Ling
    Ling --> F0Cond
    F0Cond --> Norm
    Norm --> Model
    Model --> MLPG1
    MLPG1 --> Denorm
    Denorm --> Round
    Round --> Clip
    Clip --> Output
```

Key parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `labels` | HTSLabelFile | Full-context HTS labels |
| `timelag_model` | BaseModel | Trained timelag prediction model |
| `timelag_in_scaler` | MinMaxScaler | Input feature scaler |
| `timelag_out_scaler` | StandardScaler | Output feature scaler |
| `log_f0_conditioning` | bool | Whether to use log-F0 instead of MIDI note numbers |
| `allowed_range` | list | Min/max time-lag in frames (default: [-20, 20]) |
| `allowed_range_rest` | list | Min/max time-lag for rests (default: [-40, 40]) |

**Sources:** [nnsvs/gen.py:52-206]()

**1.2 Duration Prediction**

The `predict_duration()` function [nnsvs/gen.py:210-321]() predicts phoneme durations:

```mermaid
graph TB
    Input["HTS Labels"]
    
    subgraph "predict_duration()"
        Ling["Extract linguistic features<br/>fe.linguistic_features()"]
        F0["Log-F0 conditioning"]
        Norm["Normalize<br/>duration_in_scaler"]
        Model["Run duration model"]
        Check["Check prediction type"]
        MDN["MDN: Return mu, sigma_sq"]
        Det["Deterministic: Apply MLPG"]
        Denorm["Denormalize<br/>duration_out_scaler"]
        Clamp["Clamp to >= 1 frame"]
    end
    
    Output["Durations or (mu, sigma_sq)"]
    
    Input --> Ling
    Ling --> F0
    F0 --> Norm
    Norm --> Model
    Model --> Check
    Check --> MDN
    Check --> Det
    MDN --> Output
    Det --> Denorm
    Denorm --> Clamp
    Clamp --> Output
```

The function returns either:
- **Deterministic models:** `pred_durations` (ndarray of frame counts)
- **Probabilistic (MDN) models:** `(max_mu, max_sigma_sq)` tuple for variance scaling

**Sources:** [nnsvs/gen.py:210-321]()

**1.3 Duration Post-processing**

The `postprocess_duration()` function [nnsvs/gen.py:324-416]() adjusts phoneme durations based on time-lag predictions using variance scaling:

```mermaid
graph TB
    Input["Labels + Durations + Lag"]
    
    subgraph "postprocess_duration()"
        NoteLoop["For each note"]
        CalcL["Calculate note duration<br/>L_hat = L - (lag[i-1] - lag[i])"]
        CheckMDN{"MDN<br/>prediction?"}
        VarScale["Variance scaling (eq 16-17)<br/>d_norm = mu + rho * sigma_sq"]
        UniformScale["Uniform scaling (eq 12)<br/>d_norm = L_hat * d_hat / sum(d_hat)"]
        SetDur["Set phoneme durations"]
    end
    
    Output["Duration-modified Labels"]
    
    Input --> NoteLoop
    NoteLoop --> CalcL
    CalcL --> CheckMDN
    CheckMDN -->|Yes| VarScale
    CheckMDN -->|No| UniformScale
    VarScale --> SetDur
    UniformScale --> SetDur
    SetDur --> Output
```

This implements equations from the NNSVS paper (https://arxiv.org/abs/2108.02776):
- **Equation 11:** Adjust note duration based on time-lag difference
- **Equation 12:** Uniform scaling for deterministic models
- **Equations 16-17:** Variance scaling for MDN models

**Sources:** [nnsvs/gen.py:324-416]()

**1.4 Combined Timing Prediction**

The `predict_timing()` function [nnsvs/gen.py:420-506]() is a convenience wrapper that executes all three steps:

```python
# Equivalent to:
lag = predict_timelag(device, labels, timelag_model, ...)
durations = predict_duration(device, labels, duration_model, ...)
duration_modified_labels = postprocess_duration(labels, durations, lag)
```

**Sources:** [nnsvs/gen.py:420-506]()

---

### Stage 2: Acoustic Feature Prediction

**2.1 Acoustic Prediction**

The `predict_acoustic()` function [nnsvs/gen.py:510-640]() generates acoustic features from duration-modified labels:

```mermaid
graph TB
    Input["Duration-modified Labels"]
    
    subgraph "predict_acoustic()"
        Ling["Extract frame-level features<br/>fe.linguistic_features()<br/>add_frame_features=True"]
        SubP["Add subphone features<br/>(coarse_coding)"]
        F0["Log-F0 conditioning<br/>+ F0 shift in cents"]
        Norm["Normalize<br/>acoustic_in_scaler"]
        Model["Run acoustic model<br/>model.inference()"]
        CheckType{"Prediction<br/>Type?"}
        Prob["PROBABILISTIC/MULTISTREAM_HYBRID<br/>Extract mu, sigma"]
        Det["DETERMINISTIC"]
        MLPGCheck{"Has dynamic<br/>features?"}
        MLPG["Apply MLPG<br/>multi_stream_mlpg()"]
        Denorm["Denormalize<br/>acoustic_out_scaler"]
    end
    
    Output["Acoustic Features<br/>(static or static+delta)"]
    
    Input --> Ling
    Ling --> SubP
    SubP --> F0
    F0 --> Norm
    Norm --> Model
    Model --> CheckType
    CheckType --> Prob
    CheckType --> Det
    Prob --> Denorm
    Det --> Denorm
    Denorm --> MLPGCheck
    MLPGCheck -->|Yes| MLPG
    MLPGCheck -->|No| Output
    MLPG --> Output
```

Key parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `subphone_features` | str | Subphone feature type (typically "coarse_coding") |
| `f0_shift_in_cent` | float | F0 shift in cent-scale before inference |
| `force_clip_input_features` | bool | Clip input features to scaler range |

**Sources:** [nnsvs/gen.py:510-640]()

**2.2 Acoustic Post-processing**

The `postprocess_acoustic()` function [nnsvs/gen.py:644-862]() converts single-array acoustic features into multi-stream format and applies optional post-filters:

```mermaid
graph TB
    Input["Acoustic Features Array"]
    
    subgraph "postprocess_acoustic()"
        Split["Split streams<br/>split_streams()"]
        FeatureType{"Feature<br/>Type?"}
        World["WORLD features<br/>(mgc, lf0, vuv, bap)"]
        Mel["Mel features<br/>(mel, lf0, vuv)"]
        
        subgraph "F0 Processing"
            RelF0["Relative F0 correction<br/>if relative_f0=True"]
            VibratoProc["Vibrato processing<br/>gen_sine_vibrato()"]
            Smooth["Trajectory smoothing<br/>lowpass_filter()"]
            VUVFix["V/UV correction<br/>from musical score"]
            F0Shift["F0 shift in cents"]
        end
        
        subgraph "Post-filtering"
            PFType{"Post-filter<br/>Type?"}
            GV["GV post-filter<br/>variance_scaling()"]
            Merlin["Merlin post-filter<br/>merlin_post_filter()"]
            Neural["Neural post-filter<br/>postfilter_model.inference()"]
        end
        
        FillRest["Fill silence to rest<br/>if fill_silence_to_rest"]
    end
    
    Output["Tuple of streams<br/>(mgc/mel, lf0, vuv, bap)"]
    
    Input --> Split
    Split --> FeatureType
    FeatureType --> World
    FeatureType --> Mel
    World --> RelF0
    Mel --> RelF0
    RelF0 --> VibratoProc
    VibratoProc --> Smooth
    Smooth --> VUVFix
    VUVFix --> F0Shift
    F0Shift --> PFType
    PFType --> GV
    PFType --> Merlin
    PFType --> Neural
    GV --> FillRest
    Merlin --> FillRest
    Neural --> FillRest
    FillRest --> Output
```

Post-filter types:

| Type | Description | Location |
|------|-------------|----------|
| `"gv"` | Global variance post-filter (recommended) | [nnsvs/postfilters.py]() |
| `"merlin"` | Merlin-style post-filter | [nnmnkwii.postfilters]() |
| `"nnsvs"` | Neural post-filter model | Separate trained model |

**Sources:** [nnsvs/gen.py:644-862]()

---

### Stage 3: Waveform Generation

**3.1 Waveform Prediction**

The `predict_waveform()` function [nnsvs/gen.py:865-1020]() generates audio from acoustic features:

```mermaid
graph TB
    Input["Multi-stream Features<br/>(mgc/mel, lf0, vuv, bap)"]
    
    subgraph "predict_waveform()"
        VocType{"Vocoder<br/>Type?"}
        
        subgraph "WORLD Vocoder"
            WORLDDecode["Decode features<br/>pyworld.decode_*()"]
            WORLDSynth["Synthesize<br/>pyworld.synthesize()"]
        end
        
        subgraph "Neural Vocoder"
            PrepFeats["Prepare features<br/>Normalize with vocoder_in_scaler"]
            CheckType{"Vocoder<br/>Type?"}
            PWG["ParallelWaveGAN<br/>vocoder.inference()"]
            USFGAN["uSFGAN<br/>vocoder()"]
            SiFiGAN["SiFiGAN<br/>vocoder()"]
        end
    end
    
    Output["Waveform (np.ndarray)"]
    
    Input --> VocType
    VocType -->|"world"| WORLDDecode
    VocType -->|"pwg/usfgan/sifigan"| PrepFeats
    WORLDDecode --> WORLDSynth
    WORLDSynth --> Output
    PrepFeats --> CheckType
    CheckType --> PWG
    CheckType --> USFGAN
    CheckType --> SiFiGAN
    PWG --> Output
    USFGAN --> Output
    SiFiGAN --> Output
```

Supported vocoder types:

| Vocoder | Description | Required Input |
|---------|-------------|----------------|
| `"world"` | WORLD vocoder (no neural network) | mgc, lf0, vuv, bap |
| `"pwg"` | ParallelWaveGAN | mel or mgc+bap |
| `"usfgan"` | Universal Source-Filter GAN | mel or mgc+bap |
| `"sifigan"` | Source-informed FilterGAN | mel or mgc+bap |

**Sources:** [nnsvs/gen.py:865-1020]()

**3.2 Waveform Post-processing**

The `postprocess_waveform()` function [nnsvs/gen.py:1023-1099]() applies final normalization:

```mermaid
graph TB
    Input["Waveform (float)"]
    
    subgraph "postprocess_waveform()"
        PeakNorm{"peak_norm?"}
        Peak["Peak normalization<br/>x / max(abs(x))"]
        LoudNorm{"loudness_norm?"}
        Loud["Loudness normalization<br/>pyloudnorm.normalize_audio()"]
        DType["Convert to dtype<br/>(e.g., int16)"]
    end
    
    Output["Normalized Waveform"]
    
    Input --> PeakNorm
    PeakNorm -->|Yes| Peak
    PeakNorm -->|No| LoudNorm
    Peak --> LoudNorm
    LoudNorm -->|Yes| Loud
    LoudNorm -->|No| DType
    Loud --> DType
    DType --> Output
```

**Sources:** [nnsvs/gen.py:1023-1099]()

---

## Model Inference and Prediction Types

All generation functions handle different prediction types from [nnsvs/base.py:6-72]():

```mermaid
graph TB
    subgraph "PredictionType Enum"
        Det["DETERMINISTIC<br/>Direct output"]
        Prob["PROBABILISTIC<br/>MDN output"]
        Multi["MULTISTREAM_HYBRID<br/>Per-stream predictions"]
        Diff["DIFFUSION<br/>Iterative denoising"]
    end
    
    subgraph "Inference Handling"
        CheckType{"Model<br/>prediction_type()"}
        DetPath["model.inference(x)<br/>Return output directly"]
        ProbPath["model.inference(x)<br/>Return (mu, sigma)<br/>Extract most probable"]
        MultiPath["model.inference(x)<br/>Return (mu, sigma)<br/>Per-stream MLPG"]
        DiffPath["model.inference(x)<br/>Iterative sampling"]
    end
    
    Det -.-> CheckType
    Prob -.-> CheckType
    Multi -.-> CheckType
    Diff -.-> CheckType
    
    CheckType --> DetPath
    CheckType --> ProbPath
    CheckType --> MultiPath
    CheckType --> DiffPath
```

**MLPG (Maximum Likelihood Parameter Generation)**

When models predict dynamic features (delta and delta-delta coefficients), MLPG [nnsvs/multistream.py:166-224]() converts them to smooth static trajectories:

```python
# Apply MLPG to static+delta+delta-delta features
windows = get_windows(num_windows=3)  # Static, Δ, ΔΔ
static_features = multi_stream_mlpg(
    features,           # Predicted static+delta features
    variances,          # Model output variance
    windows,            # Delta windows
    stream_sizes,       # [mgc_dim, lf0_dim, vuv_dim, bap_dim]
    has_dynamic_features  # [True, True, False, True]
)
```

**Sources:** [nnsvs/gen.py:52-1099](), [nnsvs/base.py:6-72](), [nnsvs/multistream.py:166-224]()

---

## Key Data Structures

### Input Labels

HTS labels [nnmnkwii.io.hts.HTSLabelFile]() contain full-context linguistic information:

```
start_time end_time context_label
0 500000 xx^xx-sil+xx=xx...
500000 1000000 xx^sil-k+a=w...
```

Each label includes phoneme identity, pitch, duration context, and more encoded in the context string.

**Sources:** [nnsvs/gen.py:52-640]()

### Feature Streams

Multi-stream acoustic features are organized as:

| Stream | Dimensions | Description |
|--------|------------|-------------|
| MGC/Mel | 60 or 80 | Mel-generalized cepstrum or mel-spectrogram |
| LF0 | 1 | Log fundamental frequency |
| VUV | 1 | Voiced/unvoiced binary flag |
| BAP | 1-5 | Band aperiodicity |
| Vibrato (optional) | 1-4 | Vibrato parameters |

**Sources:** [nnsvs/gen.py:644-862](), [nnsvs/multistream.py:70-91]()

### Scalers

Feature normalization uses two scaler types:

- **MinMaxScaler** [nnsvs/util.py:295-318]() for input features: `x_norm = scale * x + min`
- **StandardScaler** [nnsvs/util.py:272-292]() for output features: `x_norm = (x - mean) / scale`

Scalers are trained during data preparation and stored as `.joblib` files for training, converted to `.npy` arrays for deployment.

**Sources:** [nnsvs/util.py:272-318](), [nnsvs/gen.py:52-640]()

---

## Usage Examples

### Example 1: Full Synthesis Pipeline

```python
# From nnsvs/bin/synthesis.py
from nnsvs.gen import predict_timing, predict_acoustic, postprocess_acoustic
from nnsvs.gen import predict_waveform, postprocess_waveform

# Load models and scalers (omitted for brevity)
# ...

# 1. Predict timing
duration_modified_labels = predict_timing(
    device=device,
    labels=labels,
    binary_dict=binary_dict,
    numeric_dict=numeric_dict,
    timelag_model=timelag_model,
    timelag_config=timelag_config,
    timelag_in_scaler=timelag_in_scaler,
    timelag_out_scaler=timelag_out_scaler,
    duration_model=duration_model,
    duration_config=duration_config,
    duration_in_scaler=duration_in_scaler,
    duration_out_scaler=duration_out_scaler,
)

# 2. Predict acoustic features
acoustic_features = predict_acoustic(
    device=device,
    labels=duration_modified_labels,
    acoustic_model=acoustic_model,
    acoustic_config=acoustic_config,
    acoustic_in_scaler=acoustic_in_scaler,
    acoustic_out_scaler=acoustic_out_scaler,
    binary_dict=binary_dict,
    numeric_dict=numeric_dict,
)

# 3. Post-process acoustic features
multistream_features = postprocess_acoustic(
    device=device,
    acoustic_features=acoustic_features,
    duration_modified_labels=duration_modified_labels,
    binary_dict=binary_dict,
    numeric_dict=numeric_dict,
    acoustic_config=acoustic_config,
    acoustic_out_static_scaler=acoustic_out_static_scaler,
)

# 4. Generate waveform
wav = predict_waveform(
    device=device,
    multistream_features=multistream_features,
    vocoder=vocoder,
    vocoder_config=vocoder_config,
    vocoder_in_scaler=vocoder_in_scaler,
    sample_rate=48000,
    frame_period=5,
)

# 5. Post-process waveform
wav = postprocess_waveform(
    wav=wav,
    sample_rate=48000,
    dtype=np.int16,
)
```

**Sources:** [nnsvs/bin/synthesis.py:100-199]()

### Example 2: Simple Feature Generation

```python
# From nnsvs/bin/generate.py
from nnsvs.gen import get_windows
from nnsvs.multistream import multi_stream_mlpg

# Load model and input features
# ...

# Run inference
if model.prediction_type() == PredictionType.PROBABILISTIC:
    max_mu, max_sigma = model.inference(feats, [feats.shape[1]])
    
    # Apply MLPG if needed
    max_sigma_sq = max_sigma.squeeze(0).cpu().numpy() ** 2 * scaler.var_
    max_mu = scaler.inverse_transform(max_mu.squeeze(0).cpu().numpy())
    
    out = multi_stream_mlpg(
        max_mu,
        max_sigma_sq,
        get_windows(num_windows=3),
        stream_sizes=[180, 3, 1, 15],
        has_dynamic_features=[True, True, False, True],
    )
else:
    out = model.inference(feats, [feats.shape[1]]).squeeze(0).cpu().numpy()
    out = scaler.inverse_transform(out)
```

**Sources:** [nnsvs/bin/generate.py:24-101]()

---

## Related Pages

- For the SPSVS high-level interface that wraps these functions, see [SPSVS Interface](#5.2)
- For NEUTRINO-compatible synthesis API, see [NEUTRINO Compatibility](#5.3)
- For model architecture details, see [Core Architecture](#2)
- For training these models, see [Training](#4)

---

# Page: SPSVS Interface

# SPSVS Interface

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
- [neutrino_compat/README.md](neutrino_compat/README.md)
- [neutrino_compat/server.py](neutrino_compat/server.py)
- [nnsvs/pretrained/__init__.py](nnsvs/pretrained/__init__.py)
- [nnsvs/svs.py](nnsvs/svs.py)
- [nnsvs/version.py](nnsvs/version.py)
- [tests/test_svs.py](tests/test_svs.py)

</details>



## Purpose and Scope

This page documents the `SPSVS` class, which provides a high-level Python interface for performing statistical parametric singing voice synthesis (SPSVS) using packed models. The `SPSVS` class loads all trained components (timelag, duration, acoustic models, optional post-filter and vocoder) from a packed model directory and exposes methods for end-to-end synthesis from HTS labels to waveforms.

For information about the generation pipeline functions that `SPSVS` wraps, see [Generation Pipeline](#5.1). For NEUTRINO-compatible interfaces and the FastAPI server, see [NEUTRINO Compatibility](#5.3) and [FastAPI Server](#5.4). For the model packing process that creates the packed model directories, see [Model Packaging](#6.3).

**Sources:** [nnsvs/svs.py:35-58](), [nnsvs/svs.py:61-746](), [docs/index.rst:1-128](), [docs/overview.rst:1-104]()

---

## Class Hierarchy

The SPSVS interface is organized in a simple inheritance hierarchy:

```mermaid
graph TB
    BaseSVS["BaseSVS<br/>(Abstract Base)"]
    SPSVS["SPSVS<br/>(Statistical Parametric SVS)"]
    NEUTRINO["NEUTRINO<br/>(NEUTRINO-compatible)"]
    
    BaseSVS --> SPSVS
    SPSVS --> NEUTRINO
    
    BaseSVS_svs["svs(labels) → (wav, sr)<br/>Abstract method"]
    
    SPSVS_methods["predict_timing()<br/>predict_acoustic()<br/>predict_waveform()<br/>svs()"]
    
    NEUTRINO_methods["musicxml2label()<br/>get_num_phrases()<br/>predict_acoustic() override<br/>predict_waveform() override"]
    
    BaseSVS -.-> BaseSVS_svs
    SPSVS -.-> SPSVS_methods
    NEUTRINO -.-> NEUTRINO_methods
```

**Sources:** [nnsvs/svs.py:35-58](), [nnsvs/svs.py:61-111](), [nnsvs/svs.py:756-767]()

---

## SPSVS Initialization

### Constructor

The `SPSVS` class is instantiated by providing a path to a packed model directory:

```python
SPSVS(model_dir, device="cpu", verbose=0)
```

**Parameters:**
- `model_dir` (str or Path): Directory containing the packed model
- `device` (str): Target device - `"cpu"` or `"cuda"`
- `verbose` (int): Verbosity level for logging

**Sources:** [nnsvs/svs.py:112-118]()

### Packed Model Structure

The `SPSVS` constructor loads models and scalers from a standardized packed model directory structure:

```mermaid
graph TB
    PackedDir["packed_model/ directory"]
    
    Config["config.yaml<br/>Global configuration"]
    HED["qst.hed<br/>Question file"]
    
    TL_Model["timelag_model.pth<br/>timelag_model.yaml"]
    Dur_Model["duration_model.pth<br/>duration_model.yaml"]
    Ac_Model["acoustic_model.pth<br/>acoustic_model.yaml"]
    
    Optional["Optional Components"]
    PF_Model["postfilter_model.pth<br/>postfilter_model.yaml"]
    Voc_Model["vocoder_model.pth<br/>vocoder_model.yaml"]
    LF0_Model["lf0_model.pth<br/>(External F0 model)"]
    
    Scalers["Feature Scalers (*.npy)"]
    InScalers["in_timelag_scaler_*.npy<br/>in_duration_scaler_*.npy<br/>in_acoustic_scaler_*.npy"]
    OutScalers["out_timelag_scaler_*.npy<br/>out_duration_scaler_*.npy<br/>out_acoustic_scaler_*.npy<br/>out_postfilter_scaler_*.npy"]
    
    PackedDir --> Config
    PackedDir --> HED
    PackedDir --> TL_Model
    PackedDir --> Dur_Model
    PackedDir --> Ac_Model
    PackedDir --> Optional
    PackedDir --> Scalers
    
    Optional --> PF_Model
    Optional --> Voc_Model
    Optional --> LF0_Model
    
    Scalers --> InScalers
    Scalers --> OutScalers
```

**Sources:** [nnsvs/svs.py:119-241](), [docs/recipes.rst:342-387]()

### Loading Process

The initialization process performs the following steps:

| Step | Action | Lines |
|------|--------|-------|
| 1. Load config | Read `config.yaml` to get global settings (sample_rate, feature_type, etc.) | [nnsvs/svs.py:123-126]() |
| 2. Load question set | Parse `qst.hed` to extract binary and numeric feature dictionaries | [nnsvs/svs.py:129-134]() |
| 3. Load timelag model | Instantiate model from YAML config, load checkpoint, load scalers | [nnsvs/svs.py:137-154]() |
| 4. Load duration model | Instantiate model from YAML config, load checkpoint, load scalers | [nnsvs/svs.py:156-174]() |
| 5. Load acoustic model | Instantiate model from YAML config, load checkpoint, load scalers | [nnsvs/svs.py:176-208]() |
| 6. Load post-filter (optional) | If exists, instantiate and load post-filter model | [nnsvs/svs.py:210-228]() |
| 7. Load vocoder (optional) | If exists, load neural vocoder model | [nnsvs/svs.py:231-241]() |

**Model Instantiation:** Models are instantiated using Hydra's `instantiate()` function with the `_target_` specification in the model YAML files. This allows dynamic class loading without hardcoding model types.

**Sources:** [nnsvs/svs.py:112-241]()

### Scaler Types

Different scaler types are used for inputs and outputs:

| Component | Input Scaler | Output Scaler |
|-----------|-------------|---------------|
| Timelag | MinMaxScaler | StandardScaler |
| Duration | MinMaxScaler | StandardScaler |
| Acoustic | MinMaxScaler | StandardScaler |
| Post-filter | N/A | StandardScaler |
| Vocoder | StandardScaler | N/A |

The scalers are stored as numpy arrays (`*.npy`) in the packed model directory, containing the scaler parameters (min, scale, mean, var) pre-computed during training.

**Sources:** [nnsvs/svs.py:145-153](), [nnsvs/svs.py:165-173](), [nnsvs/svs.py:184-196](), [nnsvs/util.py]() (MinMaxScaler, StandardScaler classes)

---

## Synthesis Pipeline Methods

The `SPSVS` class provides both granular methods for each synthesis stage and a high-level `svs()` method for one-shot synthesis.

### Pipeline Architecture

```mermaid
graph LR
    Labels["HTS Labels<br/>(Input)"]
    
    PredTL["predict_timelag()"]
    PredDur["predict_duration()"]
    PostDur["postprocess_duration()"]
    PredTiming["predict_timing()<br/>(combines above 3)"]
    
    PredAc["predict_acoustic()"]
    PostAc["postprocess_acoustic()"]
    
    PredWav["predict_waveform()"]
    PostWav["postprocess_waveform()"]
    
    SVS["svs()<br/>(end-to-end)"]
    
    Output["Waveform + SR<br/>(Output)"]
    
    Labels --> PredTL
    PredTL --> PredDur
    PredDur --> PostDur
    
    Labels -.-> PredTiming
    PredTiming -.-> ModLabels["Modified Labels"]
    
    PostDur --> ModLabels
    ModLabels --> PredAc
    PredAc --> PostAc
    PostAc --> PredWav
    PredWav --> PostWav
    PostWav --> Output
    
    Labels -.-> SVS
    SVS -.-> Output
```

**Sources:** [nnsvs/svs.py:318-746]()

### Timing Prediction

#### `predict_timelag(labels)`

Predicts note onset time-lag for each phoneme from HTS labels.

**Parameters:**
- `labels` (HTSLabelFile): Input HTS labels

**Returns:**
- `ndarray`: Predicted time-lag values

**Implementation:** Calls `nnsvs.gen.predict_timelag()` with the loaded timelag model, scalers, and configuration parameters.

**Sources:** [nnsvs/svs.py:318-347]()

#### `predict_duration(labels)`

Predicts phoneme durations from HTS labels.

**Parameters:**
- `labels` (HTSLabelFile): Input HTS labels

**Returns:**
- `ndarray`: Predicted durations

**Sources:** [nnsvs/svs.py:349-376]()

#### `postprocess_duration(labels, pred_durations, lag)`

Post-processes predicted durations by adjusting phoneme boundaries based on time-lag.

**Parameters:**
- `labels` (HTSLabelFile): Original HTS labels
- `pred_durations` (ndarray): Predicted durations
- `lag` (ndarray): Predicted time-lag

**Returns:**
- `HTSLabelFile`: Duration-modified labels with updated start/end times

**Sources:** [nnsvs/svs.py:378-396]()

#### `predict_timing(labels)`

Convenience method that combines time-lag prediction, duration prediction, and post-processing.

**Parameters:**
- `labels` (HTSLabelFile): Input HTS labels

**Returns:**
- `HTSLabelFile`: Duration-modified labels

**Sources:** [nnsvs/svs.py:398-412]()

### Acoustic Feature Prediction

#### `predict_acoustic(duration_modified_labels, f0_shift_in_cent=0)`

Predicts acoustic features from duration-modified labels.

**Parameters:**
- `duration_modified_labels` (HTSLabelFile): Labels with predicted timing
- `f0_shift_in_cent` (float): F0 shift in cents (100 cents = 1 semitone)

**Returns:**
- `ndarray`: Predicted acoustic features (may contain static + dynamic features)

**Real-time Factor Logging:** The method logs the real-time factor (RT), which is the ratio of processing time to audio duration. RT < 1.0 indicates faster-than-real-time synthesis.

**Sources:** [nnsvs/svs.py:414-453]()

#### `postprocess_acoustic(duration_modified_labels, acoustic_features, ...)`

Post-processes acoustic features, including:
- Splitting into multi-stream features (mgc, lf0, vuv, bap)
- Applying MLPG if dynamic features are present
- Optional GV/neural post-filtering
- Optional trajectory smoothing
- V/UV correction
- F0 shifting

**Key Parameters:**
- `post_filter_type` (str): `"gv"`, `"merlin"`, `"nnsvs"`, or `"none"`
- `trajectory_smoothing` (bool): Whether to apply trajectory smoothing
- `trajectory_smoothing_cutoff` (float): Cutoff frequency for spectral features (Hz)
- `trajectory_smoothing_cutoff_f0` (float): Cutoff frequency for F0 (Hz)
- `vuv_threshold` (float): V/UV decision threshold
- `force_fix_vuv` (bool): Whether to correct V/UV based on phoneme information
- `fill_silence_to_rest` (bool): Fill silence to rest frames

**Returns:**
- `tuple`: Multi-stream acoustic features (mgc, lf0, vuv, bap) or (mel, lf0, vuv)

**Sources:** [nnsvs/svs.py:455-526]()

### Waveform Generation

#### `predict_waveform(multistream_features, vocoder_type="world", vuv_threshold=0.5)`

Generates waveform from multi-stream acoustic features.

**Parameters:**
- `multistream_features` (tuple): Processed acoustic features
- `vocoder_type` (str): `"world"`, `"pwg"`, `"usfgan"`, or `"auto"`
- `vuv_threshold` (float): V/UV threshold for waveform generation

**Vocoder Selection (`"auto"` mode):**
- For `feature_type="melf0"`: Uses trained neural vocoder (uSFGAN or PWG)
- For `feature_type="world"`: Uses WORLD if no vocoder trained, else neural vocoder

**Returns:**
- `ndarray`: Generated waveform (float)

**Sources:** [nnsvs/svs.py:528-583]()

#### `postprocess_waveform(wav, dtype=np.int16, peak_norm=False, loudness_norm=False, target_loudness=-20)`

Post-processes waveform with normalization options.

**Parameters:**
- `wav` (ndarray): Input waveform
- `dtype` (dtype): Output data type (typically `np.int16` or `np.float32`)
- `peak_norm` (bool): Apply peak normalization
- `loudness_norm` (bool): Apply loudness normalization
- `target_loudness` (float): Target loudness in dB (for loudness normalization)

**Returns:**
- `ndarray`: Post-processed waveform

**Sources:** [nnsvs/svs.py:585-617]()

### End-to-End Synthesis

#### `svs(labels, ...)`

Performs complete end-to-end synthesis from HTS labels to waveform.

**Key Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `labels` | HTSLabelFile | (required) | Input HTS labels |
| `vocoder_type` | str | `"world"` | Vocoder type |
| `post_filter_type` | str | `"gv"` | Post-filter type |
| `trajectory_smoothing` | bool | `True` | Enable trajectory smoothing |
| `trajectory_smoothing_cutoff` | int | `50` | Cutoff for spectral features (Hz) |
| `trajectory_smoothing_cutoff_f0` | int | `20` | Cutoff for F0 (Hz) |
| `vuv_threshold` | float | `0.5` | V/UV threshold |
| `style_shift` | int | `0` | Pitch shift in semitones |
| `force_fix_vuv` | bool | `False` | Force V/UV correction |
| `fill_silence_to_rest` | bool | `False` | Fill silence to rest |
| `dtype` | np.dtype | `np.int16` | Output waveform data type |
| `peak_norm` | bool | `False` | Peak normalization |
| `loudness_norm` | bool | `False` | Loudness normalization |
| `target_loudness` | float | `-20` | Target loudness (dB) |
| `segmented_synthesis` | bool | `False` | Use segmented synthesis |

**Returns:**
- `tuple`: (waveform, sample_rate)

**F0 Shift Mechanism:**
The `style_shift` parameter shifts pitch in two stages:
1. Pre-shift: Applied to input features before acoustic model (`f0_shift_in_cent=style_shift * 100`)
2. Post-shift: Applied to output features after acoustic model (`f0_shift_in_cent=-style_shift * 100`)

This ensures the acoustic model sees shifted pitch context while producing the correct output pitch.

**Segmented Synthesis:**
When `segmented_synthesis=True`, long sequences are split into segments based on silence/phrase boundaries, synthesized separately, and concatenated. This is experimental and not well-tested.

**Sources:** [nnsvs/svs.py:619-746]()

---

## Synthesis Method Call Flow

```mermaid
graph TB
    svs_start["svs(labels, ...)"]
    
    timing["predict_timing(labels)"]
    timelag["predict_timelag(labels)"]
    duration["predict_duration(labels)"]
    postdur["postprocess_duration(labels, durations, lag)"]
    
    segment_check{"segmented_synthesis?"}
    segment["segment_labels()"]
    
    loop_start["For each segment"]
    
    acoustic["predict_acoustic(duration_labels, f0_shift=style_shift*100)"]
    postac["postprocess_acoustic(features, f0_shift=-style_shift*100, post_filter_type, ...)"]
    
    waveform["predict_waveform(multistream_features, vocoder_type, ...)"]
    
    concat["Concatenate segments"]
    
    postwav["postprocess_waveform(wav, dtype, peak_norm, loudness_norm, ...)"]
    
    return["Return (wav, sample_rate)"]
    
    svs_start --> timing
    timing --> timelag
    timelag --> duration
    duration --> postdur
    postdur --> segment_check
    
    segment_check -->|Yes| segment
    segment_check -->|No| loop_start
    segment --> loop_start
    
    loop_start --> acoustic
    acoustic --> postac
    postac --> waveform
    waveform --> concat
    concat --> postwav
    postwav --> return
```

**Sources:** [nnsvs/svs.py:619-746]()

---

## Device Management

### `set_device(device)`

Moves all loaded models to the specified device.

**Parameters:**
- `device` (str): `"cpu"` or `"cuda"` (or specific CUDA device like `"cuda:0"`)

**Affected Models:**
- Timelag model
- Duration model
- Acoustic model
- Post-filter model (if loaded)
- Vocoder model (if loaded)

**Sources:** [nnsvs/svs.py:304-316]()

---

## Configuration Access

### Instance Attributes

After initialization, the `SPSVS` instance provides access to loaded configurations:

| Attribute | Type | Description |
|-----------|------|-------------|
| `config` | OmegaConf | Global configuration from `config.yaml` |
| `timelag_config` | OmegaConf | Timelag model configuration |
| `duration_config` | OmegaConf | Duration model configuration |
| `acoustic_config` | OmegaConf | Acoustic model configuration |
| `postfilter_config` | OmegaConf or None | Post-filter configuration (if loaded) |
| `vocoder_config` | OmegaConf or None | Vocoder configuration (if loaded) |
| `feature_type` | str | Feature type (`"world"` or `"melf0"`) |
| `sample_rate` | int | Audio sampling rate |
| `binary_dict` | dict | Binary question dictionary from HED file |
| `numeric_dict` | dict | Numeric question dictionary from HED file |
| `pitch_idx` | int | Index of pitch feature |
| `pitch_indices` | list | Indices of all pitch-related features |

**Sources:** [nnsvs/svs.py:112-241]()

### String Representation

The `__repr__()` method provides a JSON-formatted summary of all loaded models and their configurations:

```python
print(engine)  # Shows model architectures and sampling rate
```

**Sources:** [nnsvs/svs.py:243-302]()

---

## Usage Examples

### Basic Synthesis

```python
from nnmnkwii.io import hts
from nnsvs.svs import SPSVS
import pysinsy

# Load packed model
engine = SPSVS("path/to/packed_model")

# Convert MusicXML to HTS labels
contexts = pysinsy.extract_fullcontext("song.musicxml")
labels = hts.HTSLabelFile.create_from_contexts(contexts)

# Synthesize
wav, sr = engine.svs(labels)
```

**Sources:** [nnsvs/svs.py:73-100](), [tests/test_svs.py:13-26]()

### With Vocoder Selection

```python
# Use WORLD vocoder
wav, sr = engine.svs(labels, vocoder_type="world")

# Use neural vocoder (uSFGAN/PWG)
wav, sr = engine.svs(labels, vocoder_type="usfgan")

# Auto-select based on feature type
wav, sr = engine.svs(labels, vocoder_type="auto")
```

**Sources:** [nnsvs/svs.py:103-109](), [tests/test_svs.py:11-26]()

### Granular Control

```python
# Step-by-step synthesis
duration_labels = engine.predict_timing(labels)
acoustic_features = engine.predict_acoustic(duration_labels)
multistream_features = engine.postprocess_acoustic(
    duration_labels, acoustic_features,
    post_filter_type="gv",
    trajectory_smoothing=True
)
wav = engine.predict_waveform(multistream_features, vocoder_type="world")
wav = engine.postprocess_waveform(wav, peak_norm=True)
```

**Sources:** [nnsvs/svs.py:318-617]()

### Pitch Shifting

```python
# Shift pitch up by 2 semitones
wav, sr = engine.svs(labels, style_shift=2)

# Shift pitch down by 3 semitones
wav, sr = engine.svs(labels, style_shift=-3)
```

**Sources:** [nnsvs/svs.py:628-720]()

### Device Switching

```python
# Initialize on CPU
engine = SPSVS("path/to/model", device="cpu")

# Switch to GPU
engine.set_device("cuda:0")
wav, sr = engine.svs(labels)

# Switch back to CPU
engine.set_device("cpu")
```

**Sources:** [nnsvs/svs.py:304-316]()

---

## Integration with Pretrained Models

The `SPSVS` class integrates with the pretrained model system for easy model retrieval:

```python
from nnsvs.pretrained import retrieve_pretrained_model, create_svs_engine
from nnsvs.svs import SPSVS

# Manual retrieval
model_dir = retrieve_pretrained_model("r9y9/yoko_latest")
engine = SPSVS(model_dir)

# Or use create_svs_engine for automatic instantiation
engine = create_svs_engine("r9y9/yoko_latest", device="cuda")
```

The pretrained model registry uses the `_target_` specification to determine which class to instantiate (`SPSVS` or `NEUTRINO`).

**Sources:** [nnsvs/pretrained/__init__.py:14-54](), [tests/test_svs.py:14]()

---

## Relationship to Other Components

```mermaid
graph TB
    subgraph "Input Processing"
        XML["MusicXML/UST"]
        Pysinsy["pysinsy/utaupy"]
        Labels["HTS Labels"]
    end
    
    subgraph "SPSVS Class"
        Init["__init__()<br/>Load models"]
        PackedModel["Packed Model Directory"]
        
        Timing["predict_timing()"]
        Acoustic["predict_acoustic()"]
        Waveform["predict_waveform()"]
        SVS["svs()"]
    end
    
    subgraph "Core Functions (nnsvs.gen)"
        GenTimelag["predict_timelag()"]
        GenDuration["predict_duration()"]
        GenAcoustic["predict_acoustic()"]
        GenWaveform["predict_waveform()"]
        PostAc["postprocess_acoustic()"]
    end
    
    subgraph "Models"
        TLModel["Timelag Model"]
        DurModel["Duration Model"]
        AcModel["Acoustic Model"]
        PFModel["Post-filter (optional)"]
        VocModel["Vocoder (optional)"]
    end
    
    XML --> Pysinsy
    Pysinsy --> Labels
    
    PackedModel --> Init
    Init --> TLModel
    Init --> DurModel
    Init --> AcModel
    Init --> PFModel
    Init --> VocModel
    
    Labels --> SVS
    SVS --> Timing
    Timing --> GenTimelag
    Timing --> GenDuration
    
    SVS --> Acoustic
    Acoustic --> GenAcoustic
    
    SVS --> Waveform
    Waveform --> GenWaveform
    
    GenTimelag --> TLModel
    GenDuration --> DurModel
    GenAcoustic --> AcModel
    PostAc --> PFModel
    GenWaveform --> VocModel
    
    SVS --> Output["Waveform + SR"]
```

**Related Components:**
- **[Generation Pipeline](#5.1)**: Low-level functions wrapped by SPSVS methods
- **[NEUTRINO Compatibility](#5.3)**: Extended SPSVS class with NEUTRINO interface
- **[Model Packaging](#6.3)**: Creates the packed model directory structure that SPSVS loads
- **[Pretrained Models](#5.5)**: Registry and retrieval system for SPSVS models

**Sources:** [nnsvs/svs.py:1-746](), [nnsvs/gen.py](), [docs/recipes.rst:319-390]()

---

# Page: NEUTRINO Compatibility

# NEUTRINO Compatibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [neutrino_compat/README.md](neutrino_compat/README.md)
- [neutrino_compat/server.py](neutrino_compat/server.py)
- [nnsvs/pretrained/__init__.py](nnsvs/pretrained/__init__.py)
- [nnsvs/svs.py](nnsvs/svs.py)
- [tests/test_svs.py](tests/test_svs.py)

</details>



This page documents NNSVS's compatibility layer for the NEUTRINO singing voice synthesis system. NEUTRINO is an existing SVS framework developed by SHACHI that uses WORLD vocoder features and provides specific tools for Japanese singing synthesis. NNSVS provides the `NEUTRINO` class and a FastAPI server to enable NNSVS models to be used as drop-in replacements for NEUTRINO models with existing NEUTRINO-compatible tools.

For general SVS inference using NNSVS's native interface, see [SPSVS Interface](#5.2). For the REST API server details, see [FastAPI Server](#5.4).

## Overview

The NEUTRINO compatibility layer consists of two main components:

1. **NEUTRINO Class**: A Python interface extending `SPSVS` with NEUTRINO-specific methods and feature formats
2. **FastAPI Server**: A REST API that mimics NEUTRINO's command-line tools, enabling integration with GUI applications like Tyouseisientool

```mermaid
graph TB
    subgraph "NEUTRINO Ecosystem"
        MusicXML["MusicXML Score"]
        Tools["NEUTRINO Tools<br/>(musicXMLtoLabel, WORLD, NSF)"]
        GUI["Tyouseisientool<br/>(GUI Editor)"]
    end
    
    subgraph "NNSVS Compatibility Layer"
        NeutrinoClass["NEUTRINO Class<br/>nnsvs.svs.NEUTRINO"]
        FastAPIServer["FastAPI Server<br/>neutrino_compat/server.py"]
        BinScripts["CLI Scripts<br/>NEUTRINO.py, NSF.py"]
    end
    
    subgraph "NNSVS Core"
        SPSVSClass["SPSVS Class<br/>Base inference engine"]
        PackedModel["Packed Model<br/>WORLD features required"]
    end
    
    subgraph "Output Formats"
        BinFiles[".bin files<br/>(f0+mgc+bap packed)"]
        RawFiles[".f0, .mgc, .bap<br/>(separate streams)"]
        WavFiles[".wav/.raw<br/>(synthesized audio)"]
    end
    
    MusicXML --> NeutrinoClass
    GUI --> FastAPIServer
    Tools --> BinScripts
    
    BinScripts --> FastAPIServer
    FastAPIServer --> NeutrinoClass
    NeutrinoClass --> SPSVSClass
    SPSVSClass --> PackedModel
    
    NeutrinoClass --> BinFiles
    NeutrinoClass --> RawFiles
    NeutrinoClass --> WavFiles
    
    style NeutrinoClass fill:#e1f5ff
    style FastAPIServer fill:#ffe1f5
```

**Sources:** [nnsvs/svs.py:756-983](), [neutrino_compat/server.py:1-315](), [neutrino_compat/README.md:1-57]()

## The NEUTRINO Class

The `NEUTRINO` class inherits from `SPSVS` and enforces WORLD feature compatibility while providing NEUTRINO-specific methods.

### Class Initialization

The `NEUTRINO` class validates that models use WORLD features and the WORLD codec:

| Validation | Requirement | Warning if Missing |
|------------|-------------|-------------------|
| Feature Type | Must be `"world"` | RuntimeError raised |
| WORLD Codec | `use_world_codec=True` recommended | Warning logged |
| MGC Coefficient | 0-th coefficient should be negative | Warning logged |

[nnsvs/svs.py:765-775]()

```python
# Example instantiation
from nnsvs.svs import NEUTRINO

engine = NEUTRINO(
    model_dir="path/to/packed_model",
    device="cuda",  # or "cpu"
    verbose=100
)
```

**Sources:** [nnsvs/svs.py:756-775]()

### Key Methods

```mermaid
graph LR
    subgraph "Input Processing"
        musicxml2label["musicxml2label()<br/>classmethod<br/>MusicXML → labels"]
    end
    
    subgraph "Phrase Management"
        get_num_phrases["get_num_phrases()<br/>Count phrases"]
        get_phraselist["get_phraselist()<br/>Generate phrase list"]
    end
    
    subgraph "Synthesis Pipeline"
        predict_acoustic["predict_acoustic()<br/>Labels → F0/MGC/BAP"]
        predict_waveform["predict_waveform()<br/>F0/MGC/BAP → WAV"]
    end
    
    musicxml2label --> predict_acoustic
    get_num_phrases --> get_phraselist
    get_phraselist --> predict_acoustic
    predict_acoustic --> predict_waveform
    
    style predict_acoustic fill:#e1f5ff
    style predict_waveform fill:#ffe1f5
```

**Sources:** [nnsvs/svs.py:776-983]()

## Key Differences from SPSVS

The `NEUTRINO` class differs from its parent `SPSVS` in several ways:

| Aspect | SPSVS | NEUTRINO |
|--------|-------|----------|
| Feature Format | Multi-stream tuple `(mgc, lf0, vuv, bap)` | Separate arrays `(f0, mgc, bap)` |
| F0 Representation | Log F0 (lf0) | Linear F0 (Hz) |
| Phrase Handling | Full utterance | Phrase-by-phrase synthesis |
| Input Conversion | External (pysinsy/utaupy) | Built-in `musicxml2label()` |
| Primary Use Case | Python API | Command-line/REST API compatibility |

**Sources:** [nnsvs/svs.py:817-917]()

## MusicXML Conversion

The `musicxml2label()` class method converts MusicXML scores to HTS labels:

```mermaid
graph LR
    MusicXML["MusicXML File"] --> pysinsy["pysinsy.extract_fullcontext()"]
    pysinsy --> contexts["Sinsy Contexts"]
    contexts --> create["HTSLabelFile.create_from_contexts()"]
    create --> full["Full Labels<br/>(linguistic + timing)"]
    full --> full_to_mono["full_to_mono()"]
    full_to_mono --> mono["Mono Labels<br/>(phoneme level)"]
    
    style pysinsy fill:#e1f5ff
    style full_to_mono fill:#ffe1f5
```

[nnsvs/svs.py:776-789]()

```python
# Example usage
from nnsvs.svs import NEUTRINO

full_labels, mono_labels = NEUTRINO.musicxml2label("score.musicxml")
# full_labels: HTS labels with full context
# mono_labels: Simplified mono-phone labels
```

**Sources:** [nnsvs/svs.py:776-789](), [tests/test_svs.py:61-83]()

## Phrase-based Synthesis

NEUTRINO supports phrase-level synthesis, which is essential for compatibility with NEUTRINO tools:

### Phrase Detection

```mermaid
graph TB
    labels["HTS Labels"] --> label2phrases["label2phrases()<br/>Detect phrase boundaries"]
    label2phrases --> phrases["List of Phrase Labels"]
    
    labels --> get_num_phrases["get_num_phrases()"]
    get_num_phrases --> count["Phrase Count"]
    
    labels --> timing["Timing Labels<br/>(predicted or provided)"]
    labels --> get_note_indices["get_note_indices()"]
    get_note_indices --> note_idx["Note Indices"]
    
    timing --> label2phrases_str["label2phrases_str()"]
    note_idx --> label2phrases_str
    label2phrases_str --> phraselist["Phrase List String<br/>(NEUTRINO format)"]
    
    style label2phrases fill:#e1f5ff
    style label2phrases_str fill:#ffe1f5
```

**Sources:** [nnsvs/svs.py:791-815](), [nnsvs/io/hts.py]()

### Phrase-based Prediction

The `predict_acoustic()` method accepts a `phrase_num` parameter to synthesize individual phrases:

[nnsvs/svs.py:817-917]()

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `full_labels` | HTSLabelFile | required | Full context labels |
| `timing_labels` | HTSLabelFile | None | Pre-computed timing (optional) |
| `style_shift` | int | 0 | Pitch shift in semitones |
| `phrase_num` | int | -1 | Phrase index (-1 = all phrases) |
| `trajectory_smoothing` | bool | True | Apply trajectory smoothing |
| `vuv_threshold` | float | 0.5 | V/UV decision threshold |

```python
# Synthesize specific phrase
engine = NEUTRINO("model_dir")
full_labels, _ = engine.musicxml2label("score.musicxml")

# Get phrase count
num_phrases = engine.get_num_phrases(full_labels)

# Synthesize phrase 1 only
f0, mgc, bap = engine.predict_acoustic(
    full_labels,
    phrase_num=1
)
```

**Sources:** [nnsvs/svs.py:817-917](), [tests/test_svs.py:85-104]()

## Feature Format and Output

### NEUTRINO Feature Format

NEUTRINO uses WORLD vocoder features in a specific format:

```mermaid
graph LR
    subgraph "NNSVS Internal Format"
        mgc_in["MGC<br/>(mel-cepstrum)"]
        lf0_in["LF0<br/>(log F0)"]
        vuv_in["VUV<br/>(voiced/unvoiced)"]
        bap_in["BAP<br/>(band aperiodicity)"]
    end
    
    subgraph "Conversion Process"
        exp["np.exp(lf0) → f0"]
        threshold["vuv < threshold → f0=0"]
        contiguous["ascontiguousarray()"]
        dtype["astype(np.float64)"]
    end
    
    subgraph "NEUTRINO Output Format"
        f0_out["F0<br/>(linear Hz, float64)"]
        mgc_out["MGC<br/>(60 dim, float64)"]
        bap_out["BAP<br/>(num_aperiodicities, float64)"]
    end
    
    lf0_in --> exp
    vuv_in --> threshold
    exp --> threshold
    threshold --> contiguous
    contiguous --> dtype
    dtype --> f0_out
    
    mgc_in --> mgc_out
    bap_in --> bap_out
    
    style exp fill:#e1f5ff
    style contiguous fill:#ffe1f5
```

[nnsvs/svs.py:892-916]()

### File Output Formats

The NEUTRINO interface produces multiple file formats:

| Extension | Content | Shape | dtype | Purpose |
|-----------|---------|-------|-------|---------|
| `.f0` | F0 trajectory | `(T, 1)` | float64 | Fundamental frequency |
| `.mgc` | Mel-cepstrum | `(T, 60)` | float64 | Spectral envelope |
| `.bap` | Band aperiodicity | `(T, n_bap)` | float64 | Aperiodicity |
| `.bin` | Packed features | `(T, 1+60+n_bap)` | float64 | All features concatenated |
| `.wav` | Waveform | `(samples,)` | int16 | Audio output |
| `.raw` | Raw waveform | `(samples,)` | int16 | Binary audio data |

**Sources:** [neutrino_compat/server.py:238-261](), [neutrino_compat/server.py:264-314]()

## FastAPI Server

The FastAPI server provides REST endpoints that mimic NEUTRINO's tool chain, enabling integration with existing NEUTRINO-compatible applications.

### Server Architecture

```mermaid
graph TB
    subgraph "Client (Tyouseisientool)"
        Upload["File Upload<br/>MusicXML/UST/Labels"]
        Request["HTTP Requests"]
    end
    
    subgraph "FastAPI Endpoints"
        upload_musicxml["/score/musicxml/upload<br/>POST"]
        upload_ust["/score/ust/upload<br/>POST"]
        upload_full["/score/full/upload<br/>POST"]
        upload_timing["/score/timing/upload<br/>POST"]
        
        run_timing["/run/timing<br/>GET"]
        run_phrases["/run/phrases<br/>GET"]
        run_acoustic["/run/acoustic<br/>GET"]
        run_vocoder["/run/vocoder<br/>GET"]
        
        model_list["/models/list<br/>GET"]
        model_info["/models/{model_id}<br/>GET"]
    end
    
    subgraph "Backend Processing"
        instantiate["_instantiate_model()<br/>Lazy model loading"]
        neutrino_engine["NEUTRINO Instance<br/>Per-model singleton"]
        file_storage["File System<br/>./score, ./output"]
    end
    
    subgraph "Output"
        StreamingResponse["StreamingResponse<br/>.bin/.raw files"]
    end
    
    Upload --> upload_musicxml
    Upload --> upload_ust
    Request --> run_timing
    Request --> run_acoustic
    Request --> run_vocoder
    
    upload_musicxml --> file_storage
    upload_ust --> file_storage
    
    run_timing --> instantiate
    run_acoustic --> instantiate
    run_vocoder --> instantiate
    
    instantiate --> neutrino_engine
    neutrino_engine --> file_storage
    file_storage --> StreamingResponse
    
    style instantiate fill:#e1f5ff
    style StreamingResponse fill:#ffe1f5
```

**Sources:** [neutrino_compat/server.py:1-315]()

### API Endpoints

#### Model Management

[neutrino_compat/server.py:78-118]()

| Endpoint | Method | Parameters | Response | Description |
|----------|--------|------------|----------|-------------|
| `/models/list` | GET | - | `{"model_ids": [...]}` | List available models |
| `/models/{model_id}` | GET | `model_id` | Model config + repr | Get model information |
| `/models/create` | POST | file, `model_id` | `{"filename": ...}` | Upload model tar.gz |

#### Score Upload

[neutrino_compat/server.py:120-172]()

| Endpoint | Method | Parameters | Output Files | Description |
|----------|--------|------------|--------------|-------------|
| `/score/musicxml/upload` | POST | musicxml file | full.lab, mono.lab | Convert MusicXML to labels |
| `/score/ust/upload` | POST | ust file, `model_id` | full.lab | Convert UST to labels |
| `/score/full/upload` | POST | full_lab file | full.lab | Upload full labels directly |
| `/score/timing/upload` | POST | timing_lab file | timing.lab | Upload timing labels |

#### Synthesis Pipeline

[neutrino_compat/server.py:174-314]()

```mermaid
sequenceDiagram
    participant Client
    participant Server
    participant NEUTRINO
    participant FileSystem
    
    Client->>Server: POST /score/musicxml/upload
    Server->>FileSystem: Save MusicXML
    Server->>NEUTRINO: musicxml2label()
    NEUTRINO-->>Server: full_labels, mono_labels
    Server->>FileSystem: Save .lab files
    Server-->>Client: {"filename": "score.xml"}
    
    Client->>Server: GET /run/timing?name=score&model_id=model1
    Server->>NEUTRINO: predict_timing()
    NEUTRINO-->>Server: timing_labels
    Server->>FileSystem: Save timing.lab
    Server-->>Client: {"timing": "..."}
    
    Client->>Server: GET /run/phrases?name=score&model_id=model1
    Server->>NEUTRINO: get_phraselist()
    NEUTRINO-->>Server: phraselist
    Server->>FileSystem: Save phraselist.txt
    Server-->>Client: {"phraselist": "...", "num_phrases": N}
    
    Client->>Server: GET /run/acoustic?name=score&model_id=model1&phrase_num=1
    Server->>NEUTRINO: predict_acoustic()
    NEUTRINO-->>Server: f0, mgc, bap
    Server->>FileSystem: Save .f0, .mgc, .bap, .bin
    Server-->>Client: StreamingResponse(.bin)
    
    Client->>Server: GET /run/vocoder?name=score&model_id=model1&phrase_num=1
    Server->>FileSystem: Load .f0, .mgc, .bap
    Server->>NEUTRINO: predict_waveform()
    NEUTRINO-->>Server: wav
    Server->>FileSystem: Save .wav, .raw
    Server-->>Client: StreamingResponse(.raw)
```

**Sources:** [neutrino_compat/server.py:174-314]()

### File System Organization

The server organizes files in a specific directory structure:

```
neutrino_compat/
├── score/
│   ├── musicxml/          # Uploaded MusicXML files
│   ├── ust/              # Uploaded UST files
│   └── label/
│       ├── full/         # Full-context labels
│       ├── mono/         # Mono-phone labels
│       └── timing/       # Timing-modified labels
├── output/
│   └── {model_id}/       # Per-model outputs
│       ├── {name}.f0
│       ├── {name}.mgc
│       ├── {name}.bap
│       ├── {name}.bin    # Packed features
│       ├── {name}_syn.wav
│       └── {name}_nsf.wav
└── model/
    └── {model_id}/       # Packed models
        ├── config.yaml
        ├── *.pth
        └── *.npy
```

**Sources:** [neutrino_compat/server.py:23-43]()

## Integration with Tyouseisientool

Tyouseisientool is a Windows GUI application for editing NEUTRINO-based singing synthesis. NNSVS provides compatibility through CLI scripts and the FastAPI server.

### Setup Process

```mermaid
graph TB
    subgraph "Prerequisites"
        FastAPI["uvicorn server:app<br/>--port 8002"]
        NeutrinoTools["NEUTRINO Tools<br/>musicXMLtoLabel.exe<br/>WORLD.exe<br/>NSF.exe"]
        Python["Embedded Python<br/>python-3.8.10-embed-amd64"]
    end
    
    subgraph "Configuration"
        PathSetting["NEUTRINOフォルダのパス<br/>→ neutrino_compat/"]
        RenderSettings["Rendering Settings"]
    end
    
    subgraph "Rendering Commands"
        NeutrinoPy["NEUTRINO.py<br/>--use_api<br/>--url http://localhost:8002"]
        NSFPy["NSF.py<br/>--use_api<br/>--url http://localhost:8002"]
    end
    
    subgraph "Model Deployment"
        PackedModels["Packed Models<br/>→ model/{モデル名}/"]
    end
    
    FastAPI --> RenderSettings
    NeutrinoTools --> PathSetting
    Python --> RenderSettings
    
    PathSetting --> RenderSettings
    RenderSettings --> NeutrinoPy
    RenderSettings --> NSFPy
    
    PackedModels --> FastAPI
    
    style FastAPI fill:#e1f5ff
    style NeutrinoPy fill:#ffe1f5
```

**Sources:** [neutrino_compat/README.md:17-56]()

### Command Configuration

For NEUTRINO timing and acoustic prediction:
```bash
python-3.8.10-embed-amd64\python.exe bin\NEUTRINO.py %FullLabel% %TimingLabel% %F0% %Mgc% %Bap% %ModelDir% -i %PhraseList% -p %PhraseNum% --use_api --url http://localhost:8002
```

For vocoder (waveform synthesis):
```bash
python-3.8.10-embed-amd64\python.exe bin\NSF.py %F0% %Mgc% %Bap% %ModelDir% %Wave% --use_api --url http://localhost:8002
```

**Sources:** [neutrino_compat/README.md:43-52]()

## Usage Examples

### Basic NEUTRINO Workflow

```python
from nnsvs.svs import NEUTRINO

# Initialize engine
engine = NEUTRINO(
    model_dir="path/to/packed_model",
    device="cuda",
    verbose=100
)

# Convert MusicXML to labels
full_labels, mono_labels = engine.musicxml2label("input.musicxml")

# Get phrase information
num_phrases = engine.get_num_phrases(full_labels)
print(f"Number of phrases: {num_phrases}")

# Predict timing
timing_labels = engine.predict_timing(full_labels)

# Generate phraselist
phraselist = engine.get_phraselist(full_labels, timing_labels)
print(phraselist)

# Predict acoustic features (all phrases)
f0, mgc, bap = engine.predict_acoustic(
    full_labels,
    timing_labels=timing_labels,
    style_shift=0  # semitones
)

# Synthesize waveform
wav = engine.predict_waveform(
    f0, mgc, bap,
    vocoder_type="world",
    loudness_norm=True,
    target_loudness=-20
)
```

**Sources:** [tests/test_svs.py:61-83]()

### Phrase-by-Phrase Synthesis

```python
# Synthesize each phrase individually
for phrase_num in range(num_phrases):
    f0, mgc, bap = engine.predict_acoustic(
        full_labels,
        timing_labels=timing_labels,
        phrase_num=phrase_num
    )
    
    wav = engine.predict_waveform(f0, mgc, bap)
    
    # Save individual phrase
    wavfile.write(
        f"phrase_{phrase_num}.wav",
        engine.sample_rate,
        wav
    )
```

**Sources:** [tests/test_svs.py:85-104](), [neutrino_compat/server.py:223-261]()

### Server Deployment

```python
# Start the FastAPI server
# uvicorn neutrino_compat.server:app --port 8002 --host 0.0.0.0

# The server automatically:
# 1. Loads models on-demand (lazy loading)
# 2. Caches model instances per model_id
# 3. Cleans up GPU memory after synthesis
# 4. Streams large binary outputs

# Model instances are cached in _models dict
# _models = {model_id: NEUTRINO_instance, ...}
```

**Sources:** [neutrino_compat/server.py:47-66](), [neutrino_compat/README.md:21-36]()

## Limitations and Considerations

### Feature Type Requirement

NEUTRINO compatibility **requires** WORLD-based models:

- `feature_type: "world"` must be set in `config.yaml`
- `use_world_codec: true` should be enabled for full compatibility
- Mel-spectrogram models (`feature_type: "melf0"`) are not supported

[nnsvs/svs.py:768-775]()

### MGC Coefficient Convention

NEUTRINO expects the 0-th MGC coefficient to be negative (WORLD convention). If your model produces positive values, you may have trained with an older version of NNSVS:

```python
# The NEUTRINO class checks this
if mgc[:, 0].mean() > 0:
    logger.warning("MGC 0-th coefficient is positive.")
```

[nnsvs/svs.py:906-909]()

### Timing Labels

The `predict_acoustic()` method can work with or without pre-computed timing labels:

- **With timing_labels**: Uses provided timings (faster, allows manual editing)
- **Without timing_labels**: Runs timing prediction internally (slower, fully automatic)

[nnsvs/svs.py:848-857]()

**Sources:** [nnsvs/svs.py:756-983](), [neutrino_compat/server.py:1-315](), [tests/test_svs.py:61-104](), [neutrino_compat/README.md:1-57]()

---

# Page: FastAPI Server

# FastAPI Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [neutrino_compat/README.md](neutrino_compat/README.md)
- [neutrino_compat/server.py](neutrino_compat/server.py)
- [nnsvs/pretrained/__init__.py](nnsvs/pretrained/__init__.py)
- [nnsvs/svs.py](nnsvs/svs.py)
- [tests/test_svs.py](tests/test_svs.py)

</details>



The FastAPI server provides a REST API interface for singing voice synthesis using NNSVS models, designed for compatibility with the NEUTRINO ecosystem. It enables integration with external tools such as Tyouseisientool by exposing endpoints for score upload, timing prediction, acoustic feature generation, and waveform synthesis.

For information about the underlying NEUTRINO inference class used by the server, see [NEUTRINO Compatibility](#5.3). For general synthesis pipeline information, see [Generation Pipeline](#5.1).

## Purpose and Architecture

The FastAPI server ([neutrino_compat/server.py:1-315]()) wraps the `NEUTRINO` class to provide HTTP endpoints for the complete SVS pipeline. The server follows a file-based communication pattern where scores are uploaded to specific directories, processed through various stages, and outputs are returned as streaming binary responses.

```mermaid
graph TB
    subgraph "Client Layer"
        Tyouseisientool["Tyouseisientool<br/>Windows GUI Tool"]
        HTTPClient["HTTP Client<br/>API Consumer"]
    end
    
    subgraph "FastAPI Server<br/>neutrino_compat/server.py"
        FastAPI["FastAPI<br/>app instance"]
        HealthCheck["/healthcheck"]
        ModelRoutes["/models/*<br/>list, info, create"]
        ScoreRoutes["/score/*<br/>upload endpoints"]
        RunRoutes["/run/*<br/>synthesis endpoints"]
    end
    
    subgraph "Core SVS Engine"
        NEUTRINO["NEUTRINO class<br/>nnsvs.svs:NEUTRINO"]
        InstantiateModel["_instantiate_model()<br/>model caching"]
        ModelCache["_models dict<br/>global cache"]
    end
    
    subgraph "File System"
        ScoreDir["./score/<br/>SCORE_DIR"]
        OutputDir["./output/<br/>OUTPUT_DIR"]
        ModelDir["./model/<br/>MODEL_DIR"]
        MusicXMLDir["musicxml/"]
        FullLabDir["label/full/"]
        MonoLabDir["label/mono/"]
        TimingLabDir["label/timing/"]
        USTDir["ust/"]
    end
    
    Tyouseisientool -->|"HTTP POST/GET"| FastAPI
    HTTPClient -->|"HTTP POST/GET"| FastAPI
    
    FastAPI --> HealthCheck
    FastAPI --> ModelRoutes
    FastAPI --> ScoreRoutes
    FastAPI --> RunRoutes
    
    ModelRoutes --> InstantiateModel
    RunRoutes --> InstantiateModel
    InstantiateModel --> ModelCache
    InstantiateModel --> NEUTRINO
    
    ScoreRoutes --> ScoreDir
    ModelRoutes --> ModelDir
    RunRoutes --> OutputDir
    
    ScoreDir --> MusicXMLDir
    ScoreDir --> FullLabDir
    ScoreDir --> MonoLabDir
    ScoreDir --> TimingLabDir
    ScoreDir --> USTDir
    
    NEUTRINO -->|"predict_timing"| TimingLabDir
    NEUTRINO -->|"predict_acoustic"| OutputDir
    NEUTRINO -->|"predict_waveform"| OutputDir
```

**Sources:** [neutrino_compat/server.py:1-315](), [nnsvs/svs.py:756-983]()

## Directory Structure

The server uses a predefined directory structure for organizing input scores and output features:

| Directory Path | Variable | Purpose |
|---------------|----------|---------|
| `./score/` | `SCORE_DIR` | Root directory for all score files |
| `./score/musicxml/` | `MUSICXML_DIR` | MusicXML input files |
| `./score/label/full/` | `FULL_LAB_DIR` | Full-context HTS labels |
| `./score/label/mono/` | `MONO_LAB_DIR` | Monophone HTS labels |
| `./score/label/timing/` | `TIMING_LAB_DIR` | Duration-modified timing labels |
| `./score/ust/` | `UST_DIR` | UTAU sequence text files |
| `./output/` | `OUTPUT_DIR` | Generated acoustic features and waveforms |
| `./model/` | `MODEL_DIR` | Packed model directories |

All directories are created at server startup ([neutrino_compat/server.py:33-43]()).

**Sources:** [neutrino_compat/server.py:23-43]()

## API Endpoints

The server exposes the following REST endpoints:

### System Endpoints

| Method | Route | Function | Description |
|--------|-------|----------|-------------|
| GET | `/` | `docs_redirect` | Redirect to Swagger documentation |
| GET | `/healthcheck` | `perform_healthcheck` | Health check endpoint |

### Model Management Endpoints

| Method | Route | Function | Description |
|--------|-------|----------|-------------|
| GET | `/models/list` | `model_list` | List available model IDs |
| GET | `/models/{model_id}` | `model_info` | Get model configuration and representation |
| POST | `/models/create` | `create_model` | Upload and extract model tar.gz archive |

### Score Upload Endpoints

| Method | Route | Function | Description |
|--------|-------|----------|-------------|
| POST | `/score/full/upload` | `upload_full_lab` | Upload full-context label file |
| POST | `/score/timing/upload` | `upload_timing_lab` | Upload timing label file |
| POST | `/score/musicxml/upload` | `upload_musicxml` | Upload MusicXML and convert to labels |
| POST | `/score/ust/upload` | `upload_ust` | Upload UST file and convert to labels |

### Synthesis Endpoints

| Method | Route | Function | Description |
|--------|-------|----------|-------------|
| GET | `/run/timing` | `run_timing` | Predict timing (timelag + duration) |
| GET | `/run/phrases` | `run_phrases` | Get phrase list and phrase count |
| GET | `/run/acoustic` | `run_acoustic` | Predict acoustic features (f0, mgc, bap) |
| GET | `/run/vocoder` | `run_vocoder` | Generate waveform from features |

**Sources:** [neutrino_compat/server.py:68-315]()

## Request/Response Flow

The following diagram shows the complete request/response flow for the synthesis pipeline:

```mermaid
sequenceDiagram
    participant Client
    participant Server as "FastAPI Server"
    participant Cache as "_models cache"
    participant NEUTRINO as "NEUTRINO class"
    participant FS as "File System"
    
    Note over Client,FS: 1. Score Upload Phase
    Client->>Server: POST /score/musicxml/upload
    Server->>NEUTRINO: musicxml2label()
    NEUTRINO-->>Server: full_labels, mono_labels
    Server->>FS: Save to FULL_LAB_DIR
    Server->>FS: Save to MONO_LAB_DIR
    Server-->>Client: {"filename": "..."}
    
    Note over Client,FS: 2. Timing Prediction Phase
    Client->>Server: GET /run/timing?name=X&model_id=Y
    Server->>Cache: Check _models[model_id]
    alt model not cached
        Cache->>NEUTRINO: Instantiate NEUTRINO(model_dir)
        Cache->>Cache: Store in _models[model_id]
    end
    Server->>FS: Load FULL_LAB_DIR/X.lab
    Server->>NEUTRINO: predict_timing(full_labels)
    NEUTRINO-->>Server: timing_labels
    Server->>FS: Save to TIMING_LAB_DIR/X.lab
    Server-->>Client: {"timing": "..."}
    
    Note over Client,FS: 3. Acoustic Prediction Phase
    Client->>Server: GET /run/acoustic?name=X&model_id=Y&phrase_num=-1
    Server->>FS: Load FULL_LAB_DIR/X.lab
    Server->>FS: Load TIMING_LAB_DIR/X.lab
    Server->>NEUTRINO: predict_acoustic(full_labels, timing_labels)
    NEUTRINO-->>Server: f0, mgc, bap
    Server->>FS: Save OUTPUT_DIR/Y/X.f0
    Server->>FS: Save OUTPUT_DIR/Y/X.mgc
    Server->>FS: Save OUTPUT_DIR/Y/X.bap
    Server->>FS: Save OUTPUT_DIR/Y/X.bin (concatenated)
    Server-->>Client: StreamingResponse(X.bin)
    
    Note over Client,FS: 4. Vocoding Phase
    Client->>Server: GET /run/vocoder?name=X&model_id=Y&vocoder_type=world
    Server->>FS: Load OUTPUT_DIR/Y/X.f0
    Server->>FS: Load OUTPUT_DIR/Y/X.mgc
    Server->>FS: Load OUTPUT_DIR/Y/X.bap
    Server->>NEUTRINO: predict_waveform(f0, mgc, bap)
    NEUTRINO-->>Server: wav
    Server->>FS: Save OUTPUT_DIR/Y/X_syn.wav
    Server->>FS: Save OUTPUT_DIR/Y/X_syn.raw
    Server-->>Client: StreamingResponse(X_syn.raw)
```

**Sources:** [neutrino_compat/server.py:120-315]()

## Model Management

### Model Instantiation and Caching

The server uses a global dictionary `_models` to cache instantiated `NEUTRINO` models ([neutrino_compat/server.py:47]()). The `_instantiate_model` function ([neutrino_compat/server.py:50-60]()) implements lazy loading:

```mermaid
graph LR
    Request["API Request<br/>with model_id"]
    CheckCache["Check _models[model_id]"]
    LoadModel["Instantiate NEUTRINO<br/>MODEL_DIR/model_id"]
    StoreCache["Store in _models[model_id]"]
    Return["Return model instance"]
    
    Request --> CheckCache
    CheckCache -->|"exists"| Return
    CheckCache -->|"not found"| LoadModel
    LoadModel --> StoreCache
    StoreCache --> Return
```

The caching mechanism prevents redundant model loading across multiple requests, improving performance for repeated synthesis operations.

**Sources:** [neutrino_compat/server.py:47-66]()

### Model Upload and Extraction

The `/models/create` endpoint ([neutrino_compat/server.py:98-117]()) accepts tar.gz archives containing packed models:

1. Receives `UploadFile` with model archive and `model_id` string
2. Extracts to `MODEL_DIR / model_id`
3. Handles nested directory structure by moving contents to the target directory
4. Removes the temporary extracted directory

The expected archive structure should match the packed model format (see [Model Packaging](#6.3)).

**Sources:** [neutrino_compat/server.py:98-117]()

## Score Conversion

### MusicXML to Labels

The `/score/musicxml/upload` endpoint ([neutrino_compat/server.py:134-153]()) performs automatic conversion:

```mermaid
graph TB
    Upload["Upload MusicXML file"]
    Save["Save to MUSICXML_DIR"]
    Convert["NEUTRINO.musicxml2label()"]
    Pysinsy["pysinsy.extract_fullcontext()"]
    FullLabels["HTSLabelFile<br/>full-context"]
    MonoLabels["HTSLabelFile<br/>monophone"]
    SaveFull["Save to FULL_LAB_DIR"]
    SaveMono["Save to MONO_LAB_DIR"]
    
    Upload --> Save
    Save --> Convert
    Convert --> Pysinsy
    Pysinsy --> FullLabels
    FullLabels --> MonoLabels
    FullLabels --> SaveFull
    MonoLabels --> SaveMono
```

This uses the `NEUTRINO.musicxml2label` class method ([nnsvs/svs.py:776-789]()) which internally uses `pysinsy.extract_fullcontext` and `full_to_mono` conversion.

**Sources:** [neutrino_compat/server.py:134-153](), [nnsvs/svs.py:776-789]()

### UST to Labels

The `/score/ust/upload` endpoint ([neutrino_compat/server.py:156-171]()) converts UTAU files:

1. Receives UST file and `model_id` parameter
2. Loads `kana2phonemes.table` from the model directory
3. Uses `utaupy.utils.ust2hts` for conversion ([neutrino_compat/server.py:167-169]())
4. Saves resulting labels to `FULL_LAB_DIR`

**Sources:** [neutrino_compat/server.py:156-171]()

## Synthesis Endpoints

### Timing Prediction

The `/run/timing` endpoint ([neutrino_compat/server.py:174-192]()) executes the timing prediction stage:

| Parameter | Type | Description |
|-----------|------|-------------|
| `name` | str | Base filename (without extension) |
| `model_id` | str | Model identifier |

**Process:**
1. Load full labels from `FULL_LAB_DIR/{name}.lab`
2. Call `model.predict_timing(full_labels)` ([nnsvs/svs.py:398-412]())
3. Convert to monophone with `full_to_mono`
4. Save to `TIMING_LAB_DIR/{name}.lab`
5. Return timing labels as JSON

**Sources:** [neutrino_compat/server.py:174-192]()

### Phrase Information

The `/run/phrases` endpoint ([neutrino_compat/server.py:195-220]()) provides phrase segmentation information:

| Parameter | Type | Description |
|-----------|------|-------------|
| `name` | str | Base filename |
| `model_id` | str | Model identifier |

**Process:**
1. Load full and timing labels
2. Call `model.get_phraselist(full_labels, timing_labels)` ([nnsvs/svs.py:803-815]())
3. Call `model.get_num_phrases(full_labels)` ([nnsvs/svs.py:791-801]())
4. Save phraselist to `{name}-phraselist.txt`
5. Return JSON with `phraselist` and `num_phrases`

This enables phrase-by-phrase synthesis, useful for long songs or memory-constrained environments.

**Sources:** [neutrino_compat/server.py:195-220](), [nnsvs/svs.py:791-815]()

### Acoustic Feature Prediction

The `/run/acoustic` endpoint ([neutrino_compat/server.py:223-261]()) generates WORLD acoustic features:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `name` | str | - | Base filename |
| `model_id` | str | - | Model identifier |
| `phrase_num` | int | -1 | Phrase index (-1 for all) |

**Output Format:**

The endpoint saves features in three formats:
1. Individual files: `{name}.f0`, `{name}.mgc`, `{name}.bap`
2. Concatenated binary: `{name}.bin` (f0 + mgc + bap as float64)
3. Streaming response returns the `.bin` file

Feature dimensions:
- `f0`: (T, 1) - fundamental frequency
- `mgc`: (T, 60) - mel-cepstrum coefficients
- `bap`: (T, 5) - band-aperiodicity (depends on sample rate)

**Sources:** [neutrino_compat/server.py:223-261]()

### Waveform Generation

The `/run/vocoder` endpoint ([neutrino_compat/server.py:264-314]()) generates audio:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `name` | str | - | Base filename |
| `model_id` | str | - | Model identifier |
| `vocoder_type` | str | "world" | "world", "pwg", or "usfgan" |
| `phrase_num` | int | -1 | Phrase index |
| `loudness_norm` | bool | False | Apply loudness normalization |
| `dtype` | str | "int16" | Output data type |

**Process:**
1. Load `.f0`, `.mgc`, `.bap` files from `OUTPUT_DIR/{model_id}/`
2. Call `model.predict_waveform(f0, mgc, bap)` ([nnsvs/svs.py:918-966]())
3. Save waveform as `.wav` and `.raw` files
4. Return `.raw` file as streaming response

**Filename Suffixes:**
- WORLD vocoder: `_syn.wav`, `_syn.raw`
- Neural vocoder: `_nsf.wav`, `_nsf.raw`

**Sources:** [neutrino_compat/server.py:264-314]()

## Integration with Tyouseisientool

The server is designed for integration with Tyouseisientool, a Windows-based SVS tool. The integration architecture is documented in [neutrino_compat/README.md]().

### Server Setup

Start the server with:
```bash
uvicorn server:app --port 8002
```

For cross-machine access:
```bash
uvicorn server:app --port 8002 --host 0.0.0.0
```

### Tyouseisientool Configuration

The tool requires configuration of rendering commands that use the server's API:

**NEUTRINO Command:**
```
python-3.8.10-embed-amd64\python.exe bin\NEUTRINO.py %FullLabel% %TimingLabel% %F0% %Mgc% %Bap% %ModelDir% -i %PhraseList% -p %PhraseNum% --use_api --url http://localhost:8002
```

**NSF Command:**
```
python-3.8.10-embed-amd64\python.exe bin\NSF.py %F0% %Mgc% %Bap% %ModelDir% %Wave% --use_api --url http://localhost:8002
```

These commands act as thin clients that communicate with the FastAPI server endpoints.

**Sources:** [neutrino_compat/README.md:1-57]()

## Resource Management

### GPU Memory Cleanup

The server implements `_finalize()` ([neutrino_compat/server.py:63-65]()) to clear GPU cache after inference:

```python
def _finalize():
    if torch.cuda.is_available():
        torch.cuda.empty_cache()
```

This is called after timing, acoustic, and vocoder endpoints to prevent memory accumulation.

**Sources:** [neutrino_compat/server.py:63-65](), [neutrino_compat/server.py:190](), [neutrino_compat/server.py:243](), [neutrino_compat/server.py:297]()

### File-based Communication

The server uses file-based intermediate storage rather than in-memory state:

**Advantages:**
- Stateless server design
- Easy debugging and inspection of intermediate results
- Compatible with external tools that expect file paths
- Persistent results across server restarts

**Trade-offs:**
- Disk I/O overhead
- Manual cleanup required for old files
- No built-in concurrency control for file access

**Sources:** [neutrino_compat/server.py:23-43](), [neutrino_compat/server.py:120-314]()

## Testing

The server functionality is tested indirectly through SVS tests in [tests/test_svs.py](). Key test cases include:

- `test_neutrino()` ([tests/test_svs.py:61-82]()): Tests MusicXML conversion, timing prediction, acoustic prediction, and waveform generation
- `test_neutrino_phrase()` ([tests/test_svs.py:85-103]()): Tests phrase-based synthesis

These tests verify the underlying `NEUTRINO` class methods that the server endpoints wrap.

**Sources:** [tests/test_svs.py:61-103]()

---

# Page: Pretrained Models

# Pretrained Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [neutrino_compat/README.md](neutrino_compat/README.md)
- [neutrino_compat/server.py](neutrino_compat/server.py)
- [nnsvs/pretrained/__init__.py](nnsvs/pretrained/__init__.py)
- [nnsvs/svs.py](nnsvs/svs.py)
- [tests/test_svs.py](tests/test_svs.py)

</details>



This page documents the pretrained model system in NNSVS, which provides automated downloading, caching, and instantiation of pre-trained singing voice synthesis models. The system enables users to quickly start using NNSVS models without manual setup of model files and dependencies.

For information about the packed model format that pretrained models use, see [Model Packaging](#6.3). For details on using loaded models for synthesis, see [SPSVS Interface](#5.2).

## Overview

The pretrained model system consists of three main components:

1. **Model Registry** - A dictionary mapping model names to download URLs and instantiation targets
2. **Retrieval System** - Automated download and extraction with caching
3. **Dynamic Instantiation** - Runtime creation of SVS engine instances from model specifications

```mermaid
graph TB
    Registry["model_registry dict<br/>(nnsvs/pretrained/__init__.py)"]
    Retrieve["retrieve_pretrained_model()"]
    Cache["~/.cache/nnsvs/{model_name}/"]
    Create["create_svs_engine()"]
    DynImport["dynamic_import()"]
    Engine["SPSVS or NEUTRINO instance"]
    
    Registry --> |"model name lookup"| Retrieve
    Retrieve --> |"download if not exists"| Cache
    Registry --> |"_target_ specification"| Create
    Cache --> |"model_dir path"| Create
    Create --> DynImport
    DynImport --> Engine
    
    User["User Code"] --> |"retrieve_pretrained_model('r9y9/yoko_latest')"| Retrieve
    User --> |"create_svs_engine('r9y9/yoko_latest')"| Create
```

**Sources:** [nnsvs/pretrained/__init__.py:1-133](), [nnsvs/svs.py:61-111]()

## Model Registry

The model registry is a dictionary defined in `nnsvs/pretrained/__init__.py` that maps model identifiers to their metadata. Each entry contains:

| Field | Type | Description |
|-------|------|-------------|
| `url` | `str` | Direct download URL for the `.tar.gz` archive |
| `_target_` | `str` | Python class path for dynamic instantiation (e.g., `"nnsvs.svs:SPSVS"`) |

### Registry Structure

```mermaid
graph LR
    subgraph "model_registry Dictionary"
        ModelID1["'r9y9/yoko_latest'"]
        ModelID2["'r9y9/20220322_yoko...'"]
        
        ModelID1 --> URL1["url: dropbox.com/..."]
        ModelID1 --> Target1["_target_: 'nnsvs.svs:SPSVS'"]
        
        ModelID2 --> URL2["url: dropbox.com/..."]
        ModelID2 --> Target2["_target_: 'nnsvs.svs:SPSVS'"]
    end
    
    Target1 --> |"maps to"| SPSVSClass["SPSVS class"]
    Target2 --> |"maps to"| SPSVSClass
```

**Example Registry Entry:**

```python
model_registry = {
    "r9y9/yoko_latest": {
        "url": "https://www.dropbox.com/s/k8mya65yt52m0ps/yoko_latest.tar.gz?dl=1",
        "_target_": "nnsvs.svs:SPSVS",
    },
}
```

The `_target_` field uses the format `"module.path:ClassName"` and is resolved via the `dynamic_import()` utility function from `nnsvs.util`.

**Sources:** [nnsvs/pretrained/__init__.py:14-24]()

## Cache Directory

Pretrained models are cached in a local directory to avoid repeated downloads. The cache location is determined by:

1. Environment variable `NNSVS_CACHE_DIR` if set
2. Default location `~/.cache/nnsvs` otherwise

```mermaid
graph TB
    EnvVar["NNSVS_CACHE_DIR<br/>environment variable"]
    Default["~/.cache/nnsvs"]
    CacheDir["CACHE_DIR"]
    
    EnvVar --> |"if set"| CacheDir
    Default --> |"otherwise"| CacheDir
    
    CacheDir --> Model1["r9y9/yoko_latest/"]
    CacheDir --> Model2["r9y9/20220322_yoko.../"]
    
    Model1 --> Files1["*.pth, *.yaml, *.npy, etc."]
    Model2 --> Files2["*.pth, *.yaml, *.npy, etc."]
```

Each model is stored in a subdirectory named after its registry key (e.g., `r9y9/yoko_latest`). The structure matches the packed model format described in [Model Packaging](#6.3).

**Sources:** [nnsvs/pretrained/__init__.py:11-12]()

## Retrieval System

The `retrieve_pretrained_model()` function handles downloading and caching of models.

### Retrieval Workflow

```mermaid
flowchart TD
    Start["retrieve_pretrained_model(name)"]
    CheckRegistry{"name in<br/>model_registry?"}
    RaiseError["Raise ValueError:<br/>'Pretrained model does not exist'"]
    CheckExists{"out_dir exists<br/>and has *.pth files?"}
    Return["Return out_dir path"]
    Download["urlretrieve() with tqdm progress"]
    Extract["tarfile.open() and extractall()"]
    Cleanup["os.remove() temp .tar.gz"]
    
    Start --> CheckRegistry
    CheckRegistry --> |"No"| RaiseError
    CheckRegistry --> |"Yes"| CheckExists
    CheckExists --> |"Yes"| Return
    CheckExists --> |"No"| Download
    Download --> Extract
    Extract --> Cleanup
    Cleanup --> Return
    
    style Download fill:#f9f9f9
    style Extract fill:#f9f9f9
```

### Download Process

The function uses `urlretrieve()` with a custom `_TqdmUpTo` progress bar class that extends `tqdm`:

- Downloads to temporary file: `{CACHE_DIR}/{name}.tar.gz`
- Extracts to: `{CACHE_DIR}/{name}/`
- Removes temporary `.tar.gz` after extraction

### Model Validation

The function performs basic validation by checking for `.pth` files:

```python
# Re-download if directory exists but has no .pth files
if out_dir.exists() and len(list(out_dir.glob("*.pth"))) == 0:
    shutil.rmtree(out_dir)
```

This ensures corrupted or incomplete downloads are automatically retried.

**Sources:** [nnsvs/pretrained/__init__.py:81-132](), [nnsvs/pretrained/__init__.py:66-71]()

## Dynamic Engine Creation

The `create_svs_engine()` function provides high-level model instantiation by combining retrieval and dynamic class loading.

```mermaid
graph TB
    CreateFunc["create_svs_engine(name, *args, **kwargs)"]
    Validate{"name in<br/>model_registry?"}
    ErrorList["Raise ValueError with<br/>available model list"]
    Retrieve["retrieve_pretrained_model(name)"]
    GetTarget["Get _target_ from registry"]
    DynImport["dynamic_import(_target_)"]
    InstantiateClass["Class(model_dir, *args, **kwargs)"]
    ReturnEngine["Return engine instance"]
    
    CreateFunc --> Validate
    Validate --> |"No"| ErrorList
    Validate --> |"Yes"| Retrieve
    Retrieve --> GetTarget
    GetTarget --> DynImport
    DynImport --> InstantiateClass
    Retrieve --> |"provides model_dir"| InstantiateClass
    InstantiateClass --> ReturnEngine
```

### Usage Example

```python
# Retrieve model directory only
model_dir = retrieve_pretrained_model("r9y9/yoko_latest")
engine = SPSVS(model_dir)

# Or create engine directly
engine = create_svs_engine("r9y9/yoko_latest", device="cuda")
```

The second approach is more concise and handles both retrieval and instantiation.

**Sources:** [nnsvs/pretrained/__init__.py:27-54](), [tests/test_svs.py:14-15]()

## Available Model Listing

The `get_available_model_ids()` function returns all registered model names:

```python
def get_available_model_ids():
    """Get available pretrained model names.

    Returns:
        list: List of available pretrained model names.
    """
    return list(model_registry.keys())
```

This is used internally for error messages when invalid model names are provided.

**Sources:** [nnsvs/pretrained/__init__.py:57-63]()

## Integration with SVS Engines

Pretrained models are designed to work seamlessly with the `SPSVS` and `NEUTRINO` classes.

### SPSVS Integration

```mermaid
sequenceDiagram
    participant User
    participant retrieve as retrieve_pretrained_model()
    participant Cache as ~/.cache/nnsvs/
    participant SPSVS as SPSVS.__init__()
    participant Files as Model Files
    
    User->>retrieve: "r9y9/yoko_latest"
    retrieve->>Cache: Check existence
    alt Not cached
        retrieve->>Cache: Download & extract
    end
    retrieve-->>User: model_dir Path
    User->>SPSVS: SPSVS(model_dir)
    SPSVS->>Files: Load config.yaml
    SPSVS->>Files: Load *.pth checkpoints
    SPSVS->>Files: Load scaler *.npy files
    SPSVS->>Files: Load qst.hed
    SPSVS-->>User: engine instance
```

The `SPSVS` class expects a packed model directory structure:

- `config.yaml` - System configuration
- `timelag_model.{pth,yaml}` - Timelag model
- `duration_model.{pth,yaml}` - Duration model  
- `acoustic_model.{pth,yaml}` - Acoustic model
- `*_scaler_*.npy` - Normalization scalers
- `qst.hed` - Question file for linguistic features
- Optional: `postfilter_model.{pth,yaml}`, `vocoder_model.pth`

**Sources:** [nnsvs/svs.py:112-241]()

### NEUTRINO Integration

The `NEUTRINO` class extends `SPSVS` and adds NEUTRINO-compatible methods. It validates that the feature type is `"world"` and checks for the `use_world_codec` configuration:

```python
def __init__(self, model_dir, device="cpu", verbose=0):
    super().__init__(model_dir, device=device, verbose=verbose)
    
    if self.feature_type != "world":
        raise RuntimeError(f"Unsupported feature type: {self.feature_type}")
    if not self.config.get("use_world_codec", False):
        self.logger.warning(
            "WORLD coded is required to output NEUTRINO-compatible features"
        )
```

**Sources:** [nnsvs/svs.py:765-774]()

## Server Deployment

The FastAPI server in `neutrino_compat/server.py` demonstrates dynamic model loading for multi-model serving:

```mermaid
graph TB
    ModelDir["MODEL_DIR = ./model/"]
    Cache["_models = {} (global cache)"]
    Instantiate["_instantiate_model(model_id)"]
    CheckCache{"model_id in<br/>_models?"}
    ReturnCached["Return cached model"]
    LoadNew["NEUTRINO(MODEL_DIR / model_id)"]
    CacheNew["_models[model_id] = model"]
    
    ModelDir --> Instantiate
    Instantiate --> CheckCache
    CheckCache --> |"Yes"| ReturnCached
    CheckCache --> |"No"| LoadNew
    LoadNew --> CacheNew
    CacheNew --> ReturnCached
    
    API1["/run/timing"] --> Instantiate
    API2["/run/acoustic"] --> Instantiate
    API3["/run/vocoder"] --> Instantiate
```

The server maintains a global cache `_models` to avoid reloading models for each request. Models are loaded on-demand when first accessed via an API endpoint.

**Sources:** [neutrino_compat/server.py:50-60]()

## Model Validation

The `is_pretrained_model_ready()` function checks if a model is properly cached:

```python
def is_pretrained_model_ready(name):
    out_dir = Path(CACHE_DIR) / name
    if out_dir.exists() and len(list(out_dir.glob("*.pth"))) == 0:
        return False
    return out_dir.exists()
```

This can be used to verify model availability before attempting synthesis.

**Sources:** [nnsvs/pretrained/__init__.py:74-78]()

## Testing

The test suite demonstrates typical usage patterns:

```python
def test_svs():
    model_dir = retrieve_pretrained_model("r9y9/yoko_latest")
    engine = SPSVS(model_dir, verbose=100)
    
    contexts = pysinsy.extract_fullcontext(example_xml_file(key="get_over"))
    labels = hts.HTSLabelFile.create_from_contexts(contexts)
    
    wav, sr = engine.svs(labels, vocoder_type="world")
```

This pattern is the recommended approach for users starting with NNSVS.

**Sources:** [tests/test_svs.py:13-26]()

## Error Handling

Both `retrieve_pretrained_model()` and `create_svs_engine()` raise `ValueError` with helpful error messages when an invalid model name is provided:

```python
if name not in model_registry:
    s = ""
    for model_id in get_available_model_ids():
        s += f"'{model_id}'\n"
    raise ValueError(
        f"""
Pretrained model '{name}' does not exist!

Available models:
{s[:-1]}"""
    )
```

This lists all available models to help users select a valid option.

**Sources:** [nnsvs/pretrained/__init__.py:93-104](), [nnsvs/pretrained/__init__.py:38-48]()

---

# Page: Recipe System

# Recipe System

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
- [nnsvs/version.py](nnsvs/version.py)
- [recipes/_common/clean_checkpoint_state.py](recipes/_common/clean_checkpoint_state.py)
- [recipes/_common/scaler_joblib2npy_voc.py](recipes/_common/scaler_joblib2npy_voc.py)
- [recipes/_common/spsvs/anasyn.sh](recipes/_common/spsvs/anasyn.sh)
- [recipes/_common/spsvs/extract_static_scaler.py](recipes/_common/spsvs/extract_static_scaler.py)
- [recipes/_common/spsvs/feature_generation.sh](recipes/_common/spsvs/feature_generation.sh)
- [recipes/_common/spsvs/feature_generation2.sh](recipes/_common/spsvs/feature_generation2.sh)
- [recipes/_common/spsvs/multidb_feature_generation.sh](recipes/_common/spsvs/multidb_feature_generation.sh)
- [recipes/_common/spsvs/pack_model.sh](recipes/_common/spsvs/pack_model.sh)
- [recipes/_common/spsvs/prepare_postfilter.sh](recipes/_common/spsvs/prepare_postfilter.sh)
- [recipes/_common/spsvs/prepare_voc_features.sh](recipes/_common/spsvs/prepare_voc_features.sh)
- [recipes/_common/spsvs/run_common_steps_dev.sh](recipes/_common/spsvs/run_common_steps_dev.sh)
- [recipes/_common/spsvs/scaler_joblib2npy_voc.py](recipes/_common/spsvs/scaler_joblib2npy_voc.py)
- [recipes/_common/spsvs/synthesis.sh](recipes/_common/spsvs/synthesis.sh)
- [recipes/_common/spsvs/train_postfilter.sh](recipes/_common/spsvs/train_postfilter.sh)

</details>



The recipe system provides a Kaldi/ESPnet-style reproducible workflow for building complete SVS systems from raw data to packaged models. It implements a stage-based pipeline that orchestrates data preparation, feature extraction, model training, and deployment packaging.

For information about using packed models for synthesis, see [SPSVS Interface](#5.2). For training individual models outside of recipes, see [Training](#4).

## Recipe Structure

### Directory Organization

Recipes are organized in the `recipes/` directory with the following structure:

```
recipes/
├── _common/                    # Shared scripts across recipes
│   ├── spsvs/                 # Standard pipeline scripts
│   │   ├── run_common_steps_dev.sh
│   │   ├── run_common_steps_stable.sh
│   │   ├── feature_generation.sh
│   │   ├── train_timelag.sh
│   │   ├── train_duration.sh
│   │   ├── train_acoustic.sh
│   │   ├── prepare_postfilter.sh
│   │   ├── train_postfilter.sh
│   │   ├── prepare_voc_features.sh
│   │   ├── pack_model.sh
│   │   └── synthesis.sh
│   ├── clean_checkpoint_state.py
│   └── scaler_joblib2npy.py
└── <database_name>/           # Per-database recipes
    ├── run.sh                 # Recipe entrypoint
    ├── config.yaml            # Recipe configuration
    └── conf/                  # Model configurations
        ├── prepare_features/
        ├── train/
        └── train_acoustic/
```

**Sources:** [docs/recipes.rst:15-55](), [recipes/_common/spsvs/run_common_steps_dev.sh:1-75]()

### Key Files

Each recipe contains three essential components:

| File | Purpose | Format |
|------|---------|--------|
| `run.sh` | Main entrypoint script that orchestrates all stages | Bash script |
| `config.yaml` | Recipe-specific settings (sample rate, model names, paths) | YAML |
| `conf/` | Hierarchical Hydra configurations for models and training | YAML directory tree |

The `run.sh` script accepts command-line arguments for stage control:

```bash
./run.sh --stage 0 --stop-stage 99  # Run stages 0-99
./run.sh --stage 4 --stop-stage 4   # Run only stage 4
```

**Sources:** [docs/recipes.rst:20-55](), [docs/recipes.rst:63-100]()

## Stage-by-Stage Workflow

### Workflow Diagram

```mermaid
graph TB
    Stage_neg1["Stage -1: Data Download<br/>(Optional)"]
    Stage0["Stage 0: Data Preparation<br/>run.sh stage 0"]
    Stage1["Stage 1: Feature Generation<br/>feature_generation.sh"]
    Stage2["Stage 2: Train Timelag<br/>train_timelag.sh"]
    Stage3["Stage 3: Train Duration<br/>train_duration.sh"]
    Stage4["Stage 4: Train Acoustic<br/>train_acoustic.sh"]
    Stage6["Stage 6: Synthesis<br/>synthesis.sh"]
    Stage7["Stage 7: Prepare Postfilter<br/>prepare_postfilter.sh"]
    Stage8["Stage 8: Train Postfilter<br/>train_postfilter.sh"]
    Stage9["Stage 9: Prepare Vocoder<br/>prepare_voc_features.sh"]
    Stage10["Stage 10: Train Vocoder<br/>parallel-wavegan-train"]
    Stage99["Stage 99: Pack Models<br/>pack_model.sh"]
    
    DataRaw[("Raw Audio + Scores")]
    Labels[("HTS Labels<br/>data/*/label_*")]
    Features[("Extracted Features<br/>dump/org/, dump/norm/")]
    TLModel[("Timelag Model<br/>exp/timelag_*/")]
    DurModel[("Duration Model<br/>exp/duration_*/")]
    AcModel[("Acoustic Model<br/>exp/acoustic_*/")]
    PFModel[("Postfilter Model<br/>exp/postfilter_*/")]
    VocModel[("Vocoder Model<br/>exp/vocoder_*/")]
    Packed[("Packed Model<br/>packed_models/")]
    
    Stage_neg1 --> DataRaw
    DataRaw --> Stage0
    Stage0 --> Labels
    Labels --> Stage1
    Stage1 --> Features
    
    Features --> Stage2
    Features --> Stage3
    Features --> Stage4
    
    Stage2 --> TLModel
    Stage3 --> DurModel
    Stage4 --> AcModel
    
    TLModel --> Stage6
    DurModel --> Stage6
    AcModel --> Stage6
    
    AcModel --> Stage7
    Stage7 --> Stage8
    Stage8 --> PFModel
    
    AcModel --> Stage9
    Stage9 --> Stage10
    Stage10 --> VocModel
    
    TLModel --> Stage99
    DurModel --> Stage99
    AcModel --> Stage99
    PFModel --> Stage99
    VocModel --> Stage99
    Stage99 --> Packed
    
    Stage6 -.->|"Evaluation"| Stage7
```

**Sources:** [recipes/_common/spsvs/run_common_steps_dev.sh:1-75](), [docs/recipes.rst:101-390]()

### Stage Details

#### Stage -1: Data Download (Optional)

Some databases require manual download after signing agreements. This stage is database-specific.

**Sources:** [docs/recipes.rst:72-77]()

#### Stage 0: Data Preparation

Converts musical scores (MusicXML/UST) to HTS-style full-context labels, segments audio into manageable chunks, and splits data into train/dev/test sets.

**Output directories:**
- `data/timelag/label_phone_score/` - Score labels
- `data/timelag/label_phone_align/` - Aligned labels  
- `data/duration/label_phone_align/` - Duration labels
- `data/acoustic/label_phone_align/` - Acoustic labels
- `data/acoustic/wav/` - Segmented audio
- `data/list/` - Train/dev/test split lists

**Sources:** [docs/recipes.rst:104-117]()

#### Stage 1: Feature Generation

Executes [feature_generation.sh:1-72]() to extract all features needed for training.

**Process flow:**
1. Call `prepare_features.py` for each dataset with Hydra configs
2. Fit scalers on training data (`fit_scaler.py`)
   - Input features: `MinMaxScaler`
   - Output features: `StandardScaler`
3. Apply normalization (`nnsvs-preprocess-normalize`)

**Output structure:**
```
dump/
└── <speaker>/
    ├── org/                          # Unnormalized features
    │   ├── train_no_dev/
    │   │   ├── in_timelag/
    │   │   ├── out_timelag/
    │   │   ├── in_duration/
    │   │   ├── out_duration/
    │   │   ├── in_acoustic/
    │   │   └── out_acoustic/
    │   ├── dev/
    │   └── eval/
    └── norm/                         # Normalized features
        ├── train_no_dev/
        ├── dev/
        ├── eval/
        ├── in_timelag_scaler.joblib
        ├── out_timelag_scaler.joblib
        ├── in_duration_scaler.joblib
        ├── out_duration_scaler.joblib
        ├── in_acoustic_scaler.joblib
        └── out_acoustic_scaler.joblib
```

**Sources:** [recipes/_common/spsvs/feature_generation.sh:1-72](), [docs/recipes.rst:119-182]()

#### Stages 2-4: Model Training

Each training stage follows a similar pattern but trains different models:

| Stage | Model | Script | Default Checkpoint |
|-------|-------|--------|-------------------|
| 2 | Timelag | `train_timelag.sh` | `best_loss.pth` |
| 3 | Duration | `train_duration.sh` | `best_loss.pth` |
| 4 | Acoustic | `train_acoustic.sh` | `latest.pth` |

Training scripts invoke `nnsvs-train` with Hydra configuration overrides:

```bash
xrun python $NNSVS_ROOT/nnsvs/bin/train.py $ext $hydra_opt \
    model=$timelag_model train=$timelag_train data=$timelag_data \
    data.train_no_dev.in_dir=$dump_norm_dir/$train_set/in_timelag \
    data.train_no_dev.out_dir=$dump_norm_dir/$train_set/out_timelag \
    ...
```

**Output per model:**
```
exp/<speaker>/<model_name>/
├── best_loss.pth          # Best validation loss checkpoint
├── latest.pth             # Most recent checkpoint
├── epoch*.pth             # Periodic checkpoints
├── model.yaml             # Model instantiation config
└── config.yaml            # Full training configuration
```

**Sources:** [docs/recipes.rst:184-287](), [recipes/_common/spsvs/run_common_steps_dev.sh:10-23]()

#### Stage 6: Synthesis

Executes [synthesis.sh:1-69]() to generate waveforms using trained models for evaluation.

Tests both:
- `label_phone_score` - Predicted timing (realistic)
- `label_phone_align` - Ground truth timing (upper bound)

**Sources:** [docs/recipes.rst:304-316](), [recipes/_common/spsvs/synthesis.sh:1-69]()

#### Stage 7: Prepare Postfilter Features

Executes [prepare_postfilter.sh:1-65]() to generate input/output features for postfilter training.

**Process:**
1. Extract static-only scaler from acoustic scaler using [extract_static_scaler.py:1-53]()
2. Generate acoustic features using trained acoustic model (`gen_static_features.py`)
3. Apply MLPG if dynamic features were used
4. Normalize features

**Output:**
- `exp/<acoustic_model>/norm/*/in_postfilter/` - Predicted acoustic features
- `exp/<acoustic_model>/norm/in_postfilter_scaler.joblib` - Normalization statistics

**Sources:** [recipes/_common/spsvs/prepare_postfilter.sh:1-65](), [docs/train_postfilters.rst:49-141]()

#### Stage 8: Train Postfilter

Executes [train_postfilter.sh:1-46]() to train GAN-based postfilter models.

Invokes `train_postfilter.py` with generator and discriminator:

```bash
xrun python $NNSVS_ROOT/nnsvs/bin/train_postfilter.py $ext $hydra_opt \
    model=$postfilter_model train=$postfilter_train data=$postfilter_data \
    data.train_no_dev.in_dir=$expdir/$acoustic_model/norm/$train_set/in_postfilter \
    ...
```

**Output:**
```
exp/<speaker>/<postfilter_model>/
├── latest.pth          # Generator checkpoint
├── latest_D.pth        # Discriminator checkpoint
├── best_loss.pth
├── best_loss_D.pth
└── model.yaml
```

**Sources:** [recipes/_common/spsvs/train_postfilter.sh:1-46](), [docs/train_postfilters.rst:143-189]()

#### Stage 9: Prepare Vocoder Features

Executes [prepare_voc_features.sh:1-70]() to extract static features for vocoder training.

**Process:**
1. Call `prepare_voc_features.py` to extract static features from normalized acoustic features
2. Convert joblib scaler to numpy using [scaler_joblib2npy_voc.py:1-118]()

**Output:**
```
dump/<speaker>/norm/*/in_vocoder/
├── <utt_id>-feats.npy     # [mgc, lf0, vuv, bap] static features
└── <utt_id>-wave.npy      # Raw waveform

dump/<speaker>/norm/
├── in_vocoder_scaler_mean.npy
├── in_vocoder_scaler_scale.npy
└── in_vocoder_scaler_var.npy
```

**Sources:** [recipes/_common/spsvs/prepare_voc_features.sh:1-70](), [recipes/_common/scaler_joblib2npy_voc.py:1-118]()

#### Stage 10: Train Vocoder

Trains neural vocoder using ParallelWaveGAN framework:

```bash
xrun parallel-wavegan-train --config conf/train_parallel_wavegan/${vocoder_model}.yaml \
    --train-dumpdir $dump_norm_dir/$train_set/in_vocoder \
    --dev-dumpdir $dump_norm_dir/$dev_set/in_vocoder/ \
    --outdir $expdir/$vocoder_model $extra_args
```

Copies normalization statistics to experiment directory for deployment.

**Sources:** [recipes/_common/spsvs/run_common_steps_dev.sh:45-59]()

#### Stage 99: Pack Models

Executes [pack_model.sh:1-79]() to package all trained models into a single deployable directory.

**Process:**
1. Copy question file (`qst.hed`)
2. Convert all joblib scalers to numpy arrays using [scaler_joblib2npy.py]()
3. Clean checkpoints to remove optimizer states using [clean_checkpoint_state.py:1-40]()
4. Copy model YAML configurations
5. Generate global `config.yaml` with synthesis settings

**Output structure:**
```
packed_models/<exp_name>_<models>/
├── config.yaml                    # Global synthesis config
├── qst.hed                        # Question file
├── timelag_model.pth
├── timelag_model.yaml
├── duration_model.pth
├── duration_model.yaml
├── acoustic_model.pth
├── acoustic_model.yaml
├── postfilter_model.pth           # Optional
├── postfilter_model.yaml          # Optional
├── vocoder_model.pth              # Optional
├── vocoder_model.yaml             # Optional
├── in_timelag_scaler_*.npy
├── out_timelag_scaler_*.npy
├── in_duration_scaler_*.npy
├── out_duration_scaler_*.npy
├── in_acoustic_scaler_*.npy
├── out_acoustic_scaler_*.npy
├── in_vocoder_scaler_*.npy        # Optional
└── out_postfilter_scaler_*.npy    # Optional
```

The packed directory is compatible with the [SPSVS](#5.2) interface for one-shot synthesis.

**Sources:** [recipes/_common/spsvs/pack_model.sh:1-79](), [recipes/_common/spsvs/run_common_steps_dev.sh:77-162](), [docs/recipes.rst:318-390]()

## Common Scripts Architecture

### Script Dependency Graph

```mermaid
graph TB
    subgraph "Recipe Entrypoint"
        RunSh["run.sh"]
        ConfigYaml["config.yaml"]
    end
    
    subgraph "Common Step Scripts"
        RunCommon["run_common_steps_dev.sh<br/>run_common_steps_stable.sh"]
        FeatGen["feature_generation.sh"]
        TrainTL["train_timelag.sh"]
        TrainDur["train_duration.sh"]
        TrainAc["train_acoustic.sh"]
        PrepPF["prepare_postfilter.sh"]
        TrainPF["train_postfilter.sh"]
        PrepVoc["prepare_voc_features.sh"]
        Synth["synthesis.sh"]
        Anasyn["anasyn.sh"]
        PackModel["pack_model.sh"]
    end
    
    subgraph "NNSVS Core Binaries"
        PrepFeats["nnsvs/bin/prepare_features.py"]
        FitScaler["nnsvs/bin/fit_scaler.py"]
        Normalize["nnsvs-preprocess-normalize"]
        Train["nnsvs/bin/train.py"]
        TrainAcoustic["nnsvs/bin/train_acoustic.py"]
        TrainPostfilter["nnsvs/bin/train_postfilter.py"]
        GenStatic["nnsvs/bin/gen_static_features.py"]
        PrepVocFeats["nnsvs/bin/prepare_voc_features.py"]
        SynthBin["nnsvs/bin/synthesis.py"]
    end
    
    subgraph "Utility Scripts"
        ExtractStatic["extract_static_scaler.py"]
        ScalerJ2N["scaler_joblib2npy.py"]
        ScalerVoc["scaler_joblib2npy_voc.py"]
        CleanCkpt["clean_checkpoint_state.py"]
    end
    
    RunSh --> RunCommon
    ConfigYaml --> RunCommon
    
    RunCommon --> FeatGen
    RunCommon --> TrainTL
    RunCommon --> TrainDur
    RunCommon --> TrainAc
    RunCommon --> PrepPF
    RunCommon --> TrainPF
    RunCommon --> PrepVoc
    RunCommon --> Synth
    RunCommon --> Anasyn
    RunCommon --> PackModel
    
    FeatGen --> PrepFeats
    FeatGen --> FitScaler
    FeatGen --> Normalize
    
    TrainTL --> Train
    TrainDur --> Train
    TrainAc --> TrainAcoustic
    
    PrepPF --> ExtractStatic
    PrepPF --> GenStatic
    PrepPF --> Normalize
    
    TrainPF --> TrainPostfilter
    
    PrepVoc --> PrepVocFeats
    PrepVoc --> ScalerVoc
    
    Synth --> SynthBin
    Anasyn --> SynthBin
    
    PackModel --> ScalerJ2N
    PackModel --> CleanCkpt
```

**Sources:** [recipes/_common/spsvs/run_common_steps_dev.sh:1-75](), [recipes/_common/spsvs/feature_generation.sh:1-72](), [recipes/_common/spsvs/pack_model.sh:1-79]()

### Common Script Locations

All shared scripts are located in `recipes/_common/`:

| Script | Purpose | Invokes |
|--------|---------|---------|
| `feature_generation.sh` | Extract and normalize features | `prepare_features.py`, `fit_scaler.py`, `nnsvs-preprocess-normalize` |
| `train_timelag.sh` | Train timelag model | `train.py` |
| `train_duration.sh` | Train duration model | `train.py` |
| `train_acoustic.sh` | Train acoustic model | `train_acoustic.py` |
| `prepare_postfilter.sh` | Generate postfilter features | `gen_static_features.py`, `extract_static_scaler.py` |
| `train_postfilter.sh` | Train GAN postfilter | `train_postfilter.py` |
| `prepare_voc_features.sh` | Extract vocoder features | `prepare_voc_features.py`, `scaler_joblib2npy_voc.py` |
| `synthesis.sh` | Synthesize test waveforms | `synthesis.py` |
| `anasyn.sh` | Analysis-synthesis from features | `anasyn.py` |
| `pack_model.sh` | Package models for deployment | `scaler_joblib2npy.py`, `clean_checkpoint_state.py` |

**Sources:** [recipes/_common/spsvs/feature_generation.sh:1-72](), [recipes/_common/spsvs/pack_model.sh:1-79]()

## Configuration System

### Hierarchical Configuration

Recipes use Hydra for hierarchical configuration management. Configuration precedence (highest to lowest):

1. Command-line overrides
2. Recipe-specific `conf/` YAML files
3. Global NNSVS `nnsvs/bin/conf/` defaults
4. `config.yaml` base settings

### Configuration File Structure

```
<recipe>/
├── config.yaml                     # Base recipe configuration
└── conf/
    ├── prepare_features/
    │   ├── timelag/
    │   │   └── timelag_features.yaml
    │   ├── duration/
    │   │   └── duration_features.yaml
    │   └── acoustic/
    │       ├── acoustic_world.yaml
    │       └── acoustic_melf0.yaml
    ├── train/
    │   ├── timelag/
    │   │   ├── data/
    │   │   │   └── data_config.yaml
    │   │   ├── model/
    │   │   │   ├── timelag_mdn.yaml
    │   │   │   └── timelag_vp.yaml
    │   │   └── train/
    │   │       └── train_config.yaml
    │   └── duration/
    │       └── ... (similar structure)
    └── train_acoustic/
        └── acoustic/
            ├── data/
            ├── model/
            │   ├── acoustic_resf0.yaml
            │   └── acoustic_npss.yaml
            └── train/
```

**Sources:** [docs/recipes.rst:20-55](), [docs/update_guide.rst:36-46]()

### Key Configuration Parameters

#### config.yaml

Essential parameters in the base configuration file:

```yaml
# Sample rate (mandatory)
sample_rate: 48000

# Model names
timelag_model: timelag_mdn
duration_model: duration_mdn
acoustic_model: acoustic_resf0
postfilter_model: postfilter_mgc  # Optional
vocoder_model: usfgan             # Optional

# Feature types
timelag_features: timelag_features
duration_features: duration_features
acoustic_features: acoustic_world_static_deltadelta

# Checkpoint paths
timelag_eval_checkpoint: best_loss.pth
duration_eval_checkpoint: best_loss.pth
acoustic_eval_checkpoint: latest.pth

# Paths
question_path: data/qst.hed
dump_org_dir: dump/org
dump_norm_dir: dump/norm
expdir: exp
```

**Sources:** [docs/update_guide.rst:80-101](), [recipes/_common/spsvs/run_common_steps_dev.sh:77-162]()

#### Model Configuration Override

Models can be specified via command-line:

```bash
./run.sh --stage 2 --stop-stage 2 \
    --timelag-model timelag_vp \
    --timelag-train custom_train \
    --timelag-data custom_data
```

This resolves to Hydra configs:
- `conf/train/timelag/model/timelag_vp.yaml`
- `conf/train/timelag/train/custom_train.yaml`
- `conf/train/timelag/data/custom_data.yaml`

**Sources:** [docs/recipes.rst:86-100](), [docs/recipes.rst:196-202]()

## Model Packaging Details

### Scaler Conversion Process

The packaging stage converts scikit-learn joblib scalers to numpy arrays for deployment:

**Process flow:**
1. Load `.joblib` scaler (StandardScaler or MinMaxScaler)
2. Extract `mean_`, `var_`, `scale_` attributes
3. Save as separate `.npy` files with consistent naming

**Scaler types per component:**

| Component | Input Scaler | Output Scaler |
|-----------|--------------|---------------|
| Timelag | MinMaxScaler | StandardScaler |
| Duration | MinMaxScaler | StandardScaler |
| Acoustic | MinMaxScaler | StandardScaler |
| Postfilter | StandardScaler | StandardScaler |
| Vocoder | StandardScaler | N/A |

**Naming convention:**
- `in_<component>_scaler_min.npy`, `in_<component>_scaler_scale.npy` (MinMaxScaler)
- `out_<component>_scaler_mean.npy`, `out_<component>_scaler_var.npy`, `out_<component>_scaler_scale.npy` (StandardScaler)

**Sources:** [recipes/_common/spsvs/pack_model.sh:13-17](), [recipes/_common/scaler_joblib2npy_voc.py:43-118]()

### Checkpoint Cleaning

[clean_checkpoint_state.py:1-40]() removes unnecessary states from checkpoints to reduce file size:

**Removed keys:**
- `optimizer_state` - Optimizer state (not needed for inference)
- `lr_scheduler_state` - Learning rate scheduler state
- `discriminator` - Discriminator model (for GAN-trained models)

This reduces checkpoint size by ~50-70% for typical models.

**Sources:** [recipes/_common/clean_checkpoint_state.py:1-40]()

### Global Config Generation

The `config.yaml` in the packed model directory contains synthesis-time settings:

```yaml
# Global configs
sample_rate: 48000
frame_period: 5
log_f0_conditioning: true
use_world_codec: true
feature_type: world

# Model-specific synthesis configs
timelag:
    allowed_range: [-20, 20]
    allowed_range_rest: [-40, 40]
    force_clip_input_features: true
duration:
    force_clip_input_features: true
acoustic:
    subphone_features: coarse_coding
    force_clip_input_features: true
    relative_f0: true
```

These settings are read by the [SPSVS](#5.2) interface during synthesis.

**Sources:** [recipes/_common/spsvs/run_common_steps_dev.sh:138-159]()

## Customizing Recipes

### Creating a New Recipe

1. **Copy an existing recipe:**
   ```bash
   cp -r recipes/nit-song070/dev-test recipes/my_database/my_experiment
   ```

2. **Update `config.yaml`:**
   - Set `sample_rate`, `question_path`
   - Configure model names
   - Set dataset paths

3. **Implement Stage 0 data preparation** specific to your database format

4. **Configure models in `conf/`** or use existing configurations

5. **Run the recipe:**
   ```bash
   cd recipes/my_database/my_experiment
   ./run.sh --stage 0 --stop-stage 99
   ```

**Sources:** [docs/recipes.rst:393-400]()

### Common Customizations

#### Feature Extraction Settings

Override acoustic feature settings via command-line or local config:

```bash
./run.sh --stage 1 --stop-stage 1 \
    --acoustic-features acoustic_world_static_only
```

Available feature types:
- `acoustic_world_static_deltadelta` - MGC/F0/BAP with Δ and ΔΔ
- `acoustic_world_static_only` - Static features only
- `acoustic_melf0` - Mel-spectrogram features

**Sources:** [docs/recipes.rst:271-277](), [recipes/_common/spsvs/prepare_voc_features.sh:18-32]()

#### Training Hyperparameters

Control training via Hydra overrides:

```bash
./run.sh --stage 4 --stop-stage 4 \
    --acoustic-model acoustic_npss \
    train.max_train_steps=100000 \
    train.batch_size=8 \
    train.use_amp=true \
    data.batch_max_frames=50000
```

**Sources:** [docs/update_guide.rst:36-46](), [docs/update_guide.rst:109-122]()

#### Hyperparameter Search with Optuna

Enable automatic hyperparameter optimization in `config.yaml`:

```yaml
acoustic_hydra_optuna_sweeper_args: "--multirun hydra/sweeper=optuna"
acoustic_hydra_optuna_sweeper_n_trials: 50
```

Results are logged to MLflow.

**Sources:** [recipes/_common/spsvs/train_postfilter.sh:22-30](), [docs/update_guide.rst:86]()

### Multi-Database Recipes

For training on multiple databases, use the multi-database feature generation script:

[multidb_feature_generation.sh:1-61]() iterates over `dbnames` array and combines features:

```bash
dbnames=("singer1" "singer2" "singer3")
for dbname in ${dbnames}; do
    # Extract features for each database
    ...
done
# Compute shared normalization statistics
```

**Sources:** [recipes/_common/spsvs/multidb_feature_generation.sh:1-61]()

## Recipe Variants

NNSVS provides two main recipe variants:

| Variant | File | Purpose | Stability |
|---------|------|---------|-----------|
| Stable | `run_common_steps_stable.sh` | Production-ready pipeline with tested defaults | High |
| Development | `run_common_steps_dev.sh` | Experimental features (postfilter, vocoder training) | Medium |

Most recipes source one of these variants for their common steps.

**Sources:** [docs/recipes.rst:58](), [recipes/_common/spsvs/run_common_steps_dev.sh:1-4]()

---

# Page: Recipe Structure

# Recipe Structure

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
- [nnsvs/version.py](nnsvs/version.py)
- [recipes/_common/clean_checkpoint_state.py](recipes/_common/clean_checkpoint_state.py)
- [recipes/_common/scaler_joblib2npy_voc.py](recipes/_common/scaler_joblib2npy_voc.py)
- [recipes/_common/spsvs/anasyn.sh](recipes/_common/spsvs/anasyn.sh)
- [recipes/_common/spsvs/extract_static_scaler.py](recipes/_common/spsvs/extract_static_scaler.py)
- [recipes/_common/spsvs/feature_generation.sh](recipes/_common/spsvs/feature_generation.sh)
- [recipes/_common/spsvs/feature_generation2.sh](recipes/_common/spsvs/feature_generation2.sh)
- [recipes/_common/spsvs/multidb_feature_generation.sh](recipes/_common/spsvs/multidb_feature_generation.sh)
- [recipes/_common/spsvs/pack_model.sh](recipes/_common/spsvs/pack_model.sh)
- [recipes/_common/spsvs/prepare_postfilter.sh](recipes/_common/spsvs/prepare_postfilter.sh)
- [recipes/_common/spsvs/prepare_voc_features.sh](recipes/_common/spsvs/prepare_voc_features.sh)
- [recipes/_common/spsvs/run_common_steps_dev.sh](recipes/_common/spsvs/run_common_steps_dev.sh)
- [recipes/_common/spsvs/scaler_joblib2npy_voc.py](recipes/_common/spsvs/scaler_joblib2npy_voc.py)
- [recipes/_common/spsvs/synthesis.sh](recipes/_common/spsvs/synthesis.sh)
- [recipes/_common/spsvs/train_postfilter.sh](recipes/_common/spsvs/train_postfilter.sh)

</details>



This page documents the organization and structure of NNSVS recipes. Recipes are self-contained, reproducible workflows that define all steps from raw data to trained models following the Kaldi/ESPnet-style design philosophy.

For information about running recipes step-by-step, see [Stage-by-Stage Workflow](#6.2). For details on model packaging and deployment, see [Model Packaging](#6.3).

---

## Overview

A **recipe** is a complete workflow specification for building a singing voice synthesis system. Each recipe consists of:

- A shell script entrypoint (`run.sh`) that orchestrates the workflow
- A YAML configuration file (`config.yaml`) defining dataset-specific parameters
- A configuration directory (`conf/`) containing model architecture and training configurations
- Optional database-specific preprocessing code in `local/`

Recipes are organized per database in the `recipes/` directory (e.g., `recipes/nit-song070/`, `recipes/kiritan_singing/`). Most recipes share common code through the `recipes/_common/` directory.

---

## Recipe Directory Layout

### Typical Recipe Structure

```mermaid
graph TB
    Recipe["Recipe Directory<br/>(e.g., recipes/nit-song070/)"]
    
    RunSh["run.sh<br/>Main workflow entrypoint"]
    ConfigYaml["config.yaml<br/>Recipe-level configuration"]
    ConfDir["conf/<br/>Model/train configs"]
    LocalDir["local/<br/>DB-specific scripts"]
    DataDir["data/<br/>Processed labels & lists"]
    DumpDir["dump/<br/>Extracted features"]
    ExpDir["exp/<br/>Trained models"]
    
    Recipe --> RunSh
    Recipe --> ConfigYaml
    Recipe --> ConfDir
    Recipe --> LocalDir
    Recipe --> DataDir
    Recipe --> DumpDir
    Recipe --> ExpDir
    
    ConfDir --> PrepFeat["prepare_features/<br/>Feature configs"]
    ConfDir --> Train["train/<br/>timelag/duration configs"]
    ConfDir --> TrainAcoustic["train_acoustic/<br/>acoustic configs"]
    ConfDir --> TrainPostfilter["train_postfilter/<br/>postfilter configs"]
    ConfDir --> TrainPWG["train_parallel_wavegan/<br/>vocoder configs"]
    ConfDir --> Synthesis["synthesis/<br/>synthesis configs"]
    
    Train --> TrainModel["model/<br/>Architecture YAML"]
    Train --> TrainConfig["train/<br/>Training YAML"]
    Train --> TrainData["data/<br/>Data loading YAML"]
```

**Directory Descriptions:**

| Directory | Purpose | Created By |
|-----------|---------|------------|
| `run.sh` | Shell script that orchestrates all stages | User-provided |
| `config.yaml` | Recipe-level settings (paths, model names, etc.) | User-provided |
| `conf/` | Hierarchical Hydra configurations for models and training | User-provided |
| `local/` | Database-specific data preparation scripts | User-provided (optional) |
| `data/` | HTS labels, file lists, and metadata | Stage 0 |
| `dump/` | Extracted and normalized features | Stage 1 |
| `exp/` | Model checkpoints and training logs | Stages 2-4, 7-13 |
| `packed_models/` | Deployable model packages | Stage 99 |

**Sources:** [docs/recipes.rst:14-55](), [recipes/_common/spsvs/run_common_steps_dev.sh:1-75]()

---

## run.sh: The Recipe Entrypoint

### Purpose and Invocation

`run.sh` is the main entry point for executing a recipe. It sources common scripts and executes stages based on command-line arguments:

```bash
CUDA_VISIBLE_DEVICES=0 ./run.sh --stage 0 --stop-stage 99
```

### Script Structure

```mermaid
graph TB
    Start["run.sh execution starts"]
    
    ParseArgs["Parse command-line args<br/>--stage, --stop-stage, etc."]
    LoadConfig["Load config.yaml<br/>Set variables"]
    SetPaths["Set path variables<br/>NNSVS_ROOT, NNSVS_COMMON_ROOT"]
    
    SourceCommon["Source common utilities<br/>recipes/_common/no_dev/utils/stdout.sh"]
    
    CheckStage{"Stage in range?"}
    RunStage["Source stage script<br/>recipes/_common/spsvs/*.sh"]
    
    Start --> ParseArgs
    ParseArgs --> LoadConfig
    LoadConfig --> SetPaths
    SetPaths --> SourceCommon
    SourceCommon --> CheckStage
    CheckStage -->|Yes| RunStage
    RunStage --> CheckStage
    CheckStage -->|No| End["End"]
```

### Key Variables Set by run.sh

| Variable | Example Value | Purpose |
|----------|---------------|---------|
| `stage` | `0` | Starting stage number |
| `stop_stage` | `99` | Ending stage number |
| `NNSVS_ROOT` | `../../..` | Path to NNSVS repository root |
| `NNSVS_COMMON_ROOT` | `$NNSVS_ROOT/recipes/_common/spsvs` | Path to common scripts |
| `expdir` | `exp/yoko` | Model checkpoint directory |
| `dump_org_dir` | `dump/yoko/org` | Unnormalized features |
| `dump_norm_dir` | `dump/yoko/norm` | Normalized features |

**Sources:** [docs/recipes.rst:60-101](), [recipes/_common/spsvs/run_common_steps_dev.sh:5-162]()

---

## config.yaml: Recipe-Level Configuration

### Purpose

`config.yaml` defines all recipe-level parameters including dataset paths, model selection, training hyperparameters, and processing settings. All parameters can be overridden via command-line arguments.

### Configuration Categories

```mermaid
graph LR
    ConfigYaml["config.yaml"]
    
    Data["Data Configuration"]
    Models["Model Selection"]
    Features["Feature Settings"]
    Training["Training Settings"]
    Vocoder["Vocoder Settings"]
    
    ConfigYaml --> Data
    ConfigYaml --> Models
    ConfigYaml --> Features
    ConfigYaml --> Training
    ConfigYaml --> Vocoder
    
    Data --> Paths["Paths: db_root, question_path<br/>utaupy_table_path"]
    Data --> Splits["Splits: train_set, dev_set<br/>eval_set, testsets"]
    
    Models --> TL["timelag_model"]
    Models --> Dur["duration_model"]
    Models --> Ac["acoustic_model"]
    Models --> PF["postfilter_model"]
    
    Features --> TLF["timelag_features"]
    Features --> DurF["duration_features"]
    Features --> AcF["acoustic_features"]
    Features --> SR["sample_rate"]
    
    Training --> Resume["pretrained_expdir"]
    Training --> Optuna["*_hydra_optuna_sweeper_*"]
    
    Vocoder --> VM["vocoder_model"]
    Vocoder --> VCP["pretrained_vocoder_checkpoint"]
    Vocoder --> VEC["vocoder_eval_checkpoint"]
```

### Essential Parameters

**Data Parameters:**

```yaml
# Database and question file paths
db_root: /path/to/database
question_path: ../../../nnsvs/recipes/conf/jp_dev.hed

# Dataset splits
train_set: train_no_dev
dev_set: dev
eval_set: eval
testsets: [dev, eval]
```

**Model Selection:**

```yaml
# Model architecture identifiers (must match conf/ filenames)
timelag_model: timelag_mdn
duration_model: duration_mdn
acoustic_model: acoustic_npss
postfilter_model: postfilter_merged  # Optional
```

**Feature Configuration:**

```yaml
# Feature type identifiers (must match prepare_features configs)
timelag_features: timelag_linguistic
duration_features: duration_linguistic_position
acoustic_features: acoustic_world_static_only

# Audio settings
sample_rate: 48000
frame_period: 5  # ms
```

**Vocoder Configuration:**

```yaml
# Vocoder model (if training neural vocoder)
vocoder_model: hn-sinc-nsf_sr48k_pwgD

# Pretrained checkpoint for fine-tuning
pretrained_vocoder_checkpoint: ""

# Checkpoint to use for synthesis/packing
vocoder_eval_checkpoint: ""
```

### Command-Line Overrides

All `config.yaml` parameters can be overridden:

```bash
./run.sh --stage 4 --stop-stage 4 \
    --acoustic-model acoustic_npss \
    --sample-rate 48000
```

**Sources:** [docs/recipes.rst:86-100](), [docs/update_guide.rst:81-101](), [recipes/_common/spsvs/run_common_steps_dev.sh:80-162]()

---

## conf/ Directory: Hierarchical Model Configurations

### Directory Organization

The `conf/` directory contains Hydra-based YAML configurations organized by training script and component type:

```mermaid
graph TB
    Conf["conf/"]
    
    PrepFeats["prepare_features/<br/>Feature extraction configs"]
    Train["train/<br/>timelag & duration"]
    TrainAc["train_acoustic/<br/>acoustic models"]
    TrainPF["train_postfilter/<br/>postfilters"]
    TrainPWG["train_parallel_wavegan/<br/>vocoders"]
    Synth["synthesis/<br/>synthesis configs"]
    
    Conf --> PrepFeats
    Conf --> Train
    Conf --> TrainAc
    Conf --> TrainPF
    Conf --> TrainPWG
    Conf --> Synth
    
    Train --> TLModel["timelag/model/<br/>timelag_mdn.yaml"]
    Train --> TLTrain["timelag/train/<br/>myconfig.yaml"]
    Train --> TLData["timelag/data/<br/>myconfig.yaml"]
    
    Train --> DurModel["duration/model/<br/>duration_mdn.yaml"]
    Train --> DurTrain["duration/train/<br/>myconfig.yaml"]
    Train --> DurData["duration/data/<br/>myconfig.yaml"]
    
    TrainAc --> AcModel["acoustic/model/<br/>acoustic_npss.yaml"]
    TrainAc --> AcTrain["acoustic/train/<br/>myconfig.yaml"]
    TrainAc --> AcData["acoustic/data/<br/>myconfig.yaml"]
    
    PrepFeats --> TLFeat["timelag/timelag_linguistic.yaml"]
    PrepFeats --> DurFeat["duration/duration_linguistic.yaml"]
    PrepFeats --> AcFeat["acoustic/acoustic_world_static_only.yaml"]
```

### Configuration Hierarchy

Each training configuration is split into three components following Hydra's compositional pattern:

**1. Model Configuration (`conf/train*/*/model/*.yaml`):**

Defines the neural network architecture using Hydra's `_target_` instantiation:

```yaml
# conf/train/timelag/model/timelag_mdn.yaml
_target_: nnsvs.model.MDNv2
in_dim: 300
out_dim: 1
hidden_dim: 128
num_layers: 2
dropout: 0.5
use_mdn: true
num_gaussians: 8
dim_wise: false
```

**2. Training Configuration (`conf/train*/*/train/*.yaml`):**

Specifies optimizer, scheduler, loss functions, and training loop settings:

```yaml
# conf/train/timelag/train/myconfig.yaml
nepochs: 100
sampling_rate: 48000
optimizer:
  _target_: torch.optim.Adam
  lr: 0.001
scheduler:
  _target_: torch.optim.lr_scheduler.ExponentialLR
  gamma: 0.99
use_amp: true  # Mixed precision
max_train_steps: -1  # -1 means use nepochs
```

**3. Data Configuration (`conf/train*/*/data/*.yaml`):**

Defines data loading, batching, and augmentation:

```yaml
# conf/train/timelag/data/myconfig.yaml
batch_size: 8
batch_max_frames: 10000  # Dynamic batching
num_workers: 4
pin_memory: true
filter_long_segments: true
filter_num_frames: 6000
```

### Feature Extraction Configurations

Feature extraction configs specify how to process audio and labels:

```yaml
# conf/prepare_features/acoustic/acoustic_world_static_only.yaml
_target_: nnsvs.data_source.WORLDAcousticSource

# WORLD vocoder parameters
frame_period: 5
f0_extractor: harvest
f0_floor: 80
f0_ceil: 700
mgc_order: 59

# Feature configuration
use_harvest: true
use_world_codec: false
relative_f0: true
subphone_features: coarse_coding

# Dynamic features
num_windows: 1  # Static only
windows: []
```

**Sources:** [docs/recipes.rst:27-55](), [docs/update_guide.rst:36-46]()

---

## Common Scripts: recipes/_common/

### Overview

The `recipes/_common/` directory contains reusable shell scripts for standard workflow stages. Individual recipes source these scripts rather than reimplementing them.

### Common Script Organization

```mermaid
graph TB
    CommonRoot["recipes/_common/"]
    
    SPSVS["spsvs/<br/>Standard pipeline scripts"]
    Utils["no_dev/utils/<br/>Utility functions"]
    Python["Python utilities<br/>Shared across recipes"]
    
    CommonRoot --> SPSVS
    CommonRoot --> Utils
    CommonRoot --> Python
    
    SPSVS --> FeatGen["feature_generation.sh<br/>Stage 1"]
    SPSVS --> TrainTL["train_timelag.sh<br/>Stage 2"]
    SPSVS --> TrainDur["train_duration.sh<br/>Stage 3"]
    SPSVS --> TrainAc["train_acoustic.sh<br/>Stage 4"]
    SPSVS --> Synth["synthesis.sh<br/>Stage 6"]
    SPSVS --> PrepPF["prepare_postfilter.sh<br/>Stage 7"]
    SPSVS --> TrainPF["train_postfilter.sh<br/>Stage 8"]
    SPSVS --> PrepVoc["prepare_voc_features.sh<br/>Stage 9"]
    SPSVS --> Anasyn["anasyn.sh<br/>Stage 12"]
    SPSVS --> Pack["pack_model.sh<br/>Stage 99"]
    
    Python --> ScalerConv["scaler_joblib2npy.py<br/>Scaler conversion"]
    Python --> ScalerVoc["scaler_joblib2npy_voc.py<br/>Vocoder scaler conversion"]
    Python --> CleanCkpt["clean_checkpoint_state.py<br/>Checkpoint cleanup"]
    Python --> ExtractStatic["extract_static_scaler.py<br/>Static feature scaler"]
```

### Stage Script Workflow

Each stage script follows a common pattern:

```mermaid
graph LR
    Check["Check prerequisites<br/>(files exist, vars set)"]
    Config["Load config<br/>(Hydra --config-dir)"]
    Invoke["Invoke NNSVS binary<br/>(nnsvs/bin/*.py)"]
    PostProcess["Post-process outputs<br/>(copy, convert)"]
    
    Check --> Config
    Config --> Invoke
    Invoke --> PostProcess
```

### Key Common Scripts

**feature_generation.sh:**

Extracts and normalizes features for all models:

- Calls `nnsvs/bin/prepare_features.py` for each dataset
- Fits scalers using `nnsvs/bin/fit_scaler.py`
- Applies normalization with `nnsvs-preprocess-normalize`
- Creates `dump_org_dir/` (unnormalized) and `dump_norm_dir/` (normalized)

**train_*.sh Scripts:**

Execute model training with Hydra configuration:

- Load model/train/data configs from `conf/`
- Support Optuna hyperparameter search via `hydra_optuna_sweeper_args`
- Handle checkpoint resumption from `pretrained_expdir`
- Save outputs to `exp/${model_name}/`

**pack_model.sh:**

Packages trained models for deployment:

- Converts joblib scalers to numpy arrays
- Cleans checkpoints (removes optimizer state)
- Copies model YAML configurations
- Creates unified `packed_models/` directory

**Sources:** [recipes/_common/spsvs/feature_generation.sh:1-72](), [recipes/_common/spsvs/pack_model.sh:1-79](), [recipes/_common/spsvs/run_common_steps_dev.sh:1-162]()

---

## Stage Execution Flow

### How run.sh Executes Stages

```mermaid
graph TB
    RunSh["run.sh invoked<br/>with --stage and --stop-stage"]
    
    CheckRange{"stage <= current <= stop_stage?"}
    
    Stage1["if stage <= 1 && stop >= 1<br/>source feature_generation.sh"]
    Stage2["if stage <= 2 && stop >= 2<br/>source train_timelag.sh"]
    Stage3["if stage <= 3 && stop >= 3<br/>source train_duration.sh"]
    Stage4["if stage <= 4 && stop >= 4<br/>source train_acoustic.sh"]
    Stage6["if stage <= 6 && stop >= 6<br/>source synthesis.sh"]
    Stage99["if stage <= 99 && stop >= 99<br/>source pack_model.sh"]
    
    RunSh --> CheckRange
    CheckRange -->|Stage 1| Stage1
    CheckRange -->|Stage 2| Stage2
    CheckRange -->|Stage 3| Stage3
    CheckRange -->|Stage 4| Stage4
    CheckRange -->|Stage 6| Stage6
    CheckRange -->|Stage 99| Stage99
    
    Stage1 --> Complete1["Features in dump/"]
    Stage2 --> Complete2["Timelag model in exp/"]
    Stage3 --> Complete3["Duration model in exp/"]
    Stage4 --> Complete4["Acoustic model in exp/"]
    Stage6 --> Complete6["Waveforms in exp/synthesis_*/"]
    Stage99 --> Complete99["Packed model in packed_models/"]
```

### Common Patterns in Stage Scripts

All stage scripts in `_common/spsvs/` follow these patterns:

**1. Configuration Loading:**

```bash
# Check if local config directory exists, otherwise use global
if [ -d conf/train_acoustic ]; then
    ext="--config-dir conf/train_acoustic"
else
    ext=""
fi
```

**2. Checkpoint Handling:**

```bash
# Resume from pretrained checkpoint if specified
if [ ! -z "${pretrained_expdir}" ]; then
    resume_checkpoint=$pretrained_expdir/${acoustic_model}/latest.pth
else
    resume_checkpoint=
fi
```

**3. Hydra Invocation:**

```bash
# Run with Hydra configs
xrun python $NNSVS_ROOT/nnsvs/bin/train_acoustic.py $ext \
    model=$acoustic_model train=$acoustic_train data=$acoustic_data \
    data.train_no_dev.in_dir=$dump_norm_dir/$train_set/in_acoustic \
    train.out_dir=$expdir/${acoustic_model} \
    train.resume.checkpoint=$resume_checkpoint
```

**4. Optuna Integration:**

```bash
# Hyperparameter search if configured
if [[ ${acoustic_hydra_optuna_sweeper_args+x} && ! -z $acoustic_hydra_optuna_sweeper_args ]]; then
    hydra_opt="-m ${acoustic_hydra_optuna_sweeper_args}"
    post_args="mlflow.enabled=true"
else
    hydra_opt=""
fi
```

**Sources:** [recipes/_common/spsvs/run_common_steps_dev.sh:5-162](), [recipes/_common/spsvs/train_postfilter.sh:1-46](), [recipes/_common/spsvs/feature_generation.sh:15-72]()

---

## Variable Naming Conventions

### Key Variable Categories

Recipes use consistent variable naming throughout:

**Path Variables:**

| Variable | Example | Purpose |
|----------|---------|---------|
| `NNSVS_ROOT` | `../../..` | NNSVS repository root |
| `NNSVS_COMMON_ROOT` | `$NNSVS_ROOT/recipes/_common/spsvs` | Common scripts location |
| `db_root` | `/data/singing/nit-song070` | Database root directory |
| `dump_org_dir` | `dump/yoko/org` | Unnormalized features |
| `dump_norm_dir` | `dump/yoko/norm` | Normalized features |
| `expdir` | `exp/yoko` | Experiment output directory |

**Model Selection:**

| Variable | Example | References |
|----------|---------|------------|
| `timelag_model` | `timelag_mdn` | `conf/train/timelag/model/timelag_mdn.yaml` |
| `duration_model` | `duration_mdn` | `conf/train/duration/model/duration_mdn.yaml` |
| `acoustic_model` | `acoustic_npss` | `conf/train_acoustic/acoustic/model/acoustic_npss.yaml` |
| `postfilter_model` | `postfilter_merged` | Model directory in `exp/` |
| `vocoder_model` | `hn-sinc-nsf_sr48k_pwgD` | `conf/train_parallel_wavegan/*.yaml` |

**Feature Types:**

| Variable | Example | References |
|----------|---------|------------|
| `timelag_features` | `timelag_linguistic` | `conf/prepare_features/timelag/*.yaml` |
| `duration_features` | `duration_linguistic_position` | `conf/prepare_features/duration/*.yaml` |
| `acoustic_features` | `acoustic_world_static_only` | `conf/prepare_features/acoustic/*.yaml` |

**Checkpoint Selection:**

| Variable | Default | Purpose |
|----------|---------|---------|
| `timelag_eval_checkpoint` | `best_loss.pth` | Timelag checkpoint for synthesis |
| `duration_eval_checkpoint` | `best_loss.pth` | Duration checkpoint for synthesis |
| `acoustic_eval_checkpoint` | `latest.pth` | Acoustic checkpoint for synthesis |
| `postfilter_eval_checkpoint` | `latest.pth` | Postfilter checkpoint |
| `vocoder_eval_checkpoint` | (auto-detected) | Vocoder checkpoint |

**Sources:** [recipes/_common/spsvs/run_common_steps_dev.sh:80-162](), [recipes/_common/spsvs/anasyn.sh:10-24]()

---

## Summary

The recipe system provides a standardized, reproducible framework for SVS development:

- **run.sh** orchestrates the complete workflow through numbered stages
- **config.yaml** centralizes recipe-level configuration with command-line override support
- **conf/** contains hierarchical Hydra configurations for models, training, and features
- **_common/** provides reusable scripts shared across recipes
- All scripts follow consistent naming conventions and patterns

This structure enables easy experimentation (change model in `config.yaml`), reproducibility (version control YAML configs), and code reuse (shared common scripts).

For step-by-step stage details, see [Stage-by-Stage Workflow](#6.2). For creating deployable models, see [Model Packaging](#6.3).

---

# Page: Stage-by-Stage Workflow

# Stage-by-Stage Workflow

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
- [nnsvs/version.py](nnsvs/version.py)
- [recipes/_common/clean_checkpoint_state.py](recipes/_common/clean_checkpoint_state.py)
- [recipes/_common/scaler_joblib2npy_voc.py](recipes/_common/scaler_joblib2npy_voc.py)
- [recipes/_common/spsvs/anasyn.sh](recipes/_common/spsvs/anasyn.sh)
- [recipes/_common/spsvs/extract_static_scaler.py](recipes/_common/spsvs/extract_static_scaler.py)
- [recipes/_common/spsvs/feature_generation.sh](recipes/_common/spsvs/feature_generation.sh)
- [recipes/_common/spsvs/feature_generation2.sh](recipes/_common/spsvs/feature_generation2.sh)
- [recipes/_common/spsvs/multidb_feature_generation.sh](recipes/_common/spsvs/multidb_feature_generation.sh)
- [recipes/_common/spsvs/pack_model.sh](recipes/_common/spsvs/pack_model.sh)
- [recipes/_common/spsvs/prepare_postfilter.sh](recipes/_common/spsvs/prepare_postfilter.sh)
- [recipes/_common/spsvs/prepare_voc_features.sh](recipes/_common/spsvs/prepare_voc_features.sh)
- [recipes/_common/spsvs/run_common_steps_dev.sh](recipes/_common/spsvs/run_common_steps_dev.sh)
- [recipes/_common/spsvs/scaler_joblib2npy_voc.py](recipes/_common/spsvs/scaler_joblib2npy_voc.py)
- [recipes/_common/spsvs/synthesis.sh](recipes/_common/spsvs/synthesis.sh)
- [recipes/_common/spsvs/train_postfilter.sh](recipes/_common/spsvs/train_postfilter.sh)

</details>



## Purpose and Scope

This page provides a detailed walkthrough of each numbered stage in the NNSVS recipe system, explaining what scripts are executed, what data flows between stages, and what outputs are produced. This covers the practical execution of recipes from raw data to packaged models.

For information about recipe structure and configuration files, see [Recipe Structure](#6.1). For details on the final packaging format, see [Model Packaging](#6.3).

---

## Stage Execution Overview

Recipes are organized into numbered stages that execute sequentially. The basic invocation is:

```bash
CUDA_VISIBLE_DEVICES=0 ./run.sh --stage <start> --stop-stage <end>
```

**Main Stage Flow Diagram**

```mermaid
graph TB
    Stage0["Stage 0: Data Preparation<br/>MusicXML/UST → Labels<br/>Segmentation<br/>Train/Dev/Test Split"]
    Stage1["Stage 1: Feature Generation<br/>feature_generation.sh<br/>Extract acoustic/linguistic features<br/>Fit scalers"]
    Stage2["Stage 2: Train Timelag<br/>train_timelag.sh<br/>nnsvs/bin/train.py"]
    Stage3["Stage 3: Train Duration<br/>train_duration.sh<br/>nnsvs/bin/train.py"]
    Stage4["Stage 4: Train Acoustic<br/>train_acoustic.sh<br/>nnsvs/bin/train_acoustic.py"]
    Stage6["Stage 6: Synthesis<br/>synthesis.sh<br/>nnsvs/bin/synthesis.py"]
    Stage99["Stage 99: Pack Models<br/>pack_model.sh<br/>Create deployment package"]
    
    Stage0 --> Stage1
    Stage1 --> Stage2
    Stage1 --> Stage3
    Stage1 --> Stage4
    Stage2 --> Stage6
    Stage3 --> Stage6
    Stage4 --> Stage6
    Stage6 --> Stage99
    Stage2 --> Stage99
    Stage3 --> Stage99
    Stage4 --> Stage99
```

Sources: [recipes/_common/spsvs/run_common_steps_dev.sh:1-76](), [docs/recipes.rst:1-402]()

---

## Stage 0: Data Preparation

**Purpose**: Convert musical scores to HTS labels, segment audio, and split data into train/dev/test sets.

**Implementation**: Recipe-specific, typically in `run.sh` before stage 1.

**Key Operations**:
- Convert MusicXML/UST files to HTS-style full-context labels using `pysinsy` or `utaupy`
- Segment long singing recordings into shorter utterances
- Create utterance lists: `data/list/train_no_dev.list`, `data/list/dev.list`, `data/list/eval.list`

**Output Structure**:
```
data/
├── list/
│   ├── train_no_dev.list
│   ├── dev.list
│   └── eval.list
├── timelag/
│   ├── label_phone_score/  # Score-based labels
│   └── label_phone_align/  # Aligned labels
├── duration/
│   └── label_phone_align/
└── acoustic/
    ├── wav/
    └── label_phone_align/
```

Sources: [docs/recipes.rst:104-114]()

---

## Stage 1: Feature Generation

**Script**: [recipes/_common/spsvs/feature_generation.sh:1-72]()

**Command Executed**:
```bash
python $NNSVS_ROOT/nnsvs/bin/prepare_features.py \
    utt_list=data/list/$s.list \
    out_dir=$dump_org_dir/$s/ \
    question_path=$question_path \
    timelag=$timelag_features \
    duration=$duration_features \
    acoustic=$acoustic_features \
    acoustic.sample_rate=$sample_rate
```

**Feature Extraction Process**

```mermaid
graph LR
    Labels["HTS Labels<br/>data/*/label_phone_*"]
    Audio["Audio Files<br/>data/acoustic/wav"]
    PrepFeats["prepare_features.py"]
    
    subgraph "Feature Types"
        TimelagIn["in_timelag/<br/>Linguistic features"]
        TimelagOut["out_timelag/<br/>Timelag targets"]
        DurationIn["in_duration/<br/>Linguistic features"]
        DurationOut["out_duration/<br/>Duration targets"]
        AcousticIn["in_acoustic/<br/>Linguistic features"]
        AcousticOut["out_acoustic/<br/>MGC/F0/VUV/BAP"]
    end
    
    Labels --> PrepFeats
    Audio --> PrepFeats
    PrepFeats --> TimelagIn
    PrepFeats --> TimelagOut
    PrepFeats --> DurationIn
    PrepFeats --> DurationOut
    PrepFeats --> AcousticIn
    PrepFeats --> AcousticOut
```

**Scaler Fitting and Normalization**:

The script fits scalers on training data and applies normalization:

```bash
# Fit scalers (MinMaxScaler for inputs, StandardScaler for outputs)
find $dump_org_dir/$train_set/${inout}_${typ} -name "*feats.npy" > train_list.txt
python $NNSVS_ROOT/nnsvs/bin/fit_scaler.py \
    list_path=train_list.txt \
    scaler._target_=$scaler_class \
    out_path=$scaler_path

# Apply normalization to all datasets
nnsvs-preprocess-normalize \
    in_dir=$dump_org_dir/$s/${inout}_${typ}/ \
    scaler_path=$dump_org_dir/${inout}_${typ}_scaler.joblib \
    out_dir=$dump_norm_dir/$s/${inout}_${typ}/
```

**Output Directory Structure**:
```
dump/<speaker>/
├── org/  # Unnormalized features
│   ├── train_no_dev/
│   │   ├── in_timelag/*.npy
│   │   ├── out_timelag/*.npy
│   │   ├── in_duration/*.npy
│   │   ├── out_duration/*.npy
│   │   ├── in_acoustic/*.npy
│   │   └── out_acoustic/*.npy
│   ├── dev/
│   └── eval/
└── norm/  # Normalized features
    ├── in_timelag_scaler.joblib
    ├── out_timelag_scaler.joblib
    ├── in_duration_scaler.joblib
    ├── out_duration_scaler.joblib
    ├── in_acoustic_scaler.joblib
    ├── out_acoustic_scaler.joblib
    ├── train_no_dev/
    │   ├── in_timelag/*.npy
    │   ├── out_timelag/*.npy
    │   ├── in_duration/*.npy
    │   ├── out_duration/*.npy
    │   ├── in_acoustic/*.npy
    │   └── out_acoustic/*.npy
    ├── dev/
    └── eval/
```

Sources: [recipes/_common/spsvs/feature_generation.sh:1-72](), [docs/recipes.rst:119-183]()

---

## Stage 2: Train Timelag Model

**Script**: Recipe-specific `train_timelag.sh`

**Command Executed**:
```bash
python $NNSVS_ROOT/nnsvs/bin/train.py \
    model=$timelag_model \
    train=$timelag_train \
    data=$timelag_data \
    data.train_no_dev.in_dir=$dump_norm_dir/$train_set/in_timelag \
    data.train_no_dev.out_dir=$dump_norm_dir/$train_set/out_timelag \
    data.dev.in_dir=$dump_norm_dir/$dev_set/in_timelag \
    data.dev.out_dir=$dump_norm_dir/$dev_set/out_timelag \
    data.in_scaler_path=$dump_norm_dir/in_timelag_scaler.joblib \
    data.out_scaler_path=$dump_norm_dir/out_timelag_scaler.joblib \
    train.out_dir=$expdir/$timelag_model \
    train.log_dir=tensorboard/${expname}_${timelag_model}
```

**Training Configuration Hierarchy**:
- `model=$timelag_model`: From `conf/train/timelag/model/*.yaml`
- `train=$timelag_train`: From `conf/train/timelag/train/*.yaml`
- `data=$timelag_data`: From `conf/train/timelag/data/*.yaml`

**Output Structure**:
```
exp/<speaker>/<timelag_model>/
├── model.yaml           # Model architecture config
├── config.yaml          # Full training config
├── best_loss.pth        # Best checkpoint by dev loss
├── latest.pth           # Latest checkpoint
└── epoch*.pth           # Intermediate checkpoints
```

**Common Models**: `MDNv2`, `VariancePredictor` (with `use_mdn=True`)

Sources: [docs/recipes.rst:184-224](), [docs/how_to_choose_model.rst:9-16]()

---

## Stage 3: Train Duration Model

**Script**: Recipe-specific `train_duration.sh`

**Command Executed**: Similar to Stage 2, but for duration:

```bash
python $NNSVS_ROOT/nnsvs/bin/train.py \
    model=$duration_model \
    train=$duration_train \
    data=$duration_data \
    data.train_no_dev.in_dir=$dump_norm_dir/$train_set/in_duration \
    data.train_no_dev.out_dir=$dump_norm_dir/$train_set/out_duration \
    ...
```

**Output Structure**: Same as Stage 2, in `exp/<speaker>/<duration_model>/`

**Common Models**: `MDNv2`, `VariancePredictor` (with `use_mdn=True`)

Sources: [docs/recipes.rst:225-253](), [docs/how_to_choose_model.rst:18-25]()

---

## Stage 4: Train Acoustic Model

**Script**: Recipe-specific `train_acoustic.sh`

**Command Executed**:
```bash
python $NNSVS_ROOT/nnsvs/bin/train_acoustic.py \
    model=$acoustic_model \
    train=$acoustic_train \
    data=$acoustic_data \
    data.train_no_dev.in_dir=$dump_norm_dir/$train_set/in_acoustic \
    data.train_no_dev.out_dir=$dump_norm_dir/$train_set/out_acoustic \
    ...
```

**Note**: Uses `train_acoustic.py` instead of `train.py` (as of v0.1.0, renamed from `train_resf0.py`)

**Key Training Parameters**:
- `batch_max_frames`: Auto-adjusts batch size for GPU memory efficiency
- `use_amp`: Mixed precision training
- `pitch_reg_weight`: Pitch regularization weight for residual F0 models

**Output Structure**: Same as Stage 2, in `exp/<speaker>/<acoustic_model>/`

**Common Models**: 
- Simple: `Conv1dResnet` with `use_mdn=True`
- Advanced: `NPSSMultistreamParametricModel` (multi-stream autoregressive)
- Diffusion: `GaussianDiffusion` models

Sources: [docs/recipes.rst:254-288](), [docs/update_guide.rst:16-17](), [docs/how_to_choose_model.rst:27-43]()

---

## Stage 5: Generate Features (Optional)

**Purpose**: Generate features from trained models for inspection.

**Note**: This stage is often skipped in favor of going directly to Stage 6 (synthesis).

Sources: [docs/recipes.rst:289-303]()

---

## Stage 6: Synthesis Waveforms

**Script**: [recipes/_common/spsvs/synthesis.sh:1-69]()

**Command Executed**:
```bash
python $NNSVS_ROOT/nnsvs/bin/synthesis.py \
    synthesis=$synthesis \
    synthesis.sample_rate=$sample_rate \
    synthesis.qst=$question_path \
    synthesis.ground_truth_duration=$ground_truth_duration \
    timelag.checkpoint=$expdir/${timelag_model}/$timelag_eval_checkpoint \
    timelag.in_scaler_path=$dump_norm_dir/in_timelag_scaler.joblib \
    timelag.out_scaler_path=$dump_norm_dir/out_timelag_scaler.joblib \
    timelag.model_yaml=$expdir/${timelag_model}/model.yaml \
    duration.checkpoint=$expdir/${duration_model}/$duration_eval_checkpoint \
    duration.in_scaler_path=$dump_norm_dir/in_duration_scaler.joblib \
    duration.out_scaler_path=$dump_norm_dir/out_duration_scaler.joblib \
    duration.model_yaml=$expdir/${duration_model}/model.yaml \
    acoustic.checkpoint=$expdir/${acoustic_model}/$acoustic_eval_checkpoint \
    acoustic.in_scaler_path=$dump_norm_dir/in_acoustic_scaler.joblib \
    acoustic.out_scaler_path=$dump_norm_dir/out_acoustic_scaler.joblib \
    acoustic.model_yaml=$expdir/${acoustic_model}/model.yaml \
    vocoder.checkpoint=$vocoder_eval_checkpoint \
    utt_list=./data/list/$s.list \
    in_dir=data/acoustic/$input/ \
    out_dir=$expdir/$dst_name/$s/$input
```

**Synthesis Pipeline**:

```mermaid
graph LR
    Labels["HTS Labels<br/>label_phone_score or<br/>label_phone_align"]
    
    subgraph "Loaded Models & Scalers"
        TLModel["timelag_model.pth<br/>+ scalers"]
        DurModel["duration_model.pth<br/>+ scalers"]
        AcModel["acoustic_model.pth<br/>+ scalers"]
        VocModel["vocoder_model.pth<br/>(optional)"]
    end
    
    subgraph "Generation Steps"
        PredTL["predict_timelag()<br/>Adjust note onsets"]
        PredDur["predict_duration()<br/>Phoneme durations"]
        PredAc["predict_acoustic()<br/>MGC/F0/VUV/BAP"]
        PredWav["predict_waveform()<br/>WORLD or neural vocoder"]
    end
    
    Labels --> TLModel
    TLModel --> PredTL
    PredTL --> DurModel
    DurModel --> PredDur
    PredDur --> AcModel
    AcModel --> PredAc
    PredAc --> VocModel
    VocModel --> PredWav
    PredWav --> WAV["output.wav"]
```

**Output Structure**:
```
exp/<speaker>/synthesis_<timelag>_<duration>_<acoustic>_<vocoder>/<dataset>/
├── label_phone_score/    # From musical score
│   ├── *.lab              # Adjusted labels
│   ├── *.wav              # Synthesized audio
│   └── *.png              # Spectrograms (if enabled)
└── label_phone_align/    # From aligned labels (ground truth timing)
    ├── *.lab
    ├── *.wav
    └── *.png
```

Sources: [recipes/_common/spsvs/synthesis.sh:1-69](), [docs/recipes.rst:304-317]()

---

## Advanced Stages

### Stage 7: Prepare Post-filter Features

**Script**: [recipes/_common/spsvs/prepare_postfilter.sh:1-65]()

**Purpose**: Generate input features for post-filter training from acoustic model predictions.

**Key Steps**:

1. Extract static scaler from acoustic model's output scaler:
```bash
python $NNSVS_COMMON_ROOT/extract_static_scaler.py \
    $dump_norm_dir/out_acoustic_scaler.joblib \
    $expdir/$acoustic_model/model.yaml \
    $dump_norm_dir/out_acoustic_static_scaler.joblib
```

2. Generate static features using trained acoustic model:
```bash
python $NNSVS_ROOT/nnsvs/bin/gen_static_features.py \
    model.checkpoint=$expdir/$acoustic_model/${acoustic_eval_checkpoint} \
    model.model_yaml=$expdir/$acoustic_model/model.yaml \
    out_scaler_path=$dump_norm_dir/out_acoustic_scaler.joblib \
    in_dir=$dump_norm_dir/$s/in_acoustic/ \
    gt_dir=$dump_norm_dir/$s/out_acoustic/ \
    out_dir=$expdir/$acoustic_model/org/$s/in_postfilter \
    gta=true mgc2sp=true
```

3. Normalize post-filter input features:
```bash
nnsvs-preprocess-normalize \
    in_dir=$expdir/$acoustic_model/org/$s/in_postfilter \
    scaler_path=$scaler_path \
    out_dir=$expdir/$acoustic_model/norm/$s/in_postfilter
```

**Output Structure**:
```
exp/<speaker>/<acoustic_model>/
├── norm/
│   ├── train_no_dev/in_postfilter/*.npy
│   ├── dev/in_postfilter/*.npy
│   ├── eval/in_postfilter/*.npy
│   └── in_postfilter_scaler.joblib
└── org/
    └── <dataset>/in_postfilter/*.npy

dump/<speaker>/norm/
└── <dataset>/out_postfilter/*.npy  # Ground truth static features
```

Sources: [recipes/_common/spsvs/prepare_postfilter.sh:1-65](), [docs/train_postfilters.rst:49-141]()

---

### Stage 8: Train Post-filter

**Script**: [recipes/_common/spsvs/train_postfilter.sh:1-46]()

**Command Executed**:
```bash
python $NNSVS_ROOT/nnsvs/bin/train_postfilter.py \
    model=$postfilter_model \
    train=$postfilter_train \
    data=$postfilter_data \
    data.train_no_dev.in_dir=$expdir/$acoustic_model/norm/$train_set/in_postfilter \
    data.train_no_dev.out_dir=$dump_norm_dir/$train_set/out_postfilter \
    data.dev.in_dir=$expdir/$acoustic_model/norm/$dev_set/in_postfilter \
    data.dev.out_dir=$dump_norm_dir/$dev_set/out_postfilter \
    data.in_scaler_path=$expdir/$acoustic_model/norm/in_postfilter_scaler.joblib \
    data.out_scaler_path=$dump_norm_dir/out_postfilter_scaler.joblib \
    train.out_dir=$expdir/${postfilter_model} \
    train.log_dir=tensorboard/${expname}_${postfilter_model}
```

**Training Type**: GAN-based adversarial training

**Output Structure**:
```
exp/<speaker>/<postfilter_model>/
├── model.yaml           # Generator + Discriminator configs
├── config.yaml
├── best_loss.pth        # Generator checkpoint
├── best_loss_D.pth      # Discriminator checkpoint
├── latest.pth
└── latest_D.pth
```

**Common Models**: `Conv2dPostFilter`, `MultistreamPostFilter`

Sources: [recipes/_common/spsvs/train_postfilter.sh:1-46](), [docs/train_postfilters.rst:143-288]()

---

### Stage 9: Prepare Vocoder Features

**Script**: [recipes/_common/spsvs/prepare_voc_features.sh:1-70]()

**Purpose**: Extract static-only features from acoustic features for vocoder training.

**Key Steps**:

1. Prepare vocoder input features (static features only):
```bash
python $NNSVS_ROOT/nnsvs/bin/prepare_voc_features.py \
    acoustic=$acoustic_features \
    in_dir=$dump_norm_dir/$s/out_acoustic/ \
    out_dir=$dump_norm_dir/$s/in_vocoder \
    utt_list=data/list/$s.list
```

2. Convert joblib scaler to numpy format for vocoder:
```bash
python $NNSVS_COMMON_ROOT/scaler_joblib2npy_voc.py \
    $dump_norm_dir/out_acoustic_scaler.joblib \
    $dump_norm_dir/ \
    --sample_rate $sample_rate \
    --feature_type $feature_type
```

**Output Structure**:
```
dump/<speaker>/norm/
├── <dataset>/in_vocoder/
│   ├── *-feats.npy     # Static features: [mgc, lf0, vuv, bap]
│   └── *-wave.npy      # Raw waveform
├── in_vocoder_scaler_mean.npy
├── in_vocoder_scaler_scale.npy
└── in_vocoder_scaler_var.npy
```

**Note**: The script outputs F0 statistics that may need to be manually set in vocoder configs:
```
out_lf0_mean: 5.9012025218118325
out_lf0_scale: 0.2378365181913869
```

Sources: [recipes/_common/spsvs/prepare_voc_features.sh:1-70](), [recipes/_common/scaler_joblib2npy_voc.py:1-118]()

---

### Stage 10: Train PWG Vocoder

**Script**: Defined inline in [recipes/_common/spsvs/run_common_steps_dev.sh:45-59]()

**Command Executed**:
```bash
# Copy normalization stats to experiment directory
mkdir -p $expdir/$vocoder_model
cp -v $dump_norm_dir/in_vocoder*.npy $expdir/$vocoder_model

# Train using parallel_wavegan
parallel-wavegan-train \
    --config conf/train_parallel_wavegan/${vocoder_model}.yaml \
    --train-dumpdir $dump_norm_dir/$train_set/in_vocoder \
    --dev-dumpdir $dump_norm_dir/$dev_set/in_vocoder/ \
    --outdir $expdir/$vocoder_model \
    $extra_args  # Optional: --resume for fine-tuning
```

**Config Location**: `conf/train_parallel_wavegan/<vocoder_model>.yaml`

**Output Structure**:
```
exp/<speaker>/<vocoder_model>/
├── config.yml                  # PWG config
├── checkpoint-*.pkl            # Model checkpoints
├── in_vocoder_scaler_*.npy     # Copied normalization stats
├── predictions/                # Generated samples during training
└── train.log
```

**Common Models**: `hn-sinc-nsf`, `parallel_wavegan`, `hifigan`

Sources: [recipes/_common/spsvs/run_common_steps_dev.sh:45-59](), [docs/train_vocoders.rst:1-263]()

---

### Stage 11: Train uSFGAN Vocoder

**Script**: Recipe-specific `train_usfgan.sh`

**Purpose**: Train uSFGAN (Unified Source-Filter GAN) neural vocoder.

**Output Structure**: Similar to Stage 10, but with `config.yaml` instead of `config.yml`.

Sources: [recipes/_common/spsvs/run_common_steps_dev.sh:61-64](), [docs/train_usfgan.rst:1-11]()

---

### Stage 12: Analysis-Synthesis

**Script**: [recipes/_common/spsvs/anasyn.sh:1-48]()

**Purpose**: Synthesize waveforms directly from extracted features (ground truth features) using trained vocoder.

**Command Executed**:
```bash
python $NNSVS_ROOT/nnsvs/bin/anasyn.py \
    synthesis=$synthesis \
    synthesis.sample_rate=$sample_rate \
    acoustic.model_yaml=$expdir/${acoustic_model}/model.yaml \
    vocoder.checkpoint=$vocoder_eval_checkpoint \
    utt_list=./data/list/$s.list \
    in_dir=$dump_org_dir/$s/out_acoustic \
    out_dir=$expdir/$dst_name/$s/
```

**Use Case**: Verify vocoder quality by removing acoustic model prediction errors from the equation.

**Output**: `exp/<speaker>/anasyn_<vocoder>/<dataset>/*.wav`

Sources: [recipes/_common/spsvs/anasyn.sh:1-48]()

---

### Stage 13: Train SiFiGAN Vocoder

**Script**: Recipe-specific `train_sifigan.sh`

**Purpose**: Train SiFiGAN (Sine-Filtered GAN) neural vocoder.

Sources: [recipes/_common/spsvs/run_common_steps_dev.sh:71-74]()

---

## Stage 99: Pack Models for Deployment

**Script**: [recipes/_common/spsvs/pack_model.sh:1-79]()

**Invocation**: From [recipes/_common/spsvs/run_common_steps_dev.sh:77-162]()

**Purpose**: Package all trained models, scalers, and configs into a single directory for deployment.

**Packed Model Structure Diagram**:

```mermaid
graph TB
    subgraph "Input Files"
        TLCheckpoint["exp/<timelag_model>/<checkpoint>.pth"]
        DurCheckpoint["exp/<duration_model>/<checkpoint>.pth"]
        AcCheckpoint["exp/<acoustic_model>/<checkpoint>.pth"]
        PFCheckpoint["exp/<postfilter_model>/<checkpoint>.pth"]
        VocCheckpoint["exp/<vocoder_model>/<checkpoint>.pkl"]
        Scalers["dump/norm/*_scaler.joblib"]
        QST["<question_path>/qst.hed"]
    end
    
    subgraph "Processing Scripts"
        CleanCkpt["clean_checkpoint_state.py<br/>Remove optimizer states"]
        Joblib2Npy["scaler_joblib2npy.py<br/>Convert scalers to .npy"]
    end
    
    subgraph "Packed Model Directory"
        ConfigYAML["config.yaml<br/>Global synthesis config"]
        ModelFiles["timelag_model.pth<br/>timelag_model.yaml<br/>duration_model.pth<br/>duration_model.yaml<br/>acoustic_model.pth<br/>acoustic_model.yaml<br/>postfilter_model.pth*<br/>postfilter_model.yaml*<br/>vocoder_model.pth*<br/>vocoder_model.yaml*"]
        ScalerFiles["in_*_scaler_min.npy<br/>in_*_scaler_scale.npy<br/>out_*_scaler_mean.npy<br/>out_*_scaler_scale.npy<br/>out_*_scaler_var.npy"]
        HedFile["qst.hed"]
    end
    
    TLCheckpoint --> CleanCkpt
    DurCheckpoint --> CleanCkpt
    AcCheckpoint --> CleanCkpt
    PFCheckpoint --> CleanCkpt
    VocCheckpoint --> CleanCkpt
    Scalers --> Joblib2Npy
    
    CleanCkpt --> ModelFiles
    Joblib2Npy --> ScalerFiles
    QST --> HedFile
    
    ModelFiles --> ConfigYAML
    ScalerFiles --> ConfigYAML
    HedFile --> ConfigYAML
```

**Key Steps**:

1. **Clean Checkpoints**: Remove optimizer states to reduce file size
```bash
python $NNSVS_COMMON_ROOT/clean_checkpoint_state.py \
    $expdir/${timelag_model}/$timelag_eval_checkpoint \
    $dst_dir/timelag_model.pth
```

2. **Convert Scalers**: Convert joblib scalers to numpy arrays
```bash
python $NNSVS_COMMON_ROOT/scaler_joblib2npy.py \
    $dump_norm_dir/${inout}_${typ}_scaler.joblib \
    $dst_dir
```

3. **Copy Model Configs**: Copy YAML model definitions
```bash
cp $expdir/${timelag_model}/model.yaml $dst_dir/timelag_model.yaml
```

4. **Generate Global Config**: Create `config.yaml` with synthesis settings
```yaml
# Global configs
sample_rate: 48000
frame_period: 5
log_f0_conditioning: true
use_world_codec: true
feature_type: world

# Model-specific synthesis configs
timelag:
    allowed_range: [-20, 20]
    allowed_range_rest: [-40, 40]
    force_clip_input_features: true
duration:
    force_clip_input_features: true
acoustic:
    subphone_features: coarse_coding
    force_clip_input_features: true
    relative_f0: true
```

**Output Directory Naming**:
```
packed_models/${expname}_${timelag_model}_${duration_model}_${acoustic_model}_${vocoder_config_name}
```

**Complete Packed Model Contents**:

| File Pattern | Purpose |
|--------------|---------|
| `config.yaml` | Global synthesis configuration |
| `qst.hed` | Question file for linguistic features |
| `timelag_model.pth` | Timelag model parameters |
| `timelag_model.yaml` | Timelag model architecture |
| `duration_model.pth` | Duration model parameters |
| `duration_model.yaml` | Duration model architecture |
| `acoustic_model.pth` | Acoustic model parameters |
| `acoustic_model.yaml` | Acoustic model architecture |
| `postfilter_model.pth` | Post-filter parameters (optional) |
| `postfilter_model.yaml` | Post-filter architecture (optional) |
| `vocoder_model.pth` | Vocoder parameters (optional) |
| `vocoder_model.yaml` | Vocoder configuration (optional) |
| `in_timelag_scaler_min.npy` | Input scaler min values |
| `in_timelag_scaler_scale.npy` | Input scaler scale values |
| `out_timelag_scaler_mean.npy` | Output scaler mean values |
| `out_timelag_scaler_scale.npy` | Output scaler scale values |
| `out_timelag_scaler_var.npy` | Output scaler variance values |
| *(repeat for duration, acoustic, postfilter)* | |
| `in_vocoder_scaler_*.npy` | Vocoder input normalization (optional) |
| `kana2phonemes.table` | Phoneme conversion table (optional) |

**Usage**: Packed models are loaded via `SPSVS` class for inference (see [SPSVS Interface](#5.2)).

Sources: [recipes/_common/spsvs/pack_model.sh:1-79](), [recipes/_common/spsvs/run_common_steps_dev.sh:77-162](), [docs/recipes.rst:318-390]()

---

## Stage Dependency Summary

**Stage Dependency Table**:

| Stage | Requires | Produces | Can Skip? |
|-------|----------|----------|-----------|
| 0 | Raw data | HTS labels, audio segments | No |
| 1 | Stage 0 | Normalized features, scalers | No |
| 2 | Stage 1 | Timelag model checkpoint | No |
| 3 | Stage 1 | Duration model checkpoint | No |
| 4 | Stage 1 | Acoustic model checkpoint | No |
| 5 | Stages 2-4 | Generated features | Yes |
| 6 | Stages 2-4 | Synthesized waveforms | No (for eval) |
| 7 | Stage 4 | Post-filter input features | Yes |
| 8 | Stage 7 | Post-filter checkpoint | Yes |
| 9 | Stage 4 | Vocoder input features | Yes |
| 10 | Stage 9 | PWG vocoder checkpoint | Yes |
| 11 | Stage 9 | uSFGAN vocoder checkpoint | Yes |
| 12 | Stage 10/11 | Analysis-synthesis audio | Yes |
| 13 | Stage 9 | SiFiGAN vocoder checkpoint | Yes |
| 99 | Stages 2-4 (+7,8,9,10/11) | Packed model directory | For deployment |

**Minimum Training Path**: Stages 0 → 1 → 2 → 3 → 4 → 6 → 99

**Full Pipeline Path**: Stages 0 → 1 → 2 → 3 → 4 → 7 → 8 → 9 → 10/11 → 99

Sources: [recipes/_common/spsvs/run_common_steps_dev.sh:1-163](), [docs/recipes.rst:1-402]()

---

# Page: Model Packaging

# Model Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [neutrino_compat/README.md](neutrino_compat/README.md)
- [neutrino_compat/server.py](neutrino_compat/server.py)
- [nnsvs/pretrained/__init__.py](nnsvs/pretrained/__init__.py)
- [nnsvs/svs.py](nnsvs/svs.py)
- [recipes/_common/clean_checkpoint_state.py](recipes/_common/clean_checkpoint_state.py)
- [recipes/_common/scaler_joblib2npy_voc.py](recipes/_common/scaler_joblib2npy_voc.py)
- [recipes/_common/spsvs/anasyn.sh](recipes/_common/spsvs/anasyn.sh)
- [recipes/_common/spsvs/extract_static_scaler.py](recipes/_common/spsvs/extract_static_scaler.py)
- [recipes/_common/spsvs/feature_generation.sh](recipes/_common/spsvs/feature_generation.sh)
- [recipes/_common/spsvs/feature_generation2.sh](recipes/_common/spsvs/feature_generation2.sh)
- [recipes/_common/spsvs/multidb_feature_generation.sh](recipes/_common/spsvs/multidb_feature_generation.sh)
- [recipes/_common/spsvs/pack_model.sh](recipes/_common/spsvs/pack_model.sh)
- [recipes/_common/spsvs/prepare_postfilter.sh](recipes/_common/spsvs/prepare_postfilter.sh)
- [recipes/_common/spsvs/prepare_voc_features.sh](recipes/_common/spsvs/prepare_voc_features.sh)
- [recipes/_common/spsvs/run_common_steps_dev.sh](recipes/_common/spsvs/run_common_steps_dev.sh)
- [recipes/_common/spsvs/scaler_joblib2npy_voc.py](recipes/_common/spsvs/scaler_joblib2npy_voc.py)
- [recipes/_common/spsvs/synthesis.sh](recipes/_common/spsvs/synthesis.sh)
- [recipes/_common/spsvs/train_postfilter.sh](recipes/_common/spsvs/train_postfilter.sh)
- [tests/test_svs.py](tests/test_svs.py)

</details>



This page documents the model packaging system in NNSVS, which prepares trained models for deployment and distribution. Model packaging is the final stage (Stage 99) of the recipe workflow that consolidates all trained components, scalers, and configuration files into a standardized directory structure suitable for inference and sharing.

For information about using packed models for inference, see [SPSVS Interface](#5.2). For details on the recipe system workflow, see [Stage-by-Stage Workflow](#6.2).

## Purpose and Scope

Model packaging transforms the training artifacts scattered across experiment directories into a single, self-contained directory that can be:
- Loaded by the `SPSVS` or `NEUTRINO` inference engines
- Distributed to end users via the pretrained model registry
- Deployed to the FastAPI server for web-based synthesis
- Shared as a compressed archive

The packaging process involves:
1. Converting joblib-format scalers to numpy arrays
2. Cleaning model checkpoints to remove optimizer states
3. Copying model configurations and question files
4. Organizing all files in a standardized structure

**Sources:** [recipes/_common/spsvs/run_common_steps_dev.sh:77-162](), [recipes/_common/spsvs/pack_model.sh:1-79]()

## Packed Model Directory Structure

A packed model directory contains all components needed for singing voice synthesis:

```mermaid
graph TB
    PackedDir["packed_model/<br/>directory"]
    
    subgraph "Global Configuration"
        Config["config.yaml<br/>Global synthesis parameters"]
        QST["qst.hed<br/>HTS question set"]
        Table["kana2phonemes.table<br/>(optional, for UTAU)"]
    end
    
    subgraph "Timelag Model"
        TLModel["timelag_model.pth<br/>Model checkpoint"]
        TLConfig["timelag_model.yaml<br/>Model configuration"]
        TLInMin["in_timelag_scaler_min.npy"]
        TLInScale["in_timelag_scaler_scale.npy"]
        TLOutMean["out_timelag_scaler_mean.npy"]
        TLOutVar["out_timelag_scaler_var.npy"]
        TLOutScale["out_timelag_scaler_scale.npy"]
    end
    
    subgraph "Duration Model"
        DurModel["duration_model.pth"]
        DurConfig["duration_model.yaml"]
        DurInMin["in_duration_scaler_min.npy"]
        DurInScale["in_duration_scaler_scale.npy"]
        DurOutMean["out_duration_scaler_mean.npy"]
        DurOutVar["out_duration_scaler_var.npy"]
        DurOutScale["out_duration_scaler_scale.npy"]
    end
    
    subgraph "Acoustic Model"
        AcModel["acoustic_model.pth"]
        AcConfig["acoustic_model.yaml"]
        AcInMin["in_acoustic_scaler_min.npy"]
        AcInScale["in_acoustic_scaler_scale.npy"]
        AcOutMean["out_acoustic_scaler_mean.npy"]
        AcOutVar["out_acoustic_scaler_var.npy"]
        AcOutScale["out_acoustic_scaler_scale.npy"]
        LF0Model["lf0_model.pth<br/>(optional)"]
    end
    
    subgraph "Optional Components"
        PFModel["postfilter_model.pth<br/>(optional)"]
        PFConfig["postfilter_model.yaml"]
        PFOutMean["out_postfilter_scaler_mean.npy"]
        PFOutVar["out_postfilter_scaler_var.npy"]
        PFOutScale["out_postfilter_scaler_scale.npy"]
        
        VocModel["vocoder_model.pth<br/>(optional)"]
        VocConfig["vocoder_model.yaml"]
        VocInMean["in_vocoder_scaler_mean.npy"]
        VocInScale["in_vocoder_scaler_scale.npy"]
        VocInVar["in_vocoder_scaler_var.npy"]
    end
    
    PackedDir --> Config
    PackedDir --> QST
    PackedDir --> TLModel
    PackedDir --> DurModel
    PackedDir --> AcModel
    PackedDir --> PFModel
    PackedDir --> VocModel
```

**Key Files:**

| File Pattern | Purpose | Format |
|--------------|---------|--------|
| `config.yaml` | Global synthesis parameters (sample rate, frame period, feature type) | YAML |
| `qst.hed` | HTS question set for linguistic features | HED |
| `{model}_model.pth` | PyTorch model checkpoint (state_dict only) | PyTorch |
| `{model}_model.yaml` | Model architecture configuration | YAML |
| `in_{model}_scaler_{min,scale}.npy` | Input feature normalization (MinMaxScaler) | NumPy |
| `out_{model}_scaler_{mean,var,scale}.npy` | Output feature normalization (StandardScaler) | NumPy |

**Sources:** [nnsvs/svs.py:112-242](), [recipes/_common/spsvs/pack_model.sh:1-79]()

## The Packaging Workflow (Stage 99)

The packaging process is executed as Stage 99 in the recipe workflow:

```mermaid
graph TB
    subgraph "Training Artifacts"
        ExpDir["expdir/<model>/"]
        TLCheckpoint["timelag_model/<br/>best_loss.pth"]
        DurCheckpoint["duration_model/<br/>best_loss.pth"]
        AcCheckpoint["acoustic_model/<br/>latest.pth"]
        PFCheckpoint["postfilter_model/<br/>latest.pth"]
        VocCheckpoint["vocoder_model/<br/>*.pkl"]
        
        DumpDir["dump/norm/"]
        Scalers["*_scaler.joblib"]
    end
    
    subgraph "Conversion Scripts"
        CleanScript["clean_checkpoint_state.py<br/>Remove optimizer states"]
        ScalerScript["scaler_joblib2npy.py<br/>Convert scalers"]
        VocScalerScript["scaler_joblib2npy_voc.py<br/>Extract static scalers"]
    end
    
    subgraph "pack_model.sh"
        CopyQST["Copy qst.hed"]
        CopyTable["Copy kana2phonemes.table"]
        ConvertScalers["Convert all scalers<br/>timelag/duration/acoustic"]
        CleanTimelag["Clean timelag checkpoint"]
        CleanDuration["Clean duration checkpoint"]
        CleanAcoustic["Clean acoustic checkpoint"]
        CleanPostfilter["Clean postfilter checkpoint"]
        CleanVocoder["Clean vocoder checkpoint"]
        CreateConfig["Generate config.yaml"]
    end
    
    subgraph "Packed Model Output"
        PackedDir["packed_models/<br/>{expname}_{models}/"]
        AllFiles["All .pth, .yaml, .npy files"]
    end
    
    TLCheckpoint --> CleanScript
    DurCheckpoint --> CleanScript
    AcCheckpoint --> CleanScript
    PFCheckpoint --> CleanScript
    VocCheckpoint --> CleanScript
    
    Scalers --> ScalerScript
    Scalers --> VocScalerScript
    
    CleanScript --> CleanTimelag
    CleanScript --> CleanDuration
    CleanScript --> CleanAcoustic
    CleanScript --> CleanPostfilter
    CleanScript --> CleanVocoder
    
    ScalerScript --> ConvertScalers
    VocScalerScript --> ConvertScalers
    
    CopyQST --> PackedDir
    CopyTable --> PackedDir
    ConvertScalers --> PackedDir
    CleanTimelag --> PackedDir
    CleanDuration --> PackedDir
    CleanAcoustic --> PackedDir
    CleanPostfilter --> PackedDir
    CleanVocoder --> PackedDir
    CreateConfig --> PackedDir
    
    PackedDir --> AllFiles
```

### Stage 99 Execution

The packaging stage is triggered when `stage=99` in the recipe's `run.sh`:

```yaml
# Directory naming convention
dst_dir = packed_models/{expname}_{timelag_model}_{duration_model}_{acoustic_model}_{vocoder_config}

# Automatically determines feature type
feature_type = "melf0" if "melf0" in acoustic_features else "world"
```

The script extracts critical configuration parameters from the acoustic feature config:
- `relative_f0`: Whether F0 is relative to mean pitch
- `subphone_features`: Type of subphone features used
- `use_world_codec`: Whether WORLD codec was used
- `frame_period`: Frame shift in milliseconds

**Sources:** [recipes/_common/spsvs/run_common_steps_dev.sh:77-162](), [recipes/_common/spsvs/pack_model.sh:1-79]()

## Global Configuration File

The `config.yaml` file is auto-generated and contains all parameters needed for synthesis:

```yaml
# Global configs
sample_rate: 48000
frame_period: 5
log_f0_conditioning: true
use_world_codec: true
feature_type: world

# Model-specific synthesis configs
timelag:
    allowed_range: [-20, 20]
    allowed_range_rest: [-40, 40]
    force_clip_input_features: true
duration:
    force_clip_input_features: true
acoustic:
    subphone_features: coarse_coding
    force_clip_input_features: true
    relative_f0: false
```

These parameters control:
- **Global**: Sample rate, frame period, feature type
- **Timelag**: Range constraints for time-lag predictions
- **Duration**: Input feature clipping behavior
- **Acoustic**: Subphone feature type, F0 representation

**Sources:** [recipes/_common/spsvs/run_common_steps_dev.sh:140-159]()

## Scaler Conversion

Scalers are converted from scikit-learn's joblib format to raw numpy arrays for faster loading and smaller file sizes.

### Standard Scaler Conversion

For timelag, duration, and acoustic models:

```mermaid
graph LR
    subgraph "Input (Joblib)"
        InScaler["in_*_scaler.joblib<br/>MinMaxScaler"]
        OutScaler["out_*_scaler.joblib<br/>StandardScaler"]
    end
    
    subgraph "scaler_joblib2npy.py"
        Extract["Extract scaler.min_<br/>scaler.scale_<br/>scaler.mean_<br/>scaler.var_"]
    end
    
    subgraph "Output (NumPy)"
        InMin["in_*_scaler_min.npy"]
        InScale["in_*_scaler_scale.npy"]
        OutMean["out_*_scaler_mean.npy"]
        OutVar["out_*_scaler_var.npy"]
        OutScale["out_*_scaler_scale.npy"]
    end
    
    InScaler --> Extract
    OutScaler --> Extract
    Extract --> InMin
    Extract --> InScale
    Extract --> OutMean
    Extract --> OutVar
    Extract --> OutScale
```

**MinMaxScaler (input features):**
- `min.npy`: Minimum values for scaling
- `scale.npy`: Scale factor (max - min)

**StandardScaler (output features):**
- `mean.npy`: Mean values
- `var.npy`: Variance values
- `scale.npy`: Standard deviation (sqrt of variance)

**Sources:** [recipes/_common/spsvs/pack_model.sh:13-17]()

### Vocoder Scaler Conversion

Vocoder scalers require extracting static features from potentially dynamic features:

```mermaid
graph TB
    subgraph "Input"
        AcousticScaler["out_acoustic_scaler.joblib<br/>May contain delta/delta-delta"]
    end
    
    subgraph "scaler_joblib2npy_voc.py"
        GetStatic["get_static_features()<br/>Extract static-only<br/>from multi-stream"]
        StreamSplit["Split into streams:<br/>[mgc, lf0, vuv, bap]<br/>or [mel, lf0, vuv]"]
        Concatenate["Concatenate streams"]
    end
    
    subgraph "Output"
        VocMean["in_vocoder_scaler_mean.npy<br/>Static features only"]
        VocVar["in_vocoder_scaler_var.npy"]
        VocScale["in_vocoder_scaler_scale.npy"]
        F0Stats["F0 statistics<br/>for NSF vocoder config"]
    end
    
    AcousticScaler --> GetStatic
    GetStatic --> StreamSplit
    StreamSplit --> Concatenate
    Concatenate --> VocMean
    Concatenate --> VocVar
    Concatenate --> VocScale
    StreamSplit --> F0Stats
```

**Stream Processing:**
- For WORLD features: `[mgc, lf0, vuv, bap]`
- For mel-spectrogram features: `[mel, lf0, vuv]`
- Uses `get_static_features()` to extract static coefficients if dynamic features are present
- Concatenates only the first 4 streams for consistency

**Sources:** [recipes/_common/spsvs/scaler_joblib2npy_voc.py:1-118](), [recipes/_common/scaler_joblib2npy_voc.py:1-118]()

## Checkpoint Cleaning

The `clean_checkpoint_state.py` script removes unnecessary data from checkpoints:

**Removed Components:**
- `optimizer_state`: Adam/SGD optimizer state
- `lr_scheduler_state`: Learning rate scheduler state
- `optimizer`: ParallelWaveGAN optimizer (if present)
- `lr_scheduler`: ParallelWaveGAN scheduler (if present)
- `scheduler`: Alternative scheduler key
- `model.discriminator`: Discriminator weights (for GAN models)

**Retained Components:**
- `state_dict`: Model weights
- `epoch`: Training epoch number
- `steps`: Training step count

This significantly reduces file size (typically 2-3x smaller) while preserving all information needed for inference.

**File Size Example:**
```
Before: 45.2 MB
After:  15.8 MB  (65% reduction)
```

**Sources:** [recipes/_common/clean_checkpoint_state.py:1-40](), [recipes/_common/spsvs/pack_model.sh:20-32]()

## Model Loading in SPSVS

The `SPSVS` class loads packed models using this initialization sequence:

```mermaid
graph TB
    Init["SPSVS.__init__()"]
    
    subgraph "Load Configuration"
        LoadConfig["Load config.yaml<br/>OmegaConf.load()"]
        LoadQST["Load qst.hed<br/>hts.load_question_set()"]
        GetPitchIdx["get_pitch_indices()"]
    end
    
    subgraph "Load Timelag Model"
        TLConfig["Load timelag_model.yaml"]
        TLInstantiate["instantiate(config.netG)"]
        TLCheckpoint["Load timelag_model.pth"]
        TLScalers["Load MinMaxScaler/StandardScaler<br/>from .npy files"]
        TLEval["model.eval()"]
    end
    
    subgraph "Load Duration Model"
        DurConfig["Load duration_model.yaml"]
        DurInstantiate["instantiate(config.netG)"]
        DurCheckpoint["Load duration_model.pth"]
        DurScalers["Load scalers"]
        DurEval["model.eval()"]
    end
    
    subgraph "Load Acoustic Model"
        AcConfig["Load acoustic_model.yaml"]
        AcInstantiate["instantiate(config.netG)"]
        AcCheckpoint["Load acoustic_model.pth"]
        AcScalers["Load scalers"]
        AcStaticScaler["extract_static_scaler()<br/>for GV post-filtering"]
        CheckLF0["Check for lf0_model.pth"]
        AcEval["model.eval()"]
    end
    
    subgraph "Load Optional Components"
        CheckPF["Check postfilter_model.yaml"]
        LoadPF["Load postfilter if exists"]
        CheckVoc["Check vocoder_model.pth"]
        LoadVoc["load_vocoder() if exists"]
    end
    
    Init --> LoadConfig
    LoadConfig --> LoadQST
    LoadQST --> GetPitchIdx
    
    GetPitchIdx --> TLConfig
    TLConfig --> TLInstantiate
    TLInstantiate --> TLCheckpoint
    TLCheckpoint --> TLScalers
    TLScalers --> TLEval
    
    TLEval --> DurConfig
    DurConfig --> DurInstantiate
    DurInstantiate --> DurCheckpoint
    DurCheckpoint --> DurScalers
    DurScalers --> DurEval
    
    DurEval --> AcConfig
    AcConfig --> AcInstantiate
    AcInstantiate --> AcCheckpoint
    AcCheckpoint --> AcScalers
    AcScalers --> AcStaticScaler
    AcStaticScaler --> CheckLF0
    CheckLF0 --> AcEval
    
    AcEval --> CheckPF
    CheckPF --> LoadPF
    LoadPF --> CheckVoc
    CheckVoc --> LoadVoc
```

**Scaler Instantiation:**

The `.npy` files are loaded into custom scaler classes:

```python
# MinMaxScaler for input features
MinMaxScaler(
    min=np.load("in_{model}_scaler_min.npy"),
    scale=np.load("in_{model}_scaler_scale.npy")
)

# StandardScaler for output features
StandardScaler(
    mean=np.load("out_{model}_scaler_mean.npy"),
    var=np.load("out_{model}_scaler_var.npy"),
    scale=np.load("out_{model}_scaler_scale.npy")
)
```

**Sources:** [nnsvs/svs.py:112-242]()

## Pretrained Model Registry

Packed models can be distributed via the pretrained model registry:

```mermaid
graph LR
    subgraph "Model Registry"
        Registry["model_registry<br/>dictionary"]
        Entry["Model entry:<br/>- url<br/>- _target_"]
    end
    
    subgraph "User Code"
        Retrieve["retrieve_pretrained_model()<br/>'r9y9/yoko_latest'"]
        Download["Download .tar.gz<br/>if not cached"]
        Extract["Extract to<br/>~/.cache/nnsvs/"]
    end
    
    subgraph "Local Cache"
        CacheDir["~/.cache/nnsvs/<br/>r9y9/yoko_latest/"]
        Files["All packed model files"]
    end
    
    subgraph "Engine Creation"
        CreateEngine["create_svs_engine()<br/>Dynamic instantiation"]
        SPSVS["SPSVS instance"]
    end
    
    Registry --> Entry
    Entry --> Retrieve
    Retrieve --> Download
    Download --> Extract
    Extract --> CacheDir
    CacheDir --> Files
    
    Files --> CreateEngine
    CreateEngine --> SPSVS
```

**Registry Format:**

```python
model_registry = {
    "r9y9/yoko_latest": {
        "url": "https://www.dropbox.com/s/...tar.gz?dl=1",
        "_target_": "nnsvs.svs:SPSVS",
    }
}
```

**Usage:**

```python
from nnsvs.pretrained import create_svs_engine

# Automatically downloads and loads
engine = create_svs_engine("r9y9/yoko_latest")
```

The `_target_` field enables dynamic class instantiation, supporting both `SPSVS` and `NEUTRINO` engine types.

**Sources:** [nnsvs/pretrained/__init__.py:1-133]()

## FastAPI Server Integration

Packed models are used by the NEUTRINO-compatible FastAPI server:

```mermaid
graph TB
    subgraph "Server Startup"
        ModelDir["MODEL_DIR = ./model/"]
        Upload["POST /models/create<br/>Upload .tar.gz"]
        Extract["Extract to MODEL_DIR/{model_id}/"]
    end
    
    subgraph "Model Instantiation"
        GetModel["_instantiate_model(model_id)"]
        CheckCache["Check _models cache"]
        CreateNEUTRINO["NEUTRINO(MODEL_DIR/model_id)"]
        Cache["Cache in _models dict"]
    end
    
    subgraph "Synthesis Endpoints"
        Timing["GET /run/timing<br/>predict_timing()"]
        Acoustic["GET /run/acoustic<br/>predict_acoustic()"]
        Vocoder["GET /run/vocoder<br/>predict_waveform()"]
    end
    
    Upload --> Extract
    Extract --> ModelDir
    
    Timing --> GetModel
    Acoustic --> GetModel
    Vocoder --> GetModel
    
    GetModel --> CheckCache
    CheckCache --> CreateNEUTRINO
    CreateNEUTRINO --> Cache
```

**Model Upload:**
- Accepts `.tar.gz` archives of packed models
- Extracts to `model/{model_id}/` directory
- Supports multiple models simultaneously

**Model Caching:**
- Models are cached in `_models` dictionary after first load
- Avoids repeated initialization overhead
- Shared across multiple synthesis requests

**Sources:** [neutrino_compat/server.py:1-315]()

## Packaging Checklist

When creating a packed model, ensure the following files are present:

| Component | Required Files | Optional Files |
|-----------|---------------|----------------|
| **Global** | `config.yaml`, `qst.hed` | `kana2phonemes.table` |
| **Timelag** | `timelag_model.pth`, `timelag_model.yaml`, 5 scaler `.npy` files | - |
| **Duration** | `duration_model.pth`, `duration_model.yaml`, 5 scaler `.npy` files | - |
| **Acoustic** | `acoustic_model.pth`, `acoustic_model.yaml`, 5 scaler `.npy` files | `lf0_model.pth` |
| **Post-filter** | - | `postfilter_model.pth`, `postfilter_model.yaml`, 3 scaler `.npy` files |
| **Vocoder** | - | `vocoder_model.pth`, `vocoder_model.yaml`, 3 scaler `.npy` files |

**Validation:**
- All `.pth` files should be cleaned (no optimizer states)
- All scaler files should be numpy arrays
- Model YAML files should match the architecture used in training
- `config.yaml` parameters should match training configuration

**Sources:** [nnsvs/svs.py:112-242](), [recipes/_common/spsvs/pack_model.sh:1-79]()

## Distribution

Packed models are typically distributed as compressed archives:

**Archive Creation:**
```bash
cd packed_models
tar -czf my_model.tar.gz my_model_name/
```

**Archive Structure:**
```
my_model.tar.gz
└── my_model_name/
    ├── config.yaml
    ├── qst.hed
    ├── timelag_model.pth
    ├── timelag_model.yaml
    ├── in_timelag_scaler_*.npy (2 files)
    ├── out_timelag_scaler_*.npy (3 files)
    ├── duration_model.pth
    ├── duration_model.yaml
    ├── in_duration_scaler_*.npy (2 files)
    ├── out_duration_scaler_*.npy (3 files)
    ├── acoustic_model.pth
    ├── acoustic_model.yaml
    ├── in_acoustic_scaler_*.npy (2 files)
    ├── out_acoustic_scaler_*.npy (3 files)
    └── ... (optional components)
```

The archive can be:
- Added to the pretrained model registry
- Shared on cloud storage (Dropbox, Google Drive)
- Uploaded to the FastAPI server
- Distributed to end users

**Sources:** [nnsvs/pretrained/__init__.py:106-132](), [neutrino_compat/server.py:98-118]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nnsvs/acoustic_models/__init__.py](nnsvs/acoustic_models/__init__.py)
- [nnsvs/acoustic_models/multistream.py](nnsvs/acoustic_models/multistream.py)
- [nnsvs/acoustic_models/sinsy.py](nnsvs/acoustic_models/sinsy.py)
- [nnsvs/acoustic_models/tacotron_f0.py](nnsvs/acoustic_models/tacotron_f0.py)
- [nnsvs/acoustic_models/util.py](nnsvs/acoustic_models/util.py)
- [nnsvs/base.py](nnsvs/base.py)
- [nnsvs/bin/generate.py](nnsvs/bin/generate.py)
- [nnsvs/bin/synthesis.py](nnsvs/bin/synthesis.py)
- [nnsvs/bin/train.py](nnsvs/bin/train.py)
- [nnsvs/bin/train_acoustic.py](nnsvs/bin/train_acoustic.py)
- [nnsvs/diffsinger/denoiser.py](nnsvs/diffsinger/denoiser.py)
- [nnsvs/diffsinger/diffusion.py](nnsvs/diffsinger/diffusion.py)
- [nnsvs/gen.py](nnsvs/gen.py)
- [nnsvs/layers/__init__.py](nnsvs/layers/__init__.py)
- [nnsvs/layers/conv.py](nnsvs/layers/conv.py)
- [nnsvs/mdn.py](nnsvs/mdn.py)
- [nnsvs/model.py](nnsvs/model.py)
- [nnsvs/multistream.py](nnsvs/multistream.py)
- [nnsvs/train_util.py](nnsvs/train_util.py)
- [tests/test_acoustic_models.py](tests/test_acoustic_models.py)
- [tests/test_diffusion.py](tests/test_diffusion.py)
- [tests/test_mdn.py](tests/test_mdn.py)
- [tests/test_model.py](tests/test_model.py)
- [tests/test_model_configs.py](tests/test_model_configs.py)
- [tests/util.py](tests/util.py)

</details>



This page covers advanced modeling techniques and specialized features in NNSVS. For basic model architectures, see [Model Types Overview](#2.2). For acoustic model configuration, see [Acoustic Models](#2.4). For training standard models, see [Standard Model Training](#4.4).

## Multi-stream Acoustic Models

Multi-stream acoustic models predict different feature streams (MGC, F0, V/UV, BAP, or mel-spectrogram) using separate sub-models with conditional dependencies between streams. This approach allows each stream to use specialized architectures and enables more accurate modeling of inter-stream relationships.

### Conditional Dependency Patterns

NNSVS implements multiple conditional dependency patterns for multi-stream acoustic modeling:

```mermaid
graph TB
    subgraph "MultistreamSeparateF0ParametricModel"
        C1["Linguistic Context C"]
        LF0_1["LF0 Model"]
        MGC_1["MGC Model"]
        VUV_1["V/UV Model"]
        BAP_1["BAP Model"]
        
        C1 --> LF0_1
        C1 --> MGC_1
        C1 --> VUV_1
        C1 --> BAP_1
        LF0_1 --> MGC_1
        LF0_1 --> VUV_1
        LF0_1 --> BAP_1
    end
    
    subgraph "NPSSMultistreamParametricModel"
        C2["Linguistic Context C"]
        LF0_2["LF0 Model"]
        MGC_2["MGC Model"]
        BAP_2["BAP Model"]
        VUV_2["V/UV Model"]
        
        C2 --> LF0_2
        C2 --> MGC_2
        C2 --> BAP_2
        C2 --> VUV_2
        LF0_2 --> MGC_2
        LF0_2 --> BAP_2
        MGC_2 --> VUV_2
        BAP_2 --> VUV_2
        LF0_2 --> VUV_2
    end
```

**Conditional Dependency Formulas:**

| Model | Conditional Dependency |
|-------|------------------------|
| `MultistreamSeparateF0ParametricModel` | p(MGC, LF0, VUV, BAP \| C) = p(LF0\|C) p(MGC\|LF0, C) p(BAP\|LF0, C) p(VUV\|LF0, C) |
| `NPSSMultistreamParametricModel` | p(MGC, LF0, VUV, BAP \| C) = p(LF0\|C) p(MGC\|LF0, C) p(BAP\|LF0, C) p(VUV\|LF0, BAP, C) |

Sources: [nnsvs/acoustic_models/multistream.py:16-172](), [nnsvs/acoustic_models/multistream.py:174-384]()

### NPSSMultistreamParametricModel Implementation

The `NPSSMultistreamParametricModel` cascades predictions with explicit conditional inputs:

```mermaid
graph LR
    Input["Input Features<br/>(B, T, in_dim)"]
    LF0_Pred["lf0_model(x, lengths)"]
    MGC_Input["concat([x, lf0], dim=-1)"]
    MGC_Pred["mgc_model(mgc_inp, lengths)"]
    BAP_Input["concat([x, lf0], dim=-1)"]
    BAP_Pred["bap_model(bap_inp, lengths)"]
    VUV_Input["concat([x, lf0, bap], dim=-1)"]
    VUV_Pred["vuv_model(vuv_inp, lengths)"]
    Output["concat([mgc, lf0, vuv, bap])"]
    
    Input --> LF0_Pred
    Input --> MGC_Input
    LF0_Pred --> MGC_Input
    MGC_Input --> MGC_Pred
    Input --> BAP_Input
    LF0_Pred --> BAP_Input
    BAP_Input --> BAP_Pred
    Input --> VUV_Input
    LF0_Pred --> VUV_Input
    BAP_Pred --> VUV_Input
    VUV_Input --> VUV_Pred
    
    MGC_Pred --> Output
    LF0_Pred --> Output
    VUV_Pred --> Output
    BAP_Pred --> Output
```

**Key Configuration Parameters:**

| Parameter | Description | Example |
|-----------|-------------|---------|
| `vuv_model_bap_conditioning` | Use BAP for V/UV prediction | `True` |
| `vuv_model_bap0_conditioning` | Use only 0-th BAP coef | `False` |
| `vuv_model_lf0_conditioning` | Use LF0 for V/UV prediction | `True` |
| `vuv_model_mgc_conditioning` | Use MGC for V/UV prediction | `False` |

Sources: [nnsvs/acoustic_models/multistream.py:286-374](), [tests/test_acoustic_models.py:229-298]()

### Teacher Forcing and Inference Modes

Multi-stream models support both teacher forcing (training) and cascaded inference:

```mermaid
graph TB
    subgraph "Training Mode (Teacher Forcing)"
        TF_Input["forward(x, lengths, y)"]
        TF_Split["split_streams(y, stream_sizes)"]
        TF_Models["Sub-models use<br/>ground truth y_lf0, y_mgc, etc."]
        TF_Output["Predicted streams"]
        
        TF_Input --> TF_Split
        TF_Split --> TF_Models
        TF_Models --> TF_Output
    end
    
    subgraph "Inference Mode"
        Inf_Input["inference(x, lengths)"]
        Inf_Cascade["Cascaded prediction<br/>using predicted outputs"]
        Inf_Output["Concatenated streams"]
        
        Inf_Input --> Inf_Cascade
        Inf_Cascade --> Inf_Output
    end
```

During training with teacher forcing enabled, the model receives ground truth features for conditioning. At inference time, predictions are cascaded sequentially.

Sources: [nnsvs/acoustic_models/multistream.py:113-166](), [nnsvs/acoustic_models/multistream.py:304-354]()

### Hybrid MDN and Non-MDN Streams

`NPSSMDNMultistreamParametricModel` supports mixing MDN and non-MDN sub-models per stream, indicated by `PredictionType.MULTISTREAM_HYBRID`:

```mermaid
graph LR
    Input["Input"]
    LF0["LF0 Model<br/>(MDN or non-MDN)"]
    MGC["MGC Model<br/>(MDN or non-MDN)"]
    BAP["BAP Model<br/>(MDN or non-MDN)"]
    VUV["V/UV Model<br/>(typically non-MDN)"]
    
    Input --> LF0
    Input --> MGC
    Input --> BAP
    Input --> VUV
    
    LF0 --> |"(pi, sigma, mu)<br/>or tensor"| Combine
    MGC --> |"(pi, sigma, mu)<br/>or tensor"| Combine
    BAP --> |"(pi, sigma, mu)<br/>or tensor"| Combine
    VUV --> |"tensor"| Combine
    
    Combine["Handle per-stream<br/>prediction types"]
```

The training loop in `train_acoustic.py` handles each stream's prediction type individually when computing losses.

Sources: [nnsvs/acoustic_models/multistream.py:386-543](), [nnsvs/bin/train_acoustic.py:81-131]()

## Diffusion-based Models

Diffusion models learn to denoise acoustic features through iterative refinement, enabling high-quality feature generation. NNSVS implements Gaussian diffusion based on the DiffSinger architecture.

### GaussianDiffusion Architecture

```mermaid
graph TB
    subgraph "GaussianDiffusion Components"
        Encoder["encoder<br/>(optional)<br/>Encodes linguistic features"]
        Denoise["denoise_fn<br/>(DiffNet)<br/>Predicts noise"]
        Schedule["Beta Schedule<br/>linear or cosine"]
    end
    
    subgraph "Training Process"
        X0["x_0 (clean features)<br/>(B, T, out_dim)"]
        Noise["epsilon ~ N(0, I)"]
        T_Sample["t ~ Uniform(0, K_step)"]
        XT["x_t = sqrt(alpha_t) * x_0<br/>+ sqrt(1-alpha_t) * epsilon"]
        PredNoise["denoise_fn(x_t, t, cond)"]
        Loss["MSE(epsilon, pred_noise)"]
        
        X0 --> XT
        Noise --> XT
        T_Sample --> XT
        XT --> PredNoise
        Noise --> Loss
        PredNoise --> Loss
    end
```

The `GaussianDiffusion` class manages the diffusion process with configurable noise schedules and denoising steps.

Sources: [nnsvs/diffsinger/diffusion.py:54-244]()

### Beta Schedules

NNSVS supports two beta schedules for the diffusion process:

| Schedule Type | Formula | Parameters |
|---------------|---------|------------|
| `linear` | `betas = linspace(min_beta, max_beta, K_step)` | `max_beta=0.06` |
| `cosine` | Based on cosine function | `s=0.008` |

```python
# Linear schedule
betas = np.linspace(min_beta, max_beta, timesteps)

# Cosine schedule (from OpenReview forum)
alphas_cumprod = cos(((x/steps) + s)/(1+s) * pi * 0.5)^2
betas = 1 - (alphas_cumprod[1:] / alphas_cumprod[:-1])
```

The schedule is configured via `schedule_type` and `scheduler_params` in the model configuration.

Sources: [nnsvs/diffsinger/diffusion.py:27-51]()

### Training and Inference

**Training Forward Pass:**

```mermaid
sequenceDiagram
    participant Model as GaussianDiffusion
    participant Denoise as denoise_fn
    
    Note over Model: forward(x, lengths, y)
    Model->>Model: Encode x with encoder (optional)
    Model->>Model: Normalize y with _norm()
    Model->>Model: Sample t ~ Uniform(0, K_step)
    Model->>Model: Sample noise ~ N(0, I)
    Model->>Model: x_t = q_sample(y, t, noise)
    Model->>Denoise: noise_pred = denoise_fn(x_t, t, cond)
    Note over Model: Return (noise, noise_pred) for loss
```

**Inference Process:**

The inference process iteratively denoises from random noise to clean features:

```mermaid
graph LR
    XK["x_K ~ N(0, I)<br/>(random noise)"]
    Step1["p_sample(x_K, K-1, cond)"]
    XK1["x_{K-1}"]
    Step2["p_sample(x_{K-1}, K-2, cond)"]
    Dots["..."]
    Step3["p_sample(x_1, 0, cond)"]
    X0["x_0<br/>(clean features)"]
    
    XK --> Step1
    Step1 --> XK1
    XK1 --> Step2
    Step2 --> Dots
    Dots --> Step3
    Step3 --> X0
```

The number of inference steps can be reduced using PNDM speedup (configurable via `pndm_speedup` parameter).

Sources: [nnsvs/diffsinger/diffusion.py:245-327](), [tests/test_diffusion.py:51-93]()

### DiffNet Denoiser

The `DiffNet` denoiser network predicts noise at each diffusion step:

| Component | Description |
|-----------|-------------|
| `SinusoidalPosEmb` | Encodes diffusion timestep |
| `ResidualBlock` | Dilated convolution blocks with diffusion step conditioning |
| `Conv1d` layers | Process spectrogram with residual connections |

Sources: [nnsvs/diffsinger/denoiser.py:1-156]()

### Normalization for Diffusion

Diffusion models assume data in [-1, 1]. NNSVS applies normalization:

```python
def _norm(self, x, a_max=10):
    return x / a_max

def _denorm(self, x, a_max=10):
    return x * a_max
```

The `norm_scale` parameter (default 10) controls this scaling.

Sources: [nnsvs/diffsinger/diffusion.py:148-153]()

## Residual F0 Prediction

Residual F0 prediction models the difference between predicted F0 and the input musical score F0, enabling better pitch accuracy and expressiveness. This technique was introduced in the Sinsy system.

### Motivation and Formulation

Instead of directly predicting log-F0 values, residual models predict:

```
lf0_pred = lf0_score + tanh(lf0_residual) * max_lf0_ratio
```

Where:
- `lf0_score`: log-F0 from musical score (denormalized)
- `lf0_residual`: predicted residual
- `max_lf0_ratio`: maximum deviation in log scale
- `tanh()`: bounds the residual to prevent artifacts

```mermaid
graph LR
    Input["Input Features"]
    ScoreF0["lf0_score<br/>(from input[in_lf0_idx])"]
    Model["Residual F0 Model"]
    Residual["lf0_residual<br/>(bounded by tanh)"]
    Final["lf0_pred = lf0_score + residual"]
    
    Input --> ScoreF0
    Input --> Model
    Model --> Residual
    ScoreF0 --> Final
    Residual --> Final
```

The residual is constrained to `±residual_f0_max_cent` (default 600 cents = ±6 semitones).

Sources: [nnsvs/acoustic_models/util.py:8-57]()

### ResF0 Model Variants

NNSVS provides multiple residual F0 model architectures:

| Model Class | Base Architecture | MDN Support |
|-------------|-------------------|-------------|
| `ResF0Conv1dResnet` | Conv1d + ResNet blocks | Yes (`use_mdn=True`) |
| `ResF0VariancePredictor` | Stacked Conv1d + LayerNorm | Yes (`use_mdn=True`) |
| `ResF0TransformerEncoder` | Self-attention blocks | Yes (`use_mdn=True`) |
| `ResSkipF0FFConvLSTM` | FFN + Conv + LSTM with skip connections | Yes (`use_mdn=True`) |

All residual F0 models require these configuration parameters:

```yaml
in_lf0_idx: 300           # Index of LF0 in input features
in_lf0_min: 5.3936276     # Min LF0 in training data (denormalized)
in_lf0_max: 6.491111      # Max LF0 in training data (denormalized)
out_lf0_idx: 180          # Index of LF0 in output features
out_lf0_mean: 5.953093    # Mean of LF0 in training data
out_lf0_scale: 0.234352   # Std of LF0 in training data
```

Sources: [nnsvs/acoustic_models/__init__.py:53-235](), [tests/test_acoustic_models.py:32-61]()

### Residual F0 in Multi-stream Models

Multi-stream models use residual F0 prediction for the LF0 stream and return both the final output and residual values:

```mermaid
graph TB
    Forward["forward(x, lengths, y)"]
    LF0Model["lf0_model(x, lengths, y_lf0)"]
    Residual["lf0, lf0_residual"]
    OtherStreams["mgc, vuv, bap<br/>(conditioned on lf0)"]
    Return["return (concat([mgc, lf0, vuv, bap]),<br/>lf0_residual)"]
    
    Forward --> LF0Model
    LF0Model --> Residual
    Residual --> OtherStreams
    Residual --> Return
    OtherStreams --> Return
```

The `lf0_residual` tensor is used for pitch regularization during training.

Sources: [nnsvs/acoustic_models/multistream.py:125-166](), [nnsvs/base.py:149-157]()

### Pitch Regularization Loss

During training, residual F0 predictions are regularized to prevent overly large deviations:

```python
# In train_acoustic.py
if pitch_reg_weight > 0.0 and lf0_residual is not None:
    loss_pitch = (pitch_reg_dyn_ws * lf0_residual.abs()).masked_select(mask).mean()
    loss = loss_feats + pitch_reg_weight * loss_pitch
```

Configuration parameters:

| Parameter | Description | Typical Value |
|-----------|-------------|---------------|
| `pitch_reg_weight` | Weight for pitch regularization loss | 1.0 |
| `pitch_reg_dyn_ws` | Dynamic weighting per frame | Computed from note boundaries |

Sources: [nnsvs/bin/train_acoustic.py:175-185](), [nnsvs/train_util.py:1555-1616]()

## MDN and Probabilistic Models

Mixture Density Networks (MDNs) model output distributions as mixtures of Gaussians, enabling probabilistic predictions and better handling of multi-modal distributions.

### MDNLayer Architecture

The `MDNLayer` outputs parameters for a Mixture of Gaussians:

```mermaid
graph LR
    Input["Input Features<br/>(B, T, in_dim)"]
    
    LogPi["log_pi<br/>Linear(in_dim, G*D or G)<br/>Log mixture weights"]
    LogSigma["log_sigma<br/>Linear(in_dim, G*D)<br/>Log std deviations"]
    Mu["mu<br/>Linear(in_dim, G*D)<br/>Means"]
    
    Input --> LogPi
    Input --> LogSigma
    Input --> Mu
    
    LogPi --> Softmax["log_softmax"]
    
    Softmax --> Output["(log_pi, log_sigma, mu)"]
    LogSigma --> Output
    Mu --> Output
```

**Output Shapes:**
- `dim_wise=False`: `log_pi` is `(B, T, G)`, models joint distribution
- `dim_wise=True`: `log_pi` is `(B, T, G, D)`, models independent 1-D GMMs per dimension

Sources: [nnsvs/mdn.py:6-75]()

### MDN Loss Computation

The MDN loss is the negative log-likelihood of the data under the mixture model:

```python
# Pseudo-code for MDN loss
def mdn_loss(log_pi, log_sigma, mu, target):
    # Create Gaussian distributions N(mu, exp(log_sigma))
    dist = Normal(loc=mu, scale=exp(log_sigma))
    
    # Log probability of target under each Gaussian
    log_prob = dist.log_prob(target)
    
    # Combine with mixture weights
    if dim_wise:
        loss = log_prob + log_pi  # (B, T, G, D)
    else:
        loss = sum(log_prob, dim=-1) + log_pi  # (B, T, G)
    
    # Negative log-likelihood
    return -logsumexp(loss, dim=2)
```

**Numerical Stability Features:**
1. Log-space computations throughout
2. Clipping of `log_sigma` and `log_pi` to prevent underflow
3. Clamping of centered targets to ±5 standard deviations

Sources: [nnsvs/mdn.py:78-154]()

### Inference with MDN

At inference time, the most probable Gaussian component is selected:

```mermaid
graph TB
    MDNOutput["MDN Forward Pass<br/>(log_pi, log_sigma, mu)"]
    MaxComponent["max_component = argmax(log_pi, dim=2)"]
    OneHot["one_hot(max_component, num_gaussians)"]
    SelectMu["max_mu = sum(mu * one_hot, dim=2)"]
    SelectSigma["max_sigma = exp(sum(log_sigma * one_hot, dim=2))"]
    Output["Return (max_mu, max_sigma)"]
    
    MDNOutput --> MaxComponent
    MaxComponent --> OneHot
    OneHot --> SelectMu
    OneHot --> SelectSigma
    SelectMu --> Output
    SelectSigma --> Output
```

The `mdn_get_most_probable_sigma_and_mu` function implements this selection.

Alternatively, `mdn_get_sample` samples from the selected Gaussian:

```python
max_sigma, max_mu = mdn_get_most_probable_sigma_and_mu(log_pi, log_sigma, mu)
dist = Normal(loc=max_mu, scale=max_sigma)
sample = dist.sample()
```

Sources: [nnsvs/mdn.py:167-212](), [nnsvs/mdn.py:215-242]()

### MLPG with MDN Predictions

When MDN models predict features with dynamic coefficients, MLPG requires variance information:

```python
# From predict_acoustic in gen.py
max_mu, max_sigma = acoustic_model.inference(x, lengths)

# Denormalize variance
max_sigma_sq = max_sigma**2 * acoustic_out_scaler.var_

# Apply MLPG
pred_acoustic = multi_stream_mlpg(
    max_mu,                      # Static + dynamic features
    max_sigma_sq,                # Variance for each component
    get_windows(num_windows),
    stream_sizes,
    has_dynamic_features
)
```

The variance from the MDN prediction is combined with the scaler's variance for MLPG.

Sources: [nnsvs/gen.py:597-617](), [nnsvs/bin/generate.py:52-78]()

### MDN Model Examples

Common MDN-based models in NNSVS:

| Model | Use Case | Configuration |
|-------|----------|---------------|
| `MDN` | Simple feed-forward MDN | `num_gaussians=8, dim_wise=False` |
| `MDNv2` | MDN with dropout | `num_gaussians=8, dropout=0.5` |
| `RMDN` | RNN-based MDN | `num_gaussians=8, num_layers=2` |
| `Conv1dResnet` with `use_mdn=True` | ConvNet MDN | `num_gaussians=8` |

Sources: [nnsvs/model.py:541-701](), [tests/test_model.py:95-136]()

## Vibrato Modeling

Vibrato modeling captures periodic pitch fluctuations in singing voice. NNSVS supports extraction and modeling of vibrato parameters for enhanced expressiveness.

### Vibrato Parameter Extraction

Vibrato is characterized by three parameters:

| Parameter | Description | Unit |
|-----------|-------------|------|
| Amplitude | Magnitude of F0 fluctuation | Cents |
| Frequency | Rate of fluctuation | Hz |
| Phase | Initial phase offset | Radians |

These parameters can be extracted from acoustic features and included as additional output streams.

Sources: [nnsvs/pitch.py:1-200]()

### Vibrato Modeling Modes

NNSVS supports two vibrato modeling approaches:

```mermaid
graph TB
    subgraph "Sine Mode"
        Sine_Params["Predicted vibrato<br/>parameters (amp, freq, phase)"]
        Sine_Gen["gen_sine_vibrato(amp, freq, phase)"]
        Sine_F0["f0_with_vibrato = f0 + vibrato_signal"]
        
        Sine_Params --> Sine_Gen
        Sine_Gen --> Sine_F0
    end
    
    subgraph "Diff Mode"
        Diff_Params["Predicted vibrato<br/>as F0 differences"]
        Diff_Add["f0_with_vibrato = f0 + vibrato_diff"]
        
        Diff_Params --> Diff_Add
    end
```

**Sine Mode:**
- Predicts explicit vibrato parameters
- Generates sinusoidal vibrato signal
- Formula: `vibrato(t) = amp * sin(2π * freq * t + phase)`

**Diff Mode:**
- Directly predicts vibrato as frame-wise F0 deviations
- More flexible but requires more training data

Sources: [nnsvs/pitch.py:148-194]()

### Vibrato Scaling

At synthesis time, vibrato intensity can be adjusted via `vibrato_scale`:

```python
# In postprocess_acoustic
if vibrato_scale != 1.0 and vib_flags is not None:
    # Scale vibrato amplitude
    vibrato_params[:, 0] *= vibrato_scale
```

This allows runtime control of vibrato expressiveness without retraining.

Sources: [nnsvs/gen.py:739-810]()

### Integration with Acoustic Features

When using vibrato modeling, acoustic features are typically organized as:

```
[MGC, LF0, VUV, BAP, VIB_AMP, VIB_FREQ, VIB_PHASE, VIB_FLAGS]
```

The vibrato parameters are split from the main acoustic stream and used during F0 generation.

Sources: [nnsvs/gen.py:725-863]()

---

# Page: Multi-stream Acoustic Models

# Multi-stream Acoustic Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nnsvs/acoustic_models/__init__.py](nnsvs/acoustic_models/__init__.py)
- [nnsvs/acoustic_models/multistream.py](nnsvs/acoustic_models/multistream.py)
- [nnsvs/acoustic_models/sinsy.py](nnsvs/acoustic_models/sinsy.py)
- [nnsvs/acoustic_models/tacotron_f0.py](nnsvs/acoustic_models/tacotron_f0.py)
- [nnsvs/acoustic_models/util.py](nnsvs/acoustic_models/util.py)
- [nnsvs/bin/train_acoustic.py](nnsvs/bin/train_acoustic.py)
- [nnsvs/diffsinger/denoiser.py](nnsvs/diffsinger/denoiser.py)
- [nnsvs/diffsinger/diffusion.py](nnsvs/diffsinger/diffusion.py)
- [nnsvs/layers/__init__.py](nnsvs/layers/__init__.py)
- [nnsvs/layers/conv.py](nnsvs/layers/conv.py)
- [tests/test_acoustic_models.py](tests/test_acoustic_models.py)
- [tests/test_diffusion.py](tests/test_diffusion.py)
- [tests/test_model.py](tests/test_model.py)
- [tests/test_model_configs.py](tests/test_model_configs.py)
- [tests/util.py](tests/util.py)

</details>



Multi-stream acoustic models are a family of acoustic models in NNSVS that predict different acoustic feature streams using separate, specialized sub-models. These models leverage conditional dependencies between streams to improve prediction quality, particularly for fundamental frequency (F0) and voicing.

This page covers the architecture, conditional dependencies, and training of multi-stream models. For general acoustic model concepts, see [Acoustic Models](#2.4). For residual F0 prediction details, see [Residual F0 Prediction](#7.3). For MDN-based probabilistic modeling, see [MDN and Probabilistic Models](#7.4).

---

## Purpose and Motivation

Multi-stream models address the challenge that different acoustic features have different statistical properties and dependencies. For example:

- **Spectral features** (MGC/mel-spectrogram) represent vocal tract shape
- **F0** (fundamental frequency) represents pitch
- **VUV** (voiced/unvoiced) represents phonation type
- **BAP** (band aperiodicity) represents noise characteristics

By using separate models for each stream and introducing conditional dependencies, multi-stream models can:

1. Use appropriate architectures for each feature type
2. Model inter-stream dependencies (e.g., VUV depends on spectral and F0 features)
3. Mix deterministic and probabilistic models for different streams
4. Apply stream-specific regularization (e.g., pitch regularization for F0)

**Sources:** [nnsvs/acoustic_models/multistream.py:16-44](), [nnsvs/acoustic_models/multistream.py:174-212]()

---

## Model Classes Overview

NNSVS provides five main multi-stream acoustic model classes:

| Model Class | Feature Type | Conditional Dependency | MDN Support | Prediction Type |
|------------|--------------|------------------------|-------------|-----------------|
| `MultistreamSeparateF0ParametricModel` | WORLD (MGC/LF0/VUV/BAP) | Simple | No | DETERMINISTIC |
| `NPSSMultistreamParametricModel` | WORLD (MGC/LF0/VUV/BAP) | NPSS-style | No | DETERMINISTIC |
| `NPSSMDNMultistreamParametricModel` | WORLD (MGC/LF0/VUV/BAP) | NPSS-style | Yes | MULTISTREAM_HYBRID |
| `MultistreamSeparateF0MelModel` | Mel-spectrogram | Simple | No | DETERMINISTIC |
| `MDNMultistreamSeparateF0MelModel` | Mel-spectrogram | MDN-style | Yes | MULTISTREAM_HYBRID |

**Sources:** [nnsvs/acoustic_models/multistream.py:7-13](), [nnsvs/acoustic_models/__init__.py:3-9]()

---

## Architecture Components

### Basic Multi-stream Architecture

```mermaid
graph TB
    Input["Input Features<br/>(Linguistic + Musical)"]
    
    subgraph "Optional Shared Encoder"
        Encoder["encoder<br/>(LSTM/Transformer/etc)"]
    end
    
    subgraph "Stream-Specific Models"
        LF0Model["lf0_model<br/>(ResF0 variants)"]
        MGCModel["mgc_model<br/>(FFN/LSTM/MDN/etc)"]
        BAPModel["bap_model<br/>(FFN/LSTM/MDN/etc)"]
        VUVModel["vuv_model<br/>(FFN/LSTM/etc)"]
    end
    
    subgraph "Output Streams"
        LF0Out["LF0 Stream"]
        MGCOut["MGC Stream"]
        BAPOut["BAP Stream"]
        VUVOut["VUV Stream"]
    end
    
    ConcatOut["Concatenated Output<br/>[MGC, LF0, VUV, BAP]"]
    
    Input --> Encoder
    Input --> LF0Model
    Encoder --> MGCModel
    Encoder --> BAPModel
    Encoder --> VUVModel
    
    LF0Model --> LF0Out
    MGCModel --> MGCOut
    BAPModel --> BAPOut
    VUVModel --> VUVOut
    
    LF0Out --> Encoder
    
    MGCOut --> ConcatOut
    LF0Out --> ConcatOut
    VUVOut --> ConcatOut
    BAPOut --> ConcatOut
```

**Sources:** [nnsvs/acoustic_models/multistream.py:46-92](), [nnsvs/acoustic_models/multistream.py:113-166]()

### Stream Configuration

Multi-stream models are configured with `stream_sizes`, which defines the dimensionality of each stream:

```python
# Parametric features (WORLD vocoder)
stream_sizes = [180, 3, 1, 15]  # [MGC, LF0, VUV, BAP]

# Mel-spectrogram features
stream_sizes = [80, 1, 1]  # [MEL, LF0, VUV]
```

The `split_streams` utility function divides the concatenated output into individual streams:

**Sources:** [nnsvs/acoustic_models/multistream.py:4](), [nnsvs/bin/train_acoustic.py:83-84]()

---

## Conditional Dependencies

### MultistreamSeparateF0ParametricModel Pattern

This model uses a simple conditional dependency where all streams (except F0) condition on the predicted F0:

```
p(MGC, LF0, VUV, BAP | C) = p(LF0|C) × p(MGC|LF0, C) × p(BAP|LF0, C) × p(VUV|LF0, C)
```

```mermaid
graph LR
    C["Linguistic Context C"]
    LF0["LF0<br/>(predicted first)"]
    MGC["MGC"]
    BAP["BAP"]
    VUV["VUV"]
    
    C --> LF0
    C --> MGC
    C --> BAP
    C --> VUV
    LF0 --> MGC
    LF0 --> BAP
    LF0 --> VUV
```

**Forward Pass Flow:**

1. Predict F0 using `lf0_model(x)`
2. Concatenate encoder output with predicted F0 (or ground truth during training)
3. Predict MGC using `mgc_model(encoder_outs + lf0)`
4. Predict BAP using `bap_model(encoder_outs + lf0)`
5. Predict VUV using `vuv_model(encoder_outs + lf0)`

**Sources:** [nnsvs/acoustic_models/multistream.py:23-24](), [nnsvs/acoustic_models/multistream.py:113-166]()

### NPSSMultistreamParametricModel Pattern

Inspired by Neural Parametric Singing Synthesizer (NPSS), this model uses a cascaded dependency where VUV additionally conditions on BAP:

```
p(MGC, LF0, VUV, BAP | C) = p(LF0|C) × p(MGC|LF0, C) × p(BAP|LF0, C) × p(VUV|LF0, BAP, C)
```

```mermaid
graph LR
    C["Linguistic Context C"]
    LF0["LF0<br/>(predicted first)"]
    MGC["MGC<br/>(predicted second)"]
    BAP["BAP<br/>(predicted third)"]
    VUV["VUV<br/>(predicted last)"]
    
    C --> LF0
    C --> MGC
    C --> BAP
    C --> VUV
    LF0 --> MGC
    LF0 --> BAP
    LF0 --> VUV
    BAP --> VUV
```

**VUV Conditioning Options:**

The model supports flexible conditioning for VUV prediction through configuration flags:

| Flag | Description | Effect on VUV Input |
|------|-------------|---------------------|
| `vuv_model_lf0_conditioning` | Use F0 features | Adds LF0 stream |
| `vuv_model_bap_conditioning` | Use BAP features | Adds BAP stream |
| `vuv_model_bap0_conditioning` | Use only 0th BAP coefficient | Adds BAP[0] only |
| `vuv_model_mgc_conditioning` | Use MGC features | Adds MGC stream |

**Sources:** [nnsvs/acoustic_models/multistream.py:188-189](), [nnsvs/acoustic_models/multistream.py:206-211](), [nnsvs/acoustic_models/multistream.py:325-354]()

### Forward Pass: NPSSMultistreamParametricModel

```mermaid
graph TB
    Start["Input: x, lengths, y (optional)"]
    
    PredictF0["lf0, lf0_residual = lf0_model(x, lengths, y_lf0)"]
    
    ConcatMGC["mgc_inp = concat(x, lf0)"]
    PredictMGC["mgc = mgc_model(mgc_inp, lengths, y_mgc)"]
    
    ConcatBAP["bap_inp = concat(x, lf0)"]
    PredictBAP["bap = bap_model(bap_inp, lengths, y_bap)"]
    
    BuildVUVInput["vuv_inp = build_conditional_input()<br/>(x, optionally mgc, lf0, bap)"]
    PredictVUV["vuv = vuv_model(vuv_inp, lengths, y_vuv)"]
    
    ConcatAll["outs = concat(mgc, lf0, vuv, bap)"]
    
    Return["Return: outs, lf0_residual"]
    
    Start --> PredictF0
    PredictF0 --> ConcatMGC
    PredictF0 --> ConcatBAP
    ConcatMGC --> PredictMGC
    ConcatBAP --> PredictBAP
    PredictMGC --> BuildVUVInput
    PredictBAP --> BuildVUVInput
    PredictF0 --> BuildVUVInput
    BuildVUVInput --> PredictVUV
    PredictMGC --> ConcatAll
    PredictF0 --> ConcatAll
    PredictVUV --> ConcatAll
    PredictBAP --> ConcatAll
    ConcatAll --> Return
```

**Sources:** [nnsvs/acoustic_models/multistream.py:286-374]()

---

## Residual F0 Prediction

All multi-stream models support residual F0 prediction, where the model predicts the residual (difference) between the musical score F0 and the target F0:

```
F0_predicted = F0_score + F0_residual
```

This is controlled by the `has_residual_lf0_prediction()` method and the `_set_lf0_params()` method:

**Key Parameters:**

| Parameter | Purpose |
|-----------|---------|
| `in_lf0_idx` | Index of LF0 in input features |
| `in_lf0_min` | Minimum LF0 value in input (for denormalization) |
| `in_lf0_max` | Maximum LF0 value in input (for denormalization) |
| `out_lf0_idx` | Index of LF0 in output features |
| `out_lf0_mean` | Mean of LF0 in output (for normalization) |
| `out_lf0_scale` | Scale of LF0 in output (for normalization) |

**Sources:** [nnsvs/acoustic_models/multistream.py:93-103](), [nnsvs/acoustic_models/multistream.py:263-270]()

---

## Teacher Forcing

During training, multi-stream models support teacher forcing, where ground truth values are used instead of predictions for conditioning:

```mermaid
graph TB
    subgraph "Training Mode (y is not None)"
        TrainInput["Ground Truth: y"]
        SplitStreams["split_streams(y, stream_sizes)"]
        TrainF0["Use y_lf0 for teacher forcing"]
        TrainMGC["mgc_model(..., y_mgc)"]
        TrainBAP["bap_model(..., y_bap)"]
        TrainVUV["vuv_model(..., y_vuv)"]
        
        TrainInput --> SplitStreams
        SplitStreams --> TrainF0
        TrainF0 --> TrainMGC
        TrainF0 --> TrainBAP
        TrainF0 --> TrainVUV
    end
    
    subgraph "Inference Mode (y is None)"
        InfF0["lf0 = lf0_model.inference(x)"]
        InfMGC["mgc = mgc_model.inference(concat(x, lf0))"]
        InfBAP["bap = bap_model.inference(concat(x, lf0))"]
        InfVUV["vuv = vuv_model.inference(...)"]
        
        InfF0 --> InfMGC
        InfF0 --> InfBAP
        InfF0 --> InfVUV
    end
```

**Implementation Details:**

For `MultistreamSeparateF0ParametricModel`:
- When `lf0_teacher_forcing=True` and `y` is provided, uses `y_lf0` for conditioning
- Otherwise uses predicted `lf0` for conditioning

**Sources:** [nnsvs/acoustic_models/multistream.py:67](), [nnsvs/acoustic_models/multistream.py:117-136](), [nnsvs/acoustic_models/multistream.py:286-374]()

---

## Sub-model Integration

### Mixing Model Types

Multi-stream models support mixing different model types for different streams:

```mermaid
graph TB
    Input["Input Features"]
    
    subgraph "Stream Models - Any BaseModel"
        F0["lf0_model<br/>(ResF0Conv1dResnet,<br/>ResF0VariancePredictor,<br/>etc.)"]
        MGC["mgc_model<br/>(FFN, LSTM, MDN,<br/>GaussianDiffusion, etc.)"]
        BAP["bap_model<br/>(FFN, LSTM, MDN, etc.)"]
        VUV["vuv_model<br/>(FFN, LSTM, etc.)"]
    end
    
    Output["Combined Output"]
    
    Input --> F0
    Input --> MGC
    Input --> BAP
    Input --> VUV
    
    F0 --> Output
    MGC --> Output
    BAP --> Output
    VUV --> Output
```

**Common Sub-model Choices:**

| Stream | Common Models |
|--------|---------------|
| LF0 | `ResF0Conv1dResnet`, `ResF0VariancePredictor`, `ResF0TransformerEncoder` |
| MGC | `FFN`, `LSTMRNN`, `MDN`, `GaussianDiffusion` |
| BAP | `FFN`, `LSTMRNN`, `MDN` |
| VUV | `FFN`, `LSTMRNN` (deterministic only) |

**Sources:** [tests/test_acoustic_models.py:223-297]()

### MULTISTREAM_HYBRID Prediction Type

When using MDN or diffusion models for some streams, the model returns `PredictionType.MULTISTREAM_HYBRID`:

```python
# NPSSMDNMultistreamParametricModel
def prediction_type(self):
    return PredictionType.MULTISTREAM_HYBRID

# During training, returns tuple of streams
def forward(self, x, lengths=None, y=None):
    # ...
    if not is_inference:
        return (mgc, lf0, vuv, bap), lf0_residual
    # During inference, returns concatenated output
    else:
        return concat([mgc_, lf0_, vuv, bap_]), lf0_residual
```

Each stream can be:
- **Deterministic**: `torch.Tensor` of shape `(B, T, D)`
- **MDN**: tuple `(log_pi, log_sigma, mu)` of shape `(B, T, num_gaussians, D)`
- **Diffusion**: tuple `(noise, x_recon)` of shape `(B, T, D)`

**Sources:** [nnsvs/acoustic_models/multistream.py:480-481](), [nnsvs/acoustic_models/multistream.py:494-594](), [nnsvs/base.py:16-21]()

---

## Training

### Loss Computation

The training script handles multi-stream models specially based on their prediction type:

```mermaid
graph TB
    CheckType["Check model.prediction_type()"]
    
    Multistream["MULTISTREAM_HYBRID"]
    Probabilistic["PROBABILISTIC"]
    Deterministic["DETERMINISTIC"]
    
    SplitStreams["Split streams:<br/>split_streams(out_feats, stream_sizes)"]
    
    subgraph "Per-Stream Loss"
        CheckStreamType["For each stream:<br/>Check if MDN/Diffusion/Deterministic"]
        MDNLoss["MDN: mdn_loss(pi, sigma, mu, target)"]
        DiffLoss["Diffusion: mse(noise, x_recon)"]
        DetLoss["Deterministic: mse/l1(pred, target)"]
    end
    
    StreamWeights["Apply stream_weights<br/>(if stream_wise_loss=True)"]
    TotalLoss["Sum weighted losses"]
    
    CheckType --> Multistream
    CheckType --> Probabilistic
    CheckType --> Deterministic
    
    Multistream --> SplitStreams
    SplitStreams --> CheckStreamType
    CheckStreamType --> MDNLoss
    CheckStreamType --> DiffLoss
    CheckStreamType --> DetLoss
    MDNLoss --> StreamWeights
    DiffLoss --> StreamWeights
    DetLoss --> StreamWeights
    StreamWeights --> TotalLoss
```

**Sources:** [nnsvs/bin/train_acoustic.py:81-134]()

### Stream-wise Loss Weighting

When `stream_wise_loss=True`, each stream's loss is weighted separately:

```python
# Configuration
stream_weights = [1.0, 0.5, 1.0, 1.0]  # [MGC, LF0, VUV, BAP]

# Training code
if stream_wise_loss:
    weights = get_stream_weight(stream_weights, model_config.stream_sizes)
    for pred_stream, stream, sw in zip(pred_out_feats, streams, weights):
        loss_feats += sw * criterion(pred_stream, stream).mean()
else:
    # Uniform weighting across all dimensions
    loss_feats = criterion(pred, target).mean()
```

**Sources:** [nnsvs/bin/train_acoustic.py:85-91](), [nnsvs/bin/train_acoustic.py:150-162]()

### Pitch Regularization

Residual F0 predictions are regularized to prevent extreme deviations:

```python
# Compute pitch regularization loss
if pitch_reg_weight > 0.0 and lf0_residual is not None:
    loss_pitch = (pitch_reg_dyn_ws * lf0_residual.abs()).masked_select(mask).mean()

# Total loss
loss = loss_feats + pitch_reg_weight * loss_pitch
```

The `pitch_reg_dyn_ws` is a time-varying weight computed based on the musical score F0:

**Sources:** [nnsvs/bin/train_acoustic.py:175-190](), [nnsvs/bin/train_acoustic.py:359-366]()

---

## Configuration Examples

### Parametric Model with Mixed Sub-models

```yaml
# NPSS-style with MDN for MGC and BAP
netG:
  _target_: nnsvs.acoustic_models.NPSSMDNMultistreamParametricModel
  in_dim: 300
  out_dim: 67
  stream_sizes: [60, 1, 1, 5]  # MGC, LF0, VUV, BAP
  reduction_factor: 1
  
  # F0 model (deterministic with residual)
  lf0_model:
    _target_: nnsvs.acoustic_models.ResF0Conv1dResnet
    in_dim: 300
    hidden_dim: 64
    out_dim: 1
    num_layers: 4
    use_mdn: false
  
  # MGC model (MDN)
  mgc_model:
    _target_: nnsvs.model.MDN
    in_dim: 301  # 300 + 1 (concatenated LF0)
    hidden_dim: 256
    out_dim: 60
    num_gaussians: 8
    dim_wise: true
  
  # BAP model (MDN)
  bap_model:
    _target_: nnsvs.model.MDN
    in_dim: 301
    hidden_dim: 128
    out_dim: 5
    num_gaussians: 4
    dim_wise: true
  
  # VUV model (deterministic)
  vuv_model:
    _target_: nnsvs.model.FFN
    in_dim: 366  # 300 + 1 (LF0) + 60 (MGC) + 5 (BAP)
    hidden_dim: 64
    out_dim: 1
  
  # Conditioning flags
  vuv_model_lf0_conditioning: true
  vuv_model_bap_conditioning: true
  vuv_model_mgc_conditioning: true
  vuv_model_bap0_conditioning: false
  
  # F0 parameters
  in_lf0_idx: 51
  out_lf0_idx: 60
  # ... (other F0 parameters)
```

**Sources:** [tests/test_acoustic_models.py:229-297]()

### Mel-spectrogram Model with Encoder

```yaml
netG:
  _target_: nnsvs.acoustic_models.MultistreamSeparateF0MelModel
  in_dim: 300
  out_dim: 82
  stream_sizes: [80, 1, 1]  # MEL, LF0, VUV
  reduction_factor: 1
  
  # Shared encoder
  encoder:
    _target_: nnsvs.model.LSTMEncoder
    in_dim: 300
    hidden_dim: 256
    out_dim: 128
    num_layers: 2
    dropout: 0.5
  
  # F0 model
  lf0_model:
    _target_: nnsvs.acoustic_models.ResF0Conv1dResnet
    in_dim: 300
    hidden_dim: 64
    out_dim: 1
    num_layers: 4
  
  # Mel model (uses encoder output + F0)
  mel_model:
    _target_: nnsvs.model.FFN
    in_dim: 130  # 128 (encoder) + 1 (rest flag) + 1 (F0)
    hidden_dim: 256
    out_dim: 80
  
  # VUV model (uses encoder output + F0)
  vuv_model:
    _target_: nnsvs.model.FFN
    in_dim: 130
    hidden_dim: 64
    out_dim: 1
```

**Sources:** [tests/test_acoustic_models.py:182-220]()

---

## Inference and Padding

Multi-stream models use `pad_inference()` to handle reduction factors:

```python
def inference(self, x, lengths=None):
    return pad_inference(
        model=self,
        x=x,
        lengths=lengths,
        reduction_factor=self.reduction_factor,
        mdn=True  # for hybrid models
    )
```

For `MULTISTREAM_HYBRID` models, `pad_inference()` handles unpacking per-stream MDN/diffusion outputs and reconstructing the final concatenated output.

**Sources:** [nnsvs/acoustic_models/multistream.py:376-383](), [nnsvs/acoustic_models/multistream.py:596-603](), [nnsvs/acoustic_models/util.py:60-133]()

---

## Key Implementation Files

| File | Purpose |
|------|---------|
| [nnsvs/acoustic_models/multistream.py]() | Multi-stream model implementations |
| [nnsvs/bin/train_acoustic.py]() | Training script with multi-stream support |
| [nnsvs/multistream.py]() | `split_streams()` utility |
| [nnsvs/acoustic_models/util.py]() | `pad_inference()` and residual F0 utilities |
| [tests/test_acoustic_models.py]() | Test cases demonstrating usage |

**Sources:** [nnsvs/acoustic_models/multistream.py:1-938](), [nnsvs/bin/train_acoustic.py:1-556](), [nnsvs/acoustic_models/util.py:1-134]()

---

# Page: Diffusion-based Models

# Diffusion-based Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nnsvs/acoustic_models/__init__.py](nnsvs/acoustic_models/__init__.py)
- [nnsvs/acoustic_models/multistream.py](nnsvs/acoustic_models/multistream.py)
- [nnsvs/acoustic_models/sinsy.py](nnsvs/acoustic_models/sinsy.py)
- [nnsvs/acoustic_models/tacotron_f0.py](nnsvs/acoustic_models/tacotron_f0.py)
- [nnsvs/acoustic_models/util.py](nnsvs/acoustic_models/util.py)
- [nnsvs/bin/train_acoustic.py](nnsvs/bin/train_acoustic.py)
- [nnsvs/diffsinger/denoiser.py](nnsvs/diffsinger/denoiser.py)
- [nnsvs/diffsinger/diffusion.py](nnsvs/diffsinger/diffusion.py)
- [nnsvs/layers/__init__.py](nnsvs/layers/__init__.py)
- [nnsvs/layers/conv.py](nnsvs/layers/conv.py)
- [tests/test_acoustic_models.py](tests/test_acoustic_models.py)
- [tests/test_diffusion.py](tests/test_diffusion.py)
- [tests/test_model.py](tests/test_model.py)
- [tests/test_model_configs.py](tests/test_model_configs.py)
- [tests/util.py](tests/util.py)

</details>



This page documents diffusion-based acoustic models in NNSVS, which use denoising diffusion probabilistic models (DDPM) to generate acoustic features. For general acoustic model information, see [Acoustic Models](#2.4). For multi-stream models that can integrate diffusion sub-models, see [Multi-stream Acoustic Models](#7.1).

## Overview

Diffusion-based models in NNSVS implement Gaussian diffusion processes for acoustic feature generation. The implementation follows the denoising diffusion probabilistic model (DDPM) framework, where the model learns to denoise features through an iterative process. These models can be used standalone or as sub-models within multi-stream acoustic architectures.

The diffusion implementation is inspired by DiffSinger and provides:
- Gaussian diffusion with configurable beta schedules
- A specialized denoising network (DiffNet) with residual blocks
- Optional encoder integration for conditioning
- Iterative sampling with PLMS speedup support
- Integration with NNSVS's multi-stream framework

**Sources:** [nnsvs/diffsinger/diffusion.py:1-337](), [nnsvs/base.py]()

## Core Components

### GaussianDiffusion Model

The `GaussianDiffusion` class implements the complete diffusion process, including both forward noising and reverse denoising:

```mermaid
graph TB
    Input["Input Features<br/>(B, T, in_dim)"]
    Encoder["Optional Encoder<br/>encoder"]
    Cond["Conditioning<br/>(B, M, T)"]
    
    subgraph "Training: Forward Diffusion"
        Target["Target Features<br/>(B, T, out_dim)"]
        Normalize["Normalize to [-1, 1]<br/>_norm()"]
        Timestep["Random Timestep t<br/>t ~ U(0, K_step)"]
        AddNoise["Add Noise q(x_t|x_0)<br/>q_sample()"]
        NoisyX["Noisy Features x_t"]
    end
    
    subgraph "Denoising Network"
        DiffNet["DiffNet Denoiser<br/>denoise_fn()"]
        PredNoise["Predicted Noise"]
    end
    
    subgraph "Inference: Reverse Diffusion"
        Random["Random Noise<br/>x_T ~ N(0, 1)"]
        Loop["Iterative Denoising<br/>T steps"]
        PMean["Posterior Mean<br/>p_mean_variance()"]
        Sample["Sample x_t-1<br/>p_sample()"]
        Clean["Clean Features x_0"]
    end
    
    Input --> Encoder
    Encoder --> Cond
    
    Target --> Normalize
    Normalize --> AddNoise
    Timestep --> AddNoise
    AddNoise --> NoisyX
    
    NoisyX --> DiffNet
    Cond --> DiffNet
    Timestep --> DiffNet
    DiffNet --> PredNoise
    
    Cond --> Random
    Random --> Loop
    Loop --> PMean
    PMean --> Sample
    Sample --> Clean
```

**Key Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| `in_dim` | int | Input feature dimension (conditioning) |
| `out_dim` | int | Output feature dimension (target) |
| `denoise_fn` | nn.Module | Denoising network (typically DiffNet) |
| `encoder` | nn.Module | Optional encoder for conditioning |
| `K_step` | int | Number of diffusion steps (default: 100) |
| `schedule_type` | str | Beta schedule: "linear" or "cosine" |
| `norm_scale` | float | Normalization scale (default: 10) |
| `pndm_speedup` | int | PLMS speedup interval (None = disabled) |

**Sources:** [nnsvs/diffsinger/diffusion.py:54-146](), [nnsvs/diffsinger/diffusion.py:269-336]()

### DiffNet Denoising Network

The `DiffNet` class implements a specialized U-Net-style denoising network with residual connections and sinusoidal timestep embeddings:

```mermaid
graph LR
    subgraph "Input Processing"
        Spec["Noisy Spec<br/>(B, 1, M, T)"]
        Step["Diffusion Step<br/>(B,)"]
        Cond["Conditioning<br/>(B, M, T)"]
        
        Spec --> InputProj["Conv1d Projection<br/>in_dim→residual_channels"]
        Step --> SinEmbed["Sinusoidal Embedding<br/>SinusoidalPosEmb"]
        SinEmbed --> MLP["MLP<br/>dim→4*dim→dim"]
    end
    
    subgraph "Residual Layers"
        InputProj --> ResBlock1["ResidualBlock 1<br/>dilation=1"]
        ResBlock1 --> ResBlock2["ResidualBlock 2<br/>dilation=2"]
        ResBlock2 --> ResBlockN["ResidualBlock N<br/>dilation=2^(n%cycle)"]
        
        MLP --> ResBlock1
        MLP --> ResBlock2
        MLP --> ResBlockN
        
        Cond --> ResBlock1
        Cond --> ResBlock2
        Cond --> ResBlockN
        
        ResBlock1 --> Skip1["Skip Connection 1"]
        ResBlock2 --> Skip2["Skip Connection 2"]
        ResBlockN --> SkipN["Skip Connection N"]
    end
    
    subgraph "Output Processing"
        Skip1 --> Sum["Sum Skips / sqrt(N)"]
        Skip2 --> Sum
        SkipN --> Sum
        Sum --> SkipProj["Skip Projection"]
        SkipProj --> OutProj["Output Projection<br/>→in_dim"]
        OutProj --> Output["Predicted Noise<br/>(B, 1, M, T)"]
    end
```

**Architecture Details:**
- **Residual Blocks:** Each block contains dilated convolution, diffusion step projection, and conditioner projection
- **Dilation Pattern:** Cycles through powers of 2 (1, 2, 4, 8, ..., 2^(cycle_length-1))
- **Skip Connections:** All residual blocks contribute to final output
- **Zero Initialization:** Output projection weights initialized to zero

**Sources:** [nnsvs/diffsinger/denoiser.py:69-124](), [nnsvs/diffsinger/denoiser.py:40-66]()

## Diffusion Process

### Forward Diffusion (Training)

The forward diffusion process gradually adds Gaussian noise to the target features:

```mermaid
graph LR
    X0["x_0<br/>(clean data)"]
    XT["x_T<br/>(pure noise)"]
    
    X0 -->|"q(x_1|x_0)"| X1["x_1"]
    X1 -->|"q(x_2|x_1)"| X2["x_2"]
    X2 -->|"..."| Xdot["..."]
    Xdot -->|"q(x_T|x_{T-1})"| XT
    
    Beta["β_t schedule<br/>linear or cosine"]
    Beta -.->|"controls noise"| X1
    Beta -.->|"controls noise"| X2
    Beta -.->|"controls noise"| XT
```

**Beta Schedules:**
- **Linear:** `β_t = min_beta + (max_beta - min_beta) * t / T`
- **Cosine:** `β_t = 1 - (α_t / α_{t-1})` where `α_t = cos²((t/T + s)/(1+s) * π/2)`

The forward process can be computed in one step:
```
q(x_t | x_0) = N(x_t; √(α̅_t) * x_0, (1 - α̅_t) * I)
```

**Sources:** [nnsvs/diffsinger/diffusion.py:27-51](), [nnsvs/diffsinger/diffusion.py:158-167](), [nnsvs/diffsinger/diffusion.py:261-267]()

### Reverse Diffusion (Inference)

The reverse diffusion process iteratively denoises from pure noise to clean features:

```mermaid
graph RL
    XT["x_T<br/>(random noise)"]
    X0["x_0<br/>(clean prediction)"]
    
    XT -->|"p(x_{T-1}|x_T)"| XT1["x_{T-1}"]
    XT1 -->|"p(x_{T-2}|x_{T-1})"| XT2["x_{T-2}"]
    XT2 -->|"..."| Xdot["..."]
    Xdot -->|"p(x_0|x_1)"| X0
    
    DiffNet["DiffNet predicts ε_θ(x_t, t, c)"]
    DiffNet -.->|"denoise"| XT1
    DiffNet -.->|"denoise"| XT2
    DiffNet -.->|"denoise"| X0
```

**Sampling Methods:**
1. **DDPM Sampling (`p_sample`):** Standard iterative denoising with Gaussian noise injection
2. **PLMS Sampling (`p_sample_plms`):** Pseudo Linear Multi-Step method for faster inference (not fully implemented)

The posterior mean is computed from the predicted noise:
```
x_0_pred = (x_t - √(1 - α̅_t) * ε_θ) / √(α̅_t)
p(x_{t-1} | x_t, x_0_pred) = N(x_{t-1}; μ_θ(x_t, t), σ_t²)
```

**Sources:** [nnsvs/diffsinger/diffusion.py:181-204](), [nnsvs/diffsinger/diffusion.py:206-259](), [nnsvs/diffsinger/diffusion.py:302-336]()

## Training

### Training Forward Pass

The training process computes a noise reconstruction loss:

```mermaid
graph TB
    Input["Linguistic Features<br/>(B, T, in_dim)"]
    Target["Acoustic Features<br/>(B, T, out_dim)"]
    
    Input --> Encoder["Optional Encoder"]
    Encoder --> Cond["Conditioning<br/>(B, M, T)"]
    
    Target --> Norm["Normalize<br/>x / norm_scale"]
    Norm --> Reshape["Reshape<br/>(B, 1, out_dim, T)"]
    
    Reshape --> Q["Forward Diffusion<br/>q_sample()"]
    Random["Random t ~ U(0, K)"] --> Q
    Noise1["ε ~ N(0, 1)"] --> Q
    Q --> XNoisy["x_t = √α̅_t·x_0 + √(1-α̅_t)·ε"]
    
    XNoisy --> DiffNet["DiffNet<br/>denoise_fn()"]
    Cond --> DiffNet
    Random --> DiffNet
    DiffNet --> PredNoise["Predicted Noise ε_θ"]
    
    Noise1 --> Loss["Loss = MSE(ε, ε_θ)"]
    PredNoise --> Loss
    Loss --> Backward["Backward Pass"]
```

**Loss Computation:**
The diffusion loss is computed in the multi-stream training loop. For diffusion sub-models in hybrid architectures:

```python
# From train_step in train_acoustic.py
if isinstance(pred_stream, tuple) and len(pred_stream) == 2:
    noise, x_recon = pred_stream
    loss_feats_ = criterion(
        noise.masked_select(mask), x_recon.masked_select(mask)
    )
```

**Sources:** [nnsvs/diffsinger/diffusion.py:269-300](), [nnsvs/bin/train_acoustic.py:94-104]()

### Configuration Example

Diffusion models are typically configured as part of a multi-stream acoustic model:

```yaml
# Example configuration (YAML)
netG:
  _target_: nnsvs.acoustic_models.NPSSMDNMultistreamParametricModel
  mgc_model:
    _target_: nnsvs.diffsinger.diffusion.GaussianDiffusion
    in_dim: 301  # linguistic + lf0 conditioning
    out_dim: 60  # MGC dimension
    denoise_fn:
      _target_: nnsvs.diffsinger.denoiser.DiffNet
      in_dim: 60
      encoder_hidden_dim: 256
      residual_layers: 20
      residual_channels: 256
      dilation_cycle_length: 4
    encoder:
      _target_: nnsvs.model.LSTMEncoder
      in_dim: 301
      hidden_dim: 128
      out_dim: 256
    K_step: 100
    schedule_type: "linear"
    norm_scale: 10
```

**Sources:** [tests/test_model_configs.py:108-143](), [nnsvs/diffsinger/diffusion.py:55-87]()

## Inference

### Iterative Sampling

During inference, the model performs iterative denoising over `K_step` timesteps:

```mermaid
graph TD
    Start["Start Inference"]
    Input["Conditioning x<br/>(B, T, in_dim)"]
    
    Input --> Encoder{"Has Encoder?"}
    Encoder -->|Yes| EncFwd["encoder(x, lengths)"]
    Encoder -->|No| Cond["cond = x"]
    EncFwd --> Cond
    
    Cond --> Init["Initialize<br/>x_T ~ N(0, 1)<br/>(B, 1, out_dim, T)"]
    Init --> Loop["for t in [T-1, ..., 0]"]
    
    Loop --> PredNoise["ε_θ = denoise_fn(x_t, t, cond)"]
    PredNoise --> PredX0["x̂_0 = (x_t - √(1-α̅_t)·ε_θ) / √α̅_t"]
    PredX0 --> Clip{"clip_denoised?"}
    Clip -->|Yes| ClipOp["x̂_0 = clamp(x̂_0, -1, 1)"]
    Clip -->|No| Posterior["Compute posterior"]
    ClipOp --> Posterior
    
    Posterior --> Mean["μ_θ(x_t, t)"]
    Mean --> Noise{"t > 0?"}
    Noise -->|Yes| AddNoise["x_{t-1} = μ_θ + σ_t·ε"]
    Noise -->|No| Final["x_0 = μ_θ"]
    AddNoise --> Loop
    
    Final --> Denorm["Denormalize<br/>x_0 * norm_scale"]
    Denorm --> Output["Output<br/>(B, T, out_dim)"]
```

**Inference Steps:**
1. **Initialization:** Sample `x_T ~ N(0, 1)` with shape matching target features
2. **Iterative Denoising:** For each timestep from T-1 to 0:
   - Predict noise using DiffNet: `ε_θ = denoise_fn(x_t, t, cond)`
   - Predict clean data: `x̂_0 = (x_t - √(1-α̅_t)·ε_θ) / √α̅_t`
   - Compute posterior mean and variance
   - Sample `x_{t-1}` (or use mean if t=0)
3. **Denormalization:** Scale output back to original range

**Sources:** [nnsvs/diffsinger/diffusion.py:302-336](), [nnsvs/diffsinger/diffusion.py:181-204]()

## Integration with Multi-stream Models

Diffusion models can be used as sub-models in multi-stream acoustic architectures. The multi-stream models handle the conditional dependencies and combine diffusion-based streams with other prediction types.

### Hybrid Multi-stream Architecture

```mermaid
graph TB
    Input["Linguistic Features"]
    
    subgraph "Stream Predictions"
        LF0["LF0 Stream<br/>(Deterministic or MDN)"]
        MGC["MGC Stream<br/>(Diffusion or MDN)"]
        BAP["BAP Stream<br/>(Diffusion or MDN)"]
        VUV["VUV Stream<br/>(Deterministic)"]
    end
    
    Input --> LF0Pred["lf0_model.forward()"]
    LF0Pred --> LF0
    
    Input --> MGCInp["concat(x, lf0)"]
    LF0 --> MGCInp
    MGCInp --> MGCPred["mgc_model.forward()"]
    MGCPred --> MGC
    
    Input --> BAPInp["concat(x, lf0)"]
    LF0 --> BAPInp
    BAPInp --> BAPPred["bap_model.forward()"]
    BAPPred --> BAP
    
    Input --> VUVInp["concat(x, lf0, bap)"]
    LF0 --> VUVInp
    BAP --> VUVInp
    VUVInp --> VUVPred["vuv_model.forward()"]
    VUVPred --> VUV
    
    LF0 --> Concat["Concatenate Streams"]
    MGC --> Concat
    BAP --> Concat
    VUV --> Concat
    Concat --> Output["Acoustic Features"]
```

**Training Handling:**
For diffusion sub-models in training, the forward pass returns `(noise, x_recon)` tuples that are handled specially:

```python
# Stream-wise loss computation handles diffusion outputs
if isinstance(pred_stream, tuple) and len(pred_stream) == 2:
    noise, x_recon = pred_stream
    # Compute MSE between predicted and true noise
    loss_feats_ = criterion(
        noise.masked_select(mask), x_recon.masked_select(mask)
    )
```

**Inference Handling:**
During inference, diffusion sub-models return reconstructed features (the denoised `x_recon`):

```python
# For evaluation metrics, extract the reconstructed features
if isinstance(pred_mgc, tuple) and len(pred_mgc) == 2:
    # Diffusion case: use reconstructed features
    pred_mgc = pred_mgc[1]
```

**Sources:** [nnsvs/acoustic_models/multistream.py:386-604](), [nnsvs/bin/train_acoustic.py:94-104](), [nnsvs/bin/train_acoustic.py:200-228](), [nnsvs/acoustic_models/util.py:84-116]()

## Prediction Type

Diffusion models return `PredictionType.DIFFUSION`, which indicates the special forward/inference behavior:

```python
def prediction_type(self):
    return PredictionType.DIFFUSION
```

This allows the training and inference infrastructure to handle diffusion models appropriately:
- Training expects `(noise, x_recon)` tuple outputs
- Inference performs iterative sampling
- Loss computation uses noise reconstruction loss

**Sources:** [nnsvs/diffsinger/diffusion.py:155-156](), [nnsvs/base.py](), [nnsvs/bin/train_acoustic.py:62-66]()

## Key Implementation Details

### Normalization

Diffusion models expect data in the range [-1, 1], but NNSVS acoustic features are standardized (zero mean, unit variance). The `GaussianDiffusion` class handles this conversion:

```python
def _norm(self, x, a_max=10):
    """Normalize N(0,1) data to approximately [-1, 1]"""
    return x / a_max

def _denorm(self, x, a_max=10):
    """Denormalize back to N(0,1) range"""
    return x * a_max
```

The `norm_scale` parameter (default: 10) controls this conversion, assuming standardized features are roughly in [-10, 10].

**Sources:** [nnsvs/diffsinger/diffusion.py:147-153]()

### Timestep Handling

Timesteps are sampled uniformly during training and processed sequentially during inference:

```python
# Training: random timestep per batch
t = torch.randint(0, self.K_step, (B,), device=device).long()

# Inference: iterate from T-1 to 0
for i in reversed(range(0, t)):
    x = self.p_sample(x, torch.full((B,), i, device=device, dtype=torch.long), cond)
```

**Sources:** [nnsvs/diffsinger/diffusion.py:289](), [nnsvs/diffsinger/diffusion.py:331-334]()

### Encoder Integration

An optional encoder can preprocess conditioning features before diffusion:

```python
if self.encoder is not None:
    cond = self.encoder(cond, lengths)
# cond is then transposed to (B, M, T) for DiffNet
cond = cond.transpose(1, 2)
```

This is useful when linguistic features need transformation before conditioning the diffusion process.

**Sources:** [nnsvs/diffsinger/diffusion.py:82-84](), [nnsvs/diffsinger/diffusion.py:283-287](), [nnsvs/diffsinger/diffusion.py:306-310]()

## Testing

The test suite validates diffusion model functionality including forward/backward passes and inference:

```python
# Test with standalone encoder
encoder = LSTMEncoder(in_dim=60, hidden_dim=2, out_dim=16, num_layers=2)
model = GaussianDiffusion(
    in_dim=60, out_dim=80,
    denoise_fn=DiffNet(in_dim=80, encoder_hidden_dim=16),
    K_step=100
)
encoder_outs = encoder(x, lengths)
noise, x_recon = model(encoder_outs, lengths, y)

# Test with integrated encoder
model = GaussianDiffusion(
    in_dim=60, out_dim=80,
    denoise_fn=DiffNet(in_dim=80, encoder_hidden_dim=16),
    encoder=LSTMEncoder(in_dim=60, hidden_dim=2, out_dim=16),
    K_step=100
)
noise, x_recon = model(x, lengths, y)
y_hat = model.inference(x, lengths)
```

**Sources:** [tests/test_diffusion.py:57-95](), [tests/test_diffusion.py:97-133]()

---

# Page: Residual F0 Prediction

# Residual F0 Prediction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nnsvs/acoustic_models/__init__.py](nnsvs/acoustic_models/__init__.py)
- [nnsvs/acoustic_models/multistream.py](nnsvs/acoustic_models/multistream.py)
- [nnsvs/acoustic_models/sinsy.py](nnsvs/acoustic_models/sinsy.py)
- [nnsvs/acoustic_models/tacotron_f0.py](nnsvs/acoustic_models/tacotron_f0.py)
- [nnsvs/acoustic_models/util.py](nnsvs/acoustic_models/util.py)
- [nnsvs/base.py](nnsvs/base.py)
- [nnsvs/bin/generate.py](nnsvs/bin/generate.py)
- [nnsvs/bin/synthesis.py](nnsvs/bin/synthesis.py)
- [nnsvs/bin/train.py](nnsvs/bin/train.py)
- [nnsvs/bin/train_acoustic.py](nnsvs/bin/train_acoustic.py)
- [nnsvs/diffsinger/denoiser.py](nnsvs/diffsinger/denoiser.py)
- [nnsvs/diffsinger/diffusion.py](nnsvs/diffsinger/diffusion.py)
- [nnsvs/gen.py](nnsvs/gen.py)
- [nnsvs/layers/__init__.py](nnsvs/layers/__init__.py)
- [nnsvs/layers/conv.py](nnsvs/layers/conv.py)
- [nnsvs/mdn.py](nnsvs/mdn.py)
- [nnsvs/model.py](nnsvs/model.py)
- [nnsvs/multistream.py](nnsvs/multistream.py)
- [nnsvs/train_util.py](nnsvs/train_util.py)
- [tests/test_acoustic_models.py](tests/test_acoustic_models.py)
- [tests/test_diffusion.py](tests/test_diffusion.py)
- [tests/test_mdn.py](tests/test_mdn.py)
- [tests/test_model.py](tests/test_model.py)
- [tests/test_model_configs.py](tests/test_model_configs.py)
- [tests/util.py](tests/util.py)

</details>



## Purpose and Scope

This page documents the residual F0 (fundamental frequency) prediction technique used in NNSVS acoustic models. Residual F0 prediction allows models to predict pitch as an offset from the input musical score's F0 values, rather than predicting absolute F0 values directly. This approach, inspired by :cite:t:`hono2021sinsy`, helps models focus on learning expressive pitch variations while maintaining stability.

For multi-stream acoustic model architectures that use residual F0 prediction, see [Multi-stream Acoustic Models](#7.1). For general acoustic model concepts, see [Acoustic Models](#2.4). For training procedures, see [Standard Model Training](#4.4).

---

## Overview

### Motivation

Traditional acoustic models predict absolute log-F0 values, which requires the model to learn both pitch accuracy (matching the musical score) and expressiveness (vibrato, pitch bends, etc.). Residual F0 prediction decouples these two objectives:

- **Pitch accuracy**: Provided by the input musical score
- **Expressiveness**: Learned as a residual (offset) from the score

This approach offers several advantages:
- More stable training (residuals are smaller than absolute values)
- Better generalization to unseen pitch ranges
- Explicit control over pitch deviation magnitude

### Key Concept

```
predicted_lf0 = input_score_lf0 + residual_lf0
```

Where `residual_lf0` is constrained to a reasonable range (typically ±600 cents) to prevent unbounded deviations.

**Sources:** [nnsvs/acoustic_models/util.py:8-57]()

---

## Architecture

### Residual F0 Model Variants

NNSVS provides several model architectures that support residual F0 prediction:

```mermaid
graph TB
    BaseModel["BaseModel<br/>(has_residual_lf0_prediction)"]
    
    subgraph "Non-Autoregressive Models"
        ResF0Conv["ResF0Conv1dResnet<br/>Conv1d + ResNet"]
        ResF0Var["ResF0VariancePredictor<br/>Conv1d + LayerNorm"]
        ResF0Trans["ResF0TransformerEncoder<br/>Self-attention"]
        ResSkipF0["ResSkipF0FFConvLSTM<br/>FFN + Conv + LSTM"]
    end
    
    subgraph "Autoregressive Models"
        ResF0NAD["ResF0NonAttentiveDecoder<br/>LSTM decoder"]
        MDNResF0NAD["MDNResF0NonAttentiveDecoder<br/>LSTM + MDN"]
        BiLSTMResF0["BiLSTMResF0NonAttentiveDecoder<br/>BiLSTM + MDN"]
    end
    
    BaseModel --> ResF0Conv
    BaseModel --> ResF0Var
    BaseModel --> ResF0Trans
    BaseModel --> ResSkipF0
    BaseModel --> ResF0NAD
    BaseModel --> MDNResF0NAD
    BaseModel --> BiLSTMResF0
    
    style BaseModel fill:#f9f9f9
```

**Diagram: Residual F0 Model Hierarchy**

All residual F0 models inherit from `BaseModel` and implement `has_residual_lf0_prediction()` to return `True`.

**Sources:** [nnsvs/acoustic_models/__init__.py:30-50](), [nnsvs/base.py:149-157]()

---

### Core Implementation

The residual F0 prediction logic is centralized in the `predict_lf0_with_residual()` function:

```mermaid
graph LR
    Input["Input Features<br/>(normalized lf0)"]
    Denorm1["Denormalize<br/>Score LF0"]
    Model["Model Output<br/>(residual)"]
    Tanh["Scaled Tanh<br/>(±600 cents)"]
    Add["Add Residual"]
    Norm["Normalize<br/>Predicted LF0"]
    Output["Output LF0"]
    
    Input --> Denorm1
    Model --> Tanh
    Denorm1 --> Add
    Tanh --> Add
    Add --> Norm
    Norm --> Output
```

**Diagram: Residual F0 Prediction Data Flow**

#### Key Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `in_lf0_idx` | 300 | Index of log-F0 in input features |
| `in_lf0_min` | 5.3936276 | Min log-F0 in input training data |
| `in_lf0_max` | 6.491111 | Max log-F0 in input training data |
| `out_lf0_idx` | 180 | Index of log-F0 in output features |
| `out_lf0_mean` | 5.953093881972361 | Mean of output log-F0 |
| `out_lf0_scale` | 0.23435173188961034 | Scale of output log-F0 |
| `residual_f0_max_cent` | 600 | Max residual in cents (±6 semitones) |

**Sources:** [nnsvs/acoustic_models/util.py:8-57]()

---

## Model Classes

### ResF0Conv1dResnet

A convolutional model with ResNet blocks for residual F0 prediction.

**Location:** [nnsvs/acoustic_models/__init__.py:53-154]()

**Key Features:**
- Conv1d layers with weight normalization
- Residual blocks with dilated convolutions
- Optional MDN output for probabilistic prediction
- Phoneme embedding support

**Configuration Example:**
```yaml
_target_: nnsvs.acoustic_models.ResF0Conv1dResnet
in_dim: 300
hidden_dim: 256
out_dim: 1
num_layers: 4
in_lf0_idx: 300
out_lf0_idx: 180
use_mdn: false
```

**Sources:** [nnsvs/acoustic_models/__init__.py:53-154]()

---

### ResF0VariancePredictor

A variance predictor architecture with residual F0 prediction, based on FastSpeech.

**Location:** [nnsvs/acoustic_models/__init__.py:157-269]()

**Architecture:**
- Stacked Conv1d + ReLU + LayerNorm layers
- Dropout for regularization
- Lightweight design suitable for duration/pitch prediction

**Key Difference from Standard VariancePredictor:**
- Adds residual F0 prediction logic
- Constrains output to reasonable pitch deviations

**Sources:** [nnsvs/acoustic_models/__init__.py:157-269](), [nnsvs/model.py:926-1074]()

---

### ResF0TransformerEncoder

A transformer-based model with residual F0 prediction.

**Location:** [nnsvs/acoustic_models/__init__.py:272-391]()

**Architecture:**
- Multi-head self-attention
- Feed-forward networks
- Positional encoding
- Residual connections

**Advantages:**
- Can model long-range dependencies
- Parallel processing (non-autoregressive)
- Better for capturing global pitch patterns

**Sources:** [nnsvs/acoustic_models/__init__.py:272-391]()

---

### ResSkipF0FFConvLSTM

A hybrid model combining feed-forward, convolutional, and recurrent layers with residual and skip connections.

**Location:** [nnsvs/acoustic_models/sinsy.py:14-239]()

**Architecture Flow:**

```mermaid
graph LR
    Input["Input"] --> FF["Feed-Forward<br/>3 layers"]
    FF --> Conv["Conv1d<br/>3 layers"]
    Conv --> LSTM["Bi-LSTM<br/>2 layers"]
    LSTM --> FC["Linear<br/>Output"]
    
    Input -.skip.-> Add["Add"]
    FF -.skip.-> Add
    Conv -.skip.-> Add
    LSTM --> Add
    Add --> FC
```

**Diagram: ResSkipF0FFConvLSTM Architecture**

**Key Features:**
- Skip connections from input, FF, and Conv layers
- Residual F0 prediction
- Optional MDN for probabilistic output

**Sources:** [nnsvs/acoustic_models/sinsy.py:14-239]()

---

## Integration with Multi-stream Models

Residual F0 models are typically used as the `lf0_model` component in multi-stream acoustic models.

### Example: NPSSMultistreamParametricModel

```mermaid
graph TB
    Input["Linguistic<br/>Features"]
    
    LF0Model["ResF0 LF0 Model<br/>(predict residual)"]
    
    Input --> LF0Model
    
    LF0Model --> LF0Out["Predicted LF0"]
    
    Input --> ConcatMGC["Concat"]
    LF0Out --> ConcatMGC
    ConcatMGC --> MGCModel["MGC Model"]
    
    Input --> ConcatBAP["Concat"]
    LF0Out --> ConcatBAP
    ConcatBAP --> BAPModel["BAP Model"]
    
    Input --> ConcatVUV["Concat"]
    LF0Out --> ConcatVUV
    ConcatBAP --> BAPOut["Predicted BAP"]
    BAPOut --> ConcatVUV
    ConcatVUV --> VUVModel["VUV Model"]
    
    MGCModel --> Output["Multi-stream<br/>Output"]
    LF0Out --> Output
    VUVModel --> Output
    BAPOut --> Output
```

**Diagram: Residual F0 Model in Multi-stream Pipeline**

**Configuration Example:**
```yaml
_target_: nnsvs.acoustic_models.NPSSMultistreamParametricModel
lf0_model:
  _target_: nnsvs.acoustic_models.ResF0VariancePredictor
  in_dim: 300
  out_dim: 1
  in_lf0_idx: 51
  out_lf0_idx: 60
mgc_model:
  _target_: nnsvs.model.MDN
  in_dim: 301  # 300 + 1 (lf0)
  out_dim: 60
```

**Sources:** [nnsvs/acoustic_models/multistream.py:174-384](), [tests/test_acoustic_models.py:300-366]()

---

## Training

### Pitch Regularization Loss

To encourage the model to predict small residuals, a pitch regularization loss is applied during training:

```python
loss = loss_features + pitch_reg_weight * pitch_reg_loss
```

Where:
```python
pitch_reg_loss = |residual_lf0| * dynamic_weight
```

**Location:** [nnsvs/bin/train_acoustic.py:175-194]()

### Dynamic Weighting

The pitch regularization can be weighted differently for different note positions:

```mermaid
graph LR
    Labels["HTS Labels"] --> NoteIdx["Extract Note<br/>Boundaries"]
    NoteIdx --> Weights["Compute<br/>Weights"]
    Weights --> W1["w = 1.0<br/>(note start)"]
    Weights --> W2["w = 0.0<br/>(note middle/end)"]
    
    style W1 fill:#f9f9f9
    style W2 fill:#f9f9f9
```

**Diagram: Dynamic Pitch Regularization Weighting**

This encourages the model to match the score pitch at note onsets while allowing more freedom for pitch variations within notes.

**Sources:** [nnsvs/train_util.py:1357-1425](), [nnsvs/bin/train_acoustic.py:175-194]()

### Training Configuration

```yaml
train:
  pitch_reg_weight: 1.0  # Weight for pitch regularization
  pitch_reg_dyn_ws: 1.0  # Dynamic weighting multiplier
```

**Configuration Check:**

The training script validates residual F0 configurations:

**Sources:** [nnsvs/train_util.py:1428-1508]()

---

## Inference

### Forward Pass

During inference, residual F0 models return both the predicted F0 and the raw residual:

```python
# Multi-stream model forward
out, lf0_residual = model(x, lengths, y)
```

The tuple unpacking is handled automatically in generation scripts:

**Sources:** [nnsvs/gen.py:509-641](), [nnsvs/bin/train_acoustic.py:68-75]()

### Residual Constraint

The residual is constrained using scaled hyperbolic tangent:

```python
max_lf0_ratio = residual_f0_max_cent * np.log(2) / 1200
lf0_residual = max_lf0_ratio * torch.tanh(lf0_residual)
```

This ensures the residual stays within ±`residual_f0_max_cent` cents (default: ±600 cents = ±6 semitones).

**Sources:** [nnsvs/acoustic_models/util.py:35-49]()

---

## Implementation Details

### Model Interface

All residual F0 models implement the following interface:

```python
class ResF0Model(BaseModel):
    def has_residual_lf0_prediction(self):
        return True
    
    def forward(self, x, lengths=None, y=None):
        # ...
        return lf0_pred, lf0_residual
    
    def inference(self, x, lengths=None):
        # ...
        return lf0_pred
```

**Key Methods:**

| Method | Return Type | Description |
|--------|-------------|-------------|
| `forward()` | `(lf0_pred, lf0_residual)` | Training forward pass |
| `inference()` | `lf0_pred` | Inference (no residual returned) |
| `has_residual_lf0_prediction()` | `bool` | Always returns `True` |

**Sources:** [nnsvs/base.py:149-157](), [nnsvs/acoustic_models/__init__.py:53-391]()

### Normalization Workflow

```mermaid
graph TB
    Input1["Input Score LF0<br/>(normalized)"]
    Input2["Model Output<br/>(residual, normalized)"]
    
    Denorm1["Denormalize<br/>lf0 = x * (max - min) + min"]
    Denorm2["Scale Tanh<br/>residual = ±600 cents"]
    
    Add["Add in<br/>Denormalized Space"]
    
    Norm["Normalize<br/>(x - mean) / scale"]
    
    Output["Predicted LF0<br/>(normalized)"]
    
    Input1 --> Denorm1
    Input2 --> Denorm2
    Denorm1 --> Add
    Denorm2 --> Add
    Add --> Norm
    Norm --> Output
```

**Diagram: Normalization and Denormalization Flow**

**Why denormalize before adding?**
- Score F0 uses MinMaxScaler: `[in_lf0_min, in_lf0_max]`
- Output F0 uses StandardScaler: `N(out_lf0_mean, out_lf0_scale)`
- Adding in original F0 space ensures correct scaling

**Sources:** [nnsvs/acoustic_models/util.py:8-57]()

---

## Testing

### Unit Tests

Residual F0 models have comprehensive test coverage:

**Test File:** [tests/test_acoustic_models.py:1-694]()

**Test Cases:**

```python
@pytest.mark.parametrize("num_gaussians", [1, 2, 4])
def test_resf0_conv1d_resnet(num_gaussians):
    model = ResF0Conv1dResnet(
        in_dim=300, 
        out_dim=200,
        use_mdn=True,
        num_gaussians=num_gaussians,
        in_lf0_idx=0,
        out_lf0_idx=180,
        # ...
    )
    _test_model_impl(model, 300, 200)
```

**Tested Configurations:**
- Deterministic vs. probabilistic (MDN) output
- Different Gaussian mixture counts
- Various architectural parameters

**Sources:** [tests/test_acoustic_models.py:32-92]()

---

## Configuration Examples

### Non-Autoregressive ResF0Conv1dResnet

```yaml
netG:
  _target_: nnsvs.acoustic_models.ResF0Conv1dResnet
  in_dim: 300
  hidden_dim: 256
  out_dim: 1
  num_layers: 4
  in_lf0_idx: 300
  in_lf0_min: 5.3936276
  in_lf0_max: 6.491111
  out_lf0_idx: 180
  out_lf0_mean: 5.953093881972361
  out_lf0_scale: 0.23435173188961034
  use_mdn: false
  residual_f0_max_cent: 600
```

### Multi-stream Model with ResF0

```yaml
netG:
  _target_: nnsvs.acoustic_models.NPSSMultistreamParametricModel
  in_dim: 300
  out_dim: 67
  stream_sizes: [60, 1, 1, 5]
  lf0_model:
    _target_: nnsvs.acoustic_models.ResF0VariancePredictor
    in_dim: 300
    out_dim: 1
    num_layers: 5
    hidden_dim: 256
    in_lf0_idx: 51
    in_lf0_min: 5.3936276
    in_lf0_max: 6.491111
    out_lf0_idx: 60
    out_lf0_mean: 5.953093881972361
    out_lf0_scale: 0.23435173188961034
  mgc_model:
    _target_: nnsvs.model.MDN
    in_dim: 301  # 300 + 1 (lf0 conditioning)
    hidden_dim: 512
    out_dim: 60
    num_gaussians: 4
    dim_wise: true
  # ... other stream models
```

**Sources:** [tests/test_acoustic_models.py:223-298](), [tests/test_model_configs.py:54-68]()

---

## Best Practices

### When to Use Residual F0 Prediction

**Recommended for:**
- Acoustic models where pitch expressiveness is important
- Models that need to generalize to different pitch ranges
- Systems where the musical score provides reliable pitch information

**Not recommended for:**
- Timelag models (predict timing, not pitch)
- Duration models (predict phoneme lengths, not pitch)
- Models without access to score F0 in input features

### Parameter Tuning

| Parameter | Typical Range | Notes |
|-----------|---------------|-------|
| `pitch_reg_weight` | 0.1 - 10.0 | Higher = smaller residuals |
| `residual_f0_max_cent` | 300 - 1200 | 600 cents = ±6 semitones is typical |
| `pitch_reg_dyn_ws` | 0.0 - 2.0 | Dynamic weighting multiplier |

### Common Issues

1. **Large residuals during inference:**
   - Increase `pitch_reg_weight`
   - Check that input F0 indices are correct
   - Verify normalization parameters match training data

2. **Artifacts at note boundaries:**
   - Use dynamic weighting (`pitch_reg_dyn_ws > 0`)
   - Check that note boundary detection is correct

3. **Poor pitch matching:**
   - Decrease `pitch_reg_weight` (allow larger residuals)
   - Verify input F0 is properly normalized
   - Check `in_lf0_min` and `in_lf0_max` parameters

**Sources:** [nnsvs/train_util.py:1428-1508](), [nnsvs/bin/train_acoustic.py:175-194]()

---

## Summary

Residual F0 prediction is a key technique in NNSVS for improving pitch prediction in acoustic models:

- **Decouples pitch accuracy from expressiveness**: Model learns offsets from the score
- **Constrained residuals**: Scaled tanh prevents unbounded deviations
- **Flexible architectures**: Works with Conv1d, Transformer, LSTM, and other backbones
- **Pitch regularization**: Training loss encourages small residuals
- **Multi-stream integration**: Used as lf0_model component in multi-stream models

The implementation is centralized in `predict_lf0_with_residual()` and used by multiple model classes, providing a consistent interface for residual F0 prediction across different architectures.

**Sources:** [nnsvs/acoustic_models/util.py:8-57](), [nnsvs/acoustic_models/__init__.py:1-391](), [nnsvs/acoustic_models/multistream.py:1-784]()

---

# Page: MDN and Probabilistic Models

# MDN and Probabilistic Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nnsvs/acoustic_models/__init__.py](nnsvs/acoustic_models/__init__.py)
- [nnsvs/acoustic_models/multistream.py](nnsvs/acoustic_models/multistream.py)
- [nnsvs/acoustic_models/sinsy.py](nnsvs/acoustic_models/sinsy.py)
- [nnsvs/acoustic_models/tacotron_f0.py](nnsvs/acoustic_models/tacotron_f0.py)
- [nnsvs/acoustic_models/util.py](nnsvs/acoustic_models/util.py)
- [nnsvs/base.py](nnsvs/base.py)
- [nnsvs/bin/generate.py](nnsvs/bin/generate.py)
- [nnsvs/bin/synthesis.py](nnsvs/bin/synthesis.py)
- [nnsvs/bin/train.py](nnsvs/bin/train.py)
- [nnsvs/bin/train_acoustic.py](nnsvs/bin/train_acoustic.py)
- [nnsvs/diffsinger/denoiser.py](nnsvs/diffsinger/denoiser.py)
- [nnsvs/diffsinger/diffusion.py](nnsvs/diffsinger/diffusion.py)
- [nnsvs/gen.py](nnsvs/gen.py)
- [nnsvs/layers/__init__.py](nnsvs/layers/__init__.py)
- [nnsvs/layers/conv.py](nnsvs/layers/conv.py)
- [nnsvs/mdn.py](nnsvs/mdn.py)
- [nnsvs/model.py](nnsvs/model.py)
- [nnsvs/multistream.py](nnsvs/multistream.py)
- [nnsvs/train_util.py](nnsvs/train_util.py)
- [tests/test_acoustic_models.py](tests/test_acoustic_models.py)
- [tests/test_diffusion.py](tests/test_diffusion.py)
- [tests/test_mdn.py](tests/test_mdn.py)
- [tests/test_model.py](tests/test_model.py)
- [tests/test_model_configs.py](tests/test_model_configs.py)
- [tests/util.py](tests/util.py)

</details>



This page documents Mixture Density Networks (MDN) and probabilistic prediction capabilities in NNSVS. MDN models predict distributions over output features rather than single deterministic values, enabling the system to capture the inherent uncertainty and multi-modal nature of acoustic features.

For deterministic prediction models, see [Model Types Overview](#2.2). For multi-stream models that combine probabilistic and deterministic predictions, see [Multi-stream Acoustic Models](#7.1).

---

## Purpose and Scope

NNSVS supports probabilistic prediction through Mixture Density Networks, which model the output as a mixture of Gaussian distributions. This is particularly useful for:

- **Duration prediction**: Capturing variation in phoneme lengths
- **Timelag prediction**: Modeling uncertainty in note onset timing  
- **Acoustic feature prediction**: Handling multi-modal distributions in spectral features

The system provides:
- Core MDN layer implementation ([nnsvs/mdn.py]())
- Multiple model architectures with MDN support ([nnsvs/model.py](), [nnsvs/acoustic_models/]())
- Specialized loss computation and inference utilities
- Integration with the training and generation pipelines

---

## MDN Conceptual Overview

```mermaid
graph TB
    subgraph "Input"
        X["Input Features<br/>(B, T, D_in)"]
    end
    
    subgraph "Neural Network"
        NN["Feed-forward or<br/>Recurrent Network"]
        Hidden["Hidden<br/>Representation"]
    end
    
    subgraph "MDNLayer Output"
        Pi["Mixing Coefficients<br/>log_pi<br/>(B, T, G) or (B, T, G, D_out)"]
        Sigma["Std Deviations<br/>log_sigma<br/>(B, T, G, D_out)"]
        Mu["Means<br/>mu<br/>(B, T, G, D_out)"]
    end
    
    subgraph "Interpretation"
        GMM["Mixture of G Gaussians<br/>per output dimension"]
        Formula["p(y|x) = Σ π_k N(y|μ_k,σ_k²)"]
    end
    
    X --> NN
    NN --> Hidden
    Hidden --> Pi
    Hidden --> Sigma
    Hidden --> Mu
    
    Pi --> GMM
    Sigma --> GMM
    Mu --> GMM
    GMM --> Formula
    
    style Pi fill:#e1f5ff
    style Sigma fill:#ffe1f5
    style Mu fill:#f5ffe1
```

**Mixture Density Networks** model the conditional probability density `p(y|x)` as a mixture of Gaussians, where:
- **G**: Number of Gaussian components (typically 8-30)
- **π_k**: Mixing coefficient for component k (sums to 1)
- **μ_k**: Mean of component k
- **σ_k**: Standard deviation of component k

During training, the network learns to predict these parameters to maximize the likelihood of observed data.

Sources: [nnsvs/mdn.py:6-76](), [nnsvs/base.py:24-37]()

---

## MDNLayer Implementation

The core MDN functionality is implemented in `MDNLayer`, which converts hidden representations to mixture parameters.

**MDNLayer Architecture**

```mermaid
graph LR
    subgraph "MDNLayer Forward Pass"
        Input["Hidden Features<br/>(B, T, in_dim)"]
        
        subgraph "Linear Projections"
            LogPi["log_pi linear<br/>in_dim → G or G×D_out"]
            LogSigma["log_sigma linear<br/>in_dim → G×D_out"]
            MuLayer["mu linear<br/>in_dim → G×D_out"]
        end
        
        subgraph "Output Shapes"
            PiOut["log_pi<br/>(B,T,G) or (B,T,G,D_out)"]
            SigmaOut["log_sigma<br/>(B,T,G,D_out)"]
            MuOut["mu<br/>(B,T,G,D_out)"]
        end
        
        Input --> LogPi
        Input --> LogSigma
        Input --> MuLayer
        
        LogPi --> |"log_softmax(dim=2)"| PiOut
        LogSigma --> |"reshape + view"| SigmaOut
        MuLayer --> |"reshape + view"| MuOut
    end
```

**Key Parameters:**
- `in_dim`: Dimension of input hidden features
- `out_dim`: Dimension of output features (e.g., 1 for duration, 67 for acoustic)
- `num_gaussians`: Number of mixture components (default: 8-30)
- `dim_wise`: If True, each output dimension has independent mixture coefficients

**Dimension-wise vs Joint Modeling:**

| Mode | `log_pi` Shape | Description |
|------|---------------|-------------|
| Joint (`dim_wise=False`) | `(B, T, G)` | Single mixture for all output dimensions |
| Dimension-wise (`dim_wise=True`) | `(B, T, G, D_out)` | Independent mixtures per dimension |

The dimension-wise mode is recommended for high-dimensional outputs as it simplifies training.

Sources: [nnsvs/mdn.py:6-76](), [nnsvs/mdn.py:32-44]()

---

## Loss Computation

**MDN Loss Function**

```mermaid
graph TB
    subgraph "Inputs to mdn_loss"
        LogPi["log_pi<br/>(B,T,G) or (B,T,G,D_out)"]
        LogSigma["log_sigma<br/>(B,T,G,D_out)"]
        Mu["mu<br/>(B,T,G,D_out)"]
        Target["target<br/>(B,T,D_out)"]
    end
    
    subgraph "Processing Steps"
        Clip["Clamp log_sigma, log_pi<br/>for numerical stability"]
        Expand["Expand target<br/>(B,T,D_out) → (B,T,G,D_out)"]
        Center["Center: target - mu<br/>Clamp within ±5σ"]
        Gaussian["Create Normal(0, σ)"]
        LogProb["Compute log_prob(centered)"]
    end
    
    subgraph "Loss Aggregation"
        DimWise{"dim_wise?"}
        SumDims["Sum over D_out<br/>(B,T,G,D_out) → (B,T,G)"]
        AddPi["Add log_pi"]
        LogSumExp["Negative logsumexp<br/>over G dimension"]
        FinalLoss["Loss (B,T) or (B)"]
    end
    
    LogPi --> Clip
    LogSigma --> Clip
    Mu --> Center
    Target --> Expand
    
    Clip --> Center
    Expand --> Center
    Center --> Gaussian
    Gaussian --> LogProb
    
    LogProb --> DimWise
    DimWise -->|"False"| SumDims
    DimWise -->|"True"| AddPi
    SumDims --> AddPi
    AddPi --> LogSumExp
    LogSumExp --> FinalLoss
    
    style LogProb fill:#ffe1f5
    style LogSumExp fill:#e1f5ff
```

The loss is the **negative log-likelihood** of the target under the predicted mixture distribution:

```
loss = -log(Σ_k π_k N(y|μ_k,σ_k²))
```

**Numerical Stability Features:**
- Clamp `log_sigma` and `log_pi` to minimum values (default: -7.0)
- Clamp centered targets within ±5σ to prevent overflow
- Use `torch.logsumexp` instead of `log(sum(exp(...)))` for numerical stability

Sources: [nnsvs/mdn.py:78-154]()

---

## Inference Utilities

### Most Probable Parameters

During inference, we need to convert the predicted mixture to a single output. The `mdn_get_most_probable_sigma_and_mu` function selects the Gaussian component with the highest mixing coefficient.

```mermaid
graph LR
    subgraph "mdn_get_most_probable_sigma_and_mu"
        Input["log_pi, log_sigma, mu"]
        ArgMax["argmax(log_pi, dim=2)<br/>Find component with max π"]
        OneHot["Convert to one-hot<br/>(B,T,G) or (B,T,D_out,G)"]
        Select["Multiply & sum<br/>to select component"]
        Output["max_mu: (B,T,D_out)<br/>max_sigma: (B,T,D_out)"]
        
        Input --> ArgMax
        ArgMax --> OneHot
        OneHot --> Select
        Select --> Output
    end
```

**Usage Pattern:**
```python
# During training: compute loss
pi, sigma, mu = model(x, lengths)
loss = mdn_loss(pi, sigma, mu, target)

# During inference: get most probable prediction
mu_pred, sigma_pred = mdn_get_most_probable_sigma_and_mu(pi, sigma, mu)
```

Sources: [nnsvs/mdn.py:167-212]()

### Sampling from Mixture

The `mdn_get_sample` function draws random samples from the predicted distribution:

1. Select the most probable Gaussian component
2. Create a `Normal(max_mu, max_sigma)` distribution
3. Sample from it

This can introduce stochastic variation in synthesis.

Sources: [nnsvs/mdn.py:215-242]()

---

## Model Architectures with MDN Support

**MDN-Enabled Models**

| Model Class | Base Architecture | MDN Mode | Typical Use |
|-------------|------------------|----------|-------------|
| `MDN` | Feed-forward network | Always on | Duration/timelag (legacy) |
| `MDNv2` | FFN + Dropout | Always on | Duration/timelag |
| `RMDN` | LSTM-RNN | Always on | Duration/timelag |
| `Conv1dResnet` | Convolutional + ResNet | Optional via `use_mdn` | Timelag/duration/acoustic |
| `VariancePredictor` | Conv1d stacks | Optional via `use_mdn` | Duration/pitch |
| `FFConvLSTM` | FFN + Conv + LSTM | Optional via `use_mdn` | Acoustic features |

```mermaid
graph TB
    subgraph "Models Always Using MDN"
        MDN["MDN/MDNv2<br/>FFN layers + MDNLayer"]
        RMDN["RMDN<br/>LSTM + MDNLayer"]
    end
    
    subgraph "Models with Optional MDN"
        Conv1d["Conv1dResnet<br/>use_mdn parameter"]
        VarPred["VariancePredictor<br/>use_mdn parameter"]
        FFConv["FFConvLSTM<br/>use_mdn parameter"]
    end
    
    subgraph "Acoustic Models with MDN"
        ResF0["ResF0Conv1dResnet<br/>use_mdn parameter"]
        NPSS["NPSSMDNMultistreamParametricModel<br/>per-stream MDN"]
        MelMDN["MDNMultistreamSeparateF0MelModel<br/>hybrid MDN"]
    end
    
    Base[BaseModel]
    PredType[PredictionType.PROBABILISTIC]
    
    Base --> MDN
    Base --> RMDN
    Base --> Conv1d
    Base --> VarPred
    Base --> FFConv
    Base --> ResF0
    Base --> NPSS
    Base --> MelMDN
    
    MDN --> PredType
    RMDN --> PredType
    Conv1d -.->|"if use_mdn"| PredType
    VarPred -.->|"if use_mdn"| PredType
    FFConv -.->|"if use_mdn"| PredType
```

**Prediction Type Determination:**

All models inherit from `BaseModel` and implement `prediction_type()`:
- Returns `PredictionType.PROBABILISTIC` when using MDN
- Returns `PredictionType.DETERMINISTIC` otherwise

This enables the training/inference code to automatically handle MDN vs non-MDN models.

Sources: [nnsvs/model.py:541-701](), [nnsvs/base.py:6-37]()

---

## Training with MDN Models

**Training Flow for MDN Models**

```mermaid
graph TB
    subgraph "Data Loading"
        Batch["Input/Output Batch<br/>(B, T, D_in/D_out)"]
    end
    
    subgraph "Forward Pass"
        Model["MDN Model<br/>forward(x, lengths, y)"]
        Output["(log_pi, log_sigma, mu)"]
    end
    
    subgraph "Loss Computation"
        CheckType["Check prediction_type()<br/>== PROBABILISTIC?"]
        MDNLoss["mdn_loss(pi, σ, μ, target)<br/>Negative log-likelihood"]
        Mask["Apply sequence mask"]
        ReduceLoss["Mean over batch"]
    end
    
    subgraph "Optimization"
        Backward["loss.backward()"]
        ClipGrad["Gradient clipping<br/>(optional)"]
        OptStep["optimizer.step()"]
    end
    
    Batch --> Model
    Model --> Output
    Output --> CheckType
    CheckType -->|"Yes"| MDNLoss
    MDNLoss --> Mask
    Mask --> ReduceLoss
    ReduceLoss --> Backward
    Backward --> ClipGrad
    ClipGrad --> OptStep
```

**Key Training Code Paths:**

For timelag/duration models: [nnsvs/bin/train.py:46-136]()
```python
def train_step(model, optimizer, in_feats, out_feats, lengths, ...):
    pred_out_feats = model(in_feats, lengths)
    
    if prediction_type == PredictionType.PROBABILISTIC:
        pi, sigma, mu = pred_out_feats
        loss = mdn_loss(pi, sigma, mu, out_feats, reduce=False)
        loss = loss.masked_select(mask).mean()
    else:
        # MSE/L1 loss for deterministic models
        ...
```

For acoustic models: [nnsvs/bin/train_acoustic.py:33-183]()
- Supports hybrid multi-stream models where some streams use MDN
- Per-stream loss computation with optional stream weighting

**Distortion Metrics:**

Even for MDN models, deterministic metrics are computed for monitoring:
```python
if prediction_type == PredictionType.PROBABILISTIC:
    with torch.no_grad():
        pred_out_feats_ = mdn_get_most_probable_sigma_and_mu(pi, sigma, mu)[1]
    distortions = compute_distortions(pred_out_feats_, out_feats, lengths, out_scaler)
```

Sources: [nnsvs/bin/train.py:90-99](), [nnsvs/bin/train.py:119-124]()

---

## Inference and Generation

**Inference with MDN Models**

```mermaid
graph TB
    subgraph "Model Inference Method"
        Input["Input Features<br/>(1, T, D_in)"]
        Forward["model.forward(x, lengths)<br/>Returns (log_pi, log_sigma, mu)"]
        GetMostProb["mdn_get_most_probable_sigma_and_mu<br/>Select highest π component"]
        Output["(max_mu, max_sigma)<br/>(1, T, D_out)"]
    end
    
    subgraph "Post-processing"
        Denorm["Inverse transform<br/>max_mu using out_scaler"]
        CheckDynamic{"Has dynamic<br/>features?"}
        ComputeVar["max_sigma² * scaler.var_<br/>Denormalized variance"]
        MLPG["multi_stream_mlpg<br/>Static + Δ + ΔΔ → Static"]
        Static["Static Features"]
    end
    
    Input --> Forward
    Forward --> GetMostProb
    GetMostProb --> Output
    Output --> Denorm
    Denorm --> CheckDynamic
    CheckDynamic -->|"Yes"| ComputeVar
    ComputeVar --> MLPG
    MLPG --> Static
    CheckDynamic -->|"No"| Static
    
    style GetMostProb fill:#ffe1f5
    style MLPG fill:#e1f5ff
```

**Generation Pipeline Integration:**

The generation functions in [nnsvs/gen.py]() handle MDN models automatically:

**predict_timelag**: [nnsvs/gen.py:52-206]()
```python
if timelag_model.prediction_type() == PredictionType.PROBABILISTIC:
    max_mu, max_sigma = timelag_model.inference(x, [x.shape[1]])
    if np.any(timelag_config.has_dynamic_features):
        max_sigma_sq = max_sigma.squeeze(0).cpu().data.numpy() ** 2 * timelag_out_scaler.var_
        max_mu = timelag_out_scaler.inverse_transform(max_mu.squeeze(0).cpu().data.numpy())
        pred_timelag = multi_stream_mlpg(max_mu, max_sigma_sq, windows, ...)
    else:
        pred_timelag = timelag_out_scaler.inverse_transform(max_mu.squeeze(0).cpu().data.numpy())
```

**predict_duration**: [nnsvs/gen.py:210-322]()
- Similar flow with MDN support
- Returns `(max_mu, max_sigma_sq)` tuple when MDN is used
- Used by `postprocess_duration` for variance-aware phoneme duration normalization

**predict_acoustic**: [nnsvs/gen.py:510-641]()
- Supports both `PredictionType.PROBABILISTIC` and `PredictionType.MULTISTREAM_HYBRID`
- Applies MLPG when dynamic features are present

Sources: [nnsvs/gen.py:146-171](), [nnsvs/gen.py:284-300](), [nnsvs/gen.py:593-623]()

---

## Configuration

**Enabling MDN in Model Configs**

For models with optional MDN support, set `use_mdn=true` in the YAML config:

```yaml
# Example: Conv1dResnet with MDN for timelag prediction
netG:
  _target_: nnsvs.model.Conv1dResnet
  in_dim: 300
  hidden_dim: 64
  out_dim: 1
  num_layers: 4
  use_mdn: true
  num_gaussians: 8
  dim_wise: false
```

For always-MDN models like `MDNv2`:

```yaml
# Example: MDNv2 for duration prediction
netG:
  _target_: nnsvs.model.MDNv2
  in_dim: 300
  hidden_dim: 256
  out_dim: 1
  num_layers: 2
  dropout: 0.5
  num_gaussians: 8
  dim_wise: false
```

**Key Parameters:**

| Parameter | Type | Description | Typical Values |
|-----------|------|-------------|----------------|
| `use_mdn` | bool | Enable MDN output layer | `true` for probabilistic |
| `num_gaussians` | int | Number of mixture components | 4-30 (8 common) |
| `dim_wise` | bool | Independent mixtures per dimension | `true` for high-D outputs |

**Dynamic Features with MDN:**

When using MDN with dynamic features (static + Δ + ΔΔ), ensure the model config specifies:
```yaml
stream_sizes: [1]  # or appropriate stream sizes
has_dynamic_features: [true]
num_windows: 3  # static, delta, delta-delta
```

During inference, MLPG uses the predicted variance (`max_sigma²`) to generate smooth trajectories.

Sources: [nnsvs/model.py:76-141](), [nnsvs/model.py:640-669]()

---

## Multi-stream MDN Models

Multi-stream acoustic models can use MDN for some streams while keeping others deterministic. This is indicated by `PredictionType.MULTISTREAM_HYBRID`.

**NPSSMDNMultistreamParametricModel Example:**

```mermaid
graph LR
    subgraph "Input Features"
        X["Linguistic<br/>Features"]
    end
    
    subgraph "Stream-wise Prediction"
        LF0["LF0 Model<br/>Deterministic or MDN"]
        MGC["MGC Model<br/>MDN"]
        BAP["BAP Model<br/>MDN"]
        VUV["VUV Model<br/>Deterministic"]
    end
    
    subgraph "Per-stream Outputs"
        LF0Out["LF0<br/>(B,T,1) or (π,σ,μ)"]
        MGCOut["MGC<br/>(π,σ,μ) for 60-dim"]
        BAPOut["BAP<br/>(π,σ,μ) for 5-dim"]
        VUVOut["VUV<br/>(B,T,1)"]
    end
    
    X --> LF0
    X --> MGC
    X --> BAP
    X --> VUV
    
    LF0 --> LF0Out
    MGC --> MGCOut
    BAP --> BAPOut
    VUV --> VUVOut
```

Each stream can have its own prediction type. During training, the loss is computed per-stream and aggregated:

```python
for pred_stream, stream, sw in zip(pred_out_feats, streams, weights):
    if isinstance(pred_stream, tuple) and len(pred_stream) == 3:
        # MDN stream
        pi, sigma, mu = pred_stream
        loss_feats_ = mdn_loss(pi, sigma, mu, stream, reduce=False).masked_select(mask_)
    else:
        # Deterministic stream
        loss_feats_ = criterion(pred_stream.masked_select(mask), stream.masked_select(mask))
    
    loss_feats += sw * loss_feats_.mean()
```

Sources: [nnsvs/acoustic_models/multistream.py:386-460](), [nnsvs/bin/train_acoustic.py:81-131]()

---

## Best Practices

**When to Use MDN:**

✅ **Recommended for:**
- Duration prediction (captures natural variation)
- Timelag prediction (uncertainty in onset timing)
- Acoustic features with high variance or multi-modal distributions

❌ **Not recommended for:**
- V/UV prediction (binary, use sigmoid instead)
- Very low-dimensional outputs with unimodal distributions
- When training data is limited (MDN has more parameters)

**Hyperparameter Selection:**

| Scenario | `num_gaussians` | `dim_wise` |
|----------|----------------|-----------|
| 1-D output (duration/timelag) | 8-16 | `false` |
| High-D output (60-D MGC) | 8-30 | `true` |
| Medium-D output (5-D BAP) | 4-8 | `true` |

**Numerical Stability:**
- Use default `log_pi_min=-7.0` and `log_sigma_min=-7.0`
- Monitor for `nan`/`inf` in loss during training
- If unstable, reduce learning rate or `num_gaussians`

**Variance-aware Duration Normalization:**

For MDN duration models, `postprocess_duration` uses the predicted variance for more accurate phoneme duration scaling:
```python
# Variance scaling (eq 16-17 in the paper)
rho = (L_hat - mu.sum()) / sigma_sq.sum()
d_norm = mu + rho * sigma_sq
```

This produces better results than uniform scaling, especially for short notes.

Sources: [nnsvs/gen.py:374-400](), [nnsvs/mdn.py:78-101]()

---

## Summary

**MDN Component Reference:**

| Component | File Path | Description |
|-----------|-----------|-------------|
| `MDNLayer` | [nnsvs/mdn.py:6-76]() | Core mixture layer |
| `mdn_loss` | [nnsvs/mdn.py:78-154]() | Negative log-likelihood loss |
| `mdn_get_most_probable_sigma_and_mu` | [nnsvs/mdn.py:167-212]() | Inference utility |
| `mdn_get_sample` | [nnsvs/mdn.py:215-242]() | Sampling utility |
| `PredictionType.PROBABILISTIC` | [nnsvs/base.py:24-37]() | Enum for MDN models |
| `MDN`, `MDNv2` | [nnsvs/model.py:541-701]() | Feed-forward MDN models |
| `RMDN` | [nnsvs/model.py:454-538]() | RNN-based MDN |

MDN support is deeply integrated throughout NNSVS, from core model architectures through training infrastructure to the generation pipeline. The `PredictionType` enum enables automatic handling of MDN vs deterministic models in all parts of the codebase.

Sources: [nnsvs/mdn.py](), [nnsvs/base.py](), [nnsvs/model.py](), [nnsvs/acoustic_models/]()

---

# Page: Vibrato Modeling

# Vibrato Modeling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nnsvs/bin/conf/prepare_features/acoustic/static_deltadelta.yaml](nnsvs/bin/conf/prepare_features/acoustic/static_deltadelta.yaml)
- [nnsvs/bin/conf/prepare_features/acoustic/static_only.yaml](nnsvs/bin/conf/prepare_features/acoustic/static_only.yaml)
- [nnsvs/bin/conf/prepare_features/duration/defaults.yaml](nnsvs/bin/conf/prepare_features/duration/defaults.yaml)
- [nnsvs/bin/conf/prepare_features/timelag/defaults.yaml](nnsvs/bin/conf/prepare_features/timelag/defaults.yaml)
- [nnsvs/bin/prepare_features.py](nnsvs/bin/prepare_features.py)
- [nnsvs/data/data_source.py](nnsvs/data/data_source.py)

</details>



## Purpose and Scope

This page documents NNSVS's vibrato modeling capabilities, which enable explicit representation and synthesis of vibrato in singing voice. Vibrato modeling extracts vibrato characteristics from training audio and incorporates them as additional feature streams in acoustic models. The system supports two extraction modes ("sine" and "diff") as well as the option to disable vibrato modeling entirely.

For acoustic feature extraction in general, see [Feature Extraction](#3.1). For multi-stream acoustic model architectures that utilize vibrato features, see [Multi-stream Acoustic Models](#7.1).

**Sources:** [nnsvs/data/data_source.py:163-412](), [nnsvs/bin/conf/prepare_features/acoustic/static_only.yaml:51-63]()

---

## Overview

Vibrato is a periodic modulation of pitch that occurs naturally in singing. NNSVS provides optional vibrato modeling that extracts vibrato parameters during feature extraction and adds them as additional streams to acoustic features. This allows acoustic models to learn and reproduce vibrato patterns explicitly rather than implicitly modeling them within the base F0 trajectory.

The vibrato modeling system was introduced in the research documented at https://arxiv.org/abs/2108.02776 and provides three operational modes:

| Mode | Description | Additional Features | Feature Streams |
|------|-------------|---------------------|-----------------|
| `none` | No vibrato modeling | None | [mgc, lf0, vuv, bap] |
| `diff` | Differential F0 | 1D differential F0 | [mgc, lf0, vuv, bap, vib] |
| `sine` | Sine parameters + flag | 2D vibrato params + 1D flag | [mgc, lf0, vuv, bap, vib, vib_flags] |

**Sources:** [nnsvs/data/data_source.py:369-412](), [nnsvs/bin/conf/prepare_features/acoustic/static_only.yaml:51-63]()

---

## Vibrato Modes

### None Mode

When `vibrato_mode` is set to `"none"`, no vibrato modeling is performed. The acoustic features consist of the standard four streams without any vibrato-related features. This is the default and simplest configuration.

**Feature composition:**
- MGC (mel-generalized cepstrum)
- Log F0 (or relative log F0)
- V/UV (voiced/unvoiced flag)
- BAP (band aperiodicity)

**Sources:** [nnsvs/data/data_source.py:409-410]()

### Differential F0 Mode (`diff`)

In differential F0 mode, vibrato is represented as the difference between the original F0 trajectory and a smoothed version. This mode assumes vibrato falls within the 3-8 Hz frequency range typical of singing vibrato.

**Extraction algorithm:**

```mermaid
graph TB
    F0["F0 trajectory<br/>(from harvest/dio/parselmouth)"]
    Smooth["extract_smoothed_f0()<br/>cutoff=3 Hz"]
    Diff["vib = f0 - f0_smooth"]
    Feature["Add vib as 5th stream"]
    
    F0 --> Smooth
    F0 --> Diff
    Smooth --> Diff
    Diff --> Feature
    
    Note1["Removes frequency<br/>components > 3 Hz"]
    Note2["Captures vibrato<br/>modulation"]
    
    Smooth -.-> Note1
    Diff -.-> Note2
```

The smoothed F0 is obtained by applying a lowpass filter with a 3 Hz cutoff, which separates the base pitch contour from the vibrato modulation. The vibrato feature is then the residual between the original and smoothed F0.

**Feature composition:**
- MGC, log F0, V/UV, BAP (standard streams)
- vib: 1D differential F0 (shape: [num_frames, 1])

**Dynamic features:** Can optionally apply delta and delta-delta windows to the vibrato stream if `dynamic_features_flags[4]` is True, resulting in a 3D vibrato stream.

**Sources:** [nnsvs/data/data_source.py:402-408](), [nnsvs/pitch.py (referenced)]()

### Sine Vibrato Mode (`sine`)

Sine mode performs explicit vibrato parameter extraction, representing vibrato as amplitude, frequency, and a binary flag indicating vibrato presence. This mode uses spectral analysis to detect and quantify vibrato characteristics.

**Extraction Pipeline:**

```mermaid
graph TB
    subgraph "F0 Preprocessing"
        F0["F0 trajectory"]
        CheckExtractor{"f0_extractor<br/>== harvest?"}
        UseDIO["Extract F0 with DIO<br/>+ stonemask"]
        UseOriginal["Use original F0"]
        F0Smooth["extract_smoothed_f0()<br/>cutoff=8 Hz"]
    end
    
    subgraph "Cent Conversion"
        ToCent["hz_to_cent_based_c4()<br/>Convert to cents"]
    end
    
    subgraph "Vibrato Detection"
        Likelihood["extract_vibrato_likelihood()<br/>win_length=64, n_fft=256"]
        Params["extract_vibrato_parameters()<br/>threshold=0.12"]
        ExtractMA["Extract m_a (amplitude)"]
        ExtractMF["Extract m_f (frequency)"]
        ExtractFlags["Extract vib_flags"]
    end
    
    subgraph "Post-processing"
        InterpMA["interp1d(m_a, linear)"]
        InterpMF["interp1d(m_f, linear)"]
        Stack["vib = stack([m_a, m_f])"]
    end
    
    F0 --> CheckExtractor
    CheckExtractor -->|Yes| UseDIO
    CheckExtractor -->|No| UseOriginal
    UseDIO --> F0Smooth
    UseOriginal --> F0Smooth
    F0Smooth --> ToCent
    ToCent --> Likelihood
    Likelihood --> Params
    Params --> ExtractMA
    Params --> ExtractMF
    Params --> ExtractFlags
    ExtractMA --> InterpMA
    ExtractMF --> InterpMF
    InterpMA --> Stack
    InterpMF --> Stack
    
    Stack --> VibratoFeatures["vib: [num_frames, 2]<br/>vib_flags: [num_frames, 1]"]
```

**Algorithm details:**

1. **F0 smoothing:** The F0 is smoothed with an 8 Hz cutoff to obtain a base trajectory. For harvest extractor, DIO is used instead because the current algorithm relies on accurate V/UV flags for vibrato detection.

2. **Cent conversion:** F0 is converted to cents relative to C4 (middle C) using `hz_to_cent_based_c4()`. This provides a perceptually relevant scale for vibrato analysis.

3. **Vibrato likelihood:** A spectral analysis is performed with:
   - Window length: 64 frames
   - FFT size: 256 points
   - This identifies regions with periodic F0 modulation characteristic of vibrato

4. **Parameter extraction:** The `extract_vibrato_parameters()` function extracts:
   - `m_a`: Vibrato amplitude (extent of pitch modulation)
   - `m_f`: Vibrato frequency (rate of modulation, typically 3-8 Hz)
   - `vib_flags`: Binary indicator of vibrato presence (threshold: 0.12)

5. **Interpolation:** Parameters are interpolated to provide continuous values across all frames

**Feature composition:**
- MGC, log F0, V/UV, BAP (standard streams)
- vib: 2D vibrato parameters [amplitude, frequency] (shape: [num_frames, 2])
- vib_flags: 1D binary vibrato indicator (shape: [num_frames, 1])

**Dynamic features:** If `dynamic_features_flags[4]` is True, delta and delta-delta windows are applied to the vibrato parameters, resulting in a 6D vibrato stream (2 params × 3 windows). The vib_flags stream typically does not use dynamic features (`dynamic_features_flags[5]` is False).

**Vibrato frequency range:** Based on Sinsy research (2010), the system expects vibrato within approximately 30-150 cent frequency range for detection purposes.

**Sources:** [nnsvs/data/data_source.py:370-401](), [nnsvs/bin/conf/prepare_features/acoustic/static_only.yaml:54-56]()

---

## Feature Stream Organization

The vibrato mode affects the dimensionality and organization of acoustic features. The following diagram shows how features are concatenated based on the vibrato mode:

```mermaid
graph TB
    subgraph "Input Features"
        MGC["mgc<br/>(60 or 180 dims)"]
        F0["f0_target<br/>(1 or 3 dims)"]
        VUV["vuv<br/>(1 dim)"]
        BAP["bap<br/>(depends on config)"]
    end
    
    subgraph "Vibrato Features"
        VibDiff["vib (diff mode)<br/>(1 or 3 dims)"]
        VibSine["vib (sine mode)<br/>(2 or 6 dims)"]
        VibFlags["vib_flags<br/>(1 dim)"]
    end
    
    subgraph "Concatenation Logic"
        ModeCheck{"vibrato_mode"}
        NoneConcat["hstack([mgc, f0, vuv, bap])"]
        DiffConcat["hstack([mgc, f0, vuv, bap, vib])"]
        SineConcat["hstack([mgc, f0, vuv, bap, vib, vib_flags])"]
    end
    
    MGC --> ModeCheck
    F0 --> ModeCheck
    VUV --> ModeCheck
    BAP --> ModeCheck
    VibDiff --> DiffConcat
    VibSine --> SineConcat
    VibFlags --> SineConcat
    
    ModeCheck -->|"none"| NoneConcat
    ModeCheck -->|"diff"| DiffConcat
    ModeCheck -->|"sine"| SineConcat
    
    NoneConcat --> Output4["features: 4 streams"]
    DiffConcat --> Output5["features: 5 streams"]
    SineConcat --> Output6["features: 6 streams"]
```

**Dimension calculation examples:**

Assuming default WORLD features with `mgc_order=59`, `num_windows=3` (static + delta + delta-delta):

| Stream | Static Only | With Dynamic Features |
|--------|-------------|----------------------|
| mgc | 60 | 180 (60 × 3) |
| lf0 | 1 | 3 (1 × 3) |
| vuv | 1 | 1 (no dynamics) |
| bap | 5 | 15 (5 × 3) |
| vib (diff) | 1 | 3 (1 × 3) |
| vib (sine) | 2 | 6 (2 × 3) |
| vib_flags | 1 | 1 (no dynamics) |

**Total feature dimensions:**
- **None mode (static):** 67 dims
- **None mode (dynamic):** 199 dims
- **Diff mode (static):** 68 dims
- **Diff mode (dynamic):** 202 dims (if vib uses dynamics)
- **Sine mode (static):** 69 dims
- **Sine mode (dynamic):** 206 dims (if vib uses dynamics, vib_flags doesn't)

**Sources:** [nnsvs/data/data_source.py:492-516](), [nnsvs/bin/conf/prepare_features/acoustic/static_only.yaml:40-44]()

---

## Configuration

### Configuration Parameters

Vibrato modeling is configured in the acoustic feature extraction configuration, typically in `conf/prepare_features/acoustic/*.yaml` files.

**Key parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `vibrato_mode` | str | `"none"` | Vibrato modeling mode: "none", "diff", or "sine" |
| `dynamic_features_flags` | list[bool] | `[True, True, False, True, True, False]` | Enable/disable dynamics for each stream |

The `dynamic_features_flags` list corresponds to streams in order:
1. MGC (index 0)
2. Log F0 (index 1)
3. V/UV (index 2)
4. BAP (index 3)
5. Vibrato parameters (index 4) - only used if vibrato_mode != "none"
6. Vibrato flags (index 5) - only used if vibrato_mode == "sine"

**Sources:** [nnsvs/bin/conf/prepare_features/acoustic/static_only.yaml:51-63](), [nnsvs/data/data_source.py:205-208]()

### Configuration Examples

**Example 1: Differential vibrato with dynamic features**
```yaml
vibrato_mode: diff
num_windows: 3
dynamic_features_flags: [True, True, False, True, True, False]
```
This produces 5 streams with vibrato having static + delta + delta-delta.

**Example 2: Sine vibrato, static only**
```yaml
vibrato_mode: sine
num_windows: 1
dynamic_features_flags: [False, False, False, False, False, False]
```
This produces 6 streams, all static-only.

**Example 3: No vibrato modeling (default)**
```yaml
vibrato_mode: none
num_windows: 3
dynamic_features_flags: [True, True, False, True]
```
This produces 4 standard streams. Note that `dynamic_features_flags` only needs 4 elements.

**Sources:** [nnsvs/bin/conf/prepare_features/acoustic/static_only.yaml](), [nnsvs/bin/conf/prepare_features/acoustic/static_deltadelta.yaml]()

---

## Integration with Feature Extraction Pipeline

Vibrato extraction is integrated into the acoustic feature extraction pipeline within the `WORLDAcousticSource` and `MelF0AcousticSource` classes.

```mermaid
graph TB
    subgraph "WORLDAcousticSource.collect_features()"
        LoadWav["Load WAV file"]
        ExtractF0["Extract F0<br/>(harvest/dio/parselmouth)"]
        CorrectF0["Optional F0 correction<br/>(if correct_f0=True)"]
        ExtractWorld["Extract WORLD features<br/>(MGC, BAP)"]
        
        VibCheck{"vibrato_mode?"}
        
        VibNone["vib = None<br/>vib_flags = None"]
        VibDiff["Smooth F0 (3 Hz)<br/>vib = f0 - f0_smooth"]
        VibSine["Smooth F0 (8 Hz)<br/>Convert to cents<br/>Extract likelihood<br/>Extract parameters"]
        
        DynamicCheck["Apply delta windows<br/>(if enabled)"]
        Concat["Concatenate streams<br/>based on mode"]
        Return["Return features,<br/>waveform,<br/>pf_features"]
    end
    
    LoadWav --> ExtractF0
    ExtractF0 --> CorrectF0
    CorrectF0 --> ExtractWorld
    ExtractWorld --> VibCheck
    
    VibCheck -->|"none"| VibNone
    VibCheck -->|"diff"| VibDiff
    VibCheck -->|"sine"| VibSine
    
    VibNone --> DynamicCheck
    VibDiff --> DynamicCheck
    VibSine --> DynamicCheck
    
    DynamicCheck --> Concat
    Concat --> Return
```

**Processing stages:**

1. **Audio loading and F0 extraction:** Standard F0 extraction is performed using the configured extractor (harvest, dio, or parselmouth).

2. **Optional F0 correction:** If `correct_f0` is enabled, F0 is adjusted based on the musical score.

3. **Vibrato parameter extraction:** Depending on `vibrato_mode`, vibrato features are extracted (or set to None).

4. **Dynamic feature computation:** Delta and delta-delta features are computed for streams where `dynamic_features_flags[i]` is True.

5. **Feature concatenation:** All streams are concatenated horizontally to form the final feature matrix.

**Sources:** [nnsvs/data/data_source.py:216-547]()

---

## Usage in Training Pipeline

### Feature Preparation

Vibrato features are extracted during the feature preparation stage (Stage 1 in the recipe workflow) using the `prepare_features.py` script.

**Command execution:**
```bash
python nnsvs/bin/prepare_features.py \
    utt_list=data/train.list \
    out_dir=dump \
    acoustic.vibrato_mode=diff \
    acoustic.num_windows=3
```

The script uses Hydra configuration and instantiates `WORLDAcousticSource` with the specified vibrato mode.

**Sources:** [nnsvs/bin/prepare_features.py:154-181]()

### Model Configuration

When training acoustic models with vibrato features, the output dimension must match the total feature dimensionality including vibrato streams.

**Important considerations:**

1. **Output dimension:** The model's `out_dim` parameter must account for vibrato features:
   - None mode: Standard dimension (e.g., 199 for dynamic WORLD features)
   - Diff mode: Add vibrato stream dimension (e.g., 199 + 3 = 202 with dynamics)
   - Sine mode: Add vibrato + flags dimensions (e.g., 199 + 6 + 1 = 206 with dynamics)

2. **Stream configuration:** For multi-stream models, vibrato streams must be specified in the stream configuration:
   ```yaml
   # Example for sine mode with dynamics
   stream_sizes: [180, 3, 1, 15, 6, 1]  # [mgc, lf0, vuv, bap, vib, vib_flags]
   has_dynamic_features: [True, True, False, True, True, False]
   ```

3. **MLPG processing:** During synthesis, if dynamic features are used, MLPG (Maximum Likelihood Parameter Generation) must be applied to reconstruct smooth static trajectories from predicted static+dynamic features.

**Sources:** [nnsvs/data/data_source.py:205-208](), [nnsvs/bin/conf/prepare_features/acoustic/static_only.yaml:60-62]()

---

## Relationship to Pitch Processing Functions

Vibrato extraction relies on several utility functions from the `nnsvs.pitch` module:

| Function | Purpose | Used In |
|----------|---------|---------|
| `extract_smoothed_f0()` | Lowpass filter F0 with specified cutoff | Both diff and sine modes |
| `extract_smoothed_continuous_f0()` | Smooth continuous F0 to avoid discontinuities | F0 preprocessing |
| `extract_vibrato_likelihood()` | Spectral analysis to detect vibrato | Sine mode |
| `extract_vibrato_parameters()` | Extract amplitude, frequency, and flags | Sine mode |
| `hz_to_cent_based_c4()` | Convert Hz to cents relative to C4 | Sine mode |
| `lowpass_filter()` | General lowpass filtering | F0 smoothing |

These functions implement the signal processing algorithms necessary for vibrato analysis and are imported at [nnsvs/data/data_source.py:15-23]().

**Sources:** [nnsvs/data/data_source.py:15-23](), [nnsvs/pitch.py (referenced)]()

---

## Practical Recommendations

### Choosing a Vibrato Mode

**Use `none` when:**
- The singing style has minimal or no vibrato
- Training data is limited
- Simpler models are preferred
- F0 modeling is already sufficient

**Use `diff` when:**
- Moderate vibrato modeling is desired
- Keeping feature dimensionality low is important
- The vibrato characteristics are relatively simple

**Use `sine` when:**
- Explicit vibrato control is needed
- Training data contains significant vibrato variation
- The application requires vibrato manipulation (e.g., adjusting vibrato depth)
- Maximum fidelity to training data vibrato is desired

### Dynamic Features

Enabling dynamic features for vibrato streams (`dynamic_features_flags[4] = True`) provides smoother parameter trajectories but increases feature dimensionality and model complexity. This is generally recommended when:
- Dynamic features are used for other streams (MGC, F0, BAP)
- Training data is abundant
- Synthesis quality is prioritized over model size

### Compatibility Notes

- **MelF0AcousticSource:** Currently only supports differential vibrato mode through similar F0 smoothing logic, not the full sine mode (as MelF0AcousticSource does not implement sine mode parameter extraction in the provided code).
- **Post-filter features:** Vibrato features are included in post-filter features (`pf_features`) with the same configuration as main acoustic features.
- **MLPG:** If using dynamic features for vibrato, ensure MLPG processing is correctly configured during synthesis.

**Sources:** [nnsvs/data/data_source.py:148-547](), [nnsvs/data/data_source.py:550-819]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [README.md](README.md)
- [docs/Makefile](docs/Makefile)
- [docs/conf.py](docs/conf.py)
- [docs/devdocs.rst](docs/devdocs.rst)
- [docs/installation.rst](docs/installation.rst)
- [docs/papers.rst](docs/papers.rst)
- [docs/refs.bib](docs/refs.bib)
- [setup.py](setup.py)
- [tests/test_recipes.sh](tests/test_recipes.sh)

</details>



This page provides comprehensive guidance for developers who want to contribute to the NNSVS codebase itself. It covers repository structure, development environment setup, testing procedures, continuous integration, and code quality standards.

**Scope**: This guide is for **NNSVS library contributors**. For training your own SVS models using NNSVS, see the [Recipe System](#6). For general installation, see [Installation and Setup](#1.2).

---

## Repository Organization

The NNSVS repository follows a clear separation between the core library, reproducible recipes, documentation, and testing infrastructure.

### Repository Structure

```mermaid
graph TB
    subgraph "Repository Root"
        nnsvs["nnsvs/<br/>Core Python Library"]
        recipes["recipes/<br/>Training Recipes"]
        docs["docs/<br/>Sphinx Documentation"]
        tests["tests/<br/>Test Suite"]
        utils["utils/<br/>Recipe Utilities"]
        notebooks["notebooks/<br/>Jupyter Notebooks"]
        setup["setup.py<br/>Package Definition"]
        ci[".github/workflows/ci.yml<br/>CI/CD Pipeline"]
        pysen[".pysen.yaml<br/>Linting Config"]
    end
    
    subgraph "nnsvs/ Components"
        bin["nnsvs/bin/<br/>CLI Entry Points"]
        acoustic["nnsvs/acoustic_models.py"]
        base["nnsvs/base.py<br/>BaseModel"]
        train_util["nnsvs/train_util.py"]
        data_source["nnsvs/data_source.py"]
        gen["nnsvs/gen.py"]
        mdn["nnsvs/mdn.py"]
        dsp["nnsvs/dsp.py"]
        spsvs["nnsvs/svs.py<br/>SPSVS class"]
        neutrino["nnsvs/neutrino.py"]
    end
    
    subgraph "recipes/ Structure"
        recipe_run["run.sh<br/>Main workflow"]
        recipe_conf["conf/<br/>Hydra configs"]
        recipe_scripts["00-svs-*.sh<br/>Stage scripts"]
    end
    
    subgraph "tests/ Components"
        pytest_tests["test_*.py<br/>Unit tests"]
        recipe_tests["test_recipes.sh<br/>Integration tests"]
    end
    
    nnsvs --> bin
    nnsvs --> acoustic
    nnsvs --> base
    nnsvs --> train_util
    nnsvs --> data_source
    nnsvs --> gen
    nnsvs --> mdn
    nnsvs --> dsp
    nnsvs --> spsvs
    nnsvs --> neutrino
    
    recipes --> recipe_run
    recipes --> recipe_conf
    recipes --> recipe_scripts
    
    tests --> pytest_tests
    tests --> recipe_tests
    
    setup -.-> nnsvs
    ci -.-> tests
```

**Sources**: [docs/devdocs.rst:18-28](), [setup.py:1-93]()

### Key Directory Responsibilities

| Directory | Purpose | Key Files |
|-----------|---------|-----------|
| `nnsvs/` | Core library implementation | `base.py`, `acoustic_models.py`, `train_util.py`, `gen.py`, `svs.py` |
| `nnsvs/bin/` | CLI entry points | `train.py`, `train_acoustic.py`, `generate.py`, `synthesis.py` |
| `recipes/` | Reproducible training workflows | `run.sh`, `conf/`, stage scripts |
| `tests/` | Test suite | `test_*.py`, `test_recipes.sh` |
| `utils/` | Recipe utilities | `merge_postfilters.py`, conversion scripts |
| `docs/` | Sphinx documentation | `*.rst`, `conf.py`, `refs.bib` |
| `notebooks/` | Interactive development | Jupyter notebooks for debugging |

**Sources**: [docs/devdocs.rst:18-28]()

---

## Development Environment Setup

### Installation for Development

Install NNSVS in **editable mode** with all development dependencies:

```bash
git clone https://github.com/nnsvs/nnsvs.git && cd nnsvs
pip install -e ".[dev,lint,test,docs]"
```

The `-e` flag enables editable mode, making local code changes immediately available without reinstalling.

**Sources**: [docs/devdocs.rst:6-15](), [docs/installation.rst:43-51]()

### Dependency Groups

The [setup.py:40-76]() file defines multiple dependency groups:

| Group | Purpose | Key Packages |
|-------|---------|--------------|
| Core (required) | Basic NNSVS functionality | `torch`, `hydra-core`, `librosa`, `pyworld`, `nnmnkwii`, `pysinsy` |
| `dev` | Training features | `matplotlib`, `seaborn`, `mlflow`, `optuna`, `hydra-optuna-sweeper` |
| `lint` | Code quality tools | `pysen`, `mypy`, `black`, `flake8`, `isort` |
| `test` | Testing | `pytest` |
| `docs` | Documentation building | `sphinx`, `nbsphinx`, `sphinxcontrib-bibtex` |

**Sources**: [setup.py:24-76]()

### External Vocoder Dependencies

For complete development capabilities, install neural vocoder implementations:

```bash
# NSF implementations for ParallelWaveGAN
pip install git+https://github.com/nnsvs/ParallelWaveGAN@nnsvs --no-build-isolation

# hn-uSFGAN
pip install git+https://github.com/nnsvs/HN-UnifiedSourceFilterGAN@nnsvs --no-build-isolation

# SiFi-GAN
pip install git+https://github.com/nnsvs/SiFiGAN@nnsvs --no-build-isolation
```

**Sources**: [.github/workflows/ci.yml:58-63]()

### CLI Entry Points

The package provides multiple CLI commands defined in [setup.py:77-91]():

| Command | Module | Purpose |
|---------|--------|---------|
| `nnsvs-prepare-features` | `nnsvs.bin.prepare_features` | Extract acoustic/linguistic features |
| `nnsvs-fit-scaler` | `nnsvs.bin.fit_scaler` | Fit normalization scalers |
| `nnsvs-train` | `nnsvs.bin.train` | Train timelag/duration models |
| `nnsvs-train-acoustic` | `nnsvs.bin.train_acoustic` | Train acoustic models |
| `nnsvs-train-postfilter` | `nnsvs.bin.train_postfilter` | Train GAN-based post-filters |
| `nnsvs-generate` | `nnsvs.bin.generate` | Generate features from labels |
| `nnsvs-synthesis` | `nnsvs.bin.synthesis` | Synthesize waveforms |

**Sources**: [setup.py:77-91]()

---

## Testing Infrastructure

NNSVS employs a two-tier testing strategy: **unit tests** with pytest and **integration tests** via recipe execution.

### Testing Workflow

```mermaid
graph LR
    subgraph "Developer Actions"
        code["Code Changes"]
        run_format["pysen run format"]
        run_lint["pysen run lint"]
        run_pytest["pytest --cov"]
        run_recipes["./tests/test_recipes.sh"]
    end
    
    subgraph "Test Execution"
        unit_tests["Unit Tests<br/>test_*.py"]
        recipe_test_48k["Recipe: test-48k-melf0"]
        recipe_test_world["Recipe: test-48k-world"]
    end
    
    subgraph "Validation"
        coverage["Coverage Report<br/>codecov"]
        pass_fail["All Tests Pass?"]
    end
    
    code --> run_format
    run_format --> run_lint
    run_lint --> run_pytest
    run_pytest --> unit_tests
    unit_tests --> run_recipes
    run_recipes --> recipe_test_48k
    run_recipes --> recipe_test_world
    recipe_test_48k --> coverage
    recipe_test_world --> coverage
    coverage --> pass_fail
```

**Sources**: [tests/test_recipes.sh:1-205](), [.github/workflows/ci.yml:69-85]()

### Running Unit Tests

Execute pytest with coverage reporting:

```bash
pip install pytest pytest-cov
pytest --cov=./ --cov-report=xml -v -s
```

The `-v` flag enables verbose output, `-s` shows print statements, and `--cov` generates coverage metrics.

**Sources**: [.github/workflows/ci.yml:70-72](), [docs/devdocs.rst:56-65]()

### Recipe Integration Tests

The [tests/test_recipes.sh:1-205]() script validates the complete training pipeline:

```bash
./tests/test_recipes.sh
```

This script:
1. Sets `RUNNING_TEST_RECIPES=1` environment variable
2. Tests `nit-song070/test-48k-melf0` recipe with mel-spectrogram features
3. Tests `nit-song070/test-48k-world` recipe with WORLD parametric features
4. Validates each stage: data prep, timelag, duration, acoustic, post-filter, vocoder
5. Tests model packaging (stage 99)

**Sources**: [tests/test_recipes.sh:1-205]()

### Recipe Test Coverage

The integration tests cover multiple model configurations:

**Mel-spectrogram Recipe** ([tests/test_recipes.sh:16-93]()):
- Normal setup (stages -1 to 4)
- Multi-stream acoustic model
- Mel-based post-filter training (stages 7-8)
- Neural vocoder training with hn-sinc-nsf (stages 9-10)
- hn-uSFGAN training (stage 11)
- SiFi-GAN training (stage 13)
- Model packaging with different vocoders (stage 99)

**WORLD Recipe** ([tests/test_recipes.sh:99-205]()):
- Normal setup (stages -1 to 6)
- Sinsy baseline model
- Multi-stream acoustic model
- Separate post-filters for MGC and BAP streams
- Post-filter merging with `merge_postfilters.py`
- Neural vocoder variants
- Analysis-by-synthesis (stage 12)

**Sources**: [tests/test_recipes.sh:16-205]()

---

## Continuous Integration Pipeline

NNSVS uses GitHub Actions for automated testing across multiple platforms and Python versions.

### CI/CD Workflow Architecture

```mermaid
graph TB
    subgraph "Trigger Events"
        push["Push to master"]
        pr["Pull Request"]
    end
    
    subgraph "Matrix Strategy"
        ubuntu37["Ubuntu 20.04<br/>Python 3.7"]
        ubuntu38["Ubuntu 20.04<br/>Python 3.8"]
        ubuntu39["Ubuntu 20.04<br/>Python 3.9"]
        ubuntu310["Ubuntu 20.04<br/>Python 3.10"]
        ubuntu311["Ubuntu 20.04<br/>Python 3.11"]
        macos39["macOS latest<br/>Python 3.9"]
        windows39["Windows latest<br/>Python 3.9"]
    end
    
    subgraph "Build Steps"
        checkout["actions/checkout@v3"]
        setup_python["actions/setup-python@v4"]
        install_os["Install OS Dependencies<br/>libsamplerate, libsndfile"]
        install_deps["pip install -r requirements.txt<br/>pip install -e .[dev,lint,test]"]
        install_vocoders["Install PWG, uSFGAN, SiFiGAN"]
    end
    
    subgraph "Validation Steps"
        lint["pysen run lint"]
        pytest["pytest --cov"]
        upload_cov["Upload to Codecov"]
        test_recipes["./tests/test_recipes.sh<br/>(Linux only)"]
    end
    
    push --> ubuntu37
    push --> ubuntu38
    push --> ubuntu39
    push --> ubuntu310
    push --> ubuntu311
    push --> macos39
    push --> windows39
    
    pr --> ubuntu37
    pr --> ubuntu38
    
    ubuntu37 --> checkout
    checkout --> setup_python
    setup_python --> install_os
    install_os --> install_deps
    install_deps --> install_vocoders
    install_vocoders --> lint
    lint --> pytest
    pytest --> upload_cov
    upload_cov --> test_recipes
```

**Sources**: [.github/workflows/ci.yml:1-86]()

### Platform-Specific Dependencies

The CI pipeline installs platform-specific dependencies ([.github/workflows/ci.yml:40-50]()):

| Platform | Dependencies | Installation |
|----------|--------------|--------------|
| Linux (Ubuntu 20.04) | `libsamplerate0`, `libsndfile1` | `apt-get install` |
| macOS | `libsamplerate` | `brew install` |
| Windows | (none required) | N/A |

**Sources**: [.github/workflows/ci.yml:40-50]()

### Test Execution Strategy

The CI workflow executes tests in this order:

1. **Linting** ([.github/workflows/ci.yml:65-67]()): `pysen run lint` validates code style
2. **Unit Tests** ([.github/workflows/ci.yml:69-72]()): `pytest --cov=./ --cov-report=xml`
3. **Coverage Upload** ([.github/workflows/ci.yml:73-77]()): `codecov/codecov-action@v3`
4. **Recipe Tests** ([.github/workflows/ci.yml:78-85]()): `./tests/test_recipes.sh` (Linux only)

Recipe tests run **only on Linux** due to their computational cost and to avoid redundant testing across platforms.

**Sources**: [.github/workflows/ci.yml:65-85]()

---

## Code Quality Standards

NNSVS enforces consistent code quality using **pysen**, which orchestrates multiple linting and formatting tools.

### Code Quality Toolchain

```mermaid
graph LR
    subgraph "Developer Tools"
        pysen["pysen<br/>Unified interface"]
    end
    
    subgraph "Formatting Tools"
        black["black<br/>Code formatter<br/>Version: 19.19b0-20.8"]
        isort["isort<br/>Import sorter<br/>Version: 4.3-5.2.0"]
    end
    
    subgraph "Linting Tools"
        flake8["flake8<br/>Style checker<br/>Version: 3.7-4"]
        flake8_bugbear["flake8-bugbear<br/>Bug detector"]
        mypy["mypy<br/>Type checker<br/>Version: <=0.910"]
    end
    
    subgraph "Commands"
        format_cmd["pysen run format"]
        lint_cmd["pysen run lint"]
    end
    
    pysen --> black
    pysen --> isort
    pysen --> flake8
    pysen --> flake8_bugbear
    pysen --> mypy
    
    format_cmd --> black
    format_cmd --> isort
    
    lint_cmd --> flake8
    lint_cmd --> flake8_bugbear
    lint_cmd --> mypy
```

**Sources**: [setup.py:64-74](), [docs/devdocs.rst:36-53]()

### Formatting Code

Apply automatic code formatting before committing:

```bash
pysen run format
```

This command:
- Runs **black** to reformat Python code to consistent style
- Runs **isort** to sort and organize import statements

**Sources**: [docs/devdocs.rst:39-46]()

### Linting Code

Validate code quality without modifying files:

```bash
pysen run lint
```

This command executes:
- **flake8**: Checks PEP 8 style guide compliance
- **flake8-bugbear**: Detects common bugs and design problems
- **mypy**: Performs static type checking

All linting must pass before submitting a pull request.

**Sources**: [docs/devdocs.rst:48-53](), [.github/workflows/ci.yml:65-67]()

### Docstring Style

NNSVS follows **Google's docstring style** for all Python documentation. Example:

```python
def example_function(param1: int, param2: str) -> bool:
    """Brief description of function.
    
    Longer description if needed.
    
    Args:
        param1: Description of param1.
        param2: Description of param2.
        
    Returns:
        Description of return value.
        
    Raises:
        ValueError: Description of when this is raised.
    """
```

**Sources**: [docs/devdocs.rst:30-34]()

---

## Development Workflow

### Contribution Process

```mermaid
graph TB
    subgraph "Setup Phase"
        fork["Fork Repository"]
        clone["git clone"]
        install["pip install -e .[dev,lint,test]"]
    end
    
    subgraph "Development Phase"
        branch["Create Feature Branch"]
        code["Write Code"]
        test_local["Run Local Tests<br/>pytest -v -s"]
        format["pysen run format"]
        lint["pysen run lint"]
    end
    
    subgraph "Validation Phase"
        commit["git commit"]
        push["git push"]
        pr["Create Pull Request"]
        ci_run["CI Tests Run<br/>Multi-platform"]
        review["Code Review"]
    end
    
    subgraph "Integration Phase"
        approval["Approval"]
        merge["Merge to master"]
        deploy["Package Released<br/>PyPI"]
    end
    
    fork --> clone
    clone --> install
    install --> branch
    branch --> code
    code --> test_local
    test_local --> format
    format --> lint
    lint --> commit
    commit --> push
    push --> pr
    pr --> ci_run
    ci_run --> review
    review --> approval
    approval --> merge
    merge --> deploy
```

**Sources**: [docs/devdocs.rst:1-75](), [.github/workflows/ci.yml:1-86]()

### Pre-commit Checklist

Before submitting a pull request, ensure:

1. **Tests pass locally**: `pytest -v -s`
2. **Code is formatted**: `pysen run format`
3. **Linting passes**: `pysen run lint`
4. **Recipe tests pass** (if modifying core training logic): `./tests/test_recipes.sh`
5. **Documentation updated** (if adding new features)
6. **Docstrings added** (following Google style)

**Sources**: [docs/devdocs.rst:56-65]()

### Building Documentation Locally

To preview documentation changes:

```bash
pip install -e ".[docs]"
sphinx-autobuild docs docs/_build/html/
```

This starts a local server with auto-reload on file changes, typically at `http://localhost:8000`.

**Sources**: [docs/devdocs.rst:67-74]()

---

## Advanced Development Topics

### Adding New Models

When implementing a new model architecture:

1. **Inherit from `BaseModel`**: All models must extend the class defined in `nnsvs/base.py`
2. **Implement required methods**: `forward()`, `inference()`, `prediction_type()`
3. **Add Hydra config**: Create corresponding YAML in `recipes/*/conf/model/`
4. **Write unit tests**: Add tests covering forward/inference passes
5. **Update documentation**: Add model to relevant wiki pages

**Sources**: [nnsvs/base.py]() (implied from architecture diagrams)

### Modifying Training Infrastructure

Changes to `nnsvs/train_util.py` may affect:
- All training scripts (`nnsvs-train`, `nnsvs-train-acoustic`, `nnsvs-train-postfilter`)
- Recipe workflows across all datasets
- Checkpoint format and backward compatibility

Ensure thorough testing with `./tests/test_recipes.sh` before submitting.

**Sources**: [tests/test_recipes.sh:1-205]()

### Versioning and Compatibility

NNSVS version is defined in `nnsvs/version.py` and imported by [setup.py:6]():

```python
version = SourceFileLoader("nnsvs.version", "nnsvs/version.py").load_module().version
```

Breaking changes should be documented in release notes and may require:
- Migration scripts for old checkpoints
- Updated recipe configurations
- Documentation of deprecated features

**Sources**: [setup.py:6]()

---

## Summary

This development guide has covered:

- **Repository structure** with clear separation of library, recipes, tests, and documentation
- **Development setup** using editable install with all dependency groups
- **Testing infrastructure** combining pytest unit tests and recipe integration tests
- **CI/CD pipeline** with multi-platform GitHub Actions workflows
- **Code quality standards** enforced via pysen (black, isort, flake8, mypy)
- **Contribution workflow** from fork to merge

For specific topics:
- **Training models**: See [Recipe System](#6)
- **Model architectures**: See [Core Architecture](#2) and [Model Types Overview](#2.2)
- **Deployment**: See [Deployment and Inference Architecture](#5)

**Sources**: [docs/devdocs.rst:1-75](), [setup.py:1-93](), [.github/workflows/ci.yml:1-86](), [tests/test_recipes.sh:1-205]()

---

# Page: Development Setup

# Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [README.md](README.md)
- [docs/Makefile](docs/Makefile)
- [docs/conf.py](docs/conf.py)
- [docs/devdocs.rst](docs/devdocs.rst)
- [docs/installation.rst](docs/installation.rst)
- [docs/papers.rst](docs/papers.rst)
- [docs/refs.bib](docs/refs.bib)
- [setup.py](setup.py)
- [tests/test_recipes.sh](tests/test_recipes.sh)

</details>



## Purpose and Scope

This document covers how to set up NNSVS for development purposes, including installing dependencies, understanding the repository structure, and establishing a development workflow. This is intended for contributors to the NNSVS codebase itself.

For general installation instructions (inference only), see [Installation and Setup](#1.2). For information about testing infrastructure, see [Testing](#8.2). For CI/CD details, see [CI/CD Pipeline](#8.3). For code standards and contribution guidelines, see [Code Standards](#8.4).

---

## Prerequisites

### Required Software

- **Python**: 3.7 or later (tested on 3.7, 3.8, 3.9, 3.10, 3.11)
- **C/C++ Compiler**: GCC, Clang, Visual Studio, or MinGW
- **Git**: For cloning the repository

### Platform-Specific Requirements

| Platform | Required Packages |
|----------|-------------------|
| Linux (Ubuntu 20.04) | `libsamplerate0`, `libsndfile1` |
| macOS | `libsamplerate` (via Homebrew) |
| Windows | Visual Studio with C++ compiler support |

### Optional but Recommended

- NVIDIA GPU with CUDA support for training neural networks
- 16GB+ RAM for training larger models

**Sources:** [.github/workflows/ci.yml:40-50](), [docs/installation.rst:5-36]()

---

## Installation for Development

### Clone and Install in Editable Mode

```bash
git clone https://github.com/nnsvs/nnsvs.git
cd nnsvs
pip install -e ".[dev,lint,test,docs]"
```

The `-e` flag installs in editable mode, allowing local code changes to be immediately available without reinstalling the package.

**Sources:** [docs/devdocs.rst:6-15](), [docs/installation.rst:43-49]()

### Dependency Groups

NNSVS organizes dependencies into several `extras_require` groups defined in [setup.py:40-76]():

| Group | Purpose | Key Packages |
|-------|---------|--------------|
| Core (required) | Basic functionality | `numpy`, `scipy`, `torch`, `hydra-core`, `librosa`, `pyworld`, `nnmnkwii`, `pysinsy` |
| `dev` | Development and experimentation | `matplotlib`, `seaborn`, `mlflow`, `optuna`, `hydra-optuna-sweeper`, `praat-parselmouth` |
| `lint` | Code formatting and linting | `pysen`, `mypy`, `black`, `flake8`, `isort` |
| `test` | Testing infrastructure | `pytest` |
| `docs` | Documentation building | `sphinx`, `nbsphinx`, `jupyter`, `sphinxcontrib-bibtex` |

**Sources:** [setup.py:24-76]()

### Installing Neural Vocoder Dependencies

For full functionality including neural vocoder training and synthesis, install these additional packages:

```bash
# ParallelWaveGAN with NSF implementations
pip install git+https://github.com/nnsvs/ParallelWaveGAN@nnsvs --no-build-isolation

# HN-UnifiedSourceFilterGAN (hn-uSFGAN)
pip install git+https://github.com/nnsvs/HN-UnifiedSourceFilterGAN@nnsvs --no-build-isolation

# SiFi-GAN
pip install git+https://github.com/nnsvs/SiFiGAN@nnsvs --no-build-isolation
```

**Sources:** [.github/workflows/ci.yml:58-63]()

---

## Repository Structure

### Top-Level Directory Layout

The NNSVS repository is organized into distinct functional areas:

```
nnsvs/
├── nnsvs/                  # Core Python library
├── recipes/                # Kaldi/ESPnet-style training recipes
├── docs/                   # Sphinx documentation
├── notebooks/              # Jupyter notebooks for experiments
├── utils/                  # Utility scripts used by recipes
├── tests/                  # Test suite (unit and integration)
├── setup.py               # Package installation configuration
├── requirements.txt        # Core dependencies
├── pyproject.toml         # Tool configuration (pysen, etc.)
└── .github/workflows/     # CI/CD definitions
```

**Sources:** [docs/devdocs.rst:18-28]()

### Core Library Structure (`nnsvs/`)

The following diagram maps the organization of the core Python library and its relationship to CLI entry points:

```mermaid
graph TB
    subgraph "nnsvs/ Library"
        bin["bin/<br/>CLI entry point implementations"]
        base["base.py<br/>BaseModel abstract class"]
        acoustic["acoustic_models/<br/>Acoustic model architectures"]
        duration["duration_models/<br/>Duration/timelag architectures"]
        postfilters["postfilters/<br/>Post-filter architectures"]
        mdn["mdn/<br/>MDN components"]
        diff["diff/<br/>Diffusion components"]
        gen["gen.py<br/>predict_* synthesis functions"]
        train_util["train_util.py<br/>setup, train_step, eval_model"]
        data_source["data_source.py<br/>FileDataSource classes"]
        svs["svs.py<br/>SPSVS interface class"]
        neutrino["neutrino.py<br/>NEUTRINO interface class"]
    end
    
    subgraph "CLI Commands (setup.py entry_points)"
        prepare_features["nnsvs-prepare-features"]
        fit_scaler["nnsvs-fit-scaler"]
        preprocess_normalize["nnsvs-preprocess-normalize"]
        train["nnsvs-train"]
        train_acoustic["nnsvs-train-acoustic"]
        train_postfilter["nnsvs-train-postfilter"]
        generate["nnsvs-generate"]
        synthesis["nnsvs-synthesis"]
    end
    
    bin --> prepare_features
    bin --> fit_scaler
    bin --> preprocess_normalize
    bin --> train
    bin --> train_acoustic
    bin --> train_postfilter
    bin --> generate
    bin --> synthesis
    
    train --> train_util
    train_acoustic --> train_util
    train_postfilter --> train_util
    
    prepare_features --> data_source
    generate --> gen
    synthesis --> gen
    
    gen --> svs
    gen --> neutrino
    
    acoustic --> base
    duration --> base
    postfilters --> base
```

**Sources:** [setup.py:77-91](), [docs/devdocs.rst:22-24]()

### Recipe Structure

Recipes follow a Kaldi/ESPnet-style organization for reproducible experiments. Each recipe directory (e.g., `recipes/nit-song070/test-48k-melf0/`) contains:

```mermaid
graph TB
    subgraph "Recipe Directory Structure"
        run_sh["run.sh<br/>Main entrypoint script"]
        config_yaml["config.yaml<br/>Dataset configuration"]
        conf_dir["conf/<br/>Hydra configuration hierarchy"]
        local_dir["local/<br/>Dataset-specific scripts"]
        dump_dir["dump/<br/>Processed features (generated)"]
        exp_dir["exp/<br/>Trained models (generated)"]
        tb_dir["tensorboard/<br/>Training logs (generated)"]
        packed_dir["packed_models/<br/>Packaged models (generated)"]
    end
    
    subgraph "conf/ Subdirectories"
        train_conf["train/<br/>Training hyperparameters"]
        model_conf["model/<br/>Model architecture configs"]
        data_conf["data/<br/>Feature extraction configs"]
        synthesis_conf["synthesis/<br/>Synthesis pipeline configs"]
    end
    
    run_sh --> config_yaml
    run_sh --> conf_dir
    run_sh --> local_dir
    
    conf_dir --> train_conf
    conf_dir --> model_conf
    conf_dir --> data_conf
    conf_dir --> synthesis_conf
    
    run_sh --> dump_dir
    run_sh --> exp_dir
    run_sh --> tb_dir
    run_sh --> packed_dir
```

**Sources:** [tests/test_recipes.sh:16-17]()

---

## CLI Entry Points

NNSVS provides command-line tools for each stage of the SVS pipeline. These are defined as `console_scripts` in [setup.py:77-91]():

### Data Preparation Commands

| Command | Implementation | Purpose |
|---------|----------------|---------|
| `nnsvs-prepare-features` | `nnsvs.bin.prepare_features:entry` | Extract acoustic and linguistic features from audio and labels |
| `nnsvs-prepare-static-features` | `nnsvs.bin.prepare_static_features:entry` | Extract static-only features for vocoder training |
| `nnsvs-prepare-voc-features` | `nnsvs.bin.prepare_voc_features:entry` | Prepare features specifically for vocoder training |
| `nnsvs-fit-scaler` | `nnsvs.bin.fit_scaler:entry` | Fit MinMaxScaler and StandardScaler for normalization |
| `nnsvs-preprocess-normalize` | `nnsvs.bin.preprocess_normalize:entry` | Apply fitted scalers to normalize features |

### Training Commands

| Command | Implementation | Purpose |
|---------|----------------|---------|
| `nnsvs-train` | `nnsvs.bin.train:entry` | Train timelag and duration models |
| `nnsvs-train-acoustic` | `nnsvs.bin.train_acoustic:entry` | Train acoustic models with multi-stream support |
| `nnsvs-train-postfilter` | `nnsvs.bin.train_postfilter:entry` | Train GAN-based post-filters with adversarial loss |

### Synthesis Commands

| Command | Implementation | Purpose |
|---------|----------------|---------|
| `nnsvs-generate` | `nnsvs.bin.generate:entry` | Generate acoustic features from HTS labels |
| `nnsvs-gen-static-features` | `nnsvs.bin.gen_static_features:entry` | Convert predicted dynamic features to static via MLPG |
| `nnsvs-synthesis` | `nnsvs.bin.synthesis:entry` | Synthesize waveforms from acoustic features |

**Sources:** [setup.py:77-91]()

---

## Development Workflow

### Standard Development Cycle

The typical workflow for contributing to NNSVS follows this sequence:

```mermaid
graph LR
    clone["1. Clone repo<br/>git clone"]
    install["2. Install editable<br/>pip install -e .[dev,lint,test]"]
    branch["3. Create branch<br/>git checkout -b feature-name"]
    code["4. Write code<br/>Edit nnsvs/ files"]
    test_unit["5. Run unit tests<br/>pytest -v -s"]
    test_recipe["6. Run recipe tests<br/>./tests/test_recipes.sh"]
    format["7. Format code<br/>pysen run format"]
    lint["8. Check linting<br/>pysen run lint"]
    commit["9. Commit changes<br/>git commit"]
    pr["10. Create PR<br/>GitHub pull request"]
    
    clone --> install
    install --> branch
    branch --> code
    code --> test_unit
    test_unit --> test_recipe
    test_recipe --> format
    format --> lint
    lint --> commit
    commit --> pr
```

**Sources:** [docs/devdocs.rst:36-66]()

### Pre-Commit Checklist

Before creating a pull request, ensure all checks pass:

```bash
# 1. Run unit tests with coverage
pytest -v -s --cov=./ --cov-report=xml

# 2. Run recipe integration tests (Linux only)
./tests/test_recipes.sh

# 3. Format code automatically
pysen run format

# 4. Check linting (must pass without errors)
pysen run lint
```

**Sources:** [docs/devdocs.rst:55-66](), [.github/workflows/ci.yml:65-85]()

### Platform-Specific Testing

The CI pipeline tests NNSVS on multiple platforms as defined in [.github/workflows/ci.yml:15-32]():

| Platform | Python Versions | Full Recipe Tests |
|----------|-----------------|-------------------|
| Ubuntu 20.04 | 3.7, 3.8, 3.9, 3.10, 3.11 | ✓ Yes |
| macOS latest | 3.9 | ✗ Unit tests only |
| Windows latest | 3.9 | ✗ Unit tests only |

Recipe integration tests ([tests/test_recipes.sh]()) only run on Linux due to Bash script dependencies and performance considerations.

**Sources:** [.github/workflows/ci.yml:15-32](), [.github/workflows/ci.yml:78-85]()

---

## Development Environment Configuration

### Recommended IDE Setup

For Python development, the following tools are recommended:

- **IDE**: VS Code, PyCharm, or similar with Python language server
- **Linting/Formatting**: Integrated via `pysen` (wraps `flake8`, `mypy`, `black`, `isort`)
- **Git Hooks**: Consider `pre-commit` for automatic formatting on commit

### Environment Variables for Testing

The test suite uses environment variables to modify behavior during CI:

```bash
# Set in test_recipes.sh to signal test mode
export RUNNING_TEST_RECIPES=1
```

This variable tells recipe scripts to use smaller model configurations and fewer training iterations, reducing CI execution time.

**Sources:** [tests/test_recipes.sh:8-9]()

### Documentation Development

To build and preview documentation locally:

```bash
# Install documentation dependencies
pip install -e ".[docs]"

# Build with live reload (recommended for development)
sphinx-autobuild docs docs/_build/html/

# Or build once using Makefile
cd docs
make html
```

The documentation system uses:
- **Sphinx**: Documentation generator
- **sphinx_rtd_theme**: Read the Docs theme
- **nbsphinx**: Jupyter notebook integration
- **sphinxcontrib-bibtex**: Bibliography support from [docs/refs.bib]()
- **MathJax**: Mathematical notation rendering

**Sources:** [docs/devdocs.rst:67-74](), [docs/conf.py:49-65](), [docs/Makefile:1-19]()

---

## Common Development Tasks

### Adding a New Model Architecture

1. **Create model class** in the appropriate module:
   - Timelag/duration models: `nnsvs/duration_models/`
   - Acoustic models: `nnsvs/acoustic_models/`
   - Post-filters: `nnsvs/postfilters/`

2. **Inherit from `BaseModel`** and implement required methods:
   - `forward(x, lengths)`: Training forward pass
   - `inference(x, lengths)`: Generation-time inference
   - Set `prediction_type` attribute (see [BaseModel System](#2.1))

3. **Add Hydra configuration** in recipe's `conf/model/` directory

4. **Write unit tests** in `tests/` directory

### Adding a New CLI Command

1. Create a new script in `nnsvs/bin/` (e.g., `my_tool.py`)
2. Define an `entry()` function as the entry point
3. Add a new `console_scripts` entry in [setup.py:77-91]():
   ```python
   "nnsvs-my-tool = nnsvs.bin.my_tool:entry",
   ```
4. Reinstall package: `pip install -e .`

### Running Specific Recipe Stages

Recipe scripts support stage-based execution:

```bash
cd recipes/nit-song070/test-48k-melf0

# Run specific stage range (e.g., training stages only)
./run.sh --stage 2 --stop-stage 4

# Run with custom model configuration
./run.sh --stage 4 --stop-stage 4 \
    --acoustic_model my_custom_model

# Package models for deployment
./run.sh --stage 99 --stop-stage 99 \
    --timelag-model timelag_model \
    --duration-model duration_model \
    --acoustic_model acoustic_model
```

Each stage represents a specific pipeline step (data preparation, model training, synthesis, packaging). See [Stage-by-Stage Workflow](#6.2) for detailed stage descriptions.

**Sources:** [tests/test_recipes.sh:20-26](), [tests/test_recipes.sh:74-78]()

---

## CI/CD Integration

The GitHub Actions workflow [.github/workflows/ci.yml]() automatically runs on every push and pull request to the `master` branch:

### CI Pipeline Stages

```mermaid
graph TB
    trigger["Push/PR to master branch"]
    matrix["Matrix: 7 platform/Python combinations"]
    setup["Setup Python environment<br/>Install platform dependencies"]
    install_deps["Install NNSVS dependencies<br/>pip install -e .[dev,lint,test]"]
    install_voc["Install neural vocoder packages<br/>PWG, uSFGAN, SiFiGAN"]
    lint["Run linting<br/>pysen run lint"]
    unittest["Run unit tests<br/>pytest --cov"]
    codecov["Upload coverage<br/>codecov/codecov-action"]
    recipe_test["Run recipe tests<br/>./tests/test_recipes.sh<br/>(Linux only)"]
    
    trigger --> matrix
    matrix --> setup
    setup --> install_deps
    install_deps --> install_voc
    install_voc --> lint
    install_voc --> unittest
    unittest --> codecov
    install_voc --> recipe_test
```

### Multi-Platform Testing Matrix

The CI tests across different environments defined in [.github/workflows/ci.yml:15-32]():

| OS | Python Versions | Test Scope |
|----|----------------|------------|
| Ubuntu 20.04 | 3.7, 3.8, 3.9, 3.10, 3.11 | Unit + recipe tests |
| macOS latest | 3.9 | Unit tests only |
| Windows latest | 3.9 | Unit tests only |

### Key CI Steps

1. **Platform-specific dependency installation** ([.github/workflows/ci.yml:40-56]()):
   - Ubuntu: `libsamplerate0`, `libsndfile1`
   - macOS: `libsamplerate` via Homebrew

2. **Neural vocoder installation** ([.github/workflows/ci.yml:58-63]()):
   - ParallelWaveGAN (nnsvs branch)
   - HN-UnifiedSourceFilterGAN (nnsvs branch)
   - SiFi-GAN (nnsvs branch)

3. **Linting** ([.github/workflows/ci.yml:65-67]()):
   - `pysen run lint`

4. **Unit tests with coverage** ([.github/workflows/ci.yml:69-76]()):
   - `pytest --cov=./ --cov-report=xml`
   - Upload to Codecov

5. **Recipe integration tests** ([.github/workflows/ci.yml:78-85]()):
   - Linux only
   - Tests both WORLD and mel-spectrogram pipelines

**Sources:** [.github/workflows/ci.yml:1-86]()

---

## Key Configuration Files

### Package Configuration

| File | Purpose | Key Contents |
|------|---------|--------------|
| `setup.py` | Package installation configuration | Dependencies, entry points, package metadata |
| `requirements.txt` | Core dependencies list | Auto-generated from `setup.py` install_requires |
| `pyproject.toml` | Python tool configuration | Settings for pysen, black, isort, mypy |

### CI/CD Configuration

| File | Purpose |
|------|---------|
| `.github/workflows/ci.yml` | GitHub Actions CI pipeline definition |

### Documentation Configuration

| File | Purpose |
|------|---------|
| `docs/conf.py` | Sphinx configuration (theme, extensions, paths) |
| `docs/Makefile` | Build commands for documentation |
| `docs/refs.bib` | BibTeX bibliography for citations |

**Sources:** [docs/devdocs.rst:18-28](), [setup.py:1-93]()

---

## Troubleshooting Development Setup

### Common Issues and Solutions

**Import errors after making code changes:**
- **Cause**: Package not installed in editable mode
- **Solution**: Ensure you installed with `-e` flag: `pip install -e .`
- **Also try**: Restart Python interpreter or Jupyter kernel

**C/C++ compilation failures during installation:**
- **Cause**: Missing C/C++ compiler
- **Solution**: Install platform-specific compiler:
  - Linux: `sudo apt-get install build-essential`
  - macOS: `xcode-select --install`
  - Windows: Install Visual Studio with C++ build tools

**CUDA version mismatches:**
- **Cause**: PyTorch CUDA version doesn't match system CUDA
- **Solution**: Install PyTorch version matching your CUDA version
- **Check**: `python -c "import torch; print(torch.cuda.is_available())"`

**Recipe test failures:**
- **Cause**: Recipe tests require Linux/Bash environment
- **Solution**: Run on Linux, or skip recipe tests on other platforms
- **Also**: Ensure `RUNNING_TEST_RECIPES=1` environment variable is set
- **Check**: Sufficient disk space for `dump/` and `exp/` directories

**pysen/linting errors:**
- **Cause**: Version incompatibilities in linting tools
- **Solution**: Note pinned versions in [setup.py:64-74]():
  - `matplotlib<3.6.0` (workaround for issue #191)
  - `protobuf <= 3.20.1`
  - `mypy<=0.910`
  - `black>=19.19b0,<=20.8`
- **Update**: `pip install -U pysen` if using latest NNSVS

**Dependency installation failures:**
- **Cause**: Missing system libraries
- **Solution**: Install platform dependencies from [.github/workflows/ci.yml:40-50]()
- **Check**: Network connection for downloading neural vocoder packages

**Sources:** [setup.py:40-76](), [.github/workflows/ci.yml:40-56](), [tests/test_recipes.sh:8-9]()

---

## Next Steps

After completing the development setup:

1. **Review code standards**: See [Code Standards](#8.4) for formatting rules, docstring style, and contribution guidelines
2. **Understand testing**: See [Testing](#8.2) for pytest usage, test organization, and coverage requirements
3. **Explore CI/CD**: See [CI/CD Pipeline](#8.3) for automated checks, deployment, and continuous integration
4. **Try a recipe**: Run `recipes/nit-song070/test-48k-melf0/run.sh` to understand the end-to-end workflow
5. **Study architecture**: See [Core Architecture](#2) and [BaseModel System](#2.1) to understand the model hierarchy

For academic context and research background, see [Academic Context](#1.1). For general usage and installation, see [Overview](#1).

**Sources:** [docs/devdocs.rst:1-75]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [setup.py](setup.py)
- [tests/test_recipes.sh](tests/test_recipes.sh)

</details>



This document explains the test infrastructure in NNSVS, including unit tests, integration tests, and recipe testing. It covers how to run tests locally, how tests are organized, and how they integrate with the CI/CD pipeline.

For information about the CI/CD pipeline itself and GitHub Actions configuration, see [8.3](#8.3). For development setup and installation, see [8.1](#8.1).

---

## Overview

NNSVS uses a multi-layered testing approach:

| Test Type | Purpose | Framework | Location |
|-----------|---------|-----------|----------|
| Unit Tests | Test individual components and functions | pytest | `tests/` directory |
| Integration Tests | Test component interactions | pytest | `tests/` directory |
| Recipe Tests | Test end-to-end training workflows | Bash scripts | `tests/test_recipes.sh` |
| Coverage Analysis | Measure test coverage | pytest-cov | CI/CD pipeline |

---

## Test Infrastructure

### pytest Framework

NNSVS uses pytest as its primary testing framework. The test dependencies are specified in [setup.py:75]():

```python
"test": ["pytest"]
```

Additional testing tools include `pytest-cov` for coverage reporting, which is installed during CI runs as shown in [.github/workflows/ci.yml:71]().

### Test Organization

Tests are organized in the `tests/` directory. The repository includes:

- **Unit tests**: Test individual classes, functions, and modules
- **Integration tests**: Test interactions between components
- **Recipe tests**: End-to-end workflow validation via `test_recipes.sh`

### Test Execution Flow

```mermaid
graph TB
    Developer["Developer"]
    LocalTest["Local Test Execution<br/>pytest command"]
    CI["GitHub Actions CI"]
    
    subgraph "Test Types"
        UnitTests["Unit Tests<br/>tests/*.py"]
        IntegTests["Integration Tests<br/>tests/*.py"]
        RecipeTests["Recipe Tests<br/>tests/test_recipes.sh"]
    end
    
    subgraph "Test Execution"
        PytestRunner["pytest<br/>Test Discovery"]
        Coverage["pytest-cov<br/>Coverage Analysis"]
        RecipeRunner["Bash Executor<br/>run.sh workflows"]
    end
    
    subgraph "Reporting"
        CoverageXML["coverage.xml"]
        Codecov["Codecov Upload"]
        ConsoleOutput["Console Output"]
    end
    
    Developer --> LocalTest
    CI --> PytestRunner
    LocalTest --> PytestRunner
    
    PytestRunner --> UnitTests
    PytestRunner --> IntegTests
    UnitTests --> Coverage
    IntegTests --> Coverage
    
    CI --> RecipeRunner
    RecipeRunner --> RecipeTests
    
    Coverage --> CoverageXML
    CoverageXML --> Codecov
    PytestRunner --> ConsoleOutput
    RecipeRunner --> ConsoleOutput
```

**Sources:** [.github/workflows/ci.yml:69-85](), [setup.py:75]()

---

## Running Tests Locally

### Unit and Integration Tests

To run all pytest-based tests locally:

```bash
# Install test dependencies
pip install -e ".[test]"

# Run all tests
pytest

# Run with verbose output
pytest -v

# Run specific test file
pytest tests/test_specific.py

# Run specific test function
pytest tests/test_specific.py::test_function_name
```

To run tests with coverage analysis:

```bash
# Install coverage tools
pip install pytest pytest-cov

# Run with coverage
pytest --cov=./ --cov-report=html

# View coverage report
open htmlcov/index.html
```

### Recipe Tests

Recipe tests validate end-to-end training workflows using actual recipes. To run recipe tests:

```bash
# Run all recipe tests
./tests/test_recipes.sh

# Set environment variable (automatically set by script)
export RUNNING_TEST_RECIPES=1
```

The `RUNNING_TEST_RECIPES` environment variable is used to enable test-specific behavior in recipes, as shown in [tests/test_recipes.sh:9]().

**Sources:** [.github/workflows/ci.yml:69-72](), [tests/test_recipes.sh:1-10]()

---

## Recipe Testing System

### Overview

The recipe testing system validates complete SVS pipelines by running abbreviated training workflows. This ensures that all stages of the recipe system work correctly together.

### Test Recipe Structure

```mermaid
graph TB
    TestScript["tests/test_recipes.sh"]
    
    subgraph "Test Recipe: nit-song070/test-48k-melf0"
        Setup1["Stage -1 to 4<br/>Feature prep + Base models"]
        Multi["Stage 4<br/>Multi-stream model"]
        PostFilter["Stage 7-8<br/>Post-filter training"]
        NeuralVoc["Stage 9-10<br/>Neural vocoder (PWG)"]
        USFGAN["Stage 11<br/>hn-uSFGAN training"]
        SiFiGAN["Stage 13<br/>SiFi-GAN training"]
        Synthesis["Stage 6<br/>Synthesis"]
        Package["Stage 99<br/>Model packaging"]
    end
    
    subgraph "Test Recipe: nit-song070/test-48k-world"
        Setup2["Stage -1 to 6<br/>Full pipeline"]
        Sinsy["Stage 4<br/>Sinsy baseline"]
        Multi2["Stage 4<br/>Multi-stream"]
        PostMerge["Stage 7-8<br/>Separate mgc/bap filters<br/>+ merge"]
        AbyS["Stage 12<br/>Analysis-by-synthesis"]
    end
    
    subgraph "Test Configurations"
        TimelagTest["timelag_test"]
        DurationTest["duration_test"]
        AcousticTest["acoustic_*_test"]
        PostfilterTest["postfilter_*_test"]
        VocoderTest["vocoder_*_test"]
    end
    
    TestScript --> Setup1
    Setup1 --> Multi
    Setup1 --> PostFilter
    Setup1 --> NeuralVoc
    NeuralVoc --> USFGAN
    NeuralVoc --> SiFiGAN
    Setup1 --> Synthesis
    Setup1 --> Package
    
    TestScript --> Setup2
    Setup2 --> Sinsy
    Setup2 --> Multi2
    Setup2 --> PostMerge
    Setup2 --> AbyS
    
    Setup1 --> TimelagTest
    Setup1 --> DurationTest
    Setup1 --> AcousticTest
    Setup1 --> PostfilterTest
    Setup1 --> VocoderTest
```

**Sources:** [tests/test_recipes.sh:11-205]()

### Test Recipe Configurations

Recipe tests use specialized test configurations with reduced model sizes and training steps for faster execution. The test workflow validates:

| Stage | Models Tested | Configuration Pattern |
|-------|---------------|----------------------|
| -1 to 4 | Timelag, Duration, Acoustic | `*_test` configs |
| 4 | Multi-stream acoustic | `acoustic_*_multi_test` |
| 7-8 | Post-filters | `postfilter_*_test` |
| 9-10 | PWG neural vocoder | `hn-sinc-nsf_*_test` |
| 11 | hn-uSFGAN | `nnsvs_*_parallel_hn_usfgan_*` |
| 13 | SiFi-GAN | `nnsvs_*_sifigan_*` |
| 99 | Model packaging | All configurations |

### Mel-spectrogram Recipe Tests

The mel-spectrogram test recipe [tests/test_recipes.sh:16-93]() validates:

```bash
# Base models (timelag, duration, acoustic)
./run.sh --stage -1 --stop-stage 4 \
    --timelag-model timelag_test \
    --duration-model duration_test \
    --acoustic_model acoustic_nnsvs_melf0_test

# Multi-stream variant
./run.sh --stage 4 --stop-stage 4 \
    --acoustic_model acoustic_nnsvs_melf0_multi_test

# Post-filter training
./run.sh --stage 7 --stop-stage 8 \
    --postfilter_model postfilter_mel_test \
    --postfilter_train mel_test

# Neural vocoder training (PWG, uSFGAN, SiFi-GAN)
./run.sh --stage 9 --stop-stage 10 \
    --vocoder_model hn-sinc-nsf_sr48k_melf0_pwgD_test

# Model packaging
./run.sh --stage 99 --stop-stage 99
```

**Sources:** [tests/test_recipes.sh:16-93]()

### WORLD Feature Recipe Tests

The WORLD feature test recipe [tests/test_recipes.sh:99-204]() additionally validates:

```bash
# Sinsy baseline acoustic model
./run.sh --stage 4 --stop-stage 4 \
    --acoustic_model acoustic_sinsy_world_resf0convlstm

# Separate post-filters for mgc/bap
for typ in sp_test bap_test; do
    ./run.sh --stage 8 --stop-stage 8 \
        --postfilter_model postfilter_${typ} \
        --postfilter_train ${typ}
done

# Merge post-filters
python utils/merge_postfilters.py \
    exp/yoko/postfilter_sp_test/latest.pth \
    exp/yoko/postfilter_bap_test/latest.pth \
    exp/yoko/postfilter_merged

# Analysis-by-synthesis
./run.sh --stage 12 --stop-stage 12
```

**Sources:** [tests/test_recipes.sh:99-204]()

### Test Recipe Cleanup

Before each test run, the script cleans up previous test artifacts:

```bash
rm -rf dump exp outputs tensorboard packed_models
```

This ensures tests start from a clean state and don't use cached data from previous runs, as shown in [tests/test_recipes.sh:17]() and [tests/test_recipes.sh:100]().

**Sources:** [tests/test_recipes.sh:17](), [tests/test_recipes.sh:100]()

---

## CI/CD Integration

### GitHub Actions Workflow

Tests are automatically run on every push to `master` and pull request via GitHub Actions. The workflow is defined in [.github/workflows/ci.yml:1-86]().

### Test Matrix

The CI runs tests across multiple configurations:

| OS | Python Versions |
|-----|----------------|
| Ubuntu 20.04 | 3.7, 3.8, 3.9, 3.10, 3.11 |
| macOS (latest) | 3.9 |
| Windows (latest) | 3.9 |

**Sources:** [.github/workflows/ci.yml:18-32]()

### CI Test Execution Flow

```mermaid
graph TB
    Trigger["Git Push / Pull Request"]
    
    subgraph "Matrix Execution"
        Ubuntu37["Ubuntu + Python 3.7"]
        Ubuntu38["Ubuntu + Python 3.8"]
        Ubuntu39["Ubuntu + Python 3.9"]
        Ubuntu310["Ubuntu + Python 3.10"]
        Ubuntu311["Ubuntu + Python 3.11"]
        MacOS["macOS + Python 3.9"]
        Windows["Windows + Python 3.9"]
    end
    
    subgraph "Build Steps"
        Checkout["actions/checkout@v3"]
        SetupPython["actions/setup-python@v4"]
        InstallOS["Install OS Dependencies<br/>libsamplerate, libsndfile"]
        InstallPython["Install Python Dependencies<br/>pip install requirements"]
        InstallExtras["Install extras<br/>dev, lint, test"]
        InstallVocoders["Install Neural Vocoders<br/>PWG, uSFGAN, SiFiGAN"]
    end
    
    subgraph "Test Execution"
        Lint["pysen run lint"]
        Pytest["pytest --cov=./ --cov-report=xml"]
        RecipeTest["./tests/test_recipes.sh<br/>(Linux only)"]
    end
    
    subgraph "Reporting"
        Codecov["codecov/codecov-action@v3<br/>Upload coverage"]
    end
    
    Trigger --> Ubuntu37
    Trigger --> Ubuntu38
    Trigger --> Ubuntu39
    Trigger --> Ubuntu310
    Trigger --> Ubuntu311
    Trigger --> MacOS
    Trigger --> Windows
    
    Ubuntu37 --> Checkout
    Checkout --> SetupPython
    SetupPython --> InstallOS
    InstallOS --> InstallPython
    InstallPython --> InstallExtras
    InstallExtras --> InstallVocoders
    
    InstallVocoders --> Lint
    Lint --> Pytest
    Pytest --> RecipeTest
    
    Pytest --> Codecov
```

**Sources:** [.github/workflows/ci.yml:1-86]()

### OS-Specific Dependencies

The CI installs platform-specific dependencies before running tests:

- **Linux**: `libsamplerate0`, `libsndfile1` via apt-get
- **macOS**: `libsamplerate` via brew
- **Windows**: No additional OS dependencies

**Sources:** [.github/workflows/ci.yml:40-50]()

### Vocoder Installation

Neural vocoder implementations are installed from nnsvs-specific forks:

```bash
pip install git+https://github.com/nnsvs/ParallelWaveGAN@nnsvs --no-build-isolation
pip install git+https://github.com/nnsvs/HN-UnifiedSourceFilterGAN@nnsvs --no-build-isolation
pip install git+https://github.com/nnsvs/SiFiGAN@nnsvs --no-build-isolation
```

**Sources:** [.github/workflows/ci.yml:58-63]()

### Recipe Testing on CI

Recipe tests are only run on Linux due to their computational requirements:

```bash
case "${{ runner.os }}" in
Linux)
  ./tests/test_recipes.sh
  ;;
esac
```

**Sources:** [.github/workflows/ci.yml:78-85]()

---

## Coverage Reporting

### Coverage Generation

Test coverage is measured using `pytest-cov` and reported in XML format:

```bash
pytest --cov=./ --cov-report=xml
```

**Sources:** [.github/workflows/ci.yml:72]()

### Coverage Upload

Coverage reports are automatically uploaded to Codecov:

```yaml
- name: Upload coverage to Codecov
  uses: codecov/codecov-action@v3
  with:
    fail_ci_if_error: false
    verbose: true
```

The `fail_ci_if_error: false` setting ensures that Codecov upload failures don't fail the entire CI run.

**Sources:** [.github/workflows/ci.yml:73-77]()

---

## Adding New Tests

### Adding Unit Tests

To add new unit tests:

1. Create a test file in the `tests/` directory with prefix `test_`
2. Define test functions with prefix `test_`
3. Use pytest fixtures for setup/teardown
4. Run locally with `pytest tests/test_yourfile.py`

Example test structure:

```python
import pytest
from nnsvs.some_module import SomeClass

def test_some_functionality():
    obj = SomeClass()
    result = obj.some_method()
    assert result == expected_value
```

### Adding Recipe Tests

To add new recipe test scenarios to `tests/test_recipes.sh`:

1. Navigate to the appropriate recipe directory
2. Clean up previous artifacts: `rm -rf dump exp outputs tensorboard packed_models`
3. Run `./run.sh` with `--stage` and `--stop-stage` flags
4. Specify test model configurations with `*_test` suffix
5. Ensure the test completes within a reasonable time (use small model configs)

### Test Configuration Guidelines

Test configurations should:
- Use small model sizes (reduced hidden dimensions, layers)
- Use minimal training steps (1-2 epochs)
- Use small batch sizes
- Focus on validating correctness, not performance
- Complete within minutes, not hours

**Sources:** [tests/test_recipes.sh:20-28]()

---

## Test Execution Reference

### Common pytest Options

| Option | Description |
|--------|-------------|
| `pytest` | Run all tests |
| `pytest -v` | Verbose output |
| `pytest -s` | Show print statements |
| `pytest -k "pattern"` | Run tests matching pattern |
| `pytest tests/test_file.py::test_func` | Run specific test |
| `pytest --cov=./` | Generate coverage report |
| `pytest --cov-report=html` | HTML coverage report |
| `pytest -x` | Stop on first failure |
| `pytest --maxfail=2` | Stop after N failures |

### Recipe Test Stages

The following stages are validated in recipe tests:

| Stage | Description | Test Coverage |
|-------|-------------|---------------|
| -1 | Data download | Yes |
| 0 | Data preparation | Yes |
| 1 | Feature extraction | Yes |
| 2 | Timelag training | Yes |
| 3 | Duration training | Yes |
| 4 | Acoustic training | Yes (multiple variants) |
| 6 | Synthesis | Yes |
| 7-8 | Post-filter training | Yes |
| 9-10 | PWG vocoder training | Yes |
| 11 | hn-uSFGAN training | Yes |
| 12 | Analysis-by-synthesis | Yes (WORLD only) |
| 13 | SiFi-GAN training | Yes |
| 99 | Model packaging | Yes (multiple configs) |

**Sources:** [tests/test_recipes.sh:20-204]()

---

## Environment Variables

The following environment variable is used during testing:

| Variable | Purpose | Set By |
|----------|---------|--------|
| `RUNNING_TEST_RECIPES` | Indicates recipe tests are running | `tests/test_recipes.sh` |

This variable can be checked in recipe scripts to enable test-specific behavior, such as reduced dataset sizes or simplified configurations.

**Sources:** [tests/test_recipes.sh:9]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [setup.py](setup.py)
- [tests/test_recipes.sh](tests/test_recipes.sh)

</details>



This page documents the continuous integration and continuous deployment (CI/CD) infrastructure for NNSVS, including the GitHub Actions workflow, automated testing, linting, and code coverage reporting. For information about the development environment setup, see [Development Setup](#8.1). For details on the testing infrastructure and how to run tests locally, see [Testing](#8.2).

## Overview

NNSVS uses GitHub Actions for automated testing and quality assurance. The CI pipeline runs on every push to the `master` branch and on all pull requests, executing a comprehensive test suite across multiple Python versions and operating systems. The pipeline includes dependency installation, code linting, unit tests with coverage reporting, and end-to-end recipe testing.

**Sources:** [.github/workflows/ci.yml:1-11]()

## Workflow Structure

The CI/CD pipeline is defined in a single GitHub Actions workflow file named "Python CI". The workflow is triggered on push events to the `master` branch and on pull requests targeting `master`.

```mermaid
graph TB
    subgraph "Trigger Events"
        PushMaster["push to master"]
        PullRequest["pull_request to master"]
    end
    
    subgraph "Build Job"
        MatrixSetup["Matrix Strategy Setup<br/>OS x Python combinations"]
        Checkout["actions/checkout@v3<br/>Clone repository"]
        SetupPython["actions/setup-python@v4<br/>Install Python"]
        OSDepends["Install OS Dependencies<br/>libsamplerate, libsndfile"]
        PyDepends["Install Python Dependencies<br/>requirements.txt + extras"]
        VocoderDepends["Install Vocoder Dependencies<br/>PWG, uSFGAN, SiFiGAN"]
    end
    
    subgraph "Automated Checks"
        Lint["pysen run lint<br/>Code quality checks"]
        UnitTest["pytest --cov<br/>Unit tests + coverage"]
        Coverage["codecov/codecov-action@v3<br/>Upload coverage report"]
        RecipeTest["test_recipes.sh<br/>End-to-end recipe tests"]
    end
    
    PushMaster --> MatrixSetup
    PullRequest --> MatrixSetup
    MatrixSetup --> Checkout
    Checkout --> SetupPython
    SetupPython --> OSDepends
    OSDepends --> PyDepends
    PyDepends --> VocoderDepends
    VocoderDepends --> Lint
    Lint --> UnitTest
    UnitTest --> Coverage
    Coverage --> RecipeTest
```

**Sources:** [.github/workflows/ci.yml:4-11](), [.github/workflows/ci.yml:34-86]()

## Build Matrix and Platform Support

The CI pipeline tests NNSVS across multiple Python versions and operating systems using a matrix strategy. This ensures compatibility and helps catch platform-specific issues early.

### Supported Configurations

| Operating System | Python Versions | Notes |
|-----------------|-----------------|-------|
| Ubuntu 20.04 | 3.7, 3.8, 3.9, 3.10, 3.11 | Full test suite including recipes |
| macOS (latest) | 3.9 | Dependency and unit tests only |
| Windows (latest) | 3.9 | Dependency and unit tests only |

The matrix is defined using the `strategy.matrix.include` syntax, allowing different combinations of OS and Python versions to be tested in parallel.

**Sources:** [.github/workflows/ci.yml:15-32]()

## Dependency Installation

The CI pipeline installs dependencies in three phases: operating system dependencies, Python core dependencies, and optional vocoder dependencies.

```mermaid
graph TB
    subgraph "OS Dependencies by Platform"
        LinuxCheck{"OS = Linux?"}
        MacCheck{"OS = macOS?"}
        LinuxDeps["sudo apt-get install<br/>libsamplerate0<br/>libsndfile1"]
        MacDeps["brew install<br/>libsamplerate"]
        WindowsSkip["No OS dependencies"]
    end
    
    subgraph "Python Dependencies"
        UpgradePip["pip install --upgrade pip"]
        CoreDeps["pip install -U numpy wheel"]
        Requirements["pip install -r requirements.txt"]
        ExtrasDev["pip install -e .[dev,lint,test]"]
    end
    
    subgraph "Neural Vocoder Dependencies"
        PWG["ParallelWaveGAN@nnsvs<br/>NSF implementations"]
        uSFGAN["HN-UnifiedSourceFilterGAN@nnsvs<br/>hn-uSFGAN vocoder"]
        SiFiGAN["SiFiGAN@nnsvs<br/>SiFi-GAN vocoder"]
    end
    
    LinuxCheck -->|Yes| LinuxDeps
    LinuxCheck -->|No| MacCheck
    MacCheck -->|Yes| MacDeps
    MacCheck -->|No| WindowsSkip
    
    LinuxDeps --> UpgradePip
    MacDeps --> UpgradePip
    WindowsSkip --> UpgradePip
    
    UpgradePip --> CoreDeps
    CoreDeps --> Requirements
    Requirements --> ExtrasDev
    
    ExtrasDev --> PWG
    PWG --> uSFGAN
    uSFGAN --> SiFiGAN
```

### Operating System Dependencies

Platform-specific audio libraries are installed using conditional shell scripting:

- **Linux (Ubuntu):** `libsamplerate0` and `libsndfile1` via `apt-get`
- **macOS:** `libsamplerate` via Homebrew
- **Windows:** No additional OS dependencies required

**Sources:** [.github/workflows/ci.yml:40-50]()

### Python Dependencies

The Python dependency installation follows a specific order to ensure proper builds:

1. **Base tools:** `pip`, `numpy`, `wheel` are upgraded first
2. **Core requirements:** Dependencies from `requirements.txt`
3. **Development extras:** Install NNSVS in editable mode with `dev`, `lint`, and `test` extras
4. **Vocoder packages:** Neural vocoder implementations from forked repositories

The development extras are defined in `setup.py` and include:

| Extra Category | Key Packages |
|---------------|--------------|
| `dev` | matplotlib, seaborn, mlflow, optuna, hydra-optuna-sweeper, praat-parselmouth |
| `lint` | pysen, mypy, black, flake8, isort |
| `test` | pytest |

**Sources:** [.github/workflows/ci.yml:51-64](), [setup.py:40-76]()

### Neural Vocoder Dependencies

Three neural vocoder implementations are installed from NNSVS-specific forks:

- **ParallelWaveGAN:** Includes NSF (Neural Source Filter) implementations
- **HN-UnifiedSourceFilterGAN:** hn-uSFGAN vocoder implementation
- **SiFiGAN:** SiFi-GAN vocoder implementation

All vocoder packages are installed with `--no-build-isolation` flag to ensure compatibility with the already-installed dependencies.

**Sources:** [.github/workflows/ci.yml:58-63]()

## Automated Checks

The CI pipeline runs three types of automated checks: code linting, unit testing with coverage, and end-to-end recipe testing.

### Linting with pysen

Code quality is enforced using `pysen`, which orchestrates multiple linting tools:

```bash
pysen run lint
```

The `pysen` configuration runs:
- **black:** Code formatting checks
- **flake8:** Style guide enforcement with bugbear plugin
- **isort:** Import statement ordering
- **mypy:** Static type checking

The exact versions and configurations are specified in the `lint` extras group.

**Sources:** [.github/workflows/ci.yml:65-67](), [setup.py:64-74]()

### Unit Tests and Coverage

Unit tests are executed using `pytest` with code coverage tracking:

```bash
pip install pytest pytest-cov
pytest --cov=./ --cov-report=xml
```

The coverage report is generated in XML format and uploaded to Codecov using the `codecov/codecov-action@v3` action. The upload is configured with `fail_ci_if_error: false` to prevent CI failures due to Codecov service issues.

**Sources:** [.github/workflows/ci.yml:69-77]()

### Recipe Testing

End-to-end recipe testing is performed only on Linux platforms by executing the `test_recipes.sh` script. This comprehensive test runs actual training and synthesis workflows to validate the entire pipeline.

**Sources:** [.github/workflows/ci.yml:78-86]()

## Recipe Test Details

The recipe test script provides comprehensive end-to-end validation of the NNSVS training and synthesis pipeline using the `nit-song070` public dataset. Tests are executed for two feature configurations: mel-spectrogram (melf0) and WORLD parametric features.

```mermaid
graph TB
    subgraph "Test Environment Setup"
        EnvVar["export RUNNING_TEST_RECIPES=1<br/>Testing mode flag"]
        RecipeDir["cd recipes/nit-song070/test-48k-*"]
        CleanDirs["rm -rf dump exp outputs<br/>tensorboard packed_models"]
    end
    
    subgraph "Melf0 Feature Tests"
        Melf0Base["Stage -1 to 4<br/>Data prep + basic models"]
        Melf0Multi["Stage 4<br/>Multi-stream acoustic model"]
        Melf0PF["Stage 7-8<br/>Post-filter training"]
        Melf0PWG["Stage 9-10<br/>PWG vocoder training"]
        Melf0USFGAN["Stage 11<br/>hn-uSFGAN training"]
        Melf0SiFi["Stage 13<br/>SiFi-GAN training"]
        Melf0Synth["Stage 6<br/>Synthesis with SiFi-GAN"]
        Melf0Pack["Stage 99<br/>Package models (3 variants)"]
    end
    
    subgraph "WORLD Feature Tests"
        WorldBase["Stage -1 to 6<br/>Full pipeline + synthesis"]
        WorldSinsy["Stage 4<br/>Sinsy baseline model"]
        WorldMulti["Stage 4<br/>Multi-stream model"]
        WorldPFGen["Stage 7<br/>Generate PF training data"]
        WorldPFTrain["Stage 8<br/>Train mgc/bap post-filters"]
        WorldMerge["merge_postfilters.py<br/>Combine mgc + bap filters"]
        WorldPWG["Stage 9-10<br/>PWG vocoder"]
        WorldUSFGAN["Stage 11<br/>hn-uSFGAN"]
        WorldSiFi["Stage 13<br/>SiFi-GAN + synthesis"]
        WorldABS["Stage 12<br/>Analysis-by-synthesis"]
        WorldPack["Stage 99<br/>Package models (3 variants)"]
    end
    
    EnvVar --> RecipeDir
    RecipeDir --> CleanDirs
    
    CleanDirs --> Melf0Base
    Melf0Base --> Melf0Multi
    Melf0Multi --> Melf0PF
    Melf0PF --> Melf0PWG
    Melf0PWG --> Melf0USFGAN
    Melf0USFGAN --> Melf0SiFi
    Melf0SiFi --> Melf0Synth
    Melf0Synth --> Melf0Pack
    
    Melf0Pack --> WorldBase
    WorldBase --> WorldSinsy
    WorldSinsy --> WorldMulti
    WorldMulti --> WorldPFGen
    WorldPFGen --> WorldPFTrain
    WorldPFTrain --> WorldMerge
    WorldMerge --> WorldPWG
    WorldPWG --> WorldUSFGAN
    WorldUSFGAN --> WorldSiFi
    WorldSiFi --> WorldABS
    WorldABS --> WorldPack
```

### Test Configuration Models

The recipe tests use lightweight test configurations to ensure fast execution while validating the full functionality. The following model configurations are tested:

| Model Type | Test Configuration Names |
|-----------|-------------------------|
| Timelag | `timelag_test` |
| Duration | `duration_test` |
| Acoustic (melf0) | `acoustic_nnsvs_melf0_test`, `acoustic_nnsvs_melf0_multi_test` |
| Acoustic (WORLD) | `acoustic_nnsvs_world_test`, `acoustic_nnsvs_world_multi_test`, `acoustic_sinsy_world_resf0convlstm` |
| Post-filter (melf0) | `postfilter_mel_test` |
| Post-filter (WORLD) | `postfilter_sp_test`, `postfilter_bap_test`, `postfilter_merged` |
| Vocoder (PWG) | `hn-sinc-nsf_sr48k_melf0_pwgD_test`, `hn-sinc-nsf_sr48k_pwgD_test` |
| Vocoder (uSFGAN) | `nnsvs_melf0_parallel_hn_usfgan_sr48k`, `nnsvs_world_parallel_hn_usfgan_sr48k` |
| Vocoder (SiFi-GAN) | `nnsvs_melf0_sifigan_sr48k`, `nnsvs_world_sifigan_sr48k` |

**Sources:** [tests/test_recipes.sh:16-93](), [tests/test_recipes.sh:99-204]()

### Mel-spectrogram Feature Test Workflow

The melf0 test workflow validates:

1. **Basic pipeline** (stages -1 to 4): Data preparation, timelag, duration, and acoustic model training
2. **Multi-stream acoustic model** (stage 4): Separate stream modeling
3. **Post-filter training** (stages 7-8): GAN-based post-filtering
4. **PWG vocoder training** (stages 9-10): Neural vocoder with NSF
5. **hn-uSFGAN training** (stage 11): Alternative neural vocoder
6. **SiFi-GAN training and synthesis** (stages 13, 6): Latest vocoder architecture
7. **Model packaging** (stage 99): Three packaging variants for different vocoder types

**Sources:** [tests/test_recipes.sh:11-93]()

### WORLD Feature Test Workflow

The WORLD feature test workflow is more comprehensive and validates:

1. **Full pipeline** (stages -1 to 6): Complete training and synthesis workflow
2. **Sinsy baseline model** (stage 4): Traditional parametric approach
3. **Multi-stream model** (stage 4): Advanced multi-stream architecture
4. **Post-filter training** (stages 7-8): Separate training for spectral (mgc) and aperiodic (bap) components
5. **Post-filter merging**: Combining separate post-filters using `merge_postfilters.py`
6. **Neural vocoders** (stages 9-13): Training PWG, hn-uSFGAN, and SiFi-GAN variants
7. **Analysis-by-synthesis** (stage 12): Feature extraction validation
8. **Model packaging** (stage 99): Three packaging variants with merged post-filter

The WORLD tests include a post-filter merging step that combines separately trained spectral and aperiodic post-filters:

```bash
python utils/merge_postfilters.py \
    exp/yoko/postfilter_sp_test/latest.pth \
    exp/yoko/postfilter_bap_test/latest.pth \
    exp/yoko/postfilter_merged
```

**Sources:** [tests/test_recipes.sh:95-204](), [tests/test_recipes.sh:130-133]()

### Test Environment Variable

The recipe test script sets a special environment variable to enable testing mode:

```bash
export RUNNING_TEST_RECIPES=1
```

This variable can be used by recipe scripts to enable test-specific behavior such as reduced training iterations or smaller model sizes.

**Sources:** [tests/test_recipes.sh:8-9]()

### Test Output Cleanup

Before each recipe test run, all output directories are cleaned to ensure a fresh state:

- `dump/`: Feature extraction outputs
- `exp/`: Trained model checkpoints
- `outputs/`: Hydra outputs
- `tensorboard/`: TensorBoard logs
- `packed_models/`: Packaged model directories

This cleanup ensures that tests are reproducible and not affected by previous runs.

**Sources:** [tests/test_recipes.sh:17](), [tests/test_recipes.sh:100]()

## Platform-Specific Limitations

Not all test stages are executed on all platforms:

- **Linux (Ubuntu 20.04):** Full test suite including recipe tests
- **macOS and Windows:** Dependency installation, linting, and unit tests only (recipe tests skipped)

This limitation is due to the complexity of setting up the full audio processing pipeline on macOS and Windows in the CI environment, and the recipe tests being primarily validated on Linux where most production deployments occur.

**Sources:** [.github/workflows/ci.yml:78-86]()

---

# Page: Code Standards

# Code Standards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [README.md](README.md)
- [docs/Makefile](docs/Makefile)
- [docs/conf.py](docs/conf.py)
- [docs/devdocs.rst](docs/devdocs.rst)
- [docs/installation.rst](docs/installation.rst)
- [docs/papers.rst](docs/papers.rst)
- [docs/refs.bib](docs/refs.bib)
- [setup.py](setup.py)
- [tests/test_recipes.sh](tests/test_recipes.sh)

</details>



This page documents the coding standards, style guidelines, and quality enforcement mechanisms used in the NNSVS codebase. These standards ensure code consistency, maintainability, and quality across contributions. For information about the CI/CD pipeline that enforces these standards, see [CI/CD Pipeline](#8.3). For general development setup instructions, see [Development Setup](#8.1).

## Overview

NNSVS enforces code quality through automated tooling based on `pysen`, which orchestrates multiple linters and formatters. All code must pass formatting checks, linting validation, and type checking before being merged. The standards apply to all Python code in the repository, including the core library, CLI tools, utilities, and tests.

Sources: [docs/devdocs.rst:1-75](), [setup.py:64-74](), [.github/workflows/ci.yml:65-67]()

## Code Quality Toolchain

The following diagram shows the code quality toolchain and how different tools interact during development and CI:

```mermaid
graph TB
    subgraph "Developer Workflow"
        LocalDev["Local Development<br/>Python Code"]
        PysenFormat["pysen run format"]
        PysenLint["pysen run lint"]
    end
    
    subgraph "pysen Orchestration"
        BlackTool["black<br/>Code formatting"]
        IsortTool["isort<br/>Import sorting"]
        Flake8Tool["flake8<br/>Style checking"]
        MypyTool["mypy<br/>Type checking"]
    end
    
    subgraph "Testing"
        PytestRun["pytest -v -s"]
        CoverageReport["pytest-cov<br/>Coverage reporting"]
    end
    
    subgraph "CI Pipeline"
        GHActions["GitHub Actions<br/>.github/workflows/ci.yml"]
        LintCheck["Lint Check<br/>pysen run lint"]
        TestCheck["Test Check<br/>pytest --cov"]
        RecipeTest["Recipe Test<br/>test_recipes.sh"]
    end
    
    LocalDev --> PysenFormat
    PysenFormat --> BlackTool
    PysenFormat --> IsortTool
    
    LocalDev --> PysenLint
    PysenLint --> BlackTool
    PysenLint --> IsortTool
    PysenLint --> Flake8Tool
    PysenLint --> MypyTool
    
    LocalDev --> PytestRun
    PytestRun --> CoverageReport
    
    GHActions --> LintCheck
    GHActions --> TestCheck
    GHActions --> RecipeTest
    
    LintCheck --> PysenLint
    TestCheck --> PytestRun
```

Sources: [setup.py:64-74](), [.github/workflows/ci.yml:65-77](), [docs/devdocs.rst:36-53]()

## Formatting Standards

### Code Formatting with Black

NNSVS uses `black` for automatic code formatting with the following configuration:

| Tool | Version Constraint | Purpose |
|------|-------------------|---------|
| `black` | `>=19.19b0,<=20.8` | Automatic code formatting |
| `isort` | `>=4.3,<5.2.0` | Import statement sorting |
| `click` | `<8.1.0` | CLI dependency (black requirement) |

**Format Command:**
```bash
pysen run format
```

This command automatically:
- Formats all Python code to Black's style (88-character line length)
- Sorts imports according to isort configuration
- Modifies files in-place

**Key Formatting Rules:**
- Line length: 88 characters (Black default)
- String quotes: Double quotes preferred
- Trailing commas in multi-line structures
- Consistent indentation (4 spaces)

Sources: [setup.py:64-74](), [docs/devdocs.rst:36-47]()

### Import Sorting with isort

Import statements are automatically organized into groups:
1. Standard library imports
2. Third-party library imports (e.g., `torch`, `numpy`, `hydra`)
3. Local application imports (e.g., `nnsvs.*`)

Each group is separated by a blank line and sorted alphabetically.

Sources: [setup.py:71]()

## Linting Standards

### Linting Command

```bash
pysen run lint
```

This runs multiple linters in sequence and reports all violations. All checks must pass before code can be merged.

Sources: [docs/devdocs.rst:48-53](), [.github/workflows/ci.yml:65-67]()

### Flake8 Configuration

Flake8 performs style and quality checks:

| Tool | Version | Extensions |
|------|---------|------------|
| `flake8` | `>=3.7,<4` | Base linter |
| `flake8-bugbear` | Latest | Additional bug/design checks |

**Common Violations Detected:**
- Unused imports
- Undefined variables
- Line length violations (if not already formatted by Black)
- Complexity warnings (e.g., functions with too many branches)
- Naming convention violations

Sources: [setup.py:69-70]()

### Type Checking with MyPy

MyPy provides static type checking for type-annotated code:

| Tool | Version | Extensions |
|------|---------|------------|
| `mypy` | `<=0.910` | Type checker |
| `types-setuptools` | Latest | Type stubs for setuptools |

**Type Annotation Requirements:**
- Public API functions should include type hints
- Return types should be specified for public functions
- Complex data structures should use `typing` module types

Example of properly annotated code:
```python
from typing import Optional, Dict, Any
import torch

def train_step(
    model: torch.nn.Module,
    optimizer: torch.optim.Optimizer,
    batch: Dict[str, Any],
    device: torch.device
) -> Dict[str, float]:
    """Single training step.
    
    Args:
        model: Neural network model
        optimizer: Optimizer instance
        batch: Training batch data
        device: Device to run computation on
        
    Returns:
        Dictionary of loss values
    """
    # Implementation
    pass
```

Sources: [setup.py:66-67]()

### pysen Configuration

The toolchain is orchestrated by `pysen`, which manages tool versions and configurations consistently across the project. Configuration is likely stored in `pyproject.toml` or `setup.cfg` (not shown in provided files).

Sources: [setup.py:65](), [docs/devdocs.rst:39]()

## Documentation Standards

### Docstring Style

NNSVS follows **Google's docstring style** as specified in the [Google Python Style Guide](https://google.github.io/styleguide/pyguide.html).

**Required Docstring Sections:**
- **Summary line**: One-line description
- **Args**: Parameter descriptions with types
- **Returns**: Return value description with type
- **Raises**: Exceptions that may be raised (if applicable)
- **Example**: Usage examples (for complex functions)

**Docstring Template:**
```python
def function_name(param1: Type1, param2: Type2) -> ReturnType:
    """Brief description of function purpose.
    
    More detailed description if needed. Can span multiple lines
    and include implementation details, algorithm descriptions, etc.
    
    Args:
        param1: Description of param1
        param2: Description of param2
            
    Returns:
        Description of return value
        
    Raises:
        ValueError: When input is invalid
        RuntimeError: When operation fails
        
    Example:
        >>> result = function_name(value1, value2)
        >>> print(result)
    """
    # Implementation
    pass
```

**Class Docstrings:**
```python
class ModelName(BaseModel):
    """Brief description of model.
    
    Detailed description of architecture, use cases, and behavior.
    
    Args:
        in_dim: Input feature dimension
        out_dim: Output feature dimension
        hidden_dim: Hidden layer dimension
        
    Attributes:
        layers: Neural network layers
        activation: Activation function
    """
    
    def __init__(self, in_dim: int, out_dim: int, hidden_dim: int = 256):
        # Implementation
        pass
```

Sources: [docs/devdocs.rst:30-34](), [docs/conf.py:49-65]()

### Sphinx Documentation

Documentation is built using Sphinx with Napoleon extension for Google-style docstrings:

**Key Sphinx Extensions:**
- `sphinx.ext.autodoc`: Auto-generate API documentation
- `sphinx.ext.napoleon`: Parse Google-style docstrings
- `sphinx.ext.autosummary`: Generate summary tables
- `nbsphinx`: Include Jupyter notebooks

Sources: [docs/conf.py:49-65]()

## Testing Standards

### Test Framework

NNSVS uses `pytest` for all testing with coverage reporting:

```bash
pytest -v -s
pytest --cov=./ --cov-report=xml
```

**Test Organization:**
- Tests are located in `tests/` directory
- Recipe tests are in `tests/test_recipes.sh`
- Unit tests follow `test_*.py` naming convention
- Test functions follow `test_*` naming convention

Sources: [.github/workflows/ci.yml:69-85](), [docs/devdocs.rst:55-65]()

### Test Coverage

Code coverage is tracked using `pytest-cov` and reported to Codecov:

| Metric | Requirement |
|--------|-------------|
| Coverage reporting | Codecov integration |
| Failure threshold | Non-blocking (fail_ci_if_error: false) |
| Report format | XML for CI integration |

Sources: [.github/workflows/ci.yml:71-76]()

### Recipe Testing

Full recipe workflows are tested on Linux in CI:

```bash
./tests/test_recipes.sh
```

This script:
- Tests both mel-spectrogram and WORLD feature pipelines
- Tests multiple model architectures
- Tests post-filter and vocoder training
- Tests model packaging workflow
- Only runs on Linux (most comprehensive platform)

**Tested Recipes:**
- `recipes/nit-song070/test-48k-melf0` (mel-spectrogram features)
- `recipes/nit-song070/test-48k-world` (WORLD features)

Sources: [tests/test_recipes.sh:1-205](), [.github/workflows/ci.yml:78-85]()

## Dependency Management

### Core Dependencies

Development dependencies are specified in `setup.py` with version constraints:

| Category | Tools |
|----------|-------|
| Linting | pysen, mypy<=0.910, flake8>=3.7,<4, flake8-bugbear |
| Formatting | black>=19.19b0,<=20.8, isort>=4.3,<5.2.0 |
| Testing | pytest |
| Type Stubs | types-setuptools |
| Utilities | click<8.1.0, importlib-metadata<5.0 |

**Installation:**
```bash
pip install -e ".[dev,lint,test]"
```

Sources: [setup.py:64-76](), [docs/devdocs.rst:9-15]()

### Version Constraints

Specific version pins are used to ensure consistent behavior:
- `mypy<=0.910`: Later versions may have breaking changes
- `black>=19.19b0,<=20.8`: Stable formatting rules
- `flake8>=3.7,<4`: Major version compatibility
- `click<8.1.0`: Compatibility with black
- `importlib-metadata<5.0`: Python version compatibility

Sources: [setup.py:66-73]()

## CI/CD Integration

### Continuous Integration Workflow

The following diagram shows the CI pipeline structure:

```mermaid
graph TB
    subgraph "Trigger Events"
        PushMaster["Push to master"]
        PullRequest["Pull Request to master"]
    end
    
    subgraph "Build Matrix"
        Ubuntu37["ubuntu-20.04<br/>Python 3.7"]
        Ubuntu38["ubuntu-20.04<br/>Python 3.8"]
        Ubuntu39["ubuntu-20.04<br/>Python 3.9"]
        Ubuntu310["ubuntu-20.04<br/>Python 3.10"]
        Ubuntu311["ubuntu-20.04<br/>Python 3.11"]
        MacOS["macos-latest<br/>Python 3.9"]
        Windows["windows-latest<br/>Python 3.9"]
    end
    
    subgraph "CI Steps"
        Checkout["actions/checkout@v3"]
        SetupPython["actions/setup-python@v4"]
        InstallOS["Install OS dependencies<br/>libsamplerate, libsndfile"]
        InstallPython["Install Python deps<br/>requirements.txt"]
        InstallDev["Install dev extras<br/>[dev,lint,test]"]
        InstallVocoder["Install vocoder deps<br/>PWG, uSFGAN, SiFiGAN"]
        RunLint["pysen run lint"]
        RunTests["pytest --cov"]
        UploadCov["codecov/codecov-action@v3"]
        TestRecipes["./tests/test_recipes.sh"]
    end
    
    PushMaster --> Ubuntu37
    PushMaster --> Ubuntu38
    PushMaster --> Ubuntu39
    PushMaster --> Ubuntu310
    PushMaster --> Ubuntu311
    PushMaster --> MacOS
    PushMaster --> Windows
    
    PullRequest --> Ubuntu37
    
    Ubuntu37 --> Checkout
    Checkout --> SetupPython
    SetupPython --> InstallOS
    InstallOS --> InstallPython
    InstallPython --> InstallDev
    InstallDev --> InstallVocoder
    InstallVocoder --> RunLint
    RunLint --> RunTests
    RunTests --> UploadCov
    UploadCov --> TestRecipes
    
    TestRecipes --> Pass["✓ All checks passed"]
```

Sources: [.github/workflows/ci.yml:1-86]()

### Platform Testing

| Platform | Python Versions | Recipe Tests |
|----------|----------------|--------------|
| Ubuntu 20.04 | 3.7, 3.8, 3.9, 3.10, 3.11 | ✓ (3.7-3.11) |
| macOS latest | 3.9 | ✗ |
| Windows latest | 3.9 | ✗ |

Recipe tests only run on Linux due to platform-specific requirements and execution time.

Sources: [.github/workflows/ci.yml:15-33](), [.github/workflows/ci.yml:78-85]()

### Required Checks

All of the following must pass before merging:

1. **Linting**: `pysen run lint` passes on all platforms
2. **Unit Tests**: `pytest --cov` passes on all platforms
3. **Recipe Tests**: `./tests/test_recipes.sh` passes on Ubuntu
4. **Build**: Installation succeeds on all platforms

Sources: [.github/workflows/ci.yml:34-86]()

## Contribution Workflow

### Pre-commit Checklist

Before committing code, developers should:

1. **Format code**:
   ```bash
   pysen run format
   ```

2. **Run linting**:
   ```bash
   pysen run lint
   ```

3. **Run tests**:
   ```bash
   pytest -v -s
   ```

4. **Check coverage** (optional but recommended):
   ```bash
   pytest --cov=./ --cov-report=html
   ```

Sources: [docs/devdocs.rst:36-65]()

### Pull Request Requirements

Pull requests must:
- Pass all CI checks (linting, tests, recipe tests on Linux)
- Include docstrings for new functions/classes (Google style)
- Include tests for new functionality when applicable
- Not decrease overall test coverage significantly
- Follow existing code organization patterns

Sources: [.github/workflows/ci.yml:6-11](), [docs/devdocs.rst:4-5]()

### Development Installation

For development with all quality tools:

```bash
git clone https://github.com/nnsvs/nnsvs.git
cd nnsvs
pip install -e ".[dev,lint,test,docs]"
```

The `-e` flag enables editable mode, making local changes immediately available without reinstalling.

Sources: [docs/devdocs.rst:9-15](), [docs/installation.rst:43-51]()

## Code Organization Standards

### Repository Structure

The codebase follows a standard structure:

| Directory | Purpose | Standards |
|-----------|---------|-----------|
| `nnsvs/` | Core library | Full type hints, comprehensive docstrings |
| `nnsvs/bin/` | CLI entry points | Minimal logic, delegate to library |
| `recipes/` | Training workflows | Bash scripts with YAML configs |
| `utils/` | Utility scripts | Standalone tools for recipe support |
| `tests/` | Test suite | pytest conventions |
| `docs/` | Documentation | Sphinx/RST format |

Sources: [docs/devdocs.rst:17-28](), [setup.py:77-91]()

### Entry Points

CLI tools are registered in `setup.py` under `console_scripts`:

```python
entry_points={
    "console_scripts": [
        "nnsvs-prepare-features = nnsvs.bin.prepare_features:entry",
        "nnsvs-fit-scaler = nnsvs.bin.fit_scaler:entry",
        "nnsvs-train = nnsvs.bin.train:entry",
        "nnsvs-train-acoustic = nnsvs.bin.train_acoustic:entry",
        "nnsvs-train-postfilter = nnsvs.bin.train_postfilter:entry",
        "nnsvs-generate = nnsvs.bin.generate:entry",
        "nnsvs-synthesis = nnsvs.bin.synthesis:entry",
        # ... more entry points
    ],
}
```

**Naming Convention:**
- Prefix: `nnsvs-`
- Kebab-case: Use hyphens, not underscores
- Descriptive: Clear purpose from name

Sources: [setup.py:77-92]()

## Enforcement Mechanisms

The following diagram illustrates how code standards are enforced at different stages:

```mermaid
graph LR
    subgraph "Local Development"
        Developer["Developer"]
        ManualFormat["pysen run format"]
        ManualLint["pysen run lint"]
        ManualTest["pytest"]
    end
    
    subgraph "Version Control"
        GitCommit["git commit"]
        GitPush["git push"]
        CreatePR["Create PR"]
    end
    
    subgraph "Automated Enforcement"
        CILint["CI: Lint Check<br/>REQUIRED"]
        CITest["CI: Unit Tests<br/>REQUIRED"]
        CIRecipe["CI: Recipe Tests<br/>REQUIRED (Linux)"]
        CICov["CI: Coverage Upload<br/>INFORMATIONAL"]
    end
    
    subgraph "Results"
        PassMerge["✓ All Passed<br/>Ready to Merge"]
        FailBlock["✗ Checks Failed<br/>Blocked"]
    end
    
    Developer --> ManualFormat
    Developer --> ManualLint
    Developer --> ManualTest
    
    ManualFormat --> GitCommit
    ManualLint --> GitCommit
    ManualTest --> GitCommit
    
    GitCommit --> GitPush
    GitPush --> CreatePR
    
    CreatePR --> CILint
    CreatePR --> CITest
    CreatePR --> CIRecipe
    CreatePR --> CICov
    
    CILint --> PassMerge
    CILint --> FailBlock
    CITest --> PassMerge
    CITest --> FailBlock
    CIRecipe --> PassMerge
    CIRecipe --> FailBlock
    
    CICov --> PassMerge
```

Sources: [.github/workflows/ci.yml:6-86](), [docs/devdocs.rst:36-65]()

### Quality Gates

| Stage | Tool | Blocking | Purpose |
|-------|------|----------|---------|
| Local | `pysen run format` | No | Auto-fix formatting |
| Local | `pysen run lint` | Recommended | Find issues early |
| Local | `pytest` | Recommended | Verify functionality |
| CI | `pysen run lint` | **Yes** | Enforce standards |
| CI | `pytest --cov` | **Yes** | Ensure tests pass |
| CI | `test_recipes.sh` | **Yes** (Linux) | Validate workflows |
| CI | Coverage upload | No | Track coverage trends |

Sources: [.github/workflows/ci.yml:65-85]()

## Summary

NNSVS maintains code quality through a comprehensive toolchain:

- **Formatting**: Automated via Black and isort through pysen
- **Linting**: Multi-tool validation (Flake8, MyPy) through pysen
- **Documentation**: Google-style docstrings with Sphinx
- **Testing**: pytest with coverage tracking
- **CI/CD**: Multi-platform automated validation via GitHub Actions
- **Enforcement**: Required CI checks block non-compliant code

All contributors must follow these standards to ensure codebase consistency and maintainability.

Sources: [setup.py:64-76](), [docs/devdocs.rst:1-75](), [.github/workflows/ci.yml:1-86]()

---

# Page: Reference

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

# Page: CLI Commands

# CLI Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [nnsvs/base.py](nnsvs/base.py)
- [nnsvs/bin/generate.py](nnsvs/bin/generate.py)
- [nnsvs/bin/synthesis.py](nnsvs/bin/synthesis.py)
- [nnsvs/bin/train.py](nnsvs/bin/train.py)
- [nnsvs/gen.py](nnsvs/gen.py)
- [nnsvs/mdn.py](nnsvs/mdn.py)
- [nnsvs/model.py](nnsvs/model.py)
- [nnsvs/multistream.py](nnsvs/multistream.py)
- [nnsvs/train_util.py](nnsvs/train_util.py)
- [setup.py](setup.py)
- [tests/test_mdn.py](tests/test_mdn.py)
- [tests/test_recipes.sh](tests/test_recipes.sh)

</details>



This page documents all command-line interface (CLI) entry points provided by NNSVS for data preparation, model training, and synthesis. These commands are installed as executable scripts when NNSVS is installed and are designed to be used in recipe workflows.

For information about the recipe system that orchestrates these commands, see [Recipe System](#6). For details on individual model architectures, see [Model Types Overview](#2.2). For synthesis workflows using the Python API, see [SPSVS Interface](#5.2).

---

## Command Overview

NNSVS provides 11 CLI commands organized into three categories: data preparation, training, and synthesis/generation. All commands use Hydra for configuration management and can be invoked with YAML config files and command-line overrides.

**Command Categories**

| Category | Commands | Purpose |
|----------|----------|---------|
| **Data Preparation** | `nnsvs-prepare-features`<br>`nnsvs-prepare-static-features`<br>`nnsvs-prepare-voc-features`<br>`nnsvs-fit-scaler`<br>`nnsvs-preprocess-normalize` | Extract acoustic/linguistic features from audio and labels, compute normalization statistics |
| **Training** | `nnsvs-train`<br>`nnsvs-train-acoustic`<br>`nnsvs-train-postfilter` | Train timelag, duration, acoustic, and post-filter models |
| **Generation** | `nnsvs-generate`<br>`nnsvs-gen-static-features`<br>`nnsvs-synthesis` | Predict features from trained models and synthesize waveforms |

**Sources:** [setup.py:77-91]()

---

## CLI Command Workflow

The following diagram shows how CLI commands are used across the SVS pipeline stages, from raw data to synthesized audio:

```mermaid
graph TB
    subgraph "Stage -1 to 0: Data Preparation"
        WAV[Audio Files<br/>WAV format]
        Labels[HTS Labels<br/>Full-context]
        
        PrepFeats["nnsvs-prepare-features<br/>Extract linguistic + acoustic features"]
        FitScaler["nnsvs-fit-scaler<br/>Compute normalization statistics"]
        Normalize["nnsvs-preprocess-normalize<br/>Apply normalization"]
        
        WAV --> PrepFeats
        Labels --> PrepFeats
        PrepFeats --> FitScaler
        FitScaler --> Normalize
    end
    
    subgraph "Stages 1-4: Model Training"
        Train["nnsvs-train<br/>Train timelag/duration models"]
        TrainAcoustic["nnsvs-train-acoustic<br/>Train acoustic model"]
        
        Normalize --> Train
        Normalize --> TrainAcoustic
    end
    
    subgraph "Stages 7-10: Advanced Training"
        PrepStatic["nnsvs-prepare-static-features<br/>Extract static features for post-filter"]
        TrainPostfilter["nnsvs-train-postfilter<br/>Train GAN-based post-filter"]
        PrepVoc["nnsvs-prepare-voc-features<br/>Prepare vocoder features"]
        TrainVocoder[External Vocoder Training<br/>PWG/uSFGAN/SiFiGAN]
        
        TrainAcoustic --> PrepStatic
        PrepStatic --> TrainPostfilter
        TrainAcoustic --> PrepVoc
        PrepVoc --> TrainVocoder
    end
    
    subgraph "Stage 6: Synthesis"
        NewLabels[New HTS Labels]
        Generate["nnsvs-generate<br/>Predict acoustic features<br/>from linguistic features"]
        GenStatic["nnsvs-gen-static-features<br/>Extract static features<br/>from predicted features"]
        Synthesis["nnsvs-synthesis<br/>End-to-end synthesis<br/>labels → waveform"]
        
        NewLabels --> Synthesis
        NewLabels --> Generate
        Generate --> GenStatic
    end
    
    Train --> Synthesis
    TrainAcoustic --> Synthesis
    TrainAcoustic --> Generate
    TrainPostfilter --> Synthesis
    TrainVocoder --> Synthesis
    
    Synthesis --> OutputWAV[Synthesized Audio]
    
    style PrepFeats fill:#e1f5ff
    style Train fill:#ffe1f5
    style TrainAcoustic fill:#ffe1f5
    style Synthesis fill:#f5ffe1
```

**Sources:** [tests/test_recipes.sh:1-205](), [setup.py:77-91]()

---

## Data Preparation Commands

Data preparation commands extract features from raw audio and labels, then compute and apply normalization. These commands are typically run in recipe stages -1 through 0.

### nnsvs-prepare-features

Extracts linguistic features from HTS labels and acoustic features from audio files using `FileDataSource` implementations.

**Entry Point:** [setup.py:79]()

**Key Configuration:**
- `question_path`: HED question file for linguistic features
- `wav_dir`: Directory containing audio files
- `label_dir`: Directory containing HTS label files
- `out_dir`: Output directory for extracted features

**Feature Sources Used:**
- `MusicalLinguisticSource`: Extracts linguistic context from labels
- `WORLDAcousticSource`: Extracts MGC/F0/VUV/BAP using WORLD vocoder
- `MelF0AcousticSource`: Extracts mel-spectrogram/F0/VUV using Librosa

**Sources:** [setup.py:79](), [nnsvs/gen.py:1-900]()

### nnsvs-prepare-static-features

Extracts static features from predicted acoustic features that include dynamic features (delta and delta-delta). Required for post-filter and vocoder training.

**Entry Point:** [setup.py:80]()

**Purpose:** Converts features with static+dynamic components to static-only using MLPG or simple extraction, depending on whether the source features were generated by MDN models.

**Sources:** [setup.py:80](), [nnsvs/multistream.py:116-164]()

### nnsvs-prepare-voc-features

Prepares features specifically for neural vocoder training by extracting static acoustic features from acoustic model predictions.

**Entry Point:** [setup.py:81]()

**Usage Context:** Invoked in recipe stage 9 before training neural vocoders (PWG/uSFGAN/SiFiGAN).

**Sources:** [setup.py:81](), [tests/test_recipes.sh:35-40]()

### nnsvs-fit-scaler

Computes normalization statistics (mean, variance, min, max) from extracted features and saves them as joblib scaler objects.

**Entry Point:** [setup.py:82]()

**Scaler Types:**
- `MinMaxScaler`: Used for input linguistic features (range [0, 1] or [-1, 1])
- `StandardScaler`: Used for output acoustic features (mean=0, std=1)

**Output Format:** `.joblib` files containing sklearn-compatible scaler objects

**Sources:** [setup.py:82](), [nnsvs/train_util.py:759-773]()

### nnsvs-preprocess-normalize

Applies pre-computed scalers to features, producing normalized `.npy` arrays ready for training.

**Entry Point:** [setup.py:83]()

**Process:**
1. Load features from `in_dir`
2. Load scalers from scaler paths
3. Apply `transform()` to normalize features
4. Save normalized features to `out_dir`

**Sources:** [setup.py:83](), [nnsvs/train_util.py:759-773]()

---

## Training Commands

Training commands implement the main training loops for timelag, duration, acoustic, and post-filter models using Hydra configuration and PyTorch.

### nnsvs-train

Trains timelag and duration models using a standard training loop with MSE, L1, or MDN losses.

**Entry Point:** [setup.py:84]()

**Implementation:** [nnsvs/bin/train.py:1-343]()

**Key Functions:**

```mermaid
graph LR
    Entry["entry()<br/>CLI entry point"]
    MyApp["my_app()<br/>@hydra.main decorator"]
    Setup["setup()<br/>Initialize model, optimizer,<br/>data loaders"]
    TrainLoop["train_loop()<br/>Main training loop"]
    TrainStep["train_step()<br/>Single forward/backward pass"]
    
    Entry --> MyApp
    MyApp --> Setup
    Setup --> TrainLoop
    TrainLoop --> TrainStep
    
    Setup --> Model["model<br/>BaseModel instance"]
    Setup --> Optimizer["optimizer<br/>Adam, etc."]
    Setup --> Scheduler["lr_scheduler<br/>ExponentialLR, etc."]
    Setup --> DataLoaders["data_loaders<br/>train_no_dev, dev"]
    
    TrainStep --> Loss["loss<br/>MSE/L1/mdn_loss"]
    TrainStep --> Backward["backward()<br/>loss.backward()"]
    TrainStep --> OptStep["optimizer.step()"]
```

**Training Loop Details:**

The training loop in [nnsvs/bin/train.py:138-261]() implements:
- Epoch iteration over `train_no_dev` and `dev` splits
- Batch iteration with dynamic batching via `batch_by_size`
- Loss computation based on `PredictionType` (deterministic vs probabilistic)
- Gradient clipping and learning rate scheduling
- Checkpoint saving (best model + periodic intervals)
- TensorBoard/MLflow logging

**Loss Computation by Prediction Type:**

| PredictionType | Loss Function | Implementation |
|----------------|---------------|----------------|
| `DETERMINISTIC` | MSE or L1 | [nnsvs/bin/train.py:63-68]() |
| `PROBABILISTIC` | MDN negative log-likelihood | [nnsvs/bin/train.py:91-98]() |

**Configuration Structure:**

```yaml
# Hydra config at @hydra.main(config_path="conf/train", config_name="config")
train:
  nepochs: 300
  optim:
    optimizer:
      name: Adam
      params: {lr: 0.001}
    lr_scheduler:
      name: ExponentialLR
      params: {gamma: 0.99}
  feats_criterion: mse  # or l1, mae
  stream_wise_loss: false

model:
  netG:
    _target_: nnsvs.model.Conv1dResnet  # or other model class
    in_dim: 300
    out_dim: 200
    # ... model-specific params

data:
  batch_size: 8
  batch_max_frames: 5000  # for dynamic batching
```

**Gradient Scaling (Mixed Precision):**

If `config.train.use_amp` is True, the training uses automatic mixed precision via `torch.cuda.amp.GradScaler` [nnsvs/train_util.py:697-702]().

**Sources:** [setup.py:84](), [nnsvs/bin/train.py:1-343](), [nnsvs/train_util.py:656-786]()

### nnsvs-train-acoustic

Trains acoustic models with support for multi-stream outputs, residual F0 prediction, and diffusion models. Uses a specialized training loop that handles complex prediction types.

**Entry Point:** [setup.py:85]()

**Differences from `nnsvs-train`:**
- Supports `PredictionType.MULTISTREAM_HYBRID` for models like `NPSSMultistreamParametricModel`
- Handles per-stream loss computation and pitch regularization
- Supports diffusion-based acoustic models
- Can use `collate_fn_random_segments` for random segment sampling

**Multi-stream Loss Computation:**

For multi-stream models, losses are computed separately for each stream and weighted:

```python
# Pseudo-code from train_step logic
w = get_stream_weight(stream_weights, stream_sizes)
streams = split_streams(out_feats, stream_sizes)
pred_streams = split_streams(pred_out_feats, stream_sizes)
loss = sum(sw * criterion(pred_stream, stream) for pred_stream, stream, sw in zip(...))
```

**Sources:** [setup.py:85](), [nnsvs/bin/train.py:100-112]()

### nnsvs-train-postfilter

Trains GAN-based post-filters using adversarial training with generator and discriminator networks.

**Entry Point:** [setup.py:86]()

**Architecture:**
- Generator: `Conv2dPostFilter` or `MultistreamPostFilter` - refines acoustic features
- Discriminator: `Conv2dD` - multi-scale discriminator for adversarial training

**Loss Components:**
- **Generator Loss**: MSE reconstruction + adversarial loss + feature matching loss
- **Discriminator Loss**: Real vs fake binary cross-entropy

**Training Setup:**

The `setup_gan()` function [nnsvs/train_util.py:788-912]() initializes:
- Two models: `netG` (generator) and `netD` (discriminator)
- Two optimizers: `optG` and `optD` with separate learning rates
- Two schedulers: `schedulerG` and `schedulerD`
- GradScaler for mixed precision training

**Sources:** [setup.py:86](), [nnsvs/train_util.py:788-912]()

---

## Generation and Synthesis Commands

Generation commands use trained models to predict features and synthesize audio from new musical scores.

### nnsvs-generate

Predicts acoustic features from linguistic features using a trained acoustic model. Applies MLPG if the model outputs include dynamic features.

**Entry Point:** [setup.py:87]()

**Implementation:** [nnsvs/bin/generate.py:1-109]()

**Workflow:**

```mermaid
graph LR
    Input["Input Features<br/>.npy files<br/>normalized linguistic features"]
    LoadModel["Load Model<br/>model_config.netG"]
    LoadScaler["Load Scaler<br/>out_scaler_path"]
    
    Inference["Model Inference<br/>model.inference(x)"]
    
    CheckType{PredictionType?}
    
    Prob["PROBABILISTIC<br/>mdn_get_most_probable_sigma_and_mu"]
    Det["DETERMINISTIC<br/>Use output directly"]
    
    Denorm["Inverse Transform<br/>scaler.inverse_transform()"]
    
    CheckDyn{Has Dynamic<br/>Features?}
    
    MLPG["Apply MLPG<br/>multi_stream_mlpg()"]
    Static["Use as-is"]
    
    Output["Output Features<br/>.npy files<br/>denormalized static features"]
    
    Input --> LoadModel
    LoadModel --> Inference
    LoadScaler --> Denorm
    Inference --> CheckType
    CheckType -->|Probabilistic| Prob
    CheckType -->|Deterministic| Det
    Prob --> Denorm
    Det --> Denorm
    Denorm --> CheckDyn
    CheckDyn -->|Yes| MLPG
    CheckDyn -->|No| Static
    MLPG --> Output
    Static --> Output
```

**MLPG Application:**

When `model_config.has_dynamic_features` contains `True` values, the Maximum Likelihood Parameter Generation (MLPG) algorithm converts predicted static+dynamic features to smooth static trajectories using variance information:

```python
# From nnsvs/bin/generate.py:67-73
out = multi_stream_mlpg(
    max_mu,                               # Mean predictions
    max_sigma_sq,                         # Variance predictions
    get_windows(model_config.num_windows), # Delta windows
    model_config.stream_sizes,            # Stream dimensions
    model_config.has_dynamic_features     # Which streams have dynamics
)
```

**Sources:** [setup.py:87](), [nnsvs/bin/generate.py:1-109](), [nnsvs/multistream.py:166-225]()

### nnsvs-gen-static-features

Extracts static features from acoustic features that include dynamic components. Similar to `nnsvs-generate` but operates on pre-generated features rather than performing model inference.

**Entry Point:** [setup.py:88]()

**Use Case:** Post-processing acoustic features for vocoder training or evaluation.

**Sources:** [setup.py:88](), [nnsvs/multistream.py:116-164]()

### nnsvs-synthesis

End-to-end synthesis from HTS labels to waveform, integrating timelag, duration, acoustic, post-filter, and vocoder models.

**Entry Point:** [setup.py:89]()

**Implementation:** [nnsvs/bin/synthesis.py:1-207]()

**Complete Pipeline:**

```mermaid
graph TB
    Input["Input: HTS Labels<br/>Musical score in<br/>full-context format"]
    
    LoadModels["Load All Models<br/>timelag_model<br/>duration_model<br/>acoustic_model<br/>postfilter_model (optional)<br/>vocoder (optional)"]
    
    LoadScalers["Load Scalers<br/>*_in_scaler<br/>*_out_scaler"]
    
    PredictTiming["predict_timing()<br/>Timelag + Duration<br/>→ duration_modified_labels"]
    
    PredictAcoustic["predict_acoustic()<br/>Linguistic → Acoustic features<br/>with MLPG if needed"]
    
    PostprocessAcoustic["postprocess_acoustic()<br/>Split streams<br/>Apply GV post-filter<br/>Vibrato modeling<br/>Trajectory smoothing"]
    
    PredictWaveform["predict_waveform()<br/>WORLD vocoding or<br/>Neural vocoder inference"]
    
    PostprocessWaveform["postprocess_waveform()<br/>Normalization<br/>Loudness adjustment"]
    
    Output["Output: WAV file<br/>Synthesized audio"]
    
    Input --> LoadModels
    LoadModels --> LoadScalers
    LoadScalers --> PredictTiming
    PredictTiming --> PredictAcoustic
    PredictAcoustic --> PostprocessAcoustic
    PostprocessAcoustic --> PredictWaveform
    PredictWaveform --> PostprocessWaveform
    PostprocessWaveform --> Output
```

**Key Functions Called:**

| Function | Module | Purpose |
|----------|--------|---------|
| `predict_timing()` | [nnsvs/gen.py:420-507]() | Predicts note onset and phoneme durations |
| `predict_acoustic()` | [nnsvs/gen.py:510-641]() | Predicts spectral/F0 features from labels |
| `postprocess_acoustic()` | [nnsvs/gen.py:644-880]() | Splits streams, applies post-filter, smoothing |
| `predict_waveform()` | [nnsvs/gen.py:883-1100]() | Synthesizes waveform via WORLD or neural vocoder |
| `postprocess_waveform()` | [nnsvs/gen.py:1103-1150]() | Peak/loudness normalization |

**Configuration Options:**

```yaml
synthesis:
  # Feature extraction
  qst: path/to/questions.hed
  sample_rate: 48000
  frame_period: 5  # milliseconds
  
  # Duration/timing
  ground_truth_duration: false  # Use predicted or GT durations
  log_f0_conditioning: true
  
  # Acoustic feature processing
  subphone_features: coarse_coding
  feature_type: world  # or melf0
  relative_f0: true
  
  # Post-processing
  post_filter_type: gv  # gv, merlin, or nnsvs
  trajectory_smoothing: true
  trajectory_smoothing_cutoff: 50  # Hz for spectral features
  trajectory_smoothing_cutoff_f0: 20  # Hz for F0
  vuv_threshold: 0.5
  
  # F0 manipulation
  pre_f0_shift_in_cent: 0  # Shift before acoustic model
  post_f0_shift_in_cent: 0  # Shift after acoustic model
  vibrato_scale: 1.0
  
  # Vocoding
  vocoder_type: world  # world, pwg, usfgan, sifigan
  use_world_codec: true
```

**Conditional Execution:**

```python
# From nnsvs/bin/synthesis.py:106-127
if config.synthesis.ground_truth_duration:
    duration_modified_labels = labels  # Skip prediction
else:
    duration_modified_labels = predict_timing(...)  # Use models
```

**Sources:** [setup.py:89](), [nnsvs/bin/synthesis.py:1-207](), [nnsvs/gen.py:52-1150]()

---

## Configuration System

All NNSVS CLI commands use Hydra for hierarchical configuration management, enabling YAML-based configs with command-line overrides.

### Hydra Integration

Each training/synthesis command is decorated with `@hydra.main`:

```python
# From nnsvs/bin/train.py:263
@hydra.main(config_path="conf/train", config_name="config")
def my_app(config: DictConfig) -> None:
    # config is automatically loaded and merged
    ...
```

**Config Path Structure:**
- `conf/train/`: Training configurations
- `conf/synthesis/`: Synthesis configurations
- `conf/generate/`: Generation configurations

### Command-Line Overrides

Hydra allows overriding any config value from the command line:

```bash
# Override training epochs and learning rate
nnsvs-train train.nepochs=500 train.optim.optimizer.params.lr=0.0001

# Override model architecture
nnsvs-train model.netG._target_=nnsvs.model.VariancePredictor \
            model.netG.hidden_dim=512

# Override data paths
nnsvs-synthesis in_dir=/path/to/labels out_dir=/path/to/output \
                synthesis.sample_rate=44100
```

### Multi-Run with Optuna

Training commands can use Hydra's Optuna sweeper for hyperparameter optimization:

```bash
# Sweep over learning rates and batch sizes
nnsvs-train --multirun \
    train.optim.optimizer.params.lr=0.001,0.0001,0.00001 \
    data.batch_size=4,8,16
```

**Sources:** [nnsvs/bin/train.py:263](), [nnsvs/bin/synthesis.py:24](), [nnsvs/train_util.py:656-786]()

---

## Common Patterns

### Checkpoint Loading

All commands load model checkpoints using the same pattern:

```python
# Load model config
model_config = OmegaConf.load(to_absolute_path(config.model.model_yaml))

# Instantiate model
model = hydra.utils.instantiate(model_config.netG).to(device)

# Load checkpoint
checkpoint = torch.load(
    to_absolute_path(config.model.checkpoint),
    map_location=lambda storage, loc: storage
)
model.load_state_dict(checkpoint["state_dict"])
model.eval()
```

**Sources:** [nnsvs/bin/synthesis.py:36-45](), [nnsvs/bin/generate.py:35-42]()

### Scaler Loading and Application

Scalers are loaded as joblib objects and wrapped in NNSVS-specific classes:

```python
# Load from joblib
out_scaler = joblib.load(to_absolute_path(config.out_scaler_path))

# Wrap in NNSVS scaler (converts to torch tensors)
out_scaler = StandardScaler(
    out_scaler.mean_, 
    out_scaler.var_, 
    out_scaler.scale_
)
```

**Sources:** [nnsvs/train_util.py:766-772]()

### Batch Processing with FileSourceDataset

Commands that process multiple files use `FileSourceDataset`:

```python
from nnmnkwii.datasets import FileSourceDataset
from nnsvs.train_util import NpyFileSource

in_feats = FileSourceDataset(NpyFileSource(in_dir, logger))

for idx in tqdm(range(len(in_feats))):
    feats = in_feats[idx]  # Loads .npy file
    # Process feats...
```

**Sources:** [nnsvs/bin/generate.py:46-100]()

### Distributed Training Support

Training commands support distributed data parallel (DDP):

```bash
# Launch with torch.distributed
python -m torch.distributed.launch --nproc_per_node=4 \
    $(which nnsvs-train) train.use_ddp=true
```

The `setup()` function automatically handles DDP initialization [nnsvs/train_util.py:668-716]().

**Sources:** [nnsvs/bin/train.py:272-277](), [nnsvs/train_util.py:668-716]()

---

## Recipe Integration

CLI commands are primarily invoked through recipe scripts (`run.sh`) that orchestrate the complete workflow:

```bash
# From tests/test_recipes.sh:20-23
./run.sh --stage -1 --stop-stage 4 \
    --timelag-model timelag_test \
    --duration-model duration_test \
    --acoustic_model acoustic_nnsvs_melf0_test
```

**Stage Mapping:**

| Stage | Recipe Step | CLI Commands Used |
|-------|-------------|-------------------|
| -1 | Data download | External scripts |
| 0 | Feature extraction | `nnsvs-prepare-features`<br>`nnsvs-fit-scaler`<br>`nnsvs-preprocess-normalize` |
| 1-3 | Train timelag/duration | `nnsvs-train` |
| 4 | Train acoustic | `nnsvs-train-acoustic` |
| 5 | Generate features | `nnsvs-generate` |
| 6 | Synthesis | `nnsvs-synthesis` |
| 7 | Prepare post-filter data | `nnsvs-prepare-static-features`<br>`nnsvs-generate` |
| 8 | Train post-filter | `nnsvs-train-postfilter` |
| 9 | Prepare vocoder data | `nnsvs-prepare-voc-features` |
| 10 | Train vocoder | External (PWG/uSFGAN/SiFiGAN) |
| 99 | Package model | `pack_model.sh` (shell script) |

For detailed recipe documentation, see [Recipe Structure](#6.1) and [Stage-by-Stage Workflow](#6.2).

**Sources:** [tests/test_recipes.sh:1-205]()

---

# Page: Configuration Options

# Configuration Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nnsvs/base.py](nnsvs/base.py)
- [nnsvs/bin/conf/train/data/defaults.yaml](nnsvs/bin/conf/train/data/defaults.yaml)
- [nnsvs/bin/conf/train/train/defaults.yaml](nnsvs/bin/conf/train/train/defaults.yaml)
- [nnsvs/bin/conf/train_acoustic/data/defaults.yaml](nnsvs/bin/conf/train_acoustic/data/defaults.yaml)
- [nnsvs/bin/conf/train_postfilter/data/defaults.yaml](nnsvs/bin/conf/train_postfilter/data/defaults.yaml)
- [nnsvs/bin/conf/train_postfilter/train/defaults.yaml](nnsvs/bin/conf/train_postfilter/train/defaults.yaml)
- [nnsvs/bin/generate.py](nnsvs/bin/generate.py)
- [nnsvs/bin/synthesis.py](nnsvs/bin/synthesis.py)
- [nnsvs/bin/train.py](nnsvs/bin/train.py)
- [nnsvs/bin/train_postfilter.py](nnsvs/bin/train_postfilter.py)
- [nnsvs/gen.py](nnsvs/gen.py)
- [nnsvs/mdn.py](nnsvs/mdn.py)
- [nnsvs/model.py](nnsvs/model.py)
- [nnsvs/multistream.py](nnsvs/multistream.py)
- [nnsvs/train_util.py](nnsvs/train_util.py)
- [tests/test_mdn.py](tests/test_mdn.py)

</details>



This page provides a comprehensive reference of all configuration parameters available in NNSVS for models, training, data processing, and synthesis. NNSVS uses Hydra for hierarchical configuration management via YAML files.

For general information about the training workflow, see [Training](#4). For details on the Hydra configuration system and command-line overrides, see [Configuration with Hydra](#4.3).

## Configuration System Architecture

NNSVS uses Hydra's hierarchical configuration system, where configurations are organized into composable YAML files under the `conf/` directories. Each training script has its own configuration structure.

**Configuration Hierarchy and Instantiation Flow**

```mermaid
graph TB
    subgraph "Configuration Files"
        Config["config.yaml<br/>Main config"]
        ModelConfig["model/defaults.yaml<br/>Model architecture"]
        TrainConfig["train/defaults.yaml<br/>Training parameters"]
        DataConfig["data/defaults.yaml<br/>Data loading"]
    end
    
    subgraph "Hydra Processing"
        Compose["Hydra Compose<br/>@hydra.main()"]
        OmegaConf["OmegaConf.load()<br/>YAML to DictConfig"]
    end
    
    subgraph "Runtime Instantiation"
        InstantiateModel["hydra.utils.instantiate()<br/>config.model.netG"]
        InstantiateOpt["getattr(optim, name)<br/>config.train.optim"]
        InstantiateScheduler["getattr(lr_scheduler, name)<br/>config.train.optim.lr_scheduler"]
    end
    
    subgraph "Created Objects"
        Model["Model Instance<br/>BaseModel subclass"]
        Optimizer["Optimizer Instance<br/>torch.optim.*"]
        Scheduler["LR Scheduler Instance<br/>torch.optim.lr_scheduler.*"]
    end
    
    Config --> Compose
    ModelConfig --> Compose
    TrainConfig --> Compose
    DataConfig --> Compose
    
    Compose --> OmegaConf
    
    OmegaConf --> InstantiateModel
    OmegaConf --> InstantiateOpt
    OmegaConf --> InstantiateScheduler
    
    InstantiateModel --> Model
    InstantiateOpt --> Optimizer
    InstantiateScheduler --> Scheduler
```

Sources: [nnsvs/train_util.py:656-785](), [nnsvs/bin/train.py:263-334]()

## Model Configuration Parameters

Model configurations use Hydra's `_target_` specification to dynamically instantiate model classes. The `_target_` points to the fully qualified class name.

### Common Model Parameters

These parameters are shared across most model architectures:

| Parameter | Type | Description | Default | Used By |
|-----------|------|-------------|---------|---------|
| `_target_` | str | Fully qualified class name (e.g., `nnsvs.model.FFN`) | Required | All models |
| `in_dim` | int | Input feature dimension | Required | All models |
| `out_dim` | int | Output feature dimension | Required | All models |
| `hidden_dim` | int | Hidden layer dimension | Required | Most models |
| `num_layers` | int | Number of layers | Varies | Most models |
| `init_type` | str | Weight initialization type (`none`, `xavier_uniform`, etc.) | `"none"` | All models |
| `dropout` | float | Dropout rate | `0.0` | FFN, LSTMRNN, MDNv2, VariancePredictor |

Sources: [nnsvs/model.py:287-338](), [nnsvs/model.py:344-400](), [nnsvs/model.py:56-201]()

### Phoneme Embedding Parameters

Models that support phoneme embeddings share these parameters:

| Parameter | Type | Description | Default | Models |
|-----------|------|-------------|---------|--------|
| `in_ph_start_idx` | int | Start index of phoneme identity in input features | `1` | Conv1dResnet, VariancePredictor, FFConvLSTM, LSTMEncoder |
| `in_ph_end_idx` | int | End index of phoneme identity in input features | `50` | Conv1dResnet, VariancePredictor, FFConvLSTM, LSTMEncoder |
| `embed_dim` | int | Phoneme embedding dimension (None to disable) | `None` | Conv1dResnet, VariancePredictor, FFConvLSTM, LSTMEncoder |

When `embed_dim` is specified, phoneme one-hot vectors are replaced with learned embeddings.

Sources: [nnsvs/model.py:76-112](), [nnsvs/model.py:950-1009](), [nnsvs/model.py:797-879]()

### Model-Specific Parameters

**FFN (Feed-Forward Network)**

```yaml
model:
  netG:
    _target_: nnsvs.model.FFN
    in_dim: 382
    hidden_dim: 512
    out_dim: 199
    num_layers: 2
    dropout: 0.0
    init_type: "none"
    last_sigmoid: false
```

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `last_sigmoid` | bool | Apply sigmoid activation to output | `false` |

Sources: [nnsvs/model.py:287-338]()

**LSTMRNN**

```yaml
model:
  netG:
    _target_: nnsvs.model.LSTMRNN
    in_dim: 382
    hidden_dim: 256
    out_dim: 199
    num_layers: 2
    bidirectional: true
    dropout: 0.0
    init_type: "none"
```

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `bidirectional` | bool | Use bidirectional LSTM | `true` |

Sources: [nnsvs/model.py:344-400]()

**Conv1dResnet**

```yaml
model:
  netG:
    _target_: nnsvs.model.Conv1dResnet
    in_dim: 382
    hidden_dim: 256
    out_dim: 199
    num_layers: 4
    init_type: "none"
    use_mdn: false
    num_gaussians: 8
    dim_wise: false
    in_ph_start_idx: 1
    in_ph_end_idx: 50
    embed_dim: null
```

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `use_mdn` | bool | Add MDN layer for probabilistic prediction | `false` |
| `num_gaussians` | int | Number of Gaussian components (if `use_mdn=true`) | `8` |
| `dim_wise` | bool | Use dimension-wise MDN | `false` |

Sources: [nnsvs/model.py:56-201]()

**VariancePredictor**

```yaml
model:
  netG:
    _target_: nnsvs.model.VariancePredictor
    in_dim: 382
    out_dim: 1
    num_layers: 5
    hidden_dim: 256
    kernel_size: 5
    dropout: 0.5
    init_type: "none"
    use_mdn: false
    num_gaussians: 1
    dim_wise: false
    in_ph_start_idx: 1
    in_ph_end_idx: 50
    embed_dim: null
    mask_indices: null
```

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `kernel_size` | int | Convolution kernel size | `5` |
| `mask_indices` | list | Input feature indices to mask (e.g., pitch_idx) | `null` |

Sources: [nnsvs/model.py:926-1074]()

**MDN / MDNv2**

```yaml
model:
  netG:
    _target_: nnsvs.model.MDNv2
    in_dim: 382
    hidden_dim: 512
    out_dim: 199
    num_layers: 2
    dropout: 0.5
    num_gaussians: 8
    dim_wise: false
    init_type: "none"
```

MDNv2 includes dropout support; MDN does not.

Sources: [nnsvs/model.py:541-622](), [nnsvs/model.py:624-702](), [nnsvs/mdn.py:6-76]()

**MDN Layer Configuration**

When `use_mdn=true`, the following MDN parameters are used:

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `num_gaussians` | int | Number of mixture components | `8` |
| `dim_wise` | bool | Model each output dimension with independent 1-D GMM | `false` |

If `dim_wise=true`, each output dimension is modeled independently, which can help with high-dimensional data.

Sources: [nnsvs/mdn.py:32-75]()

**FFConvLSTM**

```yaml
model:
  netG:
    _target_: nnsvs.model.FFConvLSTM
    in_dim: 382
    ff_hidden_dim: 2048
    conv_hidden_dim: 1024
    lstm_hidden_dim: 256
    out_dim: 199
    dropout: 0.0
    num_lstm_layers: 2
    bidirectional: true
    init_type: "none"
    use_mdn: false
    dim_wise: true
    num_gaussians: 4
    in_ph_start_idx: 1
    in_ph_end_idx: 50
    embed_dim: null
    enforce_sorted: true
```

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `ff_hidden_dim` | int | Feed-forward hidden dimension | `2048` |
| `conv_hidden_dim` | int | Convolutional hidden dimension | `1024` |
| `lstm_hidden_dim` | int | LSTM hidden dimension | `256` |
| `num_lstm_layers` | int | Number of LSTM layers | `2` |
| `enforce_sorted` | bool | Enforce sorted lengths in PackedSequence | `true` |

Sources: [nnsvs/model.py:774-924]()

**Shallow AR Models (SAR)**

Conv1dResnetSAR and LSTMRNNSAR add shallow autoregressive structure:

```yaml
model:
  netG:
    _target_: nnsvs.model.Conv1dResnetSAR
    in_dim: 382
    hidden_dim: 256
    out_dim: 199
    num_layers: 4
    stream_sizes: [180, 3, 1, 15]
    ar_orders: [20, 200, 20, 20]
    init_type: "none"
```

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `stream_sizes` | list | Feature stream sizes | `[180, 3, 1, 15]` |
| `ar_orders` | list | FIR filter dimensions for each stream | `[20, 200, 20, 20]` |

Sources: [nnsvs/model.py:229-285](), [nnsvs/model.py:402-452]()

## Training Configuration Parameters

Training configurations are split into optimizer settings, training loop parameters, and resume options.

### Standard Training Configuration

**Training Loop Parameters**

```yaml
train:
  out_dir: exp
  log_dir: tensorboard/exp
  use_amp: false
  use_ddp: false
  max_train_steps: -1
  nepochs: 50
  checkpoint_epoch_interval: 20
  feats_criterion: mse
  stream_wise_loss: false
  use_detect_anomaly: false
```

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `out_dir` | str | Output directory for checkpoints | `"exp"` |
| `log_dir` | str | TensorBoard log directory | `"tensorboard/exp"` |
| `use_amp` | bool | Use automatic mixed precision (AMP) training | `false` |
| `use_ddp` | bool | Use distributed data parallel training | `false` |
| `max_train_steps` | int | Maximum training steps (-1 to use `nepochs`) | `-1` |
| `nepochs` | int | Number of training epochs | `50` |
| `checkpoint_epoch_interval` | int | Save checkpoint every N epochs | `20` |
| `feats_criterion` | str | Loss function: `"mse"` (L2) or `"mae"` (L1) | `"mse"` |
| `stream_wise_loss` | bool | Compute loss separately for each stream | `false` |
| `use_detect_anomaly` | bool | Enable PyTorch anomaly detection | `false` |

Sources: [nnsvs/bin/conf/train/train/defaults.yaml:1-43](), [nnsvs/bin/train.py:46-136]()

**Optimizer Configuration**

```yaml
train:
  optim:
    optimizer:
      name: Adam
      params:
        lr: 0.001
        betas: [0.9, 0.999]
        weight_decay: 0.0
    lr_scheduler:
      name: StepLR
      params:
        step_size: 20
        gamma: 0.5
```

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `optimizer.name` | str | Optimizer class name from `torch.optim` | `"Adam"` |
| `optimizer.params` | dict | Optimizer-specific parameters | Varies |
| `lr_scheduler.name` | str | Scheduler class name from `torch.optim.lr_scheduler` | `"StepLR"` |
| `lr_scheduler.params` | dict | Scheduler-specific parameters | Varies |

Common optimizer options: `Adam`, `AdamW`, `SGD`, `RMSprop`

Common scheduler options: `StepLR`, `ExponentialLR`, `ReduceLROnPlateau`, `CosineAnnealingLR`

Sources: [nnsvs/train_util.py:617-626](), [nnsvs/bin/conf/train/train/defaults.yaml:23-34]()

**Resume Configuration**

```yaml
train:
  resume:
    checkpoint: null
    load_optimizer: false
```

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `checkpoint` | str | Path to checkpoint file to resume from | `null` |
| `load_optimizer` | bool | Load optimizer and scheduler state | `false` |

Sources: [nnsvs/train_util.py:629-654]()

**cuDNN Configuration**

```yaml
train:
  cudnn:
    benchmark: false
    deterministic: true
```

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `benchmark` | bool | Enable cuDNN autotuning | `false` |
| `deterministic` | bool | Force deterministic operations | `true` |

Sources: [nnsvs/train_util.py:680-688]()

### GAN Training Configuration

For post-filter training with adversarial loss:

```yaml
train:
  gan_type: lsgan
  mse_weight: 0.0
  adv_weight: 1.0
  fm_weight: 10.0
  adv_streams: [true, false, false, true, false, false]
  mask_nth_mgc_for_adv_loss: 0
  vuv_mask: false
  max_num_eval_utts: 10
```

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `gan_type` | str | GAN loss type: `"lsgan"`, `"vanilla-gan"`, `"hinge"` | `"lsgan"` |
| `mse_weight` | float | Weight for MSE reconstruction loss | `0.0` |
| `adv_weight` | float | Weight for adversarial loss | `1.0` |
| `fm_weight` | float | Weight for feature matching loss | `10.0` |
| `adv_streams` | list | Enable adversarial loss per stream (mgc, lf0, vuv, bap, etc.) | `[true, false, false, true, false, false]` |
| `mask_nth_mgc_for_adv_loss` | int | Mask first N MGC coefficients in discriminator | `0` |
| `vuv_mask` | bool | Mask unvoiced frames in adversarial loss | `false` |
| `max_num_eval_utts` | int | Number of utterances to evaluate per epoch | `10` |

Sources: [nnsvs/bin/conf/train_postfilter/train/defaults.yaml:1-80](), [nnsvs/bin/train_postfilter.py:28-249]()

**GAN Optimizer Configuration**

GAN training requires separate optimizers for generator and discriminator:

```yaml
train:
  optim:
    netG:
      optimizer:
        name: Adam
        params:
          lr: 0.0001
          betas: [0.5, 0.9]
          weight_decay: 0.0
      lr_scheduler:
        name: StepLR
        params:
          step_size: 20
          gamma: 0.5
      clip_norm: 1.0
    netD:
      optimizer:
        name: Adam
        params:
          lr: 0.0001
          betas: [0.5, 0.9]
          weight_decay: 0.0
      lr_scheduler:
        name: StepLR
        params:
          step_size: 20
          gamma: 0.5
      clip_norm: 1.0
```

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `netG.clip_norm` | float | Gradient clipping norm for generator | `1.0` |
| `netD.clip_norm` | float | Gradient clipping norm for discriminator | `1.0` |

Sources: [nnsvs/bin/conf/train_postfilter/train/defaults.yaml:41-67](), [nnsvs/bin/train_postfilter.py:143-226]()

**GAN Resume Configuration**

```yaml
train:
  resume:
    netG:
      checkpoint: null
      load_optimizer: false
    netD:
      checkpoint: null
      load_optimizer: false
```

Sources: [nnsvs/bin/conf/train_postfilter/train/defaults.yaml:69-76]()

## Data Configuration Parameters

### Data Loader Configuration

```yaml
data:
  train_no_dev:
    in_dir: path/to/train/in
    out_dir: path/to/train/out
  dev:
    in_dir: path/to/dev/in
    out_dir: path/to/dev/out
  
  num_workers: 2
  batch_size: 8
  pin_memory: true
  batch_max_frames: -1
  allow_cache: true
```

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `train_no_dev.in_dir` | str | Training input features directory | Required |
| `train_no_dev.out_dir` | str | Training output features directory | Required |
| `dev.in_dir` | str | Development input features directory | Required |
| `dev.out_dir` | str | Development output features directory | Required |
| `num_workers` | int | Number of data loader worker processes | `2` |
| `batch_size` | int | Fixed batch size (ignored if `batch_max_frames > 0`) | `8` |
| `pin_memory` | bool | Pin memory for faster GPU transfer | `true` |
| `batch_max_frames` | int | Maximum frames per batch for dynamic batching (-1 to disable) | `-1` |
| `allow_cache` | bool | Cache loaded data in memory | `true` |

Sources: [nnsvs/bin/conf/train/data/defaults.yaml:1-35](), [nnsvs/train_util.py:399-520]()

### Data Filtering and Segmentation

```yaml
data:
  filter_long_segments: false
  filter_num_frames: 6000
  filter_min_num_frames: 0
  max_time_frames: -1
```

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `filter_long_segments` | bool | Filter out segments exceeding `filter_num_frames` | `false` |
| `filter_num_frames` | int | Maximum number of frames per segment (30 sec at 5ms = 6000) | `6000` |
| `filter_min_num_frames` | int | Minimum number of frames per segment | `0` |
| `max_time_frames` | int | Random segment length for training (-1 for full sequences) | `-1` |

When `max_time_frames > 0`, random segments of this length are sampled during training to reduce memory usage.

Sources: [nnsvs/train_util.py:102-149](), [nnsvs/train_util.py:358-396]()

### Dynamic Batching

When `batch_max_frames > 0`, batches are created dynamically based on sequence lengths:

```mermaid
graph LR
    Indices["Dataset Indices"] --> Order["ordered_indices()<br/>Sort by length"]
    Order --> Batch["batch_by_size()<br/>Group by max_tokens"]
    Batch --> Shuffle["ShuffleBatchSampler<br/>Shuffle batches"]
    Shuffle --> DataLoader["DataLoader<br/>Variable batch sizes"]
    
    Config["batch_max_frames"] --> Batch
```

Sources: [nnsvs/train_util.py:162-219](), [nnsvs/train_util.py:452-492]()

### Feature Scalers

```yaml
data:
  in_scaler_path: path/to/in_scaler.joblib
  out_scaler_path: path/to/out_scaler.joblib
```

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `in_scaler_path` | str | Path to input feature scaler (MinMaxScaler) | `null` |
| `out_scaler_path` | str | Path to output feature scaler (StandardScaler) | `null` |

Scalers are loaded from joblib files and converted to PyTorch-compatible scalers.

Sources: [nnsvs/train_util.py:759-772]()

### Acoustic Model Data Configuration

Acoustic models require additional indices for log-F0 and rest parameters:

```yaml
data:
  in_lf0_idx: 51
  in_rest_idx: 0
  out_lf0_idx: 80
  sample_rate: 48000
  use_world_codec: true
```

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `in_lf0_idx` | int | Log-F0 index in input features | `51` |
| `in_rest_idx` | int | Rest parameter index in input features | `0` |
| `out_lf0_idx` | int | Log-F0 index in output features | `80` |
| `sample_rate` | int | Audio sampling rate | `48000` |
| `use_world_codec` | bool | Use WORLD vocoder codec | `true` |

These indices depend on the question file (.hed) used for feature extraction.

Sources: [nnsvs/bin/conf/train_acoustic/data/defaults.yaml:22-48]()

## Multi-stream Configuration

Multi-stream models require additional configuration for stream management:

```yaml
model:
  stream_sizes: [180, 3, 1, 15]
  has_dynamic_features: [true, true, false, true]
  num_windows: 3
  stream_weights: null
```

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `stream_sizes` | list | Dimension of each feature stream | `[180, 3, 1, 15]` |
| `has_dynamic_features` | list | Whether each stream has delta features | `[true, true, false, true]` |
| `num_windows` | int | Number of windows (1=static, 2=+delta, 3=+delta-delta) | `3` |
| `stream_weights` | list | Loss weight per stream (null for automatic) | `null` |

**Common Stream Configurations**:

For WORLD features (MGC, log-F0, V/UV, BAP):
- `stream_sizes: [180, 3, 1, 15]` (60 MGC × 3, 1 lf0 × 3, 1 vuv, 5 BAP × 3)
- `has_dynamic_features: [true, true, false, true]`

For mel-spectrogram features:
- `stream_sizes: [240, 3, 1]` (80 mel × 3, 1 lf0 × 3, 1 vuv)
- `has_dynamic_features: [true, true, false]`

Sources: [nnsvs/multistream.py:94-114](), [nnsvs/train_util.py:607-614](), [nnsvs/multistream.py:166-224]()

## Synthesis Configuration Parameters

Synthesis configuration controls post-processing and waveform generation:

```yaml
synthesis:
  qst: path/to/question.hed
  sample_rate: 48000
  frame_period: 5
  
  log_f0_conditioning: true
  ground_truth_duration: false
  subphone_features: "coarse_coding"
  
  feature_type: "world"
  relative_f0: false
  
  post_filter_type: "gv"
  trajectory_smoothing: true
  trajectory_smoothing_cutoff: 50
  trajectory_smoothing_cutoff_f0: 20
  
  vuv_threshold: 0.5
  force_fix_vuv: false
  
  pre_f0_shift_in_cent: 0
  post_f0_shift_in_cent: 0
  vibrato_scale: 1.0
  
  vocoder_type: "world"
  use_world_codec: true
```

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `qst` | str | Path to question file (.hed) | Required |
| `sample_rate` | int | Audio sampling rate | `48000` |
| `frame_period` | float | Frame shift in milliseconds | `5` |
| `log_f0_conditioning` | bool | Use log-F0 for pitch conditioning | `true` |
| `ground_truth_duration` | bool | Use ground truth durations | `false` |
| `subphone_features` | str | Subphone feature type: `"coarse_coding"`, `"frame_only"`, `"none"` | `"coarse_coding"` |
| `feature_type` | str | Feature type: `"world"` or `"melf0"` | `"world"` |
| `relative_f0` | bool | Use relative F0 features | `false` |

Sources: [nnsvs/bin/synthesis.py:24-206](), [nnsvs/gen.py:509-641]()

### Post-processing Options

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `post_filter_type` | str | Post-filter type: `"gv"`, `"merlin"`, `"nnsvs"` | `"gv"` |
| `trajectory_smoothing` | bool | Apply trajectory smoothing | `true` |
| `trajectory_smoothing_cutoff` | float | Cutoff frequency for spectral smoothing (Hz) | `50` |
| `trajectory_smoothing_cutoff_f0` | float | Cutoff frequency for F0 smoothing (Hz) | `20` |
| `vuv_threshold` | float | V/UV decision threshold | `0.5` |
| `force_fix_vuv` | bool | Force fix V/UV based on musical score | `false` |

Sources: [nnsvs/gen.py:643-827]()

### F0 Manipulation

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `pre_f0_shift_in_cent` | float | F0 shift in cents before acoustic prediction | `0` |
| `post_f0_shift_in_cent` | float | F0 shift in cents after acoustic prediction | `0` |
| `vibrato_scale` | float | Vibrato amplitude scaling factor | `1.0` |

Sources: [nnsvs/gen.py:524-572](), [nnsvs/gen.py:661-667]()

### Vocoder Options

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `vocoder_type` | str | Vocoder type: `"world"`, `"pwg"`, `"usfgan"`, `"sifigan"` | `"world"` |
| `use_world_codec` | bool | Apply WORLD codec (analysis-synthesis) | `true` |

Sources: [nnsvs/gen.py:829-933]()

## Timelag and Duration Prediction Options

### Timelag Configuration

```yaml
timelag:
  model_yaml: path/to/model.yaml
  checkpoint: path/to/checkpoint.pth
  in_scaler_path: path/to/in_scaler.joblib
  out_scaler_path: path/to/out_scaler.joblib
  
  allowed_range: [-20, 20]
  allowed_range_rest: [-40, 40]
  force_clip_input_features: false
```

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `allowed_range` | list | Allowed time-lag range for non-rest notes (frames) | `[-20, 20]` |
| `allowed_range_rest` | list | Allowed time-lag range for rest notes (frames) | `[-40, 40]` |
| `force_clip_input_features` | bool | Clip normalized features to scaler range | `false` |

Sources: [nnsvs/gen.py:52-206]()

### Duration Configuration

```yaml
duration:
  model_yaml: path/to/model.yaml
  checkpoint: path/to/checkpoint.pth
  in_scaler_path: path/to/in_scaler.joblib
  out_scaler_path: path/to/out_scaler.joblib
  
  force_clip_input_features: false
```

Sources: [nnsvs/gen.py:209-321]()

## MLflow Configuration

```yaml
mlflow:
  enabled: false
  experiment: "my_experiment"
```

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `enabled` | bool | Enable MLflow experiment tracking | `false` |
| `experiment` | str | MLflow experiment name | `"my_experiment"` |

When enabled, MLflow replaces TensorBoard for logging and stores artifacts in `mlruns/` directory.

Sources: [nnsvs/train_util.py:744-750](), [nnsvs/bin/train.py:296-316]()

## Configuration Instantiation Example

**How Hydra instantiates a model from configuration:**

```mermaid
graph TB
    YAML["model.yaml:<br/>_target_: nnsvs.model.Conv1dResnet<br/>in_dim: 382<br/>hidden_dim: 256<br/>out_dim: 199<br/>num_layers: 4"]
    
    HydraLoad["hydra.utils.instantiate()<br/>config.model.netG"]
    
    ClassLookup["Import class:<br/>from nnsvs.model import Conv1dResnet"]
    
    Constructor["Conv1dResnet(<br/>  in_dim=382,<br/>  hidden_dim=256,<br/>  out_dim=199,<br/>  num_layers=4<br/>)"]
    
    Instance["Model Instance:<br/>BaseModel subclass"]
    
    YAML --> HydraLoad
    HydraLoad --> ClassLookup
    ClassLookup --> Constructor
    Constructor --> Instance
```

Sources: [nnsvs/train_util.py:704-715](), [nnsvs/bin/train.py:279-290]()

## Command-Line Override Examples

Hydra allows overriding any configuration parameter from the command line:

```bash
# Override model parameters
nnsvs-train model.netG.hidden_dim=512 model.netG.num_layers=6

# Override training parameters
nnsvs-train train.nepochs=100 train.optim.optimizer.params.lr=0.0001

# Override data parameters
nnsvs-train data.batch_size=16 data.num_workers=4

# Use dynamic batching
nnsvs-train data.batch_max_frames=10000 data.batch_size=null

# Enable mixed precision training
nnsvs-train train.use_amp=true

# Change output directory
nnsvs-train train.out_dir=exp/new_model

# Multiple overrides
nnsvs-train model.netG.hidden_dim=512 train.nepochs=200 data.batch_size=32
```

Sources: [nnsvs/bin/train.py:263-342]()

## Configuration Validation

**Key validation points in the codebase:**

```mermaid
graph TB
    LoadConfig["Load Configuration<br/>OmegaConf.load()"]
    
    ValidateData["Validate Data Paths<br/>train_no_dev, dev dirs exist"]
    ValidateModel["Validate Model Config<br/>_target_ is importable"]
    ValidateStream["Validate Stream Config<br/>stream_sizes match has_dynamic"]
    
    ValidateGAN["GAN-specific Validation<br/>adv_streams length matches<br/>stream_sizes length"]
    
    Instantiate["Instantiate Objects<br/>Model, Optimizer, Scheduler"]
    
    LoadConfig --> ValidateData
    LoadConfig --> ValidateModel
    LoadConfig --> ValidateStream
    
    ValidateData --> Instantiate
    ValidateModel --> Instantiate
    ValidateStream --> Instantiate
    
    LoadConfig --> ValidateGAN
    ValidateGAN --> Instantiate
```

Sources: [nnsvs/train_util.py:656-785](), [nnsvs/bin/train_postfilter.py:433-469]()

**Stream configuration validation:**

```python
# From train_postfilter.py
if len(adv_streams) != len(config.model.stream_sizes):
    raise ValueError("adv_streams must be specified for all streams")
```

Sources: [nnsvs/bin/train_postfilter.py:275-277]()

## Summary Tables

### Model Architecture Selection Guide

| Use Case | Recommended Model | Key Parameters |
|----------|------------------|----------------|
| Timelag prediction | `VariancePredictor`, `MDNv2` | `use_mdn=true`, `num_gaussians=8` |
| Duration prediction | `VariancePredictor`, `MDNv2` | `use_mdn=true`, `num_gaussians=8` |
| Acoustic (simple) | `Conv1dResnet`, `FFConvLSTM` | `num_layers=4-6` |
| Acoustic (probabilistic) | `Conv1dResnet` with MDN | `use_mdn=true`, `dim_wise=false` |
| Acoustic (multi-stream) | Multi-stream models in `nnsvs.acoustic_models` | See [Multi-stream Acoustic Models](#7.1) |
| Post-filter | `Conv2dPostFilter` | See [Post-filters](#2.5) |

### Loss Function Selection

| `feats_criterion` | Loss Function | Use Case |
|-------------------|---------------|----------|
| `"mse"` | Mean Squared Error (L2) | Default, smooth optimization |
| `"mae"` | Mean Absolute Error (L1) | More robust to outliers |

For MDN models, `feats_criterion` is ignored and MDN loss is always used.

Sources: [nnsvs/bin/train.py:156-162](), [nnsvs/mdn.py:78-154]()

### Optimizer Recommendations

| Task | Optimizer | Learning Rate | Scheduler |
|------|-----------|---------------|-----------|
| Timelag/Duration | Adam | 0.001 | StepLR (step=20, gamma=0.5) |
| Acoustic | Adam | 0.001 | StepLR (step=20, gamma=0.5) |
| Post-filter (G) | Adam | 0.0001 | StepLR (step=20, gamma=0.5) |
| Post-filter (D) | Adam | 0.0001 | StepLR (step=20, gamma=0.5) |

Sources: [nnsvs/bin/conf/train/train/defaults.yaml:23-34](), [nnsvs/bin/conf/train_postfilter/train/defaults.yaml:41-67]()

---

# Page: Version History

# Version History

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
- [nnsvs/version.py](nnsvs/version.py)

</details>



This page documents the version history of NNSVS, including new features, breaking changes, deprecations, and migration guides. Each version section provides detailed information about what changed and how to upgrade from previous versions.

For information about installation and setup for specific versions, see [Installation and Setup](#1.2). For configuration-specific changes across versions, see [Configuration Options](#9.2).

## Version Timeline and Major Features

The following diagram shows the evolution of NNSVS through its major versions and the key features introduced in each:

```mermaid
graph LR
    v001[v0.0.1<br/>2022-03-11<br/>First Release]
    v002[v0.0.2<br/>2022-04-29<br/>MDN Improvements]
    v003[v0.0.3<br/>2022-10-15<br/>Production Ready]
    v010[v0.1.0<br/>2022-xx-xx<br/>Advanced Models]
    v012[v0.1.2-dev<br/>Current<br/>Development]
    
    v001 --> v002
    v002 --> v003
    v003 --> v010
    v010 --> v012
    
    v001 -.->|Vibrato modeling<br/>Data augmentation| Features1[Initial Features]
    v002 -.->|MDN duration<br/>ResF0 prediction| Features2[Timing Features]
    v003 -.->|Mixed precision<br/>Optuna<br/>VariancePredictor<br/>MDNv2| Features3[Training Features]
    v010 -.->|Diffusion models<br/>Multi-stream<br/>Mel-spectrogram<br/>uSFGAN| Features4[Advanced Models]
```

**Major Version Milestones:**

| Version | Release Date | Status | Key Achievement |
|---------|--------------|--------|-----------------|
| v0.0.1 | 2022-03-11 | Stable | Initial PyPI release, ENUNU compatibility |
| v0.0.2 | 2022-04-29 | Stable | ENUNU v0.4.0 compatibility, improved timing |
| v0.0.3 | 2022-10-15 | Stable | Production features, moved to nnsvs org |
| v0.1.0 | 2022-xx-xx | Stable | Advanced architectures, diffusion support |
| v0.1.2-dev | Current | Development | Ongoing development |

Sources: [docs/changelog.rst:1-138](), [docs/update_guide.rst:1-139](), [nnsvs/version.py:1-2]()

## Version 0.1.0 (v0.0.3 → v0.1.0)

### Breaking Changes

```mermaid
graph TB
    subgraph "File Renames"
        A["train_resf0.py"] -->|renamed to| B["train_acoustic.py"]
    end
    
    subgraph "HED File Changes"
        C["QS features"] -->|must be first| D["C-Phone_Muon"]
        E["Rest note context"] -->|required on top| D
    end
    
    subgraph "Configuration Changes"
        F["gen.py functions"] -->|defaults changed| G["Must specify args explicitly"]
        H["svs.py functions"] -->|defaults changed| G
    end
    
    subgraph "Affected Components"
        B --> I["Acoustic model training"]
        D --> J["Preprocessing<br/>Synthesis"]
        G --> K["Generation pipeline"]
    end
```

#### Script Renaming

The primary breaking change is the renaming of the acoustic model training script:

- **Old**: `train_resf0.py`
- **New**: `train_acoustic.py`

This affects all recipes and training workflows. Users must update their `run.sh` scripts and training commands.

#### HED File Requirements

NNSVS now uses rest note information in preprocessing and synthesis stages. The HED file must have:

1. Rest note context as the **first feature**
2. For Japanese: `QS "C-Phone_Muon" {*-sil+*,*-pau+*}`

Example HED file structure:
```
QS "C-Phone_Muon"     {*-sil+*,*-pau+*}  # Must be first
QS "C-VUV_Voiced"     {*-a+*,*-i+*,...}
QS "C-VUV_Unvoiced"   {*-A+*,*-I+*,...}
```

#### Function Default Changes

Default values in `gen.py` and `svs.py` functions changed. Users must explicitly specify function arguments to avoid unexpected behavior.

Sources: [docs/update_guide.rst:6-46](), [docs/changelog.rst:4-18]()

### New Features

#### Diffusion-Based Acoustic Models

```mermaid
graph LR
    Input["Linguistic<br/>Features"] --> Diff["GaussianDiffusion<br/>+ DiffNet denoiser"]
    Diff --> Iter["Iterative<br/>Denoising"]
    Iter --> Output["Acoustic<br/>Features"]
    
    Note1["Higher quality"] -.-> Diff
    Note2["Slower inference"] -.-> Iter
```

NNSVS v0.1.0 introduces diffusion-based acoustic models for improved quality at the cost of speed:

- **Class**: `nnsvs.acoustic_models.GaussianDiffusion`
- **Denoiser**: `nnsvs.acoustic_models.DiffNet`
- **Use Case**: When quality matters more than speed

#### Multi-Stream Acoustic Models

Multi-stream models are now recommended over single-stream models for better performance:

- **Classes**: 
  - `NPSSMultistreamParametricModel`
  - `MultistreamSeparateF0MelModel`
  - `MDNMultistreamSeparateF0MelModel`
- **Features**: Separate modeling for MGC, F0, VUV, BAP streams
- **Benefit**: Better modeling of stream-specific characteristics

#### Dynamic Batch Sizing

New parameter `batch_max_frames` enables automatic batch size adjustment:

```yaml
# In data config
batch_max_frames: 30000  # Auto-adjust batch to fit frames
```

This allows efficient GPU memory usage for variable-length sequences.

#### Mel-Spectrogram Support

Alternative to WORLD features for acoustic modeling:

- **Source**: `WORLDAcousticSource` (traditional)
- **Source**: `MelF0AcousticSource` (new)
- **Models**: Support mel-spectrogram as acoustic features
- **Classes**: `MultistreamSeparateF0MelModel`, `MDNMultistreamSeparateF0MelModel`

#### uSFGAN Vocoder Integration

Neural vocoder support for high-quality synthesis:

- **Vocoder**: uSFGAN (Unified Source-Filter GAN)
- **Training**: Integrated in recipe Stage 9-10
- **Quality**: State-of-the-art singing synthesis quality

Sources: [docs/update_guide.rst:9-46](), [docs/changelog.rst:9-94]()

### Migration Guide: v0.0.3 → v0.1.0

#### Step 1: Update Training Scripts

Replace all occurrences of `train_resf0.py` with `train_acoustic.py`:

```bash
# Old
python train_resf0.py --config config.yaml

# New
python train_acoustic.py --config config.yaml
```

#### Step 2: Update HED Files

Add rest note context as first feature in your HED file (e.g., `qst.hed`):

```diff
+QS "C-Phone_Muon"     {*-sil+*,*-pau+*}
 QS "C-VUV_Voiced"     {*-a+*,*-i+*,...}
 QS "C-VUV_Unvoiced"   {*-A+*,*-I+*,...}
```

#### Step 3: Add batch_max_frames

Update data configuration to use dynamic batching:

```yaml
# conf/train/timelag/data/config.yaml
# conf/train/duration/data/config.yaml
# conf/train_acoustic/acoustic/data/config.yaml
batch_max_frames: 30000
```

#### Step 4: Consider Model Upgrades

Recommended model changes for better quality:

1. **Acoustic Models**: Switch to multi-stream models
2. **Diffusion**: Use `GaussianDiffusion` for highest quality
3. **Vocoder**: Train uSFGAN instead of using WORLD

Sources: [docs/update_guide.rst:6-46]()

## Version 0.0.3 (v0.0.2 → v0.0.3)

### Major Organizational Change

Version 0.0.3 marked the repository migration to the `nnsvs` organization:

- **Old**: `https://github.com/r9y9/nnsvs`
- **New**: `https://github.com/nnsvs/nnsvs`

### New Features

#### Training Infrastructure

```mermaid
graph TB
    subgraph "Mixed Precision Training"
        AMP["torch.cuda.amp.GradScaler"] --> GPU["Faster training<br/>Lower VRAM"]
    end
    
    subgraph "Hyperparameter Optimization"
        Optuna["optuna.Study"] --> Sweep["Automated sweeps"]
        Sweep --> Best["Best config"]
    end
    
    subgraph "Monitoring"
        TB["TensorBoard"] --> Metrics["Loss curves<br/>Audio samples"]
        MLflow["MLflow"] --> Track["Experiment tracking"]
    end
    
    subgraph "Data Handling"
        Batch["batch_max_frames"] --> Dynamic["Dynamic batching"]
        Filter["filter_long_segments"] --> OOM["Avoid GPU OOM"]
    end
```

**Mixed Precision Training** ([docs/changelog.rst:27]())
- **Flag**: `use_amp: true` in train config
- **Benefit**: Reduced VRAM usage, faster training
- **Requirement**: CUDA compute capability ≥ 7.0

**Optuna Integration** ([docs/changelog.rst:28]())
- **Config**: `*_sweeper_args` and `*_sweeper_n_trials` in `config.yaml`
- **Use**: Recipe-level hyperparameter optimization
- **Documentation**: See [Hyperparameter Optimization](#4.3)

**TensorBoard Monitoring** ([docs/changelog.rst:30-31]())
- Spectrograms, F0, aperiodicity visualization
- Objective metrics: MCD, F0 RMSE
- Generated audio samples
- Available for `train_acoustic.py`

#### Model Improvements

**VariancePredictor** ([docs/changelog.rst:29]())
- **Class**: `nnsvs.model.VariancePredictor`
- **Based on**: FastSpeech 2 variance predictor
- **Usage**: Timelag and duration models
- **Performance**: Better than MDN for Namine Ritsu database

**MDNv2** ([docs/changelog.rst:32]())
- **Class**: `nnsvs.model.MDNv2`
- **Improvement**: MDN + dropout for better generalization
- **Deprecates**: Original `MDN` dropout parameter (was no-op)

**Global Variance Post-Filter** ([docs/changelog.rst:35]())
- **Type**: GV-based post-filtering
- **Purpose**: Reduce over-smoothing
- **Recommendation**: Preferred over trainable post-filters

#### V/UV Correction

Heuristic tricks to improve voiced/unvoiced prediction:

- **Feature**: `correct_vuv` option in preprocessing
- **Requires**: `C-VUV_Voiced` and `C-VUV_Unvoiced` QS features in HED
- **Benefit**: More stable V/UV predictions

#### Configuration Enhancements

New parameters in `config.yaml`:

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `trajectory_smoothing` | Smooth speech trajectories | `false` |
| `trajectory_smoothing_cutoff` | Cutoff frequency for smoothing | 50 Hz |
| `sample_rate` | Audio sampling rate | Mandatory |

Sources: [docs/changelog.rst:19-94](), [docs/update_guide.rst:48-136]()

### Breaking Changes

#### D4C Threshold Change

```mermaid
graph LR
    Old["d4c_threshold: 0.85"] -->|Changed to| New["d4c_threshold: 0.15"]
    
    Old -.->|Many voiced->unvoiced errors| Problem["V/UV Errors"]
    New -.->|Fewer V/UV errors| Fixed["Improved V/UV"]
```

The default `d4c_threshold` changed from **0.85** to **0.15** to prevent voiced → unvoiced prediction errors. To use the old behavior:

```yaml
# In config.yaml or data source config
d4c_threshold: 0.85
```

#### Function Defaults in gen.py and svs.py

Default values changed during refactoring. Always explicitly specify arguments:

```python
# Explicitly specify all arguments
predict_acoustic(
    device=device,
    label_phone_score=labels,
    duration_modified_labels=duration_labels,
    # ... all other args
)
```

Sources: [docs/changelog.rst:74-76]()

### Deprecations

```mermaid
graph TB
    subgraph "Deprecated Models"
        A["FeedForwardNet"] -->|Renamed to| B["FFN"]
        C["ResF0Conv1dResnetMDN"] -->|Use instead| D["ResF0Conv1dResnet<br/>use_mdn=True"]
        E["Conv1dResnetMDN"] -->|Use instead| F["Conv1dResnet<br/>use_mdn=True"]
    end
    
    subgraph "Deprecated Parameters"
        G["MDN.dropout"] -.->|No effect| H["Remove parameter"]
        I["Conv1dResnet.dropout"] -.->|No effect| H
    end
```

**Model Renames:**
- `FeedForwardNet` → `FFN`
- `ResF0Conv1dResnetMDN` → `ResF0Conv1dResnet(use_mdn=True)`
- `Conv1dResnetMDN` → `Conv1dResnet(use_mdn=True)`

**No-op Parameters:**
- `dropout` in `MDN` class
- `dropout` in `Conv1dResnet` class

Sources: [docs/changelog.rst:62-70]()

### Migration Guide: v0.0.2 → v0.0.3

#### Step 1: Update HED File for V/UV Correction

Add or rename QS features in your HED file:

```diff
 # Old or missing
-QS "C-Phone_Yuuseion" {*-a+*,*-i+*,...}
-QS "C-Phone_Museion"  {*-A+*,*-I+*,...}

 # New required features
+QS "C-VUV_Voiced"     {*-a+*,*-i+*,...}
+QS "C-VUV_Unvoiced"   {*-A+*,*-I+*,...}
```

#### Step 2: Update Model Configurations

Replace deprecated models:

```yaml
# conf/train/timelag/model/config.yaml
# Old
_target_: nnsvs.model.FeedForwardNet

# New
_target_: nnsvs.model.FFN
```

```yaml
# For MDN-based models
# Old
_target_: nnsvs.model.Conv1dResnetMDN

# New
_target_: nnsvs.model.Conv1dResnet
use_mdn: true
```

#### Step 3: Add New Configuration Parameters

Update `config.yaml`:

```yaml
# Mandatory (was optional before)
sample_rate: 48000

# Optional but recommended
trajectory_smoothing: false
trajectory_smoothing_cutoff: 50

# For vocoder support
vocoder_model: null
pretrained_vocoder_checkpoint: null
vocoder_eval_checkpoint: null
```

#### Step 4: Update Training Configurations

Add new training parameters:

```yaml
# conf/train/*/train/config.yaml
use_amp: false  # Set true if GPU supports it
max_train_steps: -1  # Or specify step limit
feats_criterion: mse  # Or 'l1'
```

For acoustic models, add pitch regularization:

```yaml
# conf/train_acoustic/acoustic/train/config.yaml
pitch_reg_decay_size: 100  # Larger = smoother pitch transitions
```

#### Step 5: Update Data Configurations

Add GPU OOM prevention parameters:

```yaml
# conf/train/*/data/config.yaml
max_time_frames: -1  # Or specify limit
filter_long_segments: false  # Set true to filter
filter_num_frames: 6000  # 30 sec at 200 fps
```

#### Step 6: Enable TensorBoard Monitoring

TensorBoard logs are automatically generated. Start monitoring:

```bash
tensorboard --logdir=exp/your_speaker/your_model
```

#### Step 7: Consider Optuna Integration

Add hyperparameter optimization configs:

```yaml
# config.yaml
timelag_sweeper_args: null  # Or specify Optuna config
timelag_sweeper_n_trials: 0  # Or number of trials
# Similar for duration, acoustic models
```

Sources: [docs/update_guide.rst:48-136]()

## Version 0.0.2 (v0.0.1 → v0.0.2)

### New Features

#### MDN Duration Models

Improved timing with Mixture Density Network duration models:

- **Class**: `nnsvs.model.MDN`
- **Purpose**: Probabilistic duration prediction
- **Benefit**: More natural timing variations
- **Compatible**: ENUNU v0.4.0

#### Residual F0 Prediction

Improved acoustic models with residual F0 prediction:

- **Classes**: 
  - `ResF0Conv1dResnet`
  - `ResF0VariancePredictor`
  - `ResF0TransformerEncoder`
- **Mechanism**: Predict residual from note F0
- **Benefit**: Better pitch modeling with note constraints

Sources: [docs/changelog.rst:95-110]()

### Bug Fixes

**numpy.linalg.LinAlgError in MDN models** ([docs/changelog.rst:109]())
- Fixed numerical stability issues in MDN loss computation
- Affects probabilistic models

### Migration Guide: v0.0.1 → v0.0.2

#### Step 1: Update to MDN Duration Models

Replace duration model configuration:

```yaml
# conf/train/duration/model/config.yaml
_target_: nnsvs.model.MDN
in_dim: 382  # Example
out_dim: 1
num_layers: 3
hidden_dim: 256
num_gaussians: 8
dim_wise: false
```

#### Step 2: Consider Residual F0 Models

Update acoustic model to use residual F0:

```yaml
# conf/train_acoustic/acoustic/model/config.yaml
_target_: nnsvs.acoustic_models.MultistreamSeparateF0ParametricModel
# Configure with ResF0 submodels
```

Sources: [docs/changelog.rst:95-110]()

## Version 0.0.1 (Initial Release)

### Features

The first stable release of NNSVS, compatible with ENUNU and available on PyPI:

- **Core Models**: FFN, Conv1dResnet, LSTMRNN, MDN
- **Pipeline**: Timelag, Duration, Acoustic models
- **Vocoder**: WORLD integration
- **Features**: Vibrato modeling, data augmentation
- **Dependencies**: Hydra ≥1.0.0, <1.2.0
- **Installation**: `pip install nnsvs`

**Experimental Features:**
- Vibrato parameter extraction
- Data augmentation for acoustic models

Sources: [docs/changelog.rst:111-118]()

## Version Support and Compatibility

```mermaid
graph TB
    subgraph "Tool Compatibility"
        V001["v0.0.1"] -.->|Compatible| ENUNU1["ENUNU<br/>Initial versions"]
        V002["v0.0.2"] -.->|Compatible| ENUNU2["ENUNU v0.4.0"]
        V003["v0.0.3+"] -.->|Compatible| ENUNU3["ENUNU v0.4.0+"]
    end
    
    subgraph "Python/PyTorch Support"
        V001 --> Py37["Python 3.7+"]
        V003 --> Py38["Python 3.8+"]
        V010 --> Py39["Python 3.9+"]
    end
    
    subgraph "Hydra Versions"
        V001 --> H1["Hydra 1.0-1.1"]
        V003 --> H2["Hydra 1.1-1.2"]
        V010 --> H3["Hydra 1.2+"]
    end
```

Sources: [docs/changelog.rst:116-117]()

## Upgrade Checklist by Version

### Upgrading to v0.1.0

- [ ] Rename `train_resf0.py` → `train_acoustic.py` in all scripts
- [ ] Update HED file: rest note context as first feature
- [ ] Add `batch_max_frames` to data configs
- [ ] Explicitly specify function arguments in `gen.py`/`svs.py` calls
- [ ] Consider migrating to multi-stream acoustic models
- [ ] Consider training diffusion models for quality
- [ ] Consider training uSFGAN vocoder

### Upgrading to v0.0.3

- [ ] Update repository URL to `nnsvs/nnsvs`
- [ ] Add/rename V/UV QS features in HED file
- [ ] Replace `FeedForwardNet` → `FFN`
- [ ] Replace `*MDN` models with `use_mdn=True` variants
- [ ] Remove `dropout` from `MDN` and `Conv1dResnet` configs
- [ ] Add `sample_rate` to `config.yaml` (mandatory)
- [ ] Add GPU OOM prevention parameters
- [ ] Enable mixed precision if GPU supports it
- [ ] Consider Optuna for hyperparameter tuning
- [ ] Update `d4c_threshold` handling if customized

### Upgrading to v0.0.2

- [ ] Update duration model to use MDN
- [ ] Consider residual F0 acoustic models
- [ ] Test for MDN numerical stability fixes

Sources: [docs/update_guide.rst:1-139](), [docs/changelog.rst:1-138]()

## Current Development Version (v0.1.2-dev)

The current development version is **v0.1.2-dev**. This version includes ongoing improvements and is not yet released. Features and changes are subject to modification before the next stable release.

To use the development version:

```bash
pip install git+https://github.com/nnsvs/nnsvs
```

For production use, install a stable version:

```bash
pip install nnsvs==0.0.3  # Latest stable
```

Sources: [nnsvs/version.py:1-2]()